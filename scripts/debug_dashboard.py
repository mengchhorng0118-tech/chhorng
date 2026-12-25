import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.development'
import django; django.setup()

from django.test import Client
from apps.accounts.models import User

c = Client()
admin = User.objects.filter(role='super_admin').first()
print(f"User: {admin}")
c.force_login(admin)
r = c.get('/dashboard/')
print(f"STATUS: {r.status_code}")
if r.status_code != 200:
    print(r.content[:3000].decode('utf-8', errors='replace'))
else:
    print("Dashboard loads successfully.")
