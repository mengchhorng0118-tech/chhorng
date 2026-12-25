from django.contrib import admin
from .models import Supplier, Medicine, MedicineBatch, StockMovement


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ["name", "contact_person", "phone", "is_active"]
    search_fields = ["name"]


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ["medicine_code", "name", "category", "unit", "reorder_level", "is_active"]
    list_filter = ["category", "is_active"]
    search_fields = ["medicine_code", "name", "generic_name"]
    readonly_fields = ["medicine_code"]


@admin.register(MedicineBatch)
class MedicineBatchAdmin(admin.ModelAdmin):
    list_display = ["medicine", "batch_number", "quantity", "expiry_date", "supplier"]
    list_filter = ["expiry_date"]
    search_fields = ["batch_number", "medicine__name"]


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ["medicine", "movement_type", "quantity", "performed_by", "created_at"]
    list_filter = ["movement_type"]
    readonly_fields = ["created_at"]
