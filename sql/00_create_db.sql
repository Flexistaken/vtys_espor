/* =========================================================
   00_create_db.sql
   E-spor Turnuva Yönetim Sistemi - veritabanı oluşturma
   Çalıştırma: sqlcmd -S ".\SQLEXPRESS" -E -C -b -f 65001 -i sql\00_create_db.sql
   Veritabanı yoksa oluşturur, varsa dokunmaz (veri kaybı olmaz).
   ========================================================= */
USE master;
GO

IF DB_ID(N'EsporTurnuvaDB') IS NULL
BEGIN
    CREATE DATABASE EsporTurnuvaDB COLLATE Turkish_CI_AS;
    PRINT N'EsporTurnuvaDB oluşturuldu.';
END
ELSE
    PRINT N'EsporTurnuvaDB zaten var, atlandı.';
GO
