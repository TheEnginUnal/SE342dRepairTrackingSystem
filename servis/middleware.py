"""Demo kullanıcı seçimi.

Kimlik doğrulama vize kapsamı dışındadır (Varsayım 7): kullanıcı listeden seçilir
ve seçimi imzalı oturum çerezinde tutulur. Rol kontrolleri services.py içindedir.
"""
from django.shortcuts import redirect
from django.urls import reverse

from .models import Kullanici


class AktifKullaniciMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        kimlik = request.session.get("kullanici_id")
        request.kullanici = (
            Kullanici.objects.filter(pk=kimlik, is_active=True).first() if kimlik else None
        )
        if request.kullanici is None and request.path != reverse("giris"):
            return redirect("giris")
        return self.get_response(request)


def ortak_baglam(request):
    return {"kullanici": getattr(request, "kullanici", None)}
