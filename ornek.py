"""Raporda anlatılan yöntem: küçük bir örnek haritada iki amaçlı tam kapsama yolu bulur.

  python ornek.py            # birkaç saniye; sonucu yazar ve ornek_sonuc.png dosyasını çizer

Çözüm, serbest hücrelerin ziyaret sırasıdır (ilk hücre başlangıç, son hücre bitiş, ikisi de sabit).
Ardışık iki hücre komşu değilse araya en kısa yol (BFS) girer.
L = adım sayısı, T = dönüş sayısı (90 derece = 1, 180 derece = 2). İkisi birlikte en küçüklenir.
Rapordaki tablolar aynı yöntemin beş deney haritasında 100'er koşusundan elde edilmiştir.
"""
from collections import deque
import numpy as np
from nsga3_secimi import baskin_siralama, referans_yonleri, sec

# S: başlangıç, E: bitiş, #: engel
HARITA = ["............",
          "..##........",
          "..##....###.",
          "........###.",
          "............",
          ".....##.....",
          ".....##.....",
          "............",
          ".##......#..",
          ".##......#..",
          "............",
          "S..........E"]
N, NESIL, HAMLE = 50, 40, 100                         # birey, nesil, çocuk başına hamle
YON = [(1, 0), (-1, 0), (0, 1), (0, -1)]              # aşağı, yukarı, sağ, sol


def donus(a, b):
    return 0 if a == b else 2 if a // 2 == b // 2 else 1


class Izgara:
    def __init__(self, satirlar):
        self.g = np.array([[c == "#" for c in s] for s in satirlar])
        self.hucre = [(r, c) for r in range(self.g.shape[0]) for c in range(self.g.shape[1]) if not self.g[r, c]]
        self.no = {h: i for i, h in enumerate(self.hucre)}
        self.K = len(self.hucre)
        bul = lambda k: next((r, s.index(k)) for r, s in enumerate(satirlar) if k in s)
        self.s, self.e = self.no[bul("S")], self.no[bul("E")]
        self.TC = np.array([[donus(a, b) for b in range(4)] for a in range(4)])
        K = self.K
        self.D = np.full((K, K), -1)                  # en kısa yol uzunluğu
        self.ic = np.zeros((K, K), int)               # ara yoldaki dönüş sayısı
        self.ilk = np.zeros((K, K), int)              # ara yolun ilk yönü
        self.son = np.zeros((K, K), int)              # ara yolun son yönü
        self.ata = np.full((K, K), -1)
        for a in range(K):
            self._bfs(a)
        assert (self.D >= 0).all(), "erişilemeyen hücre var"

    def _bfs(self, a):
        self.D[a, a] = 0
        q = deque([a])
        while q:
            u = q.popleft()
            for y, (dr, dc) in enumerate(YON):
                v = self.no.get((self.hucre[u][0] + dr, self.hucre[u][1] + dc))
                if v is None or self.D[a, v] >= 0:
                    continue
                self.D[a, v] = self.D[a, u] + 1
                self.ata[a, v] = u
                self.son[a, v] = y
                self.ilk[a, v] = y if u == a else self.ilk[a, u]
                self.ic[a, v] = 0 if u == a else self.ic[a, u] + self.TC[self.son[a, u], y]
                q.append(v)

    def LT(self, X):
        a, b = X[:-1], X[1:]
        T = self.ic[a, b].sum() + self.TC[self.son[a[:-1], b[:-1]], self.ilk[a[1:], b[1:]]].sum()
        return float(self.D[a, b].sum()), float(T)

    def yol(self, X):
        """Ziyaret sırasını adım adım yürünen hücre listesine çevirir."""
        out = [self.hucre[X[0]]]
        for a, b in zip(X[:-1], X[1:]):
            ara = []
            while b != a:
                ara.append(self.hucre[b])
                b = self.ata[a, b]
            out += ara[::-1]
        return out


def baslangic(h):
    """Her adımda en yakın gezilmemiş hücreye git; eşitlikte listedeki ilk hücreyi al. Bitiş en sona taşınır."""
    X, gezildi = [h.s], np.zeros(h.K, bool)
    gezildi[h.s] = True
    while len(X) < h.K:
        d = np.where(gezildi, h.K, h.D[X[-1]])
        X.append(int(d.argmin()))
        gezildi[X[-1]] = True
    X = np.array(X)
    j = int(np.flatnonzero(X == h.e)[0])
    X[[-1, j]] = X[[j, -1]]
    return X


def konum_sec(X, D, rng):
    """Yerel maliyet c_k = (d(k-1,k) + d(k,k+1)) / 2; ağırlık (c_k - 1 + eps)^0.5, olasılığın %5'i eşit dağıtılır."""
    c = 0.5 * (D[X[:-2], X[1:-1]] + D[X[1:-1], X[2:]])
    p = (c - 1 + 1e-6) ** 0.5
    q = np.cumsum(0.05 / len(p) + 0.95 * p / p.sum())
    return 1 + min(int(np.searchsorted(q, rng.random() * q[-1])), len(p) - 1)


def hamle_yap(X, D, donor, rng):
    """Bilinen üç hamleden biri: ters çevirme, takas, donörden öğrenme. Uçlar değişmez."""
    K, Y = len(X), X.copy()
    i, j = konum_sec(X, D, rng), rng.integers(1, K - 1)
    tur = rng.integers(3)
    if tur == 0:
        a, b = min(i, j), max(i, j)
        Y[a:b + 1] = X[a:b + 1][::-1]
    elif tur == 1:
        Y[i], Y[j] = X[j], X[i]
    else:                                             # donörde X[i]'den sonra gelen hücreyi X[i]'nin yanına getir
        c = int(np.flatnonzero(donor == X[i])[0])
        j = int(np.flatnonzero(X == donor[c + 1])[0])
        a, b = (i + 1, j) if j > i else (j, i - 1)
        if 1 <= a < b <= K - 2:
            Y[a:b + 1] = X[a:b + 1][::-1]
    return Y


def coz(h, tohum=0):
    rng = np.random.default_rng(tohum)
    R = referans_yonleri(N)
    pop = np.array([baslangic(h) for _ in range(N)])
    F = np.array([h.LT(X) for X in pop])
    ilk_cephe = sorted({tuple(F[i]) for i in baskin_siralama(F)[0]})
    for _ in range(NESIL):
        cocuk, FC = [], []
        for _ in range(N):
            a, b = rng.integers(N, size=2)            # ikili turnuva
            p = b if (F[b] <= F[a]).all() else a
            X, (L, T) = pop[p].copy(), F[p]
            w = np.exp(rng.uniform(np.log(0.05), np.log(5)))      # çocuğun dönüşe verdiği önem
            donor = pop[rng.integers(N)]
            for _ in range(HAMLE):
                Y = hamle_yap(X, h.D, donor, rng)
                L2, T2 = h.LT(Y)
                if L2 + w * T2 <= L + w * T:
                    X, L, T = Y, L2, T2
            cocuk.append(X)
            FC.append((L, T))
        hepsi, FH = np.vstack([pop, cocuk]), np.vstack([F, FC])
        s = sec(FH, N, R, rng)
        pop, F = hepsi[s], FH[s]
    cephe = {tuple(F[i]): pop[i] for i in baskin_siralama(F)[0]}
    return ilk_cephe, dict(sorted(cephe.items()))


def ciz(h, cephe, dosya):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    uc = [min(cephe), min(cephe, key=lambda z: (z[1], z[0]))]
    fig, eks = plt.subplots(1, 2, figsize=(7, 3.8), layout="constrained")
    for ax, z, ad in zip(eks, uc, ("En kısa yol", "En az dönüş")):
        ax.imshow(h.g, cmap=matplotlib.colors.ListedColormap(["white", "#5A5A5A"]))
        y = np.array(h.yol(cephe[z]))
        ax.plot(y[:, 1], y[:, 0], color="#C0392B", lw=1.8)
        ax.plot(*h.hucre[h.s][::-1], "o", color="#1B7837", ms=9, label="Başlangıç")
        ax.plot(*h.hucre[h.e][::-1], "D", color="black", ms=8, label="Bitiş")
        ax.set_title(f"{ad}: L = {z[0]:.0f}, T = {z[1]:.0f}", loc="left", fontsize=11)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.legend(*eks[0].get_legend_handles_labels(), loc="outside lower center", ncols=2, frameon=False)
    fig.savefig(dosya, dpi=150)


if __name__ == "__main__":
    h = Izgara(HARITA)
    ilk, cephe = coz(h)
    for z, X in cephe.items():                        # her çözüm gerçekten geçerli mi?
        y = h.yol(X)
        assert len(set(y)) == h.K and len(y) - 1 == z[0] and X[0] == h.s and X[-1] == h.e
        d = [YON.index((b[0] - a[0], b[1] - a[1])) for a, b in zip(y[:-1], y[1:])]
        assert sum(donus(a, b) for a, b in zip(d[:-1], d[1:])) == z[1]
    print(f"{h.K} serbest hücre, en kısa olası yol {h.K - 1} adımdan az olamaz")
    print("başlangıç çözümleri (L, T):", [(int(a), int(b)) for a, b in ilk])
    print("bulunan çözümler   (L, T):", [(int(a), int(b)) for a, b in cephe])
    ciz(h, cephe, "ornek_sonuc.png")
