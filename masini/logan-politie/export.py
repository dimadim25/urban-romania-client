"""piese.pkl + texturi -> copcarla.dff si copcarla.txd (GTA San Andreas). blender -b -P export.py -- <folder> <iesire>"""
import bpy, sys, os, struct, pickle, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; import piese
IN, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; P = pickle.load(open(IN + '/piese.pkl', 'rb')); VER = 0x1803FFFF
S, ZJ = 1.08, -.783                                                # masinile din joc sunt putin mai mari decat in realitate
G = lambda v: np.asarray(v, float) * S + (0, 0, ZJ)
def ch(i, d): return struct.pack('<III', i, len(d), VER) + d
def st(t): b = t.encode() + b'\0'; return ch(2, b + b'\0' * (-len(b) % 4))
def tex(n): return ch(6, ch(1, struct.pack('<I', 0x11106)) + st(n) + st('') + ch(3, b''))
#        culoare              textura       oglindire  luciu
MAT = {'ext': ((255, 255, 255, 255), 'logan_ext', .16, .45), 'int': ((255, 255, 255, 255), 'logan_int', 0, .05), 'sticla': ((255, 255, 255, 255), 'logan_sticla', .35, .6),
       'albastru': ((40, 95, 255, 255), None, .25, .6), 'girosticla': ((30, 80, 245, 135), None, .35, .7), 'gri': ((190, 195, 200, 255), None, .2, .5), 'negru': ((22, 22, 24, 255), None, 0, .15), 'placa': ((255, 255, 255, 255), 'logan_placa', 0, .1),
       'numar': ((255, 255, 255, 255), 'carplate', 0, 0), 'vlo': ((255, 255, 255, 255), 'logan_ext', 0, 0)}
ORD = ['ext', 'vlo', 'int', 'negru', 'gri', 'albastru', 'placa', 'numar', 'sticla', 'girosticla']
def material(k):
    c, t, env, spec = MAT[k]; e = b''
    if env: e += ch(0x120, struct.pack('<IIffI', 2, 2, 1.0, 0, 1) + tex('xvehicleenv128') + struct.pack('<I', 0))
    e += ch(0x253F2FC, struct.pack('<5fI', 1, 1, 1, 1, env, 0))
    if spec: e += ch(0x253F2F6, struct.pack('<f', spec) + b'vehiclespecdot64'.ljust(24, b'\0'))
    return ch(7, ch(1, struct.pack('<I4BIIfff', 0, *c, 0, 1 if t else 0, .45, 1.0, 1.0)) + (tex(t) if t else b'') + ch(3, e))
def uneste(L, orig=(0, 0, 0), brut=False):
    """Strange bucatile pe materiale, cu varfuri unice"""
    V, N, U, F = [], [], [], []; mats = [k for k in ORD if any(q['m'] == k for q in L)]
    for mi, k in enumerate(mats):
        for q in L:
            if q['m'] != k: continue
            v = (q['v'] if brut else G(q['v'])) - orig; n = q['n'] / (np.linalg.norm(q['n'], axis=1, keepdims=True) + 1e-9)
            a = np.round(np.hstack([v, n, q['uv']]), 5); a, inv = np.unique(a, axis=0, return_inverse=True); f = inv.ravel()[q['f']]
            f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; b = sum(map(len, V)); V.append(a[:, :3]); N.append(a[:, 3:6]); U.append(a[:, 6:8]); F += [(x + b, y + b, z + b, mi) for x, y, z in f]
    return np.vstack(V), np.vstack(N), np.vstack(U), F, mats
def geometrie(d):
    V, N, U, F, mats = d; nv = len(V); assert nv < 65000; c = (V.min(0) + V.max(0)) / 2; r = np.linalg.norm(V - c, axis=1).max()
    b = struct.pack('<4I', 0x00010076, len(F), nv, 1) + U.astype('<f4').tobytes() + b''.join(struct.pack('<4H', y, x, m, z) for x, y, z, m in F)
    b += struct.pack('<4f2I', *c, r, 1, 1) + V.astype('<f4').tobytes() + N.astype('<f4').tobytes()
    ml = ch(8, ch(1, struct.pack('<I', len(mats)) + b'\xff\xff\xff\xff' * len(mats)) + b''.join(material(k) for k in mats))
    bm = struct.pack('<3I', 0, len(mats), 3 * len(F))
    for i in range(len(mats)): q = [k for x, y, z, m in F if m == i for k in (x, y, z)]; bm += struct.pack('<2I', len(q), i) + np.array(q, '<u4').tobytes()
    return ch(0xF, ch(1, b) + ml + ch(3, ch(0x50E, bm)))

FR, AT, GE = [], [], []
def cadru(nume, par, poz=(0, 0, 0)): FR.append((nume, par, tuple(map(float, poz)))); return len(FR) - 1
def pune(fr, d): GE.append(geometrie(d)); AT.append((fr, len(GE) - 1)); return d
def lovit(L, k, sem):
    """Varianta indoita dupa lovitura: acelasi panou, cu umflaturi lente"""
    r = []; z = np.random.RandomState(sem).uniform(0, 6.28, 6)
    for q in L:
        v = q['v'].copy(); d = .022 * np.sin(v[:, 1] * 9 + z[0]) * np.sin(v[:, 2] * 8 + z[1]) + .014 * np.sin(v[:, 1] * 17 + z[2]) * np.sin(v[:, 2] * 15 + z[3] + v[:, 0] * 6); v[:, k] -= d * (np.sign(v[:, k]) if k == 0 else 1); r.append(dict(q, v=v))
    return r
r0 = cadru('copcarla', -1)
for n, p in (('engine', (0, 1.75, .70)), ('exhaust', (-.45, -2.15, .25)), ('headlights', (.62, 2.02, .70)), ('taillights', (.68, -2.05, .85)), ('ped_frontseat', (.36, .10, .62)), ('ped_backseat', (.40, -.82, .66)), ('ped_arm', (-.80, .30, .92)), ('petrolcap', (.86, -1.45, .86))): cadru(n, r0, G(p))
w = P['wheel_FR'][0]; cw = (w['v'].min(0) + w['v'].max(0)) / 2; cs = P['wheel_RR'][0]['v']; cs = (cs.min(0) + cs.max(0)) / 2; print('roti', cw.round(3), cs.round(3), 'raza', round((w['v'].max(0) - w['v'].min(0))[2] / 2, 3))
R = {}
for n, x, y in (('wheel_lf_dummy', -1, cw), ('wheel_lb_dummy', -1, cs), ('wheel_rb_dummy', 1, cs), ('wheel_rf_dummy', 1, cw)): R[n] = cadru(n, r0, G((x * abs(y[0]), y[1], y[2])))
pune(cadru('wheel', R['wheel_rf_dummy']), uneste([dict(w, v=(w['v'] - cw) * S)], brut=True))
ch0 = cadru('chassis_dummy', r0)
corp = P['body'] + piese.rampa() + piese.placa(*piese.PF) + piese.placa(*piese.PS)
rez = pune(cadru('chassis', ch0), uneste(corp)); print('corp', len(rez[0]), len(rez[3]))
for n, k, p in (('door_lf', 'door_FL', (-.848, .998, .772)), ('door_rf', 'door_FR', (.848, .998, .772)), ('door_lr', 'door_RL', (-.838, -.075, .727)), ('door_rr', 'door_RR', (.838, -.075, .727)), ('boot', 'trunk', (0, -1.651, 1.139))):
    d = cadru(n + '_dummy', ch0, G(p)); a = G(p); pune(cadru(n + '_ok', d), uneste(P[k], a)); pune(cadru(n + '_dam', d), uneste(lovit(P[k], 2 if n == 'boot' else 0, len(FR)), a))
# varianta simpla pentru distanta
v, u, f = [], [], []
for k in ('body', 'door_FL', 'door_FR', 'door_RL', 'door_RR', 'trunk'):
    for q in P[k]:
        if q['m'] == 'ext': b = sum(map(len, v)); v.append(G(q['v'])); u.append(q['uv']); f.append(q['f'] + b)
gl = [q for k in P for q in P[k] if q['m'] == 'sticla']
v, u, f = np.vstack(v), np.vstack(u), np.vstack(f); me = bpy.data.meshes.new('v'); me.from_pydata(v.tolist(), [], f.tolist()); l = me.uv_layers.new(); uu = np.zeros(len(me.loops) * 2); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); l.data.foreach_set('uv', u[li].ravel())
o = bpy.data.objects.new('v', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .17; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles()
vv = np.array([x.co for x in e.vertices]); T = [[(e.loops[i].vertex_index, *e.uv_layers[0].data[i].uv) for i in t.loops] for t in e.loop_triangles]; q = dict(v=np.array([vv[i] for t in T for i, _, _ in t]), n=np.array([e.vertices[i].normal for t in T for i, _, _ in t]), uv=np.array([(a, b) for t in T for _, a, b in t]), f=np.arange(len(T) * 3).reshape(-1, 3), m='vlo')
gv = [dict(q2, v=G(q2['v']), m='negru') for q2 in gl]; rb = [dict(q2, v=G(q2['v'])) for q2 in piese.rampa_simpla()[:3]]
d = uneste([q] + gv + rb, brut=True); pune(cadru('chassis_vlo', ch0), d); print('vlo', len(d[3]))

# ---- coliziune COL3
def col():
    b0, b1 = G((-.88, -2.18, .20)), G((.88, 2.25, 1.56)); c = (b0 + b1) / 2; ra = float(np.linalg.norm(b1 - c))
    SF = [(x, 1.88, .46, .30, 3) for x in (-.52, 0, .52)] + [(x, -1.85, .50, .30, 4) for x in (-.52, 0, .52)] + [(x, 1.38, .62, .36, 1) for x in (-.42, .42)] + [(x, -1.62, .74, .34, 2) for x in (-.42, .42)]
    SF += [(s * .42, y, .60, .42, p) for s, ps in ((-1, (5, 7)), (1, (6, 8))) for y, p in ((.55, ps[0]), (-.45, ps[1]))] + [(s * .32, y, 1.16, .34, 0) for s in (-1, 1) for y in (.10, -.45, -.85)]
    sf = b''.join(struct.pack('<4f4B', *G(p[:3]), p[3] * S, 63, p[4], 187, 64) for p in SF)
    pr = [(2.22, .62, .28, .74), (1.05, .84, .24, 1.0), (.25, .60, .24, 1.50), (-.95, .58, .24, 1.50), (-1.65, .80, .24, 1.14), (-2.15, .70, .30, 1.10)]; V = []
    for y, l, z0, z1 in pr: V += [(-l, y, z0), (l, y, z0), (l, y, z1), (-l, y, z1)]
    F = [(0, 2, 1), (0, 3, 2)]; F = [(0, 1, 2), (0, 2, 3)]
    for i in range(len(pr) - 1):
        for j in range(4): a, d = i * 4 + j, i * 4 + (j + 1) % 4; F += [(a, a + 4, d), (d, a + 4, d + 4)]
    k = 4 * (len(pr) - 1); F += [(k, k + 2, k + 1), (k, k + 3, k + 2)]; A = np.array(V); cc = A.mean(0)
    F = [t if np.dot(np.cross(A[t[1]] - A[t[0]], A[t[2]] - A[t[0]]), A[list(t)].mean(0) - np.array((0, A[list(t)][:, 1].mean() * .7, .7))) > 0 else (t[0], t[2], t[1]) for t in F]
    vt = b''.join(struct.pack('<3h', *[int(round(x * 128)) for x in G(p)]) for p in V); vt += b'\0' * (-len(vt) % 4); ft = b''.join(struct.pack('<3H2B', *t, 63, 187) for t in F)
    o1 = 116; o2 = o1 + len(sf); o3 = o2 + len(vt); h = struct.pack('<10f', *b0, *b1, *c, ra) + struct.pack('<3H2BI6I3I', len(SF), 0, len(F), 0, 0, 2, o1, 0, 0, o2, o3, 0, 0, 0, 0)
    d = b'copcarla'.ljust(22, b'\0') + struct.pack('<H', 0) + h + sf + vt + ft; return b'COL3' + struct.pack('<I', len(d)) + d
fl = struct.pack('<I', len(FR)) + b''.join(struct.pack('<12fiI', 1, 0, 0, 0, 1, 0, 0, 0, 1, *p, a, 0x00020003 if a < 0 else 3) for _, a, p in FR)
frl = ch(0xE, ch(1, fl) + b''.join(ch(3, ch(0x253F2FE, n.encode())) for n, _, _ in FR))
gel = ch(0x1A, ch(1, struct.pack('<I', len(GE))) + b''.join(GE))
atl = b''.join(ch(0x14, ch(1, struct.pack('<4I', a, b, 5, 0)) + ch(3, ch(0x1F, struct.pack('<2I', 0x120, 0)) + ch(0x120, struct.pack('<I', 1)))) for a, b in AT)
dff = ch(0x10, ch(1, struct.pack('<3I', len(AT), 0, 0)) + frl + gel + atl + ch(3, ch(0x253F2FA, col()))); open(OUT + '/copcarla.dff', 'wb').write(dff)

# ---- texturi DXT
def blocuri(a): h, l, c = a.shape; return a.reshape(h // 4, 4, l // 4, 4, c).transpose(0, 2, 1, 3, 4).reshape(-1, 16, c).astype(np.float32)
def dxt_culoare(b):
    m = b.mean(1, keepdims=True); d = b - m; cov = np.einsum('nij,nik->njk', d, d); ax = np.ones((len(b), 3), np.float32) * (.577)
    for _ in range(6): ax = np.einsum('njk,nk->nj', cov, ax); ax /= np.linalg.norm(ax, axis=1, keepdims=True) + 1e-9
    t = np.einsum('nij,nj->ni', d, ax); lo, hi = t.min(1), t.max(1); e = (hi - lo) / 24; m = m[:, 0]
    def q(k): c = np.clip(m + ax * k[:, None], 0, 255); return (np.round(c[:, 0] * 31 / 255).astype(int) << 11) | (np.round(c[:, 1] * 63 / 255).astype(int) << 5) | np.round(c[:, 2] * 31 / 255).astype(int)
    c0, c1 = q(hi - e), q(lo + e); c0, c1 = np.maximum(c0, c1), np.minimum(c0, c1)
    dc = lambda c: np.stack([(c >> 11) * 255 / 31, (c >> 5 & 63) * 255 / 63, (c & 31) * 255 / 31], 1).astype(np.float32); A, B = dc(c0), dc(c1); pal = np.stack([A, B, (2 * A + B) / 3, (A + 2 * B) / 3], 1)
    i = ((b[:, :, None] - pal[:, None]) ** 2).sum(3).argmin(2); i[c0 == c1] = 0; bits = (i.astype(np.uint32) << (2 * np.arange(16, dtype=np.uint32))).sum(1).astype('<u4')
    r = np.zeros(len(b), [('a', '<u2'), ('b', '<u2'), ('c', '<u4')]); r['a'], r['b'], r['c'] = c0, c1, bits; return r
def dxt5(a):
    b = blocuri(a); al = b[..., 3]; a0, a1 = np.round(al.max(1)), np.round(al.min(1)); pal = np.stack([a0, a1] + [((7 - k) * a0 + k * a1) / 7 for k in range(1, 7)], 1); i = np.abs(al[:, :, None] - pal[:, None]).argmin(2).astype(np.uint64); i[a0 == a1] = 0
    bits = np.zeros(len(b), np.uint64)
    for k in range(16): bits |= i[:, k] << np.uint64(3 * k)
    q = np.zeros((len(b), 16), np.uint8); q[:, 0], q[:, 1] = a0, a1; q[:, 2:8] = bits.astype('<u8').view(np.uint8).reshape(-1, 8)[:, :6]; q[:, 8:] = dxt_culoare(b[..., :3]).view(np.uint8).reshape(-1, 8); return q.tobytes()
def jum(a): h, l, c = a.shape; return a.reshape(h // 2, 2, l // 2, 2, c).mean((1, 3))
def textura(nume, a, alfa=False):
    a = a.astype(np.float32); h, l = a.shape[:2]; niv = []
    while True:
        niv.append(dxt5(a) if alfa else dxt_culoare(blocuri(a[..., :3])).tobytes())
        if min(a.shape[:2]) <= 4: break
        a = jum(a)
    d = struct.pack('<II', 9, 0x1106) + nume.encode().ljust(32, b'\0') + b'\0' * 32 + struct.pack('<I4sHH4B', (0x300 if alfa else 0x200) | 0x8000, b'DXT5' if alfa else b'DXT1', l, h, 16, len(niv), 4, 9 if alfa else 8)
    return ch(0x15, ch(1, d + b''.join(struct.pack('<I', len(x)) + x for x in niv)) + ch(3, b''))
E_ = np.load(IN + '/ext.npy'); I_ = np.load(IN + '/int.npy'); G_ = np.load(IN + '/sticla.npy').astype(np.float32); G_ = jum(jum(G_))
im = bpy.data.images.load(os.path.abspath(IN + '/placa.png')); im.scale(256, 64); pl = np.empty(256 * 64 * 4, np.float32); im.pixels.foreach_get(pl); pl = pl.reshape(64, 256, 4)[::-1] * 255
T = [textura('logan_ext', E_), textura('logan_int', I_), textura('logan_sticla', G_, True), textura('logan_placa', pl)]
open(OUT + '/copcarla.txd', 'wb').write(ch(0x16, ch(1, struct.pack('<HH', len(T), 2)) + b''.join(T) + ch(3, b'')))
print('dff', len(dff), 'txd', os.path.getsize(OUT + '/copcarla.txd'), 'cadre', len(FR), 'piese', len(AT))
