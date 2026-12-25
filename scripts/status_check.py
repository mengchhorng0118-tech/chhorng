"""Quick status check — run with: python scripts/status_check.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.development'
import django
django.setup()

from apps.accounts.models import User
from apps.patients.models import Patient
from apps.doctors.models import Doctor
from apps.pharmacy.models import Medicine
from apps.departments.models import Department
from apps.appointments.models import Appointment
from apps.billing.models import Invoice
from apps.payments.models import Payment

print("=" * 55)
print("  MediCare — System Status")
print("=" * 55)

print("\n📋 DATABASE RECORDS")
print(f"  Users       : {User.objects.count()}")
print(f"  Patients    : {Patient.objects.count()}")
print(f"  Doctors     : {Doctor.objects.count()}")
print(f"  Departments : {Department.objects.count()}")
print(f"  Appointments: {Appointment.objects.count()}")
print(f"  Medicines   : {Medicine.objects.count()}")
print(f"  Invoices    : {Invoice.objects.count()}")
print(f"  Payments    : {Payment.objects.count()}")

print("\n👤 USER ACCOUNTS")
for u in User.objects.all().order_by('role'):
    staff = " [staff]" if u.is_staff else ""
    print(f"  {u.email:40s}  {u.role}{staff}")

print("\n✅ STATIC VENDOR FILES")
import pathlib
base = pathlib.Path(__file__).parent.parent / 'static' / 'vendor'
files = {
    'Bootstrap CSS'    : base / 'bootstrap/css/bootstrap.min.css',
    'Bootstrap JS'     : base / 'bootstrap/js/bootstrap.bundle.min.js',
    'Bootstrap Icons'  : base / 'bootstrap-icons/font/bootstrap-icons.min.css',
    'Icons woff2'      : base / 'bootstrap-icons/fonts/bootstrap-icons.woff2',
    'Flag Icons CSS'   : base / 'flag-icons/css/flag-icons.min.css',
    'Chart.js'         : base / 'chartjs/chart.umd.min.js',
}
for name, path in files.items():
    exists = path.exists()
    size   = f"{path.stat().st_size//1024}KB" if exists else "MISSING"
    icon   = "✅" if exists else "❌"
    print(f"  {icon} {name:20s} {size}")

print("\n🌐 TRANSLATIONS (.mo files)")
locale_dir = pathlib.Path(__file__).parent.parent / 'locale'
for lang in ['en','km','zh','fr']:
    mo = locale_dir / lang / 'LC_MESSAGES' / 'django.mo'
    print(f"  {'✅' if mo.exists() else '❌'} {lang}  {mo}")

print("\n" + "=" * 55)
print("  Ready to run:  python manage.py runserver")
print("=" * 55)
