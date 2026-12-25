from django.db import models
from django.utils.translation import gettext_lazy as _
from decimal import Decimal


class Payment(models.Model):
    class Method(models.TextChoices):
        CASH = "cash", _("Cash")
        CARD = "card", _("Card")
        BANK_TRANSFER = "bank_transfer", _("Bank Transfer")
        OTHER = "other", _("Other")

    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        COMPLETED = "completed", _("Completed")
        REFUNDED = "refunded", _("Refunded")
        FAILED = "failed", _("Failed")

    invoice = models.ForeignKey("billing.Invoice", on_delete=models.CASCADE, related_name="payments", verbose_name=_("invoice"))
    amount = models.DecimalField(_("amount"), max_digits=12, decimal_places=2)
    method = models.CharField(_("payment method"), max_length=20, choices=Method.choices, default=Method.CASH)
    reference = models.CharField(_("reference"), max_length=100, blank=True)
    status = models.CharField(_("status"), max_length=20, choices=Status.choices, default=Status.COMPLETED)
    received_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="received_payments", verbose_name=_("received by"),
    )
    notes = models.TextField(_("notes"), blank=True)
    paid_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("payment")
        verbose_name_plural = _("payments")
        ordering = ["-paid_at"]

    def __str__(self):
        return f"Payment #{self.pk} — {self.invoice} — {self.amount}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update invoice status
        invoice = self.invoice
        if invoice.balance_due <= 0:
            invoice.status = "paid"
        elif invoice.amount_paid > 0:
            invoice.status = "partial"
        invoice.save(update_fields=["status"])
