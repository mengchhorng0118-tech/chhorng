from django.db import models
from django.utils.translation import gettext_lazy as _


class Notification(models.Model):
    class NotificationType(models.TextChoices):
        APPOINTMENT = "appointment", _("Appointment")
        LOW_STOCK = "low_stock", _("Low Stock")
        LAB_RESULT = "lab_result", _("Lab Result")
        SYSTEM = "system", _("System")

    recipient = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="notifications", verbose_name=_("recipient"))
    notification_type = models.CharField(_("type"), max_length=20, choices=NotificationType.choices, default=NotificationType.SYSTEM)
    title = models.CharField(_("title"), max_length=200)
    message = models.TextField(_("message"))
    is_read = models.BooleanField(_("read"), default=False)
    link = models.CharField(_("link"), max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("notification")
        verbose_name_plural = _("notifications")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} → {self.recipient}"
