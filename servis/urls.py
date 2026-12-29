from django.urls import path

from . import views

urlpatterns = [
    path("", views.talepler, name="talepler"),
    path("acik-isler/", views.acik_isler, name="acik_isler"),
    path("giris/", views.giris, name="giris"),
    path("cikis/", views.cikis, name="cikis"),
    path("kayit/", views.kayit, name="kayit"),
    path("cihazlar/yeni/", views.cihaz_yeni, name="cihaz_yeni"),
    path("talepler/yeni/", views.talep_yeni, name="talep_yeni"),
    path("talepler/<int:talep_id>/", views.talep_detay, name="talep_detay"),
    path("talepler/<int:talep_id>/ata/", views.ata, name="ata"),
    path("talepler/<int:talep_id>/teklif/", views.teklif, name="teklif"),
    path("talepler/<int:talep_id>/kabul/", views.kabul, name="kabul"),
    path("talepler/<int:talep_id>/reddet/", views.reddet, name="reddet"),
    path("talepler/<int:talep_id>/onarim/baslat/", views.onarim_baslat, name="onarim_baslat"),
    path("talepler/<int:talep_id>/onarim/tamamla/", views.onarim_tamamla, name="onarim_tamamla"),
    path("talepler/<int:talep_id>/teslim/", views.teslim, name="teslim"),
]
