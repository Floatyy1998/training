# Bausatz Welt: der neutrale Bausatz für alle Gegenden ohne eigenen. Gewöhnliche Häuser aus dem späten 20. Jahrhundert, wie sie fast
# überall stehen: verputzte und gestrichene Betonhäuser mit schlichten Alu- und Kunststofffenstern, kleine Balkone mit Stabgeländer,
# Läden mit Auslage oder Rolltor und Schildern ohne Schrift (nur Bildzeichen und Farbbänder), einzelne Klimageräte, Wohnblöcke mit Loggien.
# Keine Schüsseln an der Fassade, Fallrohre auch unter geneigten Dächern: die Rinne dazu zieht das Haussystem.
# Ein Backlauf, sechs Spielarten (je eine JSON; alle teilen sich welt.glb und die Bilder):
#   welt        Kleinstadt und Vorstadt gemischt: 2 bis 5 Geschosse, Läden, flach geneigtes Ziegeldach
#   welt_flach  dieselben Häuser mit Flachdach (ein Bausatz kennt nur eine Dachkachel, darum getrennt); etwa jedes dritte Haus daraus nehmen
#   welt_dorf   niedrige freistehende Häuser auf dem Land: 1 bis 2 Geschosse, geneigtes Ziegeldach, Garage, kaum Läden
#   welt_block  Wohnblöcke ab 5 Geschossen: Loggienbänder mit farbigen Brüstungen, Flachdach mit Aufbauten
#   welt_warm   warme Gegenden: nur Flachdächer, helle Farben, Vordächer, Sonnenblenden, Rollläden, Wassertanks, viele Klimageräte
#   welt_kalt   kalte Gegenden: steile dunkle Blechdächer, keine Flachdächer, Kamine, Dachfenster, kein Klimagerät
# Wahl der Spielart (Vorschlag für die Einbindung; b = geografische Breite, h = Wandhöhe, f = Grundfläche, dicht = Häuser stehen Wand an Wand oder Stadtkern):
#   h >= 40 m: hochhaus.  h >= 15 m oder (h >= 12 m und f >= 500 m2): welt_block.
#   sonst Höhe über dem Meer > 2800 m, oder > 1800 m bei |b| >= 30, oder |b| >= 55: welt_kalt;  |b| < 30: welt_warm;
#   dazwischen: welt_dorf, wenn h <= 7.5 m, f <= 220 m2 und nicht dicht; sonst welt, davon ein Drittel welt_flach.
# Aufruf: blender -b --factory-startup -P welt.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# Umgebung: WELT_ROH=1 (nichts backen, rohe Teile rendern), WELT_ROH=2 (nur bauen und zählen), WELT_NUR=a,b (Teile fürs rohe Bild),
#           WELT_REGELN=1 (nichts backen: nur die sechs JSON aus dem letzten Backlauf im Ausgabeordner neu schreiben), RAMPE_SCHNELL=1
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
NZ = 7                                     # Felder im Zeichenbogen: Kreuz, Tasse, Tasche, Schere, Schlüssel, Bügel, Rad

K = Bausatz('welt', a[0], a[1])


# ---------- Bildzeichen für Schilder: selbst gezeichnet, keine Schrift ----------
def zeichenbogen(pfad, n=1024):
    """Ein Bild mit NZ Feldern nebeneinander, weiß auf schwarz; Zeile 0 ist unten. Keine Buchstaben, keine Ziffern: das Zeichen soll überall auf der Welt passen. Vierfach fein gemalt und gemittelt, sonst haben die schrägen Striche Treppen"""
    y, x = np.mgrid[0:n, 0:n]
    x, y = (x + .5) / n, (y + .5) / n
    rect = lambda x0, y0, x1, y1: (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    ring = lambda cx, cy, r0, r1: (np.hypot(x - cx, y - cy) >= r0) & (np.hypot(x - cx, y - cy) <= r1)

    def strich(x0, y0, x1, y1, d):
        """Gerader Strich der Dicke d mit runden Enden"""
        ex, ey = x1 - x0, y1 - y0
        s = np.clip(((x - x0) * ex + (y - y0) * ey) / (ex * ex + ey * ey), 0, 1)
        return np.hypot(x - x0 - ex * s, y - y0 - ey * s) <= d / 2
    felder = [
        rect(.39, .14, .61, .86) | rect(.14, .39, .86, .61),                                                                     # Kreuz
        rect(.22, .24, .64, .60) | (ring(.67, .42, .09, .16) & (x > .64)) | rect(.14, .13, .74, .18) | rect(.34, .68, .38, .86) | rect(.49, .68, .53, .86),   # Tasse
        rect(.20, .14, .80, .58) | (ring(.5, .58, .15, .21) & (y > .58)),                                                         # Tasche
        ring(.33, .25, .07, .13) | ring(.67, .25, .07, .13) | strich(.40, .36, .66, .85, .075) | strich(.60, .36, .34, .85, .075),   # Schere
        ring(.29, .5, .08, .17) | rect(.44, .455, .88, .545) | rect(.77, .32, .84, .47) | rect(.63, .36, .70, .47),                 # Schlüssel
        strich(.14, .28, .86, .28, .07) | strich(.14, .28, .5, .58, .07) | strich(.86, .28, .5, .58, .07) | strich(.5, .58, .5, .68, .06) | (ring(.5, .76, .055, .115) & ((x > .5) | (y > .76))),   # Kleiderbügel
        ring(.5, .5, .31, .39) | ring(.5, .5, 0, .07) | np.logical_or.reduce([strich(.5, .5, .5 + .34 * math.cos(i * math.pi / 4), .5 + .34 * math.sin(i * math.pi / 4), .03) for i in range(8)]),       # Rad
    ]
    b = np.concatenate([np.repeat(f.astype(np.float32).reshape(n // 4, 4, n // 4, 4).mean((1, 3))[:, :, None], 3, 2) for f in felder], 1)
    schreibe(pfad, b)


if not NUR_REGELN:
    zeichenbogen(ZEICHEN)
    BILD = bpy.data.images.load(ZEICHEN)
    BILD.colorspace_settings.name = 'Non-Color'

# ---------- Materialien ----------
DRECK = (.12, .10, .08)
K.foto('putzw', 'plastered_wall', 1.0, tint='wand', hell=.84, schmutz=.22, var=.04, streifen=.2, relief=.15, kante=.005, dreck=DRECK, dichte=.6)      # Putz in der Hausfarbe: Laibungen
K.foto('putzw_g', 'plastered_wall', 1.0, tint='wand', hell=.88, schmutz=.22, var=.05, streifen=.3, relief=.18, kante=.006, dreck=DRECK, dichte=.3)   # dasselbe für große Flächen (Loggienwände, Dachaufbau)
K.foto('weiss', 'plastered_wall', 1.0, hell=.72, farbe=(1., .985, .95), schmutz=.25, var=.05, streifen=.35, relief=.25, kante=.004, dreck=DRECK, dichte=.8)   # weiß gestrichene Putzbänder
K.foto('beton', 'Concrete034', 2.2, hoehe=1.1, hell=.44, farbe=(1., .99, .96), schmutz=.75, var=.12, streifen=.6, relief=.5, kante=.006, dreck=DRECK, dichte=.6)   # Fensterbänke, Stufen, Vordächer
K.foto('beton_g', 'Concrete034', 2.2, hoehe=1.1, hell=.44, farbe=(1., .99, .96), schmutz=.75, var=.12, streifen=.6, relief=.5, kante=.006, dreck=DRECK, dichte=.3)
K.foto('sockel', 'plastered_wall', 1.0, hell=.26, farbe=(1., .98, .95), schmutz=.45, var=.12, streifen=.4, moos=.3, relief=.3, kante=.006, dichte=.6)
K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.40, farbe=(.98, .99, 1.), schmutz=.75, var=.16, streifen=.5, relief=1.4, kante=.003, dreck=(.2, .14, .09), dichte=.5)
K.foto('rolltor_a', 'painted_metal_shutter', 2.0, tint='akzent', hell=.62, schmutz=.7, var=.14, streifen=.5, relief=1.4, kante=.003, dreck=(.2, .14, .09), dichte=.42)
K.foto('bruest', 'plastered_wall', 1.0, tint='akzent', hell=.80, schmutz=.6, var=.08, streifen=.5, relief=.25, kante=.006, dreck=DRECK, dichte=.36)     # Loggienbrüstung in der Akzentfarbe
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
K.farbton('russ', (.075, .07, .065), rau=.9, schmutz=.4, var=.3, dichte=.4)                             # verrußter Kaminkopf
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

    k = K._neu('ware', None, .4)               # Regale voller Packungen im Halbdunkel eines Ladens: Gruppen gleicher Farbe, jede Packung etwas anders hell, darüber dunkler Spalt
    u, fach = k.plus(k.x, k.z), k.math('FLOOR', k.math('DIVIDE', k.y, .42))
    def wurf(a, b, s):
        w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='3D')
        k.setze(w.inputs['Vector'], k.vek(a, b, s))
        return w.outputs['Value']
    packung = k.math('FLOOR', k.math('DIVIDE', u, .145))
    gruppe = k.math('FLOOR', k.plus(k.math('DIVIDE', u, .46), k.mal(wurf(0., fach, 3.), 5.)))
    rampe = k.n('ShaderNodeValToRGB')
    rampe.color_ramp.interpolation = 'CONSTANT'
    toene = [(.42, .40, .35), (.22, .10, .08), (.40, .36, .28), (.12, .15, .20), (.32, .26, .14), (.33, .32, .31), (.13, .17, .12), (.20, .15, .11)]
    while len(rampe.color_ramp.elements) < len(toene):
        rampe.color_ramp.elements.new(.5)
    for i, ton in enumerate(toene):
        rampe.color_ramp.elements[i].position = i / len(toene)
        rampe.color_ramp.elements[i].color = (*ton, 1)
    k.setze(rampe.inputs[0], wurf(gruppe, fach, 0.))
    hoch = k.math('FRACT', k.math('DIVIDE', k.y, .42))
    voll = k.math('LESS_THAN', hoch, k.plus(k.plus(.42, k.mal(wurf(gruppe, fach, 7.), .30)), k.mal(wurf(packung, fach, 9.), .14)))
    fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', u, .145)), .5)), .43, .5, 1, .25)
    hell_ = k.mal(k.mal(k.plus(.55, k.mal(wurf(packung, fach, 5.), .45)), fuge), .75)
    c = k.mix(voll, (.022, .020, .018), k.farbmal(rampe.outputs[0], k.vek(hell_, hell_, hell_)))
    k.fertig(k.mix(k.math('LESS_THAN', hoch, .075), c, (.24, .23, .21)), .75, None)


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
    k = K._neu(name, None, 1.6)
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


# ---------- Auslagen: selbst gemalte Blicke in vier Läden, liegen als Bild hinter der Scheibe ----------
AB, AH, AN = 2.5, 2.1, 384                  # Breite und Höhe des Schaufensters in Metern, Bildpunkte je Meter


class Leinwand:
    """Malfläche in Metern: x von -1,25 bis 1,25, y von 0 (Boden) bis 2,1. Farben linear"""
    def __init__(self, unten, oben, saat):
        nx, ny = int(AB * AN), int(AH * AN)
        self.x, self.y = np.meshgrid((np.arange(nx) + .5) / AN - AB / 2, (np.arange(ny) + .5) / AN)
        t = np.clip(self.y / AH, 0, 1)[:, :, None]
        self.b = np.array(unten, np.float32) * (1 - t) + np.array(oben, np.float32) * t
        self.w = np.random.default_rng(saat)

    def male(self, kasten, abstand, farbe, licht=.35, weich=.004):
        """abstand(x, y): vorzeichenbehafteter Abstand zum Rand (innen negativ), nur im Kasten gerechnet. licht: so viel heller ist die Form oben als unten"""
        ny, nx = self.x.shape
        i0, i1 = max(0, int((kasten[0] + AB / 2) * AN) - 2), min(nx, int((kasten[2] + AB / 2) * AN) + 3)
        j0, j1 = max(0, int(kasten[1] * AN) - 2), min(ny, int(kasten[3] * AN) + 3)
        if i1 <= i0 or j1 <= j0:
            return
        x, y = self.x[j0:j1, i0:i1], self.y[j0:j1, i0:i1]
        m = np.clip(.5 - abstand(x, y) / weich, 0, 1)[:, :, None]
        h = (1 - licht / 2 + licht * np.clip((y - kasten[1]) / max(kasten[3] - kasten[1], .01), 0, 1))[:, :, None]
        self.b[j0:j1, i0:i1] = self.b[j0:j1, i0:i1] * (1 - m) + np.array(farbe, np.float32) * h * m

    def kiste(self, x0, y0, x1, y1, farbe, licht=.25, rund=.0):
        def d(x, y):
            dx, dy = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + rund, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + rund
            return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - rund
        self.male((x0, y0, x1, y1), d, farbe, licht)

    def oval(self, cx, cy, rx, ry, farbe, licht=.6):
        self.male((cx - rx, cy - ry, cx + rx, cy + ry), lambda x, y: (np.hypot((x - cx) / rx, (y - cy) / ry) - 1) * min(rx, ry), farbe, licht)

    def trapez(self, cx, y0, y1, b0, b1, farbe, licht=.4):
        """Stehendes Trapez: unten b0, oben b1 breit"""
        b = max(b0, b1) / 2
        self.male((cx - b, y0, cx + b, y1), lambda x, y: np.maximum(np.abs(x - cx) - (b0 + (b1 - b0) * np.clip((y - y0) / (y1 - y0), 0, 1)) / 2, np.maximum(y0 - y, y - y1)), farbe, licht)

    def schein(self, cx, cy, r, farbe):
        """Lampenlicht: wird aufaddiert"""
        self.b = self.b + np.exp(-((self.x - cx) ** 2 + (self.y - cy) ** 2) / (r * r))[:, :, None] * np.array(farbe, np.float32)

    def raum(self, boden, tiefe=.32):
        """Fußboden als heller Streifen unten, dunkler Übergang zur Rückwand"""
        self.kiste(-2, -1, 2, tiefe, boden, .9)
        self.b *= (1 - .45 * np.exp(-((self.y - tiefe) / .07) ** 2))[:, :, None]

    def fertig(self):
        self.b *= (1 - .35 * np.clip(np.abs(self.x) / (AB / 2), 0, 1) ** 3)[:, :, None]      # zum Rand hin dunkler
        return np.clip(self.b, 0, 1)


def packungen(l, x0, x1, y, hoehen, farben, breite=(.05, .11)):
    """Eine Reihe Packungen auf einem Brett: Gruppen gleicher Ware"""
    x = x0
    while x < x1 - breite[0]:
        f, b, h = farben[l.w.integers(len(farben))], l.w.uniform(*breite), l.w.uniform(*hoehen)
        for _ in range(l.w.integers(2, 5)):
            if x + b > x1:
                return
            l.kiste(x + .004, y, x + b - .004, y + h * l.w.uniform(.96, 1.), np.array(f) * l.w.uniform(.85, 1.1), .3, .004)
            l.kiste(x + .012, y + h * .35, x + b - .012, y + h * .6, np.minimum(np.array(f) * 1.5 + .06, .8), .1)   # Aufkleber ohne Schrift
            x += b
        x += l.w.uniform(.0, .03)


def auslage_cafe():
    l = Leinwand((.17, .11, .07), (.10, .065, .045), 3)
    l.raum((.14, .10, .07))
    for y in (1.18, 1.48):                 # Wandbretter mit Tassen und Dosen
        l.kiste(-1.15, y - .025, -.05, y, (.20, .13, .08))
        packungen(l, -1.1, -.1, y, (.09, .19), [(.45, .42, .36), (.30, .12, .07), (.20, .22, .20), (.50, .34, .16)], (.06, .10))
    l.kiste(.12, 1.05, .95, 1.62, (.035, .037, .036), .1, .01)                                # Tafel, nur mit Kreidestrichen
    for i in range(5):
        l.kiste(.2, 1.50 - i * .09, .2 + l.w.uniform(.25, .6), 1.512 - i * .09, (.32, .32, .30), 0)
    for x in (-.85, -.25, .55):            # Hängelampen
        l.kiste(x - .004, 1.86, x + .004, 2.2, (.02, .02, .02), 0)
        l.trapez(x, 1.72, 1.87, .22, .06, (.10, .07, .05))
        l.oval(x, 1.715, .10, .022, (1., .78, .42), 0)
        l.schein(x, 1.62, .34, (.34, .20, .08))
    l.kiste(-1.25, 0, .28, .60, (.26, .17, .10), .3)                                          # Theke mit Glasaufsatz
    for i in range(9):
        l.kiste(-1.22 + i * .165, .03, -1.21 + i * .165, .57, (.12, .08, .05), 0)
    l.kiste(-1.25, .60, .30, .635, (.42, .38, .32), 0)
    l.kiste(-1.22, .64, .24, 1.0, (.30, .23, .15), .5, .02)
    for y, n in ((.67, 9), (.83, 8)):      # Kuchen und Brötchen auf zwei Ebenen
        l.kiste(-1.2, y - .018, .22, y, (.55, .53, .48), 0)
        for i in range(n):
            x, f = -1.12 + i * 1.28 / n, [(.55, .30, .11), (.42, .20, .07), (.62, .44, .22), (.35, .10, .06), (.66, .58, .44)][l.w.integers(5)]
            if l.w.random() < .6:
                l.oval(x, y + .05, .06, .052, f)
            else:
                l.kiste(x - .055, y, x + .055, y + .085, f, .7, .01)
    l.kiste(-1.22, .985, .24, 1.0, (.60, .60, .57), 0)
    for x in (.62, 1.05):                  # Tischchen und Hocker
        l.oval(x, .62, .20, .025, (.40, .27, .16)); l.kiste(x - .012, .1, x + .012, .61, (.05, .05, .05), 0); l.oval(x, .1, .12, .02, (.05, .05, .05))
        l.kiste(x - .035, .645, x + .02, .70, (.62, .60, .55), .3, .01)
    return l.fertig()


def auslage_apotheke():
    l = Leinwand((.44, .46, .45), (.50, .52, .50), 5)
    l.raum((.34, .35, .34), .22)
    bunt = [(.60, .62, .60), (.58, .60, .58), (.12, .32, .20), (.14, .24, .42), (.55, .22, .14), (.60, .50, .20), (.38, .52, .50)]
    for x0, x1 in ((-1.2, -.42), (-.36, .36), (.42, 1.2)):   # Wandregale
        l.kiste(x0 - .02, .22, x1 + .02, 1.86, (.62, .64, .62), .1)
        for i in range(6):
            y = .34 + i * .25
            l.kiste(x0, y, x1, y + .22, (.30, .32, .31), .5)
            packungen(l, x0 + .02, x1 - .02, y, (.09, .19), bunt, (.045, .09))
    l.kiste(-1.25, 1.90, 1.25, 1.99, (.05, .26, .13), .1)     # grüner Streifen
    for x in (-.8, 0, .8):
        l.kiste(x - .22, 2.03, x + .22, 2.06, (1., 1., .96), 0); l.schein(x, 2.0, .34, (.16, .17, .16))
    for x, h in ((-.86, .52), (.86, .52)):  # Podeste im Fenster mit Flaschen und Schachteln
        l.kiste(x - .30, 0, x + .30, h, (.66, .68, .66), .2)
        packungen(l, x - .27, x + .27, h, (.14, .27), [(.10, .32, .22), (.62, .60, .54), (.16, .30, .48), (.55, .34, .12)], (.07, .11))
    return l.fertig()


def auslage_friseur():
    l = Leinwand((.30, .28, .26), (.38, .36, .33), 7)
    l.raum((.22, .20, .18))
    for x in (-.80, 0, .80):               # drei Plätze: Spiegel mit Licht, Ablage, Stuhl
        l.kiste(x - .29, .86, x + .29, 1.80, (.75, .70, .58), .1, .03)
        l.kiste(x - .25, .90, x + .25, 1.76, (.20, .24, .27), 1.2, .02)
        l.trapez(x + .06, .95, 1.72, .04, .16, (.34, .38, .40), .3)                              # Spiegelung
        l.schein(x, 1.78, .30, (.16, .14, .10))
        l.kiste(x - .33, .76, x + .33, .80, (.50, .47, .42), 0)
        packungen(l, x - .28, x + .28, .80, (.08, .17), [(.10, .10, .11), (.55, .24, .22), (.60, .58, .52), (.16, .34, .38)], (.035, .055))
        l.kiste(x - .19, .60, x + .19, 1.12, (.035, .033, .035), 1.2, .07)
        l.kiste(x - .25, .42, x + .25, .60, (.05, .047, .05), 1., .05)
        l.kiste(x - .29, .56, x - .23, .74, (.10, .10, .11), .8, .02); l.kiste(x + .23, .56, x + .29, .74, (.10, .10, .11), .8, .02)
        l.kiste(x - .025, .12, x + .025, .42, (.42, .43, .45), .4); l.oval(x, .12, .20, .035, (.40, .41, .43))
    return l.fertig()


def auslage_kleider():
    l = Leinwand((.33, .30, .27), (.42, .39, .35), 11)
    l.raum((.30, .24, .17))
    ton = [(.40, .12, .10), (.10, .17, .30), (.52, .48, .40), (.12, .22, .17), (.50, .33, .12), (.08, .08, .09), (.44, .28, .28), (.24, .34, .40)]
    for x0, x1, y in ((-1.18, -.34, 1.62), (.30, 1.18, 1.62)):   # Stangen mit dicht hängenden Sachen
        l.kiste(x0, y, x1, y + .02, (.45, .45, .46), 0)
        x = x0 + .05
        while x < x1 - .05:
            f, b, lang = np.array(ton[l.w.integers(len(ton))]), l.w.uniform(.05, .08), l.w.uniform(.55, .85)
            l.trapez(x, y - lang, y - .03, b * 1.35, b * .8, f * l.w.uniform(.8, 1.15), .7)
            l.kiste(x + b * .52, y - lang, x + b * .56, y - .06, f * .35, 0)
            x += b * 1.05
    for x in (-.95, -.6, .6, .95):         # gestapelte Pullover darunter
        for i in range(l.w.integers(3, 6)):
            l.kiste(x - .14, .33 + i * .062, x + .14, .388 + i * .062, np.array(ton[l.w.integers(len(ton))]) * 1.1, .5, .02)
    haut = (.62, .58, .52)
    for x, oben, unten in ((-.62, (.46, .13, .10), (.07, .09, .14)), (.0, (.58, .54, .45), (.11, .20, .30)), (.62, (.13, .25, .20), (.36, .28, .18))):   # drei Puppen im Fenster
        l.oval(x, 1.70, .075, .105, haut); l.kiste(x - .03, 1.52, x + .03, 1.62, haut)
        l.trapez(x, .92, 1.54, .30, .40, oben, .5)
        for s in (-1, 1):
            l.trapez(x + s * .215, .86, 1.50, .075, .10, np.array(oben) * .82, .5)
            l.oval(x + s * .215, .83, .03, .045, haut)
            l.trapez(x + s * .078, .10, .95, .11, .15, np.array(unten) * (1 if s > 0 else .85), .5)
        l.oval(x, .08, .20, .03, (.45, .45, .45))
        l.schein(x, 1.6, .38, (.12, .10, .07))
    return l.fertig()


def auslage(name, malen, spiegel=False):
    """Material für eine Schaufensterscheibe: das gemalte Bild liegt dicht hinter dem Glas, dunkler als draußen und mit etwas Spiegelung"""
    k = K._neu(name, None, 1.)
    if NUR_REGELN:
        return
    pfad = os.path.join(os.path.dirname(ZEICHEN), 'welt_%s.png' % name)
    b = nach_srgb(malen())
    schreibe(pfad, b[:, ::-1] if spiegel else b)
    bild = bpy.data.images.load(pfad)
    t = k.n('ShaderNodeTexImage', extension='EXTEND')
    t.image = bild
    k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.plus(k.x, AB / 2), AB), k.math('DIVIDE', k.y, AH), 0.))
    k.fertig(k.farbmal(t.outputs[0], (.62, .62, .62)), .12, None, glas=.3)


auslage('a_cafe', auslage_cafe)
auslage('a_apotheke', auslage_apotheke)
auslage('a_friseur', auslage_friseur, spiegel=True)
auslage('a_kleider', auslage_kleider)


# ---------- Bauhilfen ----------
def leiste(b, prof, x0, x1, mat):
    """Querschnitt von x0 bis x1 mit geschlossenen Enden. Die Enden von rampe.profil(enden=True) schauen nach innen und sind im Spiel unsichtbar: Balkonplatten und Vordächer sahen von der Seite offen aus"""
    b.profil(prof, x0, x1, mat)
    b.flaeche([(x0, y, z) for z, y in prof], mat)
    b.flaeche([(x1, y, z) for z, y in reversed(prof)], mat)


def bank(b, w, t, y=0., aus=.045, dick=.05, ueber=.05, mat='beton'):
    """Fensterbank: außen mit Tropfnase, innen geneigt bis an den Rahmen"""
    leiste(b, [(0, y - dick), (aus - .012, y - dick), (aus, y - dick + .015), (aus, y - .004), (0, y + .006)], -w / 2 - ueber, w / 2 + ueber, mat)
    b.viereck((-w / 2, y + .006, 0), (w / 2, y + .006, 0), (w / 2, y + .03, -t), (-w / 2, y + .03, -t), mat)


def beidseitig(b, q, mat):
    """Dünnes Blatt, von beiden Seiten zu sehen. Die Rückseite sitzt 1,5 mm dahinter: auf denselben Punkten würfe Blender sie beim Verschmelzen weg, und Geländer und Markise wären von einer Seite unsichtbar"""
    b.flaeche(q, mat)
    p = np.array(q, float)
    n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n)
    b.flaeche([tuple(x) for x in (p - n * .0015)[::-1]], mat)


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
WA, HA = 1.5, 1.18
LA = bogen('gerade', -WA / 2, WA / 2, 0, HA)


def alufenster(name, gewicht, rollo=0., gitt=False, **meta):
    b = K.teil(name, 'og', loch=LA, sitz=.77, gewicht=gewicht, familie='alu', **meta)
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
    return b


alufenster('og_alu', 4)
alufenster('og_alu_rollo', 2, rollo=.55)
alufenster('og_alu_gitter', 1.5, gitt=True)

# ---------- Familie PVC: zweiflügliges Kunststofffenster mit Rollladenkasten, weißes Putzband ringsum, Blechbank ----------
WP, HP = 1.2, 1.16
LP = bogen('gerade', -WP / 2, WP / 2, 0, HP)
FAS = [(.085, 0), (.085, .01), (0, .01), (0, -T)]
for name, gewicht, anteil in (('og_pvc', 4, 0.), ('og_pvc_halb', 2, .45), ('og_pvc_zu', 1, 1.)):
    b = K.teil(name, 'og', loch=LP, sitz=.70, gewicht=gewicht, familie='pvc')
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
WK, HK = .92, 1.15
LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
for name, gewicht, gitt in (('og_klein', 4, False), ('og_klein_gitter', 1.5, True)):
    b = K.teil(name, 'og', loch=LK, sitz=.80, gewicht=gewicht, familie='klein')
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
leiste(b, [(0, BO - .14), (BZ - .02, BO - .14), (BZ, BO - .12), (BZ, BO - .012), (BZ - .012, BO), (0, BO)], -BX, BX, 'beton')
GH, GZ = BO + 1.0, BZ - .04                # Handlauf, Ebene der vorderen Stäbe
b.quader(-BX + .015, GH - .05, GZ - .025, BX - .015, GH, GZ + .025, 'gel')            # Handlauf, Untergurt und Pfosten so kräftig, dass sie auch im flachen Fernbild (rund 50 Punkte je Meter) eine Linie bleiben
b.quader(-BX + .02, BO + .07, GZ - .012, BX - .02, BO + .11, GZ + .012, 'gel', ohne='lr')
for s in (-1, 1):
    x = s * (BX - .04)
    b.quader(x - .025, GH - .05, .0, x + .025, GH, GZ - .025, 'gel', ohne='hv')
    b.quader(x - .012, BO + .07, .0, x + .012, BO + .11, GZ - .012, 'gel', ohne='hv')
    b.quader(x - .025, BO, GZ - .025, x + .025, GH - .05, GZ + .025, 'gel', ohne='ou')
    staebe(b, (x, 0), (x, GZ), BO + .11, GH - .05, 6, 'gel')
staebe(b, (-BX + .04, GZ), (BX - .04, GZ), BO + .11, GH - .05, 13, 'gel')

# ---------- Familie Loggia (Wohnblock): jedes Teil füllt ein Feld. Deckenplatte, Trennwände an beiden Rändern, Brüstung in der Akzentfarbe, dahinter Tür und Fenster ----------
LB, LH, LZ, SD, SO = 3.0, 2.95, 1.05, .12, .10   # Feldbreite, Geschosshöhe, Tiefe, Dicke der Platte unten und oben (zusammen eine Deckenplatte; oben schließt sie auch das letzte Geschoss)
klima_l = (.78, SD + .31, .23)
luefter('klima_l', [klima_l])
XD0, XD1, XF1, YD, YF, YO = -1.10, -.25, 1.05, SD + .03, SD + .92, SD + 2.12
LL = [(XD0, YD), (XD1, YD), (XD1, YF), (XF1, YF), (XF1, YO), (XD0, YO)]


def loggia(name, gewicht, art, gespiegelt=False, **meta):
    offen = art != 'glas'
    b = K.teil(name, 'og', rahmen=1, breite=LB, gewicht=gewicht, familie='loggia', **({'loch': LL} if offen else {}), **meta)
    leiste(b, [(0, 0), (LZ, 0), (LZ, SD), (0, SD)], -LB / 2, LB / 2, 'beton_g')
    leiste(b, [(0, LH - SO), (LZ, LH - SO), (LZ, LH), (0, LH)], -LB / 2, LB / 2, 'beton_g')
    for s in (-1, 1):                      # halbe Trennwand je Rand: mit dem Nachbarfeld zusammen 12 cm
        xa, xb = (LB / 2 - .06, LB / 2) if s > 0 else (-LB / 2, -LB / 2 + .06)
        b.quader(xa, SD, 0, xb, LH - SO, LZ - .01, 'putzw_g', ohne='hou')   # 1 cm vor der Brüstung, sonst bleibt an der Ecke ein Schlitz offen
    b.quader(-LB / 2 + .06, SD, LZ - .11, LB / 2 - .06, SD + 1.02, LZ - .02, 'bruest', ohne='lru')
    if offen:
        b.laibung(LL, T, 'putzw')
        b.scheibe(LL, -T - .03, 'glas')
        b.zug([(0, -T), (-.05, -T), (-.05, -T - .03)], LL, 'alu')
        b.quader(XD1 - .035, YF, -T - .03, XD1 + .035, YO, -T + .006, 'alu', ohne='hou')
        b.quader(XD0 + .05, YD + .9, -T - .03, XD1 - .035, YD + .96, -T + .004, 'alu', ohne='hlr')
        leiste(b, [(0, YF - .04), (.04, YF - .04), (.04, YF - .004), (0, YF + .006)], XD1, XF1 + .04, 'beton')
    else:                                  # verglaste Loggia: Aluraster über der Brüstung, oben ein Blechband
        y0, y1, z = SD + 1.02, LH - .32, LZ - .065
        b.scheibe([(-LB / 2 + .06, y0), (LB / 2 - .06, y0), (LB / 2 - .06, y1), (-LB / 2 + .06, y1)], z - .02, 'glas')
        for x in (-LB / 2 + .085, -.72, .0, .72, LB / 2 - .085):
            b.quader(x - .025, y0, z - .02, x + .025, y1, z + .02, 'alu', ohne='hou')
        for y in (y0 + .025, y1 - .025):
            b.quader(-LB / 2 + .06, y - .025, z - .02, LB / 2 - .06, y + .025, z + .02, 'alu', ohne='hlr')
        b.quader(-LB / 2 + .06, y1, LZ - .11, LB / 2 - .06, LH - SO, LZ - .02, 'bruest', ohne='lro')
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


loggia('og_log_a', 5, 'offen', ab=4)
loggia('og_log_voll', .5, 'voll', gespiegelt=True, ab=4)
loggia('og_log_glas', 1.4, 'glas', ab=4)

# ---------- Erdgeschoss ----------
ZY, ZG, YN = 2.41, .43, 2.38                         # Bildtafeln im Schildband: Unterkante und Größe
zeichen('z_kreuz', 0, -ZG / 2, ZY, ZG, ZG, (.74, .74, .70), (.03, .30, .12))
for n_, feld_, farbe_ in (('z_schere', 3, (.06, .06, .07)), ('z_tasse', 1, (.30, .10, .05)), ('z_schluessel', 4, (.10, .10, .12)), ('z_buegel', 5, (.05, .10, .24)), ('z_rad', 6, (.05, .16, .22))):
    zeichen(n_, feld_, -1.12, ZY, ZG, ZG, (.74, .74, .70), farbe_)
for n_, feld_, farbe_ in (('z_kreuz_n', 0, (.03, .30, .12)), ('z_tasse_n', 1, (.30, .10, .05))):      # Nasenschilder an Apotheke und Café, quer zur Wand
    zeichen(n_, feld_, .08, YN + .02, .42, .42, (.74, .74, .70), farbe_, achse='z')


def nasenschild(b, x, tafel):
    """Leuchtkasten quer zur Wand am Ende des Schildbands, von beiden Seiten gleich. Steht im Teil selbst: so hängt er nie an einem Haus ohne Laden"""
    b.quader(x - .05, YN, .06, x + .05, YN + .46, .52, 'blech_a', ohne='h')
    b.flaeche([(x + .053, YN + .02, .50), (x + .053, YN + .02, .08), (x + .053, YN + .44, .08), (x + .053, YN + .44, .50)], tafel)
    b.flaeche([(x - .053, YN + .02, .08), (x - .053, YN + .02, .50), (x - .053, YN + .44, .50), (x - .053, YN + .44, .08)], tafel)


def tuerteil(name, w, h, rand, sitz, tiefe, gewicht, vordach=0., stufe=.32, **meta):
    """Gemeinsames aller Türen: Laibung, Schwelle, Stufe, auf Wunsch ein schmales Betonvordach. Alles bleibt in der Breite w + 2 * rand und unter 2,48 m"""
    L = bogen('gerade', -w / 2, w / 2, 0, h)
    b = K.teil(name, 'eg', art='tuer', loch=L, sitz=sitz, gewicht=gewicht, boden=1, **meta)
    b.laibung(L, tiefe + .02, 'putzw', unten=False)
    b.viereck((-w / 2, .003, 0), (w / 2, .003, 0), (w / 2, .003, -tiefe), (-w / 2, .003, -tiefe), 'beton')
    b.quader(-w / 2 - .06, -sitz, 0, w / 2 + .06, 0, stufe, 'beton', ohne='hu')
    if vordach:
        leiste(b, [(0, h + .10), (vordach, h + .12), (vordach, h + .20), (0, h + .23)], -w / 2 - rand, w / 2 + rand, 'beton')
    return b, L


WD, HD = 1.0, 2.08                         # Haustür mit Füllungen und Lichtfeld, kleines Vordach, Briefschlitz im Blatt
b, LD = tuerteil('eg_tuer', WD, HD, .16, .15, .16, 2, vordach=.62, bis=4)
b.zug([(0, -.12), (-.055, -.12), (-.055, -.16)], LD[1:] + LD[:1], 'lackr', zu=False)
b.scheibe(LD, -.16, 'tuer')
b.quader(-WD / 2 + .13, .18, -.16, WD / 2 - .13, .86, -.148, 'tuer', ohne='h')
b.quader(-WD / 2 + .13, 1.10, -.16, WD / 2 - .13, 1.50, -.148, 'tuer', ohne='h')
b.quader(-WD / 2 + .13, 1.62, -.16, WD / 2 - .13, HD - .14, -.154, 'glas', ohne='hlrou')
b.quader(-.16, .95, -.16, .16, 1.01, -.153, 'alu', ohne='h')
b.quader(WD / 2 - .12, .92, -.16, WD / 2 - .095, 1.06, -.10, 'eisen', ohne='h')

WH = 1.38                                  # glatte Blechtür mit schmalem Lichtschlitz und festem Seitenteil, Wandleuchte statt Vordach
b, LH_ = tuerteil('eg_tuer_glatt', WH, HD, .12, .12, .14, 1.4, bis=4)
b.zug([(0, -.10), (-.05, -.10), (-.05, -.14)], LH_[1:] + LH_[:1], 'alu', zu=False)
b.viereck((-WH / 2, 0, -.14), (.32, 0, -.14), (.32, HD, -.14), (-WH / 2, HD, -.14), 'blech_a')
b.viereck((.32, 0, -.14), (WH / 2, 0, -.14), (WH / 2, HD, -.14), (.32, HD, -.14), 'glas')
b.quader(.29, 0, -.14, .35, HD - .05, -.10, 'alu', ohne='hou')
b.quader(-.46, .30, -.14, -.36, 1.86, -.136, 'glas', ohne='hlrou')
b.quader(.16, .70, -.14, .19, 1.35, -.09, 'eisen', ohne='h')
b.quader(-.09, HD + .13, 0, .09, HD + .25, .13, 'plastik', ohne='h')

WZ, HZ = 1.30, 2.24                        # ältere zweiflüglige Holztür mit Oberlicht und Putzrahmen
b, LZ_ = tuerteil('eg_tuer_alt', WZ, HZ, .15, .12, .18, 1.2, bis=4)
b.zug([(.11, 0), (.11, .02), (0, .02), (0, 0)], [(WZ / 2, -.12), (WZ / 2, HZ), (-WZ / 2, HZ), (-WZ / 2, -.12)], 'weiss', zu=False)   # der Putzrahmen steht auf dem Gehweg, der Sockel stößt daran
b.zug([(0, -.14), (-.05, -.14), (-.05, -.18)], LZ_[1:] + LZ_[:1], 'tuer', zu=False)
b.viereck((-WZ / 2, 0, -.18), (WZ / 2, 0, -.18), (WZ / 2, 1.86, -.18), (-WZ / 2, 1.86, -.18), 'tuer')
b.viereck((-WZ / 2, 1.86, -.18), (WZ / 2, 1.86, -.18), (WZ / 2, HZ, -.18), (-WZ / 2, HZ, -.18), 'glas')
b.quader(-WZ / 2 + .05, 1.82, -.18, WZ / 2 - .05, 1.89, -.14, 'tuer', ohne='hlr')
b.quader(-.03, 0, -.18, .03, 1.82, -.155, 'tuer', ohne='hou')
for s in (-1, 1):
    for y0, y1 in ((.14, .78), (.90, 1.70)):
        b.quader(min(s * .09, s * .53), y0, -.18, max(s * .09, s * .53), y1, -.168, 'tuer', ohne='h')
b.quader(.05, .92, -.155, .075, 1.06, -.11, 'eisen', ohne='h')

WE, HE = 1.5, 2.12                         # Eingang eines Mehrfamilienhauses: zweiflüglige Aluglastür, Vordach, Klingeltafel
b, LE = tuerteil('eg_tuer_glas', WE, HE, .22, .12, .18, 1.5, vordach=.95, stufe=.36, ab=3)
b.scheibe(LE, -.18, 'glas')
b.zug([(0, -.14), (-.06, -.14), (-.06, -.18)], LE[1:] + LE[:1], 'alu', zu=False)
b.quader(-.04, 0, -.18, .04, HE, -.135, 'alu', ohne='hou')
for x0, x1 in ((-WE / 2 + .06, -.04), (.04, WE / 2 - .06)):
    b.quader(x0, .0, -.18, x1, .12, -.14, 'alu', ohne='hlr')
    b.quader(x0, 1.0, -.18, x1, 1.07, -.14, 'alu', ohne='hlr')
for x in (-.11, .11):
    b.quader(x - .012, .85, -.14, x + .012, 1.25, -.09, 'eisen', ohne='h')
b.quader(.82, 1.10, 0, .93, 1.42, .02, 'alu', ohne='h')                              # Klingeltafel

WG, HG = 1.1, 1.15                         # Fenster im Erdgeschoss: hoch gesetzt und vergittert
LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
b = K.teil('eg_fenster', 'eg', art='fenster', loch=LG, sitz=1.15, gewicht=5)
b.laibung(LG, T, 'putzw')
bank(b, WG, T)
b.fenster(LG, T, 'alu', 'glas', nx=2, ny=1, rb=.05)
gitter(b, WG, HG, -.035, 'gel')

WS, HS, KS = 2.5, 2.35, 1.25               # Läden: Rolltor zu, vier verglaste Fronten mit Auslage, offene Front mit Markise. KS: halbe Breite samt Schild
LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
YS0, YS1 = HS + .05, HS + .50               # Schildband über der Öffnung


def ladenteil(name, gewicht):
    b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.04, gewicht=gewicht, boden=1, breit=1, vorn=1)
    b.laibung(LS, .16, 'putzw', unten=False)
    b.quader(-WS / 2, -.04, 0, WS / 2, 0, .02, 'beton', ohne='hu')                   # Schwelle: sonst bliebe unter der Öffnung ein Streifen Putz
    return b


def schildband(b, tafel, x0=-1.12):
    """Blechband in der Akzentfarbe mit hellem Streifen und einer Bildtafel"""
    b.quader(-KS, YS0, 0, KS, YS1, .06, 'blech_a', ohne='h')
    b.viereck((-KS, YS0 + .03, .063), (KS, YS0 + .03, .063), (KS, YS0 + .07, .063), (-KS, YS0 + .07, .063), 'pvc')   # heller Farbstreifen
    b.viereck((x0, YS0 + .01, .066), (x0 + ZG, YS0 + .01, .066), (x0 + ZG, YS0 + .01 + ZG, .066), (x0, YS0 + .01 + ZG, .066), tafel)


def kasten(b, zu, tor='rolltor'):
    """Rollkasten oben in der Öffnung, Führungsschienen, Panzer bis `zu` herabgelassen (1 = ganz)"""
    b.quader(-WS / 2, HS - .30, -.16, WS / 2, HS, -.03, 'alu', ohne='hlro')
    for x0, x1, o in ((-WS / 2, -WS / 2 + .05, 'houl'), (WS / 2 - .05, WS / 2, 'hour')):
        b.quader(x0, 0, -.13, x1, HS - .30, -.07, 'alu', ohne=o)
    yu = (HS - .30) * (1 - zu)
    b.viereck((-WS / 2 + .05, yu, -.10), (WS / 2 - .05, yu, -.10), (WS / 2 - .05, HS - .30, -.10), (-WS / 2 + .05, HS - .30, -.10), tor)
    b.quader(-WS / 2 + .05, yu, -.115, WS / 2 - .05, yu + .06, -.085, 'alu', ohne='hlr')


for name, gewicht, tor, tafel in (('eg_laden_zu', 1.2, 'rolltor', 'z_rad'), ('eg_laden_zu_b', .8, 'rolltor_a', 'z_schluessel')):   # Rolltor zu, Vorhängeschloss: Radwerkstatt mit blankem Blech, Schlüsseldienst mit gestrichenem Tor
    b = ladenteil(name, gewicht)
    kasten(b, 1., tor)
    b.quader(-.04, .07, -.085, .04, .16, -.06, 'eisen', ohne='h')
    schildband(b, tafel)

YB, XT, YG, YK, XB = .42, .30, 2.05, .16, .48   # Brüstungshöhe, Türkante, Oberkante Glas, Sockelhöhe der Front mit Tür in der Mitte, halbe Breite dieser Tür


def rollkasten(b):
    b.quader(-WS / 2, YG, -.16, WS / 2, HS, -.05, 'alu', ohne='hlro')


for name, gewicht, bild_, tafel, s in (('eg_laden', 1.2, 'a_cafe', 'z_tasse', 1), ('eg_laden_c', 1., 'a_friseur', 'z_schere', -1)):   # Brüstung und Schaufenster, Glastür an der Seite: Café (Tür rechts), Friseur (Tür links)
    b = ladenteil(name, gewicht)
    q = lambda x0, y0, z0, x1, y1, z1, m, ohne: b.quader(min(s * x0, s * x1), y0, z0, max(s * x0, s * x1), y1, z1, m, ohne=ohne)
    q(-WS / 2, 0, -.16, XT, YB, -.09, 'beton', 'hlru')
    b.scheibe([(-WS / 2, 0), (WS / 2, 0), (WS / 2, YG), (-WS / 2, YG)], -.13, bild_)
    for x0, x1 in ((-WS / 2, -WS / 2 + .05), (XT - .03, XT + .03), (WS / 2 - .05, WS / 2), (-.50, -.46)):
        q(x0, 0 if x0 >= XT - .03 else YB, -.13, x1, YG, -.09, 'alu', 'hou')
    q(-WS / 2 + .05, YB, -.13, XT - .03, YB + .045, -.09, 'alu', 'hlr')
    q(XT + .03, 0, -.13, WS / 2 - .05, .10, -.095, 'alu', 'hlr')
    q(XT + .08, .95, -.13, XT + .105, 1.3, -.07, 'eisen', 'h')
    x0, x1 = sorted((s * XT, s * WS / 2))
    b.viereck((x0, .003, 0), (x1, .003, 0), (x1, .003, -.13), (x0, .003, -.13), 'beton')
    q(XT, -.04, 0, WS / 2, 0, .30, 'beton', 'hu')
    rollkasten(b)
    schildband(b, tafel)
    if name == 'eg_laden':
        nasenschild(b, KS - .06, 'z_tasse_n')

for name, gewicht, bild_, tafel, x0_ in (('eg_laden_b', .5, 'a_apotheke', 'z_kreuz', -ZG / 2), ('eg_laden_d', 1., 'a_kleider', 'z_buegel', -1.12)):   # Glastür in der Mitte, zwei Schaufenster bis fast zum Boden: Apotheke, Kleidung
    b = ladenteil(name, gewicht)
    b.scheibe([(-WS / 2, 0), (WS / 2, 0), (WS / 2, YG), (-WS / 2, YG)], -.13, bild_)
    for x0, x1 in ((-WS / 2, -XB), (XB, WS / 2)):
        b.quader(x0, 0, -.16, x1, YK, -.09, 'beton', ohne='hlru')
    b.quader(-XB, 0, -.13, XB, .10, -.095, 'alu', ohne='hlr')
    for x0, x1 in ((-WS / 2, -WS / 2 + .05), (-XB - .03, -XB + .03), (XB - .03, XB + .03), (WS / 2 - .05, WS / 2)):
        b.quader(x0, YK if abs(x0) > 1 else 0, -.13, x1, YG, -.09, 'alu', ohne='hou')
    b.quader(XB - .13, .95, -.13, XB - .105, 1.3, -.07, 'eisen', ohne='h')
    b.viereck((-XB, .003, 0), (XB, .003, 0), (XB, .003, -.13), (-XB, .003, -.13), 'beton')
    b.quader(-XB, -.04, 0, XB, 0, .30, 'beton', ohne='hu')
    rollkasten(b)
    schildband(b, tafel, x0_)
    if name == 'eg_laden_b':
        nasenschild(b, KS - .06, 'z_kreuz_n')

if not NUR_REGELN:
    k = K._neu('obst', None, .8)           # Kisten voller Obst und Gemüse: runde Stücke, je Kiste eine Farbe
    kiste = k.math('FLOOR', k.math('DIVIDE', k.x, .40))
    v = k.n('ShaderNodeTexVoronoi', voronoi_dimensions='2D', feature='F1')
    k.setze(v.inputs['Vector'], k.vek(k.math('DIVIDE', k.x, .072), k.math('DIVIDE', k.y, .055), 0.))
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D'); k.setze(w.inputs['W'], k.plus(kiste, 7.3))
    r_ = k.n('ShaderNodeValToRGB'); r_.color_ramp.interpolation = 'CONSTANT'
    toene = [(.55, .20, .03), (.42, .05, .03), (.20, .30, .05), (.58, .42, .06), (.10, .20, .04), (.34, .17, .07)]
    while len(r_.color_ramp.elements) < len(toene):
        r_.color_ramp.elements.new(.5)
    for i, ton in enumerate(toene):
        r_.color_ramp.elements[i].position = i / len(toene); r_.color_ramp.elements[i].color = (*ton, 1)
    k.setze(r_.inputs[0], w.outputs['Value'])
    rund = k.spanne(v.outputs['Distance'], .12, .62, 1.15, .18)
    rand_ = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .40)), .5)), .45, .47, 0, 1)
    k.fertig(k.mix(rand_, k.farbmal(r_.outputs[0], k.vek(rund, rund, rund)), (.30, .20, .11)), .6, None)
else:
    K._neu('obst', None, .8)

b = ladenteil('eg_laden_auf', 1.)          # offener Laden: Tor hochgerollt, Regale im Halbdunkel, Theke, schräge Obstkisten vorn, Markise in der Akzentfarbe
kasten(b, .12)
TI = 1.15
b.viereck((-WS / 2, 0, -TI), (WS / 2, 0, -TI), (WS / 2, HS - .3, -TI), (-WS / 2, HS - .3, -TI), 'ware')
b.viereck((-WS / 2, 0, -.16), (-WS / 2, 0, -TI), (-WS / 2, HS - .3, -TI), (-WS / 2, HS - .3, -.16), 'ware')
b.viereck((WS / 2, 0, -TI), (WS / 2, 0, -.16), (WS / 2, HS - .3, -.16), (WS / 2, HS - .3, -TI), 'innen')
b.viereck((-WS / 2, HS - .3, -TI), (WS / 2, HS - .3, -TI), (WS / 2, HS - .3, -.16), (-WS / 2, HS - .3, -.16), 'innen')
b.viereck((-WS / 2, .003, 0), (WS / 2, .003, 0), (WS / 2, .003, -TI), (-WS / 2, .003, -TI), 'beton_g')
OX0, OX1 = -WS / 2 + .08, .35               # Obststand: Holzkasten mit schräger Auslage
b.viereck((OX0, 0, -.20), (OX1, 0, -.20), (OX1, .52, -.20), (OX0, .52, -.20), 'rollo')
b.viereck((OX0, .52, -.20), (OX1, .52, -.20), (OX1, .92, -.85), (OX0, .92, -.85), 'obst')
b.flaeche([(OX1, 0, -.20), (OX1, 0, -.85), (OX1, .92, -.85), (OX1, .52, -.20)], 'rollo')
MZ, MY0, MY1 = 1.10, HS + .40, HS - .10
beidseitig(b, [(-KS, MY1, MZ), (KS, MY1, MZ), (KS, MY0, .03), (-KS, MY0, .03)], 'stoff')
beidseitig(b, [(-KS, MY1 - .17, MZ), (KS, MY1 - .17, MZ), (KS, MY1, MZ), (-KS, MY1, MZ)], 'stoff')
for x in (-KS + .02, KS - .02):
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
b = K.teil('sims_putz', 'sims', breite=2.0)              # schmales Putzband in der Hausfarbe: unter geneigten Dächern, damit am Giebel kein Betonbalken quer läuft
b.profil([(0, -.09), (.025, -.09), (.035, -.075), (.035, 0), (0, 0)], 0, 2.0, 'putzw')
b = K.teil('sockel', 'sockel', breite=2.0, boden=1)      # dunkel gestrichener Putzsockel
leiste(b, [(0, 0), (.03, 0), (.03, .42), (.015, .45), (0, .45)], 0, 2.0, 'sockel')
b = K.teil('band', 'band', breite=2.0)                   # gestrichener Deckenrand zwischen den Geschossen
b.profil([(0, -.10), (.02, -.10), (.03, -.09), (.03, .05), (.02, .06), (0, .06)], 0, 2.0, 'weiss')
b = K.teil('lauf_vordach', 'lauf', breite=2.0, ebene=[1], vorn=1, anteil=.25)   # durchlaufendes Betonvordach über den Läden
leiste(b, [(0, -.14), (.85, -.11), (.85, -.02), (0, .02)], 0, 2.0, 'beton_g')

# ---------- Dach ----------
b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg')         # gemauerter Kamin aus Betonsteinen: verrußter Kopf, offener Schacht, Regenplatte auf vier Füßen
b.quader(-.23, -.8, -.23, .23, .92, .23, 'beton', ohne='uo')
b.quader(-.27, .92, -.27, .27, 1.06, .27, 'russ')
b.viereck((-.15, 1.063, .15), (.15, 1.063, .15), (.15, 1.063, -.15), (-.15, 1.063, -.15), 'dunkel')
for x in (-.20, .20):
    for z in (-.20, .20):
        b.quader(x - .035, 1.06, z - .035, x + .035, 1.22, z + .035, 'russ', ohne='uo')
b.quader(-.30, 1.22, -.30, .30, 1.28, .30, 'beton')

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

b = K.teil('dach_haus', 'dach', gewicht=1.5, nur='flach')                       # Treppenhaus aufs Dach: verputzter Kasten mit Blechtür und Betondeckel; klein genug, um auch nahe der Hausecke nicht in der Brüstung zu stecken
b.quader(-.85, 0, -.85, .85, 2.2, .85, 'putzw_g', ohne='uo')
b.quader(-.95, 2.2, -.95, .95, 2.32, .95, 'beton_g')
b.quader(-.42, .12, .85, .42, 2.0, .865, 'blech_a', ohne='h')
b.quader(-.48, 0, .85, .48, .12, 1.05, 'beton_g', ohne='hu')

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

b = K.teil('anbau_blende', 'anbau', platz='fenster', hoehe=HA + .10, anteil=.12, geschosse='og', familien=['alu'])   # Sonnenblende: dünne Betonplatte über dem Fenster
leiste(b, [(0, 0), (.48, .02), (.48, .09), (0, .12)], -WA / 2 - .20, WA / 2 + .20, 'beton')

b = K.teil('anbau_fallrohr', 'anbau', platz='rand', dehnen=1, anteil=.5)                              # Regenfallrohr mit Schellen; wird auf die Wandhöhe gedehnt
b.dreh([(.05, 0), (.05, 3.0)], 0, .075, 6, 'zink')
for y in (.6, 1.6, 2.6):
    b.quader(-.06, y, 0, .06, y + .014, .13, 'zink', ohne='h')



# ---------- Kachelbare Flächen: eigene Dateien (welt_k_<Schlüssel>), damit kein anderer Bausatz sie überschreibt ----------
def kachel(schluessel, tex, breite, n=1024, nn=512, hell=None, grau=0., farbe=None, orm=False, doppelt=False, eben=0., relief=1.):
    """eben: Anteil, um den große Flecken des Fotos geglättet werden (sonst fällt die Wiederholung auf); grau: Anteil, um den das Foto entfärbt wird; doppelt: ein Foto im Format 2:1 zweimal übereinander zum Quadrat; nn: Größe von Relief und Glanz"""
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
    if eben:
        g = lin.mean(2)
        while g.shape[0] > 16:
            g = halb(g[:, :, None])[:, :, 0]
        while g.shape[0] < lin.shape[0]:       # weich wieder groß ziehen, über den Rand hinweg, damit die Kachel nahtlos bleibt
            g = np.repeat(np.repeat(g, 2, 0), 2, 1)
            g = (np.roll(g, 1, 0) + 2 * g + np.roll(g, -1, 0)) / 4
            g = (np.roll(g, 1, 1) + 2 * g + np.roll(g, -1, 1)) / 4
        lin = lin * ((g.mean() / np.maximum(g, .01)) ** eben)[:, :, None]
        m = lin.mean()
        lin = np.minimum(lin, m * 1.6)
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
        if relief != 1.:                   # flacheres Relief: Neigung dämpfen und wieder auf Länge 1 bringen
            v = nm * 2 - 1; v[:, :, :2] *= relief
            nm = v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-4) * .5 + .5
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
    kachel('putz', 'plastered_wall', 1.0, n=512, nn=512, hell=.82, eben=.6, relief=.5)                               # feiner Reibeputz, farblos: die Hausfarbe kommt von der Seite
    kachel('glatt', 'PaintedPlaster017', 1.4, n=512, nn=512, hell=.82, grau=.6, doppelt=True, eben=.6, relief=.45)     # glatt gestrichene Betonwand mit Haarrissen
    kachel('ziegel', 'clay_roof_tiles_03', 2.6, n=512, hell=.62, grau=.82, orm=True)          # flache Dachziegel, entfärbt: die Dachfarbe kommt aus den Regeln
    kachel('blech', 'box_profile_metal_sheet', 2.0, n=512, hell=.62, grau=.92, orm=True)      # Trapezblech, entfärbt
    kachel('flach', 'Concrete034', 3.6, n=512, hell=.62, orm=True, doppelt=True, eben=.6)     # Estrich des Flachdachs: ruhiger Beton, auffällige Flecken sähe man alle paar Meter wieder

# ---------- Regeln: Grundstellung (Spielart welt); die anderen Spielarten stehen unten ----------
WEISS = ['#f1eee6', '#ece8dc', '#e6e2d6', '#efe9d9', '#e9e4d4']                    # Weiß und gebrochenes Weiß
HELL = ['#e3dccb', '#dfd6b8', '#d9d6cc', '#d2d0c6', '#e6dcc4', '#d6cdb8', '#cfc8ba']   # Creme, Hellgrau, Sand
TON = ['#d9c7a8', '#cdb99a', '#c9b8a8', '#d6c3b0', '#bfb5a4', '#c2c8c0', '#b9c2c8', '#d8b89c', '#c9b49a', '#dcc9a0']   # gedeckte Töne: Ocker, Graugrün, Graublau, blasses Terrakotta
AKZENT = ['#3b3e44', '#e4e1d8', '#6b5140', '#56675c', '#62717d', '#7a5248', '#8b8f96', '#36404c', '#a8a49a']
ZIEGEL = ['#b58c78', '#a57c69', '#9a7a6a', '#8a766a', '#8c8a88', '#70747a', '#9f8d7e', '#7d7169']   # Terrakotta, Braun, Grau, Anthrazit
WETTER = {'abplatzen': 0, 'feucht': .28, 'algen': .16, 'flecken': .2, 'laufspuren': .38}
K.regeln = {
    'feld': [2.75, 3.4], 'geschoss': 2.8, 'erdgeschoss': 3.3, 'rand': .6,   # 3,3 und 2,8: zwischen 3 und 25 m bleibt kein Geschoss unter 2,3 m und kein Streifen über 2,7 m ohne Fenster, und 3 m je Geschoss (häufigste Angabe der Karte) ergeben die richtige Geschosszahl
    'wand': {'name': 'putz', 'kachel': 'putz', 'gewicht': 3, **WETTER},
    'waende': [{'name': 'glatt', 'kachel': 'glatt', 'gewicht': 2, **WETTER}],
    'farben': {'wand': WEISS + HELL + HELL + TON, 'akzent': AKZENT},
    'dach': {'form': 'walm', 'formen': [['walm', 3], ['sattel', 4]], 'neigung': 24, 'ueberstand': .45, 'ortgang': .25, 'kachel': 'ziegel', 'farbe': '#b87558', 'farben': ZIEGEL, 'kamine': 1.2},
    'haus': {'breite': [8, 16], 'traufsprung': 2.2},
    'balkon': .45, 'balkonGeschosse': [1, 2, 3, 4], 'edel': 0, 'band': .45, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': .4,
    'tueren': {'abstand': 12, 'mitte': .35, 'wand': 2.8}, 'hof': {'fenster': .92}, 'brandwand': {'farbe': '#bdb9b0'},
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

def backe_verbunden():
    """Backt alle Teile als EIN Netz statt Teil für Teil. Schneller (Blender richtet sonst je Teil und Durchgang die Szene neu ein) und sauberer: beim einzelnen
    Backen malt der Rand eines Teils über schon fertige Nachbarn im Atlas. Die Materialien rechnen im Raum des einzelnen Teils (Bildzeichen, Lüfter): das Abbild trägt diesen Ort je Ecke als Zahl mit"""
    einzeln = K._backe

    def flachmachen(me, name):
        """Fürs flache Fernbild: Vordach, Markise und Balkonplatte wären von vorn nur ein Brett auf der Wand und fallen weg. Vom Balkon bleibt das vordere Geländer, schmal vor der Tür. Loggien bleiben: ihre Brüstungen bilden selbst eine Wand"""
        if name.startswith('og_log') or name.startswith('anbau'):
            return
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me)
        weg = []
        for f in bm.faces:
            z = [-v.co.y for v in f.verts]
            if name == 'og_balkon' and min(z) > .80 and min(v.co.z for v in f.verts) > -.045:
                continue
            if max(z) > .42:
                weg.append(f)
        bmesh.ops.delete(bm, geom=weg, context='FACES')
        if name == 'og_balkon':
            for v in bm.verts:
                if -v.co.y > .80:
                    v.co.y += .80; v.co.x *= .56
        bm.to_mesh(me); bm.free()

    def backe(art, bild, proben, obs, aktiv=None, **kw):
        if len(obs) < 2:
            return einzeln(art, bild, proben, obs, aktiv=aktiv, **kw)
        for o in bpy.context.selected_objects:
            o.select_set(False)
        kopien = []
        for o in obs:
            c = o.copy(); c.data = o.data.copy(); K.sc.collection.objects.link(c); c.select_set(True); kopien.append(c)
            if aktiv is not None:
                flachmachen(c.data, {t.ob.name: t.name for t in K.teile}[o.name])
            co = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get('co', co)
            c.data.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
            o.hide_render = True
        bpy.context.view_layer.objects.active = kopien[0]
        bpy.ops.object.join()
        ein, um = bpy.context.view_layer.objects.active, []
        for m in K.mats.values():
            nt = m['mat'].node_tree
            for l in list(nt.links):
                if l.from_node.type == 'TEX_COORD' and l.from_socket.identifier == 'Object':
                    at = nt.nodes.get('LOKAL')
                    if not at:
                        at = nt.nodes.new('ShaderNodeAttribute'); at.name = 'LOKAL'; at.attribute_name = 'lokal'
                    von, zu = l.from_node.name, (l.to_node.name, list(l.to_node.inputs).index(l.to_socket))
                    nt.links.remove(l); nt.links.new(at.outputs['Vector'], nt.nodes[zu[0]].inputs[zu[1]]); um.append((nt, von, zu))
        try:
            einzeln(art, bild, proben, [ein], aktiv=aktiv, **kw)
        finally:
            for nt, von, zu in um:
                nt.links.new(nt.nodes[von].outputs['Object'], nt.nodes[zu[0]].inputs[zu[1]])
            me = ein.data
            bpy.data.objects.remove(ein); bpy.data.meshes.remove(me)
            for o in obs:
                o.hide_render = False
    maske = K._maske

    def breiter(*w):
        """Stäbe von Gittern und Geländern sind im flachen Bild kaum zwei Bildpunkte breit; auf halber Größe mischt sich ihre Akzentmaske mit der des Glases dahinter, und sie werden grau. Zwei Bildpunkte Zugabe halten sie farbig"""
        m = maske(*w); s = m > .8
        for _ in range(2):
            s = s | np.roll(s, 1, 0) | np.roll(s, -1, 0) | np.roll(s, 1, 1) | np.roll(s, -1, 1)
        m[s] = 1.
        return m
    K._maske = breiter
    K._backe = backe
    K.fertig(None)
    K._backe, K._maske = einzeln, maske


ALLE = os.path.join(K.aus, 'alle.json')    # der ganze Backlauf; liegt nur im Ausgabeordner und wird nicht ausgeliefert
if not NUR_REGELN:
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    backe_verbunden()
    os.replace(os.path.join(K.aus, 'welt.json'), ALLE)


# ---------- Spielarten: dieselben Teile und Bilder, andere Auswahl, Gewichte und Regeln ----------
def spielart(name, liste, regeln, kacheln):
    """liste: [(Teilname, {Angaben, die für diese Spielart anders sind; None löscht eine Angabe})]. Ein Teil darf mehrfach vorkommen (etwa als og und als Balkonachse)"""
    js = json.load(open(ALLE, encoding='utf-8'))
    for t in js['teile']:
        if t['rolle'] == 'lauf':
            t['kasten'][5] = 0.                # ein Lauf wird an freien Hausecken um seine Ausladung verlängert: das Vordach stünde sonst 85 cm über die Ecke hinaus in der Luft
        if t.get('art') in ('tuer', 'laden') and t['rolle'] == 'eg':
            # Der Kasten endet an der Öffnung (beim Putzrahmen an dessen Rand), nicht an Stufe, Vordach oder Schild: so läuft der Sockel der Seite bis an die Tür. Das flache Bild wird mitbeschnitten
            r = .11 if t['name'] == 'eg_tuer_alt' else 0.
            k, f, xs = t['kasten'], t['flach'], [q[0] for q in t['loch']]
            x0, x1, m = max(k[0], min(xs) - r), min(k[3], max(xs) + r), (f[2] - f[0]) / (k[3] - k[0])
            t['flach'] = [round(f[0] + (x0 - k[0]) * m, 5), f[1], round(f[2] - (k[3] - x1) * m, 5), f[3]]
            k[0], k[3] = round(x0, 3), round(x1, 3)
        if t['rolle'] in ('sockel', 'band', 'sims'):
            f = t['flach']                     # gereihte Stücke: der weiche Bildrand ergäbe an jedem Stoß einen hellen Haarstrich
            t['flach'] = [round(f[0] + .003, 5), round(f[1] + (.0015 if t['rolle'] == 'sockel' else 0), 5), round(f[2] - .003, 5), f[3]]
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
mit_ = lambda teil, **anders: (teil[0], {**teil[1], **anders})
ALU, PVC, KLEIN = ['og_alu', 'og_alu_rollo', 'og_alu_gitter'], ['og_pvc', 'og_pvc_halb', 'og_pvc_zu'], ['og_klein', 'og_klein_gitter']
LOGGIA = [T_('og_log_a'), T_('og_log_voll'), T_('og_log_glas')]
RG = K.regeln
FREI = T_('og_alu', rolle='eg', art='fenster', sitz=.95, gewicht=2, familie=None)   # Erdgeschossfenster ohne Gitter
FREI_P = T_('og_pvc_halb', rolle='eg', art='fenster', sitz=.95, gewicht=1.6, familie=None)
TUEREN = [T_('eg_tuer'), T_('eg_tuer_glatt'), T_('eg_tuer_alt'), T_('eg_tuer_glas')]
BLENDE = lambda an: T_('anbau_blende', anteil=an)
LAEDEN = lambda zu, zu_b, cafe, apo, friseur, kleider, auf: GEW(eg_laden_zu=zu, eg_laden_zu_b=zu_b, eg_laden=cafe, eg_laden_b=apo, eg_laden_c=friseur, eg_laden_d=kleider, eg_laden_auf=auf)
FLACH = {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'flach', 'farbe': '#8c8a88', 'farben': ['#8c8a88', '#77777a', '#9a968e', '#6c6a68'], 'kamine': 2., 'attika': ATT, 'blech': 1}   # blech: der ruhige Dachton ohne Ziegelraster und Flechten

STADT = [*map(T_, ALU), *map(T_, PVC), T_('og_klein', bis=3), T_('og_klein_gitter', bis=3), T_('og_balkon'),
         *TUEREN, T_('eg_fenster', gewicht=2.6), FREI, FREI_P, *LAEDEN(.7, .5, .8, .5, .7, .7, .8), T_('eg_garage', gewicht=.3, bis=2),
         T_('sockel'), T_('band'), T_('lauf_vordach', anteil=.10), T_('anbau_klima', anteil=.06, ab=3), BLENDE(.10)]
spielart('welt', [*STADT, T_('sims_putz'), T_('anbau_fallrohr'), *GEW(dach_kamin=3, dach_solar=.8, dach_fenster=.6, dach_schuessel=.8)], RG, ['putz', 'glatt', 'ziegel'])
spielart('welt_flach', [*STADT, *LOGGIA, T_('sims'), T_('anbau_fallrohr', anteil=.12), *GEW(dach_haus=1.8, dach_klima=1.2, dach_schuessel=1.2, dach_tank=.3)], mit(RG, dach=FLACH, rand=1.15, balkon=.35), ['putz', 'glatt', 'flach'])

spielart('welt_dorf', [T_('og_klein', gewicht=4), T_('og_klein_gitter', gewicht=1), *map(T_, PVC), T_('og_alu'), T_('og_alu_rollo'), T_('og_balkon'),
                       *[mit_(t, bis=None) for t in TUEREN[:3]], T_('eg_fenster', gewicht=1.), FREI, FREI_P, T_('og_klein', rolle='eg', art='fenster', sitz=1.2, gewicht=3, familie=None), T_('eg_garage', gewicht=1., bis=None), T_('eg_laden', gewicht=.1), T_('eg_laden_auf', gewicht=.1),
                       T_('sims_putz'), T_('sockel'), T_('band'), T_('anbau_fallrohr'),
                       *GEW(dach_kamin=3, dach_solar=.9, dach_fenster=.7, dach_schuessel=.8),
                       ], mit(RG,
    feld=[2.75, 3.8], erdgeschoss=3.2, rand=.8,      # 10 cm niedriger als sonst: so bekommt schon eine Wand von 4,75 m zwei Geschosse
    wand={'name': 'putz', 'kachel': 'putz', **WETTER, 'laufspuren': .28}, waende=[],
    farben={'wand': WEISS + HELL + TON + TON, 'akzent': AKZENT},
    dach={'form': 'walm', 'formen': [['walm', 3], ['sattel', 3], ['giebel', 1.5]], 'neigung': 30, 'ueberstand': .5, 'ortgang': .3, 'kachel': 'ziegel', 'farbe': '#b87558', 'farben': ZIEGEL, 'kamine': .9},
    haus={'breite': [9, 16], 'traufsprung': 1.0}, balkon=.22, balkonGeschosse=[1], band=.15, baender='eg', symmetrie=.5,
    tueren={'abstand': 16, 'mitte': .4, 'wand': 2.8}), ['putz', 'ziegel'])

spielart('welt_block', [*LOGGIA, *map(T_, ALU), *map(T_, PVC), T_('og_log_a', balkon=1, familie=None, gewicht=2, ab=None), T_('og_log_glas', balkon=1, familie=None, gewicht=1.2, ab=None),
                        T_('eg_tuer_glas', ab=None), T_('eg_tuer_glatt', gewicht=.7, bis=None), T_('eg_tuer_alt', gewicht=.35, bis=None), T_('eg_fenster', gewicht=3.4), mit_(FREI, gewicht=3), FREI_P, *LAEDEN(.2, .15, .3, .25, .3, .25, .2), T_('eg_garage', gewicht=.25, bis=None),
                        T_('sims'), T_('sockel'), T_('band'), T_('lauf_vordach', anteil=.08),
                        *GEW(dach_haus=1, dach_klima=2, dach_schuessel=1.6, dach_tank=.3),
                        T_('anbau_klima', anteil=.12), BLENDE(.06), T_('anbau_fallrohr', anteil=.12)], mit(RG,
    feld=[2.8, 3.4], rand=1.15,            # so weit von der Ecke, dass zwei Loggien in einem Winkel nicht ineinander stecken
    wand={'name': 'glatt', 'kachel': 'glatt', 'gewicht': 3, **WETTER, 'flecken': .24, 'laufspuren': .5}, waende=[{'name': 'putz', 'kachel': 'putz', 'gewicht': 2, **WETTER}],
    farben={'wand': WEISS + HELL + HELL + ['#cfc8ba', '#c8c6c0', '#d6cdb8', '#c9b8a8', '#bfc4c4'], 'akzent': ['#e9e6de', '#d9d6cc', '#b9bdc0', '#8f9aa3', '#c4b094', '#ab8a78', '#93a08f', '#a3b2bd', '#d2c7a0', '#6f7378']},
    dach=mit(FLACH, kamine=2),
    haus={'breite': [18, 30], 'traufsprung': 0}, balkon=.75, balkonGeschosse=list(range(1, 15)), band=.5, baender='alle', symmetrie=.6,
    tueren={'abstand': 20, 'mitte': .3, 'wand': 3.2}, hof={'fenster': .95}), ['glatt', 'putz', 'flach'])

spielart('welt_warm', [T_('og_alu', gewicht=2.5), T_('og_alu_rollo', gewicht=2.5), T_('og_alu_gitter', gewicht=1.5), T_('og_pvc', gewicht=2), T_('og_pvc_halb', gewicht=3), T_('og_pvc_zu', gewicht=2.5),
                       T_('og_klein', bis=3), T_('og_klein_gitter', bis=3, gewicht=2.5), *LOGGIA, T_('og_balkon'),
                       *TUEREN, T_('eg_fenster', gewicht=4), FREI, *LAEDEN(.9, .7, .7, .5, .7, .7, 1.8), T_('eg_garage', gewicht=.4, bis=2),
                       T_('sims'), T_('sockel'), T_('band'), T_('lauf_vordach', anteil=.18),
                       *GEW(dach_tank=3, dach_therme=2.5, dach_haus=1.6, dach_schuessel=2, dach_klima=.8),
                       T_('anbau_klima', anteil=.2, ab=3), BLENDE(.45), T_('anbau_fallrohr', anteil=.12)], mit(RG,
    rand=1.15,
    wand={'name': 'glatt', 'kachel': 'glatt', 'gewicht': 3, 'abplatzen': 0, 'feucht': .2, 'algen': .04, 'flecken': .24, 'laufspuren': .45},
    waende=[{'name': 'putz', 'kachel': 'putz', 'gewicht': 2, 'abplatzen': 0, 'feucht': .2, 'algen': .04, 'flecken': .22, 'laufspuren': .42}],
    farben={'wand': WEISS + WEISS + ['#f3efe2', '#efe6cf', '#ecdfc2', '#f0e2d0', '#e9d9bd', '#e6dccb', '#ead2bc', '#dfe3da', '#f1e3b8'], 'akzent': ['#e4e1d8', '#3b3e44', '#6b4a36', '#5a7d8a', '#4f7566', '#8b8f96', '#96654c', '#456a8a']},
    dach={'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'flach', 'farbe': '#c4c0b6', 'farben': ['#c4c0b6', '#b8b4ab', '#cdc9c0', '#aeaba4', '#c0b8a9'], 'kamine': 2.2, 'attika': .6, 'blech': 1},
    balkon=.6, band=.7, symmetrie=.3), ['glatt', 'putz', 'flach'])

spielart('welt_kalt', [T_('og_pvc', gewicht=5), T_('og_pvc_halb', gewicht=1), T_('og_pvc_zu', gewicht=.4), T_('og_klein', gewicht=4), T_('og_klein_gitter', gewicht=.3), T_('og_alu', gewicht=3), T_('og_alu_rollo', gewicht=.6), T_('og_balkon'),
                       *TUEREN, T_('eg_fenster', gewicht=1), FREI, FREI_P, T_('og_klein', rolle='eg', art='fenster', sitz=1.2, gewicht=4, familie=None), *LAEDEN(.25, .2, .6, .4, .5, .5, .001), T_('eg_garage', gewicht=.8, bis=2),
                       T_('sims_putz'), T_('sockel'), T_('band'), T_('anbau_fallrohr'),
                       *GEW(dach_kamin=4, dach_fenster=1.6, dach_schuessel=.5, dach_solar=.3),
                       ], mit(RG,
    geschoss=2.6, erdgeschoss=3.1, rand=.7,      # niedrige Geschosse halten warm; mit 2,8 m blieb bei 4,5 m Wandhöhe ein hohes leeres Stück
    wand={'name': 'putz', 'kachel': 'putz', 'gewicht': 3, 'abplatzen': 0, 'feucht': .36, 'algen': .2, 'flecken': .2, 'laufspuren': .35},
    waende=[{'name': 'glatt', 'kachel': 'glatt', 'gewicht': 1, 'abplatzen': 0, 'feucht': .36, 'algen': .2, 'flecken': .22, 'laufspuren': .4}],
    farben={'wand': WEISS + HELL + ['#d9c9a0', '#c9b79a', '#b9c0c4', '#c4c9bc', '#c2a48c', '#a9b4bc', '#d2c6a4', '#b7a894', '#cdb7a4'], 'akzent': ['#e4e1d8', '#e4e1d8', '#3b3e44', '#5a4030', '#4a5f52', '#51616e', '#6c453d']},
    dach={'form': 'sattel', 'formen': [['sattel', 5], ['giebel', 2], ['walm', 1]], 'neigung': 42, 'ueberstand': .5, 'ortgang': .35, 'kachel': 'blech', 'farbe': '#5d6266', 'farben': ['#5d6266', '#4a4e54', '#6b5148', '#525b55', '#74483f', '#707478', '#3d3f44'], 'kamine': 1.5, 'blech': 1},
    haus={'breite': [8, 16], 'traufsprung': 1.4}, balkon=.25, balkonGeschosse=[1, 2, 3], band=.2, baender='eg', symmetrie=.5), ['putz', 'glatt', 'blech'])

# ---------- Vorschau ----------
if len(a) > 2 and not NUR_REGELN:
    for t in K.teile:
        if t.rolle == 'lauf':
            t.rolle = 'aus'
    K.vorschau(a[2], reihen=[['eg_laden_zu', 'eg_tuer', 'eg_laden', 'eg_laden_c', 'eg_laden_auf', 'eg_tuer_glas', 'eg_laden_b'], ['og_alu', 'eg_tuer_glatt', 'og_pvc_halb', 'og_balkon', 'og_klein', 'og_log_a', 'og_log_voll'],
                             ['og_alu_rollo', 'og_alu_gitter', 'og_pvc', 'og_pvc_zu', 'eg_laden_d', 'eg_tuer_alt', 'eg_laden_zu_b']], wand=(.78, .70, .52), akzent=(.10, .20, .30), feld=3.0)
