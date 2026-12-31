"""Berlina de politie Urban Romania: forma calculata de la zero (metri, sol la z=0, inainte = +y, dreapta = +x).
Ruleaza in Blender: blender -b -P model.py -- <iesire.pkl>"""
import sys, math, pickle, random
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

# ---------- curbe
def catmull(P, n):
    P = np.array(P, float); r = []
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]
        for t in np.linspace(0, 1, n, endpoint=False): r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(r + [P[-1]])
def lin(x, T):
    T = sorted(T); return float(np.interp(x, [a for a, _ in T], [b for _, b in T]))
def neted(x, a, b): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

PLAN = catmull([(0, 2.19), (.34, 2.178), (.62, 2.135), (.79, 2.03), (.862, 1.86), (.885, 1.62), (.895, 1.3), (.905, .8), (.907, 0), (.905, -.8), (.895, -1.3),
                (.885, -1.7), (.865, -1.93), (.79, -2.11), (.60, -2.185), (.32, -2.21), (0, -2.22)], 24)
PS = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(PLAN, axis=0).T))]); LUNG = PS[-1]
def plan(s): return np.array([np.interp(s, PS, PLAN[:, 0]), np.interp(s, PS, PLAN[:, 1])])
def normala(s):
    a, b = plan(max(0, s - .03)), plan(min(LUNG, s + .03)); t = (b - a) / np.linalg.norm(b - a); return np.array([-t[1], t[0]])
def s_y(y): return float(np.interp(-y, -PLAN[:, 1], PS))        # pe flanc
def s_x(x, spate=False):                                          # pe fata sau pe spate
    m = PLAN[:, 1] < 0 if spate else PLAN[:, 1] > 0; X, S = PLAN[m, 0], PS[m]
    k = np.argmax(X) if not spate else 0
    return float(np.interp(x, X[:k + 1], S[:k + 1])) if not spate else float(np.interp(-x, -X, S))

SOL = .17
CENTURA = [(-2.22, 1.085), (-1.65, 1.075), (-1.0, 1.035), (0, .990), (.9, .965), (1.3, .945), (1.7, .905), (2.0, .855), (2.12, .825), (2.19, .805)]
def sus(y): return lin(y, CENTURA)
FLANC = [(0, -.075), (.06, -.03), (.16, -.012), (.34, 0), (.44, -.012), (.60, -.004), (.70, .006), (.765, .016), (.80, .002), (.90, -.008), (.965, -.026), (1, -.055)]
FATA = [(0, -.13), (.08, -.05), (.2, .0), (.42, .012), (.56, .0), (.66, -.014), (.82, -.026), (.94, -.045), (1, -.08)]
SPATE = [(0, -.12), (.08, -.04), (.18, .0), (.40, .014), (.50, .0), (.56, -.03), (.72, -.035), (.90, -.02), (.96, -.035), (1, -.075)]
AXE = (1.36, -1.29); ROATA = .325; ARC = .385
def flanc(s, z):
    """Punct pe invelisul caroseriei: s = drumul pe contur din mijlocul fetei, z = inaltimea."""
    p, n = plan(s), normala(s); y = p[1]; q = (z - SOL) / (sus(y) - SOL)
    f, r = neted(y, 1.45, 2.05), neted(-y, 1.55, 2.08)
    d = lin(q, FLANC) * (1 - f - r) + lin(q, FATA) * f + lin(q, SPATE) * r
    for a in AXE:
        R = math.hypot(y - a, z - ROATA); d += .020 * math.exp(-((R - ARC) / .045) ** 2) * (abs(p[0]) > .8)
    p = p + n * d
    return np.array([max(p[0], 0) if s < .02 or s > LUNG - .02 else p[0], p[1], z])
def latime(y): s = s_y(y); return flanc(s, sus(y))[0]
def capac(x, y):
    """Suprafata de sus: capota, umeri, portbagaj."""
    y0 = y; y = y + .08 * neted(y, 1.55, 2.10) - .075 * neted(-y, 1.65, 2.14)      # marginea invelisului este trasa spre interior
    w = max(.2, latime(min(2.1, max(-2.14, y)))); k = max(0, 1 - (x / w) ** 2)
    boltire = lin(y, [(-2.22, .012), (-1.6, .02), (.8, .045), (1.6, .055), (2.05, .03), (2.19, .01)])
    creasta = .012 * math.exp(-((abs(x) - .52) / .07) ** 2) * neted(y, .9, 1.2) * (1 - neted(y, 1.85, 2.1))
    return np.array([x, y0, sus(y) + boltire * k ** .8 + creasta])

JOS = catmull([(0, 1.06), (.45, 1.02), (.70, .88), (.79, .63), (.822, .25), (.83, -.20), (.822, -.65), (.79, -1.10), (.71, -1.42), (.45, -1.57), (0, -1.62)], 20)
SUS = catmull([(0, .24), (.33, .22), (.49, .15), (.55, .02), (.58, -.12), (.592, -.32), (.592, -.62), (.575, -.88), (.51, -1.05), (.33, -1.13), (0, -1.16)], 20)
def curba(C, u): i = u * (len(C) - 1); return np.array([np.interp(i, range(len(C)), C[:, k]) for k in (0, 1)])
def z_plafon(x, y): return 1.435 + .065 * max(0, 1 - (x / .62) ** 2) ** .7 * (1 - .55 * abs((y + .42) / .75) ** 2.5) - .02 * max(0, abs((y + .42) / .7)) ** 3
def cabina(u, t):
    a, b = curba(JOS, u), curba(SUS, u); za, zb = capac(*a)[2] - .004, z_plafon(*b)
    p = a + (b - a) * t; n = a - b; n = n / (np.linalg.norm(n) + 1e-9); b0 = .030 * math.sin(math.pi * t)
    c = np.array([p[0] + n[0] * b0, p[1] + n[1] * b0, za + (zb - za) * (t + .06 * math.sin(math.pi * t))])
    if u < .004 or u > .996: c[0] = 0
    return c
def plafon(x, y): return np.array([x, y, z_plafon(x, y)])

# ---------- plase
class Plasa:
    def __init__(s): s.v, s.f, s.uv, s.m = [], [], [], []
    def pune(s, v, f, uv, m):
        k = len(s.v); s.v += [tuple(map(float, a)) for a in v]; s.uv += [tuple(map(float, a)) for a in uv]; s.f += [tuple(i + k for i in t) for t in f]; s.m += [m] * len(f)
    def oglinda(s, uvo=None):
        """Partea stanga: x -> -x, cu UV-ul benzii din stanga"""
        o = Plasa(); o.v = [(-x, y, z) for x, y, z in s.v]; o.uv = [uvo(*a) if uvo else a for a in s.uv]; o.f = [(a, c, b) for a, b, c in s.f]; o.m = list(s.m); return o
    def plus(s, o): k = len(s.v); s.v += o.v; s.uv += o.uv; s.f += [tuple(i + k for i in t) for t in o.f]; s.m += o.m; return s
    def muta(s, x=0, y=0, z=0): s.v = [(a + x, b + y, c + z) for a, b, c in s.v]; return s
    def copie(s): o = Plasa(); o.v, o.f, o.uv, o.m = list(s.v), list(s.f), list(s.uv), list(s.m); return o

def dese(P, pas):
    r = []
    for i, a in enumerate(P):
        b = P[(i + 1) % len(P)]; n = max(1, int(math.ceil(math.dist(a, b) / pas)))
        r += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return r
def inauntru(p, P):
    c = False; x, y = p
    for i in range(len(P)):
        (a, b), (d, e) = P[i], P[i - 1]
        if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a: c = not c
    return c
def dist_contur(p, P):
    q = np.array(p); A = np.array(P); B = np.roll(A, -1, 0); d = B - A
    t = np.clip(((q - A) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); return np.min(np.hypot(*(A + d * t[:, None] - q).T))

def panou(contur, harta, uv, mat, pas=.09, pasc=.05, gauri=(), buza=.022, mat_buza=None, scara=(1, 1), catre=None):
    """Panou = poligon in domeniul 2D, asezat pe suprafata harta(a, b); buza = marginea indoita spre interior."""
    P = dese(contur, pasc); G = [dese(g, pasc * .8) for g in gauri]; pct = [tuple(p) for p in P]; mu = [(i, (i + 1) % len(P)) for i in range(len(P))]
    for g in G: k = len(pct); pct += g; mu += [(k + i, k + (i + 1) % len(g)) for i in range(len(g))]
    a0, a1 = min(p[0] for p in P), max(p[0] for p in P); b0, b1 = min(p[1] for p in P), max(p[1] for p in P)
    pa, pb = pas / scara[0], pas / scara[1]
    for i in range(1, int((a1 - a0) / pa) + 1):
        for j in range(1, int((b1 - b0) / pb) + 1):
            q = (a0 + (a1 - a0) * i / (int((a1 - a0) / pa) + 1), b0 + (b1 - b0) * j / (int((b1 - b0) / pb) + 1))
            if inauntru(q, P) and not any(inauntru(q, g) for g in G) and dist_contur(q, P) > pasc * .55 and all(dist_contur(q, g) > pasc * .5 for g in G): pct.append(q)
    V, _, F, *_ = delaunay_2d_cdt([Vector(p) for p in pct], mu, [], 0, 1e-6)
    V = [tuple(v) for v in V]; v3 = [harta(*p) for p in V]; r = Plasa(); T = []
    for f in F:
        c = (sum(V[i][0] for i in f) / 3, sum(V[i][1] for i in f) / 3)
        if inauntru(c, P) and not any(inauntru(c, g) for g in G): T.append(tuple(f))
    # orientare spre exterior
    centru = np.array(catre if catre is not None else (0, 0, .75)); s = 0
    for a, b, c in T: n = np.cross(v3[b] - v3[a], v3[c] - v3[a]); s += np.dot(n, (v3[a] + v3[b] + v3[c]) / 3 - centru)
    if s < 0: T = [(a, c, b) for a, b, c in T]
    r.pune(v3, T, [uv(*p) for p in V], mat)
    if buza:
        nr = {}
        for a, b, c in T:
            n = np.cross(v3[b] - v3[a], v3[c] - v3[a])
            for i in (a, b, c): nr[i] = nr.get(i, 0) + n
        margini = {}
        for t in T:
            for i in range(3): e = (t[i], t[(i + 1) % 3]); margini[e] = margini.get(e, 0) + 1
        for (i, j) in [e for e in margini if (e[1], e[0]) not in margini]:
            ni, nj = (nr[k] / (np.linalg.norm(nr[k]) + 1e-12) for k in (i, j))
            r.pune([v3[i], v3[j], v3[j] - nj * buza, v3[i] - ni * buza], [(1, 0, 3), (1, 3, 2)], [uv(*V[i]), uv(*V[j]), uv(*V[j]), uv(*V[i])], mat_buza or mat)
    return r

# ---------- UV: textura 'politie' 2048 x 1024. Sus banda din dreapta, apoi cea din stanga, apoi capota si zona alba
B_L, B_H, B_Z = 6.0, .30, (.10, 1.13)                             # banda: 6 m x 1 m pe 0.30 din inaltime
def uv_dr(s, z): return (1 - s / B_L, B_H * (B_Z[1] - z) / 1.03)    # privit din dreapta, fata masinii este in dreapta
def uv_st(u, v): return (1 - u, v + B_H)                          # in stanga fata este in stanga
def uv_capota(x, y): return (.02 + .30 * (x + .85) / 1.7, .62 + .36 * (2.22 - y) / 1.42)
def uv_spate(x, y): return (.36 + .30 * (x + .85) / 1.7, .62 + .18 * (y + 2.25) / .8)
def alb(*_): return (.85, .92)
def fara(*_): return (0, 0)
CAROS, NEGRU, STICLA, CROM, FAR_S, FAR_D, STOP_S, STOP_D, INTERIOR, ROATA_M, CAUCIUC, ALBASTRU, ROSU, GRILA, PLACA_F, NUMAR, SEMNAL, SCAUN, BORD, TRICOLOR = range(20)

def cerc(cy, cz, r, a0, a1, n): return [(cy + r * math.cos(a), cz + r * math.sin(a)) for a in np.linspace(a0, a1, n)]
def arc_roata(axa, r=ARC):
    """Conturul decupajului rotii in domeniul (s, z), din fata spre spate, peste roata"""
    u = math.asin((ROATA - SOL) / r); return [(s_y(y), z) for y, z in cerc(axa, ROATA, r, -u, math.pi + u, 22)]

R = 0.004                                                          # jumatate de rost
def construieste():
    C = {}
    sf, ss = (lambda y: s_y(y)), LUNG
    y_bf, y_af, y_b, y_ar, y_br = 1.80, .80, -.20, -1.02, -1.80     # linii: bara fata, usa fata, stalp B, usa spate, bara spate
    prag = .275
    top = lambda y: (sf(y), sus(y))
    linie_sus = lambda y0, y1, n=8: [top(y) for y in np.linspace(y0, y1, n)]
    # aripa fata
    ar = [p for p in arc_roata(AXE[0])]
    aripa = [(sf(y_bf) + R, .60)] + [(sf(y_bf) + R, sus(y_bf))] + linie_sus(y_bf - .05, y_af + .05)[0:] + [(sf(y_af) - R, sus(y_af)), (sf(y_af + .02) - R, prag), (sf(y_af + .02) - R, SOL)] + [p for p in reversed(ar)] + [(sf(AXE[0] + ARC + .03), .45)]
    sas = panou(aripa, flanc, uv_dr, CAROS)
    # prag
    sas.plus(panou([(sf(y_af + .02) + R, SOL), (sf(y_af + .02) + R, prag - R), (sf(-.80), prag - R), (sf(-.885), SOL)], flanc, uv_dr, CAROS))
    # aripa spate
    ars = arc_roata(AXE[1])
    # conturul usii spate ocoleste roata
    def usa_sp(y): return y
    ocol = [(sf(y), z) for y, z in cerc(AXE[1], ROATA, ARC + .045, .62, 1.02, 6)]
    spate = [(sf(y_ar) + R, sus(y_ar))] + linie_sus(y_ar - .05, y_br, 8)[0:] + [(sf(y_br) - R, .66), (sf(y_br) - R, .60), (sf(AXE[1] - ARC - .03), .45)] + [p for p in reversed(ars)] + [(sf(-.80) + .02, prag)] + [(s + R, z) for s, z in ocol] + [(sf(y_ar) + R, .70)]
    sas.plus(panou(spate, flanc, uv_dr, CAROS))
    # usi: panoul de jos, umarul si rama geamului
    def usa(contur, y0, y1, u0, u1, gu):
        d = panou(contur, flanc, uv_dr, CAROS, buza=.03)
        ys = np.linspace(y0, y1, 8); ext = [(latime(y) - .001, y) for y in ys]; inn = []
        for u in np.linspace(u1, u0, 8): a = curba(JOS, u); inn.append((a[0] + .002, min(max(a[1], y1), y0)))
        inn[0] = (inn[0][0], y1); inn[-1] = (inn[-1][0], y0)
        d.plus(panou(ext + inn, capac, alb, NEGRU, buza=0, catre=(0, 0, 0)))
        d.plus(panou([(u0, .0), (u1, .0), (u1, .965), (u0, .965)], cabina, alb, NEGRU, gauri=[gu], scara=(5.2, .62), buza=.016))
        d.plus(panou(gu, cabina, fara, STICLA, scara=(5.2, .62), buza=0, pas=.075))
        return d
    uA, uB, uC = .262, .4985, .715
    fata_c = [(sf(y_af) + R, sus(y_af))] + linie_sus(y_af - .05, y_b + .05) + [(sf(y_b) - R, sus(y_b)), (sf(y_b) - R, prag + R), (sf(y_af + .02) + R, prag + R)]
    spate_c = [(sf(y_b) + R, sus(y_b))] + linie_sus(y_b - .05, y_ar + .05) + [(sf(y_ar) - R, sus(y_ar)), (sf(y_ar) - R, .70)] + [(s - R, z) for s, z in reversed(ocol)] + [(sf(-.80), prag + R), (sf(y_b) + R, prag + R)]
    gf = [(uA + .024, .05), (uB - .016, .05), (uB - .016, .91), (uA + .060, .91), (uA + .026, .40)]
    gs = [(uB + .018, .05), (uC - .045, .05), (uC - .030, .50), (uC - .050, .91), (uB + .018, .91)]
    us = {'rf': usa(fata_c, y_af - .005, y_b + .004, uA, uB - .0015, gf), 'rr': usa(spate_c, y_b - .004, y_ar + .005, uB + .0015, uC, gs)}
    # manere
    for k, y in (('rf', -.07), ('rr', -.90)):
        h = [(sf(y + .075), .795), (sf(y - .075), .800), (sf(y - .072), .826), (sf(y + .072), .821)]
        us[k].plus(panou(h, lambda s, z: flanc(s, z) + np.append(normala(s), 0) * .026, fara, NEGRU, buza=.03, pasc=.04))
    # fete interioare ale usilor
    for k, (y0, y1) in (('rf', (y_af - .03, y_b + .03)), ('rr', (y_b - .03, -.93))):
        us[k].plus(panou([(sf(y0), prag + .03), (sf(y1), prag + .03 if k == 'rf' else .62), (sf(y1), .93), (sf(y0), .92)], lambda s, z: flanc(s, z) - np.append(normala(s), 0) * .075, fara, INTERIOR, buza=0, pas=.3, pasc=.3, catre=(3, 0, .75)))
    # stalpii A si C, marginea plafonului (corp)
    def lob(P, **k): return panou(P, cabina, alb, CAROS, scara=(5.2, .62), **k)
    uP, uL = .205, .815                                            # marginea parbrizului si a lunetei
    sas.plus(lob([(uP, 0), (uA - .0015, 0), (uA - .0015, .97), (uC + .0015, .97), (uC + .0015, 0), (uL, 0), (uL, 1), (uP, 1)], buza=.012, pas=.05, pasc=.02))
    sas.plus(panou([(uC + .012, .08), (uC + .045, .08), (uC + .030, .55), (uC + .010, .62)], lambda u, t: cabina(u, t) + np.array([.004, 0, .001]), alb, NEGRU, buza=0, scara=(5.2, .62)))
    # umerii corpului: langa parbriz si langa luneta
    def umar(y0, y1, n=8):
        ys = np.linspace(y0, y1, n); e = [(latime(y) - .001, y) for y in ys]; i = []
        for y in reversed(ys):
            k = np.argmin(abs(JOS[:, 1] - y)); i.append((JOS[k, 0] if y < 1.05 and y > -1.60 else 0, y))
        return e + i
    P = [(latime(y) - .001, y) for y in np.linspace(y_ar - .005, -1.60, 7)] + [(a[0], a[1]) for a in (curba(JOS, u) for u in np.linspace(.90, uC + .002, 9))]
    sas.plus(panou(P, capac, alb, CAROS, buza=0, catre=(0, 0, 0)))
    P = [(latime(y) - .001, y) for y in np.linspace(.99, y_af + .003, 4)] + [tuple(curba(JOS, u)) for u in np.linspace(uA - .002, .10, 8)] + [(.50, 1.085), (.70, 1.05)]
    sas.plus(panou(P, capac, alb, NEGRU, buza=0, catre=(0, 0, 0)))
    # pasajele rotilor
    for a in AXE:
        n = 14; q = cerc(a, ROATA, ARC + .004, -.42, math.pi + .42, n); v = [(x, y, z) for y, z in q for x in (.885, .60)]; f = []
        for i in range(n - 1): k = 2 * i; f += [(k, k + 2, k + 1), (k + 1, k + 2, k + 3)]
        sas.pune(v, f, [(0, 0)] * len(v), NEGRU)
        c = len(q); sas.pune([(.60, a, ROATA)] + [(.60, y, z) for y, z in q], [(0, i + 1, i + 2) for i in range(c - 1)], [(0, 0)] * (c + 1), NEGRU)
    corp = Plasa().plus(sas).plus(sas.oglinda(uv_st))

    # plafon
    con = [tuple(curba(SUS, u)) for u in np.linspace(0, 1, 40)]; con += [(-x, y) for x, y in reversed(con[1:-1])]
    corp.plus(panou(con, plafon, alb, CAROS, buza=0, pas=.12, pasc=.08))
    # podea si pereti ascunsi, ca sa nu se vada prin rosturi
    def cutie(x0, x1, y0, y1, z0, z1, m, afara=True, r=corp, uv=(0, 0)):
        v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
        r.pune(v, f if afara else [(a, c, b) for a, b, c in f], [uv] * 8, m)
    cutie(-.60, .60, -2.02, 1.95, .19, .30, NEGRU); cutie(-.83, .83, -.88, .92, .19, .285, NEGRU)
    cutie(-.60, .60, .93, 1.95, .28, .62, NEGRU); cutie(-.58, .58, -2.02, -1.25, .28, .70, NEGRU)
    cutie(-.76, .76, -1.38, -1.28, .28, .90, INTERIOR)
    # interior
    for x in (-.37, .37):
        for y, l in ((.02, .27), (-.86, .30)):
            cutie(x - l + .02, x + l - .02, y - .02, y + .46, .40, .56, SCAUN)
            v = []; 
            for z, yb, w in ((.52, y + .02, l - .02), (.86, y - .10, l - .03), (1.12, y - .17, l - .07)): v += [(x - w, yb, z), (x + w, yb, z), (x + w, yb - .10, z), (x - w, yb - .10, z)]
            f = []
            for k in (0, 4):
                for i in range(4): a, b = k + i, k + (i + 1) % 4; f += [(a, b, b + 4), (a, b + 4, a + 4)]
            f = [(a, c, b) for a, b, c in f] + [(8, 9, 10), (8, 10, 11)]
            corp.pune(v, f, [(0, 0)] * 12, SCAUN); cutie(x - .11, x + .11, y - .24, y - .16, 1.13, 1.27, SCAUN)
    P = [(.96, .92), (.70, .95), (.62, .90), (.60, .74), (.66, .62), (.92, .55)]; n = len(P)
    v = [(x, y, z) for x in (-.76, .76) for y, z in P]; f = []
    for i in range(n - 1): f += [(i, i + 1, i + n), (i + 1, i + n + 1, i + n)]
    corp.pune(v, f, [(0, 0)] * len(v), BORD); corp.pune(v, [(a, c, b) for a, b, c in f], [(0, 0)] * len(v), BORD)
    cutie(-.50, -.24, .60, .66, .925, .975, BORD); cutie(-.12, .12, .585, .60, .78, .93, NEGRU)
    # fata: faruri, grila; spate: stopuri (pe corp)
    def fatada(P, mat, ies=0, uv=uv_dr, pas=.09, buza=.02): return panou(P, lambda s, z: flanc(s, z) + np.append(normala(s), 0) * ies, uv, mat, pas=pas, pasc=.05, buza=buza)
    s1, s2 = s_x(.40), sf(1.70)
    def zh(s): return sus(plan(s)[1])
    far = [(s1, .655), (s_x(.60), .640), (sf(1.86), .665), (s2, .735), (s2 + .02, .785), (sf(1.85), zh(sf(1.85)) - .035), (s_x(.62), zh(s_x(.62)) - .022), (s1, zh(s1) - .018)]
    fr = fatada(far, FAR_D, .002, uv=lambda s, z: (.10 + .8 * (s - s1) / (s2 - s1), .1 + .8 * (.88 - z) / .25))
    # chenarul inchis al farului si dungile luminoase
    corp.plus(fr); st = fr.oglinda(); st.m = [FAR_S] * len(st.m); corp.plus(st)
    rama = fatada([(s1 - .02, .64), (s_x(.60), .624), (sf(1.86) + .005, .648), (s2 + .03, .72), (s2 + .05, .80), (sf(1.80), zh(sf(1.80)) - .004), (s_x(.62), zh(s_x(.62)) - .004), (s1 - .02, zh(s1) - .003)], NEGRU, -.010, uv=fara, buza=0)
    corp.plus(rama).plus(rama.oglinda())
    gr = fatada([(0, .615), (s1 - .012, .635), (s1 - .012, zh(s1) - .018), (0, sus(2.19) - .015)], GRILA, -.012, uv=lambda s, z: (s / .30, (z - .615) / .16), buza=0); corp.plus(gr).plus(gr.oglinda())
    for z in (.668, .728):
        b = fatada([(0, z), (s1 - .03, z), (s1 - .03, z + .013), (0, z + .013)], CROM, .004, uv=fara, buza=.02, pas=.2); corp.plus(b).plus(b.oglinda())
    fals = fatada([(0, .20), (sf(1.76), .24), (sf(1.76), .84), (s_x(.6), .83), (0, .79)], NEGRU, -.035, uv=fara, buza=0, pas=.2); corp.plus(fals).plus(fals.oglinda())
    t1, t2 = s_x(.555, True), sf(-1.83)
    stop = [(t2 + .03, .80), (t2, .97), (sf(-1.97), 1.015), (s_x(.70, True), 1.02), (t1 - .006, 1.005), (t1 - .006, .84), (s_x(.72, True), .755), (sf(-1.98), .745)]
    sp = fatada(stop, STOP_D, .008, uv=lambda s, z: (.1 + .8 * (s - t2) / (t1 - t2), .1 + .8 * (1.03 - z) / .29)); corp.plus(sp); st = sp.oglinda(); st.m = [STOP_S] * len(st.m); corp.plus(st)
    ps = [(sf(y_br) + R, .655), (sf(y_br) + R, sus(y_br))] + [(s, sus(plan(s)[1])) for s in np.linspace(sf(y_br - .05), t1 - .01, 9)] + [(t1 - .008, .66), (sf(-2.0), .655)]
    q = fatada(ps, CAROS, 0); corp.plus(q).plus(q.oglinda(uv_st))
    fals = fatada([(sf(-1.78), .24), (sf(-1.78), 1.05), (LUNG, 1.05), (LUNG, .22)], NEGRU, -.04, uv=fara, buza=0, pas=.2); corp.plus(fals).plus(fals.oglinda())
    # umerii portbagajului
    P = [(latime(max(y, -2.10)) - .001, y) for y in np.linspace(-1.60, -2.10, 6)] + [(flanc(s, sus(plan(s)[1]))[0], flanc(s, sus(plan(s)[1]))[1]) for s in np.linspace(sf(-2.12), t1 - .008, 5)] + [(.555, -2.02), (.555, -1.70), (.60, -1.53)]
    q = panou(P, capac, alb, CAROS, buza=0, catre=(0, 0, 0)); corp.plus(q).plus(q.oglinda())
    # oglinzi
    m = Plasa(); n = 10
    inele = []
    for i, (dx, sc) in enumerate(((0, .55), (.02, .92), (.07, 1.0), (.13, .96), (.165, .75), (.18, .30))):
        inele.append([(.90 + dx, .70 + .055 * sc * math.cos(a) * (1.0 if math.cos(a) > 0 else .55), .985 + .062 * sc * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    v = [p for r in inele for p in r]; f = []
    for i in range(len(inele) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; f += [(a, a + n, b), (b, a + n, b + n)]
    f += [((len(inele) - 1) * n + j, (len(inele) - 1) * n, (len(inele) - 1) * n + (j + 1) % n) for j in range(1, n - 1)]
    m.pune(v, [(a, c, b) for a, b, c in f], [(0, 0)] * len(v), NEGRU); cutie(.80, .93, .675, .715, .935, .965, NEGRU, r=m)
    us['rf'].plus(m)
    # rampa de lumini
    zr = 1.515
    for x in (-.42, .42): cutie(x - .03, x + .03, -.42, -.34, 1.45, zr + .012, NEGRU)
    def rampa(x0, x1, mt):
        P = [(-.50, 0), (-.485, .055), (-.44, .078), (-.32, .078), (-.275, .055), (-.26, 0)]; k = len(P)
        v = [(x, y, zr + .01 + z) for x in (x0, x1) for y, z in P]; f = []
        for i in range(k): j = (i + 1) % k; f += [(i, j, j + k), (i, j + k, i + k)]
        f += [(0, i + 1, i) for i in range(1, k - 1)] + [(k, k + i, k + i + 1) for i in range(1, k - 1)]
        c = np.array(((x0 + x1) / 2, -.38, zr + .045)); g = []
        for a, b, d in f:
            A, B, D = (np.array(v[i]) for i in (a, b, d)); g.append((a, b, d) if np.dot(np.cross(B - A, D - A), (A + B + D) / 3 - c) > 0 else (a, d, b))
        corp.pune(v, g, [(0, 0)] * len(v), mt)
    rampa(-.62, -.14, ALBASTRU); rampa(.14, .62, ALBASTRU); rampa(-.138, .138, CROM); cutie(-.625, .625, -.505, -.255, zr - .006, zr + .010, NEGRU)
    # antena, esapament
    cutie(-.006, .006, -.96, -.948, 1.46, 1.66, NEGRU)

    # parbriz, luneta
    def sticla(u0, t0, t1): 
        d = panou([(0, t0), (u0, t0), (u0 - .012, t1), (0, t1)], cabina, fara, STICLA, scara=(5.2, .62), buza=0, pas=.075); r = panou([(0, 0), (u0 + .006, 0), (u0 + .006, 1), (0, 1), (0, t1), (u0 - .012, t1), (u0, t0), (0, t0)], lambda u, t: cabina(u, t) - np.array([0, .001, .001]), fara, NEGRU, scara=(5.2, .62), buza=0); return d.plus(r)
    p = sticla(uP, .03, .955); C['windscreen'] = p.plus(p.oglinda())
    def sticla2(t0, t1):
        d = panou([(1, t0), (uL, t0), (uL + .012, t1), (1, t1)], cabina, fara, STICLA, scara=(5.2, .62), buza=0, pas=.075); r = panou([(1, 0), (uL - .006, 0), (uL - .006, 1), (1, 1), (1, t1), (uL + .012, t1), (uL, t0), (1, t0)], lambda u, t: cabina(u, t) + np.array([0, .001, -.001]), fara, NEGRU, scara=(5.2, .62), buza=0); return d.plus(r)
    p = sticla2(.05, .95); corp.plus(p).plus(p.oglinda())

    # capota
    e = [(flanc(s, sus(plan(s)[1])) - np.append(normala(s) * .004, 0)) for s in np.concatenate([np.linspace(0, s_x(.7), 10), np.linspace(sf(1.95), sf(1.03), 14)])]
    con = [(max(a[0], 0), a[1]) for a in e] + [(.74, 1.03), (.50, 1.075), (0, 1.095)]; con = con + [(-x, y) for x, y in reversed(con[1:-1])]
    C['bonnet'] = panou(con, capac, uv_capota, CAROS, buza=.03, catre=(0, 1.3, 0))
    # portbagaj: placa de sus si fata din spate
    con = [(0, -1.655), (.42, -1.62), (.545, -1.70), (.545, -2.02)] + [(flanc(s, sus(plan(s)[1]))[0], flanc(s, sus(plan(s)[1]))[1]) for s in np.linspace(t1 + .004, LUNG, 7)]; con = con + [(-x, y) for x, y in reversed(con[1:-1])]
    b = panou(con, capac, uv_spate, CAROS, buza=.02, catre=(0, -1.9, 0))
    f = panou([(t1 + .004, .655), (LUNG, .655), (LUNG, sus(-2.22)), (t1 + .004, sus(plan(t1)[1]))], flanc, uv_dr, CAROS, buza=.02, catre=(0, -1, .8)); b.plus(f).plus(f.oglinda(uv_st))
    C['boot'] = b
    # placute
    def placa(y, z, r, sgn):
        l, h = .26, .055; v = [(-l, y, z - h), (l, y, z - h), (l, y, z + h), (-l, y, z + h)]; uv = [(1, 1), (0, 1), (0, 0), (1, 0)] if sgn > 0 else [(0, 1), (1, 1), (1, 0), (0, 0)]
        r.pune(v, [(0, 2, 1), (0, 3, 2)] if sgn > 0 else [(0, 1, 2), (0, 2, 3)], uv, PLACA_F)
        l, h, y = .205, .048, y + sgn * .002; v = [(.022 * sgn * -1 - l, y, z - h), (.022 * sgn * -1 + l, y, z - h), (.022 * sgn * -1 + l, y, z + h), (.022 * sgn * -1 - l, y, z + h)]
        r.pune(v, [(0, 2, 1), (0, 3, 2)] if sgn > 0 else [(0, 1, 2), (0, 2, 3)], uv, NUMAR)
    # bare
    bf = [(0, SOL), (sf(AXE[0] + ARC), SOL)] + [p for p in arc_roata(AXE[0]) if p[1] < .455 and p[0] < sf(AXE[0])][0:6][::1] + [(sf(y_bf) - R, .60), (sf(y_bf) - R, .655), (sf(1.86) + .004, .578), (s_x(.60), .543), (s1 - .02, .555), (0, .558)]
    bf = [(0, SOL), (sf(1.80), SOL), (sf(1.775), .30), (sf(1.775), .45), (sf(y_bf) - R, .60), (sf(y_bf) - R, .705), (sf(1.86) + .004, .643), (s_x(.60), .619), (s1 - .02, .634), (0, .603)]
    gura = [(0, .225), (s_x(.52), .225), (s_x(.60), .31), (s_x(.54), .415), (0, .415)]
    p = fatada(bf, CAROS, 0); q = Plasa().plus(p).plus(p.oglinda(uv_st))
    g = fatada(gura, NEGRU, .004, uv=fara, buza=.012); q.plus(g).plus(g.oglinda())
    fum = [(s_x(.68), .27), (sf(1.93), .29), (sf(1.90), .43), (s_x(.72), .41)]; g = fatada(fum, NEGRU, .004, uv=fara, buza=.012); q.plus(g).plus(g.oglinda())
    placa(2.222, .505, q, 1); C['bump_front'] = q
    br = [(LUNG, SOL + .03), (sf(-1.76), SOL + .03), (sf(-1.735), .30), (sf(-1.735), .45), (sf(y_br) + R, .60), (sf(y_br) + R, .647), (sf(-2.0), .647), (LUNG, .647)]
    p = fatada(br, CAROS, 0); q = Plasa().plus(p).plus(p.oglinda(uv_st))
    g = fatada([(s_x(.62, True), .205), (LUNG, .205), (LUNG, .31), (s_x(.55, True), .31)], NEGRU, .004, uv=fara, buza=.012); q.plus(g).plus(g.oglinda())
    g = fatada([(sf(-2.03), .36), (s_x(.62, True), .36), (s_x(.62, True), .385), (sf(-2.03), .385)], ROSU, .005, uv=fara, buza=.008, pas=.2); q.plus(g).plus(g.oglinda()); C['bump_rear'] = q
    placa(-2.226, .835, C['boot'], -1)
    C['chassis'] = corp
    for k, d in us.items(): C['door_' + k] = d; C['door_l' + k[1]] = d.oglinda(uv_st)

    # roata: axa pe x, exteriorul la +x
    w = Plasa(); n = 28
    prof = [(-.095, .20), (-.10, .285), (-.085, .315), (-.06, .325), (.06, .325), (.085, .315), (.10, .285), (.098, .225)]
    v = [(x, r * math.cos(a), r * math.sin(a)) for x, r in prof for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; f = []
    for i in range(len(prof) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; f += [(a, b, a + n), (b, b + n, a + n)]
    w.pune(v, f, [(0, 0)] * len(v), CAUCIUC)
    m = 60; v = [(.055 + (.028 if i == 0 else 0), 0, 0) for i in range(1)]; v = [(.083, 0, 0)]; uv = [(.5, .5)]; inel = [(.074, .07), (.060, .14), (.062, .19), (.092, .212), (.098, .225)]
    for x, r in inel:
        for a in np.linspace(0, 2 * math.pi, n, endpoint=False): v.append((x, r * math.cos(a), r * math.sin(a))); uv.append((.5 + r / .45 * math.cos(a), .5 - r / .45 * math.sin(a)))
    f = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
    for i in range(len(inel) - 1):
        for j in range(n): a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n; f += [(a, a + n, b), (b, a + n, b + n)]
    w.pune(v, f, uv, ROATA_M); C['wheel'] = w
    # model simplu pentru departare
    vlo = Plasa(); T = [(2.18, .60, .20, .70, .60), (1.75, .86, .18, .84, .82), (1.0, .90, .18, .93, .84), (.25, .90, .18, 1.42, .55), (-.95, .90, .18, 1.42, .55), (-1.62, .88, .18, 1.03, .80), (-2.20, .62, .20, 1.02, .60)]; v = []; uv = []
    for y, w0, z0, z1, w1 in T:
        zm = min(z1, .95); s = s_y(y)
        for x, z in ((-w0, z0), (-w0, zm), (-w1, z1), (w1, z1), (w0, zm), (w0, z0)): v.append((x, y, z)); a = uv_dr(s, min(z, .93)); uv.append(uv_st(*a) if x < 0 else a)
    f = []
    for i in range(len(T) - 1):
        for j in range(6): a, b = i * 6 + j, i * 6 + (j + 1) % 6; f += [(a, a + 6, b), (b, a + 6, b + 6)]
    f += [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]; k = 6 * (len(T) - 1); f += [(k, k + 2, k + 1), (k, k + 3, k + 2), (k, k + 4, k + 3), (k, k + 5, k + 4)]
    A = np.array(v); g = [t if np.dot(np.cross(A[t[1]] - A[t[0]], A[t[2]] - A[t[0]]), A[list(t)].mean(0) - np.array((0, A[list(t)][:, 1].mean() * .8, .6))) > 0 else (t[0], t[2], t[1]) for t in f]
    for t in g: vlo.pune([v[i] for i in t], [(0, 1, 2)], [uv[i] for i in t], NEGRU if min(v[i][2] for i in t) > .94 and max(v[i][2] for i in t) > 1.1 and min(v[i][2] for i in t) < 1.3 else CAROS)
    C['vlo'] = vlo
    return C

if __name__ == '__main__':
    C = construieste(); pickle.dump({k: (p.v, p.f, p.uv, p.m) for k, p in C.items()}, open(sys.argv[sys.argv.index('--') + 1], 'wb'))
    import json; print('S', json.dumps({k: round(s_y(y), 3) for k, y in dict(rf=1.36, rs=-1.29, af=.80, b=-.20, ar=-1.02, bf=1.80, br=-1.80).items()} | {'L': round(LUNG, 3), 'far': round(s_x(.40), 3), 'stop': round(s_x(.555, True), 3)}))
    print('triunghiuri', {k: len(p.f) for k, p in C.items()}, sum(len(p.f) for p in C.values()))
