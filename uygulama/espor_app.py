"""E-spor Turnuva Yönetim Sistemi — masaüstü arayüzü (Python + Tkinter + pyodbc).

Çalıştırma:  python uygulama/espor_app.py
Kendi kendine test (pencere açmadan):  python uygulama/espor_app.py --test

Sekmeler:
  1. Maç Sonuçları        -> dbo.vw_MacSonuclari (view, sql/08_view_sp.sql)
  2. Turnuvaya Takım Kaydı -> dbo.sp_TurnuvayaTakimKaydet (saklı yordam, sql/08_view_sp.sql)
  3. Maç Sonucu Gir        -> db.mac_sonucu_gir (transaction: COMMIT / ROLLBACK)
  4. Raporlar              -> sorgular.RAPORLAR (ileri sorgular, sql/07_ileri_sorgular.sql)
"""
import sys
import tkinter as tk
from tkinter import messagebox, ttk

import pyodbc

import db
from sorgular import RAPORLAR

VIEW = "dbo.vw_MacSonuclari"
SP = "dbo.sp_TurnuvayaTakimKaydet"


def hata_metni(e):
    """pyodbc hatasından kullanıcıya gösterilecek kısa mesajı çıkarır (THROW mesajı dahil)."""
    if isinstance(e, pyodbc.Error) and len(e.args) > 1:
        msg = str(e.args[1])
        # "[Microsoft][ODBC Driver 18 for SQL Server][SQL Server]Mesaj (50001) (SQLExecDirectW)"
        msg = msg.split("[SQL Server]")[-1]
        return msg.split(" (SQLExecDirectW)")[0].split(" (SQLExecute)")[0]
    return str(e)


def tabloyu_doldur(tree, kolonlar, satirlar):
    tree.delete(*tree.get_children())
    tree["columns"] = kolonlar
    tree["show"] = "headings"
    for k in kolonlar:
        en = max([len(str(k))] + [len(str(r[i])) for r in satirlar for i in [kolonlar.index(k)]] or [8])
        tree.heading(k, text=k)
        tree.column(k, width=min(320, max(70, en * 8)), anchor="w")
    for r in satirlar:
        tree.insert("", "end", values=["" if v is None else v for v in r])


def tablo_alani(parent):
    """Kaydırma çubuklu bir Treeview oluşturur."""
    cerceve = ttk.Frame(parent)
    tree = ttk.Treeview(cerceve, height=14)
    ys = ttk.Scrollbar(cerceve, orient="vertical", command=tree.yview)
    xs = ttk.Scrollbar(cerceve, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
    tree.grid(row=0, column=0, sticky="nsew")
    ys.grid(row=0, column=1, sticky="ns")
    xs.grid(row=1, column=0, sticky="ew")
    cerceve.rowconfigure(0, weight=1)
    cerceve.columnconfigure(0, weight=1)
    return cerceve, tree


class Uygulama(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("E-spor Turnuva Yönetim Sistemi")
        self.geometry("1100x640")
        ttk.Style(self).theme_use("clam")

        ust = ttk.Frame(self, padding=(12, 10))
        ust.pack(fill="x")
        ttk.Label(ust, text="E-spor Turnuva Yönetim Sistemi", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Label(ust, text="EsporTurnuvaDB · SQL Server", foreground="#555").pack(side="right")

        self.sekmeler = ttk.Notebook(self)
        self.sekmeler.pack(fill="both", expand=True, padx=10, pady=(0, 6))
        self.durum = tk.StringVar(value="Hazır")
        ttk.Label(self, textvariable=self.durum, relief="sunken", anchor="w", padding=(8, 2)).pack(fill="x", side="bottom")

        self._mac_sonuclari_sekmesi()
        self._takim_kaydi_sekmesi()
        self._mac_sonucu_sekmesi()
        self._raporlar_sekmesi()

    # ------------------------------------------------------------ yardımcılar
    def _turnuvalar(self):
        _, s = db.sorgula("SELECT TurnuvaID, TurnuvaAdi FROM dbo.Turnuva ORDER BY TurnuvaID")
        return s

    def _takimlar(self):
        _, s = db.sorgula("SELECT TakimID, TakimAdi FROM dbo.Takim ORDER BY TakimAdi")
        return s

    @staticmethod
    def _id(secim):
        """'3 | Ad' biçimindeki combobox seçiminden ID'yi alır."""
        return int(secim.split(" | ")[0])

    # ------------------------------------------------------------ 1. Maç sonuçları (VIEW)
    def _mac_sonuclari_sekmesi(self):
        f = ttk.Frame(self.sekmeler, padding=10)
        self.sekmeler.add(f, text="Maç Sonuçları")
        satir = ttk.Frame(f)
        satir.pack(fill="x", pady=(0, 8))
        ttk.Label(satir, text="Turnuva:").pack(side="left")
        self.ms_turnuva = ttk.Combobox(satir, width=45, state="readonly")
        self.ms_turnuva.pack(side="left", padx=6)
        ttk.Button(satir, text="Listele", command=self.mac_sonuclari_listele).pack(side="left")
        self.ms_bilgi = ttk.Label(f, foreground="#a33")
        self.ms_bilgi.pack(anchor="w")
        alan, self.ms_tree = tablo_alani(f)
        alan.pack(fill="both", expand=True)

        self.ms_turnuva["values"] = ["Tümü"] + [f"{i} | {a}" for i, a in self._turnuvalar()]
        self.ms_turnuva.current(0)
        self.mac_sonuclari_listele()

    def mac_sonuclari_listele(self):
        if not db.nesne_var_mi(VIEW):
            self.ms_bilgi["text"] = f"{VIEW} henüz yok: sql/08_view_sp.sql çalıştırılmalı."
            return
        self.ms_bilgi["text"] = ""
        secim = self.ms_turnuva.get()
        if secim == "Tümü":
            k, s = db.sorgula(f"SELECT * FROM {VIEW} ORDER BY MacTarihi")
        else:
            k, s = db.sorgula(f"SELECT * FROM {VIEW} WHERE TurnuvaAdi = ? ORDER BY MacTarihi",
                              (secim.split(" | ", 1)[1],))
        tabloyu_doldur(self.ms_tree, k, s)
        self.durum.set(f"{len(s)} maç listelendi ({VIEW}).")

    # ------------------------------------------------------------ 2. Takım kaydı (STORED PROCEDURE)
    def _takim_kaydi_sekmesi(self):
        f = ttk.Frame(self.sekmeler, padding=10)
        self.sekmeler.add(f, text="Turnuvaya Takım Kaydı")
        form = ttk.LabelFrame(f, text="Yeni kayıt", padding=10)
        form.pack(fill="x", pady=(0, 8))
        ttk.Label(form, text="Turnuva:").grid(row=0, column=0, sticky="w")
        self.tk_turnuva = ttk.Combobox(form, width=45, state="readonly")
        self.tk_turnuva.grid(row=0, column=1, padx=6, pady=3, sticky="w")
        ttk.Label(form, text="Takım:").grid(row=1, column=0, sticky="w")
        self.tk_takim = ttk.Combobox(form, width=45, state="readonly")
        self.tk_takim.grid(row=1, column=1, padx=6, pady=3, sticky="w")
        ttk.Label(form, text="Seed:").grid(row=2, column=0, sticky="w")
        self.tk_seed = ttk.Spinbox(form, from_=1, to=32, width=6)
        self.tk_seed.set(1)
        self.tk_seed.grid(row=2, column=1, padx=6, pady=3, sticky="w")
        ttk.Button(form, text="Kaydet (sp_TurnuvayaTakimKaydet)", command=self.takim_kaydet).grid(
            row=3, column=1, padx=6, pady=(6, 0), sticky="w")

        ttk.Label(f, text="Seçili turnuvanın katılımcıları:").pack(anchor="w")
        alan, self.tk_tree = tablo_alani(f)
        alan.pack(fill="both", expand=True)

        self.tk_turnuva["values"] = [f"{i} | {a}" for i, a in self._turnuvalar()]
        self.tk_takim["values"] = [f"{i} | {a}" for i, a in self._takimlar()]
        self.tk_turnuva.bind("<<ComboboxSelected>>", lambda _: self.katilimcilari_listele())
        self.tk_turnuva.current(0)
        self.tk_takim.current(0)
        self.katilimcilari_listele()

    def katilimcilari_listele(self):
        k, s = db.sorgula(
            "SELECT k.Seed, t.TakimAdi, t.Ulke, k.KayitTarihi, k.SonSira "
            "FROM dbo.TurnuvaKatilim k JOIN dbo.Takim t ON t.TakimID = k.TakimID "
            "WHERE k.TurnuvaID = ? ORDER BY k.Seed", (self._id(self.tk_turnuva.get()),))
        tabloyu_doldur(self.tk_tree, k, s)

    def takim_kaydet(self):
        if not db.nesne_var_mi(SP):
            messagebox.showwarning("Saklı yordam yok", f"{SP} henüz yok: sql/08_view_sp.sql çalıştırılmalı.")
            return
        try:
            db.calistir(f"EXEC {SP} @TurnuvaID = ?, @TakimID = ?, @Seed = ?",
                        (self._id(self.tk_turnuva.get()), self._id(self.tk_takim.get()), int(self.tk_seed.get())))
        except Exception as e:
            messagebox.showerror("Kayıt yapılamadı", hata_metni(e))
            self.durum.set("Kayıt reddedildi.")
            return
        self.katilimcilari_listele()
        self.durum.set("Takım turnuvaya kaydedildi.")

    # ------------------------------------------------------------ 3. Maç sonucu (TRANSACTION)
    def _mac_sonucu_sekmesi(self):
        f = ttk.Frame(self.sekmeler, padding=10)
        self.sekmeler.add(f, text="Maç Sonucu Gir")
        form = ttk.LabelFrame(f, text="Oynanmamış maçlar", padding=10)
        form.pack(fill="x")
        ttk.Label(form, text="Maç:").grid(row=0, column=0, sticky="w")
        self.mg_mac = ttk.Combobox(form, width=70, state="readonly")
        self.mg_mac.grid(row=0, column=1, columnspan=3, padx=6, pady=3, sticky="w")
        ttk.Label(form, text="Skor 1:").grid(row=1, column=0, sticky="w")
        self.mg_s1 = ttk.Spinbox(form, from_=0, to=5, width=5)
        self.mg_s1.set(0)
        self.mg_s1.grid(row=1, column=1, padx=6, sticky="w")
        ttk.Label(form, text="Skor 2:").grid(row=1, column=2, sticky="w")
        self.mg_s2 = ttk.Spinbox(form, from_=0, to=5, width=5)
        self.mg_s2.set(0)
        self.mg_s2.grid(row=1, column=3, padx=6, sticky="w")
        ttk.Button(form, text="Sonucu kaydet (transaction)", command=self.mac_sonucu_kaydet).grid(
            row=2, column=1, columnspan=3, padx=6, pady=(8, 0), sticky="w")
        ttk.Label(f, text="Skor ve (final maçıysa) takımların turnuva sırası tek transaction içinde yazılır; "
                          "bir adım hata verirse hiçbir değişiklik kalmaz (ROLLBACK).",
                  foreground="#555", wraplength=900).pack(anchor="w", pady=8)
        self.oynanmamis_maclari_yukle()

    def oynanmamis_maclari_yukle(self):
        _, s = db.sorgula(
            "SELECT m.MacID, tr.TurnuvaAdi, t1.KisaAd, t2.KisaAd, m.Asama, m.MacTarihi "
            "FROM dbo.Mac m JOIN dbo.Turnuva tr ON tr.TurnuvaID = m.TurnuvaID "
            "JOIN dbo.Takim t1 ON t1.TakimID = m.Takim1ID JOIN dbo.Takim t2 ON t2.TakimID = m.Takim2ID "
            "WHERE m.Skor1 IS NULL ORDER BY m.MacTarihi")
        self.mg_mac["values"] = [f"{i} | {tur} | {a} - {b} | {asama} | {tarih:%d.%m.%Y %H:%M}"
                                 for i, tur, a, b, asama, tarih in s]
        if s:
            self.mg_mac.current(0)
        else:
            self.mg_mac.set("")

    def mac_sonucu_kaydet(self):
        if not self.mg_mac.get():
            messagebox.showinfo("Maç yok", "Sonucu girilecek maç kalmadı.")
            return
        try:
            db.mac_sonucu_gir(self._id(self.mg_mac.get()), int(self.mg_s1.get()), int(self.mg_s2.get()))
        except Exception as e:
            messagebox.showerror("ROLLBACK yapıldı", "Hiçbir değişiklik kaydedilmedi.\n\n" + hata_metni(e))
            self.durum.set("Transaction geri alındı (ROLLBACK).")
            return
        messagebox.showinfo("COMMIT", "Maç sonucu kaydedildi.")
        self.durum.set("Transaction onaylandı (COMMIT).")
        self.oynanmamis_maclari_yukle()
        self.mac_sonuclari_listele()

    # ------------------------------------------------------------ 4. Raporlar (İLERİ SORGULAR)
    def _raporlar_sekmesi(self):
        f = ttk.Frame(self.sekmeler, padding=10)
        self.sekmeler.add(f, text="Raporlar")
        satir = ttk.Frame(f)
        satir.pack(fill="x", pady=(0, 8))
        ttk.Label(satir, text="Rapor:").pack(side="left")
        self.rp_secim = ttk.Combobox(satir, width=60, state="readonly", values=list(RAPORLAR))
        self.rp_secim.pack(side="left", padx=6)
        ttk.Button(satir, text="Çalıştır", command=self.rapor_calistir).pack(side="left")
        self.rp_sql = tk.Text(f, height=8, font=("Consolas", 9), background="#f5f5f5")
        self.rp_sql.pack(fill="x", pady=(0, 8))
        alan, self.rp_tree = tablo_alani(f)
        alan.pack(fill="both", expand=True)
        if RAPORLAR:
            self.rp_secim.current(0)

    def rapor_calistir(self):
        sql = RAPORLAR[self.rp_secim.get()].strip()
        self.rp_sql.delete("1.0", "end")
        self.rp_sql.insert("1.0", sql)
        try:
            k, s = db.sorgula(sql)
        except Exception as e:
            messagebox.showerror("Sorgu hatası", hata_metni(e))
            return
        tabloyu_doldur(self.rp_tree, k, s)
        self.durum.set(f"{len(s)} satır döndü.")


def kendi_kendine_test():
    print("Bağlantı:", db.sorgula("SELECT DB_NAME(), @@SERVERNAME")[1][0])
    print("View var mı:", db.nesne_var_mi(VIEW), "| SP var mı:", db.nesne_var_mi(SP))
    print("Oynanmamış maç:", len(db.sorgula("SELECT MacID FROM dbo.Mac WHERE Skor1 IS NULL")[1]))
    for ad, sql in RAPORLAR.items():
        k, s = db.sorgula(sql)
        print(f"Rapor '{ad}': {len(s)} satır, sütunlar={k}")


if __name__ == "__main__":
    if "--test" in sys.argv:
        kendi_kendine_test()
    else:
        try:
            Uygulama().mainloop()
        except pyodbc.Error as e:
            messagebox.showerror("Veritabanına bağlanılamadı", hata_metni(e))
