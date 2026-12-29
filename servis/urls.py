from django.urls import path

from . import views

urlpatterns = [
    path("", views.talepler, name="talepler"),
    path("giris/", views.giris, name="giris"),
    path("talepler/yeni/", views.talep_yeni, name="talep_yeni"),
    path("talepler/<int:talep_id>/", views.talep_detay, name="talep_detay"),
    path("talepler/<int:talep_id>/ata/", views.ata, name="ata"),
    path("talepler/<int:talep_id>/teklif/", views.teklif, name="teklif"),
]
