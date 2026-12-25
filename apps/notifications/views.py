from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView
from apps.accounts.mixins import StaffRequiredMixin
from .models import Notification


class NotificationListView(StaffRequiredMixin, ListView):
    model = Notification
    template_name = "notifications/notification_list.html"
    context_object_name = "notifications"
    paginate_by = 30

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user).order_by("-created_at")


@login_required
def mark_read(request, pk):
    notif = Notification.objects.filter(pk=pk, recipient=request.user).first()
    if notif:
        notif.is_read = True
        notif.save()
    return redirect(notif.link or "notifications:list")


@login_required
def mark_all_read(request):
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return redirect("notifications:list")


@login_required
def unread_count(request):
    count = Notification.objects.filter(recipient=request.user, is_read=False).count()
    return JsonResponse({"count": count})
