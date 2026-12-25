from django.contrib import admin
from .models import Doctor, DoctorSchedule


class DoctorScheduleInline(admin.TabularInline):
    model = DoctorSchedule
    extra = 1


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ["doctor_code", "user", "department", "specialization", "consultation_fee", "is_active"]
    list_filter = ["department", "is_active"]
    search_fields = ["doctor_code", "user__first_name", "user__last_name", "specialization"]
    inlines = [DoctorScheduleInline]


@admin.register(DoctorSchedule)
class DoctorScheduleAdmin(admin.ModelAdmin):
    list_display = ["doctor", "day_of_week", "start_time", "end_time", "is_available"]
    list_filter = ["day_of_week", "is_available"]
