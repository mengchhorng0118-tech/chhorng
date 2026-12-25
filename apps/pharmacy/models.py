from django.db import models
from django.utils.translation import gettext_lazy as _


class Supplier(models.Model):
    name = models.CharField(_("supplier name"), max_length=200)
    contact_person = models.CharField(_("contact person"), max_length=150, blank=True)
    phone = models.CharField(_("phone"), max_length=20, blank=True)
    email = models.EmailField(_("email"), blank=True)
    address = models.TextField(_("address"), blank=True)
    is_active = models.BooleanField(_("active"), default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("supplier")
        verbose_name_plural = _("suppliers")
        ordering = ["name"]

    def __str__(self):
        return self.name


class Medicine(models.Model):
    class Category(models.TextChoices):
        TABLET = "tablet", _("Tablet")
        CAPSULE = "capsule", _("Capsule")
        SYRUP = "syrup", _("Syrup")
        INJECTION = "injection", _("Injection")
        CREAM = "cream", _("Cream")
        DROPS = "drops", _("Drops")
        OTHER = "other", _("Other")

    medicine_code = models.CharField(_("medicine code"), max_length=20, unique=True, editable=False)
    name = models.CharField(_("medicine name"), max_length=200)
    generic_name = models.CharField(_("generic name"), max_length=200, blank=True)
    category = models.CharField(_("category"), max_length=20, choices=Category.choices, default=Category.TABLET)
    unit = models.CharField(_("unit"), max_length=50, default="pcs")
    description = models.TextField(_("description"), blank=True)
    reorder_level = models.PositiveIntegerField(_("reorder level"), default=10)
    is_active = models.BooleanField(_("active"), default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("medicine")
        verbose_name_plural = _("medicines")
        ordering = ["name"]

    def __str__(self):
        return f"{self.medicine_code} — {self.name}"

    def save(self, *args, **kwargs):
        if not self.medicine_code:
            last = Medicine.objects.order_by("id").last()
            next_id = (last.id + 1) if last else 1
            self.medicine_code = f"MED{next_id:04d}"
        super().save(*args, **kwargs)

    @property
    def total_stock(self):
        from django.db.models import Sum
        result = self.batches.aggregate(total=Sum("quantity"))["total"]
        return result or 0

    @property
    def is_low_stock(self):
        return self.total_stock <= self.reorder_level


class MedicineBatch(models.Model):
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name="batches", verbose_name=_("medicine"))
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name="batches", verbose_name=_("supplier"))
    batch_number = models.CharField(_("batch number"), max_length=100)
    quantity = models.PositiveIntegerField(_("quantity"))
    purchase_price = models.DecimalField(_("purchase price"), max_digits=10, decimal_places=2, default=0)
    selling_price = models.DecimalField(_("selling price"), max_digits=10, decimal_places=2, default=0)
    manufactured_date = models.DateField(_("manufactured date"), null=True, blank=True)
    expiry_date = models.DateField(_("expiry date"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("medicine batch")
        verbose_name_plural = _("medicine batches")
        ordering = ["expiry_date"]

    def __str__(self):
        return f"{self.medicine} — Batch {self.batch_number}"

    @property
    def is_expired(self):
        from datetime import date
        return self.expiry_date < date.today()


class StockMovement(models.Model):
    class MovementType(models.TextChoices):
        RECEIPT = "receipt", _("Stock Receipt")
        DISPENSE = "dispense", _("Dispensed")
        ADJUSTMENT = "adjustment", _("Adjustment")
        RETURN = "return", _("Return")
        EXPIRED = "expired", _("Expired Removal")

    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name="stock_movements", verbose_name=_("medicine"))
    batch = models.ForeignKey(MedicineBatch, on_delete=models.CASCADE, related_name="stock_movements", verbose_name=_("batch"))
    movement_type = models.CharField(_("movement type"), max_length=20, choices=MovementType.choices)
    quantity = models.IntegerField(_("quantity"))
    reference = models.CharField(_("reference"), max_length=100, blank=True)
    notes = models.TextField(_("notes"), blank=True)
    performed_by = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("performed by"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("stock movement")
        verbose_name_plural = _("stock movements")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_movement_type_display()} — {self.medicine} ({self.quantity})"
