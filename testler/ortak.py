"""Tarayıcı testlerinin ortak parçaları: veri sıfırlama, giriş, ekran görüntüsü, kontrol kaydı."""
import ctypes
import json
import os
import re
import subprocess
from datetime import datetime
from pathlib import Path

import psycopg
from playwright.sync_api import sync_playwright

KOK = Path(__file__).resolve().parent.parent
ADRES = os.environ.get("TEST_ADRES", "http://127.0.0.1:8342")
DB = dict(
    host=os.environ.get("DB_HOST", "127.0.0.1"),
    port=os.environ.get("DB_PORT", "5433"),
    dbname=os.environ.get("DB_NAME", "repair_tracking_final"),
    user=os.environ.get("DB_USER", "postgres"),
    password=os.environ.get("DB_PASSWORD", ""),
)
EPOSTA = {
    "Ahmet": ("CUSTOMER", "ahmet.yilmaz@example.com"),
    "Mehmet": ("CUSTOMER", "mehmet.demir@example.com"),
    "Can": ("CUSTOMER", "can.ozturk@example.com"),
    "Selin": ("SERVICE_COORDINATOR", "selin.arslan@service.com"),
    "Burak": ("TECHNICIAN", "burak.aydin@service.com"),
    "Deniz": ("TECHNICIAN", "deniz.koc@service.com"),
    "Emre": ("TECHNICIAN", "emre.yildiz@service.com"),
}


def sifirla():
    """veritabani/04_test_sifirla.sql dosyasını olduğu gibi çalıştırır."""
    betik = (KOK / "veritabani" / "04_test_sifirla.sql").read_text(encoding="utf-8")
    with psycopg.connect(**DB, autocommit=True) as b:
        b.execute("SET lock_timeout = '5s'")
        b.execute(betik)


def sorgu(sql, *p):
    with psycopg.connect(**DB, autocommit=True) as b:
        b.execute("SET timezone = 'Europe/Istanbul'")
        c = b.execute(sql, p or None)
        return [dict(zip([k.name for k in c.description], s)) for s in c.fetchall()] if c.description else c.rowcount


class Test:
    def __init__(self, kimlik, sayfa, klasor):
        self.kimlik, self.s, self.klasor = kimlik, sayfa, klasor
        self.kontroller, self.kanit, self.db = [], [], []

    def kontrol(self, ad, beklenen, gercek):
        self.kontroller.append(dict(ad=ad, beklenen=beklenen, gercek=gercek, gecti=beklenen == gercek))

    def giris(self, kim):
        rol, eposta = EPOSTA[kim]
        self.s.context.clear_cookies()
        self.s.goto(f"{ADRES}/giris/")
        self.s.locator(f"label[for=rol-{rol}]").click()
        self.s.fill("#eposta", eposta)
        self.s.locator("#giris-formu button").click()
        self.s.wait_for_url(f"{ADRES}/")

    def ac(self, yol):
        self.s.goto(ADRES + yol)

    def bas(self, ad):
        self.s.get_by_role("button", name=ad, exact=True).click()
        self.s.wait_for_load_state()

    def mesaj(self):
        return " ".join(self.s.locator(".mesaj").all_inner_texts())

    def durum(self):
        return self.s.locator(".bas .durum").inner_text()

    def buton_var(self, ad):
        return self.s.get_by_role("button", name=ad, exact=True).count() > 0

    def veri(self, sql):
        satirlar = sorgu(sql)
        self.db.append([{k: str(v) if v is not None else "" for k, v in s.items()} for s in satirlar])
        return satirlar

    def goruntu(self, aciklama):
        dosya = self.klasor / f"{self.kimlik}_{len(self.kanit) + 1}.png"
        self.s.wait_for_timeout(250)
        if not _pencere_goruntusu(self.s, dosya):
            self.s.screenshot(path=str(dosya))
        self.kanit.append(dict(dosya=dosya.name, aciklama=aciklama))


def _pencere_goruntusu(sayfa, dosya):
    """Yalnızca testin açtığı tarayıcı penceresini, adres çubuğuyla birlikte kaydeder."""
    try:
        import win32gui
        import win32ui
        from PIL import Image

        baslik = sayfa.title()
        bulunan = []
        win32gui.EnumWindows(
            lambda h, _: bulunan.append(h)
            if win32gui.IsWindowVisible(h) and win32gui.GetWindowText(h).startswith(baslik + " - ")
            and win32gui.GetClassName(h) == "Chrome_WidgetWin_1" else None, None)
        if len(bulunan) != 1:
            return False
        sol, ust, sag, alt = win32gui.GetWindowRect(bulunan[0])
        g, y = sag - sol, alt - ust
        dc = win32gui.GetWindowDC(bulunan[0])
        k = win32ui.CreateDCFromHandle(dc)
        m = k.CreateCompatibleDC()
        b = win32ui.CreateBitmap()
        b.CreateCompatibleBitmap(k, g, y)
        m.SelectObject(b)
        tamam = ctypes.windll.user32.PrintWindow(bulunan[0], m.GetSafeHdc(), 2)
        resim = Image.frombuffer("RGB", (g, y), b.GetBitmapBits(True), "raw", "BGRX", 0, 1)
        win32gui.DeleteObject(b.GetHandle()); m.DeleteDC(); k.DeleteDC(); win32gui.ReleaseDC(bulunan[0], dc)
        if not tamam or len(set(resim.resize((16, 16)).getdata())) < 4:
            return False
        resim.crop((8, 0, g - 8, y - 8)).save(dosya)
        return True
    except ImportError:
        return False


def kostur(testler, kosu):
    klasor = KOK / "belgeler" / "kanit" / kosu
    klasor.mkdir(parents=True, exist_ok=True)
    surum = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=KOK, capture_output=True, text=True).stdout.strip()
    kayit = dict(kosu=kosu, surum=surum, testler={})
    with sync_playwright() as p:
        tarayici = p.chromium.launch(channel=os.environ.get("TARAYICI", "chrome"), headless=False,
                                     args=["--window-size=1280,860", "--window-position=40,20"])
        kayit["tarayici"] = "Google Chrome " + tarayici.version
        sayfa = tarayici.new_context(no_viewport=True, locale="tr-TR").new_page()
        sayfa.set_default_timeout(8000)
        for kimlik, fonksiyon in testler:
            sifirla()
            t = Test(kimlik, sayfa, klasor)
            zaman = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            hata = ""
            try:
                fonksiyon(t)
            except Exception as e:  # test yarıda kaldıysa BLOCKED sayılır, neden kaydedilir
                hata = re.sub(r"\s+", " ", f"{type(e).__name__}: {e}")[:300]
            durum = "BLOCKED" if hata else "PASS" if t.kontroller and all(k["gecti"] for k in t.kontroller) else "FAIL"
            kayit["testler"][kimlik] = dict(zaman=zaman, durum=durum, hata=hata, kontroller=t.kontroller, kanit=t.kanit, db=t.db)
            print(kimlik, durum, hata)
            for k in t.kontroller:
                print("   ", "+" if k["gecti"] else "X", k["ad"], "->", k["gercek"], "" if k["gecti"] else f"(beklenen {k['beklenen']})")
        tarayici.close()
    sifirla()
    (klasor / "sonuc.json").write_text(json.dumps(kayit, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return kayit
