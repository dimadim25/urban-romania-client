#!/usr/bin/env python3
"""Scrie data/colorcycle.dat pentru SkyGFX (colorFilter=Mobile): culorile noastre pe ora si vreme.
Format citit de SkyGFX 4.2b: 23 de vremi x 8 ore, 12 numere pe rand (rosu, verde, albastru: r g b plus).
SkyGFX imparte totul la 1.5, deci "neschimbat" inseamna 1.5 pe diagonala. Se aplica inaintea interfetei."""
import pathlib, sys
ORE = (0, 5, 6, 7, 12, 19, 20, 22)
#        castig contrast saturatie  nuanta (r, g, b)
ORA = {0: (1.48, 1.01, 0.84, (1, 1, 1)), 5: (1.44, 1.01, 0.86, (1, 1, 1)),
       6: (1.15, 1.08, 1.12, (1.06, 0.99, 0.96)), 7: (1.12, 1.08, 1.12, (1.02, 1.00, 0.97)),
       12: (1.10, 1.07, 1.12, (1, 1, 1)), 19: (1.14, 1.07, 1.12, (1.04, 1.00, 0.95)),
       20: (1.15, 1.09, 1.14, (1.06, 0.98, 0.98)), 22: (1.46, 1.01, 0.86, (1, 1, 1))}
INNORAT, PLOAIE = {4, 7, 12, 15}, {8, 9, 16}      # mai reci si mai putin colorate
NEUTRU = {19, 20, 21, 22}                          # furtuna de nisip, sub apa, interioare
# Noaptea, vremea din Los Santos bate tare in verde (masurat pe ziduri si trotuare: R/G 0.67, B/G 0.75).
# O aducem la un albastru discret; vremea 8 (ploaie) primeste jumatate.
VERDE = {0: 1, 5: 1, 6: 0.5, 7: 0, 12: 0, 19: 0.3, 20: 0.7, 22: 1}
CORECTIE = (1.14, 0.87, 1.19)
# Ziua bate in portocaliu (asfalt R/G 1.28, B/G 0.68), iar cerul e turcoaz. Mai putin rosu, mai mult albastru,
# si scoatem verde de unde albastrul domina (cerul).
ZI = {0: 0, 5: 0, 6: 0.4, 7: 1, 12: 1, 19: 0.75, 20: 0.35, 22: 0}
ZI_NUANTA, ZI_CER = (0.94, 1.0, 1.26), 0.35
PIVOT, L = 0.30, (0.299, 0.587, 0.114)

def matrice(vreme, ora):
    castig, contrast, sat, nuanta = ORA[ora]
    if vreme in NEUTRU: castig, contrast, sat, nuanta = 1.15, 1.04, 1.05, (1, 1, 1)
    elif vreme in INNORAT: sat -= 0.08; nuanta = tuple((n + m) / 2 for n, m in zip(nuanta, (0.98, 1, 1.03)))
    elif vreme in PLOAIE: sat -= 0.12; contrast -= 0.02; nuanta = tuple((n + m) / 2 for n, m in zip(nuanta, (0.96, 1, 1.05)))
    v = VERDE[ora] * (1 if vreme <= 4 else 0.5 if vreme == 8 else 0)
    nuanta = tuple(n * (1 + (c - 1) * v) for n, c in zip(nuanta, CORECTIE))
    z = ZI[ora] * (1 if vreme <= 4 else 0)
    nuanta = tuple(n * (1 + (c - 1) * z) for n, c in zip(nuanta, ZI_NUANTA)); sat -= 0.10 * z
    rand = []
    for i in range(3):
        k = castig * contrast * nuanta[i]
        rand.append([k * (L[j] * (1 - sat) + (sat if i == j else 0)) for j in range(3)] + [PIVOT * (1 - contrast)])
    # verde -= cer * (albastru - lumina)
    lumina = [sum(L[i] * rand[i][j] for i in range(3)) for j in range(4)]
    rand[1] = [g + ZI_CER * z * (l - b) for g, b, l in zip(rand[1], rand[2], lumina)]
    return rand

if __name__ == "__main__":
    # SkyGFX scade 0.13 * (suma - 1.7) din randurile luminoase; punem inapoi, altfel umbrele se coloreaza
    def rand(r):
        r = [1.5 * x for x in r]; r[3] += 0.13 * max(0, sum(r[:3]) - 1.7); return r
    linii = [" ".join(f"{x:.4f}" for r in matrice(v, o) for x in rand(r)) for v in range(23) for o in ORE]
    pathlib.Path(sys.argv[1]).write_text("\r\n".join(linii) + "\r\n", newline="")
