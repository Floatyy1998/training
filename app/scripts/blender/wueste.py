# Bausatz Wüste: Nordafrika, Ägypten, Naher Osten, Arabien. Ein Backlauf, fünf Spielarten (je eine JSON und GLB, dieselben Bilder):
#   wueste         Ägypten und Levante heute (Gizeh, Kairo): rohe rote Ziegel im Betonskelett, unfertige Dächer mit Bewehrungseisen,
#                  staubiger Putz zur Straße, kleine Balkone mit Wäsche, Rollläden und Markisen im Erdgeschoss, Schüsseln, Taubenhäuser
#   wueste_medina  Marokko (Marrakesch): rosa-rote Lehmwände fast ohne Fenster, Hufeisenbogentür mit Zellige und grünem Ziegelvordach, Zinnen
#   wueste_weiss   Tunesien, gekalkte Küstenorte (Sidi Bou Said): weiße Würfel, himmelblaue Nageltüren, blaue Erker und Fensterkörbe
#   wueste_dorf    Oberägypten und Nubien (Luxor): niedrige Lehmhäuser, kleine tiefe Fenster, bunt gestrichene Türen, kleine Kuppeln
#   wueste_stein   Jordanien, Golf (Petra / Wadi Musa): Häuser mit hellem Kalkstein verkleidet, Bogenfenster, Wassertanks auf dem Dach
# Aufruf: blender -b --factory-startup -P wueste.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_PROBE=1: nur die rohen Teile mit ihren Materialien rendern (ohne Backen), RAMPE_NUR=name,name: nur diese Teile
import bpy, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb

R = math.radians
a = argumente()
ATT = .9                                        # Brüstungshöhe des Flachdachs: Zinnen, Mauerkronen und Bewehrungseisen sind dafür gebaut
BW, BH, SH, RH, ZB, ZC = 2.8, 3.0, .15, .32, .012, .055   # rohes Feld: Breite, Höhe, halbe Stütze, Deckenrand, Ziegel und Beton vor der Wandebene
WORTE = ['بقالة', 'مخبز', 'ورشة', 'مقهى', 'خياط', 'محل']   # Krämer, Bäckerei, Werkstatt, Café, Schneider, Laden: allgemeine Wörter, keine Marken
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'schrift.png')

# ---------- Schrift für die Ladenschilder: arabische Buchstaben von Hand verbunden (Blender setzt nur von links nach rechts) ----------
# Buchstabe -> (allein, Ende, Anfang, Mitte); None = verbindet nicht nach links
FORM = {'ا': (0xFE8D, 0xFE8E, None, None), 'ب': (0xFE8F, 0xFE90, 0xFE91, 0xFE92), 'ت': (0xFE95, 0xFE96, 0xFE97, 0xFE98), 'ج': (0xFE9D, 0xFE9E, 0xFE9F, 0xFEA0), 'ح': (0xFEA1, 0xFEA2, 0xFEA3, 0xFEA4),
        'خ': (0xFEA5, 0xFEA6, 0xFEA7, 0xFEA8), 'د': (0xFEA9, 0xFEAA, None, None), 'ر': (0xFEAD, 0xFEAE, None, None), 'ز': (0xFEAF, 0xFEB0, None, None), 'س': (0xFEB1, 0xFEB2, 0xFEB3, 0xFEB4),
        'ش': (0xFEB5, 0xFEB6, 0xFEB7, 0xFEB8), 'ط': (0xFEC1, 0xFEC2, 0xFEC3, 0xFEC4), 'ق': (0xFED5, 0xFED6, 0xFED7, 0xFED8), 'ل': (0xFEDD, 0xFEDE, 0xFEDF, 0xFEE0), 'م': (0xFEE1, 0xFEE2, 0xFEE3, 0xFEE4),
        'ه': (0xFEE9, 0xFEEA, 0xFEEB, 0xFEEC), 'و': (0xFEED, 0xFEEE, None, None), 'ي': (0xFEF1, 0xFEF2, 0xFEF3, 0xFEF4), 'ة': (0xFE93, 0xFE94, None, None), 'ى': (0xFEEF, 0xFEF0, None, None)}


def verbinde(wort):
    z = []
    for i, c in enumerate(wort):
        vor = i > 0 and FORM[wort[i - 1]][2] is not None            # der Vorgänger verbindet zu mir
        nach = i + 1 < len(wort) and FORM[c][2] is not None         # ich verbinde zum Nachfolger
        z.append(chr(FORM[c][3 if vor and nach else 1 if vor else 2 if nach else 0]))
    return ''.join(reversed(z))


def schriftbogen(pfad):
    """Ein Bild mit allen Wörtern untereinander (weiß auf schwarz, jedes Feld 4:1); die Schilder holen sich ihr Feld daraus"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(WORTE)
    f = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'NotoSansArabic-VariableFont_wdth,wght.woff2'))
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(WORTE):
        c = bpy.data.curves.new('t', 'FONT'); c.body = verbinde(w); c.font = f; c.size = 1; c.materials.append(m)
        o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [p[0] for p in o.bound_box], [p[1] for p in o.bound_box]
        s = min(3.4 / max(max(xs) - min(xs), .01), .74 / max(max(ys) - min(ys), .01))
        o.scale = (s, s, s); o.location = (-(min(xs) + max(xs)) / 2 * s, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * s, 0)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(4, n); cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1024, 256 * n; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


schriftbogen(SCHRIFT)
K = Bausatz('wueste', a[0], a[1])
K.quellen['NotoSansArabic'] = {'id': 'NotoSansArabic', 'quelle': 'https://github.com/notofonts/arabic', 'lizenz': 'SIL OFL 1.1 (liegt Blender bei; nur das gerenderte Schriftbild der Ladenschilder ist im Atlas, die Schrift selbst wird nicht ausgeliefert)'}
BILD = bpy.data.images.load(SCHRIFT)

# ---------- Materialien ----------
STAUB = (.33, .27, .19)   # heller Sandstaub statt dunklem Stadtschmutz: liegt in allen Ritzen und auf allen Simsen
K.foto('beton', 'Concrete036', 2.2, farbe=(1.12, 1.06, .96), schmutz=.6, var=.14, streifen=.4, relief=.6, kante=.007, dreck=(.20, .16, .12), dichte=.7)
K.foto('beton_d', 'Concrete036', 2.2, farbe=(1.12, 1.06, .96), schmutz=.6, var=.14, streifen=.4, relief=.6, kante=.007, dreck=(.20, .16, .12), dichte=.36)   # dasselbe für Dachaufbauten: nur von weitem zu sehen, darum grob im Bild
K.foto('ziegel', 'Bricks085', 1.6, hoehe=.8, farbe=(1.0, .86, .77), schmutz=.45, var=.12, streifen=.2, relief=1.3, kante=.004, dreck=STAUB, dichte=.72)
K.foto('ziegel_d', 'Bricks085', 1.6, hoehe=.8, farbe=(1.0, .86, .77), schmutz=.45, var=.12, streifen=.2, relief=1.3, kante=.004, dreck=STAUB, dichte=.42)
K.foto('putz', 'plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.3, relief=.7, kante=.008, dreck=(.22, .18, .13), dichte=.6)
K.foto('putz_d', 'plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.3, relief=.7, kante=.008, dreck=(.22, .18, .13), dichte=.28)
K.foto('stein', 'Travertine009', 1.2, hell=.60, farbe=(1., .93, .79), schmutz=.75, var=.13, streifen=.3, relief=.5, kante=.007, rau_fest=.8, patina=.25, dreck=(.17, .14, .10), dichte=.85)
K.foto('holz', 'Wood051', .8, schmutz=.55, var=.12, streifen=.15, relief=.7, kante=.004, dreck=STAUB, abrieb=.35, abriebfarbe=(.42, .33, .24), dichte=.72)
K.foto('holz_d', 'Wood051', .8, schmutz=.55, var=.12, streifen=.15, relief=.7, kante=.004, dreck=STAUB, abrieb=.35, abriebfarbe=(.42, .33, .24), dichte=.36)
K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.40, farbe=(.97, .99, 1.), schmutz=.75, var=.16, streifen=.5, relief=1.4, kante=.003, dreck=(.24, .15, .08), dichte=.6)
K.foto('blech', 'PaintedMetal012', 1.3, tint='akzent', hell=.72, schmutz=.6, var=.12, streifen=.4, relief=.6, kante=.003, dreck=(.18, .11, .06), dichte=.7)
K.foto('gruen', 'clay_roof_tiles_02', 1.5, hell=.55, farbe=(.22, .70, .40), schmutz=.5, var=.15, streifen=.2, relief=1.6, kante=0, rau=.45, dreck=STAUB, dichte=.8)
K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.55, abrieb=.6, dichte=.85)
K.lack('lack_d', 'PaintedWood009C', 1.1, schmutz=.55, abrieb=.6, dichte=.36)
K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05, schmutz=.55)
K.glas('glas', vorhang=.35)
K.eisen('eisen')
K.farbton('eisen_a', (.66, .66, .66), rau=.55, tint='akzent', schmutz=.45, var=.1)          # gestrichene Fensterkörbe
K.farbton('innen', (.07, .06, .05), rau=.9, schmutz=.3, var=.2, dichte=.3)                  # Ladeninneres
K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
K.farbton('plastik', (.74, .73, .69), rau=.5, schmutz=.65, var=.1, dichte=.55)             # Klimagerät, Schüssel, Tank
K.farbton('fass', (.035, .035, .04), rau=.45, schmutz=.5, var=.15, dichte=.5)
K.farbton('rost', (.23, .11, .055), rau=.9, schmutz=.3, var=.3, dichte=.6)                  # Bewehrungseisen
K.farbton('markise', (.60, .56, .47), rau=.9, tint='akzent', schmutz=.5, var=.14)
for n_, f_ in (('tuch_w', (.74, .72, .67)), ('tuch_r', (.40, .10, .09)), ('tuch_b', (.13, .21, .36)), ('tuch_g', (.58, .47, .22))):
    K.farbton(n_, f_, rau=.9, schmutz=.3, var=.22, dichte=.5)


def holzgitter(name, teilung=.075, dichte=.9):
    """Maschrabiyya: gedrechseltes Holzgitter, hier als dichtes Rautenmuster aus Stäben mit dunklen Löchern"""
    k = K._neu(name, 'akzent', dichte)
    c = k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(.74 / max(x, .02)) for x in K._mittel('PaintedWood009C')))
    u = k.plus(k.x, k.z)
    s1 = k.math('SINE', k.mal(k.plus(u, k.y), math.pi / teilung)); s2 = k.math('SINE', k.mal(k.math('SUBTRACT', u, k.y), math.pi / teilung))
    loch = k.spanne(k.math('ABSOLUTE', k.mal(s1, s2)), .34, .46, 0, 1)
    c = k.mix(loch, c, (.010, .008, .007))
    c, r, nrm = K._altern(k, c, .7, .5, .08, .15, 0, STAUB, .003, .3, (.30, .22, .15))
    nrm = k.relief(k.math('SUBTRACT', 1., loch), 1., .012, nrm)
    k.fertig(c, r, nrm)


def nagelholz(name, raster=.17, r=.021, bretter=.15):
    """Brettertür mit Reihen dunkler Ziernägel"""
    k = K._neu(name, 'akzent', .85)
    c = k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(.70 / max(x, .02)) for x in K._mittel('PaintedWood009C')))
    fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, bretter)), .5)), .46, .5, 1, 0)
    c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, .4, 1)] * 3))
    fx = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, raster)), .5); fy = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, raster)), .5)
    d = k.mal(k.math('SQRT', k.plus(k.mal(fx, fx), k.mal(fy, fy))), raster)
    nagel = k.spanne(d, r, r * .72, 0, 1)
    c = k.mix(nagel, c, (.018, .017, .02))
    c, ra, nrm = K._altern(k, c, .65, .55, .09, .25, 0, STAUB, .003, .5, (.30, .22, .15))
    nrm = k.relief(k.plus(k.mal(fuge, .004), k.mal(k.spanne(d, r, 0, 0, 1), .012)), 1., 1., nrm)
    k.fertig(c, ra, nrm)


def zellige(name, s=.058):
    """Zellige: kleines glasiertes Mosaik aus Sternen und Rauten in Weiß, Grün, Blau, Ocker und Schwarz (gerechnet, kein Foto)"""
    k = K._neu(name, None, .85)
    u, v = k.math('DIVIDE', k.x, s), k.math('DIVIDE', k.y, s)
    ab = lambda w: k.math('ABSOLUTE', k.math('COSINE', k.mal(w, math.pi)))
    f1 = k.mal(ab(u), ab(v))
    f2 = k.mal(ab(k.mal(k.plus(u, v), .5)), ab(k.mal(k.math('SUBTRACT', u, v), .5)))
    f3 = k.mal(ab(k.mal(u, .25)), ab(k.mal(v, .25)))
    c = k.mix(k.spanne(f2, .50, .56), (.70, .66, .55), (.03, .09, .30))
    c = k.mix(k.spanne(f1, .52, .58), c, (.02, .19, .09))
    c = k.mix(k.mal(k.spanne(f3, .80, .86), k.spanne(f1, .50, .44)), c, (.52, .30, .04))
    c = k.mix(k.spanne(k.math('MAXIMUM', f1, f2), .16, .10), c, (.02, .02, .025))
    fuge = k.spanne(k.math('MINIMUM', k.math('ABSOLUTE', k.math('SUBTRACT', f1, .55)), k.math('ABSOLUTE', k.math('SUBTRACT', f2, .53))), .0, .035, 1, 0)
    c = k.mix(k.mal(fuge, .7), c, (.30, .27, .22))
    c, r, nrm = K._altern(k, c, k.spanne(fuge, 0, 1, .22, .8), .5, .08, .2, 0, STAUB, .004, 0, None)
    nrm = k.relief(k.math('SUBTRACT', 1., fuge), .6, .004, nrm)
    k.fertig(c, r, nrm)


def schild(name, zeile, x0, y0, w, h, grund, schrift, achse='x'):
    """Schild mit einem Wort aus dem Schriftbogen. x0, y0, w, h: Feld der Schrift auf dem Teil. achse 'z': Nasenschild quer zur Wand, von beiden Seiten lesbar"""
    k = K._neu(name, None, 1.)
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
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .72, 1.08)] * 3))   # von der Sonne ausgeblichen und fleckig
    c, r, nrm = K._altern(k, c, .6, .6, .08, .45, 0, STAUB, .003, 0, None)
    k.fertig(c, r, nrm)


def ware(name):
    """Regale voller bunter Packungen im Halbdunkel eines Ladens"""
    k = K._neu(name, None, .5)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, .11)), k.math('FLOOR', k.math('DIVIDE', k.y, .19)), 0.))
    brett = k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, .38)), .0, .09, 0, 1)
    c = k.farbmal(k.mix(.68, w.outputs['Color'], (.42, .34, .24)), k.vek(*[k.mal(brett, .5)] * 3))
    k.fertig(c, .7, None)


def streifen(name, a_=(.74, .70, .60), b_=(.13, .30, .20), breite=.26):
    """Gestreifter Markisenstoff"""
    k = K._neu(name, None, .5)
    s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, breite)), .5)), .24, .26, 0, 1)
    c, r, nrm = K._altern(k, k.mix(s, a_, b_), .9, .5, .14, .3, 0, STAUB, 0, 0, None)
    k.fertig(c, r, nrm)


holzgitter('gitter'); holzgitter('gitter_d', .15, .4); nagelholz('nagel'); zellige('zellige'); ware('ware'); streifen('streif')
schild('schild_a', 0, -1.0, 2.20, 2.0, .5, (.03, .17, .10), (.80, .78, .70))                  # grün mit heller Schrift
schild('schild_b', 1, -1.0, 2.25, 2.0, .5, (.70, .66, .55), (.42, .05, .04))                  # hell mit roter Schrift
schild('schild_c', 3, .22, .12, .88, .22, (.72, .70, .64), (.04, .10, .30), achse='z')        # Nasenschild
schild('schild_d', 2, -.9, 2.42, 1.8, .45, (.05, .10, .26), (.80, .70, .30))                  # blau mit gelber Schrift


# ---------- Bauhilfen ----------
def stange(b, p, q, d, mat, n=3):
    """Dünner Stab zwischen zwei beliebigen Punkten (Eisen, Leinen, Stelzen)"""
    p, q = np.array(p, float), np.array(q, float)
    ax = (q - p) / np.linalg.norm(q - p)
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    o, w, l = b._insel(), d * math.sin(math.pi / n), float(np.linalg.norm(q - p))   # Mantel in einem Stück abgewickelt: ein Streifen im Bild statt dreier
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, l), (o + i * w, l)])


def schale(b, c, d, r, t, mat, n=10):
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


def tuch(b, x0, x1, y0, y1, z, mat):
    """Hängendes Wäschestück, von beiden Seiten zu sehen"""
    s = ((x0 * 7.3 + y0 * 3.1) % 1 - .5) * .22 * min(1, y1 - y0)   # die Unterkante hängt schief: kein Tuch ist ein sauberes Rechteck
    b.flaeche([(x0, y0 + s, z), (x1, y0 - s, z), (x1, y1, z), (x0, y1, z)], mat)
    b.flaeche([(x1, y0 - s, z - .006), (x0, y0 + s, z - .006), (x0, y1, z - .006), (x1, y1, z - .006)], mat)


def laden(b, x0, x1, y0, y1, z0=.032):
    """Ein Flügel eines Lamellenladens, flach vor der Wand"""
    d, r = .034, .055
    b.quader(x0, y0, z0, x1, y1, z0 + d, 'lack', ohne='hv')
    o = b._insel()   # Rahmen und Lamellen liegen in einer Ebene und in einem Stück im Bild: die Tiefe der Lamellen macht das Relief
    def q(xa, xb, ya, yb, mat):
        b.viereck((xa, ya, z0 + d), (xb, ya, z0 + d), (xb, yb, z0 + d), (xa, yb, z0 + d), mat, [(o + xa - x0, ya - y0), (o + xb - x0, ya - y0), (o + xb - x0, yb - y0), (o + xa - x0, yb - y0)])
    m = (y0 + y1) / 2
    ys = (y0, y0 + r * 1.3, m - r * .6, m + r * .6, y1 - r, y1)
    for i in range(5):
        q(x0, x0 + r, ys[i], ys[i + 1], 'lack'); q(x1 - r, x1, ys[i], ys[i + 1], 'lack'); q(x0 + r, x1 - r, ys[i], ys[i + 1], 'lamellen' if i % 2 else 'lack')


def hufeisen(w, yk, ueber=R(20), n=12):
    """Umriss eines Hufeisenbogens: der Kreis ist weiter als die Türöffnung und zieht sich am Kämpfer wieder ein"""
    r = w / 2 / math.cos(ueber)
    cy = yk + r * math.sin(ueber)
    return [(-w / 2, 0.), (w / 2, 0.)] + [(float(r * math.cos(t)), float(cy + r * math.sin(t))) for t in np.linspace(-ueber, math.pi + ueber, n + 1)]


def konsole(b, x, y, tief, hoch, mat, d=.04):
    """Dreieckige Stütze unter einem Erker oder Vordach: oben waagrecht von der Wand bis `tief`, unten an der Wand bei y - hoch"""
    A, B_, C = (0, y), (tief, y), (0, y - hoch)
    b.flaeche([(x - d, A[1], A[0]), (x - d, C[1], C[0]), (x - d, B_[1], B_[0])], mat)
    b.flaeche([(x + d, A[1], A[0]), (x + d, B_[1], B_[0]), (x + d, C[1], C[0])], mat)
    b.viereck((x - d, C[1], C[0]), (x + d, C[1], C[0]), (x + d, B_[1], B_[0]), (x - d, B_[1], B_[0]), mat)


def bank(b, w, mat='putz', y=0., aus=.06, ueber=.08, z=0.):
    b.quader(-w / 2 - ueber, y - .07, z, w / 2 + ueber, y, z + aus, mat, ohne='h')


GEW = [(.07, 0), (.07, .02), (0, .02), (0, -.18)]   # schmale Putzfasche, läuft 18 cm in die Laibung

# ---------- Obergeschoss, rohe Häuser: jedes Teil füllt ein ganzes Feld (halbe Betonstützen, Deckenrand, Ziegel dazwischen) ----------
FW, FH, FS = 1.0, 1.3, .95
LF = bogen('gerade', -FW / 2, FW / 2, FS, FS + FH)   # Fenster im rohen Feld, vom Fußboden aus gemessen


def roh(name, gewicht, loch=None, **meta):
    b = K.teil(name, 'og', voll=1, breite=BW, gewicht=gewicht, familie='roh', **({'loch': loch} if loch else {}), **meta)
    b.quader(-BW / 2, 0, 0, -BW / 2 + SH, BH - RH, ZC, 'beton', ohne='houl')
    b.quader(BW / 2 - SH, 0, 0, BW / 2, BH - RH, ZC, 'beton', ohne='hour')
    b.quader(-BW / 2, BH - RH, 0, BW / 2, BH, ZC + .012, 'beton', ohne='holr')
    xa, xb, yo = -BW / 2 + SH, BW / 2 - SH, BH - RH
    if loch:
        xs, ys = [p[0] for p in loch], [p[1] for p in loch]
        lx0, lx1, ly0, ly1 = min(xs), max(xs), min(ys), max(ys)
        for q in (((xa, 0), (xb, 0), (xb, ly0), (xa, ly0)), ((xa, ly1), (xb, ly1), (xb, yo), (xa, yo)), ((xa, ly0), (lx0, ly0), (lx0, ly1), (xa, ly1)), ((lx1, ly0), (xb, ly0), (xb, ly1), (lx1, ly1))):
            b.flaeche([(x, y, ZB) for x, y in q], 'ziegel')
        b.zug([(0, ZB), (0, -.22)], loch, 'ziegel')
        b.quader(lx0 - .18, ly1, ZB, lx1 + .18, ly1 + .17, ZB + .014, 'beton', ohne='h')   # Betonsturz
    else:
        b.flaeche([(xa, 0, ZB), (xb, 0, ZB), (xb, yo, ZB), (xa, yo, ZB)], 'ziegel')
    return b


b = roh('og_roh_a', 3, LF)                       # Fenster mit offenen Holzläden
b.fenster(LF, .15, 'holz', 'glas', nx=2, ny=2)
b.quader(-FW / 2 - .06, FS - .06, ZB, FW / 2 + .06, FS, ZB + .06, 'beton', ohne='h')
laden(b, -FW / 2 - .49, -FW / 2 - .01, FS + .02, FS + FH - .02, z0=ZB + .02)
laden(b, FW / 2 + .01, FW / 2 + .49, FS + .02, FS + FH - .02, z0=ZB + .02)

b = roh('og_roh_zu', 2, LF)                      # Läden zu, darunter hängt Wäsche
b.scheibe(LF, -.12, 'dunkel')
laden(b, -FW / 2 + .005, -.004, FS + .01, FS + FH - .01, z0=-.08)
laden(b, .004, FW / 2 - .005, FS + .01, FS + FH - .01, z0=-.08)
b.quader(-FW / 2 - .06, FS - .06, ZB, FW / 2 + .06, FS, ZB + .06, 'beton', ohne='h')
stange(b, (-.72, FS - .16, ZB), (-.72, FS - .16, .30), .018, 'eisen'); stange(b, (.72, FS - .16, ZB), (.72, FS - .16, .30), .018, 'eisen')
stange(b, (-.72, FS - .16, .29), (.72, FS - .16, .29), .012, 'eisen')
tuch(b, -.62, -.22, FS - .78, FS - .16, .29, 'tuch_w'); tuch(b, -.14, .16, FS - .62, FS - .16, .29, 'tuch_r'); tuch(b, .25, .64, FS - .86, FS - .16, .29, 'tuch_b')

b = roh('og_roh_leer', 2.2)                      # nur Mauerwerk, ein Fallrohr an der Stütze
stange(b, (BW / 2 - SH - .10, 0, ZB + .06), (BW / 2 - SH - .10, BH - RH, ZB + .06), .09, 'plastik', n=4)

LO = bogen('gerade', -.55, .55, .85, 2.30)
b = roh('og_roh_loch', 1.2, LO)                  # unfertig: leere Öffnung, unten halb zugemauert
b.scheibe(LO, -.22, 'dunkel')
b.quader(-.55, .85, -.20, .55, 1.42, -.09, 'ziegel', ohne='hlru')

# ---------- Obergeschoss, verputzte Häuser ----------
W, H = 1.0, 1.35
L = bogen('gerade', -W / 2, W / 2, 0, H)
b = K.teil('og_a', 'og', loch=L, sitz=.95, gewicht=4, familie='putz')      # Fenster mit offenen Lamellenläden
b.zug(GEW, L, 'putz'); bank(b, W)
b.fenster(L, .14, 'holz', 'glas', nx=2, ny=2)
laden(b, -W / 2 - .50, -W / 2 - .02, .02, H - .02)
laden(b, W / 2 + .02, W / 2 + .50, .02, H - .02)

b = K.teil('og_zu', 'og', loch=L, sitz=.95, gewicht=2.5, familie='putz')   # Läden zu: tagsüber gegen die Hitze der Normalfall
b.zug(GEW, L, 'putz'); bank(b, W)
b.scheibe(L, -.10, 'dunkel')
laden(b, -W / 2 + .005, -.004, .01, H - .01, z0=-.075)
laden(b, .004, W / 2 - .005, .01, H - .01, z0=-.075)

b = K.teil('og_waesche', 'og', loch=L, sitz=.95, gewicht=2, familie='putz')   # ein Flügel zu, Wäscheleine unter dem Fenster
b.zug(GEW, L, 'putz'); bank(b, W)
b.fenster(L, .14, 'holz', 'glas', nx=2, ny=2)
laden(b, -W / 2 + .005, -.004, .01, H - .01, z0=-.075)
laden(b, W / 2 + .02, W / 2 + .50, .02, H - .02)
stange(b, (-.40, -.14, 0), (-.40, -.14, .32), .018, 'eisen'); stange(b, (.95, -.14, 0), (.95, -.14, .32), .018, 'eisen')
stange(b, (-.40, -.14, .31), (.95, -.14, .31), .012, 'eisen')
tuch(b, -.34, -.02, -.80, -.14, .31, 'tuch_b'); tuch(b, .06, .36, -.56, -.14, .31, 'tuch_w'); tuch(b, .46, .88, -.74, -.14, .31, 'tuch_g')

# Rundbogenfenster in Stein: ältere Stadthäuser, Jordanien, Levante
WB, HK = .95, 1.25
LB = bogen('rund', -WB / 2, WB / 2, 0, HK, n=10)
b = K.teil('og_bogen', 'og', loch=LB, sitz=.85, gewicht=3, familie='alt')
b.zug([(.15, 0), (.15, .035), (.02, .035), (0, .02), (0, -.20)], LB, 'stein')
b.quader(-WB / 2 - .22, -.11, 0, WB / 2 + .22, 0, .09, 'stein', ohne='h')
b.fenster(LB, .16, 'holz', 'glas', nx=2, ny=3)
b.quader(-.07, HK + WB / 2 - .02, .03, .07, HK + WB / 2 + .21, .075, 'stein', ohne='h')   # Schlussstein
b.gitter(-WB / 2, 0, WB / 2, HK * .62, -.05, 5, 3, 'eisen')

# Maschrabiyya: hölzerner Erker mit Gitterwerk auf Konsolen
MD = .46
b = K.teil('og_mash', 'og', sitz=.5, gewicht=1.6, familie='alt')
for x in (-.60, 0, .60):
    konsole(b, x, -.06, MD - .08, .40, 'holz')
b.quader(-.76, -.06, 0, .76, 0, MD + .01, 'holz', ohne='ho')
b.quader(-.72, 0, 0, .72, .32, MD - .01, 'lack', ohne='hu')
b.quader(-.70, .32, 0, .70, 1.62, MD - .03, 'gitter', ohne='hou')
for x in (-.70, -.235, .235, .70):
    b.quader(x - .035, .32, MD - .03, x + .035, 1.62, MD - .004, 'lack', ohne='hou')
for y in (1.06, 1.57):
    b.quader(-.70, y - .03, MD - .03, .70, y + .03, MD - .008, 'lack', ohne='hlr')
b.profil([(0, 1.62), (MD + .06, 1.62), (MD + .10, 1.66), (MD + .10, 1.70), (0, 1.86)], -.82, .82, 'holz', enden=True)

# kleines tiefes Fenster mit Eisengitter und Holzsturz: Lehmhäuser, Medina
WK, HKL = .5, .7
LK = bogen('gerade', -WK / 2, WK / 2, 0, HKL)
b = K.teil('og_klein', 'og', loch=LK, sitz=1.45, gewicht=3, familie='lehm')
b.zug([(.045, 0), (.045, .012), (0, .012), (0, -.30)], LK, 'putz')
b.fenster(LK, .27, 'holz', 'glas', nx=1, ny=1, rb=.04)
b.gitter(-WK / 2, 0, WK / 2, HKL, -.05, 3, 3, 'eisen')
b.quader(-WK / 2 - .16, HKL + .012, 0, WK / 2 + .16, HKL + .11, .03, 'holz', ohne='h')

# Lüftungsschlitz: lässt die Wand fast geschlossen
LS_ = bogen('gerade', -.09, .09, 0, .48)
b = K.teil('og_luke', 'og', loch=LS_, sitz=1.75, gewicht=3, familie='lehm')
b.zug([(.03, 0), (.03, .01), (0, .01), (0, -.26)], LS_, 'putz')
b.scheibe(LS_, -.26, 'dunkel')

# Fenster mit gestrichenem Eisenkorb, unten ausgebaucht (Sidi Bou Said)
WQ, HQ = .9, 1.25
LQ = bogen('gerade', -WQ / 2, WQ / 2, 0, HQ)
b = K.teil('og_korb', 'og', loch=LQ, sitz=.95, gewicht=3, familie='weiss')
b.zug(GEW, LQ, 'putz'); bank(b, WQ)
b.scheibe(LQ, -.10, 'dunkel')
laden(b, -WQ / 2 + .005, -.004, .01, HQ - .01, z0=-.075)
laden(b, .004, WQ / 2 - .005, .01, HQ - .01, z0=-.075)
for i in range(5):
    x = -.46 + i * .23
    stange(b, (x, HQ + .06, .13), (x, .42, .13), .018, 'eisen_a'); stange(b, (x, .42, .13), (x, -.10, .25), .018, 'eisen_a')
for y, z in ((HQ + .06, .13), (.42, .13), (-.10, .25)):
    stange(b, (-.50, y, z), (.50, y, z), .02, 'eisen_a')
    if y != .42:
        stange(b, (-.50, y, 0), (-.50, y, z), .02, 'eisen_a'); stange(b, (.50, y, 0), (.50, y, z), .02, 'eisen_a')

# Balkontür mit kleinem Betonbalkon, gemauerte verputzte Brüstung, Wäsche darüber
WT, HT = .95, 2.15
LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
b = K.teil('og_balkon', 'og', loch=LT, sitz=.05, gewicht=1, balkon=1)
b.zug(GEW, LT, 'putz')
b.fenster(LT, .14, 'holz', 'glas', nx=2, ny=3)
laden(b, WT / 2 + .02, WT / 2 + .50, .02, HT - .02)
BX, BZ = 1.18, .88
b.quader(-BX, -.17, 0, BX, -.02, BZ, 'beton', ohne='ho')
b.quader(-BX, -.02, BZ - .11, BX, .92, BZ, 'putz', ohne='u')
b.quader(-BX, -.02, 0, -BX + .11, .92, BZ - .11, 'putz', ohne='uhv'); b.quader(BX - .11, -.02, 0, BX, .92, BZ - .11, 'putz', ohne='uhv')
tuch(b, -.95, -.45, .30, .925, BZ + .008, 'tuch_r'); tuch(b, -.30, .10, .45, .925, BZ + .008, 'tuch_w'); tuch(b, .35, .98, .18, .925, BZ + .008, 'tuch_g')
b.viereck((-.95, .925, BZ + .008), (-.45, .925, BZ + .008), (-.45, .925, BZ - .12), (-.95, .925, BZ - .12), 'tuch_r'); b.viereck((.35, .925, BZ + .008), (.98, .925, BZ + .008), (.98, .925, BZ - .12), (.35, .925, BZ - .12), 'tuch_g')

# ---------- Erdgeschoss ----------
WS, HS = 2.3, 2.15
LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
RAHM = [(.10, 0), (.10, .03), (0, .03), (0, -.12)]
b = K.teil('eg_laden', 'eg', art='laden', loch=LS, sitz=.05, gewicht=3, boden=1, breit=1)   # Laden, Rolltor unten, grünes Schild
b.zug(RAHM, LS, 'beton')
b.scheibe(LS, -.10, 'rolltor')
b.quader(-WS / 2, 0, -.10, WS / 2, .07, -.06, 'eisen', ohne='hlru')
b.quader(-1.2, 2.20, .03, 1.2, 2.70, .09, 'schild_a', ohne='h')

b = K.teil('eg_laden_auf', 'eg', art='laden', loch=LS, sitz=.05, gewicht=2.4, boden=1, breit=1)   # offener Laden mit Regalen, Kisten davor, gestreifte Markise
b.zug(RAHM, LS, 'beton')
b.zug([(0, -.12), (0, -.95)], LS, 'innen')
b.scheibe(LS, -.95, 'ware')
b.scheibe([(-WS / 2, 1.55), (WS / 2, 1.55), (WS / 2, HS), (-WS / 2, HS)], -.10, 'rolltor')
b.quader(-WS / 2, 1.50, -.12, WS / 2, 1.55, -.07, 'eisen', ohne='hlr')
b.quader(-1.05, -.05, .08, -.45, .30, .55, 'holz_d', ohne='hu'); b.viereck((-1.03, .302, .53), (-.47, .302, .53), (-.47, .302, .10), (-1.03, .302, .10), 'ware')
b.quader(-.38, -.05, .10, .18, .22, .50, 'holz_d', ohne='hu'); b.viereck((-.36, .222, .48), (.16, .222, .48), (.16, .222, .12), (-.36, .222, .12), 'ware')
MY, MZ = 2.20, 1.15
b.viereck((-WS / 2 - .1, MY - .42, MZ), (WS / 2 + .1, MY - .42, MZ), (WS / 2 + .1, MY, .04), (-WS / 2 - .1, MY, .04), 'streif')
b.viereck((WS / 2 + .1, MY - .426, MZ), (-WS / 2 - .1, MY - .426, MZ), (-WS / 2 - .1, MY - .006, .04), (WS / 2 + .1, MY - .006, .04), 'streif')
b.viereck((-WS / 2 - .1, MY - .60, MZ), (WS / 2 + .1, MY - .60, MZ), (WS / 2 + .1, MY - .42, MZ), (-WS / 2 - .1, MY - .42, MZ), 'streif')
b.viereck((WS / 2 + .1, MY - .60, MZ - .006), (-WS / 2 - .1, MY - .60, MZ - .006), (-WS / 2 - .1, MY - .42, MZ - .006), (WS / 2 + .1, MY - .42, MZ - .006), 'streif')
for x in (-WS / 2 - .08, WS / 2 + .08):
    stange(b, (x, MY - .43, MZ), (x, MY - .02, .04), .022, 'eisen')
b.quader(-1.2, 2.25, .03, 1.2, 2.75, .09, 'schild_b', ohne='h')

WG, HG = 2.0, 2.3
LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
b = K.teil('eg_tor', 'eg', art='tor', loch=LG, sitz=.04, gewicht=1.6, boden=1, breit=1)   # Werkstatt: zweiflügliges Blechtor, Schild darüber
b.zug(RAHM, LG, 'beton')
b.scheibe(LG, -.09, 'blech')
b.quader(-.02, 0, -.09, .02, HG, -.07, 'eisen', ohne='hou')
for x in (-.52, .52):
    b.quader(x - .40, .25, -.09, x + .40, 1.05, -.078, 'blech', ohne='h'); b.quader(x - .40, 1.25, -.09, x + .40, 2.05, -.078, 'blech', ohne='h')
b.quader(-.95, 2.42, .02, .95, 2.87, .07, 'schild_d', ohne='h')

WE, HE = 1.1, 2.2
LE = bogen('gerade', -WE / 2, WE / 2, 0, HE)
b = K.teil('eg_tuer_blech', 'eg', art='tuer', loch=LE, sitz=.14, gewicht=2, boden=1)   # Hauseingang: Blechtür mit vergittertem Oberlicht, Betonstufe, Vordach
b.zug(RAHM, LE, 'beton')
b.scheibe(bogen('gerade', -WE / 2, WE / 2, 0, 1.72), -.09, 'blech')
b.scheibe([(-WE / 2, 1.72), (WE / 2, 1.72), (WE / 2, HE), (-WE / 2, HE)], -.11, 'glas')
b.quader(-WE / 2, 1.69, -.09, WE / 2, 1.75, -.06, 'blech', ohne='hlr')
b.quader(-.018, 0, -.09, .018, 1.72, -.072, 'blech', ohne='hou')
b.gitter(-WE / 2, 1.75, WE / 2, HE, -.085, 7, 1, 'eisen')
b.quader(-WE / 2 - .25, -.14, 0, WE / 2 + .25, 0, .36, 'beton', ohne='hu')
b.quader(-WE / 2 - .30, HE + .14, 0, WE / 2 + .30, HE + .24, .55, 'beton', ohne='h')

WF2, HF2 = .8, 1.0
LF2 = bogen('gerade', -WF2 / 2, WF2 / 2, 0, HF2)
b = K.teil('eg_fenster', 'eg', art='fenster', loch=LF2, sitz=1.4, gewicht=2)   # vergittertes Fenster
b.zug(GEW, LF2, 'putz'); bank(b, WF2)
b.fenster(LF2, .15, 'holz', 'glas', nx=2, ny=2)
b.gitter(-WF2 / 2, 0, WF2 / 2, HF2, -.04, 5, 4, 'eisen')

# Marokko: Hufeisenbogentür aus Zedernholz mit Nägeln, Zellige ringsum, grün glasiertes Ziegelvordach
WM, YM, NB = 1.2, 1.35, 12
LM = hufeisen(WM, YM, n=NB)
bg = LM[2:]                                  # Bogenpunkte vom rechten Kämpfer über den Scheitel zum linken
b = K.teil('eg_tor_medina', 'eg', art='tuer', loch=LM, sitz=.12, gewicht=1, boden=1, breit=1)
PX, PY = 1.0, 2.50
b.flaeche([(x, y, .03) for x, y in [(WM / 2, 0), (PX, 0), (PX, PY), (0, PY)] + [bg[i] for i in range(NB // 2, -1, -1)]], 'zellige')
b.flaeche([(x, y, .03) for x, y in [(-PX, 0), (-WM / 2, 0)] + [bg[i] for i in range(NB, NB // 2 - 1, -1)] + [(0, PY), (-PX, PY)]], 'zellige')
b.zug([(.14, .03), (.14, .065), (.02, .065), (0, .05), (0, -.22)], LM, 'stein')
b.quader(-PX - .09, 0, 0, -PX, PY + .09, .055, 'stein', ohne='hu'); b.quader(PX, 0, 0, PX + .09, PY + .09, .055, 'stein', ohne='hu')
b.quader(-PX, PY, 0, PX, PY + .09, .055, 'stein', ohne='hlr')
b.scheibe(LM, -.20, 'nagel')
b.quader(-.014, 0, -.20, .014, 2.05, -.182, 'holz', ohne='hou')
for x in (-.13, .13):
    b.dreh([(.0, 0), (.04, .0), (.05, .03), (.03, .06), (.0, .07)], x, -.20, 6, 'eisen', y0=1.05)
VY, VZ = 2.88, .72
b.viereck((-1.25, VY - .26, VZ), (1.25, VY - .26, VZ), (1.25, VY, .03), (-1.25, VY, .03), 'gruen')
b.viereck((1.25, VY - .268, VZ), (-1.25, VY - .268, VZ), (-1.25, VY - .008, .03), (1.25, VY - .008, .03), 'holz')
b.viereck((-1.25, VY - .33, VZ), (1.25, VY - .33, VZ), (1.25, VY - .26, VZ), (-1.25, VY - .26, VZ), 'holz')
for x in (-1.1, 0, 1.1):
    konsole(b, x, VY - .27, VZ - .12, .26, 'holz', d=.035)
b.quader(-.85, -.12, 0, .85, 0, .30, 'stein', ohne='hu')

# schlichte Bogentür mit Nägeln im Steingewände: Medina, Tunesien (dort himmelblau), Dörfer
WD, YD = 1.0, 1.5
LD = hufeisen(WD, YD, ueber=R(11), n=10)
b = K.teil('eg_tuer_bogen', 'eg', art='tuer', loch=LD, sitz=.12, gewicht=2, boden=1)
b.zug([(.17, 0), (.17, .04), (.02, .04), (0, .025), (0, -.22)], LD, 'stein')
b.scheibe(LD, -.20, 'nagel')
b.quader(-.014, 0, -.20, .014, 2.0, -.182, 'holz', ohne='hou')
for x in (-.12, .12):
    b.dreh([(.0, 0), (.04, .0), (.05, .03), (.03, .06), (.0, .07)], x, -.20, 6, 'eisen', y0=1.02)
b.quader(-.78, -.12, 0, .78, 0, .30, 'stein', ohne='hu')

# ---------- Bänder ----------
b = K.teil('sims', 'sims', breite=2.0)           # Rand der Dachdecke aus Beton
b.profil([(0, -.30), (.05, -.30), (.05, -.03), (.035, 0), (0, 0)], 0, 2.0, 'beton')

b = K.teil('sims_zinnen', 'sims', breite=2.4)    # gestufte Zinnen auf der Brüstung (Kasbah, Medina)
for x in (.6, 1.8):
    b.quader(x - .36, ATT, -.25, x + .36, ATT + .30, .012, 'putz', ohne='u')
    b.quader(x - .18, ATT + .30, -.25, x + .18, ATT + .56, .012, 'putz', ohne='u')

b = K.teil('sims_putz', 'sims', breite=2.0)      # gekalkte Mauerkrone, leicht vorstehend
b.quader(0, ATT, -.27, 2.0, ATT + .07, .035, 'putz', ohne='lru')

b = K.teil('band', 'band', breite=2.0)           # Deckenrand zwischen den Geschossen
b.profil([(0, -.14), (.04, -.14), (.04, .14), (0, .14)], 0, 2.0, 'beton')

# Bewehrungseisen: Stützenstümpfe über der Brüstung, das nächste Geschoss kommt, wenn Geld da ist
rz = random.Random(11)
b = K.teil('krone_eisen', 'krone', breite=9.0)
for x in (.2, 3.05, 5.95, 8.8):
    h = ATT + .25 + rz.random() * .45
    b.quader(x - .15, 0, -.28, x + .15, h, .016, 'beton_d', ohne='u')
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        o = (x + sx * .09, h, -.13 + sz * .09)
        stange(b, o, (o[0] + (rz.random() - .5) * .16, h + .45 + rz.random() * .55, o[2] + (rz.random() - .5) * .16), .026, 'rost')

# ---------- Dach ----------
b = K.teil('dach_schuesseln', 'dach', gewicht=4, nur='flach')   # drei Satellitenschüsseln auf Stangen, alle schauen in dieselbe Richtung
for x, z, h, r, az in ((-.9, .2, 1.3, .50, .25), (.3, -.5, 1.0, .62, .32), (1.2, .5, 1.55, .40, .2)):
    d = (math.sin(az) * .72, .70, math.cos(az) * .72)
    sp = schale(b, (x + d[0] * .25, h + .15, z + d[2] * .25), d, r, r * .22, 'plastik')
    stange(b, (x, -.1, z), (x, h, z), .05, 'eisen'); stange(b, (x, h, z), tuple(sp), .04, 'eisen')

b = K.teil('dach_tank', 'dach', gewicht=1.5, nur='flach')       # Wassertanks: weißer Kunststoff auf Betonsockel, schwarzes Fass auf Eisengestell
b.quader(-1.35, -.1, -.6, -.15, .45, .6, 'beton_d', ohne='u')
b.dreh([(.52, .45), (.55, .60), (.55, 1.50), (.48, 1.66), (.18, 1.74), (.0, 1.74)], -.75, 0, 10, 'plastik')
b.dreh([(.42, .50), (.42, 1.42), (.34, 1.52), (.0, 1.55)], .85, .1, 8, 'fass')
for sx in (-1, 1):
    for sz in (-1, 1):
        stange(b, (.85 + sx * .34, -.1, .1 + sz * .34), (.85 + sx * .30, .50, .1 + sz * .30), .045, 'rost')
stange(b, (-.2, .62, 0), (.43, .62, .1), .04, 'plastik')

rz = random.Random(5)
b = K.teil('dach_stuetzen', 'dach', gewicht=3, nur='flach')     # angefangenes Geschoss: Stützen mit Eisen, ein Stück Mauer, ein Stapel Ziegel
for x, z in ((-1.6, -1.5), (1.6, -1.5), (-1.6, 1.5), (1.6, 1.5)):
    h = .9 + rz.random() * .7
    b.quader(x - .15, -.1, z - .15, x + .15, h, z + .15, 'beton_d', ohne='u')
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        o = (x + sx * .09, h, z + sz * .09)
        stange(b, o, (o[0] + (rz.random() - .5) * .18, h + .5 + rz.random() * .6, o[2] + (rz.random() - .5) * .18), .026, 'rost')
b.quader(-1.45, -.1, -1.58, 1.45, .75, -1.44, 'ziegel_d', ohne='u')
b.quader(.2, -.1, .3, 1.1, .45, .8, 'ziegel_d', ohne='u')

b = K.teil('dach_tauben', 'dach', gewicht=.8, nur='flach')      # Taubenhaus der Kairoer Dächer: bunter Bretterkasten hoch auf Stelzen
for sx in (-1, 1):
    for sz in (-1, 1):
        stange(b, (sx * 1.0, -.1, sz * 1.0), (sx * .85, 3.2, sz * .85), .09, 'holz_d')
for i, (p, q) in enumerate((((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1)))):
    stange(b, (p[0] * .97, .5, p[1] * .97), (q[0] * .88, 2.6, q[1] * .88), .05, 'holz_d')
    stange(b, (p[0] * .92, 1.7, p[1] * .92), (q[0] * .92, 1.7, q[1] * .92), .05, 'holz_d')
b.quader(-1.2, 3.2, -1.2, 1.2, 3.28, 1.2, 'holz_d', ohne='o')
b.quader(-1.0, 3.28, -1.0, 1.0, 4.45, 1.0, 'lack_d', ohne='uo')
b.quader(-1.03, 4.45, -1.03, 1.03, 4.95, 1.03, 'gitter_d', ohne='uo')
b.quader(-1.12, 4.95, -1.12, 1.12, 5.02, 1.12, 'holz_d')

b = K.teil('dach_kuppel', 'dach', gewicht=1, nur='flach')       # kleine gekalkte Kuppel auf würfelförmigem Unterbau
b.quader(-1.3, -.1, -1.3, 1.3, .85, 1.3, 'putz_d', ohne='u')
b.dreh([(1.2, .85), (1.15, 1.25), (.97, 1.64), (.68, 1.94), (.33, 2.11), (.0, 2.16)], 0, 0, 10, 'putz_d')
b.dreh([(.06, 2.14), (.09, 2.24), (.03, 2.34), (.0, 2.46)], 0, 0, 5, 'putz_d')

b = K.teil('dach_haus', 'dach', gewicht=1.5, nur='flach')       # Treppenhaus aufs Dach mit Blechtür, daneben die Wäscheleine
b.quader(-1.3, -.1, -1.1, 1.3, 2.25, 1.1, 'putz_d', ohne='uo')
b.quader(-1.38, 2.25, -1.18, 1.38, 2.37, 1.18, 'beton_d')
b.viereck((-.42, 0, 1.11), (.42, 0, 1.11), (.42, 1.92, 1.11), (-.42, 1.92, 1.11), 'blech')
stange(b, (3.9, -.1, .7), (3.9, 1.95, .7), .05, 'eisen'); stange(b, (1.3, 1.85, .7), (3.9, 1.85, .7), .014, 'eisen')
for x0, x1, y0, m in ((1.5, 1.95, .95, 'tuch_w'), (2.05, 2.35, 1.25, 'tuch_b'), (2.45, 2.95, .85, 'tuch_r'), (3.05, 3.4, 1.1, 'tuch_w'), (3.45, 3.8, 1.3, 'tuch_g')):
    tuch(b, x0, x1, y0, 1.85, .7, m)

# ---------- Anbauten ----------
b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.67, anteil=.2, geschosse='og', fern=1)   # Klimagerät unter dem Fenster, Schlauch nach unten
b.quader(-1.25, 0, .07, -.45, .55, .36, 'plastik')
b.flaeche([(-.93 + .19 * math.cos(t), .275 + .19 * math.sin(t), .368) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 'fass')
for x in (-1.15, -.55):
    stange(b, (x, -.02, 0), (x, -.02, .38), .03, 'eisen')
stange(b, (-1.29, .3, .1), (-1.31, -.9, .02), .03, 'fass')

b = K.teil('anbau_schuessel', 'anbau', platz='grenze', hoehe=1.5, anteil=.1, geschosse='og')   # Schüssel am Wandarm
sp = schale(b, (.0, .32, .78), (.2, .68, .7), .42, .10, 'plastik')
stange(b, (0, 0, 0), (0, .05, .5), .04, 'eisen'); stange(b, (0, .05, .5), tuple(sp), .04, 'eisen')

b = K.teil('anbau_schild', 'anbau', platz='grenze', hoehe=2.55, anteil=.12, geschosse='eg')   # Nasenschild
b.quader(-.025, 0, .16, .025, .46, 1.16, 'schild_c')
stange(b, (0, .40, 0), (0, .40, .18), .03, 'eisen'); stange(b, (0, .06, 0), (0, .06, .18), .03, 'eisen')

b = K.teil('anbau_laterne', 'anbau', platz='grenze', hoehe=2.7, anteil=.07, geschosse='eg')   # schmiedeeiserne Laterne
stange(b, (0, 0, 0), (0, 0, .40), .026, 'eisen'); stange(b, (0, -.22, 0), (0, 0, .34), .02, 'eisen')
b.dreh([(.0, -.40), (.05, -.38), (.10, -.16), (.11, -.12), (.03, -.04), (.0, -.04)], 0, .38, 6, 'glas')
b.dreh([(.11, -.12), (.13, -.11), (.07, -.03), (.02, .02), (.0, .05)], 0, .38, 6, 'eisen')


# ---------- Kachelbare Flächen ----------
def kachel(schluessel, tex, breite, hell=None, orm=False, stapel=False, n=1024, farbe=(1, 1, 1)):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (wueste_k_<schlüssel>) und mit stapel für Fotos, die doppelt so breit wie hoch sind:
    die werden zweimal übereinandergelegt, damit die Ziegel ihre echten Verhältnisse behalten"""
    def hol(karte, daten):
        p = K._tex(tex, karte)
        if not p:
            return None
        x = lade(p, n, daten)[:, :, :3]
        if stapel:
            x = x.reshape(n // 2, 2, n, 3).mean(1)
            x = np.concatenate([x, x], 0)
        return x
    c = hol('color', False)
    if hell:
        lin = von_srgb(c)
        c = nach_srgb(np.clip(lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell * np.array(farbe, np.float32), 0, 1))
    d = 'wueste_k_' + schluessel
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    nm = hol('normal', True)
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


PROBE = bool(os.environ.get('RAMPE_PROBE'))
if not PROBE:
    kachel('putz', 'plastered_wall', 2.0, hell=.82)          # feiner staubiger Putz
    kachel('ziegel', 'Bricks085', 1.6, stapel=True)          # rote Ziegel mit breiten hellen Fugen
    kachel('erde', 'red_plaster_weathered', 2.0, hell=.82)   # streifiger Lehmputz (Marrakesch)
    kachel('lehm', 'clay_block_wall', 2.0, hell=.82)         # rissiger Lehmbewurf; als Mauer unter dem Putz in Marokko
    kachel('lehmroh', 'clay_block_wall', 2.0, hell=.2, farbe=(1.6, .9, .55))   # derselbe Lehm dunkel und rotbraun: die Stampferde unter dem Putz
    kachel('kalk', 'Plaster003', 2.0, hell=.84)              # dick gekalkter rauer Putz
    kachel('quader', 'sandstone_blocks_05', 2.6, hell=.80)   # bossierter heller Kalkstein
    kachel('dach', 'Concrete036', 4.0, hell=.74, orm=True)   # staubiger Estrich

# ---------- Regeln ----------
DACH = lambda farbe, kamine: {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farbe': farbe, 'kamine': kamine, 'attika': ATT}
K.regeln = {   # Ägypten und Levante
    'feld': [2.5, 3.2], 'geschoss': 3.0, 'erdgeschoss': 3.5, 'rand': .3,
    'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .5, 'feucht': .4, 'algen': 0, 'flecken': .9, 'gewicht': 1, 'familien': ['putz', 'alt']},
    'waende': [{'name': 'roh', 'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .3, 'algen': 0, 'flecken': .55, 'gewicht': 1.3, 'farben': ['#ffffff', '#f3e6da', '#e9dccd', '#fff4ea'], 'familien': ['roh']}],
    'brandwand': {'art': 'roh', 'farbe': '#f1e6da'},
    'farben': {'wand': ['#c9b79a', '#bfae94', '#d4c4a4', '#b8aa98', '#d9c9a8', '#c2a988', '#a89c8c', '#d6b98c', '#cfa890', '#b9bfae', '#c8c0b0'], 'akzent': ['#5a4630', '#3f5a4a', '#3d5f73', '#6b5a45', '#7a4a36', '#48626b', '#4a5a3a']},
    'dach': DACH('#d6c9b2', 2.8),
    'haus': {'breite': [6, 13], 'traufsprung': 3.0},
    'balkon': .5, 'balkonGeschosse': [1, 2, 3, 4, 5, 6, 7], 'edel': 0, 'band': .3, 'baender': 'alle', 'dg': 0, 'krone': .5, 'symmetrie': .15,
    'tueren': {'abstand': 11, 'mitte': .3, 'wand': 2.6}, 'hof': {'fenster': .6},
}


def probe(pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander: zum Prüfen von Form und Farbe, ohne zu backen"""
    sc = K.sc
    teile = [t for t in K.teile if not nur or t.name in nur]
    sp = max(1, math.ceil(math.sqrt(len(teile) * 2.2)))
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0)
        lo, hi = t.grenzen()
        ob.location = ((i % sp) * 4.4 - (lo[0] + hi[0]) / 2, 0, -(i // sp) * 5.6 - lo[1])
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
    print('Dreiecke:', ' '.join('%s %d' % (t.name, sum(len(f[0]) - 2 for f in t.f)) for t in teile), 'zusammen', sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile))


def flaechen():
    """Druckt, wie viel Oberfläche jedes Teil und jedes Material in den Atlas bringt (mit der Dichte gewichtet)"""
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
        print('  %-18s %6.1f m2  gewichtet %5.1f' % (t.name, roh_, gew))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('Gewichtete Fläche zusammen %.1f m2: bei 60 %% Füllung %.0f Punkte je Meter im 2048er Atlas' % (ges, 2048 * math.sqrt(.6 / ges)))


if PROBE:
    flaechen()
    if os.environ.get('RAMPE_PROBE') == '2':
        sys.exit(0)
    nur = os.environ.get('RAMPE_NUR')
    probe(a[2], nur.split(',') if nur else None)
    sys.exit(0)

# Hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))
K.fertig(None)


# ---------- Spielarten: dieselben Teile und Bilder, andere Auswahl, Gewichte und Regeln ----------
def spielart(name, liste, regeln, kacheln):
    """liste: [(Teilname, {Angaben, die für diese Spielart anders sind; None löscht eine Angabe})]. Ein Teil darf mehrfach vorkommen (etwa als eg und og)"""
    js = json.load(open(os.path.join(K.aus, 'wueste_alle.json'), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    teile = []
    for tn, anders in liste:
        t = dict(nach[tn]); t.update(anders)
        teile.append({k: v for k, v in t.items() if v is not None})
    namen = {t['name'] for t in teile}
    schreibe_glb(os.path.join(K.aus, name + '.glb'), [K._netz(t) for t in K.teile if t.name in namen])
    js.update(name=name, regeln=regeln, teile=teile, kacheln={k: js['kacheln'][k] for k in kacheln})
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


os.replace(os.path.join(K.aus, 'wueste.json'), os.path.join(K.aus, 'wueste_alle.json'))
T = lambda name, **anders: (name, anders)
DACHTEILE = lambda **g: [T(n, gewicht=w) for n, w in g.items()]

spielart('wueste', [
    T('og_roh_a'), T('og_roh_zu'), T('og_roh_leer'), T('og_roh_loch'), T('og_a'), T('og_zu'), T('og_waesche'), T('og_bogen', gewicht=2.4), T('og_mash', gewicht=.5), T('og_balkon'),
    T('eg_laden'), T('eg_laden_auf'), T('eg_tor'), T('eg_tuer_blech'), T('eg_fenster'), T('sims'), T('band'), T('krone_eisen'),
    *DACHTEILE(dach_schuesseln=4, dach_stuetzen=3, dach_tauben=.8, dach_tank=1.2, dach_haus=1.5),
    T('anbau_klima'), T('anbau_schuessel'), T('anbau_schild')], K.regeln, ['putz', 'ziegel', 'dach'])

spielart('wueste_medina', [
    T('og_klein', gewicht=3, familie='medina'), T('og_luke', gewicht=4, familie='medina'), T('og_bogen', gewicht=1, familie='medina', sitz=1.0), T('og_mash', edel=1, familie=None, gewicht=1),
    T('eg_tor_medina', gewicht=1), T('eg_tuer_bogen', gewicht=1.6), T('og_luke', rolle='eg', art='fenster', gewicht=4, sitz=2.0), T('og_klein', rolle='eg', art='fenster', gewicht=1.5, sitz=1.9),
    T('eg_laden', gewicht=.5), T('sims_zinnen'), *DACHTEILE(dach_haus=2, dach_schuesseln=1.5, dach_kuppel=.4), T('anbau_laterne'), T('anbau_schuessel', anteil=.04)], {
    'feld': [2.9, 4.2], 'geschoss': 3.1, 'erdgeschoss': 3.7, 'rand': .6,
    'wand': {'name': 'erde', 'kachel': 'erde', 'mauer': 'lehmroh', 'abplatzen': .35, 'feucht': .55, 'algen': 0, 'flecken': .9},
    'farben': {'wand': ['#c98a6b', '#c47f5f', '#d19a7c', '#b9785a', '#cf8f6a', '#d6a58a', '#c2876a'], 'akzent': ['#4a2f1c', '#3b2416', '#56361f', '#1f5a3c', '#2c4f7a', '#40291a']},
    'dach': DACH('#d9b9a0', .9), 'haus': {'breite': [7, 16], 'traufsprung': 1.6},
    'balkon': 0, 'edel': .2, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .1, 'tueren': {'abstand': 13, 'mitte': .4, 'wand': 3.0}, 'hof': {'fenster': .5},
}, ['erde', 'lehmroh', 'dach'])

spielart('wueste_weiss', [
    T('og_korb', gewicht=3, familie='weiss'), T('og_a', gewicht=2, familie='weiss'), T('og_zu', gewicht=2, familie='weiss'), T('og_klein', gewicht=1.5, familie='weiss'), T('og_mash', edel=1, familie=None, gewicht=1),
    T('eg_tuer_bogen', gewicht=2), T('eg_fenster', gewicht=2), T('og_korb', rolle='eg', art='fenster', gewicht=3, sitz=1.25), T('og_klein', rolle='eg', art='fenster', gewicht=2, sitz=1.8),
    T('sims_putz'), *DACHTEILE(dach_kuppel=1, dach_haus=1.5, dach_tank=.5, dach_schuesseln=.6), T('anbau_laterne', anteil=.1)], {
    'feld': [2.6, 3.6], 'geschoss': 3.1, 'erdgeschoss': 3.5, 'rand': .5,
    'wand': {'name': 'kalk', 'kachel': 'kalk', 'abplatzen': 0, 'feucht': .22, 'algen': 0, 'flecken': .3},
    'farben': {'wand': ['#f4f1ea', '#efece4', '#f7f5ef', '#ece8de', '#f2efe6'], 'akzent': ['#2f7fc4', '#3a8fd0', '#2a6fb5', '#2f7fc4', '#3585c8', '#2f9aa8']},
    'dach': DACH('#f1ece0', .7), 'haus': {'breite': [6, 12], 'traufsprung': 1.2},
    'balkon': 0, 'edel': .5, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .25, 'tueren': {'abstand': 9, 'mitte': .4, 'wand': 2.6}, 'hof': {'fenster': .6},
}, ['kalk', 'dach'])

spielart('wueste_dorf', [
    T('og_klein', gewicht=3, familie='lehm'), T('og_luke', gewicht=2, familie='lehm'), T('og_zu', gewicht=2, familie='lehm'),
    T('eg_tuer_bogen', gewicht=2), T('eg_tuer_blech', gewicht=1.5), T('og_klein', rolle='eg', art='fenster', gewicht=3, sitz=1.5), T('og_zu', rolle='eg', art='fenster', gewicht=2, sitz=1.1),
    T('og_luke', rolle='eg', art='fenster', gewicht=1.5, sitz=1.9), T('eg_tor', gewicht=.6), T('sims_putz'),
    *DACHTEILE(dach_kuppel=1, dach_stuetzen=1.5, dach_schuesseln=2, dach_haus=.6), T('anbau_schuessel', anteil=.05)], {
    'feld': [2.7, 3.8], 'geschoss': 3.0, 'erdgeschoss': 3.3, 'rand': .5,
    'wand': {'name': 'lehm', 'kachel': 'lehm', 'mauer': 'lehmroh', 'abplatzen': .3, 'feucht': .5, 'algen': 0, 'flecken': .8},
    'farben': {'wand': ['#b08a5e', '#a67f55', '#c09a6c', '#b8905f', '#e6dcc6', '#b9cfd6', '#d2aa5a', '#ad865c'], 'akzent': ['#2a7f9a', '#2f6fb0', '#3a8a4a', '#a8402c', '#c98a1e', '#2f8f8a']},
    'dach': DACH('#c9ac84', 1.1), 'haus': {'breite': [6, 12], 'traufsprung': .9},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': .12, 'symmetrie': .2, 'tueren': {'abstand': 9, 'mitte': .5, 'wand': 2.6}, 'hof': {'fenster': .4},
}, ['lehm', 'lehmroh', 'dach'])

spielart('wueste_stein', [
    T('og_bogen', gewicht=3, familie='stein'), T('og_a', gewicht=3, familie='stein'), T('og_zu', gewicht=2, familie='stein'), T('og_waesche', gewicht=1, familie='stein'), T('og_balkon'),
    T('eg_tuer_blech', gewicht=2), T('eg_tuer_bogen', gewicht=1), T('eg_fenster', gewicht=3), T('eg_laden', gewicht=1.5), T('eg_laden_auf', gewicht=1), T('eg_tor', gewicht=1),
    T('sims'), T('krone_eisen'), *DACHTEILE(dach_tank=5, dach_schuesseln=2, dach_haus=1.2, dach_stuetzen=1), T('anbau_klima'), T('anbau_schuessel', anteil=.05), T('anbau_schild', anteil=.06)], {
    'feld': [2.6, 3.4], 'geschoss': 3.1, 'erdgeschoss': 3.5, 'rand': .45,
    'wand': {'name': 'quader', 'kachel': 'quader', 'abplatzen': 0, 'feucht': .2, 'algen': 0, 'flecken': .45},
    'farben': {'wand': ['#e8dcc0', '#e2d4b6', '#eadfc8', '#dccdb0', '#f0e6d0', '#e4d6ba'], 'akzent': ['#3c5a48', '#5a4630', '#40586a', '#7a7468', '#4a4a44']},
    'dach': DACH('#ddd2bc', 2.2), 'haus': {'breite': [8, 15], 'traufsprung': 2.0},
    'balkon': .35, 'balkonGeschosse': [1, 2, 3, 4], 'edel': 0, 'band': 0, 'dg': 0, 'krone': .25, 'symmetrie': .4, 'tueren': {'abstand': 12, 'mitte': .5, 'wand': 2.6}, 'hof': {'fenster': .6},
}, ['quader', 'dach'])
os.remove(os.path.join(K.aus, 'wueste_alle.json'))

# ---------- Vorschau ----------
if len(a) > 2:
    for t in K.teile:
        if t.name in ('sims_zinnen', 'sims_putz'):
            t.rolle = 'aus'
    K.vorschau(a[2], reihen=[['eg_laden', 'eg_tuer_blech', 'eg_laden_auf', 'eg_tor', 'eg_fenster', 'eg_tuer_bogen', 'eg_tor_medina'], ['og_roh_a', 'og_roh_leer', 'og_roh_zu', 'og_roh_loch', 'og_a', 'og_balkon', 'og_waesche'],
                             ['og_roh_zu', 'og_roh_a', 'og_roh_loch', 'og_roh_leer', 'og_bogen', 'og_mash', 'og_korb'], ['og_klein', 'og_luke', 'og_zu', 'dach_schuesseln', 'dach_tank', 'dach_kuppel', 'dach_tauben']],
               wand=(.55, .46, .34), akzent=(.10, .22, .30), feld=BW)
