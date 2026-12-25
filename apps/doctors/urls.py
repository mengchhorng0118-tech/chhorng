from django.urls import path
from . import views

app_name = "doctors"

urlpatterns = [
    path("",                                    views.DoctorListView.as_view(),           name="list"),
    path("create/",                             views.DoctorCreateView.as_view(),         name="create"),
    path("<int:pk>/",                           views.DoctorDetailView.as_view(),         name="detail"),
    path("<int:pk>/edit/",                      views.DoctorUpdateView.as_view(),         name="edit"),
    path("<int:pk>/delete/",                    views.DoctorDeleteView.as_view(),         name="delete"),
    path("<int:pk>/toggle/",                    views.DoctorToggleActiveView.as_view(),   name="toggle"),
    path("<int:doctor_pk>/schedule/add/",       views.DoctorScheduleCreateView.as_view(), name="schedule_add"),
    path("schedule/<int:pk>/delete/",           views.DoctorScheduleDeleteView.as_view(), name="schedule_delete"),
]
