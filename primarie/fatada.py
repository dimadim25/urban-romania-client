"""Fatada primariei (Los Santos), in coordonatele jocului; modelul ia locul avionului nefolosit ap_jumbo_01 (1683). blender -b -P fatada.py -- <folder texturi> <folder iesire> [poze]"""
import os
AICI = os.path.dirname(os.path.abspath(__file__)); E = AICI + '/../sectie/exterior.py'; cod = open(E).read(); g1 = cod[:cod.index('def ls():')]; g2 = cod[cod.index('VED = {}'):]
g1 = g1[:g1.index('SM = {')] + "SM = {'mare': (0, 0, 1024, 200), 'ban1': (0, 200, 300, 1024), 'ban2': (302, 200, 602, 1024), 'usi': (604, 200, 1024, 620), 'ro': (604, 620, 814, 820), 'ue': (814, 620, 1024, 820), 'info': (604, 820, 1024, 1024)}\n" + g1[g1.index('def semn('):]
k = g1.index('MN = ['); g1 = g1[:k] + "MN = ['placaj', 'bleumarin', 'metal', 'negru', 'semne', 'lumina', 'lemn', 'brau']" + g1[g1.index('; TEX = {}', k):]
__file__ = E; exec(compile(g1, 'ext1', 'exec'), globals())
def steag(k, x, y, z, h=7.6):
    cut(x - .25, x + .25, y - .25, y + .25, z - .3, z + .3, 'placaj'); cut(x - .05, x + .05, y - .05, y + .05, z, z + h, 'metal'); z += h - 7.6; u0, v0, u1, v1 = [q / 1024 for q in SM[k]]
    for i in range(6):
        a, b = i / 6, (i + 1) / 6; da, db = .16 * math.sin(a * 8), .16 * math.sin(b * 8); p = [(x - a * 2.6, y + da, z + 5.5 - .25 * a), (x - b * 2.6, y + db, z + 5.5 - .25 * b), (x - b * 2.6, y + db, z + 7.4 - .25 * b), (x - a * 2.6, y + da, z + 7.4 - .25 * a)]; t = [(u0 + (u1 - u0) * a, 1 - v1), (u0 + (u1 - u0) * b, 1 - v1), (u0 + (u1 - u0) * b, 1 - v0), (u0 + (u1 - u0) * a, 1 - v0)]
        patrat(p, t, 'semne', 4); patrat([p[1], p[0], p[3], p[2]], [t[1], t[0], t[3], t[2]], 'semne', 4)
def prim():
    y = -1750.85; cut(1467.9, 1494.6, y, y + .22, 26.9, 30.9, 'placaj', 2.4); cut(1467.9, 1494.6, y, y + .34, 26.45, 26.95, 'brau', 2.); cut(1467.9, 1494.6, y, y + .5, 30.85, 31.5, 'brau', 2.6); cut(1467.9, 1494.6, y - .1, y + .62, 31.5, 31.7, 'placaj')
    cut(1473.1, 1489.3, y + .22, y + .42, 27.2, 30.6, 'placaj'); spre_nord('mare', y + .44, 1473.2, 1489.2, 27.33, 30.46)
    for x in (1470.6, 1491.8): cut(x - 1.5, x + 1.5, y + .22, y + .34, 27.5, 30.4, 'brau', 3.); cut(x - .28, x + .28, y + .34, y + .9, 28.2, 29.7, 'negru'); cut(x - .2, x + .2, y + .9, y + .96, 28.35, 29.55, 'lumina')
    for i in range(7): steag('ro' if i % 2 == 0 else 'ue', 1469.9 + i * 3.75, -1752.0, 31.9, 5.2)
    for k, x in (('ban1', 1499.6), ('ban2', 1462.4)): cut(x - 1.62, x + 1.62, -1750.3, -1750.14, 16.6, 25.7, 'negru'); spre_nord(k, -1750.12, x - 1.55, x + 1.55, 16.7, 25.2); cut(x - 1.62, x + 1.62, -1750.2, -1750.0, 25.66, 25.76, 'lumina')
    w = -1772.66; cut(1474.5, 1487.7, w, w + .14, 17.8, 23.4, 'placaj'); cut(1474.5, 1487.7, w, w + .2, 17.8, 18.5, 'brau', 2.6); cut(1474.5, 1487.7, w, w + .22, 23.3, 23.8, 'brau', 2.); cut(1478.5, 1483.7, w + .1, w + .42, 17.8, 21.75, 'lemn'); spre_nord('usi', w + .44, 1478.85, 1483.35, 17.82, 21.3)
    cut(1477.2, 1485.0, w, w + 1.5, 21.75, 21.95, 'lemn'); cut(1477.2, 1485.0, w + 1.5, w + 1.54, 21.8, 21.9, 'lumina'); cut(1478.1, 1484.1, w + .1, w + .25, 22.1, 23.3, 'negru'); spre_nord('mare', w + .27, 1478.2, 1484.0, 22.13, 23.26)
    for x in (1475.9, 1486.3): cut(x - 1.05, x + 1.05, w + .1, w + .2, 19.0, 20.1, 'negru'); spre_nord('info', w + .22, x - 1.0, x + 1.0, 19.05, 20.02)
    steag('ro', 1496.2, -1745.2, 13.0); steag('ue', 1466.6, -1745.2, 13.0)
MODELE = [('ap_jumbo_01', 'ap_jumbos', prim, np.array((1481., -1762., 5.5)), 0, 30.1)]
k = g2.index("    DOAR" if "    DOAR" in g2 else "    if DOAR in"); g2 = g2[:k] + "    scena('primarie', [('ap_jumbo_01', (0, 0, 0), 0)], [(1430, -1830, 0, 1535, -1715, 70)], [((1492, -1719, 15.5), (1480.5, -1752, 22.5)), ((1481, -1752.6, 17.0), (1481, -1772, 20.2))])\n"
exec(compile(g2.replace("'se_' +", "'pf_' +"), 'ext2', 'exec'), globals())
