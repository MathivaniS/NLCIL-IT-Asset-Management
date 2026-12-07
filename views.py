
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm

from .forms import EmployeeRegistrationForm, EmployeeRemarkForm, EmployeeSignupForm


def login_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')

            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:
                login_mode = request.POST.get('login_mode', 'user')
                is_admin = user.is_superuser or user.role == 'ADMIN'

                if login_mode == 'admin' and not is_admin:
                    messages.error(request, 'This account does not have administrator access.')
                    return render(request, 'accounts/login.html', {
                        'form': form,
                        'login_mode': login_mode,
                    })

                if login_mode != 'admin' and is_admin:
                    messages.error(request, 'Please choose Admin login for this account.')
                    return render(request, 'accounts/login.html', {
                        'form': form,
                        'login_mode': 'user',
                    })

                login(request, user)
                return redirect('dashboard')

        messages.error(request, 'Invalid username or password.')

    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {
        'form': form,
        'login_mode': request.POST.get('login_mode', 'user'),
    })


@login_required
def logout_view(request):

    logout(request)

    return redirect('login')


def employee_signup(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = EmployeeSignupForm(request.POST)
        if form.is_valid():
            employee = form.save()
            login(request, employee, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, 'Your employee account has been created.')
            return redirect('dashboard')
    else:
        form = EmployeeSignupForm()

    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def submit_remark(request):
    if request.method != 'POST':
        return redirect('dashboard')
    if request.user.role == 'ADMIN' or request.user.is_superuser:
        messages.error(request, 'Remarks can be submitted from an employee account.')
        return redirect('dashboard')

    form = EmployeeRemarkForm(request.POST)
    if form.is_valid():
        remark = form.save(commit=False)
        remark.employee = request.user
        remark.save()
        messages.success(request, 'Your remark has been submitted. Thank you for sharing it.')
    else:
        messages.error(request, 'Please enter a remark before submitting.')
    return redirect('dashboard')


@login_required
def register_employee(request):

    if not (request.user.is_superuser or request.user.role == 'ADMIN'):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    if request.method == 'POST':

        form = EmployeeRegistrationForm(request.POST)

        if form.is_valid():

            employee = form.save()

            messages.success(
                request,
                f'Employee {employee.username} created successfully.'
            )

            return redirect('dashboard')

    else:
        form = EmployeeRegistrationForm()

    return render(request, 'accounts/register.html', {
        'form': form
    })
