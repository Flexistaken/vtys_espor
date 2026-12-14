# E-spor Turnuva Yönetim Sistemi — Masaüstü uygulaması

Python + Tkinter arayüzü; veritabanına **pyodbc** ile bağlanır ve bütün veri erişimini düz SQL sorgularıyla yapar (ORM yok).

## Gereksinimler
- SQL Server Express (`.\SQLEXPRESS`), Windows Authentication, `EsporTurnuvaDB` kurulu
  (betik sırası: `00 → 01 → 05 → 02 → 03`, ardından `07`, `08`, `09`)
- Python 3.13 ve ODBC Driver 18 for SQL Server
- `python -m pip install -r requirements.txt`

## Çalıştırma
```
python espor_app.py          # pencereyi açar
python espor_app.py --sekme 4   # doğrudan 4. sayfayla açar
python espor_app.py --test   # pencere açmadan bağlantıyı ve sorguları dener
```

## Dosyalar
| Dosya | Görev |
|---|---|
| `db.py` | Bağlantı ve SQL çalıştırma; `mac_sonucu_gir` transaction örneği |
| `sorgular.py` | "Raporlar" sayfasındaki ileri sorgular |
| `espor_app.py` | Arayüz: sol menü ve 5 sayfa |

## Sayfalar
1. **Genel Bakış** — takım, oyuncu, turnuva sayıları ve toplam ödül; son sonuçlar, sıradaki maç, KDA'ya göre en iyi oyuncular
2. **Maç Sonuçları** — `dbo.vw_MacSonuclari` view'ini turnuvaya göre listeler
3. **Turnuvaya Takım Kaydı** — `dbo.sp_TurnuvayaTakimKaydet` saklı yordamını çağırır; hata mesajını gösterir
4. **Maç Sonucu Gir** — skor ve turnuva sırasını tek transaction içinde yazar (hata olursa ROLLBACK)
5. **Raporlar** — ileri sorguları çalıştırır, SQL metnini ve sonucunu gösterir
