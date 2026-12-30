from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Annonce, Categorie, Zone


class AnnonceTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.demandeur = User.objects.create_user("d@test.ci", "Motdepasse!42", first_name="Awa", last_name="K")
        self.prestataire = User.objects.create_user(
            "p@test.ci", "Motdepasse!42", first_name="Yao", last_name="B",
            est_demandeur=False, est_prestataire=True)
        self.categorie = Categorie.objects.get(libelle="Plomberie")
        self.zone = Zone.objects.get(libelle="Abobo")

    def donnees(self, **extra):
        data = {"type_annonce": "BESOIN", "titre": "Fuite d’eau", "description": "Sous l’évier",
                "categorie": self.categorie.pk, "zone": self.zone.pk, "budget": ""}
        data.update(extra)
        return data

    def creer(self, auteur=None):
        return Annonce.objects.create(
            auteur=auteur or self.demandeur, categorie=self.categorie, zone=self.zone,
            type_annonce="BESOIN", titre="Fuite", description="Évier")

    def test_publier_les_deux_types(self):
        for user, type_annonce in ((self.demandeur, "BESOIN"), (self.prestataire, "DISPONIBILITE")):
            self.client.force_login(user)
            reponse = self.client.post(reverse("annonces:publier"), self.donnees(type_annonce=type_annonce))
            self.assertRedirects(reponse, reverse("annonces:mes_annonces"))
            self.assertTrue(Annonce.objects.filter(auteur=user, type_annonce=type_annonce).exists())

    def test_type_interdit_selon_le_role(self):
        self.client.force_login(self.demandeur)
        reponse = self.client.post(reverse("annonces:publier"), self.donnees(type_annonce="DISPONIBILITE"))
        self.assertEqual(reponse.status_code, 200)
        self.assertFalse(Annonce.objects.exists())

    def test_champs_obligatoires_et_budget_positif(self):
        self.client.force_login(self.demandeur)
        reponse = self.client.post(reverse("annonces:publier"),
                                   self.donnees(titre="", description="", categorie="", zone="", budget="0"))
        for champ in ("titre", "description", "categorie", "zone", "budget"):
            self.assertIn(champ, reponse.context["form"].errors)

    def test_publication_reservee_aux_connectes(self):
        reponse = self.client.get(reverse("annonces:publier"))
        self.assertEqual(reponse.status_code, 302)

    def test_un_autre_membre_ne_peut_rien_faire(self):
        annonce = self.creer()
        self.client.force_login(self.prestataire)
        for nom in ("modifier", "cloturer", "supprimer"):
            self.assertEqual(self.client.post(reverse(f"annonces:{nom}", args=[annonce.pk])).status_code, 403)
        self.assertEqual(Annonce.objects.get().statut, "OUVERTE")

    def test_auteur_modifie_sans_changer_le_type(self):
        annonce = self.creer()
        self.client.force_login(self.demandeur)
        self.client.post(reverse("annonces:modifier", args=[annonce.pk]),
                         self.donnees(titre="Nouveau", type_annonce="DISPONIBILITE"))
        annonce.refresh_from_db()
        self.assertEqual((annonce.titre, annonce.type_annonce), ("Nouveau", "BESOIN"))

    def test_cloturer_masque_et_bloque_la_modification(self):
        annonce = self.creer()
        self.client.force_login(self.demandeur)
        self.client.post(reverse("annonces:cloturer", args=[annonce.pk]))
        self.assertFalse(Annonce.objects.visibles().exists())
        self.client.post(reverse("annonces:modifier", args=[annonce.pk]), self.donnees(titre="Non"))
        annonce.refresh_from_db()
        self.assertEqual(annonce.titre, "Fuite")

    def test_supprimer(self):
        annonce = self.creer()
        self.client.force_login(self.demandeur)
        url = reverse("annonces:supprimer", args=[annonce.pk])
        self.client.get(url)
        self.assertTrue(Annonce.objects.exists())  # un GET ne supprime rien
        self.client.post(url)
        self.assertFalse(Annonce.objects.exists())

    def test_pages_affichees(self):
        annonce = self.creer()
        self.client.force_login(self.demandeur)
        for url in (reverse("annonces:mes_annonces"), reverse("annonces:publier"),
                    reverse("annonces:modifier", args=[annonce.pk]),
                    reverse("annonces:supprimer", args=[annonce.pk])):
            self.assertEqual(self.client.get(url).status_code, 200, url)
