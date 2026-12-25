from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, UpdateView, DeleteView
from apps.accounts.mixins import ClinicalStaffMixin
from apps.encounters.models import Encounter
from .models import MedicalRecord, Diagnosis
from .forms import MedicalRecordForm, DiagnosisForm


class MedicalRecordCreateView(ClinicalStaffMixin, CreateView):
    model = MedicalRecord
    form_class = MedicalRecordForm
    template_name = "medical_records/record_form.html"

    def get_encounter(self):
        return get_object_or_404(Encounter, pk=self.kwargs["encounter_pk"])

    def form_valid(self, form):
        form.instance.encounter = self.get_encounter()
        form.instance.created_by = self.request.user
        messages.success(self.request, _("Medical record added."))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("encounters:detail", kwargs={"pk": self.kwargs["encounter_pk"]})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["encounter"] = self.get_encounter()
        return ctx


class DiagnosisCreateView(ClinicalStaffMixin, CreateView):
    model = Diagnosis
    form_class = DiagnosisForm
    template_name = "medical_records/diagnosis_form.html"

    def get_encounter(self):
        return get_object_or_404(Encounter, pk=self.kwargs["encounter_pk"])

    def form_valid(self, form):
        form.instance.encounter = self.get_encounter()
        messages.success(self.request, _("Diagnosis added."))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("encounters:detail", kwargs={"pk": self.kwargs["encounter_pk"]})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["encounter"] = self.get_encounter()
        return ctx
