"""
Creates departments, doctor accounts, and assigns photos from media/doctors/.

Run with:
    python scripts/assign_doctor_photos.py
"""
import os
import sys
import django
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
django.setup()

from apps.accounts.models import User, Role
from apps.departments.models import Department
from apps.doctors.models import Doctor

# ------------------------------------------------------------------
# 1. Ensure departments exist
# ------------------------------------------------------------------
departments_data = [
    ("General Medicine",         "ឱសថសាស្ត្រទូទៅ"),
    ("Cardiology",               "បេះដូង"),
    ("Pediatrics",               "ជំងឺកុមារ"),
    ("Obstetrics & Gynecology",  "ស្ត្រីនិងសម្ភព"),
    ("Orthopedics",              "ឆ្អឹង"),
    ("Dermatology",              "ស្បែក"),
    ("Ophthalmology",            "ភ្នែក"),
    ("Dentistry",                "ធ្មេញ"),
]
for name, name_km in departments_data:
    dept, created = Department.objects.get_or_create(
        name=name, defaults={"name_km": name_km, "is_active": True}
    )
    if created:
        print(f"  ✅ Department created: {name}")

# ------------------------------------------------------------------
# 2. Doctor definitions — name matches image filenames:
#      doctorrothana.jpg      → Dr. Rothana
#      doctorschhorng.jpg     → Dr. Chhorng
#      doctorsna.jpg          → Dr. Na
#      doctorsovannara.jpg    → Dr. Sovannara
# ------------------------------------------------------------------
doctors_data = [
    {
        "email":          "dr.rothana@medicare.clinic",
        "first_name":     "Rothana",
        "last_name":      "Sok",
        "specialization": "General Practitioner",
        "qualification":  "MBBS, MD",
        "department":     "General Medicine",
        "fee":            25.00,
        "photo":          "doctors/doctorrothana.jpg",
    },
    {
        "email":          "dr.chhorng@medicare.clinic",
        "first_name":     "Chhorng",
        "last_name":      "Meng",
        "specialization": "Cardiologist",
        "qualification":  "MBBS, Cardiology",
        "department":     "Cardiology",
        "fee":            35.00,
        "photo":          "doctors/doctorschhorng.jpg",
    },
    {
        "email":          "dr.na@medicare.clinic",
        "first_name":     "Na",
        "last_name":      "Pich",
        "specialization": "Pediatrician",
        "qualification":  "MBBS, Pediatrics",
        "department":     "Pediatrics",
        "fee":            25.00,
        "photo":          "doctors/doctorsna.jpg",
    },
    {
        "email":          "dr.sovannara@medicare.clinic",
        "first_name":     "Sovannara",
        "last_name":      "Lim",
        "specialization": "Obstetrician & Gynecologist",
        "qualification":  "MBBS, OBG",
        "department":     "Obstetrics & Gynecology",
        "fee":            30.00,
        "photo":          "doctors/doctorsovannara.jpg",
    },
]

# ------------------------------------------------------------------
# 3. Create / update doctors
# ------------------------------------------------------------------
for data in doctors_data:
    user, user_created = User.objects.get_or_create(
        email=data["email"],
        defaults={
            "first_name": data["first_name"],
            "last_name":  data["last_name"],
            "role":       Role.DOCTOR,
            "is_staff":   False,
            "is_active":  True,
        },
    )
    if user_created:
        user.set_password("Doctor@123456")
        user.save()
        print(f"  ✅ User created: {user.get_full_name()} ({data['email']})")
    else:
        print(f"  ℹ️  User exists: {user.get_full_name()}")

    dept = Department.objects.filter(name=data["department"]).first()

    doctor, doc_created = Doctor.objects.get_or_create(
        user=user,
        defaults={
            "department":     dept,
            "specialization": data["specialization"],
            "qualification":  data["qualification"],
            "consultation_fee": data["fee"],
            "is_active":      True,
        },
    )

    # Always update the photo (also updates existing doctors)
    doctor.photo = data["photo"]
    if not doc_created:
        # Update other fields too in case record already existed
        doctor.department     = dept
        doctor.specialization = data["specialization"]
        doctor.qualification  = data["qualification"]
        doctor.consultation_fee = data["fee"]
    doctor.save()

    action = "created" if doc_created else "updated"
    print(f"  📸 Doctor {action}: Dr. {user.get_full_name()} → photo: {data['photo']}")

print("\n✅ Done! All doctors have been created/updated with photos.")
print("\n📋 Doctor login credentials (password: Doctor@123456):")
for d in doctors_data:
    print(f"   {d['email']}")
