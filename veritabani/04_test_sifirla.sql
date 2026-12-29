-- ============================================================================
-- 04_test_sifirla.sql : Tablolari bosaltip baslangic verisini yeniden yukler.
-- HER TESTTEN ONCE calistirin. DBeaver: dosyayi acin, Alt+X.
-- DIKKAT: repair_tracking_final icindeki tum kayitlar silinir, 02_seed.sql verisi gelir.
-- GUVENLIK: Baska bir veritabaninda (or. vize) hicbir sey silmeden durur.
-- ============================================================================
BEGIN;
DO $$
BEGIN
    IF current_database() <> 'repair_tracking_final' THEN
        RAISE EXCEPTION 'Bu betik yalnizca repair_tracking_final icindir (bagli olunan: %).', current_database();
    END IF;
END
$$;
TRUNCATE repairs, quotes, service_requests, devices, users;


-- 1. USERS (Customers: 1..5, Service Coordinators: 6..7, Technicians: 8..10)
INSERT INTO users (user_id, full_name, email, phone, role, specialization, is_active, created_at) VALUES
(1,  'Ahmet Yilmaz',  'ahmet.yilmaz@example.com',  '0532-101-1101', 'CUSTOMER',            NULL,                            TRUE, '2026-11-01 09:00:00+03'),
(2,  'Zeynep Kaya',   'zeynep.kaya@example.com',   '0533-102-1102', 'CUSTOMER',            NULL,                            TRUE, '2026-11-02 10:15:00+03'),
(3,  'Mehmet Demir',  'mehmet.demir@example.com',  '0534-103-1103', 'CUSTOMER',            NULL,                            TRUE, '2026-11-03 11:30:00+03'),
(4,  'Elif Sahin',    'elif.sahin@example.com',    '0535-104-1104', 'CUSTOMER',            NULL,                            TRUE, '2026-11-04 14:20:00+03'),
(5,  'Can Ozturk',    'can.ozturk@example.com',    '0536-105-1105', 'CUSTOMER',            NULL,                            TRUE, '2026-11-05 16:45:00+03'),
(6,  'Selin Arslan',  'selin.arslan@service.com',  '0530-201-2201', 'SERVICE_COORDINATOR', NULL,                            TRUE, '2026-10-15 08:30:00+03'),
(7,  'Murat Celik',   'murat.celik@service.com',   '0530-202-2202', 'SERVICE_COORDINATOR', NULL,                            TRUE, '2026-10-15 08:35:00+03'),
(8,  'Burak Aydin',   'burak.aydin@service.com',   '0531-301-3301', 'TECHNICIAN',          'Laptop & Motherboard Repair',   TRUE, '2026-10-10 09:00:00+03'),
(9,  'Deniz Koc',     'deniz.koc@service.com',     '0531-302-3302', 'TECHNICIAN',          'Smartphone & Display Repair',   TRUE, '2026-10-10 09:05:00+03'),
(10, 'Emre Yildiz',   'emre.yildiz@service.com',   '0531-303-3303', 'TECHNICIAN',          'Desktop & Power Supply Repair', TRUE, '2026-10-10 09:10:00+03');

-- 2. DEVICES
INSERT INTO devices (device_id, customer_id, device_type, brand, model, serial_number) VALUES
(1, 1, 'Laptop',     'Lenovo',  'ThinkPad X1 Carbon Gen 11', 'SN-LNV-2026-001'),
(2, 1, 'Smartphone', 'Apple',   'iPhone 15 Pro',             'SN-APL-2026-002'),
(3, 2, 'Laptop',     'ASUS',    'ROG Zephyrus G14',          'SN-ASU-2026-003'),
(4, 2, 'Tablet',     'Samsung', 'Galaxy Tab S9',             'SN-SMS-2026-004'),
(5, 3, 'Laptop',     'Dell',    'XPS 15 9530',               'SN-DLL-2026-005'),
(6, 3, 'Desktop',    'HP',      'OMEN 40L',                  'SN-HPX-2026-006'),
(7, 4, 'Laptop',     'MSI',     'Stealth 16 Studio',         'SN-MSI-2026-007'),
(8, 5, 'Smartphone', 'Samsung', 'Galaxy S24 Ultra',          'SN-SMS-2026-008'),
(9, 4, 'Laptop',     'HP',      'Spectre x360 14',           'SN-HPX-2026-009');

-- 3. SERVICE_REQUESTS (Teklif oncesi baslangic durumlari)
INSERT INTO service_requests (
    request_id, request_code, customer_id, device_id,
    assigned_by_id, assigned_technician_id, issue_description,
    status, opened_at, assigned_at, delivered_at
) VALUES
(1, 'SRV-2026-0001', 1, 1, 6, 8, 'Device does not charge and battery percentage remains stuck at 0%.', 'ASSIGNED', '2026-11-20 09:30:00+03', '2026-11-20 10:15:00+03', NULL),
(2, 'SRV-2026-0002', 2, 3, 6, 8, 'Screen hinge is broken and vertical color lines appear across the display panel.', 'ASSIGNED', '2026-11-25 11:00:00+03', '2026-11-25 11:45:00+03', NULL),
(3, 'SRV-2026-0003', 3, 5, 7, 8, 'Laptop reaches 98C under heavy load and shuts down unexpectedly.', 'ASSIGNED', '2026-12-01 10:00:00+03', '2026-12-01 10:40:00+03', NULL),
(4, 'SRV-2026-0004', 4, 7, 6, 8, 'Keyboard keys stopped responding after liquid spill near the motherboard.', 'ASSIGNED', '2026-12-04 13:20:00+03', '2026-12-04 14:00:00+03', NULL),
(5, 'SRV-2026-0005', 4, 9, 7, 8, 'USB-C ports fail to output video signal and disconnect intermittently.', 'ASSIGNED', '2026-12-07 15:10:00+03', '2026-12-07 16:00:00+03', NULL),
(6, 'SRV-2026-0006', 1, 1, 6, 8, 'NVMe SSD randomly disconnects from the system and triggers a blue screen.', 'ASSIGNED', '2026-12-02 09:15:00+03', '2026-12-02 09:50:00+03', NULL),
(7, 'SRV-2026-0007', 5, 8, 6, 9, 'Front glass cracked after drop and the lower touch area is unresponsive.', 'ASSIGNED', '2026-12-05 11:30:00+03', '2026-12-05 12:10:00+03', NULL),
(8, 'SRV-2026-0008', 3, 6, 7, 10, 'Fans spin for one second after pressing power button and system shuts off.', 'ASSIGNED', '2026-12-06 14:00:00+03', '2026-12-06 14:30:00+03', NULL),
(9, 'SRV-2026-0009', 2, 4, NULL, NULL, 'Tablet charging port is loose; cable only charges at a specific angle.', 'OPEN', '2026-12-08 17:05:00+03', NULL, NULL);

-- 4. QUOTES
INSERT INTO quotes (
    quote_id, request_id, prepared_by_technician_id, inspection_notes,
    amount, currency, estimated_days, status, created_at, decided_at
) VALUES
(1, 1, 8, 'Charging IC is faulty and battery health is at 22%; requires IC and battery replacement.', 4850.00, 'TRY', 3, 'ACCEPTED', '2026-11-20 14:00:00+03', '2026-11-20 16:30:00+03'),
(2, 2, 8, 'Original 14-inch OLED panel and hinge assembly require full replacement.', 16500.00, 'TRY', 5, 'REJECTED', '2026-11-25 15:30:00+03', '2026-11-26 10:00:00+03'),
(3, 3, 8, 'Heatsink is clogged and right cooling fan bearing failed; fan replacement and repaste needed.', 2400.00, 'TRY', 2, 'ACCEPTED', '2026-12-01 13:15:00+03', '2026-12-01 15:00:00+03'),
(4, 4, 8, 'Keyboard module and two power rails on motherboard require repair after liquid damage.', 5900.00, 'TRY', 4, 'PENDING', '2026-12-05 10:30:00+03', NULL),
(5, 6, 8, 'M.2 slot oxidation cleaning and replacement of failing 1 TB NVMe SSD.', 3750.00, 'TRY', 2, 'ACCEPTED', '2026-12-02 12:00:00+03', '2026-12-02 13:45:00+03'),
(6, 7, 9, 'Original AMOLED screen and digitizer assembly require full replacement.', 11200.00, 'TRY', 2, 'PENDING', '2026-12-06 09:45:00+03', NULL),
(7, 8, 10, 'Short circuit detected in 750W 80+ Gold power supply unit; PSU replacement required.', 4300.00, 'TRY', 1, 'PENDING', '2026-12-07 11:20:00+03', NULL);

-- 5. REPAIRS (Yalnizca ACCEPTED tekliflere bagli: Request 1, 3 ve 6)
INSERT INTO repairs (
    repair_id, request_id, quote_id, technician_id,
    work_notes, started_at, completed_at
) VALUES
(1, 1, 1, 8, 'Replaced charging IC and original battery; passed 4-hour charge/discharge test.', '2026-11-21 09:00:00+03', '2026-11-23 16:30:00+03'),
(2, 3, 3, 8, 'Removed faulty right fan, cleaned thermal block; stress testing in progress.', '2026-12-02 09:30:00+03', NULL),
(3, 6, 5, 8, 'Cleaned M.2 contacts, installed new 1 TB NVMe SSD, SMART health check passed.', '2026-12-03 10:00:00+03', '2026-12-04 17:15:00+03');

-- 6. SERVICE_REQUESTS DURUM GUNCELLEMELERI
UPDATE service_requests SET status = 'QUOTE_PENDING' WHERE request_id IN (4, 7, 8);
UPDATE service_requests SET status = 'REJECTED_CLOSED' WHERE request_id = 2;
UPDATE service_requests SET status = 'IN_REPAIR' WHERE request_id = 3;
UPDATE service_requests SET status = 'REPAIR_COMPLETED' WHERE request_id = 6;
UPDATE service_requests SET status = 'DELIVERED', delivered_at = '2026-11-24 14:20:00+03' WHERE request_id = 1;

-- IDENTITY sayaclarini mevcut en yuksek ID degerlerine esitle
SELECT setval(pg_get_serial_sequence('users', 'user_id'),               (SELECT MAX(user_id) FROM users));
SELECT setval(pg_get_serial_sequence('devices', 'device_id'),           (SELECT MAX(device_id) FROM devices));
SELECT setval(pg_get_serial_sequence('service_requests', 'request_id'), (SELECT MAX(request_id) FROM service_requests));
SELECT setval(pg_get_serial_sequence('quotes', 'quote_id'),             (SELECT MAX(quote_id) FROM quotes));
SELECT setval(pg_get_serial_sequence('repairs', 'repair_id'),           (SELECT MAX(repair_id) FROM repairs));

COMMIT;
