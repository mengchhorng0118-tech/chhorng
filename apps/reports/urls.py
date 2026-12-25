from django.urls import path
from . import views

app_name = "reports"

urlpatterns = [
    path("patients/", views.patient_report, name="patients"),
    path("appointments/", views.appointment_report, name="appointments"),
    path("financial/", views.financial_report, name="financial"),
    path("inventory/", views.inventory_report, name="inventory"),
]
