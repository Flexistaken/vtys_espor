/* =========================================================
   05_ddl_alter_drop.sql  (Ödev 3 - Soru 1: D11-D14)
   ALTER ile tablo yapısını değiştirme, TRUNCATE ve DROP örnekleri.
   01_schema.sql'den hemen sonra, 02_seed.sql'den önce BİR KEZ çalıştırılır
   (01_schema.sql tabloları yeniden kurduğu için tekrar çalıştırmadan önce 01 çalıştırılmalı).
   ========================================================= */
USE EsporTurnuvaDB;
GO

-- [D11] ALTER: Takim tablosuna yeni sütun ekleme
ALTER TABLE dbo.Takim ADD WebSitesi NVARCHAR(100) NULL;
GO

-- [D12] ALTER: veri tipi değiştirme (Sehir 40 -> 60 karakter)
ALTER TABLE dbo.Turnuva ALTER COLUMN Sehir NVARCHAR(60) NOT NULL;
GO

-- [D13] ALTER: CHECK ve DEFAULT kısıtı ekleme
ALTER TABLE dbo.Takim ADD CONSTRAINT CK_Takim_WebSitesi
    CHECK (WebSitesi IS NULL OR WebSitesi LIKE N'https://%');
ALTER TABLE dbo.Oyuncu ADD CONSTRAINT DF_Oyuncu_Rol
    DEFAULT (N'Belirsiz') FOR Rol;
GO

-- [D14] TRUNCATE ve DROP: geçici başvuru tablosu
CREATE TABLE dbo.GeciciBasvuru (
    BasvuruID      INT IDENTITY(1,1) CONSTRAINT PK_GeciciBasvuru PRIMARY KEY,
    TakimAdi       NVARCHAR(50) NOT NULL,
    BasvuruTarihi  DATE NOT NULL
        CONSTRAINT DF_GeciciBasvuru_BasvuruTarihi DEFAULT (CAST(GETDATE() AS DATE))
);
INSERT INTO dbo.GeciciBasvuru (TakimAdi) VALUES (N'Phoenix Rising'), (N'Karadeniz Kurtları');
SELECT COUNT(*) AS TruncateOncesi FROM dbo.GeciciBasvuru;
TRUNCATE TABLE dbo.GeciciBasvuru;
SELECT COUNT(*) AS TruncateSonrasi FROM dbo.GeciciBasvuru;
DROP TABLE dbo.GeciciBasvuru;
SELECT OBJECT_ID(N'dbo.GeciciBasvuru') AS DropSonrasiNesne;
GO
