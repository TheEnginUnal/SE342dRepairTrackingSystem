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
