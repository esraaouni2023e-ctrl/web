from django.urls import path
from .views import home, listSpecialities, detailSpeciality

urlpatterns = [
    path('home/<str:name>/', home, name="homePage"),
    path('specialities/', listSpecialities, name="listSpecialities"),
    path('specialities/<int:id>/', detailSpeciality, name="detailSpeciality"),
]
