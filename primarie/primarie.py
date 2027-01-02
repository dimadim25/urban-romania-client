"""Interiorul primariei: hol cu trei ghisee si sala de casatorii. Foloseste uneltele din sectie/sectie.py (plasa, lumina calculata, .dff); modelul ia locul avionului nefolosit ap_learjet1_01 (1681).
blender -b -P primarie.py -- <folder texturi> <folder iesire> [poze]       Coordonate locale: x 0-21, y 0-14; originea este la 2.5 m sub mijlocul podelei."""
import os, re
AICI = os.path.dirname(os.path.abspath(__file__)); S = AICI + '/../sectie/sectie.py'; cod = open(S).read(); i = cod.index('# ---- camerele'); j = cod.index('# ---- plasa Blender')
def ruleaza(t): exec(compile(t.replace('os.path.abspath(__file__)', repr(S)), 'sectie.py', 'exec'), globals())
ruleaza(cod[:i]); H = 3.6; ORIG = np.array((10.5, 7, -2.5))
PN = {'mare': (0, 0, 1024, 200), 'ro': (0, 200, 300, 400), 'ue': (300, 200, 600, 400), 'program': (600, 200, 1024, 400), 'g1': (0, 400, 340, 510), 'g2': (341, 400, 681, 510), 'g3': (682, 400, 1022, 510), 'sala': (0, 510, 600, 600), 'iesire': (600, 510, 800, 600), 'bon': (800, 510, 1024, 600),
      **{f'afis{k}': (k * 204, 600, k * 204 + 202, 880) for k in range(5)}, 'ecran': (0, 880, 200, 1024), 'harta': (200, 880, 440, 1024), 'cert': (440, 880, 620, 1024), 'piatra': (620, 880, 1024, 1024)}
mob = cod[cod.index('def birou_pc'):]; ruleaza(mob[:mob.index('\n') + 1])
for f in ('def steag(', 'def banca(', 'def planta('): k = cod.index(f); m = re.search(r'\n(?=[a-z#])', cod[k:]); ruleaza(cod[k:k + m.start() + 1])
# ---- camerele
cutie(0, 0, -.1, 21, 14, 0, 'podea', 2.4, 'Z', .7); patrat([(0, 14, H), (21, 14, H), (21, 0, H), (0, 0, H)], [(0, 14 / 1.2), (21 / 1.2, 14 / 1.2), (21 / 1.2, 0), (0, 0)], 'tavan', .9)
perete('y', 0, 0, 21, [(6.0, 8.0, 2.6)]); perete('x', 0, 0, 14); perete('x', 21, 0, 14); perete('y', 14, 0, 21); perete('x', 14, 0, 14, [(2.6, 4.6, 2.6)])
LUM = [(x, y) for x in (2.4, 7, 11.6) for y in (2.2, 5.6, 8.9, 12.2)] + [(x, y) for x in (16, 19) for y in (2.2, 5.6, 8.9, 12.2)]
for x, y in LUM: cutie(x - .62, y - .32, H - .05, x + .62, y + .32, H, 'metal', fete='xXyY', pas=2); patrat([(x - .58, y + .28, H - .045), (x + .58, y + .28, H - .045), (x + .58, y - .28, H - .045), (x - .58, y - .28, H - .045)], [(0, 0), (1, 0), (1, 1), (0, 1)], 'lumina', 2)
# usile de la intrare, pe dinauntru
for a, b, u in ((6.02, 6.98, (0, 1)), (7.02, 7.98, (1, 0))): cutie(a, .03, 0, b, .098, 2.6, 'usa', 9, 'Y', 3); Q[-1] = (Q[-1][0], [(u[1], 0), (u[0], 0), (u[0], 1), (u[1], 1)], 'usa')
panou('iesire', 'y', .1, 1, 6.6, 7.4, 2.7, 3.02)
# covorul si benzile holului
cutie(6.1, .2, 0, 7.9, 8.6, .012, 'covor', 1.8, 'Z', .7)
# ---- ghiseele, la y 10
for k, a in enumerate((1.0, 5.2, 9.4)):
    b = a + 3.6; cutie(a, 10.0, 0, b, 10.6, 1.02, 'lemn', 1, 'xXyY'); cutie(a - .08, 9.88, 1.02, b + .08, 10.7, 1.08, 'alb', 1, 'xXyYZz'); cutie(a + .1, 9.97, .18, b - .1, 10.0, .26, 'lumina', 1, 'yZz', 1); cutie(a + .1, 9.97, .84, b - .1, 10.0, .88, 'metal', 1, 'yZz', 1)
    panou(f'g{k + 1}', 'y', 10.0, -1, a + .95, b - .95, .3, .8, False)
    m_ = (a + b) / 2
    for w in (m_ - .7, m_ + .7): cutie(w - .02, 10.1, 1.08, w + .02, 10.14, 2.3, 'metal', fete='xXyY', pas=3)
    cutie(m_ - .72, 10.08, 1.84, m_ + .72, 10.16, 2.32, 'negru', 1, 'xXyYZz', 2); panou(f'g{k + 1}', 'y', 10.08, -1, m_ - .7, m_ + .7, 1.86, 2.30, False)
    birou_pc(a + .8, 10.3, 1.08); cutie(a + 2.5, 10.1, 1.08, a + 2.9, 10.4, 1.1, 'alb', pas=2); cutie(a + 3.0, 10.15, 1.08, a + 3.1, 10.25, 1.2, 'metal', pas=2)
# peretele din spate: sigla mare, dulapuri, steaguri
cutie(3.2, 13.84, 1.98, 10.8, 13.9, 3.52, 'bleumarin', 1, 'xXyYZz'); panou('mare', 'y', 13.84, -1, 3.35, 10.65, 2.04, 3.46, False); steag(2.3, 13.4, 'ro'); steag(11.1, 13.4, 'ue')
for a, b in ((.15, 2.0), (12.0, 13.85)): cutie(a, 13.35, 0, b, 13.9, 2.1, 'lemn', 1, 'xXyZ'); [cutie(a + .05, 13.33, z, b - .05, 13.35, z + .03, 'metal', 1, 'yZz', 2) for z in (.5, 1.0, 1.5, 2.0)]
# ---- holul: banci, automat de bonuri, afise, harta
for y in (3.4, 5.2, 7.0): banca(1.6, y, 'y', 5); banca(9.3, y, 'y', 5)
cutie(8.5, .9, 0, 8.95, 1.3, 1.35, 'bleumarin', 1, 'xXyYZ'); panou('bon', 'x', 8.5, -1, .93, 1.27, .95, 1.15, False); panou('bon', 'y', 1.3, 1, 8.53, 8.92, .95, 1.15, False)
for k, y in enumerate((1.2, 3.0, 4.8, 6.6)): panou(f'afis{k}', 'x', .1, 1, y, y + 1.0, 1.35, 2.75)
panou('program', 'y', .1, 1, 2.2, 4.6, 1.45, 2.6); panou('harta', 'y', .1, 1, 9.8, 12.2, 1.35, 2.8); panou('afis4', 'x', 13.9, -1, 6.3, 7.3, 1.35, 2.75); panou('sala', 'x', 13.9, -1, 2.5, 4.7, 2.72, 3.05); pass
for p in ((.55, .6), (13.4, .6), (.55, 8.8), (13.4, 8.6)): planta(*p)
# ---- sala de casatorii
cutie(16.9, .2, 0, 18.1, 11.2, .012, 'covor', 1.2, 'Z', .7); cutie(15.0, 11.2, 0, 20.0, 13.9, .16, 'lemn', 1, 'xXyZ'); cutie(16.4, 12.2, .16, 18.6, 12.9, .92, 'alb', 1, 'xXyY'); cutie(16.3, 12.1, .92, 18.7, 13.0, .98, 'lemn', 1, 'xXyYZz'); cutie(17.2, 12.35, .98, 17.8, 12.75, 1.0, 'alb', pas=2)
cutie(16.45, 12.15, .5, 18.55, 12.2, .8, 'flori', .5, 'xXyZz'); panou('piatra', 'y', 13.9, -1, 15.9, 19.1, 1.75, 2.9); steag(15.4, 13.4, 'ro'); steag(19.0, 13.4, 'ue')
for i in range(13):                                                 # arcada cu flori, la inceputul covorului
    a = math.pi * i / 12; x, z = 17.5 - 1.35 * math.cos(a), 1.75 + 1.1 * math.sin(a); cutie(x - .17, 10.35, z - .17, x + .17, 10.65, z + .17, 'flori', .5, 'xXyYZz', 1)
for x in (16.15, 18.85): cutie(x - .13, 10.4, 0, x + .13, 10.6, 1.75, 'flori', .5, 'xXyY', 1)
for y in (2.4, 3.9, 5.4, 6.9, 8.4): banca(14.55, y, 'y', 3); banca(18.55, y, 'y', 3)
for k, y in ((0, 2.0), (1, 7.0), (2, 11.0)): cutie(20.86, y, 1.0, 20.9, y + 1.6, 2.9, 'lumina', 1, 'x', 2); [cutie(20.84, y + q, 1.0, 20.9, y + q + .05, 2.9, 'lemn', 1, 'xyY', 2) for q in (-.05, .775, 1.6)]; [cutie(20.84, y - .05, z, 20.9, y + 1.65, z + .05, 'lemn', 1, 'xZz', 2) for z in (.95, 2.9)]
panou('cert', 'x', 14.1, 1, 6.2, 7.4, 1.5, 2.5); panou('afis3', 'x', 14.1, 1, 8.4, 9.4, 1.35, 2.75); panou('iesire', 'x', 14.1, 1, 3.2, 4.0, 2.72, 3.04)
for p in ((14.7, .6), (20.4, .6), (14.7, 10.6), (20.4, 10.6)): planta(*p)
# ---- coliziunile
zid('y', 0, 0, 21); zid('x', 0, 0, 14); zid('x', 21, 0, 14); zid('y', 14, 0, 21); zid('x', 14, -.61, 2.6); zid('x', 14, 4.6, 14)
zid('y', 10.3, 0, 13.9, 1.0); zid('y', 12.55, 16.0, 19.0, .95); lada(8.72, 1.1, 1.3, 90)
for y in (3.4, 5.2, 7.0): zid('y', y + .03, 1.55, 4.75, .86); zid('y', y + .03, 9.25, 12.45, .86)
for y in (2.4, 3.9, 5.4, 6.9, 8.4): [lada(x + q, y + .1, .86) for x in (14.55, 18.55) for q in (.35, .95, 1.5)]
for x in (5.25, 15.75):
    for y in (4.6, 9.4): COL.append((19379, x, y, -.1, 0, 90, 0))
VEDERI = (('1_hol', (7.0, .5, 1.8), (7.0, 10, 1.65)), ('2_ghisee', (12.9, 6.2, 1.9), (4.0, 11.5, 1.35)), ('3_iesire', (.8, 9.2, 2.1), (9.5, .5, 1.2)), ('4_sala', (17.5, .6, 1.85), (17.5, 12, 1.45)), ('5_sala_usa', (20.3, 9.8, 2.0), (14.5, 2.2, 1.2)), ('6_functionar', (5.0, 13.0, 1.8), (8.5, 2, 1.1)))
VEDERI = [v for v in VEDERI if v[0][0] in os.environ.get('VEDERI', '123456')]
coada = cod[j:].replace('wshxrefhse2', 'ap_learjet1_01').replace("'sp_'", "'pm_'").replace('r < 21.5', 'r < 15').replace('din 21.9', 'din 13.4').replace("'bleumarin', 'dulap', 'usa', 'panouri', 'frunza', 'lumina']", "'bleumarin', 'covor', 'alb', 'flori', 'usa', 'panouri', 'frunza', 'lumina']")
a = coada.index("for n, a, b in (('1_hol'"); b = coada.index(':\n', a); coada = coada[:a] + 'for n, a, b in VEDERI' + coada[b:]; ruleaza(coada.replace('np.median(LC[np.repeat(MI == 0, 4)].mean(1))', 'np.median((lambda w_: w_[w_ > w_.max() * .03])(LC[np.repeat(MI == 0, 4)].mean(1)))').replace('if POZE:', 'if POZE and VEDERI:').replace("print('expunere'", "L8[np.repeat(MI != MN.index('lumina'), 4)] *= .80; print('expunere'"))
