from django.urls import path
from . import views

app_name = "payments"

urlpatterns = [
    path("", views.PaymentListView.as_view(), name="list"),
    path("invoice/<int:invoice_pk>/pay/", views.PaymentCreateView.as_view(), name="create"),
]
