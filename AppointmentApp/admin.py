from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

from .models import Appointment


# ---------------------------------------------------------------------------
# Inline (importé par AccountApp/admin.py pour la fiche Patient)
# ---------------------------------------------------------------------------
class AppointmentInline(admin.StackedInline):
    model = Appointment
    fk_name = 'patient'
    extra = 0
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (None, {'fields': ('doctor', 'appointment_date', 'duration_minutes',
                           'status', 'reason', 'prescription',
                           'created_at', 'updated_at')}),
    )


# ---------------------------------------------------------------------------
# Filtre personnalisé par période (SimpleListFilter)
# ---------------------------------------------------------------------------
class DateRangeFilter(admin.SimpleListFilter):
    title = 'Période'
    parameter_name = 'date_range'

    def lookups(self, request, model_admin):
        return (
            ('today', "Aujourd'hui"),
            ('week', 'Cette semaine'),
            ('upcoming', 'À venir'),
        )

    def queryset(self, request, queryset):
        now = timezone.now()
        if self.value() == 'today':
            return queryset.filter(appointment_date__date=now.date())
        elif self.value() == 'week':
            start_of_week = now.date() - timedelta(days=now.weekday())
            end_of_week = start_of_week + timedelta(days=6)
            return queryset.filter(
                appointment_date__date__gte=start_of_week,
                appointment_date__date__lte=end_of_week,
            )
        elif self.value() == 'upcoming':
            return queryset.filter(appointment_date__gte=now)
        return queryset


# ---------------------------------------------------------------------------
# Actions en masse
# ---------------------------------------------------------------------------
@admin.action(description="Confirmer les rendez-vous sélectionnés")
def confirm_appointments(modeladmin, request, queryset):
    queryset.update(status=Appointment.Status.CONFIRMED)


@admin.action(description="Annuler les rendez-vous sélectionnés")
def cancel_appointments(modeladmin, request, queryset):
    queryset.update(status=Appointment.Status.CANCELLED)


# ---------------------------------------------------------------------------
# ModelAdmin
# ---------------------------------------------------------------------------
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    # 4.2 — list_display
    list_display = ('appointment_date', 'doctor', 'patient',
                    'duration_minutes', 'status')
    # 4.3 — list_filter
    list_filter = ('status', 'doctor', DateRangeFilter)
    # 4.4 — search_fields sur champs liés
    search_fields = (
        'patient__last_name',
        'patient__national_id',
        'doctor__last_name',
        'doctor__license_number',
    )
    # 4.5 — ordering (plus récents en premier)
    ordering = ('-appointment_date',)
    # 4.6 — readonly_fields (auto_now_add / auto_now)
    readonly_fields = ('created_at', 'updated_at')
    # 4.7 — fieldsets
    fieldsets = (
        ("Participants", {"fields": ("doctor", "patient")}),
        ("Planification", {"fields": ("appointment_date", "duration_minutes", "status")}),
        ("Dossier", {"fields": ("reason", "prescription")}),
        ("Suivi", {"fields": ("created_at", "updated_at")}),
    )
    # 4.8 — actions
    actions = [confirm_appointments, cancel_appointments]
