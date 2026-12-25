from django.contrib import admin
from .models import LabTest, LabOrder, LabResult


@admin.register(LabTest)
class LabTestAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "price", "is_active"]
    search_fields = ["code", "name"]


@admin.register(LabOrder)
class LabOrderAdmin(admin.ModelAdmin):
    list_display = ["id", "encounter", "test", "ordered_by", "status", "ordered_at"]
    list_filter = ["status"]


@admin.register(LabResult)
class LabResultAdmin(admin.ModelAdmin):
    list_display = ["order", "is_abnormal", "performed_by", "result_date"]
    list_filter = ["is_abnormal"]
