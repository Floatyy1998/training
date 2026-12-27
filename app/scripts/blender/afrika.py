# Bausatz Afrika südlich der Sahara. Zwei Backläufe (je ein Satz Bilder), sechs Spielarten (je eine JSON und GLB):
#   afrika         Kleinstadt und Vorort in Ost- und Westafrika (Nairobi, Kampala, Kigali, Accra): gestrichene Blockhäuser und Läden mit dunklem
#                  Farbsockel, Stahltüren, Gitterfenster, Glaslamellen, handgemalte Schilder, Vordach auf Pfosten, Wellblechdach neu und rostig
#   afrika_stadt   dieselbe Stadt mehrgeschossig: Betonskelett mit Flachdach, Bewehrungseisen für das nächste Geschoss, Wassertanks, Balkone, Laubengang
#   afrika_land    Land: gebrannte Ziegel oder Lehmputz, kleine Fenster mit Holzläden, Brettertüren, rostiges Blech mit Steinen und Reifen darauf
#   afrika_dorf    Dorf: Lehmwände mit dunklem Fußband, winzige Luken, steiles Grasdach mit dicker Traufe (runde Grundrisse werden zu Kegeldächern)
#   afrika_kap     Südafrika, Kap: verputzte Häuser mit Schiebefenstern, Läden, Stoep unter Blechvordach, Sicherheitsgitter, Kapholländischer Giebel
#   afrika_bokaap  Bo-Kaap: dieselben Teile, kräftige Farben, Flachdach hinter Brüstung mit Gesims
# Vorschlag für die Zuordnung: zwischen etwa 20° Nord und 22° Süd `afrika` für Häuser bis etwa 9 m Wandhöhe, darüber `afrika_stadt`; außerhalb der Ortskerne
# `afrika_land`, in Weilern und bei kleinen oder runden Grundrissen (unter etwa 40 m²) `afrika_dorf`. Südlich von etwa 22° Süd (Südafrika, Lesotho, Eswatini,
# Namibia, Botswana) `afrika_kap`; `afrika_bokaap` nur für die Kapstädter Innenstadt (um 33,92° Süd, 18,41° Ost)
# Aufruf: blender -b --factory-startup -P afrika.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_TEIL=ost|kap: nur einen der beiden Backläufe. RAMPE_KACHELN=1: nur die kachelbaren Flächen neu schreiben (ohne Backen). RAMPE_OHNE_BILD=1: ohne Vorschaubild. RAMPE_PROBE=1: nur die rohen Teile rendern (ohne Backen; 2: nur Flächen und Dreiecke drucken), RAMPE_NUR=name,name: nur diese Teile
import bpy, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb

R = math.radians
a = argumente()
AUS = a[1]
PROBE, TEIL, NUR = os.environ.get('RAMPE_PROBE'), os.environ.get('RAMPE_TEIL'), os.environ.get('RAMPE_NUR')
STAUB = (.36, .17, .08)          # roter Lateritstaub: liegt auf allem, was nah am Boden ist
NEIG = 17                        # Neigung der Blechdächer: Dachaufbauten sind dafür gekippt
DZ = .008                        # so weit steht der Farbsockel vor der Wand
WORTE = ['HARDWARE', 'GENERAL SHOP', 'BUTCHERY', 'KINYOZI', 'HOTEL', 'SALON', 'KARIBU', 'CEMENT', 'COLD DRINKS', 'TAILOR', '1958', 'DUKA', 'CAFE', 'POSHO MILL']   # allgemeine Wörter (Englisch, Suaheli), keine Marken
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(AUS)), 'afrika-schrift.png')
K = BILD = None


def schriftbogen(pfad):
    """Ein Bild mit allen Wörtern untereinander (jedes Feld 4:1): Buchstaben weiß, ihr versetzter Schatten grau, Grund schwarz. Die Schilder holen sich ihr Feld daraus"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(WORTE)

    def leucht(v):
        m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (v, v, v, 1); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
        return m
    hell, grau = leucht(1.), leucht(.2)
    for i, w in enumerate(WORTE):
        for mat, dx, dz in ((hell, -.011, 0.), (hell, .011, 0.), (grau, .024, -.02), (grau, .046, -.02)):   # je zweimal leicht versetzt: fette Pinselschrift ohne die Fehler, die ein Aufdicken der Umrisse am M macht
            c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.size = 1; c.shear = (.0, .22, .0, .12)[i % 4]; c.space_character = 1.04; c.materials.append(mat)
            o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
            bpy.context.view_layer.update()
            xs, ys = [p[0] for p in o.bound_box], [p[1] for p in o.bound_box]
            s = min(3.5 / max(max(xs) - min(xs), .01), .70 / max(max(ys) - min(ys), .01))
            o.scale = (s, s, s); o.location = (-(min(xs) + max(xs)) / 2 * s + dx, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * s - dx, dz)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(4, n); cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1024, 256 * n; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


# ---------- Materialien, die es in rampe.py nicht gibt ----------
def schild(name, wort, x0, y0, w, h, grund, schrift, schatten=(.02, .02, .02), rand=None, achse='x', alt=.5, dichte=1.):
    """Handgemaltes Schild mit einem Wort aus dem Schriftbogen. x0, y0, w, h: Feld der Schrift auf dem Teil. rand: (xa, ya, xb, yb) des ganzen Schildes, dann läuft eine Linie in Schriftfarbe ringsum.
    achse 'z': Nasenschild quer zur Wand, von beiden Seiten lesbar. alt: wie stark die Farbe abgeblättert ist"""
    k = K._neu(name, None, dichte)
    zeile = WORTE.index(wort)
    wackel = k.mal(k.math('SUBTRACT', k.rauschen(5, 2, versatz=3.3), .5), .012)     # von Hand gezogen: die Zeile steht nicht ganz gerade
    if achse == 'x':
        lage = k.math('SUBTRACT', k.math('FLOORED_MODULO', k.plus(k.x, 1.5), 9.), 1.5)   # beim Backen als ein Netz stehen die Teile in 9 m Abstand: die Lage zählt von der Mitte des eigenen Teils (gilt von -1,5 bis 7,5 m)
        u = k.math('DIVIDE', k.math('SUBTRACT', lage, x0), w)
    else:
        lage = k.z
        u = k.math('DIVIDE', k.math('SUBTRACT', k.z, x0), w)
        s = k.n('ShaderNodeSeparateXYZ'); k.setze(s.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Normal'])
        re = k.math('GREATER_THAN', s.outputs[0], 0.)
        u = k.plus(k.mal(re, k.math('SUBTRACT', 1., u)), k.mal(k.math('SUBTRACT', 1., re), u))
    v = k.plus(k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h), wackel)
    t = k.n('ShaderNodeTexImage', extension='CLIP'); t.image = BILD
    k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.plus(v, zeile), len(WORTE)), 0.))
    innen = k.mal(k.mal(k.spanne(v, .0, .04), k.spanne(v, 1., .96)), k.mal(k.spanne(u, .0, .01), k.spanne(u, 1., .99)))
    wert = k.mal(k.grau(t.outputs[0]), innen)
    c = k.mix(k.spanne(wert, .05, .12), grund, schatten)
    c = k.mix(k.spanne(wert, .45, .7), c, schrift)
    if rand:
        xa, ya, xb, yb = rand
        d = k.math('MINIMUM', k.math('MINIMUM', k.math('SUBTRACT', lage, xa), k.math('SUBTRACT', xb, lage)), k.math('MINIMUM', k.math('SUBTRACT', k.y, ya), k.math('SUBTRACT', yb, k.y)))
        c = k.mix(k.mal(k.spanne(d, .022, .027), k.spanne(d, .05, .045)), c, schrift)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .74, 1.08)] * 3))   # von der Sonne ausgeblichen und fleckig
    if alt:
        ab = k.spanne(k.plus(k.rauschen(11, 4, .7, versatz=7.1), k.mal(k.rauschen(1.4, 2, versatz=1.9), .5)), 1.02 - alt * .22, 1.08 - alt * .22)
        c = k.mix(ab, c, (.42, .40, .36))                                                           # abgeblätterte Farbe: der Putz schaut durch
    c, r, nrm = K._altern(k, c, .6, .55, .08, .45, 0, STAUB, .003, 0, None)
    k.fertig(c, r, nrm)


def kitenge(name, f1, f2, f3, mass=6.):
    """Bunt bedruckter Wachsstoff (Kitenge): Ringe und Punkte in drei Farben"""
    k = K._neu(name, None, .5)
    v = k.n('ShaderNodeTexVoronoi', feature='F1')
    k.setze(v.inputs['Vector'], k.ort); v.inputs['Scale'].default_value = mass
    ring = k.math('FRACT', k.mal(v.outputs['Distance'], 4.2))
    c = k.mix(k.spanne(ring, .42, .5), f1, f2)
    c = k.mix(k.spanne(v.outputs['Distance'], .085, .065), c, f3)
    c, r, nrm = K._altern(k, c, .9, .3, .16, .1, 0, STAUB, 0, 0, None)
    k.fertig(c, r, nrm)


def luftstein(name, s=.2, tint='wand'):
    """Lüftungssteine aus Beton: je Stein ein Kreuz mit vier dreieckigen Löchern"""
    k = K._neu(name, tint, .8)
    c = k.farbmal(k.bild(K._tex('Concrete036', 'color'), 2.2), tuple(float(.72 / max(x, .02)) for x in K._mittel('Concrete036')))
    fx = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, s)), .5)); fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, s)), .5))
    loch = k.mal(k.spanne(k.plus(fx, fy), .40, .37), k.spanne(k.math('MINIMUM', fx, fy), .05, .07))
    fuge = k.spanne(k.math('MAXIMUM', fx, fy), .47, .5)
    c = k.mix(loch, k.mix(k.mal(fuge, .5), c, (.25, .24, .22)), (.012, .011, .010))
    c, r, nrm = K._altern(k, c, .85, .5, .08, .25, 0, (.20, .13, .08), .003, 0, None)
    nrm = k.relief(k.math('SUBTRACT', 1., k.math('MAXIMUM', loch, k.mal(fuge, .3))), 1., .02, nrm)
    k.fertig(c, r, nrm)


def lamellenglas(name, abstand=.1):
    """Glaslamellen (Jalousiefenster): schräg stehende Glasstreifen, jeder mit heller Kante und dunklem Spalt"""
    k = K._neu(name, None, .55)
    saege = k.math('FRACT', k.math('DIVIDE', k.y, abstand))
    c = k.mix(k.spanne(saege, .0, .14), (.22, .25, .25), k.mix(k.spanne(k.rauschen(.9, 2, versatz=4.4), .3, .7), (.035, .05, .055), (.09, .11, .11)))
    c = k.mix(k.spanne(saege, .88, .97), c, (.006, .007, .008))
    k.fertig(c, .07, k.relief(k.mal(saege, abstand * .5), 1., 1.), glas=1.)


def solarglas(name, s=.156):
    """Solarzellen: dunkelblau mit hellem Raster"""
    k = K._neu(name, None, .6)
    fx = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, s)), .5)); fz = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.z, s)), .5))
    c = k.mix(k.spanne(k.math('MAXIMUM', fx, fz), .46, .49), (.012, .022, .07), (.45, .46, .48))
    c, r, nrm = K._altern(k, c, .18, .5, .05, .1, 0, STAUB, 0, 0, None)
    k.fertig(c, r, nrm)


def ware(name):
    """Regale voller bunter Packungen im Halbdunkel eines Ladens"""
    k = K._neu(name, None, .5)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, .10)), k.math('FLOOR', k.math('DIVIDE', k.y, .34)), 0.))
    fx, fy = k.math('FRACT', k.math('DIVIDE', k.x, .10)), k.math('FRACT', k.math('DIVIDE', k.y, .34))
    da = k.mal(k.mal(k.math('GREATER_THAN', fy, .07), k.math('LESS_THAN', fy, k.plus(.45, k.mal(w.outputs['Value'], .45)))), k.math('GREATER_THAN', fx, .09))   # jede Packung anders hoch, dazwischen dunkle Lücken
    c = k.mix(da, (.012, .010, .008), k.farbmal(k.mix(.55, w.outputs['Color'], (.42, .32, .20)), k.vek(.22, .22, .22)))
    c = k.mix(k.math('LESS_THAN', fy, .07), c, (.07, .05, .032))                                                                                            # Regalbrett
    k.fertig(c, .7, None)


def gestrichen(name, tex, breite, tint, hell, staub=0., hoch=.32, schmutz=.55, var=.09, streifen=.35, relief=.7, kante=.006, dreck=(.22, .14, .09), dichte=.6, flau=0.):
    """Gestrichene Fläche wie K.foto, dazu roter Staub, der vom Boden heraufspritzt (staub = Stärke, hoch = bis in diese Höhe über dem Ursprung des Teils). flau: so weit wird das Foto zur glatten Farbe hin gemischt"""
    k = K._neu(name, tint, dichte)
    c = k.farbmal(k.bild(K._tex(tex, 'color'), breite), tuple(float(hell / max(x, .02)) for x in K._mittel(tex)))
    if flau:
        c = k.mix(flau, c, (hell, hell, hell))
    pr = K._tex(tex, 'rough')
    r = k.grau(k.bild(pr, breite, True)) if pr else .85
    c, r, nrm = K._altern(k, c, r, schmutz, var, streifen, 0, dreck, kante, 0, None)
    if staub:
        g = k.spanne(k.plus(k.y, k.mal(k.rauschen(4, 3, versatz=8.2), hoch * .8)), hoch * .15, hoch * 1.5, staub, 0, weich=True)
        c = k.mix(g, c, k.mix(k.rauschen(9, 3, versatz=2.2), tuple(x * 1.1 for x in STAUB), tuple(x * 1.9 for x in STAUB)))
    pd = K._tex(tex, 'disp')
    if pd and relief:
        nrm = k.relief(k.grau(k.bild(pd, breite, True)), relief, .012, nrm)
    k.fertig(c, r, nrm)


# ---------- Bauhilfen ----------
def stange(b, p, q, d, mat, n=3):
    """Dünner Stab zwischen zwei beliebigen Punkten (Gitter, Leinen, Rohre)"""
    p, q = np.array(p, float), np.array(q, float)
    ax = (q - p) / np.linalg.norm(q - p)
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat)


def balken(b, p, q, br, ho, mat, kappe=False):
    """Kantholz zwischen zwei beliebigen Punkten, br breit und ho hoch; kappe: Stirnfläche am Ende q"""
    p, q = np.array(p, float), np.array(q, float)
    r = q - p; l = float(np.linalg.norm(r)); r /= l
    u = np.cross(r, (0., 1., 0.) if abs(r[1]) < .9 else (1., 0., 0.)); u /= np.linalg.norm(u); w = np.cross(r, u)
    e = [(-br / 2, -ho / 2), (br / 2, -ho / 2), (br / 2, ho / 2), (-br / 2, ho / 2)]
    o, c = b._insel(), 0.
    for i in range(4):
        (u0, w0), (u1, w1) = e[i], e[(i + 1) % 4]
        kante = br if i % 2 == 0 else ho
        b.viereck(tuple(p + u * u0 + w * w0), tuple(p + u * u1 + w * w1), tuple(q + u * u1 + w * w1), tuple(q + u * u0 + w * w0), mat, [(o + c, 0), (o + c + kante, 0), (o + c + kante, l), (o + c, l)])
        c += kante
    if kappe:
        b.flaeche([tuple(q + u * x + w * y) for x, y in e], mat)


def blatt(b, pkt, mat):
    """Dünnes Blech oder Tuch: dieselbe Fläche von beiden Seiten sichtbar"""
    b.flaeche(pkt, mat)
    b.flaeche(pkt[::-1], mat)


def tuch(b, x0, x1, y0, y1, z, mat):
    """Hängendes Wäschestück, von beiden Seiten zu sehen; die Unterkante hängt schief"""
    s = ((x0 * 7.3 + y0 * 3.1) % 1 - .5) * .2 * min(1, y1 - y0)
    b.flaeche([(x0, y0 + s, z), (x1, y0 - s, z), (x1, y1, z), (x0, y1, z)], mat)
    b.flaeche([(x1, y0 - s, z - .006), (x0, y0 + s, z - .006), (x0, y1, z - .006), (x1, y1, z - .006)], mat)


def schale(b, c, d, r, t, mat, n=9):
    """Satellitenschüssel: flacher Kegel, Rand um c, schaut in Richtung d; samt Arm zum Empfangskopf"""
    c, d = np.array(c, float), np.array(d, float); d /= np.linalg.norm(d)
    e1 = np.cross(d, (0, 1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    rand = [c + r * (math.cos(2 * math.pi * i / n) * e1 + math.sin(2 * math.pi * i / n) * e2) for i in range(n)]
    sp = c - d * t
    for i in range(n):
        j = (i + 1) % n
        b.flaeche([tuple(sp), tuple(rand[i]), tuple(rand[j])], mat)
        b.flaeche([tuple(sp - d * .012), tuple(rand[j] - d * .012), tuple(rand[i] - d * .012)], mat)
    kopf = c + d * r * .75
    stange(b, min(rand, key=lambda q: q[1]), kopf, .02, 'eisen')
    b.quader(kopf[0] - .035, kopf[1] - .035, kopf[2] - .035, kopf[0] + .035, kopf[1] + .035, kopf[2] + .035, 'plastik')
    return sp


def kippe(b, i0, grad=NEIG):
    """Legt alles, was seit Punkt i0 gebaut wurde, auf die Dachschräge: +z zeigt bei Dachteilen zur Traufe hinab"""
    c, s = math.cos(R(grad)), math.sin(R(grad))
    for i in range(i0, len(b.v)):
        x, y, z = b.v[i]
        b.v[i] = (x, y * c - z * s, y * s + z * c)


def leiste(b, p, q, d, mat):
    """Flacher Stab in der Wandebene (zwei Dreiecke statt eines Rohrs): für Gitter, die man nur von vorn sieht"""
    (xa, ya, z), (xb, yb, _) = p, q
    l = math.hypot(xb - xa, yb - ya); nx, ny = -(yb - ya) / l * d / 2, (xb - xa) / l * d / 2
    b.viereck((xa - nx, ya - ny, z), (xb - nx, yb - ny, z), (xb + nx, yb + ny, z), (xa + nx, ya + ny, z), mat)


def gitter(b, x0, y0, x1, y1, z, nh, nv, mat='eisen', d=.016, raute=0.):
    """Einbruchgitter: nh waagrechte und nv senkrechte Stäbe, auf Wunsch mit einer Raute in der Mitte"""
    d = max(d, .02)
    for i in range(nh):
        y = y0 + (y1 - y0) * (i + .5) / nh
        leiste(b, (x0, y, z), (x1, y, z), d, mat)
    for i in range(nv):
        x = x0 + (x1 - x0) * (i + 1) / (nv + 1)
        leiste(b, (x, y0, z + .006), (x, y1, z + .006), d, mat)
    if raute:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        e = [(mx - raute, my), (mx, my - raute * 1.3), (mx + raute, my), (mx, my + raute * 1.3)]
        for i in range(4):
            leiste(b, (*e[i], z + .006), (*e[(i + 1) % 4], z + .006), d, mat)


def bank(b, w, mat='beton', y=0., aus=.07, ueber=.07):
    b.quader(-w / 2 - ueber, y - .06, 0, w / 2 + ueber, y, aus, mat, ohne='h')


def dado(b, x0, x1, sitz, hoch=1.0, mat='dado'):
    """Stück Farbsockel neben einer Tür, in zwei Reihen wie das Sockelband (die untere wird nach dem Backen zum Staub hin aufgehellt)"""
    for ya, yb in ((-sitz, .28 - sitz), (.28 - sitz, hoch - sitz)):
        b.viereck((x0, ya, DZ), (x1, ya, DZ), (x1, yb, DZ), (x0, yb, DZ), mat)
    b.viereck((x0, hoch - sitz, DZ), (x1, hoch - sitz, DZ), (x1, hoch - sitz, 0), (x0, hoch - sitz, 0), mat)


def tuerblatt(b, x0, x1, y0, y1, z, mat='stahl', raute=True, riegel=1):
    """Flügel einer Stahlblechtür: glattes Blech, darauf Flachstahl als Rahmen, Querriegel und Raute"""
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)
    r, zf = .055, z + .012
    q = lambda xa, ya, xb, yb: b.viereck((xa, ya, zf), (xb, ya, zf), (xb, yb, zf), (xa, yb, zf), mat)
    q(x0, y0, x0 + r, y1); q(x1 - r, y0, x1, y1); q(x0 + r, y0, x1 - r, y0 + r * 1.4); q(x0 + r, y1 - r, x1 - r, y1)
    ym = y0 + (y1 - y0) * .46
    for i in range(riegel):
        yy = y0 + (ym - y0) * (i + 1) / riegel
        q(x0 + r, yy - r / 2, x1 - r, yy + r / 2)
    if raute:
        mx, my, hx, hy, t = (x0 + x1) / 2, (ym + y1) / 2, (x1 - x0) / 2 - r, (y1 - ym) / 2 - r, .035
        e = [(mx - hx, my), (mx, my - hy), (mx + hx, my), (mx, my + hy)]
        for i in range(4):
            (ax, ay), (bx, by) = e[i], e[(i + 1) % 4]
            cx, cy = (mx - (ax + bx) / 2), (my - (ay + by) / 2); l = math.hypot(cx, cy); cx, cy = cx / l * t, cy / l * t
            b.viereck((ax, ay, zf), (bx, by, zf), (bx + cx, by + cy, zf), (ax + cx, ay + cy, zf), mat)


# ---------- Eigene Kacheln ----------
def rausch(n, rng, lx, ly=None):
    """Kachelbares weiches Rauschen 0..1; lx, ly = Korngröße in Punkten"""
    fx, fy = np.fft.fftfreq(n)[None, :], np.fft.fftfreq(n)[:, None]
    f = np.exp(-2 * np.pi ** 2 * ((fx * lx) ** 2 + (fy * (ly or lx)) ** 2))
    x = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * f).real
    lo, hi = np.percentile(x, 1), np.percentile(x, 99)
    return np.clip((x - lo) / (hi - lo), 0, 1).astype(np.float32)


def klein(tex, n=256):
    """Farbfoto der Sammlung, sauber verkleinert, linear"""
    x = lade(K._tex(tex, 'color'), 2048)[:, :, :3]
    while x.shape[0] > n:
        x = halb(x)
    return von_srgb(x).astype(np.float32)


def blechdach(schluessel, anteile, saat, farben=((.34, .085, .055), (.09, .15, .29), (.09, .21, .13)), breite=7.2, n=1024, sp=8, rh=3):
    """Wellblechdach als Flickwerk aus Tafeln von 0,9 x 2,4 m, jede anders gealtert. anteile: (neu verzinkt, alt mit Rostfahnen, ganz verrostet, gestrichen).
    Wellen laufen senkrecht (in Gefällerichtung), 75 mm Abstand; Tafelstöße mit Schattenkante, Rost an den Tropfkanten, Nagelköpfe"""
    rng = np.random.default_rng(saat)
    zink = klein('Metal061C'); zink = zink / zink.mean((0, 1))
    rost, alt = klein('rusty_corrugated_iron'), klein('worn_corrugated_iron')
    sw, zh = n // sp, n / rh
    farbe, rau = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32)
    fahne, fleck = rausch(n, rng, 3, 70), rausch(n, rng, 12, 20)
    ziel = np.array(anteile) / sum(anteile)
    for versuch in range(200):                                       # Tafeln gleichen Alters liegen gern nebeneinander und übereinander; so lange würfeln, bis die Anteile ungefähr stimmen
        arten = []
        for i in range(sp * rh):
            z = rng.random()
            arten.append(arten[-1] if i % sp and z < .5 else arten[-sp] if i >= sp and z < .72 else int(rng.choice(4, p=ziel)))
        if np.abs(np.bincount(arten, minlength=4) / len(arten) - ziel).max() < .07:
            break
    for r in range(rh):
        y0, y1 = round(r * zh), round((r + 1) * zh)
        for s in range(sp):
            x0 = s * sw
            art = arten[r * sp + s]
            oy, ox = rng.integers(0, 256, 2)
            iy, ix = (np.arange(y0, y1) + oy) % 256, (np.arange(x0, x0 + sw) + ox) % 256
            hol = lambda q: q[np.ix_(iy, ix)]
            f = rng.uniform(.72, 1.14)
            fl = fleck[y0:y1, x0:x0 + sw, None]
            m = np.clip((fahne[y0:y1, x0:x0 + sw] * .6 + fleck[y0:y1, x0:x0 + sw] * .4 - rng.uniform(.42, .62)) * 4, 0, 1)[:, :, None]
            if art == 0:
                c, ra = hol(zink) * np.array([.40, .42, .44]) * f, .34 + 0 * m[:, :, 0]
            elif art == 1:
                c = hol(zink) * np.array([.30, .31, .31]) * f
                c, ra = c * (1 - m) + hol(rost) * 1.15 * m, .5 + .4 * m[:, :, 0]
            elif art == 2:
                c = hol(rost) * np.array([1.05, 1.16, 1.1]) * (.7 + 1.1 * fl) * f                  # ganz verrostet: von dunkelbraun bis orange gefleckt
                c, ra = c * (1 - m * .25) + hol(zink) * .22 * m * .25, .9 + 0 * m[:, :, 0]
            else:
                ton = np.array(farben[int(rng.integers(len(farben)))]) * rng.uniform(.8, 1.15)
                c = hol(zink) * ton * (.75 + .5 * fl)
                c, ra = c * (1 - m * .9) + hol(rost) * m * .9, .6 + .3 * m[:, :, 0]
            farbe[y0:y1, x0:x0 + sw], rau[y0:y1, x0:x0 + sw] = c, ra
    u, v = np.arange(n)[None, :] * np.ones((n, 1)), np.arange(n)[:, None] * np.ones((1, n))
    welle = np.cos(u / n * sp * 12 * 2 * np.pi)
    vy = v % zh                                              # 0 = Tropfkante der Tafel
    schatten = np.exp(-(zh - vy) / 3.)                       # die Tafel darüber wirft eine schmale Schattenkante
    tropf = np.clip(np.exp(-vy / 34.) * (.4 + fahne) * 1.5 - .3, 0, 1)
    naht = ((u % sw) < 1.6)
    farbe *= ((.84 + .16 * welle) * (1 - .5 * schatten) * np.where(naht, .78, 1.))[:, :, None]
    farbe = farbe * (1 - tropf[:, :, None] * .75) + np.array([.17, .075, .035]) * (.7 + .6 * fleck[:, :, None]) * tropf[:, :, None] * .75
    hoehe = welle * .009 + .004 * np.exp(-vy / 5.)
    for r in range(rh):                                      # Nägel auf jedem dritten Wellenberg, zwei Reihen je Tafel
        for vy0 in (14, zh * .5):
            for i in range(0, sp * 12, 3):
                cx, cy = i * n / (sp * 12), r * zh + vy0
                mm = ((u - cx + n / 2) % n - n / 2) ** 2 + (v - cy) ** 2 < 4.5
                farbe[mm] *= .5; hoehe[mm] += .004
    px = breite / n
    dx, dy = (np.roll(hoehe, -1, 1) - np.roll(hoehe, 1, 1)) / (2 * px), (np.roll(hoehe, -1, 0) - np.roll(hoehe, 1, 0)) / (2 * px)
    nm = np.stack([-dx, -dy, np.ones_like(dx)], 2); nm /= np.linalg.norm(nm, axis=2, keepdims=True)
    c = nach_srgb(np.clip(farbe, 0, 1))
    d = 'afrika_k_' + schluessel
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 84); schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 82)
    schreibe(os.path.join(K.aus, d + '_n.webp'), nm * .5 + .5, 88)
    schreibe(os.path.join(K.aus, d + '_orm.webp'), np.stack([.72 + .28 * (welle * .5 + .5), np.clip(rau + .3 * tropf, 0, 1), np.zeros_like(rau)], 2), 90)
    K.kacheln[schluessel] = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'n': d + '_n.webp', 'orm': d + '_orm.webp', 'breite': breite}


def kachel(schluessel, tex, breite, hell=None, orm=False, n=1024, farbe=(1, 1, 1)):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (afrika_k_<schlüssel>), damit andere Bausätze dasselbe Foto anders einstellen können"""
    def hol(karte, daten):
        p = K._tex(tex, karte)
        return lade(p, n, daten)[:, :, :3] if p else None
    c = hol('color', False)
    if hell:
        lin = von_srgb(c)
        c = nach_srgb(np.clip(lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell * np.array(farbe, np.float32), 0, 1))
    elif tuple(farbe) != (1, 1, 1):
        c = nach_srgb(np.clip(von_srgb(c) * np.array(farbe, np.float32), 0, 1))
    d = 'afrika_k_' + schluessel
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 84)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 82)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    nm = hol('normal', True)
    if nm is not None:
        schreibe(os.path.join(K.aus, d + '_n.webp'), nm, 84)
        e['n'] = d + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), o, 82)
        e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


# ---------- Prüfen ohne Backen ----------
def probe(pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander: zum Prüfen von Form und Farbe, ohne zu backen"""
    sc = K.sc
    teile = [t for t in K.teile if not nur or t.name in nur]
    sp = max(1, math.ceil(math.sqrt(len(teile) * 2.2)))
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0)
        lo, hi = t.grenzen()
        ob.location = ((i % sp) * 4.4 - (lo[0] + hi[0]) / 2, 0, -(i // sp) * 5.6 - max(lo[1], -2.2))
    zl = -(-len(teile) // sp)
    w = sc.world; w.use_nodes = True
    sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R(48); sky.sun_rotation = R(205); sky.sun_intensity = .35
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
    mitte = np.array(((sp - 1) * 2.2, 0, -(zl - 1) * 2.8 + 2.2))
    cam.data.ortho_scale = max(sp * 4.4, zl * 5.6 * 16 / 9) * 1.04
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


def flaechen():
    """Druckt, wie viel Oberfläche jedes Teil und jedes Material in den Atlas bringt (mit der Dichte gewichtet), und die Dreiecke"""
    mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}
    jem, ges = {}, 0.
    for t in K.teile:
        v, roh_, gew = np.array(t.v, float), 0., 0.
        for idx, m, _ in t.f:
            q = v[idx]
            fl = sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2
            roh_ += fl; gew += fl * mi[m][1] ** 2
            jem[mi[m][0]] = jem.get(mi[m][0], 0.) + fl * mi[m][1] ** 2
        ges += gew
        print('  %-20s %6.1f m2  gewichtet %5.1f  %4d Dreiecke' % (t.name, roh_, gew, sum(len(f[0]) - 2 for f in t.f)))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('Gewichtete Fläche zusammen %.1f m2: bei 60 %% Füllung %.0f Punkte je Meter im 2048er Atlas; %d Dreiecke' % (ges, 2048 * math.sqrt(.6 / ges), sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile)))


def pruefen():
    """Im Probelauf: Flächen drucken, Bild rendern, Schluss. Sonst nichts"""
    if not PROBE:
        return False
    flaechen()
    if PROBE != '2' and len(a) > 2:
        probe(a[2].replace('.png', '-%s.png' % K.name), NUR.split(',') if NUR else None)
    return True


# ---------- Spielarten: dieselben Teile und Bilder, andere Auswahl, Gewichte und Regeln ----------
T = lambda name, **anders: (name, anders)
DACHTEILE = lambda **g: [T(n, gewicht=w) for n, w in g.items()]


def backen(vorschau=None, reihen=None, **kw):
    """Backt den Bausatz und liest die Netze zurück. Am Farbsockel wird die Akzentfarbe zum Boden hin schwächer: dort bleibt der eingebackene rote Staub sichtbar"""
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    # Als EIN Netz backen statt Teil für Teil: Blender richtet sonst für jedes der rund 50 Teile in jedem der elf Durchgänge die ganze Szene neu ein
    # (auf einer geteilten Grafikkarte je eine halbe Minute). Das Bild ist dasselbe: die Teile stehen ohnehin 9 m auseinander und teilen sich eine Abwicklung
    alt, eins = K._backe, {}

    def loese():
        for o in eins.get('teile', ()):
            o.hide_render = False
        if eins:
            bpy.data.objects.remove(eins['netz'])
        eins.clear()

    def backe(art, bild, proben, obs, aktiv=None, **kw):
        if len(obs) < 2:
            return alt(art, bild, proben, obs, aktiv=aktiv, **kw)
        if eins.get('fuer') != bool(aktiv):                               # erst der Atlas (alle Teile), dann die flache Fernstufe (nur Wandteile, von vorn auf ein Viereck)
            loese()
            for o in bpy.context.selected_objects:
                o.select_set(False)
            kopien = []
            for o in obs:
                c = o.copy(); c.data = o.data.copy(); K.sc.collection.objects.link(c); c.select_set(True); kopien.append(c)
            bpy.context.view_layer.objects.active = kopien[0]
            bpy.ops.object.join()
            eins.update(fuer=bool(aktiv), netz=kopien[0], teile=list(obs))
            for o in obs:
                o.hide_render = True
        return alt(art, bild, proben, [eins['netz']], aktiv=aktiv, **kw)
    K._backe = backe
    K.fertig(None)
    K._backe = alt
    loese()
    netze = {}
    for t in K.teile:
        d = K._netz(t)
        if t.rolle == 'sockel':
            m = (np.abs(d['pos'][:, 1]) < .005) & (d['col'][:, 1] > 200)
            d['col'][m, 1] = 115
        elif t.meta.get('dado'):
            m = (np.abs(d['pos'][:, 2] - DZ) < .0015) & (np.abs(d['pos'][:, 1] + t.meta.get('sitz', 0.)) < .005) & (d['col'][:, 1] > 200)
            d['col'][m, 1] = 115
        netze[t.name] = d
    alle = json.load(open(os.path.join(K.aus, K.name + '.json'), encoding='utf-8'))
    os.remove(os.path.join(K.aus, K.name + '.json'))
    for t in alle['teile']:
        if t.pop('dado', None):          # der Sockel wird am Kasten des Teils unterbrochen, mit 2 cm Luft: den Kasten so weit einziehen, dass Sockel und Sockelstück des Teils schließen
            t['kasten'][0] += .021; t['kasten'][3] -= .021
        if t['name'] == 'sims_stroh':
            t['kasten'][5] = .3           # an Ecken nur wenig verlängern: bei runden Hütten stünden sonst Zacken ab
        if t['rolle'] == 'lauf':
            t['kasten'][5] = 0.       # ein Lauf wird an freien Ecken um seine Ausladung verlängert: beim Vordach stünde es dann 1,8 m über die Hausecke hinaus
    # das Vorschaubild erst nach dem Schreiben der Spielarten rendern (es dauert am längsten); RAMPE_OHNE_BILD=1 lässt es weg
    return alle, netze, (lambda: K.vorschau(vorschau, reihen=reihen, **kw)) if vorschau and not os.environ.get('RAMPE_OHNE_BILD') else (lambda: None)


def spielart(alle, netze, name, liste, regeln, kacheln):
    """liste: [(Teilname, {Angaben, die für diese Spielart anders sind; None löscht eine Angabe})]. Ein Teil darf mehrfach vorkommen (etwa als eg und og)"""
    nach = {t['name']: t for t in alle['teile']}
    teile = []
    for tn, anders in liste:
        t = dict(nach[tn]); t.update(anders)
        teile.append({k: v for k, v in t.items() if v is not None})
    namen = {t['name'] for t in teile}
    schreibe_glb(os.path.join(K.aus, name + '.glb'), [netze[t.name] for t in K.teile if t.name in namen])
    js = dict(alle); js.update(name=name, regeln=regeln, teile=teile, kacheln={k: alle['kacheln'][k] for k in kacheln})
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    einmal = {t['name']: t['dreiecke'] for t in teile}
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(einmal), sum(einmal.values())))


# =====================================================================================================================
# Backlauf 1: Ost- und Westafrika (Stadt, Land, Dorf)
# =====================================================================================================================
def bau_ost():
    global K, BILD
    K = Bausatz('afrika', a[0], AUS)
    BILD = bpy.data.images.load(SCHRIFT)

    # ---------- Materialien ----------
    K.foto('putz', 'plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.3, relief=.7, kante=.006, dreck=(.22, .14, .09), dichte=.6)
    K.foto('putz_d', 'plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.3, relief=.7, kante=.006, dreck=(.22, .14, .09), dichte=.3)
    gestrichen('putz_a', 'plastered_wall', 2.0, 'akzent', .78)                                   # farbig gestrichene Rahmen um Fenster und Türen
    gestrichen('dado', 'plastered_wall', 2.0, 'akzent', .78, staub=.92, hoch=.30, dichte=.55)      # der dunkle Farbsockel, unten rot eingestaubt
    K.foto('lehm', 'clay_plaster', 2.0, tint='wand', hell=.80, schmutz=.6, var=.1, streifen=.3, relief=1., kante=.012, dreck=(.20, .12, .07), dichte=.55)
    K.foto('lehm_n', 'clay_plaster', 2.0, tint='wand', hell=.62, schmutz=.3, var=.06, streifen=.1, relief=1.2, kante=0, dreck=(.20, .12, .07), dichte=.5)   # frischer, noch dunkler Lehm
    K.foto('beton', 'Concrete036', 2.2, farbe=(1.1, 1.05, .98), schmutz=.6, var=.14, streifen=.4, relief=.6, kante=.007, dreck=(.25, .15, .09), dichte=.6)
    K.foto('beton_d', 'Concrete036', 2.2, farbe=(1.1, 1.05, .98), schmutz=.6, var=.14, streifen=.4, relief=.6, kante=.007, dreck=(.25, .15, .09), dichte=.3)
    K.foto('block', 'concrete_block_wall_03', 1.81, hell=.30, farbe=(1.03, 1., .95), schmutz=.5, var=.1, streifen=.2, relief=1.2, kante=.004, dreck=(.20, .12, .07), dichte=.6)
    K.foto('block_d', 'concrete_block_wall_03', 1.81, hell=.30, farbe=(1.03, 1., .95), schmutz=.5, var=.1, streifen=.2, relief=1.2, kante=.004, dreck=(.20, .12, .07), dichte=.3)
    gestrichen('stahl', 'PaintedMetal012', 1.3, 'akzent', .72, flau=.55, schmutz=.6, var=.1, streifen=.4, relief=.4, kante=.003, dreck=(.22, .11, .05), dichte=.8)   # Stahlblech, gestrichen: das Foto hat grobe Rostflecken, hier gedämpft
    K.foto('rolltor', 'painted_metal_shutter', 2.0, tint='akzent', hell=.66, schmutz=.7, var=.14, streifen=.5, relief=1.4, kante=.003, dreck=(.24, .13, .07), dichte=.55)
    K.foto('well', 'worn_corrugated_iron', 1.8, schmutz=.35, var=.12, streifen=.15, relief=1.6, kante=0, dreck=STAUB, dichte=.42)
    K.foto('rostblech', 'rusty_corrugated_iron', 2.0, schmutz=.3, var=.14, streifen=.1, relief=1.6, kante=0, dreck=STAUB, dichte=.42)
    K.foto('holz', 'rough_wood', .5, farbe=(.92, .80, .66), schmutz=.5, var=.12, streifen=.15, relief=.8, kante=.004, dreck=STAUB, dichte=.5)
    K.foto('planke', 'wood_planks_grey', 1.5, farbe=(1.15, 1.02, .88), schmutz=.5, var=.12, streifen=.15, relief=1., kante=.004, dreck=STAUB, dichte=.7)
    K.foto('stroh_u', 'reed_roof_04', 2.5, farbe=(.42, .38, .32), schmutz=.7, var=.15, streifen=0, relief=1.5, kante=0, dreck=(.10, .08, .06), dichte=.35)     # Unterseite der Traufe, im Schatten
    K.foto('stroh_k', 'thatch_roof_angled', .54, farbe=(.62, .56, .47), schmutz=.5, var=.15, streifen=0, relief=1.5, kante=0, dreck=(.10, .08, .06), dichte=.7)  # abgeschnittene Halmenden
    gestrichen('lehm_a', 'clay_plaster', 2.0, 'akzent', .74, staub=.95, hoch=.3, relief=1., kante=.01, dreck=(.20, .12, .07), dichte=.5)
    K.foto('stroh', 'reed_roof_04', 2.5, farbe=(.80, .74, .66), schmutz=.7, var=.15, streifen=.3, relief=1.5, kante=0, dreck=(.10, .08, .06), dichte=.5)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.55, abrieb=.7, dichte=.7)
    K.lack('bretter', 'PaintedWood009C', 1.1, hell=.62, bretter=.14, schmutz=.6, abrieb=.85, dichte=.8)
    K.glas('glas', vorhang=.6)
    K.eisen('eisen')
    K.farbton('eisen_w', (.66, .65, .61), rau=.5, schmutz=.5, var=.1)                 # hell gestrichene Gitterstäbe und Fensterrahmen aus Aluminium
    K.farbton('innen', (.07, .06, .05), rau=.9, schmutz=.3, var=.2, dichte=.3)
    K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
    K.farbton('tank', (.022, .022, .026), rau=.42, schmutz=.3, var=.2, dichte=.4)       # schwarzer Kunststofftank
    K.farbton('plastik', (.74, .73, .69), rau=.5, schmutz=.65, var=.1, dichte=.5)
    K.farbton('gelb', (.72, .47, .03), rau=.45, schmutz=.6, var=.14, dichte=.5)          # gelbe Wasserkanister
    K.farbton('rost', (.23, .11, .055), rau=.9, schmutz=.3, var=.3, dichte=.6)
    K.farbton('reifen', (.018, .018, .02), rau=.85, schmutz=.5, var=.2, dichte=.4)
    K.farbton('tuch_w', (.74, .72, .67), rau=.9, schmutz=.3, var=.2, dichte=.5)
    K.farbton('tuch_b', (.10, .22, .46), rau=.9, schmutz=.3, var=.2, dichte=.5)
    kitenge('kitenge', (.72, .42, .03), (.50, .04, .05), (.02, .05, .22)); kitenge('kitenge_b', (.03, .30, .32), (.75, .70, .50), (.55, .10, .04), 8.)
    luftstein('luftstein'); lamellenglas('lglas'); solarglas('solar'); ware('ware')
    SW, SH = 2.2, .44                                                                 # Schild über der Ladentür
    for i, (wort, grund, schrift, schatten) in enumerate((('GENERAL SHOP', (.78, .58, .06), (.50, .04, .03), (.02, .02, .02)), ('HARDWARE', (.72, .70, .64), (.04, .12, .42), (.52, .06, .04)), ('BUTCHERY', (.48, .04, .03), (.78, .76, .68), (.03, .03, .03)),
                                                           ('KINYOZI', (.05, .20, .42), (.80, .70, .12), (.02, .03, .08)), ('HOTEL', (.06, .30, .14), (.80, .78, .70), (.02, .05, .03)))):
        schild('schild_%d' % i, wort, -SW / 2 + .14, .05, SW - .28, SH - .10, grund, schrift, schatten, rand=(-SW / 2, 0, SW / 2, SH), alt=.3 + .18 * i)
    schild('schild_n', 'SALON', .22, .06, .66, .33, (.70, .20, .40), (.80, .78, .72), (.20, .03, .10), achse='z', alt=.3)
    schild('mal_a', 'COLD DRINKS', -.52, .30, 1.04, .30, (.75, .56, .05), (.03, .08, .32), (.48, .05, .03), rand=(-.6, 0, .6, .9), alt=.75)
    schild('mal_b', 'CEMENT', -.50, .28, 1.0, .34, (.62, .62, .58), (.45, .05, .04), (.02, .02, .02), rand=(-.6, 0, .6, .9), alt=.9)
    schild('mal_g', 'KARIBU', -.90, .38, 1.8, .52, (.05, .17, .42), (.80, .66, .08), (.42, .05, .03), rand=(-1.05, 0, 1.05, 1.3), alt=.7, dichte=.8)
    schild('jahr', '1958', 3.35, .70, 1.3, .36, (.50, .50, .50), (.12, .12, .12), (.30, .30, .30), alt=.5, dichte=.7)

    # ---------- Fenster ----------
    W, H = 1.2, 1.2
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    BAND = [(.09, 0), (.09, .012), (0, .012), (0, -.13)]      # farbig gestrichener Rahmen, läuft 13 cm in die Laibung
    BANDT = [(.10, 0), (.10, .012), (0, .012), (0, -.12)]
    LAIB = [(0, 0), (0, -.13)]

    def stahlfenster(b, loch, nx=3, ny=2, rahmen='stahl', tiefe=.10):
        b.fenster(loch, tiefe, rahmen, 'glas', nx=nx, ny=ny, rb=.035, sb=.022, rt=.04)

    b = K.teil('og_stahl_a', 'og', loch=L, sitz=1.0, gewicht=4, familie='stahl')       # Stahlfenster mit Gitter, Rahmen in der Sockelfarbe gestrichen
    b.zug(BAND, L, 'putz_a'); bank(b, W)
    stahlfenster(b, L); gitter(b, -W / 2, 0, W / 2, H, -.045, 4, 2)

    b = K.teil('og_stahl_b', 'og', loch=L, sitz=1.0, gewicht=2, familie='stahl')       # dasselbe mit Zierraute im Gitter und einem Tuch über der Bank
    b.zug(BAND, L, 'putz_a'); bank(b, W)
    stahlfenster(b, L, nx=2); gitter(b, -W / 2, 0, W / 2, H, -.045, 3, 1, raute=.26)
    tuch(b, -.42, .02, -.60, .0, .085, 'kitenge'); b.viereck((-.42, .003, 0), (.02, .003, 0), (.02, .003, .085), (-.42, .003, .085), 'kitenge')

    WL, HL = 1.1, 1.2
    LL = bogen('gerade', -WL / 2, WL / 2, 0, HL)
    b = K.teil('og_lamelle_a', 'og', loch=LL, sitz=1.0, gewicht=4, familie='lamelle')   # Glaslamellen in zwei Feldern, Betonblende darüber, helles Gitter
    b.zug(LAIB, LL, 'putz'); bank(b, WL)
    b.quader(-WL / 2 - .18, HL + .04, 0, WL / 2 + .18, HL + .11, .30, 'beton', ohne='h')
    b.zug([(0, -.07), (-.04, -.07), (-.04, -.10)], LL, 'eisen_w'); b.scheibe(LL, -.10, 'lglas')
    b.quader(-.022, 0, -.10, .022, HL, -.065, 'eisen_w', ohne='hou')
    gitter(b, -WL / 2, 0, WL / 2, HL, -.035, 5, 0, 'eisen_w')

    WS, HS, HV = .6, 1.0, 1.32
    LS = bogen('gerade', -WS / 2, WS / 2, 0, HV)
    b = K.teil('og_lamelle_b', 'og', loch=LS, sitz=1.1, gewicht=2, familie='lamelle')   # schmales Lamellenfenster (Küche, Bad), darüber Lüftungssteine
    b.zug(LAIB, LS, 'putz'); bank(b, WS)
    b.quader(-WS / 2 - .15, HV + .04, 0, WS / 2 + .15, HV + .11, .26, 'beton', ohne='h')
    b.zug([(0, -.07), (-.04, -.07), (-.04, -.10)], bogen('gerade', -WS / 2, WS / 2, 0, HS), 'eisen_w'); b.scheibe(bogen('gerade', -WS / 2, WS / 2, 0, HS), -.10, 'lglas')
    b.quader(-WS / 2, HS, -.12, WS / 2, HS + .06, -.04, 'beton', ohne='hlr')
    b.scheibe([(-WS / 2, HS + .06), (WS / 2, HS + .06), (WS / 2, HV), (-WS / 2, HV)], -.06, 'luftstein')
    gitter(b, -WS / 2, 0, WS / 2, HS, -.035, 4, 0, 'eisen_w')

    WT, HT = .9, 2.1
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    b = K.teil('og_balkon', 'og', loch=LT, sitz=.05, gewicht=1, balkon=1)              # Balkontür, auskragende Betonplatte, Stahlgeländer mit Wäsche
    b.zug(BAND, LT, 'putz_a'); stahlfenster(b, LT, nx=2, ny=3)
    BX, BZ, GH = 1.15, .95, .92
    b.quader(-BX, -.17, 0, BX, -.03, BZ, 'beton', ohne='h')
    ecken = [(-BX + .03, .03), (-BX + .03, BZ - .03), (BX - .03, BZ - .03), (BX - .03, .03)]
    for (xa, za), (xb, zb) in zip(ecken, ecken[1:]):
        for y in (.06, GH):
            stange(b, (xa, y, za), (xb, y, zb), .035, 'eisen')
        m = 5 if za == zb else 2
        for i in range(1, m + 1):
            t = i / (m + 1)
            stange(b, (xa + (xb - xa) * t, .06, za + (zb - za) * t), (xa + (xb - xa) * t, GH, za + (zb - za) * t), .02, 'eisen')
    for x, z in ecken[1:3]:
        stange(b, (x, -.03, z), (x, GH, z), .04, 'eisen', n=4)
    tuch(b, -.95, -.40, .28, GH + .02, BZ - .005, 'kitenge_b'); tuch(b, -.25, .15, .42, GH + .02, BZ - .005, 'tuch_w'); tuch(b, .35, .98, .20, GH + .02, BZ - .005, 'kitenge')

    # rohe Häuser: unverputzte Betonblöcke, das Obergeschoss oft noch im Bau
    def roh(name, gewicht):
        b = K.teil(name, 'og', loch=L, sitz=1.0, gewicht=gewicht, familie='roh')
        b.zug([(0, 0), (0, -.15)], L, 'block')
        b.quader(-W / 2 - .2, H, 0, W / 2 + .2, H + .18, .012, 'beton', ohne='h')    # Betonsturz
        return b
    b = roh('og_roh_a', 1.5)                                                           # leere Öffnung, drinnen Stützhölzer
    b.scheibe(L, -.15, 'dunkel')
    stange(b, (-.28, 0, -.10), (-.22, H, -.10), .07, 'holz', n=4); stange(b, (.33, 0, -.12), (.30, H, -.12), .06, 'holz', n=4)
    b = roh('og_roh_b', 1.2)                                                           # mit rostigem Blech zugestellt, zwei Latten davor
    b.scheibe(L, -.06, 'rostblech')
    for y in (.32, .88):
        b.quader(-W / 2, y, -.06, W / 2, y + .07, -.03, 'holz', ohne='hlr')
    b = roh('og_roh_c', 3)                                                             # schon bewohnt: Stahlfenster mit Gitter
    stahlfenster(b, L, tiefe=.12); gitter(b, -W / 2, 0, W / 2, H, -.05, 4, 2); bank(b, W)

    LV = bogen('gerade', -.4, .4, 0, .6)
    b = K.teil('og_luft', 'og', loch=LV, sitz=1.8, gewicht=.7)                         # Wandfeld ohne Fenster: nur ein Feld Lüftungssteine oben
    b.zug([(0, 0), (0, -.06)], LV, 'putz'); b.scheibe(LV, -.06, 'luftstein')

    b = K.teil('og_bild', 'og', sitz=.95, gewicht=.25)                                  # Wandfeld ohne Fenster: große gemalte Werbung
    b.viereck((-1.05, 0, .006), (1.05, 0, .006), (1.05, 1.3, .006), (-1.05, 1.3, .006), 'mal_g')

    WK, HK = .45, .5
    LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
    b = K.teil('og_luke', 'og', loch=LK, sitz=1.3, gewicht=3, familie='land')          # Luke im Lehmhaus: tiefe Laibung, Holzsturz, Brettladen halb offen
    b.zug([(0, 0), (0, -.24)], LK, 'lehm')
    b.quader(-WK / 2 - .12, HK, 0, WK / 2 + .12, HK + .09, .025, 'holz', ohne='h')
    b.scheibe(LK, -.24, 'dunkel')
    blatt(b, [(-WK / 2, 0, -.05), (-WK / 2 + .30, 0, -.20), (-WK / 2 + .30, HK, -.20), (-WK / 2, HK, -.05)], 'planke')

    WO, HO = .75, .85
    LO = bogen('gerade', -WO / 2, WO / 2, 0, HO)
    b = K.teil('og_holzladen', 'og', loch=LO, sitz=1.1, gewicht=3, familie='land')     # Fenster ohne Glas mit zwei gestrichenen Brettläden: einer offen, einer zu
    b.zug([(0, 0), (0, -.20)], LO, 'lehm')
    b.quader(-WO / 2 - .18, HO, 0, WO / 2 + .18, HO + .10, .025, 'holz', ohne='h')
    b.zug([(0, -.03), (-.05, -.03), (-.05, -.09)], LO, 'holz')
    b.scheibe(LO, -.20, 'dunkel')
    b.viereck((.0, 0, -.06), (WO / 2 - .05, 0, -.06), (WO / 2 - .05, HO - .05, -.06), (.0, HO - .05, -.06), 'bretter')
    blatt(b, [(-WO / 2 - .34, .02, .05), (-WO / 2 + .0, .02, .0), (-WO / 2 + .0, HO - .03, .0), (-WO / 2 - .34, HO - .03, .05)], 'bretter')
    gitter(b, -WO / 2, 0, 0, HO, -.12, 0, 2, 'holz', d=.03)

    # ---------- Erdgeschoss ----------
    WD, HD, SD = 1.5, 2.15, .15
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)

    def stufe(b, w, sitz, aus=.38, mat='beton'):
        b.quader(-w / 2 - .25, -sitz, 0, w / 2 + .25, 0, aus, mat, ohne='hu')

    b = K.teil('eg_duka_zu', 'eg', art='laden', loch=LD, sitz=SD, gewicht=2.5, boden=1, dado=1)   # Laden geschlossen: zweiflüglige Stahlblechtür mit Vorhängeschloss
    b.zug(BANDT, LD, 'putz_a')
    tuerblatt(b, -WD / 2, -.012, 0, HD, -.10); tuerblatt(b, .012, WD / 2, 0, HD, -.10)
    b.quader(-.03, 0, -.10, .03, HD, -.075, 'stahl', ohne='hou')
    b.quader(-.07, .98, -.075, .07, 1.06, -.055, 'eisen', ohne='h'); b.quader(-.03, .88, -.075, .03, .98, -.04, 'eisen', ohne='ho')
    stufe(b, WD, SD); dado(b, -1.1, -WD / 2 - .10, SD); dado(b, WD / 2 + .10, 1.1, SD)

    b = K.teil('eg_duka_auf', 'eg', art='laden', loch=LD, sitz=SD, gewicht=3, boden=1, dado=1)    # Laden offen: Flügel aufgeschlagen, Theke mit Gitter, Regale, gelbe Kanister vor der Tür
    b.zug(BANDT, LD, 'putz_a')
    b.zug([(0, -.12), (0, -.85)], LD, 'innen'); b.scheibe(LD, -.85, 'ware')
    for s in (-1, 1):
        blatt(b, [(s * WD / 2, 0, .0), (s * (WD / 2 + .09), 0, .72), (s * (WD / 2 + .09), HD, .72), (s * WD / 2, HD, .0)], 'stahl')
    b.viereck((-WD / 2, 0, -.30), (WD / 2, 0, -.30), (WD / 2, .95, -.30), (-WD / 2, .95, -.30), 'bretter')
    b.quader(-WD / 2, .95, -.40, WD / 2, .99, -.24, 'holz', ohne='hlru')
    gitter(b, -WD / 2, .99, WD / 2, HD, -.32, 2, 5)
    for x, z, h in ((1.0, .13, .40), (1.0, .36, .40), (.99, .60, .34)):
        b.quader(x - .11, -SD, z - .09, x + .11, -SD + h, z + .09, 'gelb', ohne='u')
        b.quader(x - .03, -SD + h, z - .03, x + .03, -SD + h + .05, z + .03, 'gelb', ohne='u')
    stufe(b, WD, SD); dado(b, -1.1, -WD / 2 - .10, SD); dado(b, WD / 2 + .10, 1.1, SD)

    WR, HR, SR = 2.2, 2.3, .08
    LR = bogen('gerade', -WR / 2, WR / 2, 0, HR)
    b = K.teil('eg_rolltor', 'eg', art='laden', loch=LR, sitz=SR, gewicht=.8, boden=1, breit=1)   # breiter Laden mit Rolltor, halb hochgezogen
    b.zug([(.07, 0), (.07, .015), (0, .015), (0, -.14)], LR, 'beton')
    b.zug([(0, -.14), (0, -.9)], LR, 'innen'); b.scheibe(bogen('gerade', -WR / 2, WR / 2, 0, 1.25), -.9, 'ware')
    b.scheibe([(-WR / 2, 1.2), (WR / 2, 1.2), (WR / 2, HR), (-WR / 2, HR)], -.12, 'rolltor')
    b.quader(-WR / 2, 1.14, -.14, WR / 2, 1.2, -.09, 'eisen', ohne='hlr')
    b.quader(-.95, -SR, -.75, -.25, .55, -.35, 'holz', ohne='hu'); b.viereck((-.93, .552, -.37), (-.27, .552, -.37), (-.27, .552, -.73), (-.93, .552, -.73), 'ware')
    b.quader(-WR / 2 - .1, -SR, 0, WR / 2 + .1, 0, .22, 'beton', ohne='hu')

    WE, HE, HEV = .9, 2.05, 2.38
    LE = bogen('gerade', -WE / 2, WE / 2, 0, HEV)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LE, sitz=SD, gewicht=2, boden=1, dado=1)          # Haustür aus Stahlblech, darüber Lüftungssteine, Betonstufe
    b.zug(BANDT, LE, 'putz_a')
    tuerblatt(b, -WE / 2, WE / 2, 0, HE, -.10, riegel=2)
    b.quader(-WE / 2, HE, -.12, WE / 2, HE + .07, -.05, 'beton', ohne='hlr')
    b.scheibe([(-WE / 2, HE + .07), (WE / 2, HE + .07), (WE / 2, HEV), (-WE / 2, HEV)], -.07, 'luftstein')
    b.quader(WE / 2 - .16, .96, -.088, WE / 2 - .08, 1.10, -.06, 'eisen', ohne='h')
    stufe(b, WE, SD); dado(b, -.98, -WE / 2 - .10, SD); dado(b, WE / 2 + .10, .98, SD)

    WH, HH, SHO = .85, 1.95, .12
    LH = bogen('gerade', -WH / 2, WH / 2, 0, HH)
    b = K.teil('eg_tuer_holz', 'eg', art='tuer', loch=LH, sitz=SHO, gewicht=2, boden=1, dado=1)    # Brettertür im Holzrahmen, angelehnt
    b.zug([(0, 0), (0, -.22)], LH, 'lehm')
    b.quader(-WH / 2 - .2, HH, 0, WH / 2 + .2, HH + .12, .03, 'holz', ohne='h')
    b.zug([(0, -.02), (-.07, -.02), (-.07, -.10)], LH[1:] + LH[:1], 'holz', zu=False)
    b.zug([(0, -.22), (0, -.55)], LH, 'dunkel'); b.scheibe(LH, -.55, 'dunkel')
    blatt(b, [(-WH / 2 + .07, 0, -.08), (WH / 2 - .20, 0, -.40), (WH / 2 - .20, HH - .07, -.40), (-WH / 2 + .07, HH - .07, -.08)], 'bretter')
    b.quader(-WH / 2 - .12, -SHO, 0, WH / 2 + .12, 0, .26, 'beton', ohne='hu')
    dado(b, -.9, -WH / 2 - .02, SHO); dado(b, WH / 2 + .02, .9, SHO)

    WU, HU, SU = .6, 1.66, .06
    LU = bogen('gerade', -WU / 2, WU / 2, 0, HU)
    b = K.teil('eg_tuer_huette', 'eg', art='tuer', loch=LU, sitz=SU, gewicht=2, boden=1)          # niedrige, schmale Tür der Hütte: passt auch in die kurzen Wandstücke eines runden Grundrisses
    b.zug([(0, 0), (0, -.20)], LU, 'lehm')
    b.quader(-WU / 2 - .05, HU, 0, WU / 2 + .05, HU + .10, .03, 'holz', ohne='h')
    b.zug([(0, -.02), (-.05, -.02), (-.05, -.09)], LU[1:] + LU[:1], 'holz', zu=False)
    b.zug([(0, -.20), (0, -.5)], LU, 'dunkel'); b.scheibe(LU, -.5, 'dunkel')
    blatt(b, [(-WU / 2 + .05, 0, -.07), (WU / 2 - .16, 0, -.34), (WU / 2 - .16, HU - .05, -.34), (-WU / 2 + .05, HU - .05, -.07)], 'planke')
    b.quader(-WU / 2 - .04, -SU, 0, WU / 2 + .04, 0, .16, 'holz', ohne='hu')                      # Schwelle aus einem Stück Stamm

    b = K.teil('eg_fleck', 'eg', art='fenster', sitz=.45, gewicht=2)                               # Wandfeld ohne Öffnung: frisch ausgebesserter Lehmbewurf
    b.flaeche([(x, y, .004) for x, y in ((-.30, .04), (-.05, .0), (.27, .07), (.33, .36), (.12, .56), (-.22, .50), (-.34, .27))], 'lehm_n')

    b = K.teil('eg_pflock', 'eg', art='fenster', sitz=1.55, gewicht=4)                             # Wandfeld ohne Öffnung: nur ein Holzpflock zum Aufhängen
    stange(b, (0, .0, -.02), (0, .03, .13), .035, 'holz', n=4)

    WG, HG, SG = 2.3, 2.3, .05
    LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LG, sitz=SG, gewicht=.6, boden=1, breit=1)          # Werkstatt: zweiflügliges Stahlblechtor
    b.zug([(.07, 0), (.07, .015), (0, .015), (0, -.12)], LG, 'beton')
    tuerblatt(b, -WG / 2, -.015, 0, HG, -.10, raute=False, riegel=2); tuerblatt(b, .015, WG / 2, 0, HG, -.10, raute=False, riegel=2)
    for s in (-1, 1):
        xa, xb = sorted((s * .08, s * (WG / 2 - .06)))
        balken(b, (xa if s < 0 else xb, .08, -.086), (xb if s < 0 else xa, 1.02, -.086), .05, .012, 'stahl')
    b.quader(-.04, 0, -.10, .04, HG, -.07, 'stahl', ohne='hou')
    b.quader(-.08, 1.0, -.07, .08, 1.09, -.05, 'eisen', ohne='h')

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=2.0)             # Ringbalken aus Beton über der gestrichenen Wand
    b.profil([(0, -.22), (.025, -.22), (.025, 0), (0, 0)], 0, 2.0, 'beton')

    b = K.teil('sims_stroh', 'sims', breite=1.5)       # dicke Traufe des Grasdachs: Unterseite und abgeschnittene Halmenden
    b.profil([(0, -.20), (.50, -.62)], 0, 1.5, 'stroh_u'); b.profil([(.50, -.62), (.58, -.42)], 0, 1.5, 'stroh_k')

    b = K.teil('band', 'band', breite=2.0)             # Deckenrand zwischen den Geschossen
    b.profil([(0, -.12), (.03, -.12), (.03, .12), (0, .12)], 0, 2.0, 'beton')

    b = K.teil('sockel_lehm', 'sockel', breite=2.0, boden=1)   # Fußband der Lehmhäuser: dicker aufgetragen, dunkel gestrichen, hält den Regen aus
    b.profil([(.03, 0), (.024, .28), (.01, .50), (0, .54)], 0, 2.0, 'lehm_a')

    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # dunkel gestrichener Sockel bis Fensterbankhöhe: hält den roten Spritzschmutz aus
    b.profil([(DZ, 0), (DZ, .28), (DZ, 1.0), (0, 1.0)], 0, 2.0, 'dado')

    BV, VT = 2.6, 1.8                                  # Vordach: Stücklänge und Ausladung

    def vordach(name, blech, pfosten, anteil, rund):
        """Pultdach aus Wellblech vor der Ladenzeile, auf Pfosten. Der Ursprung liegt auf der Geschossgrenze; die Pfosten reichen 4 m hinab und enden im Boden"""
        b = K.teil(name, 'lauf', breite=BV, ebene=[1], vorn=1, anteil=anteil)
        ya, yb = -.30, -.74
        b.viereck((0, yb, VT), (BV, yb, VT), (BV, ya, 0), (0, ya, 0), blech)
        b.viereck((BV, yb - .012, VT), (0, yb - .012, VT), (0, ya - .012, 0), (BV, ya - .012, 0), blech)
        balken(b, (0, yb - .02, VT - .20), (BV, yb - .02, VT - .20), .06, .10, 'holz')            # Pfette vorn
        balken(b, (0, ya - .07, .035), (BV, ya - .07, .035), .06, .10, 'holz')                    # Latte an der Wand
        for x in (.45, BV - .45):
            balken(b, (x, ya - .075, .06), (x, yb - .045, VT - .08), .05, .09, 'holz', kappe=True)   # Sparren
        if rund:
            stange(b, (BV / 2, -4.0, VT - .20), (BV / 2, yb - .07, VT - .20), .11, pfosten, n=6)
        else:
            stange(b, (BV / 2, -4.0, VT - .20), (BV / 2, yb - .07, VT - .20), .075, pfosten, n=4)
    vordach('lauf_vordach', 'well', 'stahl', .5, False)
    vordach('lauf_vordach_holz', 'rostblech', 'holz', .5, True)

    b = K.teil('lauf_stufe', 'lauf', breite=2.0, ebene=[0], vorn=1, anteil=.5)         # erhöhter Betonboden vor den Läden
    b.quader(0, 0, 0, 2.0, .15, 1.65, 'beton_d', ohne='hulr')

    BA, HA = 3.0, 3.3
    b = K.teil('arkade', 'arkade', breite=BA)                                          # Laubengang: das Obergeschoss steht auf Betonstützen, unten in der Sockelfarbe
    for s in (-1, 1):
        x0, x1 = sorted((s * BA / 2, s * (BA / 2 - .16)))
        b.quader(x0, 0, -.32, x1, HA - .40, 0, 'putz', ohne='ou' + ('l' if s < 0 else 'r'))
        b.viereck((x0, 0, DZ), (x1, 0, DZ), (x1, 1.0, DZ), (x0, 1.0, DZ), 'putz_a')
    b.quader(-BA / 2, HA - .40, -.32, BA / 2, HA, 0, 'putz', ohne='olr')

    b = K.teil('krone_front', 'krone', breite=8.0)                                     # Blendgiebel der alten Ladenzeilen: gestufte Brüstung mit Jahreszahl
    um = [(0, 0), (8, 0), (8, .78), (7.62, .78), (7.62, .62), (5.5, .62), (5.5, .95), (5.05, .95), (5.05, 1.28), (2.95, 1.28), (2.95, .95), (2.5, .95), (2.5, .62), (.38, .62), (.38, .78), (0, .78)]
    b.flaeche([(x, y, .025) for x, y in um], 'putz')
    b.flaeche([(x, y, -.18) for x, y in reversed(um)], 'putz_d')
    for (xa, ya), (xb, yb) in zip(um[1:], um[2:] + um[:1]):
        b.viereck((xa, ya, .025), (xa, ya, -.18), (xb, yb, -.18), (xb, yb, .025), 'beton')
    b.viereck((3.2, .64, .032), (4.8, .64, .032), (4.8, 1.12, .032), (3.2, 1.12, .032), 'jahr')

    rz = random.Random(11)
    b = K.teil('krone_eisen', 'krone', breite=9.0)                                     # Stützenstümpfe mit Bewehrungseisen: das nächste Geschoss kommt, wenn Geld da ist
    for x in (.2, 3.05, 5.95, 8.8):
        h = .55 + .3 + rz.random() * .4
        b.quader(x - .15, 0, -.28, x + .15, h, .016, 'beton_d', ohne='u')
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            o = (x + sx * .09, h, -.13 + sz * .09)
            stange(b, o, (o[0] + (rz.random() - .5) * .16, h + .45 + rz.random() * .55, o[2] + (rz.random() - .5) * .16), .026, 'rost')

    # ---------- Dach ----------
    b = K.teil('dach_antenne', 'dach', gewicht=3, nur='schraeg')                       # Fernsehantenne am Mast, daneben ein kleines Solarmodul auf dem Blech
    stange(b, (0, -.4, 0), (0, 2.7, 0), .04, 'eisen', n=4); stange(b, (0, 2.6, -.5), (0, 2.6, .5), .025, 'eisen')
    for i, l in enumerate((.56, .48, .44, .40, .36)):
        stange(b, (-l / 2, 2.6, -.45 + i * .22), (l / 2, 2.6, -.45 + i * .22), .014, 'eisen')
    i0 = len(b.v)
    b.quader(.6, .05, -.1, 1.7, .09, .55, 'solar', ohne='u'); stange(b, (.7, 0, .0), (.7, .05, .0), .04, 'eisen'); stange(b, (1.6, 0, .0), (1.6, .05, .0), .04, 'eisen')
    kippe(b, i0)

    b = K.teil('dach_reifen', 'dach', gewicht=1, nur='schraeg')                        # alte Reifen, Steine und eine Bohle halten das Blech im Wind
    i0 = len(b.v)
    for x, z in ((-.9, .3), (.8, -.2)):
        b.dreh([(.31, .0), (.31, .17), (.17, .17), (.17, .02)], x, z, 7, 'reifen')
    for x, z, s in ((-.1, .5, 1.), (.25, -.6, .8), (1.5, .4, 1.1)):
        b.dreh([(.17 * s, .0), (.20 * s, .09 * s), (.11 * s, .19 * s), (.0, .21 * s)], x, z, 5, 'beton_d')
    b.quader(-1.7, .0, -.95, 1.6, .05, -.77, 'holz')
    kippe(b, i0)

    b = K.teil('dach_tank', 'dach', gewicht=3, nur='flach')                            # schwarze Wassertanks auf einem Blocksockel
    b.quader(-.8, -.1, -.8, .8, .7, .8, 'block_d', ohne='u')
    b.dreh([(.58, .7), (.61, .8), (.61, 1.25), (.585, 1.3), (.61, 1.35), (.61, 1.9), (.52, 2.06), (.22, 2.14), (.0, 2.14)], 0, 0, 10, 'tank')
    b.dreh([(.45, -.1), (.47, .0), (.47, 1.05), (.40, 1.17), (.16, 1.23), (.0, 1.23)], 1.55, .15, 8, 'tank')
    stange(b, (.6, .85, 0), (1.1, .85, .12), .04, 'plastik')

    rz = random.Random(5)
    b = K.teil('dach_stuetzen', 'dach', gewicht=3, nur='flach')                        # angefangenes Geschoss: Stützen mit Eisen, ein Stück Blockmauer, ein Stapel Steine
    for x, z in ((-1.6, -1.5), (1.6, -1.5), (-1.6, 1.5), (1.6, 1.5)):
        h = .9 + rz.random() * .7
        b.quader(x - .15, -.1, z - .15, x + .15, h, z + .15, 'beton_d', ohne='u')
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            o = (x + sx * .09, h, z + sz * .09)
            stange(b, o, (o[0] + (rz.random() - .5) * .18, h + .5 + rz.random() * .6, o[2] + (rz.random() - .5) * .18), .026, 'rost')
    b.quader(-1.45, -.1, -1.58, 1.45, .8, -1.43, 'block_d', ohne='u')
    b.quader(.2, -.1, .3, 1.1, .5, .8, 'block_d', ohne='u')

    b = K.teil('dach_haus', 'dach', gewicht=1.5, nur='flach')                          # Treppenhaus aufs Dach mit Blechtür, daneben die Wäscheleine
    b.quader(-1.3, -.1, -1.1, 1.3, 2.25, 1.1, 'putz_d', ohne='uo')
    b.quader(-1.38, 2.25, -1.18, 1.38, 2.37, 1.18, 'beton_d')
    b.viereck((-.42, 0, 1.11), (.42, 0, 1.11), (.42, 1.92, 1.11), (-.42, 1.92, 1.11), 'stahl')
    stange(b, (3.9, -.1, .7), (3.9, 1.95, .7), .05, 'eisen'); stange(b, (1.3, 1.85, .7), (3.9, 1.85, .7), .014, 'eisen')
    for x0, x1, y0, m in ((1.5, 1.95, .95, 'kitenge'), (2.05, 2.35, 1.25, 'tuch_b'), (2.45, 2.95, .85, 'kitenge_b'), (3.05, 3.4, 1.1, 'tuch_w'), (3.45, 3.8, 1.3, 'kitenge')):
        tuch(b, x0, x1, y0, 1.85, .7, m)

    # ---------- Anbauten ----------
    for i in range(5):                                                                 # handgemalte Schilder über Türen und Fenstern im Erdgeschoss
        b = K.teil('anbau_schild_%d' % i, 'anbau', platz='mitte', hoehe=2.50, anteil=.11, geschosse='eg', fern=1)   # knapp über dem Türsturz, bei 3 m Wandhöhe noch unter der Traufe
        z = .006 + .003 * i
        b.viereck((-SW / 2, 0, z), (SW / 2, 0, z), (SW / 2, SH, z), (-SW / 2, SH, z), 'schild_%d' % i)

    b = K.teil('anbau_nase', 'anbau', platz='grenze', hoehe=2.35, anteil=.07, geschosse='eg')    # Nasenschild am Eisenarm
    b.quader(-.02, 0, .16, .02, .45, .94, 'schild_n')
    stange(b, (0, .40, 0), (0, .40, .18), .03, 'eisen'); stange(b, (0, .06, 0), (0, .06, .18), .03, 'eisen')

    for n_, m_ in (('a', 'mal_a'), ('b', 'mal_b')):                                    # gemalte Werbung zwischen den Fenstern
        b = K.teil('anbau_malerei_' + n_, 'anbau', platz='grenze', hoehe=1.05, anteil=.03, geschosse='og', fern=1)
        b.viereck((-.6, 0, .006), (.6, 0, .006), (.6, .9, .006), (-.6, .9, .006), m_)

    b = K.teil('anbau_tank', 'anbau', platz='rand', anteil=.06)                        # Regenwassertank auf einem Eisengestell an der Hausecke
    for sx in (-1, 1):
        for z in (.25, 1.15):
            stange(b, (sx * .45, 0, z), (sx * .45, .9, z), .06, 'rost', n=4)
    b.quader(-.56, .9, .14, .56, .96, 1.26, 'holz')
    b.dreh([(.54, .96), (.56, 1.03), (.56, 1.5), (.54, 1.55), (.56, 1.6), (.56, 2.1), (.48, 2.24), (.2, 2.31), (.0, 2.31)], 0, .70, 10, 'tank')
    stange(b, (-.2, 2.2, .3), (-.2, 3.0, .05), .07, 'plastik', n=4)

    b = K.teil('anbau_schuessel', 'anbau', platz='grenze', hoehe=1.6, anteil=.07, geschosse='og')   # Satellitenschüssel am Wandarm
    sp = schale(b, (.0, .32, .74), (.2, .68, .7), .40, .10, 'plastik')
    stange(b, (0, 0, 0), (0, .05, .5), .04, 'eisen'); stange(b, (0, .05, .5), tuple(sp), .04, 'eisen')

    b = K.teil('anbau_waesche', 'anbau', platz='fenster', hoehe=-.28, anteil=.08, geschosse='og')   # Wäscheleine unter dem Fenster
    stange(b, (-.72, 0, 0), (-.72, 0, .30), .018, 'eisen'); stange(b, (.72, 0, 0), (.72, 0, .30), .018, 'eisen'); stange(b, (-.72, 0, .29), (.72, 0, .29), .012, 'eisen')
    tuch(b, -.62, -.2, -.62, .0, .29, 'kitenge'); tuch(b, -.12, .18, -.46, .0, .29, 'tuch_w'); tuch(b, .27, .66, -.70, .0, .29, 'tuch_b')

    if pruefen():
        return

    # ---------- Kachelbare Flächen ----------
    kachel('putz', 'plastered_wall', 2.0, hell=.82)                       # glatter gestrichener Zementputz
    kachel('block', 'concrete_block_wall_03', 1.81, hell=.30, farbe=(1.03, 1., .95))   # rohe Betonblöcke: unverputzte Häuser, Brandwände, unter abgeplatztem Putz
    kachel('ziegel', 'Bricks101', 2.0, farbe=(.95, .86, .80))             # gebrannte Ziegel vom Feldofen
    kachel('lehm', 'clay_block_wall', 2.0, hell=.82)                      # rissiger Lehmbewurf
    kachel('lehmroh', 'slumped_mortar_brick', 1.77, hell=.22, farbe=(1.35, .95, .68), n=512)   # Lehmziegel unter dem Bewurf
    kachel('flach', 'Concrete036', 4.0, hell=.74, orm=True)               # Betondecke als Flachdach
    kachel('stroh', 'reed_roof_04', 2.5, orm=True)                        # Grasdach
    blechdach('dach', (1.2, 5.0, .9, .3), 3)                               # Stadt: Flickwerk aus neuem, altem, rostigem und gestrichenem Blech
    blechdach('rost', (.3, 1.6, 4.5, .2), 8)                              # Land: überwiegend rostig

    if os.environ.get('RAMPE_KACHELN'):
        return
    alle, netze, zeige = backen(a[2].replace('.png', '-ost.png') if len(a) > 2 else None,
                         reihen=[['eg_duka_auf', 'eg_tuer', 'eg_duka_zu', 'og_stahl_a', 'eg_rolltor', 'eg_tor', 'eg_tuer_holz'], ['og_stahl_a', 'og_balkon', 'og_stahl_b', 'og_bild', 'og_lamelle_a', 'og_lamelle_b', 'og_holzladen'],
                                 ['og_roh_c', 'og_roh_a', 'og_roh_b', 'og_luft', 'og_luke', 'dach_tank', 'dach_antenne']], wand=(.72, .52, .16), akzent=(.06, .12, .32), feld=3.0)

    # ---------- Regeln ----------
    BUNT = ['#e8dcc0', '#eeeae0', '#e9b98f', '#e8c44a', '#f0b429', '#7fb6d9', '#3fb0a6', '#a6d6a0', '#3f9e4d', '#e58aa6', '#c94a7a', '#e2783a', '#c9402f', '#a8a59c', '#b8d4e6', '#d9cfae', '#f2e3b0']
    AKZ = ['#1d4f9c', '#1f6b3a', '#6e1f1e', '#5a3620', '#24262a', '#8c2f1f', '#1c2f5c', '#5e6468', '#1d6a6e', '#7a1f3a']
    ROH = {'name': 'roh', 'kachel': 'block', 'abplatzen': 0, 'feucht': .4, 'algen': .2, 'flecken': .5, 'gewicht': 1, 'farben': ['#ffffff', '#f4efe8', '#ebe6dc', '#fff6ea'], 'familien': ['roh']}
    blech = lambda kachel_, farbe, auf: {'form': 'sattel', 'neigung': NEIG, 'ueberstand': .4, 'ortgang': .3, 'kachel': kachel_, 'farbe': farbe, 'kamine': auf}
    SCHILDER = [T('anbau_schild_%d' % i) for i in range(5)]
    OG_STADT = [T('og_stahl_a'), T('og_stahl_b'), T('og_luft', familie='stahl'), T('og_bild', familie='stahl'), T('og_lamelle_a'), T('og_lamelle_b'), T('og_luft', familie='lamelle', gewicht=.5),
                T('og_roh_c', gewicht=1.2), T('og_roh_a', gewicht=.5), T('og_roh_b', gewicht=.4), T('og_balkon')]

    spielart(alle, netze, 'afrika', OG_STADT + [
        T('eg_duka_zu'), T('eg_duka_auf'), T('eg_rolltor'), T('eg_tor'), T('eg_tuer'), T('og_stahl_a', rolle='eg', art='fenster', sitz=1.1, gewicht=2.5, familie=None), T('og_luft', rolle='eg', art='fenster', gewicht=.3),
        T('sims'), T('band'), T('sockel'), T('lauf_vordach'), T('lauf_stufe'), T('arkade'), T('krone_front'), *DACHTEILE(dach_antenne=3, dach_reifen=1),
        *SCHILDER, T('anbau_nase'), T('anbau_malerei_a'), T('anbau_malerei_b'), T('anbau_tank'), T('anbau_schuessel'), T('anbau_waesche')], {
        'feld': [2.6, 3.4], 'geschoss': 3.0, 'erdgeschoss': 3.8, 'rand': .4,   # hohes Erdgeschoss: Häuser bis 4,5 m bleiben eingeschossig, und Läden passen auch ins gestauchte Erdgeschoss darüber
        'wand': {'name': 'farbe', 'kachel': 'putz', 'mauer': 'block', 'abplatzen': .22, 'feucht': .6, 'algen': .25, 'flecken': .7, 'gewicht': 1, 'familien': ['stahl', 'lamelle']},
        'waende': [ROH], 'brandwand': {'art': 'roh', 'farbe': '#f1ece2'},
        'farben': {'wand': BUNT, 'akzent': AKZ},
        'dach': blech('dach', '#ffffff', .8), 'haus': {'breite': [5, 10], 'traufsprung': .7},
        'balkon': .25, 'balkonGeschosse': [1, 2], 'edel': 0, 'band': .35, 'baender': 'alle', 'dg': 0, 'krone': .3, 'symmetrie': .3,
        'tueren': {'abstand': 7, 'mitte': .4, 'wand': 2.4}, 'arkade': {'anteil': .08, 'tiefe': 1.7}, 'hof': {'fenster': .5},
    }, ['putz', 'block', 'dach'])

    spielart(alle, netze, 'afrika_stadt', OG_STADT[:-1] + [T('og_balkon', gewicht=1),
        T('eg_duka_zu'), T('eg_duka_auf'), T('eg_rolltor', gewicht=2.5), T('eg_tor', gewicht=.8), T('eg_tuer'), T('og_stahl_a', rolle='eg', art='fenster', sitz=1.1, gewicht=1.2, familie=None),
        T('sims'), T('band'), T('sockel'), T('lauf_vordach', anteil=.12), T('lauf_stufe', anteil=.4), T('arkade'), T('krone_eisen'), *DACHTEILE(dach_tank=3, dach_stuetzen=3, dach_haus=1.5),
        *SCHILDER, T('anbau_nase', anteil=.1), T('anbau_malerei_a'), T('anbau_malerei_b'), T('anbau_schuessel', anteil=.1), T('anbau_waesche', anteil=.12)], {
        'feld': [2.7, 3.5], 'geschoss': 3.0, 'erdgeschoss': 3.5, 'rand': .4,
        'wand': {'name': 'farbe', 'kachel': 'putz', 'mauer': 'block', 'abplatzen': .15, 'feucht': .5, 'algen': .25, 'flecken': .55, 'gewicht': 1, 'familien': ['stahl', 'lamelle']},
        'waende': [ROH], 'brandwand': {'art': 'roh', 'farbe': '#f1ece2'},
        'farben': {'wand': BUNT, 'akzent': AKZ},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'flach', 'farbe': '#cfc6b6', 'kamine': 2.2, 'attika': .55}, 'haus': {'breite': [7, 14], 'traufsprung': 3.0},
        'balkon': .6, 'balkonGeschosse': [1, 2, 3, 4, 5, 6, 7, 8], 'edel': 0, 'band': .6, 'baender': 'alle', 'dg': 0, 'krone': .45, 'symmetrie': .25,
        'tueren': {'abstand': 10, 'mitte': .4, 'wand': 2.6}, 'arkade': {'anteil': .4, 'tiefe': 1.9}, 'hof': {'fenster': .6},
    }, ['putz', 'block', 'flach'])

    ERDE = ['#b9855a', '#a8744c', '#c2936a', '#b07a52', '#9c6b48', '#c89a72', '#ad8866']
    spielart(alle, netze, 'afrika_land', [
        T('og_holzladen', gewicht=3), T('og_luke', gewicht=.8), T('og_stahl_a', familie='land', gewicht=2),
        T('eg_tuer_holz', gewicht=2), T('eg_tuer', gewicht=1.2), T('eg_duka_zu', gewicht=.5), T('eg_duka_auf', gewicht=.5),
        T('og_holzladen', rolle='eg', art='fenster', gewicht=3, familie=None), T('og_luke', rolle='eg', art='fenster', gewicht=1.5, familie=None), T('og_stahl_a', rolle='eg', art='fenster', sitz=1.05, gewicht=1.5, familie=None),
        T('sockel'), T('lauf_vordach_holz', anteil=.45), T('lauf_stufe', anteil=.35), *DACHTEILE(dach_reifen=3, dach_antenne=1),
        T('anbau_schild_0', anteil=.03), T('anbau_schild_4', anteil=.03), T('anbau_tank', anteil=.09), T('anbau_waesche', anteil=.08)], {
        # erdgeschoss nicht zu niedrig: ab dem 1,2-fachen macht der Bau zwei gestauchte Geschosse daraus, in die keine Tür mehr passt
        'feld': [2.4, 3.2], 'geschoss': 2.9, 'erdgeschoss': 3.5, 'rand': .5,
        'wand': {'name': 'ziegel', 'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .5, 'algen': .15, 'flecken': .6, 'gewicht': 1.2, 'farben': ['#ffffff', '#f6e8dc', '#ffefe2', '#eadfd6']},
        'waende': [{'name': 'lehm', 'kachel': 'lehm', 'mauer': 'lehmroh', 'abplatzen': .42, 'feucht': .7, 'algen': 0, 'flecken': .9, 'gewicht': 1, 'farben': ERDE},
                   {'name': 'putz', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .4, 'feucht': .7, 'algen': .2, 'flecken': .9, 'gewicht': 1, 'farben': ['#e8dcc0', '#eeeae0', '#b8d4e6', '#a6d6a0', '#e8c44a', '#e9b98f', '#7fb6d9']}],
        'farben': {'wand': ERDE, 'akzent': ['#5a3620', '#3a2a22', '#1d4f9c', '#1f6b3a', '#6e1f1e', '#5e6468', '#8c2f1f']},
        'dach': blech('rost', '#ffffff', 1.1), 'haus': {'breite': [6, 11], 'traufsprung': .5},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .35, 'tueren': {'abstand': 9, 'mitte': .5, 'wand': 2.4}, 'hof': {'fenster': .4},
    }, ['ziegel', 'lehm', 'lehmroh', 'putz', 'rost'])

    spielart(alle, netze, 'afrika_dorf', [
        T('og_luke', gewicht=3), T('og_holzladen', gewicht=1),
        T('eg_tuer_huette'), T('og_luke', rolle='eg', art='fenster', gewicht=.8, familie=None), T('og_holzladen', rolle='eg', art='fenster', gewicht=1.2, familie=None), T('eg_fleck'), T('eg_pflock'),
        T('sockel_lehm'), T('sims_stroh')], {
        # rand klein und die Tür schmal: so bekommt auch eine Rundhütte (Wandstücke um 1 m) genau eine Tür zur Straße. Die meisten Felder bleiben ohne Öffnung
        'feld': [3.0, 4.4], 'geschoss': 3.0, 'erdgeschoss': 3.6, 'rand': .2,
        'wand': {'name': 'lehm', 'kachel': 'lehm', 'mauer': 'lehmroh', 'abplatzen': .38, 'feucht': .75, 'algen': 0, 'flecken': 1},
        'farben': {'wand': ERDE + ['#d9c9a8', '#c7a27c', '#e6dcc6'], 'akzent': ['#3a2a22', '#2a2624', '#5a2a1c', '#4a3324', '#6a3a22', '#33302c']},
        'dach': {'form': 'walm', 'neigung': 40, 'ueberstand': .55, 'kachel': 'stroh', 'farbe': '#cfc4b0', 'kamine': 0},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 14, 'mitte': .6, 'wand': .9}, 'hof': {'fenster': .3},
    }, ['lehm', 'lehmroh', 'stroh'])
    zeige()


# =====================================================================================================================
# Backlauf 2: Südafrika (Kap)
# =====================================================================================================================
def bau_kap():
    global K, BILD
    K = Bausatz('afrika_kap', a[0], AUS)
    BILD = bpy.data.images.load(SCHRIFT)

    # ---------- Materialien ----------
    K.foto('putz', 'Plaster001', 2.0, tint='wand', hell=.80, schmutz=.55, var=.08, streifen=.3, relief=.6, kante=.006, dichte=.6)
    K.foto('putz_d', 'Plaster001', 2.0, tint='wand', hell=.80, schmutz=.55, var=.08, streifen=.3, relief=.6, kante=.006, dichte=.3)
    K.foto('weiss', 'Plaster001', 2.0, hell=.70, farbe=(1., .985, .95), schmutz=.65, var=.08, streifen=.45, relief=.5, kante=.008, dichte=.8)    # weiß gestrichene Putzprofile
    K.foto('weiss_d', 'Plaster001', 2.0, hell=.70, farbe=(1., .985, .95), schmutz=.65, var=.08, streifen=.45, relief=.5, kante=.008, dichte=.35)
    K.foto('beton', 'Concrete036', 2.2, farbe=(1.1, 1.05, .98), schmutz=.6, var=.14, streifen=.4, relief=.6, kante=.007, dichte=.5)
    K.foto('well', 'worn_corrugated_iron', 1.8, hell=.34, farbe=(1., 1., 1.02), schmutz=.3, var=.1, streifen=.15, relief=1.6, kante=0, dichte=.42)
    K.foto('ton', 'Clay002', 2.0, schmutz=.6, var=.12, streifen=.3, relief=.5, kante=.006, dichte=.5)
    K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.66, schmutz=.55, abrieb=.3)
    K.lack('rahmen_d', 'PaintedWood009C', 1.1, tint=None, hell=.66, schmutz=.55, abrieb=.3, dichte=.5)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.5, abrieb=.5, dichte=.85)
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05, schmutz=.5)
    K.lack('rippen', 'PaintedWood009C', 1.1, tint=None, hell=.6, lamellen=.14, schmutz=.6, abrieb=.3, dichte=.6)     # Garagentor aus Blechpaneelen
    K.glas('glas', vorhang=.6)
    K.eisen('eisen')
    K.farbton('eisen_w', (.66, .65, .61), rau=.5, schmutz=.5, var=.1)
    K.farbton('stoep', (.30, .065, .04), rau=.32, schmutz=.6, var=.18, dichte=.4)           # rot gewachster Zementboden der Stoep
    K.farbton('grau', (.13, .13, .135), rau=.6, schmutz=.6, var=.14, dichte=.5)             # dunkel gestrichener Sockel
    K.farbton('plastik', (.74, .73, .69), rau=.5, schmutz=.65, var=.1, dichte=.5)
    schild('schild_cafe', 'CAFE', -.72, 2.50, 1.44, .40, (.70, .68, .60), (.45, .05, .04), (.03, .03, .03), rand=(-1.1, 2.42, 1.1, 2.98), alt=.25)

    def laden(b, x0, x1, y0, y1, z0=.03):
        """Ein Flügel eines Lamellenladens, flach vor der Wand"""
        d, r = .034, .055
        b.quader(x0, y0, z0, x1, y1, z0 + d, 'lack', ohne='hv')
        for xa, xb in ((x0, x0 + r), (x1 - r, x1)):
            b.viereck((xa, y0, z0 + d), (xb, y0, z0 + d), (xb, y1, z0 + d), (xa, y1, z0 + d), 'lack')
        m = (y0 + y1) / 2
        for ya, yb in ((y0, y0 + r * 1.3), (m - r * .6, m + r * .6), (y1 - r, y1)):
            b.viereck((x0 + r, ya, z0 + d), (x1 - r, ya, z0 + d), (x1 - r, yb, z0 + d), (x0 + r, yb, z0 + d), 'lack')
        for ya, yb in ((y0 + r * 1.3, m - r * .6), (m + r * .6, y1 - r)):
            b.viereck((x0 + r, ya, z0 + d * .62), (x1 - r, ya, z0 + d * .62), (x1 - r, yb, z0 + d * .62), (x0 + r, yb, z0 + d * .62), 'lamellen')

    # ---------- Fenster: hohe Schiebefenster mit weißem Putzrahmen ----------
    W, H = 1.0, 1.65
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    FASCHE = [(.12, 0), (.12, .03), (.03, .03), (0, .015), (0, -.14)]

    def schiebefenster(name, gewicht, **meta):
        b = K.teil(name, 'og', loch=L, sitz=.8, gewicht=gewicht, familie='kap', **meta)
        b.zug(FASCHE, L, 'weiss')
        b.profil([(0, -.11), (.07, -.11), (.10, -.08), (.10, -.02), (0, .0)], -W / 2 - .16, W / 2 + .16, 'weiss', enden=True)
        b.fenster(L, .12, 'rahmen', 'glas', nx=2, ny=2, rb=.05, sb=.028)
        b.quader(-W / 2, H / 2 - .035, -.15, W / 2, H / 2 + .035, -.10, 'rahmen', ohne='hlr')      # der obere Flügel sitzt vor dem unteren
        return b
    schiebefenster('og_schiebe', 3)
    b = schiebefenster('og_schiebe_laden', 3)                                          # mit offenen Lamellenläden
    laden(b, -W / 2 - .56, -W / 2 - .13, .0, H); laden(b, W / 2 + .13, W / 2 + .56, .0, H)
    b = schiebefenster('og_schiebe_gitter', 2.5)                                       # mit Einbruchgitter
    gitter(b, -W / 2, 0, W / 2, H, -.05, 6, 1, 'eisen_w')

    # ---------- Erdgeschoss ----------
    WT, HT, HO, ST = .95, 2.08, 2.5, .18
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HO)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LT, sitz=ST, gewicht=2, boden=1)        # Füllungstür mit Oberlicht, davor das Sicherheitsgitter
    b.zug([(.14, 0), (.14, .035), (.03, .035), (0, .02), (0, -.16)], LT, 'weiss')
    b.viereck((-WT / 2, 0, -.14), (WT / 2, 0, -.14), (WT / 2, HT, -.14), (-WT / 2, HT, -.14), 'lack')
    for xa, xb in ((-WT / 2 + .09, -.05), (.05, WT / 2 - .09)):
        for ya, yb in ((.16, .86), (1.0, HT - .12)):
            b.quader(xa, ya, -.14, xb, yb, -.125, 'lack', ohne='h')
    b.quader(-WT / 2, HT, -.16, WT / 2, HT + .07, -.09, 'rahmen', ohne='hlr')
    b.scheibe([(-WT / 2, HT + .07), (WT / 2, HT + .07), (WT / 2, HO), (-WT / 2, HO)], -.14, 'glas')
    b.quader(-.02, HT + .07, -.14, .02, HO, -.12, 'rahmen', ohne='hou')
    gitter(b, -WT / 2 + .02, .02, WT / 2 - .02, HT - .02, -.035, 3, 6, 'eisen', d=.018)
    b.quader(-WT / 2 - .3, -ST, 0, WT / 2 + .3, 0, .42, 'stoep', ohne='hu'); b.quader(-WT / 2 - .3, -ST, .42, WT / 2 + .3, -ST / 2, .70, 'stoep', ohne='hu')

    WG, HG, SG = 2.4, 2.1, .04
    LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
    b = K.teil('eg_garage', 'eg', art='tor', loch=LG, sitz=SG, gewicht=1, boden=1, breit=1)   # Garagentor aus Paneelen
    b.zug([(.0, 0), (0, -.16)], LG, 'putz')
    b.scheibe(LG, -.14, 'rippen')
    b.quader(-.05, .85, -.14, .05, .93, -.11, 'eisen', ohne='h')

    WS, HS, SS = 2.0, 2.3, .12
    LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
    b = K.teil('eg_laden', 'eg', art='laden', loch=LS, sitz=SS, gewicht=.5, boden=1, breit=1)   # Eckladen: Schaufenster mit Gitter, Tür, gemaltes Schild
    b.zug([(.10, 0), (.10, .03), (0, .03), (0, -.15)], LS, 'weiss')
    b.quader(-WS / 2, 0, -.15, -.15, .6, -.10, 'lack', ohne='hlu')
    b.scheibe([(-WS / 2, .6), (-.15, .6), (-.15, HS), (-WS / 2, HS)], -.13, 'glas')
    b.scheibe([(-.15, 0), (WS / 2, 0), (WS / 2, HS), (-.15, HS)], -.13, 'glas')
    for x in (-WS / 2 + .03, -.15, WS / 2 - .03):
        b.quader(x - .04, 0, -.13, x + .04, HS, -.09, 'lack', ohne='hou')
    b.quader(-WS / 2, 2.0, -.13, WS / 2, 2.07, -.09, 'lack', ohne='hlr')
    b.quader(-.11, 0, -.13, WS / 2 - .07, .9, -.115, 'lack', ohne='h')
    gitter(b, -WS / 2 + .07, .62, -.19, 2.0, -.06, 5, 2, 'eisen')
    b.viereck((-1.1, 2.42, .012), (1.1, 2.42, .012), (1.1, 2.98, .012), (-1.1, 2.98, .012), 'schild_cafe')
    b.quader(-WS / 2 - .1, -SS, 0, WS / 2 + .1, 0, .3, 'stoep', ohne='hu')

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=2.0)             # weißes Putzgesims: unter der Traufe oder als Linie unter der Brüstung
    b.profil([(0, -.26), (.03, -.26), (.03, -.16), (.07, -.12), (.07, -.07), (.13, -.03), (.13, 0), (0, 0)], 0, 2.0, 'weiss')

    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # dunkel gestrichener Sockel
    b.profil([(0, 0), (.035, 0), (.035, .50), (.02, .55), (0, .55)], 0, 2.0, 'grau')

    BV, VT = 2.4, 1.9
    b = K.teil('lauf_stoep', 'lauf', breite=BV, ebene=[1], vorn=1, anteil=.5)           # Veranda: geschwungenes Blechdach auf gedrechselten Holzpfosten, Zierbrett mit Zacken
    prof = [(0, -.28), (1.05, -.50), (VT, -.95)]                         # (Ausladung, Höhe): zur Traufe hin steiler
    for (za, ya), (zb, yb) in zip(prof, prof[1:]):
        b.viereck((0, yb, zb), (BV, yb, zb), (BV, ya, za), (0, ya, za), 'well')
        b.viereck((BV, yb - .012, zb), (0, yb - .012, zb), (0, ya - .012, za), (BV, ya - .012, za), 'well')
    PZ = VT - .22
    balken(b, (0, -1.02, PZ), (BV, -1.02, PZ), .07, .12, 'rahmen_d')
    b.dreh([(.05, -4.0), (.05, -2.8), (.07, -2.74), (.038, -2.62), (.055, -1.08)], BV / 2, PZ, 4, 'rahmen_d')
    n = 6
    for i in range(n):                                                                 # Zierbrett: Zackenreihe unter der Pfette
        xa, xb = i * BV / n, (i + 1) * BV / n
        blatt(b, [(xa, -1.08, PZ + .03), ((xa + xb) / 2, -1.26, PZ + .03), (xb, -1.08, PZ + .03)], 'rahmen_d')
    for s in (-1, 1):                                                                  # Winkel zwischen Pfosten und Pfette
        blatt(b, [(BV / 2, -1.08, PZ), (BV / 2 + s * .34, -1.08, PZ), (BV / 2, -1.44, PZ)], 'rahmen_d')

    b = K.teil('lauf_stufe', 'lauf', breite=2.0, ebene=[0], vorn=1, anteil=.6)         # Stoep: erhöhter, rot gewachster Boden vor dem Haus
    b.quader(0, 0, 0, 2.0, .18, 1.7, 'stoep', ohne='hulr')

    # Kapholländischer Giebel: geschweifter Umriss, weißer Wulst am Rand, kleines Fenster
    re = [(2.0, 0), (2.0, .34), (1.86, .40), (1.74, .56), (1.66, .84), (1.50, 1.04), (1.22, 1.12), (1.08, 1.26), (1.02, 1.52), (.96, 1.74), (.74, 1.84)] + [(.56 * math.cos(t), 1.90 + .56 * math.sin(t)) for t in np.linspace(.1, math.pi / 2, 5)]
    um = [(5 + x, y) for x, y in re] + [(5 - x, y) for x, y in reversed(re[:-1])]
    b = K.teil('krone_giebel', 'krone', breite=10.0)
    b.flaeche([(x, y, .03) for x, y in um], 'putz')
    b.flaeche([(x, y, -.22) for x, y in reversed(um)], 'putz_d')
    b.zug([(0, -.22), (0, .075), (-.10, .075), (-.10, .03)], um, 'weiss_d', zu=False)
    b.zug([(.06, 0), (.06, .05), (0, .05)], [(5 + .22 * math.cos(t), 1.55 + .30 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 'weiss_d')
    b.flaeche([(5 + .22 * math.cos(t), 1.55 + .30 * math.sin(t), .035) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 'glas')

    # ---------- Dach ----------
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=1, nur='schraeg')            # verputzter Kamin mit Kragen und zwei Tonaufsätzen
    b.quader(-.34, -.7, -.26, .34, 1.35, .26, 'putz_d', ohne='uo')
    b.quader(-.40, 1.35, -.32, .40, 1.50, .32, 'weiss_d')
    for x in (-.17, .17):
        b.dreh([(.10, 1.50), (.08, 1.78), (.10, 1.82), (.07, 1.86)], x, 0, 6, 'ton')

    # ---------- Anbauten ----------
    b = K.teil('anbau_lampe', 'anbau', platz='grenze', hoehe=2.25, anteil=.08, geschosse='eg')   # Wandlaterne
    stange(b, (0, 0, 0), (0, 0, .22), .026, 'eisen')
    b.dreh([(.0, -.30), (.05, -.28), (.09, -.08), (.03, -.02), (.0, -.02)], 0, .22, 6, 'glas')
    b.dreh([(.09, -.08), (.11, -.07), (.04, .02), (.0, .05)], 0, .22, 6, 'eisen')

    b = K.teil('anbau_schuessel', 'anbau', platz='grenze', hoehe=1.9, anteil=.06, geschosse='alle')   # Satellitenschüssel am Wandarm
    sp = schale(b, (.0, .30, .66), (.1, .62, .75), .36, .09, 'plastik')
    stange(b, (0, 0, 0), (0, .05, .45), .04, 'eisen'); stange(b, (0, .05, .45), tuple(sp), .04, 'eisen')

    if pruefen():
        return

    kachel('putz', 'plastered_wall', 2.0, hell=.82)                       # dieselben Dateien wie im ersten Backlauf: glatter gestrichener Putz,
    kachel('ziegel', 'Bricks101', 2.0, farbe=(.95, .86, .80))             # Ziegel unter dem Putz
    kachel('flach', 'Concrete036', 4.0, hell=.74, orm=True)
    blechdach('kapdach', (3, 1.6, .15, 0), 21)                            # gepflegtes Blechdach, fast ohne Rost; die Farbe kommt aus den Regeln

    if os.environ.get('RAMPE_KACHELN'):
        return
    alle, netze, zeige = backen(a[2].replace('.png', '-kap.png') if len(a) > 2 else None,
                         reihen=[['eg_tuer', 'og_schiebe_gitter', 'eg_laden', 'eg_garage', 'og_schiebe_laden'], ['og_schiebe', 'og_schiebe_laden', 'og_schiebe_gitter', 'dach_kamin', 'og_schiebe']], wand=(.72, .70, .62), akzent=(.05, .16, .12), feld=3.0)

    FENSTER_EG = [T(n, rolle='eg', art='fenster', gewicht=w) for n, w in (('og_schiebe', 2), ('og_schiebe_laden', 2), ('og_schiebe_gitter', 3))]
    KAP = [T('og_schiebe'), T('og_schiebe_laden'), T('og_schiebe_gitter'), T('eg_tuer'), T('eg_garage'), T('eg_laden'), *FENSTER_EG, T('sims'), T('sockel'), T('lauf_stoep'), T('lauf_stufe'), T('krone_giebel'), T('anbau_lampe'), T('anbau_schuessel')]
    spielart(alle, netze, 'afrika_kap', KAP + [T('dach_kamin')], {
        'feld': [2.7, 3.6], 'geschoss': 3.1, 'erdgeschoss': 3.8, 'rand': .5,
        'wand': {'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .04, 'feucht': .22, 'algen': .08, 'flecken': .3},
        'farben': {'wand': ['#f2efe6', '#eeeae0', '#f4f1ea', '#e9e2cf', '#e6d9b8', '#dfe6e2', '#f0e4c8', '#d9c7b0', '#cfdccf', '#f2ddc6'], 'akzent': ['#1f4a35', '#20304f', '#5a2a22', '#2a2c30', '#7a1f1e', '#3c5a6a', '#f0ede4']},
        'dach': {'form': 'walm', 'neigung': 27, 'ueberstand': .35, 'kachel': 'kapdach', 'farbe': '#b9b4ac', 'kamine': .8}, 'haus': {'breite': [6, 11], 'traufsprung': .5},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': .16, 'symmetrie': .6, 'tueren': {'abstand': 9, 'mitte': .7, 'wand': 2.6}, 'hof': {'fenster': .6},
    }, ['putz', 'ziegel', 'kapdach'])
    spielart(alle, netze, 'afrika_bokaap', [x for x in KAP if x[0] != 'eg_garage'] + [T('eg_garage', gewicht=.3)], {
        'feld': [2.5, 3.3], 'geschoss': 3.1, 'erdgeschoss': 3.8, 'rand': .45,
        'wand': {'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .08, 'feucht': .3, 'algen': .1, 'flecken': .4},
        'farben': {'wand': ['#b7d334', '#e8479a', '#27b6c9', '#f4c21f', '#f0802a', '#8a5fb3', '#4aa3e0', '#7fd6b0', '#e2504a', '#f2e24a', '#3f9e6a', '#f29ab8'], 'akzent': ['#f0ede4', '#f0ede4', '#2a2c30', '#20304f', '#1f4a35', '#7a1f1e']},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'flach', 'farbe': '#cfc8bb', 'kamine': 0, 'attika': .75}, 'haus': {'breite': [5, 8.5], 'traufsprung': .6},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': .22, 'symmetrie': .6, 'tueren': {'abstand': 7, 'mitte': .5, 'wand': 2.6}, 'hof': {'fenster': .6},
    }, ['putz', 'ziegel', 'flach'])
    zeige()


schriftbogen(SCHRIFT)
if TEIL != 'kap':
    bau_ost()
if TEIL != 'ost':
    bau_kap()
