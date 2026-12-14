/* =========================================================
   01_schema.sql
   E-spor Turnuva Yönetim Sistemi - nihai (normalleştirilmiş) şema
   9 tablo: Oyun, Takim, Oyuncu, Koc, TakimKoc,
            Turnuva, TurnuvaKatilim, Mac, MacIstatistik
   Tekrar çalıştırılabilir: tablolar FK sırasının tersine silinip
   yeniden oluşturulur (içindeki veriler de silinir).
   ========================================================= */
USE EsporTurnuvaDB;
GO
SET NOCOUNT ON;
GO

/* ---------- 1) Eski tabloları sil (önce FK ile başka tabloya bağlı olanlar) ---------- */
DROP TABLE IF EXISTS dbo.MacIstatistik;
DROP TABLE IF EXISTS dbo.Mac;
DROP TABLE IF EXISTS dbo.TurnuvaKatilim;
DROP TABLE IF EXISTS dbo.Turnuva;
DROP TABLE IF EXISTS dbo.TakimKoc;
DROP TABLE IF EXISTS dbo.Koc;
DROP TABLE IF EXISTS dbo.Oyuncu;
DROP TABLE IF EXISTS dbo.Takim;
DROP TABLE IF EXISTS dbo.Oyun;
GO

/* ---------- 2) Oyun: turnuvaların, oyuncuların ve koçların bağlı olduğu oyun ---------- */
CREATE TABLE dbo.Oyun (
    OyunID              INT IDENTITY(1,1) NOT NULL,
    OyunAdi             NVARCHAR(50)      NOT NULL,
    Gelistirici         NVARCHAR(50)      NOT NULL,
    Tur                 NVARCHAR(20)      NOT NULL,
    TakimBasinaOyuncu   TINYINT           NOT NULL,
    CONSTRAINT PK_Oyun PRIMARY KEY (OyunID),
    CONSTRAINT UQ_Oyun_OyunAdi UNIQUE (OyunAdi),
    CONSTRAINT CK_Oyun_Tur CHECK (Tur IN (N'MOBA', N'FPS', N'Battle Royale', N'Spor', N'Strateji')),
    CONSTRAINT CK_Oyun_TakimBasinaOyuncu CHECK (TakimBasinaOyuncu BETWEEN 1 AND 10)
);
GO

/* ---------- 3) Takim: e-spor organizasyonu ---------- */
CREATE TABLE dbo.Takim (
    TakimID      INT IDENTITY(1,1) NOT NULL,
    TakimAdi     NVARCHAR(50)      NOT NULL,
    KisaAd       NVARCHAR(5)       NOT NULL,
    Ulke         NVARCHAR(40)      NOT NULL,
    KurulusYili  SMALLINT          NOT NULL,
    CONSTRAINT PK_Takim PRIMARY KEY (TakimID),
    CONSTRAINT UQ_Takim_TakimAdi UNIQUE (TakimAdi),
    CONSTRAINT UQ_Takim_KisaAd UNIQUE (KisaAd),
    CONSTRAINT CK_Takim_KurulusYili CHECK (KurulusYili >= 1990 AND KurulusYili <= YEAR(GETDATE()))
);
GO

/* ---------- 4) Oyuncu: profesyonel oyuncu (takımsız/serbest olabilir) ---------- */
CREATE TABLE dbo.Oyuncu (
    OyuncuID     INT IDENTITY(1,1) NOT NULL,
    Nick         NVARCHAR(30)      NOT NULL,
    Ad           NVARCHAR(40)      NOT NULL,
    Soyad        NVARCHAR(40)      NOT NULL,
    Ulke         NVARCHAR(40)      NOT NULL,
    DogumTarihi  DATE              NOT NULL,
    Rol          NVARCHAR(20)      NOT NULL,
    TakimID      INT               NULL,      -- NULL = serbest oyuncu
    OyunID       INT               NOT NULL,  -- oyuncunun branşı
    CONSTRAINT PK_Oyuncu PRIMARY KEY (OyuncuID),
    CONSTRAINT UQ_Oyuncu_Nick UNIQUE (Nick),
    CONSTRAINT FK_Oyuncu_Takim FOREIGN KEY (TakimID) REFERENCES dbo.Takim (TakimID),
    CONSTRAINT FK_Oyuncu_Oyun  FOREIGN KEY (OyunID)  REFERENCES dbo.Oyun (OyunID),
    CONSTRAINT CK_Oyuncu_Yas CHECK (DogumTarihi <= DATEADD(YEAR, -16, CAST(GETDATE() AS DATE)))
);
GO

/* ---------- 5) Koc: her koç tek bir oyunda uzmandır (BCNF örneği 5'in sonucu) ---------- */
CREATE TABLE dbo.Koc (
    KocID   INT IDENTITY(1,1) NOT NULL,
    Ad      NVARCHAR(40)      NOT NULL,
    Soyad   NVARCHAR(40)      NOT NULL,
    Ulke    NVARCHAR(40)      NOT NULL,
    OyunID  INT               NOT NULL,   -- KocID -> OyunID
    CONSTRAINT PK_Koc PRIMARY KEY (KocID),
    CONSTRAINT FK_Koc_Oyun FOREIGN KEY (OyunID) REFERENCES dbo.Oyun (OyunID)
);
GO

/* ---------- 6) TakimKoc: takım-koç M:N ilişkisi (geçmiş görevler dahil) ----------
   Not: BCNF ayrıştırmasında {TakimID, OyunID} -> KocID bağımlılığı korunamaz;
   "bir takımın bir oyunda tek aktif koçu" kuralı anahtarla değil, uygulama/trigger ile sağlanır. */
CREATE TABLE dbo.TakimKoc (
    TakimID          INT  NOT NULL,
    KocID            INT  NOT NULL,
    BaslangicTarihi  DATE NOT NULL CONSTRAINT DF_TakimKoc_BaslangicTarihi DEFAULT (CAST(GETDATE() AS DATE)),
    BitisTarihi      DATE NULL,           -- NULL = görev devam ediyor
    CONSTRAINT PK_TakimKoc PRIMARY KEY (TakimID, KocID),
    CONSTRAINT FK_TakimKoc_Takim FOREIGN KEY (TakimID) REFERENCES dbo.Takim (TakimID),
    CONSTRAINT FK_TakimKoc_Koc   FOREIGN KEY (KocID)   REFERENCES dbo.Koc (KocID),
    CONSTRAINT CK_TakimKoc_Tarih CHECK (BitisTarihi IS NULL OR BitisTarihi >= BaslangicTarihi)
);
GO

/* ---------- 7) Turnuva: tek bir oyunda düzenlenen turnuva ---------- */
CREATE TABLE dbo.Turnuva (
    TurnuvaID        INT IDENTITY(1,1) NOT NULL,
    TurnuvaAdi       NVARCHAR(80)      NOT NULL,
    OyunID           INT               NOT NULL,
    BaslangicTarihi  DATE              NOT NULL,
    BitisTarihi      DATE              NOT NULL,
    Sehir            NVARCHAR(40)      NOT NULL,
    OdulHavuzu       DECIMAL(12,2)     NOT NULL CONSTRAINT DF_Turnuva_OdulHavuzu DEFAULT (0),   -- USD
    CONSTRAINT PK_Turnuva PRIMARY KEY (TurnuvaID),
    CONSTRAINT UQ_Turnuva_TurnuvaAdi UNIQUE (TurnuvaAdi),
    CONSTRAINT FK_Turnuva_Oyun FOREIGN KEY (OyunID) REFERENCES dbo.Oyun (OyunID),
    CONSTRAINT CK_Turnuva_Tarih CHECK (BitisTarihi >= BaslangicTarihi),
    CONSTRAINT CK_Turnuva_Odul CHECK (OdulHavuzu >= 0)
);
GO

/* ---------- 8) TurnuvaKatilim: turnuva-takım M:N ilişkisi ---------- */
CREATE TABLE dbo.TurnuvaKatilim (
    TurnuvaID    INT     NOT NULL,
    TakimID      INT     NOT NULL,
    Seed         TINYINT NOT NULL,
    KayitTarihi  DATE    NOT NULL CONSTRAINT DF_TurnuvaKatilim_KayitTarihi DEFAULT (CAST(GETDATE() AS DATE)),
    SonSira      TINYINT NULL,           -- turnuva bitmediyse NULL
    CONSTRAINT PK_TurnuvaKatilim PRIMARY KEY (TurnuvaID, TakimID),
    CONSTRAINT FK_TurnuvaKatilim_Turnuva FOREIGN KEY (TurnuvaID) REFERENCES dbo.Turnuva (TurnuvaID),
    CONSTRAINT FK_TurnuvaKatilim_Takim   FOREIGN KEY (TakimID)   REFERENCES dbo.Takim (TakimID),
    CONSTRAINT UQ_TurnuvaKatilim_Seed UNIQUE (TurnuvaID, Seed),
    CONSTRAINT CK_TurnuvaKatilim_Seed CHECK (Seed >= 1),
    CONSTRAINT CK_TurnuvaKatilim_SonSira CHECK (SonSira IS NULL OR SonSira >= 1)
);
GO

/* ---------- 9) Mac: turnuvadaki iki takım arasındaki seri ----------
   Takımlar TurnuvaKatilim'e bileşik FK ile bağlı: turnuvaya kayıtlı olmayan takım maça yazılamaz.
   Kazanan ayrı sütunda tutulmaz; Skor1/Skor2'den türetilir (türetilmiş sütun 3NF'i bozardı). */
CREATE TABLE dbo.Mac (
    MacID      INT IDENTITY(1,1) NOT NULL,
    TurnuvaID  INT               NOT NULL,
    Takim1ID   INT               NOT NULL,
    Takim2ID   INT               NOT NULL,
    MacTarihi  DATETIME2(0)      NOT NULL,
    Asama      NVARCHAR(20)      NOT NULL,
    Skor1      TINYINT           NULL,    -- oynanmamış maçta NULL
    Skor2      TINYINT           NULL,
    CONSTRAINT PK_Mac PRIMARY KEY (MacID),
    CONSTRAINT FK_Mac_Turnuva FOREIGN KEY (TurnuvaID) REFERENCES dbo.Turnuva (TurnuvaID),
    CONSTRAINT FK_Mac_Takim1 FOREIGN KEY (TurnuvaID, Takim1ID) REFERENCES dbo.TurnuvaKatilim (TurnuvaID, TakimID),
    CONSTRAINT FK_Mac_Takim2 FOREIGN KEY (TurnuvaID, Takim2ID) REFERENCES dbo.TurnuvaKatilim (TurnuvaID, TakimID),
    CONSTRAINT CK_Mac_FarkliTakim CHECK (Takim1ID <> Takim2ID),
    CONSTRAINT CK_Mac_Asama CHECK (Asama IN (N'Grup', N'Çeyrek Final', N'Yarı Final', N'Final')),
    CONSTRAINT CK_Mac_Skor CHECK (
        (Skor1 IS NULL AND Skor2 IS NULL) OR
        (Skor1 IS NOT NULL AND Skor2 IS NOT NULL AND Skor1 <> Skor2)
    )
);
GO

/* ---------- 10) MacIstatistik: oyuncunun bir maçtaki performansı (Mac-Oyuncu M:N) ---------- */
CREATE TABLE dbo.MacIstatistik (
    MacID     INT      NOT NULL,
    OyuncuID  INT      NOT NULL,
    Oldurme   SMALLINT NOT NULL CONSTRAINT DF_MacIstatistik_Oldurme DEFAULT (0),   -- kill
    Olum      SMALLINT NOT NULL CONSTRAINT DF_MacIstatistik_Olum    DEFAULT (0),   -- death
    Asist     SMALLINT NOT NULL CONSTRAINT DF_MacIstatistik_Asist   DEFAULT (0),   -- assist
    Hasar     INT      NOT NULL CONSTRAINT DF_MacIstatistik_Hasar   DEFAULT (0),
    CONSTRAINT PK_MacIstatistik PRIMARY KEY (MacID, OyuncuID),
    CONSTRAINT FK_MacIstatistik_Mac    FOREIGN KEY (MacID)    REFERENCES dbo.Mac (MacID),
    CONSTRAINT FK_MacIstatistik_Oyuncu FOREIGN KEY (OyuncuID) REFERENCES dbo.Oyuncu (OyuncuID),
    CONSTRAINT CK_MacIstatistik_Degerler CHECK (Oldurme >= 0 AND Olum >= 0 AND Asist >= 0 AND Hasar >= 0)
);
GO

PRINT N'01_schema.sql: 9 tablo oluşturuldu.';
GO
