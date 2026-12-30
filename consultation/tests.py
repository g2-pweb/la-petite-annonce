from django.test import TestCase
from django.urls import reverse

from accounts.models import Utilisateur
from annonces.models import Annonce, Categorie, Zone


class ConsultationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = Utilisateur.objects.create_user(email="auteur@example.com", password="Test1234!", first_name="Awa", last_name="Kone")
        cls.categorie = Categorie.objects.create(libelle="Ménage")
        cls.zone = Zone.objects.create(libelle="Cocody")
        cls.annonce = Annonce.objects.create(auteur=cls.user, categorie=cls.categorie, zone=cls.zone,
            type_annonce=Annonce.Type.BESOIN, titre="Recherche aide ménagère", description="Besoin régulier.")

    def test_liste_affiche_annonces_ouvertes(self):
        response = self.client.get(reverse("consultation:liste"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Recherche aide ménagère")

    def test_filtre_categorie_et_zone(self):
        response = self.client.get(reverse("consultation:liste"), {"categorie": self.categorie.pk, "zone": self.zone.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_resultats"], 1)

    def test_detail_annonce_ouverte(self):
        response = self.client.get(reverse("consultation:detail", args=[self.annonce.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Recherche aide ménagère")

    def test_detail_annonce_cloturee_inaccessible(self):
        self.annonce.statut = Annonce.Statut.CLOTUREE
        self.annonce.save()
        response = self.client.get(reverse("consultation:detail", args=[self.annonce.pk]))
        self.assertEqual(response.status_code, 404)
