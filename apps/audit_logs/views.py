from django.views.generic import ListView
from apps.accounts.mixins import AdminRequiredMixin
from .models import AuditLog


class AuditLogListView(AdminRequiredMixin, ListView):
    model = AuditLog
    template_name = "audit_logs/audit_log_list.html"
    context_object_name = "logs"
    paginate_by = 50

    def get_queryset(self):
        qs = AuditLog.objects.select_related("user").order_by("-timestamp")
        model = self.request.GET.get("model")
        action = self.request.GET.get("action")
        user = self.request.GET.get("user")
        if model:
            qs = qs.filter(model_name__icontains=model)
        if action:
            qs = qs.filter(action=action)
        if user:
            qs = qs.filter(user_id=user)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["action_choices"] = AuditLog.Action.choices
        return ctx
