from django.contrib import admin
from .models import MedicalRecord, Diagnosis


@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ["encounter", "record_type", "created_by", "created_at"]
    list_filter = ["record_type"]
    search_fields = ["encounter__patient__first_name", "notes"]


@admin.register(Diagnosis)
class DiagnosisAdmin(admin.ModelAdmin):
    list_display = ["encounter", "icd_code", "description", "diagnosis_type"]
    list_filter = ["diagnosis_type"]
    search_fields = ["icd_code", "description"]
