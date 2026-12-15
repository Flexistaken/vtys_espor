/* =========================================================
   07_ileri_sorgular.sql  — Final, şablon soru 8 (10 puan)
   Sorumlu: Mustafa Deniz Çam
   ---------------------------------------------------------
   ŞART (hocanın şablonu): 5 sorgu, HER BİRİ:
     - en az ÜÇ tabloyu JOIN ile birleştirir,
     - aggregate fonksiyon içerir (COUNT, SUM, AVG, MIN, MAX),
     - GROUP BY içerir; mümkün olanlarda HAVING de olsun (en az 2 sorguda öneririz).
   Raporda her sorgu için: amaç, SQL kodu, sonuç açıklaması, SSMS ekran görüntüsü.
   Sunumda bu sorgular SSMS'te canlı gösterilecek ve açıklanacak.
   ---------------------------------------------------------
   Kurallar: her sorgunun üstüne "-- Q1: kısa açıklama" satırı; tablo/sütun adları şemadakiyle birebir.
   Bitince her sorguyu uygulama/sorgular.py içindeki RAPORLAR sözlüğüne de ekle (Raporlar sekmesi).
   Örnek veri: 00 -> 01 -> 05 -> 02 -> 03 sırasıyla kurulmuş temiz veritabanı.
   ========================================================= */
USE EsporTurnuvaDB;
GO

-- Q1: En az 3 takımın katıldığı turnuvalar ve takım başına düşen ödül
SELECT tu.TurnuvaAdi, o.OyunAdi,
       COUNT(tk.TakimID) AS TakimSayisi,
       tu.OdulHavuzu,
       CAST(tu.OdulHavuzu / COUNT(tk.TakimID) AS DECIMAL(12,2)) AS TakimBasinaOdul
FROM dbo.Turnuva tu
JOIN dbo.Oyun o            ON o.OyunID     = tu.OyunID
JOIN dbo.TurnuvaKatilim tk ON tk.TurnuvaID = tu.TurnuvaID
GROUP BY tu.TurnuvaAdi, o.OyunAdi, tu.OdulHavuzu
HAVING COUNT(tk.TakimID) >= 3
ORDER BY TakimSayisi DESC, tu.OdulHavuzu DESC;
GO

-- Q2: En az 2 maç kazanmış takımlar (kazanan skordan bulunur)
SELECT t.TakimAdi, o.OyunAdi, COUNT(m.MacID) AS Galibiyet
FROM dbo.Takim t
JOIN dbo.Mac m      ON (m.Takim1ID = t.TakimID AND m.Skor1 > m.Skor2)
                    OR (m.Takim2ID = t.TakimID AND m.Skor2 > m.Skor1)
JOIN dbo.Turnuva tu ON tu.TurnuvaID = m.TurnuvaID
JOIN dbo.Oyun o     ON o.OyunID     = tu.OyunID
GROUP BY t.TakimAdi, o.OyunAdi
HAVING COUNT(m.MacID) >= 2
ORDER BY Galibiyet DESC, t.TakimAdi;
GO

-- Q3: Öldürmesi ölümünden fazla olan takımların istatistikleri
SELECT t.TakimAdi,
       COUNT(DISTINCT o.OyuncuID) AS OyuncuSayisi,
       SUM(i.Oldurme) AS ToplamOldurme,
       SUM(i.Olum)    AS ToplamOlum,
       AVG(i.Hasar)   AS OrtalamaHasar
FROM dbo.Takim t
JOIN dbo.Oyuncu o        ON o.TakimID  = t.TakimID
JOIN dbo.MacIstatistik i ON i.OyuncuID = o.OyuncuID
GROUP BY t.TakimAdi
HAVING SUM(i.Oldurme) > SUM(i.Olum)
ORDER BY ToplamOldurme DESC;
GO

-- Q4: Oyun bazında oynanan maç sayısı, ilk ve son maç tarihi
SELECT o.OyunAdi,
       COUNT(m.MacID)        AS OynananMac,
       MIN(m.MacTarihi)      AS IlkMac,
       MAX(m.MacTarihi)      AS SonMac,
       SUM(m.Skor1 + m.Skor2) AS ToplamHarita
FROM dbo.Oyun o
JOIN dbo.Turnuva tu ON tu.OyunID   = o.OyunID
JOIN dbo.Mac m      ON m.TurnuvaID = tu.TurnuvaID
WHERE m.Skor1 IS NOT NULL
GROUP BY o.OyunAdi
ORDER BY OynananMac DESC;
GO

-- Q5: Aktif koçların takımlarının turnuva sayısı ve en iyi derecesi
SELECT k.Ad + N' ' + k.Soyad AS Koc, t.TakimAdi,
       COUNT(tk.TurnuvaID) AS TurnuvaSayisi,
       MIN(tk.SonSira)     AS EnIyiDerece
FROM dbo.Koc k
JOIN dbo.TakimKoc tko      ON tko.KocID  = k.KocID
JOIN dbo.Takim t           ON t.TakimID  = tko.TakimID
JOIN dbo.TurnuvaKatilim tk ON tk.TakimID = t.TakimID
WHERE tko.BitisTarihi IS NULL
GROUP BY k.Ad, k.Soyad, t.TakimAdi
ORDER BY EnIyiDerece, TurnuvaSayisi DESC, t.TakimAdi;
GO
