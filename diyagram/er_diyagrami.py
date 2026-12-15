"""EsporTurnuvaDB nihai ER diyagramı (Crow's Foot) -> diyagram/ER_Diyagrami.png
Çalıştırma: python diyagram/er_diyagrami.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Arc

OUT = Path(__file__).with_name("ER_Diyagrami.png")

W = 3.7          # kutu genişliği
HDR = 0.5        # başlık yüksekliği
ROW = 0.31       # satır yüksekliği

C_HDR = "#1f3b57"
C_PK = "#fff4d6"
C_BORDER = "#1f3b57"
C_LINE = "#2b2b2b"

ENT = {
    "Koc": ((0.0, 12.0), [
        ("PK", "KocID", "INT"), ("", "Ad", "NVARCHAR(40)"), ("", "Soyad", "NVARCHAR(40)"),
        ("", "Ulke", "NVARCHAR(40)"), ("FK", "OyunID", "INT")]),
    "Oyun": ((5.6, 12.0), [
        ("PK", "OyunID", "INT"), ("UQ", "OyunAdi", "NVARCHAR(50)"), ("", "Gelistirici", "NVARCHAR(50)"),
        ("", "Tur", "NVARCHAR(20)"), ("", "TakimBasinaOyuncu", "TINYINT")]),
    "Turnuva": ((11.2, 12.0), [
        ("PK", "TurnuvaID", "INT"), ("UQ", "TurnuvaAdi", "NVARCHAR(80)"), ("FK", "OyunID", "INT"),
        ("", "BaslangicTarihi", "DATE"), ("", "BitisTarihi", "DATE"), ("", "Sehir", "NVARCHAR(60)"),
        ("", "OdulHavuzu", "DECIMAL(12,2)")]),
    "Mac": ((16.8, 12.0), [
        ("PK", "MacID", "INT"), ("FK", "TurnuvaID", "INT"), ("FK", "Takim1ID", "INT"),
        ("FK", "Takim2ID", "INT"), ("", "MacTarihi", "DATETIME2(0)"), ("", "Asama", "NVARCHAR(20)"),
        ("", "Skor1", "TINYINT NULL"), ("", "Skor2", "TINYINT NULL")]),
    "TakimKoc": ((0.0, 8.0), [
        ("PK,FK", "TakimID", "INT"), ("PK,FK", "KocID", "INT"), ("", "BaslangicTarihi", "DATE"),
        ("", "BitisTarihi", "DATE NULL")]),
    "Oyuncu": ((5.6, 8.0), [
        ("PK", "OyuncuID", "INT"), ("UQ", "Nick", "NVARCHAR(30)"), ("", "Ad", "NVARCHAR(40)"),
        ("", "Soyad", "NVARCHAR(40)"), ("", "Ulke", "NVARCHAR(40)"), ("", "DogumTarihi", "DATE"),
        ("", "Rol", "NVARCHAR(20)"), ("FK", "TakimID", "INT NULL"), ("FK", "OyunID", "INT")]),
    "TurnuvaKatilim": ((11.2, 8.0), [
        ("PK,FK", "TurnuvaID", "INT"), ("PK,FK", "TakimID", "INT"), ("UQ*", "Seed", "TINYINT"),
        ("", "KayitTarihi", "DATE"), ("", "SonSira", "TINYINT NULL")]),
    "MacIstatistik": ((16.8, 7.6), [
        ("PK,FK", "MacID", "INT"), ("PK,FK", "OyuncuID", "INT"), ("", "Oldurme", "SMALLINT"),
        ("", "Olum", "SMALLINT"), ("", "Asist", "SMALLINT"), ("", "Hasar", "INT")]),
    "Takim": ((2.9, 3.0), [
        ("PK", "TakimID", "INT"), ("UQ", "TakimAdi", "NVARCHAR(50)"), ("UQ", "KisaAd", "NVARCHAR(5)"),
        ("", "Ulke", "NVARCHAR(40)"), ("", "KurulusYili", "SMALLINT"),
        ("", "WebSitesi", "NVARCHAR(100) NULL")]),
}

BOX = {}  # ad -> (sol, sag, ust, alt)


def draw_entity(ax, name, x, y, cols):
    h = HDR + ROW * len(cols) + 0.08
    ax.add_patch(FancyBboxPatch((x, y - h), W, h, boxstyle="round,pad=0,rounding_size=0.08",
                                fc="white", ec=C_BORDER, lw=1.6, zorder=3))
    ax.add_patch(FancyBboxPatch((x, y - HDR), W, HDR, boxstyle="round,pad=0,rounding_size=0.08",
                                fc=C_HDR, ec=C_BORDER, lw=1.6, zorder=4))
    ax.text(x + W / 2, y - HDR / 2, name, ha="center", va="center", color="white",
            fontsize=10.5, fontweight="bold", zorder=5)
    for i, (key, col, typ) in enumerate(cols):
        cy = y - HDR - ROW * (i + 0.5) - 0.04
        if key.startswith("PK"):
            ax.add_patch(plt.Rectangle((x + 0.03, cy - ROW / 2), W - 0.06, ROW, fc=C_PK, ec="none", zorder=3.5))
        ax.text(x + 0.12, cy, key, ha="left", va="center", fontsize=6.8, fontweight="bold",
                color="#8a5a00" if key.startswith("PK") else "#3b5f8a", zorder=5)
        ax.text(x + 0.72, cy, col, ha="left", va="center", fontsize=7.8,
                fontweight="bold" if key.startswith("PK") else "normal", zorder=5)
        ax.text(x + W - 0.1, cy, typ, ha="right", va="center", fontsize=6.8, color="#666666", zorder=5)
    BOX[name] = (x, x + W, y, y - h)


def unit(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = (dx * dx + dy * dy) ** 0.5
    return dx / n, dy / n


def bar(ax, e, d, dist, half=0.14):
    cx, cy = e[0] + d[0] * dist, e[1] + d[1] * dist
    px, py = -d[1], d[0]
    ax.plot([cx - px * half, cx + px * half], [cy - py * half, cy + py * half], color=C_LINE, lw=1.4, zorder=2.5)


def ring(ax, e, d, dist, r=0.08):
    ax.add_patch(Circle((e[0] + d[0] * dist, e[1] + d[1] * dist), r, fc="white", ec=C_LINE, lw=1.3, zorder=2.6))


def crow(ax, e, d, length=0.3, half=0.15):
    ax_, ay_ = e[0] + d[0] * length, e[1] + d[1] * length
    px, py = -d[1], d[0]
    for s in (-1, 0, 1):
        ax.plot([ax_, e[0] + px * half * s], [ay_, e[1] + py * half * s], color=C_LINE, lw=1.3, zorder=2.5)


def end_marker(ax, e, nxt, kind):
    d = unit(e, nxt)            # uçtan çizginin içine doğru yön
    if kind == "1":             # tam olarak bir  ||
        bar(ax, e, d, 0.14); bar(ax, e, d, 0.26)
    elif kind == "01":          # sıfır veya bir  |o
        bar(ax, e, d, 0.14); ring(ax, e, d, 0.34)
    elif kind == "0N":          # sıfır veya çok  o<
        crow(ax, e, d); ring(ax, e, d, 0.42)
    elif kind == "1N":          # bir veya çok    |<
        crow(ax, e, d); bar(ax, e, d, 0.4)


def edge(ax, pts, parent_kind, child_kind, label=None, label_at=None, hop=None):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if hop is None:
        ax.plot(xs, ys, color=C_LINE, lw=1.3, zorder=2)
    else:
        # hop: (segment index, x) yatay segmentte üstten atlama
        i, hx = hop
        for j in range(len(pts) - 1):
            a, b = pts[j], pts[j + 1]
            if j == i:
                sgn = 1 if b[0] > a[0] else -1
                ax.plot([a[0], hx - 0.15 * sgn], [a[1], a[1]], color=C_LINE, lw=1.3, zorder=2)
                ax.plot([hx + 0.15 * sgn, b[0]], [a[1], a[1]], color=C_LINE, lw=1.3, zorder=2)
                ax.add_patch(Arc((hx, a[1]), 0.3, 0.3, theta1=0, theta2=180, color=C_LINE, lw=1.3, zorder=2))
            else:
                ax.plot([a[0], b[0]], [a[1], b[1]], color=C_LINE, lw=1.3, zorder=2)
    end_marker(ax, pts[0], pts[1], parent_kind)
    end_marker(ax, pts[-1], pts[-2], child_kind)
    if label:
        ax.text(*label_at, label, fontsize=7.2, style="italic", color="#444444",
                ha="center", va="center", zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.6))


def main():
    fig, ax = plt.subplots(figsize=(17, 11.5))
    ax.set_xlim(-0.4, 21.0)
    ax.set_ylim(-0.2, 13.3)
    ax.set_aspect("equal")
    ax.axis("off")

    for n, ((x, y), cols) in ENT.items():
        draw_entity(ax, n, x, y, cols)

    L, R, T, B = 0, 1, 2, 3
    b = BOX

    # Oyun 1 -- 0N Koc / Turnuva / Oyuncu
    yk = 11.0
    edge(ax, [(b["Oyun"][L], yk), (b["Koc"][R], yk)], "1", "0N", "uzmanlık", ((b["Oyun"][L] + b["Koc"][R]) / 2, yk + 0.3))
    edge(ax, [(b["Oyun"][R], yk), (b["Turnuva"][L], yk)], "1", "0N", "oynanır", ((b["Oyun"][R] + b["Turnuva"][L]) / 2, yk + 0.3))
    xo = b["Oyun"][L] + W / 2
    edge(ax, [(xo, b["Oyun"][B]), (xo, b["Oyuncu"][T])], "1", "0N", "branş", (xo + 0.55, (b["Oyun"][B] + b["Oyuncu"][T]) / 2))

    # Turnuva 1 -- 0N Mac
    ym = 11.0
    edge(ax, [(b["Turnuva"][R], ym), (b["Mac"][L], ym)], "1", "0N", "içerir", ((b["Turnuva"][R] + b["Mac"][L]) / 2, ym + 0.3))
    # Turnuva 1 -- 0N TurnuvaKatilim
    xt = b["Turnuva"][L] + W / 2
    edge(ax, [(xt, b["Turnuva"][B]), (xt, b["TurnuvaKatilim"][T])], "1", "0N")

    # Koc 1 -- 0N TakimKoc
    xk = b["Koc"][L] + W / 2
    edge(ax, [(xk, b["Koc"][B]), (xk, b["TakimKoc"][T])], "1", "0N")

    # TurnuvaKatilim 1 -- 0N Mac (Takim1, Takim2)
    tk = b["TurnuvaKatilim"]; mc = b["Mac"]
    for yy, lab, xb in ((7.55, "Takim1", 15.55), (7.05, "Takim2", 15.95)):
        ytarget = mc[B] + 0.35 + (0.4 if lab == "Takim1" else 0.0)
        edge(ax, [(tk[R], yy), (xb, yy), (xb, ytarget), (mc[L], ytarget)], "1", "0N",
             lab, (tk[R] + 0.45, yy + 0.2))

    # Mac 1 -- 0N MacIstatistik
    xmi = b["Mac"][L] + W / 2
    edge(ax, [(xmi, b["Mac"][B]), (xmi, b["MacIstatistik"][T])], "1", "0N")

    # Takim 1 -- 0N TakimKoc
    xtk = b["Takim"][L] + 0.35
    edge(ax, [(xtk, b["Takim"][T]), (xtk, b["TakimKoc"][B])], "1", "0N")
    # Takim 0..1 -- 0N Oyuncu (TakimID NULL olabilir)
    xto = b["Oyuncu"][L] + 0.6
    edge(ax, [(xto, b["Takim"][T]), (xto, b["Oyuncu"][B])], "01", "0N", "kadro", (xto + 0.5, (b["Takim"][T] + b["Oyuncu"][B]) / 2))
    # Takim 1 -- 0N TurnuvaKatilim
    yt = b["Takim"][B] + 0.6
    xkt = b["TurnuvaKatilim"][L] + 1.2
    edge(ax, [(b["Takim"][R], yt), (xkt, yt), (xkt, b["TurnuvaKatilim"][B])], "1", "0N",
         "katılır", (b["Takim"][R] + 1.0, yt + 0.25))

    # Oyuncu 1 -- 0N MacIstatistik (Takim-TurnuvaKatilim çizgisini atlar)
    yo = b["Oyuncu"][B] + 0.3
    edge(ax, [(b["Oyuncu"][R], yo), (b["MacIstatistik"][L], yo)], "1", "0N",
         "performans", (b["Oyuncu"][R] + 1.3, yo + 0.25), hop=(0, xkt))

    # Lejant
    lx, ly = 13.2, 3.0
    ax.add_patch(FancyBboxPatch((lx - 0.2, ly - 2.75), 7.6, 3.05, boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#fafafa", ec="#999999", lw=1, zorder=1))
    ax.text(lx, ly, "Gösterim (Crow's Foot)", fontsize=9, fontweight="bold", va="center")
    items = [("1", "tam olarak bir"), ("01", "sıfır veya bir"), ("0N", "sıfır veya çok")]
    for i, (k, txt) in enumerate(items):
        yy = ly - 0.6 - i * 0.55
        ax.plot([lx, lx + 1.4], [yy, yy], color=C_LINE, lw=1.3)
        end_marker(ax, (lx + 1.4, yy), (lx, yy), k)
        ax.text(lx + 1.7, yy, txt, fontsize=8.5, va="center")
    ax.text(lx, ly - 2.3, "PK: birincil anahtar   FK: yabancı anahtar   UQ: tekil\n"
                          "UQ*: (TurnuvaID, Seed) birlikte tekil", fontsize=7.6, va="center", color="#333333")

    ax.text(-0.3, 13.05, "EsporTurnuvaDB — Nihai ER Diyagramı (9 tablo)", fontsize=14, fontweight="bold", va="center")
    fig.savefig(OUT, dpi=170, bbox_inches="tight", facecolor="white")
    print("Kaydedildi:", OUT)


if __name__ == "__main__":
    main()
