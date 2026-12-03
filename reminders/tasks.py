from celery import shared_task
from django.utils import timezone
from .models import Vehicle, ServiceSchedule, ReminderLog


@shared_task
def check_due_reminders(source="Celery Beat (Terjadwal)"):
    today = timezone.localdate()
    triggered_count = 0

    for vehicle in Vehicle.objects.all():
        days_left = (vehicle.stnk_due_date - today).days
        if days_left <= 14:
            status_text = "TERLAMBAT" if days_left < 0 else f"H-{days_left}"
            ReminderLog.objects.create(
                vehicle=vehicle,
                title=f"Pengingat Pajak/STNK ({status_text}) - {vehicle.plate_number}",
                message=f"Kendaraan {vehicle.name} ({vehicle.plate_number}) jatuh tempo STNK pada {vehicle.stnk_due_date}.",
                status="SUKSES",
                triggered_by=source,
            )
            triggered_count += 1

    for schedule in ServiceSchedule.objects.select_related('vehicle').all():
        if schedule.is_due:
            ReminderLog.objects.create(
                vehicle=schedule.vehicle,
                title=f"Pengingat {schedule.get_service_type_display()} - {schedule.vehicle.plate_number}",
                message=(
                    f"Jadwal berikutnya: {schedule.next_due_date} atau {schedule.next_due_km} KM "
                    f"(Odometer saat ini: {schedule.vehicle.current_km} KM)."
                ),
                status="SUKSES",
                triggered_by=source,
            )
            triggered_count += 1

    if triggered_count == 0:
        ReminderLog.objects.create(
            title="Pengecekan Rutin Selesai - Semua Aman",
            message="Tidak ada jadwal servis atau surat kendaraan yang mendekati jatuh tempo.",
            status="AMAN",
            triggered_by=source,
        )

    return f"Selesai memproses {triggered_count} pengingat."
