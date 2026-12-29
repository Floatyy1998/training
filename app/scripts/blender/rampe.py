# Werkzeug für die Bausätze der 3D-Welt. Ein Bausatz-Skript (z. B. venedig.py) baut damit Fassadenteile in Blender,
# backt Fototexturen samt Schmutz, Schatten in den Ritzen und Relief in einen Atlas und schreibt GLB, JSON und WebP.
# Aufruf:  blender -b --factory-startup -P <bausatz>.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# Maße in Metern. Achsen beim Bauen: x nach rechts an der Wand entlang, y nach oben, z aus der Wand heraus. Flächen gegen den Uhrzeigersinn, von außen gesehen.
import bpy, bmesh, math, os, sys, json, struct, time
import numpy as np

R = math.radians


def argumente():
    a = sys.argv
    return a[a.index('--') + 1:] if '--' in a else []


def nach_srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - .055)


def von_srgb(a):
    return np.where(a <= .04045, a / 12.92, np.power((a + .055) / 1.055, 2.4))


def pixel(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def halb(a):
    """Bild auf die halbe Kantenlänge verkleinern"""
    h, w, c = a.shape
    return a.reshape(h // 2, 2, w // 2, 2, c).mean((1, 3))


def maske_halb(a):
    """Farbmaske der Fernstufe (h, w, 3) auf die halbe Kantenlänge bringen; mit schreibe(..., 100) verlustfrei speichern. Im Blaukanal steht 1 = Akzentfarbe, .5 = Wandfarbe, 0 = eigene Farbe.
    Mitteln macht aus einem farbigen Flügel (1) neben dem weißen Rahmen (0) genau .5, also eine Linie in der Wandfarbe um jedes Fenster ("Rostflecken" auf Stufe 0). Darum: je Bildpunkt eine
    Klasse, und beim Verkleinern gewinnt die Mehrheit. Verlustbehaftet darf das Bild nicht gespeichert werden: WebP legt den Blaukanal nur in halber Auflösung ab und mischt ihn wieder."""
    b = a[:, :, 2]
    kl = np.where(b > .72, 2, np.where(b > .25, 1, 0))
    feld = [(y, x) for y in (-1, 0, 1) for x in (-1, 0, 1)]
    weit = lambda m: np.logical_or.reduce([np.roll(m, r, (0, 1)) for r in feld])
    wand = kl == 1
    echt = weit(np.logical_and.reduce([np.roll(wand, r, (0, 1)) for r in feld]))      # mindestens drei Punkte breit: wirklich Wand
    naht = wand & ~echt & weit(weit(kl == 2)) & weit(weit(kl == 0))                    # schmale Linie zwischen Akzent und eigener Farbe: nur ein Übergang (Kantenglättung, Bildkompression)
    kl[naht] = np.where(b[naht] > .5, 2, 0)
    akz = kl == 2
    for r in ((0, 1), (0, -1), (1, 0), (-1, 0)):                                       # Gitter und Sprossen sind zwei Punkte breit: einen Punkt zugeben, sonst verlieren sie die Mehrheit
        kl[np.roll(akz, r, (0, 1)) & (kl == 0)] = 2
    teil = lambda n: halb((kl == n).astype(np.float32)[:, :, None])[:, :, 0]
    z = halb(a[:, :, :3])
    z[:, :, :2] = np.round(z[:, :, :2] * 32) / 32                                      # Schatten und Rauheit in 32 Stufen: in der Ferne nicht zu sehen, das verlustfreie Bild wird halb so groß
    z[:, :, 2] = np.where(teil(2) >= .5, 1, np.where(teil(1) >= .5, .5, 0))
    return z


def saum(a, da, n=32):
    """Setzt ein Bild (h, w, c) von den gedeckten Punkten (da > 0) aus n Punkte weit in die leeren Flächen fort"""
    a, w = a * da[:, :, None], da.copy()
    fest = da > 0
    for _ in range(n):
        sa, sw = np.zeros_like(a), np.zeros_like(w)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
            sa += np.roll(a, d, ax)
            sw += np.roll(w, d, ax)
        neu = (~fest) & (sw > 0)
        a[neu] = sa[neu] / sw[neu][:, None]
        w[neu] = 1
        fest = fest | neu
        a[~fest] = 0
    return a


def schreibe(pfad, a, qual=90):
    """Schreibt ein fertig kodiertes Bild (Werte 0 bis 1, Zeile 0 ist unten) als WebP oder PNG; 3 oder 4 Kanäle"""
    h, w, c = a.shape
    img = bpy.data.images.new('aus', w, h, alpha=(c == 4))
    b = np.ones((h, w, 4), np.float32)
    b[:, :, :c] = np.clip(a, 0, 1)
    img.pixels.foreach_set(b.ravel())
    img.file_format = 'WEBP' if pfad.lower().endswith('.webp') else 'PNG'
    img.filepath_raw = pfad
    img.save(quality=qual)
    bpy.data.images.remove(img)


def lade(pfad, n=None, daten=False):
    """Lädt ein Bild als Zahlenfeld (h, w, 4), auf Wunsch auf n x n verkleinert; Farbbilder bleiben sRGB-kodiert"""
    img = bpy.data.images.load(pfad, check_existing=False)
    if daten:
        img.colorspace_settings.name = 'Non-Color'
    if n and (img.size[0] != n or img.size[1] != n):
        img.scale(n, n)
    a = pixel(img).copy()
    bpy.data.images.remove(img)
    return a


def bogen(art, x0, x1, y0, yk, stich=None, n=10):
    """Umriss einer Öffnung mit Bogen, gegen den Uhrzeigersinn ab links unten. art: 'gerade', 'rund', 'segment', 'spitz', 'kiel' (venezianischer Kielbogen).
    yk ist die Kämpferhöhe (dort beginnt der Bogen), stich die Bogenhöhe (bei 'rund' die halbe Breite)."""
    w = x1 - x0
    mx = (x0 + x1) / 2
    p = [(x0, y0), (x1, y0)]
    if art == 'gerade':
        return p + [(x1, yk), (x0, yk)]
    if art == 'rund':
        r = w / 2
        return p + [(mx + r * math.cos(t), yk + r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]
    if art == 'segment':
        s = stich or w * .18
        r = (w * w / 4 + s * s) / (2 * s)
        a = math.asin(w / 2 / r)
        return p + [(mx + r * math.sin(t), yk + s - r + r * math.cos(t)) for t in np.linspace(a, -a, n + 1)]
    if art == 'spitz':
        s = stich or w * .75
        r = (w * w / 4 + s * s) / w  # Kreis um einen Punkt auf der Kämpferlinie, der durch Fuß und Spitze geht
        a = math.atan2(s, r - w / 2)
        re = [(x1 - r + r * math.cos(t), yk + r * math.sin(t)) for t in np.linspace(0, a, n // 2 + 1)]
        li = [(x0 + r - r * math.cos(t), yk + r * math.sin(t)) for t in np.linspace(a, 0, n // 2 + 1)]
        return p + re + li[1:]
    if art == 'kiel':
        s = stich or w * .8
        k = n // 2 + 2
        # unten bauchig nach innen, oben in Gegenkurve zur Spitze
        re = []
        for i in range(k + 1):
            t = i / k
            # Bezierkurve vom rechten Kämpfer über einen Bauch zur Spitze
            ax, ay, bx, by, cx, cy, dx, dy = x1, yk, x1, yk + s * .52, mx + w * .10, yk + s * .62, mx, yk + s
            u = 1 - t
            re.append((u ** 3 * ax + 3 * u * u * t * bx + 3 * u * t * t * cx + t ** 3 * dx, u ** 3 * ay + 3 * u * u * t * by + 3 * u * t * t * cy + t ** 3 * dy))
        li = [(2 * mx - x, y) for x, y in reversed(re)]
        return p + re + li[1:]
    raise ValueError(art)


class Knoten:
    """Kleine Hilfe, um ein Material aus Knoten zusammenzustecken"""

    def __init__(self, mat):
        mat.use_nodes = True
        self.mat = mat
        self.t = mat.node_tree
        self.t.nodes.clear()
        self.out = self.t.nodes.new('ShaderNodeOutputMaterial')
        self.bsdf = self.t.nodes.new('ShaderNodeBsdfPrincipled')
        self.t.links.new(self.bsdf.outputs[0], self.out.inputs[0])
        self.co = self.t.nodes.new('ShaderNodeTexCoord')
        s = self.n('ShaderNodeSeparateXYZ')
        self.t.links.new(self.co.outputs['Object'], s.inputs[0])
        self.x, self.y = s.outputs[0], s.outputs[2]  # x an der Wand entlang, y nach oben (Blender: z)
        self.z = self.math('MULTIPLY', s.outputs[1], -1)  # z aus der Wand heraus (Blender: -y)
        self.ort = self.co.outputs['Object']

    def n(self, typ, **kw):
        k = self.t.nodes.new(typ)
        for a, b in kw.items():
            setattr(k, a, b)
        return k

    def setze(self, eingang, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, eingang)
        elif isinstance(v, (tuple, list)) and eingang.type == 'RGBA' and len(v) == 3:
            eingang.default_value = (*v, 1)
        else:
            eingang.default_value = v

    def math(self, op, a, b=None, c=None, clamp=False):
        k = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        self.setze(k.inputs[0], a)
        if b is not None:
            self.setze(k.inputs[1], b)
        if c is not None:
            self.setze(k.inputs[2], c)
        return k.outputs[0]

    def mal(self, a, b):
        return self.math('MULTIPLY', a, b)

    def plus(self, a, b):
        return self.math('ADD', a, b)

    def spanne(self, v, a, b, c=0., d=1., weich=False):
        """Bildet a..b auf c..d ab, begrenzt"""
        k = self.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP' if weich else 'LINEAR')
        for i, w in enumerate((v, a, b, c, d)):
            self.setze(k.inputs[i], w)
        return k.outputs[0]

    def mix(self, f, a, b, art='MIX'):
        k = self.n('ShaderNodeMix', data_type='RGBA', blend_type=art)
        self.setze(k.inputs[0], f)
        self.setze(k.inputs[6], a)
        self.setze(k.inputs[7], b)
        return k.outputs[2]

    def farbmal(self, a, b, f=1.):
        return self.mix(f, a, b, 'MULTIPLY')

    def vek(self, x, y, z):
        k = self.n('ShaderNodeCombineXYZ')
        for i, w in enumerate((x, y, z)):
            self.setze(k.inputs[i], w)
        return k.outputs[0]

    def grau(self, farbe):
        k = self.n('ShaderNodeRGBToBW')
        self.setze(k.inputs[0], farbe)
        return k.outputs[0]

    def rauschen(self, mass, fein=3., rau=.55, sx=1., sy=1., sz=1., versatz=0.):
        """Rauschen 0..1 im Raum des Teils; mass in Wiederholungen je Meter, sx/sy/sz strecken (kleiner = länger gezogen)"""
        m = self.n('ShaderNodeMapping')
        self.setze(m.inputs[0], self.ort)
        m.inputs['Location'].default_value = (versatz, versatz * .37, versatz * .71)
        m.inputs['Scale'].default_value = (sx, sz, sy)
        k = self.n('ShaderNodeTexNoise')
        self.setze(k.inputs['Vector'], m.outputs[0])
        k.inputs['Scale'].default_value = mass
        k.inputs['Detail'].default_value = fein
        k.inputs['Roughness'].default_value = rau
        return k.outputs[0]

    def bild(self, pfad, breite, daten=False, hoehe=None):
        """Foto in Kastenprojektion: klebt ohne UV auf alle Seiten, breite/hoehe = echte Größe einer Wiederholung in Metern"""
        m = self.n('ShaderNodeMapping')
        self.setze(m.inputs[0], self.ort)
        h = hoehe or breite
        m.inputs['Scale'].default_value = (1 / breite, 1 / breite, 1 / h)
        k = self.n('ShaderNodeTexImage', projection='BOX')
        k.projection_blend = .15
        k.image = bpy.data.images.load(pfad, check_existing=True)
        if daten:
            k.image.colorspace_settings.name = 'Non-Color'
        self.setze(k.inputs[0], m.outputs[0])
        return k.outputs[0]

    def ritzen(self, weite=.3):
        """1 = offen, 0 = tief in einer Ritze oder Ecke"""
        k = self.n('ShaderNodeAmbientOcclusion', samples=8)
        k.inputs['Distance'].default_value = weite
        return k.outputs['AO']

    def relief(self, hoehe, staerke=1., tiefe=.01, normal=None):
        k = self.n('ShaderNodeBump')
        k.inputs['Strength'].default_value = staerke
        k.inputs['Distance'].default_value = tiefe
        self.setze(k.inputs['Height'], hoehe)
        if normal is not None:
            self.setze(k.inputs['Normal'], normal)
        return k.outputs[0]

    def rund(self, radius=.004):
        """Normale mit abgerundeten Kanten; dazu 0..1, wie stark die Stelle Kante ist"""
        k = self.n('ShaderNodeBevel', samples=6)
        k.inputs['Radius'].default_value = radius
        g = self.n('ShaderNodeNewGeometry')
        d = self.n('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        self.setze(d.inputs[0], k.outputs[0])
        self.setze(d.inputs[1], g.outputs['Normal'])
        return k.outputs[0], self.spanne(d.outputs['Value'], .99, .80, 0, 1)

    def fertig(self, farbe, rau, normal=None, glas=0.):
        b = self.bsdf
        self.setze(b.inputs['Base Color'], farbe)
        self.setze(b.inputs['Roughness'], rau)
        b.inputs['Metallic'].default_value = 0
        if normal is not None:
            self.setze(b.inputs['Normal'], normal)
        # Glasanteil geht über das Leuchten in die Backstufe (sonst wäre die Farbe beim Backen schwarz)
        self.setze(b.inputs['Emission Color'], self.vek(glas, 0., 0.) if isinstance(glas, bpy.types.NodeSocket) else (glas, 0, 0, 1))
        b.inputs['Emission Strength'].default_value = 1
        self.ziel = self.n('ShaderNodeTexImage')
        self.ziel.name = 'BACKZIEL'


class Bau:
    """Ein Teil des Bausatzes. Ursprung: Mitte unten der Öffnung bzw. links unten bei Bändern, auf der Wandebene (z = 0)."""

    def __init__(self, kit, name, rolle, meta):
        self.kit, self.name, self.rolle, self.meta = kit, name, rolle, meta
        self.v, self.f = [], []

    def _insel(self):
        """Eigener Platz im UV-Raum, damit eigene Abwicklungen nicht zusammenwachsen"""
        # je Teil neu gezählt und eng gesetzt: weit draußen lösen Zahlen mit 32 Bit dünne Stäbe nicht mehr auf, sie fallen dann auf null Breite zusammen
        self._platz = getattr(self, '_platz', 0) + 1
        return self._platz * 20.

    def flaeche(self, pkt, mat, uv=None):
        i = len(self.v)
        self.v += [tuple(p) for p in pkt]
        self.f.append((list(range(i, i + len(pkt))), self.kit.mats[mat]['i'], uv))

    def viereck(self, a, b, c, d, mat, uv=None):
        self.flaeche([a, b, c, d], mat, uv)

    def quader(self, x0, y0, z0, x1, y1, z1, mat, ohne=''):
        """Kasten. ohne: Seiten weglassen (l links, r rechts, u unten, o oben, h hinten, v vorn). Der Mantel um die längste Achse wird in einem Stück abgewickelt"""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        o, c = self._insel(), 0.
        if dy >= dx and dy >= dz:  # stehend: vorn, rechts, hinten, links nebeneinander
            for n, q, w in (('v', ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), dx), ('r', ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)), dz),
                            ('h', ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)), dx), ('l', ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), dz)):
                if n not in ohne:
                    self.viereck(*q, mat, [(o + c, 0), (o + c + w, 0), (o + c + w, dy), (o + c, dy)])
                    c += w
            rest = 'ou'
        elif dx >= dz:  # liegend: vorn, oben, hinten, unten übereinander
            for n, q, w in (('v', ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), dy), ('o', ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)), dz),
                            ('h', ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)), dy), ('u', ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), dz)):
                if n not in ohne:
                    self.viereck(*q, mat, [(o, c), (o + dx, c), (o + dx, c + w), (o, c + w)])
                    c += w
            rest = 'lr'
        else:
            rest = 'vhlrou'
        for n, q in (('v', ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))), ('h', ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0))), ('l', ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0))),
                     ('r', ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1))), ('o', ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0))), ('u', ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)))):
            if n in rest and n not in ohne:
                self.viereck(*q, mat)

    def stab(self, a, b, d, mat):
        """Dünner Vierkantstab von a nach b (achsparallel), Mantel in einem Stück abgewickelt"""
        ax = max(range(3), key=lambda i: abs(b[i] - a[i]))
        u, w = [i for i in range(3) if i != ax]
        if (ax + 1) % 3 != u:  # Reihenfolge der Querachsen so, dass die Flächen nach außen zeigen
            u, w = w, u
        ecken = [(-d / 2, -d / 2), (d / 2, -d / 2), (d / 2, d / 2), (-d / 2, d / 2)]
        o, l = self._insel(), abs(b[ax] - a[ax])
        lo, hi = (a, b) if b[ax] > a[ax] else (b, a)
        for i in range(4):
            (u0, w0), (u1, w1) = ecken[i], ecken[(i + 1) % 4]
            def p(q, uu, ww):
                r = list(q)
                r[u] += uu
                r[w] += ww
                return tuple(r)
            self.viereck(p(lo, u0, w0), p(lo, u1, w1), p(hi, u1, w1), p(hi, u0, w0), mat, [(o + i * d, 0), (o + (i + 1) * d, 0), (o + (i + 1) * d, l), (o + i * d, l)])

    def profil(self, prof, x0, x1, mat, enden=False):
        """Zieht einen Querschnitt [(z, y), ...] von x0 bis x1 (Gesimse, Fensterbänke). Reihenfolge der Punkte: von unten an der Wand außen herum nach oben an die Wand"""
        o, t = self._insel(), 0.
        for (za, ya), (zb, yb) in zip(prof, prof[1:]):
            l = math.hypot(zb - za, yb - ya)
            self.viereck((x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb), mat, [(o, t), (o + x1 - x0, t), (o + x1 - x0, t + l), (o, t + l)])
            t += l
        if enden:
            self.flaeche([(x0, y, z) for z, y in prof], mat)
            self.flaeche([(x1, y, z) for z, y in reversed(prof)], mat)

    def zug(self, prof, pfad, mat, zu=True):
        """Zieht einen Querschnitt [(a, z), ...] an einem Umriss [(x, y), ...] in der Wandebene entlang (Gewände um Bögen).
        a = Abstand vom Umriss nach außen (weg von der Öffnung, negativ = in die Öffnung), z = aus der Wand heraus. Umriss gegen den Uhrzeigersinn."""
        n = len(pfad)
        aus, knick = [], []
        for i in range(n):
            p0, p1, p2 = pfad[(i - 1) % n], pfad[i], pfad[(i + 1) % n]
            if not zu and i == 0:
                p0 = (2 * p1[0] - p2[0], 2 * p1[1] - p2[1])
            if not zu and i == n - 1:
                p2 = (2 * p1[0] - p0[0], 2 * p1[1] - p0[1])
            d1 = (p1[0] - p0[0], p1[1] - p0[1])
            d2 = (p2[0] - p1[0], p2[1] - p1[1])
            l1, l2 = math.hypot(*d1) or 1, math.hypot(*d2) or 1
            n1, n2 = (d1[1] / l1, -d1[0] / l1), (d2[1] / l2, -d2[0] / l2)  # nach außen bei Umlauf gegen den Uhrzeigersinn
            mx, my = n1[0] + n2[0], n1[1] + n2[1]
            k = max(mx * n1[0] + my * n1[1], .35)
            aus.append((mx / k, my / k))
            knick.append((d1[0] * d2[0] + d1[1] * d2[1]) / (l1 * l2) < .64)
        m = n if zu else n - 1
        o, s = self._insel(), 0.
        ts = [0.]
        for (a0, z0), (a1, z1) in zip(prof, prof[1:]):
            ts.append(ts[-1] + math.hypot(a1 - a0, z1 - z0))
        for i in range(m):
            j = (i + 1) % n
            if knick[i]:  # an Ecken beginnt ein neues Stück der Abwicklung
                o, s = self._insel(), 0.
            l = math.hypot(pfad[j][0] - pfad[i][0], pfad[j][1] - pfad[i][1])
            for q, ((a0, z0), (a1, z1)) in enumerate(zip(prof, prof[1:])):
                A = (pfad[i][0] + aus[i][0] * a0, pfad[i][1] + aus[i][1] * a0, z0)
                B = (pfad[j][0] + aus[j][0] * a0, pfad[j][1] + aus[j][1] * a0, z0)
                C = (pfad[j][0] + aus[j][0] * a1, pfad[j][1] + aus[j][1] * a1, z1)
                D = (pfad[i][0] + aus[i][0] * a1, pfad[i][1] + aus[i][1] * a1, z1)
                self.viereck(A, B, C, D, mat, [(o + s, ts[q]), (o + s + l, ts[q]), (o + s + l, ts[q + 1]), (o + s, ts[q + 1])])
            s += l

    def laibung(self, loch, tiefe, mat, unten=True):
        """Innenseiten einer Öffnung von der Wandebene bis -tiefe"""
        self.zug([(0, 0), (0, -tiefe)], loch if unten else loch[1:] + loch[:1], mat, zu=unten)

    def scheibe(self, loch, z, mat):
        self.flaeche([(x, y, z) for x, y in loch], mat)

    def fenster(self, loch, tiefe, rahmen, glas, nx=2, ny=3, rb=.055, sb=.03, rt=.05):
        """Fensterrahmen samt Sprossen und Glas in einer Öffnung. nx Flügel, ny Scheiben übereinander, rb Rahmenbreite, sb Sprossenbreite"""
        xs, ys = [p[0] for p in loch], [p[1] for p in loch]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        z = -tiefe
        self.scheibe(loch, z - rt * .6, glas)
        self.zug([(0, z), (-rb, z), (-rb, z - rt * .6)], loch, rahmen)
        for i in range(1, nx):  # Mittelpfosten
            x = x0 + (x1 - x0) * i / nx
            self.quader(x - rb * .6, y0, z - rt * .6, x + rb * .6, y1, z + .006, rahmen, ohne='hou')
        for j in range(1, ny):
            y = y0 + (y1 - y0) * j / ny
            self.quader(x0, y - sb / 2, z - rt * .6, x1, y + sb / 2, z - .012, rahmen, ohne='hlr')

    def gitter(self, x0, y0, x1, y1, z, nx, ny, mat, d=.016):
        """Eisengitter aus Stäben"""
        for i in range(nx):
            x = x0 + (x1 - x0) * (i + .5) / nx
            self.stab((x, y0, z), (x, y1, z), d, mat)
        for j in range(ny):
            y = y0 + (y1 - y0) * (j + .5) / ny
            self.stab((x0, y, z + d), (x1, y, z + d), d, mat)

    def dreh(self, prof, cx, cz, n, mat, y0=0.):
        """Drehkörper um eine senkrechte Achse bei (cx, cz): prof = [(Radius, Höhe), ...] von unten nach oben"""
        o, t = self._insel(), 0.
        rm = max(r for r, _ in prof)
        b = 2 * math.pi * rm / n
        for (ra, ya), (rb, yb) in zip(prof, prof[1:]):
            l = math.hypot(rb - ra, yb - ya)
            for i in range(n):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                p = lambda r, y, a: (cx + r * math.sin(a), y0 + y, cz + r * math.cos(a))
                u0, u1 = o + i * b, o + (i + 1) * b
                if ra < 1e-6:
                    self.flaeche([p(ra, ya, a0), p(rb, yb, a0), p(rb, yb, a1)], mat, [((u0 + u1) / 2, t), (u0, t + l), (u1, t + l)])
                elif rb < 1e-6:
                    self.flaeche([p(ra, ya, a0), p(ra, ya, a1), p(rb, yb, a0)], mat, [(u0, t), (u1, t), ((u0 + u1) / 2, t + l)])
                else:
                    self.viereck(p(ra, ya, a0), p(ra, ya, a1), p(rb, yb, a1), p(rb, yb, a0), mat, [(u0, t), (u1, t), (u1, t + l), (u0, t + l)])
            t += l

    def grenzen(self):
        a = np.array(self.v)
        return a.min(0), a.max(0)


# Wie Blender die Werte eines Netzes je Sorte herausgibt: Name des Felds, Zahlen je Eintrag, Zahlentyp
WERTE = {'FLOAT': ('value', 1, np.float32), 'INT': ('value', 1, np.int32), 'INT8': ('value', 1, np.int32), 'BOOLEAN': ('value', 1, bool), 'FLOAT2': ('vector', 2, np.float32), 'FLOAT_VECTOR': ('vector', 3, np.float32),
         'FLOAT_COLOR': ('color', 4, np.float32), 'BYTE_COLOR': ('color', 4, np.float32), 'QUATERNION': ('value', 4, np.float32), 'INT32_2D': ('value', 2, np.int32), 'INT16_2D': ('value', 2, np.int32), 'FLOAT4X4': ('value', 16, np.float32)}


def trenne(me):
    """Je Punkt und Lichtrichtung ein eigener Punkt; gibt zurück, wie viele dazukamen. Cycles kennt je Punkt nur eine Richtung: teilen sich zwei Flächen bloß einen Eckpunkt oder eine scharfe Kante, läge sonst auf der ebenen Fläche ein Verlauf.
    Jeder neue Punkt nimmt alle Werte seines Vorbilds mit (etwa 'lokal', den Ort im Teil): blieben sie null, liefen Fotos zu Streifen aus. Werte je Ecke und je Fläche rührt das nicht an. Probe: probe_trenne.py"""
    n, m = len(me.loops), len(me.vertices)
    if not n:
        return 0
    vi, no, co = np.empty(n, np.int32), np.empty(n * 3, np.float32), np.empty(m * 3, np.float32)
    me.loops.foreach_get('vertex_index', vi)
    me.corner_normals.foreach_get('vector', no)
    me.vertices.foreach_get('co', co)
    key = np.column_stack((vi, np.rint(no.reshape(-1, 3) * 100).astype(np.int32)))
    u, inv = np.unique(key, axis=0, return_inverse=True)      # nach dem Punkt sortiert: die erste Richtung behält ihn, jede weitere bekommt einen neuen
    neu = np.r_[False, u[1:, 0] == u[:-1, 0]]
    ziel = np.where(neu, m + np.cumsum(neu) - 1, u[:, 0]).astype(np.int32)
    k = int(neu.sum())
    if k:
        her, werte = u[neu, 0], {}
        for a in me.attributes:
            if a.domain == 'POINT' and a.name != 'position':
                if a.data_type not in WERTE:
                    raise TypeError('trenne kennt die Sorte %s von %s nicht' % (a.data_type, a.name))
                feld, b, typ = WERTE[a.data_type]
                w = np.empty(m * b, typ)
                a.data.foreach_get(feld, w)
                werte[a.name] = feld, w.reshape(-1, b)
        me.vertices.add(k)
        me.vertices.foreach_set('co', np.r_[co, co.reshape(-1, 3)[her].ravel()])
        for name, (feld, w) in werte.items():
            me.attributes[name].data.foreach_set(feld, np.r_[w, w[her]].ravel())
        me.loops.foreach_set('vertex_index', ziel[inv.ravel()])
        for a in ('sharp_edge', 'sharp_face'):
            if a in me.attributes:
                me.attributes.remove(me.attributes[a])
        me.update(calc_edges=True)
    return k


def stirnen_aufhellen(ao, obs, mindest=.75):
    """Untergrenze für kleine Stirnflächen an Stufen und Schwellen: Zwischen Laibung und Boden backen sie fast schwarz, im Bild steht dann ein dunkles Loch neben dem hellen Tritt.
    Die Farbe wird später mit .45 + .55 * ao malgenommen; hier steigt ao so weit, dass die Stirn nie dunkler wird als mindest mal der Tritt darüber. Gibt die Zahl der Flächen zurück.
    ao: Bild (h, w, 4) mit Deckung, wird geändert. Klein heißt: senkrecht, bis 25 cm hoch, bis 0,1 m², Oberkante höchstens 1 m über dem Boden"""
    h, w = ao.shape[:2]
    zahl = 0

    def punkte(me, uv, p):
        q = uv[p.loop_start:p.loop_start + p.loop_total] * (w, h)
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0)
        x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, (w, h))
        if x1 <= x0 or y1 <= y0:
            return None
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        drin = np.zeros(gx.shape, bool)
        for i in range(1, len(q) - 1):
            a, b, c = q[0], q[i], q[i + 1]
            d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(d) < 1e-9:
                continue
            u = ((gx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (gy - a[1])) / d
            v = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / d
            t = 1.5 / math.sqrt(abs(d))                 # knapp über den Rand: dort liegen angeschnittene Bildpunkte
            drin |= (u > -t) & (v > -t) & (u + v < 1 + t)
        drin &= ao[y0:y1, x0:x1, 3] > .5                # nur, was wirklich gebacken ist
        return slice(y0, y1), slice(x0, x1), drin

    for o in obs:
        me = o.data
        if not len(me.polygons):
            continue
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 2)
        kaesten = {}

        def kasten(p):
            if p.index not in kaesten:
                e = co[list(p.vertices)]
                kaesten[p.index] = e.min(0), e.max(0)
            return kaesten[p.index]
        tritte = [p for p in me.polygons if p.normal.z > .9 and p.area > .015 and p.center.z < 1.03]
        for p in me.polygons:
            if abs(p.normal.z) > .3 or not .002 < p.area < .1:
                continue
            lo, hi = kasten(p)
            if hi[2] - lo[2] > .25 or hi[2] > 1:
                continue
            ueber = [t for t in tritte if hi[2] - .02 < t.center.z < hi[2] + .05 and (kasten(t)[0][:2] - .06 < p.center[:2]).all() and (kasten(t)[1][:2] + .06 > p.center[:2]).all()]
            if not ueber:
                continue
            tritt, ziel = punkte(me, uv, max(ueber, key=lambda t: t.area)), punkte(me, uv, p)
            if not tritt or not ziel:
                continue
            hell = ao[tritt[0], tritt[1], 0][tritt[2]]
            unten = (mindest * (.45 + .55 * float(hell.mean())) - .45) / .55 if len(hell) else 0
            if unten <= 0:
                continue
            feld = ao[ziel[0], ziel[1], :3]
            if feld[ziel[2]].size and float(feld[ziel[2]].min()) < unten:
                feld[ziel[2]] = unten + (1 - unten) * feld[ziel[2]]     # gestaucht statt abgeschnitten: der Verlauf bleibt
                zahl += 1
    return zahl


class Bausatz:
    def __init__(self, name, sammlung, aus, atlas=2048, flach=1024):
        self.schnell = bool(os.environ.get('RAMPE_SCHNELL'))  # zum Ausprobieren: halbe Auflösung, weniger Proben
        if self.schnell:
            atlas, flach = atlas // 2, flach // 2
        self.name, self.lib, self.aus, self.atlas, self.flach = name, sammlung, aus, atlas, flach
        os.makedirs(aus, exist_ok=True)
        self.mats, self.teile, self.quellen, self.regeln, self.kacheln = {}, [], {}, {}, {}
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'
        p = bpy.context.preferences.addons['cycles'].preferences
        for typ in ('OPTIX', 'CUDA'):
            try:
                p.compute_device_type = typ
                p.get_devices()
                if any(d.type == typ for d in p.devices):
                    for d in p.devices:
                        d.use = d.type == typ
                    sc.cycles.device = 'GPU'
                    break
            except Exception:
                pass
        sc.world = bpy.data.worlds.new('welt')
        sc.world.light_settings.distance = .9
        sc.view_settings.view_transform = 'Standard'
        self.sc = sc

    # ---------- Materialien ----------
    def _tex(self, tex, karte):
        p = os.path.join(self.lib, 'tex', tex, karte + '.jpg')
        if tex not in self.quellen:
            try:
                m = json.load(open(os.path.join(self.lib, 'tex', tex, 'meta.json'), encoding='utf-8'))
                self.quellen[tex] = {'id': tex, 'quelle': m.get('quelle'), 'lizenz': m.get('lizenz')}
            except Exception:
                self.quellen[tex] = {'id': tex, 'quelle': None, 'lizenz': None}
        return p if os.path.exists(p) else None

    def _mittel(self, tex):
        a = lade(self._tex(tex, 'color'), 64)[:, :, :3]
        return von_srgb(a).reshape(-1, 3).mean(0)

    def _neu(self, name, tint, dichte=1.):
        m = bpy.data.materials.new(name)
        self.mats[name] = {'mat': m, 'i': len(self.mats), 'tint': tint, 'dichte': dichte}
        return Knoten(m)

    def _altern(self, k, farbe, rau, schmutz, var, streifen, moos, dreck, kante, abrieb, abriebfarbe):
        """Legt Alter über eine Oberfläche: fleckige Helligkeit, Dreck in Ritzen, Laufspuren von Regen, Grün unten, abgestoßene Kanten"""
        if var:
            farbe = k.farbmal(farbe, k.vek(*[k.spanne(k.rauschen(.9, 3, versatz=3.1), .25, .75, 1 - var, 1 + var)] * 3))
        normal, kantig = k.rund(kante) if kante else (None, None)
        if schmutz:
            ao = k.ritzen(.32)
            d = k.spanne(k.plus(ao, k.mal(k.rauschen(7, 4, versatz=1.7), .35)), .55, 1.2, schmutz, 0, weich=True)
            farbe = k.mix(d, farbe, dreck)
            rau = k.math('ADD', rau, k.mal(d, .25), clamp=True)
        if streifen:
            # Regen zieht schmale dunkle Bahnen senkrecht nach unten, stärker unter Vorsprüngen
            bahn = k.spanne(k.rauschen(5, 3, sx=1, sy=.06, versatz=5.3), .5, .78, 0, 1, weich=True)
            unter = k.spanne(k.ritzen(.9), .5, 1., 1, .25)
            farbe = k.mix(k.mal(k.mal(bahn, unter), streifen), farbe, dreck)
        if moos:
            g = k.spanne(k.plus(k.y, k.mal(k.rauschen(3, 3, versatz=8.2), .5)), .05, .7, moos, 0, weich=True)
            farbe = k.mix(g, farbe, (.07, .10, .05))
        if abrieb and kantig is not None:
            farbe = k.mix(k.mal(k.mal(kantig, k.spanne(k.rauschen(22, 3, versatz=2.4), .35, .6)), abrieb), farbe, abriebfarbe)
        return farbe, rau, normal

    def foto(self, name, tex, breite, tint=None, hell=None, farbe=None, schmutz=.5, var=.08, streifen=.25, moos=0., relief=1., kante=.004, rau=1., dreck=(.10, .085, .07), abrieb=0., abriebfarbe=(.8, .78, .72), hoehe=None, rau_fest=None, dichte=1., patina=0.):
        """Material aus einem Foto der Sammlung. tint: None, 'wand' (bekommt später die Hausfarbe) oder 'akzent' (Farbe der Läden und Türen).
        hell: Foto auf diese mittlere Helligkeit und farblos stellen (für alles, was später eingefärbt wird). breite: echte Breite einer Wiederholung in Metern."""
        k = self._neu(name, tint, dichte)
        c = k.bild(self._tex(tex, 'color'), breite, hoehe=hoehe)
        if hell:
            m = self._mittel(tex)
            c = k.farbmal(c, tuple(float(hell / max(x, .02)) for x in m))
        if farbe:
            c = k.farbmal(c, farbe)
        pr = self._tex(tex, 'rough')
        r = k.mal(k.grau(k.bild(pr, breite, True, hoehe)), rau) if pr else rau * .85
        if rau_fest:
            r = k.spanne(k.grau(k.bild(pr, breite, True, hoehe)), 0, 1, rau_fest - .12, rau_fest + .12) if pr else rau_fest
        if patina:  # graue bis schwärzliche Krusten, wie auf altem Kalkstein
            pt = k.spanne(k.plus(k.rauschen(1.6, 4, .6, versatz=11.3), k.mal(k.rauschen(9, 3, versatz=12.9), .25)), .52, .80, 0, patina, weich=True)
            c = k.mix(pt, c, (.20, .19, .17))
        c, r, nrm = self._altern(k, c, r, schmutz, var, streifen, moos, dreck, kante, abrieb, abriebfarbe)
        pd = self._tex(tex, 'disp')
        if pd and relief:
            nrm = k.relief(k.grau(k.bild(pd, breite, True, hoehe)), relief, .012, nrm)
        k.fertig(c, r, nrm)
        return name

    def lack(self, name, tex, breite, tint='akzent', hell=.75, lamellen=0., bretter=0., schmutz=.5, abrieb=.5, abriebfarbe=(.30, .22, .15), dichte=1.):
        """Gestrichenes Holz. lamellen: Abstand der Lamellen eines Fensterladens in Metern; bretter: Brettbreite mit Fugen"""
        k = self._neu(name, tint, dichte)
        c = k.bild(self._tex(tex, 'color'), breite)
        m = self._mittel(tex)
        c = k.farbmal(c, tuple(float(hell / max(x, .02)) for x in m))
        pr = self._tex(tex, 'rough')
        r = k.grau(k.bild(pr, breite, True)) if pr else .6
        hoehe = None
        if lamellen:
            saege = k.math('FRACT', k.math('DIVIDE', k.y, lamellen))
            c = k.farbmal(c, k.vek(*[k.spanne(saege, 0, .45, .42, 1., weich=True)] * 3))
            hoehe = k.mal(saege, lamellen * .55)
        if bretter:
            fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, bretter)), .5)), .46, .5, 1, 0)
            c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, .35, 1)] * 3))
            hoehe = k.mal(fuge, .006)
        c, r, nrm = self._altern(k, c, r, schmutz, .07, .2, 0, (.10, .085, .07), .003, abrieb, abriebfarbe)
        if hoehe is not None:
            nrm = k.relief(hoehe, 1., 1., nrm)
        pd = self._tex(tex, 'disp')
        if pd:
            nrm = k.relief(k.grau(k.bild(pd, breite, True)), .6, .004, nrm)
        k.fertig(c, r, nrm)
        return name

    def glas(self, name, vorhang=.5, farbe=(.035, .045, .055), tint=None, dichte=.45):
        """Fensterglas: dunkel, spiegelnd, dahinter hier und da ein heller Vorhang. tint='akzent': das Glas nimmt die Akzentfarbe des Hauses an (getönte Glasfassaden; dann farbe hell wählen)"""
        k = self._neu(name, tint, dichte)
        c = k.mix(k.spanne(k.rauschen(.8, 2, versatz=4.4), .3, .7), farbe, tuple(x * 1.9 for x in farbe))
        if vorhang:
            # Vorhang: helle Fläche mit senkrechten Falten, nur hinter einem Teil der Scheiben
            falten = k.spanne(k.rauschen(9, 2, sx=1, sy=.05, versatz=6.6), .3, .7, .55, 1.)
            da = k.spanne(k.rauschen(.55, 1, sx=1, sy=.25, versatz=9.9), .52, .56, 0, vorhang)
            c = k.mix(da, c, k.farbmal((.42, .40, .36), k.vek(falten, falten, falten)))
        k.fertig(c, .06, None, glas=1.)
        return name

    def eisen(self, name, farbe=(.035, .035, .04), rost=.35):
        """Schmiedeeisen, dunkel gestrichen mit Roststellen"""
        k = self._neu(name, None, .7)
        r = k.spanne(k.rauschen(14, 4, versatz=7.7), .5, .68, 0, rost, weich=True)
        k.fertig(k.mix(r, farbe, (.20, .09, .04)), k.spanne(r, 0, 1, .45, .85), k.rund(.003)[0])
        return name

    def farbton(self, name, farbe, rau=.7, tint=None, schmutz=.4, var=.1, dichte=.6):
        """Schlichte Farbe ohne Foto (Stoff, Blech, Kunststoff), mit etwas Alter"""
        k = self._neu(name, tint, dichte)
        c, r, nrm = self._altern(k, k.mix(0., farbe, farbe), rau, schmutz, var, .15, 0, (.10, .085, .07), .003, 0, None)
        k.fertig(c, r, nrm)
        return name

    def kachel(self, schluessel, tex, breite, n=1024, hell=None, orm=False):
        """Legt ein Foto als kachelbare Textur für große Flächen ab (Wandputz, Ziegel, Dach): <tex>_c.webp, <tex>_n.webp, auf Wunsch <tex>_orm.webp"""
        c = lade(self._tex(tex, 'color'), n)[:, :, :3]
        if hell:
            lin = von_srgb(c)
            c = nach_srgb(lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell)
        schreibe(os.path.join(self.aus, tex + '_c.webp'), c, 88)
        schreibe(os.path.join(self.aus, tex + '_c_k.webp'), halb(c), 86)   # kleine Fassung für schwache Geräte
        e = {'c': tex + '_c.webp', 'c_k': tex + '_c_k.webp', 'breite': breite}
        pn = self._tex(tex, 'normal')
        if pn:
            schreibe(os.path.join(self.aus, tex + '_n.webp'), lade(pn, n, True)[:, :, :3], 92)
            e['n'] = tex + '_n.webp'
        if orm:
            o = np.ones((n, n, 3), np.float32)
            pa, pr = self._tex(tex, 'ao'), self._tex(tex, 'rough')
            if pa:
                o[:, :, 0] = lade(pa, n, True)[:, :, 0]
            if pr:
                o[:, :, 1] = lade(pr, n, True)[:, :, 0]
            o[:, :, 2] = 0
            schreibe(os.path.join(self.aus, tex + '_orm.webp'), o, 90)
            e['orm'] = tex + '_orm.webp'
        self.kacheln[schluessel] = e
        return e

    # ---------- Teile ----------
    def teil(self, name, rolle, **meta):
        b = Bau(self, name, rolle, meta)
        self.teile.append(b)
        return b

    def _objekt(self, b, versatz):
        me = bpy.data.meshes.new(b.name)
        bm = bmesh.new()
        vs = [bm.verts.new((x, -z, y)) for x, y, z in b.v]
        uvl = bm.loops.layers.uv.new('UVMap')
        fest = bm.faces.layers.int.new('fest')
        for idx, mi, uv in b.f:
            try:
                f = bm.faces.new([vs[i] for i in idx])
            except ValueError:
                continue
            f.material_index = mi
            f.smooth = True
            if uv:
                f[fest] = 1
                for l, q in zip(f.loops, uv):
                    l[uvl].uv = q
        # Punkte zusammenlegen, aber nicht an Blechen und Tüchern mit Vorder- und Rückseite an derselben Stelle: dort fiele sonst eine der beiden Seiten weg
        orte = {}
        bm.normal_update()
        for f in bm.faces:
            orte.setdefault(frozenset((round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4)) for v in f.verts), []).append(f)
        frei = {v for l in orte.values() if any(f.normal.dot(l[0].normal) < -.5 for f in l) for f in l for v in f.verts}
        bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v not in frei], dist=.0004)
        # Flächen, die sich nur in einer Ecke berühren, wieder trennen: sonst mittelt der Renderer dort ihre Lichtrichtungen, und Fotos mit Kastenprojektion verziehen sich zu dunklen Schlieren
        for v in list(bm.verts):
            if len(v.link_faces) > 1:
                offen = [e for e in v.link_edges if len(e.link_faces) == 1]
                bmesh.utils.vert_separate(v, offen if len(offen) > 2 else [])
        bm.to_mesh(me)
        bm.free()
        fl = np.zeros(len(me.polygons), np.int32)
        me.attributes['fest'].data.foreach_get('value', fl)
        me.polygons.foreach_set('select', (fl == 0))
        for m in self.mats.values():
            me.materials.append(m['mat'])
        me.set_sharp_from_angle(angle=R(38))
        ob = bpy.data.objects.new(b.name, me)
        ob.location = (versatz, 0, 0)
        self.sc.collection.objects.link(ob)
        return ob

    def _wand(self, b, versatz, lo, hi):
        """Rückwand mit Loch, nur fürs Backen: damit Schatten und Schmutz am Übergang zur Mauer stimmen"""
        if b.rolle.startswith('dach'):
            return None
        bm = bmesh.new()
        r = 1.2
        x0, x1, y0, y1 = lo[0] - r, hi[0] + r, min(lo[1], 0) - (0 if b.meta.get('boden') else r), hi[1] + r
        aussen = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        loch = b.meta.get('loch')
        if not loch and b.meta.get('voll'):   # hinter einem Teil, das sein ganzes Feld füllt, steht keine Wand: sonst läge alles hinter der Wandebene (Glas, Laibungen) beim Backen im Dunkeln
            e = .003
            loch = [(lo[0] + e, lo[1] + e), (hi[0] - e, lo[1] + e), (hi[0] - e, hi[1] - e), (lo[0] + e, hi[1] - e)]
        vs = [bm.verts.new((x, 0, y)) for x, y in aussen]
        if loch:
            ls = [bm.verts.new((x, 0, y)) for x, y in loch]
            n = len(ls)
            # Rand zwischen Rechteck und Loch als Dreiecksfächer über die Füllfunktion
            for i in range(4):
                bm.edges.new((vs[i], vs[(i + 1) % 4]))
            for i in range(n):
                bm.edges.new((ls[i], ls[(i + 1) % n]))
            bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=bm.edges[:])
            # die Füllung schließt auch das Loch: dessen Dreiecke wieder entfernen
            weg = [f for f in bm.faces if all(v in ls for v in f.verts)]
            bmesh.ops.delete(bm, geom=weg, context='FACES_ONLY')
        else:
            bm.faces.new(vs)
        if b.meta.get('boden'):
            g = [bm.verts.new(p) for p in ((x0, 0, 0), (x1, 0, 0), (x1, -3, 0), (x0, -3, 0))]
            bm.faces.new(g)
        me = bpy.data.meshes.new('wand_' + b.name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new('wand_' + b.name, me)
        ob.location = (versatz, 0, 0)
        me.materials.append(self._grau())
        self.sc.collection.objects.link(ob)
        return ob

    def _grau(self):
        m = bpy.data.materials.get('rueckwand')
        if not m:
            m = bpy.data.materials.new('rueckwand')
            m.use_nodes = True
            m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.6, .6, .6, 1)
        return m

    def _backe(self, art, bild, proben, obs, aktiv=None, rand=8, **kw):
        sc = self.sc
        sc.cycles.samples = max(2, proben // 4) if self.schnell else proben
        for m in self.mats.values():
            z = m['mat'].node_tree.nodes['BACKZIEL']
            z.image = bild
            m['mat'].node_tree.nodes.active = z
        for o in bpy.context.selected_objects:
            o.select_set(False)
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = aktiv or obs[0]
        if aktiv:
            aktiv.select_set(True)
        t = time.time()
        # Cycles kennt beim Backen je Punkt nur EINE Lichtrichtung. Wo sich Flächen verschiedener Richtung einen Punkt teilen (Wand und Fensterrahmen), lagen sonst Verläufe auf ebenen Flächen.
        # Darum backt dieser Durchgang einen Abzug, in dem jede Lichtrichtung ihren eigenen Punkt hat (trenne); das gespeicherte Netz bleibt, wie es ist. Netze mit eigenen Normalen haben das schon hinter sich
        getrennt = []
        for o in obs:
            if o.type == 'MESH' and not o.data.has_custom_normals:
                alt, neu = o.data, o.data.copy()
                if trenne(neu):
                    o.data = neu
                    getrennt.append((o, alt, neu))
                else:
                    bpy.data.meshes.remove(neu)
        try:
            bpy.ops.object.bake(type=art, margin=rand, margin_type='EXTEND', use_clear=False, target='IMAGE_TEXTURES', use_selected_to_active=bool(aktiv), **kw)
        finally:
            for o, alt, neu in getrennt:
                try:
                    o.data = alt
                    bpy.data.meshes.remove(neu)
                except (ReferenceError, RuntimeError):   # eine Hülle hat das Netz schon wieder weggeräumt
                    pass
        print('  gebacken', art, round(time.time() - t, 1), 's')

    def fertig(self, vorschau=None):
        t0 = time.time()
        sc, N = self.sc, self.atlas
        obs, waende = [], []
        ort, rechts = -9., -1e9   # Plätze alle 9 m; ein breites Teil bekommt mehrere, sonst läge es beim Backen im Schatten der Rückwand seines Nachbarn
        for i, b in enumerate(self.teile):
            lo, hi = b.grenzen()
            ort += 9.
            while ort + lo[0] - 1.2 < rechts + .1:
                ort += 9.
            rechts = ort + hi[0] + 1.2
            ob = self._objekt(b, ort)
            b.lo, b.hi, b.ob = lo, hi, ob
            obs.append(ob)
            w = self._wand(b, ort, lo, hi)
            if w:
                waende.append(w)
        # --- Abwicklung: gleiche Schärfe überall, dann dicht packen ---
        # Blender rechnet beim Abwickeln und Packen das Seitenverhältnis des aktiven Bildes ein: ohne diese Zeilen wäre das ein Foto, bei nicht quadratischen Fotos lägen die Teile dann verzerrt im Atlas
        for m in self.mats.values():
            z = m['mat'].node_tree.nodes.get('BACKZIEL')
            if z:
                m['mat'].node_tree.nodes.active = z
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_mode(type='FACE')
        bpy.ops.uv.smart_project(angle_limit=R(66), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False)  # nur Flächen ohne eigene Abwicklung sind gewählt
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.average_islands_scale()
        bpy.ops.object.mode_set(mode='OBJECT')
        # Unwichtiges (Glas, große glatte Flächen) bekommt weniger Platz im Atlas
        from bpy_extras.mesh_utils import mesh_linked_uv_islands
        gew = [m.get('dichte', 1.) for m in sorted(self.mats.values(), key=lambda m: m['i'])]
        for o in obs:
            me = o.data
            uv = np.empty(len(me.loops) * 2, np.float32)
            me.uv_layers.active.data.foreach_get('uv', uv)
            uv = uv.reshape(-1, 2)
            for insel in mesh_linked_uv_islands(me):
                fl_i = sum(me.polygons[p].area for p in insel) or 1
                g = sum(me.polygons[p].area * gew[me.polygons[p].material_index] for p in insel) / fl_i
                if abs(g - 1) < .01:
                    continue
                ls = np.concatenate([np.arange(me.polygons[p].loop_start, me.polygons[p].loop_start + me.polygons[p].loop_total) for p in insel])
                mitte = uv[ls].mean(0)
                uv[ls] = mitte + (uv[ls] - mitte) * g
            me.uv_layers.active.data.foreach_set('uv', uv.ravel())
        # Abstand der Stücke im Atlas: grobe Atlanten (große Teile, wenig Punkte je Meter) brauchen mehr, sonst mischt sich auf Entfernung das Nachbarstück in die Kanten (weiße und schwarze Striche an Fugen).
        # Kostet der breite Rand aber mehr als ein Achtel der Schärfe (viele schmale Stäbe), bleibt es bei 3
        fein = 0
        for rand in (3, 6, 3):
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.select_all(action='SELECT')
            bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=rand / N, shape_method='AABB')
            bpy.ops.object.mode_set(mode='OBJECT')
            fl, uvf = 0., 0.
            for o in obs:
                me = o.data
                uv = np.empty(len(me.loops) * 2, np.float32)
                me.uv_layers.active.data.foreach_get('uv', uv)
                uv = uv.reshape(-1, 2)
                for p in me.polygons:
                    fl += p.area
                    q = uv[p.loop_start:p.loop_start + p.loop_total]
                    uvf += abs(sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))) / 2
            dichte = math.sqrt(uvf / fl) * N
            if dichte >= 60 or (fein and (rand == 3 or dichte > fein * .875)):
                break
            fein = dichte
        print('Atlas: %.1f m2 Fläche, %.0f Punkte je Meter, Füllung %.0f %%' % (fl, dichte, uvf * 100))
        # --- Backen ---
        neu = lambda name, n: bpy.data.images.new(name, n, n, alpha=True, float_buffer=True)
        bilder = {}
        for name, art, proben, kw in (('c', 'DIFFUSE', 48, {'pass_filter': {'COLOR'}}), ('r', 'ROUGHNESS', 4, {}), ('n', 'NORMAL', 24, {}), ('ao', 'AO', 128, {}), ('g', 'EMIT', 2, {})):
            img = neu(name, N)
            img.colorspace_settings.name = 'Non-Color'
            img.pixels.foreach_set(np.zeros(N * N * 4, np.float32))   # leer anfangen: neue Bilder sind schwarz mit voller Deckung, dann hält saum() alles für gebacken, und Schwarz mischt sich in jede Kante
            # Blender malt den Rand jedes Teils auch über seine schon fertigen Nachbarn im Atlas: deshalb nur ein Punkt Rand beim Backen, den Rest setzt saum() fort, ohne Fertiges anzurühren
            self._backe(art, img, proben, obs, rand=1, **kw)
            a = pixel(img).copy()
            da = a[:, :, 3] > .5
            if name == 'ao':
                print('  Stirnflächen aufgehellt:', stirnen_aufhellen(a, obs))
            bilder[name] = saum(a, da.astype(np.float32), 10)
            bilder[name][bilder[name][:, :, 3] < .01] = a[da].mean(0)   # Stäbe, die schmaler sind als ein Bildpunkt, trifft das Backen nicht: mittlere Farbe statt Schwarz
            bpy.data.images.remove(img)
        ao = bilder['ao'][:, :, 0]
        farbe = nach_srgb(bilder['c'][:, :, :3] * (.45 + .55 * ao)[:, :, None])
        orm = np.stack([ao, bilder['r'][:, :, 0], bilder['g'][:, :, 0]], 2)
        nrm = bilder['n'][:, :, :3]
        tex = {}
        for kurz, a, q in (('c', farbe, 88), ('n', nrm, 92), ('orm', orm, 90)):
            schreibe(os.path.join(self.aus, '%s_%s.webp' % (self.name, kurz)), a, q)
            schreibe(os.path.join(self.aus, '%s_%s_k.webp' % (self.name, kurz)), halb(a), q)
            tex[kurz] = '%s_%s.webp' % (self.name, kurz)
            tex[kurz + '_k'] = '%s_%s_k.webp' % (self.name, kurz)
        # --- Flache Fernstufe: jedes Teil als ein Viereck, von vorn abgebacken ---
        F = self.flach
        flache = [b for b in self.teile if not b.rolle.startswith(('dach', 'anbau')) or b.meta.get('fern')]   # Anbauten mit fern=1 (Schilder, Markisen) bekommen auch ein flaches Bild
        masse = [(b.hi[0] - b.lo[0], b.hi[1] - b.lo[1]) for b in flache]
        lo_s, hi_s = 4., 400.
        for _ in range(30):  # größte Schärfe suchen, bei der alle Rechtecke in Regalreihen passen
            s = (lo_s + hi_s) / 2
            x = y = zeile = 0
            ok = True
            pl = []
            for w, h in masse:
                pw, ph = int(w * s) + 8, int(h * s) + 8
                if pw > F:
                    ok = False
                    break
                if x + pw > F:
                    x, y, zeile = 0, y + zeile, 0
                pl.append((x + 4, y + 4, pw - 8, ph - 8))
                x += pw
                zeile = max(zeile, ph)
                if y + zeile > F:
                    ok = False
                    break
            if ok:
                lo_s, plan = s, pl
            else:
                hi_s = s
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.new('uv')
        for b, (px, py, pw, ph), i in zip(flache, plan, range(len(flache))):
            b.flach = [px / F, py / F, (px + pw) / F, (py + ph) / F]
            x0, x1, y0, y1 = b.lo[0], b.hi[0], b.lo[1], b.hi[1]
            off = b.ob.location.x
            vs = [bm.verts.new((off + x, 0, y)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            f = bm.faces.new(vs)
            for l, (u, v) in zip(f.loops, ((b.flach[0], b.flach[1]), (b.flach[2], b.flach[1]), (b.flach[2], b.flach[3]), (b.flach[0], b.flach[3]))):
                l[uvl].uv = (u, v)
        me = bpy.data.meshes.new('flach')
        bm.to_mesh(me)
        bm.free()
        fo = bpy.data.objects.new('flach', me)
        sc.collection.objects.link(fo)
        fm = bpy.data.materials.new('flachmat')
        fk = Knoten(fm)
        fk.fertig((.5, .5, .5), .5)
        self.mats['__flach'] = {'mat': fm, 'i': -1, 'tint': None}
        me.materials.append(fm)
        fb = {}
        weit = max(float(b.hi[2]) for b in flache) + .15
        for name, art, proben, rand, kw in (('g', 'EMIT', 2, 0, {}), ('c', 'DIFFUSE', 48, 4, {'pass_filter': {'COLOR'}}), ('r', 'ROUGHNESS', 4, 4, {}), ('n', 'NORMAL', 24, 4, {}), ('ao', 'AO', 96, 4, {})):
            img = neu('f' + name, F)
            img.colorspace_settings.name = 'Non-Color'
            img.pixels.foreach_set(np.zeros(F * F * 4, np.float32))   # leer anfangen: wo kein Strahl trifft, bleibt die Deckung 0
            self._backe(art, img, proben, [b.ob for b in flache], aktiv=fo, rand=rand, cage_extrusion=weit, max_ray_distance=weit + 1.5, **kw)
            fb[name] = pixel(img).copy()
            bpy.data.images.remove(img)
        del self.mats['__flach']
        da = (fb['g'][:, :, 3] > .5).astype(np.float32)
        # Läden und Türen bekommen in der Fernstufe ihre Farbe über eine Maske im Blaukanal: dafür die Akzentmaske von vorn abbacken
        akz = self._maske(flache, fo, F, weit)
        fao = fb['ao'][:, :, 0]
        fc = np.concatenate([saum(nach_srgb(fb['c'][:, :, :3] * (.45 + .55 * fao)[:, :, None]), da), da[:, :, None]], 2)
        form = saum(np.stack([fao, fb['r'][:, :, 0] * (1 - fb['g'][:, :, 0]) + .06 * fb['g'][:, :, 0], akz], 2), da)
        fb['n'][:, :, :3] = saum(fb['n'][:, :, :3], da)
        for kurz, a, q in (('fc', fc, 88), ('fn', fb['n'][:, :, :3], 92), ('form', form, 90)):
            schreibe(os.path.join(self.aus, '%s_%s.webp' % (self.name, kurz)), a, q)
            tex[kurz] = '%s_%s.webp' % (self.name, kurz)
            if kurz != 'fn':   # schwache Geräte zeichnen nur die flache Stufe, ohne Relief: Farbe und Maske in halber Größe
                klein, qk = (maske_halb(a), 100) if kurz == 'form' else (halb(a), q)   # die Farbmaske darf weder gemittelt noch verlustbehaftet gespeichert werden (siehe maske_halb)
                schreibe(os.path.join(self.aus, '%s_%s_k.webp' % (self.name, kurz)), klein, qk)
                tex[kurz + '_k'] = '%s_%s_k.webp' % (self.name, kurz)
        bpy.data.objects.remove(fo)
        # --- GLB und JSON ---
        teile, info = [], []
        for b in self.teile:
            d = self._netz(b)
            teile.append(d)
            e = {'name': b.name, 'rolle': b.rolle, 'kasten': [round(float(v), 3) for v in (*b.lo, *b.hi)], 'dreiecke': len(d['idx']) // 3}
            if hasattr(b, 'flach'):
                e['flach'] = [round(v, 5) for v in b.flach]
            e.update(b.meta)
            info.append(e)
        schreibe_glb(os.path.join(self.aus, self.name + '.glb'), teile)
        js = {'name': self.name, 'fassung': 2, 'punkte_je_meter': round(dichte), 'tex': tex, 'kacheln': self.kacheln, 'regeln': self.regeln, 'teile': info, 'quellen': list(self.quellen.values())}
        json.dump(js, open(os.path.join(self.aus, self.name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('Bausatz %s: %d Teile, %d Dreiecke, %.0f s' % (self.name, len(teile), sum(len(d['idx']) // 3 for d in teile), time.time() - t0))
        for w in waende:
            bpy.data.objects.remove(w)
        self.obs = obs
        if vorschau:
            self.vorschau(vorschau)

    def _maske(self, flache, fo, F, weit):
        """Akzentmaske von vorn: alle Materialien leuchten kurz in ihrer Maskenfarbe"""
        alt = []
        for m in self.mats.values():
            b = m['mat'].node_tree.nodes.get('Principled BSDF')
            if not b:
                continue
            e = b.inputs['Emission Color']
            alt.append((m, e, [l.from_socket for l in e.links], tuple(e.default_value)))
            for l in list(e.links):
                m['mat'].node_tree.links.remove(l)
            e.default_value = (1 if m['tint'] == 'akzent' else .5 if m['tint'] == 'wand' else 0, 0, 0, 1)   # 1 = Akzentfarbe, .5 = Wandfarbe (ab Fassung 2)
        fm = bpy.data.materials.new('flachmat2')
        Knoten(fm).fertig((.5, .5, .5), .5)
        self.mats['__flach'] = {'mat': fm, 'i': -1, 'tint': None}
        fo.data.materials.clear()
        fo.data.materials.append(fm)
        img = bpy.data.images.new('fm', F, F, alpha=True, float_buffer=True)
        img.colorspace_settings.name = 'Non-Color'
        self._backe('EMIT', img, 2, [b.ob for b in flache], aktiv=fo, rand=4, cage_extrusion=weit, max_ray_distance=weit + 1.5)
        a = pixel(img)[:, :, 0].copy()
        bpy.data.images.remove(img)
        del self.mats['__flach']
        for m, e, von, wert in alt:
            e.default_value = wert
            for s in von:
                m['mat'].node_tree.links.new(s, e)
        return a

    def _netz(self, b):
        """Liest ein Teil aus Blender zurück: Punkte, Normalen, UV, Maskenfarbe (Rot = Wandfarbe, Grün = Akzentfarbe)"""
        me = b.ob.data
        me.calc_loop_triangles()
        nl = len(me.loops)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        vi = np.empty(nl, np.int32)
        me.loops.foreach_get('vertex_index', vi)
        nr = np.empty(nl * 3, np.float32)
        me.corner_normals.foreach_get('vector', nr)
        nr = nr.reshape(-1, 3)
        uv = np.empty(nl * 2, np.float32)
        me.uv_layers.active.data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 2)
        tints = [m['tint'] for m in sorted(self.mats.values(), key=lambda m: m['i'])]
        farbe = np.zeros((nl, 4), np.uint8)
        farbe[:, 3] = 255
        for p in me.polygons:
            t = tints[p.material_index]
            farbe[p.loop_start:p.loop_start + p.loop_total, 0] = 255 if t == 'wand' else 0
            farbe[p.loop_start:p.loop_start + p.loop_total, 1] = 255 if t == 'akzent' else 0
        tl = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get('loops', tl)
        zeilen = np.concatenate([vi[tl, None].astype(np.float64), np.round(nr[tl], 3), np.round(uv[tl], 5), farbe[tl, :2].astype(np.float64)], 1)
        _, erst, rueck = np.unique(zeilen, axis=0, return_index=True, return_inverse=True)
        l = tl[erst]
        p = co[vi[l]]
        n = nr[l]
        return {'name': b.name, 'pos': np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1).astype(np.float32), 'nor': np.stack([n[:, 0], n[:, 2], -n[:, 1]], 1).astype(np.float32),
                'uv': uv[l].astype(np.float32), 'col': farbe[l], 'idx': rueck.reshape(-1).astype(np.uint32)}

    # ---------- Vorschau in Blender mit den gebackenen Texturen ----------
    def vorschau(self, pfad, reihen=None, wand=(.80, .52, .33), akzent=(.10, .22, .14), feld=None, breite=1400, hoehe=900):
        """Stellt eine Probefassade aus den fertigen Teilen zusammen und rendert sie mit Sonne. reihen: Liste von Geschossen von unten nach oben, je eine Liste von Teilnamen"""
        sc = self.sc
        feld = feld or self.regeln.get('feld', [2.4])[0] if isinstance(self.regeln.get('feld'), list) else (feld or 2.4)
        gh = self.regeln.get('geschoss', 3.1)
        eg = self.regeln.get('erdgeschoss', gh)
        namen = {b.name: b for b in self.teile}
        if not reihen:
            egs = [b.name for b in self.teile if b.rolle.startswith('eg')] or [None]
            ogs = [b.name for b in self.teile if b.rolle.startswith('og')] or [None]
            n = max(len(egs), len(ogs), 4)
            reihen = [[egs[i % len(egs)] for i in range(n)], [ogs[i % len(ogs)] for i in range(n)], [ogs[(i + 1) % len(ogs)] for i in range(n)]]
        mat = bpy.data.materials.new('vorschau')
        k = Knoten(mat)
        uvn = k.n('ShaderNodeUVMap')

        def tex(datei, daten):
            t = k.n('ShaderNodeTexImage')
            t.image = bpy.data.images.load(os.path.join(self.aus, datei))
            if daten:
                t.image.colorspace_settings.name = 'Non-Color'
            k.t.links.new(uvn.outputs[0], t.inputs[0])
            return t.outputs[0]
        orm = k.n('ShaderNodeSeparateColor')
        k.setze(orm.inputs[0], tex('%s_orm.webp' % self.name, True))
        at = k.n('ShaderNodeAttribute', attribute_name='maske')
        ms = k.n('ShaderNodeSeparateColor')
        k.setze(ms.inputs[0], at.outputs['Color'])
        c = k.farbmal(tex('%s_c.webp' % self.name, False), k.mix(ms.outputs[1], k.mix(ms.outputs[0], (1, 1, 1), wand), akzent))
        nm = k.n('ShaderNodeNormalMap')
        k.setze(nm.inputs['Color'], tex('%s_n.webp' % self.name, True))
        k.setze(k.bsdf.inputs['Base Color'], c)
        k.setze(k.bsdf.inputs['Roughness'], orm.outputs[1])
        k.setze(k.bsdf.inputs['Metallic'], k.mal(orm.outputs[2], .0))
        k.setze(k.bsdf.inputs['Specular IOR Level'], k.spanne(orm.outputs[2], 0, 1, .5, 1.))
        k.setze(k.bsdf.inputs['Normal'], nm.outputs[0])
        tints = [m['tint'] for m in sorted(self.mats.values(), key=lambda m: m['i'])]
        putz = bpy.data.materials.new('vorschauwand')
        putz.use_nodes = True
        putz.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*wand, 1)
        putz.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9
        for o in list(sc.collection.objects):
            o.hide_render = True
        y = 0.
        for g, reihe in enumerate(reihen):
            h = eg if g == 0 else gh
            for i, name in enumerate(reihe):
                x = i * feld
                b = namen.get(name)
                loch = None
                if b:
                    sitz = b.meta.get('sitz', 0)
                    o = bpy.data.objects.new('v_' + name, b.ob.data.copy())
                    me = o.data
                    me.materials.clear()
                    me.materials.append(mat)
                    ca = me.color_attributes.new('maske', 'BYTE_COLOR', 'CORNER')
                    roh = b.ob.data
                    for p in roh.polygons:
                        t = tints[p.material_index]
                        for li in range(p.loop_start, p.loop_start + p.loop_total):
                            ca.data[li].color = (1 if t == 'wand' else 0, 1 if t == 'akzent' else 0, 0, 1)
                    for p in me.polygons:
                        p.material_index = 0
                    o.location = (x + feld / 2, 0, y + sitz)
                    sc.collection.objects.link(o)
                    if b.meta.get('loch'):
                        loch = [(px + feld / 2, py + sitz) for px, py in b.meta['loch']]
                # Wandfeld mit Loch
                bm = bmesh.new()
                vs = [bm.verts.new((x + a, 0, y + c2)) for a, c2 in ((0, 0), (feld, 0), (feld, h), (0, h))]
                if loch:
                    ls = [bm.verts.new((x + px, 0, y + py)) for px, py in loch]
                    for j in range(4):
                        bm.edges.new((vs[j], vs[(j + 1) % 4]))
                    for j in range(len(ls)):
                        bm.edges.new((ls[j], ls[(j + 1) % len(ls)]))
                    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=bm.edges[:])
                    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v in ls for v in f.verts)], context='FACES_ONLY')
                else:
                    bm.faces.new(vs)
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
                wm = bpy.data.meshes.new('vw')
                bm.to_mesh(wm)
                bm.free()
                wm.materials.append(putz)
                wo = bpy.data.objects.new('vw', wm)
                sc.collection.objects.link(wo)
            y += h
        B = len(reihen[0]) * feld
        for name, b in namen.items():
            if b.rolle in ('sims', 'sockel', 'band'):
                me = b.ob.data.copy()
                me.materials.clear()
                me.materials.append(mat)
                for p in me.polygons:
                    p.material_index = 0
                # wie auf der Seite: Stücke aneinanderreihen und nur so weit dehnen, dass es aufgeht
                w = float(b.meta.get('breite', b.hi[0] - b.lo[0]))
                anz = max(1, round(B / w))
                for i in range(anz):
                    o = bpy.data.objects.new('v_' + name, me)
                    o.scale = (B / (anz * w), 1, 1)
                    o.location = (i * B / anz, 0, y if b.rolle == 'sims' else (eg if b.rolle == 'band' else 0))
                    sc.collection.objects.link(o)
        # Boden, Sonne, Himmel, Kamera
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in ((-20, 0, 0), (B + 20, 0, 0), (B + 20, -40, 0), (-20, -40, 0))][::-1])
        gm = bpy.data.meshes.new('boden')
        bm.to_mesh(gm)
        bm.free()
        go = bpy.data.objects.new('boden', gm)
        gmat = bpy.data.materials.new('bodenmat')
        gmat.use_nodes = True
        gmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.35, .33, .30, 1)
        gm.materials.append(gmat)
        sc.collection.objects.link(go)
        w = sc.world
        w.use_nodes = True
        nt = w.node_tree
        sky = nt.nodes.new('ShaderNodeTexSky')
        sky.sky_type = 'NISHITA'
        sky.sun_elevation = R(42)
        sky.sun_rotation = R(215)
        sky.sun_intensity = .35
        nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0])
        nt.nodes['Background'].inputs[1].default_value = .22
        cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera'))
        cam.data.lens = 24
        cam.location = (B * .5 - B * .22, -max(8., B * .7, y * 1.05), 1.7)
        ziel = (B * .5, 0, y * .46)
        d = np.array(ziel) - np.array(cam.location)
        cam.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi / 2)
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.render.resolution_x, sc.render.resolution_y = breite, hoehe
        sc.cycles.samples = 64
        sc.cycles.use_denoising = True
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.exposure = -1.1
        sc.render.filepath = pfad
        sc.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True)
        print('Vorschau:', pfad)


def schreibe_glb(pfad, teile):
    """Schreibt die Teile als GLB: nur Geometrie (Punkte, Normalen, UV mit Ursprung unten links, Maskenfarbe). Die Texturen hängt die Seite über den Dateinamen an."""
    daten, sichten, zugriffe, netze, knoten = bytearray(), [], [], [], []

    def lege(a, typ, art, ziel=None, norm=False, grenzen=False):
        while len(daten) % 4:
            daten.append(0)
        roh = a.tobytes()
        v = {'buffer': 0, 'byteOffset': len(daten), 'byteLength': len(roh)}
        if ziel:
            v['target'] = ziel
        sichten.append(v)
        daten.extend(roh)
        z = {'bufferView': len(sichten) - 1, 'componentType': typ, 'count': int(a.shape[0]), 'type': art}
        if norm:
            z['normalized'] = True
        if grenzen:
            z['min'], z['max'] = [float(x) for x in a.min(0)], [float(x) for x in a.max(0)]
        zugriffe.append(z)
        return len(zugriffe) - 1
    for t in teile:
        klein = len(t['pos']) < 65536
        att = {'POSITION': lege(t['pos'], 5126, 'VEC3', 34962, grenzen=True), 'NORMAL': lege(t['nor'], 5126, 'VEC3', 34962), 'TEXCOORD_0': lege(t['uv'], 5126, 'VEC2', 34962), 'COLOR_0': lege(t['col'], 5121, 'VEC4', 34962, norm=True)}
        idx = lege(t['idx'].astype(np.uint16 if klein else np.uint32), 5123 if klein else 5125, 'SCALAR', 34963)
        netze.append({'name': t['name'], 'primitives': [{'attributes': att, 'indices': idx}]})
        knoten.append({'name': t['name'], 'mesh': len(netze) - 1})
    while len(daten) % 4:
        daten.append(0)
    js = json.dumps({'asset': {'version': '2.0', 'generator': 'rampe.py'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(knoten)))}], 'nodes': knoten, 'meshes': netze,
                     'accessors': zugriffe, 'bufferViews': sichten, 'buffers': [{'byteLength': len(daten)}]}, separators=(',', ':')).encode('utf-8')
    js += b' ' * (-len(js) % 4)
    with open(pfad, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(daten)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A))
        f.write(js)
        f.write(struct.pack('<II', len(daten), 0x004E4942))
        f.write(daten)
