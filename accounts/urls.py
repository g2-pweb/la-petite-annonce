from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("inscription/", views.inscription, name="inscription"),
    path("connexion/", views.Connexion.as_view(), name="connexion"),
    path("deconnexion/", LogoutView.as_view(), name="deconnexion"),
    path("profil/", views.mon_profil, name="profil"),
    path("profil/modifier/", views.modifier_profil, name="modifier_profil"),
    path("prestataires/<int:pk>/", views.profil_public, name="profil_public"),
]
