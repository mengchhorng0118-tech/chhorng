from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Encounter, VitalSign


class EncounterForm(forms.ModelForm):
    class Meta:
        model = Encounter
        fields = ["patient", "appointment", "doctor", "chief_complaint", "notes"]
        widgets = {
            "patient": forms.Select(attrs={"class": "form-select"}),
            "appointment": forms.Select(attrs={"class": "form-select"}),
            "doctor": forms.Select(attrs={"class": "form-select"}),
            "chief_complaint": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class VitalSignForm(forms.ModelForm):
    class Meta:
        model = VitalSign
        fields = [
            "temperature", "blood_pressure_systolic", "blood_pressure_diastolic",
            "pulse_rate", "respiratory_rate", "weight", "height", "oxygen_saturation",
        ]
        widgets = {f: forms.NumberInput(attrs={"class": "form-control"}) for f in [
            "temperature", "blood_pressure_systolic", "blood_pressure_diastolic",
            "pulse_rate", "respiratory_rate", "weight", "height", "oxygen_saturation",
        ]}
