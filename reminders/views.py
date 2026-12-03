from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from .models import Vehicle, ServiceSchedule, ReminderLog
from .forms import VehicleForm, ServiceScheduleForm
from .tasks import check_due_reminders


def dashboard(request):
    vehicles = Vehicle.objects.prefetch_related('schedules').all().order_by('-created_at')
    logs = ReminderLog.objects.all()[:15]
    due_count = sum(1 for s in ServiceSchedule.objects.select_related('vehicle') if s.is_due)
    return render(request, 'dashboard.html', {
        'vehicles': vehicles,
        'logs': logs,
        'due_count': due_count,
    })


def add_vehicle(request):
    if request.method == 'POST':
        form = VehicleForm(request.POST)
        if form.is_valid():
            vehicle = form.save()
            ServiceSchedule.objects.create(
                vehicle=vehicle,
                service_type='oli',
                last_service_km=vehicle.current_km,
                interval_km=2000,
                interval_days=60,
                notes='Jadwal otomatis awal',
            )
            messages.success(request, f'Kendaraan {vehicle.name} berhasil ditambahkan!')
            return redirect('dashboard')
    else:
        form = VehicleForm()
    return render(request, 'vehicle_form.html', {'form': form, 'title': 'Tambah Kendaraan Baru'})


def add_schedule(request):
    if request.method == 'POST':
        form = ServiceScheduleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Jadwal perawatan berhasil disimpan!')
            return redirect('dashboard')
    else:
        form = ServiceScheduleForm()
    return render(request, 'vehicle_form.html', {'form': form, 'title': 'Tambah Jadwal Servis / Ganti Oli'})


def update_km(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == 'POST':
        new_km = request.POST.get('current_km')
        if new_km and new_km.isdigit():
            vehicle.current_km = int(new_km)
            vehicle.save()
            messages.success(request, f'Odometer {vehicle.plate_number} diperbarui ke {vehicle.current_km} KM.')
    return redirect('dashboard')


def trigger_celery_now(request):
    if request.method == 'POST':
        check_due_reminders.delay(source="Manual Trigger (Dashboard Web)")
        messages.info(request, 'Task Celery dikirim ke Redis! Refresh halaman dalam 2–3 detik untuk melihat log hasil eksekusi.')
    return redirect('dashboard')
