from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator, RegexValidator
from django.utils import timezone


class User(AbstractUser):
    """Modèle utilisateur personnalisé. Point d'extension du projet."""
    pass


class Specialty(models.Model):
    """Spécialité médicale (liste ouverte)."""
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name = 'Spécialité'
        verbose_name_plural = 'Spécialités'

    def __str__(self):
        return self.name


def validate_past_date(value):
    """Vérifie que la date est antérieure à la date du jour."""
    if value >= timezone.localdate():
        raise ValidationError(
            "La date de naissance doit être antérieure à la date du jour."
        )


class Doctor(User):
    """Médecin — hérite de User (héritage multi-tables)."""
    license_number = models.CharField(
        max_length=6,
        unique=True,
        validators=[MinLengthValidator(6)],
        verbose_name="Numéro d'inscription à l'ordre",
    )
    phone = models.CharField(
        max_length=8,
        blank=True,
        validators=[RegexValidator(r'^\d{8}$', message="Le téléphone doit contenir exactement 8 chiffres.")],
        verbose_name='Téléphone',
    )
    specialties = models.ManyToManyField(
        Specialty,
        blank=True,
        verbose_name='Spécialités',
    )

    class Meta:
        verbose_name = 'Médecin'
        verbose_name_plural = 'Médecins'

    def __str__(self):
        return f"Dr. {self.last_name} {self.first_name}"


class Patient(User):
    """Patient — hérite de User (héritage multi-tables)."""
    national_id = models.CharField(
        max_length=8,
        unique=True,
        validators=[RegexValidator(r'^\d{8}$', message="Le CIN doit contenir exactement 8 chiffres.")],
        verbose_name='Numéro CIN',
    )
    phone = models.CharField(
        max_length=8,
        validators=[RegexValidator(r'^\d{8}$', message="Le téléphone doit contenir exactement 8 chiffres.")],
        verbose_name='Téléphone',
    )
    birth_date = models.DateField(
        validators=[validate_past_date],
        verbose_name='Date de naissance',
    )

    class Meta:
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'

    def __str__(self):
        return f"{self.last_name} {self.first_name}"
