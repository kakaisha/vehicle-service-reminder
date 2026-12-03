from django.contrib import admin
from .models import Vehicle, ServiceSchedule, ReminderLog

admin.site.register(Vehicle)
admin.site.register(ServiceSchedule)
admin.site.register(ReminderLog)
