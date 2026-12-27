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

def sky(up=1.0, down=1.0):
    """Gleichmäßiges Himmelslicht: so zeigt ein Bild die reine Farbe mal Verschattung. down < up macht Unterseiten dunkler."""
    t = bpy.context.scene.world.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ'); mr = N('ShaderNodeMapRange'); bg = N('ShaderNodeBackground'); out = N('ShaderNodeOutputWorld')
    mr.inputs[1].default_value = -.25; mr.inputs[2].default_value = .25; mr.inputs[3].default_value = down; mr.inputs[4].default_value = up
    L(tc.outputs['Generated'], sep.inputs[0]); L(sep.outputs['Z'], mr.inputs[0]); L(mr.outputs[0], bg.inputs['Strength']); bg.inputs['Color'].default_value = (1, 1, 1, 1); L(bg.outputs[0], out.inputs[0])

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
    def object(self, name, mats, smooth=True):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); uvl = me.uv_layers.new(name='uv'); ca = me.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT')
        uv = np.array(self.uv, np.float32); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uvl.data.foreach_set('uv', uv[li].ravel())
        c = np.ones((len(self.v), 4), np.float32); c[:, :3] = np.array(self.col, np.float32).reshape(-1, 3); ca.data.foreach_set('color', c.ravel())
        if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        for m in mats: me.materials.append(m)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def shoot(objs, mats, cam_m, width, height, res, raw=False, name='bild'):
    """Aufnahme ohne Fluchtpunkt. objs bekommen dafür die Materialien mats (je Objekt eine Liste). Gibt das Bild als Feld zurück"""
    s = bpy.context.scene; cd = bpy.data.cameras.get('kam') or bpy.data.cameras.new('kam'); co = bpy.data.objects.get('kam')
    if not co: co = bpy.data.objects.new('kam', cd); s.collection.objects.link(co)
    cd.type = 'ORTHO'; cd.ortho_scale = max(width, height); cd.clip_start = .01; cd.clip_end = 2000; co.matrix_world = cam_m; s.camera = co
    s.render.resolution_x, s.render.resolution_y = res; s.view_settings.view_transform = 'Raw' if raw else 'Standard'
    for o, ms in zip(objs, mats):
        o.data.materials.clear()
        for m in ms: o.data.materials.append(m)
    p = os.path.join(TMP, name + '.png'); s.render.filepath = p; bpy.ops.render.render(write_still=True); return load(p)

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

def twig(spec, seed, lib):
    """Baut einen Zweig flach in der Ebene x/y (Fuß im Ursprung, Spitze nach +y) und gibt (Objekte, Farbmaterialien, Richtungsmaterialien, Rahmen) zurück.
    Blätter kommen aus einem Fotoatlas (leaf.src), oder sind gezeichnet: leaf.kind = 'bluete' (Blüten) oder 'spreite' (schmale Streifen)"""
    rng = random.Random(seed); L = spec['L']; lf = spec['leaf']; kind = lf.get('kind', 'foto'); src = Leaves(os.path.join(lib, 'tex', lf['src']), lf.get('tip', 'auto'), lf.get('pick'), lf.get('least', .0012)) if kind == 'foto' else None
    leaves, drawn, wood = Mesh(), Mesh(), Mesh(); st = spec.get('stems', {}); base = spec.get('tone', (1, 1, 1)); tj = spec.get('jit', (.02, .12, .16)); wc = spec.get('stemcol', (.16, .11, .07)); extra = spec.get('extra')
    def leaf(p, ang, lfx=lf, k=kind):
        ln = max(.3 * lfx['len'][0], rng.gauss(*lfx['len'])); droop = spec.get('droop', .12) * rng.uniform(.3, 1.6); fold = spec.get('fold', .06) * rng.uniform(.4, 1.4)
        M = Matrix.Translation(Vector(p) + Vector((0, 0, rng.uniform(-.012, .012)))) @ Matrix.Rotation(-ang, 4, 'Z') @ Matrix.Rotation(math.radians(rng.gauss(0, spec.get('pitch', 16))), 4, 'X') @ Matrix.Rotation(math.radians(rng.gauss(0, spec.get('roll', 22))), 4, 'Y')
        if k == 'bluete': blossom(M @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z') @ Matrix.Translation((0, 0, rng.uniform(0, .02))), drawn, rng, ln / 2, lfx['col'], lfx.get('core', (.75, .25, .35)))
        elif k == 'spreite':
            blade(M, drawn, ln, ln * lfx.get('ratio', .08), hsv(rng, lfx['col'], *tj), hsv(rng, lfx.get('col2', lfx['col']), *tj), lfx.get('curl', .15), lfx.get('n', 4))
            if lfx.get('rippe'):  # große Blätter: helle Mittelrippe und schräge Adern, die zum Rand laufen
                rc = lfx['rippe']; blade(M @ Matrix.Translation((0, 0, .004)), drawn, ln * .97, ln * lfx.get('ratio', .08) * .07, rc, rc, lfx.get('curl', .15), lfx.get('n', 4)); wd = ln * lfx.get('ratio', .08); c0 = lfx['col']
                for q in range(int(ln / .045)):
                    t = .08 + .86 * (q + rng.uniform(.2, .8)) / int(ln / .045); wl = wd * (math.sin(math.pi * min(1., t * 1.25 + .12)) ** .7) * (1 - t) ** .35 / 2; dk = tuple(c * rng.uniform(.8, .93) for c in c0)
                    for sx in (-1, 1): blade(M @ Matrix.Translation((0, t * ln, -lfx.get('curl', .15) * t * t * ln + .002)) @ Matrix.Rotation(-sx * math.radians(72), 4, 'Z'), drawn, wl * 1.02, .012, dk, dk, 0, 2)
        else:
            b = rng.choice(src.box); wd = ln * b['wid'] / b['len']
            def uv(s, t): q = b['base'] + b['ax'] * (t * b['len']) + b['px'] * (s * b['wid']); return (q[1] / src.w, q[0] / src.h)
            leaves.grid(M, 3, 4, lambda s, t: (s * wd, t * ln, -droop * t * t * ln + fold * abs(s) * wd * 2), uv, hsv(rng, base, *tj))
    def stem(p0, ang, length, r0, depth):
        """Ein Stiel als leicht gebogener Linienzug. Trägt Blätter und Seitenstiele"""
        n = max(3, int(length / .05)); pts = [Vector(p0)]; a = ang; bend = rng.uniform(-1, 1) * st.get('curve', .25) / n
        for i in range(n): a += bend + rng.uniform(-.04, .04); pts.append(pts[-1] + Vector((math.sin(a), math.cos(a), 0)) * (length / n) + Vector((0, 0, rng.uniform(-.004, .004))))
        wood.tube([tuple(p) for p in pts], [max(.0012, r0 * (1 - .75 * i / n)) for i in range(n + 1)], 4, wc)
        def at(t): f = min(.9999, t) * n; i = int(f); return pts[i].lerp(pts[i + 1], f - i), math.atan2((pts[i + 1] - pts[i]).x, (pts[i + 1] - pts[i]).y)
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
            t = (.14 if depth == 0 else .25) + .74 * (i + rng.uniform(.2, .8)) / ns; p, da = at(t); sgn = 1 if i % 2 else -1
            stem(p, da + sgn * math.radians(st.get('angle', 42) + rng.uniform(-8, 8)), length * st.get('ratio', .5) * (1 - st.get('fade', .5) * t) * rng.uniform(.8, 1.15), r0 * .55, depth + 1)
    stem((0, 0, 0), rng.uniform(-.04, .04), L, spec.get('stemr', .006), 0); objs, cms, nms = [], [], []
    if leaves.v:
        cm = mat_leaf('blatt', os.path.join(src.dir, 'color.jpg'), os.path.join(src.dir, 'opacity.jpg')); objs.append(leaves.object('blaetter', [cm])); cms.append([cm]); nms.append([mat_normal('blatt_n', os.path.join(src.dir, 'opacity.jpg'))])
    if drawn.v: objs.append(drawn.object('gezeichnet', [])); cms.append([mat_plain('farbe')]); nms.append([mat_normal('farbe_n')])
    objs.append(wood.object('stiele', [])); cms.append([mat_plain('holz')]); nms.append([mat_normal('holz_n')])
    v = np.array(leaves.v + drawn.v + wood.v); pad = .012; fr = (v[:, 0].min() - pad, v[:, 0].max() + pad, min(0, v[:, 1].min()) - .002, v[:, 1].max() + pad)
    return objs, cms, nms, fr

def card(objs, cmats, nmats, fr, ppm, name, maxpx=1024):
    """Nimmt den Zweig von oben auf: Farbe mit Deckkraft und Richtungsbild. Gibt dict mit Feldern und Maßen zurück"""
    w, h = fr[1] - fr[0], fr[3] - fr[2]; k = min(1, maxpx / (max(w, h) * ppm)); res = (max(8, int(round(w * ppm * k / 4)) * 4), max(8, int(round(h * ppm * k / 4)) * 4))
    cam = Matrix.Translation(((fr[0] + fr[1]) / 2, (fr[2] + fr[3]) / 2, 5)); sky(1, 1)
    col = shoot(objs, cmats, cam, w, h, res, name=name + '_c'); nor = shoot(objs, nmats, cam, w, h, res, raw=True, name=name + '_n')
    for o in objs: bpy.data.objects.remove(o)
    return dict(name=name, col=col, nor=nor[..., :3], w=w, h=h, pivot=(0 - fr[0]) / w)

# ---------------------------------------------------------------- Atlas
class Atlas:
    """Legt Karten in Reihen auf ein Bild. Jede Karte: dict(name, col Höhe x Breite x 4, nor Höhe x Breite x 3, w, h in Metern, pivot)"""
    def __init__(s, width=2048, height=2048, gap=8): s.W = width; s.H = height; s.gap = gap; s.items = []
    def add(s, c): s.items.append(c)
    def build(s):
        col = np.zeros((s.H, s.W, 4), np.float32); nor = np.zeros((s.H, s.W, 3), np.float32); nor[...] = (.5, .5, 1.); x = y = s.gap; row = 0; info = {}
        for c in sorted(s.items, key=lambda c: -c['col'].shape[0]):
            h, w = c['col'].shape[:2]
            if x + w + s.gap > s.W: x = s.gap; y += row + s.gap; row = 0
            if y + h + s.gap > s.H: raise RuntimeError(f"Atlas voll bei {c['name']}: {w} x {h} passt nicht mehr auf {s.W} x {s.H}")
            col[y:y + h, x:x + w] = c['col']; nor[y:y + h, x:x + w] = c['nor'][..., :3]; row = max(row, h)
            info[c['name']] = dict(w=round(c['w'], 4), h=round(c['h'], 4), pivot=round(c.get('pivot', .5), 4), uv=(x / s.W, y / s.H, (x + w) / s.W, (y + h) / s.H), **c.get('more', {})); x += w + s.gap
        m = col[..., 3] > .35; col[..., :3] = dilate(col[..., :3], m, 14); nor = dilate(nor, m, 14); s.used = (y + row + s.gap) / s.H
        return col, nor, info

# ---------------------------------------------------------------- Bäume als Blender-Objekte (für Fernbilder und Vorschau)
def mat_tex(name, path, alpha=False, tone=(1, 1, 1), attr=None, translucent=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    tex = N('ShaderNodeTexImage'); tex.image = image(path); mul = N('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; mul.inputs[2].default_value = (*tone, 1); L(tex.outputs[0], mul.inputs[1])
    src = mul.outputs[0]
    if attr: at = N('ShaderNodeAttribute'); at.attribute_name = attr; m2 = N('ShaderNodeMixRGB'); m2.blend_type = 'MULTIPLY'; m2.inputs[0].default_value = 1; L(src, m2.inputs[1]); L(at.outputs['Color'], m2.inputs[2]); src = m2.outputs[0]
    dif = N('ShaderNodeBsdfDiffuse'); out = N('ShaderNodeOutputMaterial'); L(src, dif.inputs['Color'])
    if translucent: tl = N('ShaderNodeBsdfTranslucent'); L(src, tl.inputs['Color']); mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = translucent; L(dif.outputs[0], mx.inputs[1]); L(tl.outputs[0], mx.inputs[2]); dif = mx
    if alpha: tr = N('ShaderNodeBsdfTransparent'); mix = N('ShaderNodeMixShader'); L(tex.outputs['Alpha'], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(dif.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])
    else: L(dif.outputs[0], out.inputs[0])
    return m

def bobj(geo, name):
    p, n, uv, w, f = geo.arrays(); me = bpy.data.meshes.new(name); me.from_pydata(p.tolist(), [], f.tolist()); uvl = me.uv_layers.new(name='uv'); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uvl.data.foreach_set('uv', uv[li].ravel())
    a = me.attributes.new('bn', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', n.ravel()); c = me.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); col = np.ones((len(p), 4), np.float32); col[:, :3] = w[:, 3:4]; c.data.foreach_set('color', col.ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.normals_split_custom_set_from_vertices(n.tolist())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def impostor(objs, cmats, nmats, radius, top, fh, name, views=8, cols=4):
    """Fernbild: der Baum aus acht Richtungen, je Farbe mit Deckkraft und Richtung. Gibt eine Karte für den Atlas zurück"""
    width = 2 * radius * 1.04; height = top * 1.03 + .1; ppm = fh / height; fw = min(384, max(16, int(math.ceil(width * ppm / 4)) * 4)); rows = views // cols
    col = np.zeros((rows * fh, cols * fw, 4), np.float32); nor = np.zeros((rows * fh, cols * fw, 4), np.float32); sky(1, 1)
    for k in range(views):
        a = k * math.tau / views; z = Vector((math.sin(a), -math.cos(a), 0)); x = Vector((math.cos(a), math.sin(a), 0)); y = Vector((0, 0, 1)); c = Vector((0, 0, height / 2 - .1)) + z * (radius * 3 + 20)
        M = Matrix(((x.x, y.x, z.x, c.x), (x.y, y.y, z.y, c.y), (x.z, y.z, z.z, c.z), (0, 0, 0, 1)))
        cc = shoot(objs, cmats, M, width, height, (fw, fh), name=name + '_f'); nn = shoot(objs, nmats, M, width, height, (fw, fh), raw=True, name=name + '_fn')
        r, q = k // cols, k % cols; col[r * fh:(r + 1) * fh, q * fw:(q + 1) * fw] = cc; nor[r * fh:(r + 1) * fh, q * fw:(q + 1) * fw] = nn
    return dict(name=name, col=col, nor=nor[..., :3], w=width, h=height, more=dict(cols=cols, rows=rows))

def preview(path, eye, at, res=(1280, 720), samples=48, sun=(.55, -.45, .62)):
    """Probebild mit Sonne und Himmel, nur zum Beurteilen der Form. Die Wahrheit ist die Werkstatt im Browser"""
    s = bpy.context.scene; s.render.film_transparent = False; s.view_settings.view_transform = 'Standard'; t = s.world.node_tree; t.nodes.clear(); N = t.nodes.new
    bg = N('ShaderNodeBackground'); bg.inputs['Color'].default_value = (.5, .68, 1., 1); bg.inputs['Strength'].default_value = 1.1; out = N('ShaderNodeOutputWorld'); t.links.new(bg.outputs[0], out.inputs[0])
    ld = bpy.data.lights.new('sonne', 'SUN'); ld.energy = 3.6; ld.angle = .02; lo = bpy.data.objects.new('sonne', ld); s.collection.objects.link(lo); lo.rotation_euler = Vector(sun).to_track_quat('Z', 'Y').to_euler()
    cd = bpy.data.cameras.new('auge'); cd.lens = 24; co = bpy.data.objects.new('auge', cd); s.collection.objects.link(co); co.location = eye; co.rotation_euler = (Vector(eye) - Vector(at)).to_track_quat('Z', 'Y').to_euler(); s.camera = co
    s.render.resolution_x, s.render.resolution_y = res; s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.filepath = path; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(lo); bpy.data.objects.remove(co); s.render.film_transparent = True; s.cycles.use_denoising = False

# ---------------------------------------------------------------- Ausgabe
def write_glb(path, nodes, matnames):
    """Schlichtes GLB ohne Bilder. nodes: Liste aus dict(name, prims=[(Material, Geo)]). Dreht nach glTF: y nach oben"""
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
