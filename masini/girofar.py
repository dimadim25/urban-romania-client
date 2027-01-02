"""Girofarul cu LED-uri (Smoke_Gernade, CC-BY, licente/masini.txt) -> girofar.npz, folosit de logan-politie/piese.py. blender -b -P girofar.py -- <folder glTF> <iesire.npz>
Iese pe latime (x), cu talpile la z = 0; numai sticla albastra, modulele, soclul si picioarele: LED-urile mici nu se vad in joc."""
import bpy, sys, numpy as np
SRC, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; S = 1.24 / 50.258
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SRC + '/scene.gltf'); bpy.context.view_layer.update(); R = {}
FEL = {'material_0_0': ('girosticla', .6), 'material_0_8': ('girosticla', .35), 'material_1_8': ('gri', .5), 'material_2_0': ('negru', 1), 'material_2_8': ('negru', .6), 'material_4_0': ('albastru', .22), 'material_7_0': ('negru', .6)}
for o in [x for x in bpy.data.objects if x.type == 'MESH']:
    n = o.data.materials[0].name
    if n not in FEL: continue
    m, r = FEL[n]
    if n == 'material_0_0' and np.ptp([(o.matrix_world @ v.co).y for v in o.data.vertices]) < 10: continue      # lentilele din interior
    if r < 1 and len(o.data.polygons) > 60: w = o.modifiers.new('w', 'WELD'); w.merge_threshold = 1e-3; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = r
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); W = np.array(o.matrix_world)
    V = np.array([tuple(v.co) for v in me.vertices]) @ W[:3, :3].T + W[:3, 3]; T = np.array([tuple(t.vertices) for t in me.loop_triangles]); V = np.column_stack([(V[:, 1] - 25.129) * S, (4.3125 - V[:, 0]) * S, (V[:, 2] - 3) * S])
    if n == 'material_2_8': V[V[:, 2] < 1.2 * S, 2] -= .05                    # picioarele, mai lungi: plafonul coboara spre margini
    p = V[T].reshape(-1, 3); k = np.cross(p[1::3] - p[::3], p[2::3] - p[::3]); a = np.linalg.norm(k, axis=1); ok = a > 1e-9; p = p.reshape(-1, 3, 3)[ok].reshape(-1, 3); k = np.repeat(k[ok] / a[ok][:, None], 3, 0); R.setdefault(m, []).append((p, k))
D = {}
for m, L in R.items(): D[m + '_v'] = np.vstack([a for a, _ in L]).astype(np.float32); D[m + '_n'] = np.vstack([b for _, b in L]).astype(np.float32); print('GIRO', m, len(D[m + '_v']) // 3, D[m + '_v'].min(0).round(3), D[m + '_v'].max(0).round(3))
np.savez_compressed(OUT, **D)
