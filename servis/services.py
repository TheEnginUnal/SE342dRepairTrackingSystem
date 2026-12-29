"""İş kuralları. Her işlem tek bir veritabanı işlemi (transaction) içinde yapılır;
kurallar burada anlaşılır mesajla, ayrıca veritabanı kısıtlarıyla denetlenir."""
import re
from datetime import timedelta
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, connection, transaction
from django.utils import timezone

from .models import Cihaz, Kullanici, Onarim, ServisTalebi, Teklif


class IslemHatasi(Exception):
    """Kullanıcıya gösterilecek iş kuralı ihlali."""


def _rol_kontrol(kullanici, rol):
    if kullanici.role != rol:
        raise IslemHatasi(f"Bu işlemi yalnızca {dict(Kullanici.ROLLER)[rol]} yapabilir.")


def _talebi_kilitle(talep_id):
    """Aynı talep üzerinde eşzamanlı iki işlemi sıraya sokar."""
    try:
        return ServisTalebi.objects.select_for_update().get(pk=talep_id)
    except ServisTalebi.DoesNotExist:
        raise IslemHatasi("Servis talebi bulunamadı.") from None


def _durum_kontrol(talep, beklenen):
    if talep.status != beklenen:
        adlar = dict(ServisTalebi.DURUMLAR)
        raise IslemHatasi(
            f"Bu işlem için talep '{adlar[beklenen]}' durumunda olmalı; "
            f"şu anki durum: '{adlar[talep.status]}'."
        )


def _metin(deger, alan, en_az, en_cok=None):
    deger = (deger or "").replace("\x00", "").strip()
    if len(deger) < en_az:
        raise IslemHatasi(f"{alan} en az {en_az} karakter olmalı (girilen: {len(deger)}).")
    if en_cok and len(deger) > en_cok:
        raise IslemHatasi(f"{alan} en fazla {en_cok} karakter olabilir (girilen: {len(deger)}).")
    return deger


def _tam_sayi(deger, alan):
    """Formdan gelen metni PostgreSQL INTEGER aralığında bir sayıya çevirir."""
    try:
        sayi = int(str(deger).strip())
    except ValueError:
        raise IslemHatasi(f"{alan} için geçerli bir tam sayı girin.") from None
    if abs(sayi) > 2147483647:
        raise IslemHatasi(f"{alan} değeri çok büyük.")
    return sayi


# --- FR-01: Servis talebi oluşturma -----------------------------------------
def _yeni_talep_kodu(yil):
    """SRV-<yıl>-<sıra>. Danışma kilidi, iki talebin aynı kodu almasını önler."""
    with connection.cursor() as imlec:
        imlec.execute("SELECT pg_advisory_xact_lock(342001)")
        imlec.execute(
            "SELECT COALESCE(MAX(split_part(request_code, '-', 3)::int), 0) + 1 "
            "FROM service_requests WHERE request_code LIKE %s",
            [f"SRV-{yil}-%"],
        )
        return f"SRV-{yil}-{imlec.fetchone()[0]:04d}"


@transaction.atomic
def talep_olustur(musteri, cihaz_id, aciklama):
    _rol_kontrol(musteri, Kullanici.MUSTERI)
    aciklama = _metin(aciklama, "Arıza açıklaması", 10)
    cihaz = Cihaz.objects.filter(pk=_tam_sayi(cihaz_id, "Cihaz"), customer=musteri).first()
    if cihaz is None:
        raise IslemHatasi("Yalnızca kendinize kayıtlı bir cihaz için talep açabilirsiniz.")
    simdi = timezone.now()
    return ServisTalebi.objects.create(
        request_code=_yeni_talep_kodu(timezone.localtime(simdi).year),
        customer=musteri,
        device=cihaz,
        issue_description=aciklama,
        status="OPEN",
        opened_at=simdi,
    )


# --- FR-02: Teknisyene atama -------------------------------------------------
@transaction.atomic
def teknisyen_ata(koordinator, talep_id, teknisyen_id):
    _rol_kontrol(koordinator, Kullanici.KOORDINATOR)
    talep = _talebi_kilitle(talep_id)
    _durum_kontrol(talep, "OPEN")
    teknisyen = Kullanici.objects.filter(
        pk=_tam_sayi(teknisyen_id, "Teknisyen"), role=Kullanici.TEKNISYEN, is_active=True
    ).first()
    if teknisyen is None:
        raise IslemHatasi("Talep yalnızca aktif bir teknisyene atanabilir.")
    talep.assigned_by = koordinator
    talep.assigned_technician = teknisyen
    talep.assigned_at = timezone.now()
    talep.status = "ASSIGNED"
    talep.save()
    return talep


# --- FR-03: İnceleme ve fiyat teklifi ----------------------------------------
def _tutar(deger):
    try:
        tutar = Decimal((deger or "").strip().replace(",", "."))
    except InvalidOperation:
        raise IslemHatasi("Tutar için geçerli bir sayı girin (örnek: 1250,50).") from None
    if not tutar.is_finite():
        raise IslemHatasi("Tutar için geçerli bir sayı girin (örnek: 1250,50).")
    if tutar <= 0:
        raise IslemHatasi("Tutar sıfırdan büyük olmalı.")
    if tutar >= Decimal("100000000"):
        raise IslemHatasi("Tutar en fazla 99999999,99 olabilir.")
    if tutar != tutar.quantize(Decimal("0.01")):
        raise IslemHatasi("Tutar en fazla iki ondalık basamak içerebilir.")
    return tutar


def _atanan_teknisyen_kontrol(kullanici, talep):
    if talep.assigned_technician_id != kullanici.pk:
        raise IslemHatasi("Bu işlemi yalnızca talebe atanmış teknisyen yapabilir.")


@transaction.atomic
def teklif_hazirla(teknisyen, talep_id, inceleme_notu, tutar, para_birimi, tahmini_gun):
    _rol_kontrol(teknisyen, Kullanici.TEKNISYEN)
    talep = _talebi_kilitle(talep_id)
    _atanan_teknisyen_kontrol(teknisyen, talep)
    _durum_kontrol(talep, "ASSIGNED")
    inceleme_notu = _metin(inceleme_notu, "İnceleme notu", 10)
    tutar = _tutar(tutar)
    if para_birimi not in ("TRY", "USD", "EUR"):
        raise IslemHatasi("Para birimi TRY, USD veya EUR olmalı.")
    tahmini_gun = _tam_sayi(tahmini_gun, "Tahmini gün")
    if tahmini_gun <= 0:
        raise IslemHatasi("Tahmini gün sıfırdan büyük olmalı.")
    teklif = Teklif.objects.create(
        request=talep,
        prepared_by_technician=teknisyen,
        inspection_notes=inceleme_notu,
        amount=tutar,
        currency=para_birimi,
        estimated_days=tahmini_gun,
        status="PENDING",
        created_at=timezone.now(),
    )
    talep.status = "QUOTE_PENDING"
    talep.save()
    return teklif


# --- FR-04: Teklifi kabul etme -----------------------------------------------
def _bekleyen_teklif(musteri, talep_id):
    """Müşterinin kendi talebine ait, karar bekleyen teklifini kilitleyerek getirir."""
    _rol_kontrol(musteri, Kullanici.MUSTERI)
    talep = _talebi_kilitle(talep_id)
    if talep.customer_id != musteri.pk:
        raise IslemHatasi("Yalnızca kendi talebinize ait teklif için karar verebilirsiniz.")
    teklif = talep.teklifler.select_for_update().filter(status="PENDING").first()
    if teklif is None:
        raise IslemHatasi("Bu talepte karar bekleyen bir teklif yok.")
    return talep, teklif


@transaction.atomic
def teklif_kabul(musteri, talep_id):
    """Talep QUOTE_PENDING durumunda kalır; onarım başlayınca IN_REPAIR olur (FR-06)."""
    _, teklif = _bekleyen_teklif(musteri, talep_id)
    teklif.status = "ACCEPTED"
    teklif.decided_at = timezone.now()
    teklif.save()
    return teklif


# --- FR-05: Teklifi reddetme ve talebi kapatma --------------------------------
@transaction.atomic
def teklif_reddet(musteri, talep_id):
    """Ret kesindir (vize Varsayım 3): talep kapanır, onarım başlatılamaz."""
    talep, teklif = _bekleyen_teklif(musteri, talep_id)
    teklif.status = "REJECTED"
    teklif.decided_at = timezone.now()
    teklif.save()
    talep.status = "REJECTED_CLOSED"
    talep.save()
    return teklif


# --- FR-06: Onarımı başlatma ve tamamlama ------------------------------------
@transaction.atomic
def onarim_baslat(teknisyen, talep_id):
    _rol_kontrol(teknisyen, Kullanici.TEKNISYEN)
    talep = _talebi_kilitle(talep_id)
    _atanan_teknisyen_kontrol(teknisyen, talep)
    _durum_kontrol(talep, "QUOTE_PENDING")
    teklif = talep.teklifler.filter(status="ACCEPTED").first()
    if teklif is None:
        raise IslemHatasi("Müşteri teklifi kabul etmeden onarım başlatılamaz.")
    onarim = Onarim.objects.create(
        request=talep,
        quote=teklif,
        technician=teknisyen,
        accepted_quote_status="ACCEPTED",
        started_at=timezone.now(),
    )
    talep.status = "IN_REPAIR"
    talep.save()
    return onarim


@transaction.atomic
def onarim_tamamla(teknisyen, talep_id, yapilan_is):
    _rol_kontrol(teknisyen, Kullanici.TEKNISYEN)
    talep = _talebi_kilitle(talep_id)
    _atanan_teknisyen_kontrol(teknisyen, talep)
    _durum_kontrol(talep, "IN_REPAIR")
    yapilan_is = _metin(yapilan_is, "Yapılan iş", 10)
    onarim = Onarim.objects.select_for_update().get(request=talep)
    onarim.work_notes = yapilan_is
    onarim.completed_at = timezone.now()
    onarim.save()
    talep.status = "REPAIR_COMPLETED"
    talep.save()
    return onarim


# --- FR-07: Cihazı teslim etme -----------------------------------------------
@transaction.atomic
def teslim_et(koordinator, talep_id):
    _rol_kontrol(koordinator, Kullanici.KOORDINATOR)
    talep = _talebi_kilitle(talep_id)
    _durum_kontrol(talep, "REPAIR_COMPLETED")
    talep.delivered_at = timezone.now()
    talep.status = "DELIVERED"
    talep.save()
    return talep


# --- FR-08: Açık talepler ve bekleyen teklifler ------------------------------
def acik_talepler(teknisyen):
    """03_queries.sql Sorgu 1: teknisyene atanmış, kapanmamış talepler (eskiden yeniye)."""
    return (
        ServisTalebi.objects.select_related("customer", "device")
        .filter(assigned_technician=teknisyen)
        .exclude(status__in=ServisTalebi.KAPALI_DURUMLAR)
        .order_by("opened_at")
    )


def bekleyen_teklifler(teknisyen=None):
    """03_queries.sql Sorgu 2: müşteri kararı bekleyen teklifler (eskiden yeniye)."""
    teklifler = Teklif.objects.select_related(
        "request__customer", "request__device", "prepared_by_technician"
    ).filter(status="PENDING")
    if teknisyen is not None:
        teklifler = teklifler.filter(request__assigned_technician=teknisyen)
    return teklifler.order_by("created_at")


# --- FR-09, FR-10: Geciken onarım uyarısı ------------------------------------
def geciken_onarimlar(kullanici, bugun=None):
    """Son tarih = onarımın başladığı gün (Türkiye saati) + kabul edilen teklifteki tahmini gün.

    Bugün son tarihi geçmişse ve onarım bitmemişse onarım gecikmiştir; son günün kendisi gecikme değildir.
    Yalnızca onarımdaki (IN_REPAIR) talepler sayılır; kapanmış talep uyarıda kalmaz.
    Koordinatör hepsini, teknisyen kendisine atananları görür; diğer rollere uyarı gösterilmez.
    Sonuç saklanmaz, her sayfa açılışında güncel kayıtlardan yeniden hesaplanır.
    bugun: datetime.date; verilmezse Türkiye saatine göre bugün.
    """
    if kullanici.role not in (Kullanici.KOORDINATOR, Kullanici.TEKNISYEN):
        return []
    bugun = bugun or timezone.localdate()
    onarimlar = Onarim.objects.select_related("request__device", "request__assigned_technician", "quote").filter(
        completed_at__isnull=True, request__status="IN_REPAIR"
    )
    if kullanici.role == Kullanici.TEKNISYEN:
        onarimlar = onarimlar.filter(request__assigned_technician=kullanici)
    gecikenler = []
    for onarim in onarimlar:
        gecen_gun = (bugun - timezone.localdate(onarim.started_at)).days
        onarim.gecikme_gun = gecen_gun - onarim.quote.estimated_days
        if onarim.gecikme_gun > 0:
            onarim.son_tarih = bugun - timedelta(days=onarim.gecikme_gun)
            gecikenler.append(onarim)
    return sorted(gecikenler, key=lambda o: (-o.gecikme_gun, o.request.request_code))


# --- FR-11: Rol seçimli giriş ------------------------------------------------
def giris_yap(rol, eposta):
    """Parola yoktur (demo). E-posta, seçilen role ait aktif bir kullanıcının olmalıdır."""
    if rol not in dict(Kullanici.ROLLER):
        raise IslemHatasi("Bir rol seçin.")
    eposta = _metin(eposta, "E-posta", 1, 150)
    kullanici = Kullanici.objects.filter(email__iexact=eposta, role=rol, is_active=True).first()
    if kullanici is None:
        raise IslemHatasi(f"Bu e-postayla kayıtlı bir {dict(Kullanici.ROLLER)[rol]} bulunamadı.")
    return kullanici


# --- FR-12: Müşteri kaydı ve cihaz ekleme ------------------------------------
@transaction.atomic
def musteri_kaydet(ad_soyad, eposta, telefon):
    """Dışarıdan yalnızca CUSTOMER rolüyle kayıt açılır; personel hesapları veritabanında tanımlıdır."""
    ad_soyad = _metin(ad_soyad, "Ad soyad", 3, 100)
    eposta = _metin(eposta, "E-posta", 1, 150).lower()
    try:
        validate_email(eposta)
    except ValidationError:
        raise IslemHatasi("Geçerli bir e-posta adresi girin.") from None
    telefon = _metin(telefon, "Telefon", 1, 20)
    if not re.fullmatch(r"\+?[0-9 ()-]+", telefon) or not 10 <= len(re.sub(r"\D", "", telefon)) <= 15:
        raise IslemHatasi("Geçerli bir telefon numarası girin (örnek: 0532 000 0000).")
    if Kullanici.objects.filter(email__iexact=eposta).exists():
        raise IslemHatasi("Bu e-posta zaten kayıtlı. Giriş yapmayı deneyin.")
    try:
        with transaction.atomic():
            return Kullanici.objects.create(
                full_name=ad_soyad,
                email=eposta,
                phone=telefon,
                role=Kullanici.MUSTERI,
                is_active=True,
                created_at=timezone.now(),
            )
    except IntegrityError:
        raise IslemHatasi("Bu e-posta zaten kayıtlı. Giriş yapmayı deneyin.") from None


CIHAZ_TURLERI = [("Laptop", "Dizüstü bilgisayar"), ("Desktop", "Masaüstü bilgisayar"),
                 ("Smartphone", "Akıllı telefon"), ("Tablet", "Tablet"), ("Other", "Diğer")]


@transaction.atomic
def cihaz_ekle(musteri, tur, marka, model, seri_no):
    _rol_kontrol(musteri, Kullanici.MUSTERI)
    if tur not in dict(CIHAZ_TURLERI):
        raise IslemHatasi("Cihaz türünü listeden seçin.")
    marka = _metin(marka, "Marka", 2, 50)
    model = _metin(model, "Model", 1, 80)
    seri_no = _metin(seri_no, "Seri numarası", 3, 80).upper()
    try:
        with transaction.atomic():
            return Cihaz.objects.create(
                customer=musteri, device_type=tur, brand=marka, model=model, serial_number=seri_no
            )
    except IntegrityError:
        raise IslemHatasi("Bu seri numarasıyla kayıtlı bir cihaz var.") from None
