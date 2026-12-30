import mimetypes

from django.contrib import admin
from django.urls import include, path

from consultation import views as consultation_views

# Certains PC Windows déclarent mal les fichiers CSS : le navigateur les ignore alors.
mimetypes.add_type("text/css", ".css", True)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("comptes/", include("accounts.urls")),
    path("annonces/", include("annonces.urls")),
    path("rechercher/", include("consultation.urls")),
    path("", consultation_views.accueil, name="accueil"),
]