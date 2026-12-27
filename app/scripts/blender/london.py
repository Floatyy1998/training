# Bausatz London: Großbritannien und Irland. Ein Backlauf, sieben Spielarten (je eine JSON und GLB, dieselben Bilder):
#   london          georgianische Reihenhäuser (Bloomsbury, Islington, Dublin): gelber Londoner Ziegel, weiße Schiebefenster mit Sprossen unter
#                   gefächerten Ziegelstürzen, hohe Fenster im ersten Stock, Stuck-Erdgeschoss mit Bandfugen, Tür mit Oberlicht im Bogen,
#                   schwarzes Speergitter vor dem Lichtgraben, Brüstung vor dem Dach, Kamine mit Topfreihen
#   london_stuck    weiße Stuckzeilen (Kensington, Belgravia, Brighton, Cheltenham): Säulenvorbau, durchlaufender Eisenbalkon, Giebelfenster
#   london_rot      viktorianische Reihenhäuser aus rotem Ziegel (Vororte, Manchester, Liverpool, Belfast): Erker über zwei Geschosse, Schieferdach
#   london_laden    Geschäftsstraße: Ladenfronten und Pub mit englischen Schildern unter Ziegelgeschossen
#   london_schott   schottische Mietshäuser aus grau-gelbem Sandstein (Edinburgh, Glasgow): Fensterrahmen aus Stein, Treppengiebel, Steinkamine
#   london_dorf     Dorf aus honigfarbenem Kalkstein (Cotswolds): Steinpfostenfenster mit Tropfleiste, Brettertür, steiles Steinplattendach
#   london_irland   bunt gestrichene Putzhäuser irischer Kleinstädte (Dingle, Kinsale) mit Ladenfronten und Schieferdach
# Aufruf: blender -b --factory-startup -P london.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_PROBE=1: nur die rohen Teile mit ihren Materialien rendern (ohne Backen), RAMPE_PROBE=2: nur Flächen und Dreiecke drucken, RAMPE_NUR=name,name: nur diese Teile
import bpy, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb

R = math.radians
a = argumente()
PROBE = os.environ.get('RAMPE_PROBE')
REGELN = bool(os.environ.get('RAMPE_REGELN'))   # nur die Regelsätze der Spielarten neu schreiben (Teile und Bilder bleiben, wie sie zuletzt gebacken wurden)
ATT = .95                      # Brüstung über der Wandkrone: Gesims und Abdeckstein sind dafür gebaut
ZG = 1.25                      # so weit vor der Wand steht das Gitter am Lichtgraben
WORTE = ['BAKERY', 'BOOKSHOP', 'THE RED LION', 'TEA ROOMS', 'INN']   # allgemeine Wörter und der häufigste Pubname des Landes, keine Marken
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'london_schrift.png')


def schriftbogen(pfad):
    """Ein Bild mit allen Wörtern untereinander (weiß auf schwarz, jedes Feld 8:1); die Schilder holen sich ihr Feld daraus"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(WORTE)
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(WORTE):
        c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.size = 1; c.space_character = 1.16; c.materials.append(m)
        o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [p[0] for p in o.bound_box], [p[1] for p in o.bound_box]
        s = min(7.3 / max(max(xs) - min(xs), .01), .70 / max(max(ys) - min(ys), .01))
        o.scale = (s, s, s); o.location = (-(min(xs) + max(xs)) / 2 * s, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * s, 0)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(8, n); cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1024, 128 * n; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


if not REGELN:
    schriftbogen(SCHRIFT)
K = Bausatz('london', a[0], a[1])
BILD = bpy.data.images.load(SCHRIFT)

# ---------- Materialien ----------
RUSS = (.075, .068, .06)   # Stadtruß statt Erde: sitzt in allen Ritzen und unter allen Simsen
K.foto('stuck', 'Plaster001', 2.0, tint='wand', hell=.86, schmutz=.55, var=.07, streifen=.4, relief=.35, kante=.006, dreck=RUSS, dichte=.72)                       # gestrichener Stuck und behauener Stein: nimmt die Hausfarbe an
K.foto('stein', 'Marble005', 1.6, hell=.64, farbe=(1., .97, .91), schmutz=.6, var=.13, streifen=.4, relief=.4, kante=.007, rau_fest=.78, patina=.3, dreck=RUSS, dichte=.85)   # Portlandstein: Bänke, Stufen, Abdecksteine
K.foto('stock', 'yellow_brick', 2.0, schmutz=.6, var=.1, streifen=.3, relief=1.1, kante=.005, dreck=RUSS, dichte=.42)                                    # Ziegel der Kamine: nur von weitem zu sehen, darum grob im Bild
K.foto('rotz', 'Bricks101', 2.0, farbe=(.86, .74, .72), schmutz=.6, var=.1, streifen=.3, relief=1.1, kante=.005, dreck=RUSS, dichte=.42)
K.foto('steinw', 'sandstone_blocks_05', 3.0, tint='wand', hell=.80, schmutz=.65, var=.1, streifen=.35, relief=.9, kante=.008, dreck=RUSS, dichte=.42)   # Quader für Giebel und Steinkamine
K.foto('schiefer', 'grey_roof_tiles_02', 1.5, farbe=(.78, .80, .86), schmutz=.4, var=.1, streifen=.15, relief=1.2, kante=0, dichte=.45)


def glasur(name):
    """Glasierte Riemchen am Pub und an Ladenbrüstungen: im Verband, glänzend, jede Kachel etwas anders; nimmt die Akzentfarbe an"""
    k = K._neu(name, 'akzent', .7)
    bw, bh = .225, .075
    reihe = k.math('FLOOR', k.math('DIVIDE', k.y, bh))
    xs = k.plus(k.math('DIVIDE', k.x, bw), k.mal(k.math('MODULO', reihe, 2.), .5))
    fx, fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', xs), .5)), k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, bh)), .5))
    fuge = k.math('MAXIMUM', k.spanne(fx, .478, .488, 0, 1), k.spanne(fy, .435, .46, 0, 1))
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', xs), reihe, 0.))
    ton = k.spanne(w.outputs['Value'], 0, 1, .50, .70)
    c = k.mix(fuge, k.vek(ton, ton, ton), (.34, .33, .31))
    c, r, nrm = K._altern(k, c, k.spanne(fuge, 0, 1, .14, .8), .45, .05, .25, 0, RUSS, 0, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., fuge), .5, .003, nrm))


glasur('fliese')
K.lack('weiss', 'PaintedWood009C', 1.1, tint=None, hell=.76, schmutz=.5, abrieb=.25, dichte=.85)                                                                     # weiß gestrichene Fensterrahmen
K.lack('lack', 'PaintedWood009C', 1.1, hell=.72, schmutz=.5, abrieb=.35, dichte=.85)
K.lack('bretter', 'PaintedWood009C', 1.1, hell=.62, bretter=.15, schmutz=.6, abrieb=.6, dichte=.85)
K.glas('glas', vorhang=.45)
K.eisen('eisen', rost=.18)
K.farbton('blei', (.30, .32, .34), rau=.55, schmutz=.4, var=.15, dichte=.45)                  # Bleiblech auf Erkern und Gauben
K.farbton('ton', (.50, .21, .11), rau=.85, schmutz=.75, var=.22, dichte=.5)                   # Kamintöpfe aus Ton, oben schwarz vom Rauch
K.farbton('messing', (.72, .52, .16), rau=.32, schmutz=.35, var=.08, dichte=.7)
K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
K.farbton('vorhang', (.80, .78, .72), rau=.9, schmutz=.2, var=.1, dichte=.4)                  # Rollo

def gardine(name):
    """Tüllgardine hinter der Scheibe: halb durchsichtig, feine senkrechte Falten"""
    k = K._neu(name, None, .4)
    falten = k.spanne(k.rauschen(12, 2, sx=1, sy=.04, versatz=3.1), .3, .7, .6, 1.)
    k.fertig(k.farbmal((.40, .40, .385), k.vek(falten, falten, falten)), .35, None, glas=.55)


gardine('gardine')
K.farbton('plastik', (.72, .72, .70), rau=.5, schmutz=.6, var=.1, dichte=.5)                  # Schüssel, Alarmkasten
K.farbton('markise', (.62, .58, .50), rau=.9, tint='akzent', schmutz=.5, var=.14, dichte=.5)
K.farbton('topf', (.30, .13, .07), rau=.85, schmutz=.5, var=.2, dichte=.5)                    # Blumenkasten


def tuerlack(name, felder, hell=.70):
    """Glänzend lackierte Haustür mit erhabenen Feldern: die Felder sind gerechnet, das Türblatt bleibt eine Fläche"""
    k = K._neu(name, 'akzent', .95)
    c = k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(hell / max(x, .02)) for x in K._mittel('PaintedWood009C')))
    hoch = rille = None
    for xa, ya, xb, yb in felder:
        d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, (xa + xb) / 2)), (xb - xa) / 2), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, (ya + yb) / 2)), (yb - ya) / 2))
        f, r = k.spanne(d, -.04, -.012, 1., 0.), k.spanne(k.math('ABSOLUTE', k.plus(d, .004)), .0, .009, 1., 0.)
        hoch, rille = (f, r) if hoch is None else (k.math('MAXIMUM', hoch, f), k.math('MAXIMUM', rille, r))
    c = k.farbmal(c, k.vek(*[k.spanne(rille, 0, 1, 1., .45)] * 3))
    c, r, nrm = K._altern(k, c, .3, .45, .06, .15, 0, RUSS, .003, .3, (.30, .22, .15))
    k.fertig(c, r, k.relief(k.plus(k.mal(hoch, .010), k.mal(rille, -.006)), 1., 1., nrm))


def bogenziegel(name, H, farbe=(.36, .14, .08)):
    """Gefächerter Sturz aus geschliffenen Ziegeln: feine helle Fugen, die von einem Punkt unter dem Fenster ausstrahlen"""
    k = K._neu(name, None, 1.)
    u = k.math('DIVIDE', k.x, k.plus(.072, k.mal(k.math('SUBTRACT', k.y, H), .085)))
    fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', u), .5)), .43, .49, 0, 1)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D'); k.setze(w.inputs['W'], k.math('FLOOR', u))
    c = k.mix(fuge, k.mix(w.outputs['Value'], farbe, tuple(x * 1.4 for x in farbe)), (.52, .48, .42))
    c, r, nrm = K._altern(k, c, .85, .65, .1, .4, 0, RUSS, 0, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., fuge), .5, .003, nrm))
    return name


def schild(name, zeile, x0, y0, w, h, grund, schrift, achse='x', glanz=.4):
    """Schild mit einem Wort aus dem Schriftbogen. x0, y0, w, h: Feld der Schrift auf dem Teil (8:1). achse 'z': Nasenschild quer zur Wand, von beiden Seiten lesbar"""
    k = K._neu(name, None, 1.3)
    if achse == 'x':
        u = k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), w)
    else:
        u = k.math('DIVIDE', k.math('SUBTRACT', k.z, x0), w)
        s = k.n('ShaderNodeSeparateXYZ'); k.setze(s.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Normal'])
        re = k.math('GREATER_THAN', s.outputs[0], 0.)
        u = k.plus(k.mal(re, k.math('SUBTRACT', 1., u)), k.mal(k.math('SUBTRACT', 1., re), u))
    v = k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h)
    t = k.n('ShaderNodeTexImage', extension='CLIP'); t.image = BILD
    k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.plus(v, zeile), len(WORTE)), 0.))
    m = k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .04), k.spanne(v, 1., .96)))
    c = k.mix(m, grund, schrift)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .82, 1.06)] * 3))
    c, r, nrm = K._altern(k, c, glanz, .5, .06, .3, 0, RUSS, .003, 0, None)
    k.fertig(c, r, nrm)


def schaufenster(name):
    """Schaufenster: spiegelndes Glas, dahinter im Halbdunkel Regale voller Ware"""
    k = K._neu(name, None, .55)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, .12)), k.math('FLOOR', k.math('DIVIDE', k.y, .19)), 0.))
    brett = k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, .38)), .0, .16, 0, 1)   # dunkle Fuge unter jedem Regalbrett
    da = k.spanne(w.outputs['Value'], .30, .36, .25, 1.)   # nicht jedes Fach ist voll
    c = k.farbmal(k.mix(.87, w.outputs['Color'], (.30, .24, .17)), k.vek(*[k.mal(k.mal(k.mal(brett, da), .17), k.spanne(k.y, 2.3, .9, .3, 1.))] * 3))
    k.fertig(c, .08, None, glas=1.)


def sonderglas(name, art):
    """blei: Bleiverglasung in Rauten (Dorf); bunt: farbige Scheibchen in der Haustür; aetz: geätztes milchiges Glas im Pub"""
    k = K._neu(name, None, .8)
    if art == 'aetz':
        mu = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, k.y), .085)), .5)), .34, .38, 0, 1)
        return k.fertig(k.mix(mu, (.33, .35, .34), (.25, .27, .27)), .3, None, glas=.8)
    if art == 'bunt':
        w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, .075)), k.math('FLOOR', k.math('DIVIDE', k.y, .095)), 0.))
        fx, fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .075)), .5)), k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .095)), .5))
        linie = k.spanne(k.math('MAXIMUM', fx, fy), .41, .46, 0, 1)
        bunt = k.spanne(w.outputs['Value'], .72, .76)   # die meisten Scheibchen sind blass, einige rot, blau oder gelb
        c = k.mix(linie, k.mix(bunt, (.10, .12, .10), k.farbmal(k.mix(.8, w.outputs['Color'], (.34, .13, .05)), (.42, .42, .42))), (.05, .05, .05))
        return k.fertig(c, k.spanne(linie, 0, 1, .1, .6), None, glas=k.math('SUBTRACT', 1., linie))
    ra = .105
    p, q = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, k.mal(k.y, .62)), ra)), .5)), k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.math('SUBTRACT', k.x, k.mal(k.y, .62)), ra)), .5))
    linie = k.spanne(k.math('MAXIMUM', p, q), .43, .47, 0, 1)
    c = k.mix(linie, k.mix(k.spanne(k.rauschen(.8, 2, versatz=4.4), .3, .7), (.035, .045, .05), (.07, .085, .09)), (.13, .13, .135))
    k.fertig(c, k.spanne(linie, 0, 1, .07, .6), k.relief(linie, .5, .004), glas=k.math('SUBTRACT', 1., linie))


def pflanzen(name):
    """Blumenkasten und Ampel: dichtes Grün mit roten und rosa Blüten"""
    k = K._neu(name, None, .6)
    g = k.mix(k.rauschen(11, 3, versatz=2.2), (.03, .09, .02), (.13, .24, .05))
    c = k.mix(k.spanne(k.rauschen(34, 2, versatz=3.3), .60, .66), g, k.mix(k.spanne(k.rauschen(4, 2, versatz=7.1), .4, .6), (.62, .04, .08), (.78, .42, .55)))
    k.fertig(c, .8, k.relief(k.rauschen(26, 3, versatz=1.1), 1., .04))


def plakette(name):
    """Blaue Gedenktafel: runde Scheibe mit weißem Rand und angedeuteten Schriftzeilen"""
    k = K._neu(name, None, 1.)
    r = k.math('SQRT', k.plus(k.mal(k.x, k.x), k.mal(k.y, k.y)))
    ring = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', r, .205)), .005, .011, 1, 0)
    zeile = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.plus(k.math('DIVIDE', k.y, .07), .5)), .5)), .16, .24, 1, 0)
    wort = k.mal(k.mal(zeile, k.spanne(r, .15, .13)), k.spanne(k.rauschen(55, 1, sy=.02, versatz=5.5), .42, .5))
    k.fertig(k.mix(k.math('MAXIMUM', ring, wort), (.02, .09, .34), (.78, .78, .74)), .35, None)


for H_ in (1.2, 1.78, 2.25):
    bogenziegel('bogenz%d' % round(H_ * 100), H_)
TUERFELDER = [(-.40, .50 + .12, -.04, .50 + .62), (.04, .62, .40, 1.12), (-.40, 1.24, -.04, 1.92), (.04, 1.24, .40, 1.92), (-.40, 2.04, -.04, 2.50), (.04, 2.04, .40, 2.50)]
tuerlack('tuer6', [(xa, ya - .50, xb, yb - .50) for xa, ya, xb, yb in TUERFELDER])   # sechs Felder, Türblatt von y = 0 bis 2,1
schild('schild_a', 0, -1.16, 2.985, 2.32, .29, (.022, .022, .024), (.80, .60, .20))               # schwarz mit Gold
schild('schild_b', 1, -1.16, 2.985, 2.32, .29, (.74, .70, .60), (.30, .04, .03))                  # cremeweiß mit Dunkelrot
schild('schild_p', 2, -1.20, 2.99, 2.40, .30, (.020, .020, .022), (.82, .62, .20))                # Pub
schild('schild_t', 3, -1.16, 2.985, 2.32, .29, (.04, .10, .07), (.80, .74, .58))                  # dunkelgrün mit Elfenbein
schild('schild_n', 4, -.47, -.57, 2.1, .2625, (.30, .03, .03), (.82, .64, .22), achse='z')      # Nasenschild am Pub
schaufenster('schaufenster'); sonderglas('bleiglas', 'blei'); sonderglas('buntglas', 'bunt'); sonderglas('aetzglas', 'aetz'); pflanzen('gruen'); plakette('plakette')

# ---------- Bauhilfen ----------
I = lambda x, y, z: (x, y, z)


def RE(b, x0, y0, x1, y1, z, mat, f=I):
    """Rechteck in der Ebene z, schaut nach vorn. f: Abbildung in eine schräge Ebene (Erker)"""
    b.viereck(f(x0, y0, z), f(x1, y0, z), f(x1, y1, z), f(x0, y1, z), mat)


def kasten(b, x0, y0, z0, x1, y1, z1, mat, ohne='', f=I):
    """Kasten wie Bau.quader, aber durch f in eine schräge Ebene gestellt. Der Mantel um die längste Achse wird in einem Stück abgewickelt (eine Insel im Atlas statt vier)"""
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    S = {'v': ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), 'h': ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)), 'l': ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)),
         'r': ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)), 'o': ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)), 'u': ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))}
    o, c, mantel = b._insel(), 0., ''
    if dy >= dx and dy >= dz:    # stehend: vorn, rechts, hinten, links nebeneinander
        mantel = 'vrhl'
        for n, w in zip(mantel, (dx, dz, dx, dz)):
            if n not in ohne:
                b.viereck(*[f(*q) for q in S[n]], mat, [(o + c, 0), (o + c + w, 0), (o + c + w, dy), (o + c, dy)]); c += w
    elif dx >= dz:               # liegend: vorn, oben, hinten, unten übereinander
        mantel = 'vohu'
        uvs = {'v': lambda c, w: [(o, c), (o + dx, c), (o + dx, c + w), (o, c + w)], 'o': lambda c, w: [(o, c), (o + dx, c), (o + dx, c + w), (o, c + w)],
               'h': lambda c, w: [(o + dx, c + w), (o, c + w), (o, c), (o + dx, c)], 'u': lambda c, w: [(o, c), (o + dx, c), (o + dx, c + w), (o, c + w)]}
        for n, w in zip(mantel, (dy, dz, dy, dz)):
            if n not in ohne:
                b.viereck(*[f(*q) for q in S[n]], mat, uvs[n](c, w)); c += w
    for n in 'vhlrou':
        if n not in mantel and n not in ohne:
            b.viereck(*[f(*q) for q in S[n]], mat)


def stange(b, p, q, d, mat, n=3, spitze=0.):
    """Dünner Stab zwischen zwei beliebigen Punkten, auf Wunsch mit Speerspitze am Ende q. Mantel und Spitze sind in einem Stück abgewickelt: eine Insel je Stab"""
    p, q = np.array(p, float), np.array(q, float)
    L = float(np.linalg.norm(q - p)); ax = (q - p) / L
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    o, w = b._insel(), d * math.sin(math.pi / n)
    hs = math.hypot(spitze, d / 2)
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, L), (o + i * w, L)])
        if spitze:
            b.flaeche([tuple(q + ring[i]), tuple(q + ring[j]), tuple(q + ax * spitze)], mat, [(o + i * w, L), (o + (i + 1) * w, L), (o + (i + .5) * w, L + hs)])


def gitter(b, pa, pb, y0, y1, n, mat='eisen', d=.024, holme=(.1, .92), f=I, sp=.09):
    """Speergitter von pa nach pb (x, z): n Stäbe mit Spitze, zwei Holme"""
    (xa, za), (xb, zb) = pa, pb
    for i in range(n):
        t = (i + .5) / n
        x, z = xa + (xb - xa) * t, za + (zb - za) * t
        stange(b, f(x, y0, z), f(x, y1 - sp, z), d, mat, spitze=sp)
    for t in holme:
        y = y0 + (y1 - y0) * t
        stange(b, f(xa, y, za), f(xb, y, zb), d * 1.3, mat, n=4)


def bank(b, w, y=0., aus=.06, ueber=.06, dick=.085, mat='stein'):
    """Schmale Fensterbank aus Stein mit Tropfkante"""
    b.profil([(0, y - dick), (aus - .015, y - dick), (aus, y - dick + .015), (aus, y - .008), (0, y + .012)], -w / 2 - ueber, w / 2 + ueber, mat, enden=True)


def sash(b, x0, x1, y0, y1, z, nx=3, no=2, nu=2, f=I, teil=.5, auf=0., rollo=0., netz=0., glas='glas', fu=.032, st=.042, sp=.019):
    """Schiebefenster: oberer Flügel vorn, unterer dahinter. nx Scheiben nebeneinander, no und nu Scheibenreihen oben und unten.
    z: Ebene des Futters; teil: Lage der Mitte; auf: unterer Flügel so weit hochgeschoben; rollo, netz: Anteil der oberen bzw. unteren Scheibe hinter Rollo bzw. Gardine"""
    r = lambda xa, ya, xb, yb, zz, m='weiss': b.viereck(f(xa, ya, zz), f(xb, ya, zz), f(xb, yb, zz), f(xa, yb, zz), m)
    r(x0, y0, x0 + fu, y1, z); r(x1 - fu, y0, x1, y1, z); r(x0 + fu, y1 - fu, x1 - fu, y1, z); r(x0 + fu, y0, x1 - fu, y0 + fu, z)
    xa, xb, ya, yb = x0 + fu, x1 - fu, y0 + fu, y1 - fu
    ym, zo, zu, mr, ur = ya + (yb - ya) * teil, z - .014, z - .05, .019, .065
    g0, g1 = xa + st, xb - st
    # oberer Flügel: Mittelholm, Seiten, oben, Glas, Sprossen
    r(xa, ym - mr, xb, ym + mr, zo); r(xa, ym + mr, g0, yb, zo); r(g1, ym + mr, xb, yb, zo); r(g0, yb - st, g1, yb, zo)
    r(g0, ym + mr, g1, yb - st, zo - .012, glas)
    b.viereck(f(xa, ym - mr, zu), f(xb, ym - mr, zu), f(xb, ym - mr, zo), f(xa, ym - mr, zo), 'weiss')
    for i in range(1, nx):
        x = g0 + (g1 - g0) * i / nx
        r(x - sp / 2, ym + mr, x + sp / 2, yb - st, zo - .005)
    for j in range(1, no):
        y = ym + mr + (yb - st - ym - mr) * j / no
        r(g0, y - sp / 2, g1, y + sp / 2, zo - .005)
    if rollo:
        r(g0, yb - st - (yb - st - ym - mr) * min(1., rollo), g1, yb - st, zo - .009, 'vorhang')
    # unterer Flügel, sichtbar bis unter den Mittelholm
    u0, u1 = ya + auf, ym - mr
    if auf:
        r(xa, ya, xb, u0, zu - .03, 'dunkel')
    r(xa, u0, g0, u1, zu); r(g1, u0, xb, u1, zu); r(g0, u0, g1, u0 + ur, zu)
    r(g0, u0 + ur, g1, u1, zu - .012, glas)
    for i in range(1, nx):
        x = g0 + (g1 - g0) * i / nx
        r(x - sp / 2, u0 + ur, x + sp / 2, u1, zu - .005)
    for j in range(1, nu):
        y = u0 + ur + (ym + mr - ya - ur) * j / nu
        if y < u1 - .03:
            r(g0, y - sp / 2, g1, y + sp / 2, zu - .005)
    if netz:
        r(g0, u0 + ur, g1, u0 + ur + (u1 - u0 - ur) * min(1., netz), zu - .009, 'gardine')


T_G = .11   # Fenster sitzen 11 cm hinter der Wandflucht, die Laibung ist weiß gestrichen


def georg(b, W, H, nx, no, nu, sturz=True, mitbank=True, **kw):
    """Georgianisches Fenster in der Ziegelwand: weiße Laibung, Schiebefenster, Steinbank, gefächerter Ziegelsturz"""
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    b.zug([(.016, .006), (0, .006), (0, -T_G)], L, 'stuck')
    sash(b, -W / 2, W / 2, 0, H, -T_G, nx, no, nu, **kw)
    if mitbank:
        bank(b, W)
    if sturz:
        b.viereck((-W / 2 - .012, H - .004, .009), (W / 2 + .012, H - .004, .009), (W / 2 + .16, H + .27, .009), (-W / 2 - .16, H + .27, .009), 'bogenz%d' % round(H * 100))
    return L


def schlussstein(b, x, y0, y1, w=.07, z=.07, mat='stuck'):
    b.flaeche([(x - w * .7, y0, z), (x + w * .7, y0, z), (x + w, y1, z), (x - w, y1, z)], mat)
    b.viereck((x - w * .7, y0, 0), (x - w * .7, y0, z), (x - w, y1, z), (x - w, y1, 0), mat)
    b.viereck((x + w * .7, y0, z), (x + w * .7, y0, 0), (x + w, y1, 0), (x + w, y1, z), mat)
    b.viereck((x - w, y1, z), (x + w, y1, z), (x + w, y1, 0), (x - w, y1, 0), mat)
    b.viereck((x - w * .7, y0, 0), (x + w * .7, y0, 0), (x + w * .7, y0, z), (x - w * .7, y0, z), mat)


# ---------- Obergeschoss, georgianisch (Ziegel) ----------
WG = 1.08
for name, gew, kw in (('og_sash', 5, {}), ('og_sash_rollo', 2, {'rollo': .55}), ('og_sash_netz', 2, {'netz': 1., 'auf': .22})):
    b = K.teil(name, 'og', sitz=.80, gewicht=gew, familie='georg')
    b.meta['loch'] = georg(b, WG, 1.78, 3, 2, 2, **kw)

# hohes Fenster des ersten Stocks: sechs über neun Scheiben, davor ein kleiner Balkon mit Eisengitter auf einer Steinplatte
for name, gew, kw in (('og_hoch', 3, {}),):
    b = K.teil(name, 'og', sitz=.28, gewicht=gew, familie='hoch', edel=1)
    b.meta['loch'] = georg(b, WG, 2.25, 3, 2, 3, teil=.6, mitbank=False, **kw)
    BX, BZ = WG / 2 + .2, .36
    b.profil([(0, -.085), (BZ - .02, -.085), (BZ, -.065), (BZ, -.012), (BZ - .015, 0), (0, 0)], -BX, BX, 'stein', enden=True)
    gitter(b, (-BX + .03, BZ - .04), (BX - .03, BZ - .04), 0, .78, 8, holme=(.06, .98), sp=0)   # ohne Speerspitzen: der obere Holm schließt ab
    for s in (-1, 1):
        gitter(b, (s * (BX - .03), .04), (s * (BX - .03), BZ - .04), 0, .78, 1, holme=(.06, .98), sp=0)

# oberstes Geschoss: niedriges Fenster, drei über drei
b = K.teil('dg_sash', 'dg', sitz=.75, gewicht=3)
b.meta['loch'] = georg(b, WG, 1.2, 3, 1, 1)


# ---------- Obergeschoss mit Stuckrahmen (Stuckzeilen, auch auf Ziegel) und Fenstertür mit Giebel ----------
def stuckfenster(b, W, H, verdachung=True, **kw):
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    b.zug([(.15, 0), (.15, .035), (.025, .05), (0, .035), (0, -.12)], L, 'stuck')
    sash(b, -W / 2, W / 2, 0, H, -.12, **kw)
    bank(b, W + .3, aus=.09, ueber=.04, dick=.10, mat='stuck')
    if verdachung:   # gerade Verdachung auf zwei kleinen Konsolen
        b.profil([(0, H + .22), (.05, H + .22), (.14, H + .29), (.14, H + .325), (0, H + .36)], -W / 2 - .24, W / 2 + .24, 'stuck', enden=True)
        for s in (-1, 1):
            x = s * (W / 2 + .11)
            b.quader(x - .05, H + .05, 0, x + .05, H + .22, .09, 'stuck', ohne='ho')
    return L


WS = 1.10
for name, gew, kw in (('og_stuck', 4, {}), ('og_stuck_rollo', 2.5, {'rollo': .6, 'netz': 1.})):
    b = K.teil(name, 'og', sitz=.75, gewicht=gew, familie='stuck')
    b.meta['loch'] = stuckfenster(b, WS, 1.75, nx=2, no=1, nu=1, **kw)

b = K.teil('dg_stuck', 'dg', sitz=.75, gewicht=1)   # oberstes Geschoss der Stuckzeilen: niedrig, ohne Verdachung
b.meta['loch'] = stuckfenster(b, WS, 1.2, verdachung=False, nx=2, no=1, nu=1)

WT, HT = 1.16, 2.30
LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
b = K.teil('og_tuer', 'og', loch=LT, sitz=.06, gewicht=3, familie='tuer', edel=1)   # Fenstertür hinter dem Balkon: Rahmen mit Dreiecksgiebel
b.zug([(.16, 0), (.16, .035), (.025, .05), (0, .035), (0, -.12)], LT[1:] + LT[:1], 'stuck', zu=False)
b.fenster(LT, .12, 'weiss', 'glas', nx=2, ny=4, rb=.05, sb=.022)
GX, GY, GH = WT / 2 + .30, HT + .20, .22
b.profil([(0, GY - .06), (.06, GY - .06), (.15, GY), (.15, GY + .035), (0, GY + .06)], -GX, GX, 'stuck', enden=True)
b.flaeche([(-GX + .04, GY + .06, .05), (GX - .04, GY + .06, .05), (0, GY + .06 + GH - .03, .05)], 'stuck')
for s in (-1, 1):   # schräge Giebelgesimse
    p0, p1 = (s * GX, GY + .05), (0, GY + .06 + GH)
    q = [(p0[0], p0[1], .15), (p1[0], p1[1], .15), (p1[0], p1[1] + .065, .15), (p0[0], p0[1] + .065, .15)]
    b.viereck(*(q if s < 0 else q[::-1]), 'stuck')
    q = [(p0[0], p0[1] + .065, .15), (p1[0], p1[1] + .065, .15), (p1[0], p1[1] + .065, 0), (p0[0], p0[1] + .065, 0)]
    b.viereck(*(q if s < 0 else q[::-1]), 'stuck')
    q = [(p0[0], p0[1], 0), (p1[0], p1[1], 0), (p1[0], p1[1], .15), (p0[0], p0[1], .15)]
    b.viereck(*(q if s < 0 else q[::-1]), 'stuck')
    x = s * (WT / 2 + .12)
    b.quader(x - .055, HT + .02, 0, x + .055, GY - .06, .10, 'stuck', ohne='ho')

# ---------- Obergeschoss, viktorianisch (roter Ziegel): große Scheiben, gestrichener Steinsturz mit Schlussstein ----------
WV = 1.02


def viktfenster(b, H=1.58, **kw):
    L = bogen('gerade', -WV / 2, WV / 2, 0, H)
    b.zug([(.016, .006), (0, .006), (0, -T_G)], L, 'stuck')
    sash(b, -WV / 2, WV / 2, 0, H, -T_G, **kw)
    bank(b, WV, aus=.07, ueber=.09, dick=.10)
    b.quader(-WV / 2 - .13, H - .004, 0, WV / 2 + .13, H + .21, .028, 'stuck', ohne='h')
    schlussstein(b, 0, H - .004, H + .25, .075, .05)
    return L


for name, gew, kw in (('og_vikt', 4, {'nx': 1, 'no': 1, 'nu': 1}), ('og_vikt_netz', 3, {'nx': 2, 'no': 1, 'nu': 1, 'netz': 1., 'rollo': .4})):
    b = K.teil(name, 'og', sitz=.78, gewicht=gew, familie='vikt')
    b.meta['loch'] = viktfenster(b, **kw)

# ---------- Obergeschoss mit glattem Steinrahmen (Schottland, Irland) ----------
WR = 1.05
for name, gew, kw in (('og_rand', 4, {}), ('og_rand_netz', 3, {'netz': 1., 'rollo': .45})):
    b = K.teil(name, 'og', sitz=.82, gewicht=gew, familie='rand')
    L = bogen('gerade', -WR / 2, WR / 2, 0, 1.8)
    b.zug([(.15, 0), (.15, .022), (0, .022), (0, -.14)], L, 'stuck')
    sash(b, -WR / 2, WR / 2, 0, 1.8, -.14, nx=2, no=1, nu=1, **kw)
    bank(b, WR + .3, aus=.06, ueber=.0, dick=.11, mat='stuck')
    b.meta['loch'] = L


# ---------- Steinpfostenfenster des Dorfs: zwei oder drei Lichter mit Bleiglas, darüber eine Tropfleiste mit herabgezogenen Enden ----------
def pfostenfenster(b, n, H=1.08, wl=.46, pf=.12):
    W = n * wl + (n - 1) * pf
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    b.zug([(.13, 0), (.13, .012), (.05, .012), (0, -.05), (0, -.20)], L, 'stuck')
    for i in range(n):
        xa = -W / 2 + i * (wl + pf)
        RE(b, xa, 0, xa + wl, H, -.17, 'bleiglas')
        if i:   # Pfosten mit gefasten Kanten
            b.flaeche([(xa - pf, 0, -.17), (xa - pf + .04, 0, -.03), (xa - .04, 0, -.03), (xa, 0, -.17)][::-1], 'stuck')
            for q in (((xa - pf, 0, -.17), (xa - pf + .04, 0, -.03), (xa - pf + .04, H, -.03), (xa - pf, H, -.17)), ((xa - pf + .04, 0, -.03), (xa - .04, 0, -.03), (xa - .04, H, -.03), (xa - pf + .04, H, -.03)), ((xa - .04, 0, -.03), (xa, 0, -.17), (xa, H, -.17), (xa - .04, H, -.03))):
                b.viereck(*q, 'stuck')
    X, Y = W / 2 + .19, H + .19   # Tropfleiste
    b.profil([(0, Y), (.05, Y), (.10, Y + .05), (.10, Y + .075), (0, Y + .11)], -X, X, 'stuck', enden=True)
    for s in (-1, 1):
        b.quader(min(s * X, s * (X - .09)), Y - .30, 0, max(s * X, s * (X - .09)), Y, .08, 'stuck', ohne='ho')
    return L


for n in (2, 3):
    b = K.teil('og_pfosten%d' % n, 'og', sitz=.75, gewicht=3 if n == 2 else 2, familie='pfosten')
    b.meta['loch'] = pfostenfenster(b, n)

# ---------- Erker über mehrere Geschosse: drei Seiten, je ein Schiebefenster zwischen Stuckpfeilern ----------
BE, VE, FE = 2.6, .78, .68
EP = [(-BE / 2, 0.), (-FE, VE), (FE, VE), (BE / 2, 0.)]


def erker(b, HE, yb, yk, plinthe=0.):
    for i, ((xa, za), (xb, zb)) in enumerate(zip(EP, EP[1:])):
        l = math.hypot(xb - xa, zb - za)
        ex, ez = (xb - xa) / l, (zb - za) / l
        f = lambda t, y, o, xa=xa, za=za, ex=ex, ez=ez: (xa + ex * t - ez * o, y, za + ez * t + ex * o)
        pw = .15
        RE(b, 0, 0, l, yb - .08, 0, 'stuck', f)                                   # Brüstung
        if plinthe:
            kasten(b, -.03, 0, 0, l + .03, plinthe, .045, 'stuck', 'hu', f)
        kasten(b, -.035, yb - .08, 0, l + .035, yb, .075, 'stein', 'h', f)        # Bank
        RE(b, 0, yb, pw, yk, 0, 'stuck', f); RE(b, l - pw, yb, l, yk, 0, 'stuck', f)   # Pfeiler
        b.viereck(f(pw, yb, 0), f(pw, yb, -.07), f(pw, yk, -.07), f(pw, yk, 0), 'stuck')
        b.viereck(f(l - pw, yb, -.07), f(l - pw, yb, 0), f(l - pw, yk, 0), f(l - pw, yk, -.07), 'stuck')
        b.viereck(f(pw, yk, -.07), f(l - pw, yk, -.07), f(l - pw, yk, 0), f(pw, yk, 0), 'stuck')
        for xk in (0, l - pw):                                                     # Kapitelle
            kasten(b, xk - .02, yk - .13, 0, xk + pw + .02, yk, .04, 'stuck', 'h', f)
        sash(b, pw, l - pw, yb, yk, -.07, nx=2 if i == 1 else 1, no=1, nu=1, f=f, netz=1. if i == 1 else 0.)
        RE(b, 0, yk, l, HE, 0, 'stuck', f)                                        # Sturz und Fries
        kasten(b, -.06, HE - .19, 0, l + .06, HE - .06, .11, 'stuck', 'h', f)     # Gesims


b = K.teil('erker', 'erker', breite=BE)   # ein Teil für alle Geschosse (wird auf die Geschosshöhe gedehnt); der Fuß liest sich oben als Gurt
erker(b, 3.3, .95, 2.68, plinthe=.2)
b = K.teil('erkerdach', 'erkerdach', breite=BE)   # kleines Walmdach aus Schiefer über dem Erker
OD = [(-BE / 2 - .03, 0.), (-FE - .06, VE + .12), (FE + .06, VE + .12), (BE / 2 + .03, 0.)]
T1, T2 = (-FE * .72, .66, 0.), (FE * .72, .66, 0.)
b.flaeche([(OD[0][0], 0, OD[0][1]), (OD[1][0], 0, OD[1][1]), T1], 'schiefer')
b.viereck((OD[1][0], 0, OD[1][1]), (OD[2][0], 0, OD[2][1]), T2, T1, 'schiefer')
b.flaeche([(OD[2][0], 0, OD[2][1]), (OD[3][0], 0, OD[3][1]), T2], 'schiefer')
for (xa, za), (xb, zb) in zip(OD, OD[1:]):
    b.viereck((xa, -.07, za), (xb, -.07, zb), (xb, 0, zb), (xa, 0, za), 'blei')

# ---------- Erdgeschoss ----------
# Georgianisches Erdgeschossfenster: sitzt im Stuck oder im Ziegel, darum ein flacher Stucksturz mit Schlussstein statt des Ziegelfächers
HEG = 1.85
for name, gew, kw in (('eg_sash', 4, {}), ('eg_sash_netz', 2.5, {'netz': 1.})):
    b = K.teil(name, 'eg', art='fenster', sitz=1.05, gewicht=gew)
    b.meta['loch'] = georg(b, WG, HEG, 3, 2, 2, sturz=False, **kw)
    b.flaeche([(-WG / 2 - .012, HEG - .004, .012), (WG / 2 + .012, HEG - .004, .012), (WG / 2 + .14, HEG + .26, .012), (-WG / 2 - .14, HEG + .26, .012)], 'stuck')
    schlussstein(b, 0, HEG - .004, HEG + .30, .075, .05)

TW, TH = .94, 2.10   # Türblatt, bei allen Haustüren gleich (das Feldermuster ist darauf gerechnet)


def tuerblatt(b, y, z, glasfelder=False):
    """Türblatt mit Futter, Knauf, Briefschlitz und Klopfer. y: Schwelle"""
    RE(b, -TW / 2 - .06, y, -TW / 2, y + TH, z + .04, 'weiss'); RE(b, TW / 2, y, TW / 2 + .06, y + TH, z + .04, 'weiss')
    RE(b, -TW / 2, y, TW / 2, y + TH, z, 'tuer6')
    RE(b, -.11, y + 1.00, .11, y + 1.055, z + .006, 'messing')
    b.quader(-.03, y + 1.28, z, .03, y + 1.40, z + .035, 'messing', ohne='h')
    b.quader(.33, y + .98, z, .39, y + 1.04, z + .06, 'messing', ohne='h')
    if glasfelder:
        for xa, ya, xb, yb in TUERFELDER[2:4]:
            RE(b, xa + .03, y + ya - .50 + .03, xb - .03, y + yb - .50 - .03, z + .004, 'buntglas')


def stufen(b, y, breit, n=2, tief=.30, z1=.98, gelaender=True):
    """Podest über dem Lichtgraben und Stufen zur Straße; seitlich Speergitter"""
    h = y / n
    b.quader(-breit / 2, 0, 0, breit / 2, y, z1, 'stein', ohne='hu')
    for i in range(1, n):
        b.quader(-breit / 2, 0, z1 + (i - 1) * tief, breit / 2, y - i * h, z1 + i * tief, 'stein', ohne='hu')
    if gelaender:
        for s in (-1, 1):
            x = s * (breit / 2 - .04)
            gitter(b, (x, .05), (x, ZG), y, y + 1.0, 6)
            b.quader(x - .025, 0, ZG - .025, x + .025, y + 1.02, ZG + .025, 'eisen', ohne='u')
            b.dreh([(.0, 0), (.045, .03), (.03, .08), (.0, .13)], x, ZG, 4, 'eisen', y0=y + 1.02)


# Georgianische Haustür: Rundbogen mit Stuckband und Kämpfern, Fächeroberlicht, sechs Felder in kräftiger Farbe, Podest über dem Lichtgraben
YT, WD, HD = .34, 1.06, 2.14
LD = [(x, y + YT) for x, y in bogen('rund', -WD / 2, WD / 2, 0, HD, n=10)]
b = K.teil('eg_tuer_georg', 'eg', art='tuer', loch=LD, sitz=0, gewicht=1, boden=1, balkon=1)
b.zug([(.15, 0), (.15, .04), (.03, .055), (0, .04), (0, -.26)], LD[1:] + LD[:1], 'stuck', zu=False)
for s in (-1, 1):
    x = s * (WD / 2 + .075)
    b.quader(x - .10, YT + HD - .06, 0, x + .10, YT + HD + .04, .075, 'stuck', ohne='h')
schlussstein(b, 0, YT + HD + WD / 2 - .02, YT + HD + WD / 2 + .19, .07, .085)
tuerblatt(b, YT, -.26)
b.quader(-WD / 2, YT + TH, -.27, WD / 2, YT + TH + .09, -.19, 'weiss', ohne='hlr')
RO = WD / 2
b.scheibe([(RO * math.cos(t), YT + HD + .05 + RO * math.sin(t)) for t in np.linspace(0, math.pi, 9)], -.24, 'glas')
for t in (30, 60, 90, 120, 150):   # Fächersprossen des Oberlichts
    c_, s_ = math.cos(R(t)), math.sin(R(t))
    p0, p1 = (.13 * c_, YT + HD + .05 + .13 * s_), (RO * c_, YT + HD + .05 + RO * s_)
    b.viereck((p0[0] + s_ * .011, p0[1] - c_ * .011, -.232), (p1[0] + s_ * .011, p1[1] - c_ * .011, -.232), (p1[0] - s_ * .011, p1[1] + c_ * .011, -.232), (p0[0] - s_ * .011, p0[1] + c_ * .011, -.232), 'weiss')
b.flaeche([(.14 * math.cos(t), YT + HD + .05 + .14 * math.sin(t), -.23) for t in np.linspace(0, math.pi, 6)], 'weiss')
stufen(b, YT, 1.56)

# Haustür der Stuckzeilen: Vorbau mit zwei dorischen Säulen, darüber läuft der Balkon weiter; rechteckiges Oberlicht
YP, PB, PT = .48, 1.12, 1.42   # Schwelle, halbe Breite und Tiefe des Vorbaus
LP = bogen('gerade', -WD / 2, WD / 2, YP, YP + 2.50)
b = K.teil('eg_tuer_portikus', 'eg', art='tuer', loch=LP, sitz=0, gewicht=1, boden=1, balkon=1, breit=1)
b.zug([(.14, 0), (.14, .035), (0, .035), (0, -.26)], LP[1:] + LP[:1], 'stuck', zu=False)
tuerblatt(b, YP, -.26)
b.quader(-WD / 2, YP + TH, -.27, WD / 2, YP + TH + .09, -.19, 'weiss', ohne='hlr')
RE(b, -WD / 2, YP + TH + .09, WD / 2, YP + 2.50, -.24, 'glas')
for x in (-.18, .18):
    RE(b, x - .011, YP + TH + .09, x + .011, YP + 2.50, -.232, 'weiss')
for s in (-1, 1):
    x = s * (PB - .2)
    b.quader(x - .2, 0, PT - .4, x + .2, YP, PT, 'stuck', ohne='u')                                  # Säulensockel
    b.dreh([(.20, 0), (.20, .09), (.165, .13), (.145, 2.40), (.17, 2.44), (.19, 2.51)], x, PT - .2, 10, 'stuck', y0=YP)
    b.quader(x - .21, YP + 2.51, PT - .41, x + .21, YP + 2.59, PT + .01, 'stuck')                       # Deckplatte
    b.quader(x - .17, YP, 0, x + .17, YP + 2.59, .07, 'stuck', ohne='hu')                              # Wandpfeiler
YE = YP + 2.59
b.quader(-PB, YE, 0, PB, YE + .34, PT, 'stuck', ohne='ho')                                              # Gebälk
b.profil([(PT + .02, YE + .34), (PT + .11, YE + .41), (PT + .11, YE + .455)], -PB - .10, PB + .10, 'stuck')
b.viereck((-PB - .10, YE + .455, PT + .11), (PB + .10, YE + .455, PT + .11), (PB + .10, YE + .47, 0), (-PB - .10, YE + .47, 0), 'blei')   # Bleidach des Vorbaus
for s in (-1, 1):
    q = [(s * (PB + .10), YE + .41, 0), (s * (PB + .10), YE + .47, 0), (s * (PB + .10), YE + .455, PT + .11), (s * (PB + .10), YE + .41, PT + .11)]
    b.viereck(*(q if s < 0 else q[::-1]), 'stuck')
for s in (-1, 1):
    q = [(s * PB, YE + .34, 0), (s * (PB + .10), YE + .41, 0), (s * (PB + .10), YE + .41, PT + .11), (s * PB, YE + .34, PT + .02)]
    b.viereck(*(q[::-1] if s < 0 else q), 'stuck')
b.quader(-PB + .4, 0, 0, PB - .4, YP, PT - .32, 'stein', ohne='hu')
b.quader(-PB + .4, 0, PT - .32, PB - .4, YP * 2 / 3, PT, 'stein', ohne='hu')
b.quader(-PB + .4, 0, PT, PB - .4, YP / 3, PT + .32, 'stein', ohne='hu')

# Viktorianische Haustür: tiefer Eingang hinter einem Stuckbogen, Türblatt mit bunt verglasten Feldern
YV, VT = .17, .55
HV = 2.00
LV = [(x, y + YV) for x, y in bogen('rund', -WD / 2, WD / 2, 0, HV, n=8)]
b = K.teil('eg_tuer_vikt', 'eg', art='tuer', loch=LV, sitz=0, gewicht=1, boden=1, balkon=1)
b.zug([(.14, 0), (.14, .04), (.03, .05), (0, .04), (0, -VT)], LV[1:] + LV[:1], 'stuck', zu=False)
for s in (-1, 1):
    x = s * (WD / 2 + .07)
    b.quader(x - .10, YV + HV - .08, 0, x + .10, YV + HV + .05, .08, 'stuck', ohne='h')
schlussstein(b, 0, YV + HV + WD / 2 - .02, YV + HV + WD / 2 + .16, .07, .085)
tuerblatt(b, YV, -VT, glasfelder=True)
b.quader(-WD / 2, YV + TH, -VT - .01, WD / 2, YV + TH + .08, -VT + .06, 'weiss', ohne='hlr')
b.scheibe([(-WD / 2, YV + TH + .08), (WD / 2, YV + TH + .08)] + [(WD / 2 * math.cos(t), YV + HV + WD / 2 * math.sin(t)) for t in np.linspace(R(12), R(168), 9)], -VT + .02, 'buntglas')
b.quader(-WD / 2 - .2, 0, 0, WD / 2 + .2, YV, .32, 'stein', ohne='hu')
b.viereck((-WD / 2, YV, -VT), (WD / 2, YV, -VT), (WD / 2, YV, 0), (-WD / 2, YV, 0), 'fliese')   # gefliester Boden des Eingangs

# Dorftür: Bretter mit langen Eisenbändern in einem gefasten Steinrahmen mit flachem Bogen, darüber eine Tropfleiste
WDO, HDO = 1.0, 1.80
LO = [(x, y + .12) for x, y in bogen('segment', -WDO / 2, WDO / 2, 0, HDO, .16, n=6)]
b = K.teil('eg_tuer_dorf', 'eg', art='tuer', loch=LO, sitz=0, gewicht=1, boden=1, balkon=1)
b.zug([(.16, 0), (.16, .015), (.06, .015), (0, -.06), (0, -.24)], LO[1:] + LO[:1], 'stuck', zu=False)
b.scheibe(LO, -.22, 'bretter')
for y in (.50, 1.55):
    b.quader(-WDO / 2 + .03, y, -.22, WDO / 2 - .2, y + .05, -.205, 'eisen', ohne='hl')
b.dreh([(.0, 0), (.04, .0), (.04, .02), (.0, .03)], .34, -.22, 6, 'eisen', y0=1.08)
X, Y = WDO / 2 + .22, .12 + HDO + .16 + .17
b.profil([(0, Y), (.05, Y), (.10, Y + .05), (.10, Y + .075), (0, Y + .11)], -X, X, 'stuck', enden=True)
for s in (-1, 1):
    b.quader(min(s * X, s * (X - .09)), Y - .30, 0, max(s * X, s * (X - .09)), Y, .08, 'stuck', ohne='ho')
b.quader(-WDO / 2 - .15, 0, 0, WDO / 2 + .15, .12, .30, 'stein', ohne='hu')

# ---------- Ladenfronten und Pub: füllen ihr Feld vom Gehweg bis zur Geschossgrenze ----------
BS, HS = 3.0, 3.7
PX = BS / 2 - .22   # Innenkante der Pfeiler


def ladenrahmen(b, schildmat, pfeiler='lack'):
    """Was alle Fronten teilen: zwei Pfeiler mit Konsolen, Schildband, Gesims mit Bleiabdeckung, Stuckstreifen bis zur Geschossgrenze"""
    for s in (-1, 1):
        x0, x1 = (s * BS / 2, s * PX) if s < 0 else (s * PX, s * BS / 2)
        b.quader(x0, 0, -.10, x1, 2.86, .07, pfeiler, ohne='hu')
        b.quader(x0 - (.0 if s < 0 else .015), 0, -.10, x1 + (.015 if s < 0 else .0), .32, .10, pfeiler, ohne='hu')
        b.viereck((x0, 2.86, .07), (x1, 2.86, .07), (x1, 3.06, .22), (x0, 3.06, .22), pfeiler)   # Konsole: Schräge
        b.viereck((x0, 3.06, .22), (x1, 3.06, .22), (x1, 3.44, .22), (x0, 3.44, .22), pfeiler)
        xi = x1 if s < 0 else x0   # Seite der Konsole zum Schild hin
        q = [(xi, 2.86, .07), (xi, 3.44, .07), (xi, 3.44, .22), (xi, 3.06, .22)]
        b.flaeche(q if s < 0 else q[::-1], pfeiler)
    b.viereck((-PX, 2.86, .06), (PX, 2.86, .06), (PX, 3.44, .13), (-PX, 3.44, .13), schildmat)
    b.profil([(0, 3.44), (.24, 3.44), (.31, 3.50), (.31, 3.54)], -BS / 2, BS / 2, 'lack')
    b.viereck((-BS / 2, 3.54, .31), (BS / 2, 3.54, .31), (BS / 2, 3.60, 0), (-BS / 2, 3.60, 0), 'blei')
    RE(b, -BS / 2, 3.60, BS / 2, HS, 0, 'stuck')
    b.quader(-PX, 2.36, -.09, PX, 2.43, .0, 'lack', ohne='hlr')                  # Kämpfer über Tür und Fenstern
    RE(b, -PX, 2.43, PX, 2.86, -.05, 'glas')                                     # Oberlichter
    for i in range(1, 8):
        x = -PX + 2 * PX * i / 8
        RE(b, x - .013, 2.43, x + .013, 2.86, -.04, 'lack')


def ladentuer(b, x0, x1, z, mat='lack'):
    """Verglaste Ladentür im zurückgesetzten Eingang"""
    RE(b, x0, 0, x0 + .09, 2.36, z, mat); RE(b, x1 - .09, 0, x1, 2.36, z, mat); RE(b, x0 + .09, 2.24, x1 - .09, 2.36, z, mat); RE(b, x0 + .09, 0, x1 - .09, .72, z, mat)
    RE(b, x0 + .09, .72, x1 - .09, 2.24, z - .01, 'glas')
    b.quader(x1 - .17, 1.0, z, x1 - .13, 1.28, z + .05, 'messing', ohne='h')


# Laden mit Tür rechts im zurückgesetzten Eingang, Holzbrüstung, schwarzes Schild mit Goldschrift
b = K.teil('eg_laden_a', 'eg', art='laden', voll=1, breite=BS, boden=1, gewicht=3)
ladenrahmen(b, 'schild_a')
DX = .42
b.quader(-PX, 0, -.09, DX, .56, -.01, 'lack', ohne='hlu')
b.quader(-PX, .56, -.09, DX, .62, .03, 'lack', ohne='hl')
RE(b, -PX, .62, DX, 2.36, -.05, 'schaufenster')
b.quader(-.44 - .03, .62, -.07, -.44 + .03, 2.36, -.02, 'lack', ohne='hou')
b.viereck((DX, .62, -.05), (DX + .10, .62, -.72), (DX + .10, 2.36, -.72), (DX, 2.36, -.05), 'schaufenster')   # Glas knickt in den Eingang
b.viereck((DX, 0, -.05), (DX + .10, 0, -.72), (DX + .10, .62, -.72), (DX, .62, -.05), 'lack')
b.viereck((PX, 0, -.72), (PX, 0, -.10), (PX, 2.36, -.10), (PX, 2.36, -.72), 'lack')
b.viereck((DX, 2.36, -.72), (PX, 2.36, -.72), (PX, 2.36, -.05), (DX, 2.36, -.05), 'lack')
ladentuer(b, DX + .10, PX, -.72)

# Laden mit Tür in der Mitte zwischen zwei Schaufenstern, geflieste Brüstung, helles Schild
b = K.teil('eg_laden_b', 'eg', art='laden', voll=1, breite=BS, boden=1, gewicht=3)
ladenrahmen(b, 'schild_b')
for s in (-1, 1):
    x0, x1 = (-PX, -.50) if s < 0 else (.50, PX)
    b.quader(x0, 0, -.09, x1, .50, -.01, 'fliese', ohne='hlru')
    b.quader(x0, .50, -.09, x1, .56, .03, 'lack', ohne='hlr')
    RE(b, x0, .56, x1, 2.36, -.05, 'schaufenster')
    xi = -.50 if s < 0 else .50
    q = [(xi, 0, -.05), (xi - s * .08, 0, -.60), (xi - s * .08, 2.36, -.60), (xi, 2.36, -.05)]
    b.viereck(*(q if s < 0 else q[::-1]), 'schaufenster')
b.viereck((-.42, 2.36, -.60), (.42, 2.36, -.60), (.50, 2.36, -.05), (-.50, 2.36, -.05), 'lack')
ladentuer(b, -.42, .42, -.60)

# Laden mit einem großen Schaufenster in kleinen Scheiben (Teestube), Tür links, dunkelgrünes Schild
b = K.teil('eg_laden_c', 'eg', art='laden', voll=1, breite=BS, boden=1, gewicht=2)
ladenrahmen(b, 'schild_t')
DX = -.36
b.quader(DX, 0, -.09, PX, .78, -.01, 'lack', ohne='hru')
b.quader(DX, .78, -.09, PX, .84, .04, 'lack', ohne='hr')
RE(b, DX, .84, PX, 2.36, -.05, 'schaufenster')
for i in range(1, 4):
    x = DX + (PX - DX) * i / 4
    RE(b, x - .016, .84, x + .016, 2.36, -.04, 'lack')
for y in (1.35, 1.86):
    RE(b, DX, y - .016, PX, y + .016, -.04, 'lack')
b.viereck((-PX, 0, -.10), (-PX, 0, -.62), (-PX, 2.36, -.62), (-PX, 2.36, -.10), 'lack')
b.viereck((DX, 0, -.62), (DX, 0, -.05), (DX, 2.36, -.05), (DX, 2.36, -.62), 'lack')
b.viereck((-PX, 2.36, -.62), (DX, 2.36, -.62), (DX, 2.36, -.05), (-PX, 2.36, -.05), 'lack')
ladentuer(b, -PX, DX, -.62)

# Pub: geflieste Pfeiler und Brüstung in der Hausfarbe, hohe Fenster mit geätztem Glas, zweiflüglige Tür, schwarzes Schild mit Goldschrift, Laterne und Blumenampel
b = K.teil('eg_pub', 'eg', art='laden', voll=1, breite=BS, boden=1, gewicht=1.4)
ladenrahmen(b, 'schild_p', pfeiler='fliese')
DX = -.30
b.quader(DX, 0, -.09, PX, .86, -.01, 'fliese', ohne='hru')
b.quader(DX, .86, -.09, PX, .93, .04, 'lack', ohne='hr')
RE(b, DX, .93, PX, 1.62, -.05, 'aetzglas'); RE(b, DX, 1.62, PX, 2.36, -.05, 'glas')
for x in (DX + (PX - DX) / 2,):
    b.quader(x - .035, .93, -.07, x + .035, 2.36, -.015, 'lack', ohne='hou')
RE(b, DX, 1.60, PX, 1.64, -.04, 'lack')
b.quader(DX - .08, 0, -.09, DX, 2.36, -.0, 'lack', ohne='hou')
RE(b, -PX, 0, DX - .08, 2.36, -.30, 'dunkel')
for x0, x1 in ((-PX, -PX + (DX - .08 + PX) / 2), (-PX + (DX - .08 + PX) / 2, DX - .08)):   # zwei Türflügel
    RE(b, x0, 0, x0 + .07, 2.36, -.28, 'lack'); RE(b, x1 - .07, 0, x1, 2.36, -.28, 'lack'); RE(b, x0 + .07, 0, x1 - .07, .9, -.28, 'lack'); RE(b, x0 + .07, 2.2, x1 - .07, 2.36, -.28, 'lack')
    RE(b, x0 + .07, .9, x1 - .07, 2.2, -.29, 'aetzglas')
    RE(b, x1 - .16 if x1 < DX - .1 else x0 + .08, 1.0, x1 - .08 if x1 < DX - .1 else x0 + .16, 1.3, -.275, 'messing')
b.viereck((-PX, 2.36, -.30), (DX - .08, 2.36, -.30), (DX - .08, 2.36, -.05), (-PX, 2.36, -.05), 'lack')
for x in (-BS / 2 + .24, BS / 2 - .24):   # Blumenampeln an beiden Pfeilern, unter den Konsolen: das Schild bleibt frei
    stange(b, (x, 2.80, .07), (x, 2.80, .46), .025, 'eisen')
    b.dreh([(.0, -.42), (.15, -.36), (.22, -.20), (.20, -.06), (.10, .05), (.0, .07)], x, .43, 6, 'gruen', y0=2.72)

# ---------- Bänder ----------
# Brüstungsgesims der georgianischen Häuser: Steinband an der Wandkrone, darüber die gemauerte Brüstung des Hauses mit Abdeckstein
b = K.teil('sims_georg', 'sims', breite=2.0)
b.profil([(0, -.16), (.035, -.16), (.09, -.07), (.09, -.015), (.06, 0), (0, .02)], 0, 2.0, 'stuck')
b.profil([(0, ATT - .04), (.05, ATT - .04), (.05, ATT + .035), (-.28, ATT + .045), (-.28, ATT)], 0, 2.0, 'stein')
# Kranzgesims der Stuckzeilen: weit ausladend auf Zahnschnitt
b = K.teil('sims_stuck', 'sims', breite=1.2)
b.profil([(0, -.50), (.04, -.50), (.07, -.34), (.26, -.30), (.34, -.20), (.34, -.13), (.30, -.10), (0, -.04)], 0, 1.2, 'stuck')
for i in range(4):
    x = .15 + i * .3
    b.quader(x - .07, -.44, 0, x + .07, -.32, .22, 'stuck', ohne='ho')
b.profil([(0, ATT + .01), (.06, ATT + .01), (.06, ATT + .085), (-.28, ATT + .095), (-.28, ATT)], 0, 1.2, 'stuck')
# Traufe der Schieferdächer: Traufbrett und gusseiserne Rinne
b = K.teil('sims_traufe', 'sims', breite=2.0)
b.profil([(0, -.19), (.03, -.19), (.03, -.02), (.0, -.0)], 0, 2.0, 'weiss')
b.profil([(.03, -.07), (.09, -.10), (.15, -.07), (.15, -.0), (.13, -.0)], 0, 2.0, 'eisen')
# Traufe aus Stein (Schottland, Dorf): Gesimsstein, darauf die Rinne
b = K.teil('sims_stein', 'sims', breite=2.0)
b.profil([(0, -.24), (.03, -.24), (.10, -.14), (.10, -.07), (0, -.04)], 0, 2.0, 'stuck')
b.profil([(.08, -.06), (.13, -.09), (.19, -.06), (.19, -.0), (.17, -.0)], 0, 2.0, 'eisen')

b = K.teil('band', 'band', breite=2.0)   # Gurtband über dem Erdgeschoss
b.profil([(0, -.10), (.03, -.10), (.05, -.07), (.05, .06), (.02, .10), (0, .10)], 0, 2.0, 'stuck')

# Gitter am Lichtgraben: Steinschwelle, schwarze Speerstäbe, dahinter der dunkle Graben vor dem Kellergeschoss
b = K.teil('sockel_gitter', 'sockel', breite=2.0, boden=1)
b.quader(0, 0, ZG - .10, 2.0, .15, ZG + .10, 'stein', ohne='lru')
b.viereck((0, .02, ZG - .10), (2.0, .02, ZG - .10), (2.0, .02, 0), (0, .02, 0), 'dunkel')
gitter(b, (0, ZG), (2.0, ZG), .15, 1.03, 12, holme=(.07, .86))   # niedriger als die Fensterbank im Erdgeschoss (Sitz 1,05): sonst unterbräche jedes Fenster das Gitter
b.quader(.98, .15, ZG - .03, 1.02, 1.01, ZG + .03, 'eisen', ohne='u')
# schlichter Steinsockel für Schottland und das Dorf
b = K.teil('sockel_stein', 'sockel', breite=2.0, boden=1)
b.profil([(0, 0), (.05, 0), (.05, .42), (.02, .46), (0, .46)], 0, 2.0, 'stuck')

# Durchlaufender Balkon der Stuckzeilen im ersten Stock: Steinplatte auf Konsolen, Gusseisengitter
b = K.teil('lauf_balkon', 'lauf', breite=2.0, ebene=[1], anteil=.8, reihe='tuer', vorn=1)
b.profil([(0, -.13), (.66, -.13), (.70, -.10), (.70, -.02), (.68, 0), (0, 0)], 0, 2.0, 'stuck')
gitter(b, (0, .64), (2.0, .64), 0, .98, 11, holme=(.05, .90))
for x in (.5, 1.5):
    b.flaeche([(x - .05, -.13, 0), (x - .05, -.13, .58), (x - .05, -.26, .40), (x - .05, -.46, 0)][::-1], 'stuck')
    b.flaeche([(x + .05, -.13, 0), (x + .05, -.13, .58), (x + .05, -.26, .40), (x + .05, -.46, 0)], 'stuck')
    b.viereck((x - .05, -.46, 0), (x + .05, -.46, 0), (x + .05, -.26, .40), (x - .05, -.26, .40), 'stuck')
    b.viereck((x - .05, -.26, .40), (x + .05, -.26, .40), (x + .05, -.13, .58), (x - .05, -.13, .58), 'stuck')

# ---------- Krone: schottischer Treppengiebel über der Traufe, mit Fenster und Kamin auf der Spitze ----------
BK, GW, NS, SH = 9.0, 1.7, 6, .37
b = K.teil('krone_stufen', 'krone', breite=BK, gleich=1, gewicht=1)
for i in range(NS):
    w = GW - i * .26
    b.quader(BK / 2 - w, i * SH, -.36, BK / 2 + w, (i + 1) * SH, 0, 'steinw', ohne='u')
    if i < NS - 1:
        for s in (-1, 1):   # Abdeckplatte jeder Stufe
            xa, xb = BK / 2 + s * (w - .28), BK / 2 + s * (w + .04)
            b.quader(min(xa, xb), (i + 1) * SH, -.39, max(xa, xb), (i + 1) * SH + .05, .03, 'stuck')
LKr = [(BK / 2 - .3, .35), (BK / 2 + .3, .35), (BK / 2 + .3, 1.35), (BK / 2 - .3, 1.35)]
b.zug([(.11, .0), (.11, .02), (0, .02)], LKr, 'stuck')
RE(b, BK / 2 - .3, .35, BK / 2 + .3, 1.35, .008, 'glas')
RE(b, BK / 2 - .3, .83, BK / 2 + .3, .87, .012, 'weiss'); RE(b, BK / 2 - .015, .35, BK / 2 + .015, 1.35, .012, 'weiss')
YK = NS * SH
b.quader(BK / 2 - .36, YK, -.36, BK / 2 + .36, YK + .95, 0, 'steinw', ohne='u')
b.quader(BK / 2 - .41, YK + .95, -.41, BK / 2 + .41, YK + 1.05, .05, 'stuck')
for x in (-.2, .2):
    b.dreh([(.12, 0), (.095, .08), (.085, .42), (.10, .48)], BK / 2 + x, -.18, 6, 'ton', y0=YK + 1.05)
for s in (-1, 1):   # kleines Dach hinter dem Giebel, läuft ins Hauptdach
    q = [(BK / 2 + s * GW, 0, -.05), (BK / 2, YK - .1, -.05), (BK / 2, YK - .1, -3.2), (BK / 2 + s * GW, 0, -3.2)]
    b.viereck(*(q if s < 0 else q[::-1]), 'schiefer')


# ---------- Dach ----------
def topf(b, x, z, y, h, mat='ton'):
    b.dreh([(.125, 0), (.10, .09), (.088, h - .06), (.105, h)], x, z, 6, mat, y0=y)
    b.flaeche([(x + .088 * math.sin(t), y + h - .02, z + .088 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 7)[:-1]], 'dunkel')


def kamin(b, mat, bx, bz, h, nz, nx=1, kranz=None):
    """Kaminkopf: Schaft, zwei auskragende Schichten, Töpfe in Reihen"""
    kranz = kranz or mat
    b.quader(-bx / 2, -.8, -bz / 2, bx / 2, h, bz / 2, mat, ohne='uo')
    b.quader(-bx / 2 - .045, h, -bz / 2 - .045, bx / 2 + .045, h + .09, bz / 2 + .045, kranz, ohne='')
    b.quader(-bx / 2 - .09, h + .09, -bz / 2 - .09, bx / 2 + .09, h + .17, bz / 2 + .09, kranz, ohne='')
    hs = (.44, .58, .40, .64, .46, .52)
    for i in range(nz):
        for j in range(nx):
            topf(b, (j + .5) * bx / nx - bx / 2, (i + .5) * bz / nz - bz / 2, h + .17, hs[(i + j * 3) % 6])


b = K.teil('dach_kamin_rot', 'dach', art='kamin', nur='schraeg', gewicht=2)       # langer Kaminkopf quer zum First, wie er auf der Brandmauer steht
kamin(b, 'rotz', .56, 1.5, 1.9, 4)
b = K.teil('dach_kamin_block', 'dach', art='kamin', nur='flach', gewicht=2)      # gedrungener Kaminkopf fürs Dach hinter der Brüstung (steht dort nicht nach dem Haus ausgerichtet)
kamin(b, 'stock', .95, .95, 2.35, 2, 2)
b = K.teil('dach_kamin_stein', 'dach', art='kamin', gewicht=2)                   # Steinkamin für Schottland, Dorf, Stuck und Putz: nimmt die Hausfarbe an
kamin(b, 'steinw', .62, 1.3, 1.7, 3, kranz='stuck')

# Gaube: Wangen aus Blei, Schiebefenster, flaches Bleidach
WGa, HGa = 1.0, 1.15
b = K.teil('dach_gaube', 'dach', art='gaube')
b.quader(-WGa / 2 - .1, -.6, -2.5, WGa / 2 + .1, .25 + HGa + .1, 0, 'blei', ohne='houv')
RE(b, -WGa / 2 - .1, -.6, WGa / 2 + .1, .25, 0, 'blei')
RE(b, -WGa / 2 - .1, .25, -WGa / 2, .25 + HGa + .1, 0, 'weiss'); RE(b, WGa / 2, .25, WGa / 2 + .1, .25 + HGa + .1, 0, 'weiss'); RE(b, -WGa / 2, .25 + HGa, WGa / 2, .25 + HGa + .1, 0, 'weiss')
sash(b, -WGa / 2, WGa / 2, .25, .25 + HGa, -.03, nx=2, no=1, nu=1)
b.quader(-WGa / 2 - .2, .25 + HGa + .1, -2.5, WGa / 2 + .2, .25 + HGa + .17, .14, 'blei', ohne='h')

# ---------- Anbauten ----------
b = K.teil('anbau_laterne', 'anbau', hoehe=2.75, anteil=.05)   # schwarze Laterne am Wandarm
stange(b, (0, 0, 0), (0, 0, .42), .028, 'eisen'); stange(b, (0, -.24, 0), (0, 0, .36), .02, 'eisen')
b.dreh([(.0, -.42), (.05, -.40), (.11, -.14), (.12, -.10), (.03, -.02), (.0, -.02)], 0, .40, 6, 'glas')
b.dreh([(.12, -.10), (.14, -.09), (.07, -.02), (.02, .03), (.0, .06)], 0, .40, 6, 'eisen')

b = K.teil('anbau_pubschild', 'anbau', hoehe=2.95, anteil=.07)   # Nasenschild am Eisenarm
stange(b, (0, 0, 0), (0, 0, .95), .03, 'eisen'); stange(b, (0, -.35, 0), (0, 0, .5), .022, 'eisen')
b.quader(-.025, -.82, .24, .025, -.06, .92, 'schild_n')
for z in (.32, .84):
    stange(b, (0, -.06, z), (0, 0, z), .015, 'eisen')

b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.7)   # gusseisernes Fallrohr mit Wasserkasten, auf die Wandhöhe gedehnt
b.dreh([(.038, 0), (.038, 9.5)], 0, .07, 6, 'eisen')
b.quader(-.11, 9.5, .01, .11, 9.9, .2, 'eisen', ohne='hu')
for y in (1.2, 3.6, 6.0, 8.4):
    b.quader(-.065, y, 0, .065, y + .04, .135, 'eisen', ohne='h')

b = K.teil('anbau_blumen', 'anbau', platz='fenster', hoehe=.012, anteil=.14, geschosse='alle')   # Blumenkasten auf der Fensterbank
b.quader(-.46, 0, .0, .46, .15, .17, 'topf', ohne='ho')
b.quader(-.44, .12, .0, .44, .30, .19, 'gruen', ohne='hu')

b = K.teil('anbau_alarm', 'anbau', hoehe=2.45, anteil=.05, geschosse='og')   # Kasten der Alarmanlage hoch an der Wand
b.quader(-.11, 0, 0, .11, .26, .07, 'plastik', ohne='h')
RE(b, -.07, .05, .07, .12, .072, 'markise')

b = K.teil('anbau_plakette', 'anbau', hoehe=1.45, anteil=.025, geschosse='og')   # blaue Gedenktafel
b.flaeche([(.24 * math.cos(t), .24 * math.sin(t), .02) for t in np.linspace(0, 2 * math.pi, 13)[:-1]], 'plakette')

b = K.teil('anbau_schuessel', 'anbau', hoehe=2.3, anteil=.07, geschosse='og')   # kleine Satellitenschüssel
stange(b, (0, 0, 0), (0, .05, .22), .03, 'eisen')
ri = [(.26 * math.cos(t) * .92, .12 + .30 * math.sin(t), .30 + .26 * math.cos(t) * .38) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
for i in range(8):
    b.flaeche([ri[i], ri[(i + 1) % 8], (.02, .12, .24)], 'plastik')
    b.flaeche([ri[(i + 1) % 8], ri[i], (.02, .12, .24)], 'plastik')
stange(b, (.02, .0, .26), (.18, .16, .52), .016, 'eisen')

b = K.teil('anbau_markise', 'anbau', platz='mitte', hoehe=2.84, anteil=.22, geschosse='eg', fern=1)   # Markise über dem Schaufenster
MW, MZ, MD = 1.25, 1.15, .42
b.viereck((-MW, -MD, MZ), (MW, -MD, MZ), (MW, 0, .16), (-MW, 0, .16), 'markise')
b.viereck((MW, -MD, MZ), (-MW, -MD, MZ), (-MW, 0, .16), (MW, 0, .16), 'markise')
b.viereck((-MW, -MD - .16, MZ), (MW, -MD - .16, MZ), (MW, -MD, MZ), (-MW, -MD, MZ), 'markise')
b.viereck((MW, -MD - .16, MZ), (-MW, -MD - .16, MZ), (-MW, -MD, MZ), (MW, -MD, MZ), 'markise')
for x in (-MW + .02, MW - .02):
    stange(b, (x, -.55, .16), (x, -MD, MZ), .02, 'eisen')


# ---------- Kachelbare Flächen ----------
def kachel(schluessel, tex, breite, hell=None, farbe=(1, 1, 1), orm=False, n=1024, nn=None, fugen=None):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (london_k_<schlüssel>), mit Farbstich und auf Wunsch mit Bandfugen:
    fugen = (Schichthöhe, Fugenbreite, Tiefe) in Metern zieht waagrechte Nuten ins Bild und ins Relief (Stuck-Erdgeschoss)"""
    if REGELN or PROBE:
        return
    def hol(karte, daten, m=n):
        p = K._tex(tex, karte)
        return lade(p, m, daten)[:, :, :3] if p else None
    lin = von_srgb(hol('color', False))
    if hell:
        lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
    lin = lin * np.array(farbe, np.float32)
    nm = hol('normal', True, nn or n)
    if fugen:
        def nut(m):
            y = (np.arange(m) + .5) / m * breite
            d = np.abs((y / fugen[0] + .5) % 1 - .5) * fugen[0]            # Abstand zur nächsten Fuge
            return np.clip(1 - d / (fugen[1] / 2), 0, 1), y
        g, _ = nut(n)
        lin = lin * (1 - .5 * g ** 1.5)[:, None, None]
        if nm is not None:
            m = nm.shape[0]
            g, y = nut(m)
            steig = np.gradient(-fugen[2] * g, y)                           # Steigung der Oberfläche nach oben
            v = nm * 2 - 1
            v[:, :, 1] += (-steig * 1.2)[:, None]
            v /= np.linalg.norm(v, axis=2, keepdims=True)
            nm = v * .5 + .5
    c = nach_srgb(np.clip(lin, 0, 1))
    d = 'london_k_' + schluessel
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


if not PROBE:
    kachel('stock', 'yellow_brick', 2.0)                                         # gelber Londoner Ziegel mit Ruß
    kachel('rot', 'Bricks101', 2.0, farbe=(.78, .69, .68))                       # roter Ziegel, etwas dunkler und weniger orange als im Foto
    kachel('putz', 'Plaster001', 2.0, hell=.84, nn=512)                          # glatter gestrichener Stuck
    kachel('rustika', 'Plaster001', 2.0, hell=.84, nn=512, fugen=(1 / 3, .034, .014))   # derselbe Stuck mit Bandfugen fürs Erdgeschoss
    kachel('sandstein', 'sandstone_blocks_05', 2.1, hell=.80)                    # bossierte Sandsteinquader
    kachel('quader', 'sandstone_blocks_08', 3.0, hell=.82)                       # glatte Sandsteinquader (Edinburgh New Town, Bath)
    kachel('kalkstein', 'yellow_stone_wall', 2.0, hell=.80)                      # lagerhaftes Bruchsteinmauerwerk aus Kalkstein
    kachel('schiefer', 'grey_roof_tiles_02', 1.5, orm=True)
    kachel('steindach', 'roof_slates_02', 3.0, orm=True)

# ---------- Regeln ----------
TUER_F = ['#0d0d0f', '#101a33', '#12301f', '#7a1418', '#0d0d0f', '#1d3f5e', '#c9a21a', '#3b1420', '#5d7f8f', '#16202a']   # Haustüren: Schwarz, Marine, Flaschengrün, Rot, Gelb, Taubenblau
STOCK_F = ['#ffffff', '#f3ebe0', '#e6dccf', '#fff6e8', '#dcd2c6', '#f0e6d6']                                          # Ziegel bleiben in ihrer Farbe: nur etwas heller, dunkler, rußiger
ROT_F = ['#ffffff', '#f2e4dc', '#e6d6d0', '#fff0e6', '#dccac4']
WEISS_F = ['#f4f0e6', '#efe9dc', '#f7f4ec', '#e9e2d0', '#f2ecdf', '#ece6d8']
RUSTIKA = {'name': 'rustika', 'kachel': 'rustika', 'nur': 'eg', 'abplatzen': 0, 'feucht': .5, 'algen': .12, 'flecken': .35}
ZIEGEL = lambda name, kach, farben, gew, **mehr: {'name': name, 'kachel': kach, 'abplatzen': 0, 'feucht': .3, 'algen': .06, 'flecken': .5, 'gewicht': gew, 'farben': farben, **mehr}
FLACH = lambda kamine, farbe='#8f9299': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'schiefer', 'farbe': farbe, 'kamine': kamine, 'attika': ATT}

K.regeln = {   # georgianische Reihenhäuser
    'feld': [2.15, 2.9], 'geschoss': 3.4, 'erdgeschoss': 3.8, 'rand': .5,
    'wand': ZIEGEL('stock', 'stock', STOCK_F, 3, eg='rustika', egAnteil=.6),
    'waende': [ZIEGEL('rot', 'rot', ['#eaded8', '#dccfc8', '#d2c4bc'], .35, eg='rustika', egAnteil=.45), {**RUSTIKA, 'farben': WEISS_F}],
    'farben': {'wand': ['#ffffff'], 'akzent': TUER_F},
    'dach': FLACH(1.6), 'haus': {'breite': [5.4, 7.6], 'traufsprung': .35},
    'balkon': 0, 'edel': .85, 'band': .8, 'baender': 'eg', 'dg': .8, 'krone': 0, 'symmetrie': 0,
    'tueren': {'abstand': 7, 'mitte': .1, 'wand': 2.6}, 'hof': {'fenster': .7},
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
    jem, ges, flach, alle_inseln = {}, 0., 0., [0]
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
        inseln = sum(1 for f in t.f if not f[2]) + len({int(f[2][0][0] // 500) for f in t.f if f[2]})   # grob: jede Fläche ohne eigene Abwicklung wird eine Insel
        alle_inseln[0] += inseln
        print('  %-18s %6.1f m2  gewichtet %5.1f  %4d Dreiecke  %3d Inseln  Kasten %.2f x %.2f x %.2f' % (t.name, roh_, gew, sum(len(f[0]) - 2 for f in t.f), inseln, hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('Gewichtete Fläche zusammen %.1f m2: bei 62 %% Füllung %.0f Punkte je Meter im 2048er Atlas; flach %.0f m2: etwa %.0f Punkte je Meter' % (ges, 2048 * math.sqrt(.62 / ges), flach, 1024 * math.sqrt(.72 / flach)))
    print('Dreiecke zusammen', sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile), 'in', len(K.teile), 'Teilen,', alle_inseln[0], 'Inseln')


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

ALLE = '_alle_london.json'   # alle Teile mit ihren Angaben, wie sie aus dem Backen kommen: Vorlage der Spielarten, wird nicht ausgeliefert
# Hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))


def backe_verbunden(art, bild, proben, obs, aktiv=None, rand=8, **kw):
    """Blender backt gewählte Objekte eines nach dem anderen und richtet dafür jedes Mal die ganze Szene neu ein: bei über 50 Teilen kostet das
    ein Vielfaches der Rechenzeit. Darum backen hier alle Teile als ein verbundenes Abbild in einem Zug; die Abwicklung ist dieselbe, das Ergebnis auch. Die Materialien rechnen im Raum des einzelnen Teils (Schrift,
    Türfelder): das Abbild trägt diesen Ort je Ecke als Zahl mit, und die Materialien lesen ihn für die Dauer des Backens von dort"""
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
    os.replace(os.path.join(K.aus, 'london.json'), os.path.join(K.aus, ALLE))
elif not os.path.exists(os.path.join(K.aus, ALLE)):   # Vorlage fehlt: aus den Spielarten wieder zusammensetzen
    js_, alle_ = None, {}
    for f in sorted(os.listdir(K.aus)):
        if f.startswith('london') and f.endswith('.json'):
            js_ = json.load(open(os.path.join(K.aus, f), encoding='utf-8'))
            for t in js_['teile']:
                alle_.setdefault(t['name'], t)
            alle_k = {**alle_k, **js_['kacheln']} if 'alle_k' in globals() else dict(js_['kacheln'])
    js_.update(teile=list(alle_.values()), kacheln=alle_k)
    json.dump(js_, open(os.path.join(K.aus, ALLE), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


# ---------- Spielarten: dieselben Teile und Bilder, andere Auswahl, Gewichte und Regeln ----------
def spielart(name, liste, regeln, kacheln):
    """liste: [(Teilname, {Angaben, die für diese Spielart anders sind; None löscht eine Angabe})]. Ein Teil darf mehrfach vorkommen (etwa als eg und og)"""
    js = json.load(open(os.path.join(K.aus, ALLE), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    if REGELN:   # Rolle und Angaben aus diesem Skript, Maße und Bildausschnitte aus dem letzten Backen
        for t in K.teile:
            nach[t.name].update(rolle=t.rolle, **t.meta)
    teile = []
    for tn, anders in liste:
        t = dict(nach[tn]); t.update(anders)
        teile.append({k: v for k, v in t.items() if v is not None})
    namen = {t['name'] for t in teile}
    if not REGELN:
        schreibe_glb(os.path.join(K.aus, name + '.glb'), [K._netz(t) for t in K.teile if t.name in namen])
    js.update(name=name, regeln=regeln, teile=teile, kacheln={k: js['kacheln'][k] for k in kacheln})
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


T = lambda name, **anders: (name, anders)
GEORG = [T('og_sash'), T('og_sash_rollo'), T('og_sash_netz')]
STUCK = [T('og_stuck'), T('og_stuck_rollo')]
VIKT = [T('og_vikt'), T('og_vikt_netz')]
RAND = [T('og_rand'), T('og_rand_netz')]
LAEDEN = lambda f=1.: [T('eg_laden_a', gewicht=3 * f), T('eg_laden_b', gewicht=3 * f), T('eg_laden_c', gewicht=2 * f), T('eg_pub', gewicht=1.4 * f)]
ALS_EG = lambda name, sitz, gew: T(name, rolle='eg', art='fenster', sitz=sitz, gewicht=gew, familie=None)
SATTEL = lambda neigung, kachel, farbe, kamine, ue=.2, **mehr: {'form': 'sattel', 'neigung': neigung, 'ueberstand': ue, 'kachel': kachel, 'farbe': farbe, 'kamine': kamine, **mehr}

spielart('london', GEORG + [T('og_stuck', gewicht=1.4), T('og_stuck_rollo', gewicht=.9), T('og_hoch'), T('dg_sash'),
    T('eg_sash'), T('eg_sash_netz'), T('eg_tuer_georg'), T('sims_georg'), T('band'), T('sockel_gitter'), T('dach_kamin_block'),
    T('anbau_laterne', anteil=.04), T('anbau_rohr', anteil=.3), T('anbau_blumen'), T('anbau_alarm', anteil=.03), T('anbau_plakette')], K.regeln, ['stock', 'rot', 'rustika', 'schiefer'])

spielart('london_stuck', STUCK + [T('og_tuer'), T('dg_stuck'), T('eg_sash'), T('eg_sash_netz'), T('eg_tuer_portikus'),
    T('sims_stuck'), T('band'), T('sockel_gitter'), T('lauf_balkon'), T('dach_kamin_stein', nur='flach'), T('anbau_laterne', anteil=.03), T('anbau_blumen', anteil=.1), T('anbau_plakette', anteil=.02)], {
    'feld': [2.65, 3.4], 'geschoss': 3.5, 'erdgeschoss': 3.9, 'rand': .5,
    'wand': {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .22, 'algen': .04, 'flecken': .15, 'eg': 'rustika'}, 'waende': [RUSTIKA],
    'farben': {'wand': WEISS_F + ['#f1eee4', '#e6ddd0', '#dfe5e6', '#efd9d2'], 'akzent': ['#0d0d0f', '#0d0d0f', '#0d0d0f', '#101a33', '#12301f', '#16202a', '#7a1418']},
    'dach': FLACH(1.3, '#9a9da3'), 'haus': {'breite': [6.5, 9.5], 'traufsprung': .2},
    'balkon': 0, 'edel': .9, 'band': .9, 'baender': 'eg', 'dg': .9, 'krone': 0, 'symmetrie': 0,
    'tueren': {'abstand': 8.5, 'mitte': .1, 'wand': 3.0}, 'hof': {'fenster': .7},
}, ['putz', 'rustika', 'schiefer'])

# Viktorianische Reihenhäuser: einmal in rotem, einmal in gelbem Ziegel (eine Straße ist aus einem Ziegel gebaut). Zwei Wandarten mit demselben Bild,
# damit die Ziegel ihre eigene Farbe behalten und nicht die Hausfarbe aus der Karte annehmen
for name, kach, f1, f2 in (('london_rot', 'rot', ROT_F, ['#f2e0d6', '#e2cfc6', '#ead6ca']), ('london_gelb', 'stock', STOCK_F, ['#efe4d2', '#e2d6c4', '#f6ecda'])):
    spielart(name, VIKT + [ALS_EG('og_vikt', .95, 3), ALS_EG('og_vikt_netz', .95, 3), T('eg_tuer_vikt'), T('erker'), T('erkerdach'),
        T('sims_traufe'), T('band'), T('dach_kamin_rot'), T('dach_gaube'),
        T('anbau_rohr', anteil=.5), T('anbau_schuessel'), T('anbau_alarm'), T('anbau_blumen', anteil=.08)], {
        'feld': [1.95, 2.9], 'geschoss': 3.1, 'erdgeschoss': 3.45, 'rand': .28,
        'wand': ZIEGEL(kach, kach, f1, 2), 'waende': [ZIEGEL(kach + '2', kach, f2, 1)],
        'farben': {'wand': ['#ffffff'], 'akzent': TUER_F},
        'dach': SATTEL(36, 'schiefer', '#aeb2ba', 1.5, gauben={'anteil': .2, 'abstand': 5, 'hoch': .3}), 'haus': {'breite': [4.8, 6.2], 'traufsprung': .25},
        'erker': {'anteil': .85, 'von': 0, 'bis': 1, 'spalte': 'seite'},
        'balkon': 0, 'edel': 0, 'band': .35, 'dg': 0, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 5.5, 'mitte': 0, 'wand': 2.4}, 'hof': {'fenster': .7},
    }, [kach, 'schiefer'])

spielart('london_laden', GEORG + VIKT + STUCK + [T('dg_sash'), *LAEDEN(), T('sims_georg'), T('dach_kamin_block'), T('dach_kamin_stein', nur='flach', gewicht=.6),
    T('anbau_pubschild', geschosse='og', hoehe=1.25, anteil=.05), T('anbau_laterne', anteil=.06), T('anbau_markise'), T('anbau_alarm', anteil=.08), T('anbau_blumen', anteil=.06, geschosse='og')], {
    'feld': [3.0, 3.8], 'geschoss': 3.4, 'erdgeschoss': 3.75, 'rand': .3,   # keine eigenen Haustüren: jede Ladenfront hat ihre Tür
    'wand': ZIEGEL('stock', 'stock', STOCK_F, 2.2, familien=['georg', 'vikt', 'stuck']),
    'waende': [ZIEGEL('rot', 'rot', ROT_F, 1.6, familien=['vikt', 'georg']), {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .35, 'algen': .08, 'flecken': .4, 'gewicht': 1, 'farben': WEISS_F + ['#d9d2c2', '#cfd6d8', '#e6d3b8'], 'familien': ['stuck']}],
    'farben': {'wand': ['#ffffff'], 'akzent': ['#0d0d0f', '#12301f', '#101a33', '#5a1218', '#2a2d30', '#1f3d4a', '#3b1420', '#33402a']},
    'dach': FLACH(1.3), 'haus': {'breite': [5.6, 8.5], 'traufsprung': 1.4},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': .4, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 16, 'mitte': 0, 'wand': 2.6}, 'hof': {'fenster': .7},
}, ['stock', 'rot', 'putz', 'schiefer'])

spielart('london_schott', RAND + [ALS_EG('og_rand', 1.05, 4), ALS_EG('og_rand_netz', 1.05, 3), *LAEDEN(.22), T('eg_tuer_vikt'), T('erker'), T('erkerdach'),
    T('sims_stein'), T('band'), T('sockel_stein'), T('krone_stufen'), T('dach_kamin_stein'), T('dach_gaube'), T('anbau_rohr', anteil=.8), T('anbau_laterne', anteil=.03), T('anbau_alarm', anteil=.03)], {
    'feld': [2.4, 3.2], 'geschoss': 3.35, 'erdgeschoss': 3.75, 'rand': .5,
    'wand': {'name': 'sandstein', 'kachel': 'sandstein', 'abplatzen': 0, 'feucht': .45, 'algen': .1, 'flecken': .6, 'gewicht': 2},
    'waende': [{'name': 'quader', 'kachel': 'quader', 'abplatzen': 0, 'feucht': .45, 'algen': .1, 'flecken': .6, 'gewicht': 1.2}],
    'farben': {'wand': ['#b9ac94', '#a89d88', '#c4b69b', '#9a9080', '#b3a58a', '#8c8476', '#c9b99a', '#a9806c'], 'akzent': ['#101a33', '#3b1420', '#12301f', '#0d0d0f', '#5a1218', '#1f3d4a']},
    'dach': SATTEL(40, 'schiefer', '#9da1a8', 1.8, ue=.1, gauben={'anteil': .25, 'abstand': 5.5, 'hoch': .3}), 'haus': {'breite': [8, 13], 'traufsprung': .5},
    'erker': {'anteil': .4, 'von': 0, 'bis': 9, 'spalte': 'seite'},
    'balkon': 0, 'edel': 0, 'band': .5, 'dg': 0, 'krone': .4, 'symmetrie': .2, 'tueren': {'abstand': 10, 'mitte': .2, 'wand': 2.6}, 'hof': {'fenster': .75},
}, ['sandstein', 'quader', 'schiefer'])

spielart('london_dorf', [T('og_pfosten2'), T('og_pfosten3'), ALS_EG('og_pfosten2', .88, 2), ALS_EG('og_pfosten3', .88, 3), T('eg_tuer_dorf'),
    T('sims_stein'), T('dach_kamin_stein'), T('anbau_blumen', anteil=.12, geschosse='eg'), T('anbau_rohr', anteil=.4), T('anbau_laterne', anteil=.03)], {
    'feld': [2.3, 3.3], 'geschoss': 2.6, 'erdgeschoss': 2.9, 'rand': .6,
    'wand': {'name': 'kalkstein', 'kachel': 'kalkstein', 'abplatzen': 0, 'feucht': .4, 'algen': .25, 'flecken': .5},
    'farben': {'wand': ['#d9c496', '#cfba8a', '#e0cda4', '#c8b48a', '#d6c6a2', '#ccb98e'], 'akzent': ['#3f4a3a', '#5a6a5c', '#2a3340', '#6b4a2f', '#7d8a84', '#3b1420']},
    'dach': SATTEL(50, 'steindach', '#b9b2a2', 1.4, ue=.12, ortgang=.06), 'haus': {'breite': [6, 10], 'traufsprung': .6},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .3, 'tueren': {'abstand': 9, 'mitte': .4, 'wand': 2.6}, 'hof': {'fenster': .6},
}, ['kalkstein', 'steindach'])

spielart('london_irland', [T('og_rand', sitz=.72), T('og_rand_netz', sitz=.72), ALS_EG('og_rand', 1.0, 4), ALS_EG('og_rand_netz', 1.0, 3), *LAEDEN(.6), T('eg_tuer_vikt'), T('sims_traufe'), T('sockel_stein'),
    T('dach_kamin_rot'), T('dach_gaube'), T('anbau_pubschild', anteil=.05), T('anbau_laterne', anteil=.04), T('anbau_blumen', anteil=.12), T('anbau_rohr', anteil=.5), T('anbau_schuessel', anteil=.04)], {
    'feld': [2.4, 3.3], 'geschoss': 3.2, 'erdgeschoss': 3.75, 'rand': .4,
    'wand': {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .4, 'algen': .15, 'flecken': .35},
    'farben': {'wand': ['#e0c876', '#c9806f', '#86a9bf', '#97b59d', '#f2efe6', '#deb0b8', '#b97a62', '#a6c4c4', '#efe3bd', '#a892a8', '#f2efe6', '#d8d2c4', '#657f99', '#e9e4d6', '#c9cdc6'], 'akzent': ['#101a33', '#7a1418', '#12301f', '#0d0d0f', '#3b1420', '#1f3d4a', '#5a3a1a']},
    'dach': SATTEL(38, 'schiefer', '#9da1a8', 1.5, ue=.18, gauben={'anteil': .12, 'abstand': 5, 'hoch': .3}), 'haus': {'breite': [5.5, 9], 'traufsprung': .9},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .2, 'tueren': {'abstand': 9, 'mitte': .2, 'wand': 2.6}, 'hof': {'fenster': .7},
}, ['putz', 'schiefer'])

# ---------- Vorschau ----------
if len(a) > 2 and not REGELN:
    for t in K.teile:
        if t.name not in ('sims_georg', 'band', 'sockel_gitter') and t.rolle in ('sims', 'sockel', 'band'):
            t.rolle = 'aus'
    K.vorschau(a[2], reihen=[['eg_sash', 'eg_tuer_georg', 'eg_laden_a', 'eg_pub', 'eg_tuer_vikt', 'eg_tuer_portikus', 'eg_tuer_dorf', 'eg_laden_b'], ['og_hoch', 'og_sash_rollo', 'og_stuck', 'og_tuer', 'og_vikt', 'og_rand', 'og_pfosten2', 'og_pfosten3'],
                             ['og_sash', 'og_sash_netz', 'og_sash_rollo', 'dg_stuck', 'og_vikt_netz', 'og_rand_netz', 'og_stuck_rollo', 'dg_sash']],
               wand=(.47, .36, .22), akzent=(.02, .08, .05), feld=3.0)
