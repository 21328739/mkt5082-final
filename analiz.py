"""sonuclar/sonuclar.json dosyasından rapordaki tabloları üretir.

E(c) = L + c*T, cephedeki en uygun noktadan alınır. Mann-Whitney U (iki yönlü), rakip başına 15 testte Holm düzeltmesi,
etki büyüklüğü A12 (0,5'ten büyük: önerilen yöntem daha iyi).
"""
import json
from pathlib import Path
import numpy as np
from scipy.stats import mannwhitneyu

KAYIT = Path(__file__).resolve().parent / "sonuclar" / "sonuclar.json"
HARITA, YONTEM = ["1", "2", "3", "4", "W"], ["LPC", "LPC6x", "TPLP", "Onerilen"]
RAKIP = ["LPC", "LPC6x", "TPLP"]
OLCUT = {"L": lambda c: c[:, 0].min(), "T": lambda c: c[:, 1].min(), "E1": lambda c: (c[:, 0] + c[:, 1]).min()}


def oku(yol=KAYIT):
    kosu = {}
    for r in json.load(open(yol)):
        kosu.setdefault((r["harita"], r["yontem"]), {})[r["kosu"]] = np.array(r["cephe"], float)
    return kosu


def baskin(cephe, z):
    """Cephede z'yi baskılayan en az bir çözüm var mı?"""
    return bool(((cephe <= z).all(1) & (cephe < z).any(1)).any())


def holm(p):
    p = np.asarray(p)
    sira = np.argsort(p)
    d = np.maximum.accumulate(p[sira] * (len(p) - np.arange(len(p))))
    out = np.empty(len(p))
    out[sira] = np.minimum(d, 1)
    return out


def ozet(kosu):
    satir = []
    for m in HARITA:
        for y in YONTEM:
            s = kosu[m, y]
            d = {k: np.array([f(c) for c in s.values()]) for k, f in OLCUT.items()}
            satir.append(dict(harita=m, yontem=y, n=len(s), nokta=np.mean([len(c) for c in s.values()]),
                              **{k: (v.mean(), v.std(ddof=1)) for k, v in d.items()}))
    return satir


def testler(kosu):
    out = {}
    for y in RAKIP:
        rows = []
        for m in HARITA:
            for k, f in OLCUT.items():
                a = np.array([f(c) for c in kosu[m, "Onerilen"].values()])
                b = np.array([f(c) for c in kosu[m, y].values()])
                U = mannwhitneyu(b, a, alternative="two-sided", method="asymptotic")
                rows.append(dict(harita=m, olcut=k, p=U.pvalue, A12=U.statistic / (len(a) * len(b))))
        for r, q in zip(rows, holm([r["p"] for r in rows])):
            r["p_holm"] = q
        out[y] = rows
    return out


def baskinlik(kosu):
    """Aynı koşu numarasında: (önerilen rakibi baskılıyor, rakip cephenin tamamını baskılıyor)."""
    out = {}
    for y in RAKIP:
        for m in HARITA:
            A, B = kosu[m, "Onerilen"], kosu[m, y]
            out[y, m] = (sum(baskin(A[i], B[i][0]) for i in A),
                         sum(all(baskin(B[i], z) for z in A[i]) for i in A))
    return out


if __name__ == "__main__":
    kosu = oku()
    print("harita yontem    n  nokta        L            T            E(1)")
    for r in ozet(kosu):
        print(f"{r['harita']:>6} {r['yontem']:9s}{r['n']:4d} {r['nokta']:5.1f}  " +
              "  ".join(f"{r[k][0]:7.1f}±{r[k][1]:4.1f}" for k in ("L", "T", "E1")))
    T, B = testler(kosu), baskinlik(kosu)
    for y in RAKIP:
        print(f"\nOnerilen - {y}: p_Holm (A12)")
        for m in HARITA:
            print(f"{m:>6} " + "  ".join(f"{r['olcut']}: {r['p_holm']:.1e} ({r['A12']:.2f})" for r in T[y] if r["harita"] == m) +
                  f"  baskinlik {B[y, m][0]}/100, tersi {B[y, m][1]}/100")
        print("toplam baskinlik:", sum(B[y, m][0] for m in HARITA), "/ 500")
