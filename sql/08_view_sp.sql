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


-- 2) Saklı yordam: sp_TurnuvayaTakimKaydet

