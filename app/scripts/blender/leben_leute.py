# Passanten für die 3D-Welt: Alltagsmenschen aus der Rocketbox-Sammlung (MIT), stark vereinfacht, mit Bewegungen als Knochentabelle.
# Je Mensch entsteht eine Datei <id>.bin (Netz nah und fern, Knochen je Bild) und ein Bild <id>.webp (halb so groß: <id>.h.webp).
# Die Seite bewegt damit viele Menschen in einem Zeichenaufruf (Knochen aus einer Textur), ohne ein Gerüst je Mensch.
# Aufruf: blender -b --factory-startup -P leben_leute.py -- <Ordner mit Figur.fbx und Bildern> <Ordner Bewegungen> <Zielordner> <id> <m|f> [Dreiecke nah] [Dreiecke fern] [Änderung als JSON]
# Änderung: kopf: Ordner einer anderen Figur, deren Gesicht diese bekommt (alle Köpfe der Sammlung haben dieselbe Aufteilung im Bild); die Haut des Körpers folgt ihm. grau: 0 bis 1 graues Haar und tiefere Falten. haar: Farbe des Haars [r, g, b] 0 bis 1. haut: Helligkeit der Haut mal so viel
import bpy, bmesh, sys, os, json, math, struct
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_lib as L

src, anim, out, pid, sex = L.args()[:5]
NEAR = int(L.args()[5]) if len(L.args()) > 5 else 2600
FAR = int(L.args()[6]) if len(L.args()) > 6 else 420
WIE = json.loads(L.args()[7]) if len(L.args()) > 7 else {}
SIDE = ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0')
KEEP = ['Bip01 ' + n for n in ('Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head')] + ['Bip01 %s %s' % (s, n) for s in 'LR' for n in SIDE]
# Name, Datei, Bilder, Dauer des Ausschnitts in Sekunden (0 = ganze Schleife), Beginn als Anteil der Aufnahme
CLIPS = [('geh', 'walk_neutral_01', 16, 0, 0), ('schlender', 'walk_stroll_01', 16, 0, 0), ('steh', 'idle_neutral_01', 14, 6, .2),
         ('rede', 'gestic_talk_neutral_01', 30, 7, .35), ('sitz', 'sit_chair_idle_neutral_01', 12, 6, .4), ('handy', 'cell_phone_textmessage', 12, 5, .5)]
C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))   # Blender (z oben, Blick nach -y) → Seite (y oben, Blick nach +z)

def fbx(path, anim):
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path, use_anim=anim, ignore_leaf_bones=False)
    return [o for o in bpy.data.objects if o not in old]

L.reset()
name = os.path.basename(src.rstrip('/\\'))
new = fbx(os.path.join(src, name + '.fbx'), False)
arm = next(o for o in new if o.type == 'ARMATURE'); ob = next(o for o in new if o.type == 'MESH' and 'hipoly' in o.name)
for b in arm.data.bones:   # das Gerüst der Kinder heißt Bip02
    if b.name.startswith('Bip02'): b.name = 'Bip01' + b.name[5:]
for g in ob.vertex_groups:
    if g.name.startswith('Bip02'): g.name = 'Bip01' + g.name[5:]
for o in new:
    if o is not arm and o is not ob: bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.update()

# ---------- Gewichte auf wenige Knochen legen ----------
def owner(b):
    while b and b.name not in KEEP: b = b.parent
    return b.name if b else 'Bip01 Pelvis'
for b in arm.data.bones:
    if b.name in KEEP or not ob.vertex_groups.get(b.name): continue
    L.merge_groups(ob, owner(b), lambda n, x=b.name: n == x)
for g in list(ob.vertex_groups):
    if g.name not in KEEP: ob.vertex_groups.remove(g)

slot = {k: [i for i, s in enumerate(ob.material_slots) if s.material and s.material.name.endswith(k)] for k in ('body', 'head', 'opacity')}
head_h = (arm.matrix_world @ arm.data.bones['Bip01 Neck'].head_local).z

def reduced(tris, hair):
    """Kopie des Netzes mit etwa tris Dreiecken. Der Kopf bleibt feiner als der Rest."""
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.duplicate(); c = bpy.context.view_layer.objects.active
    for m in list(c.modifiers): c.modifiers.remove(m)
    bm = bmesh.new(); bm.from_mesh(c.data)
    if not hair: bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in slot['opacity']], context='FACES')
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); n0 = len(bm.faces); bm.to_mesh(c.data); bm.free()
    g = c.vertex_groups.new(name='dicht'); mw = c.matrix_world
    for v in c.data.vertices: g.add([v.index], .6 if (mw @ v.co).z > head_h - .02 else 1., 'REPLACE')
    d = c.modifiers.new('d', 'DECIMATE'); d.ratio = min(1., tris / n0); d.vertex_group = 'dicht'; d.vertex_group_factor = 1.; d.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier='d'); c.vertex_groups.remove(c.vertex_groups['dicht'])
    L.limit_weights(c, 2)
    return c

# ---------- Bild: Körper, Kopf und Haare in einem Atlas ----------
W, H = 768, 512
REG = {'body': (0, 0, 512, 512), 'head': (512, 0, 256, 256), 'opacity': (512, 256, 256, 256)}   # Spalte, Zeile (von oben), Breite, Höhe
def tex(kind, wo=None):
    d = wo or src; f = [x for x in os.listdir(d) if x.endswith('_%s_color.tga' % kind)]
    return L.read_image(os.path.join(d, f[0])) if f else None
HELL = np.array([.3, .59, .11], np.float32)
def wange(a): h, w = a.shape[:2]; q = a[int(h * .45):int(h * .62), int(w * .36):int(w * .64), :3].reshape(-1, 3); l = q @ HELL; return q[(l > np.percentile(l, 45)) & (l < np.percentile(l, 90))].mean(0)   # Hautton des Gesichts
def gebiet(h, w):
    """Wo im Bild des Kopfs das Haar sitzt: überall außer im Gesicht in der Mitte"""
    y, x = np.mgrid[0:h, 0:w][0] / h, np.mgrid[0:h, 0:w][1] / w; return np.clip((np.hypot((x - .5) / .23, (y - .52) / .27) - .85) / .3, 0, 1)
def aendere(kind, a):
    """Anderes Gesicht, andere Haut, graues oder gefärbtes Haar"""
    alt = tex('head'); neu = tex('head', os.path.join(os.path.dirname(src.rstrip('/\\')), WIE['kopf'])) if WIE.get('kopf') else alt; ton0, ton1 = wange(alt), wange(neu); hf = float(WIE.get('haut', 1)); rgb = a[..., :3].copy()
    if kind == 'head':
        rgb = L.resize(neu, a.shape[1], a.shape[0])[..., :3].copy() if neu.shape != a.shape else neu[..., :3].copy(); l = rgb @ HELL; s = float(ton1 @ HELL); dunkel = np.clip((s * .62 - l) / (s * .22), 0, 1) ; haar = dunkel * np.maximum(gebiet(*l.shape), .0)
        brauen = dunkel * (1 - gebiet(*l.shape)) * (np.mgrid[0:l.shape[0], 0:l.shape[1]][0] / l.shape[0] < .47) * .6
        if WIE.get('grau'): g = float(WIE['grau']); m = (np.maximum(haar, brauen) * g)[..., None]; q = np.clip(.46 + (l - s * .3) * 1.5, .22, .9)[..., None] * np.array((1, .985, .96), np.float32); k = max(1, l.shape[0] // 64); weich = L.resize(L.resize(l[..., None], l.shape[1] // k, l.shape[0] // k), l.shape[1], l.shape[0])[..., 0]; falte = np.clip(1 + (l - weich) / np.maximum(weich, .05) * .9 * g, .55, 1.35)[..., None]; rgb = rgb * falte * (1 - m) + q * m
        if WIE.get('haar'): m = haar[..., None]; rgb = rgb * (1 - m) + np.array(WIE['haar'], np.float32) * np.clip(l / max(.02, float(np.average(l, weights=haar + 1e-6))), .4, 1.8)[..., None] * m
        nichthaar = (1 - haar)[..., None]; rgb = rgb * (1 - nichthaar) + rgb * hf * nichthaar
    elif kind == 'body':   # nur was denselben Farbton wie das alte Gesicht hat, ist Haut
        su = lambda c: c / np.maximum(c.sum(-1, keepdims=True), 1e-4); ab = np.abs(su(rgb) - su(ton0)).max(-1); l = rgb @ HELL / float(ton0 @ HELL); m = (np.clip((.055 - ab) / .025, 0, 1) * np.clip((l - .3) / .15, 0, 1) * np.clip((1.75 - l) / .2, 0, 1))[..., None]; rgb = rgb * (1 - m) + np.clip(rgb * (ton1 * hf / ton0), 0, 1) * m
    elif kind == 'opacity' and (WIE.get('grau') or WIE.get('haar')): l = rgb @ HELL; c = np.array(WIE['haar'], np.float32) if WIE.get('haar') else None; mi = max(.02, float(np.average(l, weights=a[..., 3] + 1e-6))); g = float(WIE.get('grau', 0)); rgb = rgb * (1 - g) + (np.clip(.42 + (l / mi - 1) * .2, .2, .85)[..., None] * np.array((1, .985, .96), np.float32)) * g if c is None else c * np.clip(l / mi, .4, 1.8)[..., None]
    return np.concatenate([np.clip(rgb, 0, 1), a[..., 3:4]], 2).astype(np.float32)
atlas = np.zeros((H, W, 4), np.float32); atlas[..., 3] = 1
for k, (c0, r0, w, h) in REG.items():
    a = tex(k)
    if a is None: continue
    if WIE: a = aendere(k, a)
    if k == 'opacity':
        al = a[..., 3:4]; rgb = a[..., :3]; lum = rgb @ np.array([.3, .59, .11], np.float32); solid = al[..., 0] > .97
        if not solid.any(): solid = al[..., 0] > .5
        core = solid & (lum <= np.median(lum[solid]) * 2.5 + .12) if solid.any() else solid   # nur sicher deckende Haarfarbe zählt: am Rand und zwischen den Strähnen steckt im Original Weiß
        mean = rgb[core].mean(0) if core.any() else np.array([.2, .15, .1], np.float32)
        c = rgb * core[..., None]; wgt = core.astype(np.float32)
        for _ in range(14):   # Haarfarbe Schritt für Schritt nach außen tragen
            sc = np.zeros_like(c); sw = np.zeros_like(wgt)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                sc += np.roll(c, (dy, dx), (0, 1)); sw += np.roll(wgt, (dy, dx), (0, 1))
            new = (wgt == 0) & (sw > 0); c[new] = sc[new] / sw[new][:, None]; wgt[new] = 1
        c[wgt == 0] = mean
        a = np.concatenate([c, np.maximum(al, 3 / 255)], 2)   # nie ganz durchsichtig, damit die Farbe in der Datei bleibt
    else: a = np.concatenate([a[..., :3], np.ones_like(a[..., :1])], 2)
    atlas[r0:r0 + h, c0:c0 + w] = L.resize(a, w, h)
os.makedirs(out, exist_ok=True)
L.write_webp(atlas, os.path.join(out, pid + '.webp'), 86); L.write_webp(L.resize(atlas, W // 2, H // 2), os.path.join(out, pid + '.h.webp'), 84)

def pack(c):
    """Ecken, Flächen, Gewichte eines Netzes in den Achsen der Seite"""
    me = c.data; mw = c.matrix_world; n3 = mw.to_3x3().inverted().transposed(); uvl = me.uv_layers.active.data
    kind = {i: k for k, ix in slot.items() for i in ix}; bone = {g.index: KEEP.index(g.name) for g in c.vertex_groups}
    seen = {}; P = []; N = []; U = []; Bn = []; I = []
    for poly in me.polygons:
        c0, r0, w, h = REG[kind.get(poly.material_index, 'body')]
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index; u, v = uvl[li].uv; u = min(1., max(0., u)); v = min(1., max(0., v))
            key = (vi, round(u, 4), round(v, 4), poly.material_index)
            if key not in seen:
                seen[key] = len(P); vt = me.vertices[vi]; p = mw @ vt.co; n = (n3 @ vt.normal).normalized()
                P.append((p.x, p.z, -p.y)); N.append((n.x, n.z, -n.y)); U.append(((c0 + u * w) / W, (r0 + (1 - v) * h) / H))
                gs = sorted(((bone[g.group], g.weight) for g in vt.groups if g.group in bone), key=lambda t: -t[1])[:2] or [(0, 1.)]
                if len(gs) < 2: gs.append((gs[0][0], 0.))
                s = gs[0][1] + gs[1][1] or 1.; Bn.append((gs[0][0], gs[1][0], gs[0][1] / s))
            I.append(seen[key])
    return dict(pos=np.array(P, np.float32), nrm=np.array(N, np.float32), uv=np.array(U, np.float32), bw=np.array(Bn, np.float32), idx=np.array(I, np.uint32))

near = pack(reduced(NEAR, True)); far = pack(reduced(FAR, False))
head_tris = lambda m: int((m['pos'][m['idx'].reshape(-1, 3)][:, :, 1].min(1) > head_h - .02).sum())

# ---------- Bewegungen: je Bild die Lage jedes Knochens gegenüber der Ruhelage ----------
# Die Aufnahmen haben ein eigenes Gerüst, dessen Ruhelage ihr erstes Bild ist. Darum werden nicht die Kurven übernommen,
# sondern je Bild die Drehung jedes Knochens in der Welt; die Abstände der Gelenke bleiben die der Figur.
def rigid(m):
    loc, rot, _ = m.decompose(); return Matrix.Translation(loc) @ rot.to_matrix().to_4x4()
Aw = arm.matrix_world.copy(); order = [b.name for b in arm.data.bones if b.name in KEEP]; par = {}
for n in order:
    p = arm.data.bones[n].parent
    while p and p.name not in KEEP: p = p.parent
    par[n] = p.name if p else None
R = {n: rigid(Aw @ arm.data.bones[n].matrix_local) for n in order}; rest_inv = {n: R[n].inverted() for n in order}
off = {n: (rest_inv[par[n]] @ R[n]).translation.copy() for n in order if par[n]}
def leg(o):
    h = lambda n: o.matrix_world @ o.data.bones['Bip01 L ' + n].head_local
    return (h('Thigh') - h('Calf')).length + (h('Calf') - h('Foot')).length
sc = bpy.context.scene; rows = []; clips = {}
def sample(a, k, f):
    sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); bpy.context.view_layer.update(); posed = {}
    for n in order:
        S = a.matrix_world @ a.pose.bones[n].matrix
        pos = posed[par[n]] @ off[n] if par[n] else S.translation * k
        posed[n] = Matrix.Translation(pos) @ S.to_quaternion().to_matrix().to_4x4()
    return [posed[b] @ rest_inv[b] for b in KEEP], posed['Bip01 Pelvis'].translation.copy(), [posed['Bip01 %s Foot' % s].translation.copy() for s in 'LR']
foot0 = min((Aw @ arm.data.bones['Bip01 %s Foot' % s].head_local).z for s in 'LR')
for cname, fname, n, secs, begin in CLIPS:
    p = os.path.join(anim, '%s_%s.fbx' % (sex, fname))
    if not os.path.exists(p): print('FEHLT', p); continue
    src_obs = fbx(p, True); a = next(o for o in src_obs if o.type == 'ARMATURE'); act = a.animation_data.action; k = leg(arm) / leg(a)
    f0, f1 = act.frame_range; fps = sc.render.fps / sc.render.fps_base
    if secs: T = secs; s0 = f0 + (f1 - f0) * begin; fr = [s0 + T * fps * i / n for i in range(n)]
    else: T = (f1 - f0) / fps; s0 = f0; fr = [f0 + (f1 - f0) * i / n for i in range(n)]
    got = [sample(a, k, f) for f in fr]; M = [g[0] for g in got]; pel = [g[1] for g in got]; v = 0.; low = min(min(q.z for q in g[2]) for g in got) - foot0
    if not secs:   # Schleife: Vorwärtsbewegung herausnehmen, Tempo merken
        _, pe, _ = sample(a, k, f1); d = pe - pel[0]; d.z = 0; v = d.length / T
        if v > .2:
            for i in range(n):
                sh = Matrix.Translation(-d * (i / n)); M[i] = [sh @ m for m in M[i]]
        else: v = 0.
    else:          # Ausschnitt: das Ende weich in den Anfang führen
        kk = max(2, n // 4); dt = T * fps / n
        for j in range(kk):
            pre, _, _ = sample(a, k, s0 - (kk - j) * dt); w = (j + 1) / (kk + 1); i = n - kk + j
            M[i] = [m.lerp(q, w) for m, q in zip(M[i], pre)]
    if cname == 'steh': ruhe = [m.copy() for m in M[0]]
    clips[cname] = dict(start=len(rows), n=n, dur=round(T, 3), v=round(v, 3))
    for fm in M:
        r = np.zeros((len(KEEP), 12), np.float32)
        for bi, m in enumerate(fm):
            m3 = C @ m @ C.transposed(); r[bi] = [m3[i][j] for i in range(3) for j in range(4)]
        rows.append(r)
    for o in src_obs: bpy.data.objects.remove(o, do_unlink=True)
    print('BEWEGUNG', cname, 'Bilder', n, 'Dauer', round(T, 2), 'Tempo', round(v, 2), 'Maß', round(k, 3), 'tiefster Knöchel gegen Ruhe', round(low, 3), 'Becken', round(min(q.z for q in pel), 2))

# ---------- Rudern im Stehen (Gondoliere, Stakkahn): gibt es nicht als Aufnahme, darum aus der Ruhehaltung gebaut ----------
# Die Figur blickt nach -y. Der Oberkörper neigt sich vor und zurück, beide Hände führen vor der Brust das Ruder auf der rechten Seite
head0 = {b: R[b].translation.copy() for b in KEEP}; ARM = ('UpperArm', 'Forearm', 'Hand')
def drehe(M, namen, gelenk, achse, grad):
    i = KEEP.index(gelenk); p = M[i] @ head0[gelenk]; R = Matrix.Translation(p) @ Matrix.Rotation(math.radians(grad), 4, achse) @ Matrix.Translation(-p)
    for n in namen: j = KEEP.index(n); M[j] = R @ M[j]
def rudern(ph):
    M = [m.copy() for m in ruhe]; s = math.sin(ph); c = math.cos(ph)
    for sd, heb, quer, beuge in (('R', 46, -6, 58), ('L', 60, -30, 42)):
        seite = ['Bip01 %s %s' % (sd, n) for n in ARM]
        drehe(M, seite[1:], seite[1], 'X', -(beuge - 14 * s)); drehe(M, seite, seite[0], 'X', -(heb + 16 * s)); drehe(M, seite, seite[0], 'Z', quer)
    oben = ['Bip01 ' + n for n in ('Spine', 'Spine1', 'Spine2', 'Neck', 'Head')] + ['Bip01 %s %s' % (sd, n) for sd in 'LR' for n in ('Clavicle',) + ARM]
    neig = 9 + 8 * s
    drehe(M, ['Bip01 Neck', 'Bip01 Head'], 'Bip01 Neck', 'X', -neig * .7); drehe(M, oben, 'Bip01 Spine', 'X', neig); drehe(M, oben, 'Bip01 Spine', 'Z', 5 * c)
    return M
if 'steh' in clips:
    for nm in ('R Clavicle', 'R UpperArm', 'R Forearm', 'R Hand', 'L Hand', 'Head', 'Spine'): print('RUHE', nm, [round(x, 2) for x in C @ (ruhe[KEEP.index('Bip01 ' + nm)] @ head0['Bip01 ' + nm])], 'Ruhelage', [round(x, 2) for x in C @ head0['Bip01 ' + nm]])
    n = 12; clips['ruder'] = dict(start=len(rows), n=n, dur=2.8, v=0.)
    for i in range(n):
        fm = rudern(2 * math.pi * i / n); r = np.zeros((len(KEEP), 12), np.float32)
        for bi, m in enumerate(fm):
            m3 = C @ m @ C.transposed(); r[bi] = [m3[a][b] for a in range(3) for b in range(4)]
        rows.append(r)
        if i in (0, 3, 9):
            h = [C @ (fm[KEEP.index('Bip01 %s Hand' % sd)] @ head0['Bip01 %s Hand' % sd]) for sd in 'RL']
            print('RUDER Bild', i, 'Hand rechts', [round(x, 2) for x in h[0]], 'links', [round(x, 2) for x in h[1]])
bones = np.array(rows, np.float32)

# ---------- Datei schreiben ----------
bufs = []; meta = dict(id=pid, quelle=name, lizenz='MIT, Microsoft Rocketbox', sex=sex, h=round(float(near['pos'][:, 1].max()), 3), bones=len(KEEP), frames=int(bones.shape[0]), clips=clips, atlas=[W, H], lod={})
def add(a):
    b = a.tobytes(); off = sum(len(x) for x in bufs); bufs.append(b + b'\0' * (-len(b) % 4)); return [off, len(b)]
for key, m in (('nah', near), ('fern', far)):
    nv = len(m['pos']); q = np.zeros((nv, 4), np.int8); q[:, :3] = np.clip(np.round(m['nrm'] * 127), -127, 127)
    bw = np.zeros((nv, 4), np.uint8); bw[:, 0] = m['bw'][:, 0]; bw[:, 1] = m['bw'][:, 1]; bw[:, 2] = np.round(m['bw'][:, 2] * 255)
    meta['lod'][key] = dict(v=nv, t=len(m['idx']) // 3, pos=add(m['pos']), nrm=add(q), uv=add(np.round(m['uv'] * 65535).astype(np.uint16)), bw=add(bw), idx=add(m['idx'].astype(np.uint16)))
meta['mat'] = add(bones.astype(np.float16))
js = json.dumps(meta, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
with open(os.path.join(out, pid + '.bin'), 'wb') as f:
    f.write(struct.pack('<I', len(js))); f.write(js)
    for b in bufs: f.write(b)
print('FERTIG', pid, name, 'nah', meta['lod']['nah']['t'], 'Dreiecke (Kopf', head_tris(near), ') fern', meta['lod']['fern']['t'], 'Bilder', meta['frames'], 'Datei', round(os.path.getsize(os.path.join(out, pid + '.bin')) / 1024), 'KB', 'Größe', meta['h'], 'm')
