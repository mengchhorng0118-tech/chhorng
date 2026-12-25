from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView, CreateView, DetailView, UpdateView
from apps.accounts.mixins import DoctorRequiredMixin, StaffRequiredMixin
from apps.encounters.models import Encounter
from .models import Prescription, PrescriptionItem
from .forms import PrescriptionForm, PrescriptionItemForm


class PrescriptionListView(StaffRequiredMixin, ListView):
    model = Prescription
    template_name = "prescriptions/prescription_list.html"
    context_object_name = "prescriptions"
    paginate_by = 20

    def get_queryset(self):
        return Prescription.objects.select_related("encounter__patient", "prescribed_by__user").order_by("-created_at")


class PrescriptionDetailView(StaffRequiredMixin, DetailView):
    model = Prescription
    template_name = "prescriptions/prescription_detail.html"
    context_object_name = "prescription"


class PrescriptionCreateView(DoctorRequiredMixin, CreateView):
    model = Prescription
    form_class = PrescriptionForm
    template_name = "prescriptions/prescription_form.html"

    def get_encounter(self):
        return get_object_or_404(Encounter, pk=self.kwargs["encounter_pk"])

    def form_valid(self, form):
        encounter = self.get_encounter()
        form.instance.encounter = encounter
        form.instance.prescribed_by = self.request.user.doctor_profile
        messages.success(self.request, _("Prescription created."))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("prescriptions:detail", kwargs={"pk": self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["encounter"] = self.get_encounter()
        return ctx


class PrescriptionItemCreateView(DoctorRequiredMixin, CreateView):
    model = PrescriptionItem
    form_class = PrescriptionItemForm
    template_name = "prescriptions/item_form.html"

    def get_prescription(self):
        return get_object_or_404(Prescription, pk=self.kwargs["prescription_pk"])

    def form_valid(self, form):
        form.instance.prescription = self.get_prescription()
        messages.success(self.request, _("Medicine added to prescription."))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("prescriptions:detail", kwargs={"pk": self.kwargs["prescription_pk"]})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["prescription"] = self.get_prescription()
        return ctx
