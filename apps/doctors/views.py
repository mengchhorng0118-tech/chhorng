from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView, View,
)

from apps.accounts.mixins import AdminRequiredMixin, StaffRequiredMixin
from apps.departments.models import Department

from .forms import DoctorForm, DoctorScheduleForm
from .models import Doctor, DoctorSchedule


# ── List ─────────────────────────────────────────────────────────────
class DoctorListView(StaffRequiredMixin, ListView):
    model = Doctor
    template_name = "doctors/doctor_list.html"
    context_object_name = "doctors"
    paginate_by = 15

    def get_queryset(self):
        qs = Doctor.objects.select_related("user", "department").order_by(
            "user__first_name"
        )
        q    = self.request.GET.get("q", "").strip()
        dept = self.request.GET.get("department", "")
        status = self.request.GET.get("status", "")

        if q:
            qs = qs.filter(
                Q(user__first_name__icontains=q)
                | Q(user__last_name__icontains=q)
                | Q(doctor_code__icontains=q)
                | Q(specialization__icontains=q)
            )
        if dept:
            qs = qs.filter(department_id=dept)
        if status == "active":
            qs = qs.filter(is_active=True)
        elif status == "inactive":
            qs = qs.filter(is_active=False)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["departments"]    = Department.objects.filter(is_active=True)
        ctx["total"]          = Doctor.objects.count()
        ctx["active_count"]   = Doctor.objects.filter(is_active=True).count()
        ctx["inactive_count"] = Doctor.objects.filter(is_active=False).count()
        ctx["q"]              = self.request.GET.get("q", "")
        ctx["sel_dept"]       = self.request.GET.get("department", "")
        ctx["sel_status"]     = self.request.GET.get("status", "")
        return ctx


# ── Detail ───────────────────────────────────────────────────────────
class DoctorDetailView(StaffRequiredMixin, DetailView):
    model = Doctor
    template_name = "doctors/doctor_detail.html"
    context_object_name = "doctor"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["schedules"] = self.object.schedules.order_by("day_of_week")
        ctx["schedule_form"] = DoctorScheduleForm()
        ctx["day_choices"] = DoctorSchedule.DayOfWeek.choices
        from apps.appointments.models import Appointment
        ctx["recent_appointments"] = (
            Appointment.objects
            .filter(doctor=self.object)
            .select_related("patient")
            .order_by("-appointment_date", "-start_time")[:10]
        )
        return ctx


# ── Create ───────────────────────────────────────────────────────────
class DoctorCreateView(AdminRequiredMixin, CreateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "doctors/doctor_form.html"
    success_url = reverse_lazy("doctors:list")

    def form_valid(self, form):
        messages.success(self.request, _("Doctor created successfully."))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = _("Add Doctor")
        return ctx


# ── Update ───────────────────────────────────────────────────────────
class DoctorUpdateView(AdminRequiredMixin, UpdateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "doctors/doctor_form.html"

    def get_success_url(self):
        return reverse_lazy("doctors:detail", kwargs={"pk": self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, _("Doctor updated successfully."))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = _("Edit Doctor")
        return ctx


# ── Delete ───────────────────────────────────────────────────────────
class DoctorDeleteView(AdminRequiredMixin, DeleteView):
    model = Doctor
    template_name = "doctors/doctor_confirm_delete.html"
    success_url = reverse_lazy("doctors:list")

    def form_valid(self, form):
        messages.success(self.request, _("Doctor deleted."))
        return super().form_valid(form)


# ── Toggle active ─────────────────────────────────────────────────────
class DoctorToggleActiveView(AdminRequiredMixin, View):
    def post(self, request, pk):
        doctor = get_object_or_404(Doctor, pk=pk)
        doctor.is_active = not doctor.is_active
        doctor.save(update_fields=["is_active"])
        status = _("activated") if doctor.is_active else _("deactivated")
        messages.success(request, f"Dr. {doctor.user.get_full_name()} {status}.")
        return redirect("doctors:detail", pk=pk)


# ── Schedule add ─────────────────────────────────────────────────────
class DoctorScheduleCreateView(AdminRequiredMixin, View):
    def post(self, request, doctor_pk):
        doctor = get_object_or_404(Doctor, pk=doctor_pk)
        form = DoctorScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.doctor = doctor
            schedule.save()
            messages.success(request, _("Schedule added."))
        else:
            messages.error(request, _("Invalid schedule data."))
        return redirect("doctors:detail", pk=doctor_pk)


# ── Schedule delete ───────────────────────────────────────────────────
class DoctorScheduleDeleteView(AdminRequiredMixin, View):
    def post(self, request, pk):
        schedule = get_object_or_404(DoctorSchedule, pk=pk)
        doctor_pk = schedule.doctor.pk
        schedule.delete()
        messages.success(request, _("Schedule removed."))
        return redirect("doctors:detail", pk=doctor_pk)
