from django.shortcuts import render

from .models import Annonce, Categorie


def accueil(request):
    """Page d'accueil (le lot 3 pourra y ajouter la recherche)."""
    return render(request, "accueil.html", {
        "categories": Categorie.objects.all(),
        "annonces": Annonce.objects.visibles().select_related("categorie", "zone")[:6],
    })