from django.db import migrations

CATEGORIES = ["Ménage", "Plomberie", "Électricité", "Déménagement", "Réparation", "Courses", "Autre service"]
ZONES = ["Abobo", "Adjamé", "Anyama", "Attécoubé", "Bingerville", "Cocody", "Koumassi",
         "Marcory", "Plateau", "Port-Bouët", "Songon", "Treichville", "Yopougon"]


def ajouter(apps, schema_editor):
    base = schema_editor.connection.alias
    for nom, libelles in (("Categorie", CATEGORIES), ("Zone", ZONES)):
        modele = apps.get_model("annonces", nom)
        for libelle in libelles:
            modele.objects.using(base).get_or_create(libelle=libelle)


class Migration(migrations.Migration):
    dependencies = [("annonces", "0001_initial")]
    operations = [migrations.RunPython(ajouter, migrations.RunPython.noop)]
