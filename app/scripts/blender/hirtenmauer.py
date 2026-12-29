# Trockenmauer der Andenhirten (Pirca): lose geschichtete Feldsteine ohne Mörtel, drei Stücke (zwei gerade, ein verfallenes Ende), je drei Stufen und ein gemeinsames Bild.
# blender -b --factory-startup -P scripts/blender/hirtenmauer.py -- <Texturordner mit Rock050 und Rock029 (ambientCG, CC0)> [Probebild.png]
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix, noise
arg = sys.argv[sys.argv.index('--') + 1:]; TEX = arg[0]; PROBE = arg[1] if len(arg) > 1 else None; ZIEL = os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'models', 'tiere'); LANG = 2.5
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def stein(r, w, h, d, seed):
    """ein Feldstein: runder Quader, an einigen Seiten flach abgeschlagen, dazu grobe und feine Unebenheit"""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1); o = bpy.context.object; me = o.data; n = len(me.vertices); P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); e = r.uniform(.50, .72); P = np.sign(P) * np.abs(P) ** e
    for _ in range(r.integers(3, 6)): a = r.normal(size=3); a /= np.linalg.norm(a); t = r.uniform(.72, .98); ueber = np.maximum(P @ a - t, 0); P -= ueber[:, None] * a * .92
    P *= np.array([w, d, h]) * .5; V = Vector((seed * 3.7, seed * 1.3, 0)); mal = min(w, h, d)
    N = np.array([noise.noise(Vector(p) * 5.5 + V) * .085 * mal + noise.noise(Vector(p) * 17 + V) * .032 * mal + noise.noise(Vector(p) * 46 + V) * .010 * mal for p in P]); P = P + P / np.maximum(np.linalg.norm(P, axis=1), 1e-6)[:, None] * N[:, None]
    me.vertices.foreach_set('co', P.ravel()); a = me.attributes.new('zufall', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.tile(np.array([r.random(), r.random(), r.random(), 1], np.float32), n)); return o
def stueck(name, seed, hoehe):
    """Steine lagenweise auf beiden Seiten, oben Decksteine quer. hoehe(x): Mauerhöhe"""
    r = np.random.default_rng(seed); L = []; k = 0
    def setz(x, y, z, w, h, d, kipp=.07):
        nonlocal k; k += 1; o = stein(r, w, h, d, seed * 100 + k); o.matrix_world = Matrix.Translation((x, y, z)) @ (Matrix.Rotation(r.normal() * kipp, 4, 'X') @ Matrix.Rotation(r.normal() * kipp, 4, 'Y') @ Matrix.Rotation(r.normal() * kipp * 1.6, 4, 'Z')); L.append(o)
    dick = lambda z: .64 - .24 * z
    for s in (-1, 1):
        z = -.10
        while z < 1.0:
            hl = r.uniform(.12, .21) * (1.15 if z < .3 else 1); x = -LANG / 2 - r.uniform(0, .12)
            while x < LANG / 2 + .04:
                w = r.uniform(.16, .40) * (1.12 if z < .3 else 1); mx = x + w / 2; h = hl * r.uniform(.92, 1.22)
                if z + hl * .8 < hoehe(mx): d = dick(z) * r.uniform(.50, .62); setz(mx, s * (dick(z) / 2 - d / 2 + r.normal() * .014), z + hl / 2, w * 1.07, h * 1.05, d)
                x += w
            z += hl * .96
    x = -LANG / 2 - .05
    while x < LANG / 2: # Decksteine
        w = r.uniform(.24, .50); mx = x + w / 2; H = hoehe(mx)
        if H > .45: setz(mx, r.normal() * .02, H - .01, w * 1.04, r.uniform(.10, .17), dick(H) * r.uniform(1.02, 1.2), .10)
        x += w
    if name == 'ende':
        for _ in range(9): w = r.uniform(.12, .30); setz(r.uniform(.1, LANG / 2 + .25), r.choice([-1, 1]) * r.uniform(.30, .72), .03, w, w * .62, w * .8, .5)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.name = name + '_fein'; print('MAUER', name, k, 'Steine'); return o
def ausgleich(p, ziel=(.205, .180, .143)):
    """Faktor je Farbkanal, der das Mittel eines Bildes auf einen gemeinsamen Steinton bringt"""
    i = bild(p); v = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(v); v = v.reshape(-1, 4)[::7, :3]; return tuple(float(x) for x in np.array(ziel) / (np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)).mean(0))
bild = lambda p, farbe=True: (lambda i: (setattr(i.colorspace_settings, 'name', 'sRGB' if farbe else 'Non-Color'), i)[1])(bpy.data.images.load(p))
def stoff():
    m = bpy.data.materials.new('stein'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.clear(); neu = lambda t, **k: (lambda n: ([setattr(n, a, b) for a, b in k.items()], n)[1])(N.new(t))
    ort, zu = neu('ShaderNodeNewGeometry'), neu('ShaderNodeAttribute', attribute_name='zufall'); vm = neu('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); vm.inputs[1].default_value = (.9, .9, .9); K.new(ort.outputs['Position'], vm.inputs[0]); K.new(zu.outputs['Color'], vm.inputs[2])
    def tx(p, farbe=True): t = neu('ShaderNodeTexImage', projection='BOX', projection_blend=.25, image=bild(p, farbe)); K.new(vm.outputs[0], t.inputs['Vector']); return t
    a, b = tx(f'{TEX}/Rock050/color.jpg'), tx(f'{TEX}/Rock029/color.jpg'); sep = neu('ShaderNodeSeparateColor'); K.new(zu.outputs['Color'], sep.inputs[0])
    def misch(f, x, y, art='MIX'): n = neu('ShaderNodeMix', data_type='RGBA', blend_type=art); [K.new(f, n.inputs[0]) if hasattr(f, 'links') else setattr(n.inputs[0], 'default_value', f)]; [(K.new(q, n.inputs[i]) if hasattr(q, 'links') else setattr(n.inputs[i], 'default_value', q)) for i, q in ((6, x), (7, y))]; return n.outputs[2]
    def rampe(v, *st): n = neu('ShaderNodeValToRGB'); c = n.color_ramp; [c.elements.new(.5) for _ in st[2:]]; [(setattr(e, 'position', p), setattr(e, 'color', (*f, 1))) for e, (p, f) in zip(c.elements, st)]; K.new(v, n.inputs[0]); return n.outputs[0]
    def gleich(t, p): n = neu('ShaderNodeVectorMath', operation='MULTIPLY'); n.inputs[1].default_value = ausgleich(p); K.new(t.outputs[0], n.inputs[0]); return n.outputs[0]
    grund = misch(rampe(sep.outputs[0], (.42, (0, 0, 0)), (.58, (1, 1, 1))), gleich(a, f'{TEX}/Rock050/color.jpg'), gleich(b, f'{TEX}/Rock029/color.jpg')); hs = neu('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .85; K.new(grund, hs.inputs['Color'])
    ton = misch(1., hs.outputs[0], rampe(sep.outputs[1], (0., (.60, .57, .54)), (.35, (.84, .80, .74)), (.7, (1., .96, .88)), (1., (.74, .69, .62))), 'MULTIPLY')
    fl = neu('ShaderNodeTexNoise'); fl.inputs['Scale'].default_value = 9; fl.inputs['Detail'].default_value = 8; fl.inputs['Roughness'].default_value = .68; K.new(vm.outputs[0], fl.inputs['Vector']); ton = misch(rampe(fl.outputs[0], (.60, (0, 0, 0)), (.68, (.55, .55, .55))), ton, (.44, .43, .33, 1))   # Flechten
    ho = neu('ShaderNodeSeparateXYZ'); K.new(ort.outputs['Position'], ho.inputs[0]); ton = misch(rampe(ho.outputs[2], (0., (.75, .75, .75)), (.28, (0, 0, 0))), ton, (.17, .13, .085, 1))   # unten erdig
    bs = neu('ShaderNodeBsdfDiffuse'); K.new(ton, bs.inputs[0]); nb = neu('ShaderNodeBump'); nb.inputs['Strength'].default_value = .5; nb.inputs['Distance'].default_value = .012; q = tx(f'{TEX}/Rock050/disp.jpg', False); K.new(q.outputs[0], nb.inputs['Height']); K.new(nb.outputs[0], bs.inputs['Normal']); aus = neu('ShaderNodeOutputMaterial'); K.new(bs.outputs[0], aus.inputs[0]); return m
ab = lambda name, wie: (lambda o: (o.modifiers.new('m', wie), o)[1])(bpy.data.objects[name])
def nur(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def kopie(o, name): q = o.copy(); q.data = o.data.copy(); q.name = name; sc.collection.objects.link(q); return q
def duenner(o, ziel):
    nur(o); ist = sum(len(p.vertices) - 2 for p in o.data.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, ziel / ist); bpy.ops.object.modifier_apply(modifier='d')
st = stoff(); welle = lambda x, s: .93 + .05 * math.sin(x * 2.1 + s) + .03 * math.sin(x * 5.3 + s * 2); FORM = dict(a=(3, lambda x: welle(x, .4)), b=(8, lambda x: welle(x, 2.2)), ende=(14, lambda x: welle(x, 1.) * max(.0, min(1, (1.05 - x) / 1.5)) + (.0 if x < .9 else -.1))); fein, grob = {}, {}
for i, (k, (seed, h)) in enumerate(FORM.items()):
    o = stueck(k, seed, h); o.data.materials.clear(); o.data.materials.append(st); fein[k] = o; g = kopie(o, k + '_nah'); g.data.materials.clear(); nur(g); m = g.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .016; bpy.ops.object.modifier_apply(modifier='r'); m = g.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 2; bpy.ops.object.modifier_apply(modifier='s')
    import bmesh; bm = bmesh.new(); bm.from_mesh(g.data); teile, rest = [], set(bm.verts)   # innere Hohlräume weg: nur das größte zusammenhängende Stück und lose Steine außen behalten
    while rest:
        s = [rest.pop()]; t = [s[0]]
        while s:
            for e in s.pop().link_edges:
                for v in e.verts:
                    if v in rest: rest.discard(v); s.append(v); t.append(v)
        teile.append(t)
    gr = max(teile, key=len); lo = [min(v.co[a] for v in gr) + .10 for a in range(3)]; hi = [max(v.co[a] for v in gr) - .10 for a in range(3)]
    for t in teile:
        c = sum((v.co for v in t), Vector()) / len(t)
        if t is not gr and all(lo[a] < c[a] < hi[a] for a in range(3)): bmesh.ops.delete(bm, geom=t, context='VERTS')
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -.13 or (f.normal.z < -.75 and f.calc_center_median().z < 0)], context='FACES'); bm.to_mesh(g.data); bm.free(); duenner(g, 2600); g.data.polygons.foreach_set('use_smooth', [True] * len(g.data.polygons)); grob[k] = g
# gemeinsames Bild: alle drei nahen Netze zusammen abwickeln
bpy.ops.object.select_all(action='DESELECT'); [g.select_set(True) for g in grob.values()]; bpy.context.view_layer.objects.active = grob['a']; [g.data.uv_layers.new(name='UVMap') for g in grob.values()]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.006, area_weight=.6); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.006, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; R = 1024; B = {}
for art in ('farbe', 'normal', 'ao'): im = bpy.data.images.new(art, R, R, float_buffer=art != 'farbe'); im.colorspace_settings.name = 'sRGB' if art == 'farbe' else 'Non-Color'; B[art] = im
bm_ = bpy.data.materials.new('back'); bm_.use_nodes = True; kn = bm_.node_tree.nodes.new('ShaderNodeTexImage'); bm_.node_tree.nodes.active = kn; [g.data.materials.append(bm_) for g in grob.values()]
bk = sc.render.bake; bk.use_selected_to_active = True; bk.cage_extrusion = .05; bk.max_ray_distance = .12; bk.margin = 10; bk.use_clear = False; w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = .35
for i, k in enumerate(FORM): # Stücke zum Backen auseinanderrücken
    fein[k].location.y = grob[k].location.y = i * 6
for art, typ, n in (('farbe', 'DIFFUSE', 6), ('normal', 'NORMAL', 6), ('ao', 'AO', 40)):
    kn.image = B[art]; sc.cycles.samples = n; bk.use_pass_direct = bk.use_pass_indirect = False; bk.use_pass_color = True
    for k in FORM: bpy.ops.object.select_all(action='DESELECT'); fein[k].select_set(True); grob[k].select_set(True); bpy.context.view_layer.objects.active = grob[k]; bpy.ops.object.bake(type=typ); print('MAUER gebacken', art, k)
def lies(i): a = np.empty(R * R * 4, np.float32); B[i].pixels.foreach_get(a); return a.reshape(R, R, 4)
F, A = lies('farbe'), lies('ao')[..., :1]; F[..., :3] *= .34 + .66 * np.clip(A, 0, 1) ** .85; F[..., 3] = 1; o = bpy.data.images.new('aus', R, R); o.colorspace_settings.name = 'sRGB'; o.pixels.foreach_set(F.ravel())
def sichern(im, name, q): sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.quality = q; sc.render.image_settings.color_mode = 'RGB'; sc.view_settings.view_transform = 'Raw' if im is not o else 'Standard'; im.filepath_raw = os.path.join(ZIEL, name); im.file_format = 'WEBP'; im.save(filepath=os.path.join(ZIEL, name), quality=q)
nm = bpy.data.images.new('nm', R, R); nm.colorspace_settings.name = 'Non-Color'; N_ = lies('normal'); N_[..., 3] = 1; nm.pixels.foreach_set(N_.ravel()); sichern(o, 'pirca.webp', 86); sichern(nm, 'pirca-normal.webp', 88)
aus = []
for k in FORM:
    fein[k].location.y = grob[k].location.y = 0; grob[k].data.materials.clear(); aus.append(grob[k])
    for s, z in (('mittel', 760), ('fern', 110)): q = kopie(grob[k], f'{k}_{s}'); duenner(q, z); aus.append(q)
bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in aus]; bpy.context.view_layer.objects.active = aus[0]; bpy.ops.export_scene.gltf(filepath=os.path.join(ZIEL, 'pirca.glb'), export_format='GLB', use_selection=True, export_materials='NONE', export_yup=True, export_apply=True, export_tangents=False, export_animations=False)
print('MAUER Dreiecke', {q.name: sum(len(p.vertices) - 2 for p in q.data.polygons) for q in aus}, os.path.getsize(os.path.join(ZIEL, 'pirca.glb')), 'Bytes')
if PROBE: # Probebild: drei nahe Netze mit den gebackenen Bildern neben den feinen
    mm = bpy.data.materials.new('p'); mm.use_nodes = True; nt = mm.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = o; nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95; t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = nm; nn = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t2.outputs[0], nn.inputs['Color']); nt.links.new(nn.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal'])
    for q in aus: q.hide_render = not q.name.endswith('_nah'); (q.data.materials.append(mm), setattr(q, 'location', ({'a': -2.3, 'b': 0, 'ende': 2.3}[q.name[:-4]], 0, 0))) if q.name.endswith('_nah') else None
    for k, q in fein.items(): q.location = ({'a': -2.3, 'b': 0, 'ende': 2.3}[k], 3.4, 0)
    bpy.ops.mesh.primitive_plane_add(size=40); gm = bpy.data.materials.new('g'); gm.diffuse_color = (.2, .2, .1, 1); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .14, .07, 1); bpy.context.object.data.materials.append(gm); l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.2; l.angle = .01; lo_ = bpy.data.objects.new('s', l); lo_.rotation_euler = (math.radians(50), 0, math.radians(-35)); sc.collection.objects.link(lo_); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .65, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    cd = bpy.data.cameras.new('k'); cd.lens = 34; cam = bpy.data.objects.new('k', cd); sc.collection.objects.link(cam); cam.location = (.2, -5.2, 2.3); cam.rotation_euler = (Vector((0, .9, .45)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam; sc.view_settings.view_transform = 'AgX'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.resolution_x = 1500; sc.render.resolution_y = 800; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = PROBE; bpy.ops.render.render(write_still=True)
