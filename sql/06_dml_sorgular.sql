/* =========================================================
   06_dml_sorgular.sql  (Ödev 3 - Soru 2: M10-M18)
   SELECT (WHERE, ORDER BY, DISTINCT, JOIN, GROUP BY), UPDATE ve DELETE.
   M1-M9 (her tabloya INSERT) 02_seed.sql içindedir.
   Önkoşul: 01 -> 05 -> 02 sırasıyla çalıştırılmış olmalı.
   UPDATE/DELETE verileri değiştirir; ilk hâline dönmek için 02_seed.sql yeniden çalıştırılır.
   ========================================================= */
USE EsporTurnuvaDB;
GO

-- [M10] SELECT + WHERE + ORDER BY: Türkiye'deki takımlar, kuruluş yılına göre
SELECT TakimAdi, KisaAd, KurulusYili
FROM dbo.Takim
WHERE Ulke = N'Türkiye'
ORDER BY KurulusYili;
GO

-- [M11] SELECT DISTINCT: oyuncuların geldiği ülkeler (tekrarsız)
SELECT DISTINCT Ulke
FROM dbo.Oyuncu
ORDER BY Ulke;
GO

-- [M12] SELECT + JOIN + WHERE + ORDER BY: oynanmış maçların sonuçları
SELECT m.MacID, tr.TurnuvaAdi, m.Asama, t1.KisaAd AS Takim1,
       m.Skor1, m.Skor2, t2.KisaAd AS Takim2,
       CASE WHEN m.Skor1 > m.Skor2 THEN t1.KisaAd ELSE t2.KisaAd END AS Kazanan
FROM dbo.Mac m
JOIN dbo.Turnuva tr ON tr.TurnuvaID = m.TurnuvaID
JOIN dbo.Takim t1 ON t1.TakimID = m.Takim1ID
JOIN dbo.Takim t2 ON t2.TakimID = m.Takim2ID
WHERE m.Skor1 IS NOT NULL
ORDER BY m.MacTarihi;
GO

-- [M13] SELECT + GROUP BY + ORDER BY: oyuncu performans sıralaması (KDA)
SELECT o.Nick, t.KisaAd AS Takim, SUM(i.Oldurme) AS Oldurme,
       SUM(i.Olum) AS Olum, SUM(i.Asist) AS Asist,
       CAST((SUM(i.Oldurme) + SUM(i.Asist)) * 1.0 / SUM(i.Olum) AS DECIMAL(5,2)) AS KDA
FROM dbo.MacIstatistik i
JOIN dbo.Oyuncu o ON o.OyuncuID = i.OyuncuID
JOIN dbo.Takim t ON t.TakimID = o.TakimID
GROUP BY o.Nick, t.KisaAd
ORDER BY KDA DESC;
GO

-- [M14] UPDATE: planlanmış Maç 10'un bir gün ertelenmesi
SELECT MacID, MacTarihi, Asama FROM dbo.Mac WHERE MacID = 10;
UPDATE dbo.Mac SET MacTarihi = '2026-12-08T20:00:00' WHERE MacID = 10;
SELECT MacID, MacTarihi, Asama FROM dbo.Mac WHERE MacID = 10;
GO

-- [M15] UPDATE: Turnuva 8'in ödül havuzunun %10 artırılması
SELECT TurnuvaID, TurnuvaAdi, OdulHavuzu FROM dbo.Turnuva WHERE TurnuvaID = 8;
UPDATE dbo.Turnuva SET OdulHavuzu = OdulHavuzu * 1.10 WHERE TurnuvaID = 8;
SELECT TurnuvaID, TurnuvaAdi, OdulHavuzu FROM dbo.Turnuva WHERE TurnuvaID = 8;
GO

-- [M16] UPDATE: D11'de eklenen WebSitesi sütununun doldurulması
UPDATE dbo.Takim SET WebSitesi = N'https://bosphoruswolves.example' WHERE TakimID = 1;
UPDATE dbo.Takim SET WebSitesi = N'https://kapadokyaesports.example' WHERE TakimID = 2;
SELECT TakimID, TakimAdi, WebSitesi FROM dbo.Takim WHERE Ulke = N'Türkiye';
GO

-- [M17] DELETE: sona ermiş koçluk görevlerinin silinmesi
SELECT * FROM dbo.TakimKoc WHERE BitisTarihi IS NOT NULL;
DELETE FROM dbo.TakimKoc WHERE BitisTarihi IS NOT NULL;
SELECT COUNT(*) AS KalanGorev, SUM(CASE WHEN BitisTarihi IS NOT NULL THEN 1 ELSE 0 END) AS BitmisGorev
FROM dbo.TakimKoc;
GO

-- [M18] DELETE: takımı ve maç istatistiği olmayan serbest oyuncunun silinmesi
SELECT OyuncuID, Nick, TakimID FROM dbo.Oyuncu WHERE TakimID IS NULL;
DELETE FROM dbo.Oyuncu
WHERE TakimID IS NULL
  AND OyuncuID NOT IN (SELECT OyuncuID FROM dbo.MacIstatistik);
SELECT COUNT(*) AS OyuncuSayisi FROM dbo.Oyuncu;
GO
