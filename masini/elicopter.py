"""Elicopterul SMURD: ruleaza din flota.py, dupa citirea pieselor (B). Rotorul se invarte in jurul lui z, cel din coada in jurul lui x."""
MAT = {k: v for k, v in dict(K['mat'].values()).items()}; MAT['disc'] = ((255, 255, 255, 200), 'eli_disc', 0, 0); MAT['disc2'] = ((255, 255, 255, 200), 'eli_disc2', 0, 0)
ia = lambda *o: [b for b in B if b['o'] in o]; cut = lambda L: (np.vstack([b['v'] for b in L]).min(0), np.vstack([b['v'] for b in L]).max(0))
rot, coada = ia(K['rotor']), ia(K['coada']); a, c = cut(rot); O_ = np.array([(a[0] + c[0]) / 2, (a[1] + c[1]) / 2, K['z']]); raza = (c[1] - a[1]) / 2
butuc = np.array([0, 0, (a[2] + c[2]) / 2 - K['z']]); a, c = cut(coada); axc = (a + c) / 2 - O_; rc = (c[1] - a[1]) / 2; print('butuc', butuc, raza, 'coada', axc, rc)
corp = [dict(b, v=b['v'] - O_) for b in B if b['o'] not in (K['rotor'], K['coada'])]; V = np.vstack([b['v'] for b in corp]); print('corp', V.min(0).round(2), V.max(0).round(2))
i = np.vstack([b['v'].reshape(-1, 3, 3).mean(1) for b in corp if b['m'] == 'int']); n = np.vstack([b['n'].reshape(-1, 3, 3).mean(1) for b in corp if b['m'] == 'int'])
for y in np.arange(-1.4, 3.0, .2): k = (abs(i[:, 1] - y) < .1) & (abs(abs(i[:, 0]) - .38) < .15) & (n[:, 2] > .8); print('scaun y', round(y, 1), np.round(np.percentile(i[k, 2], [10, 50, 90]), 2) if k.sum() > 3 else '-')
def disc(r, ax, m):
    p = np.array([(-r, -r), (r, -r), (r, r), (-r, r)]); v = np.column_stack([p, np.zeros(4)]) if ax == 'z' else np.column_stack([np.zeros(4), p]); uv = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float); return dict(piese.plat(v, [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], uv), m=m)
ORD = [k for k in MAT if MAT[k][0][3] == 255 and k != 'sticla'] + [k for k in MAT if MAT[k][0][3] < 255 or k == 'sticla']
mo = comun.Model(K['model'], {k: MAT[k] for k in ORD}); r0 = mo.cadru(K['model'], -1); l0, l1 = V.min(0), V.max(0)
for n_, p in (('engine', (0, -.6, .9)), ('exhaust', (0, -1.2, .8)), ('headlights', (0, l1[1] - .1, -.8)), ('taillights', (0, l0[1] + .3, .2)), ('ped_frontseat', K['sofer']), ('ped_backseat', K['spate']), ('ped_arm', (-.8, K['sofer'][1] + .2, 0)), ('petrolcap', (.8, -.6, .2))): mo.cadru(n_, r0, p)
# CAutomobile::SetupSuspensionLines: inaltimea deasupra solului = (1 - 1/4F) * cursa + raza - (roata + limita de sus); se alege roata astfel incat talpicile sa atinga solul
F_, us, uj = K['susp']; rz = (1 - 1 / (4 * F_)) * (us - uj) + K['raza'] - us - (-l0[2]); print('roata z', round(rz, 3), 'talpici', round(l0[2], 3))
for n_, x, y in (('wheel_rf_dummy', 1.0, 1.5), ('wheel_lf_dummy', -1.0, 1.5), ('wheel_rb_dummy', 1.0, -1.5), ('wheel_lb_dummy', -1.0, -1.5)): mo.cadru(n_, r0, (x, y, rz))
c0 = mo.cadru('chassis_dummy', r0); mo.pune(mo.cadru('chassis', c0), corp)
mo.pune(mo.cadru('static_rotor', c0, butuc), [dict(b, v=b['v'] - O_ - butuc) for b in rot]); mo.pune(mo.cadru('moving_rotor', c0, butuc), [disc(raza, 'z', 'disc')])
mo.pune(mo.cadru('static_rotor2', c0, axc), [dict(b, v=b['v'] - O_ - axc) for b in coada]); mo.pune(mo.cadru('moving_rotor2', c0, axc), [disc(rc, 'x', 'disc2')])
# departare: tot corpul, simplificat
L = [b for b in corp if b['m'] != 'int'] + [dict(b, v=b['v'] - O_) for b in rot]; mt = [m for m in mo.MAT if any(b['m'] == m for b in L)]; me = bpy.data.meshes.new('v'); off = np.cumsum([0] + [len(b['v']) for b in L[:-1]]); F = np.vstack([b['f'] + o for b, o in zip(L, off)]); me.from_pydata(np.vstack([b['v'] for b in L]).tolist(), [], F.tolist())
for m in mt: me.materials.append(bpy.data.materials.new(m))
me.polygons.foreach_set('material_index', np.concatenate([[mt.index(b['m'])] * len(b['f']) for b in L])); me.uv_layers.new().data.foreach_set('uv', (np.vstack([b['uv'] for b in L])[F.ravel()] * (1, -1) + (0, 1)).ravel()); o = bpy.data.objects.new('v', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('w', 'WELD'); m.merge_threshold = .004; q = scoate_plasa(o, 3000 / len(F)); J = lambda t: (t[:, None] * 3 + np.arange(3)).ravel()
mo.pune(mo.cadru('chassis_vlo', c0), [dict(v=q['v'][J(t)], n=q['n'][J(t)], uv=q['uv'][J(t)], f=np.arange(len(t) * 3).reshape(-1, 3), m=mt[i]) for i in range(len(mt)) for t in [np.nonzero(q['mi'] == i)[0]] if len(t)])
n = mo.scrie(f'{OUT}/{K["model"]}.dff', comun.coliziune(K['model'], V))
def palete(lat, nr, cul):
    """discul care se vede cand rotorul se invarte: palete sterse de viteza"""
    y, x = np.mgrid[:lat, :lat] / (lat - 1) * 2 - 1; r = np.hypot(x, y); u = np.arctan2(y, x) * nr / (2 * np.pi) % 1; al = np.where((r < .98) & (r > .04), 26 + 95 * np.exp(-((u - .5) / .13) ** 2), 0); p = np.zeros((lat, lat, 4)); p[..., :3] = cul; p[(r > .90)] = (225, 195, 40, 0); p[..., 3] = al; return p
TX = [comun.textura(MAT[k][1], textura_mat(m, l)) for k, (m, l) in K['tx'].items()] + [comun.textura('eli_disc', palete(256, 4, (35, 35, 38)), True), comun.textura('eli_disc2', palete(64, 8, (60, 60, 64)), True)]
comun.scrie_txd(f'{OUT}/{K["model"]}.txd', TX); print('GATA', K['model'], 'dff', n // 1024, 'KB txd', os.path.getsize(f'{OUT}/{K["model"]}.txd') // 1024, 'KB', mo.fete)
