"""İş kuralları. Her işlem tek bir veritabanı işlemi (transaction) içinde yapılır;
kurallar burada anlaşılır mesajla, ayrıca veritabanı kısıtlarıyla denetlenir."""
from django.db import connection, transaction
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


def _metin(deger, alan, en_az):
    deger = (deger or "").strip()
    if len(deger) < en_az:
        raise IslemHatasi(f"{alan} en az {en_az} karakter olmalı (girilen: {len(deger)}).")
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
