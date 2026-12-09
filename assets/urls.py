
from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),

    path('list/', views.asset_list, name='asset_list'),

    path('add/', views.asset_create, name='asset_create'),

    path('edit/<int:pk>/', views.asset_edit, name='asset_edit'),

    path(
        'history/<int:pk>/',
        views.asset_allocation_history,
        name='asset_allocation_history'
    ),

    path('delete/<int:pk>/', views.asset_delete, name='asset_delete'),

    path(
        'maintenance/',
        views.maintenance_list,
        name='maintenance_list'
    ),

    path(
        'maintenance/add/',
        views.maintenance_create,
        name='maintenance_create'
    ),
]
