# E-spor Turnuva Yönetim Sistemi

BLM3001 Veritabanı Yönetim Sistemleri dersi dönem projesi
Marmara Üniversitesi Teknoloji Fakültesi, Bilgisayar Mühendisliği · 2026–2027 Güz

**Grup:** Burak Nizam (170424053) · Taha Alp Aydin (171424003) · Mustafa Deniz Çam (170424054)

E-spor turnuvalarındaki oyunları, takımları, oyuncuları, koçları, turnuva katılımlarını, maçları ve oyuncu istatistiklerini tek bir ilişkisel veritabanında tutan bir sistem. Veritabanı Microsoft SQL Server üzerinde çalışır; masaüstü uygulaması veritabanına Python ile bağlanır ve bütün veri erişimini SQL sorgularıyla yapar.

![ER diyagramı](diyagram/ER_Diyagrami.png)

## Klasörler

| Klasör / dosya | İçerik |
|---|---|
| `sql/` | Veritabanını kuran ve kullanan SQL betikleri (00–09) |
| `uygulama/` | Python + Tkinter masaüstü uygulaması |
| `Uygulamayi_Ac.bat` | Uygulamayı çift tıklayarak açar |
| `diyagram/` | ER diyagramı (Crow's Foot gösterimi) |
| `raporlar/` | Ara Rapor 1, Ara Rapor 2, Final Raporu ve raporlardaki ekran görüntüleri |

## Veritabanı

9 tablo: **Oyun, Takim, Oyuncu, Koc, TakimKoc, Turnuva, TurnuvaKatilim, Mac, MacIstatistik**.
TakimKoc, TurnuvaKatilim ve MacIstatistik çoka-çok ilişkileri kuran ara tablolardır. Kısıtlar PK_, FK_, UQ_, CK_ ve DF_ önekleriyle adlandırılmıştır. Ayrıntılar Ara Rapor 1'de.

| Betik | Ne yapar |
|---|---|
| `00_create_db.sql` | EsporTurnuvaDB veritabanını oluşturur |
| `01_schema.sql` | 9 tabloyu kısıtlarıyla oluşturur |
| `02_seed.sql` | Örnek verileri ekler |
| `03_normalizasyon.sql` | 5 normalizasyon örneği (1NF, 2NF, 3NF, BCNF) |
| `04_ekran_sorgulari.sql` | Ara Rapor 1'deki ekran görüntülerinin sorguları |
| `05_ddl_alter_drop.sql` | ALTER, TRUNCATE ve DROP örnekleri |
| `06_dml_sorgular.sql` | SELECT, UPDATE, DELETE örnekleri (veriyi değiştirir) |
| `07_ileri_sorgular.sql` | İleri sorgular: çok tablolu JOIN, aggregate, GROUP BY / HAVING |
| `08_view_sp.sql` | View ve stored procedure |
| `09_transaction.sql` | Transaction örneği |

## Kurulum

Gereksinimler: SQL Server (Express yeterli), ODBC Driver 18 for SQL Server, Python 3.

Betikler `sqlcmd` ile ya da SSMS'te açılıp sırayla çalıştırılır:

```
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -i sql\00_create_db.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -i sql\01_schema.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -i sql\05_ddl_alter_drop.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -i sql\02_seed.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -i sql\03_normalizasyon.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -i sql\07_ileri_sorgular.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -i sql\08_view_sp.sql
sqlcmd -S ".\SQLEXPRESS" -E -C -f 65001 -i sql\09_transaction.sql
```

`06_dml_sorgular.sql` örnek verileri değiştirir; uygulama için çalıştırılması gerekmez. Örnek verilere dönmek için `02_seed.sql` yeniden çalıştırılır.

## Uygulama

`Uygulamayi_Ac.bat` dosyasına çift tıklayın ya da:

```
python -m pip install -r uygulama/requirements.txt
python uygulama/espor_app.py
```

Arayüz krem-lacivert temalı, sol menülü beş sayfadan oluşur:

| Sayfa | Veritabanında kullandığı |
|---|---|
| Genel Bakış | Sayılar, son sonuçlar, sıradaki maç, en iyi oyuncular (çok tablolu SELECT, COUNT, SUM) |
| Maç Sonuçları | `vw_MacSonuclari` view'i |
| Turnuvaya Takım Kaydı | `sp_TurnuvayaTakimKaydet` stored procedure'ü |
| Maç Sonucu Gir | Transaction: skor ve turnuva sırası birlikte yazılır, hata olursa geri alınır |
| Raporlar | İleri sorgular |

![Genel Bakış](raporlar/ekran_goruntuleri/final/U01_GenelBakis.png)

Bağlantı ayarı `uygulama/db.py` içindedir (varsayılan: `.\SQLEXPRESS`, Windows Authentication).

## Raporlar

- [Ara Rapor 1](raporlar/Ara_Rapor_1.pdf): proje tanımı, tablolar, örnek veri, normalizasyon
- [Ara Rapor 2](raporlar/Ara_Rapor_2.pdf): DDL ve DML sorguları
- [Final Raporu](raporlar/Final_Rapor.pdf): ileri sorgular, view, saklı yordam, transaction ve uygulama
