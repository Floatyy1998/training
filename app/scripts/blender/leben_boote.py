# Boote für die 3D-Welt: venezianische Gondel (mit Ruder), Ruderboot, Motorboot, liegendes Segelboot, japanischer Flachkahn (mit Stange).
# Jedes Boot ist ein Netz von 1 bis 4 Tausend Dreiecken. Farbe und Eckenschatten werden aus echten Materialien (Holz, Lack, Metall, Stoff) in ein gemeinsames Bild gebacken.
# Ergebnis: boote.glb (nur Netze, Bug zeigt nach +z, Wasserlinie auf Höhe 0), boote.webp (2048), boote.h.webp (1024), boote.json (Maße, Plätze der Menschen, Quellen).
# Aufruf: blender -b --factory-startup -P leben_boote.py -- <Ordner der Texturen (lib/tex)> <Zielordner> [Größe einer Zelle = 1024] [Strahlen = 48] [Ordner für Vorschaubilder]
# Mit BOOTE=vaporetto in der Umgebung entsteht nur das Linienschiff von Venedig in eigenen Dateien (vaporetto.glb, .webp, .h.webp, .json): 24 m lang, wird nur dort geladen.
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_lib as L

TEX, OUT = L.args()[:2]; CELL = int(L.args()[2]) if len(L.args()) > 2 else 1024; RAYS = int(L.args()[3]) if len(L.args()) > 3 else 48
NUR = os.environ.get('BOOTE', ''); NAME = NUR or 'boote'
L.reset(); sc = bpy.context.scene

# ---------- Materialien: Fotos aus der Sammlung, von allen Seiten aufgelegt, mit einer Farbe getönt ----------
# Name: (Textur oder None, Breite einer Kachel in m, Tönung, 90 Grad gedreht)
MATS = {
    'lack': (None, 1, (.014, .014, .017), False), 'lackrot': ('Paint001', 1.2, (.55, .08, .06), False),
    'nuss': ('Wood051', .8, (.75, .62, .5), False), 'planke': ('hinoki_planks', 1.6, (.6, .42, .27), False), 'teak': ('hinoki_planks', .9, (.72, .52, .34), True),
    'hinoki': ('hinoki_planks', 1.89, (.92, .84, .7), False), 'hinoki_alt': ('weathered_planks', 2, (1.05, .95, .8), True),
    'weiss': ('PaintedWood009C', 1, (.95, .95, .93), False), 'klinker': ('brown_planks_05', 1, (1.25, 1.27, 1.25), False), 'gruen': ('PaintedWood009C', 1, (.12, .3, .2), False), 'blau': ('PaintedWood009C', 1, (.1, .17, .33), False),
    'rumpf': (None, 1, (.86, .87, .86), False), 'unterwasser': (None, 1, (.32, .08, .07), False), 'streifen': (None, 1, (.08, .13, .3), False), 'glas': (None, 1, (.05, .07, .09), False), 'gummi': (None, 1, (.03, .03, .03), False),
    'stahl': ('Metal061C', 1, (.95, .97, 1), False), 'eisen': ('Metal046B', 1, (1, 1, 1), False), 'messing': ('Metal048C', 1, (1, .9, .6), False), 'motor': (None, 1, (.1, .11, .12), False),
    'creme': (None, 1, (.8, .74, .57), False), 'dachweiss': (None, 1, (.74, .75, .72), False), 'schwarz': (None, 1, (.03, .03, .032), False), 'boden': (None, 1, (.2, .21, .21), False), 'gelb': (None, 1, (.75, .42, .04), False), 'orange': (None, 1, (.75, .17, .03), False), 'sitzblau': (None, 1, (.03, .11, .34), False),
    'kissen': ('Fabric062', .4, (.6, .07, .07), False), 'teppich': ('Fabric062', .4, (.42, .05, .06), False), 'kissen_blau': ('Fabric062', .4, (.12, .16, .36), False), 'segel': ('Fabric062', .4, (.14, .2, .42), False), 'tuch': ('Fabric062', .4, (.9, .88, .82), False),
}
QUELLEN = {}
def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    tex, wide, tint, turn = MATS[name]; m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .7
    if not tex: b.inputs['Base Color'].default_value = (*tint, 1); return m
    meta = json.load(open(os.path.join(TEX, tex, 'meta.json'), encoding='utf-8')); QUELLEN[tex] = dict(quelle=meta.get('quelle', ''), lizenz=meta.get('lizenz', 'CC0 1.0'))
    img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(os.path.join(TEX, tex, 'color.jpg'), check_existing=True); img.projection = 'BOX'; img.projection_blend = .2
    co = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / wide,) * 3
    if turn: mp.inputs['Rotation'].default_value = (0, 0, math.pi / 2)
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1; mix.inputs[2].default_value = (*tint, 1)
    nt.links.new(co.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], img.inputs['Vector']); nt.links.new(img.outputs['Color'], mix.inputs[1]); nt.links.new(mix.outputs['Color'], b.inputs['Base Color']); return m

# ---------- Bauen: ein Boot ist ein bmesh, jede Fläche trägt ein Material ----------
class Boot:
    def __init__(self, name, bevel=.009): self.name = name; self.bm = bmesh.new(); self.mats = []; self.bevel = bevel
    def mi(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)
    def face(self, pts, m, want=None):
        """Fläche aus Punkten. want: in diese Richtung soll sie schauen (sonst gilt die Reihenfolge der Punkte)"""
        try: f = self.bm.faces.new([self.bm.verts.new(p) for p in pts]); f.material_index = self.mi(m)
        except ValueError: return None
        if want is not None:
            f.normal_update()
            if f.normal.dot(Vector(want)) < 0: f.normal_flip()
        return f
    def box(self, x0, x1, y0, y1, z0, z1, m, rot=None, at=None):
        """Quader; rot (Matrix) dreht ihn um at"""
        c = [Vector((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        if rot is not None: o = Vector(at if at is not None else ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); c = [rot @ (p - o) + o for p in c]
        for q in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)): self.face([c[i] for i in q], m)
    def rod(self, a, b, r0, r1, m, seg=6, caps=True):
        """Runder Stab von a nach b"""
        a = Vector(a); b = Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u)
        ring = lambda p, r: [p + (u * math.cos(2 * math.pi * i / seg) + w * math.sin(2 * math.pi * i / seg)) * r for i in range(seg)]
        A = ring(a, r0); B = ring(b, r1)
        for i in range(seg): j = (i + 1) % seg; self.face([A[i], A[j], B[j], B[i]], m)
        if caps: self.face(A[::-1], m); self.face(B, m)
    def capsule(self, a, b, r, m, seg=10):
        """Walze mit runden Enden (Fender, eingerolltes Segel)"""
        a = Vector(a); b = Vector(b); d = (b - a).normalized(); e = min(r * .9, (b - a).length * .3)
        self.rod(a, a + d * e * .45, r * .45, r * .85, m, seg, False); self.rod(a + d * e * .45, a + d * e, r * .85, r, m, seg, False); self.rod(a + d * e, b - d * e, r, r, m, seg, False); self.rod(b - d * e, b - d * e * .45, r, r * .85, m, seg, False); self.rod(b - d * e * .45, b, r * .85, r * .45, m, seg, False)
        u = d.orthogonal().normalized(); w = d.cross(u); ring = lambda p: [p + (u * math.cos(2 * math.pi * i / seg) + w * math.sin(2 * math.pi * i / seg)) * r * .45 for i in range(seg)]; self.face(ring(a)[::-1], m); self.face(ring(b), m)
    def plate(self, outline, x, thick, m):
        """Flache Platte in der Längsebene: outline = Punkte (y, z), Dicke quer"""
        for s in (-1, 1): self.face([Vector((x + s * thick / 2, y, z)) for y, z in outline], m, (s, 0, 0))
        n = len(outline); area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))   # Umlaufsinn: daraus folgt, wo außen ist
        for i in range(n):
            (y0, z0), (y1, z1) = outline[i], outline[(i + 1) % n]; sg = 1 if area > 0 else -1
            self.face([Vector((x - thick / 2, y0, z0)), Vector((x + thick / 2, y0, z0)), Vector((x + thick / 2, y1, z1)), Vector((x - thick / 2, y1, z1))], m, (0, (z1 - z0) * sg, -(y1 - y0) * sg))
    def hull(self, stations, prof, thick, floor, m_out, m_in, m_top=None, m_rim=None, stripe=0, m_under=None, ends=(False, False), m_end=None):
        """Rumpf als geschlossene Schale. stations: Liste (y, halbe Breite, Kielhöhe z, Bordhöhe z). prof(t) liefert für t = 0 (Kiel) bis 1 (Bordkante) den Anteil (quer, hoch).
        stripe: so viele oberste Reihen bekommen m_top. m_under: Material unter der Wasserlinie. ends: stumpfes Ende (Spiegel) vorn / hinten"""
        n = 11; ts = [i / (n - 1) for i in range(n)]; outer = []; inner = []
        for y, b, zk, zh in stations:
            half = [(b * prof(t)[0], zk + (zh - zk) * prof(t)[1]) for t in ts]; ib = max(b - thick, b * .3)
            ihalf = [(min(ib, x * ib / max(b, 1e-6)), max(z + thick, floor) if i < n - 1 else zh) for i, (x, z) in enumerate(half)]
            ring = lambda h, yy: [Vector((-x, yy, z)) for x, z in h[:0:-1]] + [Vector((x, yy, z)) for x, z in h]
            outer.append(ring(half, y)); inner.append(ring(ihalf, y))
        V = lambda rings: [[self.bm.verts.new(p) for p in r] for r in rings]
        O = V(outer); I = V(inner); k = len(O[0]); S = len(O)
        shell = []
        def quad(a, b, c, d, m):
            try: f = self.bm.faces.new((a, b, c, d)); f.material_index = self.mi(m); shell.append(f)
            except ValueError: pass
        for s in range(S - 1):
            for i in range(k - 1):
                top = min(i, k - 2 - i) < stripe; zmid = (O[s][i].co.z + O[s][i + 1].co.z + O[s + 1][i].co.z + O[s + 1][i + 1].co.z) / 4
                quad(O[s][i], O[s][i + 1], O[s + 1][i + 1], O[s + 1][i], m_top if top and m_top else m_under if m_under and zmid < .03 else m_out)
                quad(I[s][i + 1], I[s][i], I[s + 1][i], I[s + 1][i + 1], m_in)
            quad(O[s][0], O[s + 1][0], I[s + 1][0], I[s][0], m_rim or m_out); quad(O[s + 1][k - 1], O[s][k - 1], I[s][k - 1], I[s + 1][k - 1], m_rim or m_out)
        for e, s in ((0, 0), (1, S - 1)):
            for i in range(k - 1): quad(*((O[s][i + 1], O[s][i], I[s][i], I[s][i + 1]) if e == 0 else (O[s][i], O[s][i + 1], I[s][i + 1], I[s][i])), m_rim or m_out)
        bmesh.ops.recalc_face_normals(self.bm, faces=shell)   # die Schale ist geschlossen, also eindeutig
        for e, s in ((0, 0), (1, S - 1)):
            if ends[e]:   # Spiegel: außen und innen je eine Platte
                way = -1 if e == 0 else 1
                self.face([Vector((p.x, p.y, p.z)) for p in outer[s]], m_end or m_out, (0, way, 0)); self.face([Vector((p.x, p.y - way * thick, p.z)) for p in inner[s]], m_end or m_in, (0, -way, 0))
        return outer, inner
    def deck(self, inner, s0, s1, drop, m, crown=.0):
        """Deck zwischen den Bordkanten von Spant s0 bis s1"""
        for s in range(s0, s1):
            a, b = inner[s], inner[s + 1]; l0, r0, l1, r1 = a[0], a[-1], b[0], b[-1]; c0 = Vector((0, l0.y, l0.z - drop + crown)); c1 = Vector((0, l1.y, l1.z - drop + crown)); dz = Vector((0, 0, drop))
            self.face([l0 - dz, c0, c1, l1 - dz], m); self.face([c0, r0 - dz, r1 - dz, c1], m)
    def finish(self):
        bm = self.bm; bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        me = bpy.data.meshes.new(self.name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(self.name, me); sc.collection.objects.link(ob)
        for m in self.mats: me.materials.append(material(m))
        # Kanten leicht brechen (fängt Licht wie echte Kanten), Rundungen glatt, Knicke hart
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        if self.bevel: mod = ob.modifiers.new('b', 'BEVEL'); mod.width = self.bevel; mod.segments = 1; mod.limit_method = 'ANGLE'; mod.angle_limit = math.radians(72); bpy.ops.object.modifier_apply(modifier='b')
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(42)); return ob

lerp = lambda a, b, t: a + (b - a) * t
def stations(n, y0, y1, fn): return [(lerp(y0, y1, i / (n - 1)),) + tuple(fn(2 * i / (n - 1) - 1)) for i in range(n)]
rund = lambda p, q: (lambda t: (math.sin(t * math.pi / 2) ** p, 1 - math.cos(t * math.pi / 2) ** q))
def kante(flach, knick):
    """Flacher Boden bis zum Anteil flach, dann schräge Wand"""
    P = [(0, 0), (flach * .5, 0), (flach, .0), (lerp(flach, 1, .35), knick), (lerp(flach, 1, .68), lerp(knick, 1, .5)), (.94, .86), (1, 1)]
    def at(t): i = min(5, int(t * 6)); f = t * 6 - i; return (lerp(P[i][0], P[i + 1][0], f), lerp(P[i][1], P[i + 1][1], f))
    return at

INFO = {}

def gondel():
    b = Boot('gondel'); Lh = 5.42
    def f(u):  # u: -1 Bug ... 1 Heck
        a = abs(u); w = .71 * (1 - a ** 2.3) ** .8 + .012; zk = -.12 + .8 * a ** 3.2 + (.14 * a ** 6 if u < 0 else .08 * a ** 6); zh = .42 + (.7 if u < 0 else .66) * a ** 2.6
        return w, zk, max(zh, zk + .06)
    st = stations(25, -Lh, Lh, f); out, inn = b.hull(st, kante(.5, .12), .03, .05, 'lack', 'lack', m_rim='lack')
    b.deck(inn, 0, 7, .015, 'lack', .03); b.deck(inn, 17, 24, .015, 'lack', .03)
    b.box(-.36, .36, -2.0, 2.3, .05, .07, 'teppich')
    # Sitzbank mit Lehne und Kissen, davor zwei Hocker
    b.box(-.46, .46, .95, 1.45, .07, .36, 'lack'); b.box(-.43, .43, .97, 1.43, .36, .44, 'kissen');
    for x in (-.49, .49): b.box(x - .035, x + .035, .9, 1.5, .07, .62, 'lack')
    b.box(-.48, .48, 1.42, 1.5, .2, .82, 'lack', Matrix.Rotation(math.radians(-12), 3, 'X'), (0, 1.46, .2)); b.box(-.42, .42, 1.385, 1.43, .43, .78, 'kissen', Matrix.Rotation(math.radians(-12), 3, 'X'), (0, 1.46, .2))
    for x in (-.36, .36): b.box(x - .17, x + .17, -.55, -.2, .07, .33, 'lack'); b.box(x - .15, x + .15, -.53, -.22, .33, .39, 'kissen')
    # Bugeisen (Ferro) mit sechs Zähnen nach vorn und einem nach hinten, am Heck ein kleiner Beschlag
    y0, z0 = -Lh + .06, f(-1)[2] - .1; P = [(0, 0), (.1, .02)]
    for k in range(6): u = .12 + k * .083; P += [(.1, u), (.3, u + .008), (.3, u + .04), (.1, u + .05)]
    P += [(.1, .64), (.17, .67), (.23, .73), (.27, .82), (.25, .9), (.19, .95), (.1, .98), (.01, .96), (-.06, .91), (-.09, .8), (-.04, .62), (-.04, .42), (-.19, .41), (-.19, .37), (-.04, .36), (-.04, 0)]
    b.plate([(y0 - p * 1.3, z0 + q * 1.3) for p, q in P], 0, .024, 'stahl')
    ys, zs = Lh - .05, f(1)[2] - .08; b.plate([(ys, zs), (ys + .1, zs + .04), (ys + .13, zs + .2), (ys + .04, zs + .26), (ys - .04, zs + .16)], 0, .02, 'stahl')
    # Ruderdolle (Forcola) rechts hinten: ein geschwungenes Stück Nussholz
    fy, fx = 3.72, -.5; fz = f(fy / Lh)[2]; b.box(fx - .045, fx + .045, fy - .07, fy + .07, fz - .25, fz + .3, 'nuss'); b.box(fx - .05, fx + .05, fy - .16, fy - .02, fz + .3, fz + .44, 'nuss'); b.box(fx - .05, fx + .05, fy + .05, fy + .12, fz + .3, fz + .38, 'nuss')
    ob = b.finish()
    # Ruder: eigener Körper, sein Ursprung ist die Dolle. Der Griff zeigt zu den Händen des Gondoliere, das Blatt ins Wasser
    r = Boot('gondel_ruder', 0); piv = Vector((fx - .02, fy - .0, fz + .36)); stand = Vector((.1, 3.72, f(3.72 / Lh)[2] + .005)); hand = stand + Vector((-.12, -.46, 1.3)); d = (piv - hand).normalized()
    tip = piv + d * 2.75; r.rod(hand - d * .25 - piv, piv + d * 1.5 - piv, .024, .03, 'planke', 6); side = d.cross(Vector((0, 0, 1))).normalized(); up = side.cross(d)
    a0 = piv + d * 1.5 - piv; a1 = tip - piv
    for s, o in ((1, 1), (-1, -1)): r.face([a0 + side * .03 + up * .012 * s, a0 - side * .03 + up * .012 * s, a1 - side * .085 + up * .008 * s, a1 + side * .085 + up * .008 * s][::o], 'planke')
    r.face([a0 + side * .03 + up * .012, a1 + side * .085 + up * .008, a1 + side * .085 - up * .008, a0 + side * .03 - up * .012], 'planke'); r.face([a0 - side * .03 - up * .012, a1 - side * .085 - up * .008, a1 - side * .085 + up * .008, a0 - side * .03 + up * .012], 'planke'); r.face([a1 + side * .085 + up * .008, a1 - side * .085 + up * .008, a1 - side * .085 - up * .008, a1 + side * .085 - up * .008], 'planke')
    ro = r.finish()
    INFO['gondel'] = dict(len=2 * Lh, wide=1.44, rough=.32, speed=1.15, crew=[dict(p=page(stand), clip='ruder'), dict(p=page((-.22, 1.2, .43 - .45)), clip='sitz', opt=True), dict(p=page((.22, 1.2, .43 - .45)), clip='sitz', opt=True)], oar=dict(p=page(piv), swing=-.16))
    return [ob, ro]

def ruderboot():
    b = Boot('ruderboot'); Lh = 2.1
    def f(u): a = abs(u); w = (.72 * (1 - max(0, -u) ** 2.2) ** .7 if u < 0 else .72 - .17 * u ** 2) + .01; zk = -.12 + (.3 * a ** 3 if u < 0 else .07 * u ** 2); return w, zk, .46 + (.16 * a ** 2 if u < 0 else .02 * u)
    st = stations(13, -Lh, Lh, f); out, inn = b.hull(st, rund(.62, .85), .028, .03, 'klinker', 'planke', m_top='gruen', m_rim='nuss', stripe=1, ends=(False, True))
    for y in (-.95, .05, 1.2): w = f(y / Lh)[0] - .035; b.box(-w, w, y - .11, y + .11, .27, .305, 'nuss')
    b.box(-.3, .3, 1.72, 2.06, .27, .305, 'nuss'); b.box(-.34, .34, -1.6, 1.7, .03, .05, 'planke')
    for x in (-.24, .24): b.rod((x, -1.5, .325), (x * 1.3, .9, .33), .02, .022, 'hinoki', 6); b.box(x * 1.3 - .07, x * 1.3 + .07, .9, 1.55, .32, .338, 'hinoki')
    for x in (-1, 1): y = .3; b.box(x * (f(.14)[0] - .02) - .02, x * (f(.14)[0] - .02) + .02, y - .03, y + .03, .46, .53, 'eisen')
    ob = b.finish(); INFO['ruderboot'] = dict(len=2 * Lh, wide=1.46, rough=.75, speed=0, crew=[dict(p=page((0, .05, .305 - .45)), yaw=math.pi, clip='sitz', opt=True)]); return [ob]

def motorboot():
    b = Boot('motorboot'); Lh = 2.75
    def f(u): a = abs(u); w = (1.02 * (1 - max(0, -u) ** 2.4) ** .62 if u < 0 else 1.02 - .1 * u ** 2) + .012; zk = -.24 + (.5 * a ** 3.2 if u < 0 else .05 * u); return w, zk, .6 + (.2 * a ** 2 if u < 0 else -.04 * u)
    st = stations(15, -Lh, Lh, f); out, inn = b.hull(st, kante(.62, .2), .03, .04, 'rumpf', 'rumpf', m_top='streifen', m_rim='gummi', stripe=1, m_under='unterwasser', ends=(False, True))
    b.deck(inn, 0, 6, .02, 'rumpf', .05); b.box(-.8, .8, -.5, 2.55, .04, .06, 'teak')
    # Scheibe mit Rahmen, Steuerstand, zwei Sitze, hinten eine Bank
    ws = Matrix.Rotation(math.radians(28), 3, 'X'); b.box(-.82, .82, -.62, -.6, .62, 1.06, 'glas', ws, (0, -.6, .62)); b.box(-.85, .85, -.63, -.59, 1.05, 1.09, 'stahl', ws, (0, -.6, .62))
    for x in (-.84, .84): b.box(x - .02, x + .02, -.63, -.59, .62, 1.09, 'stahl', ws, (0, -.6, .62))
    b.box(-.75, -.1, -.55, -.3, .06, .72, 'rumpf'); b.rod((-.42, -.3, .6), (-.42, -.2, .67), .15, .15, 'gummi', 12)
    for x in (-.42, .42): b.box(x - .24, x + .24, .1, .55, .06, .42, 'rumpf'); b.box(x - .22, x + .22, .12, .53, .42, .5, 'kissen_blau'); b.box(x - .22, x + .22, .5, .58, .42, .94, 'kissen_blau', Matrix.Rotation(math.radians(-8), 3, 'X'), (x, .54, .42))
    b.box(-.85, .85, 2.0, 2.5, .06, .4, 'rumpf'); b.box(-.83, .83, 2.02, 2.48, .4, .47, 'kissen_blau')
    # Außenbordmotor
    b.box(-.19, .19, 2.72, 3.12, .5, .98, 'motor'); b.box(-.17, .17, 2.74, 3.1, .98, 1.05, 'motor'); b.box(-.06, .06, 2.82, 2.98, -.5, .5, 'motor'); b.box(-.14, .14, 2.76, 3.05, -.46, -.38, 'motor'); b.box(-.2, .2, 2.76, 2.8, .44, .52, 'stahl')
    for x, y in ((-1.0, .9), (1.0, .9)): b.capsule((x, y, .12), (x, y, .62), .09, 'tuch')
    ob = b.finish(); INFO['motorboot'] = dict(len=2 * Lh + .35, wide=2.06, rough=.4, speed=2.6, crew=[dict(p=page((-.42, .3, .5 - .45)), clip='sitz'), dict(p=page((.42, .3, .5 - .45)), clip='sitz', opt=True)]); return [ob]

def segelboot():
    b = Boot('segelboot'); Lh = 3.8
    def f(u): a = abs(u); w = 1.26 * (1 - max(0, -u) ** 2.1) ** .7 * (1 - .32 * max(0, u) ** 2.2) + .012; zk = -.42 + .62 * a ** 2.6 + (.05 * a ** 5 if u < 0 else .1 * u ** 4); return w, min(zk, .3), .78 + (.2 * a ** 2 if u < 0 else .03 * u)
    st = stations(19, -Lh, Lh, f); out, inn = b.hull(st, rund(.55, .9), .03, .1, 'rumpf', 'rumpf', m_top='streifen', m_rim='teak', stripe=1, m_under='unterwasser', ends=(False, True))
    b.deck(inn, 0, 12, .02, 'teak', .06); b.deck(inn, 16, 18, .02, 'teak', .03); b.box(-.62, .62, 1.05, 3.0, .1, .12, 'teak')
    for x in (-1, 1): b.box(x * .62 - .04, x * .62 + .04, .95, 3.0, .12, .86, 'rumpf'); b.box(x * .85 - .25, x * .85 + .25, .95, 3.0, .72, .76, 'teak')
    # Kajüte mit dunklen Fenstern, Luke
    front = Matrix.Rotation(math.radians(0), 3, 'X'); b.box(-.72, .72, -1.7, .95, .76, 1.18, 'rumpf'); b.box(-.6, .6, -2.25, -1.7, .78, 1.0, 'rumpf', Matrix.Rotation(math.radians(-18), 3, 'X'), (0, -1.7, .78)); b.box(-.5, .5, -.1, .9, 1.18, 1.22, 'teak'); b.box(-.3, .3, .93, .97, .2, 1.1, 'nuss')
    for x in (-1, 1): b.box(x * .725 - .01, x * .725 + .01, -1.4, -.6, .93, 1.08, 'glas'); b.box(x * .725 - .01, x * .725 + .01, -.4, .5, .93, 1.08, 'glas')
    # Kiel und Ruder unter Wasser, Pinne
    b.box(-.06, .06, -.9, .5, -1.45, -.38, 'unterwasser'); b.box(-.03, .03, 3.3, 3.75, -1.0, .2, 'unterwasser'); b.rod((0, 3.6, .9), (0, 2.5, 1.05), .02, .025, 'nuss', 5)
    # Mast, Baum mit eingepacktem Segel, Wanten und Stage
    top = 10.2; b.rod((0, -1.1, 1.18), (0, -1.08, top), .06, .045, 'stahl', 8); b.rod((0, -1.02, 2.0), (0, 2.5, 2.08), .05, .045, 'stahl', 6); b.capsule((0, -.9, 2.15), (0, 2.4, 2.2), .13, 'segel')
    for x in (-1, 1): b.rod((x * .55, -1.1, 5.6), (0, -1.1, 5.7), .014, .02, 'stahl', 4); b.rod((x * f(-.29)[0], -1.1, .8), (x * .55, -1.1, 5.6), .006, .006, 'stahl', 3, False); b.rod((x * .55, -1.1, 5.6), (0, -1.09, top - .3), .006, .006, 'stahl', 3, False)
    b.rod((0, -Lh + .08, f(-1)[2]), (0, -1.1, top - .1), .006, .006, 'stahl', 3, False); b.rod((0, Lh - .05, f(1)[2]), (0, -1.07, top), .006, .006, 'stahl', 3, False)
    # Bugkorb, Fender an der Bordwand
    for x in (-1, 1): b.rod((x * .32, -3.2, 1.0), (x * .32, -3.2, 1.5), .012, .012, 'stahl', 4); b.rod((x * .32, -3.2, 1.5), (0, -3.72, 1.5), .012, .012, 'stahl', 4)
    for x, y in ((-1.3, -.4), (-1.22, 1.6), (1.3, -.4), (1.22, 1.6)): b.capsule((x, y, .12), (x, y, .66), .09, 'tuch'); b.rod((x, y, .66), (x * .97, y, .96), .006, .006, 'nuss', 3, False)
    ob = b.finish(); INFO['segelboot'] = dict(len=2 * Lh, wide=2.54, rough=.4, speed=0, crew=[]); return [ob]

def flachboot():
    b = Boot('flachboot'); Lh = 4.3
    def f(u): a = abs(u); w = .84 * ((1 - .62 * a ** 2.2) if u < 0 else (1 - .4 * u ** 2.4)) + .01; zk = -.1 + (.62 * a ** 3 if u < 0 else .22 * u ** 3); return w, zk, .36 + (.52 * a ** 2.6 if u < 0 else .14 * u ** 2)
    st = stations(17, -Lh, Lh, f); out, inn = b.hull(st, kante(.72, .06), .035, .03, 'hinoki', 'hinoki', m_rim='hinoki_alt', ends=(True, True), m_end='hinoki_alt')
    for y in (-3.3, -2.3, 2.5, 3.4): w, zk, zh = f(y / Lh); b.box(-w - .04, w + .04, y - .06, y + .06, zh - .1, zh - .02, 'hinoki_alt')
    # Roter Teppich, Sitzkissen an beiden Seiten, vorn ein kleines Podest
    b.box(-.3, .3, -1.9, 2.1, .03, .045, 'teppich')
    for x in (-.47, .47): b.box(x - .17, x + .17, -1.8, 2.0, .03, .3, 'hinoki'); b.box(x - .16, x + .16, -1.75, 1.95, .3, .345, 'kissen_blau')
    b.deck(inn, 0, 3, .05, 'hinoki', 0); b.deck(inn, 14, 16, .04, 'hinoki', 0)
    # Laterne am Bug an einem Stab
    b.rod((-.2, -3.3, .8), (-.2, -3.3, 1.75), .015, .015, 'nuss', 5); b.rod((-.2, -3.3, 1.35), (-.2, -3.3, 1.7), .11, .11, 'tuch', 8); b.rod((-.2, -3.3, 1.7), (-.2, -3.3, 1.73), .12, .12, 'lack', 8, True); b.rod((-.2, -3.3, 1.32), (-.2, -3.3, 1.35), .12, .12, 'lack', 8, True)
    ob = b.finish()
    r = Boot('flachboot_ruder', 0); stand = Vector((.08, 3.45, f(3.45 / Lh)[2] - .045)); piv = Vector((-.34, 3.95, f(3.95 / Lh)[2] + .03)); hand = stand + Vector((-.12, -.46, 1.3)); d = (piv - hand).normalized()
    r.rod(hand - d * .3 - piv, d * 3.4, .02, .026, 'hinoki', 6); ro = r.finish()
    seats = [dict(p=page((x, y, .345 - .45)), yaw=(math.pi / 2 if x < 0 else -math.pi / 2), clip='sitz', opt=True) for y in (-.9, .2, 1.3) for x in (-.47, .47)]
    INFO['flachboot'] = dict(len=2 * Lh, wide=1.7, rough=.8, speed=1.25, crew=[dict(p=page(stand), clip='ruder')] + seats, oar=dict(p=page(piv), swing=-.14)); return [ob, ro]

def vaporetto():
    """Linienschiff von Venedig: schwarzer Rumpf mit rotem Unterwasserschiff, cremeweiße Aufbauten, vorn offene Sitze, dann die Einstiegsfläche, Steuerstand, Kajüte und offenes Heck, darüber ein flaches Dach"""
    b = Boot('vaporetto', .012); Lh = 11.9; BO = .62
    def f(u): a = abs(u); w = (2.08 * (1 - max(0, -u - .3) ** 2.1 / .7 ** 2.1) ** .72 if u < 0 else 2.08 * (1 - .34 * max(0, (u - .72) / .28) ** 2.4)) + .03; zk = -.75 + (1.15 * max(0, a - .55) ** 2 / .2 if u < 0 else .5 * max(0, u - .6) ** 2 / .16); zh = BO + (.62 * max(0, a - .42) ** 1.7 / .39 if u < 0 else 0); return w, min(zk, zh - .25), zh
    W = lambda y: f(y / Lh)[0]; H = lambda y: f(y / Lh)[2]
    st = stations(33, -Lh, Lh, f); out, inn = b.hull(st, kante(.5, .25), .05, .3, 'schwarz', 'boden', m_rim='schwarz', m_under='unterwasser', ends=(False, True))
    b.deck(inn, 0, 32, .02, 'boden', .02)
    def wand(y0, y1, z0, z1, m, ein=0., dick=.05, innen=None, relativ=False):
        """Senkrechte Wand, die der Bordkante folgt, auf beiden Seiten. relativ: Höhen gelten über der Bordkante"""
        n = max(1, round((y1 - y0) / .75)); ys = [lerp(y0, y1, i / n) for i in range(n + 1)]
        for s in (-1, 1):
            q = lambda y, d, z: Vector((s * max(.02, W(y) - ein - d), y, z + (H(y) if relativ else 0)))
            for a, c in zip(ys, ys[1:]):
                b.face([q(a, 0, z0), q(c, 0, z0), q(c, 0, z1), q(a, 0, z1)], m, (s, 0, 0)); b.face([q(a, dick, z0), q(c, dick, z0), q(c, dick, z1), q(a, dick, z1)], innen or m, (-s, 0, 0)); b.face([q(a, 0, z1), q(c, 0, z1), q(c, dick, z1), q(a, dick, z1)], m, (0, 0, 1))
            for y, w in ((y0, -1), (y1, 1)): b.face([q(y, 0, z0), q(y, dick, z0), q(y, dick, z1), q(y, 0, z1)], m, (0, w, 0))
    D = 2.86                                      # Unterkante des Daches
    wand(-Lh + .12, -4.1, 0, .58, 'creme', relativ=True); wand(-.9, 11.72, BO, 1.42, 'creme'); wand(-Lh + .3, 11.8, -.06, .03, 'gummi', -.045, .09, relativ=True)   # Schanzkleid, Scheuerleiste
    b.box(-W(11.6) + .03, W(11.6) - .03, 11.68, 11.76, BO, 1.42, 'creme'); b.box(-.34, .34, -11.55, -10.5, 1.1, 1.22, 'nuss')
    # Kajüte hinten: Fensterband mit Pfosten, darüber der Kranz
    y0, y1 = .9, 9.7; n = 7; wand(y0, y1, 1.42, 2.36, 'glas', .035, .03); wand(y0, y1, 2.36, D, 'creme'); step = (y1 - y0) / n
    for i in range(n + 1): y = y0 + i * step; h = .1 if i in (0, n) else .065; wand(y - h, y + h, 1.42, 2.36, 'creme', -.004)
    wand(y0, y1, 1.94, 1.975, 'creme', .025, .02)
    for y, s in ((y0, -1), (y1, 1)):
        w = W(y) - .05; b.box(-w, w, y - .03, y + .03, BO, 1.42, 'creme'); b.box(-w, w, y - .03, y + .03, 2.36, D, 'creme'); b.box(-w, w, y - .015, y + .015, 1.42, 2.36, 'glas'); b.box(-.45, .45, y + s * .035 - .02, y + s * .035 + .02, BO + .03, 2.4, 'nuss')
        for x in (-w + .05, -.5, .5, w - .05): b.box(x - .05, x + .05, y - .035, y + .035, 1.42, 2.36, 'creme')
    # Steuerstand: schmaler Kasten in der Mitte vor der Kajüte, vorn schräge Scheiben
    b.box(-.95, .95, -.75, .88, BO, 1.5, 'creme'); b.box(-.93, .93, -.73, .88, 1.5, 2.4, 'glas'); b.box(-.95, .95, -.75, .88, 2.4, D, 'creme')
    for x in (-.93, -.31, .31, .93): b.box(x - .035, x + .035, -.765, -.7, 1.5, 2.4, 'creme')
    for x in (-.93, .93):
        for y in (.05, .84): b.box(x - .035, x + .035, y - .035, y + .035, 1.5, 2.4, 'creme')
    # Einstiegsfläche: gelbe Kante, Schranken, Poller mit Tau
    for s in (-1, 1):
        for i in range(7): y = -4.0 + i * .44; b.box(s * 1.98 - .11, s * 1.98 + .11, y, y + .22, BO + .015, BO + .035, 'gelb'); b.box(s * 1.98 - .11, s * 1.98 + .11, y + .22, y + .44, BO + .015, BO + .032, 'gummi')
        b.box(s * 1.98 - .06, s * 1.98 + .06, -2.72, -2.2, BO, 1.45, 'creme'); b.rod((s * 1.8, -2.46, BO), (s * 1.8, -2.46, 1.2), .09, .09, 'eisen', 8); b.capsule((s * 1.8, -2.7, 1.12), (s * 1.8, -2.22, 1.12), .06, 'eisen', 6)
        for z in (1.0, 1.42): b.rod((s * 2.0, -2.2, z), (s * 2.0, -.92, z), .02, .02, 'stahl', 5, False); b.rod((s * 2.0, -4.1, z), (s * 2.0, -2.72, z), .02, .02, 'stahl', 5, False)
        for y in (-4.05, -.95, -7.2): b.rod((s * (W(y) - .09), y, H(y)), (s * (W(y) - .09), y, D + .02), .03, .03, 'creme', 6, False)
        for y in (10.7, 11.6): b.rod((s * (W(y) - .09), y, 1.4), (s * (W(y) - .09), y, D + .02), .03, .03, 'creme', 6, False)
        b.rod((s * (W(-8.4) - .1), -8.4, 1.72), (s * (W(-4.1) - .1), -4.1, 1.5), .02, .02, 'stahl', 5, False)
        r0 = Matrix.Rotation(math.radians(90), 3, 'Y')
        for k in range(12):                        # Rettungsring außen am Steuerstand
            a, c = k * math.pi / 6, (k + 1) * math.pi / 6; o = Vector((s * .99, .45, 1.12)); p = lambda t: o + Vector((0, math.cos(t) * .27, math.sin(t) * .27)); b.rod(p(a), p(c), .055, .055, 'orange' if k % 3 else 'rumpf', 6, False)
    # Sitze: vorn vier Reihen, am Heck eine Bank ringsum
    def sitz(x, y, vorn=-1): z = BO + .02; b.box(x - .22, x + .22, y - .22, y + .2, z + .4, z + .46, 'sitzblau'); b.box(x - .22, x + .22, y - vorn * .2 - .025, y - vorn * .2 + .025, z + .46, z + .88, 'sitzblau', Matrix.Rotation(math.radians(vorn * 8), 3, 'X'), (x, y - vorn * .2, z + .46)); b.box(x - .03, x + .03, y - .03, y + .03, z, z + .4, 'stahl')
    vorn = [(x, y) for y in (-7.6, -6.6, -5.6, -4.6) for x in (-1.2, -.7, .7, 1.2) if abs(x) < W(y) - .42]; hint = [(x, 10.75) for x in (-1.1, -.55, 0, .55, 1.1)]
    for x, y in vorn: sitz(x, y)
    for x, y in hint: sitz(x, y, 1)
    # Dach: dünn, leicht gewölbt, vorn schmaler, mit Kasten und Lichtern
    ys = [lerp(-8.3, 11.75, i / 22) for i in range(23)]; row = lambda y: [Vector((k * (min(W(y), 2.1) + .06) * (1 if y > -7.4 else .9), y, D + .13 - .1 * abs(k) ** 2.2)) for k in (-1, -.6, -.2, .2, .6, 1)]
    for a, c in zip(ys, ys[1:]):
        A, C = row(a), row(c); dz = Vector((0, 0, .1))
        for i in range(5): b.face([A[i], A[i + 1], C[i + 1], C[i]], 'dachweiss', (0, 0, 1)); b.face([A[i] - dz, A[i + 1] - dz, C[i + 1] - dz, C[i] - dz], 'creme', (0, 0, -1))
        for i, s in ((0, -1), (5, 1)): b.face([A[i], C[i], C[i] - dz, A[i] - dz], 'creme', (s, 0, 0))
    for y, s in ((ys[0], -1), (ys[-1], 1)):
        A = row(y)
        for i in range(5): b.face([A[i], A[i + 1], A[i + 1] - Vector((0, 0, .1)), A[i] - Vector((0, 0, .1))], 'creme', (0, s, 0))
    b.box(-.5, .5, 3.2, 4.6, D + .12, D + .34, 'dachweiss'); b.box(-.4, .4, 6.6, 7.4, D + .12, D + .28, 'dachweiss'); b.rod((0, -.4, D + .1), (0, -.4, D + .75), .025, .02, 'stahl', 6); b.box(-.07, .07, -.47, -.33, D + .75, D + .88, 'glas')
    ob = b.finish(); steht = [(-1.3, -3.5, .3), (-.6, -3.1, 2.2), (.2, -3.6, -1.1), (1.1, -3.3, -2.6), (1.35, -1.7, 1.4), (.5, -2.1, .2), (-.3, -1.6, 2.9), (-1.2, -1.5, -1.6), (-1.5, -2.9, -1.4)]
    INFO['vaporetto'] = dict(len=2 * Lh, wide=4.25, rough=.5, speed=2.9, crew=[dict(p=page((x, y, BO + .02)), yaw=w, clip='steh', opt=True) for x, y, w in steht] + [dict(p=page((x, y - .02, BO + .48 - .45)), clip='sitz', opt=True) for x, y in vorn] + [dict(p=page((x, y + .02, BO + .48 - .45)), yaw=math.pi, clip='sitz', opt=True) for x, y in hint]); return [ob]

def page(v): v = Vector(v); return [round(v.x, 3), round(v.z, 3), round(-v.y, 3)]   # Blender (z oben, Bug nach -y) → Seite (y oben, Bug nach +z)

# ---------- Backen: Farbe und Eckenschatten je Zelle des gemeinsamen Bildes ----------
L.gpu(); sc.render.engine = 'CYCLES'; sc.cycles.samples = RAYS; sc.cycles.use_denoising = False
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True; world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
def bake(obs, kind):
    img = bpy.data.images.new('b_' + kind, CELL * 2, CELL * 2, alpha=False); img.colorspace_settings.name = 'sRGB' if kind == 'DIFFUSE' else 'Non-Color'
    for ob in obs:
        for m in ob.data.materials:
            nt = m.node_tree; n = nt.nodes.get('ziel') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'ziel'; n.image = img; nt.nodes.active = n
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs: ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if kind == 'DIFFUSE': bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=6, use_clear=False)
    else: bpy.ops.object.bake(type='AO', margin=6, use_clear=False)
    a = np.empty(CELL * CELL * 16, np.float32); img.pixels.foreach_get(a); bpy.data.images.remove(img); a = a.reshape(CELL * 2, CELL * 2, 4)[::-1, :, :3]; return a.reshape(CELL, 2, CELL, 2, 3).mean((1, 3))
def unwrap(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs: ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.008, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.pack_islands(margin=.008, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')

GROUPS = [('gondel', gondel), ('flachboot', flachboot), ('segelboot', segelboot), ('klein', lambda: ruderboot() + motorboot())]   # je Gruppe eine Zelle; die zwei kleinen Boote teilen sich eine
if NUR: GROUPS = [(NUR, globals()[NUR])]
N = 1 if NUR else 2; atlas = np.zeros((CELL * N, CELL * N, 3), np.float32); done = []
for gi, (gname, build) in enumerate(GROUPS):
    obs = build()
    if gname == 'klein': obs[1].location.x = 20   # beim Backen auseinander, damit sie einander nicht beschatten
    if gname in ('gondel', 'flachboot'): obs[1].location.z = 30
    bpy.context.view_layer.update()
    for ob in obs:
        if not ob.data.uv_layers: ob.data.uv_layers.new(name='UVMap')
    unwrap(obs); col = bake(obs, 'DIFFUSE'); ao = bake(obs, 'AO')
    c0, r0 = gi % N, gi // N; shade = .38 + .62 * np.clip(ao, 0, 1) ** 1.15; atlas[r0 * CELL:(r0 + 1) * CELL, c0 * CELL:(c0 + 1) * CELL] = np.clip(col * shade, 0, 1)
    for ob in obs:
        ob.location = (0, 0, 0); uv = ob.data.uv_layers.active.data; a = np.empty(len(uv) * 2, np.float32); uv.foreach_get('uv', a); a = a.reshape(-1, 2); a[:, 0] = (c0 + a[:, 0]) / N; a[:, 1] = 1 - (r0 + 1 - a[:, 1]) / N; uv.foreach_set('uv', a.ravel())
        ob.data.materials.clear(); tris = sum(len(p.vertices) - 2 for p in ob.data.polygons); print('BOOT', ob.name, 'Dreiecke', tris)
        if ob.name in INFO: INFO[ob.name]['tris'] = tris
        ob.hide_render = True; done.append(ob)
    for ob in obs: ob.hide_set(True)
for ob in done: ob.hide_set(False); ob.hide_render = False
os.makedirs(OUT, exist_ok=True); L.write_webp(atlas, os.path.join(OUT, NAME + '.webp'), 88); L.write_webp(L.resize(atlas, CELL * N // 2, CELL * N // 2), os.path.join(OUT, NAME + '.h.webp'), 86)
bpy.ops.object.select_all(action='DESELECT')
for ob in done: ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, NAME + '.glb'), export_format='GLB', use_selection=True, export_materials='NONE', export_yup=True, export_apply=True, export_normals=True, export_texcoords=True, export_animations=False)
json.dump(dict(gebaut='scripts/blender/leben_boote.py', lizenz='eigene Modelle; Texturen CC0 1.0', texturen=QUELLEN, boote=INFO), open(os.path.join(OUT, NAME + '.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('FERTIG', {k: v['tris'] for k, v in INFO.items()}, 'Bild', CELL * N)
# Vorschau: python-Argument 5 = Ordner für Bilder
if len(L.args()) > 4:
    shots = L.args()[4]; os.makedirs(shots, exist_ok=True); img = bpy.data.images.load(os.path.join(OUT, NAME + '.webp')); pm = bpy.data.materials.new('vorschau'); pm.use_nodes = True; t = pm.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; pm.node_tree.links.new(t.outputs['Color'], pm.node_tree.nodes['Principled BSDF'].inputs['Base Color']); pm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .5
    for i, ob in enumerate([o for o in done if not o.name.endswith('_ruder')]): ob.location.x = i * 9 - 18
    for ob in done:
        ob.data.materials.append(pm)
        if ob.name.endswith('_ruder'): base = bpy.data.objects[ob.name[:-6]]; ob.location = base.location + Vector((INFO[base.name]['oar']['p'][0], -INFO[base.name]['oar']['p'][2], INFO[base.name]['oar']['p'][1]))
    world.node_tree.nodes['Background'].inputs[0].default_value = (.75, .82, .95, 1); world.node_tree.nodes['Background'].inputs[1].default_value = 1.1
    sun = bpy.data.objects.new('sonne', bpy.data.lights.new('sonne', 'SUN')); sun.data.energy = 3.5; sun.rotation_euler = (math.radians(52), 0, math.radians(35)); sc.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0)); sea = bpy.context.object; sm = bpy.data.materials.new('wasser'); sm.use_nodes = True; sb = sm.node_tree.nodes['Principled BSDF']; sb.inputs['Base Color'].default_value = (.03, .1, .1, 1); sb.inputs['Roughness'].default_value = .12; sea.data.materials.append(sm)
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); sc.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x = 1600; sc.render.resolution_y = 900; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
    def look(name, eye, aim, lens=40): cam.location = eye; cam.data.lens = lens; cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(shots, name + '.png'); bpy.ops.render.render(write_still=True)
    look('alle', (6, -30, 11), (0, 0, 1), 32)
    for i, ob in enumerate([o for o in done if not o.name.endswith('_ruder')]): x = ob.location.x; Ln = INFO[ob.name]['len']; look(ob.name, (x - Ln * .75, -Ln * .55, Ln * .32), (x, 0, .5), 45); look(ob.name + '_innen', (x + Ln * .18, Ln * .5, Ln * .32), (x, -.3, .2), 40)
