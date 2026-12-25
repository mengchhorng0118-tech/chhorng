from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView, CreateView, UpdateView, DetailView
from apps.accounts.mixins import StaffRequiredMixin
from .models import Appointment
from .forms import AppointmentForm, AppointmentStatusForm
import datetime


class AppointmentListView(StaffRequiredMixin, ListView):
    model = Appointment
    template_name = "appointments/appointment_list.html"
    context_object_name = "appointments"
    paginate_by = 25

    def get_queryset(self):
        qs = Appointment.objects.select_related("patient", "doctor__user")
        date_str = self.request.GET.get("date")
        status = self.request.GET.get("status")
        doctor = self.request.GET.get("doctor")
        q = self.request.GET.get("q")
        if date_str:
            qs = qs.filter(appointment_date=date_str)
        if status:
            qs = qs.filter(status=status)
        if doctor:
            qs = qs.filter(doctor_id=doctor)
        if q:
            qs = qs.filter(patient__first_name__icontains=q) | qs.filter(patient__last_name__icontains=q) | qs.filter(appointment_code__icontains=q)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["today"] = datetime.date.today()
        ctx["status_choices"] = Appointment.Status.choices
        return ctx


class AppointmentDetailView(StaffRequiredMixin, DetailView):
    model = Appointment
    template_name = "appointments/appointment_detail.html"
    context_object_name = "appointment"


class AppointmentCreateView(StaffRequiredMixin, CreateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = "appointments/appointment_form.html"
    success_url = reverse_lazy("appointments:list")

    def form_valid(self, form):
        form.instance.booked_by = self.request.user
        messages.success(self.request, _("Appointment booked successfully."))
        return super().form_valid(form)


class AppointmentUpdateView(StaffRequiredMixin, UpdateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = "appointments/appointment_form.html"
    success_url = reverse_lazy("appointments:list")

    def form_valid(self, form):
        messages.success(self.request, _("Appointment updated."))
        return super().form_valid(form)


class AppointmentStatusUpdateView(StaffRequiredMixin, UpdateView):
    model = Appointment
    form_class = AppointmentStatusForm
    template_name = "appointments/appointment_status_form.html"
    success_url = reverse_lazy("appointments:list")

    def form_valid(self, form):
        messages.success(self.request, _("Appointment status updated."))
        return super().form_valid(form)
