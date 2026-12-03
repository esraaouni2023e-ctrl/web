from django.http import Http404, HttpResponse
from django.shortcuts import render
from .models import Specialty


def home(request, name):
    """Page d'accueil personnalisée."""
    return HttpResponse(f"Hello {name}!")


def listSpecialities(request):
    """Affiche la liste des spécialités médicales."""
    liste = Specialty.objects.all()
    return render(request, "accounts/liste.html", {"specialties": liste})


def detailSpeciality(request, id):
    """Affiche les détails d'une spécialité et ses médecins."""
    try:
        specialty = Specialty.objects.get(pk=id)
        liste_doc = specialty.doctor_set.all()
    except Specialty.DoesNotExist:
        raise Http404("Specialty does not exist")

    return render(request, "accounts/detail_speciality.html", {
        "spec": specialty,
        "doctors": liste_doc,
    })
