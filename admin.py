from django.contrib import admin
from .models import Profile, Category, Service, Order

admin.site.register(Profile)
admin.site.register(Category)
admin.site.register(Service)
admin.site.register(Order)