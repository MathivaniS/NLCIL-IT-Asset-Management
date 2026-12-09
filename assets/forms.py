
from django import forms
from django.db import transaction
from django.utils import timezone
from .models import Asset, AssetAllocation, Maintenance
from accounts.models import User


class AssetForm(forms.ModelForm):
    assigned_department = forms.CharField(
        required=False,
        label='Department (if not assigned to an employee)',
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = Asset

        fields = [
            'asset_tag',
            'asset_name',
            'category',
            'brand',
            'model_number',
            'serial_number',
            'purchase_date',
            'purchase_cost',
            'location',
            'status',
            'assigned_to',
            'description',
        ]

        widgets = {
            'purchase_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._original_assigned_to_id = self.instance.assigned_to_id
        self._active_allocation = None
        if self.instance.pk:
            self._active_allocation = self.instance.allocation_history.filter(
                return_date__isnull=True
            ).first()
            if self._active_allocation and not self._original_assigned_to_id:
                self.initial.setdefault(
                    'assigned_department', self._active_allocation.department
                )
        self.fields['assigned_to'].queryset = User.objects.filter(
            role='EMPLOYEE', is_active=True
        ).order_by('last_name', 'first_name', 'username')
        for field in self.fields.values():
            css_class = 'form-select' if isinstance(field.widget, forms.Select) else 'form-control'
            field.widget.attrs['class'] = css_class

    def clean(self):
        cleaned_data = super().clean()
        if (cleaned_data.get('status') == 'ALLOCATED'
                and not cleaned_data.get('assigned_to')
                and not cleaned_data.get('assigned_department', '').strip()):
            self.add_error(
                'assigned_to',
                'Select an employee or enter a department for this allocated asset.',
            )
        return cleaned_data

    def save(self, commit=True):
        asset = super().save(commit=False)
        if not commit:
            return asset

        employee = self.cleaned_data.get('assigned_to')
        department = self.cleaned_data.get('assigned_department', '').strip()
        is_allocated = asset.status == 'ALLOCATED'
        if not is_allocated:
            asset.assigned_to = None
        if employee and employee.department:
            department = employee.department
        active = self._active_allocation
        now = timezone.now()

        with transaction.atomic():
            asset.save()
            self.save_m2m()

            allocation_changed = (
                active is None
                or active.employee_id != (employee.pk if employee else None)
                or (employee is None and active.department != department)
            )

            if active and (not is_allocated or allocation_changed):
                active.record_return(now)
                active = None

            if is_allocated and active is None:
                AssetAllocation.record_assignment(
                    asset=asset,
                    employee=employee,
                    department=department,
                    allocation_date=now,
                )

        return asset


class MaintenanceForm(forms.ModelForm):

    class Meta:
        model = Maintenance

        fields = [
            'asset',
            'issue_description',
            'service_date',
            'service_cost',
            'status',
            'remarks',
        ]

        widgets = {
            'service_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'issue_description': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control'
            }),
            'remarks': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control'
            }),
        }
