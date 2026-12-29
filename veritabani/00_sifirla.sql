-- ============================================================================
-- 00_sifirla.sql : Veritabanini bosaltir (baslangic verisine donmek icin).
-- DBeaver: Alt+X. Ardindan sirayla 01_schema.sql ve 02_seed.sql calistirin.
-- GUVENLIK: Yalnizca 'repair_tracking_final' veritabaninda calisir; vize
-- veritabaninda (repair_tracking) calistirilirsa hicbir seyi silmeden durur.
-- ============================================================================
DO $$
BEGIN
    IF current_database() <> 'repair_tracking_final' THEN
        RAISE EXCEPTION 'Bu betik yalnizca repair_tracking_final icindir (bagli olunan: %).', current_database();
    END IF;
    DROP SCHEMA public CASCADE;
    CREATE SCHEMA public;
END
$$;
