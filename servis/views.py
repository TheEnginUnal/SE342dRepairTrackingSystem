from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import services
from .models import Kullanici, ServisTalebi


def giris(request):
    """FR-11: Rol seçimli giriş sayfası."""
    if request.kullanici and request.method == "GET":
        return redirect("talepler")
    rol = request.POST.get("rol") or request.GET.get("rol")
    baglam = {
        "roller": Kullanici.ROLLER,
        "secili_rol": rol if rol in dict(Kullanici.ROLLER) else Kullanici.MUSTERI,
        "demo_hesaplar": Kullanici.objects.filter(is_active=True).order_by("user_id"),
    }
    if request.method == "POST":
        try:
            secilen = services.giris_yap(request.POST.get("rol"), request.POST.get("eposta"))
            request.session["kullanici_id"] = secilen.pk
            return redirect("talepler")
        except services.IslemHatasi as hata:
            messages.error(request, str(hata))
            baglam["girilen"] = request.POST
    return render(request, "servis/giris.html", baglam)


@require_POST
def cikis(request):
    request.session.flush()
    return redirect("giris")


def kayit(request):
    """FR-12: Yeni müşteri kaydı."""
    if request.kullanici:
        return redirect("talepler")
    baglam = {}
    if request.method == "POST":
        try:
            yeni = services.musteri_kaydet(*[request.POST.get(a) for a in ("ad_soyad", "eposta", "telefon")])
            request.session["kullanici_id"] = yeni.pk
            messages.success(request, "Kaydınız açıldı. Talep verebilmek için cihazınızı ekleyin.")
            return redirect("cihaz_yeni")
        except services.IslemHatasi as hata:
            messages.error(request, str(hata))
            baglam["girilen"] = request.POST
    return render(request, "servis/kayit.html", baglam)


def cihaz_yeni(request):
    """FR-12: Müşterinin cihaz eklemesi."""
    baglam = {"turler": services.CIHAZ_TURLERI}
    if request.method == "POST":
        try:
            cihaz = services.cihaz_ekle(
                request.kullanici, *[request.POST.get(a) for a in ("tur", "marka", "model", "seri_no")]
            )
            messages.success(request, f"{cihaz} eklendi. Şimdi servis talebi açabilirsiniz.")
            return redirect("talep_yeni")
        except services.IslemHatasi as hata:
            messages.error(request, str(hata))
            baglam["girilen"] = request.POST
    return render(request, "servis/cihaz_yeni.html", baglam)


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


@require_POST
def kabul(request, talep_id):
    """FR-04"""
    return _islem_yap(request, talep_id, services.teklif_kabul, "Teklifi kabul ettiniz.")


@require_POST
def reddet(request, talep_id):
    """FR-05"""
    return _islem_yap(request, talep_id, services.teklif_reddet, "Teklifi reddettiniz, talep kapatıldı.")


@require_POST
def onarim_baslat(request, talep_id):
    """FR-06"""
    return _islem_yap(request, talep_id, services.onarim_baslat, "Onarım başladı.")


@require_POST
def onarim_tamamla(request, talep_id):
    """FR-06"""
    return _islem_yap(
        request, talep_id, services.onarim_tamamla, "Onarım tamamlandı, cihaz teslime hazır.",
        request.POST.get("yapilan_is"),
    )


@require_POST
def teslim(request, talep_id):
    """FR-07"""
    return _islem_yap(request, talep_id, services.teslim_et, "Cihaz müşteriye teslim edildi, talep kapandı.")


def acik_isler(request):
    """FR-08: Koordinatör teknisyen seçer ve tüm bekleyen teklifleri görür;
    teknisyen yalnızca kendi işlerini görür."""
    kullanici = request.kullanici
    if kullanici.role == Kullanici.MUSTERI:
        messages.error(request, "Açık işler sayfasını yalnızca servis personeli görebilir.")
        return redirect("talepler")
    if kullanici.role == Kullanici.TEKNISYEN:
        baglam = {"secili": kullanici, "teklifler": services.bekleyen_teklifler(kullanici)}
    else:
        teknisyenler = list(Kullanici.objects.filter(role=Kullanici.TEKNISYEN).order_by("user_id"))
        istenen = request.GET.get("teknisyen")
        secili = next((t for t in teknisyenler if str(t.pk) == istenen), None)
        if istenen and secili is None:
            messages.error(request, "Seçilen teknisyen bulunamadı.")
        elif secili is None and teknisyenler:
            secili = teknisyenler[0]
        baglam = {"teknisyenler": teknisyenler, "secili": secili, "teklifler": services.bekleyen_teklifler()}
    baglam["talepler"] = services.acik_talepler(baglam["secili"]) if baglam["secili"] else []
    return render(request, "servis/acik_isler.html", baglam)
