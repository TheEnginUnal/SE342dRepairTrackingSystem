# Final Gereksinimler ve Tasarım Değişiklikleri

**Proje:** se342-Teknik Servis Takip · SE342 Yazılım Testi ve Doğrulama, Final
**Öğrenci:** Engin Ünal, 230706901

Bu belge vize gereksinim belgesinin devamıdır. FR-01–FR-08 ve NFR-01–NFR-03 vizede tanımlandığı gibi kalır.

## Kapsam değişikliği

Vizede kapsam dışı olan üç konu finalde kapsama alındı:

- Web arayüzü ve çalışan uygulama kodu (Python Django).
- Rol seçimli giriş. Parola yoktur, uygulama demo amaçlıdır.
- Müşterinin kendi kaydını açması ve cihaz eklemesi. Personel hesapları veritabanında tanımlı kalır.

Ödeme, stok, SMS/e-posta bildirimi, parola ile kimlik doğrulama ve durum geçmişi kapsam dışındadır.

## Gereksinimler

| Kimlik | Başlık | Rol | Uygulamadaki yeri |
|---|---|---|---|
| FR-01 | Servis talebi oluşturma | Müşteri | Yeni talep aç |
| FR-02 | Teknisyene atama | Koordinatör | Talep sayfası |
| FR-03 | İnceleme ve fiyat teklifi | Teknisyen | Talep sayfası |
| FR-04 | Teklifi kabul etme | Müşteri | Talep sayfası |
| FR-05 | Teklifi reddetme, talebi kapatma | Müşteri | Talep sayfası |
| FR-06 | Onarımı başlatma ve tamamlama | Teknisyen | Talep sayfası |
| FR-07 | Cihazı teslim etme | Koordinatör | Talep sayfası |
| FR-08 | Açık talepler ve bekleyen teklifler | Koordinatör, teknisyen | Açık işler |
| **FR-09** | **Geciken onarımın belirlenmesi (yeni modül)** | Sistem | Ana sayfa, Açık işler |
| **FR-10** | **Gecikme uyarısının gösterilmesi (yeni modül)** | Koordinatör, teknisyen | Ana sayfa, Açık işler |
| FR-11 | Rol seçimli giriş (destekleyici işlev) | Hepsi | Giriş |
| FR-12 | Müşteri kaydı ve cihaz ekleme (destekleyici işlev) | Müşteri | Kayıt, Cihaz ekle |

### FR-09 Geciken onarımın belirlenmesi

Sistem, tahmini süresi geçmiş ve tamamlanmamış onarımları mevcut kayıtlardan belirlemelidir.

Son tarih = onarımın başladığı gün (Türkiye saati) + kabul edilen teklifteki tahmini gün.

**Kabul ölçütleri**

1. Bugün son tarihten sonraysa ve onarım bitmemişse onarım gecikmiş sayılır.
2. Bugün son tarihe eşitse gecikmiş sayılmaz. Ertesi gün gecikme 1 gündür.
3. Tamamlanmış onarım gecikmiş sayılmaz. Talebi onarımda olmayan (tamamlanmış, teslim edilmiş) kayıtlar da sayılmaz.

### FR-10 Gecikme uyarısının gösterilmesi

Sistem, geciken onarımlar için uygulama içinde uyarı göstermeli ve veri değişince uyarıyı yeniden değerlendirmelidir.

**Kabul ölçütleri**

1. Uyarıda talep kodu, son tarih ve gecikme günü gösterilir.
2. Geciken onarım yoksa uyarı kutusu gösterilmez.
3. Onarım tamamlandığında ilgili uyarı kalkar.
4. Koordinatör bütün gecikmeleri, teknisyen yalnızca kendisine atanan taleplerin gecikmelerini görür. Müşteri uyarı görmez.

### FR-11 Rol seçimli giriş

Kullanıcı rolünü seçip e-postasıyla giriş yapar. E-posta seçilen role ait aktif bir kullanıcının değilse giriş reddedilir.

### FR-12 Müşteri kaydı ve cihaz ekleme

Müşteri ad, e-posta ve telefonla kayıt açar, ardından cihazını ekler. Kayıtlı e-posta ikinci kez kullanılamaz.

### Mevcut gereksinimlere eklenen kural

- **FR-06:** "Yapılan iş" açıklaması en az 10 karakter olmalıdır. Vizede uzunluk belirtilmemişti; diğer açıklama alanlarıyla aynı sınır kullanıldı.

## Use Case diyagramı

Yeni modül için UC-11, destekleyici işlevler için UC-12 ve UC-13 eklendi. Uygulamada koordinatör atanan açık talepleri,
teknisyen de kendi bekleyen tekliflerini görebildiği için UC-08 ve UC-09 iki role de bağlandı.

![Use Case](diyagramlar/use_case.png)

## ERD ve veritabanı şeması

**Şema ve ERD değişmedi.** Yeni modülün ihtiyaç duyduğu alanların hepsi vize şemasında vardı:

| Bilgi | Tablo ve alan |
|---|---|
| Onarımın başlangıcı | `repairs.started_at` |
| Onarımın bitişi | `repairs.completed_at` |
| Tahmini süre | `quotes.estimated_days` |
| Talep kodu ve teknisyen | `service_requests.request_code`, `assigned_technician_id` |

Gecikme bilgisi veritabanına yazılmaz, her sayfa açılışında hesaplanır. Böylece eski kalmış bir uyarı kaydı oluşmaz.
Müşteri kaydı ve cihaz ekleme de mevcut `users` ve `devices` tablolarını kullanır.

![ERD](diyagramlar/erd.png)

## İzlenebilirlik

| Gereksinim | Jira | Test |
|---|---|---|
| FR-01 | TSRTS-63 | T-01, T-02, T-05 |
| FR-02 | TSRTS-64 | T-05 |
| FR-03 | TSRTS-65 | T-03, T-05 |
| FR-04 | TSRTS-66 | T-05 |
| FR-05 | TSRTS-67 | T-07 |
| FR-06 | TSRTS-68 | T-04, T-05, T-11 |
| FR-07 | TSRTS-69 | T-05 |
| FR-08 | TSRTS-70 | T-06 |
| FR-09 | TSRTS-72, TSRTS-75 | T-08, T-09, T-10, T-13, T-14 |
| FR-10 | TSRTS-73, TSRTS-75 | T-08, T-11, T-12, T-14 |
| FR-11 | TSRTS-86 | Ayrı test yok |
| FR-12 | TSRTS-87 | Ayrı test yok |

TSRTS-75, FR-09 ve FR-10'un kodlanması için açılan teknik görevdir.
