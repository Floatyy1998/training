# Bausatz Paris: Paris und die französischen Großstadtblöcke nach seinem Vorbild (Lyon, Bordeaux, Marseille, auch die Boulevards von Brüssel und Bukarest).
# Ein Backlauf, drei Spielarten (je eine JSON, alle teilen sich paris.glb und dieselben Bilder):
#   paris         Haussmann-Block: cremefarbener Kalksteinquader mit feinen Fugen, Erdgeschoss samt Zwischengeschoss mit Bandfugen, Läden unter
#                 dunklen Markisen, Café mit roter Markise, hohes Hoftor in dunklem Lack; hohe Fenstertüren mit Steingewände und gusseisernem Gitter,
#                 durchlaufender Eisenbalkon über dem Sockelgeschoss und unter dem Hauptgesims, Konsolgesims, Zinkmansarde mit Steingauben und
#                 Ochsenaugen, Kaminwände mit Reihen von Tontöpfen. Für Häuser ab etwa 15 m Wandhöhe in der dichten Innenstadt (Boulevards, Avenuen).
#   paris_alt     ältere schlichte Putzhäuser (Marais, Montmartre, Quartier Latin, Altstädte von Lyon und Bordeaux): gebrochen weißer Putz, schlanke
#                 hohe Fenster mit grauen Lamellenläden und Eisenstange, glatte Putzbänder, ungleiche Traufhöhen, steiles Zinkdach mit kleinen Gauben.
#                 Für niedrige und schmale Häuser (unter etwa 15 m Wandhöhe oder Front unter 9 m), Gassen, Hinterhöfe, Vororte.
#   paris_brique  Ziegel und Stein der Jahre 1900 bis 1930 (Sozialbauten am Stadtrand, Schulen, Nordfrankreich und Belgien): roter und ockergelber
#                 Ziegel mit hellen Steinbändern und Steingewänden, Steinsockelgeschoss, Mansarde. Für große Blöcke am Stadtrand (Ring der Boulevards des Maréchaux)
#                 und überall dort, wo die Karte Ziegel als Baustoff nennt.
# Aufruf: blender -b --factory-startup -P paris.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_PROBE=1: nur die rohen Teile mit ihren Materialien rendern (ohne Backen; RAMPE_NUR=name,name/name,...: je Gruppe ein Bild), RAMPE_PROBE=2: nur Flächen und Dreiecke drucken,
# RAMPE_REGELN=1: nur die Regelsätze der Spielarten neu schreiben (Teile und Bilder bleiben, wie sie zuletzt gebacken wurden)
import bpy, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb


def _insel(self):
    """Eigener Platz im UV-Raum je Kasten, je Teil neu gezählt: der Zähler in rampe.py läuft über alle Teile in Schritten von 500, bei den vielen
    Gitterstäben lägen die Inseln sonst so weit draußen, dass eine Zahl mit 32 Bit die 2 cm eines Stabs nicht mehr auflöst"""
    self._n = getattr(self, '_n', 0) + 1
    return self._n * 16.


rampe.Bau._insel = _insel
R = math.radians
a = argumente()
PROBE = os.environ.get('RAMPE_PROBE')
REGELN = bool(os.environ.get('RAMPE_REGELN'))
BF, HE, HG = 2.9, 6.2, 3.25        # Haussmann: Bezugsbreite eines Feldes, Höhe von Erdgeschoss samt Zwischengeschoss, Höhe eines Obergeschosses
BA, HEA, HA = 2.3, 3.5, 2.95       # Altbau: schmalere Felder, niedrige Geschosse
WORTE = ['BOULANGERIE', 'BRASSERIE', 'CAFÉ', 'LIBRAIRIE', 'TABAC', 'FLEURISTE', 'BISTROT', 'ANTIQUITÉS']   # allgemeine Wörter, keine Marken
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'paris_schrift.png')


def schriftbogen(pfad):
    """Ein quadratisches Bild mit allen Wörtern untereinander (weiß auf schwarz, jedes Feld 8:1); die Schilder holen sich ihr Feld daraus.
    Quadratisch, weil ein Bild mit anderem Seitenverhältnis in einem Material das Packen des Atlas verzerrt"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(WORTE)
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(WORTE):
        c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.size = 1; c.space_character = 1.16; c.offset = .014; c.materials.append(m)   # Blenders eigene Schrift: die mitgelieferte Inter hat überlappende Umrisse, die beim Füllen Löcher reißen
        o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [p[0] for p in o.bound_box], [p[1] for p in o.bound_box]
        s = min(7.3 / max(max(xs) - min(xs), .01), .66 / max(max(ys) - min(ys), .01))
        o.scale = (s, s, s); o.location = (-(min(xs) + max(xs)) / 2 * s, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * s, 0)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 8; cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1024, 1024; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


assert len(WORTE) == 8
if not REGELN and not (PROBE and os.path.exists(SCHRIFT)):
    schriftbogen(SCHRIFT)
K = Bausatz('paris', a[0], a[1])
BILD = bpy.data.images.load(SCHRIFT)

# ---------- Materialien ----------
RUSS = (.085, .078, .068)   # Stadtruß: sitzt in allen Ritzen und unter allen Gesimsen
K.foto('stein', 'sandstone_blocks_08', 2.4, tint='wand', hell=.86, schmutz=.6, var=.06, streifen=.42, relief=.45, kante=.007, dreck=RUSS, dichte=.82)      # behauener Kalkstein: Gewände, Gesimse, Balkonplatten; nimmt die Hausfarbe an
K.foto('stein_g', 'sandstone_blocks_08', 2.4, tint='wand', hell=.86, schmutz=.6, var=.06, streifen=.42, relief=.45, kante=.007, dreck=RUSS, dichte=.5)     # derselbe Stein für große und ferne Flächen
K.foto('fuss', 'sandstone_blocks_08', 2.4, tint='wand', hell=.60, schmutz=.85, var=.1, streifen=.5, moos=.12, relief=.5, kante=.008, dreck=RUSS, dichte=.6)   # Sockelstein: dunkler, unten schmutzig
K.foto('zink', 'Metal061C', 2.6, hell=.36, farbe=(.90, 1.0, 1.12), schmutz=.5, var=.1, streifen=.35, relief=.25, kante=.004, rau_fest=.42, dreck=(.10, .10, .10), dichte=.42)   # Zinkblech der Gauben, Rinnen und Rohre
K.foto('kamin', 'Plaster001', 2.0, hell=.56, farbe=(1., .95, .86), schmutz=.8, var=.14, streifen=.6, relief=.4, kante=.01, dreck=(.05, .045, .04), dichte=.28)     # verputzte Kaminwand, oben schwarz vom Rauch
K.lack('weiss', 'PaintedWood009C', 1.1, tint=None, hell=.76, schmutz=.45, abrieb=.2, dichte=.7)             # weiß gestrichene Fensterrahmen
K.lack('lack', 'PaintedWood009C', 1.1, hell=.62, schmutz=.45, abrieb=.3, dichte=.7)                       # Ladenfronten und Türen in der Akzentfarbe
K.lack('grau', 'PaintedWood009C', 1.1, tint=None, hell=.58, schmutz=.5, abrieb=.35, dichte=.7)              # Rahmen der Lamellenläden: helles Grau
K.lack('persienne', 'PaintedWood009C', 1.1, tint=None, hell=.58, lamellen=.048, schmutz=.5, abrieb=.3, dichte=.9)
K.glas('glas', vorhang=0)
K.eisen('eisen', rost=.07); K.mats['eisen']['dichte'] = .5
K.farbton('ton', (.50, .20, .10), rau=.85, schmutz=.8, var=.22, dichte=.4)                     # Kamintöpfe aus Ton
K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
K.farbton('store', (.80, .78, .72), rau=.9, schmutz=.25, var=.08, dichte=.4)                   # weißes Rollo
K.farbton('markise', (.66, .62, .55), rau=.9, tint='akzent', schmutz=.45, var=.12, dichte=.5)
K.farbton('markise_r', (.30, .02, .02), rau=.9, schmutz=.4, var=.12, dichte=.5)                # das Rot der Pariser Cafés
K.farbton('markise_u', (.10, .09, .08), rau=.95, schmutz=.2, var=.1, dichte=.16)               # Unterseite der Markisen: im Schatten, kaum Platz im Atlas


def gardine(name):
    """Tüllgardine hinter der Scheibe: halb durchsichtig, feine senkrechte Falten"""
    k = K._neu(name, None, .4)
    falten = k.spanne(k.rauschen(12, 2, sx=1, sy=.04, versatz=3.1), .3, .7, .6, 1.)
    k.fertig(k.farbmal((.42, .42, .40), k.vek(falten, falten, falten)), .35, None, glas=.5)


def tuerlack(name, felder, hell=.68):
    """Glänzend lackiertes Tor mit erhabenen Feldern: die Felder sind gerechnet, das Blatt bleibt eine Fläche"""
    k = K._neu(name, 'akzent', .9)
    c = k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(hell / max(x, .02)) for x in K._mittel('PaintedWood009C')))
    hoch = rille = None
    for xa, ya, xb, yb in felder:
        d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, (xa + xb) / 2)), (xb - xa) / 2), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, (ya + yb) / 2)), (yb - ya) / 2))
        f, r = k.spanne(d, -.05, -.015, 1., 0.), k.spanne(k.math('ABSOLUTE', k.plus(d, .005)), .0, .012, 1., 0.)
        hoch, rille = (f, r) if hoch is None else (k.math('MAXIMUM', hoch, f), k.math('MAXIMUM', rille, r))
    c = k.farbmal(c, k.vek(*[k.spanne(rille, 0, 1, 1., .42)] * 3))
    c, r, nrm = K._altern(k, c, .28, .45, .06, .15, 0, RUSS, .003, .25, (.30, .22, .15))
    k.fertig(c, r, k.relief(k.plus(k.mal(hoch, .012), k.mal(rille, -.008)), 1., 1., nrm))


def schild(name, zeile, x0, y0, w, h, grund, schrift, glanz=.4, achse='x'):
    """Schild mit einem Wort aus dem Schriftbogen. x0, y0, w, h: Feld der Schrift auf dem Teil (8:1)"""
    k = K._neu(name, None, 1.25)
    u = k.math('DIVIDE', k.math('SUBTRACT', k.x if achse == 'x' else k.z, x0), w)
    v = k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h)
    t = k.n('ShaderNodeTexImage', extension='CLIP'); t.image = BILD
    k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.plus(v, zeile), len(WORTE)), 0.))
    m = k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .04), k.spanne(v, 1., .96)))
    c = k.mix(m, grund, schrift)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .84, 1.06)] * 3))
    c, r, nrm = K._altern(k, c, glanz, .45, .05, .25, 0, RUSS, .003, 0, None)
    k.fertig(c, r, nrm)


def schaufenster(name, ware=True):
    """Schaufenster: das Glas spiegelt nur halb, dahinter im warmen Licht Regale voller Ware (Buchrücken, Brote) oder ein dunkler Gastraum mit Lampen"""
    k = K._neu(name, None, .5)
    if ware:
        w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
        k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, .09)), k.math('FLOOR', k.math('DIVIDE', k.y, .42)), 0.))
        f = k.math('FRACT', k.math('DIVIDE', k.y, .42))
        brett = k.mal(k.spanne(f, .0, .10, 0, 1), k.spanne(f, .66, .76, 1, .22))
        c = k.farbmal(k.mix(.78, w.outputs['Color'], (.46, .33, .19)), k.vek(*[k.mal(k.mal(brett, .55), k.spanne(k.y, 3.0, 1.0, .45, 1.))] * 3))
    else:
        lampe = k.spanne(k.rauschen(1.6, 2, versatz=2.7), .62, .74, 0, 1)
        c = k.mix(k.mal(lampe, k.spanne(k.y, 1.2, 2.4, 0, 1)), k.mix(k.spanne(k.y, .3, 2.2), (.10, .065, .04), (.20, .13, .07)), (.85, .55, .22))
    k.fertig(c, .08, None, glas=.55)


def plakette(name):
    """Blaue Emailtafel mit weißem Rand und weißer Zahl: die Pariser Hausnummer"""
    k = K._neu(name, None, 1.)
    rand = k.math('MAXIMUM', k.spanne(k.math('ABSOLUTE', k.x), .058, .066, 0, 1), k.spanne(k.math('ABSOLUTE', k.y), .038, .046, 0, 1))
    zahl = k.mal(k.spanne(k.math('ABSOLUTE', k.y), .026, .020, 0, 1), k.mal(k.spanne(k.math('ABSOLUTE', k.x), .040, .034, 0, 1), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, .5), .030)), .5)), .12, .22, 0, 1)))
    k.fertig(k.mix(k.math('MAXIMUM', rand, zahl), (.012, .045, .30), (.80, .80, .78)), .3, None)


gardine('gardine'); schaufenster('schaufenster'); schaufenster('cafeglas', False); plakette('plakette')
TORF = [(s * 1.03 if s < 0 else .12, y0, -.12 if s < 0 else 1.03, y1) for s in (-1, 1) for y0, y1 in ((.28, 1.12), (1.30, 2.42), (2.60, 3.46))]
tuerlack('tor', TORF)                                                                          # Hoftor: zwei Flügel mit je drei Feldern
tuerlack('tuer', [(x0, y0, x1, y1) for x0, x1 in ((-.42, -.05), (.05, .42)) for y0, y1 in ((.30, 1.0), (1.14, 2.36))])   # Haustür im Altbau
schild('schild_a', 3, -1.12, 3.40, 2.24, .28, (.022, .022, .024), (.80, .62, .22))             # LIBRAIRIE: schwarz mit Gold
schild('schild_b', 2, -.60, 3.585, 1.20, .15, (.022, .022, .024), (.80, .62, .22))             # CAFÉ klein auf dem Fries über der Markise
schild('schild_m', 1, -1.12, 2.50, 2.24, .28, (.36, .022, .02), (.82, .78, .66))               # BRASSERIE auf dem Volant der roten Markise
schild('schild_c', 0, -1.16, 3.33, 2.32, .29, (.05, .10, .075), (.82, .66, .26))               # BOULANGERIE: dunkelgrün mit Gold
schild('schild_d', 4, -.84, 2.86, 1.68, .21, (.30, .03, .03), (.84, .80, .70))                 # TABAC (Altbau)
schild('schild_e', 6, -.84, 2.86, 1.68, .21, (.022, .022, .024), (.80, .62, .22))              # BISTROT (Altbau)


# ---------- Bauhilfen ----------
def RE(b, x0, y0, x1, y1, z, mat):
    """Rechteck in der Ebene z, schaut nach vorn"""
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)


def marke(b, y0, y1, mat='stein'):
    """Winziges Stück hinter dem Gurtband: damit reicht der Kasten des Teils genau über das ganze Geschoss (so dehnt die Seite ein rahmen-Teil richtig)"""
    RE(b, -.02, y0, .02, y1, .004, mat)


def offen(L):
    """Umriss einer Öffnung ohne die Unterkante: für Gewände, die auf der Bank stehen"""
    return L[1:] + L[:1]


def vstab(b, p, q, w, z, mat='eisen'):
    """Eisenstab als Keil aus zwei Flächen von p nach q in der Ebene z: von vorn und von beiden Seiten voll, hinten offen; eine Insel im Atlas"""
    (x0, y0), (x1, y1) = p, q
    l = math.hypot(x1 - x0, y1 - y0); ex, ey = (x1 - x0) / l, (y1 - y0) / l; nx, ny = ey * w / 2, -ex * w / 2
    o, s, h = b._insel(), math.hypot(w / 2, w / 2), w / 2
    b.viereck((x0 - nx, y0 - ny, z), (x0, y0, z + h), (x1, y1, z + h), (x1 - nx, y1 - ny, z), mat, [(o, 0), (o + s, 0), (o + s, l), (o, l)])
    b.viereck((x0, y0, z + h), (x0 + nx, y0 + ny, z), (x1 + nx, y1 + ny, z), (x1, y1, z + h), mat, [(o + s, 0), (o + 2 * s, 0), (o + 2 * s, l), (o + s, l)])


def raute(b, x, y, r, z, mat='eisen', hoch=1.7):
    b.flaeche([(x - r, y, z), (x, y - r * hoch, z), (x + r, y, z), (x, y + r * hoch, z)], mat)


def gelaender(b, x0, x1, y0, y1, z, n, zier=True, hinten=False, fries=False, d=.028):
    """Gusseisernes Geländer in der Ebene z: n Stäbe als Keile, an jedem zweiten auf Wunsch eine Zierraute, Fußholm, Handlauf. hinten: der Handlauf hat auch eine Rückseite (Balkon). fries: zweiter Holm unter dem Handlauf, dazwischen Rauten"""
    yo = y1 - (.15 if fries else .035)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        vstab(b, (x, y0 + .025), (x, yo), d, z)
        if zier and i % 2 == (n // 2) % 2:
            raute(b, x, y0 + (yo - y0) * .5, d * 1.7, z + d * .5 + .004)
    b.quader(x0, y1 - .035, z - .022, x1, y1, z + .032, 'eisen', ohne='lr' if hinten else 'lrh')
    b.quader(x0, y0, z - .012, x1, y0 + .028, z + .018, 'eisen', ohne='lrhu')
    if fries:
        b.quader(x0, yo, z - .010, x1, yo + .024, z + .016, 'eisen', ohne='lrhu')
        m = max(1, n // 2)
        for i in range(m):
            raute(b, x0 + (x1 - x0) * (i + .5) / m, (yo + .024 + y1 - .035) / 2, .036, z + .004, hoch=1.)


def kreuzgitter(b, x0, x1, y0, y1, z, n, hinten=False, d=.028):
    """Geländer aus Feldern mit Andreaskreuz und Raute in der Mitte, zwischen senkrechten Stäben (frühes 19. Jahrhundert)"""
    w = (x1 - x0) / n
    for i in range(n):
        xa, xb = x0 + i * w, x0 + (i + 1) * w
        vstab(b, (xa + .02, y0 + .16), (xb - .02, y1 - .17), d * .8, z); vstab(b, (xa + .02, y1 - .17), (xb - .02, y0 + .16), d * .8, z)
        raute(b, xa + w / 2, (y0 + y1) / 2 - .005, .055, z + d * .5 + .004, hoch=1.)
        vstab(b, (xa, y0 + .025), (xa, y1 - .035), d * 1.2, z)
    for y in (y0 + .16, y1 - .17):
        b.quader(x0, y - .012, z - .010, x1, y + .012, z + .016, 'eisen', ohne='lrhu')
    b.quader(x0, y1 - .035, z - .022, x1, y1, z + .032, 'eisen', ohne='lr' if hinten else 'lrh')
    b.quader(x0, y0, z - .012, x1, y0 + .028, z + .018, 'eisen', ohne='lrhu')


def konsole(b, x, w, pz, mat='stein'):
    """Konsole mit dem Seitenumriss pz = [(z, y), ...]: von der Wand oben nach vorn und unten herum zurück zur Wand; w breit um x"""
    b.flaeche([(x - w / 2, y, z) for z, y in pz][::-1], mat)
    b.flaeche([(x + w / 2, y, z) for z, y in pz], mat)
    o, t = b._insel(), 0.
    for (za, ya), (zb, yb) in zip(pz[1:], pz[2:]):   # Stirn und Unterseite; die Oberseite liegt unter der Platte, die Rückseite an der Wand
        l = math.hypot(zb - za, yb - ya)
        b.viereck((x - w / 2, yb, zb), (x + w / 2, yb, zb), (x + w / 2, ya, za), (x - w / 2, ya, za), mat, [(o, t + l), (o + w, t + l), (o + w, t), (o, t)])
        t += l


def agrafe(b, y0, y1, w0=.15, w1=.21, z=.08, mat='stein', x=0.):
    """Schlussstein, nach oben breiter"""
    a0, a1 = w0 / 2, w1 / 2
    b.flaeche([(x - a0, y0, z), (x + a0, y0, z), (x + a1, y1, z), (x - a1, y1, z)], mat)
    b.flaeche([(x - a0, y0, 0), (x - a0, y0, z), (x - a1, y1, z), (x - a1, y1, 0)], mat)
    b.flaeche([(x + a0, y0, z), (x + a0, y0, 0), (x + a1, y1, 0), (x + a1, y1, z)], mat)
    b.flaeche([(x - a0, y0, 0), (x + a0, y0, 0), (x + a0, y0, z), (x - a0, y0, z)], mat)
    b.flaeche([(x - a1, y1, z), (x + a1, y1, z), (x + a1, y1, 0), (x - a1, y1, 0)], mat)


def verdachung(b, x0, x1, y, aus=.13, h=.15, mat='stein'):
    """Gerade Verdachung über dem Fenster: kleines Gesims mit Tropfkante"""
    b.profil([(0, y), (.035, y), (.035, y + .03), (aus - .02, y + h * .55), (aus, y + h * .55), (aus, y + h - .025), (0, y + h)], x0, x1, mat, enden=True)


def stange(b, p, q, d, mat, n=3):
    """Dünner Stab zwischen zwei beliebigen Punkten, Mantel in einem Stück abgewickelt"""
    p, q = np.array(p, float), np.array(q, float)
    L = float(np.linalg.norm(q - p)); ax = (q - p) / L
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    o, w = b._insel(), d * math.sin(math.pi / n)
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, L), (o + i * w, L)])


def markise(b, x0, x1, y0, z0, y1, z1, mat, volant=.24, arme=True):
    """Ausgefahrene Markise: schräges Tuch von der Wand (y0, z0) nach vorn unten (y1, z1), vorn der Volant; von oben und von unten zu sehen"""
    b.viereck((x0, y1, z1), (x1, y1, z1), (x1, y0, z0), (x0, y0, z0), mat)
    b.viereck((x1, y1, z1), (x0, y1, z1), (x0, y0, z0), (x1, y0, z0), 'markise_u')
    RE(b, x0, y1 - volant, x1, y1, z1, mat)
    b.viereck((x1, y1 - volant, z1 - .004), (x0, y1 - volant, z1 - .004), (x0, y1, z1 - .004), (x1, y1, z1 - .004), 'markise_u')
    if arme:
        for x in (x0 + .04, x1 - .04):
            stange(b, (x, y1 - .5, z0), (x, y1 - .02, z1 - .02), .028, 'eisen')


def laden(b, x0, x1, y0, y1, z0=.03):
    """Ein Flügel eines Lamellenladens, flach vor der Wand: Rahmen und Lamellenfelder als flache Flächen auf einem Rand"""
    d, r = .034, .055
    b.quader(x0, y0, z0, x1, y1, z0 + d, 'grau', ohne='hv')
    for xa, xb in ((x0, x0 + r), (x1 - r, x1)):
        RE(b, xa, y0, xb, y1, z0 + d, 'grau')
    m = (y0 + y1) / 2
    for ya, yb in ((y0, y0 + r * 1.3), (m - r * .6, m + r * .6), (y1 - r, y1)):
        RE(b, x0 + r, ya, x1 - r, yb, z0 + d, 'grau')
    for ya, yb in ((y0 + r * 1.3, m - r * .6), (m + r * .6, y1 - r)):
        RE(b, x0 + r, ya, x1 - r, yb, z0 + d * .62, 'persienne')


# ---------- Obergeschosse Haussmann: alle Fenster sind rahmen-Teile, auf Feldbreite und Geschosshöhe gedehnt; die Wand bleibt, nur die Öffnung wird ausgeschnitten ----------
WF, F0, F1 = 1.22, .10, 2.50
LF = bogen('gerade', -WF / 2, WF / 2, F0, F1)
CH = [(.16, 0), (.16, .04), (.035, .04), (0, .015), (0, -.20)]                # Gewände mit Fase: 16 cm breit, läuft 20 cm in die Laibung
CHS = [(.14, 0), (.14, .026), (0, .026), (0, -.20)]                          # glattes Gewände


def og(name, familie, gewicht=1., **meta):
    return K.teil(name, 'og', loch=meta.pop('loch', LF), rahmen=1, breite=BF, gewicht=gewicht, familie=familie, **meta)


def schwelle(b, w=WF, ueber=.19, aus=.085, y1=F0):
    b.quader(-w / 2 - ueber, 0, -.20, w / 2 + ueber, y1, aus, 'stein', ohne='hu')


def fluegel(b, L, tiefe=.16, ny=3):
    b.fenster(L, tiefe, 'weiss', 'glas', nx=2, ny=ny)


# Familie a: gerader Sturz, profiliertes Gewände, Schlussstein, gerade Verdachung, Gitter in der Laibung
b = og('og_a', 'a', 1)
b.zug(CH, offen(LF), 'stein', zu=False); schwelle(b); fluegel(b, LF)
gelaender(b, -WF / 2, WF / 2, F0 + .01, F0 + .98, -.05, 7)
agrafe(b, F1 - .03, F1 + .17, .14, .19, .085)
verdachung(b, -WF / 2 - .21, WF / 2 + .21, F1 + .17)
marke(b, HG - .02, HG)

# Familie b: Stichbogen, Schlussstein als Konsole, Ohren am Kämpfer, kleine Konsolen unter der Bank
LB = bogen('segment', -WF / 2, WF / 2, F0, F1 - .16, .16, n=4)
b = og('og_b', 'b', 1, loch=LB)
b.zug(CH, offen(LB), 'stein', zu=False); schwelle(b); fluegel(b, LB)
gelaender(b, -WF / 2, WF / 2, F0 + .01, F0 + .98, -.05, 7)
agrafe(b, F1 - .05, F1 + .30, .16, .26, .10)
for s in (-1, 1):
    x = s * (WF / 2 + .08)
    b.quader(x - .12, F1 - .30, 0, x + .12, F1 - .16, .065, 'stein', ohne='h')
marke(b, HG - .02, HG)

# Familie c: schlicht, glattes Gewände, schmale Verdachung
b = og('og_c', 'c', 1)
b.zug(CHS, offen(LF), 'stein', zu=False); schwelle(b, aus=.06); fluegel(b, LF)
gelaender(b, -WF / 2, WF / 2, F0 + .01, F0 + .98, -.05, 7, zier=False)
b.profil([(0, F1 + .14), (.05, F1 + .14), (.07, F1 + .17), (.07, F1 + .21), (0, F1 + .23)], -WF / 2 - .17, WF / 2 + .17, 'stein', enden=True)
marke(b, HG - .02, HG)

# Beletage hinter dem durchlaufenden Balkon (Familie na): Gesims auf zwei Konsolen, Fries dazwischen; ohne Gitter, davor steht der Balkon
b = og('og_na', 'na', .001)
b.zug(CH, offen(LF), 'stein', zu=False); schwelle(b); fluegel(b, LF, ny=4)
for s in (-1, 1):
    konsole(b, s * (WF / 2 + .08), .12, [(0, F1 + .24), (.17, F1 + .24), (.17, F1 + .17), (.10, F1 + .10), (.075, F1 - .06), (.05, F1 - .12), (0, F1 - .14)])
b.profil([(0, F1 + .24), (.19, F1 + .24), (.19, F1 + .27), (.24, F1 + .31), (.24, F1 + .35), (0, F1 + .38)], -WF / 2 - .22, WF / 2 + .22, 'stein', enden=True)
RE(b, -WF / 2 + .10, F1 + .185, WF / 2 - .10, F1 + .225, .012, 'stein')
marke(b, HG - .02, HG)

# Beletage der Familie b (nb): Dreiecksgiebel über dem Gebälk
b = og('og_nb', 'nb', .001)
b.zug(CH, offen(LF), 'stein', zu=False); schwelle(b); fluegel(b, LF, ny=4)
GX, GY0, GY1 = WF / 2 + .22, F1 + .20, F1 + .40
b.profil([(0, GY0 - .035), (.09, GY0 - .035), (.11, GY0 - .01), (.11, GY0), (0, GY0)], -GX, GX, 'stein', enden=True)
b.flaeche([(-GX + .04, GY0, .045), (GX - .04, GY0, .045), (0, GY1 - .04, .045)], 'stein')
for s in (-1, 1):   # schräges Giebelgesims: Stirn und Deckfläche
    P0, P1 = (s * GX, GY0), (0, GY1)
    q = [(P0[0], P0[1], .11), (P1[0], P1[1], .11), (P1[0], P1[1] + .055, .11), (P0[0], P0[1] + .055, .11)]
    b.flaeche(q if s < 0 else q[::-1], 'stein')
    q = [(P0[0], P0[1] + .055, .11), (P1[0], P1[1] + .055, .11), (P1[0], P1[1] + .055, 0), (P0[0], P0[1] + .055, 0)]
    b.flaeche(q if s < 0 else q[::-1], 'stein')
    q = [(P0[0], P0[1], .045), (P1[0], P1[1], .045), (P1[0], P1[1], .11), (P0[0], P0[1], .11)]
    b.flaeche(q if s < 0 else q[::-1], 'stein')
marke(b, HG - .02, HG)

# ---------- Mansarde: Gauben stehen aufrecht auf der Wandkrone vor der steilen Dachfläche. Das übergroße loch gilt nur fürs Backen (keine Rückwand vor den Wangen) ----------
FREI = [(-2.4, -1.8), (2.4, -1.8), (2.4, 3.6), (-2.4, 3.6)]
WD, HD, SD = 1.04, 1.50, .50
LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
b = K.teil('dg_lukarne', 'dg', loch=FREI, sitz=SD, gewicht=7)   # Steingaube mit Dreiecksgiebel, Wangen und Dach aus Zink
JX, TZ = WD / 2 + .18, -.98   # die steile Fläche weicht je Meter Höhe um 32 cm zurück: am First der Gaube sind es 84 cm
for s in (-1, 1):
    b.quader(min(s * WD / 2, s * JX), -SD, -.30, max(s * WD / 2, s * JX), HD, .03, 'stein', ohne='hou')
b.quader(-WD / 2, -SD, -.25, WD / 2, 0, 0, 'stein', ohne='hlru')
b.quader(-JX - .04, HD, -.30, JX + .04, HD + .20, .05, 'stein', ohne='ho')
GA, GB = JX + .10, HD + .58
b.flaeche([(-JX - .04, HD + .20, .05), (JX + .04, HD + .20, .05), (0, GB - .06, .05)], 'stein')
for s in (-1, 1):
    q = [(s * GA, HD + .16, .10), (0, GB - .02, .10), (0, GB + .04, .10), (s * GA, HD + .22, .10)]
    b.flaeche(q if s < 0 else q[::-1], 'stein')
    q = [(s * GA, HD + .22, .10), (0, GB + .04, .10), (0, GB + .04, -.30), (s * GA, HD + .22, -.30)]
    b.flaeche(q if s < 0 else q[::-1], 'stein')
    q = [(s * GA, HD + .22, -.30), (0, GB + .04, -.30), (0, GB + .04, TZ), (s * GA, HD + .22, TZ)]
    b.flaeche(q if s < 0 else q[::-1], 'zink')
    q = [(s * JX, -SD, TZ), (s * JX, -SD, -.30), (s * JX, HD + .20, -.30), (s * JX, HD + .20, TZ)]
    b.flaeche(q if s < 0 else q[::-1], 'zink')
b.fenster(LD, .12, 'weiss', 'glas', nx=2, ny=2)

RO = .40   # Ochsenauge: rundes Fenster in einem Zinkgehäuse mit Bogendach
KR = [(RO * math.cos(t), RO + RO * math.sin(t)) for t in np.linspace(-math.pi / 2, 1.5 * math.pi, 13)[:-1]]
b = K.teil('dg_oeil', 'dg', loch=FREI, sitz=1.0, gewicht=1)
OX, OY = .60, RO
bg = [(OX * math.cos(t), OY + OX * math.sin(t)) for t in np.linspace(0, math.pi, 7)]
b.flaeche([(-OX, -.42, -.02), (OX, -.42, -.02)] + [(x, y, -.02) for x, y in bg], 'zink')
b.flaeche([(x, y, -.004) for x, y in KR], 'glas')
b.zug([(.13, -.02), (.13, .035), (.02, .035), (0, .0)], KR, 'stein')
RE(b, -.016, 0, .016, 2 * RO, .0, 'weiss'); RE(b, -RO, RO - .016, RO, RO + .016, .0, 'weiss')
o_ = b._insel()
for i, ((xa, ya), (xb, yb)) in enumerate(zip(bg, bg[1:])):   # Bogendach läuft zurück in die Dachfläche
    b.viereck((xa, ya, -.02), (xa, ya, TZ), (xb, yb, TZ), (xb, yb, -.02), 'zink', [(o_ + i * .31, 0), (o_ + i * .31, .96), (o_ + (i + 1) * .31, .96), (o_ + (i + 1) * .31, 0)])
for s in (-1, 1):
    q = [(s * OX, -.42, TZ), (s * OX, -.42, -.02), (s * OX, OY, -.02), (s * OX, OY, TZ)]
    b.flaeche(q if s < 0 else q[::-1], 'zink')
b.quader(-OX - .05, -.50, -.10, OX + .05, -.42, .05, 'stein', ohne='h')

# ---------- Erdgeschoss Haussmann: ein Feld reicht über Erdgeschoss und Zwischengeschoss (6,2 m), die Wand dahinter hat Bandfugen ----------
E0, E1 = 4.20, 5.45     # Fenster des Zwischengeschosses
LX = 1.20               # halbe Breite der Ladenöffnung
LL = [(-LX, .03), (LX, .03), (LX, E1), (-LX, E1)]
GE = [(.12, 0), (.12, .03), (0, .03), (0, -.20)]


def eg(name, art, gewicht, loch=LL, **meta):
    return K.teil(name, 'eg', art=art, loch=loch, rahmen=1, breite=BF, gewicht=gewicht, boden=1, **meta)


def entresol(b, x=LX, n=13, y0=3.93, nx=3):
    """Zwischengeschoss über dem Laden: Sturzbalken aus Stein, breites niedriges Fenster mit Gewände und niedrigem Gitter"""
    b.quader(-x, y0, -.22, x, E0, 0, 'stein', ohne='hlru')
    b.profil([(0, E0 - .07), (.06, E0 - .07), (.075, E0 - .05), (.075, E0), (0, E0 + .012)], -x - .10, x + .10, 'stein', enden=True)
    L = [(-x, E0), (x, E0), (x, E1), (-x, E1)]
    b.zug(GE, offen(L), 'stein', zu=False)
    b.fenster(L, .16, 'weiss', 'glas', nx=nx, ny=1)
    gelaender(b, -x, x, E0 + .02, E0 + .50, -.045, n, zier=False)
    agrafe(b, E1 - .03, E1 + .28, .18, .26, .09)
    marke(b, HE - .02, HE)


# Laden a (Buchhandlung): Holzfront in der Akzentfarbe mit Pilastern, Brüstung, Tür rechts, Schriftfries, ausgefahrene Markise
b = eg('eg_laden_a', 'laden', 3)
for s in (-1, 1):
    b.quader(min(s * 1.12, s * 1.33), 0, -.07, max(s * 1.12, s * 1.33), 3.30, .06, 'lack', ohne='huo')
b.quader(-1.36, 3.30, 0, 1.36, 3.80, .10, 'lack', ohne='h')
RE(b, -1.12, 3.40, 1.12, 3.68, .102, 'schild_a')
b.profil([(0, 3.80), (.10, 3.80), (.11, 3.83), (.17, 3.88), (.17, 3.91), (0, 3.93)], -1.38, 1.38, 'lack', enden=True)
b.quader(-1.12, 0, -.10, .28, .62, .035, 'lack', ohne='hlu')
RE(b, -1.12, .62, .28, 3.30, -.07, 'schaufenster'); RE(b, .28, .12, 1.12, 3.30, -.08, 'glas')
b.quader(.25, 0, -.08, .31, 3.30, -.02, 'lack', ohne='hou')
b.quader(-1.12, 2.66, -.08, 1.12, 2.72, -.025, 'lack', ohne='hlr')
b.quader(.31, .12, -.085, 1.12, .50, -.05, 'lack', ohne='hlru'); b.quader(.31, 0, -.10, 1.12, .12, .04, 'fuss', ohne='hlru')
b.quader(-.44, .62, -.075, -.40, 2.66, -.03, 'lack', ohne='hou')
markise(b, -1.40, 1.40, 3.27, .11, 2.60, 1.40, 'markise')
entresol(b)

# Laden b (Brasserie): ganz verglaste Front mit schmalen Türflügeln, kleiner Schriftfries, weit ausgefahrene rote Markise mit Schrift auf dem Volant
b = eg('eg_laden_b', 'laden', 2.2)
for s in (-1, 1):
    b.quader(min(s * 1.14, s * 1.30), 0, -.07, max(s * 1.14, s * 1.30), 3.50, .05, 'lack', ohne='huo')
b.quader(-1.33, 3.50, 0, 1.33, 3.82, .08, 'lack', ohne='h')
RE(b, -.60, 3.585, .60, 3.735, .082, 'schild_b')
b.profil([(0, 3.82), (.08, 3.82), (.13, 3.87), (.13, 3.90), (0, 3.93)], -1.35, 1.35, 'lack', enden=True)
RE(b, -1.14, .30, 1.14, 3.50, -.07, 'cafeglas')
b.quader(-1.14, 0, -.09, 1.14, .30, .02, 'lack', ohne='hlu')
for x in (-.57, 0, .57):
    b.quader(x - .03, .30, -.07, x + .03, 2.90, -.02, 'lack', ohne='hou')
b.quader(-1.14, 2.90, -.07, 1.14, 2.97, -.015, 'lack', ohne='hlr')
markise(b, -1.42, 1.42, 3.46, .09, 2.78, 1.95, 'markise_r', volant=.30)
RE(b, -1.12, 2.50, 1.12, 2.78, 1.953, 'schild_m')
entresol(b)

# Laden c (Bäckerei): Mitteltür zwischen zwei Schaufenstern, hoher Schriftfries in Dunkelgrün und Gold, Markise eingerollt im Kasten
b = eg('eg_laden_c', 'laden', 2.6)
for s in (-1, 1):
    b.quader(min(s * 1.12, s * 1.33), 0, -.07, max(s * 1.12, s * 1.33), 3.22, .06, 'lack', ohne='huo')
    b.quader(min(s * .42, s * 1.12), 0, -.10, max(s * .42, s * 1.12), .70, .035, 'lack', ohne='hu' + ('l' if s < 0 else 'r'))
    RE(b, min(s * .42, s * 1.12), .70, max(s * .42, s * 1.12), 3.22, -.07, 'schaufenster')
    b.quader(s * .42 - .03, 0, -.08, s * .42 + .03, 3.22, -.02, 'lack', ohne='hou')
b.quader(-1.36, 3.22, 0, 1.36, 3.78, .10, 'lack', ohne='h')
RE(b, -1.16, 3.33, 1.16, 3.62, .102, 'schild_c')
b.profil([(0, 3.78), (.10, 3.78), (.11, 3.82), (.18, 3.88), (.18, 3.91), (0, 3.93)], -1.38, 1.38, 'lack', enden=True)
RE(b, -.39, .10, .39, 3.22, -.08, 'glas')
b.quader(-.39, .10, -.085, .39, .46, -.05, 'lack', ohne='hlru'); b.quader(-.39, 0, -.10, .39, .10, .04, 'fuss', ohne='hlru')
b.quader(-1.12, 2.60, -.08, 1.12, 2.66, -.025, 'lack', ohne='hlr')
b.quader(-.012, .46, -.08, .012, 2.60, -.05, 'lack', ohne='hou')
b.quader(-1.30, 3.06, .06, 1.30, 3.22, .20, 'zink', ohne='h')
entresol(b)

# Hoftor: hoher Rundbogen durch Erdgeschoss und Zwischengeschoss, zwei lackierte Flügel mit Feldern, verglastes Bogenfeld mit Eisenfächer, Radabweiser
TW, TK = 1.15, 3.70
LT = bogen('rund', -TW, TW, .03, TK, n=10)
b = eg('eg_tor', 'tuer', 1, loch=LT)
b.zug([(.27, 0), (.27, .05), (.21, .09), (.04, .09), (0, .05), (0, -.30)], offen(LT), 'stein', zu=False)
o_ = b._insel()   # beide Flügel auf demselben Fleck im Atlas, der rechte gespiegelt
b.viereck((-TW, .03, -.26), (0, .03, -.26), (0, TK, -.26), (-TW, TK, -.26), 'tor', [(o_, 0), (o_ + TW, 0), (o_ + TW, TK - .03), (o_, TK - .03)])
b.viereck((0, .03, -.26), (TW, .03, -.26), (TW, TK, -.26), (0, TK, -.26), 'tor', [(o_ + TW, 0), (o_, 0), (o_, TK - .03), (o_ + TW, TK - .03)])
b.quader(-TW, TK - .06, -.27, TW, TK + .10, -.19, 'lack', ohne='hlr')
b.quader(-.032, .03, -.26, .032, TK - .06, -.232, 'lack', ohne='hou')
b.flaeche([(TW * math.cos(t), TK + .10 + (TW - .10) * math.sin(t), -.28) for t in np.linspace(0, math.pi, 9)], 'glas')
for t in np.linspace(math.pi / 8, math.pi * 7 / 8, 7):
    vstab(b, (.16 * math.cos(t), TK + .10 + .14 * math.sin(t)), (TW * .985 * math.cos(t), TK + .10 + (TW - .12) * math.sin(t)), .03, -.272)
b.flaeche([(.20 * math.cos(t), TK + .10 + .18 * math.sin(t), -.262) for t in np.linspace(0, math.pi, 6)], 'lack')
b.quader(-TW, 0, -.30, TW, .03, .02, 'fuss', ohne='hlru')
for s in (-1, 1):
    b.quader(min(s * (TW - .01), s * (TW + .30)), 0, 0, max(s * (TW - .01), s * (TW + .30)), .64, .11, 'fuss', ohne='hu')
    b.dreh([(.17, 0), (.11, .34), (.0, .50)], s * (TW - .06), .10, 5, 'fuss')
agrafe(b, TK + TW - .08, TK + TW + .42, .26, .36, .15)
RE(b, -.62, TK + TW + .55, .62, TK + TW + .99, .0, 'stein'); b.zug([(.06, 0), (.06, .03), (0, .03), (0, .0)], [(-.62, TK + TW + .55), (.62, TK + TW + .55), (.62, TK + TW + .99), (-.62, TK + TW + .99)], 'stein')
marke(b, HE - .02, HE)

# Fensterfeld: Erdgeschossfenster hinter Eisenstäben, darüber das Fenster des Zwischengeschosses in derselben Nische; eigener Sockel mit Kellerloch
WX = .64
LW = [(-WX, 1.05), (WX, 1.05), (WX, E1), (-WX, E1)]
b = eg('eg_fenster', 'fenster', 1.1, loch=LW)
b.zug(CHS, offen(LW), 'stein', zu=False)
b.profil([(0, .94), (.07, .94), (.095, .97), (.095, 1.04), (0, 1.062)], -WX - .18, WX + .18, 'stein', enden=True)
b.fenster([(-WX, 1.05), (WX, 1.05), (WX, 3.35), (-WX, 3.35)], .16, 'weiss', 'glas', nx=2, ny=3)
for i in range(6):
    vstab(b, (-WX + (i + .5) * 2 * WX / 6, 1.06), (-WX + (i + .5) * 2 * WX / 6, 3.33), .028, -.055)
for y in (1.40, 3.00):
    b.quader(-WX, y - .018, -.060, WX, y + .018, -.045, 'eisen', ohne='hlr')
b.quader(-WX, 3.35, -.22, WX, E0, -.035, 'stein', ohne='hlr')
RE(b, -WX + .14, 3.49, WX - .14, E0 - .14, -.022, 'stein'); b.zug([(0, -.035), (0, -.022)], [(-WX + .14, 3.49), (WX - .14, 3.49), (WX - .14, E0 - .14), (-WX + .14, E0 - .14)], 'stein')
b.fenster([(-WX, E0), (WX, E0), (WX, E1), (-WX, E1)], .16, 'weiss', 'glas', nx=2, ny=2)
gelaender(b, -WX, WX, E0 + .02, E0 + .50, -.045, 7, zier=False)
b.profil([(0, 0), (.06, 0), (.06, .56), (.04, .63), (0, .63)], -BF / 2, BF / 2, 'fuss')
RE(b, -.30, .14, .30, .38, .062, 'dunkel')
for i in range(4):
    vstab(b, (-.30 + (i + .5) * .15, .14), (-.30 + (i + .5) * .15, .38), .022, .064)
agrafe(b, E1 - .03, E1 + .28, .16, .22, .085)
marke(b, HE - .02, HE)

# ---------- Bänder Haussmann ----------
b = K.teil('sims', 'sims', breite=1.45)   # Hauptgesims: Fries, Zahnschnitt aus Konsolen, weit vortretende Platte, oben mit Zink gedeckt
b.profil([(0, -.36), (.04, -.36), (.04, -.27), (.13, -.22), (.13, -.19), (.45, -.17), (.45, -.07), (.52, 0)], 0, 1.45, 'stein_g')
b.viereck((0, 0, .52), (1.45, 0, .52), (1.45, .04, 0), (0, .04, 0), 'zink')
for i in range(3):
    x = (i + .5) * 1.45 / 3
    b.quader(x - .06, -.255, .13, x + .06, -.175, .40, 'stein_g', ohne='ho')

b = K.teil('band', 'band', breite=BF)     # Gurtgesims an jeder Geschossgrenze
b.profil([(0, -.085), (.05, -.085), (.065, -.05), (.065, .06), (0, .09)], 0, BF, 'stein_g')

b = K.teil('sockel', 'sockel', breite=1.5, boden=1)
b.profil([(0, 0), (.06, 0), (.06, .56), (.04, .63), (0, .63)], 0, 1.5, 'fuss')

# Durchlaufender Balkon (balcon filant): Steinplatte auf Konsolen, gusseisernes Geländer. Die Fenster dahinter kommen aus der Familie in `reihe`
BT = .66
PLATTE = [(0, -.17), (BT - .06, -.17), (BT, -.12), (BT, 0), (0, 0)]
b = K.teil('lauf_balkon_a', 'lauf', breite=1.45, ebene=[1, -1], reihe='na', familien=['a', 'c'])
b.profil(PLATTE, 0, 1.45, 'stein')
for x in (.3625, 1.0875):
    konsole(b, x, .13, [(0, -.17), (.50, -.17), (.50, -.27), (.20, -.44), (0, -.64)])
gelaender(b, 0, 1.45, .0, .98, BT - .07, 10, zier=False, hinten=True, fries=True)

b = K.teil('lauf_balkon_b', 'lauf', breite=1.45, ebene=[1, -1], reihe='nb', familien=['b'])
b.profil(PLATTE, 0, 1.45, 'stein')
konsole(b, .725, .19, [(0, -.17), (.56, -.17), (.56, -.29), (.40, -.42), (.16, -.70), (0, -.82)])
kreuzgitter(b, 0, 1.45, .0, .98, BT - .07, 3, hinten=True)

# ---------- Dach: Kaminwände quer zur Straße mit Reihen von Tontöpfen ----------
TOPF = [(.105, 0), (.085, .46), (.0, .46)]
b = K.teil('dach_kamin_a', 'dach', art='kamin', gewicht=2)
b.quader(-.27, -1.5, -1.55, .27, 2.5, 1.55, 'kamin', ohne='uo')
b.quader(-.32, 2.5, -1.60, .32, 2.62, 1.60, 'kamin', ohne='u')
for i in range(7):
    z = -1.26 + i * .42
    b.dreh(TOPF if i % 3 else [(.105, 0), (.085, .62), (.0, .62)], 0, z, 5, 'ton', y0=2.62)
b = K.teil('dach_kamin_b', 'dach', art='kamin', gewicht=1.4)
b.quader(-.25, -1.5, -.80, .25, 2.0, .80, 'kamin', ohne='uo')
b.quader(-.30, 2.0, -.85, .30, 2.12, .85, 'kamin', ohne='u')
for i in range(4):
    b.dreh(TOPF, 0, -.60 + i * .40, 5, 'ton', y0=2.12)
b.dreh([(.07, 0), (.07, 1.05), (.12, 1.07), (.0, 1.22)], 0, 1.2, 5, 'zink', y0=-.4)   # Zinkrohr mit Hut daneben

# ---------- Anbauten: Fallrohr, Hausnummer; dazu das Leben hinter den Fenstern (Rollo, geschlossene Läden, Gardine) als eigene Stücke in der Fensternische ----------
NISCHE = [(-.80, -.4), (.80, -.4), (.80, 3.2), (-.80, 3.2)]   # nur fürs Backen: die Stücke sitzen hinter der Wandebene in der Laibung, hinter den Sprossen und vor dem Glas (bei -19 cm)
b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.55)
b.dreh([(.05, 0), (.05, 3.0)], 0, .075, 5, 'zink')
for y in (.6, 2.4):
    b.quader(-.07, y, 0, .07, y + .03, .135, 'eisen', ohne='h')
b = K.teil('anbau_nummer', 'anbau', platz='grenze', hoehe=2.35, anteil=.07, geschosse='eg')
RE(b, -.075, -.055, .075, .055, .012, 'plakette')
b = K.teil('anbau_store', 'anbau', platz='mitte', hoehe=0, anteil=.17, geschosse='og', loch=NISCHE)       # Rollo: obere Hälfte des Fensters
RE(b, -.74, 1.55, .74, 2.95, -.1875, 'store')
b = K.teil('anbau_store_t', 'anbau', platz='mitte', hoehe=0, anteil=.07, geschosse='og', loch=NISCHE)     # Rollo fast ganz unten
RE(b, -.74, .62, .74, 2.95, -.188, 'store')
b = K.teil('anbau_persienne', 'anbau', platz='mitte', hoehe=0, anteil=.08, geschosse='og', loch=NISCHE)   # Läden geschlossen: Lamellen in der Öffnung; beide Flügel teilen sich ein Bild
o_ = b._insel()
b.viereck((-.74, 0, -.095), (0, 0, -.095), (0, 2.95, -.095), (-.74, 2.95, -.095), 'persienne', [(o_, 0), (o_ + .74, 0), (o_ + .74, 2.95), (o_, 2.95)])
b.viereck((0, 0, -.095), (.74, 0, -.095), (.74, 2.95, -.095), (0, 2.95, -.095), 'persienne', [(o_ + .74, 0), (o_, 0), (o_, 2.95), (o_ + .74, 2.95)])
RE(b, -.016, .0, .016, 2.95, -.090, 'grau')
b = K.teil('anbau_gardine', 'anbau', platz='mitte', hoehe=0, anteil=.3, geschosse='og', loch=NISCHE)      # Tüllgardine hinter der Scheibe
RE(b, -.74, .0, .74, 2.95, -.186, 'gardine')
b = K.teil('anbau_gardine_h', 'anbau', platz='mitte', hoehe=0, anteil=.16, geschosse='og', loch=NISCHE)   # Gardine nur links
RE(b, -.74, .0, -.08, 2.95, -.1865, 'gardine')

# ---------- Altbau (paris_alt): schlankes hohes Fenster in glattem Putzgewände, graue Lamellenläden, Eisenstange; rahmen-Teile ----------
WA, A0, A1 = .96, .46, 2.50
LA = bogen('gerade', -WA / 2, WA / 2, A0, A1)
PG = [(.11, 0), (.11, .018), (0, .018), (0, -.20)]


def alt(name, gewicht, auf_l=True, auf_r=True):
    b = K.teil(name, 'og', loch=LA, rahmen=1, breite=BA, gewicht=gewicht, familie='alt')
    b.zug(PG, offen(LA), 'stein', zu=False)
    b.profil([(0, A0 - .10), (.055, A0 - .10), (.075, A0 - .08), (.075, A0 - .01), (0, A0 + .012)], -WA / 2 - .13, WA / 2 + .13, 'stein', enden=True)
    if auf_l or auf_r:
        b.fenster(LA, .14, 'weiss', 'glas', nx=2, ny=3)
        gelaender(b, -WA / 2, WA / 2, A0 + .02, A0 + .62, -.04, 5, zier=False)
    for s, auf in ((-1, auf_l), (1, auf_r)):
        if auf:
            laden(b, min(s * (WA / 2 + .025), s * (WA / 2 + .495)), max(s * (WA / 2 + .025), s * (WA / 2 + .495)), A0 + .03, A1 - .02)
        else:
            laden(b, min(0, s * WA / 2) + .004, max(0, s * WA / 2) - .004, A0 + .01, A1 - .01, z0=-.075)
    marke(b, 0, .02); marke(b, HA - .02, HA)
    return b


alt('og_alt', 5); alt('og_alt_zu', 1.3, False, False); alt('og_alt_halb', 1.6, False, True)


def ega(name, art, gewicht, loch, **meta):
    return K.teil(name, 'eg', art=art, loch=loch, rahmen=1, breite=BA + .2, gewicht=gewicht, boden=1, **meta)


def altladen(name, gewicht, mschild, glas, mark, mmat='markise'):
    """Schmale Ladenfront aus Holz im Altbau: Pilaster, Brüstung, Tür links, Schriftfries, auf Wunsch Markise"""
    X = .98
    b = ega(name, 'laden', gewicht, [(-X, .03), (X, .03), (X, 3.08), (-X, 3.08)])
    for s in (-1, 1):
        b.quader(min(s * (X - .08), s * (X + .12)), 0, -.07, max(s * (X - .08), s * (X + .12)), 2.74, .055, 'lack', ohne='huo')
    b.quader(-X - .15, 2.74, 0, X + .15, 3.20, .09, 'lack', ohne='h')
    RE(b, -.84, 2.86, .84, 3.07, .092, mschild)
    b.profil([(0, 3.20), (.09, 3.20), (.15, 3.26), (.15, 3.29), (0, 3.32)], -X - .17, X + .17, 'lack', enden=True)
    b.quader(-.14, 0, -.10, X - .08, .60, .03, 'lack', ohne='hru')
    RE(b, -.14, .60, X - .08, 2.74, -.07, glas); RE(b, -X + .08, .10, -.14, 2.74, -.08, 'glas')
    b.quader(-.17, 0, -.08, -.11, 2.74, -.02, 'lack', ohne='hou')
    b.quader(-X + .08, 2.20, -.08, X - .08, 2.26, -.025, 'lack', ohne='hlr')
    b.quader(-X + .08, .10, -.085, -.17, .44, -.05, 'lack', ohne='hlru'); b.quader(-X + .08, 0, -.10, -.17, .10, .04, 'fuss', ohne='hlru')
    if mark:
        markise(b, -X - .16, X + .16, 2.72, .10, 2.20, 1.15, mmat, volant=.2)
    marke(b, HEA - .02, HEA)


altladen('eg_alt_laden', 2, 'schild_e', 'cafeglas', True, 'markise_r')
altladen('eg_alt_tabac', 2, 'schild_d', 'schaufenster', False)

XT = .53   # Haustür: schmales Blatt mit Feldern, Oberlicht mit Eisenstäben, glattes Steingewände, Stufe
LTA = [(-XT, .03), (XT, .03), (XT, 3.02), (-XT, 3.02)]
b = ega('eg_alt_tuer', 'tuer', 1, LTA)
b.zug([(.15, 0), (.15, .035), (0, .035), (0, -.24)], offen(LTA), 'stein', zu=False)
RE(b, -XT, .12, XT, 2.48, -.20, 'tuer')
b.quader(-XT, 2.48, -.21, XT, 2.56, -.15, 'lack', ohne='hlr')
RE(b, -XT, 2.56, XT, 3.02, -.22, 'glas')
for i in range(5):
    vstab(b, (-XT + (i + .5) * 2 * XT / 5, 2.56), (-XT + (i + .5) * 2 * XT / 5, 3.02), .024, -.212)
b.quader(-XT - .22, 0, -.24, XT + .22, .12, .30, 'fuss', ohne='hu')
agrafe(b, 2.99, 3.24, .15, .20, .07)
marke(b, HEA - .02, HEA)

LEA = [(-WA / 2, 1.05), (WA / 2, 1.05), (WA / 2, 2.95), (-WA / 2, 2.95)]   # Erdgeschossfenster mit Eisenstäben, ohne Läden
b = ega('eg_alt_fenster', 'fenster', 3, LEA)
b.zug(PG, offen(LEA), 'stein', zu=False)
b.profil([(0, .95), (.055, .95), (.075, .97), (.075, 1.04), (0, 1.062)], -WA / 2 - .13, WA / 2 + .13, 'stein', enden=True)
b.fenster(LEA, .14, 'weiss', 'glas', nx=2, ny=3)
for i in range(5):
    vstab(b, (-WA / 2 + (i + .5) * WA / 5, 1.06), (-WA / 2 + (i + .5) * WA / 5, 2.93), .026, -.05)
for y in (1.36, 2.64):
    b.quader(-WA / 2, y - .016, -.056, WA / 2, y + .016, -.042, 'eisen', ohne='hlr')
marke(b, 0, .02); marke(b, HEA - .02, HEA)

b = K.teil('sims_alt', 'sims', breite=1.2)   # Altbau: gezogenes Putzgesims, davor die halbrunde Zinkrinne auf Eisen
b.profil([(0, -.30), (.03, -.30), (.03, -.22), (.10, -.15), (.10, -.11), (.20, -.04), (.20, 0)], 0, 1.2, 'stein_g')
RI = [(.21 + .075 - .075 * math.cos(t), .02 - .075 * math.sin(t)) for t in np.linspace(0, math.pi, 5)]
b.profil(RI, 0, 1.2, 'zink'); b.profil([(z, y - .006) for z, y in RI][::-1], 0, 1.2, 'zink')
b.viereck((0, 0, .21), (1.2, 0, .21), (1.2, .03, 0), (0, .03, 0), 'zink')

b = K.teil('band_alt', 'band', breite=BA)    # glattes Putzband an den Geschossgrenzen
b.profil([(0, -.09), (.028, -.09), (.028, .08), (0, .10)], 0, BA, 'stein_g')

# Kleine Zinkgaube fürs steile Dach (lucarne à la capucine): Ursprung auf der Dachfläche, z zur Straße, der Körper läuft ins Dach zurück
WG, HGB = .86, 1.15
b = K.teil('dach_gaube', 'dach', art='gaube', gewicht=1)
LG = bogen('gerade', -WG / 2, WG / 2, .30, .30 + HGB)
GXA, GO, TG = WG / 2 + .10, .30 + HGB + .08, math.tan(R(33))   # das Dach steigt hinter der Gaube mit mindestens 35 Grad: was unter 33 Grad liegt, steckt immer im Dach
for s in (-1, 1):
    q = [(s * GXA, -.7, 0), (s * GXA, GO, 0), (s * GXA, GO, -GO / TG - .1), (s * GXA, -.25, -.1)]
    b.flaeche(q if s < 0 else q[::-1], 'zink')
    b.quader(min(s * WG / 2, s * GXA), -.7, -.04, max(s * WG / 2, s * GXA), GO, .02, 'weiss', ohne='hou')
RE(b, -WG / 2, -.7, WG / 2, .30, .0, 'zink'); RE(b, -WG / 2, .30 + HGB, WG / 2, GO, .02, 'weiss')
b.fenster(LG, .03, 'weiss', 'glas', nx=2, ny=2)
FG = .30 + HGB + .50
for s in (-1, 1):   # Dächlein mit Walm nach vorn
    q = [(s * (GXA + .12), GO - .04, .14), (0, FG, -.42), (0, FG, -FG / TG - .1), (s * (GXA + .12), GO - .04, -(GO - .04) / TG - .1)]
    b.flaeche(q if s < 0 else q[::-1], 'zink')
b.flaeche([(-GXA - .12, GO - .04, .14), (GXA + .12, GO - .04, .14), (0, FG, -.42)], 'zink')


# ---------- Kachelbare Flächen ----------
def kachel(schluessel, tex, breite, hell=None, farbe=(1, 1, 1), orm=False, n=1024, nn=None, fugen=None, kontrast=1.):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (paris_k_<schlüssel>), mit Farbstich und auf Wunsch mit Bandfugen:
    fugen = (Schichthöhe, Fugenbreite, Tiefe) in Metern zieht waagrechte Nuten ins Bild und ins Relief (refends des Sockelgeschosses)"""
    if REGELN or PROBE:
        return
    def hol(karte, daten, m=n):
        p = K._tex(tex, karte)
        return lade(p, m, daten)[:, :, :3] if p else None
    lin = von_srgb(hol('color', False))
    if hell:
        mit = np.maximum(lin.reshape(-1, 3).mean(0), .02)
        lin = (lin / mit) ** kontrast * hell
    lin = lin * np.array(farbe, np.float32)
    nm = hol('normal', True, nn or n)
    if fugen:
        def nut(m):
            y = (np.arange(m) + .5) / m * breite
            d = np.abs((y / fugen[0] + .5) % 1 - .5) * fugen[0]            # Abstand zur nächsten Fuge
            return np.clip(1 - d / (fugen[1] / 2), 0, 1), y
        g, _ = nut(n)
        lin = lin * (1 - .62 * g ** 1.3)[:, None, None]
        if nm is not None:
            m = nm.shape[0]
            g, y = nut(m)
            steig = np.gradient(-fugen[2] * g, y)                           # Steigung der Oberfläche nach oben
            v = nm * 2 - 1
            v[:, :, 1] += (-steig * 1.3)[:, None]
            v /= np.linalg.norm(v, axis=2, keepdims=True)
            nm = v * .5 + .5
    c = nach_srgb(np.clip(lin, 0, 1))
    d = 'paris_k_' + schluessel
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    if nm is not None:
        schreibe(os.path.join(K.aus, d + '_n.webp'), nm, 92)
        e['n'] = d + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), o, 90)
        e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


def zinkdach(schluessel, breite=2.6, bahnen=4, n=1024):
    """Zinkdach mit Leistendeckung (tasseaux): das Zinkfoto farblos, darauf je Bahn eine runde Leiste im Bild, im Relief und im Glanz,
    dazu versetzte Querfalze. Die Bahnen laufen im Bild senkrecht: auf dem Dach von der Traufe zum First"""
    if REGELN or PROBE:
        return
    tex = 'Metal061C'
    lin = von_srgb(lade(K._tex(tex, 'color'), n)[:, :, :3])
    lin = (lin / np.maximum(lin.reshape(-1, 3).mean(0), .02)) ** .3 * .80
    u = (np.arange(n) + .5) / n * breite
    wb = breite / bahnen
    d = np.abs((u / wb + .5) % 1 - .5) * wb                               # Abstand zur nächsten Leiste
    leiste = np.clip(1 - d / .028, 0, 1)                                  # Leiste 5,6 cm breit
    hoehe = np.sqrt(np.clip(1 - (d / .03) ** 2, 0, 1)) * .03
    schatten = np.clip(1 - np.abs(d - .045) / .03, 0, 1)                  # Schmutzrand neben der Leiste
    spalte = np.floor(u / wb + .5).astype(int) % bahnen
    v = (np.arange(n) + .5) / n * breite
    quer = np.zeros((n, n), np.float32)
    for s in range(bahnen):                                               # Querfalz je Bahn auf anderer Höhe
        vv = np.abs(((v - (.35 + s * .97) % breite) + breite / 2) % breite - breite / 2)
        quer[:, spalte == s] = np.clip(1 - vv / .012, 0, 1)[:, None]
    ton = 1 + .07 * np.sin(spalte * 2.4 + .7)                              # jede Bahn eine Spur heller oder dunkler
    lin = lin * (ton * (1 - .30 * schatten) * (1 + .16 * leiste))[None, :, None] * (1 - .38 * quer * (1 - leiste)[None, :])[:, :, None]
    c = nach_srgb(np.clip(lin, 0, 1))
    nm = lade(K._tex(tex, 'normal'), n, True)[:, :, :3] * 2 - 1
    nm[:, :, :2] *= .5
    nm[:, :, 0] += (-np.gradient(hoehe, u) * 1.6)[None, :]
    nm[:, :, 1] += -np.gradient(quer * .004, v, axis=0) * 1.5
    nm /= np.linalg.norm(nm, axis=2, keepdims=True)
    d_ = 'paris_k_' + schluessel
    schreibe(os.path.join(K.aus, d_ + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, d_ + '_c_k.webp'), halb(c), 86)
    schreibe(os.path.join(K.aus, d_ + '_n.webp'), nm * .5 + .5, 92)
    o = np.zeros((n, n, 3), np.float32)
    o[:, :, 0] = (1 - .35 * schatten)[None, :] * (1 - .3 * quer)
    o[:, :, 1] = np.clip(.40 + .25 * schatten[None, :] + .2 * (lade(K._tex(tex, 'rough'), n, True)[:, :, 0] - .5), .2, .9)
    schreibe(os.path.join(K.aus, d_ + '_orm.webp'), o, 90)
    K.kacheln[schluessel] = {'c': d_ + '_c.webp', 'c_k': d_ + '_c_k.webp', 'n': d_ + '_n.webp', 'orm': d_ + '_orm.webp', 'breite': breite}


kachel('quader', 'sandstone_blocks_08', 2.4, hell=.82)                                      # glatter Kalksteinquader mit feinen Fugen
kachel('refends', 'sandstone_blocks_08', 2.4, hell=.80, fugen=(.48, .05, .022))             # derselbe Stein mit Bandfugen fürs Sockelgeschoss: genau auf den fünf Lagerfugen des Fotos
kachel('putz', 'Plaster001', 2.0, hell=.84, nn=512)                                          # glatter gestrichener Putz der Altbauten und Brandwände
kachel('brique', 'Bricks101', 2.0, farbe=(.80, .72, .70), nn=512)                            # roter Ziegel der Sozialbauten um 1910
kachel('ocre', 'Bricks105', 2.4, hell=1., farbe=(.56, .42, .26), nn=512)                     # heller ockergelber Ziegel (brique de Vaugirard)
zinkdach('zink')

# ---------- Regeln ----------
CREME = ['#e6d9be', '#dfd1b4', '#e9dec6', '#d8caad', '#e2d5b9', '#d2c5aa', '#ddd3bd', '#cdc2ac']     # Pariser Kalkstein: blond bis grau gealtert
LACK_F = ['#16243d', '#183024', '#3f1216', '#121315', '#24364a', '#173638', '#2e2016', '#4a1414', '#1a2740', '#1c2e22', '#0f1f33', '#28221c']   # Tore und Ladenfronten: Nachtblau, Flaschengrün, Bordeaux, Schwarz
ZINK_F = ['#98a5af', '#8c99a4', '#a1acb4', '#8894a1', '#9ba4a9', '#93a1ad']
REFENDS = {'name': 'refends', 'kachel': 'refends', 'nur': 'eg', 'abplatzen': 0, 'feucht': .5, 'algen': .1, 'flecken': .4}
PUTZ_BW = {'name': 'putz', 'kachel': 'putz', 'nur': 'eg', 'abplatzen': 0, 'feucht': .4, 'algen': .1, 'flecken': .7}
MANS = lambda kamine: {'form': 'mansarde', 'neigung': 13, 'ueberstand': .05, 'kachel': 'zink', 'farben': ZINK_F, 'kamine': kamine}

K.regeln = {   # Haussmann
    'feld': [2.5, 3.3], 'geschoss': HG, 'erdgeschoss': HE, 'rand': .12,
    'wand': {'name': 'quader', 'kachel': 'quader', 'abplatzen': 0, 'feucht': .3, 'algen': .04, 'flecken': .42, 'eg': 'refends', 'egAnteil': 1},
    'waende': [REFENDS, PUTZ_BW],
    'brandwand': {'art': 'putz', 'farbe': '#bdb5a4'},
    'farben': {'wand': CREME, 'akzent': LACK_F},
    'dach': MANS(2.4),
    'haus': {'breite': [13, 22], 'traufsprung': .5},
    'balkon': 0, 'edel': 0, 'band': 1, 'baender': 'alle', 'dg': 1, 'krone': 0, 'symmetrie': .6,
    'tueren': {'abstand': 17, 'mitte': .6, 'wand': 5.0}, 'hof': {'fenster': .8},
}
REGELN_ALT = {   # ältere Putzhäuser
    'feld': [1.95, 2.6], 'geschoss': HA, 'erdgeschoss': HEA, 'rand': .15,
    'wand': {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .55, 'algen': .12, 'flecken': .7},
    'brandwand': {'farbe': '#b3ab9c'},
    'farben': {'wand': ['#e9e3d3', '#e2dccb', '#ece8dc', '#d9d2bf', '#e6dcc4', '#d6d3c8', '#e0d3b6', '#cfc8b8', '#ddd8cc', '#e8ddc8'], 'akzent': LACK_F + ['#55191a', '#2c4636', '#213b57']},
    'dach': {'form': 'sattel', 'neigung': 40, 'ueberstand': .12, 'kachel': 'zink', 'farben': ZINK_F + ['#7d8792', '#a69a8c'], 'kamine': 1.7, 'gauben': {'anteil': .75, 'abstand': 2.6, 'hoch': .22}},
    'haus': {'breite': [5.5, 10.5], 'traufsprung': 2.6},
    'balkon': 0, 'edel': 0, 'band': .8, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': .25,
    'tueren': {'abstand': 9, 'mitte': .3, 'wand': 2.6}, 'hof': {'fenster': .7},
}
ZIEGEL = lambda name, kach, farben, gew: {'name': name, 'kachel': kach, 'abplatzen': 0, 'feucht': .3, 'algen': .05, 'flecken': .45, 'gewicht': gew, 'farben': farben, 'eg': 'refends', 'egAnteil': .8}
REGELN_BRIQUE = {   # Ziegel und Stein, 1900 bis 1930
    'feld': [2.5, 3.3], 'geschoss': 3.05, 'erdgeschoss': 3.9, 'rand': .12,
    'wand': ZIEGEL('brique', 'brique', ['#ffffff', '#f4e8e0', '#e8dad2', '#fff2e8'], 1.5),
    'waende': [ZIEGEL('ocre', 'ocre', ['#ffffff', '#f2ead8', '#e9dfca'], 1), {**REFENDS, 'farben': ['#e9e0cb', '#e2d8c2', '#ece5d4']}],
    'brandwand': {'farbe': '#b8b0a0'},
    'farben': {'wand': ['#ffffff'], 'akzent': LACK_F},
    'dach': MANS(2.0),
    'haus': {'breite': [14, 24], 'traufsprung': .3},
    'balkon': 0, 'edel': 0, 'band': 1, 'baender': 'alle', 'dg': 1, 'krone': 0, 'symmetrie': .5,
    'tueren': {'abstand': 15, 'mitte': .5, 'wand': 4.0}, 'hof': {'fenster': .8},
}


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

ALLE = '_alle_paris.json'   # alle Teile mit ihren Angaben, wie sie aus dem Backen kommen: Vorlage der Spielarten, wird nicht ausgeliefert
# Hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))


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
        c = o.copy(); c.data = o.data.copy(); K.sc.collection.objects.link(c); c.select_set(True); kopien.append(c)
        co = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get('co', co)
        c.data.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
        o.hide_render = True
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
    K.fertig(None)
    os.replace(os.path.join(K.aus, 'paris.json'), os.path.join(K.aus, ALLE))


# ---------- Spielarten: dieselben Teile (paris.glb) und Bilder, andere Auswahl, Gewichte und Regeln ----------
def spielart(name, liste, regeln, kacheln):
    """liste: [(Teilname, {Angaben, die für diese Spielart anders sind; None löscht eine Angabe})]. Ein Teil darf mehrfach vorkommen (etwa als og und eg)"""
    js = json.load(open(os.path.join(K.aus, ALLE), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    if REGELN:   # Rolle und Angaben aus diesem Skript, Maße und Bildausschnitte aus dem letzten Backen
        for t in K.teile:
            nach[t.name].update(rolle=t.rolle, **t.meta)
    teile = []
    for tn, anders in liste:
        t = dict(nach[tn]); t.update(anders)
        if t['rolle'] in ('dg', 'anbau'):
            t.pop('loch', None)   # galt nur fürs Backen
        teile.append({k: v for k, v in t.items() if v is not None})
    js.update(name=name, regeln=regeln, teile=teile, kacheln={k: js['kacheln'][k] for k in kacheln})
    if name != 'paris':
        js['glb'] = 'paris'
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


T = lambda name, **anders: (name, anders)
LEBEN = [T('anbau_store'), T('anbau_store_t'), T('anbau_persienne'), T('anbau_gardine'), T('anbau_gardine_h')]
KAMINE = [T('dach_kamin_a'), T('dach_kamin_b')]

spielart('paris', [T('og_a', gewicht=1.2), T('og_b'), T('og_c', gewicht=.7), T('og_na'), T('og_nb'), T('dg_lukarne'), T('dg_oeil'),
    T('eg_laden_a'), T('eg_laden_b'), T('eg_laden_c'), T('eg_tor'), T('eg_fenster'), T('sims'), T('band'), T('sockel'), T('lauf_balkon_a'), T('lauf_balkon_b'),
    *KAMINE, T('anbau_rohr'), T('anbau_nummer'), *LEBEN], K.regeln, ['quader', 'refends', 'putz', 'zink'])

spielart('paris_alt', [T('og_alt'), T('og_alt_zu'), T('og_alt_halb'), T('eg_alt_laden'), T('eg_alt_tabac'), T('eg_alt_tuer'), T('eg_alt_fenster'),
    T('sims_alt'), T('band_alt'), T('sockel'), T('dach_gaube'), T('dach_kamin_b', gewicht=2), T('dach_kamin_a', gewicht=.6),
    T('anbau_rohr', anteil=.7), T('anbau_nummer', anteil=.1), T('anbau_gardine', anteil=.25, hoehe=-.1), T('anbau_store', anteil=.1, hoehe=-.25)], REGELN_ALT, ['putz', 'zink'])

spielart('paris_brique', [T('og_c', gewicht=1), T('og_a', familie='c', gewicht=.5), T('og_b'), T('og_na'), T('og_nb'), T('dg_lukarne'), T('dg_oeil', gewicht=.5),
    T('eg_alt_tuer', breite=BF, gewicht=1), T('eg_alt_fenster', breite=BF, gewicht=4), T('eg_alt_laden', breite=BF, gewicht=1), T('eg_alt_tabac', breite=BF, gewicht=1),
    T('sims'), T('band'), T('sockel'), T('lauf_balkon_a', ebene=[-1], anteil=.6), T('lauf_balkon_b', ebene=[-1], anteil=.6),
    *KAMINE, T('anbau_rohr', anteil=.7), T('anbau_nummer'), *LEBEN], REGELN_BRIQUE, ['brique', 'ocre', 'refends', 'zink'])

# ---------- Vorschau ----------
if len(a) > 2 and not REGELN:
    for t in K.teile:
        if t.name not in ('sims', 'band', 'sockel') and t.rolle in ('sims', 'sockel', 'band'):
            t.rolle = 'aus'
    K.vorschau(a[2], reihen=[['eg_laden_a', 'eg_tor', 'eg_laden_b', 'eg_fenster', 'eg_laden_c'], ['og_na', 'og_na', 'og_nb', 'og_nb', 'og_na'], ['og_a', 'og_b', 'og_c', 'og_a', 'og_b'], ['dg_lukarne', 'dg_oeil', 'dg_lukarne', 'og_alt', 'og_alt_halb']],
               wand=(.74, .66, .50), akzent=(.02, .05, .12), feld=BF)
