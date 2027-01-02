"""Ghiozdanele (autorii in licente/haine.txt) -> .dff + .txd, asezate direct pe osul spatelui: sus = x, in fata = y, stanga = z.
blender -b -P ghiozdan.py -- <care> <folder sursa> <folder iesire> <folder corp> <nume corp> [poza.png]
Corpul este un personaj facut de haine.py: dupa el se afla unde este spatele si cat de lungi trebuie sa fie bretelele."""
import bpy, sys, os, struct, math
import numpy as np
sys.dont_write_bytecode = True; AICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AICI, AICI + '/../masini']
import comun
from comun import ch
A = sys.argv[sys.argv.index('--') + 1:]; CARE, SRC, OUT, CD, CN = A[:5]; POZA = A[5] if len(A) > 5 else None
# model, textura din joc, inaltimea, directia purtatorului, unde ajunge varful (fata de sold), luminare, bretele (cat raman in fata de spate), fete
CFG = {'oras': dict(dff='gun_para', txd='gun_para', inalt=.47, spre='-x', varf=.545, lumina=1.1, spate=-.085, fete=None, inclin=.17, lat=.105, croite=True),
       'explorator': dict(dff='para_pack', txd='parapakX', inalt=.50, spre='-x', varf=.565, lumina=1.25, spate=-76, fete=None),
       'munte': dict(dff='briefcase', txd='breifcase', inalt=.66, spre='+y', varf=.64, lumina=1.5, spate=9, fete=.5, larg=.9)}
K = CFG[CARE]
# ---- corpul
b = open(f'{CD}/{CN}.dff', 'rb').read(); U = lambda p, f: struct.unpack_from('<' + f, b, p)
def fii(p):
    e = p + 12 + U(p, '2I')[1]; q = p + 12; r = []
    while q < e: t, s = U(q, '2I'); r.append((t, q + 12, s, q)); q += 12 + s
    return r
tip = lambda L, t: [x for x in L if x[0] == t]; cl = fii(0); fl = fii(tip(cl, 0xE)[0][3])[0][1]; W = []
for i in range(5): f = U(fl + 4 + 56 * i, '12fiI'); L = np.eye(4); L[:3, :3] = np.array(f[:9]).reshape(3, 3).T; L[:3, 3] = f[9:12]; W.append(W[f[12]] @ L if f[12] >= 0 else L)
OS = W[4]                                                           # Spine1 = osul 1 din SA-MP
q = fii(tip(fii(tip(cl, 0x1A)[0][3]), 0xF)[0][3])[0][1]; _, nt, nv, _ = U(q, '4I'); tc = np.frombuffer(b, '<u2', nt * 4, q + 16 + nv * 8).reshape(-1, 4); CV = np.frombuffer(b, '<f4', nv * 3, q + 16 + nv * 8 + nt * 8 + 24).reshape(-1, 3); CF = tc[:, [1, 0, 3]]
tr = CV[(CV[:, 0] > .12) & (CV[:, 0] < .46) & (abs(CV[:, 2]) < .13)]; SPATE, PIEPT = np.percentile(tr[:, 1], 2), np.percentile(tr[:, 1], 99)
um = CV[(abs(abs(CV[:, 2]) - .10) < .025) & (CV[:, 0] > .3) & (CV[:, 0] < .6)]; UMAR = um[:, 0].max(); print('  spate', SPATE.round(3), 'piept', PIEPT.round(3), 'umar', UMAR.round(3))
# ---- ghiozdanul
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SRC + '/scene.gltf'); B = []; dg = lambda: bpy.context.evaluated_depsgraph_get()
AX = {'-x': np.array([(0, 0, 1), (-1, 0, 0), (0, -1, 0)], float), '+y': np.array([(0, 0, 1), (0, 1, 0), (-1, 0, 0)], float)}[K['spre']]
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    if K['fete'] and len(o.data.polygons) > 3000: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = K['fete']
    e = o.evaluated_get(dg()); me = e.to_mesh(); me.calc_loop_triangles(); M = np.array(o.matrix_world); V = np.array([v.co for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]; NM = np.linalg.inv(M[:3, :3]).T
    T = np.array([t.vertices for t in me.loop_triangles]); LI = np.array([t.loops for t in me.loop_triangles]); N = np.array([l.vector for l in me.corner_normals]) @ NM.T; UV = np.array([u.uv for u in me.uv_layers[0].data])
    mt = o.data.materials[0]; B.append((V[T.ravel()], N[LI.ravel()], UV[LI.ravel()], mt)); e.to_mesh_clear()
V = np.vstack([x[0] for x in B]) @ AX.T; N = np.vstack([x[1] for x in B]) @ AX.T; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; UV = np.vstack([x[2] for x in B]) * (1, -1) + (0, 1); MTS = []; MI = []
for x in B:
    if x[3] not in MTS: MTS.append(x[3])
    MI += [MTS.index(x[3])] * (len(x[0]) // 3)
MI = np.array(MI); sp = K['spate'] if K['spre'] == '+y' else -K['spate']; k = K['inalt'] / (V[:, 0].max() - V[:, 0].min()); c = (V[:, 2].max() + V[:, 2].min()) / 2
V = (V - (V[:, 0].max(), sp, c)) * k; V[:, 0] += K['varf']                    # y = 0 este spatele ghiozdanului
V[:, 1] -= K.get('inclin', 0) * (V[:, 0] - K['varf'] + .8 * K['inalt'])
br = (abs(V[:, 2]) < K.get('lat', 9)) & (V[:, 1] > .014) & (V[:, 0] < K['varf'] - K.get('inclin', 0) * .25); ad = V[:, 1].max(); s = (PIEPT - SPATE + .022) / ad; print('  cat iese corpul ghiozdanului', V[abs(V[:, 2]) > .1, 1].max().round(3)); print('  bretele adanci', round(ad, 3), 'intinse de', round(s, 2), 'ori'); jos = V[:, 0].min()
if K.get('croite'):                                                # bretelele scanate ies; in loc, benzi croite dupa corp
    tai = br.reshape(-1, 3).any(1); q_ = np.repeat(~tai, 3); V, N, UV, MI = V[q_], N[q_], UV[q_], MI[~tai]; br = np.zeros(len(V), bool)
V[br, 1] *= 1 + (s - 1) * np.clip(V[br, 1] / .04, 0, 1)
V[br, 2] *= 1 + (K.get('larg', 1) - 1) * np.clip(V[br, 1] / .05, 0, 1)
# partea de sus a bretelelor trece peste umar
sus = br & (V[:, 0] > K['varf'] - .5 * K['inalt']); mx = V[sus, 0].max() if sus.any() else 0; V[sus, 0] += np.clip(UMAR + .012 - mx, 0, .09) * np.clip((V[sus, 0] - (K['varf'] - .5 * K['inalt'])) / .15, 0, 1)
V[:, 1] += SPATE - .004; F = np.arange(len(V)).reshape(-1, 3); fb = br.reshape(-1, 3).any(1)
V2, N2, U2 = [V], [N], [UV]; F = [F, np.arange(len(V), len(V) + 3 * fb.sum()).reshape(-1, 3)[:, ::-1]]; x = np.repeat(fb, 3); V = np.vstack([V, V[x]]); N = np.vstack([N, -N[x]]); UV = np.vstack([UV, UV[x]]); MI = np.r_[MI, MI[fb]]; F = np.vstack(F)   # bretelele se vad din ambele parti
fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); print('  fete intoarse %.1f%%' % (100 * ((fn * N[F].mean(1)).sum(1) < 0).mean()))
if K.get('croite'):
    def fata(x, z): q = CV[(abs(CV[:, 0] - x) < .03) & (abs(abs(CV[:, 2]) - z) < .025) & (abs(CV[:, 1]) < .2)]; return q[:, 1].max()
    def varf_(y, z): q = CV[(abs(CV[:, 1] - y) < .03) & (abs(abs(CV[:, 2]) - z) < .025) & (CV[:, 0] < .535) & (CV[:, 0] > .3)]; return q[:, 0].max()
    for sg in (1, -1):
        C_ = [(K['varf'] - .07, SPATE - .012, .075)] + [(varf_(y, .088) + .010, y, .088) for y in (-.07, -.03, .01, .045)] + [(x, fata(x, z) + .010, z) for x, z in ((.46, .092), (.41, .097), (.36, .102), (.30, .110), (.25, .120))] + [(.20, .06, .172), (.16, -.03, .180), (.13, SPATE - .012, .125)]
        C_ = np.array(C_); t = np.linspace(0, len(C_) - 1, 40); i = np.minimum(t.astype(int), len(C_) - 2); u = (t - i)[:, None]; g_ = lambda k_: C_[np.clip(i + k_, 0, len(C_) - 1)]
        H = .5 * (2 * g_(0) + (g_(1) - g_(-1)) * u + (2 * g_(-1) - 5 * g_(0) + 4 * g_(1) - g_(2)) * u ** 2 + (3 * g_(0) - g_(-1) - 3 * g_(1) + g_(2)) * u ** 3); H[:, 2] *= sg
        la = np.where(t < 8.5, .026, .013)[:, None]; tg = np.gradient(H, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); af = H - np.array([.33, 0, 0]) * 1.0; af[:, 2] *= .6; af -= (af * tg).sum(1, keepdims=True) * tg; af /= np.linalg.norm(af, axis=1, keepdims=True); lt = np.cross(tg, af)
        IN = [H - lt * la, H - lt * la * .8 + af * .009, H + lt * la * .8 + af * .009, H + lt * la]; fe = []; no = []
        for a_ in range(3):
            for b_ in range(39): q1, q2, q3, q4 = IN[a_][b_], IN[a_ + 1][b_], IN[a_ + 1][b_ + 1], IN[a_][b_ + 1]; nn = [(af[b_] + lt[b_] * (a_ - 1) * .9), (af[b_ + 1] + lt[b_ + 1] * (a_ - 1) * .9)]; T_ = [(q1, q2, q3), (q1, q3, q4)]; M_ = [(nn[0], nn[0], nn[1]), (nn[0], nn[1], nn[1])]; [(fe.append(x_ if np.dot(np.cross(x_[1] - x_[0], x_[2] - x_[0]), af[b_]) > 0 else x_[::-1]), no.append(y_ if np.dot(np.cross(x_[1] - x_[0], x_[2] - x_[0]), af[b_]) > 0 else y_[::-1])) for x_, y_ in zip(T_, M_)]
        fe = np.array(fe).reshape(-1, 3); no = np.array(no).reshape(-1, 3); no /= np.linalg.norm(no, axis=1, keepdims=True); F = np.vstack([F, np.arange(len(V), len(V) + len(fe)).reshape(-1, 3)]); V = np.vstack([V, fe]); N = np.vstack([N, no]); UV = np.vstack([UV, np.zeros((len(fe), 2))]); MI = np.r_[MI, [len(MTS)] * (len(fe) // 3)]
I = np.linalg.inv(OS); P = V @ I[:3, :3].T + I[:3, 3]; Nn = N @ I[:3, :3].T            # in spatiul osului
MAT = {}; TX = []; IM = {}
for j, m in enumerate(MTS):
    im = next(n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' or 'aseColor' in n.image.name for l in n.outputs[0].links) or n.type == 'TEX_IMAGE' and 'aseColor' in n.image.name)
    a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], -1)[::-1, :, :3] * 255
    while a.shape[0] > 512: a = comun.jum(a)
    a = np.clip(a * K['lumina'], 0, 255); n = f'gz_{CARE}{j}'; MAT[f'm{j}'] = ((255, 255, 255, 255), n, 0, 0); TX.append(comun.textura(n, a)); IM[j] = a
NM_ = len(MTS) + (1 if K.get('croite') else 0)
if K.get('croite'): j = len(MTS); a = np.full((16, 16, 3), 0, np.float32) + (46, 48, 54); a[::2, ::2] += 8; IM[j] = a; n = f'gz_{CARE}{j}'; MAT[f'm{j}'] = ((255, 255, 255, 255), n, 0, 0); TX.append(comun.textura(n, a))      # cu textura: culoarea pusa de server doar o coloreaza
mo = comun.Model(K['dff'], MAT); r = mo.cadru(K['dff'], -1); mo.pune(r, [dict(v=P[F[MI == j]].reshape(-1, 3), n=Nn[F[MI == j]].reshape(-1, 3), uv=UV[F[MI == j]].reshape(-1, 2), f=np.arange(3 * (MI == j).sum()).reshape(-1, 3), m=f'm{j}') for j in range(NM_)])
d = ch(0x10, ch(1, struct.pack('<3I', 1, 0, 0)) + ch(0xE, ch(1, struct.pack('<I', 1) + struct.pack('<12fiI', 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, -1, 0x20003)) + ch(3, ch(0x253F2FE, K['dff'].encode()))) + ch(0x1A, ch(1, struct.pack('<I', 1)) + mo.GE[0]) + ch(0x14, ch(1, struct.pack('<4I', 0, 0, 5, 0)) + ch(3, b'')) + ch(3, b''))
open(f'{OUT}/{K["dff"]}.dff', 'wb').write(d); comun.scrie_txd(f'{OUT}/{K["txd"]}.txd', TX); print('GATA', CARE, 'fete', mo.fete, len(d) // 1024, 'KB', os.path.getsize(f'{OUT}/{K["txd"]}.txd') // 1024, 'KB')
# ---- poze
if POZA:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; CUL = [tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) for h in (os.environ.get('CULORI') or 'ffffff').split(',')]
    Z = lambda Q: np.column_stack([-Q[:, 2], Q[:, 1], Q[:, 0]])                                    # fata spre +y, sus z
    def obiect(V, F, uv=None, mi=None, mats=(), rot=0, x=0):
        m = bpy.data.meshes.new('o'); p = Z(V); c, s = math.cos(rot), math.sin(rot); p = np.column_stack([p[:, 0] * c - p[:, 1] * s + x, p[:, 0] * s + p[:, 1] * c, p[:, 2]]); m.from_pydata(p.tolist(), [], F.tolist()); [m.materials.append(q) for q in mats]
        if uv is not None: u = m.uv_layers.new(); u.data.foreach_set('uv', (uv[F.ravel()] * (1, -1) + (0, 1)).astype(np.float32).ravel()); m.polygons.foreach_set('material_index', mi.astype(np.int32))
        o = bpy.data.objects.new('o', m); sc.collection.objects.link(o)
    def mat(cul, a=None):
        m = bpy.data.materials.new('m'); m.use_nodes = True; N_ = m.node_tree; s = N_.nodes['Principled BSDF']; s.inputs['Roughness'].default_value = .8; s.inputs['Specular IOR Level'].default_value = .2
        if a is None: s.inputs['Base Color'].default_value = (*cul, 1); return m
        h, l = a.shape[:2]; im = bpy.data.images.new('t', l, h); im.pixels.foreach_set(np.dstack([np.clip(a * cul, 0, 255) / 255, np.ones((h, l))])[::-1].astype(np.float32).ravel()); im.pack(); i = N_.nodes.new('ShaderNodeTexImage'); i.image = im; N_.links.new(i.outputs[0], s.inputs['Base Color']); return m
    singur = os.environ.get('SINGUR'); ms = [mat(CUL[0], IM[j]) for j in range(NM_)]
    if singur: obiect(V, F, UV, MI, ms, math.radians(200))
    else:
        cm = mat((.45, .5, .58))
        for i, g in enumerate((180, 130, 90, 30, 0)): obiect(CV, CF, mats=[cm], rot=math.radians(g), x=1.05 * (i - 2)); obiect(V, F, UV, MI, ms, math.radians(g), 1.05 * (i - 2))
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; co.rotation_euler = (math.pi / 2, 0, math.pi)
    if singur: cam.ortho_scale = .74; co.location = (0, 4, (V[:, 0].max() + V[:, 0].min()) / 2); sc.render.resolution_x, sc.render.resolution_y = 276, 340; yc = V[:, 1].mean(); co.location.x = -math.sin(math.radians(200)) * yc
    else: cam.ortho_scale = 5.3; co.location = (0, 6, .3); sc.render.resolution_x, sc.render.resolution_y = 1400, 420
    for r_, e in (((-.9, 0, 2.6), 3.0), ((-1.1, 0, -2.4), 1.2)): s = bpy.data.lights.new('s', 'SUN'); s.energy = e; so = bpy.data.objects.new('s', s); so.rotation_euler = r_; sc.collection.objects.link(so)
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .9
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = False; sc.render.film_transparent = bool(singur); sc.view_settings.view_transform = 'Standard'; sc.render.filepath = POZA; bpy.ops.render.render(write_still=True)
