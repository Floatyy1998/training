# Bambushain von Arashiyama: Reisigzaun (Kogakigaki) als Bild mit Deckung und Relief. Tausende dünner Zweige, unten dicht gebündelt, oben ausgefranst, davor drei Querstangen aus Bambus. Kachelt waagrecht.
#   blender -b --factory-startup -P scripts/blender/hain.py -- <Zielordner>
# Ergebnis: zaun_c.png (Farbe und Deckung), zaun_n.png (Richtung der Flächen). Selbst erzeugt, keine fremden Bilder
import bpy, sys, math, random, os
from mathutils import Vector
out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True); r = random.Random(7); B, H = 2.4, 1.8
# Blütenblätter am Boden und auf dem Wasser: --blueten statt des Zauns. Ergebnis: blueten_c.png, 1024 x 1536 mit Deckung. Oben 5 x 5 m Boden (kachelt längs, links im Bild liegt die Mauer: Zeile 0 = Mauer), unten 5 x 2,5 m Wasser (Zeile 0 = Ufer)
def blueten():
    import numpy as np
    W, H, M = 1024, 1536, 1024 / 5; q = np.random.default_rng(11); A = np.zeros((H, W), np.float32); RGB = np.zeros((H, W, 3), np.float32); RGB[:] = (.9, .76, .79)
    f = np.fft.fft2(q.normal(size=(512, 512))); k = np.hypot(np.fft.fftfreq(512)[None] * 512, np.fft.fftfreq(512)[:, None] * 512); n = np.fft.ifft2(f * np.exp(-(k / 7) ** 2)).real; n = np.clip(.5 + .3 * n / n.std(), 0, 1)
    def blatt(x, y, r, a, breit, hell, y0, y1):
        R = int(r + 2); gx, gy = np.meshgrid(np.arange(int(x) - R, int(x) + R + 1), np.arange(int(y) - R, int(y) + R + 1)); u = (gx - x) * math.cos(a) + (gy - y) * math.sin(a); v = -(gx - x) * math.sin(a) + (gy - y) * math.cos(a)
        d = np.sqrt((u / r) ** 2 + (v / (r * breit)) ** 2); m = np.clip((1 - d) * r + .5, 0, 1) * np.where((u > r * .55) & (np.abs(v) < r * .16), .25, 1); s = (gy >= y0) & (gy < y1); gy, gx, m, u = gy[s], gx[s] % W, m[s], u[s]
        c = np.stack([np.full_like(u, .97), .86 + .09 * np.clip(u / r, -1, 1), .885 + .08 * np.clip(u / r, -1, 1)], -1) * hell; RGB[gy, gx] = RGB[gy, gx] * (1 - m[..., None]) + c * m[..., None]; A[gy, gx] = np.maximum(A[gy, gx], m)
    def streu(zahl, dichte, y0, y1):
        t = 0
        while t < zahl:
            x, y = q.uniform(0, W), q.uniform(y0, y1); fl = n[int((y * .5) % 512), int((x * .5) % 512)]
            if q.random() < dichte((y - y0) / M, fl): blatt(x, y, q.uniform(1.9, 3.3), q.uniform(0, 6.283), q.uniform(.5, .8), q.uniform(.82, 1), y0, y1); t += 1
    # Boden: ein Saum angewehter Blätter am Rand des Wegs (1 bis 1,6 m neben der Mauer), sonst Flecken, nach außen dünner
    streu(12000, lambda m, fl: min(1, (.16 + .9 * fl ** 3) * max(0, 1 - m / 4.8) ** 1.1 + .75 * math.exp(-((m - 1.3) / .16) ** 2) * (.25 + fl)), 0, 1024)
    # Wasser: Blütenflöße, dicht am Ufer, zur Mitte zerrissen
    streu(9000, lambda m, fl: min(1, max(0, fl * 1.7 - .55 - m * .16) ** 1.5 + .012), 1024, 1536)
    p = np.dstack([RGB, np.maximum(A, 2 / 255)]); im = bpy.data.images.new('blueten', W, H, alpha=True); im.pixels.foreach_set(p[::-1].astype(np.float32).ravel()); im.filepath_raw = os.path.join(out, 'blueten_c.png'); im.file_format = 'PNG'; im.save(); print('Deckung Boden %.3f Wasser %.3f' % (A[:1024].mean(), A[1024:].mean()))
if '--blueten' in sys.argv: blueten(); sys.exit()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
V, F, C = [], [], []
def rohr(pts, rad, farbe, seiten=3):
    o = len(V)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); x = d.cross(Vector((0, 1, 0.01))).normalized(); y = d.cross(x)
        for k in range(seiten): a = k / seiten * math.tau + .5; V.append(p + (x * math.cos(a) + y * math.sin(a)) * rad[i]); C.append(farbe)
    for i in range(len(pts) - 1):
        for k in range(seiten): a, b = o + i * seiten + k, o + i * seiten + (k + 1) % seiten; F.append((a, b, b + seiten, a + seiten))
def ton():
    h = r.random(); a, b = ((.30, .19, .095), (.46, .33, .19)) if h < .7 else ((.17, .10, .05), (.27, .17, .09)) if h < .9 else ((.52, .42, .29), (.62, .52, .38)); t = r.random(); return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def zweig(x, z0, L, y, neig, dick, farbe):
    n = 6; d = Vector((math.sin(neig), 0, math.cos(neig))); p = Vector((x, y, z0)); pts, rad = [], []
    for i in range(n + 1): pts.append(p.copy()); rad.append(dick * (1 - .72 * i / n)); d = (d + Vector((r.gauss(0, .075), r.gauss(0, .03), 0))).normalized(); p = p + d * (L / n)
    for dx in (-B, 0, B):
        if -.5 < x + dx < B + .5: rohr([q + Vector((dx, 0, 0)) for q in pts], rad, farbe)
    if r.random() < .75:  # feine Seitentriebe am oberen Ende
        for _ in range(3):
            i = r.randint(2, n - 1); w = neig + r.choice((-1, 1)) * r.uniform(.25, .7); e = Vector((math.sin(w), r.uniform(-.2, .2), math.cos(w))); l = r.uniform(.12, .34)
            for dx in (-B, 0, B):
                if -.5 < x + dx < B + .5: q = pts[i] + Vector((dx, 0, 0)); rohr([q, q + e * l * .5, q + (e + Vector((0, 0, .2))) * l], [dick * .4, dick * .32, dick * .15], farbe)
for i in range(5200):
    lage = r.random(); zweig(r.uniform(0, B), r.uniform(-.15, .1) if lage < .55 else r.uniform(.2, .75), r.uniform(.75, 1.25) if lage < .55 else r.uniform(.6, .98), r.uniform(-.1, .1), r.gauss(0, .13), r.uniform(.0022, .0052), ton())
for z, dick in ((.33, .021), (.80, .021), (1.2, .019)):  # Querstangen, je zwei halbe Halme mit Knoten, dazu Schnur
    for dz in (-.017, .02):
        x = -.4; g = (.30, .22, .11) if dz < 0 else (.35, .27, .14)
        while x < B + .4: rohr([Vector((x, -.14, z + dz)), Vector((x + .285, -.14, z + dz)), Vector((x + .295, -.14, z + dz)), Vector((x + .30, -.14, z + dz))], [dick * .85, dick * .85, dick, dick], g, 10); x += .30
    for k in range(4):
        x = (k + .5) * B / 4
        for q in range(4): rohr([Vector((x - .02 + q * .008, -.168, z - .055)), Vector((x - .012 + q * .008, -.172, z + .06))], [.0035] * 2, (.05, .035, .025), 5)
me = bpy.data.meshes.new('zaun'); me.from_pydata([tuple(v) for v in V], [], F); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT')
for i, c in enumerate(C): at.data[i].color = (*c, 1)
me.polygons.foreach_set('use_smooth', [True] * len(F)); ob = bpy.data.objects.new('zaun', me); bpy.context.collection.objects.link(ob)
def stoff(normal):
    m = bpy.data.materials.new('m'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial')
    if normal:
        g = N.new('ShaderNodeNewGeometry'); e = N.new('ShaderNodeEmission'); s = N.new('ShaderNodeSeparateXYZ'); c = N.new('ShaderNodeCombineXYZ'); L.new(g.outputs['Normal'], s.inputs[0])
        for i, (von, mal) in enumerate((('X', .5), ('Z', .5), ('Y', -.5))): q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = mal; q.inputs[2].default_value = .5; L.new(s.outputs[von], q.inputs[0]); L.new(q.outputs[0], c.inputs[i])
        L.new(c.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0])
    else: a = N.new('ShaderNodeAttribute'); a.attribute_name = 'c'; d = N.new('ShaderNodeBsdfDiffuse'); L.new(a.outputs['Color'], d.inputs[0]); L.new(d.outputs[0], o.inputs[0])
    return m
S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 48; S.cycles.use_denoising = False; S.render.film_transparent = True; S.render.resolution_x, S.render.resolution_y = 1024, 768; S.view_settings.view_transform = 'Standard'; S.cycles.max_bounces = 3
w = S.world or bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.25
cam = bpy.data.cameras.new('k'); cam.type = 'ORTHO'; cam.ortho_scale = B; k = bpy.data.objects.new('k', cam); bpy.context.collection.objects.link(k); k.location = (B / 2, -5, H / 2); k.rotation_euler = (math.pi / 2, 0, 0); S.camera = k
for normal in (False, True):
    me.materials.clear(); me.materials.append(stoff(normal)); S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.view_settings.view_transform = 'Raw' if normal else 'Standard'; S.cycles.samples = 16 if normal else 48
    S.render.filepath = os.path.join(out, 'zaun_n.png' if normal else 'zaun_c.png'); bpy.ops.render.render(write_still=True)
print('FERTIG', len(F), 'Flächen')
