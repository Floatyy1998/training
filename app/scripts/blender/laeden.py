# Läden für die Bausätze London und Hochhaus: gestellte Auslagen (werden beim Bauen einmal gerendert), Bauhilfen für geschlossene Körper, Backen in einem Zug
# und das Zusammensetzen von Front, Auslage und Schild zu einem Geschäft. Alle Geschäfte eines Satzes teilen sich die Bilder der Front.
import bpy, bmesh, json, math, os, random, sys
import numpy as np
import rampe
from rampe import schreibe, halb, maske_halb

R = math.radians
SCHRIFT = ''                   # Ordner der Schriften, setzt das Bausatzskript
AW, AH = 2.0, 1.78             # Auslage in Metern



def fluchten(K):
    """Cycles backt mit einer Lichtrichtung je Netzpunkt. Stoßen zwei Flächen nur mit einer Ecke aneinander (die Laibung endet mitten an der Wandkante), trennt rampe.py sie nicht, und quer über die Wand läuft ein dunkler Verlauf. Darum bekommt hier jede Flächengruppe ihren eigenen Punkt."""
    bau = K._objekt

    def objekt(b, versatz):
        ob = bau(b, versatz); me = ob.data; bm = bmesh.new(); bm.from_mesh(me); vor = len(bm.verts)
        for e in bm.edges:
            if len(e.link_faces) > 2:
                e.smooth = False
        for v in list(bm.verts):
            if len(v.link_faces) > 1:
                bmesh.utils.vert_separate(v, [e for e in v.link_edges if len(e.link_faces) < 2])
        if len(bm.verts) > vor:
            bm.to_mesh(me); fl = np.zeros(len(me.polygons), np.int32); me.attributes['fest'].data.foreach_get('value', fl); me.polygons.foreach_set('select', fl == 0)
        bm.free(); return ob
    K._objekt = objekt


class Buehne:
    """Kleine Kulisse aus Kugeln, Kästen und Walzen. x nach rechts, y nach oben, z zum Betrachter"""
    def __init__(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.sc, self.m, self.n = bpy.context.scene, {}, {}
        p = bpy.context.preferences.addons['cycles'].preferences; self.sc.render.engine = 'CYCLES'
        try:
            p.compute_device_type = 'OPTIX'; p.get_devices()
            for d in p.devices:
                d.use = d.type == 'OPTIX'
            self.sc.cycles.device = 'GPU'
        except Exception:
            pass
        w = self.sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; self.welt = w.node_tree.nodes['Background'].inputs

    def mat(self, farbe, rau=.6, streu=.14, licht=0.):
        k = (tuple(farbe), rau, streu, licht)
        if k not in self.m:
            m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rau
            if licht:
                b.inputs['Emission Color'].default_value = (*farbe, 1); b.inputs['Emission Strength'].default_value = licht
            i, r, h = nt.nodes.new('ShaderNodeObjectInfo'), nt.nodes.new('ShaderNodeMapRange'), nt.nodes.new('ShaderNodeHueSaturation')
            r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = 1 - streu, 1 + streu
            nt.links.new(i.outputs['Random'], r.inputs['Value']); nt.links.new(r.outputs['Result'], h.inputs['Value']); h.inputs['Color'].default_value = (*farbe, 1); nt.links.new(h.outputs[0], b.inputs['Base Color'])
            self.m[k] = m
        return self.m[k]

    def _netz(self, art, mat):
        k = (art, mat.name)
        if k not in self.n:
            bm = bmesh.new()
            if art[0] == 'kugel':
                bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
            elif art[0] == 'kasten':
                bmesh.ops.create_cube(bm, size=1)
            else:
                bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1, radius2=art[1], depth=1)
            me = bpy.data.meshes.new('n'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
            for p in me.polygons:
                p.use_smooth = art[0] == 'kugel'
            self.n[k] = me
        return self.n[k]

    def _ob(self, art, x, y, z, sx, sy, sz, farbe, dreh=(0, 0, 0), **kw):
        o = bpy.data.objects.new('o', self._netz(art, self.mat(farbe, **kw))); o.location = (x, -z, y); o.scale = (sx, sz, sy); o.rotation_euler = (R(dreh[0]), R(dreh[2]), R(dreh[1])); self.sc.collection.objects.link(o); return o

    def kasten(self, x0, y0, z0, x1, y1, z1, farbe, **kw):
        return self._ob(('kasten',), (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), farbe, **kw)

    def kugel(self, x, y, z, rx, ry, rz, farbe, **kw):
        return self._ob(('kugel',), x, y, z, rx, ry, rz, farbe, **kw)

    def walze(self, x, y, z, r, h, farbe, oben=1., **kw):
        """steht auf y"""
        return self._ob(('walze', oben), x, y + h / 2, z, r, h, r, farbe, **kw)

    def vieleck(self, pkt, z, farbe, **kw):
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -z, y)) for x, y in pkt]); bmesh.ops.triangulate(bm, faces=[f]); me = bpy.data.meshes.new('v'); bm.to_mesh(me); bm.free(); me.materials.append(self.mat(farbe, **kw))
        self.sc.collection.objects.link(bpy.data.objects.new('v', me))

    def text(self, wort, x, y, z, breite, hoehe, farbe, schrift, licht=0., sperren=1.05):
        """mittig auf (x, y), in das Feld breite x hoehe eingepasst"""
        c = bpy.data.curves.new('t', 'FONT'); c.body = wort; c.size = 1; c.space_character = sperren; c.font = bpy.data.fonts.load(os.path.join(SCHRIFT, schrift), check_existing=True); c.materials.append(self.mat(farbe, licht=licht, streu=0.))
        o = bpy.data.objects.new('t', c); self.sc.collection.objects.link(o); bpy.context.view_layer.update()
        xs, ys = [p[0] for p in o.bound_box], [p[1] for p in o.bound_box]
        sy = hoehe / max(max(ys) - min(ys), .01); sx = min(sy, breite / max(max(xs) - min(xs), .01)); sy = min(sy, sx * 1.35)
        o.scale = (sx, sy, 1); o.rotation_euler = (R(90), 0, 0); o.location = (x - (min(xs) + max(xs)) / 2 * sx, -z, y - (min(ys) + max(ys)) / 2 * sy)

    def licht(self, x, y, z, gr, watt, farbe=(1, .86, .66), nach=(0, .6, -.3)):
        from mathutils import Vector
        l = bpy.data.lights.new('l', 'AREA'); l.size = gr; l.energy = watt; l.color = farbe; o = bpy.data.objects.new('l', l); o.location = (x, -z, y); o.rotation_euler = (Vector((nach[0], -nach[2], nach[1])) - Vector((x, -z, y))).to_track_quat('-Z', 'Y').to_euler(); self.sc.collection.objects.link(o)

    def bild(self, pfad, w, h, px, y0=0., proben=64, welt=.25, tiefe=0.):
        """Fotografiert das Feld -w/2..w/2, y0..y0+h. tiefe: Abstand der Kamera (0 = ohne Fluchten)"""
        c = bpy.data.cameras.new('k'); o = bpy.data.objects.new('k', c); o.location = (0, -(tiefe or 5), y0 + h / 2); o.rotation_euler = (R(90), 0, 0); self.sc.collection.objects.link(o); self.sc.camera = o
        c.sensor_fit = 'HORIZONTAL'
        if tiefe:
            c.lens = 36 * tiefe / w
        else:
            c.type = 'ORTHO'; c.ortho_scale = w
        self.welt[0].default_value, self.welt[1].default_value = (1, .95, .88, 1), welt
        r = self.sc.render; r.resolution_x, r.resolution_y = int(w * px), int(h * px); self.sc.cycles.samples = proben; self.sc.cycles.use_denoising = True; self.sc.view_settings.view_transform = 'Standard'
        r.filepath = pfad; r.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


HOLZ, HOLZD, WEISSW = (.36, .20, .09), (.13, .065, .03), (.72, .66, .54)


def raum(b, wand=(.42, .32, .20), boeden=(.10, .66, 1.20), holz=HOLZ, tief=-.62):
    """Rückwand, Boden, Decke, Seiten und Regalbretter einer Auslage, darüber warme Lampen"""
    b.kasten(-1.3, -.2, tief - .05, 1.3, 2.1, tief, wand, streu=.02); b.kasten(-1.3, -.1, tief, 1.3, 0, .1, holz); b.kasten(-1.3, 1.9, tief, 1.3, 1.95, .1, WEISSW)
    for s in (-1.15, 1.15):
        b.kasten(s - .02, -.1, tief, s + .02, 2, .1, wand)
    for y in boeden:
        b.kasten(-1.15, y - .035, tief, 1.15, y, tief + .34, holz)
    for x in (-.55, .55):
        b.walze(x, 1.66, -.22, .10, .10, (.05, .05, .05), oben=.35); b.kugel(x, 1.66, -.22, .055, .055, .055, (1, .82, .55), licht=14.)
        b.walze(x, 1.74, -.22, .006, .3, (.05, .05, .05))
    b.licht(0, 1.85, -.05, 1.2, 22); b.licht(0, 1.6, 1.2, 1.6, 10, (1, .95, .88))


def auslage(art, b):
    z = random.Random(art); u = z.uniform
    if art == 'brot':
        raum(b); 
        for y, t in ((.66, 0), (1.20, 1)):
            x = -1.02
            while x < 1.0:
                if t:
                    b.kugel(x, y + .075, -.42, .10, .085, .16, (.42, .20, .07), rau=.7); x += .205
                else:
                    r = u(.09, .12); b.kugel(x + .02, y + .07, -.40, r, r * .75, r, z.choice([(.36, .17, .06), (.50, .27, .10), (.24, .10, .04)]), rau=.75); x += .205
        for i in range(6):   # Torten auf Ständern
            x = -.92 + i * .37; b.walze(x, .02, -.05, .012, .13, WEISSW); b.walze(x, .15, -.05, .15, .012, WEISSW); b.walze(x, .16, -.05, .12, .09, z.choice([(.80, .72, .62), (.62, .22, .24), (.20, .09, .05), (.85, .62, .30)]))
            for k in range(7):
                b.kugel(x + .085 * math.cos(k * .9), .265, -.05 + .085 * math.sin(k * .9), .018, .018, .018, (.5, .03, .04))
        for i in range(14):   # Baguettes im Korb
            b.walze(-.98 + i * .035, .12, -.33 + u(-.05, .05), .028, u(.42, .52), (.50, .27, .09), dreh=(u(-6, 6), 0, u(-9, 9)))
        b.walze(-.76, .0, -.33, .30, .26, (.30, .17, .07), oben=1.12)
        for i in range(16):
            b.kugel(.10 + (i % 8) * .125, .05 + (i // 8) * .06, -.32 + (i // 8) * .02, .062, .042, .055, (.55, .30, .10))
    elif art == 'buch':
        raum(b, (.12, .07, .04), (.42, .78, 1.14, 1.50), HOLZD)
        for y in (.42, .78, 1.14):
            x = -1.1
            while x < 1.08:
                w = u(.018, .05); h = u(.20, .29); b.kasten(x, y, -.58, x + w, y + h, -.36, z.choice([(.30, .04, .03), (.03, .09, .19), (.05, .14, .07), (.52, .42, .25), (.10, .05, .03), (.40, .22, .06), (.55, .50, .42), (.02, .02, .03)]), dreh=(0, 0, 0)); x += w + .002
                if u(0, 1) < .05: x += u(.04, .12)
        b.kasten(-1.1, .0, -.30, 1.1, .16, .02, HOLZD)
        for i in range(9):   # Bücher mit der Vorderseite nach außen
            x = -.96 + i * .24; f = z.choice([(.46, .06, .05), (.05, .16, .30), (.62, .52, .30), (.08, .20, .12), (.70, .66, .56), (.60, .30, .08)]); b.kasten(x - .085, .17, -.14, x + .085, .43 + u(-.03, .03), -.115, f, dreh=(-12, 0, 0)); b.kasten(x - .055, .33, -.112, x + .055, .37, -.108, (.8, .74, .58), dreh=(-12, 0, 0)); b.kasten(x - .04, .22, -.095, x + .04, .29, -.092, (.8, .74, .58), dreh=(-12, 0, 0))
    elif art == 'flaschen':
        raum(b, (.10, .07, .05), (.10, .52, .94, 1.36), HOLZD)
        for y in (.10, .52, .94, 1.36):
            for reihe in (0, 1):
                x = -1.08
                while x < 1.08:
                    r = u(.030, .043); f = z.choice([(.02, .07, .03), (.12, .05, .012), (.02, .06, .13), (.55, .52, .44), (.30, .12, .03), (.03, .03, .03)]); h = u(.15, .20); zt = -.5 + reihe * .16
                    b.walze(x, y, zt, r, h, f, rau=.12); b.walze(x, y + h, zt, r, .05, f, oben=.35, rau=.12); b.walze(x, y + h + .05, zt, r * .35, .055, f, rau=.12); b.walze(x, y + h * .22, zt, r * 1.03, h * .42, (.74, .69, .54), rau=.8); x += r * 2 + u(.004, .03)
        for i in range(10):
            x = -.95 + i * .21; b.kasten(x - .07, .0, -.12, x + .07, u(.12, .22), .0, z.choice([(.62, .55, .40), (.10, .22, .16), (.40, .05, .05), (.06, .11, .22)]))
    elif art == 'apotheke':   # weiße Regale mit Schachteln in Reihen, Tuben und Dosen, davor ein heller Tresen mit Glas: hier stand früher das Weinregal
        raum(b, (.74, .76, .74), (.44, .76, 1.08, 1.40), (.80, .81, .80))
        toene = [(.80, .82, .82), (.80, .82, .82), (.10, .34, .26), (.12, .28, .46), (.62, .74, .78), (.78, .70, .46), (.62, .22, .20)]
        for y in (.44, .76, 1.08, 1.40):
            x = -1.10
            while x < 1.04:
                f, w, h, n = z.choice(toene), u(.055, .10), u(.11, .20), z.choice([2, 3, 4])   # dieselbe Schachtel mehrmals nebeneinander, wie im Regal
                for k in range(n):
                    if x + w < 1.12:
                        b.kasten(x, y, -.48, x + w - .004, y + h, -.33, f, rau=.5, streu=.02); b.kasten(x + .008, y + h * .55, -.33, x + w - .012, y + h * .78, -.328, (.86, .87, .86) if sum(f) < 1.6 else z.choice(toene[2:5]), streu=.02); x += w
                x += u(.01, .05)
        b.kasten(-1.1, 0, -.20, 1.1, .30, .0, (.80, .81, .80), rau=.3, streu=.01); b.kasten(-1.1, .30, -.22, 1.1, .33, .02, (.12, .36, .28), rau=.25, streu=.01)
        for i in range(9):
            x = -.98 + i * .245
            if i % 3 == 2:
                b.walze(x, .33, -.10, .035, .12, (.42, .20, .05), rau=.15); b.walze(x, .45, -.10, .037, .03, (.85, .85, .83))
            else:
                b.walze(x, .33, -.10, .028, u(.10, .15), z.choice([(.82, .83, .82), (.56, .70, .74), (.80, .72, .62)]), rau=.35); b.walze(x, .46, -.10, .018, .03, (.85, .85, .83))
        for x0, y0, x1, y1 in ((-.045, 1.62, .045, 1.86), (-.12, 1.695, .12, 1.785)):   # grünes Kreuz
            b.kasten(x0, y0, -.57, x1, y1, -.55, (.03, .42, .20), streu=0.)
    elif art == 'surf':       # Strandladen: Bretter an der Wand, Badetücher, Hüte
        raum(b, (.66, .72, .72), (), (.62, .52, .38))
        for x, f, g in ((-.88, (.86, .84, .78), (.05, .30, .38)), (-.50, (.80, .52, .12), (.86, .84, .78)), (.52, (.06, .34, .42), (.86, .84, .78)), (.90, (.86, .84, .78), (.66, .12, .10))):
            brett = lambda s: [(x + s * .165 * math.sin(math.pi * min(1., t * 1.02)) ** .62 * (1 if q > 0 else -1), .06 + 1.62 * t) for q in (1, -1) for t in (np.linspace(.02, .97, 12) if q > 0 else np.linspace(.97, .02, 12))]
            b.vieleck(brett(1.), -.52, f, rau=.15); b.vieleck([(x - .018, .08), (x + .018, .08), (x + .010, 1.64), (x - .010, 1.64)], -.515, g); b.vieleck([(x - .13, .96), (x + .13, .96), (x + .13, 1.05), (x - .13, 1.05)], -.514, g)
        b.kasten(-.30, 0, -.50, .32, .62, -.12, (.62, .48, .30))
        for k in range(5):
            b.kasten(-.26, .62 + k * .05, -.46, .02, .665 + k * .05, -.16, z.choice([(.82, .80, .74), (.10, .36, .44), (.80, .50, .16), (.70, .20, .16)]), rau=1.); b.kasten(.05, .62 + k * .05, -.46, .29, .665 + k * .05, -.16, z.choice([(.82, .80, .74), (.10, .36, .44), (.80, .66, .20)]), rau=1.)
        for x, y in ((-.16, 1.18), (.18, 1.18), (.01, 1.46)):
            b.walze(x, y, -.52, .15, .012, (.68, .54, .30), dreh=(82, 0, 0), rau=.9); b.kugel(x, y, -.47, .085, .085, .06, (.70, .56, .32), rau=.9)
        for i, x in enumerate((-1.0, -.72, -.44, .48, .76, 1.02)):
            b.kasten(x - .05, .0, -.05, x + .05, .02, .06, ((.80, .30, .10), (.06, .34, .42), (.82, .68, .16))[i % 3])
    elif art == 'blumen':
        raum(b, (.30, .33, .26), (.42, .92), (.42, .36, .26))
        for y, zt, n in ((.0, -.05, 6), (.42, -.40, 7), (.92, -.42, 7)):
            for i in range(n):
                x = -.96 + 1.92 * i / (n - 1) + u(-.03, .03); f = z.choice([(.72, .08, .16), (.82, .72, .20), (.78, .74, .66), (.55, .22, .50), (.86, .36, .10), (.76, .38, .46), (.30, .22, .62)]); b.walze(x, y, zt, .075, .17, (.32, .34, .35), oben=1.25, rau=.3)
                for k in range(26):
                    w, r = u(0, 6.28), u(0, .15); b.kugel(x + r * math.cos(w), y + .27 + u(0, .13) - r * .3, zt + r * math.sin(w), .033, .026, .033, f)
                for k in range(16):
                    w, r = u(0, 6.28), u(.05, .17); b.kugel(x + r * math.cos(w), y + .21 + u(-.02, .08), zt + r * math.sin(w), .05, .012, .02, (.05, .15, .035), dreh=(u(-40, 40), u(0, 180), u(-50, 50)))
    elif art == 'obst':
        raum(b, (.24, .27, .18), (1.24,), (.40, .28, .15))
        for reihe, (y, zt) in enumerate(((.04, -.10), (.34, -.28), (.64, -.46))):
            for i in range(5):
                x = -.88 + i * .44; f, r = z.choice([((.80, .30, .03), .040), ((.55, .03, .03), .038), ((.25, .42, .05), .040), ((.80, .66, .08), .042), ((.18, .04, .12), .034), ((.08, .24, .05), .055), ((.55, .33, .14), .045)])
                b.kasten(x - .21, y, zt - .12, x + .21, y + .14, zt + .13, (.45, .30, .15))
                for q in range(4):
                    for p in range(int(.40 / (2 * r))):
                        b.kugel(x - .19 + r + p * 2 * r + u(-.005, .005), y + .15 + (3 - q) * .022, zt + .10 - q * .06, r, r, r, f)
                b.kasten(x - .05, y + .02, zt + .131, x + .05, y + .10, zt + .134, (.75, .70, .56))
        for i in range(12):
            b.walze(-1.0 + i * .18, 1.24, -.42, .045, .15, z.choice([(.45, .08, .04), (.55, .42, .10), (.12, .22, .06)]), rau=.2); b.walze(-1.0 + i * .18, 1.39, -.42, .047, .02, (.6, .5, .2))
    elif art == 'mode':
        raum(b, (.36, .30, .24), (), HOLZD)
        for x, f in ((-.62, (.055, .06, .08)), (0., (.22, .17, .11)), (.62, (.07, .10, .08))):   # drei Büsten mit Jacken
            b.walze(x, .0, -.25, .13, .03, HOLZD); b.walze(x, .03, -.25, .018, .55, HOLZD); b.walze(x, .55, -.25, .185, .28, f, oben=.90, rau=.95); b.walze(x, .83, -.25, .167, .24, f, oben=1.16, rau=.95); b.walze(x, 1.07, -.25, .194, .13, f, oben=.40, rau=.95); b.walze(x, 1.18, -.25, .05, .10, (.62, .55, .42)); b.kasten(x - .003, .56, -.07, x + .003, .84, -.066, tuple(c * .3 for c in f))
            b.vieleck([(x - .055, 1.20), (x, .92), (x + .055, 1.20)], -.050, (.80, .78, .72)); b.vieleck([(x - .016, 1.17), (x, .95), (x + .016, 1.17)], -.046, (.35, .04, .05))
            for s in (-1, 1):
                b.vieleck([(x + s * .055, 1.21), (x + s * .11, 1.10), (x + s * .012, .84)][::s], -.042, tuple(c * .7 for c in f)); b.kugel(x + s * .205, 1.09, -.25, .055, .075, .07, f, rau=.95); b.walze(x + s * .222, .62, -.25, .047, .47, f, oben=1.12, rau=.95)
        for i in range(7):
            x = -.96 + i * .32
            for k in range(4):
                b.kasten(x - .11, .0 + k * .035, -.02, x + .11, .033 + k * .035, .06, z.choice([(.62, .60, .55), (.10, .14, .24), (.36, .06, .06), (.32, .28, .20)]))
        b.walze(-.3, 1.32, -.45, .15, .015, (.05, .05, .05)); b.walze(-.3, 1.33, -.45, .09, .12, (.05, .05, .05)); b.kasten(-.6, 1.28, -.6, .6, 1.32, -.3, HOLZD); b.walze(.3, 1.32, -.45, .15, .015, (.28, .20, .11)); b.walze(.3, 1.33, -.45, .09, .10, (.28, .20, .11), oben=.9)
    elif art == 'imbiss':
        raum(b, (.70, .70, .66), (), (.45, .45, .43)); b.kasten(-1.1, 0, -.35, 1.1, .82, -.10, (.62, .66, .68), streu=.02)
        for i in range(11):
            for k in range(4):
                b.kasten(-1.08 + i * .2, .03 + k * .2, -.10, -1.08 + i * .2 + .19, .03 + k * .2 + .19, -.09, (.05, .17, .32) if (i + k) % 2 else (.74, .74, .70), rau=.15, streu=.04)
        b.kasten(-1.1, .82, -.40, 1.1, .86, -.04, (.52, .53, .53), rau=.25)
        b.kasten(-.95, 1.05, -.60, .95, 1.62, -.57, (.03, .035, .03))
        for i in range(3):
            for k in range(6):
                y = 1.54 - k * .078; b.kasten(-.88 + i * .62, y, -.569, -.88 + i * .62 + u(.22, .34), y + .024, -.565, (.80, .77, .66)); b.kasten(-.50 + i * .62, y, -.569, -.42 + i * .62, y + .024, -.565, (.82, .62, .15))
        for x in (-.7, -.3, .5):
            b.kasten(x - .16, .86, -.36, x + .16, 1.0, -.12, (.40, .41, .42), rau=.2)
        for k in range(60):
            b.kasten(-.82 + u(0, .24), 1.0 + u(-.01, .03), -.30 + u(0, .14), -.82 + u(0, .24) + .06, 1.015 + u(0, .02), -.28 + u(0, .14), (.78, .52, .14))
        for i in range(5):
            b.walze(.02 + i * .09, .86, -.2, .03, .16, z.choice([(.45, .03, .02), (.32, .14, .04), (.75, .70, .60)]))
    elif art == 'strick':
        raum(b, (.44, .40, .32), (.62, 1.12), (.42, .30, .17))
        for y in (.0, .62, 1.12):
            for i in range(6):
                x = -.94 + i * .375; f = z.choice([(.72, .66, .52), (.12, .22, .16), (.40, .38, .34), (.10, .16, .28), (.42, .14, .08), (.60, .46, .20)])
                for k in range(z.choice([4, 5, 6])):
                    b.kasten(x - .15 + u(-.008, .008), y + k * .052, -.50 if y else -.26, x + .15 + u(-.008, .008), y + .046 + k * .052, -.22 if y else .0, tuple(c * u(.85, 1.1) for c in f), rau=1.); b.walze(x - .15, y + k * .052, -.36 if y else -.13, .023, .046, f, rau=1.)
        for i, x in enumerate((-.75, -.25, .25, .75)):
            b.walze(x, .0, .0, .05, .10, z.choice([(.20, .30, .36), (.62, .58, .46), (.30, .18, .10)]), oben=1.3, rau=.25)
    elif art == 'stube':   # Schankraum: Rückbüfett mit Flaschen, Zapfhähne, Lampen
        raum(b, (.09, .035, .02), (.86, 1.20), HOLZD); b.kasten(-1.1, 0, -.30, 1.1, .74, -.06, (.10, .035, .018), rau=.3); b.kasten(-1.15, .74, -.34, 1.15, .79, -.02, (.20, .085, .035), rau=.2)
        for i in range(5):
            b.kasten(-1.0 + i * .42, .10, -.06, -1.0 + i * .42 + .34, .64, -.045, (.14, .05, .024), rau=.3)
        for y in (.86, 1.20):
            for i in range(24):
                x = -1.06 + i * .092; f = z.choice([(.02, .08, .03), (.16, .06, .012), (.50, .34, .10), (.05, .05, .05)]); b.walze(x, y, -.48, .03, .17, f, rau=.12); b.walze(x, y + .17, -.48, .012, .07, f, rau=.12)
        for x in (-.5, -.38, -.26, .4, .52):
            b.walze(x, .79, -.16, .014, .16, (.55, .40, .12), rau=.2); b.walze(x, .95, -.16, .022, .12, (.72, .66, .52), oben=.8)
        for x in (-.8, .1, .85):
            b.kugel(x, 1.50, .0, .09, .08, .09, (1, .62, .26), licht=3.)


def laubbild(b, blueten, gruen, n=2300, w=.6):
    """Dichtes Laub, nahtlos: Blätter und Blüten, die über den Rand ragen, kommen auf der anderen Seite wieder herein"""
    z = random.Random(str(blueten)); b.kasten(-1, -1, -.12, 1, 2, -.10, (.008, .015, .006))
    blatt = [(math.sin(t) * .5 * (1 - .25 * math.cos(t)), -math.cos(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
    def setz(form, x, y, zt, s, farbe, dreh):
        for dx in (-w, 0, w):
            for dy in (-w, 0, w):
                if abs(x + dx) < w / 2 + .05 and abs(y + dy - w / 2) < w / 2 + .05:
                    o = b._ob(form, x + dx, y + dy, zt, s[0], s[1], s[2], farbe, dreh=dreh, streu=.35); 
    for i in range(n):
        x, y, t = z.uniform(-w / 2, w / 2), z.uniform(0, w), i / n
        setz(('kugel',), x, y, -.09 + t * .10, (.011 + z.random() * .009, .020 + z.random() * .012, .002), tuple(c * (.35 + .75 * t) for c in z.choice(gruen)), (z.uniform(-35, 35), z.uniform(-30, 30), z.uniform(0, 360)))
    for f, anz, gr in blueten:
        for i in range(anz):
            x, y = z.uniform(-w / 2, w / 2), z.uniform(0, w)
            for k in range(9):
                an, r = z.uniform(0, 6.28), z.uniform(0, gr); setz(('kugel',), x + r * math.cos(an), y + r * math.sin(an), .025 + z.uniform(0, .012), (gr * .42, gr * .42, .004), f, (z.uniform(-30, 30), 0, 0))


# ---------- Bauhilfen ----------
I = lambda x, y, z: (x, y, z)


def RE(b, x0, y0, x1, y1, z, mat, f=I):
    """Rechteck in der Ebene z, schaut nach vorn. f: Abbildung in eine schräge Ebene (Erker)"""
    b.viereck(f(x0, y0, z), f(x1, y0, z), f(x1, y1, z), f(x0, y1, z), mat)


def boden(b, x0, x1, y, z0, z1, mat, unten=False):
    """Waagerechtes Rechteck, schaut nach oben oder nach unten"""
    q = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]
    b.viereck(*(q[::-1] if unten else q), mat)


def wange(b, x, y0, y1, z0, z1, mat, nach):
    """Senkrechte Fläche quer zur Wand, schaut nach +x (nach=1) oder -x (nach=-1)"""
    q = [(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)]
    b.viereck(*(q if nach > 0 else q[::-1]), mat)


def kasten(b, x0, y0, z0, x1, y1, z1, mat, ohne='', f=I):
    """Kasten wie Bau.quader, aber durch f in eine schräge Ebene gestellt. Der Mantel um die längste Achse wird in einem Stück abgewickelt (eine Insel im Atlas statt vier)"""
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    S = {'v': ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), 'h': ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)), 'l': ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)),
         'r': ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)), 'o': ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)), 'u': ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))}
    o, c, mantel = b._insel(), 0., ''
    if dy >= dx and dy >= dz:    # stehend: links, vorn, rechts, hinten nebeneinander
        mantel = 'lvrh'
        for n, w in zip(mantel, (dz, dx, dz, dx)):
            if n not in ohne:
                b.viereck(*[f(*q) for q in S[n]], mat, [(o + c, 0), (o + c + w, 0), (o + c + w, dy), (o + c, dy)]); c += w
    elif dx >= dz:               # liegend: unten, vorn, oben, hinten übereinander
        mantel = 'uvoh'
        g = lambda c, w: [(o, c), (o + dx, c), (o + dx, c + w), (o, c + w)]
        uvs = {'v': g, 'o': g, 'u': g, 'h': lambda c, w: [(o + dx, c + w), (o, c + w), (o, c), (o + dx, c)]}
        for n, w in zip(mantel, (dz, dy, dz, dy)):
            if n not in ohne:
                b.viereck(*[f(*q) for q in S[n]], mat, uvs[n](c, w)); c += w
    for n in 'vhlrou':
        if n not in mantel and n not in ohne:
            b.viereck(*[f(*q) for q in S[n]], mat)


def ring(b, x0, y0, x1, y1, li, re, un, ob, zv, zi, mat, f=I):
    """Rahmen mit echter Tiefe: Vorderseite in der Ebene zv, innen Wangen bis zi. li, re, un, ob: Breite der vier Hölzer (0 = fehlt). Jedes Holz ist ein Streifen im Atlas"""
    P, Q, t = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x0 + li, y0 + un), (x1 - re, y0 + un), (x1 - re, y1 - ob), (x0 + li, y1 - ob)], zv - zi
    for i, br in enumerate((un, re, ob, li)):
        if br <= 0:
            continue
        j = (i + 1) % 4; p0, p1, q1, q0 = P[i], P[j], Q[j], Q[i]; L = math.dist(p0, p1); ax = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
        s0, s1 = (q0[0] - p0[0]) * ax[0] + (q0[1] - p0[1]) * ax[1], (q1[0] - p0[0]) * ax[0] + (q1[1] - p0[1]) * ax[1]; o = b._insel()
        b.viereck(f(*p0, zv), f(*p1, zv), f(*q1, zv), f(*q0, zv), mat, [(o, 0), (o + L, 0), (o + s1, br), (o + s0, br)])
        b.viereck(f(*q0, zv), f(*q1, zv), f(*q1, zi), f(*q0, zi), mat, [(o + s0, br), (o + s1, br), (o + s1, br + t), (o + s0, br + t)])


def leiste(b, x0, y0, x1, y1, zv, zi, mat, f=I):
    """Sprosse: Vorderseite und die beiden langen Seiten bis zur Scheibe"""
    kasten(b, x0, y0, zi, x1, y1, zv, mat, 'hou' if y1 - y0 > x1 - x0 else 'hlr', f)


def umlauf(b, prof, pts, mat):
    """Zieht einen Querschnitt [(Abstand nach außen, y), ...] an einem Grundriss [(x, z), ...] entlang, mit Gehrung an jeder Ecke; die Enden laufen in die Wand (z = 0)"""
    N = [(-(q[1] - p[1]) / math.dist(p, q), (q[0] - p[0]) / math.dist(p, q)) for p, q in zip(pts, pts[1:])]; V = []
    for i in range(len(pts)):
        if 0 < i < len(pts) - 1:
            m, n = N[i - 1], N[i]; k = 1 + m[0] * n[0] + m[1] * n[1]; V.append(((m[0] + n[0]) / k, (m[1] + n[1]) / k))
        else:
            n = N[0] if i == 0 else N[-1]; V.append((1 / n[0], 0.) if abs(n[0]) > .3 else n)
    s, o = 0., b._insel()
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        l, t = math.dist(p, q), 0.
        for (o0, y0), (o1, y1) in zip(prof, prof[1:]):
            h = math.hypot(o1 - o0, y1 - y0); W = lambda P, v, d, y: (P[0] + v[0] * d, y, P[1] + v[1] * d)
            b.viereck(W(p, V[i], o0, y0), W(q, V[i + 1], o0, y0), W(q, V[i + 1], o1, y1), W(p, V[i], o1, y1), mat, [(o + s, t), (o + s + l, t), (o + s + l, t + h), (o + s, t + h)]); t += h
        s += l


def dreh(b, prof, cx, cz, n, mat, y0=0.):
    """Drehkörper; ein Boden, der im Mittelpunkt beginnt, wird als Vieleck nach unten geschlossen"""
    if prof[0][0] == 0:
        r, y = prof[1]; b.flaeche([(cx + r * math.sin(2 * math.pi * i / n), y0 + y, cz + r * math.cos(2 * math.pi * i / n)) for i in range(n)][::-1], mat); prof = prof[1:]
    b.dreh(prof, cx, cz, n, mat, y0=y0)


def stange(b, p, q, d, mat, n=3, spitze=0., kappe=''):
    """Dünner Stab zwischen zwei beliebigen Punkten, auf Wunsch mit Speerspitze am Ende q. Mantel und Spitze sind in einem Stück abgewickelt: eine Insel je Stab"""
    p, q = np.array(p, float), np.array(q, float)
    L = float(np.linalg.norm(q - p)); ax = (q - p) / L
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    kr = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    o, w = b._insel(), d * math.sin(math.pi / n)
    hs = math.hypot(spitze, d / 2)
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + kr[i]), tuple(p + kr[j]), tuple(q + kr[j]), tuple(q + kr[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, L), (o + i * w, L)])
        if spitze:
            b.flaeche([tuple(q + kr[i]), tuple(q + kr[j]), tuple(q + ax * spitze)], mat, [(o + i * w, L), (o + (i + 1) * w, L), (o + (i + .5) * w, L + hs)])
    if 'q' in kappe:
        b.flaeche([tuple(q + k) for k in kr], mat)
    if 'p' in kappe:
        b.flaeche([tuple(p + k) for k in kr[::-1]], mat)


def gitter(b, pa, pb, y0, y1, n, mat='eisen', d=.024, holme=(.1, .92), sp=.09, kappe=''):
    """Speergitter von pa nach pb (x, z): n Stäbe mit Spitze, zwei Holme"""
    (xa, za), (xb, zb) = pa, pb
    for i in range(n):
        t = (i + .5) / n
        x, z = xa + (xb - xa) * t, za + (zb - za) * t
        stange(b, (x, y0, z), (x, y1 - sp if sp else y0 + (y1 - y0) * holme[-1], z), d, mat, spitze=sp)
    for t in holme:
        y = y0 + (y1 - y0) * t
        stange(b, (xa, y, za), (xb, y, zb), d * 1.3, mat, n=4, kappe=kappe)


def busch(b, c, r, mat, saat, n=9, m=5, blaetter=34, haengt=0., gr=.085, vorn=False, blueten=0, bluete='bluete', rb=.034, rispen=0):
    """Pflanze: unregelmäßiger Körper mit Laubbild, aus dem einzelne Blätter und Triebe herausstehen. haengt: Triebe fallen nach unten. vorn: hinten offen (steht an der Wand).
    blueten: so viele einzelne Blüten sitzen außen auf dem Laub (im Laubbild selbst verschwammen sie auf ein paar Meter Abstand mit dem Grün zu Braun); rispen: so viele aufrechte Blütenstände wie bei Lavendel"""
    z = random.Random(saat); cx, cy, cz = c; rx, ry, rz = r; o = b._insel(); w0, w1 = (-math.pi / 2, math.pi / 2) if vorn else (-math.pi, math.pi)
    wert = [[z.uniform(.66, 1.2) for _ in range(n + 1)] for _ in range(m + 1)]
    def P(i, j):
        t, w = math.pi * j / m, w0 + (w1 - w0) * i / n; k = wert[j][i % n if not vorn else i] if 0 < j < m else .9
        return (cx + rx * k * math.sin(t) * math.sin(w), cy - ry * k * math.cos(t), cz + rz * k * math.sin(t) * math.cos(w))
    um = (rx + rz) * (w1 - w0) / 2
    for j in range(m):
        for i in range(n):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; uv = [(o + um * (i + d) / n, math.pi * ry * (j + e) / m) for d, e in ((0, 0), (1, 0), (1, 1), (0, 1))]
            if j == 0:
                b.flaeche([q[0], q[2], q[3]], mat, [uv[0], uv[2], uv[3]])
            elif j == m - 1:
                b.flaeche([q[0], q[1], q[2]], mat, [uv[0], uv[1], uv[2]])
            else:
                b.viereck(*q, mat, uv)
    for i in range(blaetter):
        w, t = z.uniform(w0 * .95, w1 * .95), math.acos(z.uniform(-.85, .8)); d = np.array((math.sin(t) * math.sin(w), -math.cos(t), math.sin(t) * math.cos(w))); p = np.array(c) + d * np.array(r) * .92
        l = gr * z.uniform(.8, 1.7); zug_ = d + np.array((z.uniform(-.5, .5), z.uniform(-.3, .6) - haengt * z.uniform(.6, 2.2), z.uniform(-.2, .3))); zug_ /= np.linalg.norm(zug_); q = np.cross(zug_, d + np.array((.01, .3, .02))); q /= max(np.linalg.norm(q), 1e-6)
        if np.dot(np.cross(q, zug_), (0, .25, 1.)) < 0:
            q = -q
        br = l * z.uniform(.26, .40); e = p + zug_ * l; s_ = p + zug_ * l * .45
        if vorn and min(p[2], e[2]) < .01:
            continue
        b.viereck(tuple(p), tuple(s_ + q * br), tuple(e), tuple(s_ - q * br), mat)
    for i in range(blueten):   # gleichmäßig verteilt, vor allem oben und vorn
        w, t = w0 * .8 + (w1 - w0) * .8 * (i + z.uniform(.15, .85)) / blueten, math.acos(z.uniform(-.45, .85)); w = w if vorn else w * .72
        d = np.array((math.sin(t) * math.sin(w), math.cos(t), math.sin(t) * math.cos(w))); p = np.array(c) + d * np.array(r) * 1.06; q = np.cross((0, 1., 0), d); q /= max(np.linalg.norm(q), 1e-6); h = np.cross(d, q); g = rb * z.uniform(.8, 1.25)
        if p[2] < .02:
            continue
        w0_ = z.uniform(0, 1.2)
        b.flaeche([tuple(p + q * g * z.uniform(.8, 1.2) * math.cos(w0_ + j * 2 * math.pi / 5) + h * g * z.uniform(.8, 1.2) * math.sin(w0_ + j * 2 * math.pi / 5)) for j in range(5)], bluete)
    for i in range(rispen):   # aufrechte Ähren über dem Laub, schmale Rauten
        w, k = z.uniform(-math.pi, math.pi), math.sqrt(z.uniform(0, 1)) * .95; p = np.array((cx + rx * k * math.sin(w), cy + ry * math.sqrt(max(0, 1 - k * k)) * .92, cz + rz * k * math.cos(w))); l = rb * z.uniform(3.2, 5.); s_ = np.array((math.sin(w) * k * .55, 1., math.cos(w) * k * .55)); s_ /= np.linalg.norm(s_); d = z.uniform(-.7, .7); q = np.array((math.cos(d), 0, -math.sin(d))) * rb * z.uniform(.42, .60)
        b.viereck(tuple(p + s_ * l * .1), tuple(p + s_ * l * .55 + q), tuple(p + s_ * l * 1.2), tuple(p + s_ * l * .55 - q), bluete)


# ---------- Prüfen ohne Backen ----------
def probe(K, pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander: zum Prüfen von Form und Farbe, ohne zu backen"""
    from mathutils import Vector
    sc = K.sc; teile = [t for t in K.teile if not nur or t.name in nur]; gr = [t.grenzen() for t in teile]
    cw = max(hi[0] - lo[0] + (hi[2] - lo[2]) * .5 for lo, hi in gr) + .35; ch = max(hi[1] - lo[1] for lo, hi in gr) + .55; sp = max(1, math.ceil(math.sqrt(len(teile) * ch / cw * 16 / 9))); obs = []
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0); obs.append(ob); lo, hi = gr[i]; ob.location = ((i % sp) * cw - (lo[0] + hi[0]) / 2, 0, -(i // sp) * ch - lo[1])
    zl = -(-len(teile) // sp); w = sc.world; w.use_nodes = True
    if 'Sky Texture' not in w.node_tree.nodes:
        sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R(48); sky.sun_rotation = R(205); sky.sun_intensity = .35
        w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'; mitte = np.array(((sp - 1) * cw / 2, 0, -(zl - 1) * ch / 2 + ch / 2 - .25)); cam.data.ortho_scale = max(sp * cw, zl * ch * 16 / 9) * 1.03
    richt = Vector((.42, -1, .22)).normalized(); cam.location = Vector(mitte) + richt * 60; cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.exposure = -1.2; sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True); print('Probe:', pfad, ' '.join('%d:%s' % (i, t.name) for i, t in enumerate(teile)))
    for ob in obs + [cam]:
        bpy.data.objects.remove(ob)


def flaechen(K):
    """Druckt, wie viel Oberfläche jedes Teil und jedes Material in den Atlas bringt (mit der Dichte gewichtet), und die Dreiecke"""
    mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}; jem, ges, flach = {}, 0., 0.
    for t in K.teile:
        v, roh_, gew = np.array(t.v, float), 0., 0.
        for idx, m, _ in t.f:
            q = v[idx]; fl = sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2; roh_ += fl; gew += fl * mi[m][1] ** 2; jem[mi[m][0]] = jem.get(mi[m][0], 0.) + fl * mi[m][1] ** 2
        ges += gew; lo, hi = t.grenzen()
        if not t.rolle.startswith(('dach', 'anbau')) or t.meta.get('fern'):
            flach += (hi[0] - lo[0]) * (hi[1] - lo[1])
        print('  %-20s %6.1f m2  gewichtet %5.1f  %4d Dreiecke  Kasten %.2f x %.2f x %.2f' % (t.name, roh_, gew, sum(len(f[0]) - 2 for f in t.f), hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('Gewichtete Fläche zusammen %.1f m2: bei 62 %% Füllung %.0f Punkte je Meter im 2048er Atlas; flach %.0f m2: etwa %.0f Punkte je Meter' % (ges, 2048 * math.sqrt(.62 / ges), flach, K.flach * math.sqrt(.8 / flach)))
    print('Dreiecke zusammen', sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile), 'in', len(K.teile), 'Teilen')


def pruefen(K, a, marke=''):
    """RAMPE_PROBE=2: nur Flächen und Dreiecke; 1: rohe Teile rendern, RAMPE_NUR=name,name/name wählt Gruppen"""
    flaechen(K)
    for m in K.mats.values():   # das Leuchten trägt beim Backen nur den Glasanteil: im Probebild stört es
        for nd in m['mat'].node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED':
                nd.inputs['Emission Strength'].default_value = 0
    if os.environ.get('RAMPE_PROBE') == '1':
        for i, nur in enumerate((os.environ.get('RAMPE_NUR') or '').split('/')):   # mehrere Gruppen, mit / getrennt: jede bekommt ihr Bild
            probe(K, a[2].replace('.png', '_%s%d.png' % (marke, i)), nur.split(',') if nur else None)
    sys.exit(0)


# ---------- Backen in einem Zug ----------
def verbund(K, obs):
    """Alle Teile als ein Netz zum Backen. Jeder Punkt bekommt genau eine Lichtrichtung: Cycles kennt je Punkt nur eine, und wo sich Flächen verschiedener Richtung
    berühren (Pfeiler und Leibung, Platte und Fuge), lagen sonst auf ebenen Flächen gebackene Farbverläufe und helle Kanten (wie Mal._backnetz in mark.py)"""
    ps, ls_, vi, st, mi, nr, uvs, lo = [], [], [], [], [], [], {}, []; nv = nl = 0
    for o in obs:
        me = o.data; L, F, V = len(me.loops), len(me.polygons), len(me.vertices)
        lv = np.empty(L, np.int32); me.loops.foreach_get('vertex_index', lv); cn = np.empty(L * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
        co = np.empty(V * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        _, erst, neu = np.unique(np.concatenate([lv[:, None], np.round(cn * 250).astype(np.int64)], 1), axis=0, return_index=True, return_inverse=True)
        p = co[lv[erst]]; lo.append(p); ps.append(p + np.array(o.location, np.float32)); vi.append(neu.ravel().astype(np.int32) + nv); nr.append(cn)
        a = np.empty(F, np.int32); me.polygons.foreach_get('loop_start', a); st.append(a + nl); a = np.empty(F, np.int32); me.polygons.foreach_get('material_index', a); mi.append(a)
        for u in me.uv_layers:
            a = np.empty(L * 2, np.float32); u.data.foreach_get('uv', a); uvs.setdefault(u.name, []).append(a)
        nv += len(erst); nl += L
    m = bpy.data.meshes.new('verbund'); m.vertices.add(nv); m.vertices.foreach_set('co', np.concatenate(ps).ravel()); m.loops.add(nl); m.loops.foreach_set('vertex_index', np.concatenate(vi))
    n = sum(len(a) for a in st); m.polygons.add(n); m.polygons.foreach_set('loop_start', np.concatenate(st))
    for x in obs[0].data.materials:
        m.materials.append(x)
    m.polygons.foreach_set('material_index', np.concatenate(mi)); m.polygons.foreach_set('use_smooth', np.ones(n, bool)); m.update(calc_edges=True)
    aktiv = obs[0].data.uv_layers.active.name
    for name, a in uvs.items():
        assert len(a) == len(obs), name; m.uv_layers.new(name=name).data.foreach_set('uv', np.concatenate(a))
    m.uv_layers.active = m.uv_layers[aktiv]; m.uv_layers[aktiv].active_render = True
    m.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.concatenate(lo).ravel()); m.normals_split_custom_set(np.concatenate(nr).tolist())
    o = bpy.data.objects.new('verbund', m); K.sc.collection.objects.link(o); return o


def verbunden_backen(K):
    """Blender backt gewählte Objekte eines nach dem anderen und richtet dafür jedes Mal die ganze Szene neu ein: bei über 50 Teilen kostet das
    ein Vielfaches der Rechenzeit. Darum backen hier alle Teile als ein verbundenes Abbild in einem Zug; die Abwicklung ist dieselbe, das Ergebnis auch. Die Materialien rechnen im Raum des einzelnen Teils (Schrift,
    Türfelder): das Abbild trägt diesen Ort je Ecke als Zahl mit, und die Materialien lesen ihn für die Dauer des Backens von dort"""
    einzeln = K._backe

    def backe(art, bild, proben, obs, aktiv=None, rand=8, **kw):
        if not aktiv:   # leer anfangen: neue Bilder sind schwarz mit voller Deckung, dann hält saum() alles für gebacken, und der schwarze Grund mischt sich in jede Kante (helle Bögen im Glas, dunkle Ränder in der Ferne)
            bild.pixels.foreach_set(np.zeros(bild.size[0] * bild.size[1] * 4, np.float32))
        if len(obs) < 2:
            return einzeln(art, bild, proben, obs, aktiv=aktiv, rand=rand, **kw)
        for o in bpy.context.selected_objects:
            o.select_set(False)
        ein, um = verbund(K, obs), []; ein.select_set(True); bpy.context.view_layer.objects.active = ein
        for o in obs:
            o.hide_render = True
        for m in K.mats.values():
            t = m['mat'].node_tree
            for l in list(t.links):
                if l.from_node.type == 'TEX_COORD' and l.from_socket.identifier == 'Object':
                    at = t.nodes.get('LOKAL')
                    if not at:
                        at = t.nodes.new('ShaderNodeAttribute'); at.name = 'LOKAL'; at.attribute_name = 'lokal'
                    von, zu_ = l.from_node.name, (l.to_node.name, list(l.to_node.inputs).index(l.to_socket)); t.links.remove(l); t.links.new(at.outputs['Vector'], t.nodes[zu_[0]].inputs[zu_[1]]); um.append((t, von, zu_))
        try:
            einzeln(art, bild, proben, [ein], aktiv=aktiv, rand=rand, **kw)   # auch die flache Fernstufe (von allen Teilen auf ein Viereck je Teil) geht so in einem Zug
        finally:
            for t, von, zu_ in um:
                t.links.new(t.nodes[von].outputs['Object'], t.nodes[zu_[0]].inputs[zu_[1]])
            me = ein.data; bpy.data.objects.remove(ein); bpy.data.meshes.remove(me)
            for o in obs:
                o.hide_render = False
    K._backe = backe


# ---------- Aus Front, Auslage und Schild wird ein Geschäft ----------
LEER = False   # True: hinter den Scheiben einer Front liegt nichts (hochhaus), das flache Bild wird dort gefüllt, wo es leer ist; False: dort liegt eine dunkle Kammer (london)


def abbild(netz, achsen=(0, 1)):
    """Lage im Atlas als Funktion des Orts auf einer ebenen Fläche: uv = M * (x, y, 1)"""
    p = np.concatenate([netz['pos'][:, list(achsen)], np.ones((len(netz['pos']), 1))], 1); M, *_ = np.linalg.lstsq(p, netz['uv'], rcond=None); return M


def verbinde(name, netze, versatz):
    o, r = 0, {'name': name}; idx = []
    for n, v in zip(netze, versatz):
        idx.append(n['idx'].astype(np.uint32) + o); o += len(n['pos'])
    r.update(pos=np.concatenate([n['pos'] + np.array(v, np.float32) for n, v in zip(netze, versatz)]).astype(np.float32), idx=np.concatenate(idx), **{k: np.concatenate([n[k] for n in netze]) for k in ('nor', 'uv', 'col')}); return r


def scheiben(felder, ausl):
    """Schaufenster als Vierecke mit dem Ausschnitt der Auslage, ein Meter Auslage auf einem Meter Glas"""
    M = abbild(ausl); pos, nor, uv = [], [], []
    for ecken, (u0, v0, u1, v1) in felder:
        e = np.array(ecken, np.float32); n = np.cross(e[1] - e[0], e[3] - e[0]); pos += list(e); nor += [n / np.linalg.norm(n)] * 4; uv += [np.array((u, v, 1.)) @ M for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    k = len(felder); col = np.zeros((4 * k, 4), np.uint8); col[:, 3] = 255
    return {'pos': np.array(pos, np.float32), 'nor': np.array(nor, np.float32), 'uv': np.array(uv, np.float32), 'col': col, 'idx': np.concatenate([np.array((0, 1, 2, 0, 2, 3)) + 4 * i for i in range(k)]).astype(np.uint32)}


def geschaefte(K, bilder, laeden, felder_, neben, ys):
    """Setzt die Läden zusammen und legt die flachen Bilder aller Teile in einen neuen Bogen. laeden: [(Name, Front, Auslage, Schild, [weitere Teile], {Angaben})]; felder_: {Front: Scheiben};
    neben: Namensanfänge der Teile, die nur Zutat sind; ys: Unterkante des Schilds je Front. Gibt Angaben und Netze zurück"""
    F = K.flach; nach = {t.name: t for t in K.teile}; netze, info, felder = {}, [], []
    ort = lambda t: [int(round(v * F)) for v in t.flach]
    hol = lambda t: {k: x[ort(t)[1]:ort(t)[3], ort(t)[0]:ort(t)[2]].copy() for k, x in bilder.items()}
    for t in K.teile:
        if t.name.startswith(neben):
            continue
        netze[t.name] = K._netz(t); e = {'name': t.name, 'rolle': t.rolle, 'kasten': [round(float(v), 3) for v in (*t.lo, *t.hi)], 'dreiecke': len(netze[t.name]['idx']) // 3, **t.meta}; info.append(e)
        if hasattr(t, 'flach'):
            felder.append((e, hol(t)))
    for name, front, ausl, schild, extra, angaben in laeden:
        f, s, au = nach[front], nach.get(schild), nach[ausl]; YS = ys.get(front, 0) if isinstance(ys, dict) else ys; stuecke, orte = [K._netz(f), scheiben(felder_[front], K._netz(au))], [(0, 0, 0)] * 2
        if s:
            stuecke.append(K._netz(s)); orte.append((0, YS, 0))
        netze[name] = verbinde(name, stuecke + [K._netz(nach[x]) for x in extra], orte + [nach[x].meta.get('versatz', (0, 0, 0)) for x in extra])
        b, qa = hol(f), hol(au); h, w = b['fc'].shape[:2]; px = w / (f.hi[0] - f.lo[0]); dunkel = b['fc'][:, :, 3] < .5 if LEER else b['fc'][:, :, :3].max(2) < .30; ganz = lambda v, o: int(round((v - o) * px))
        for ecken, (u0, v0, u1, v1) in felder_[front]:   # nur die Scheiben, die nach vorn schauen; Sprossen davor bleiben stehen
            if abs(ecken[0][2] - ecken[1][2]) > .01:
                continue
            x0, x1, y0, y1 = max(0, ganz(ecken[0][0], f.lo[0])), min(w, ganz(ecken[1][0], f.lo[0])), max(0, ganz(ecken[0][1], f.lo[1])), min(h, ganz(ecken[2][1], f.lo[1])); m = dunkel[y0:y1, x0:x1]
            iy = np.clip(np.round((v0 - au.lo[1] + np.arange(y1 - y0) / max(1, y1 - y0) * (v1 - v0)) * px).astype(int), 0, qa['fc'].shape[0] - 1); ix = np.clip(np.round((u0 - au.lo[0] + np.arange(x1 - x0) / max(1, x1 - x0) * (u1 - u0)) * px).astype(int), 0, qa['fc'].shape[1] - 1)
            for k in b:
                b[k][y0:y1, x0:x1][m] = qa[k][iy][:, ix][m]
        if s:
            qs = hol(s); x0, y0 = ganz(s.lo[0], f.lo[0]), ganz(YS, f.lo[1])
            for k in b:
                z = b[k][y0:y0 + qs[k].shape[0], x0:x0 + qs[k].shape[1]]; z[:] = qs[k][:z.shape[0], :z.shape[1]]
        for x in extra:   # Blumenampeln und anderes decken nur, wo etwas ist
            t = nach[x]
            if not hasattr(t, 'flach'):
                continue
            q = hol(t); x0, y0 = ganz(t.lo[0], f.lo[0]), ganz(t.lo[1], f.lo[1]); xa, ya = max(0, -x0), max(0, -y0); m = q['fc'][ya:, xa:, 3] > .5
            for k in b:
                z = b[k][max(0, y0):max(0, y0) + m.shape[0], max(0, x0):max(0, x0) + m.shape[1]]; mm = m[:z.shape[0], :z.shape[1]]; z[mm] = q[k][ya:, xa:][:z.shape[0], :z.shape[1]][mm]
        e = {'name': name, 'rolle': f.rolle, 'kasten': [round(float(v), 3) for v in (*f.lo, *f.hi)], 'dreiecke': len(netze[name]['idx']) // 3, **f.meta, **angaben}; info.append(e); felder.append((e, b))
    # Bogen neu packen, höchste zuerst: Regalreihen, 4 Punkte Rand aus den eigenen Kanten
    felder.sort(key=lambda x: -x[1]['fc'].shape[0]); B, x, y, zeile, plan = 2048, 0, 0, 0, []
    for e, b in felder:
        h, w = b['fc'].shape[:2]
        if x + w + 8 > B:
            x, y, zeile = 0, y + zeile, 0
        plan.append((x + 4, y + 4)); x += w + 8; zeile = max(zeile, h + 8)
    H = -(-(y + zeile) // 8) * 8; neu = {k: np.zeros((H, B, v.shape[2]), np.float32) for k, v in bilder.items()}; neu['fn'][:] = (.5, .5, 1.)
    for (e, b), (x, y) in zip(felder, plan):
        h, w = b['fc'].shape[:2]; e['flach'] = [round(v, 5) for v in (x / B, y / H, (x + w) / B, (y + h) / H)]
        for k in neu:
            r = np.pad(b[k], ((4, 4), (4, 4), (0, 0)), mode='edge')
            if k == 'fc':
                r[:4, :, 3] = r[-4:, :, 3] = 0; r[:, :4, 3] = r[:, -4:, 3] = 0
                if e.get('voll') or e['rolle'] in ('sims', 'band', 'sockel', 'lauf', 'krone'):
                    r[4:-4, :4, 3] = b[k][:, :1, 3]; r[4:-4, -4:, 3] = b[k][:, -1:, 3]
            neu[k][y - 4:y + h + 4, x - 4:x + w + 4] = r
    print('Flacher Bogen %d x %d, %.0f Punkte je Meter' % (B, H, px)); return info, netze, neu


def backe_mit_laeden(K, marke, laeden, felder_, neben, ys):
    """Wie Bausatz.fertig, aber mit Läden. Schreibt alle Bilder und legt Angaben und Netze aller Teile als <marke>.json und <marke>.npz ab: Vorlage für Spielarten und Regeländerungen, wird nicht ausgeliefert"""
    gefangen, echt = {}, rampe.schreibe

    def abfangen(pfad, bild, qual=90):
        """Die flachen Bilder gehen erst nach dem Zusammensetzen der Läden auf die Platte"""
        n = os.path.basename(pfad)[len(K.name) + 1:].split('.')[0]
        if n in ('n', 'n_k', 'fn'):   # Splitter, die kein Backstrahl traf, und der leere Grund: eben statt schwarz, sonst stehen dort dunkle Striche
            bild = bild.copy(); bild[bild[:, :, 2] < .45, :3] = (.5, .5, 1.)
        if n in ('fc', 'fn', 'form'):
            gefangen[n] = bild.copy()
        elif n not in ('fc_k', 'form_k'):
            echt(pfad, bild, qual)
    verbunden_backen(K); rampe.schreibe = abfangen; K.fertig(None); rampe.schreibe = echt
    info, netze, flach_ = geschaefte(K, gefangen, laeden, felder_, neben, ys); js = json.load(open(os.path.join(K.aus, K.name + '.json'), encoding='utf-8')); js['teile'] = info
    for kurz, q in (('fc', 88), ('fn', 92), ('form', 90)):
        x = flach_[kurz]; schreibe(os.path.join(K.aus, '%s_%s.webp' % (K.name, kurz)), x, q)
        if kurz != 'fn':
            klein, qk = (maske_halb(x), 100) if kurz == 'form' else (halb(x), q)   # die Farbmaske darf weder gemittelt noch verlustbehaftet gespeichert werden (siehe maske_halb)
            schreibe(os.path.join(K.aus, '%s_%s_k.webp' % (K.name, kurz)), klein, qk)
    json.dump(js, open(os.path.join(K.aus, marke + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    np.savez_compressed(os.path.join(K.aus, marke + '.npz'), **{n + '/' + k: v for n, d in netze.items() for k, v in d.items() if k != 'name'})
    for e in ('.json', '.glb'):
        os.remove(os.path.join(K.aus, K.name + e))
    return js, netze


def lade_vorlage(K, marke):
    """Liest, was backe_mit_laeden abgelegt hat; Rolle und Angaben der Teile kommen aus dem Skript, Maße und Bildausschnitte aus dem letzten Backen"""
    js = json.load(open(os.path.join(K.aus, marke + '.json'), encoding='utf-8')); z = np.load(os.path.join(K.aus, marke + '.npz')); netze = {}
    for s in z.files:
        n, k = s.rsplit('/', 1); netze.setdefault(n, {'name': n})[k] = z[s]
    for t in K.teile:
        for e in js['teile']:
            if e['name'] == t.name:
                e.update(rolle=t.rolle, **t.meta)
    return js, netze


def spielart(K, js, netze, name, liste, regeln, kacheln):
    """liste: [(Teilname, {Angaben, die für diese Spielart anders sind; None löscht eine Angabe})]. Ein Teil darf mehrfach vorkommen (etwa als eg und og)"""
    nach = {t['name']: t for t in js['teile']}; teile = []
    for tn, anders in liste:
        t = {**nach[tn], **anders}; teile.append({k: v for k, v in t.items() if v is not None})
    namen = {t['name'] for t in teile}; rampe.schreibe_glb(os.path.join(K.aus, name + '.glb'), [netze[n] for n in netze if n in namen])
    r = {**js, 'name': name, 'regeln': regeln, 'teile': teile, 'kacheln': {k: js['kacheln'][k] for k in kacheln}}
    json.dump(r, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in {t['name']: t for t in teile}.values())))
