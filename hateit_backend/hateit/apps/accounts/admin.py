from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display  = ("email", "username", "is_staff", "is_active", "total_charity_given", "date_joined")
    list_filter   = ("is_staff", "is_active")
    search_fields = ("email", "username")
    ordering      = ("-date_joined",)
    fieldsets = (
        (None,            {"fields": ("email", "username", "password")}),
        ("Personal",      {"fields": ("display_name", "avatar", "phone")}),
        ("Permissions",   {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Charity",       {"fields": ("total_charity_given",)}),
        ("Dates",         {"fields": ("date_joined", "last_login")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields":  ("email", "username", "password1", "password2"),
        }),
    )
