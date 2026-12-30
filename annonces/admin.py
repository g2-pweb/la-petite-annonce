from django.contrib import admin

from .models import Annonce, Categorie, Zone


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ("libelle", "description")
    search_fields = ("libelle",)


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    search_fields = ("libelle",)


@admin.register(Annonce)
class AnnonceAdmin(admin.ModelAdmin):
    list_display = ("titre", "type_annonce", "auteur", "categorie", "zone", "statut", "date_publication")
    list_filter = ("type_annonce", "statut", "categorie", "zone")
    search_fields = ("titre", "description", "auteur__email")
    list_select_related = ("auteur", "categorie", "zone")
    readonly_fields = ("date_publication", "date_modification")
    actions = ["desactiver"]

    @admin.action(description="Désactiver les annonces sélectionnées", permissions=["change"])
    def desactiver(self, request, queryset):
        nombre = queryset.update(statut=Annonce.Statut.DESACTIVEE)
        self.message_user(request, f"{nombre} annonce(s) désactivée(s).")
