from django.contrib import admin
from .models import Invoice, InvoiceItem


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 1
    readonly_fields = ["line_total"]


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ["invoice_number", "patient", "total", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["invoice_number", "patient__first_name", "patient__last_name"]
    readonly_fields = ["invoice_number", "subtotal", "total", "created_at"]
    inlines = [InvoiceItemInline]
