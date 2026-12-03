from datetime import timedelta
from django.db import models
from django.utils import timezone


class Vehicle(models.Model):
    VEHICLE_TYPES = [
        ('motor', 'Sepeda Motor'),
        ('mobil', 'Mobil'),
        ('niaga', 'Kendaraan Niaga / Truk'),
    ]

    name = models.CharField("Nama/Label Kendaraan", max_length=100)
    vehicle_type = models.CharField("Jenis", max_length=20, choices=VEHICLE_TYPES, default='motor')
    plate_number = models.CharField("Nomor Polisi", max_length=20, unique=True)
    brand_model = models.CharField("Merek & Tipe", max_length=100)
    current_km = models.PositiveIntegerField("Odometer Saat Ini (KM)", default=0)
    stnk_due_date = models.DateField("Jatuh Tempo Pajak / STNK")
    kir_due_date = models.DateField("Batas Berlaku KIR / Surat Lain", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.plate_number})"

    @property
    def stnk_days_left(self):
        return (self.stnk_due_date - timezone.localdate()).days


class ServiceSchedule(models.Model):
    SERVICE_TYPES = [
        ('oli', 'Ganti Oli Mesin'),
        ('servis', 'Servis Rutin / Tune Up'),
        ('surat', 'Perpanjang STNK / Pajak / KIR'),
    ]

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='schedules')
    service_type = models.CharField("Jenis Perawatan", max_length=20, choices=SERVICE_TYPES, default='oli')
    last_service_date = models.DateField("Tanggal Servis Terakhir", default=timezone.localdate)
    last_service_km = models.PositiveIntegerField("KM Terakhir", default=0)
    interval_km = models.PositiveIntegerField("Interval KM", default=2000)
    interval_days = models.PositiveIntegerField("Interval Hari", default=60)
    notes = models.CharField("Catatan", max_length=200, blank=True)

    @property
    def next_due_date(self):
        return self.last_service_date + timedelta(days=self.interval_days)

    @property
    def next_due_km(self):
        return self.last_service_km + self.interval_km

    @property
    def is_due(self):
        today = timezone.localdate()
        near_date = (self.next_due_date - today).days <= 7
        near_km = (self.next_due_km - self.vehicle.current_km) <= 250
        return near_date or near_km

    def __str__(self):
        return f"{self.get_service_type_display()} - {self.vehicle.plate_number}"


class ReminderLog(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='logs', null=True, blank=True)
    title = models.CharField(max_length=150)
    message = models.TextField()
    status = models.CharField(max_length=30, default='TERKIRIM')
    triggered_by = models.CharField(max_length=50, default='Celery Worker')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.status}] {self.title}"
