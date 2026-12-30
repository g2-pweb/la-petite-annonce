from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.db.models import ProtectedError


class Categorie(models.Model):
    libelle = models.CharField("libellé", max_length=100, unique=True)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = "catégorie"
        ordering = ["libelle"]

    def __str__(self):
        return self.libelle


class Zone(models.Model):
    libelle = models.CharField("libellé", max_length=100, unique=True)

    class Meta:
        ordering = ["libelle"]

    def __str__(self):
        return self.libelle


class AnnonceQuerySet(models.QuerySet):
    def visibles(self):
        """Annonces à afficher dans les listes et la recherche (RG11)."""
        return self.filter(statut=Annonce.Statut.OUVERTE, auteur__is_active=True)


class Annonce(models.Model):
    class Type(models.TextChoices):
        BESOIN = "BESOIN", "Besoin (je cherche un service)"
        DISPONIBILITE = "DISPONIBILITE", "Disponibilité (je propose un service)"

    class Statut(models.TextChoices):
        OUVERTE = "OUVERTE", "Ouverte"
        CLOTUREE = "CLOTUREE", "Clôturée"
        DESACTIVEE = "DESACTIVEE", "Désactivée"

    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="annonces")
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name="annonces",
                                  verbose_name="catégorie")
    zone = models.ForeignKey(Zone, on_delete=models.PROTECT, related_name="annonces")
    type_annonce = models.CharField("type d'annonce", max_length=13, choices=Type.choices)
    titre = models.CharField(max_length=150)
    description = models.TextField(max_length=3000)
    budget = models.PositiveIntegerField("budget (FCFA)", null=True, blank=True,
                                         validators=[MinValueValidator(1)])
    date_publication = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.OUVERTE)

    objects = AnnonceQuerySet.as_manager()

    class Meta:
        ordering = ["-date_publication"]
        indexes = [models.Index(fields=["type_annonce", "statut", "categorie", "zone"], name="idx_annonce_recherche")]

    def __str__(self):
        return self.titre

    @property
    def est_ouverte(self):
        return self.statut == self.Statut.OUVERTE

    def supprimer_ou_desactiver(self):
        """RG13 : une annonce liée à une prestation est désactivée, pas supprimée.
        Renvoie True si elle a été supprimée."""
        pk = self.pk
        try:
            with transaction.atomic():
                self.delete()
            return True
        except ProtectedError:
            self.pk = pk
            self.statut = self.Statut.DESACTIVEE
            self.save(update_fields=["statut", "date_modification"])
            return False
