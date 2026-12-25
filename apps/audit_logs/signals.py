"""
Audit-log signals.

This module is imported by AuditLogsConfig.ready(), which is called only
after all models are registered.  Do NOT import or call setup_signals() at
module level from anywhere else.
"""
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import AuditLog


def _log(sender, instance, action):
    """Create an AuditLog entry, silently swallowing any error."""
    try:
        AuditLog.objects.create(
            action=action,
            model_name=sender.__name__,
            object_id=instance.pk,
            object_repr=str(instance)[:250],
        )
    except Exception:
        pass


def _watch(*models):
    """
    Attach post_save / post_delete receivers to each model class.
    Must be called after the app registry is ready (i.e. from ready()).
    """
    for model in models:
        # Use default_auto_field-safe closures via factory functions.
        def make_on_save(m):
            @receiver(post_save, sender=m, weak=False)
            def on_save(sender, instance, created, **kwargs):
                _log(sender, instance,
                     AuditLog.Action.CREATE if created else AuditLog.Action.UPDATE)
            return on_save

        def make_on_delete(m):
            @receiver(post_delete, sender=m, weak=False)
            def on_delete(sender, instance, **kwargs):
                _log(sender, instance, AuditLog.Action.DELETE)
            return on_delete

        make_on_save(model)
        make_on_delete(model)


def setup_signals():
    """
    Import watched models and wire up receivers.
    Called exactly once from AuditLogsConfig.ready().
    """
    # Local imports keep this safe against circular-import issues.
    from apps.patients.models import Patient
    from apps.accounts.models import User
    from apps.encounters.models import Encounter
    from apps.prescriptions.models import Prescription
    from apps.billing.models import Invoice
    from apps.payments.models import Payment

    _watch(Patient, User, Encounter, Prescription, Invoice, Payment)
