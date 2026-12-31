"""Loganul lui Dan (CC-BY 4.0, vezi SURSA.txt) -> piese pentru San Andreas + textura cu colantarea politiei.
blender -b -P masina.py -- scene.gltf <folder colantare> <iesire>"""
import bpy, sys, json, pickle, math, os
import numpy as np
SURSA, COL, OUT = sys.argv[sys.argv.index('--') + 1:][:3]
g = json.load(open(SURSA)); bin_ = open(os.path.join(os.path.dirname(SURSA), g['buffers'][0]['uri']), 'rb').read()
TIP = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}; N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def acc(i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; n = N[a['type']]; t = TIP[a['componentType']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or n * t().nbytes
    return np.lib.stride_tricks.as_strided(np.frombuffer(bin_, t, offset=o, count=1).copy() if False else np.ndarray((a['count'], n), t, bin_, o, (s, t().nbytes)), (a['count'], n), (s, t().nbytes)).copy()
MAT = {0: 'ext', 1: 'int', 2: 'sticla'}; P = {}
nume = {x.get('mesh'): None for x in g['nodes']}
PARTE = ['body'] * 5 + ['door_FL'] * 3 + ['door_FR'] * 3 + ['door_RL'] * 3 + ['door_RR'] * 3 + ['trunk'] * 2 + ['wheel_FL', 'wheel_FR', 'wheel_RL', 'wheel_RR']
def cauta(i, parte):
    n = g['nodes'][i]; q = n.get('name', '')
    if 'mesh' in n: parte = PARTE[n['mesh']]
    if 'mesh' in n:
        for p in g['meshes'][n['mesh']]['primitives']:
            a = p['attributes']; v = acc(a['POSITION']); nr = acc(a['NORMAL']); uv = acc(a['TEXCOORD_0']); f = acc(p['indices']).reshape(-1, 3).astype(int)
            S = lambda m: np.column_stack([m[:, 2], m[:, 0], m[:, 1]])       # joc: x dreapta, y inainte, z sus
            P.setdefault(parte, []).append(dict(v=S(v) / 100, n=S(nr), uv=uv.astype(float), f=f, m=MAT[p['material']]))
    for c in n.get('children', []): cauta(c, parte)
for r in g['scenes'][0]['nodes']: cauta(r, 'body')
print({k: [(q['m'], len(q['f'])) for q in v] for k, v in P.items()})

def imagine(cale):
    i = bpy.data.images.load(os.path.abspath(cale)); i.colorspace_settings.name = 'Non-Color'; l, h = i.size; a = np.empty(l * h * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(h, l, 4)[::-1].copy()
D = os.path.dirname(SURSA) + '/textures/'; E = imagine(D + 'exterior_baseColor.png'); H = E.shape[0]
M = json.load(open(COL + '/marimi.json')); C = {k: np.fromfile(f'{COL}/{k}.rgba', np.uint8).reshape(h, l, 4).astype(np.float32) / 255 for k, (l, h) in M.items()}
def ia(n, u, v):
    a = C[n]; h, l = a.shape[:2]; x = np.clip(u * l - .5, 0, l - 1.001); y = np.clip(v * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); x, y = (x - i)[:, None], (y - j)[:, None]
    return (a[j, i] * (1 - x) + a[j, i + 1] * x) * (1 - y) + (a[j + 1, i] * (1 - x) + a[j + 1, i + 1] * x) * y
# ---- pentru fiecare punct al texturii: locul de pe masina
poz = np.zeros((H, H, 3), np.float32); nor = np.zeros((H, H, 3), np.float32); are = np.zeros((H, H), bool); parte = np.zeros((H, H), np.uint8)
for k, L in P.items():
    if k.startswith('wheel'): continue
    for q in L:
        if q['m'] != 'ext': continue
        for t in q['f']:
            U = q['uv'][t] * H - .5; a, b, c = U; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(d) < 1e-6: continue
            x0, y0 = np.maximum(np.floor(U.min(0) - 2), 0).astype(int); x1, y1 = np.minimum(np.ceil(U.max(0) + 2), H - 1).astype(int)
            X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; w0 = 1 - w1 - w2
            tol = 2.0 / math.sqrt(abs(d)) ; ins = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4); m = (w0 > -tol) & (w1 > -tol) & (w2 > -tol); m = m & (ins | ~are[Y, X])
            if not m.any(): continue
            W = np.stack([w0[m], w1[m], w2[m]], 1); yy, xx = Y[m], X[m]; poz[yy, xx] = W @ q['v'][t]; nn = W @ q['n'][t]; nor[yy, xx] = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9)
            are[yy, xx] |= ins[m]
ocup = np.abs(nor).sum(2) > 0
rgb = E[..., :3]; vops = ocup & (rgb[..., 2] > rgb[..., 0] * 2.0 + .08) & (rgb[..., 2] > .22) & (rgb[..., 1] < rgb[..., 2] * .8)
print('vopsea', round(vops.mean(), 3))
# siglele si inscriptia din spate: devin vopsea
for nm, (x0, x1, y0, y1) in {'placa fata': (1958, 1980, 762, 896), 'placa spate': (1498, 1518, 278, 408)}.items(): q = poz[y0:y1, x0:x1].reshape(-1, 3); q = q[np.abs(q).sum(1) > 0]; print(nm, q.min(0).round(3), q.max(0).round(3), nor[y0:y1, x0:x1].reshape(-1, 3).mean(0).round(2))
def in_cutie(x0, x1, y0, y1, z0, z1): return ocup & (poz[..., 0] > x0) & (poz[..., 0] < x1) & (poz[..., 1] > y0) & (poz[..., 1] < y1) & (poz[..., 2] > z0) & (poz[..., 2] < z1)
gri = in_cutie(-.095, .095, 2.10, 2.35, .60, .86) & (rgb.sum(2) > .75); E[gri, :3] = (.10, .105, .11)      # sigla din fata
vops |= in_cutie(-.12, .12, -2.3, -1.9, .80, 1.02) | in_cutie(-.62, -.25, -2.3, -1.9, .84, 1.05)
y, x = np.nonzero(vops); p, n = poz[y, x], nor[y, x]; r = np.empty((len(p), 4), np.float32)
lat = np.abs(n[:, 0]) > .62; sus = ~lat & (n[:, 2] > .60); fata = ~lat & ~sus & (p[:, 1] > 0); sp = ~lat & ~sus & ~fata
dr = lat & (p[:, 0] > 0); st = lat & (p[:, 0] <= 0)
r[dr] = ia('dreapta', (p[dr, 1] + 2.3) / 4.6, 1 - p[dr, 2] / 1.6); r[st] = ia('stanga', (2.3 - p[st, 1]) / 4.6, 1 - p[st, 2] / 1.6)
r[sus] = ia('sus', (p[sus, 0] + 1) / 2, (2.3 - p[sus, 1]) / 4.6); r[fata] = ia('fata', (1 - p[fata, 0]) / 2, 1 - p[fata, 2] / 1.6); r[sp] = ia('spate', (p[sp, 0] + 1) / 2, 1 - p[sp, 2] / 1.6)
# umbrele fine din textura originala raman: cat de inchisa este vopseaua fata de culoarea ei plina
lum = rgb[y, x] @ np.array([.3, .59, .11]); plin = np.median(lum); fac = np.clip(lum / plin, .35, 1.0)[:, None]
E[y, x, :3] = r[:, :3] * fac
np.save(OUT + '/ext.npy', (np.clip(E[..., :3], 0, 1) * 255 + .5).astype(np.uint8))
def salveaza(a, n):
    h, l = a.shape[:2]; i = bpy.data.images.new(n, l, h, alpha=True); i.colorspace_settings.name = 'Non-Color'; q = np.ones((h, l, 4), np.float32); q[..., :a.shape[2]] = a; i.pixels.foreach_set(q[::-1].ravel()); i.filepath_raw = f'{OUT}/{n}.png'; i.file_format = 'PNG'; i.save()
salveaza(np.clip(E[..., :3], 0, 1), 'ext')
I = imagine(D + 'interior_baseColor.png'); I = I[..., :3].reshape(512, 4, 512, 4, 3).mean((1, 3)); salveaza(I, 'int'); np.save(OUT + '/int.npy', (I * 255 + .5).astype(np.uint8))
G = imagine(D + 'exterior_transparent_baseColor.png'); print('sticla alfa', np.unique((G[::16, ::16, 3] * 255).astype(int))[:12]); np.save(OUT + '/sticla.npy', (G * 255 + .5).astype(np.uint8)); salveaza(G, 'sticla')
salveaza(C['placa'], 'placa'); pickle.dump(P, open(OUT + '/piese.pkl', 'wb'))
