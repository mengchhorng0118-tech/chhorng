"""
Seed script — run after migrations:
    python scripts/seed_data.py

Creates sample superuser, departments, doctors, patients and medicines.
"""
import os
import sys
import django
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
django.setup()

from apps.accounts.models import User, Role
from apps.departments.models import Department
from apps.doctors.models import Doctor, DoctorSchedule
from apps.patients.models import Patient
from apps.pharmacy.models import Medicine, Supplier

print("🌱 Seeding MediCare Clinic database...")

# --- Superuser ---
if not User.objects.filter(email="admin@medicare.clinic").exists():
    User.objects.create_superuser(
        email="admin@medicare.clinic",
        password="Admin@123456",
        first_name="Super",
        last_name="Admin",
        role=Role.SUPER_ADMIN,
    )
    print("✅ Superuser: admin@medicare.clinic / Admin@123456")
else:
    print("ℹ️  Superuser already exists")

# --- Departments ---
departments_data = [
    ("General Medicine", "ឱសថសាស្ត្រទូទៅ"),
    ("Cardiology", "បេះដូង"),
    ("Pediatrics", "ជំងឺកុមារ"),
    ("Obstetrics & Gynecology", "ស្ត្រីនិងសម្ភព"),
    ("Orthopedics", "ឆ្អឹង"),
    ("Dermatology", "ស្បែក"),
    ("Ophthalmology", "ភ្នែក"),
    ("Dentistry", "ធ្មេញ"),
]
created_depts = []
for name, name_km in departments_data:
    dept, created = Department.objects.get_or_create(name=name, defaults={"name_km": name_km, "is_active": True})
    created_depts.append(dept)
    if created:
        print(f"  ✅ Department: {name}")

# --- Doctor users ---
doctors_data = [
    ("dr.chan@medicare.clinic", "Chan", "Sophea", "General Medicine", "MBBS, MD", "General Practitioner"),
    ("dr.mony@medicare.clinic", "Mony", "Dara", "Cardiology", "MBBS, Cardiology", "Cardiologist"),
    ("dr.sreymom@medicare.clinic", "Srey Mom", "Kim", "Pediatrics", "MBBS, Pediatrics", "Pediatrician"),
]
for email, first, last, dept_name, qual, spec in doctors_data:
    if not User.objects.filter(email=email).exists():
        user = User.objects.create_user(
            email=email, password="Doctor@123456",
            first_name=first, last_name=last, role=Role.DOCTOR,
        )
        dept = Department.objects.filter(name=dept_name).first()
        Doctor.objects.create(user=user, department=dept, specialization=spec, qualification=qual, consultation_fee=25.00)
        print(f"  ✅ Doctor: Dr. {first} {last}")

# --- Receptionist ---
if not User.objects.filter(email="receptionist@medicare.clinic").exists():
    User.objects.create_user(
        email="receptionist@medicare.clinic", password="Staff@123456",
        first_name="Sopheap", last_name="Rith", role=Role.RECEPTIONIST,
    )
    print("  ✅ Receptionist: receptionist@medicare.clinic / Staff@123456")

# --- Cashier ---
if not User.objects.filter(email="cashier@medicare.clinic").exists():
    User.objects.create_user(
        email="cashier@medicare.clinic", password="Staff@123456",
        first_name="Vanna", last_name="Sok", role=Role.CASHIER,
    )
    print("  ✅ Cashier: cashier@medicare.clinic / Staff@123456")

# --- Patients ---
patients_data = [
    ("Dara", "Pov", "1990-05-15", "M", "012345678", "O+"),
    ("Sreymom", "Heng", "1985-08-22", "F", "012345679", "A+"),
    ("Piseth", "Keo", "2000-01-10", "M", "012345680", "B+"),
    ("Chanthy", "Lim", "1975-11-30", "F", "012345681", "AB+"),
    ("Virak", "Noun", "1995-03-18", "M", "012345682", "O-"),
]
for first, last, dob, gender, phone, blood in patients_data:
    if not Patient.objects.filter(phone=phone).exists():
        Patient.objects.create(
            first_name=first, last_name=last,
            date_of_birth=dob, gender=gender,
            phone=phone, blood_type=blood,
        )
        print(f"  ✅ Patient: {first} {last}")

# --- Medicines ---
supplier, _ = Supplier.objects.get_or_create(name="PharmaCo Cambodia", defaults={"phone": "023 456789", "is_active": True})

medicines_data = [
    ("Paracetamol 500mg", "Paracetamol", "tablet", "pcs", 50),
    ("Amoxicillin 500mg", "Amoxicillin", "capsule", "pcs", 30),
    ("Ibuprofen 400mg", "Ibuprofen", "tablet", "pcs", 40),
    ("Omeprazole 20mg", "Omeprazole", "capsule", "pcs", 20),
    ("Metformin 500mg", "Metformin", "tablet", "pcs", 25),
    ("Vitamin C 500mg", "Ascorbic Acid", "tablet", "pcs", 100),
    ("Normal Saline 0.9%", "Sodium Chloride", "injection", "bottle", 10),
    ("Cetirizine 10mg", "Cetirizine HCl", "tablet", "pcs", 30),
]
for name, generic, cat, unit, reorder in medicines_data:
    if not Medicine.objects.filter(name=name).exists():
        Medicine.objects.create(name=name, generic_name=generic, category=cat, unit=unit, reorder_level=reorder, is_active=True)
        print(f"  ✅ Medicine: {name}")

print("\n✅ Seed complete!")
print("\n📋 Login credentials:")
print("   Super Admin : admin@medicare.clinic / Admin@123456")
print("   Doctor      : dr.chan@medicare.clinic / Doctor@123456")
print("   Receptionist: receptionist@medicare.clinic / Staff@123456")
print("   Cashier     : cashier@medicare.clinic / Staff@123456")
