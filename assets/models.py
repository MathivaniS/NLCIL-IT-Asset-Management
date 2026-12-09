
from django.db import models
from django.conf import settings
from django.db import transaction
from django.utils import timezone


class Asset(models.Model):

    CATEGORY_CHOICES = [
        ('LAPTOP', 'Laptop'),
        ('DESKTOP', 'Desktop'),
        ('MONITOR', 'Monitor'),
        ('PRINTER', 'Printer'),
        ('KEYBOARD', 'Keyboard'),
        ('MOUSE', 'Mouse'),
        ('NETWORK', 'Network Device'),
        ('OTHER', 'Other'),
    ]

    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('ALLOCATED', 'Allocated'),
        ('MAINTENANCE', 'Under Maintenance'),
        ('RETIRED', 'Retired'),
    ]

    asset_tag = models.CharField(
        max_length=50,
        unique=True
    )

    asset_name = models.CharField(max_length=150)

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    brand = models.CharField(max_length=100, blank=True)

    model_number = models.CharField(max_length=100, blank=True)

    serial_number = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )

    purchase_date = models.DateField(null=True, blank=True)

    purchase_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )

    location = models.CharField(max_length=150, blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='AVAILABLE'
    )

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_assets'
    )

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.asset_tag} - {self.asset_name}"


class Maintenance(models.Model):

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
    ]

    asset = models.ForeignKey(
        Asset,
        on_delete=models.CASCADE,
        related_name='maintenance_records'
    )

    issue_description = models.TextField()

    service_date = models.DateField()

    service_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    remarks = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.asset.asset_tag} - {self.status}"


class AssetAllocation(models.Model):
    """A dated record of one assignment of an asset."""

    asset = models.ForeignKey(
        Asset,
        on_delete=models.PROTECT,
        related_name='allocation_history',
    )
    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='asset_allocation_history',
    )
    employee_name = models.CharField(max_length=150, blank=True)
    employee_identifier = models.CharField(max_length=30, blank=True)
    department = models.CharField(max_length=100, blank=True)
    allocation_date = models.DateTimeField(default=timezone.now)
    return_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-allocation_date', '-pk']

    def __str__(self):
        return f'{self.asset.asset_tag} allocated on {self.allocation_date:%Y-%m-%d}'

    @classmethod
    def record_assignment(cls, *, asset, employee=None, department='', allocation_date=None):
        """Close an earlier active assignment and record the new one."""
        allocation_date = allocation_date or timezone.now()
        department = (employee.department if employee and employee.department else department)
        if employee is None and not department:
            raise ValueError('Choose an employee or enter a department.')
        with transaction.atomic():
            cls.objects.filter(
                asset=asset,
                return_date__isnull=True,
            ).update(return_date=allocation_date)
            return cls.objects.create(
                asset=asset,
                employee=employee,
                employee_name=(employee.get_full_name() or employee.username) if employee else '',
                employee_identifier=(employee.employee_id or '') if employee else '',
                department=department,
                allocation_date=allocation_date,
            )

    def record_return(self, return_date=None):
        self.return_date = return_date or timezone.now()
        self.save(update_fields=['return_date'])
