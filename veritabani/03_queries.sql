-- ============================================================================
-- SE 342 - Yazılım Testi ve Doğrulama (Vize Projesi)
-- Proje: Technical Service and Repair Tracking System
-- Dosya: queries.sql
-- Açıklama: Proje kapsamında istenen iki temel rapor sorgusu.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- SORGU 1: Seçilen teknisyene atanmış açık servis talepleri (FR-08)
-- Açık talep durumları: OPEN, ASSIGNED, QUOTE_PENDING, IN_REPAIR, REPAIR_COMPLETED
-- (Kapalı durumlar olan DELIVERED ve REJECTED_CLOSED hariç tutulur.)
-- Demo için seçilen Technician: Burak Aydin (user_id = 8)
-- ----------------------------------------------------------------------------
SELECT
    sr.request_code,
    t.full_name                                       AS technician,
    c.full_name                                       AS customer,
    d.brand || ' ' || d.model                         AS device,
    sr.status,
    TO_CHAR(sr.opened_at   AT TIME ZONE 'Europe/Istanbul', 'YYYY-MM-DD HH24:MI') AS opened_at,
    TO_CHAR(sr.assigned_at AT TIME ZONE 'Europe/Istanbul', 'YYYY-MM-DD HH24:MI') AS assigned_at
FROM service_requests sr
JOIN users   t ON t.user_id   = sr.assigned_technician_id
JOIN users   c ON c.user_id   = sr.customer_id
JOIN devices d ON d.device_id = sr.device_id
WHERE sr.assigned_technician_id = 8
  AND sr.status NOT IN ('DELIVERED', 'REJECTED_CLOSED')
ORDER BY sr.opened_at ASC;


-- ----------------------------------------------------------------------------
-- SORGU 2: Müşteri kararı bekleyen fiyat teklifleri (FR-08)
-- Durumu 'PENDING' olan tüm fiyat teklifleri kronolojik sırayla listelenir.
-- ----------------------------------------------------------------------------
SELECT
    q.quote_id,
    sr.request_code,
    c.full_name                                       AS customer,
    c.phone                                           AS customer_phone,
    d.brand || ' ' || d.model                         AS device,
    t.full_name                                       AS prepared_by_technician,
    q.amount,
    q.currency,
    q.estimated_days,
    TO_CHAR(q.created_at AT TIME ZONE 'Europe/Istanbul', 'YYYY-MM-DD HH24:MI') AS quote_created_at
FROM quotes q
JOIN service_requests sr ON sr.request_id = q.request_id
JOIN users            c  ON c.user_id     = sr.customer_id
JOIN devices          d  ON d.device_id   = sr.device_id
JOIN users            t  ON t.user_id     = q.prepared_by_technician_id
WHERE q.status = 'PENDING'
ORDER BY q.created_at ASC;
