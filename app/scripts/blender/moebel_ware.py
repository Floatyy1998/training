# Waren, Pflanzkübel, Marktstand, Kaffeetische und Tauben für die 3D-Welt, aus fotografierten Vorlagen (Poly Haven, CC0).
# Zwei Wege in ein gemeinsames Bild (ware.webp 2048 x 2048, Deckkraft schneidet Blätter und Gitter aus):
#   ansicht: eine dichte Vorlage (Obsthaufen, Kistenwand, Zweig) wird gerade von vorn oder oben aufgenommen und liegt dann auf wenigen Dreiecken, Obsthaufen dazu als Höhenfeld
#   vorlage: die Vorlage selbst, stark vereinfacht, mit ihrem eigenen Bild in klein
# ware.a.webp: Rot Schatten in Ecken, Grün Rauheit, Blau wie stark das Stück seine eigene Farbe annimmt. ware.n.webp: Normalen.
# Netze im selben Format wie moebel.bin (siehe moebel.py), je Stück drei Fassungen. Aufruf: blender -b --factory-startup -P moebel_ware.py -- <Vorlagen> <lib/tex> <Zielordner> [Vorschaubild]
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_lib as L
A = L.args(); PH, TEX, OUT = A[:3]; SCHAU = A[3] if len(A) > 3 else None
PI = math.pi; R = lambda g, a: Matrix.Rotation(math.radians(g), 4, a); T = lambda x, y, z: Matrix.Translation((x, y, z)); G = lambda s: Matrix.Scale(s, 4)
L.reset(); sc = bpy.context.scene; L.gpu(); sc.render.engine = 'CYCLES'; os.makedirs(OUT, exist_ok=True); TMP = os.path.join(OUT, 'tmp'); os.makedirs(TMP, exist_ok=True); rng = np.random.default_rng(7)
N = 2048; farbe = np.zeros((N, N, 4), np.float32); farbe[..., :3] = .2; arm = np.zeros((N, N, 3), np.float32); arm[..., 0] = 1; arm[..., 1] = .8; norm = np.zeros((N, N, 3), np.float32); norm[:] = (.5, .5, 1)
glatt = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))

# ---------- Platz im Bild ----------
FACH = {}; regal = []   # Regal: [y, Höhe, x]
def platz(name, w, h):
    if name in FACH: assert FACH[name][2:] == (w, h), name; return FACH[name]
    w2, h2 = w + 8, h + 8; best = None
    for r in regal:
        if r[1] >= h2 and r[2] + w2 <= N and (best is None or r[1] < best[1]) and r[1] <= h2 * 1.5: best = r
    if best is None:
        y = sum(r[1] for r in regal); assert y + h2 <= N, 'Bild voll bei ' + name; best = [y, h2, 0]; regal.append(best)
    FACH[name] = (best[2] + 4, best[0] + 4, w, h); best[2] += w2; return FACH[name]
GROSS = dict(stuhl=(448, 448), blatt02=(448, 448), holz_v=(384, 176), holz_s=(176, 176), tischplatte=(256, 256), blatt_v=(176, 160), blatt_s=(160, 160), zunge_v=(208, 144), anth=(384, 384), laub=(320, 416), bluete=(256, 256), strauch_a=(176, 352), strauch_b=(160, 312), topf02=(320, 320), tuch=(256, 256), tontopf=(256, 256), staude=(192, 192), brett=(512, 192), **{n: (320, 240) for n in ('limette', 'orange', 'litschi', 'apfel', 'banane', 'zwiebel', 'batate', 'mango', 'granat', 'kraut')}, stuhl_v=(96, 176), stuhl_s=(112, 176), kiste_v=(320, 160), kiste_s=(224, 160), rotkiste_v=(288, 160), rotkiste_s=(200, 160), karton_v=(208, 160), karton_s=(144, 160), taube=(256, 128), erde=(128, 128), korb_v=(256, 88), korb_s=(176, 88), eisen=(32, 32), hell=(32, 32), fuss=(16, 16))
for n_, g_ in sorted(GROSS.items(), key=lambda q: -q[1][1]): platz(n_, *g_)   # hohe zuerst, dann passt alles
print('Bild belegt bis Zeile', sum(r[1] for r in regal), flush=True)
def lege(name, col, a, rau, tint=0., n=None, ao=None):
    """Legt ein Bild (h, w) in sein Fach, der Rand wird um 4 Punkte verlängert, Farbe läuft unter die ausgeschnittenen Stellen"""
    x, y, w, h = FACH[name]; col = np.clip(col[..., :3], 0, 1); a = np.ones((h, w)) if a is None else a
    if a.min() < .5:
        c, g = col * (a > .5)[..., None], (a > .5).astype(np.float32)
        for _ in range(9):   # Farbe nach außen wachsen lassen
            s = sum(np.roll(c, d, k) for d in (-1, 1) for k in (0, 1)); m = sum(np.roll(g, d, k) for d in (-1, 1) for k in (0, 1)); neu = (g < .5) & (m > .5); c[neu] = s[neu] / m[neu][:, None]; g[neu] = 1
        mittel = col[a > .5].mean(0) if (a > .5).any() else .2; c[g < .5] = mittel; col = c
    z = lambda b: np.pad(b, ((4, 4), (4, 4)) + ((0, 0),) * (b.ndim - 2), 'edge'); s = (slice(y - 4, y + h + 4), slice(x - 4, x + w + 4))
    farbe[s] = z(np.dstack([col, a])); voll = lambda v: np.broadcast_to(np.asarray(v, np.float32), (h, w)); arm[s] = z(np.dstack([voll(1. if ao is None else ao), voll(rau), voll(tint)])); norm[s] = z(np.dstack([n * .5 + .5]) if n is not None else np.broadcast_to(np.array([.5, .5, 1], np.float32), (h, w, 3)))
def bild(pfad, w, h, aus=None):
    """Bild laden, Zeile 0 oben, auf w x h verkleinert (aus: Ausschnitt x0, y0, x1, y1 in Anteilen)"""
    i = bpy.data.images.load(pfad, check_existing=False);   # eigene Kopie: Die Vorlage selbst bleibt in ihrem Farbraum
    i.colorspace_settings.name = 'Non-Color'; W, H = i.size; p = np.empty(W * H * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(H, W, 4)[::-1].copy(); bpy.data.images.remove(i)
    if aus: p = p[int(aus[1] * H):int(aus[3] * H), int(aus[0] * W):int(aus[2] * W)]
    return klein(p, w, h)
def klein(p, w, h):
    H, W = p.shape[:2]; ya = np.linspace(0, H, h + 1); xa = np.linspace(0, W, w + 1); c = np.zeros((H + 1, W + 1, p.shape[2]), np.float64); c[1:, 1:] = p.cumsum(0).cumsum(1)
    def an(y, x): y0 = np.floor(y).astype(int); x0 = np.floor(x).astype(int); fy = (y - y0)[:, None, None]; fx = (x - x0)[None, :, None]; y1 = np.minimum(y0 + 1, H); x1 = np.minimum(x0 + 1, W); return (c[y0][:, x0] * (1 - fy) + c[y1][:, x0] * fy) * (1 - fx) + (c[y0][:, x1] * (1 - fy) + c[y1][:, x1] * fy) * fx
    S = an(ya, xa); return ((S[1:, 1:] - S[:-1, 1:] - S[1:, :-1] + S[:-1, :-1]) / (H / h * W / w)).astype(np.float32)

# ---------- Vorlagen ----------
VOR = {}
def hol(id):
    if id in VOR: return VOR[id]
    da = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(PH, id, id + '.gltf')); neu = [o for o in bpy.data.objects if o not in da]; l = {}
    for o in neu:
        if o.type == 'MESH': m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); l[o.name] = o; o.hide_render = True
    VOR[id] = l; return l
def stell(o, M): q = bpy.data.objects.new('t', o.data); q.matrix_world = M; sc.collection.objects.link(q); q.hide_render = False; return q
def grenzen(obs): P = np.array([o.matrix_world @ v.co for o in obs for v in o.data.vertices]); return P.min(0), P.max(0)

# ---------- Aufnahmen ----------
cam = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .01; cam.data.clip_end = 50
sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.cycles.transparent_max_bounces = 24; vl = sc.view_layers[0]; vl.use_pass_diffuse_color = vl.use_pass_normal = vl.use_pass_z = vl.use_pass_ambient_occlusion = True
w0 = bpy.data.worlds.new('w'); sc.world = w0; w0.light_settings.distance = .12; sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); rl = nt.nodes.new('CompositorNodeRLayers'); fo = nt.nodes.new('CompositorNodeOutputFile'); fo.base_path = TMP; fo.format.file_format = 'OPEN_EXR'; fo.format.color_depth = '32'; fo.format.color_mode = 'RGBA'; fo.file_slots.clear()
for n, a in (('f', 'Image'), ('n', 'Normal'), ('z', 'Depth'), ('o', 'AO')): fo.file_slots.new(n); nt.links.new(rl.outputs[a], fo.inputs[n])
def nimm(n):
    p = os.path.join(TMP, n + '0001.exr'); i = bpy.data.images.load(p); i.colorspace_settings.name = 'Non-Color'; W, H = i.size; q = np.empty(W * H * 4, np.float32); i.pixels.foreach_get(q); bpy.data.images.remove(i); return q.reshape(H, W, 4)[::-1].copy()
def ansicht(name, obs, von, mitte, breit, hoch, px, rau=.6, tint=0., farb=None, schwelle=.5, umfeld=True, dicht=False):
    """Gerade Aufnahme. von: 'o' oben, 'v' vorn (schaut nach +y), 's' Seite (schaut nach -x). Rückgabe: Höhe über der Mitte je Bildpunkt (auf den Betrachter zu)"""
    w, h = px; platz(name, w, h); X, Y, Z = dict(o=((1, 0, 0), (0, 1, 0), (0, 0, 1)), v=((1, 0, 0), (0, 0, 1), (0, -1, 0)), s=((0, 1, 0), (0, 0, 1), (1, 0, 0)))[von]; M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = Vector(mitte) + Vector(Z) * 5; cam.matrix_world = M; cam.data.ortho_scale = max(breit, hoch); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.pixel_aspect_x = 1; sc.render.pixel_aspect_y = 1
    # Seitenverhältnis des Fachs und des Ausschnitts dürfen verschieden sein
    q = (breit / hoch) / (w / h)
    if q >= 1: sc.render.pixel_aspect_x = q; cam.data.ortho_scale = breit if w * q >= h else hoch
    else: sc.render.pixel_aspect_y = 1 / q; cam.data.ortho_scale = hoch if h / q >= w else breit
    leuchte(obs, True); bpy.ops.render.render(); q = nimm('f'); a = q[..., 3]; col = q[..., :3] / np.maximum(a, .02)[..., None]; leuchte(obs, False); bpy.ops.render.render(); n = nimm('n')[..., :3]; z = nimm('z')[..., 0]; ao = nimm('o')[..., 0]
    n = np.stack([n @ np.array(X), n @ np.array(Y), n @ np.array(Z)], -1); n[n[..., 2] < 0] *= -1; n[..., 2] = np.maximum(n[..., 2], .25); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); n[a < .3] = (0, 0, 1)
    srgb = np.where(col <= .0031308, col * 12.92, 1.055 * np.clip(col, 1e-9, 1) ** (1 / 2.4) - .055); t = tint(srgb) if callable(tint) else tint; srgb = farb(srgb) if farb else srgb
    if dicht: k = np.clip(ao, 0, 1); srgb = np.clip(srgb, 0, 1) * (.42 + .62 * k[..., None]) * a[..., None] + .05 * (1 - a[..., None]); a = np.ones_like(a); z[z > 50] = 5.1   # Haufen: Lücken sind dunkel statt offen
    lege(name, srgb, glatt(schwelle - .3, schwelle + .3, a), rau, t, n, np.clip(ao if umfeld else np.ones_like(ao), 0, 1) * .75 + .25); return np.where(a > .5, 5 - z, np.nan)
def leuchte(obs, an):
    """Für die Farbe leuchtet das Material mit seiner Grundfarbe: So misst die Aufnahme genau die Farbe der Vorlage"""
    for m in {m for o in obs for m in o.data.materials}:
        k = m.node_tree; aus = next(n for n in k.nodes if n.type == 'OUTPUT_MATERIAL'); b = next(n for n in k.nodes if n.type == 'BSDF_PRINCIPLED')
        if 'le' not in k.nodes:
            e = k.nodes.new('ShaderNodeEmission'); t = k.nodes.new('ShaderNodeBsdfTransparent'); x = k.nodes.new('ShaderNodeMixShader'); x.name = 'le'; k.links.new(t.outputs[0], x.inputs[1]); k.links.new(e.outputs[0], x.inputs[2]); f, a = b.inputs['Base Color'], b.inputs['Alpha']; e.inputs[0].default_value = f.default_value; x.inputs[0].default_value = a.default_value
            if f.links: k.links.new(f.links[0].from_socket, e.inputs[0])
            if a.links: k.links.new(a.links[0].from_socket, x.inputs[0])
        k.links.new((k.nodes['le'] if an else b).outputs[0], aus.inputs[0])
def weg(obs): [bpy.data.objects.remove(o) for o in obs]

# ---------- Netze ----------
class Netz:
    def __init__(s): s.P, s.N, s.U = [], [], []
    def uv(s, f, u, v): x, y, w, h = FACH[f]; return ((x + .5 + u * (w - 1)) / N, (y + .5 + v * (h - 1)) / N)   # v = 0 oben
    def tri(s, p, n, u):
        q = (Vector(p[1]) - Vector(p[0])).cross(Vector(p[2]) - Vector(p[0]))
        if q.dot(Vector(n[0]) + Vector(n[1]) + Vector(n[2])) < 0: p, n, u = [p[0], p[2], p[1]], [n[0], n[2], n[1]], [u[0], u[2], u[1]]   # die Vorderseite liegt immer auf der Seite der Normalen
        s.P += [tuple(q) for q in p]; g = (Vector(p[1]) - Vector(p[0])).cross(Vector(p[2]) - Vector(p[0])); g = g.normalized() if g.length > 1e-9 else Vector((0, 0, 1)); s.N += [tuple(Vector(q).normalized() if Vector(q).length > 1e-3 else g) for q in n]; s.U += list(u)
    def vier(s, p, f, uv=((0, 1), (1, 1), (1, 0), (0, 0)), n=None):
        """Viereck: unten links, unten rechts, oben rechts, oben links, von vorn gesehen"""
        p = [Vector(q) for q in p]; m = [(p[1] - p[0]).cross(p[3] - p[0])] * 4 if n is None else n; u = [s.uv(f, *q) for q in uv]; s.tri([p[0], p[1], p[2]], [m[0], m[1], m[2]], u[:3]); s.tri([p[0], p[2], p[3]], [m[0], m[2], m[3]], [u[0], u[2], u[3]])
    def karte(s, M, w, h, f, nx=1, ny=2, bieg=0., mitte=None, uv=(0, 0, 1, 1)):
        """Karte in der Ebene x/z mit Fuß im Ursprung, oben nach vorn (-y) gebogen. mitte: Normalen zeigen von dort weg wie bei einem runden Busch"""
        q = lambda i, j: M @ Vector(((i / nx - .5) * w, -bieg * (j / ny) ** 2, h * j / ny)); d = (M.to_3x3() @ Vector((0, -1, 0))).normalized()
        nn = lambda p: d if mitte is None else ((p - Vector(mitte)).normalized() + Vector((0, 0, .35)) + d * .25)
        for i in range(nx):
            for j in range(ny): e = [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]; U = lambda a, b: (uv[0] + (uv[2] - uv[0]) * a / nx, uv[3] - (uv[3] - uv[1]) * b / ny); s.vier(e, f, (U(i, j), U(i + 1, j), U(i + 1, j + 1), U(i, j + 1)), [nn(p) for p in e])
    def quader(s, a, b, f, M=Matrix(), ohne='', kachel=1.):
        """Quader mit einem Holz- oder Stoffbild; das Bild ist kachel Meter breit, größere Flächen strecken es"""
        (x0, y0, z0), (x1, y1, z1) = a, b; F = dict(v=((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), h=((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), l=((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), r=((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), o=((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), u=((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)))
        for k, p in F.items():
            if k in ohne: continue
            p = [M @ Vector(q) for q in p]; w, h = (p[1] - p[0]).length, (p[3] - p[0]).length; x = min(1, max(w, h) / kachel); y = min(1, min(w, h) / kachel); o = (w * 7.3 + h * 3.1 + p[0].x * 2.7 + p[0].z * 1.9) % 1 * (1 - y)
            s.vier(p, f, ((0, o + y), (x, o + y), (x, o), (0, o)) if w >= h else ((0, o), (0, o + y), (x, o + y), (x, o))[::-1] if False else (((0, o), (0, o + y), (x, o + y), (x, o)) if w < h else None))
    def rohr(s, a, b, r, f, n=5, r2=None):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); x = d.orthogonal().normalized(); y = d.cross(x); r2 = r if r2 is None else r2; c = [(x * math.cos(2 * PI * k / n) + y * math.sin(2 * PI * k / n)) for k in range(n)]
        for k in range(n): p, q = c[k], c[(k + 1) % n]; s.vier([a + p * r, a + q * r, b + q * r2, b + p * r2], f, ((0, k / n), (0, (k + 1) / n), (1, (k + 1) / n), (1, k / n)), [p, q, q, p])
    def haufen(s, f, hoehe, nx, ny, breit, tief, M, zmin=0.):
        """Höhenfeld aus einer Aufnahme von oben. Normalen zeigen nach oben, das Relief steht im Normalenbild"""
        H, W = hoehe.shape; g = np.zeros((ny + 1, nx + 1))
        for j in range(ny + 1):
            for i in range(nx + 1): a, b = int(i / nx * (W - 1)), int(j / ny * (H - 1)); r = max(2, W // nx // 3); t = hoehe[max(0, b - r):b + r + 1, max(0, a - r):a + r + 1]; t = t[~np.isnan(t)]; g[j, i] = np.percentile(t, 65) if len(t) > 4 else zmin
        up = M.to_3x3() @ Vector((0, 0, 1)); q = lambda i, j: M @ Vector(((i / nx - .5) * breit, (.5 - j / ny) * tief, g[j, i]))
        for j in range(ny):
            for i in range(nx): s.vier([q(i, j + 1), q(i + 1, j + 1), q(i + 1, j), q(i, j)], f, ((i / nx, (j + 1) / ny), ((i + 1) / nx, (j + 1) / ny), ((i + 1) / nx, j / ny), (i / nx, j / ny)), [up] * 4)
    def vorlage(s, fein, f, M=Matrix(), mitte=None):
        """fein: (P, N, U) einer vereinfachten Vorlage"""
        P, Nn, U = fein; m = M.to_3x3()
        for k in range(0, len(P), 3): p = [M @ Vector(q) for q in P[k:k + 3]]; s.tri(p, [(m @ Vector(q)) if mitte is None else (m @ Vector(q)).normalized() * .4 + (e - Vector(mitte)).normalized() + Vector((0, 0, .3)) for q, e in zip(Nn[k:k + 3], p)], [s.uv(f, *q) for q in U[k:k + 3]])
    def dazu(s, o, M=Matrix()): m = M.to_3x3(); s.P += [tuple(M @ Vector(p)) for p in o.P]; s.N += [tuple(m @ Vector(p)) for p in o.N]; s.U += o.U; return s
    def zahl(s): return len(s.P) // 3
def vereinfacht(obs, soll, M=Matrix(), dick=None):
    """Vorlage auf etwa soll Dreiecke bringen, mit ihrem eigenen Bildplatz (Anteile, v = 0 oben)"""
    P, Nn, U = [], [], []; summe = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs)
    for o in obs:
        q = o.copy(); q.data = o.data.copy(); sc.collection.objects.link(q); q.hide_render = True; bpy.context.view_layer.objects.active = q; q.data.transform(M); w = q.modifiers.new('w', 'WELD'); w.merge_threshold = .0004; d = q.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, soll / summe); d.use_collapse_triangulate = True
        e = q.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); uv = e.uv_layers[0].data
        for t in e.loop_triangles:
            for l in t.loops: P.append(tuple(e.vertices[e.loops[l].vertex_index].co)); Nn.append(tuple(e.corner_normals[l].vector)); a = uv[l].uv; U.append((min(1, max(0, a.x)), min(1, max(0, 1 - a.y))))
        q.to_mesh_clear(); bpy.data.objects.remove(q)
    return P, Nn, U
def eigenbild(name, id, stamm, px, rau=None, tint=0., farb=None, alpha=False):
    """Bild einer Vorlage klein ins gemeinsame Bild"""
    platz(name, px, px); d = os.path.join(PH, id, 'textures'); l = os.listdir(d); f = lambda *k: next((os.path.join(d, x) for x in l if x.startswith(stamm) and any(q in x for q in k)), None); c = bild(f('_diff'), px, px); n = f('_nor_gl'); n = bild(n, px, px)[..., :3] * 2 - 1 if n else None; r = f('_rough', '_arm'); r = bild(r, px, px)[..., 1] if r else .7 if rau is None else rau
    lege(name, farb(c[..., :3]) if farb else c, glatt(.2, .8, c[..., 3]) if alpha and c.shape[2] > 3 else None, r if rau is None else rau, tint(c[..., :3]) if callable(tint) else tint, n)
def stoffbild(name, id, w, h, aus=(0, 0, 1, 1), mal=(1, 1, 1), rau=None, tint=0.):
    platz(name, w, h); d = os.path.join(TEX, id); c = bild(os.path.join(d, 'color.jpg'), w, h, aus)[..., :3] * np.array(mal); n = bild(os.path.join(d, 'normal.jpg'), w, h, aus)[..., :3] * 2 - 1; r = bild(os.path.join(d, 'rough.jpg'), w, h, aus)[..., 0] if rau is None else rau; lege(name, c, None, r, tint, n)

grau = lambda c: (c @ np.array([.3, .59, .11]))[..., None].repeat(3, 2)
# ---------- Obst und Gemüse als Haufen ----------
HAUF = {}
def haufen(name, id, gross, hell=(1, 1, 1), rau=.45, liegt=False, teile=None, tint=0., farb=None, px=(320, 240), dichte=1.):
    b, t = .5, .375; l = [o for n, o in hol(id).items() if teile is None or any(k in n for k in teile)]; obs = []; k = 0
    lo, hi = grenzen([l[0]]); d = max(hi - lo) * gross * (.62 if liegt else .86) / dichte; ny = int(t / (d * .87)) + 2; nx = int(b / d) + 2
    for lage in range(3):
        for j in range(ny):
            for i in range(nx):
                o = l[int(rng.integers(len(l)))]; lo, hi = grenzen([o]); m = (lo + hi) / 2; x = (i + (j % 2) * .5 + lage * .5 - .5) * d - b / 2 + rng.normal(0, d * .08); y = (j + lage * .33 - .3) * d * .87 - t / 2 + rng.normal(0, d * .08); z = lage * d * .62 + .07 * (1 - (2 * x / b) ** 2) * (1 - (2 * y / t) ** 2) - .02 - d * 1.2 + rng.normal(0, d * .07)
                if lage == 2 and rng.random() > .55: continue
                dreh = R(rng.random() * 360, 'Z') @ (R(rng.normal(0, 20), 'X') if liegt else R(rng.random() * 360, 'X') @ R(rng.random() * 360, 'Y')); obs.append(stell(o, T(x, y, z) @ dreh @ G(gross * (.9 + .2 * rng.random())) @ T(*-m)))
    HAUF[name] = ansicht(name, obs, 'o', (0, 0, 0), b, t, px, rau, tint, (lambda c: (farb(c) if farb else c) * np.array(hell)), dicht=True); weg(obs)
haufen('limette', 'food_lime_01', 1.); haufen('orange', 'lemon', .95, farb=lambda c: grau(c) * np.array([1.35, .72, .12]) + .0, rau=.42); haufen('litschi', 'food_lychee_01', 1.1); haufen('apfel', 'food_apple_01', .85, rau=.35)
haufen('banane', 'bananas', 1., liegt=True, teile=['bunch'], dichte=1.5); haufen('zwiebel', 'yellow_onion', .9); haufen('batate', 'sweet_potato', 1.35, liegt=True); haufen('mango', 'food_pears_asian_01', 1.0, farb=lambda c: c * np.array([1.08, .93, .55])); haufen('granat', 'food_pomegranate_01', .85); haufen('kraut', 'weed_plant_02', .9, liegt=True, teile=['_a_', '_b_'], rau=.6, dichte=2.4)

# ---------- Kistenwände, Körbe, Karton ----------
def wand(name, id, px, farb=None, tint=0., rau=.5):
    o = list(hol(id).values()); obs = [stell(q, Matrix()) for q in o]; lo, hi = grenzen(obs); m = (lo + hi) / 2; h = hi[2] - lo[2]; mm = {}
    # nur die vordere Hälfte, sonst scheint die hintere Wand durch die Löcher
    cam.data.clip_end = 5 + .0; ansicht(name + '_v', obs, 'v', m, hi[0] - lo[0], h, px, rau, tint, farb, umfeld=False); ansicht(name + '_s', obs, 's', m, hi[1] - lo[1], h, (int(px[0] * .7) // 8 * 8, px[1]), rau, tint, farb, umfeld=False); cam.data.clip_end = 50; weg(obs); return (hi[0] - lo[0], hi[1] - lo[1], h)
K2 = wand('kiste', 'plastic_crate_02', (320, 160), farb=lambda c: np.clip(grau(c) * 1.75, 0, 1), tint=1.); K3 = wand('rotkiste', 'plastic_crate_03', (288, 160)); KW = wand('korb', 'wicker_basket_01', (256, 88), farb=lambda c: c * np.array([1.9, 1.75, 1.5]), rau=.75); KK = wand('karton', 'cardboard_box_01', (208, 160), farb=lambda c: np.clip(c * 1.05, 0, 1), rau=.85)
stoffbild('brett', 'weathered_planks', 512, 192, (0, 0, 1, .4), (1.15, 1.05, .92)); 
def tuchbild():
    """Segeltuch: das Gewebe ist aus dieser Größe nicht mehr zu sehen, wohl aber leichte Flecken und Falten"""
    c = bild(os.path.join(TEX, 'Fabric062', 'color.jpg'), 64, 64)[..., :3]; c = np.tile(c, (4, 4, 1)); c = c.mean((0, 1)) + (c - c.mean((0, 1))) * .5; g = np.random.default_rng(4); f = sum(L.resize(g.random((n, n, 1)), 256, 256)[..., 0] * a for n, a in ((5, .5), (13, .3), (40, .2))) - .5; return np.clip(c * 1.02 * (1 + f * .16)[..., None], 0, 1)
lege('tuch', tuchbild(), None, .88, 1.); stoffbild('erde', 'Ground067', 128, 128, (0, 0, .5, .5), (.6, .52, .45)); platz('eisen', 32, 32); lege('eisen', np.full((32, 32, 3), .21), None, .5); platz('hell', 32, 32); lege('hell', np.full((32, 32, 3), .8), None, .4)
def kiste(s, M, art, maß, inhalt, fein, skal=(1, 1, 1), voll=.72):
    b, t, h = [a * k for a, k in zip(maß, skal)]; x, y = b / 2, t / 2; e = .0 if art == 'karton' else .02 if art == 'korb' else .004
    for f, p in ((art + '_v', ((-x + e, -y + e, 0), (x - e, -y + e, 0), (x, -y, h), (-x, -y, h))), (art + '_v', ((x - e, y - e, 0), (-x + e, y - e, 0), (-x, y, h), (x, y, h))), (art + '_s', ((x - e, -y + e, 0), (x - e, y - e, 0), (x, y, h), (x, -y, h))), (art + '_s', ((-x + e, y - e, 0), (-x + e, -y + e, 0), (-x, -y, h), (-x, y, h)))): s.vier([M @ Vector(q) for q in p], f)
    if inhalt: nx, ny = ((9, 7) if fein == 2 else (5, 3) if fein == 1 else (1, 1)); s.haufen(inhalt, HAUF[inhalt] if fein else np.zeros((9, 9)) + .05, nx, ny, b * .97, t * .97, M @ T(0, 0, h * voll))
    else: s.vier([M @ Vector(q) for q in ((-x, -y, .01), (x, -y, .01), (x, y, .01), (-x, y, .01))], 'erde')

# ---------- Pflanzen ----------
def zweig(name, id, teil, px, von='v', **kw):
    obs = [stell(q, Matrix()) for n, q in hol(id).items() if teil in n]; lo, hi = grenzen(obs); m = (lo + hi) / 2; k = 0 if von == 'v' else 1; w, h = hi[k] - lo[k], hi[2] - lo[2]; ansicht(name, obs, von, m, w, h, px, kw.pop('rau', .55), schwelle=kw.pop('schwelle', .42), umfeld=True, **kw); weg(obs); return w, h
LA = zweig('laub', 'potted_plant_01', '_leaves', (320, 416), schwelle=.35)
def blueten():
    """Blütendolde: nur die Blüten eines Zweigs, von oben gesehen, farblos. Die Farbe bekommt jedes Stück für sich"""
    obs = [stell(q, Matrix()) for n, q in hol('periwinkle_plant').items() if '_01_' in n]; lo, hi = grenzen(obs); m = (lo + hi) / 2; ansicht('bluete', obs, 'o', m, max(hi - lo) * .8, max(hi - lo) * .8, (256, 256), .55, umfeld=False); weg(obs); x, y, w, h = FACH['bluete']; c = farbe[y:y + h, x:x + w].copy(); n = norm[y:y + h, x:x + w].copy() * 2 - 1
    rosa = np.clip((c[..., 2] - c[..., 1]) * 9, 0, 1) * np.clip((c[..., 0] - c[..., 1]) * 6, 0, 1); a = glatt(.25, .6, rosa) * c[..., 3]; g = c[..., 0:1].repeat(3, 2); g = np.clip(g / max(.05, np.percentile(g[a > .5], 92)) * .95, 0, 1); A0, G0 = a.copy(), g.copy(); N0 = n.copy()
    for d, (dy, dx) in enumerate(((20, 34), (-38, 12), (30, -30), (-14, -44), (44, 6), (6, 60), (-52, -20))):   # mehrere Lagen übereinander, sonst stehen nur sieben Blüten im Bild
        q, f, m = (np.roll(np.rot90(v, d % 4 + 1), (dy, dx), (0, 1)) for v in (A0, G0, N0)); y_, x_ = np.mgrid[0:h, 0:w]; q = q * (np.hypot(x_ - w / 2, y_ - h / 2) < w * .47); neu = q > a * .9; a = np.where(neu, q, a); g = np.where(neu[..., None], f * (.86 + .03 * d), g)
    print('Blüten Anteil', (a > .5).mean(), flush=True); lege('bluete', g, a, .55, 1., n)
blueten()
S1 = zweig('strauch_a', 'shrub_03', '_a', (176, 352)); S2 = zweig('strauch_b', 'shrub_03', '_b', (160, 312))
eigenbild('topf02', 'potted_plant_02', 'potted_plant_02_pot', 320); eigenbild('blatt02', 'potted_plant_02', 'potted_plant_02_leaves', 448); eigenbild('tontopf', 'planter_pot_clay', 'planter_pot_clay', 256); eigenbild('anth', 'anthurium_botany_01', 'anthurium_botany_01', 384)
eigenbild('stuhl', 'outdoor_table_chair_set_01', 'outdoor_table_chair_set_01_chair', 448); 
def fuss(l): lo, hi = grenzen(l); return T(-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])
pp = hol('potted_plant_02'); ton = hol('planter_pot_clay'); bx = hol('planter_box_01'); an = hol('anthurium_botany_01'); teil = lambda d, k: [o for n, o in d.items() if k in n]
def busch(s, karten, zahl, mitte, r, z, skala, neig=(8, 52), saat=1, ny=2):
    g = np.random.default_rng(saat)
    for k in range(zahl):
        f, (w, h) = karten[k % len(karten)]; a = 360 * (k * .381966 + g.random() * .06); n = neig[0] + (neig[1] - neig[0]) * ((k + .5) / zahl) ** .8; q = skala * (.85 + .3 * g.random()) * (1 - .25 * k / zahl); M = T(mitte[0], mitte[1], z) @ R(a, 'Z') @ T(0, -r * ((k + .5) / zahl) ** .5, 0) @ R(n, 'X') @ R(g.random() * 40 - 20, 'Z')
        u = (0, 0, 1, 1)
        if f == 'laub': u = [(0, .05, .55, .55), (.45, .05, 1, .55), (.1, .4, .6, .95), (.4, .42, .95, .97)][k % 4]; w, h = w * .55, h * .5
        s.karte(M, w * q, h * q, f, 1, ny, bieg=.06 * q, mitte=(mitte[0], mitte[1], z + .1), uv=u)
def dolden(s, zahl, mitte, rx, ry, rz, gross, saat=1):
    """Blüten außen auf der Kuppel eines Buschs, jede schaut nach außen"""
    g = np.random.default_rng(saat)
    for k in range(zahl):
        a = k * 2.39996 + g.random() * .5; h = .08 + .9 * (k + .5) / zahl; q = math.sqrt(max(0, 1 - h * h)); d = Vector((math.cos(a) * q, math.sin(a) * q, h)); tief = .78 + .24 * g.random(); p = Vector(mitte) + Vector((d.x * rx, d.y * ry, d.z * rz)) * tief; w = gross * (.75 + .5 * g.random()); x = d.orthogonal().normalized(); x = (Matrix.Rotation(g.random() * 6, 4, d) @ x); y = d.cross(x); s.vier([p - x * w / 2 - y * w / 2, p + x * w / 2 - y * w / 2, p + x * w / 2 + y * w / 2, p - x * w / 2 + y * w / 2], 'bluete', n=[d + Vector((0, 0, .3))] * 4)
def aufnahme(name, obs, von, px, **kw): obs = [stell(q, Matrix()) for q in obs]; lo, hi = grenzen(obs); d = hi - lo; w = (d[0], d[1]) if von == 'o' else (d[0] if von == 'v' else d[1], d[2]); ansicht(name, obs, von, (lo + hi) / 2, *w, px, **kw); weg(obs); return w
HV = aufnahme('holz_v', bx.values(), 'v', (384, 176), rau=.85); HS = aufnahme('holz_s', bx.values(), 's', (176, 176), rau=.85); TP = aufnahme('tischplatte', teil(hol('outdoor_table_chair_set_01'), '01_table'), 'o', (256, 256), rau=.55)
BV = aufnahme('blatt_v', teil(pp, 'leaves'), 'v', (176, 160)); BS = aufnahme('blatt_s', teil(pp, 'leaves'), 's', (160, 160)); ZV = aufnahme('zunge_v', teil(an, '01_b'), 'v', (208, 144))
def kreuz(s, karten, z, k=1.):
    for i, (f, (w, h)) in enumerate(karten): s.karte(T(0, 0, z) @ R(i * 180 / len(karten), 'Z') @ T(0, 0, 0), w * k, h * k, f, 1, 1, mitte=(0, 0, z - .2))
def topf(l):
    """Tontopf mit blühendem Strauch"""
    s = Netz(); M = fuss(list(ton.values())); k = 2.05; s.vorlage(vereinfacht(list(ton.values()), (230, 90, 24)[l]), 'tontopf', G(k) @ M); c = [Vector((math.cos(a) * .2, math.sin(a) * .2, .4)) for a in np.linspace(0, 2 * PI, 7 if l else 11)]
    for a, b in zip(c, c[1:]): s.tri([(0, 0, .41), a, b], [(0, 0, 1)] * 3, [s.uv('erde', .5, .5), s.uv('erde', .5 + a.x * 2, .5 + a.y * 2), s.uv('erde', .5 + b.x * 2, .5 + b.y * 2)])
    busch(s, [('laub', LA)], (46, 20, 7)[l], (0, 0), .12, .36, (1.0, 1.12, 1.4)[l], (4, 84), 3, (3, 2, 1)[l]); dolden(s, (44, 24, 9)[l], (0, 0, .45), .31, .31, .25, (.13, .16, .22)[l]); return s
def topf_blatt(l):
    """Bauchiger Topf mit großen Blättern, wie er in Südostasien vor den Häusern steht"""
    s = Netz(); M = fuss(teil(pp, 'pot')); s.vorlage(vereinfacht(teil(pp, '_pot'), (320, 110, 30)[l]), 'topf02', M); s.vorlage(vereinfacht(teil(pp, 'leaves'), (1050, 460)[l]), 'blatt02', M, (0, 0, .45)) if l < 2 else kreuz(s, [('blatt_v', BV), ('blatt_s', BS), ('blatt_v', BV)], .21); c = [Vector((math.cos(a) * .2, math.sin(a) * .2, .31)) for a in np.linspace(0, 2 * PI, 9)]
    for a, b in zip(c, c[1:]): s.tri([(0, 0, .325), a, b], [(0, 0, 1)] * 3, [s.uv('erde', .5, .5), s.uv('erde', .5 + a.x * 2, .5 + a.y * 2), s.uv('erde', .5 + b.x * 2, .5 + b.y * 2)])
    return s
def topf_zunge(l):
    """Pflanze mit langen dunklen Blättern im Tontopf"""
    s = Netz(); k = 1.75; s.vorlage(vereinfacht(list(ton.values()), (200, 80, 24)[l]), 'tontopf', G(k) @ fuss(list(ton.values()))); o = teil(an, '01_b'); s.vorlage(vereinfacht(o, (1200, 480)[l]), 'anth', T(0, 0, .33) @ G(1.15) @ fuss(o), (0, 0, .4)) if l < 2 else kreuz(s, [('zunge_v', ZV)] * 3, .33, 1.15); return s
def kasten(l):
    """Pflanzkasten aus Brettern mit Sträuchern und Blüten"""
    s = Netz(); x, y, h = .54, .21, .44
    for f, p in (('holz_v', ((-x, -y, 0), (x, -y, 0), (x, -y, h), (-x, -y, h))), ('holz_v', ((x, y, 0), (-x, y, 0), (-x, y, h), (x, y, h))), ('holz_s', ((x, -y, 0), (x, y, 0), (x, y, h), (x, -y, h))), ('holz_s', ((-x, y, 0), (-x, -y, 0), (-x, -y, h), (-x, y, h)))): s.vier(p, f)
    if l < 2:   # Dicke der Bretter von oben
        for a, b in (((-x, -y, h - .01), (x, -y + .03, h)), ((-x, y - .03, h - .01), (x, y, h)), ((-x, -y, h - .01), (-x + .03, y, h)), ((x - .03, -y, h - .01), (x, y, h))): s.quader(a, b, 'brett', ohne='u')
    s.vier([(-.5, -.18, .4), (.5, -.18, .4), (.5, .18, .4), (-.5, .18, .4)], 'erde')
    for k, x in enumerate((-.36, -.12, .12, .36)): busch(s, [('laub', LA), ('laub', LA), ('strauch_a', S1) if k % 2 else ('laub', LA)], (13, 6, 2)[l], (x, 0), .09, .38, (.85, 1.0, 1.4)[l], (4, 74), 20 + k, (3, 2, 1)[l])
    dolden(s, (40, 24, 10)[l], (0, 0, .46), .56, .27, .26, (.12, .15, .22)[l], 5)
    return s

# ---------- Waren ----------
def bananenstaude(s, x, y, z, k=1.): s.karte(T(x, y, z - .3 * k), .3 * k, .3 * k, 'staude', 1, 1); s.karte(T(x, y, z - .3 * k) @ R(80, 'Z'), .3 * k, .3 * k, 'staude', 1, 1)
o = [stell(q, R(90, 'X')) for q in teil(hol('bananas'), 'bunch')]; lo, hi = grenzen(o); ansicht('staude', o, 'v', (lo + hi) / 2, max(hi - lo), max(hi - lo), (192, 192), .5); weg(o)
def auslage(l):
    """Ware vor einem offenen Laden: zwei Stufen mit Kisten und Körben voller Obst, darüber hängen Bananen"""
    s = Netz(); f = 2 - l
    for y0, y1, z in ((-.36, -.02, .24), (0, .32, .5)): s.quader((-.86, y0, z - .03), (.86, y1, z), 'brett', ohne='' if l < 2 else 'uh'); s.quader((-.84, y0 + .02, .0 if y0 < -.1 else .24), (.84, y0 + .04, z - .03), 'brett', ohne='houlr')
    for x in (-.84, .84): s.quader((x - .02, .27, 0), (x + .02, .31, 1.95), 'brett', ohne='uo' if l < 2 else 'uohlr')
    s.rohr((-.84, .29, 1.9), (.84, .29, 1.9), .014, 'eisen', 5 if l < 2 else 3)
    for k, (x, w) in enumerate(((-.57, 'orange'), (0, 'limette'), (.57, 'mango'))): kiste(s, T(x, -.2, .25) @ R(10, 'X') @ R((3, -2, 2)[k], 'Z'), 'kiste', K2, w, f, (1.06, .8, .82), .62)
    for k, (x, a, m, w) in enumerate(((-.62, 'korb', KW, 'litschi'), (-.2, 'karton', KK, 'zwiebel'), (.22, 'korb', KW, 'granat'), (.64, 'korb', KW, 'kraut'))): kiste(s, T(x, .17, .5) @ R(8, 'X') @ R((-3, 2, 4, -2)[k], 'Z'), a, m, w, max(0, f - (0 if l else 0)), (1.02, .98, 1.2) if a == 'korb' else (1.0, .56, .5), .66)
    for k, x in enumerate((-.66, -.4, -.08, .3, .62)[:5 if l < 2 else 3]): bananenstaude(s, x, .27, 1.89 - .04 * (k % 3), 1.05 + .1 * (k % 2))
    return s
def stand(l):
    """Marktstand: Holzgestell, Stoffdach mit Behang, davor und darauf Kisten mit Obst und Gemüse"""
    s = Netz(); f = 2 - l; q = 'uo' if l < 2 else 'uohr'
    for x in (-1.08, 1.03): s.quader((x, -.62, 0), (x + .05, -.57, 2.02), 'brett', ohne=q); s.quader((x, .57, 0), (x + .05, .62, 2.4), 'brett', ohne=q)
    m, n = ((5, 6), (2, 6), (1, 1))[l]; V = lambda i, j: Vector((-1.15 + 2.3 * i / n, -.95 + 1.7 * j / m, 2.0 + .45 * j / m - (.05 * math.sin(PI * j / m) if m > 1 else 0) - (.03 * math.sin(PI * i / n) if n > 1 else 0) + (.012 if i % 2 else 0)))
    for i in range(n):
        for j in range(m): s.vier([V(i, j), V(i + 1, j), V(i + 1, j + 1), V(i, j + 1)], 'tuch', ((i / n, 1 - j / m), ((i + 1) / n, 1 - j / m), ((i + 1) / n, 1 - (j + 1) / m), (i / n, 1 - (j + 1) / m)))
        a, b = V(i, 0), V(i + 1, 0); c = Vector((0, -.012, -.19)); s.vier([a + c, b + c, b, a], 'tuch', ((i / n, .14), ((i + 1) / n, .14), ((i + 1) / n, 0), (i / n, 0)))
    s.quader((-1.05, -.6, .64), (1.05, .5, .68), 'brett', ohne='u' if l < 2 else 'uh'); s.vier([(-1.04, -.6, .1), (1.04, -.6, .1), (1.04, -.6, .64), (-1.04, -.6, .64)], 'tuch', ((0, 1), (1, 1), (1, .7), (0, .7)))
    for k, (x, w) in enumerate(((-.78, 'orange'), (-.26, 'apfel'), (.26, 'limette'), (.78, 'batate'))): kiste(s, T(x, -.37, .7) @ R(13, 'X'), 'kiste', K2, w, f, (1.02, 1.0, .72), .6)
    for k, (x, a, mm, w) in enumerate(((-.72, 'rotkiste', K3, 'zwiebel'), (-.18, 'korb', KW, 'granat'), (.3, 'karton', KK, 'mango'), (.76, 'rotkiste', K3, 'kraut'))): kiste(s, T(x, .16, .72) @ R(12, 'X'), a, mm, w, min(f, 1) if l else 2, (1.05, 1.35, .62) if a == 'rotkiste' else (1.2, 1.1, 1.3) if a == 'korb' else (1.05, .72, .55), .66)
    if l < 2: kiste(s, T(-.5, -.86, 0) @ R(5, 'Z'), 'rotkiste', K3, 'batate', f, voll=.6); kiste(s, T(.35, -.88, 0) @ R(-6, 'Z'), 'karton', KK, 'banane', f, (1, .75, .7), .6)
    for x in ((-.8, -.5, .55, .85) if l < 2 else ()): bananenstaude(s, x, -.5, 1.93, 1.1)
    return s
def kisten(l):
    s = Netz(); f = 2 - l; kiste(s, T(-.22, .05, 0), 'kiste', K2, None, f); kiste(s, T(-.21, .04, .235) @ R(5, 'Z'), 'kiste', K2, None, f); kiste(s, T(-.23, .06, .47) @ R(-4, 'Z'), 'kiste', K2, 'orange', f, voll=.66)
    kiste(s, T(.27, .06, 0) @ R(86, 'Z'), 'karton', KK, None, f, (1.05, .8, .9)); kiste(s, T(.27, .05, .31) @ R(80, 'Z'), 'korb', KW, 'kraut', f, (1.05, 1.05, 1.2), .6); return s

# ---------- Kaffeehaus ----------
moe = hol('outdoor_table_chair_set_01'); c1 = teil(moe, 'chair_01'); lo, hi = grenzen(c1); print('Stuhl', lo, hi, flush=True)
STUHL = fuss(c1)   # Lage der Lehne wird unten gemessen
P = np.array([STUHL @ v.co for v in c1[0].data.vertices]); oben = P[P[:, 2] > .7].mean(0); dreh = math.degrees(math.atan2(oben[1], oben[0])); STUHL = R(90 - dreh, 'Z') @ STUHL   # Lehne nach +y, der Stuhl schaut nach -y
P = np.array([STUHL @ v.co for v in c1[0].data.vertices]); print('Stuhl gedreht', P.min(0), P.max(0), 'Lehne', oben, flush=True)
qs = [stell(o, STUHL) for o in c1]; lo, hi = grenzen(qs); SB, SH = hi[0] - lo[0], hi[2]; ansicht('stuhl_v', qs, 'v', (lo + hi) / 2, SB, SH, (96, 176), .6); ansicht('stuhl_s', qs, 's', (lo + hi) / 2, hi[1] - lo[1], SH, (112, 176), .6); STIEF = hi[1] - lo[1]; weg(qs)
SF = [vereinfacht(c1, n) for n in (300, 120)]; tm = teil(moe, '01_table'); TF = 0
def stuhl(s, M, l):
    if l < 2: s.vorlage(SF[l], 'stuhl', M @ STUHL); return
    y = STIEF / 2
    for x in (-SB / 2, SB / 2): s.vier([M @ Vector(p) for p in ((x, -y, 0), (x, y, 0), (x, y, SH), (x, -y, SH))], 'stuhl_s')
    s.vier([M @ Vector(p) for p in ((-SB / 2, y * .55, 0), (SB / 2, y * .55, 0), (SB / 2, y * .8, SH), (-SB / 2, y * .8, SH))], 'stuhl_v'); s.vier([M @ Vector(p) for p in ((-SB / 2, -y * .7, .45), (SB / 2, -y * .7, .45), (SB / 2, y * .5, .45), (-SB / 2, y * .5, .45))], 'brett', ((0, .3), (.4, .3), (.4, .02), (0, .02)))
def tisch(s, M, l, k=1.):
    a = .35 * k; s.vier([M @ Vector(p) for p in ((-a, -a, .73), (a, -a, .73), (a, a, .73), (-a, a, .73))], 'tischplatte')
    if l == 2: s.quader((-.03, -.03, 0), (.03, .03, .72), 'eisen', M, 'ouhr'); return
    s.quader((-a, -a, .705), (a, a, .728), 'brett', M, 'o'); n = 5 - 2 * l
    for x in (-a + .05, a - .05):   # gekreuzte Beine wie bei einem Klapptisch, dazwischen Streben
        for q in (-1, 1): s.rohr(M @ Vector((x, -q * a * .85, 0)), M @ Vector((x, q * a * .8, .705)), .011, 'eisen', n)
    for q in (-1, 1): s.rohr(M @ Vector((-a + .05, q * a * .85, .012)), M @ Vector((a - .05, q * a * .85, .012)), .01, 'eisen', n)
def cafe(l): s = Netz(); tisch(s, Matrix(), l, .82); stuhl(s, T(.56, .02, 0) @ R(-100, 'Z'), l); stuhl(s, T(-.56, .02, 0) @ R(80, 'Z'), l); return s
def cafe_schirm(l):
    s = Netz(); tisch(s, R(3, 'Z'), l, 1.05); [stuhl(s, R((0, 83, 187, 263)[k], 'Z') @ T(0, .72, 0), l) for k in range(4)]; n = (8, 8, 4)[l]; r = 1.42; s.rohr((0, 0, 0), (0, 0, 2.72), .022, 'eisen', (7, 5, 3)[l])
    for k in range(n):
        a, b = 2 * PI * k / n + PI / n * (l == 2), 2 * PI * (k + 1) / n + PI / n * (l == 2); e = lambda w, q, z: Vector((math.cos(w) * q, math.sin(w) * q, z)); o = Vector((0, 0, 2.7)); m = (a + b) / 2; g = math.cos((b - a) / 2)
        ringe = [(r, 2.2, 0), (r * .55, 2.5, .0)] if l < 2 else [(r, 2.2, 0)]; u = lambda p: s.uv('tuch', .5 + p.x / 3, .5 + p.y / 3)
        A, B = e(a, r, 2.2), e(b, r, 2.2); nn = lambda w: Vector((math.cos(w) * .35, math.sin(w) * .35, .93))
        if l < 2:
            C, D = e(a, r * .5, 2.49), e(b, r * .5, 2.49); s.tri([C, A, B], [nn(a), nn(a), nn(b)], [u(C), u(A), u(B)]); s.tri([C, B, D], [nn(a), nn(b), nn(b)], [u(C), u(B), u(D)]); s.tri([o, C, D], [nn(m), nn(a), nn(b)], [u(o), u(C), u(D)])
            if l == 0: s.rohr((0, 0, 2.24), e(a, r * .97, 2.17), .007, 'eisen', 3)
        else: s.tri([o, A, B], [nn(m), nn(a), nn(b)], [u(o), u(A), u(B)])
        d = Vector((0, 0, -.17)); s.vier([A + d, B + d, B, A], 'tuch', ((0, .13), (.4, .13), (.4, 0), (0, 0)))
    s.quader((-.25, -.25, 0), (.25, .25, .06), 'eisen', ohne='u'); return s

# ---------- Taube ----------
platz('taube', 256, 128)
def taubenbild():
    """Gefieder von der Seite: Schnabel links (u = 0), Schwanz rechts. Graublau, zwei dunkle Binden auf dem Flügel, Hals grün und purpurn schillernd"""
    y, x = np.mgrid[0:128, 0:256]; u = x / 255; v = y / 127; g = np.random.default_rng(2); feder = klein(g.random((64, 128, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1), 256, 128)[..., 0] - .5; reihe = .5 + .5 * np.sin((u * 34 + np.sin(v * 40) * .8) * 2 * PI / 2) * np.sin(v * 60); c = np.zeros((128, 256, 3)) + np.array([.60, .63, .67]); c *= (1 + feder * .16 + (reihe - .5) * .1 * (u > .38))[..., None]
    mix = lambda c, f, m: c * (1 - m[..., None]) + np.array(f) * m[..., None]; c = mix(c, (.33, .37, .43), glatt(.2, .12, u)); c = mix(c, (.20, .42, .36), glatt(.16, .22, u) * glatt(.33, .26, u) * .85); c = mix(c, (.42, .28, .42), glatt(.25, .3, u) * glatt(.38, .32, u) * .7)
    for a in (.60, .70): c = mix(c, (.13, .14, .16), glatt(.016, .008, np.abs(u - a - (v - .5) * .16)) * glatt(.12, .2, v) * glatt(.72, .62, v))
    c = mix(c, (.16, .17, .19), glatt(.93, .95, u)); c = mix(c, (.5, .52, .56), glatt(.74, .86, v) * .8); c = mix(c, (.75, .28, .06), glatt(.012, .008, np.hypot(u - .085, (v - .3) * .5))); c = mix(c, (.03, .03, .03), glatt(.006, .003, np.hypot(u - .085, (v - .3) * .5))); c = mix(c, (.12, .12, .13), glatt(.032, .026, u)); return c
lege('taube', taubenbild(), None, .6); platz('fuss', 16, 16); lege('fuss', np.zeros((16, 16, 3)) + np.array([.62, .24, .2]), None, .7)
def taube(l, pickt=False):
    """Ringe entlang des Körpers: Ort nach vorn, Höhe, halbe Breite, halbe Höhe, Stelle im Bild"""
    n = (10, 6, 4)[l]; K = [(-.19, .115, .018, .006, 1), (-.13, .125, .03, .012, .93), (-.07, .135, .046, .035, .75), (0, .14, .056, .052, .58), (.05, .148, .052, .054, .44), (.085, .165, .036, .042, .33)]; H = [(.1, .195, .022, .024, .24), (.108, .222, .019, .02, .17), (.118, .24, .02, .02, .1), (.135, .24, .013, .013, .05), (.142, .237, .005, .005, .028), (.162, .23, .001, .001, 0)]
    if pickt: H = [(.115, .135, .023, .024, .24), (.135, .1, .019, .02, .17), (.148, .072, .02, .02, .1), (.156, .055, .013, .013, .05), (.158, .047, .005, .005, .028), (.162, .022, .001, .001, 0)]
    if l == 2: K = K[::2] + [K[5]]; H = [H[1], H[5]]
    Q = K + H; s = Netz(); ring = []; vor = Vector((0, 0, 1))
    for i, (y, z, b, h, u) in enumerate(Q):
        v0, v1 = Q[max(0, i - 1)], Q[min(len(Q) - 1, i + 1)]; d = Vector((0, -(v1[0] - v0[0]), v1[1] - v0[1])).normalized(); hoch = Vector((1, 0, 0)).cross(d); hoch = hoch if hoch.dot(vor) >= 0 else -hoch; vor = hoch; ring.append([(Vector((0, -y, z)) + Vector((1, 0, 0)) * b * math.sin(w) + hoch * h * math.cos(w), Vector((1, 0, 0)) * math.sin(w) / max(b, .004) + hoch * math.cos(w) / max(h, .004), s.uv('taube', u, .5 - .5 * math.cos(w))) for w in np.linspace(0, 2 * PI, n + 1)])
    for a, b in zip(ring, ring[1:]):
        for k in range(n): p = [a[k], a[k + 1], b[k + 1], b[k]]; s.tri([p[0][0], p[1][0], p[2][0]], [q[1] for q in p[:3]], [q[2] for q in p[:3]]); s.tri([p[0][0], p[2][0], p[3][0]], [p[0][1], p[2][1], p[3][1]], [p[0][2], p[2][2], p[3][2]])
    if l < 2:
        for x in (-.022, .022): s.rohr((x, -.01, .1), (x, -.016, .008), .0045, 'fuss', 3); s.vier([(x - .014, -.05, .004), (x + .014, -.05, .004), (x + .006, .008, .004), (x - .006, .008, .004)], 'fuss')
    return s

STUECKE = dict(topf=topf, topf_blatt=topf_blatt, topf_zunge=topf_zunge, kasten=kasten, auslage=auslage, stand=stand, kisten=kisten, cafe=cafe, cafe_schirm=cafe_schirm, taube=taube, taube_pickt=lambda l: taube(l, True)); netze = {n: [f(l) for l in range(3)] for n, f in STUECKE.items()}
for n, l in netze.items(): print('NETZ', n, '/'.join(str(q.zahl()) for q in l), 'von', np.round(np.array(l[0].P).min(0), 2), 'bis', np.round(np.array(l[0].P).max(0), 2), flush=True)
print('Belegt', sum(w * h for _, _, w, h in FACH.values()) / N / N, 'Zeilen', sum(r[1] for r in regal), flush=True)

# ---------- Schreiben ----------
daten = bytearray(); buch = {}
for n, l in netze.items():
    e = []
    for s in l:
        P = np.array(s.P, np.float32)[:, [0, 2, 1]] * (1, 1, -1); Nn = np.array(s.N, np.float32)[:, [0, 2, 1]] * (1, 1, -1); uv = np.array(s.U, np.float32); lo, hi = P.min(0), P.max(0); sp = np.maximum(hi - lo, 1e-6); q = np.zeros((len(P), 8), np.uint16); q[:, :3] = np.round((P - lo) / sp * 65535); q[:, 4:6] = np.round(np.clip(uv, 0, 1) * 65535); nn = np.zeros((len(P), 4), np.int8); nn[:, :3] = np.round(np.clip(Nn, -1, 1) * 127); assert (np.abs(nn[:, :3]).max(1) > 40).all(), n; q[:, 6:8] = nn.view(np.uint16).reshape(-1, 2)
        t = q[:, :3].reshape(-1, 3, 3).astype(int); gut = np.repeat(~((t[:, 0] == t[:, 1]).all(1) | (t[:, 1] == t[:, 2]).all(1) | (t[:, 0] == t[:, 2]).all(1)), 3); u, ix = np.unique(q[gut], axis=0, return_inverse=True); ix = ix.reshape(-1).astype(np.uint16); v0 = len(daten); daten += u.tobytes(); i0 = len(daten); daten += ix.tobytes(); daten += b'\0' * (-len(daten) % 4); e.append(dict(v=v0, n=len(u), i=i0, m=len(ix), lo=[round(float(a), 4) for a in lo], hi=[round(float(a), 4) for a in hi]))
    buch[n] = e
neben = lambda n: os.path.join(OUT, 'neu-' + n); H = N // 2; norm2 = lambda a: (lambda v: v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6) * .5 + .5)(a * 2 - 1)
def netzbild(a, w):   # Farbe beim Verkleinern nach Deckkraft gewichten, sonst werden die Blattränder dunkel
    k = L.resize(np.dstack([a[..., :3], np.ones(a.shape[:2])]), w, w); return np.dstack([k[..., :3], L.resize(a, w, w)[..., 3]])
VOLL = lambda a: np.dstack([a[..., :3], np.ones(a.shape[:2])]).astype(np.float32)
with open(neben('ware.bin'), 'wb') as d: d.write(daten)
um = lambda a: a
L.write_webp(um(farbe), neben('ware.webp'), 84); L.write_webp(um(netzbild(farbe, H)), neben('ware.h.webp'), 82)
for n, a in (('a', VOLL(arm)), ('n', VOLL(norm))): k = L.resize(a, H, H); k = VOLL(norm2(k[..., :3])) if n == 'n' else k; L.write_webp(um(k), neben(f'ware.{n}.webp'), 84); g = L.resize(k, H // 2, H // 2); L.write_webp(um(VOLL(norm2(g[..., :3])) if n == 'n' else g), neben(f'ware.{n}h.webp'), 82)
ids = sorted(VOR); json.dump(dict(bytes=len(daten), gebaut='scripts/blender/moebel_ware.py', lizenz='CC0 1.0 (Poly Haven, ambientCG), Taube eigenes Modell', bild=[N, N], vorlagen=['https://polyhaven.com/a/' + i for i in ids], texturen=['https://polyhaven.com/a/weathered_planks', 'https://ambientcg.com/a/Fabric062', 'https://ambientcg.com/a/Ground067'], netze=buch), open(neben('ware.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for n in ('ware.webp', 'ware.h.webp', 'ware.a.webp', 'ware.ah.webp', 'ware.n.webp', 'ware.nh.webp', 'ware.bin', 'ware.json'): os.replace(neben(n), os.path.join(OUT, n)); print(n, os.path.getsize(os.path.join(OUT, n)) // 1024, 'kB', flush=True)

# ---------- Vorschau ----------
if SCHAU:
    sc.use_nodes = False; sc.render.film_transparent = False; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .3; sc.render.pixel_aspect_x = sc.render.pixel_aspect_y = 1; sc.cycles.samples = 40; sc.cycles.use_denoising = True; cam.data.type = 'PERSP'; m = bpy.data.materials.new('w'); m.use_nodes = True; k = m.node_tree; b = k.nodes['Principled BSDF']; lad = lambda f, s: (lambda t, i: (setattr(t, 'image', i), setattr(i.colorspace_settings, 'name', s), setattr(i, 'alpha_mode', 'CHANNEL_PACKED'), t)[3])(k.nodes.new('ShaderNodeTexImage'), bpy.data.images.load(os.path.join(OUT, f)))
    c, r, n = lad('ware.webp', 'sRGB'), lad('ware.a.webp', 'Non-Color'), lad('ware.n.webp', 'Non-Color'); nm = k.nodes.new('ShaderNodeNormalMap'); se = k.nodes.new('ShaderNodeSeparateColor'); mx = k.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; oi = k.nodes.new('ShaderNodeObjectInfo'); ao = k.nodes.new('ShaderNodeMix'); ao.data_type = 'RGBA'; ao.blend_type = 'MULTIPLY'; ao.inputs[0].default_value = 1
    for x, y in ((c.outputs[0], mx.inputs[6]), (oi.outputs['Color'], mx.inputs[7]), (r.outputs[0], se.inputs[0]), (se.outputs[2], mx.inputs[0]), (mx.outputs[2], ao.inputs[6]), (se.outputs[0], ao.inputs[7]), (ao.outputs[2], b.inputs['Base Color']), (se.outputs[1], b.inputs['Roughness']), (c.outputs[1], b.inputs['Alpha']), (n.outputs[0], nm.inputs[1]), (nm.outputs[0], b.inputs['Normal'])): k.links.new(x, y)
    w0.use_nodes = True; w0.node_tree.nodes['Background'].inputs[0].default_value = (.55, .65, .8, 1); w0.node_tree.nodes['Background'].inputs[1].default_value = .9; so = bpy.data.objects.new('so', bpy.data.lights.new('so', 'SUN')); so.data.energy = 3; so.data.angle = .02; so.rotation_euler = Vector((-.45, -.6, .7)).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(so); me = bpy.data.meshes.new('b'); me.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); bo = bpy.data.objects.new('b', me); sc.collection.objects.link(bo); gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.3, .29, .28, 1); me.materials.append(gm)
    def ob(s, M, f):
        me = bpy.data.meshes.new('v'); n = len(s.P); me.from_pydata(s.P, [], [(i, i + 1, i + 2) for i in range(0, n, 3)]); u = me.uv_layers.new(); u.data.foreach_set('uv', np.array([(a, 1 - b) for a, b in s.U], np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * (n // 3)); me.normals_split_custom_set(s.N); me.materials.append(m); o = bpy.data.objects.new('v', me); o.matrix_world = M; o.color = (*f, 1); sc.collection.objects.link(o); return o
    F = dict(topf=(.7, .1, .12), kasten=(.8, .5, .6), auslage=(.05, .2, .5), stand=(.45, .06, .04), kisten=(.1, .35, .15), cafe_schirm=(.8, .74, .6)); reihen = [['topf', 'topf_blatt', 'topf_zunge', 'kasten', 'kisten', 'auslage'], ['stand', 'cafe', 'cafe_schirm', 'taube', 'taube_pickt']]
    for l in range(3):
        for i, g in enumerate(reihen):
            x = 0; da = []
            for n in g: q = np.array(netze[n][l].P); w = np.hypot(q[:, 0], q[:, 1]).max() * (1 if n in ('auslage', 'stand', 'kasten') else 1.0); k2 = 3 if 'taube' in n else 1; w *= k2; x += w; da.append(ob(netze[n][l], T(x, 0, 0) @ R(28, 'Z') @ G(k2), F.get(n, (1, 1, 1)))); x += w + .05
            sc.render.resolution_x, sc.render.resolution_y = 1700, 560; cam.data.lens = 60; ab = x * 60 / 36 * 1.03; cam.location = (x / 2, -ab, 1.9); cam.rotation_euler = (Vector((x / 2, 0, .75)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(SCHAU, f'ware{l}{i}.png'); bpy.ops.render.render(write_still=True); weg(da)
print('ALLES FERTIG', flush=True)
