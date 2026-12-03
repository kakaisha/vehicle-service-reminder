from django import forms
from .models import Vehicle, ServiceSchedule


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ['name', 'vehicle_type', 'plate_number', 'brand_model', 'current_km', 'stnk_due_date', 'kir_due_date']
        widgets = {
            'stnk_due_date': forms.DateInput(attrs={'type': 'date'}),
            'kir_due_date': forms.DateInput(attrs={'type': 'date'}),
        }


class ServiceScheduleForm(forms.ModelForm):
    class Meta:
        model = ServiceSchedule
        fields = ['vehicle', 'service_type', 'last_service_date', 'last_service_km', 'interval_km', 'interval_days', 'notes']
        widgets = {
            'last_service_date': forms.DateInput(attrs={'type': 'date'}),
        }
