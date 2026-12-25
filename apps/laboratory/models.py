from django.db import models
from django.utils.translation import gettext_lazy as _


class LabTest(models.Model):
    name = models.CharField(_("test name"), max_length=200)
    code = models.CharField(_("test code"), max_length=50, unique=True)
    description = models.TextField(_("description"), blank=True)
    normal_range = models.CharField(_("normal range"), max_length=100, blank=True)
    unit = models.CharField(_("unit"), max_length=50, blank=True)
    price = models.DecimalField(_("price"), max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(_("active"), default=True)

    class Meta:
        verbose_name = _("lab test")
        verbose_name_plural = _("lab tests")
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} — {self.name}"


class LabOrder(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        IN_PROGRESS = "in_progress", _("In Progress")
        COMPLETED = "completed", _("Completed")
        CANCELLED = "cancelled", _("Cancelled")

    encounter = models.ForeignKey(
        "encounters.Encounter", on_delete=models.CASCADE,
        related_name="lab_orders", verbose_name=_("encounter"),
    )
    test = models.ForeignKey(LabTest, on_delete=models.CASCADE, related_name="orders", verbose_name=_("test"))
    ordered_by = models.ForeignKey("doctors.Doctor", on_delete=models.CASCADE, related_name="lab_orders", verbose_name=_("ordered by"))
    status = models.CharField(_("status"), max_length=20, choices=Status.choices, default=Status.PENDING)
    notes = models.TextField(_("notes"), blank=True)
    ordered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("lab order")
        verbose_name_plural = _("lab orders")
        ordering = ["-ordered_at"]

    def __str__(self):
        return f"Lab Order #{self.pk} — {self.test} for {self.encounter.patient}"


class LabResult(models.Model):
    order = models.OneToOneField(LabOrder, on_delete=models.CASCADE, related_name="result", verbose_name=_("order"))
    result_value = models.TextField(_("result value"))
    is_abnormal = models.BooleanField(_("abnormal"), default=False)
    report_file = models.FileField(_("report file"), upload_to="lab_reports/", blank=True, null=True)
    notes = models.TextField(_("notes"), blank=True)
    performed_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="lab_results", verbose_name=_("performed by"),
    )
    reviewed_by = models.ForeignKey(
        "doctors.Doctor", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="reviewed_results", verbose_name=_("reviewed by"),
    )
    result_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("lab result")
        verbose_name_plural = _("lab results")

    def __str__(self):
        return f"Result for {self.order}"
