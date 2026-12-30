# Bauhilfen für die Straßenmöbel (moebel.py): Körper aus Stäben, Quadern und Drehteilen, jedes Material mit Fototextur, Rauheit, Metall und der Angabe, ob das Stück im Spiel eine eigene Farbe bekommt.
# Maße in Metern, z oben, vorn ist -y (auf der Seite wird daraus +z). Mehrfach gleiche Teile (Räder, Stuhlbeine, Latten) teilen sich ihren Platz im Bild: `kopie`.
import bpy, bmesh, os, json, math, sys
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_lib as L

PI = math.pi
R = lambda grad, achse: Matrix.Rotation(math.radians(grad), 4, achse)
T = lambda x, y, z: Matrix.Translation((x, y, z))
lerp = lambda a, b, t: a + (b - a) * t

# Name: (Textur oder None, Breite einer Kachel in m, Tönung, Textur 90 Grad gedreht, Rauheit, Metall, Farbe des Stücks 0 bis 1)
MATS = {
    'guss': ('Paint001', .7, (.9, .9, .9), False, .52, .0, 1), 'gussfest': ('Paint001', .7, (.075, .08, .08), False, .5, .0, 0), 'zink': ('Metal061C', .6, (.78, .8, .82), False, .45, .75, 0), 'stahl': (None, 1, (.62, .63, .64), False, .3, .9, 0), 'eisen': ('Metal046B', .6, (.6, .6, .6), False, .6, .6, 0),
    'lack': (None, 1, (.86, .86, .86), False, .27, .1, 1), 'bootslack': (None, 1, (.88, .88, .86), False, .36, .1, 1), 'lackmatt': ('PaintedMetal012', 1.2, (.95, .95, .95), False, .55, .0, 1), 'schwarz': (None, 1, (.022, .022, .024), False, .6, 0, 0), 'gummi': (None, 1, (.03, .03, .031), False, .85, 0, 0), 'plastik': (None, 1, (.12, .125, .13), False, .6, 0, 0), 'grau': (None, 1, (.42, .43, .43), False, .6, 0, 0),
    'lampion': (None, 1, (.86, .86, .86), False, .62, 0, 1), 'gold': (None, 1, (.56, .36, .075), False, .35, .5, 0),
    'milch': (None, 1, (.86, .85, .8), False, .25, 0, 0), 'glas': (None, 1, (.3, .38, .38), False, .08, 0, 0), 'papier': (None, 1, (.9, .86, .74), False, .8, 0, 0), 'weiss': (None, 1, (.85, .85, .84), False, .4, 0, 0), 'porzellan': (None, 1, (.72, .73, .72), False, .2, 0, 0),
    'latte': ('Wood051', .8, (1.25, 1.12, .98), False, .7, 0, 0), 'lattefarbe': ('PaintedWood009C', .9, (.95, .95, .95), False, .55, 0, 1), 'holz': ('rough_wood', .9, (.8, .72, .62), True, .85, 0, 0), 'mastholz': ('rough_wood', .7, (.62, .53, .45), False, .9, 0, 0), 'sperrholz': ('hinoki_planks', 1.2, (.3, .17, .1), False, .55, 0, 0), 'eiche': ('rough_wood', .8, (.55, .5, .44), False, .9, 0, 0), 'zeder': ('hinoki_planks', 1.2, (.5, .36, .24), False, .75, 0, 0), 'brett': ('weathered_planks', 1.6, (1.1, 1, .88), False, .85, 0, 0), 'kiste': ('hinoki_planks', 1.1, (.78, .64, .46), False, .85, 0, 0),
    'ton': ('Clay002', .8, (1.05, .92, .85), False, .85, 0, 0), 'kalk': ('PaintedPlaster017', 1.2, (1, 1, .98), False, .85, 0, 0), 'beton': ('Concrete034', 1.6, (.82, .81, .78), False, .85, 0, 0), 'betonalt': ('Concrete036', 1.5, (.95, .95, .93), False, .9, 0, 0), 'granit': ('Granite002B', .8, (.92, .92, .92), False, .7, 0, 0), 'istrien': ('white_sandstone_blocks_02', 5, (1, .98, .94), False, .8, 0, 0),
    'erde': ('Ground067', .8, (.5, .42, .36), False, .95, 0, 0), 'blatt1': (None, 1, (.13, .22, .055), False, .55, 0, 0), 'blatt2': (None, 1, (.19, .3, .08), False, .55, 0, 0), 'blatt3': (None, 1, (.09, .165, .042), False, .55, 0, 0), 'bluete': (None, 1, (.9, .9, .9), False, .6, 0, 1),
    'tuch': ('Fabric062', .5, (1.15, 1.13, 1.08), False, .9, 0, 1), 'tuchfest': ('Fabric062', .5, (.95, .93, .86), False, .9, 0, 0), 'tuchblau': ('Fabric062', .6, (.075, .2, .52), False, .8, 0, 0), 'geflecht': ('bamboo_wall_02', .5, (.95, .85, .68), False, .8, 0, 0), 'sitz': ('Fabric076', .3, (.95, .95, .95), False, .7, 0, 1), 'stroh': ('thatch_roof_angled', .9, (2.1, 1.75, 1.15), False, .95, 0, 0),
    'orange': (None, 1, (.72, .25, .02), False, .5, 0, 0), 'rot': (None, 1, (.48, .03, .025), False, .4, 0, 0), 'gelb': (None, 1, (.75, .5, .06), False, .5, 0, 0), 'gruen': (None, 1, (.16, .3, .05), False, .5, 0, 0), 'wasser': (None, 1, (.03, .045, .045), False, .05, 0, 0), 'algen': ('rough_wood', .8, (.16, .19, .09), False, .8, 0, 0), 'licht': (None, 1, (.9, .9, .88), False, .15, 0, 0), 'plan': (None, 1, (.8, .8, .78), False, .5, 0, 0),
}
QUELLEN = {}; TEX = ''; BILDER = {}; BILDORDNER = ''; OHNE_FARBE = {'guss', 'gussfest', 'zink', 'eisen'}   # Textur nur als Helligkeit

def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    if name in BILDER:   # Bild über die UV des Stücks statt von außen aufgelegt
        datei, rau, metall, maske, kachel = BILDER[name]; m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rau; b.inputs['Emission Color'].default_value = (maske, rau, metall, 1); b.inputs['Emission Strength'].default_value = 1; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(BILDORDNER, datei), check_existing=True); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'rb'; nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color']); return m
    tex, wide, tint, turn, rau, metall, maske = MATS[name]; m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rau; b.inputs['Emission Color'].default_value = (maske, rau, metall, 1); b.inputs['Emission Strength'].default_value = 1
    if not tex: b.inputs['Base Color'].default_value = (*tint, 1); return m
    p = os.path.join(TEX, tex); meta = json.load(open(os.path.join(p, 'meta.json'), encoding='utf-8')); QUELLEN[tex] = dict(quelle=meta.get('quelle', ''), lizenz=meta.get('lizenz', 'CC0 1.0'))
    img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(os.path.join(p, 'color.jpg'), check_existing=True); img.projection = 'BOX'; img.projection_blend = .2
    co = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / wide,) * 3
    if turn: mp.inputs['Rotation'].default_value = (0, PI / 2, 0)
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1; mix.inputs[2].default_value = (*tint, 1)
    nt.links.new(co.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], img.inputs['Vector']); bw = nt.nodes.new('ShaderNodeHueSaturation'); bw.inputs['Saturation'].default_value = 0 if name in OHNE_FARBE else 1; bw.inputs['Value'].default_value = 2.2 if name in ('guss', 'gussfest') else 1; nt.links.new(img.outputs['Color'], bw.inputs['Color']); nt.links.new(bw.outputs['Color'], mix.inputs[1]); nt.links.new(mix.outputs['Color'], b.inputs['Base Color']); return m

class Stueck:
    """Ein Möbel. fein: nahe Fassung, sonst die einfache für weite Entfernung"""
    def __init__(self, name, fein=True): self.name, self.fein = name, fein; self.bm = bmesh.new(); self.mats = []; self.orig = self.bm.faces.layers.int.new('orig'); self.glatt = True
    def mi(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)
    def zahl(self): return len(self.bm.faces)
    def uv(self): return self.bm.loops.layers.uv.get('rb') or self.bm.loops.layers.uv.new('rb')
    def bild(self, pts, m, uv=((0, 0), (1, 0), (1, 1), (0, 1)), want=None, fest=None):
        """Fläche mit einem Bild darauf (Schild, Markise): Ecken und ihre Stelle im Bild, unten links zuerst. fest: Feld im Bild des Stücks (0 bis 1), damit die Schrift scharf bleibt"""
        u = self.uv(); e = self.bm.loops.layers.uv.get('fest') or self.bm.loops.layers.uv.new('fest') if fest else None; f = self.bm.faces.new([self.bm.verts.new(p) for p in pts]); f.material_index = self.mi(m)
        for l, q in zip(f.loops, uv): l[u].uv = q
        if fest:
            for l, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[e].uv = (lerp(fest[0], fest[2], q[0]), lerp(fest[1], fest[3], q[1]))
        if want is not None:
            f.normal_update()
            if f.normal.dot(Vector(want)) < 0: f.normal_flip()
        return f
    def face(self, pts, m, want=None):
        try: f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        except ValueError: return None
        f.material_index = self.mi(m)
        if want is not None:
            f.normal_update()
            if f.normal.dot(Vector(want)) < 0: f.normal_flip()
        return f
    def _netz(self, V, F, m):
        """Zusammenhängendes Netz: Punkte und Flächen mit Nummern"""
        v = [self.bm.verts.new(p) for p in V]; i = self.mi(m) if isinstance(m, str) else None
        for k, q in enumerate(F):
            try: f = self.bm.faces.new([v[a] for a in q])
            except ValueError: continue
            f.material_index = i if i is not None else self.mi(m[k])
    def box(self, x0, x1, y0, y1, z0, z1, m, M=None, fase=0, ohne=''):
        """Quader. fase: gebrochene Kanten, ohne: weggelassene Seiten (u unten, o oben, h hinten, v vorn, l, r)"""
        if fase and self.fein:
            f = min(fase, (x1 - x0) * .3, (y1 - y0) * .3, (z1 - z0) * .3); V = []; ix = {}
            for a, x in enumerate((x0, x1)):
                for b, y in enumerate((y0, y1)):
                    for c, z in enumerate((z0, z1)):
                        s = (1 - 2 * a, 1 - 2 * b, 1 - 2 * c); ix[a, b, c, 0] = len(V); V.append((x, y + s[1] * f, z + s[2] * f)); ix[a, b, c, 1] = len(V); V.append((x + s[0] * f, y, z + s[2] * f)); ix[a, b, c, 2] = len(V); V.append((x + s[0] * f, y + s[1] * f, z))
            F = []; ac = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
            for a in (0, 1): F.append([ix[a, 0, 0, 0], ix[a, 1, 0, 0], ix[a, 1, 1, 0], ix[a, 0, 1, 0]]); F.append([ix[0, a, 0, 1], ix[1, a, 0, 1], ix[1, a, 1, 1], ix[0, a, 1, 1]]); F.append([ix[0, 0, a, 2], ix[1, 0, a, 2], ix[1, 1, a, 2], ix[0, 1, a, 2]])
            for a in (0, 1):
                for b in (0, 1): F.append([ix[a, b, 0, 0], ix[a, b, 1, 0], ix[a, b, 1, 1], ix[a, b, 0, 1]]); F.append([ix[a, 0, b, 0], ix[a, 1, b, 0], ix[a, 1, b, 2], ix[a, 0, b, 2]]); F.append([ix[0, a, b, 1], ix[1, a, b, 1], ix[1, a, b, 2], ix[0, a, b, 2]])
            for a in (0, 1):
                for b in (0, 1):
                    for c in (0, 1): F.append([ix[a, b, c, 0], ix[a, b, c, 1], ix[a, b, c, 2]])
            P = [Vector(p) for p in V]; G = []
            for q in F: n = (P[q[1]] - P[q[0]]).cross(P[q[2]] - P[q[0]]); mid = sum((P[i] for i in q), Vector()) / len(q); G.append(q if n.dot(mid - ac) > 0 else q[::-1])
            if ohne: G = [q for q in G if not (len(q) == 4 and any(all(abs(P[i][ax] - val) < 1e-7 for i in q) for key, ax, val in (('u', 2, z0), ('o', 2, z1), ('v', 1, y0), ('h', 1, y1), ('l', 0, x0), ('r', 0, x1)) if key in ohne))]
            self._netz([M @ p if M else p for p in P], G, m); return
        c = [Vector((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]; c = [M @ p for p in c] if M else c
        for key, q in (('u', (0, 2, 3, 1)), ('o', (4, 5, 7, 6)), ('v', (0, 1, 5, 4)), ('h', (2, 6, 7, 3)), ('l', (0, 4, 6, 2)), ('r', (1, 3, 7, 5))):
            if key not in ohne: self.face([c[i] for i in q], m)
    def dreh(self, profil, m, seg=16, M=None, zu=(True, True), eckig=False, dreh=0):
        """Drehkörper um z. profil: (Radius, Höhe) von unten nach oben. eckig: harte Kanten zwischen den Seiten"""
        if not self.fein: seg = max(3 if max(p[0] for p in profil) < .12 else 5, seg // 3)
        V = []; F = []; n = len(profil)
        for r, z in profil:
            for k in range(seg): a = 2 * PI * (k + dreh) / seg; V.append(Vector((r * math.cos(a), r * math.sin(a), z)))
        for i in range(n - 1):
            for k in range(seg): j = (k + 1) % seg; F.append([i * seg + k, i * seg + j, (i + 1) * seg + j, (i + 1) * seg + k])
        if zu[0] and profil[0][0] > 1e-4: F.append([k for k in range(seg)][::-1])
        if zu[1] and profil[-1][0] > 1e-4: F.append([(n - 1) * seg + k for k in range(seg)])
        if M: V = [M @ p for p in V]
        if isinstance(m, list): m = [m[min(i, len(m) - 1)] for i in range(n - 1) for _ in range(seg)] + [m[0]] * bool(zu[0] and profil[0][0] > 1e-4) + [m[-1]] * bool(zu[1] and profil[-1][0] > 1e-4)
        self._netz(V, F, m)
    def stab(self, a, b, r0, r1, m, seg=8, zu=(True, True), M=None):
        a = Vector(a); b = Vector(b); d = b - a; Q = T(*a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); self.dreh([(r0, 0), (r1, d.length)], m, seg, M @ Q if M else Q, zu)
    def rohr(self, P, r, m, seg=8, M=None, zu=(True, True), rund=0, geschlossen=False):
        """Rohr entlang der Punkte P. r: Zahl oder Liste. rund: so viele Zwischenpunkte je Stück (weiche Kurve)"""
        P = [Vector(p) for p in P]; rr = r if isinstance(r, (list, tuple)) else [r] * len(P)
        if rund and self.fein:
            Q, q = [], []
            for i in range(len(P) - 1):
                p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
                for k in range(rund): t = k / rund; Q.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)); q.append(lerp(rr[i], rr[i + 1], t))
            P, rr = Q + [P[-1]], q + [rr[-1]]
        if not self.fein: seg = 3
        n = len(P); V = []; F = []; u = None
        for i, p in enumerate(P):
            d = ((P[(i + 1) % n] - P[i - 1]) if geschlossen else (P[min(n - 1, i + 1)] - P[max(0, i - 1)])).normalized(); u = (u - d * u.dot(d)).normalized() if u is not None and (u - d * u.dot(d)).length > .05 else d.orthogonal().normalized(); w = d.cross(u)
            for k in range(seg): a = 2 * PI * k / seg; V.append(p + (u * math.cos(a) + w * math.sin(a)) * rr[i])
        for i in range(n if geschlossen else n - 1):
            for k in range(seg): j = (k + 1) % seg; e = (i + 1) % n; F.append([i * seg + k, i * seg + j, e * seg + j, e * seg + k])
        if not geschlossen:
            if zu[0]: F.append(list(range(seg))[::-1])
            if zu[1]: F.append([(n - 1) * seg + k for k in range(seg)])
        self._netz([M @ p for p in V] if M else V, F, m)
    def ring(self, c, achse, R0, r, m, seg=24, seg2=6, M=None):
        """Reifen: Ring mit Radius R0 um die Achse"""
        if not self.fein: seg, seg2 = 10, 3
        Q = T(*c) @ Vector(achse).to_track_quat('Z', 'Y').to_matrix().to_4x4(); V = []; F = []; ry = r[1] if isinstance(r, tuple) else r; r = r[0] if isinstance(r, tuple) else r
        for i in range(seg):
            a = 2 * PI * i / seg
            for k in range(seg2): b = 2 * PI * k / seg2; q = R0 + r * math.cos(b); V.append(Q @ Vector((q * math.cos(a), q * math.sin(a), ry * math.sin(b))))
        for i in range(seg):
            for k in range(seg2): j, e = (i + 1) % seg, (k + 1) % seg2; F.append([i * seg2 + k, j * seg2 + k, j * seg2 + e, i * seg2 + e])
        self._netz([M @ p for p in V] if M else V, F, m)
    def schlauch(self, S, m, seg=14, M=None, p=2.4, zu=(True, True)):
        """Weicher Körper aus Querschnitten: S = Liste (Mitte x, y, z, halbe Breite x, halbe Höhe z), Schnittebene quer zu y. p: 2 rund, größer kantiger"""
        if not self.fein: seg = 6
        V = []; F = []; n = len(S)
        for x, y, z, a, b in S:
            for k in range(seg): t = 2 * PI * (k + .5) / seg; c, s = math.cos(t), math.sin(t); V.append(Vector((x + a * math.copysign(abs(c) ** (2 / p), c), y, z + b * math.copysign(abs(s) ** (2 / p), s))))
        for i in range(n - 1):
            for k in range(seg): j = (k + 1) % seg; F.append([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j])
        if zu[0]: F.append(list(range(seg)))
        if zu[1]: F.append([(n - 1) * seg + k for k in range(seg)][::-1])
        i0 = len(self.bm.faces); self._netz([M @ q for q in V] if M else V, F, m); self.bm.faces.ensure_lookup_table(); bmesh.ops.recalc_face_normals(self.bm, faces=[self.bm.faces[i] for i in range(i0, len(self.bm.faces))])
    def platte(self, umriss, dicke, m, M=None):
        """Flaches Teil: Umriss in x, z, Dicke in y"""
        n = len(umriss); A = [Vector((x, -dicke / 2, z)) for x, z in umriss]; B = [Vector((x, dicke / 2, z)) for x, z in umriss]; fl = sum(umriss[i][0] * umriss[(i + 1) % n][1] - umriss[(i + 1) % n][0] * umriss[i][1] for i in range(n)); f = [list(range(n)), [n + i for i in range(n)][::-1]] + [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)]
        if fl < 0: f = [q[::-1] for q in f]
        self._netz([M @ p for p in A + B] if M else A + B, f, m)
    def kopie(self, von, *Ms, bis=None):
        """Wiederholt alle Flächen ab Nummer `von` mit jeder Matrix. Die Wiederholungen teilen sich im Bild den Platz des ersten"""
        self.bm.faces.index_update(); self.bm.faces.ensure_lookup_table(); F = [self.bm.faces[i] for i in range(von, bis or len(self.bm.faces))]; o = self.orig
        for M in Ms:
            dreh = M.determinant() < 0; neu = {}
            for f in F:
                vs = [neu.get(v) or neu.setdefault(v, self.bm.verts.new(M @ v.co)) for v in f.verts]; g = self.bm.faces.new(vs[::-1] if dreh else vs); g.material_index = f.material_index; g[o] = f[o] if f[o] else f.index + 1 if not dreh else -(f.index + 1)
            self.bm.faces.index_update()
    def blaetter(self, c, radius, n, groesse, saat=1, mats=('blatt1', 'blatt2', 'blatt3'), flach=1, innen=.55, spitz=.42):
        """Laub: gefaltete Blätter, die von der Mitte weg zeigen, von beiden Seiten zu sehen"""
        rng = np.random.default_rng(saat); c = Vector(c); n = n if self.fein else max(6, n // 9); g0 = groesse if self.fein else groesse * 2.6
        for i in range(n):
            z = 1 - 2 * (i + .5) / n; a = i * 2.39996 + rng.random() * .6; q = math.sqrt(1 - z * z); d = Vector((q * math.cos(a), q * math.sin(a), z * flach)); p = c + d * radius * (innen + (1 - innen) * rng.random() ** .5); d = (d + Vector(rng.normal(0, .38, 3)) + Vector((0, 0, .25))).normalized(); s = d.cross(Vector((0, 0, 1)) + Vector(rng.normal(0, .3, 3))).normalized(); up = s.cross(d); g = g0 * (.7 + .6 * rng.random()); m = mats[int(rng.random() * len(mats))]
            A, B, C, D = p, p + d * g * .45 + s * g * spitz * .5 + up * g * .06, p + d * g - up * g * .12, p + d * g * .45 - s * g * spitz * .5 + up * g * .06
            if spitz > .6 and self.fein:   # rundes Blatt
                w = g * spitz * .5; Q = [p + d * g * t + s * w * k + up * g * u for t, k, u in ((0, 0, 0), (.22, .75, .05), (.62, .95, .07), (1, 0, -.08), (.62, -.95, .07), (.22, -.75, .05))]
                for q in ([Q[0], Q[1], Q[2], Q[3]], [Q[0], Q[3], Q[4], Q[5]]): self.face(q, m); self.face(q[::-1], m)
            else:
                for q in ([A, B, C], [A, C, D], [A, C, B], [A, D, C]): self.face(q, m)
    def fertig(self):
        bm = self.bm; bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); me = bpy.data.meshes.new(self.name); bm.normal_update(); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(ob)
        for m in self.mats: me.materials.append(material(m))
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(62)); return ob

# ---------- Backen ----------
def ziel(ob, img):
    for m in ob.data.materials: nt = m.node_tree; n = nt.nodes.get('ziel') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'ziel'; n.image = img; nt.nodes.active = n
def nur(ob): bpy.ops.object.select_all(action='DESELECT'); ob.hide_set(False); ob.select_set(True); bpy.context.view_layer.objects.active = ob
def backe(ob, art, w, h, ss=2):
    """Backt Farbe (DIFFUSE), Werte (EMIT) oder Schatten (AO) in ein Bild h × w × 3, Zeile 0 oben"""
    img = bpy.data.images.new('b', w * ss, h * ss, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; img.generated_color = (0, 0, 0, 0); ziel(ob, img); nur(ob)
    if art == 'DIFFUSE': bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=8 * ss // 2, use_clear=True)
    else: bpy.ops.object.bake(type=art, margin=8 * ss // 2, use_clear=True)
    a = np.empty(w * h * ss * ss * 4, np.float32); img.pixels.foreach_get(a); bpy.data.images.remove(img); a = a.reshape(h * ss, w * ss, 4)[::-1]; a = a.reshape(h, ss, w, ss, 4).mean((1, 3)); return a[..., :3]
def entfalte(ob, w, h, rand=.006):
    """UV-Inseln nur für die Erstlinge, Kopien liegen beim Backen außerhalb und bekommen danach deren Platz"""
    me = ob.data; me.uv_layers.new(name='UVMap'); me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True; at = me.attributes.get('orig'); o = np.zeros(len(me.polygons), np.int32); at.data.foreach_get('value', o); nur(ob); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    fe = me.uv_layers.get('fest'); ist = np.zeros(len(me.polygons), bool); fu = None
    if fe: fu = np.empty(len(me.loops) * 2, np.float32); fe.data.foreach_get('uv', fu); fu = fu.reshape(-1, 2); ist = np.array([fu[p.loop_start:p.loop_start + p.loop_total].any() for p in me.polygons])
    me.polygons.foreach_set('select', (o == 0) & ~ist); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=rand, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=rand, rotate=True, shape_method='CONVEX'); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); frei = o != 0
    for i, p in enumerate(me.polygons):
        if frei[i]: uv[p.loop_start:p.loop_start + p.loop_total] = -5
        elif fe: a = slice(p.loop_start, p.loop_start + p.loop_total); uv[a] = fu[a] * .998 + .001 if ist[i] else uv[a] * (1, float(fu[fu[:, 1] > 0, 1].min()) - .02)
    me.uv_layers.active.data.foreach_set('uv', uv.ravel()); me.update(); return o
def uebertrage(ob, o):
    """Kopien bekommen die UV ihres Erstlings"""
    me = ob.data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    for i, p in enumerate(me.polygons):
        if o[i]: q = me.polygons[abs(int(o[i])) - 1]; a = uv[q.loop_start:q.loop_start + q.loop_total]; uv[p.loop_start:p.loop_start + p.loop_total] = a[::-1] if o[i] < 0 else a
    me.uv_layers.active.data.foreach_set('uv', uv.ravel()); me.update()

# ---------- Packen: eigenes knappes Format ----------
def netzdaten(ob):
    """Dreiecke als Punkte (Ort, Normale, UV), gleiche zusammengelegt"""
    me = ob.data; me.calc_loop_triangles(); n = len(me.loop_triangles); li = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', li); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
    no = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    P = co[vi[li]][:, [0, 2, 1]] * (1, 1, -1); N = no[li][:, [0, 2, 1]] * (1, 1, -1); return P, N, uv[li]
