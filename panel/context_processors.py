from decimal import Decimal
from django.conf import settings

def global_settings(request):
    # القيمة الافتراضية في حال عدم تسجيل الدخول أو وجود مشكلة
    currency = 'USD'

    if request.user.is_authenticated:
        if hasattr(request.user, 'profile'):
            # استخدام getattr مع قيمة افتراضية USD لمنع خطأ AttributeError
            currency = getattr(request.user.profile, 'preferred_currency', 'USD')
            
            # حماية إضافية في حال كان الحقل موجوداً لكنه فارغ (None)
            if not currency:
                currency = 'USD'

    return {
        'selected_currency': currency,
        'exchange_rate': Decimal(str(getattr(settings, 'EGP_TO_USD_RATE', 54))),
    }