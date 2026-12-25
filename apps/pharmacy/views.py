from datetime import date, timedelta
from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.db.models import Q, Sum, Count
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView, View,
)

from apps.accounts.mixins import PharmacistRequiredMixin, StaffRequiredMixin, AdminRequiredMixin
from .models import Medicine, MedicineBatch, Supplier, StockMovement
from .forms import MedicineForm, MedicineBatchForm, SupplierForm, StockMovementForm


# ═══════════════════════════════════════════════════
# PHARMACY DASHBOARD
# ═══════════════════════════════════════════════════
class PharmacyDashboardView(StaffRequiredMixin, View):
    def get(self, request):
        today = date.today()
        soon  = today + timedelta(days=30)

        all_meds = Medicine.objects.filter(is_active=True).prefetch_related("batches")
        low_stock   = [m for m in all_meds if m.is_low_stock]
        expired_batches  = MedicineBatch.objects.filter(expiry_date__lt=today).select_related("medicine")
        expiring_batches = MedicineBatch.objects.filter(expiry_date__gte=today, expiry_date__lte=soon).select_related("medicine")

        total_value = sum(
            b.quantity * b.purchase_price
            for b in MedicineBatch.objects.all()
        )

        recent_movements = (
            StockMovement.objects
            .select_related("medicine", "performed_by")
            .order_by("-created_at")[:10]
        )

        ctx = {
            "total_medicines"   : all_meds.count(),
            "low_stock_count"   : len(low_stock),
            "low_stock_list"    : low_stock[:8],
            "out_of_stock"      : sum(1 for m in all_meds if m.total_stock == 0),
            "expired_count"     : expired_batches.count(),
            "expiring_count"    : expiring_batches.count(),
            "expired_list"      : expired_batches[:5],
            "expiring_list"     : expiring_batches[:5],
            "total_value"       : total_value,
            "recent_movements"  : recent_movements,
            "total_suppliers"   : Supplier.objects.filter(is_active=True).count(),
        }
        from django.shortcuts import render
        return render(request, "pharmacy/pharmacy_dashboard.html", ctx)


# ═══════════════════════════════════════════════════
# MEDICINE
# ═══════════════════════════════════════════════════
class MedicineListView(StaffRequiredMixin, ListView):
    model = Medicine
    template_name = "pharmacy/medicine_list.html"
    context_object_name = "medicines"
    paginate_by = 20

    def get_queryset(self):
        qs = Medicine.objects.all().prefetch_related("batches")
        q    = self.request.GET.get("q", "").strip()
        cat  = self.request.GET.get("category", "")
        st   = self.request.GET.get("stock", "")
        if q:
            qs = qs.filter(
                Q(name__icontains=q) | Q(generic_name__icontains=q)
                | Q(medicine_code__icontains=q)
            )
        if cat:
            qs = qs.filter(category=cat)
        if st == "low":
            # Python filter after DB query — small dataset OK
            all_ids = [m.pk for m in qs if m.is_low_stock]
            qs = Medicine.objects.filter(pk__in=all_ids)
        elif st == "out":
            all_ids = [m.pk for m in qs if m.total_stock == 0]
            qs = Medicine.objects.filter(pk__in=all_ids)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Medicine.Category.choices
        ctx["q"]          = self.request.GET.get("q", "")
        ctx["sel_cat"]    = self.request.GET.get("category", "")
        ctx["sel_stock"]  = self.request.GET.get("stock", "")
        return ctx


class MedicineDetailView(StaffRequiredMixin, DetailView):
    model = Medicine
    template_name = "pharmacy/medicine_detail.html"
    context_object_name = "medicine"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["batches"]    = self.object.batches.order_by("expiry_date")
        ctx["movements"]  = (
            self.object.stock_movements
            .select_related("performed_by")
            .order_by("-created_at")[:20]
        )
        ctx["batch_form"] = MedicineBatchForm(initial={"medicine": self.object})
        return ctx


class MedicineCreateView(PharmacistRequiredMixin, CreateView):
    model = Medicine
    form_class = MedicineForm
    template_name = "pharmacy/medicine_form.html"
    success_url = reverse_lazy("pharmacy:medicine_list")

    def form_valid(self, form):
        messages.success(self.request, _("Medicine added to catalog."))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = _("Add Medicine")
        return ctx


class MedicineUpdateView(PharmacistRequiredMixin, UpdateView):
    model = Medicine
    form_class = MedicineForm
    template_name = "pharmacy/medicine_form.html"

    def get_success_url(self):
        return reverse_lazy("pharmacy:medicine_detail", kwargs={"pk": self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, _("Medicine updated."))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = _("Edit Medicine")
        return ctx


class MedicineDeleteView(AdminRequiredMixin, DeleteView):
    model = Medicine
    template_name = "pharmacy/medicine_confirm_delete.html"
    success_url = reverse_lazy("pharmacy:medicine_list")

    def form_valid(self, form):
        messages.success(self.request, _("Medicine deleted."))
        return super().form_valid(form)


# ═══════════════════════════════════════════════════
# SUPPLIER
# ═══════════════════════════════════════════════════
class SupplierListView(PharmacistRequiredMixin, ListView):
    model = Supplier
    template_name = "pharmacy/supplier_list.html"
    context_object_name = "suppliers"
    paginate_by = 20

    def get_queryset(self):
        qs = Supplier.objects.all()
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(phone__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "")
        return ctx


class SupplierCreateView(PharmacistRequiredMixin, CreateView):
    model = Supplier
    form_class = SupplierForm
    template_name = "pharmacy/supplier_form.html"
    success_url = reverse_lazy("pharmacy:supplier_list")

    def form_valid(self, form):
        messages.success(self.request, _("Supplier added."))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = _("Add Supplier")
        return ctx


class SupplierUpdateView(PharmacistRequiredMixin, UpdateView):
    model = Supplier
    form_class = SupplierForm
    template_name = "pharmacy/supplier_form.html"
    success_url = reverse_lazy("pharmacy:supplier_list")

    def form_valid(self, form):
        messages.success(self.request, _("Supplier updated."))
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = _("Edit Supplier")
        return ctx


class SupplierDeleteView(AdminRequiredMixin, DeleteView):
    model = Supplier
    template_name = "pharmacy/supplier_confirm_delete.html"
    success_url = reverse_lazy("pharmacy:supplier_list")

    def form_valid(self, form):
        messages.success(self.request, _("Supplier deleted."))
        return super().form_valid(form)


# ═══════════════════════════════════════════════════
# BATCHES (Stock In)
# ═══════════════════════════════════════════════════
class BatchListView(PharmacistRequiredMixin, ListView):
    model = MedicineBatch
    template_name = "pharmacy/batch_list.html"
    context_object_name = "batches"
    paginate_by = 20

    def get_queryset(self):
        return (
            MedicineBatch.objects
            .select_related("medicine", "supplier")
            .order_by("expiry_date")
        )


class BatchCreateView(PharmacistRequiredMixin, CreateView):
    model = MedicineBatch
    form_class = MedicineBatchForm
    template_name = "pharmacy/batch_form.html"
    success_url = reverse_lazy("pharmacy:batch_list")

    def form_valid(self, form):
        with transaction.atomic():
            batch = form.save()
            StockMovement.objects.create(
                medicine=batch.medicine,
                batch=batch,
                movement_type=StockMovement.MovementType.RECEIPT,
                quantity=batch.quantity,
                reference=f"Batch {batch.batch_number}",
                performed_by=self.request.user,
            )
        messages.success(self.request, _("Stock batch added and stock movement recorded."))
        return redirect(self.success_url)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page_title"] = _("Stock In — Add Batch")
        return ctx


# ═══════════════════════════════════════════════════
# STOCK MOVEMENTS
# ═══════════════════════════════════════════════════
class StockMovementListView(PharmacistRequiredMixin, ListView):
    model = StockMovement
    template_name = "pharmacy/stock_movement_list.html"
    context_object_name = "movements"
    paginate_by = 30

    def get_queryset(self):
        qs = StockMovement.objects.select_related("medicine", "batch", "performed_by").order_by("-created_at")
        q = self.request.GET.get("q", "").strip()
        mt = self.request.GET.get("type", "")
        if q:
            qs = qs.filter(medicine__name__icontains=q)
        if mt:
            qs = qs.filter(movement_type=mt)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["movement_types"] = StockMovement.MovementType.choices
        ctx["q"]   = self.request.GET.get("q", "")
        ctx["sel_type"] = self.request.GET.get("type", "")
        return ctx
