from django.contrib import messages
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from apps.accounts.mixins import AdminRequiredMixin
from .models import Department
from .forms import DepartmentForm


class DepartmentListView(AdminRequiredMixin, ListView):
    model = Department
    template_name = "departments/department_list.html"
    context_object_name = "departments"


class DepartmentCreateView(AdminRequiredMixin, CreateView):
    model = Department
    form_class = DepartmentForm
    template_name = "departments/department_form.html"
    success_url = reverse_lazy("departments:list")

    def form_valid(self, form):
        messages.success(self.request, _("Department created successfully."))
        return super().form_valid(form)


class DepartmentUpdateView(AdminRequiredMixin, UpdateView):
    model = Department
    form_class = DepartmentForm
    template_name = "departments/department_form.html"
    success_url = reverse_lazy("departments:list")

    def form_valid(self, form):
        messages.success(self.request, _("Department updated successfully."))
        return super().form_valid(form)


class DepartmentDeleteView(AdminRequiredMixin, DeleteView):
    model = Department
    template_name = "departments/department_confirm_delete.html"
    success_url = reverse_lazy("departments:list")

    def form_valid(self, form):
        messages.success(self.request, _("Department deleted."))
        return super().form_valid(form)
