# Figuren auf Brücken aus freien Museumsscans (Statens Museum for Kunst, CC0): stehen aufrecht, Füße bei 0, drei Feinheiten, Normalen aus dem vollen Scan, Schmutz in den Falten als Eckenfarbe.
# Aufruf: blender -b --factory-startup -P bruecke_figuren.py -- <Scanordner> <Ausgabe.glb> <Bildordner>
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector
SCAN, AUS, BILD = [os.path.abspath(p) for p in sys.argv[sys.argv.index('--') + 1:][:3]]
# Name, Scan, Höhe in Metern, Drehung um die Hochachse in Grad, gespiegelt
FIG = [('heiliger1', 'kas1221', 2.8, 0, 0), ('heiliger2', 'kas396', 2.8, 0, 0), ('heiliger3', 'kas199', 2.7, 0, 0), ('heiliger4', 'kas252', 2.65, 0, 0), ('gruppe1', 'kas2362', 2.75, 0, 0), ('gruppe2', 'kas2362', 2.75, 0, 1)]
STUFEN = (3600, 1300, 260)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; fertig = []; quellen = {}
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'; sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = .55; STEIN = bpy.data.materials.new('stein')

def aktiv(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
for name, scan, hoch, dreh, spiegel in FIG:
    p = os.path.join(SCAN, scan, 'modell.stl'); bpy.ops.wm.stl_import(filepath=p); o = bpy.context.selected_objects[0]; aktiv(o); quellen[name] = json.load(open(os.path.join(SCAN, scan, 'meta.json'), encoding='utf8'))
    b = [Vector(c) for c in o.bound_box]; lo = Vector((min(c[i] for c in b) for i in range(3))); hi = Vector((max(c[i] for c in b) for i in range(3))); d = hi - lo; print(name, scan, 'Maße', [round(v, 2) for v in d], len(o.data.polygons), 'Dreiecke')
    if d.y > d.z * 1.1: o.data.transform(__import__('mathutils').Matrix.Rotation(math.pi / 2, 4, 'X'))
    m = o.data; v = [q.co for q in m.vertices]; zs = [q.z for q in v]; z0, z1 = min(zs), max(zs); k = hoch / (z1 - z0); unten = [q for q in v if q.z < z0 + (z1 - z0) * .06]; cx = (min(q.x for q in unten) + max(q.x for q in unten)) / 2; cy = (min(q.y for q in unten) + max(q.y for q in unten)) / 2
    from mathutils import Matrix
    if spiegel: m.transform(Matrix.Scale(-1, 4, (1, 0, 0))); m.flip_normals(); cx = -cx
    m.transform(Matrix.Rotation(math.radians(dreh), 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation((-cx, -cy, -z0)))
    # Aus dem Scan eine geschlossene Haut machen, sonst zerfällt sie beim Verkleinern
    aktiv(o); q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .013; q.use_smooth_shade = True; bpy.ops.object.modifier_apply(modifier='r'); q = o.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); o.data.validate(); print('   Haut', len(o.data.polygons))
    def dez(ob, ziel):
        n = len(ob.data.polygons)
        if n > ziel: q = ob.modifiers.new('d', 'DECIMATE'); q.ratio = ziel / n; aktiv(ob); bpy.ops.object.modifier_apply(modifier='d')
    dez(o, 160000); bpy.ops.object.shade_smooth()
    # Falten dunkel, Kanten hell
    aktiv(o); o.data.color_attributes.new('Schatten', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color_index = 0; o.data.color_attributes.render_color_index = 0; o.data.materials.clear(); o.data.materials.append(STEIN); bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    c = o.data.color_attributes[0].data; w = np.empty(len(c) * 4, np.float32); c.foreach_get('color', w); w = w.reshape(-1, 4); a = np.clip(w[:, 0], 0, 1); a = .22 + .86 * a ** 1.35; w[:, :3] = np.clip(a, 0, 1)[:, None]; w[:, 3] = 1; c.foreach_set('color', w.ravel()); print('   Schatten', float(a.min()), float(a.mean()))
    for i, ziel in enumerate(STUFEN):
        c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c); c.name = c.data.name = f'{name}_{i}'; dez(c, ziel); c.data.validate(); c.data.materials.clear(); aktiv(c); bpy.ops.object.shade_smooth()
        t = c.modifiers.new('n', 'DATA_TRANSFER'); t.object = o; t.use_loop_data = True; t.data_types_loops = {'CUSTOM_NORMAL'}; t.loop_mapping = 'POLYINTERP_NEAREST'
        if i < 2: aktiv(c); bpy.ops.object.modifier_apply(modifier='n')
        else: c.modifiers.clear()
        c.hide_render = True; fertig.append(c); print('  ', c.name, len(c.data.polygons))
    o.hide_render = True; o.location.x = 100; quelle = o
# Vorschau: alle nebeneinander, grau, von vorn und von der Seite
os.makedirs(BILD, exist_ok=True); sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'VERTEX'; sc.render.resolution_x = 1400; sc.render.resolution_y = 520
cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 12.4
for i, c in enumerate(fertig): c.location = ((i // 3) * 2 - 5, 0, 0); c.hide_render = i % 3 != 0
for n, (ort, rot) in {'vorn': ((0, -20, 1.4), (math.pi / 2, 0, 0)), 'hinten': ((0, 20, 1.4), (math.pi / 2, 0, math.pi))}.items(): cam.location = ort; cam.rotation_euler = rot; sc.render.filepath = os.path.join(BILD, f'figuren-{n}.png'); bpy.ops.render.render(write_still=True)
for c in fertig: c.location = (0, 0, 0); c.hide_render = False
bpy.ops.object.select_all(action='DESELECT')
for c in fertig: c.select_set(True)
bpy.ops.export_scene.gltf(filepath=AUS, export_format='GLB', use_selection=True, export_yup=True, export_materials='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
json.dump({k: {'quelle': q['quelle'], 'lizenz': q['lizenz'], 'urheber': q['urheber']} for k, q in quellen.items()}, open(os.path.splitext(AUS)[0] + '.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('fertig', os.path.getsize(AUS) // 1024, 'kB')
