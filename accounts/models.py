from django.conf import settings
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.db.models.functions import Lower


class UtilisateurManager(BaseUserManager):
    use_in_migrations = True

    def _creer(self, email, password, **extra):
        if not email:
            raise ValueError("L'adresse e-mail est obligatoire.")
        user = self.model(email=email.strip().lower(), **extra)
        user.set_password(password)  # mot de passe haché par Django
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._creer(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.update(is_staff=True, is_superuser=True)
        return self._creer(email, password, **extra)

    def get_by_natural_key(self, email):
        return self.get(email__iexact=email)


class Utilisateur(AbstractUser):
    """Compte unique : il peut être demandeur, prestataire, ou les deux.
    L'administrateur est un compte avec is_staff=True."""

    username = None
    email = models.EmailField("adresse e-mail", unique=True)
    first_name = models.CharField("prénom", max_length=150)
    last_name = models.CharField("nom", max_length=150)
    est_demandeur = models.BooleanField("demandeur", default=True)
    est_prestataire = models.BooleanField("prestataire", default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]
    objects = UtilisateurManager()

    class Meta:
        verbose_name = "utilisateur"
        constraints = [models.UniqueConstraint(Lower("email"), name="email_unique_sans_casse")]

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    @property
    def nom_public(self):
        """Nom affichable sur les pages publiques : « Awa K. »."""
        initiale = f" {self.last_name[0].upper()}." if self.last_name else ""
        return f"{self.first_name}{initiale}" or "Utilisateur"

    def __str__(self):
        return self.nom_public


class Profil(models.Model):
    utilisateur = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profil")
    presentation = models.TextField("présentation", blank=True, max_length=1000)
    telephone = models.CharField("téléphone", max_length=20, blank=True)
    telephone_visible = models.BooleanField("montrer mon numéro aux membres connectés", default=False)
    zone_intervention = models.CharField("zone (commune, quartier)", max_length=150, blank=True)
    competences = models.TextField("compétences", blank=True, max_length=1000)
    tarif_indicatif = models.PositiveIntegerField("tarif indicatif (FCFA)", null=True, blank=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "profil"

    def telephone_pour(self, lecteur):
        """À utiliser partout où l'on veut afficher le numéro. Renvoie "" si non autorisé."""
        if lecteur.is_authenticated and lecteur.is_active:
            if lecteur.pk == self.utilisateur_id or lecteur.is_staff or self.telephone_visible:
                return self.telephone
        return ""

    def __str__(self):
        return f"Profil de {self.utilisateur.nom_public}"
