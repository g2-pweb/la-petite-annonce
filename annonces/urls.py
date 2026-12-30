from django.urls import path

from . import views

app_name = "annonces"

urlpatterns = [
    path("mes-annonces/", views.mes_annonces, name="mes_annonces"),
    path("publier/", views.publier, name="publier"),
    path("<int:pk>/modifier/", views.modifier, name="modifier"),
    path("<int:pk>/cloturer/", views.cloturer, name="cloturer"),
    path("<int:pk>/supprimer/", views.supprimer, name="supprimer"),
]
