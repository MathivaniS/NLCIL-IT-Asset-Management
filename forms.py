
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import EmployeeRemark, User


class EmployeeRegistrationForm(UserCreationForm):

    class Meta:
        model = User

        fields = [
            'username',
            'email',
            'employee_id',
            'role',
            'department',
            'designation',
            'phone',
        ]

        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter username'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address'
            }),
            'employee_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter employee ID'
            }),
            'role': forms.Select(attrs={
                'class': 'form-control'
            }),
            'department': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter department'
            }),
            'designation': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter designation'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter phone number'
            }),
        }


class EmployeeSignupForm(UserCreationForm):
    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'employee_id',
            'phone',
            'department',
            'designation',
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'username'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'given-name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'family-name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'autocomplete': 'email'}),
            'employee_id': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TelInput(attrs={'class': 'form-control', 'autocomplete': 'tel'}),
            'department': forms.TextInput(attrs={'class': 'form-control'}),
            'designation': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ('first_name', 'last_name', 'email', 'employee_id', 'phone'):
            self.fields[name].required = True
        for name in ('password1', 'password2'):
            self.fields[name].widget.attrs.update({
                'class': 'form-control',
                'autocomplete': 'new-password',
            })

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'EMPLOYEE'
        user.is_staff = False
        user.is_superuser = False
        if commit:
            user.save()
        return user


class EmployeeRemarkForm(forms.ModelForm):
    class Meta:
        model = EmployeeRemark
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'maxlength': 2000,
                'placeholder': 'Share a suggestion, comment, or concern...',
            }),
        }
