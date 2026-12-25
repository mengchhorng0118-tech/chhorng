from django.db import models
from django.utils.translation import gettext_lazy as _


class Encounter(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", _("Open")
        CLOSED = "closed", _("Closed")
        CANCELLED = "cancelled", _("Cancelled")

    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="encounters", verbose_name=_("patient"))
    appointment = models.OneToOneField(
        "appointments.Appointment", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="encounter", verbose_name=_("appointment"),
    )
    doctor = models.ForeignKey("doctors.Doctor", on_delete=models.CASCADE, related_name="encounters", verbose_name=_("doctor"))
    encounter_date = models.DateField(_("encounter date"), auto_now_add=True)
    chief_complaint = models.TextField(_("chief complaint"), blank=True)
    status = models.CharField(_("status"), max_length=20, choices=Status.choices, default=Status.OPEN)
    notes = models.TextField(_("notes"), blank=True)
    created_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="created_encounters", verbose_name=_("created by"),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("encounter")
        verbose_name_plural = _("encounters")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Encounter #{self.pk} — {self.patient} ({self.encounter_date})"


class VitalSign(models.Model):
    encounter = models.OneToOneField(Encounter, on_delete=models.CASCADE, related_name="vital_signs", verbose_name=_("encounter"))
    temperature = models.DecimalField(_("temperature (°C)"), max_digits=4, decimal_places=1, null=True, blank=True)
    blood_pressure_systolic = models.PositiveIntegerField(_("BP systolic (mmHg)"), null=True, blank=True)
    blood_pressure_diastolic = models.PositiveIntegerField(_("BP diastolic (mmHg)"), null=True, blank=True)
    pulse_rate = models.PositiveIntegerField(_("pulse rate (bpm)"), null=True, blank=True)
    respiratory_rate = models.PositiveIntegerField(_("respiratory rate"), null=True, blank=True)
    weight = models.DecimalField(_("weight (kg)"), max_digits=5, decimal_places=1, null=True, blank=True)
    height = models.DecimalField(_("height (cm)"), max_digits=5, decimal_places=1, null=True, blank=True)
    bmi = models.DecimalField(_("BMI"), max_digits=5, decimal_places=2, null=True, blank=True)
    oxygen_saturation = models.PositiveIntegerField(_("oxygen saturation (%)"), null=True, blank=True)
    recorded_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="recorded_vitals", verbose_name=_("recorded by"),
    )
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("vital sign")
        verbose_name_plural = _("vital signs")

    def __str__(self):
        return f"Vitals for {self.encounter}"

    def save(self, *args, **kwargs):
        if self.weight and self.height and self.height > 0:
            height_m = float(self.height) / 100
            self.bmi = round(float(self.weight) / (height_m ** 2), 2)
        super().save(*args, **kwargs)
