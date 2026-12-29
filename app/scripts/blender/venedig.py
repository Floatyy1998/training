# Bausatz Venedig, drei Spielarten. Jede hat ihr eigenes Modell und ihren eigenen Atlas (sonst reichten die Punkte je Meter nicht); die Kacheln für Wände und Dach teilen sie sich.
#   VENEDIG=venedig  (Vorgabe) einfache Wohnhäuser in Cannaregio, Castello, Dorsoduro: verwitterter Putz in Creme, Ocker, Rosa und Rot, ein Teil in Ziegel; schlichte Rechteckfenster mit Steinrahmen und
#                    dunkelgrünen oder braunen Läden (Lamellen und glatte Bretter), nur an jedem sechsten Haus edlere Fenster, selten ein Balkon; unten Läden, Haustüren, vergitterte und zugemauerte Fenster; Fallrohre, Leitungen, Wäsche.
#   VENEDIG=palazzo  Palazzi am Kanal: breite Felder, in der Mitte des ersten und zweiten Geschosses eine 4 m breite Fenstergruppe mit Balkon (fünf Formen, je Haus eine), daneben Einzelfenster, oben kleine glatte Fenster, Wassertor.
#   VENEDIG=burano   Fischerhäuser auf Burano und Mazzorbo: niedrige Geschosse in kräftigen, gleichmäßigen Farben bis zum Boden, weiß gestrichene Rahmen, glatte Holzläden, Türen mit gestreiftem Vorhang, Geranien.
# Den Kacheln gehört je ein Lauf (KACHEL_VON): venedig schreibt Putz, Ziegel und Dach, palazzo die Steinquader, burano den glatten Putz.
# Aufruf: VENEDIG=palazzo blender -b --factory-startup -P venedig.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_PROBE=kachel: nur die Kacheln schreiben und ihre Helligkeit und Streuung drucken
# RAMPE_PROBE=waren: nur die Schaufenster-Auslagen neu rendern (sonst nur, wenn sie fehlen)
# RAMPE_PROBE=1: nur die rohen Teile mit ihren Materialien rendern (RAMPE_NUR=name,name/name,...: je Gruppe ein Bild), RAMPE_PROBE=2: nur Flächen und Dreiecke drucken,
# RAMPE_REGELN=1: nur die Regelsätze neu schreiben (Teile und Bilder bleiben, wie sie zuletzt gebacken wurden)
import bmesh, bpy, json, math, os, sys
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb, pixel


def _insel(self):
    """Eigener Platz im UV-Raum je Kasten, je Teil neu gezählt: der Zähler in rampe.py läuft in Schritten von 500 über alle Teile, bei vielen Stäben reichen 32 Bit dann nicht mehr für 2 cm"""
    self._n = getattr(self, '_n', 0) + 1
    return self._n * 16.


rampe.Bau._insel = _insel
R = math.radians
a = argumente()
ART = os.environ.get('VENEDIG') or 'venedig'
NAME = {'venedig': 'venedig', 'palazzo': 'venedig_palazzo', 'burano': 'venedig_burano'}[ART]
PAL, BUR = ART == 'palazzo', ART == 'burano'
PROBE = os.environ.get('RAMPE_PROBE')
REGELN = bool(os.environ.get('RAMPE_REGELN'))
NEBEN = os.path.dirname(os.path.abspath(a[1]))      # Hilfsbilder (Schrift, Auslagen) liegen neben dem Ausgabeordner, sie werden nicht ausgeliefert
WORTE = [['MASCHERE', "VETRI D'ARTE", 'PANIFICIO', 'OSTERIA', 'BÀCARO', 'ALIMENTARI', 'MERLETTI', 'LEGATORIA'],   # allgemeine Wörter, keine Marken
         ['CALLE DEL FORNO', 'CORTE DEL POZZO', 'RIO TERÀ', 'PER RIALTO', '2417', '731', '1058', 'VINO'],
         ['5246', '389', '3104', '4912', '67', '2860', '1573', '412'],
         ['4275', '948', '6093', '1326', '3589', '276', '5710', '2031'],
         ['58', '1187', '4406', '723', '3365', '5021', '194', '2698'],
         ['6340', '845', '1719', '3952', '507', '2253', '4688', '136']]
WAREN = ['masken', 'glas', 'brot', 'wein', 'feinkost', 'spitze', 'papier', 'raum']      # je vier auf einem Bogen
SCHRIFT = [os.path.join(NEBEN, 'venedig_schrift%d.png' % i) for i in range(len(WORTE))]
WAREBILD = [os.path.join(NEBEN, 'venedig_waren%d.png' % i) for i in range(2)]


# ---------- Hilfsbild 1: alle Wörter ----------
def schriftbogen(pfad, worte):
    """Ein quadratisches Bild mit allen Wörtern untereinander (weiß auf schwarz, jedes Feld 8:1); die Schilder holen sich ihr Feld daraus"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(worte)
    noto = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'NotoSansHebrew-Regular.woff2'))   # Noto Sans samt lateinischem Alphabet; liegt Blender bei
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(worte):
        c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.font = noto; c.size = 1; c.space_character = 1.12; c.materials.append(m)
        o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [p[0] for p in o.bound_box], [p[1] for p in o.bound_box]
        s = min(7.3 / max(max(xs) - min(xs), .01), .66 / max(max(ys) - min(ys), .01))
        o.scale = (s, s, s); o.location = (-(min(xs) + max(xs)) / 2 * s, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * s, 0)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)):   # fetter durch versetzte Abzüge
            q = o.copy(); q.location = (o.location.x + dx * .015 * s, o.location.y + dy * .015 * s, 0); sc.collection.objects.link(q)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 8; cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1024, 1024; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


# ---------- Hilfsbild 2: Auslagen. Kleine Schaukästen aus echten Körpern, von vorn fotografiert; das Bild klebt später hinter der Ladenscheibe ----------
class Kasten:
    """Schaukasten 1,9 m breit und hoch, .5 m tief: Rückwand, Böden, Licht und Ware. x nach rechts (-.95 bis .95), y nach oben (0 bis 1,9), z nach vorn (-.5 bis 0)"""

    def __init__(self, wand, seite=None, licht=26., warm=(1., .80, .56)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.sc = bpy.context.scene
        self.m, self.rs = {}, np.random.RandomState(7)
        self.quader(-1.3, -.3, -.56, 1.3, 2.2, -.50, self.mat(wand, .8))
        for s in (-1, 1):
            self.quader(min(s * .98, s * 1.05), -.3, -.5, max(s * .98, s * 1.05), 2.2, .0, self.mat(seite or wand, .8))
        for x in (-.55, 0, .55):
            l = bpy.data.lights.new('l', 'AREA'); l.energy = licht; l.color = warm; l.size = .3
            o = bpy.data.objects.new('l', l); o.location = (x, -.05, 2.05); o.rotation_euler = (R(-16), 0, 0); self.sc.collection.objects.link(o)
        l = bpy.data.lights.new('f', 'AREA'); l.energy = licht * .9; l.color = (1., .93, .84); l.size = 1.6
        o = bpy.data.objects.new('f', l); o.location = (.4, -2.6, 1.7); o.rotation_euler = (R(78), 0, R(8)); self.sc.collection.objects.link(o)

    def mat(self, farbe, rau=.5, metall=0., muster=None, f2=None, mass=8., leuchten=0.):
        s = (tuple(farbe), rau, metall, muster, f2, mass, leuchten)
        if s in self.m:
            return self.m[s]
        m = bpy.data.materials.new('w'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*farbe, 1); b.inputs['Roughness'].default_value = rau; b.inputs['Metallic'].default_value = metall
        if leuchten:
            b.inputs['Emission Color'].default_value = (*farbe, 1); b.inputs['Emission Strength'].default_value = leuchten
        if muster:
            co = nt.nodes.new('ShaderNodeTexCoord')
            if muster == 'rauschen':
                t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = mass; t.inputs['Detail'].default_value = 4; w = t.outputs[0]
            elif muster == 'marmor':        # gezogenes Marmorpapier
                t = nt.nodes.new('ShaderNodeTexWave'); t.inputs['Scale'].default_value = mass; t.inputs['Distortion'].default_value = 9; t.inputs['Detail'].default_value = 3; w = t.outputs[1]
            elif muster == 'spitze':        # Klöppelspitze: Löcher in Ringen und Blütenblättern um die Drehachse; mass = Ringe je Meter
                def rech(op, a, c=None):
                    q = nt.nodes.new('ShaderNodeMath'); q.operation = op
                    for i, v in enumerate((a, c)):
                        if v is None:
                            continue
                        if isinstance(v, (int, float)):
                            q.inputs[i].default_value = v
                        else:
                            nt.links.new(v, q.inputs[i])
                    return q.outputs[0]
                xyz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co.outputs['Object'], xyz.inputs[0])
                px, py = xyz.outputs[0], xyz.outputs[1]
                rad = rech('SQRT', rech('ADD', rech('MULTIPLY', px, px), rech('MULTIPLY', py, py))); win = rech('ARCTAN2', py, px)
                ringe = rech('SINE', rech('MULTIPLY', rad, mass * 2 * math.pi)); blatt = rech('SINE', rech('MULTIPLY', win, 28.)); gross = rech('ABSOLUTE', rech('SINE', rech('MULTIPLY', win, 6.)))
                w = rech('ADD', rech('MULTIPLY', rech('MULTIPLY', ringe, blatt), .55), rech('MULTIPLY', gross, .42))
            else:                           # punkte
                t = nt.nodes.new('ShaderNodeTexVoronoi'); t.inputs['Scale'].default_value = mass; w = t.outputs[0]
            if muster != 'spitze':
                nt.links.new(co.outputs['Object'], t.inputs['Vector'])
            r = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(w, r.inputs[0]); r.inputs[1].default_value = .35; r.inputs[2].default_value = .65
            x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; nt.links.new(r.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*farbe, 1); x.inputs[7].default_value = (*(f2 or (0, 0, 0)), 1)
            nt.links.new(x.outputs[2], b.inputs['Base Color'])
        self.m[s] = m
        return m

    def leg(self, me, mat, ort=(0, 0, 0), dreh=(0, 0, 0), mass=(1, 1, 1), glatt=True):
        for p in me.polygons:
            p.use_smooth = glatt
        me.materials.append(mat)
        o = bpy.data.objects.new('t', me); o.location = (ort[0], -ort[2], ort[1]); o.rotation_euler = dreh; o.scale = mass; self.sc.collection.objects.link(o)
        return o

    def quader(self, x0, y0, z0, x1, y1, z1, mat):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.); me = bpy.data.meshes.new('q'); bm.to_mesh(me); bm.free()
        return self.leg(me, mat, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mass=(x1 - x0, z1 - z0, y1 - y0), glatt=False)

    def kugel(self, x, y, z, rx, ry, rz, mat, dreh=(0, 0, 0)):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.); me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free()
        return self.leg(me, mat, (x, y, z), dreh, (rx, rz, ry))

    def dreh(self, x, y, z, prof, mat, kipp=(0, 0, 0), n=28):
        bm = bmesh.new(); ringe = [[bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), h)) for i in range(n)] for r, h in prof]
        for p, q in zip(ringe, ringe[1:]):
            for i in range(n):
                bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
        me = bpy.data.meshes.new('d'); bm.to_mesh(me); bm.free()
        return self.leg(me, mat, (x, y, z), kipp)

    def ring(self, x, y, z, r, d, mat, kipp=(0, 0, 0)):
        n, m = 24, 10; bm = bmesh.new()
        v = [[bm.verts.new(((r + d * math.cos(2 * math.pi * j / m)) * math.cos(2 * math.pi * i / n), (r + d * math.cos(2 * math.pi * j / m)) * math.sin(2 * math.pi * i / n), d * math.sin(2 * math.pi * j / m))) for j in range(m)] for i in range(n)]
        for i in range(n):
            for j in range(m):
                bm.faces.new((v[i][j], v[(i + 1) % n][j], v[(i + 1) % n][(j + 1) % m], v[i][(j + 1) % m]))
        me = bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free()
        return self.leg(me, mat, (x, y, z), kipp)

    def boeden(self, hoehen, mat, tief=.36, dick=.028):
        for y in hoehen:
            self.quader(-1.0, y - dick, -.5, 1.0, y, -.5 + tief, mat)

    def foto(self, pfad, n=512):
        sc = self.sc; cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); sc.collection.objects.link(cam); sc.camera = cam
        cam.location = (0, -5., 1.05); cam.rotation_euler = (R(90), 0, 0); cam.data.sensor_width = 36; cam.data.lens = 36 * 5. / 1.9; cam.data.shift_y = -.10 / 1.9
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.use_denoising = True; sc.render.resolution_x = sc.render.resolution_y = n; sc.view_settings.view_transform = 'Standard'
        p = bpy.context.preferences.addons['cycles'].preferences
        try:
            p.compute_device_type = 'OPTIX'; p.get_devices()
            for d in p.devices:
                d.use = d.type == 'OPTIX'
            sc.cycles.device = 'GPU'
        except Exception:
            pass
        sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.10, .11, .13, 1)
        sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


GOLD, WEISS, SCHWARZ = (.80, .50, .13), (.86, .84, .78), (.012, .012, .014)


def ware_masken(k):
    """Karnevalsmasken an dunkelrotem Samt und auf zwei Böden: ganze Gesichter, Halbmasken mit Federn, der Schnabel des Pestarztes"""
    holz = k.mat((.10, .05, .025), .5); k.boeden((.42, 1.0), holz)
    def maske(x, y, z, art, f, zier):
        haut = k.mat(f, .28, .0 if f in (WEISS, SCHWARZ) else .55); gold = k.mat(GOLD, .25, .9); auge = k.mat((.004, .003, .003), .9)
        voll = art in ('voll', 'schnabel')
        k.kugel(x, y, z, .105, .155 if voll else .085, .075, haut)
        for s in (-1, 1):
            k.kugel(x + s * .042, y + (.03 if voll else .0), z + .060, .024, .014, .022, auge, (0, R(-14 * s), 0))
            k.kugel(x + s * .042, y + (.055 if voll else .026), z + .056, .034, .008, .020, gold, (0, R(-14 * s), 0))
        if art == 'schnabel':
            k.dreh(x, y - .005, z + .05, [(.036, 0), (.030, .10), (.016, .22), (.002, .30)], haut, (R(112), 0, 0))
        else:
            k.kugel(x, y - (.004 if voll else .03), z + .075, .014, .036, .026, haut)
        if voll and art == 'voll':
            k.kugel(x, y - .078, z + .066, .030, .011, .014, k.mat((.45, .02, .03), .3))
        k.ring(x, y, z - .005, .108, .007, gold, (R(90), 0, 0)).scale = (1., 1.42 if voll else .80, 1.)
        if zier:
            fd = k.mat(zier, .7)
            for i in range(9):
                w = R(-62 + i * 15.5)
                k.kugel(x + math.sin(w) * .19, y + .06 + math.cos(w) * .19, z - .02, .021, .10, .006, fd, (0, w, 0))
            k.kugel(x, y + .105, z + .055, .020, .026, .014, k.mat((.02, .10, .42) if zier != (.02, .10, .42) else (.6, .02, .05), .1, .3))
    f = [WEISS, GOLD, (.42, .015, .03), SCHWARZ, (.05, .12, .36), WEISS, GOLD, (.08, .26, .18), WEISS, (.30, .06, .30), SCHWARZ, GOLD]
    z = [None, (.42, .02, .04), None, (.70, .66, .58), GOLD, (.02, .10, .42), None, (.60, .42, .08), (.35, .03, .32), None, (.55, .03, .04), None]
    art = ['voll', 'halb', 'voll', 'schnabel', 'halb', 'voll', 'voll', 'halb', 'schnabel', 'voll', 'halb', 'voll']
    n = 0
    for y, xs in ((1.62, (-.72, -.27, .20, .68)), (1.20, (-.70, -.24, .24, .70)), (.62, (-.70, -.24, .24, .70))):
        for x in xs:
            maske(x + (n % 3 - 1) * .015, y + (n % 2) * .02, -.44 if y != .62 else -.30, art[n], f[n], z[n]); n += 1
    for x, c in ((-.55, (.35, .02, .04)), (.05, (.03, .06, .22)), (.62, (.30, .22, .06))):
        k.kugel(x, .02, -.22, .30, .10, .16, k.mat(c, .75))      # Stoffe auf dem Boden der Auslage


def ware_glas(k):
    """Buntes Glas: Vasen, Schalen und Teller auf Glasböden vor heller Wand"""
    k.boeden((.40, .88, 1.34), k.mat((.55, .60, .60), .1), dick=.018)
    farben = [(.50, .01, .02), (.01, .10, .48), (.01, .30, .22), (.62, .20, .01), (.26, .02, .30), (.62, .42, .03), (.01, .30, .46), (.55, .06, .16)]
    formen = [[(.05, 0), (.085, .06), (.10, .13), (.06, .22), (.035, .27), (.055, .31)], [(.06, 0), (.045, .03), (.075, .14), (.09, .25), (.07, .31)],
              [(.05, 0), (.02, .02), (.02, .10), (.09, .15), (.13, .20), (.14, .21)], [(.045, 0), (.10, .05), (.11, .10), (.05, .15), (.02, .22), (.022, .33), (.04, .345)]]
    n = 0
    for y in (.0, .40, .88, 1.34):
        for i in range(7 if y else 6):
            c = farben[(n * 3 + int(y * 7)) % 8]; fo = formen[(n * 2 + i) % 4]; s = .95 + k.rs.rand() * .35
            x = -.80 + i * (.265 if y else .32) + (k.rs.rand() - .5) * .04
            if n % 5 == 3:       # stehender Teller
                k.dreh(x, y + .13, -.34, [(.0, 0), (.06, .004), (.13, .022), (.13, .028), (.05, .012), (.0, .012)], k.mat(c, .05, 0., 'ringe', farben[(n + 3) % 8], 16.), (R(78), 0, 0))
            else:
                k.dreh(x, y, -.30 + (n % 2) * .06, [(r * s, h * s) for r, h in fo], k.mat(c, .04, .1, 'rauschen' if n % 3 == 0 else None, farben[(n + 5) % 8], 9.))
            n += 1


def ware_brot(k):
    """Bäckerei: Laibe, Stangen, Kringel (bussolai) und Gebäck auf schrägen Holzbrettern, darüber Körbe"""
    holz = k.mat((.42, .25, .12), .6, 0., 'rauschen', (.30, .17, .08), 5.); k.boeden((.36, .80, 1.24), holz)
    kruste = [k.mat((.52, .25, .08), .6, 0., 'rauschen', (.74, .46, .19), 11.), k.mat((.38, .17, .055), .6, 0., 'rauschen', (.60, .33, .12), 9.), k.mat((.76, .52, .24), .6, 0., 'rauschen', (.58, .30, .10), 13.)]
    mehl = k.mat((.82, .72, .55), .8)
    for i in range(6):
        x = -.78 + i * .31; k.kugel(x, 1.33, -.28, .14, .09, .12, kruste[i % 3]); k.kugel(x, 1.405, -.26, .09, .012, .012, mehl, (0, R(20), R(30)))
    for i in range(15):
        k.kugel(-.84 + i * .12, .842, -.26, .052, .044, .21, kruste[i % 2], (0, 0, R((i % 3 - 1) * 6)))      # Stangen, Kopf nach vorn
    for i in range(11):
        k.kugel(-.66 + i * .125, .915, -.28, .050, .042, .20, kruste[(i + 1) % 3], (0, 0, R((i % 3 - 1) * 5)))
    for i in range(6):
        k.kugel(-.42 + i * .16, .985, -.30, .050, .042, .19, kruste[i % 2], (0, 0, R((i % 2) * 8 - 4)))
    for i in range(8):
        k.ring(-.80 + i * .23, .386, -.24, .072, .026, kruste[2], (R(4), 0, 0))
        k.ring(-.72 + i * .22, .445, -.40, .064, .024, kruste[2], (R(64), 0, 0))
    for i in range(12):
        k.kugel(-.84 + i * .152, .05, -.16, .062, .045, .05, k.mat([(.80, .62, .36), (.50, .10, .12), (.72, .50, .16), (.30, .14, .06)][i % 4], .35))
        k.kugel(-.80 + i * .15, .08, -.30, .062, .05, .05, k.mat([(.74, .50, .20), (.82, .76, .62), (.26, .12, .05)][i % 3], .4))
    for x in (-.5, .45):
        k.dreh(x, 1.62, -.30, [(.16, 0), (.21, .12), (.215, .13), (.19, .12), (.15, .02)], k.mat((.40, .24, .10), .8, 0., 'punkte', (.24, .13, .05), 40.))
        for i in range(5):
            k.kugel(x - .13 + i * .065, 1.80, -.30, .03, .16, .03, kruste[i % 2], (0, R(-16 + i * 8), 0))


def ware_wein(k):
    """Weinbar: Flaschenregale bis oben, unten liegende Fässer, auf dem mittleren Brett Gläser"""
    holz = k.mat((.17, .085, .035), .5, 0., 'rauschen', (.10, .05, .02), 6.); k.boeden((.62, .98, 1.34, 1.70), holz)
    form = [(.037, 0), (.038, .17), (.032, .205), (.014, .245), (.013, .30), (.016, .302), (.0, .305)]
    n = 0
    for y in (.62, .98, 1.34, 1.70):
        for i in range(19):
            if y == .98 and 6 < i < 12:
                continue
            x = -.88 + i * .098; c = [(.012, .035, .012), (.030, .010, .008), (.10, .075, .014), (.012, .028, .016)][int(k.rs.rand() * 4)]
            k.dreh(x, y, -.34, form, k.mat(c, .08), n=18)
            k.dreh(x, y + .055, -.34, [(.0385, 0), (.0385, .075)], k.mat([(.80, .74, .58), (.70, .62, .42), (.45, .04, .05), (.82, .80, .74)][n % 4], .7), n=18)
            k.dreh(x, y + .255, -.34, [(.0155, 0), (.0165, .05)], k.mat([(.35, .02, .04), (.45, .34, .08), (.03, .03, .03)][n % 3], .4), n=14); n += 1
    for i in range(6):
        k.dreh(-.24 + i * .095, .98, -.24, [(.030, 0), (.004, .008), (.004, .075), (.034, .11), (.036, .15), (.028, .18)], k.mat((.55, .58, .58), .05), n=18)
    fass = k.mat((.36, .19, .075), .55, 0., 'marmor', (.24, .12, .045), 5.); eisen = k.mat((.06, .06, .065), .4, .6)
    for x in (-.56, .06, .68):
        k.dreh(x, .28, -.46, [(.0, .40), (.215, .40), (.225, .42), (.235, .40), (.27, .15), (.27, .05), (.235, -.1)], fass, (R(90), 0, 0))
        for h in (.33, .22):
            k.dreh(x, .28, -.46, [(.249 if h > .3 else .266, h), (.247 if h > .3 else .268, h + .035)], eisen, (R(90), 0, 0))
        k.dreh(x, .15, -.05, [(.018, 0), (.018, .06), (.0, .06)], k.mat(GOLD, .3, .8), (R(90), 0, 0))


def ware_feinkost(k):
    """Feinkost: Salami und Schinken hängen oben, darunter Käselaibe, Gläser und Pasta"""
    k.boeden((.36, .74, 1.10), k.mat((.50, .33, .17), .55, 0., 'rauschen', (.38, .24, .11), 6.))
    k.dreh(-.95, 1.80, -.30, [(.012, 0), (.012, 1.9)], k.mat((.3, .3, .3), .3, .8), (0, R(90), 0), n=10)
    for i in range(13):
        x = -.86 + i * .143
        if i % 4 == 1:
            k.kugel(x, 1.52, -.30, .085, .20, .07, k.mat((.42, .15, .08), .45, 0., 'rauschen', (.60, .34, .20), 10.)); k.kugel(x, 1.33, -.30, .05, .09, .045, k.mat((.62, .46, .33), .5))
        else:
            k.kugel(x, 1.56, -.30, .036, .19 + (i % 3) * .02, .036, k.mat([(.34, .10, .07), (.55, .40, .33), (.24, .06, .05)][i % 3], .5, 0., 'rauschen', (.62, .50, .42), 24.))
    for i in range(6):
        c = [(.78, .55, .16), (.80, .68, .42), (.62, .34, .08)][i % 3]
        k.dreh(-.80 + i * .32, .74, -.30, [(.0, .0), (.125, .0), (.135, .05), (.125, .10), (.0, .10)], k.mat(c, .45, 0., 'rauschen', tuple(x * .8 for x in c), 7.))
        if i % 2:
            k.dreh(-.80 + i * .32, .84, -.30, [(.0, .0), (.09, .0), (.10, .035), (.09, .07), (.0, .07)], k.mat((.82, .76, .60), .5))
    for y in (.36, 1.10):
        for i in range(13):
            c = [(.50, .05, .02), (.24, .30, .05), (.66, .44, .08), (.12, .08, .05), (.70, .22, .03)][int(k.rs.rand() * 5)]
            k.dreh(-.86 + i * .143, y, -.30, [(.0, 0), (.050, 0), (.052, .13), (.046, .145)], k.mat(c, .1), n=18); k.dreh(-.86 + i * .143, y + .145, -.30, [(.050, 0), (.050, .025), (.0, .026)], k.mat((.70, .58, .30), .3, .5), n=18)
    for i in range(9):
        c = [(.78, .60, .28), (.06, .16, .40), (.72, .56, .24), (.50, .05, .05)][i % 4]
        k.quader(-.90 + i * .205, 0, -.28, -.74 + i * .205, .24 + (i % 3) * .03, -.18, k.mat(c, .5)); k.quader(-.875 + i * .205, .06, -.18, -.765 + i * .205, .15, -.177, k.mat((.84, .80, .68), .6))


def ware_spitze(k):
    """Spitzen: weiße Deckchen und Tücher mit Lochmuster vor dunkelblauem Stoff, zwei Schirme"""
    weiss = lambda mass, loch=(.20, .23, .33): k.mat((.86, .85, .80), .8, 0., 'spitze', loch, mass)
    netz = lambda mass: k.mat((.14, .17, .26), .8, 0., 'punkte', (.88, .87, .82), mass)
    k.boeden((.36,), k.mat((.62, .60, .54), .5))
    for x, y, r, m in ((-.62, 1.52, .26, 15.), (.02, 1.60, .20, 20.), (.62, 1.48, .28, 14.), (-.28, 1.12, .19, 21.), (.34, 1.06, .21, 19.)):
        k.dreh(x, y, -.47, [(.0, .012), (r * .55, .012), (r, .006), (r, .0)], weiss(m), (R(90), 0, 0), n=40)
        k.ring(x, y, -.465, r, .010, k.mat((.88, .87, .82), .8), (R(90), 0, 0))
    for x0, x1, y0, y1 in ((-.92, -.48, .40, 1.06), (.52, .94, .42, 1.02)):
        k.quader(x0, y0, -.47, x1, y1, -.46, netz(46.)); k.quader(x0, y0 - .02, -.462, x1, y0 + .05, -.455, k.mat((.88, .87, .82), .8))
    for x in (-.42, .30):
        k.dreh(x, .62, -.24, [(.30, .0), (.22, .09), (.10, .15), (.0, .17)], weiss(13., (.50, .49, .46)), (R(62), R(8), 0), n=16); k.dreh(x, .37, -.12, [(.009, 0), (.009, .3)], k.mat((.5, .32, .14), .5), n=8)
    for i in range(5):
        k.quader(-.92 + i * .38, .0, -.40, -.62 + i * .38, .05 + (i % 3) * .03, -.08, k.mat((.86, .84, .78), .9)); k.quader(-.92 + i * .38, .05 + (i % 3) * .03, -.40, -.62 + i * .38, .062 + (i % 3) * .03, -.07, netz(38.))


def ware_papier(k):
    """Buchbinderei: Hefte, Kästen und Rollen aus Marmorpapier"""
    k.boeden((.42, .86, 1.30), k.mat((.24, .13, .06), .5))
    paare = [((.05, .16, .40), (.80, .70, .45)), ((.46, .05, .06), (.82, .62, .30)), ((.05, .28, .20), (.84, .78, .60)), ((.60, .34, .06), (.24, .05, .04)), ((.28, .08, .30), (.80, .58, .60)), ((.02, .06, .16), (.62, .44, .14))]
    pap = lambda i: k.mat(paare[i % 6][0], .55, 0., 'marmor', paare[i % 6][1], 9. + i % 3 * 3.)
    n = 0
    for y in (0., .42, .86, 1.30):
        x = -.90
        while x < .80:
            w, h = .16 + k.rs.rand() * .12, .24 + k.rs.rand() * .08
            if n % 4 == 2:          # Stapel
                for j in range(4):
                    k.quader(x, y + j * .045, -.40, x + w + .05, y + .042 + j * .045, -.14, pap(n + j))
                w += .05
            else:                   # aufrecht, mit Lederrücken
                k.quader(x, y, -.33, x + w, y + h, -.30, pap(n)); k.quader(x - .004, y, -.335, x + .022, y + h, -.294, k.mat((.10, .05, .03), .4))
            x += w + .035; n += 1
    for i in range(7):
        k.dreh(-.80 + i * .26, 1.62, -.44, [(.0, .0), (.03, .0), (.03, .30), (.0, .30)], pap(i + 2), (R(8), R((i % 3 - 1) * 9), 0), n=16)


def ware_raum(k):
    """Blick in den Laden: Theke, Regal, Bilder, zwei Lampen"""
    holz = k.mat((.20, .10, .045), .5, 0., 'rauschen', (.12, .06, .025), 6.)
    k.quader(-1., 0, -.44, 1., .92, -.30, holz); k.quader(-1., .92, -.46, 1., .97, -.25, k.mat((.50, .46, .40), .3))
    for i in range(5):
        k.quader(-.90 + i * .38, .12, -.30, -.62 + i * .38, .80, -.285, k.mat((.26, .135, .06), .5))
    k.boeden((1.22, 1.52), holz, .16)
    for y in (1.22, 1.52):
        for i in range(12):
            c = [(.40, .06, .03), (.06, .12, .05), (.60, .46, .18), (.05, .05, .07), (.62, .58, .48)][int(k.rs.rand() * 5)]
            k.dreh(-.86 + i * .155, y, -.42, [(.0, 0), (.036, 0), (.036, .11 + k.rs.rand() * .06), (.014, .20), (.014, .23)], k.mat(c, .15), n=14)
    for x in (-.45, .42):
        k.dreh(x, 1.66, -.12, [(.13, 0), (.10, .07), (.03, .12), (.012, .13), (.012, .6)], k.mat((.05, .10, .06), .3)); k.kugel(x, 1.66, -.12, .055, .055, .055, k.mat((1., .80, .48), .5, leuchten=7.))


def warenbogen():
    """Rendert alle Auslagen und legt je vier auf ein quadratisches Bild"""
    grund = {'masken': ((.16, .012, .018), None, 30.), 'glas': ((.62, .60, .54), None, 22.), 'brot': ((.46, .30, .16), None, 26.), 'wein': ((.10, .055, .028), None, 30.),
             'feinkost': ((.56, .50, .38), None, 24.), 'spitze': ((.025, .045, .12), None, 30.), 'papier': ((.30, .20, .10), None, 28.), 'raum': ((.42, .28, .15), None, 16.)}
    n = 512
    bilder = []
    for w in WAREN:
        k = Kasten(*grund[w]); globals()['ware_' + w](k)
        pf = os.path.join(NEBEN, 'venedig_ware_%s.png' % w); k.foto(pf, n); bilder.append(pf)
    for i in range(2):
        bogen_ = np.zeros((2 * n, 2 * n, 3), np.float32)
        for j in range(4):
            bogen_[(j // 2) * n:(j // 2 + 1) * n, (j % 2) * n:(j % 2 + 1) * n] = lade(bilder[i * 4 + j])[:, :, :3]
        schreibe(WAREBILD[i], bogen_)


if not REGELN and PROBE not in ('2', 'kachel'):
    for pf, wo in zip(SCHRIFT, WORTE):
        if not os.path.exists(pf):          # die Wörter ändern sich nie: neu nur, wenn die Bilder fehlen
            schriftbogen(pf, wo)
    if PROBE == 'waren' or not all(os.path.exists(p) for p in WAREBILD):     # die Auslagen ändern sich selten: neu nur mit RAMPE_PROBE=waren
        warenbogen()
        if PROBE == 'waren':
            sys.exit(0)

K = Bausatz(NAME, a[0], a[1])
K.quellen['NotoSans'] = {'id': 'NotoSans', 'quelle': 'https://github.com/notofonts/hebrew', 'lizenz': 'SIL OFL 1.1 (liegt Blender bei; nur das gerenderte Schriftbild der Schilder ist im Atlas, die Schrift selbst wird nicht ausgeliefert)'}
BILD = [bpy.data.images.load(pf) for pf in SCHRIFT] if not REGELN and PROBE not in ('2', 'kachel') else []
WBILD = [bpy.data.images.load(pf) for pf in WAREBILD] if not REGELN and PROBE not in ('2', 'kachel') else []

# ---------- Materialien ----------
RUSS = (.085, .078, .068)
ALT = .14 if BUR else 1.                                # auf Burano wird jedes Jahr gestrichen: kaum Schmutz auf Rahmen, Läden und Türen


def holzfoto(k, hell):
    """Gestrichenes Holz, farblos: die Farbe kommt vom Haus. Auf Burano bleibt von der Maserung fast nichts übrig, sonst sähen weiße Läden wie Marmor aus"""
    c = k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(hell / max(x, .02)) for x in K._mittel('PaintedWood009C')))
    return k.mix(.88, c, (hell, hell, hell)) if BUR else c


if BUR:                                                 # weiß gestrichene Rahmen, Schwellen in hellem Stein
    K.farbton('stein', (.86, .855, .83), rau=.55, schmutz=.12, var=.03, dichte=.75)
    K.farbton('stein_g', (.70, .69, .65), rau=.7, schmutz=.35, var=.06, dichte=.5)
    K.farbton('stein_v', (.70, .69, .65), rau=.7, schmutz=.35, var=.06, dichte=.4)
else:
    K.foto('stein', 'Marble005', 1.6, hell=.60, farbe=(1., .965, .895), schmutz=.8, var=.13, streifen=.55, relief=.5, kante=.006, rau_fest=.72, patina=.46, dichte=.86 if PAL else 1.)      # istrischer Kalkstein: Rahmen, Bögen, Balkone
    K.foto('stein_g', 'Marble005', 1.6, hell=.57, farbe=(1., .96, .885), schmutz=.8, var=.13, streifen=.55, relief=.5, kante=.006, rau_fest=.74, patina=.54, dichte=.64)   # derselbe Stein für Leibungen, Gesims, Ecksteine
    K.foto('stein_v', 'Marble005', 1.6, hell=.56, farbe=(1., .96, .885), schmutz=.8, var=.12, streifen=.5, relief=.5, kante=.006, rau_fest=.74, patina=.5, dichte=.45)     # derselbe Stein für Flächen, die man von der Straße nicht sieht (Handlauf oben und innen)
for n_, h_, f_ in (('stein_e1', .50, (1., .965, .90)), ('stein_e2', .43, (1., .955, .875)), ('stein_e3', .55, (1., .975, .915))):   # Ecksteine: jeder Block hat seinen eigenen Ton, weniger Ruß in den Fugen
    K.foto(n_, 'Marble005', 1.6, hell=h_, farbe=f_, schmutz=.42, var=.18, streifen=.45, relief=.6, kante=.009, rau_fest=.78, patina=.6, dichte=.7)
K.farbton('fuge', (.30, .275, .235), rau=.95, schmutz=.2, var=.12, dichte=.4)
K.foto('ziegel', 'Bricks094', 2.2, hoehe=1.1, farbe=(1.06, .94, .86), schmutz=.35, var=.16, streifen=.2, relief=1.3, kante=0, dichte=1.5)       # zugemauertes Fenster: so scharf wie die Ziegelwand ringsum
K.foto('holz', 'wood_planks_grey', 1.5, hell=.30, farbe=(1.05, .98, .88), schmutz=.5, var=.12, streifen=.3, relief=.8, kante=.004, dichte=.42)                  # Altane: silbergrau verwittertes Holz
K.foto('pfosten_z', 'Bricks094', 2.2, hoehe=1.1, farbe=(1.0, .88, .80), schmutz=.6, var=.14, streifen=.4, relief=1.1, kante=.006, dichte=.45)                  # gemauerte Pfeiler der Altane
K.lack('lack', 'PaintedWood009C', 1.1, hell=.82 if BUR else .70, schmutz=.5 * ALT, abrieb=.5 * ALT, dichte=.8)
if not BUR:
    K.lack('tuer', 'PaintedWood009C', 1.1, hell=.56, bretter=.14, schmutz=.5, abrieb=.7, dichte=.7)
if BUR:
    K.farbton('rahmen', (.82, .815, .79), rau=.45, schmutz=.12, var=.03, dichte=.7)
else:
    K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.62, schmutz=.6, abrieb=.3, dichte=.8)
K.lack('rahmen_b', 'PaintedWood009C', 1.1, tint=None, hell=.16, schmutz=.6, abrieb=.3, dichte=.8)                       # dunkelbraune Rahmen der Bogenfenster und Ladenfronten
K.glas('glas', vorhang=.55)
def eisen_matt(name, farbe=(.035, .035, .04), rost=.35, dichte=.55):
    """Schmiedeeisen wie K.eisen, aber stumpf: mit glattem Lack blitzten die schrägen Stäbe der Gitterkörbe in der Sonne weiß auf"""
    k = K._neu(name, None, dichte); r = k.spanne(k.rauschen(14, 4, versatz=7.7), .5, .68, 0, rost, weich=True)
    k.fertig(k.mix(r, farbe, (.20, .09, .04)), k.spanne(r, 0, 1, .80, .92), k.rund(.003)[0])


eisen_matt('eisen')
eisen_matt('eisen_g', (.022, .062, .040), .14, .7)                                                                 # grün gestrichene Laternenarme
K.farbton('markise_r', (.23, .022, .028), rau=.9, schmutz=.45, var=.14, dichte=.5)
K.farbton('markise_u', (.07, .05, .045), rau=.95, schmutz=.2, var=.1, dichte=.16)
K.farbton('messing', (.42, .27, .08), rau=.35, schmutz=.5, var=.1, dichte=.9)
K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
K.farbton('blech', (.22, .23, .23), rau=.5, schmutz=.6, var=.2, dichte=.4)
K.farbton('kupfer', (.20, .11, .065), rau=.55, schmutz=.7, var=.3, dichte=.45)
K.farbton('zink', (.34, .35, .36), rau=.45, schmutz=.6, var=.2, dichte=.45)
K.farbton('gas', (.70, .43, .035), rau=.45, schmutz=.35, var=.08, dichte=.6)                                            # gelbe Gasleitung
K.farbton('kabel', (.035, .034, .033), rau=.7, schmutz=.1, var=.1, dichte=.4)
K.farbton('kasten', (.50, .50, .47), rau=.6, schmutz=.5, var=.08, dichte=.6)                                            # Zählerkasten
K.farbton('ton', (.42, .17, .085), rau=.85, schmutz=.7, var=.2, dichte=.6)
K.farbton('laubkern', (.020, .040, .013), rau=.9, schmutz=0, var=.3, dichte=.35)
K.farbton('laub', (.060, .125, .030), rau=.6, schmutz=0, var=.35, dichte=.7)
K.farbton('laub_h', (.115, .19, .045), rau=.6, schmutz=0, var=.3, dichte=.7)
K.farbton('bluete', (.66, .022, .030), rau=.7, schmutz=0, var=.2, dichte=.8)
K.farbton('bluete_p', (.72, .17, .33), rau=.7, schmutz=0, var=.2, dichte=.8)
K.farbton('auslage', (.34, .27, .19), rau=.7, schmutz=.2, var=.08, dichte=.4)                                           # Boden und Seiten der Schaufenster
for n_, f_, r_ in (('w_weiss', (.74, .72, .66), .5), ('w_gold', (.60, .38, .08), .3), ('w_rot', (.46, .030, .028), .35), ('w_blau', (.040, .12, .42), .18), ('w_tuerkis', (.05, .40, .38), .16),
                   ('w_gruen', (.09, .20, .05), .4), ('w_brot', (.52, .28, .10), .85), ('w_kruste', (.36, .16, .05), .8), ('w_korb', (.30, .19, .09), .9), ('w_flasche', (.018, .045, .022), .12), ('w_leder', (.20, .075, .030), .55)):
    K.farbton(n_, f_, rau=r_, schmutz=.12, var=.14, dichte=.9)                                                          # Waren in der ersten Reihe


def lamellen(name, teilung=.05, hell=.80 if BUR else .70, dichte=.75):
    """Lamellenläden: jede Lamelle fällt nach außen ab und fängt oben Licht, darüber der dunkle Spalt unter der nächsten"""
    k = K._neu(name, 'akzent', dichte)
    c = holzfoto(k, hell)
    saege = k.math('FRACT', k.math('DIVIDE', k.y, teilung))
    c = k.farbmal(c, k.vek(*[k.spanne(saege, .52, .98, 1., .30, weich=True)] * 3))
    c, r, nrm = K._altern(k, c, .6, .5 * ALT, .08 * ALT, .25 * ALT, 0, RUSS, .003, .3 * ALT, (.40, .34, .26))
    k.fertig(c, r, k.relief(k.mal(k.math('SUBTRACT', 1., saege), teilung * .42), 1., 1., nrm))


def bretterladen(name, breite=.155, hell=.82 if BUR else .68, dichte=.75):
    """Glatte Holzläden (scuri): senkrechte Bretter mit Fugen, jedes Brett ein wenig anders im Ton"""
    k = K._neu(name, 'akzent', dichte)
    c = holzfoto(k, hell); q = k.math('DIVIDE', k.plus(k.x, 8 * breite), breite)
    fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', q), .5)), .462, .488, 0., 1.)
    ton = k.math('FRACT', k.mal(k.math('SINE', k.mal(k.math('FLOOR', q), 12.9898)), 437.585))
    c = k.farbmal(c, k.vek(*[k.mal(k.spanne(fuge, 0, 1, 1., .34), k.spanne(ton, 0, 1, 1 - .16 * max(ALT, .4), 1.05))] * 3))
    c, r, nrm = K._altern(k, c, .6, .5 * ALT, .10 * ALT, .45 * ALT, 0, RUSS, .003, .45 * ALT, (.42, .36, .28))
    k.fertig(c, r, k.relief(k.mal(fuge, -.006), 1., 1., nrm))


if BUR:
    bretterladen('tuer', .14, .78, .7)                    # frisch gestrichen, ohne die Flecken des Holzfotos


def tuerlack(name, felder, hell=.76 if BUR else .60):
    """Lackierte Tür mit erhabenen Feldern: die Felder sind gerechnet, das Blatt bleibt eine Fläche"""
    k = K._neu(name, 'akzent', .9)
    c = holzfoto(k, hell)
    hoch = rille = None
    for xa, ya, xb, yb in felder:
        d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, (xa + xb) / 2)), (xb - xa) / 2), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, (ya + yb) / 2)), (yb - ya) / 2))
        f, r = k.spanne(d, -.05, -.015, 1., 0.), k.spanne(k.math('ABSOLUTE', k.plus(d, .005)), .0, .012, 1., 0.)
        hoch, rille = (f, r) if hoch is None else (k.math('MAXIMUM', hoch, f), k.math('MAXIMUM', rille, r))
    c = k.farbmal(c, k.vek(*[k.spanne(rille, 0, 1, 1., .42)] * 3))
    c, r, nrm = K._altern(k, c, .38, .6 * ALT, .1 * ALT, .3 * ALT, 0, RUSS, .003, .4 * ALT, (.30, .22, .15))
    k.fertig(c, r, k.relief(k.plus(k.mal(hoch, .012), k.mal(rille, -.008)), 1., 1., nrm))


def schild(name, zeile, x0, y0, w, h, grund, schrift, glanz=.5, rahmen=None, alt=.25):
    """Schild mit einem Wort aus dem Schriftbogen. zeile: Nummer des Worts über beide Bögen; x0, y0, w, h: Feld der Schrift (8:1). rahmen = (x0, y0, x1, y1, Breite): aufgemalter Rand in Schriftfarbe"""
    k = K._neu(name, None, 1.)
    u, v = k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), w), k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h)
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    if BILD:
        t.image = BILD[zeile // 8]
    k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.plus(v, zeile % 8), 8), 0.))
    m = k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .04), k.spanne(v, 1., .96)))
    if rahmen:
        xa, ya, xb, yb, br = rahmen
        d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, (xa + xb) / 2)), (xb - xa) / 2), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, (ya + yb) / 2)), (yb - ya) / 2))
        m = k.math('MAXIMUM', m, k.spanne(k.math('ABSOLUTE', k.plus(d, br * 2)), br * .5, br * .5 + .004, 1., 0.))
    ab = k.spanne(k.rauschen(14, 4, versatz=2.2), .62, .70, 1., 1 - alt)       # abgeblätterte Farbe
    c = k.mix(k.mal(m, ab), grund, schrift)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .84, 1.06)] * 3))
    c, r, nrm = K._altern(k, c, glanz, .4, .05, alt, 0, RUSS, 0, 0, None)
    k.fertig(c, r, nrm)


def ware(name, nummer, x0, y0, w, h, dichte=1.05, glanz=.30):
    """Auslage hinter Glas: das fotografierte Schaufenster, darüber spiegelt die Scheibe zu einem Teil. x0, y0, w, h: Feld des Bildes auf dem Teil"""
    k = K._neu(name, None, dichte)
    t = k.n('ShaderNodeTexImage', extension='EXTEND')
    if WBILD:
        t.image = WBILD[nummer // 4]
    u = k.spanne(k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), w), .004, .996, .004, .996)
    v = k.spanne(k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h), .004, .996, .004, .996)
    k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.plus(u, nummer % 4 % 2), 2), k.math('DIVIDE', k.plus(v, nummer % 4 // 2), 2), 0.))
    k.fertig(k.farbmal(t.outputs[0], (1.55, 1.55, 1.55)), .08, None, glas=glanz)          # heller: hinten im Kasten kommt wenig Licht an


def tuch(name, farbe):
    """Wäsche: senkrechte Falten aus gestrecktem Rauschen, in den Tälern dunkler, feine Webstruktur"""
    k = K._neu(name, None, .45)
    f = k.plus(k.mal(k.rauschen(7., 2, sy=.10, versatz=2.6), .7), k.mal(k.rauschen(17., 2, sy=.14, versatz=5.9), .3))
    c = k.farbmal((*farbe, 1), k.vek(*[k.spanne(f, .30, .66, .60, 1.06, weich=True)] * 3))
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.4, 3, versatz=8.8), .3, .7, .92, 1.04)] * 3))
    k.fertig(c, .92, k.relief(f, 1., .030))


for n_, f_ in (('tuch_w', (.78, .78, .74)), ('tuch_b', (.10, .20, .38)), ('tuch_r', (.42, .05, .05)), ('tuch_g', (.62, .48, .16)), ('tuch_s', (.36, .50, .58)), ('tuch_p', (.62, .30, .34)), ('tuch_n', (.035, .05, .10))):
    tuch(n_, f_)


def butzen(name, d=.105):
    """Butzenscheiben (rui): runde Glasscheiben in Blei, dicht versetzt gepackt, grünlich, jede ein wenig anders"""
    k = K._neu(name, None, .8)
    h = d * math.sqrt(3)
    def gitter(ox, oy):
        fx = k.mal(k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, ox + 8 * d), d)), .5), d)
        fy = k.mal(k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.y, oy + 8 * h), h)), .5), h)
        return k.math('SQRT', k.plus(k.mal(fx, fx), k.mal(fy, fy)))
    r = k.math('MINIMUM', gitter(0., 0.), gitter(d / 2, h / 2))
    t = k.rauschen(7, 1, versatz=3.3)
    c = k.mix(t, (.050, .075, .060), (.17, .20, .15))
    c = k.mix(k.spanne(r, 0, d * .5, .55, 0, weich=True), c, (.30, .33, .27))                     # heller Nabel
    c = k.mix(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', r, d * .5)), .0045, .0085, 1., 0.), c, (.022, .022, .022))
    c = k.mix(k.spanne(r, d * .52, d * .55), c, (.035, .045, .040))
    k.fertig(c, k.spanne(t, .3, .7, .08, .22), None, glas=.75)


def fussstein(name, hub=0., nass=True):
    """nass: Stufen vor dem Wassertor aus istrischem Stein, unten schwarzgrüne Algen, darüber ein weißlicher Salzrand; hub hebt den Stein aus dem Wasser (die oberste Stufe ist noch hell).
    Sonst der Sockel an der Straße: grauer Stein mit einem etwas dunkleren, unregelmäßigen feuchten Rand am Boden, ohne jedes Grün"""
    k = K._neu(name, None, .7)
    c = k.farbmal(k.bild(K._tex('Marble005', 'color'), 1.6), tuple(float((.60 if nass else .47) * f / max(x, .02)) for x, f in zip(K._mittel('Marble005'), (1., .96, .88))))
    pt = k.spanne(k.plus(k.rauschen(1.6, 4, .6, versatz=11.3), k.mal(k.rauschen(9, 3, versatz=12.9), .25)), .52, .80, 0, .6, weich=True)
    c = k.mix(pt, c, (.20, .19, .17))
    c, r, nrm = K._altern(k, c, .78, .8 if nass else .5, .14, .5, 0, RUSS, .008, 0, None)
    hoch = k.plus(k.plus(k.y, hub), k.mal(k.math('SUBTRACT', k.plus(k.mal(k.rauschen(2.2, 4, versatz=8.2), .7), k.mal(k.rauschen(11, 3, versatz=3.7), .3)), .5), .55))
    if not nass:
        c = k.mix(k.spanne(hoch, .02, .34, .50, 0, weich=True), c, (.115, .104, .088))
        k.fertig(c, r, k.relief(k.rauschen(30, 3, versatz=2.8), .5, .01, nrm))
        return
    salz = k.mal(k.mal(k.spanne(hoch, .26, .36), k.spanne(hoch, .56, .42)), k.spanne(k.rauschen(18, 4, .7, versatz=6.1), .38, .62, .15, .85))
    c = k.mix(salz, c, (.78, .77, .72))
    alg = k.spanne(hoch, .10, .30, .94, 0, weich=True)
    c = k.mix(alg, c, k.mix(k.rauschen(16, 4, versatz=9.4), (.020, .034, .012), (.065, .085, .032)))
    k.fertig(c, k.math('SUBTRACT', r, k.mal(alg, .3)), k.relief(k.rauschen(30, 3, versatz=2.8), .5, .01, nrm))


def kaminwand(name, tex, breite, hoehe, hell, farbe, russ0, russ1, dichte=.5):
    """Kaminhaut in eigenem Ton (nicht in der Hausfarbe): nach oben immer mehr Ruß"""
    k = K._neu(name, None, dichte)
    m = K._mittel(tex)
    c = k.farbmal(k.bild(K._tex(tex, 'color'), breite, hoehe=hoehe), tuple(float(hell * f / max(x, .02)) for x, f in zip(m, farbe)) if hell else farbe)
    c, r, nrm = K._altern(k, c, .85, .6, .16, .5, 0, (.06, .05, .045), .006, 0, None)
    ru = k.spanne(k.plus(k.y, k.mal(k.math('SUBTRACT', k.rauschen(3, 4, sy=.35, versatz=5.5), .5), 1.1)), russ0, russ1, 0, .88, weich=True)
    c = k.mix(ru, c, (.022, .019, .016))
    pd = K._tex(tex, 'disp')
    if pd:
        nrm = k.relief(k.grau(k.bild(pd, breite, True, hoehe)), .9, .012, nrm)
    k.fertig(c, r, nrm)


def pfannen(name):
    """Hohlziegel für Kamindeckel, ausgebleicht wie die große Dachkachel"""
    k = K._neu(name, None, .55)
    foto = k.bild(K._tex('clay_roof_tiles_02', 'color'), 2.5); g = k.grau(foto)
    c = k.farbmal(k.mix(.55, foto, k.vek(k.mal(g, 1.22), k.mal(g, .97), k.mal(g, .75))), (1.1, 1.1, 1.1))
    c, r, nrm = K._altern(k, c, .9, .4, .1, .15, 0, RUSS, 0, 0, None)
    k.fertig(c, r, k.relief(k.grau(k.bild(K._tex('clay_roof_tiles_02', 'disp'), 2.5, True)), 1., .03, nrm))


def streifen(name, f0, f1, breite=.11, tint=None, dichte=.5, quer=0.):
    """Gestreifter Stoff: Markisen, Vorhänge vor den Türen auf Burano"""
    k = K._neu(name, tint, dichte)
    s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, 8.), breite)), .5)), .24, .26)
    c = k.mix(s, f0, f1)
    c, r, nrm = K._altern(k, c, .9, .35, .08, .2, 0, RUSS, 0, 0, None)
    k.fertig(c, r, nrm)


def zahnfries(name, achse, teil=.075):
    """Zahnfries der gotischen Fensterrahmen: helle Zähne, dazwischen dunkle Lücken. achse: Richtung, in der sich die Zähne reihen"""
    k = K._neu(name, None, 1.)
    c = k.farbmal(k.bild(K._tex('Marble005', 'color'), 1.6), tuple(float(.68 * f / max(x, .02)) for x, f in zip(K._mittel('Marble005'), (1., .97, .90))))
    zz = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x if achse == 'x' else k.y, 9.), teil)), .5)), .20, .26)
    c = k.farbmal(c, k.vek(*[k.spanne(zz, 0, 1, 1., .30)] * 3))
    c, r, nrm = K._altern(k, c, .72, .8, .12, .4, 0, RUSS, .004, 0, None)
    k.fertig(c, r, k.relief(k.mal(k.math('SUBTRACT', 1., zz), .02), 1., 1., nrm))


def patera(name):
    """Rundes Steinrelief: Rand, Rosette mit acht Blättern"""
    k = K._neu(name, None, 1.)
    c = k.farbmal(k.bild(K._tex('Marble005', 'color'), 1.6), tuple(float(.64 * f / max(x, .02)) for x, f in zip(K._mittel('Marble005'), (1., .96, .88))))
    r_ = k.math('SQRT', k.plus(k.mal(k.x, k.x), k.mal(k.y, k.y))); w = k.math('ARCTAN2', k.y, k.x)
    blatt = k.spanne(k.math('ABSOLUTE', k.math('COSINE', k.mal(w, 4.))), .15, .9)
    h = k.math('MAXIMUM', k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', r_, .215)), .0, .03, 1., 0.), k.math('MAXIMUM', k.mal(blatt, k.mal(k.spanne(r_, .05, .09), k.spanne(r_, .18, .13))), k.spanne(r_, .03, .05, 1., 0.)))
    c = k.farbmal(c, k.vek(*[k.spanne(h, 0, .7, .42, 1.)] * 3))
    c, r, nrm = K._altern(k, c, .75, .8, .12, .4, 0, RUSS, .004, 0, None)
    k.fertig(c, r, k.relief(k.mal(h, .03), 1., 1., nrm))


lamellen('persiane'); bretterladen('scuro'); butzen('butzen'); fussstein('steinfuss', nass=False); fussstein('steinstufe', .42); pfannen('pfanne'); zahnfries('zahn_h', 'x'); zahnfries('zahn_v', 'y'); patera('patera')
kaminwand('kamin_z', 'Bricks094', 2.2, 1.1, None, (1.0, .90, .82), 1.1, 2.8)
kaminwand('kamin_p', 'Plaster007', 2.0, None, .42, (1.0, .84, .70), 1.0, 2.4)
kaminwand('kamin_q', 'Plaster007', 2.0, None, .38, (1.0, .70, .52), .9, 2.1)
streifen('markise', (.62, .58, .48), (.055, .13, .075), .16); streifen('tuch_streif', (.74, .73, .68), (.10, .20, .40), .07, dichte=.45)
streifen('vorhang', (.72, .70, .62), (.12, .24, .42), .10); streifen('vorhang_b', (.74, .69, .56), (.10, .25, .15), .16)
K.foto('rollladen', 'painted_metal_shutter', 1.0, hell=.34, schmutz=.6, var=.1, streifen=.3, relief=1., kante=0, dichte=.5)
TA = [(x0, y0, x1, y1) for x0, x1 in ((-.46, -.06), (.06, .46)) for y0, y1 in ((.27, .92), (1.05, 2.08))]
tuerlack('tuer_a', TA)
tuerlack('tuer_b', [(x0, y0, x1, y1) for x0, x1 in ((-.44, -.06), (.06, .44)) for y0, y1 in ((.25, .68), (.79, 1.20), (1.31, 1.67))])
# Schilder und Hausnummern: das Feld der Schrift liegt dort, wo das Schild am Teil sitzt
WEISSKALK, TINTE = (.74, .73, .68), (.018, .017, .016)
SCHILDER = {   # Name: (Wort, Grund, Schrift); a = 1,92 m, b = 1,60 m, c = 1,84 m breit
    'schild_a': (0, (.055, .012, .016), (.80, .60, .20)), 'schild_b': (4, (.050, .028, .014), (.78, .66, .40)), 'schild_c': (1, (.020, .050, .075), (.80, .80, .74)),
}
schild('schild_a', *SCHILDER['schild_a'][:1], -.96, 2.54, 1.92, .24, *SCHILDER['schild_a'][1:])
schild('schild_b', *SCHILDER['schild_b'][:1], -.80, 2.37, 1.60, .20, *SCHILDER['schild_b'][1:])
schild('schild_c', *SCHILDER['schild_c'][:1], -.92, 2.48, 1.84, .23, *SCHILDER['schild_c'][1:])
# Hausnummern: jede Zahl ist ein eigenes Schild mit y = 0 in seiner Mitte; die Höhe über der Tür steht in der Teileliste (UEBER_TUER). Zeilen im Schriftbogen
NUMMERN = [z for z in range(12, 48) if z not in ()][:{'venedig': 30, 'palazzo': 20, 'burano': 24}[ART]]


def hausnummer(name, zeile, y=0.):
    """Venezianische Hausnummer: schwarze Ziffern auf weißem Oval mit rotem Rand, 30 x 18 cm, auf die Wand gemalt. Mehr als doppelte Punktdichte, sonst ist die Zahl nicht zu lesen"""
    k = K._neu(name, None, 2.3)
    t = k.n('ShaderNodeTexImage', extension='CLIP'); h = .100
    if BILD:
        t.image = BILD[zeile // 8]
    k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.plus(k.x, h * 4), h * 8), k.math('DIVIDE', k.plus(k.math('DIVIDE', k.math('SUBTRACT', k.y, y - h / 2), h), zeile % 8), 8), 0.))
    d = k.math('SQRT', k.plus(k.math('POWER', k.math('DIVIDE', k.x, .150), 2), k.math('POWER', k.math('DIVIDE', k.math('SUBTRACT', k.y, y), .090), 2)))    # 1 = Rand des Ovals
    c = k.mix(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', d, .90)), .035, .055, 1., 0.), (.70, .69, .64), (.36, .022, .016))
    c = k.mix(k.mal(k.grau(t.outputs[0]), k.spanne(d, .80, .84, 1., 0.)), c, TINTE)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(5., 3, versatz=4.2), .2, .8, .86, 1.04)] * 3))
    c, r_, nrm = K._altern(k, c, .55, .15, .03, .12, 0, RUSS, 0, 0, None)
    k.fertig(c, r_, nrm)


for z_ in NUMMERN:
    hausnummer('nr_%d' % z_, z_)
# Auslagen: a und c hinter einem großen Fenster (Bild auf die Fensterbreite beschnitten), b hinter Fenstern und Tür der Weinbar, raum = Blick durch die Glastür
ware('aus_a', 0, -1.26, .50, 1.80, 1.80); ware('aus_b', 3, -.95, .46, 1.90, 1.90); ware('aus_c', 1, -.54, .50, 1.80, 1.80)
ware('raum_a', 7, -.52, .05, 2.3, 2.3, dichte=.5); ware('raum_c', 7, -1.78, .05, 2.3, 2.3, dichte=.5)

# ---------- Bauhilfen ----------
def RE(b, x0, y0, x1, y1, z, mat):
    """Rechteck in der Ebene z, schaut nach vorn"""
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)


def offen(L):
    """Umriss einer Öffnung ohne die Unterkante: für Gewände, die auf der Bank stehen"""
    return L[1:] + L[:1]


def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def leiste(b, prof, x0, x1, mat):
    """Band mit geschlossenen Enden: prof = [(z, y), ...] von unten an der Wand außen herum nach oben"""
    b.profil(prof, x0, x1, mat)
    b.flaeche([(x0, y, z) for z, y in prof], mat)
    b.flaeche([(x1, y, z) for z, y in reversed(prof)], mat)


def umlauf(b, w, t, prof, mat, x=0., oben=True, unten=False):
    """Zieht einen Querschnitt [(a, y), ...] von unten nach oben um drei Seiten einer Platte (w breit, t tief, um x): Bänke, Verdachungen, Balkonplatten laufen so um die Ecke zur Wand zurück. a = Abstand vor der Platte"""
    o, s = b._insel(), 0.
    for (a0, y0), (a1, y1) in zip(prof, prof[1:]):
        l = math.hypot(a1 - a0, y1 - y0)
        A = [(x - w / 2 - a0, y0, 0), (x - w / 2 - a0, y0, t + a0), (x + w / 2 + a0, y0, t + a0), (x + w / 2 + a0, y0, 0)]
        B = [(x - w / 2 - a1, y1, 0), (x - w / 2 - a1, y1, t + a1), (x + w / 2 + a1, y1, t + a1), (x + w / 2 + a1, y1, 0)]
        us = [0, t + a0, t + a0 + w + 2 * a0, 2 * (t + a0) + w + 2 * a0]
        for i in range(3):
            if np.linalg.norm(np.subtract(A[i], A[i + 1])) + np.linalg.norm(np.subtract(B[i], B[i + 1])) > 1e-6:
                b.viereck(A[i], A[i + 1], B[i + 1], B[i], mat, [(o + us[i], s), (o + us[i + 1], s), (o + us[i + 1], s + l), (o + us[i], s + l)])
        s += l
    a1, y1 = prof[-1]
    if oben and t + a1 > 1e-6:
        b.viereck((x - w / 2 - a1, y1, t + a1), (x + w / 2 + a1, y1, t + a1), (x + w / 2 + a1, y1, 0), (x - w / 2 - a1, y1, 0), mat)
    a0, y0 = prof[0]
    if unten and t + a0 > 1e-6:
        b.viereck((x - w / 2 - a0, y0, 0), (x + w / 2 + a0, y0, 0), (x + w / 2 + a0, y0, t + a0), (x - w / 2 - a0, y0, t + a0), mat)


def vstab(b, p, q, w, z, mat='eisen'):
    """Eisenstab als Keil aus zwei Flächen von p nach q in der Ebene z: von vorn und von beiden Seiten voll, hinten offen; eine Insel im Atlas"""
    (x0, y0), (x1, y1) = p, q
    l = math.hypot(x1 - x0, y1 - y0); ex, ey = (x1 - x0) / l, (y1 - y0) / l; nx, ny = ey * w / 2, -ex * w / 2
    o, s, h = b._insel(), math.hypot(w / 2, w / 2), w / 2
    b.viereck((x0 - nx, y0 - ny, z), (x0, y0, z + h), (x1, y1, z + h), (x1 - nx, y1 - ny, z), mat, [(o, 0), (o + s, 0), (o + s, l), (o, l)])
    b.viereck((x0, y0, z + h), (x0 + nx, y0 + ny, z), (x1 + nx, y1 + ny, z), (x1, y1, z + h), mat, [(o + s, 0), (o + 2 * s, 0), (o + 2 * s, l), (o + s, l)])


def stange(b, p, q, d, mat, n=4):
    """Dünner Stab zwischen zwei beliebigen Punkten, Mantel in einem Stück abgewickelt"""
    p, q = np.array(p, float), np.array(q, float)
    L = float(np.linalg.norm(q - p)); ax = (q - p) / L
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    o, w = b._insel(), d * math.sin(math.pi / n)
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, L), (o + i * w, L)])


def konsole(b, x, w, pz, mat='stein'):
    """Konsole mit dem Seitenumriss pz = [(z, y), ...]: von der Wand oben nach vorn und unten herum zurück zur Wand; w breit um x"""
    b.flaeche([(x - w / 2, y, z) for z, y in pz][::-1], mat)
    b.flaeche([(x + w / 2, y, z) for z, y in pz], mat)
    o, t = b._insel(), 0.
    for (za, ya), (zb, yb) in zip(pz[1:], pz[2:]):
        l = math.hypot(zb - za, yb - ya)
        b.viereck((x - w / 2, yb, zb), (x + w / 2, yb, zb), (x + w / 2, ya, za), (x - w / 2, ya, za), mat, [(o, t + l), (o + w, t + l), (o + w, t), (o, t)])
        t += l


def laden(b, x0, x1, y0, y1, z0=.032, mat='persiane'):
    """Ein Flügel eines Lamellenladens vor der Wand: Rahmen auf einem Rand, die Lamellenfelder liegen etwas tiefer; ihre Kanten sind geschlossen, sonst sähe man durch den Spalt die Wand"""
    d, r = .034, .055
    b.quader(x0, y0, z0, x1, y1, z0 + d, 'lack', ohne='hv')
    zv, zt, xa, xb = z0 + d, z0 + d * .5, x0 + r, x1 - r
    for q0, q1 in ((x0, xa), (xb, x1)):
        RE(b, q0, y0, q1, y1, zv, 'lack')
    m = (y0 + y1) / 2
    for ya, yb in ((y0, y0 + r * 1.3), (m - r * .6, m + r * .6), (y1 - r, y1)):
        RE(b, xa, ya, xb, yb, zv, 'lack')
    for ya, yb in ((y0 + r * 1.3, m - r * .6), (m + r * .6, y1 - r)):
        RE(b, xa, ya, xb, yb, zt, mat)
        b.viereck((xa, ya, zv), (xb, ya, zv), (xb, ya, zt), (xa, ya, zt), 'lack'); b.viereck((xa, yb, zt), (xb, yb, zt), (xb, yb, zv), (xa, yb, zv), 'lack')
        b.viereck((xa, ya, zv), (xa, ya, zt), (xa, yb, zt), (xa, yb, zv), 'lack'); b.viereck((xb, ya, zt), (xb, ya, zv), (xb, yb, zv), (xb, yb, zt), 'lack')


def scuro(b, x0, x1, y0, y1, z0=.030, angel=1, d=.034):
    """Ein Flügel eines glatten Holzladens: Bretter, darauf zwei eiserne Langbänder. angel: Seite der Angel (1 = rechts, -1 = links)"""
    b.quader(x0, y0, z0, x1, y1, z0 + d, 'scuro', ohne='h')
    l = (x1 - x0) * .78; xa, xb = (x1 - l, x1) if angel > 0 else (x0, x0 + l)
    for t in (.13, .87):
        y = y0 + (y1 - y0) * t
        b.quader(xa, y - .017, z0 + d, xb, y + .017, z0 + d + .007, 'eisen', ohne='hou')


def faltladen(b, x0, x1, y0, y1, angel, mat='persiane'):
    """In der Mitte gefalteter Laden (a libro): zwei schmale Flügel liegen voreinander an der Wand"""
    laden(b, x0, x1, y0, y1, .028, mat); b.quader(x0 + .012 * (angel > 0), y0 + .01, .064, x1 - .012 * (angel < 0), y1 - .01, .092, 'lack', ohne='h')


def rahmen(b, L, z, br, t, mat):
    """Holzrahmen in einer rechteckigen Öffnung: Ansicht und Innenkante"""
    b.zug([(0, z), (-br, z), (-br, z - t)], L, mat)


def flaeche_mit_loechern(b, aussen, loecher, z, mat):
    """Steinplatte in der Ebene z mit beliebigen Durchbrüchen (Maßwerk): ein Stück im Atlas"""
    P = [*aussen, *(p for l in loecher for p in l)]
    o = b._insel()
    for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in r] for r in (aussen, *loecher)]):
        q = [P[i] for i in t]
        if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1]) < 0:
            q.reverse()
        b.flaeche([(x, y, z) for x, y in q], mat, [(o + x, y) for x, y in q])


def reihung(n, w, s, y0, yk, stich, art='kiel', fein=8):
    """Umriss einer Fenstergruppe: n Bögen der Breite w, dazwischen s breite Auflager in Kapitellhöhe yk; darunter ist die Öffnung durchgehend, die Säulen stehen frei darin"""
    x0 = -(n * w + (n - 1) * s) / 2
    L = [(x0, y0), (-x0, y0)]
    for i in reversed(range(n)):
        xa = x0 + i * (w + s)
        L += bogen(art, xa, xa + w, y0, yk, stich, n=fein)[2:]
    return L, [x0 + (i + 1) * (w + s) - s / 2 for i in range(n - 1)]


def vierpass(cx, cy, r, n=4):
    """Umriss eines Vierpasses aus vier Kreisbögen"""
    L = []
    for i in range(4):
        m = i * math.pi / 2
        for t in np.linspace(m - R(100), m + R(100), n + 2)[:-1]:
            L.append((cx + r * .52 * math.cos(m) + r * .50 * math.cos(t), cy + r * .52 * math.sin(m) + r * .50 * math.sin(t)))
    return L


def schale(b, prof, x, z, y0, W, bw, mat='stein'):
    """Gedrehter Körper [(r, y), ...], nur über die Winkel W (0 = nach vorn); eine Insel im Atlas, bw = Breite eines Streifens darin"""
    o, t = b._insel(), 0.
    for (ra, ya), (rb, yb) in zip(prof, prof[1:]):
        l = math.hypot(rb - ra, yb - ya)
        for i, (w0, w1) in enumerate(zip(W, W[1:])):
            p = lambda r, y, w: (x + r * math.sin(w), y0 + y, z + r * math.cos(w))
            b.viereck(p(ra, ya, w0), p(ra, ya, w1), p(rb, yb, w1), p(rb, yb, w0), mat, [(o + i * bw, t), (o + (i + 1) * bw, t), (o + (i + 1) * bw, t + l), (o + i * bw, t + l)])
        t += l


SAEULE = lambda h: [(.066, 0), (.066, .045), (.043, .09), (.040, h - .235), (.054, h - .205), (.044, h - .175), (.078, h - .03), (.078, h)]


def saeule(b, x, h, z=-.055, y0=0.):
    """Schlanke Säule mit Basis und Kelchkapitell, ohne die Rückseite vor dem Glas"""
    schale(b, SAEULE(h), x, z, y0, [R(-126 + 36 * q) for q in range(8)], .026)


def zahnrahmen(b, x0, y0, x1, y1, br=.075, vor=.05):
    """Rechteckiger Rahmen mit Zahnfries um eine Fenstergruppe, unten offen"""
    b.viereck((x0 - br, y0, vor), (x0, y0, vor), (x0, y1, vor), (x0 - br, y1 + br, vor), 'zahn_v')
    b.viereck((x1, y0, vor), (x1 + br, y0, vor), (x1 + br, y1 + br, vor), (x1, y1, vor), 'zahn_v')
    b.viereck((x0, y1, vor), (x1, y1, vor), (x1 + br, y1 + br, vor), (x0 - br, y1 + br, vor), 'zahn_h')
    P = [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    b.zug([(br, 0), (br, vor)], P, 'stein', zu=False); b.zug([(0, vor), (0, .012)], P, 'stein', zu=False)


# Baluster in Vasenform, vorn als halbe Schale, an den Seiten ganz. Zehneck: 36 Grad liegt unter dem Knickwinkel (38 Grad), die Schattierung läuft weich herum
BAL = [(.050, 0), (.050, .06), (.028, .105), (.063, .28), (.028, .60), (.050, .69), (.050, .74)]
BAL_SEITE = [(.048, 0), (.030, .10), (.062, .28), (.028, .60), (.050, .74)]


def baluster(b, x, z, y0, ganz=False):
    schale(b, BAL_SEITE if ganz else BAL, x, z, y0, [R(-90 + 36 * q) for q in range(11 if ganz else 6)], .032, 'stein_g' if ganz else 'stein')


VOLUTE = [(0, -.17), (.44, -.17), (.468, -.185), (.472, -.215), (.45, -.252), (.41, -.274), (.35, -.276), (.29, -.262), (.24, -.264), (.195, -.286), (.166, -.326), (.15, -.372), (.118, -.412), (.07, -.436), (0, -.44)]


def balkon(b, w, t, n, m=2, konsolen=3):
    """Venezianischer Steinbalkon: profilierte Platte auf Volutenkonsolen, darauf Brüstung mit Balustern, Eckpfosten und Handlauf. Oberkante der Platte y = 0; mit sitz .08 schließt sie das Gurtband der Fassade ein, die Fenstergruppe beginnt darüber"""
    umlauf(b, w, t - .05, [(.0, -.17), (.0, -.12), (.035, -.08), (.05, -.06), (.05, 0)], 'stein_g', unten=True)
    for i in range(konsolen):
        konsole(b, (i - (konsolen - 1) / 2) * (w - .26) / max(1, konsolen - 1), .15, [(z * (t / .62), y) for z, y in VOLUTE])
    f, y1 = .055, .74 + .09                                   # Fußleiste, Unterkante Handlauf
    zv, xs = t - .085, w / 2 - .055                           # Achse der Brüstung vorn und an den Seiten
    b.quader(-xs - .06, 0, zv - .06, xs + .06, f + .035, zv + .06, 'stein', ohne='ulr')
    for s in (-1, 1):
        b.quader(s * xs - .06, 0, 0, s * xs + .06, f + .035, zv - .06, 'stein_v', ohne='uhv')
        b.quader(s * xs - .075, 0, zv - .075, s * xs + .075, y1 + .01, zv + .075, 'stein', ohne='uo')
        for i in range(m):
            baluster(b, s * xs, (i + .5) * (zv - .10) / m, f + .035, ganz=True)
    for i in range(n):
        baluster(b, -xs + .11 + (i + .5) * (2 * xs - .22) / n, zv, f + .035)
    umlauf(b, 2 * xs + .13, zv + .065, [(0, y1), (.02, y1 + .02), (.02, y1 + .065), (0, y1 + .08)], 'stein', oben=False)
    # Oberseite, Innenkante und Unterseite des Handlaufs, je Seite ein Streifen
    X, Z, i_ = xs + .065, zv + .065, .13
    y = y1 + .08
    b.viereck((-X, y, Z), (X, y, Z), (X - i_, y, Z - i_), (-X + i_, y, Z - i_), 'stein_v'); b.viereck((-X + i_, y1, Z - i_), (X - i_, y1, Z - i_), (X, y1, Z), (-X, y1, Z), 'stein_v')
    b.viereck((X - i_, y1, Z - i_), (-X + i_, y1, Z - i_), (-X + i_, y, Z - i_), (X - i_, y, Z - i_), 'stein_v')
    for s in (-1, 1):
        q = [(s * X, y, 0), (s * X, y, Z), (s * (X - i_), y, Z - i_), (s * (X - i_), y, 0)]
        b.flaeche(q if s < 0 else q[::-1], 'stein_v')
        q = [(s * (X - i_), y1, 0), (s * (X - i_), y1, Z - i_), (s * X, y1, Z), (s * X, y1, 0)]
        b.flaeche(q if s < 0 else q[::-1], 'stein_v')
        q = [(s * (X - i_), y1, Z - i_), (s * (X - i_), y1, 0), (s * (X - i_), y, 0), (s * (X - i_), y, Z - i_)]
        b.flaeche(q if s < 0 else q[::-1], 'stein_v')


def busch(b, x0, x1, y, z, tief, hoch, saat, blatt=132, dolden=13, mat='bluete', haengt=.20):
    """Geranien: viele kleine gefaltete Blätter in zwei Grüntönen, runde Blütendolden darüber, vorn hängt die Pflanze über den Kasten. Der dunkle Kern ist flach und liegt ganz unter den Blättern"""
    rs = np.random.RandomState(saat); m = 4; B = x1 - x0
    quer = [(-.36, 0.), (-.34, .10), (0., .20), (.34, .12), (.40, 0.)]
    P = [[(x0 + B * i / m, y + hoch * v * (.7 + rs.rand() * .5) * (.4 if i in (0, m) else 1), z + tief * q) for q, v in quer] for i in range(m + 1)]
    for i in range(m):
        for j in range(len(quer) - 1):
            b.viereck(P[i][j + 1], P[i + 1][j + 1], P[i + 1][j], P[i][j], 'laubkern')
    def ort(w, t, drauf):
        """w: 0 oben, 90 vorn, darüber hinaus hängt die Pflanze herab; Wuchs: in der Breite unregelmäßig hoch"""
        wuchs = .84 + .20 * math.sin(t * 9.3 + saat) * math.sin(t * 4.1 + saat * 1.7)
        if w <= R(95):
            return np.array([x0 + B * t, y + hoch * wuchs * max(0., math.cos(w)) * drauf + .02, z + tief * .62 * math.sin(w) * drauf]), np.array([0, math.cos(w) + .25, math.sin(w)])
        q = (w - R(95)) / R(55)
        return np.array([x0 + B * t, y - haengt * q * wuchs, z + tief * .60 + .014]), np.array([0, .35, 1.])
    def lage(c, n, g, kipp):
        n = n / np.linalg.norm(n); e = np.cross(n, [math.sin(kipp), math.cos(kipp), .2]); e /= np.linalg.norm(e); return e * g, np.cross(n, e) * g, n
    for k in range(blatt):
        t = ((k * 53) % blatt + rs.rand()) / blatt; t = .5 + (t - .5) * .97; w = R(-78 + (172 if k % 4 else 222) * rs.rand())    # gleichmäßig verteilt; nur jedes vierte Blatt darf herabhängen
        c, n = ort(w, t, .34 + .68 * rs.rand() ** .6); n = n + rs.randn(3) * .36; e, f, n = lage(c, n, .030 + .018 * rs.rand(), rs.rand() * 6.3)
        kn = n * .010
        b.flaeche([tuple(c - f), tuple(c + e * .95 + kn), tuple(c + f)], 'laub' if k % 3 else 'laub_h'); b.flaeche([tuple(c - f), tuple(c + f), tuple(c - e * .95 + kn)], 'laub' if k % 3 else 'laub_h')
    for k in range(dolden):
        t = (k + .2 + .6 * rs.rand()) / dolden; w = R(-35 + 135 * rs.rand())
        c, n = ort(w, t, 1.02); n = n / np.linalg.norm(n); c = c + n * .022; r = .026 + .010 * rs.rand()
        h = np.cross(n, [.3, 1, .2]); h /= np.linalg.norm(h); g = np.cross(n, h)
        ring = [c + (h * math.cos(q) + g * math.sin(q)) * r for q in np.linspace(0, 2 * math.pi, 7)[:-1]]
        mitte = [c + (h * math.cos(q) + g * math.sin(q)) * r * .55 + n * r * .75 for q in (R(30), R(150), R(270))]
        for i in range(3):                                                        # Dolde: kleine Kuppel aus zehn Dreiecken
            u0, u1, u2 = ring[2 * i], ring[2 * i + 1], ring[(2 * i + 2) % 6]; m0, m1 = mitte[i], mitte[(i + 1) % 3]
            for q in ((u0, u1, m0), (u1, m1, m0), (u1, u2, m1)):
                b.flaeche([tuple(p) for p in q], mat)
        b.flaeche([tuple(q) for q in mitte], mat)


def kasten(b, x0, x1, y, saat, mat='bluete', z0=.05, blatt=132, dolden=13):
    """Blumenkasten aus Ton auf zwei Eisenhaltern, y = Unterkante"""
    for x in (x0 + .12, x1 - .12):
        b.quader(x - .012, y - .025, 0, x + .012, y, z0 + .20, 'eisen', ohne='h'); b.quader(x - .012, y, z0 + .185, x + .012, y + .07, z0 + .205, 'eisen', ohne='u')
    b.quader(x0, y, z0, x1, y + .15, z0 + .175, 'ton', ohne='o')
    busch(b, x0 + .01, x1 - .01, y + .14, z0 + .09, .21, .25, saat, blatt=blatt, dolden=dolden, mat=mat)


GEW = [(.12, 0), (.12, .030), (.02, .030), (0, .012), (0, -.20)]      # Gewände aus istrischem Stein: glatter Streifen, innen gefast


HEMD = [(-.27, -1.), (.27, -1.), (.27, -.36), (.38, -.50), (.50, -.38), (.30, -.02), (.10, 0), (0, -.07), (-.10, 0), (-.30, -.02), (-.50, -.38), (-.38, -.50), (-.27, -.36)]


def hemd(b, ort, mat):
    """Hemd als Umriss, vorn und hinten sichtbar; ort(u, v) setzt den Punkt (u -.5 bis .5, v 0 bis -1) in den Raum"""
    P = [ort(u, v) for u, v in HEMD]
    b.flaeche(P, mat); b.flaeche([(x, y, z - .003) for x, y, z in P[::-1]], mat)


def stoff(b, a, c, d, e, mat, dicke=.003):
    """Ein Stück Tuch mit Vorder- und Rückseite. Beide beginnen am selben Punkt: verwundene Vierecke werden so über dieselbe Diagonale geteilt, sonst ragt die Rückseite stellenweise durch die Vorderseite und backt sie schwarz"""
    b.viereck(a, c, d, e, mat); b.viereck(*[(x, y, z - dicke) for x, y, z in (a, e, d, c)], mat)


def kuerzen(b, ab, um):
    """Zieht alles über der Höhe ab um das Maß um herunter: der Schaft wird kürzer, der Kopf bleibt, wie er ist"""
    b.v = [(x, y - um if y > ab else y, z) for x, y, z in b.v]


def bank(b, w, y=0., aus=.09, h=.085, mat='stein'):
    """Fensterbank mit umlaufendem Profil"""
    umlauf(b, w, 0, [(.0, y - h), (aus * .55, y - h), (aus, y - h * .55), (aus, y - .008), (aus - .01, y)], mat, oben=False)
    b.viereck((-w / 2 - aus + .01, y, aus - .01), (w / 2 + aus - .01, y, aus - .01), (w / 2 + aus - .01, y + .006, -.20), (-w / 2 - aus + .01, y + .006, -.20), mat)


def fluegel(b, L, mat='rahmen', glas='glas', ny=3, nx=2, tiefe=.15):
    b.fenster(L, tiefe, mat, glas, nx=nx, ny=ny, rb=.048, sb=.026)


# =====================================================================================================================
# Obergeschosse der Wohnhäuser. y = 0 ist die Oberkante der Fensterbank
# =====================================================================================================================
WF, HF, SF = (.84, 1.26, .84) if BUR else (.94, 1.50, .74)                         # auf Burano kleinere Fenster, der Rahmen ein glattes weißes Band
if BUR:
    GEW = [(.115, 0), (.115, .022), (.0, .022), (0, -.20)]
LF = bogen('gerade', -WF / 2, WF / 2, 0, HF)


def og(name, familie, gewicht=1., loch=LF, sitz=SF, **meta):
    return K.teil(name, 'og', loch=loch, sitz=sitz, gewicht=gewicht, familie=familie, **meta)


def grundfenster(b, L=LF, w=WF, ny=3):
    b.zug(GEW, offen(L), 'stein', zu=False); bank(b, w + (.24 if BUR else .30)); fluegel(b, L, ny=ny)


XL, HL = WF / 2 + .025, WF / 2                      # Läden: Beginn neben der Öffnung, Breite eines Flügels
b = og('og_a', 'laeden', 1.5)                       # Lamellenläden offen
grundfenster(b)
for s in (-1, 1):
    laden(b, *sorted((s * XL, s * (XL + HL))), .01, HF - .01)

b = og('og_zu', 'laeden', .6, ohneAnbau=1)          # geschlossen
b.zug(GEW, offen(LF), 'stein', zu=False); bank(b, WF + .30)
for s in (-1, 1):
    laden(b, *sorted((s * .004, s * (WF / 2 - .004))), .008, HF - .008, z0=-.055)
RE(b, -WF / 2, 0, WF / 2, HF, -.062, 'dunkel')

b = og('og_halb', 'laeden', .55)                    # ein Laden offen, der andere zu
b.zug(GEW, offen(LF), 'stein', zu=False); bank(b, WF + .30); fluegel(b, LF, nx=2)
laden(b, -XL - HL, -XL, .01, HF - .01); laden(b, .004, WF / 2 - .004, .008, HF - .008, z0=-.055)

b = og('og_blumen', 'laeden', .35)                  # Läden offen, Geranien
grundfenster(b)
for s in (-1, 1):
    laden(b, *sorted((s * XL, s * (XL + HL))), .01, HF - .01)
kasten(b, -WF / 2 + .03, WF / 2 - .03, .0, 5, z0=.095)

b = og('og_s', 'scuri', 1.4)                        # glatte Bretterläden offen
grundfenster(b)
for s in (-1, 1):
    scuro(b, *sorted((s * XL, s * (XL + HL))), .01, HF - .01, angel=-s)

b = og('og_s_zu', 'scuri', .55, ohneAnbau=1)        # geschlossen
b.zug(GEW, offen(LF), 'stein', zu=False); bank(b, WF + .30)
for s in (-1, 1):
    scuro(b, *sorted((s * .004, s * (WF / 2 - .004))), .008, HF - .008, z0=-.055, angel=s)
RE(b, -WF / 2, 0, WF / 2, HF, -.062, 'dunkel')

b = og('og_s_halb', 'scuri', .5)                    # rechts offen, links angelehnt
b.zug(GEW, offen(LF), 'stein', zu=False); bank(b, WF + .30); fluegel(b, LF, nx=2)
scuro(b, XL, XL + HL, .01, HF - .01, angel=-1); scuro(b, -WF / 2 + .004, -.004, .008, HF - .008, z0=-.055, angel=-1)

b = og('og_s_blumen', 'scuri', .35)                 # offen, rosa Geranien
grundfenster(b)
for s in (-1, 1):
    scuro(b, *sorted((s * XL, s * (XL + HL))), .01, HF - .01, angel=-s)
kasten(b, -WF / 2 + .03, WF / 2 - .03, .0, 8, 'bluete_p', z0=.095)

b = og('og_ohne', 'schlicht', 1.)                   # ohne Läden: nur der Steinrahmen
grundfenster(b)

# Rundbogen: Archivolte, Schlussstein, Kämpfersteine
WR, YR = .92, 1.12
LR = bogen('rund', -WR / 2, WR / 2, 0, YR, n=14)
b = og('og_rund', 'rund', 1., loch=LR, sitz=.66, edel=1)
b.zug(GEW, offen(LR), 'stein', zu=False); bank(b, WR + .30); fluegel(b, LR, 'rahmen_b', ny=2)
for s in (-1, 1):
    b.quader(s * (WR / 2 + .06) - .085, YR - .07, 0, s * (WR / 2 + .06) + .085, YR + .015, .052, 'stein', ohne='h')
YT = YR + WR / 2
b.flaeche([(-.055, YT - .02, .055), (.055, YT - .02, .055), (.085, YT + .17, .055), (-.085, YT + .17, .055)], 'stein')
for s in (-1, 1):
    q = [(s * .055, YT - .02, 0), (s * .055, YT - .02, .055), (s * .085, YT + .17, .055), (s * .085, YT + .17, 0)]
    b.flaeche(q if s < 0 else q[::-1], 'stein')
b.viereck((-.085, YT + .17, .055), (.085, YT + .17, .055), (.085, YT + .17, 0), (-.085, YT + .17, 0), 'stein')


def kielfenster(b, L, w, yk, yt, ny=2):
    """Kielbogenfenster: Gewände, kräftigere Archivolte über dem Kämpfer, Blattwerk an der Spitze, Kämpferplatten, Butzenscheiben"""
    b.zug(GEW, offen(L), 'stein', zu=False); bank(b, w + .30); fluegel(b, L, 'rahmen_b', 'butzen', ny=ny)
    A = [p for p in L[2:]]
    b.zug([(.175, .0), (.175, .052), (.115, .052), (.115, .028)], A, 'stein', zu=False)
    for s in (-1, 1):
        b.quader(s * (w / 2 + .085) - .115, yk - .075, 0, s * (w / 2 + .085) + .115, yk + .008, .068, 'stein', ohne='h')
    i = max(range(len(L)), key=lambda q: L[q][1]); dx, dy = L[i - 1][0] - L[i][0], L[i][1] - L[i - 1][1]
    yb = yt + .175 / math.sin(math.atan2(abs(dx), dy)) - .045              # Kreuzblume: sitzt auf der Spitze der Archivolte
    b.dreh([(.030, 0), (.026, .035), (.066, .065), (.062, .085), (.028, .105), (.034, .13), (.002, .185)], 0, .034, 8, 'stein', y0=yb)


WK, YK, SK = .84, 1.04, .58
LK = bogen('kiel', -WK / 2, WK / 2, 0, YK, SK, n=12)
b = og('og_kiel', 'kiel', 1., loch=LK, sitz=.50, edel=1)
kielfenster(b, LK, WK, YK, YK + SK)


def gruppenfenster(b, n, w, s, yk, stich, rand, oben, paesse=False, tief=-.17, art='kiel', glas='butzen', zahn=True, dick=1., fein=8):
    """Fenstergruppe: Maßwerkplatte aus Stein mit Bögen auf freien Säulen, auf Wunsch Zahnfries außen herum, Scheiben dahinter. dick: Stärke der Säulen. Gibt das Loch in der Mauer zurück"""
    stich = w / 2 if art == 'rund' else stich
    L, xs = reihung(n, w, s, 0, yk, stich, art, fein)
    X = -L[0][0]; H = yk + stich + oben
    loecher = [L]
    if paesse:
        loecher += [vierpass(x, yk + stich + .13 - (.02 if w < .7 else 0), min(.25, (w + s) * .30)) for x in xs]
    flaeche_mit_loechern(b, rechteck(-X - rand, 0, X + rand, H), loecher, .012, 'stein')
    b.zug([(.040, .012), (.040, .040), (.0, .040), (0, -.15)], offen(L), 'stein', zu=False)
    for q in loecher[1:]:
        b.zug([(.022, .012), (.022, .030), (0, .030), (0, -.15)], q, 'stein')
    for x in xs:
        schale(b, [(r * dick, y) for r, y in SAEULE(yk)], x, -.055, 0., [R(-126 + 36 * q) for q in range(8)], .026 * dick)
    for sx in (-1, 1):                                                    # Kämpfer am Rand
        b.quader(sx * (X + .03) - .07, yk - .08, 0, sx * (X + .03) + .07, yk + .006, .062, 'stein', ohne='h')
    RE(b, -X, 0, X, H - .06, tief - .03, glas)
    for x in [-X + .02, *xs, X - .02]:                                    # Holzrahmen hinter den Säulen, je Bogen ein Mittelpfosten
        b.quader(x - .032, 0, tief - .03, x + .032, H - .1, tief + .012, 'rahmen_b', ohne='hou')
    if w > .7:
        for i in range(n):
            x = -X + i * (w + s) + w / 2; b.quader(x - .028, .20, tief - .03, x + .028, yk - .03, tief + .006, 'rahmen_b', ohne='hou')
        for y in (.20 + (yk - .23) / 3, .20 + (yk - .23) * 2 / 3):
            b.quader(-X, y - .014, tief - .03, X, y + .014, tief - .004, 'rahmen_b', ohne='hlr')
    b.quader(-X, yk - .03, tief - .03, X, yk + .03, tief + .008, 'rahmen_b', ohne='hlr')
    b.quader(-X, 0, tief - .03, X, .20, tief + .008, 'rahmen_b', ohne='hlru')
    if zahn:
        zahnrahmen(b, -X - rand, 0, X + rand, H)
    b.quader(-X - rand, -.03, -.20, X + rand, .0, .02, 'stein', ohne='hulr')
    return X + rand, H


b = K.teil('og_bifora', 'og', sitz=.50, gewicht=.35, balkon=1)           # Zwillingsfenster auf einer Bank
XB, HB = gruppenfenster(b, 2, .62, .14, 1.02, .50, .10, .13)
b.meta['loch'] = rechteck(-XB + .03, .02, XB - .03, HB - .02)
bank(b, 2 * XB + .10, .0, .10, .10)

b = K.teil('og_trifora_b', 'og', sitz=.08, gewicht=.3, balkon=1)         # Drillingsfenster bis zum Boden, davor der Steinbalkon
XT, HT = gruppenfenster(b, 3, .54, .13, 1.52, .47, .09, .13)
b.meta['loch'] = rechteck(-XT + .03, .02, XT - .03, HT - .02)
balkon(b, 2.20, .62, 8)


def eisenbalkon(b, W, T, n, bauch=True, konsolen=2):
    """Schmaler Balkon mit Eisengitter: Steinplatte auf Konsolen (Oberkante y = 0), Stäbe unten bauchig oder gerade. Platte und Gurtband der Fassade liegen auf derselben Höhe: die Platte schließt das Band ein"""
    umlauf(b, W, T - .04, [(0, -.17), (0, -.12), (.04, -.07), (.04, 0)], 'stein', unten=True)
    for i in range(konsolen):
        konsole(b, (i - (konsolen - 1) / 2) * (W - .36) / max(1, konsolen - 1), .14, [(z * T / .65, y) for z, y in VOLUTE])
    X = W / 2 - .06
    BAUCH = [(0., .02), (.055, .14), (.075, .30), (.035, .56), (0., .92)] if bauch else [(0., .02), (0., .92)]
    def stab(x, z, rx, rz):
        for (a0, y0), (a1, y1) in zip(BAUCH, BAUCH[1:]):
            stange(b, (x + rx * a0, y0, z + rz * a0), (x + rx * a1, y1, z + rz * a1), .018, 'eisen', n=3)
    for i in range(n):
        stab(-X + i * 2 * X / (n - 1), T - .05, 0, 1)
    for s in (-1, 1):
        for i in range(3):
            stab(s * X, .08 + i * (T - .11) / 3, s, 0)
        b.quader(s * X - .018, .92, 0, s * X + .018, .955, T - .05, 'eisen', ohne='h'); b.quader(s * X - .010, .02, 0, s * X + .010, .045, T - .05, 'eisen', ohne='h')
    b.quader(-X - .018, .92, T - .068, X + .018, .955, T - .032, 'eisen'); b.quader(-X - .01, .02, T - .06, X + .01, .045, T - .04, 'eisen')


b = K.teil('og_balkon', 'og', sitz=.08, gewicht=2., balkon=1)            # Fenstertür mit Läden und kleinem Balkon mit bauchigem Eisengitter
WB, HBT = .96, 2.16
LB = bogen('gerade', -WB / 2, WB / 2, 0, HBT); b.meta['loch'] = LB
b.zug(GEW, offen(LB), 'stein', zu=False); fluegel(b, LB, ny=4)
umlauf(b, WB + .30, 0, [(0, HBT + .13), (.05, HBT + .13), (.09, HBT + .17), (.09, HBT + .20), (.0, HBT + .22)], 'stein', oben=False)
for s in (-1, 1):
    laden(b, *sorted((s * (WB / 2 + .025), s * (WB / 2 + .505))), .01, HBT - .01)
eisenbalkon(b, 1.60, .56, 11)

# ---------- Dachgeschoss ----------
WD, HD = .78, .92
LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
b = K.teil('dg_a', 'dg', loch=LD, sitz=.70, gewicht=2)
b.zug(GEW, offen(LD), 'stein', zu=False); bank(b, WD + .28); fluegel(b, LD, ny=2)
for s in (-1, 1):
    laden(b, *sorted((s * (WD / 2 + .025), s * (WD / 2 + .415))), .01, HD - .01)
OV = [(.36 * math.cos(t), .27 + .27 * math.sin(t)) for t in np.linspace(-math.pi / 2, 1.5 * math.pi, 17)[:-1]]
b = K.teil('dg_oval', 'dg', loch=OV, sitz=1.0, gewicht=1, ohneAnbau=1)   # am Ochsenauge hängt keine Wäsche
b.zug([(.12, 0), (.12, .035), (.02, .035), (0, .012), (0, -.18)], OV, 'stein'); b.fenster(OV, .13, 'rahmen_b', 'glas', nx=2, ny=2, rb=.035)
LDK = bogen('gerade', -.37, .37, 0, .90)
b = K.teil('dg_klein', 'dg', loch=LDK, sitz=1.05, gewicht=1)             # Palazzi: ganz oben kleine glatte Fenster ohne Läden
b.zug(GEW, offen(LDK), 'stein', zu=False); bank(b, .74 + .18, .0, .06, .075); fluegel(b, LDK, 'rahmen_b', ny=2)

# =====================================================================================================================
# Palazzi: breite Felder. An den Seiten je Feld zwei Einzelfenster, in der Mitte des ersten und zweiten Geschosses eine breite Fenstergruppe, die zur Fensterform des Hauses gehört (`familien`)
# =====================================================================================================================
WP, YP, SP = .94, 1.62, .72
LP = bogen('kiel', -WP / 2, WP / 2, 0, YP, SP, n=12)
b = og('pal_kiel', 'pkiel', 1., loch=LP, sitz=.55)
kielfenster(b, LP, WP, YP, YP + SP, ny=3)
WQ, YQ = .92, 1.70
LQ = bogen('rund', -WQ / 2, WQ / 2, 0, YQ, n=14)
b = og('pal_rund', 'prund', 1., loch=LQ, sitz=.50)                       # Renaissance: Rundbogen zwischen Pilastern, gerade Verdachung
b.zug([(.07, 0), (.07, .028), (.015, .028), (0, .012), (0, -.20)], offen(LQ), 'stein', zu=False); fluegel(b, LQ, 'rahmen_b', 'glas', ny=3)
YV = YQ + WQ / 2 + .15
for s in (-1, 1):
    x = s * (WQ / 2 + .135)
    b.quader(x - .065, .0, 0, x + .065, YV - .12, .055, 'stein', ohne='huo'); b.quader(x - .085, YV - .12, 0, x + .085, YV, .080, 'stein', ohne='ho'); b.quader(x - .080, 0, 0, x + .080, .12, .070, 'stein', ohne='hu')
umlauf(b, WQ + .40, 0, [(0, YV), (.03, YV), (.03, YV + .10), (.05, YV + .13), (.075, YV + .17), (.075, YV + .21), (.0, YV + .235)], 'stein', oben=False)
bank(b, WQ + .30, .0, .07, .11)
LS = bogen('spitz', -.42, .42, 0, 1.52, .72, n=12)
b = og('pal_spitz', 'pspitz', 1., loch=LS, sitz=.60)                     # Spitzbogen in rechteckigem Rahmen mit Zahnfries, die Zwickel mit Stein gefüllt
flaeche_mit_loechern(b, rechteck(-.52, 0, .52, 2.36), [LS], .012, 'stein'); b.zug([(.045, .012), (.045, .045), (0, .045), (0, -.20)], offen(LS), 'stein', zu=False)
zahnrahmen(b, -.52, 0, .52, 2.36, br=.065); bank(b, 1.16); fluegel(b, LS, 'rahmen_b', 'butzen', ny=3)
LW = bogen('gerade', -.47, .47, 0, 1.92)
b = og('pal_recht', 'precht', 1., loch=LW, sitz=.55)                     # hohes Rechteckfenster mit gerader Verdachung, ohne Läden
b.zug(GEW, offen(LW), 'stein', zu=False); fluegel(b, LW, 'rahmen_b', 'glas', ny=4)
umlauf(b, 1.20, 0, [(0, 2.05), (.03, 2.05), (.03, 2.11), (.09, 2.17), (.09, 2.21), (.0, 2.24)], 'stein', oben=False); bank(b, 1.18)
LO_ = bogen('gerade', -.43, .43, 0, 1.80)
b = og('pal_laden', 'pladen', 1., loch=LO_, sitz=.62)                    # Fenster mit gefalteten Läden
b.zug([(.10, 0), (.10, .024), (.02, .024), (0, .010), (0, -.20)], offen(LO_), 'stein', zu=False); bank(b, 1.06, .0, .07); fluegel(b, LO_, 'rahmen', 'glas', ny=4)
for s in (-1, 1):
    faltladen(b, *sorted((s * .452, s * .685)), .01, 1.79, -s)


def gruppe(name, familie, gewicht, sitz=.08):
    return K.teil(name, 'og', sitz=sitz, gewicht=gewicht, balkon=1, familien=[familie])


b = gruppe('pal_gotik4', 'pkiel', 1.2)                                   # vier Lichter mit Vierpässen darüber, Balkon über die ganze Breite
XQ, HQ = gruppenfenster(b, 4, .80, .16, 1.62, .58, .08, .46, paesse=True, dick=1.25)
b.meta['loch'] = rechteck(-XQ + .03, .02, XQ - .03, HQ - .02)
balkon(b, 4.00, .72, 14, konsolen=5)
b = gruppe('pal_gotik5', 'pspitz', 1.)                                   # fünf schmalere Lichter ohne Maßwerk, nur eine Brüstung
XQ, HQ = gruppenfenster(b, 5, .62, .14, 1.70, .56, .08, .16, dick=1.1, fein=7)
b.meta['loch'] = rechteck(-XQ + .03, .02, XQ - .03, HQ - .02)
balkon(b, 3.96, .40, 14, m=1, konsolen=4)
b = gruppe('pal_rund3', 'prund', 1.)                                     # Renaissance: drei Rundbögen auf Säulen, oben ein Gesims
XQ, HQ = gruppenfenster(b, 3, 1.00, .20, 1.70, 0, .16, .16, art='rund', glas='glas', zahn=False, dick=1.5, fein=12)
b.meta['loch'] = rechteck(-XQ + .03, .02, XQ - .03, HQ - .02)
umlauf(b, 2 * XQ, 0, [(0, HQ), (.04, HQ), (.04, HQ + .08), (.10, HQ + .14), (.10, HQ + .19), (.0, HQ + .22)], 'stein', oben=False)
for s in (-1, 1):
    b.quader(s * (XQ - .08) - .07, 0, 0, s * (XQ - .08) + .07, HQ, .050, 'stein', ohne='huo')
balkon(b, 3.84, .60, 13, konsolen=4)


def geradegruppe(b, n, w, s, h, laeden):
    """Rechteckige Lichter zwischen Steinpfosten, darüber ein gerades Gesims; außen liegt auf Wunsch je ein gefalteter Laden an der Wand"""
    X = (n * w + (n - 1) * s) / 2; L = rechteck(-X, 0, X, h)
    b.zug([(.13, 0), (.13, .036), (.02, .036), (0, .014), (0, -.20)], offen(L), 'stein', zu=False)
    for i in range(n - 1):
        x = -X + (i + 1) * (w + s) - s / 2
        b.quader(x - s / 2, 0, -.18, x + s / 2, h, .010, 'stein', ohne='hou'); b.quader(x - s / 2 - .02, h - .14, -.18, x + s / 2 + .02, h, .030, 'stein', ohne='ho')
    for i in range(n):
        x = -X + i * (w + s); fluegel(b, rechteck(x, 0, x + w, h), 'rahmen_b', 'glas', ny=5)
    umlauf(b, 2 * X + .26, 0, [(0, h + .13), (.03, h + .13), (.03, h + .21), (.10, h + .28), (.10, h + .33), (.0, h + .36)], 'stein', oben=False)
    for q in laeden:
        for sx in (-1, 1):
            faltladen(b, *sorted((sx * (X + .145), sx * (X + .145 + q))), .01, h - .01, -sx, 'persiane')
    b.quader(-X, -.03, -.20, X, .0, .02, 'stein', ohne='hulr')
    b.meta['loch'] = rechteck(-X + .004, .004, X - .004, h - .004)
    return X


b = gruppe('pal_recht3', 'precht', 1.)                                   # drei hohe Fenstertüren zwischen Steinpfosten, Balustrade
geradegruppe(b, 3, 1.00, .22, 2.34, ()); balkon(b, 3.90, .50, 13, m=1, konsolen=4)
b = gruppe('pal_eisen3', 'pladen', 1.)                                   # drei Fenstertüren mit Läden hinter einem langen Eisenbalkon
geradegruppe(b, 3, .90, .30, 2.30, (.29,)); eisenbalkon(b, 3.96, .62, 27, bauch=False, konsolen=5)

# =====================================================================================================================
# Erdgeschoss
# =====================================================================================================================
def eg(name, art, gewicht, loch, **meta):
    return K.teil(name, 'eg', art=art, gewicht=gewicht, loch=loch, **meta)


GT = [(.15, 0), (.15, .040), (.10, .040), (.085, .026), (.02, .026), (0, .010), (0, -.24)]     # breiteres Türgewände
ST = .14                                                                                        # Stufe


def knauf(b, x, y, z):
    b.dreh([(.020, 0), (.032, .015), (.032, .040), (.0, .055)], x, z, 6, 'messing', y0=y)


def stufe(b, w):
    b.quader(-w / 2, 0, -.24, w / 2, ST, .16, 'stein_g', ohne='hu')


WT, HTU = 1.02, 2.06
LT = rechteck(-WT / 2, ST, WT / 2, ST + HTU)
b = eg('eg_tuer', 'tuer', 1.2, LT, passhoehe=2.58)                                       # zweiflügelige Kassettentür
b.zug(GT, offen(LT), 'stein', zu=False); stufe(b, WT + .30)
RE(b, -WT / 2, ST, WT / 2, ST + HTU, -.15, 'tuer_a'); b.quader(-.022, ST, -.15, .022, ST + HTU, -.128, 'tuer', ohne='hou')
knauf(b, .10, 1.10, -.125); RE(b, -.30, 1.02, -.14, 1.055, -.146, 'messing')

LTB = bogen('rund', -.50, .50, ST, 1.84, n=14)
b = eg('eg_tuer_b', 'tuer', 1., LTB, passhoehe=2.73)                                     # Rundbogentür, im Oberlicht ein Eisengitter
b.zug(GT, offen(LTB), 'stein', zu=False); stufe(b, 1.30)
RE(b, -.50, ST, .50, 1.80, -.15, 'tuer_b'); b.quader(-.020, ST, -.15, .020, 1.80, -.130, 'tuer', ohne='hou'); knauf(b, -.09, 1.02, -.125)
b.quader(-.50, 1.78, -.20, .50, 1.87, -.10, 'stein', ohne='hlr')
b.scheibe([(x, y) for x, y in LTB[2:]], -.17, 'glas')
for w in (30, 60, 90, 120, 150):
    vstab(b, (.13 * math.cos(R(w)), 1.86 + .13 * math.sin(R(w))), (.49 * math.cos(R(w)), 1.86 + .47 * math.sin(R(w))), .022, -.12)
b.zug([(.036, -.12), (.018, -.105), (.0, -.12)], [(.12 * math.cos(t), 1.86 + .12 * math.sin(t)) for t in np.linspace(0, math.pi, 6)], 'eisen', zu=False)
for s in (-1, 1):
    b.quader(s * .575 - .085, 1.77, 0, s * .575 + .085, 1.86, .060, 'stein', ohne='h')

LTC = rechteck(-.40, ST, .40, ST + 1.94)
b = eg('eg_tuer_c', 'tuer', .8, LTC, passhoehe=2.44)                                     # schmale Gassentür mit Klingelplatte
b.zug([(.13, 0), (.13, .030), (.0, .030), (0, -.22)], offen(LTC), 'stein', zu=False); stufe(b, 1.06)
RE(b, -.40, ST, .40, ST + 1.94, -.14, 'tuer'); knauf(b, .28, 1.06, -.12)
b.quader(-.40, ST, -.14, .40, ST + .20, -.125, 'messing', ohne='hlru')
b.quader(.425, 1.28, .030, .505, 1.46, .040, 'messing', ohne='h')
for i in range(3):
    RE(b, .452, 1.310 + i * .05, .478, 1.332 + i * .05, .0415, 'dunkel')

LTV = rechteck(-.45, ST * .6, .45, 2.06)
for n_, m_, zu_ in (('eg_tuer_vorhang', 'vorhang', .44), ('eg_tuer_vorhang_b', 'vorhang_b', -.02)):   # Burano: gestreifter Vorhang vor der Tür; der grüne ist zur Seite geschoben
    b = eg(n_, 'tuer', 1., LTV, passhoehe=2.41)
    b.zug([(.12, 0), (.12, .028), (.0, .028), (0, -.22)], offen(LTV), 'stein', zu=False)
    b.quader(-.57, 0, -.22, .57, ST * .6, .10, 'stein_g', ohne='hu')
    RE(b, -.45, ST * .6, .45, 2.06, -.20, 'tuer')
    stange(b, (-.47, 2.02, .045), (.47, 2.02, .045), .022, 'messing')
    nf = 11 if zu_ > 0 else 9; o_ = b._insel(); xs_ = np.linspace(-.44, zu_, nf + 1)
    for i in range(nf):
        za, zb = .030 + .034 * (i % 2), .030 + .034 * ((i + 1) % 2)
        b.viereck((xs_[i], .12, za), (xs_[i + 1], .12, zb), (xs_[i + 1], 2.015, zb), (xs_[i], 2.015, za), m_, [(o_ + i * .087, 0), (o_ + (i + 1) * .087, 0), (o_ + (i + 1) * .087, 1.9), (o_ + i * .087, 1.9)])
    if zu_ < 0:
        knauf(b, .30, 1.06, -.19)

WE, HEF = .86, 1.16
LE = rechteck(-WE / 2, 0, WE / 2, HEF)
b = eg('eg_fenster', 'fenster', 1.6, LE, sitz=1.18)                      # vergittert
b.zug(GEW, offen(LE), 'stein', zu=False); bank(b, WE + .28); fluegel(b, LE, ny=2, tiefe=.16)
for i in range(5):
    vstab(b, (-WE / 2 + (i + .5) * WE / 5, 0), (-WE / 2 + (i + .5) * WE / 5, HEF), .024, -.045)
for i in range(4):
    b.quader(-WE / 2, (i + .5) * HEF / 4 - .013, -.050, WE / 2, (i + .5) * HEF / 4 + .013, -.034, 'eisen', ohne='hlr')

b = eg('eg_fenster_b', 'fenster', .8, LE, sitz=1.18)                     # Gitterkorb mit Blumen
b.zug(GEW, offen(LE), 'stein', zu=False); bank(b, WE + .28); fluegel(b, LE, ny=2, tiefe=.16)
KORB = [(.05, -.02), (.20, .02), (.24, .20), (.22, .42), (.07, .72), (.05, 1.18)]
for i in range(6):
    x = -WE / 2 - .03 + i * (WE + .06) / 5
    for (z0, y0), (z1, y1) in zip(KORB, KORB[1:]):
        stange(b, (x, y0, z0), (x, y1, z1), .016, 'eisen', n=3)
for y, z in ((.10, .225), (.60, .13), (1.10, .055)):
    b.quader(-WE / 2 - .04, y - .012, z - .008, WE / 2 + .04, y + .012, z + .008, 'eisen')
    for s in (-1, 1):
        b.quader(s * (WE / 2 + .03) - .008, y - .012, 0, s * (WE / 2 + .03) + .008, y + .012, z, 'eisen', ohne='hv')
b.quader(-.36, .035, .035, .36, .16, .185, 'ton', ohne='o'); busch(b, -.35, .35, .15, .11, .15, .22, 11, 60, 9, 'bluete_p', haengt=.05)

b = eg('eg_fenster_c', 'fenster', .35, LE, sitz=1.18, ohneAnbau=1, bank=0)       # zugemauert, die Ziegel 7 cm zurückgesetzt
b.zug([(.12, 0), (.12, .030), (.0, .030), (0, -.072)], offen(LE), 'stein', zu=False); bank(b, WE + .28)
RE(b, -WE / 2, 0, WE / 2, HEF, -.070, 'ziegel')

# ---------- Läden: Öffnung 1,94 m breit. Form a mit Markise, Form b ganz aus dunklem Holz, Form c mit halb hochgezogenem Rollladen ----------
XO, YO = .97, 2.30
LO = rechteck(-XO, 0, XO, YO)


TIEF = .50                                          # so tief ist die Auslage hinter der Scheibe


def ladenfeld(b, x0, x1, bild, unten=.50, mat='rahmen_b', pult=True):
    """Schaufenster: gemauerte oder hölzerne Brüstung, Rahmen, dahinter ein echter Kasten: hinten das Bild der Auslage, davor stehen modellierte Waren (dach_w_..., siehe WAREN_3D)"""
    b.quader(x0, .05, -.16, x1, unten, -.07, mat, ohne='hulr')
    RE(b, x0 + .08, .13, x1 - .08, unten - .08, -.064, mat)
    rahmen(b, rechteck(x0, unten, x1, YO), -.10, .045, .05, mat)
    xa, xb, ya, yb, zv, zh = x0 + .045, x1 - .045, unten + .045, YO - .045, -.15, -TIEF
    RE(b, xa, ya, xb, yb, zh, bild)
    b.viereck((xa, ya, zv), (xb, ya, zv), (xb, ya, zh), (xa, ya, zh), 'auslage'); b.viereck((xa, yb, zh), (xb, yb, zh), (xb, yb, zv), (xa, yb, zv), 'auslage')
    b.viereck((xa, ya, zv), (xa, ya, zh), (xa, yb, zh), (xa, yb, zv), 'auslage'); b.viereck((xb, ya, zh), (xb, ya, zv), (xb, yb, zv), (xb, yb, zh), 'auslage')


def glastuer(b, x0, x1, bild, mat='rahmen_b', griff=1):
    """Ladentür: Glas in Holz, unten ein Feld, senkrechter Messinggriff"""
    rahmen(b, rechteck(x0, .05, x1, YO), -.15, .055, .05, mat)
    b.quader(x0 + .055, .05, -.20, x1 - .055, .42, -.165, mat, ohne='hulr')
    RE(b, x0 + .055, .42, x1 - .055, YO - .055, -.195, bild)
    x = x1 - .085 if griff > 0 else x0 + .085
    stange(b, (x, .88, -.115), (x, 1.36, -.115), .024, 'messing')


def schwelle(b):
    b.quader(-XO - .12, 0, -.24, XO + .12, .05, .035, 'stein_g', ohne='hu')


def tafel(b, y0, y1, x, mat, rand, aus=.05):
    """Ladenschild als Brett vor der Wand"""
    b.quader(-x, y0, 0, x, y1, aus, rand, ohne='hv'); RE(b, -x, y0, x, y1, aus, mat)


def markise(b, x0, x1, y0, z0, y1, z1, mat, volant=.17):
    """Ausgefahrene Markise: schräges Tuch, vorn der Volant, zwei Gelenkarme; von oben und von unten zu sehen"""
    o = b._insel(); w, l = x1 - x0, math.hypot(y0 - y1, z1 - z0)
    b.viereck((x0, y1, z1), (x1, y1, z1), (x1, y0, z0), (x0, y0, z0), mat, [(o, volant), (o + w, volant), (o + w, volant + l), (o, volant + l)])
    b.viereck((x0, y1 - volant, z1), (x1, y1 - volant, z1), (x1, y1, z1), (x0, y1, z1), mat, [(o, 0), (o + w, 0), (o + w, volant), (o, volant)])
    b.viereck((x1, y1, z1 - .004), (x0, y1, z1 - .004), (x0, y0 - .004, z0), (x1, y0 - .004, z0), 'markise_u')
    b.viereck((x1, y1 - volant, z1 - .004), (x0, y1 - volant, z1 - .004), (x0, y1, z1 - .004), (x1, y1, z1 - .004), 'markise_u')
    for x in (x0 + .05, x1 - .05):
        stange(b, (x, y1 - .30, z0), (x, y1 - .015, z1 - .03), .026, 'eisen')


b = eg('eg_laden_a', 'laden', 1., LO)
b.zug([(.12, 0), (.12, .032), (.0, .032), (0, -.24)], offen(LO), 'stein', zu=False); schwelle(b)
ladenfeld(b, -XO + .01, .24, 'aus_a'); glastuer(b, .29, XO - .01, 'raum_a'); b.quader(.24, .05, -.20, .29, YO, -.08, 'rahmen_b', ohne='hou')
markise(b, -1.04, 1.04, 2.47, .035, 2.14, .86, 'markise')
tafel(b, 2.535, 2.785, .98, 'schild_a', 'rahmen_b')

b = eg('eg_laden_b', 'laden', 1., LO)                                    # Weinbar: Holzfront über die ganze Breite
schwelle(b)
for x0, x1 in ((-.94, -.38), (.38, .94)):
    ladenfeld(b, x0, x1, 'aus_b', .62)
glastuer(b, -.33, .33, 'aus_b')
for s in (-1, 1):
    b.quader(*(lambda q: (q[0], .05, -.20, q[1], YO, -.055))(sorted((s * .33, s * .38))), 'rahmen_b', ohne='hou')
    b.quader(*(lambda q: (q[0], .05, -.22, q[1], YO, .045))(sorted((s * .94, s * 1.07))), 'rahmen_b', ohne='hou')
b.quader(-1.07, YO, -.22, 1.07, 2.62, .045, 'rahmen_b', ohne='ho')
RE(b, -.86, 2.36, .86, 2.58, .049, 'schild_b')
umlauf(b, 2.14, .045, [(0, 2.62), (.035, 2.65), (.05, 2.68), (.05, 2.705), (.0, 2.73)], 'rahmen_b')
for x in (-.70, .70):                                                    # zwei Schwanenhalslampen über dem Schild
    stange(b, (x, 2.70, .05), (x, 2.80, .26), .016, 'eisen'); b.dreh([(.075, 0), (.05, .06), (.0, .075)], x, .28, 8, 'eisen', y0=2.73)

b = eg('eg_laden_c', 'laden', 1., LO)
b.zug([(.12, 0), (.12, .032), (.0, .032), (0, -.24)], offen(LO), 'stein', zu=False); schwelle(b)
ladenfeld(b, -.24, XO - .01, 'aus_c'); glastuer(b, -XO + .01, -.29, 'raum_c', griff=-1); b.quader(-.29, .05, -.20, -.24, YO, -.08, 'rahmen_b', ohne='hou')
RE(b, -XO, 1.86, XO, YO, -.045, 'rollladen'); b.quader(-XO, 1.81, -.062, XO, 1.865, -.025, 'blech', ohne='hlr')
tafel(b, 2.475, 2.715, .95, 'schild_c', 'rahmen_b', .035)

# Wassertor: Bogen mit Eisengitter, dahinter der dunkle Lagerraum (androne), davor bemooste Stufen hinunter zum Kanal
WG, YG = 1.56, 1.46
LG = bogen('rund', -WG / 2, WG / 2, 0, YG, n=16)
b = eg('eg_wassertor', 'tor', .9, LG, wasser=1)   # nur an Wänden, die im Wasser stehen
b.zug([(.20, 0), (.20, .050), (.12, .050), (.10, .030), (0, .030), (0, -.42)], offen(LG), 'stein', zu=False)
b.scheibe(LG, -.42, 'dunkel'); b.quader(-WG / 2, 0, -.42, WG / 2, .10, .03, 'steinstufe', ohne='hulr')
for i in range(9):
    x = -WG / 2 + (i + .5) * WG / 9; vstab(b, (x, .10), (x, YG + math.sqrt((WG / 2) ** 2 - x * x)), .026, -.16)
for y in (.18, .95, YG):
    b.quader(-WG / 2, y - .017, -.165, WG / 2, y + .017, -.140, 'eisen', ohne='hlr')
b.quader(-.03, .10, -.16, .03, YG, -.125, 'eisen', ohne='hou')
for s in (-1, 1):
    b.quader(s * (WG / 2 + .10) - .125, YG - .06, 0, s * (WG / 2 + .10) + .125, YG + .05, .075, 'stein', ohne='h')
yt = YG + WG / 2
b.flaeche([(-.09, yt - .02, .08), (.09, yt - .02, .08), (.13, yt + .26, .08), (-.13, yt + .26, .08)], 'stein')
for s in (-1, 1):
    q = [(s * .09, yt - .02, 0), (s * .09, yt - .02, .08), (s * .13, yt + .26, .08), (s * .13, yt + .26, 0)]
    b.flaeche(q if s < 0 else q[::-1], 'stein')
for i, y in enumerate((.0, -.16, -.32, -.48)):
    b.quader(-WG / 2 - .20, y - .16, .03 + .24 * i if i else 0., WG / 2 + .20, y, .03 + .24 * (i + 1), 'steinstufe', ohne='hu')

# ---------- Bänder, Ecken ----------
b = K.teil('sims', 'sims', breite=1.2)                                   # Traufgesims aus istrischem Stein auf runden Konsolen, oben die steinerne Rinne
leiste(b, [(0, -.13), (.25, -.13), (.28, -.10), (.34, -.075), (.34, -.02), (.30, 0), (0, 0)], 0, 1.2, 'stein_g')
for i in range(3):
    konsole(b, .2 + i * .4, .11, [(0, -.13), (.22, -.13), (.225, -.18), (.18, -.235), (.10, -.255), (.055, -.33), (0, -.35)], 'stein_g')

b = K.teil('bu_sims', 'sims', breite=1.2, traufe=1)                       # Burano: schlichtes Brett unter der Traufe, an Giebeln nichts
leiste(b, [(0, -.12), (.10, -.12), (.10, -.03), (.13, 0), (0, 0)], 0, 1.2, 'stein_g')

b = K.teil('sockel', 'sockel', breite=1.6, boden=1)
leiste(b, [(0, 0), (.050, 0), (.050, .50), (.032, .55), (0, .56)], 0, 1.6, 'steinfuss')

b = K.teil('band', 'band', breite=2.0)
leiste(b, [(0, -.065), (.03, -.065), (.05, -.03), (.05, .035), (.03, .06), (0, .065)], 0, 2.0, 'stein_g')

b = K.teil('ecke', 'ecke')                                               # Ecksteine: lange und kurze Quader im Wechsel, sie springen abwechselnd vor (in der Breite gleich, weil dasselbe Teil links und rechts am Haus steht)
b.quader(-.196, 0, 0, .196, 3.152, .014, 'fuge', ohne='h')               # Mörtel in den Fugen: ohne ihn wären sie schwarze Schlitze
y0 = 0.
for i, h_ in enumerate((.43, .35, .40, .45, .33, .41, .37, .412)):       # Schichten verschieden hoch; jede zweite aus einem langen und einem kurzen Stein, die Stoßfuge wechselt die Seite
    x_ = (None, -.055, None, .070)[i % 4]; z_ = (.029, .024, .031, .023)[i % 4]
    for j, (xa, xb) in enumerate([(-.20, .20)] if x_ is None else [(-.20, x_ - .003), (x_ + .003, .20)]):
        b.quader(xa, y0 + .003, .012, xb, y0 + h_ - .003, z_ - .003 * j, ('stein_e1', 'stein_e2', 'stein_e3')[(i * 2 + j) % 3], ohne='h')
    y0 += h_

# ---------- Dach ----------
SPIEGEL = lambda P: [[0, 0], *P, *[[-x, y] for x, y in P[::-1]]]             # Umriss für die Ferne, symmetrisch
b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=2.2, kernton='#a58068', kern=SPIEGEL([[.29, 0], [.29, 1.02], [.35, 1.12], [.60, 1.88], [.50, 1.92], [.50, 2.02], [.72, 2.04], [.36, 2.24]]))               # Trichterkamin (alla carpaccio): Ziegelschaft, umgekehrter Kegel, Schlitze, Ziegelhut
b.quader(-.29, -1.0, -.29, .29, 1.50, .29, 'kamin_z', ohne='uo')
b.quader(-.34, 1.50, -.34, .34, 1.60, .34, 'kamin_z')
b.dreh([(.27, 1.60), (.30, 1.72), (.55, 2.38), (.60, 2.41), (.60, 2.50), (.49, 2.51)], 0, 0, 16, 'kamin_p')
b.dreh([(.47, 2.50), (.47, 2.63)], 0, 0, 12, 'dunkel')
for i in range(8):                                                       # Stege zwischen den Rauchschlitzen
    w = 2 * math.pi * (i + .5) / 8; e, f = (math.cos(w), -math.sin(w)), (math.sin(w), math.cos(w))
    P = [(f[0] * r + e[0] * q, f[1] * r + e[1] * q) for r, q in ((.46, -.055), (.53, -.055), (.53, .055), (.46, .055))]
    for j in range(3):
        (xa, za), (xb, zb) = P[j], P[j + 1]; b.viereck((xa, 2.505, za), (xb, 2.505, zb), (xb, 2.63, zb), (xa, 2.63, za), 'kamin_p')
b.dreh([(.02, 2.625), (.62, 2.625)], 0, 0, 12, 'kamin_p'); b.dreh([(.64, 2.625), (.65, 2.66), (.34, 2.80), (.002, 2.88)], 0, 0, 12, 'pfanne')
kuerzen(b, .5, .60)

b = K.teil('dach_kamin_b', 'dach', art='kamin', gewicht=1.2, kernton='#a88a74', kern=SPIEGEL([[.34, 0], [.34, 1.27], [.52, 1.30], [.02, 1.56]]))             # viereckiger Kamin, offene Seiten unter einem Ziegeldach
b.quader(-.34, -.9, -.22, .34, .95, .22, 'kamin_q', ohne='uo'); b.quader(-.39, .95, -.27, .39, 1.03, .27, 'kamin_q')
b.quader(-.26, 1.03, -.15, .26, 1.27, .15, 'dunkel', ohne='uo')
for sx in (-1, 0, 1):
    for sz in (-1, 1):
        b.quader(sx * .33 - .05, 1.03, sz * .21 - .05, sx * .33 + .05, 1.27, sz * .21 + .05, 'kamin_q', ohne='uo')
b.quader(-.41, 1.27, -.29, .41, 1.33, .29, 'kamin_q')
b.viereck((-.47, 1.31, .35), (.47, 1.31, .35), (.47, 1.53, 0), (-.47, 1.53, 0), 'pfanne'); b.viereck((.47, 1.31, -.35), (-.47, 1.31, -.35), (-.47, 1.53, 0), (.47, 1.53, 0), 'pfanne')
for s in (-1, 1):
    q = [(s * .43, 1.33, .30), (s * .43, 1.33, -.30), (s * .43, 1.51, 0)]
    b.flaeche(q if s > 0 else q[::-1], 'kamin_q')

b = K.teil('dach_kamin_c', 'dach', art='kamin', gewicht=1.2, kernton='#a88a74', kern=SPIEGEL([[.23, 0], [.23, 1.15], [.48, 1.80], [.36, 1.90], [.36, 1.99], [.62, 2.0], [.04, 2.28]]))             # Kamin mit viereckigem Trichter
b.quader(-.23, -.9, -.23, .23, 2.15, .23, 'kamin_q', ohne='uo')
Q = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
for (r0, y0), (r1, y1), m_ in (((.27, 2.10), (.27, 2.20), 'kamin_q'), ((.25, 2.20), (.46, 2.84), 'kamin_p'), ((.50, 2.84), (.50, 2.95), 'kamin_p'), ((.34, 2.95), (.34, 3.05), 'dunkel'), ((.54, 3.05), (.0, 3.32), 'pfanne')):
    for j in range(4):
        (xa, za), (xb, zb) = Q[j], Q[(j + 1) % 4]
        q = [(xa * r0, y0, za * r0), (xb * r0, y0, zb * r0), (xb * r1, y1, zb * r1), (xa * r1, y1, za * r1)]
        b.flaeche(q if r1 else q[:3], m_)
b.viereck((-.50, 2.95, .50), (.50, 2.95, .50), (.50, 2.95, -.50), (-.50, 2.95, -.50), 'kamin_p'); b.viereck((-.54, 3.05, -.54), (.54, 3.05, -.54), (.54, 3.05, .54), (-.54, 3.05, .54), 'dunkel')
for sx, sz in Q:
    b.quader(sx * .40 - .04, 2.95, sz * .40 - .04, sx * .40 + .04, 3.05, sz * .40 + .04, 'kamin_p', ohne='uo')
for y, r0, r1 in ((2.10, .23, .27), (2.20, .27, .25), (2.84, .46, .50)):    # Absätze schließen
    for j in range(4):
        (xa, za), (xb, zb) = Q[j], Q[(j + 1) % 4]
        b.flaeche([(xa * r0, y, za * r0), (xb * r0, y, zb * r0), (xb * r1, y, zb * r1), (xa * r1, y, za * r1)], 'kamin_p')
kuerzen(b, .5, 1.05)

b = K.teil('dach_altana', 'dach', art='altane', kern=0, gewicht=.55)              # Altane: hölzerne Dachterrasse, 3,4 x 2,9 m, auf gemauerten Pfeilern
AX, AZ, AY = 1.64, 1.38, 1.18
for sx in (-1, 0, 1):
    for sz in (-1, 1):
        b.quader(sx * (AX - .12) - .15, -1.75, sz * (AZ - .12) - .15, sx * (AX - .12) + .15, AY - .16, sz * (AZ - .12) + .15, 'pfosten_z', ohne='uo')
        b.quader(sx * AX - .045, AY, sz * AZ - .045, sx * AX + .045, AY + 1.0, sz * AZ + .045, 'holz', ohne='uo')
b.quader(-AX - .10, AY - .035, -AZ - .10, AX + .10, AY, AZ + .10, 'holz')
for z in (-AZ + .12, 0, AZ - .12):
    b.quader(-AX - .12, AY - .16, z - .05, AX + .12, AY - .035, z + .05, 'holz', ohne='o')
for y, d in ((AY + .32, .05), (AY + .64, .05), (AY + .98, .07)):
    for s in (-1, 1):
        b.quader(-AX - .05, y - d / 2, s * AZ - .03, AX + .05, y + d / 2, s * AZ + .03, 'holz'); b.quader(s * AX - .03, y - d / 2, -AZ, s * AX + .03, y + d / 2, AZ, 'holz', ohne='vh')
stange(b, (-AX, AY + .80, -AZ), (AX, AY + .80, AZ), .010, 'eisen', n=3)    # Wäsche auf der Altane
for t0, t1, l, m_ in ((.10, .33, .62, 'tuch_w'), (.66, .88, .58, 'tuch_g')):
    p = lambda t: (-AX + 2 * AX * t, -AZ + 2 * AZ * t); (xa, za), (xb, zb) = p(t0), p(t1); y = AY + .80
    stoff(b, (xa, y - l, za), (xb, y - l, zb), (xb, y, zb), (xa, y, za), m_)
hemd(b, lambda u, v: (-AX + 2 * AX * (.495 + u * .24), AY + .80 + v * .54, -AZ + 2 * AZ * (.495 + u * .24)), 'tuch_s')

# ---------- Anbauten ----------
b = K.teil('anbau_lampe', 'anbau', platz='grenze', hoehe=3.02, anteil=.05, geschosse='eg')   # Wandlaterne: grüner Eisenarm mit Schnörkel, 1 m lang, daran hängt die Laterne
b.quader(-.035, -.46, 0, .035, .10, .016, 'eisen_g', ohne='h')
stange(b, (0, .04, .01), (0, .04, 1.04), .030, 'eisen_g')
stange(b, (0, -.40, .01), (0, .02, .62), .022, 'eisen_g')
def schnoerkel(cx, cy, r, w0, w1, n=9, d=.017):
    """Spirale in der Ebene quer zur Wand, nach innen enger"""
    P = [(0, cy + r * (1 - .62 * i / n) * math.sin(R(w0 + (w1 - w0) * i / n)), cx + r * (1 - .62 * i / n) * math.cos(R(w0 + (w1 - w0) * i / n))) for i in range(n + 1)]
    for p, q in zip(P, P[1:]):
        stange(b, p, q, d, 'eisen_g', n=3)
schnoerkel(.20, -.12, .15, 80, -330); schnoerkel(.80, -.055, .085, 90, 460, 8); schnoerkel(1.02, .115, .075, -90, 270, 8)
stange(b, (0, .04, .98), (0, -.06, .98), .014, 'eisen_g', n=3)
b.dreh([(.004, -.48), (.080, -.46), (.120, -.18), (.120, -.17)], 0, .98, 6, 'glas'); b.dreh([(.140, -.18), (.135, -.16), (.050, -.08), (.022, -.045), (.0, -.03)], 0, .98, 6, 'eisen_g')
for i in range(6):
    w = 2 * math.pi * i / 6; stange(b, (.083 * math.sin(w), -.465, .98 + .083 * math.cos(w)), (.123 * math.sin(w), -.175, .98 + .123 * math.cos(w)), .012, 'eisen_g', n=3)

HOSE = [(-.30, 0), (-.34, -1.), (-.10, -1.), (.0, -.34), (.10, -1.), (.34, -1.), (.30, 0)]


def umriss(b, form, ort, mat):
    P = [ort(u, v) for u, v in form]
    b.flaeche(P, mat); b.flaeche([(x, y, z - .003) for x, y, z in P[::-1]], mat)


def waesche(b, breite, stuecke, aus=.40):
    """Wäscheleine auf zwei Eisenarmen unter dem Fenster. Stücke: (Art, x0, x1, Länge, Stoff, 1 = vordere Leine). t Tuch, h Hemd, j Hose, s Socken"""
    for s in (-1, 1):
        x = s * breite / 2
        stange(b, (x, 0, 0), (x, .035, aus + .05), .018, 'eisen', n=3); stange(b, (x, -.20, 0), (x, .02, aus * .6), .014, 'eisen', n=3)
    for z in (aus, aus - .17):
        stange(b, (-breite / 2, .035, z), (breite / 2, .035, z), .008, 'blech', n=3)
    for k, (art, x0, x1, l, m, vorn) in enumerate(stuecke):
        z = aus if vorn else aus - .17; xm = (x0 + x1) / 2
        if art == 'h':                                                             # Hemd, an den Schultern aufgehängt
            hemd(b, lambda u, v: (xm + u * (x1 - x0), .04 + v * l, z + .03 * -v), m)
        elif art == 'j':
            umriss(b, HOSE, lambda u, v: (xm + u * (x1 - x0), .04 + v * l, z + .02 * -v + .012 * math.sin(u * 9)), m)
        elif art == 's':
            for i in range(3):
                xs = x0 + (i + .2) * (x1 - x0) / 3; umriss(b, [(0, 0), (0, -.75), (.55, -1.), (.75, -.85), (.42, -.62), (.42, 0)], lambda u, v: (xs + u * (x1 - x0) / 4, .04 + v * l, z + .006 * i), m)
        else:                                                                      # Tuch: Wellen nach unten stärker, der Saum hängt nicht ganz gerade
            n = max(2, round((x1 - x0) / .16)); w = lambda i, t: .018 * t * math.sin(i * 2.1 + k * 1.3); xx = np.linspace(x0, x1, n + 1); lo = lambda i: l * (1 + .03 * math.sin(i * 1.7 + k))
            for i in range(n):
                stoff(b, (xx[i], .04 - lo(i), z + .012 + w(i, 1)), (xx[i + 1], .04 - lo(i + 1), z + .012 + w(i + 1, 1)), (xx[i + 1], .04, z + w(i + 1, .2)), (xx[i], .04, z + w(i, .2)), m)


WAESCHE_ = {   # sechs verschiedene Leinen; jede hängt höchstens einmal am Haus
    '': (1.62, (('t', -.74, -.02, .74, 'tuch_w', 1), ('h', .04, .44, .54, 'tuch_s', 1), ('s', .50, .74, .24, 'tuch_n', 1), ('t', -.50, .34, .66, 'tuch_w', 0))),
    '_b': (1.50, (('t', -.70, -.28, .58, 'tuch_g', 1), ('h', -.22, .20, .56, 'tuch_w', 1), ('j', .26, .66, .74, 'tuch_b', 1))),
    '_c': (1.70, (('t', -.78, .10, .82, 'tuch_w', 1), ('t', .16, .52, .40, 'tuch_p', 1), ('t', .56, .78, .34, 'tuch_p', 1))),
    '_d': (1.40, (('h', -.66, -.38, .34, 'tuch_r', 1), ('h', -.32, -.04, .34, 'tuch_g', 1), ('j', .02, .28, .40, 'tuch_n', 1), ('s', .34, .62, .20, 'tuch_w', 1))),
    '_e': (1.60, (('t', -.74, -.40, .62, 'tuch_s', 1), ('t', -.36, -.02, .56, 'tuch_streif', 1), ('t', .02, .36, .62, 'tuch_g', 1), ('t', .40, .72, .50, 'tuch_w', 1))),
    '_f': (1.55, (('j', -.70, -.30, .78, 'tuch_n', 1), ('h', -.24, .18, .58, 'tuch_b', 1), ('h', .24, .66, .56, 'tuch_w', 1), ('t', -.30, .40, .50, 'tuch_streif', 0))),
}
for n_, (br_, st_) in WAESCHE_.items():
    waesche(K.teil('anbau_waesche' + n_, 'anbau', platz='fenster', hoehe=-.20, anteil=.0065, geschosse='og', einmal=1), br_, st_)
b = K.teil('anbau_tenda', 'anbau', platz='fenster', hoehe=0, an=['og_a', 'og_s'], anteil=.006, geschosse='og', einmal=1)   # weißes Segeltuch, vom Fenstersturz schräg vor das Fenster gespannt
TX, TP = np.linspace(-.50, .50, 6), [(HF - .03, .035), (HF * .64, .30), (.45, .585), (.30, .600)]                  # Breite; (Höhe, Abstand zur Wand) von oben nach unten, zuletzt der hängende Saum
for (ya, za), (yb, zb) in zip(TP, TP[1:]):
    for i, (xa, xb) in enumerate(zip(TX, TX[1:])):
        w = lambda q, y: .020 * math.sin(q * 2.4) * (HF - .03 - y)                                            # leichte Wellen, nach unten stärker
        P_ = [(xa, yb, zb + w(i, yb)), (xb, yb, zb + w(i + 1, yb)), (xb, ya, za + w(i + 1, ya)), (xa, ya, za + w(i, ya))]
        stoff(b, *P_, 'tuch_w')
stange(b, (-.53, .475, .535), (.53, .475, .535), .020, 'eisen', n=3)   # Stange hinter dem Tuch
for s in (-1, 1):
    stange(b, (s * .52, .475, .535), (s * .52, .56, 0), .016, 'eisen', n=3)
for n_, m_, r_ in (('anbau_rohr', 'kupfer', .045), ('anbau_rohr_z', 'zink', .050)):   # Fallrohre: braun und zinkgrau
    b = K.teil(n_, 'anbau', platz='rand', dehnen=1, anteil=.6)
    b.dreh([(r_, 0), (r_, 3.0)], 0, .07, 7, m_)
    for y in (.42, 1.02, 1.62, 2.22, 2.82):
        b.quader(-r_ - .013, y, .0, r_ + .013, y + .008, .128, m_, ohne='h')
b = K.teil('kabel', 'lauf', breite=2.4, ebene=[1], anteil=.4, ecke=0, kern=0)          # Leitungen unter der Geschossgrenze, zwischen Schellen leicht durchhängend
for y0, z, d, h in ((-.31, .022, .016, .030), (-.345, .020, .012, .045), (-.36, .034, .010, .018)):
    Q = [(x, y0 - h * 4 * ((x % 1.2) / 1.2) * (1 - (x % 1.2) / 1.2), z) for x in (0, .3, .6, .9, 1.1999)]
    for x_ in (0, 1.2):
        for (xa, ya, za), (xb, yb, zb) in zip(Q, Q[1:]):
            stange(b, (xa + x_, ya, za), (xb + x_, yb, zb), d, 'kabel', n=3)
for x in (.0, 1.2):
    b.quader(x + .001, -.372, 0, x + .020, -.300, .042, 'blech', ohne='h')
b = K.teil('anbau_gas', 'anbau', platz='grenze', hoehe=0, anteil=.11, geschosse='eg', einmal=1)   # gelbe Gasleitung mit Zählerkasten
stange(b, (0, .06, .035), (0, 2.62, .035), .036, 'gas', n=6); stange(b, (0, 2.62, .040), (0, 2.62, -.02), .036, 'gas', n=6)
for y in (.35, 1.55, 2.30):
    b.quader(-.030, y, 0, .030, y + .02, .058, 'blech', ohne='h')
b.quader(-.17, .62, 0, .17, 1.10, .15, 'kasten', ohne='h'); b.quader(-.145, .645, .15, .145, 1.075, .156, 'kasten', ohne='h'); b.quader(.10, .84, .156, .12, .90, .166, 'dunkel', ohne='h')
b = K.teil('anbau_patera', 'anbau', platz='grenze', hoehe=2.05, anteil=.14, geschosse='og')   # rundes Steinrelief zwischen den Fenstern der Palazzi
KR = [(.24 * math.cos(t), .24 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]]
b.flaeche([(x, y, .035) for x, y in KR], 'patera'); b.zug([(0, 0), (0, .035)][::1], KR, 'stein')
b = K.teil('gurt_alt', 'lauf', breite=2.0, ebene=[1], anteil=1, kern=0)                # Steingurt über Erdgeschossen, deren Putz ganz abgefallen ist: dort endet der alte Putz
leiste(b, [(0, -.085), (.045, -.085), (.075, -.05), (.075, .045), (.05, .075), (0, .085)], 0, 2.0, 'stein_g')

# Hausnummern: jede Zahl ein eigenes Schild; in der Liste einer Spielart steht sie je Türart einmal, in der Höhe über dem Türrahmen. Das Haussystem sorgt dafür, dass ringsum keine zweimal hängt
for z_ in NUMMERN:
    b = K.teil('anbau_nr_%d' % z_, 'anbau', platz='mitte', einmal=1, anteil=.5, geschosse='eg')
    b.flaeche([(.150 * math.cos(w), .090 * math.sin(w), .005) for w in np.linspace(0, 2 * math.pi, 17)[:-1]], 'nr_%d' % z_)

# ---------- Musterblatt: weitere Schilder, Auslagen und Markisen. Das Teil selbst wird nicht ausgeliefert, aus ihm holen sich die weiteren Läden ihre Bilder im Atlas ----------
MUSTER = {   # Name: (Wort, Grund, Schrift, Vorlage des Schilds)
    'schild_panificio': (2, (.62, .50, .30), (.16, .055, .018), 'a'), 'schild_merletti': (6, (.72, .72, .68), (.03, .07, .20), 'a'), 'schild_alimentari': (5, (.030, .085, .045), (.80, .74, .56), 'a'),
    'schild_osteria': (3, (.20, .020, .018), (.80, .72, .52), 'b'), 'schild_legatoria': (7, (.10, .050, .022), (.78, .62, .30), 'c'),
}
HAT = {'venedig': ('a2', 'a3', 'a4', 'b2', 'c2'), 'palazzo': ('a4', 'b2', 'c2'), 'burano': ('a2', 'a3', 'a4', 'b2', 'c2')}[ART]   # weitere Läden dieser Spielart
FELD = {'a': (.98, .25, -.96, .005, 1.92, .24), 'b': (.86, .22, -.80, .01, 1.60, .20), 'c': (.95, .24, -.92, .005, 1.84, .23)}   # halbe Breite und Höhe der Tafel, Feld der Schrift darin
WAREN_NEU = {'brot': 2, 'spitze': 5, 'feinkost': 4, 'papier': 6}
for n_, l_ in (('schild_panificio', 'a2'), ('schild_merletti', 'a3'), ('schild_alimentari', 'a4'), ('schild_osteria', 'b2'), ('schild_legatoria', 'c2')):
    if l_ not in HAT:
        del MUSTER[n_]
WAREN_NEU = {n: z for n, z in WAREN_NEU.items() if {'brot': 'a2', 'spitze': 'a3', 'feinkost': 'a4', 'papier': 'c2'}[n] in HAT}
K.farbton('markise_w', (.60, .55, .44), rau=.9, schmutz=.5, var=.14, dichte=.5)
b = K.teil('dach_muster', 'dach')
for i, (n_, (z_, gr_, sc_, v_)) in enumerate(MUSTER.items()):
    X_, H_, fx, fy, fw, fh = FELD[v_]; y = 4. + i * .4
    schild(n_, z_, fx, y + fy, fw, fh, gr_, sc_); RE(b, -X_, y, X_, y + H_, 0, n_)
for i, (n_, z_) in enumerate(WAREN_NEU.items()):
    x = -3. + i * 1.4
    ware(n_, z_, x - .90, .455, 1.80, 1.80); RE(b, x - .555, .5, x + .555, 2.21, 0, n_)
for i, n_ in enumerate(('markise_r', 'markise_w')):
    RE(b, -3. + i * 2.4, 2.6, -.92 + i * 2.4, 3.1, 0, n_)
LAEDEN = {   # neuer Laden: (Vorlage, {Material der Vorlage: Material auf dem Musterblatt})
    'eg_laden_a2': ('eg_laden_a', {'schild_a': 'schild_panificio', 'aus_a': 'brot', 'markise': 'markise_r'}), 'eg_laden_a3': ('eg_laden_a', {'schild_a': 'schild_merletti', 'aus_a': 'spitze', 'markise': 'markise_w'}),
    'eg_laden_a4': ('eg_laden_a', {'schild_a': 'schild_alimentari', 'aus_a': 'feinkost'}),
    'eg_laden_b2': ('eg_laden_b', {'schild_b': 'schild_osteria'}), 'eg_laden_c2': ('eg_laden_c', {'schild_c': 'schild_legatoria', 'aus_c': 'papier'}),
}
LAEDEN = {n: v for n, v in LAEDEN.items() if n[9:] in HAT}


# ---------- Waren der ersten Reihe: eigene Körper hinter der Scheibe. Als eigene Teile gebacken und danach in die Läden gesetzt (neue_laeden); y = 0 ist der Boden der Auslage ----------
def koerper(b, x, z, prof, mat, n=8, y0=0.):
    b.dreh(prof, x, z, n, mat, y0=y0)


def laib(b, x, y, z, rx, ry, rz, mat, dreh=0.):
    """Brotlaib, Kissen: gestauchte Kugel"""
    n, m = 7, 4; P = []
    for j in range(m + 1):
        v = -math.pi / 2 + math.pi * j / m
        P.append([(math.cos(v) * math.sin(2 * math.pi * i / n), math.sin(v), math.cos(v) * math.cos(2 * math.pi * i / n)) for i in range(n)])
    c, s_ = math.cos(dreh), math.sin(dreh); o = b._insel()
    def q(p):
        a_, h, t = p[0] * rx, p[1] * ry, p[2] * rz
        return (x + a_ * c + t * s_, y + h, z - a_ * s_ + t * c)
    for j in range(m):
        for i in range(n):
            k = (i + 1) % n; F = [P[j][i], P[j][k], P[j + 1][k], P[j + 1][i]]
            if j == 0:
                F = [F[0], F[2], F[3]]
            elif j == m - 1:
                F = F[:3]
            b.flaeche([q(p) for p in F], mat, [(o + (i + (d in (1, 2))) * rx * .8, (j + (d in (2, 3))) * ry * .8) for d in ((0, 1, 2, 3) if len(F) == 4 else (0, 2, 3) if j == 0 else (0, 1, 2))])


def w_masken(b, x):
    MASKE = [(.0, 0), (.045, .03), (.074, .10), (.070, .17), (.036, .225), (.0, .24)]
    for i, (dx, y, m_) in enumerate(((-.42, .10, 'w_weiss'), (-.21, .34, 'w_gold'), (.0, .12, 'w_rot'), (.21, .36, 'w_weiss'), (.42, .10, 'w_gold'))):
        z = -.27 - .06 * (i % 2)
        b.quader(x + dx - .006, 0, z - .03, x + dx + .006, y + .10, z - .02, 'eisen', ohne='uho'); b.quader(x + dx - .05, 0, z - .06, x + dx + .05, .012, z + .02, 'eisen', ohne='u')
        schale(b, [(r * 1.05, yy) for r, yy in MASKE], x + dx, z - .02, y, [R(-85 + 34 * q) for q in range(6)], .035, m_)
        for s in (-1, 1):                                                  # Augen
            RE(b, x + dx + s * .030 - .015, y + .128, x + dx + s * .030 + .015, y + .148, z + .052, 'dunkel')
        if i % 2:                                                          # Federn
            for w in range(-3, 4):
                e = R(w * 17); p, q = (x + dx + .05 * math.sin(e), y + .20 + .02 * math.cos(e)), (x + dx + .15 * math.sin(e), y + .20 + .17 * math.cos(e)); nx, ny = math.cos(e) * .016, -math.sin(e) * .016
                b.flaeche([(p[0] - nx, p[1] - ny, z), (p[0] + nx, p[1] + ny, z), (q[0] + nx * .7, q[1] + ny * .7, z + .015), (q[0] - nx * .7, q[1] - ny * .7, z + .015)], 'w_blau' if i == 1 else 'w_rot')


def w_brot(b, x):
    for dx, z in ((-.28, -.30), (.28, -.30)):                               # flache Körbe
        koerper(b, x + dx, z, [(.15, 0), (.20, .10), (.215, .10), (.19, .02), (.0, .02)], 'w_korb', 10)
        for i in range(5):
            w = i * 1.26; laib(b, x + dx + .095 * math.sin(w), .115 + .012 * (i % 2), z + .085 * math.cos(w), .082, .050, .055, 'w_brot' if i % 2 else 'w_kruste', w)
        laib(b, x + dx, .165, z, .10, .055, .062, 'w_brot', .5)
    for i in range(5):                                                      # Stangenbrote stehen hinten
        laib(b, x - .09 + i * .045, .24, -.40 + .02 * (i % 2), .030, .25, .030, 'w_kruste' if i % 2 else 'w_brot')


def w_vasen(b, x):
    F = [[(.03, 0), (.062, .07), (.066, .13), (.028, .20), (.024, .25), (.045, .30), (.036, .30)], [(.045, 0), (.045, .01), (.010, .03), (.010, .12), (.050, .17), (.056, .24), (.046, .24)], [(.05, 0), (.085, .06), (.095, .11), (.082, .11), (.0, .03)]]
    for dx, y, z, f, m_, g in ((-.42, 0, -.26, 0, 'w_blau', 1.15), (-.24, 0, -.22, 2, 'w_rot', 1.), (-.08, 0, -.31, 0, 'w_tuerkis', 1.5), (.07, 0, -.21, 1, 'w_gold', .9), (.20, 0, -.29, 0, 'w_rot', 1.05), (.33, 0, -.22, 2, 'w_tuerkis', 1.1), (.45, 0, -.31, 0, 'w_blau', 1.45)):
        koerper(b, x + dx, z, [(r * g, h * g) for r, h in F[f]], m_, 9, y)
    for dx, m_, g in ((-.33, 'w_gold', .8), (.27, 'w_weiss', .85), (.03, 'w_blau', .8)):      # zweite Reihe auf einem Brett
        koerper(b, x + dx, -.40, [(r * g, h * g) for r, h in F[0]], m_, 8, .42)
    b.quader(x - .50, .40, -.45, x + .50, .418, -.34, 'auslage', ohne='h')


def w_spitze(b, x):
    for dx, z in ((-.34, -.30), (.02, -.27), (.36, -.31)):                  # über Kegel drapierte Decken
        koerper(b, x + dx, z, [(.150, 0), (.138, .03), (.155, .05), (.118, .17), (.055, .30), (.0, .325)], 'w_weiss', 12)
    for dx, h in ((-.17, 5), (.20, 4)):                                     # gefaltete Stapel
        for i in range(h):
            b.quader(x + dx - .075 + .004 * (i % 2), i * .026, -.25 - .10, x + dx + .075 - .005 * (i % 3), i * .026 + .023, -.18, 'w_weiss' if i != 2 else 'w_brot', ohne='uh')
    o_ = 13                                                                 # Spitzenborte oben im Fenster
    for i in range(o_):
        xa, xb = x - .53 + i * 1.06 / o_, x - .53 + (i + 1) * 1.06 / o_; z0, z1 = -.20 - .02 * (i % 2), -.20 - .02 * ((i + 1) % 2)
        b.flaeche([(xa, 1.45, z0), ((xa + xb) / 2, 1.39, (z0 + z1) / 2), (xb, 1.45, z1), (xb, 1.70, z1), (xa, 1.70, z0)], 'w_weiss')


def w_feinkost(b, x):
    for i, dx in enumerate((-.45, -.33, -.21, -.09)):                       # Gläser
        koerper(b, x + dx, -.23 - .05 * (i % 2), [(.045, 0), (.05, .02), (.05, .12), (.038, .135)], ('w_gruen', 'w_rot', 'w_gold')[i % 3], 9); koerper(b, x + dx, -.23 - .05 * (i % 2), [(.042, .135), (.042, .16), (.0, .162)], 'w_weiss', 9)
    for y, r in ((0, .15), (.10, .13), (.19, .10)):                         # Käselaibe
        koerper(b, x + .16, -.32, [(r, 0), (r + .008, .02), (r + .008, .07), (r, .09), (.0, .09)], 'w_gold' if y != .10 else 'w_kruste', 12, y)
    for i, dx in enumerate((.36, .46)):
        koerper(b, x + dx, -.25, [(.042, 0), (.042, .20), (.015, .27), (.015, .33), (.0, .33)], ('w_flasche', 'w_gruen')[i], 8)
    b.quader(x - .50, 1.555, -.31, x + .50, 1.575, -.29, 'eisen', ohne='h')
    for i in range(7):                                                      # Salami an der Stange
        dx = -.44 + i * .145; koerper(b, x + dx, -.30, [(.0, 0), (.032, .03), (.034, .16), (.030, .28 + .03 * (i % 3)), (.006, .33 + .03 * (i % 3))], 'w_rot' if i % 3 else 'w_leder', 7, 1.55 - .33 - .03 * (i % 3))


def w_wein(b, x):
    FL = [(.036, 0), (.038, .01), (.038, .19), (.014, .25), (.014, .315), (.0, .315)]
    for i, (dx, z) in enumerate(((-.17, -.24), (-.06, -.21), (.06, -.25), (.17, -.21), (-.11, -.35), (.0, -.36), (.12, -.35))):
        koerper(b, x + dx, z, FL, 'w_flasche' if i % 3 else 'w_leder', 8, .10 if i > 3 else 0.)
        schale(b, [(.0392, .06), (.0392, .14)], x + dx, z, .10 if i > 3 else 0., [R(-60 + 40 * q) for q in range(4)], .026, 'w_weiss' if i % 2 else 'w_gold')
    b.quader(x - .22, 0, -.42, x + .22, .10, -.30, 'w_korb', ohne='uh')


def w_papier(b, x):
    F = ('w_leder', 'w_blau', 'w_rot', 'w_gruen', 'w_gold')
    t = -.50
    for i in range(11):                                                     # Buchrücken
        d = .030 + .012 * ((i * 7) % 3); h = .20 + .035 * ((i * 5) % 4); b.quader(x + t, 0, -.40, x + t + d - .003, h, -.23 - .012 * (i % 3), F[(i * 3) % 5], ohne='uh'); t += d
    for i in range(4):                                                      # liegender Stapel
        b.quader(x + .02 + .008 * (i % 2), i * .034, -.36, x + .24 - .010 * (i % 3), i * .034 + .031, -.19, F[(i + 1) % 5], ohne='uh')
    for dx, h, m_ in ((.36, .27, 'w_rot'), (.47, .21, 'w_blau')):          # aufgestellte Mappen
        b.viereck((x + dx - .08, 0, -.22), (x + dx + .05, 0, -.20), (x + dx + .05, h, -.29), (x + dx - .08, h, -.31), m_)
    b.quader(x - .50, .52, -.44, x + .50, .535, -.33, 'auslage', ohne='h')
    for i in range(9):
        b.quader(x - .46 + i * .105, .535, -.42, x - .46 + i * .105 + .07, .535 + .13 + .03 * (i % 3), -.36, F[(i * 2 + 1) % 5], ohne='uh')


LX, LXB, LYA, LYB = .36, .66, .545, .665                                    # Mitte der Schaufenster und Boden der Auslage, siehe ladenfeld
WAREN_3D = {'masken': w_masken, 'brot': w_brot, 'vasen': w_vasen, 'spitze': w_spitze, 'feinkost': w_feinkost, 'wein': w_wein, 'papier': w_papier}
for n_, f_ in WAREN_3D.items():
    f_(K.teil('dach_w_' + n_, 'dach'), 0.)
ERSTE_REIHE = {   # Laden: (Waren, [Orte])
    'eg_laden_a': ('masken', [(-LX, LYA)]), 'eg_laden_a2': ('brot', [(-LX, LYA)]), 'eg_laden_a3': ('spitze', [(-LX, LYA)]), 'eg_laden_a4': ('feinkost', [(-LX, LYA)]),
    'eg_laden_b': ('wein', [(-LXB, LYB), (LXB, LYB)]), 'eg_laden_b2': ('wein', [(-LXB, LYB), (LXB, LYB)]), 'eg_laden_c': ('vasen', [(LX, LYA)]), 'eg_laden_c2': ('papier', [(LX, LYA)]),
}



def hilfsteil(name):
    """Musterblatt und Waren: werden mitgebacken, aber nicht als eigene Teile ausgeliefert"""
    return name == 'dach_muster' or name.startswith('dach_w_')


def ecken(teil, material):
    """Alle Ecken der Flächen eines Teils mit diesem Material nach dem Backen: [(x, y), (u, v)]"""
    me, i = teil.ob.data, K.mats[material]['i']
    uv = me.uv_layers.active.data
    return [((me.vertices[me.loops[l].vertex_index].co.x, me.vertices[me.loops[l].vertex_index].co.z), tuple(uv[l].uv)) for p in me.polygons if p.material_index == i for l in p.loop_indices]


def neue_laeden(teile):
    """Kopiert Ladenfronten und legt Schild und Auslage auf andere Stellen des Atlas (die Felder des Musterblatts)"""
    nach, bau = {t['name']: t for t in teile}, {t.name: t for t in K.teile}
    out = [t for t in teile if not hilfsteil(t['name'])]
    for name, (vorlage, tausch) in LAEDEN.items():
        if vorlage not in nach:                                          # diese Spielart führt den Laden nicht
            continue
        d = {k: v.copy() if hasattr(v, 'copy') else v for k, v in nach[vorlage].items()}; d['name'] = name
        for alt_m, neu_m in tausch.items():
            q, z = ecken(bau[vorlage], alt_m), ecken(bau['dach_muster'], neu_m)
            (qx0, qy0), (qx1, qy1) = np.min([p for p, _ in q], 0), np.max([p for p, _ in q], 0)
            (zx0, zy0), (zx1, zy1) = np.min([p for p, _ in z], 0), np.max([p for p, _ in z], 0)
            eck = {(round((p[0] - zx0) / (zx1 - zx0)), round((p[1] - zy0) / (zy1 - zy0))): np.array(u) for p, u in z}
            alte, n = {(round(p[0], 3), round(p[1], 3), round(u[0], 4), round(u[1], 4)) for p, u in q}, 0
            for i in range(len(d['pos'])):
                x, y = float(d['pos'][i][0]), float(d['pos'][i][1])
                if (round(x, 3), round(y, 3), round(float(nach[vorlage]['uv'][i][0]), 4), round(float(nach[vorlage]['uv'][i][1]), 4)) in alte:
                    s_, t_ = (x - qx0) / (qx1 - qx0), (y - qy0) / (qy1 - qy0); n += 1
                    d['uv'][i] = (1 - t_) * ((1 - s_) * eck[0, 0] + s_ * eck[1, 0]) + t_ * ((1 - s_) * eck[0, 1] + s_ * eck[1, 1])
            assert n >= 4, (name, alt_m, n)
        out.append(d)
    for d in out:                                                        # Waren der ersten Reihe in die Schaufenster stellen
        w = nach.get('dach_w_%s' % ERSTE_REIHE.get(d['name'], (None,))[0])
        for ort in ERSTE_REIHE[d['name']][1] if w else ():
            n = len(d['pos'])
            d['idx'] = np.concatenate([d['idx'], w['idx'] + n]).astype(np.uint32)
            d['pos'] = np.concatenate([d['pos'], w['pos'] + np.array([ort[0], ort[1], 0], np.float32)]).astype(np.float32)
            for k in ('nor', 'uv', 'col'):
                d[k] = np.concatenate([d[k], w[k]])
    return out


# ---------- Kachelbare Flächen ----------
def gitter_(n, saat, zx, zy):
    """Weiche Flecken 0 bis 1 aus einem Zufallsgitter mit zx mal zy Zellen, nahtlos kachelbar"""
    g = np.random.RandomState(saat).rand(zy, zx).astype(np.float32)
    def achse(z):
        p = (np.arange(n) + .5) / n * z; i = np.floor(p).astype(int); t = (p - i).astype(np.float32)
        return i % z, (i + 1) % z, t * t * (3 - 2 * t)
    (a, b_, t), (c, d, s) = achse(zy), achse(zx)
    ob = g[a][:, c] * (1 - s)[None, :] + g[a][:, d] * s[None, :]; un = g[b_][:, c] * (1 - s)[None, :] + g[b_][:, d] * s[None, :]
    return (ob * (1 - t)[:, None] + un * t[:, None])[:, :, None]


koernung = lambda n, saat, zellen: gitter_(n, saat, zellen, zellen)


def zonen(lin, weite, breite, g):
    """Verstärkt die Unterschiede ab der Größe `weite` (Meter): von Ziegel zu Ziegel, von Fleck zu Fleck. Feines bleibt, wie es ist. Nahtlos, weil über das Spektrum gerechnet"""
    n = lin.shape[0]; f = np.fft.fftfreq(n) * n / breite; G = np.exp(-2 * (math.pi * weite) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    t = np.real(np.fft.ifft2(np.fft.fft2(lin.mean(2)) * G)); return (lin * np.clip(t / t.mean(), .3, 3)[:, :, None] ** g).astype(np.float32)


KACHEL_VON = {'putz': 'venedig', 'ziegel': 'venedig', 'dach': 'venedig', 'quader': 'palazzo', 'glatt': 'burano'}   # welcher Lauf die Kachel schreibt; die anderen verweisen nur darauf


def kachel(schluessel, tex, breite, hell=None, farbe=(1, 1, 1), orm=False, n=1024, nn=None, kontrast=1., quer=False, nach=None, mal=1, guete=86, guete_n=88):
    """Kachelbares Foto unter eigenem Dateinamen (venedig_k_<schlüssel>). quer: das Foto ist doppelt so breit wie hoch (2:1) und wird zweimal übereinandergelegt,
    sonst wären die Ziegel doppelt so hoch wie in Wirklichkeit. nach: Funktion, die das lineare Bild noch verändert. mal: das Foto liegt so oft nebeneinander und übereinander in der Kachel (nach verdeckt die Wiederholung)"""
    if REGELN or (PROBE and PROBE != 'kachel'):
        return
    d = 'venedig_k_' + schluessel
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    if K._tex(tex, 'normal'):
        e['n'] = d + '_n.webp'
    if orm:
        e['orm'] = d + '_orm.webp'
    K._tex(tex, 'color')                                                 # trägt die Quelle ein
    K.kacheln[schluessel] = e
    if KACHEL_VON[schluessel] != ART:
        return
    def hol(karte, daten, m=n):
        p = K._tex(tex, karte)
        if not p:
            return None
        x = lade(p, m // mal, daten)[:, :, :3]
        if quer:
            h = x.reshape(m // 2, 2, m, 3).mean(1)
            x = np.concatenate([h, h], 0)
        return np.tile(x, (mal, mal, 1)) if mal > 1 else x
    lin = von_srgb(hol('color', False))
    if hell:
        lin = (lin / np.maximum(lin.reshape(-1, 3).mean(0), .02)) ** kontrast * hell
    lin = lin * np.array(farbe, np.float32)
    if nach:
        lin = nach(lin)
    c = nach_srgb(np.clip(lin, 0, 1)).astype(np.float32); hl = (c * np.array([.3, .59, .11], np.float32)).sum(2) * 255
    print('Kachel %-7s Helligkeit %.0f, Streuung %.0f, je Meter %.0f Punkte' % (schluessel, hl.mean(), hl.std(), n / breite))
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, guete)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), guete - 4)
    if 'n' in e:
        schreibe(os.path.join(K.aus, d + '_n.webp'), hol('normal', True, nn or n), guete_n)
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), o, guete_n)


def salz(lin):
    """Alter Ziegel der Lagune: jeder Ziegel in eigenem Ton (rosa, rot, gelblich, fast schwarz), Ausblühungen, stellenweise Reste von Kalkschlämme"""
    n = lin.shape[0]; lin = zonen(lin, .030, 2.2, 1.6); lum = lin.mean(2, keepdims=True); g = float(lum.mean())
    fein = koernung(n, 11, 13) * .5 + koernung(n, 12, 31) * .3 + koernung(n, 13, 67) * .2   # Flecken von 3 bis 17 cm: klein genug, dass die Wiederholung alle 2,2 m nicht auffällt
    f = np.clip((fein - .54) / .2, 0, 1) * np.clip(lum / g - .45, 0, 1) * .32
    w = koernung(n, 14, 11); lin = lin * (.80 + .40 * koernung(n, 9, 9)) * (1 + (w - .5) * np.array([.10, .02, -.10], np.float32))
    lin = lin * (1 - f) + np.array([.62, .57, .50], np.float32) * f
    l = lin.mean(2, keepdims=True); lin = lin * np.clip(l / l.mean(), 0.15, 4) ** .30                 # Fotos aus Venedig streuen in der Helligkeit um 24 bis 32: die Ziegel müssen sich deutlich voneinander abheben
    return lin * float(l.mean() / lin.mean()) * 1.03


def entfaerbt(lin):
    """Putzfoto: rosa und grünliche Stellen fast ganz grau, sonst kippt jede Hausfarbe fleckig ins Rosa"""
    lum = (lin * np.array([.3, .59, .11], np.float32)).sum(2, keepdims=True)
    return lum * .75 + lin * .25


def putzbild(lin):
    """Verwitterter Putz, 3,6 m breit: ruhige Fläche mit Wolken von 20 bis 50 cm, wenigen blassen und dunklen Bahnen vom Regen, ausgebesserten Stellen mit Kante, Körnung. Nichts davon ist so auffällig, dass man die Wiederholung zählt"""
    lin = entfaerbt(lin); n = lin.shape[0]
    hell = np.clip((gitter_(n, 21, 13, 2) * .5 + gitter_(n, 22, 41, 3) * .5 - .58) / .30, 0, 1); dunkel = np.clip((gitter_(n, 23, 17, 2) * .5 + gitter_(n, 24, 37, 3) * .5 - .60) / .28, 0, 1)
    wolke = koernung(n, 25, 9) * .5 + koernung(n, 27, 21) * .3 + koernung(n, 28, 47) * .2
    f = (1 + .28 * hell) * (1 - .30 * dunkel) * (.70 + .60 * wolke) * (.95 + .10 * koernung(n, 26, 140))
    m = koernung(n, 31, 6) * .62 + koernung(n, 32, 19) * .26 + koernung(n, 33, 53) * .12 - .66                  # Flicken: scharfe, unregelmäßige Ränder
    f = f * (1 + .13 * np.clip(m / .010, 0, 1)) * (1 - .20 * np.exp(-(m / .007) ** 2))
    lin = lin * f; return lin / lin.mean() * .70


def dachton(lin):
    """Mönch und Nonne: das Foto ist grell orange; alte Dächer sind blasser, mit ockerfarbenen, grauen und dunklen Ziegeln und hellen Flechten"""
    lin = zonen(lin, .07, 2.5, .9); n = lin.shape[0]; lum = (lin * np.array([.3, .59, .11], np.float32)).sum(2, keepdims=True)
    lin = (lin * .38 + lum * np.array([1.21, .97, .78], np.float32) * .62) * 1.52 * (.78 + .44 * koernung(n, 3, 12))
    fl = np.clip((koernung(n, 8, 15) * .6 + koernung(n, 18, 41) * .4 - .56) / .16, 0, 1) * np.clip((lum - .12) / .2, 0, 1)
    return lin * (1 - .45 * fl) + np.array([.50, .49, .40], np.float32) * lum / .3 * .45 * fl


kachel('putz', 'red_plaster_weathered', 3.6, hell=.72, nach=putzbild, n=1280, nn=1024, mal=2, guete=80)      # streifig verwitterter Putz, farblos: die Hausfarbe kommt von der Seite
kachel('ziegel', 'Bricks094', 2.2, farbe=(1.14, .985, .925), quer=True, nach=salz, guete=82, guete_n=78)                # alter Ziegel: unter abgeplatztem Putz und als ganze Wand
kachel('quader', 'white_sandstone_blocks_02', 2.4, hell=.60, farbe=(1., .98, .94), nach=lambda l: zonen(l, .10, 2.4, .8), nn=512, guete=82)   # istrischer Stein der Palazzi
kachel('glatt', 'plastered_wall', 2.2, hell=.86, nn=512)                                                    # glatter, jedes Jahr gestrichener Putz auf Burano
kachel('dach', 'clay_roof_tiles_02', 2.5, orm=True, nach=dachton, guete=82, guete_n=78)
if PROBE == 'kachel':
    sys.exit(0)

# ---------- Regeln ----------
PUTZ_F = ['#d9a077', '#e0b080', '#e6c89e', '#e2d4b8', '#ecdabb', '#d2ba96', '#dccbab', '#dd9b8b', '#dd8b78', '#dba794', '#e2ba9f', '#dcab92', '#e8dfcc', '#d3cabb', '#d2ac84', '#c5bcab', '#dc9c7e', '#d98d79', '#dfb970', '#eed9a8']   # Creme, Ocker, Rosa, Grau, ausgeblichenes Rot
GRUEN = ['#1f3a2c', '#24402f', '#2b3b33', '#1c3328', '#27503a', '#1f3a2c', '#24402f', '#3a2a1c', '#4a3424', '#5a4632']                                                 # Läden: meist dunkelgrün, einige braun
ZIEGEL_F = ['#fff0e2', '#f4e0d2', '#ead3c4', '#ffe8d4']
NASS = {'algen': 0, 'feucht': .42, 'flecken': .28, 'laufspuren': .60}          # Verwitterung auf dem Land: feuchter Fuß mit Salzrand, senkrechte Spuren unter Bänken und Traufe, kein Grün
SICHT = {'name': 'ziegel', 'kachel': 'ziegel', 'abplatzen': 0, **NASS, 'feucht': .22, 'flecken': .5, 'farben': ZIEGEL_F}
# Erdgeschosse, deren Putz fast ganz abgefallen ist: Ziegel, dazwischen unregelmäßige Reste. Darüber liegt immer der Steingurt gurt_alt. Unter Putz haben die Reste den Ton des Hauses, unter Sichtziegel sind sie vergilbt
ALTPUTZ = {'name': 'altputz', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': 1.16, **NASS, 'hausfarbe': .94, 'nur': 'eg'}
ALTPUTZ_Z = {**{k: v for k, v in ALTPUTZ.items() if k != 'hausfarbe'}, 'name': 'altputz_z', 'farben': ['#c2b290', '#b5a688', '#cbb994', '#b9a27c']}
STEIN = {'name': 'quader', 'kachel': 'quader', 'abplatzen': 0, **NASS, 'feucht': .3, 'flecken': .6, 'laufspuren': .75, 'farben': ['#f6f1e6', '#efe8da', '#fbf7ee', '#e8e1d2']}
DACH = lambda kamine, **mehr: {'form': 'walm', 'neigung': 22, 'ueberstand': .32, 'kachel': 'dach', 'farben': ['#ffffff', '#f1e6dc', '#e6ddd3', '#fff0e2'], 'rinne': '#5d4b3d', 'kamine': kamine, 'zurStrasse': -1, **mehr}
WOHNHAUS = {
    'feld': [2.3, 3.1], 'geschoss': 3.15, 'erdgeschoss': 3.5, 'rand': .45,
    'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .68, **NASS, 'gewicht': 1.9},      # Putz bis zum Boden, am Fuß abgeplatzt
    'waende': [{'name': 'putz_s', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .58, **NASS, 'feucht': .30, 'gewicht': 1.3},      # mit Steinsockel
               {'name': 'putz_alt', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .74, **NASS, 'gewicht': .6, 'eg': 'altputz'}, {**SICHT, 'gewicht': .5}, {**SICHT, 'name': 'ziegel_alt', 'gewicht': .3, 'eg': 'altputz_z'}, ALTPUTZ, ALTPUTZ_Z],
    'brandwand': {'art': 'ziegel'},
    'farben': {'wand': PUTZ_F, 'akzent': GRUEN},
    'dach': DACH(1.1),
    'haus': {'breite': [5, 10.5], 'traufsprung': 1.5},
    'balkon': .24, 'balkonGeschosse': [1, 2], 'edel': .16, 'band': .45, 'dg': .55, 'symmetrie': .45, 'streuung': .16,
    'tueren': {'abstand': 9, 'mitte': .45, 'wand': 2.4, 'anteil': .75}, 'hof': {'fenster': .7},
}
PALAZZO = {
    'feld': [3.7, 4.7], 'geschoss': 3.5, 'erdgeschoss': 3.8, 'rand': .5,
    'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .42, **NASS, 'gewicht': 2.6},
    'waende': [{'name': 'putz_stein', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .36, **NASS, 'gewicht': .6, 'eg': 'quader_eg'},
               {'name': 'putz_alt', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .52, **NASS, 'gewicht': .35, 'eg': 'altputz'},
               {**SICHT, 'gewicht': .30}, {**SICHT, 'name': 'ziegel_alt', 'gewicht': .18, 'eg': 'altputz_z'}, {**STEIN, 'gewicht': .30}, {**STEIN, 'name': 'quader_eg', 'nur': 'eg'}, ALTPUTZ, ALTPUTZ_Z],
    'brandwand': {'art': 'ziegel'},
    'farben': {'wand': ['#dc8a76', '#dc9c7e', '#e0b080', '#e6c89e', '#e2d4b8', '#dba794', '#ecdabb', '#d68c78', '#e2ba9f', '#e8dfcc', '#d2ba96'], 'akzent': GRUEN},
    'dach': DACH(2.2), 'haus': {'breite': [13, 22], 'traufsprung': 1.2},
    'balkon': .95, 'balkonGeschosse': [1, 2], 'edel': 0, 'band': .9, 'baender': 'alle', 'dg': 1, 'symmetrie': .9, 'streuung': .1,
    'tueren': {'abstand': 16, 'mitte': .5, 'wand': 3.0, 'anteil': .9}, 'hof': {'fenster': .7},
}
BURANO = {
    'feld': [2.05, 2.75], 'geschoss': 2.65, 'erdgeschoss': 2.75, 'rand': .35,
    'wand': {'name': 'glatt', 'kachel': 'glatt', 'mauer': 'ziegel', 'abplatzen': 0, 'feucht': .15, 'feuchtFarbe': '#cfc8bc', 'algen': 0, 'flecken': .05, 'laufspuren': .12},   # gleichmäßige Farbe bis zum Boden, am Fuß etwas blasser
    'waende': [{**SICHT, 'nur': 'eg'}],                                   # nur für die Brandwände
    'brandwand': {'art': 'ziegel'},
    'farben': {'wand': ['#2b6fb0', '#d8402f', '#edc46c', '#3d9150', '#dc6a92', '#7d4e9c', '#e87a30', '#33a39c', '#f2f0e8', '#8fc4da', '#ab4237', '#f0d784', '#8bb052', '#26437f', '#dcb088', '#3a9bc4'],
               'akzent': ['#f0efe8', '#1f5a3a', '#2a6b48', '#4a3222', '#ece8dc', '#3a2a1c', '#24406b', '#1f5a3a']},
    'dach': DACH(.9), 'haus': {'breite': [4.6, 7.6], 'traufsprung': .7},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'symmetrie': .35, 'streuung': .05,
    'tueren': {'abstand': 6, 'mitte': .35, 'wand': 2.2, 'anteil': .8}, 'hof': {'fenster': .6},
}

# ---------- Teileliste je Spielart: (Teilname, {Angaben, die hier anders sind; None löscht eine Angabe}). Ein Teil darf mehrfach vorkommen (etwa als og und eg) ----------
T = lambda name, **anders: (name, anders)
UEBER_TUER = {'eg_tuer': 2.47, 'eg_tuer_b': 2.62, 'eg_tuer_c': 2.33, 'eg_tuer_vorhang': 2.33, 'eg_tuer_vorhang_b': 2.33}      # Mitte des Nummernschilds über dem Fußboden
NR = lambda anzahl, *tueren: [T('anbau_nr_%d' % z, an=[t for t in tueren if UEBER_TUER[t] == y], hoehe=y) for y in sorted({UEBER_TUER[t] for t in tueren}) for z in NUMMERN[:anzahl]]
KAMINE = [T('dach_kamin'), T('dach_kamin_b'), T('dach_kamin_c'), T('dach_altana')]
FEN = [T('eg_fenster', gewicht=1.9), T('eg_fenster_b', gewicht=.7), T('eg_fenster_c', gewicht=.35)]
LEINEN = ['anbau_waesche' + n for n in WAESCHE_]
ROHRE = lambda braun, grau, anteil: [T('anbau_rohr', familien=braun, anteil=anteil), T('anbau_rohr_z', familien=grau, anteil=anteil)]      # je Haus eine Sorte, nach der Fensterfamilie
LAMPE = T('anbau_lampe', kasten=[-.42, -.52, 0, .42, .30, 1.13])          # größerer Kasten: 30 cm Abstand zu Ladenschildern
NICHT_ALT = ['putz', 'putz_s', 'ziegel', 'quader', 'putz_stein']                    # an Häusern mit gurt_alt kein zweites Band
EGF = dict(rolle='eg', art='fenster', familie=None, sitz=1.0)             # auf Burano sitzen unten dieselben Fenster wie oben
LISTE, SATZ, FLIESEN = {
    'venedig': ([T('og_a'), T('og_zu'), T('og_halb'), T('og_blumen'), T('og_s'), T('og_s_zu'), T('og_s_halb'), T('og_s_blumen'), T('og_ohne'), T('og_rund', edel=None, familie='rundum', gewicht=.35), T('og_kiel'), T('og_rund'), T('og_bifora'), T('og_trifora_b'), T('og_balkon'),
        T('dg_a'), T('dg_oval', gewicht=.7), T('eg_tuer'), T('eg_tuer_b'), T('eg_tuer_c'), *FEN,
        T('eg_laden_a', gewicht=.20), T('eg_laden_a2', gewicht=.16), T('eg_laden_a3', gewicht=.12), T('eg_laden_a4', gewicht=.15), T('eg_laden_b', gewicht=.18), T('eg_laden_b2', gewicht=.14), T('eg_laden_c', gewicht=.18), T('eg_laden_c2', gewicht=.14),   # zusammen gut ein Viertel der Felder im Erdgeschoss
        T('eg_wassertor', gewicht=.22), T('sims', traufe=1), T('sockel', waende=['putz_s', 'putz_alt', 'ziegel']), T('band', waende=NICHT_ALT), T('gurt_alt', waende=['putz_alt', 'ziegel_alt']), T('ecke', waende=['putz', 'putz_s']), *KAMINE, *NR(30, 'eg_tuer', 'eg_tuer_b', 'eg_tuer_c'),
        LAMPE, *[T(n) for n in LEINEN], T('anbau_tenda'), *ROHRE(['laeden', 'rundum'], ['scuri', 'schlicht'], .6), T('anbau_gas'), T('kabel')], WOHNHAUS, ['putz', 'ziegel', 'dach']),
    'palazzo': ([T('pal_kiel', gewicht=.9), T('pal_spitz', gewicht=.8), T('pal_rund'), T('pal_recht', gewicht=1.1), T('pal_laden', gewicht=1.2), T('pal_gotik4'), T('pal_gotik5'), T('pal_rund3'), T('pal_recht3'), T('pal_eisen3'), T('dg_klein'),
        T('eg_tuer_b', gewicht=1.5), T('eg_tuer', gewicht=1), T('eg_fenster', gewicht=1.6, sitz=1.55), T('eg_fenster_c', gewicht=.15, sitz=1.55), T('eg_wassertor', gewicht=.8),
        T('eg_laden_a', gewicht=.08), T('eg_laden_a4', gewicht=.07), T('eg_laden_b', gewicht=.08), T('eg_laden_b2', gewicht=.07),
        T('sims', traufe=1), T('sockel'), T('band', waende=NICHT_ALT), T('gurt_alt', waende=['putz_alt', 'ziegel_alt']), T('ecke'), T('dach_kamin', gewicht=3), T('dach_kamin_c'), T('dach_altana', gewicht=.8), *NR(20, 'eg_tuer', 'eg_tuer_b'),
        LAMPE, T('anbau_patera', kasten=[-.37, -.30, 0, .37, .30, .04]), *ROHRE(['pkiel', 'pspitz', 'prund'], ['precht', 'pladen'], .5), T('kabel', anteil=.2)], PALAZZO, ['putz', 'ziegel', 'quader', 'dach']),   # patera: das Haussystem duldet 12 cm Überdeckung, darum ein größerer Kasten
    'burano': ([T('og_s'), T('og_s_zu'), T('og_s_halb'), T('og_s_blumen', gewicht=.9), T('og_a', gewicht=.6), T('og_blumen', gewicht=.5), T('og_zu', gewicht=.25),
        T('eg_tuer_vorhang', gewicht=.9), T('eg_tuer_vorhang_b', gewicht=.8), T('eg_tuer_c', gewicht=1.6), T('og_s', gewicht=1.2, **EGF), T('og_a', gewicht=.8, **EGF), T('og_s_blumen', gewicht=.7, **EGF), T('og_blumen', gewicht=.6, **EGF), T('og_s_zu', gewicht=.4, **EGF), T('eg_fenster', gewicht=.35, sitz=1.0),
        T('eg_laden_a3', gewicht=.20), T('eg_laden_c', gewicht=.09), T('eg_laden_b2', gewicht=.09), T('eg_laden_a2', gewicht=.07), T('eg_laden_a4', gewicht=.07), T('eg_laden_c2', gewicht=.05),
        T('bu_sims'), T('dach_kamin', gewicht=.5), T('dach_kamin_b', gewicht=1.5), T('dach_kamin_c', gewicht=1), *NR(24, 'eg_tuer_vorhang', 'eg_tuer_vorhang_b', 'eg_tuer_c'),
        T('anbau_lampe', anteil=.03, hoehe=2.62, kasten=[-.42, -.52, 0, .42, .30, 1.13]), T('anbau_tenda', anteil=.02, an=['og_s', 'og_a']), *[T(n, anteil=.010) for n in LEINEN], *ROHRE(['laeden'], ['scuri'], .6), T('anbau_gas', anteil=.12), T('kabel', anteil=.3)], BURANO, ['glatt', 'ziegel', 'dach']),
}[ART]
K.regeln = SATZ
# Nur was diese Spielart zeigt, kommt in ihren Atlas: so bleiben über 120 Punkte je Meter
brauch = {n for n, _ in LISTE}
brauch |= {LAEDEN[n][0] for n in brauch if n in LAEDEN} | {'dach_w_' + ERSTE_REIHE[n][0] for n in brauch if n in ERSTE_REIHE} | {'dach_muster'}
fehlt = brauch - {t.name for t in K.teile} - set(LAEDEN)
assert not fehlt, fehlt
K.teile = [t for t in K.teile if t.name in brauch]


def probe(pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander: zum Prüfen von Form und Farbe, ohne zu backen"""
    sc = K.sc
    teile = [t for t in K.teile if not nur or t.name in nur]
    gr = [t.grenzen() for t in teile]
    cw = max(hi[0] - lo[0] + (hi[2] - lo[2]) * .5 for lo, hi in gr) + .35
    ch = max(hi[1] - lo[1] for lo, hi in gr) + .55
    sp = max(1, math.ceil(math.sqrt(len(teile) * ch / cw * 16 / 9)))
    obs = []
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0); obs.append(ob)
        lo, hi = gr[i]
        ob.location = ((i % sp) * cw - (lo[0] + hi[0]) / 2, 0, -(i // sp) * ch - lo[1])
    zl = -(-len(teile) // sp)
    w = sc.world; w.use_nodes = True
    if 'Sky Texture' not in w.node_tree.nodes:
        sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R(48); sky.sun_rotation = R(205); sky.sun_intensity = .35
        w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
    mitte = np.array(((sp - 1) * cw / 2, 0, -(zl - 1) * ch / 2 + ch / 2 - .25))
    cam.data.ortho_scale = max(sp * cw, zl * ch * 16 / 9) * 1.03
    from mathutils import Vector
    richt = Vector((.42, -1, .22)).normalized()
    cam.location = Vector(mitte) + richt * 60
    cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.exposure = -1.2
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print('Probe:', pfad, ' '.join('%d:%s' % (i, t.name) for i, t in enumerate(teile)))
    for ob in obs + [cam]:
        bpy.data.objects.remove(ob)


def flaechen():
    """Druckt, wie viel Oberfläche jedes Teil und jedes Material in den Atlas bringt (mit der Dichte gewichtet), und die Dreiecke"""
    mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}
    jem, ges, flach = {}, 0., 0.
    for t in K.teile:
        v, roh_, gew = np.array(t.v, float), 0., 0.
        for idx, m, _ in t.f:
            q = v[idx]
            fl = sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2
            roh_ += fl; gew += fl * mi[m][1] ** 2
            jem[mi[m][0]] = jem.get(mi[m][0], 0.) + fl * mi[m][1] ** 2
        ges += gew
        lo, hi = t.grenzen()
        if not t.rolle.startswith(('dach', 'anbau')) or t.meta.get('fern'):
            flach += (hi[0] - lo[0]) * (hi[1] - lo[1])
        print('  %-18s %6.1f m2  gewichtet %5.1f  %4d Dreiecke  Kasten %.2f x %.2f x %.2f' % (t.name, roh_, gew, sum(len(f[0]) - 2 for f in t.f), hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('Gewichtete Fläche zusammen %.1f m2: bei 62 %% Füllung %.0f Punkte je Meter im 2048er Atlas; flach %.0f m2: etwa %.0f Punkte je Meter' % (ges, 2048 * math.sqrt(.62 / ges), flach, 1024 * math.sqrt(.72 / flach)))
    print('Dreiecke zusammen', sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile), 'in', len(K.teile), 'Teilen')


if PROBE:
    flaechen()
    for m in K.mats.values():   # das Leuchten trägt beim Backen nur den Glasanteil: im Probebild stört es
        for nd in m['mat'].node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED':
                nd.inputs['Emission Strength'].default_value = 0
    if PROBE == '2':
        sys.exit(0)
    for i, nur in enumerate((os.environ.get('RAMPE_NUR') or '').split('/')):   # mehrere Gruppen, mit / getrennt: jede bekommt ihr Bild
        probe(a[2].replace('.png', '_%d.png' % i), nur.split(',') if nur else None)
    sys.exit(0)

ALLE = '_alle_%s.json' % NAME   # alle Teile mit ihren Angaben, wie sie aus dem Backen kommen: Vorlage der Spielarten, wird nicht ausgeliefert
# Hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))


FLACH = {'og_trifora_b': .07, 'pal_gotik4': .07, 'pal_gotik5': .07, 'pal_rund3': .11, 'pal_recht3': .11, 'pal_eisen3': .11, 'og_balkon': .095, 'eg_fenster_b': .10}     # Teil: so weit darf es im flachen Bild vor der Wand stehen


def fern_ohne_balkon(obs, kopien):
    """Nur für die flache Fernstufe: ein Balkon ist auf einem flachen Bild ein platt gedrückter Streifen. Darum bleibt dort nur das Fenster stehen; Platte, Brüstung, Konsolen, Gitter und Blumenkasten fallen weg"""
    nach, namen = {b.ob: b for b in K.teile}, list(K.mats)
    for o, c in zip(obs, kopien):
        n = nach[o].name
        if n in FLACH:
            unten = -.02 if n != 'eg_fenster_b' else -9.
            bm = bmesh.new(); bm.from_mesh(c.data)
            weg = [f for f in bm.faces if -min(v.co.y for v in f.verts) > FLACH[n] or min(v.co.z for v in f.verts) < unten or namen[f.material_index] in ('eisen', 'ton', 'laub', 'laub_h', 'laubkern', 'bluete', 'bluete_p')]
            bmesh.ops.delete(bm, geom=weg, context='FACES'); bm.to_mesh(c.data); bm.free()


def backe_verbunden(art, bild, proben, obs, aktiv=None, rand=8, **kw):
    """Blender backt gewählte Objekte eines nach dem anderen und richtet dafür jedes Mal die ganze Szene neu ein: bei über 40 Teilen kostet das
    ein Vielfaches der Rechenzeit. Darum backen hier alle Teile als ein verbundenes Abbild in einem Zug; die Abwicklung ist dieselbe, das Ergebnis auch.
    Die Materialien rechnen im Raum des einzelnen Teils (Schrift, Türfelder): das Abbild trägt diesen Ort je Ecke als Zahl mit, und die Materialien lesen ihn für die Dauer des Backens von dort"""
    if len(obs) < 2:
        return BACKE(art, bild, proben, obs, aktiv=aktiv, rand=rand, **kw)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    kopien = []
    for o in obs:
        c = o.copy(); c.data = o.data.copy(); K.sc.collection.objects.link(c); kopien.append(c)
        o.hide_render = True
    if aktiv is not None:   # flache Fernstufe
        fern_ohne_balkon(obs, kopien)
    for c in kopien:
        c.select_set(True)
        co = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get('co', co)
        c.data.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
    bpy.context.view_layer.objects.active = kopien[0]
    bpy.ops.object.join()
    ein = bpy.context.view_layer.objects.active
    um = []
    for m in K.mats.values():
        t = m['mat'].node_tree
        for l in list(t.links):
            if l.from_node.type == 'TEX_COORD' and l.from_socket.identifier == 'Object':
                at = t.nodes.get('LOKAL')
                if not at:
                    at = t.nodes.new('ShaderNodeAttribute'); at.name = 'LOKAL'; at.attribute_name = 'lokal'
                von, zu = l.from_node.name, (l.to_node.name, list(l.to_node.inputs).index(l.to_socket))
                t.links.remove(l); t.links.new(at.outputs['Vector'], t.nodes[zu[0]].inputs[zu[1]]); um.append((t, von, zu))
    try:
        BACKE(art, bild, proben, [ein], aktiv=aktiv, rand=rand, **kw)   # auch die flache Fernstufe (von allen Teilen auf ein Viereck je Teil) geht so in einem Zug
    finally:
        for t, von, zu in um:
            t.links.new(t.nodes[von].outputs['Object'], t.nodes[zu[0]].inputs[zu[1]])
        me = ein.data
        bpy.data.objects.remove(ein); bpy.data.meshes.remove(me)
        for o in obs:
            o.hide_render = False


if not REGELN:
    BACKE, K._backe = K._backe, backe_verbunden
    rampe.schreibe_glb = lambda pfad, teile: schreibe_glb(pfad, neue_laeden(teile))
    K.fertig(None)
    js = json.load(open(os.path.join(K.aus, NAME + '.json'), encoding='utf-8'))
    mehr = {t['name'][7:]: t['dreiecke'] for t in js['teile'] if t['name'].startswith('dach_w_')}
    alle = {t['name']: t for t in js['teile'] if not hilfsteil(t['name'])}
    js['teile'] = [*alle.values(), *({**alle[v], 'name': n} for n, (v, _) in LAEDEN.items() if v in alle)]   # auch die flache Fernstufe teilen sie mit der Vorlage: das Wort ist dort nicht mehr zu lesen
    js['teile'] = [{**t, 'dreiecke': t['dreiecke'] + mehr.get(ERSTE_REIHE[t['name']][0], 0) * len(ERSTE_REIHE[t['name']][1])} if t['name'] in ERSTE_REIHE else t for t in js['teile']]
    json.dump(js, open(os.path.join(K.aus, ALLE), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


# ---------- Auswahl, Gewichte und Regeln dieser Spielart ----------
def spielart(name, liste, regeln, kacheln):
    js = json.load(open(os.path.join(K.aus, ALLE), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    nach.get('kabel', {}).pop('flach', None)   # aus der Ferne bliebe von der dünnen Leitung nur eine Reihe einzelner Bildpunkte: dort lieber keine
    if REGELN:   # Rolle und Angaben aus diesem Skript, Maße und Bildausschnitte aus dem letzten Backen
        for t in K.teile:
            for n in [t.name, *(n for n, (v, _) in LAEDEN.items() if v == t.name)]:
                if n in nach:
                    nach[n].update(rolle=t.rolle, **t.meta)
    teile = []
    for tn, anders in liste:
        t = dict(nach[tn]); t.update(anders)
        if t['rolle'] == 'anbau':   # nur Anbauten: ihr Loch galt nur fürs Backen. Bei dg muss es bleiben, sonst steht die Wand vor dem Glas
            t.pop('loch', None)
        if t.get('art') == 'laden':   # kein Laden zweimal nebeneinander am selben Haus
            t['einmal'] = 1
        teile.append({k: v for k, v in t.items() if v is not None})
    js.update(name=name, regeln=regeln, teile=teile, kacheln={k: js['kacheln'][k] for k in kacheln})
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    einzeln = {t['name']: t['dreiecke'] for t in teile}
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(einzeln), sum(einzeln.values())))


spielart(NAME, LISTE, SATZ, FLIESEN)

# ---------- Vorschau ----------
if len(a) > 2 and not REGELN:
    for t in K.teile:
        if t.name not in ('sims', 'band', 'sockel') and t.rolle in ('sims', 'sockel', 'band'):
            t.rolle = 'aus'
    K.vorschau(a[2], reihen={
        'venedig': [['eg_laden_a', 'eg_tuer_b', 'eg_laden_b', 'eg_tuer', 'eg_laden_c'], ['og_s', 'og_s_halb', 'og_balkon', 'og_s_blumen', 'og_s'], ['og_a', 'og_blumen', 'og_a', 'og_zu', 'og_halb'], ['dg_a', 'dg_oval', 'dg_a', 'dg_oval', 'dg_a']],
        'palazzo': [['eg_fenster', 'eg_tuer_b', 'eg_laden_b'], ['pal_kiel', 'pal_gotik4', 'pal_kiel'], ['pal_recht', 'pal_recht3', 'pal_laden'], ['pal_rund', 'pal_rund3', 'pal_spitz']],
        'burano': [['eg_tuer_vorhang', 'eg_laden_a', 'eg_tuer_c', 'og_s_blumen'], ['og_s', 'og_s_blumen', 'og_a', 'og_s_halb']]}[ART], feld=4.4 if PAL else 2.8)
