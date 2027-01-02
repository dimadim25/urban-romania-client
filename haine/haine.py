"""Personajele Microsoft Rocketbox (MIT, licente/haine.txt) -> .dff + .txd pentru San Andreas, cu scheletul jocului.
blender -b -P haine.py -- <folder avatar> <nume model> <folder iesire>
Pielea fiecarui os se muta de pe osul original pe osul jocului: rotatia din pozitia de baza GTA, lungimea picioarelor si a bratelor din GTA
(altfel talpile nu ajung la pamant in animatii), trunchiul putin scurtat. Capul si trunchiul pastreaza forma."""
import bpy, sys, os, glob, struct, re
import numpy as np
sys.dont_write_bytecode = True; AICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AICI, AICI + '/../masini']
import comun, schelet
from comun import ch
SRC, NUME, OUT = sys.argv[sys.argv.index('--') + 1:][:3]
TRUNCHI, SOLD = .85, .102
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=[f for f in glob.glob(SRC + '/*.fbx') if 'facial' not in f][0])
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); ob = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
C = np.array([(0, 0, 1), (0, -1, 0), (1, 0, 0)], float)            # sus = x, in fata = y, stanga = z
RB = {}                                                           # os original: pozitie, rotatie
for b in arm.data.bones:
    M = np.array(arm.matrix_world @ b.matrix_local); R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0); RB[b.name.replace('Bip01 ', '')] = (M[:3, 3], R, b.parent.name.replace('Bip01 ', '') if b.parent else None)
# scheletul GTA in pozitia de baza
IDX = {n.strip().replace('Bip01 ', ''): i for i, (n, *_) in enumerate(schelet.OASE)}; W = []
for i, (_, _, p, _) in enumerate(schelet.OASE):
    L = np.eye(4); L[:3, :3] = np.array(schelet.ROT[i]).reshape(3, 3).T; L[:3, 3] = schelet.POZ[i]; W.append(W[p] @ L if p >= 0 else L)
W = np.array(W); REF = W.copy(); lung = lambda i: np.linalg.norm(schelet.POZ[i])
HR = {}                                                           # os original -> (os GTA, parte liniara, pozitie veche, pozitie noua)
def pune(b, g, lin, pn): HR[b] = (IDX[g], lin, RB[b][0], np.asarray(pn, float))
def prin(b, p): _, lin, a, n = HR[b]; return lin @ (p - a) + n
DT = np.diag([TRUNCHI, 1, 1]) @ C; rg = lambda g: REF[IDX[g]][:3, :3]
pune('Pelvis', 'Pelvis', DT, (0, 0, 0))
for b, g in (('Spine', 'Spine'), ('Spine1', 'Spine1'), ('Spine2', 'Spine1')): pune(b, g, DT, prin('Pelvis', RB[b][0]))
pune('Neck', 'Neck', C, prin('Spine2', RB['Neck'][0])); pune('Head', 'Head', C, prin('Neck', RB['Head'][0]))
def membru(lat, b, g, copil=None, gc=None, pn=None):
    s = lung(IDX[f'{lat} {gc}']) / np.linalg.norm(RB[f'{lat} {copil}'][0] - RB[f'{lat} {b}'][0]) if copil else 1
    pune(f'{lat} {b}', f'{lat} {g}', rg(f'{lat} {g}') @ np.diag([s, 1, 1]) @ RB[f'{lat} {b}'][1].T, pn)
for l, sg in (('L', 1), ('R', -1)):
    P = lambda b: RB[f'{l} {b}'][0]; X = lambda de, b: prin(f'{l} {de}', P(b))
    pune(f'{l} Clavicle', f'{l} Clavicle', C, prin('Spine2', P('Clavicle')))
    membru(l, 'UpperArm', 'UpperArm', 'Forearm', 'ForeArm', X('Clavicle', 'UpperArm')); membru(l, 'Forearm', 'ForeArm', 'Hand', 'Hand', X('UpperArm', 'Forearm')); membru(l, 'Hand', 'Hand', pn=X('Forearm', 'Hand'))
    for k in range(5):
        if f'{l} Finger{k}' not in RB: continue
        if k == 0: pune(f'{l} Finger0', f'{l} Hand', HR[f'{l} Hand'][1], X('Hand', 'Finger0')); ant = 'Finger0'
        else:
            membru(l, f'Finger{k}', 'Finger', pn=X('Hand', f'Finger{k}'))
            if f'{l} Finger{k}1' in RB: membru(l, f'Finger{k}1', 'Finger01', pn=X(f'Finger{k}', f'Finger{k}1'))
        for q in ('1', '2') if k == 0 else ('2',):
            b, par = f'Finger{k}{q}', f'Finger{k}' + ('1' if q == '2' else '')
            if f'{l} {b}' in RB: HR[f'{l} {b}'] = (HR[f'{l} {par}'][0], HR[f'{l} {par}'][1], P(b), X(par, b))
    h = prin('Pelvis', P('Thigh')); membru(l, 'Thigh', 'Thigh', 'Calf', 'Calf', (h[0], h[1], sg * SOLD)); membru(l, 'Calf', 'Calf', 'Foot', 'Foot', X('Thigh', 'Calf')); membru(l, 'Foot', 'Foot', pn=X('Calf', 'Foot')); membru(l, 'Toe0', 'Toe0', pn=X('Foot', 'Toe0'))
def harta(b):                                                     # oasele fetei si altele: dupa primul parinte cunoscut
    while b and b not in HR: b = RB[b][2] if b in RB else None
    return HR[b or 'Pelvis']
# scheletul iese din pozitiile noi; oasele fara piele raman la distanta lor fata de parinte
NOU = {'Spine1': 'Spine1', 'Neck': 'Neck', 'Head': 'Head'}
for l in 'LR':
    for g, b in (('Clavicle', 'Clavicle'), ('UpperArm', 'UpperArm'), ('ForeArm', 'Forearm'), ('Hand', 'Hand'), ('Finger', 'Finger2'), ('Finger01', 'Finger21'), ('Thigh', 'Thigh'), ('Calf', 'Calf'), ('Foot', 'Foot'), ('Toe0', 'Toe0')):
        b = f'{l} {b}'; NOU[f'{l} {g}'] = b if b in HR else b.replace('Finger2', 'Finger1')
LOC = []
for i, (n, _, p, _) in enumerate(schelet.OASE):
    k = n.strip().replace('Bip01 ', ''); T = REF[i].copy(); T[:3, 3] = HR[NOU[k]][3] if k in NOU else (W[p] @ np.append(schelet.POZ[i], 1))[:3] if p >= 0 else 0; W[i] = T; LOC.append(np.linalg.inv(W[p]) @ T if p >= 0 else T)
# ---- pielea
me = ob.data; me.calc_loop_triangles(); MW = np.array(ob.matrix_world); nt = len(me.loop_triangles); nvo = len(me.vertices)
V = np.empty(nvo * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ MW[:3, :3].T + MW[:3, 3]
NL = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', NL); NL = NL.reshape(-1, 3) @ (MW[:3, :3] / np.linalg.norm(MW[:3, :3], axis=0)).T
UV = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', UV); UV = UV.reshape(-1, 2)
VI = np.empty(nt * 3, int); me.loop_triangles.foreach_get('vertices', VI); LI = np.empty(nt * 3, int); me.loop_triangles.foreach_get('loops', LI); MI = np.empty(nt, int); me.loop_triangles.foreach_get('material_index', MI)
ramane = np.array([not m or 'pistol' not in m.name.lower() for m in me.materials])[MI]; VI, LI, MI, nt = VI[np.repeat(ramane, 3)], LI[np.repeat(ramane, 3)], MI[ramane], int(ramane.sum())      # fara pistolul de la sold
if os.environ.get('FARA_SAPCA'):                                  # sapca: materialul ei sau piesele separate din josul texturii capului (ochii si gura raman)
    u_ = (UV[LI] * (1, -1) + (0, 1)).reshape(-1, 3, 2); cap_ = np.array([bool(m) and 'head' in m.name.lower() for m in me.materials])[MI]; P_ = np.arange(nvo); T_ = VI.reshape(-1, 3)
    _, lip = np.unique(np.round(V, 5), axis=0, return_inverse=True); T_ = lip.ravel()[T_]
    while True:
        m_ = np.minimum.reduce(P_[T_], axis=1); Q_ = P_.copy(); [np.minimum.at(Q_, T_[:, j], m_) for j in range(3)]; Q_ = Q_[Q_]
        if (Q_ == P_).all(): break
        P_ = Q_
    gr_ = P_[T_[:, 0]]; jos_ = np.array([bool(m) and 'hat' in m.name.lower() for m in me.materials])[MI]
    for g_ in np.unique(gr_[cap_]):
        k_ = (gr_ == g_) & cap_; a_, c_ = u_[k_].reshape(-1, 2).min(0), u_[k_].reshape(-1, 2).max(0); scos = a_[1] > .57 and a_[0] > .10 and not (c_[0] < .36 and a_[1] > .84) and not (c_[0] < .2 and a_[1] > .7); jos_ |= k_ & scos; print('  piesa cap', int(k_.sum()), a_.round(2), c_.round(2), 'scos' if scos else '')
    VI, LI, MI, nt = VI[np.repeat(~jos_, 3)], LI[np.repeat(~jos_, 3)], MI[~jos_], int((~jos_).sum())
GR = [harta(g.name.replace('Bip01 ', '')) for g in ob.vertex_groups]; VN = np.zeros((nvo, 3)); NM = np.zeros((nvo, 3, 3)); PO = np.zeros((nvo, 32))
for v in me.vertices:
    G = [(e.group, e.weight) for e in v.groups if e.weight > 1e-4] or [(next(i for i, g in enumerate(ob.vertex_groups) if g.name.endswith('Pelvis')), 1.)]; t = sum(w for _, w in G)
    for g, w in G: k, lin, a, n = GR[g]; w /= t; VN[v.index] += w * (lin @ (V[v.index] - a) + n); NM[v.index] += w * np.linalg.inv(lin).T; PO[v.index, k] += w
# cusaturile: varfurile dublate din acelasi loc primesc aceeasi pozitie si aceleasi oase, altfel raman gauri
from mathutils.kdtree import KDTree
mu = {}
for p_ in me.polygons:
    for q_ in p_.edge_keys: mu[q_] = mu.get(q_, 0) + 1
marg = sorted({x for q_, k_ in mu.items() if k_ == 1 for x in q_}); kd = KDTree(len(marg)); [kd.insert(V[x], x) for x in marg]; kd.balance(); tata = {x: x for x in marg}
def rad(x):
    while tata[x] != x: x = tata[x]
    return x
for x in marg:
    for _, y, _ in kd.find_range(V[x], .0006): tata[rad(y)] = rad(x)
gru = {}
for x in marg: gru.setdefault(rad(x), []).append(x)
for g_ in gru.values():
    if len(g_) > 1: VN[g_] = VN[g_].mean(0); PO[g_] = PO[g_].mean(0); NM[g_] = NM[g_].mean(0)
top = np.argsort(-PO, 1)[:, :4]; pw = np.take_along_axis(PO, top, 1); pw[pw < .01] = 0; pw /= pw.sum(1, keepdims=True); top[pw == 0] = 0
N = np.einsum('nij,nj->ni', NM[VI], NL[LI]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
fa = np.cross(VN[VI[1::3]] - VN[VI[::3]], VN[VI[2::3]] - VN[VI[::3]]); fa = np.repeat(fa / (np.linalg.norm(fa, axis=1, keepdims=True) + 1e-12), 3, 0); rau = ~(np.linalg.norm(N, axis=1) > .5); N[rau] = fa[rau]; N[np.linalg.norm(N, axis=1) < .5] = (1, 0, 0)
talpa = np.percentile(VN[:, 0], .05); dz = -1.038 - talpa                # talpa la inaltimea celei din joc
print('  talpa', round(talpa, 3), 'crestet', round(VN[:, 0].max(), 3), 'fete', nt)
# ---- texturi si materiale: corp, cap, apoi ce are transparenta (par, gene)
def poza(im, lat):
    a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], -1)[::-1] * 255
    while a.shape[0] > lat: a = comun.jum(a)
    return a
TGA = {os.path.basename(f).lower(): f for f in glob.glob(SRC + '/*_color*.tga')}; MAT, TX, ordine = [], [], []
for i, m in enumerate(me.materials):
    if not (MI == i).any(): ordine.append(None); continue
    k = m.name.lower().split('.')[0]; f = TGA.get(k + '_color.tga') or next((TGA[t] for t in TGA if k.split('_', 1)[-1] in t), None); assert f, ('fara textura', m.name, list(TGA))
    al = 'opacity' in k; f = SRC + '/corp.png' if 'body' in k and os.path.exists(SRC + '/corp.png') else f; alt = f'{SRC}/alt_{k.split("_", 1)[-1]}.png'; f = alt if os.path.exists(alt) else f; a = poza(bpy.data.images.load(f), 1024 if 'body' in k else 512); al = al and a.shape[2] == 4; ordine.append((al, i, f'{NUME}_{len(TX)}'[:31], a)); TX.append(1)
mats = sorted((x for x in ordine if x), key=lambda x: (x[0], x[1])); NM_ = {x[1]: j for j, x in enumerate(mats)}
tx = [comun.textura(x[2], x[3], x[0]) for x in mats]; comun.scrie_txd(f'{OUT}/{NUME}.txd', tx)
# ---- varfuri unice
A = np.column_stack([VI, np.round(N, 3), np.round(UV[LI], 5)]); A, inv = np.unique(A, axis=0, return_inverse=True); F = inv.reshape(-1, 3); vi = A[:, 0].astype(int); P = VN[vi] + (dz, 0, 0) * (1 - np.clip((VN[vi, :1] + .9) / .2, 0, 1)); n = A[:, 1:4]; n = n / np.linalg.norm(n, axis=1, keepdims=True); uv = A[:, 4:6] * (1, -1) + (0, 1); M_ = np.array([NM_[m] for m in MI])
ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, M_ = F[ok], M_[ok]; o = np.argsort(M_, kind='stable'); F, M_ = F[o], M_[o]; nv = len(P); assert nv < 30000
c = (P.min(0) + P.max(0)) / 2; r = np.linalg.norm(P - c, axis=1).max()
g = struct.pack('<4I', 0x10036, len(F), nv, 1) + uv.astype('<f4').tobytes() + np.column_stack([F[:, 1], F[:, 0], M_, F[:, 2]]).astype('<u2').tobytes() + struct.pack('<4f2I', *c, r, 1, 1) + P.astype('<f4').tobytes() + n.astype('<f4').tobytes()
def mat(t): return ch(7, ch(1, struct.pack('<I4BIIfff', 0, 255, 255, 255, 255, 0, 1, 1., 0., 1.)) + comun.tex(t) + ch(3, b''))
ml = ch(8, ch(1, struct.pack('<I', len(mats)) + b'\xff' * 4 * len(mats)) + b''.join(mat(x[2]) for x in mats)); bm = struct.pack('<3I', 0, len(mats), 3 * len(F))
for j in range(len(mats)): q = F[M_ == j]; bm += struct.pack('<2I', q.size, j) + q.astype('<u4').tobytes()
fol = sorted({int(b) for b in top[pw > 0]}); sk = struct.pack('<4B', 32, len(fol), int((pw > 0).sum(1).max()), 0) + bytes(fol) + top[vi].astype('u1').tobytes() + pw[vi].astype('<f4').tobytes()
for i in range(32): I = np.linalg.inv(W[i]).T.astype('<f4'); I[:, 3] = (0, 0, 0, 1) if i else (0, 0, 0, 1); sk += I.tobytes()
geo = ch(0xF, ch(1, g) + ml + ch(3, ch(0x50E, bm) + ch(0x116, sk + struct.pack('<3I', 0, 0, 0))))
fr = [(np.eye(4), -1, 0x20003)] + [(LOC[i], schelet.OASE[i][2] + 1, 3) for i in range(32)]
fl = struct.pack('<I', 33) + b''.join(struct.pack('<12fiI', *L[:3, 0], *L[:3, 1], *L[:3, 2], *L[:3, 3], p, f) for L, p, f in fr); ex = ch(3, b'')
for i, (nume, id_, _, _) in enumerate(schelet.OASE):
    h = struct.pack('<3i', 256, id_, 32 if i == 0 else 0)
    if i == 0: h += struct.pack('<2i', 0, 36) + b''.join(struct.pack('<3i', x[1], j, x[3]) for j, x in enumerate(schelet.OASE))
    ex += ch(3, ch(0x11E, h) + ch(0x253F2FE, nume.encode()))
at = ch(0x14, ch(1, struct.pack('<4I', 0, 0, 5, 0)) + ch(3, ch(0x1F, struct.pack('<2I', 0x116, 1))))
d = ch(0x10, ch(1, struct.pack('<3I', 1, 0, 0)) + ch(0xE, ch(1, fl) + ex) + ch(0x1A, ch(1, struct.pack('<I', 1)) + geo) + at + ch(3, b'')); open(f'{OUT}/{NUME}.dff', 'wb').write(d)
print('GATA', NUME, 'varfuri', nv, 'fete', len(F), 'dff', len(d) // 1024, 'KB txd', os.path.getsize(f'{OUT}/{NUME}.txd') // 1024, 'KB inaltime', round(P[:, 0].max() - P[:, 0].min(), 2))
