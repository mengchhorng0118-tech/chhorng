from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.utils.translation import gettext_lazy as _

from .models import Role


class RoleRequiredMixin:
    """
    Restricts access to views based on user role.
    Set ``allowed_roles`` on the subclass.
    Does NOT handle unauthenticated users on its own; combine with
    LoginRequiredMixin (or use LoginAndRoleMixin).
    """

    allowed_roles: list = []

    def dispatch(self, request, *args, **kwargs):
        if self.allowed_roles and request.user.role not in self.allowed_roles:
            raise PermissionDenied(
                _('You do not have permission to access this page.')
            )
        return super().dispatch(request, *args, **kwargs)


class LoginAndRoleMixin(LoginRequiredMixin, RoleRequiredMixin):
    """
    Combines authentication (LoginRequiredMixin) with role-based access
    control (RoleRequiredMixin).
    - Anonymous users  → redirected to LOGIN_URL.
    - Wrong-role users → 403 PermissionDenied.
    """

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return LoginRequiredMixin.dispatch(self, request, *args, **kwargs)
        return RoleRequiredMixin.dispatch(self, request, *args, **kwargs)


# ---------------------------------------------------------------------------
# Named mixins — each enforces login + a specific set of roles.
# Higher-privilege roles always include access of lower ones.
# Two naming conventions are kept in sync:
#   • Short names  (e.g. DoctorMixin)          — used by workflow-generated code
#   • *RequiredMixin aliases (e.g. DoctorRequiredMixin) — used by views created
#     in the first scaffold pass; kept as exact aliases so both sets of imports work.
# ---------------------------------------------------------------------------

class SuperAdminMixin(LoginAndRoleMixin):
    """Super admins only."""
    allowed_roles = [Role.SUPER_ADMIN]


class ClinicAdminMixin(LoginAndRoleMixin):
    """Super admins and clinic admins."""
    allowed_roles = [Role.SUPER_ADMIN, Role.CLINIC_ADMIN]


class DoctorMixin(LoginAndRoleMixin):
    """Super admins, clinic admins, and doctors."""
    allowed_roles = [Role.SUPER_ADMIN, Role.CLINIC_ADMIN, Role.DOCTOR]


class ReceptionistMixin(LoginAndRoleMixin):
    """Super admins, clinic admins, and receptionists."""
    allowed_roles = [Role.SUPER_ADMIN, Role.CLINIC_ADMIN, Role.RECEPTIONIST]


class NurseMixin(LoginAndRoleMixin):
    """Super admins, clinic admins, doctors, and nurses."""
    allowed_roles = [Role.SUPER_ADMIN, Role.CLINIC_ADMIN, Role.DOCTOR, Role.NURSE]


class PharmacistMixin(LoginAndRoleMixin):
    """Super admins, clinic admins, and pharmacists."""
    allowed_roles = [Role.SUPER_ADMIN, Role.CLINIC_ADMIN, Role.PHARMACIST]


class LabTechMixin(LoginAndRoleMixin):
    """Super admins, clinic admins, and lab technicians."""
    allowed_roles = [Role.SUPER_ADMIN, Role.CLINIC_ADMIN, Role.LAB_TECHNICIAN]


class CashierMixin(LoginAndRoleMixin):
    """Super admins, clinic admins, and cashiers."""
    allowed_roles = [Role.SUPER_ADMIN, Role.CLINIC_ADMIN, Role.CASHIER]


class ClinicalStaffMixin(LoginAndRoleMixin):
    """Doctors and nurses (plus admins)."""
    allowed_roles = [Role.SUPER_ADMIN, Role.CLINIC_ADMIN, Role.DOCTOR, Role.NURSE]


class StaffRequiredMixin(LoginAndRoleMixin):
    """Any staff role — every role except Patient."""
    allowed_roles = [
        Role.SUPER_ADMIN, Role.CLINIC_ADMIN, Role.DOCTOR,
        Role.RECEPTIONIST, Role.NURSE, Role.PHARMACIST,
        Role.LAB_TECHNICIAN, Role.CASHIER,
    ]


class AdminRequiredMixin(ClinicAdminMixin):
    """Super admins and clinic admins (alias of ClinicAdminMixin)."""
    pass


# ---------------------------------------------------------------------------
# *RequiredMixin aliases — exact equivalents of the short names above.
# These satisfy imports that use the longer naming convention.
# ---------------------------------------------------------------------------

DoctorRequiredMixin        = DoctorMixin
ReceptionistRequiredMixin  = ReceptionistMixin
NurseRequiredMixin         = NurseMixin
PharmacistRequiredMixin    = PharmacistMixin
LabTechnicianRequiredMixin = LabTechMixin
CashierRequiredMixin       = CashierMixin
SuperAdminRequiredMixin    = SuperAdminMixin
ClinicAdminRequiredMixin   = ClinicAdminMixin
