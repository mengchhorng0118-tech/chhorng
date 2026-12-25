# MediCare Clinic Management System

**Version 1.0** | Python 3.13 + Django | PostgreSQL | Bootstrap 5 | Khmer + English

---

## Quick Start (Windows)

### 1. Create virtual environment
```bash
py -3.13 -m venv venv
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Create PostgreSQL database
```sql
CREATE USER medicare_user WITH PASSWORD 'your_strong_password';
CREATE DATABASE medicare_db OWNER medicare_user;
```

### 3. Configure environment
```bash
copy .env.example .env
# Edit .env with your real DB credentials and SECRET_KEY
```

### 4. Run migrations
```bash
python manage.py check
python manage.py makemigrations
python manage.py migrate
```

### 5. Seed sample data
```bash
python scripts/seed_data.py
```

### 6. Run development server
```bash
python manage.py runserver
```

Open: http://127.0.0.1:8000

---

## Login Credentials (after seeding)

| Role         | Email                              | Password       |
|--------------|------------------------------------|----------------|
| Super Admin  | admin@medicare.clinic              | Admin@123456   |
| Doctor       | dr.chan@medicare.clinic            | Doctor@123456  |
| Receptionist | receptionist@medicare.clinic       | Staff@123456   |
| Cashier      | cashier@medicare.clinic            | Staff@123456   |

---

## Project Structure

```
medicare_clinic/
├── config/settings/      # base, development, production
├── apps/
│   ├── accounts/         # Custom User, roles, permissions
│   ├── public/           # Public website
│   ├── dashboard/        # KPI dashboard
│   ├── patients/         # Patient management
│   ├── doctors/          # Doctor profiles & schedules
│   ├── departments/      # Clinic departments
│   ├── appointments/     # Booking & calendar
│   ├── encounters/       # Visit workflow & vital signs
│   ├── medical_records/  # Records & diagnoses
│   ├── prescriptions/    # Prescriptions
│   ├── pharmacy/         # Medicines, batches, stock
│   ├── laboratory/       # Lab tests, orders, results
│   ├── billing/          # Invoices
│   ├── payments/         # Payment collection
│   ├── reports/          # PDF/Excel reports
│   ├── notifications/    # In-app notifications
│   └── audit_logs/       # Activity audit trail
├── templates/            # All HTML templates
├── static/               # CSS, JS, images
├── locale/               # km/ and en/ translations
└── scripts/              # seed_data.py, backup_db.sh
```

---

## User Roles

| Role           | Access                                              |
|----------------|-----------------------------------------------------|
| Super Admin    | Full system access                                  |
| Clinic Admin   | Operations, staff, schedules, reports, settings     |
| Doctor         | Patients, encounters, records, prescriptions        |
| Receptionist   | Patient registration, appointments, check-in        |
| Nurse          | Vital sign entry                                    |
| Pharmacist     | Prescription dispensing, medicine inventory         |
| Lab Technician | Lab orders, results entry                           |
| Cashier        | Invoices, payments, receipts                        |
| Patient        | Own profile, appointments, lab results              |

---

## Localization

Switch language via the top bar or sidebar language selector.

To add/update translations:
```bash
python manage.py makemessages -l km
python manage.py makemessages -l en
# Edit locale/km/LC_MESSAGES/django.po
python manage.py compilemessages
```

---

## Production Deployment

1. Set `DEBUG=False` in `.env`
2. Set `ALLOWED_HOSTS` in `.env`
3. Use `config.settings.production` as `DJANGO_SETTINGS_MODULE`
4. Collect static files: `python manage.py collectstatic`
5. Run with Gunicorn behind Nginx

---

## Tech Stack

| Layer        | Technology                  |
|--------------|-----------------------------|
| Backend      | Python 3.13, Django 5.x     |
| Database     | PostgreSQL                  |
| Frontend     | HTML5, CSS3, Bootstrap 5    |
| Charts       | Chart.js                    |
| PDF          | ReportLab                   |
| Excel        | OpenPyXL                    |
| Localization | Django i18n                 |
| Deployment   | Gunicorn + Nginx + Linux    |
