
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Prefetch

from .models import Asset, AssetAllocation, Maintenance
from .forms import AssetForm, MaintenanceForm
from accounts.forms import EmployeeRemarkForm
from accounts.models import User


def is_admin(user):
    return user.is_authenticated and (
        user.is_superuser or user.role == 'ADMIN'
    )


@login_required
def dashboard(request):

    assets = Asset.objects.all()
    admin_view = is_admin(request.user)

    context = {
        'total_assets': assets.count(),
        'available_assets': assets.filter(status='AVAILABLE').count(),
        'allocated_assets': assets.filter(status='ALLOCATED').count(),
        'maintenance_assets': assets.filter(status='MAINTENANCE').count(),
        'retired_assets': assets.filter(status='RETIRED').count(),
        'total_employees': User.objects.filter(role='EMPLOYEE').count(),
        'recent_assets': assets.order_by('-created_at')[:5],
        'available_asset_list': assets.filter(status='AVAILABLE').order_by('asset_tag'),
        'allocated_asset_list': assets.filter(status='ALLOCATED').select_related('assigned_to').order_by('asset_tag'),
        'maintenance_asset_list': assets.filter(status='MAINTENANCE').prefetch_related(
            Prefetch(
                'maintenance_records',
                queryset=Maintenance.objects.exclude(status='COMPLETED').order_by(
                    '-service_date', '-created_at'
                ),
                to_attr='active_maintenance_records',
            )
        ).order_by('asset_tag'),
        'retired_asset_list': assets.filter(status='RETIRED').order_by('asset_tag'),
        'admin_view': admin_view,
        'category_data': assets.values('category').annotate(
            total=Count('id')
        ),
        'remark_form': EmployeeRemarkForm(),
        'recent_remarks': request.user.remarks.all()[:3],
    }

    if not admin_view:
        assigned = assets.filter(assigned_to=request.user)

        context.update({
            'total_assets': assigned.count(),
            'available_assets': 0,
            'allocated_assets': assigned.filter(status='ALLOCATED').count(),
            'maintenance_assets': assigned.filter(
                status='MAINTENANCE'
            ).count(),
            'retired_assets': assigned.filter(status='RETIRED').count(),
            'recent_assets': assigned.order_by('-created_at')[:5],
            'my_assets': assigned.select_related('assigned_to').order_by('asset_tag'),
        })
    else:
        status_chart_data = [
            {'label': 'Available', 'value': context['available_assets'], 'color': '#26a269'},
            {'label': 'Allocated', 'value': context['allocated_assets'], 'color': '#3478c8'},
            {'label': 'Maintenance', 'value': context['maintenance_assets'], 'color': '#e5a52b'},
        ]
        category_labels = dict(Asset.CATEGORY_CHOICES)
        allocation_category_data = [
            {
                'label': category_labels.get(item['category'], item['category']),
                'value': item['total'],
            }
            for item in assets.filter(status='ALLOCATED')
            .values('category')
            .annotate(total=Count('id'))
            .order_by('-total', 'category')[:6]
        ]
        context.update({
            'status_chart_data': status_chart_data,
            'allocation_category_data': allocation_category_data,
        })

    return render(request, 'dashboard.html', context)


@login_required
def asset_list(request):

    assets = Asset.objects.prefetch_related(
        Prefetch(
            'allocation_history',
            queryset=AssetAllocation.objects.filter(
                return_date__isnull=True
            ).order_by('-allocation_date', '-pk'),
            to_attr='active_allocations',
        )
    ).order_by('-created_at')

    if not is_admin(request.user):
        assets = assets.filter(assigned_to=request.user)

    search = request.GET.get('search', '').strip()
    category = request.GET.get('category', '')
    status = request.GET.get('status', '')

    if search:
        assets = assets.filter(
            asset_tag__icontains=search
        ) | assets.filter(
            asset_name__icontains=search
        )

    if category:
        assets = assets.filter(category=category)

    if status:
        assets = assets.filter(status=status)

    return render(request, 'assets/asset_list.html', {
        'assets': assets,
        'search': search,
        'selected_category': category,
        'selected_status': status,
        'categories': Asset.CATEGORY_CHOICES,
        'statuses': Asset.STATUS_CHOICES,
    })


@login_required
@user_passes_test(is_admin)
def asset_create(request):

    if request.method == 'POST':
        form = AssetForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Asset added successfully!')
            return redirect('asset_list')

    else:
        form = AssetForm()

    return render(request, 'assets/asset_form.html', {
        'form': form,
        'title': 'Add New Asset',
    })


@login_required
@user_passes_test(is_admin)
def asset_edit(request, pk):

    asset = get_object_or_404(Asset, pk=pk)

    if request.method == 'POST':
        form = AssetForm(request.POST, instance=asset)

        if form.is_valid():
            form.save()
            messages.success(request, 'Asset updated successfully!')
            return redirect('asset_list')

    else:
        form = AssetForm(instance=asset)

    return render(request, 'assets/asset_form.html', {
        'form': form,
        'title': 'Edit Asset',
    })


@login_required
@user_passes_test(is_admin)
def asset_allocation_history(request, pk):
    asset = get_object_or_404(Asset, pk=pk)
    allocations = asset.allocation_history.select_related('employee').all()
    current_allocation = allocations.filter(return_date__isnull=True).first()
    return render(request, 'assets/allocation_history.html', {
        'asset': asset,
        'allocations': allocations,
        'current_allocation': current_allocation,
    })


@login_required
@user_passes_test(is_admin)
def asset_delete(request, pk):

    asset = get_object_or_404(Asset, pk=pk)

    if request.method == 'POST':
        if asset.allocation_history.exists():
            messages.error(
                request,
                'This asset has allocation history and cannot be deleted. Mark it as retired instead.',
            )
        else:
            asset.delete()
            messages.success(request, 'Asset deleted successfully!')

    return redirect('asset_list')


@login_required
@user_passes_test(is_admin)
def maintenance_list(request):

    records = Maintenance.objects.select_related('asset').all()

    return render(request, 'assets/maintenance_list.html', {
        'records': records,
    })


@login_required
@user_passes_test(is_admin)
def maintenance_create(request):

    if request.method == 'POST':
        form = MaintenanceForm(request.POST)

        if form.is_valid():
            record = form.save()

            if record.status != 'COMPLETED':
                record.asset.status = 'MAINTENANCE'
                record.asset.save(update_fields=['status'])

            messages.success(
                request,
                'Maintenance record added successfully!'
            )

            return redirect('maintenance_list')

    else:
        form = MaintenanceForm()

    return render(request, 'assets/maintenance_form.html', {
        'form': form,
    })
