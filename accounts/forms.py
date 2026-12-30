import re

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Profil, Utilisateur


class RolesMixin:
    def clean(self):
        data = super().clean()
        if not data.get("est_demandeur") and not data.get("est_prestataire"):
            raise forms.ValidationError("Choisissez au moins un rôle : demandeur ou prestataire.")
        return data


class InscriptionForm(RolesMixin, UserCreationForm):
    est_demandeur = forms.BooleanField(label="Je cherche des services", required=False, initial=True)
    est_prestataire = forms.BooleanField(label="Je propose des services", required=False)

    class Meta:
        model = Utilisateur
        fields = ("first_name", "last_name", "email", "est_demandeur", "est_prestataire")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if Utilisateur.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Un compte existe déjà avec cette adresse.")
        return email


class ConnexionForm(AuthenticationForm):
    username = forms.EmailField(label="Adresse e-mail", widget=forms.EmailInput(attrs={"autofocus": True}))


class UtilisateurForm(RolesMixin, forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = ("first_name", "last_name", "est_demandeur", "est_prestataire")
        labels = {"est_demandeur": "Je cherche des services", "est_prestataire": "Je propose des services"}


class ProfilForm(forms.ModelForm):
    class Meta:
        model = Profil
        fields = ("presentation", "telephone", "telephone_visible",
                  "zone_intervention", "competences", "tarif_indicatif")

    def clean_telephone(self):
        numero = re.sub(r"[\s.\-]", "", self.cleaned_data["telephone"])
        if numero and not re.fullmatch(r"\+?\d{8,15}", numero):
            raise forms.ValidationError("Numéro invalide (8 à 15 chiffres, + facultatif).")
        return numero
