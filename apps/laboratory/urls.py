from django.urls import path
from . import views

app_name = "laboratory"

urlpatterns = [
    path("tests/", views.LabTestListView.as_view(), name="test_list"),
    path("tests/create/", views.LabTestCreateView.as_view(), name="test_create"),
    path("orders/", views.LabOrderListView.as_view(), name="order_list"),
    path("orders/encounter/<int:encounter_pk>/create/", views.LabOrderCreateView.as_view(), name="order_create"),
    path("orders/<int:order_pk>/result/add/", views.LabResultCreateView.as_view(), name="result_add"),
]
