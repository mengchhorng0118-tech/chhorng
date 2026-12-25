from django.urls import path
from . import views

app_name = "prescriptions"

urlpatterns = [
    path("", views.PrescriptionListView.as_view(), name="list"),
    path("encounter/<int:encounter_pk>/create/", views.PrescriptionCreateView.as_view(), name="create"),
    path("<int:pk>/", views.PrescriptionDetailView.as_view(), name="detail"),
    path("<int:prescription_pk>/items/add/", views.PrescriptionItemCreateView.as_view(), name="item_add"),
]
