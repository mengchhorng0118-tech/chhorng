from django.contrib import admin
from .models import Encounter, VitalSign


class VitalSignInline(admin.StackedInline):
    model = VitalSign
    extra = 0


@admin.register(Encounter)
class EncounterAdmin(admin.ModelAdmin):
    list_display = ["id", "patient", "doctor", "encounter_date", "status"]
    list_filter = ["status", "encounter_date"]
    search_fields = ["patient__first_name", "patient__last_name"]
    inlines = [VitalSignInline]
