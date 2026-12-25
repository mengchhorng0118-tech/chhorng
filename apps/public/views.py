from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from apps.doctors.models import Doctor
from apps.departments.models import Department
from .forms import PublicAppointmentForm, ContactForm


def home(request):
    doctors = Doctor.objects.filter(is_active=True).select_related("user", "department")[:6]
    departments = Department.objects.filter(is_active=True)[:8]
    return render(request, "public/home.html", {
        "doctors": doctors,
        "departments": departments,
    })


def about(request):
    return render(request, "public/about.html")


def services(request):
    departments = Department.objects.filter(is_active=True)
    return render(request, "public/services.html", {"departments": departments})


def doctors(request):
    doctors_qs = Doctor.objects.select_related("user", "department")
    # Admins see all doctors; public sees only active
    if not (request.user.is_authenticated and request.user.is_admin):
        doctors_qs = doctors_qs.filter(is_active=True)
    dept_id = request.GET.get("department")
    if dept_id:
        doctors_qs = doctors_qs.filter(department_id=dept_id)
    departments = Department.objects.filter(is_active=True)
    return render(request, "public/doctors.html", {
        "doctors": doctors_qs,
        "departments": departments,
        "is_admin_view": request.user.is_authenticated and request.user.is_admin,
    })


def appointment_booking(request):
    if request.method == "POST":
        form = PublicAppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _("Your appointment request has been received. We will confirm shortly."))
            return redirect("public:home")
    else:
        form = PublicAppointmentForm()
    return render(request, "public/appointment_booking.html", {"form": form})


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            messages.success(request, _("Thank you for your message. We will get back to you soon."))
            return redirect("public:contact")
    else:
        form = ContactForm()
    return render(request, "public/contact.html", {"form": form})


def privacy(request):
    return render(request, "public/privacy.html")
