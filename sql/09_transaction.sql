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

