
from django.contrib import admin
from .models import Asset, Maintenance


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):

    list_display = (
        'asset_tag',
        'asset_name',
        'category',
        'brand',
        'status',
        'assigned_to',
        'location',
    )

    list_filter = (
        'category',
        'status',
        'location',
    )

    search_fields = (
        'asset_tag',
        'asset_name',
        'brand',
        'serial_number',
    )

    list_per_page = 20


@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):

    list_display = (
        'asset',
        'service_date',
        'service_cost',
        'status',
    )

    list_filter = (
        'status',
        'service_date',
    )

    search_fields = (
        'asset__asset_tag',
        'issue_description',
    )
