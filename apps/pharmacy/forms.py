from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Medicine, MedicineBatch, Supplier, StockMovement


class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = ["name", "generic_name", "category", "unit", "description", "reorder_level", "is_active"]
        widgets = {f: forms.TextInput(attrs={"class": "form-control"}) for f in ["name", "generic_name", "unit"]}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].widget.attrs["class"] = "form-select"
        self.fields["description"].widget = forms.Textarea(attrs={"class": "form-control", "rows": 3})
        self.fields["reorder_level"].widget = forms.NumberInput(attrs={"class": "form-control"})


class MedicineBatchForm(forms.ModelForm):
    class Meta:
        model = MedicineBatch
        fields = ["medicine", "supplier", "batch_number", "quantity", "purchase_price", "selling_price", "manufactured_date", "expiry_date"]
        widgets = {
            "medicine": forms.Select(attrs={"class": "form-select"}),
            "supplier": forms.Select(attrs={"class": "form-select"}),
            "batch_number": forms.TextInput(attrs={"class": "form-control"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control"}),
            "purchase_price": forms.NumberInput(attrs={"class": "form-control"}),
            "selling_price": forms.NumberInput(attrs={"class": "form-control"}),
            "manufactured_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "expiry_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ["name", "contact_person", "phone", "email", "address", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "contact_person": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class StockMovementForm(forms.ModelForm):
    class Meta:
        model = StockMovement
        fields = ["medicine", "batch", "movement_type", "quantity", "reference", "notes"]
        widgets = {
            "medicine": forms.Select(attrs={"class": "form-select"}),
            "batch": forms.Select(attrs={"class": "form-select"}),
            "movement_type": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control"}),
            "reference": forms.TextInput(attrs={"class": "form-control"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }
