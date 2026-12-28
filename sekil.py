"""Rapordaki Şekil 2'yi (bütün koşuların çözümleri) kayıtlı sonuçlardan çizer: python sekil.py -> sonuclar.pdf"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import analiz

RENK = {"LPC": "#4C78A8", "TPLP": "#B7791F", "Onerilen": "#C0392B"}
ISARET = {"LPC": "o", "TPLP": "s", "Onerilen": "^"}
AD = {"LPC": "LPC", "TPLP": "TPLP", "Onerilen": "Önerilen"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 9, "xtick.labelsize": 7,
                     "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "legend.frameon": False})
kosu = analiz.oku()
fig, eks = plt.subplots(1, 5, figsize=(7.1, 2.25), layout="constrained")
for ax, m in zip(eks, analiz.HARITA):
    for y in ("TPLP", "LPC", "Onerilen"):
        P = np.vstack(list(kosu[m, y].values()))
        ax.plot(P[:, 0], P[:, 1], ISARET[y], ms=3, mfc=RENK[y], mec="none", alpha=.45)
        ax.plot([], [], ISARET[y], ms=5, mfc=RENK[y], mec="none", label=AD[y])
    ax.margins(.07)
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(4, integer=True))
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5, integer=True))
    ax.set_title(f"Harita {m}", loc="left")
eks[0].set_ylabel("Dönüş sayısı, T")
eks[2].set_xlabel("Yol uzunluğu, L (adım)")
fig.legend(*eks[0].get_legend_handles_labels(), loc="outside lower center", ncols=3)
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "sonuclar.pdf", bbox_inches="tight")
