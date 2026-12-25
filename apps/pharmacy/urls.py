from django.urls import path
from . import views

app_name = "pharmacy"

urlpatterns = [
    # Medicines
    path("medicines/",                  views.MedicineListView.as_view(),       name="medicine_list"),
    path("medicines/create/",           views.MedicineCreateView.as_view(),     name="medicine_create"),
    path("medicines/<int:pk>/",         views.MedicineDetailView.as_view(),     name="medicine_detail"),
    path("medicines/<int:pk>/edit/",    views.MedicineUpdateView.as_view(),     name="medicine_edit"),
    path("medicines/<int:pk>/delete/",  views.MedicineDeleteView.as_view(),     name="medicine_delete"),

    # Suppliers
    path("suppliers/",                  views.SupplierListView.as_view(),       name="supplier_list"),
    path("suppliers/create/",           views.SupplierCreateView.as_view(),     name="supplier_create"),
    path("suppliers/<int:pk>/edit/",    views.SupplierUpdateView.as_view(),     name="supplier_edit"),
    path("suppliers/<int:pk>/delete/",  views.SupplierDeleteView.as_view(),     name="supplier_delete"),

    # Batches (Stock In)
    path("batches/",                    views.BatchListView.as_view(),          name="batch_list"),
    path("batches/create/",             views.BatchCreateView.as_view(),        name="batch_create"),

    # Stock movements
    path("stock-movements/",            views.StockMovementListView.as_view(),  name="stock_movements"),

    # Pharmacy dashboard
    path("dashboard/",                  views.PharmacyDashboardView.as_view(), name="dashboard"),
]
