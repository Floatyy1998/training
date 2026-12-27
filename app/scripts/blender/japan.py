# Bausatz Japan: Wohn- und Geschäftsstraßen der Gegenwart. Schmale Häuser mit Kleinmosaik, Schiebefenster aus Aluminium,
# Balkonreihen mit Wäschestangen und Futons, Klimageräte, senkrechte Leuchtschilder, Getränkeautomaten, Rollläden, Zähler.
# Aus einem Backgang entstehen zwei Sätze, die sich Teilebild und flache Fernstufe teilen:
#   japan       Geschosshäuser und Ladenstraßen (Flachdach mit Brüstung, Wassertank, Klimageräte)
#   japan_haus  frei stehende Wohnhäuser (Plattenverkleidung, flaches Walmdach mit dunklen Ziegeln, Antenne)
# Aufruf: blender -b --factory-startup -P japan.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# Umgebung: RAMPE_SCHNELL=1 halbe Auflösung zum Ausprobieren, JAPAN_MITTEL=1 volle Auflösung mit einem Viertel der Proben,
#           JAPAN_CPU=1 auf dem Prozessor statt auf der Grafikkarte backen, JAPAN_BOGEN=1 nur den Schilderbogen malen, RAMPE_BILANZ=1 nur die Flächenbilanz ausgeben
import bpy, math, os, sys, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb

a = argumente()
SCHNELL = bool(os.environ.get('RAMPE_SCHNELL'))
os.makedirs(a[1], exist_ok=True)


def lin(h):
    """Farbe '#rrggbb' in lineare Werte"""
    return tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))


# ====================================================================================================
# Schilderbogen: alles Gedruckte (Ladenschilder, Automaten, Zähler, Lüftergitter) wird einmal als Bild gemalt
# und später als Aufdruck auf einzelne Flächen der Teile gelegt. Maße in Metern.
# ====================================================================================================
class Bogen:
    def __init__(self, pfad, schriften, seite=5., px=4096):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.pfad, self.S, self.px, self.sc = pfad, seite, px, bpy.context.scene
        self.f, self.m, self.x, self.y, self.zeile, self.z, self.o = {}, {}, 0., 0., 0., 0., (0., 0.)
        self.schrift = {k: bpy.data.fonts.load(p) for k, p in schriften.items()}

    def mat(self, farbe):
        if farbe not in self.m:
            m = bpy.data.materials.new('f')
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            e, o = nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeOutputMaterial')
            e.inputs[0].default_value = (*lin(farbe), 1)
            nt.links.new(e.outputs[0], o.inputs[0])
            self.m[farbe] = m
        return self.m[farbe]

    def feld(self, name, w, h, grund=None):
        """Neues Feld auf dem Bogen; danach malen alle Aufrufe in dessen Maßen (Ursprung links unten)"""
        r = .04
        if self.x + w + r > self.S:
            self.x, self.y, self.zeile = 0., self.y + self.zeile, 0.
        self.o = (self.x + r / 2, self.y + r / 2)
        self.f[name] = (self.o[0], self.o[1], w, h)
        self.x += w + r
        self.zeile = max(self.zeile, h + r)
        assert self.y + self.zeile <= self.S, 'Schilderbogen ist voll'
        if grund:
            self.recht(-.015, -.015, w + .03, h + .03, grund)

    def _netz(self, pkt, fl, farbe):
        self.z += .0005
        me = bpy.data.meshes.new('b')
        me.from_pydata([(self.o[0] + x, self.o[1] + y, self.z) for x, y in pkt], [], fl)
        me.materials.append(self.mat(farbe))
        self.sc.collection.objects.link(bpy.data.objects.new('b', me))

    def recht(self, x, y, w, h, farbe):
        self._netz([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], [(0, 1, 2, 3)], farbe)

    def kreis(self, cx, cy, r, farbe, innen=0., n=40):
        p = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        if not innen:
            return self._netz(p, [tuple(range(n))], farbe)
        p += [(cx + innen * math.cos(2 * math.pi * i / n), cy + innen * math.sin(2 * math.pi * i / n)) for i in range(n)]
        self._netz(p, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], farbe)

    def text(self, s, cx, cy, h, farbe, schrift='maru', fett=0., breite=None, senkrecht=False, zeile=1.):
        c = bpy.data.curves.new('t', 'FONT')
        c.body = '\n'.join(s) if senkrecht else s
        c.font, c.size, c.align_x, c.align_y, c.space_line = self.schrift[schrift], h, 'CENTER', 'CENTER', zeile
        c.materials.append(self.mat(farbe))
        self.z += .0005
        o = bpy.data.objects.new('t', c)
        o.location = (self.o[0] + cx, self.o[1] + cy, self.z)
        self.sc.collection.objects.link(o)
        if breite:
            bpy.context.view_layer.update()
            if o.dimensions.x > breite:
                o.scale.x = breite / o.dimensions.x
        if fett:      # fett: dieselbe Schrift achtmal leicht versetzt (der Versatz der Kurve selbst reißt Löcher in manche Zeichen)
            for i in range(8):
                k = bpy.data.objects.new('t', c)
                k.location, k.scale = (o.location.x + math.cos(i * math.pi / 4) * fett * h * 1.15, o.location.y + math.sin(i * math.pi / 4) * fett * h * 1.15, self.z), o.scale
                self.sc.collection.objects.link(k)
        return o

    def render(self):
        sc = self.sc
        sc.render.engine = 'CYCLES'
        p = bpy.context.preferences.addons['cycles'].preferences
        for typ in () if os.environ.get('JAPAN_CPU') else ('OPTIX', 'CUDA'):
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
        cam = bpy.data.objects.new('k', bpy.data.cameras.new('k'))
        cam.data.type, cam.data.ortho_scale, cam.location = 'ORTHO', self.S, (self.S / 2, self.S / 2, 20)
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.world = bpy.data.worlds.new('w')
        sc.world.use_nodes = True
        sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.3, .3, .3, 1)
        sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 6, False, 0
        sc.render.resolution_x = sc.render.resolution_y = self.px
        sc.view_settings.view_transform = 'Standard'
        sc.render.image_settings.file_format = 'PNG'
        sc.render.filepath = self.pfad
        bpy.ops.render.render(write_still=True)


def male_bogen(pfad, lib):
    sd = os.path.join(lib, 'schrift')
    eigene = os.path.exists(os.path.join(sd, 'KosugiMaru-Regular.ttf'))
    noto = os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'Noto Sans CJK Regular.woff2')   # Ersatz, falls die Schrift in der Sammlung fehlt
    B = Bogen(pfad, {'maru': os.path.join(sd, 'KosugiMaru-Regular.ttf') if eigene else noto, 'eck': os.path.join(sd, 'Kosugi-Regular.ttf') if eigene else noto}, px=2048 if SCHNELL else 4096)
    rnd = random.Random(7)
    W, S, R, BL, GE, GR = '#f1efe8', '#1a1a1c', '#b3261e', '#1d4f91', '#f0c419', '#1f5a3c'

    # Außengerät einer Klimaanlage: Lüftergitter links, Lamellen rechts
    B.feld('ac', .78, .55, '#d5d2c7')
    B.kreis(.29, .275, .225, '#2a2c2e')
    for r in (.20, .16, .12, .08):
        B.kreis(.29, .275, r, '#6a6d70', r - .007)
    B.recht(.07, .269, .44, .012, '#6a6d70')
    B.recht(.284, .055, .012, .44, '#6a6d70')
    B.kreis(.29, .275, .045, '#8c8f91')
    for i in range(11):
        B.recht(.58, .10 + i * .036, .15, .012, '#8a887f')
    B.recht(.58, .035, .09, .035, '#eeeeea')
    B.recht(.0, .0, .78, .018, '#aaa79c')

    # Getränkeautomaten: Auslage mit drei Reihen Flaschen und Dosen, Preisleiste mit blauen (kalt) und roten (warm) Tasten
    def automat(name, korpus, feld, wort, wortfarbe):
        B.feld(name, 1.0, 1.83, korpus)
        B.recht(.05, .90, .90, .86, '#2b2d30')
        B.recht(.065, .915, .87, .83, '#e8ebea')
        sorten = ['#3f7d3a', '#2f6b2c', '#c9a227', '#5a3a22', '#1c1c1e', '#d9d9d4', '#7fb6d9', '#c8442c', '#e7dfc4', '#8a5a2b', '#3a5ea8', '#e9b3bf']
        for r in range(3):
            y = 1.50 - r * .275
            for i in range(9):
                x, f, hoch = .085 + i * .094, rnd.choice(sorten), rnd.random() < .55
                B.recht(x, y, .066, .175 if hoch else .125, f)
                B.recht(x, y + .04, .066, .05, rnd.choice(['#f3f1ea', '#e8d9a0', '#f3f1ea', '#d94f38', '#28452a']))
                if hoch:
                    B.recht(x + .02, y + .175, .026, .022, '#f3f3f0')
                B.recht(x + .012, y - .052, .042, .026, BL if (r * 9 + i) % 27 < 19 else R)
            B.recht(.065, y - .062, .87, .008, '#b9bcbd')
        B.recht(.05, .56, .55, .30, feld)
        B.text(wort, .325, .71, .15, wortfarbe, 'maru', .012, breite=.48)
        B.recht(.64, .56, .31, .30, '#33363a')
        B.recht(.68, .78, .13, .05, '#55664a')
        B.recht(.86, .77, .05, .012, '#c9cbcc')
        B.recht(.68, .66, .11, .022, '#111214')
        B.kreis(.88, .65, .028, '#9a9c9e')
        B.recht(.07, .21, .86, .26, '#17181b')
        B.recht(.09, .23, .82, .20, '#2b2f35')
        B.recht(0, 0, 1.0, .13, '#85888a')
    automat('automat_a', '#e9e8e2', BL, 'つめたい', W)
    automat('automat_b', '#b9322a', '#f2efe6', '100円', R)

    # Senkrechte Leuchtschilder mehrerer Mieter
    def mieter(name, felder):
        B.feld(name, .5, 2.3, '#2a2a2c')
        h = 2.3 / len(felder)
        for i, (wort, grund, farbe, stock) in enumerate(felder):
            y = 2.3 - (i + 1) * h
            B.recht(.02, y + .02, .46, h - .04, grund)
            n = len(wort)
            g = min(.34, (h - .22) / (n * 1.04))
            B.text(wort, .25, y + h / 2 + .05, g, farbe, 'maru', .012, senkrecht=True, zeile=.96)
            B.text(stock, .25, y + .085, .085, farbe, 'eck', .01)
    mieter('schild_a', [('居酒屋', W, R, '2F'), ('麻雀', GE, S, '3F'), ('学習塾', BL, W, '4F')])
    mieter('schild_b', [('歯科', GR, W, '2F'), ('美容室', W, '#7a2a6a', '3F'), ('カラオケ', R, GE, '4F')])

    # Aushänge im Fenster des Maklers: Blätter mit Grundriss, ein paar Zeilen und dem Preis in Rot
    B.feld('aushang', .96, 1.3, '#1d2226')
    for i in range(3):
        for j in range(4):
            x, y = .02 + i * .315, .02 + j * .32
            B.recht(x, y, .29, .295, '#f4f2ea')
            B.recht(x, y + .255, .29, .04, rnd.choice([R, BL, GR, '#e07b1a']))
            B.recht(x + .02, y + .10, .13, .13, '#3a3d40')
            B.recht(x + .028, y + .108, .114, .114, '#f4f2ea')
            B.recht(x + .028 + rnd.choice([.04, .06, .075]), y + .108, .008, .114, '#3a3d40')
            B.recht(x + .028, y + .15 + rnd.choice([0, .02]), .06, .008, '#3a3d40')
            for q in range(3):
                B.recht(x + .17, y + .21 - q * .035, .07 + .03 * ((i + j + q) % 2), .012, '#6a6c6e')
            B.recht(x + .17, y + .10, .10, .028, R)
            B.recht(x + .02, y + .03, .25, .012, '#8a8c8e')
            B.recht(x + .02, y + .055, .19, .012, '#8a8c8e')

    # Ladenschilder quer über der Tür
    B.feld('laden_a', 2.3, .42, W)
    B.recht(0, 0, 2.3, .05, BL)
    B.recht(0, .37, 2.3, .05, BL)
    B.text('クリーニング', 1.15, .21, .25, BL, 'maru', .014, breite=2.0)
    B.feld('laden_b', 2.3, .42, GR)
    B.text('青果', .62, .21, .30, W, 'maru', .016)
    B.text('やさい・くだもの', 1.58, .21, .14, GE, 'maru', .012, breite=1.25)
    B.feld('laden_c', 2.3, .42, R)
    B.text('中華そば', .92, .21, .29, W, 'maru', .016, breite=1.5)
    B.recht(1.74, .06, .46, .30, GE)
    B.text('定食', 1.97, .21, .19, R, 'maru', .014)
    B.feld('laden_d', 2.3, .42, '#d8d2bf')
    B.text('文具・書籍', 1.15, .21, .26, '#5a4a3a', 'eck', .012, breite=1.9)
    B.feld('laden_e', 2.3, .42, '#ece7d8')
    B.recht(.07, .06, .30, .30, GR)
    B.text('住', .22, .21, .21, W, 'maru', .016)
    B.text('不動産', 1.02, .21, .27, '#1c3f7a', 'maru', .016)
    B.text('賃貸・売買', 1.83, .21, .12, R, 'maru', .012, breite=.8)
    B.feld('laden_f', 2.3, .42, W)
    for i, f in enumerate((R, W, BL)):
        B.recht(i * .07, 0, .07, .42, f)
        B.recht(2.09 + i * .07, 0, .07, .42, f)
    B.text('理容', .86, .21, .28, BL, 'maru', .016)
    B.text('カット', 1.60, .21, .16, R, 'maru', .012, breite=.7)

    # Fensterbeschriftung der Etagenmieter
    B.feld('film_a', 2.0, .44, W)
    B.text('英会話', .72, .22, .30, BL, 'maru', .016)
    B.text('生徒募集', 1.52, .22, .16, R, 'maru', .012, breite=.85)
    B.feld('film_b', 2.0, .44, W)
    B.text('整骨院', .62, .22, .30, GR, 'maru', .016)
    B.text('はり・きゅう', 1.52, .22, .13, S, 'maru', .012, breite=.8)

    # Kleinkram an der Wand
    B.feld('parken', .9, .6, W)
    B.recht(0, .44, .9, .16, BL)
    B.text('月極駐車場', .45, .30, .15, BL, 'maru', .016, breite=.8)
    B.text('空あり', .45, .11, .13, R, 'maru', .016)
    B.text('契約者以外駐車禁止', .45, .52, .07, W, 'eck', .01, breite=.82)
    B.feld('loescher', .22, .5, R)
    B.text('消火器', .11, .25, .13, W, 'maru', .016, senkrecht=True, zeile=.98)
    B.feld('name', .8, .15, '#3a3b3d')
    B.text('ハイツみどり', .4, .075, .085, '#cfd1d2', 'maru', .012, breite=.7)
    B.feld('speise', .42, .56, '#f3efe2')
    B.recht(.0, .46, .42, .10, '#3b2a1e')
    B.text('お品書き', .21, .51, .06, '#f3efe2', 'maru', .012)
    for i in range(6):
        B.recht(.04, .37 - i * .062, .20 + .06 * ((i * 7) % 3), .018, '#3a3a3a')
        B.recht(.31, .37 - i * .062, .07, .018, R)
    B.feld('offen', .34, .13, '#6a4a2c')
    B.text('営業中', .17, .065, .085, '#f1ead6', 'maru', .014)
    B.feld('zaehler', .2, .3, '#9da0a0')
    B.kreis(.1, .19, .075, '#d7dadb')
    B.kreis(.1, .19, .062, '#2b2d30')
    B.recht(.055, .175, .09, .03, '#e8e8e2')
    B.recht(.04, .04, .12, .05, '#6f7273')
    B.feld('kessel', .42, .56, '#e2e0d8')
    for i in range(7):
        B.recht(.06, .40 + i * .017, .30, .007, '#77787a')
    B.recht(.06, .08, .14, .07, '#c9c8c0')
    B.recht(.0, .0, .42, .02, '#b0aea5')
    B.feld('pol', .14, .5, W)      # Drehsäule des Friseurs
    for i in range(3):
        for f, o in ((R, 0.), (BL, .06)):
            y = .01 + i * .12 + o
            B._netz([(0, y), (.14, y + .10), (.14, y + .14), (0, y + .04)], [(0, 1, 2, 3)], f)
    B.feld('post', .5, .34, '#b4b6b7')
    for i in range(3):
        for j in range(2):
            B.recht(.012 + i * .163, .012 + j * .163, .15, .15, '#c6c8c9')
            B.recht(.03 + i * .163, .115 + j * .163, .115, .014, '#2a2b2d')
    B.render()
    return B.f, B.S


BOGEN = os.path.join(a[1], '_bogen.png')
FELD, BS = male_bogen(BOGEN, a[0])
if os.environ.get('JAPAN_BOGEN'):      # nur den Schilderbogen malen und ansehen
    sys.exit(0)

# ====================================================================================================
K = Bausatz('japan', a[0], a[1])
if os.environ.get('JAPAN_MITTEL'):      # volle Auflösung, aber nur ein Viertel der Proben: für Zeiten, in denen sich viele die Grafikkarte teilen
    K.schnell = True
if os.environ.get('JAPAN_CPU'):         # auf dem Prozessor backen: bei diesen kleinen Teilen kaum langsamer, und unabhängig von einer überfüllten Grafikkarte
    K.sc.cycles.device = 'CPU'

# ---------- Materialien ----------
K.foto('bruest', 'white_stucco_02', 1.1, tint='wand', hell=.86, schmutz=.6, var=.05, streifen=.6, relief=.4, kante=.004, dichte=.7)     # gestrichener Putz in der Hausfarbe: Brüstungen, Wandscheiben
K.foto('bruest_f', 'white_stucco_02', 1.1, tint='wand', hell=.86, schmutz=.5, var=.05, streifen=.5, relief=.5, kante=.005, dichte=.22)   # dasselbe für große Flächen auf dem Dach
K.foto('platte', 'exterior_wall_cladding_03', 1.96, tint='wand', hell=.88, schmutz=.5, var=.04, streifen=.45, relief=.9, kante=.003, dichte=.75)   # Fassadenplatten der Wohnhäuser
K.foto('beton', 'concrete_wall_001', 1.5, hell=.56, farbe=(1., .99, .96), schmutz=.75, var=.08, streifen=.7, relief=.6, kante=.005, dichte=.5)   # gestrichener Beton: Deckenstirn, Sockel
K.foto('beton_f', 'concrete_wall_001', 1.5, hell=.56, farbe=(1., .99, .96), schmutz=.7, var=.08, streifen=.5, relief=.6, kante=.006, dichte=.18)  # dasselbe für große Flächen auf dem Dach
K.foto('innen', 'concrete_wall_001', 1.5, hell=.60, farbe=(1., .98, .94), schmutz=.55, var=.06, streifen=.3, relief=.4, kante=.004, dichte=.22)  # Rückwand, Decke und Boden der Balkone
K.foto('rolltor', 'painted_metal_shutter', 2.6, hell=.58, farbe=(.98, .97, .93), schmutz=.6, var=.06, streifen=.5, relief=1.2, kante=.003, dichte=.55)
K.foto('holz', 'Wood051', .8, hell=.16, farbe=(1., .82, .66), schmutz=.4, var=.08, streifen=.15, relief=.6, kante=.004, dichte=.65)
K.farbton('stoff', (.80, .78, .73), rau=.9, schmutz=.2, var=.05, dichte=.45)       # Bettzeug, Handtücher
K.farbton('stoff_b', (.40, .55, .72), rau=.9, schmutz=.2, var=.06, dichte=.45)
K.farbton('stoff_r', (.76, .45, .46), rau=.9, schmutz=.2, var=.06, dichte=.45)
K.farbton('alu', (.80, .80, .80), rau=.36, tint='akzent', schmutz=.35, var=.04, dichte=.5)
K.farbton('stahl', (.74, .74, .72), rau=.5, tint='akzent', schmutz=.5, var=.06, dichte=.3)     # gestrichener Stahl der Fluchttreppe
K.farbton('blech', (.60, .62, .64), rau=.38, schmutz=.4, var=.06, dichte=.4)      # verzinkter Stahl, Edelstahl: Stangen, Halter, Rohre
K.farbton('kunst', (.80, .78, .71), rau=.55, schmutz=.6, var=.06, dichte=.5)      # Kunststoff und Blech der Geräte, Rohrkanäle
K.farbton('gummi', (.035, .035, .035), rau=.8, schmutz=.2, var=.05, dichte=.35)
K.farbton('dunkel', (.07, .075, .08), rau=.6, schmutz=.3, var=.06, dichte=.35)     # dunkles Blech: Vordächer, Lüftungsschlitze
K.farbton('weiss', (.80, .80, .78), rau=.45, schmutz=.5, var=.05, dichte=.4)
K.farbton('rot', (.50, .05, .04), rau=.45, schmutz=.5, var=.06, dichte=.4)
K.eisen('eisen')


def scheibe(name, versatz, anteil=.75, vorhang=.6, tuch=(.44, .43, .40), farbe=(.035, .045, .055)):
    """Fensterglas mit Gardine hinter einem Teil der Scheiben; versatz verschiebt das Muster, damit nicht alle Fenster gleich aussehen"""
    k = K._neu(name, None, .36)
    c = k.mix(k.spanne(k.rauschen(.8, 2, versatz=versatz), .3, .7), farbe, tuple(x * 1.9 for x in farbe))
    if vorhang:
        falten = k.spanne(k.rauschen(11, 2, sx=1, sy=.04, versatz=versatz + 2.2), .3, .7, .62, 1.)
        s = .5 + (.5 - anteil) * .5
        da = k.spanne(k.rauschen(.5, 1, sx=1, sy=.2, versatz=versatz + 5.5), s - .02, s + .02, 0, vorhang)
        c = k.mix(da, c, k.farbmal(tuch, k.vek(falten, falten, falten)))
    k.fertig(c, .06, None, glas=1.)


scheibe('glas_a', 1.3)
scheibe('glas_b', 7.9, anteil=.55, vorhang=.7, tuch=(.50, .47, .40))
scheibe('glas_c', 4.1, anteil=.2, vorhang=.35, farbe=(.05, .06, .065))      # Läden und Büros: dunkler Raum, kaum Gardinen

k = K._neu('milch', None, .36)   # Ornamentglas: hell, trüb, nur matt spiegelnd
k.fertig(k.mix(k.spanne(k.rauschen(1.1, 2, versatz=3.3), .3, .7), (.36, .40, .40), (.50, .54, .53)), .32, k.relief(k.rauschen(60, 2, versatz=1.), .4, .002), glas=.45)

k = K._neu('jalousie', None, .4)   # Lamellenvorhang hinter Glas
s = k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, .032)), 0, .5, .55, 1., weich=True)
k.fertig(k.farbmal((.56, .56, .53), k.vek(s, s, s)), .35, None, glas=.5)

k = K._neu('koshi', None, .75)   # Schiebetür aus Holzstäben vor hellem Papier
s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .052)), .5)), .20, .25, 1, 0)
c = k.mix(s, (.50, .46, .36), k.farbmal(k.bild(K._tex('Wood051', 'color'), .8), (2.2, 1.9, 1.6)))
c, r, nrm = K._altern(k, c, .7, .45, .06, .15, 0, (.10, .085, .07), .003, 0, None)
k.fertig(c, r, k.relief(k.mal(s, .012), 1., 1., nrm))

k = K._neu('markise', None, .5)   # Zeltdach über dem Laden: grün-weiß gestreift, ausgeblichen
s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .30)), .5)), .24, .26, 0, 1)
c, r, nrm = K._altern(k, k.mix(s, (.62, .60, .54), (.07, .20, .13)), .8, .5, .12, .35, 0, (.10, .085, .07), .003, 0, None)
k.fertig(c, r, nrm)

k = K._neu('stoff_s', None, .45)   # gestreiftes Handtuch
s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .11)), .5)), .24, .26, 0, 1)
c, r, nrm = K._altern(k, k.mix(s, (.80, .78, .73), (.20, .36, .52)), .9, .2, .05, .1, 0, (.10, .085, .07), .003, 0, None)
k.fertig(c, r, nrm)

k = K._neu('laterne', None, .6)   # rote Papierlaterne mit Rippen
s = k.math('FRACT', k.math('DIVIDE', k.y, .032))
c, r, nrm = K._altern(k, k.farbmal((.62, .045, .03), k.vek(*[k.spanne(s, 0, .3, .7, 1., weich=True)] * 3)), .6, .35, .08, .1, 0, (.10, .085, .07), 0, 0, None)
k.fertig(c, r, k.relief(k.mal(s, .01), 1., 1., nrm))


def raster(name, farbe, weite, fuge, rau, glas=0., dichte=.25):
    """Glatte Fläche mit Fugenraster (Wassertank aus Platten, Sonnenkollektor)"""
    k = K._neu(name, None, dichte)
    f = None
    for ko in (k.x, k.y, k.z):
        l = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(ko, weite / 2), weite)), .5)), .5 - fuge / weite, .5 - fuge / weite * .5, 0, 1)
        f = l if f is None else k.math('MAXIMUM', f, l)
    c, r, nrm = K._altern(k, k.mix(f, farbe, tuple(x * .45 for x in farbe)), rau, .6, .07, .5, 0, (.10, .085, .07), .004, 0, None)
    k.fertig(c, r, k.relief(k.mal(f, -.006), 1., 1., nrm), glas=glas)


raster('tank', (.66, .64, .55), .5, .022, .5)
raster('kollektor', (.02, .03, .06), .33, .016, .12, glas=.7, dichte=.35)

_druck = {}


def druck(feld, achse, u0, u1, v0, v1, rau=.42, schmutz=.4, dichte=1.1):
    """Material, das ein Feld des Schilderbogens auf ein Rechteck des Teils druckt. achse 'x': die Fläche liegt in der Wandebene, 'z': quer zur Wand.
    u0, u1 = linker und rechter Rand entlang der Achse (vertauscht = gespiegelt), v0, v1 = unten und oben"""
    key = (feld, achse, round(u0, 3), round(u1, 3), round(v0, 3), round(v1, 3), dichte)
    if key in _druck:
        return _druck[key]
    name = 'druck%d' % len(_druck)
    k = K._neu(name, None, dichte)
    fx, fy, fw, fh = FELD[feld]
    t = k.n('ShaderNodeTexImage', extension='EXTEND', interpolation='Cubic')
    t.image = bpy.data.images.load(BOGEN, check_existing=True)
    k.setze(t.inputs[0], k.vek(k.spanne(k.x if achse == 'x' else k.z, u0, u1, fx / BS, (fx + fw) / BS), k.spanne(k.y, v0, v1, fy / BS, (fy + fh) / BS), 0.))
    c, r, nrm = K._altern(k, t.outputs[0], rau, schmutz, .04, .2, 0, (.10, .085, .07), .002, 0, None)
    k.fertig(c, r, nrm)
    _druck[key] = name
    return name


# ---------- kleine Helfer fürs Bauen: einzelne Flächen nach ihrer Blickrichtung ----------
def vorn(b, x0, y0, x1, y1, z, m):
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), m)


def hinten(b, x0, y0, x1, y1, z, m):
    b.viereck((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z), m)


def oben(b, x0, z0, x1, z1, y, m):
    b.viereck((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), m)


def unten(b, x0, z0, x1, z1, y, m):
    b.viereck((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), m)


def rechts(b, x, y0, z0, y1, z1, m):
    b.viereck((x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1), m)


def links(b, x, y0, z0, y1, z1, m):
    b.viereck((x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0), m)


def beidseitig(b, x0, y0, x1, y1, z, m):
    vorn(b, x0, y0, x1, y1, z, m)
    hinten(b, x0, y0, x1, y1, z, m)


def tafel(b, feld, x0, y0, x1, y1, z, **kw):
    """Bedruckte Fläche in der Wandebene"""
    vorn(b, x0, y0, x1, y1, z, druck(feld, 'x', x0, x1, y0, y1, **kw))


def tafel_quer(b, feld, x, z0, z1, y0, y1, seite, **kw):
    """Bedruckte Fläche quer zur Wand. seite +1: schaut nach rechts, -1: nach links; die Schrift bleibt beide Male lesbar"""
    if seite > 0:
        rechts(b, x, y0, z0, y1, z1, druck(feld, 'z', z1, z0, y0, y1, **kw))
    else:
        links(b, x, y0, z0, y1, z1, druck(feld, 'z', z0, z1, y0, y1, **kw))


def rohr(b, p, q, d, m, n=3):
    """Dünnes Rohr von p nach q in beliebiger Richtung mit n Seiten"""
    ax = [q[i] - p[i] for i in range(3)]
    l = math.sqrt(sum(v * v for v in ax)) or 1
    ax = [v / l for v in ax]
    h = (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)
    u = [ax[1] * h[2] - ax[2] * h[1], ax[2] * h[0] - ax[0] * h[2], ax[0] * h[1] - ax[1] * h[0]]
    lu = math.sqrt(sum(v * v for v in u))
    u = [v / lu for v in u]
    w = [ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0]]
    r, o, s = d / 2, b._insel(), 2 * d * math.sin(math.pi / n)
    pt = lambda c, i: tuple(c[j] + r * (math.cos(2 * math.pi * i / n) * u[j] + math.sin(2 * math.pi * i / n) * w[j]) for j in range(3))
    for i in range(n):
        b.viereck(pt(p, i), pt(p, i + 1), pt(q, i + 1), pt(q, i), m, [(o + i * s, 0), (o + (i + 1) * s, 0), (o + (i + 1) * s, l), (o + i * s, l)])


def reifen(b, cx, cy, z, r, m, n=10, dick=.035, tief=.05):
    """Rad eines Fahrrads in der Ebene der Wand: Lauffläche und beide Flanken"""
    P = lambda rr, i, zz: (cx + rr * math.cos(2 * math.pi * i / n), cy + rr * math.sin(2 * math.pi * i / n), zz)
    for i in range(n):
        b.viereck(P(r, i, z + dick / 2), P(r, i, z - dick / 2), P(r, i + 1, z - dick / 2), P(r, i + 1, z + dick / 2), m)
        b.viereck(P(r - tief, i, z + dick / 2), P(r, i, z + dick / 2), P(r, i + 1, z + dick / 2), P(r - tief, i + 1, z + dick / 2), m)
        b.viereck(P(r, i, z - dick / 2), P(r - tief, i, z - dick / 2), P(r - tief, i + 1, z - dick / 2), P(r, i + 1, z - dick / 2), m)


# ---------- wiederkehrende Bauteile ----------
FW, FH, FS, FT = 1.69, 1.17, .90, .07      # Schiebefenster 1690 x 1170, Brüstungshöhe, Einbautiefe
LF = bogen('gerade', -FW / 2, FW / 2, 0, FH)


def rahmen(b, L, t=FT, mat='alu'):
    """Aluminiumrahmen: schmaler Flansch auf der Wand (deckt die Schnittkante), Laibung, Rahmenfläche"""
    b.zug([(.026, .012), (0, .012), (0, -t), (-.034, -t), (-.034, -t - .022)], L, mat)


def schiebefenster(b, W=FW, H=FH, glas='glas_a', frost=False, t=FT, y0=0., zu=0.):
    """Zweiflügeliges Schiebefenster. frost: untere Scheibe aus Ornamentglas mit Quersprosse. zu: Anteil, den ein Rollladen von oben verdeckt"""
    rahmen(b, bogen('gerade', -W / 2, W / 2, y0, y0 + H), t)
    zg = -t - .022
    ym = y0 + H * .42
    if zu < 1:
        if frost:
            vorn(b, -W / 2, y0, W / 2, ym, zg, 'milch')
            vorn(b, -W / 2, ym, W / 2, y0 + H, zg, glas)
            vorn(b, -W / 2 + .034, ym - .017, W / 2 - .034, ym + .017, zg + .012, 'alu')
        else:
            vorn(b, -W / 2, y0, W / 2, y0 + H, zg, glas)
        b.quader(-.028, y0 + .034, zg, .028, y0 + H - .034, zg + .02, 'alu', ohne='hou')   # Mittelstoß der beiden Flügel
    if zu:
        vorn(b, -W / 2 + .034, y0 + H * (1 - zu) + (.034 if zu == 1 else 0), W / 2 - .034, y0 + H - .034, zg + .034, 'rolltor')
        if zu < 1:
            b.quader(-W / 2 + .034, y0 + H * (1 - zu) - .03, zg, W / 2 - .034, y0 + H * (1 - zu), zg + .04, 'alu', ohne='hlro')


def bank(b, W, y=0.):
    """Wasserblech unter dem Fenster"""
    b.profil([(0, y - .052), (.05, y - .06), (.05, y - .044), (0, y - .026)], -W / 2 - .03, W / 2 + .03, 'alu')


def klima(b, x, y, z, halter=False, kanal=0., seite=1, dichte=.7):
    """Außengerät 78 x 55 x 29 cm. x = Mitte, y = Unterkante, z = Rückseite. halter: auf Wandkonsolen. kanal: so hoch führt der Rohrkanal an der Wand hinauf"""
    w, h, d = .78, .55, .29
    b.quader(x - w / 2, y, z, x + w / 2, y + h, z + d, 'kunst', ohne='vh' if halter else 'vhu')
    tafel(b, 'ac', x - w / 2, y, x + w / 2, y + h, z + d, dichte=dichte)
    if halter:
        for s in (-1, 1):
            b.stab((x + s * .27, y - .015, 0), (x + s * .27, y - .015, z + d), .03, 'blech')
            rohr(b, (x + s * .27, y - .32, .015), (x + s * .27, y - .03, z + d - .04), .025, 'blech')
    else:
        for s in (-1, 1):
            b.quader(x + s * .27 - .05, y - .09, z + .02, x + s * .27 + .05, y, z + d - .02, 'kunst', ohne='ou')
    if kanal:
        xk = x + seite * (w / 2 + .07)
        b.quader(xk - .035, y + .18, 0, xk + .035, y + kanal, .06, 'kunst', ohne='hu')
        b.quader(min(xk, x + seite * w / 2), y + .18, z + .04, max(xk, x + seite * w / 2), y + .25, z + .10, 'kunst', ohne='lr')


def stange(b, x0, x1, y, z, m='blech'):
    b.stab((x0, y, z), (x1, y, z), .032, m)


def tuch(b, x, y, z, w, h, m):
    """Handtuch oder Laken über der Stange"""
    beidseitig(b, x - w / 2, y - h, x + w / 2, y + .01, z + .02, m)


def futon(b, x0, x1, y, zi, za, h=.62, m='stoff'):
    """Bettzeug zum Lüften über Brüstung oder Geländer gehängt. y = Oberkante, zi/za = innere und äußere Seite der Brüstung"""
    b.profil([(za + .05, y - h), (za + .06, y - .02), (za + .03, y + .05), (zi - .03, y + .05), (zi - .06, y - .02), (zi - .05, y - h * .7)], x0, x1, m, enden=True)


# ====================================================================================================
# Obergeschoss, Familie "fenster": Lochfassade mit Schiebefenstern
# ====================================================================================================
b = K.teil('og_f_a', 'og', loch=LF, sitz=FS, gewicht=4, familie='fenster', gh=3)
schiebefenster(b, glas='glas_a')
bank(b, FW)

b = K.teil('og_f_b', 'og', loch=LF, sitz=FS, gewicht=2.5, familie='fenster', gh=3)   # untere Scheibe aus Ornamentglas
schiebefenster(b, glas='glas_b', frost=True)
bank(b, FW)

b = K.teil('og_f_zu', 'og', loch=LF, sitz=FS, gewicht=.8, familie='fenster', gh=1.6)   # Rollladen halb unten
schiebefenster(b, glas='glas_b', zu=.55)
bank(b, FW)

b = K.teil('og_f_ac', 'og', loch=LF, sitz=FS, gewicht=1.6, familie='fenster', gh=.8)   # Klimagerät auf Konsolen unter dem Fenster
schiebefenster(b, glas='glas_b')
bank(b, FW)
klima(b, -.485, -.74, .05, halter=True, kanal=1.62, seite=-1)

b = K.teil('og_f_stange', 'og', loch=LF, sitz=FS, gewicht=1.5, familie='fenster', gh=.6)   # Wäschestangen auf Auslegern vor dem Fenster
schiebefenster(b, glas='glas_a', frost=True)
bank(b, FW)
for s in (-1, 1):
    x = s * (FW / 2 + .14)
    b.stab((x, .50, 0), (x, .50, .56), .028, 'blech')
    rohr(b, (x, .18, .012), (x, .49, .50), .022, 'blech')
stange(b, -FW / 2 - .30, FW / 2 + .26, .535, .30)
stange(b, -FW / 2 - .26, FW / 2 + .30, .535, .50)
tuch(b, -.55, .535, .50, .36, .72, 'stoff')
tuch(b, -.08, .535, .50, .42, .55, 'stoff_b')
tuch(b, .52, .535, .50, .34, .78, 'stoff_s')
tuch(b, .28, .535, .30, .5, .46, 'stoff')

b = K.teil('og_f_futon', 'og', loch=LF, sitz=FS, gewicht=1.3, familie='fenster', gh=1.6)   # Fenstergeländer, darüber hängt das Bettzeug
schiebefenster(b, glas='glas_a')
bank(b, FW)
for y in (.10, .36, .62):
    b.stab((-FW / 2 + .02, y, .12), (FW / 2 - .02, y, .12), .026, 'alu')
for s in (-1, 1):
    b.stab((s * (FW / 2 - .02), .10, .12), (s * (FW / 2 - .02), .62, .12), .026, 'alu')
    b.stab((s * (FW / 2 - .02), .62, 0), (s * (FW / 2 - .02), .62, .12), .026, 'alu')
    b.stab((s * (FW / 2 - .02), .10, 0), (s * (FW / 2 - .02), .10, .12), .026, 'alu')
b.profil([(.19, -.02), (.20, .58), (.17, .67), (-.05, .67), (-.08, .58)], -.70, .28, 'stoff', enden=True)

# kleines Fenster von Bad oder Küche, daneben Durchlauferhitzer und Abluft
KW, KH = .74, .57
LK = bogen('gerade', -KW / 2, KW / 2, 0, KH)
b = K.teil('og_klein', 'og', loch=LK, sitz=1.42, gewicht=1.2, familie='fenster', gh=1.5)
schiebefenster(b, KW, KH, glas='milch')
bank(b, KW)
b.quader(-1.02, -.62, .03, -.60, -.06, .25, 'kunst', ohne='vh')
tafel(b, 'kessel', -1.02, -.62, -.60, -.06, .25)
b.stab((-.92, -1.30, .05), (-.92, -.62, .05), .03, 'blech')
b.stab((-.72, -1.30, .05), (-.72, -.62, .05), .03, 'blech')
b.quader(.62, .12, 0, .80, .30, .09, 'blech', ohne='h')     # Wetterhaube der Abluft
b.quader(.64, .08, .0, .78, .12, .07, 'dunkel', ohne='ho')

# ====================================================================================================
# Obergeschoss, Familie "mansion": das ganze Feld ist ein Balkon zwischen Wandscheiben und Deckenplatten
# ====================================================================================================
BW, BH, BT, BP, SL, PF, BR = 2.7, 2.85, .9, .22, .17, .10, 1.08   # Breite, Höhe, Tiefe hinter der Wandebene, Überstand, Deckenstärke, halbe Wandscheibe, Brüstungshöhe
LB = bogen('gerade', -BW / 2, BW / 2, 0, BH)


def nische(b, tief, vor, pf):
    """Zurückgesetztes Feld zwischen Wandscheiben: Deckenstirn, Decke, Boden, Seiten, Rückwand"""
    x0, x1, yc = -BW / 2, BW / 2, BH - SL
    vorn(b, x0, yc, x1, BH, vor, 'beton')                      # Stirn der Decke
    unten(b, x0, -tief, x1, vor, yc, 'innen')
    if vor > .01:
        oben(b, x0, 0, x1, vor, BH, 'beton')
        unten(b, x0, 0, x1, vor, 0, 'beton')
        links(b, x0, yc, 0, BH, vor, 'beton')
        rechts(b, x1, yc, 0, BH, vor, 'beton')
    oben(b, x0 + pf, -tief, x1 - pf, max(vor - .12, 0), .004, 'innen')
    for s in (-1, 1):                                          # Wandscheiben zwischen den Wohnungen
        vorn(b, min(s * BW / 2, s * (BW / 2 - pf)), 0, max(s * BW / 2, s * (BW / 2 - pf)), yc, 0, 'bruest')
    rechts(b, x0 + pf, 0, -tief, yc, 0, 'innen')
    links(b, x1 - pf, 0, -tief, yc, 0, 'innen')
    vorn(b, x0 + pf, 0, x1 - pf, yc, -tief, 'innen')           # Rückwand
    return x0, x1, yc


def balkonfeld(name, gewicht, art, glas, tuer=-.22, **meta):
    b = K.teil(name, 'og', loch=LB, voll=1, breite=BW, gewicht=gewicht, familie='mansion', satz='block', **meta)
    x0, x1, yc = nische(b, BT, BP, PF)
    LD = bogen('gerade', tuer - .85, tuer + .85, .06, 2.04)
    b.zug([(0, -BT), (0, -BT + .035), (-.04, -BT + .035)], LD, 'alu')
    vorn(b, tuer - .81, .10, tuer + .81, 2.0, -BT + .012, glas)
    vorn(b, tuer - .03, .10, tuer + .03, 2.0, -BT + .036, 'alu')
    b.stab((x1 - PF - .09, 0, -BT + .09), (x1 - PF - .09, yc, -BT + .09), .075, 'kunst')   # Fallrohr
    if art == 'fest':       # geschlossene Brüstung in der Hausfarbe, obenauf ein Handlauf
        vorn(b, x0, 0, x1, BR, BP, 'bruest')
        links(b, x0, 0, 0, BR, BP, 'bruest')
        rechts(b, x1, 0, 0, BR, BP, 'bruest')
        hinten(b, x0 + PF, 0, x1 - PF, BR, BP - .12, 'innen')
        b.quader(x0, BR, BP - .14, x1, BR + .04, BP + .015, 'alu', ohne='u')
    else:                   # Aufkantung aus Beton, darüber Rahmen aus Aluminium mit trüben Tafeln
        vorn(b, x0, 0, x1, .14, BP, 'beton')
        links(b, x0, 0, 0, .14, BP, 'beton')
        rechts(b, x1, 0, 0, .14, BP, 'beton')
        oben(b, x0, BP - .12, x1, BP, .14, 'beton')
        zt = BP - .05
        b.quader(x0, BR, zt - .03, x1, BR + .045, zt + .03, 'alu', ohne='u')
        b.quader(x0, .20, zt - .02, x1, .24, zt + .02, 'alu', ohne='h')
        for i in range(4):
            x = x0 + .03 + i * (BW - .06) / 3
            b.quader(x - .025, .14, zt - .02, x + .025, BR, zt + .02, 'alu', ohne='hou')
        for i in range(3):
            xa = x0 + .03 + i * (BW - .06) / 3
            beidseitig(b, xa + .025, .24, xa + (BW - .06) / 3 - .025, BR, zt, 'milch')
    return b


b = balkonfeld('og_bk_a', 3, 'fest', 'glas_a')
for x in (-.95, .95):
    b.stab((x, BH - SL - .42, -.12), (x, BH - SL, -.12), .022, 'blech')
stange(b, -1.12, 1.12, BH - SL - .42, -.12)

b = balkonfeld('og_bk_b', 3, 'tafel', 'glas_b', tuer=.2)
klima(b, -.72, .01, -BT + .06)
for x in (-.95, .95):
    b.stab((x, BH - SL - .42, -.12), (x, BH - SL, -.12), .022, 'blech')
stange(b, -1.12, 1.12, BH - SL - .42, -.12)
tuch(b, .35, BH - SL - .42, -.12, .44, .62, 'stoff_s')
tuch(b, .82, BH - SL - .42, -.12, .30, .50, 'stoff_b')

b = balkonfeld('og_bk_c', 2.2, 'fest', 'glas_b', tuer=.1)   # Bettzeug über der Brüstung, Wäsche an der Stange
futon(b, -1.1, .15, BR + .04, BP - .14, BP + .015)
futon(b, .32, 1.05, BR + .04, BP - .14, BP + .015, h=.5, m='stoff_r')
for x in (-.95, .95):
    b.stab((x, BH - SL - .42, -.12), (x, BH - SL, -.12), .022, 'blech')
stange(b, -1.12, 1.12, BH - SL - .42, -.12)
tuch(b, -.6, BH - SL - .42, -.12, .5, .55, 'stoff_b')
tuch(b, -.1, BH - SL - .42, -.12, .3, .66, 'stoff')

# ====================================================================================================
# Obergeschoss, Familie "gang": offener Laubengang vor den Wohnungstüren (Stahltür, Küchenfenster mit Gitter, Zählerschrank)
# ====================================================================================================
GT = 1.25


def gangfeld(name, gewicht, art, sp=1):
    b = K.teil(name, 'og', loch=LB, voll=1, breite=BW, gewicht=gewicht, familie='gang', satz='block')
    x0, x1, yc = nische(b, GT, 0, .08)
    zr = -GT
    xt, xf, xz = sp * -.62, sp * .52, sp * -1.17
    vorn(b, xt - .47, 0, xt + .47, 2.06, zr + .006, 'blech')            # Zarge und Türblatt
    vorn(b, xt - .41, .03, xt + .41, 2.0, zr + .014, 'alu')
    vorn(b, xt - .14, 1.02, xt + .14, 1.06, zr + .018, 'blech')
    b.quader(xt + sp * .27, .95, zr + .014, xt + sp * .34, 1.07, zr + .07, 'blech', ohne='h')
    vorn(b, xz - .10, .25, xz + .10, 1.95, zr + .01, 'kunst')            # Zählerschrank
    tafel(b, 'zaehler', xz - .08, 1.35, xz + .08, 1.59, zr + .014, rau=.3, dichte=.8)
    vorn(b, xf - .50, 1.08, xf + .50, 1.88, zr + .006, 'alu')            # Küchenfenster mit Gitter
    vorn(b, xf - .46, 1.12, xf + .46, 1.84, zr + .012, 'milch')
    for i in range(7):
        x = xf - .42 + i * .14
        vorn(b, x - .011, 1.06, x + .011, 1.90, zr + .07, 'alu')
    for y in (1.14, 1.80):
        vorn(b, xf - .52, y, xf + .52, y + .022, zr + .075, 'alu')
    if art == 'fest':       # geschlossene Brüstung
        vorn(b, x0, 0, x1, 1.15, .02, 'bruest')
        hinten(b, x0 + .08, 0, x1 - .08, 1.15, -.13, 'innen')
        b.quader(x0, 1.15, -.15, x1, 1.19, .02, 'alu', ohne='u')
    else:                   # Aufkantung, darüber Geländer aus Flachstäben
        vorn(b, x0, 0, x1, .14, .02, 'beton')
        oben(b, x0, -.12, x1, .02, .14, 'beton')
        b.quader(x0, 1.12, -.08, x1, 1.16, -.02, 'alu', ohne='u')
        beidseitig(b, x0, .22, x1, .26, -.05, 'alu')
        for i in range(19):
            x = x0 + .075 + i * (BW - .15) / 18
            beidseitig(b, x - .012, .26, x + .012, 1.12, -.05, 'alu')
    return b


b = gangfeld('og_gang_a', 2.6, 'fest')
b = gangfeld('og_gang_b', 1.6, 'stab', -1)
b.quader(.55, .004, -GT + .05, .85, .30, -GT + .20, 'kunst', ohne='hu')     # Gaszähler am Boden

# ====================================================================================================
# Treppenhaus: offene Fluchttreppe aus Stahl in einer Spalte der Schauseite (Regel "erker"), je Geschoss ein Stück
# ====================================================================================================
TT, PL, STB = 1.9, .55, .88      # Tiefe des Schachts, Podestbreite, Laufbreite
b = K.teil('erker_treppe', 'erker', loch=LB, breite=BW, satz='block')
x0, x1 = -BW / 2, BW / 2
vorn(b, x0, 0, x1, BH, -TT, 'innen')
rechts(b, x0, 0, -TT, BH, 0, 'innen')
links(b, x1, 0, -TT, BH, 0, 'innen')


def lauf(b, xa, ya, xb, yb, za, zb, n=8, gel=True, bis=None):
    """Treppenlauf von (xa, ya) hinauf nach (xb, yb) zwischen za (hinten) und zb (vorn): Stufen, Untersicht, Wange vorn, Geländer"""
    d, tr, st = (1 if xb > xa else -1), abs(xb - xa) / n, (yb - ya) / n
    for i in range(n):
        x, y = xa + d * i * tr, ya + i * st
        (links if d > 0 else rechts)(b, x, y, za, y + st, zb, 'stahl')
        oben(b, min(x, x + d * tr), za, max(x, x + d * tr), zb, y + st, 'stahl')
    u, kl = .17, lambda y: min(max(y, 0.), BH)      # nichts darf über das Geschoss hinausragen: das Teil wird auf die Geschosshöhe gedehnt
    q = [(xa, kl(ya - u), za), (xb, yb - u, za), (xb, yb - u, zb), (xa, kl(ya - u), zb)]
    b.viereck(*(q if d > 0 else q[::-1]), 'stahl')
    (xl, yl), (xr, yr) = sorted(((xa, ya), (xb, yb)))
    b.viereck((xl, kl(yl - u), zb), (xr, kl(yr - u), zb), (xr, kl(yr + st + .04), zb), (xl, kl(yl + st + .04), zb), 'stahl')     # Wange
    if gel:
        ho = .95 + st
        t = 1. if bis is None else max(0., min(1., (bis - (yl if d > 0 else yr) - ho - .05) / abs(yr - yl)))
        if d > 0:
            xr, yr = xl + (xr - xl) * t, yl + (yr - yl) * t
        else:
            xl, yl = xr + (xl - xr) * t, yr + (yl - yr) * t
        b.viereck((xl, yl + ho, zb), (xr, yr + ho, zb), (xr, yr + ho + .05, zb), (xl, yl + ho + .05, zb), 'stahl')
        m = max(1, round(abs(xr - xl) / .2))
        for i in range(m + 1):
            x = xl + (xr - xl) * i / m
            y = yl + (yr - yl) * i / m
            b.viereck((x - .012, y + st + .04, zb), (x + .012, y + st + .04, zb), (x + .012, y + ho, zb), (x - .012, y + ho, zb), 'stahl')


def gelaender(b, xa, xb, y, z):
    vorn(b, xa, y + .95, xb, y + 1.0, z, 'stahl')
    m = max(1, round((xb - xa) / .14))
    for i in range(m + 1):
        x = xa + (xb - xa) * i / m
        vorn(b, x - .012, y, x + .012, y + .95, z, 'stahl')


ym = BH / 2
lauf(b, x0 + PL, 0, x1 - PL, ym, -.04 - STB, -.04)                       # vorderer Lauf: vom Geschoss zum Zwischenpodest
lauf(b, x1 - PL, ym, x0 + PL, BH, -TT + .04, -TT + .04 + STB, bis=BH)    # hinterer Lauf: weiter zum nächsten Geschoss
oben(b, x1 - PL, -TT, x1, 0, ym, 'stahl')                                  # Zwischenpodest rechts
unten(b, x1 - PL, -TT, x1, 0, ym - .12, 'stahl')
vorn(b, x1 - PL, ym - .12, x1, ym, 0, 'stahl')
links(b, x1 - PL, ym - .12, -TT, ym, 0, 'stahl')
gelaender(b, x1 - PL, x1, ym, -.02)
oben(b, x0, -TT, x0 + PL, 0, .004, 'stahl')                                # Podest am Geschoss links, von unten das des nächsten Geschosses
unten(b, x0, -TT, x0 + PL, 0, BH - .12, 'stahl')
vorn(b, x0, BH - .12, x0 + PL, BH, 0, 'stahl')
rechts(b, x0 + PL, BH - .12, -TT, BH, 0, 'stahl')
gelaender(b, x0, x0 + PL, .004, -.02)

# ====================================================================================================
# Obergeschoss, Familie "zakkyo": Mieterhaus mit breiten Fenstern, Jalousien und Schrift im Fenster
# ====================================================================================================
ZW, ZH, ZS = 2.1, 1.38, .78
LZ = bogen('gerade', -ZW / 2, ZW / 2, 0, ZH)


def breitfenster(name, gewicht, **meta):
    b = K.teil(name, 'og', loch=LZ, sitz=ZS, gewicht=gewicht, familie='zakkyo', satz='block', **meta)
    rahmen(b, LZ)
    zg = -FT - .022
    vorn(b, -ZW / 2, 0, ZW / 2, ZH, zg, 'glas_c')
    for x in (-ZW / 4, 0, ZW / 4):
        b.quader(x - .024, .034, zg, x + .024, ZH - .034, zg + .02, 'alu', ohne='hou')
    bank(b, ZW)
    return b, zg


b, zg = breitfenster('og_bu_a', 2.5)
vorn(b, -ZW / 2 + .034, ZH * .45, -.024, ZH - .034, zg + .006, 'jalousie')
vorn(b, ZW / 4 + .024, ZH * .2, ZW / 2 - .034, ZH - .034, zg + .006, 'jalousie')

b, zg = breitfenster('og_bu_b', 1.3)
tafel(b, 'film_a', -1.0, .06, 1.0, .50, zg + .008, rau=.25)
vorn(b, .024, ZH * .62, ZW / 2 - .034, ZH - .034, zg + .006, 'jalousie')

b, zg = breitfenster('og_bu_c', 1.3)
tafel(b, 'film_b', -1.0, .80, 1.0, 1.24, zg + .008, rau=.25)
klima(b, .55, -.66, .05, halter=True, kanal=.5, seite=1)

# ====================================================================================================
# Erdgeschoss
# ====================================================================================================
# Hauseingang: zurückgesetzte Glastür im Aluminiumrahmen, daneben die Briefkästen, darüber der Hausname
TW, TH = 1.9, 2.1
LT = bogen('gerade', -TW / 2, TW / 2, 0, TH)
b = K.teil('eg_tuer', 'eg', art='tuer', loch=LT, sitz=.03, gewicht=2, boden=1, satz='block')
b.laibung(LT, .42, 'bruest', unten=False)
oben(b, -TW / 2, -.42, TW / 2, 0, 0, 'beton')
vorn(b, -TW / 2, 0, TW / 2, TH, -.42, 'glas_c')
b.zug([(0, -.405), (-.045, -.405)], LT, 'alu')
for x in (-.42, .52):
    b.quader(x - .025, .045, -.42, x + .025, TH - .045, -.40, 'alu', ohne='hou')
b.quader(-.42, 1.02, -.42, .52, 1.10, -.39, 'alu', ohne='hlr')
b.stab((.40, .85, -.36), (.40, 1.30, -.36), .03, 'blech')
b.quader(.56, .95, -.41, .93, 1.33, -.33, 'blech', ohne='hv')
tafel(b, 'post', .56, .95, .93, 1.33, -.33, rau=.3)
tafel(b, 'name', -.6, TH + .10, .2, TH + .25, .012, rau=.3)
b.quader(.45, TH + .11, 0, .62, TH + .22, .11, 'kunst', ohne='h')      # Lampe über der Tür

# Nebeneingang: Stahltür mit Briefschlitz
SW, SH = .86, 2.0
LS2 = bogen('gerade', -SW / 2, SW / 2, 0, SH)
b = K.teil('eg_stahl', 'eg', art='tuer', loch=LS2, sitz=.04, gewicht=1, boden=1, gh=.3)
rahmen(b, LS2, .06)
vorn(b, -SW / 2, 0, SW / 2, SH, -.082, 'alu')
vorn(b, -.16, 1.02, .16, 1.07, -.079, 'blech')
b.quader(.26, .96, -.082, .37, .99, -.03, 'blech', ohne='h')
tafel(b, 'zaehler', SW / 2 + .12, 1.35, SW / 2 + .32, 1.65, .09, rau=.3)
b.quader(SW / 2 + .12, 1.35, 0, SW / 2 + .32, 1.65, .09, 'blech', ohne='hv')
b.stab((SW / 2 + .22, 1.65, .03), (SW / 2 + .22, 2.02, .03), .026, 'blech')

# Läden: Glasfront aus Schiebetüren im Aluminiumrahmen, darüber das Schild
LW, LH = 2.0, 1.95
LL = bogen('gerade', -LW / 2, LW / 2, 0, LH)


def ladenschild(b, feld, y=LH + .05):
    b.quader(-1.15, y, 0, 1.15, y + .42, .09, 'dunkel', ohne='hv')
    tafel(b, feld, -1.15, y, 1.15, y + .42, .09)


def glasfront(b, glas='glas_c'):
    rahmen(b, LL, .11)
    zg = -.132
    vorn(b, -LW / 2, 0, LW / 2, LH, zg, glas)
    for x in (-LW / 4, 0, LW / 4):
        b.quader(x - .028, .034, zg, x + .028, LH - .034, zg + .022, 'alu', ohne='hou')
    vorn(b, -LW / 2 + .034, .034, LW / 2 - .034, .26, zg + .01, 'alu')         # Sockelblech der Türen
    vorn(b, -LW / 2 + .034, .92, LW / 2 - .034, .98, zg + .01, 'alu')
    return zg


b = K.teil('eg_laden_a', 'eg', art='laden', loch=LL, sitz=.04, gewicht=2.2, boden=1, breit=1, satz='block')
zg = glasfront(b)
ladenschild(b, 'laden_a')
tafel(b, 'offen', .12, 1.30, .46, 1.43, zg + .012, rau=.5)

b = K.teil('eg_laden_b', 'eg', art='laden', loch=LL, sitz=.04, gewicht=2, boden=1, breit=1, satz='block')   # mit Zeltdach
glasfront(b)
ladenschild(b, 'laden_b')
MY, MZ = LH + .03, .95
b.viereck((-1.15, MY - .34, MZ), (1.15, MY - .34, MZ), (1.15, MY, .1), (-1.15, MY, .1), 'markise')
b.viereck((1.15, MY - .34, MZ), (-1.15, MY - .34, MZ), (-1.15, MY, .1), (1.15, MY, .1), 'markise')
beidseitig(b, -1.15, MY - .52, 1.15, MY - .34, MZ, 'markise')
for x in (-1.13, 1.13):
    rohr(b, (x, MY - .36, .1), (x, MY - .36, MZ), .022, 'blech')

b = K.teil('eg_laden_zu', 'eg', art='laden', loch=LL, sitz=.04, gewicht=2, boden=1, breit=1, satz='block')   # Rollladen unten
rahmen(b, LL, .08, 'blech')
vorn(b, -LW / 2, 0, LW / 2, LH, -.10, 'rolltor')
b.quader(-LW / 2 + .034, .0, -.10, LW / 2 - .034, .07, -.07, 'blech', ohne='hlru')
ladenschild(b, 'laden_d')

b = K.teil('eg_laden_c', 'eg', art='laden', loch=LL, sitz=.04, gewicht=1.4, boden=1, breit=1, satz='block')   # Makler: das Fenster voller Aushänge
zg = glasfront(b)
ladenschild(b, 'laden_e')
tafel(b, 'aushang', -.955, .30, -.045, 1.62, zg + .008, rau=.5, dichte=.7)
vorn(b, .045, .30, .955, 1.62, zg + .008, druck('aushang', 'x', .955, .045, .30, 1.62, rau=.5, dichte=.7))

b = K.teil('eg_laden_d', 'eg', art='laden', loch=LL, sitz=.04, gewicht=1.3, boden=1, breit=1, satz='block')   # Friseur mit Drehsäule
zg = glasfront(b, 'glas_b')
ladenschild(b, 'laden_f')
b.quader(.87, .90, .03, 1.03, .96, .19, 'weiss', ohne='h')
b.quader(.87, 1.46, .03, 1.03, 1.52, .19, 'weiss', ohne='h')
tafel(b, 'pol', .88, .96, 1.02, 1.46, .18, rau=.3)
tafel_quer(b, 'pol', 1.02, .04, .18, .96, 1.46, 1, rau=.3)
tafel_quer(b, 'pol', .88, .04, .18, .96, 1.46, -1, rau=.3)

# Gaststätte: Schiebetür aus Holzstäben, kleines Vordach, rote Laterne, Speisekarte
GW, GH = 1.7, 1.92
LG = bogen('gerade', -GW / 2, GW / 2, 0, GH)
b = K.teil('eg_lokal', 'eg', art='laden', loch=LG, sitz=.04, gewicht=1.6, boden=1, breit=1, satz='block')
b.zug([(.07, .03), (0, .03), (0, -.10), (-.05, -.10), (-.05, -.12)], LG, 'holz')
vorn(b, -GW / 2, 0, GW / 2, GH, -.12, 'koshi')
for y in (.05, .62, GH - .09):
    vorn(b, -GW / 2 + .05, y, GW / 2 - .05, y + .07, -.108, 'holz')
b.quader(-.035, .05, -.12, .035, GH - .05, -.10, 'holz', ohne='hou')
ladenschild(b, 'laden_c', GH + .1)
b.viereck((-1.15, GH - .12 + .1, .62), (1.15, GH - .12 + .1, .62), (1.15, GH + .1, .09), (-1.15, GH + .1, .09), 'dunkel')
b.viereck((1.15, GH - .12 + .1, .62), (-1.15, GH - .12 + .1, .62), (-1.15, GH + .1, .09), (1.15, GH + .1, .09), 'holz')
b.dreh([(.05, 0), (.13, .07), (.155, .19), (.13, .31), (.05, .38)], GW / 2 + .22, .30, 6, 'laterne', y0=1.18)
b.dreh([(.0, -.03), (.06, -.03), (.06, 0)], GW / 2 + .22, .30, 6, 'eisen', y0=1.18)
b.dreh([(.06, .38), (.06, .41), (.0, .41)], GW / 2 + .22, .30, 6, 'eisen', y0=1.18)
b.stab((GW / 2 + .22, 1.59, .30), (GW / 2 + .22, 1.86, .30), .012, 'eisen')
b.stab((GW / 2 + .22, 1.86, 0), (GW / 2 + .22, 1.86, .32), .02, 'eisen')

# Zwei Getränkeautomaten vor glatter Wand
b = K.teil('eg_automat', 'eg', art='fenster', sitz=0, gewicht=1.3, boden=1, breit=1, satz='block')
for x, feld, farbe in ((-.52, 'automat_a', 'weiss'), (.52, 'automat_b', 'rot')):
    b.quader(x - .5, .03, .04, x + .5, 1.83, .74, farbe, ohne='vhu')
    tafel(b, feld, x - .5, .03, x + .5, 1.83, .74, rau=.3, dichte=1.0)
    b.quader(x - .5, 1.76, .74, x + .5, 1.83, .79, farbe, ohne='ho')

# Glatte Wand mit dem, was sich an Hauswänden sammelt: Klimagerät, Zähler, Rohre, Schild vom Parkplatz
b = K.teil('eg_wand', 'eg', art='fenster', sitz=0, gewicht=1.5, boden=1, gh=1.4)
klima(b, -.55, .10, .06, kanal=2.2, seite=-1)
b.quader(.30, 1.32, 0, .50, 1.62, .10, 'blech', ohne='hv')
tafel(b, 'zaehler', .30, 1.32, .50, 1.62, .10, rau=.3)
b.stab((.40, 1.62, .03), (.40, 2.35, .03), .026, 'blech')
b.quader(.62, .42, .03, .94, .72, .20, 'blech', ohne='h')      # Gaszähler auf seinen Rohren
b.stab((.70, 0, .11), (.70, .42, .11), .03, 'blech')
b.stab((.86, 0, .11), (.86, .42, .11), .03, 'blech')

b = K.teil('eg_parken', 'eg', art='fenster', sitz=0, gewicht=.7, boden=1, satz='block')   # Schild des Monatsparkplatzes, Feuerlöscher
tafel(b, 'parken', -.45, 1.25, .45, 1.85, .025, rau=.4)
b.quader(-.45, 1.25, 0, .45, 1.85, .025, 'blech', ohne='hv')
tafel(b, 'loescher', .72, .40, .94, .90, .15, rau=.4)
b.quader(.72, .40, 0, .94, .90, .15, 'rot', ohne='hv')

# Fenster im Erdgeschoss mit Gitter aus Aluminiumstäben, Ornamentglas
EH = .97
LE = bogen('gerade', -FW / 2, FW / 2, 0, EH)
b = K.teil('eg_fenster', 'eg', art='fenster', loch=LE, sitz=1.05, gewicht=3, gh=3)
schiebefenster(b, FW, EH, glas='milch')
bank(b, FW)
for i in range(9):
    x = -FW / 2 + .05 + i * (FW - .1) / 8
    b.stab((x, -.02, .055), (x, EH + .02, .055), .018, 'alu')
for y in (.10, EH - .10):
    b.stab((-FW / 2 - .03, y, .035), (FW / 2 + .03, y, .035), .022, 'alu')

# ---------- nur Wohnhaus ----------
# Haustür mit gefliestem Podest, Vordach, Briefkasten und Lampe
HW, HH = 1.26, 1.98
LH2 = bogen('gerade', -HW / 2, HW / 2, 0, HH)
b = K.teil('eg_h_tuer', 'eg', art='tuer', loch=LH2, sitz=.16, gewicht=1, boden=1, satz='haus')
b.zug([(.03, .014), (0, .014), (0, -.16), (-.04, -.16)], LH2, 'alu')
vorn(b, -HW / 2 + .04, .04, .30, HH - .04, -.18, 'holz')            # Türblatt
vorn(b, .30, .04, HW / 2 - .04, HH - .04, -.18, 'milch')            # festes Seitenteil aus Ornamentglas
b.quader(.27, .04, -.18, .33, HH - .04, -.155, 'alu', ohne='hou')
vorn(b, -.20, .50, -.10, 1.75, -.176, 'milch')                      # Lichtschlitz im Türblatt
b.stab((.14, .75, -.13), (.14, 1.45, -.13), .03, 'blech')           # Stoßgriff
b.quader(-.95, -.16, 0, .95, 0, .85, 'beton', ohne='hu')             # Podest
b.quader(-.80, HH + .05, 0, .80, HH + .09, .75, 'alu', ohne='h')    # Vordach
b.quader(-HW / 2 - .42, 1.05, 0, -HW / 2 - .12, 1.27, .11, 'blech', ohne='h')   # Briefkasten
vorn(b, -HW / 2 - .38, 1.21, -HW / 2 - .16, 1.235, .112, 'dunkel')
b.quader(-HW / 2 - .34, 1.45, 0, -HW / 2 - .20, 1.60, .03, 'dunkel', ohne='h')   # Klingel mit Namensschild
b.quader(HW / 2 + .14, 1.72, 0, HW / 2 + .24, 1.94, .10, 'milch', ohne='h')      # Wandlampe

# Terrassentür im Erdgeschoss: bodentiefes Schiebefenster über dem Sockel, Rollladen ein Stück herunter, davor ein Trittstein
PH = 1.75
LP = bogen('gerade', -FW / 2, FW / 2, 0, PH)
b = K.teil('eg_h_terrasse', 'eg', art='fenster', loch=LP, sitz=.46, gewicht=2.2, satz='haus')
schiebefenster(b, FW, PH, glas='glas_a', zu=.22)
bank(b, FW)
b.quader(-.45, -.46, 0, .45, -.26, .40, 'beton', ohne='hu')

# Balkon des Wohnhauses: Kasten mit Plattenverkleidung, Handlauf, Stangen für die Wäsche, Bettzeug über der Brüstung
HB, HT = 2.24, .92
LD2 = bogen('gerade', -FW / 2, FW / 2, 0, 1.95)
b = K.teil('og_h_balkon', 'og', loch=LD2, sitz=.06, gewicht=1, balkon=1, satz='haus')
schiebefenster(b, FW, 1.95, glas='glas_b')
x0, x1 = -HB / 2, HB / 2
vorn(b, x0, -.22, x1, 1.0, HT, 'platte')
links(b, x0, -.22, 0, 1.0, HT, 'platte')
rechts(b, x1, -.22, 0, 1.0, HT, 'platte')
unten(b, x0, 0, x1, HT, -.22, 'innen')
hinten(b, x0 + .1, -.06, x1 - .1, 1.0, HT - .1, 'innen')
rechts(b, x0 + .1, -.06, 0, 1.0, HT - .1, 'innen')
links(b, x1 - .1, -.06, 0, 1.0, HT - .1, 'innen')
oben(b, x0 + .1, 0, x1 - .1, HT - .1, -.06, 'innen')
for (xa, za, xb, zb) in ((x0 - .012, HT - .112, x1 + .012, HT + .012), (x0 - .012, 0, x0 + .112, HT - .112), (x1 - .112, 0, x1 + .012, HT - .112)):
    b.quader(xa, 1.0, za, xb, 1.04, zb, 'alu', ohne='u')
for x in (x0 + .25, x1 - .25):
    b.stab((x, 1.04, HT - .16), (x, 1.78, HT - .16), .028, 'blech')
stange(b, x0 + .08, x1 - .08, 1.74, HT - .16)
tuch(b, .55, 1.74, HT - .16, .42, .6, 'stoff_b')
tuch(b, .12, 1.74, HT - .16, .3, .52, 'stoff')
futon(b, -.98, -.05, 1.04, HT - .112, HT + .012, h=.66)

# ====================================================================================================
# Bänder
# ====================================================================================================
ATT = .55   # Brüstung des Flachdachs, wie in den Regeln
b = K.teil('sims', 'sims', breite=2.0, satz='block')        # Blechabdeckung der Dachbrüstung
b.profil([(0, ATT - .05), (.028, ATT - .05), (.028, ATT + .014), (-.05, ATT + .014)], 0, 2.0, 'blech')
b = K.teil('sims_h', 'sims', breite=2.0, satz='haus')       # Traufe des Wohnhauses: Stirnbrett, Untersicht, Dachrinne
vorn(b, 0, -.335, 2.0, -.165, .505, 'alu')
unten(b, 0, 0, 2.0, .505, -.335, 'innen')
b.profil([(.52, -.285), (.545, -.31), (.60, -.31), (.63, -.28), (.63, -.225)], 0, 2.0, 'kunst')
b = K.teil('sockel', 'sockel', breite=2.0, boden=1, satz='block')
b.profil([(.02, 0), (.02, .24), (0, .26)], 0, 2.0, 'beton')
b = K.teil('sockel_h', 'sockel', breite=2.0, boden=1, satz='haus')   # Streifenfundament mit Lüftungsschlitz
b.profil([(.035, 0), (.035, .40), (0, .425)], 0, 2.0, 'beton')
vorn(b, .82, .20, 1.18, .30, .037, 'dunkel')
b = K.teil('band', 'band', breite=2.0, satz='block')        # Deckenstirn als schmaler Streifen
b.profil([(0, -.075), (.016, -.075), (.016, .065), (0, .075)], 0, 2.0, 'beton')

# ====================================================================================================
# Dach
# ====================================================================================================
b = K.teil('dach_tank', 'dach', art='kamin', gewicht=1, satz='block')     # Wassertank aus Platten auf Stahlgestell, Leiter
b.quader(-1.0, 1.0, -1.0, 1.0, 2.5, 1.0, 'tank')
for x in (-.9, .9):
    for z in (-.9, .9):
        b.stab((x, -.3, z), (x, 1.0, z), .07, 'blech')
for z in (-.9, .9):
    b.stab((-.9, .55, z), (.9, .55, z), .05, 'blech')
for x in (.25, .65):
    b.stab((x, 0, 1.05), (x, 2.6, 1.05), .03, 'blech')
for i in range(8):
    beidseitig(b, .25, .3 + i * .3, .65, .325 + i * .3, 1.05, 'blech')

b = K.teil('dach_turm', 'dach', art='kamin', gewicht=1.4, satz='block')   # Aufbau von Treppe und Aufzug mit Stahltür
b.quader(-1.5, -.3, -1.3, 1.5, 2.5, 1.3, 'bruest_f', ohne='ou')
b.quader(-1.56, 2.5, -1.36, 1.56, 2.62, 1.36, 'beton_f')
vorn(b, -.2, .1, .65, 2.05, 1.305, 'alu')
b.quader(-.25, 2.12, 1.3, .7, 2.17, 1.55, 'beton', ohne='h')
b.stab((-1.2, 2.62, -1.0), (-1.2, 4.6, -1.0), .04, 'blech')

b = K.teil('dach_klima', 'dach', art='kamin', gewicht=2, satz='block')    # Reihe von Außengeräten auf Betonstreifen
for z in (-.25, .25):
    b.quader(-1.3, -.3, z - .08, 1.3, .12, z + .08, 'beton_f', ohne='u')
for x in (-.82, 0, .82):
    klima(b, x, .12, -.145, dichte=.5)
    hinten(b, x - .39, .12, x + .39, .67, -.145, 'kunst')
b.stab((-1.2, .30, -.30), (1.25, .30, -.30), .06, 'kunst')

b = K.teil('dach_antenne', 'dach', art='kamin', gewicht=3, satz='haus')   # Fernsehantenne am Mast
b.stab((0, -.3, 0), (0, 2.4, 0), .035, 'blech')
b.stab((-.75, 2.25, 0), (.75, 2.25, 0), .025, 'blech')
for i in range(7):
    x, l = -.7 + i * .22, .26 - i * .018
    b.viereck((x - .008, 2.262, -l), (x + .008, 2.262, -l), (x + .008, 2.262, l), (x - .008, 2.262, l), 'blech')
    b.viereck((x + .008, 2.262, -l), (x - .008, 2.262, -l), (x - .008, 2.262, l), (x + .008, 2.262, l), 'blech')
b.stab((-.3, 1.75, 0), (.3, 1.75, 0), .02, 'blech')
for x in (-.3, 0, .3):
    b.stab((x, 1.75, -.3), (x, 1.75, .3), .014, 'blech')

NG = 24     # Dachneigung des Wohnhauses, wie in den Regeln: der Kollektor liegt auf der Dachfläche
t = math.tan(math.radians(NG))
b = K.teil('dach_sonne', 'dach', art='kamin', gewicht=1.2, satz='haus')   # Warmwasserkollektor mit liegendem Speicher
c, s = math.cos(math.radians(NG)), math.sin(math.radians(NG))
P = lambda x, l, h: (x, -l * s + h * c, l * c + h * s)      # l = Weg die Dachfläche hinab, h = Höhe über der Dachfläche
for (la, lb) in ((-.3, 1.5),):
    b.viereck(P(-1.0, lb, .10), P(1.0, lb, .10), P(1.0, la, .10), P(-1.0, la, .10), 'kollektor')
    b.viereck(P(-1.0, lb, .02), P(1.0, lb, .02), P(1.0, lb, .10), P(-1.0, lb, .10), 'blech')
    b.viereck(P(-1.0, la, .02), P(-1.0, lb, .02), P(-1.0, lb, .10), P(-1.0, la, .10), 'blech')
    b.viereck(P(1.0, lb, .02), P(1.0, la, .02), P(1.0, la, .10), P(1.0, lb, .10), 'blech')
n = 8
for i in range(n):      # Speicher: liegender Zylinder am oberen Rand
    a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
    Q = lambda x, w: P(x, -.52 + .2 * math.cos(w), .26 + .2 * math.sin(w))
    b.viereck(Q(-1.05, a0), Q(1.05, a0), Q(1.05, a1), Q(-1.05, a1), 'blech')
b.flaeche([Q(1.05, 2 * math.pi * i / n) for i in range(n)][::-1], 'blech')
b.flaeche([Q(-1.05, 2 * math.pi * i / n) for i in range(n)], 'blech')

# ====================================================================================================
# Anbauten an den Feldgrenzen
# ====================================================================================================
def leuchtschild(name, feld, anteil):
    b = K.teil(name, 'anbau', hoehe=.25, anteil=anteil, geschosse='og', satz='block')
    b.quader(-.07, 0, .14, .07, 2.3, .64, 'dunkel', ohne='lr')
    tafel_quer(b, feld, .07, .14, .64, 0, 2.3, 1, rau=.3, dichte=.95)
    tafel_quer(b, feld, -.07, .14, .64, 0, 2.3, -1, rau=.3, dichte=.95)
    for y in (.35, 1.95):
        b.stab((0, y, 0), (0, y, .14), .04, 'blech')


leuchtschild('anbau_schild_a', 'schild_a', .06)
leuchtschild('anbau_schild_b', 'schild_b', .05)

b = K.teil('anbau_ac', 'anbau', hoehe=.42, anteil=.07, geschosse='og', ah=.05)   # Klimagerät auf Konsolen
klima(b, 0, 0, .05, halter=True, kanal=1.5, seite=1)

b = K.teil('anbau_zaehler', 'anbau', hoehe=0, anteil=.10, geschosse='eg', ah=.22)   # Stromzähler, Gaszähler, Warmwassergerät
b.quader(-.10, 1.35, 0, .10, 1.65, .10, 'blech', ohne='hv')
tafel(b, 'zaehler', -.10, 1.35, .10, 1.65, .10, rau=.3)
b.stab((0, 1.65, .03), (0, 2.3, .03), .026, 'blech')
b.quader(-.16, .40, .03, .16, .70, .20, 'blech', ohne='h')
b.stab((-.08, 0, .11), (-.08, .40, .11), .03, 'blech')
b.stab((.08, 0, .11), (.08, .40, .11), .03, 'blech')

b = K.teil('anbau_rad', 'anbau', hoehe=0, anteil=.06, geschosse='eg', ah=.10)   # Fahrrad mit Korb, an die Wand gestellt
ZR, RR = .30, .33
reifen(b, -.55, RR, ZR, RR, 'gummi')
reifen(b, .55, RR, ZR, RR, 'gummi')
sattel, lenker, tret = (-.22, .86, ZR), (.42, .98, ZR), (-.08, .30, ZR)
for p, q in (((-.55, RR, ZR), tret), (tret, (-.20, .80, ZR)), (tret, (.36, .70, ZR)), ((-.55, RR, ZR), (-.20, .70, ZR)), ((.36, .70, ZR), (-.20, .62, ZR)), ((.55, RR, ZR), lenker)):
    rohr(b, p, q, .03, 'blech')
b.stab((.42, .98, ZR - .24), (.42, .98, ZR + .24), .024, 'blech')
b.quader(-.33, .84, ZR - .08, -.10, .90, ZR + .08, 'gummi')
b.quader(.50, .62, ZR - .17, .80, .86, ZR + .17, 'blech', ohne='o')

b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, hoehe=0, anteil=.35, ah=.45)   # Fallrohr an den Hausecken, wird auf die Wandhöhe gedehnt
rohr(b, (0, 0, .075), (0, 3.0, .075), .08, 'kunst', n=5)
for y in (.5, 1.5, 2.5):
    b.quader(-.055, y, 0, .055, y + .03, .12, 'blech', ohne='h')

b = K.teil('anbau_stand', 'anbau', hoehe=0, anteil=.035, geschosse='eg', satz='block')   # Aufsteller vor dem Laden
b.quader(-.06, .10, .30, .06, 1.12, .72, 'kunst', ohne='lr')
tafel_quer(b, 'speise', .06, .30, .72, .16, 1.08, 1, rau=.3)
tafel_quer(b, 'speise', -.06, .30, .72, .16, 1.08, -1, rau=.3)
for z in (.34, .68):
    b.quader(-.16, 0, z - .02, .16, .10, z + .02, 'dunkel', ohne='u')

# ====================================================================================================
# Kachelbare Flächen: Wand und Dach je Satz, unter eigenem Namen abgelegt (andere Bausätze nutzen dieselben Fotos anders eingestellt)
# ====================================================================================================
def kachel(schluessel, tex, breite, hell=None, kontrast=1., **kw):
    """Kachelbare Fläche unter eigenem Namen. kontrast < 1 dämpft die Unterschiede zwischen einzelnen Fliesen oder Ziegeln"""
    e = K.kachel(schluessel, tex, breite, hell=hell, **kw)
    if kontrast != 1:
        lin = von_srgb(lade(K._tex(tex, 'color'), 1024)[:, :, :3])
        m = np.maximum(lin.reshape(-1, 3).mean(0), .02)
        c = nach_srgb((1 + (lin / m - 1) * kontrast) * (hell or float(m.mean())))
        schreibe(os.path.join(a[1], tex + '_c.webp'), c, 88)
        schreibe(os.path.join(a[1], tex + '_c_k.webp'), halb(c), 86)
    for k2, v in list(e.items()):
        if isinstance(v, str) and v.endswith('.webp'):
            neu = 'japan_k_' + schluessel + v[len(tex):]
            os.replace(os.path.join(a[1], v), os.path.join(a[1], neu))
            e[k2] = neu
    return e


kachel('wand', 'rounded_square_tiled_wall', 2.0, hell=.66, kontrast=.5)     # Kleinmosaik 45 mm, farblos: die Hausfarbe kommt von der Seite
kachel('band', 'rectangular_facade_tiles_02', 2.11, hell=.62, kontrast=.6)  # liegende Riemchen 100 x 50 mm mit dunklen und hellen Streifen
kachel('putz', 'white_stucco_02', 1.1, hell=.78)                            # Spritzputz auf Beton oder Mörtel
kachel('dach', 'Concrete036', 2.2, hell=.5)                                 # Abdichtung des Flachdachs
kachel('wandh', 'exterior_wall_cladding_03', 1.96, hell=.72)                # Fassadenplatten mit waagrechten Fugen
kachel('dachh', 'roof_09', 3.4, hell=.5, kontrast=.45, orm=True)            # gewellte Dachziegel, farblos: wird dunkelgrau eingefärbt

# ====================================================================================================
# Regeln
# ====================================================================================================
AKZENT = ['#40342c', '#2c2c2e', '#c4c6c7', '#eeeeea', '#5f4a39', '#9a9d9f', '#33302d']   # Aluminium: bronze, schwarz, silbern, weiß, braun
K.regeln = {
    'feld': [2.45, 3.1], 'geschoss': 2.85, 'erdgeschoss': 3.2, 'rand': .35,
    'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .22, 'algen': .08, 'flecken': .25, 'gewicht': 1},
    'waende': [
        {'name': 'band', 'kachel': 'band', 'abplatzen': 0, 'feucht': .12, 'algen': .06, 'flecken': .2, 'gewicht': .8, 'farben': ['#9a7564', '#836253', '#b39d86', '#6e574c', '#c6b9a6', '#8e908e', '#766353', '#94705a']},
        {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .4, 'algen': .15, 'flecken': .35, 'gewicht': .9, 'farben': ['#e9e4d6', '#ddd6c6', '#cfc9bc', '#bdb7aa', '#ecdfc6', '#dccdb6', '#c9d0d0', '#f1efe8', '#d2c1ac', '#dcc5b5', '#e3dcc0']},
    ],
    'brandwand': {'farbe': '#aaa79f', 'art': 'putz'},
    'erker': {'anteil': .3, 'von': 0, 'bis': 99, 'spalte': 'seite'},
    'farben': {'wand': ['#e9e4d8', '#d9cfba', '#c8baa0', '#b5a68d', '#a08a70', '#8d7460', '#bcbfc0', '#8f9497', '#dccdbf', '#c9d0d2', '#efeee9', '#6f5a4b', '#9c7458', '#d8d0b6'], 'akzent': AKZENT},
    'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farbe': '#8d9790', 'kamine': 1.3, 'attika': ATT},
    'haus': {'breite': [5.5, 13], 'traufsprung': 3.2},
    'balkon': 0, 'edel': 0, 'band': .45, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 14, 'mitte': .3, 'wand': 2.6},
}
REGELN_HAUS = {
    'feld': [2.3, 3.2], 'geschoss': 2.7, 'erdgeschoss': 2.85, 'rand': .5,
    'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .05, 'algen': .06, 'flecken': .12, 'gewicht': 1},
    'waende': [{'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .08, 'algen': .08, 'flecken': .18, 'gewicht': .6, 'farben': ['#efece2', '#e6dfcf', '#d9d2c2', '#e9e1d0', '#cfcabd', '#f3f1ea', '#d8c9b4', '#c9c4b8']}],
    'farben': {'wand': ['#e8e1d2', '#dccfb7', '#cdbb97', '#c1b9aa', '#a9a196', '#ebe9e3', '#8e7d6c', '#6c7076', '#d8c6b2', '#baa78c', '#4d525a', '#f0eadd', '#b9b3a2'], 'akzent': AKZENT},
    'dach': {'form': 'walm', 'neigung': NG, 'ueberstand': .5, 'kachel': 'dach', 'farbe': '#666b72', 'kamine': .75},
    'balkon': .6, 'balkonGeschosse': [1], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .1, 'tueren': {'abstand': 30, 'mitte': .3, 'wand': 3},
}


def bilanz():
    """Flächen je Material und Teil: zeigt vor dem Backen, wie scharf das Teilebild wird (Punkte je Meter für Flächen mit Dichte 1)"""
    def inhalt(p):
        n = [0., 0., 0.]
        for i in range(1, len(p) - 1):
            u, v = [p[i][j] - p[0][j] for j in range(3)], [p[i + 1][j] - p[0][j] for j in range(3)]
            n = [n[0] + u[1] * v[2] - u[2] * v[1], n[1] + u[2] * v[0] - u[0] * v[2], n[2] + u[0] * v[1] - u[1] * v[0]]
        return math.sqrt(sum(x * x for x in n)) / 2
    namen = {m['i']: (k, m.get('dichte', 1.)) for k, m in K.mats.items()}
    jm, jt = {}, {}
    for b in K.teile:
        for idx, mi, uv in b.f:
            fl = inhalt([b.v[i] for i in idx])
            k, d = namen[mi]
            k = 'druck' if k.startswith('druck') else k
            jm[k] = [jm.get(k, [0, 0])[0] + fl, jm.get(k, [0, 0])[1] + fl * d * d]
            jt[b.name] = [jt.get(b.name, [0, 0])[0] + fl, jt.get(b.name, [0, 0])[1] + fl * d * d]
    ges = sum(v[1] for v in jm.values())
    print('Bilanz: %.0f m2 Fläche, gewichtet %.1f m2, bei 58 %% Füllung etwa %.0f Punkte je Meter' % (sum(v[0] for v in jm.values()), ges, math.sqrt(.58 * 2048 * 2048 / ges)))
    for t, d in ((jm, 'Material'), (jt, 'Teil')):
        print(' ', d + ':', ', '.join('%s %.1f/%.1f' % (k, v[0], v[1]) for k, v in sorted(t.items(), key=lambda e: -e[1][1])))


bilanz()
if os.environ.get('RAMPE_BILANZ'):
    sys.exit(0)
K.fertig(None)

# ====================================================================================================
# Zwei Sätze aus einem Backgang: Teile und Regeln aufteilen. Eigene Angaben (satz, gh, ah) fallen dabei heraus
# ====================================================================================================
pj = os.path.join(a[1], 'japan.json')
js = json.load(open(pj, encoding='utf-8'))
js['quellen'].append({'id': 'KosugiMaru', 'quelle': 'https://github.com/google/fonts/tree/main/apache/kosugimaru', 'lizenz': 'Apache License 2.0 (Schrift der Schilder, nur als Bild eingebacken)'})
netze = {b.name: K._netz(b) for b in K.teile}


def satz(name, wer, regeln, kacheln):
    teile = []
    for e in js['teile']:
        e = dict(e)
        nur, gh, ah = e.pop('satz', None), e.pop('gh', None), e.pop('ah', None)
        if nur not in (None, wer):
            continue
        if wer == 'haus' and gh is not None:
            e['gewicht'] = gh
        if wer == 'haus' and ah is not None:
            e['anteil'] = ah
        teile.append(e)
    json.dump({**js, 'name': name, 'regeln': regeln, 'kacheln': kacheln, 'teile': teile}, open(os.path.join(a[1], name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    schreibe_glb(os.path.join(a[1], name + '.glb'), [netze[e['name']] for e in teile])
    print('Satz %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(e['dreiecke'] for e in teile)))


satz('japan', 'block', K.regeln, {k2: js['kacheln'][k2] for k2 in ('wand', 'band', 'putz', 'dach')})
satz('japan_haus', 'haus', REGELN_HAUS, {'wand': js['kacheln']['wandh'], 'putz': js['kacheln']['putz'], 'dach': js['kacheln']['dachh']})
os.remove(BOGEN)
for b in K.teile:
    print('  %-16s %4d Dreiecke' % (b.name, len(netze[b.name]['idx']) // 3))

# ---------- Vorschau: alle Teile an einer Probewand, Dachaufbauten und Anbauten obenauf ----------
if len(a) > 2:
    reihen = [['eg_tuer', 'eg_laden_a', 'eg_laden_b', 'eg_laden_zu', 'eg_lokal', 'eg_automat', 'eg_wand', 'eg_fenster', 'eg_laden_c', 'eg_laden_d'],
              ['og_f_a', 'og_f_b', 'og_f_zu', 'og_f_ac', 'og_f_stange', 'og_f_futon', 'og_klein', 'og_bu_a', 'og_gang_a', 'og_gang_b'],
              ['og_bk_a', 'og_bk_b', 'og_bk_c', 'og_bk_a', 'og_bu_b', 'og_bu_c', 'og_h_balkon', 'og_f_a', 'og_gang_b', 'og_gang_a'],
              ['eg_stahl', 'eg_parken', 'eg_h_tuer', 'eg_h_terrasse', 'erker_treppe', 'erker_treppe', None, None, None, None]]
    K.vorschau(a[2], reihen=reihen, wand=(.62, .56, .46), akzent=(.05, .04, .035), feld=BW)
    sc, cam = K.sc, K.sc.camera
    vm = bpy.data.materials['vorschau']
    tints = [m['tint'] for m in sorted(K.mats.values(), key=lambda m: m['i'])]
    lose = [t for t in K.teile if t.rolle in ('dach', 'anbau')]
    nd = na = 0
    for i, t in enumerate(lose):
        o = bpy.data.objects.new('l_' + t.name, t.ob.data.copy())
        me = o.data
        ca = me.color_attributes.new('maske', 'BYTE_COLOR', 'CORNER')
        for p in t.ob.data.polygons:
            tt = tints[p.material_index]
            for li in range(p.loop_start, p.loop_start + p.loop_total):
                ca.data[li].color = (1 if tt == 'wand' else 0, 1 if tt == 'akzent' else 0, 0, 1)
        me.materials.clear()
        me.materials.append(vm)
        for p in me.polygons:
            p.material_index = 0
        o.location = (4 + nd * 3.4, -9.5, .3) if t.rolle == 'dach' else (5 + na * 2.2, -5.5, 0)
        nd, na = nd + (t.rolle == 'dach'), na + (t.rolle == 'anbau')
        sc.collection.objects.link(o)

    def bild(pfad, ort, ziel, brennweite=24):
        cam.location, cam.data.lens = ort, brennweite
        d = [ziel[i] - ort[i] for i in range(3)]
        cam.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi / 2)
        sc.render.filepath = pfad
        bpy.ops.render.render(write_still=True)
    stamm = a[2][:-4]
    bild(stamm + '-eg1.png', (4.5, -6.5, 1.6), (5.2, 0, 1.7))
    bild(stamm + '-eg2.png', (16, -6.5, 1.6), (16.4, 0, 1.7))
    bild(stamm + '-og1.png', (5, -7, 4.6), (5.4, 0, 4.6))
    bild(stamm + '-og2.png', (16, -7, 4.6), (16.2, 0, 4.6))
    bild(stamm + '-bk.png', (6, -8, 7.2), (6.6, 0, 7.4))
    bild(stamm + '-og3.png', (16.5, -7, 7.4), (16.2, 0, 7.4))
    bild(stamm + '-haus.png', (7.5, -8, 9.6), (5.4, 0, 9.9))
    bild(stamm + '-lose.png', (11.5, -21, 3.2), (11.5, -7, 1.4), 28)
    bild(stamm + '-eg3.png', (23.5, -6.5, 1.6), (23.5, 0, 1.8))
    bild(stamm + '-gang.png', (22, -7.5, 1.7), (23.8, 0, 6.2))
    bild(stamm + '-treppe.png', (11, -9, 1.7), (13.8, 0, 10.2))
