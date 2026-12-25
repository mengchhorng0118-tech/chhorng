from django import forms
from django.utils.translation import gettext_lazy as _
from apps.accounts.models import User, Role
from .models import Doctor, DoctorSchedule


SPECIALIZATION_CHOICES = [
    ("",                        _("Select Specialization")),
    ("General Practitioner",    _("General Practitioner")),
    ("Cardiologist",            _("Cardiologist")),
    ("Pediatrician",            _("Pediatrician")),
    ("Dermatologist",           _("Dermatologist")),
    ("Neurologist",             _("Neurologist")),
    ("Orthopedic Surgeon",      _("Orthopedic Surgeon")),
    ("Ophthalmologist",         _("Ophthalmologist")),
    ("Dentist",                 _("Dentist")),
    ("ENT Specialist",          _("ENT Specialist")),
    ("Radiologist",             _("Radiologist")),
    ("Obstetrician & Gynecologist", _("Obstetrician & Gynecologist")),
    ("Urologist",               _("Urologist")),
    ("Gastroenterologist",      _("Gastroenterologist")),
    ("Pulmonologist",           _("Pulmonologist")),
    ("Endocrinologist",         _("Endocrinologist")),
    ("Oncologist",              _("Oncologist")),
    ("Psychiatrist",            _("Psychiatrist")),
    ("Anesthesiologist",        _("Anesthesiologist")),
    ("Emergency Medicine",      _("Emergency Medicine")),
    ("Other",                   _("Other")),
]


class DoctorForm(forms.ModelForm):
    specialization = forms.ChoiceField(
        choices=SPECIALIZATION_CHOICES,
        widget=forms.Select(attrs={"class": "mc-form-select"}),
        label=_("Specialization"),
    )

    class Meta:
        model = Doctor
        fields = [
            "user", "department", "specialization",
            "qualification", "bio", "consultation_fee",
            "photo", "is_active",
        ]
        widgets = {
            "user":             forms.Select(attrs={"class": "mc-form-select"}),
            "department":       forms.Select(attrs={"class": "mc-form-select"}),
            "qualification":    forms.TextInput(attrs={"class": "mc-form-input", "placeholder": _("e.g. MBBS, MD, PhD")}),
            "bio":              forms.Textarea(attrs={"class": "mc-form-input", "rows": 4, "placeholder": _("Brief professional biography...")}),
            "consultation_fee": forms.NumberInput(attrs={"class": "mc-form-input", "step": "0.01", "min": "0"}),
            "photo":            forms.FileInput(attrs={"class": "mc-form-file", "accept": "image/*"}),
            "is_active":        forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "user":             _("Linked User Account"),
            "department":       _("Department"),
            "qualification":    _("Qualifications"),
            "bio":              _("Biography"),
            "consultation_fee": _("Consultation Fee ($)"),
            "photo":            _("Profile Photo"),
            "is_active":        _("Active Status"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show users with doctor role
        self.fields["user"].queryset = User.objects.filter(role=Role.DOCTOR).order_by(
            "first_name", "last_name"
        )
        self.fields["user"].empty_label = _("Select Doctor Account")
        self.fields["department"].empty_label = _("Select Department")
        # Allow free-text specialization if "Other" chosen
        self.fields["specialization"].required = True

        # If editing and current specialization not in list, add it
        if self.instance and self.instance.pk:
            existing = self.instance.specialization
            known = [c[0] for c in SPECIALIZATION_CHOICES]
            if existing and existing not in known:
                choices = list(SPECIALIZATION_CHOICES)
                choices.append((existing, existing))
                self.fields["specialization"].choices = choices
                self.initial["specialization"] = existing


class DoctorScheduleForm(forms.ModelForm):
    class Meta:
        model = DoctorSchedule
        fields = ["day_of_week", "start_time", "end_time", "slot_duration", "is_available"]
        widgets = {
            "day_of_week":    forms.Select(attrs={"class": "mc-form-select"}),
            "start_time":     forms.TimeInput(attrs={"class": "mc-form-input", "type": "time"}),
            "end_time":       forms.TimeInput(attrs={"class": "mc-form-input", "type": "time"}),
            "slot_duration":  forms.NumberInput(attrs={"class": "mc-form-input", "min": "5", "max": "120"}),
            "is_available":   forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "day_of_week":   _("Day"),
            "start_time":    _("Start"),
            "end_time":      _("End"),
            "slot_duration": _("Slot (min)"),
            "is_available":  _("Available"),
        }
