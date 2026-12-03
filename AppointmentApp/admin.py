from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

from .models import Appointment


class AppointmentInline(admin.StackedInline):
    """Inline des rendez-vous pour la fiche patient."""

    model = Appointment
    fk_name = 'patient'
    extra = 0
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': (
                'doctor', 'appointment_date', 'duration_minutes',
                'status', 'reason', 'prescription',
                'created_at', 'updated_at',
            ),
        }),
    )


class DateAppointmentFiltre(admin.SimpleListFilter):
    """Filtre admin par période (aujourd'hui, à venir, cette semaine)."""

    title = "date de rdv"
    parameter_name = 'filtre'

    def lookups(self, request, model_admin):
        return [
            ("today", "TODAY"),
            ("upcoming", "upcoming"),
            ("week", "THIS week"),
        ]

    def queryset(self, request, queryset):
        today = timezone.now()
        if self.value() == 'today':
            return queryset.filter(appointment_date__date=today.date())
        if self.value() == 'upcoming':
            return queryset.filter(appointment_date__gte=today)
        if self.value() == 'week':
            start = today.date() - timedelta(days=today.weekday())
            end = start + timedelta(days=6)
            return queryset.filter(appointment_date__date__range=(start, end))
        return queryset


@admin.action(description="make them confirmed")
def confirmed_appointment(modeladmin, request, queryset):
    queryset.update(status=Appointment.Status.CONFIRMED)


@admin.register(Appointment)
class AppointmentAdminPers(admin.ModelAdmin):
    list_display = ("reason", "status", "duration_minutes", "appointment_date")
    list_filter = ("reason", "appointment_date", DateAppointmentFiltre)
    list_editable = ("status",)
    search_fields = ("status", "reason")
    ordering = ("-appointment_date",)
    list_per_page = 2
    readonly_fields = ('created_at', 'updated_at')
    actions = [confirmed_appointment]
    fieldsets = (
        ('Description', {
            'fields': ('reason', 'status', 'prescription'),
        }),
        ('Date + Duration', {
            'fields': ('appointment_date', 'duration_minutes'),
        }),
        ('Patients / Doctors', {
            'fields': ('doctor', 'patient'),
        }),
        ('Planification', {
            'fields': ('created_at', 'updated_at'),
        }),
    )
