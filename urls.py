
from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('signup/', views.employee_signup, name='employee_signup'),
    path('remarks/', views.submit_remark, name='submit_remark'),

    path('logout/', views.logout_view, name='logout'),

    path(
        'register/',
        views.register_employee,
        name='register_employee'
    ),
]
