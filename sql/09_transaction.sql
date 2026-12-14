/* =========================================================
   09_transaction.sql  — Final, şablon soru 9 (10 puan)
   Sorumlu: Burak Nizam
   ---------------------------------------------------------
   ŞART: "Transaction nedir" açıklaması + çalışmamızdan bir transaction örneği.
   Öneri (uygulamadaki "Maç Sonucu Gir" sekmesiyle aynı mantık, uygulama/db.py -> mac_sonucu_gir):
     Maç 10'un skorunu ve finalin iki takımının SonSira değerini TEK transaction içinde yazmak.
     BEGIN TRY / BEGIN TRAN ... COMMIT; hata olursa BEGIN CATCH içinde ROLLBACK + hata mesajı.
   İki deneme göster:
     a) Hatalı: berabere skor (2-2) -> CK_Mac_Skor hata verir -> ROLLBACK -> önce/sonra SELECT aynı.
     b) Başarılı: 2-1 -> COMMIT -> skor ve SonSira birlikte değişmiş.
   Sonda veriyi eski hâline döndüren bir UPDATE de ekle (sunumda tekrar gösterebilmek için).
   ========================================================= */
USE EsporTurnuvaDB;
GO
-- 1) Başlangıç durumu
SELECT MacID, Asama, Takim1ID, Takim2ID, Skor1, Skor2 FROM Mac WHERE MacID = 10;
SELECT TurnuvaID, TakimID, SonSira FROM TurnuvaKatilim WHERE TurnuvaID = 8;
GO
-- 2) Hatalı deneme: berabere skor
BEGIN TRY
    BEGIN TRANSACTION;
        UPDATE TurnuvaKatilim SET SonSira = 1 WHERE TurnuvaID = 8 AND TakimID = 2;
        UPDATE TurnuvaKatilim SET SonSira = 2 WHERE TurnuvaID = 8 AND TakimID = 1;
        UPDATE Mac SET Skor1 = 2, Skor2 = 2 WHERE MacID = 10;
    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    SELECT ERROR_NUMBER() AS HataNo, ERROR_MESSAGE() AS HataMesaji;
END CATCH;
SELECT MacID, Asama, Takim1ID, Takim2ID, Skor1, Skor2 FROM Mac WHERE MacID = 10;
SELECT TurnuvaID, TakimID, SonSira FROM TurnuvaKatilim WHERE TurnuvaID = 8;
GO

-- 3) Başarılı deneme:
BEGIN TRY
    BEGIN TRANSACTION;
        UPDATE TurnuvaKatilim SET SonSira = 1 WHERE TurnuvaID = 8 AND TakimID = 2;
        UPDATE TurnuvaKatilim SET SonSira = 2 WHERE TurnuvaID = 8 AND TakimID = 1;
        UPDATE Mac SET Skor1 = 3, Skor2 = 2 WHERE MacID = 10;
    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    SELECT ERROR_NUMBER() AS HataNo, ERROR_MESSAGE() AS HataMesaji;
END CATCH;
SELECT MacID, Asama, Takim1ID, Takim2ID, Skor1, Skor2 FROM Mac WHERE MacID = 10;
SELECT TurnuvaID, TakimID, SonSira FROM TurnuvaKatilim WHERE TurnuvaID = 8;
GO
-- 4) Geri alma
UPDATE Mac SET Skor1 = NULL, Skor2 = NULL WHERE MacID = 10;
UPDATE TurnuvaKatilim SET SonSira = NULL WHERE TurnuvaID = 8;
GO

