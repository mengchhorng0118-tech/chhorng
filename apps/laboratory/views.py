from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy, reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView, CreateView, DetailView, UpdateView
from apps.accounts.mixins import LabTechnicianRequiredMixin, StaffRequiredMixin
from apps.encounters.models import Encounter
from .models import LabTest, LabOrder, LabResult
from .forms import LabTestForm, LabOrderForm, LabResultForm


class LabTestListView(StaffRequiredMixin, ListView):
    model = LabTest
    template_name = "laboratory/test_list.html"
    context_object_name = "tests"


class LabTestCreateView(LabTechnicianRequiredMixin, CreateView):
    model = LabTest
    form_class = LabTestForm
    template_name = "laboratory/test_form.html"
    success_url = reverse_lazy("laboratory:test_list")

    def form_valid(self, form):
        messages.success(self.request, _("Lab test added."))
        return super().form_valid(form)


class LabOrderListView(StaffRequiredMixin, ListView):
    model = LabOrder
    template_name = "laboratory/order_list.html"
    context_object_name = "orders"
    paginate_by = 25

    def get_queryset(self):
        return LabOrder.objects.select_related("encounter__patient", "test", "ordered_by__user").order_by("-ordered_at")


class LabOrderCreateView(StaffRequiredMixin, CreateView):
    model = LabOrder
    form_class = LabOrderForm
    template_name = "laboratory/order_form.html"

    def get_encounter(self):
        return get_object_or_404(Encounter, pk=self.kwargs["encounter_pk"])

    def form_valid(self, form):
        encounter = self.get_encounter()
        form.instance.encounter = encounter
        form.instance.ordered_by = self.request.user.doctor_profile
        messages.success(self.request, _("Lab order created."))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("encounters:detail", kwargs={"pk": self.kwargs["encounter_pk"]})


class LabResultCreateView(LabTechnicianRequiredMixin, CreateView):
    model = LabResult
    form_class = LabResultForm
    template_name = "laboratory/result_form.html"

    def get_order(self):
        return get_object_or_404(LabOrder, pk=self.kwargs["order_pk"])

    def form_valid(self, form):
        order = self.get_order()
        form.instance.order = order
        form.instance.performed_by = self.request.user
        order.status = LabOrder.Status.COMPLETED
        order.save()
        messages.success(self.request, _("Lab result entered."))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("laboratory:order_list")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["order"] = self.get_order()
        return ctx
