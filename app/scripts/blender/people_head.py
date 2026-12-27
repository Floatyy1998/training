# Baut Köpfe für die Figuren: Kopf samt Haaren eines Rocketbox-Menschen, am Hals so abgeschnitten und angepasst,
# dass er dicht auf dem gemeinsamen Körper sitzt (people_body.py muss vorher gelaufen sein).
# Aufruf: blender -b --factory-startup -P people_head.py -- <Rocketbox-Ordner> <Zielordner> <Prüfbild-Ordner oder -> <Name> [Name ...]
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_lib as L

root, out, pics = L.args()[:3]; names = L.args()[3:]
if pics == '-': pics = None

def build(name):
    g = 'f' if 'Female' in name else 'm'; d = os.path.join(root, name); fbx = next(os.path.join(d, f) for f in os.listdir(d) if f.endswith('.fbx'))
    tex = lambda part, kind: next((os.path.join(d, f) for f in os.listdir(d) if f.endswith(f'_{part}_{kind}.tga')), None)
    J = json.load(open(os.path.join(out, f'neck_{g}.json'))); nc, nn = Vector(J['plane']['co']), Vector(J['plane']['no']); target = J['loop']
    L.reset(); arm, ob = L.load(fbx)
    col = L.read_image(tex('head', 'color')); H = col.shape[0]; lin = L.lin(col[..., :3])
    box = lambda u0, v0, u1, v1: lin[int((1 - v1) * H):int((1 - v0) * H), int(u0 * H):int(u1 * H)].reshape(-1, 3)
    skin = np.median(np.concatenate([box(.37, .57, .43, .63), box(.57, .57, .63, .63), box(.46, .34, .54, .4)]), 0)
    bm = bmesh.new(); bm.from_mesh(ob.data); dfm = bm.verts.layers.deform.verify(); uvl = bm.loops.layers.uv.active
    hi = set(L.mat_index(ob, '_head')); oi = set(L.mat_index(ob, '_opacity')); bi = set(L.mat_index(ob, '_body'))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in hi and f.material_index not in oi and f.material_index not in bi], context='FACES')
    headf = {f for f in bm.faces if f.material_index in hi}
    seam = [f for e in bm.edges if any(x in headf for x in e.link_faces) and any(x.material_index in bi for x in e.link_faces) for f in e.link_faces]
    side = lambda p: (p - nc).dot(nn)
    reg = L.region_from(bm, seam, headf, lambda f: any(side(v.co) < 0 for v in f.verts))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in bi], context='FACES')
    reg = {f for f in reg if f.is_valid}
    r = bmesh.ops.bisect_plane(bm, geom=list({v for f in reg for v in f.verts}) + list({e for f in reg for e in f.edges}) + list(reg), dist=1e-6, plane_co=nc, plane_no=nn)
    after = [x for x in r['geom'] if isinstance(x, bmesh.types.BMFace) and x.is_valid]
    bmesh.ops.delete(bm, geom=[f for f in after if side(f.calc_center_median()) < 0], context='FACES')
    loop = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMVert) and x.is_valid and any(e.is_boundary for e in x.link_edges)]
    if len(loop) < 8: bm.free(); return None
    # Halsquerschnitt weich an den Körper angleichen: unten ganz, vier Zentimeter höher gar nicht mehr
    c = sum((Vector(t['co']) for t in target), Vector()) / len(target)
    rt, rd = L.radius_fn([Vector(t['co']) for t in target], c, nn), L.radius_fn([v.co for v in loop], c, nn)
    gap = max(abs(rt(a) - rd(a)) for a in np.linspace(-math.pi, math.pi, 72))
    for v in bm.verts:
        h = side(v.co)
        if h > .04: continue
        a, rad = L.polar(v.co, c, nn)
        if rad > 1.7 * rd(a): continue
        t = max(0., h) / .04; k = 1 - t * t * (3 - 2 * t); f = 1 + (rt(a) / max(rd(a), 1e-4) - 1) * k
        ax = c + nn * (v.co - c).dot(nn); v.co = ax + (v.co - ax) * f
    pairs = L.fit_loop(bm, loop, target, dfm); L.set_weights(ob, bm, pairs, dfm)
    seamco = {tuple(round(x, 5) for x in v.co): Vector(t['n']) for v, t in pairs}
    # Hautfarbe am Hals angleichen: an der Naht genau der Ton des Körpers, fünf Zentimeter höher unverändert.
    # Steht als Farbe je Ecke im Netz, halbiert abgelegt (0.5 = keine Änderung), die Seite rechnet mal zwei
    ti = {id(t): i for i, t in enumerate(target)}; ks = np.ones((len(target), 3)); ratio = skin / np.array(J['skin'])
    for v, t in pairs:
        hc = L.seam_color(v, uvl, col, lambda f: f.material_index in hi)
        if hc is not None and 'c' in t: ks[ti[id(t)]] = np.clip(np.array(t['c']) * ratio / np.maximum(hc, 1e-3), .55, 1.8)
    ks = sum(np.roll(ks, d, 0) * w for d, w in ((-2, 1), (-1, 2), (0, 3), (1, 2), (2, 1))) / 9
    tco = [Vector(t['co']) for t in target]; cl = bm.loops.layers.float_color.new('Col')
    for f in bm.faces:
        for l in f.loops: l[cl] = (.5, .5, .5, 1)
    for v in bm.verts:
        h = side(v.co)
        if h > .055 or not any(f.material_index in hi for f in v.link_faces): continue
        i = min(range(len(tco)), key=lambda i: (tco[i] - v.co).length_squared); t = max(0., h) / .055; w = 1 - t * t * (3 - 2 * t); k = (1 + (ks[i] - 1) * w) / 2
        for l in v.link_loops:
            if l.face.material_index in hi: l[cl] = (k[0], k[1], k[2], 1)
    # Reste unter dem Schnitt (Kragen, Ketten), die nicht zu den Haaren gehören, fallen weg
    for sh in L.shells([f for f in bm.faces if f.material_index in hi]):
        if all(side(v.co) < -.01 for f in sh for v in f.verts): bmesh.ops.delete(bm, geom=list(sh), context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    top = max(v.co.z for v in bm.verts); hair = any(f.material_index in oi for f in bm.faces)
    bm.to_mesh(ob.data); bm.free()
    # Normalen an der Naht vom Körper übernehmen, damit dort kein Knick im Licht steht
    me = ob.data; nrm = [v.normal.copy() for v in me.vertices]
    me.color_attributes.active_color = me.color_attributes['Col']; me.color_attributes.render_color_index = me.color_attributes.find('Col')
    # Haare bestehen aus vielen flachen Blättern: ihre Normalen zeigen vom Schädel weg, dann fällt das Licht wie auf einen Schopf
    mid = Vector(J['head']) + Vector((0, .02, .085)); hv = {i for p in me.polygons if ob.material_slots[p.material_index].material.name.endswith('_opacity') for i in p.vertices}
    for i in hv: nrm[i] = (nrm[i] * .25 + (me.vertices[i].co - mid).normalized() * .75).normalized()
    for v in me.vertices:
        n = seamco.get(tuple(round(x, 5) for x in v.co))
        if n: nrm[v.index] = n
    me.normals_split_custom_set_from_vertices([tuple(n) for n in nrm])
    old = [s.material.name for s in ob.material_slots]
    for p in me.polygons: p.material_index = 0 if old[p.material_index].endswith('_head') else 1
    mh = bpy.data.materials.new('head'); mo = bpy.data.materials.new('hair')
    while len(ob.material_slots) > 2:
        ob.active_material_index = len(ob.material_slots) - 1; bpy.context.view_layer.objects.active = ob; bpy.ops.object.material_slot_remove()
    while len(ob.material_slots) < 2: ob.data.materials.append(None)
    ob.material_slots[0].material = mh; ob.material_slots[1].material = mo
    if not hair:
        ob.active_material_index = 1; bpy.context.view_layer.objects.active = ob; bpy.ops.object.material_slot_remove()
    L.merge_groups(ob, 'Bip01 Head', lambda n: any(k in n for k in L.FACE)); L.limit_weights(ob, 4)
    eye = [list(L.bone_head(arm, n)) for n in ('Bip01 LEye', 'Bip01 REye') if n in arm.data.bones]
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for b in list(arm.data.edit_bones):
        if any(k in b.name for k in L.FACE): arm.data.edit_bones.remove(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in arm.data.bones: b.name = L.bone_name(b.name)
    arm.name = 'Hips'; ob.name = 'head'; me.name = 'head'; ob.parent = arm; ob.matrix_parent_inverse = arm.matrix_world.inverted()

    # ---------- Bilder: Farbe mit Hautmaske im Alphakanal (0.5 = keine Haut, 1 = Haut), Normalen, Haare ----------
    lum = lin @ np.array([.2126, .7152, .0722]); sl = float(skin @ np.array([.2126, .7152, .0722])); chroma = lin / np.maximum(lin.sum(2, keepdims=True), 1e-4); sc = skin / skin.sum()
    dist = np.abs(chroma - sc).sum(2); mask = np.clip(1 - (dist - .05) / .06, 0, 1) * np.clip((lum / sl - .42) / .2, 0, 1)
    vv, uu = np.mgrid[0:H, 0:H]; mask[(vv > .8 * H) & (uu < .33 * H)] = 0  # Augen, Zähne, Zunge unten links
    k = 5; pad = np.pad(mask, k, mode='edge'); mask = sum(pad[k + dy:k + dy + H, k + dx:k + dx + H] for dy in range(-k, k + 1, 2) for dx in range(-k, k + 1, 2)) / 36
    rgba = np.concatenate([col[..., :3], (.5 + .5 * mask)[..., None]], 2)
    base = os.path.join(out, 'head_' + name)
    L.write_image(L.resize(rgba, 1024, 1024), base + '_c.png')
    if tex('head', 'normal'): L.write_image(L.resize(L.read_image(tex('head', 'normal'))[..., :3], 512, 512), base + '_n.png')
    if hair and tex('opacity', 'color'):
        o = L.read_image(tex('opacity', 'color')); L.write_image(L.resize(o, 1024, 1024), base + '_h.png')
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    info = {'id': name, 'g': g, 'skin': [round(float(x), 4) for x in skin], 'hair': bool(hair), 'top': round(top, 4), 'eye': eye, 'tris': tris, 'gap': round(gap, 4)}
    json.dump(info, open(base + '.json', 'w'))
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=base + '.glb', export_format='GLB', use_selection=True, export_animations=False, export_skins=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_image_format='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_all_influences=False)
    # Fernkopf: ohne Haarblätter und stark vereinfacht
    far = ob.copy(); far.data = ob.data.copy(); far.name = 'far'; far.data.name = 'far'; bpy.context.collection.objects.link(far)
    bf = bmesh.new(); bf.from_mesh(far.data); bmesh.ops.delete(bf, geom=[f for f in bf.faces if f.material_index == 1], context='FACES'); bmesh.ops.delete(bf, geom=[v for v in bf.verts if not v.link_faces], context='VERTS'); bf.to_mesh(far.data); bf.free()
    bpy.ops.object.select_all(action='DESELECT'); far.select_set(True); bpy.context.view_layer.objects.active = far
    dm = far.modifiers.new('d', 'DECIMATE'); dm.ratio = .22; bpy.ops.object.modifier_move_to_index(modifier='d', index=0); bpy.ops.object.modifier_apply(modifier='d'); L.limit_weights(far, 4)
    arm.select_set(True); bpy.ops.export_scene.gltf(filepath=base + '_far.glb', export_format='GLB', use_selection=True, export_animations=False, export_skins=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_image_format='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_all_influences=False)
    info['far'] = sum(len(p.vertices) - 2 for p in far.data.polygons); json.dump(info, open(base + '.json', 'w')); bpy.data.objects.remove(far, do_unlink=True)
    print('KOPF', name, 'Dreiecke', tris, 'Haare', hair, 'Haut', info['skin'], 'Abweichung am Hals', round(gap * 1000, 1), 'mm', 'Naht', len(pairs), 'von', len(target))

    if pics:
        ob.material_slots[0].material = mh2 = L.skin_material('h', base + '_c.png', base + '_n.png')
        nt = mh2.node_tree; b = nt.nodes['Principled BSDF']; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image.colorspace_settings.name != 'Non-Color'); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
        m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs[0].default_value = 1; nt.links.new(vc.outputs['Color'], m2.inputs[6]); m2.inputs[7].default_value = (2, 2, 2, 1)
        m3 = nt.nodes.new('ShaderNodeMix'); m3.data_type = 'RGBA'; m3.blend_type = 'MULTIPLY'; m3.inputs[0].default_value = 1; m3.clamp_result = False; nt.links.new(t.outputs['Color'], m3.inputs[6]); nt.links.new(m2.outputs[2], m3.inputs[7]); nt.links.new(m3.outputs[2], b.inputs['Base Color'])
        if hair: ob.material_slots[1].material = L.skin_material('o', base + '_h.png', None, True)
        with bpy.data.libraries.load(os.path.join(out, f'body_{g}.blend')) as (src, dst): dst.objects = ['body']
        body = dst.objects[0]; bpy.context.scene.collection.objects.link(body)
        body.material_slots[0].material = L.skin_material('b', os.path.join(out, f'body_{g}_c.png'), os.path.join(out, f'body_{g}_n.png')); body.material_slots[1].material = L.skin_material('e', os.path.join(out, f'extra_{g}_c.png'), os.path.join(out, f'extra_{g}_n.png'))
        # Haut des Körpers auf den Ton des Kopfes bringen, so wie es später die Seite macht
        bj = json.load(open(os.path.join(out, f'neck_{g}.json'))).get('skin')
        if bj:
            for m in (body.material_slots[0].material, body.material_slots[1].material):
                nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image.colorspace_settings.name != 'Non-Color'); mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1
                mix.inputs[7].default_value = (skin[0] / bj[0], skin[1] / bj[1], skin[2] / bj[2], 1); nt.links.new(t.outputs['Color'], mix.inputs[6]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
        ground = L.stage(); hz = J['head'][2]
        for i, (az, el, dd, t, lens) in enumerate([(25, 6, 1.15, (0, 0, hz + .02), 85), (155, 8, 1.15, (0, 0, hz + .02), 85), (-70, 4, 1.15, (0, 0, hz + .02), 85)]): L.shot(os.path.join(pics, f'{name}_{i}.png'), t, dd, az, el, 400, 480, lens)
        # Bild für die Auswahl: Kopf und Schultern in einem schlichten Hemd, ohne Hintergrund
        for m in (body.material_slots[0].material, body.material_slots[1].material):
            nt = m.node_tree; bs = nt.nodes['Principled BSDF']; src = bs.inputs['Base Color'].links[0].from_socket; geo = nt.nodes.new('ShaderNodeNewGeometry')
            sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; nt.links.new(geo.outputs['Position'], sub.inputs[0]); sub.inputs[1].default_value = nc
            dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; nt.links.new(sub.outputs[0], dot.inputs[0]); dot.inputs[1].default_value = nn
            lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; nt.links.new(dot.outputs['Value'], lt.inputs[0]); lt.inputs[1].default_value = -.045
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(lt.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (.5, .56, .66, 1); nt.links.new(mx.outputs[2], bs.inputs['Base Color'])
            for l in list(bs.inputs['Normal'].links): nt.links.remove(l)
        ground.hide_render = True; bpy.context.scene.render.film_transparent = True; bpy.context.scene.render.image_settings.color_mode = 'RGBA'; bpy.context.scene.cycles.samples = 64
        ez = sum(e[2] for e in eye) / len(eye) if eye else hz + .09
        L.shot(os.path.join(pics, f'thumb_{name}.png'), (0, 0, ez - .045), .86, 20, 3, 320, 400, 85)
        bpy.context.scene.render.film_transparent = False
    return info

res = [build(n) for n in names]
print('FERTIG', sum(1 for r in res if r), 'von', len(names))
