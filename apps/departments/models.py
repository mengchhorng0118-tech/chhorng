from django.db import models
from django.utils.translation import gettext_lazy as _


class Department(models.Model):
    name = models.CharField(_("department name"), max_length=150, unique=True)
    name_km = models.CharField(_("name (Khmer)"), max_length=150, blank=True)
    description = models.TextField(_("description"), blank=True)
    head_doctor = models.ForeignKey(
        "doctors.Doctor", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="headed_department",
        verbose_name=_("head doctor"),
    )
    is_active = models.BooleanField(_("active"), default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("department")
        verbose_name_plural = _("departments")
        ordering = ["name"]

    def __str__(self):
        return self.name
