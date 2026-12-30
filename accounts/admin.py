from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Profil, Utilisateur


class ProfilInline(admin.StackedInline):
    model = Profil
    can_delete = False


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    ordering = ("email",)
    list_display = ("email", "first_name", "last_name", "est_demandeur", "est_prestataire", "is_active")
    list_filter = ("est_demandeur", "est_prestataire", "is_staff", "is_active")
    search_fields = ("email", "first_name", "last_name")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Identité", {"fields": ("first_name", "last_name")}),
        ("Rôles", {"fields": ("est_demandeur", "est_prestataire")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = ((None, {"fields": ("email", "first_name", "last_name", "password1", "password2")}),)

    def get_inlines(self, request, obj):
        return [ProfilInline] if obj else []
