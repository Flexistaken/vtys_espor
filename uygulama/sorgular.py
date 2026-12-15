"""Uygulamanın "Raporlar" sekmesinde çalıştırılan ileri sorgular.

Mustafa Deniz: sql/07_ileri_sorgular.sql'deki 5 sorguyu buraya ekle.
Anahtar: sekmede görünecek kısa başlık, değer: SQL metni (07 dosyasındakiyle birebir aynı).
Şart: en az 3 tablo JOIN + aggregate (COUNT/SUM/AVG/MIN/MAX) + GROUP BY (mümkünse HAVING).
"""

RAPORLAR = {
    "Örnek: Oyuncu KDA sıralaması (en az 1 maç)": """
SELECT o.Nick, t.KisaAd AS Takim, COUNT(*) AS MacSayisi,
       SUM(i.Oldurme) AS Oldurme, SUM(i.Olum) AS Olum, SUM(i.Asist) AS Asist,
       CAST((SUM(i.Oldurme) + SUM(i.Asist)) * 1.0 / NULLIF(SUM(i.Olum), 0) AS DECIMAL(5,2)) AS KDA
FROM dbo.MacIstatistik i
JOIN dbo.Oyuncu o ON o.OyuncuID = i.OyuncuID
JOIN dbo.Takim t  ON t.TakimID  = o.TakimID
GROUP BY o.Nick, t.KisaAd
HAVING COUNT(*) >= 1
ORDER BY KDA DESC;
""",
    "Q1. En az 3 takımın katıldığı turnuvalar ve takım başına düşen ödül": """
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
""",
    "Q2. En az 2 maç kazanmış takımlar (kazanan skordan bulunur)": """
SELECT t.TakimAdi, o.OyunAdi, COUNT(m.MacID) AS Galibiyet
FROM dbo.Takim t
JOIN dbo.Mac m      ON (m.Takim1ID = t.TakimID AND m.Skor1 > m.Skor2)
                    OR (m.Takim2ID = t.TakimID AND m.Skor2 > m.Skor1)
JOIN dbo.Turnuva tu ON tu.TurnuvaID = m.TurnuvaID
JOIN dbo.Oyun o     ON o.OyunID     = tu.OyunID
GROUP BY t.TakimAdi, o.OyunAdi
HAVING COUNT(m.MacID) >= 2
ORDER BY Galibiyet DESC, t.TakimAdi;
""",
    "Q3. Öldürmesi ölümünden fazla olan takımların istatistikleri": """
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
""",
    "Q4. Oyun bazında oynanan maç sayısı, ilk ve son maç tarihi": """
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
""",
    "Q5. Aktif koçların takımlarının turnuva sayısı ve en iyi derecesi": """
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
""",
}
