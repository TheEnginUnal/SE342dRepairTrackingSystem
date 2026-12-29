# se342-Teknik Servis Takip

SE342 Yazılım Testi ve Doğrulama, Final · Engin Ünal, 230706901

Müşterinin servis talebi açtığı, koordinatörün teknisyene atadığı, teknisyenin fiyat teklifi verip onarımı yaptığı bir takip uygulaması.
Finalde eklenen yeni modül: **geciken onarım uyarısı** (FR-09, FR-10).

Python, Django ve PostgreSQL ile yazıldı. Veritabanı şeması vizedeki şemadır.

**Rapor:** [Final_Raporu.pdf](belgeler/Final_Raporu.pdf) · **Video:** https://youtu.be/y9Rk6zaamGk

## Gerekenler

- Python 3.12 veya üstü
- PostgreSQL 14 veya üstü

## Kurulum

Komutlar Windows PowerShell içindir ve proje klasöründe çalıştırılır.

**1. Paketleri kur**

```powershell
py -3 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

`py` komutu python.org kurulumuyla gelir. Yoksa `python -m venv .venv` kullan.

**2. Veritabanını oluştur**

DBeaver veya psql ile `repair_tracking_final` adında boş bir veritabanı aç. Ona bağlanıp şu dosyaları sırayla çalıştır (DBeaver'da Alt+X):

1. `veritabani/01_schema.sql`
2. `veritabani/02_seed.sql`

**3. Bağlantı bilgilerini ver**

Varsayılanlar: sunucu `127.0.0.1`, port `5433`, kullanıcı `postgres`, parola boş. Seninki farklıysa aynı pencerede değiştir:

```powershell
$env:DB_PORT = "5432"
$env:DB_PASSWORD = "<PostgreSQL parolan>"
```

Diğer değişkenler: `DB_HOST`, `DB_NAME`, `DB_USER`.

**4. Uygulamayı aç**

```powershell
.venv\Scripts\python manage.py runserver 127.0.0.1:8342
```

Tarayıcıda http://127.0.0.1:8342 adresini aç. `migrate` komutuna gerek yok, tablolar SQL dosyalarıyla kurulur.

## Giriş

Parola yoktur. Rol seçilir ve e-posta yazılır; giriş sayfasındaki demo hesaplarından biri de seçilebilir. Hesaplar uydurmadır.

| Rol | Örnek hesap |
|---|---|
| Müşteri | `ahmet.yilmaz@example.com` |
| Servis Koordinatörü | `selin.arslan@service.com` |
| Teknisyen | `burak.aydin@service.com` |

Uyarıyı görmek için koordinatör veya Burak Aydin ile gir: `SRV-2026-0003` gecikmiş görünür.

## Testler

Testler Google Chrome'u açıp uygulamayı kullanır. Uygulama açıkken ikinci bir pencerede:

```powershell
.venv\Scripts\python -m pip install -r testler/requirements.txt
.venv\Scripts\python testler/yeni_modul.py deneme hepsi
```

Son satırdaki `hepsi` T-01–T-14'ü çalıştırır. Bağlantı bilgilerini değiştirdiysen 3. adımdaki değişkenleri bu pencerede de ver.

**Dikkat:** Testler her adımda veritabanını başlangıç verisine döndürür, eklediğin kayıtlar silinir. Sonuçlar `belgeler/kanit/deneme` klasörüne yazılır.

## Klasörler

| Klasör | İçerik |
|---|---|
| `servis/` | Uygulama. İş kuralları `services.py`, sayfalar `views.py` ve `templates/` |
| `veritabani/` | Şema, başlangıç verisi, sorgular, sıfırlama betikleri |
| `testler/` | Otomatik testler (T-01–T-14) |
| `belgeler/` | Gereksinimler, diyagramlar, test tasarımı, test sonuçları ve kanıtlar |
