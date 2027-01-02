"""Adaugirile noastre: rampa de lumini si placutele. Foloseste piese.pkl; se importa din randare si din export."""
import numpy as np, math, os
def cutie(x0, x1, y0, y1, z0, z1): 
    v = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float); f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]; return plat(v, f)
def plat(v, f, uv=None):
    """Fiecare fata cu varfurile si normala ei"""
    V, N, U, F = [], [], [], []
    for t in f:
        a, b, c = v[list(t)]; n = np.cross(b - a, c - a); n = n / (np.linalg.norm(n) + 1e-12); k = len(V); V += [a, b, c]; N += [n] * 3; U += [uv[i] if uv is not None else (0, 0) for i in t]; F.append((k, k + 1, k + 2))
    return dict(v=np.array(V), n=np.array(N), uv=np.array(U, float), f=np.array(F))
def profil(x0, x1, P):
    k = len(P); v = np.array([(x, y, z) for x in (x0, x1) for y, z in P]); f = []
    for i in range(k): j = (i + 1) % k; f += [(i, j, j + k), (i, j + k, i + k)]
    f += [(0, i + 1, i) for i in range(1, k - 1)] + [(k, k + i, k + i + 1) for i in range(1, k - 1)]; c = v.mean(0)
    return plat(v, [t if np.dot(np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]), v[list(t)].mean(0) - c) > 0 else (t[0], t[2], t[1]) for t in f])
Z = 1.575; Y = -.10                                               # plafonul masinii are 1.558 in varf
FORMA = [(Y - .14, Z), (Y - .13, Z + .05), (Y - .085, Z + .078), (Y + .085, Z + .078), (Y + .13, Z + .05), (Y + .14, Z)]
def rampa():
    """girofarul cu LED-uri din girofar.npz; soclul sta la Z - .015"""
    D = np.load(os.path.dirname(os.path.abspath(__file__)) + '/../girofar.npz'); r = []
    for m in ('negru', 'gri', 'albastru', 'girosticla'): v = D[m + '_v'].astype(float) + (0, Y, Z - .075); r.append(dict(v=v, n=D[m + '_n'].astype(float), uv=np.zeros((len(v), 2)), f=np.arange(len(v)).reshape(-1, 3), m=m))
    return r
def rampa_simpla():
    r = []
    for x0, x1, m in ((-.60, -.13, 'albastru'), (.13, .60, 'albastru'), (-.128, .128, 'gri')): r.append(dict(profil(x0, x1, FORMA), m=m))
    r.append(dict(cutie(-.605, .605, Y - .145, Y + .145, Z - .018, Z), m='negru'))
    for x in (-.45, .45): r.append(dict(cutie(x - .03, x + .03, Y - .05, Y + .05, 1.49, Z - .016), m='negru'))
    return r
def placa(y, z, s, inclin=0):
    """s = 1 in fata, -1 in spate; fundalul nostru si deasupra textul pus de server (carplate)"""
    L, H = .262, .0575; r = []
    for l, h, dx, d, m in ((L, H, 0, 0, 'placa'), (.205, .046, .024, .0025, 'numar')):
        cx = -s * dx * -1 if s < 0 else -dx; v = np.array([(cx - l * s * -1, 0, -h), (cx + l * s * -1, 0, -h), (cx + l * s * -1, 0, h), (cx - l * s * -1, 0, h)])
        v = v @ np.array([[1, 0, 0], [0, math.cos(inclin), math.sin(inclin)], [0, -math.sin(inclin), math.cos(inclin)]]) + (0, y + s * d, z)
        r.append(dict(plat(v, [(0, 1, 2), (0, 2, 3)], [(0, 1), (1, 1), (1, 0), (0, 0)]), m=m))
    return r
PF = (2.253, .551, 1); PS = (-2.186, .523, -1, .20)               # locul placutelor
