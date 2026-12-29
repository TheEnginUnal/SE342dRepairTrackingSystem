"""T-01–T-07: mevcut işlevler. Yeni modülden önce ve sonra aynı dosya çalıştırılır (regresyon).

Kullanım: python testler/mevcut_islevler.py kosu1
"""
import sys

import psycopg

from ortak import kostur, sorgu

SON_TALEP = ("SELECT request_code, status, issue_description, assigned_technician_id, opened_at, delivered_at "
             "FROM service_requests ORDER BY request_id DESC LIMIT 1")


def talep_ac(t, aciklama, cihaz="iPhone 15 Pro"):
    t.s.get_by_role("link", name="Yeni talep aç").click()
    secenek = t.s.locator("#cihaz option", has_text=cihaz).get_attribute("value")
    t.s.select_option("#cihaz", secenek)
    t.s.fill("#aciklama", aciklama)
    t.bas("Talep aç")


def t01(t):
    t.giris("Ahmet")
    talep_ac(t, "Telefon şarj olmuyor")
    t.goruntu("Talep açıldıktan sonraki ekran")
    t.kontrol("Ekrandaki mesaj", "SRV-2026-0010 kodlu talep oluşturuldu.", t.mesaj())
    t.kontrol("Ekrandaki durum", "Açık", t.durum())
    v = t.veri(SON_TALEP)[0]
    t.kontrol("Talep kodu", "SRV-2026-0010", v["request_code"])
    t.kontrol("Veritabanı durumu", "OPEN", v["status"])
    t.kontrol("Açılış zamanı dolu", True, v["opened_at"] is not None)
    t.kontrol("Teknisyen boş", True, v["assigned_technician_id"] is None)


def t02(t):
    t.giris("Ahmet")
    talep_ac(t, "123456789")
    t.goruntu("(a) 9 karakter")
    t.kontrol("9 karakterde mesaj", "Arıza açıklaması en az 10 karakter olmalı (girilen: 9).", t.mesaj())
    t.kontrol("9 karakterden sonra son talep", "SRV-2026-0009", t.veri(SON_TALEP)[0]["request_code"])
    t.s.fill("#aciklama", "1234567890")
    t.bas("Talep aç")
    t.goruntu("(b) 10 karakter")
    t.kontrol("10 karakterde mesaj", "SRV-2026-0010 kodlu talep oluşturuldu.", t.mesaj())
    t.kontrol("10 karakterden sonra son talep", "SRV-2026-0010", t.veri(SON_TALEP)[0]["request_code"])


def t03(t):
    t.giris("Burak")
    t.ac("/talepler/5/")
    t.s.fill("#not", "USB-C port değişimi gerekli")
    t.s.fill("#tutar", "0")
    t.s.fill("#gun", "3")
    t.bas("Teklifi gönder")
    t.goruntu("Tutar 0 ile gönderilen teklif")
    t.kontrol("Ekrandaki mesaj", "Tutar sıfırdan büyük olmalı.", t.mesaj())
    t.kontrol("Ekrandaki durum", "Teknisyene atandı", t.durum())
    v = t.veri("SELECT request_code, status, (SELECT count(*) FROM quotes q WHERE q.request_id = sr.request_id) "
               "AS teklif_sayisi FROM service_requests sr WHERE request_id = 5")[0]
    t.kontrol("Veritabanı durumu", "ASSIGNED", v["status"])
    t.kontrol("Teklif sayısı", 0, v["teklif_sayisi"])


def t04(t):
    t.giris("Emre")
    t.ac("/talepler/8/")
    t.goruntu("Teknisyenin talep ekranı")
    t.kontrol("Onarımı başlat butonu var mı", False, t.buton_var("Onarımı başlat"))
    t.ac("/talepler/8/onarim/baslat/")
    t.goruntu("Onarım adresi açıldıktan sonra")
    t.kontrol("Adres açılınca dönülen sayfa", "/talepler/8/", t.s.evaluate("location.pathname"))
    try:
        sorgu("INSERT INTO repairs (request_id, quote_id, technician_id) VALUES (8, 7, 10)")
        kisit = "kayıt eklendi"
    except psycopg.Error as e:
        kisit = e.diag.constraint_name or e.diag.message_primary
        t.db.append([{"PostgreSQL hatası": e.diag.message_primary}])
    t.kontrol("PostgreSQL'in reddettiği kısıt", "fk_repair_accepted_quote", kisit)
    v = t.veri("SELECT request_code, status, (SELECT count(*) FROM repairs r WHERE r.request_id = sr.request_id) "
               "AS onarim_sayisi FROM service_requests sr WHERE request_id = 8")[0]
    t.kontrol("Veritabanı durumu", "QUOTE_PENDING", v["status"])
    t.kontrol("Onarım sayısı", 0, v["onarim_sayisi"])


def t05(t):
    t.giris("Ahmet")
    talep_ac(t, "Batarya hızlı bitiyor")
    yol = t.s.evaluate("location.pathname")
    t.goruntu("Talep açıldı")
    t.kontrol("1. adım durumu", "Açık", t.durum())

    t.giris("Selin")
    t.ac(yol)
    t.s.select_option("#teknisyen", t.s.locator("#teknisyen option", has_text="Burak Aydin").get_attribute("value"))
    t.bas("Teknisyene ata")
    t.kontrol("2. adım durumu", "Teknisyene atandı", t.durum())

    t.giris("Burak")
    t.ac(yol)
    t.s.fill("#not", "Batarya değişimi gerekli")
    t.s.fill("#tutar", "1250,50")
    t.s.fill("#gun", "3")
    t.bas("Teklifi gönder")
    t.kontrol("3. adım durumu", "Teklif aşamasında", t.durum())

    t.giris("Ahmet")
    t.ac(yol)
    t.bas("Teklifi kabul et")
    t.goruntu("Müşteri teklifi kabul etti")
    t.kontrol("4. adım durumu", "Teklif aşamasında", t.durum())
    t.kontrol("4. adım teklif durumu", "ACCEPTED", sorgu(
        "SELECT q.status FROM quotes q JOIN service_requests s USING (request_id) WHERE s.request_code = 'SRV-2026-0010'")[0]["status"])

    t.giris("Burak")
    t.ac(yol)
    t.bas("Onarımı başlat")
    t.kontrol("5. adım durumu", "Onarımda", t.durum())
    t.s.fill("#yapilan_is", "Batarya değiştirildi")
    t.bas("Onarımı tamamla")
    t.kontrol("6. adım durumu", "Onarım tamamlandı", t.durum())

    t.giris("Selin")
    t.ac(yol)
    t.bas("Teslim edildi olarak kaydet")
    t.goruntu("Cihaz teslim edildi")
    t.kontrol("7. adım durumu", "Teslim edildi", t.durum())
    v = t.veri(SON_TALEP)[0]
    t.kontrol("Veritabanı durumu", "DELIVERED", v["status"])
    t.kontrol("Teslim zamanı dolu", True, v["delivered_at"] is not None)


def t06(t):
    t.giris("Selin")
    t.s.get_by_role("link", name="Açık işler").click()
    t.s.select_option("#teknisyen", label="Burak Aydin")
    t.bas("Göster")
    t.goruntu("Açık talepler")
    t.s.evaluate("scrollTo(0, document.body.scrollHeight)")
    t.goruntu("Karar bekleyen teklifler")
    listeler = [[k[-4:] for k in t.s.locator(".kaydir").nth(i).locator("tbody td:first-child").all_inner_texts()]
                for i in range(t.s.locator(".kaydir").count())]
    t.kontrol("Açık talepler", ["0003", "0006", "0004", "0005"], listeler[0])
    t.kontrol("Bekleyen teklifler", ["0004", "0007", "0008"], listeler[1])


def t07(t):
    t.giris("Can")
    t.ac("/talepler/7/")
    t.bas("Teklifi reddet")
    t.goruntu("Müşteri teklifi reddetti")
    t.kontrol("Ekrandaki durum", "Reddedildi, kapandı", t.durum())
    t.giris("Deniz")
    t.ac("/talepler/7/")
    t.goruntu("Teknisyenin ekranı")
    t.kontrol("Onarımı başlat butonu var mı", False, t.buton_var("Onarımı başlat"))
    v = t.veri("SELECT sr.request_code, sr.status AS talep, q.status AS teklif, q.decided_at, "
               "(SELECT count(*) FROM repairs r WHERE r.request_id = sr.request_id) AS onarim_sayisi "
               "FROM service_requests sr JOIN quotes q USING (request_id) WHERE sr.request_id = 7")[0]
    t.kontrol("Talep durumu", "REJECTED_CLOSED", v["talep"])
    t.kontrol("Teklif durumu", "REJECTED", v["teklif"])
    t.kontrol("Karar zamanı dolu", True, v["decided_at"] is not None)
    t.kontrol("Onarım sayısı", 0, v["onarim_sayisi"])


TESTLER = [("T-01", t01), ("T-02", t02), ("T-03", t03), ("T-04", t04), ("T-05", t05), ("T-06", t06), ("T-07", t07)]

if __name__ == "__main__":
    kayit = kostur(TESTLER, sys.argv[1] if len(sys.argv) > 1 else "deneme")
    sys.exit(any(x["durum"] != "PASS" for x in kayit["testler"].values()))
