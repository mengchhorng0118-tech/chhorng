import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.development'
import django; django.setup()

from django.test import Client
from apps.accounts.models import User

admin = User.objects.filter(role='super_admin').first()
c = Client()
c.force_login(admin)

urls = [
    '/doctors/',
    '/doctors/create/',
    '/doctors/1/',
    '/pharmacy/medicines/',
    '/pharmacy/medicines/create/',
    '/pharmacy/suppliers/',
    '/pharmacy/suppliers/create/',
    '/pharmacy/batches/',
    '/pharmacy/batches/create/',
    '/pharmacy/stock-movements/',
    '/pharmacy/dashboard/',
    '/dashboard/',
    '/billing/',
    '/patients/',
    '/appointments/',
]

errors = []
for url in urls:
    r = c.get(url)
    if r.status_code in (200, 302):
        print(f"  OK  {r.status_code}  {url}")
    else:
        errors.append((url, r.status_code))
        print(f"  ERR {r.status_code}  {url}")

print()
if errors:
    print(f"FAILED: {len(errors)} URL(s)")
    for url, code in errors:
        print(f"  {code}  {url}")
else:
    print(f"All {len(urls)} URLs returned OK.")
