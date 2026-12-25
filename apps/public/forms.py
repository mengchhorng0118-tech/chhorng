from django import forms
from django.utils.translation import gettext_lazy as _
from apps.appointments.models import Appointment
from apps.patients.models import Patient
from apps.doctors.models import Doctor


class PublicAppointmentForm(forms.Form):
    first_name = forms.CharField(label=_("First Name"), max_length=100, widget=forms.TextInput(attrs={"class": "form-control"}))
    last_name = forms.CharField(label=_("Last Name"), max_length=100, widget=forms.TextInput(attrs={"class": "form-control"}))
    phone = forms.CharField(label=_("Phone"), max_length=20, widget=forms.TextInput(attrs={"class": "form-control"}))
    email = forms.EmailField(label=_("Email"), required=False, widget=forms.EmailInput(attrs={"class": "form-control"}))
    doctor = forms.ModelChoiceField(
        label=_("Doctor"), queryset=Doctor.objects.filter(is_active=True),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    appointment_date = forms.DateField(label=_("Preferred Date"), widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}))
    start_time = forms.TimeField(label=_("Preferred Time"), widget=forms.TimeInput(attrs={"class": "form-control", "type": "time"}))
    reason = forms.CharField(label=_("Reason for Visit"), required=False, widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}))

    def save(self):
        data = self.cleaned_data
        # Find or create patient by phone
        patient, _ = Patient.objects.get_or_create(
            phone=data["phone"],
            defaults={
                "first_name": data["first_name"],
                "last_name": data["last_name"],
                "email": data.get("email", ""),
                "date_of_birth": "2000-01-01",
                "gender": "O",
            }
        )
        import datetime
        end_time = (datetime.datetime.combine(datetime.date.today(), data["start_time"]) + datetime.timedelta(minutes=30)).time()
        Appointment.objects.create(
            patient=patient,
            doctor=data["doctor"],
            appointment_date=data["appointment_date"],
            start_time=data["start_time"],
            end_time=end_time,
            reason=data.get("reason", ""),
            status="pending",
        )


class ContactForm(forms.Form):
    name = forms.CharField(label=_("Your Name"), max_length=150, widget=forms.TextInput(attrs={"class": "form-control"}))
    email = forms.EmailField(label=_("Email"), widget=forms.EmailInput(attrs={"class": "form-control"}))
    phone = forms.CharField(label=_("Phone"), max_length=20, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
    subject = forms.CharField(label=_("Subject"), max_length=200, widget=forms.TextInput(attrs={"class": "form-control"}))
    message = forms.CharField(label=_("Message"), widget=forms.Textarea(attrs={"class": "form-control", "rows": 5}))
