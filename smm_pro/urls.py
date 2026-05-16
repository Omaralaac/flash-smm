from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from panel import views

urlpatterns = [

    # ================= ADMIN =================
    path('admin/', admin.site.urls),

    # ================= AUTH =================
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # ================= HOME =================
    path('', views.home, name='home'),

    # ================= ORDERS =================
    path('new-order/', views.create_order, name='new_order'),
    path('orders/', views.order_history, name='order_history'),

    # ================= BALANCE =================
    # تم تغيير الاسم ليتوافق مع القالب (add_funds)
    path('add-funds/', views.add_funds, name='add_funds'),   
    path('change-currency/', views.change_currency, name='change_currency'),

    # ================= TICKETS =================
    # تم تغيير الاسم ليتوافق مع القالب (tickets) بالجمع
    path('tickets/', views.tickets, name='tickets'),        
    path('tickets/<int:ticket_id>/', views.ticket_detail, name='ticket_detail'),

    # ================= AJAX =================
    path(
        'get-services-by-category/',
        views.get_services_by_category,
        name='get_services_by_category'
    ),
]

# ================= MEDIA =================
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )