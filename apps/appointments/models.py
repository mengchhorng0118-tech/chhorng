from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        CONFIRMED = "confirmed", _("Confirmed")
        CHECKED_IN = "checked_in", _("Checked In")
        COMPLETED = "completed", _("Completed")
        CANCELLED = "cancelled", _("Cancelled")
        NO_SHOW = "no_show", _("No Show")

    appointment_code = models.CharField(_("appointment code"), max_length=20, unique=True, editable=False)
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="appointments", verbose_name=_("patient"))
    doctor = models.ForeignKey("doctors.Doctor", on_delete=models.CASCADE, related_name="appointments", verbose_name=_("doctor"))
    appointment_date = models.DateField(_("appointment date"))
    start_time = models.TimeField(_("start time"))
    end_time = models.TimeField(_("end time"))
    status = models.CharField(_("status"), max_length=20, choices=Status.choices, default=Status.PENDING)
    reason = models.TextField(_("reason for visit"), blank=True)
    notes = models.TextField(_("notes"), blank=True)
    booked_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="booked_appointments", verbose_name=_("booked by"),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("appointment")
        verbose_name_plural = _("appointments")
        ordering = ["-appointment_date", "-start_time"]

    def __str__(self):
        return f"{self.appointment_code} — {self.patient} with {self.doctor}"

    def save(self, *args, **kwargs):
        if not self.appointment_code:
            last = Appointment.objects.order_by("id").last()
            next_id = (last.id + 1) if last else 1
            self.appointment_code = f"APT{next_id:06d}"
        super().save(*args, **kwargs)

    def clean(self):
        # Conflict check: same doctor, same date, overlapping time, not cancelled
        if self.doctor_id and self.appointment_date and self.start_time and self.end_time:
            conflicts = Appointment.objects.filter(
                doctor=self.doctor,
                appointment_date=self.appointment_date,
                status__in=[self.Status.PENDING, self.Status.CONFIRMED, self.Status.CHECKED_IN],
                start_time__lt=self.end_time,
                end_time__gt=self.start_time,
            ).exclude(pk=self.pk)
            if conflicts.exists():
                raise ValidationError(_("This doctor already has an appointment during the selected time slot."))
