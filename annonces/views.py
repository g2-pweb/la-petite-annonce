from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.permissions import est_proprietaire_ou_admin

from .forms import AnnonceForm, types_autorises
from .models import Annonce


def _annonce_geree(request, pk):
    """RG12 : seul l'auteur (ou un administrateur) gère une annonce."""
    annonce = get_object_or_404(Annonce.objects.select_related("auteur"), pk=pk)
    if not est_proprietaire_ou_admin(request.user, annonce.auteur):
        raise PermissionDenied
    return annonce


@login_required
def mes_annonces(request):
    annonces = request.user.annonces.select_related("categorie", "zone")
    page = Paginator(annonces, 10).get_page(request.GET.get("page"))
    return render(request, "annonces/mes_annonces.html", {"page": page})


@login_required
def publier(request):
    types = types_autorises(request.user)
    if not types:
        raise PermissionDenied
    demande = request.GET.get("type")
    initial = {"type_annonce": demande if demande in types else types[0]}
    form = AnnonceForm(request.POST or None, user=request.user, initial=initial)
    if request.method == "POST" and form.is_valid():
        annonce = form.save(commit=False)
        annonce.auteur = request.user  # jamais lu dans le formulaire
        annonce.save()
        messages.success(request, "Annonce publiée.")
        return redirect("annonces:mes_annonces")
    return render(request, "annonces/formulaire.html", {"form": form, "modification": False})


@login_required
def modifier(request, pk):
    annonce = _annonce_geree(request, pk)
    if not annonce.est_ouverte:
        messages.error(request, "Seule une annonce ouverte peut être modifiée.")
        return redirect("annonces:mes_annonces")
    form = AnnonceForm(request.POST or None, instance=annonce, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Annonce modifiée.")
        return redirect("annonces:mes_annonces")
    return render(request, "annonces/formulaire.html", {"form": form, "modification": True})


@login_required
@require_POST
def cloturer(request, pk):
    annonce = _annonce_geree(request, pk)
    if annonce.est_ouverte:
        annonce.statut = Annonce.Statut.CLOTUREE
        annonce.save(update_fields=["statut", "date_modification"])
        messages.success(request, "Annonce clôturée.")
    return redirect("annonces:mes_annonces")


@login_required
def supprimer(request, pk):
    annonce = _annonce_geree(request, pk)
    if request.method == "POST":
        if annonce.supprimer_ou_desactiver():
            messages.success(request, "Annonce supprimée.")
        else:
            messages.success(request, "Annonce liée à une prestation : elle a été désactivée.")
        return redirect("annonces:mes_annonces")
    return render(request, "annonces/confirmer_suppression.html", {"annonce": annonce})
