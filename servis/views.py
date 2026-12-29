from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import services
from .models import Kullanici, ServisTalebi


def giris(request):
    """Demo kullanıcısı seçme ekranı."""
    if request.method == "POST":
        secilen = get_object_or_404(Kullanici, pk=request.POST.get("kullanici_id"), is_active=True)
        request.session["kullanici_id"] = secilen.pk
        return redirect("talepler")
    kullanicilar = Kullanici.objects.filter(is_active=True).order_by("user_id")
    gruplar = [(ad, [k for k in kullanicilar if k.role == rol]) for rol, ad in Kullanici.ROLLER]
    return render(request, "servis/giris.html", {"gruplar": gruplar})


def _gorunen_talepler(kullanici):
    """Müşteri kendi taleplerini, teknisyen kendisine atananları, koordinatör hepsini görür."""
    talepler = ServisTalebi.objects.select_related("customer", "device", "assigned_technician")
    if kullanici.role == Kullanici.MUSTERI:
        talepler = talepler.filter(customer=kullanici)
    elif kullanici.role == Kullanici.TEKNISYEN:
        talepler = talepler.filter(assigned_technician=kullanici)
    return talepler.order_by("-opened_at")


def talepler(request):
    return render(request, "servis/talepler.html", {"talepler": _gorunen_talepler(request.kullanici)})


def _islem_yap(request, talep_id, fonksiyon, basari, *args):
    """Servis fonksiyonunu çalıştırır, sonucu mesaj olarak gösterip detaya döner."""
    try:
        fonksiyon(request.kullanici, talep_id, *args)
        messages.success(request, basari)
    except services.IslemHatasi as hata:
        messages.error(request, str(hata))
    return redirect("talep_detay", talep_id=talep_id)


def talep_detay(request, talep_id):
    talep = get_object_or_404(_gorunen_talepler(request.kullanici), pk=talep_id)
    baglam = {
        "talep": talep,
        "teklif": talep.teklifler.select_related("prepared_by_technician").order_by("-created_at").first(),
        "onarim": getattr(talep, "onarim", None),
        "teknisyenler": Kullanici.objects.filter(role=Kullanici.TEKNISYEN, is_active=True).order_by("user_id"),
    }
    return render(request, "servis/talep_detay.html", baglam)


def talep_yeni(request):
    """FR-01"""
    baglam = {"cihazlar": request.kullanici.cihazlar.order_by("device_id")}
    if request.method == "POST":
        try:
            talep = services.talep_olustur(
                request.kullanici, request.POST.get("cihaz"), request.POST.get("aciklama")
            )
            messages.success(request, f"{talep.request_code} kodlu talep oluşturuldu.")
            return redirect("talep_detay", talep_id=talep.pk)
        except services.IslemHatasi as hata:
            messages.error(request, str(hata))
            baglam["girilen"] = request.POST
    return render(request, "servis/talep_yeni.html", baglam)


@require_POST
def ata(request, talep_id):
    """FR-02"""
    return _islem_yap(
        request, talep_id, services.teknisyen_ata, "Talep teknisyene atandı.",
        request.POST.get("teknisyen"),
    )


@require_POST
def teklif(request, talep_id):
    """FR-03"""
    alanlar = [request.POST.get(a) for a in ("not", "tutar", "para_birimi", "gun")]
    return _islem_yap(
        request, talep_id, services.teklif_hazirla, "Teklif müşteri onayına gönderildi.", *alanlar
    )
