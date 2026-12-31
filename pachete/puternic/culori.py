#!/usr/bin/env python3
"""Scrie data/colorcycle.dat pentru SkyGFX (colorFilter=Mobile): culorile noastre pe ora si vreme.
Format citit de SkyGFX 4.2b: 23 de vremi x 8 ore, 12 numere pe rand (rosu, verde, albastru: r g b plus).
Merge numai cu skygfx.asi reparat de repara() din construieste.py: originalul imparte la suma culorilor din ciclul zilei,
care poate fi zero (ecran negru, 0.2.5). Reparat, diagonala este inmultita mereu cu 0.6, iar tot tabelul impartit la 1.5."""
import pathlib, sys
ORE = (0, 5, 6, 7, 12, 19, 20, 22)
#      castig contrast saturatie  nuanta (r, g, b)
ORA = {0: (1.30, 1.02, 1.00, (0.93, 0.99, 1.12)), 5: (1.28, 1.02, 1.00, (0.94, 0.99, 1.11)),
       6: (1.22, 1.03, 1.04, (1.03, 0.99, 1.00)), 7: (1.18, 1.05, 1.06, (1.04, 1.00, 0.96)),
       12: (1.15, 1.06, 1.06, (1.02, 1.00, 0.98)), 19: (1.18, 1.05, 1.08, (1.08, 0.99, 0.92)),
       20: (1.22, 1.03, 1.05, (1.05, 0.98, 0.99)), 22: (1.28, 1.02, 1.00, (0.95, 0.99, 1.10))}
INNORAT, PLOAIE = {4, 7, 12, 15}, {8, 9, 16}      # mai reci si mai putin colorate
NEUTRU = {19, 20, 21, 22}                          # furtuna de nisip, sub apa, interioare
CER = {7: 1, 12: 1, 19: 0.6}                       # scoate verde unde domina albastrul: cerul nu mai e turcoaz
PIVOT, L = 0.30, (0.299, 0.587, 0.114)

def matrice(vreme, ora):
    castig, contrast, sat, nuanta = ORA[ora]
    if vreme in NEUTRU: castig, contrast, sat, nuanta = 1.15, 1.02, 1.02, (1, 1, 1)
    elif vreme in INNORAT: sat -= 0.08; nuanta = tuple((n + m) / 2 for n, m in zip(nuanta, (0.98, 1, 1.03)))
    elif vreme in PLOAIE: sat -= 0.12; nuanta = tuple((n + m) / 2 for n, m in zip(nuanta, (0.96, 1, 1.05)))
    rand = []
    for i in range(3):
        k = castig * contrast * nuanta[i]
        rand.append([k * (L[j] * (1 - sat) + (sat if i == j else 0)) for j in range(3)] + [PIVOT * (1 - contrast)])
    c = 0.25 * CER.get(ora, 0) * (vreme not in NEUTRU)
    lumina = [sum(L[i] * rand[i][j] for i in range(3)) for j in range(4)]
    rand[1] = [g + c * (l - b) for g, b, l in zip(rand[1], rand[2], lumina)]
    return rand

def in_fisier(m):
    r = [[1.5 * x / (0.6 if i == j else 1) for j, x in enumerate(l)] for i, l in enumerate(m)]
    for l in r: l[3] += 0.13 * max(0, sum(l[:3]) - 1.7)        # SkyGFX o scade la citire
    return r

if __name__ == "__main__":
    linii = [" ".join(f"{x:.4f}" for l in in_fisier(matrice(v, o)) for x in l) for v in range(23) for o in ORE]
    pathlib.Path(sys.argv[1]).write_text("\r\n".join(linii) + "\r\n", newline="")
