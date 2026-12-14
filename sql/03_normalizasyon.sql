/* =========================================================
   03_normalizasyon.sql
   E-spor Turnuva Yönetim Sistemi - 5 normalizasyon örneği
   Her örnek: NormN_Once (normalleştirilmemiş, tekrar/anomali içeren)
              -> ayrıştırılmış NormN_... tabloları (PK/FK ile)
   Ayrıştırılmış tablolar Once tablosundan projeksiyonla (SELECT DISTINCT)
   türetilir; en sonda kayıpsız birleştirme kontrolü yapılır.
   Bu tablolar ana şemadan bağımsızdır (ana tablolara FK yok).
   Önkoşul: 01_schema.sql ve 02_seed.sql çalıştırılmış olmalı.
   ========================================================= */
USE EsporTurnuvaDB;
GO
SET NOCOUNT ON;
GO

/* ---------- Temizlik (FK sırasının tersi) ---------- */
DROP TABLE IF EXISTS dbo.Norm1_Oyuncu, dbo.Norm1_Takim, dbo.Norm1_Ara, dbo.Norm1_Once;
DROP TABLE IF EXISTS dbo.Norm2_TurnuvaKatilim, dbo.Norm2_Turnuva, dbo.Norm2_Takim, dbo.Norm2_Once;
DROP TABLE IF EXISTS dbo.Norm3_MacIstatistik, dbo.Norm3_Mac, dbo.Norm3_Oyuncu, dbo.Norm3_Once;
DROP TABLE IF EXISTS dbo.Norm4_Turnuva, dbo.Norm4_Oyun, dbo.Norm4_Once;
DROP TABLE IF EXISTS dbo.Norm5_TakimKoc, dbo.Norm5_Koc, dbo.Norm5_Once;
GO


/* =========================================================
   ÖRNEK 1 — 1NF İHLALİ (çok değerli sütun)
   Norm1_Once(TakimID, TakimAdi, Ulke, Oyuncular)   PK: TakimID
   Sorun: Oyuncular sütunu atomik değil ('Ruzgar, Golge, Falke').
   FD'ler: TakimID -> TakimAdi, Ulke, Oyuncular (Oyuncular bir değer kümesi)
   İhlal: 1NF (her hücrede tek, atomik değer olmalı)
   Anomali:
     - Güncelleme: tek oyuncunun nick'i değişince metin parçalanıp yeniden yazılmalı.
     - Silme: bir oyuncuyu çıkarmak için string düzenlemesi gerekir; oyuncu bazında FK/UNIQUE konamaz.
     - Sorgu: "Golge hangi takımda?" sorusu LIKE ile aranır, hatalı eşleşmeye açıktır.
   Adım 1 (1NF): liste satırlara açılır -> Norm1_Ara(OyuncuNick, TakimID, TakimAdi, Ulke)
     FD'ler: OyuncuNick -> TakimID ;  TakimID -> TakimAdi, Ulke
     Aday anahtar: OyuncuNick. 1NF sağlanır ama
     OyuncuNick -> TakimID -> TakimAdi geçişli bağımlılığı 3NF'i ihlal eder:
     takım adı her oyuncu satırında tekrar eder; oyuncusu olmayan takım (Ege Fırtınası) saklanamaz.
   Adım 2: Norm1_Takim(TakimID PK, TakimAdi, Ulke) + Norm1_Oyuncu(OyuncuNick PK, TakimID FK)
   ========================================================= */
CREATE TABLE dbo.Norm1_Once (
    TakimID     INT           NOT NULL,
    TakimAdi    NVARCHAR(50)  NOT NULL,
    Ulke        NVARCHAR(40)  NOT NULL,
    Oyuncular   NVARCHAR(200) NULL,
    CONSTRAINT PK_Norm1_Once PRIMARY KEY (TakimID)
);
INSERT INTO dbo.Norm1_Once (TakimID, TakimAdi, Ulke, Oyuncular) VALUES
 (1,  N'Bosphorus Wolves',   N'Türkiye',    N'Ruzgar, Golge, Falke'),
 (2,  N'Kapadokya Esports',  N'Türkiye',    N'Yamac'),
 (3,  N'Anadolu Kartalları', N'Türkiye',    N'Kartal, Pusula'),
 (4,  N'Ege Fırtınası',      N'Türkiye',    NULL),
 (5,  N'Nordic Frost',       N'İsveç',      N'Frostbyte, Nordlys'),
 (7,  N'Crimson Dynasty',    N'Güney Kore', N'Haneul, Byeol'),
 (8,  N'Aurora Vanguard',    N'ABD',        N'Ironside'),
 (9,  N'Silver Nomads',      N'Brezilya',   N'Tucano, Faisca'),
 (10, N'Baltic Storm',       N'Polonya',    N'Wilk');
GO

-- Adım 1: 1NF (her satırda tek oyuncu)
CREATE TABLE dbo.Norm1_Ara (
    OyuncuNick  NVARCHAR(30) NOT NULL,
    TakimID     INT          NOT NULL,
    TakimAdi    NVARCHAR(50) NOT NULL,
    Ulke        NVARCHAR(40) NOT NULL,
    CONSTRAINT PK_Norm1_Ara PRIMARY KEY (OyuncuNick)
);
INSERT INTO dbo.Norm1_Ara (OyuncuNick, TakimID, TakimAdi, Ulke)
SELECT TRIM(s.value), o.TakimID, o.TakimAdi, o.Ulke
FROM dbo.Norm1_Once AS o
CROSS APPLY STRING_SPLIT(o.Oyuncular, N',') AS s;
GO

-- Adım 2: 3NF/BCNF
CREATE TABLE dbo.Norm1_Takim (
    TakimID   INT          NOT NULL,
    TakimAdi  NVARCHAR(50) NOT NULL,
    Ulke      NVARCHAR(40) NOT NULL,
    CONSTRAINT PK_Norm1_Takim PRIMARY KEY (TakimID)
);
CREATE TABLE dbo.Norm1_Oyuncu (
    OyuncuNick  NVARCHAR(30) NOT NULL,
    TakimID     INT          NOT NULL,
    CONSTRAINT PK_Norm1_Oyuncu PRIMARY KEY (OyuncuNick),
    CONSTRAINT FK_Norm1_Oyuncu_Takim FOREIGN KEY (TakimID) REFERENCES dbo.Norm1_Takim (TakimID)
);
INSERT INTO dbo.Norm1_Takim (TakimID, TakimAdi, Ulke)
SELECT TakimID, TakimAdi, Ulke FROM dbo.Norm1_Once;          -- oyuncusuz takım (4) de korunur
INSERT INTO dbo.Norm1_Oyuncu (OyuncuNick, TakimID)
SELECT OyuncuNick, TakimID FROM dbo.Norm1_Ara;
GO


/* =========================================================
   ÖRNEK 2 — 2NF İHLALİ (kısmi bağımlılık)
   Norm2_Once(TurnuvaID, TakimID, TurnuvaAdi, OdulHavuzu, TakimAdi, Seed, KayitTarihi)
   PK: (TurnuvaID, TakimID)
   FD'ler:
     TurnuvaID -> TurnuvaAdi, OdulHavuzu          (kısmi: anahtarın bir parçasına bağlı)
     TakimID   -> TakimAdi                        (kısmi)
     (TurnuvaID, TakimID) -> Seed, KayitTarihi    (tam bağımlılık)
   İhlal: 2NF (anahtar olmayan nitelikler bileşik anahtarın bir kısmına bağlı)
   Anomali:
     - Güncelleme: 'Boğaziçi Valorant Kupası 2026' ve ödül havuzu 4 satırda tekrar eder;
       ödül değişince 4 satır birden güncellenmeli, biri unutulursa tutarsızlık.
       'Bosphorus Wolves' adı 3 satırda tekrar eder.
     - Ekleme: henüz takımı olmayan turnuva (ör. Rift Berlin Open) eklenemez, TakimID NULL olamaz.
     - Silme: bir turnuvanın son katılımı silinirse turnuvanın adı ve ödülü de kaybolur.
   Ayrıştırma: Norm2_Turnuva(TurnuvaID PK, TurnuvaAdi, OdulHavuzu)
               Norm2_Takim(TakimID PK, TakimAdi)
               Norm2_TurnuvaKatilim(TurnuvaID, TakimID PK; ikisi de FK, Seed, KayitTarihi)
   ========================================================= */
CREATE TABLE dbo.Norm2_Once (
    TurnuvaID    INT           NOT NULL,
    TakimID      INT           NOT NULL,
    TurnuvaAdi   NVARCHAR(80)  NOT NULL,
    OdulHavuzu   DECIMAL(12,2) NOT NULL,
    TakimAdi     NVARCHAR(50)  NOT NULL,
    Seed         TINYINT       NOT NULL,
    KayitTarihi  DATE          NOT NULL,
    CONSTRAINT PK_Norm2_Once PRIMARY KEY (TurnuvaID, TakimID)
);
INSERT INTO dbo.Norm2_Once (TurnuvaID, TakimID, TurnuvaAdi, OdulHavuzu, TakimAdi, Seed, KayitTarihi)
SELECT k.TurnuvaID, k.TakimID, tr.TurnuvaAdi, tr.OdulHavuzu, tk.TakimAdi, k.Seed, k.KayitTarihi
FROM dbo.TurnuvaKatilim AS k
JOIN dbo.Turnuva AS tr ON tr.TurnuvaID = k.TurnuvaID
JOIN dbo.Takim   AS tk ON tk.TakimID   = k.TakimID;
GO

CREATE TABLE dbo.Norm2_Turnuva (
    TurnuvaID   INT           NOT NULL,
    TurnuvaAdi  NVARCHAR(80)  NOT NULL,
    OdulHavuzu  DECIMAL(12,2) NOT NULL,
    CONSTRAINT PK_Norm2_Turnuva PRIMARY KEY (TurnuvaID)
);
CREATE TABLE dbo.Norm2_Takim (
    TakimID   INT          NOT NULL,
    TakimAdi  NVARCHAR(50) NOT NULL,
    CONSTRAINT PK_Norm2_Takim PRIMARY KEY (TakimID)
);
CREATE TABLE dbo.Norm2_TurnuvaKatilim (
    TurnuvaID    INT     NOT NULL,
    TakimID      INT     NOT NULL,
    Seed         TINYINT NOT NULL,
    KayitTarihi  DATE    NOT NULL,
    CONSTRAINT PK_Norm2_TurnuvaKatilim PRIMARY KEY (TurnuvaID, TakimID),
    CONSTRAINT FK_Norm2_TurnuvaKatilim_Turnuva FOREIGN KEY (TurnuvaID) REFERENCES dbo.Norm2_Turnuva (TurnuvaID),
    CONSTRAINT FK_Norm2_TurnuvaKatilim_Takim   FOREIGN KEY (TakimID)   REFERENCES dbo.Norm2_Takim (TakimID)
);
INSERT INTO dbo.Norm2_Turnuva (TurnuvaID, TurnuvaAdi, OdulHavuzu)
SELECT DISTINCT TurnuvaID, TurnuvaAdi, OdulHavuzu FROM dbo.Norm2_Once;
INSERT INTO dbo.Norm2_Takim (TakimID, TakimAdi)
SELECT DISTINCT TakimID, TakimAdi FROM dbo.Norm2_Once;
INSERT INTO dbo.Norm2_TurnuvaKatilim (TurnuvaID, TakimID, Seed, KayitTarihi)
SELECT TurnuvaID, TakimID, Seed, KayitTarihi FROM dbo.Norm2_Once;
-- Ekleme anomalisi çözüldü: takımı olmayan turnuva artık eklenebilir
INSERT INTO dbo.Norm2_Turnuva (TurnuvaID, TurnuvaAdi, OdulHavuzu)
VALUES (4, N'Rift Berlin Open 2026', 200000.00);
GO


/* =========================================================
   ÖRNEK 3 — 2NF İHLALİ (maç istatistiği)
   Norm3_Once(MacID, OyuncuID, MacTarihi, Asama, Nick, Oldurme, Olum, Asist)
   PK: (MacID, OyuncuID)
   FD'ler:
     MacID    -> MacTarihi, Asama                   (kısmi)
     OyuncuID -> Nick                               (kısmi)
     (MacID, OyuncuID) -> Oldurme, Olum, Asist      (tam)
   İhlal: 2NF
   Anomali:
     - Güncelleme: Maç 3 ertelenirse MacTarihi 5 satırda değiştirilmeli; eksik güncelleme
       aynı maç için iki farklı tarih üretir. Nick değişikliği oyuncunun tüm satırlarına yayılmalı.
     - Ekleme: istatistiği girilmemiş (planlanmış) maç kaydedilemez.
     - Silme: bir maçın istatistikleri silinince maçın tarihi ve aşaması da kaybolur.
   Ayrıştırma: Norm3_Mac(MacID PK, MacTarihi, Asama)
               Norm3_Oyuncu(OyuncuID PK, Nick)
               Norm3_MacIstatistik(MacID, OyuncuID PK; ikisi de FK, Oldurme, Olum, Asist)
   ========================================================= */
CREATE TABLE dbo.Norm3_Once (
    MacID      INT          NOT NULL,
    OyuncuID   INT          NOT NULL,
    MacTarihi  DATETIME2(0) NOT NULL,
    Asama      NVARCHAR(20) NOT NULL,
    Nick       NVARCHAR(30) NOT NULL,
    Oldurme    SMALLINT     NOT NULL,
    Olum       SMALLINT     NOT NULL,
    Asist      SMALLINT     NOT NULL,
    CONSTRAINT PK_Norm3_Once PRIMARY KEY (MacID, OyuncuID)
);
INSERT INTO dbo.Norm3_Once (MacID, OyuncuID, MacTarihi, Asama, Nick, Oldurme, Olum, Asist)
SELECT i.MacID, i.OyuncuID, m.MacTarihi, m.Asama, o.Nick, i.Oldurme, i.Olum, i.Asist
FROM dbo.MacIstatistik AS i
JOIN dbo.Mac    AS m ON m.MacID    = i.MacID
JOIN dbo.Oyuncu AS o ON o.OyuncuID = i.OyuncuID;
GO

CREATE TABLE dbo.Norm3_Mac (
    MacID      INT          NOT NULL,
    MacTarihi  DATETIME2(0) NOT NULL,
    Asama      NVARCHAR(20) NOT NULL,
    CONSTRAINT PK_Norm3_Mac PRIMARY KEY (MacID)
);
CREATE TABLE dbo.Norm3_Oyuncu (
    OyuncuID  INT          NOT NULL,
    Nick      NVARCHAR(30) NOT NULL,
    CONSTRAINT PK_Norm3_Oyuncu PRIMARY KEY (OyuncuID)
);
CREATE TABLE dbo.Norm3_MacIstatistik (
    MacID     INT      NOT NULL,
    OyuncuID  INT      NOT NULL,
    Oldurme   SMALLINT NOT NULL,
    Olum      SMALLINT NOT NULL,
    Asist     SMALLINT NOT NULL,
    CONSTRAINT PK_Norm3_MacIstatistik PRIMARY KEY (MacID, OyuncuID),
    CONSTRAINT FK_Norm3_MacIstatistik_Mac    FOREIGN KEY (MacID)    REFERENCES dbo.Norm3_Mac (MacID),
    CONSTRAINT FK_Norm3_MacIstatistik_Oyuncu FOREIGN KEY (OyuncuID) REFERENCES dbo.Norm3_Oyuncu (OyuncuID)
);
INSERT INTO dbo.Norm3_Mac (MacID, MacTarihi, Asama)
SELECT DISTINCT MacID, MacTarihi, Asama FROM dbo.Norm3_Once;
INSERT INTO dbo.Norm3_Oyuncu (OyuncuID, Nick)
SELECT DISTINCT OyuncuID, Nick FROM dbo.Norm3_Once;
INSERT INTO dbo.Norm3_MacIstatistik (MacID, OyuncuID, Oldurme, Olum, Asist)
SELECT MacID, OyuncuID, Oldurme, Olum, Asist FROM dbo.Norm3_Once;
-- Ekleme anomalisi çözüldü: istatistiği olmayan planlanmış maç eklenebilir
INSERT INTO dbo.Norm3_Mac (MacID, MacTarihi, Asama)
VALUES (10, '2026-12-07 18:00', N'Final');
GO


/* =========================================================
   ÖRNEK 4 — 3NF İHLALİ (geçişli bağımlılık)
   Norm4_Once(TurnuvaID, TurnuvaAdi, Sehir, OyunID, OyunAdi, Gelistirici, Tur)
   PK: TurnuvaID
   FD'ler:
     TurnuvaID -> TurnuvaAdi, Sehir, OyunID
     OyunID    -> OyunAdi, Gelistirici, Tur
     => TurnuvaID -> OyunID -> OyunAdi, Gelistirici, Tur   (geçişli)
   2NF sağlanır (anahtar tek sütun), 3NF ihlal edilir: anahtar olmayan OyunID,
   anahtar olmayan OyunAdi/Gelistirici/Tur'u belirliyor.
   Anomali:
     - Güncelleme: 'Riot Games' 6 satırda tekrar eder (Valorant 3 + LoL 3).
     - Ekleme: turnuvası olmayan oyun (Dota 2, Rocket League...) eklenemez.
     - Silme: Counter-Strike 2'nin iki turnuvası silinirse oyunun geliştirici bilgisi kaybolur.
   Ayrıştırma: Norm4_Oyun(OyunID PK, OyunAdi, Gelistirici, Tur)
               Norm4_Turnuva(TurnuvaID PK, TurnuvaAdi, Sehir, OyunID FK)
   ========================================================= */
CREATE TABLE dbo.Norm4_Once (
    TurnuvaID    INT          NOT NULL,
    TurnuvaAdi   NVARCHAR(80) NOT NULL,
    Sehir        NVARCHAR(40) NOT NULL,
    OyunID       INT          NOT NULL,
    OyunAdi      NVARCHAR(50) NOT NULL,
    Gelistirici  NVARCHAR(50) NOT NULL,
    Tur          NVARCHAR(20) NOT NULL,
    CONSTRAINT PK_Norm4_Once PRIMARY KEY (TurnuvaID)
);
INSERT INTO dbo.Norm4_Once (TurnuvaID, TurnuvaAdi, Sehir, OyunID, OyunAdi, Gelistirici, Tur)
SELECT t.TurnuvaID, t.TurnuvaAdi, t.Sehir, o.OyunID, o.OyunAdi, o.Gelistirici, o.Tur
FROM dbo.Turnuva AS t
JOIN dbo.Oyun    AS o ON o.OyunID = t.OyunID;
GO

CREATE TABLE dbo.Norm4_Oyun (
    OyunID       INT          NOT NULL,
    OyunAdi      NVARCHAR(50) NOT NULL,
    Gelistirici  NVARCHAR(50) NOT NULL,
    Tur          NVARCHAR(20) NOT NULL,
    CONSTRAINT PK_Norm4_Oyun PRIMARY KEY (OyunID)
);
CREATE TABLE dbo.Norm4_Turnuva (
    TurnuvaID   INT          NOT NULL,
    TurnuvaAdi  NVARCHAR(80) NOT NULL,
    Sehir       NVARCHAR(40) NOT NULL,
    OyunID      INT          NOT NULL,
    CONSTRAINT PK_Norm4_Turnuva PRIMARY KEY (TurnuvaID),
    CONSTRAINT FK_Norm4_Turnuva_Oyun FOREIGN KEY (OyunID) REFERENCES dbo.Norm4_Oyun (OyunID)
);
INSERT INTO dbo.Norm4_Oyun (OyunID, OyunAdi, Gelistirici, Tur)
SELECT DISTINCT OyunID, OyunAdi, Gelistirici, Tur FROM dbo.Norm4_Once;
INSERT INTO dbo.Norm4_Turnuva (TurnuvaID, TurnuvaAdi, Sehir, OyunID)
SELECT TurnuvaID, TurnuvaAdi, Sehir, OyunID FROM dbo.Norm4_Once;
-- Ekleme anomalisi çözüldü: turnuvası olmayan oyun eklenebilir
INSERT INTO dbo.Norm4_Oyun (OyunID, OyunAdi, Gelistirici, Tur)
VALUES (4, N'Dota 2', N'Valve', N'MOBA');
GO


/* =========================================================
   ÖRNEK 5 — BCNF İHLALİ (3NF'de ama BCNF'de değil)
   Norm5_Once(TakimID, OyunID, KocID)  — aktif koçluk görevleri
   İş kuralları: bir takımın bir oyunda tek aktif koçu vardır; her koç tek oyunda uzmandır.
   FD'ler:
     (TakimID, OyunID) -> KocID
     KocID -> OyunID
   Aday anahtarlar: (TakimID, OyunID) ve (TakimID, KocID)  -> tüm nitelikler asal (prime)
   3NF sağlanır: KocID -> OyunID'de sağ taraf (OyunID) asal nitelik.
   BCNF ihlal edilir: KocID süper anahtar değil ama OyunID'yi belirliyor.
   Anomali:
     - Güncelleme: Koç 3 (Selin, LoL) ve Koç 6 (João, CS2) ikişer satırda; koçun oyunu
       değişirse tüm satırları güncellenmeli.
     - Ekleme: takımı olmayan koçun (Koç 10, Dota 2) uzmanlık oyunu kaydedilemez (TakimID anahtarda).
     - Silme: Baltic Storm silinirse Koç 7'nin CS2 koçu olduğu bilgisi kaybolur.
   Ayrıştırma (KocID -> OyunID üzerinden): Norm5_Koc(KocID PK, OyunID)
                                          Norm5_TakimKoc(TakimID, KocID PK; KocID FK)
   Not: (TakimID, OyunID) -> KocID bağımlılığı ayrıştırmada korunamaz (dependency preservation kaybı);
        bu kural uygulama veya trigger ile denetlenmelidir.
   ========================================================= */
CREATE TABLE dbo.Norm5_Once (
    TakimID  INT NOT NULL,
    OyunID   INT NOT NULL,
    KocID    INT NOT NULL,
    CONSTRAINT PK_Norm5_Once PRIMARY KEY (TakimID, OyunID),
    CONSTRAINT UQ_Norm5_Once_TakimKoc UNIQUE (TakimID, KocID)
);
INSERT INTO dbo.Norm5_Once (TakimID, OyunID, KocID)
SELECT tk.TakimID, k.OyunID, tk.KocID
FROM dbo.TakimKoc AS tk
JOIN dbo.Koc      AS k ON k.KocID = tk.KocID
WHERE tk.BitisTarihi IS NULL;
GO

CREATE TABLE dbo.Norm5_Koc (
    KocID   INT NOT NULL,
    OyunID  INT NOT NULL,
    CONSTRAINT PK_Norm5_Koc PRIMARY KEY (KocID)
);
CREATE TABLE dbo.Norm5_TakimKoc (
    TakimID  INT NOT NULL,
    KocID    INT NOT NULL,
    CONSTRAINT PK_Norm5_TakimKoc PRIMARY KEY (TakimID, KocID),
    CONSTRAINT FK_Norm5_TakimKoc_Koc FOREIGN KEY (KocID) REFERENCES dbo.Norm5_Koc (KocID)
);
INSERT INTO dbo.Norm5_Koc (KocID, OyunID)
SELECT DISTINCT KocID, OyunID FROM dbo.Norm5_Once;
INSERT INTO dbo.Norm5_TakimKoc (TakimID, KocID)
SELECT TakimID, KocID FROM dbo.Norm5_Once;
-- Ekleme anomalisi çözüldü: takımı olmayan koç eklenebilir
INSERT INTO dbo.Norm5_Koc (KocID, OyunID) VALUES (10, 4);
GO


/* =========================================================
   KAYIPSIZ BİRLEŞTİRME KONTROLÜ
   Ayrıştırılmış tablolar JOIN ile birleştirilince "önce" tablosu aynen geri
   gelmeli: her iki yönde EXCEPT 0 satır döndürmeli.
   ========================================================= */
SELECT N'Norm1' AS Ornek,
  (SELECT COUNT(*) FROM (SELECT OyuncuNick, TakimID, TakimAdi, Ulke FROM dbo.Norm1_Ara
                         EXCEPT
                         SELECT o.OyuncuNick, t.TakimID, t.TakimAdi, t.Ulke
                         FROM dbo.Norm1_Oyuncu o JOIN dbo.Norm1_Takim t ON t.TakimID = o.TakimID) x) AS Eksik,
  (SELECT COUNT(*) FROM (SELECT o.OyuncuNick, t.TakimID, t.TakimAdi, t.Ulke
                         FROM dbo.Norm1_Oyuncu o JOIN dbo.Norm1_Takim t ON t.TakimID = o.TakimID
                         EXCEPT
                         SELECT OyuncuNick, TakimID, TakimAdi, Ulke FROM dbo.Norm1_Ara) x) AS Fazla
UNION ALL
SELECT N'Norm2',
  (SELECT COUNT(*) FROM (SELECT * FROM dbo.Norm2_Once
                         EXCEPT
                         SELECT k.TurnuvaID, k.TakimID, tr.TurnuvaAdi, tr.OdulHavuzu, tk.TakimAdi, k.Seed, k.KayitTarihi
                         FROM dbo.Norm2_TurnuvaKatilim k
                         JOIN dbo.Norm2_Turnuva tr ON tr.TurnuvaID = k.TurnuvaID
                         JOIN dbo.Norm2_Takim   tk ON tk.TakimID   = k.TakimID) x),
  (SELECT COUNT(*) FROM (SELECT k.TurnuvaID, k.TakimID, tr.TurnuvaAdi, tr.OdulHavuzu, tk.TakimAdi, k.Seed, k.KayitTarihi
                         FROM dbo.Norm2_TurnuvaKatilim k
                         JOIN dbo.Norm2_Turnuva tr ON tr.TurnuvaID = k.TurnuvaID
                         JOIN dbo.Norm2_Takim   tk ON tk.TakimID   = k.TakimID
                         EXCEPT
                         SELECT * FROM dbo.Norm2_Once) x)
UNION ALL
SELECT N'Norm3',
  (SELECT COUNT(*) FROM (SELECT * FROM dbo.Norm3_Once
                         EXCEPT
                         SELECT i.MacID, i.OyuncuID, m.MacTarihi, m.Asama, o.Nick, i.Oldurme, i.Olum, i.Asist
                         FROM dbo.Norm3_MacIstatistik i
                         JOIN dbo.Norm3_Mac    m ON m.MacID    = i.MacID
                         JOIN dbo.Norm3_Oyuncu o ON o.OyuncuID = i.OyuncuID) x),
  (SELECT COUNT(*) FROM (SELECT i.MacID, i.OyuncuID, m.MacTarihi, m.Asama, o.Nick, i.Oldurme, i.Olum, i.Asist
                         FROM dbo.Norm3_MacIstatistik i
                         JOIN dbo.Norm3_Mac    m ON m.MacID    = i.MacID
                         JOIN dbo.Norm3_Oyuncu o ON o.OyuncuID = i.OyuncuID
                         EXCEPT
                         SELECT * FROM dbo.Norm3_Once) x)
UNION ALL
SELECT N'Norm4',
  (SELECT COUNT(*) FROM (SELECT * FROM dbo.Norm4_Once
                         EXCEPT
                         SELECT t.TurnuvaID, t.TurnuvaAdi, t.Sehir, o.OyunID, o.OyunAdi, o.Gelistirici, o.Tur
                         FROM dbo.Norm4_Turnuva t JOIN dbo.Norm4_Oyun o ON o.OyunID = t.OyunID) x),
  (SELECT COUNT(*) FROM (SELECT t.TurnuvaID, t.TurnuvaAdi, t.Sehir, o.OyunID, o.OyunAdi, o.Gelistirici, o.Tur
                         FROM dbo.Norm4_Turnuva t JOIN dbo.Norm4_Oyun o ON o.OyunID = t.OyunID
                         EXCEPT
                         SELECT * FROM dbo.Norm4_Once) x)
UNION ALL
SELECT N'Norm5',
  (SELECT COUNT(*) FROM (SELECT * FROM dbo.Norm5_Once
                         EXCEPT
                         SELECT tk.TakimID, k.OyunID, tk.KocID
                         FROM dbo.Norm5_TakimKoc tk JOIN dbo.Norm5_Koc k ON k.KocID = tk.KocID) x),
  (SELECT COUNT(*) FROM (SELECT tk.TakimID, k.OyunID, tk.KocID
                         FROM dbo.Norm5_TakimKoc tk JOIN dbo.Norm5_Koc k ON k.KocID = tk.KocID
                         EXCEPT
                         SELECT * FROM dbo.Norm5_Once) x);
GO

PRINT N'03_normalizasyon.sql: 5 örnek oluşturuldu.';
GO
