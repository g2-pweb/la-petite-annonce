from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from annonces.models import Annonce, Categorie, Zone


def _annonces_visibles():
    """Base commune : uniquement les annonces ouvertes et les auteurs actifs."""
    return Annonce.objects.visibles().select_related("auteur", "categorie", "zone")


def liste_annonces(request):
    """Liste publique avec filtres GET combinables et pagination."""
    annonces = _annonces_visibles()

    categorie_id = request.GET.get("categorie", "").strip()
    zone_nom = request.GET.get("zone", "").strip()
    type_annonce = request.GET.get("type", "").strip().upper()

    if categorie_id.isdigit():
        annonces = annonces.filter(categorie_id=int(categorie_id))
    else:
        categorie_id = ""

    if zone_nom:
        annonces = annonces.filter(zone__libelle__icontains=zone_nom)

    types_valides = Annonce.Type.values
    if type_annonce in types_valides:
        annonces = annonces.filter(type_annonce=type_annonce)
    else:
        type_annonce = ""

    total = annonces.count()
    page = Paginator(annonces, 9).get_page(request.GET.get("page"))

    parametres = request.GET.copy()
    parametres.pop("page", None)

    return render(request, "consultation/liste.html", {
        "page": page,
        "categories": Categorie.objects.all(),
        "zones": Zone.objects.all(),
        "filtres": {"categorie": categorie_id, "zone": zone_nom, "type": type_annonce},
        "total_resultats": total,
        "querystring": parametres.urlencode(),
    })


def detail_annonce(request, pk):
    """Une annonce clôturée/désactivée n'est pas accessible publiquement."""
    annonce = get_object_or_404(_annonces_visibles(), pk=pk)
    return render(request, "consultation/detail.html", {"annonce": annonce})


def accueil(request):
    """Accueil existant, enrichi avec les données publiques utiles."""
    return render(request, "accueil.html", {
        "categories": Categorie.objects.all(),
        "zones": Zone.objects.all(),
        "annonces": _annonces_visibles()[:6],
    })
