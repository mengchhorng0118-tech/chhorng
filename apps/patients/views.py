from django.contrib import messages
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView, CreateView, UpdateView, DetailView
from apps.accounts.mixins import StaffRequiredMixin, ClinicAdminMixin
from .models import Patient
from .forms import PatientForm


class PatientListView(StaffRequiredMixin, ListView):
    model = Patient
    template_name = "patients/patient_list.html"
    context_object_name = "patients"
    paginate_by = 20

    def get_queryset(self):
        qs = Patient.objects.all()
        q = self.request.GET.get("q")
        gender = self.request.GET.get("gender")
        if q:
            qs = qs.filter(first_name__icontains=q) | qs.filter(last_name__icontains=q) | qs.filter(patient_code__icontains=q) | qs.filter(phone__icontains=q)
        if gender:
            qs = qs.filter(gender=gender)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["gender_choices"] = Patient.Gender.choices
        return ctx


class PatientDetailView(StaffRequiredMixin, DetailView):
    model = Patient
    template_name = "patients/patient_detail.html"
    context_object_name = "patient"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_object()
        ctx["appointments"] = patient.appointments.select_related("doctor").order_by("-appointment_date")[:10]
        ctx["encounters"] = patient.encounters.select_related("doctor").order_by("-encounter_date")[:10]
        return ctx


class PatientCreateView(StaffRequiredMixin, CreateView):
    model = Patient
    form_class = PatientForm
    template_name = "patients/patient_form.html"
    success_url = reverse_lazy("patients:list")

    def form_valid(self, form):
        messages.success(self.request, _("Patient registered successfully."))
        return super().form_valid(form)


class PatientUpdateView(StaffRequiredMixin, UpdateView):
    model = Patient
    form_class = PatientForm
    template_name = "patients/patient_form.html"

    def get_success_url(self):
        return reverse_lazy("patients:detail", kwargs={"pk": self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, _("Patient record updated."))
        return super().form_valid(form)
