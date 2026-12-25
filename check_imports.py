import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
import django
django.setup()
from apps.accounts.models import User, Role
from apps.accounts.forms import LoginForm, PasswordResetRequestForm, SetNewPasswordForm, UserProfileForm
from apps.accounts.mixins import (
    RoleRequiredMixin, LoginAndRoleMixin, SuperAdminMixin, ClinicAdminMixin,
    DoctorMixin, ReceptionistMixin, NurseMixin, PharmacistMixin, LabTechMixin, CashierMixin
)
from apps.accounts.views import login_view, logout_view, password_reset_view, password_reset_confirm_view, profile_view
from apps.accounts.apps import AccountsConfig
print('ALL IMPORTS OK')
