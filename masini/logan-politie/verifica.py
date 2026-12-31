"""Citeste copcarla.dff/.txd inapoi, le controleaza si le randeaza: blender -b -P verifica.py -- <folder joc> <iesire.png> <unghi> [vlo]"""
import bpy, sys, os, struct, math
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; NM = [f[:-4] for f in os.listdir(a[0]) if f.endswith('.dff')][0]; b = open(f'{a[0]}/{NM}.dff', 'rb').read(); U = lambda p, f: struct.unpack_from('<' + f, b, p); vlo = 'vlo' in a
def fii(p, q=None):
    e = p + 12 + U(p, 'III')[1]; q = q or p + 12; r = []
    while q < e: r.append((U(q, 'I')[0], q, U(q, 'III')[1])); q += 12 + r[-1][2]
    assert q == e, 'bucati care nu se inchid'; return r
top = fii(0); assert 12 + U(0, 'III')[1] == len(b); tip = lambda L, t: [x for x in L if x[0] == t]
fl = fii(tip(top, 0xE)[0][1]); n = U(fl[0][1] + 12, 'I')[0]; F = [U(fl[0][1] + 16 + 56 * i, '12fiI') for i in range(n)]; nm = [b[fii(x[1])[0][1] + 12:][:fii(x[1])[0][2]].decode() for x in fl[1:]]; assert len(nm) == n
def loc(i): return np.array(F[i][9:12]) + (loc(F[i][12]) if F[i][12] >= 0 else 0)
GE = []; tot = 0
for x in tip(fii(tip(top, 0x1A)[0][1]), 0xF):
    L = fii(x[1]); q = L[0][1] + 12; fg, nt, nv, _ = U(q, '4I'); uv = np.frombuffer(b, '<f4', nv * 2, q + 16).reshape(-1, 2); t = np.frombuffer(b, '<u2', nt * 4, q + 16 + nv * 8).reshape(-1, 4); o = q + 16 + nv * 8 + nt * 8 + 24; v = np.frombuffer(b, '<f4', nv * 3, o).reshape(-1, 3); nr = np.frombuffer(b, '<f4', nv * 3, o + nv * 12).reshape(-1, 3); assert o + nv * 24 == q + L[0][2]
    mt = []
    for m in tip(fii(tip(L, 8)[0][1]), 7): K = fii(m[1]); tx = tip(K, 6); mt.append((U(K[0][1] + 16, '4B'), b[fii(tx[0][1])[1][1] + 12:].split(b'\0')[0].decode() if tx else None)); [fii(y[1]) for y in tx]
    bm = tip(fii(tip(L, 3)[0][1]), 0x50E)[0]; assert U(bm[1] + 20, 'I')[0] == nt * 3; assert t[:, [0, 1, 3]].max() < nv and t[:, 2].max() < len(mt) and np.isfinite(v).all() and abs(np.linalg.norm(nr, axis=1) - 1).max() < .02
    f = t[:, [1, 0, 3]]; fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); print('  fete cu normala inversa', round(float(((fn * nr[f].mean(1)).sum(1) < -1e-7).mean()) * 100, 2), '%', nt); GE.append((v, nr, uv, f, t[:, 2], mt)); tot += nt
AT = [U(fii(x[1])[0][1] + 12, '2I') for x in tip(top, 0x14)]; print('cadre', n, 'geometrii', len(GE), 'fete', tot)
c = tip(fii(tip(top, 3)[-1][1]), 0x253F2FA)[0][1] + 12; assert b[c:c + 4] == b'COL3'; ns, nb, nf, _, _, _, o1, _, _, o2, o3, *_ = U(c + 72, '3H2BI6I'); fc = [U(c + 4 + o3 + 8 * i, '3H2B') for i in range(nf)]; assert max(max(x[:3]) for x in fc) < (o3 - o2) // 6; print('coliziune: sfere', ns, 'fete', nf, 'limite', [round(x, 2) for x in U(c + 32, '10f')])
# texturi
d = open(f'{a[0]}/{NM}.txd', 'rb').read(); p = 12 + 12 + 4; TX = {}
VOP = tuple(int(x) for x in os.environ.get('VOPSEA', '30,60,120').split(','))
while struct.unpack_from('<I', d, p)[0] == 0x15:
    q = p + 24; name = d[q + 8:q + 40].split(b'\0')[0].decode(); l, h = struct.unpack_from('<HH', d, q + 80); cc = d[q + 76:q + 80]; s = struct.unpack_from('<I', d, q + 88)[0]; k = np.frombuffer(d, np.uint8, s, q + 92); alfa = cc == b'DXT5'; k = k.reshape(-1, 16 if alfa else 8); C = k[:, -8:]
    c0, c1 = (C[:, i].astype(int) | C[:, i + 1].astype(int) << 8 for i in (0, 2)); dc = lambda c: np.stack([(c >> 11) / 31, (c >> 5 & 63) / 63, (c & 31) / 31], 1); A, B = dc(c0), dc(c1); four = (c0 > c1) | alfa; pal = np.stack([A, B, np.where(four[:, None], (2 * A + B) / 3, (A + B) / 2), np.where(four[:, None], (A + 2 * B) / 3, 0)], 1); bt = C[:, 4:].copy().view('<u4')[:, 0]; ix = (bt[:, None] >> (2 * np.arange(16))) & 3; px = np.ones((len(k), 16, 4), np.float32); px[..., :3] = pal[np.arange(len(k))[:, None], ix]
    if alfa:
        a0, a1 = k[:, 0].astype(float), k[:, 1].astype(float); w = np.zeros(len(k), np.uint64); [w.__ior__(k[:, 2 + i].astype(np.uint64) << np.uint64(8 * i)) for i in range(6)]; pa = np.stack([a0, a1] + [((7 - i) * a0 + i * a1) / 7 for i in range(1, 7)], 1); ia = np.stack([(w >> np.uint64(3 * i)) & np.uint64(7) for i in range(16)], 1).astype(int); px[..., 3] = pa[np.arange(len(k))[:, None], ia] / 255
    im = px.reshape(h // 4, l // 4, 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(h, l, 4); i = bpy.data.images.new(name, l, h, alpha=True); i.pixels.foreach_set(im[::-1].ravel().astype(np.float32)); i.pack(); TX[name] = i; print('textura', name, l, h, cc, 'niveluri', d[q + 85]); p += 12 + struct.unpack_from('<I', d, p + 4)[0]
sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
def mat(c, t):
    if tuple(c[:3]) == (60, 255, 0): c = VOP + (255,)
    m = bpy.data.materials.new('m'); m.use_nodes = True; e = m.node_tree.nodes['Principled BSDF']; e.inputs['Roughness'].default_value = .3; e.inputs['Base Color'].default_value = (*[(x / 255) ** 2.2 for x in c[:3]], 1)
    if t in TX: g = m.node_tree.nodes.new('ShaderNodeTexImage'); g.image = TX[t]; m.node_tree.links.new(g.outputs[0], e.inputs['Base Color']); 'sticla' in t and m.node_tree.links.new(g.outputs[1], e.inputs['Alpha'])
    if len(c) > 3 and c[3] < 255: e.inputs['Alpha'].default_value = c[3] / 255
    if t == 'carplate': e.inputs['Alpha'].default_value = 0
    return m
def pune(g, l, rz=0):
    v, nr, uv, f, mi, mt = g; me = bpy.data.meshes.new('x'); me.from_pydata(v.tolist(), [], f.tolist()); [me.materials.append(mat(*x)) for x in mt]; me.polygons.foreach_set('material_index', mi.astype(int)); me.polygons.foreach_set('use_smooth', [True] * len(f)); L = me.uv_layers.new(); L.data.foreach_set('uv', np.column_stack([uv[f.ravel(), 0], 1 - uv[f.ravel(), 1]]).ravel()); me.normals_split_custom_set_from_vertices(nr.tolist()); o = bpy.data.objects.new('x', me); o.location = l; o.rotation_euler[2] = rz; sc.collection.objects.link(o); return o
for fr, ge in AT:
    k = nm[fr]
    if k == 'wheel': [pune(GE[ge], loc(i) - (0, 0, float(os.environ.get('SUS', 0))), math.pi if loc(i)[0] < 0 else 0) for i in range(n) if nm[i].startswith('wheel_')]
    elif k.startswith('moving_rotor') != ('zbor' in a) and 'rotor' in k or k.endswith('_dam') or k.startswith('extra') or (k == 'chassis_vlo') != vlo and (vlo or k == 'chassis_vlo'): continue
    else:
        o = pune(GE[ge], loc(fr)); 
        if not vlo and k == 'door_rf_ok': o.rotation_euler[2] = math.radians(-50) if 'deschis' in a else 0
        if not vlo and k == 'boot_ok' and 'deschis' in a: o.rotation_euler[0] = math.radians(-50)
g = bpy.data.meshes.new('g'); jr = [loc(i)[2] for i in range(n) if nm[i] in ('wheel_rf_dummy', 'wheel_rb_dummy')][0]; rr = [np.abs(GE[g2][0][:, 2]).max() for f2, g2 in AT if nm[f2] == 'wheel']; SUS = float(os.environ.get('SUS', 0)); z = jr - SUS - rr[0] if rr else min(GE[g2][0][:, 2].min() for f2, g2 in AT if nm[f2] == 'chassis'); g.from_pydata([(-40, -40, z), (40, -40, z), (40, 40, z), (-40, 40, z)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('g', g)); g.materials.append(mat((90, 90, 92), None))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .75, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7; s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.2; so = bpy.data.objects.new('s', s); so.rotation_euler = (.75, .25, .6); sc.collection.objects.link(so)
DIST = float(os.environ.get("DIST", 7.4)); u = math.radians(float(a[2])); cm = bpy.data.cameras.new('c'); cm.lens = 50; co = bpy.data.objects.new('c', cm); sc.collection.objects.link(co); sc.camera = co; co.location = (DIST * math.sin(u), DIST * math.cos(u), 1.1 if DIST < 9 else 2.4); co.rotation_euler = (-co.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 640, 360; sc.render.filepath = os.path.abspath(a[1]); bpy.ops.render.render(write_still=True)
