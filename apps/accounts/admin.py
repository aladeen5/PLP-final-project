from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'annual_income', 'risk_tolerance',
                    'investment_horizon', 'is_staff', 'date_joined']
    list_filter = ['risk_tolerance', 'is_staff', 'is_active', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Financial Profile',
         {'fields': ('date_of_birth', 'phone_number', 'annual_income', 'risk_tolerance', 'investment_horizon')}),
        ('Preferences', {'fields': ('preferred_currency', 'email_notifications')}),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (('Personal Info', {'fields': ('email', 'first_name', 'last_name')}),)
    readonly_fields = ['date_joined', 'last_login']
