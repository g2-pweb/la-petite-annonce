from django.urls import path

from . import views

app_name = "consultation"

urlpatterns = [
    path("", views.liste_annonces, name="liste"),
    path("<int:pk>/", views.detail_annonce, name="detail"),
]
