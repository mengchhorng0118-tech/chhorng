from django.db import models
from django.utils.translation import gettext_lazy as _


class MedicalRecord(models.Model):
    class RecordType(models.TextChoices):
        CLINICAL_NOTE = "clinical_note", _("Clinical Note")
        HISTORY = "history", _("Medical History")
        ALLERGY = "allergy", _("Allergy")
        SURGERY = "surgery", _("Surgery")
        CHRONIC = "chronic", _("Chronic Condition")
        OTHER = "other", _("Other")

    encounter = models.ForeignKey(
        "encounters.Encounter", on_delete=models.CASCADE,
        related_name="medical_records", verbose_name=_("encounter"),
    )
    record_type = models.CharField(_("record type"), max_length=20, choices=RecordType.choices, default=RecordType.CLINICAL_NOTE)
    notes = models.TextField(_("notes"))
    attachment = models.FileField(_("attachment"), upload_to="patient_documents/", blank=True, null=True)
    created_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="medical_records", verbose_name=_("created by"),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("medical record")
        verbose_name_plural = _("medical records")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_record_type_display()} — {self.encounter}"


class Diagnosis(models.Model):
    class DiagnosisType(models.TextChoices):
        PRIMARY = "primary", _("Primary")
        SECONDARY = "secondary", _("Secondary")

    encounter = models.ForeignKey(
        "encounters.Encounter", on_delete=models.CASCADE,
        related_name="diagnoses", verbose_name=_("encounter"),
    )
    icd_code = models.CharField(_("ICD code"), max_length=20, blank=True)
    description = models.CharField(_("description"), max_length=250)
    diagnosis_type = models.CharField(_("type"), max_length=20, choices=DiagnosisType.choices, default=DiagnosisType.PRIMARY)
    notes = models.TextField(_("notes"), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("diagnosis")
        verbose_name_plural = _("diagnoses")
        ordering = ["diagnosis_type", "icd_code"]

    def __str__(self):
        return f"{self.icd_code} {self.description}"
