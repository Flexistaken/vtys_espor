/* =========================================================
   02_seed.sql
   E-spor Turnuva Yönetim Sistemi - örnek veri
   Oyun adları ve geliştiriciler gerçek; takım, oyuncu, koç ve
   turnuva adları KURGUSALDIR.
   Tekrar çalıştırılabilir: önce tüm veriler FK sırasının tersine
   silinir, sonra sabit ID'lerle yeniden eklenir.
   ========================================================= */
USE EsporTurnuvaDB;
GO
SET NOCOUNT ON;
GO

/* ---------- Temizlik (çocuk tablolardan ebeveyne doğru) ---------- */
DELETE FROM dbo.MacIstatistik;
DELETE FROM dbo.Mac;
DELETE FROM dbo.TurnuvaKatilim;
DELETE FROM dbo.Turnuva;
DELETE FROM dbo.TakimKoc;
DELETE FROM dbo.Koc;
DELETE FROM dbo.Oyuncu;
DELETE FROM dbo.Takim;
DELETE FROM dbo.Oyun;
GO

/* ---------- Oyun (8) ----------
   Yalnızca ilk 3 oyunda turnuva var; diğerleri Norm4 (3NF) örneğindeki
   ekleme anomalisini göstermek için: turnuvası olmayan oyun da kaydedilebiliyor. */
SET IDENTITY_INSERT dbo.Oyun ON;
INSERT INTO dbo.Oyun (OyunID, OyunAdi, Gelistirici, Tur, TakimBasinaOyuncu) VALUES
 (1, N'Valorant',              N'Riot Games',             N'FPS',           5),
 (2, N'League of Legends',     N'Riot Games',             N'MOBA',          5),
 (3, N'Counter-Strike 2',      N'Valve',                  N'FPS',           5),
 (4, N'Dota 2',                N'Valve',                  N'MOBA',          5),
 (5, N'Rocket League',         N'Psyonix',                N'Spor',          3),
 (6, N'Overwatch 2',           N'Blizzard Entertainment', N'FPS',           5),
 (7, N'Rainbow Six Siege',     N'Ubisoft',                N'FPS',           5),
 (8, N'PUBG: Battlegrounds',   N'Krafton',                N'Battle Royale', 4);
SET IDENTITY_INSERT dbo.Oyun OFF;
GO

/* ---------- Takim (10) ---------- */
SET IDENTITY_INSERT dbo.Takim ON;
INSERT INTO dbo.Takim (TakimID, TakimAdi, KisaAd, Ulke, KurulusYili) VALUES
 (1,  N'Bosphorus Wolves',   N'BSW', N'Türkiye',    2017),
 (2,  N'Kapadokya Esports',  N'KPD', N'Türkiye',    2019),
 (3,  N'Anadolu Kartalları', N'AKR', N'Türkiye',    2015),
 (4,  N'Ege Fırtınası',      N'EGF', N'Türkiye',    2020),
 (5,  N'Nordic Frost',       N'NFR', N'İsveç',      2014),
 (6,  N'Iron Lynx',          N'IRL', N'Almanya',    2016),
 (7,  N'Crimson Dynasty',    N'CDY', N'Güney Kore', 2013),
 (8,  N'Aurora Vanguard',    N'AVG', N'ABD',        2018),
 (9,  N'Silver Nomads',      N'SNM', N'Brezilya',   2019),
 (10, N'Baltic Storm',       N'BLS', N'Polonya',    2017);
SET IDENTITY_INSERT dbo.Takim OFF;
GO

/* ---------- Oyuncu (15) ----------
   15 numaralı oyuncu serbest (TakimID NULL). */
SET IDENTITY_INSERT dbo.Oyuncu ON;
INSERT INTO dbo.Oyuncu (OyuncuID, Nick, Ad, Soyad, Ulke, DogumTarihi, Rol, TakimID, OyunID) VALUES
 (1,  N'Ruzgar',    N'Kerem',   N'Yıldız',    N'Türkiye',    '2002-04-12', N'Duelist',    1,    1),
 (2,  N'Golge',     N'Mert',    N'Kaya',      N'Türkiye',    '2001-09-03', N'Controller', 1,    1),
 (3,  N'Falke',     N'Lukas',   N'Becker',    N'Almanya',    '2000-01-22', N'Initiator',  1,    1),
 (4,  N'Frostbyte', N'Erik',    N'Lindqvist', N'İsveç',      '1999-11-30', N'Duelist',    5,    1),
 (5,  N'Nordlys',   N'Oskar',   N'Nilsson',   N'İsveç',      '2003-02-14', N'Sentinel',   5,    1),
 (6,  N'Yamac',     N'Emir',    N'Şahin',     N'Türkiye',    '2004-06-18', N'Duelist',    2,    1),
 (7,  N'Kartal',    N'Barış',   N'Öztürk',    N'Türkiye',    '2001-03-27', N'Mid',        3,    2),
 (8,  N'Pusula',    N'Can',     N'Arslan',    N'Türkiye',    '2002-12-05', N'ADC',        3,    2),
 (9,  N'Haneul',    N'Jin-woo', N'Park',      N'Güney Kore', '2000-07-09', N'Mid',        7,    2),
 (10, N'Byeol',     N'Seo-yeon',N'Kim',       N'Güney Kore', '2003-05-21', N'Support',    7,    2),
 (11, N'Ironside',  N'Jake',    N'Morrison',  N'ABD',        '2001-08-15', N'Top',        8,    2),
 (12, N'Tucano',    N'Rafael',  N'Souza',     N'Brezilya',   '2000-10-02', N'AWPer',      9,    3),
 (13, N'Faisca',    N'Lucas',   N'Pereira',   N'Brezilya',   '2002-03-11', N'Rifler',     9,    3),
 (14, N'Wilk',      N'Tomasz',  N'Nowak',     N'Polonya',    '1999-12-19', N'IGL',        10,   3),
 (15, N'Serseri',   N'Onur',    N'Çelik',     N'Türkiye',    '2005-01-30', N'Duelist',    NULL, 1);
SET IDENTITY_INSERT dbo.Oyuncu OFF;
GO

/* ---------- Koc (10) ----------
   10 numaralı koç (Dota 2) hiçbir takımla çalışmıyor: BCNF sonrası bu kayıt eklenebiliyor. */
SET IDENTITY_INSERT dbo.Koc ON;
INSERT INTO dbo.Koc (KocID, Ad, Soyad, Ulke, OyunID) VALUES
 (1,  N'Hakan',   N'Yalçın',    N'Türkiye',    1),
 (2,  N'Sven',    N'Åberg',     N'İsveç',      1),
 (3,  N'Selin',   N'Ateş',      N'Türkiye',    2),
 (4,  N'Dong-hyun', N'Lee',     N'Güney Kore', 2),
 (5,  N'Matteo',  N'Ferraro',   N'İtalya',     2),
 (6,  N'João',    N'Martins',   N'Brezilya',   3),
 (7,  N'Piotr',   N'Kowalczyk', N'Polonya',    3),
 (8,  N'Daniel',  N'Weber',     N'Almanya',    1),
 (9,  N'Murat',   N'Erdem',     N'Türkiye',    3),
 (10, N'Anna',    N'Svensson',  N'İsveç',      4);
SET IDENTITY_INSERT dbo.Koc OFF;
GO

/* ---------- TakimKoc (12) ----------
   Koç 3 (Selin, LoL) ve Koç 6 (João, CS2) aynı anda iki takımla çalışıyor (danışman koç).
   Koç 8 (Daniel) BSW'den ayrılıp KPD'ye geçmiş (BitisTarihi dolu). */
INSERT INTO dbo.TakimKoc (TakimID, KocID, BaslangicTarihi, BitisTarihi) VALUES
 (1,  1, '2024-01-10', NULL),
 (1,  8, '2022-06-01', '2023-12-31'),
 (2,  8, '2024-02-15', NULL),
 (5,  2, '2023-03-01', NULL),
 (3,  3, '2024-11-01', NULL),
 (4,  3, '2023-01-01', NULL),
 (7,  4, '2021-12-01', NULL),
 (8,  5, '2025-01-05', NULL),
 (6,  6, '2023-09-01', NULL),
 (9,  6, '2022-01-10', NULL),
 (10, 7, '2023-05-20', NULL),
 (4,  9, '2025-03-01', NULL);
GO

/* ---------- Turnuva (8) ---------- */
SET IDENTITY_INSERT dbo.Turnuva ON;
INSERT INTO dbo.Turnuva (TurnuvaID, TurnuvaAdi, OyunID, BaslangicTarihi, BitisTarihi, Sehir, OdulHavuzu) VALUES
 (1, N'Boğaziçi Valorant Kupası 2026',      1, '2026-03-10', '2026-03-15', N'İstanbul',  250000.00),
 (2, N'Nordic Valorant Invitational 2026',  1, '2026-05-04', '2026-05-08', N'Stockholm', 150000.00),
 (3, N'Anadolu LoL Şampiyonası 2026',       2, '2026-04-01', '2026-04-12', N'Ankara',    300000.00),
 (4, N'Rift Berlin Open 2026',              2, '2026-06-15', '2026-06-21', N'Berlin',    200000.00),
 (5, N'Ege CS2 Open 2026',                  3, '2026-07-20', '2026-07-26', N'İzmir',     120000.00),
 (6, N'Baltic CS2 Cup 2026',                3, '2026-08-10', '2026-08-14', N'Varşova',   180000.00),
 (7, N'Seoul Spring Clash 2026',            2, '2026-02-20', '2026-03-01', N'Seul',      400000.00),
 (8, N'Kapadokya Valorant Challenge 2026',  1, '2026-12-05', '2026-12-08', N'Nevşehir',   90000.00);
SET IDENTITY_INSERT dbo.Turnuva OFF;
GO

/* ---------- TurnuvaKatilim (15) ----------
   Turnuva 8 henüz oynanmadı: SonSira NULL. */
INSERT INTO dbo.TurnuvaKatilim (TurnuvaID, TakimID, Seed, KayitTarihi, SonSira) VALUES
 (1, 1,  1, '2026-02-01', 1),
 (1, 5,  2, '2026-02-03', 2),
 (1, 2,  3, '2026-02-05', 3),
 (1, 6,  4, '2026-02-07', 3),
 (2, 5,  1, '2026-04-01', 1),
 (2, 1,  2, '2026-04-02', 2),
 (3, 3,  1, '2026-03-01', 2),
 (3, 7,  2, '2026-03-02', 1),
 (3, 8,  3, '2026-03-04', 3),
 (3, 4,  4, '2026-03-05', 3),
 (5, 9,  1, '2026-06-20', 1),
 (5, 10, 2, '2026-06-22', 2),
 (5, 6,  3, '2026-06-25', 3),
 (8, 2,  1, '2026-11-01', NULL),
 (8, 1,  2, '2026-11-03', NULL);
GO

/* ---------- Mac (10) ----------
   Skorlar seride kazanılan harita/oyun sayısıdır. Maç 10 planlandı, skor NULL. */
SET IDENTITY_INSERT dbo.Mac ON;
INSERT INTO dbo.Mac (MacID, TurnuvaID, Takim1ID, Takim2ID, MacTarihi, Asama, Skor1, Skor2) VALUES
 (1,  1, 1,  6,  '2026-03-13 15:00', N'Yarı Final', 2,    0),
 (2,  1, 5,  2,  '2026-03-13 18:00', N'Yarı Final', 2,    1),
 (3,  1, 1,  5,  '2026-03-15 19:00', N'Final',      3,    2),
 (4,  2, 5,  1,  '2026-05-08 20:00', N'Final',      3,    1),
 (5,  3, 3,  4,  '2026-04-09 16:00', N'Yarı Final', 2,    0),
 (6,  3, 7,  8,  '2026-04-10 16:00', N'Yarı Final', 2,    1),
 (7,  3, 3,  7,  '2026-04-12 19:00', N'Final',      1,    3),
 (8,  5, 10, 6,  '2026-07-24 14:00', N'Yarı Final', 2,    1),
 (9,  5, 9,  10, '2026-07-26 18:00', N'Final',      2,    0),
 (10, 8, 2,  1,  '2026-12-07 18:00', N'Final',      NULL, NULL);
SET IDENTITY_INSERT dbo.Mac OFF;
GO

/* ---------- MacIstatistik (15) ----------
   Seri toplamları. Maç 3'te 5 oyuncu var: Norm3 (2NF) örneğinde MacTarihi 5 kez tekrar eder. */
INSERT INTO dbo.MacIstatistik (MacID, OyuncuID, Oldurme, Olum, Asist, Hasar) VALUES
 (2, 4,  55, 41, 12, 10210),
 (2, 5,  38, 44, 20,  7430),
 (2, 6,  47, 49,  9,  8890),
 (3, 1,  92, 71, 24, 16540),
 (3, 2,  68, 70, 41, 12880),
 (3, 3,  75, 66, 38, 13920),
 (3, 4,  88, 79, 19, 15870),
 (3, 5,  61, 74, 27, 11230),
 (7, 7,  14,  9, 21, 78450),
 (7, 8,  18, 11, 15, 91200),
 (7, 9,  22,  6, 28, 98760),
 (7, 10,  3, 10, 45, 21340),
 (9, 12, 41, 28,  6,  4120),
 (9, 13, 37, 31,  9,  3870),
 (9, 14, 33, 38, 11,  3510);
GO

PRINT N'02_seed.sql: örnek veriler eklendi.';
GO
