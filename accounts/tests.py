from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory, TestCase
from django.urls import reverse

from .models import Utilisateur
from .permissions import prestataire_requis

MDP = "Tr3s-Solide-2026!"


def creer(email="awa@exemple.ci", **extra):
    return Utilisateur.objects.create_user(email, MDP, first_name="Awa", last_name="Kone", **extra)


class ComptesTests(TestCase):
    def inscrire(self, **extra):
        data = {"first_name": "Awa", "last_name": "Kone", "email": "awa@exemple.ci",
                "est_demandeur": "on", "password1": MDP, "password2": MDP, **extra}
        return self.client.post(reverse("accounts:inscription"), data)

    def test_inscription_hache_le_mot_de_passe_et_cree_le_profil(self):
        self.assertRedirects(self.inscrire(), reverse("accounts:modifier_profil"))
        user = Utilisateur.objects.get()
        self.assertNotEqual(user.password, MDP)
        self.assertTrue(user.check_password(MDP))
        self.assertIsNotNone(user.profil)

    def test_inscription_ne_permet_pas_de_devenir_admin(self):
        self.inscrire(is_staff="on", is_superuser="on")
        user = Utilisateur.objects.get()
        self.assertFalse(user.is_staff or user.is_superuser)

    def test_email_en_double_refuse(self):
        creer()
        self.inscrire(email="AWA@exemple.ci")
        self.assertEqual(Utilisateur.objects.count(), 1)

    def test_role_obligatoire(self):
        self.inscrire(est_demandeur="")
        self.assertEqual(Utilisateur.objects.count(), 0)

    def test_connexion_et_deconnexion(self):
        creer()
        r = self.client.post(reverse("accounts:connexion"), {"username": "AWA@exemple.ci", "password": MDP})
        self.assertRedirects(r, reverse("accounts:profil"))
        r = self.client.post(reverse("accounts:deconnexion"))
        self.assertRedirects(r, reverse("accounts:connexion"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_profil_protege(self):
        for nom in ("profil", "modifier_profil"):
            r = self.client.get(reverse(f"accounts:{nom}"))
            self.assertEqual(r.status_code, 302)
            self.assertIn(reverse("accounts:connexion"), r.url)

    def test_modification_du_profil(self):
        user = creer()
        self.client.force_login(user)
        r = self.client.post(reverse("accounts:modifier_profil"), {
            "first_name": "Awa", "last_name": "Kone", "est_prestataire": "on",
            "telephone": "07 01 02 03 04", "competences": "Plomberie", "tarif_indicatif": "5000"})
        self.assertRedirects(r, reverse("accounts:profil"))
        user.refresh_from_db()
        self.assertTrue(user.est_prestataire)
        self.assertEqual(user.profil.telephone, "0701020304")

    def test_coordonnees_protegees(self):
        membre = creer(est_prestataire=True)
        membre.profil.telephone = "0701020304"
        membre.profil.save()
        url = reverse("accounts:profil_public", args=[membre.pk])
        autre = creer("autre@exemple.ci")
        r = self.client.get(url)
        self.assertNotContains(r, "0701020304")
        self.assertNotContains(r, "awa@exemple.ci")
        self.client.force_login(autre)
        self.assertNotContains(self.client.get(url), "0701020304")
        membre.profil.telephone_visible = True
        membre.profil.save()
        self.assertContains(self.client.get(url), "0701020304")
        self.client.logout()
        self.assertNotContains(self.client.get(url), "0701020304")

    def test_pas_de_page_publique_pour_un_demandeur(self):
        r = self.client.get(reverse("accounts:profil_public", args=[creer().pk]))
        self.assertEqual(r.status_code, 404)

    def test_decorateur_prestataire(self):
        vue = prestataire_requis(lambda request: HttpResponse("ok"))
        request = RequestFactory().get("/")
        request.user = creer()
        with self.assertRaises(PermissionDenied):
            vue(request)
        request.user.est_prestataire = True
        self.assertEqual(vue(request).status_code, 200)

    def test_superutilisateur_et_admin(self):
        admin = Utilisateur.objects.create_superuser("a@exemple.ci", MDP, first_name="A", last_name="B")
        self.client.force_login(admin)
        for url in ("admin:accounts_utilisateur_changelist", "admin:accounts_utilisateur_add"):
            self.assertEqual(self.client.get(reverse(url)).status_code, 200)
        r = self.client.get(reverse("admin:accounts_utilisateur_change", args=[admin.pk]))
        self.assertEqual(r.status_code, 200)
