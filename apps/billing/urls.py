from django.urls import path
from . import views

app_name = "billing"

urlpatterns = [
    path("", views.InvoiceListView.as_view(), name="list"),
    path("create/", views.InvoiceCreateView.as_view(), name="create"),
    path("<int:pk>/", views.InvoiceDetailView.as_view(), name="detail"),
    path("<int:invoice_pk>/items/add/", views.InvoiceItemCreateView.as_view(), name="item_add"),
]
