from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView, CreateView
from apps.accounts.mixins import CashierRequiredMixin, StaffRequiredMixin
from apps.billing.models import Invoice
from .models import Payment
from .forms import PaymentForm


class PaymentListView(StaffRequiredMixin, ListView):
    model = Payment
    template_name = "payments/payment_list.html"
    context_object_name = "payments"
    paginate_by = 25

    def get_queryset(self):
        return Payment.objects.select_related("invoice__patient", "received_by").order_by("-paid_at")


class PaymentCreateView(CashierRequiredMixin, CreateView):
    model = Payment
    form_class = PaymentForm
    template_name = "payments/payment_form.html"

    def get_invoice(self):
        return get_object_or_404(Invoice, pk=self.kwargs["invoice_pk"])

    def form_valid(self, form):
        invoice = self.get_invoice()
        with transaction.atomic():
            form.instance.invoice = invoice
            form.instance.received_by = self.request.user
            messages.success(self.request, _("Payment recorded successfully."))
            return super().form_valid(form)

    def get_success_url(self):
        return reverse("billing:detail", kwargs={"pk": self.kwargs["invoice_pk"]})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["invoice"] = self.get_invoice()
        return ctx
