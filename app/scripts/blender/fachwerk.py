# Bausatz Fachwerk: Altstädte in Deutschland, im Elsass und in Nordfrankreich. Das Balkenwerk liegt als echtes Relief zwei bis drei
# Zentimeter vor dem Putz: jedes Feld der Obergeschosse ist ein Rahmenteil (rahmen=1) mit Schwelle, Rähm, Pfosten, Riegeln und Streben,
# die Wand dahinter bleibt stehen und ist das Gefach in der Hausfarbe. Das Holz trägt die Akzentfarbe (Eichenbraun, Ochsenblut, Grau).
# Ein Backlauf, fünf Spielarten (je eine JSON, alle nutzen fachwerk.glb und dieselben Bilder):
#   fachwerk           Franken, Schwaben: ockerne und weiße Gefache, braunes Holz, Andreaskreuze unter den Fenstern, grüne oder türkise Läden, Biberschwanz; Rothenburg, Miltenberg, Dinkelsbühl
#   fachwerk_hessen    Hessen, Mittelrhein: weiße Gefache, dunkles oder ochsenblutrotes Holz, der "Wilde Mann" (Pfosten mit geschweiften Fuß- und Kopfstreben), Zwillingsfenster ohne Läden, Ziegel und Schiefer gemischt; Marburg, Alsfeld, Limburg, Bacharach
#   fachwerk_trauf     Traufe zur Straße, dichtes Ständerwerk mit geschnitzten Schwellen, Hohlpfannen, Zwerchhäuser mit Kranbalken: Niedersachsen, Harz, Westfalen; Gefache verputzt oder aus Backstein, Holz braun, schwarz oder grau, Giebelspitze verbrettert; Celle, Quedlinburg, Goslar, Einbeck
#   fachwerk_schiefer  verschieferte Häuser (Altdeutsche Deckung: runde Steine in schräg steigenden Reihen) mit weißen Fensterrahmen und grünen Läden, schwarzes Fachwerk auf Weiß, Schieferdächer: Bergisches Land, Siegerland, Sauerland, Oberharz, Mosel, Eifel; Freudenberg, Monschau
#   fachwerk_elsass    kräftig gefärbte Gefache (Gelb, Blau, Rosa, Grün), geschweifte Kreuze und Rauten, Läden, Geranien: Elsass, Baden, Pfalz, Lothringen, Normandie und Champagne (Colmar, Straßburg, Troyes, Rouen)
# Mischen mit `mitteleuropa`: Fachwerk nur im Altstadtkern (dichte, kleinteilige Bebauung, Häuser bis 12 m Wandhöhe und unter etwa 220 m2 Grundfläche,
# nahe Fußgängerstraßen oder innerhalb der alten Stadtmauer); dort rund 70 % der Häuser Fachwerk, der Rest mitteleuropa. Außerhalb davon mitteleuropa, in Dörfern der
# Fachwerkgegenden etwa jedes fünfte Haus `fachwerk_trauf`. Näheres in wunsch.md des Bausatzes.
# Aufruf: blender -b --factory-startup -P fachwerk.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_PROBE=1: nur die rohen Teile rendern (ohne Backen), RAMPE_PROBE=2: nur Flächen und Dreiecke drucken, RAMPE_PROBE=3: nur die kachelbaren Bilder schreiben, RAMPE_NUR=name,name: nur diese Teile
import math, os, sys, json, random, tempfile
import numpy as np
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb

R_ = math.radians
a = argumente()
PROBE, NUR = os.environ.get('RAMPE_PROBE'), os.environ.get('RAMPE_NUR')
# Ladenschilder: nur Warengattungen und Gasthausarten, keine Namen. Zehn deutsche, neun für das Elsass (CAFÉ gilt für beide)
WORTE = ['BÄCKEREI', 'BÜCHER', 'BLUMEN', 'CAFÉ', 'KONDITOREI', 'SCHREIBWAREN', 'WEINSTUBE', 'ANTIQUITÄTEN', 'GASTHAUS', 'GESCHENKE',
         'CONFISERIE', 'SOUVENIRS', 'RESTAURANT', 'BOULANGERIE', 'LIBRAIRIE', 'FLEURS', 'WINSTUB', 'SALON DE THÉ']
SCHRIFT = os.path.join(tempfile.mkdtemp(prefix='fachwerk-schrift-'), 'schrift.png')


def schriftbogen():
    """Ein quadratisches Bild mit allen Wörtern untereinander, weiß auf schwarz (quadratisch, weil ein anderes Seitenverhältnis das Packen des Atlas verzerrt); jedes Wort steht in der Mitte eines Feldes von 5:1"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(WORTE)
    noto = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'NotoSansHebrew-Regular.woff2'))      # Noto Sans samt lateinischem Alphabet, liegt Blender bei
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(WORTE):
        c = bpy.data.curves.new('t', 'FONT'); c.body, c.font, c.size, c.space_character = w, noto, 1, 1.12; c.materials.append(m)
        o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [q[0] for q in o.bound_box], [q[1] for q in o.bound_box]
        f = min(4.5 / (max(xs) - min(xs)), .70 / (max(ys) - min(ys)))
        o.scale, o.location = (f, f, f), (-(min(xs) + max(xs)) / 2 * f, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * f, 0)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)):      # fetter durch versetzte Abzüge
            q = o.copy(); q.location = (o.location.x + dx * .022 * f, o.location.y + dy * .022 * f, 0); sc.collection.objects.link(q)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type, cam.data.ortho_scale, cam.location = 'ORTHO', n, (0, 0, 5)
    sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine, sc.cycles.samples = 'CYCLES', 16
    sc.render.resolution_x = sc.render.resolution_y = 2048
    sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath, sc.render.image_settings.file_format = SCHRIFT, 'PNG'
    bpy.ops.render.render(write_still=True)


# ---------- Auslagen und Geranien: kleine Kulissen (Werkzeug aus laeden.py), einmal gerendert und dann als Bild gebacken ----------
WARB, WARH = 1.46, 1.36                    # Bildfeld einer Auslage in Metern, Unterkante = Brett hinter dem Glas
WARENORT = os.path.join(os.path.dirname(os.path.abspath(a[0])), 'kit-fachwerk', 'waren')
DORF = os.path.join(os.path.dirname(os.path.abspath(a[0])), 'waren_dorf')      # gestellte Bilder aus mitteleuropa.py (1,30 x 1,86 m): Backstube, Bücherwand, Blumenladen, Gaststube, Weinregal
GELIEHEN = {'brot': 'brot', 'buch': 'buecher', 'blumen': 'blumen', 'gast': 'gast', 'wein': 'flaschen'}
GESTELLT = ('torten', 'cafe', 'papier', 'antik', 'geschenke', 'krug')


def rohr(b, pkt, r, farbe, zu=False, **kw):
    """Rundes Rohr durch die Punkte (Henkel, Bügel, Schleifen)"""
    c = bpy.data.curves.new('r', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 2; c.use_fill_caps = not zu
    s = c.splines.new('NURBS'); s.points.add(len(pkt) - 1)
    for p, (x, y, z) in zip(s.points, pkt):
        p.co = (x, -z, y, 1)
    s.use_cyclic_u = zu; s.use_endpoint_u = not zu; s.order_u = min(4, len(pkt)); s.resolution_u = 6; c.materials.append(b.mat(farbe, **kw))
    b.sc.collection.objects.link(bpy.data.objects.new('r', c))


def kulisse(b, art):
    z = random.Random(art + '1'); u, wahl = z.uniform, z.choice
    WEISS, GOLD_, EICHE, DUNKELB = (.76, .74, .69), (.58, .40, .11), (.36, .20, .09), (.12, .06, .03)
    teller = lambda x, y, zz, r, f=WEISS: b.walze(x, y, zz, r, .012, f, oben=1.12, rau=.25)

    def scheibe(x, y, zz, r, d, f, **kw):
        b.walze(x, y - d / 2, zz, r, d, f, dreh=(90, 0, 0), **kw)

    def torte(x, y, zz, r, h, f, rand, kirsch):
        b.walze(x, y, zz, .012, .10, WEISS); teller(x, y + .10, zz, r + .03)
        b.walze(x, y + .112, zz, r, h, f, rau=.8); b.walze(x, y + .112 + h * .45, zz, r * 1.004, h * .12, rand, rau=.8); b.walze(x, y + .112 + h, zz, r * .98, .012, rand, rau=.7)
        for k in range(10):
            w = R_(36 * k); b.kugel(x + r * .76 * math.cos(w), y + .135 + h, zz + r * .76 * math.sin(w), .020, .017, .020, WEISS, rau=.6); b.kugel(x + r * .76 * math.cos(w), y + .158 + h, zz + r * .76 * math.sin(w), .014, .014, .014, kirsch, rau=.25)

    def tasse(x, y, zz, s, f):
        teller(x, y, zz, .085 * s, f); b.walze(x, y + .012, zz, .036 * s, .062 * s, f, oben=1.45, rau=.2); b.walze(x, y + .066 * s, zz, .049 * s, .004, (.10, .045, .018), rau=.2)
        rohr(b, [(x + .045 * s, y + .060 * s, zz), (x + .085 * s, y + .062 * s, zz), (x + .078 * s, y + .030 * s, zz), (x + .040 * s, y + .026 * s, zz)], .007 * s, f, rau=.2)
    if art == 'torten':                    # Konditorei: Torten auf Ständern, Pralinen, Gläser mit Bonbons
        L.raum(b, (.62, .44, .38), (.62, .98), (.72, .70, .64))
        for x, r, h, f, rand, ki in ((-.52, .125, .105, (.80, .74, .64), (.52, .07, .09), (.50, .02, .03)), (-.17, .130, .085, (.13, .055, .028), (.74, .66, .52), (.42, .17, .05)), (.19, .125, .115, (.80, .50, .47), (.80, .76, .70), (.55, .04, .05)), (.54, .130, .090, (.72, .56, .20), (.80, .75, .60), (.16, .30, .06))):
            torte(x, .0, -.08, r, h, f, rand, ki)
        for i in range(3):                                     # Pralinen auf Stufen hinter den Torten
            for k in range(17):
                b.kugel(-.64 + k * .08, .30 + i * .07, -.30 - i * .07, .026, .022, .026, wahl([(.10, .04, .02), (.22, .10, .045), (.62, .50, .36), (.07, .03, .016)]), rau=.35)
            b.kasten(-.70, .24 + i * .07, -.35 - i * .07, .70, .28 + i * .07, -.26 - i * .07, WEISS)
        for i in range(7):                                     # Bonbongläser
            x, f = -.57 + i * .19, wahl([(.70, .10, .12), (.78, .50, .10), (.20, .45, .20), (.75, .72, .66), (.55, .20, .45), (.20, .35, .62)])
            for k in range(26):
                w, r = u(0, 6.28), u(0, .042); b.kugel(x + r * math.cos(w), .645 + u(0, .14), -.42 + r * math.sin(w), .015, .015, .015, f, rau=.3)
            b.walze(x, .80, -.42, .046, .03, (.60, .58, .54), rau=.3); b.kugel(x, .845, -.42, .018, .018, .018, (.60, .58, .54), rau=.3)
        for i in range(5):                                     # Gugelhupf und Baumkuchen
            x = -.52 + i * .26
            if i % 2:
                for k in range(7):
                    b.walze(x, .98 + k * .036, -.42, .066 - .004 * (k % 2), .034, (.50, .27, .10) if k % 2 else (.66, .42, .18), rau=.7)
            else:
                for k in range(12):
                    w = R_(30 * k); b.kugel(x + .062 * math.cos(w), 1.045, -.42 + .062 * math.sin(w), .036, .066, .036, (.44, .22, .075), rau=.75)
                b.walze(x, 1.09, -.42, .055, .016, (.80, .77, .72), oben=.8)
    elif art == 'cafe':                    # Café: Theke mit Kaffeemaschine und Kuchenglocke, Tafel, vorn große Tassen und Hörnchen
        L.raum(b, (.13, .21, .15), (.98,), EICHE)
        b.kasten(-.80, .0, -.52, .80, .50, -.30, DUNKELB, rau=.4); b.kasten(-.80, .50, -.56, .80, .535, -.26, (.42, .24, .11), rau=.35)
        for i in range(5):
            b.kasten(-.72 + i * .30, .07, -.30, -.72 + i * .30 + .24, .44, -.29, (.17, .085, .04), rau=.4)
        ST = (.50, .51, .52); b.kasten(-.60, .60, -.52, -.12, .84, -.34, ST, rau=.18, streu=0.); b.kasten(-.62, .535, -.54, -.10, .60, -.30, (.10, .10, .11), rau=.3); b.kasten(-.62, .84, -.54, -.10, .87, -.32, ST, rau=.18)
        for x in (-.48, -.24):
            b.walze(x, .665, -.31, .034, .045, ST, rau=.15); rohr(b, [(x, .68, -.29), (x, .672, -.20)], .012, (.05, .04, .04)); b.walze(x, .60, -.31, .022, .035, WEISS, oben=1.3, rau=.2)
        scheibe(-.36, .765, -.336, .028, .01, WEISS); b.kugel(-.62, .74, -.34, .012, .06, .012, ST)
        for i in range(9):
            b.walze(-.57 + i * .052, .87, -.42 + .03 * (i % 2), .023, .038, WEISS, oben=1.3, rau=.2)
        torte(.16, .535, -.40, .095, .075, (.60, .36, .13), (.78, .72, .60), (.35, .03, .05)); torte(.50, .535, -.40, .095, .06, (.13, .055, .028), (.72, .60, .40), WEISS)
        for i in range(8):
            x = -.60 + i * .17; b.walze(x, .98, -.43, .034, .055, wahl([WEISS, (.20, .33, .42), (.55, .16, .10), WEISS]), oben=1.35, rau=.2); b.walze(x, .972, -.43, .055, .010, WEISS)
        b.kasten(.10, 1.10, -.60, .66, 1.34, -.585, (.025, .03, .028), rau=.9); b.kasten(.07, 1.07, -.61, .69, 1.10, -.58, EICHE)
        for k in range(5):
            b.kasten(.15, 1.29 - k * .040, -.584, .15 + u(.20, .30), 1.302 - k * .040, -.582, (.72, .70, .66)); b.kasten(.54, 1.29 - k * .040, -.584, .61, 1.302 - k * .040, -.582, (.72, .70, .66))
        for x, s in ((-.46, 1.55), (.02, 1.7), (.48, 1.55)):
            tasse(x, .0, -.05, s, WEISS if x else (.62, .16, .10))
        for x in (-.22, .27):
            teller(x, 0, .0, .085)
            for q in (-.03, .035):
                rohr(b, [(x - .055, .028, .0 + q), (x - .03, .046, .02 + q), (x + .03, .046, .02 + q), (x + .055, .028, .0 + q)], .021, (.52, .26, .075), rau=.6)
    elif art == 'papier':                  # Schreibwaren: Hefte und Mappen im Regal, vorn Globus, Stiftebecher, Umschläge
        L.raum(b, (.46, .43, .35), (.52, .84, 1.16), (.58, .42, .24))
        BUNT_ = [(.52, .05, .05), (.05, .17, .40), (.06, .30, .16), (.72, .48, .06), (.42, .12, .36), (.70, .68, .62), (.10, .11, .13)]
        for y in (.52, .84, 1.16):
            x = -.70
            while x < .62:
                f = wahl(BUNT_)
                if u(0, 1) < .5:
                    for k in range(z.randint(4, 8)):
                        b.kasten(x, y + k * .018, -.52, x + .15, y + .016 + k * .018, -.32, f if k % 3 else (.76, .74, .68)); 
                    x += .165
                else:
                    for k in range(z.randint(3, 6)):
                        h = u(.20, .24); b.kasten(x, y, -.52, x + .032, y + h, -.34, f); b.kasten(x + .006, y + h * .62, -.34, x + .026, y + h * .84, -.338, (.78, .76, .70)); scheibe(x + .016, y + .05, -.339, .009, .004, (.50, .50, .50)); x += .034
                    x += .012
        b.walze(-.48, .0, -.10, .075, .02, DUNKELB); b.walze(-.48, .02, -.10, .010, .09, GOLD_); b.kugel(-.48, .235, -.10, .130, .130, .130, (.10, .26, .42), rau=.3)
        for w, y, r, s in ((-.6, .27, .052, 1.2), (.1, .30, .045, .9), (.45, .21, .040, 1.3), (-.25, .17, .036, 1.), (.75, .27, .030, 1.)):      # Erdteile
            q = math.sqrt(max(.130 ** 2 - (y - .235) ** 2, 0)); b.kugel(-.48 + q * math.sin(w), y, -.10 + q * math.cos(w), r * s * .8, r, .014, (.38, .36, .13), dreh=(0, math.degrees(w), 0))
        rohr(b, [(-.48 + .145 * math.sin(R_(t)), .235 + .145 * math.cos(R_(t)), -.10) for t in range(20, 201, 30)], .006, GOLD_)
        for x, f in ((-.20, (.12, .20, .32)), (.0, (.50, .12, .08)), (.54, (.62, .58, .48))):
            b.walze(x, 0, -.05, .042, .11, f, rau=.3)
            for k in range(11):
                w, r = u(0, 6.28), u(.0, .030); dx, dz_ = r * math.cos(w), r * math.sin(w); g = wahl(BUNT_[:5]); hh = u(.17, .23)
                rohr(b, [(x + dx, .06, -.05 + dz_), (x + dx * 2.1, hh, -.05 + dz_ * 1.6)], .0062, g); b.kugel(x + dx * 2.16, hh + .006, -.05 + dz_ * 1.64, .005, .011, .005, (.66, .48, .28))
        for i in range(3):
            b.kasten(.15 + i * .085, .02 + i * .008, -.10 - i * .05, .33 + i * .085, .15 + i * .008, -.095 - i * .05, (.78, .75, .66), dreh=(-14, 0, 0)); b.kasten(.285 + i * .085, .115 + i * .008, -.088 - i * .05, .312 + i * .085, .142 + i * .008, -.084 - i * .05, (.55, .08, .08), dreh=(-14, 0, 0))
    elif art == 'antik':                   # Antiquitäten: Standuhr, Bilder in Goldrahmen, Kommode, Vasen, Leuchter, Zinnkannen
        L.raum(b, (.20, .060, .045), (), DUNKELB)
        b.kasten(-.16, .0, -.60, .56, .52, -.30, (.23, .105, .045), rau=.35); b.kasten(-.19, .52, -.61, .59, .55, -.27, (.30, .14, .06), rau=.3)
        for i in range(3):
            b.kasten(-.13, .05 + i * .155, -.30, .53, .185 + i * .155, -.290, (.30, .145, .062), rau=.35)
            for x in (.02, .38):
                b.kugel(x, .118 + i * .155, -.285, .016, .016, .012, GOLD_, rau=.25)
        b.kasten(-.62, .0, -.56, -.32, 1.24, -.36, (.19, .080, .034), rau=.35); b.kasten(-.65, 1.24, -.58, -.29, 1.28, -.33, (.24, .11, .045)); b.kasten(-.65, .0, -.58, -.29, .10, -.33, (.24, .11, .045))      # Standuhr
        scheibe(-.47, 1.06, -.352, .118, .012, GOLD_, rau=.25); scheibe(-.47, 1.06, -.344, .100, .012, WEISS, rau=.4)
        for k in range(12):
            w = R_(30 * k); b.kasten(-.47 + .080 * math.sin(w) - .004, 1.06 + .080 * math.cos(w) - .008, -.338, -.47 + .080 * math.sin(w) + .004, 1.06 + .080 * math.cos(w) + .008, -.336, (.03, .03, .03))
        rohr(b, [(-.47, 1.06, -.332), (-.47, 1.118, -.332)], .005, (.02, .02, .02)); rohr(b, [(-.47, 1.06, -.332), (-.432, 1.035, -.332)], .006, (.02, .02, .02))
        b.kasten(-.56, .22, -.36, -.38, .86, -.354, (.035, .020, .014), rau=.15); b.walze(-.47, .42, -.346, .006, .40, GOLD_, rau=.2); scheibe(-.47, .40, -.34, .045, .012, GOLD_, rau=.2)
        for x0, y0, x1, y1, f1, f2 in ((-.16, .92, .24, 1.24, (.20, .24, .26), (.10, .12, .05)), (.32, .96, .64, 1.30, (.36, .28, .16), (.12, .055, .03))):      # Gemälde
            b.kasten(x0, y0, -.605, x1, y1, -.585, GOLD_, rau=.35); b.kasten(x0 + .035, y0 + .035, -.585, x1 - .035, y1 - .035, -.580, f1, streu=0.); b.vieleck([(x0 + .035, y0 + .035), (x1 - .035, y0 + .035), (x1 - .035, y0 + .10), (x0 + .22, y0 + .16), (x0 + .035, y0 + .09)], -.579, f2)
        for x, zz, s, f in ((-.04, -.42, 1.1, (.70, .70, .68)), (.46, -.42, .95, (.09, .20, .22))):      # bauchige Vasen auf der Kommode
            b.walze(x, .55, zz, .040 * s, .02, f, rau=.15); b.kugel(x, .55 + .115 * s, zz, .080 * s, .105 * s, .080 * s, f, rau=.12); b.walze(x, .55 + .195 * s, zz, .032 * s, .07 * s, f, oben=1.35, rau=.12)
            for k in range(9):
                w = R_(-80 + 20 * k); b.kugel(x + .079 * s * math.sin(w), .55 + .115 * s + .03 * math.sin(k * 2.1), zz + .079 * s * math.cos(w), .014, .020, .008, (.05, .12, .36) if f[0] > .5 else GOLD_)
        for x in (.13, .29):                                   # Leuchter mit Kerzen
            b.walze(x, .55, -.40, .045, .012, GOLD_, rau=.2); b.walze(x, .56, -.40, .009, .17, GOLD_, rau=.2); b.kugel(x, .63, -.40, .020, .016, .020, GOLD_, rau=.2); b.walze(x, .73, -.40, .026, .010, GOLD_, rau=.2); b.walze(x, .74, -.40, .012, .13, WEISS)
        for i in range(4):                                     # vorn Teller auf Ständern, Zinnkannen
            x = -.56 + i * .38
            if i % 2:
                b.walze(x, .0, -.06, .062, .16, (.36, .37, .38), oben=.74, rau=.3); b.kugel(x, .165, -.06, .047, .026, .047, (.36, .37, .38), rau=.3); b.kugel(x, .197, -.06, .012, .012, .012, (.36, .37, .38), rau=.3); rohr(b, [(x + .05, .14, -.06), (x + .115, .13, -.06), (x + .11, .05, -.06), (x + .058, .03, -.06)], .009, (.36, .37, .38), rau=.3)
            else:
                scheibe(x, .125, -.10, .118, .012, (.74, .74, .72), rau=.15); scheibe(x, .125, -.093, .104, .006, (.08, .17, .42), rau=.15); scheibe(x, .125, -.089, .078, .006, (.74, .74, .72), rau=.15); b.kugel(x, .13, -.086, .035, .028, .004, (.08, .17, .42))
    elif art == 'geschenke':               # Geschenke: Pakete mit Schleifen, Teddybär, Spieluhr, Kerzen
        L.raum(b, (.48, .52, .50), (.66, 1.04), (.66, .62, .54))
        PAP = [(.56, .045, .06), (.06, .20, .36), (.74, .71, .62), (.09, .30, .19), (.70, .46, .10), (.62, .36, .40)]

        def paket(x, y, zz, w, h, d, f, s):
            b.kasten(x - w / 2, y, zz - d, x + w / 2, y + h, zz, f, streu=.03, rau=.45); b.kasten(x - .014, y - .001, zz - d - .002, x + .014, y + h + .003, zz + .003, s, streu=0.); b.kasten(x - w / 2 - .003, y + h * .45, zz - d - .002, x + w / 2 + .003, y + h * .45 + .028, zz + .0025, s, streu=0.)
            for q in (-1, 1):
                b.kugel(x + q * .038, y + h + .026, zz - d / 2, .040, .022, .018, s, dreh=(0, 0, q * 24)); 
            b.kugel(x, y + h + .018, zz - d / 2, .015, .015, .015, s)
        for x, y, zz, w, h, d, i, s in ((-.55, 0, -.04, .22, .17, .18, 0, 2), (-.29, 0, -.10, .18, .27, .16, 1, 4), (.08, 0, -.02, .26, .13, .18, 3, 0), (.08, .13, -.05, .17, .11, .13, 2, 0), (.36, 0, -.12, .20, .22, .18, 4, 2), (.60, 0, -.05, .18, .15, .16, 5, 2), (-.55, .17, -.06, .15, .12, .13, 4, 0),
                                        (-.50, .66, -.38, .20, .16, .16, 3, 4), (-.26, .66, -.38, .16, .24, .14, 2, 0), (.52, .66, -.38, .22, .13, .16, 0, 4), (.52, .79, -.40, .14, .10, .11, 1, 2), (-.44, 1.04, -.38, .24, .15, .16, 5, 2), (.10, 1.04, -.38, .20, .19, .15, 1, 2), (.42, 1.04, -.38, .22, .12, .15, 2, 3)):
            paket(x, y, zz, w, h, d, PAP[i], PAP[s])
        BR = (.36, .19, .075); x, y, zz = .13, .66, -.38      # Teddybär
        b.kugel(x, y + .10, zz, .078, .095, .070, BR, rau=1., streu=0.); b.kugel(x, y + .225, zz, .062, .058, .056, BR, rau=1., streu=0.); b.kugel(x, y + .215, zz + .052, .026, .020, .018, (.58, .40, .22), rau=1.); b.kugel(x, y + .222, zz + .070, .008, .007, .006, (.02, .02, .02))
        for q in (-1, 1):
            b.kugel(x + q * .050, y + .275, zz, .022, .022, .014, BR, rau=1., streu=0.); b.kugel(x + q * .022, y + .242, zz + .050, .006, .006, .005, (.02, .02, .02)); b.kugel(x + q * .085, y + .125, zz + .02, .026, .055, .026, BR, dreh=(0, 0, q * 32), rau=1., streu=0.); b.kugel(x + q * .055, y + .035, zz + .06, .032, .032, .050, BR, rau=1., streu=0.); b.kugel(x + q * .055, y + .035, zz + .108, .020, .020, .005, (.58, .40, .22))
        for x in (-.02, .30):
            b.walze(x, .66, -.42, .030, .14, (.74, .70, .60)); b.kugel(x, .815, -.42, .007, .014, .007, (1., .72, .30), licht=4.)
    else:                                  # krug: Andenken: Bierkrüge, kleine Fachwerkhäuser, Schneekugeln, Ansichtskarten, Holzstorch
        L.raum(b, (.52, .47, .36), (.60, .98), (.42, .25, .12))
        for y, n, g in ((.60, 6, 1.), (.0, 4, 1.25)):
            for i in range(n):
                x, zz, f = (-.58 + i * .23, -.42, wahl([(.42, .45, .50), (.62, .58, .48), (.22, .28, .36)])) if n == 6 else (-.60 + i * .19, -.12, (.42, .45, .50) if i % 2 else (.60, .56, .46))
                b.walze(x, y, zz, .056 * g, .17 * g, f, oben=.88, rau=.3); b.walze(x, y + .17 * g, zz, .050 * g, .012, (.40, .41, .42), rau=.25); b.kugel(x, y + .185 * g, zz, .040 * g, .022 * g, .040 * g, (.40, .41, .42), rau=.25)
                for yy in (.035, .13):
                    b.walze(x, y + yy * g, zz, .0572 * g * (1 - yy * .7), .010, (.08, .15, .40))
                b.kugel(x, y + .085 * g, zz + .048 * g, .026 * g, .030 * g, .010, wahl([(.10, .18, .42), (.12, .28, .12), (.45, .10, .06)])); rohr(b, [(x + .045 * g, y + .145 * g, zz), (x + .105 * g, y + .14 * g, zz), (x + .10 * g, y + .05 * g, zz), (x + .050 * g, y + .035 * g, zz)], .010 * g, f, rau=.3)
        for i in range(4):                                     # Modellhäuser
            x, w, h = -.50 + i * .33, .19, .13; y, zz = .98, -.36
            b.kasten(x - w / 2, y, zz - .12, x + w / 2, y + h, zz, wahl([(.76, .72, .62), (.72, .55, .30), (.62, .36, .26)]), streu=0.); H = (.13, .055, .03)
            b.vieleck([(x - w / 2, y + h), (x + w / 2, y + h), (x, y + h + .13)], zz, (.76, .72, .62)); 
            for q in (-1, 1):
                rohr(b, [(x + q * (w / 2 + .012), y + h - .012, zz + .002), (x, y + h + .135, zz + .002)], .009, (.42, .12, .06)); rohr(b, [(x + q * w * .46, y + .005, zz + .004), (x + q * w * .16, y + h, zz + .004)], .005, H)
            for xx in (-.46, -.16, .16, .46):
                b.kasten(x + xx * w - .005, y, zz, x + xx * w + .005, y + h, zz + .004, H)
            for yy in (0, .5, 1.):
                b.kasten(x - w / 2, y + yy * h - .005, zz, x + w / 2, y + yy * h + .005, zz + .005, H)
            b.kasten(x - .024, y + .030, zz, x + .024, y + .10, zz + .003, (.10, .16, .20), rau=.1)
        for x in (.20, .38, .56):                              # Schneekugeln
            b.walze(x, .0, -.06, .058, .045, (.30, .12, .06), oben=.85, rau=.3); b.kugel(x, .098, -.06, .060, .060, .060, (.38, .52, .62), rau=.05, streu=0.); b.kugel(x, .080, -.018, .036, .022, .020, (.76, .78, .80)); b.kasten(x - .016, .085, -.012, x + .016, .115, -.002, (.60, .16, .08)); b.kugel(x - .018, .128, -.010, .014, .010, .005, (.85, .90, .92))
        for r in range(2):                                     # Kartenständer
            for i in range(5):
                x, y = .06 + i * .125, .24 + r * .16; b.kasten(x - .055, y, -.32, x + .055, y + .075, -.315, wahl([(.25, .42, .62), (.55, .62, .66), (.70, .50, .28)]), streu=.05); b.kasten(x - .055, y, -.314, x + .055, y + u(.02, .035), -.312, wahl([(.12, .26, .08), (.30, .32, .12), (.42, .18, .10)]))
        x, zz = -.62, -.30                                     # Holzstorch
        for q in (-.015, .02):
            b.walze(x + q, .26, zz, .005, .13, (.60, .13, .04))
        b.kugel(x, .42, zz, .075, .050, .045, (.78, .77, .73), streu=0.); b.kugel(x - .045, .415, zz + .02, .055, .035, .035, (.05, .05, .05)); rohr(b, [(x + .05, .44, zz), (x + .085, .50, zz), (x + .075, .555, zz)], .014, (.78, .77, .73)); b.kugel(x + .082, .565, zz, .024, .020, .020, (.78, .77, .73)); rohr(b, [(x + .10, .562, zz), (x + .19, .540, zz)], .007, (.62, .14, .04))


def warenbilder():
    os.makedirs(WARENORT, exist_ok=True)
    for art in GESTELLT:
        pf = os.path.join(WARENORT, art + '.png')
        if not os.path.exists(pf):
            b = L.Buehne(); kulisse(b, art); b.bild(pf, WARB, WARH, 420, tiefe=3.2, welt=.34, proben=96)
    for name, blueten in (('geranien', [((.62, .012, .014), 34, .020), ((.70, .035, .030), 26, .018)]), ('geranien_rosa', [((.72, .16, .30), 26, .020), ((.80, .72, .70), 16, .018), ((.60, .02, .05), 14, .018)])):
        pf = os.path.join(WARENORT, name + '.png')
        if not os.path.exists(pf):
            b = L.Buehne(); L.laubbild(b, blueten, [(.035, .115, .028), (.055, .165, .040), (.085, .20, .050)], n=1500, w=.5)
            b.licht(.3, 1.4, 1.2, .5, 14, (1, 1, 1), (0, .25, 0)); b.bild(pf, .5, .5, 1400, welt=.9)
    fehlt = [d for d in GELIEHEN.values() if not os.path.exists(os.path.join(DORF, d + '.png'))]
    assert not fehlt, 'Es fehlen gestellte Bilder in %s: %s (macht mitteleuropa.py)' % (DORF, ', '.join(fehlt))


import laeden as L
warenbilder()
schriftbogen()
K = Bausatz('fachwerk', a[0], a[1], flach=1536)
K.quellen['NotoSans'] = {'id': 'NotoSans', 'quelle': 'https://github.com/notofonts/hebrew', 'lizenz': 'SIL OFL 1.1 (liegt Blender bei; nur das gerenderte Schriftbild der Ladenschilder ist im Atlas, die Schrift selbst wird nicht ausgeliefert)'}
NEIG, UEBER, KT = 52, .30, .25             # Dachneigung, Dachüberstand, Tiefe der Vorkragung: Giebel, Zwerchhaus, Gaube und Balkenlage sind dafür gebaut
TAN, SIN, COS = math.tan(math.radians(NEIG)), math.sin(math.radians(NEIG)), math.cos(math.radians(NEIG))
GH, EH, BF = 2.75, 3.10, 2.0               # Geschosshöhe, Erdgeschosshöhe, Feldbreite, für die die Rahmenteile gebaut sind
ZB, ZS, ZS2, ZR, ZW = .022, .0265, .0305, .036, .043      # so weit stehen Pfosten, Streben, die obere von zwei gekreuzten Streben, Schwelle und Rähm und der weiße Fensterrahmen vor dem Putz: fast bündig, wie bei alten Häusern, aber nie zwei gleich weit, sonst flimmern sie
SW, RH, PE = .20, .17, .10                 # Höhe der Schwelle, des Rähms, halbe Breite des Pfostens am Feldrand


# ---------- Eigene Texturen (gerechnet bzw. zugeschnitten), abgelegt wie die Sätze der Sammlung ----------
EIGEN = tempfile.mkdtemp(prefix='fachwerk-')
HERKUNFT = {'biberschwanz': 'red_plaster_weathered', 'backstein': 'Bricks101', 'schuppenschiefer': None, 'hohlpfanne': None, 'kalkputz': None}      # eigener Satz: Foto, aus dem Korn und Farbe stammen (für die Quellenangabe), None = ganz gerechnet
_tex0 = K._tex


def _tex(tex, karte):
    if tex in HERKUNFT:
        if HERKUNFT[tex]:
            _tex0(HERKUNFT[tex], 'color')
        p = os.path.join(EIGEN, tex, karte + '.png')
        return p if os.path.exists(p) else None
    return _tex0(tex, karte)


K._tex = _tex


def ablegen(tex, **karten):
    os.makedirs(os.path.join(EIGEN, tex), exist_ok=True)
    for karte, b in karten.items():
        b = np.asarray(b, np.float32)
        schreibe(os.path.join(EIGEN, tex, karte + '.png'), b if b.ndim == 3 else np.repeat(b[:, :, None], 3, 2))


def weich(b, r):
    """Weichzeichnen auf einer Kachel: läuft über den Rand herum"""
    n = b.shape[0]
    fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing='ij')
    return np.real(np.fft.ifft2(np.fft.fft2(b) * np.exp(-2 * (np.pi * r) ** 2 * (fx * fx + fy * fy))))


def biberschwanz(n=1024, breite=2.7, spalten=15, reihen=18):
    """Biberschwanzdeckung: flache Ziegel mit rundem Schwanz, jede Reihe um einen halben Ziegel versetzt. Die Form ist gerechnet, Korn und Schmutz stammen aus einem Foto"""
    z, m = np.random.default_rng(11), breite / n
    zahl, bw, bh = reihen * spalten, breite / spalten, breite / reihen
    wolken = lambda r: (lambda b: b / b.std())(weich(z.standard_normal((n, n)), r))
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float64)
    x, y = (xs + .5) * m, (ys + .5) * m
    ver, vx, dreh, heb, kipp = [z.uniform(-g, g, (reihen, spalten)) for g in (.004, .003, .02, .0024, .04)]
    h, wahl = np.full((n, n), -1.), np.zeros((n, n), int)
    for d in (0, 1):                       # erst die Reihe, in der der Punkt liegt; wo deren Schwanz schon zu Ende ist, sieht man die Reihe darunter
        r = np.floor(y / bh).astype(int) - d
        rr = r % reihen
        xo = x / bw - .5 * (rr % 2)
        s = np.floor(xo).astype(int)
        ss = s % spalten
        u = (xo - s - .5) * bw - vx[rr, ss]
        v = y - r * bh - ver[rr, ss] - dreh[rr, ss] * u
        unten = .042 * (u / (bw / 2)) ** 2
        da = (v >= unten) & (wahl == 0)
        hoch = .018 * (1 - v / (bh * 2.1)) + heb[rr, ss] + kipp[rr, ss] * u - 1.1 * u * u
        hh = hoch * (.72 + .28 * np.clip((v - unten) / .006, 0, 1) ** .5) - .012 * (1 - np.clip((bw / 2 - .0012 - np.abs(u)) / .003, 0, 1))
        h, wahl = np.where(da, hh, h), np.where(da, 1 + rr * spalten + ss, wahl)
    h = weich(h, .7)
    # Jeder Ziegel aus einem anderen Brand: wenige fast schwarz, die meisten rotbraun, einige hell nachgesteckt
    p = np.interp(z.random(zahl), [0, .10, .55, .92, 1], [0, 1, 2, 3, 4])
    st = np.array([[.125, .058, .040], [.200, .078, .047], [.262, .098, .056], [.315, .124, .068], [.36, .165, .095]])
    i0 = np.minimum(p.astype(int), 3)
    w = (p - i0)[:, None]
    c = ((st[i0] * (1 - w) + st[i0 + 1] * w) * z.uniform(.88, 1.12, (zahl, 1)))[wahl - 1]
    ph = von_srgb(lade(_tex0('red_plaster_weathered', 'color'), n)[:, :, :3]).mean(2)
    korn = np.clip(ph / np.maximum(weich(ph, 40), .02), .5, 1.6)
    c = c * korn[:, :, None]
    offen = np.clip(1 - np.clip((weich(h, 5) - h) / .010, 0, 1) * .8, 0, 1) * np.clip(1 - np.clip((weich(h, 14) - h) / .016, 0, 1) * .4, 0, 1)
    russ = np.clip(wolken(34) * .45 + wolken(7) * .3 + .2, 0, 1)
    c = c * (1 - .30 * russ)[:, :, None]
    flechte = np.clip((wolken(1.6) + .8 * wolken(4) + .35 * wolken(22) - 1.9) / 1.1, 0, 1) * .34
    c = c * (1 - flechte)[:, :, None] + flechte[:, :, None] * np.array([.27, .25, .19])
    moos = np.clip((1 - offen) * 1.5 - .45, 0, 1) * np.clip(wolken(16) * .8, 0, 1) * .6
    c = c * (1 - moos)[:, :, None] + moos[:, :, None] * np.array([.055, .062, .028])
    c = c * (.36 + .64 * offen)[:, :, None]
    hp = h + (korn - 1) * .0010
    gx, gy = (np.roll(hp, -1, 1) - np.roll(hp, 1, 1)) / (2 * m), (np.roll(hp, -1, 0) - np.roll(hp, 1, 0)) / (2 * m)
    nn = np.stack([-gx, -gy, np.ones_like(gx)], 2)
    nn /= np.linalg.norm(nn, axis=2, keepdims=True)
    ablegen('biberschwanz', color=nach_srgb(c), normal=nn * .5 + .5, ao=offen, rough=np.clip(.84 + .08 * russ + .05 * flechte - .06 * (korn - 1), 0, 1), disp=(h - h.min()) / (h.max() - h.min()))


def wolken(z, n, r):
    """Kachelbares Rauschen: Mittel 0, Streuung 1, r = Weichheit in Bildpunkten"""
    b = weich(z.standard_normal((n, n)), r)
    return (b - b.mean()) / b.std()


def ausrichten(h, m):
    """Normalenbild aus einer Höhenkarte (Meter), m = Meter je Bildpunkt"""
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * m), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * m)
    nn = np.stack([-gx, -gy, np.ones_like(gx)], 2)
    return nn / np.linalg.norm(nn, axis=2, keepdims=True) * .5 + .5


def schuppenschiefer(n=1024, breite=2.4, C=18, m=4, R=19, J=9):
    """Altdeutsche Schieferdeckung: die Reihen (Gebinde) steigen schräg an, jeder Stein deckt seinen rechten Nachbarn und läuft unten rechts in einem Bogen aus. Alle Steine sind von Hand
    zugehauen, also verschieden breit und verschieden hell. Alles gerechnet; damit die Kachel aufgeht, steigen die Reihen je Kachelbreite um m Reihen, und nach R Reihen ist jede um J Steine versetzt"""
    z, p = np.random.default_rng(23), breite / n
    h, w = breite / R, breite / (C - J * m / R)            # Höhe einer Reihe, sichtbare Breite eines Steins
    be, tan = J * w / R, m * h / breite
    N = 512
    zahl = lambda g: z.uniform(-g, g, (N, N))
    breit, ver, kipp, heb = zahl(.17 * w), zahl(.0045), zahl(.012), zahl(.0014)
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float64)
    x, y = (xs + .5) * p, (ys + .5) * p
    x, y = x + .0016 * wolken(z, n, 5) + .0007 * wolken(z, n, 1.6), y + .0013 * wolken(z, n, 5) + .0006 * wolken(z, n, 1.6)      # gehauene Kante
    t = y - tan * x

    def platz(r, s):                       # dieselbe Nummer für denselben Stein, auch wenn er über den Rand der Kachel ragt
        xc = (s + .5) * w + be * r
        yc = (r + .5) * h + tan * xc
        return np.floor((xc / breite % 1) * N + .31).astype(int) % N, np.floor((yc / breite % 1) * N + .31).astype(int) % N
    hoch, i1, i2, frei = np.zeros((n, n)), np.zeros((n, n), int), np.zeros((n, n), int), np.ones((n, n), bool)
    for d in (0, 1):
        r = np.floor(t / h) - d
        tl = t - r * h
        s0 = np.floor((x - be * r) / w)
        for ds in (-2, -1, 0, 1, 2):
            s = s0 + ds
            a, b = platz(r, s)
            v = tl - ver[a, b]
            q = np.clip(v / (.93 * h), 0, 1)
            rechts = (s + 1) * w + be * r + breit[a, b] - .66 * w * (1 - np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)))      # Rücken: unten rechts rund
            u = rechts - x
            da = frei & (v >= 0) & (u >= 0)
            hh = .0100 * (1 - v / (2.2 * h)) + .0040 * (1 - np.clip(u / w, 0, 1.5)) + heb[a, b] + kipp[a, b] * (u - w / 2) - .0022 * (1 - np.clip(np.minimum(v, u) / .0045, 0, 1))
            hoch, i1, i2, frei = np.where(da, hh, hoch), np.where(da, a, i1), np.where(da, b, i2), frei & ~da
    assert not frei.any(), 'Schiefer: Lücke in der Deckung'
    hoch = weich(hoch, .55)
    spalt = .00028 * wolken(z, n, 2.4) + .00040 * wolken(z, n, 9)      # Spaltfläche: flache Stufen
    offen = np.clip(1 - np.clip((weich(hoch, 4) - hoch) / .0050, 0, 1) * .85, 0, 1) * np.clip(1 - np.clip((weich(hoch, 11) - hoch) / .0085, 0, 1) * .45, 0, 1)
    ton = np.clip(np.exp(z.normal(0, .36, (N, N))), .42, 2.0)[i1, i2]
    warm = np.clip(z.normal(0, 1, (N, N)), -1.6, 1.6)[i1, i2]
    c = np.array([.136, .152, .177]) * ton[:, :, None] * np.stack([1 + .05 * warm, 1 + .012 * warm, 1 - .04 * warm], 2)
    c = c * (1 + .07 * wolken(z, n, 3) + .06 * wolken(z, n, 12))[:, :, None] * (.34 + .66 * offen)[:, :, None]
    kante = np.clip((hoch - weich(hoch, 2)) / .0016, 0, 1)[:, :, None]                      # abgestoßene Kanten sind heller
    c = c * (1 - .30 * kante) + .30 * kante * np.array([.30, .32, .34])
    flechte = (np.clip((wolken(z, n, 1.5) + .7 * wolken(z, n, 5) + .4 * wolken(z, n, 40) - 2.5), 0, 1) * .5)[:, :, None]
    c = c * (1 - flechte) + flechte * np.array([.30, .31, .27])
    rau = np.clip(.60 + .05 * np.clip(z.normal(0, 1, (N, N)), -2, 2)[i1, i2] + .02 * wolken(z, n, 3) + .15 * (1 - offen), 0, 1)
    ablegen('schuppenschiefer', color=nach_srgb(np.clip(c, 0, 1)), normal=ausrichten(hoch + spalt, p), ao=offen, rough=rau, disp=(hoch - hoch.min()) / (hoch.max() - hoch.min()))


def hohlpfanne(n=1024, breite=2.35, sp=10, reihen=7):
    """Hohlpfannen: jede Pfanne im Querschnitt ein liegendes S, links die Krempe, rechts die Mulde. Von unten gesehen laufen senkrechte Wellen über das Dach, quer dazu dunkle Reihen"""
    z, p = np.random.default_rng(31), breite / n
    bw, bh = breite / sp, breite / reihen
    ver, dreh, heb, seit = [z.uniform(-g, g, (reihen, sp)) for g in (.007, .035, .0035, .004)]
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float64)
    x, y = (xs + .5) * p, (ys + .5) * p
    h, wahl, frei, w_ = np.zeros((n, n)), np.zeros((n, n), int), np.ones((n, n), bool), np.zeros((n, n))
    for d in (0, 1):
        r = np.floor(y / bh).astype(int) - d
        rr = r % reihen
        s = np.floor(x / bw).astype(int)
        ss = s % sp
        u = (x - s * bw - seit[rr, ss] * np.clip(np.sin(np.pi * (x / bw % 1)), 0, 1)) / bw
        v = y - r * bh - ver[rr, ss] - dreh[rr, ss] * (u - .5) * bw
        welle = .031 * np.sin(2 * np.pi * u + .55 * np.sin(2 * np.pi * u)) + .010 * np.clip(1 - u / .06, 0, 1)      # Krempe (schmal und hoch) und Mulde (breit); links liegt der Rand der Krempe auf der Nachbarpfanne
        hh = welle + .026 * (1 - v / (bh * 1.25)) + heb[rr, ss] - .006 * (1 - np.clip(v / .006, 0, 1)) ** 2
        da = frei & (v >= 0)
        h, wahl, frei, w_ = np.where(da, hh, h), np.where(da, rr * sp + ss, wahl), frei & ~da, np.where(da, welle, w_)
    h = weich(h, .8)
    q = np.interp(z.random(reihen * sp), [0, .10, .5, .92, 1], [0, 1, 2, 3, 4])
    st = np.array([[.195, .078, .048], [.262, .097, .053], [.310, .112, .059], [.350, .130, .067], [.40, .160, .086]])
    i0 = np.minimum(q.astype(int), 3)
    g = (q - i0)[:, None]
    c = ((st[i0] * (1 - g) + st[i0 + 1] * g) * z.uniform(.90, 1.10, (reihen * sp, 1)))[wahl]
    offen = np.clip(1 - np.clip((weich(h, 5) - h) / .013, 0, 1) * .85, 0, 1) * np.clip(1 - np.clip((weich(h, 20) - h) / .034, 0, 1) * .5, 0, 1)
    russ = np.clip(wolken(z, n, 30) * .4 + wolken(z, n, 6) * .3 + .25, 0, 1)
    c = c * (1 + .07 * wolken(z, n, .8) + .06 * wolken(z, n, 3))[:, :, None] * (1 - .34 * russ)[:, :, None]
    flechte = (np.clip((wolken(z, n, 1.7) + .8 * wolken(z, n, 4) + .35 * wolken(z, n, 22) - 1.9) / 1.1, 0, 1) * .34)[:, :, None]
    c = c * (1 - flechte) + flechte * np.array([.27, .25, .19])
    moos = (np.clip((1 - offen) * 1.5 - .45, 0, 1) * np.clip(wolken(z, n, 16) * .8, 0, 1) * .55)[:, :, None]
    c = c * (1 - moos) + moos * np.array([.055, .062, .028])
    c = c * ((.30 + .70 * offen) * (.80 + .20 * weich(w_, 2) / .031))[:, :, None]                          # in der Mulde bleibt der Schmutz liegen
    ablegen('hohlpfanne', color=nach_srgb(np.clip(c, 0, 1)), normal=ausrichten(h + .0004 * wolken(z, n, 1.2), p), ao=offen, rough=np.clip(.82 + .08 * russ, 0, 1), disp=(h - h.min()) / (h.max() - h.min()))


def kalkputz(n=1024, breite=2.4):
    """Glatt verriebener Kalkputz: das Gefach wölbt sich kaum merklich, die Kelle hat flache breite Züge hinterlassen, dazu feiner Sand. Fast farblos, die Hausfarbe kommt von der Seite"""
    z, p = np.random.default_rng(41), breite / n
    h = .00095 * wolken(z, n, 30) + .00016 * wolken(z, n, 10) + .000022 * wolken(z, n, 1.)
    hell = 1 + .012 * wolken(z, n, 45) + .010 * wolken(z, n, 12) + .010 * wolken(z, n, .8)
    warm = .003 * wolken(z, n, 60)
    c = .80 * np.stack([hell * (1 + warm), hell, hell * (1 - 1.6 * warm)], 2)
    ablegen('kalkputz', color=nach_srgb(np.clip(c, 0, 1)), normal=ausrichten(h, p), rough=np.clip(.93 + .02 * wolken(z, n, 6), 0, 1), disp=np.clip((h - h.min()) / .012, 0, 1))


def backstein(n=1024):
    """Backstein des Fotos mit beiger Kalkfuge: das Foto hat graue Fugen, die beim Aufhellen türkis wurden, und lauter gleiche orangerote Steine"""
    z = np.random.default_rng(47)
    lin = von_srgb(lade(_tex0('Bricks101', 'color'), n)[:, :, :3]).astype(np.float64)
    g = lin.mean(2)
    satt = (lin[:, :, 0] - lin[:, :, 2]) / np.maximum(lin.max(2), .01)                      # Steine sind satt, Fugen grau; dunkle Brandsteine erkennt man an der Helligkeit
    stein = np.clip(np.maximum((satt - .52) / .16, (.20 - g) / .05), 0, 1)
    stein = weich(stein, .8)
    fein = np.clip(g / np.maximum(weich(g, 14), .02), .55, 1.5)
    fleck = np.clip(np.exp(.22 * wolken(z, n, 26)), .6, 1.6)
    s = np.clip(g / .24, .22, 1.7)                                                          # hell und dunkel gebrannt, wie im Foto
    c1 = np.array([.330, .157, .098])[None, None] * (s ** 1.15 * fleck)[:, :, None]
    m_ = wolken(z, n, 22)[:, :, None]
    c1 = c1 * (1 + m_ * np.array([.02, -.01, -.03]))
    c2 = np.array([.46, .395, .315])[None, None] * (fein * (1 + .06 * wolken(z, n, 3)))[:, :, None]
    c = c1 * stein[:, :, None] + c2 * (1 - stein[:, :, None])
    ablegen('backstein', color=nach_srgb(np.clip(c, 0, 1)), normal=lade(_tex0('Bricks101', 'normal'), n, True)[:, :, :3])


biberschwanz()
schuppenschiefer()
hohlpfanne()
kalkputz()
backstein()


# ---------- Vorlagen: Stücke, die mehrere Teile gemeinsam haben ----------
# Ein Balkengerüst, ein Fenster oder ein Türblatt wird einmal gebacken und von vielen Teilen benutzt. So reicht der Atlas für viele verschiedene Felder, und alles bekommt mehr Punkte je Meter
VORLAGEN = {}


def vorlage(name, **meta):
    VORLAGEN[name] = K.teil('v_' + name, 'anbau_vorlage', **meta)
    return VORLAGEN[name]


def leihe(b, name, dx=0., dy=0., dz=0., spiegel=False):
    """Das Teil b bekommt die Vorlage `name` dazu, um (dx, dy, dz) verschoben, auf Wunsch links und rechts vertauscht"""
    b.leihen = getattr(b, 'leihen', []) + [(name, dx, dy, dz, spiegel)]


_grenzen0 = rampe.Bau.grenzen


def _grenzen(b):
    lo, hi = _grenzen0(b) if b.v else (np.full(3, 1e9), np.full(3, -1e9))
    for name, dx, dy, dz, sp in getattr(b, 'leihen', ()):
        l, h = _grenzen0(VORLAGEN[name])
        if sp:
            l, h = np.array([-h[0], l[1], l[2]]), np.array([-l[0], h[1], h[2]])
        lo, hi = np.minimum(lo, l + (dx, dy, dz)), np.maximum(hi, h + (dx, dy, dz))
    return lo, hi


rampe.Bau.grenzen = _grenzen
_objekt0 = K._objekt


def _objekt(b, versatz):
    """Wie in der Rampe, dazu merkt sich jeder Punkt seinen Ort im Teil. Bilder, Schriften und Muster hängen daran und bleiben auch in einer geliehenen Vorlage an ihrem Platz"""
    ob = _objekt0(b, versatz)
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)
    me.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
    return ob


K._objekt = _objekt


def zusatz(b, ort):
    """Kopien der geliehenen Vorlagen als Blender-Objekte am Platz des Teils"""
    from mathutils import Matrix
    aus = []
    for name, dx, dy, dz, sp in getattr(b, 'leihen', ()):
        me = VORLAGEN[name].ob.data.copy()
        me.transform(Matrix.Translation((dx, -dz, dy)) @ (Matrix.Scale(-1, 4, (1, 0, 0)) if sp else Matrix.Identity(4)))
        if sp:
            me.flip_normals()
        o = bpy.data.objects.new('leihe', me)
        o.location = (ort, 0, 0) if isinstance(ort, (int, float)) else ort
        K.sc.collection.objects.link(o)
        aus.append(o)
    return aus


def lokal(k):
    """x an der Wand entlang, y nach oben, z aus der Wand heraus, gemessen im Teil selbst"""
    if not hasattr(k, '_lokal'):
        at = k.n('ShaderNodeAttribute', attribute_name='lokal')
        s = k.n('ShaderNodeSeparateXYZ')
        k.setze(s.inputs[0], at.outputs['Vector'])
        k._lokal = (s.outputs[0], s.outputs[2], k.mal(s.outputs[1], -1.), at.outputs['Vector'])
    return k._lokal


# ---------- Materialien ----------
def balken(name, winkel, schnitz=False, tint='akzent', dichte=.85, faecher=0., farbe=None):
    """Altes behauenes Eichenholz mit Rissen, Faser in Richtung `winkel` (Grad gegen die Waagrechte). Farblos gebacken: die Holzfarbe ist die Akzentfarbe des Hauses.
    Das Bild wiederholt sich alle 2/3 Meter, drei Mal je Feld: so läuft die Maserung ohne Naht von Feld zu Feld. Rauheit .88 bis .97: altes Holz ist matt, mit den Werten des Fotos (.5) wurde es im Streiflicht silberweiß.
    schnitz: Schiffskehlen in der Schwelle (längliche Kerben alle 40 cm auf der Höhe y = 10 cm). faecher: Halbmesser einer geschnitzten Fächerrosette um den Punkt (0, SW)"""
    k = K._neu(name, tint, dichte)
    lx, ly, _, ort = lokal(k)

    def bild(karte, daten=False):
        m = k.n('ShaderNodeMapping')
        k.setze(m.inputs[0], ort)
        m.inputs['Scale'].default_value = (1.5, 1.5, 1.5)
        m.inputs['Rotation'].default_value = (0, math.radians(winkel - 90), 0)
        t = k.n('ShaderNodeTexImage', projection='BOX')
        t.projection_blend = .15
        t.image = bpy.data.images.load(K._tex('rough_wood', karte), check_existing=True)
        if daten:
            t.image.colorspace_settings.name = 'Non-Color'
        k.setze(t.inputs[0], m.outputs[0])
        return t.outputs[0]
    mi = K._mittel('rough_wood')
    c = k.farbmal(bild('color'), tuple(float(.86 / max(x, .02)) for x in mi))
    if farbe or PROBE:
        c = k.farbmal(c, farbe or (.115, .062, .036))
    r = k.spanne(k.grau(bild('rough', True)), .35, .75, .88, .96)
    hoehe = None
    if schnitz:
        u = k.math('SUBTRACT', k.math('FRACT', k.math('ADD', k.math('DIVIDE', lx, .4), 10.5)), .5)
        v = k.math('SUBTRACT', ly, .10)
        uu, vv = k.math('DIVIDE', u, .34), k.math('DIVIDE', v, .042)
        kerbe = k.spanne(k.math('SQRT', k.plus(k.mal(uu, uu), k.mal(vv, vv))), .7, 1.05, 1., 0., weich=True)
        c = k.farbmal(c, k.vek(*[k.spanne(kerbe, 0, 1, 1., .5)] * 3))
        hoehe = k.mal(kerbe, -.014)
    if faecher:
        v = k.math('SUBTRACT', ly, SW)
        rad = k.mal(k.math('SQRT', k.plus(k.mal(lx, lx), k.mal(v, v))), .36 / faecher)
        strahl = k.math('ABSOLUTE', k.math('SINE', k.mal(k.math('ARCTAN2', v, lx), 5.5)))            # elf Strahlen, dazwischen Kehlen
        rand_ = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', rad, .335)), .012, .022, 0., 1.)       # Ringnut vor dem glatten Rand
        innen = k.spanne(rad, .335, .345, 0., 1.)
        relief_ = k.math('MAXIMUM', k.math('MAXIMUM', innen, k.spanne(rad, .050, .060, 1., 0.)), k.mal(k.math('POWER', strahl, .6), rand_))
        c = k.farbmal(c, k.vek(*[k.spanne(relief_, .1, .9, .38, 1.)] * 3))
        hoehe = k.mal(relief_, .012)
    c, r, nrm = K._altern(k, c, r, .5, .10, .3, 0, (.10, .085, .07), .006, 0, None)
    if hoehe is not None:
        nrm = k.relief(hoehe, 1., 1., nrm)
    nrm = k.relief(k.grau(bild('disp', True)), .5, .012, nrm)
    k.fertig(c, r, nrm)
    return name


FERN = ''                                  # 'f': Holz für Giebel, Zwerchhaus und Gaube, die man nur von weitem sieht: weniger Platz im Atlas


def bmat(winkel):
    """Holz mit der Faser in Richtung des Balkens, auf 15 Grad gerundet"""
    w = round(((winkel + 90) % 180 - 90) / 15) * 15
    w = 90 if w == -90 else w
    name = {90: 'bs', 0: 'bw'}.get(w, 'b%+d' % w) + FERN
    if name not in K.mats:
        balken(name, w, dichte=.58 if FERN else .85)
    return name


bmat(90), bmat(0)
balken('bwk', 0, schnitz=True)
for w, name in ((90, 'gbs'), (0, 'gbw')):      # Holz der Gauben: die Akzentfarbe ist dort die Dachfarbe des Hauses, das Holz ist darum fest braun
    balken(name, w, tint=None, dichte=.6, farbe=(.085, .050, .031))
K.foto('putzw', 'kalkputz', 2.4, tint='wand', schmutz=.4, var=.04, streifen=.25, relief=1., kante=.004, dichte=.45)      # Putz in der Hausfarbe: Zwerchhaus, Gaube
K.foto('stein', 'sandstone_blocks_08', 3.0, hell=.48, farbe=(1., .92, .82), schmutz=.75, var=.12, streifen=.5, relief=.5, kante=.008, patina=.3, rau_fest=.86, dichte=.75)   # Sandstein: Gewände, Stufen, Bänke
K.foto('bruch', 'yellow_stone_wall', 1.7, farbe=(.80, .82, .92), schmutz=.4, var=.10, streifen=.3, moos=.25, relief=1.1, kante=.006, dichte=1.15)             # Bruchsteinsockel
LACK = lambda name, farbe, dichte=.9, hell=.6, tint=None, abrieb=.35, **kw: K.foto(name, 'PaintedWood009C', 1.1, hell=hell, tint=tint, farbe=farbe, var=.06, streifen=.25, relief=.35, kante=.003, abrieb=abrieb, abriebfarbe=(.30, .24, .16), rau_fest=.86, dichte=dichte, **{'schmutz': .45, **kw})
K.foto('tuerholz', 'weathered_planks', 1.6, farbe=(1.30, .98, .74), schmutz=.45, var=.08, streifen=.25, relief=.9, kante=.004, rau_fest=.86, dichte=1.25)  # schwere Bohlentüren
K.foto('luke', 'weathered_planks', 2.0, farbe=(1.15, .92, .72), schmutz=.5, var=.1, streifen=.3, relief=.8, kante=0, rau_fest=.88, dichte=.55)               # Tore, Ladeluken, Bretter im Giebel
LACK('tuergruen', (.058, .125, .080), 1.25)
LACK('tuertuerk', (.060, .205, .215), 1.25)
LACK('tuerrot', (.170, .050, .034), 1.25)
LACK('ladeng', (.068, .150, .090))                                                 # Klappläden: grün, türkis (Rothenburg), cremeweiß und braun (Colmar)
LACK('ladent', (.075, .300, .310))
LACK('ladenc', (.62, .66, .63), schmutz=.35)
LACK('ladenb', (.115, .054, .034))
LACK('ladenholz', None, .8, hell=.80, tint='akzent')                                # Ladenfront in der Holzfarbe des Hauses
LACK('rahmen', None, .8, hell=.93, abrieb=.06, schmutz=.22)                         # weiße Fensterrahmen, Bretter an Schieferhäusern
K.foto('klinker', 'Bricks085', 1.5, hoehe=.75, schmutz=.7, var=.1, streifen=.3, relief=1.2, kante=.004, dichte=.5)
K.farbton('zink', (.33, .36, .38), rau=.5, schmutz=.5, var=.16)
K.farbton('dunkel', (.03, .03, .035), rau=.8, schmutz=0, var=.05, dichte=.5)
K.farbton('gold', (.62, .42, .10), rau=.4, schmutz=.35, var=.1)
K.farbton('russ', (.045, .038, .034), rau=.95, schmutz=0, var=.2, dichte=.5)
K.farbton('ton', (.52, .25, .14), rau=.8, schmutz=.6, var=.12)
K.farbton('hellschiefer', (.330, .365, .405), rau=.7, schmutz=.35, var=.12, dichte=.7)      # hellere Steine der Zierfelder unter den Fenstern
K.eisen('eisen', rost=.25)



def deckung(name, tex, breite, achse, farbe=(1., 1., 1.), tint=None, dichte=1., rau=None):
    """Ziegel oder Schiefer eines kleinen Dachs. Das Bild liegt flach auf der Fläche: mit der Kastenprojektion der Rampe verschmierten schräge Dächer und die Reihen wurden zu hoch.
    achse: 'vorn' = das Dach fällt nach vorn (Gaube), 'seite' = nach links und rechts (Zwerchhaus, Mitte bei x = CZ), 'wange' = senkrechte Seitenwand, 'wand' = von vorn gesehen"""
    k = K._neu(name, tint, dichte)
    x, y, z, _ = lokal(k)
    if achse == 'vorn':
        u, v = x, k.math('DIVIDE', z, -math.cos(math.radians(26)))
    elif achse == 'wand':
        u, v = x, y
    elif achse == 'seite':
        u, v = z, k.math('DIVIDE', k.math('ABSOLUTE', k.math('SUBTRACT', x, CZ)), -COS)
    else:
        u, v = z, y
    uv = k.vek(k.plus(k.math('DIVIDE', u, breite), 10.), k.plus(k.math('DIVIDE', v, breite), 10.), 0.)

    def bild(karte, daten=True):
        t = k.n('ShaderNodeTexImage')
        t.image = bpy.data.images.load(K._tex(tex, karte), check_existing=True)
        if daten:
            t.image.colorspace_settings.name = 'Non-Color'
        k.setze(t.inputs[0], uv)
        return t.outputs[0]
    c, r, nrm = K._altern(k, k.farbmal(bild('color', False), farbe), k.grau(bild('rough')) if rau is None else rau, .3, .06, .15, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, k.relief(k.grau(bild('disp')), 1., .045 if tex == 'hohlpfanne' else .012, nrm))


BZ, HWZ, HZ = 6.4, 1.35, 1.75              # Zwerchhaus: Länge eines Stücks, halbe Breite des Häuschens, Höhe seiner Wand über der Traufe
CZ, HG2 = BZ / 2, 1.35 * TAN
deckung('dachg', 'biberschwanz', 2.7, 'vorn', (.96, .94, .94), tint='akzent')          # Gaube: dieselben Ziegel wie das Hauptdach, die Farbe kommt vom Dach des Hauses
deckung('pfanneg', 'hohlpfanne', 2.35, 'vorn', tint='akzent')
deckung('schieferd', 'schuppenschiefer', 3.0, 'vorn')
deckung('schieferk', 'schuppenschiefer', 2.4, 'wange', dichte=.75)
deckung('schieferf', 'schuppenschiefer', 2.4, 'wand', dichte=.75)                    # von vorn gesehen: dunkler Kern der Zierrauten
deckung('pfannez', 'hohlpfanne', 2.35, 'seite', dichte=.95)
K.farbton('firstz', (.30, .108, .057), rau=.88, schmutz=.5, var=.16, dichte=.7)          # Firstziegel


def scheibe_mat(name, art, x0, y0, x1, y1, fluegel=1):
    """Fensterglas mit dunklem Zimmer dahinter. art: 'leer', 'raff' (Gardinen, zur Seite gerafft, oben ein Querbehang), 'store' (Scheibengardine vor der unteren Hälfte). fluegel: so viele Fenster nebeneinander"""
    if name in K.mats:
        return name
    k = K._neu(name, None, .34 if art == 'leer' else .60)
    x, y, _, _ = lokal(k)
    u = k.math('FRACT', k.math('MINIMUM', k.mal(k.math('DIVIDE', k.math('SUBTRACT', x, x0), x1 - x0), float(fluegel)), fluegel - .0001))
    v = k.math('DIVIDE', k.math('SUBTRACT', y, y0), y1 - y0)
    d = k.math('ABSOLUTE', k.mal(k.math('SUBTRACT', u, .5), 2.))                    # 0 = Mitte des Fensters, 1 = Rand
    zimmer = k.mix(k.spanne(v, .1, 1.), (.030, .036, .042), (.060, .072, .086))
    if art == 'leer':
        k.fertig(zimmer, .06, None, glas=1.)
        return name
    falten = k.spanne(k.math('SINE', k.plus(k.mal(d, 34.), k.mal(k.rauschen(4, 2, sx=1, sy=.2, versatz=6.6), 9.))), -1, 1, .58, 1.)
    if art == 'raff':
        offen = k.math('MINIMUM', k.spanne(v, .36, .98, .80, .30, weich=True), k.spanne(v, .0, .36, .68, .80, weich=True))      # am Band auf Brusthöhe am weitesten offen, oben und unten fällt der Stoff wieder nach innen
        da = k.math('MAXIMUM', k.spanne(d, offen, k.plus(offen, .05), 0, 1), k.spanne(v, .87, .89, 0, 1))
        stoff = k.farbmal((.70, .68, .63), k.vek(falten, falten, falten))
    else:
        saum_ = k.plus(.52, k.mal(k.math('SINE', k.mal(u, 44.)), .008))
        da = k.spanne(v, saum_, k.plus(saum_, .01), 1, 0)
        stoff = k.farbmal(k.mix(k.spanne(v, .40, .42), (.64, .63, .59), (.76, .75, .71)), k.vek(falten, falten, falten))
    k.fertig(k.mix(da, zimmer, stoff), .10, None, glas=k.spanne(da, 0, 1, 1., .35))
    return name


scheibe_mat('glas', 'leer', 0., 0., 1., 1.)


def schild(wort, y0, grund, schrift, b0=1.24, h0=.248):
    """Gemaltes Schild mit einem Wort: b0 x h0 Meter um die Mitte des Teils, Unterkante y0"""
    k, n = K._neu('schild_' + wort.lower(), None, 1.65), len(WORTE)
    lx, ly, _, _ = lokal(k)
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    t.image = bpy.data.images.load(SCHRIFT, check_existing=True)
    v = k.math('DIVIDE', k.math('SUBTRACT', ly, y0), h0)
    k.setze(t.inputs[0], k.vek(k.plus(k.mal(k.math('DIVIDE', lx, b0), 5 / n), .5), k.math('DIVIDE', k.plus(v, WORTE.index(wort)), n), 0.))
    m = k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .02, .05), k.spanne(v, .98, .95)))
    c, r, nrm = K._altern(k, k.mix(m, grund, schrift), .5, .3, .06, .12, 0, (.10, .085, .07), .003, 0, None)
    k.fertig(c, r, nrm)
    return 'schild_' + wort.lower()


def ware_mat(art):
    """Auslage: das gestellte Bild hinter Glas, das nur ein Drittel so stark spiegelt wie ein leeres Fenster"""
    k = K._neu('ware_' + art, None, 1.3)
    x, y, _, _ = lokal(k)
    t = k.n('ShaderNodeTexImage', extension='EXTEND')
    t.image = bpy.data.images.load(os.path.join(DORF, GELIEHEN[art] + '.png') if art in GELIEHEN else os.path.join(WARENORT, art + '.png'), check_existing=True)
    k.setze(t.inputs[0], k.vek(k.plus(k.math('DIVIDE', x, WARB), .5), k.math('DIVIDE', y, WARH if art in GESTELLT else 1.86 * WARB / 1.30), 0.))
    k.fertig(k.farbmal(t.outputs[0], (1.05, 1.05, 1.05)), .10, None, glas=.32)
    return 'ware_' + art


def laub_mat(name, bild_, blatt_):
    """Blätter und Blüten: Bild von echten kleinen Blättern, 50 cm breit, kachelbar"""
    k = K._neu(name, None, 1.9)
    m = k.n('ShaderNodeMapping')
    k.setze(m.inputs[0], lokal(k)[3])
    m.inputs['Scale'].default_value = (2., 2., 2.)
    t = k.n('ShaderNodeTexImage', projection='BOX')
    t.projection_blend = .25
    t.image = bpy.data.images.load(os.path.join(WARENORT, bild_ + '.png'), check_existing=True)
    k.setze(t.inputs[0], m.outputs[0])
    ritz = k.spanne(k.ritzen(.10), .2, .9, .45, 1.15)
    s = k.n('ShaderNodeSeparateColor'); k.setze(s.inputs[0], t.outputs[0])
    rot = k.spanne(k.math('SUBTRACT', s.outputs[0], s.outputs[1]), .08, .25)        # nur die Blüten: Geranienrot ist tief, nicht leuchtend
    k.fertig(k.farbmal(k.mix(rot, t.outputs[0], k.farbmal(t.outputs[0], blatt_)), k.vek(ritz, ritz, ritz)), .85, k.relief(k.grau(t.outputs[0]), .8, .012))


laub_mat('laub', 'geranien', (.62, .42, .44))
laub_mat('laubr', 'geranien_rosa', (.86, .72, .80))
for name, tief, hell_ in (('bluete', (.38, .006, .008), (.78, .050, .036)), ('blueteb', (.46, .060, .14), (.84, .36, .48))):
    k = K._neu(name, None, 1.6)
    k.fertig(k.mix(k.spanne(k.rauschen(75, 2, versatz=3.3), .36, .62), tief, hell_), .8, k.relief(k.rauschen(80, 2, versatz=1.5), 1., .010))


# ---------- Werkzeug fürs Balkenwerk ----------
# Regel für alle Teile: zwei Körper haben nie genau dieselbe Kante (sonst mittelt das Backen die Normalen über beide und die Fläche wird schwarz). Anstoßende Teile greifen 2 mm ineinander
def schnitt(poly, ebenen):
    """Schneidet ein Vieleck an Halbebenen (a, b, c) ab: es bleibt, wo a*x + b*y >= c"""
    for ea, eb, ec in ebenen:
        neu = []
        for i in range(len(poly)):
            p, q = poly[i], poly[(i + 1) % len(poly)]
            dp, dq = ea * p[0] + eb * p[1] - ec, ea * q[0] + eb * q[1] - ec
            if dp >= 0:
                neu.append(p)
            if (dp >= 0) != (dq >= 0) and abs(dp - dq) > 1e-12:
                t = dp / (dp - dq)
                neu.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        poly = neu
        if len(poly) < 3:
            return []
    return poly


def feld(x0, y0, x1, y1, g=.012):
    """Halbebenen eines Gefachs. Streben greifen g über Pfosten und Riegel: deren Kanten sind krumm, sonst blitzt in den Ecken der Putz durch"""
    return [(1, 0, x0 - g), (-1, 0, -x1 - g), (0, 1, y0 - g), (0, -1, -y1 - g)]


def gerade(p, q):
    """Die Gerade durch zwei Punkte als (a, b, c), auf Länge 1 gebracht"""
    ga, gb = q[1] - p[1], p[0] - q[0]
    l = math.hypot(ga, gb) or 1
    return (ga / l, gb / l, (ga * p[0] + gb * p[1]) / l)


def holz(b, poly, z, mat, ebenen=(), naht=(), z0=0.):
    """Ein Holz als Vieleck in der Wandebene (gegen den Uhrzeigersinn), an den Halbebenen abgeschnitten: Stirnfläche bei z und Flanken.
    Wo eine Kante auf einer Schnittebene oder Naht liegt, stößt das Holz an ein anderes und bekommt keine Flanke"""
    p = schnitt(list(poly), ebenen) if ebenen else list(poly)
    p = [q for i, q in enumerate(p) if math.dist(q, p[i - 1]) > 1e-5]
    n = len(p)
    if n < 3:
        return
    # Abwicklung: die Stirnfläche mit ihrer längsten Kante waagrecht, die Flanken nach außen geklappt. So ist jedes Holz ein Stück im Atlas statt vieler schmaler Streifen
    i0 = max(range(n), key=lambda i: math.dist(p[i], p[(i + 1) % n]))
    l0 = math.dist(p[i0], p[(i0 + 1) % n])
    ex, ey = (p[(i0 + 1) % n][0] - p[i0][0]) / l0, (p[(i0 + 1) % n][1] - p[i0][1]) / l0
    o, t = b._insel(), z - z0
    U = lambda x, y: (o + x * ex + y * ey, y * ex - x * ey)
    b.flaeche([(x, y, z) for x, y in p], mat, [U(*q) for q in p])
    for i in range(n):
        (xa, ya), (xb, yb) = p[i], p[(i + 1) % n]
        if any(abs(ea * xa + eb * ya - ec) < 2e-5 and abs(ea * xb + eb * yb - ec) < 2e-5 for ea, eb, ec in (*ebenen, *naht)):
            continue
        l = math.dist(p[i], p[(i + 1) % n])
        nx, ny = (yb - ya) / l * t, -(xb - xa) / l * t
        b.viereck((xa, ya, z0), (xb, yb, z0), (xb, yb, z), (xa, ya, z), mat, [U(xa + nx, ya + ny), U(xb + nx, yb + ny), U(xb, yb), U(xa, ya)])


def brett(b, x0, y0, x1, y1, z, mat, ohne='', z0=0.):
    """Rechteckiges Holz als ein Stück im Atlas. ohne: Flanken weglassen (l, r, u, o)"""
    s = {'l': (1, 0, x0), 'r': (1, 0, x1), 'u': (0, 1, y0), 'o': (0, 1, y1)}
    holz(b, eck(x0, y0, x1, y1), z, mat, naht=[s[c] for c in ohne], z0=z0)


def eck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def linie(p, q, w, ext=.4, w2=None):
    """Umriss eines Holzes von p nach q, am Anfang w und am Ende w2 breit"""
    l = math.dist(p, q)
    ex, ey = (q[0] - p[0]) / l, (q[1] - p[1]) / l
    a_, b_ = w / 2, (w if w2 is None else w2) / 2
    u, v = (p[0] - ex * ext, p[1] - ey * ext), (q[0] + ex * ext, q[1] + ey * ext)
    return [(u[0] + ey * a_, u[1] - ex * a_), (v[0] + ey * b_, v[1] - ex * b_), (v[0] - ey * b_, v[1] + ex * b_), (u[0] - ey * a_, u[1] + ex * a_)]


def winkel(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))


def strebe(b, p, q, eb, w=.13, z=ZS, ext=.4):
    """Gerade Strebe von p nach q, an den Rändern des Gefachs abgeschnitten"""
    holz(b, linie(p, q, w + krumm(.012), ext, w + krumm(.012)), z, bmat(winkel(p, q)), eb)


def kurve(b, p, q, bauch, eb, w=.12, z=ZS, n=9):
    """Geschweifte Strebe von p nach q, um `bauch` Meter nach links ausgebaucht: ein gewachsenes krummes Holz aus einem Stück"""
    l = math.dist(p, q)
    nx, ny = -(q[1] - p[1]) / l, (q[0] - p[0]) / l
    c = ((p[0] + q[0]) / 2 + nx * bauch * 2, (p[1] + q[1]) / 2 + ny * bauch * 2)
    links, rechts = [], []
    for i in range(n + 1):
        t = -.2 + 1.4 * i / n
        x, y = [(1 - t) ** 2 * p[k] + 2 * t * (1 - t) * c[k] + t * t * q[k] for k in (0, 1)]
        dx, dy = [2 * (1 - t) * (c[k] - p[k]) + 2 * t * (q[k] - c[k]) for k in (0, 1)]
        d = math.hypot(dx, dy)
        links.append((x - dy / d * w / 2, y + dx / d * w / 2))
        rechts.append((x + dy / d * w / 2, y - dx / d * w / 2))
    holz(b, rechts + links[::-1], z, bmat(winkel(p, q)), eb)


WURF = np.random.default_rng(5)


def krumm(g=.010):
    """Handbehauenes Holz ist nie ganz gerade: kleine Abweichung einer Kante in Metern"""
    return float(WURF.uniform(-g, g))


def pf(b, x0, x1, y0, y1, z=ZB, ohne='', fest=''):
    """Pfosten, leicht schief und ungleich breit. Oben und unten steckt er 2 cm hinter Schwelle und Rähm. ohne: Flanke am Feldrand weglassen (l, r); fest: diese Kante bleibt gerade, weil eine Öffnung daran stößt"""
    s = ohne + fest
    kl, kr = [0 if 'l' in s else krumm() for _ in (0, 1)], [0 if 'r' in s else krumm() for _ in (0, 1)]
    ya, yb = y0 - .02, y1 + .02
    naht = [(0, 1, ya), (0, 1, yb)] + ([(1, 0, x0)] if 'l' in ohne else []) + ([(1, 0, x1)] if 'r' in ohne else [])
    holz(b, [(x0 + kl[0], ya), (x1 + kr[0], ya), (x1 + kr[1], yb), (x0 + kl[1], yb)], z + (0 if ohne else krumm(.0007)), bmat(90), naht=naht)


def rg(b, x0, x1, y0, y1, z=ZB, ohne='lro', mat=None, fest=''):
    """Riegel zwischen zwei Pfosten; er steckt 2 cm hinter ihnen und liegt 4 mm tiefer. Die Oberseite sieht von der Straße niemand: sie fehlt, wenn man sie nicht verlangt"""
    ku, ko = [0 if 'u' in fest else krumm(.008) for _ in (0, 1)], [0 if 'o' in fest else krumm(.008) for _ in (0, 1)]
    xa, xb = x0 - .02, x1 + .02
    p = [(xa, y0 + ku[0]), (xb, y0 + ku[1]), (xb, y1 + ko[1]), (xa, y1 + ko[0])]
    holz(b, p, z - .004, mat or bmat(0), naht=[(1, 0, xa), (1, 0, xb)] + ([gerade(p[2], p[3])] if 'o' in ohne else []) + ([gerade(p[0], p[1])] if 'u' in ohne else []))


def lang(b, x0, x1, y0, y1, z=ZR, ohne='lro', mat=None, runter=False):
    """Schwelle oder Rähm über die ganze Feldbreite: an den Enden gerade, damit Feld an Feld passt, dazwischen eine Spur durchhängend (die freie Kante, bei der Schwelle oben, beim Rähm unten)"""
    m, d = (x0 + x1) / 2 + krumm(.2), .001 + abs(krumm(.009))
    p = [(x0, y0), (m, y0 - d), (x1, y0), (x1, y1), (x0, y1)] if runter else [(x0, y0), (x1, y0), (x1, y1), (m, y1 + d), (x0, y1)]
    oben = [(0, 1, y1)] if runter else [gerade((x1, y1), (m, y1 + d)), gerade((m, y1 + d), (x0, y1))]
    holz(b, p, z, mat or bmat(0), naht=[(1, 0, x0), (1, 0, x1)] + (oben if 'o' in ohne else []) + ([(0, 1, y0)] if 'u' in ohne else []))


def fase(b, s, x, y0, y1, z, mat):
    """Schräge Flanke am Feldrand, von der Stirnfläche auf die Wand hinaus. An der Hausecke trifft sie genau auf die Stirnfläche der anderen Wand und schließt die Ecke; zwischen zwei Feldern liegt sie unsichtbar hinter dem Nachbarholz"""
    p = [(s * x, y0, z), (s * (x + z), y0, 0), (s * (x + z), y1, 0), (s * x, y1, z)]
    b.flaeche(p if s > 0 else [p[1], p[0], p[3], p[2]], mat)


def fasen(b, s, x, y0, H):
    """Die drei Flanken eines Feldrands: Schwelle, Pfosten, Rähm"""
    fase(b, s, x, y0, y0 + SW, ZR, 'bw')
    fase(b, s, x, y0 + SW, H - RH, ZB, bmat(90))
    fase(b, s, x, H - RH, H, ZR, bmat(0))


def nflaeche(b, pkt, mat, n):
    """Fläche, deren Vorderseite in Richtung n zeigen soll: die Reihenfolge der Punkte wird danach gerichtet"""
    p = np.array(pkt, float)
    nn = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
    b.flaeche(pkt if float(np.dot(nn, n)) > 0 else pkt[::-1], mat)


def laden(b, x0, x1, y0, y1, mat, z0=ZB + .008):
    """Ein Flügel eines offenen Brettladens: man sieht die Innenseite mit den beiden Querleisten"""
    brett(b, x0, y0, x1, y1, z0 + .028, mat, 'o', z0)
    for y in (y0 + .16, y1 - .23):
        brett(b, x0 + .025, y, x1 - .025, y + .075, z0 + .042, mat, 'lruo', z0 + .028)


def blumen(b, x0, x1, y, z):
    """Blumenkasten mit Geranien: Holzkasten auf zwei eisernen Haltern, darin ein geschlossenes Blattpolster, das vorn in ungleichen Ranken über den Kasten hängt. Blätter und Blüten kommen aus dem Bild,
    die größeren Blütenbälle sitzen halb im Laub und geben den Umriss"""
    zz, B, KH, KZ = random.Random(int(x1 * 1000) + int(y * 100) + (7 if b.name.endswith('r') else 0)), x1 - x0, .15, .17
    laub, bl = ('laubr', ('blueteb', 'blueteb', 'bluete')) if b.name.endswith('r') else ('laub', ('bluete',))
    b.quader(x0, y, z - .02, x1, y + KH, z + KZ, 'bw', ohne='ho')
    for x in (x0 + .12, x1 - .12):
        b.quader(x - .012, y - .012, z - .02, x + .012, y + .002, z + KZ + .012, 'eisen', ohne='ho')
        b.stab((x, y - .15, z + .004), (x, y - .006, z + KZ - .03), .014, 'eisen')
    n, haengt = 18, [zz.uniform(.03, .06)]
    while len(haengt) <= n:                # ungleich breite, rund auslaufende Büschel statt eines Zackenrands
        br, ti = zz.choice((2, 3, 3, 4)), zz.choice((.045, .08, .11, .15))
        haengt += [.030 + ti * math.sin(math.pi * (q + 1) / br) ** .7 if q + 1 < br else zz.uniform(.025, .055) for q in range(br)]
    haengt = haengt[:n + 1]
    reihen, w0 = [], [zz.uniform(-1, 1) for _ in range(60)]
    for i in range(n + 1):
        rund = 1 - .45 * (abs(2 * i / n - 1)) ** 4
        x = x0 - .02 + (B + .04) * i / n
        h = [w0[(i * 5 + j) % 60] for j in range(5)]
        # Schnitt von vorn unten (Rankenspitze) über die Kuppe nach hinten an die Wand
        p = [(y + KH - haengt[i], z + KZ + .035 + .010 * h[0]), (y + KH + .035 * rund, z + KZ + .055 * rund + .018 * h[1]), (y + KH + (.125 + .035 * h[2]) * rund, z + KZ - .010 + .020 * h[3]), (y + KH + (.185 + .040 * h[4]) * rund, z + .070), (y + KH + .10 * rund, z + .002)]
        reihen.append([(x + .012 * h[(j + 2) % 5], py, pz) for j, (py, pz) in enumerate(p)])
    o, t = b._insel(), [0.]
    for (ya, za), (yb, zb) in zip([(q[1], q[2]) for q in reihen[n // 2]], [(q[1], q[2]) for q in reihen[n // 2]][1:]):
        t.append(t[-1] + math.hypot(yb - ya, zb - za))
    for i, (r, s) in enumerate(zip(reihen, reihen[1:])):
        for j in range(4):
            U = lambda q, e: (o + (B + .04) * (i + q) / n, t[j + e])
            b.flaeche([r[j], s[j], s[j + 1], r[j + 1]], laub, [U(0, 0), U(1, 0), U(1, 1), U(0, 1)])
        b.flaeche([(r[0][0], r[0][1], r[0][2]), (r[0][0], y + KH - .01, z + KZ + .002), (s[0][0], y + KH - .01, z + KZ + .002), (s[0][0], s[0][1], s[0][2])], laub)      # Rückseite der Ranken: von unten geschlossen
    b.flaeche([reihen[0][4], reihen[0][0], reihen[0][1], reihen[0][2], reihen[0][3]], laub)
    b.flaeche([reihen[-1][4], reihen[-1][3], reihen[-1][2], reihen[-1][1], reihen[-1][0]], laub)
    for i in range(17):                    # Blütenbälle
        q = (i + zz.uniform(.2, .8)) / 17 * n
        i0, f, w = int(q), q % 1, zz.choice((.35, 1.1, 1.5, 2.0, 2.4, 2.7))
        j0, g = int(w), w % 1
        P = [tuple(reihen[i0 + di][j0 + dj][c] for c in range(3)) for di in (0, 1) for dj in (0, 1)]
        p = [sum(P[2 * di + dj][c] * (f if di else 1 - f) * (g if dj else 1 - g) for di in (0, 1) for dj in (0, 1)) for c in range(3)]
        nn = np.cross(np.array(P[2]) - P[0], np.array(P[1]) - P[0]); nn = nn / np.linalg.norm(nn); nn = nn if nn[2] + .5 * nn[1] > 0 else -nn
        r = zz.uniform(.026, .042)
        ax = np.cross((0, 1, 0), nn); ax = ax / max(np.linalg.norm(ax), 1e-6); bx = np.cross(nn, ax)
        kreis = lambda rad, h, d: [tuple(np.array(p) + nn * h + rad * (math.cos(d + 1.0472 * e) * ax + math.sin(d + 1.0472 * e) * bx)) for e in range(6)]
        a_, m_ = kreis(r, -.006, 0), kreis(r * .72, r * .62, 0)
        mat = zz.choice(bl)
        for e in range(6):
            b.flaeche([a_[e], a_[(e + 1) % 6], m_[(e + 1) % 6], m_[e]], mat)
        b.flaeche(m_, mat)


def blendfenster(b, x0, y0, x1, y1, nx=2, ny=2, z=.012, rb=.05, art='leer'):
    """Fenster, das bündig auf der Wand sitzt (in Giebel und Zwerchhaus, wo keine Öffnung geschnitten wird)"""
    V = lambda xa, ya, xb, yb, zz, m: b.viereck((xa, ya, zz), (xb, ya, zz), (xb, yb, zz), (xa, yb, zz), m)
    V(x0, y0, x1, y1, z, 'glas' if art == 'leer' else scheibe_mat('gl_%s_%d_%d' % (b.name, round(x0 * 100), round(y0 * 100)), art, x0, y0, x1, y1))
    zr = z + .034                          # der weiße Rahmen steht vor dem Holz, nicht dahinter
    for xa, ya, xb, yb, weg in ((x0 - .025, y0 - .025, x0 + rb, y1 + .025, 'h'), (x1 - rb, y0 - .025, x1 + .025, y1 + .025, 'h'), (x0 + rb, y0 - .025, x1 - rb, y0 + rb, 'hlr'), (x0 + rb, y1 - rb, x1 - rb, y1 + .025, 'hlr')):
        b.quader(xa, ya, z, xb, yb, zr, 'rahmen', ohne=weg)
    for i in range(1, nx):
        x = x0 + (x1 - x0) * i / nx
        V(x - .026, y0 + rb, x + .026, y1 - rb, zr - .006, 'rahmen')
    for j in range(1, ny):
        y = y0 + (y1 - y0) * j / ny
        V(x0 + rb, y - .013, x1 - rb, y + .013, zr - .012, 'rahmen')


def rahmenfeld(b, H=GH, y0=0., fx=.42, pw=.13, fy0=1.10, fy1=2.20, sturz=True, schwelle='bwk', rb=.12, mitte=False, oben=False):
    """Grundgerüst eines Feldes: Schwelle, Rähm, halbe Pfosten am Rand, Pfosten neben dem Fenster (oder einer in der Mitte), Brust- und Sturzriegel"""
    X = BF / 2 + .004                      # an den Feldrändern stößt Holz an Holz: dort keine Flanken, dafür 4 mm Überlappung, sonst blitzt der Putz durch die Naht
    lang(b, -X, X, y0, y0 + SW, mat=schwelle)     # mit Unterseite: von unten sähe man sonst die helle Wand dahinter
    lang(b, -X, X, H - RH, H, runter=True)
    pf(b, -X, -X + PE, y0 + SW, H - RH, ohne='l')
    pf(b, X - PE, X, y0 + SW, H - RH, ohne='r')
    for s in (-1, 1):
        fasen(b, s, X, y0, H)
    if mitte:
        pf(b, -.09, .09, y0 + SW, H - RH)
        spannen = ((-X + PE, -.09), (.09, X - PE))
    else:
        pf(b, -fx - pw, -fx, y0 + SW, H - RH, fest='r')
        pf(b, fx, fx + pw, y0 + SW, H - RH, fest='l')
        spannen = ((-X + PE, -fx - pw), (-fx, fx), (fx + pw, X - PE))
    for xa, xb in spannen:
        if xb - xa < .16:                  # zwischen Zwillingsfenster und Feldrand bleibt nur ein schmaler Streifen Putz: ohne Riegel
            continue
        rg(b, xa, xb, fy0 - rb, fy0, ohne='lr' if oben else 'lro', fest='o' if xa == -fx else '')   # im Erdgeschoss liegt der Brustriegel unter Augenhöhe: dort mit Oberseite
        if sturz:
            rg(b, xa, xb, fy1, fy1 + rb, fest='u' if xa == -fx else '')


def fenster(b, L, nx=2, ny=3, t=.026, rb=.05, rt=.034, glas='glas', kaempfer=0., pfosten=0.):
    """Sprossenfenster mit weißem Rahmen: außen ein Futterrahmen, der auf den Balken liegt und vor ihnen steht, darin die Flügel. kaempfer: Höhe eines Querholzes über den unteren Flügeln (0 = keins),
    pfosten: Breite des Holzpfostens zwischen zwei Fenstern, der den Mittelstab ersetzt"""
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    x0, x1, y0, y1, z = min(xs), max(xs), min(ys), max(ys), -t
    zg = z - rt * .6
    b.zug([(.036, ZB - .006), (.036, ZW), (-.004, ZW), (-.004, z)], L, 'rahmen')      # Futterrahmen
    b.scheibe(L, zg, glas)
    b.zug([(0, z), (-rb, z), (-rb, zg)], L, 'rahmen')
    for i in range(1, nx):
        x = x0 + (x1 - x0) * i / nx
        if pfosten and abs(x - (x0 + x1) / 2) < .01:
            brett(b, x - pfosten / 2 - .040, y0 - .002, x + pfosten / 2 + .040, y1 + .002, z + .004, 'rahmen', 'uo', zg)      # Rahmen der beiden Fenster links und rechts des Pfostens
            continue
        b.quader(x - rb * .55, y0, zg, x + rb * .55, y1, z + .006, 'rahmen', ohne='hou')
    if kaempfer:
        b.quader(x0, kaempfer - .032, zg, x1, kaempfer + .032, z + .016, 'rahmen', ohne='hlr')
    hoehen = [y0 + (y1 - y0) * j / ny for j in range(1, ny)] if not kaempfer else [y0 + (kaempfer - y0) * j / 2 for j in (1,)]
    for y in hoehen:
        brett(b, x0 + rb, y - .013, x1 - rb, y + .013, zg + .014, 'rahmen', 'lruo', zg)


def kreuz(b, x0, y0, x1, y1, w=.12, geschweift=0.):
    """Andreaskreuz in einem Gefach, auf Wunsch mit geschweiften Armen"""
    eb = feld(x0, y0, x1, y1)
    if geschweift:
        kurve(b, (x0, y0), (x1, y1), geschweift, eb, w, ZS)
        kurve(b, (x0, y1), (x1, y0), geschweift, eb, w, ZS2)
    else:
        strebe(b, (x0, y0), (x1, y1), eb, w, ZS)
        strebe(b, (x0, y1), (x1, y0), eb, w, ZS2)


def raute(b, x0, y0, x1, y1, w=.10):
    """Raute aus vier kurzen Streben"""
    ym, xm, eb = (y0 + y1) / 2, (x0 + x1) / 2, feld(x0, y0, x1, y1)
    for i, (p, q) in enumerate((((xm, y0), (x1, ym)), ((x1, ym), (xm, y1)), ((xm, y1), (x0, ym)), ((x0, ym), (xm, y0)))):
        holz(b, linie(p, q, w, .3), (ZS, ZS2)[i % 2], bmat(winkel(p, q)), eb)


def rosette(b, x, r):
    """Fächerrosette: halbrunde geschnitzte Bohle auf der Schwelle, wie im Harz und an der Weser. Sie liegt ganz in ihrem Gefach und wird an keiner Feldgrenze halbiert"""
    n = 14
    v = 'rosette_%d' % round(r * 100)
    if v not in VORLAGEN:
        q = vorlage(v)
        balken('faecher_%d' % round(r * 100), 90, faecher=r, dichte=1.1)
        holz(q, [(r * math.cos(math.pi * i / n), SW + r * math.sin(math.pi * i / n)) for i in range(n + 1)], ZS2, 'faecher_%d' % round(r * 100), naht=[(0, 1, SW)])
    leihe(b, v, dx=x)


# ---------- Obergeschoss: Rahmenteile, je Feld eines; die Wand dahinter bleibt als Gefach stehen ----------
# Fünf Gerüste, sechs Brüstungen, vier Seitenfelder und drei Gardinen werden zu rund vierzig Feldern zusammengesetzt. Je Haus gehören die Felder einer Familie zusammen, das erste Obergeschoss trägt eine Zierfamilie (edel)
YF0, YF1, YS = 1.08, 2.20, 1.16
#         halbe Fensterbreite, Pfosten, Unterkante, Oberkante, Sturzriegel, Schwelle, Flügel, Reihen, Querholz, Pfosten im Fenster
GERUEST = {'F': (.42, .13, YF0, YF1, True, 'bw', 2, 3, 0., 0.), 'G': (.42, .13, YF0, YF1, True, 'bw', 2, 3, 0., 0.), 'M': (.32, .115, YF0, YF1, True, 'bw', 2, 3, 0., 0.),
           'H': (.56, .13, YF0, YF1, True, 'bw', 4, 3, 0., .115), 'S': (.48, .14, YS, GH - RH, False, 'bwk', 2, 3, 2.06, 0.), 'Z': (.68, .12, YS, GH - RH, False, 'bwk', 4, 3, 2.06, .115)}
for g, (fx, pw, y0, y1, sturz, schwelle, nx, ny, km, mp) in GERUEST.items():
    L_ = bogen('gerade', -fx, fx, y0, y1)
    b = vorlage('g_' + g, loch=L_)
    rahmenfeld(b, fx=fx, pw=pw, fy0=y0, fy1=y1, sturz=sturz, schwelle=schwelle)
    if mp:
        brett(b, -mp / 2, y0 - .012, mp / 2, y1 + .012, ZB + .004, bmat(90), ohne='uo', z0=-.03)      # Pfosten zwischen den Zwillingsfenstern
    for art in ('leer', 'raff', 'store'):
        if g == 'G' or (art == 'store') != (g in 'SZ') and art != 'leer':
            continue
        b = vorlage('f_%s_%s' % (g, art), loch=L_)
        fenster(b, L_, nx, ny, glas=scheibe_mat('gl_%s_%s' % (g, art), art, -fx, y0, fx, y1, 2 if mp else 1), kaempfer=km, pfosten=mp)
for name, mat in (('gruen', 'ladeng'), ('tuerkis', 'ladent'), ('creme', 'ladenc'), ('braun', 'ladenb')):      # ein Ladenflügel je Farbe, rechts vom Ursprung
    b = vorlage('l_' + name)
    laden(b, .045, .465, YF0 - .02, YF1 + .02, mat)
for name in ('kasten', 'kasten_r'):
    blumen(vorlage(name), -.40, .40, 0., 0.)


def feldteil(name, familie, gewicht, g, gard, brust='', seiten='', fluegel='', blume='', **meta):
    """g: Gerüst, gard: Gardine, brust: Holz unter dem Fenster, seiten: Holz in den beiden Seitenfeldern, fluegel: Farbe der Klappläden, blume: Blumenkasten"""
    fx, pw, y0, y1, *_ = GERUEST[g]
    mp = GERUEST[g][9]
    b = K.teil(name, 'og', rahmen=1, breite=BF, gewicht=gewicht, familie=familie, loch=bogen('gerade', -fx, fx, y0, y1), **meta)
    leihe(b, 'g_' + g)
    leihe(b, 'f_%s_%s' % ('F' if g == 'G' else g, gard))
    yo = y0 - .12
    if mp and brust not in ('', 'bogen'):  # Zwillingsfenster: in der Mitte steht ein Stiel, links und rechts davon je ein Feld
        pf(b, -.06, .06, SW, yo)
        felder = ((-fx, -.06), (.06, fx))
    else:
        felder = ((-fx, fx),)
    for xa, xb in felder:
        xm = (xa + xb) / 2
        if brust == 'stiel':
            pf(b, xm - .055, xm + .055, SW, yo)
        elif brust == 'stiele':            # zwei kurze Stiele teilen die Brüstung
            for x in (xm - .16, xm + .16):
                pf(b, x - .055, x + .055, SW, yo)
        elif brust == 'kreuz':
            kreuz(b, xa, SW, xb, yo, .12 if not mp else .095)
        elif brust == 'schweif':
            kreuz(b, xa, SW, xb, yo, .12 if not mp else .095, geschweift=.09 if not mp else .055)
        elif brust == 'raute':
            raute(b, xa, SW, xb, yo, .10 if not mp else .085)
        elif brust == 'rosette':
            rosette(b, xm, min(.40, (xb - xa) / 2 - .02))
        elif brust == 'bogen':             # zwei Viertelbögen, die sich in der Mitte treffen
            pf(b, -.06, .06, SW, yo)
            for s in (-1, 1):
                kurve(b, (s * .06, yo - .03), (s * fx, SW), s * .09, feld(min(s * .06, s * fx), SW, max(s * .06, s * fx), yo), .12, ZS)
    xi, xr = fx + pw, BF / 2 - PE
    for s in (-1, 1):
        F = lambda ya, yb: feld(min(s * xi, s * xr), ya, max(s * xi, s * xr), yb)
        if seiten == 'fuss':               # kurze Fußstrebe unter dem Brustriegel, vom Eckpfosten zum Fensterpfosten
            strebe(b, (s * xr, SW), (s * xi, yo), F(SW, yo), .11, ZS)
        elif seiten == 'lang':             # Strebe über das halbe Geschoss, läuft über den Brustriegel
            strebe(b, (s * (xi + .05), SW), (s * xr, 1.86), F(SW, GH - RH), .12, ZS)
        elif seiten == 'mann':             # Fußstrebe und Kopfstrebe am Fensterpfosten: der halbe "Mann"
            strebe(b, (s * .87, SW), (s * xi, 1.92), F(SW, GH - RH), .13, ZS)
            strebe(b, (s * xi, 1.97), (s * .80, GH - RH), F(SW, GH - RH), .11, ZS2)
        elif seiten == 'wild':             # der "Wilde Mann": lange, unten ausschwingende Beine und kurze Arme am Pfosten zwischen zwei Feldern; ein ganzer Mann entsteht aus zwei Feldern nebeneinander
            kurve(b, (s * xr, 1.80), (s * (xi + .03), SW), s * .05, F(SW, GH - RH), .135, ZS)
            kurve(b, (s * xr, 1.93), (s * (xi + .04), GH - RH), -s * .03, F(SW, GH - RH), .115, ZS2)
        if fluegel:
            leihe(b, 'l_' + fluegel, dx=s * (fx - .005), spiegel=s < 0)
    if blume:
        leihe(b, blume, dy=y0 - .03, dz=ZB)
    return b


# Franken und Schwaben: grüne oder türkise Läden, dazu das Feld mit dem "Mann". Colmar: cremeweiße oder braune Läden
for kurz, familie, farbe in (('fr', 'franken', 'gruen'), ('ft', 'franken_t', 'tuerkis'), ('ec', 'elsass_c', 'creme'), ('eb', 'elsass_b', 'braun')):
    feldteil('og_%s_a' % kurz, familie, 3, 'F', 'leer', 'stiel', '', farbe)
    feldteil('og_%s_b' % kurz, familie, 2.4, 'G', 'raff', '', 'fuss', farbe)
    feldteil('og_%s_c' % kurz, familie, 1.8, 'F', 'raff', 'stiele', '', farbe)
feldteil('og_mann', 'franken', 1.6, 'M', 'leer', 'stiel', 'mann')
feldteil('og_mann_b', 'franken', 1.6, 'M', 'raff', '', 'mann')
# Schlicht: Fachwerk des 18. und 19. Jahrhunderts, Pfosten und Riegel im Raster, kurze Streben
feldteil('og_sl_a', 'schlicht', 3, 'G', 'raff')
feldteil('og_sl_fuss', 'schlicht', 2, 'F', 'leer', 'stiel', 'fuss')
feldteil('og_sl_zw', 'schlicht', 2, 'H', 'raff', 'stiel')
feldteil('og_sl_lang', 'schlicht', 1.5, 'F', 'leer', '', 'lang')
# Hessen: der "Wilde Mann" neben Zwillingsfenstern
feldteil('og_he_mann', 'hessen', 3, 'M', 'leer', 'stiel', 'wild')
feldteil('og_he_mann_b', 'hessen', 2, 'M', 'raff', '', 'wild')
# Niedersachsen und Harz: hohes Fenster gleich unter dem Rähm, geschnitzte Schwelle, enge Gefache
feldteil('og_st_a', 'stock', 3, 'S', 'leer', 'stiele')
feldteil('og_st_b', 'stock', 2.4, 'S', 'store', 'stiel', 'fuss')
feldteil('og_st_zw', 'stock', 2.4, 'Z', 'store', 'stiel')
feldteil('og_st_c', 'stock', 1.6, 'S', 'store', '')
# Zierfelder: nur in einem Geschoss des Hauses
feldteil('og_z_kreuz', 'zier', 3, 'G', 'leer', 'kreuz', '', '', 'kasten')
feldteil('og_z_kreuz_m', 'zier', 2, 'M', 'raff', 'kreuz', 'mann')
feldteil('og_z_kreuz_zw', 'zier', 2, 'H', 'raff', 'kreuz')
feldteil('og_z_raute', 'zier', 3, 'F', 'raff', 'raute', 'fuss')
feldteil('og_z_raute_zw', 'zier', 2, 'H', 'leer', 'raute')
feldteil('og_z_schweif', 'zier', 3, 'F', 'leer', 'schweif', '', '', 'kasten_r')
feldteil('og_z_schweif_zw', 'zier', 2, 'H', 'raff', 'schweif')
feldteil('og_he_b', 'zier', 3, 'H', 'leer', 'bogen')
feldteil('og_he_c', 'zier', 2, 'M', 'raff', 'schweif', 'wild')
feldteil('og_st_rose', 'zier', 3, 'S', 'leer', 'rosette')
feldteil('og_st_rose_zw', 'zier', 2, 'Z', 'store', 'rosette')
feldteil('og_st_kreuz', 'zier', 3, 'S', 'store', 'kreuz')
feldteil('og_st_kreuz_zw', 'zier', 2, 'Z', 'leer', 'kreuz')

# Familie schiefer: Fenster in der verschieferten Wand (kein Rahmenteil): weißes Brettgewände mit Verdachung, grüne Läden, darunter auf Wunsch ein Zierfeld aus helleren Steinen
HV = 1.18                                  # Höhen von Fenster und Türen: passen auch in die niedrigsten Geschosse (0,8 der Regelhöhe), sonst bliebe die Wand blind


def zierfeld(b, B, y0, y1, x=0.):
    """Rauten aus hellerem Schiefer unter dem Fenster, mit einer Leiste aus schmalen Steinen oben und unten"""
    z = .006
    n = 3
    for i in range(n):
        xm, hx, hy, ym = x + B * ((i + .5) / n - .5), B / n / 2 - .012, (y1 - y0) / 2 - .035, (y0 + y1) / 2
        holz(b, [(xm, ym - hy), (xm + hx, ym), (xm, ym + hy), (xm - hx, ym)], z + .004, 'hellschiefer')
        holz(b, [(xm, ym - hy * .42), (xm + hx * .42, ym), (xm, ym + hy * .42), (xm - hx * .42, ym)], z + .010, 'schieferf', z0=z)
    for y in (y0, y1 - .028):
        for i in range(8):
            holz(b, eck(x + B * (i / 8 - .5) + .004, y, x + B * ((i + 1) / 8 - .5) - .004, y + .028), z + .002 * (i % 2), 'hellschiefer')


for name, gewicht, WV, gard, nx in (('og_sf_a', 3.4, .78, 'raff', 2), ('og_sf_b', 1.2, .90, 'leer', 2), ('og_sf_c', 2, 1.22, 'raff', 4), ('og_sf_d', 2, .86, 'store', 2)):      # mit Läden zusammen 1,68 m breit: passt auch in die schmalsten Felder (1,75 m)
    LV = bogen('gerade', -WV / 2, WV / 2, 0, HV)
    b = K.teil(name, 'og', loch=LV, sitz=.80, gewicht=gewicht, familie='schiefer')
    rv = .05 if name == 'og_sf_a' else .09
    b.zug([(rv, 0), (rv, .034), (0, .034), (0, -.05)], LV, 'rahmen')
    b.scheibe(LV, -.050, scheibe_mat('gl_' + name[3:], gard, -WV / 2, 0, WV / 2, HV, nx // 2))
    b.zug([(0, -.022), (-.048, -.022), (-.048, -.05)], LV, 'rahmen')
    for i in range(1, nx):
        x, br = WV * (i / nx - .5), .055 if nx == 4 and i == 2 else .027
        b.quader(x - br, 0, -.05, x + br, HV, -.016 if br < .05 else .018, 'rahmen', ohne='hou')
    for j in (1, 2):
        b.viereck(*[(x, y, -.036) for x, y in eck(-WV / 2 + .04, HV * j / 3 - .012, WV / 2 - .04, HV * j / 3 + .012)], 'rahmen')
    b.profil([(0, HV + .088), (.035, HV + .088), (.07, HV + .125), (.07, HV + .15), (0, HV + .17)], -WV / 2 - rv - .04, WV / 2 + rv + .04, 'rahmen', enden=True)   # Verdachung
    b.profil([(0, -.135), (.045, -.135), (.06, -.12), (.06, -.088), (0, -.088)], -WV / 2 - rv - .03, WV / 2 + rv + .03, 'rahmen', enden=True)                      # Bank
    if name == 'og_sf_a':
        for s in (-1, 1):
            leihe(b, 'l_gruen', dx=s * (WV / 2 + rv - .040), dy=-YF0 + .03, dz=-.012, spiegel=s < 0)
    elif name == 'og_sf_b':
        leihe(b, 'kasten', dy=-.09, dz=.05)
    else:
        zierfeld(b, WV + 2 * rv, -.52, -.16)

# ---------- Erdgeschoss, massiv: Sandsteingewände in Stein- oder Putzwand ----------
WD, YD = 1.15, 1.50                        # Rundbogenportal mit schwerer Bohlentür und Eisenbändern
LD = bogen('rund', -WD / 2, WD / 2, 0, YD, n=12)
b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.14, gewicht=2, boden=1)
b.zug([(.17, 0), (.17, .05), (.03, .05), (0, .02), (0, -.20)], LD[1:] + LD[:1], 'stein', zu=False)
b.scheibe(LD, -.18, 'tuerholz')
for y in (.32, 1.30):
    b.quader(-WD / 2 + .03, y, -.18, WD / 2 - .28, y + .055, -.168, 'eisen', ohne='h')
b.quader(.28, .92, -.18, .32, 1.08, -.13, 'eisen', ohne='h')
b.viereck((-WD / 2, .003, 0), (WD / 2, .003, 0), (WD / 2, .003, -.18), (-WD / 2, .003, -.18), 'stein')
b.quader(-WD / 2 - .168, -.14, 0, WD / 2 + .168, 0, .32, 'stein', ohne='hu')            # Stufe nicht breiter als das Gewände: sonst endet der Sockel zu früh und lässt einen Putzstreifen neben der Tür
b.quader(-.075, YD + WD / 2 - .03, .03, .075, YD + WD / 2 + .20, .085, 'stein', ohne='h')            # Schlussstein

# Zweiflüglige Haustür mit je zwei Füllungen, in drei Farben; dieselben Blätter sitzen im Steingewände und im Fachwerk
BL, BH = 1.0, 1.88
for name, mat in (('gruen', 'tuergruen'), ('tuerkis', 'tuertuerk'), ('rot', 'tuerrot')):
    b = vorlage('t_' + name)
    b.scheibe(bogen('gerade', -BL / 2, BL / 2, 0, BH), 0, mat)
    b.quader(-.028, 0, 0, .028, BH, .026, mat, ohne='hou')
    for s in (-1, 1):
        for y0, y1 in ((.12, .72), (.84, BH - .12)):
            xa, xb = min(s * .085, s * (BL / 2 - .075)), max(s * .085, s * (BL / 2 - .075))
            b.zug([(0, 0), (0, .014), (-.026, .014), (-.040, .004)], eck(xa, y0, xb, y1), mat)
            b.viereck(*[(x, y, .004) for x, y in eck(xa + .040, y0 + .040, xb - .040, y1 - .040)], mat)
    b.quader(.045, .90, 0, .072, 1.05, .05, 'eisen', ohne='h')

WA, HA, YKA = .98, 2.17, 1.88              # Haustür mit Oberlicht in geradem Steingewände
LA = bogen('gerade', -WA / 2, WA / 2, 0, HA)
b = vorlage('tuer_stein', loch=LA, boden=1)
b.zug([(.12, 0), (.12, .045), (0, .045), (0, -.20)], LA[1:] + LA[:1], 'stein', zu=False)
b.scheibe(bogen('gerade', -WA / 2, WA / 2, YKA, HA), -.19, 'glas')
b.quader(-WA / 2, YKA - .035, -.18, WA / 2, YKA + .045, -.14, 'rahmen', ohne='hlr')
for x in (-.16, .16):
    b.quader(x - .013, YKA + .045, -.19, x + .013, HA, -.175, 'rahmen', ohne='hou')
b.viereck((-WA / 2, .003, 0), (WA / 2, .003, 0), (WA / 2, .003, -.18), (-WA / 2, .003, -.18), 'stein')
b.quader(-WA / 2 - .118, -.14, 0, WA / 2 + .118, 0, .32, 'stein', ohne='hu')
for name, farbe in (('eg_tuer_b', 'gruen'), ('eg_tuer_c', 'tuerkis'), ('eg_tuer_d', 'rot')):
    b = K.teil(name, 'eg', art='tuer', loch=LA, sitz=.14, gewicht=1.4, boden=1)
    leihe(b, 'tuer_stein'), leihe(b, 't_' + farbe, dz=-.18)

WE, HE = .92, 1.22                         # Fenster im Steingewände mit Sohlbank
LE = bogen('gerade', -WE / 2, WE / 2, 0, HE)
b = vorlage('eg_gewaende', loch=LE)
b.zug([(.13, 0), (.13, .04), (0, .04), (0, -.10)], LE, 'stein')
b.profil([(0, -.19), (.07, -.19), (.085, -.17), (.085, -.128), (0, -.128)], -WE / 2 - .17, WE / 2 + .17, 'stein', enden=True)
for name, gewicht, gard, blume, farbe in (('eg_fenster', 4, 'raff', '', ''), ('eg_fenster_b', 2.4, 'store', '', ''), ('eg_fenster_blumen', 1.6, 'leer', 'kasten', '')):
    b = K.teil(name, 'eg', art='fenster', loch=LE, sitz=1.05, gewicht=gewicht)
    leihe(b, 'eg_gewaende')
    b.scheibe(LE, -.105, scheibe_mat('gl_' + name[3:], gard, -WE / 2, 0, WE / 2, HE))
    b.zug([(0, -.075), (-.055, -.075), (-.055, -.105)], LE, 'rahmen')
    b.quader(-.030, 0, -.105, .030, HE, -.068, 'rahmen', ohne='hou')
    for j in (1, 2):
        b.viereck(*[(x, y, -.090) for x, y in eck(-WE / 2 + .05, HE * j / 3 - .012, WE / 2 - .05, HE * j / 3 + .012)], 'rahmen')
    if blume:
        leihe(b, blume, dy=-.12, dz=.05)

# Läden: Schaufenster mit gestellter Auslage; das Schild steht im Oberlicht des Fensters, nie über ihm: dort hängen die Knaggen des vorkragenden Geschosses. Gleiche Auslage für gleiche Gewerbe beider Sprachen
WL, GOLD, HELL = 1.46, (.62, .45, .17), (.66, .61, .50)
for art in (*GELIEHEN, *GESTELLT):
    b = vorlage('w_' + art)
    b.scheibe(bogen('gerade', -WL / 2, WL / 2, 0, WARH), 0, ware_mat(art))
LADEN = {'brot': ('BÄCKEREI', 'brot', HELL, (.10, .045, .025), 'holz'), 'buecher': ('BÜCHER', 'buch', (.020, .034, .026), GOLD, 'holz'), 'blumen': ('BLUMEN', 'blumen', HELL, (.03, .11, .05), 'bogen'), 'cafe': ('CAFÉ', 'cafe', (.075, .022, .018), HELL, 'bogen'), 'konditorei': ('KONDITOREI', 'torten', (.16, .030, .032), HELL, 'bogen'), 'schreibwaren': ('SCHREIBWAREN', 'papier', (.030, .045, .10), HELL, 'holz'),
         'boulangerie': ('BOULANGERIE', 'brot', (.10, .045, .025), GOLD, 'holz'), 'librairie': ('LIBRAIRIE', 'buch', HELL, (.10, .020, .020), 'holz'), 'fleurs': ('FLEURS', 'blumen', (.022, .075, .036), HELL, 'bogen'),
         'confiserie': ('CONFISERIE', 'torten', (.045, .10, .10), HELL, 'holz'), 'souvenirs': ('SOUVENIRS', 'krug', HELL, (.045, .055, .12), 'bogen'), 'restaurant': ('RESTAURANT', 'gast', (.020, .034, .026), GOLD, 'holz')}
HOCH = {'holz': 1.72, 'bogen': 1.56}
LLA = {'holz': bogen('gerade', -WL / 2, WL / 2, 0, HOCH['holz']), 'bogen': bogen('segment', -WL / 2, WL / 2, 0, HOCH['bogen'], .18, n=8)}
for form, LL in LLA.items():
    HL = HOCH[form]
    b = vorlage('laden_' + form, loch=LL)
    if form == 'holz':
        b.zug([(.09, 0), (.09, .035), (0, .035), (0, -.12)], LL, 'ladenholz')
        for x in (-.255, .255):
            b.quader(x - .025, 0, -.105, x + .025, HL - .35, -.05, 'ladenholz', ohne='hou')
    else:
        b.zug([(.10, 0), (.10, .035), (0, .035), (0, -.12)], LL, 'stein')
        b.quader(-.028, 0, -.105, .028, HL - .305, -.05, 'ladenholz', ohne='hou')
        b.flaeche([(x, y, -.105) for x, y in [(-WL / 2, HL - .02), (WL / 2, HL - .02), *[p for p in LL if p[1] > HL - .001]]], 'glas')
        b.quader(-.028, HL, -.105, .028, HL + .172, -.06, 'ladenholz', ohne='hou')
    b.quader(-WL / 2, HL - .355, -.105, WL / 2, HL - .295, -.035, 'ladenholz', ohne='hlr')             # Kämpfer
    b.quader(-WL / 2 + .012, HL - .295, -.105, WL / 2 - .012, HL - .010, -.02, 'ladenholz', ohne='hlr')      # Schildbrett
    b.profil([(0, -.15), (.08, -.15), (.10, -.13), (.10, -.088), (0, -.088)], -WL / 2 - .10, WL / 2 + .10, 'stein', enden=True)
for name, (wort, art, grund, schrift, form) in LADEN.items():
    b = K.teil('eg_laden_' + name, 'eg', art='laden', loch=LLA[form], sitz=.50, gewicht=.42, breit=1, vorn=1)
    y = HOCH[form] - .277
    leihe(b, 'laden_' + form), leihe(b, 'w_' + art, dz=-.104)
    b.quader(-.64, y, -.02, .64, y + .248, -.008, schild(wort, y, grund, schrift, 1.28), ohne='h')

WT, YT, ST = 1.70, 1.66, .34               # Tor mit Stichbogen: Kellertor, Durchfahrt
LT = bogen('segment', -WT / 2, WT / 2, 0, YT, ST, n=9)
b = K.teil('eg_tor', 'eg', art='tor', loch=LT, sitz=.04, gewicht=.7, boden=1, breit=1)
b.zug([(.18, 0), (.18, .05), (.03, .05), (0, .02), (0, -.22)], LT[1:] + LT[:1], 'stein', zu=False)
b.scheibe(LT, -.20, 'luke')
b.quader(-.014, 0, -.20, .014, YT + ST - .01, -.185, 'dunkel', ohne='hou')
for s in (-1, 1):
    for y in (.35, 1.35):
        b.quader(min(s * .08, s * (WT / 2 - .03)), y, -.20, max(s * .08, s * (WT / 2 - .03)), y + .055, -.188, 'eisen', ohne='h')
b.quader(-.08, YT + ST - .03, .03, .08, YT + ST + .20, .085, 'stein', ohne='h')

# ---------- Erdgeschoss in Fachwerk (Rahmenteile): Schwelle auf dem Bruchsteinsockel ----------
YSO, SF = .40, .040                        # Höhe des Sockels; SF: so weit steht er an den Rahmenteilen vor, 2 cm weniger als der durchlaufende Sockel davor. In einer Ebene flimmerten beide
FE0, FE1, FS, PS = 1.42, 2.52, .48, .14
LFE = bogen('gerade', -FS, FS, FE0, FE1)
b = vorlage('fw_feld', loch=LFE)
b.quader(-BF / 2 - .004, 0, 0, BF / 2 + .004, YSO - .006, SF, 'bruch', ohne='hu')
rahmenfeld(b, H=EH, y0=YSO, fx=FS, pw=PS, fy0=FE0, fy1=FE1, schwelle='bw', oben=True)
for name, gewicht, gard, brust in (('eg_fw_fenster', 4, 'raff', 'kreuz'), ('eg_fw_fenster_b', 4, 'store', 'stiel'), ('eg_fw_fenster_c', 3, 'leer', 'fuss')):
    b = K.teil(name, 'eg', art='fenster', rahmen=1, breite=BF, loch=LFE, gewicht=gewicht)
    leihe(b, 'fw_feld')
    fenster(b, LFE, 2, 3, glas=scheibe_mat('gl_' + name[3:], gard, -FS, FE0, FS, FE1))
    if brust == 'kreuz':
        kreuz(b, -FS, YSO + SW, FS, FE0 - .12)
    elif brust == 'stiel':
        pf(b, -.06, .06, YSO + SW, FE0 - .12)
    else:
        for s in (-1, 1):
            eb = feld(min(s * (FS + PS), s * (BF / 2 - PE)), YSO + SW, max(s * (FS + PS), s * (BF / 2 - PE)), FE0 - .12)
            strebe(b, (s * (BF / 2 - PE), YSO + SW), (s * (FS + PS), FE0 - .12), eb, .11, ZS)

TX, TY0, TY1 = .50, .10, 2.26              # Haustür zwischen zwei Pfosten unter einem breiten Sturzbalken
LTF, X = bogen('gerade', -TX, TX, TY0, TY1), BF / 2 + .004
b = vorlage('fw_tuer', loch=LTF, boden=1)
lang(b, -X, X, EH - RH, EH, runter=True)
pf(b, -TX - PS, -TX, .02, EH - RH, fest='r')
pf(b, TX, TX + PS, .02, EH - RH, fest='l')
for s in (-1, 1):
    xa, xb = min(s * (TX + PS), s * X), max(s * (TX + PS), s * X)
    b.quader(xa, 0, 0, xb, YSO - .006, SF, 'bruch', ohne='hu')
    lang(b, xa, xb, YSO, YSO + SW, ohne='ulro')
    pf(b, min(s * X, s * (X - PE)), max(s * X, s * (X - PE)), YSO + SW, EH - RH, ohne='l' if s < 0 else 'r')
    fasen(b, s, X, YSO, EH)
    rg(b, min(s * (TX + PS), s * (X - PE)), max(s * (TX + PS), s * (X - PE)), FE0 - .12, FE0, ohne='lr')
rg(b, -TX, TX, TY1, TY1 + .19, ZB + .009, fest='u')                                        # Sturzbalken
pf(b, -.06, .06, TY1 + .19, EH - RH)
b.laibung(LTF, .125, 'bs', unten=False)                                                # bis hinter das Glas des Oberlichts: sonst sieht man durch den Spalt ins Freie
b.quader(-TX - .12, 0, 0, TX + .12, TY0, .30, 'stein', ohne='hu')
b = K.teil('eg_fw_tuer', 'eg', art='tuer', rahmen=1, breite=BF, loch=LTF, gewicht=2, boden=1)
leihe(b, 'fw_tuer')
b.scheibe(LTF, -.10, 'tuerholz')
for y0, y1 in ((TY0 + .14, .95), (1.09, TY1 - .14)):
    b.quader(-TX + .12, y0, -.10, TX - .12, y1, -.085, 'tuerholz', ohne='h')
b.quader(.34, 1.0, -.10, .365, 1.14, -.045, 'eisen', ohne='h')
b = vorlage('fw_oberlicht')
b.scheibe(bogen('gerade', -TX, TX, TY0 + BH, TY1), -.112, 'glas')
b.quader(-TX, TY0 + BH - .035, -.10, TX, TY0 + BH + .035, -.06, 'rahmen', ohne='hlr')
for x in (-.17, .17):
    b.quader(x - .012, TY0 + BH, -.112, x + .012, TY1, -.095, 'rahmen', ohne='hou')
for name, farbe in (('eg_fw_tuer_b', 'gruen'), ('eg_fw_tuer_c', 'tuerkis'), ('eg_fw_tuer_d', 'rot')):
    b = K.teil(name, 'eg', art='tuer', rahmen=1, breite=BF, loch=LTF, gewicht=1.7, boden=1)
    leihe(b, 'fw_tuer'), leihe(b, 'fw_oberlicht'), leihe(b, 't_' + farbe, dy=TY0, dz=-.10)

# Schaufenster zwischen zwei Pfosten. Das Schild steht auf dem Kämpfer im Oberlicht
FX, FL0, FL1 = .70, .86, 2.40
LFL = bogen('gerade', -FX, FX, FL0, FL1)
b = vorlage('fw_laden', loch=LFL)
b.quader(-BF / 2 - .004, 0, 0, BF / 2 + .004, YSO - .006, SF, 'bruch', ohne='hu')
rahmenfeld(b, H=EH, y0=YSO, fx=FX, pw=.13, fy0=FL0, fy1=FL1, schwelle='bw', oben=True)
b.laibung(LFL, .095, 'bs')
for x in (-.24, .24):
    b.quader(x - .025, FL0, -.09, x + .025, FL1 - .30, -.045, 'ladenholz', ohne='hou')
b.quader(-FX, FL1 - .355, -.09, FX, FL1 - .295, .016, 'ladenholz', ohne='hlr')
b.quader(-.67, FL1 - .295, -.05, .67, FL1 - .010, .008, 'ladenholz', ohne='h')
for name, wort, art, grund, schrift in (('eg_fw_laden_wein', 'WEINSTUBE', 'wein', (.075, .022, .018), HELL), ('eg_fw_laden_antik', 'ANTIQUITÄTEN', 'antik', (.020, .034, .026), GOLD), ('eg_fw_laden_gast', 'GASTHAUS', 'gast', HELL, (.10, .045, .025)),
                                         ('eg_fw_laden_geschenke', 'GESCHENKE', 'geschenke', (.030, .045, .10), HELL), ('eg_fw_laden_winstub', 'WINSTUB', 'wein', HELL, (.16, .030, .030)), ('eg_fw_laden_the', 'SALON DE THÉ', 'cafe', (.045, .10, .10), HELL)):
    b = K.teil(name, 'eg', art='laden', rahmen=1, breite=BF, loch=LFL, gewicht=.7, vorn=1)
    leihe(b, 'fw_laden'), leihe(b, 'w_' + art, dy=FL0, dz=-.09)
    b.quader(-.64, FL1 - .277, .008, .64, FL1 - .029, .020, schild(wort, FL1 - .277, grund, schrift, 1.28), ohne='h')

# ---------- Eckständer: schließt die Hausecke, auch dort, wo ein vorkragendes Geschoss seitlich über das letzte Feld hinausreicht ----------
EB = .14                                   # halbe Breite
b = K.teil('ecke', 'ecke')
ZE = .0345                                 # der Eckständer ist das stärkste Holz: überall mindestens 4 mm vor den Hölzern der Felder, die er überdeckt, auch das untere Ende des Rähms liegt tiefer
for y0, y1, z, mat, weg in ((SW, GH - RH - .016, ZE, 'bs', 'hou'), (0, SW, ZR + .004, 'bw', 'h'), (GH - RH - .016, GH, ZR + .004, 'bw', 'h')):
    x = EB + z - .0015                     # so weit über die Hauskante, dass die beiden Eckständer eines Hauses zusammen einen vollen Pfosten ergeben (1,5 mm zurück: nichts flimmert)
    b.quader(-x, y0, 0, x, y1, z, mat, ohne=weg)

# ---------- Bänder ----------
b = K.teil('sims', 'sims', breite=1.0)                                           # gekehltes Traufbrett auf dem Rähm
b.profil([(0, -.25), (.034, -.25), (.040, -.22), (.056, -.20), (.056, -.080), (0, -.002)], 0, 1.0, 'bw')     # bleibt unter dem Dachüberstand, der vom Wandkopf aus schräg abfällt: höher oder weiter vorn ragte es durch die Ziegel
b = K.teil('sims_w', 'sims', breite=1.0, waende=['schiefer'])                    # weißes Traufgesims der Schieferhäuser
b.profil([(0, -.20), (.030, -.20), (.036, -.17), (.054, -.15), (.054, -.078), (0, -.002)], 0, 1.0, 'rahmen')
b = K.teil('sockel', 'sockel', breite=2.0, boden=1)                              # niedriger Bruchsteinsockel
b.profil([(0, 0), (.062, 0), (.062, YSO - .014), (.044, YSO), (0, YSO)], 0, 2.0, 'bruch')

# Balkenlage unter dem vorkragenden Geschoss: Balkenköpfe, dazwischen gekehlte Füllhölzer, Knaggen neben den Pfosten. Ein Stück ist so lang wie ein mittleres Feld:
# so sitzen die Knaggen in den schmalen Gefachen links und rechts der Fenster und hängen nicht vor Fenstern und Türen
b = K.teil('kragband', 'kragband', breite=2.05)
b.profil([(0, -.225), (.05, -.20), (.09, -.12), (KT + .02, -.035), (KT + .02, 0)], 0, 2.05, 'bw')     # Füllholz mit Kehle, Unterseite schräg, damit sie nie in einer Ebene mit dem Rähm liegt; deckt die Unterseite des vortretenden Geschosses ganz
for i, x in enumerate((.25, .77, 1.28, 1.80)):
    b.quader(x - .085, -.19, .046, x + .085, -.02, KT - .012, 'bs', ohne='ho')
    if i in (0, 3):
        b.profil([(0, -.50), (.055, -.475), (.10, -.34), (KT - .05, -.188), (0, -.188)], x - .08, x + .08, 'bs', enden=True)   # Knagge: der Querschnitt schließt an der Wand, damit die Wangen voll sind

# ---------- Kronen: Fachwerkgiebel vor dem Dachgiebel, Schiefergiebel, Zwerchhaus ----------
FERN = 'f'
BK = 7.0
HK, RD = BK / 2 * TAN, .20                 # Höhe des Giebels, Breite der Ortgangsparren
CX = BK / 2


DACHLINIE = [(TAN, -1, -.006), (-TAN, -1, -TAN * BK - .006)]       # unter der Dachhaut bleiben


def giebelrand(b, mat, rd=RD, z=.09):
    """Die beiden Sparren am Giebelrand; gibt die Halbebenen zurück, die das Giebelfeld darunter begrenzen"""
    dx, dy, u = rd / SIN, rd / COS, .018       # u: bis dicht unter die Dachhaut, sonst bleibt am Ortgang ein heller Streifen der Giebelwand stehen
    holz(b, [(0, 0), (dx, 0), (CX, HK - dy), (CX, HK + u), (0, u)], z, mat or bmat(NEIG))
    holz(b, [(BK, 0), (BK, u), (CX, HK + u), (CX, HK - dy), (BK - dx, 0)], z, mat or bmat(-NEIG))
    return [(TAN, -1, TAN * dx), (-TAN, -1, -TAN * (BK - dx))]


def gholz(b, x0, y0, x1, y1, G, z=ZB, mat=None):
    """Pfosten oder Riegel im Giebel: oben und unten (Pfosten) bzw. links und rechts (Riegel) stößt er an, am Giebelrand wird er schräg abgeschnitten"""
    steht = (y1 - y0) > (x1 - x0)
    if steht:
        holz(b, eck(x0, y0 - .2, x1, y1 + .2), z, mat or bmat(90), [*G, (0, 1, y0), (0, -1, -y1)])
    else:
        holz(b, eck(x0 - .2, y0, x1 + .2, y1), z, mat or bmat(0), [*G, (1, 0, x0), (-1, 0, -x1)], naht=[(0, 1, y1)])


def fachwerkgiebel(name, art, **meta):
    """art: franken (Andreaskreuze unter den Fenstern), elsass (dasselbe geschweift), hessen (in der Mitte ein großer "Mann", Fenster links und rechts davon), stock (enge Stiele, Giebelspitze mit Brettern verschalt, Kranbalken)"""
    b = K.teil(name, 'krone', breite=BK, gleich=1, rundum=1, nur='giebel', loch=[(.03, .01), (BK - .03, .01), (CX, HK - .03)], **meta)     # loch: nur fürs Backen, damit die Gefache kein Schatten einer Rückwand trifft
    G = giebelrand(b, None)
    YA, YB = .22, 2.30                     # Schwelle, Kehlbalken
    holz(b, eck(0, -.004, BK, YA), .07, bmat(0), DACHLINIE)                                  # mit Unterseite, das Traufbrett darunter springt zurück; an der Dachschräge abgeschnitten, sonst sticht die Ecke durch die Ziegel
    holz(b, eck(0, YB, BK, YB + .18), .062, bmat(0), G)
    BR, STZ = (.95, 1.07), (1.95, 2.07)    # Brust- und Sturzriegel des unteren Giebelgeschosses
    pfosten = [(-.09, .09), (.75, .88), (1.62, 1.75), (2.47, 2.60)]
    for i, (xa, xb) in enumerate(pfosten):
        for s in ((1,) if i == 0 else (-1, 1)):
            gholz(b, CX + min(s * xa, s * xb), YA, CX + max(s * xa, s * xb), YB, G)
    for s in (-1, 1):
        def F(xa, xb, ya, yb):             # Gefach zwischen zwei Pfosten auf der Seite s
            return feld(CX + min(s * xa, s * xb), ya, CX + max(s * xa, s * xb), yb)
        for xa, xb in ((.09, .75), (.88, 1.62), (1.75, 2.47), (2.60, 3.6)):
            for ya, yb in (BR, STZ):
                gholz(b, CX + min(s * xa, s * xb), ya, CX + max(s * xa, s * xb), yb, G)
        wa, wb = (.88, 1.62) if art == 'hessen' else (.09, .75)
        blendfenster(b, CX + min(s * wa, s * wb), BR[1], CX + max(s * wa, s * wb), STZ[0], 2, 2, art='raff' if s < 0 else 'leer')
        if art == 'hessen':
            kurve(b, (CX + s * .09, 1.78), (CX + s * .72, YA), -s * .07, F(.09, .75, YA, YB), .15, ZS)
            kurve(b, (CX + s * .09, 1.80), (CX + s * .58, YB), s * .03, F(.09, .75, YA, YB), .12, ZS2)
            kurve(b, (CX + s * 1.25, BR[0]), (CX + s * .88, YA), s * .05, F(.88, 1.25, YA, BR[0]), .11, ZS)          # zwei Viertelbögen unter dem Fenster, die sich an einem kurzen Stiel treffen
            kurve(b, (CX + s * 1.25, BR[0]), (CX + s * 1.62, YA), -s * .05, F(1.25, 1.62, YA, BR[0]), .11, ZS2)
            strebe(b, (CX + s * 1.75, 1.60), (CX + s * 2.44, YA), F(1.75, 2.47, YA, YB), .13, ZS)
        elif art == 'stock':
            gholz(b, CX + min(s * .37, s * .47), YA, CX + max(s * .37, s * .47), BR[0], G)
            gholz(b, CX + min(s * 1.20, s * 1.30), YA, CX + max(s * 1.20, s * 1.30), YB, G, z=ZB + .003)
            strebe(b, (CX + s * 1.75, YA), (CX + s * 2.47, BR[0]), F(1.75, 2.47, YA, BR[0]), .12, ZS)
        else:
            schw = .07 if art == 'elsass' else 0.
            kreuz(b, CX + min(s * .09, s * .75), YA, CX + max(s * .09, s * .75), BR[0], geschweift=schw)
            strebe(b, (CX + s * 1.56, YA), (CX + s * .88, 1.93), F(.88, 1.62, YA, YB), .14, ZS)      # Fußstreben zu den Fensterpfosten, kurze Streben außen
            strebe(b, (CX + s * 1.75, YA), (CX + s * 2.47, BR[0]), F(1.75, 2.47, YA, BR[0]), .12, ZS)
    # oberes Giebelgeschoss: Ladeluke zwischen zwei Pfosten, darüber Hahnenbalken und Firstpfosten
    YC, YL = YB + .18, 3.50
    if art == 'stock':
        b.flaeche([(x, y, .012) for x, y in schnitt(eck(0, YC, BK, HK), G)], 'luke')      # senkrechte Bretter bis in die Spitze
    for s in (-1, 1):
        gholz(b, CX + min(s * .36, s * .49), YC, CX + max(s * .36, s * .49), HK if art != 'stock' else YL + .12, G, z=ZB if art != 'stock' else .034)
        if art == 'stock':
            continue
        gholz(b, CX + min(s * .49, s * 2), YC + .52, CX + max(s * .49, s * 2), YC + .63, G)
        strebe(b, (CX + s * 1.15, YC), (CX + s * .49, YC + .50), [*G, *feld(CX + min(s * .49, s * 2), YC, CX + max(s * .49, s * 2), YC + .52)], .11, ZS)
    gholz(b, CX - .36, YL, CX + .36, YL + .12, G, z=ZB if art != 'stock' else .031)
    if art != 'stock':
        gholz(b, CX - .065, YL + .12, CX + .065, HK, G)
    b.viereck((CX - .36, YC, .016), (CX + .36, YC, .016), (CX + .36, YL, .016), (CX - .36, YL, .016), 'luke')    # Ladeluke aus Bohlen
    b.quader(CX - .012, YC, .016, CX + .012, YL, .024, 'dunkel', ohne='hou')
    if art == 'stock':                     # Kranbalken mit kleinem Schutzdach über der Luke
        b.quader(CX - .08, YL + .14, 0, CX + .08, YL + .30, .85, bmat(90), ohne='h')
        b.quader(CX - .012, YL - .08, .70, CX + .012, YL + .14, .74, 'eisen', ohne='o')
        for s in (-1, 1):
            nflaeche(b, [(CX, YL + .62, 0), (CX, YL + .62, .98), (CX + s * .42, YL + .32, .98), (CX + s * .42, YL + .32, 0)], 'firstz', (s * .6, .8, 0))
            nflaeche(b, [(CX, YL + .62, 0), (CX, YL + .62, .98), (CX + s * .42, YL + .32, .98), (CX + s * .42, YL + .32, 0)], bmat(0), (-s * .6, -.8, 0))
    return b


for art in ('franken', 'elsass', 'hessen', 'stock'):
    fachwerkgiebel('krone_' + art[:2], art, gewicht=1)

b = K.teil('krone_sf', 'krone', breite=BK, gleich=1, rundum=1, nur='giebel', gewicht=1)                  # verschieferter Giebel: weiße Ortgangbretter, Fenster und Zierrauten. Den Schiefer selbst zeigt die Wand dahinter, darum passt er immer zur Wand darunter
giebelrand(b, 'rahmen', rd=.15, z=.075)
holz(b, eck(0, -.004, BK, .13), .065, 'rahmen', DACHLINIE)
for x0, y0, x1, y1, g_ in ((CX - 1.35, .95, CX - .35, 1.95, 'raff'), (CX + .35, .95, CX + 1.35, 1.95, 'raff'), (CX - .32, 2.75, CX + .32, 3.45, 'leer')):
    blendfenster(b, x0, y0, x1, y1, 4 if x1 - x0 > .8 else 2, 2, art=g_)
    b.quader(x0 - .09, y0 - .085, 0, x1 + .09, y0 - .026, .075, 'rahmen', ohne='h')
    b.quader(x0 - .09, y1 + .026, 0, x1 + .09, y1 + .095, .080, 'rahmen', ohne='h')
    zierfeld(b, x1 - x0 + .1, y0 - .43, y0 - .13, x=(x0 + x1) / 2)

# Zwerchhaus: Giebelhäuschen in der Flucht der Fassade mit eigenem Satteldach, das ins Hauptdach läuft; im Giebel Ladeluke und Kranbalken. Wird gereiht (reihen=1), eines je Stück
YF, UZ, VZ, VW = HZ + HG2, .22, .16, .006    # First, seitlicher Überstand des Dächleins, Überstand vorn; VW: so weit steht das ganze Häuschen vor der Hauswand, die dahinter weiterläuft (in einer Ebene flimmerten beide)


def richtig(p):
    """Vieleck gegen den Uhrzeigersinn"""
    return p if sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) > 0 else p[::-1]


b = vorlage('zw_dach')                     # rechte Hälfte: Ziegel, First, Ortgangbrett, Untersicht, verschieferte Wange. Die linke ist ihr Spiegelbild
x, xe, ye = CZ + HWZ, CZ + HWZ + UZ, HZ - UZ * TAN + .04
nflaeche(b, [(xe, ye, VZ), (CZ, YF + .04, VZ), (CZ, YF + .04, -YF / TAN - .3), (xe, ye, -ye / TAN - .3)], 'pfannez', (SIN, COS, 0))
nflaeche(b, [(xe, ye - .05, VZ), (x - .02, HZ - .01, VZ), (x - .02, HZ - .01, -HZ / TAN), (xe, ye - .05, -ye / TAN)], 'putzw', (-SIN, -COS, 0))      # Untersicht des Überstands, verputzt: als dunkles Holz sah sie wie ein schwarzer Keil neben dem Häuschen aus
nflaeche(b, [(xe, ye - .05, VZ), (xe, ye, VZ), (xe, ye, -ye / TAN - .1), (xe, ye - .05, -ye / TAN - .1)], bmat(0), (1, 0, 0))
holz(b, richtig([(xe + .012, ye - .13), (xe + .012, ye + .012), (CZ - .002, YF + .075), (CZ - .002, YF - .10)]), VZ + .022, bmat(-NEIG), z0=VZ - .03)      # Ortgangbrett schließt den Überstand nach vorn
nflaeche(b, [(x, -.1, VW), (x, HZ - .3, -HZ / TAN - .25), (x, HZ, -HZ / TAN - .25), (x, HZ, VW)], 'schieferk', (1, 0, 0))
for i in range(2):                         # Firstziegel: halbrund, hier die rechte Hälfte
    w0, w1 = math.radians(90 - 48 * i), math.radians(90 - 48 * (i + 1))
    nflaeche(b, [(CZ + .125 * math.cos(w0), YF - .045 + .125 * math.sin(w0), VZ + .03), (CZ + .125 * math.cos(w1), YF - .045 + .125 * math.sin(w1), VZ + .03), (CZ + .125 * math.cos(w1), YF - .045 + .125 * math.sin(w1), -YF / TAN - .2), (CZ + .125 * math.cos(w0), YF - .045 + .125 * math.sin(w0), -YF / TAN - .2)], 'firstz', (math.cos((w0 + w1) / 2), math.sin((w0 + w1) / 2), 0))
nflaeche(b, [(CZ, YF - .045, VZ + .03), *[(CZ + .125 * math.cos(math.radians(90 - 48 * i)), YF - .045 + .125 * math.sin(math.radians(90 - 48 * i)), VZ + .03) for i in range(3)]], 'firstz', (0, 0, 1))

b = K.teil('krone_zwerch', 'krone', breite=BZ, reihen=1, gewicht=1, kernton='#a89c86', kern=[[round(CZ - HWZ, 3), 0], [round(CZ + HWZ, 3), 0], [round(CZ + HWZ, 3), HZ], [round(CZ, 3), round(HZ + HG2, 3)], [round(CZ - HWZ, 3), HZ]])      # kern: einfacher Körper für die Ferne
leihe(b, 'zw_dach'), leihe(b, 'zw_dach', dx=2 * CZ, spiegel=True)
b.flaeche([(CZ - HWZ, 0, 0), (CZ + HWZ, 0, 0), (CZ + HWZ, HZ, 0), (CZ, HZ + HG2, 0), (CZ - HWZ, HZ, 0)], 'putzw')
lang(b, CZ - HWZ, CZ + HWZ, 0, .18, ohne='uo')
lang(b, CZ - HWZ, CZ + HWZ, HZ - .16, HZ, ohne='o', runter=True)
for xa, xb in ((-HWZ, -HWZ + .14), (-.66, -.54), (.54, .66), (HWZ - .14, HWZ)):
    pf(b, CZ + xa, CZ + xb, .18, HZ - .16, fest='l' if xa == -HWZ else 'r' if xb == HWZ else '')
for xa, xb in ((-HWZ + .14, -.66), (-.54, .54), (.66, HWZ - .14)):
    rg(b, CZ + xa, CZ + xb, .70, .81)
for s in (-1, 1):                          # zwei kleine Fenster nebeneinander
    blendfenster(b, CZ + min(s * .05, s * .51), .84, CZ + max(s * .05, s * .51), HZ - .19, 2, 2, rb=.045, art='raff' if s > 0 else 'leer')
pf(b, CZ - .05, CZ + .05, .81, HZ - .16)
for s in (-1, 1):
    strebe(b, (CZ + s * (HWZ - .14), .18), (CZ + s * .66, .70), feld(CZ + min(s * .66, s * (HWZ - .14)), .18, CZ + max(s * .66, s * (HWZ - .14)), .70), .11, ZS)
kreuz(b, CZ - .54, .18, CZ + .54, .70, .11)
dz = .16 / SIN
GZ = [(TAN, -1, TAN * (CZ - HWZ + dz) - HZ), (-TAN, -1, -TAN * (CZ + HWZ - dz) - HZ)]
for s in (-1, 1):
    holz(b, eck(CZ + min(s * .27, s * .38), HZ - .2, CZ + max(s * .27, s * .38), HZ + HG2), ZB, bmat(90), [*GZ, (0, 1, HZ)])
holz(b, eck(CZ - 1.6, HZ + .78, CZ + 1.6, HZ + .89), ZB + .006, bmat(0), GZ, naht=[(0, 1, HZ + .89)])
b.viereck((CZ - .27, HZ, .014), (CZ + .27, HZ, .014), (CZ + .27, HZ + .78, .014), (CZ - .27, HZ + .78, .014), 'luke')
b.quader(CZ - .07, HZ + .92, 0, CZ + .07, HZ + 1.06, .75, bmat(90), ohne='h')        # Kranbalken
b.quader(CZ - .012, HZ + .74, .62, CZ + .012, HZ + .92, .66, 'eisen', ohne='o')
b.v[:] = [(x, y, z + VW) if z > -1e-6 else (x, y, z) for x, y, z in b.v]

# ---------- Dach ----------
b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg', kernton='#8f6552')          # gemauerter Kamin mit Abdeckplatte und zwei Tonhauben
b.quader(-.27, -.8, -.27, .27, 1.45, .27, 'klinker', ohne='uo')
b.quader(-.33, 1.45, -.33, .33, 1.53, .33, 'stein')
b.quader(-.29, 1.528, -.20, .29, 1.545, .20, 'russ', ohne='u')                   # Rußfahne auf der Platte um die Rohre
for x in (-.12, .12):
    b.dreh([(.088, 1.525), (.078, 1.78), (.100, 1.80), (.100, 1.86), (.072, 1.872)], x, 0, 8, 'ton')      # offenes Tonrohr mit Wulst, innen verrußt
    b.dreh([(.0735, 1.874), (.062, 1.86), (.060, 1.70), (.0, 1.69)], x, 0, 8, 'russ')

# Schleppgaube: Ursprung auf der Dachfläche, Front knapp davor, der Körper läuft ins Dach
GW, ZF, GT = 1.24, .26, math.tan(math.radians(26))
YR = -TAN * ZF
YTG = YR + 1.20
ZBG = -(YTG + GT * ZF) / (TAN - GT)
YBG = -TAN * ZBG
FW, FH, FY = .80, .78, YR + .24
LG = [(-FW / 2, FY), (FW / 2, FY), (FW / 2, FY + FH), (-FW / 2, FY + FH)]
DX, DZ = GW / 2 + .10, ZF + .15
Y0 = YTG + .03 - .15 * GT
b = vorlage('gaube_front')
for x0, x1, y0, y1 in ((-GW / 2, -FW / 2, YR - .12, YTG), (FW / 2, GW / 2, YR - .12, YTG), (-FW / 2, FW / 2, YR - .12, FY), (-FW / 2, FW / 2, FY + FH, YTG)):
    b.viereck((x0, y0, ZF), (x1, y0, ZF), (x1, y1, ZF), (x0, y1, ZF), 'gbs' if x1 - x0 < .3 else 'gbw')
b.zug([(.035, ZF), (.035, ZF + .018), (0, ZF + .018), (0, ZF - .04)], LG, 'rahmen')
b.scheibe(LG, ZF - .042, scheibe_mat('gl_gaube', 'raff', -FW / 2, FY, FW / 2, FY + FH))
b.zug([(0, ZF - .015), (-.045, ZF - .015), (-.045, ZF - .042)], LG, 'rahmen')
b.quader(-.028, FY, ZF - .042, .028, FY + FH, ZF - .008, 'rahmen', ohne='hou')
b.viereck(*[(x, y, ZF - .030) for x, y in eck(-FW / 2 + .04, FY + FH / 2 - .012, FW / 2 - .04, FY + FH / 2 + .012)], 'rahmen')
b.viereck((-DX, Y0 - .07, DZ), (DX, Y0 - .07, DZ), (DX, Y0, DZ), (-DX, Y0, DZ), 'gbw')                             # Traufbrett
b.viereck((DX, Y0 - .07, DZ), (-DX, Y0 - .07, DZ), (-DX, YTG - .04, ZF), (DX, YTG - .04, ZF), 'gbw')               # Untersicht vorn
for s in (-1, 1):
    nflaeche(b, [(s * DX, Y0 - .07, DZ), (s * DX, YBG - .03, ZBG - .04), (s * DX, YBG + .04, ZBG - .04), (s * DX, Y0, DZ)], 'gbw', (s, 0, 0))
    nflaeche(b, [(s * GW / 2, YTG - .04, ZF), (s * DX, YTG - .04, ZF), (s * DX, YBG - .03, ZBG - .04), (s * GW / 2, YBG - .03, ZBG - .04)], 'gbw', (0, -1, .3))      # Untersicht an der Seite: ohne sie blitzte der Himmel zwischen Wange und Dach durch
x = GW / 2
dreieck = [(x, YR - .12, ZF), (x, YBG - .6, ZBG), (x, YBG, ZBG), (x, YTG, ZF)]
b = vorlage('wange_sf')
nflaeche(b, dreieck, 'schieferk', (1, 0, 0))
b = vorlage('wange_fw')                    # Wange in Fachwerk: Eckpfosten, Rähm unter dem Dach, ein Riegel
nflaeche(b, dreieck, 'putzw', (1, 0, 0))
oben = lambda z_: YTG - (z_ - ZF) * GT      # Oberkante der Wange
for q in ([(ZF, YR - .12), (ZF, oben(ZF)), (ZF - .11, oben(ZF - .11)), (ZF - .11, YR + .02)], [(ZF - .11, oben(ZF - .11) - .12), (ZF - .11, oben(ZF - .11)), (ZBG, oben(ZBG)), (ZBG, oben(ZBG) - .12)], [(ZF - .11, YR + .56), (ZF - .11, YR + .65), (-(YR + .65) / TAN - .1, YR + .65), (-(YR + .56) / TAN - .1, YR + .56)]):
    nflaeche(b, [(x + .014, y_, z_) for z_, y_ in q], 'gbs', (1, 0, 0))
for name, decke, wange in (('dach_gaube', 'dachg', 'wange_fw'), ('dach_gaube_pf', 'pfanneg', 'wange_sf'), ('dach_gaube_sf', 'schieferd', 'wange_sf')):
    b = K.teil(name, 'dach', art='gaube', gewicht=1, dachton=0 if name == 'dach_gaube_sf' else 1, neigung=NEIG, kernton='#85725f' if name == 'dach_gaube' else '#55585c', kern=[[-GW / 2, 0], [GW / 2, 0], [GW / 2, round(YTG, 3)], [-GW / 2, round(YTG, 3)]])    # kern: der Umriss, den die Karte in der Ferne zeichnet
    b.viereck((-DX, Y0, DZ), (DX, Y0, DZ), (DX, YBG + .04, ZBG - .04), (-DX, YBG + .04, ZBG - .04), decke)
    leihe(b, 'gaube_front'), leihe(b, wange), leihe(b, wange, spiegel=True)

FERN = ''

# ---------- Anbauten ----------
b = K.teil('anbau_fallrohr', 'anbau', platz='rand', dehnen=1, anteil=.6, traufe=1)            # Fallrohr mit Schellen, auf die Wandhöhe gedehnt
for w0, w1 in ((-90, -30), (-30, 30), (30, 90)):
    P = lambda w, y: (.045 * math.sin(math.radians(w)), y, .075 + .045 * math.cos(math.radians(w)))
    b.viereck(P(w0, 0), P(w1, 0), P(w1, 3), P(w0, 3), 'zink', [(20 + (w0 + 90) * .0008, 0), (20 + (w1 + 90) * .0008, 0), (20 + (w1 + 90) * .0008, 3), (20 + (w0 + 90) * .0008, 3)])
for y in (.35, 1.6, 2.75):
    b.quader(-.054, y, .0, .054, y + .03, .130, 'zink', ohne='h')


def ranke(b, pkt, d, z0=.008, mat='eisen'):
    """Flaches Schmiedeeisen in der Ebene quer zur Wand: Punkte (z, y), Breite d, von beiden Seiten zu sehen"""
    n = len(pkt)
    nor = []
    for i in range(n):
        (za, ya), (zb, yb) = pkt[max(i - 1, 0)], pkt[min(i + 1, n - 1)]
        l = math.hypot(zb - za, yb - ya) or 1
        nor.append(((yb - ya) / l * d / 2, -(zb - za) / l * d / 2))
    for i in range(n - 1):
        (z1, y1), (z2, y2), (a1, b1), (a2, b2) = pkt[i], pkt[i + 1], nor[i], nor[i + 1]
        for s in (-1, 1):
            nflaeche(b, [(s * z0, y1 - b1, z1 - a1), (s * z0, y2 - b2, z2 - a2), (s * z0, y2 + b2, z2 + a2), (s * z0, y1 + b1, z1 + a1)], mat, (s, 0, 0))


spirale = lambda zm, ym, r0, r1, w0, w1, n=11: [(zm + (r0 + (r1 - r0) * i / n) * math.cos(math.radians(w0 + (w1 - w0) * i / n)), ym + (r0 + (r1 - r0) * i / n) * math.sin(math.radians(w0 + (w1 - w0) * i / n))) for i in range(n + 1)]
b = K.teil('anbau_schild', 'anbau', hoehe=2.72, anteil=.12)                      # Ausleger wie an alten Gasthöfen: langer schmiedeeiserner Arm mit Ranken, am Ende ein Blattkranz mit vergoldeter Krone (kein Name, keine Marke)
b.quader(-.014, 0, 0, .014, .030, 1.16, 'eisen', ohne='h')
b.quader(-.014, -.52, 0, .014, .10, .028, 'eisen', ohne='h')
ranke(b, [(.02, -.48), (.10, -.44), (.22, -.32), (.36, -.16), (.50, -.05), (.62, .0)], .030)
ranke(b, spirale(.19, -.13, .115, .018, 200, -330), .018)
ranke(b, spirale(.44, .115, .095, .016, 260, -240), .018)
ranke(b, spirale(.17, .125, .100, .016, -80, 420), .018)
ranke(b, [(.62, .03), (.74, .17), (.90, .22), (1.04, .17), (1.13, .06), (1.16, .02)], .022)
ZK, YK, n = .90, -.30, 14
b.quader(-.006, YK + .235, ZK - .006, .006, 0, ZK + .006, 'eisen', ohne='ou')
ranke(b, [(ZK + .222 * math.cos(2 * math.pi * i / n), YK + .222 * math.sin(2 * math.pi * i / n)) for i in range(n + 1)], .034, .010)
for i in range(8):                         # Blätter außen am Kranz
    w = math.radians(45 * i + 22)
    if i in (1,):
        continue
    ranke(b, [(ZK + r * math.cos(w), YK + r * math.sin(w)) for r in (.235, .285)], .050, .009, 'gold' if i % 2 else 'eisen')
for s in (-1, 1):
    nflaeche(b, [(s * .014, YK - .10, ZK - .12), (s * .014, YK - .10, ZK + .12), (s * .014, YK - .03, ZK + .13), (s * .014, YK - .03, ZK - .13)], 'gold', (s, 0, 0))
    for z0, zm, z1, hoch in ((-.13, -.15, -.045, .09), (-.045, 0, .045, .13), (.045, .15, .13, .09)):
        nflaeche(b, [(s * .014, YK - .03, ZK + z0), (s * .014, YK - .03, ZK + z1), (s * .014, YK + hoch, ZK + zm)], 'gold', (s, 0, 0))

b = K.teil('anbau_lampe', 'anbau', hoehe=2.75, anteil=.07)                       # Wandlaterne an schmiedeeisernem Arm
b.quader(-.012, 0, 0, .012, .03, .42, 'eisen', ohne='h')
b.quader(-.012, -.22, 0, .012, -.19, .03, 'eisen', ohne='h')
nflaeche(b, [(-.012, -.19, .03), (-.012, -.21, .03), (-.012, 0, .40), (-.012, .0, .37)], 'eisen', (-1, 0, 0))
nflaeche(b, [(.012, -.19, .03), (.012, -.21, .03), (.012, 0, .40), (.012, .0, .37)], 'eisen', (1, 0, 0))
b.dreh([(.0, -.34), (.07, -.32), (.10, -.10), (.11, -.08), (.03, -.02), (.0, -.02)], 0, .40, 6, 'glas')
b.dreh([(.11, -.08), (.12, -.07), (.04, .0), (.0, .0)], 0, .40, 6, 'eisen')

# ---------- Kachelbare Flächen: eigene Dateien mit dem Vorsatz fachwerk_, damit sie mit keinem anderen Bausatz zusammenstoßen ----------
def kachel(schluessel, tex, breite, n=1024, hell=None, satt=1., farbe=None, orm=False, kontrast=1., relief=1., guete=92):
    """relief: Stärke des Reliefs aus dem Foto (0 = glatt); guete: Bildgüte der Normalen"""
    name = 'fachwerk_' + schluessel
    lin = von_srgb(lade(K._tex(tex, 'color'), n)[:, :, :3])
    if hell:
        lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
    if kontrast != 1:                      # Flecken und Adern des Fotos dämpfen: Abstand zur mittleren Farbe verkleinern
        m = lin.reshape(-1, 3).mean(0)
        s = lin @ np.array((.3, .59, .11), np.float32) / max(float(m @ np.array((.3, .59, .11))), 1e-4)
        tief, hoch = kontrast if isinstance(kontrast, tuple) else (kontrast, kontrast)      # dunkle und helle Seite getrennt: einzelne schwarze Ziegel sähen auf großen Dächern wie ein Punktmuster aus
        lin = lin * (np.clip(1 + (s - 1) * np.where(s < 1, tief, hoch), .02, None) / np.maximum(s, .02))[:, :, None] if isinstance(kontrast, tuple) else np.clip(m + (lin - m) * kontrast, 0, None)
    if satt != 1:
        g = lin.mean(2, keepdims=True)
        lin = g + (lin - g) * satt
    if farbe:
        lin = lin * np.array(farbe, np.float32)
    c = nach_srgb(lin)
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    e = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'breite': breite}
    pn = K._tex(tex, 'normal')
    if pn:
        nm = lade(pn, n, True)[:, :, :3] * 2 - 1
        nm[:, :, :2] *= relief
        nm /= np.maximum(np.linalg.norm(nm, axis=2, keepdims=True), 1e-4)
        schreibe(os.path.join(K.aus, name + '_n.webp'), nm * .5 + .5, guete)
        e['n'] = name + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        pa, pr = K._tex(tex, 'ao'), K._tex(tex, 'rough')
        if pa:
            o[:, :, 0] = lade(pa, n, True)[:, :, 0]
        if pr:
            o[:, :, 1] = lade(pr, n, True)[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, name + '_orm.webp'), o, 90)
        e['orm'] = name + '_orm.webp'
    K.kacheln[schluessel] = e


if PROBE in (None, '3'):
    kachel('wand', 'kalkputz', 2.4)                                                # glatter alter Kalkputz der Gefache, fast farblos: die Hausfarbe kommt von der Seite
    kachel('stein', 'sandstone_blocks_08', 2.3, hell=.72, satt=.55, kontrast=1.5, relief=1.3)  # glatte Sandsteinquader fürs Erdgeschoss
    kachel('dach', 'biberschwanz', 2.7, orm=True, farbe=(.96, .94, .94), kontrast=(1.15, 1.9), guete=86)             # Biberschwänze, von Ziegel zu Ziegel anders gebrannt
    kachel('pfanne', 'hohlpfanne', 2.35, orm=True, guete=86)                       # Hohlpfannen: Niedersachsen, Harz, Westfalen
    kachel('schiefer', 'schuppenschiefer', 3.0, orm=True, guete=88)                # Altdeutsche Deckung: Dach und Wandbehang
    K.kacheln['schieferwand'] = dict(K.kacheln['schiefer'], breite=2.4)
    K.kacheln['schieferwand'].pop('orm', None)
    kachel('backstein', 'backstein', 1.6, guete=80)                                # Ausfachung in Backstein: Heide, Weser, Altmark; Steine Farbton 17 bis 21, Sättigung 14 bis 44 %, Fuge beige (gemessen in Quedlinburg und Celle)

# ---------- Regeln ----------
# abplatzen unter 0: bei genau 0 setzt die Karte neben Fensterbänken noch einzelne ziegelrote Flecken, auch auf Schiefer
WETTER = {'abplatzen': -.6, 'feucht': .3, 'algen': .2, 'flecken': .3, 'laufspuren': .25}
STEIN = {'name': 'stein', 'kachel': 'stein', 'nur': 'eg', 'abplatzen': -.6, 'feucht': .45, 'algen': .3, 'flecken': .5, 'farben': ['#c6b4a2', '#bca794', '#bd968a', '#b5a79c', '#c3a992']}      # gemessen in Marburg: Farbton 29 bis 32, Helligkeit 113 bis 135
SCHIEFER = {'name': 'schiefer', 'kachel': 'schieferwand', 'rau': .66, 'abplatzen': -.6, 'feucht': .1, 'algen': .1, 'flecken': .2, 'farben': ['#ffffff', '#f1f2f5', '#e4e7ec'], 'familien': ['schiefer'], 'eg': 'stein', 'egAnteil': .6}
BRANDSCHIEFER = {**{k: v for k, v in SCHIEFER.items() if k not in ('familien', 'eg', 'egAnteil')}, 'nur': 'eg', 'gewicht': 0}      # nur für die Brandwände zum niedrigeren Nachbarn
WEISS = ['#f1ece0', '#ece5d3', '#f4f1e8', '#efe6d2', '#f2eee2', '#e8dfc8', '#eae2cf']
OCKER = ['#dccb9f', '#d6c08c', '#e3d9c2', '#cfbc8e', '#e2d0a8']      # Rothenburg: Farbton 42 bis 49, Sättigung 25 bis 36 %
# Holz, gemessen an Fotos: Rothenburg dunkles warmes Braun (24/51/42), Celle rotbraun (20/30/110 und 19/40/62), Quedlinburg fast schwarz (300/4/46), Monschau Ochsenblut (Farbton 4, 34 %), Freudenberg Schwarz
BRAUN = ['#4a3020', '#5a3a26', '#3f2a1d', '#65432c', '#523626', '#4a3020', '#6e4a31', '#5a3a26', '#46301f', '#6b6056']      # Grau nur als Ausnahme
DUNKEL = ['#40342e', '#302a28', '#4b382c', '#70443a', '#7d4c42', '#463931', '#543f30', '#683c34']
GRAU = ['#7d553f', '#573525', '#6e4632', '#66432f', '#2e2825', '#332e2b', '#26221f', '#3a322d', '#4b4640', '#55504a', '#5f5a52', '#43403c']      # je ein Drittel braun, schwarz und grau
BACKSTEIN = {'name': 'backstein', 'kachel': 'backstein', **WETTER, 'farben': ['#ffffff', '#f3e9e2', '#e9dcd3', '#fbeee4'], 'gewicht': .45}
RAND = .075                                # Abstand der Felder von der Hauskante: zwischen zwei Häusern bleiben .55 davon, gerade so viel, wie die Karte braucht, um Rahmenfelder lückenlos aneinander zu setzen; die schrägen Flanken decken ihn zu


def regeln(holz_, putz_, wand, akzent, dach, egAnteil=.4, **anders):
    """holz_, putz_: Gewicht der Häuser, deren Fachwerk bis auf den Sockel reicht, und derer mit gemauertem Erdgeschoss (davon egAnteil aus Sandstein, der Rest verputzt)"""
    r = {
        'feld': [1.75, 2.35], 'geschoss': GH, 'erdgeschoss': EH, 'rand': RAND,
        'wand': {'name': 'putz', 'kachel': 'wand', **WETTER, 'gewicht': putz_, 'eg': 'stein', 'egAnteil': egAnteil},
        'waende': [{'name': 'holz', 'kachel': 'wand', **WETTER, 'gewicht': holz_}, STEIN],
        'farben': {'wand': wand, 'akzent': akzent},
        'dach': {'form': 'sattel', 'neigung': NEIG, 'hochMax': 10.5, 'giebelfenster': 0, 'ueberstand': UEBER, 'ortgang': .28, 'kachel': 'dach', 'farbe': '#ffffff', 'rinne': '#7d8285', 'kamine': .9, 'gauben': {'anteil': .3, 'abstand': 3.2, 'hoch': .32}, **dach},
        'haus': {'breite': [5.5, 10.5], 'traufsprung': 1.4},                    # bis 13,6 m bleibt eine Giebelfront ein Haus mit einem Giebel
        'vorkrag': {'anteil': .6, 'tiefe': KT, 'ab': 1, 'max': 2},
        'balkon': 0, 'edel': .8, 'band': 0, 'dg': 0, 'krone': 1, 'symmetrie': .8,      # edel: vier von fünf Häusern tragen im ersten Obergeschoss Zierfelder, die übrigen Geschosse sind schlicht
        'tueren': {'abstand': 9, 'mitte': .4, 'wand': 2.4}, 'hof': {'fenster': .65},
    }
    r.update(anders)
    return r


ZIEGEL = ['#f0d8cc', '#f6dccb', '#d8bfb2', '#bfa99d', '#e9cbb9', '#a99a91', '#f2cfba']      # frisch gedeckt bis alt und grau
ZIEGEL_ZWERCH = ['#f0d8cc', '#f6d4c2', '#ead0c2', '#f4dccf', '#eecbb8']             # nah beieinander: die gebackenen Ziegel der Zwerchhäuser nehmen die Dachfarbe des Hauses nicht an
K.regeln = regeln(.45, 1, OCKER + WEISS + OCKER + ['#e4d2ac', '#ead9b4'], BRAUN, {'zurStrasse': 1, 'farben': ZIEGEL})


# ---------- Probe: rohe Teile ohne Backen, Flächen ----------
def probe(pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien vor einer hellen Wand; Rahmenteile stehen Feld an Feld"""
    from mathutils import Vector
    sc = K.sc
    teile = [t for t in K.teile if (t.name in nur if nur else not t.name.startswith('v_'))]
    for v in VORLAGEN.values():
        v.ob = K._objekt(v, 0)
        v.ob.hide_render = True
    reihen = [[t for t in teile if t.rolle == 'og'], [t for t in teile if t.rolle == 'eg'], [t for t in teile if t.rolle == 'krone'], [t for t in teile if t.rolle not in ('og', 'eg', 'krone')]]
    y, xmax = 0., 1.
    for reihe in [r for r in reihen if r]:
        x, h = 0., 0.
        for t in reihe:
            lo, hi = t.grenzen()
            ob = K._objekt(t, 0)
            ob.location = (x - lo[0], 0, y - lo[1])
            zusatz(t, tuple(ob.location))
            x += hi[0] - lo[0] + (0 if t.meta.get('rahmen') else .5)
            h = max(h, hi[1] - lo[1])
        xmax, y = max(xmax, x), y + h + .7
    bm_ = bpy.data.meshes.new('wand')
    bm_.from_pydata([(-2, .5, -2), (xmax + 2, .5, -2), (xmax + 2, .5, y + 2), (-2, .5, y + 2)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new('wandp'); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.78, .72, .58, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9
    bm_.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new('wand', bm_))
    w = sc.world; w.use_nodes = True
    sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R_(46); sky.sun_rotation = R_(205); sky.sun_intensity = .35
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(xmax, y * 16 / 9) * 1.04
    richt = Vector((float(os.environ.get('RAMPE_BLICK', '.35')), -1, .18)).normalized()
    cam.location = Vector((xmax / 2, 0, y / 2 - .3)) + richt * 60
    cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.view_settings.exposure = -1.2
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print('Probe:', pfad)


def flaechen():
    """Druckt, wie viel Oberfläche jedes Teil und jedes Material in den Atlas bringt (mit der Dichte gewichtet), und die Dreiecke"""
    mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}
    jem, ges, dr = {}, 0., 0
    for t in K.teile:
        v, roh, gew = np.array(t.v, float), 0., 0.
        for idx, m, _ in t.f:
            q = v[idx]
            fl = sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2
            roh += fl; gew += fl * mi[m][1] ** 2
            jem[mi[m][0]] = jem.get(mi[m][0], 0.) + fl * mi[m][1] ** 2
        n = sum(len(f[0]) - 2 for f in t.f)
        ges += gew; dr += n
        print('  %-18s %6.1f m2  gewichtet %5.1f  %4d Dreiecke' % (t.name, roh, gew, n))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('%d Teile, %d Dreiecke, gewichtete Fläche %.1f m2: bei 65 %% Füllung %.0f Punkte je Meter im 2048er Atlas' % (len(K.teile), dr, ges, 2048 * math.sqrt(.65 / ges)))


flaechen()
if PROBE:
    if PROBE == '1' and len(a) > 2:
        probe(a[2], NUR.split(',') if NUR else None)
    sys.exit(0)

# Hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))


def backen():
    """Backt alle Teile als EIN Netz statt Teil für Teil: Blender richtet sonst für jedes Teil in jedem Durchgang die ganze Szene neu ein. Das Bild ist dasselbe, die Teile stehen ohnehin 9 m auseinander.
    Geliehene Vorlagen stehen beim Atlas nur als Schattenwerfer dabei, in der flachen Fernstufe werden sie mit abgebildet"""
    alt, netz0, glb0, eins = K._backe, K._netz, rampe.schreibe_glb, {}

    def loese():
        for o in eins.get('teile', ()):
            o.hide_render = False
        for o in eins.get('beiwerk', ()):
            bpy.data.objects.remove(o)
        if eins:
            bpy.data.objects.remove(eins['netz'])
        eins.clear()

    def verbinde(obs):
        for o in bpy.context.selected_objects:
            o.select_set(False)
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1:
            bpy.ops.object.join()
        return obs[0]

    def backe(art, bild, proben, obs, aktiv=None, **kw):
        if len(obs) < 2:
            return alt(art, bild, proben, obs, aktiv=aktiv, **kw)
        if eins.get('fuer') != bool(aktiv):    # erst der Atlas (alle Teile), dann die flache Fernstufe (nur Wandteile, von vorn auf ein Viereck)
            loese()
            nach, kopien, beiwerk = {b.ob.name: b for b in K.teile}, [], []
            for o in obs:
                c = o.copy()
                c.data = o.data.copy()
                K.sc.collection.objects.link(c)
                kopien.append(c)
                beiwerk += zusatz(nach[o.name], tuple(o.location))
            netz = verbinde(kopien + (beiwerk if aktiv else []))
            eins.update(fuer=bool(aktiv), netz=netz, teile=list(obs), beiwerk=[] if aktiv else beiwerk)
            for o in obs:
                o.hide_render = True
        return alt(art, bild, proben, [eins['netz']], aktiv=aktiv, **kw)

    def netz(b):
        z = zusatz(b, tuple(b.ob.location))
        if z:
            verbinde([b.ob] + z)
        return netz0(b)
    K._backe, K._netz = backe, netz
    rampe.schreibe_glb = lambda pfad, teile: glb0(pfad, [t for t in teile if not t['name'].startswith('v_')])      # die Vorlagen selbst braucht die Karte nicht
    K.fertig(None)
    K._backe, K._netz, rampe.schreibe_glb = alt, netz0, glb0
    loese()


backen()


def saeume():
    """Fernstufe: wo die Farbmaske von Putz (halb) zu Holz (ganz) oder zu ungefärbten Teilen (null) übergeht, färbt die Karte nicht ein, das helle Grundbild leuchtet als weißer Saum um Balken, Läden und Türen.
    Darum wird das Grundbild genau auf diesen Übergängen dunkel: aus dem Saum wird die Schattenfuge zwischen Holz und Putz"""
    for endung, guete in (('', 88), ('_k', 86)):
        p = os.path.join(K.aus, 'fachwerk_fc%s.webp' % endung)
        c, m = lade(p).copy(), lade(os.path.join(K.aus, 'fachwerk_form%s.webp' % endung), None, True)[:, :, 2]
        da = c[:, :, 3] > .5
        rand = np.zeros(m.shape, bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                rand |= (np.abs(m - np.roll(m, (dy, dx), (0, 1))) > .2) & np.roll(da, (dy, dx), (0, 1))
        k = np.maximum(np.clip(np.minimum(np.minimum(m, np.abs(m - .5)), np.abs(1 - m)) * 5, 0, 1), rand) * da
        c[:, :, :3] = nach_srgb(von_srgb(c[:, :, :3]) * (1 - .68 * k)[:, :, None])
        schreibe(p, c, guete)


saeume()


# ---------- Spielarten: dieselben Teile und Bilder (fachwerk.glb), andere Auswahl, Gewichte und Regeln ----------
os.replace(os.path.join(K.aus, 'fachwerk.json'), os.path.join(K.aus, 'fachwerk_alle.json'))
ALLE = json.load(open(os.path.join(K.aus, 'fachwerk_alle.json'), encoding='utf-8'))
ALLE['teile'] = [t for t in ALLE['teile'] if not t['name'].startswith('v_')]
for t in ALLE['teile']:                    # Maß, nach dem die Karte setzt: ohne die schrägen Flanken, die über den Rand hinausreichen dürfen. Mit ihnen gerechnet blieben zwischen den Feldern Lücken
    if t.get('rahmen') or t['rolle'] == 'ecke':
        x = BF / 2 + .008 if t.get('rahmen') else EB        # 8 mm mehr: so überlappen sich die flachen Bilder der Fernstufe, sonst blitzt der Putz durch die Naht
        t['kasten'][0], t['kasten'][3] = -x, x
MASSIV = ['eg_tuer', 'eg_fenster', 'eg_fenster_b', 'eg_fenster_blumen', 'eg_tor']
HOLZEG = ['eg_fw_fenster', 'eg_fw_fenster_b', 'eg_fw_fenster_c', 'eg_fw_tuer']
LAEDEN = {'de': (['brot', 'buecher', 'blumen', 'cafe', 'konditorei', 'schreibwaren'], ['wein', 'antik', 'gast', 'geschenke']), 'fr': (['cafe', 'confiserie', 'souvenirs', 'restaurant', 'boulangerie', 'librairie', 'fleurs'], ['winstub', 'the'])}
IMMER = ['sockel', 'kragband', 'dach_kamin']
# Felder je Familie. Ein Haus bleibt bei einer Familie, jedes Feld wird daraus einzeln gewählt und links wie rechts gespiegelt
FRANKEN = [('og_fr_a', 3), ('og_fr_b', 2.4), ('og_fr_c', 1.8), ('og_mann', 1.6)]
FRANKEN_T = [('og_ft_a', 3), ('og_ft_b', 2.4), ('og_ft_c', 1.8), ('og_mann_b', 1.6)]
MANN = [('og_mann', 3), ('og_mann_b', 2), ('og_sl_a', 1.6), ('og_sl_zw', 1.6), ('og_sl_fuss', 1.2)]
SCHLICHT = [('og_sl_a', 3), ('og_sl_fuss', 2), ('og_sl_zw', 2.2), ('og_sl_lang', 1.6)]
HESSEN = [('og_he_mann', 3), ('og_he_mann_b', 2), ('og_sl_zw', 2), ('og_sl_a', 1.2)]
HESSEN_B = [('og_sl_zw', 3), ('og_he_mann', 2), ('og_sl_fuss', 1.6), ('og_he_mann_b', 1.4)]
STOCK = [('og_st_a', 3), ('og_st_b', 2.4), ('og_st_zw', 2.4), ('og_st_c', 1.8)]
STOCK_B = [('og_st_zw', 3), ('og_st_c', 2.4), ('og_st_b', 2), ('og_st_a', 1.6)]
Z_KREUZ = [('og_z_kreuz', 3), ('og_z_kreuz_m', 2.4), ('og_z_kreuz_zw', 2), ('og_mann', 1.4)]
Z_RAUTE = [('og_z_raute', 3), ('og_z_raute_zw', 2.4), ('og_mann_b', 2), ('og_sl_fuss', 1.2)]
Z_SCHWEIF = [('og_z_schweif', 3), ('og_z_schweif_zw', 2.4), ('og_mann_b', 2), ('og_he_b', 1.2)]
Z_HESSEN = [('og_he_b', 3), ('og_he_c', 2.4), ('og_z_schweif_zw', 1.6), ('og_he_mann', 1.8)]
Z_ROSE = [('og_st_rose', 3), ('og_st_rose_zw', 2.4), ('og_st_b', 1.6), ('og_st_c', 1.2)]
Z_STOCK = [('og_st_kreuz', 3), ('og_st_kreuz_zw', 2.4), ('og_st_a', 1.6), ('og_st_b', 1.4)]


def spielart(name, familien, zier, kronen, regeln_, kacheln, tueren, gaube='dach_gaube', sprache='de', ausleger=.12):
    """familien: {Familie: (Faktor, Felder)}, zier: dasselbe für das erste Obergeschoss; kronen: {Teil: {Angaben}}; tueren: Farben der Haustüren (Endung der Teile b grün, c türkis, d rotbraun)"""
    nach = {t['name']: t for t in ALLE['teile']}
    mit_schiefer, holzfam = 'schiefer' in familien, [f for f in familien if f != 'schiefer']
    regeln_['waende'][0]['familien'] = holzfam + list(zier)
    teile = []
    for f, (faktor, felder) in familien.items():
        teile += [dict(nach[n], familie=f, gewicht=round(g * faktor, 3)) for n, g in felder]
    for f, (faktor, felder) in zier.items():
        teile += [dict(nach[n], familie=f, gewicht=round(g * faktor, 3), edel=1) for n, g in felder]
    teile += [dict(nach[n], waende=['putz', 'schiefer']) for n in MASSIV + ['eg_tuer_' + e for e in tueren]]
    teile += [dict(nach[n], waende=['holz', 'backstein']) for n in HOLZEG + ['eg_fw_tuer_' + e for e in tueren]]
    teile += [dict(nach['eg_laden_' + n], waende=['putz', 'schiefer']) for n in LAEDEN[sprache][0]] + [dict(nach['eg_fw_laden_' + n], waende=['holz', 'backstein']) for n in LAEDEN[sprache][1]]
    teile += [dict(nach['sims'], waende=['putz', 'holz', 'backstein'])] + ([nach['sims_w']] if mit_schiefer else [])
    # Eckständer: 'ecke' läuft durch alle Geschosse, passt also nur an Häuser ohne gemauertes Erdgeschoss. 'ecke_og' beginnt erst über dem Erdgeschoss
    teile += [dict(nach['ecke'], waende=['holz', 'backstein']), dict(nach['ecke'], rolle='ecke_og', waende=['putz'], familien=holzfam)]
    teile += [dict(nach[n], **anders) for n, anders in kronen.items()]
    teile += [nach[n] for n in IMMER] + [dict(nach[gaube], **({'waende': ['putz']} if 'kacheln' in regeln_['dach'] else {}))]      # wo Ziegel und Schiefer sich mischen, stehen Gauben nur auf Ziegeldächern
    alle = list(familien)                  # Ausleger und Laterne nie am selben Haus: beide sitzen an der Feldgrenze und steckten sonst ineinander
    teile += [dict(nach['anbau_schild'], familien=alle[::2], anteil=ausleger), dict(nach['anbau_lampe'], familien=alle[1::2]), nach['anbau_fallrohr']]
    teile = [dict(t, ladenton=0) if '_fw_' in t['name'] else t for t in teile]      # die Akzentfarbe ist hier das Holz des Hauses: Läden bekommen keine eigene
    js = dict(ALLE, name=name, regeln=regeln_, teile=teile, kacheln={k: ALLE['kacheln'][k] for k in kacheln})
    if name != 'fachwerk':
        js['glb'] = 'fachwerk'
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


# Giebel zur Straße: Franken, Schwaben. Mal gemauertes, mal hölzernes Erdgeschoss; grüne oder türkise Läden, die Hälfte der Häuser ohne
spielart('fachwerk', {'franken': (.9, FRANKEN), 'franken_t': (.7, FRANKEN_T), 'mann': (1, MANN), 'schlicht': (.7, SCHLICHT)}, {'zier_kreuz': (1.2, Z_KREUZ), 'zier_raute': (1, Z_RAUTE)}, {'krone_fr': {}}, K.regeln, ['wand', 'stein', 'dach'], 'bcd')

# Hessen, Mittelrhein, Westerwald: der Wilde Mann, weiße Gefache, dunkles oder rotes Holz. Häuser mit Fachwerk bis auf den Sockel haben zur Hälfte Schieferdächer
r = regeln(.9, 1, ['#f4f1e8', '#f1ece0', '#efe9db', '#f6f3ec', '#ece5d3', '#eee3c8', '#f2efe6'], DUNKEL, {'zurStrasse': 1, 'farben': ZIEGEL, 'kacheln': [{'kachel': 'schiefer', 'gewicht': 1, 'farben': ['#ffffff', '#eef0f4', '#dde0e6'], 'waende': ['holz']}]}, egAnteil=.45, brandwand={'art': 'schiefer'})
r['waende'].append(BRANDSCHIEFER)
spielart('fachwerk_hessen', {'hessen': (1.3, HESSEN), 'hessen_b': (1, HESSEN_B), 'schlicht': (.4, SCHLICHT)}, {'zier_hessen': (1.4, Z_HESSEN), 'zier_kreuz': (.7, Z_KREUZ[1:])}, {'krone_he': {}, 'krone_fr': dict(gewicht=.35)}, r, ['wand', 'stein', 'dach', 'schiefer', 'schieferwand'], 'bd')

# Traufe zur Straße, jedes dritte Haus mit dem Giebel: Niedersachsen, Harz, Westfalen. Fachwerk meist bis auf den Sockel, Gefache verputzt oder aus Backstein, Hohlpfannen, Zwerchhäuser
r = regeln(1, .28, WEISS + OCKER + ['#dfd3bd', '#d3c8b4'], GRAU, {'zurStrasse': .3, 'kachel': 'pfanne', 'farben': ZIEGEL_ZWERCH, 'gauben': {'anteil': .5, 'abstand': 3.0, 'hoch': .32}, 'kamine': 1.1},
           haus={'breite': [6, 11], 'traufsprung': 1.2}, vorkrag={'anteil': .75, 'tiefe': KT, 'ab': 1, 'max': 2}, brandwand={'art': 'schiefer'})
r['waende'] += [dict(BACKSTEIN, familien=['stock', 'stock_b', 'schlicht']), BRANDSCHIEFER]
spielart('fachwerk_trauf', {'stock': (1, STOCK), 'stock_b': (1, STOCK_B), 'schlicht': (.45, SCHLICHT)}, {'zier_rose': (1, Z_ROSE), 'zier_stock': (1, Z_STOCK)}, {'krone_zwerch': dict(familien=['stock_b'], waende=['putz', 'holz']), 'krone_st': {}},
         r, ['wand', 'stein', 'pfanne', 'schieferwand', 'backstein'], 'bd', gaube='dach_gaube_pf')

# Schiefer: Bergisches Land, Siegerland, Sauerland, Oberharz, Mosel. Schwarzes Fachwerk auf Weiß neben ganz verschieferten Häusern, Schieferdächer, Schiefergiebel.
# Ohne Zierfamilien: die Karte setzt sie auch an verschieferte Häuser. Der Schmuck steckt darum mit in den Familien
r = regeln(1, .35, ['#f4f2ec', '#f1eee6', '#efece2', '#f6f4ee', '#ebe7dc'], ['#1f1c1a', '#242120', '#2a2624', '#643b33', '#1c1b1c', '#322b27', '#262321'], {'zurStrasse': 1, 'kachel': 'schiefer', 'farben': ['#ffffff', '#eef0f4', '#dde0e6']},
           vorkrag={'anteil': .35, 'tiefe': KT, 'ab': 1, 'max': 1}, edel=0, brandwand={'art': 'schiefer'})
r['waende'].append(dict(SCHIEFER, gewicht=1))
spielart('fachwerk_schiefer', {'schiefer': (1.7, [('og_sf_a', 2.6), ('og_sf_b', 1.4), ('og_sf_c', 2.4), ('og_sf_d', 2.4)]), 'schlicht': (1, SCHLICHT + [('og_z_kreuz_zw', 1)]), 'hessen': (.6, HESSEN + [('og_z_kreuz_m', 1)])}, {},
         {'krone_sf': dict(familien=['schiefer']), 'krone_he': dict(familien=['schlicht', 'hessen'])}, r, ['wand', 'stein', 'schiefer', 'schieferwand'], 'bd', gaube='dach_gaube_sf')

# Elsass (französische Seite des Rheins), Nordfrankreich: kräftige Gefachfarben, cremeweiße oder braune Läden, Blumen, französische Schilder
BUNT = ['#f0ead8', '#ecdfb0', '#e6cf92', '#dcae84', '#d8bcb2', '#cba99f', '#b4c4d2', '#a9b6c6', '#c6becb', '#c8d0b2', '#efe3c0', '#d9bb98']      # gemessen in Colmar: Rosa 15/20/141; Lachs 27 bis 32, 36 %; Blaugrau 213, 11 bis 16 %
r = regeln(.35, 1, BUNT, ['#4a3528', '#3a2a22', '#573f30', '#5b3a2a', '#3f322a', '#6b4e3a'], {'zurStrasse': 1, 'farben': ZIEGEL},
           egAnteil=.3, vorkrag={'anteil': .45, 'tiefe': KT, 'ab': 1, 'max': 2})
MIT_EB = [('og_eb_a', 3), ('og_eb_b', 2.4), ('og_eb_c', 1.8), ('og_mann', 1.6)]
MIT_EC = [('og_ec_a', 3), ('og_ec_b', 2.4), ('og_ec_c', 1.8), ('og_mann_b', 1.6)]
spielart('fachwerk_elsass', {'elsass_c': (1, MIT_EC), 'elsass_b': (.9, MIT_EB), 'schlicht': (.5, SCHLICHT)}, {'zier_schweif': (1.3, Z_SCHWEIF), 'zier_raute': (1, Z_RAUTE)}, {'krone_el': {}}, r, ['wand', 'stein', 'dach'], 'bd', sprache='fr', ausleger=.22)
os.remove(os.path.join(K.aus, 'fachwerk_alle.json'))

# ---------- Vorschau ----------
if len(a) > 2:
    K.teile = [t for t in K.teile if not t.name.startswith('v_')]
    for t in K.teile:
        if t.name == 'sims_w':
            t.rolle = 'aus'
    K.vorschau(a[2], reihen=[['eg_fw_laden_wein', 'eg_fw_tuer', 'eg_fw_tuer_b', 'eg_fw_laden_antik', 'eg_laden_brot', 'eg_tuer_c', 'eg_laden_blumen', 'eg_laden_buecher', 'eg_laden_cafe', 'eg_laden_konditorei'],
                             ['eg_fw_fenster', 'eg_fenster_blumen', 'eg_fw_fenster_b', 'eg_tuer', 'eg_fenster', 'eg_laden_schreibwaren', 'eg_laden_souvenirs', 'eg_laden_restaurant', 'eg_tor', 'eg_fw_laden_geschenke'],
                             ['og_he_mann', 'og_he_c', 'og_he_b', 'og_he_mann_b', 'og_z_schweif_zw', 'og_fr_a', 'og_ft_b', 'og_mann', 'og_ec_c', 'og_eb_b'],
                             ['og_st_rose', 'og_st_rose_zw', 'og_st_a', 'og_st_kreuz', 'og_z_schweif', 'og_z_kreuz', 'og_z_raute', 'og_sf_a', 'og_sf_c', 'og_sf_d']],
              wand=(.82, .76, .62), akzent=(.060, .034, .022), feld=BF)
