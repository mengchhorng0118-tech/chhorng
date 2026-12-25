from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView, CreateView, UpdateView, DetailView
from apps.accounts.mixins import ClinicalStaffMixin, StaffRequiredMixin
from .models import Encounter, VitalSign
from .forms import EncounterForm, VitalSignForm


class EncounterListView(StaffRequiredMixin, ListView):
    model = Encounter
    template_name = "encounters/encounter_list.html"
    context_object_name = "encounters"
    paginate_by = 20

    def get_queryset(self):
        return Encounter.objects.select_related("patient", "doctor__user").order_by("-created_at")


class EncounterDetailView(StaffRequiredMixin, DetailView):
    model = Encounter
    template_name = "encounters/encounter_detail.html"
    context_object_name = "encounter"


class EncounterCreateView(StaffRequiredMixin, CreateView):
    model = Encounter
    form_class = EncounterForm
    template_name = "encounters/encounter_form.html"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, _("Encounter created."))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("encounters:detail", kwargs={"pk": self.object.pk})


class EncounterUpdateView(ClinicalStaffMixin, UpdateView):
    model = Encounter
    form_class = EncounterForm
    template_name = "encounters/encounter_form.html"

    def get_success_url(self):
        return reverse("encounters:detail", kwargs={"pk": self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, _("Encounter updated."))
        return super().form_valid(form)


class VitalSignCreateView(ClinicalStaffMixin, CreateView):
    model = VitalSign
    form_class = VitalSignForm
    template_name = "encounters/vital_sign_form.html"

    def get_encounter(self):
        return get_object_or_404(Encounter, pk=self.kwargs["encounter_pk"])

    def form_valid(self, form):
        form.instance.encounter = self.get_encounter()
        form.instance.recorded_by = self.request.user
        messages.success(self.request, _("Vital signs recorded."))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("encounters:detail", kwargs={"pk": self.kwargs["encounter_pk"]})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["encounter"] = self.get_encounter()
        return ctx
