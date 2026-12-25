from django.contrib import admin
from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ["patient_code", "get_full_name", "gender", "phone", "blood_type", "is_active", "created_at"]
    list_filter = ["gender", "blood_type", "is_active"]
    search_fields = ["patient_code", "first_name", "last_name", "phone", "email"]
    readonly_fields = ["patient_code", "created_at", "updated_at"]
