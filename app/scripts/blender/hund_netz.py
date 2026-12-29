# Hunde: Netz aus dem Abstandsfeld, Ohren, Augen, Nase und Krallen, dazu die Hilfen für Vorschaubilder.
# Die Maße stehen in hund_form.py im System der Welt (x links, y oben, z vorn). Blender hat z oben, deshalb wird beim Anlegen gedreht
import math
import bpy, numpy as np, openvdb as vdb
from hund_form import V, norm, glatt

zu_b = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
von_b = lambda P: np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)


def neu(name, P, F, mat=None):
    me = bpy.data.meshes.new(name); me.from_pydata(zu_b(np.asarray(P, dtype=float)).tolist(), [], [list(map(int, f)) for f in F]); me.validate(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o


def netz(feld, lo, hi, h):
    """Oberfläche feld = 0 im Kasten lo..hi als Vierecke, h ist die Kantenlänge"""
    n = np.ceil((hi - lo) / h).astype(int) + 1; D = np.empty(n, dtype=np.float32); xs = [lo[i] + np.arange(n[i]) * h for i in range(3)]
    Y, Z = np.meshgrid(xs[1], xs[2], indexing='ij'); yz = np.stack([Y.ravel(), Z.ravel()], 1)
    for i in range(0, n[0], 8):
        x = xs[0][i:i + 8]; P = np.concatenate([np.repeat(x, len(yz))[:, None], np.tile(yz, (len(x), 1))], 1); D[i:i + 8] = feld(P).reshape(len(x), n[1], n[2])
    g = vdb.FloatGrid(1.0); g.copyFromArray(np.clip(D, -9, 9)); g.transform = vdb.createLinearTransform(1.0); p, t, q = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    p, q = np.asarray(p, dtype=float) * h + lo, np.asarray(q); m = p - p.mean(0); innen = (np.cross(m[q[:, 1]] - m[q[:, 0]], m[q[:, 2]] - m[q[:, 0]]) * m[q].mean(1)).sum() < 0  # Rauminhalt negativ: Flächen schauen nach innen
    return p, q[:, ::-1] if innen else q


def koerper(h, vox):
    P0 = [f for f in ()]; J = list(h.J.values()) + h.rute + h.hals + [h.nase]; A = np.array(J); lo = np.array([-h.r['breit'] * 1.45 - .03, -.004, A[:, 2].min() - .07]); hi = np.array([h.r['breit'] * 1.45 + .03, max(A[:, 1].max(), h.kopf(0, h.r['kopf']['HO'], 0)[1]) + .05, A[:, 2].max() + .05])
    P, F = netz(h.feld, lo, hi, vox); return neu('Koerper', P, F)


# ---------- Vorschau ----------
def szene():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = 24; c.use_denoising = True
    try:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
        c.device = 'GPU'
    except Exception as e: print('ohne Grafikkarte', e)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .82, .92, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    s = bpy.data.objects.new('Sonne', bpy.data.lights.new('Sonne', 'SUN')); s.data.energy = 3.2; s.data.angle = .05; s.rotation_euler = (math.radians(48), math.radians(12), math.radians(35)); sc.collection.objects.link(s)
    neu('Boden', [(-6, 0, -6), (-6, 0, 6), (6, 0, 6), (6, 0, -6)], [(0, 1, 2, 3)], stoff('Boden', (.32, .33, .34))); sc.view_settings.view_transform = 'Standard'


def stoff(name, farbe, rau=.75):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*farbe, 1); b.inputs['Roughness'].default_value = rau; return m


def bild(pfad, von, zu, breite, sil=False, groesse=(900, 700)):
    """Bild ohne Fluchtpunkt. breite ist der gezeigte Ausschnitt in Metern, sil zeigt nur den schwarzen Umriss"""
    sc = bpy.context.scene; from mathutils import Vector; a, b = Vector(zu_b(np.array([von], dtype=float))[0]), Vector(zu_b(np.array([zu], dtype=float))[0]); cd = bpy.data.cameras.new('k'); cd.type = 'ORTHO'; cd.ortho_scale = breite; k = bpy.data.objects.new('k', cd); sc.collection.objects.link(k); k.location = a; k.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); sc.camera = k
    sc.render.resolution_x, sc.render.resolution_y = groesse; sc.render.filepath = pfad; bo = bpy.data.objects.get('Boden'); bg = sc.world.node_tree.nodes['Background']; alt = bg.inputs[0].default_value[:], bg.inputs[1].default_value; su = bpy.data.objects['Sonne']; vl = bpy.context.view_layer
    if sil: bo.hide_render = True; su.hide_render = True; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1; m = stoff('schwarz', (0, 0, 0), 1); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; vl.material_override = m; sc.cycles.samples = 8
    bpy.ops.render.render(write_still=True)
    if sil: bo.hide_render = False; su.hide_render = False; bg.inputs[0].default_value, bg.inputs[1].default_value = alt; vl.material_override = None; sc.cycles.samples = 24
    bpy.data.objects.remove(k)


# ---------- Knochen und Gewichte ----------
def knochen(h):
    """Name -> (Lage, Elternknochen), Eltern zuerst. Namen wie in S/tiere/schnittstelle.md, also ohne Umlaute"""
    J = h.J; h0, h1, h2 = h.hals; B = {'Becken': (V(0, J['huefte'][1] + h.H * .06, J['huefte'][2]), None), 'Ruecken': (h.sp[1], 'Becken'), 'Brust': (h.sp[2], 'Ruecken'), 'Hals1': (h0, 'Brust'), 'Hals2': (h1, 'Hals1'), 'Kopf': (h2, 'Hals2')}
    for L, sx in (('L', 1), ('R', -1)):
        m = V(sx, 1, 1); vor = 'Brust'
        for n, j in (('Schulter', 'schulterblatt'), ('Oberarm', 'bug'), ('Unterarm', 'ellbogen'), ('Mittelhand', 'hand'), ('ZehenV', 'vballen')): B[n + L] = (J[j] * m, vor); vor = n + L
        vor = 'Becken'
        for n, j in (('Oberschenkel', 'huefte'), ('Unterschenkel', 'knie'), ('Mittelfuss', 'sprung'), ('ZehenH', 'hballen')): B[n + L] = (J[j] * m, vor); vor = n + L
        e = ohr_pfad(h, sx)[0]; B['Ohr' + L] = (e[0], 'Kopf'); B['Ohr' + L + '1'] = (e[len(e) // 2], 'Ohr' + L)
    for i in range(5): B['Schwanz%d' % (i + 1)] = (h.rute[i * 3], 'Becken' if not i else 'Schwanz%d' % i)
    return B


TEIL = {'schulter': 'Schulter', 'oberarm': 'Oberarm', 'unterarm': 'Unterarm', 'hand': 'Mittelhand', 'pfoteV': 'ZehenV', 'oberschenkel': 'Oberschenkel', 'unterschenkel': 'Unterschenkel', 'mittelfuss': 'Mittelfuss', 'pfoteH': 'ZehenH'}
def gewichte(h, P, namen):
    """Zu welchem Knochen jede Ecke gehört, weich an den Gelenken: (N, Knochen)"""
    D = np.full((len(P), len(namen)), 9.0); ix = {n: i for i, n in enumerate(namen)}; b = h.b
    for k, f, _ in h.teile:
        e = f(P)
        if k == 'rumpf':
            z = P[:, 2]; m1, m2 = h.hz + (h.vz - h.hz) * .28, h.hz + (h.vz - h.hz) * .62; g = .10 * h.H / .6
            for n, d in (('Becken', np.maximum(0, z - m1 + g)), ('Ruecken', np.maximum(0, np.maximum(m1 - z, z - m2) + g * .5)), ('Brust', np.maximum(0, m2 - z + g))): D[:, ix[n]] = np.minimum(D[:, ix[n]], e + d * .35)
            continue
        n = {'hals1': 'Hals1', 'hals2': 'Hals2', 'kopf': 'Kopf'}.get(k) or ('Schwanz' + k[4:] if k.startswith('rute') else TEIL[k[:-1]] + k[-1]); D[:, ix[n]] = np.minimum(D[:, ix[n]], e)
    # Seiten trennen: der linke Schenkel zieht nie am rechten
    for n, i in ix.items():
        if n[-1] in 'LR' and not n.startswith('Ohr'): D[:, i] += np.maximum(0, -P[:, 0] * (1 if n[-1] == 'L' else -1)) * 2.5
        if n.startswith('Ohr'): D[:, i] = 9
    W = np.exp(-(D - D.min(1, keepdims=True)) / (.0105 * max(.45, b))); return W / W.sum(1, keepdims=True)


def glaetten(W, F, n):
    """Gewichte über die Nachbarn im Netz verteilen, damit sich die Haut an Gelenken weich biegt"""
    F = np.asarray(F); E = np.concatenate([F[:, [i, (i + 1) % F.shape[1]]] for i in range(F.shape[1])]); E = np.concatenate([E, E[:, ::-1]]); k = np.bincount(E[:, 0], minlength=len(W))[:, None] + 1e-9
    for _ in range(n): S = np.zeros_like(W); np.add.at(S, E[:, 0], W[E[:, 1]]); W = W * .4 + S / k * .6
    return W / W.sum(1, keepdims=True)


# ---------- Ohren, Augen, Krallen ----------
def ohr_pfad(h, sx):
    """Mittellinie des Ohrs von der Wurzel zur Spitze, Richtung der Rückseite und Breite je Punkt"""
    K, c, k = h.r['kopf'], h.kopf, h.r['ohr']; W, HO, L = K['W'], K['HO'], K['L']; S = L - K['F']; oh, ob = h.r['ohrmass']; X, U, Fv = V(sx, 0, 0), h.ku, h.kv; r = lambda x, u, f: X * x + U * u + Fv * f
    if k in ('steh', 'steh_rund'):
        p0 = c(W * .30 * sx, HO * .30, S * .30); auf = norm(r(.20, 1, -.02)); P = [p0 + auf * oh * t + r(.0, 0, .10) * oh * t * t for t in np.linspace(0, 1, 9)]; N = [norm(r(.30, .05, -.95)) for _ in P]
        w = [.80, .98, 1.0, .95, .84, .68, .48, .25, .03] if k == 'steh' else [.86, 1.0, 1.0, .95, .86, .74, .58, .36, .08]; wo = [.44, .42, .36, .30, .25, .20, .15, .1, .05]
    elif k in ('haenge', 'haenge_lang'):
        a = .10 if k == 'haenge' else .02; q = [(.36, .24 + a, .40), (.47, .20 + a, .43), (.545, .06 + a, .46), (.575, -.12, .49)]; ende = oh / HO; q += [(.575, -.12 - (ende - .5) * .45, .52), (.555, -.12 - (ende - .5) * .85, .55), (.535, -.12 - (ende - .5) * 1.1, .565)]
        P = [c(W * x * sx, HO * u, S * f) for x, u, f in q]; N = [norm(v) for v in (r(.3, 1, 0), r(.75, .8, 0), r(1, .3, .05), r(1, .02, .08), r(1, -.05, .1), r(1, -.05, .1), r(1, -.05, .1))]; w = [.62, .86, 1.0, 1.0, .92, .66, .12]; wo = [-.05, -.08, -.10, -.10, -.08, -.05, 0]
    else:  # Kippohr: steigt kurz auf und fällt nach vorn über, die Spitze zeigt zum Auge
        q = [(.29, .32, .26), (.36, .52, .28), (.42, .64, .38), (.47, .60, .55), (.50, .42, .70), (.50, .22, .80), (.485, .06, .86)]; P = [c(W * x * sx, HO * u, S * f) for x, u, f in q]
        N = [norm(v) for v in (r(.35, .2, -.9), r(.45, .4, -.7), r(.5, .9, -.1), r(.6, .8, .35), r(.8, .4, .45), r(.85, .2, .45), r(.85, .1, .45))]; w = [.80, 1.0, 1.0, .92, .72, .42, .05]; wo = [.26, .22, .10, .0, -.03, -.03, 0]
    return np.array(P), np.array(N), np.array(w) * ob * .5, np.array(wo)


def ohr(h, sx, nu):
    """Ohr als dünne gewölbte Fläche mit Vorder- und Rückseite. Gibt Ecken, Flächen, Texturort (0..1), Seite (0 außen, 1 innen) und Anteil bis zur Spitze zurück"""
    P, N, w, wo = ohr_pfad(h, sx); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Q = np.cross(N, T); Q /= np.linalg.norm(Q, axis=1)[:, None]; M = np.cross(T, Q); d0 = .0036 * (h.H / .6) ** .5; A, F, UV, T2 = [], [], [], []; s = np.linspace(-1, 1, nu)
    for seite in (0, 1):
        o = len(A)
        for i in range(n):
            for j, x in enumerate(s):
                dick = d0 * (1 - .6 * i / (n - 1)) * (1 - x * x) ** .5; woelb = wo[i] * w[i] * 2 * (1 - x * x) - wo[i] * w[i] * 1.0
                A.append(P[i] + Q[i] * x * w[i] + M[i] * (woelb + (dick if seite == 0 else -dick))); UV.append((x * .5 + .5, i / (n - 1))); T2.append(i / (n - 1))
        for i in range(n - 1):
            for j in range(nu - 1):
                a, b, c, d = o + i * nu + j, o + i * nu + j + 1, o + (i + 1) * nu + j + 1, o + (i + 1) * nu + j; F.append((a, b, c, d) if seite == 0 else (a, d, c, b))
    A = np.array(A); F = np.array(F); SE = np.repeat([0, 1], n * nu); f0 = F[0]; nn = np.cross(A[f0[1]] - A[f0[0]], A[f0[3]] - A[f0[0]])
    if nn @ M[0] < 0: F = F[:, ::-1]
    return A, F, np.array(UV), SE, np.array(T2)


def auge(h, i, ring, seg):
    """Vorderer Teil des Augapfels. Texturort: Mitte ist die Pupille"""
    p, bl = h.lid[i]; a = h.augenr; m = p - bl * a * .30; e1 = norm(np.cross(h.ku, bl)); e2 = np.cross(bl, e1); A = [m + bl * a]; UV = [(.5, .5)]; F = []
    for r in range(1, ring + 1):
        th = r / ring * math.radians(82)
        for s in range(seg): ph = s / seg * 2 * math.pi; A.append(m + a * (bl * math.cos(th) + (e1 * math.cos(ph) + e2 * math.sin(ph)) * math.sin(th))); UV.append((.5 + .5 * r / ring * math.cos(ph), .5 + .5 * r / ring * math.sin(ph)))
    at = lambda r, s: 1 + (r - 1) * seg + s % seg
    for s in range(seg):
        F.append((0, at(1, s), at(1, s + 1)))
        for r in range(1, ring): F += [(at(r, s), at(r + 1, s), at(r + 1, s + 1)), (at(r, s), at(r + 1, s + 1), at(r, s + 1))]
    return np.array(A), F, np.array(UV)


def kralle(c, r, l, seg=5):
    """Kleine gebogene Kralle nach vorn unten"""
    A, F = [], []
    for i, (t, q) in enumerate(((0, 1), (.55, .72))):
        for s in range(seg): a = s / seg * 2 * math.pi; A.append(c + V(math.cos(a) * r * q * .8, math.sin(a) * r * q - l * .30 * t * t, l * t))
    A.append(c + V(0, -l * .42, l * .95)); A = [np.array([a[0], max(a[1], .0008), a[2]]) for a in A]
    for s in range(seg): t = (s + 1) % seg; F += [(s, t, seg + t), (s, seg + t, seg + s), (seg + s, seg + t, 2 * seg)]
    return np.array(A), F
