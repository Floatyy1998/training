# Pflanzen der 3D-Welt, Werkzeugkasten für Blender ohne Fenster: Blätter aus freien Fotoatlanten schneiden, Zweige zu Karten backen,
# Bäume wachsen lassen, Fernbilder aufnehmen und alles als GLB mit Bildern ausgeben. Gestartet wird über flora.py.
# Achsen hier wie in Blender (z nach oben), Längen in Metern. Erst die Ausgabe dreht nach glTF (y nach oben).
import bpy, bmesh, math, json, os, struct, random
import numpy as np
from mathutils import Matrix, Vector

TMP = None  # Ordner für Zwischenbilder, setzt flora.py

# ---------------------------------------------------------------- Szene und Bilder
def setup(samples=96):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene; s.render.engine = 'CYCLES'
    try:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
        s.cycles.device = 'GPU'
    except Exception as e: print('Grafikkarte nicht nutzbar, rechne auf dem Prozessor:', e)
    c = s.cycles; c.samples = samples; c.use_denoising = False; c.use_adaptive_sampling = False; c.transparent_max_bounces = 128; c.max_bounces = 4; c.diffuse_bounces = 2
    s.render.film_transparent = True; v = s.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0; v.gamma = 1
    f = s.render.image_settings; f.file_format = 'PNG'; f.color_mode = 'RGBA'; f.color_depth = '8'; f.compression = 15; s.render.resolution_percentage = 100
    s.world = bpy.data.worlds.new('welt'); s.world.use_nodes = True
    return s

def sky(up=1.0, down=1.0, achse='Z'):
    """Gleichmäßiges Himmelslicht: so zeigt ein Bild die reine Farbe mal Verschattung. down < up macht Unterseiten dunkler."""
    t = bpy.context.scene.world.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ'); mr = N('ShaderNodeMapRange'); bg = N('ShaderNodeBackground'); out = N('ShaderNodeOutputWorld')
    mr.inputs[1].default_value = -.25; mr.inputs[2].default_value = .25; mr.inputs[3].default_value = down; mr.inputs[4].default_value = up
    L(tc.outputs['Generated'], sep.inputs[0]); L(sep.outputs[achse], mr.inputs[0]); L(mr.outputs[0], bg.inputs['Strength']); bg.inputs['Color'].default_value = (1, 1, 1, 1); L(bg.outputs[0], out.inputs[0])

_img = {}
def image(path, data=False):
    k = (path, data)
    if k not in _img:
        i = bpy.data.images.load(path); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; _img[k] = i
    return _img[k]

def load(path):
    """Bild als Feld Höhe x Breite x 4, Werte 0 bis 1 wie in der Datei, Zeile 0 ist unten"""
    i = bpy.data.images.load(path); i.colorspace_settings.name = 'Non-Color'; a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a)
    a = a.reshape(i.size[1], i.size[0], 4).copy(); bpy.data.images.remove(i); return a

def save(a, path):
    h, w = a.shape[:2]; i = bpy.data.images.new('aus', w, h, alpha=True); i.colorspace_settings.name = 'Non-Color'; b = np.ones((h, w, 4), np.float32); b[..., :a.shape[2]] = np.clip(a, 0, 1)
    i.pixels.foreach_set(b.ravel()); i.filepath_raw = path; i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)

def dilate(rgb, mask, n=12):
    """Farbe über den Rand der Form hinaus fortsetzen, damit verkleinerte Bilder keine dunklen Säume bekommen"""
    rgb = rgb.copy(); m = mask.copy()
    for _ in range(n):
        acc = np.zeros_like(rgb); cnt = np.zeros(m.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            ms = np.roll(m, (dy, dx), (0, 1)); acc += np.roll(rgb, (dy, dx), (0, 1)) * ms[..., None]; cnt += ms
        new = (~m) & (cnt > 0); rgb[new] = acc[new] / cnt[new][:, None]; m |= new
    if m.any() and not m.all(): rgb[~m] = rgb[m].mean(0)
    return rgb

# ---------------------------------------------------------------- Blätter aus Atlanten
def islands(alpha, small=384, least=.0012):
    """Zusammenhängende Formen im Deckbild, jede als Liste ihrer Bildpunkte (Zeile, Spalte)"""
    h, w = alpha.shape; st = max(1, w // small); a = alpha[::st, ::st] > .5; H, W = a.shape; seen = np.zeros((H, W), bool); out = []
    for y0, x0 in zip(*np.nonzero(a)):
        if seen[y0, x0]: continue
        stack = [(y0, x0)]; seen[y0, x0] = True; pts = []
        while stack:
            y, x = stack.pop(); pts.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and a[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; stack.append((yy, xx))
        if len(pts) >= least * H * W: out.append(np.array(pts, np.float32) * st + st / 2)
    out.sort(key=lambda p: (-round(float(p[:, 0].mean()) / (h / 6)), float(p[:, 1].mean())))  # von oben links nach unten rechts
    return out

def leafbox(pts, tip='auto', pad=.03):
    """Schräges Rechteck um ein Blatt: Fußpunkt am Stiel, Achse zur Spitze, Länge und Breite in Bildpunkten"""
    c = pts.mean(0); d = pts - c
    if tip == 'auto': w, v = np.linalg.eigh(np.cov(d.T)); ax = v[:, 1]
    else: ax = np.array({'up': (1, 0), 'down': (-1, 0), 'right': (0, 1), 'left': (0, -1)}[tip], np.float32)
    ax = ax / np.linalg.norm(ax); px = np.array((-ax[1], ax[0])); t = d @ ax; s = d @ px; t0, t1, s0, s1 = t.min(), t.max(), s.min(), s.max()
    if tip == 'auto':  # das schmalere Ende ist der Stiel
        L = t1 - t0; lo, hi = np.ptp(s[t < t0 + .12 * L]), np.ptp(s[t > t1 - .12 * L])
        if hi < lo: ax, px, t0, t1, s0, s1 = -ax, -px, -t1, -t0, -s1, -s0
    L, Wd = (t1 - t0) * (1 + pad), (s1 - s0) * (1 + pad * 2)
    return dict(base=c + ax * (t0 - (t1 - t0) * pad / 2) + px * (s0 + s1) / 2, ax=ax, px=px, len=L, wid=Wd)

class Leaves:
    """Die Blätter eines Fotoatlas (Farbe und Deckbild)"""
    def __init__(self, texdir, tip='auto', pick=None, least=.0012):
        self.dir = texdir; op = os.path.join(texdir, 'opacity.jpg'); a = load(op)[..., 0]; self.h, self.w = a.shape
        isl = islands(a, least=least); self.box = [leafbox(p, tip) for p in isl]
        if pick is not None: self.box = [self.box[i] for i in pick if i < len(self.box)]
        self.mat = None

def mat_leaf(name, color, opacity, tint='tint'):
    """Blattfarbe aus dem Foto mal Tönung, vom Himmel gleichmäßig beleuchtet. Wo das Deckbild leer ist, durchsichtig"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    tex = N('ShaderNodeTexImage'); tex.image = image(color); al = N('ShaderNodeTexImage'); al.image = image(opacity, True); at = N('ShaderNodeAttribute'); at.attribute_name = tint
    mul = N('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; L(tex.outputs[0], mul.inputs[1]); L(at.outputs['Color'], mul.inputs[2])
    dif = N('ShaderNodeBsdfDiffuse'); tr = N('ShaderNodeBsdfTransparent'); mix = N('ShaderNodeMixShader'); out = N('ShaderNodeOutputMaterial')
    L(mul.outputs[0], dif.inputs['Color']); L(al.outputs[0], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(dif.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0]); return m

def mat_plain(name, attr='tint'):
    """Nur die Farbe der Punkte (für Stiele, Blüten, gezeichnete Blätter)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    at = N('ShaderNodeAttribute'); at.attribute_name = attr; dif = N('ShaderNodeBsdfDiffuse'); out = N('ShaderNodeOutputMaterial'); L(at.outputs['Color'], dif.inputs['Color']); L(dif.outputs[0], out.inputs[0]); return m

def mat_normal(name, opacity=None, attr=None, alpha_from_color=None):
    """Zeigt die Richtung der Fläche als Farbe, gesehen von der Kamera (rechts, oben, zur Kamera)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    if attr: g = N('ShaderNodeAttribute'); g.attribute_name = attr; src = g.outputs['Vector']
    else: g = N('ShaderNodeNewGeometry'); src = g.outputs['Normal']
    vt = N('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'; L(src, vt.inputs[0])
    mad = N('ShaderNodeVectorMath'); mad.operation = 'MULTIPLY_ADD'; mad.inputs[1].default_value = (.5, .5, -.5); mad.inputs[2].default_value = (.5, .5, .5); L(vt.outputs[0], mad.inputs[0])
    em = N('ShaderNodeEmission'); L(mad.outputs[0], em.inputs['Color']); out = N('ShaderNodeOutputMaterial')
    if opacity or alpha_from_color:
        al = N('ShaderNodeTexImage'); al.image = image(opacity, True) if opacity else image(alpha_from_color); tr = N('ShaderNodeBsdfTransparent'); mix = N('ShaderNodeMixShader')
        L(al.outputs[0] if opacity else al.outputs['Alpha'], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])
    else: L(em.outputs[0], out.inputs[0])
    return m

class Mesh:
    """Sammelt Dreiecke mit Bildkoordinaten und Punktfarbe"""
    def __init__(self): self.v = []; self.uv = []; self.col = []; self.f = []
    def grid(self, M, nu, nv, pos, uv, col):
        """Gitter aus nu x nv Punkten, pos(s, t) und uv(s, t) mit s von -0.5 bis 0.5 und t von 0 bis 1"""
        b = len(self.v)
        for j in range(nv):
            for i in range(nu):
                s, t = i / (nu - 1) - .5, j / (nv - 1); self.v.append(tuple(M @ Vector(pos(s, t)))); self.uv.append(uv(s, t)); self.col.append(col)
        for j in range(nv - 1):
            for i in range(nu - 1): a = b + j * nu + i; self.f.append((a, a + 1, a + nu + 1)); self.f.append((a, a + nu + 1, a + nu))
    def tube(self, pts, rad, sides, col):
        b = len(self.v)
        for k, (p, r) in enumerate(zip(pts, rad)):
            d = (Vector(pts[min(k + 1, len(pts) - 1)]) - Vector(pts[max(k - 1, 0)])).normalized(); x = d.orthogonal().normalized(); y = d.cross(x)
            for i in range(sides): a = i / sides * math.tau; self.v.append(tuple(Vector(p) + (x * math.cos(a) + y * math.sin(a)) * r)); self.uv.append((0, 0)); self.col.append(col)
        for k in range(len(pts) - 1):
            for i in range(sides): a, c = b + k * sides + i, b + k * sides + (i + 1) % sides; self.f.append((a, c, c + sides)); self.f.append((a, c + sides, a + sides))
    def join(self, o, M=None, tone=1.):
        """Hängt eine Kopie eines anderen Netzes an, mit M verschoben, tone hellt auf oder ab"""
        b = len(self.v); self.v += [tuple(M @ Vector(p)) for p in o.v] if M else o.v; self.uv += o.uv; self.col += [tuple(x * tone for x in c) for c in o.col] if tone != 1 else o.col; self.f += [tuple(i + b for i in t) for t in o.f]; return self
    def object(self, name, mats, smooth=True):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); uvl = me.uv_layers.new(name='uv'); ca = me.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT')
        uv = np.array(self.uv, np.float32); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uvl.data.foreach_set('uv', uv[li].ravel())
        c = np.ones((len(self.v), 4), np.float32); c[:, :3] = np.array(self.col, np.float32).reshape(-1, 3); ca.data.foreach_set('color', c.ravel())
        if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        for m in mats: me.materials.append(m)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

# Aufnahmen: jede Karte wird nur bestellt (card), entwickeln() nimmt alle offenen zusammen auf. Alle Karten mit gleichem Himmel liegen nebeneinander auf einem großen Bogen, aber jede in eigener Tiefe, so nimmt keine der anderen Licht.
# Das spart den Anlauf, der je Aufnahme länger dauert als das Rechnen. Was schon einmal genau so aufgenommen wurde, kommt aus dem Speicher
OFFEN = []; _inhalt = {}
def abdruck(j):
    """Prüfsumme über alles, was eine Karte ausmacht: Netze, Materialien samt Bildinhalt, Himmel, Rahmen, Größe"""
    import hashlib
    h = hashlib.sha1(repr(([round(float(x), 6) for x in j['fr']], j['res'], j['ss'], j['licht'], bpy.context.scene.cycles.samples)).encode())
    def feld(c, k, n, t=np.float32): a = np.empty(len(c) * n, t); c.foreach_get(k, a); h.update(a.tobytes())
    def baum(t):
        for n in t.nodes:
            h.update(repr((n.bl_idname, [(q.name, tuple(q.default_value) if hasattr(q.default_value, '__len__') and not isinstance(q.default_value, str) else q.default_value) for q in n.inputs if hasattr(q, 'default_value')], getattr(n, 'attribute_name', ''), getattr(n, 'operation', ''), getattr(n, 'blend_type', ''))).encode())
            if getattr(n, 'image', None):
                p = bpy.path.abspath(n.image.filepath); k = (p, os.path.getmtime(p))
                if k not in _inhalt: _inhalt[k] = hashlib.sha1(open(p, 'rb').read()).digest()
                h.update(_inhalt[k] + n.image.colorspace_settings.name.encode())
        h.update(repr([(l.from_node.bl_idname, l.from_socket.name, l.to_node.bl_idname, l.to_socket.name) for l in t.links]).encode())
    for o, cm, nm in zip(j['objs'], j['cm'], j['nm']):
        me = o.data; feld(me.vertices, 'co', 3); feld(me.loops, 'vertex_index', 1, np.int32); feld(me.corner_normals, 'vector', 3)
        for u in me.uv_layers: feld(u.data, 'uv', 2)
        for a in me.attributes:
            if a.data_type == 'FLOAT_COLOR': feld(a.data, 'color', 4)
            elif a.data_type == 'FLOAT_VECTOR' and a.name != 'position': feld(a.data, 'vector', 3)
        for m in cm + nm: baum(m.node_tree)
    return h.hexdigest()

def entwickeln(breit=4096, hoch=4096):
    """Nimmt alle bestellten Karten auf und trägt Farbe mit Deckkraft (col) und Richtung (nor) in sie ein"""
    s = bpy.context.scene; d = os.path.join(TMP, 'speicher'); os.makedirs(d, exist_ok=True); neu = {}; alle = list(OFFEN); OFFEN.clear()
    for j in alle:
        j['datei'] = os.path.join(d, abdruck(j) + '.npz')
        for o in j['objs']: o.hide_render = True
        if not os.path.exists(j['datei']): neu.setdefault(tuple(j['licht']), []).append(j)
    for licht, l in neu.items():
        l.sort(key=lambda j: -j['res'][1] * j['ss'])
        while l:
            x = y = zeile = weit = 0; bogen = []; rest = []
            for j in l:
                w, h = j['res'][0] * j['ss'], j['res'][1] * j['ss']; rand = 10 + int(j.get('rand', 0) * w)
                if x + w + 2 * rand > breit: x = 0; y += zeile; zeile = 0
                if y + h + 2 * rand > hoch and bogen: rest.append(j); continue
                j['ort'] = (x + rand, y + rand); bogen.append(j); x += w + 2 * rand; zeile = max(zeile, h + 2 * rand); weit = max(weit, x)
            l = rest; W, H = weit, y + zeile; cd = bpy.data.cameras.get('kam') or bpy.data.cameras.new('kam'); co = bpy.data.objects.get('kam')
            if not co: co = bpy.data.objects.new('kam', cd); s.collection.objects.link(co)
            cd.type = 'ORTHO'; cd.ortho_scale = max(W, H) / 100; cd.clip_start = .1; cd.clip_end = 1e5; co.matrix_world = Matrix.Translation((W / 200, H / 200, 90)); s.camera = co; s.render.resolution_x = W; s.render.resolution_y = H; sky(*licht)
            for i, j in enumerate(bogen):
                fr = j['fr']; w, h = j['res'][0] * j['ss'], j['res'][1] * j['ss']; sx, sy = w / (fr[1] - fr[0]) / 100, h / (fr[3] - fr[2]) / 100; M = Matrix.Translation((j['ort'][0] / 100 - fr[0] * sx, j['ort'][1] / 100 - fr[2] * sy, -100 * i)) @ Matrix.Diagonal((sx, sy, (sx * sy) ** .5, 1))
                for o in j['objs']: o.matrix_world = M; o.hide_render = False
            feld = {}
            for k, raw in (('cm', False), ('nm', True)):
                s.view_settings.view_transform = 'Raw' if raw else 'Standard'
                for j in bogen:
                    for o, ms in zip(j['objs'], j[k]):
                        o.data.materials.clear()
                        for m in ms: o.data.materials.append(m)
                s.render.filepath = os.path.join(TMP, f'bogen_{os.getpid()}.png'); bpy.ops.render.render(write_still=True); feld[k] = load(s.render.filepath); os.remove(s.render.filepath)
            print(f'BOGEN {W}x{H} mit {len(bogen)} Karten', flush=True)
            for j in bogen:
                ss, res = j['ss'], j['res']; x, y = j['ort']; t = np.s_[y:y + res[1] * ss, x:x + res[0] * ss]; col, nor = feld['cm'][t], feld['nm'][t]
                if ss > 1: a = col[..., 3:4]; f = lambda q: q.reshape(res[1], ss, res[0], ss, -1).mean((1, 3)); aa = f(a); col = np.concatenate((f(col[..., :3] * a) / np.maximum(aa, 1e-4), aa), -1); nor = f(nor[..., :3] * a) / np.maximum(aa, 1e-4)
                np.savez(j['datei'], col=col.astype(np.float16), nor=nor[..., :3].astype(np.float16))
                for o in j['objs']: o.hide_render = True
    for j in alle:
        z = np.load(j['datei']); j['karte'].update(col=z['col'].astype(np.float32), nor=z['nor'].astype(np.float32)); os.utime(j['datei'])
        for o in j['objs']: bpy.data.objects.remove(o)

# ---------------------------------------------------------------- Zweige
def hsv(rng, base, dh, ds, dv):
    """Zufällige Tönung um base herum (Farbton, Sättigung, Helligkeit als Faktoren)"""
    import colorsys
    h, s, v = colorsys.rgb_to_hsv(*base); return colorsys.hsv_to_rgb((h + rng.uniform(-dh, dh)) % 1, min(1, max(0, s * (1 + rng.uniform(-ds, ds)))), max(0, v * (1 + rng.uniform(-dv, dv))))

def blossom(M, mesh, rng, r, col, core):
    """Kleine Blüte aus fünf Blättchen mit dunklerer Mitte, als Punktfarbe ohne Foto"""
    for i in range(5):
        a = i / 5 * math.tau + rng.uniform(-.1, .1); R = M @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(rng.uniform(8, 32)), 4, 'X'); b = len(mesh.v); c = hsv(rng, col, .012, .25, .08)
        for x, y in ((0, 0), (-.42, .55), (-.3, .95), (0, 1.05), (.3, .95), (.42, .55)): mesh.v.append(tuple(R @ Vector((x * r, y * r, 0)))); mesh.uv.append((0, 0)); mesh.col.append(core if (x, y) == (0, 0) else c)
        for q in range(1, 5): mesh.f.append((b, b + q, b + q + 1))

def blade(M, mesh, ln, wd, col, col2, curl=.2, n=4):
    """Schmales spitzes Blatt als Streifen (Palmfieder, Nadel, Agave), Farbe vom Fuß zur Spitze"""
    b = len(mesh.v)
    for j in range(n + 1):
        t = j / n; w = wd * (math.sin(math.pi * min(1., t * 1.25 + .12)) ** .7) * (1 - t) ** .35 if j < n else 0; c = tuple(col[i] + (col2[i] - col[i]) * t for i in range(3))
        for sx in (-1, 1): mesh.v.append(tuple(M @ Vector((sx * w / 2, t * ln, -curl * t * t * ln)))); mesh.uv.append((0, 0)); mesh.col.append(c)
    for j in range(n): a = b + j * 2; mesh.f.append((a, a + 1, a + 3)); mesh.f.append((a, a + 3, a + 2))

_src = {}
def leafsrc(lf, lib):
    k = (lf['src'], lf.get('tip', 'auto'), str(lf.get('pick')))
    if k not in _src: _src[k] = Leaves(os.path.join(lib, 'tex', lf['src']), lf.get('tip', 'auto'), lf.get('pick'), lf.get('least', .0012))
    return _src[k]

def twig(spec, seed, lib):
    """Baut einen Zweig in wahrer Größe (Fuß im Ursprung, Spitze nach +y, Oberseite nach +z). Gibt seine Netze zurück: leaves (Blätter aus einem Fotoatlas, leaf.src), drawn (gezeichnet: Blüten, Streifen, Nadeln), wood (Stiele)"""
    rng = random.Random(seed); L = spec['L']; lf = spec.get('leaf', {}); kind = lf.get('kind', 'foto'); src = leafsrc(lf, lib) if kind == 'foto' and lf else None
    leaves, drawn, wood = Mesh(), Mesh(), Mesh(); st = spec.get('stems', {}); base = spec.get('tone', (1, 1, 1)); tj = spec.get('jit', (.02, .12, .16)); wc = spec.get('stemcol', (.16, .11, .07)); extra = spec.get('extra'); nd = spec.get('nadeln')
    def leaf(p, ang, lfx=lf, k=kind):
        ln = max(.3 * lfx['len'][0], rng.gauss(*lfx['len'])); droop = spec.get('droop', .12) * rng.uniform(.3, 1.6); fold = spec.get('fold', .06) * rng.uniform(.4, 1.4)
        M = Matrix.Translation(Vector(p) + Vector((0, 0, rng.uniform(-.008, .008)))) @ Matrix.Rotation(-ang, 4, 'Z') @ Matrix.Rotation(math.radians(rng.gauss(spec.get('hebe', 0), spec.get('pitch', 16))), 4, 'X') @ Matrix.Rotation(math.radians(rng.gauss(0, spec.get('roll', 22))), 4, 'Y')
        if k == 'bluete' and lfx.get('buendel'):  # Japan: Kirschblüten sitzen in runden Büscheln am Zweig, dazwischen sieht man die Rinde
            for _ in range(lfx['buendel']):
                w = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * lfx.get('kugel', .024) * rng.uniform(.5, 1); blossom(Matrix.Translation(Vector(p) + w + Vector((0, 0, .01))) @ Vector((0, 0, 1)).rotation_difference(w + Vector((0, 0, .02))).to_matrix().to_4x4() @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z'), drawn, rng, ln / 2, lfx['col'], lfx.get('core', (.75, .25, .35)))
        elif k == 'bluete': blossom(M @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z') @ Matrix.Translation((0, 0, rng.uniform(0, .02))), drawn, rng, ln / 2, lfx['col'], lfx.get('core', (.75, .25, .35)))
        elif k == 'spreite':
            blade(M, drawn, ln, ln * lfx.get('ratio', .08), hsv(rng, lfx['col'], *tj), hsv(rng, lfx.get('col2', lfx['col']), *tj), lfx.get('curl', .15), lfx.get('n', 4))
            if lfx.get('rippe'):  # große Blätter: helle Mittelrippe und schräge Adern, die zum Rand laufen
                rc = lfx['rippe']; blade(M @ Matrix.Translation((0, 0, .004)), drawn, ln * .97, ln * lfx.get('ratio', .08) * .07, rc, rc, lfx.get('curl', .15), lfx.get('n', 4)); wd = ln * lfx.get('ratio', .08); c0 = lfx['col']
                for q in range(int(ln / .045)):
                    t = .08 + .86 * (q + rng.uniform(.2, .8)) / int(ln / .045); wl = wd * (math.sin(math.pi * min(1., t * 1.25 + .12)) ** .7) * (1 - t) ** .35 / 2; dk = tuple(c * rng.uniform(.8, .93) for c in c0)
                    for sx in (-1, 1): blade(M @ Matrix.Translation((0, t * ln, -lfx.get('curl', .15) * t * t * ln + .002)) @ Matrix.Rotation(-sx * math.radians(72), 4, 'Z'), drawn, wl * 1.02, .012, dk, dk, 0, 2)
        elif k == 'faecher':  # Blatt aus Teilblättern, die von einem Punkt ausgehen (Akazie, Ginkgo, Jacaranda)
            blade(M, drawn, ln, ln * lfx.get('ratio', .5), hsv(rng, lfx['col'], *tj), hsv(rng, lfx.get('col2', lfx['col']), *tj), lfx.get('curl', .1), 2)
        elif k == 'ginkgo':  # Fächer am langen Stiel, in der Mitte eingeschnitten, Rand leicht gewellt
            c = hsv(rng, lfx['col'], *tj); c2 = hsv(rng, lfx.get('col2', lfx['col']), *tj); s0 = .36 * ln; wood.tube([tuple(M @ Vector((0, t * s0, 0))) for t in (0, .5, 1)], [.0008] * 3, 3, wc); b = len(drawn.v); off = math.radians(rng.uniform(52, 68)); drawn.v.append(tuple(M @ Vector((0, s0, 0)))); drawn.uv.append((0, 0)); drawn.col.append(c)
            for q in range(13): u = q / 6 - 1; a = u * off; R_ = .66 * ln * (1 - .24 * max(0., 1 - abs(u) / .16)) * rng.uniform(.95, 1.03) * (1 - .1 * abs(u) ** 3); drawn.v.append(tuple(M @ Vector((math.sin(a) * R_, s0 + math.cos(a) * R_, -droop * ln * .5 + fold * R_ * abs(u) + rng.uniform(-.02, .02) * ln)))); drawn.uv.append((0, 0)); drawn.col.append(c2)
            drawn.f += [(b, b + 1 + q, b + 2 + q) for q in range(12)]
        elif k == 'fieder':  # gefiedertes Blatt: feine Blättchen beidseits einer Rippe
            c = hsv(rng, lfx['col'], *tj); c2 = hsv(rng, lfx.get('col2', lfx['col']), *tj); m = lfx.get('n', 10); wood.tube([tuple(M @ Vector((0, t * ln, -.12 * t * t * ln))) for t in (0, .5, 1)], [.0009] * 3, 3, wc)
            for q in range(m):
                t = (q + .6) / m; fl = lfx.get('fl', .02) * (math.sin(math.pi * (.15 + .8 * t)) ** .5)
                for sx in (-1, 1): blade(M @ Matrix.Translation((0, t * ln, -.12 * t * t * ln)) @ Matrix.Rotation(-sx * math.radians(lfx.get('fa', 65)), 4, 'Z') @ Matrix.Rotation(math.radians(rng.gauss(0, 14)), 4, 'Y'), drawn, fl, fl * lfx.get('ratio', .35), c, c2, .1, 2)
        else:
            b = rng.choice(src.box); wd = ln * b['wid'] / b['len'] * lfx.get('schmal', 1.)
            def uv(s, t): q = b['base'] + b['ax'] * (t * b['len']) + b['px'] * (s * b['wid']); return (q[1] / src.w, q[0] / src.h)
            leaves.grid(M, 3, 4, lambda s, t: (s * wd, t * ln, -droop * t * t * ln + fold * abs(s) * wd * 2), uv, hsv(rng, base, *tj))
    def needles(pts, r0, depth):
        """Nadeln rund um einen Trieb. nadeln: len (Mittel, Streuung), dicht (Nadeln je Meter), breit, winkel (zum Trieb), scheitel (0 rundum, 1 flach nach beiden Seiten gekämmt), col, col2 (junge Triebe), bueschel (Zahl der Nadeln, die von einem Punkt ausgehen), ab und ab0 (Seitentriebe und Haupttrieb tragen Nadeln erst ab diesem Anteil: so entstehen die Pinsel der Kiefern)"""
        n = len(pts) - 1; total = sum((pts[i + 1] - pts[i]).length for i in range(n)); ab = nd.get('ab', 0) if depth else nd.get('ab0', nd.get('ab', 0)); cnt = int(total * (1 - ab) * nd['dicht']); b = nd.get('bueschel', 1)
        for q in range(cnt):
            f = (ab + (1 - ab) * (q + rng.random()) / cnt) * n; i = min(n - 1, int(f)); p = pts[i].lerp(pts[i + 1], f - i); d = (pts[i + 1] - pts[i]).normalized(); x = Vector((d.y, -d.x, 0)); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); z = x.cross(d); ph0 = rng.uniform(0, math.tau)
            for w in range(b):
                ph = ph0 + w * math.tau / b + rng.uniform(-.3, .3) if b > 1 else ph0; sc = nd.get('scheitel', .5); rad = (x * math.cos(ph) + z * math.sin(ph) * (1 - sc)).normalized(); wi = math.radians(rng.gauss(*nd.get('winkel', (55, 9)))) * (1 - .35 * (f / n)); dd = (d * math.cos(wi) + rad * math.sin(wi)).normalized(); ln = max(.4 * nd['len'][0], rng.gauss(*nd['len'])) * (1 - .3 * max(0., f / n - .8) / .2)
                young = min(1., max(0., (f / n - .45) * 2.2)) * (1 if depth else .8); c0 = nd['col']; c1 = nd.get('col2', c0); c = hsv(rng, tuple(c0[k] + (c1[k] - c0[k]) * young for k in range(3)), *tj)
                sd = dd.cross(Vector((rng.uniform(-.4, .4), rng.uniform(-.4, .4), 1))).normalized(); hw = nd.get('breit', .0016) / 2; b0 = len(drawn.v); q0 = p + rad * r0 * .5; mid = q0 + dd * ln * .55; end = q0 + dd * ln - Vector((0, 0, nd.get('hang', .05) * ln))
                for v in (q0 - sd * hw, q0 + sd * hw, mid + sd * hw, mid - sd * hw, end): drawn.v.append(tuple(v)); drawn.uv.append((0, 0)); drawn.col.append(c)
                drawn.f += [(b0, b0 + 1, b0 + 2), (b0, b0 + 2, b0 + 3), (b0 + 3, b0 + 2, b0 + 4)]
    def stem(p0, ang, length, r0, depth):
        """Ein Stiel als leicht gebogener Linienzug. Trägt Blätter und Seitenstiele"""
        n = max(3, int(length / .04)); pts = [Vector(p0)]; a = ang; bend = rng.uniform(-1, 1) * st.get('curve', .25) / n; zz = spec.get('zickzack', 0)
        for i in range(n): a += bend + rng.uniform(-.04, .04); aa = a + (zz if i % 2 else -zz); pts.append(pts[-1] + Vector((math.sin(aa), math.cos(aa), 0)) * (length / n) + Vector((0, 0, rng.uniform(-.004, .004) - spec.get('stemdroop', 0) * (i / n) * length / n)))
        rad = [max(spec.get('stemmin', .0012), r0 * (1 - .75 * i / n)) for i in range(n + 1)]; wood.tube([tuple(p) for p in pts], rad, 4, wc)
        def at(t): f = min(.9999, t) * n; i = int(f); return pts[i].lerp(pts[i + 1], f - i), math.atan2((pts[i + 1] - pts[i]).x, (pts[i + 1] - pts[i]).y)
        if nd: needles(pts, r0, depth)
        if lf:
            step = spec.get('step', .04); t = spec.get('from', .2) if depth == 0 else .1; side = rng.choice((-1, 1))
            while t < 1:
                p, da = at(t)
                for q in range(2 if spec.get('arrange') == 'opp' else 1):
                    side = -side; leaf(p, da + side * math.radians(rng.gauss(*spec.get('angle', (52, 10)))) * (1 - .3 * t))
                    if extra and rng.random() < extra['share']: leaf(p, da + rng.uniform(-1, 1), extra, extra.get('kind', 'foto'))
                t += step / length * rng.uniform(.75, 1.25)
            if spec.get('top', True): p, da = at(1); leaf(p, da + rng.uniform(-.15, .15))
        ns = st.get('side', 0) if depth == 0 else st.get('sub', 0) if depth == 1 else 0
        for i in range(ns):
            t = (st.get('t0', .14) if depth == 0 else .25) + st.get('span', .74) * (i + rng.uniform(.2, .8)) / ns; p, da = at(t); sgn = 1 if i % 2 else -1
            stem(p, da + sgn * math.radians(st.get('angle', 42) + rng.uniform(-8, 8)), length * st.get('ratio', .5) * (1 - st.get('fade', .5) * t) * rng.uniform(.8, 1.15), r0 * .55, depth + 1)
    stem((0, 0, 0), rng.uniform(-.04, .04), L, spec.get('stemr', .006), 0); return dict(leaves=leaves, drawn=drawn, wood=wood, src=src)

def bild(z, name, ppm, maxpx=1024, ss=1, licht=None):
    """Nimmt die Netze eines Zweigs oder Reises von oben auf und gibt die Karte zurück"""
    objs, cms, nms, vs = [], [], [], []
    for i, (lv, src) in enumerate(z['laub'] if 'laub' in z else [(z['leaves'], z['src'])]):
        if not lv.v: continue
        cp, op = os.path.join(src.dir, 'color.jpg'), os.path.join(src.dir, 'opacity.jpg'); objs.append(lv.object(f'blaetter{i}', [])); cms.append([mat_leaf(f'blatt{i}', cp, op)]); nms.append([mat_normal(f'blatt{i}_n', op)]); vs += lv.v
    for m, k in ((z['drawn'], 'farbe'), (z['wood'], 'holz')):
        if m.v: objs.append(m.object(k, [])); cms.append([mat_plain(k)]); nms.append([mat_normal(k + '_n')]); vs += m.v
    v = np.array(vs); pad = .006; fr = (v[:, 0].min() - pad, v[:, 0].max() + pad, min(0, v[:, 1].min()) - .002, v[:, 1].max() + pad); return card(objs, cms, nms, fr, ppm, name, maxpx, ss, licht)

def card(objs, cmats, nmats, fr, ppm, name, maxpx=1024, ss=1, licht=None, res=None, rand=0.):
    """Bestellt eine Karte: Netze von oben gesehen, Farbe mit Deckkraft und Richtungsbild. Die Felder col und nor stehen erst nach entwickeln() darin. ss: so viel feiner rechnen und dann verkleinern. fr = Rahmen in Metern (links, rechts, unten, oben), der Fuß liegt bei 0, 0. licht: Himmel von oben und von unten im Bild (für Laubballen, die aufrecht in der Krone sitzen)"""
    w, h = fr[1] - fr[0], fr[3] - fr[2]; k = min(1, maxpx / (max(w, h) * ppm)); res = res or (max(8, int(round(w * ppm * k / 4)) * 4), max(8, int(round(h * ppm * k / 4)) * 4))
    c = dict(name=name, w=w, h=h, pivot=(0 - fr[0]) / w, r=[round(float(x), 4) for x in fr]); OFFEN.append(dict(karte=c, objs=objs, cm=cmats, nm=nmats, fr=fr, res=res, ss=ss, rand=rand, licht=tuple(((licht or (1, 1)) + ('Y',))[:3]))); return c

# ---------------------------------------------------------------- Atlas
class Atlas:
    """Legt Karten in Reihen auf ein Bild. Jede Karte: dict(name, col Höhe x Breite x 4, nor Höhe x Breite x 3, w, h in Metern, pivot)"""
    def __init__(s, width=2048, height=2048, gap=8): s.W = width; s.H = height; s.gap = gap; s.items = []
    def add(s, c): s.items.append(c)
    def build(s):
        x = y = s.gap; row = 0; info = {}; platz = []
        for c in sorted(s.items, key=lambda c: -c['col'].shape[0]):
            h, w = c['col'].shape[:2]
            if x + w + s.gap > s.W: x = s.gap; y = -(-(y + row + s.gap) // 16) * 16; row = 0
            if y + h + s.gap > s.H: raise RuntimeError(f"Atlas voll bei {c['name']}: {w} x {h} passt nicht mehr auf {s.W} x {s.H}")
            platz.append((c, x, y, w, h)); row = max(row, h); x = -(-(x + w + s.gap) // 16) * 16
        s.H = -(-(y + row + s.gap) // 16) * 16; col = np.zeros((s.H, s.W, 4), np.float32); nor = np.zeros((s.H, s.W, 3), np.float32); nor[...] = (.5, .5, 1.)  # nur so hoch wie nötig
        for c, x, y, w, h in platz: col[y:y + h, x:x + w] = c['col']; nor[y:y + h, x:x + w] = c['nor'][..., :3]; info[c['name']] = dict(w=round(c['w'], 4), h=round(c['h'], 4), pivot=round(c.get('pivot', .5), 4), r=c.get('r'), uv=(x / s.W, y / s.H, (x + w) / s.W, (y + h) / s.H), **c.get('more', {}))
        m = col[..., 3] > .35; col[..., :3] = dilate(col[..., :3], m, 14); nor = dilate(nor, m, 14); s.used = sum(w * h for _, _, _, w, h in platz) / (s.W * s.H)
        return col, nor, info

# ---------------------------------------------------------------- Bäume als Blender-Objekte (für Fernbilder und Vorschau)
def mat_tex(name, path, alpha=False, tone=(1, 1, 1), attr=None, translucent=0., uvk=1., weich=False):
    """Bild mal Tönung. weich: Laub bekommt Licht aus der ganzen Halbkugel seiner nach außen gebogenen Richtung (Merkmal bn), egal von welcher Seite man die Karte sieht. Sonst wäre jede zweite Karte als Ganzes dunkel"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    tex = N('ShaderNodeTexImage'); tex.image = image(path); mul = N('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; mul.inputs[2].default_value = (*tone, 1); L(tex.outputs[0], mul.inputs[1])
    src = mul.outputs[0]
    if attr: at = N('ShaderNodeAttribute'); at.attribute_name = attr; m2 = N('ShaderNodeMixRGB'); m2.blend_type = 'MULTIPLY'; m2.inputs[0].default_value = 1; L(src, m2.inputs[1]); L(at.outputs['Color'], m2.inputs[2]); src = m2.outputs[0]
    dif = N('ShaderNodeBsdfDiffuse'); out = N('ShaderNodeOutputMaterial'); L(src, dif.inputs['Color'])
    if weich:
        an = N('ShaderNodeAttribute'); an.attribute_name = 'bn'; ne = N('ShaderNodeVectorMath'); ne.operation = 'SCALE'; ne.inputs['Scale'].default_value = -1; L(an.outputs['Vector'], ne.inputs[0]); L(an.outputs['Vector'], dif.inputs['Normal'])
        tl = N('ShaderNodeBsdfTranslucent'); L(src, tl.inputs['Color']); L(ne.outputs[0], tl.inputs['Normal']); ad = N('ShaderNodeAddShader'); L(dif.outputs[0], ad.inputs[0]); L(tl.outputs[0], ad.inputs[1]); dif = ad
    if translucent: tl = N('ShaderNodeBsdfTranslucent'); L(src, tl.inputs['Color']); mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = translucent; L(dif.outputs[0], mx.inputs[1]); L(tl.outputs[0], mx.inputs[2]); dif = mx
    if alpha: tr = N('ShaderNodeBsdfTransparent'); mix = N('ShaderNodeMixShader'); L(tex.outputs['Alpha'], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(dif.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])
    else: L(dif.outputs[0], out.inputs[0])
    return m

def bobj(geo, name):
    p, n, uv, w, f = geo.arrays(); me = bpy.data.meshes.new(name); me.from_pydata(p.tolist(), [], f.tolist()); uvl = me.uv_layers.new(name='uv'); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uvl.data.foreach_set('uv', uv[li].ravel())
    a = me.attributes.new('bn', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', n.ravel()); c = me.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); col = np.ones((len(p), 4), np.float32); col[:, :3] = w[:, 3:4]; c.data.foreach_set('color', col.ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.normals_split_custom_set_from_vertices(n.tolist())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def impostor(objs, cmats, nmats, radius, top, fh, name, views=4, cols=4):
    """Bestellt das Fernbild: der Baum aus vier Richtungen im Abstand von 45 Grad, je Farbe mit Deckkraft und Richtung. Von der Gegenseite sieht man denselben Umriss gespiegelt, das macht der Browser. Gibt die Karte für den Atlas und ihren Abschluss zurück, der nach entwickeln() aufzurufen ist"""
    width = 2 * radius * 1.04; height = top * 1.03 + .1; ppm = fh / height; fw = min(512, max(16, int(math.ceil(width * ppm / 4)) * 4)); rows = views // cols; teile = []; w2 = fw / ppm / 2
    for k in range(views):  # Netz so drehen, dass man es von oben ansieht: x rechts, y oben, z zur Kamera
        a = k * math.tau / 8; D = np.array(((math.cos(a), math.sin(a), 0), (0, 0, 1), (math.sin(a), -math.cos(a), 0)), np.float32); oo = []
        for o in objs:
            me = o.data.copy(); n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); me.vertices.foreach_set('co', (v.reshape(-1, 3) @ D.T).ravel()); b = me.attributes['bn'].data; b.foreach_get('vector', v); q = v.reshape(-1, 3) @ D.T; b.foreach_set('vector', q.ravel()); me.update(); me.normals_split_custom_set_from_vertices(q.tolist())
            p = bpy.data.objects.new(f'{name}_{k}', me); bpy.context.scene.collection.objects.link(p); oo.append(p)
        teile.append(card(oo, cmats, nmats, (-w2, w2, -.1, height - .1), ppm, name, licht=(1.15, .4), res=(fw, fh), rand=.12))
    c = dict(name=name, w=width, h=height, more=dict(cols=cols, rows=rows))
    def fertig():
        c['col'] = np.zeros((rows * fh, cols * fw, 4), np.float32); c['nor'] = np.zeros((rows * fh, cols * fw, 3), np.float32)
        for k, t in enumerate(teile): r, q = k // cols, k % cols; c['col'][r * fh:(r + 1) * fh, q * fw:(q + 1) * fw] = t['col']; c['nor'][r * fh:(r + 1) * fh, q * fw:(q + 1) * fw] = t['nor']
    return c, fertig

# ---------------------------------------------------------------- Ausgabe
def write_glb(path, nodes, matnames):
    """Schlichtes GLB ohne Bilder. nodes: Liste aus dict(name, prims=[(Material, Geo)]) oder dict(name, punkte=[(Ort, Längsrichtung, Oberseite, Lichtrichtung, Größe, Nummer des Reises, Schwingen, Licht)]) oder dict(name, linien=[(Ort, Halbmesser, Schwingen, Licht, Zeichen)]). Dreht nach glTF: y nach oben"""
    blob = bytearray(); views = []; accs = []; meshes = []; gn = []
    def acc(arr, typ, comp, norm=False, mm=False, target=None):
        while len(blob) % 4: blob.append(0)
        raw = arr.tobytes(); v = dict(buffer=0, byteOffset=len(blob), byteLength=len(raw));
        if target: v['target'] = target
        views.append(v); blob.extend(raw); a = dict(bufferView=len(views) - 1, componentType=comp, count=len(arr), type=typ)
        if norm: a['normalized'] = True
        if mm: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
        accs.append(a); return len(accs) - 1
    for nd in nodes:
        prims = []
        if 'punkte' in nd:
            dreh = lambda i: np.array([(q[i][0], q[i][2], -q[i][1]) for q in nd['punkte']], np.float32); at = dict(POSITION=acc(dreh(0), 'VEC3', 5126, mm=True, target=34962), NORMAL=acc(dreh(2), 'VEC3', 5126, target=34962), _DIR=acc(dreh(1), 'VEC3', 5126, target=34962), _AUS=acc(dreh(3), 'VEC3', 5126, target=34962), _KARTE=acc(np.array([q[4:] for q in nd['punkte']], np.float32), 'VEC4', 5126, target=34962))
            meshes.append(dict(name=nd['name'], primitives=[dict(attributes=at, mode=0)])); gn.append(dict(name=nd['name'], mesh=len(meshes) - 1)); continue
        if 'linien' in nd:
            at = dict(POSITION=acc(np.array([(q[0][0], q[0][2], -q[0][1]) for q in nd['linien']], np.float32), 'VEC3', 5126, mm=True, target=34962), _HOLZ=acc(np.array([q[1:] for q in nd['linien']], np.float32), 'VEC4', 5126, target=34962))
            meshes.append(dict(name=nd['name'], primitives=[dict(attributes=at, mode=0)])); gn.append(dict(name=nd['name'], mesh=len(meshes) - 1)); continue
        for mi, g in nd['prims']:
            p, n, uv, w, f = g.arrays()
            if not len(f): continue
            p2 = np.stack((p[:, 0], p[:, 2], -p[:, 1]), 1).astype(np.float32); n2 = np.stack((n[:, 0], n[:, 2], -n[:, 1]), 1).astype(np.float32)
            at = dict(POSITION=acc(p2, 'VEC3', 5126, mm=True, target=34962), NORMAL=acc(n2, 'VEC3', 5126, target=34962), TEXCOORD_0=acc(uv.astype(np.float32), 'VEC2', 5126, target=34962), _WIND=acc(np.clip(w * 255 + .5, 0, 255).astype(np.uint8), 'VEC4', 5121, norm=True, target=34962))
            prims.append(dict(attributes=at, indices=acc(f.astype(np.uint32).ravel(), 'SCALAR', 5125, target=34963), material=mi))
        meshes.append(dict(name=nd['name'], primitives=prims)); gn.append(dict(name=nd['name'], mesh=len(meshes) - 1))
    while len(blob) % 4: blob.append(0)
    j = json.dumps(dict(asset=dict(version='2.0', generator='Rampe Flora'), scene=0, scenes=[dict(nodes=list(range(len(gn))))], nodes=gn, meshes=meshes, materials=[dict(name=m) for m in matnames], accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(blob))]), separators=(',', ':')).encode()
    while len(j) % 4: j += b' '
    with open(path, 'wb') as fh:
        fh.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(blob))); fh.write(struct.pack('<II', len(j), 0x4E4F534A)); fh.write(j); fh.write(struct.pack('<II', len(blob), 0x004E4942)); fh.write(blob)
