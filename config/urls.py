from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("comptes/", include("accounts.urls")),
    # Accueil provisoire : le lot 3 le remplacera par sa page d'accueil.
    path("", RedirectView.as_view(pattern_name="accounts:profil"), name="accueil"),
]
