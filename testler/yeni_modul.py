"""T-08–T-14: geciken onarım uyarısı (FR-09, FR-10). T-14 statik incelemedeki K-03 bulgusu için eklendi.

Kullanım: python testler/yeni_modul.py            (yalnızca yeni modül)
          python testler/yeni_modul.py kosu2 hepsi (T-01–T-14)
          python testler/yeni_modul.py deneme T-14 (tek test)
"""
import sys
from datetime import date, datetime
from zoneinfo import ZoneInfo

from mevcut_islevler import TESTLER as MEVCUT
from ortak import kostur, sorgu


def uyari(t):
    """Ekrandaki uyarı satırları: [(kod, 'Son tarih: ...', '... gün gecikti')]; kutu yoksa boş liste."""
    return [
        (s.locator(".kod").inner_text()[-4:], s.locator(".uyari-tarih").inner_text(), s.locator("strong").inner_text())
        for s in t.s.locator(".uyari li").all()
    ]


def onarim_baslangici(gun_once, saat):
    """SRV-2026-0003 onarımını, bugünden gun_once gün önce Türkiye saatiyle başlamış yapar."""
    sorgu("UPDATE repairs SET started_at = ((now() AT TIME ZONE 'Europe/Istanbul')::date - %s + %s::time) "
          "AT TIME ZONE 'Europe/Istanbul' WHERE request_id = 3", gun_once, saat)


def t08(t):
    t.giris("Selin")
    t.ac("/acik-isler/")
    t.goruntu("Koordinatörün Açık işler ekranı")
    gun = (datetime.now(ZoneInfo("Europe/Istanbul")).date() - date(2026, 12, 4)).days
    t.kontrol("Uyarı satırları", [("0003", "Son tarih: 04.12.2026", f"{gun} gün gecikti")], uyari(t))


def _son_gun(t, saat):
    dun = sorgu("SELECT to_char((now() AT TIME ZONE 'Europe/Istanbul')::date - 1, 'DD.MM.YYYY') AS d")[0]["d"]
    t.giris("Selin")
    onarim_baslangici(2, saat)
    t.ac("/acik-isler/")
    t.goruntu("(a) Son tarih bugün")
    t.kontrol("(a) Uyarı satırları", [], uyari(t))
    onarim_baslangici(3, saat)
    t.ac("/acik-isler/")
    t.goruntu("(b) Son tarih dün")
    t.kontrol("(b) Uyarı satırları", [("0003", f"Son tarih: {dun}", "1 gün gecikti")], uyari(t))


def t09(t):
    _son_gun(t, "09:30")


def t10(t):
    t.giris("Selin")
    t.ac("/acik-isler/")
    t.goruntu("Uyarıda yalnızca 0003 var")
    kodlar = [s[0] for s in uyari(t)]
    t.kontrol("Uyarıdaki 0001, 0004, 0006", [], [k for k in kodlar if k in ("0001", "0004", "0006")])
    t.kontrol("Uyarı kutusu çalışıyor (0003 var)", True, "0003" in kodlar)


def t11(t):
    t.giris("Burak")
    t.kontrol("Önce uyarıdaki kodlar", ["0003"], [s[0] for s in uyari(t)])
    t.goruntu("Onarım tamamlanmadan önce")
    t.ac("/talepler/3/")
    t.s.fill("#yapilan_is", "Fan değiştirildi, test edildi")
    t.bas("Onarımı tamamla")
    t.kontrol("Talep durumu", "Onarım tamamlandı", t.durum())
    t.ac("/acik-isler/")
    t.goruntu("Onarım tamamlandıktan sonra")
    t.kontrol("Uyarı kutusu sayısı", 0, t.s.locator(".uyari").count())
    v = t.veri("SELECT sr.request_code, sr.status, r.completed_at, r.work_notes "
               "FROM service_requests sr JOIN repairs r USING (request_id) WHERE sr.request_id = 3")[0]
    t.kontrol("Veritabanı durumu", "REPAIR_COMPLETED", v["status"])


def t12(t):
    for kim, beklenen in (("Selin", ["0003"]), ("Burak", ["0003"]), ("Deniz", []), ("Mehmet", [])):
        t.giris(kim)
        t.goruntu(f"{kim}: uyarı {'var' if beklenen else 'yok'}")
        t.kontrol(f"{kim} ana sayfada gördüğü", beklenen, [s[0] for s in uyari(t)])


def t13(t):
    _son_gun(t, "00:30")


def t14(t):
    t.giris("Selin")
    t.ac("/acik-isler/")
    t.kontrol("Hazırlıktan önce uyarıdaki kodlar", ["0003"], [s[0] for s in uyari(t)])
    sorgu("UPDATE service_requests SET status = 'DELIVERED', delivered_at = now() WHERE request_id = 3")
    v = t.veri("SELECT sr.request_code, sr.status, r.completed_at "
               "FROM service_requests sr JOIN repairs r USING (request_id) WHERE sr.request_id = 3")[0]
    t.kontrol("Talep teslim edildi, onarım bitişi boş", ("DELIVERED", None), (v["status"], v["completed_at"]))
    t.ac("/acik-isler/")
    t.goruntu("Talep teslim edildikten sonra Açık işler")
    t.kontrol("Uyarıdaki kodlar", [], [s[0] for s in uyari(t)])


TESTLER = [("T-08", t08), ("T-09", t09), ("T-10", t10), ("T-11", t11), ("T-12", t12), ("T-13", t13), ("T-14", t14)]

if __name__ == "__main__":
    istek = sys.argv[2:]
    secilen = MEVCUT + TESTLER if istek else TESTLER
    if istek and "hepsi" not in istek:
        secilen = [x for x in secilen if x[0] in istek]
    kayit = kostur(secilen, sys.argv[1] if len(sys.argv) > 1 else "deneme")
    sys.exit(any(x["durum"] != "PASS" for x in kayit["testler"].values()))
