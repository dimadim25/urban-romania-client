"""Citeste inapoi .dff + .txd, le verifica si face poze: blender -b -P proba.py -- <folder> <nume> <iesire.png> [meniu]
Fara "meniu": trei vederi, a doua si a treia in mers, ca sa se vada pielea pe oase."""
import bpy, sys, struct, math
import numpy as np
A = sys.argv[sys.argv.index('--') + 1:]; D, NM, OUT = A[:3]; meniu = len(A) > 3; b = open(f'{D}/{NM}.dff', 'rb').read(); U = lambda p, f: struct.unpack_from('<' + f, b, p)
def fii(p):
    e = p + 12 + U(p, 'I I'.replace(' ', ''))[1]; q = p + 12; r = []
    while q < e: t, s = U(q, '2I'); r.append((t, q + 12, s, q)); q += 12 + s
    assert q == e, 'bucati care nu se inchid'; return r
tip = lambda L, t: [x for x in L if x[0] == t]; cl = fii(0); assert 12 + U(4, 'I')[0] == len(b)
fl = fii(tip(cl, 0xE)[0][3]); n = U(fl[0][1], 'I')[0]; F = [U(fl[0][1] + 4 + 56 * i, '12fiI') for i in range(n)]; W = []; LC = []
for f in F: L = np.eye(4); L[:3, :3] = np.array(f[:9]).reshape(3, 3).T; L[:3, 3] = f[9:12]; LC.append(L); W.append(W[f[12]] @ L if f[12] >= 0 else L)
ids = []; ier = None
for x in fl[1:]:
    h = tip(fii(x[3]), 0x11E); ids.append(U(h[0][1], '3i')[1] if h else None)
    if h and U(h[0][1], '3i')[2]: k = U(h[0][1], '3i')[2]; ier = [U(h[0][1] + 20 + 12 * i, '3i') for i in range(k)]
assert [x[0] for x in ier] == ids[1:] and n == 33
ge = fii(tip(fii(tip(cl, 0x1A)[0][3]), 0xF)[0][3]); q = ge[0][1]; fg, nt, nv, _ = U(q, '4I'); q += 16; uv = np.frombuffer(b, '<f4', nv * 2, q).reshape(-1, 2); t = np.frombuffer(b, '<u2', nt * 4, q + nv * 8).reshape(-1, 4); q += nv * 8 + nt * 8 + 24
v = np.frombuffer(b, '<f4', nv * 3, q).reshape(-1, 3); nr = np.frombuffer(b, '<f4', nv * 3, q + nv * 12).reshape(-1, 3); assert q + nv * 24 == ge[0][1] + ge[0][2]; f = t[:, [1, 0, 3]]; assert f.max() < nv and np.isfinite(v).all() and abs(np.linalg.norm(nr, axis=1) - 1).max() < .01
fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); print('  fete cu normala inversa %.2f%%' % (100 * ((fn * nr[f].mean(1)).sum(1) < -1e-7).mean()))
TN = []
for m in tip(fii(tip(ge, 8)[0][3]), 7): x = fii(tip(fii(m[3]), 6)[0][3])[1]; TN.append(b[x[1]:x[1] + x[2]].split(b'\0')[0].decode())
sk = tip(fii(tip(ge, 3)[0][3]), 0x116)[0]; nb, nu, mx, _ = U(sk[1], '4B'); q = sk[1] + 4 + nu; bi = np.frombuffer(b, 'u1', nv * 4, q).reshape(-1, 4); w = np.frombuffer(b, '<f4', nv * 4, q + nv * 4).reshape(-1, 4); I = np.frombuffer(b, '<f4', nb * 16, q + nv * 20).reshape(-1, 4, 4).transpose(0, 2, 1)
assert sk[2] == 4 + nu + nv * 20 + nb * 64 + 12 and nb == 32 and bi.max() < 32 and abs(w.sum(1) - 1).max() < 1e-4
er = max(abs(W[i + 1] @ I[i] - np.eye(4)).max() for i in range(32)); assert er < 1e-3, er; print('  schelet bun, eroare', round(float(er), 6))
def poza_os(rot):
    X = []
    for i, f_ in enumerate(F):
        L = LC[i].copy(); r = rot.get(ids[i])
        if r: ax = 'z'; r, ax = r if isinstance(r, tuple) else (r, 'z'); c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); L[:3, :3] = L[:3, :3] @ np.array([(c, -s, 0), (s, c, 0), (0, 0, 1)] if ax == 'z' else [(c, 0, s), (0, 1, 0), (-s, 0, c)])
        X.append(X[f_[12]] @ L if f_[12] >= 0 else L)
    S = np.array([X[i + 1] @ I[i] for i in range(32)]); M = np.einsum('nk,nkij->nij', w, S[bi]); return np.einsum('nij,nj->ni', M[:, :3, :3], v) + M[:, :3, 3], np.einsum('nij,nj->ni', M[:, :3, :3], nr)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
# texturi
d = open(f'{D}/{NM}.txd', 'rb').read(); p = 28; TX = {}
while struct.unpack_from('<I', d, p)[0] == 0x15:
    q = p + 24; nume = d[q + 8:q + 40].split(b'\0')[0].decode(); l, h = struct.unpack_from('<HH', d, q + 80); alfa = d[q + 76:q + 80] == b'DXT5'; s = struct.unpack_from('<I', d, q + 88)[0]; k = np.frombuffer(d, np.uint8, s, q + 92).reshape(-1, 16 if alfa else 8); K = k[:, 8:] if alfa else k
    c0, c1 = (K[:, i].astype(int) | K[:, i + 1].astype(int) << 8 for i in (0, 2)); dc = lambda c: np.stack([(c >> 11) / 31, (c >> 5 & 63) / 63, (c & 31) / 31], 1); a, e = dc(c0), dc(c1); pal = np.stack([a, e, (2 * a + e) / 3, (a + 2 * e) / 3], 1); bits = K[:, 4:].copy().view('<u4')[:, 0]; ix = (bits[:, None] >> (2 * np.arange(16)).astype(np.uint32)) & 3; px = np.ones((len(K), 16, 4)); px[..., :3] = np.take_along_axis(pal, ix[..., None].astype(int), 1)
    if alfa:
        a0, a1 = k[:, 0] / 255., k[:, 1] / 255.; w6 = sum(k[:, 2 + i].astype(np.uint64) << np.uint64(8 * i) for i in range(6)); pa = np.stack([a0, a1] + [((7 - i) * a0 + i * a1) / 7 for i in range(1, 7)], 1); ia = ((w6[:, None] >> (3 * np.arange(16)).astype(np.uint64)) & np.uint64(7)).astype(int); px[..., 3] = np.take_along_axis(pa, ia, 1)
    px = px.reshape(h // 4, l // 4, 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(h, l, 4); im = bpy.data.images.new(nume, l, h, alpha=True); im.pixels.foreach_set(px[::-1].astype(np.float32).ravel()); im.pack(); TX[nume] = im; p += 12 + struct.unpack_from('<I', d, p + 4)[0]
assert set(TN) == set(TX)
MT = []
for x in TN:
    m = bpy.data.materials.new(x); m.use_nodes = True; N = m.node_tree; i = N.nodes.new('ShaderNodeTexImage'); i.image = TX[x]; s = N.nodes['Principled BSDF']; N.links.new(i.outputs[0], s.inputs['Base Color']); N.links.new(i.outputs[1], s.inputs['Alpha']); s.inputs['Roughness'].default_value = .85; s.inputs['Specular IOR Level'].default_value = .15; MT.append(m)
def adauga(rot, x, unghi):
    P, Nn = poza_os(rot); c, s = math.cos(unghi), math.sin(unghi); Z = lambda Q: np.column_stack([-Q[:, 2] * c - Q[:, 1] * s, -Q[:, 2] * s + Q[:, 1] * c, Q[:, 0]])     # fata spre +y, sus z
    m = bpy.data.meshes.new('o'); P = Z(P) + (x, 0, 0); m.from_pydata(P.tolist(), [], f.tolist()); [m.materials.append(q) for q in MT]; m.polygons.foreach_set('material_index', t[:, 2].astype(np.int32)); u = m.uv_layers.new(); u.data.foreach_set('uv', (uv[f.ravel()] * (1, -1) + (0, 1)).astype(np.float32).ravel()); m.polygons.foreach_set('use_smooth', [True] * nt); o = bpy.data.objects.new('o', m); sc.collection.objects.link(o)
MERS = {41: 28, 42: -18, 51: -22, 52: -38, 32: -30, 22: 28, 33: -25, 23: -35}
STA = {32: (34, 'y'), 22: (-34, 'y'), 33: -14, 23: -14}
if meniu: adauga(STA, 0, 0); L_, H_, ORT, XC = 276, 500, 2.02, 0
else: adauga({}, -1.35, 0); adauga(MERS, 0, math.radians(35)); adauga(MERS, 1.35, math.radians(90)); adauga({}, 2.6, math.pi); L_, H_, ORT, XC = 1100, 520, 5.2, .6
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = ORT; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); co.location = (XC, 6, -.08); co.rotation_euler = (math.pi / 2, 0, math.pi); sc.camera = co
for r_, e in (((-.9, 0, 2.6), 3.2), ((-1.1, 0, -2.4), 1.2)): s = bpy.data.lights.new('s', 'SUN'); s.energy = e; s.angle = .3; so = bpy.data.objects.new('s', s); so.rotation_euler = r_; sc.collection.objects.link(so)
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[1].default_value = .9; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 16; sc.render.film_transparent = meniu; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = L_, H_; sc.render.filepath = OUT; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print('POZA', OUT)
