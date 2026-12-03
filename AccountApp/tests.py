from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Doctor, Patient, Specialty


class AccountModelsTests(TestCase):
    def test_patient_birth_date_must_be_in_past(self):
        patient = Patient(
            username='patient_test',
            first_name='Ali',
            last_name='Ben',
            national_id='12345678',
            phone='98765432',
            birth_date=timezone.localdate(),
        )
        with self.assertRaises(ValidationError):
            patient.full_clean(exclude=['password'])

    def test_doctor_license_and_specialties(self):
        spec = Specialty.objects.create(name='Cardiologie')
        doc = Doctor.objects.create_user(
            username='doc_test',
            password='secret',
            first_name='Sami',
            last_name='Trabelsi',
            license_number='123456',
            phone='12345678',
        )
        doc.specialties.add(spec)
        self.assertEqual(doc.specialties.count(), 1)

    def test_home_view(self):
        response = self.client.get(reverse('homePage', args=['Esraa']))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hello Esraa!')

    def test_listspecialities_view(self):
        Specialty.objects.create(name='Dermatologie')
        response = self.client.get(reverse('listSpecialities'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dermatologie')

    def test_detailspeciality_view(self):
        spec = Specialty.objects.create(name='Pédiatrie')
        doc = Doctor.objects.create_user(
            username='doc_ped',
            password='secret',
            first_name='Amel',
            last_name='Khelifi',
            license_number='111222',
            phone='22334455',
        )
        doc.specialties.add(spec)
        response = self.client.get(reverse('detailSpeciality', args=[spec.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Pédiatrie')
        self.assertContains(response, 'Amel Khelifi')

    def test_detailspeciality_404(self):
        response = self.client.get(reverse('detailSpeciality', args=[99999]))
        self.assertEqual(response.status_code, 404)
