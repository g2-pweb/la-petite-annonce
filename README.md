# La Petite Annonce - Lot 1 : comptes et profils

## Lancer le projet (Python 3.10 ou plus)

    python -m venv venv
    venv\Scripts\activate          # Windows
    source venv/bin/activate       # Mac / Linux
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Site : http://127.0.0.1:8000/ - Administration : http://127.0.0.1:8000/admin/
Tests : `python manage.py test`

## À LIRE par les autres lots

**1. Partez de ce projet.** Ajoutez votre application dedans. Si vous avez déjà une base
`db.sqlite3` d'un autre essai, supprimez-la : le modèle utilisateur est personnalisé.

**2. Lien vers un utilisateur** (ne pas importer `django.contrib.auth.models.User`) :

    from django.conf import settings
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="annonces")

Ailleurs : `from django.contrib.auth import get_user_model`.

**3. Champs disponibles**

| Utilisateur | Type |
|---|---|
| id, email (identifiant de connexion, unique) | pas de champ `username` |
| first_name, last_name | texte |
| est_demandeur (True par défaut), est_prestataire | booléens, cumulables |
| is_staff | True = administrateur |
| nom_public | propriété « Awa K. » à afficher publiquement |

| Profil (`user.profil`) | Type |
|---|---|
| presentation, competences | texte |
| telephone, telephone_visible | texte, booléen (False par défaut) |
| zone_intervention | texte libre |
| tarif_indicatif | entier en FCFA, facultatif |

**4. Permissions** (`accounts/permissions.py`)

    from accounts.permissions import demandeur_requis, prestataire_requis, est_proprietaire_ou_admin
    from accounts.permissions import DemandeurRequisMixin, PrestataireRequisMixin

    @demandeur_requis
    def publier_besoin(request): ...

    if not est_proprietaire_ou_admin(request.user, annonce.auteur):
        raise PermissionDenied

Pour une page réservée à tout membre connecté : `@login_required`.

**5. Confidentialité** : ne jamais afficher `email` ni `profil.telephone` directement.
Pour le numéro, utiliser `profil.telephone_pour(request.user)` dans la vue.

**6. URLs** : `accounts:inscription`, `accounts:connexion`, `accounts:deconnexion` (POST),
`accounts:profil`, `accounts:modifier_profil`, `accounts:profil_public` (pk de l'utilisateur).

**7. Pages** : étendez `base.html` et remplissez `{% block contenu %}`.
La route `accueil` (dans `config/urls.py`) est provisoire : le lot 3 la remplace en gardant le nom `accueil`.

## À valider par le groupe
- Un même compte peut être demandeur et prestataire.
- Le numéro est masqué par défaut ; s'il est autorisé, seuls les membres connectés le voient.
- La zone est un texte libre : si le lot 3 veut filtrer par lieu, mieux vaut une liste commune des communes.

## Pas encore inclus
Réinitialisation de mot de passe par e-mail, vérification de l'adresse, limitation des essais de connexion.
