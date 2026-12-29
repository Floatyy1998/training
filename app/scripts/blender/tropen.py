# Bausatz Tropen: zwei Backläufe (je ein Satz Bilder und eine GLB), sechs Spielarten. Lauf "tropen" (Holz): tropen, tropen_pazifik, tropen_palm;
# Lauf "tropen_beton" (Stein): tropen_beton, tropen_kolonial, tropen_sanjuan. Die Spielarten verweisen mit "glb" auf die Teile ihres Laufs:
#   tropen           karibische Holzhäuser: kräftig gestrichene Bretter, weiße Eckbretter und Zargen, Lamellenläden, Veranda mit Laubsägewerk auf
#                    gemauerten Pfeilern, zweigeschossig mit Galerie, Wellblechdach als Walm oder Satteldach
#   tropen_kolonial  Ortskerne der Karibik (Willemstad, Bridgetown, Christiansted): zwei bis drei Geschosse, verputzt in Pastell, hohe Lamellentüren,
#                    Holzbalkone mit gedrechselten Stäben und Dach, Bogengänge, Schweifgiebel, Ziegeldach
#   tropen_sanjuan   dieselben Fronten unter Flachdach mit Brüstung, mehr Balkone (Old San Juan, Santo Domingo, Havanna)
#   tropen_beton     Alltag heute: Häuser aus Betonsteinen, Glaslamellen, Einbruchgitter, Lüftungssteine, Balkone, Läden mit Rolltor, Flachdach mit
#                    Bewehrungseisen und Wassertanks
#   tropen_pazifik   Inseln im Pazifik: leichte Holz- und Mattenhäuser auf Stelzen, offene Veranda, Klappläden, weites Blechdach
#   tropen_palm      dieselben Häuser unter Palmblatt (Samoa, Fidschi, Strandhütten); eigene Spielart, weil ein Regelsatz nur eine Dachdeckung kennt
# Zuordnung: Karibik (10..27 Nord, 86..59 West) und Pazifikinseln; genaue Kästen im Bericht. Wandhöhen: tropen 3..4,3 m eingeschossig, 5,3..7,8 m zwei-
# geschossig; kolonial 6..13 m; beton jede Höhe; pazifik und palm 3..4,6 m
# Aufruf: blender -b --factory-startup -P tropen.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_TEIL=holz|stein: welcher Backlauf (Vorgabe holz). RAMPE_SCHNELL=1: grob backen. RAMPE_KACHELN=1: nur die Kacheln schreiben.
# RAMPE_REGELN=1: nur die JSONs der Spielarten neu schreiben (aus <Lauf>_alle.json).
# RAMPE_PROBE=1: nur die rohen Teile rendern (2: nur Flächen und Dreiecke drucken), RAMPE_NUR=name,name: nur diese Teile. RAMPE_OHNE_BILD=1: ohne Vorschaubild
import bmesh, bpy, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb

R = math.radians
a = argumente()
AUS = a[1]
PROBE, NUR = os.environ.get('RAMPE_PROBE'), os.environ.get('RAMPE_NUR')
STEIN = os.environ.get('RAMPE_TEIL') == 'stein'
LAUF = 'tropen_beton' if STEIN else 'tropen'
DRECK = (.13, .115, .085)        # feuchter, grünlich brauner Schmutz: in den Tropen wächst alles zu, roten Staub gibt es kaum
WORTE = ['RUM SHOP', 'MINI MART', 'HARDWARE', 'BAKERY', 'CAFE', 'BAZAR', 'COLD DRINKS', 'BOOKS', 'FARMACIA', 'PANADERIA']   # allgemeine Wörter, keine Marken
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(AUS)), 'tropen-schrift.png')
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
        for mat, dx, dz in ((hell, -.012, 0.), (hell, .012, 0.), (grau, .024, -.02), (grau, .046, -.02)):   # je zweimal leicht versetzt: fette Pinselschrift
            c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.size = 1; c.shear = (.18, .0, .0, .12)[i % 4]; c.space_character = 1.04; c.materials.append(mat)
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
def schild(name, wort, x0, y0, w, h, grund, schrift, schatten=(.02, .02, .02), rand=None, achse='x', alt=.4, dichte=1.):
    """Handgemaltes Schild mit einem Wort aus dem Schriftbogen. x0, y0, w, h: Feld der Schrift auf dem Teil. rand: (xa, ya, xb, yb) des ganzen Schildes, dann läuft eine Linie ringsum.
    achse 'z': Nasenschild quer zur Wand, von beiden Seiten lesbar. alt: wie stark die Farbe abgeblättert ist"""
    k = K._neu(name, None, dichte)
    zeile = WORTE.index(wort)
    wackel = k.mal(k.math('SUBTRACT', k.rauschen(5, 2, versatz=3.3), .5), .012)
    if achse == 'x':
        lage = k.math('SUBTRACT', k.math('FLOORED_MODULO', k.plus(k.x, 1.5), 9.), 1.5)   # beim Backen als ein Netz stehen die Teile in 9 m Abstand: die Lage zählt von der Mitte des eigenen Teils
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
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .78, 1.08)] * 3))
    if alt:
        ab = k.spanne(k.plus(k.rauschen(11, 4, .7, versatz=7.1), k.mal(k.rauschen(1.4, 2, versatz=1.9), .5)), 1.02 - alt * .22, 1.08 - alt * .22)
        c = k.mix(ab, c, (.42, .40, .36))
    c, r, nrm = K._altern(k, c, .6, .5, .08, .4, 0, DRECK, .003, 0, None)
    k.fertig(c, r, nrm)


def luftstein(name, s=.2, tint='wand'):
    """Lüftungssteine aus Beton: je Stein ein Kreuz mit vier dreieckigen Löchern"""
    k = K._neu(name, tint, .9)
    c = k.farbmal(k.bild(K._tex('Concrete036', 'color'), 2.2), tuple(float(.72 / max(x, .02)) for x in K._mittel('Concrete036')))
    fx = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, s)), .5)); fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, s)), .5))
    loch = k.mal(k.spanne(k.plus(fx, fy), .40, .37), k.spanne(k.math('MINIMUM', fx, fy), .05, .07))
    fuge = k.spanne(k.math('MAXIMUM', fx, fy), .47, .5)
    c = k.mix(loch, k.mix(k.mal(fuge, .5), c, (.25, .24, .22)), (.012, .011, .010))
    c, r, nrm = K._altern(k, c, .85, .5, .08, .25, 0, DRECK, .003, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., k.math('MAXIMUM', loch, k.mal(fuge, .3))), 1., .02, nrm))


def lamellenglas(name, abstand=.115):
    """Glaslamellen: schräg stehende Glasstreifen, jeder mit heller Kante und dunklem Spalt"""
    k = K._neu(name, None, .7)
    saege = k.math('FRACT', k.math('DIVIDE', k.y, abstand))
    kante = k.spanne(saege, .10, .20, 1, 0); spalt = k.spanne(saege, .86, .95)
    c = k.mix(kante, k.mix(k.spanne(k.rauschen(.9, 2, versatz=4.4), .3, .7), (.075, .10, .105), (.17, .20, .195)), (.50, .56, .53))
    c = k.mix(spalt, c, (.012, .014, .015))
    k.fertig(c, k.spanne(kante, 0, 1, .07, .4), k.relief(k.mal(saege, abstand * .5), 1., 1.), glas=k.mal(k.math('SUBTRACT', 1., kante), k.math('SUBTRACT', 1., k.mal(spalt, .7))))


def ware(name, bx=.10, by=.34, ton=(.42, .32, .20), misch=.55, hell=.52, hoch=.45):
    """Regale voller Waren. bx, by: Breite und Höhe eines Fachs, ton und misch: gemeinsame Farbe und wie bunt es wird, hoch: Mindesthöhe der Stücke"""
    k = K._neu(name, None, .5)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, bx)), k.math('FLOOR', k.math('DIVIDE', k.y, by)), 0.))
    fx, fy = k.math('FRACT', k.math('DIVIDE', k.x, bx)), k.math('FRACT', k.math('DIVIDE', k.y, by))
    da = k.mal(k.mal(k.math('GREATER_THAN', fy, .07), k.math('LESS_THAN', fy, k.plus(hoch, k.mal(w.outputs['Value'], .90 - hoch)))), k.math('GREATER_THAN', fx, .09))
    c = k.mix(da, (.035, .028, .020), k.farbmal(k.mix(misch, w.outputs['Color'], ton), k.vek(hell, hell, hell)))
    c = k.mix(k.math('LESS_THAN', fy, .07), c, (.16, .11, .07))
    k.fertig(c, .7, None)


def anstrich(name, tint='akzent', hell=.75, lamellen=0., flau=.5, schmutz=.35, abrieb=.3, abriebfarbe=(.34, .28, .21), dichte=.9):
    """Gestrichenes Holz wie K.lack, aber deckender: das Holzfoto scheint nur halb durch (flau), sonst wirken weiße Pfosten marmoriert. lamellen: Abstand der Lamellen"""
    k = K._neu(name, tint, dichte)
    c = k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(hell / max(x, .02)) for x in K._mittel('PaintedWood009C')))
    c = k.mix(flau, c, (hell, hell * .99, hell * .955) if tint is None else (hell, hell, hell))
    nrm0 = None
    if lamellen:
        saege = k.math('FRACT', k.math('DIVIDE', k.y, lamellen))
        c = k.farbmal(c, k.vek(*[k.spanne(saege, 0, .45, .38, 1., weich=True)] * 3))
        nrm0 = k.mal(saege, lamellen * .55)
    c, r, nrm = K._altern(k, c, .55, schmutz, .05, .25, 0, DRECK, .003, abrieb, abriebfarbe)
    if nrm0 is not None:
        nrm = k.relief(nrm0, 1., 1., nrm)
    k.fertig(c, r, k.relief(k.grau(k.bild(K._tex('PaintedWood009C', 'disp'), 1.1, True)), .4, .004, nrm))


def spalier(name, s=.17):
    """Diagonales Lattengitter zwischen den Pfeilern unter dem Haus: weiße Latten, dahinter ist es dunkel"""
    k = K._neu(name, None, .8)
    u, v = k.math('DIVIDE', k.plus(k.x, k.plus(k.y, k.z)), s), k.math('DIVIDE', k.math('SUBTRACT', k.plus(k.x, k.z), k.y), s)
    fu, fv = [k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', q), .5)) for q in (u, v)]
    lu, lv = k.spanne(fu, .24, .20), k.spanne(fv, .24, .20)
    c = k.mix(lv, (.014, .013, .010), (.50, .49, .44)); c = k.mix(lu, c, (.66, .65, .59))
    c, r, nrm = K._altern(k, c, .7, .5, .12, .3, .75, DRECK, 0, 0, None)
    k.fertig(c, r, k.relief(k.math('MAXIMUM', k.mal(lu, .9), k.mal(lv, .6)), 1., .02, nrm))


def fries(name, p=.18, yo=0.):
    """Ausgesägtes Zierbrett: runde Löcher und kleine Rauten in weißem Holz, dahinter Schatten"""
    k = K._neu(name, None, 1.25)
    c = k.mix(.5, k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(.78 / max(x, .02)) for x in K._mittel('PaintedWood009C'))), (.78, .77, .74))
    fx = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, p)), .5); fy = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.math('SUBTRACT', k.y, yo), p)), .5)
    rund = k.math('SQRT', k.plus(k.mal(fx, fx), k.mal(fy, fy)))                      # Loch von knapp 9 cm
    gx = k.math('SUBTRACT', .5, k.math('ABSOLUTE', fx)); raute = k.plus(gx, k.math('ABSOLUTE', fy))
    loch = k.math('MAXIMUM', k.spanne(rund, .26, .22), k.spanne(raute, .16, .12))
    c = k.mix(loch, c, (.05, .05, .048))
    c, r, nrm = K._altern(k, c, .6, .5, .07, .2, 0, DRECK, .002, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., loch), 1., .012, nrm))


def rippenblech(name, farbe, w=.19, dichte=.5):
    """Trapezblech auf den kleinen Vordächern: Rippen in Gefällerichtung, matt gewordene Farbe, wenig Rost"""
    k = K._neu(name, None, dichte)
    f = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, w)), .5))
    berg = k.spanne(f, .20, .12)
    c = k.farbmal(k.mix(k.spanne(f, .12, .22), farbe, tuple(x * .72 for x in farbe)), k.vek(*[k.spanne(k.rauschen(1.6, 3, versatz=2.2), .2, .8, .82, 1.1)] * 3))
    rost = k.mal(k.spanne(k.rauschen(4, 4, .65, versatz=9.1), .56, .74), .75)
    c = k.mix(rost, c, (.20, .085, .035))
    c, r, nrm = K._altern(k, c, .5, .5, .1, .2, 0, DRECK, 0, 0, None)
    k.fertig(c, r, k.relief(berg, 1., .028, nrm))


def leere(name, hoch=1.2):
    """Der Hohlraum unter einem Haus auf Stelzen: fast schwarz, unten der aufgehellte Boden"""
    k = K._neu(name, None, .35)
    g = k.spanne(k.plus(k.y, k.mal(k.rauschen(2.5, 3), .25)), .05, hoch * .62, 1, 0, weich=True)
    k.fertig(k.mix(g, (.010, .009, .008), (.075, .062, .045)), .95, None)


# ---------- Bauhilfen ----------
def fl(b, pkt, mat, nach=(0, 0, 1), beide=False):
    """Fläche, deren Außenseite in Richtung `nach` zeigt; beide: von beiden Seiten zu sehen"""
    p = [np.array(q, float) for q in pkt]
    if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), nach) < 0:
        pkt = pkt[::-1]
    b.flaeche([tuple(q) for q in pkt], mat)
    if beide:
        v = np.array(nach, float) * -.004 / (np.linalg.norm(nach) or 1)
        b.flaeche([tuple(np.array(q, float) + v) for q in pkt[::-1]], mat)


def rechteck(b, x0, y0, x1, y1, z, mat, beide=False):
    fl(b, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, beide=beide)


def seite(b, x, y0, y1, z0, z1, mat, nach):
    """Senkrechte Fläche quer zur Wand; nach: -1 schaut nach links, 1 nach rechts, 0 beide"""
    fl(b, [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], mat, (nach or 1, 0, 0), beide=not nach)


def stange(b, p, q, d, mat, n=3):
    """Dünner Stab zwischen zwei beliebigen Punkten"""
    p, q = np.array(p, float), np.array(q, float)
    ax = (q - p) / np.linalg.norm(q - p)
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat)


def balken(b, p, q, br, ho, mat):
    """Kantholz zwischen zwei beliebigen Punkten, br breit und ho hoch"""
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


def riegel(b, x0, y0, z0, x1, y1, z1, mat):
    """Waagrechtes Kantholz: wie quader ohne Enden, aber die Maserung läuft der Länge nach"""
    balken(b, (x0, (y0 + y1) / 2, (z0 + z1) / 2), (x1, (y0 + y1) / 2, (z0 + z1) / 2), z1 - z0, y1 - y0, mat)


def leiste(b, p, q, d, mat, beide=False):
    """Flacher Stab in der Wandebene (zwei Dreiecke statt eines Rohrs)"""
    (xa, ya, z), (xb, yb, _) = p, q
    l = math.hypot(xb - xa, yb - ya); nx, ny = -(yb - ya) / l * d / 2, (xb - xa) / l * d / 2
    fl(b, [(xa - nx, ya - ny, z), (xb - nx, yb - ny, z), (xb + nx, yb + ny, z), (xa + nx, ya + ny, z)], mat, beide=beide)


def drehe(b, i0, y, z, grad):
    """Kippt alles, was seit Punkt i0 gebaut wurde, um die waagrechte Achse bei (y, z): was darunter hängt, schwingt nach vorn"""
    c, s = math.cos(R(grad)), math.sin(R(grad))
    for i in range(i0, len(b.v)):
        x, yy, zz = b.v[i]
        b.v[i] = (x, y + (yy - y) * c + (zz - z) * s, z + (zz - z) * c - (yy - y) * s)


def blattladen(b, x0, x1, y0, y1, z, mat='lack', lam='lamellen', felder=2, unten=None, d=.035, r=.06, hinten=False):
    """Lamellenladen oder Flügel einer Lamellentür: Rahmen, dazwischen vertiefte Felder. unten: Material des untersten Feldes (feste Füllung bei Türen)"""
    b.quader(x0, y0, z, x1, y1, z + d, mat, ohne='hv')
    for xa, xb in ((x0, x0 + r), (x1 - r, x1)):
        rechteck(b, xa, y0, xb, y1, z + d, mat)
    ys = [y0] + ([y0 + (y1 - y0) * .36] if felder == 2 and unten else [y0 + (y1 - y0) * (i + 1) / felder for i in range(felder - 1)]) + [y1]
    for i, y in enumerate(ys):
        h0, h1 = (0, r * 1.3) if i == 0 else (-r * .6, r * .6) if i < len(ys) - 1 else (-r, 0)
        rechteck(b, x0 + r, y + h0, x1 - r, y + h1, z + d, mat)
        if i:
            u = ys[i - 1] + (r * 1.3 if i == 1 else r * .6)
            rechteck(b, x0 + .012, u - .012, x1 - .012, y + h0 + .012, z + d * .45, unten if unten and i == 1 else lam)   # reicht unter den Rahmen, sonst sieht man schräg hindurch
    if hinten:
        fl(b, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], lam, (0, 0, -1))


def gesims(b, prof, x0, x1, mat):
    """Querschnitt samt Stirnseiten; `enden` in rampe.py dreht die Stirnseiten nach innen, von rechts sähe man in das hohle Brett"""
    b.profil(prof, x0, x1, mat)
    for x, s in ((x0, -1), (x1, 1)):
        fl(b, [(x, y, z) for z, y in prof], mat, (s, 0, 0))


def zarge(b, L, tief, breite=.10, vor=.024, mat='weiss', kopf=.05, bank=.05):
    """Holzzarge um eine Öffnung: Brett auf der Wand, Laibung bis zum Flügel, Tropfleiste oben, Fensterbank unten"""
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    b.zug([(breite, 0), (breite, vor), (0, vor), (0, -tief)], L, mat)
    if kopf:
        yk = y1 + breite
        gesims(b, [(0, yk - .004), (vor + .03, yk - .004), (vor + .045, yk + kopf * .6), (vor + .012, yk + kopf), (0, yk + kopf)], x0 - breite - .025, x1 + breite + .025, mat)
    if bank:
        gesims(b, [(0, y0 - bank), (vor + .02, y0 - bank), (vor + .055, y0 - bank + .012), (vor + .055, y0 - .004), (0, y0 + .014)], x0 - breite - .03, x1 + breite + .03, mat)


def zierbogen(b, x, s, y, r, z, mat='weiss'):
    """Ausgesägte Eckstrebe zwischen Pfosten und Balken: Viertelbogen mit Strahlen zur Ecke. x: Innenkante des Pfostens, s: Richtung, y: Unterkante des Balkens"""
    cx, cy = x + s * r, y - r
    p = lambda t, q: (cx - s * q * math.cos(t), cy + q * math.sin(t), z)
    ts = np.linspace(0, math.pi / 2, 6)
    for t0, t1 in zip(ts, ts[1:]):
        fl(b, [p(t0, r), p(t1, r), p(t1, r - .05), p(t0, r - .05)], mat, beide=True)
    for g in (22, 45, 68):
        t = R(g); re = r / max(math.cos(t), math.sin(t)); dn = .013 / r
        fl(b, [p(t - dn, r - .02), p(t + dn, r - .02), p(t + dn, re), p(t - dn, re)], mat, beide=True)


def zacken(b, x0, x1, y, h, z, n, mat='weiss'):
    """Zackenkante unter einem Brett"""
    w = (x1 - x0) / n
    for i in range(n):
        fl(b, [(x0 + i * w + w * .06, y, z), (x0 + (i + .5) * w, y - h, z), (x0 + (i + 1) * w - w * .06, y, z)], mat, beide=True)


def gelaender(b, x0, x1, y0, y1, z, art='stab', mat='weiss', t=.13):
    """Verandageländer: 'stab' flache Stäbe, 'kreuz' Andreaskreuze, 'dreh' gedrechselte Stäbe"""
    b.quader(x0, y1 - .05, z - .035, x1, y1, z + .035, mat, ohne='lr')
    b.quader(x0, y0, z - .02, x1, y0 + .05, z + .02, mat, ohne='lrh')
    ya, yb = y0 + .05, y1 - .05
    if art == 'kreuz':
        n = max(1, round((x1 - x0) / .72)); w = (x1 - x0) / n
        for i in range(n):
            xa, xb = x0 + i * w, x0 + (i + 1) * w
            leiste(b, (xa, ya, z), (xb, yb, z), .035, mat, True); leiste(b, (xa, yb, z + .008), (xb, ya, z + .008), .035, mat, True)
            if i:
                b.quader(xa - .02, ya, z - .02, xa + .02, yb, z + .02, mat, ohne='ou')
    else:
        n = max(1, round((x1 - x0) / t))
        for i in range(n):
            x = x0 + (i + .5) * (x1 - x0) / n
            if art == 'stab':
                rechteck(b, x - .017, ya, x + .017, yb, z, mat, True)
            else:
                h = yb - ya
                b.dreh([(.016, 0), (.034, h * .30), (.014, h * .52), (.018, h)], x, z, 3, mat, y0=ya)


def stufen(b, x0, x1, y_oben, y_boden, z0, n, tritt, mat):
    h = (y_oben - y_boden) / n
    for i in range(n):
        b.quader(x0, y_boden, z0 + i * tritt, x1, y_oben - i * h, z0 + (i + 1) * tritt, mat, ohne='hu')


def bank(b, w, mat='beton', y=0., aus=.07, ueber=.07):
    b.quader(-w / 2 - ueber, y - .06, 0, w / 2 + ueber, y, aus, mat, ohne='h')


def fuge(b, x, y0, y1, z):
    """Dunkler Streifen hinter dem Spalt zwischen zwei Flügeln: sonst sieht man durch das Haus hindurch"""
    rechteck(b, x - .02, y0, x + .02, y1, z, 'innen')


def fluegeltuer(b, x0, x1, y0, y1, z, mat='lack', lam='lamellen', unten='lack', r=.07):
    """Zwei Lamellenflügel nebeneinander, unten feste Füllung"""
    m = (x0 + x1) / 2
    blattladen(b, x0, m - .004, y0, y1, z, mat, lam, unten=unten, r=r); blattladen(b, m + .004, x1, y0, y1, z, mat, lam, unten=unten, r=r)
    fuge(b, m, y0, y1, z + .004)
    b.quader(m + .03, y0 + 1.0, z + .035, m + .055, y0 + 1.10, z + .065, 'eisen', ohne='h')


# ---------- Eigene Kacheln ----------
def rausch(n, rng, lx, ly=None):
    """Kachelbares weiches Rauschen 0..1; lx, ly = Korngröße in Punkten"""
    fx, fy = np.fft.fftfreq(n)[None, :], np.fft.fftfreq(n)[:, None]
    f = np.exp(-2 * np.pi ** 2 * ((fx * lx) ** 2 + (fy * (ly or lx)) ** 2))
    x = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * f).real
    lo, hi = np.percentile(x, 1), np.percentile(x, 99)
    return np.clip((x - lo) / (hi - lo), 0, 1).astype(np.float32)


def ablegen(schluessel, c, breite, nm=None, orm=None):
    """Schreibt eine Kachel unter eigenem Namen (tropen_k_<Schlüssel>), damit andere Bausätze dasselbe Foto anders einstellen können"""
    d = 'tropen_k_' + schluessel
    schreibe(os.path.join(AUS, d + '_c.webp'), c, 82); schreibe(os.path.join(AUS, d + '_c_k.webp'), halb(c), 80)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    if nm is not None:
        schreibe(os.path.join(AUS, d + '_n.webp'), nm, 82); e['n'] = d + '_n.webp'
    if orm is not None:
        schreibe(os.path.join(AUS, d + '_orm.webp'), orm, 78); e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


def kachel(schluessel, tex, breite, hell=None, farbe=(1, 1, 1), orm=False, n=1024, ab=0., satt=1., relief=1.):
    """Foto als Kachel. hell: farblos auf diese Helligkeit. satt: Farbsättigung (verwittertes Geflecht ist grauer als das Foto). ab: so viel vom oberen Bildrand wegschneiden und die neue Naht überblenden (das Schilfdach trägt oben einen Grasfirst)"""
    def hol(karte, daten):
        p = K._tex(tex, karte)
        if not p:
            return None
        x = lade(p, n, daten)[:, :, :3]
        if ab:
            m = int(n * (1 - ab)); u = 96                                  # Zeile 0 liegt unten; die obersten u Zeilen des Ausschnitts gehen weich in die untersten über
            q = x[:m].copy(); f = np.linspace(0, 1, u)[:, None, None]
            q[:u] = q[:u] * f + q[m - u:] * (1 - f); q = q[:m - u]
            iy = np.linspace(0, len(q), n, endpoint=False); i0 = iy.astype(int); g = (iy - i0)[:, None, None].astype(np.float32)
            x = q[i0] * (1 - g) + q[(i0 + 1) % len(q)] * g
        return x.astype(np.float32)
    lin = von_srgb(hol('color', False))
    if hell:
        lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
    if satt != 1:
        g = (lin @ np.array([.3, .59, .11], np.float32))[:, :, None]; lin = g + (lin - g) * satt
    c = nach_srgb(np.clip(lin * np.array(farbe, np.float32), 0, 1))
    o = None
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0
    nm = hol('normal', True)
    if relief != 1:
        v = nm * 2 - 1; v[:, :, :2] *= relief; nm = v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-4) * .5 + .5
    ablegen(schluessel, c, breite, nm, o)


def wellblech(schluessel='blech', breite=3.04, n=1024, wellen=40):
    """Gestrichenes Wellblech, farblos hell (die Dachfarbe kommt vom Haus): 76 mm Wellen, Tafeln von 0,76 x 1,52 m mit Stoßkante, ausgeblichene Flecken, Rost an Stößen und Schrauben"""
    rng = np.random.default_rng(11)
    zink = von_srgb(lade(K._tex('Metal061C', 'color'), n)[:, :, :3]).mean(2); zink = 1 + (zink / zink.mean() - 1) * .5
    u, v = np.arange(n)[None, :] * np.ones((n, 1)), np.arange(n)[:, None] * np.ones((1, n))
    welle = np.cos(u / n * wellen * 2 * np.pi)
    sp, rh = 4, 2; sw, zh = n / sp, n / rh
    ton = np.ones((n, n), np.float32)
    for r in range(rh):
        for s in range(sp):
            ton[int(r * zh):int((r + 1) * zh), int(s * sw):int((s + 1) * sw)] = rng.uniform(.84, 1.10)
    vy = v % zh                                                             # 0 = Tropfkante der Tafel
    schatten = np.exp(-(zh - vy) / 3.)
    fahne, fleck = rausch(n, rng, 2.5, 60), rausch(n, rng, 14, 26)
    rost = np.clip((fahne * .55 + fleck * .45 - .60) * 4.5, 0, 1) * .75 + np.clip(np.exp(-vy / 26.) * (.3 + fahne) * 1.4 - .35, 0, 1) * .8
    rost = np.clip(rost, 0, 1) * (.55 + .45 * (welle < .1))
    lum = .56 * (.84 + .16 * welle) * ton * zink * (.86 + .28 * rausch(n, rng, 60)) * (1 - .5 * schatten)
    farbe = lum[:, :, None] * np.ones(3)
    farbe = farbe * (1 - rost[:, :, None]) + np.array([.30, .15, .085]) * (.6 + .8 * fleck[:, :, None]) * rost[:, :, None]
    hoehe = welle * .009 + .004 * np.exp(-vy / 5.)
    for r in range(rh):                                                    # Schrauben auf jedem zweiten Wellenberg
        for vy0 in (12, zh * .5):
            for i in range(0, wellen, 2):
                m = ((u - i * n / wellen + n / 2) % n - n / 2) ** 2 + (v - r * zh - vy0) ** 2 < 4.5
                farbe[m] *= .5; hoehe[m] += .004
    px = breite / n
    dx, dy = (np.roll(hoehe, -1, 1) - np.roll(hoehe, 1, 1)) / (2 * px), (np.roll(hoehe, -1, 0) - np.roll(hoehe, 1, 0)) / (2 * px)
    nm = np.stack([-dx, -dy, np.ones_like(dx)], 2); nm /= np.linalg.norm(nm, axis=2, keepdims=True)
    ablegen(schluessel, nach_srgb(np.clip(farbe, 0, 1)), breite, nm * .5 + .5, np.stack([.74 + .26 * (welle * .5 + .5), np.clip(.42 + .5 * rost, 0, 1), np.zeros_like(rost)], 2))


def kacheln():
    if not STEIN:
        kachel('lap', 'brown_planks_05', 1.0, hell=.80)
        kachel('brett', 'white_planks_clean', 1.8, hell=.80)
        kachel('matte', 'bamboo_wall_02', 1.7, farbe=(1.16, 1.12, 1.06), satt=.52)
        kachel('palm', 'reed_roof_04', 2.5, farbe=(.80, .75, .68), orm=True, ab=.12, satt=.7)
        wellblech()
        return
    kachel('putz', 'plastered_wall', 1.0, hell=.68, relief=.5)
    kachel('koralle', 'coral_stone_wall', 2.0, farbe=(1.25, 1.22, 1.15))
    kachel('stein', 'concrete_wall_004', .84, hell=.74, n=512)            # gestrichene Betonsteine: die Fugen zeichnen sich ab
    kachel('block', 'concrete_block_wall_03', 1.81, hell=.34, farbe=(1.02, 1., .95))
    kachel('ziegel', 'clay_roof_tiles_02', 2.5, farbe=(.92, .95, 1.), orm=True)
    kachel('flach', 'Concrete036', 2.2, farbe=(1.1, 1.06, 1.))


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
    mitte = np.array(((sp - 1) * 2.2, 0, -(zl - 1) * 2.8 + 2.0))
    cam.data.ortho_scale = max(sp * 4.4, zl * 5.6 * 16 / 9) * 1.04
    from mathutils import Vector
    richt = Vector((.42, -1, .22)).normalized()
    cam.location = Vector(mitte) + richt * 60
    cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.exposure = -1.2
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print('Probe:', pfad, ' '.join('%d:%s' % (i, t.name) for i, t in enumerate(teile)))


def flaechen():
    """Druckt, wie viel Oberfläche jedes Teil in den Atlas bringt (mit der Dichte gewichtet), und die Dreiecke"""
    mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}
    jem, ges = {}, 0.
    for t in K.teile:
        v, roh_, gew = np.array(t.v, float), 0., 0.
        for idx, m, _ in t.f:
            q = v[idx]
            f = sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2
            roh_ += f; gew += f * mi[m][1] ** 2
            jem[mi[m][0]] = jem.get(mi[m][0], 0.) + f * mi[m][1] ** 2
        ges += gew
        print('  %-18s %6.1f m2  gewichtet %5.1f  %4d Dreiecke' % (t.name, roh_, gew, sum(len(f[0]) - 2 for f in t.f)))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('Gewichtete Fläche zusammen %.1f m2: bei 60 %% Füllung %.0f Punkte je Meter im 2048er Atlas; %d Dreiecke' % (ges, 2048 * math.sqrt(.6 / ges), sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile)))


T = lambda name, **anders: (name, anders)


def spielarten(arten):
    """Schreibt die JSONs: dieselben Bilder und dieselbe GLB, andere Auswahl, Gewichte und Regeln. arten: {Name: ([(Teilname, Angaben, die anders sind; None löscht)], Regeln, Kacheln)}"""
    alle = json.load(open(os.path.join(AUS, LAUF + '_alle.json'), encoding='utf-8'))
    nach = {t['name']: t for t in alle['teile']}
    for name, (liste, regeln, kach) in arten.items():
        teile = []
        for tn, anders in liste:
            t = dict(nach[tn]); t.update(anders)
            teile.append({k: v for k, v in t.items() if v is not None})
        js = dict(alle); js.update(name=name, regeln=regeln, teile=teile, kacheln={k: alle['kacheln'][k] for k in kach})
        if name != LAUF:
            js['glb'] = LAUF
        json.dump(js, open(os.path.join(AUS, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        einmal = {t['name']: t['dreiecke'] for t in teile}
        print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(einmal), sum(einmal.values())))


def tief(name, y, z):
    """Gehört diese Fläche (Mitte in Höhe y, z vor der Wand) nicht ins flache Fernbild? Vordächer und Kragbalken sähen dort platt an die Wand gedrückt aus"""
    if name.startswith(('eg_ver', 'og_galerie', 'eg_p_ver', 'eg_palm')):
        kante = HP + 2.12 if '_p' in name else 2.44 if name == 'og_galerie' else 2.76
        return z > .012 and y > kante or z > 1.8 and y > kante - .60 or name.startswith('eg_ver') and .012 < z < .3 and y > 2.66      # auch die Fensterstürze: sie lugten sonst über den flach gemalten Balken
    if name.startswith('lauf_balkon'):
        return y < -.09 or y > 1.15
    if name == 'eg_tuer':
        return z > .10 and y > 1.2
    if name == 'eg_b_tuer':
        return z > .10 and y > .2
    return False


def backen():
    """Backt alle Teile als EIN Netz (Blender richtet sonst für jedes Teil in jedem Durchgang die ganze Szene neu ein) und legt tropen_alle.json ab"""
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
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
                if aktiv:
                    bm = bmesh.new(); bm.from_mesh(c.data); weg = []
                    for f in bm.faces:
                        m = f.calc_center_median()
                        if tief(o.name.split('.')[0], m.z, -m.y):
                            weg.append(f)
                    bmesh.ops.delete(bm, geom=weg, context='FACES'); bm.to_mesh(c.data); bm.free()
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
    pf = os.path.join(AUS, LAUF + '.json')
    alle = json.load(open(pf, encoding='utf-8')); os.remove(pf)
    for t in alle['teile']:
        if t['rolle'] == 'lauf':
            t['kasten'][5] = 0.                                            # ein Lauf wird an freien Ecken um seine Ausladung verlängert: ein Balkon stünde dann weit über die Hausecke hinaus
        if t['rolle'] == 'ecke':
            u = t['kasten'][5] - .002; t['kasten'][0] += u; t['kasten'][3] -= u       # die Eckbretter greifen um ihre eigene Dicke um die Kante, sonst bleibt dort eine offene Kerbe
        if t['name'] == 'lauf_blende':
            t.pop('flach', None)                                           # ein Vordach von vorn ist nur ein Brett
        if t.get('rahmen') and t.get('boden'):
            t['kasten'][1] = 0.                                            # die Treppe reicht unter das Gelände: zählte das mit, würde das Feld mit Tür anders gestreckt als seine Nachbarn und die Traufen sprängen
    json.dump(alle, open(os.path.join(AUS, LAUF + '_alle.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


# =====================================================================================================================
# Teile
# =====================================================================================================================
NUR_HOLZ = {'pfeiler', 'lap', 'palm', 'bretter', 'lamellen_w', 'tuch', 'blech', 'spalier', 'leere'}
NUR_STEIN = {'putz', 'putz_a', 'putz_w', 'putz_d', 'beton_d', 'block', 'rolltor', 'tank', 'tank_b', 'rost', 'dunkel', 'blech_r', 'luftstein'}


def material():
    """Nur was der Lauf braucht: sonst stünden fremde Fotos in der Quellenliste"""
    aus = NUR_HOLZ if STEIN else NUR_STEIN
    class Q:                                                                 # reicht die Aufrufe an den Bausatz weiter, außer für fremde Materialien
        def __getattr__(s, art):
            return lambda name, *p, **kw: None if name in aus else getattr(K0, art)(name, *p, **kw)
    K0, K = globals()['K'], Q()
    P = dict(schmutz=.28, var=.05, streifen=.3, relief=.3, kante=.006, dreck=DRECK)
    K.foto('putz', 'plastered_wall', 1.0, tint='wand', hell=1.0, dichte=.55, **P)      # heller als die Wandkachel (.68): die eingebackene Verschattung nimmt etwa ein Viertel weg, so schließt der Bogengang ohne Farbsprung an
    K.foto('putz_d', 'plastered_wall', 1.0, tint='wand', hell=.90, dichte=.28, **P)
    K.foto('putz_a', 'plastered_wall', 1.0, tint='akzent', hell=.76, dichte=.5, **P)
    K.foto('putz_w', 'plastered_wall', 1.0, hell=.74, farbe=(1., .985, .94), dichte=.6, **P)                # weiß getünchte Gewände, Gesimse, Pfeiler
    K.foto('pfeiler', 'plastered_wall', 1.0, hell=.62, farbe=(1., .97, .90), schmutz=.7, var=.14, streifen=.6, moos=.7, relief=.8, kante=.01, dreck=DRECK, dichte=.5)   # Pfeiler unter dem Haus, unten grün
    K.foto('beton', 'Concrete036', 2.2, farbe=(1.15, 1.10, 1.02), schmutz=.45, var=.12, streifen=.4, relief=.6, kante=.007, dreck=DRECK, dichte=.5)
    K.foto('beton_d', 'Concrete036', 2.2, farbe=(1.15, 1.10, 1.02), schmutz=.45, var=.12, streifen=.4, relief=.6, kante=.007, dreck=DRECK, dichte=.28)
    K.foto('block', 'concrete_block_wall_03', 1.81, hell=.34, schmutz=.5, var=.1, streifen=.3, relief=1.2, kante=.004, dreck=DRECK, dichte=.4)
    K.foto('lap', 'brown_planks_05', 1.0, tint='wand', hell=.80, schmutz=.4, var=.06, streifen=.2, relief=1.2, kante=0, dreck=DRECK, dichte=.6)
    K.foto('diele', 'hinoki_planks', 1.89, farbe=(.62, .76, 1.02), schmutz=.7, var=.14, streifen=0, relief=1., kante=.003, dreck=DRECK, dichte=.42)
    K.foto('decke', 'white_planks_clean', 1.8, hell=.62, farbe=(1., .99, .95), schmutz=.4, var=.08, streifen=0, relief=1., kante=0, dreck=DRECK, dichte=.3)      # gestrichene Bretter unter dem Verandadach
    K.foto('holz', 'rough_wood', .6, farbe=(1.25, 1.10, .92), schmutz=.5, var=.12, streifen=.2, relief=.8, kante=.004, dreck=DRECK, dichte=.6)
    K.foto('palm', 'thatch_roof_angled', .9, farbe=(2.0, 1.62, 1.22), schmutz=.6, var=.15, streifen=0, relief=1.5, kante=0, dreck=(.10, .08, .06), dichte=.5)
    K.foto('rolltor', 'painted_metal_shutter', 2.0, tint='akzent', hell=.66, schmutz=.6, var=.12, streifen=.5, relief=1.4, kante=.003, dreck=DRECK, dichte=.5)
    anstrich('weiss', None, .80, dichte=.8); anstrich('lack'); anstrich('lamellen', lamellen=.062, dichte=1.15)
    if not STEIN:
        anstrich('lamellen_w', None, .80, lamellen=.062, dichte=1.15)
    K.lack('bretter', 'PaintedWood009C', 1.1, hell=.70, bretter=.14, schmutz=.55, abrieb=.7, dichte=.8)
    K.glas('glas', vorhang=.6)
    K.eisen('eisen')
    K.farbton('eisen_w', (.68, .67, .63), rau=.5, schmutz=.5, var=.1, dichte=.7)
    K.farbton('innen', (.055, .048, .040), rau=.9, schmutz=.3, var=.2, dichte=.3)
    K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
    K.farbton('tank', (.022, .022, .026), rau=.42, schmutz=.3, var=.2, dichte=.35)
    K.farbton('tank_b', (.035, .12, .30), rau=.45, schmutz=.4, var=.2, dichte=.35)
    K.farbton('plastik', (.74, .73, .69), rau=.5, schmutz=.6, var=.1, dichte=.5)
    K.farbton('rost', (.21, .10, .05), rau=.9, schmutz=.3, var=.3, dichte=.6)
    K.farbton('tuch', (.10, .30, .36), rau=.9, schmutz=.3, var=.2, dichte=.45)
    lamellenglas('lglas'); ware('ware'); ware('ware_brot', .21, .36, (.52, .27, .09), .86, .85, .30); fries('fries')
    if STEIN:
        ware('ware_fl', .085, .36, (.16, .30, .12), .55, .60, .62); ware('ware_buch', .045, .30, (.40, .30, .22), .35, .55, .66)
        luftstein('luftstein'); rippenblech('blech_r', (.36, .075, .05), dichte=.42)
    else:
        spalier('spalier'); leere('leere'); rippenblech('blech', (.50, .51, .50))


def bau():
    global K, BILD
    K = Bausatz(LAUF, a[0], AUS)
    BILD = bpy.data.images.load(SCHRIFT)
    material()
    for f in (teile_kolonial, teile_beton) if STEIN else (teile_holz, teile_pazifik):
        f()
    if STEIN:
        schuessel()


FB = .6                                                                      # Fußboden der Holzhäuser über dem Gelände


def pultdach(b, w, zv, y0, y1, blech='blech', unter='decke', stirn='weiss', d=.05, wangen='weiss'):
    """Schleppdach von der Wand (Höhe y0) bis zv vor der Wand (Höhe y1): Blech, Untersicht, Zierbrett an der Traufe, Randsparren"""
    h = w / 2
    fl(b, [(-h, y0, 0), (h, y0, 0), (h, y1, zv), (-h, y1, zv)], blech, (0, 1, .3))
    fl(b, [(-h, y0 - d, 0), (h, y0 - d, 0), (h, y1 - d, zv), (-h, y1 - d, zv)], unter, (0, -1, -.3))
    fl(b, [(-h, y1 - d, zv), (h, y1 - d, zv), (h, y1, zv), (-h, y1, zv)], blech, (0, 0, 1))
    if stirn:
        rechteck(b, -h, y1 - .15, h, y1 - .02, zv - .03, stirn, True); zacken(b, -h, h, y1 - .15, .06, zv - .03, max(4, round(w / .16)), stirn)
    if wangen:
        for s in (-1, 1):
            fl(b, [(s * h, y0 - .02, 0), (s * h, y1, zv - .04), (s * h, y1 - .11, zv - .04), (s * h, y0 - .15, 0)], wangen, (s, 0, 0), True)


def veranda(name, rolle, tuer, dach, hoch=3.6, gel='stab', **meta):
    """Verandafeld von Boden bis Decke (Breite 2,7 m). dach: eigenes Schleppdach (eingeschossig), sonst Pfosten bis zur Galerie darüber. rolle 'og': Galerie im Obergeschoss, der Boden kragt vor"""
    VW, VT, og = 2.7, 1.75, rolle == 'og'
    y0 = .14 if og else FB
    x = VW / 2
    L = bogen('gerade', -.60, .60, y0 + .02, y0 + (2.12 if og else 2.2)) if tuer else bogen('gerade', -.475, .475, y0 + .80, y0 + 2.12)
    b = K.teil(name, rolle, art='tuer' if tuer and not og else 'fenster', rahmen=1, breite=VW, boden=0 if og else 1, loch=L, **meta)
    zarge(b, L, .06, bank=0 if tuer else .05)
    if tuer:
        fluegeltuer(b, L[0][0], L[1][0], L[0][1], L[2][1], -.055)
    else:
        blattladen(b, L[0][0], -.003, L[0][1], L[2][1], -.05); blattladen(b, .003, L[1][0], L[0][1], L[2][1], -.05); fuge(b, 0, L[0][1], L[2][1], -.046)
    zp, pb = VT - .10, .055
    # Boden, darunter Pfeiler und Lattengitter
    b.quader(-x, y0 - .11, 0, x, y0, VT, 'diele', ohne='hlr' + ('' if og else 'u'))
    for s in (-1, 1):
        seite(b, s * x, y0 - .11, y0, 0, VT, 'diele', s)
        if og:
            continue
        b.quader(min(s * x, s * (x - .17)), 0, VT - .36, max(s * x, s * (x - .17)), y0 - .11, VT - .03, 'pfeiler', ohne='hou')
        seite(b, s * x, 0, y0 - .11, 0, VT - .36, 'spalier', s)
    if og:
        rechteck(b, -x, y0 - .14, x, y0 + .02, VT + .015, 'weiss'); fl(b, [(-x, y0 + .02, VT + .015), (x, y0 + .02, VT + .015), (x, y0 + .02, VT - .01), (-x, y0 + .02, VT - .01)], 'weiss', (0, 1, 0))
        for i in range(3):                                                     # Balkenlage unter der Galerie
            bx = -x + VW * (i + .5) / 3
            b.quader(bx - .04, 0, .02, bx + .04, .035, VT - .02, 'weiss', ohne='oh')
    else:
        rechteck(b, -x + .17, 0, x - .17, y0 - .11, VT - .12, 'spalier')
    # Pfosten, Balken, Zierwerk
    yt = 2.62 if dach and not og else 2.30 if og else hoch - .16               # Unterkante des Balkens
    for s in (-1, 1):
        b.quader(min(s * x, s * (x - pb)), y0, zp - pb, max(s * x, s * (x - pb)), yt, zp + pb, 'weiss', ohne='ou' + ('r' if s > 0 else 'l'))
        seite(b, s * x, y0, yt, zp - pb, zp + pb, 'weiss', s)
        zierbogen(b, s * (x - pb), -s, yt - .24, .40, zp)
    b.quader(-x, yt, zp - .05, x, yt + .13, zp + .05, 'weiss', ohne='lro')
    rechteck(b, -x + pb, yt - .20, x - pb, yt, zp + .012, 'fries', True)
    zacken(b, -x + pb, x - pb, yt - .20, .07, zp + .012, 14)
    b.quader(-x + pb, yt - .25, zp - .015, x - pb, yt - .20, zp + .03, 'weiss', ohne='lrh')
    # Geländer, bei der Tür nur neben der Treppe
    if tuer and not og:
        for s in (-1, 1):
            xa, xb = sorted((s * .66, s * (x - pb)))
            gelaender(b, xa, xb, y0 + .10, y0 + .88, zp, gel)
            b.quader(s * .66 - .035, y0, zp - .035, s * .66 + .035, y0 + .96, zp + .035, 'weiss', ohne='u')
        stufen(b, -.62, .62, y0 - .2, 0, VT, 2, .29, 'beton')
    else:
        gelaender(b, -x + pb, x - pb, y0 + .10, y0 + .88, zp, gel)
    if dach:
        if og:
            pultdach(b, VW, VT + .24, 2.67, 2.38)                             # tief genug, dass die Traufe des Hauses darüber hinwegläuft
            b.quader(-x, 2.67, 0, x, 2.9, .02, 'weiss', ohne='hlru')
        else:
            pultdach(b, VW, VT + .24, 3.36, 2.70)
            b.quader(-x, 3.36, 0, x, hoch, .02, 'weiss', ohne='hlru')
    return b


def teile_holz():
    W, H = .95, 1.35
    L = bogen('gerade', -W / 2, W / 2, 0, H)

    b = K.teil('og_laden_zu', 'og', loch=L, sitz=.80, gewicht=3, familie='laden')                       # Lamellenläden geschlossen, wie mittags bei Hitze
    zarge(b, L, .05)
    blattladen(b, -W / 2, -.003, 0, H, -.045); blattladen(b, .003, W / 2, 0, H, -.045); fuge(b, 0, 0, H, -.041)

    b = K.teil('og_laden_auf', 'og', loch=L, sitz=.80, gewicht=2.2, familie='laden')                    # Läden offen vor der Wand, dahinter ein weißes Schiebefenster
    zarge(b, L, .10)
    b.fenster(L, .09, 'weiss', 'glas', nx=2, ny=2, rb=.045, sb=.035)
    for s in (-1, 1):
        xa, xb = sorted((s * (W / 2 + .06), s * (W / 2 + .06 + W / 2)))
        blattladen(b, xa, xb, .0, H, .03)

    b = K.teil('og_klappe', 'og', loch=L, sitz=.80, gewicht=2.4, familie='klappe')                      # Bahama-Laden: oben angeschlagen, unten mit Stöcken ausgestellt
    zarge(b, L, .10, kopf=0)
    b.fenster(L, .09, 'weiss', 'glas', nx=1, ny=2, rb=.045, sb=.04)
    i0 = len(b.v)
    blattladen(b, -W / 2 - .09, W / 2 + .09, -.02, H + .09, .035, r=.07, hinten=True)
    b.quader(-.03, .05, .07, .03, H + .04, .072, 'lack', ohne='hlrou')
    drehe(b, i0, H + .09, .035, 33)
    b.quader(-W / 2 - .12, H + .08, 0, W / 2 + .12, H + .13, .06, 'weiss', ohne='h')
    for s in (-1, 1):
        stange(b, (s * (W / 2 + .03), .10, .03), (s * (W / 2 + .03), .20, .70), .022, 'weiss')

    WJ, HJ = 1.3, 1.15
    LJ = bogen('gerade', -WJ / 2, WJ / 2, 0, HJ)
    b = K.teil('og_jalousie', 'og', loch=LJ, sitz=.95, gewicht=1.6, familie='klappe')                   # breites Fenster mit verstellbaren Holzlamellen in zwei Feldern
    zarge(b, LJ, .06)
    for xa, xb in ((-WJ / 2, -.02), (.02, WJ / 2)):
        blattladen(b, xa, xb, 0, HJ, -.055, 'weiss', 'lamellen_w', felder=1, r=.05)
    b.quader(-.03, 0, -.06, .03, HJ, .0, 'weiss', ohne='hou')

    def tritt(b):
        """Betonpodest mit zwei Stufen vor der Haustür"""
        b.quader(-.93, -FB, 0, .93, 0, .55, 'beton', ohne='hu')
        stufen(b, -.62, .62, -.2, -FB, .55, 2, .29, 'beton')

    WT, HT = 1.15, 2.0
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LT, sitz=FB, gewicht=1, boden=1)                       # Haustür ohne Veranda: Lamellentür, kleines Vordach auf Konsolen
    zarge(b, LT, .06, bank=0, kopf=0)
    fluegeltuer(b, -WT / 2, WT / 2, 0, HT, -.055); tritt(b)
    pultdach(b, 1.9, .95, HT + .20, HT - .04, wangen=None)
    for s in (-1, 1):
        stange(b, (s * .82, HT - .52, .02), (s * .82, HT - .05, .80), .05, 'weiss', n=4)
        fl(b, [(s * .95, HT + .18, 0), (s * .95, HT - .08, .92), (s * .95, HT - .12, .92), (s * .95, HT + .12, 0)], 'weiss', (s, 0, 0), True)

    WE, HE = 1.0, 2.05
    LE = bogen('gerade', -WE / 2, WE / 2, 0, HE)
    b = K.teil('eg_tuer_feld', 'eg', art='tuer', loch=LE, sitz=FB, gewicht=.8, boden=1)                  # einflügelige Füllungstür, darüber ein schmales Oberlicht
    zarge(b, LE, .06, bank=0); tritt(b)
    rechteck(b, -WE / 2, 0, WE / 2, 1.74, -.055, 'lack'); rechteck(b, -WE / 2, 1.74, WE / 2, HE, -.058, 'glas')
    b.quader(-WE / 2, 1.72, -.058, WE / 2, 1.79, -.01, 'weiss', ohne='hlr')
    for x in (-WE / 6, WE / 6):
        b.quader(x - .015, 1.79, -.058, x + .015, HE, -.03, 'weiss', ohne='hou')
    for s in (-1, 1):
        for u, v in ((.12, .74), (.86, 1.62)):
            xa, xb = sorted((s * .045, s * (WE / 2 - .09)))
            b.quader(xa, u, -.055, xb, v, -.025, 'lack', ohne='h')
    b.quader(WE / 2 - .075, .92, -.055, WE / 2 - .045, 1.04, -.015, 'eisen', ohne='h')

    WH, HH = 1.0, 2.0
    LH = bogen('gerade', -WH / 2, WH / 2, 0, HH)
    b = K.teil('eg_tuer_halb', 'eg', art='tuer', loch=LH, sitz=FB, gewicht=.7, boden=1)                  # geteilte Tür: unten zu, der obere Flügel steht offen, innen ein halber Vorhang
    zarge(b, LH, .10, bank=0); tritt(b)
    rechteck(b, -WH / 2, .9, WH / 2, HH, -.50, 'innen')
    for s in (-1, 1):
        seite(b, s * WH / 2, .9, HH, -.50, -.10, 'innen', -s)
    fl(b, [(-WH / 2, HH, -.1), (WH / 2, HH, -.1), (WH / 2, HH, -.5), (-WH / 2, HH, -.5)], 'innen', (0, -1, 0))
    fl(b, [(-WH / 2, .9, -.22), (-.10, .9, -.22), (-.02, HH, -.22), (-WH / 2, HH, -.22)], 'tuch')
    b.quader(-WH / 2, 0, -.10, WH / 2, 1.0, -.055, 'lack', ohne='hlru'); b.quader(-WH / 2 + .10, .14, -.055, WH / 2 - .10, .86, -.03, 'lamellen', ohne='h')
    b.quader(-WH / 2 + .02, 1.0, -.12, WH / 2 - .02, 1.035, -.02, 'weiss', ohne='h')
    blattladen(b, WH / 2 + .11, WH / 2 + .11 + WH, 1.02, HH, .03, felder=1)

    WB, HB = 1.7, 1.1
    LB = bogen('gerade', -WB / 2, WB / 2, 0, HB)
    def bude(name, sch, wort, grund, schrift, waren, alt):
        """Verkaufsluke: Klappe hoch, Brett als Theke, gemaltes Schild"""
        schild(sch, wort, -.88, HB + .21, 1.76, .30, grund, schrift, (.02, .02, .02), rand=(-1.05, HB + .16, 1.05, HB + .56), alt=alt)
        b = K.teil(name, 'eg', art='laden', loch=LB, sitz=1.12, gewicht=.5, boden=1, vorn=1)
        zarge(b, LB, .12, bank=0, kopf=0)
        rechteck(b, -WB / 2, 0, WB / 2, HB, -.42, waren)
        for s in (-1, 1):
            seite(b, s * WB / 2, 0, HB, -.42, -.12, 'innen', -s)
        fl(b, [(-WB / 2, 0, -.12), (WB / 2, 0, -.12), (WB / 2, 0, -.42), (-WB / 2, 0, -.42)], 'innen', (0, 1, 0)); fl(b, [(-WB / 2, HB, -.12), (WB / 2, HB, -.12), (WB / 2, HB, -.42), (-WB / 2, HB, -.42)], 'innen', (0, -1, 0))
        riegel(b, -WB / 2 - .15, -.05, 0, WB / 2 + .15, .0, .36, 'holz')
        for s in (-1, 1):
            seite(b, s * (WB / 2 + .15), -.05, 0, 0, .36, 'holz', s); stange(b, (s * .6, -.42, .01), (s * .6, -.06, .30), .045, 'holz', 4)
        i0 = len(b.v)
        b.quader(-WB / 2, .02, .03, WB / 2, HB + .03, .065, 'bretter')
        drehe(b, i0, HB + .05, .03, 74)
        for s in (-1, 1):
            stange(b, (s * (WB / 2 - .06), .30, .02), (s * (WB / 2 - .06), HB - .22, .92), .03, 'holz')
        b.quader(-1.05, HB + .16, 0, 1.05, HB + .56, .03, sch, ohne='h')
    bude('eg_bude', 'schild_rum', 'RUM SHOP', (.72, .50, .05), (.42, .03, .03), 'ware', .35)
    bude('eg_bude_brot', 'schild_brot', 'BAKERY', (.70, .66, .55), (.05, .16, .34), 'ware_brot', .3)

    veranda('eg_ver_tuer', 'eg', True, True, gewicht=1)
    veranda('eg_ver_fen', 'eg', False, True, gewicht=1000)
    veranda('eg_gal_tuer', 'eg', True, False, gel='kreuz', gewicht=1)
    veranda('eg_gal_fen', 'eg', False, False, gel='kreuz', gewicht=1000)
    veranda('og_galerie', 'og', True, True, gel='kreuz', gewicht=.001, familie='galerie_og')

    b = K.teil('lauf_galerie', 'lauf', breite=2.7, ebene=[1], anteil=1, vorn=1, reihe='galerie_og')                          # schmale Leiste an der Wand; sie schaltet das Geschoss darüber auf die Galerie um
    b.quader(0, -.06, 0, 2.7, .0, .035, 'weiss', ohne='hlr')

    b = K.teil('sims_holz', 'sims', breite=2.7)                                                          # Friesbrett unter der Traufe
    b.quader(0, -.20, 0, 2.7, 0, .03, 'weiss', ohne='hlro')

    b = K.teil('ecke_holz', 'ecke', breite=.13)
    b.quader(-.091, 0, 0, .091, 2.9, .026, 'weiss', ohne='hou')

    b = K.teil('sockel_holz', 'sockel', breite=1.8)                                                      # gemauerte Pfeiler, dazwischen Lattengitter, darüber der Schwellbalken
    b.quader(0, 0, 0, .34, FB - .10, .06, 'pfeiler', ohne='hou')
    rechteck(b, .34, 0, 1.8, FB - .10, .012, 'spalier')
    b.quader(0, FB - .10, 0, 1.8, FB + .02, .045, 'weiss', ohne='hlr')



def schuessel():
    """Schüssel auf einem Mast, steht auf dem Flachdach"""
    b = K.teil('dach_schuessel', 'dach', gewicht=1.2)
    n, c, r = 9, np.array((0., 1.22, .12)), .36
    d = np.array((.25, .55, .8)); d /= np.linalg.norm(d)
    e1 = np.cross(d, (0, 1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    rand = [c + r * (math.cos(2 * math.pi * i / n) * e1 + math.sin(2 * math.pi * i / n) * e2) for i in range(n)]
    for i in range(n):
        fl(b, [tuple(c - d * .07), tuple(rand[i]), tuple(rand[(i + 1) % n])], 'plastik', tuple(d), True)
    stange(b, (0, -.05, -.05), (0, 1.12, -.05), .05, 'eisen_w', 5); stange(b, (0, 1.08, -.05), tuple(c - d * .07), .035, 'eisen_w', 4); stange(b, tuple(rand[2]), tuple(c + d * .24), .016, 'eisen_w')


# ---------------------------------------------------------------------------------------------------------------------
def teile_kolonial():
    WK, HK = 1.05, 1.85
    LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
    GEW = [(.15, 0), (.15, .035), (.02, .035), (0, .02), (0, -.16)]                                       # breites, weiß getünchtes Putzgewände

    def verdachung(b, w, y):
        gesims(b, [(0, y), (.05, y), (.07, y + .05), (.15, y + .07), (.15, y + .11), (0, y + .15)], -w / 2 - .22, w / 2 + .22, 'putz_w')

    def bankprofil(b, w):
        gesims(b, [(0, -.14), (.05, -.14), (.09, -.06), (.09, 0), (0, .01)], -w / 2 - .2, w / 2 + .2, 'putz_w')

    b = K.teil('og_k_zu', 'og', loch=LK, sitz=.58, gewicht=2, familie='hoch')                            # hohes Fenster, Lamellenläden zu
    b.zug(GEW, LK, 'putz_w'); bankprofil(b, WK); verdachung(b, WK, HK + .15)
    blattladen(b, -WK / 2, -.003, 0, HK, -.10); blattladen(b, .003, WK / 2, 0, HK, -.10); fuge(b, 0, 0, HK, -.096)

    b = K.teil('og_k_auf', 'og', loch=LK, sitz=.58, gewicht=2, familie='hoch')                           # Läden aufgeschlagen, dahinter weißes Fenster
    b.zug(GEW, LK, 'putz_w'); bankprofil(b, WK); verdachung(b, WK, HK + .15)
    b.fenster(LK, .12, 'weiss', 'glas', nx=2, ny=4, rb=.055, sb=.035)
    for s in (-1, 1):
        xa, xb = sorted((s * (WK / 2 + .02), s * (WK / 2 + .02 + WK / 2)))
        blattladen(b, xa, xb, .02, HK, .045)

    WD, HD = 1.2, 2.4
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    def oberlicht(b):
        """Glas mit senkrechten Sprossen über der Tür"""
        rechteck(b, -WD / 2, HD - .37, WD / 2, HD, -.115, 'glas'); rechteck(b, -WD / 2, HD - .05, WD / 2, HD, -.10, 'weiss')
        for i in range(5):
            x = -WD / 2 + .02 + (WD - .04) * i / 4
            b.quader(x - .02, HD - .37, -.115, x + .02, HD, -.095, 'weiss', ohne='hou')

    b = K.teil('og_k_tuer', 'og', loch=LD, sitz=.08, gewicht=.001, familie='balkontuer')                 # hohe Lamellentür hinter dem Balkon
    b.zug([(.13, 0), (.13, .03), (0, .03), (0, -.14)], LD, 'putz_w')
    b.quader(-WD / 2, HD - .42, -.13, WD / 2, HD - .37, -.05, 'weiss', ohne='hlr')
    oberlicht(b)
    fluegeltuer(b, -WD / 2, WD / 2, 0, HD - .42, -.11)

    b = K.teil('og_k_tuer_auf', 'og', loch=LD, sitz=.08, gewicht=.0008, familie='balkontuer')            # ein Flügel steht offen, innen dunkel mit Vorhang
    b.zug([(.13, 0), (.13, .03), (0, .03), (0, -.14)], LD, 'putz_w')
    b.quader(-WD / 2, HD - .42, -.13, WD / 2, HD - .37, -.05, 'weiss', ohne='hlr')
    oberlicht(b)
    blattladen(b, -WD / 2, -.004, 0, HD - .42, -.11, unten='lack', r=.07)
    rechteck(b, -.004, 0, WD / 2, HD - .42, -.13, 'glas')
    b.quader(WD / 2 - .05, 0, -.11, WD / 2, HD - .42, -.06, 'weiss', ohne='hour')
    blattladen(b, WD / 2 + .02, WD / 2 + .02 + WD / 2, 0, HD - .42, .04, unten='lack', r=.07)

    WP, HP = 1.5, 2.70
    LP = bogen('segment', -WP / 2, WP / 2, 0, HP, stich=.28, n=8)
    b = K.teil('eg_k_portal', 'eg', art='tuer', loch=LP, sitz=.15, gewicht=1, boden=1)                   # Haustor unter Segmentbogen: Füllungen, Oberlicht mit Strahlen
    b.zug([(.22, 0), (.22, .05), (.04, .05), (0, .02), (0, -.24)], LP, 'putz_w')
    yk = 2.20
    for xa, xb in ((-WP / 2, -.004), (.004, WP / 2)):
        rechteck(b, xa, 0, xb, yk, -.20, 'lack'); fuge(b, 0, 0, yk, -.21)
        for u, v in ((.10, .62), (.74, 1.46), (1.58, 2.10)):
            b.quader(xa + .10, u, -.20, xb - .10, v, -.165, 'lack', ohne='h')
            b.quader(xa + .15, u + .06, -.166, xb - .15, v - .06, -.15, 'lamellen' if u > 1.5 else 'lack', ohne='h')
    b.quader(-WP / 2, yk, -.22, WP / 2, yk + .07, -.12, 'weiss', ohne='hlr')
    b.flaeche([(x, y, -.18) for x, y in [(-WP / 2, yk + .07), (WP / 2, yk + .07)] + LP[2:]], 'glas')
    for g in (30, 60, 90, 120, 150):
        t = R(g); leiste(b, (.0, yk + .07, -.165), (.66 * math.cos(t), yk + .07 + .60 * math.sin(t), -.165), .03, 'weiss')
    b.quader(.05, 1.0, -.165, .08, 1.16, -.12, 'eisen', ohne='h')
    b.quader(-WP / 2 - .1, -.15, 0, WP / 2 + .1, 0, .34, 'beton', ohne='hu')

    WL, HL = 2.3, 2.48
    LL = bogen('gerade', -WL / 2, WL / 2, 0, HL)
    def schaufront(name, wort, grund, schrift, waren, gewicht, alt=.2):
        """Laden: Holzfront mit zwei Schaufenstern, dahinter die Auslage auf Borden, Glastür in der Mitte, Schriftbrett"""
        sch = 'schild_' + name[5:]
        schild(sch, wort, -.85, HL + .21, 1.7, .27, grund, schrift, (.01, .01, .01), rand=(-1.2, HL + .16, 1.2, HL + .53), alt=alt)
        b = K.teil(name, 'eg', art='laden', loch=LL, sitz=.12, gewicht=gewicht, boden=1, breit=1)
        b.zug([(.12, 0), (.12, .03), (0, .03), (0, -.14)], LL, 'putz_w')
        for s in (-1, 1):
            xa, xb = sorted((s * .50, s * WL / 2))
            b.quader(xa, 0, -.14, xb, .56, -.06, 'lack', ohne='hlr'); b.quader(xa + .09, .10, -.06, xb - .09, .47, -.045, 'lack', ohne='h')
            rechteck(b, xa, .56, xb, HL - .45, -.46, waren)
            fl(b, [(xa, .56, -.06), (xb, .56, -.06), (xb, .56, -.46), (xa, .56, -.46)], 'holz', (0, 1, 0)); fl(b, [(xa, HL - .45, -.06), (xb, HL - .45, -.06), (xb, HL - .45, -.46), (xa, HL - .45, -.46)], 'innen', (0, -1, 0))
            for x, n in ((xa, 1), (xb, -1)):
                seite(b, x, .56, HL - .45, -.46, -.06, 'innen', n)
            for x in (xa + .02, xb - .02):
                b.quader(x - .02, .56, -.14, x + .02, HL - .45, -.09, 'lack', ohne='hou')
            b.quader(xa, 1.42, -.13, xb, 1.45, -.10, 'lack', ohne='hlr')
        b.fenster(bogen('gerade', -.44, .44, 0, HL - .45), .16, 'lack', 'glas', nx=2, ny=3, rb=.07, sb=.05)
        for x in (-.47, .47):
            b.quader(x - .035, 0, -.14, x + .035, HL, -.04, 'lack', ohne='hou')
        b.quader(-WL / 2, HL - .45, -.14, WL / 2, HL - .38, -.05, 'lack', ohne='hlr')
        rechteck(b, -WL / 2, HL - .38, WL / 2, HL, -.11, 'glas')
        for i in range(1, 6):
            x = -WL / 2 + WL * i / 6
            b.quader(x - .015, HL - .38, -.11, x + .015, HL, -.09, 'lack', ohne='hou')
        b.quader(-1.2, HL + .16, 0, 1.2, HL + .53, .05, sch, ohne='h')
    schaufront('eg_k_cafe', 'CAFE', (.03, .12, .10), (.72, .60, .26), 'ware_fl', 1.)
    schaufront('eg_k_buch', 'BOOKS', (.25, .04, .04), (.74, .66, .48), 'ware_buch', .8)
    schaufront('eg_k_brot', 'BAKERY', (.70, .64, .50), (.30, .12, .04), 'ware_brot', .9)
    schaufront('eg_k_farm', 'FARMACIA', (.70, .70, .66), (.03, .26, .12), 'ware', .8)
    schaufront('eg_k_pan', 'PANADERIA', (.04, .14, .30), (.80, .74, .56), 'ware_brot', .9)

    schild('schild_bazar', 'BAZAR', -.80, HL + .21, 1.6, .27, (.62, .60, .52), (.42, .05, .04), (.05, .05, .05), rand=(-1.2, HL + .16, 1.2, HL + .53), alt=.4)
    b = K.teil('eg_k_offen', 'eg', art='laden', loch=LL, sitz=.12, gewicht=1., boden=1, breit=1)        # offener Laden: hohe Lamellentüren aufgeschlagen, innen Regale
    b.zug([(.12, 0), (.12, .03), (0, .03), (0, -.20)], LL, 'putz_w')
    rechteck(b, -WL / 2, 0, WL / 2, HL, -.80, 'ware')
    for s in (-1, 1):
        seite(b, s * WL / 2, 0, HL, -.80, -.20, 'innen', -s)
        i0 = len(b.v); blattladen(b, 0, .56, .0, HL, 0, unten='lack', r=.07, hinten=True)               # Flügel, schräg nach außen geöffnet
        w = R(118) if s < 0 else R(62)
        for i in range(i0, len(b.v)):
            x, y, z = b.v[i]; b.v[i] = (s * WL / 2 + x * math.cos(w) + z * math.sin(w), y, .03 + x * math.sin(w) - z * math.cos(w))
        for i, (idx, m, uv) in enumerate(b.f):                                                         # gespiegelt gedreht: Umlauf der Flächen wieder richten
            if idx[0] >= i0:
                b.f[i] = (idx[::-1], m, uv[::-1] if uv else uv)
    fl(b, [(-WL / 2, 0, -.2), (WL / 2, 0, -.2), (WL / 2, 0, -.80), (-WL / 2, 0, -.80)], 'innen', (0, 1, 0)); fl(b, [(-WL / 2, HL, -.2), (WL / 2, HL, -.2), (WL / 2, HL, -.80), (-WL / 2, HL, -.80)], 'innen', (0, -1, 0))
    b.quader(-WL / 2 + .1, 0, -.62, -.1, .9, -.30, 'holz', ohne='hu')
    b.quader(-1.2, HL + .16, 0, 1.2, HL + .53, .05, 'schild_bazar', ohne='h')

    # Bogengang: verputzter Pfeiler links und rechts je zur Hälfte, Rundbogen dazwischen
    AW, AH, PB = 2.9, 4.0, .28
    LA = bogen('rund', -AW / 2 + PB, AW / 2 - PB, 0, 2.05, n=12)
    b = K.teil('arkade_k', 'arkade', breite=AW, boden=1)
    f = [(-AW / 2, 0), (AW / 2, 0), (AW / 2, AH), (-AW / 2, AH)]
    oben, li, re = LA[2:], (-AW / 2, AH), (AW / 2, AH)
    for s in (-1, 1):
        xa, xb = sorted((s * AW / 2, s * (AW / 2 - PB)))
        rechteck(b, xa, 0, xb, 2.05, 0, 'putz')
    for (x0, y0), (x1, y1) in zip(oben, oben[1:]):                                                       # Wand über dem Bogen in senkrechten Streifen
        fl(b, [(x1, y1, 0), (x0, y0, 0), (x0, AH, 0), (x1, AH, 0)], 'putz')
    for s in (-1, 1):
        xa, xb = sorted((s * AW / 2, s * (AW / 2 - PB))); rechteck(b, xa, 2.05, xb, AH, 0, 'putz')
    b.zug([(0, 0), (0, -.42)], LA[1:] + LA[:1], 'putz_w', zu=False)
    b.zug([(.13, 0), (.13, .035), (0, .035), (0, 0)], oben, 'putz_w', zu=False)
    for s in (-1, 1):
        xa, xb = sorted((s * AW / 2, s * (AW / 2 - PB - .03)))
        b.quader(xa, 1.97, -.42, xb, 2.07, .05, 'putz_w', ohne='h' + ('r' if s > 0 else 'l'))
        b.quader(xa, 0, -.42, xb, .30, .04, 'putz_a', ohne='hu' + ('r' if s > 0 else 'l'))

    # Holzbalkon über die ganze Front: Boden auf Kragbalken, gedrechseltes Geländer, Pfosten, Schleppdach
    def balkon(name, dach, **meta):
        BW, BT = 2.4, 1.15
        b = K.teil(name, 'lauf', breite=BW, reihe='balkontuer', vorn=1, **meta)
        fl(b, [(0, .06, 0), (BW, .06, 0), (BW, .06, BT), (0, .06, BT)], 'diele', (0, 1, 0)); fl(b, [(0, -.03, 0), (BW, -.03, 0), (BW, -.03, BT), (0, -.03, BT)], 'decke', (0, -1, 0))
        rechteck(b, 0, -.08, BW, .08, BT, 'weiss')
        for x, s in ((0, -1), (BW, 1)):
            seite(b, x, -.08, .08, 0, BT, 'weiss', s)
        for i in range(3):                                                                             # Kragbalken mit geschwungenem Kopf
            x = BW * (i + .5) / 3
            q = [(0, -.03), (BT - .08, -.03), (BT - .08, -.10), (BT - .34, -.17), (.30, -.21), (0, -.42)]
            for s in (-1, 1):
                fl(b, [(x + s * .04, y, z) for z, y in q], 'weiss', (s, 0, 0))
            for (za, ya), (zb, yb) in zip(q[1:], q[2:]):
                fl(b, [(x - .04, ya, za), (x + .04, ya, za), (x + .04, yb, zb), (x - .04, yb, zb)], 'weiss', (0, -1, .5))
        gelaender(b, 0, BW, .16, 1.02, BT - .07, 'dreh', t=.185)
        hp = 2.42 if dach else 1.12
        b.quader(-.0, .06, BT - .12, .09, hp, BT - .03, 'weiss', ohne='u' + ('o' if dach else ''))
        b.quader(BW - .09, .06, BT - .12, BW, hp, BT - .03, 'weiss', ohne='u' + ('o' if dach else ''))
        for x, s in ((0, -1), (BW, 1)):                                                                # Geländer an den Enden
            for y in (.18, .99):
                b.quader(x - .02 if s > 0 else x, y - .025, 0, x if s > 0 else x + .02, y + .025, BT - .12, 'weiss', ohne='hv')
            for z in (.2, .4, .6, .8):
                fl(b, [(x, .2, z - .016), (x, .2, z + .016), (x, .97, z + .016), (x, .97, z - .016)], 'weiss', (1, 0, 0), True)
        if dach:
            b.quader(0, hp, BT - .12, BW, hp + .11, BT - .03, 'weiss', ohne='lro')
            zierbogen(b, .09, 1, hp, .30, BT - .075); zierbogen(b, BW - .09, -1, hp, .30, BT - .075)
            i0 = len(b.v)
            pultdach(b, BW, BT + .16, hp + .42, hp + .10, 'blech_r', stirn=None)
            for i in range(i0, len(b.v)):
                b.v[i] = (b.v[i][0] + BW / 2, b.v[i][1], b.v[i][2])
        return b
    balkon('lauf_balkon_dach', True, ebene=[1], anteil=.55, bis=2)
    balkon('lauf_balkon', False, ebene=[1], anteil=.6, ab=3)

    b = K.teil('sims_k', 'sims', breite=2.4)                                                              # kräftiges Putzgesims
    b.profil([(0, -.36), (.04, -.36), (.04, -.24), (.09, -.21), (.12, -.12), (.22, -.09), (.22, -.02), (0, 0)], 0, 2.4, 'putz_w')

    b = K.teil('band_k', 'band', breite=2.4)
    b.profil([(0, -.09), (.05, -.09), (.07, -.02), (.07, .03), (0, .05)], 0, 2.4, 'putz_w')

    b = K.teil('sockel_k', 'sockel', breite=2.4)
    b.profil([(.03, 0), (.03, .52), (0, .55)], 0, 2.4, 'putz_a')

    b = K.teil('ecke_k', 'ecke', breite=.34)                                                              # weiße Ecklisene
    b.quader(-.205, 0, 0, .205, 3.6, .035, 'putz_w', ohne='hou')

    # Schweifgiebel wie in Willemstad: Mauer in Hausfarbe, weiße Ränder, kleines Fenster
    halbe = [(3.0, 0), (3.0, .42), (2.72, .46), (2.55, .62), (2.42, .92), (2.18, 1.14), (1.86, 1.22), (1.80, 1.34), (1.62, 1.44), (1.42, 1.62), (1.30, 1.96), (1.08, 2.18), (.80, 2.26), (.76, 2.42), (.55, 2.62), (.28, 2.74), (0, 2.78)]
    um = halbe + [(-x, y) for x, y in halbe[-2::-1]]
    b = K.teil('krone_giebel', 'krone', breite=6.0, gleich=1, gewicht=1)
    for (x0, y0), (x1, y1) in zip(halbe, halbe[1:]):                                                      # senkrechte Streifen links und rechts der Mitte; hinten dasselbe
        if abs(x0 - x1) < 1e-6:
            continue
        for s in (-1, 1):
            for z, n in ((.02, 1), (-.22, -1)):
                fl(b, [(s * x0, 0, z), (s * x1, 0, z), (s * x1, y1, z), (s * x0, y0, z)], 'putz', (0, 0, n))
    b.zug([(0, -.24), (.05, -.24), (.05, .07), (-.16, .06), (-.16, .02)], um, 'putz_w', zu=False)
    LG = bogen('rund', -.24, .24, .78, 1.10, n=6)
    b.zug([(.09, .02), (.09, .05), (0, .05), (0, .025)], LG, 'putz_w'); b.scheibe(LG, .026, 'dunkel')
    b.quader(-1.5, .30, .02, 1.5, .38, .06, 'putz_w', ohne='h')
    b.v = [(x + 3.0, y, z) for x, y, z in b.v]                                                            # eine Krone zählt vom linken Rand des Hauses


# ---------------------------------------------------------------------------------------------------------------------
def teile_beton():
    W, H = 1.25, 1.15
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    LAIB = [(0, 0), (0, -.13)]

    def ziergitter(b, w, h, z, mat='eisen_w'):
        """Einbruchgitter mit Rauten und Bögen, ein wenig vor der Wand"""
        for y in (0, h * .5, h):
            leiste(b, (-w / 2, y, z), (w / 2, y, z), .026, mat)
        n = max(2, round(w / .32))
        for i in range(n + 1):
            x = -w / 2 + w * i / n
            leiste(b, (x, 0, z + .004), (x, h, z + .004), .022, mat)
        for i in range(n):
            xa, xb = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; xm = (xa + xb) / 2
            for y0, y1 in ((0, h * .5), (h * .5, h)):
                ym = (y0 + y1) / 2
                for p, q in (((xa, ym), (xm, y0)), ((xm, y0), (xb, ym)), ((xb, ym), (xm, y1)), ((xm, y1), (xa, ym))):
                    leiste(b, (*p, z + .008), (*q, z + .008), .018, mat)

    def blende(b, w, y, t=.42):
        b.quader(-w / 2 - .2, y, 0, w / 2 + .2, y + .08, t, 'beton', ohne='h')

    b = K.teil('og_b_gitter', 'og', loch=L, sitz=1.0, gewicht=3, familie='lamelle')                       # Glaslamellen hinter weißem Ziergitter, Betonblende darüber
    b.zug(LAIB, L, 'putz'); bank(b, W); blende(b, W, H + .06)
    b.zug([(0, -.07), (-.04, -.07), (-.04, -.10)], L, 'eisen_w'); b.scheibe(L, -.10, 'lglas')
    b.quader(-.022, 0, -.10, .022, H, -.065, 'eisen_w', ohne='hou')
    ziergitter(b, W + .06, H + .02, .05)

    b = K.teil('og_b_lamelle', 'og', loch=L, sitz=1.0, gewicht=3, familie='lamelle')                      # Glaslamellen in drei Feldern ohne Gitter
    b.zug(LAIB, L, 'putz'); bank(b, W)
    b.zug([(0, -.07), (-.04, -.07), (-.04, -.10)], L, 'eisen_w'); b.scheibe(L, -.10, 'lglas')
    for x in (-W / 6, W / 6):
        b.quader(x - .02, 0, -.10, x + .02, H, -.065, 'eisen_w', ohne='hou')
    b.zug([(.09, 0), (.09, .02), (0, .02), (0, 0)], L, 'putz_w')

    WS, HS = 1.5, 1.2
    LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
    b = K.teil('og_b_schiebe', 'og', loch=LS, sitz=.95, gewicht=3, familie='schiebe')                     # Schiebefenster aus Aluminium mit schlichten Stäben
    b.zug(LAIB, LS, 'putz'); bank(b, WS); blende(b, WS, HS + .06, .5)
    b.fenster(LS, .10, 'eisen_w', 'glas', nx=2, ny=1, rb=.04)
    for i in range(11):
        x = -WS / 2 + WS * (i + .5) / 11
        leiste(b, (x, 0, -.03), (x, HS, -.03), .018, 'eisen_w')
    for y in (.06, HS / 2, HS - .06):
        leiste(b, (-WS / 2, y, -.026), (WS / 2, y, -.026), .024, 'eisen_w')

    WG, HG = 1.0, 1.84
    LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
    b = K.teil('og_b_stein', 'og', loch=LG, sitz=.38, gewicht=.8, familie='lamelle')                       # Feld aus Lüftungssteinen vor Treppe oder Küche
    b.zug([(.06, 0), (.06, .04), (0, .04), (0, -.05)], LG, 'putz_w'); b.scheibe(LG, -.045, 'luftstein')

    WT, HT = 1.0, 2.1
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    b = K.teil('og_b_balkon', 'og', loch=LT, sitz=.06, gewicht=1, balkon=1)                              # Betonbalkon, Brüstung aus Lüftungssteinen zwischen Pfeilern
    b.zug([(.08, 0), (.08, .02), (0, .02), (0, -.12)], LT, 'putz_w'); b.fenster(LT, .10, 'eisen_w', 'glas', nx=2, ny=2, rb=.045)
    BX, BZ, GH = 1.15, 1.1, .98
    b.quader(-BX, -.20, 0, BX, -.03, BZ, 'beton', ohne='h')
    for s in (-1, 1):
        b.quader(min(s * BX, s * (BX - .16)), -.03, BZ - .16, max(s * BX, s * (BX - .16)), GH - .08, BZ, 'putz', ohne='hou')
        seite(b, s * (BX - .04), -.03, GH - .08, 0, BZ - .16, 'luftstein', s); seite(b, s * (BX - .10), -.03, GH - .08, 0, BZ - .16, 'luftstein', -s)
        b.quader(min(s * BX, s * (BX - .16)), GH - .08, 0, max(s * BX, s * (BX - .16)), GH, BZ - .16, 'putz_w', ohne='hv')
    rechteck(b, -BX + .16, -.03, BX - .16, GH - .08, BZ - .04, 'luftstein'); rechteck(b, -BX + .16, -.03, BX - .16, GH - .08, BZ - .12, 'putz')
    b.quader(-BX - .02, GH - .08, BZ - .17, BX + .02, GH, BZ + .02, 'putz_w', ohne='')

    b = K.teil('eg_b_tuer', 'eg', art='tuer', loch=LT, sitz=.12, gewicht=1, boden=1)                     # Haustür hinter Gittertür, Blende auf zwei Stahlrohren
    b.zug([(.09, 0), (.09, .02), (0, .02), (0, -.13)], LT, 'putz_w'); rechteck(b, -WT / 2, 0, WT / 2, HT, -.12, 'lack')
    ziergitter(b, WT - .02, HT - .03, -.02)
    b.quader(-1.0, -.12, 0, 1.0, 0, 1.05, 'beton', ohne='hu')
    b.quader(-1.05, HT + .27, 0, 1.05, HT + .38, 1.15, 'beton', ohne='h')
    for s in (-1, 1):
        stange(b, (s * .90, 0, .96), (s * .90, HT + .27, .96), .06, 'eisen_w', 4)

    b = K.teil('eg_b_tuer_glas', 'eg', art='tuer', loch=LT, sitz=.12, gewicht=.8, boden=1)               # Stahltür, oben Glaslamellen, unten zwei Blechfelder
    b.zug([(.09, 0), (.09, .02), (0, .02), (0, -.13)], LT, 'putz_w'); rechteck(b, -WT / 2, 0, WT / 2, .98, -.12, 'lack'); rechteck(b, -WT / 2, .98, WT / 2, HT, -.12, 'lglas')
    for s in (-1, 1):
        xa, xb = sorted((s * .04, s * (WT / 2 - .08))); b.quader(xa, .14, -.12, xb, .86, -.10, 'lack', ohne='h')
        xa, xb = sorted((s * (WT / 2 - .07), s * WT / 2)); b.quader(xa, 0, -.12, xb, HT, -.075, 'lack', ohne='hou')
    b.quader(-.025, .98, -.12, .025, HT, -.085, 'lack', ohne='hou'); b.quader(-WT / 2, .92, -.12, WT / 2, 1.0, -.075, 'lack', ohne='hlr'); b.quader(-WT / 2, HT - .06, -.12, WT / 2, HT, -.075, 'lack', ohne='hlro')
    b.quader(WT / 2 - .055, .98, -.075, WT / 2 - .02, 1.12, -.035, 'eisen_w', ohne='h'); b.quader(-.75, -.12, 0, .75, 0, .45, 'beton', ohne='hu')

    WQ = 1.75
    LQ = bogen('gerade', -WQ / 2, WQ / 2, 0, HT)
    b = K.teil('eg_b_tuer_stein', 'eg', art='tuer', loch=LQ, sitz=.12, gewicht=.8, boden=1)              # glatte Tür, daneben ein Feld aus Lüftungssteinen
    b.zug([(.09, 0), (.09, .02), (0, .02), (0, -.13)], LQ, 'putz_w'); rechteck(b, -WQ / 2, 0, .12, HT, -.11, 'lack'); rechteck(b, .22, 0, WQ / 2, HT, -.05, 'luftstein')
    b.quader(.10, 0, -.12, .22, HT, .0, 'putz_w', ohne='hou'); b.quader(-WQ / 2 + .07, .12, -.11, .05, HT - .10, -.085, 'lack', ohne='h'); b.quader(-.02, 1.0, -.085, .015, 1.14, -.035, 'eisen_w', ohne='h')
    b.quader(-WQ / 2 - .12, -.12, 0, WQ / 2 + .12, 0, .55, 'beton', ohne='hu')

    WL, HL = 2.3, 2.4
    LL = bogen('gerade', -WL / 2, WL / 2, 0, HL)
    schild('schild_mart', 'MINI MART', -1.06, HL + .13, 2.12, .34, (.62, .05, .04), (.80, .78, .70), (.02, .02, .02), rand=(-1.25, HL + .08, 1.25, HL + .52), alt=.2)
    b = K.teil('eg_b_laden', 'eg', art='laden', loch=LL, sitz=.10, gewicht=1., boden=1, breit=1, vorn=1)  # offener Laden: Regale, Gitter halb zugezogen, Rolltorkasten, Schild
    b.zug([(0, 0), (0, -.20)], LL, 'putz')
    rechteck(b, -WL / 2, 0, WL / 2, HL, -.90, 'ware')
    for s in (-1, 1):
        seite(b, s * WL / 2, 0, HL, -.90, -.20, 'innen', -s)
    fl(b, [(-WL / 2, 0, -.2), (WL / 2, 0, -.2), (WL / 2, 0, -.90), (-WL / 2, 0, -.90)], 'innen', (0, 1, 0)); fl(b, [(-WL / 2, HL, -.2), (WL / 2, HL, -.2), (WL / 2, HL, -.90), (-WL / 2, HL, -.90)], 'innen', (0, -1, 0))
    b.quader(-WL / 2, HL - .30, -.20, WL / 2, HL, -.04, 'rolltor', ohne='hlro')
    b.quader(-WL / 2 + .05, 0, -.66, .10, .88, -.36, 'lack', ohne='hu'); b.quader(-WL / 2, .88, -.68, .15, .93, -.32, 'holz', ohne='hu')
    for i in range(6):
        x = .45 + i * .13
        leiste(b, (x, 0, -.12), (x, HL - .30, -.12), .02, 'eisen')
    for y in (.5, 1.2, 1.9):
        leiste(b, (.45, y, -.115), (WL / 2, y, -.115), .025, 'eisen')
    b.quader(-1.25, HL + .08, 0, 1.25, HL + .52, .06, 'schild_mart', ohne='h')

    schild('schild_hardware', 'HARDWARE', -1.00, HL + .13, 2.00, .34, (.66, .50, .04), (.03, .08, .30), (.02, .02, .02), rand=(-1.25, HL + .08, 1.25, HL + .52), alt=.55)
    b = K.teil('eg_b_rolltor', 'eg', art='laden', loch=LL, sitz=.10, gewicht=.7, boden=1, breit=1, vorn=1)   # geschlossener Laden, Schrift auf die Wand gemalt
    b.zug([(0, 0), (0, -.14)], LL, 'putz'); b.scheibe(LL, -.13, 'rolltor')
    b.quader(-WL / 2, HL - .26, -.13, WL / 2, HL, -.02, 'rolltor', ohne='hlro'); b.quader(-WL / 2, 0, -.13, WL / 2, .07, -.09, 'eisen', ohne='hulr')
    b.quader(-1.25, HL + .08, 0, 1.25, HL + .52, .04, 'schild_hardware', ohne='h')

    schild('schild_brot_b', 'BAKERY', -.90, HL + .13, 1.8, .34, (.72, .66, .52), (.34, .10, .03), (.02, .02, .02), rand=(-1.25, HL + .08, 1.25, HL + .52), alt=.25)
    b = K.teil('eg_b_glas', 'eg', art='laden', loch=LL, sitz=.10, gewicht=.9, boden=1, breit=1, vorn=1)  # Glasfront aus Aluminium, dahinter die Auslage; Tür links
    b.zug([(0, 0), (0, -.16)], LL, 'putz')
    rechteck(b, -WL / 2, 0, WL / 2, HL, -.62, 'ware_brot')
    for s in (-1, 1):
        seite(b, s * WL / 2, 0, HL, -.62, -.16, 'innen', -s)
    fl(b, [(-WL / 2, 0, -.16), (WL / 2, 0, -.16), (WL / 2, 0, -.62), (-WL / 2, 0, -.62)], 'beton', (0, 1, 0)); fl(b, [(-WL / 2, HL, -.16), (WL / 2, HL, -.16), (WL / 2, HL, -.62), (-WL / 2, HL, -.62)], 'innen', (0, -1, 0))
    b.quader(-.20, 0, -.16, WL / 2, .50, -.09, 'lack', ohne='hlru')
    for x in (-WL / 2 + .03, -.23, .46, WL / 2 - .03):
        b.quader(x - .03, 0 if x < 0 else .50, -.15, x + .03, HL, -.09, 'eisen_w', ohne='hou')
    for y, xa in ((HL - .06, -WL / 2), (2.0, -WL / 2), (.50, -.23)):
        b.quader(xa, y, -.15, WL / 2, y + .06, -.09, 'eisen_w', ohne='hlr')
    b.quader(-WL / 2 + .06, 0, -.14, -.26, .12, -.10, 'eisen_w', ohne='hlru'); b.quader(-.34, .85, -.10, -.31, 1.25, -.05, 'eisen_w', ohne='h')
    b.quader(-1.25, HL + .08, 0, 1.25, HL + .52, .06, 'schild_brot_b', ohne='h')

    WB, HB = 1.8, 1.05
    LB = bogen('gerade', -WB / 2, WB / 2, 0, HB)
    schild('schild_kalt', 'COLD DRINKS', -.88, HB + .17, 1.76, .32, (.04, .20, .42), (.80, .78, .72), (.02, .02, .03), rand=(-1.05, HB + .12, 1.05, HB + .54), alt=.35)
    b = K.teil('eg_b_theke', 'eg', art='laden', loch=LB, sitz=1.02, gewicht=.8, boden=1, vorn=1)         # Straßenverkauf: Durchreiche mit Betontheke, Flaschen im Regal, Gitter halb offen
    b.zug([(0, 0), (0, -.16)], LB, 'putz'); rechteck(b, -WB / 2, 0, WB / 2, HB, -.56, 'ware_fl')
    for s in (-1, 1):
        seite(b, s * WB / 2, 0, HB, -.56, -.16, 'innen', -s)
    fl(b, [(-WB / 2, 0, -.16), (WB / 2, 0, -.16), (WB / 2, 0, -.56), (-WB / 2, 0, -.56)], 'innen', (0, 1, 0)); fl(b, [(-WB / 2, HB, -.16), (WB / 2, HB, -.16), (WB / 2, HB, -.56), (-WB / 2, HB, -.56)], 'innen', (0, -1, 0))
    b.quader(-WB / 2 - .1, -.08, 0, WB / 2 + .1, 0, .34, 'beton', ohne='h'); b.quader(-WB / 2 - .02, -.55, 0, WB / 2 + .02, -.08, .015, 'putz_a', ohne='h')
    for i in range(7):
        x = .12 + i * .125; leiste(b, (x, 0, -.10), (x, HB, -.10), .02, 'eisen_w')
    for y in (.02, HB * .5, HB - .03):
        leiste(b, (.12, y, -.095), (WB / 2, y, -.095), .024, 'eisen_w')
    b.quader(-1.05, HB + .12, 0, 1.05, HB + .54, .04, 'schild_kalt', ohne='h')

    WC, HC = 2.5, 2.3
    LC = bogen('gerade', -WC / 2, WC / 2, 0, HC)
    b = K.teil('eg_b_tor', 'eg', art='tor', loch=LC, sitz=.02, gewicht=.9, boden=1, breit=1)             # Einfahrt: Stahltor aus Blech und Stäben, dahinter der dunkle Stellplatz
    b.zug([(0, 0), (0, -.20)], LC, 'putz'); rechteck(b, -WC / 2, 0, WC / 2, HC, -.9, 'innen'); b.quader(-WC / 2 - .04, 0, -.9, WC / 2 + .04, .05, .06, 'beton', ohne='hu')
    for s in (-1, 1):
        seite(b, s * WC / 2, 0, HC, -.9, -.2, 'innen', -s)
        xa, xb = sorted((s * .01, s * WC / 2))
        rechteck(b, xa, .05, xb, 1.05, -.10, 'lack')
        for y in (.05, 1.02, HC - .12):
            b.quader(xa, y, -.11, xb, y + .06, -.075, 'lack', ohne='hlr')
        for x in (xa + .03, xb - .03):
            b.quader(x - .03, .05, -.11, x + .03, HC - .06, -.07, 'lack', ohne='hou')
        for i in range(7):
            x = xa + (xb - xa) * (i + 1) / 8
            leiste(b, (x, 1.08, -.09), (x, HC - .12, -.09), .022, 'lack')
    fl(b, [(-WC / 2, HC, -.2), (WC / 2, HC, -.2), (WC / 2, HC, -.9), (-WC / 2, HC, -.9)], 'innen', (0, -1, 0))

    b = K.teil('lauf_blende', 'lauf', breite=2.4, ebene=[1], anteil=.4, vorn=1)                          # durchlaufendes Vordach aus Beton
    b.quader(0, -.03, 0, 2.4, .10, 1.0, 'beton', ohne='h')

    b = K.teil('sims_b', 'sims', breite=2.4)                                                              # Stirn der Dachplatte
    b.quader(0, -.20, 0, 2.4, 0, .22, 'beton', ohne='hlr')

    b = K.teil('band_b', 'band', breite=2.4)
    b.quader(0, -.12, 0, 2.4, .10, .03, 'putz_w', ohne='hlr')

    b = K.teil('sockel_b', 'sockel', breite=2.4)
    b.quader(0, 0, 0, 2.4, .45, .02, 'putz_a', ohne='hlru')

    b = K.teil('krone_eisen', 'krone', breite=3.0, reihen=1, rundum=1)                                    # Stützen ragen aus dem Dach, Eisen für das nächste Geschoss
    rng = random.Random(4)
    b.quader(.05, -.02, -.32, .33, .55, -.04, 'beton', ohne='u')
    for x, z in ((.10, -.27), (.28, -.27), (.28, -.09), (.10, -.09)):
        stange(b, (x, .5, z), (x + rng.uniform(-.10, .10), .5 + rng.uniform(.65, 1.0), z + rng.uniform(-.10, .10)), .022, 'rost')

    def wassertank(name, mat, gewicht):
        b = K.teil(name, 'dach', gewicht=gewicht)
        for s in (-1, 1):
            b.quader(s * .42 - .1, -.05, -.55, s * .42 + .1, .62, .55, 'block', ohne='uo')
        b.quader(-.72, .62, -.72, .72, .72, .72, 'beton_d')
        b.dreh([(.54, 0), (.56, .28), (.53, .30), (.56, .56), (.53, .58), (.56, .86), (.50, 1.02), (.24, 1.16), (.24, 1.24), (0, 1.26)], 0, 0, 12, mat, y0=.72)
        stange(b, (.58, .80, .1), (.70, .80, .1), .04, 'plastik', 4); stange(b, (.70, .80, .1), (.70, -.05, .1), .04, 'plastik', 4)
    wassertank('dach_tank', 'tank', 2); wassertank('dach_tank_b', 'tank_b', 1.4)

    b = K.teil('dach_haus', 'dach', gewicht=1)                                                            # Treppenhaus auf dem Dach
    b.quader(-1.2, -.05, -1.0, 1.2, 2.25, 1.0, 'putz_d', ohne='uo'); b.quader(-1.35, 2.25, -1.15, 1.35, 2.38, 1.15, 'beton_d', ohne='')
    b.quader(-.95, 0, 1.0, -.15, 1.95, 1.03, 'lack', ohne='h'); rechteck(b, .25, 1.0, .85, 1.8, 1.012, 'luftstein')

    b = K.teil('anbau_klima', 'anbau', platz='fenster', geschosse='og', hoehe=-.62, anteil=.12)        # Außengerät unter dem Fenster
    b.quader(-.40, 0, .10, .40, .54, .40, 'plastik', ohne='h'); b.dreh([(.20, 0), (.0, .004)], 0, 0, 10, 'innen')
    i0 = len(b.v) - 30                                                                                     # Lüfterrad: die Scheibe steht senkrecht vor dem Kasten
    for i in range(i0, len(b.v)):
        x, y, z = b.v[i]; b.v[i] = (x - .10, .27 - z, .402 + y)
    for x in (-.28, .28):
        b.quader(x - .02, -.04, 0, x + .02, 0, .40, 'eisen_w', ohne='h')




# ---------------------------------------------------------------------------------------------------------------------
HP = 1.25                                                                    # Fußboden der Stelzenhäuser über dem Gelände


def teile_pazifik():
    W, H = 1.05, .92
    L = bogen('gerade', -W / 2, W / 2, 0, H)

    def rahmen(b, L, tief=.10, br=.075, mat='holz'):
        b.zug([(br, 0), (br, .03), (0, .03), (0, -tief)], L, mat)

    b = K.teil('og_p_klappe', 'og', loch=L, sitz=.82, gewicht=3, familie='klappe')                        # Klappladen aus Brettern, mit einem Stock hochgestellt; kein Glas
    rahmen(b, L); rechteck(b, -W / 2, 0, W / 2, H, -.45, 'innen')
    for s in (-1, 1):
        seite(b, s * W / 2, 0, H, -.45, -.10, 'innen', -s)
    fl(b, [(-W / 2, 0, -.1), (W / 2, 0, -.1), (W / 2, 0, -.45), (-W / 2, 0, -.45)], 'innen', (0, 1, 0)); fl(b, [(-W / 2, H, -.1), (W / 2, H, -.1), (W / 2, H, -.45), (-W / 2, H, -.45)], 'innen', (0, -1, 0))
    fl(b, [(-W / 2, .08, -.2), (-.05, .02, -.2), (.0, H, -.2), (-W / 2, H, -.2)], 'tuch')
    i0 = len(b.v)
    b.quader(-W / 2 - .06, -.04, .035, W / 2 + .06, H + .06, .06, 'bretter')
    for y in (.12, H - .12):
        b.quader(-W / 2 - .02, y - .04, .06, W / 2 + .02, y + .04, .08, 'lack', ohne='h')
    drehe(b, i0, H + .07, .035, 52)
    stange(b, (.30, .02, .02), (.30, .32, .74), .03, 'holz', 4)

    WM, HM = 1.3, 1.0
    LM = bogen('gerade', -WM / 2, WM / 2, 0, HM)
    b = K.teil('og_p_lamelle', 'og', loch=LM, sitz=.80, gewicht=2, familie='lamelle')                     # Glaslamellen im Holzrahmen, zwei Felder
    rahmen(b, LM); b.scheibe(LM, -.09, 'lglas')
    b.quader(-.04, 0, -.09, .04, HM, .0, 'weiss', ohne='hou'); b.zug([(0, -.03), (-.045, -.03), (-.045, -.09)], LM, 'weiss')
    b.quader(-WM / 2 - .12, -.05, 0, WM / 2 + .12, 0, .06, 'holz', ohne='h')

    WT, HT = .9, 1.88
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)

    def treppe(b, x0, x1, y0, z0, n, mat='holz', tritt=.25, h=.205, gel=True):
        """Offene Holztreppe hinab; sie reicht tiefer als das Gelände, damit sie bei jeder Streckung den Boden trifft"""
        for i in range(n):
            y, z = y0 - (i + 1) * h, z0 + i * tritt
            b.quader(x0, y - .045, z, x1, y, z + tritt + .02, mat, ohne='h')
        for x in (x0, x1):
            balken(b, (x, y0 - .10, z0 - .02), (x, y0 - .10 - n * h, z0 - .02 + n * tritt), .045, .20, mat)
        if gel:
            m = n - 2
            balken(b, (x1, y0 + .82, z0 + .02), (x1, y0 + .82 - m * h, z0 + .02 + m * tritt), .05, .07, mat)
            stange(b, (x1, y0 - .1 - m * h, z0 + m * tritt), (x1, y0 + .84 - m * h, z0 + m * tritt), .06, mat, 4); stange(b, (x1, y0 - .1, z0), (x1, y0 + .86, z0), .06, mat, 4)

    def ptuer(name, art, gewicht):
        """Haustür mit kleinem Austritt und Holztreppe. art: bretter (Brettertür), tuch (offen, Vorhang davor), lamelle (Lamellentür)"""
        b = K.teil(name, 'eg', art='tuer', loch=LT, sitz=0, gewicht=gewicht, boden=0)
        rahmen(b, LT, .06)
        if art == 'bretter':
            rechteck(b, -WT / 2, 0, WT / 2, HT, -.05, 'bretter')
            for y in (.25, 1.6):
                b.quader(-WT / 2 + .03, y, -.05, WT / 2 - .03, y + .11, -.025, 'lack', ohne='h')
        elif art == 'lamelle':
            blattladen(b, -WT / 2, WT / 2, 0, HT, -.055, unten='lack', r=.08)
        else:
            rechteck(b, -WT / 2, 0, WT / 2, HT, -.45, 'innen')
            for s in (-1, 1):
                seite(b, s * WT / 2, 0, HT, -.45, -.06, 'innen', -s)
            fl(b, [(-WT / 2, HT, -.06), (WT / 2, HT, -.06), (WT / 2, HT, -.45), (-WT / 2, HT, -.45)], 'innen', (0, -1, 0)); fl(b, [(-WT / 2, 0, -.06), (WT / 2, 0, -.06), (WT / 2, 0, -.45), (-WT / 2, 0, -.45)], 'diele', (0, 1, 0))
            stange(b, (-WT / 2, HT - .07, -.05), (WT / 2, HT - .07, -.05), .022, 'holz', 4)
            m = 7                                                                                       # Vorhang in Falten, zur Seite gerafft
            for i in range(m):
                xa, xb = -WT / 2 + WT * .74 * i / m, -WT / 2 + WT * .74 * (i + 1) / m; za, zb = (-.10, -.05) if i % 2 else (-.05, -.10)
                fl(b, [(xa * .92 - .03, .10, za), (xb * .92 - .03, .10, zb), (xb, HT - .06, zb), (xa, HT - .06, za)], 'tuch')
        austritt(b)

    def austritt(b):
        rechteck(b, -.77, -1.7, .77, -.05, .012, 'leere')
        b.quader(-.75, -.09, 0, .75, -.01, .85, 'diele', ohne='h')
        for s in (-1, 1):
            stange(b, (s * .68, -1.7, .78), (s * .68, -.08, .78), .10, 'holz', 5)
        treppe(b, -.55, .55, -.01, .85, 7)
    ptuer('eg_p_tuer', 'bretter', 1); ptuer('eg_p_tuer_tuch', 'tuch', .7); ptuer('eg_p_tuer_lam', 'lamelle', .8)

    VW, VT, VH = 2.7, 1.9, HP + 2.65

    def stelzveranda(name, tuer, palm=False, **meta):
        """Verandafeld auf Stelzen: Dielenboden, rohe Pfosten, einfache Brüstung, Schleppdach"""
        x, y0, zp = VW / 2, HP, VT - .10
        LV = bogen('gerade', -.45, .45, y0 + .01, y0 + 1.95) if tuer else bogen('gerade', -.60, .60, y0 + .72, y0 + 1.72)
        b = K.teil(name, 'eg', art='tuer' if tuer else 'fenster', rahmen=1, breite=VW, boden=1, vorn=1, loch=LV, **meta)
        rahmen(b, LV, .06)
        if tuer:
            rechteck(b, -.45, y0 + .01, .45, y0 + 1.95, -.05, 'bretter')
            for y in (.25, 1.6):
                b.quader(-.42, y0 + y, -.05, .42, y0 + y + .11, -.025, 'lack', ohne='h')
        else:
            b.scheibe(LV, -.05, 'lglas'); b.quader(-.03, LV[0][1], -.05, .03, LV[2][1], .01, 'weiss', ohne='hou')
        b.quader(-x, y0 - .07, 0, x, y0, VT, 'diele', ohne='hlr'); riegel(b, -x, y0 - .22, VT - .14, x, y0 - .07, VT - .05, 'holz')
        rechteck(b, -x, 0, x, y0 - .05, .02, 'leere')
        for s in (-1, 1):
            seite(b, s * x, y0 - .07, y0, 0, VT, 'diele', s)
            for r, ya, yb, z in ((.065, 0, y0 - .07, VT - .115), (.05, y0, y0 + 2.0, zp), (.065, 0, y0 - .07, .30)):   # jedes Feld bringt den halben Pfosten mit: zwei Felder nebeneinander ergeben einen ganzen statt zweier dicht beieinander
                b.quader(min(s * x, s * (x - r)), ya, z - r, max(s * x, s * (x - r)), yb, z + r, 'holz', ohne='ou' + ('r' if s > 0 else 'l')); seite(b, s * x, ya, yb, z - r, z + r, 'holz', s)
        balken(b, (-x + .1, .25, VT - .20), (x - .1, y0 - .25, VT - .20), .07, .05, 'holz')
        yt = y0 + 2.0
        riegel(b, -x, yt, zp - .05, x, yt + .11, zp + .05, 'holz')
        xs = [(-x + .06, x - .06)] if not tuer else [(-x + .06, -.62), (.62, x - .06)]
        for xa, xb in xs:
            for y in (.38, .84):
                riegel(b, xa, y0 + y, zp - .025, xb, y0 + y + .07, zp + .025, 'holz')
            m = max(1, round((xb - xa) / .75))
            for i in range(1 if not tuer else 0, m):
                bx = xa + (xb - xa) * i / m
                b.quader(bx - .03, y0, zp - .03, bx + .03, y0 + .84, zp + .03, 'holz', ohne='ou')
        if tuer:
            for bx in (-.62, .62):
                b.quader(bx - .035, y0, zp - .035, bx + .035, y0 + .95, zp + .035, 'holz', ohne='u')
            treppe(b, -.56, .56, y0, VT, 6, gel=False)
        za, ya, yv = VT + .42, VH - (.10 if palm else .28), yt - .02
        if palm:
            fl(b, [(-x, ya, 0), (x, ya, 0), (x, yv, za), (-x, yv, za)], 'palm', (0, 1, .3)); fl(b, [(-x, ya - .16, 0), (x, ya - .16, 0), (x, yv - .16, za - .05), (-x, yv - .16, za - .05)], 'palm', (0, -1, -.3))
            rechteck(b, -x, yv - .22, x, yv, za - .01, 'palm')
            for s in (-1, 1):
                fl(b, [(s * x, ya, 0), (s * x, yv, za), (s * x, yv - .18, za - .03), (s * x, ya - .18, 0)], 'palm', (s, 0, 0))
            zacken(b, -x, x, yv - .20, .13, za - .012, 13, 'palm')
        else:
            pultdach(b, VW, za, ya, yv + .10, stirn=None, unter='diele', wangen=None, d=.04)
            rechteck(b, -x, yv - .04, x, yv + .07, za - .04, 'weiss', True)
            for i in range(4):
                bx = -x + VW * (i + .5) / 4
                balken(b, (bx, ya - .10, .02), (bx, yv + .0, za - .06), .05, .09, 'holz')
        # Kasten bis zur Unterkante des Geschosses und bis zur Decke, damit die Streckung stimmt
        riegel(b, -x, VH - .09, 0, x, VH, .025, 'holz')
        return b
    stelzveranda('eg_p_ver_tuer', True, gewicht=1); stelzveranda('eg_p_ver_fen', False, gewicht=1000)
    stelzveranda('eg_palm_tuer', True, True, gewicht=1); stelzveranda('eg_palm_fen', False, True, gewicht=1000)

    b = K.teil('sockel_p', 'sockel', breite=2.1)                                                          # Stelzen vor dem dunklen Hohlraum, oben der Randbalken, hier und da eine Strebe
    rechteck(b, 0, 0, 2.1, HP - .02, .004, 'leere')
    for px in (.10, 1.15):
        b.dreh([(.074, 0), (.066, HP - .16)], px, 0, 8, 'holz')
    balken(b, (.17, .15, .03), (1.09, HP - .2, .03), .08, .05, 'holz')
    riegel(b, 0, HP - .17, 0, 2.1, HP + .01, .07, 'holz')

    b = K.teil('ecke_p', 'ecke', breite=.05)                                                              # kräftiger Eckpfosten vom Boden bis zur Traufe; er verdeckt die Enden von Randbalken und Hohlraum
    b.quader(-.10, 0, 0, .10, 2.7, .08, 'holz', ohne='hou')

    b = K.teil('sims_p', 'sims', breite=2.4)
    riegel(b, 0, -.13, 0, 2.4, 0, .05, 'holz')

    b = K.teil('sims_palm', 'sims', breite=1.8)                                                           # Schnittkante des dicken Palmblattdachs: hängt unter der Dachkante (.50 vor der Wand), so schließen zwei Wände an der Ecke sauber
    rechteck(b, 0, -.54, 1.8, -.374, .49, 'palm', True); rechteck(b, 0, -.54, 1.8, -.374, .33, 'palm', True)
    fl(b, [(0, -.54, .33), (1.8, -.54, .33), (1.8, -.54, .49), (0, -.54, .49)], 'palm', (0, -1, 0))
    zacken(b, 0, 1.8, -.53, .10, .484, 11, 'palm')


# =====================================================================================================================
# Spielarten
# =====================================================================================================================
def arten():
    BUNT = ['#f3cb52', '#4fb3bd', '#ee9a82', '#93cfa8', '#f6f0e2', '#6a9ed0', '#efbcc4', '#d3e08e', '#e88a4a', '#b39ccc', '#f7e3a0', '#a8d8dc', '#f2efe8', '#d86a55']
    AKZ = ['#f4f1e8', '#1f6a86', '#2f7a50', '#b23f30', '#eab53c', '#2c5296', '#8a4478', '#f4f1e8', '#17585a']
    fen = lambda n, sitz, g, **kw: T(n, rolle='eg', art='fenster', sitz=sitz, gewicht=g, familie=None, **kw)
    LAD, KLA = ['laden', 'veranda', 'galerie'], ['klappe']
    out = {}
    out['tropen'] = ([
        T('og_laden_zu', sitz=.74), T('og_laden_auf', sitz=.74), T('og_klappe', sitz=.74), T('og_jalousie', sitz=.92),
        T('og_laden_zu', sitz=.74, familie='veranda', gewicht=5), T('og_laden_auf', sitz=.74, familie='veranda', gewicht=4.5), T('og_laden_zu', sitz=.74, familie='galerie', gewicht=4), T('og_laden_auf', sitz=.74, familie='galerie', gewicht=3.5), T('og_galerie'),
        *[T(n, familien=['laden', 'klappe']) for n in ('eg_tuer', 'eg_tuer_feld', 'eg_tuer_halb')], T('eg_ver_tuer', vorn=1, familien=['veranda']), T('eg_ver_tuer', vorn=1, familien=['galerie'], bis=1), T('eg_gal_tuer', vorn=1, familien=['galerie'], ab=2),
        T('eg_ver_fen', vorn=1, familien=['veranda']), T('eg_ver_fen', vorn=1, familien=['galerie'], bis=1), T('eg_gal_fen', vorn=1, familien=['galerie'], ab=2),
        fen('og_laden_zu', FB + .70, 3, familien=LAD), fen('og_laden_auf', FB + .70, 2.2, familien=LAD), fen('og_klappe', FB + .70, 3, familien=KLA), fen('og_jalousie', FB + .88, 1.6, familien=KLA), T('eg_bude', familien=['klappe', 'laden']), T('eg_bude_brot', familien=['klappe', 'laden']),
        T('lauf_galerie', familien=['galerie'], ab=2), T('sims_holz'), T('ecke_holz'), T('sockel_holz')], {
        'feld': [2.3, 3.1], 'geschoss': 2.9, 'erdgeschoss': 3.6, 'rand': .18,
        'wand': {'name': 'lap', 'kachel': 'lap', 'abplatzen': -.6, 'feucht': .35, 'algen': .25, 'flecken': .25, 'gewicht': 2.4},
        'waende': [{'name': 'brett', 'kachel': 'brett', 'abplatzen': -.6, 'feucht': .35, 'algen': .25, 'flecken': .25, 'gewicht': 1}],
        'farben': {'wand': BUNT, 'akzent': AKZ},
        'dach': {'form': 'walm', 'formen': [['walm', .55], ['sattel', .45]], 'neigung': 28, 'ueberstand': .40, 'ortgang': .28, 'kachel': 'blech', 'farbe': '#ffffff', 'farben': ['#d24a36', '#b8402f', '#ffffff', '#e6ebec', '#62a886', '#86b4cc', '#ffffff', '#e0573f'], 'kamine': 0},
        'haus': {'breite': [7, 12], 'traufsprung': .25},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .7, 'tueren': {'abstand': 16, 'mitte': .7, 'wand': 2.4}, 'hof': {'fenster': .6},
    }, ['lap', 'brett', 'blech'])

    out['tropen_kolonial'] = ([
        T('og_k_zu'), T('og_k_auf'), T('og_k_tuer'), T('og_k_tuer_auf'),
        T('eg_k_portal'), T('og_k_tuer', rolle='eg', art='tuer', sitz=.12, gewicht=.8, familie=None), T('og_k_tuer_auf', rolle='eg', art='tuer', sitz=.12, gewicht=.5, familie=None), T('eg_k_cafe'), T('eg_k_offen'), T('eg_k_buch'), T('eg_k_brot'), T('eg_k_farm'), T('eg_k_pan'), T('og_k_tuer', rolle='eg', art='fenster', sitz=.12, gewicht=1.6, familie=None), T('og_k_auf', rolle='eg', art='fenster', sitz=.95, gewicht=1, familie=None), T('og_k_zu', rolle='eg', art='fenster', sitz=.95, gewicht=1.2, familie=None),
        T('arkade_k'), T('lauf_balkon_dach'), T('lauf_balkon'), T('sims_k'), T('band_k'), T('sockel_k'), T('ecke_k'), T('krone_giebel')], {
        'feld': [2.4, 3.2], 'geschoss': 3.5, 'erdgeschoss': 4.0, 'rand': .42,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'koralle', 'abplatzen': .16, 'feucht': .5, 'algen': .3, 'flecken': .5},
        'farben': {'wand': ['#f3d78e', '#efb492', '#a6d3d6', '#c6dfae', '#f5f1e4', '#ea9f86', '#b2c8e8', '#f0cf5c', '#d97f6c', '#93c7b2', '#d6bcdc', '#e8c9a4', '#7fb4c9'], 'akzent': ['#1f4d3c', '#4e3120', '#235684', '#f0ede4', '#8a2f27', '#2d6f6a', '#5a3a26']},
        'dach': {'form': 'walm', 'formen': [['walm', .5], ['sattel', .5]], 'neigung': 32, 'ueberstand': .14, 'kachel': 'ziegel', 'farbe': '#ffffff', 'farben': ['#ffffff', '#f0dcd0', '#e6d4c8'], 'kamine': 0, 'attika': .8},
        'haus': {'breite': [7, 12], 'traufsprung': .8},
        'balkon': 0, 'edel': 0, 'band': .5, 'baender': 'alle', 'dg': 0, 'krone': .22, 'symmetrie': .6, 'tueren': {'abstand': 14, 'mitte': .4, 'wand': 2.6}, 'arkade': {'anteil': .22, 'tiefe': 2.0}, 'hof': {'fenster': .6},
    }, ['putz', 'koralle', 'ziegel'])
    # Old San Juan, Altstadt von Santo Domingo und Havanna: dieselben Fronten unter Flachdächern mit Brüstung, viele Balkone, keine Giebel
    KO, KR, _ = out['tropen_kolonial']
    SJ = json.loads(json.dumps(KR))
    SJ['dach'] = {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'flach', 'farbe': '#e2ddd2', 'farben': ['#e2ddd2', '#cfc8bb', '#d9b9a4'], 'kamine': .5, 'attika': .85}
    SJ.update(krone=0, arkade={'anteil': .1, 'tiefe': 2.0}, haus={'breite': [7, 11], 'traufsprung': .8})
    out['tropen_sanjuan'] = ([(n, dict(x, anteil=.85)) if n in ('lauf_balkon', 'lauf_balkon_dach') else (n, x) for n, x in KO if n not in ('krone_giebel', 'eg_k_buch', 'eg_k_brot')] + [T('dach_tank', gewicht=1), T('dach_haus', gewicht=1)], SJ, ['putz', 'koralle', 'flach'])

    out['tropen_kolonial'] = ([(n, x) for n, x in KO if n not in ('eg_k_farm', 'eg_k_pan')], *out['tropen_kolonial'][1:])   # englische Schilder hier, spanische in San Juan

    out['tropen_beton'] = ([
        T('og_b_gitter'), T('og_b_lamelle'), T('og_b_schiebe'), T('og_b_stein'), T('og_b_stein', familie='schiebe'), T('og_b_balkon'),
        T('eg_b_tuer'), T('eg_b_tuer_glas'), T('eg_b_tuer_stein'), T('eg_b_laden'), T('eg_b_rolltor'), T('eg_b_glas'), T('eg_b_theke'), T('eg_b_tor'), fen('og_b_gitter', 1.1, 2.4), fen('og_b_schiebe', 1.1, 1.2), fen('og_b_stein', .55, .6),
        T('lauf_blende', ab=2), T('sims_b'), T('band_b'), T('sockel_b'), T('krone_eisen'), T('dach_tank'), T('dach_tank_b'), T('dach_haus'),
        T('dach_schuessel'), T('anbau_klima')], {
        'feld': [2.6, 3.4], 'geschoss': 2.95, 'erdgeschoss': 3.35, 'rand': .35,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'block', 'abplatzen': .10, 'feucht': .4, 'algen': .25, 'flecken': .35, 'gewicht': 2},
        'waende': [{'name': 'stein', 'kachel': 'stein', 'abplatzen': -.6, 'feucht': .4, 'algen': .25, 'flecken': .35, 'gewicht': 1.4}, {'name': 'roh', 'kachel': 'block', 'abplatzen': -.6, 'feucht': .4, 'algen': .35, 'flecken': .4, 'gewicht': .35, 'farben': ['#ffffff', '#efece4']}],
        'farben': {'wand': ['#f3ecd8', '#efd7a0', '#aedbe0', '#f6bd9c', '#cfe6b4', '#f7e58a', '#e2cdec', '#96d0c6', '#efede6', '#e58f72', '#f2b8bd', '#8fbfe0'], 'akzent': ['#2f7a9c', '#bd3d30', '#2f8a5e', '#e6a52c', '#70777c', '#2a4f9a', '#8c4a2c']},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'flach', 'farbe': '#d9d4c8', 'kamine': 1.8, 'attika': .3},
        'haus': {'breite': [7, 13], 'traufsprung': .5},
        'balkon': .5, 'balkonGeschosse': [1, 2, 3, 4, 5, 6], 'edel': 0, 'band': .4, 'baender': 'alle', 'dg': 0, 'krone': .4, 'symmetrie': .3, 'tueren': {'abstand': 11, 'mitte': .4, 'wand': 2.6}, 'hof': {'fenster': .6},
    }, ['putz', 'block', 'stein', 'flach'])

    PZ = {
        'feld': [2.4, 3.1], 'geschoss': 2.6, 'erdgeschoss': 2.65, 'hochparterre': [HP, HP], 'rand': .16,
        'wand': {'name': 'brett', 'kachel': 'brett', 'abplatzen': -.6, 'feucht': .45, 'algen': .4, 'flecken': .5, 'gewicht': 1.6},
        'waende': [{'name': 'matte', 'kachel': 'matte', 'abplatzen': -.6, 'feucht': .3, 'algen': .15, 'flecken': .35, 'gewicht': .8, 'farben': ['#ffffff', '#f3e6d2', '#ffeed8', '#e0d3bf']},
                   {'name': 'lap', 'kachel': 'lap', 'abplatzen': -.6, 'feucht': .45, 'algen': .4, 'flecken': .5, 'gewicht': .8}],
        'farben': {'wand': ['#d8c3a0', '#b9a386', '#efe8d6', '#8fc4bd', '#bfd6a2', '#ecd48a', '#a8c4d6', '#e2a98c', '#c9b79a', '#f3efe4'], 'akzent': ['#6b5038', '#3f7a7d', '#9c4030', '#35694c', '#efe9d8', '#5b6f8a']},
        'dach': {'form': 'walm', 'formen': [['walm', .5], ['sattel', .5]], 'neigung': 24, 'ueberstand': .60, 'ortgang': .55, 'kachel': 'blech', 'farbe': '#ffffff', 'farben': ['#ffffff', '#e4e8e6', '#ffffff', '#62a886', '#c9503c', '#8fb0c0'], 'kamine': 0},
        'haus': {'breite': [6, 11], 'traufsprung': .2},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .4, 'tueren': {'abstand': 16, 'mitte': .5, 'wand': 2.2}, 'hof': {'fenster': .5},
    }

    def inseln(tuer, fenster, sims, lamelle):
        return [T('og_p_klappe'), T('og_p_klappe', familie='veranda', gewicht=9), *([T('og_p_lamelle')] if lamelle else []),
                T('eg_p_tuer', familien=['klappe', 'lamelle']), T('eg_p_tuer_tuch', familien=['klappe', 'lamelle']), T('eg_p_tuer_lam', familien=['klappe', 'lamelle']), T(tuer, familien=['veranda']), T(fenster, familien=['veranda']),
                fen('og_p_klappe', .82, 3, familien=['klappe', 'veranda']), *([fen('og_p_lamelle', .80, 3, familien=['lamelle', 'veranda'])] if lamelle else []),
                T('sockel_p'), T('ecke_p'), T(sims)]
    out['tropen_pazifik'] = (inseln('eg_p_ver_tuer', 'eg_p_ver_fen', 'sims_p', True), PZ, ['brett', 'matte', 'lap', 'blech'])
    PP = json.loads(json.dumps(PZ))
    PP['wand'].update(kachel='matte', name='matte', gewicht=2, farben=['#ffffff', '#f3e6d2', '#ffeed8', '#e0d3bf']); PP['waende'] = [dict(PZ['wand'], gewicht=.8, farben=['#c9b391', '#a8957a', '#d8c9ae'])]
    PP['dach'] = {'form': 'walm', 'neigung': 40, 'ueberstand': .5, 'kachel': 'palm', 'farbe': '#ffffff', 'farben': ['#ffffff', '#e2dccf', '#cfc6b8'], 'kamine': 0}
    out['tropen_palm'] = (inseln('eg_palm_tuer', 'eg_palm_fen', 'sims_palm', False), PP, ['matte', 'brett', 'palm'])
    return out


meine = {n: v for n, v in arten().items() if (n in ('tropen_beton', 'tropen_kolonial', 'tropen_sanjuan')) == STEIN}
if os.environ.get('RAMPE_REGELN'):
    spielarten(meine)
else:
    if not os.path.exists(SCHRIFT) or not PROBE:
        schriftbogen(SCHRIFT)
    bau()
    if PROBE:
        flaechen()
        if PROBE != '2':
            probe(a[2], NUR.split(',') if NUR else None)
    elif os.environ.get('RAMPE_KACHELN'):
        kacheln()
        print(json.dumps(K.kacheln))
    else:
        kacheln()
        K.regeln = meine[LAUF][1]
        K.quellen['Schrift'] = {'id': 'Schrift der Schilder: Inter (liegt Blender bei; gebacken ist nur das Schriftbild)', 'quelle': 'https://rsms.me/inter/', 'lizenz': 'SIL Open Font License 1.1'}
        backen()
        spielarten(meine)
        if len(a) > 2 and not os.environ.get('RAMPE_OHNE_BILD'):
            K.vorschau(a[2])
