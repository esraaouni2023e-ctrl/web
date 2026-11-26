from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.utils import timezone


class Appointment(models.Model):
    """Rendez-vous médical."""

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'En attente'
        CONFIRMED = 'CONFIRMED', 'Confirmé'
        CANCELLED = 'CANCELLED', 'Annulé'

    doctor = models.ForeignKey(
        'AccountApp.Doctor',
        on_delete=models.CASCADE,
        related_name='appointments',
        verbose_name='Médecin',
    )
    patient = models.ForeignKey(
        'AccountApp.Patient',
        on_delete=models.CASCADE,
        related_name='appointments',
        verbose_name='Patient',
    )
    appointment_date = models.DateTimeField(
        verbose_name='Date du rendez-vous',
    )
    reason = models.TextField(
        verbose_name='Motif',
    )
    prescription = models.FileField(
        upload_to='prescriptions/',
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
        verbose_name='Ordonnance',
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name='Statut',
    )
    duration_minutes = models.PositiveIntegerField(
        default=30,
        verbose_name='Durée (minutes)',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Créé le')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Modifié le')

    class Meta:
        ordering = ['appointment_date']
        verbose_name = 'Rendez-vous'
        verbose_name_plural = 'Rendez-vous'
        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'appointment_date'],
                name='unique_doctor_appointment_date',
            ),
        ]

    def clean(self):
        """
        Vérifie que appointment_date est postérieure à maintenant.
        La règle s'applique à la création ou lorsque la date est modifiée :
        un rendez-vous passé doit rester modifiable (ex. pour ajouter l'ordonnance).
        """
        super().clean()
        if self.appointment_date:
            # À la création (pas encore de pk) ou si la date a été modifiée
            if not self.pk:
                # Création : la date doit être dans le futur
                if self.appointment_date <= timezone.now():
                    raise models.ValidationError({
                        'appointment_date': "La date du rendez-vous doit être postérieure à maintenant."
                    })
            else:
                # Modification : vérifier seulement si la date a changé
                try:
                    old = Appointment.objects.get(pk=self.pk)
                    if old.appointment_date != self.appointment_date:
                        if self.appointment_date <= timezone.now():
                            raise models.ValidationError({
                                'appointment_date': "La date du rendez-vous doit être postérieure à maintenant."
                            })
                except Appointment.DoesNotExist:
                    # Objet pas encore en base (cas limite)
                    if self.appointment_date <= timezone.now():
                        raise models.ValidationError({
                            'appointment_date': "La date du rendez-vous doit être postérieure à maintenant."
                        })

    def __str__(self):
        return f"RDV {self.doctor} — {self.patient} le {self.appointment_date}"
