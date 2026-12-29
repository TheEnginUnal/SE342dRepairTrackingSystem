# Test Tasarımı

**Proje:** se342-Teknik Servis Takip | **Jira:** TSRTS-76 | **Tarih:** 29.12.2026

Bu belge testler çalıştırılmadan ve yeni modül (geciken onarım uyarısı) kodlanmadan önce yazılmıştır.
Beklenen sonuçlar gereksinimlerden ve `veritabani/02_seed.sql` verisinden çıkarılmıştır; hata mesajlarının
metni mevcut arayüzden alınmıştır. Geliştirme sırasında yapılan denemeler resmî test sonucu sayılmaz.

## Ortak koşullar

- Her testten önce veritabanı aynı başlangıç verisine (`01_schema.sql` + `02_seed.sql`) döndürülür.
- Testler elle, tarayıcı ve DBeaver ile yapılır. Sıfırlama: `veritabani/04_test_sifirla.sql`, sorgular: `veritabani/05_test_sorgulari.sql`.
- Sınır tarih testlerinde bilgisayarın saati değil, onarımın başlangıç zamanı bugüne göre değiştirilir.
- **Son tarih** = onarımın başlangıç günü (Türkiye saati) + teklifteki tahmini gün.
  Bugün son tarihten sonraysa ve onarım bitmemişse onarım gecikmiştir.
- T-01–T-07 yeni modülden **önce** çalıştırılır, modülden **sonra** aynı veriyle tekrarlanır (regresyon).
- Gerçek sonuç, PASS/FAIL/BLOCKED, kanıt ve hata kaydı `Test_Sonuc_Belgesi.docx` dosyasına öğrenci tarafından yazılır.

## A. Mevcut işlevler (modülden önce ve sonra)

| ID | Gereksinim | Tür | Ön koşul | Test verisi | Adımlar | Beklenen sonuç |
|---|---|---|---|---|---|---|
| **T-01** | FR-01 | Normal, regresyon | Ahmet Yilmaz (müşteri) giriş yapmış | Cihaz: iPhone 15 Pro; açıklama: `Telefon şarj olmuyor` | 1. Yeni talep aç. 2. Cihazı seç, açıklamayı yaz. 3. Talep aç'a bas. | `SRV-2026-0010` kodlu talep oluşur, durum `OPEN`, açılış zamanı doludur, teknisyen boştur. |
| **T-02** | FR-01 | Sınır değer, regresyon | Ahmet Yilmaz giriş yapmış | Açıklama: (a) `123456789` (9 karakter), (b) `1234567890` (10 karakter) | 1. (a) ile talep açmayı dene. 2. (b) ile talep aç. | (a) "en az 10 karakter olmalı (girilen: 9)" hatası, kayıt oluşmaz. (b) `SRV-2026-0010` oluşur. |
| **T-03** | FR-03 | Negatif, regresyon | Burak Aydin (teknisyen) giriş yapmış; `SRV-2026-0005` durumu `ASSIGNED` | Not: `USB-C port değişimi gerekli`; tutar: `0`; TRY; 3 gün | 1. Talebi aç. 2. Teklif formunu doldurup gönder. | "Tutar sıfırdan büyük olmalı." hatası; teklif oluşmaz, talep `ASSIGNED` kalır. |
| **T-04** | FR-06, NFR-01 | Negatif, entegrasyon, regresyon | `SRV-2026-0008` teklifi `PENDING`; Emre Yildiz (teknisyen) giriş yapmış | Talep 8, teklif 7 | 1. Talebi aç, butona bak. 2. `/talepler/8/onarim/baslat/` adresini tarayıcıda aç. 3. `repairs` tablosuna SQL ile kayıt eklemeyi dene. | 1. "Onarımı başlat" butonu yoktur. 2. Talep sayfasına dönülür, onarım başlamaz. 3. PostgreSQL reddeder. Onarım kaydı oluşmaz, talep `QUOTE_PENDING` kalır. |
| **T-05** | FR-01, 02, 03, 04, 06, 07 | Entegrasyon, regresyon | Başlangıç verisi | Müşteri Ahmet, koordinatör Selin, teknisyen Burak; teklif 1250,50 TRY, 3 gün | 1. Talep aç. 2. Ata. 3. Teklif ver. 4. Kabul et. 5. Onarımı başlat. 6. Tamamla. 7. Teslim et. | Talep sırasıyla `OPEN`, `ASSIGNED`, `QUOTE_PENDING`, `QUOTE_PENDING` (teklif `ACCEPTED`), `IN_REPAIR`, `REPAIR_COMPLETED`, `DELIVERED` olur; teslim zamanı doludur. |
| **T-06** | FR-08 | Normal, regresyon | Selin Arslan (koordinatör) giriş yapmış | Teknisyen: Burak Aydin | 1. Açık işler'i aç. 2. Burak Aydin'i seçip Göster'e bas. | Açık talepler (4): 0003, 0006, 0004, 0005. Bekleyen teklifler (3): 0004, 0007, 0008. Kapalı 0001 ve 0002 listede yoktur. |
| **T-07** | FR-05 | Normal, regresyon | `SRV-2026-0007` teklifi `PENDING`; Can Ozturk (müşteri) giriş yapmış | Talep 7 | 1. Talebi aç. 2. Teklifi reddet. 3. Teknisyen Deniz Koc ile talebi aç, butona bak. | Teklif `REJECTED`, talep `REJECTED_CLOSED`, karar zamanı dolu. "Onarımı başlat" butonu yoktur, onarım kaydı oluşmaz. |

## B. Yeni modül: geciken onarım uyarısı

| ID | Gereksinim | Tür | Ön koşul | Test verisi | Adımlar | Beklenen sonuç |
|---|---|---|---|---|---|---|
| **T-08** | FR-09, FR-10 | Normal | `SRV-2026-0003` onarımı 02.12.2026'da başlamış, 2 gün tahmin edilmiş, bitmemiş | Bugün = 29.12.2026 | 1. Koordinatör Selin Arslan ile Açık işler'i aç. | Tek uyarı: `SRV-2026-0003`, son tarih 04.12.2026, gecikme 25 gün. |
| **T-09** | FR-09 | Sınır değer | `SRV-2026-0003` onarımı bitmemiş, tahmini 2 gün | Onarım başlangıcı (a) 2 gün önce 09:30, (b) 3 gün önce 09:30 | 1. (a) hazırlığını çalıştır, Açık işler'i aç. 2. (b) hazırlığıyla tekrarla. | (a) Son tarih bugün, uyarı yok. (b) Son tarih dün, `SRV-2026-0003` için gecikme 1 gün. |
| **T-10** | FR-09 | Negatif | 0001 ve 0006 onarımları bitmiş; 0004 teklifi bekliyor, onarımı yok | Bugün = 29.12.2026 | 1. Selin Arslan ile Açık işler'i aç, uyarıya bak. | 0001, 0006 ve 0004 geciken listesinde yoktur. |
| **T-11** | FR-10, FR-06 | Entegrasyon | T-08 uyarısı görünüyor; Burak Aydin giriş yapmış | Yapılan iş: `Fan değiştirildi, test edildi`; bugün = 29.12.2026 | 1. `SRV-2026-0003` onarımını tamamla. 2. Açık işler'i yeniden aç. | Talep `REPAIR_COMPLETED` olur, uyarı kalkar; geciken onarım kalmadığı için uyarı kutusu hiç görünmez. |
| **T-12** | FR-10 | Negatif (yetki) | T-08 ile aynı | Kullanıcılar: Selin, Burak, Deniz, Mehmet; bugün = 29.12.2026 | 1. Her kullanıcıyla kendi ana sayfasını aç. | Koordinatör Selin ve talebin teknisyeni Burak uyarıyı görür. Başka teknisyen Deniz ve müşteri Mehmet görmez. |
| **T-13** | FR-09 | Sınır değer (gece yarısı) | T-09 ile aynı | Onarım başlangıcı Türkiye saatiyle (a) 2 gün önce 00:30, (b) 3 gün önce 00:30 (UTC'de bir önceki gün 21:30) | 1. (a) hazırlığını çalıştır, Açık işler'i aç. 2. (b) hazırlığıyla tekrarla. | Başlangıç günü Türkiye saatine göre sayılır. (a) Son tarih bugün, uyarı yok. (b) Son tarih dün, gecikme 1 gün. |
| **T-14** | FR-09, FR-10 | Negatif, regresyon | `SRV-2026-0003` onarımı gecikmiş, uyarıda görünüyor | Talep SQL ile `DELIVERED` yapılır, `completed_at` boş kalır | 1. Hazırlık SQL'ini çalıştır. 2. Selin Arslan ile Açık işler'i aç. | Teslim edilmiş talep uyarıda görünmez. |

**Not:** T-14 ilk tasarımda yoktu. Statik incelemedeki K-03 bulgusundan sonra, düzeltmeden önce eklendi.

## Kapsam

| Tür | Testler |
|---|---|
| Normal | T-01, T-06, T-07, T-08 |
| Negatif | T-03, T-04, T-10, T-12, T-14 |
| Sınır değer | T-02, T-09, T-13 |
| Entegrasyon | T-04, T-05, T-11 |
| Regresyon | T-01–T-07 (modülden önce ve sonra) |

**Kapsam dışı kalanlar:** FR-11 (giriş) ve FR-12 (müşteri kaydı) için ayrı test yoktur. Performans (NFR-02),
eşzamanlı kullanım ve farklı tarayıcılar bu test planında yer almaz.
