from django.db import models
from django.utils.translation import gettext_lazy as _
from decimal import Decimal


class Invoice(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", _("Draft")
        ISSUED = "issued", _("Issued")
        PARTIAL = "partial", _("Partially Paid")
        PAID = "paid", _("Paid")
        CANCELLED = "cancelled", _("Cancelled")

    invoice_number = models.CharField(_("invoice number"), max_length=30, unique=True, editable=False)
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="invoices", verbose_name=_("patient"))
    encounter = models.OneToOneField(
        "encounters.Encounter", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="invoice", verbose_name=_("encounter"),
    )
    subtotal = models.DecimalField(_("subtotal"), max_digits=12, decimal_places=2, default=Decimal("0.00"))
    discount = models.DecimalField(_("discount"), max_digits=12, decimal_places=2, default=Decimal("0.00"))
    tax = models.DecimalField(_("tax"), max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total = models.DecimalField(_("total"), max_digits=12, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(_("status"), max_length=20, choices=Status.choices, default=Status.DRAFT)
    notes = models.TextField(_("notes"), blank=True)
    created_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="created_invoices", verbose_name=_("created by"),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("invoice")
        verbose_name_plural = _("invoices")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.invoice_number} — {self.patient}"

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            last = Invoice.objects.order_by("id").last()
            next_id = (last.id + 1) if last else 1
            self.invoice_number = f"INV{next_id:08d}"
        super().save(*args, **kwargs)

    def calculate_total(self):
        self.subtotal = sum(item.line_total for item in self.items.all())
        self.total = self.subtotal - self.discount + self.tax
        self.save(update_fields=["subtotal", "total"])

    @property
    def amount_paid(self):
        return sum(p.amount for p in self.payments.filter(status="completed"))

    @property
    def balance_due(self):
        return self.total - Decimal(str(self.amount_paid))


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="items", verbose_name=_("invoice"))
    description = models.CharField(_("description"), max_length=250)
    quantity = models.DecimalField(_("quantity"), max_digits=8, decimal_places=2, default=Decimal("1.00"))
    unit_price = models.DecimalField(_("unit price"), max_digits=10, decimal_places=2)
    line_total = models.DecimalField(_("line total"), max_digits=12, decimal_places=2, editable=False, default=Decimal("0.00"))

    class Meta:
        verbose_name = _("invoice item")
        verbose_name_plural = _("invoice items")

    def __str__(self):
        return f"{self.description} x{self.quantity}"

    def save(self, *args, **kwargs):
        self.line_total = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        self.invoice.calculate_total()
