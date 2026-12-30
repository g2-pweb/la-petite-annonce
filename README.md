# La Petite Annonce - Lots 1 (comptes) et 2 (annonces)

## Lancer le projet (Python 3.10 ou plus, MariaDB 10.5 ou plus)

Attention : le MariaDB fourni avec XAMPP (10.4) est trop ancien pour Django 5.2.
Installez MariaDB depuis mariadb.org.

1. Créer la base, dans la console MariaDB :

       CREATE DATABASE la_petite_annonce CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

2. Installer et lancer :

       python -m venv venv
       venv\Scripts\activate          # Windows
       source venv/bin/activate       # Mac / Linux
       pip install -r requirements.txt
       set DB_PASSWORD=votre_mot_de_passe            # Windows, invite de commandes
       $env:DB_PASSWORD="votre_mot_de_passe"         # Windows, PowerShell
       export DB_PASSWORD=votre_mot_de_passe         # Mac / Linux
       python manage.py migrate
       python manage.py createsuperuser
       python manage.py runserver

Par défaut : base `la_petite_annonce`, utilisateur `root`, serveur `127.0.0.1:3306`.
Autres réglages : `DB_NAME`, `DB_USER`, `DB_HOST`, `DB_PORT`.
Les tables sont créées par `migrate` : n'exécutez pas le script SQL du document de conception.

Sur Linux, installer d'abord `libmariadb-dev` et `pkg-config`.

Site : http://127.0.0.1:8000/ - Administration : http://127.0.0.1:8000/admin/
Tests : `python manage.py test` (l'utilisateur MariaDB doit pouvoir créer une base de test).

## À LIRE par les autres lots

**1. Partez de ce projet.** Ajoutez votre application dedans.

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

## Lot 2 : annonces et catégories

**Modèles** (`annonces/models.py`)

| Annonce | Valeur |
|---|---|
| auteur | utilisateur (`user.annonces`) |
| type_annonce | `BESOIN` ou `DISPONIBILITE` (non modifiable après publication) |
| titre, description | obligatoires |
| categorie, zone | obligatoires, gérées dans l'administration (liste de départ fournie) |
| budget | FCFA, facultatif |
| statut | `OUVERTE` (défaut), `CLOTUREE`, `DESACTIVEE` |
| date_publication, date_modification | automatiques |

**URLs** : `annonces:mes_annonces`, `annonces:publier` (`?type=BESOIN` ou `DISPONIBILITE`),
`annonces:modifier`, `annonces:cloturer` (POST), `annonces:supprimer` (les trois avec pk).

**Lot 3 (recherche)** : partir de `Annonce.objects.visibles()` (annonces ouvertes, auteurs actifs),
puis filtrer sur `categorie` et `zone`. Les pages liste publique et détail restent à faire.
Après publication, on arrive sur « Mes annonces » ; à changer si vous préférez la page de détail.

**Lot 4 (réponses)** : répondre seulement si `annonce.type_annonce == "BESOIN"` et `annonce.est_ouverte`.
`Reponse.annonce` en `on_delete=models.CASCADE`. À l'acceptation, passer l'annonce à `CLOTUREE`.

**Lot 5 (prestations)** : `Prestation.reponse` doit être en `on_delete=models.PROTECT`. Ainsi, supprimer
une annonce liée à une prestation la désactive (RG13). La suppression depuis l'administration est alors
bloquée ; utiliser l'action « Désactiver ».

**À valider par le groupe** : une annonce clôturée ne peut pas être rouverte.
La zone du profil (lot 1) reste un texte libre, distincte de la table `Zone` des annonces.


## Lot 3 — Consultation et recherche

- Accueil : recherche rapide par catégorie et zone, accès à toutes les annonces.
- Consultation : `/rechercher/` affiche les annonces ouvertes, avec filtres catégorie, zone et type.
- Détail : `/rechercher/<id>/` affiche une annonce publique ouverte et le nom public de son auteur.
- Les annonces clôturées/désactivées et celles d'auteurs inactifs ne sont pas consultables publiquement.
- Les filtres utilisent des paramètres GET et restent conservés lors de la pagination.
- Aucun e-mail ni numéro de téléphone n'est affiché sur les pages publiques.

Tests : `python manage.py test consultation`.
