from django.contrib import admin
from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ["appointment_code", "patient", "doctor", "appointment_date", "start_time", "status"]
    list_filter = ["status", "appointment_date", "doctor"]
    search_fields = ["appointment_code", "patient__first_name", "patient__last_name"]
    readonly_fields = ["appointment_code", "created_at", "updated_at"]
