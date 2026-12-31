"""Randare de control: blender -b -P poza.py -- model.pkl iesire.png unghi inaltime distanta [folder texturi]"""
import bpy, sys, pickle, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; C = pickle.load(open(a[0], 'rb')); ug, inal, dist = map(float, a[2:5]); tx = a[5] if len(a) > 5 else ''
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
CUL = [(.8, .8, .8), (.015, .015, .017), (.02, .03, .035), (.55, .56, .58), (.75, .78, .8), (.75, .78, .8), (.5, .02, .02), (.5, .02, .02), (.05, .05, .055), (.45, .46, .48), (.012, .012, .012), (.01, .05, .7), (.7, .01, .01), (.02, .02, .022), (.8, .8, .8), (.8, .8, .8), (.8, .35, .02), (.035, .037, .045), (.03, .03, .032), (1, 1, 1)]
IMG = {0: 'politie', 4: 'far', 5: 'far', 6: 'stop', 7: 'stop', 9: 'janta', 13: 'grila', 14: 'placa'}
M = []
for i, c in enumerate(CUL):
    m = bpy.data.materials.new(str(i)); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = {0: .22, 2: .03, 3: .2, 4: .1, 5: .1, 6: .1, 7: .1, 11: .1, 12: .1, 9: .3}.get(i, .6)
    if i in (0, 4, 5, 6, 7, 11, 12): b.inputs['Coat Weight'].default_value = .7
    if i in (3, 9): b.inputs['Metallic'].default_value = .8
    if i == 2: b.inputs['Alpha'].default_value = .62
    if i == 15: b.inputs['Alpha'].default_value = 0
    if tx and i in IMG and os.path.exists(f'{tx}/{IMG[i]}.png'):
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(f'{tx}/{IMG[i]}.png')); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    M.append(m)
def pune(n, P, loc=(0, 0, 0), rz=0):
    v, f, uv, mt = P; me = bpy.data.meshes.new(n); me.from_pydata(v, [], f); [me.materials.append(m) for m in M]; l = me.uv_layers.new()
    for p, m in zip(me.polygons, mt): p.material_index = m; p.use_smooth = True
    for lp in me.loops: u = uv[lp.vertex_index]; l.data[lp.index].uv = (u[0], 1 - u[1])
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.location = loc; o.rotation_euler[2] = rz
    me.set_sharp_from_angle(angle=math.radians(38)); return o
for n, P in C.items():
    if n not in ('wheel', 'vlo'): pune(n, P)
for x, r in ((.795, 0), (-.795, math.pi)):
    for y in (1.36, -1.29): pune('w', C['wheel'], (x, y, .325), r)
g = bpy.data.meshes.new('g'); g.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('g', g); sc.collection.objects.link(o); m = bpy.data.materials.new('sol'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .16, .165, 1); g.materials.append(m)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree.nodes.new('ShaderNodeTexSky'); t.sun_elevation = math.radians(38); t.sun_rotation = math.radians(ug + 200); t.sun_intensity = .25; w.node_tree.links.new(t.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .22
c = bpy.data.cameras.new('c'); c.lens = 50; co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
u = math.radians(ug); co.location = (dist * math.sin(u), dist * math.cos(u), inal); co.rotation_euler = (Vector((0, 0, .72)) - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = 900, 480; sc.render.filepath = os.path.abspath(a[1]); bpy.ops.render.render(write_still=True)
