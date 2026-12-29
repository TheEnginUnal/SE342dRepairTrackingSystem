# Statik Test İnceleme Raporu

**Proje:** se342-Teknik Servis Takip · SE342 Yazılım Testi ve Doğrulama, Final  
**Kapsam:** Geciken Onarım Uyarısı modülü (`FR-09`, `FR-10`, Jira: `TSRTS-72`, `TSRTS-73`, `TSRTS-75`, `TSRTS-79`)

Aşağıdaki statik test incelemesi, **incelenen kod ve testler hiç çalıştırılmadan** yalnızca kaynak kod, veritabanı şeması, gereksinim/test belgeleri ve git değişiklik geçmişi (`git show`) üzerinden gerçekleştirilmiştir.

---

## 1. İnceleme Kapsamı ve Kullanılan Yöntem

- **Statik Test Yöntemleri:** **Kontrol Listesi Tabanlı Kod ve Gereksinim İncelemesi (Checklist-based Inspection)** ve **Çapraz İzlenebilirlik / Masaüstü İzleme (Walkthrough)**.
- **İncelenen Değişen / LLM Üretimi Kısım:**
  - **Yeni modül (commit `89191ce`):** *Geciken Onarım Uyarısı* (`FR-09`, `FR-10`, Jira: `TSRTS-72`, `TSRTS-73`, `TSRTS-75`, `Co-Authored-By: Claude Opus 5.6`)
    - [`servis/services.py`](../servis/services.py#L268-L291), [`servis/views.py`](../servis/views.py#L81-L85), [`servis/views.py`](../servis/views.py#L200-L220)
    - [`servis/templates/servis/geciken_uyari.html`](../servis/templates/servis/geciken_uyari.html#L1-L8), [`servis/templates/servis/talepler.html`](../servis/templates/servis/talepler.html#L4), [`servis/templates/servis/acik_isler.html`](../servis/templates/servis/acik_isler.html#L5), [`servis/templates/servis/temel.html`](../servis/templates/servis/temel.html#L6), [`servis/static/servis/stil.css`](../servis/static/servis/stil.css#L55-L56)
  - **İlgili test kodu (commit `c805595`):** [`testler/yeni_modul.py`](../testler/yeni_modul.py#L1-L94) (Jira: `TSRTS-79`, `Co-Authored-By: Claude Opus 5.6`)
  - **Referans belgeler ve şema:** [`02_gereksinimler.md`](02_gereksinimler.md#L30-L108), [`01_test_tasarimi.md`](01_test_tasarimi.md#L31-L40), [`veritabani/01_schema.sql`](../veritabani/01_schema.sql#L120-L267), [`config/settings.py`](../config/settings.py#L56-L59)

---

## 2. Statik Test Kontrol Maddeleri ve Bulgular

| # | Kontrol Maddesi | Sonuç | Önem | İlişkili Kod / Belge / Jira |
|---|---|---|---|---|
| **K-01** | Zaman dilimi ve sınır gün (son gün / ertesi gün / gece yarısı) hesabı gereksinimle uyumlu mu? | Kısmi Uygun (Öneri) | Düşük | `FR-09`, `TSRTS-72`, `TSRTS-79`, `T-08/T-09/T-13` |
| **K-02** | Rol bazlı erişim ve veri görünürlüğü en az yetki (allowlist) ilkesine göre mi kurgulanmış? | Bulgu Var | Orta | `FR-10` KÖ-4, `TSRTS-73`, `T-12` |
| **K-03** | Tamamlanmış/kapanmış onarımların uyarıya düşmesini önleyen durum kontrolü eksiksiz mi? | Bulgu Var | Orta | `FR-09` KÖ-3, `FR-10` KÖ-3, `TSRTS-72`, `TSRTS-73` |
| **K-04** | Gereksinim, belge, şema ve Jira kayıtları arasında tam izlenebilirlik var mı? | Bulgu Var | Düşük | `02_gereksinimler.md` §İzlenebilirlik, `TSRTS-72/73/75` |
| **K-05** | Her sayfa açılışında çalışan sorguda N+1 problemi ve indeks eksikliği var mı? | Bulgu Var | Düşük–Orta | `NFR-02`, `02_gereksinimler.md` §ERD, `TSRTS-72` |
| **K-06** | Şablon güvenliği (XSS), kabul ölçütü alanları ve HTML erişilebilirlik kuralları sağlanıyor mu? | Kısmi Uygun (Öneri) | Düşük | `FR-10` KÖ-1/KÖ-2, `TSRTS-73` |

---

### K-01 — Zaman Dilimi ve Sınır Gün Hesabı (`FR-09`, `TSRTS-72`, `TSRTS-79`)

- **İncelenen Yerler:**
  - `geciken_onarimlar` ([`servis/services.py:269-291`](../servis/services.py#L269-L291), özellikle satır `278` ve `286-290`)
  - [`config/settings.py:57-59`](../config/settings.py#L57-L59) (`TIME_ZONE = "Europe/Istanbul"`, `USE_TZ = True`)
  - [`testler/yeni_modul.py:23-36`](../testler/yeni_modul.py#L23-L36)
  - [`02_gereksinimler.md:35-45`](02_gereksinimler.md#L35-L45) (`FR-09` Kabul Ölçütleri 1–2) ve [`01_test_tasarimi.md:35-40`](01_test_tasarimi.md#L35-L40) (`T-08`, `T-09`, `T-13`)
- **Bulgu:**
  1. **Uygulama kodu (Uygun):** `timezone.localdate()` ve `timezone.localdate(onarim.started_at)` çağrıları `Europe/Istanbul` saat dilimini esas aldığından UTC `21:30` (TSİ ertesi gün `00:30`) doğru güne düşmektedir. `gecikme_gun > 0` koşulu son günün (`gecikme_gun == 0`) gecikme sayılmamasını, ertesi günün `1` gün gecikme olmasını sağlar. `son_tarih = bugun - timedelta(days=onarim.gecikme_gun)` formülü cebirsel olarak `baslangic_gunu + estimated_days` ile özdeştir.
  2. **Test kodu (Hata Riski — `TSRTS-79`):** [`testler/yeni_modul.py:31`](../testler/yeni_modul.py#L31) satırındaki `t08` fonksiyonu beklenen günü `date.today()` ile (makinenin yerel sistem saat dilimine göre) hesaplamaktadır. Oysa aynı dosyanın `23.` ve `36.` satırları ile uygulama kodu `Europe/Istanbul` saat dilimini kullanır. Test ortamı UTC ayarlı bir makinede çalıştırıldığında TSİ `00:00–02:59` aralığında `t08` 1 gün farkla hatalı başarısız (`FAIL`) olabilir.
  3. **Okunabilirlik / Tip güvenliği:** `bugun` parametresinin `date` türünde olması gerektiği docstring'de belirtilmemiştir (`datetime` geçilirse `TypeError` oluşur); ayrıca `son_tarih`'in `bugun` yerine doğrudan başlangıç gününden hesaplanması daha açık olur.

---

### K-02 — Rol Bazlı Erişim Kontrolü / Kara Liste Yaklaşımı (`FR-10` KÖ-4, `TSRTS-73`)

- **İncelenen Yerler:**
  - `geciken_onarimlar` ([`servis/services.py:276-283`](../servis/services.py#L276-L283))
  - [`servis/templates/servis/geciken_uyari.html:5`](../servis/templates/servis/geciken_uyari.html#L5)
  - `_rol_kontrol` ([`servis/services.py:19-21`](../servis/services.py#L19-L21))
  - [`02_gereksinimler.md:56`](02_gereksinimler.md#L56) (`FR-10` Kabul Ölçütü 4) ve [`01_test_tasarimi.md:39`](01_test_tasarimi.md#L39) (`T-12`)
- **Bulgu:**
  Mevcut üç rol (`CUSTOMER`, `TECHNICIAN`, `SERVICE_COORDINATOR`) için müşteri `[]` alır, teknisyen yalnızca kendisine atananları görür, koordinatör tümünü görür. Ancak kontrol **izin listesi (allowlist)** yerine **kara liste (denylist)** mantığıyla yazılmıştır:
  - [`servis/services.py:276-283`](../servis/services.py#L276-L283): `MUSTERI` değilse ve `TEKNISYEN` değilse kod varsayılan olarak **tüm geciken onarımları** döndürmektedir.
  - [`servis/templates/servis/geciken_uyari.html:5`](../servis/templates/servis/geciken_uyari.html#L5): `kullanici.role != "TECHNICIAN"` koşuluyla diğer tüm rollere teknisyen bilgisini gösterir.
  - İleride yeni bir rol eklendiğinde veya hatalı bir `role` değeri oluştuğunda yetkisiz veri sızıntısı riski doğar. Dosyanın geri kalanında (`_rol_kontrol`) açık rol doğrulaması kullanıldığı için tutarsızlık vardır. `KOORDINATOR` ve `TEKNISYEN` açıkça kontrol edilmeli, diğer durumlarda `[]` dönülmelidir.

---

### K-03 — Onarım ve Talep Durumu Tutarlılığı (`FR-09` KÖ-3, `FR-10` KÖ-3, `TSRTS-72`, `TSRTS-73`)

- **İncelenen Yerler:**
  - `geciken_onarimlar` ([`servis/services.py:279-281`](../servis/services.py#L279-L281))
  - `fn_validate_service_request` ([`veritabani/01_schema.sql:182-194`](../veritabani/01_schema.sql#L182-L194))
  - `repairs` ([`veritabani/01_schema.sql:120-136`](../veritabani/01_schema.sql#L120-L136)) ve `fn_validate_repair_technician` ([`veritabani/01_schema.sql:232-247`](../veritabani/01_schema.sql#L232-L247))
  - [`02_gereksinimler.md:45`](02_gereksinimler.md#L45) ve [`02_gereksinimler.md:55`](02_gereksinimler.md#L55)
- **Bulgu:**
  1. **Eksik durum filtresi:** [`servis/services.py:279-281`](../servis/services.py#L279-L281) yalnızca `completed_at__isnull=True` şartını filtrelemekte, `request__status="IN_REPAIR"` koşulunu kontrol etmemektedir. [`veritabani/01_schema.sql:182-189`](../veritabani/01_schema.sql#L182-L189) tetikleyicisi `REPAIR_COMPLETED` veya `DELIVERED` durumuna geçerken `repairs.completed_at IS NOT NULL` zorunluluğunu denetlemez. Normal uygulama akışı dışında (ör. SQL veya ileride eklenecek toplu güncelleme ile) talep kapatılıp `completed_at` boş kalırsa, kapanmış/teslim edilmiş bir talep uyarı vermeye devam eder.
  2. **Teknisyen alanı tutarlılık riski:** Sorgu [`servis/services.py:283`](../servis/services.py#L283) satırında `request__assigned_technician` üzerinden filtreleme yapar. `repairs.technician_id` ile `service_requests.assigned_technician_id` alanlarının eşitliğini zorlayan bir veritabanı kısıtı [`veritabani/01_schema.sql:232-247`](../veritabani/01_schema.sql#L232-L247) içinde yoktur. Gereksinim "kendisine atanan talepler" dediği için sorgu gereksinimle uyumludur; ancak iki alan ayrışırsa eski/farklı teknisyen uyuşmazlığı riski vardır.

---

### K-04 — Belge, Kod ve Jira İzlenebilirliği (`TSRTS-72`, `TSRTS-73`, `TSRTS-75`)

- **İncelenen Yerler:**
  - Git commit `89191ce`: `FR-09, FR-10: Geciken onarim uyarisi modulu (TSRTS-72, 73, 75)`
  - [`02_gereksinimler.md:93-108`](02_gereksinimler.md#L93-L108) (§İzlenebilirlik)
  - [`01_test_tasarimi.md:31-40`](01_test_tasarimi.md#L31-L40)
- **Bulgu:**
  - `FR-09` → `TSRTS-72` ve `FR-10` → `TSRTS-73` eşleşmeleri [`02_gereksinimler.md:105-106`](02_gereksinimler.md#L105-L106) ile commit mesajı arasında tutarlıdır.
  - **Eksik kayıt:** Commit `89191ce` mesajında geçen **`TSRTS-75`** Jira kaydı ne [`02_gereksinimler.md:93-108`](02_gereksinimler.md#L93-L108) izlenebilirlik tablosunda ne de [`01_test_tasarimi.md`](01_test_tasarimi.md) belgesinde yer almaktadır. Hangi gereksinim veya teknik alt göreve karşılık geldiği belgelenmelidir.
  - Ayrıca [`02_gereksinimler.md:30-31`](02_gereksinimler.md#L30-L31) uyarı yerini "Ana sayfa, Açık işler" olarak tanımlar ve kodda bu iki ekrana ([`servis/views.py:84`](../servis/views.py#L84), [`servis/views.py:219`](../servis/views.py#L219)) eklenmiştir; talep detay ekranında (`talep_detay.html`) gecikme göstergesi yoktur.

---

### K-05 — Veritabanı Sorgu Performansı ve İndeks Kapsamı (`NFR-02`, `TSRTS-72`)

- **İncelenen Yerler:**
  - `geciken_onarimlar` ([`servis/services.py:279-281`](../servis/services.py#L279-L281))
  - [`02_gereksinimler.md:77-89`](02_gereksinimler.md#L77-L89) (§ERD ve veritabanı şeması)
  - [`veritabani/01_schema.sql:250-266`](../veritabani/01_schema.sql#L250-L266) (Performans indeksleri — `NFR-02: < 100 ms`)
- **Bulgu:**
  1. **Olumlu (N+1 yok):** `select_related("request__device", "request__assigned_technician", "quote")` kullanıldığı için [`servis/services.py:285-291`](../servis/services.py#L285-L291) döngüsünde ve [`servis/templates/servis/geciken_uyari.html:3-7`](../servis/templates/servis/geciken_uyari.html#L3-L7) şablonunda ek veritabanı sorgusu (N+1) oluşmaz.
  2. **İndeks eksikliği:** [`02_gereksinimler.md:88`](02_gereksinimler.md#L88) gereği gecikme her ana sayfa (`/`) ve `Açık işler` (`/acik-isler/`) açılışında yeniden hesaplanmaktadır. `01_schema.sql` içinde `FR-08` sorguları için kısmi indeksler (`idx_service_requests_tech_open`, `idx_quotes_pending`) varken, `repairs` tablosunda `WHERE completed_at IS NULL` koşulunu hızlandıracak bir kısmi indeks tanımlanmamıştır. Kayıt sayısı arttıkça her sayfa yüklenişinde tam tablo taraması oluşacaktır.

---

### K-06 — Şablon Güvenliği, Kabul Ölçütleri ve Erişilebilirlik (`FR-10` KÖ-1/KÖ-2, `TSRTS-73`)

- **İncelenen Yerler:**
  - [`servis/templates/servis/geciken_uyari.html:1-8`](../servis/templates/servis/geciken_uyari.html#L1-L8)
  - [`servis/templates/servis/talepler.html:4`](../servis/templates/servis/talepler.html#L4), [`servis/templates/servis/acik_isler.html:5`](../servis/templates/servis/acik_isler.html#L5)
  - [`servis/static/servis/stil.css:55-56`](../servis/static/servis/stil.css#L55-L56)
  - [`02_gereksinimler.md:51-55`](02_gereksinimler.md#L51-L55) (`FR-10` Kabul Ölçütleri 1–2)
- **Bulgu:**
  1. **Olumlu (Güvenlik & KÖ):** Django şablon otomatik HTML kaçışı (autoescaping) aktif olduğundan XSS açığı yoktur. Talep kodu (`request_code`), son tarih (`son_tarih|date:"d.m.Y"`) ve gecikme günü (`gecikme_gun gün gecikti`) eksiksiz gösterilmektedir; `{% if gecikenler %}` sayesinde geciken onarım yoksa uyarı kutusu hiç üretilmez.
  2. **Erişilebilirlik / Yinelenen `id` riski:** `<section class="uyari" aria-labelledby="uyari-bas">` ve `<h2 id="uyari-bas">` sabit bir `id` kullanmaktadır; şu an her sayfaya tek kez eklense de şablonun ileride aynı sayfada iki kez kullanılması geçersiz HTML ve erişilebilirlik sorununa yol açar. Ayrıca uyarı kutusunda ekran okuyucular için `role="region"` veya `role="status"`/`role="alert"` niteliği bulunmamaktadır.

---

## 3. Önerilen İyileştirmeler (Öncelik Sırasıyla)

1. **(Orta)** `geciken_onarimlar` ([`servis/services.py:276-283`](../servis/services.py#L276-L283)) fonksiyonunda rol kontrolünü *allowlist* yapısına çevirin (`KOORDINATOR` / `TEKNISYEN` dışında `[]` dönsün) ve sorguya `request__status="IN_REPAIR"` filtresi ekleyin.
2. **(Orta)** [`testler/yeni_modul.py:31`](../testler/yeni_modul.py#L31) satırındaki `date.today()` yerine `Europe/Istanbul` saat dilimindeki bugünün tarihini kullanarak uygulama ve test arasında saat dilimi tutarlılığı sağlayın.
3. **(Düşük–Orta)** `repairs` tablosu için `CREATE INDEX idx_repairs_incomplete ON repairs (started_at) WHERE completed_at IS NULL;` kısmi indeksini değerlendirip [`02_gereksinimler.md:77-89`](02_gereksinimler.md#L77-L89) bölümünde gerekçelendirin.
4. **(Düşük)** `TSRTS-75` kaydını [`02_gereksinimler.md:93-108`](02_gereksinimler.md#L93-L108) izlenebilirlik tablosuna ekleyin; `geciken_onarimlar` docstring'inde `bugun` parametresinin `date` türünü belirtin ve [`servis/templates/servis/geciken_uyari.html:1-2`](../servis/templates/servis/geciken_uyari.html#L1-L2) üzerinde uygun ARIA rolü (`role="status"` / `role="region"`) ekleyin.
