"""Celelalte masini din launcher: glTF de pe Sketchfab (autorii in licente/masini.txt) -> .dff + .txd pentru San Andreas.
blender -b -P flota.py -- <masina> <folder surse> <folder iesire> [folder colantare]"""
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/logan-politie'); sys.dont_write_bytecode = True
import comun, piese
A = sys.argv[sys.argv.index('--') + 1:]; NUME, SURSE, OUT = A[:3]; COL = A[3] if len(A) > 3 else None
VOPSEA = ((60, 255, 0, 255), None, .22, .6)                       # culoarea o pune jocul, dupa cumparator
N = lambda r, g, b, o=0, l=.15, a=255: ((r, g, b, a), None, o, l)
NEGRU, ANVELOPA, GRI, CROM, STICLA = N(20, 20, 22), N(16, 16, 17, 0, .05), N(70, 72, 76, .05, .25), N(205, 208, 214, .4, .7), N(12, 15, 18, .35, .7, 165)
FAR, STOP, SEMN = N(235, 240, 245, .3, .6), N(190, 12, 14, .25, .6), N(235, 120, 20, .2, .5)
T = lambda n, o=.0, l=.1: ((255, 255, 255, 255), n, o, l)

# model: inlocuieste; raza: roata din vehicles.ide / 2; lung: lungimea reala x 1.08; fata: directia botului in fisier
CFG = {
 'taxi': dict(dosar='taxi', model='taxi', raza=.35, scara=1.0, fata='+y', z=.783, extra=True, placi=(.50, .62),
    mat={'body': ('caros', T('tx_caros', .18, .5)), 'parts': ('parti', T('tx_parti', .05, .3)), 'undercar': ('sub', T('tx_sub')), 'material': ('int', T('tx_int', 0, .05)), 'material_2': ('roata', T('tx_roata', .05, .3)), 'lgnGascap': ('capac', T('tx_capac', .1, .3)), 'taxiSign': ('semn', T('tx_semn', 0, .2)), 'taxiSignGlass': ('semn2', T('tx_semn2', .1, .4)), 'headlight': ('far', FAR), 'tailight': ('stop', STOP), 'glass': ('sticla', T('tx_sticla', .3, .6))},
    tx={'caros': ('body', 1024), 'parti': ('parts', 512), 'sub': ('undercar', 256), 'int': ('material', 512), 'roata': ('material_2', 256), 'capac': ('lgnGascap', 64), 'semn': ('taxiSign', 128), 'semn2': ('taxiSignGlass', 64), 'sticla': ('glass', 256)},
    parti={'door_rf': 'Object_15 Object_16 Object_17', 'door_lf': 'Object_29 Object_30 Object_31', 'door_rr': 'Object_11 Object_12 Object_13', 'door_lr': 'Object_25 Object_26 Object_27', 'boot': 'Object_4 Object_5'}, roti='Object_35 Object_7 Object_37 Object_33',
    bal={'door_rf': (.90, .88, .80), 'door_rr': (.90, -.27, .80), 'boot': (0, -1.88, 1.22)}),
 'cyber': dict(dosar='cyber', model='sandking', raza=.486, lung=5.75, fata='-y', z=1.02, placi=None,
    mat={'Material': ('vopsea', VOPSEA), 'Material.003': ('plastic', NEGRU), 'Material.006': ('anv', ANVELOPA), 'Material.007': ('janta', GRI), 'Material.004': ('far', FAR), 'Material.005': ('stop', STOP), 'Material.001': ('geam', N(10, 12, 15, .35, .7)), 'Material.002': ('geam2', N(14, 16, 19, .3, .6))},
    roti='Object_20 Object_11 Object_17 Object_14 | Object_21 Object_12 Object_18 Object_15'),
 'gclass': dict(dosar='gclass', model='huntley', raza=.45, lung=5.05, fata='-y', z=.98, placi=(.60, .72), scot=['Object_13'],
    mat={'Material.001': ('vopsea', VOPSEA), 'Material.002': ('crom', CROM), 'Material.003': ('negru', NEGRU), 'Material.009': ('negru2', NEGRU), 'Material.006': ('janta', N(170, 174, 180, .25, .5)), 'Material.007': ('anv', ANVELOPA), 'Material.008': ('butuc', NEGRU), 'Material.012': ('stop', STOP), 'Material.013': ('stop2', N(230, 20, 16, .1, .5)), 'Material.014': ('far', FAR), 'Material.005': ('farst', N(230, 235, 240, .3, .7, 90)), 'Material.004': ('sticla', STICLA)},
    roti='Object_27 Object_19 Object_23 Object_15 | Object_28 Object_20 Object_24 Object_16 | Object_29 Object_21 Object_25 Object_17'),
 'countach': dict(dosar='countach', model='infernus', raza=.35, lung=5.15, fata='+y', z=.72, placi=(.34, .40), scot=['Object_2', 'Object_11', 'Object_41', 'Object_35', 'Object_40', 'Object_42', 'Object_22', 'Object_24', 'Object_25', 'Object_36', 'Object_37', 'Object_39', 'Object_31', 'Object_33', 'Object_3', 'Object_7', 'Object_9', 'Object_10', 'Object_15'],
    mat={'Material.012': ('vopsea', VOPSEA), 'Material.002': ('carbon', N(24, 24, 26, .12, .4)), 'Material.003': ('negru', NEGRU), 'Material.007': ('negru2', N(12, 12, 13, .25, .5)), 'Material.017': ('negru3', NEGRU), 'Material.018': ('negru4', NEGRU), 'Material.013': ('tevi', GRI), 'Material.016': ('crom', CROM), 'Material.025': ('anv', ANVELOPA), 'Material.011': ('janta', N(34, 35, 38, .2, .5)), 'Material.020': ('janta2', GRI), 'Material.005': ('far', FAR), 'Material.010': ('far2', FAR), 'Material.009': ('stop', STOP), 'Material.008': ('farst', N(230, 235, 240, .3, .7, 90)), 'Material.004': ('sticla', STICLA)},
    roata_zona=('Object_23 Object_38 Object_32', (-.9, .4)), tinta=20000, tinta_roata=2600),
 'autobuz': dict(dosar='bus', model='bus', raza=.50, scara=.95, fata='+y', z=1.25, placi=None, scot=['ShadowPlane_RoAZ_5236_Shadow_0', 'Icosphere'], sofer=(.74, 4.75, 1.22),
    mat={'BusWheel': ('roata', T('stb_roata', .05, .3)), 'Mirrors': ('oglinda', CROM), 'Roaz5236_Interior': ('int', T('stb_int', 0, .05)), 'Roaz5236_IntDoors': ('usi', NEGRU), 'RoAZ_5236': ('sticla_caros', T('stb_caros', .12, .4))},
    tx={'roata': ('BusWheel', 256), 'int': ('Roaz5236_Interior', 512)}, rgba={'stb_caros': (2048, 1024)}, roti='Wheel_FR_BusWheel_0 Wheel_FL_BusWheel_0 Wheel_RR_BusWheel_0 Wheel_RL_BusWheel_0', spate_dubla='Wheel_RR_BusWheel_0'),
}
D = dict(dosar='duster', raza=.35, lung=4.62, fata='+x', z=.80, placi=(.62, .84), insule=True, roti_insule=True,
    mat={'UV_body': ('vopsea', VOPSEA), 'UV_body_mir_cap': ('oglinda', CROM), 'material': ('parti', T('ds_parti', .08, .3)), 'UV_int': ('int', T('ds_int', 0, .05)), 'Foglight': ('fog', FAR), 'Headlight': ('fogst', N(225, 232, 240, .3, .7, 70)), 'Reverselight': ('mars', N(210, 210, 215, .2, .5)), 'Taillight': ('stop', STOP), 'UV_glass_red': ('stopst', N(170, 10, 12, .3, .7, 150)), 'UV_glass_clear': ('sticla', STICLA)},
    tx={'parti': ('material', 1024), 'int': ('UV_int', 512)}, bal={'door_rf': (.82, .68, .85), 'door_rr': (.82, -.35, .85)})
CFG['duster'] = dict(D, model='landstal', raza=.384)
CFG['dusterpol'] = dict(D, model='copcarvg', politie=True)
R_ = dict(dosar='remorca', raza=.55, lung=10.4, fata='+x', z=1.5, placi=None, insule=True, remorca=True, tx={'met': ('lambert2', 512)})
CFG['remorca1'] = dict(R_, model='artict1', mat={'lambert1': ('cutie', T('rm_cargo', 0, .15)), 'lambert2': ('met', T('rm_met', 0, .1))}, rgba_opac={'rm_cargo': (1024, 1024)})
CFG['remorca2'] = dict(R_, model='artict3', mat={'lambert1': ('cutie', T('rm_dunarea', 0, .15)), 'lambert2': ('met', T('rm_met', 0, .1))}, rgba_opac={'rm_dunarea': (1024, 1024)})
# ---- seria a doua: vopseaua, siglele si rotile se separa fata cu fata, cu functiile din CLS
CFG['e46'] = dict(dosar='e46', model='primo', raza=.35, lung=4.83, fata='-y', z=.76, placi=(.42, .74), cls='e46', vop=(142, 142, 142),
    mat={'Standard_00FD5B': ('e46', T('e46_atlas', .1, .3))}, mat2={'vopsea': ((60, 255, 0, 255), 'e46_vopsea', .22, .6), 'sticla': STICLA, 'farst': N(225, 232, 240, .3, .7, 70), 'stopst': N(190, 14, 16, .3, .7, 140)}, tx={'e46': ('Standard_00FD5B', 1024)}, tv={'e46_vopsea': ('Standard_00FD5B', 1024)}, roti='ROATA0 ROATA1 ROATA2 ROATA3')
CFG['octavia'] = dict(dosar='octavia', model='sultan', raza=.35, lung=5.06, fata='-x', z=.76, placi=(.50, .80), cls='octavia', roata_stanga=True, netezeste=38, mat2={'stopst': N(190, 14, 16, .3, .7, 160)},
    mat={'material': ('plastic', NEGRU), 'material_1': ('int', N(26, 26, 28)), 'material_2': ('vopsea', VOPSEA), 'material_3': ('gri1', GRI), 'material_4': ('negru', NEGRU), 'material_5': ('crom', CROM), 'material_6': ('sticla', N(12, 15, 18, .35, .7, 190)), 'material_7': ('farst', N(225, 232, 240, .3, .7, 110)), 'material_8': ('semn', N(210, 212, 216, .2, .5)), 'material_9': ('stop', STOP)},
    roti='Object_15 Object_21 Object_27 Object_33 | Object_16 Object_22 Object_28 Object_34 | Object_18 Object_24 Object_30 Object_36 | Object_19 Object_25 Object_31 Object_37')
CFG['a4'] = dict(dosar='a4', model='peren', raza=.33, lung=4.91, fata='-y', z=.75, placi=(.46, .82), cls='a4', vop=(12, 20, 45),
    mat={'Car_extra_parts.001': ('extra', T('a4_extra', .1, .3)), 'Glass.001': ('sticla', STICLA), 'hull.001': ('caros', T('a4_caros', .1, .3)), 'Interior.001': ('int', T('a4_int', 0, .05)), 'Car_Rim.001': ('janta', T('a4_janta', .15, .4)), 'wheel.001': ('anv', ANVELOPA)}, mat2={'vopsea': ((60, 255, 0, 255), 'a4_vopsea', .22, .6)},
    tx={'extra': ('Car_extra_parts.001', 256), 'caros': ('hull.001', 1024), 'int': ('Interior.001', 512), 'janta': ('Car_Rim.001', 256)}, tv={'a4_vopsea': ('hull.001', 1024)},
    roti=[[f'{l}_{q}.001_0' for l in ('right', 'rear right', 'left', 'rear left')] for q in ('Car Rim', 'wheel')])
V_ = dict(z=.98, fata='-y', placi=(.50, .80), sofer=(.50, .60, .89), tinta_rest=.12, tinte={},
    mat={'tire': ('anv', T('vt_anv', 0, .05)), 'Plastic': ('plastic', N(38, 38, 40, .03, .2)), 'Chrome_Matte': ('janta', T('vt_janta', .1, .3)), 'Chrome': ('crom', T('vt_crom', .3, .6)), 'underside_and_shades': ('sub', N(14, 14, 15)), 'Chrome_red': ('stop', STOP), 'Fake_tails': ('stop2', N(150, 8, 10, .1, .4)), 'Glass_inside_black': ('geam', N(10, 11, 13, .2, .5)), 'rubber_exterior': ('cauciuc', N(30, 30, 31)), 'glass': ('sticla', T('vt_sticla', .3, .6)), 'glass.22': ('sticla2', STICLA), 'tailights': ('stopst', N(200, 14, 16, .3, .7, 150)), 'v_interior': ('int', T('vt_int', 0, .05)), 'v_interior_simple': ('int2', N(60, 60, 62))},
    tx={'anv': ('tire', 256), 'janta': ('Chrome_Matte', 256), 'crom': ('Chrome', 256), 'sticla': ('glass', 512), 'int': ('v_interior', 512)})
VR = {4: 700, 5: 300, 6: 700}                                      # roata: anvelopa, capac, janta
CFG['vito'] = dict(V_, dosar='vito', model='pony', raza=.36, lung=5.65, scot=['Object_13'], bal={'door_rf': (.99, 1.43, 1.0)}, mat=dict(V_['mat'], Body=('vopsea', VOPSEA)),
    tinte={f'Object_{k}': v for k, v in {8: 7600, 9: 1700, 10: 3200, 11: 1400, 16: 1000, 20: 2400, 35: 1600, 42: 1600, 49: 1700, 55: 1100, 62: 1100, 36: 900, 43: 900, 40: 900, 47: 900, 69: 900, **{a + i: VR[4 + i] for a in (4, 23, 27, 31) for i in (0, 1, 2)}}.items()},
    parti={'door_lf': ' '.join(f'Object_{i}' for i in range(35, 41)), 'door_rf': ' '.join(f'Object_{i}' for i in range(42, 48))}, roti='Object_4 Object_23 Object_27 Object_31 | Object_5 Object_24 Object_28 Object_32 | Object_6 Object_25 Object_29 Object_33')
CFG['ambulanta'] = dict(V_, dosar='ambulanta', model='ambulan', raza=.432, lung=5.65, scot=['Object_14'], mat=dict(V_['mat'], Body=('caros', T('am_caros', .1, .4)), Plastic_white_griofar=('alb', N(225, 226, 228, .1, .4)), glass_girofar0=('girofar', N(20, 50, 235, .25, .6)), Glass_girofar2=('girofar2', N(20, 50, 235, .25, .6)), Glass_top_lights=('farst', N(225, 232, 240, .3, .7, 110)), **{'glass.22': ('sticla', None)}),
    tx=dict(V_['tx'], caros=('Body', 2048)), tinte={f'Object_{k}': v for k, v in {8: 11000, 9: 1700, 10: 3200, 11: 1200, 12: 1600, 17: 700, 18: 1200, 26: 2800, 22: 600, 23: 500, 16: 400, **{a + i: VR[4 + i] for a in (4, 29, 33, 37) for i in (0, 1, 2)}}.items()},
    roti='Object_4 Object_29 Object_33 Object_37 | Object_5 Object_30 Object_34 Object_38 | Object_6 Object_31 Object_35 Object_39')
CFG['ambulanta']['mat'] = {k: (v if v[1] else ('sticla', T('vt_sticla', .3, .6))) for k, v in CFG['ambulanta']['mat'].items()}
CFG['elicopter'] = dict(dosar='elicopter', model='polmav', tip='elicopter', raza=.35, fata='-y', z=1.6, susp=(2.0, .50, -.20), rotor='Object_7', coada='Object_10', sofer=(.36, 1.9, -.25), spate=(.36, .2, -.25), scot=[], tinta_rest=.15,
    mat={'BODY': ('caros', T('eli_caros', .12, .4)), 'frame': ('metal', T('eli_metal', .05, .2)), 'GLASS': ('sticla', N(12, 15, 18, .35, .7, 130)), 'interior': ('int', T('eli_int', 0, .05))},
    tx={'caros': ('BODY', 2048), 'metal': ('frame', 512), 'int': ('interior', 512)}, tinte=dict(Object_47=12000, Object_48=5000, Object_49=4500, Object_51=2200, Object_7=2000, Object_10=1200, Object_13=600, Object_42=300, Object_18=900, Object_30=900, Object_24=1000, Object_36=1000))
CFG['vitopol'] = dict(CFG['vito'], normale=True, model='burrito', raza=.35, politie=True, rampa_y=.95, desen=dict(yc=0, L=5.8, H=2.2, W=2.1, tex='vt_politie', HA=2048, loc={'dreapta': (0, 0, 1500, 570), 'stanga': (0, 580, 1500, 570), 'sus': (1510, 0, 530, 1464), 'fata': (0, 1170, 740, 775), 'spate': (760, 1170, 740, 775)}))
uf = {'B': (1100, 200, 600, 500, 500, 250), 'S': (900, 180, 500, 500, 400, 200)}             # usile: vopsea, geam, ornament, caros, plastic, textil
BT = {27: 5000, 28: 11000, 29: 6000, 30: 2500, 31: 1200, 32: 600, 34: 900, 35: 3000, 36: 1200, 39: 700, 40: 700, 41: 900, 42: 500, 43: 400, 44: 500, 45: 300, 54: 900, 57: 2200, 59: 500, 63: 500, 65: 700, 66: 400, 67: 500, 70: 400}
for a, t in (((4, 5, 6, 9, 12, 10), 'B'), ((112, 113, 114, 117, 120, 118), 'B'), ((16, 17, 18, 20, 23, 21), 'S'), ((124, 125, 126, 128, 131, 129), 'S')): BT.update(zip(a, uf[t]))
RB = [[72, 82, 93, 103], [75, 85, 92, 102], [76, 86, 96, 106], [73, 83, 94, 104]]
for g_, t in zip(RB, (900, 500, 150, 120)): BT.update({i: t for i in g_})
ob_ = lambda *a: ' '.join(f'Object_{i}' for i in a)
CFG['bmwpol'] = dict(normale=True, dosar='bmwpol', model='copcarsf', raza=.35, lung=5.06, fata='-x', z=.76, placi=(.525, .88), tinta_rest=.03, tinte={f'Object_{k}': v for k, v in BT.items()},
    scot=ob_(7, 8, 11, 13, 14, 19, 22, 24, 25, 47, 49, 51, 52, 55, 56, 58, 60, 61, 62, 74, 77, 78, 79, 80, 84, 87, 88, 89, 90, 95, 97, 98, 99, 100, 105, 107, 108, 109, 110, 115, 116, 119, 121, 122, 127, 130, 132, 133).split(),
    mat={'body_texture': ('vopsea', T('bm_caros', .16, .5)), 'exterior_body': ('alb', N(236, 236, 236, .16, .5)), 'exterior_white_paint': ('alb', N(236, 236, 236, .16, .5)), 'exterior_glass_tinted': ('sticla', STICLA), 'exterior_chrome_black': ('negru', N(24, 24, 26, .15, .4)), 'exterior_chrome_rough': ('crom', N(165, 168, 174, .3, .6)), 'interior_textil': ('int1', N(40, 40, 43)), 'interior_textil_2': ('int2', N(64, 64, 68)), 'interior_plastic': ('int3', N(34, 34, 36)), 'texture_interior': ('int', T('bm_int', 0, .05)), 'dark': ('negru3', NEGRU), 'exterior_glass_clear_red': ('stopst', N(170, 10, 12, .3, .7, 170)), 'exterior_plastic_matt': ('plastic', NEGRU), 'bmw_logo': ('sigla', T('bm_sigla', .1, .3)),
         'exterior_black_gloss.001': ('negru2', N(14, 14, 15, .25, .5)), 'exterior_black_gloss': ('negru2', N(14, 14, 15, .25, .5)), 'exterior_black_gloss.002': ('negru2', N(14, 14, 15, .25, .5)), 'exterior_black_gloss.003': ('negru2', N(14, 14, 15, .25, .5)), 'exterior_glass_clear': ('farst', N(225, 232, 240, .3, .7, 80)), 'tailights_red_part': ('stop', STOP), 'emit_red': ('stop2', N(225, 20, 16, .1, .5)), 'emit_headlights': ('far', FAR), 'exterior_glass_rough': ('girofar', N(20, 50, 235, .25, .6, 200)), 'emit_blue': ('albastru', N(20, 50, 235, .25, .6)), 'exterior_chrome_rough.002': ('janta', N(150, 153, 160, .25, .5)), 'tireV1.001': ('anv', ANVELOPA)},
    mat_ob={'Object_68': 'albastru'},                               # girofarul romanesc este numai albastru
    tx={'vopsea': ('body_texture', 2048), 'int': ('texture_interior', 256), 'sigla': ('bmw_logo', 64)}, roti=[[f'Object_{i}' for i in g_] for g_ in RB],
    parti={'door_rf': ob_(4, 5, 6, 9, 10, 12), 'door_lf': ob_(112, 113, 114, 117, 118, 120), 'door_rr': ob_(16, 17, 18, 20, 21, 23), 'door_lr': ob_(124, 125, 126, 128, 129, 131)}, bal={'door_rf': (.93, .98, .70), 'door_rr': (.93, -.19, .70)})
# suspensia din handling.cfg (forta, limita de sus, limita de jos): cu ea se afla cat ridica jocul caroseria fata de roti
for k_, v_ in dict(e46=(1.1, .32, -.14), octavia=(1.2, .28, -.20), a4=(1.4, .37, -.17), vito=(2.6, .35, -.15), vitopol=(1.3, .40, -.25), bmwpol=(1.1, .28, -.17), ambulanta=(1.0, .40, -.20)).items(): CFG[k_]['susp'] = v_
K = CFG[NUME]

bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{SURSE}/{K["dosar"]}/scene.gltf')
B = []                                                             # bucati: v, n, uv, f, m, obiect
ROT = {'+y': lambda p: p, '-y': lambda p: p * (-1, -1, 1), '+x': lambda p: np.column_stack([-p[:, 1], p[:, 0], p[:, 2]]), '-x': lambda p: np.column_stack([p[:, 1], -p[:, 0], p[:, 2]])}[K['fata']]
def scoate_plasa(o, ratio=None):
    if ratio and ratio < .98: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio
    if ratio and ratio < .98 and K.get('normale'):                 # normalele raman cele de la modelul intreg: reflexii netede
        q_ = bpy.data.objects.new('intreg', o.data); q_.matrix_world = o.matrix_world; bpy.context.scene.collection.objects.link(q_); m = o.modifiers.new('n', 'DATA_TRANSFER'); m.object = q_; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'POLYINTERP_NEAREST'
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); nt = len(me.loop_triangles); r = {}
    if not nt: return r
    vi = np.empty(nt * 3, int); me.loop_triangles.foreach_get('vertices', vi); li = np.empty(nt * 3, int); me.loop_triangles.foreach_get('loops', li); mi = np.empty(nt, int); me.loop_triangles.foreach_get('material_index', mi)
    V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); NL = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', NL); NL = NL.reshape(-1, 3)
    U = np.zeros((len(me.loops), 2)); 
    if me.uv_layers: u = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', u); U = u.reshape(-1, 2) * (1, -1) + (0, 1)
    W = np.array(o.matrix_world); v = V[vi] @ W[:3, :3].T + W[:3, 3]; n = NL[li] @ np.linalg.inv(W[:3, :3]); return dict(v=v, n=n, uv=U[li], mi=mi, vi=vi.reshape(-1, 3), nv=len(V))
ratii = {}
if 'tinta' in K:
    caros = [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in K['scot'] and o.name not in K['roata_zona'][0].split()]; tot = sum(len(o.data.polygons) for o in caros)
    mari = [o for o in caros if len(o.data.polygons) > 1200]; mici = tot - sum(len(o.data.polygons) for o in mari); r = (K['tinta'] - mici) / (tot - mici); ratii = {o.name: r for o in mari}
    ro = [bpy.data.objects[x] for x in K['roata_zona'][0].split()]; rr = K['tinta_roata'] / sum(len(o.data.polygons) for o in ro); ratii.update({o.name: rr for o in ro}); print('raport', round(r, 3), round(rr, 3))
if 'tinte' in K:                                                   # tinte: cate fete raman din fiecare obiect; restul scad cu tinta_rest
    for o in [x for x in bpy.data.objects if x.type == 'MESH' and x.name not in K['scot']]:
        n = len(o.data.polygons); ratii[o.name] = min(1, K['tinte'][o.name] / n) if o.name in K['tinte'] else K['tinta_rest'] if n > 600 else 1
def textura_mat(mat, lat):
    nd = bpy.data.materials[mat].node_tree; bc = nd.nodes['Principled BSDF'].inputs['Base Color']
    def urca(so):
        for l in so.links:
            if l.from_node.type == 'TEX_IMAGE': return l.from_node.image
            for i in l.from_node.inputs:
                r = urca(i)
                if r: return r
    im = urca(bc).copy(); im.colorspace_settings.name = 'Non-Color'; im.scale(lat, lat); p = np.empty(lat * lat * 4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); return p.reshape(lat, lat, 4)[::-1] * 255
def esantion(mat, uv, lat=2048):
    """culorile din 13 puncte ale fiecarei fete; uv: n x 3 x 2, cu v in jos"""
    A = ESA.setdefault(mat, None) if mat in ESA else ESA.setdefault(mat, textura_mat(mat, lat)); w = np.array([(1/3, 1/3, 1/3), (.9, .05, .05), (.05, .9, .05), (.05, .05, .9), (.48, .48, .04), (.48, .04, .48), (.04, .48, .48), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.7, .3, 0), (0, .7, .3), (.3, 0, .7)]); p = np.einsum('kj,njc->nkc', w, uv) % 1; ij = np.minimum((p * lat).astype(int), lat - 1); return A[ij[..., 1], ij[..., 0]]
ESA = {}
def sudeaza(v, f3):
    """insula fiecarei fete, cu varfurile lipite dupa pozitie; v: 3n x 3 (varfurile fetelor pe rand)"""
    d = np.ptp(v, 0).max(); _, inv = np.unique(np.round(v / d * 20000), axis=0, return_inverse=True); T_ = inv.ravel().reshape(-1, 3); P = np.arange(T_.max() + 1)
    while True:
        m = np.minimum.reduce(P[T_], axis=1); Q = P.copy()
        for k in range(3): np.minimum.at(Q, T_[:, k], m)
        Q = Q[Q]
        if (Q == P).all(): return P[T_[:, 0]]
        P = Q
def vopsit(c, prag): return (np.abs(c[..., :3] - np.array(K['vop'])).max(-1) < prag)
def cls_e46(o, mt, v, uv, g, a, c, n):
    """v: n x 3 x 3 in coordonatele fisierului; a, c: cutia insulei fiecarei fete; n: marimea insulei"""
    C = esantion('Standard_00FD5B', uv); r = np.full(len(v), 'e46', object); ob = np.full(len(v), o, object)
    if o == 'Object_2': r[(((np.ptp(C[..., :3], axis=-1) < 14) & vopsit(C, 58)).sum(1) >= 2) & ((n > 200) | (n == 100))] = 'vopsea'
    k = (C[..., 3] < 235).mean(1) > .5; r[k] = 'sticla'; r[k & (c[:, 1] < -180)] = 'farst'; r[k & (a[:, 1] > 188)] = 'stopst'; w = n == 3040
    for i in np.nonzero(w)[0]: ob[i] = 'ROATA%d' % ((a[i, 0] > 0) * 2 + (a[i, 1] > 0))
    return r, ob
def cls_a4(o, mt, v, uv, g, a, c, n):
    r = np.full(len(v), K['mat'][mt][0], object); ob = np.full(len(v), o, object)
    if mt == 'hull.001': r[vopsit(esantion(mt, uv, 1024), 9).sum(1) >= 2] = 'vopsea'
    if 'extra' in o: r[np.isin(n, (52, 90)) | (n == 120) & (a[:, 2] > 40) & (c[:, 1] < -220) | (n > 180) & (a[:, 1] > 75) & (a[:, 2] > 73) & (c[:, 0] < -10)] = ''   # placute, sigle
    return r, ob
def cls_octavia(o, mt, v, uv, g, a, c, n):
    r = np.full(len(v), K['mat'][mt][0], object); ob = np.full(len(v), o, object); z0, z1, x0, x1 = a[:, 2], c[:, 2], a[:, 0], c[:, 0]
    if o == 'Object_4': r[n == 222] = 'vopsea'; r[(x1 < -1.60) | (x0 > 1.42) & (z0 > .03) & (z1 < .13)] = ''
    if o == 'Object_8': r[(x0 > 1.1) & (z1 > .2) & (c[:, 1] - a[:, 1] > .7)] = 'vopsea'
    if o == 'Object_11': r[v[:, :, 0].mean(1) > .5] = 'stopst'
    if o == 'Object_9': r[(x1 < -1.60) | (x0 > 1.42) & (z0 > .04) | (x0 < -1.52) & (np.abs(a[:, 1]) < .04) & (np.abs(c[:, 1]) < .04)] = ''
    return r, ob
def netezeste(v, grade):
    """normale noi: media fetelor vecine care fac un unghi mai mic decat pragul"""
    t = v.reshape(-1, 3, 3); fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); fu = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12); d = np.ptp(v, 0).max(); _, inv = np.unique(np.round(v / d * 20000), axis=0, return_inverse=True); inv = inv.ravel()
    ordine = np.argsort(inv, kind='stable'); lim = np.append(np.nonzero(np.diff(np.append(-1, inv[ordine])))[0], len(inv)); r = np.empty_like(v); cs = math.cos(math.radians(grade))
    for a, b in zip(lim[:-1], lim[1:]): i = ordine[a:b]; f = i // 3; k = (fu[f] @ fu[f].T) > cs; r[i] = k.astype(float) @ fn[f]
    return r
for o in [x for x in bpy.data.objects if x.type == 'MESH']:
    if o.name in K.get('scot', []) or not len(o.data.polygons): continue
    if o.name in ratii:                                            # varfurile duble trebuie lipite inainte de simplificare
        m = o.modifiers.new('w', 'WELD'); m.merge_threshold = 1e-4
    q = scoate_plasa(o, ratii.get(o.name)); 
    if not q: continue
    if K.get('cls'):
        if K.get('netezeste'):
            nn = netezeste(q['v'], K['netezeste']); sg = np.sign((nn * q['n']).sum(1)); q['n'] = nn * np.where(sg == 0, 1, sg)[:, None]
        v3 = q['v'].reshape(-1, 3, 3); g = sudeaza(q['v'], None); ug, gi, gn = np.unique(g, return_inverse=True, return_counts=True); a_ = np.full((len(ug), 3), 1e9); c_ = -a_
        np.minimum.at(a_, gi, v3.min(1)); np.maximum.at(c_, gi, v3.max(1)); M_ = np.array([m.name for m in o.data.materials])[q['mi']]; assert len(set(M_)) == 1
        mm, ob = globals()['cls_' + K['cls']](o.name, M_[0], v3, q['uv'].reshape(-1, 3, 2), g, a_[gi], c_[gi], gn[gi]); q['v'], q['n'] = ROT(q['v']), ROT(q['n'])
        for m, b_ in {(x, y) for x, y in zip(mm, ob) if x}:
            i = (np.nonzero((mm == m) & (ob == b_))[0][:, None] * 3 + np.arange(3)).ravel(); B.append(dict(v=q['v'][i], n=q['n'][i], uv=q['uv'][i], f=np.arange(len(i)).reshape(-1, 3), m=m, o=b_))
        continue
    q['v'], q['n'] = ROT(q['v']), ROT(q['n']); gr = np.zeros(len(q['mi']), int)
    if K.get('insule'):
        P = np.arange(q['nv'])
        def rad(x):
            while P[x] != x: P[x] = P[P[x]]; x = P[x]
            return x
        for a, b, c in q['vi']: ra = rad(a); P[rad(b)] = ra; P[rad(c)] = ra
        gr = np.array([rad(a) for a in q['vi'][:, 0]])
    for g in np.unique(gr):
        for m in np.unique(q['mi'][gr == g]):
            t = np.nonzero((gr == g) & (q['mi'] == m))[0]; i = (t[:, None] * 3 + np.arange(3)).ravel(); B.append(dict(v=q['v'][i], n=q['n'][i], uv=q['uv'][i], f=np.arange(len(i)).reshape(-1, 3), m=K.get('mat_ob', {}).get(o.name) or K['mat'][o.data.materials[m].name][0], o=o.name))
if 'roata_zona' in K:                                              # din piesele rotilor ramane numai roata din spate dreapta
    ob, (x0, x1) = K['roata_zona']; ob = ob.split()
    for b in [b for b in B if b['o'] in ob]:
        t = b['v'][b['f']].mean(1); k = (t[:, 0] > x0) & (t[:, 0] < x1) & (t[:, 1] < 0); i = b['f'][k].ravel(); b.update(v=b['v'][i], n=b['n'][i], uv=b['uv'][i], f=np.arange(len(i)).reshape(-1, 3))
    B = [b for b in B if len(b['f'])]
if K.get('tip') == 'elicopter': exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/elicopter.py').read(), 'elicopter.py', 'exec')); sys.exit()
X = np.vstack([b['v'] for b in B]); lo, hi = X.min(0), X.max(0); 
if NUME == 'countach': cx = np.vstack([b['v'] for b in B if b['m'] == 'vopsea'])[:, 0]; mij = (cx.min() + cx.max()) / 2
else: mij = (lo[0] + hi[0]) / 2
s = K.get('scara') or K['lung'] / (hi[1] - lo[1]); jos = lo[2]
for b in B: b['v'] = (b['v'] - (mij, (lo[1] + hi[1]) / 2, jos)) * s
if K.get('scara'): 
    for b in B: b['v'][:, 1] += (lo[1] + hi[1]) / 2 * s; b['v'][:, 0] += 0

if NUME.startswith('duster'):                                     # sigla, numele si placuta autorului: insule mici, pe mijloc, la capete
    def sigla(b):
        a, c = b['v'].min(0), b['v'].max(0); m, d = (a + c) / 2, c - a
        return b['o'] in ('Object_9', 'Object_11', 'Object_4', 'Object_8') and abs(m[0]) < .30 and d[0] < .62 and d[2] < .22 and (m[1] > 1.90 and .5 < m[2] < 1.02 or m[1] < -2.10 and .55 < m[2] < 1.30) or b['o'] in ('Object_9', 'Object_8') and abs(m[0]) < .1 and m[1] < -2.05 and 1.0 < m[2] < 1.3 and .5 < d[0] < 1.3 and d[2] < .25
    if os.environ.get('LISTA'):
        for b in B:
            if sigla(b): print('SIGLA', b['o'], len(b['f']), b['v'].min(0).round(2).tolist(), b['v'].max(0).round(2).tolist())
    for b in B:
        if sigla(b) and b['v'][:, 0].max() > .4: b['m'] = 'vopsea'          # bara cu numele: ramane, in culoarea caroseriei
    B = [b for b in B if b['m'] == 'vopsea' or not sigla(b)]
    for b in B:                                                    # sigla din grila: se taie si se acopera cu negru
        a, c = b['v'].min(0), b['v'].max(0)
        if b['o'] == 'Object_9' and len(b['f']) > 800:
            k = np.abs(b['v'][b['f']].mean(1)[:, 0]) > .085; q = b['v'][b['f'][~k]].reshape(-1, 3); i = b['f'][k].ravel(); b.update(v=b['v'][i], n=b['n'][i], uv=b['uv'][i], f=np.arange(len(i)).reshape(-1, 3)); GRILA = piese.cutie(-.095, .095, q[:, 1].min() - .02, np.percentile(q[:, 1], 45), q[:, 2].min(), q[:, 2].max())
# ---- roti
def cutia(L): v = np.vstack([b['v'] for b in L]); return v.min(0), v.max(0)
roti = []
if 'roti' in K:
    gr = K['roti'] if isinstance(K['roti'], list) else [g.split() for g in K['roti'].split('|')]                # ordine: oricare; se aseaza dupa pozitie
    for i in range(4): roti.append([b for b in B if b['o'] in [g[i] for g in gr]])
elif K.get('remorca'):                                             # patru perechi de roti: insulele din jurul fiecarui ax
    for y in (-257.6, -374.6):
        yy = y * s
        for sx in (1, -1):
            L = []
            for b in B:
                a, c = b['v'].min(0), b['v'].max(0); m = (a + c) / 2
                if b['o'].endswith('lambert2_0') and a[1] > yy - .60 * s * 100 and c[1] < yy + .60 * s * 100 and (a[0] if sx > 0 else -c[0]) > .33 * s * 100 and c[2] < 1.12 * s * 100: L.append(b)
            roti.append(L)
elif K.get('roti_insule'):
    for sx in (1, -1):
        for y in (1, -1):
            L = [];
            for b in B:
                a, c = b['v'].min(0), b['v'].max(0); m = (a + c) / 2
                if b['o'] == 'Object_8' and a[0] * sx > .60 * s if sx > 0 else b['o'] == 'Object_8' and c[0] * sx > .60 * s:
                    if m[1] * y > 0 and c[2] < .80 * s and c[2] - a[2] < .76 * s and c[1] - a[1] < .76 * s and abs(m[2] - .365 * s) < .06 * s: L.append(b)
            roti.append(L)
else:
    ob, (x0, x1) = K['roata_zona']; roti = [[b for b in B if b['o'] in ob.split()]]
assert all(roti), [len(r) for r in roti]
rid = {id(b) for r in roti for b in r}; info = []
for r in roti: a, c = cutia(r); info.append(((a + c) / 2, (c[2] - a[2]) / 2)); 
print('roti', [(i[0].round(3).tolist(), round(i[1], 3)) for i in info])
if len(roti) == 1:                                                 # Lamborghini: roata din spate dreapta, folosita peste tot; axa din fata masurata pe model
    c, ra = info[0]; ax = [(abs(c[0]), y * s) for y in ()]; cy = K.get('axe') or None
    yf = (2.77 - (lo[1] + hi[1]) / 2) * s; yr = c[1]; xr = abs(c[0]); axe = [(xr, yf), (xr, yr)]
elif K.get('remorca'): axe = [info[0][0], info[2][0]]
else:
    f = [i[0] for i in info if i[0][1] > 0]; r = [i[0] for i in info if i[0][1] < 0]; axe = [(np.mean([abs(p[0]) for p in f]), np.mean([p[1] for p in f])), (np.mean([abs(p[0]) for p in r]), np.mean([p[1] for p in r]))]
sab = roti[0] if 'spate_dubla' in K or K.get('remorca') else max(roti, key=lambda r: (cutia(r)[0][0] + cutia(r)[1][0]) + (.01 * (cutia(r)[0][1] + cutia(r)[1][1]) if len(roti) > 1 else 0)); 
if K.get('roata_stanga'): sab = [dict(b, v=b['v'] * (-1, -1, 1), n=b['n'] * (-1, -1, 1)) for b in min(roti, key=lambda r: cutia(r)[0][0])]     # cele din dreapta au normalele intoarse in fisier
a, c = cutia(sab); cc = (a + c) / 2; kr = K['raza'] / ((c[2] - a[2]) / 2); ZJ = -K['z']; zr = (c[2] - a[2]) / 2
print('scara', round(s, 3), 'axe', np.round(axe, 3).tolist(), 'roata x', round(kr, 3))
G = lambda v: np.asarray(v, float) + (0, 0, ZJ + K['raza'] - zr)    # corpul urca atat cat creste roata
MAT = {k: v for k, v in dict(K['mat'].values()).items()}; MAT.update(K.get('mat2', {}))
MAT.update(albastru=((40, 95, 255, 255), None, .25, .6), girosticla=((30, 80, 245, 135), None, .35, .7), gri=((190, 195, 200, 255), None, .2, .5), negrup=NEGRU, placa=((255, 255, 255, 255), 'urban_placa', 0, .1), numar=((255, 255, 255, 255), 'carplate', 0, 0))
corp = [b for b in B if id(b) not in rid]; parti = {}
if K.get('parti'):
    for k, o in K['parti'].items(): parti[k] = [b for b in corp if b['o'] in o.split()]
elif K.get('insule'):
    # usile: insule laterale care incap in conturul usii
    for k, sx, y0, y1 in (('door_rf', 1, -.50, .80), ('door_lf', -1, -.50, .80), ('door_rr', 1, -1.33, -.33), ('door_lr', -1, -1.33, -.33)):
        parti[k] = []
        for b in corp:
            a, c = b['v'].min(0) / s, b['v'].max(0) / s; yo = (lo[1] + hi[1]) / 2; a1, c1 = a[1] + yo, c[1] + yo
            if (a[0] if sx > 0 else -c[0]) > .495 and a1 > y0 and c1 < y1 and a[2] > .36 and c[2] < 1.60 and (c1 - a1 < .9 or c[2] - a[2] > .5) and b['o'] != 'Object_8': parti[k].append(b)
    print('usi', {k: (len(v), sum(len(b['f']) for b in v)) for k, v in parti.items()})
pid = {id(b) for v in parti.values() for b in v}; corp = [b for b in corp if id(b) not in pid]

# ---- vopseaua politiei: colantarea se citeste direct din proiectii (un atlas)
ATLAS = {}
if K.get('politie'):
    M = json.load(open(COL + '/marimi.json')); C = {k: np.fromfile(f'{COL}/{k}.rgba', np.uint8).reshape(h, l, 4) for k, (l, h) in M.items()}
    DS = K.get('desen', {}); LA, HA = 2048, DS.get('HA', 1024); at = np.full((HA, LA, 4), 236, np.uint8); loc = DS.get('loc') or {'dreapta': (0, 0, 1380, 480), 'stanga': (0, 512, 1380, 480), 'sus': (1400, 0, 440, 1012), 'fata': (1856, 0, 184, 148), 'spate': (1856, 160, 184, 148)}
    for k, (x, y, l, h) in loc.items():
        i = bpy.data.images.new(k, C[k].shape[1], C[k].shape[0], alpha=True); i.pixels.foreach_set((C[k][::-1].astype(np.float32) / 255).ravel()); i.scale(l, h); p = np.empty(l * h * 4, np.float32); i.pixels.foreach_get(p); at[y:y + h, x:x + l] = np.clip(p.reshape(h, l, 4)[::-1] * 255 + .5, 0, 255)
    ATLAS[DS.get('tex', 'ds_politie')] = at; MAT['vopsea'] = ((255, 255, 255, 255), DS.get('tex', 'ds_politie'), .16, .5); yo = 0; q_ = np.vstack([b['v'] for b in corp + [x for v in parti.values() for x in v] if b['m'] == 'vopsea']); print('corp vopsit', q_.min(0).round(2), q_.max(0).round(2))
    for b in corp + [x for v in parti.values() for x in v]:
        if b['m'] != 'vopsea': continue
        v = b['v'] / (1 if DS else 1.08); uv = np.zeros((len(v), 2))
        for t in b['f']:
            p = v[t]; n = np.cross(p[1] - p[0], p[2] - p[0]); n = n / (np.linalg.norm(n) + 1e-12); n = n if np.dot(n, b['n'][t].mean(0)) > 0 else -n; mz = p.mean(0)
            k = ('dreapta' if n[0] > 0 else 'stanga') if abs(n[0]) > .55 else 'sus' if n[2] > .55 else 'fata' if mz[1] > 0 else 'spate'
            if DS:                                                 # colantare desenata pe masura masinii, in metri
                L_, H_, W_ = DS['L'], DS['H'], DS['W']; y, z = p[:, 1] - DS['yc'], p[:, 2]
                if k in ('dreapta', 'stanga'): u = np.column_stack([.5 + (y if k == 'dreapta' else -y) / L_, 1 - z / H_])
                elif k == 'sus': u = np.column_stack([.5 + p[:, 0] / W_, .5 - y / L_])
                else: u = np.column_stack([.5 + (-p[:, 0] if k == 'fata' else p[:, 0]) / W_, 1 - z / H_])
                x, yy, l, h = loc[k]; u = np.clip(u, .003, .997); uv[t] = (np.array([x, yy]) + u * (l, h)) / (LA, HA); continue
            z = p[:, 2] - .13; y = p[:, 1] * (4.45 / 4.23)           # Dusterul este mai inalt si mai scurt decat Loganul pe care s-a desenat
            if k in ('dreapta', 'stanga'): u = np.column_stack([(y + 2.3) / 4.6 if k == 'dreapta' else (2.3 - y) / 4.6, 1 - z / 1.6])
            elif k == 'sus': u = np.column_stack([(p[:, 0] + 1) / 2, (2.3 - y) / 4.6])
            else: u = np.column_stack([(1 - p[:, 0]) / 2 if k == 'fata' else (p[:, 0] + 1) / 2, 1 - z / 1.6])
            x, yy, l, h = loc[k]; u = np.clip(u, .004, .996); uv[t] = (np.array([x, yy]) + u * (l, h)) / (LA, HA)
        b['uv'] = uv

# ---- adaugiri: placute, rampa
def raza_y(z, s_):
    V = np.vstack([b['v'][b['f']].reshape(-1, 3) for b in corp + parti.get('boot', [])]); t = BVHTree.FromPolygons([tuple(p) for p in V], np.arange(len(V)).reshape(-1, 3).tolist()); r = []
    for x in (-.24, -.12, 0, .12, .24):
        for dz in (-.05, 0, .05):
            h = t.ray_cast(Vector((x, 6 * s_, z + dz)), Vector((0, -s_, 0))); r += [h[0][1]] if h[0] else []
    return max(r) if s_ > 0 else min(r)
ad = []
if K['placi']:
    for z, sg in zip(K['placi'], (1, -1)):
        z *= 1; y = raza_y(z, sg); print('placa', sg, round(y, 3)); ad += piese.placa(y + sg * .012, z, sg)
if K.get('politie'):
    V = np.vstack([b['v'] for b in corp if b['m'] in ('vopsea', 'parti')]); ry = K.get('rampa_y', .05); q = V[(abs(V[:, 1] - ry) < .25) & (abs(V[:, 0]) < .3)]; zt = q[:, 2].max(); mx = V[(abs(V[:, 1] - ry) < .2)][:, 2].max(); d = np.array([0, ry - piese.Y, max(zt + .10, mx + .02) - piese.Z]); print('plafon', round(zt, 3), round(mx, 3)); ad += [dict(q, v=q['v'] + d) for q in piese.rampa()]
if NUME.startswith('duster'): ad.append(dict(GRILA, m='negrup'))
for q in ad: q['m'] = {'negru': 'negrup'}.get(q['m'], q['m'])
ORD = [k for k in MAT if MAT[k][0][3] == 255 and 'sticla' not in k] + [k for k in MAT if MAT[k][0][3] < 255 or 'sticla' in k]
mo = comun.Model(K['model'], {k: MAT[k] for k in ORD}); g = lambda L: [dict(b, v=G(b['v'])) for b in L]
r0 = mo.cadru(K['model'], -1); vb = np.vstack([b['v'] for b in corp]); l0, l1 = vb.min(0), vb.max(0); lat = (l1[0] - l0[0]) / 2; H = l1[2]
for n, p in (('engine', (0, l1[1] - .6, H * .5)), ('exhaust', (-.45, l0[1] + .05, .28)), ('headlights', (lat * .72, l1[1] - .10, H * .45)), ('taillights', (lat * .74, l0[1] + .06, H * .52)), ('ped_frontseat', K.get('sofer') or (.38, .05 if NUME != 'countach' else -.05, H * .40)), ('ped_backseat', (.42, -.85, H * .42)), ('ped_arm', (-lat * .86, .25, H * .58)), ('petrolcap', (lat * .95, l0[1] + 1.0, H * .52))): mo.cadru(n, r0, G(p))
R = {}; SUS = (1 - 1 / (4 * K['susp'][0])) * (K['susp'][1] - K['susp'][2]) - K['susp'][1] if 'susp' in K else 0; print('suspensie', round(SUS, 3))   # CAutomobile::SetupSuspensionLines
if K.get('remorca'): axe = [info[0][0][:2], info[2][0][:2]]
for n, sx, i in ((('wheel_lm_dummy', -1, 0), ('wheel_lb_dummy', -1, 1), ('wheel_rb_dummy', 1, 1), ('wheel_rm_dummy', 1, 0)) if K.get('remorca') else (('wheel_lf_dummy', -1, 0), ('wheel_lb_dummy', -1, 1), ('wheel_rb_dummy', 1, 1), ('wheel_rf_dummy', 1, 0))): R[n] = mo.cadru(n, r0, (sx * axe[i][0], axe[i][1], ZJ + K['raza'] + SUS))
mo.pune(mo.cadru('wheel', R.get('wheel_rf_dummy', R['wheel_rb_dummy'])), [dict(b, v=(b['v'] - cc) * kr) for b in sab])
c0 = mo.cadru('chassis_dummy', r0); mo.pune(mo.cadru('chassis', c0), g(corp + ad))
if K.get('remorca'):                                               # locul in care se prinde de camion si picioarele de sprijin
    mo.cadru('misc_a', c0, G((0, l1[1] - .95, 1.06)))
if K.get('extra'):                                                 # taxiul din joc cere doua piese optionale; ale noastre sunt ascunse in caroserie
    for i in (1, 2): mo.pune(mo.cadru(f'extra{i}', c0), g([dict(piese.cutie(-.02, .02, -.02, .02, .45, .49), m='negrup')]))
def lovit(L, k, sem):
    z = np.random.RandomState(sem).uniform(0, 6.28, 4); r = []
    for q in L: v = q['v'].copy(); d = .022 * np.sin(v[:, 1] * 9 + z[0]) * np.sin(v[:, 2] * 8 + z[1]) + .014 * np.sin(v[:, 1] * 17 + z[2]) * np.sin(v[:, 2] * 15 + z[3]); v[:, k] -= d * (np.sign(v[:, k]) if k == 0 else 1); r.append(dict(q, v=v))
    return r
for i, (k, L) in enumerate(parti.items()):
    if not L: continue
    p = K['bal'][k.replace('_l', '_r')] if k != 'boot' else K['bal'][k]; p = np.array(p) * (1.08 if NUME.startswith('duster') else 1); p = p * ((-1, 1, 1) if '_l' in k else 1); p = G(p); d = mo.cadru(k + '_dummy', c0, p); mo.pune(mo.cadru(k + '_ok', d), g(L), p); mo.pune(mo.cadru(k + '_dam', d), g(lovit(L, 2 if k == 'boot' else 0, i)), p)
# varianta de departare
L = corp + [b for v in parti.values() for b in v]; V = np.vstack([b['v'] for b in L]); mt = [m for m in mo.MAT if any(b['m'] == m for b in L)]; me = bpy.data.meshes.new('v'); off = np.cumsum([0] + [len(b['v']) for b in L[:-1]]); F = np.vstack([b['f'] + o for b, o in zip(L, off)]); me.from_pydata(G(V).tolist(), [], F.tolist())
for m in mt: me.materials.append(bpy.data.materials.new(m))
me.polygons.foreach_set('material_index', np.concatenate([[mt.index(b['m'])] * len(b['f']) for b in L])); me.uv_layers.new().data.foreach_set('uv', (np.vstack([b['uv'] for b in L])[F.ravel()] * (1, -1) + (0, 1)).ravel()); o = bpy.data.objects.new('v', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('w', 'WELD'); m.merge_threshold = .002; q = scoate_plasa(o, min(.97, 2400 / len(F)))
mo.pune(mo.cadru('chassis_vlo', c0), [dict(v=q['v'][(t[:, None] * 3 + np.arange(3)).ravel()], n=q['n'][(t[:, None] * 3 + np.arange(3)).ravel()], uv=q['uv'][(t[:, None] * 3 + np.arange(3)).ravel()], f=np.arange(len(t) * 3).reshape(-1, 3), m=mt[i]) for i in range(len(mt)) for t in [np.nonzero(q['mi'] == i)[0]] if len(t)])
n = mo.scrie(f'{OUT}/{K["model"]}.dff', comun.coliziune(K['model'], G(np.vstack([b['v'] for b in corp + [x for v in parti.values() for x in v]]))))

# ---- texturi
def alba(mat, lat):
    """textura vopselei: vopseaua autorului devine alba, ca jocul sa o coloreze; restul ramane, in tonuri de gri"""
    p = textura_mat(mat, lat); l = p[..., :3].mean(-1); d = np.abs(p[..., :3] - np.array(K['vop'])).max(-1); k = np.clip(1.6 - d / (40 if sum(K['vop']) > 300 else 12), 0, 1); w = np.clip(l / np.mean(K['vop']), 0, 1.06) * 240; r = np.where(k > 0, k * w + (1 - k) * l, l); return np.dstack([r, r, r, np.full_like(r, 255)])
TX = [comun.textura(k, alba(m, l)) for k, (m, l) in K.get('tv', {}).items()] + [comun.textura(MAT[k][1], textura_mat(m, l), 'sticla' in k) for k, (m, l) in K.get('tx', {}).items()] + [comun.textura(k, v.astype(np.float32)) for k, v in ATLAS.items()] + [comun.textura(k, np.fromfile(f'{SURSE}/{k}.rgba', np.uint8).reshape(h, l, 4), True) for k, (l, h) in K.get('rgba', {}).items()] + [comun.textura(k, np.fromfile(f'{SURSE}/{k}.rgba', np.uint8).reshape(h, l, 4)) for k, (l, h) in K.get('rgba_opac', {}).items()]
if K['placi']: im = bpy.data.images.load(os.path.dirname(os.path.abspath(__file__)) + '/placa.png'); p = np.empty(256 * 64 * 4, np.float32); im.pixels.foreach_get(p); TX.append(comun.textura('urban_placa', p.reshape(64, 256, 4)[::-1] * 255))
if not TX: TX.append(comun.textura('urban_gol', np.full((8, 8, 4), 128.)))
comun.scrie_txd(f'{OUT}/{K["model"]}.txd', TX); print('GATA', K['model'], 'dff', n // 1024, 'KB txd', os.path.getsize(f'{OUT}/{K["model"]}.txd') // 1024, 'KB', mo.fete)
