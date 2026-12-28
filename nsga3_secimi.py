"""NSGA-III çevresel seçimi (Deb ve Jain 2014), iki amaç için.

Normalizasyon sadeleştirilmiştir: uç nokta/kesişim hesabı yerine seçime giren bireylerin
en küçük ve en büyük amaç değerleri kullanılır.
"""
import numpy as np


def baskin_siralama(F):
    n = len(F)
    S = [[] for _ in range(n)]
    say = np.zeros(n, int)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if np.all(F[i] <= F[j]) and np.any(F[i] < F[j]):
                S[i].append(j)
            elif np.all(F[j] <= F[i]) and np.any(F[j] < F[i]):
                say[i] += 1
    katmanlar = []
    simdi = [i for i in range(n) if say[i] == 0]
    while simdi:
        katmanlar.append(simdi)
        sonraki = []
        for i in simdi:
            for j in S[i]:
                say[j] -= 1
                if say[j] == 0:
                    sonraki.append(j)
        simdi = sonraki
    return katmanlar


def referans_yonleri(n):
    return np.array([[i / (n - 1), 1 - i / (n - 1)] for i in range(n)])


def sec(F, N, R, rng):
    """F içinden N bireyin indislerini döndürür."""
    secilen = []
    for kat in baskin_siralama(F):
        if len(secilen) + len(kat) <= N:
            secilen += kat
        else:
            sonkat = kat
            break
    else:
        return np.array(secilen)
    if len(secilen) == N:
        return np.array(secilen)
    St = np.array(secilen + sonkat)
    alt, ust = F[St].min(0), F[St].max(0)
    Z = (F[St] - alt) / np.where(ust - alt > 1e-9, ust - alt, 1)
    Rn = R / np.linalg.norm(R, axis=1, keepdims=True)
    izd = Z @ Rn.T
    uzak = np.sqrt(np.maximum((Z ** 2).sum(1)[:, None] - izd ** 2, 0))
    yon, dmin = uzak.argmin(1), uzak.min(1)
    nis = np.zeros(len(R), int)
    for k in range(len(secilen)):
        nis[yon[k]] += 1
    aday = list(range(len(secilen), len(St)))
    while len(secilen) < N:
        dolu = [r for r in range(len(R)) if any(yon[c] == r for c in aday)]
        enaz = min(nis[r] for r in dolu)
        j = rng.choice([r for r in dolu if nis[r] == enaz])
        cj = [c for c in aday if yon[c] == j]
        c = min(cj, key=lambda k: dmin[k]) if nis[j] == 0 else rng.choice(cj)
        secilen.append(St[c])
        aday.remove(c)
        nis[j] += 1
    return np.array(secilen)
