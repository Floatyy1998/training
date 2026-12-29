# Bausatz Paris: Paris und die französischen Großstadtblöcke nach seinem Vorbild (Lyon, Bordeaux, Marseille, auch die Boulevards von Brüssel und Bukarest).
# Zwei Backläufe (SATZ a und b, jeder mit eigenem Atlas), drei Spielarten (je eine JSON):
#   a: paris      Haussmann-Block: Kalksteinquader von frisch gewaschen bis rußgrau, Erdgeschoss samt Zwischengeschoss mit Bandfugen. Vier Fassadenfamilien, je Haus eine:
#                 a = durchlaufender Balkon über dem Sockelgeschoss und unter dem Hauptgesims, gerade Verdachungen; b = Stichbögen, Giebel, Kreuzgitter; c = schlichte Front um 1850 mit
#                 Lamellenläden, ohne lange Balkone, auch verputzt; d = um 1890, einzelne Balkone, Pilastergewände. Dreizehn Läden, dazu neutrale Felder ohne Namen, drei Tore und Türen mit
#                 Hausnummer, Zinkmansarde mit drei Gauben, Kamine mit Reihen von Tontöpfen. Für Häuser ab etwa 15 m Wandhöhe in der dichten Innenstadt (Boulevards, Avenuen).
#   b: paris_alt  ältere Putzhäuser (Marais, Montmartre, Quartier Latin, Altstädte von Lyon und Bordeaux): schlanke hohe Fenster, Lamellenläden in vier gedeckten Farben, Holztor mit
#                 Schlupftür, Laternen, blaue Straßenschilder, Prellsteine, leicht zurückgeneigte Fronten; steile Dächer aus Zink, braunen Plattziegeln oder Schiefer, drei Gauben.
#                 Für niedrige und schmale Häuser (unter etwa 15 m Wandhöhe oder Front unter 9 m), Gassen, Hinterhöfe, Vororte.
#      paris_brique  Pariser Ziegelhäuser von 1895 bis 1930 (Sozialbauten am Ring der Boulevards des Maréchaux): roter oder ockergelber Ziegel mit Bändern in der Gegenfarbe, glasierte
#                 Stürze, steinerne Erker, Loggien im obersten Geschoss, Türen aus Schmiedeeisen und Glas. Für große Blöcke am Stadtrand und wo die Karte Ziegel als Baustoff nennt.
# Aufruf: blender -b --factory-startup -P paris.py -- <Texturensammlung> <Ausgabeordner>     (startet sich für jeden Satz selbst noch einmal, nacheinander)
# PARIS_SATZ=a|b: nur diesen Satz. RAMPE_PROBE=1: nur die rohen Teile mit ihren Materialien rendern (ohne Backen; RAMPE_NUR=name,name/name,...: je Gruppe ein Bild), RAMPE_PROBE=2: nur Flächen und Dreiecke drucken,
# RAMPE_REGELN=1: nur die Regelsätze der Spielarten neu schreiben (Teile und Bilder bleiben, wie sie zuletzt gebacken wurden)
import bmesh, bpy, json, math, os, subprocess, sys
import numpy as np
SATZ = os.environ.get('PARIS_SATZ')
if not SATZ:   # jeder Satz in einem eigenen Lauf: der Speicher der Grafikkarte ist danach wieder frei
    i = sys.argv.index('--')
    sys.exit(max(subprocess.run([bpy.app.binary_path, '-b', '--threads', '3', '--factory-startup', '-P', os.path.abspath(__file__), *sys.argv[i:]], env={**os.environ, 'PARIS_SATZ': s}).returncode for s in 'ab'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb


R = math.radians
a = argumente()
PROBE = os.environ.get('RAMPE_PROBE')
REGELN = bool(os.environ.get('RAMPE_REGELN'))
NAME = {'a': 'paris', 'b': 'paris_alt'}[SATZ]
BF, HE, HG = 2.9, 6.2, 3.25        # Haussmann: Bezugsbreite eines Feldes, Höhe von Erdgeschoss samt Zwischengeschoss, Höhe eines Obergeschosses
BA, HEA, HA = 2.3, 3.5, 2.95       # Altbau: schmalere Felder, niedrige Geschosse
BB, HEB, HB = 2.9, 3.9, 3.05       # Ziegelbauten
WORTE = [['BOULANGERIE', 'BRASSERIE', 'CAFÉ', 'LIBRAIRIE', 'TABAC', 'FLEURISTE', 'BISTROT', 'PHARMACIE'],   # allgemeine Wörter, keine Marken; je Bogen acht Zeilen
         ['FROMAGERIE', 'PÂTISSERIE', 'ÉPICERIE', 'CAVISTE', 'RESTAURANT', 'ANTIQUITÉS', 'CORDONNERIE', 'PRIMEURS'],
         ['3', '8', '11', '17', '24', '29', '36', '42'], ['5', '12', '19', '47', 'RUE DU PUITS', 'RUE DES LILAS', 'PASSAGE DU MOULIN', 'COUR DES ROSES']]
ZEILE = {w: i for i, w in enumerate(w for b_ in WORTE for w in b_)}
NUMMERN = [w for b_ in WORTE for w in b_ if w.isdigit()]
SCHRIFT = [os.path.join(os.path.dirname(os.path.abspath(a[1])), '%s_schrift%d.png' % (NAME, i)) for i in range(len(WORTE))]

def schriftbogen(pfad, worte):
    """Ein quadratisches Bild mit allen Wörtern untereinander (weiß auf schwarz, jedes Feld 8:1); die Schilder holen sich ihr Feld daraus.
    Quadratisch, weil ein Bild mit anderem Seitenverhältnis in einem Material das Packen des Atlas verzerrt"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(worte)
    noto = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'NotoSansHebrew-Regular.woff2'))   # Noto Sans samt lateinischem Alphabet, ohne überlappende Umrisse; liegt Blender bei
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(worte):
        c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.font = noto; c.size = 1; c.space_character = 1.12; c.materials.append(m)
        o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [p[0] for p in o.bound_box], [p[1] for p in o.bound_box]
        s = min(7.3 / max(max(xs) - min(xs), .01), .66 / max(max(ys) - min(ys), .01))
        o.scale = (s, s, s); o.location = (-(min(xs) + max(xs)) / 2 * s, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * s, 0)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)):   # fetter durch versetzte Abzüge: Blenders Umrissversatz reißt B und M auf
            q = o.copy(); q.location = (o.location.x + dx * .015 * s, o.location.y + dy * .015 * s, 0); sc.collection.objects.link(q)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 8; cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1024, 1024; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


for pf, wo in zip(SCHRIFT, WORTE):
    assert len(wo) == 8
    if not REGELN and not (PROBE and os.path.exists(pf)):
        schriftbogen(pf, wo)
K = Bausatz(NAME, a[0], a[1], flach=2048)   # die flache Fernstufe in voller Größe: schwache Geräte bekommen davon die halbe (1024), sonst sind Läden und Schilder dort nur Matsch
K.quellen['NotoSans'] = {'id': 'NotoSans', 'quelle': 'https://github.com/notofonts/hebrew', 'lizenz': 'SIL OFL 1.1 (liegt Blender bei; nur das gerenderte Schriftbild der Ladenschilder ist im Atlas, die Schrift selbst wird nicht ausgeliefert)'}
BILD = [bpy.data.images.load(pf) for pf in SCHRIFT] if not REGELN else []

# ---------- Materialien ----------
RUSS = (.085, .078, .068)   # Stadtruß: sitzt in allen Ritzen und unter allen Gesimsen
ZINK = (.365, .385, .398)   # Zinkblech, wie es das Dach im Mittel zeigt (Kachel zink mal Dachfarbe): Gauben, Rinnen und Abdeckungen sind dasselbe Blech


def anstrich(name, farbe, tint=None, dichte=.8, rau=.42, alt=.3, holz=0.):
    """Gestrichene Fläche: gleichmäßige Farbe, kaum sichtbare Pinselstriche, Schmutz nur in den Ecken, abgestoßen nur an den Kanten. Das Holzfoto der Sammlung macht den Lack fleckig wie Marmor"""
    k = K._neu(name, tint, dichte)
    grau = lambda v: k.vek(v, v, v)
    c = k.farbmal(farbe, grau(k.spanne(k.rauschen(70, 2, sx=1, sy=.03, versatz=2.2), .3, .7, .975, 1.025)))
    c = k.farbmal(c, grau(k.spanne(k.rauschen(1.1, 2, versatz=6.1), .3, .7, .965, 1.02)))
    c = k.mix(k.spanne(k.ritzen(.10), .30, .85, alt * 1.6, 0, weich=True), c, tuple(x * .30 for x in farbe))
    nrm, kante = k.rund(.0035)
    c = k.mix(k.mal(k.mal(kante, k.spanne(k.rauschen(18, 3, versatz=2.4), .5, .68)), alt * .8), c, tuple(min(1, x * 1.35 + .03) for x in farbe))
    if holz:   # Bretter: dunkle Fugen
        f = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, holz)), .5)), .465, .49, 0, 1)
        c = k.farbmal(c, grau(k.spanne(f, 0, 1, 1, .35))); nrm = k.relief(k.mal(f, -.006), 1., 1., nrm)
    k.fertig(c, rau, nrm)


def blech(name, farbe, dichte=.45, tint=None):
    """Zinkblech ohne Tarnmuster: ruhige Fläche, feine Regenfahnen, dunkel nur in den Ecken"""
    k = K._neu(name, tint, dichte)
    grau = lambda v: k.vek(v, v, v)
    c = k.farbmal(farbe, grau(k.spanne(k.rauschen(1.3, 3, versatz=3.3), .25, .75, .94, 1.06)))
    c = k.farbmal(c, grau(k.spanne(k.rauschen(9, 2, sx=1, sy=.05, versatz=7.3), .5, .8, 1., .90)))
    c = k.mix(k.spanne(k.ritzen(.16), .35, .9, .45, 0, weich=True), c, tuple(x * .3 for x in farbe))
    k.fertig(c, .46, k.rund(.004)[0])


MUSTER, _mu = {}, [-4., 0., 0.]   # Material -> Feld auf dem Musterblatt (x0, y0, Breite, Höhe in Metern)


def muster(name, w, h, dichte=1., tint=None, oy=0.):
    """Neues Material mit eigenem Feld auf dem Musterblatt: k.x und k.y zählen ab seiner linken unteren Ecke (y ab oy)"""
    if _mu[0] + w > 4.:
        _mu[0] = -4.; _mu[1] += _mu[2] + .1; _mu[2] = 0.
    x0, y0 = _mu[0], _mu[1]
    _mu[0] += w + .1; _mu[2] = max(_mu[2], h); MUSTER[name] = (x0, y0, w, h)
    k = K._neu(name, tint, dichte)
    k.x = k.math('SUBTRACT', k.x, x0); k.y = k.plus(k.y, oy - y0)
    return k


K.foto('stein', 'sandstone_blocks_08', 2.4, tint='wand', hell=.90, schmutz=.36, var=.05, streifen=.20, relief=.45, kante=.007, dreck=RUSS, dichte=.75)      # behauener Kalkstein: Gewände, Gesimse, Balkonplatten; nimmt die Hausfarbe an
K.foto('stein_g', 'sandstone_blocks_08', 2.4, tint='wand', hell=.90, schmutz=.36, var=.05, streifen=.20, relief=.45, kante=.007, dreck=RUSS, dichte=.5)     # derselbe Stein für große und ferne Flächen
K.foto('fuss', 'sandstone_blocks_08', 2.4, tint='wand', hell=.62, schmutz=.6, var=.06, streifen=.12, moos=.08, relief=.5, kante=.008, dreck=RUSS, dichte=.8)    # Stufen, Prellsteine
K.foto('kamin', 'Plaster001', 2.0, hell=.52, farbe=(1., .95, .86), schmutz=.8, var=.12, streifen=.45, relief=.4, kante=.01, dreck=(.05, .045, .04), dichte=.3)     # verputzte Kaminwand, oben schwarz vom Rauch
K.foto('kaminziegel', 'Bricks105', 2.4, hell=.50, farbe=(1.06, .97, .74), schmutz=.7, var=.10, streifen=.4, relief=.5, kante=.008, dreck=(.05, .045, .04), hoehe=1.2, dichte=.32)     # hoher Kaminblock aus gelbem Ziegel, unter dem Kranz verrußt
blech('zink', ZINK); blech('zink_d', (.80, .82, .84))                                        # zink_d: hell, nimmt über dachton die Dachfarbe des Hauses an
anstrich('weiss', (.80, .79, .755), dichte=.75, alt=.22)                                      # weiß gestrichene Fensterrahmen
anstrich('lack', (.80, .80, .80), tint='akzent', dichte=.68, alt=.3)                                     # Ladenfronten und Türen in der Akzentfarbe
K.glas('glas', vorhang=0)
K.eisen('eisen', rost=.05); K.mats['eisen']['dichte'] = .5
K.eisen('gestaenge', rost=0); K.mats['gestaenge']['dichte'] = .3                             # Arme der Markisen: fehlen in der flachen Fernstufe samt dem Tuch
K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
K.farbton('store', (.80, .78, .72), rau=.9, schmutz=.25, var=.05, dichte=.4)                 # weißes Rollo
K.farbton('innen', (.34, .27, .19), rau=.9, schmutz=.3, var=.05, dichte=.22)                 # Wangen und Decke im Schaufenster
K.farbton('dekor', (.40, .30, .19), rau=.6, schmutz=.3, var=.08, dichte=.35)                 # Boden im Schaufenster
K.farbton('messing', (.55, .38, .13), rau=.35, schmutz=.3, var=.05, dichte=.5)
for t_, (n_, f_) in enumerate((('ton', (.44, .185, .10)), ('ton_h', (.52, .30, .17)), ('ton_d', (.30, .125, .075)))):   # Kamintöpfe: frischer, heller und verrußter Ton
    k = K._neu(n_, None, .55)
    c = k.farbmal(f_, k.vek(*[k.spanne(k.rauschen(9, 3, versatz=1. + t_), .3, .7, .82, 1.12)] * 3))
    k.fertig(k.mix(k.spanne(k.rauschen(5, 3, sx=1, sy=.2, versatz=4.), .45, .75, 0, .5), c, (.06, .045, .035)), .85, None)
K.foto('schiefer', 'grey_roof_tiles_02', 1.5, hell=.075, farbe=(.80, .96, 1.22), schmutz=.35, var=.08, streifen=.15, relief=.8, kante=.004, dreck=RUSS, dichte=.42)     # Schiefer: Wangen der Holzgauben, Eckkuppel
K.farbton('guss', (.045, .047, .05), rau=.55, schmutz=.3, var=.1, dichte=.5)                 # Gusseisen: Fuß des Fallrohrs, Konsolen
K.farbton('lampe', (.82, .74, .55), rau=.3, schmutz=.2, var=.05, dichte=.6)                  # Milchglas der Laternen
K.farbton('kreuz', (.03, .52, .12), rau=.5, schmutz=.1, var=.05, dichte=.5); K.farbton('karotte', (.55, .022, .018), rau=.62, schmutz=.2, var=.05, dichte=.6)     # Apothekenkreuz, rote Raute der Tabakläden
k = K._neu('geflecht', None, 1.0)      # Geflecht der Kaffeehausstühle: rot und creme im Karo von 2,4 cm
fx_, fy_ = [k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', q, .048)), .5)), .24, .26) for q in (k.plus(k.x, k.mal(k.z, .7)), k.y)]
k.fertig(k.mix(k.math('ABSOLUTE', k.math('SUBTRACT', fx_, fy_)), (.36, .035, .03), (.70, .62, .46)), .45, None)
K.farbton('rattan', (.40, .23, .10), rau=.5, schmutz=.2, var=.08, dichte=.5); K.farbton('marmor', (.62, .61, .58), rau=.25, schmutz=.15, var=.08, dichte=.7)
PLATZ = ['p_schild', 'p_ware', 'p_raum', 'p_gast', 'p_tuch', 'p_nummer', 'p_glas', 'p_laden', 'p_kante', 'p_sturz', 'p_sims', 'p_emaille']   # Platzhalter: ihr Bild holen sich die Teile nach dem Backen vom Musterblatt, darum belegen sie im Atlas fast nichts
for n_ in PLATZ:
    K.farbton(n_, (.4, .4, .4), schmutz=0, var=0, dichte=.03)


def sockelstein(name):
    """Sockel aus Blöcken von 75 cm Länge mit scharfen Fugen; unten dunkler vom Spritzwasser"""
    k = K._neu(name, 'wand', 1.05)
    m = K._mittel('sandstone_blocks_08')
    n1 = k.rauschen(26, 5, versatz=2.); grau = lambda v: k.vek(v, v, v)
    c = k.farbmal((.60, .59, .56), grau(k.spanne(n1, .25, .75, .84, 1.12)))
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D'); k.setze(w.inputs['W'], k.math('FLOOR', k.math('DIVIDE', k.x, .75)))
    c = k.farbmal(c, grau(k.spanne(w.outputs['Value'], 0, 1, .90, 1.08)))
    fx = k.mal(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .75)), .5)), .75)
    fuge = k.spanne(fx, .366, .371, 0, 1)
    c = k.mix(k.spanne(k.plus(k.y, k.mal(k.rauschen(4, 3, versatz=8.2), .25)), .08, .42, .55, 0, weich=True), c, RUSS)
    c = k.mix(k.mal(fuge, .8), c, (.045, .042, .038))
    nrm = k.rund(.006)[0]
    k.fertig(c, .86, k.relief(k.plus(k.mal(n1, .004), k.mal(k.spanne(fx, .358, .371, 0, 1), -.008)), .8, 1., nrm))


def ziegelfoto(name, tex, breite, hoehe, farbe, tint=None, dichte=.8, relief=.6, hell=None):
    """Sichtziegel aus dem Foto der Wandkachel, in derselben Größe"""
    K.foto(name, tex, breite, tint=tint, farbe=farbe, schmutz=.4, var=.05, streifen=.2, relief=relief, kante=.004, dreck=RUSS, hoehe=hoehe, dichte=dichte, **({} if hell is None else {'hell': hell}))


def glasur(name, farbe, dichte=1.):
    """Glasierte Keramik (Stürze und Einlagen der Pariser Ziegelbauten): Fliesen von 11 x 22 cm mit hellen Fugen; matter Glanz, sonst blitzt der ganze Sturz in der Sonne weiß"""
    k = K._neu(name, None, dichte); grau = lambda v: k.vek(v, v, v)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    fx, fy = k.math('DIVIDE', k.x, .11), k.math('DIVIDE', k.y, .11)
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', fx), k.math('FLOOR', fy), 0.))
    rand = k.math('MAXIMUM', *[k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', q), .5)), .455, .47, 0, 1) for q in (fx, fy)])
    c = k.farbmal(farbe, grau(k.spanne(w.outputs['Value'], 0, 1, .72, 1.22)))
    k.fertig(k.mix(rand, c, (.42, .40, .35)), k.math('MAXIMUM', k.spanne(rand, 0, 1, 0, .8), k.spanne(w.outputs['Value'], 0, 1, .3, .5)), k.relief(k.mal(rand, -.003), 1., 1., None))


def ladenblatt(name, farbe):
    """Ein Flügel eines Lamellenladens (persienne) als ein Bild, 0,47 x 2,04 m: Rahmen, drei Querfriese, dazwischen Lamellen, die nach außen abfallen und oben Licht fangen"""
    k = muster(name, .47, 2.04, 1.05); grau = lambda v: k.vek(v, v, v)
    x, y = k.math('SUBTRACT', k.x, .235), k.y
    s = k.math('FRACT', k.math('DIVIDE', y, .044))
    rahmen = k.spanne(k.math('ABSOLUTE', x), .182, .184, 0, 1)
    for m, h in ((0., .09), (.96, .035), (2.04, .06)):
        rahmen = k.math('MAXIMUM', rahmen, k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', y, m)), h, h + .002, 1, 0))
    c = k.farbmal(farbe, grau(k.spanne(k.rauschen(70, 2, sx=1, sy=.03, versatz=2.2), .3, .7, .96, 1.03)))
    c = k.mix(k.spanne(k.rauschen(12, 3, versatz=9.), .62, .74, 0, k.spanne(y, .5, .0, .05, .5)), c, tuple(v * .55 + .07 for v in farbe))     # Wetterschaden nur unten
    lam = k.farbmal(c, grau(k.spanne(s, .45, .97, 1.02, .22, weich=True)))
    schatten = k.spanne(k.math('ABSOLUTE', x), .165, .184, 1., .62)                          # Rahmen wirft Schatten auf die Lamellen
    c = k.mix(rahmen, k.farbmal(lam, grau(schatten)), c)
    hoehe = k.math('MAXIMUM', k.mal(rahmen, .012), k.mal(k.math('SUBTRACT', 1., s), .018))
    k.fertig(c, .5, k.relief(hoehe, 1., 1., None))


def fensterglas(name, art, w, h):
    """Eine ganze Fensterscheibe mit dem Leben dahinter: dunkel, tuell (Gardine über die ganze Breite), seiten (gerafft an beiden Seiten), rollo (oben)"""
    k = muster(name, w, h, .6); grau = lambda v: k.vek(v, v, v)
    x, y = k.math('SUBTRACT', k.x, w / 2), k.y
    c, g = k.mix(k.spanne(k.rauschen(.8, 2, versatz=4.4), .3, .7), (.035, .045, .055), (.065, .085, .10)), 1.
    falten = k.spanne(k.rauschen(13, 2, sx=1, sy=.03, versatz=3.1), .3, .7, .60, 1.)
    if art == 'tuell':
        saum = k.spanne(k.math('ABSOLUTE', x), .012, .03)
        da = k.mal(saum, k.spanne(y, .02, .05)); c, g = k.mix(k.mal(da, .85), c, k.farbmal((.52, .52, .49), grau(falten))), k.spanne(da, 0, 1, 1., .4)
    elif art == 'seiten':
        rand = k.plus(k.spanne(y, .55, h, .33, .10, weich=True), k.mal(k.spanne(y, .55, 0., 0, 1, weich=True), -.06))
        da = k.spanne(k.math('SUBTRACT', k.math('ABSOLUTE', x), rand), 0, .012)
        c, g = k.mix(da, c, k.farbmal((.56, .50, .40), grau(falten))), k.spanne(da, 0, 1, 1., .4)
    elif art == 'rollo':
        da = k.spanne(y, h * .52, h * .52 + .006); c = k.farbmal(c, grau(k.spanne(y, h * .40, h * .52, 1., .7)))
        c, g = k.mix(da, c, k.farbmal((.66, .63, .56), grau(k.spanne(y, h * .5, h, 1., .82)))), k.spanne(da, 0, 1, 1., .35)
    k.fertig(c, .08, None, glas=g)


def gardine(name):
    """Tüllgardine hinter der Scheibe: halb durchsichtig, feine senkrechte Falten"""
    k = K._neu(name, None, .4)
    falten = k.spanne(k.rauschen(12, 2, sx=1, sy=.04, versatz=3.1), .3, .7, .6, 1.)
    k.fertig(k.farbmal((.42, .42, .40), k.vek(falten, falten, falten)), .35, None, glas=.5)


def tuerlack(name, felder, farbe=(.80, .80, .80), tint='akzent', dichte=1.):
    """Gestrichenes Türblatt mit erhabenen Feldern: die Felder sind gerechnet, das Blatt bleibt eine Fläche"""
    k = K._neu(name, tint, dichte); grau = lambda v: k.vek(v, v, v)
    hoch = rille = None
    for xa, ya, xb, yb in felder:
        d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, (xa + xb) / 2)), (xb - xa) / 2), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, (ya + yb) / 2)), (yb - ya) / 2))
        f, r = k.spanne(d, -.05, -.015, 1., 0.), k.spanne(k.math('ABSOLUTE', k.plus(d, .005)), .0, .012, 1., 0.)
        hoch, rille = (f, r) if hoch is None else (k.math('MAXIMUM', hoch, f), k.math('MAXIMUM', rille, r))
    c = k.farbmal(farbe, grau(k.spanne(k.rauschen(70, 2, sx=1, sy=.03, versatz=2.2), .3, .7, .97, 1.03)))
    c = k.farbmal(c, grau(k.spanne(rille, 0, 1, 1., .42)))
    c = k.mix(k.spanne(k.plus(k.y, k.mal(k.rauschen(9, 3, versatz=8.2), .3)), .10, .40, .5, 0, weich=True), c, tuple(v * .35 + .02 for v in farbe))   # unten stumpf und schmutzig
    c = k.mix(k.spanne(k.ritzen(.12), .3, .85, .5, 0, weich=True), c, tuple(v * .25 for v in farbe))
    k.fertig(c, k.spanne(k.rauschen(4, 3, versatz=5.), .3, .7, .30, .42), k.relief(k.plus(k.mal(hoch, .012), k.mal(rille, -.008)), 1., 1., k.rund(.003)[0]))


def bretter(name, breite=.17, farbe=(.80, .80, .80), tint='akzent', dichte=.9):
    """Brettertür mit aufgesetzten Querriegeln und Nagelreihen"""
    anstrich(name, farbe, tint, dichte, alt=.45, holz=breite)


def schild(name, wort, w, h, grund, schrift, glanz=.4, rand=False):
    """Schild mit einem Wort aus dem Schriftbogen (Feld 8:1, mittig). rand: schmaler Rahmen in der Schriftfarbe"""
    k = muster(name, w, h, 1.3); x0 = y0 = 0.
    hs = min(h * .92, w / 8 * (2.2 if len(wort) < 5 else 1.35 if len(wort) < 8 else 1.02)); zeile = ZEILE[wort]    # kurze Wörter stehen im Bogen mit viel Rand: größer setzen
    u = k.math('DIVIDE', k.math('SUBTRACT', k.x, x0 + w / 2 - hs * 4), hs * 8)
    v = k.math('DIVIDE', k.math('SUBTRACT', k.y, y0 + (h - hs) / 2), hs)
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    if BILD:
        t.image = BILD[zeile // 8]
    k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.plus(v, zeile % 8), 8), 0.))
    m = k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .04), k.spanne(v, 1., .96)))
    if rand:
        d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, x0 + w / 2)), w / 2), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, y0 + h / 2)), h / 2))
        m = k.math('MAXIMUM', m, k.spanne(k.math('ABSOLUTE', k.plus(d, .022)), .004, .007, 1, 0))
    c = k.farbmal(k.mix(m, grund, schrift), k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .93, 1.03)] * 3))
    k.fertig(c, glanz, None)


def emaille(name, wort, w, h, rand=(.80, .80, .78)):
    """Blaue Emailtafel mit Rand und weißer Schrift: Hausnummer und Straßenschild"""
    k = muster(name, w, h, 3.2 if w < .3 else 2.2); x0 = y0 = 0.; hs = h * .92 if w < .3 else min(h * .62, w / 8 * .86); zeile = ZEILE[wort]
    x, y = k.math('SUBTRACT', k.x, x0 + w / 2), k.math('SUBTRACT', k.y, y0 + h / 2)
    d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', x), w / 2), k.math('SUBTRACT', k.math('ABSOLUTE', y), h / 2)); b_ = .012 if w < .3 else .030
    v = k.plus(k.math('DIVIDE', y, hs), .5)
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    if BILD:
        t.image = BILD[zeile // 8]
    k.setze(t.inputs[0], k.vek(k.plus(k.math('DIVIDE', x, hs * 8), .5), k.math('DIVIDE', k.plus(v, zeile % 8), 8), 0.))
    zahl = k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .04), k.spanne(v, 1., .96)))
    c = k.mix(zahl, (.012, .045, .30), (.80, .80, .78))
    k.fertig(k.mix(k.spanne(d, -b_ - .002, -b_, 0, 1), c, rand), .25, None)


gardine('gardine')


YW = .55   # Unterkante der Auslagen auf dem Musterblatt = Höhe des Schaufensterbodens


def fach(k, breit, hoch):
    """Regal mit Fächern: u, f = Ort im Fach (u mittig, f von 0 bis 1), z und bunt = Zufall je Fach"""
    u, f = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, breit)), .5), k.math('FRACT', k.math('DIVIDE', k.math('SUBTRACT', k.y, YW), hoch))
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, breit)), k.math('FLOOR', k.math('DIVIDE', k.math('SUBTRACT', k.y, YW), hoch)), 0.))
    return u, f, w.outputs['Value'], w.outputs['Color']


def auslage(name, art, dichte=1.1, w=1.46):
    """Rückwand des Schaufensters mit Ware auf Regalböden, von oben warm beleuchtet. Jedes Stück hat Licht- und Schattenseite und wirft einen Schatten auf die Rückwand"""
    k = muster(name, w, 2.1, dichte, oy=YW)
    grau = lambda v: k.vek(v, v, v)
    if art in ('vorhang', 'pflanzen'):   # Nebenfenster ohne eigenen Namen: passt neben jeden Laden. Halbhoher Leinenvorhang oder Topfpflanzen, dahinter der dämmrige Raum mit Lampen
        c = k.mix(k.spanne(k.y, YW, YW + 2.1), (.085, .056, .036), (.21, .137, .084))
        lx, ly = k.mal(k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, .12), .70)), .5), .70), k.math('SUBTRACT', k.y, YW + 1.62); d = k.math('SQRT', k.plus(k.mal(lx, lx), k.mal(ly, ly)))
        c = k.mix(k.spanne(d, .05, .46, .42, 0, weich=True), c, (.84, .54, .25)); c = k.mix(k.mal(k.spanne(k.math('ABSOLUTE', lx), .004, .006, 1, 0), k.spanne(ly, .05, .06)), c, (.02, .02, .02))
        c = k.mix(k.spanne(d, .072, .078, 1, 0), c, k.mix(k.spanne(ly, -.07, .07), (1., .88, .66), (.95, .72, .42)))
        if art == 'vorhang':
            falte = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, k.mal(k.rauschen(3.1, 1, versatz=2.), .10)), .098)), .5))
            tuch = k.farbmal((.78, .73, .62), grau(k.mal(k.spanne(falte, .04, .5, 1.08, .58, weich=True), k.spanne(k.y, YW, YW + 1., .80, 1.))))
            c = k.mix(k.spanne(k.y, YW + 1.02, YW + 1.015), c, tuch); c = k.mix(k.mal(k.spanne(k.y, YW + 1.02, YW + 1.025), k.spanne(k.y, YW + 1.05, YW + 1.045)), c, (.50, .35, .13))
        else:
            u, f, z, bunt = fach(k, .365, 2.1); h = k.math('SUBTRACT', k.y, YW); au = k.math('ABSOLUTE', u); hm, rx = k.plus(.46, k.mal(z, .16)), k.plus(.30, k.mal(z, .14))
            v = k.n('ShaderNodeTexVoronoi', feature='F1'); v.inputs['Scale'].default_value = 24.; k.setze(v.inputs['Vector'], k.vek(k.x, k.mal(k.y, .62), 0.)); blatt = v.outputs['Distance']
            rund = k.plus(k.math('POWER', k.math('DIVIDE', u, rx), 2.), k.math('POWER', k.math('DIVIDE', k.math('SUBTRACT', h, hm), k.plus(.24, k.mal(z, .12))), 2.))
            laub = k.farbmal(k.mix(k.spanne(z, .45, .5), (.060, .150, .035), (.10, .19, .075)), grau(k.mal(k.spanne(blatt, .08, .60, 1.7, .30), k.spanne(k.math('SUBTRACT', h, hm), -.3, .3, .7, 1.25))))
            c = k.mix(k.spanne(k.plus(rund, k.mal(blatt, .55)), 1.16, 1.20, 1, 0), c, laub)
            topf = k.mal(k.spanne(h, .235, .230), k.spanne(k.math('SUBTRACT', au, k.spanne(h, 0, .23, .23, .31)), 0, .012, 1, 0)); ton = k.mix(k.spanne(z, .5, .52), (.46, .19, .095), (.62, .60, .54))
            c = k.mix(topf, c, k.farbmal(ton, grau(k.mal(k.spanne(u, -.35, .35, 1.2, .55), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', h, .19)), .004, .010, .7, 1.)))))
            c = k.mix(k.spanne(k.y, YW + .012, YW + .010), c, (.40, .30, .19))
        k.fertig(c, .5, None, glas=.12); return
    breit, hoch = {'buecher': (.044, .35), 'dosen': (.105, .30), 'flaschen': (.092, .42), 'brot': (.17, .35), 'torten': (.24, .35), 'kaese': (.27, .30), 'blumen': (.26, .70), 'obst': (.30, .35), 'stoffe': (.165, 1.05), 'porzellan': (.23, .35), 'schuhe': (.29, .30)}[art]
    u, f, z, bunt = fach(k, breit, hoch)
    au = k.math('ABSOLUTE', u); zyl = k.spanne(k.plus(u, .12), -.55, .55, 1.12, .62)      # runde Körper: links hell, rechts im Schatten
    oben = lambda h, weich=.012: k.spanne(f, k.math('SUBTRACT', h, weich), h, 1, 0)
    grund = (.21, .150, .095)
    if art in ('dosen', 'flaschen'):     # Druckfarben von Schachteln und Etiketten statt gewürfelter Töne: Blau, Grün, Rot, Petrol, Orange, Grau
        q = k.math('FRACT', k.mal(z, 11.7)); bunt = (.045, .150, .390)
        for ab, ton in ((.22, (.060, .270, .120)), (.42, (.480, .050, .045)), (.60, (.050, .260, .290)), (.74, (.620, .270, .050)), (.86, (.230, .250, .270))):
            bunt = k.mix(k.spanne(q, ab, ab + .001), bunt, ton)
    if art == 'buecher':                 # Leinen- und Lederrücken: gedeckte Töne, jeder Rücken mit eigener Dicke, Höhe und Titel
        r, q = k.math('FRACT', k.mal(z, 7.31)), k.math('FRACT', k.mal(z, 23.7)); c = (.150, .022, .020)
        for ab, ton in ((.15, (.022, .036, .085)), (.29, (.300, .175, .075)), (.42, (.024, .066, .036)), (.54, (.560, .490, .350)), (.68, (.030, .023, .019)), (.79, (.380, .235, .060)), (.87, (.130, .170, .205)), (.94, (.620, .580, .500))):
            c = k.mix(k.spanne(z, ab, ab + .001), c, ton)
        b = k.plus(.385, k.mal(q, .095)); c = k.farbmal(c, grau(k.mal(k.spanne(r, 0, 1, .8, 1.25), k.spanne(k.math('SUBTRACT', b, au), 0, .20, .50, 1.))))
        hell = k.math('MAXIMUM', k.mal(k.spanne(z, .54, .541), k.spanne(z, .68, .679)), k.spanne(z, .94, .941)); druck = k.mix(hell, (.52, .39, .17), (.12, .045, .03)); mitte = k.plus(.36, k.mal(q, .22))
        titel = k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', f, mitte)), .058, .064, 1, 0), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.mal(f, 62.)), .5)), .22, .28, 1, 0))
        linie = k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', f, mitte)), .095)), .005, .009, 1, 0), k.spanne(r, .4, .41))
        c = k.mix(k.mal(k.math('MAXIMUM', titel, linie), k.spanne(k.math('SUBTRACT', b, au), .10, .13, 0, .8)), c, druck)
        da = k.mal(oben(k.plus(.66, k.mal(r, .23))), k.spanne(k.math('SUBTRACT', b, au), 0, .02)); grund = (.050, .034, .022)
    elif art == 'dosen':
        c = k.mix(.10, (.80, .80, .77), bunt)
        c = k.mix(k.mal(k.spanne(f, .16, .17), k.spanne(f, .36, .35)), c, bunt)
        c = k.mix(k.mal(k.mal(k.spanne(f, .42, .43), k.spanne(f, .46, .45)), k.spanne(au, .26, .27, 1, 0)), c, (.18, .18, .18))
        c = k.farbmal(c, grau(k.spanne(u, .30, .32, 1., .66)))                             # Seitenfläche der Schachtel
        da = k.mal(oben(k.plus(.50, k.mal(z, .28))), k.spanne(au, .41, .42, 1, 0)); grund = (.40, .40, .38)
    elif art == 'flaschen':
        rand = k.spanne(f, .54, .68, .36, .12, weich=True)
        c = k.farbmal(k.mix(k.spanne(z, .45, .5), (.018, .050, .018), k.mix(k.spanne(z, .8, .82), (.075, .010, .014), (.42, .36, .16))), grau(zyl))
        c = k.mix(k.mal(k.spanne(k.math('ABSOLUTE', k.plus(u, .17)), .02, .045, .5, 0), k.spanne(f, .66, .60)), c, (.62, .66, .58))
        etik = k.mal(k.mal(k.spanne(f, .17, .175), k.spanne(f, .42, .415)), k.spanne(au, .33, .34, 1, 0))
        c = k.mix(etik, c, k.farbmal((.72, .67, .52), grau(zyl)))
        c = k.mix(k.mal(etik, k.mal(k.spanne(f, .29, .295), k.spanne(f, .33, .325))), c, k.farbmal(bunt, (.7, .5, .5)))
        c = k.mix(k.spanne(f, .82, .825), c, k.mix(k.spanne(z, .5, .55), (.32, .05, .04), (.45, .33, .10)))
        da = k.mal(k.spanne(k.math('SUBTRACT', au, rand), 0, .015, 1, 0), oben(.93)); grund = (.15, .088, .045)
    elif art in ('brot', 'obst'):       # Laibe bzw. Kisten voller Früchte
        if art == 'brot':
            d = k.plus(k.math('POWER', k.math('DIVIDE', au, k.plus(.40, k.mal(z, .08))), 2.), k.math('POWER', k.math('DIVIDE', k.math('ABSOLUTE', k.math('SUBTRACT', f, .30)), k.plus(.17, k.mal(z, .12))), 2.))
            c = k.mix(k.spanne(k.plus(d, k.mal(f, -.8)), -.5, .8), k.mix(z, (.74, .46, .17), (.58, .29, .09)), (.20, .085, .025))
            schnitt = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.plus(k.mal(u, 4.), k.mal(f, 1.5))), .5)), .06, .10, .6, 0)
            c = k.mix(k.mal(schnitt, k.spanne(d, .55, .4)), c, (.84, .66, .38)); da = k.spanne(d, .95, 1.0, 1, 0); grund = (.40, .275, .155)
        else:
            v = k.n('ShaderNodeTexVoronoi', feature='F1'); v.inputs['Scale'].default_value = 17.; v.inputs['Randomness'].default_value = .45
            k.setze(v.inputs['Vector'], k.vek(k.x, k.y, 0.))
            sorte = k.mix(k.spanne(z, .33, .34), (.62, .05, .03), k.mix(k.spanne(z, .66, .67), (.80, .34, .03), (.20, .36, .05)))
            c = k.farbmal(sorte, grau(k.spanne(v.outputs['Distance'], .1, .62, 1.15, .22)))
            kiste = k.spanne(f, .28, .275); c = k.mix(kiste, c, k.farbmal((.52, .36, .19), grau(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', f, .15)), .012, .02, .4, 1.))))
            da = k.mal(oben(.66), k.spanne(au, .47, .48, 1, 0)); grund = (.10, .075, .05)
    elif art == 'kaese':                 # ganze Laibe, angeschnittene Ecken mit Löchern, Stapel kleiner weißer Käse
        ell = lambda y, a, h_: k.plus(k.math('POWER', k.math('DIVIDE', u, a), 2.), k.math('POWER', k.math('DIVIDE', k.math('SUBTRACT', f, y), h_), 2.))
        h = k.plus(.36, k.mal(z, .30)); deck = k.spanne(ell(h, .42, .085), .95, 1.02, 1, 0); rumpf = k.mal(k.spanne(au, .415, .425, 1, 0), oben(h))
        laib = k.farbmal(k.mix(k.spanne(z, .20, .21), (.60, .34, .11), (.72, .52, .24)), grau(k.mal(zyl, k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', f, k.mal(h, .55))), .06, .12, 1.12, .82))))
        laib = k.mix(deck, laib, k.mix(k.spanne(ell(h, .42, .085), .70, .78), (.80, .62, .33), (.62, .42, .18)))
        v = k.n('ShaderNodeTexVoronoi', feature='F1'); v.inputs['Scale'].default_value = 26.; k.setze(v.inputs['Vector'], k.vek(k.x, k.y, 0.))
        kante = k.plus(.36, k.mal(u, .50)); keil = k.mal(k.mal(k.spanne(k.math('SUBTRACT', f, kante), -.012, 0, 1, 0), k.spanne(u, -.42, -.41)), k.spanne(u, .42, .43, 1, 0))
        ecke = k.mix(k.spanne(v.outputs['Distance'], .16, .20, 1, 0), k.farbmal((.90, .69, .27), grau(k.spanne(k.math('SUBTRACT', kante, f), .0, .05, 1.15, .95))), (.55, .36, .10)); ecke = k.mix(k.spanne(u, .375, .385), ecke, (.50, .28, .09))
        lage = k.math('FRACT', k.math('DIVIDE', k.math('SUBTRACT', f, .055), .135)); stapel = k.mal(k.spanne(k.math('SUBTRACT', au, k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', lage, .5)), .30, .5, .30, .275)), 0, .012, 1, 0), oben(k.mix(k.spanne(z, .82, .83), (.46, .46, .46), (.325, .325, .325))))
        weiss = k.farbmal((.86, .83, .74), grau(k.mal(zyl, k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', lage, .5)), .38, .49, 1., .35))))
        c = k.mix(k.spanne(z, .40, .41), laib, k.mix(k.spanne(z, .70, .71), ecke, weiss)); da = k.mix(k.spanne(z, .40, .41), k.math('MAXIMUM', rumpf, deck), k.mix(k.spanne(z, .70, .71), keil, stapel)); grund = (.33, .24, .15)
    elif art == 'torten':    # flache runde Körper: Rand mit Rundung, Oberseite im Licht
        h = k.plus(.30, k.mal(z, .26)); b = k.plus(.30, k.mal(z, .14))
        da = k.mal(oben(h), k.spanne(k.math('SUBTRACT', au, b), 0, .012, 1, 0))
        c = k.mix(k.spanne(z, .3, .32), (.80, .52, .50), k.mix(k.spanne(z, .6, .62), (.30, .13, .06), (.82, .74, .56)))
        c = k.mix(k.spanne(k.math('SUBTRACT', h, f), .07, .06), c, (.86, .82, .74)); grund = (.60, .52, .46)
        c = k.farbmal(c, grau(k.mal(zyl, k.spanne(k.math('SUBTRACT', h, f), .0, .05, 1.25, 1.))))
    elif art == 'blumen':
        v = k.n('ShaderNodeTexVoronoi', feature='F1'); v.inputs['Scale'].default_value = 15.
        k.setze(v.inputs['Vector'], k.vek(k.x, k.y, 0.))
        kopf = k.mal(k.spanne(v.outputs['Distance'], .40, .46, 1, 0), k.spanne(f, .42, .50))
        c = k.farbmal(k.mix(k.spanne(k.rauschen(26, 2, versatz=1.1), .4, .6), (.020, .060, .016), (.09, .20, .05)), grau(k.spanne(f, .3, .9, .6, 1.2)))
        farbe = k.mix(k.spanne(z, .25, .27), (.66, .05, .08), k.mix(k.spanne(z, .5, .52), (.82, .38, .46), k.mix(k.spanne(z, .75, .77), (.84, .80, .70), (.84, .52, .05))))
        c = k.mix(kopf, c, k.farbmal(farbe, grau(k.spanne(v.outputs['Distance'], .05, .45, 1.1, .45))))
        eimer = k.mal(k.spanne(f, .34, .335), k.spanne(au, k.spanne(f, 0, .34, .29, .37), k.spanne(f, 0, .34, .30, .38), 1, 0))
        c = k.mix(eimer, c, k.farbmal((.42, .45, .47), grau(zyl)))
        busch = k.mal(k.spanne(f, .30, .31), k.spanne(k.plus(k.math('POWER', k.mal(au, 2.05), 2.), k.math('POWER', k.math('DIVIDE', k.math('SUBTRACT', f, .55), .40), 2.)), .95, 1.02, 1, 0))
        da = k.math('MAXIMUM', eimer, busch); grund = (.30, .28, .23)
    elif art == 'stoffe':
        c = k.farbmal(k.mix(.80, bunt, k.mix(z, (.46, .38, .27), (.13, .16, .21))), grau(k.mal(zyl, .8))); da = k.mal(oben(k.plus(.78, k.mal(z, .14))), k.spanne(au, .46, .48, 1, 0)); grund = (.10, .08, .06)
    elif art == 'schuhe':                # Paare auf Brettchen
        schaft = k.mal(k.spanne(u, -.16, .13, k.mix(k.spanne(z, .60, .61), (.46, .46, .46), (.70, .70, .70)), .27, weich=True), k.spanne(u, .22, .40, 1., .50, weich=True))
        da = k.mal(k.spanne(k.math('SUBTRACT', f, schaft), -.012, 0, 1, 0), k.mal(k.spanne(u, -.37, -.36), k.spanne(u, .385, .395, 1, 0)))
        c = k.farbmal(k.mix(k.spanne(z, .5, .52), (.20, .095, .04), k.mix(k.spanne(z, .8, .82), (.035, .03, .03), (.30, .15, .07))), grau(k.spanne(k.math('SUBTRACT', schaft, f), 0, .22, 1.7, .8)))
        c = k.mix(k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.mal(u, 26.)), .5)), .20, .26, 1, 0), k.mal(k.mal(k.spanne(u, -.06, -.05), k.spanne(u, .13, .12)), k.spanne(k.math('SUBTRACT', schaft, f), .10, .08))), c, (.62, .56, .46))      # Schnürung
        c = k.mix(k.spanne(f, .105, .10), c, (.045, .032, .024)); grund = (.42, .36, .28)
    else:                                # Porzellan: Teller auf dem Rand, dazwischen Krüge
        d = k.math('SQRT', k.plus(k.math('POWER', u, 2.), k.math('POWER', k.mal(k.math('SUBTRACT', f, .46), hoch / breit), 2.)))
        teller = k.mal(k.spanne(d, .42, .43, 1, 0), k.spanne(z, .45, .44)); krug = k.mal(k.mal(oben(.62), k.spanne(k.math('SUBTRACT', au, k.spanne(f, .1, .62, .30, .13, weich=True)), 0, .012, 1, 0)), k.spanne(z, .45, .46))
        c = k.mix(k.math('MAXIMUM', k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', d, .33)), .02, .03, 1, 0), k.spanne(d, .09, .10, 1, 0)), (.80, .79, .74), (.05, .12, .34))
        c = k.mix(k.spanne(z, .45, .46), c, k.farbmal(k.mix(k.spanne(z, .7, .72), (.20, .30, .42), (.68, .60, .46)), grau(zyl)))
        da = k.math('MAXIMUM', teller, krug); grund = (.30, .22, .15)
    wand = k.farbmal(grund, grau(k.spanne(f, .75, 1., 1., .45)))                               # Schatten unter dem nächsten Brett
    brett = k.spanne(f, .050, .055, 1, 0)
    c = k.mix(brett, k.mix(da, wand, c), k.farbmal((.50, .38, .24) if art not in ('dosen', 'torten') else (.62, .61, .58), grau(k.spanne(f, .0, .05, .55, 1.))))
    c = k.farbmal(c, grau(k.spanne(k.y, YW + 2.1, YW, 1.25, .82)))
    k.fertig(c, .5, None, glas=.12)


def raum(name, lampe, theke, dichte=.9, w=.80):
    """Blick durch eine Glastür oder die Scheiben eines Lokals: hinten Regal mit Flaschen oder Schubladen, davor Theke, Lampen. lampe: kugel, schirm, roehre; theke (Rückwand): bar, schrank, regal oder wand"""
    k = muster(name, w, 2.56, dichte, oy=.10); grau = lambda v: k.vek(v, v, v)
    c = k.mix(k.spanne(k.y, .3, 2.6), (.10, .066, .042), (.20, .130, .080))
    wand = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .60)), .5)), .44, .47, 1., .72)   # getäfelte Wand
    c = k.farbmal(c, grau(wand))
    c = k.mix(k.spanne(k.y, .62, .60), c, (.16, .115, .075))                                 # Dielenboden im Halbdunkel
    if theke == 'bar':
        b, h = .085, .36
        fx, fy = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, b)), .5), k.math('DIVIDE', k.math('SUBTRACT', k.y, 1.36), h)
        w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
        k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, b)), k.math('FLOOR', fy), 0.))
        f, z = k.math('FRACT', fy), w.outputs['Value']
        regal = k.mal(k.spanne(fy, 0, .01), k.spanne(fy, 2., 1.99))
        fl = k.mal(k.spanne(k.math('SUBTRACT', k.math('ABSOLUTE', fx), k.spanne(f, .45, .58, .33, .11)), 0, .03, 1, 0), k.spanne(f, k.plus(.70, k.mal(z, .16)), k.plus(.71, k.mal(z, .16)), 1, 0))
        flasche = k.mix(k.spanne(z, .34, .35), (.022, .060, .024), k.mix(k.spanne(z, .56, .57), (.170, .066, .016), k.mix(k.spanne(z, .76, .77), (.060, .016, .016), (.34, .33, .24))))       # grün, bernstein, rot, klar
        flasche = k.mix(k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', f, .27)), .10, .108, 1, 0), k.spanne(k.math('FRACT', k.mal(z, 9.3)), .25, .26)), flasche, (.56, .50, .38))      # Etikett
        flasche = k.farbmal(flasche, grau(k.spanne(fx, -.36, .36, 1.45, .55)))
        c = k.mix(regal, c, k.mix(k.mal(fl, k.spanne(z, .10, .12)), k.mix(f, (.62, .42, .22), (.34, .21, .10)), flasche))
        c = k.mix(k.mal(regal, k.spanne(f, .05, .06, 1, 0)), c, (.20, .12, .06))
    elif theke == 'regal':      # offene Borde mit Körben, Gläsern und Schachteln
        b, h = .155, .34
        fy = k.math('DIVIDE', k.math('SUBTRACT', k.y, 1.14), h); bx = k.plus(k.math('DIVIDE', k.x, b), k.mal(k.math('FLOOR', fy), .37))
        w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
        k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', bx), k.math('FLOOR', fy), 3.))
        f, fx, z = k.math('FRACT', fy), k.math('SUBTRACT', k.math('FRACT', bx), .5), w.outputs['Value']
        regal = k.mal(k.spanne(fy, 0, .01), k.spanne(fy, 3., 2.99))
        hoch = k.plus(.42, k.mal(k.math('FRACT', k.mal(z, 7.1)), .34))
        glas = k.mal(k.spanne(z, .34, .35), k.spanne(z, .67, .66)); korb = k.spanne(z, .34, .35, 1, 0)
        halb = k.plus(.36, k.mal(korb, k.spanne(f, .06, .5, 0., .09)))
        ding = k.mal(k.spanne(k.math('SUBTRACT', k.math('ABSOLUTE', fx), halb), 0, .03, 1, 0), k.spanne(k.math('SUBTRACT', f, hoch), 0, .02, 1, 0))
        flecht = k.math('MULTIPLY', k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.mal(f, 9.)), .5)), .30, .42, 1.1, .62), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.mal(fx, 7.)), .5)), .32, .46, 1., .8))
        farbe = k.mix(korb, k.mix(glas, k.mix(k.spanne(z, .83, .84), (.42, .33, .22), (.30, .11, .075)), k.mix(k.spanne(f, .30, .31), (.40, .24, .09), (.42, .41, .34))), k.farbmal((.40, .255, .115), grau(flecht)))
        farbe = k.mix(k.mal(k.mal(k.spanne(z, .67, .68), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', f, .27)), .08, .088, 1, 0)), k.spanne(k.math('ABSOLUTE', fx), .22, .23, 1, 0)), farbe, (.60, .55, .44))      # Schildchen auf den Schachteln
        farbe = k.farbmal(farbe, grau(k.spanne(fx, -.42, .42, 1.25, .65)))
        c = k.mix(regal, c, k.mix(ding, k.mix(f, (.40, .27, .15), (.20, .125, .065)), farbe))
        c = k.mix(k.mal(regal, k.spanne(f, .06, .07, 1, 0)), c, (.30, .19, .10))
    elif theke == 'wand':       # helle Wand über dem Paneel, zwei gerahmte Bilder, daneben der Durchgang nach hinten mit Vorhang
        c = k.mix(k.spanne(k.y, 1.18, 1.19), c, k.mix(k.spanne(k.y, 1.2, 2.5), (.30, .245, .165), (.46, .375, .25)))
        c = k.mix(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.y, 1.19)), .018, .022, 1, 0), c, (.15, .09, .05))
        kasten = lambda x, y, a, b_: k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, x)), a), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, y)), b_))
        for x, y, a, b_, oben, unten in ((-.23, 1.84, .105, .145, (.36, .44, .50), (.17, .21, .10)), (-.23, 1.44, .105, .085, (.50, .40, .27), (.24, .10, .055))):
            d = kasten(x, y, a, b_)
            c = k.mix(k.spanne(d, .016, .020, 1, 0), c, (.44, .30, .10)); c = k.mix(k.spanne(d, 0, .003, 1, 0), c, (.62, .58, .48))
            c = k.mix(k.spanne(d, -.022, -.019, 1, 0), c, k.mix(k.spanne(k.y, y - b_ * .25, y - b_ * .05), unten, oben))
        d = kasten(.19, 1.60, .155, .56)
        falte = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .052)), .5)), .05, .48, 1.15, .55)
        c = k.mix(k.spanne(d, .035, .039, 1, 0), c, (.155, .090, .048))
        c = k.mix(k.spanne(d, 0, .003, 1, 0), c, k.mix(k.spanne(k.x, .20, .205), k.mix(k.spanne(k.y, .7, 2.1), (.060, .040, .025), (.115, .078, .045)), k.farbmal((.24, .050, .040), grau(falte))))
    else:
        sx, sy = [k.math('MULTIPLY', k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', q, l)), .5)), l) for q, l in ((k.x, .30), (k.math('SUBTRACT', k.y, 1.16), .20))]
        fuge = k.math('MAXIMUM', k.spanne(sx, .140, .144), k.spanne(sy, .090, .094))
        lade_ = k.mix(k.spanne(k.math('SQRT', k.plus(k.mal(sx, sx), k.mal(sy, sy))), .012, .016, 1, 0), k.mix(k.spanne(k.y, 1.1, 2.2), (.25, .15, .08), (.36, .22, .12)), (.66, .48, .19))
        c = k.mix(k.mal(k.spanne(k.y, 1.16, 1.17), k.spanne(k.y, 2.16, 2.15)), c, k.mix(fuge, lade_, (.070, .042, .024)))
    c = k.mix(k.mal(k.spanne(k.y, .60, .61), k.spanne(k.y, 1.02, 1.01)), c, k.farbmal((.26, .155, .085), grau(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .42)), .5)), .40, .43, 1., .6))))
    c = k.mix(k.mal(k.spanne(k.y, 1.01, 1.02), k.spanne(k.y, 1.07, 1.06)), c, (.56, .50, .42))    # helle Platte der Theke
    if lampe == 'roehre':
        c = k.mix(k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.y, 2.46)), .03, .30, .5, 0, weich=True), 1.), c, (.90, .84, .70)); c = k.mix(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.y, 2.46)), .012, .016, 1, 0), c, (1., .97, .88))
    else:
        t = .62 if lampe == 'kugel' else .84
        lx, ly = k.mal(k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, .11), t)), .5), t), k.math('SUBTRACT', k.y, 2.30)
        d = k.math('SQRT', k.plus(k.mal(lx, lx), k.mal(ly, ly))); al = k.math('ABSOLUTE', lx)
        c = k.mix(k.spanne(d, .05, .42, .38, 0, weich=True), c, (.84, .54, .25))
        c = k.mix(k.mal(k.spanne(al, .004, .006, 1, 0), k.spanne(ly, .05, .06)), c, (.02, .02, .02))
        if lampe == 'kugel':
            c = k.mix(k.spanne(d, .066, .072, 1, 0), c, k.mix(k.spanne(ly, -.07, .07), (1., .88, .66), (.95, .72, .42)))
        else:   # Blechschirm, unten offen und hell
            schirm = k.mal(k.mal(k.spanne(ly, -.05, -.045), k.spanne(ly, .07, .065)), k.spanne(k.math('SUBTRACT', al, k.spanne(ly, -.05, .07, .15, .035)), 0, .004, 1, 0))
            c = k.mix(schirm, c, (.030, .085, .060)); c = k.mix(k.mal(k.spanne(k.math('ABSOLUTE', k.plus(ly, .058)), .010, .013, 1, 0), k.spanne(al, .13, .135, 1, 0)), c, (1., .88, .62))
    k.fertig(c, .10, None, glas=.35)


def tuch(name, farbe, streifen=None, tint=None):
    """Markisentuch, 2,84 x 0,30 m: läuft im Bild quer; auf Wunsch Streifen von 16 cm in der zweiten Farbe"""
    k = muster(name, 2.84, .30, .8, tint); grau = lambda v: k.vek(v, v, v)
    c = k.mix(0., farbe, farbe)
    if streifen:
        c = k.mix(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .3155)), .5)), .247, .253), farbe, streifen)
    c = k.farbmal(c, grau(k.spanne(k.rauschen(3, 3, sx=1, sy=.3, versatz=4.), .25, .75, .88, 1.04)))
    k.fertig(c, .9, None)

def RE(b, x0, y0, x1, y1, z, mat):
    """Rechteck in der Ebene z, schaut nach vorn"""
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)


def marke(b, y0, y1, mat='stein'):
    """Winziges Stück in der Mauer, von außen unsichtbar: damit reicht der Kasten des Teils genau über das ganze Geschoss (so dehnt die Seite ein rahmen-Teil richtig)"""
    RE(b, -.02, y0, .02, y1, -.015, mat)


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


SCHWUNG = [(0, 0), (.27, .07), (.47, .27), (.49, .52), (.37, .72), (.19, .74), (.08, .60), (.14, .46), (.26, .50)]     # halbes Herz mit eingerolltem Ende, Breite und Höhe auf 1 bezogen


def schnoerkel(b, x, y, w, h, z, s, d=.030, mat='eisen'):
    """Flaches Eisenband in Herzform (gusseiserne Pariser Geländer): s = -1 linke, 1 rechte Hälfte; h negativ: hängt nach unten. Eine Fläche, schaut nach vorn"""
    P = [np.array((x + s * u * w, y + v * h)) for u, v in SCHWUNG]; n = len(P); o, t = b._insel(), 0.; R_ = []
    for i in range(n):
        r = P[min(n - 1, i + 1)] - P[max(0, i - 1)]; r = r / np.linalg.norm(r); R_.append(np.array((-r[1], r[0])) * d / 2)
    for i in range(n - 1):
        l = float(np.linalg.norm(P[i + 1] - P[i])); q = [P[i] - R_[i], P[i + 1] - R_[i + 1], P[i + 1] + R_[i + 1], P[i] + R_[i]]; u = [(o, t), (o, t + l), (o + d, t + l), (o + d, t)]
        (ax, ay), (bx, by), (cx, cy) = q[0], q[1], q[2]
        if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) < 0:      # gegen den Uhrzeigersinn: sonst schaut das Band ins Haus
            q, u = q[::-1], u[::-1]
        b.viereck(*[(float(px), float(py), z) for px, py in q], mat, u); t += l


def ziergitter(b, x0, x1, y0, y1, z, felder, stab=2, breit=.40, hinten=False, fries=False, d=.028):
    """Geländer aus Gusseisen: je Feld zwei Herzen Spitze an Spitze mit einer Raute dazwischen, daneben glatte Stäbe; darüber auf Wunsch ein Fries. Läuft nahtlos weiter"""
    yo = y1 - (.15 if fries else .035); cell = (x1 - x0) / felder; rest = cell - breit; m = y0 + .03 + (yo - y0 - .03) * .54
    for i in range(felder):
        c = x0 + (i + .5) * cell
        for s in (-1, 1):
            schnoerkel(b, c, y0 + .03, breit, (m - y0 - .03) * 1.16, z + .012, s); schnoerkel(b, c, yo, breit, -(yo - m) * 1.16, z + .012, s)
        raute(b, c, m, .042, z + .020, hoch=1.35)
        for k in range(stab):
            x = c + breit / 2 + rest * (k + .5) / stab; vstab(b, (x if x < x1 else x - (x1 - x0), y0 + .025), (x if x < x1 else x - (x1 - x0), yo), d, z)
    b.quader(x0, y1 - .035, z - .022, x1, y1, z + .032, 'eisen', ohne='lr' if hinten else 'lrh')
    b.quader(x0, y0, z - .012, x1, y0 + .028, z + .018, 'eisen', ohne='lrhu')
    if fries:
        b.quader(x0, yo, z - .010, x1, yo + .024, z + .016, 'eisen', ohne='lrhu')
        k = max(1, round((x1 - x0) / .145))
        for i in range(k):
            raute(b, x0 + (x1 - x0) * (i + .5) / k, (yo + .024 + y1 - .035) / 2, .036, z + .004, hoch=1.)


def FE(b, x0, y0, x1, y1, z, mat, s=0., t=0., w=None, h=None, spiegel=False):
    """Rechteck, das sein Bild vom Musterblatt bekommt: (s, t) = linke untere Ecke auf dem Feld, w x h = Ausschnitt in Metern (Vorgabe: Größe des Rechtecks)"""
    w, h = w or x1 - x0, h or y1 - y0
    u = [(s, t), (s + w, t), (s + w, t + h), (s, t + h)]
    if spiegel:
        u = [u[1], u[0], u[3], u[2]]
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat, u)


def bank(b, x, y, aus=.075, h=.10, ueber=.13, mat='stein'):
    """Fensterbank: Platte von der Scheibe bis vor die Wand, oben leicht geneigt. Die Platte schließt auch die Unterseite der Laibung: sonst sieht man zwischen Bank und Scheibe durchs Haus"""
    b.viereck((-x, y, 0), (x, y, 0), (x, y, -.24), (-x, y, -.24), mat)
    b.profil([(0, y - h), (aus - .02, y - h), (aus, y - h + .02), (aus, y - .012), (0, y)], -x - ueber, x + ueber, mat, enden=True)


def markise(b, x0, x1, y0, z0, y1, z1, volant=.24, d=.022):
    """Ausgefahrene Markise als dünner Körper: Tuch von oben und unten, geschlossene Seitenkanten, vorn der Volant mit Rückseite; dazu Ausfallrohr und zwei Gelenkarme.
    Zwei Flächen auf denselben vier Punkten fallen beim Verschweißen weg, darum liegt die Unterseite 22 mm tiefer"""
    B = x1 - x0; T = .24                                  # Feld des Tuchs: 2,84 m quer, bis .24 die Schräge, darüber der Volant
    u = [(0, T), (B, T), (B, 0), (0, 0)]
    b.viereck((x0, y1, z1), (x1, y1, z1), (x1, y0, z0), (x0, y0, z0), 'p_tuch', u)
    b.viereck((x1, y1 - d, z1 - d), (x0, y1 - d, z1 - d), (x0, y0 - d, z0 - d), (x1, y0 - d, z0 - d), 'p_tuch', [u[1], u[0], u[3], u[2]])
    v = [(0, .24), (B, .24), (B, .30), (0, .30)]
    b.viereck((x0, y1 - volant, z1), (x1, y1 - volant, z1), (x1, y1, z1), (x0, y1, z1), 'p_tuch', v)
    b.viereck((x1, y1 - volant, z1 - d), (x0, y1 - volant, z1 - d), (x0, y1 - d, z1 - d), (x1, y1 - d, z1 - d), 'p_tuch', [v[1], v[0], v[3], v[2]])
    b.viereck((x0, y1 - volant, z1 - d), (x1, y1 - volant, z1 - d), (x1, y1 - volant, z1), (x0, y1 - volant, z1), 'p_tuch', [(0, .24), (B, .24), (B, .245), (0, .245)])
    for x, s in ((x0, -1), (x1, 1)):                      # Seitenkanten von Tuch und Volant
        q = [(x, y0 - d, z0 - d), (x, y1 - d, z1 - d), (x, y1, z1), (x, y0, z0)]; w = [(.0, 0), (.0, T), (.03, T), (.03, 0)]
        b.viereck(*(q if s < 0 else q[::-1]), 'p_tuch', w if s < 0 else w[::-1])
        q = [(x, y1 - volant, z1 - d), (x, y1 - volant, z1), (x, y1, z1), (x, y1 - d, z1 - d)]; w = [(0, .24), (.03, .24), (.03, .30), (0, .30)]
        b.viereck(*(q if s < 0 else q[::-1]), 'p_tuch', w if s < 0 else w[::-1])
    stange(b, (x0 + .02, y1 - d - .012, z1 - d - .012), (x1 - .02, y1 - d - .012, z1 - d - .012), .035, 'gestaenge', 4)
    for s, x in ((1, x0 + .14), (-1, x1 - .14)):          # Gelenkarm: Oberarm von der Wand schräg zur Mitte, Unterarm wieder nach außen
        m = (x + s * .55, (y0 * .45 + y1 * .55) - .07, z0 + (z1 - z0) * .5)
        stange(b, (x, y0 - .10, z0 - .02), m, .034, 'gestaenge', 4); stange(b, m, (x + s * .06, y1 - .05, z1 - .05), .028, 'gestaenge', 4)


def kasten(b, x0, x1, y0, y1, s0=0., z0=-.11, t=.42, spiegel=False, mat='p_ware'):
    """Schaufenster als Kasten hinter der Scheibe: hinten die Ware, dazu Boden, Wangen und Decke. Er schließt die Front nach allen Seiten"""
    z1 = z0 - t
    FE(b, x0, y0, x1, y1, z1, mat, s0, 0. if mat == 'p_ware' else y0 - .10, spiegel=spiegel)
    b.viereck((x0, y0 + .004, z0), (x1, y0 + .004, z0), (x1, y0 + .004, z1), (x0, y0 + .004, z1), 'dekor')
    xl, xr = x0 - .004, x1 + .004      # eine Spur hinter den Pfosten: zwei Flächen in derselben Ebene flimmern
    b.viereck((xl, y0, z0), (xl, y0, z1), (xl, y1, z1), (xl, y1, z0), 'innen')
    b.viereck((xr, y0, z1), (xr, y0, z0), (xr, y1, z0), (xr, y1, z1), 'innen')
    b.viereck((x0, y1 - .004, z1), (x1, y1 - .004, z1), (x1, y1 - .004, z0), (x0, y1 - .004, z0), 'innen')


def holzfront(b, X, yg, yf, yk, pil=.23, vor=.06, hf=.10, kr=.17):
    """Ladenfront aus Holz: zwei Pilaster auf Sockeln, Schriftfries, Kranzgesims. Die Unterseite des Frieses reicht bis hinter die Scheibe (z -.16): kein Schlitz, durch den man in den Himmel sieht"""
    for s in (-1, 1):
        xa, xb = sorted((s * X, s * (X + pil)))
        b.quader(xa, .34, -.16, xb, yg, vor, 'lack', ohne='huo')
        b.quader(xa, 0, -.16, xb, .34, vor + .022, 'lack', ohne='hu')
        b.quader(xa + .045, .46, vor, xb - .045, yg - .16, vor + .012, 'lack', ohne='h')      # aufgesetztes Feld
        b.quader(xa - .012, yg - .10, vor, xb + .012, yg, vor + .03, 'lack', ohne='h')          # Kapitell
    b.quader(-X - pil - .02, yg, -.16, X + pil + .02, yf, hf, 'lack', ohne='h'); RE(b, -X, yg - (.58 if yg > 3 else .34), X, yg + .02, -.155, 'dunkel')      # dahinter zu: kein Schlitz zwischen Oberlicht und Fries
    b.profil([(0, yf - .001), (hf, yf - .001), (hf + .012, yf + .03), (kr, yk - .05), (kr, yk - .015), (0, yk)], -X - pil - .05, X + pil + .05, 'lack', enden=True)


def ladentuer(b, x0, x1, yt, z=-.12, s0=0.):
    """Ladentür: Stufe, unten Holzfeld, oben Glas mit Blick in den Raum, Griffstange aus Messing"""
    b.quader(x0, 0, z - .03, x1, .10, .04, 'fuss', ohne='hlru')
    for xa, xb in ((x0, x0 + .075), (x1 - .075, x1)):
        b.quader(xa, .10, z, xb, yt, z + .045, 'lack', ohne='hou')
    b.quader(x0 + .075, .10, z, x1 - .075, .50, z + .038, 'lack', ohne='hlru'); b.quader(x0 + .15, .18, z + .038, x1 - .15, .42, z + .052, 'lack', ohne='h')
    b.quader(x0 + .075, yt - .085, z, x1 - .075, yt, z + .045, 'lack', ohne='hlro')
    FE(b, x0 + .075, .50, x1 - .075, yt - .085, z + .004, 'p_raum', s0, .40)
    stange(b, (x0 + .115, .95, z + .085), (x0 + .115, 1.45, z + .085), .022, 'messing', 5)


def topf(b, x, z, y0, h, mat, r=.105, n=10):
    """Kamintopf aus Ton: konisch, oben ein Wulst und eine offene, rußige Mündung"""
    b.dreh([(r, 0), (r * .80, h - .055), (r, h - .04), (r * .97, h)], x, z, n, mat, y0=y0)
    b.flaeche([(x + r * .96 * math.sin(2 * math.pi * i / n), y0 + h - .010, z + r * .96 * math.cos(2 * math.pi * i / n)) for i in range(n)], 'dunkel')


def kaminwand(b, br, y0, y1, zl, toepfe, rohr=0, mat='kamin'):
    """Kaminwand quer zur Straße (x schmal, z lang) mit Kranz und einer dichten Reihe ungleicher Tontöpfe"""
    b.quader(-br / 2, y0, -zl / 2, br / 2, y1, zl / 2, mat, ohne='uo')
    b.quader(-br / 2 - .045, y1, -zl / 2 - .045, br / 2 + .045, y1 + .10, zl / 2 + .045, 'kamin', ohne='')
    b.quader(-br / 2 - .02, y1 - .30, -zl / 2 - .02, br / 2 + .02, y1 - .24, zl / 2 + .02, mat, ohne='')
    arten, t = [(.42, 'ton'), (.34, 'ton_h'), (.50, 'ton'), (.34, 'ton_d'), (.42, 'ton'), (.58, 'ton_h'), (.38, 'ton_d'), (.46, 'ton')], (zl - .34) / max(1, toepfe - 1)
    for i in range(toepfe):
        h, m = arten[(i * 3 + toepfe) % 8]
        topf(b, 0, -zl / 2 + .17 + i * t, y1 + .10, h, m)
    if rohr:
        b.dreh([(.06, y0), (.06, y1 + .62)], br / 2 + .10, -zl / 2 + .5, 8, 'zink'); b.dreh([(.14, 0), (.03, .10), (0, .12)], br / 2 + .10, -zl / 2 + .5, 8, 'zink', y0=y1 + .62)


def blechdach(b, linie, z0, z1, d=.035, mat='zink', kante=None, unter=True):
    """Dach einer Gaube: Blech der Stärke d über der Linie [(x, y), ...] von links nach rechts, von z0 (hinten) bis z1 (vorn). Es liegt auf der Linie auf, vorn und seitlich eine sichtbare Kante (auf Wunsch aus einem anderen Material)"""
    n, kante = len(linie), kante or mat
    nor = []
    for i in range(n):
        p, q = linie[max(0, i - 1)], linie[min(n - 1, i + 1)]
        l = math.hypot(q[0] - p[0], q[1] - p[1]); nor.append((-(q[1] - p[1]) / l, (q[0] - p[0]) / l))
    ob = [(x + a_ * d, y + b_ * d) for (x, y), (a_, b_) in zip(linie, nor)]
    o, t = b._insel(), 0.
    for i in range(n - 1):
        (xa, ya), (xb, yb), (ua, va), (ub, vb) = ob[i], ob[i + 1], linie[i], linie[i + 1]
        l = math.hypot(xb - xa, yb - ya); L = z1 - z0
        b.viereck((xa, ya, z1), (xb, yb, z1), (xb, yb, z0), (xa, ya, z0), mat, [(o, t), (o, t + l), (o + L, t + l), (o + L, t)]); t += l
        b.viereck((ua, va, z1), (ub, vb, z1), (xb, yb, z1), (xa, ya, z1), kante)
        if unter:
            b.viereck((ub, vb, z1), (ua, va, z1), (ua, va, z0), (ub, vb, z0), kante)
    for i, s in ((0, -1), (n - 1, 1)):
        (xa, ya), (ua, va) = ob[i], linie[i]
        q = [(ua, va, z0), (ua, va, z1), (xa, ya, z1), (xa, ya, z0)]
        b.flaeche(q if s < 0 else q[::-1], kante)


def wangen(b, x, y0, y1, z0, z1, mat='zink'):
    """Zwei senkrechte Seitenwände bei -x und x, von z0 (hinten) bis z1 (vorn)"""
    for s in (-1, 1):
        q = [(s * x, y0, z0), (s * x, y0, z1), (s * x, y1, z1), (s * x, y1, z0)]
        b.flaeche(q if s < 0 else q[::-1], mat)


def seitengitter(b, x, y0, y1, z0, z1, n, d=.026):
    """Stirnseite eines Balkongitters: Stäbe und zwei Holme in der Ebene x, von z0 bis z1"""
    for i in range(n):
        z = z0 + (z1 - z0) * (i + .5) / n
        stange(b, (x, y0 + .02, z), (x, y1 - .03, z), d, 'eisen', 4)
    b.quader(x - .027, y1 - .035, z0, x + .027, y1, z1, 'eisen', ohne=''); b.quader(x - .014, y0, z0, x + .014, y0 + .028, z1, 'eisen', ohne='u')


def deckel(b, x, y, z, r, n, mat):
    """Runde Platte als eine einzige Fläche: ein Fächer aus Dreiecken zeigte im Bild lauter Speichen"""
    b.flaeche([(x + r * math.sin(2 * math.pi * i / n), y, z + r * math.cos(2 * math.pi * i / n)) for i in range(n)], mat)


def stuhl(b, x, z, dreh):
    """Kaffeehausstuhl aus Rattan mit geflochtenem Sitz und runder Lehne, schaut nach +z, um dreh gedreht"""
    i0 = len(b.v); b.dreh([(.17, 0), (.205, .012), (.205, .035)], 0, 0, 10, 'geflecht', y0=.43); deckel(b, 0, .465, 0, .205, 10, 'geflecht')
    for s in (-1, 1):
        stange(b, (s * .15, -.10, .15), (s * .15, .44, .13), .026, 'rattan', 4); stange(b, (s * .17, -.10, -.19), (s * .19, .84, -.21), .026, 'rattan', 4)
    P = [(.20 * math.sin(t), -.10 - .14 * math.cos(t)) for t in np.linspace(-1.35, 1.35, 6)]
    for (xa, za), (xb, zb) in zip(P, P[1:]):      # Lehne: vorn und hinten Geflecht, oben Bügel
        b.viereck((xa, .54, za), (xb, .54, zb), (xb, .86, zb), (xa, .86, za), 'geflecht'); b.viereck((xb, .54, zb - .014), (xa, .54, za - .014), (xa, .86, za - .014), (xb, .86, zb - .014), 'geflecht')
        stange(b, (xa, .87, za - .007), (xb, .87, zb - .007), .028, 'rattan', 4)
    c_, s_ = math.cos(dreh), math.sin(dreh); b.v[i0:] = [(x + px * c_ + pz * s_, py, z - px * s_ + pz * c_) for px, py, pz in b.v[i0:]]


def tisch(b, x, z):
    """Runder Bistrotisch: Marmorplatte mit Messingrand auf einem Fuß aus Gusseisen"""
    b.dreh([(.0, 0), (.29, .001), (.30, .008), (.30, .026)], x, z, 14, 'messing', y0=.70); deckel(b, x, .726, z, .30, 14, 'marmor')
    b.dreh([(.21, -.10), (.21, .02), (.06, .05), (.026, .12), (.026, .69), (.10, .70)], x, z, 8, 'guss')


def terrasse(name, an, x0):
    """Zwei Tische und drei Stühle unter der Markise, die Stühle mit dem Rücken zum Fenster und dem Blick zur Straße"""
    b = K.teil(name, 'anbau', platz='mitte', hoehe=0, anteil=.8, an=an, geschosse='eg')
    for x, z, d in ((x0, .56, .12), (x0 + .60, .52, -.08), (x0 + 1.19, .57, -.2)):
        stuhl(b, x, z, d)
    tisch(b, x0 + .31, 1.06); tisch(b, x0 + .92, 1.03)


ERSATZ = {}       # Teil -> {Platzhalter: Feld des Musterblatts}
KOPIEN = []       # (neuer Name, Vorlage, {Platzhalter: Feld}, abweichende Angaben): dieselbe Form noch einmal mit anderen Bildern
NISCHE = [(-.80, -.4), (.80, -.4), (.80, 3.2), (-.80, 3.2)]     # Öffnung hinter Stücken, die in der Fensternische hängen (nur fürs Backen)


def nummern(tuer, y, z, liste):
    """Hausnummern für eine Tür: je Nummer ein Schild, das im Rahmen der Tür sitzt und mit ihr gedehnt wird; je Tür erscheint eins"""
    for i, n in enumerate(liste):
        b = K.teil('anbau_nr_%s_%s' % (tuer[3:], n), 'anbau', platz='mitte', dehnen=1, einmal=1, an=[tuer], geschosse='eg', anteil=round(1 / (len(liste) - i), 3), loch=[(-.3, y - .3), (.3, y - .3), (.3, y + .4), (-.3, y + .4)])
        FE(b, -.085, y, .085, y + .115, z, 'p_nummer'); ERSATZ[b.name] = {'p_nummer': 'nr_' + n}


FREI = [(-2.6, -2.2), (2.6, -2.2), (2.6, 4.2), (-2.6, 4.2)]     # übergroßes loch nur fürs Backen: keine Rückwand vor Wangen und Nischen


def laden(b, x0, x1, y0, y1, z0=.03, d=.034):
    """Ein Flügel eines Lamellenladens, flach vor der Wand: vorn das ganze Blatt vom Musterblatt, dazu die vier Kanten"""
    FE(b, x0, y0, x1, y1, z0 + d, 'p_laden', 0, 0, .47, 2.04)
    o, t = z0, z0 + d
    for q in ([(x0, y0, o), (x0, y0, t), (x0, y1, t), (x0, y1, o)], [(x1, y0, t), (x1, y0, o), (x1, y1, o), (x1, y1, t)], [(x0, y1, t), (x1, y1, t), (x1, y1, o), (x0, y1, o)], [(x0, y0, o), (x1, y0, o), (x1, y0, t), (x0, y0, t)]):
        b.viereck(*q, 'p_laden', [(.005, .02), (.04, .02), (.04, 1.9), (.005, 1.9)])


def eisentuer(b, TX, TY):
    """Zweiflüglige Haustür um 1900: Holzrahmen, Glas hinter Schmiedeeisen, Griffstange aus Messing"""
    RE(b, -TX, .08, TX, TY + .02, -.224, 'dunkel')
    for s in (-1, 1):
        xa, xb = sorted((s * .02, s * TX))
        b.quader(xa, .10, -.22, xb, .52, -.17, 'lack', ohne='hlru'); b.quader(xa + .10, .18, -.17, xb - .10, .44, -.155, 'lack', ohne='h')
        for ya, yb, x in ((.52, TY - .10, xa), (.52, TY - .10, xb - .08)):
            b.quader(x, ya, -.22, x + .08, yb, -.17, 'lack', ohne='hou')
        b.quader(xa, TY - .10, -.22, xb, TY, -.17, 'lack', ohne='hlro'); RE(b, xa + .08, .52, xb - .08, TY - .10, -.212, 'glas')
        for i in range(4):
            x = xa + .08 + (xb - xa - .16) * (i + .5) / 4; vstab(b, (x, .54), (x, TY - .12), .020, -.195)
        for y in (.92, 1.50, 2.08, 2.50):
            raute(b, (xa + xb) / 2, y, .11, -.184, hoch=1.25)
        b.quader(xa + .08, 1.76, -.196, xb - .08, 1.79, -.178, 'eisen', ohne='hlr')
    stange(b, (.13, 1.02, -.13), (.13, 1.42, -.13), .024, 'messing', 6)


# ---------- Mansarde: Gauben stehen aufrecht auf der Wandkrone vor der steilen Dachfläche, die je Meter Höhe um 32 cm zurückweicht ----------
WD, HD, SD = 1.04, 1.50, .50
LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
JX, TZ = WD / 2 + .18, -1.0


def steinfront(b, hoch, mat='stein'):
    """Pfosten, Brüstung und Sturz einer Gaube"""
    for s in (-1, 1):
        b.quader(min(s * WD / 2, s * JX), -SD, -.30, max(s * WD / 2, s * JX), HD, .03, mat, ohne='hou')
    b.quader(-WD / 2, -SD, -.25, WD / 2, 0, 0, mat, ohne='hlru'); b.quader(-WD / 2, -.05, -.05, WD / 2, .003, .05, mat, ohne='hlr')
    b.quader(-JX - .04, HD, -.30, JX + .04, hoch, .05, mat, ohne='ho'); wangen(b, JX, -SD, hoch, TZ, -.30)


def lukarne(b):
    """Steingaube mit Dreiecksgiebel, darauf das Blech"""
    steinfront(b, HD + .16)
    GA, YA, YB = JX + .11, HD + .16, HD + .54
    b.flaeche([(-GA, YA, .05), (GA, YA, .05), (0, YB, .05)], 'stein')
    for s in (-1, 1):   # Giebelgesims: Stirn vor dem Feld, Untersicht
        for q in ([(s * GA, YA, .11), (0, YB - .075, .11), (0, YB, .11), (s * GA, YA + .035, .11)], [(s * GA, YA, .05), (0, YB - .075, .05), (0, YB - .075, .11), (s * GA, YA, .11)]):
            b.flaeche(q if s < 0 else q[::-1], 'stein')
    blechdach(b, [(-GA - .02, YA + .03), (0, YB), (GA + .02, YA + .03)], TZ, .135, mat='zink_d', kante='zink'); b.fenster(LD, .12, 'weiss', 'glas', nx=2, ny=2)


def lukarne_b(b):
    """Gaube mit flachem Bogen, ganz in Zink gekleidet, darin ein weißes Fenster"""
    steinfront(b, HD + .10, 'zink')
    BG = [((JX + .10) * math.sin(t) / math.sin(.95), HD + .10 + .34 * (math.cos(t) - math.cos(.95)) / (1 - math.cos(.95))) for t in np.linspace(-.95, .95, 9)]
    b.flaeche([(BG[0][0], HD + .10, .055), (BG[-1][0], HD + .10, .055)] + [(x, y, .055) for x, y in BG[::-1][1:-1]], 'zink')
    b.profil([(.05, HD + .04), (.085, HD + .06), (.085, HD + .10), (.05, HD + .115)], -JX - .06, JX + .06, 'zink', enden=True)
    blechdach(b, BG, TZ, .13, mat='zink_d', kante='zink'); b.fenster(LD, .10, 'weiss', 'glas', nx=2, ny=2, rb=.07)


if SATZ == 'a':
    # ---------- Musterblatt Haussmann ----------
    for n_, art in (('w_buecher', 'buecher'), ('w_blumen', 'blumen'), ('w_flaschen', 'flaschen'), ('w_porzellan', 'porzellan'), ('w_brot', 'brot'), ('w_dosen', 'dosen'), ('w_kaese', 'kaese'), ('w_torten', 'torten'), ('w_vorhang', 'vorhang'), ('w_pflanzen', 'pflanzen')):
        auslage(n_, art)
    for n_, l_, t_ in (('r_kugel', 'kugel', 'regal'), ('r_schirm', 'schirm', 'wand'), ('r_roehre', 'roehre', 'bar')):
        raum(n_, l_, t_)
    raum('g_kugel', 'kugel', 'bar', w=1.46); raum('g_schirm', 'schirm', 'bar', w=1.46)
    GOLD, CREMEW = (.80, .60, .22), (.82, .78, .66)
    for n_, wort, grund, schrift, r_ in (('s_librairie', 'LIBRAIRIE', (.022, .022, .024), GOLD, 1), ('s_fleuriste', 'FLEURISTE', (.70, .66, .54), (.03, .10, .05), 1), ('s_caviste', 'CAVISTE', (.15, .014, .024), CREMEW, 0),
                                         ('s_antiquites', 'ANTIQUITÉS', (.05, .10, .075), GOLD, 1), ('s_boulangerie', 'BOULANGERIE', (.05, .10, .075), GOLD, 1), ('s_pharmacie', 'PHARMACIE', (.74, .76, .73), (.02, .27, .09), 0),
                                         ('s_fromagerie', 'FROMAGERIE', (.022, .05, .12), CREMEW, 1), ('s_patisserie', 'PÂTISSERIE', (.62, .44, .41), (.13, .035, .04), 1)):
        schild(n_, wort, 2.24, .28, grund, schrift, rand=bool(r_))
    ROT, NACHT, FLASCHE = (.34, .022, .020), (.018, .034, .085), (.018, .085, .045)
    for n_, wort, grund in (('s_brasserie', 'BRASSERIE', ROT), ('s_cafe', 'CAFÉ', FLASCHE), ('s_restaurant', 'RESTAURANT', NACHT), ('s_bistrot', 'BISTROT', (.20, .016, .030))):
        schild(n_, wort, 2.24, .26, grund, CREMEW, glanz=.9)
    tuch('t_akzent', (.80, .80, .80), tint='akzent'); tuch('t_rot', ROT); tuch('t_flasche', FLASCHE); tuch('t_nacht', NACHT); tuch('t_creme', (.66, .59, .44)); tuch('t_streif', (.70, .66, .55), (.05, .16, .08)); tuch('t_wein', (.20, .016, .030))
    for w_ in NUMMERN:
        emaille('nr_' + w_, w_, .17, .115)

    # ---------- Läden, 2,9 m breit; darüber das Zwischengeschoss ----------
    E0, E1 = 4.20, 5.45     # Fenster des Zwischengeschosses
    LX = 1.20               # halbe Breite der Ladenöffnung
    LL = [(-LX, .03), (LX, .03), (LX, E1), (-LX, E1)]
    GE = [(.12, 0), (.12, .03), (0, .03), (0, -.20)]
    CH = [(.16, 0), (.16, .04), (.035, .04), (0, .015), (0, -.20)]                # Gewände mit Fase: 16 cm breit, läuft 20 cm in die Laibung
    CHS = [(.14, 0), (.14, .026), (0, .026), (0, -.20)]                          # glattes Gewände

    def eg(name, art, gewicht, loch=LL, **meta):
        return K.teil(name, 'eg', art=art, loch=loch, rahmen=1, breite=BF, gewicht=gewicht, boden=1, **meta)

    def entresol(b, x=LX, n=13, y0=3.86, nx=3):
        """Zwischengeschoss über dem Laden: Sturzbalken aus Stein, breites niedriges Fenster mit Gewände und niedrigem Gitter"""
        b.quader(-x, y0, -.22, x, E0, 0, 'stein', ohne='hlru')
        b.profil([(0, E0 - .07), (.06, E0 - .07), (.075, E0 - .05), (.075, E0), (0, E0 + .012)], -x - .10, x + .10, 'stein', enden=True)
        L = [(-x, E0), (x, E0), (x, E1), (-x, E1)]
        b.zug(GE, offen(L), 'stein', zu=False)
        b.fenster(L, .16, 'weiss', 'glas', nx=nx, ny=1)
        gelaender(b, -x, x, E0 + .02, E0 + .50, -.045, n, zier=False)
        agrafe(b, E1 - .03, E1 + .28, .18, .26, .09)
        marke(b, HE - .02, HE)

    X = 1.10; YG, YF, YK = 3.20, 3.70, 3.88     # Unterkante Fries, Oberkante Fries, Oberkante Gesims

    def oberlicht(b, x0, x1, y0=2.62, y1=YG, n=4):
        """Kämpfer und Oberlicht über Tür und Schaufenster"""
        b.quader(x0, y0, -.13, x1, y0 + .07, -.035, 'lack', ohne='hlr')
        RE(b, x0, y0 + .07, x1, y1, -.105, 'glas')
        for i in range(1, n):
            x = x0 + (x1 - x0) * i / n; b.quader(x - .018, y0 + .07, -.105, x + .018, y1, -.06, 'lack', ohne='hou')

    # a: Schaufenster links, Tür rechts, ausgefahrene Markise
    b = eg('eg_laden_a', 'laden', 1)
    holzfront(b, X, YG, YF, YK, .25)
    b.quader(-X, 0, -.14, .28, .55, .025, 'lack', ohne='hlu'); b.quader(-X + .10, .12, .025, .18, .43, .040, 'lack', ohne='h')
    kasten(b, -X, .28, .55, 2.62)
    b.quader(-.43, .55, -.13, -.385, 2.62, -.06, 'lack', ohne='hou'); b.quader(.28, 0, -.15, .345, 2.62, -.03, 'lack', ohne='hou')
    ladentuer(b, .345, X, 2.62); oberlicht(b, -X, X)
    FE(b, -1.12, 3.31, 1.12, 3.59, .103, 'p_schild')
    markise(b, -1.42, 1.42, 3.23, .12, 2.60, 1.35, volant=.22)
    entresol(b)

    # b: Lokal: zwei Türflügel links, daneben offene Scheiben mit Blick in den tiefen Gastraum; das Wort steht nur auf dem Volant der weiten Markise
    b = eg('eg_laden_b', 'laden', 1)
    holzfront(b, X, 3.34, YF, YK, .25)
    ladentuer(b, -X, -.34, 2.62, s0=0.)
    b.quader(-.34, 0, -.15, -.275, 2.62, -.03, 'lack', ohne='hou'); b.quader(-.275, 0, -.14, X, .34, .025, 'lack', ohne='hlu'); b.quader(-.18, .08, .025, X - .09, .26, .038, 'lack', ohne='h')
    kasten(b, -.275, X, .34, 2.62, t=.85, mat='p_gast')
    for x in (.18, .64):
        b.quader(x - .022, .34, -.13, x + .022, 2.62, -.06, 'lack', ohne='hou')
    oberlicht(b, -X, X, y1=3.34, n=5)
    b.quader(-X + .1, 3.44, .10, X - .1, 3.60, .112, 'lack', ohne='h')
    markise(b, -1.42, 1.42, 3.42, .12, 2.72, 1.95, volant=.29)
    FE(b, -1.12, 2.445, 1.12, 2.705, 1.954, 'p_schild')
    entresol(b)

    # c: Mitteltür zwischen zwei Schaufenstern, Markise eingerollt
    b = eg('eg_laden_c', 'laden', 1)
    holzfront(b, X, YG, YF, YK, .25)
    for s in (-1, 1):
        xa, xb = sorted((s * .40, s * X))
        b.quader(xa, 0, -.14, xb, .55, .025, 'lack', ohne='hu' + ('l' if s < 0 else 'r')); b.quader(xa + .09, .12, .025, xb - .09, .43, .040, 'lack', ohne='h')
        kasten(b, xa + (0 if s < 0 else .03), xb - (.03 if s < 0 else 0), .55, 2.62, s0=0. if s < 0 else .76)
        b.quader(s * .40 - .035, 0, -.15, s * .40 + .035, 2.62, -.03, 'lack', ohne='hou')
    ladentuer(b, -.365, .365, 2.62); oberlicht(b, -X, X, y1=3.10, n=5); b.quader(-X, 3.10, -.13, X, YG, -.02, 'lack', ohne='hlro')
    FE(b, -1.12, 3.31, 1.12, 3.59, .103, 'p_schild')
    o_ = b._insel(); r_ = [(3.13 + .085 * math.sin(t), .10 + .085 * math.cos(t)) for t in np.linspace(-math.pi * .5, math.pi * .5, 5)][::-1]   # aufgerolltes Tuch auf seiner Welle
    for (ya, za), (yb, zb) in zip(r_, r_[1:]):
        b.viereck((-1.36, yb, zb), (1.36, yb, zb), (1.36, ya, za), (-1.36, ya, za), 'p_tuch', [(0, .02), (2.72, .02), (2.72, .06), (0, .06)])
    entresol(b)

    # n: neutrales Feld ohne Namen: zwei Scheiben, gleiche Markise wie a. Steht neben einem Laden mit Namen und gehört zu ihm
    b = eg('eg_laden_n', 'laden', 1, neutral=1)
    holzfront(b, X, YG, YF, YK, .25)
    b.quader(-X, 0, -.14, X, .55, .025, 'lack', ohne='hlru')
    for s in (-1, 1):
        xa, xb = sorted((s * .03, s * X)); b.quader(xa + .09, .12, .025, xb - .09, .43, .040, 'lack', ohne='h'); kasten(b, xa, xb, .55, 2.62, s0=.2 if s < 0 else .05, spiegel=s > 0)
    b.quader(-.03, .55, -.15, .03, 2.62, -.04, 'lack', ohne='hou'); oberlicht(b, -X, X)
    b.quader(-X + .1, 3.32, .10, X - .1, 3.58, .112, 'lack', ohne='h')
    markise(b, -1.42, 1.42, 3.23, .12, 2.60, 1.35, volant=.22)
    entresol(b)

    # ---------- Tore, Türen und Fenster im Erdgeschoss ----------
    TORF = [(s * 1.03 if s < 0 else .12, y0, -.12 if s < 0 else 1.03, y1) for s in (-1, 1) for y0, y1 in ((.28, 1.12), (1.30, 2.42), (2.60, 3.46))]
    tuerlack('tor', TORF)
    TW, TK = 1.15, 3.70     # Hoftor: hoher Rundbogen durch Erdgeschoss und Zwischengeschoss, zwei lackierte Flügel, verglastes Bogenfeld mit Eisenfächer, Prellsteine
    LT = bogen('rund', -TW, TW, .03, TK, n=18)
    b = eg('eg_tor', 'tuer', 1, loch=LT)
    b.zug([(.27, 0), (.27, .05), (.21, .09), (.04, .09), (0, .05), (0, -.30)], offen(LT), 'stein', zu=False)
    o_ = b._insel()   # beide Flügel auf demselben Fleck im Atlas, der rechte gespiegelt
    b.viereck((-TW, .03, -.26), (0, .03, -.26), (0, TK, -.26), (-TW, TK, -.26), 'tor', [(o_, 0), (o_ + TW, 0), (o_ + TW, TK - .03), (o_, TK - .03)])
    b.viereck((0, .03, -.26), (TW, .03, -.26), (TW, TK, -.26), (0, TK, -.26), 'tor', [(o_ + TW, 0), (o_, 0), (o_, TK - .03), (o_ + TW, TK - .03)])
    b.quader(-TW, TK - .06, -.27, TW, TK + .14, -.17, 'lack', ohne='hlr')
    b.quader(-.032, .03, -.26, .032, TK - .06, -.232, 'lack', ohne='hou')
    for s in (-1, 1):
        b.dreh([(.0, 0), (.035, .012), (.035, .03), (0, .045)], s * .12, -.235, 8, 'messing', y0=1.18)
    b.flaeche([(TW * math.cos(t), TK + .14 + (TW - .14) * math.sin(t), -.28) for t in np.linspace(0, math.pi, 19)], 'glas')
    for t in np.linspace(math.pi / 8, math.pi * 7 / 8, 7):
        vstab(b, (.16 * math.cos(t), TK + .14 + .14 * math.sin(t)), (TW * .985 * math.cos(t), TK + .14 + (TW - .16) * math.sin(t)), .03, -.272)
    b.flaeche([(.20 * math.cos(t), TK + .14 + .18 * math.sin(t), -.262) for t in np.linspace(0, math.pi, 8)], 'lack')
    b.quader(-TW, 0, -.30, TW, .03, .02, 'fuss', ohne='hlru')
    for s in (-1, 1):
        b.quader(min(s * (TW - .01), s * (TW + .30)), 0, 0, max(s * (TW - .01), s * (TW + .30)), .64, .11, 'fuss', ohne='hu')
        b.dreh([(.17, 0), (.15, .22), (.10, .38), (.0, .46)], s * (TW - .06), .10, 9, 'fuss')
    agrafe(b, TK + TW - .08, TK + TW + .42, .26, .36, .15)
    RE(b, -.62, TK + TW + .55, .62, TK + TW + .99, .012, 'stein'); b.zug([(.06, 0), (.06, .03), (0, .03), (0, .0)], [(-.62, TK + TW + .55), (.62, TK + TW + .55), (.62, TK + TW + .99), (-.62, TK + TW + .99)], 'stein')
    marke(b, HE - .02, HE)
    nummern('eg_tor', TK - .017, -.166, ['8', '17', '29', '42'])

    def niedergitter(b, x, y0=E0):
        gelaender(b, -x, x, y0 + .02, y0 + .50, -.045, max(5, round(2 * x / .18)), zier=False)

    TX, TY = .82, 3.02      # Haustür um 1890: zwei schmale Flügel aus Glas hinter Schmiedeeisen, Steingewände mit Kartusche, darüber das Fenster des Zwischengeschosses
    LTX = [(-TX, .03), (TX, .03), (TX, E1), (-TX, E1)]
    b = eg('eg_tuer_e', 'tuer', 1, loch=LTX)
    b.zug([(.24, 0), (.24, .05), (.05, .07), (0, .04), (0, -.26)], offen(LTX), 'stein', zu=False)
    b.quader(-TX, 0, -.28, TX, .10, .22, 'fuss', ohne='hu')
    eisentuer(b, TX, TY)
    b.quader(-TX, TY, -.26, TX, TY + .30, -.02, 'stein', ohne='hlr')
    b.profil([(-.02, TY + .30), (.10, TY + .32), (.16, TY + .40), (.16, TY + .45), (-.02, TY + .49)], -TX - .12, TX + .12, 'stein', enden=True)
    b.quader(-TX, TY + .47, -.26, TX, E0, -.04, 'stein', ohne='hlru')
    b.fenster([(-TX, E0), (TX, E0), (TX, E1), (-TX, E1)], .16, 'weiss', 'glas', nx=2, ny=2); niedergitter(b, TX)
    agrafe(b, E1 - .03, E1 + .28, .16, .22, .085); marke(b, HE - .02, HE)
    nummern('eg_tuer_e', TY + .092, -.016, ['3', '12', '24', '36'])

    TB = 1.10               # Tor mit geradem Sturz: Bretterfelder, eingeschnittene Schlupftür, Oberlicht mit Eisenstäben
    LTB = [(-TB, .03), (TB, .03), (TB, 3.86), (-TB, 3.86)]
    tuerlack('tor2', [(s * (TB - .10) if s < 0 else .13, y0, -.13 if s < 0 else TB - .10, y1) for s in (-1, 1) for y0, y1 in ((.22, .95), (1.10, 1.95), (2.10, 2.95))])
    b = eg('eg_tor_b', 'tuer', 1, loch=LTB)
    b.zug([(.22, 0), (.22, .06), (.05, .06), (0, .02), (0, -.28)], offen(LTB), 'stein', zu=False)
    b.quader(-TB, 0, -.30, TB, .03, .02, 'fuss', ohne='hlru')
    RE(b, -TB, .03, TB, 3.08, -.24, 'tor2'); b.quader(-.03, .03, -.24, .03, 3.08, -.21, 'lack', ohne='hou'); b.quader(-TB, 3.08, -.25, TB, 3.26, -.16, 'lack', ohne='hlr')
    RE(b, -TB, 3.26, TB, 3.86, -.25, 'glas')
    for i in range(9):
        vstab(b, (-TB + (i + .5) * 2 * TB / 9, 3.26), (-TB + (i + .5) * 2 * TB / 9, 3.86), .026, -.235)
    for s in (-1, 1):
        b.dreh([(.0, 0), (.035, .012), (.035, .03), (0, .045)], s * .10, -.215, 8, 'messing', y0=1.02)
        b.dreh([(.15, 0), (.13, .20), (.09, .34), (.0, .42)], s * (TB - .04), .10, 9, 'fuss')
        konsole(b, s * (TB + .11), .16, [(0, 4.10), (.22, 4.10), (.22, 4.02), (.13, 3.92), (.09, 3.72), (.06, 3.62), (0, 3.60)])
    b.profil([(0, 4.10), (.24, 4.10), (.24, 4.14), (.30, 4.19), (.30, 4.24), (0, 4.29)], -TB - .24, TB + .24, 'stein', enden=True)
    RE(b, -.80, 4.55, .80, 5.35, .012, 'stein'); b.zug([(.07, 0), (.07, .035), (0, .035), (0, .0)], [(-.80, 4.55), (.80, 4.55), (.80, 5.35), (-.80, 5.35)], 'stein')
    marke(b, HE - .02, HE)
    nummern('eg_tor_b', 3.112, -.156, ['5', '11', '19', '47'])

    WX = .64                # Fensterfeld: Erdgeschossfenster, darüber das des Zwischengeschosses in derselben Nische; mit Eisenstäben oder mit halbhohen Gardinen
    LW = [(-WX, 1.05), (WX, 1.05), (WX, E1), (-WX, E1)]
    fensterglas('gl_tuell', 'tuell', 1.24, 1.16)
    for name, gitter in (('eg_fenster', True), ('eg_fenster_b', False)):
        b = eg(name, 'fenster', 1, loch=LW)
        b.zug(CHS, offen(LW), 'stein', zu=False); bank(b, WX, 1.05, aus=.095, h=.11, ueber=.18)
        b.fenster([(-WX, 1.05), (WX, 1.05), (WX, 3.35), (-WX, 3.35)], .16, 'weiss', 'glas', nx=2, ny=3 if gitter else 2)
        if gitter:
            for i in range(6):
                vstab(b, (-WX + (i + .5) * 2 * WX / 6, 1.06), (-WX + (i + .5) * 2 * WX / 6, 3.33), .028, -.055)
            for y in (1.40, 3.00):
                b.quader(-WX, y - .018, -.060, WX, y + .018, -.045, 'eisen', ohne='hlr')
        else:
            for s in (-1, 1):
                xa, xb = sorted((s * .035, s * (WX - .055))); FE(b, xa, 1.10, xb, 2.18, -.186, 'p_glas', .02 if s < 0 else .66)
            agrafe(b, 3.32, 3.62, .16, .22, .03)
        b.quader(-WX, 3.35, -.22, WX, E0, -.035, 'stein', ohne='hlr')
        RE(b, -WX + .14, 3.49, WX - .14, E0 - .14, -.022, 'stein'); b.zug([(0, -.035), (0, -.022)], [(-WX + .14, 3.49), (WX - .14, 3.49), (WX - .14, E0 - .14), (-WX + .14, E0 - .14)], 'stein')
        b.fenster([(-WX, E0), (WX, E0), (WX, E1), (-WX, E1)], .16, 'weiss', 'glas', nx=2, ny=2); niedergitter(b, WX)
        if gitter:       # Kellerloch: sitzt auf dem durchlaufenden Sockel
            RE(b, -.30, .16, .30, .38, .076, 'dunkel')
            for i in range(4):
                vstab(b, (-.30 + (i + .5) * .15, .16), (-.30 + (i + .5) * .15, .38), .022, .078)
        agrafe(b, E1 - .03, E1 + .28, .16, .22, .085)
        marke(b, 0, .02); marke(b, HE - .02, HE)

    # ---------- Obergeschosse: rahmen-Teile, auf Feldbreite und Geschosshöhe gedehnt; vier Familien, je Haus eine ----------
    WF, F0, F1 = 1.22, .10, 2.50
    LF = bogen('gerade', -WF / 2, WF / 2, F0, F1)

    def og(name, familie, gewicht=1., **meta):
        return K.teil(name, 'og', loch=meta.pop('loch', LF), rahmen=1, breite=BF, gewicht=gewicht, familie=familie, **meta)

    def schwelle(b, w=WF, ueber=.19, aus=.085, y1=F0):
        b.quader(-w / 2 - ueber, 0, -.20, w / 2 + ueber, y1, aus, 'stein', ohne='hu')

    def fluegel(b, L, tiefe=.16, ny=3):
        b.fenster(L, tiefe, 'weiss', 'glas', nx=2, ny=ny)

    # a: gerader Sturz, profiliertes Gewände, Schlussstein, gerade Verdachung, Gitter in der Laibung
    b = og('og_a', 'a')
    b.zug(CH, offen(LF), 'stein', zu=False); schwelle(b); fluegel(b, LF)
    ziergitter(b, -WF / 2, WF / 2, F0 + .01, F0 + .98, -.05, 1, stab=4, breit=.46)
    agrafe(b, F1 - .03, F1 + .17, .14, .19, .085); verdachung(b, -WF / 2 - .21, WF / 2 + .21, F1 + .17); marke(b, HG - .02, HG)
    # na: dasselbe Haus hinter dem Balkon des ersten Obergeschosses: Gesims auf zwei Konsolen
    b = og('og_na', 'na', .001)
    b.zug(CH, offen(LF), 'stein', zu=False); schwelle(b); fluegel(b, LF, ny=4)
    for s in (-1, 1):
        konsole(b, s * (WF / 2 + .08), .12, [(0, F1 + .24), (.17, F1 + .24), (.17, F1 + .17), (.10, F1 + .10), (.075, F1 - .06), (.05, F1 - .12), (0, F1 - .14)])
    b.profil([(0, F1 + .24), (.19, F1 + .24), (.19, F1 + .27), (.24, F1 + .31), (.24, F1 + .35), (0, F1 + .38)], -WF / 2 - .22, WF / 2 + .22, 'stein', enden=True)
    RE(b, -WF / 2 + .10, F1 + .185, WF / 2 - .10, F1 + .225, .012, 'stein'); marke(b, HG - .02, HG)

    # b: Stichbogen mit Blattkonsole als Schlussstein, Ohren am Kämpfer, Kreuzgitter
    LB = bogen('segment', -WF / 2, WF / 2, F0, F1 - .20, .20, n=6)
    b = og('og_b', 'b', loch=LB)
    b.zug([(.20, 0), (.20, .05), (.12, .05), (.10, .025), (0, .025), (0, -.20)], offen(LB), 'stein', zu=False); schwelle(b); fluegel(b, LB)
    kreuzgitter(b, -WF / 2, WF / 2, F0 + .01, F0 + .98, -.05, 2)
    agrafe(b, F1 - .05, F1 + .34, .18, .30, .13)
    for s in (-1, 1):
        x = s * (WF / 2 + .11)
        b.quader(x - .14, F1 - .36, 0, x + .14, F1 - .20, .075, 'stein', ohne='h')
    marke(b, HG - .02, HG)
    # nb: Dreiecksgiebel über dem Gebälk
    b = og('og_nb', 'nb', .001)
    b.zug(CH, offen(LF), 'stein', zu=False); schwelle(b); fluegel(b, LF, ny=4)
    GX, GY0, GY1 = WF / 2 + .24, F1 + .20, F1 + .46
    b.profil([(0, GY0 - .035), (.11, GY0 - .035), (.14, GY0 - .01), (.14, GY0), (0, GY0)], -GX, GX, 'stein', enden=True)
    b.flaeche([(-GX + .04, GY0, .05), (GX - .04, GY0, .05), (0, GY1 - .04, .05)], 'stein')
    for s in (-1, 1):   # schräges Giebelgesims: Stirn, Deckfläche, Untersicht
        P0, P1 = (s * GX, GY0), (0, GY1)
        for q in ([(P0[0], P0[1], .14), (P1[0], P1[1], .14), (P1[0], P1[1] + .06, .14), (P0[0], P0[1] + .06, .14)], [(P0[0], P0[1] + .06, .14), (P1[0], P1[1] + .06, .14), (P1[0], P1[1] + .06, 0), (P0[0], P0[1] + .06, 0)],
                  [(P0[0], P0[1], .05), (P1[0], P1[1], .05), (P1[0], P1[1], .14), (P0[0], P0[1], .14)]):
            b.flaeche(q if s < 0 else q[::-1], 'stein')
    marke(b, HG - .02, HG)

    # c: schlichte Front um 1850: glattes schmales Gewände, Lamellenläden vor der Wand, kein langer Balkon
    ladenblatt('l_grau', (.60, .60, .56))

    WC, C1 = 1.08, 2.44
    LC = bogen('gerade', -WC / 2, WC / 2, .34, C1)
    for name, offen_ in (('og_c', True), ('og_c_zu', False)):
        b = og(name, 'c', 1. if offen_ else .22, loch=LC, **({} if offen_ else {'ohneAnbau': 1}))
        b.zug([(.12, 0), (.12, .022), (0, .022), (0, -.20)], offen(LC), 'stein', zu=False); bank(b, WC / 2, .34, ueber=.14)
        if offen_:
            fluegel(b, LC); gelaender(b, -WC / 2, WC / 2, .36, .98, -.05, 7, zier=False)
        for s in (-1, 1):
            if offen_:
                laden(b, *sorted((s * (WC / 2 + .03), s * (WC / 2 + .03 + WC / 2 - .01))), .36, C1 - .02)
            else:
                laden(b, *sorted((s * .004, s * (WC / 2 - .004))), .35, C1 - .01, z0=-.075)
        marke(b, 0, .02); marke(b, HG - .02, HG)

    # d: um 1890: breites Gewände mit Pilasterstreifen und Kartusche, eigenes Gitter vor jedem Fenster; im ersten Obergeschoss (nd) ein eigener Balkon je Fenster
    b = og('og_d', 'd')
    b.zug([(.10, 0), (.10, .05), (.02, .05), (0, .02), (0, -.20)], offen(LF), 'stein', zu=False); fluegel(b, LF)
    b.quader(-WF / 2 - .22, 0, -.20, WF / 2 + .22, F0, .20, 'stein', ohne='h')
    for s in (-1, 1):
        x = s * (WF / 2 + .17); b.quader(x - .07, F0, 0, x + .07, F1 + .04, .045, 'stein', ohne='hu'); b.quader(x - .085, F1 + .04, 0, x + .085, F1 + .13, .07, 'stein', ohne='h')
        seitengitter(b, s * (WF / 2 + .12), F0, F0 + .917, .0, .16, 1)
    b.profil([(0, F1 + .13), (.08, F1 + .13), (.10, F1 + .17), (.10, F1 + .22), (0, F1 + .24)], -WF / 2 - .27, WF / 2 + .27, 'stein', enden=True)
    agrafe(b, F1 - .06, F1 + .30, .24, .34, .13); ziergitter(b, -WF / 2 - .12, WF / 2 + .12, F0, F0 + .92, .16, 2, stab=2, breit=.42)
    marke(b, HG - .02, HG)
    b = og('og_nd', 'nd', .001)
    b.zug([(.10, 0), (.10, .05), (.02, .05), (0, .02), (0, -.20)], offen(LF), 'stein', zu=False); fluegel(b, LF, ny=4)
    b.quader(-1.02, 0, -.20, 1.02, F0, .56, 'stein', ohne='h')
    for s in (-1, 1):
        x = s * (WF / 2 + .19); b.quader(x - .08, F0, 0, x + .08, F1 + .06, .05, 'stein', ohne='hu'); b.quader(x - .10, F1 + .06, 0, x + .10, F1 + .17, .09, 'stein', ohne='h')
        seitengitter(b, s * .98, F0, F0 + .957, .03, .51, 3)
    BO_ = [((WF / 2 + .34) * math.sin(t), F1 + .17 + .30 * (math.cos(t) - math.cos(1.05)) / (1 - math.cos(1.05))) for t in np.linspace(-1.05, 1.05, 9)]; sx_ = (WF / 2 + .34) / BO_[-1][0]; BO_ = [(x * sx_, y) for x, y in BO_]
    b.flaeche([(BO_[0][0], F1 + .17, .06), (BO_[-1][0], F1 + .17, .06)] + [(x, y, .06) for x, y in BO_[::-1][1:-1]], 'stein')    # Segmentgiebel
    blechdach(b, BO_, .0, .17, d=.055, mat='stein'); b.profil([(0, F1 + .135), (.12, F1 + .135), (.15, F1 + .17), (0, F1 + .172)], -WF / 2 - .33, WF / 2 + .33, 'stein', enden=True)
    agrafe(b, F1 - .06, F1 + .33, .22, .32, .14); kreuzgitter(b, -.98, .98, F0, F0 + .96, .51, 5, hinten=True)
    marke(b, HG - .02, HG)

    # nc: oberstes Geschoss hinter dem durchlaufenden Balkon: glattes Gewände, schmale Leiste
    b = og('og_nc', 'nc', .001)
    b.zug(CHS, offen(LF), 'stein', zu=False); schwelle(b, aus=.06); fluegel(b, LF, ny=4)
    b.profil([(0, F1 + .14), (.04, F1 + .14), (.06, F1 + .17), (.06, F1 + .20), (0, F1 + .22)], -WF / 2 - .15, WF / 2 + .15, 'stein', enden=True); marke(b, HG - .02, HG)

    # ---------- Mansarde: Gauben stehen aufrecht auf der Wandkrone vor der steilen Dachfläche, die je Meter Höhe um 32 cm zurückweicht ----------
    b = K.teil('dg_lukarne', 'dg', loch=FREI, sitz=SD, gewicht=5, dachton=1); lukarne(b)
    b = K.teil('dg_lukarne_b', 'dg', loch=FREI, sitz=SD, gewicht=2.5, dachton=1); lukarne_b(b)
    RO = .40            # Ochsenauge: rundes Fenster in einem Zinkgehäuse mit Bogendach
    KR = [(RO * math.cos(t), RO + RO * math.sin(t)) for t in np.linspace(-math.pi / 2, 1.5 * math.pi, 17)[:-1]]
    b = K.teil('dg_oeil', 'dg', loch=FREI, sitz=1.0, gewicht=.6, dachton=1)
    OX, OY = .60, RO
    bg = [(OX * math.cos(t), OY + OX * math.sin(t)) for t in np.linspace(math.pi, 0, 11)]
    b.flaeche([(-OX, -.42, -.02), (OX, -.42, -.02)] + [(x, y, -.02) for x, y in bg[::-1]], 'zink')
    b.flaeche([(x, y, -.004) for x, y in KR], 'glas'); b.zug([(.13, -.02), (.13, .035), (.02, .035), (0, .0)], KR, 'stein')
    RE(b, -.016, 0, .016, 2 * RO, .0, 'weiss'); RE(b, -RO, RO - .016, RO, RO + .016, .0, 'weiss')
    blechdach(b, bg, TZ, .06, mat='zink_d', kante='zink'); wangen(b, OX, -.42, OY, TZ, -.02); b.quader(-OX - .05, -.50, -.10, OX + .05, -.42, .05, 'stein', ohne='h')

    # ---------- Bänder. Konsolen sind eigene Reihen, die nicht um die Hausecke laufen: sonst stoßen dort zwei ineinander ----------
    b = K.teil('sims', 'sims', breite=1.45)   # Hauptgesims: Fries, weit vortretende Platte, oben mit Zink gedeckt
    b.profil([(0, -.36), (.04, -.36), (.04, -.27), (.13, -.22), (.13, -.19), (.45, -.17), (.45, -.07), (.52, 0)], 0, 1.45, 'stein_g'); b.viereck((0, 0, .52), (1.45, 0, .52), (1.45, .04, 0), (0, .04, 0), 'zink')
    b = K.teil('krone_konsolen', 'krone', breite=1.45, reihen=1, rundum=1)
    for i in range(3):
        x = (i + .5) * 1.45 / 3; b.quader(x - .06, -.255, .13, x + .06, -.175, .40, 'stein_g', ohne='ho')
    b = K.teil('band', 'band', breite=BF)     # Gurtgesims an jeder Geschossgrenze
    b.profil([(0, -.085), (.05, -.085), (.065, -.05), (.065, .06), (0, .09)], 0, BF, 'stein_g')

    BT = .66            # durchlaufende Balkone (balcons filants): Platte und Gitter laufen um die Ecke
    PLATTE = [(0, -.17), (BT - .06, -.17), (BT - .06, -.13), (BT, -.10), (BT, 0), (0, 0)]
    KONSOLE = [(0, -.17), (.43, -.17), (.43, -.26), (.38, -.33), (.27, -.36), (.17, -.46), (.12, -.62), (0, -.70)]   # Voluten vorn und an der Wand, dazwischen die Kehle
    b = K.teil('lauf_balkon_a', 'lauf', breite=1.45, ebene=[1], reihe='na', familien=['a'])
    b.profil(PLATTE, 0, 1.45, 'stein'); ziergitter(b, 0, 1.45, .0, .98, BT - .07, 3, stab=1, breit=.40, hinten=True, fries=True)
    b = K.teil('lauf_konsolen_a', 'lauf', breite=1.45, ebene=[1], ecke=0, familien=['a'])
    for x in (.3625, 1.0875):
        konsole(b, x, .15, KONSOLE)
    b = K.teil('lauf_balkon_b', 'lauf', breite=1.45, ebene=[1], reihe='nb', familien=['b'])
    b.profil(PLATTE, 0, 1.45, 'stein'); kreuzgitter(b, 0, 1.45, .0, .98, BT - .07, 3, hinten=True)
    b = K.teil('lauf_konsolen_b', 'lauf', breite=1.45, ebene=[1], ecke=0, familien=['b'])
    konsole(b, .725, .22, [(z, y * 1.12 + .02 if y < -.3 else y) for z, y in KONSOLE])
    b = K.teil('lauf_gurt_d', 'lauf', breite=1.45, ebene=[1], reihe='nd', familien=['d'])       # trägt die einzelnen Balkone: breites Gurtgesims mit Zahnschnitt
    b.profil([(0, -.40), (.05, -.40), (.05, -.30), (.09, -.27), (.09, -.15), (.26, -.13), (.30, -.09), (.30, 0), (0, .02)], 0, 1.45, 'stein')
    for i in range(6):
        x = (i + .5) * 1.45 / 6; b.quader(x - .06, -.25, .09, x + .06, -.14, .21, 'stein', ohne='ho')
    BO = .58            # unter dem Hauptgesims: schmalere Platte auf Zahnschnitt
    b = K.teil('lauf_balkon_o', 'lauf', breite=1.45, ebene=[-1], reihe='nc')
    b.profil([(0, -.40), (.045, -.40), (.045, -.31), (.10, -.27), (.10, -.12), (BO - .05, -.12), (BO, -.08), (BO, 0), (0, 0)], 0, 1.45, 'stein'); gelaender(b, 0, 1.45, .0, .94, BO - .06, 10, zier=False, hinten=True, fries=True)
    b = K.teil('lauf_konsolen_o', 'lauf', breite=1.45, ebene=[-1], ecke=0)
    for i in range(4):
        x = (i + .5) * 1.45 / 4; b.quader(x - .05, -.225, .10, x + .05, -.12, .42, 'stein', ohne='ho')

    # ---------- Eckkuppel über der abgeschrägten Straßenecke: Trommel aus Stein mit Ochsenauge, Schieferhaube mit Zinkgraten, Laterne und Spitze ----------
    b = K.teil('eckkuppel', 'eckkuppel', loch=FREI, anteil=.4, ab=5)
    CZ, HAUBE = -1.72, [(1.62, .42), (1.64, 1.10), (1.58, 1.75), (1.42, 2.35), (1.14, 2.88), (.76, 3.28), (.36, 3.50)]
    b.dreh([(1.74, -.02), (1.74, .32), (1.66, .42), (1.62, .42)], 0, CZ, 16, 'stein_g'); b.dreh(HAUBE, 0, CZ, 16, 'schiefer')
    for i in range(8):
        t = 2 * math.pi * (i + .5) / 8
        for (ra, ya), (rb, yb) in zip(HAUBE, HAUBE[1:]):
            stange(b, (ra * math.sin(t), ya, CZ + ra * math.cos(t)), (rb * math.sin(t), yb, CZ + rb * math.cos(t)), .09, 'zink', 4)
    b.dreh([(.42, 3.44), (.46, 3.52), (.27, 3.58), (.27, 4.12), (.40, 4.19), (.36, 4.27), (.12, 4.58), (.03, 4.70), (.025, 5.50), (0, 5.55)], 0, CZ, 10, 'zink')
    OY = 1.22
    KU = [(.36 * math.cos(t), OY + .44 * math.sin(t)) for t in np.linspace(-math.pi / 2, 1.5 * math.pi, 15)[:-1]]
    bk = [(.58 * math.cos(t), OY + .05 + .60 * math.sin(t)) for t in np.linspace(math.pi, 0, 9)]
    b.flaeche([(-.58, .42, .02), (.58, .42, .02)] + [(x, y, .02) for x, y in bk[::-1]], 'stein'); b.flaeche([(x, y, .035) for x, y in KU], 'glas'); b.zug([(.12, .02), (.12, .08), (.02, .08), (0, .035)], KU, 'stein')
    blechdach(b, bk, -1.1, .12, mat='zink'); wangen(b, .58, .42, OY + .05, -1.1, .02)

    # ---------- weitere Läden und Schilder ----------
    ERSATZ.update({'eg_laden_a': {'p_ware': 'w_buecher', 'p_raum': 'r_schirm', 'p_schild': 's_librairie', 'p_tuch': 't_akzent'}, 'eg_laden_b': {'p_gast': 'g_kugel', 'p_raum': 'r_roehre', 'p_schild': 's_brasserie', 'p_tuch': 't_rot'},
                   'eg_laden_c': {'p_ware': 'w_brot', 'p_raum': 'r_kugel', 'p_schild': 's_boulangerie', 'p_tuch': 't_akzent'}, 'eg_laden_n': {'p_ware': 'w_vorhang', 'p_tuch': 't_akzent'}, 'eg_fenster_b': {'p_glas': 'gl_tuell'}, 'og_c': {'p_laden': 'l_grau'}, 'og_c_zu': {'p_laden': 'l_grau'}})
    KOPIEN += [('eg_laden_a2', 'eg_laden_a', {'p_ware': 'w_blumen', 'p_raum': 'r_kugel', 'p_schild': 's_fleuriste', 'p_tuch': 't_streif'}, {}), ('eg_laden_a3', 'eg_laden_a', {'p_ware': 'w_flaschen', 'p_raum': 'r_roehre', 'p_schild': 's_caviste', 'p_tuch': 't_wein'}, {}),
               ('eg_laden_a4', 'eg_laden_a', {'p_ware': 'w_porzellan', 'p_raum': 'r_schirm', 'p_schild': 's_antiquites', 'p_tuch': 't_creme'}, {}),
               ('eg_laden_b2', 'eg_laden_b', {'p_gast': 'g_schirm', 'p_raum': 'r_schirm', 'p_schild': 's_cafe', 'p_tuch': 't_flasche'}, {}), ('eg_laden_b3', 'eg_laden_b', {'p_gast': 'g_schirm', 'p_raum': 'r_kugel', 'p_schild': 's_restaurant', 'p_tuch': 't_nacht'}, {}),
               ('eg_laden_c2', 'eg_laden_c', {'p_ware': 'w_dosen', 'p_raum': 'r_roehre', 'p_schild': 's_pharmacie', 'p_tuch': 't_creme'}, {}), ('eg_laden_c3', 'eg_laden_c', {'p_ware': 'w_kaese', 'p_raum': 'r_schirm', 'p_schild': 's_fromagerie', 'p_tuch': 't_nacht'}, {}),
               ('eg_laden_c4', 'eg_laden_c', {'p_ware': 'w_torten', 'p_raum': 'r_kugel', 'p_schild': 's_patisserie', 'p_tuch': 't_wein'}, {}), ('eg_laden_n2', 'eg_laden_n', {'p_ware': 'w_pflanzen', 'p_tuch': 't_creme'}, {}),
               ('eg_ecke_bistrot', 'eg_laden_b', {'p_gast': 'g_kugel', 'p_raum': 'r_schirm', 'p_schild': 's_bistrot', 'p_tuch': 't_wein'}, {'eckschnitt': 1}), ('eg_ecke_cafe', 'eg_laden_b', {'p_gast': 'g_schirm', 'p_raum': 'r_schirm', 'p_schild': 's_cafe', 'p_tuch': 't_flasche'}, {'eckschnitt': 1}),
               ('eg_ecke_brasserie', 'eg_laden_b', {'p_gast': 'g_kugel', 'p_raum': 'r_roehre', 'p_schild': 's_brasserie', 'p_tuch': 't_rot'}, {'eckschnitt': 1}), ('eg_ecke_boulangerie', 'eg_laden_c', {'p_ware': 'w_brot', 'p_raum': 'r_kugel', 'p_schild': 's_boulangerie', 'p_tuch': 't_akzent'}, {'eckschnitt': 1}), ('eg_ecke_apotheke', 'eg_laden_c', {'p_ware': 'w_dosen', 'p_raum': 'r_roehre', 'p_schild': 's_pharmacie', 'p_tuch': 't_creme'}, {'eckschnitt': 1})]
    terrasse('anbau_terrasse', ['eg_laden_b', 'eg_laden_b2', 'eg_laden_b3'], -.02)
    b = K.teil('anbau_kreuz', 'anbau', platz='mitte', hoehe=4.75, anteil=1, an=['eg_laden_c2', 'eg_ecke_apotheke'], geschosse='eg')     # grünes Apothekenkreuz am Ausleger, quer zur Wand
    for z0_, z1_, y0_, y1_ in ((.22, .92, -.12, .12), (.45, .69, .12, .35), (.45, .69, -.35, -.12)):
        b.quader(1.30, y0_, z0_, 1.42, y1_, z1_, 'kreuz', ohne='')
    stange(b, (1.36, .02, 0), (1.36, .02, .24), .04, 'eisen', 4)


if SATZ == 'b':
    # ---------- Musterblatt Altbau und Ziegel ----------
    for n_, art in (('w_buecher', 'buecher'), ('w_dosen', 'dosen'), ('w_obst', 'obst'), ('w_kaese', 'kaese'), ('w_schuhe', 'schuhe'), ('w_vorhang', 'vorhang')):
        auslage(n_, art, w=1.14)
    raum('r_kugel', 'kugel', 'schrank'); raum('r_schirm', 'schirm', 'bar'); raum('g_kugel', 'kugel', 'bar', w=1.14); raum('g_schirm', 'schirm', 'bar', w=1.14)
    GOLD, CREMEW = (.80, .60, .22), (.82, .78, .66)
    for n_, wort, grund, schrift, r_ in (('s_epicerie', 'ÉPICERIE', (.50, .28, .05), (.05, .03, .02), 1), ('s_primeurs', 'PRIMEURS', (.03, .11, .045), CREMEW, 0), ('s_librairie', 'LIBRAIRIE', (.022, .022, .024), GOLD, 1), ('s_bistrot', 'BISTROT', (.34, .022, .020), CREMEW, 1),
                                         ('s_cafe', 'CAFÉ', (.018, .034, .085), CREMEW, 0), ('s_tabac', 'TABAC', (.36, .022, .02), (.84, .82, .76), 0), ('s_fromagerie', 'FROMAGERIE', (.62, .56, .42), (.08, .035, .015), 1), ('s_cordonnerie', 'CORDONNERIE', (.05, .10, .075), GOLD, 0)):
        schild(n_, wort, 1.72, .22, grund, schrift, rand=bool(r_))
    tuch('t_akzent', (.80, .80, .80), tint='akzent'); tuch('t_streif', (.70, .66, .55), (.05, .16, .08)); tuch('t_creme', (.66, .59, .44))
    ladenblatt('l_grau', (.58, .58, .54)); ladenblatt('l_salbei', (.30, .36, .29)); ladenblatt('l_blau', (.33, .41, .47)); ladenblatt('l_braun', (.24, .150, .090))     # vier gedeckte Farben
    fensterglas('gl_tuell', 'tuell', 1.24, 1.16)
    for w_ in NUMMERN:
        emaille('nr_' + w_, w_, .17, .115)
    STRASSEN = ['RUE DU PUITS', 'RUE DES LILAS', 'PASSAGE DU MOULIN', 'COUR DES ROSES']
    for i, w_ in enumerate(STRASSEN):
        emaille('str_%d' % i, w_, .74, .30, rand=(.015, .085, .055))      # Paris: blaue Tafel mit grünem Rand
    ziegelfoto('z_rot', 'Bricks101', 1.7, 1.7, (.68, .30, .18), hell=1.); ziegelfoto('z_ocker', 'Bricks105', 2.4, 1.2, (.70, .48, .29), hell=1.)      # Bänder in der Gegenfarbe der Wand
    glasur('g_tuerkis', (.055, .235, .225)); glasur('g_blau', (.040, .090, .27))

    # ---------- Altbau: schlankes hohes Fenster, Lamellenläden in vier Farben (offen, zu, halb) ----------
    WA, A0, A1 = .96, .46, 2.50
    LA = bogen('gerade', -WA / 2, WA / 2, A0, A1)
    PG = [(.11, 0), (.11, .022), (0, .022), (0, -.20)]

    def alt(name, familie, gewicht, links=True, rechts=True):
        b = K.teil(name, 'og', loch=LA, rahmen=1, breite=BA, gewicht=gewicht, familie=familie)
        b.zug(PG, offen(LA), 'stein', zu=False); bank(b, WA / 2, A0, aus=.075, h=.09, ueber=.14)
        b.fenster(LA, .16, 'weiss', 'glas', nx=2, ny=3)
        if links or rechts:
            gelaender(b, -WA / 2, WA / 2, A0 + .02, A0 + .62, -.045, 6, zier=False)
        for s, auf in ((-1, links), (1, rechts)):
            if auf:
                laden(b, *sorted((s * (WA / 2 + .02), s * (WA / 2 + .49))), A0 + .02, A1 - .01)
            else:
                laden(b, *sorted((s * .004, s * (WA / 2 - .004))), A0 + .01, A1 - .01, z0=-.075 if not (links or rechts) else -.13)
        marke(b, 0, .02); marke(b, HA - .02, HA)
    alt('og_alt_1', 'alt1', 4); alt('og_alt_1z', 'alt1', .55, False, False); alt('og_alt_1h', 'alt1', .7, False, True)
    ERSATZ.update({n: {'p_laden': 'l_grau'} for n in ('og_alt_1', 'og_alt_1z', 'og_alt_1h')})
    KOPIEN += [('og_alt_%d%s' % (i, z), 'og_alt_1' + z, {'p_laden': l_}, {'familie': 'alt%d' % i}) for i, l_ in ((2, 'l_salbei'), (3, 'l_blau'), (4, 'l_braun')) for z in ('', 'z', 'h')]
    # Haustein ohne Läden (Stadtpalais im Marais, Bordeaux, Nantes): Stichbogen, Schlussstein, Schmiedeeisen
    LS = bogen('segment', -.54, .54, .30, 2.36, .14, n=6)
    b = K.teil('og_alt_s', 'og', loch=LS, rahmen=1, breite=BA, gewicht=1, familie='alts')
    b.zug([(.17, 0), (.17, .04), (.13, .055), (.03, .055), (0, .02), (0, -.20)], offen(LS), 'stein', zu=False); bank(b, .54, .30, aus=.10, h=.11, ueber=.18); b.fenster(LS, .16, 'weiss', 'glas', nx=2, ny=4)
    kreuzgitter(b, -.54, .54, .32, 1.02, -.045, 2); agrafe(b, 2.44, 2.80, .17, .27, .12); marke(b, 0, .02); marke(b, HA - .02, HA)

    def ega(name, art, gewicht, loch, **meta):
        return K.teil(name, 'eg', art=art, loch=loch, rahmen=1, breite=BA + .2, gewicht=gewicht, boden=1, **meta)

    # ---------- Läden im Altbau: niedrige Holzfronten, oberste Kante bei 2,98 von 3,5 m: so bleibt auch am eingeschossigen Haus Luft zum Traufgesims ----------
    XL, YG, YF, YK = .86, 2.44, 2.80, 2.98
    LL = [(-.96, .03), (.96, .03), (.96, 2.90), (-.96, 2.90)]

    def brust(b, x0, x1, ohne=''):
        b.quader(x0, 0, -.14, x1, .55, .025, 'lack', ohne='hu' + ohne); b.quader(x0 + .08, .12, .025, x1 - .08, .43, .040, 'lack', ohne='h')

    def kaempfer(b, x0, x1, n):
        b.quader(x0, 2.10, -.13, x1, 2.16, -.035, 'lack', ohne='hlr'); RE(b, x0, 2.16, x1, YG, -.105, 'glas')
        for i in range(1, n):
            x = x0 + (x1 - x0) * i / n; b.quader(x - .015, 2.16, -.105, x + .015, YG, -.06, 'lack', ohne='hou')

    def altladen(name, tuer, **meta):
        """tuer: -1 links, 0 keine (neutrales Feld), 1 rechts"""
        b = ega(name, 'laden', 1, LL, **meta)
        holzfront(b, XL, YG, YF, YK, pil=.19, kr=.15)
        if tuer:
            t0, t1 = sorted((tuer * .16, tuer * XL)); g0, g1 = sorted((-tuer * XL, tuer * .10)); m = tuer * .13
            ladentuer(b, t0, t1, 2.10); b.quader(m - .03, 0, -.15, m + .03, 2.10, -.03, 'lack', ohne='hou'); brust(b, g0, g1)
        else:
            g0, g1 = -XL, XL; brust(b, g0, g1, 'lr')
        return b, g0, g1
    b, g0, g1 = altladen('eg_alt_laden', 1)     # Tür rechts, schmale Markise
    kasten(b, g0, g1, .55, 2.10); kaempfer(b, -XL, XL, 4); FE(b, -.84, 2.51, .84, 2.73, .103, 'p_schild', .02)
    markise(b, -1.08, 1.08, 2.42, .11, 1.98, 1.05, volant=.20)
    b, g0, g1 = altladen('eg_alt_bistrot', -1)  # Lokal: Tür links, Blick in den Gastraum hinter halbhoher Gardinenstange
    kasten(b, g0, g1, .55, 2.10, t=.7, mat='p_gast'); kaempfer(b, -XL, XL, 5); FE(b, -.84, 2.51, .84, 2.73, .103, 'p_schild', .02)
    RE(b, g0, .55, g1, 1.18, -.135, 'gardine'); b.quader(g0, 1.17, -.14, g1, 1.19, -.12, 'messing', ohne='hlr')
    b, g0, g1 = altladen('eg_alt_tabac', 1)     # Tür rechts, Fenster zweigeteilt, ohne Markise
    kasten(b, g0, g1, .55, 2.10, spiegel=True); b.quader((g0 + g1) / 2 - .02, .55, -.13, (g0 + g1) / 2 + .02, 2.10, -.06, 'lack', ohne='hou'); kaempfer(b, -XL, XL, 3); FE(b, -.84, 2.51, .84, 2.73, .103, 'p_schild', .02)
    b, g0, g1 = altladen('eg_alt_laden_n', 0, neutral=1)
    kasten(b, g0, 0, .55, 2.10); kasten(b, 0, g1, .55, 2.10, s0=.2); b.quader(-.03, .55, -.15, .03, 2.10, -.04, 'lack', ohne='hou'); kaempfer(b, -XL, XL, 4); b.quader(-XL + .1, 2.53, .10, XL - .1, 2.71, .112, 'lack', ohne='h')
    ERSATZ.update({'eg_alt_laden': {'p_ware': 'w_buecher', 'p_raum': 'r_kugel', 'p_schild': 's_librairie', 'p_tuch': 't_akzent'}, 'eg_alt_bistrot': {'p_gast': 'g_kugel', 'p_raum': 'r_schirm', 'p_schild': 's_bistrot'},
                   'eg_alt_tabac': {'p_ware': 'w_dosen', 'p_raum': 'r_kugel', 'p_schild': 's_tabac'}, 'eg_alt_laden_n': {'p_ware': 'w_vorhang'}})
    KOPIEN += [('eg_alt_laden2', 'eg_alt_laden', {'p_ware': 'w_obst', 'p_raum': 'r_schirm', 'p_schild': 's_primeurs', 'p_tuch': 't_streif'}, {}), ('eg_alt_laden3', 'eg_alt_laden', {'p_ware': 'w_dosen', 'p_raum': 'r_schirm', 'p_schild': 's_epicerie', 'p_tuch': 't_creme'}, {}),
               ('eg_alt_bistrot2', 'eg_alt_bistrot', {'p_gast': 'g_schirm', 'p_raum': 'r_schirm', 'p_schild': 's_cafe'}, {}), ('eg_alt_tabac2', 'eg_alt_tabac', {'p_ware': 'w_kaese', 'p_raum': 'r_schirm', 'p_schild': 's_fromagerie'}, {}),
               ('eg_alt_tabac3', 'eg_alt_tabac', {'p_ware': 'w_schuhe', 'p_raum': 'r_kugel', 'p_schild': 's_cordonnerie'}, {})]

    KOPIEN += [('eg_bri_ecke_cafe', 'eg_alt_bistrot', {'p_gast': 'g_schirm', 'p_raum': 'r_schirm', 'p_schild': 's_cafe'}, {'eckschnitt': 1, 'breite': 2.5}), ('eg_bri_ecke_bistrot', 'eg_alt_bistrot', {'p_gast': 'g_kugel', 'p_raum': 'r_schirm', 'p_schild': 's_bistrot'}, {'eckschnitt': 1, 'breite': 2.5}),
               ('eg_bri_ecke_tabac', 'eg_alt_tabac', {'p_ware': 'w_dosen', 'p_raum': 'r_kugel', 'p_schild': 's_tabac'}, {'eckschnitt': 1, 'breite': 2.5})]

    # ---------- Türen, Hoftor, Fenster im Altbau ----------
    tuerlack('tuer', [(s * .43 if s < 0 else .05, y0, -.05 if s < 0 else .43, y1) for s in (-1, 1) for y0, y1 in ((.24, .74), (.88, 1.62), (1.76, 2.34))])
    XT = .53
    LTA = [(-XT, .03), (XT, .03), (XT, 2.98), (-XT, 2.98)]
    b = ega('eg_alt_tuer', 'tuer', 1.2, LTA)      # schmales Blatt mit Feldern, Oberlicht mit Eisenstäben
    b.zug([(.15, 0), (.15, .035), (0, .035), (0, -.24)], offen(LTA), 'stein', zu=False); RE(b, -XT, .12, XT, 2.44, -.20, 'tuer')
    b.quader(-XT, 2.44, -.21, XT, 2.56, -.15, 'lack', ohne='hlr'); RE(b, -XT, 2.56, XT, 2.98, -.22, 'glas')
    for i in range(5):
        vstab(b, (-XT + (i + .5) * 2 * XT / 5, 2.56), (-XT + (i + .5) * 2 * XT / 5, 2.98), .024, -.212)
    b.quader(-XT - .16, 0, -.24, XT + .16, .12, .26, 'fuss', ohne='hu'); agrafe(b, 2.95, 3.20, .15, .20, .07); marke(b, HEA - .02, HEA)
    b.dreh([(.0, 0), (.032, .012), (.032, .03), (0, .045)], .06, -.175, 8, 'messing', y0=1.12)
    nummern('eg_alt_tuer', 2.443, -.146, ['3', '8', '17', '24'])

    bretter('holztor', .20)
    LT2 = bogen('rund', -.56, .56, .03, 2.20, n=10)
    b = ega('eg_alt_tuer2', 'tuer', .8, LT2)      # Rundbogen aus Haustein, Brettertür mit Nägeln und Bändern
    b.zug([(.20, 0), (.20, .05), (.04, .05), (0, .02), (0, -.26)], offen(LT2), 'stein', zu=False); b.flaeche([(x, y, -.20) for x, y in LT2], 'holztor')
    for y in (.55, 1.95):
        b.quader(-.54, y, -.20, .30, y + .06, -.185, 'eisen', ohne='h')
    b.quader(-.56, 0, -.26, .56, .12, .24, 'fuss', ohne='hu'); agrafe(b, 2.72, 3.10, .20, .28, .12); b.dreh([(.05, 0), (.055, .02), (.05, .04), (0, .05)], .34, -.18, 8, 'messing', y0=1.10)
    b.quader(-.13, 1.70, -.20, .13, 1.98, -.188, 'eisen', ohne='h'); marke(b, HEA - .02, HEA)
    nummern('eg_alt_tuer2', 1.782, -.183, ['5', '11', '29', '42'])

    TB, TH = 1.04, 2.52
    LTO = bogen('segment', -TB, TB, .03, TH, .26, n=8)
    b = ega('eg_alt_tor', 'tuer', .8, LTO)        # Hoftor aus Brettern mit eingeschnittener Schlupftür, Prellsteine
    b.zug([(.16, 0), (.16, .04), (.03, .04), (0, .015), (0, -.28)], offen(LTO), 'stein', zu=False); b.flaeche([(x, y, -.24) for x, y in LTO], 'holztor')
    b.quader(-TB, 2.18, -.24, TB, 2.33, -.20, 'lack', ohne='hlr'); b.quader(-.04, .03, -.24, .03, 2.18, -.21, 'lack', ohne='hou')
    b.quader(-TB, .14, -.24, -.04, .30, -.215, 'lack', ohne='hlr')
    for xa, xb, ya, yb in ((.14, .20, .16, 1.98), (.86, .92, .16, 1.98), (.20, .86, 1.92, 1.98), (.20, .86, .16, .22), (.20, .86, 1.00, 1.06)):   # Rahmen der Schlupftür
        b.quader(xa, ya, -.24, xb, yb, -.212, 'lack', ohne='h')
    b.dreh([(.0, 0), (.028, .012), (.028, .03), (0, .042)], .24, -.21, 8, 'messing', y0=1.14)
    for s in (-1, 1):
        b.dreh([(.14, 0), (.12, .20), (.08, .34), (.0, .42)], s * (TB - .04), .09, 9, 'fuss')
    b.quader(-TB, 0, -.28, TB, .03, .02, 'fuss', ohne='hlru'); agrafe(b, TH + .22, TH + .60, .20, .30, .11); marke(b, HEA - .02, HEA)
    nummern('eg_alt_tor', 2.197, -.196, ['12', '19', '36', '47'])

    WX = WA / 2
    LEA = [(-WX, 1.05), (WX, 1.05), (WX, 2.92), (-WX, 2.92)]
    for name, gitter in (('eg_alt_fenster', True), ('eg_alt_fenster2', False)):
        b = ega(name, 'fenster', 1, LEA, sitz=.7)   # sitz zählt bei rahmen-Teilen nicht für die Lage, hält aber den Sockel unter dem Fenster geschlossen
        b.zug(PG, offen(LEA), 'stein', zu=False); bank(b, WX, 1.05, aus=.08, h=.10, ueber=.14); b.fenster(LEA, .16, 'weiss', 'glas', nx=2, ny=3 if gitter else 2)
        if gitter:
            for i in range(5):
                vstab(b, (-WX + (i + .5) * WA / 5, 1.06), (-WX + (i + .5) * WA / 5, 2.90), .026, -.05)
            for y in (1.36, 2.62):
                b.quader(-WX, y - .016, -.056, WX, y + .016, -.042, 'eisen', ohne='hlr')
        else:                                        # halbhohe Gardinen, davor ein niedriges Gitter
            for s in (-1, 1):
                xa, xb = sorted((s * .035, s * (WX - .055))); FE(b, xa, 1.10, xb, 1.965, -.186, 'p_glas', .10 if s < 0 else .72, .0, xb - xa, 1.10)
            gelaender(b, -WX, WX, 1.07, 1.50, -.045, 6, zier=False)
        marke(b, 0, .02); marke(b, HEA - .02, HEA)
    ERSATZ['eg_alt_fenster2'] = {'p_glas': 'gl_tuell'}

    b = K.teil('sims_alt', 'sims', breite=1.2)   # gezogenes Putzgesims; die Rinne davor stellt das System
    b.profil([(0, -.28), (.03, -.28), (.03, -.21), (.10, -.14), (.10, -.10), (.17, -.04), (.17, 0), (0, .02)], 0, 1.2, 'stein_g')
    b = K.teil('band_alt', 'band', breite=BA)    # glattes Putzband an den Geschossgrenzen
    b.profil([(0, -.08), (.035, -.08), (.035, .06), (0, .085)], 0, BA, 'stein_g')

    # ---------- Kleinteile der Gasse: Laterne am Ausleger, Straßenschild, Prellstein, Raute des Tabakladens ----------
    b = K.teil('anbau_laterne', 'anbau', platz='grenze', hoehe=3.12, anteil=.10, geschosse='eg', einmal=1)
    stange(b, (0, .62, 0), (0, .62, .52), .032, 'guss', 4); stange(b, (0, .22, .01), (0, .60, .40), .022, 'guss', 4); b.quader(-.05, .14, 0, .05, .70, .025, 'guss', ohne='h')
    b.dreh([(.0, 0), (.055, .02), (.075, .04)], 0, .46, 4, 'guss', y0=.0); b.dreh([(.075, 0), (.135, .36)], 0, .46, 4, 'lampe', y0=.04); b.dreh([(.17, 0), (.15, .04), (.05, .14), (.02, .22), (0, .24)], 0, .46, 4, 'guss', y0=.40)
    for i, w_ in enumerate(STRASSEN):
        b = K.teil('anbau_strasse_%d' % i, 'anbau', platz='grenze', hoehe=2.42, anteil=.013, geschosse='eg', einmal=1, fern=1)
        b.quader(-.37, 0, 0, .37, .30, .016, 'eisen', ohne='hv'); FE(b, -.37, 0, .37, .30, .016, 'p_emaille'); ERSATZ[b.name] = {'p_emaille': 'str_%d' % i}
    terrasse('anbau_terrasse', ['eg_alt_bistrot', 'eg_alt_bistrot2'], -.10)
    b = K.teil('anbau_prellstein', 'anbau', platz='rand', anteil=.4); b.dreh([(.19, 0), (.17, .26), (.135, .46), (.08, .58), (0, .63)], .02, .02, 12, 'fuss')
    b = K.teil('anbau_karotte', 'anbau', platz='mitte', hoehe=2.75, anteil=1, an=['eg_alt_tabac'], geschosse='eg')
    b.dreh([(0, 0), (.13, .36), (0, .72)], .98, .32, 4, 'karotte'); stange(b, (.98, .36, 0), (.98, .36, .26), .03, 'eisen', 4)

    # ---------- Drei Gauben fürs steile Dach: Ursprung auf der Dachfläche, z zur Straße, der Körper läuft ins Dach zurück (es steigt mit mindestens 35 Grad) ----------
    TG = math.tan(R(33))
    hinten = lambda y: -max(y, .1) / TG - .1

    def gaube(name, gewicht, br, y0, y1, bogen_=None, wange='schiefer', wo=None, **meta):
        """Holzfront mit Fenster; liefert das Teil und seine halbe Breite samt Pfosten"""
        b = K.teil(name, 'dach', art='gaube', gewicht=gewicht, dachton=1, **meta); g = br / 2 + .11
        for s in (-1, 1):
            b.quader(min(s * br / 2, s * g), -.6, -.12, max(s * br / 2, s * g), y1, .03, 'weiss', ohne='hou')
            yv, yh = wo or (y1, y1); gi = g - .004; q = [(s * gi, yv, .0), (s * gi, -.6, .0), (s * gi, yh, hinten(yh))]; b.flaeche(q if s > 0 else q[::-1], wange)      # Wange als Dreieck: ihr unterer Rand liegt unter der Dachhaut, ihr oberer am Blech der Gaube
        b.quader(-br / 2, -.6, -.12, br / 2, y0, .01, 'weiss', ohne='hlru'); b.quader(-br / 2 - .03, y0 - .05, -.05, br / 2 + .03, y0 + .003, .07, 'weiss', ohne='h')      # 3 mm über der Brüstung, sonst flimmern beide Oberseiten
        L = bogen_ or [(-br / 2, y0), (br / 2, y0), (br / 2, y1), (-br / 2, y1)]
        b.fenster(L, .06, 'weiss', 'glas', nx=2, ny=2); return b, g
    b, g = gaube('dach_gaube', 1.2, .86, .30, 1.45, wo=(1.58, 1.58), kern=[(-.52, 0), (.52, 0), (.52, 1.55), (0, 2.02), (-.52, 1.55)])       # mit Walm: verschieferte Wangen, dickes Blechdach
    b.quader(-g - .02, 1.45, -.12, g + .02, 1.58, .05, 'weiss', ohne='h'); YT, YF_, d = 1.58, 2.02, .05
    P = {(s, k): p for s in (-1, 1) for k, p in ((0, (s * (g + .12), YT, .16)), (1, (s * (g + .12), YT, hinten(YT))))}; F0_, F1_ = (0, YF_, -.40), (0, YF_, hinten(YF_)); O = lambda p: (p[0], p[1] + d, p[2])
    b.flaeche([O(P[-1, 0]), O(P[1, 0]), O(F0_)], 'zink_d'); b.flaeche([O(P[1, 0]), O(P[1, 1]), O(F1_), O(F0_)], 'zink_d'); b.flaeche([O(P[-1, 1]), O(P[-1, 0]), O(F0_), O(F1_)], 'zink_d')
    for p, q in ((P[-1, 0], P[1, 0]), (P[1, 0], P[1, 1]), (P[-1, 1], P[-1, 0])):
        b.viereck(p, q, O(q), O(p), 'zink')
    b.viereck(P[-1, 1], P[1, 1], P[1, 0], P[-1, 0], 'zink')
    LR = bogen('rund', -.42, .42, .30, 1.10, n=10)      # Rundbogengaube ganz in Zink
    b, g = gaube('dach_gaube_r', .8, .84, .30, 1.10, bogen_=LR, wange='zink', wo=(1.18, 1.18), kern=[(-.50, 0), (.50, 0), (.50, 1.15), (.35, 1.50), (0, 1.66), (-.35, 1.50), (-.50, 1.15)])
    bk = [(g * math.cos(t), 1.10 + g * math.sin(t)) for t in np.linspace(math.pi, 0, 11)]; b.zug([(0, .03), (.11, .03), (.11, -.12)], LR[2:], 'weiss', zu=False)
    n_ = len(bk) - 1
    for i in range(n_):       # Dachhaut folgt dem Bogen; jede Bahn endet dort, wo sie im Dach verschwindet
        (xa, ya), (xb, yb) = bk[i], bk[i + 1]; f = 1.05; A, B = (xa * f, 1.10 + (ya - 1.10) * f), (xb * f, 1.10 + (yb - 1.10) * f)
        b.flaeche([(A[0], A[1], .12), (B[0], B[1], .12), (B[0], B[1], hinten(B[1])), (A[0], A[1], hinten(A[1]))], 'zink_d'); b.viereck((xa, ya, .12), (xb, yb, .12), (B[0], B[1], .12), (A[0], A[1], .12), 'zink'); b.viereck((xb, yb, .12), (xa, ya, .12), (xa, ya, .0), (xb, yb, .0), 'zink')
    b, g = gaube('dach_gaube_s', .7, 1.10, .30, 1.10, wo=(1.195, 1.42), kern=[(-.66, 0), (.66, 0), (.66, 1.28), (-.66, 1.28)])      # breite Schleppgaube
    b.quader(-g - .02, 1.10, -.12, g + .02, 1.20, .05, 'weiss', ohne='h'); z1_, z0_ = .16, hinten(1.42)
    v0, v1 = [(-g - .10, 1.18, z1_), (g + .10, 1.18, z1_), (g + .10, 1.42, z0_), (-g - .10, 1.42, z0_)], [(-g - .10, 1.24, z1_), (g + .10, 1.24, z1_), (g + .10, 1.48, z0_), (-g - .10, 1.48, z0_)]
    b.viereck(*v1, 'zink_d'); b.viereck(*v0[::-1], 'zink'); b.viereck(v0[0], v0[1], v1[1], v1[0], 'zink'); b.viereck(v0[1], v0[2], v1[2], v1[1], 'zink'); b.viereck(v0[3], v0[0], v1[0], v1[3], 'zink')

    # ---------- Ziegelbauten um 1910: je Haus ein Fenstertyp; Bänder, Bögen und Gewände in der Gegenfarbe der Wand ----------
    WB, B0, B1 = 1.32, .42, 2.42
    LB1, LB2 = bogen('gerade', -WB / 2, WB / 2, B0, B1), bogen('segment', -WB / 2, WB / 2, B0, B1 - .16, .16, n=8)

    def ogb(name, familie, L, **meta):
        b = K.teil(name, 'og', loch=L, rahmen=1, breite=BB, gewicht=1, familie=familie, **meta)
        b.fenster(L, .16, 'weiss', 'glas', nx=3, ny=3); bank(b, WB / 2, B0, aus=.09, h=.12, ueber=.16); gelaender(b, -WB / 2, WB / 2, B0 + .02, B0 + .56, -.045, 8, zier=False)
        marke(b, 0, .02); marke(b, HB - .02, HB); return b
    for w_, gegen, fliese in (('r', 'z_ocker', 'g_tuerkis'), ('o', 'z_rot', 'g_blau')):
        b = ogb('og_bri_%s1' % w_, 'b%s1' % w_, LB1)      # gerader Eisensturz mit glasierten Fliesen, verzahnte Gewände
        b.laibung(LB1, .20, gegen, unten=False); RE(b, -WB / 2 - .22, B1, WB / 2 + .22, B1 + .035, .012, 'eisen'); RE(b, -WB / 2 - .22, B1 + .255, WB / 2 + .22, B1 + .29, .012, 'eisen'); RE(b, -WB / 2 - .22, B1 + .035, WB / 2 + .22, B1 + .255, .008, fliese)
        for x in (-WB / 2 - .12, 0, WB / 2 + .12):
            b.quader(x - .035, B1 + .10, .0, x + .035, B1 + .19, .03, 'eisen', ohne='h')
        for s in (-1, 1):
            for i in range(9):
                h_ = (B1 - B0) / 9; l_ = .24 if i % 2 else .13; xa, xb = sorted((s * WB / 2, s * (WB / 2 + l_))); b.quader(xa, B0 + i * h_, .0, xb, B0 + (i + 1) * h_, .012, gegen, ohne='hou' if i % 2 == 0 else 'h')
        b = ogb('og_bri_%s2' % w_, 'b%s2' % w_, LB2)      # Stichbogen aus Ziegeln in zwei Farben, Schlussstein und Kämpfer aus Stein
        b.laibung(LB2, .20, gegen, unten=False)
        r_ = (WB * WB / 4 + .16 * .16) / (2 * .16); a_ = math.asin(WB / 2 / r_); cy = B1 - r_
        for i in range(15):
            t0, t1 = a_ - 2 * a_ * i / 15, a_ - 2 * a_ * (i + 1) / 15; p_ = lambda r0, t: (r0 * math.sin(t), cy + r0 * math.cos(t), .014)
            b.viereck(p_(r_ + .24, t1), p_(r_, t1), p_(r_, t0), p_(r_ + .24, t0), (gegen if i % 2 == 0 else ('z_rot' if gegen == 'z_ocker' else 'z_ocker')))
        agrafe(b, B1 - .03, B1 + .30, .17, .24, .07)
        for s in (-1, 1):
            xa, xb = sorted((s * (WB / 2 - .004), s * (WB / 2 + .26))); b.quader(xa, B1 - .28, -.02, xb, B1 - .14, .045, 'stein', ohne='h')
            xa, xb = sorted((s * WB / 2, s * (WB / 2 + .13))); b.quader(xa, B0, .0, xb, B1 - .28, .012, gegen, ohne='hou')

    # Loggia: das oberste Wandgeschoss öffnet sich zu einer Nische mit Bogen, Brüstungsgitter und Fenstertür
    LG_ = bogen('segment', -.98, .98, .10, 2.04, .30, n=10); TL = -.95
    b = K.teil('og_bri_lg', 'og', loch=LG_, rahmen=1, breite=BB, gewicht=.001, familie='blg', ohneAnbau=1)
    b.zug([(.16, 0), (.16, .04), (.03, .04), (0, .015), (0, -.22)], offen(LG_), 'stein', zu=False)
    b.viereck((-1.05, .10, 0), (1.05, .10, 0), (1.05, .10, TL), (-1.05, .10, TL), 'fuss'); b.viereck((-1.05, 2.66, TL), (1.05, 2.66, TL), (1.05, 2.66, -.2), (-1.05, 2.66, -.2), 'innen')
    b.viereck((-1.05, .10, -.2), (-1.05, .10, TL), (-1.05, 2.66, TL), (-1.05, 2.66, -.2), 'stein_g'); b.viereck((1.05, .10, TL), (1.05, .10, -.2), (1.05, 2.66, -.2), (1.05, 2.66, TL), 'stein_g')
    for xa, xb, ya, yb in ((-1.05, -.60, .10, 2.66), (.60, 1.05, .10, 2.66), (-.60, .60, 2.35, 2.66)):
        RE(b, xa, ya, xb, yb, TL, 'stein_g')
    i0 = len(b.v); L_ = [(-.60, .12), (.60, .12), (.60, 2.35), (-.60, 2.35)]; b.fenster(L_, .05, 'weiss', 'glas', nx=2, ny=3); b.v[i0:] = [(x, y, z + TL + .02) for x, y, z in b.v[i0:]]
    gelaender(b, -.98, .98, .12, 1.06, -.08, 10, fries=True); marke(b, 0, .02); marke(b, HB - .02, HB)
    b = K.teil('lauf_loggia', 'lauf', breite=1.45, ebene=[-1], reihe='blg', ab=5, anteil=.55)      # Steinplatte auf Klötzchen unter den Loggien
    b.profil([(0, -.26), (.05, -.26), (.05, -.18), (.28, -.15), (.31, -.11), (.31, -.01), (0, .02)], 0, 1.45, 'stein')
    for i in range(3):
        x = (i + .5) * 1.45 / 3; b.quader(x - .07, -.25, .05, x + .07, -.16, .24, 'stein', ohne='ho')

    # Erker aus Stein mit drei Seiten (bow-window), über mehrere Geschosse; darunter ein Fuß, darüber ein Zinkdach
    EX, EV, EZ = 1.34, .82, .72                                       # halbe Breite an der Wand und vorn, Ausladung
    KANT = [((-EX, 0.), (-EV, EZ)), ((-EV, EZ), (EV, EZ)), ((EV, EZ), (EX, 0.))]

    def tafel(b, p, q, bauen):
        """Baut ein ebenes Stück mit bauen(b, Breite) und stellt es auf die Kante p-q des Grundrisses"""
        i0, l = len(b.v), math.hypot(q[0] - p[0], q[1] - p[1]); ex, ez = (q[0] - p[0]) / l, (q[1] - p[1]) / l; bauen(b, l)
        b.v[i0:] = [(p[0] + ex * (x + l / 2) - ez * z, y, p[1] + ez * (x + l / 2) + ex * z) for x, y, z in b.v[i0:]]

    def erkerwand(b, l):
        w = l / 2 - .13; y0, y1 = .80, 2.52
        RE(b, -l / 2, 0, l / 2, y0, 0, 'stein'); RE(b, -l / 2, y1, l / 2, HB, 0, 'stein'); RE(b, -l / 2, y0, -w, y1, 0, 'stein'); RE(b, w, y0, l / 2, y1, 0, 'stein')
        L = [(-w, y0), (w, y0), (w, y1), (-w, y1)]; b.laibung(L, .12, 'stein'); b.fenster(L, .09, 'weiss', 'glas', nx=2 if l > 1.2 else 1, ny=3)
        b.zug([(0, 0), (0, .03), (-.05, .03), (-.05, 0)], [(-w - .0, .16), (w, .16), (w, .62), (-w, .62)], 'stein')
        b.profil([(0, y0 - .09), (.055, y0 - .09), (.07, y0 - .06), (.07, y0 - .01), (0, y0)], -l / 2 - .02, l / 2 + .02, 'stein', enden=True); b.profil([(0, 2.66), (.05, 2.66), (.08, 2.74), (.08, 2.80), (0, 2.82)], -l / 2 - .03, l / 2 + .03, 'stein', enden=True)
    b = K.teil('erker_bow', 'erker', art='og', breite=BB, voll=1, boden=0)
    for p, q in KANT:
        tafel(b, p, q, erkerwand)
    for s in (-1, 1):
        xa, xb = sorted((s * EX, s * BB / 2)); RE(b, xa, 0, xb, HB, .0, 'stein')
    UMR = [(-EX, 0.), (-EV, EZ), (EV, EZ), (EX, 0.)]

    def ringe(b, lagen, mat, deckel=True):
        """Körper aus übereinanderliegenden Umrissen des Erkers: lagen = [(y, Maß in x, Maß in z), ...] von unten nach oben"""
        o, t = b._insel(), 0.
        for (ya, xa, za), (yb, xb, zb) in zip(lagen, lagen[1:]):
            l = math.hypot(yb - ya, (zb - za) * EZ); s = 0.
            for (px, pz), (qx, qz) in zip(UMR, UMR[1:]):
                w = math.hypot(qx - px, qz - pz)
                b.viereck((px * xa, ya, pz * za), (qx * xa, ya, qz * za), (qx * xb, yb, qz * zb), (px * xb, yb, pz * zb), mat, [(o + s, t), (o + s + w, t), (o + s + w, t + l), (o + s, t + l)]); s += w
            t += l
        if deckel:
            y, x_, z_ = lagen[-1]; b.flaeche([(px * x_, y, pz * z_) for px, pz in UMR], mat)
    b = K.teil('erker_fuss', 'erkerfuss', breite=BB); ringe(b, [(-.38, .48, .10), (-.33, .60, .36), (-.25, .80, .66), (-.18, .94, .90), (-.15, 1.0, 1.0), (-.05, 1.0, 1.0), (-.03, 1.04, 1.06), (.0, 1.04, 1.06)], 'stein')
    b = K.teil('erker_dach', 'erkerdach', breite=BB); ringe(b, [(-.02, 1.02, 1.02), (.05, 1.10, 1.14), (.14, 1.10, 1.14)], 'stein'); ringe(b, [(.14, 1.08, 1.12), (.52, .62, .06)], 'zink')

    # ---------- Erdgeschoss der Ziegelbauten: heller Haustein ----------
    TX, TY = .84, 2.72
    LTB = bogen('segment', -TX, TX, .03, 3.10, .24, n=8)
    b = K.teil('eg_bri_tuer', 'eg', art='tuer', loch=LTB, rahmen=1, breite=BB, gewicht=1, boden=1)      # Glas hinter Schmiedeeisen, Stichbogen, glasierter Fries
    b.zug([(.24, 0), (.24, .05), (.06, .07), (0, .03), (0, -.28)], offen(LTB), 'stein', zu=False); b.quader(-TX, 0, -.28, TX, .10, .22, 'fuss', ohne='hu'); eisentuer(b, TX, TY)
    b.quader(-TX, TY, -.24, TX, TY + .16, -.14, 'lack', ohne='hlr'); b.flaeche([(-TX, TY + .16, -.21), (TX, TY + .16, -.21)] + [(x, y, -.21) for x, y in LTB[2:]], 'glas')
    for i in range(7):
        x = -TX + (i + .5) * 2 * TX / 7; vstab(b, (x, TY + .16), (x, 3.10 + .20 * (1 - (x / TX) ** 2)), .024, -.200)
    agrafe(b, 3.28, 3.52, .20, .27, .10); marke(b, HEB - .02, HEB)
    nummern('eg_bri_tuer', TY + .022, -.136, ['8', '12', '19', '36'])
    LTC = [(-.62, .03), (.62, .03), (.62, 3.02), (-.62, 3.02)]
    b = K.teil('eg_bri_tuer2', 'eg', art='tuer', loch=LTC, rahmen=1, breite=BB, gewicht=.7, boden=1)     # Portal aus Ziegeln in zwei Farben, Holztür, Fliesenfries
    b.laibung(LTC, .26, 'stein', unten=False)
    for s in (-1, 1):
        for i in range(10):
            xa, xb = sorted((s * .616, s * 1.02)); b.quader(xa, .30 * i, -.02, xb, .30 * (i + 1), .06, 'z_ocker' if i % 2 else 'z_rot', ohne='hou')
    b.quader(-1.02, 3.0, -.02, 1.02, 3.38, .06, 'z_rot', ohne='ho'); RE(b, -.80, 3.08, .80, 3.30, .064, 'g_tuerkis'); b.profil([(0, 3.38), (.10, 3.38), (.14, 3.42), (.14, 3.50), (0, 3.54)], -1.10, 1.10, 'stein', enden=True)
    RE(b, -.64, .10, .64, 3.04, -.235, 'dunkel'); RE(b, -.62, .12, .62, 2.44, -.20, 'tuer'); b.quader(-.62, 2.44, -.21, .62, 2.58, -.15, 'lack', ohne='hlr'); RE(b, -.62, 2.58, .62, 3.02, -.22, 'glas'); b.quader(-.75, 0, -.26, .75, .12, .24, 'fuss', ohne='hu')
    b.quader(-.03, .12, -.20, .03, 2.44, -.18, 'lack', ohne='hou'); marke(b, HEB - .02, HEB)
    nummern('eg_bri_tuer2', 2.452, -.146, ['3', '11', '24', '47'])
    LFB = [(-WB / 2, 1.10), (WB / 2, 1.10), (WB / 2, 3.05), (-WB / 2, 3.05)]
    b = K.teil('eg_bri_fenster', 'eg', art='fenster', loch=LFB, rahmen=1, breite=BB, gewicht=5, boden=1, sitz=.7)
    b.zug([(.13, 0), (.13, .03), (0, .03), (0, -.20)], offen(LFB), 'stein', zu=False); bank(b, WB / 2, 1.10, aus=.09, h=.12, ueber=.18); b.fenster(LFB, .16, 'weiss', 'glas', nx=3, ny=2)
    for s in (-1, 0, 1):
        xa, xb = s * WB / 3 - WB / 6 + .04, s * WB / 3 + WB / 6 - .04; FE(b, xa, 1.15, xb, 2.055, -.186, 'p_glas', .06 + .4 * (s + 1), 0, xb - xa, 1.10)
    gelaender(b, -WB / 2, WB / 2, 1.12, 1.62, -.045, 8, zier=False); agrafe(b, 3.02, 3.30, .18, .24, .06); marke(b, 0, .02); marke(b, HEB - .02, HEB); ERSATZ['eg_bri_fenster'] = {'p_glas': 'gl_tuell'}

    b = K.teil('sims_bri', 'sims', breite=1.45)          # Hauptgesims: Betonplatte auf Ziegelkonsolen, um 1910
    b.profil([(0, -.33), (.03, -.33), (.03, -.275), (.0, -.275)], 0, 1.45, 'stein_g'); b.profil([(0, -.13), (.40, -.11), (.44, -.08), (.44, 0)], 0, 1.45, 'stein_g'); b.viereck((0, 0, .44), (1.45, 0, .44), (1.45, .04, 0), (0, .04, 0), 'zink')     # bleibt über den Stürzen der Fenster darunter (bis 2,72 m)
    for w_, gegen in (('r', 'z_ocker'), ('o', 'z_rot')):
        b = K.teil('krone_bri_' + w_, 'krone', breite=1.45, reihen=1, rundum=1, waende=['brique' if w_ == 'r' else 'ocre'])
        for i in range(4):
            x = (i + .5) * 1.45 / 4; b.quader(x - .11, -.265, 0, x + .11, -.195, .106, gegen, ohne='ho'); b.quader(x - .11, -.195, 0, x + .11, -.12, .206, gegen, ohne='ho')
        b = K.teil('band_bri_' + w_, 'band', breite=BB, waende=['brique' if w_ == 'r' else 'ocre'])       # Gurt: drei Lagen Ziegel in der Gegenfarbe zwischen zwei Steinleisten
        b.profil([(0, -.14), (.04, -.14), (.04, -.08), (.018, -.08)], 0, BB, 'stein_g'); RE(b, 0, -.08, BB, .14, .018, gegen); b.profil([(.018, .14), (.06, .14), (.06, .20), (0, .22)], 0, BB, 'stein_g')
    b = K.teil('dg_lukarne', 'dg', loch=FREI, sitz=SD, gewicht=2, dachton=1); lukarne(b)
    b = K.teil('dg_lukarne_b', 'dg', loch=FREI, sitz=SD, gewicht=2, dachton=1); lukarne_b(b)


# ---------- Teile für beide Sätze ----------
sockelstein('sockelstein')
b = K.teil('sockel', 'sockel', breite=1.5, boden=1)     # oben abgeschrägt, an Türen und Hausecken mit geschlossenem Ende
b.profil([(0, 0), (.07, 0), (.07, .50), (.035, .58), (0, .60)], 0, 1.5, 'sockelstein', enden=True)

# Leben hinter den Fenstern: hängt in der Fensternische hinter den Sprossen und vor dem Glas (bei -19 cm); dehnen: das System legt jedes Stück genau so in die Wand wie das Fenster davor
for name, anteil, x1, y0, z, stoff in (('anbau_store', .12, .74, 1.62, -.1875, 'store'), ('anbau_store_t', .07, .74, .80, -.188, 'store'), ('anbau_gardine', .30, .74, .0, -.186, 'gardine'), ('anbau_gardine_h', .16, -.08, .0, -.1865, 'gardine')):
    b = K.teil(name, 'anbau', platz='mitte', dehnen=1, anteil=anteil, geschosse='og', loch=NISCHE); RE(b, -.74, y0, x1, 2.75, z, stoff)

b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.34)     # Fallrohr aus Zink, unten ein Stück Gusseisen mit Muffe; das Teil wird auf Wandhöhe gedehnt (drei- bis sechsmal), darum hier so niedrig
b.dreh([(.05, .30), (.05, 3.0)], 0, .085, 8, 'zink'); b.dreh([(.062, 0), (.062, .30), (.076, .30), (.076, .325), (.05, .325)], 0, .085, 8, 'guss')
for y in (.62, 1.22, 1.82, 2.42, 2.92):
    b.quader(-.062, y, .02, .062, y + .008, .15, 'zink', ohne='h')

# Kaminwände: zwei freie auf der Dachfläche, zwei lange genau auf der Brandwand zwischen zwei Häusern (x quer zu ihr, y = 0 auf ihrer Oberkante); welche passt, entscheidet das System
b = K.teil('dach_kamin_a', 'dach', art='kamin', gewicht=1); kaminwand(b, .54, -1.5, 1.75, 2.2, 6)
b = K.teil('dach_kamin_b', 'dach', art='kamin', gewicht=1.4); kaminwand(b, .50, -1.5, 1.35, 1.3, 4, rohr=1, mat='kaminziegel')
b = K.teil('dach_kaminwand', 'dach', art='kamin', brandwand=1); kaminwand(b, .52, -1.0, 1.55, 5.6, 17, mat='kaminziegel')
b = K.teil('dach_kaminwand_k', 'dach', art='kamin', brandwand=1); kaminwand(b, .50, -1.0, 1.25, 2.8, 8)

b = K.teil('dach_muster', 'dach')     # Musterblatt: wird mitgebacken, aber nicht aufgestellt
for name, (x0, y0, w, h) in MUSTER.items():
    b.viereck((x0, y0, 0), (x0 + w, y0, 0), (x0 + w, y0 + h, 0), (x0, y0 + h, 0), name, [(0, 0), (w, 0), (w, h), (0, h)])
for name, _, tausch, _ in KOPIEN:
    assert all(m in MUSTER for m in tausch.values()), name
assert all(m in MUSTER for t in ERSATZ.values() for m in t.values()) and {t.name for t in K.teile} >= set(ERSATZ) | {v for _, v, _, _ in KOPIEN}
for t in K.teile:     # jeder Platzhalter muss ersetzt werden
    if t.name != 'dach_muster':
        fehlt = {n for n in PLATZ if any(m == K.mats[n]['i'] for _, m, _ in t.f)} - set(ERSATZ.get(t.name, {}))
        assert not fehlt, (t.name, fehlt)

def steine_gleich(lin):
    """Trennt Steine und Fugen (Fuge: hell und fast grau), sucht zusammenhängende Steine und rückt jeden auf den mittleren Farbton, mit 6 % Streuung"""
    n = lin.shape[0]; l = lin.mean(2); stein = ~((lin.max(2) / np.maximum(lin.min(2), .001) < 2.6) & (l > .165))
    kern = stein.copy()
    for achse, d in ((0, 1), (0, -1), (1, 1), (1, -1), (0, 2), (0, -2)):
        kern &= np.roll(stein, d, achse)                                    # schmale Brücken über die Fuge trennen
    nr = np.where(kern, np.arange(1, n * n + 1).reshape(n, n), 0)
    for _ in range(400):                                                    # größte Nummer breitet sich im Stein aus
        alt = nr
        for achse, d in ((1, 1), (1, -1), (0, 1), (0, -1)):
            nr = np.where(kern, np.maximum(nr, np.roll(nr, d, achse)), 0)
        if (alt == nr).all():
            break
    for _ in range(4):                                                      # zurück bis an den Rand des Steins
        for achse, d in ((1, 1), (1, -1), (0, 1), (0, -1)):
            nr = np.where(stein & (nr == 0), np.roll(nr, d, achse), nr)
    _, nr = np.unique(nr, return_inverse=True); nr = nr.reshape(n, n); z = np.bincount(nr.ravel()); gross = (z > 150) & (np.arange(len(z)) > 0)
    m = np.stack([np.bincount(nr.ravel(), lin[:, :, i].ravel()) / z for i in range(3)], 1); mitte = np.median(m[gross], 0)
    ziel = mitte * np.exp(np.random.default_rng(3).normal(0, .06, len(z)))[:, None] * (m / mitte / (m.mean(1) / mitte.mean())[:, None]) ** .2
    f = np.where(gross[:, None], ziel / np.maximum(m, .005), 1.)
    streu = np.sqrt(np.maximum(np.bincount(nr.ravel(), (l ** 2).ravel()) / z - (np.bincount(nr.ravel(), l.ravel()) / z) ** 2, 0)) / np.maximum(m.mean(1), .005)
    ruhe = np.where(gross, np.minimum(1, .16 / np.maximum(streu, .01)), 1.)[nr][:, :, None]        # ausgebrochene Steine glätten
    lin = np.where(stein[:, :, None], m[nr] * (1 - ruhe) + lin * ruhe, lin * .58)                  # Fugen grau statt weiß: auf Entfernung wäre die Wand sonst rosa
    return np.clip(lin * f[nr], 0, 1)


def kachel(schluessel, tex, breite, hell=None, farbe=(1, 1, 1), orm=False, n=1024, nn=None, fugen=None, kontrast=1., quer=False, ruhig=0., relief=1., gleich=False, bunt=1.):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (paris_k_<schlüssel>), mit Farbstich und auf Wunsch mit Bandfugen:
    fugen = (Schichthöhe, Fugenbreite, Tiefe) in Metern zieht waagrechte Nuten ins Bild und ins Relief (refends des Sockelgeschosses).
    quer: das Foto ist doppelt so breit wie hoch (2:1); es wird zweimal übereinandergelegt, sonst wären die Ziegel doppelt so hoch wie in Wirklichkeit.
    ruhig (0 bis 1): gleicht die Helligkeit über je zwei Ziegel hinweg an, damit sich keine dunklen Einzelsteine im Raster wiederholen. relief: Stärke der Unebenheiten.
    gleich: jeder Stein bekommt Farbe und Helligkeit des mittleren Steins (mit etwas Zufall): schwarze Einzelsteine wiederholten sich sonst über die ganze Wand"""
    if REGELN or PROBE:
        return
    def hol(karte, daten, m=n):
        p = K._tex(tex, karte)
        if not p:
            return None
        x = lade(p, m, daten)[:, :, :3]
        if quer:
            h = x.reshape(m // 2, 2, m, 3).mean(1)
            x = np.concatenate([h, h], 0)
        return x
    lin = von_srgb(hol('color', False))
    if ruhig:
        l = lin.mean(2)
        for achse, m in ((1, n // 14), (0, n // 40)):      # gleitendes Mittel, läuft über den Bildrand weiter
            l = sum(np.roll(l, d, achse) for d in range(-m, m + 1)) / (2 * m + 1)
        lin = lin * np.clip((lin.mean() / np.maximum(l, .01)) ** ruhig, .6, 2.2)[:, :, None]
    if gleich:
        lin = steine_gleich(lin)
    if bunt < 1:      # gelbe Flechten und weiße Spritzer eines Fotos wiederholten sich je Kachel: zum Grau der Fläche hin, Lichter kappen
        l = lin.mean(2, keepdims=True); mt = lin.reshape(-1, 3).mean(0); k_ = np.minimum(l, np.percentile(l, 88)); lin = (k_ * mt / mt.mean()) * (1 - bunt) + lin / np.maximum(l, .001) * k_ * bunt
    if hell:
        mit = np.maximum(lin.reshape(-1, 3).mean(0), .02)
        lin = (lin / mit) ** kontrast * hell
    lin = lin * np.array(farbe, np.float32)
    nm = hol('normal', True, nn or n)
    if nm is not None and relief != 1:
        v = nm * 2 - 1; v[:, :, :2] *= relief; nm = v / np.linalg.norm(v, axis=2, keepdims=True) * .5 + .5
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


def rausch(n, sx, sy, saat):
    """Weiches Rauschen (n x n, Mittel 0, Streuung 1), das ohne Naht an sich selbst anschließt; sx, sy = Weichheit in Bildpunkten quer und hoch"""
    f = np.fft.rfft2(np.random.default_rng(saat).normal(size=(n, n)))
    kx, ky = np.fft.rfftfreq(n)[None, :], np.fft.fftfreq(n)[:, None]
    a_ = np.fft.irfft2(f * np.exp(-2 * math.pi ** 2 * ((kx * sx) ** 2 + (ky * sy) ** 2)), (n, n))
    return ((a_ - a_.mean()) / a_.std()).astype(np.float32)


def eigene_kachel(schluessel, lin, hoehe, breite, rau, ao):
    """Schreibt eine gerechnete Kachel: Farbe (linear), Relief aus der Höhe in Metern, Glanz und Verschattung"""
    n = lin.shape[0]; c = nach_srgb(np.clip(lin, 0, 1)); d = 'paris_k_' + schluessel; st = breite / n
    gx, gy = [(np.roll(hoehe, -1, a_) - np.roll(hoehe, 1, a_)) / (2 * st) for a_ in (1, 0)]
    nm = np.stack([-gx, -gy, np.ones_like(gx)], 2); nm /= np.linalg.norm(nm, axis=2, keepdims=True)
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88); schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86); schreibe(os.path.join(K.aus, d + '_n.webp'), nm * .5 + .5, 92)
    schreibe(os.path.join(K.aus, d + '_orm.webp'), np.stack([np.clip(ao, 0, 1), np.clip(rau, .05, 1), np.zeros_like(rau)], 2), 90)
    K.kacheln[schluessel] = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'n': d + '_n.webp', 'orm': d + '_orm.webp', 'breite': breite}


def zinkdach(schluessel, breite=5.2, bahnen=8, n=1024):
    """Zinkdach mit Leistendeckung (tasseaux): glatte Bleche von 65 cm x 2,6 m, jedes mit eigenem Ton, feine Regenfahnen, unter jedem Querfalz etwas heller Zinkstaub.
    Kein Zinkfoto: dessen Kristallblumen sind handgroß und lassen ein ganzes Dach aussehen wie Tarnstoff. Die Bahnen laufen im Bild senkrecht: auf dem Dach von der Traufe zum First"""
    if REGELN or PROBE:
        return
    m = n / breite; u = v = (np.arange(n) + .5) / m; wb = breite / bahnen; hl = breite / 2
    d = np.abs((u / wb + .5) % 1 - .5) * wb                               # Abstand zur nächsten Leiste (sie sitzen bei 0, wb, 2 wb ...)
    leiste, schatten = np.clip(1 - d / .026, 0, 1), np.clip(1 - np.abs(d - .046) / .026, 0, 1)
    rund = np.sqrt(np.clip(1 - (d / .030) ** 2, 0, 1)) * .03
    bahn = np.floor(u / wb).astype(int) % bahnen                          # das Blech zwischen zwei Leisten
    ton, ab = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32); r_ = np.random.default_rng(7)
    for s in range(bahnen):
        w = (v - (s * 1.13 + .3 * r_.random()) % hl) % breite; t0, t1 = r_.normal(0, .024, 2)      # zwei Bleche je Bahn, von Bahn zu Bahn versetzt
        ton[:, bahn == s] = np.where(w < hl, t0, t1)[:, None]; ab[:, bahn == s] = (w % hl)[:, None]      # Höhe über dem Querfalz
    frei = 1 - np.clip(1 - (d - .022) / .012, 0, 1)[None, :]               # der Falz endet an der Leiste
    strich = (ab < .010) * frei; unter = np.exp(-(hl - ab) / .10) * frei   # unter dem Falz des Blechs darüber
    fahne = np.clip(rausch(n, .009 * m, .55 * m, 3) - .5, 0, 3); wolke = rausch(n, .22 * m, .5 * m, 5); korn = rausch(n, .8, .8, 9)
    l = .80 * (1 + ton + .026 * wolke + .008 * korn - .055 * fahne) * (1 + .10 * leiste - .26 * schatten)[None, :] * (1 - .34 * strich) * (1 + .05 * unter)
    warm = .012 * rausch(n, .30 * m, .8 * m, 11) + ton * .25              # ältere Bleche eine Spur wärmer
    lin = l[:, :, None] * np.stack([1 + warm, np.ones_like(warm), 1 - warm], 2)
    eigene_kachel(schluessel, lin, rund[None, :] * 1. - .004 * strich + .0012 * wolke, breite, .42 + .22 * schatten[None, :] + .03 * wolke + .04 * fahne, (1 - .35 * schatten)[None, :] * (1 - .25 * strich))


def plattziegel(schluessel, breite=2.04, spalten=12, reihen=18, n=1024):
    """Handgestrichene Plattziegel (tuiles plates de Bourgogne): 17 cm breit, 11 cm sichtbar, im halben Verband. Jeder Ziegel mit eigenem Braun, die Unterkante wirft einen Schatten auf die Reihe darunter"""
    if REGELN or PROBE:
        return
    m = n / breite; r_ = np.random.default_rng(4); b, h = n / spalten, n / reihen
    x, y = np.meshgrid(np.arange(n) + .5, np.arange(n) + .5)
    x = x + 1.0 * rausch(n, 14, 14, 21); y = y + .9 * rausch(n, 20, 5, 22)     # von Hand gestrichen: keine Kante ist ganz gerade
    z = np.floor(y / h).astype(int) % reihen; xs = x / b + .5 * (z % 2); s = np.floor(xs).astype(int) % spalten; fx, fy = xs % 1, (y / h) % 1      # fy = 0 an der Unterkante
    sorte, hell, schief = r_.random((reihen, spalten))[z, s], np.exp(r_.normal(0, .13, (reihen, spalten)))[z, s], r_.normal(0, .0016, (reihen, spalten))[z, s]
    farben = np.array([(.44, .245, .155), (.34, .215, .160), (.46, .300, .210), (.35, .225, .155), (.41, .220, .135)], np.float32)
    c = farben[np.minimum((sorte * 5).astype(int), 4)] * hell[:, :, None]
    c = c * (1 + .07 * rausch(n, 1.2, 1.2, 23) + .10 * rausch(n, 14, 10, 24))[:, :, None]
    moos = np.clip(rausch(n, 7, 5, 25) + .7 * rausch(n, 60, 50, 26) - 1.9, 0, 1)[:, :, None]; c = c * (1 - .5 * moos) + np.array((.20, .19, .13)) * .5 * moos     # Flechten nur vereinzelt
    kante = np.clip(1 - fy * h / 3.2, 0, 1); fuge = np.clip(1 - np.minimum(fx, 1 - fx) * b / 2.0, 0, 1)
    oben = np.clip((fy - .86) / .14, 0, 1)                                 # Schatten der Reihe darüber
    ao = (1 - .60 * kante) * (1 - .50 * fuge) * (1 - .34 * oben)
    hoehe = .011 * (1 - fy) * (1 - kante) + schief * (fx - .5) * 4 - .004 * fuge + .0004 * rausch(n, 2, 2, 27)
    c = c * ao[:, :, None]; c = c * np.array((.52, .375, .29), np.float32) / c.reshape(-1, 3).mean(0)      # heller als in Wirklichkeit: die graue Dachfarbe des Hauses dunkelt es ab
    eigene_kachel(schluessel, c, hoehe, breite, np.full((n, n), .86, np.float32), .5 + .5 * ao)


# ---------- Platzhalter und Kopien: nach dem Backen zeigen Schild, Auslage, Tuch, Fensterladen und Nummer auf ein Feld des Musterblatts ----------
def felder_lesen(ob, attribut, breite):
    a_ = np.empty(len(ob.data.loops) * breite, np.float32)
    ob.data.attributes[attribut].data.foreach_get('vector', a_)
    return a_.reshape(-1, breite)


def lokal(me):
    """Ort jeder Ecke im Raum ihres Teils als Zahl am Netz: die Materialien lesen ihn beim Backen im Verbund (und an Kopien den Ort auf dem Musterblatt)"""
    if 'lokal' not in me.attributes:
        co, vi = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loops), np.int32)
        me.vertices.foreach_get('co', co); me.loops.foreach_get('vertex_index', vi)
        me.attributes.new('lokal', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', co.reshape(-1, 3)[vi].ravel())


OBJEKT = K._objekt


def objekt(b, versatz):
    """Wie Bausatz._objekt; merkt sich dazu die Abwicklung in Metern (Lage auf dem Feld des Musterblatts), bevor Blender sie packt"""
    ob = OBJEKT(b, versatz); me = ob.data
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv)
    me.attributes.new('mass', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', np.pad(uv.reshape(-1, 2), ((0, 0), (0, 1))).ravel())
    return ob


K._objekt = objekt
NAMEN = list(K.mats)


def tausche(ob, plan, felder=None):
    """plan: {Platzhalter: Feld}. felder: {Feld: (Ursprung, Schritt je Meter quer, je Meter hoch)} im Atlas; ohne Angabe nur das Material (Probebild)"""
    me = ob.data; lokal(me)
    if not plan:
        return
    mass, ort = felder_lesen(ob, 'mass', 3)[:, :2], felder_lesen(ob, 'lokal', 3)
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    for p in me.polygons:
        ziel = plan.get(NAMEN[p.material_index])
        if not ziel:
            continue
        x0, y0, w, h = MUSTER[ziel]; l = slice(p.loop_start, p.loop_start + p.loop_total); st = mass[l]
        assert st.min() > -.002 and st[:, 0].max() < w + .002 and st[:, 1].max() < h + .002, (ob.name, ziel, st)
        ort[l] = np.stack([x0 + st[:, 0], st[:, 0] * 0, y0 + st[:, 1]], 1)
        if felder:
            o, du, dv = felder[ziel]; uv[l] = o + st[:, :1] * du + st[:, 1:] * dv
        p.material_index = K.mats[ziel]['i']
    me.attributes['lokal'].data.foreach_set('vector', ort.ravel()); me.uv_layers.active.data.foreach_set('uv', uv.ravel())


def aufstellen():
    """Nach dem Backen der Nahbilder: liest die Lage der Musterfelder im Atlas, stellt die Kopien auf und nimmt das Musterblatt heraus"""
    mu = next(t for t in K.teile if t.name == 'dach_muster'); me = mu.ob.data; mass = felder_lesen(mu.ob, 'mass', 3)[:, :2]
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); felder = {}
    for p in me.polygons:
        n = NAMEN[p.material_index]; _, _, w, h = MUSTER[n]; l = range(p.loop_start, p.loop_start + p.loop_total)
        an = lambda s, t: uv[min(l, key=lambda i: abs(mass[i][0] - s) + abs(mass[i][1] - t))].copy()
        o = an(0, 0); felder[n] = (o, (an(w, 0) - o) / w, (an(0, h) - o) / h)
    nach, neu = {t.name: t for t in K.teile}, []
    start = max(t.ob.location.x + t.hi[0] for t in K.teile) + 20.      # hinter allen Teilen: breite belegen mehrere Plätze zu 9 m
    for i, (name, vorlage, plan, anders) in enumerate(KOPIEN):
        v = nach[vorlage]; k = rampe.Bau(K, name, v.rolle, {**v.meta, **anders}); k.v, k.f, k.lo, k.hi = v.v, v.f, v.lo, v.hi
        k.ob = v.ob.copy(); k.ob.data = v.ob.data.copy(); k.ob.name = name; x = start + i * 9.; k.ob.location = (x, 0, 0); K.sc.collection.objects.link(k.ob); K._wand(k, x, k.lo, k.hi)
        tausche(k.ob, plan, felder); neu.append(k)
    for t in K.teile:
        tausche(t.ob, ERSATZ.get(t.name, {}), felder)
    K.teile[:] = sorted([t for t in K.teile if t is not mu] + neu, key=lambda t: -(t.hi[1] - t.lo[1]))     # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    bpy.context.view_layer.update()


TUCH = [n for n in MUSTER if n.startswith('t_')] + ['gestaenge']


def fern_gitter(obs, kopien):
    """Nur für die flache Fernstufe. Freistehende Gitterstäbe zerfallen dort (hartes Ausstanzen) in schwarze Punkte: der durchlaufende Balkon bekommt ein grobes Gitter,
    und jedes Fenster dahinter bekommt es fest ins Bild. Ausgefahrene Markisen lägen als leeres Brett auf dem Schaufenster: Tuch und Arme fallen weg, der Name auf dem Volant rückt auf den Fries darüber"""
    nach = {b.ob: b for b in K.teile}
    def nur(me, namen, weg):   # Flächen aus diesen Materialien wegnehmen (weg) oder als einzige behalten
        bm = bmesh.new(); bm.from_mesh(me); i = {K.mats[n]['i'] for n in namen}
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index in i) == weg], context='FACES'); bm.to_mesh(me); bm.free()
    def grob(b, me):   # feine Schnörkel fallen beim Ausstanzen weg, kräftige Stäbe und Handläufe bleiben auch in halber Bildgröße stehen
        i = K.mats['eisen']['i']; p = [me.vertices[v].co for f in me.polygons if f.material_index == i for v in f.vertices]
        if not p:
            return
        y, z0, z1, br = min(q.y for q in p), min(q.z for q in p), max(q.z for q in p), b.meta['breite']; nur(me, ['eisen'], True); bm = bmesh.new(); bm.from_mesh(me); n = round(br / .16)
        for xa, za, xb, zb in [(0, z1 - .075, br, z1), (0, z0, br, z0 + .05), (0, z1 - .185, br, z1 - .145)] + [((k + .5) * br / n - .026, z0, (k + .5) * br / n + .026, z1) for k in range(n)]:
            f = bm.faces.new([bm.verts.new(q) for q in ((xa, y, za), (xb, y, za), (xb, y, zb), (xa, y, zb))]); f.material_index = i
        bm.to_mesh(me); bm.free()
    neu, lauf = [], {b.meta['reihe']: b for b in K.teile if b.rolle == 'lauf' and b.meta.get('reihe') and any(m == K.mats['eisen']['i'] for _, m, _ in b.f)}
    for o, c in zip(obs, kopien):
        b = nach[o]
        if b.rolle == 'lauf':
            grob(b, c.data)
        elif b.rolle == 'og' and b.meta.get('familie') in lauf:
            l = lauf[b.meta['familie']]
            g = l.ob.copy(); g.data = l.ob.data.copy(); lokal(g.data); nur(g.data, ['eisen'], False); K.sc.collection.objects.link(g); g.location = c.location
            for v in g.data.vertices:
                v.co.x = b.lo[0] + v.co.x / l.meta['breite'] * (b.hi[0] - b.lo[0])
            neu.append(g)
        elif b.meta.get('art') == 'laden':
            nur(c.data, TUCH, True)
            for p in c.data.polygons:
                if NAMEN[p.material_index].startswith('s_'):
                    for v in p.vertices:
                        q = c.data.vertices[v].co
                        if q.y < -1:
                            q.y = -.118; q.z += .905
    return neu


def ortswechsel():
    """Alle Materialien lesen ihren Ort aus der Zahl `lokal` statt vom Objekt; liefert, was zum Zurückstellen nötig ist"""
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
    return um


NAH = []


def backe_verbunden(art, bild, proben, obs, aktiv=None, rand=8, **kw):
    """Blender backt gewählte Objekte eines nach dem anderen und richtet dafür jedes Mal die ganze Szene neu ein: bei über 40 Teilen kostet das
    ein Vielfaches der Rechenzeit. Darum backen hier alle Teile als ein verbundenes Abbild in einem Zug; die Abwicklung ist dieselbe, das Ergebnis auch"""
    for o in bpy.context.selected_objects:
        o.select_set(False)
    kopien = []
    for o in obs:
        c = o.copy(); c.data = o.data.copy(); lokal(c.data); K.sc.collection.objects.link(c); kopien.append(c)
        o.hide_render = True
    if aktiv is not None:   # flache Fernstufe
        kopien += fern_gitter(obs, kopien)
    for c in kopien:
        c.select_set(True)
    bpy.context.view_layer.objects.active = kopien[0]
    bpy.ops.object.join()
    ein = bpy.context.view_layer.objects.active; um = ortswechsel()
    try:
        BACKE(art, bild, proben, [ein], aktiv=aktiv, rand=rand, **kw)   # auch die flache Fernstufe (von allen Teilen auf ein Viereck je Teil) geht so in einem Zug
    finally:
        for t, von, zu in um:
            t.links.new(t.nodes[von].outputs['Object'], t.nodes[zu[0]].inputs[zu[1]])
        me = ein.data
        bpy.data.objects.remove(ein); bpy.data.meshes.remove(me)
        for o in obs:
            o.hide_render = False
    if aktiv is None:
        NAH.append(art)
        if len(NAH) == 5:   # Farbe, Rauheit, Relief, Schatten und Glas sind im Atlas: jetzt die Kopien
            aufstellen()


RAND = []


def maske(flache, fo, F, weit):
    """Merkt sich, wo gestrichenes Holz (1) an Ungefärbtes (0) stößt. Das weichgezeichnete Bild läuft dort durch .5 und hieße Wandfarbe: jede Scheibe bekäme einen weißen Rand"""
    m = MASKE(flache, fo, F, weit)
    dick = lambda x: x | np.roll(x, 1, 0) | np.roll(x, -1, 0) | np.roll(x, 1, 1) | np.roll(x, -1, 1)
    RAND.append(dick(m > .75) & dick(m < .25)); return m


def saum(a_, da, n=32):
    if RAND:   # nur das Farbbild kommt gleich nach der Maske
        a_ = a_ * (1 - .72 * RAND.pop())[:, :, None]
    return SAUM(a_, da, n)

def probe(pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander: zum Prüfen von Form und Farbe, ohne zu backen"""
    sc = K.sc
    nach = {t.name: t for t in K.teile}; plaene = {**{n: ERSATZ.get(n, {}) for n in nach}, **{n: tx for n, _, tx, _ in KOPIEN}}
    teile = [t for t in K.teile if not nur or t.name in nur]; namen = [t.name for t in teile]
    for n, v, _, _ in KOPIEN:
        if nur and n in nur:
            teile.append(nach[v]); namen.append(n)
    gr = [t.grenzen() for t in teile]
    cw = max(hi[0] - lo[0] + (hi[2] - lo[2]) * .5 for lo, hi in gr) + .35
    ch = max(hi[1] - lo[1] for lo, hi in gr) + .55
    sp = max(1, math.ceil(math.sqrt(len(teile) * ch / cw * 16 / 9)))
    obs = []
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0); obs.append(ob); tausche(ob, plaene[namen[i]])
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
    print('Probe:', pfad, ' '.join('%d:%s' % z for z in enumerate(namen)))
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
            flach += (hi[0] - lo[0]) * (hi[1] - lo[1]) * (1 + sum(v == t.name for _, v, _, _ in KOPIEN))
        print('  %-18s %6.1f m2  gewichtet %5.1f  %4d Dreiecke  Kasten %.2f x %.2f x %.2f' % (t.name, roh_, gew, sum(len(f[0]) - 2 for f in t.f), hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('Gewichtete Fläche zusammen %.1f m2: bei 62 %% Füllung %.0f Punkte je Meter im 2048er Atlas; flach %.0f m2: etwa %.0f Punkte je Meter' % (ges, 2048 * math.sqrt(.62 / ges), flach, 2048 * math.sqrt(.72 / flach)))
    print('Dreiecke zusammen', sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile), 'in', len(K.teile), 'Teilen')


# ---------- Kacheln ----------
kachel('quader', 'sandstone_blocks_08', 2.4, hell=.82)                                      # glatter Kalksteinquader mit feinen Fugen
kachel('refends', 'sandstone_blocks_08', 2.4, hell=.80, fugen=(.48, .05, .022))             # derselbe Stein mit Bandfugen fürs Sockelgeschoss: genau auf den fünf Lagerfugen des Fotos
kachel('putz', 'Plaster001', 1.1, hell=.84, nn=512, relief=.5)                               # glatter gestrichener Putz der Altbauten und Brandwände
zinkdach('zink')
kachel('schieferdach', 'grey_roof_tiles_02', 1.5, hell=.23, farbe=(.90, 1., 1.13), nn=512, bunt=.35, ruhig=.85)     # Schiefer; dunkel wird er erst mit der Dachfarbe
if SATZ == 'b':
    kachel('brique', 'Bricks101', 1.7, hell=1., farbe=(.76, .365, .25), nn=512, ruhig=.35, gleich=True)              # roter Ziegel, Schichthöhe 7,1 cm
    kachel('ocre', 'Bricks105', 2.4, hell=1., farbe=(.87, .655, .47), nn=512, quer=True)      # heller ockergelber Ziegel (brique de Vaugirard)
    plattziegel('platt')

# ---------- Regeln ----------
CREME = ['#f2e2c8', '#eddec3', '#e5d5ba', '#dacab0', '#cebfa6', '#bfb19a', '#e9d6b2', '#ddc9a6', '#cabda8', '#f0e0bf', '#f0d9ba', '#ead2b2', '#f7e8cf', '#b4a690', '#ead2ae']     # Pariser Kalkstein: frisch gewaschen fast weißblond, honigfarben, rußgrau
LACK_F = ['#1b2c49', '#1f3d2d', '#4c161b', '#1b1d20', '#2b4058', '#1c4144', '#3a281c', '#58191a', '#223152', '#24382b', '#33302b',   # Tore und Ladenfronten: Nachtblau, Flaschengrün, Bordeaux, Schwarz
          '#4f6675', '#5d6f61', '#7d6e54', '#385854', '#7d2a22', '#8a8577', '#8a4e28']                                                 # heller und seltener: Graublau, Salbei, Eiche, Petrol, Ochsenblut, Steingrau, Nussbaum
ZINK_F = ['#adb3b6', '#b7bbbc', '#a4abb0', '#b0b4b3', '#bcc0c1', '#a8b0b5']                                                           # verwittertes Zink: fast farbloses Grau (drei Fotos: Farbton um 200, Sättigung 3 bis 6 %)
SCHIEFER_F = ['#969ca3', '#8b929a', '#9ea1a5']
ZIEGEL_F = ['#b8b5b2', '#c2bcb5', '#aaa7a4', '#bdb4ac']      # fast grau: das Braun steckt im Ziegelbild, die Gaubendächer nehmen diese Farbe an und bleiben Zink
ohne = {'abplatzen': 0, 'mauer': 'quader'}      # Haustein und Ziegel blättern nicht ab; wo doch eine Unterlage durchscheint, ist sie Stein
REFENDS = {'name': 'refends', 'kachel': 'refends', 'nur': 'eg', 'feucht': .5, 'algen': .1, 'flecken': .4, **ohne}
PUTZ_BW = {'name': 'putzeg', 'kachel': 'putz', 'nur': 'eg', 'feucht': .4, 'algen': .1, 'flecken': .7, **ohne}
MANS = {'form': 'mansarde', 'neigung': 13, 'ueberstand': .05, 'kachel': 'zink', 'farben': ZINK_F, 'blech': 1, 'kamine': .45, 'brandmauer': .4, 'flecken': .25, 'flechten': 0,
        'kacheln': [{'kachel': 'schieferdach', 'gewicht': .3, 'farben': SCHIEFER_F, 'blech': 0}]}      # etwa jede vierte Mansarde ist verschiefert

REGELN_P = {   # Haussmann
    'feld': [2.5, 3.3], 'geschoss': HG, 'erdgeschoss': HE, 'rand': .30,
    'wand': {'name': 'quader', 'kachel': 'quader', 'feucht': .3, 'algen': .04, 'flecken': .32, 'laufspuren': .15, 'eg': 'refends', 'egAnteil': 1, **ohne, 'gewicht': 3},
    'waende': [REFENDS, PUTZ_BW, {'name': 'glatt', 'kachel': 'putz', 'familien': ['c'], 'gewicht': 1, 'farben': ['#eddfc6', '#e4d6be', '#ead9b9', '#d7c9b3', '#e0d0b5'], 'feucht': .3, 'algen': .05, 'flecken': .5, 'laufspuren': .15, 'eg': 'refends', 'egAnteil': .7, **ohne}],
    'brandwand': {'art': 'putzeg', 'farbe': '#bdb5a4'},
    'farben': {'wand': CREME, 'akzent': LACK_F},
    'dach': MANS,
    'haus': {'breite': [13, 22], 'traufsprung': .45},   # eine Bauflucht, ein Hauptgesims: die Traufen springen kaum
    'balkon': 0, 'edel': 0, 'band': 1, 'baender': 'alle', 'dg': 1, 'krone': 1, 'symmetrie': .25, 'streuung': .1,
    'tueren': {'abstand': 17, 'mitte': .6, 'wand': 5.0}, 'hof': {'fenster': .8}, 'eckschnitt': {'anteil': .8, 'breite': [3.2, 4.2]},
}
STEIL = lambda *w: {'form': 'sattel', 'neigung': 42, 'ueberstand': .14, 'kachel': 'zink', 'farben': ZINK_F, 'blech': 1, 'kamine': 1.1, 'brandmauer': .3, 'flecken': .3, 'flechten': .1,
                    'kacheln': [{'kachel': 'platt', 'gewicht': .9, 'farben': ZIEGEL_F, 'blech': 0}, {'kachel': 'schieferdach', 'gewicht': .6, 'farben': SCHIEFER_F, 'blech': 0}],
                    'gauben': {'anteil': .75, 'abstand': 2.7, 'hoch': .2}}
REGELN_ALT = {   # ältere Putzhäuser
    'feld': [1.95, 2.6], 'geschoss': HA, 'erdgeschoss': HEA, 'rand': .42,      # rand: neben dem ersten Laden bleibt Platz für das Fallrohr
    'wand': {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'mauer': 'quader', 'feucht': .5, 'algen': .10, 'flecken': .6, 'laufspuren': .15, 'gewicht': 2.4, 'familien': ['alt1', 'alt2', 'alt3', 'alt4']},
    'waende': [{'name': 'quader', 'kachel': 'quader', 'gewicht': .7, 'farben': CREME, 'feucht': .5, 'algen': .1, 'flecken': .5, 'laufspuren': .15, 'familien': ['alts'], **ohne}],   # ein Teil in Haustein: Stadtpalais im Marais, Bordeaux, Nantes, Dijon
    'brandwand': {'art': 'putz'},   # in der Hausfarbe wie das Giebeldreieck darüber
    'farben': {'wand': ['#efeadd', '#e8e3d4', '#f2eee4', '#ded8ca', '#ebe3d0', '#dbd7cc', '#e4d9c1', '#d3ccbe', '#e2ddd0', '#ede5d3', '#e0cfb0', '#dccab4', '#f4f0e6', '#e6d1bf', '#ecddb9'], 'akzent': LACK_F},
    'dach': STEIL(),
    'haus': {'breite': [5.5, 10.5], 'traufsprung': 2.6}, 'vorkrag': {'anteil': .3, 'tiefe': -.03, 'ab': 1, 'max': 4},      # jedes Geschoss tritt 3 cm zurück: alte Fronten lehnen sich nach hinten
    'balkon': 0, 'edel': 0, 'band': .8, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': .25, 'streuung': .15,
    'tueren': {'abstand': 9, 'mitte': .3, 'wand': 2.6}, 'hof': {'fenster': .7},
}
# Die Wandfarbe färbt auch den Haustein der Fenster und Gesimse: darum cremefarben, die Ziegelbilder sind um denselben Betrag heller
ZIEGEL = lambda name, fam, farben, gew: {'name': name, 'kachel': name, 'feucht': .3, 'algen': .05, 'flecken': .4, 'laufspuren': .12, 'gewicht': gew, 'farben': farben, 'familien': fam, 'eg': 'refends', 'egAnteil': 1, **ohne}
REGELN_BRIQUE = {   # Ziegel und Stein, 1895 bis 1930
    'feld': [2.5, 3.3], 'geschoss': HB, 'erdgeschoss': HEB, 'rand': .30,
    'wand': ZIEGEL('brique', ['br1', 'br2'], ['#eadabe', '#e3d2b5', '#eedfc4', '#e0cdb2'], 1),
    'waende': [ZIEGEL('ocre', ['bo1', 'bo2'], ['#eadabe', '#e5d4b4', '#ddccaf'], 1.3), {**REFENDS, 'farben': ['#eadabc', '#e3d2b3', '#eddfc4']}, PUTZ_BW],
    'brandwand': {'art': 'putzeg', 'farbe': '#b8b0a0'},
    'farben': {'wand': ['#ffffff'], 'akzent': LACK_F},
    'dach': {**MANS, 'kacheln': [{'kachel': 'schieferdach', 'gewicht': 1.1, 'farben': SCHIEFER_F, 'blech': 0}]},
    'haus': {'breite': [14, 24], 'traufsprung': .45},
    'balkon': 0, 'edel': 0, 'band': 1, 'baender': 'alle', 'dg': 1, 'krone': 1, 'symmetrie': .5, 'streuung': .1, 'erker': {'anteil': .4, 'von': 1, 'bis': 4, 'spalte': 'mitte'},
    'tueren': {'abstand': 15, 'mitte': .5, 'wand': 4.0}, 'hof': {'fenster': .8}, 'eckschnitt': {'anteil': .6, 'breite': [3.2, 4.0]},
}
K.regeln = REGELN_P if SATZ == 'a' else REGELN_ALT

if PROBE and PROBE != '3':
    flaechen()
    for m in K.mats.values():   # das Leuchten trägt beim Backen nur den Glasanteil: im Probebild stört es
        for nd in m['mat'].node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED':
                nd.inputs['Emission Strength'].default_value = 0
    if PROBE == '2':
        sys.exit(0)
    ortswechsel()
    for i, nur in enumerate((os.environ.get('RAMPE_NUR') or '').split('/')):   # mehrere Gruppen, mit / getrennt: jede bekommt ihr Bild
        probe(a[2].replace('.png', '_%s%d.png' % (SATZ, i)), nur.split(',') if nur else None)
    sys.exit(0)

ALLE = '_alle_%s.json' % NAME   # alle Teile mit ihren Angaben, wie sie aus dem Backen kommen: Vorlage der Spielarten, wird nicht ausgeliefert
if PROBE == '3':   # nur Maße und Regeln, ohne Bilder: damit lässt sich das Aufstellen der Häuser in Sekunden prüfen
    nach, gr = {t.name: t for t in K.teile}, {t.name: t.grenzen() for t in K.teile}; info = []
    for n, v, anders in [(t.name, t, {}) for t in K.teile] + [(n, nach[v], x) for n, v, _, x in KOPIEN]:
        info.append({'name': n, 'rolle': v.rolle, 'kasten': [round(float(q), 3) for q in (*gr[v.name][0], *gr[v.name][1])], 'dreiecke': 1, **v.meta, **anders})
    json.dump({'name': NAME, 'fassung': 2, 'tex': {}, 'kacheln': {k: {'c': '', 'breite': 1} for k in ('quader', 'refends', 'putz', 'zink', 'brique', 'ocre', 'platt', 'schieferdach')}, 'teile': info, 'quellen': []}, open(os.path.join(K.aus, ALLE), 'w', encoding='utf-8'), ensure_ascii=False)
elif not REGELN:
    BACKE, K._backe, MASKE, K._maske, SAUM, rampe.saum = K._backe, backe_verbunden, K._maske, maske, rampe.saum, saum
    K.fertig(None)
    os.replace(os.path.join(K.aus, NAME + '.json'), os.path.join(K.aus, ALLE))


# ---------- Spielarten: dieselben Teile (<NAME>.glb) und Bilder, andere Auswahl, Gewichte und Regeln ----------
def spielart(name, liste, regeln, kacheln):
    """liste: [(Teilname, {Angaben, die für diese Spielart anders sind; None löscht eine Angabe})]"""
    js = json.load(open(os.path.join(K.aus, ALLE), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    if REGELN:   # Rolle und Angaben aus diesem Skript, Maße und Bildausschnitte aus dem letzten Backen
        for t in K.teile:
            for n, anders in [(t.name, {}), *((n, x) for n, v, _, x in KOPIEN if v == t.name)]:
                if n in nach:
                    nach[n].update(rolle=t.rolle, **{**t.meta, **anders})
    teile = []
    for tn, anders in liste:
        t = dict(nach[tn]); t.update(anders)
        if t['rolle'] in ('dg', 'anbau', 'eckkuppel'):
            t.pop('loch', None)   # galt nur fürs Backen
        if t.get('art') == 'laden' and t['kasten'][5] > .45:      # sonst unterbricht das System den Balkon im zweiten Stock über jeder ausgefahrenen Markise, obwohl er 2 m darüber liegt
            t['kasten'] = [*t['kasten'][:5], .44]
        teile.append({k: v for k, v in t.items() if v is not None})
    js.update(name=name, regeln=regeln, teile=teile, kacheln={k: js['kacheln'][k] for k in kacheln})
    if name != NAME:
        js['glb'] = NAME
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


T = lambda name, **anders: (name, anders)
ALLES = [t.name for t in K.teile if t.name != 'dach_muster'] + [n for n, _, _, _ in KOPIEN]
MIT = lambda *anfang: [T(n) for n in dict.fromkeys(ALLES) if n.startswith(anfang)]
STOFF = lambda *familien: [T(n, an=list(familien)) for n in ('anbau_store', 'anbau_store_t', 'anbau_gardine', 'anbau_gardine_h')]      # nur an echten Fenstern: in der offenen Loggia hinge der Stoff frei in der Luft
GEMEIN = [T('sockel'), *MIT('dach_kamin')]
if SATZ == 'a':
    LAEDEN = {'a': 1, 'a2': .7, 'a3': .8, 'a4': .6, 'b': 1, 'b2': 1, 'b3': .7, 'c': 1, 'c2': .6, 'c3': .7, 'c4': .7, 'n': 2.2, 'n2': 1.4}
    # Balkone sind an die Fensterfamilie des Hauses gebunden, nicht je Wand ausgewürfelt (anteil): sonst endet er an der Straßenecke offen in der Luft. Der obere erst ab fünf Geschossen samt Dachgeschoss: bei weniger lägen beide übereinander
    spielart('paris', [T('og_a', gewicht=1.2), T('og_b', gewicht=1), T('og_c', gewicht=.8), T('og_c_zu', gewicht=.16), T('og_d', gewicht=.9), T('og_na'), T('og_nb'), T('og_nc'), T('og_nd'), *MIT('dg_'),
        *(T('eg_laden_' + n, gewicht=g) for n, g in LAEDEN.items()), *MIT('eg_ecke'), T('eg_tor'), T('eg_tuer_e'), T('eg_tor_b', gewicht=.8), T('eg_fenster', gewicht=2.4), T('eg_fenster_b', gewicht=2.2),
        T('sims'), T('krone_konsolen'), T('band'), T('eckkuppel'), T('lauf_balkon_a'), T('lauf_konsolen_a'), T('lauf_balkon_b'), T('lauf_konsolen_b'), T('lauf_gurt_d'),
        T('lauf_balkon_o', ab=5, familien=['a', 'b']), T('lauf_konsolen_o', ab=5, familien=['a', 'b']), *MIT('anbau_nr', 'anbau_kreuz', 'anbau_terrasse'), T('anbau_rohr', anteil=.3), *GEMEIN, *STOFF('a', 'b', 'c', 'd', 'na', 'nb', 'nc', 'nd')], REGELN_P, ['quader', 'refends', 'putz', 'zink', 'schieferdach'])
else:
    LAEDEN = {'eg_alt_laden': 1, 'eg_alt_laden2': .8, 'eg_alt_laden3': .9, 'eg_alt_bistrot': 1, 'eg_alt_bistrot2': 1, 'eg_alt_tabac': .8, 'eg_alt_tabac2': .8, 'eg_alt_tabac3': .7, 'eg_alt_laden_n': 1.6}
    KLEIN = [T('anbau_karotte'), T('anbau_laterne')]
    spielart('paris_alt', [*MIT('og_alt'), *(T(n, gewicht=g) for n, g in LAEDEN.items()), T('eg_alt_tuer'), T('eg_alt_tuer2'), T('eg_alt_tor'), T('eg_alt_fenster', gewicht=4), T('eg_alt_fenster2', gewicht=5),
        T('sims_alt'), T('band_alt'), *MIT('dach_gaube'), *MIT('anbau_nr_alt'), T('anbau_rohr', anteil=.4), T('anbau_prellstein'), *KLEIN, T('anbau_terrasse', anteil=.45), *MIT('anbau_strasse'), *GEMEIN, *STOFF('alt1', 'alt2', 'alt3', 'alt4', 'alts')], REGELN_ALT, ['putz', 'quader', 'zink', 'platt', 'schieferdach'])
    spielart('paris_brique', [*MIT('og_bri'), *(T(n, gewicht=round(g * .55, 3), breite=2.5) for n, g in LAEDEN.items()), *MIT('eg_bri'), T('sims_bri'), *MIT('krone_bri', 'band_bri', 'lauf_loggia', 'erker', 'dg_', 'anbau_nr_bri'),
        T('anbau_rohr', anteil=.3), T('anbau_karotte'), T('anbau_terrasse', anteil=.6), *GEMEIN, *STOFF('br1', 'br2', 'bo1', 'bo2')], REGELN_BRIQUE, ['brique', 'ocre', 'refends', 'quader', 'putz', 'zink', 'schieferdach'])
