
from django import forms
from .models import Asset, Maintenance
from accounts.models import User


class AssetForm(forms.ModelForm):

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
        self.fields['assigned_to'].queryset = User.objects.filter(
            role='EMPLOYEE', is_active=True
        ).order_by('last_name', 'first_name', 'username')
        for field in self.fields.values():
            css_class = 'form-select' if isinstance(field.widget, forms.Select) else 'form-control'
            field.widget.attrs['class'] = css_class

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('status') == 'ALLOCATED' and not cleaned_data.get('assigned_to'):
            self.add_error('assigned_to', 'Select the employee who has this allocated asset.')
        return cleaned_data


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
