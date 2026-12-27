# Baut den Körper einer Figur (Frau oder Mann): nackter Sportkörper aus der Rocketbox-Sammlung, Laufschuhe eines zweiten Menschen
# angenäht, am Hals abgeschnitten, damit jeder Kopf darauf passt. Kleidung malt später die Seite.
# Aufruf: blender -b --factory-startup -P people_body.py -- <Rocketbox-Ordner> <Zielordner> <m|f> [Prüfbild-Ordner]
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_lib as L

root, out, g = L.args()[:3]; pics = L.args()[3] if len(L.args()) > 3 else None
BASE = {'m': 'Sports_Male_01', 'f': 'Sports_Female_01'}[g]; SHOE = 'Sports_Male_04'
fbx = lambda n: next(os.path.join(root, n, f) for f in os.listdir(os.path.join(root, n)) if f.endswith('.fbx'))
tex = lambda n, part, kind: next(os.path.join(root, n, f) for f in os.listdir(os.path.join(root, n)) if f.endswith(f'_{part}_{kind}.tga'))
os.makedirs(out, exist_ok=True)

L.reset(); arm, ob = L.load(fbx(BASE)); arm2, shoe = L.load(fbx(SHOE))
H = lambda n: L.bone_head(arm, n); H2 = lambda n: L.bone_head(arm2, n)

# ---------- Schuhe: der Spender wird knapp über dem Knöchel abgeschnitten und an die nackten Beine genäht ----------
zc = H('Bip01 L Foot').z + .052; up = Vector((0, 0, 1))
bs = bmesh.new(); bs.from_mesh(shoe.data); bs.verts.ensure_lookup_table()
# Bei der Frau sitzt der Fuß woanders und ist kleiner: die Schuhe starr an ihren Knöchel setzen
for side, s in (('L', 1), ('R', -1)):
    fd, fb = H2(f'Bip01 {side} Foot'), H(f'Bip01 {side} Foot'); k = .93 if g == 'f' else 1
    for v in bs.verts:
        if v.co.x * s > 0 and v.co.z < .45: v.co = Vector((fb.x + (v.co.x - fd.x) * k, fb.y + (v.co.y - fd.y) * k, fb.z + v.co.z - fd.z))
low = {f for f in bs.faces if f.calc_center_median().z < .4}
bmesh.ops.delete(bs, geom=[f for f in bs.faces if f not in low], context='FACES')
r = bmesh.ops.bisect_plane(bs, geom=list(bs.verts) + list(bs.edges) + list(bs.faces), dist=1e-6, plane_co=Vector((0, 0, zc)), plane_no=up, clear_outer=True)
sloop = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMVert) and x.is_valid]

bb = bmesh.new(); bb.from_mesh(ob.data); dfm = bb.verts.layers.deform.verify()
legs = [f for f in bb.faces if f.calc_center_median().z < .4]
r = bmesh.ops.bisect_plane(bb, geom=list({v for f in legs for v in f.verts}) + list({e for f in legs for e in f.edges}) + legs, dist=1e-6, plane_co=Vector((0, 0, zc)), plane_no=up, clear_inner=True)
bloop = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMVert) and x.is_valid]
bb.normal_update()
dfs = bs.verts.layers.deform.verify()
for s in (1, -1):
    B = [v for v in bloop if v.co.x * s > 0]; S = [v for v in sloop if v.is_valid and v.co.x * s > 0]; c = sum((v.co for v in B), Vector()) / len(B)
    rb, rs = L.radius_fn([v.co for v in B], c, up), L.radius_fn([v.co for v in S], c, up)
    # Den Schaft des Schuhs weich auf den Umfang des nackten Beins bringen, nach unten ausklingend
    for v in bs.verts:
        if v.co.x * s <= 0 or v.co.z < zc - .035: continue
        a, rad = L.polar(v.co, c, up); t = (zc - v.co.z) / .035; k = 1 - t * t * (3 - 2 * t); f = 1 + (rb(a) / max(rs(a), 1e-4) - 1) * k
        v.co.x = c.x + (v.co.x - c.x) * f; v.co.y = c.y + (v.co.y - c.y) * f
    target = [{'co': tuple(v.co), 'w': L.weights_of(ob, v, dfm)} for v in B]
    L.set_weights(shoe, bs, L.fit_loop(bs, S, target, dfs), dfs)
bs.to_mesh(shoe.data); bs.free(); bb.to_mesh(ob.data); bb.free()
nbase = len(ob.data.polygons)
bpy.ops.object.select_all(action='DESELECT'); shoe.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.join()
bpy.data.objects.remove(arm2, do_unlink=True)

# ---------- Hals: alles über der Schnittebene weg. Der Rand wird gemerkt, jeder Kopf wird genau darauf gesetzt ----------
hd = H('Bip01 Head'); nc = Vector((0, hd.y + .003, hd.z - .029)); nn = Vector((0, -.3, 1)).normalized()
bm = bmesh.new(); bm.from_mesh(ob.data); dfm = bm.verts.layers.deform.verify(); uvl = bm.loops.layers.uv.active
hi = set(L.mat_index(ob, '_head')); si = set(L.mat_index(ob, 'm026_body'))
headf = {f for f in bm.faces if f.material_index in hi}
seam = [f for e in bm.edges if any(x in headf for x in e.link_faces) and any(x not in headf for x in e.link_faces) for f in e.link_faces]
side = lambda p: (p - nc).dot(nn)
keep = L.region_from(bm, seam, headf, lambda f: any(side(v.co) < 0 for v in f.verts))
bmesh.ops.delete(bm, geom=[f for f in headf if f not in keep], context='FACES')
r = bmesh.ops.bisect_plane(bm, geom=list({v for f in keep for v in f.verts}) + list({e for f in keep for e in f.edges}) + list(keep), dist=1e-6, plane_co=nc, plane_no=nn)
nloop = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMVert) and x.is_valid]; bm.normal_update()
# Zu jeder Randecke auch die Hautfarbe dort merken: daran gleicht später jeder Kopf seinen Hals an
flapc = L.read_image(tex(BASE, 'head', 'color')); below = lambda f: f.material_index in hi and side(f.calc_center_median()) < 0
neck = [{'co': [round(x, 6) for x in v.co], 'n': [round(x, 5) for x in v.normal], 'w': L.weights_of(ob, v, dfm), 'c': [round(float(x), 4) for x in L.seam_color(v, uvl, flapc, below)]} for v in L.ring(nloop, nc, nn)]
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in hi and side(f.calc_center_median()) > 0], context='FACES')
# Nähte der Schuhe verschmelzen
bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.z - zc) < 1e-4], dist=2e-5)

# ---------- Zusatzbild: Halsansatz (aus dem Kopfbild des Körpers) und Schuhe (aus dem Bild des Spenders) in einem Bild ----------
extra = [f for f in bm.faces if f.material_index in hi or f.material_index in si]; eset = set(extra)
def islands(faces):
    left = set(faces); out = []
    while left:
        f = left.pop(); isl = [f]; st = [f]
        while st:
            a = st.pop()
            for l in a.loops:
                for o in l.edge.link_loops:
                    b = o.face
                    if b in left and b.material_index == a.material_index:
                        # gleiche Kante, gleiche UVs an beiden Enden?
                        if (o[uvl].uv - l.link_loop_next[uvl].uv).length < 1e-5 and (o.link_loop_next[uvl].uv - l[uvl].uv).length < 1e-5: left.discard(b); isl.append(b); st.append(b)
        out.append(isl)
    return out
isl = islands(extra); N = 1024; PAD = 6 / N
box = []
for fs in isl:
    us = [l[uvl].uv for f in fs for l in f.loops]; box.append((min(u.x for u in us), min(u.y for u in us), max(u.x for u in us), max(u.y for u in us)))
def pack(k):
    order = sorted(range(len(isl)), key=lambda i: -(box[i][3] - box[i][1])); x = y = PAD; rowh = 0; pos = {}
    for i in order:
        w, h = (box[i][2] - box[i][0]) * k, (box[i][3] - box[i][1]) * k
        if x + w + PAD > 1: x = PAD; y += rowh + PAD; rowh = 0
        if y + h + PAD > 1 or w + 2 * PAD > 1: return None
        pos[i] = (x, y); x += w + PAD; rowh = max(rowh, h)
    return pos
lo, hi_k = .05, 4.
for _ in range(30):
    mid = (lo + hi_k) / 2
    if pack(mid): lo = mid
    else: hi_k = mid
K = lo; pos = pack(K); print('ZUSATZ Inseln', len(isl), 'Maßstab', round(K, 3))
srcs = {'flap': {k: L.read_image(tex(BASE, 'head', k)) for k in ('color', 'normal')}, 'shoe': {k: L.read_image(tex(SHOE, 'body', k)) for k in ('color', 'normal')}}
acol = np.zeros((N, N, 4), np.float32); anor = np.zeros((N, N, 4), np.float32); anor[..., :3] = (.5, .5, 1); cover = np.zeros((N, N), bool)
for i, fs in enumerate(isl):
    kind = 'flap' if fs[0].material_index in hi else 'shoe'; S = srcs[kind]; SH = S['color'].shape[0]; x0, y0, x1, y1 = box[i]; px, py = pos[i]
    # Ausschnitt mit etwas Rand holen und auf die neue Größe bringen. v zählt von unten, das Bildfeld von oben
    m = 4 / SH; cx0, cx1 = max(0, x0 - m), min(1, x1 + m); cy0, cy1 = max(0, y0 - m), min(1, y1 + m)
    sx0, sx1 = int(round(cx0 * SH)), int(round(cx1 * SH)); sy0, sy1 = int(round((1 - cy1) * SH)), int(round((1 - cy0) * SH))
    tw, th = max(1, int(round((cx1 - cx0) * K * N))), max(1, int(round((cy1 - cy0) * K * N)))
    tx, ty = int(round((px - (x0 - cx0) * K) * N)), int(round((1 - (py - (y0 - cy0) * K)) * N)) - th
    tx, ty = max(0, min(N - tw, tx)), max(0, min(N - th, ty))
    acol[ty:ty + th, tx:tx + tw] = L.resize(S['color'][sy0:sy1, sx0:sx1], tw, th); anor[ty:ty + th, tx:tx + tw] = L.resize(S['normal'][sy0:sy1, sx0:sx1], tw, th)
    # Kennung im Alphakanal: Haut 1, Socke .75, Schuh .5 (nie klein, sonst leidet die Farbe beim Laden). Die Socke hängt im Bild des Spenders am Bein, die Schuhe sind eigene Inseln
    zmax = max(v.co.z for f in fs for v in f.verts); acol[ty:ty + th, tx:tx + tw, 3] = 1 if kind == 'flap' else .75 if zmax > zc - 1e-3 else .5
    cover[ty:ty + th, tx:tx + tw] = True
    for f in fs:
        for l in f.loops: u = l[uvl].uv; l[uvl].uv = (px + (u.x - x0) * K, py + (u.y - y0) * K)

# ---------- Die Frau trägt ein aufgemaltes Bikini-Oberteil mit Bändern bis zum Nacken: seine Fläche im Bild merken, sie wird hautfarben ----------
bikini = None
if g == 'f':
    def cen(f): us = [l[uvl].uv for l in f.loops]; return sum(u.x for u in us) / len(us), sum(u.y for u in us) / len(us)
    reg = [f for f in bm.faces if f.material_index not in hi and f.material_index not in si and cen(f)[1] < .25 and .25 < cen(f)[0] < .76]
    top = [f for sh in L.shells(reg) if min(v.co.z for f in sh for v in f.verts) > 1. for f in sh]
    bikini = L.grow(L.raster([[tuple(l[uvl].uv) for l in (f.loops[0], f.loops[i], f.loops[i + 1])] for f in top for i in range(1, len(f.loops) - 1)], 2048), 5); print('BIKINI Flächen', len(top), 'Bildpunkte', int(bikini.sum()))
    # Das Oberteil zeichnet sich als feine Stufe ab: seine Ecken verschweißen und glätten, damit unter dem Trikot nichts durchscheint. Der Halsrand bleibt, wo er ist
    tv = list({v for f in top for v in f.verts}); n0 = len(bm.verts); bmesh.ops.remove_doubles(bm, verts=tv, dist=2e-5)
    tv = [v for v in tv if v.is_valid and nn.dot(v.co - nc) < -.012]; before = [v.co.copy() for v in tv]
    for _ in range(10): bmesh.ops.smooth_vert(bm, verts=tv, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update(); print('BIKINI verschweißt', n0 - len(bm.verts), 'geglättet', len(tv), 'größte Bewegung mm', round(max((v.co - b).length for v, b in zip(tv, before)) * 1000, 1))

# ---------- Felder je Ecke, mit denen die Seite Kleidung malt: Rot = wie weit am Arm, Grün = wie weit am Bein, Blau = Rumpf ----------
col = bm.loops.layers.float_color.new('Col')
gi = {gr.name: gr.index for gr in ob.vertex_groups}
armg = [i for n, i in gi.items() if any(k in n for k in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]
limb = [i for n, i in gi.items() if any(k in n for k in ('UpperArm', 'Forearm', 'Hand', 'Finger', 'Thigh', 'Calf', 'Foot', 'Toe', 'Head'))]
zA, zK, zH = H('Bip01 L Foot').z, H('Bip01 L Calf').z, H('Bip01 L Thigh').z; zW = H('Bip01 Spine').z + .06
def legf(z):
    return float(np.interp(z, [0, zA, zK, zH, zW, zW + .12], [1, .85, .6, .35, .2, 0]))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., (x - a) / (b - a))))
for v in bm.verts:
    d = v[dfm]; aw = sum(d.get(i, 0) for i in armg); lw = sum(d.get(i, 0) for i in limb); s = 1 if v.co.x > 0 else -1; side_n = 'L' if s > 0 else 'R'
    sh, el, wr = H(f'Bip01 {side_n} UpperArm'), H(f'Bip01 {side_n} Forearm'), H(f'Bip01 {side_n} Hand')
    u1 = (el - sh); L1 = u1.length; u1 = u1 / L1; u2 = (wr - el); L2 = u2.length; u2 = u2 / L2; p = v.co
    a1 = (p - sh).dot(u1)
    if a1 < L1: t = .25 + .25 * max(-1, a1 / L1) if a1 > 0 else .25 + .25 * max(-1., a1 / .1)
    else:
        a2 = (p - el).dot(u2); t = .5 + .25 * min(1, a2 / L2) if a2 < L2 else min(1, .75 + .25 * (a2 - L2) / .19)
    R = max(0., t) * ss(.15, .6, aw); G = legf(p.z) * (1 - ss(.3, .6, aw)); Bc = 1 - ss(.35, .75, lw)
    for l in v.link_loops: l[col] = (R, G, Bc, 1)

bm.to_mesh(ob.data); bm.free()
ob.data.color_attributes.active_color = ob.data.color_attributes['Col']; ob.data.color_attributes.render_color_index = ob.data.color_attributes.find('Col')
# Rand des Zusatzbilds auffüllen, damit an den Kanten der Inseln nichts Dunkles durchscheint
def bleed(a, mask, n=10):
    a = a.copy(); m = mask.copy()
    for _ in range(n):
        acc = np.zeros_like(a); cnt = np.zeros(m.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sm = np.roll(m, (dy, dx), (0, 1)); acc += np.roll(a, (dy, dx), (0, 1)) * sm[..., None]; cnt += sm
        new = (~m) & (cnt > 0); a[new] = acc[new] / cnt[new][:, None]; m = m | new
    return a
black = acol[..., :3].sum(2) < .02; acol = bleed(acol, cover & ~black); anor = bleed(anor, cover)
L.write_image(acol, os.path.join(out, f'extra_{g}_c.png')); L.write_image(anor[..., :3], os.path.join(out, f'extra_{g}_n.png'))
for kind, n in (('color', 'c'), ('normal', 'n')):
    im = L.read_image(tex(BASE, 'body', kind))[..., :3]
    if bikini is not None:
        Hb = im.shape[0]; mk = bikini if Hb == 2048 else L.resize(bikini[..., None].astype(np.float32), Hb, Hb)[..., 0] > .5
        if kind == 'normal': im[mk] = (.5, .5, 1)
        else:
            # Hautton vom oberen Brustkorb, mit etwas Korn, damit die Fläche nicht tot wirkt
            ref = np.median(im[int(.12 * Hb):int(.25 * Hb), int(.42 * Hb):int(.58 * Hb)].reshape(-1, 3), 0); rng = np.random.default_rng(7)
            im[mk] = ref * (1 + (L.resize(rng.random((Hb // 4, Hb // 4, 1)).astype(np.float32), Hb, Hb)[mk] - .5) * .05)
    L.write_image(im, os.path.join(out, f'body_{g}_{n}.png'))

# ---------- Stoffe, Knochen, Ausgabe ----------
mb = bpy.data.materials.new('body'); me = bpy.data.materials.new('extra')
old = [s.material.name for s in ob.material_slots]
for p in ob.data.polygons: p.material_index = 0 if old[p.material_index].endswith('_body') and not old[p.material_index].startswith('m026') else 1
while len(ob.material_slots) > 2:
    ob.active_material_index = len(ob.material_slots) - 1; bpy.context.view_layer.objects.active = ob; bpy.ops.object.material_slot_remove()
ob.material_slots[0].material = mb; ob.material_slots[1].material = me
L.merge_groups(ob, 'Bip01 Head', lambda n: any(k in n for k in L.FACE)); L.limit_weights(ob, 4)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for b in list(arm.data.edit_bones):
    if any(k in b.name for k in L.FACE): arm.data.edit_bones.remove(b)
bpy.ops.object.mode_set(mode='OBJECT')
# Hautton des Körpers, an denselben Stellen gemessen wie später bei jedem Kopf (Wangen und Hals)
hc = L.lin(srcs['flap']['color'][..., :3]); HH = hc.shape[0]; bx = lambda u0, v0, u1, v1: hc[int((1 - v1) * HH):int((1 - v0) * HH), int(u0 * HH):int(u1 * HH)].reshape(-1, 3)
skin = np.median(np.concatenate([bx(.37, .57, .43, .63), bx(.57, .57, .63, .63), bx(.46, .34, .54, .4)]), 0)
json.dump({'plane': {'co': list(nc), 'no': list(nn)}, 'loop': neck, 'head': list(hd), 'cut': zc, 'skin': [round(float(x), 4) for x in skin]}, open(os.path.join(out, f'neck_{g}.json'), 'w'))
for b in arm.data.bones: b.name = L.bone_name(b.name)
arm.name = 'Hips'; ob.name = 'body'; ob.data.name = 'body'
ob.parent = arm; ob.matrix_parent_inverse = arm.matrix_world.inverted()
print('KÖRPER', g, 'Ecken', len(ob.data.vertices), 'Dreiecke', sum(len(p.vertices) - 2 for p in ob.data.polygons), 'Halsrand', len(neck), 'Knochen', len(arm.data.bones), 'Schnitt Bein', round(zc, 3))
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, f'body_{g}.glb'), export_format='GLB', use_selection=True, export_animations=False, export_skins=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_image_format='NONE', export_texcoords=True, export_normals=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_all_influences=False, export_def_bones=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f'body_{g}.blend'))

# ---------- Fernfigur: stark vereinfachtes Netz für weit entfernte Sportler. Finger und Zehen hängen dort an Hand und Fuß ----------
GLB = dict(export_format='GLB', use_selection=True, export_animations=False, export_skins=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_image_format='NONE', export_texcoords=True, export_normals=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_all_influences=False, export_def_bones=False)
far = ob.copy(); far.data = ob.data.copy(); far.name = 'far'; far.data.name = 'far'; bpy.context.collection.objects.link(far)
for s in ('Left', 'Right'):
    L.merge_groups(far, s + 'Hand', lambda n, s=s: n.startswith(s + 'Finger')); L.merge_groups(far, s + 'Foot', lambda n, s=s: n.startswith(s + 'Toe'))
bpy.ops.object.select_all(action='DESELECT'); far.select_set(True); bpy.context.view_layer.objects.active = far
dm = far.modifiers.new('d', 'DECIMATE'); dm.ratio = .26; bpy.ops.object.modifier_move_to_index(modifier='d', index=0); bpy.ops.object.modifier_apply(modifier='d'); L.limit_weights(far, 4)
arm.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(out, f'body_{g}_far.glb'), **GLB)
print('FERN', g, 'Dreiecke', sum(len(p.vertices) - 2 for p in far.data.polygons)); bpy.data.objects.remove(far, do_unlink=True)

if pics:
    ob.material_slots[0].material = L.skin_material('b', os.path.join(out, f'body_{g}_c.png')); ob.material_slots[1].material = L.skin_material('e', os.path.join(out, f'extra_{g}_c.png'))
    L.stage()
    for i, (az, el, d, t, lens) in enumerate([(20, 5, 4.4, (0, 0, .9), 70), (160, 8, 4.4, (0, 0, .9), 70), (40, 10, 1.2, (0, 0, .12), 60), (150, 15, 1.2, (0, 0, .12), 60), (30, 10, 1.0, (0, 0, hd.z - .1), 70), (180, 10, 1.0, (0, 0, hd.z - .1), 70)]): L.shot(os.path.join(pics, f'body_{g}_{i}.png'), t, d, az, el, 700, 800, lens)
