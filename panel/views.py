import requests

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.db.models import Sum, F

from django.http import JsonResponse

from django.db import transaction

from django.contrib.auth.decorators import login_required

from django.contrib.auth import (
    authenticate,
    login,
    logout
)

from django.contrib.auth.models import User

from django.contrib import messages

# IMPORTANT
from . import models


# ================= PROVIDER =================

PROVIDER_API_URL = "https://smmtigers.com/api/v2"
PROVIDER_API_KEY = "cfcdff5f1581687197a368c906474eea"


# ================= RATE =================

EGP_TO_USD_RATE = Decimal('54.0')


# ================= CURRENCY HELPERS =================

def get_currency(request):
    if request.user.is_authenticated:
        try:
            profile = request.user.profile
            # هذا السطر هو السحر، سيبحث عن الحقل وإذا لم يجده لن ينهار الموقع
            return getattr(profile, 'preferred_currency', 'USD')
        except Exception:
            return 'USD'
    return 'USD'


def convert_price(request, amount_usd):

    amount_usd = Decimal(str(amount_usd))

    currency = get_currency(request)

    if currency == 'EGP':

        return {
            'amount': (
                amount_usd * EGP_TO_USD_RATE
            ).quantize(
                Decimal('0.01'),
                rounding=ROUND_HALF_UP
            ),
            'currency': 'ج.م'
        }

    return {
        'amount': amount_usd.quantize(
            Decimal('0.0001'),
            rounding=ROUND_HALF_UP
        ),
        'currency': '$'
    }


# ================= CHANGE CURRENCY =================

@login_required(login_url='login')
def change_currency(request):

    currency = request.GET.get('currency')

    if currency in ['USD', 'EGP']:

        profile = request.user.profile
        profile.preferred_currency = currency
        profile.save(update_fields=['preferred_currency'])

    return redirect(request.META.get('HTTP_REFERER', 'new_order'))


# ================= LOGIN =================

def login_view(request):

    if request.user.is_authenticated:
        return redirect('new_order')

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('new_order')

        return render(request, "login.html", {
            "error": "بيانات الدخول غير صحيحة"
        })

    return render(request, "login.html")


# ================= REGISTER =================

def register_view(request):

    if request.user.is_authenticated:
        return redirect('new_order')

    if request.method == "POST":

        username = request.POST.get("username")
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if not username or not email or not password1 or not password2:

            return render(request, "register.html", {
                "error": "جميع الحقول مطلوبة"
            })

        if password1 != password2:

            return render(request, "register.html", {
                "error": "كلمات المرور غير متطابقة"
            })

        if User.objects.filter(username=username).exists():

            return render(request, "register.html", {
                "error": "اسم المستخدم مستخدم بالفعل"
            })

        if User.objects.filter(email=email).exists():

            return render(request, "register.html", {
                "error": "البريد الإلكتروني مستخدم بالفعل"
            })

        try:

            with transaction.atomic():

                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password1
                )

                models.Profile.objects.get_or_create(user=user)

                login(request, user)

                return redirect('new_order')

        except Exception as e:

            print(e)

            return render(request, "register.html", {
                "error": "حدث خطأ أثناء إنشاء الحساب"
            })

    return render(request, "register.html")


# ================= LOGOUT =================

def logout_view(request):

    logout(request)

    return redirect('login')


# ================= USER STATS =================

def get_user_stats(request):

    user = request.user

    orders_count = models.Order.objects.filter(
        user=user
    ).count()

    spent_balance_usd = (
        models.Order.objects.filter(user=user).aggregate(
            Sum('total_price')
        )['total_price__sum']
        or Decimal('0.0000')
    )

    account_balance_usd = Decimal('0.0000')

    if hasattr(user, 'profile'):

        account_balance_usd = Decimal(
            str(user.profile.balance)
        )

    converted_spent = convert_price(
        request,
        spent_balance_usd
    )

    converted_balance = convert_price(
        request,
        account_balance_usd
    )

    return {

        'orders_count': orders_count,

        'spent_balance': converted_spent['amount'],

        'account_balance': converted_balance['amount'],

        'currency': converted_balance['currency'],

        'selected_currency': get_currency(request),

        'username': user.username
    }


# ================= HOME =================

@login_required(login_url='login')
def home(request):

    return redirect('new_order')


from django.shortcuts import render, redirect
from django.db import transaction
from django.db.models import F
from django.contrib import messages # لإظهار رسائل النجاح بعد الـ redirect

# ================= CREATE ORDER =================
@login_required(login_url='login')
def create_order(request):
    stats = get_user_stats(request)
    categories = models.Category.objects.all().order_by('name')
    
    context = {
        'categories': categories,
        **stats
    }

    if request.method == "POST":
        service_id = request.POST.get('service')
        link = request.POST.get('link')
        quantity = request.POST.get('quantity')

        if not service_id or not quantity:
            context['error'] = "اختار الخدمة والكمية"
            return render(request, 'new_order.html', context)

        try:
            quantity = int(quantity)
            service = models.Service.objects.get(id=service_id, is_active=True)

            if not service.provider_id:
                context['error'] = "الخدمة غير مفعلة حالياً"
                return render(request, 'new_order.html', context)

            # الحساب دائماً بالدولار (العملة الأساسية في قاعدة البيانات)
            price_per_1k = Decimal(str(service.price_per_1k))
            total_price = (price_per_1k / Decimal('1000')) * Decimal(quantity)

            user_profile = request.user.profile
            
            # التأكد من الرصيد بالعملة الأساسية
            if user_profile.balance < total_price:
                converted = convert_price(request, total_price)
                context['error'] = f"رصيدك غير كافي: {converted['amount']} {converted['currency']}"
                return render(request, 'new_order.html', context)

            # ================= API CALL =================
            payload = {
                'key': PROVIDER_API_KEY,
                'action': 'add',
                'service': service.provider_id,
                'link': link,
                'quantity': quantity
            }

            response = requests.post(PROVIDER_API_URL, data=payload, timeout=15).json()

            if 'order' not in response:
                context['error'] = response.get('error', 'API Error')
                return render(request, 'new_order.html', context)

            provider_order_id = response['order']

            # ================= TRANSACTION =================
            with transaction.atomic():
                # تحديث الرصيد وحفظ الأوردر
                user_profile.balance = F('balance') - total_price
                user_profile.save(update_fields=['balance'])

                models.Order.objects.create(
                    user=request.user,
                    service=service,
                    link=link,
                    quantity=quantity,
                    total_price=total_price,
                    provider_order_id=provider_order_id,
                    status='Processing'
                )
            
            # نستخدم messages للنجاح ثم redirect لمنع تكرار الطلب عند الـ Refresh
            messages.success(request, f"تم الطلب بنجاح #{provider_order_id}")
            return redirect('new_order')

        except models.Service.DoesNotExist:
            context['error'] = "الخدمة غير موجودة"
        except (InvalidOperation, ValueError):
            context['error'] = "بيانات غير صحيحة"
        except requests.RequestException:
            context['error'] = "مشكلة اتصال بالمورد"
        except Exception as e:
            print(f"Error: {e}")
            context['error'] = "خطأ غير متوقع"

    return render(request, 'new_order.html', context)


# ================= SERVICES AJAX =================
@login_required(login_url='login')
def get_services_by_category(request):
    category_id = request.GET.get('category_id')
    if category_id:
        services_queryset = models.Service.objects.filter(
            category_id=category_id, 
            is_active=True
        )
        services = []
        for service in services_queryset:
            # تحويل السعر بناءً على عملة المستخدم المختارة
            converted = convert_price(request, service.price_per_1k)
            
            services.append({
                'id': service.id,
                'name': service.name,
                # تأكد من تسمية الحقل price_per_1k ليطابق الـ JavaScript في الـ Template
                'price_per_1k': str(converted['amount']),
                'currency': converted['currency'],
                'min_amount': service.min_amount,
                'max_amount': service.max_amount,
                'provider_id': service.provider_id
            })
        return JsonResponse(services, safe=False)

    return JsonResponse([], safe=False)

# ================= ORDER HISTORY =================

@login_required(login_url='login')
def order_history(request):

    stats = get_user_stats(request)

    orders = models.Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'order_history.html', {
        'orders': orders,
        **stats
    })


# ================= ADD FUNDS =================

@login_required(login_url='login')
def add_funds(request):

    stats = get_user_stats(request)

    context = {**stats}

    if request.method == "POST":

        amount = request.POST.get('amount')

        method = request.POST.get('method')

        transaction_number = request.POST.get(
            'transaction_number'
        )

        screenshot = request.FILES.get(
            'screenshot'
        )

        try:

            amount = Decimal(str(amount))

            currency = get_currency(request)

            if currency == 'EGP':

                amount_usd = (
                    amount / EGP_TO_USD_RATE
                )

            else:

                amount_usd = amount

            models.Deposit.objects.create(
                user=request.user,
                amount=amount_usd,
                method=method,
                transaction_number=transaction_number,
                screenshot=screenshot
            )

            converted = convert_price(
                request,
                amount_usd
            )

            context['success'] = (
                f"تم إرسال الطلب "
                f"{converted['amount']} "
                f"{converted['currency']}"
            )

        except:

            context['error'] = "مبلغ غير صحيح"

    return render(
        request,
        'add_funds.html',
        context
    )


# ================= TICKETS =================

# ================= TICKETS =================

@login_required(login_url='login')
def tickets(request):

    stats = get_user_stats(request)

    tickets_list = models.Ticket.objects.filter(
        user=request.user
    ).order_by('-updated_at')

    orders = models.Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    if request.method == "POST":

        subject = request.POST.get('subject')
        message = request.POST.get('message')
        order_id = request.POST.get('order_id')

        order = None

        if order_id and order_id.isdigit():

            order = models.Order.objects.filter(
                id=order_id,
                user=request.user
            ).first()

        models.Ticket.objects.create(
            user=request.user,
            order=order,
            subject=subject,
            message=message,
            status='open'
        )

        return redirect('tickets')

    return render(request, 'tickets.html', {
        'tickets': tickets_list,
        'orders': orders,
        **stats
    })


# ================= TICKET DETAIL =================

@login_required(login_url='login')
def ticket_detail(request, ticket_id):

    stats = get_user_stats(request)

    ticket = get_object_or_404(
        models.Ticket,
        id=ticket_id,
        user=request.user
    )

    if request.method == "POST":

        message = request.POST.get('message')

        attachment = request.FILES.get('attachment')

        if message:

            models.TicketReply.objects.create(
                ticket=ticket,
                user=request.user,
                sender_admin=False,
                message=message,
                attachment=attachment
            )

            ticket.status = 'open'
            ticket.save()

        return redirect(
            'ticket_detail',
            ticket_id=ticket.id
        )

    return render(request, 'ticket_detail.html', {
        'ticket': ticket,
        **stats
    })