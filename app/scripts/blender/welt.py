# Bausatz Welt: der neutrale Bausatz für alle Gegenden ohne eigenen. Gewöhnliche Häuser aus dem späten 20. Jahrhundert, wie sie fast
# überall stehen: verputzte und gestrichene Betonhäuser mit schlichten Alu- und Kunststofffenstern, kleine Balkone mit Stabgeländer,
# Läden mit Rolltor und Schildern ohne Schrift (nur Bildzeichen und Farbbänder), Klimageräte, Fallrohre, Schüsseln, Wohnblöcke mit Loggien.
# Ein Backlauf, fünf Spielarten (je eine JSON; alle teilen sich welt.glb und die Bilder):
#   welt        Kleinstadt und Vorstadt gemischt: 2 bis 5 Geschosse, Läden, Flachdach neben flach geneigtem Ziegeldach
#   welt_dorf   niedrige freistehende Häuser auf dem Land: 1 bis 2 Geschosse, geneigtes Ziegeldach, Garage, kaum Läden
#   welt_block  Wohnblöcke ab 5 Geschossen: Loggienbänder mit farbigen Brüstungen, Flachdach mit Aufbauten
#   welt_warm   warme Gegenden: nur Flachdächer, helle Farben, Vordächer, Sonnenblenden, Rollläden, Wassertanks, viele Klimageräte
#   welt_kalt   kalte Gegenden: steile dunkle Blechdächer, keine Flachdächer, Kamine, Dachfenster, kein Klimagerät
# Wahl der Spielart (Vorschlag für die Einbindung; b = geografische Breite, h = Wandhöhe, f = Grundfläche, dicht = Häuser stehen Wand an Wand oder Stadtkern):
#   h >= 40 m: hochhaus.  h >= 15 m oder (h >= 12 m und f >= 500 m2): welt_block.
#   sonst |b| < 30: welt_warm;  |b| >= 55 (oder Höhe über dem Meer > 1800 m): welt_kalt;
#   dazwischen: welt_dorf, wenn h <= 7.5 m, f <= 220 m2 und nicht dicht; sonst welt.
# Aufruf: blender -b --factory-startup -P welt.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# Umgebung: WELT_ROH=1 (nichts backen, rohe Teile rendern), WELT_ROH=2 (nur bauen und zählen), WELT_NUR=a,b (Teile fürs rohe Bild),
#           WELT_REGELN=1 (nichts backen: nur die fünf JSON aus dem letzten Backlauf im Ausgabeordner neu schreiben), RAMPE_SCHNELL=1
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb

R = math.radians
a = argumente()
ROH, NUR_REGELN = os.environ.get('WELT_ROH'), bool(os.environ.get('WELT_REGELN'))
ATT = .7                                   # Brüstung des Flachdachs
NL = 30                                    # für diese Dachneigung sind die liegenden Dachteile gebaut
SINL, COSL = math.sin(R(NL)), math.cos(R(NL))
ZEICHEN = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'welt_zeichen.png')
NZ = 5                                     # Felder im Zeichenbogen: Kreuz, Tasse, Tasche, "24", "7"

K = Bausatz('welt', a[0], a[1])


# ---------- Bildzeichen für Schilder und Hausnummern: selbst gezeichnet, keine Schrift ----------
def zeichenbogen(pfad, n=128):
    """Ein Bild mit NZ Feldern nebeneinander, weiß auf schwarz; Zeile 0 ist unten"""
    y, x = np.mgrid[0:n, 0:n]
    x, y = (x + .5) / n, (y + .5) / n
    rect = lambda x0, y0, x1, y1: (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    ring = lambda cx, cy, r0, r1: (np.hypot(x - cx, y - cy) >= r0) & (np.hypot(x - cx, y - cy) <= r1)

    def ziffer(z, x0, y0, w, h, t=.07):
        """Ziffer aus sieben Strichen"""
        an = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abfgcd'}[z]
        s = {'a': (x0, y0 + h - t, x0 + w, y0 + h), 'g': (x0, y0 + h / 2 - t / 2, x0 + w, y0 + h / 2 + t / 2), 'd': (x0, y0, x0 + w, y0 + t),
             'f': (x0, y0 + h / 2, x0 + t, y0 + h), 'b': (x0 + w - t, y0 + h / 2, x0 + w, y0 + h), 'e': (x0, y0, x0 + t, y0 + h / 2), 'c': (x0 + w - t, y0, x0 + w, y0 + h / 2)}
        m = np.zeros((n, n), bool)
        for c in an:
            m |= rect(*s[c])
        return m
    felder = [
        rect(.39, .14, .61, .86) | rect(.14, .39, .86, .61),                                                                     # Kreuz
        rect(.22, .24, .64, .60) | (ring(.67, .42, .09, .16) & (x > .64)) | rect(.14, .13, .74, .18) | rect(.34, .68, .38, .86) | rect(.49, .68, .53, .86),   # Tasse
        rect(.20, .14, .80, .58) | (ring(.5, .58, .15, .21) & (y > .58)),                                                         # Tasche
        ziffer('2', .14, .2, .30, .6) | ziffer('4', .56, .2, .30, .6),
        ziffer('7', .34, .2, .32, .6),
    ]
    b = np.concatenate([np.repeat(f[:, :, None].astype(np.float32), 3, 2) for f in felder], 1)
    schreibe(pfad, b)


if not NUR_REGELN:
    zeichenbogen(ZEICHEN)
    BILD = bpy.data.images.load(ZEICHEN)
    BILD.colorspace_settings.name = 'Non-Color'

# ---------- Materialien ----------
DRECK = (.12, .10, .08)
K.foto('putzw', 'plastered_wall', 2.0, tint='wand', hell=.86, schmutz=.5, var=.07, streifen=.3, relief=.7, kante=.005, dreck=DRECK, dichte=.6)      # Putz in der Hausfarbe: Laibungen
K.foto('putzw_g', 'plastered_wall', 2.0, tint='wand', hell=.92, schmutz=.4, var=.07, streifen=.35, relief=.7, kante=.006, dreck=DRECK, dichte=.3)   # dasselbe für große Flächen (Loggienwände, Dachaufbau)
K.foto('weiss', 'plastered_wall', 2.0, hell=.76, farbe=(1., .985, .95), schmutz=.6, var=.06, streifen=.45, relief=.5, kante=.004, dreck=DRECK, dichte=.8)   # weiß gestrichene Putzbänder
K.foto('beton', 'Concrete034', 2.2, hoehe=1.1, hell=.44, farbe=(1., .99, .96), schmutz=.75, var=.12, streifen=.6, relief=.5, kante=.006, dreck=DRECK, dichte=.6)   # Fensterbänke, Stufen, Vordächer
K.foto('beton_g', 'Concrete034', 2.2, hoehe=1.1, hell=.44, farbe=(1., .99, .96), schmutz=.75, var=.12, streifen=.6, relief=.5, kante=.006, dreck=DRECK, dichte=.3)
K.foto('sockel', 'plastered_wall', 2.0, hell=.26, farbe=(1., .98, .95), schmutz=.85, var=.15, streifen=.5, moos=.4, relief=1., kante=.006, dichte=.6)
K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.40, farbe=(.98, .99, 1.), schmutz=.75, var=.16, streifen=.5, relief=1.4, kante=.003, dreck=(.2, .14, .09), dichte=.5)
K.foto('bruest', 'plastered_wall', 2.0, tint='akzent', hell=.80, schmutz=.6, var=.08, streifen=.5, relief=.6, kante=.006, dreck=DRECK, dichte=.36)     # Loggienbrüstung in der Akzentfarbe
K.lack('tuer', 'PaintedWood009C', 1.1, hell=.62, abrieb=.35, dichte=.65)
K.lack('lackr', 'PaintedWood009C', 1.1, hell=.70, schmutz=.5, abrieb=.3, dichte=.9)                    # gestrichene Fensterrahmen in der Akzentfarbe
K.lack('rollo', 'PaintedWood009C', 1.1, tint=None, hell=.60, lamellen=.045, schmutz=.45, abrieb=0., dichte=.7)
K.farbton('pvc', (.80, .80, .78), rau=.38, schmutz=.5, var=.04, dichte=.7)
K.farbton('alu', (.48, .49, .50), rau=.35, schmutz=.5, var=.08, dichte=.7)
K.farbton('zink', (.36, .38, .39), rau=.45, schmutz=.5, var=.16, dichte=.5)
K.farbton('gel', (.66, .66, .66), rau=.5, tint='akzent', schmutz=.45, var=.1, dichte=.7)               # gestrichene Geländer und Fenstergitter
K.farbton('stoff', (.80, .78, .72), rau=.9, tint='akzent', schmutz=.5, var=.14, dichte=.45)
K.farbton('plastik', (.72, .71, .68), rau=.5, schmutz=.65, var=.1, dichte=.55)                        # Klimagerät, Schüssel
K.farbton('fass', (.05, .05, .055), rau=.5, schmutz=.5, var=.2, dichte=.4)                             # schwarzer Wassertank
K.farbton('innen', (.10, .09, .08), rau=.9, schmutz=.3, var=.2, dichte=.25)
K.farbton('dunkel', (.02, .02, .022), rau=.8, schmutz=0, var=.05, dichte=.2)
for n_, f_ in (('tuch_w', (.72, .71, .67)), ('tuch_b', (.16, .25, .40)), ('tuch_r', (.45, .14, .12))):
    K.farbton(n_, f_, rau=.9, schmutz=.3, var=.2, dichte=.4)
K.glas('glas', vorhang=.45)
K.eisen('eisen', rost=.2)


def blech(name, farbe, tint, rippen=0., dichte=.6, rau=.45):
    """Gestrichenes Blech mit Schmutzfahnen; rippen: Abstand waagrechter Sicken in Metern (Garagentor)"""
    k = K._neu(name, tint, dichte)
    if NUR_REGELN:
        return
    c, hoehe = k.mix(0., farbe, farbe), None
    if rippen:
        fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, rippen)), .5)), .40, .5, 1, 0)
        c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, .62, 1)] * 3))
        hoehe = k.mal(fuge, .006)
    c, r, nrm = K._altern(k, c, rau, .65, .12, .5, 0, DRECK, .003, 0, None)
    if hoehe is not None:
        nrm = k.relief(hoehe, 1., 1., nrm)
    k.fertig(c, r, nrm)


blech('blech_a', (.72, .72, .72), 'akzent')                 # Schildband, Blechtür
blech('tor_a', (.72, .72, .72), 'akzent', rippen=.13, dichte=.5)   # Garagentor mit Sicken

if not NUR_REGELN:
    k = K._neu('solar', None, .45)             # Solarzellen: fast schwarz, feines helles Raster
    gx = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .157)), .5)), .465, .5, 0, 1)
    gy = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .157 * SINL)), .5)), .465, .5, 0, 1)
    k.fertig(k.mix(k.math('MAXIMUM', gx, gy), (.010, .016, .04), (.16, .18, .21)), .14, None, glas=.7)

    k = K._neu('ware', None, .4)               # Regale voller bunter Packungen im Halbdunkel eines Ladens
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, .12)), k.math('FLOOR', k.math('DIVIDE', k.y, .21)), 0.))
    brett = k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, .42)), .0, .09, 0, 1)
    k.fertig(k.farbmal(k.mix(.7, w.outputs['Color'], (.40, .36, .30)), k.vek(*[k.mal(brett, .55)] * 3)), .7, None)


def luefter(name, kreise, dichte=.6):
    """Blechgehäuse eines Klimageräts von vorn: helle Lamellen, dunkle runde Lüftergitter. kreise: [(x, y, Radius)] im Teil"""
    if NUR_REGELN:
        return K._neu(name, None, dichte)
    k = K._neu(name, None, dichte)
    lam = k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, .028)), 0, .5, .78, 1.)
    c = k.farbmal((.72, .71, .68), k.vek(lam, lam, lam))
    for cx, cy, r in kreise:
        dx, dy = k.math('SUBTRACT', k.x, cx), k.math('SUBTRACT', k.y, cy)
        d = k.math('SQRT', k.plus(k.mal(dx, dx), k.mal(dy, dy)))
        ringe = k.spanne(k.math('SINE', k.mal(d, 2 * math.pi / .03)), -.3, .5, .12, .55)
        nabe = k.spanne(d, r * .22, r * .18, 0, 1)
        innen = k.mix(nabe, k.farbmal((.10, .10, .11), k.vek(ringe, ringe, ringe)), (.5, .5, .5))
        c = k.mix(k.spanne(d, r, r * .95, 0, 1), c, innen)
    c, ra, nrm = K._altern(k, c, .5, .6, .08, .4, 0, DRECK, .003, 0, None)
    k.fertig(c, ra, nrm)


def zeichen(name, feld, x0, y0, w, h, grund, farbe, achse='x'):
    """Tafel mit einem Bildzeichen aus dem Zeichenbogen. x0, y0, w, h: Lage der Tafel auf dem Teil. achse 'z': Nasenschild quer zur Wand, von beiden Seiten gleich"""
    k = K._neu(name, None, 1.)
    if NUR_REGELN:
        return
    u = k.math('DIVIDE', k.math('SUBTRACT', k.x if achse == 'x' else k.z, x0), w)
    v = k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h)
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    t.image = BILD
    k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.plus(k.math('MINIMUM', k.math('MAXIMUM', u, .01), .99), feld), NZ), v, 0.))
    c = k.mix(k.grau(t.outputs[0]), grund, farbe)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .8, 1.06)] * 3))   # von der Sonne ausgeblichen und fleckig
    c, r, nrm = K._altern(k, c, .5, .55, .06, .4, 0, DRECK, .003, 0, None)
    k.fertig(c, r, nrm)


# ---------- Bauhilfen ----------
def bank(b, w, t, y=0., aus=.045, dick=.05, ueber=.05, mat='beton'):
    """Fensterbank: außen mit Tropfnase, innen geneigt bis an den Rahmen"""
    b.profil([(0, y - dick), (aus - .012, y - dick), (aus, y - dick + .015), (aus, y - .004), (0, y + .006)], -w / 2 - ueber, w / 2 + ueber, mat, enden=True)
    b.viereck((-w / 2, y + .006, 0), (w / 2, y + .006, 0), (w / 2, y + .03, -t), (-w / 2, y + .03, -t), mat)


def beidseitig(b, q, mat):
    b.flaeche(q, mat)
    b.flaeche(q[::-1], mat)


def staebe(b, p0, p1, y0, y1, n, mat, d=.013):
    """n senkrechte Flachstäbe zwischen zwei Punkten (x, z), von beiden Seiten zu sehen"""
    (xa, za), (xb, zb) = p0, p1
    l = math.hypot(xb - xa, zb - za)
    ex, ez = (xb - xa) / l * d, (zb - za) / l * d
    for i in range(1, n + 1):
        x, z = xa + (xb - xa) * i / (n + 1), za + (zb - za) * i / (n + 1)
        beidseitig(b, [(x - ex, y0, z - ez), (x + ex, y0, z + ez), (x + ex, y1, z + ez), (x - ex, y1, z - ez)], mat)


def gitter(b, w, h, z, mat, n=None):
    """Fenstergitter: senkrechte Stäbe zwischen zwei Flacheisen, sitzt in der Laibung"""
    n = n or max(3, round(w / .14) - 1)
    for y in (.10, h - .10):
        b.quader(-w / 2, y - .014, z - .008, w / 2, y + .014, z + .008, mat, ohne='lr')
    staebe(b, (-w / 2, z), (w / 2, z), .02, h - .02, n, mat, d=.009)


def stange(b, p, q, d, mat, n=3):
    """Dünner Stab zwischen zwei beliebigen Punkten"""
    p, q = np.array(p, float), np.array(q, float)
    ax = (q - p) / np.linalg.norm(q - p)
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    o, w, l = b._insel(), d * math.sin(math.pi / n), float(np.linalg.norm(q - p))
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, l), (o + i * w, l)])


def schale(b, c, d, r, t, mat, n=8):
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
    b.quader(kopf[0] - .03, kopf[1] - .03, kopf[2] - .03, kopf[0] + .03, kopf[1] + .03, kopf[2] + .03, 'plastik')
    return sp


def walze(b, x0, x1, cy, cz, r, mat, n=8):
    """Liegender Zylinder entlang x"""
    ring = [(cy + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    o, w = b._insel(), 2 * r * math.sin(math.pi / n)
    for i in range(n):
        (ya, za), (yb, zb) = ring[i], ring[(i + 1) % n]
        b.viereck((x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za), mat, [(o, i * w), (o, (i + 1) * w), (o + x1 - x0, (i + 1) * w), (o + x1 - x0, i * w)])
    b.flaeche([(x1, y, z) for y, z in ring], mat)
    b.flaeche([(x0, y, z) for y, z in ring][::-1], mat)


def schraeg(u, v, h=0.):
    """Punkt auf der Dachfläche: u an der Traufe entlang, v die Schräge hinauf, h senkrecht über der Fläche"""
    return (u, v * SINL + h * COSL, -v * COSL + h * SINL)


def platte(b, u0, v0, u1, v1, h, mat):
    b.viereck(schraeg(u0, v0, h), schraeg(u1, v0, h), schraeg(u1, v1, h), schraeg(u0, v1, h), mat)


def kranz(b, u0, v0, u1, v1, h0, h1, mat):
    """Die vier Seiten eines flachen Kastens auf der Dachfläche"""
    b.viereck(schraeg(u0, v0, h0), schraeg(u1, v0, h0), schraeg(u1, v0, h1), schraeg(u0, v0, h1), mat)
    b.viereck(schraeg(u1, v1, h0), schraeg(u0, v1, h0), schraeg(u0, v1, h1), schraeg(u1, v1, h1), mat)
    b.viereck(schraeg(u1, v0, h0), schraeg(u1, v1, h0), schraeg(u1, v1, h1), schraeg(u1, v0, h1), mat)
    b.viereck(schraeg(u0, v1, h0), schraeg(u0, v0, h0), schraeg(u0, v0, h1), schraeg(u0, v1, h1), mat)


def spiegle(b):
    """Spiegelt ein fertiges Teil an der Mitte (x -> -x)"""
    b.v = [(-x, y, z) for x, y, z in b.v]
    b.f = [(idx[::-1], mi, uv[::-1] if uv else None) for idx, mi, uv in b.f]
    if b.meta.get('loch'):
        L = [(-x, y) for x, y in b.meta['loch']][::-1]
        i = min(range(len(L)), key=lambda i: (L[i][1], L[i][0]))
        b.meta['loch'] = L[i:] + L[:i]


T = .16                                    # Laibungstiefe: so weit sitzt das Fenster hinter der Wandfläche

# ---------- Familie Alu: breites Schiebefenster aus Aluminium, Betonbank, ohne Rahmung ----------
WA, HA = 1.5, 1.25
LA = bogen('gerade', -WA / 2, WA / 2, 0, HA)


def alufenster(name, gewicht, rollo=0., gitt=False, dach=False, **meta):
    b = K.teil(name, 'og', loch=LA, sitz=.95, gewicht=gewicht, familie='alu', **meta)
    b.laibung(LA, T, 'putzw')
    bank(b, WA, T)
    b.fenster(LA, T, 'alu', 'glas', nx=2, ny=1, rb=.05, rt=.05)
    b.quader(-.03, .05, -T - .03, .075, HA - .05, -T + .02, 'alu', ohne='hou')         # der vordere Schiebeflügel steht vor dem hinteren
    if rollo:                                                                          # Außenrollo, ein Stück herabgelassen
        yu = HA * (1 - rollo)
        b.viereck((-WA / 2, yu, -T + .035), (WA / 2, yu, -T + .035), (WA / 2, HA, -T + .035), (-WA / 2, HA, -T + .035), 'rollo')
        b.quader(-WA / 2, yu - .03, -T + .02, WA / 2, yu, -T + .045, 'pvc', ohne='hlro')
    if gitt:
        gitter(b, WA, HA, -.035, 'gel')
    if dach:                                                                           # Sonnenblende: dünne Betonplatte über dem Fenster
        b.profil([(0, HA + .10), (.48, HA + .12), (.48, HA + .19), (0, HA + .22)], -WA / 2 - .22, WA / 2 + .22, 'beton', enden=True)
    return b


alufenster('og_alu', 4)
alufenster('og_alu_rollo', 2, rollo=.55)
alufenster('og_alu_gitter', 1.5, gitt=True)
alufenster('og_alu_dach', 1.2, dach=True)

# ---------- Familie PVC: zweiflügliges Kunststofffenster mit Rollladenkasten, weißes Putzband ringsum, Blechbank ----------
WP, HP = 1.2, 1.38
LP = bogen('gerade', -WP / 2, WP / 2, 0, HP)
FAS = [(.085, 0), (.085, .01), (0, .01), (0, -T)]
for name, gewicht, anteil in (('og_pvc', 4, 0.), ('og_pvc_halb', 2, .45), ('og_pvc_zu', 1, 1.)):
    b = K.teil(name, 'og', loch=LP, sitz=.9, gewicht=gewicht, familie='pvc')
    b.zug(FAS, LP, 'weiss')
    bank(b, WP, T, aus=.04, dick=.03, ueber=.085, mat='alu')
    if anteil < 1:
        b.fenster(LP, T, 'pvc', 'glas', nx=2, ny=1, rb=.08)
    kh = .17                                                                           # Rollladenkasten oben in der Laibung, Führungsschienen, Panzer
    b.quader(-WP / 2, HP - kh, -T, WP / 2, HP, -.03, 'pvc', ohne='hlro')
    for x0, x1, o in ((-WP / 2, -WP / 2 + .04, 'houl'), (WP / 2 - .04, WP / 2, 'hour')):
        b.quader(x0, .02, -T, x1, HP - kh, -T + .045, 'pvc', ohne=o)
    if anteil > 0:
        yu, z = (HP - kh) * (1 - anteil) + .02, -T + .03
        b.viereck((-WP / 2 + .04, yu, z), (WP / 2 - .04, yu, z), (WP / 2 - .04, HP - kh, z), (-WP / 2 + .04, HP - kh, z), 'rollo')
        b.quader(-WP / 2 + .04, yu - .03, z - .012, WP / 2 - .04, yu, z + .008, 'pvc', ohne='hlro')

# ---------- Familie Klein: kleineres Fenster mit gestrichenem Rahmen, wie an älteren und einfachen Häusern ----------
WK, HK = .92, 1.2
LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
for name, gewicht, gitt in (('og_klein', 4, False), ('og_klein_gitter', 1.5, True)):
    b = K.teil(name, 'og', loch=LK, sitz=1.0, gewicht=gewicht, familie='klein')
    b.laibung(LK, T, 'putzw')
    bank(b, WK, T, aus=.06, dick=.06, ueber=.07)
    b.fenster(LK, T, 'lackr', 'glas', nx=2, ny=2, rb=.06, sb=.028)
    if gitt:
        gitter(b, WK, HK, -.035, 'gel')

# ---------- Balkonachse: Fenstertür, auskragende Betonplatte, Stabgeländer ----------
WT, HT = .95, 2.15
LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
b = K.teil('og_balkon', 'og', loch=LT, sitz=.06, gewicht=1, balkon=1)
b.laibung(LT, T, 'putzw')
b.fenster(LT, T, 'alu', 'glas', nx=1, ny=1, rb=.07)
b.quader(-WT / 2 + .07, .82, -T - .03, WT / 2 - .07, .88, -T + .01, 'alu', ohne='hlr')
BX, BZ, BO = 1.02, .92, -.04               # halbe Breite, Tiefe, Oberkante der Platte
b.profil([(0, BO - .14), (BZ - .02, BO - .14), (BZ, BO - .12), (BZ, BO - .012), (BZ - .012, BO), (0, BO)], -BX, BX, 'beton', enden=True)
GH, GZ = BO + 1.0, BZ - .04                # Handlauf, Ebene der vorderen Stäbe
b.quader(-BX + .02, GH - .04, GZ - .022, BX - .02, GH, GZ + .022, 'gel')
b.quader(-BX + .02, BO + .08, GZ - .012, BX - .02, BO + .105, GZ + .012, 'gel', ohne='lr')
for s in (-1, 1):
    x = s * (BX - .04)
    b.quader(x - .022, GH - .04, .0, x + .022, GH, GZ - .022, 'gel', ohne='hv')
    b.quader(x - .012, BO + .08, .0, x + .012, BO + .105, GZ - .012, 'gel', ohne='hv')
    b.quader(x - .018, BO, GZ - .018, x + .018, GH - .04, GZ + .018, 'gel', ohne='ou')
    staebe(b, (x, 0), (x, GZ), BO + .105, GH - .04, 6, 'gel')
staebe(b, (-BX + .04, GZ), (BX - .04, GZ), BO + .105, GH - .04, 13, 'gel')

# ---------- Familie Loggia (Wohnblock): jedes Teil füllt ein Feld. Deckenplatte, Trennwände an beiden Rändern, Brüstung in der Akzentfarbe, dahinter Tür und Fenster ----------
LB, LH, LZ, SD = 3.0, 2.95, 1.05, .16      # Feldbreite, Geschosshöhe, Tiefe, Dicke der Platte
klima_l = (.78, SD + .31, .23)
luefter('klima_l', [klima_l])
XD0, XD1, XF1, YD, YF, YO = -1.10, -.25, 1.05, SD + .03, SD + .92, SD + 2.12
LL = [(XD0, YD), (XD1, YD), (XD1, YF), (XF1, YF), (XF1, YO), (XD0, YO)]


def loggia(name, gewicht, art, gespiegelt=False, **meta):
    offen = art != 'glas'
    b = K.teil(name, 'og', rahmen=1, breite=LB, gewicht=gewicht, familie='loggia', **({'loch': LL} if offen else {}), **meta)
    b.profil([(0, 0), (LZ, 0), (LZ, SD), (0, SD)], -LB / 2, LB / 2, 'beton_g')
    for s in (-1, 1):                      # halbe Trennwand je Rand: mit dem Nachbarfeld zusammen 12 cm
        xa, xb = (LB / 2 - .06, LB / 2) if s > 0 else (-LB / 2, -LB / 2 + .06)
        b.quader(xa, SD, 0, xb, LH, LZ - .03, 'putzw_g', ohne='hou')
    b.quader(-LB / 2 + .06, SD, LZ - .11, LB / 2 - .06, SD + 1.02, LZ - .02, 'bruest', ohne='lru')
    if offen:
        b.laibung(LL, T, 'putzw')
        b.scheibe(LL, -T - .03, 'glas')
        b.zug([(0, -T), (-.05, -T), (-.05, -T - .03)], LL, 'alu')
        b.quader(XD1 - .035, YF, -T - .03, XD1 + .035, YO, -T + .006, 'alu', ohne='hou')
        b.quader(XD0 + .05, YD + .9, -T - .03, XD1 - .035, YD + .96, -T + .004, 'alu', ohne='hlr')
        b.profil([(0, YF - .04), (.04, YF - .04), (.04, YF - .004), (0, YF + .006)], XD1, XF1 + .04, 'beton', enden=True)
    else:                                  # verglaste Loggia: Aluraster über der Brüstung, oben ein Blechband
        y0, y1, z = SD + 1.02, LH - .28, LZ - .065
        b.scheibe([(-LB / 2 + .06, y0), (LB / 2 - .06, y0), (LB / 2 - .06, y1), (-LB / 2 + .06, y1)], z - .02, 'glas')
        for x in (-LB / 2 + .085, -.72, .0, .72, LB / 2 - .085):
            b.quader(x - .025, y0, z - .02, x + .025, y1, z + .02, 'alu', ohne='hou')
        for y in (y0 + .025, y1 - .025):
            b.quader(-LB / 2 + .06, y - .025, z - .02, LB / 2 - .06, y + .025, z + .02, 'alu', ohne='hlr')
        b.quader(-LB / 2 + .06, y1, LZ - .11, LB / 2 - .06, LH, LZ - .02, 'bruest', ohne='lro')
    if art == 'voll':                      # bewohnt: Klimagerät auf dem Boden, Wäscheständer mit drei Stücken
        cx, cy, cz = klima_l
        b.quader(cx - .40, SD, cz - .30, cx + .40, SD + .58, cz, 'plastik', ohne='uv')
        b.viereck((cx - .40, SD, cz), (cx + .40, SD, cz), (cx + .40, SD + .58, cz), (cx - .40, SD + .58, cz), 'klima_l')
        ys, zs = SD + 1.55, LZ - .28
        stange(b, (-LB / 2 + .06, ys, zs), (.15, ys, zs), .012, 'eisen')
        for x0, x1, y0, m in ((-1.30, -.92, .62, 'tuch_w'), (-.84, -.50, .78, 'tuch_b'), (-.40, .02, .55, 'tuch_r')):
            beidseitig(b, [(x0, ys - y0, zs), (x1, ys - y0 + .04, zs), (x1, ys, zs), (x0, ys, zs)], m)
    if gespiegelt:
        spiegle(b)
    return b


loggia('og_log_a', 4, 'offen', ab=4)
loggia('og_log_b', 2.5, 'offen', gespiegelt=True, ab=4)
loggia('og_log_voll', 2.5, 'voll', ab=4)
loggia('og_log_glas', 1.5, 'glas', ab=4)

# ---------- Erdgeschoss ----------
zeichen('nr_a', 4, .64, 1.50, .19, .19, (.70, .70, .66), (.03, .05, .12))
zeichen('nr_b', 3, .98, 1.50, .24, .24, (.05, .09, .22), (.74, .74, .70))
zeichen('z_kreuz', 0, -.24, 2.57, .48, .48, (.74, .74, .70), (.03, .30, .12))
zeichen('z_tasse', 1, -1.12, 2.57, .48, .48, (.74, .74, .70), (.30, .10, .05))
zeichen('z_tasche', 2, .16, .14, .50, .50, (.74, .74, .70), (.06, .12, .32), achse='z')

WD, HD = 1.0, 2.1                          # Haustür aus Blech oder Holz mit Lichtfeld, Betonstufe, kleines Betonvordach, Hausnummer
LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.15, gewicht=2, boden=1, bis=4)
b.laibung(LD, .18, 'putzw', unten=False)
b.zug([(0, -.12), (-.055, -.12), (-.055, -.16)], LD[1:] + LD[:1], 'lackr', zu=False)
b.scheibe(LD, -.16, 'tuer')
b.quader(-WD / 2 + .13, .18, -.16, WD / 2 - .13, .90, -.148, 'tuer', ohne='h')
b.quader(-WD / 2 + .13, 1.02, -.16, WD / 2 - .13, 1.50, -.148, 'tuer', ohne='h')
b.quader(-WD / 2 + .13, 1.62, -.16, WD / 2 - .13, HD - .14, -.154, 'glas', ohne='hlrou')
b.quader(WD / 2 - .12, .96, -.16, WD / 2 - .095, 1.10, -.10, 'eisen', ohne='h')
b.viereck((-WD / 2, .003, 0), (WD / 2, .003, 0), (WD / 2, .003, -.16), (-WD / 2, .003, -.16), 'beton')
b.quader(-WD / 2 - .26, -.15, 0, WD / 2 + .26, 0, .32, 'beton', ohne='hu')
b.profil([(0, HD + .20), (.72, HD + .22), (.72, HD + .30), (0, HD + .33)], -WD / 2 - .32, WD / 2 + .32, 'beton', enden=True)
b.viereck((.64, 1.50, .008), (.83, 1.50, .008), (.83, 1.69, .008), (.64, 1.69, .008), 'nr_a')

WE, HE = 1.5, 2.2                          # Eingang eines Mehrfamilienhauses: zweiflüglige Aluglastür, Vordach, Klingeltafel, Hausnummer
LE = bogen('gerade', -WE / 2, WE / 2, 0, HE)
b = K.teil('eg_tuer_glas', 'eg', art='tuer', loch=LE, sitz=.12, gewicht=1.5, boden=1, ab=3)
b.laibung(LE, .20, 'putzw', unten=False)
b.scheibe(LE, -.18, 'glas')
b.zug([(0, -.14), (-.06, -.14), (-.06, -.18)], LE[1:] + LE[:1], 'alu', zu=False)
b.quader(-.04, 0, -.18, .04, HE, -.135, 'alu', ohne='hou')
for x0, x1 in ((-WE / 2 + .06, -.04), (.04, WE / 2 - .06)):
    b.quader(x0, .0, -.18, x1, .12, -.14, 'alu', ohne='hlr')
    b.quader(x0, 1.0, -.18, x1, 1.07, -.14, 'alu', ohne='hlr')
for x in (-.11, .11):
    b.quader(x - .012, .85, -.14, x + .012, 1.25, -.09, 'eisen', ohne='h')
b.viereck((-WE / 2, .003, 0), (WE / 2, .003, 0), (WE / 2, .003, -.18), (-WE / 2, .003, -.18), 'beton')
b.quader(-WE / 2 - .3, -.12, 0, WE / 2 + .3, 0, .36, 'beton', ohne='hu')
b.profil([(0, HE + .16), (1.05, HE + .19), (1.05, HE + .28), (0, HE + .32)], -WE / 2 - .45, WE / 2 + .45, 'beton_g', enden=True)
b.quader(.82, 1.10, 0, .93, 1.42, .02, 'alu', ohne='h')                              # Klingeltafel
b.viereck((.98, 1.50, .008), (1.22, 1.50, .008), (1.22, 1.74, .008), (.98, 1.74, .008), 'nr_b')

WG, HG = 1.1, 1.15                         # Fenster im Erdgeschoss: hoch gesetzt und vergittert
LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
b = K.teil('eg_fenster', 'eg', art='fenster', loch=LG, sitz=1.15, gewicht=5)
b.laibung(LG, T, 'putzw')
bank(b, WG, T)
b.fenster(LG, T, 'alu', 'glas', nx=2, ny=1, rb=.05)
gitter(b, WG, HG, -.035, 'gel')

WS, HS = 2.5, 2.45                         # Läden: Rolltor zu, verglaste Front, offene Front mit Markise
LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
YS0, YS1 = HS + .07, HS + .57               # Schildband über der Öffnung


def ladenteil(name, gewicht):
    b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.04, gewicht=gewicht, boden=1, breit=1, vorn=1)
    b.laibung(LS, .16, 'putzw', unten=False)
    return b


def schildband(b, tafel, x0):
    b.quader(-WS / 2 - .06, YS0, 0, WS / 2 + .06, YS1, .06, 'blech_a', ohne='h')
    b.viereck((-WS / 2 - .06, YS0 + .03, .063), (WS / 2 + .06, YS0 + .03, .063), (WS / 2 + .06, YS0 + .075, .063), (-WS / 2 - .06, YS0 + .075, .063), 'pvc')   # heller Farbstreifen
    b.viereck((x0, YS0 + .01, .066), (x0 + .48, YS0 + .01, .066), (x0 + .48, YS1 - .01, .066), (x0, YS1 - .01, .066), tafel)


def kasten(b, zu):
    """Rollkasten oben in der Öffnung, Führungsschienen, Panzer bis `zu` herabgelassen (1 = ganz)"""
    b.quader(-WS / 2, HS - .30, -.16, WS / 2, HS, -.03, 'alu', ohne='hlro')
    for x0, x1, o in ((-WS / 2, -WS / 2 + .05, 'houl'), (WS / 2 - .05, WS / 2, 'hour')):
        b.quader(x0, 0, -.13, x1, HS - .30, -.07, 'alu', ohne=o)
    yu = (HS - .30) * (1 - zu)
    b.viereck((-WS / 2 + .05, yu, -.10), (WS / 2 - .05, yu, -.10), (WS / 2 - .05, HS - .30, -.10), (-WS / 2 + .05, HS - .30, -.10), 'rolltor')
    b.quader(-WS / 2 + .05, yu, -.115, WS / 2 - .05, yu + .06, -.085, 'alu', ohne='hlr')


b = ladenteil('eg_laden_zu', 1.2)          # Rolltor zu, Vorhängeschloss, Schild mit Kreuz
kasten(b, 1.)
b.quader(-.04, .07, -.085, .04, .16, -.06, 'eisen', ohne='h')
schildband(b, 'z_kreuz', -.24)

b = ladenteil('eg_laden', 1.2)             # verglaste Front: Brüstung, Schaufenster, Glastür rechts
YB, XT, YG = .42, .30, 2.12                # Brüstungshöhe, linke Türkante, Oberkante Glas
b.quader(-WS / 2, 0, -.16, XT, YB, -.09, 'beton', ohne='hlru')
b.scheibe([(-WS / 2, YB), (XT, YB), (XT, YG), (-WS / 2, YG)], -.13, 'glas')
b.scheibe([(XT, 0), (WS / 2, 0), (WS / 2, YG), (XT, YG)], -.13, 'glas')
for x0, x1 in ((-WS / 2, -WS / 2 + .05), (XT - .03, XT + .03), (WS / 2 - .05, WS / 2), (-.50, -.46)):
    b.quader(x0, 0 if x0 >= XT - .03 else YB, -.13, x1, YG, -.09, 'alu', ohne='hou')
b.quader(-WS / 2 + .05, YB, -.13, XT - .03, YB + .045, -.09, 'alu', ohne='hlr')
b.quader(XT + .03, 0, -.13, WS / 2 - .05, .10, -.095, 'alu', ohne='hlr')
b.quader(-WS / 2, YG, -.16, WS / 2, HS, -.05, 'alu', ohne='hlro')                    # Rollkasten über dem Glas
b.quader(XT + .08, .95, -.13, XT + .105, 1.3, -.07, 'eisen', ohne='h')
b.viereck((XT, .003, 0), (WS / 2, .003, 0), (WS / 2, .003, -.13), (XT, .003, -.13), 'beton')
b.quader(XT - .1, -.10, 0, WS / 2 + .1, 0, .30, 'beton', ohne='hu')
schildband(b, 'z_tasse', -1.12)

b = ladenteil('eg_laden_auf', 1.)          # offener Laden: Tor hochgerollt, Regale im Halbdunkel, Theke, Markise in der Akzentfarbe
kasten(b, .12)
TI = 1.15
b.viereck((-WS / 2, 0, -TI), (WS / 2, 0, -TI), (WS / 2, HS - .3, -TI), (-WS / 2, HS - .3, -TI), 'ware')
b.viereck((-WS / 2, 0, -.16), (-WS / 2, 0, -TI), (-WS / 2, HS - .3, -TI), (-WS / 2, HS - .3, -.16), 'ware')
b.viereck((WS / 2, 0, -TI), (WS / 2, 0, -.16), (WS / 2, HS - .3, -.16), (WS / 2, HS - .3, -TI), 'innen')
b.viereck((-WS / 2, HS - .3, -TI), (WS / 2, HS - .3, -TI), (WS / 2, HS - .3, -.16), (-WS / 2, HS - .3, -.16), 'innen')
b.viereck((-WS / 2, .003, 0), (WS / 2, .003, 0), (WS / 2, .003, -TI), (-WS / 2, .003, -TI), 'beton_g')
b.quader(-WS / 2 + .1, 0, -.85, .25, .92, -.35, 'innen', ohne='hu')                  # Theke
b.quader(-WS / 2 + .06, .92, -.9, .3, .96, -.3, 'beton', ohne='hu')
MX, MZ, MY0, MY1 = WS / 2 + .12, 1.15, HS + .42, HS - .12
beidseitig(b, [(-MX, MY1, MZ), (MX, MY1, MZ), (MX, MY0, .03), (-MX, MY0, .03)], 'stoff')
beidseitig(b, [(-MX, MY1 - .17, MZ), (MX, MY1 - .17, MZ), (MX, MY1, MZ), (-MX, MY1, MZ)], 'stoff')
for x in (-MX + .02, MX - .02):
    stange(b, (x, MY1 - .02, MZ), (x, MY1 - .45, .02), .022, 'alu')

WR, HR = 2.4, 2.1                          # Garage: Sektionaltor aus Blech in der Akzentfarbe
LR = bogen('gerade', -WR / 2, WR / 2, 0, HR)
b = K.teil('eg_garage', 'eg', art='tor', loch=LR, sitz=.03, gewicht=.5, boden=1, breit=1, vorn=1, bis=3)
b.laibung(LR, .14, 'putzw', unten=False)
b.scheibe(LR, -.14, 'dunkel')
for i in range(4):
    y0, y1 = .012 + i * HR / 4, (i + 1) * HR / 4 - .012
    b.quader(-WR / 2 + .02, y0, -.14, WR / 2 - .02, y1, -.118, 'tor_a', ohne='h')
b.quader(-.09, .80, -.118, .09, .83, -.085, 'eisen', ohne='h')

# ---------- Bänder ----------
b = K.teil('sims', 'sims', breite=2.0)                   # Deckenrand aus Beton: passt unter die Brüstung des Flachdachs wie unter die Traufe
b.profil([(0, -.15), (.05, -.15), (.07, -.13), (.07, -.015), (.055, 0), (0, 0)], 0, 2.0, 'beton')
b = K.teil('sockel', 'sockel', breite=2.0, boden=1)      # dunkel gestrichener Putzsockel
b.profil([(0, 0), (.03, 0), (.03, .42), (.015, .45), (0, .45)], 0, 2.0, 'sockel')
b = K.teil('band', 'band', breite=2.0)                   # gestrichener Deckenrand zwischen den Geschossen
b.profil([(0, -.10), (.02, -.10), (.03, -.09), (.03, .05), (.02, .06), (0, .06)], 0, 2.0, 'weiss')
b = K.teil('lauf_vordach', 'lauf', breite=2.0, ebene=[1], vorn=1, anteil=.25)   # durchlaufendes Betonvordach über den Läden
b.profil([(0, -.14), (.85, -.11), (.85, -.02), (0, .02)], 0, 2.0, 'beton_g', enden=True)

# ---------- Dach ----------
b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg')         # verputzter Kamin mit Betonplatte
b.quader(-.22, -.8, -.22, .22, 1.15, .22, 'putzw_g', ohne='uo')
b.quader(-.28, 1.15, -.28, .28, 1.23, .28, 'beton')
b.quader(-.12, 1.23, -.12, .12, 1.36, .12, 'zink', ohne='u')

b = K.teil('dach_fenster', 'dach', art='liegend', gewicht=1, neigung=NL, nur='schraeg')   # Dachflächenfenster
platte(b, -.33, -.52, .33, .52, .045, 'glas')
for u0, v0, u1, v1 in ((-.39, -.59, .39, -.52), (-.39, .52, .39, .59), (-.39, -.52, -.33, .52), (.33, -.52, .39, .52)):
    platte(b, u0, v0, u1, v1, .07, 'zink')
kranz(b, -.39, -.59, .39, .59, -.03, .07, 'zink')

b = K.teil('dach_solar', 'dach', art='liegend', gewicht=.8, neigung=NL, nur='schraeg')    # drei Solarmodule nebeneinander
for i in range(3):
    platte(b, -1.55 + i * 1.04, -.83, -1.55 + i * 1.04 + 1.02, .83, .10, 'solar')
kranz(b, -1.55, -.83, 1.55, .83, .02, .10, 'alu')

b = K.teil('dach_schuessel', 'dach', gewicht=1)                                 # Schüssel auf einem Mast
stange(b, (0, -.6, 0), (0, 1.25, 0), .05, 'zink', n=4)
schale(b, (.0, 1.15, .14), (.45, .42, .8), .40, .08, 'plastik')

b = K.teil('dach_tank', 'dach', gewicht=1, nur='flach')                         # Wassertank: schwarzes Fass auf gemauertem Sockel
b.quader(-.6, 0, -.6, .6, .55, .6, 'putzw_g', ohne='u')
b.dreh([(.52, .55), (.52, 1.75), (.46, 1.86), (.16, 1.92), (.16, 1.97), (.0, 1.97)], 0, 0, 8, 'fass')
stange(b, (.5, .62, 0), (.5, .0, .62), .04, 'zink', n=4)

b = K.teil('dach_therme', 'dach', gewicht=1, nur='flach')                       # Sonnenkollektor mit liegendem Speicher darüber
KW, KL, KN = 1.0, 1.9, R(38)
p = lambda x, v, h=0.: (x, .25 + v * math.sin(KN) + h * math.cos(KN), .75 - v * math.cos(KN) + h * math.sin(KN))
b.viereck(p(-KW, 0, .04), p(KW, 0, .04), p(KW, KL, .04), p(-KW, KL, .04), 'solar')
b.viereck(p(KW, 0), p(-KW, 0), p(-KW, KL), p(KW, KL), 'zink')
for q in ((p(-KW, 0), p(KW, 0), p(KW, 0, .04), p(-KW, 0, .04)), (p(KW, 0), p(KW, KL), p(KW, KL, .04), p(KW, 0, .04)), (p(-KW, KL), p(-KW, 0), p(-KW, 0, .04), p(-KW, KL, .04))):
    b.flaeche(list(q), 'alu')
yo, zo = p(0, KL)[1], p(0, KL)[2]
walze(b, -KW - .08, KW + .08, yo + .16, zo - .10, .24, 'plastik')
for x in (-KW + .12, KW - .12):
    stange(b, (x, 0, zo - .10), (x, yo - .05, zo - .10), .035, 'zink', n=4)
    stange(b, (x, 0, .72), (x, .26, .72), .035, 'zink', n=4)

b = K.teil('dach_haus', 'dach', gewicht=1.5, nur='flach')                       # Treppenhaus aufs Dach: verputzter Kasten mit Blechtür und Betondeckel
b.quader(-1.1, 0, -1.0, 1.1, 2.2, 1.0, 'putzw_g', ohne='uo')
b.quader(-1.22, 2.2, -1.12, 1.22, 2.32, 1.12, 'beton_g')
b.quader(-.42, .12, 1.0, .42, 2.0, 1.015, 'blech_a', ohne='h')
b.quader(-.48, 0, 1.0, .48, .12, 1.22, 'beton_g', ohne='hu')

klima_d = [(-.52, .50, .30), (.52, .50, .30)]
luefter('klima_d', klima_d, dichte=.45)
b = K.teil('dach_klima', 'dach', gewicht=1.5, nur='flach')                      # zwei Außengeräte auf einem Betonstreifen
b.quader(-1.05, 0, -.26, 1.05, .14, .26, 'beton_g', ohne='u')
for cx, cy, r in klima_d:
    b.quader(cx - .46, .16, -.20, cx + .46, .86, .20, 'plastik', ohne='uv')
    b.viereck((cx - .46, .16, .20), (cx + .46, .16, .20), (cx + .46, .86, .20), (cx - .46, .86, .20), 'klima_d')

# ---------- Anbauten ----------
klima_a = [(-.10, .28, .21)]
luefter('klima_a', klima_a)
b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.66, anteil=.14, geschosse='og', fern=1)   # Klimagerät auf zwei Winkeln unter dem Fenster
b.quader(-.40, .02, .07, .40, .56, .36, 'plastik', ohne='uv')
b.viereck((-.40, .02, .36), (.40, .02, .36), (.40, .56, .36), (-.40, .56, .36), 'klima_a')
for x in (-.30, .30):
    b.quader(x - .015, -.015, 0, x + .015, .02, .38, 'eisen', ohne='h')
    beidseitig(b, [(x, -.015, 0), (x, -.015, .30), (x, -.26, 0)], 'eisen')
stange(b, (.46, .30, .10), (.46, .62, .0), .03, 'plastik')

b = K.teil('anbau_schuessel', 'anbau', platz='grenze', hoehe=1.7, anteil=.05, geschosse='og')        # Schüssel am Wandarm
b.quader(-.02, -.10, 0, .02, -.06, .32, 'zink', ohne='h')
b.quader(-.02, -.10, .28, .02, .08, .32, 'zink', ohne='uo')
schale(b, (.0, .10, .42), (.42, .40, .8), .33, .07, 'plastik')

b = K.teil('anbau_fallrohr', 'anbau', platz='rand', dehnen=1, anteil=.5)                              # Regenfallrohr mit Schellen; wird auf die Wandhöhe gedehnt
b.dreh([(.05, 0), (.05, 3.0)], 0, .075, 6, 'zink')
for y in (.6, 1.6, 2.6):
    b.quader(-.06, y, 0, .06, y + .014, .13, 'zink', ohne='h')

b = K.teil('anbau_schild', 'anbau', platz='grenze', hoehe=2.35, anteil=.06, geschosse='eg')           # Nasenschild mit Bildzeichen, von beiden Seiten gleich
b.quader(-.025, .10, .12, .025, .68, .70, 'blech_a', ohne='lr')
b.flaeche([(.027, .14, .66), (.027, .14, .16), (.027, .64, .16), (.027, .64, .66)], 'z_tasche')
b.flaeche([(-.027, .14, .16), (-.027, .14, .66), (-.027, .64, .66), (-.027, .64, .16)], 'z_tasche')
for y in (.22, .56):
    b.quader(-.012, y, 0, .012, y + .024, .12, 'eisen', ohne='hv')


# ---------- Kachelbare Flächen: eigene Dateien (welt_k_<Schlüssel>), damit kein anderer Bausatz sie überschreibt ----------
def kachel(schluessel, tex, breite, n=1024, nn=512, hell=None, grau=0., farbe=None, orm=False, doppelt=False):
    """grau: Anteil, um den das Foto entfärbt wird; doppelt: ein Foto im Format 2:1 zweimal übereinander zum Quadrat; nn: Größe von Relief und Glanz"""
    def hole(karte, daten, m):
        p = K._tex(tex, karte)
        if not p:
            return None
        if not doppelt:
            return lade(p, m, daten)[:, :, :3]
        x = lade(p, None, daten)[:, :, :3]
        x = np.concatenate([x, np.roll(x, x.shape[1] // 2, 1)], 0)
        while x.shape[0] > m:
            x = halb(x)
        return x
    lin = von_srgb(hole('color', False, n))
    if grau:
        g = lin @ np.array([.2126, .7152, .0722], np.float32)
        lin = lin * (1 - grau) + g[:, :, None] * grau
    if hell:
        lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
    if farbe:
        lin = lin * np.array(farbe, np.float32)
    c = nach_srgb(lin)
    d = 'welt_k_' + schluessel
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    nm = hole('normal', True, nn)
    if nm is not None:
        schreibe(os.path.join(K.aus, d + '_n.webp'), nm, 92)
        e['n'] = d + '_n.webp'
    if orm:
        o = np.ones((nn, nn, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hole(karte, True, nn)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), o, 90)
        e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


if not ROH and not NUR_REGELN:
    kachel('putz', 'plastered_wall', 2.0, hell=.82)                               # feiner Reibeputz, farblos: die Hausfarbe kommt von der Seite
    kachel('glatt', 'PaintedPlaster017', 2.4, hell=.82, grau=.6, doppelt=True)     # glatt gestrichene Betonwand mit Haarrissen
    kachel('ziegel', 'clay_roof_tiles_03', 2.6, n=512, hell=.62, grau=.82, orm=True)          # flache Dachziegel, entfärbt: die Dachfarbe kommt aus den Regeln
    kachel('blech', 'box_profile_metal_sheet', 2.0, n=512, hell=.62, grau=.92, orm=True)      # Trapezblech, entfärbt
    kachel('flach', 'Concrete036', 4.0, n=512, hell=.62, grau=.5, orm=True)                   # Estrich und Dachpappe des Flachdachs

# ---------- Regeln: Grundstellung (Spielart welt); die anderen Spielarten stehen unten ----------
WEISS = ['#f1eee6', '#ece8dc', '#e6e2d6', '#efe9d9', '#e9e4d4']                    # Weiß und gebrochenes Weiß
HELL = ['#e3dccb', '#dfd6b8', '#d9d6cc', '#d2d0c6', '#e6dcc4', '#d6cdb8', '#cfc8ba']   # Creme, Hellgrau, Sand
TON = ['#d9c7a8', '#cdb99a', '#c9b8a8', '#d6c3b0', '#bfb5a4', '#c2c8c0', '#b9c2c8', '#d8b89c', '#c9b49a', '#dcc9a0']   # gedeckte Töne: Ocker, Graugrün, Graublau, blasses Terrakotta
AKZENT = ['#3b3e44', '#e4e1d8', '#6b5140', '#56675c', '#62717d', '#7a5248', '#8b8f96', '#36404c', '#a8a49a']
ZIEGEL = ['#b58c78', '#a57c69', '#9a7a6a', '#8a766a', '#8c8a88', '#70747a', '#9f8d7e', '#7d7169']   # Terrakotta, Braun, Grau, Anthrazit
WETTER = {'abplatzen': 0, 'feucht': .32, 'algen': .2, 'flecken': .28, 'laufspuren': .55}
K.regeln = {
    'feld': [2.7, 3.4], 'geschoss': 3.0, 'erdgeschoss': 3.4, 'rand': .6,
    'wand': {'name': 'putz', 'kachel': 'putz', 'gewicht': 3, **WETTER},
    'waende': [{'name': 'glatt', 'kachel': 'glatt', 'gewicht': 2, **WETTER, 'flecken': .32}],
    'farben': {'wand': WEISS + HELL + HELL + TON, 'akzent': AKZENT},
    'dach': {'form': 'flach', 'formen': [['flach', 4], ['walm', 3], ['sattel', 3]], 'neigung': 24, 'ueberstand': .45, 'ortgang': .25, 'kachel': 'ziegel', 'farbe': '#b87558', 'farben': ZIEGEL, 'kamine': 1.2, 'attika': ATT},
    'haus': {'breite': [8, 16], 'traufsprung': 2.2},
    'balkon': .45, 'balkonGeschosse': [1, 2, 3, 4], 'edel': 0, 'band': .45, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': .4,
    'tueren': {'abstand': 12, 'mitte': .35, 'wand': 2.8}, 'hof': {'fenster': .7}, 'brandwand': {'farbe': '#bdb9b0'},
}


def roh_bild(pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander: zum Prüfen von Form und Farbe, ohne zu backen"""
    sc = K.sc
    teile = [t for t in K.teile if not nur or t.name in nur]
    sp = max(1, math.ceil(math.sqrt(len(teile) * 2.2)))
    for m in K.mats.values():              # Hausfarbe und Akzentfarbe sichtbar machen
        bs = m['mat'].node_tree.nodes.get('Principled BSDF')
        if bs and m['tint'] and bs.inputs['Base Color'].links:
            von = bs.inputs['Base Color'].links[0].from_socket
            mx = m['mat'].node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
            m['mat'].node_tree.links.new(von, mx.inputs[6]); mx.inputs[7].default_value = (.78, .70, .52, 1) if m['tint'] == 'wand' else (.10, .20, .30, 1)
            m['mat'].node_tree.links.new(mx.outputs[2], bs.inputs['Base Color'])
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0)
        lo, hi = t.grenzen()
        ob.location = ((i % sp) * 4.4 - (lo[0] + hi[0]) / 2, 0, -(i // sp) * 4.6 - lo[1])
    zl = -(-len(teile) // sp)
    w = sc.world; w.use_nodes = True
    sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R(48); sky.sun_rotation = R(205); sky.sun_intensity = .35
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
    mitte = np.array(((sp - 1) * 2.2, 0, -(zl - 1) * 2.3 + 1.6))
    cam.data.ortho_scale = max(sp * 4.4, zl * 4.6 * 16 / 9) * 1.04
    from mathutils import Vector
    richt = Vector((.42, -1, .22)).normalized()
    cam.location = Vector(mitte) + richt * 60
    cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.exposure = -1.2
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print('Roh:', pfad, ' '.join('%d:%s' % (i, t.name) for i, t in enumerate(teile)))


def flaechen():
    """Druckt Dreiecke und Oberfläche je Teil und je Material (mit der Dichte gewichtet)"""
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
        print('  %-18s %4d Dreiecke %6.1f m2  gewichtet %5.1f' % (t.name, sum(len(f[0]) - 2 for f in t.f), roh_, gew))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('Zusammen %d Teile, %d Dreiecke, gewichtete Fläche %.1f m2: bei 65 %% Füllung %.0f Punkte je Meter im 2048er Atlas' % (len(K.teile), sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile), ges, 2048 * math.sqrt(.65 / ges)))


flaechen()
if ROH:
    if ROH != '2':
        nur = os.environ.get('WELT_NUR')
        roh_bild(a[2], nur.split(',') if nur else None)
    sys.exit(0)

ALLE = os.path.join(K.aus, 'alle.json')    # der ganze Backlauf; liegt nur im Ausgabeordner und wird nicht ausgeliefert
if not NUR_REGELN:
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    K.fertig(None)
    os.replace(os.path.join(K.aus, 'welt.json'), ALLE)


# ---------- Spielarten: dieselben Teile und Bilder, andere Auswahl, Gewichte und Regeln ----------
def spielart(name, liste, regeln, kacheln):
    """liste: [(Teilname, {Angaben, die für diese Spielart anders sind; None löscht eine Angabe})]. Ein Teil darf mehrfach vorkommen (etwa als og und als Balkonachse)"""
    js = json.load(open(ALLE, encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    teile = []
    for tn, anders in liste:
        t = dict(nach[tn]); t.update(anders)
        teile.append({k: v for k, v in t.items() if v is not None})
    js.update(name=name, glb='welt', regeln=regeln, teile=teile, kacheln={k: js['kacheln'][k] for k in kacheln})
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile' % (name, len(teile)))


T_ = lambda name, **anders: (name, anders)
GEW = lambda **g: [T_(n, gewicht=w) for n, w in g.items()]
mit = lambda r, **anders: {**r, **anders}
ALU, PVC, KLEIN = ['og_alu', 'og_alu_rollo', 'og_alu_gitter', 'og_alu_dach'], ['og_pvc', 'og_pvc_halb', 'og_pvc_zu'], ['og_klein', 'og_klein_gitter']
LOGGIA = [T_('og_log_a'), T_('og_log_b'), T_('og_log_voll'), T_('og_log_glas')]
RG = K.regeln

spielart('welt', [*map(T_, ALU), *map(T_, PVC), T_('og_klein', bis=3), T_('og_klein_gitter', bis=3), *LOGGIA, T_('og_balkon'),
                  T_('eg_tuer'), T_('eg_tuer_glas'), T_('eg_fenster'), T_('eg_laden_zu'), T_('eg_laden'), T_('eg_laden_auf'), T_('eg_garage', gewicht=.3, bis=2),
                  T_('sims'), T_('sockel'), T_('band'), T_('lauf_vordach'),
                  *GEW(dach_kamin=3, dach_solar=.8, dach_fenster=.6, dach_schuessel=1, dach_haus=1.6, dach_klima=1, dach_tank=.4),
                  T_('anbau_klima'), T_('anbau_schuessel'), T_('anbau_fallrohr'), T_('anbau_schild')], RG, ['putz', 'glatt', 'ziegel'])

spielart('welt_dorf', [T_('og_klein', gewicht=4), T_('og_klein_gitter', gewicht=1), *map(T_, PVC), T_('og_alu'), T_('og_alu_rollo'), T_('og_balkon'),
                       T_('eg_tuer'), T_('eg_fenster', gewicht=4), T_('og_klein', rolle='eg', art='fenster', sitz=1.05, gewicht=3, familie=None), T_('eg_garage', gewicht=1.1, bis=None), T_('eg_laden_zu', gewicht=.2),
                       T_('sims'), T_('sockel'), T_('band'),
                       *GEW(dach_kamin=3, dach_solar=.9, dach_fenster=.7, dach_schuessel=.8),
                       T_('anbau_klima', anteil=.04), T_('anbau_schuessel', anteil=.07), T_('anbau_fallrohr', anteil=.6)], mit(RG,
    feld=[2.9, 3.9], geschoss=2.85, erdgeschoss=2.95, rand=.8,
    wand={'name': 'putz', 'kachel': 'putz', **WETTER, 'feucht': .38}, waende=[],
    farben={'wand': WEISS + WEISS + HELL + TON, 'akzent': AKZENT},
    dach={'form': 'walm', 'formen': [['walm', 3], ['sattel', 3], ['giebel', 1.5]], 'neigung': 30, 'ueberstand': .5, 'ortgang': .3, 'kachel': 'ziegel', 'farbe': '#b87558', 'farben': ZIEGEL, 'kamine': .9},
    haus={'breite': [9, 16], 'traufsprung': 1.0}, balkon=.22, balkonGeschosse=[1], band=.15, baender='eg', symmetrie=.5,
    tueren={'abstand': 16, 'mitte': .4, 'wand': 2.8}), ['putz', 'ziegel'])

spielart('welt_block', [*LOGGIA, *map(T_, ALU), *map(T_, PVC), T_('og_log_a', balkon=1, familie=None, gewicht=2, ab=None), T_('og_log_glas', balkon=1, familie=None, gewicht=1.2, ab=None),
                        T_('eg_tuer_glas', ab=None), T_('eg_fenster', gewicht=6), T_('eg_laden_zu', gewicht=.5), T_('eg_laden', gewicht=.6), T_('eg_laden_auf', gewicht=.3), T_('eg_garage', gewicht=.25, bis=None),
                        T_('sims'), T_('sockel'), T_('band'), T_('lauf_vordach', anteil=.12),
                        *GEW(dach_haus=2.2, dach_klima=2, dach_schuessel=1.6, dach_tank=.3),
                        T_('anbau_klima', anteil=.18), T_('anbau_schuessel', anteil=.07), T_('anbau_fallrohr', anteil=.3)], mit(RG,
    feld=[2.9, 3.4], geschoss=2.9, erdgeschoss=3.2, rand=.5,
    wand={'name': 'glatt', 'kachel': 'glatt', 'gewicht': 3, **WETTER, 'flecken': .34, 'laufspuren': .7}, waende=[{'name': 'putz', 'kachel': 'putz', 'gewicht': 2, **WETTER}],
    farben={'wand': WEISS + HELL + HELL + ['#cfc8ba', '#c8c6c0', '#d6cdb8', '#c9b8a8', '#bfc4c4'], 'akzent': ['#e9e6de', '#d9d6cc', '#b9bdc0', '#8f9aa3', '#c4b094', '#ab8a78', '#93a08f', '#a3b2bd', '#d2c7a0', '#6f7378']},
    dach={'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'flach', 'farbe': '#8c8a88', 'farben': ['#8c8a88', '#77777a', '#9a968e', '#6c6a68'], 'kamine': 2.6, 'attika': ATT},
    haus={'breite': [18, 30], 'traufsprung': 0}, balkon=.75, balkonGeschosse=list(range(1, 15)), band=.5, baender='alle', symmetrie=.6,
    tueren={'abstand': 20, 'mitte': .3, 'wand': 3.2}, hof={'fenster': .85}), ['glatt', 'putz', 'flach'])

spielart('welt_warm', [T_('og_alu', gewicht=2.5), T_('og_alu_rollo', gewicht=2.5), T_('og_alu_gitter', gewicht=1.5), T_('og_alu_dach', gewicht=3.5), T_('og_pvc', gewicht=2), T_('og_pvc_halb', gewicht=3), T_('og_pvc_zu', gewicht=2.5),
                       T_('og_klein', bis=3), T_('og_klein_gitter', bis=3, gewicht=2.5), *LOGGIA, T_('og_balkon'),
                       T_('eg_tuer'), T_('eg_tuer_glas'), T_('eg_fenster'), T_('eg_laden_zu', gewicht=1.4), T_('eg_laden', gewicht=.8), T_('eg_laden_auf', gewicht=1.6), T_('eg_garage', gewicht=.4, bis=2),
                       T_('sims'), T_('sockel'), T_('band'), T_('lauf_vordach', anteil=.55),
                       *GEW(dach_tank=3, dach_therme=2.5, dach_haus=1.6, dach_schuessel=2, dach_klima=.8),
                       T_('anbau_klima', anteil=.3), T_('anbau_schuessel', anteil=.08), T_('anbau_fallrohr', anteil=.3), T_('anbau_schild', anteil=.08)], mit(RG,
    feld=[2.7, 3.5], geschoss=3.0, erdgeschoss=3.4,
    wand={'name': 'glatt', 'kachel': 'glatt', 'gewicht': 3, 'abplatzen': 0, 'feucht': .22, 'algen': .04, 'flecken': .32, 'laufspuren': .65},
    waende=[{'name': 'putz', 'kachel': 'putz', 'gewicht': 2, 'abplatzen': 0, 'feucht': .22, 'algen': .04, 'flecken': .3, 'laufspuren': .6}],
    farben={'wand': WEISS + WEISS + ['#f3efe2', '#efe6cf', '#ecdfc2', '#f0e2d0', '#e9d9bd', '#e6dccb', '#ead2bc', '#dfe3da', '#f1e3b8'], 'akzent': ['#e4e1d8', '#3b3e44', '#6b4a36', '#5a7d8a', '#4f7566', '#8b8f96', '#96654c', '#456a8a']},
    dach={'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'flach', 'farbe': '#c9c2b0', 'farben': ['#cfc8b6', '#c2bcae', '#d6cfbe', '#b9b3a8', '#c9b9a4'], 'kamine': 2.2, 'attika': .9},
    balkon=.6, band=.7, symmetrie=.3), ['glatt', 'putz', 'flach'])

spielart('welt_kalt', [T_('og_pvc', gewicht=5), T_('og_pvc_halb', gewicht=1), T_('og_pvc_zu', gewicht=.4), T_('og_klein', gewicht=4), T_('og_klein_gitter', gewicht=.3), T_('og_alu', gewicht=3), T_('og_alu_rollo', gewicht=.6), *LOGGIA, T_('og_balkon'),
                       T_('eg_tuer'), T_('eg_tuer_glas'), T_('eg_fenster', gewicht=3), T_('og_klein', rolle='eg', art='fenster', sitz=1.1, gewicht=3, familie=None), T_('eg_laden_zu', gewicht=.7), T_('eg_laden', gewicht=1.2), T_('eg_garage', gewicht=.8, bis=2),
                       T_('sims'), T_('sockel'), T_('band'),
                       *GEW(dach_kamin=4, dach_fenster=1.6, dach_schuessel=.5, dach_solar=.3),
                       T_('anbau_schuessel', anteil=.04), T_('anbau_fallrohr', anteil=.7), T_('anbau_schild', anteil=.04)], mit(RG,
    feld=[2.7, 3.5], geschoss=2.9, erdgeschoss=3.1, rand=.7,
    wand={'name': 'putz', 'kachel': 'putz', 'gewicht': 3, 'abplatzen': 0, 'feucht': .45, 'algen': .3, 'flecken': .3, 'laufspuren': .55},
    waende=[{'name': 'glatt', 'kachel': 'glatt', 'gewicht': 1, 'abplatzen': 0, 'feucht': .45, 'algen': .3, 'flecken': .32, 'laufspuren': .6}],
    farben={'wand': WEISS + HELL + ['#d9c9a0', '#c9b79a', '#b9c0c4', '#c4c9bc', '#c2a48c', '#a9b4bc', '#d2c6a4', '#b7a894', '#cdb7a4'], 'akzent': ['#e4e1d8', '#e4e1d8', '#3b3e44', '#5a4030', '#4a5f52', '#51616e', '#6c453d']},
    dach={'form': 'sattel', 'formen': [['sattel', 5], ['giebel', 2], ['walm', 1]], 'neigung': 42, 'ueberstand': .5, 'ortgang': .35, 'kachel': 'blech', 'farbe': '#5d6266', 'farben': ['#5d6266', '#4a4e54', '#6b5148', '#525b55', '#74483f', '#707478', '#3d3f44'], 'kamine': 1.5},
    haus={'breite': [8, 16], 'traufsprung': 1.4}, balkon=.25, balkonGeschosse=[1, 2, 3], band=.2, baender='eg', symmetrie=.5), ['putz', 'glatt', 'blech'])

# ---------- Vorschau ----------
if len(a) > 2 and not NUR_REGELN:
    for t in K.teile:
        if t.rolle == 'lauf':
            t.rolle = 'aus'
    K.vorschau(a[2], reihen=[['eg_laden_zu', 'eg_tuer', 'eg_laden', 'eg_fenster', 'eg_laden_auf', 'eg_tuer_glas', 'eg_garage'], ['og_alu', 'og_alu_dach', 'og_pvc_halb', 'og_balkon', 'og_klein', 'og_log_a', 'og_log_voll'],
                             ['og_alu_rollo', 'og_alu_gitter', 'og_pvc', 'og_pvc_zu', 'og_klein_gitter', 'og_log_b', 'og_log_glas']], wand=(.78, .70, .52), akzent=(.10, .20, .30), feld=3.0)
