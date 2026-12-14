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
}
