from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["id", "invoice", "amount", "method", "status", "received_by", "paid_at"]
    list_filter = ["method", "status"]
    readonly_fields = ["paid_at"]
