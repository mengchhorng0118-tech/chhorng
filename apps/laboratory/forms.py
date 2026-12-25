from django import forms
from django.utils.translation import gettext_lazy as _
from .models import LabTest, LabOrder, LabResult


class LabTestForm(forms.ModelForm):
    class Meta:
        model = LabTest
        fields = ["name", "code", "description", "normal_range", "unit", "price", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "code": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "normal_range": forms.TextInput(attrs={"class": "form-control"}),
            "unit": forms.TextInput(attrs={"class": "form-control"}),
            "price": forms.NumberInput(attrs={"class": "form-control"}),
        }


class LabOrderForm(forms.ModelForm):
    class Meta:
        model = LabOrder
        fields = ["test", "notes"]
        widgets = {
            "test": forms.Select(attrs={"class": "form-select"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }


class LabResultForm(forms.ModelForm):
    class Meta:
        model = LabResult
        fields = ["result_value", "is_abnormal", "report_file", "notes"]
        widgets = {
            "result_value": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }
