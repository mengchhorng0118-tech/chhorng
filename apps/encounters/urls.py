from django.urls import path
from . import views

app_name = "encounters"

urlpatterns = [
    path("", views.EncounterListView.as_view(), name="list"),
    path("create/", views.EncounterCreateView.as_view(), name="create"),
    path("<int:pk>/", views.EncounterDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.EncounterUpdateView.as_view(), name="edit"),
    path("<int:encounter_pk>/vitals/add/", views.VitalSignCreateView.as_view(), name="vitals_add"),
]
