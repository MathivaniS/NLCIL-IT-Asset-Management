
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import EmployeeRemark, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'username',
        'email',
        'employee_id',
        'role',
        'department',
        'is_active',
    )

    list_filter = (
        'role',
        'department',
        'is_active',
    )

    search_fields = (
        'username',
        'email',
        'employee_id',
        'department',
    )

    fieldsets = UserAdmin.fieldsets + (
        ('Employee Information', {
            'fields': (
                'role',
                'employee_id',
                'department',
                'designation',
                'phone',
            )
        }),
    )


@admin.register(EmployeeRemark)
class EmployeeRemarkAdmin(admin.ModelAdmin):
    list_display = ('employee', 'created_at', 'short_message')
    search_fields = ('employee__username', 'employee__employee_id', 'message')
    readonly_fields = ('employee', 'message', 'created_at')

    @admin.display(description='Remark')
    def short_message(self, obj):
        return obj.message[:80]
