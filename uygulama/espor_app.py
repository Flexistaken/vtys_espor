"""E-spor Turnuva Yönetim Sistemi — masaüstü arayüzü (Python + Tkinter + pyodbc).

Çalıştırma:  python uygulama/espor_app.py
Belirli bir sayfayla açmak:  python uygulama/espor_app.py --sekme 3
Kendi kendine test (pencere açmadan):  python uygulama/espor_app.py --test

Sayfalar:
  1. Genel Bakış           -> özet sorgular (sayılar, son sonuçlar, en iyi oyuncular, turnuvalar)
  2. Maç Sonuçları         -> dbo.vw_MacSonuclari (view, sql/08_view_sp.sql)
  3. Turnuvaya Takım Kaydı -> dbo.sp_TurnuvayaTakimKaydet (saklı yordam, sql/08_view_sp.sql)
  4. Maç Sonucu Gir        -> db.mac_sonucu_gir (transaction: COMMIT / ROLLBACK)
  5. Raporlar              -> sorgular.RAPORLAR (ileri sorgular, sql/07_ileri_sorgular.sql)
Bütün veri erişimi SQL sorgularıyla yapılır (ORM kullanılmaz).
"""
import sys
import tkinter as tk
from tkinter import messagebox, ttk

import pyodbc

import db
from sorgular import RAPORLAR

VIEW = "dbo.vw_MacSonuclari"
SP = "dbo.sp_TurnuvayaTakimKaydet"

# ------------------------------------------------------------------ stil
# Palet: krem ve lacivert
R = {
    "krem": "#F4EEE1",       # sayfa zemini
    "kart": "#FBF8F2",       # kart zemini
    "cizgi": "#E4DCCB",      # kart kenarı, ayraç
    "satir2": "#F6F0E4",     # çizgili satır
    "lacivert": "#1C2533",   # menü, başlıklar, ana düğme
    "lacivert2": "#2A3647",  # menüde seçili öğe, tablo başlığı
    "metin": "#23262B",
    "soluk": "#7A7363",
    "altin": "#C8963E",      # vurgu
    "altin_acik": "#EFE3C8",
    "altin_koyu": "#6B4F1D",
    "kazanan": "#2F8F5B",
    "kaybeden": "#C2473C",
    "menu_yazi": "#C9D1DC",
}
OYUN_RENK = {"Valorant": "#FF4655", "League of Legends": "#1A9C9C", "Counter-Strike 2": "#E08A2E"}
ROZET_RENK = ["#3D5A80", "#8E5572", "#2F8F5B", "#C8963E", "#5C6B8A", "#B0533C", "#46806F", "#6D5A9C"]
AYLAR = ["", "OCAK", "ŞUBAT", "MART", "NİSAN", "MAYIS", "HAZİRAN", "TEMMUZ", "AĞUSTOS",
         "EYLÜL", "EKİM", "KASIM", "ARALIK"]
BASLIK = "Bahnschrift"          # başlık ve sayılar için dar, keskin yazı tipi
GOVDE = "Segoe UI"
OLCEK = 1.0                     # ekran DPI ölçeği; Uygulama açılınca hesaplanır


def px(n):
    """96 DPI'a göre verilen piksel değerini ekran ölçeğine çevirir."""
    return int(n * OLCEK)


def buyuk(metin):
    """Türkçe büyük harf: i -> İ, ı -> I."""
    return metin.replace("i", "İ").replace("ı", "I").upper()


def para(x):
    return "$" + f"{x:,.0f}".replace(",", ".") if x is not None else "–"


def tarih_basligi(d):
    return f"{d.day} {AYLAR[d.month]} {d.year}"


def hata_metni(e):
    """pyodbc hatasından kullanıcıya gösterilecek kısa mesajı çıkarır (THROW mesajı dahil)."""
    if isinstance(e, pyodbc.Error) and len(e.args) > 1:
        msg = str(e.args[1])
        # "[Microsoft][ODBC Driver 18 for SQL Server][SQL Server]Mesaj (50001) (SQLExecDirectW)"
        msg = msg.split("[SQL Server]")[-1]
        return msg.split(" (SQLExecDirectW)")[0].split(" (SQLExecute)")[0]
    return str(e)


def stil_kur(kok):
    s = ttk.Style(kok)
    s.theme_use("clam")
    kok.configure(bg=R["krem"])
    kok.option_add("*TCombobox*Listbox.font", (GOVDE, 10))
    kok.option_add("*TCombobox*Listbox.background", R["kart"])
    kok.option_add("*TCombobox*Listbox.selectBackground", R["lacivert"])
    kok.option_add("*TCombobox*Listbox.selectForeground", R["krem"])

    s.configure(".", background=R["krem"], foreground=R["metin"], font=(GOVDE, 10),
                bordercolor=R["cizgi"], lightcolor=R["cizgi"], darkcolor=R["cizgi"], focuscolor=R["altin"])
    s.configure("Treeview", background=R["kart"], fieldbackground=R["kart"], foreground=R["metin"],
                rowheight=px(32), borderwidth=0, font=(GOVDE, 10))
    s.configure("Treeview.Heading", background=R["lacivert2"], foreground=R["krem"], relief="flat",
                font=(BASLIK, 10), padding=(px(10), px(8)))
    s.map("Treeview.Heading", background=[("active", R["lacivert"])])
    s.map("Treeview", background=[("selected", R["altin"])], foreground=[("selected", "white")])

    s.configure("TButton", padding=(px(16), px(8)), font=(BASLIK, 10), background=R["altin_acik"],
                foreground=R["altin_koyu"], borderwidth=0)
    s.map("TButton", background=[("active", "#E6D6B2")])
    s.configure("Ana.TButton", background=R["lacivert"], foreground=R["krem"])
    s.map("Ana.TButton", background=[("active", R["lacivert2"]), ("pressed", R["lacivert2"])])

    s.configure("TCombobox", padding=px(6), arrowsize=px(14), fieldbackground=R["kart"],
                background=R["altin_acik"], arrowcolor=R["altin_koyu"])
    s.map("TCombobox", fieldbackground=[("readonly", R["kart"])], selectbackground=[("readonly", R["kart"])],
          selectforeground=[("readonly", R["metin"])])
    s.configure("TSpinbox", padding=px(6), arrowsize=px(13), fieldbackground=R["kart"],
                background=R["altin_acik"], arrowcolor=R["altin_koyu"])
    s.configure("Skor.TSpinbox", padding=px(6), arrowsize=px(18), fieldbackground=R["kart"])
    for yon in ("Vertical", "Horizontal"):
        s.configure(f"{yon}.TScrollbar", background=R["cizgi"], troughcolor=R["kart"], borderwidth=0,
                    arrowsize=px(13), arrowcolor=R["soluk"])


# ------------------------------------------------------------------ bileşenler
def etiket(parent, metin="", boyut=10, renk=None, kalin=False, baslik=False, bg=None, **kw):
    yazi = BASLIK if baslik else GOVDE
    font = (yazi, boyut, "bold") if kalin and not baslik else (yazi, boyut)
    return tk.Label(parent, text=metin, font=font, fg=renk or R["metin"],
                    bg=bg or parent.cget("bg"), **kw)


def kart(parent, baslik=None, aciklama=None, sag=None):
    """Krem zeminde açık renkli, ince kenarlı kart. İçerik için iç çerçeveyi döndürür."""
    dis = tk.Frame(parent, bg=R["kart"], highlightthickness=1, highlightbackground=R["cizgi"])
    ic = tk.Frame(dis, bg=R["kart"])
    ic.pack(fill="both", expand=True, padx=px(18), pady=px(14))
    if baslik:
        ust = tk.Frame(ic, bg=R["kart"])
        ust.pack(fill="x")
        etiket(ust, buyuk(baslik), 11, R["lacivert"], baslik=True).pack(side="left")
        if sag:
            etiket(ust, sag, 9, R["soluk"]).pack(side="right")
        if aciklama:
            etiket(ic, aciklama, 9, R["soluk"], anchor="w", justify="left").pack(anchor="w", pady=(px(2), 0))
        tk.Frame(ic, bg=R["cizgi"], height=1).pack(fill="x", pady=(px(10), px(10)))
    return dis, ic


def rozet(parent, kisa_ad, boyut=36, bg=None):
    """Takımın kısa adıyla renkli yuvarlak rozet (logo yerine)."""
    c = tk.Canvas(parent, width=px(boyut), height=px(boyut), bg=bg or parent.cget("bg"), highlightthickness=0)
    renk = ROZET_RENK[sum(map(ord, kisa_ad or "?")) % len(ROZET_RENK)]
    c.create_oval(1, 1, px(boyut) - 1, px(boyut) - 1, fill=renk, outline="")
    c.create_text(px(boyut) / 2, px(boyut) / 2, text=(kisa_ad or "?")[:3], fill="white",
                  font=(BASLIK, max(6, int(boyut / (3.6 if len(kisa_ad or "") < 3 else 4.4)))))
    return c


def hap(parent, metin, bg=R["altin_acik"], fg=R["altin_koyu"]):
    """Küçük etiket (aşama, oyun adı vb.)."""
    return tk.Label(parent, text=metin, bg=bg, fg=fg, font=(BASLIK, 8), padx=px(8), pady=px(1))


class KaydirmaliAlan(tk.Frame):
    """Dikey kaydırılabilir çerçeve; içerik self.ic içine eklenir."""

    def __init__(self, parent, bg):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        self.cubuk = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.ic = tk.Frame(self.canvas, bg=bg)
        self._pencere = self.canvas.create_window((0, 0), window=self.ic, anchor="nw")
        self.canvas.configure(yscrollcommand=self.cubuk.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.cubuk.pack(side="right", fill="y")
        self.ic.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self._pencere, width=e.width))
        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", self._tekerlek))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))

    def _tekerlek(self, e):
        self.canvas.yview_scroll(int(-e.delta / 120), "units")

    def temizle(self):
        for w in self.ic.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)


def tablo_alani(parent):
    """Kaydırma çubuklu, çizgili satırlı bir Treeview oluşturur."""
    cerceve = tk.Frame(parent, bg=R["kart"], highlightthickness=1, highlightbackground=R["cizgi"])
    tree = ttk.Treeview(cerceve, height=12)
    tree.tag_configure("cift", background=R["satir2"])
    tree.tag_configure("ilk1", background="#F1DFB2")
    tree.tag_configure("ilk2", background="#E7E4DC")
    tree.tag_configure("ilk3", background="#EED7C2")
    ys = ttk.Scrollbar(cerceve, orient="vertical", command=tree.yview)
    xs = ttk.Scrollbar(cerceve, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
    tree.grid(row=0, column=0, sticky="nsew")
    ys.grid(row=0, column=1, sticky="ns")
    xs.grid(row=1, column=0, sticky="ew")
    cerceve.rowconfigure(0, weight=1)
    cerceve.columnconfigure(0, weight=1)
    return cerceve, tree


def tabloyu_doldur(tree, kolonlar, satirlar, podyum=False):
    """Sorgu sonucunu Treeview'e yazar. podyum=True ise ilk üç satır altın/gümüş/bronz renklenir."""
    tree.delete(*tree.get_children())
    tree["columns"] = kolonlar
    tree["show"] = "headings"
    for i, k in enumerate(kolonlar):
        en = max([len(str(k))] + [len(str(r[i])) for r in satirlar] or [8])
        tree.heading(k, text=k, anchor="w")
        tree.column(k, width=min(px(340), max(px(80), px(en * 8 + 20))), anchor="w")
    for n, r in enumerate(satirlar):
        etiketler = (f"ilk{n + 1}",) if podyum and n < 3 else (("cift",) if n % 2 else ())
        tree.insert("", "end", values=["" if v is None else v for v in r], tags=etiketler)


# ------------------------------------------------------------------ uygulama
class Uygulama(tk.Tk):
    SAYFALAR = ["Genel Bakış", "Maç Sonuçları", "Turnuvaya Takım Kaydı", "Maç Sonucu Gir", "Raporlar"]
    SIMGELER = ["◈", "☰", "✚", "✎", "▤"]

    def __init__(self):
        super().__init__()
        global OLCEK
        OLCEK = max(1.0, self.winfo_fpixels("1i") / 96)
        self.title("E-spor Turnuva Yönetim Sistemi")
        self.geometry(f"{px(1280)}x{px(820)}")
        self.minsize(px(1100), px(700))
        stil_kur(self)

        self._yan_menu()
        sag = tk.Frame(self, bg=R["krem"])
        sag.pack(side="left", fill="both", expand=True)
        self.durum = tk.StringVar(value="Hazır")
        alt = tk.Frame(sag, bg=R["krem"])
        alt.pack(side="bottom", fill="x", padx=px(28), pady=(0, px(10)))
        tk.Frame(alt, bg=R["cizgi"], height=1).pack(fill="x", pady=(0, px(6)))
        tk.Label(alt, textvariable=self.durum, bg=R["krem"], fg=R["soluk"], font=(GOVDE, 9), anchor="w").pack(fill="x")

        self.icerik = tk.Frame(sag, bg=R["krem"])
        self.icerik.pack(fill="both", expand=True, padx=px(28), pady=(px(22), px(8)))
        self.sayfalar = {}
        for ad, kur in zip(self.SAYFALAR, [self._genel_bakis, self._mac_sonuclari_sekmesi, self._takim_kaydi_sekmesi,
                                           self._mac_sonucu_sekmesi, self._raporlar_sekmesi]):
            f = tk.Frame(self.icerik, bg=R["krem"])
            f.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.sayfalar[ad] = f
            kur(f)
        self.sayfa_goster(0)
        self.durum.set("Hazır  ·  EsporTurnuvaDB veritabanına bağlanıldı.")

    # ------------------------------------------------------------ çerçeve
    def _yan_menu(self):
        m = tk.Frame(self, bg=R["lacivert"], width=px(240))
        m.pack(side="left", fill="y")
        m.pack_propagate(False)
        logo = tk.Frame(m, bg=R["lacivert"])
        logo.pack(fill="x", padx=px(24), pady=(px(26), px(30)))
        tk.Label(logo, text="E-SPOR", bg=R["lacivert"], fg=R["altin"], font=(BASLIK, 24)).pack(anchor="w")
        tk.Label(logo, text="TURNUVA YÖNETİM SİSTEMİ", bg=R["lacivert"], fg=R["krem"],
                 font=(BASLIK, 10)).pack(anchor="w")
        tk.Frame(logo, bg=R["altin"], height=px(2), width=px(40)).pack(anchor="w", pady=(px(10), 0))

        tk.Label(m, text="MENÜ", bg=R["lacivert"], fg="#6E7C90", font=(BASLIK, 8)).pack(anchor="w", padx=px(24))
        self.menu_ogeleri = []
        for i, (ad, simge) in enumerate(zip(self.SAYFALAR, self.SIMGELER)):
            satir = tk.Frame(m, bg=R["lacivert"], cursor="hand2")
            satir.pack(fill="x", pady=px(1))
            serit = tk.Frame(satir, bg=R["lacivert"], width=px(4))
            serit.pack(side="left", fill="y")
            s = tk.Label(satir, text=simge, bg=R["lacivert"], fg=R["menu_yazi"], font=("Segoe UI Symbol", 12), width=2)
            s.pack(side="left", padx=(px(18), px(6)), pady=px(9))
            y = tk.Label(satir, text=ad, bg=R["lacivert"], fg=R["menu_yazi"], font=(GOVDE, 10), anchor="w")
            y.pack(side="left", fill="x")
            parcalar = (satir, s, y)
            for w in parcalar:
                w.bind("<Button-1>", lambda e, n=i: self.sayfa_goster(n))
                w.bind("<Enter>", lambda e, n=i: self._menu_boya(n, uzerinde=True))
                w.bind("<Leave>", lambda e, n=i: self._menu_boya(n))
            self.menu_ogeleri.append((parcalar, serit))

        alt = tk.Frame(m, bg=R["lacivert"])
        alt.pack(side="bottom", fill="x", padx=px(24), pady=px(20))
        tk.Frame(alt, bg=R["lacivert2"], height=1).pack(fill="x", pady=(0, px(12)))
        baglanti = tk.Frame(alt, bg=R["lacivert"])
        baglanti.pack(anchor="w")
        tk.Label(baglanti, text="●", bg=R["lacivert"], fg="#4CC27E", font=(GOVDE, 9)).pack(side="left")
        tk.Label(baglanti, text=" Bağlı  ·  .\\SQLEXPRESS", bg=R["lacivert"], fg=R["menu_yazi"],
                 font=(GOVDE, 9)).pack(side="left")
        tk.Label(alt, text="EsporTurnuvaDB", bg=R["lacivert"], fg="#6E7C90", font=(GOVDE, 9)).pack(anchor="w")
        tk.Label(alt, text="BLM3001 · 2026–2027 Güz", bg=R["lacivert"], fg="#6E7C90", font=(GOVDE, 8)).pack(anchor="w")
        self.secili = 0

    def _menu_boya(self, n, uzerinde=False):
        parcalar, serit = self.menu_ogeleri[n]
        secili = n == self.secili
        bg = R["lacivert2"] if secili or uzerinde else R["lacivert"]
        fg = "white" if secili else R["menu_yazi"]
        for w in parcalar:
            w.configure(bg=bg)
        parcalar[1].configure(fg=R["altin"] if secili else fg)
        parcalar[2].configure(fg=fg, font=(GOVDE, 10, "bold") if secili else (GOVDE, 10))
        serit.configure(bg=R["altin"] if secili else bg)

    def sayfa_goster(self, n):
        self.secili = n
        for i in range(len(self.menu_ogeleri)):
            self._menu_boya(i)
        self.sayfalar[self.SAYFALAR[n]].tkraise()

    def _sayfa_basligi(self, f, baslik, alt_baslik):
        ust = tk.Frame(f, bg=R["krem"])
        ust.pack(fill="x", pady=(0, px(16)))
        etiket(ust, buyuk(baslik), 22, R["lacivert"], baslik=True).pack(anchor="w")
        etiket(ust, alt_baslik, 10, R["soluk"]).pack(anchor="w", pady=(px(2), 0))
        return ust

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

    def _mac_satiri(self, parent, oyun, ad1, kisa1, s1, s2, ad2, kisa2, asama, alt_yazi, genis=True):
        """HLTV tarzı maç satırı: oyun şeridi | takım 1 | skor | takım 2 | aşama."""
        bg = R["kart"]
        satir = tk.Frame(parent, bg=bg, highlightthickness=1, highlightbackground=R["cizgi"])
        satir.pack(fill="x", pady=px(3))
        tk.Frame(satir, bg=OYUN_RENK.get(oyun, R["soluk"]), width=px(4)).pack(side="left", fill="y")
        govde = tk.Frame(satir, bg=bg)
        govde.pack(side="left", fill="x", expand=True, padx=px(12), pady=px(8 if genis else 6))
        govde.columnconfigure(0, weight=1, uniform="takim")
        govde.columnconfigure(4, weight=1, uniform="takim")
        oynandi = s1 is not None
        k1 = oynandi and s1 > s2
        k2 = oynandi and s2 > s1
        boy = 11 if genis else 10
        etiket(govde, ad1, boy, R["metin"] if k1 or not oynandi else R["soluk"], kalin=k1).grid(row=0, column=0, sticky="e")
        rozet(govde, kisa1, 28 if genis else 24, bg=bg).grid(row=0, column=1, padx=px(8))
        skor = tk.Frame(govde, bg=bg)
        skor.grid(row=0, column=2, padx=px(6))
        if oynandi:
            etiket(skor, str(s1), 15 if genis else 13, R["kazanan"] if k1 else R["kaybeden"], baslik=True).pack(side="left")
            etiket(skor, " – ", 13, R["cizgi"], baslik=True).pack(side="left")
            etiket(skor, str(s2), 15 if genis else 13, R["kazanan"] if k2 else R["kaybeden"], baslik=True).pack(side="left")
        else:
            etiket(skor, "vs", 12, R["soluk"], baslik=True).pack()
        rozet(govde, kisa2, 28 if genis else 24, bg=bg).grid(row=0, column=3, padx=px(8))
        etiket(govde, ad2, boy, R["metin"] if k2 or not oynandi else R["soluk"], kalin=k2).grid(row=0, column=4, sticky="w")
        sag = tk.Frame(govde, bg=bg, width=px(150 if genis else 90))
        sag.grid(row=0, column=5, sticky="e", padx=(px(12), 0))
        hap(sag, buyuk(asama)).pack(anchor="e")
        if alt_yazi:
            etiket(govde, alt_yazi, 8, R["soluk"]).grid(row=1, column=0, columnspan=6, pady=(px(4), 0))
        return satir

    # ------------------------------------------------------------ 1. Genel bakış
    def _genel_bakis(self, f):
        self._sayfa_basligi(f, "Genel bakış", "Turnuvalar, takımlar ve maçların özeti")
        self.gb_kartlar = tk.Frame(f, bg=R["krem"])
        self.gb_kartlar.pack(fill="x", pady=(0, px(16)))
        govde = tk.Frame(f, bg=R["krem"])
        govde.pack(fill="both", expand=True)
        govde.columnconfigure(0, weight=3, uniform="gb")
        govde.columnconfigure(1, weight=2, uniform="gb")
        govde.rowconfigure(0, weight=1)
        govde.rowconfigure(1, weight=1)

        dis, self.gb_sonuclar = kart(govde, "Son sonuçlar", sag="Mac · Takim · Turnuva · Oyun")
        dis.grid(row=0, column=0, sticky="nsew", padx=(0, px(14)), pady=(0, px(14)))
        dis, self.gb_turnuvalar = kart(govde, "Turnuvalar", sag="Turnuva · Oyun")
        dis.grid(row=1, column=0, sticky="nsew", padx=(0, px(14)))
        dis, self.gb_siradaki = kart(govde, "Sıradaki maç")
        dis.grid(row=0, column=1, sticky="nsew", pady=(0, px(14)))
        dis, self.gb_oyuncular = kart(govde, "En iyi oyuncular", sag="KDA")
        dis.grid(row=1, column=1, sticky="nsew")
        self.genel_bakisi_yenile()

    def genel_bakisi_yenile(self):
        for w in self.gb_kartlar.winfo_children():
            w.destroy()
        for alan in (self.gb_sonuclar, self.gb_turnuvalar, self.gb_siradaki, self.gb_oyuncular):
            for w in list(alan.winfo_children())[2:]:   # başlık satırı ve ayraç kalsın
                w.destroy()

        _, s = db.sorgula(
            "SELECT (SELECT COUNT(*) FROM dbo.Takim), (SELECT COUNT(*) FROM dbo.Oyuncu), "
            "(SELECT COUNT(*) FROM dbo.Turnuva), (SELECT COUNT(*) FROM dbo.Mac WHERE Skor1 IS NOT NULL), "
            "(SELECT SUM(OdulHavuzu) FROM dbo.Turnuva)")
        takim, oyuncu, turnuva, mac, odul = s[0]
        for i, (deger, ad, alt) in enumerate([(takim, "Takım", "kayıtlı takım"), (oyuncu, "Oyuncu", "aktif oyuncu"),
                                              (turnuva, "Turnuva", f"{mac} maç oynandı"),
                                              (para(odul), "Ödül havuzu", "tüm turnuvalar")]):
            self.gb_kartlar.columnconfigure(i, weight=1, uniform="sayac")
            k = tk.Frame(self.gb_kartlar, bg=R["lacivert"] if i == 3 else R["kart"],
                         highlightthickness=1, highlightbackground=R["lacivert"] if i == 3 else R["cizgi"])
            k.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else px(12), 0))
            ic = tk.Frame(k, bg=k.cget("bg"))
            ic.pack(fill="both", padx=px(18), pady=px(14))
            koyu = i == 3
            etiket(ic, buyuk(ad), 9, R["altin"] if koyu else R["soluk"], baslik=True).pack(anchor="w")
            etiket(ic, str(deger), 26, R["krem"] if koyu else R["lacivert"], baslik=True).pack(anchor="w")
            etiket(ic, alt, 9, "#9AA6B8" if koyu else R["soluk"]).pack(anchor="w")

        _, s = db.sorgula(
            "SELECT TOP 4 o.OyunAdi, t1.TakimAdi, t1.KisaAd, m.Skor1, m.Skor2, t2.TakimAdi, t2.KisaAd, m.Asama, "
            "tr.TurnuvaAdi, m.MacTarihi "
            "FROM dbo.Mac m JOIN dbo.Turnuva tr ON tr.TurnuvaID = m.TurnuvaID JOIN dbo.Oyun o ON o.OyunID = tr.OyunID "
            "JOIN dbo.Takim t1 ON t1.TakimID = m.Takim1ID JOIN dbo.Takim t2 ON t2.TakimID = m.Takim2ID "
            "WHERE m.Skor1 IS NOT NULL ORDER BY m.MacTarihi DESC")
        for oyun, a1, k1, s1, s2, a2, k2, asama, tur, tarih in s:
            self._mac_satiri(self.gb_sonuclar, oyun, a1, k1, s1, s2, a2, k2, asama, None, genis=False)

        _, s = db.sorgula(
            "SELECT TOP 4 tr.TurnuvaAdi, o.OyunAdi, tr.Sehir, tr.OdulHavuzu, tr.BaslangicTarihi, "
            "(SELECT COUNT(*) FROM dbo.TurnuvaKatilim k WHERE k.TurnuvaID = tr.TurnuvaID) "
            "FROM dbo.Turnuva tr JOIN dbo.Oyun o ON o.OyunID = tr.OyunID ORDER BY tr.BaslangicTarihi DESC")
        for ad, oyun, sehir, odul, bas, katilim in s:
            satir = tk.Frame(self.gb_turnuvalar, bg=R["kart"])
            satir.pack(fill="x", pady=px(4))
            tk.Frame(satir, bg=OYUN_RENK.get(oyun, R["soluk"]), width=px(4), height=px(36)).pack(side="left", fill="y")
            orta = tk.Frame(satir, bg=R["kart"])
            orta.pack(side="left", fill="x", expand=True, padx=px(10))
            etiket(orta, ad, 10, kalin=True, anchor="w").pack(anchor="w")
            etiket(orta, f"{oyun}  ·  {sehir}  ·  {bas:%d.%m.%Y}  ·  {katilim} takım", 9, R["soluk"]).pack(anchor="w")
            etiket(satir, para(odul), 13, R["altin_koyu"], baslik=True).pack(side="right")

        _, s = db.sorgula(
            "SELECT TOP 1 t1.TakimAdi, t1.KisaAd, t2.TakimAdi, t2.KisaAd, m.Asama, tr.TurnuvaAdi, m.MacTarihi "
            "FROM dbo.Mac m JOIN dbo.Turnuva tr ON tr.TurnuvaID = m.TurnuvaID "
            "JOIN dbo.Takim t1 ON t1.TakimID = m.Takim1ID JOIN dbo.Takim t2 ON t2.TakimID = m.Takim2ID "
            "WHERE m.Skor1 IS NULL ORDER BY m.MacTarihi")
        if s:
            a1, k1, a2, k2, asama, tur, tarih = s[0]
            tabela = tk.Frame(self.gb_siradaki, bg=R["lacivert"])
            tabela.pack(fill="both", expand=True)
            hap(tabela, buyuk(asama), bg=R["altin"], fg=R["lacivert"]).pack(pady=(px(14), px(8)))
            orta = tk.Frame(tabela, bg=R["lacivert"])
            orta.pack()
            for kisa, ad, sutun in [(k1, a1, 0), (k2, a2, 2)]:
                kutu = tk.Frame(orta, bg=R["lacivert"])
                kutu.grid(row=0, column=sutun, padx=px(12))
                rozet(kutu, kisa, 48, bg=R["lacivert"]).pack()
                etiket(kutu, ad, 10, R["krem"], bg=R["lacivert"]).pack(pady=(px(4), 0))
            etiket(orta, "VS", 18, R["altin"], baslik=True, bg=R["lacivert"]).grid(row=0, column=1)
            etiket(tabela, f"{tur}", 9, "#9AA6B8", bg=R["lacivert"]).pack(pady=(px(8), 0))
            etiket(tabela, f"{tarih:%d.%m.%Y  ·  %H:%M}", 11, R["krem"], baslik=True, bg=R["lacivert"]).pack(pady=(0, px(12)))
        else:
            etiket(self.gb_siradaki, "Oynanacak maç kalmadı.", 10, R["soluk"]).pack(anchor="w")

        _, s = db.sorgula(
            "SELECT TOP 5 o.Nick, t.KisaAd, "
            "CAST((SUM(i.Oldurme) + SUM(i.Asist)) * 1.0 / NULLIF(SUM(i.Olum), 0) AS DECIMAL(5,2)) AS KDA "
            "FROM dbo.MacIstatistik i JOIN dbo.Oyuncu o ON o.OyuncuID = i.OyuncuID "
            "JOIN dbo.Takim t ON t.TakimID = o.TakimID GROUP BY o.Nick, t.KisaAd ORDER BY KDA DESC")
        madalya = ["#C8963E", "#9DA3AB", "#B07A4F"]
        for n, (nick, kisa, kda) in enumerate(s):
            satir = tk.Frame(self.gb_oyuncular, bg=R["kart"])
            satir.pack(fill="x", pady=px(3))
            sira = tk.Label(satir, text=str(n + 1), width=2, font=(BASLIK, 11),
                            bg=madalya[n] if n < 3 else R["altin_acik"], fg="white" if n < 3 else R["altin_koyu"])
            sira.pack(side="left", ipady=px(2))
            etiket(satir, nick, 10, kalin=True).pack(side="left", padx=(px(10), px(6)))
            hap(satir, kisa).pack(side="left")
            etiket(satir, f"{kda}", 13, R["lacivert"], baslik=True).pack(side="right")

    # ------------------------------------------------------------ 2. Maç sonuçları (VIEW)
    def _mac_sonuclari_sekmesi(self, f):
        ust = self._sayfa_basligi(f, "Maç sonuçları", f"Veriler {VIEW} görünümünden (view) okunur.")
        filtre = tk.Frame(ust, bg=R["krem"])
        filtre.place(relx=1, rely=0.5, anchor="e")
        etiket(filtre, "Turnuva", 10, R["soluk"]).pack(side="left", padx=(0, px(8)))
        self.ms_turnuva = ttk.Combobox(filtre, width=38, state="readonly")
        self.ms_turnuva.pack(side="left", padx=(0, px(8)))
        ttk.Button(filtre, text="LİSTELE", style="Ana.TButton", command=self.mac_sonuclari_listele).pack(side="left")

        self.ms_bilgi = etiket(f, "", 10, R["kaybeden"], anchor="w")
        self.ms_bilgi.pack(fill="x")
        self.ms_alan = KaydirmaliAlan(f, R["krem"])
        self.ms_alan.pack(fill="both", expand=True)

        _, s = db.sorgula("SELECT tr.TurnuvaAdi, o.OyunAdi FROM dbo.Turnuva tr JOIN dbo.Oyun o ON o.OyunID = tr.OyunID")
        self.turnuva_oyun = dict(s)
        self.ms_turnuva["values"] = ["Tümü"] + [f"{i} | {a}" for i, a in self._turnuvalar()]
        self.ms_turnuva.current(0)
        self.ms_turnuva.bind("<<ComboboxSelected>>", lambda _: self.mac_sonuclari_listele())
        self.mac_sonuclari_listele()

    def mac_sonuclari_listele(self):
        self.ms_alan.temizle()
        if not db.nesne_var_mi(VIEW):
            self.ms_bilgi["text"] = f"⚠  {VIEW} henüz yok: sql/08_view_sp.sql çalıştırılmalı."
            return
        self.ms_bilgi["text"] = ""
        secim = self.ms_turnuva.get()
        if secim == "Tümü":
            k, s = db.sorgula(f"SELECT * FROM {VIEW} ORDER BY MacTarihi DESC")
        else:
            k, s = db.sorgula(f"SELECT * FROM {VIEW} WHERE TurnuvaAdi = ? ORDER BY MacTarihi DESC",
                              (secim.split(" | ", 1)[1],))
        gerekli = {"TurnuvaAdi", "Asama", "MacTarihi", "Takim1", "Takim2", "Skor1", "Skor2"}
        if not gerekli <= set(k):      # view farklı sütunlar döndürürse düz tablo göster
            alan, tree = tablo_alani(self.ms_alan.ic)
            alan.pack(fill="both", expand=True)
            tabloyu_doldur(tree, k, s)
        else:
            _, kisa = db.sorgula("SELECT TakimAdi, KisaAd FROM dbo.Takim")
            kisa = dict(kisa)
            son_gun = None
            for r in s:
                d = dict(zip(k, r))
                gun = d["MacTarihi"].date()
                if gun != son_gun:
                    etiket(self.ms_alan.ic, tarih_basligi(d["MacTarihi"]), 12, R["lacivert"], baslik=True).pack(
                        anchor="w", pady=(px(14) if son_gun else 0, px(4)))
                    son_gun = gun
                self._mac_satiri(self.ms_alan.ic, self.turnuva_oyun.get(d["TurnuvaAdi"]), d["Takim1"],
                                 kisa.get(d["Takim1"], d["Takim1"][:3].upper()), d["Skor1"], d["Skor2"], d["Takim2"],
                                 kisa.get(d["Takim2"], d["Takim2"][:3].upper()), d["Asama"],
                                 f"{d['TurnuvaAdi']}  ·  {d['MacTarihi']:%H:%M}")
        self.durum.set(f"{len(s)} maç listelendi ({VIEW}).")

    # ------------------------------------------------------------ 3. Takım kaydı (STORED PROCEDURE)
    def _takim_kaydi_sekmesi(self, f):
        self._sayfa_basligi(f, "Turnuvaya takım kaydı", f"Kayıt {SP} saklı yordamıyla yapılır.")
        govde = tk.Frame(f, bg=R["krem"])
        govde.pack(fill="both", expand=True)
        govde.columnconfigure(1, weight=1)
        govde.rowconfigure(0, weight=1)

        dis, form = kart(govde, "Yeni kayıt", "Turnuvayı, takımı ve seed değerini seçin.")
        dis.grid(row=0, column=0, sticky="nsew", padx=(0, px(14)))
        for etiket_adi, alan in [("TURNUVA", "tk_turnuva"), ("TAKIM", "tk_takim")]:
            etiket(form, etiket_adi, 9, R["soluk"], baslik=True).pack(anchor="w", pady=(px(6), px(3)))
            cb = ttk.Combobox(form, width=36, state="readonly")
            cb.pack(anchor="w", fill="x")
            setattr(self, alan, cb)
        etiket(form, "SEED", 9, R["soluk"], baslik=True).pack(anchor="w", pady=(px(12), px(3)))
        self.tk_seed = ttk.Spinbox(form, from_=1, to=32, width=6)
        self.tk_seed.set(1)
        self.tk_seed.pack(anchor="w")
        ttk.Button(form, text="TAKIMI KAYDET", style="Ana.TButton", command=self.takim_kaydet).pack(
            fill="x", pady=(px(22), 0))
        bilgi = tk.Frame(form, bg=R["altin_acik"])
        bilgi.pack(fill="x", pady=(px(16), 0))
        etiket(bilgi, "Aynı takım bir turnuvaya iki kez kaydedilemez; saklı yordam bu durumda "
                      "hata mesajı döndürür ve kayıt yapılmaz.", 9, R["altin_koyu"], bg=R["altin_acik"],
               wraplength=px(300), justify="left", padx=px(12), pady=px(10)).pack(anchor="w")

        dis2, ic2 = kart(govde, "Katılımcılar", "Seçili turnuvaya kayıtlı takımlar")
        dis2.grid(row=0, column=1, sticky="nsew")
        alan, self.tk_tree = tablo_alani(ic2)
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
        self.genel_bakisi_yenile()
        self.durum.set("Takım turnuvaya kaydedildi.")

    # ------------------------------------------------------------ 4. Maç sonucu (TRANSACTION)
    def _mac_sonucu_sekmesi(self, f):
        self._sayfa_basligi(f, "Maç sonucu gir", "Oynanmamış bir maç seçin, skoru girin ve kaydedin.")
        dis, ic = kart(f)
        dis.pack(fill="x")
        satir = tk.Frame(ic, bg=R["kart"])
        satir.pack(fill="x")
        etiket(satir, "MAÇ", 9, R["soluk"], baslik=True).pack(side="left", padx=(0, px(10)))
        self.mg_mac = ttk.Combobox(satir, width=80, state="readonly")
        self.mg_mac.pack(side="left", fill="x", expand=True)
        self.mg_mac.bind("<<ComboboxSelected>>", lambda _: self._tabelayi_guncelle())

        tabela = tk.Frame(ic, bg=R["lacivert"])
        tabela.pack(fill="x", pady=(px(16), 0))
        self.mg_asama = hap(tabela, "", bg=R["altin"], fg=R["lacivert"])
        self.mg_asama.pack(pady=(px(18), px(10)))
        orta = tk.Frame(tabela, bg=R["lacivert"])
        orta.pack()
        self.mg_takim_kutulari = []
        for sutun in (0, 4):
            kutu = tk.Frame(orta, bg=R["lacivert"], width=px(260), height=px(110))
            kutu.grid(row=0, column=sutun, padx=px(10))
            kutu.pack_propagate(False)
            self.mg_takim_kutulari.append(kutu)
        self.mg_s1 = ttk.Spinbox(orta, from_=0, to=5, width=2, style="Skor.TSpinbox",
                                 font=(BASLIK, 26), justify="center")
        self.mg_s1.set(0)
        self.mg_s1.grid(row=0, column=1)
        etiket(orta, ":", 26, R["altin"], baslik=True, bg=R["lacivert"]).grid(row=0, column=2, padx=px(14))
        self.mg_s2 = ttk.Spinbox(orta, from_=0, to=5, width=2, style="Skor.TSpinbox",
                                 font=(BASLIK, 26), justify="center")
        self.mg_s2.set(0)
        self.mg_s2.grid(row=0, column=3)
        self.mg_detay = etiket(tabela, "", 9, "#9AA6B8", bg=R["lacivert"])
        self.mg_detay.pack(pady=(px(6), px(18)))

        alt = tk.Frame(ic, bg=R["kart"])
        alt.pack(fill="x", pady=(px(14), 0))
        ttk.Button(alt, text="SONUCU KAYDET", style="Ana.TButton", command=self.mac_sonucu_kaydet).pack(side="right")

        bilgi = tk.Frame(f, bg=R["altin_acik"])
        bilgi.pack(fill="x", pady=(px(16), 0))
        tk.Frame(bilgi, bg=R["altin"], width=px(4)).pack(side="left", fill="y")
        metin = tk.Frame(bilgi, bg=R["altin_acik"])
        metin.pack(side="left", fill="x", expand=True, padx=px(16), pady=px(12))
        etiket(metin, "TRANSACTION", 10, R["altin_koyu"], baslik=True).pack(anchor="w")
        etiket(metin, "Skor ve (final maçıysa) iki takımın turnuva sırası tek transaction içinde yazılır. "
                      "Adımların hepsi başarılı olursa COMMIT ile kaydedilir; biri hata verirse (örneğin berabere "
                      "skor) ROLLBACK ile hiçbir değişiklik kalmaz.", 10, R["altin_koyu"],
               wraplength=px(900), justify="left").pack(anchor="w")

        dis, self.mg_son = kart(f, "Son girilen sonuçlar", sag="Mac · Takim · Turnuva · Oyun")
        dis.pack(fill="both", expand=True, pady=(px(16), 0))
        self.oynanmamis_maclari_yukle()

    def oynanmamis_maclari_yukle(self):
        _, s = db.sorgula(
            "SELECT m.MacID, tr.TurnuvaAdi, t1.KisaAd, t2.KisaAd, m.Asama, m.MacTarihi, t1.TakimAdi, t2.TakimAdi "
            "FROM dbo.Mac m JOIN dbo.Turnuva tr ON tr.TurnuvaID = m.TurnuvaID "
            "JOIN dbo.Takim t1 ON t1.TakimID = m.Takim1ID JOIN dbo.Takim t2 ON t2.TakimID = m.Takim2ID "
            "WHERE m.Skor1 IS NULL ORDER BY m.MacTarihi")
        self.mg_satirlar = {r[0]: r for r in s}
        self.mg_mac["values"] = [f"{i} | {tur} | {a} - {b} | {asama} | {tarih:%d.%m.%Y %H:%M}"
                                 for i, tur, a, b, asama, tarih, *_ in s]
        if s:
            self.mg_mac.current(0)
        else:
            self.mg_mac.set("")
        self._tabelayi_guncelle()
        for w in list(self.mg_son.winfo_children())[2:]:
            w.destroy()
        _, s = db.sorgula(
            "SELECT TOP 3 o.OyunAdi, t1.TakimAdi, t1.KisaAd, m.Skor1, m.Skor2, t2.TakimAdi, t2.KisaAd, m.Asama, "
            "tr.TurnuvaAdi, m.MacTarihi "
            "FROM dbo.Mac m JOIN dbo.Turnuva tr ON tr.TurnuvaID = m.TurnuvaID JOIN dbo.Oyun o ON o.OyunID = tr.OyunID "
            "JOIN dbo.Takim t1 ON t1.TakimID = m.Takim1ID JOIN dbo.Takim t2 ON t2.TakimID = m.Takim2ID "
            "WHERE m.Skor1 IS NOT NULL ORDER BY m.MacTarihi DESC")
        for oyun, a1, k1, s1, s2, a2, k2, asama, tur, tarih in s:
            self._mac_satiri(self.mg_son, oyun, a1, k1, s1, s2, a2, k2, asama, f"{tur}  ·  {tarih:%d.%m.%Y}",
                             genis=False)

    def _tabelayi_guncelle(self):
        for kutu in self.mg_takim_kutulari:
            for w in kutu.winfo_children():
                w.destroy()
        if not self.mg_mac.get():
            self.mg_asama["text"] = "MAÇ YOK"
            self.mg_detay["text"] = "Sonucu girilecek maç kalmadı."
            return
        _, tur, k1, k2, asama, tarih, ad1, ad2 = self.mg_satirlar[self._id(self.mg_mac.get())]
        for kutu, kisa, ad in zip(self.mg_takim_kutulari, (k1, k2), (ad1, ad2)):
            rozet(kutu, kisa, 56, bg=R["lacivert"]).pack(pady=(px(4), px(6)))
            etiket(kutu, ad, 14, R["krem"], baslik=True, bg=R["lacivert"]).pack()
        self.mg_asama["text"] = buyuk(asama)
        self.mg_detay["text"] = f"{tur}  ·  {tarih:%d.%m.%Y  %H:%M}"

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
        self.genel_bakisi_yenile()

    # ------------------------------------------------------------ 5. Raporlar (İLERİ SORGULAR)
    def _raporlar_sekmesi(self, f):
        ust = self._sayfa_basligi(f, "Raporlar", "İleri SQL sorguları: çok tablolu JOIN, toplama fonksiyonları, "
                                                 "GROUP BY / HAVING")
        secim = tk.Frame(ust, bg=R["krem"])
        secim.place(relx=1, rely=0.5, anchor="e")
        self.rp_secim = ttk.Combobox(secim, width=46, state="readonly", values=list(RAPORLAR))
        self.rp_secim.pack(side="left", padx=(0, px(8)))
        ttk.Button(secim, text="ÇALIŞTIR", style="Ana.TButton", command=self.rapor_calistir).pack(side="left")

        kod = tk.Frame(f, bg=R["lacivert"])
        kod.pack(fill="x", pady=(0, px(14)))
        ust_serit = tk.Frame(kod, bg=R["lacivert2"])
        ust_serit.pack(fill="x")
        etiket(ust_serit, "SQL", 9, R["altin"], baslik=True, bg=R["lacivert2"]).pack(side="left", padx=px(14), pady=px(5))
        self.rp_satir = etiket(ust_serit, "", 9, "#9AA6B8", bg=R["lacivert2"])
        self.rp_satir.pack(side="right", padx=px(14))
        self.rp_sql = tk.Text(kod, height=9, font=("Cascadia Mono", 10), background=R["lacivert"], foreground="#E8E1D1",
                              insertbackground="white", relief="flat", padx=px(14), pady=px(10), borderwidth=0)
        self.rp_sql.pack(fill="x")
        self.rp_sql.tag_configure("anahtar", foreground=R["altin"])
        alan, self.rp_tree = tablo_alani(f)
        alan.pack(fill="both", expand=True)
        if RAPORLAR:
            self.rp_secim.current(0)
            self.rp_secim.bind("<<ComboboxSelected>>", lambda _: self.rapor_calistir())
            self.rapor_calistir()

    def _sql_renklendir(self):
        anahtarlar = ["SELECT", "FROM", "JOIN", "LEFT JOIN", "ON", "WHERE", "GROUP BY", "HAVING", "ORDER BY", "AS",
                      "AND", "OR", "COUNT", "SUM", "AVG", "MIN", "MAX", "CAST", "NULLIF", "DESC", "ASC", "TOP",
                      "DISTINCT", "INNER", "IN", "NOT", "NULL", "IS", "CASE", "WHEN", "THEN", "ELSE", "END"]
        for k in anahtarlar:
            bas = "1.0"
            while True:
                bas = self.rp_sql.search(rf"\m{k}\M", bas, stopindex="end", regexp=True, nocase=False)
                if not bas:
                    break
                son = f"{bas}+{len(k)}c"
                self.rp_sql.tag_add("anahtar", bas, son)
                bas = son

    def rapor_calistir(self):
        sql = RAPORLAR[self.rp_secim.get()].strip()
        self.rp_sql.delete("1.0", "end")
        self.rp_sql.insert("1.0", sql)
        self._sql_renklendir()
        try:
            k, s = db.sorgula(sql)
        except Exception as e:
            messagebox.showerror("Sorgu hatası", hata_metni(e))
            return
        tabloyu_doldur(self.rp_tree, k, s, podyum=True)
        self.rp_satir["text"] = f"{len(s)} satır  ·  {len(k)} sütun"
        self.durum.set(f"Rapor çalıştırıldı: {len(s)} satır döndü.")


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
        try:  # Yüksek çözünürlüklü ekranlarda yazıların bulanık görünmemesi için
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
        try:
            uyg = Uygulama()
            if "--sekme" in sys.argv:  # ör. --sekme 4: uygulama 4. sayfa açık başlar
                uyg.sayfa_goster(int(sys.argv[sys.argv.index("--sekme") + 1]) - 1)
            uyg.mainloop()
        except pyodbc.Error as e:
            messagebox.showerror("Veritabanına bağlanılamadı", hata_metni(e))
