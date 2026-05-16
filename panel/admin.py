from django.contrib import admin
from .models import Profile, Category, Service, Order


# ================= PROFILE =================

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'balance',
    )

    search_fields = (
        'user__username',
    )


# ================= CATEGORY =================

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
    )

    search_fields = (
        'name',
    )

    ordering = (
        'name',
    )


# ================= SERVICE =================

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'category',
        'price_per_1k',
        'min_amount',
        'max_amount',
        'provider_id',
    )

    list_filter = (
        'category',
    )

    search_fields = (
        'name',
        'provider_id',
    )

    ordering = (
        'category',
    )

    list_per_page = 25


# ================= ORDER =================

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'service',
        'quantity',
        'total_price',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'created_at',
    )

    search_fields = (
        'user__username',
        'provider_order_id',
        'link',
    )

    readonly_fields = (
        'created_at',
    )

    ordering = (
        '-created_at',
    )

    list_per_page = 30