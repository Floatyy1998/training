# Menschen als festes Teil eines Straßenmöbels: Fahrer auf dem Moped, Händlerin mit Tragstange, Kutscher.
# Vorlage sind die Figuren der Rocketbox-Sammlung (MIT). Sie werden vereinfacht, in Haltung gebracht (eigene Rechnung mit starren Knochen, zwei Gelenke je Arm und Bein) und in das Stück eingefügt.
import bpy, bmesh, os, math
import numpy as np
from mathutils import Matrix, Vector
import people_lib as L

ORDNER = ''; LEBEN = ''   # Figuren der Sammlung; public/models/leben mit den Masken für Oberteil und Hose
SEITE = ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0'); KNOCHEN = ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + ['%s %s' % (s, n) for s in 'LR' for n in SEITE]
_da = {}
def lade(name, tris):
    """Netz der Figur in Ruhe: Punkte, Gewichte, Flächen mit UV und Material, Gelenke. Blick nach -y, z oben"""
    if (name, tris) in _da: return _da[name, tris]
    alt = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(ORDNER, name, name + '.fbx'), use_anim=False, ignore_leaf_bones=False); neu = [o for o in bpy.data.objects if o not in alt]; arm = next(o for o in neu if o.type == 'ARMATURE'); ob = next(o for o in neu if o.type == 'MESH' and 'hipoly' in o.name); bpy.context.view_layer.update()
    def wem(b):
        while b and b.name[6:] not in KNOCHEN: b = b.parent
        return b.name[6:] if b else 'Pelvis'
    ziel = {b.name: wem(b) for b in arm.data.bones}; J = {n: arm.matrix_world @ arm.data.bones['Bip01 ' + n].head_local for n in KNOCHEN}; slot = [next((k for k in ('body', 'head', 'opacity') if s.material and s.material.name.split('.')[0].endswith(k)), 'body') for s in ob.material_slots]
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers): ob.modifiers.remove(m)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); n0 = len(bm.faces); bm.to_mesh(ob.data); bm.free(); mw = ob.matrix_world.copy(); g = ob.vertex_groups.new(name='dicht'); kopf = J['Neck'].z
    for v in ob.data.vertices: g.add([v.index], .55 if (mw @ v.co).z > kopf else 1., 'REPLACE')
    d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = min(1., tris / n0); d.vertex_group = 'dicht'; d.vertex_group_factor = 1.; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); me = ob.data
    P = np.array([mw @ v.co for v in me.vertices], np.float64); W = np.zeros((len(P), len(KNOCHEN))); gn = {q.index: ziel.get(q.name) for q in ob.vertex_groups}
    for v in me.vertices:
        for q in v.groups:
            if gn.get(q.group): W[v.index, KNOCHEN.index(gn[q.group])] += q.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9); uv = me.uv_layers.active.data; F = [([v for v in p.vertices], [tuple(uv[i].uv) for i in p.loop_indices], slot[p.material_index]) for p in me.polygons]
    for o in neu: bpy.data.objects.remove(o, do_unlink=True)
    _da[name, tris] = P, W, F, J; return _da[name, tris]

def zwei(a, b, c, ziel, knick):
    """Gelenk b so legen, dass das Ende c bei ziel liegt. knick: Richtung, in die das Gelenk zeigt. Rückgabe: neues Gelenk, neues Ende"""
    l1, l2 = (b - a).length, (c - b).length; d = ziel - a; l = min(max(d.length, abs(l1 - l2) + .01), l1 + l2 - .002); d = d.normalized(); x = (l1 * l1 - l2 * l2 + l * l) / (2 * l); h = math.sqrt(max(0, l1 * l1 - x * x)); k = knick - d * knick.dot(d); return a + d * x + k.normalized() * h, a + d * l
def drehung(a0, a1, b0, b1):
    """Starre Bewegung, die die Strecke a0-a1 auf b0-b1 legt"""
    return Matrix.Translation(b0) @ (a1 - a0).rotation_difference(b1 - b0).to_matrix().to_4x4() @ Matrix.Translation(-a0)
def haltung(J, becken, neigung=0, haende=None, fuesse=None, knie=None, ellbogen=None, nick=0, dreh=0):
    """becken: wohin das Becken kommt. neigung: Oberkörper nach vorn in Grad. haende, fuesse: Ziel von Handgelenk und Knöchel, links und rechts. links ist +x (Blick nach -y)"""
    p0 = J['Pelvis']; becken = Vector(becken); M = {'Pelvis': Matrix.Translation(becken - p0)}; ob = Matrix.Translation(becken) @ Matrix.Rotation(math.radians(dreh), 4, 'Z') @ Matrix.Rotation(math.radians(neigung), 4, 'X') @ Matrix.Translation(-p0)
    for n in ('Spine', 'Spine1', 'Spine2', 'L Clavicle', 'R Clavicle'): M[n] = ob
    hals = ob @ J['Neck']; M['Neck'] = Matrix.Translation(hals) @ Matrix.Rotation(math.radians(neigung * .55 + nick), 4, 'X') @ Matrix.Translation(-J['Neck']); kp = M['Neck'] @ J['Head']; M['Head'] = Matrix.Translation(kp) @ Matrix.Rotation(math.radians(neigung * .12 + nick), 4, 'X') @ Matrix.Translation(-J['Head'])
    for i, s in enumerate('LR'):
        q = 1 if J[s + ' Hand'].x > 0 else -1; S0, E0, H0 = J[s + ' UpperArm'], J[s + ' Forearm'], J[s + ' Hand']; S1 = ob @ S0
        if haende and haende[i] is not None: E1, H1 = zwei(S1, S1 + (E0 - S0), S1 + (H0 - S0), Vector(haende[i]), Vector((q * ellbogen[0], ellbogen[1], ellbogen[2])) if ellbogen else Vector((q * .55, .35, -1)))
        else: E1 = S1 + Vector((q * .06, .03, -1)).normalized() * (E0 - S0).length; H1 = E1 + Vector((0, -.18, -1)).normalized() * (H0 - E0).length
        M[s + ' UpperArm'] = drehung(S0, E0, S1, E1); M[s + ' Forearm'] = drehung(E0, H0, E1, H1); M[s + ' Hand'] = Matrix.Translation(H1) @ M[s + ' Forearm'].to_3x3().to_4x4() @ Matrix.Translation(-H0)
        T0, K0, F0 = J[s + ' Thigh'], J[s + ' Calf'], J[s + ' Foot']; T1 = M['Pelvis'] @ T0
        if fuesse and fuesse[i] is not None: K1, F1 = zwei(T1, T1 + (K0 - T0), T1 + (F0 - T0), Vector(fuesse[i]), Vector((q * knie[0], knie[1], knie[2])) if knie else Vector((q * .25, -1, .3)))
        else: K1, F1 = T1 + (K0 - T0), T1 + (F0 - T0)
        M[s + ' Thigh'] = drehung(T0, K0, T1, K1); M[s + ' Calf'] = drehung(K0, F0, K1, F1); M[s + ' Foot'] = Matrix.Translation(F1 - F0); M[s + ' Toe0'] = M[s + ' Foot']
    return M

def _bild(name, a):
    h, w = a.shape[:2]; i = bpy.data.images.new(name, w, h, alpha=False); q = np.ones((h, w, 4), np.float32); q[..., :3] = np.clip(a[..., :3], 0, 1); i.pixels.foreach_set(q[::-1].ravel()); i.pack(); return i
def stoff(name, art, farben, masken):
    """Material aus dem Bild der Figur, Oberteil und Hose umgefärbt"""
    key = 'rb_%s_%s_%s' % (name, art, '_'.join(farben or ()))
    if key in bpy.data.materials: return key
    d = os.path.join(ORDNER, name); f = [x for x in os.listdir(d) if x.endswith('_%s_color.tga' % art)]; a = L.read_image(os.path.join(d, f[0]))[..., :3]; a = L.resize(a, 1024, 1024); W_ = None
    if art == 'body' and farben and masken:
        m = L.read_image(os.path.join(LEBEN, masken + '.t.webp')); H, W = m.shape[:2]; m = L.resize(m[:, :W * 2 // 3], 1024, 1024); lum = a @ np.array((.3, .59, .11), np.float32)
        for k, c in enumerate(farben):
            z = np.clip((m[..., k] - .3) / .4, 0, 1)[..., None]; g = float(np.average(lum, weights=z[..., 0] + 1e-6)); eigen = c == 'eigen'; ziel = np.array((.86, .86, .86) if eigen else [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32); W_ = z if eigen else W_; a = a * (1 - z) + np.clip(ziel * np.clip(lum / max(g, .02), .25, 1.7)[..., None] ** .7, 0, 1) * z
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .8; b.inputs['Emission Color'].default_value = (0, .8, 0, 1); b.inputs['Emission Strength'].default_value = 1; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'rb'; t = nt.nodes.new('ShaderNodeTexImage'); t.image = _bild(key, a); nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if W_ is not None: q = nt.nodes.new('ShaderNodeTexImage'); q.image = _bild(key + '_eigen', np.concatenate([W_, np.full_like(W_, .8), np.zeros_like(W_)], 2)); q.image.colorspace_settings.name = 'Non-Color'; nt.links.new(u.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs['Emission Color'])
    return key

def setze(s, name, tris, M=None, farben=None, masken=None, haare=True, schutz=None, **pose):
    """Fügt eine Figur in das Stück ein. schutz: Name eines Materials, das Mund und Nase bedeckt. Rückgabe: Maße des Kopfs (Mitte, halbe Breite, halbe Tiefe, Scheitel) und die Matrix des Kopfs"""
    P, W, F, J = lade(name, tris if s.fein else max(170, tris // 9)); B = haltung(J, **pose); Q = np.concatenate([P, np.ones((len(P), 1))], 1); R = np.stack([np.array(B[n]) for n in KNOCHEN]); X = np.einsum('vb,bij,vj->vi', W, R, Q)[:, :3]
    if M: X = (np.array(M) @ np.concatenate([X, np.ones((len(X), 1))], 1).T).T[:, :3]
    kopf = sorted({v for f in F if f[2] == 'head' for v in f[0] if P[v][2] > J['Head'].z + .03}) or [v for v in range(len(P)) if P[v][2] > J['Head'].z + .03]; K = P[kopf]; m = K[:, :].min(0), K.max(0); mitte = Vector(((m[0][0] + m[1][0]) / 2, (m[0][1] + m[1][1]) / 2, 0)); mass = (mitte.x, mitte.y, (m[1][0] - m[0][0]) / 2, (m[1][1] - m[0][1]) / 2, m[1][2]); uvl = s.uv(); vs = {}
    mund = set()
    if schutz: z1 = mass[4]; mund = {v for v in kopf if z1 - .235 < P[v][2] < z1 - .115 and P[v][1] < mitte.y - mass[3] * .12}
    def ecke(v, vor=False):
        k = (v, vor)
        if k not in vs: p = Vector(X[v]); vs[k] = s.bm.verts.new(p)
        return vs[k]
    for vv, uv, art in F:
        if art == 'opacity' and not haare: continue
        mu = schutz and art == 'head' and all(v in mund for v in vv)
        try: f = s.bm.faces.new([ecke(v) for v in vv])
        except ValueError: continue
        f.material_index = s.mi(schutz if mu else stoff(name, art, farben, masken))
        for l, q in zip(f.loops, uv): l[uvl].uv = q
        f.smooth = True
    KM = Matrix(np.array(M)) @ B['Head'] if M else B['Head']; return mass, KM

def helm(s, mass, KM, m='lack', schild=True):
    """Halbschale mit Schirm und Riemen, wie sie in Vietnam jeder trägt"""
    x, y, bx, by, z = mass; bx = max(bx, .078) + .022; by = max(by, .095) + .024; hz = .15; seg = 18 if s.fein else 7; ri = 5 if s.fein else 2; V = []; F = []
    for i in range(ri + 1):
        w = (i / ri) * math.pi / 2 * 1.06
        for k in range(seg): a = 2 * math.pi * k / seg; V.append(KM @ Vector((x + bx * math.sin(w) * math.cos(a), y + .008 + by * math.sin(w) * math.sin(a), z + .022 - hz + hz * math.cos(w))))
    for i in range(ri):
        for k in range(seg): j = (k + 1) % seg; F.append([(i + 1) * seg + k, (i + 1) * seg + j, i * seg + j, i * seg + k])
    s._netz(V, F, m)
    if s.fein:
        zr = z + .022 - hz + hz * math.cos(math.pi / 2 * 1.06); s.rohr([KM @ Vector((x + bx * .995 * math.cos(2 * math.pi * k / 18), y + .008 + by * .995 * math.sin(2 * math.pi * k / 18), zr)) for k in range(18)], .006, 'schwarz', 4, geschlossen=True)
        if schild: n = 7; A = [(-.9 + 1.8 * k / (n - 1)) for k in range(n)]; V = [KM @ Vector((x + bx * .98 * math.sin(a), y + .008 - by * .98 * math.cos(a), zr + .03)) for a in A] + [KM @ Vector((x + (bx + .012) * math.sin(a), y + .008 - (by + .055 * math.cos(a)) * math.cos(a) - .012, zr + .012)) for a in A]; s._netz(V, [[k, k + 1, n + k + 1, n + k][::-1] for k in range(n - 1)] , 'schwarz'); s._netz([v - Vector((0, 0, .004)) for v in V], [[k, k + 1, n + k + 1, n + k] for k in range(n - 1)], 'schwarz')
        for q in (-1, 1): s.rohr([KM @ Vector((x + q * bx * .93, y - .01, zr + .01)), KM @ Vector((x + q * bx * .72, y - .035, z - .2)), KM @ Vector((x, y - .055, z - .245))], .004, 'schwarz', 4)
def nonla(s, mass, KM):
    """Kegelhut aus Palmblättern"""
    x, y, bx, by, z = mass; r = .215; seg = 24 if s.fein else 8; M = KM @ Matrix.Translation((x, y + .01, z - .055)) @ Matrix.Rotation(math.radians(5), 4, 'X'); s.dreh([(r, 0), (r * .5, .085), (.004, .165)] if s.fein else [(r, 0), (.004, .165)], 'stroh', seg, M, zu=(False, False)); s.dreh([(.004, .158), (r * .985, -.003)], 'stroh', seg, M, zu=(False, False))
    if s.fein: s.rohr([M @ Vector((-bx, 0, .03)), KM @ Vector((x, y - .05, z - .245)), M @ Vector((bx, 0, .03))], .005, 'tuchblau', 4, rund=3)
