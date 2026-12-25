from django.db import models
from django.utils.translation import gettext_lazy as _


class Prescription(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", _("Draft")
        ISSUED = "issued", _("Issued")
        DISPENSED = "dispensed", _("Dispensed")
        CANCELLED = "cancelled", _("Cancelled")

    encounter = models.ForeignKey(
        "encounters.Encounter", on_delete=models.CASCADE,
        related_name="prescriptions", verbose_name=_("encounter"),
    )
    prescribed_by = models.ForeignKey(
        "doctors.Doctor", on_delete=models.CASCADE,
        related_name="prescriptions", verbose_name=_("prescribed by"),
    )
    status = models.CharField(_("status"), max_length=20, choices=Status.choices, default=Status.DRAFT)
    notes = models.TextField(_("notes"), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("prescription")
        verbose_name_plural = _("prescriptions")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Rx #{self.pk} — {self.encounter.patient}"


class PrescriptionItem(models.Model):
    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name="items", verbose_name=_("prescription"))
    medicine = models.ForeignKey("pharmacy.Medicine", on_delete=models.CASCADE, related_name="prescription_items", verbose_name=_("medicine"))
    dose = models.CharField(_("dose"), max_length=100)
    frequency = models.CharField(_("frequency"), max_length=100)
    duration = models.CharField(_("duration"), max_length=100)
    quantity = models.PositiveIntegerField(_("quantity"))
    instructions = models.TextField(_("instructions"), blank=True)

    class Meta:
        verbose_name = _("prescription item")
        verbose_name_plural = _("prescription items")

    def __str__(self):
        return f"{self.medicine} — {self.dose}"
