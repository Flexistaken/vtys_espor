/* =========================================================
   08_view_sp.sql  — Final, şablon soru 10 (10 puan)
   Sorumlu: Taha Alp Aydin
   ---------------------------------------------------------
   ŞART: "View nedir" açıklaması + 1 view + 1 stored procedure; SQL kodu ve çıktısı (cevabı).
   Uygulama bu iki nesneyi KULLANIYOR; adlar ve parametreler aşağıdaki gibi olmalı:

   1) dbo.vw_MacSonuclari  (uygulamadaki "Maç Sonuçları" sekmesi)
      Sütunlar en az: MacID, TurnuvaAdi, Asama, MacTarihi, Takim1, Takim2, Skor1, Skor2, Kazanan
      (uygulama "WHERE TurnuvaAdi = ?" ve "ORDER BY MacTarihi" ile kullanıyor).
      Kazanan tabloda tutulmuyor; skorlardan CASE ile türetilir, skor NULL ise Kazanan NULL.

   2) dbo.sp_TurnuvayaTakimKaydet @TurnuvaID INT, @TakimID INT, @Seed TINYINT
      (uygulamadaki "Turnuvaya Takım Kaydı" sekmesi)
      - Turnuva ve takım var mı, takım zaten kayıtlı mı, seed o turnuvada boş mu kontrol eder;
      - sorun varsa THROW 50001.., N'anlaşılır mesaj', 1;  (uygulama bu mesajı kullanıcıya gösterir)
      - sorun yoksa TurnuvaKatilim'e ekler (KayitTarihi DEFAULT ile bugünün tarihi olur).

   Kurallar: CREATE OR ALTER kullan (dosya tekrar çalıştırılınca hata vermesin).
   Her nesneden sonra bir deneme: view için SELECT, SP için bir başarılı + bir reddedilen EXEC.
   Reddedilen denemeyi BEGIN TRAN ... ROLLBACK içine almana gerek yok; THROW zaten kayıt yapmaz.
   Başarılı EXEC'i örnek veriyi bozmamak için şu kayıtla yap: Turnuva 4 (Rift Berlin Open), Takım 3, Seed 1.
   ========================================================= */
USE EsporTurnuvaDB;
GO

-- 1) View: vw_MacSonuclari
CREATE OR ALTER VIEW dbo.vw_MacSonuclari
AS
SELECT m.MacID,
       tr.TurnuvaAdi,
       m.Asama,
       m.MacTarihi,
       t1.TakimAdi AS Takim1,
       t2.TakimAdi AS Takim2,
       m.Skor1,
       m.Skor2,
       CASE
           WHEN m.Skor1 > m.Skor2 THEN t1.TakimAdi
           WHEN m.Skor2 > m.Skor1 THEN t2.TakimAdi
       END AS Kazanan          -- skor NULL ise (oynanmamış maç) Kazanan da NULL
FROM dbo.Mac m
JOIN dbo.Turnuva tr ON tr.TurnuvaID = m.TurnuvaID
JOIN dbo.Takim t1   ON t1.TakimID = m.Takim1ID
JOIN dbo.Takim t2   ON t2.TakimID = m.Takim2ID;
GO

-- Deneme: view bir tablo gibi sorgulanır
SELECT * FROM dbo.vw_MacSonuclari ORDER BY MacTarihi;
GO

-- 2) Saklı yordam: sp_TurnuvayaTakimKaydet

CREATE OR ALTER PROCEDURE dbo.sp_TurnuvayaTakimKaydet
    @TurnuvaID INT,
    @TakimID   INT,
    @Seed      TINYINT
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (SELECT 1 FROM dbo.Turnuva WHERE TurnuvaID = @TurnuvaID)
        THROW 50001, N'Bu numarada bir turnuva bulunamadı.', 1;

    IF NOT EXISTS (SELECT 1 FROM dbo.Takim WHERE TakimID = @TakimID)
        THROW 50002, N'Bu numarada bir takım bulunamadı.', 1;

    IF EXISTS (SELECT 1 FROM dbo.TurnuvaKatilim
               WHERE TurnuvaID = @TurnuvaID AND TakimID = @TakimID)
        THROW 50003, N'Bu takım bu turnuvaya zaten kayıtlı.', 1;

    IF EXISTS (SELECT 1 FROM dbo.TurnuvaKatilim
               WHERE TurnuvaID = @TurnuvaID AND Seed = @Seed)
        THROW 50004, N'Bu seed bu turnuvada başka bir takıma verilmiş.', 1;

    -- Sorun yoksa kayıt; KayitTarihi DEFAULT ile bugünün tarihi olur
    INSERT INTO dbo.TurnuvaKatilim (TurnuvaID, TakimID, Seed)
    VALUES (@TurnuvaID, @TakimID, @Seed);
END;
GO

-- Deneme 1 (başarılı): Anadolu Kartalları, Rift Berlin Open'a seed 1 ile kaydedilir
EXEC dbo.sp_TurnuvayaTakimKaydet @TurnuvaID = 4, @TakimID = 3, @Seed = 1;
SELECT * FROM dbo.TurnuvaKatilim WHERE TurnuvaID = 4;
GO

-- Deneme 2 (reddedilen): Bosphorus Wolves, Turnuva 1'e zaten kayıtlı
EXEC dbo.sp_TurnuvayaTakimKaydet @TurnuvaID = 1, @TakimID = 1, @Seed = 5;
GO

-- Geri alma: dosya tekrar çalıştırılabilsin ve örnek veri değişmesin diye deneme kaydı silinir
DELETE FROM dbo.TurnuvaKatilim WHERE TurnuvaID = 4 AND TakimID = 3;
GO