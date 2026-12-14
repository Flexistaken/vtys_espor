"""Veritabanı erişim katmanı: pyodbc ile düz SQL sorguları (ORM yok).

Bağlantı: SQL Server Express (.\\SQLEXPRESS), Windows Authentication, EsporTurnuvaDB.
"""
import pyodbc

BAGLANTI = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=.\\SQLEXPRESS;"
    "DATABASE=EsporTurnuvaDB;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes"
)


def baglan():
    """Yeni bir bağlantı açar. autocommit kapalıdır; yazma işlemleri commit ile kalıcı olur."""
    return pyodbc.connect(BAGLANTI, autocommit=False)


def sorgula(sql, params=()):
    """SELECT çalıştırır; (sütun adları, satırlar) döndürür."""
    con = baglan()
    try:
        cur = con.cursor()
        cur.execute(sql, params)
        kolonlar = [d[0] for d in cur.description]
        satirlar = [tuple(r) for r in cur.fetchall()]
        return kolonlar, satirlar
    finally:
        con.close()


def calistir(sql, params=()):
    """Tek bir yazma komutu (INSERT/UPDATE/DELETE/EXEC) çalıştırır ve commit eder."""
    con = baglan()
    try:
        cur = con.cursor()
        cur.execute(sql, params)
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def nesne_var_mi(ad):
    """View, saklı yordam gibi bir veritabanı nesnesinin var olup olmadığını döndürür (ör. 'dbo.vw_MacSonuclari')."""
    _, satirlar = sorgula("SELECT OBJECT_ID(?)", (ad,))
    return satirlar[0][0] is not None


def mac_sonucu_gir(mac_id, skor1, skor2):
    """TRANSACTION örneği: maç skorunu ve (final maçıysa) takımların turnuva sırasını birlikte yazar.

    Adımlardan biri hata verirse (ör. berabere skor CHECK kısıtına takılırsa) ROLLBACK yapılır
    ve veritabanında hiçbir değişiklik kalmaz.
    """
    con = baglan()
    try:
        cur = con.cursor()
        cur.execute(
            "UPDATE dbo.Mac SET Skor1 = ?, Skor2 = ? WHERE MacID = ? AND Skor1 IS NULL",
            (skor1, skor2, mac_id),
        )
        if cur.rowcount != 1:
            raise ValueError("Maç bulunamadı ya da sonucu zaten girilmiş.")

        cur.execute("SELECT TurnuvaID, Takim1ID, Takim2ID, Asama FROM dbo.Mac WHERE MacID = ?", (mac_id,))
        turnuva_id, takim1, takim2, asama = cur.fetchone()
        if asama == "Final":
            kazanan, kaybeden = (takim1, takim2) if skor1 > skor2 else (takim2, takim1)
            cur.execute("UPDATE dbo.TurnuvaKatilim SET SonSira = 1 WHERE TurnuvaID = ? AND TakimID = ?",
                        (turnuva_id, kazanan))
            cur.execute("UPDATE dbo.TurnuvaKatilim SET SonSira = 2 WHERE TurnuvaID = ? AND TakimID = ?",
                        (turnuva_id, kaybeden))
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()
