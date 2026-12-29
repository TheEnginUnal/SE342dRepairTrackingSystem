from django.urls import path

from . import views

urlpatterns = [
    path("", views.talepler, name="talepler"),
    path("giris/", views.giris, name="giris"),
    path("talepler/<int:talep_id>/", views.talep_detay, name="talep_detay"),
]
