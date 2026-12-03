from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from AppointmentApp.models import Appointment
from .models import Doctor, Patient, Specialty, User


@admin.register(User)
class UserAdminPerso(UserAdmin):
    """Configuration admin pour le modèle User personnalisé."""

    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Information", {
            'fields': ("email", "first_name", "last_name"),
        }),
    )


class AppointmentStocked(admin.StackedInline):
    """Inline des rendez-vous affiché dans la fiche médecin."""

    model = Appointment
    fk_name = 'doctor'
    extra = 1


class _PasswordHashAdminMixin:
    """Hache le mot de passe lors de la création depuis l'admin."""

    def save_model(self, request, obj, form, change):
        if not change:
            obj.set_password(obj.password)
        return super().save_model(request, obj, form, change)


@admin.register(Doctor)
class DoctorPersoClass(_PasswordHashAdminMixin, admin.ModelAdmin):
    inlines = [AppointmentStocked]


@admin.register(Patient)
class PatientPersoClass(_PasswordHashAdminMixin, admin.ModelAdmin):
    pass


admin.site.register(Specialty)
