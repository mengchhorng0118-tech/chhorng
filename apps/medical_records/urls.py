from django.urls import path
from . import views

app_name = "medical_records"

urlpatterns = [
    path("encounter/<int:encounter_pk>/add/", views.MedicalRecordCreateView.as_view(), name="add"),
    path("encounter/<int:encounter_pk>/diagnosis/add/", views.DiagnosisCreateView.as_view(), name="diagnosis_add"),
]
