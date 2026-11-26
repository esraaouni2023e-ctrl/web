from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, Doctor, Patient, Specialty
from AppointmentApp.admin import AppointmentInline


# ---------------------------------------------------------------------------
# 3.4 — User : CustomUserAdmin héritant de UserAdmin
# ---------------------------------------------------------------------------
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """
    Le mot de passe est toujours haché grâce à UserAdmin.
    add_fieldsets ajoute prénom, nom et e-mail au formulaire de création.
    """
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {"fields": ("first_name", "last_name", "email")}),
    )


# ---------------------------------------------------------------------------
# 3.1 — Specialty
# ---------------------------------------------------------------------------
@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    ordering = ('name',)


# ---------------------------------------------------------------------------
# 3.2 — Doctor
# ---------------------------------------------------------------------------
@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'license_number', 'phone')
    list_filter = ('specialties',)
    search_fields = ('license_number', 'last_name', 'first_name')
    ordering = ('last_name',)
    filter_horizontal = ('specialties',)

    # 3.6 — fieldsets (sections Compte et Médecin)
    fieldsets = (
        ("Compte", {"fields": ("username", "first_name", "last_name", "email")}),
        ("Médecin", {"fields": ("license_number", "phone", "specialties")}),
    )

    # get_readonly_fields : license_number non modifiable après création
    def get_readonly_fields(self, request, obj=None):
        if obj:  # Modification d'un objet existant
            return self.readonly_fields + ('license_number',)
        return self.readonly_fields


# ---------------------------------------------------------------------------
# 3.3 + 3.5 — Patient (avec AppointmentInline)
# ---------------------------------------------------------------------------
@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'national_id', 'phone', 'birth_date')
    search_fields = ('last_name', 'first_name', 'national_id')
    ordering = ('last_name',)

    # 3.5 — inline : historique des rendez-vous dans la fiche du patient
    inlines = [AppointmentInline]

    # 3.6 — fieldsets (sections Compte et Patient)
    fieldsets = (
        ("Compte", {"fields": ("username", "first_name", "last_name", "email")}),
        ("Patient", {"fields": ("national_id", "phone", "birth_date")}),
    )

    # get_readonly_fields : national_id non modifiable après création
    def get_readonly_fields(self, request, obj=None):
        if obj:  # Modification d'un objet existant
            return self.readonly_fields + ('national_id',)
        return self.readonly_fields
