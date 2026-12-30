from django import forms

from .models import Annonce


def types_autorises(user):
    """RG08 : un besoin est publié par un demandeur, une disponibilité par un prestataire."""
    types = []
    if user.est_demandeur:
        types.append(Annonce.Type.BESOIN)
    if user.est_prestataire:
        types.append(Annonce.Type.DISPONIBILITE)
    return types


class AnnonceForm(forms.ModelForm):
    class Meta:
        model = Annonce
        fields = ("type_annonce", "titre", "description", "categorie", "zone", "budget")
        widgets = {"description": forms.Textarea(attrs={"rows": 6})}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            # Le type ne change plus : des réponses peuvent déjà en dépendre.
            del self.fields["type_annonce"]
        else:
            autorises = types_autorises(user)
            self.fields["type_annonce"].choices = [(t.value, t.label) for t in autorises]
