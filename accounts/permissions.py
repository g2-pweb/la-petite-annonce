"""Règles d'accès réutilisables par les autres lots."""
from functools import wraps

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def est_proprietaire_ou_admin(user, proprietaire):
    return user.is_authenticated and (user.pk == proprietaire.pk or user.is_staff)


def _exiger(attribut):
    def decorateur(vue):
        @wraps(vue)
        def enveloppe(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if not getattr(request.user, attribut):
                raise PermissionDenied
            return vue(request, *args, **kwargs)
        return enveloppe
    return decorateur


demandeur_requis = _exiger("est_demandeur")
prestataire_requis = _exiger("est_prestataire")


class DemandeurRequisMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.est_demandeur


class PrestataireRequisMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.est_prestataire
