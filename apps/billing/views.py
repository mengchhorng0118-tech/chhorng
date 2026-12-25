from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy, reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView, CreateView, DetailView, UpdateView
from apps.accounts.mixins import CashierRequiredMixin, StaffRequiredMixin
from .models import Invoice, InvoiceItem
from .forms import InvoiceForm, InvoiceItemForm


class InvoiceListView(StaffRequiredMixin, ListView):
    model = Invoice
    template_name = "billing/invoice_list.html"
    context_object_name = "invoices"
    paginate_by = 25

    def get_queryset(self):
        qs = Invoice.objects.select_related("patient")
        status = self.request.GET.get("status")
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["status_choices"] = Invoice.Status.choices
        return ctx


class InvoiceDetailView(StaffRequiredMixin, DetailView):
    model = Invoice
    template_name = "billing/invoice_detail.html"
    context_object_name = "invoice"


class InvoiceCreateView(CashierRequiredMixin, CreateView):
    model = Invoice
    form_class = InvoiceForm
    template_name = "billing/invoice_form.html"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, _("Invoice created."))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("billing:detail", kwargs={"pk": self.object.pk})


class InvoiceItemCreateView(CashierRequiredMixin, CreateView):
    model = InvoiceItem
    form_class = InvoiceItemForm
    template_name = "billing/item_form.html"

    def get_invoice(self):
        return get_object_or_404(Invoice, pk=self.kwargs["invoice_pk"])

    def form_valid(self, form):
        form.instance.invoice = self.get_invoice()
        messages.success(self.request, _("Item added to invoice."))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("billing:detail", kwargs={"pk": self.kwargs["invoice_pk"]})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["invoice"] = self.get_invoice()
        return ctx
