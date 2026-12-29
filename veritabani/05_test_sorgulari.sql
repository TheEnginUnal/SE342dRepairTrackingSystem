-- 05_test_sorgulari.sql : Test belgesindeki hazirlik ve kontrol sorgulari.
-- DBeaver: ilgili sorgunun icine tiklayip Ctrl+Enter ile TEK TEK calistirin (Alt+X kullanmayin).

-- T-01, T-02, T-05 KONTROL: en son acilan talep
SELECT request_code, status, issue_description, assigned_technician_id, opened_at, delivered_at
FROM service_requests ORDER BY request_id DESC LIMIT 1;

-- T-03 KONTROL: talep ASSIGNED kalmali, teklif_sayisi 0 olmali
SELECT request_code, status, (SELECT count(*) FROM quotes q WHERE q.request_id = sr.request_id) AS teklif_sayisi
FROM service_requests sr WHERE request_id = 5;

-- T-04 DENEME: bu kaydi PostgreSQL reddetmeli
INSERT INTO repairs (request_id, quote_id, technician_id) VALUES (8, 7, 10);

-- T-04 KONTROL: talep QUOTE_PENDING kalmali, onarim_sayisi 0 olmali
SELECT request_code, status, (SELECT count(*) FROM repairs r WHERE r.request_id = sr.request_id) AS onarim_sayisi
FROM service_requests sr WHERE request_id = 8;

-- T-07 KONTROL
SELECT sr.request_code, sr.status AS talep, q.status AS teklif, q.decided_at,
       (SELECT count(*) FROM repairs r WHERE r.request_id = sr.request_id) AS onarim_sayisi
FROM service_requests sr JOIN quotes q USING (request_id) WHERE sr.request_id = 7;

-- T-09a HAZIRLIK: son tarih bugun olur (onarim 2 gun once 09:30'da baslamis)
UPDATE repairs SET started_at = ((now() AT TIME ZONE 'Europe/Istanbul')::date - 2 + TIME '09:30') AT TIME ZONE 'Europe/Istanbul'
WHERE request_id = 3;

-- T-09b HAZIRLIK: son tarih dun olur (onarim 3 gun once 09:30'da baslamis)
UPDATE repairs SET started_at = ((now() AT TIME ZONE 'Europe/Istanbul')::date - 3 + TIME '09:30') AT TIME ZONE 'Europe/Istanbul'
WHERE request_id = 3;

-- T-11 KONTROL
SELECT sr.request_code, sr.status, r.completed_at, r.work_notes
FROM service_requests sr JOIN repairs r USING (request_id) WHERE sr.request_id = 3;

-- T-13a HAZIRLIK: onarim 2 gun once gece 00:30'da baslamis (son tarih bugun)
UPDATE repairs SET started_at = ((now() AT TIME ZONE 'Europe/Istanbul')::date - 2 + TIME '00:30') AT TIME ZONE 'Europe/Istanbul'
WHERE request_id = 3;

-- T-13b HAZIRLIK: onarim 3 gun once gece 00:30'da baslamis (son tarih dun)
UPDATE repairs SET started_at = ((now() AT TIME ZONE 'Europe/Istanbul')::date - 3 + TIME '00:30') AT TIME ZONE 'Europe/Istanbul'
WHERE request_id = 3;
