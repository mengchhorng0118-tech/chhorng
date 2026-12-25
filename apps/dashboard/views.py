import json
from datetime import date, timedelta
from decimal import Decimal

from django.db.models import Sum, Count, Q, Avg
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views import View

from apps.accounts.mixins import StaffRequiredMixin
from apps.appointments.models import Appointment
from apps.audit_logs.models import AuditLog
from apps.billing.models import Invoice
from apps.doctors.models import Doctor
from apps.laboratory.models import LabOrder
from apps.notifications.models import Notification
from apps.patients.models import Patient
from apps.payments.models import Payment
from apps.pharmacy.models import Medicine, MedicineBatch


class DashboardView(StaffRequiredMixin, View):
    """Premium dashboard — real DB stats, charts, tables."""

    def get(self, request):
        today      = timezone.localdate()
        yesterday  = today - timedelta(days=1)
        month_start = today.replace(day=1)
        last_month_start = (month_start - timedelta(days=1)).replace(day=1)
        last_month_end   = month_start - timedelta(days=1)
        twelve_ago  = today - timedelta(days=365)

        # ── KPI 1 : Total Patients ──────────────────────────────────────────
        total_patients   = Patient.objects.filter(is_active=True).count()
        patients_today   = Patient.objects.filter(created_at__date=today).count()
        patients_yesterday = Patient.objects.filter(created_at__date=yesterday).count()
        patient_growth   = patients_today - patients_yesterday

        # ── KPI 2 : Doctors ─────────────────────────────────────────────────
        total_doctors    = Doctor.objects.filter(is_active=True).count()

        # ── KPI 3 : Today's Appointments ────────────────────────────────────
        appts_today      = Appointment.objects.filter(appointment_date=today)
        appts_today_count     = appts_today.count()
        appts_confirmed_count = appts_today.filter(status='confirmed').count()
        appts_pending_count   = appts_today.filter(status='pending').count()
        appts_completed_count = appts_today.filter(status='completed').count()

        # ── KPI 4 : Today's Revenue ──────────────────────────────────────────
        revenue_today = (
            Payment.objects
            .filter(paid_at__date=today, status='completed')
            .aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        )
        revenue_yesterday = (
            Payment.objects
            .filter(paid_at__date=yesterday, status='completed')
            .aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        )

        # ── KPI 5 : Monthly Revenue ──────────────────────────────────────────
        revenue_this_month = (
            Payment.objects
            .filter(paid_at__date__gte=month_start, paid_at__date__lte=today, status='completed')
            .aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        )
        revenue_last_month = (
            Payment.objects
            .filter(paid_at__date__gte=last_month_start, paid_at__date__lte=last_month_end, status='completed')
            .aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        )

        # ── KPI 6 : Pending Payments (unpaid invoices) ───────────────────────
        pending_invoices = Invoice.objects.filter(status__in=['issued', 'partial'])
        pending_invoices_count = pending_invoices.count()
        pending_balance = sum(inv.balance_due for inv in pending_invoices) if pending_invoices_count else Decimal('0.00')

        # ── KPI 7 : Lab Orders ───────────────────────────────────────────────
        pending_lab = LabOrder.objects.filter(status='pending').count()

        # ── KPI 8 : Low Stock ────────────────────────────────────────────────
        all_medicines    = Medicine.objects.filter(is_active=True).prefetch_related('batches')
        low_stock_meds   = [m for m in all_medicines if m.is_low_stock]
        low_stock_count  = len(low_stock_meds)

        # ── Chart 1 : Monthly Revenue (12 months) ────────────────────────────
        monthly_rev_qs = (
            Payment.objects
            .filter(paid_at__date__gte=twelve_ago, status='completed')
            .annotate(month=TruncMonth('paid_at'))
            .values('month')
            .annotate(total=Sum('amount'))
            .order_by('month')
        )
        rev_labels = [r['month'].strftime('%b %Y') for r in monthly_rev_qs]
        rev_data   = [float(r['total']) for r in monthly_rev_qs]

        # ── Chart 2 : Patient Registration (12 months) ───────────────────────
        monthly_pat_qs = (
            Patient.objects
            .filter(created_at__date__gte=twelve_ago)
            .annotate(month=TruncMonth('created_at'))
            .values('month')
            .annotate(count=Count('id'))
            .order_by('month')
        )
        pat_labels = [p['month'].strftime('%b %Y') for p in monthly_pat_qs]
        pat_data   = [p['count'] for p in monthly_pat_qs]

        # ── Chart 3 : Appointment status doughnut ────────────────────────────
        appt_status_qs = (
            Appointment.objects
            .values('status')
            .annotate(count=Count('id'))
        )
        status_map = {s: 0 for s in ['pending', 'confirmed', 'checked_in', 'completed', 'cancelled', 'no_show']}
        for row in appt_status_qs:
            status_map[row['status']] = row['count']
        appt_doughnut_labels = [
            str(_('Pending')), str(_('Confirmed')), str(_('Checked In')),
            str(_('Completed')), str(_('Cancelled')), str(_('No Show')),
        ]
        appt_doughnut_data = [
            status_map['pending'], status_map['confirmed'], status_map['checked_in'],
            status_map['completed'], status_map['cancelled'], status_map['no_show'],
        ]

        # ── Chart 4 : Monthly Appointments (12 months) ───────────────────────
        monthly_appt_qs = (
            Appointment.objects
            .filter(appointment_date__gte=twelve_ago)
            .annotate(month=TruncMonth('appointment_date'))
            .values('month')
            .annotate(count=Count('id'))
            .order_by('month')
        )
        appt_labels = [a['month'].strftime('%b %Y') for a in monthly_appt_qs]
        appt_data   = [a['count'] for a in monthly_appt_qs]

        # ── Today's appointment list ──────────────────────────────────────────
        todays_appts = (
            Appointment.objects
            .filter(appointment_date=today)
            .select_related('patient', 'doctor__user', 'doctor__department')
            .order_by('start_time')[:15]
        )

        # ── Recent patients ───────────────────────────────────────────────────
        recent_patients = Patient.objects.filter(is_active=True).order_by('-created_at')[:8]

        # ── Pharmacy alerts ──────────────────────────────────────────────────
        expiring_soon = MedicineBatch.objects.filter(
            expiry_date__gte=today,
            expiry_date__lte=today + timedelta(days=30),
        ).select_related('medicine').order_by('expiry_date')[:5]

        expired = MedicineBatch.objects.filter(
            expiry_date__lt=today,
        ).select_related('medicine').order_by('expiry_date')[:5]

        low_stock_list = sorted(low_stock_meds, key=lambda m: m.total_stock)[:8]

        # ── Recent activity ───────────────────────────────────────────────────
        recent_logs = (
            AuditLog.objects
            .select_related('user')
            .order_by('-timestamp')[:8]
        )

        # ── Notifications ─────────────────────────────────────────────────────
        unread_notifs = (
            Notification.objects
            .filter(recipient=request.user, is_read=False)
            .order_by('-created_at')[:5]
        )

        # ── Revenue growth % ─────────────────────────────────────────────────
        def pct_change(curr, prev):
            if prev and prev > 0:
                return round(((float(curr) - float(prev)) / float(prev)) * 100, 1)
            return None

        # ── Week strip for mini calendar ─────────────────────────────────────
        week_start = today - timedelta(days=today.weekday())
        week_days = []
        dow_labels = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
        # count appointments per day this week
        week_appt_dates = set(
            Appointment.objects
            .filter(appointment_date__gte=week_start, appointment_date__lte=week_start+timedelta(days=6))
            .values_list('appointment_date', flat=True)
        )
        for i in range(7):
            d = week_start + timedelta(days=i)
            week_days.append({
                'dow': dow_labels[i],
                'num': d.day,
                'is_today': d == today,
                'has_appt': d in week_appt_dates,
            })

        # ── Upcoming appointments (next 5, excluding today) ──────────────────
        upcoming_appts = (
            Appointment.objects
            .filter(appointment_date__gt=today, status__in=['pending','confirmed'])
            .select_related('patient', 'doctor__user', 'doctor__department')
            .order_by('appointment_date', 'start_time')[:5]
        )

        ctx = {
            'today': today,
            # KPI
            'total_patients':          total_patients,
            'patients_today':          patients_today,
            'patient_growth':          patient_growth,
            'total_doctors':           total_doctors,
            'appts_today_count':       appts_today_count,
            'appts_confirmed_count':   appts_confirmed_count,
            'appts_pending_count':     appts_pending_count,
            'appts_completed_count':   appts_completed_count,
            'revenue_today':           revenue_today,
            'revenue_yesterday':       revenue_yesterday,
            'revenue_today_pct':       pct_change(revenue_today, revenue_yesterday),
            'revenue_this_month':      revenue_this_month,
            'revenue_last_month':      revenue_last_month,
            'revenue_month_pct':       pct_change(revenue_this_month, revenue_last_month),
            'pending_invoices_count':  pending_invoices_count,
            'pending_balance':         pending_balance,
            'pending_lab':             pending_lab,
            'low_stock_count':         low_stock_count,
            # Charts (JSON safe)
            'rev_labels':  json.dumps(rev_labels),
            'rev_data':    json.dumps(rev_data),
            'pat_labels':  json.dumps(pat_labels),
            'pat_data':    json.dumps(pat_data),
            'appt_doughnut_labels': json.dumps(appt_doughnut_labels),
            'appt_doughnut_data':   json.dumps(appt_doughnut_data),
            'appt_labels': json.dumps(appt_labels),
            'appt_data':   json.dumps(appt_data),
            # Tables
            'todays_appts':    todays_appts,
            'recent_patients': recent_patients,
            # Pharmacy
            'low_stock_list':  low_stock_list,
            'expiring_soon':   expiring_soon,
            'expired':         expired,
            # Activity
            'recent_logs':     recent_logs,
            'unread_notifs':   unread_notifs,
            # Week strip + upcoming
            'week_days':       week_days,
            'upcoming_appts':  upcoming_appts,
        }
        return render(request, 'dashboard/index.html', ctx)
