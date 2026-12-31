"""blender -b -P poza.py -- <folder> <iesire.png> unghi inaltime distanta"""
import bpy, sys, os, math, pickle; import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; import piese
a = sys.argv[sys.argv.index('--') + 1:]; O = a[0]; P = pickle.load(open(O + '/piese.pkl', 'rb')); ug, inal, dist = map(float, a[2:5])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = {}
def mat(n, cul=(1, 1, 1), img=None, asp=.35, alfa=None, coat=0, met=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*cul, 1); b.inputs['Roughness'].default_value = asp; b.inputs['Coat Weight'].default_value = coat; b.inputs['Metallic'].default_value = met
    if img: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{O}/{img}.png'); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    if alfa == 'img': m.node_tree.links.new(t.outputs[1], b.inputs['Alpha'])
    elif alfa is not None: b.inputs['Alpha'].default_value = alfa
    M[n] = m
mat('ext', img='ext', asp=.3, coat=.5); mat('int', img='int', asp=.8); mat('sticla', img='sticla', asp=.03, alfa='img'); mat('albastru', (.005, .06, .8), asp=.1, coat=1); mat('gri', (.6, .62, .65), asp=.2); mat('negru', (.015, .015, .017), asp=.5); mat('placa', img='placa'); mat('numar', alfa=0)
def pune(q):
    me = bpy.data.meshes.new('m'); me.from_pydata(q['v'].tolist(), [], q['f'].tolist()); me.materials.append(M[q['m']]); l = me.uv_layers.new(); u = q['uv']
    for lp in me.loops: l.data[lp.index].uv = (u[lp.vertex_index][0], 1 - u[lp.vertex_index][1])
    for p in me.polygons: p.use_smooth = True
    me.normals_split_custom_set_from_vertices((q['n'] / (np.linalg.norm(q['n'], axis=1, keepdims=True) + 1e-9)).tolist()); sc.collection.objects.link(bpy.data.objects.new('o', me))
for L in P.values(): [pune(q) for q in L]
for q in piese.rampa() + piese.placa(*piese.PF) + piese.placa(*piese.PS): pune(q)
g = bpy.data.meshes.new('g'); g.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('g', g)); m = bpy.data.materials.new('sol'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .16, .165, 1); g.materials.append(m)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree.nodes.new('ShaderNodeTexSky'); t.sun_elevation = math.radians(40); t.sun_rotation = math.radians(ug + 200); t.sun_intensity = .25; w.node_tree.links.new(t.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .22
c = bpy.data.cameras.new('c'); c.lens = 50; co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; u = math.radians(ug); co.location = (dist * math.sin(u), dist * math.cos(u), inal); co.rotation_euler = (Vector((0, 0, .74)) - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = 900, 480; sc.render.filepath = os.path.abspath(a[1]); bpy.ops.render.render(write_still=True)
