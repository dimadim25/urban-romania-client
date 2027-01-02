"""Interiorul sectiei de politie, facut de noi: geometrie, lumina calculata cu Cycles si pusa in culorile varfurilor, apoi .dff + .txd in locul modelului wshxrefhse2 (1677).
blender -b -P sectie.py -- <folder texturi> <folder iesire> [poze]
Coordonate locale: x 0-21, y 0-14, podeaua la z 0. Originea modelului este la 11 m sub mijlocul podelei, ca forma de coliziune a casei vechi sa ramana departe, sub podea.
Peretii de care te lovesti sunt obiecte SA-MP, puse de server; lista lor iese in coliziuni.inc."""
import bpy, sys, os, struct, math
import numpy as np
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../masini']
import comun
from comun import ch
A = sys.argv[sys.argv.index('--') + 1:]; TXD, OUT = A[:2]; POZE = len(A) > 2; H = 3.2; G = .1; ORIG = np.array((10.5, 7, -11.))
Q = []                                                              # (4 colturi, uv, material)
def patrat(p, uv, m, pas=.7):
    p = np.array(p, float); uv = np.array(uv, float); n1 = max(1, int(np.ceil(np.linalg.norm(p[1] - p[0]) / pas))); n2 = max(1, int(np.ceil(np.linalg.norm(p[3] - p[0]) / pas)))
    f = lambda a, s, t: a[0] * (1 - s) * (1 - t) + a[1] * s * (1 - t) + a[2] * s * t + a[3] * (1 - s) * t
    for i in range(n1):
        for j in range(n2): c = [(i / n1, j / n2), ((i + 1) / n1, j / n2), ((i + 1) / n1, (j + 1) / n2), (i / n1, (j + 1) / n2)]; Q.append(([f(p, *k) for k in c], [f(uv, *k) for k in c], m))
def cutie(x0, y0, z0, x1, y1, z1, m, s=1., fete='xXyYZ', pas=.7):
    """s: cati metri tine o data textura"""
    L = {'x': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], 'X': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], 'y': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 'Y': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], 'Z': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 'z': [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]}
    for k in fete: p = np.array(L[k], float); a, b = np.linalg.norm(p[1] - p[0]) / s, np.linalg.norm(p[3] - p[0]) / s; patrat(p, [(0, 0), (a, 0), (a, b), (0, b)], m, pas)
def perete(ax, c, a, b, gol=(), m='perete'):
    """ax 'x': perete pe linia x = c, de la y = a la b; gol: (de la, pana la, inaltime)"""
    def bucata(u, v, z0, z1):
        for s in (-1, 1):
            w = c + s * G; p = [(w, v, z0), (w, u, z0), (w, u, z1), (w, v, z1)] if (ax == 'x') == (s < 0) else [(w, u, z0), (w, v, z0), (w, v, z1), (w, u, z1)]
            if ax == 'y': p = [(q[1], q[0], q[2]) for q in p]
            n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[3], p[0])); d = np.array((s, 0, 0) if ax == 'x' else (0, s, 0)); U = [(q[1] if ax == 'x' else q[0]) / 2 for q in p]
            if np.dot(n, d) < 0: p = [p[1], p[0], p[3], p[2]]; U = [U[1], U[0], U[3], U[2]]
            patrat(p, [(U[i], p[i][2] / H) for i in range(4)], m, .55)
    u = a
    for g0, g1, h in sorted(gol):
        bucata(u, g0, 0, H); bucata(g0, g1, h, H); u = g1; t = .06                          # tocul usii
        for w in (g0, g1): (cutie(c - G - .01, w - t / 2, 0, c + G + .01, w + t / 2, h, 'bleumarin') if ax == 'x' else cutie(w - t / 2, c - G - .01, 0, w + t / 2, c + G + .01, h, 'bleumarin'))
        (cutie(c - G - .01, g0, h - .03, c + G + .01, g1, h + .05, 'bleumarin', fete='xXz') if ax == 'x' else cutie(g0, c - G - .01, h - .03, g1, c + G + .01, h + .05, 'bleumarin', fete='yYz'))
    bucata(u, b, 0, H)
PN = {'mare': (0, 0, 1024, 200), 'ro': (0, 200, 300, 400), 'ue': (300, 200, 600, 400), '112': (600, 200, 800, 400), 'program': (800, 200, 1024, 400), **{f'afis{i}': (204 * i + 1, 400, 204 * i + 203, 700) for i in range(5)}, **{k: (i % 4 * 256, 700 + i // 4 * 64, i % 4 * 256 + 256, 764 + i // 4 * 64) for i, k in enumerate(('receptie', 'vestiar', 'armurerie', 'arest', 'celule', 'interzis', 'iesire', 'c1', 'c2', 'c3'))}, 'ecran': (512, 828, 712, 956), 'scara': (712, 828, 852, 1024), 'avizier': (852, 828, 1024, 1024), 'sectia': (0, 892, 512, 1024)}
def panou(k, ax, c, s, a, b, z0, z1, rama=True):
    """panou pe un perete: ax/c linia, s partea in care priveste (+1/-1), a-b de-a lungul"""
    u0, v0, u1, v1 = [q / 1024 for q in PN[k]]; w = c + s * .035; l, r = (b, a) if (ax == 'x') == (s < 0) else (a, b)
    p = [(w, l, z0), (w, r, z0), (w, r, z1), (w, l, z1)] if ax == 'x' else [(r, w, z0), (l, w, z0), (l, w, z1), (r, w, z1)]
    n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[3], p[0])); 
    if np.dot(n, (s, 0, 0) if ax == 'x' else (0, s, 0)) < 0: p = [p[1], p[0], p[3], p[2]]
    patrat(p, [(u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0), (u0, 1 - v0)], 'panouri', 1.2)
    if rama: e = .03; lo, hi = sorted((c, c + s * .028)); cutie(*((lo, a - e, z0 - e, hi, b + e, z1 + e) if ax == 'x' else (a - e, lo, z0 - e, b + e, hi, z1 + e)), 'negru', pas=3, fete='xXyYZz')
COL = []                                                            # (model, x, y, z, rx, ry, rz)
def zid(ax, c, a, b, h=H):
    """pereti SA-MP ascunsi in ai nostri (9,63 si 3,21 m, grosi de 18 cm); h mai mic = intrat in podea, pentru mobila. Ultima bucata se suprapune inapoi, nu iese in afara."""
    a0 = a
    while b - a > .05:
        L, mo = (9.63, 19449) if b - a >= 9.6 else (3.21, 19357); u = a + L / 2
        if a + L > b + .02: u = b - L / 2; assert u - L / 2 >= a0 - .25 or h == H, ('prea scurt', ax, c, a0, b)
        COL.append((mo, c, u, h - 1.75, 0, 0, 0) if ax == 'x' else (mo, u, c, h - 1.75, 0, 0, 90)); a += L
def lada(x, y, h, rz=0): COL.append((11729, x, y, h - 2.05, 0, 0, rz))          # dulap SA-MP de 67 x 51 cm, ascuns in mobila mica
# ---- camerele
cutie(0, 0, -.1, 21, 14, 0, 'podea', 2., 'Z', .7); p = [(0, 14, H), (21, 14, H), (21, 0, H), (0, 0, H)]; patrat(p, [(0, 14 / 1.2), (21 / 1.2, 14 / 1.2), (21 / 1.2, 0), (0, 0)], 'tavan', .9)
perete('y', 0, 0, 21, [(4.2, 6.0, 2.4)]); perete('x', 0, 0, 8); perete('x', 21, 0, 14); perete('y', 14, 4.5, 21)
perete('y', 8, 0, 10.5); perete('x', 10.5, 0, 14, [(1.2, 3.0, 2.4), (8.7, 10.1, 2.3)]); perete('x', 12.5, 0, 8, [(3.2, 4.6, 2.3)]); perete('y', 8, 12.5, 21); perete('x', 4.5, 8, 14); perete('x', 14.0, 10.6, 14); perete('x', 17.5, 10.6, 14)
# ---- luminile din tavan
LUM = [(2.6, 2.2), (2.6, 5.6), (5.25, 2.2), (7.9, 2.2), (7.9, 5.6), (5.25, 5.9), (11.5, 2), (11.5, 6), (14.5, 2), (14.5, 5.8), (18.5, 2), (18.5, 5.8), (6, 11), (9, 11), (12.25, 9.3), (15.75, 9.3), (19.2, 9.3), (12.25, 12.4), (15.75, 12.4), (19.2, 12.4)]
for x, y in LUM: cutie(x - .62, y - .32, H - .05, x + .62, y + .32, H, 'metal', fete='xXyY', pas=2); patrat([(x - .58, y + .28, H - .045), (x + .58, y + .28, H - .045), (x + .58, y - .28, H - .045), (x - .58, y - .28, H - .045)], [(0, 0), (1, 0), (1, 1), (0, 1)], 'lumina', 2)
# ---- holul
cutie(4.2, .03, 0, 5.08, .098, 2.4, 'usa', 9, 'Y', 3); Q[-1] = (Q[-1][0], [(0, 0), (1, 0), (1, 1), (0, 1)], 'usa'); cutie(5.12, .03, 0, 6.0, .098, 2.4, 'usa', 9, 'Y', 3); Q[-1] = (Q[-1][0], [(1, 0), (0, 0), (0, 1), (1, 1)], 'usa')
panou('iesire', 'y', .1, 1, 4.7, 5.5, 2.5, 2.7)
cutie(2.6, 5.5, 0, 8.4, 6.05, 1.05, 'bleumarin', 1); cutie(2.5, 5.38, 1.05, 8.5, 6.15, 1.11, 'lemn', 1, 'xXyYZz'); cutie(2.58, 5.47, .46, 8.42, 5.5, .58, 'lumina', 1, 'y', 1); cutie(2.6, 5.5, 0, 3.15, 7.0, 1.05, 'bleumarin', 1, 'xXY'); cutie(2.5, 6.05, 1.05, 3.25, 7.1, 1.11, 'lemn', 1, 'xXYZ')
panou('sectia', 'y', 5.5, -1, 4.6, 6.4, .06, .42, False)
def birou_pc(x, y, z, s=1): cutie(x - .28, y - .02, z + .1, x + .28, y + .03, z + .46, 'negru', fete='xXyYZz', pas=2); panou('ecran', 'y', y + (.0 if s > 0 else .01), s, x - .25, x + .25, z + .13, z + .43, False); cutie(x - .04, y - .03, z, x + .04, y + .03, z + .12, 'negru', pas=2); cutie(x - .22, y + s * .2 - .07, z, x + .22, y + s * .2 + .07, z + .02, 'negru', pas=2)
birou_pc(4.3, 5.75, 1.11); birou_pc(6.9, 5.75, 1.11)
cutie(1.6, 7.84, 1.55, 8.6, 7.9, 2.92, 'bleumarin', 1, 'xXyYZz'); panou('mare', 'y', 7.84, -1, 1.72, 8.48, 1.62, 2.86, False); panou('receptie', 'y', 5.38, -1, 5.0, 6.0, 1.14, 1.34)
def steag(x, y, k, s=-1):
    cutie(x - .15, y - .15, 0, x + .15, y + .15, .05, 'negru', pas=2); cutie(x - .015, y - .015, 0, x + .015, y + .015, 2.5, 'metal', pas=3); u0, v0, u1, v1 = [q / 1024 for q in PN[k]]
    for i in range(6):                                              # panza cu falduri
        a, b = i / 6, (i + 1) / 6; da, db = .05 * math.sin(a * 9), .05 * math.sin(b * 9); p = [(x + a * .72, y + da, 1.35 - .12 * a), (x + b * .72, y + db, 1.35 - .12 * b), (x + b * .72, y + db, 2.45 - .12 * b), (x + a * .72, y + da, 2.45 - .12 * a)]; t = [(u0 + (u1 - u0) * a, 1 - v1), (u0 + (u1 - u0) * b, 1 - v1), (u0 + (u1 - u0) * b, 1 - v0), (u0 + (u1 - u0) * a, 1 - v0)]; patrat(p, t, 'panouri', 2); patrat([(q[0], q[1] + .012, q[2]) for q in p[::-1]], t[::-1], 'panouri', 2)
steag(.5, 7.45, 'ro'); steag(8.85, 7.45, 'ue')
def banca(x, y, ax, n):
    for i in range(n): a = i * .62; X = (x, y + a, x + .5, y + a + .56) if ax == 'x' else (x + a, y, x + a + .56, y + .5); cutie(X[0], X[1], .4, X[2], X[3], .46, 'bleumarin', fete='xXyYZz', pas=2); cutie(*((x, y + a, .46, x + .06, y + a + .56, .92) if ax == 'x' else (x + a, y, .46, x + a + .56, y + .06, .92)), 'bleumarin', fete='xXyYZ', pas=2)
    L = n * .62; cutie(*((x + .2, y, .34, x + .28, y + L, .4) if ax == 'x' else (x, y + .2, .34, x + L, y + .28, .4)), 'metal', pas=2, fete='xXyYz')
    for a in (.25, L - .3): cutie(*((x + .18, y + a, 0, x + .3, y + a + .06, .36) if ax == 'x' else (x + a, y + .18, 0, x + a + .06, y + .3, .36)), 'metal', pas=2)
banca(.14, 1.1, 'x', 5); banca(6.9, .14, 'y', 5)
for i, y in enumerate((1.0, 1.95, 2.9, 3.85)): panou(f'afis{i}', 'x', .1, 1, y, y + .7, 1.45, 2.5)
panou('avizier', 'y', .1, 1, 7.2, 8.3, 1.4, 2.6); panou('112', 'y', .1, 1, 8.7, 9.6, 1.5, 2.4); panou('program', 'y', .1, 1, 2.6, 3.7, 1.5, 2.45); panou('afis4', 'x', 10.4, -1, 4.0, 4.8, 1.4, 2.55); panou('interzis', 'x', 10.4, -1, 1.7, 2.5, 2.5, 2.7)
def planta(x, y): cutie(x - .18, y - .18, 0, x + .18, y + .18, .4, 'negru', pas=2); [patrat([(x, y, .38), (x + .32 * math.cos(a) - .06 * math.sin(a), y + .32 * math.sin(a) + .06 * math.cos(a), .9), (x + .5 * math.cos(a), y + .5 * math.sin(a), 1.25 + .12 * (i % 3)), (x + .32 * math.cos(a) + .06 * math.sin(a), y + .32 * math.sin(a) - .06 * math.cos(a), .9)][::d], [(0, 0), (1, 0), (1, 1), (0, 1)], 'frunza', 2) for i, a in enumerate(np.arange(0, 6.2, .7)) for d in (1, -1)]
planta(9.9, 7.45); planta(9.95, .5)
# ---- holul mic
panou('vestiar', 'x', 12.4, -1, 3.5, 4.3, 2.4, 2.6); panou('celule', 'x', 12.4, -1, 6.4, 7.4, 2.0, 2.25); panou('arest', 'x', 10.6, 1, 9.0, 9.8, 2.4, 2.6); panou('avizier', 'x', 10.6, 1, 4.6, 5.9, 1.4, 2.6)
# ---- vestiarul si armureria
for i in range(9): x = 13.0 + i * .58; cutie(x, .12, 0, x + .56, .62, 2.0, 'dulap', 9, 'xXYZ', 3); Q[-2] = (Q[-2][0], [(0, 0), (1, 0), (1, 1), (0, 1)], 'dulap')
cutie(14.0, 2.1, .4, 17.2, 2.55, .47, 'lemn', 1, 'xXyYZz'); [cutie(x, 2.15, 0, x + .07, 2.5, .4, 'negru', pas=2) for x in (14.3, 16.8)]
cutie(20.55, .9, 0, 20.9, 7.1, .95, 'metal', 1, 'xyY'); cutie(20.45, .85, .95, 20.9, 7.15, 1.0, 'negru', 1, 'xyYZ'); cutie(20.84, .9, 1.05, 20.9, 7.1, 2.65, 'negru', 1, 'x')
for z in (1.35, 1.8, 2.25): cutie(20.72, 1.1, z, 20.84, 6.9, z + .03, 'metal', 1, 'xyYZz')
panou('armurerie', 'x', 20.9, -1, 3.2, 4.8, 2.72, 3.1)
cutie(16.0, 7.35, 0, 19.3, 7.9, .9, 'metal', 1, 'xXy'); cutie(15.9, 7.25, .9, 19.4, 7.9, .96, 'lemn', 1, 'xXyZ'); panou('mare', 'y', 7.9, -1, 15.6, 19.8, 1.75, 2.57); steag(14.4, 7.5, 'ro'); panou('vestiar', 'y', .1, 1, 15.0, 16.2, 2.3, 2.6)
# ---- biroul de arest
cutie(6.6, 11.2, .72, 9.0, 12.1, .78, 'lemn', 1, 'xXyYZz'); cutie(6.7, 11.3, 0, 8.9, 12.0, .72, 'bleumarin', 1, 'xXyY'); birou_pc(7.3, 11.6, .78); cutie(8.2, 11.45, .78, 8.6, 11.8, .81, 'lumina', pas=2)
panou('scara', 'x', 4.6, 1, 9.2, 10.8, .95, 2.35); panou('mare', 'y', 13.9, -1, 5.6, 9.8, 1.75, 2.57); panou('afis4', 'y', 8.1, 1, 6.0, 6.8, 1.4, 2.5); cutie(4.62, 12.6, 0, 5.1, 13.9, 1.9, 'metal', 1, 'XyZ'); banca(7.6, 8.14, 'y', 3); planta(10.0, 13.5)
# ---- celulele: gratiile sunt obiecte SA-MP; deasupra lor, o grinda
cutie(10.6, 10.5, 2.5, 20.9, 10.7, H, 'bleumarin', 1, 'yYz')
for i, x in enumerate((10.6, 14.1, 17.6)):
    panou(f'c{i + 1}', 'y', 10.5, -1, x + 1.2, x + 2.1, 2.68, 2.9); cutie(x + 2.35, 11.6, .38, x + 3.28, 13.88, .5, 'bleumarin', 1, 'xyZ'); cutie(x + 2.35, 11.6, 0, x + 3.28, 13.88, .38, 'metal', 1, 'xy'); cutie(x + 2.45, 13.3, .5, x + 3.2, 13.8, .6, 'lumina', 1, 'xyZ', 2); cutie(x + .1, 13.3, 0, x + .55, 13.88, .42, 'lumina', 1, 'xXyZ', 2)
    COL.extend([(19303, x + .875 + .02, 10.55, 1.25, 0, 0, 0), (19302, x + 2.625 + .02, 10.55, 1.25, 0, 0, 0)]); [lada(x + 2.82, q, .48) for q in (11.9, 12.7, 13.55)]
# ---- coliziunile
zid('y', 0, 0, 21); zid('x', 0, 0, 8); zid('x', 21, 0, 14); zid('y', 14, 4.5, 21); zid('y', 8, 0, 10.5); zid('y', 8, 12.5, 21); zid('x', 4.5, 8, 14)
for c, L in ((10.5, ((-2.01, 1.2), (3.0, 6.21), (5.49, 8.7), (10.1, 13.31), (10.8, 14.01))), (12.5, ((-.01, 3.2), (4.6, 7.81), (4.79, 8.0))), (14.0, ((10.75, 13.96),)), (17.5, ((10.75, 13.96),))): [zid('x', c, a, b) for a, b in L]
zid('y', 5.77, 2.6, 8.4, 1.1); lada(2.87, 6.4, 1.05, 90); lada(2.87, 6.65, 1.05, 90); zid('y', .4, 13.0, 18.2, 2.0); zid('x', 20.72, .9, 7.1); zid('y', 7.62, 16.0, 19.3, .95); [lada(q, 11.65, .72) for q in (7.1, 7.8, 8.5)]; [lada(4.87, q, 1.85, 90) for q in (12.96, 13.54)]
for x in (5.25, 15.75):
    for y in (4.6, 9.4): COL.append((19379, x, y, -.1, 0, 90, 0))                                    # podeaua
# ---- plasa Blender, cu lumina calculata
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MN = ['perete', 'podea', 'tavan', 'lemn', 'metal', 'negru', 'bleumarin', 'dulap', 'usa', 'panouri', 'frunza', 'lumina']; V = np.array([c for q in Q for c in q[0]]); UV = np.array([c for q in Q for c in q[1]]); MI = np.array([MN.index(q[2]) for q in Q]); F = np.arange(len(V)).reshape(-1, 4)
me = bpy.data.meshes.new('s'); me.from_pydata(V.tolist(), [], F.tolist()); TEX = {}; CUL = {}
for k in MN:
    m = bpy.data.materials.new(k); m.use_nodes = True; N = m.node_tree; N.nodes.clear(); o = N.nodes.new('ShaderNodeOutputMaterial'); s = N.nodes.new('ShaderNodeBsdfDiffuse'); N.links.new(s.outputs[0], o.inputs[0]); me.materials.append(m)
    if k == 'frunza': a = np.zeros((32, 32, 3), np.float32) + (58, 112, 52)
    else: im = bpy.data.images.load(f'{TXD}/{k}.png'); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], -1)[::-1, :, :3] * 255
    TEX[k] = a; s.inputs[0].default_value = (*((a.mean((0, 1)) / 255) ** 2.2), 1)
me.polygons.foreach_set('material_index', MI.astype(np.int32)); me.update(); ob = bpy.data.objects.new('s', me); sc.collection.objects.link(ob); ca = me.color_attributes.new('lum', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = ca
for x, y in LUM: l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = 1.2, .6; l.energy = 62; l.color = (1, .98, .95); q = bpy.data.objects.new('l', l); q.location = (x, y, H - .08); sc.collection.objects.link(q)
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.max_bounces = 5; bpy.context.view_layer.objects.active = ob; ob.select_set(True); sc.render.bake.target = 'VERTEX_COLORS'
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); LC = np.empty(len(V) * 4, np.float32); ca.data.foreach_get('color', LC); LC = LC.reshape(-1, 4)[:, :3]
# varfurile din acelasi loc, cu aceeasi fata, primesc aceeasi lumina; apoi curba de expunere
fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9; K = np.round(np.column_stack([V, np.repeat(fn, 4, 0)]), 2); _, inv, nr = np.unique(K, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); S = np.zeros((len(nr), 3)); np.add.at(S, inv, LC); LC = (S / nr[:, None])[inv]
EX = .80 / np.median(LC[np.repeat(MI == 0, 4)].mean(1)); L8 = np.clip((.24 + .76 * (1 - np.exp(-1.6 * LC * EX)) / (1 - math.exp(-1.6))) * 255, 60, 255); L8[np.repeat(MI == MN.index('lumina'), 4)] = 255; print('expunere', round(float(EX), 2), 'lumina medie', L8.mean().round())
# ---- dff
T3 = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); M3 = np.r_[MI, MI]; X = np.column_stack([V - ORIG, UV * (1, -1) + (0, 1), np.round(L8)]); X, inv = np.unique(np.round(X, 4), axis=0, return_inverse=True); T3 = inv.ravel()[T3]; o = np.argsort(M3, kind='stable'); T3, M3 = T3[o], M3[o]; nv = len(X); assert nv < 65000
P = X[:, :3]; r = float(np.linalg.norm(P, axis=1).max()); print('raza', round(r, 1), 'din 21.9'); assert r < 21.5
g = struct.pack('<4I', 0x1004E, len(T3), nv, 1) + np.column_stack([X[:, 5:8], np.full(nv, 255)]).astype('u1').tobytes() + X[:, 3:5].astype('<f4').tobytes() + np.column_stack([T3[:, 1], T3[:, 0], M3, T3[:, 2]]).astype('<u2').tobytes() + struct.pack('<4f2I', 0, 0, 0, r, 1, 0) + P.astype('<f4').tobytes()
mat = lambda t: ch(7, ch(1, struct.pack('<I4BIIfff', 0, 255, 255, 255, 255, 0, 1, 1., 1., 1.)) + comun.tex('sp_' + t) + ch(3, b'')); ml = ch(8, ch(1, struct.pack('<I', len(MN)) + b'\xff' * 4 * len(MN)) + b''.join(map(mat, MN))); bm = struct.pack('<3I', 0, len(MN), 3 * len(T3))
for j in range(len(MN)): q = T3[M3 == j]; bm += struct.pack('<2I', q.size, j) + q.astype('<u4').tobytes()
d = ch(0x10, ch(1, struct.pack('<3I', 1, 0, 0)) + ch(0xE, ch(1, struct.pack('<I12fiI', 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, -1, 0x20003)) + ch(3, ch(0x253F2FE, b'wshxrefhse2'))) + ch(0x1A, ch(1, struct.pack('<I', 1)) + ch(0xF, ch(1, g) + ml + ch(3, ch(0x50E, bm)))) + ch(0x14, ch(1, struct.pack('<4I', 0, 0, 5, 0)) + ch(3, b'')) + ch(3, b''))
open(f'{OUT}/wshxrefhse2.dff', 'wb').write(d); comun.scrie_txd(f'{OUT}/wshxrefhse2.txd', [comun.textura('sp_' + k, TEX[k]) for k in MN]); print('GATA fete', len(T3), 'varfuri', nv, len(d) // 1024, 'KB txd', os.path.getsize(f'{OUT}/wshxrefhse2.txd') // 1024, 'KB; coliziuni', len(COL))
np.savez(f'{OUT}/date.npz', col=np.array(COL, float)); open(f'{OUT}/coliziuni.inc', 'w').write(',\n'.join('    { %.1f, %.3f, %.3f, %.3f, %.1f, %.1f, %.1f }' % c for c in COL) + '\n')
# ---- pozele: exact ce contine fisierul (textura x lumina din varfuri)
if POZE:
    sys.path.insert(0, '/home/samp/.cache/urban-haine/samp'); import kit
    for q in [q for q in bpy.data.objects if q.type == 'LIGHT']: bpy.data.objects.remove(q)
    at = me.color_attributes.new('vz', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', np.column_stack([(L8 / 255) ** 2.2, np.ones(len(L8))]).astype(np.float32).ravel()); u = me.uv_layers.new(); u.data.foreach_set('uv', UV.astype(np.float32).ravel())
    def emis(m, img, vz=True):
        N = m.node_tree; N.nodes.clear(); o = N.nodes.new('ShaderNodeOutputMaterial'); e = N.nodes.new('ShaderNodeEmission'); i = N.nodes.new('ShaderNodeTexImage'); i.image = img; x = N.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; N.links.new(i.outputs[0], x.inputs[6]); x.inputs[7].default_value = (.7, .7, .7, 1)
        if vz: v = N.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'vz'; N.links.new(v.outputs[0], x.inputs[7])
        N.links.new(x.outputs[2], e.inputs[0]); b = N.nodes.new('ShaderNodeMixShader'); t = N.nodes.new('ShaderNodeBsdfTransparent'); ge = N.nodes.new('ShaderNodeNewGeometry'); mx = N.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; iv = N.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; N.links.new(i.outputs[1], iv.inputs[1]); N.links.new(ge.outputs['Backfacing'], mx.inputs[0]); N.links.new(iv.outputs[0], mx.inputs[1]); N.links.new(mx.outputs[0], b.inputs[0]); N.links.new(e.outputs[0], b.inputs[1]); N.links.new(t.outputs[0], b.inputs[2]); N.links.new(b.outputs[0], o.inputs[0])
    def imag(k, a): h, l = a.shape[:2]; im = bpy.data.images.new(k, l, h, alpha=True); c = a if a.shape[2] == 4 else np.dstack([a, np.full((h, l), 255)]); im.pixels.foreach_set((c[::-1] / 255).astype(np.float32).ravel()); im.pack(); return im
    for m in me.materials: emis(m, imag(m.name, TEX[m.name]))
    gr = np.zeros((64, 64, 4), np.float32); gr[..., :3] = 95; gr[:, ::8, 3] = gr[:, 1::8, 3] = 255; gr[:3, :, 3] = gr[30:34, :, 3] = gr[-3:, :, 3] = 255; mg = bpy.data.materials.new('g'); mg.use_nodes = True; emis(mg, imag('g', gr), False)
    for c in COL:
        if c[0] in (19302, 19303): x, y, z = c[1:4]; m2 = bpy.data.meshes.new('g'); m2.from_pydata([(x - .875, y, 0), (x + .875, y, 0), (x + .875, y, 2.5), (x - .875, y, 2.5)], [], [(0, 1, 2, 3)]); u2 = m2.uv_layers.new(); u2.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); m2.materials.append(mg); m3 = m2.copy(); m3.flip_normals(); [sc.collection.objects.link(bpy.data.objects.new('g', k)) for k in (m2, m3)]; sc.collection.objects[-1].location.y = .01
    from mathutils import Vector
    cam = bpy.data.cameras.new('c'); cam.angle = math.radians(82); cam.clip_start = .05; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 1000, 562
    for n, a, b in (('1_hol', (6.9, .5, 1.75), (4.6, 7.5, 1.55)), ('2_hol_iesire', (9.9, 7.2, 1.9), (2.0, .6, 1.3)), ('3_vestiar', (13.0, 5.2, 1.85), (20.5, 3.0, 1.3)), ('4_arest', (10.1, 8.6, 1.85), (5.2, 13.2, 1.2)), ('5_celule', (11.2, 8.5, 1.8), (19.0, 11.9, 1.25)), ('6_hol_mic', (11.5, .5, 1.75), (11.5, 9, 1.4))):
        co.location = a; co.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
