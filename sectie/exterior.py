"""Exteriorul sectiilor: fatada din Los Santos (in locul lui fencehaiti), cea din San Fierro (carrier_lift1_sfse) si garajul (carrier_lift2_sfse, acelasi la amandoua).
blender -b -P exterior.py -- <folder texturi> <folder iesire> [poze]      Coordonatele fatadelor sunt cele din joc; masurate pe coliziunea cladirilor."""
import os, sys
AICI = os.path.dirname(os.path.abspath(__file__)); cod = open(AICI + '/sectie.py').read(); exec(compile(cod[:cod.index('# ---- camerele')].replace('os.path.abspath(__file__)', repr(AICI + '/sectie.py')), 'sectie.py', 'exec'))
SM = {'mare': (0, 0, 1024, 200), 'garaj': (0, 200, 1024, 360), **{f'p{i + 1}': (i * 256, 360, i * 256 + 256, 560) for i in range(4)}, 'banner': (0, 560, 192, 1024), 'usi': (200, 560, 520, 880), '112': (530, 560, 730, 1024), 'politia': (740, 560, 1024, 720)}
def semn(k, p):                                                     # p: stanga-jos, dreapta-jos, dreapta-sus, stanga-sus, cum se vede din fata
    u0, v0, u1, v1 = [q / 1024 for q in SM[k]]; patrat(p, [(u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0), (u0, 1 - v0)], 'semne', 3)
def spre_vest(k, x, y0, y1, z0, z1): semn(k, [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)])            # privitorul sta la vest: nordul (y mare) este in stanga lui
def spre_nord(k, y, x0, x1, z0, z1): semn(k, [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)])            # privitorul sta la nord: estul (x mare) este in stanga lui
def cut(x0, x1, y0, y1, z0, z1, m, s=2., f='xXyYZz', pas=2.5): cutie(min(x0, x1), min(y0, y1), z0, max(x0, x1), max(y0, y1), z1, m, s, f, pas)
MN = ['placaj', 'placajb', 'sticla', 'bleumarin', 'metal', 'negru', 'semne', 'lumina', 'podea']; TEX = {}
for k in MN: im = bpy.data.images.load(f'{TXD}/{k}.png'); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); TEX[k] = a.reshape(im.size[1], im.size[0], -1)[::-1, :, :3] * 255
def ls():
    xp, xc = 1554.2, 1555.0; cut(xp - .16, xp, -1685.2, -1679.5, 12.6, 26.4, 'placaj'); cut(xp - .16, xp, -1672.5, -1666.0, 12.6, 26.4, 'placaj')          # placaj pe laturi
    for a, b in ((-1685.2, -1679.5), (-1672.5, -1666.0)): cut(xp - .22, xp, a, b, 12.55, 13.5, 'placajb'); cut(xp - .22, xp, a, b, 26.2, 26.6, 'bleumarin')
    cut(xc - .14, xc, -1679.5, -1677.65, 15.2, 18.0, 'placajb'); cut(xc - .14, xc, -1674.35, -1672.5, 15.2, 18.0, 'placajb'); cut(xc - .14, xc, -1679.5, -1672.5, 17.85, 20.0, 'placajb'); cut(xc - .14, xc, -1679.5, -1672.5, 23.3, 26.5, 'sticla', 1.6)
    for y in (-1677.65, -1674.35): cut(xc - .3, 1555.9, y - .07, y + .07, 15.2, 17.9, 'negru')
    cut(xc - .3, 1555.9, -1677.7, -1674.3, 17.72, 17.9, 'negru'); spre_vest('usi', 1555.84, -1677.6, -1674.4, 15.22, 17.75)
    cut(1551.9, xc, -1679.4, -1672.6, 18.25, 18.55, 'bleumarin'); cut(1551.86, 1551.9, -1679.4, -1672.6, 18.33, 18.45, 'lumina'); cut(1552.2, 1554.7, -1676.3, -1675.7, 18.22, 18.25, 'lumina', f='z'); cut(1552.0, 1552.12, -1679.3, -1679.18, 15.15, 18.25, 'metal'); cut(1552.0, 1552.12, -1672.82, -1672.7, 15.15, 18.25, 'metal')
    cut(1553.72, 1554.1, -1682.9, -1669.1, 20.1, 22.85, 'negru'); spre_vest('mare', 1553.7, -1682.8, -1669.2, 20.17, 22.8); cut(1553.66, 1553.8, -1682.9, -1669.1, 19.98, 20.08, 'lumina')
    for y in (-1684.1, -1667.3): spre_vest('banner', 1554.0, y - .95, y + .95, 14.6, 19.2)
    cut(1551.0, 1551.3, -1684.4, -1683.2, 12.55, 15.5, 'negru'); spre_vest('112', 1550.98, -1684.35, -1683.25, 12.9, 15.45); cut(1550.9, 1551.4, -1684.5, -1683.1, 12.5, 12.7, 'metal')
def sf():
    y = 712.42; cut(-1615, -1608.2, y, y + .14, 13.0, 19.75, 'placaj'); cut(-1602.5, -1596, y, y + .14, 13.0, 19.75, 'placaj'); cut(-1608.2, -1602.5, y, y + .14, 17.95, 19.75, 'placajb')
    for a, b in ((-1615, -1608.2), (-1602.5, -1596)): cut(a, b, y, y + .2, 13.0, 14.1, 'placajb')
    for x in (-1608.05, -1602.6): cut(x - .08, x + .08, 710.0, y + .3, 12.85, 18.0, 'negru')
    cut(-1608.1, -1602.5, 710.0, y + .3, 17.75, 18.0, 'negru'); cut(-1608.0, -1607.1, 709.95, 710.02, 12.87, 17.8, 'sticla', 1.6, 'Y'); cut(-1603.5, -1602.6, 709.95, 710.02, 12.87, 17.8, 'sticla', 1.6, 'Y'); cut(-1607.1, -1603.5, 709.95, 710.02, 15.9, 17.8, 'sticla', 1.6, 'Y'); spre_nord('usi', 710.03, -1607.1, -1603.5, 12.88, 15.9)
    cut(-1615, -1596, 716.42, 716.6, 19.8, 24.0, 'placajb'); cut(-1613.8, -1597.2, 716.6, 716.95, 20.35, 23.65, 'negru'); spre_nord('mare', 716.97, -1613.7, -1597.3, 20.4, 23.6); cut(-1613.8, -1597.2, 716.9, 717.02, 20.2, 20.3, 'lumina')
    cut(-1615, -1596, 716.3, 716.75, 19.62, 19.82, 'bleumarin'); cut(-1614.6, -1596.4, 716.72, 716.8, 19.67, 19.76, 'lumina')
    for a in (-1612.5, -1605.5, -1598.5): cut(a - .9, a + .9, 713.6, 714.1, 19.74, 19.79, 'lumina', f='zxXyY')
    for a in (-1611.6, -1599.3): spre_nord('banner', y + .16, a - .95, a + .95, 14.5, 19.1)
def garaj():                                                        # local: masinile cu fata spre -x, de-a lungul lui y; podeaua la 0
    L = 10.3; cut(3.15, 3.45, -L, L, 0, 4.0, 'placajb'); cut(-3.2, 3.6, -L - .15, L + .15, 4.0, 4.28, 'placaj'); cut(-3.45, -3.2, -L - .2, L + .2, 3.75, 4.95, 'bleumarin'); cut(-3.2, 3.6, L, L + .2, 3.75, 4.5, 'bleumarin'); cut(-3.2, 3.6, -L - .2, -L, 3.75, 4.5, 'bleumarin')
    spre_vest('garaj', -3.47, -3.7, 3.7, 3.78, 4.92); cut(-3.5, -3.45, -L - .2, L + .2, 3.7, 3.76, 'lumina')
    for y in (-10, -5, 0, 5, 10): cut(-3.15, -2.95, y - .1, y + .1, 0, 4.0, 'metal'); patrat([(-3.2, y - .07, .03), (3.1, y - .07, .03), (3.1, y + .07, .03), (-3.2, y + .07, .03)], [(0, 0), (.1, 0), (.1, .1), (0, .1)], 'lumina', 4)
    for i, y in enumerate((-7.5, -2.5, 2.5, 7.5)): spre_vest(f'p{4 - i}', 3.13, y - 1.15, y + 1.15, 1.7, 3.5); cut(-1.6, 1.8, y - .12, y + .12, 3.94, 4.0, 'lumina', f='zxXyY')
    cut(-3.02, 3.12, L - .24, L, -.1, 1.1, 'placajb'); cut(-3.02, 3.12, -L, -L + .24, -.1, 1.1, 'placajb')
def cabina():                                                       # local: mijlocul cabinei, pamantul la 0; acopera vechea ghereta de 1,5 m
    a, b = 1.20, 1.18; cut(-a, a, -b, b, -.15, .12, 'metal'); cut(-a + .04, a - .04, -b + .04, b - .04, .12, 1.12, 'placajb'); cut(-a + .06, a - .06, -b + .06, b - .06, 1.12, 2.55, 'sticla', 1.3, 'xXyY'); cut(-a, a, -b, b, 2.55, 2.95, 'bleumarin'); cut(-a - .22, a + .22, -b - .22, b + .22, 2.95, 3.08, 'placaj'); cut(-a - .24, a + .24, -b - .24, b + .24, 2.90, 2.95, 'lumina')
    for sx in (-1, 1):
        for sy in (-1, 1): cut(sx * a - .05, sx * a + .05, sy * b - .05, sy * b + .05, .1, 2.6, 'metal')
    semn('politia', [(-a - .03, .80, 2.53), (-a - .03, -.80, 2.53), (-a - .03, -.80, 2.97), (-a - .03, .80, 2.97)]); semn('politia', [(a + .03, -.80, 2.53), (a + .03, .80, 2.53), (a + .03, .80, 2.97), (a + .03, -.80, 2.97)])
    semn('112', [(-a - .0, .42, .22), (-a - .0, -.02, .22), (-a - .0, -.02, 1.08), (-a - .0, .42, 1.08)]); cut(-.17, .17, 1.25, 1.60, -.1, 1.02, 'negru'); cut(-.18, .18, 1.24, 1.61, 1.02, 1.07, 'lumina')
MODELE = [('fencehaiti', 'fencehaiti', ls, np.array((1557., -1675.6, 19.6)), 90, 12.8), ('carrier_lift1_sfse', 'carrierxr', sf, np.array((-1605.5, 706.5, 21.0)), 0, 14.1), ('carrier_lift2_sfse', 'carrierxr', garaj, np.array((0, 0, -2.)), 0, 12.), ('carrier_door_sfse', 'carrierxr', cabina, np.array((0, 0, -9.)), 0, 12.6)]
VED = {}
for nume, txd, fa, ORIG, rz, raza in MODELE:
    Q.clear(); fa(); V = np.array([c for q in Q for c in q[0]]); UV = np.array([c for q in Q for c in q[1]]); MI = np.array([MN.index(q[2]) for q in Q]); F = np.arange(len(V)).reshape(-1, 4); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9
    zi = np.clip(.80 + .20 * fn[:, 2] + .07 * abs(fn[:, 1]), .5, 1); aprins = np.isin(MI, [MN.index('semne'), MN.index('lumina')]); zi[aprins] = 1; np_ = np.where(aprins, 1., zi * .36); LZ = np.repeat(zi, 4); LN = np.repeat(np_, 4); VED[nume] = (V.copy(), UV.copy(), MI.copy(), LZ)
    a = math.radians(rz); R = np.array([(math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)]); P = (V - ORIG) @ R; T3 = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); M3 = np.r_[MI, MI]
    X = np.column_stack([P, UV * (1, -1) + (0, 1), np.round(LZ * 255), np.round(LN * 255)]); X, inv = np.unique(np.round(X, 4), axis=0, return_inverse=True); T3 = inv.ravel()[T3]; o = np.argsort(M3, kind='stable'); T3, M3 = T3[o], M3[o]; us = sorted(set(M3.tolist())); M3 = np.array([us.index(m) for m in M3]); nv = len(X); P = X[:, :3]; r = float(np.linalg.norm(P, axis=1).max()); c4 = lambda k: np.column_stack([X[:, k]] * 3 + [np.full(nv, 255)]).astype('u1').tobytes()
    g = struct.pack('<4I', 0x1004E, len(T3), nv, 1) + c4(5) + X[:, 3:5].astype('<f4').tobytes() + np.column_stack([T3[:, 1], T3[:, 0], M3, T3[:, 2]]).astype('<u2').tobytes() + struct.pack('<4f2I', 0, 0, 0, r, 1, 0) + P.astype('<f4').tobytes()
    mat = lambda t: ch(7, ch(1, struct.pack('<I4BIIfff', 0, 255, 255, 255, 255, 0, 1, 1., 1., 1.)) + comun.tex('se_' + t) + ch(3, b'')); ml = ch(8, ch(1, struct.pack('<I', len(us)) + b'\xff' * 4 * len(us)) + b''.join(mat(MN[u]) for u in us)); bm = struct.pack('<3I', 0, len(us), 3 * len(T3))
    for j in range(len(us)): q = T3[M3 == j]; bm += struct.pack('<2I', q.size, j) + q.astype('<u4').tobytes()
    d = ch(0x10, ch(1, struct.pack('<3I', 1, 0, 0)) + ch(0xE, ch(1, struct.pack('<I12fiI', 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, -1, 0x20003)) + ch(3, ch(0x253F2FE, nume.encode()))) + ch(0x1A, ch(1, struct.pack('<I', 1)) + ch(0xF, ch(1, g) + ml + ch(3, ch(0x50E, bm) + ch(0x253F2F9, struct.pack('<I', 1) + c4(6))))) + ch(0x14, ch(1, struct.pack('<4I', 0, 0, 5, 0)) + ch(3, b'')) + ch(3, b''))
    open(f'{OUT}/{nume}.dff', 'wb').write(d); comun.scrie_txd(f'{OUT}/{txd}.txd', [comun.textura('se_' + k, TEX[k]) for k in MN]); print('GATA', nume, 'fete', len(T3), 'raza', round(r, 1), 'din', raza, 'origine', ORIG.tolist(), 'rz', rz)
DOAR = os.environ.get('SCENA', '')            # o singura scena: ls, sf, garaj_ls
if POZE:
    sys.path.insert(0, '/tmp/claude-1001/s/430525924331/scratchpad/haine'); import geo; from mathutils import Vector
    def imag(k, a): h, l = a.shape[:2]; im = bpy.data.images.new(k, l, h); im.pixels.foreach_set((np.dstack([a, np.full((h, l), 255)])[::-1] / 255).astype(np.float32).ravel()); im.pack(); return im
    def scena(nume, lista, cutii, cams):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; mg = bpy.data.materials.new('g'); mg.use_nodes = True; mg.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5, .5, .52, 1); MT = []
        for k in MN:
            m = bpy.data.materials.new(k); m.use_nodes = True; N = m.node_tree; s = N.nodes['Principled BSDF']; i = N.nodes.new('ShaderNodeTexImage'); i.image = imag(k, TEX[k]); N.links.new(i.outputs[0], s.inputs['Base Color']); s.inputs['Roughness'].default_value = .25 if k == 'sticla' else .7
            if k in ('semne', 'lumina'): N.links.new(i.outputs[0], s.inputs['Emission Color']); s.inputs['Emission Strength'].default_value = .45 if k == 'semne' else 1.5
            MT.append(m)
        for b in cutii: t, _ = geo.tri(*b, 0); m = bpy.data.meshes.new('c'); m.from_pydata(t.reshape(-1, 3).tolist(), [], np.arange(len(t) * 3).reshape(-1, 3).tolist()); m.materials.append(mg); sc.collection.objects.link(bpy.data.objects.new('c', m))
        for n, poz, rz in lista:
            V, U, M, _ = VED[n]; m = bpy.data.meshes.new(n); m.from_pydata(V.tolist(), [], np.arange(len(V)).reshape(-1, 4).tolist()); [m.materials.append(q) for q in MT]; m.polygons.foreach_set('material_index', M.astype(np.int32)); u = m.uv_layers.new(); u.data.foreach_set('uv', U.astype(np.float32).ravel()); ob = bpy.data.objects.new(n, m); ob.location = poz; ob.rotation_euler = (0, 0, math.radians(rz)); sc.collection.objects.link(ob)
        for r_, e in (((.75, 0, -1.9 if 'ls' in nume else .35), 2.6),): s = bpy.data.lights.new('s', 'SUN'); s.energy = e; so = bpy.data.objects.new('s', s); so.rotation_euler = r_; sc.collection.objects.link(so)
        sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; w = sc.world.node_tree.nodes['Background'].inputs; w[0].default_value = (.55, .72, 1, 1); w[1].default_value = 1.1; cam = bpy.data.cameras.new('c'); cam.angle = math.radians(68); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.max_bounces = 3; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 1000, 562
        for k, (a, b) in enumerate(cams): co.location = a; co.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{OUT}/x_{nume}{k}.png'; bpy.ops.render.render(write_still=True)
    if DOAR in ('', 'ls'): scena('ls', [('fencehaiti', (0, 0, 0), 0)], [(1500, -1720, 5, 1600, -1630, 60)], [((1533, -1668, 15.5), (1554, -1676, 18.5))])
    if DOAR in ('', 'sf'): scena('sf', [('carrier_lift1_sfse', (0, 0, 0), 0)], [(-1660, 690, 5, -1550, 770, 60)], [((-1597, 737, 13.5), (-1606.5, 712, 17.6))])
    if DOAR in ('', 'cabina'): scena('cabina_ls', [('carrier_door_sfse', (1544.23, -1631.97, 12.42), 0)], [(1510, -1670, 5, 1625, -1585, 60)], [((1534.5, -1622.5, 15.0), (1545.5, -1630.5, 13.6))])
    if DOAR in ('', 'garaj_ls'): scena('garaj_ls', [('carrier_lift2_sfse', (1601.5, -1614.5, 12.46), 0)], [(1560, -1660, 5, 1625, -1585, 60)], [((1585, -1626, 15.2), (1602, -1614, 14))])
