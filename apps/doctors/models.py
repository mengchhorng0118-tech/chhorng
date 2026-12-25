from django.db import models
from django.utils.translation import gettext_lazy as _


class Doctor(models.Model):
    user = models.OneToOneField(
        "accounts.User", on_delete=models.CASCADE,
        related_name="doctor_profile", verbose_name=_("user"),
    )
    doctor_code = models.CharField(_("doctor code"), max_length=20, unique=True)
    department = models.ForeignKey(
        "departments.Department", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="doctors",
        verbose_name=_("department"),
    )
    specialization = models.CharField(_("specialization"), max_length=150)
    qualification = models.CharField(_("qualification"), max_length=250, blank=True)
    bio = models.TextField(_("bio"), blank=True)
    consultation_fee = models.DecimalField(_("consultation fee"), max_digits=10, decimal_places=2, default=0)
    photo = models.ImageField(_("photo"), upload_to="doctors/", blank=True, null=True)
    is_active = models.BooleanField(_("active"), default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("doctor")
        verbose_name_plural = _("doctors")
        ordering = ["user__first_name"]

    def __str__(self):
        return f"Dr. {self.user.get_full_name()}"

    def save(self, *args, **kwargs):
        if not self.doctor_code:
            last = Doctor.objects.order_by("id").last()
            next_id = (last.id + 1) if last else 1
            self.doctor_code = f"DR{next_id:04d}"
        super().save(*args, **kwargs)


class DoctorSchedule(models.Model):
    class DayOfWeek(models.IntegerChoices):
        MONDAY = 1, _("Monday")
        TUESDAY = 2, _("Tuesday")
        WEDNESDAY = 3, _("Wednesday")
        THURSDAY = 4, _("Thursday")
        FRIDAY = 5, _("Friday")
        SATURDAY = 6, _("Saturday")
        SUNDAY = 7, _("Sunday")

    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="schedules", verbose_name=_("doctor"))
    day_of_week = models.IntegerField(_("day of week"), choices=DayOfWeek.choices)
    start_time = models.TimeField(_("start time"))
    end_time = models.TimeField(_("end time"))
    slot_duration = models.PositiveIntegerField(_("slot duration (minutes)"), default=30)
    is_available = models.BooleanField(_("available"), default=True)

    class Meta:
        verbose_name = _("doctor schedule")
        verbose_name_plural = _("doctor schedules")
        unique_together = ["doctor", "day_of_week"]
        ordering = ["doctor", "day_of_week"]

    def __str__(self):
        return f"{self.doctor} - {self.get_day_of_week_display()}"
