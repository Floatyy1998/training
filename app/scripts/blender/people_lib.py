# Gemeinsame Werkzeuge für die Menschenfiguren (Rocketbox, MIT). Läuft in Blender 4.5 ohne Fenster.
# Achsen in Blender: z oben, die Figuren schauen nach -y. Maße in Metern.
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix

def args(): return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)

# Knochennamen so, wie die Seite sie erwartet
_MAP = {'Pelvis': 'Pelvis', 'Clavicle': 'Shoulder', 'UpperArm': 'Arm', 'Forearm': 'ForeArm', 'Thigh': 'UpLeg', 'Calf': 'Leg', 'Toe0': 'ToeBase'}
def bone_name(n):
    if not n.startswith('Bip01'): return n.replace(' ', '_')
    r = n[5:].strip()
    if not r: return 'Hips'
    if r[:2] in ('L ', 'R '): return ('Left' if r[0] == 'L' else 'Right') + _MAP.get(r[2:], r[2:]).replace(' ', '')
    return r.replace(' ', '')
FACE = ('Eye', 'Jaw', 'Lip', 'Tongue', 'Mouth', 'Masseter', 'Caninus', 'Cheek', 'yebrow', 'Nose', 'lip')

def load(path):
    """Liest einen Menschen ein. Ergebnis: Gerüst und Netz, Drehung und Maßstab fest eingerechnet, das Gerüst sitzt am Becken"""
    old = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=False, ignore_leaf_bones=False)
    new = [o for o in bpy.data.objects if o not in old]
    arm = next(o for o in new if o.type == 'ARMATURE'); ob = next(o for o in new if o.type == 'MESH' and 'hipoly' in o.name)
    for o in new:
        if o is not arm and o is not ob: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for m in ob.modifiers:
        if m.type == 'ARMATURE': m.object = arm
    return arm, ob

def bone_head(arm, name): return arm.matrix_world @ arm.data.bones[name].head_local

def mat_index(ob, ending): return [i for i, s in enumerate(ob.material_slots) if s.material and s.material.name.endswith(ending)]

def region_from(bm, start_faces, allowed, pred):
    """Alle Flächen, die von start aus über Kanten erreichbar sind, in allowed liegen und pred erfüllen"""
    seen = set(); stack = []
    for f in start_faces:
        if f in allowed and pred(f) and f not in seen: seen.add(f); stack.append(f)
    while stack:
        f = stack.pop()
        for e in f.edges:
            for g in e.link_faces:
                if g not in seen and g in allowed and pred(g): seen.add(g); stack.append(g)
    return seen

def shells(faces):
    """Zusammenhängende Schalen einer Flächenmenge, größte zuerst"""
    faces = set(faces); out = []
    while faces:
        f = next(iter(faces)); sh = {f}; stack = [f]; faces.discard(f)
        while stack:
            g = stack.pop()
            for e in g.edges:
                for h in e.link_faces:
                    if h in faces: faces.discard(h); sh.add(h); stack.append(h)
        out.append(sh)
    return sorted(out, key=len, reverse=True)

def cut(bm, region, co, no, keep_above):
    """Schneidet die Flächen von region an der Ebene durch und wirft die eine Seite weg. Ergebnis: die Ecken auf dem Schnitt"""
    geom = list({v for f in region for v in f.verts}) + list({e for f in region for e in f.edges}) + list(region)
    r = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no, clear_outer=not keep_above, clear_inner=keep_above)
    return [g for g in r['geom_cut'] if isinstance(g, bmesh.types.BMVert)]

def ring(verts, centre, no):
    """Ordnet die Ecken eines Schnitts im Kreis um die Achse"""
    no = no.normalized(); a = no.orthogonal().normalized(); b = no.cross(a)
    return sorted(verts, key=lambda v: math.atan2((v.co - centre).dot(b), (v.co - centre).dot(a)))

def polar(p, centre, no):
    no = no.normalized(); a = no.orthogonal().normalized(); b = no.cross(a); d = p - centre
    return math.atan2(d.dot(b), d.dot(a)), math.hypot(d.dot(a), d.dot(b))

def radius_fn(points, centre, no):
    """Abstand des Schnitts von der Achse als Funktion des Winkels"""
    pr = sorted(polar(p, centre, no) for p in points); ang = np.array([a for a, _ in pr]); rad = np.array([r for _, r in pr])
    ang = np.concatenate([ang - 2 * math.pi, ang, ang + 2 * math.pi]); rad = np.concatenate([rad, rad, rad])
    return lambda a: float(np.interp(a, ang, rad))

def fit_loop(bm, loop, target, deform):
    """Bringt die Ecken eines Schnitts genau auf die Ecken des Gegenstücks (target: Liste aus Ort, Gewichten, Normale).
    Jede Zielecke bekommt genau eine Ecke, überzählige werden verschmolzen, fehlende durch Teilen einer Kante erzeugt."""
    tco = [Vector(t['co']) for t in target]
    near = lambda p: min(range(len(tco)), key=lambda i: (tco[i] - p).length_squared)
    owner = {}
    for v in loop: owner.setdefault(near(v.co), []).append(v)
    # Fehlende Zielecken: die Schnittkante teilen, die am nächsten liegt
    loopset = set(loop)
    for i in range(len(tco)):
        if i in owner: continue
        best = None
        for v in list(loopset):
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in loopset or not e.is_boundary: continue
                d = w.co - v.co; L = d.length_squared
                if L < 1e-12: continue
                t = max(.05, min(.95, (tco[i] - v.co).dot(d) / L)); dist = (v.co + d * t - tco[i]).length
                if best is None or dist < best[0]: best = (dist, e, v, t)
        if best is None: continue
        _, e, v, t = best; _, nv = bmesh.utils.edge_split(e, v, t); loopset.add(nv); owner[i] = [nv]
    out = []
    for i, vs in owner.items():
        keep = vs[0]
        if len(vs) > 1: bmesh.ops.pointmerge(bm, verts=vs, merge_co=tco[i]); keep = next(v for v in vs if v.is_valid)
        keep.co = tco[i]; out.append((keep, target[i]))
    return out

def set_weights(ob, bm, pairs, deform):
    """Gewichte der Nahtecken vom Gegenstück übernehmen, damit die Naht in jeder Haltung dicht bleibt"""
    for v, t in pairs:
        d = v[deform]; d.clear()
        for name, w in t['w'].items():
            g = ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name); d[g.index] = w

def weights_of(ob, v, deform): return {ob.vertex_groups[i].name: round(w, 5) for i, w in v[deform].items() if w > 1e-4}

def merge_groups(ob, into, test):
    """Schiebt die Gewichte aller Gruppen, auf die test zutrifft, in die Gruppe into und löscht sie"""
    tgt = ob.vertex_groups.get(into) or ob.vertex_groups.new(name=into); src = [g for g in ob.vertex_groups if g is not tgt and test(g.name)]
    idx = {g.index for g in src}
    for v in ob.data.vertices:
        s = sum(g.weight for g in v.groups if g.group in idx)
        if s > 0: tgt.add([v.index], s, 'ADD')
    for g in src: ob.vertex_groups.remove(g)

def limit_weights(ob, n=4):
    for v in ob.data.vertices:
        gs = sorted(v.groups, key=lambda g: -g.weight)
        for g in gs[n:]: ob.vertex_groups[g.group].remove([v.index])
        s = sum(g.weight for g in gs[:n]) or 1
        for g in gs[:n]: g.weight = g.weight / s

# ---------- Bilder ----------
def read_image(path):
    """Bild als Zahlenfeld, Zeile 0 ist oben. Farbwerte so, wie sie in der Datei stehen (sRGB)"""
    im = bpy.data.images.load(path, check_existing=False); im.colorspace_settings.name = 'Non-Color'
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()

def write_image(a, path):
    """Schreibt ein Zahlenfeld (Zeile 0 oben, 3 oder 4 Kanäle, 0 bis 1) als PNG"""
    a = np.clip(np.asarray(a, np.float32), 0, 1); h, w = a.shape[:2]
    if a.shape[2] == 3: a = np.concatenate([a, np.ones((h, w, 1), np.float32)], 2)
    im = bpy.data.images.new('aus', w, h, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'STRAIGHT'
    im.pixels.foreach_set(a[::-1].ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)

def resize(a, w, h):
    """Verkleinert oder vergrößert weich (Mittel über Flächen beim Verkleinern)"""
    H, W = a.shape[:2]
    if W % w == 0 and H % h == 0: return a.reshape(h, H // h, w, W // w, -1).mean((1, 3))
    ys = (np.arange(h) + .5) * H / h - .5; xs = (np.arange(w) + .5) * W / w - .5
    y0 = np.clip(np.floor(ys).astype(int), 0, H - 1); y1 = np.clip(y0 + 1, 0, H - 1); x0 = np.clip(np.floor(xs).astype(int), 0, W - 1); x1 = np.clip(x0 + 1, 0, W - 1)
    fy = np.clip(ys - y0, 0, 1)[:, None, None]; fx = np.clip(xs - x0, 0, 1)[None, :, None]
    return (a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx) * (1 - fy) + (a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx) * fy

def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

def raster(tris, N):
    """Maske der Dreiecke (je drei UVs, v zählt von unten) in einem Bild mit N Punkten Kantenlänge, Zeile 0 oben"""
    m = np.zeros((N, N), bool)
    for a, b, c in tris:
        xs = [a[0] * N, b[0] * N, c[0] * N]; ys = [(1 - a[1]) * N, (1 - b[1]) * N, (1 - c[1]) * N]
        x0, x1 = max(0, int(min(xs)) - 1), min(N, int(max(xs)) + 2); y0, y1 = max(0, int(min(ys)) - 1), min(N, int(max(ys)) + 2)
        d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if x1 <= x0 or y1 <= y0 or abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        l1 = ((ys[1] - ys[2]) * (X - xs[2]) + (xs[2] - xs[1]) * (Y - ys[2])) / d; l2 = ((ys[2] - ys[0]) * (X - xs[2]) + (xs[0] - xs[2]) * (Y - ys[2])) / d
        m[y0:y1, x0:x1] |= (l1 >= -.03) & (l2 >= -.03) & (1 - l1 - l2 >= -.03)
    return m

def grow(m, n):
    for _ in range(n): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m

def write_webp(a, path, q=88):
    """Schreibt ein Zahlenfeld (Zeile 0 oben, 3 oder 4 Kanäle) als WebP. Der Alphakanal bleibt unabhängig von der Farbe"""
    a = np.clip(np.asarray(a, np.float32), 0, 1); h, w = a.shape[:2]; alpha = a.shape[2] == 4
    if not alpha: a = np.concatenate([a, np.ones((h, w, 1), np.float32)], 2)
    im = bpy.data.images.new('aus', w, h, alpha=alpha); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'STRAIGHT'
    im.pixels.foreach_set(a[::-1].ravel()); im.filepath_raw = path; im.file_format = 'WEBP'; im.save(quality=q); bpy.data.images.remove(im)

def patch(img, uv, r=4):
    """Mittlere Farbe (linear) eines kleinen Flecks um die Stelle uv (v zählt von unten)"""
    H, W = img.shape[:2]; x = min(W - 1, max(0, int(uv[0] * W))); y = min(H - 1, max(0, int((1 - uv[1]) * H)))
    return np.median(lin(img[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1, :3]).reshape(-1, 3), 0)

def seam_color(v, uvl, img, ok):
    """Farbe des Bildes an einer Nahtecke, etwas ins Innere der angrenzenden Flächen gerückt"""
    cs = []
    for l in v.link_loops:
        if not ok(l.face): continue
        c = sum((x[uvl].uv for x in l.face.loops), Vector((0, 0))) / len(l.face.loops); cs.append(patch(img, l[uvl].uv * .7 + c * .3))
    return np.mean(cs, 0) if cs else None

# ---------- Ansehen ----------
def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
    except Exception as e: print('kein OptiX', e)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = 48; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 48

def stage():
    """Himmel, Sonne und Boden für ein Prüfbild"""
    s = bpy.context.scene; gpu(); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(140); sky.sun_intensity = .12
    nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .3
    s.view_settings.view_transform = 'Standard'; s.view_settings.exposure = -1.6; s.render.film_transparent = False
    bpy.ops.mesh.primitive_plane_add(size=30); g = bpy.context.object; m = bpy.data.materials.new('boden'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.32, .33, .35, 1); g.data.materials.append(m)
    return g

def shot(path, target, dist, az, el, w=900, h=900, lens=70):
    """Prüfbild: Blick auf target aus Richtung az (0 = von vorn, 90 = von links der Figur) und Höhe el in Grad"""
    s = bpy.context.scene; cam = bpy.data.objects.get('kamera')
    if not cam: cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); s.collection.objects.link(cam); s.camera = cam
    cam.data.lens = lens; a, e = math.radians(az), math.radians(el); t = Vector(target)
    cam.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.filepath = path; bpy.ops.render.render(write_still=True)

def skin_material(name, color_path, normal_path=None, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1. if alpha else .62
    if alpha: b.inputs['Specular IOR Level'].default_value = .1
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(color_path); t.image.alpha_mode = 'CHANNEL_PACKED'; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if alpha: nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if normal_path and os.path.exists(normal_path):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(normal_path); n.image.colorspace_settings.name = 'Non-Color'; nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m
