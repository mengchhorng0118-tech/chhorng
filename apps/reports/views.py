import io
from datetime import date
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.translation import gettext_lazy as _
from apps.accounts.mixins import AdminRequiredMixin, StaffRequiredMixin
from apps.patients.models import Patient
from apps.appointments.models import Appointment
from apps.billing.models import Invoice
from apps.pharmacy.models import Medicine


class ReportBaseView(AdminRequiredMixin):
    pass


def get_date_range(request):
    date_from = request.GET.get("date_from", str(date.today().replace(day=1)))
    date_to = request.GET.get("date_to", str(date.today()))
    return date_from, date_to


def patient_report(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    date_from, date_to = get_date_range(request)
    patients = Patient.objects.filter(created_at__date__gte=date_from, created_at__date__lte=date_to)

    if request.GET.get("export") == "excel":
        return export_patients_excel(patients)

    return render(request, "reports/patient_report.html", {
        "patients": patients, "date_from": date_from, "date_to": date_to,
    })


def appointment_report(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    date_from, date_to = get_date_range(request)
    appointments = Appointment.objects.filter(
        appointment_date__gte=date_from, appointment_date__lte=date_to
    ).select_related("patient", "doctor__user")

    return render(request, "reports/appointment_report.html", {
        "appointments": appointments, "date_from": date_from, "date_to": date_to,
        "status_choices": Appointment.Status.choices,
    })


def financial_report(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    date_from, date_to = get_date_range(request)
    invoices = Invoice.objects.filter(
        created_at__date__gte=date_from, created_at__date__lte=date_to
    ).select_related("patient")
    total_revenue = sum(inv.total for inv in invoices if inv.status == "paid")

    if request.GET.get("export") == "pdf":
        return export_financial_pdf(invoices, date_from, date_to, total_revenue)

    return render(request, "reports/financial_report.html", {
        "invoices": invoices, "total_revenue": total_revenue,
        "date_from": date_from, "date_to": date_to,
    })


def inventory_report(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    medicines = Medicine.objects.filter(is_active=True)
    low_stock = [m for m in medicines if m.is_low_stock]
    return render(request, "reports/inventory_report.html", {
        "medicines": medicines, "low_stock": low_stock,
    })


def export_patients_excel(patients):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Patients"
    headers = ["Code", "First Name", "Last Name", "Gender", "DOB", "Phone", "Email", "Registered"]
    ws.append(headers)
    for p in patients:
        ws.append([p.patient_code, p.first_name, p.last_name, p.get_gender_display(),
                   str(p.date_of_birth), p.phone, p.email, str(p.created_at.date())])
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    response = HttpResponse(output.read(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = "attachment; filename=patients_report.xlsx"
    return response


def export_financial_pdf(invoices, date_from, date_to, total_revenue):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, 800, "MediCare Clinic — Financial Report")
    p.setFont("Helvetica", 12)
    p.drawString(50, 775, f"Period: {date_from} to {date_to}")
    p.drawString(50, 755, f"Total Revenue: ${total_revenue}")
    y = 720
    p.setFont("Helvetica-Bold", 10)
    p.drawString(50, y, "Invoice No")
    p.drawString(200, y, "Patient")
    p.drawString(350, y, "Total")
    p.drawString(450, y, "Status")
    y -= 20
    p.setFont("Helvetica", 9)
    for inv in invoices[:50]:
        p.drawString(50, y, inv.invoice_number)
        p.drawString(200, y, inv.patient.get_full_name()[:25])
        p.drawString(350, y, str(inv.total))
        p.drawString(450, y, inv.status)
        y -= 15
        if y < 50:
            p.showPage()
            y = 800
    p.save()
    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = "attachment; filename=financial_report.pdf"
    return response
