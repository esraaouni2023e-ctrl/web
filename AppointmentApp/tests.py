from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase
from django.utils import timezone

from AccountApp.models import Doctor, Patient
from .models import Appointment


class AppointmentModelTests(TestCase):
    def setUp(self):
        self.doctor = Doctor.objects.create_user(
            username='doc1',
            password='secret',
            first_name='Sami',
            last_name='Trabelsi',
            license_number='654321',
            phone='12345678',
        )
        self.patient = Patient.objects.create_user(
            username='pat1',
            password='secret',
            first_name='Esraa',
            last_name='Ouni',
            national_id='87654321',
            phone='87654321',
            birth_date=date(2000, 1, 1),
        )

    def test_appointment_date_cannot_be_past_on_create(self):
        appt = Appointment(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() - timedelta(hours=1),
            reason='Consultation',
        )
        with self.assertRaises(ValidationError):
            appt.full_clean()

    def test_past_appointment_remains_editable_if_date_unchanged(self):
        past_dt = timezone.now() - timedelta(days=1)
        appt = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=past_dt,
            reason='Consultation',
        )
        appt.status = Appointment.Status.CONFIRMED
        appt.full_clean()

    def test_unique_doctor_appointment_date(self):
        future_dt = timezone.now() + timedelta(days=1)
        Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=future_dt,
            reason='Consultation 1',
        )
        with self.assertRaises(IntegrityError):
            Appointment.objects.create(
                doctor=self.doctor,
                patient=self.patient,
                appointment_date=future_dt,
                reason='Consultation 2',
            )
