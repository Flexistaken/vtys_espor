/* =========================================================
   04_ekran_sorgulari.sql
   SSMS ekran görüntüleri için sorgular. Her blok ayrı çalıştırılır
   (bloğu seç + F5). Köşeli parantezdeki ad = kaydedilecek PNG dosyası.
   Anomali gösterimleri BEGIN TRAN ... ROLLBACK içinde: veri değişmez.
   Liste ve açıklamalar: rapor/ekran_goruntusu_listesi.md
   ========================================================= */
USE EsporTurnuvaDB;
GO

/* ===================== BÖLÜM 3: ÖRNEK VERİ ===================== */

-- [01_Oyun.png]
SELECT * FROM dbo.Oyun ORDER BY OyunID;

-- [02_Takim.png]
SELECT * FROM dbo.Takim ORDER BY TakimID;

-- [03_Oyuncu.png]
SELECT * FROM dbo.Oyuncu ORDER BY OyuncuID;

-- [04_Koc.png]
SELECT * FROM dbo.Koc ORDER BY KocID;

-- [05_TakimKoc.png]
SELECT * FROM dbo.TakimKoc ORDER BY TakimID, KocID;

-- [06_Turnuva.png]
SELECT * FROM dbo.Turnuva ORDER BY TurnuvaID;

-- [07_TurnuvaKatilim.png]
SELECT * FROM dbo.TurnuvaKatilim ORDER BY TurnuvaID, Seed;

-- [08_Mac.png]
SELECT * FROM dbo.Mac ORDER BY MacID;

-- [09_MacIstatistik.png]
SELECT * FROM dbo.MacIstatistik ORDER BY MacID, OyuncuID;


/* ===================== BÖLÜM 4: NORMALİZASYON ===================== */

/* ---------- Örnek 1 (1NF) ---------- */
-- [10_Norm1_Once.png]
SELECT * FROM dbo.Norm1_Once ORDER BY TakimID;

-- [11_Norm1_Anomali.png]  (rapordaki görüntüde yorum satırı kısaltılmıştır) Golge'nin BSW'den KPD'ye transferi: iki satırdaki liste yeniden yazılır
BEGIN TRAN;
UPDATE dbo.Norm1_Once SET Oyuncular = N'Ruzgar, Falke' WHERE TakimID = 1;
UPDATE dbo.Norm1_Once SET Oyuncular = N'Yamac, Golge' WHERE TakimID = 2;
SELECT * FROM dbo.Norm1_Once WHERE TakimID IN (1, 2);
ROLLBACK;

-- [12_Norm1_Ara.png]  1NF sağlandı ama TakimAdi/Ulke tekrar ediyor, Ege Fırtınası (oyuncusuz) kayboldu
SELECT * FROM dbo.Norm1_Ara ORDER BY TakimID, OyuncuNick;

-- [13_Norm1_Sonra.png]
SELECT * FROM dbo.Norm1_Takim  ORDER BY TakimID;
SELECT * FROM dbo.Norm1_Oyuncu ORDER BY TakimID, OyuncuNick;

/* ---------- Örnek 2 (2NF) ---------- */
-- [14_Norm2_Once.png]
SELECT * FROM dbo.Norm2_Once ORDER BY TurnuvaID, TakimID;

-- [15_Norm2_Anomali.png]  Güncelleme anomalisi: ödül tek satırda değişirse aynı turnuvanın iki farklı ödülü olur
BEGIN TRAN;
UPDATE dbo.Norm2_Once SET OdulHavuzu = 300000.00
  WHERE TurnuvaID = 1 AND TakimID = 1;
SELECT TurnuvaID, TakimID, TurnuvaAdi, OdulHavuzu, TakimAdi
  FROM dbo.Norm2_Once WHERE TurnuvaID = 1;
ROLLBACK;

-- [16a_Norm2_Sonra.png]  Rift Berlin Open (TurnuvaID 4) takımsız olarak eklenebildi
SELECT * FROM dbo.Norm2_Turnuva        ORDER BY TurnuvaID;
SELECT * FROM dbo.Norm2_Takim          ORDER BY TakimID;
-- [16b_Norm2_Sonra.png]
SELECT * FROM dbo.Norm2_TurnuvaKatilim ORDER BY TurnuvaID, TakimID;

/* ---------- Örnek 3 (2NF) ---------- */
-- [17_Norm3_Once.png]
SELECT * FROM dbo.Norm3_Once ORDER BY MacID, OyuncuID;

-- [18_Norm3_Anomali.png]  Silme anomalisi: Maç 2'nin istatistikleri silinince maçın tarihi/aşaması da kaybolur
BEGIN TRAN;
DELETE FROM dbo.Norm3_Once WHERE MacID = 2;
SELECT DISTINCT MacID, MacTarihi, Asama
  FROM dbo.Norm3_Once ORDER BY MacID;
ROLLBACK;

-- [19a_Norm3_Sonra.png]  Maç 10 (istatistiksiz, planlanmış) eklenebildi
SELECT * FROM dbo.Norm3_Mac           ORDER BY MacID;
SELECT * FROM dbo.Norm3_Oyuncu        ORDER BY OyuncuID;
-- [19b_Norm3_Sonra.png]
SELECT * FROM dbo.Norm3_MacIstatistik ORDER BY MacID, OyuncuID;

/* ---------- Örnek 4 (3NF) ---------- */
-- [20_Norm4_Once.png]
SELECT * FROM dbo.Norm4_Once ORDER BY TurnuvaID;

-- [21_Norm4_Anomali.png]  Ekleme anomalisi: turnuvası olmayan oyun eklenemez (hata Messages sekmesinde)
INSERT INTO dbo.Norm4_Once (TurnuvaID, TurnuvaAdi, Sehir, OyunID, OyunAdi, Gelistirici, Tur)
VALUES (NULL, NULL, NULL, 4, N'Dota 2', N'Valve', N'MOBA');

-- [22_Norm4_Sonra.png]  Dota 2 turnuvasız olarak eklenebildi
SELECT * FROM dbo.Norm4_Oyun    ORDER BY OyunID;
SELECT * FROM dbo.Norm4_Turnuva ORDER BY TurnuvaID;

/* ---------- Örnek 5 (BCNF) ---------- */
-- [23_Norm5_Once.png]
SELECT * FROM dbo.Norm5_Once ORDER BY KocID, TakimID;

-- [24_Norm5_Anomali.png]  Güncelleme anomalisi: Koç 6'nın oyunu tek satırda değişirse KocID -> OyunID bozulur
BEGIN TRAN;
UPDATE dbo.Norm5_Once SET OyunID = 1 WHERE TakimID = 6 AND KocID = 6;
SELECT * FROM dbo.Norm5_Once WHERE KocID = 6;
ROLLBACK;

-- [25_Norm5_Sonra.png]  Koç 10 (takımsız, Dota 2) eklenebildi
SELECT * FROM dbo.Norm5_Koc      ORDER BY KocID;
SELECT * FROM dbo.Norm5_TakimKoc ORDER BY KocID, TakimID;


/* ===================== BÖLÜM 5: SONUÇ ===================== */
-- [26_KayipsizBirlestirme.png]  03_normalizasyon.sql'in sonundaki kontrol sorgusu (her satırda 0, 0)
--   (o bloğu 03_normalizasyon.sql içinden seçip çalıştırın)
