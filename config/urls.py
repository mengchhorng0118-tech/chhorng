from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns

urlpatterns = [
    path("i18n/", include("django.conf.urls.i18n")),
]

urlpatterns += i18n_patterns(
    path("admin/", admin.site.urls),
    path("", include("apps.public.urls", namespace="public")),
    path("accounts/", include("apps.accounts.urls", namespace="accounts")),
    path("dashboard/", include("apps.dashboard.urls", namespace="dashboard")),
    path("patients/", include("apps.patients.urls", namespace="patients")),
    path("doctors/", include("apps.doctors.urls", namespace="doctors")),
    path("departments/", include("apps.departments.urls", namespace="departments")),
    path("appointments/", include("apps.appointments.urls", namespace="appointments")),
    path("encounters/", include("apps.encounters.urls", namespace="encounters")),
    path("medical-records/", include("apps.medical_records.urls", namespace="medical_records")),
    path("prescriptions/", include("apps.prescriptions.urls", namespace="prescriptions")),
    path("pharmacy/", include("apps.pharmacy.urls", namespace="pharmacy")),
    path("laboratory/", include("apps.laboratory.urls", namespace="laboratory")),
    path("billing/", include("apps.billing.urls", namespace="billing")),
    path("payments/", include("apps.payments.urls", namespace="payments")),
    path("reports/", include("apps.reports.urls", namespace="reports")),
    path("notifications/", include("apps.notifications.urls", namespace="notifications")),
    path("audit-logs/", include("apps.audit_logs.urls", namespace="audit_logs")),
    prefix_default_language=False,
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
