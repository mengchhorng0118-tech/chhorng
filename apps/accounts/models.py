from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.TextChoices):
    SUPER_ADMIN    = 'super_admin',    _('Super Admin')
    CLINIC_ADMIN   = 'clinic_admin',   _('Clinic Admin')
    DOCTOR         = 'doctor',         _('Doctor')
    RECEPTIONIST   = 'receptionist',   _('Receptionist')
    NURSE          = 'nurse',          _('Nurse')
    PHARMACIST     = 'pharmacist',     _('Pharmacist')
    LAB_TECHNICIAN = 'lab_technician', _('Lab Technician')
    CASHIER        = 'cashier',        _('Cashier')
    PATIENT        = 'patient',        _('Patient')


class UserManager(BaseUserManager):
    """Custom manager that uses email as the unique identifier."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_('Email address is required.'))
        email = self.normalize_email(email)
        extra_fields.setdefault('is_active', True)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', Role.SUPER_ADMIN)
        if not extra_fields.get('is_staff'):
            raise ValueError(_('Superuser must have is_staff=True.'))
        if not extra_fields.get('is_superuser'):
            raise ValueError(_('Superuser must have is_superuser=True.'))
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model for the MediCare Clinic Management System.
    Uses email as the USERNAME_FIELD instead of username.
    """

    email           = models.EmailField(_('email address'), unique=True)
    username        = models.CharField(_('username'), max_length=150, blank=True)
    first_name      = models.CharField(_('first name'), max_length=100)
    last_name       = models.CharField(_('last name'), max_length=100)
    role            = models.CharField(
                          _('role'),
                          max_length=20,
                          choices=Role.choices,
                          default=Role.RECEPTIONIST,
                      )
    phone           = models.CharField(_('phone number'), max_length=20, blank=True)
    profile_picture = models.ImageField(
                          _('profile picture'),
                          upload_to='profile_pictures/',
                          blank=True,
                          null=True,
                      )
    is_active       = models.BooleanField(_('active'), default=True)
    is_staff        = models.BooleanField(_('staff status'), default=False)
    date_joined     = models.DateTimeField(_('date joined'), auto_now_add=True)

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    objects = UserManager()

    class Meta:
        verbose_name        = _('user')
        verbose_name_plural = _('users')
        ordering            = ['first_name', 'last_name']

    def __str__(self):
        return f'{self.get_full_name()} ({self.get_role_display()})'

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()

    def get_short_name(self):
        return self.first_name

    # --- Convenience role properties ---

    @property
    def is_super_admin(self):
        return self.role == Role.SUPER_ADMIN

    @property
    def is_clinic_admin(self):
        return self.role == Role.CLINIC_ADMIN

    @property
    def is_doctor(self):
        return self.role == Role.DOCTOR

    @property
    def is_receptionist(self):
        return self.role == Role.RECEPTIONIST

    @property
    def is_nurse(self):
        return self.role == Role.NURSE

    @property
    def is_pharmacist(self):
        return self.role == Role.PHARMACIST

    @property
    def is_lab_technician(self):
        return self.role == Role.LAB_TECHNICIAN

    @property
    def is_cashier(self):
        return self.role == Role.CASHIER

    @property
    def is_patient(self):
        return self.role == Role.PATIENT

    @property
    def is_admin_role(self):
        return self.role in (Role.SUPER_ADMIN, Role.CLINIC_ADMIN)

    @property
    def is_admin(self):
        """Alias for is_admin_role — True for Super Admin and Clinic Admin."""
        return self.role in (Role.SUPER_ADMIN, Role.CLINIC_ADMIN)
