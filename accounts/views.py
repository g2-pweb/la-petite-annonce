from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.debug import sensitive_post_parameters

from .forms import ConnexionForm, InscriptionForm, ProfilForm, UtilisateurForm
from .models import Profil, Utilisateur


@sensitive_post_parameters()
def inscription(request):
    if request.user.is_authenticated:
        return redirect("accounts:profil")
    form = InscriptionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        messages.success(request, "Bienvenue ! Complétez votre profil.")
        return redirect("accounts:modifier_profil")
    return render(request, "accounts/inscription.html", {"form": form})


class Connexion(LoginView):
    template_name = "accounts/connexion.html"
    authentication_form = ConnexionForm
    redirect_authenticated_user = True


@login_required
def mon_profil(request):
    profil, _ = Profil.objects.get_or_create(utilisateur=request.user)
    return render(request, "accounts/profil.html", {"profil": profil})


@login_required
def modifier_profil(request):
    # On ne modifie que request.user : aucun identifiant n'est lu dans l'URL.
    profil, _ = Profil.objects.get_or_create(utilisateur=request.user)
    data = request.POST or None
    user_form = UtilisateurForm(data, instance=Utilisateur.objects.get(pk=request.user.pk))
    profil_form = ProfilForm(data, instance=profil)
    if request.method == "POST":
        valides = [user_form.is_valid(), profil_form.is_valid()]
        if all(valides):
            with transaction.atomic():
                user_form.save()
                profil_form.save()
            messages.success(request, "Profil mis à jour.")
            return redirect("accounts:profil")
    return render(request, "accounts/modifier_profil.html",
                  {"user_form": user_form, "profil_form": profil_form})


def profil_public(request, pk):
    """Seuls les prestataires actifs ont une page publique."""
    membre = get_object_or_404(Utilisateur, pk=pk, is_active=True, est_prestataire=True)
    profil, _ = Profil.objects.get_or_create(utilisateur=membre)
    return render(request, "accounts/profil_public.html", {
        "membre": membre, "profil": profil, "telephone": profil.telephone_pour(request.user),
    })
