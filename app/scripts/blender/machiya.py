# Bausatz Machiya: altes Kyoto, Nara, Kanazawa. Niedrige dunkle Holzfronten mit Gittern (Koshi), Vordach aus Kawara über dem Erdgeschoss,
# darüber Lehmputz mit Mushiko-Fenstern oder die durchgehende Brüstung der Teehäuser mit Bambusrollos, Noren, Bambusschürzen, Traufe mit sichtbaren Sparren.
# Dazu zwei Nebensätze aus demselben Atlas: machiya_kura (weißes Lagerhaus mit Namako-Sockel) und machiya_mauer (Tempelmauer mit Ziegelkrone und Tor).
# Aufruf: blender -b --factory-startup -P machiya.py -- <Texturensammlung> <Ausgabeordner>
# Umgebung: RAMPE_SCHNELL=1 halbe Auflösung, RAMPE_KAWARA=1 Dachkachel neu backen, MACHIYA_BOGEN=1 nur den Schilderbogen malen
import math, os, sys, json, shutil, random
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import japan_hilfen as jh   # vor dem ersten Bausatz: Packen und Backen laufen über die Hülle
import rampe
from rampe import Bausatz, argumente, bogen, lade, schreibe, pixel, nach_srgb, halb, schreibe_glb

R = math.radians
a = argumente()
os.makedirs(a[1], exist_ok=True)

# ---------- Schilderbogen: Noren, Ladenschilder, Namensschilder, Laternen, Auslagen ----------
NB, NH = 1.58, 1.16     # Noren: Breite und Höhe
TFB, TFH = 1.30, .36    # Ladenschild über dem Sturz
NAMEN = ['山本', '田中', '中村', '木村', '井上', '小林', '松本', '西村']
NOREN = [   # Grund, Farbe der Schrift, Aufschrift oder Zeichen, Schriftgröße
    ('#2c3b5e', '#e9e4d3', '茶', .40, 'ring'), ('#ddd6c3', '#2a3558', 'そば', .42, ''), ('#a9572d', '#efe6d2', 'tomoe', .30, ''), ('#5e6a3b', '#ece6d2', '抹茶', .40, ''),
    ('#6f2b2d', '#eee3cf', '甘味', .40, ''), ('#4b3a55', '#e6dccb', '呉服', .40, ''), ('#35353b', '#e2ddd0', '酒', .40, 'ring'), ('#5d8790', '#f0ece0', '京料理', .36, '')]
TAFELN = {'a1': ('陶器', '#3a2b20', '#d2ab55'), 'a2': ('清水焼', '#b08a5e', '#1d1714'), 'b1': ('和菓子', '#b8946a', '#231a15'), 'b2': ('八ツ橋', '#40302a', '#e4d6b4'),
          'c1': ('扇子', '#5a3a28', '#e8d9b0'), 'c2': ('和雑貨', '#a88660', '#1f1814'), 'd1': ('お茶', '#4a5a34', '#ece4c8'), 'd2': ('宇治茶', '#ac8a62', '#22301c')}


def male_bogen(pfad):
    sd = os.path.join(a[0], 'schrift')
    B = jh.Bogen(pfad, {'pinsel': os.path.join(sd, 'YujiSyuku-Regular.ttf'), 'maru': os.path.join(sd, 'KosugiMaru-Regular.ttf')}, seite=6., px=2048 if os.environ.get('RAMPE_SCHNELL') else 4096)
    rnd = random.Random(5)
    for i, (grund, farbe, was, g, art) in enumerate(NOREN):
        B.feld('noren%d' % (i + 1), NB, NH, grund)
        if i in (1, 5):
            B.recht(-.02, .05, NB + .04, .05, farbe)
        if was == 'tomoe':
            B.kreis(NB / 2, NH * .47, g * 1.15, farbe, g * 1.05, 60)
            B.tomoe(NB / 2, NH * .47, g * .95, farbe)
        else:
            if art == 'ring':
                B.kreis(NB / 2, NH * .47, .36, farbe, .318, 60)
            n = len(was)
            for j, z in enumerate(was):      # die Zeichen sitzen auf den Bahnen, nicht auf den Schlitzen
                B.text(z, NB / 2 + (j - (n - 1) / 2) * (.42 if n == 3 else .56), NH * .47, g, farbe, 'pinsel', .012)
    for key, (wort, grund, farbe) in TAFELN.items():
        B.feld('tafel_' + key, TFB, TFH, grund)
        B.recht(.02, .02, TFB - .04, .012, farbe)
        B.recht(.02, TFH - .032, TFB - .04, .012, farbe)
        n = len(wort)
        for j, z in enumerate(wort):
            B.text(z, TFB / 2 + (j - (n - 1) / 2) * (.34 if n > 2 else .44), TFH / 2, .27, farbe, 'pinsel', .012)
    for i, n in enumerate(NAMEN):
        B.feld('name%d' % (i + 1), .10, .27, '#d9c49a' if i % 3 else '#e9e4d6')
        B.text(n, .05, .135, .088, '#1b1613', 'pinsel', .014, senkrecht=True, zeile=1.15)
    B.feld('lat_w', .26, .29, '#e6dcc0')
    B.tomoe(.13, .15, .085, '#1d1815')
    B.recht(-.02, .235, .30, .02, '#a32a20')
    B.recht(-.02, .035, .30, .02, '#a32a20')
    B.feld('lat_r', .26, .29, '#a8281c')
    B.text('酒', .13, .15, .17, '#16110f', 'pinsel', .014)
    # Süßigkeiten in Reihen auf Papier, dazwischen Preiszettel ohne lesbare Zahlen
    for name, farben in (('suess1', ['#e7b9bd', '#dfe2c4', '#f0e6cf', '#c9a06a', '#93a468', '#d98c86']), ('suess2', ['#6d4a33', '#e9dfc8', '#8b2f33', '#c7b27a', '#f1ebdd', '#4d5a34'])):
        B.feld(name, 1.7, .34, '#b9905e')
        for i in range(9):
            x, f = .03 + i * .186, farben[(i * 5 + 1) % len(farben)]
            B.recht(x, .03, .168, .22, '#2b211b' if name == 'suess2' else '#efe7d4')
            for p in range(3):
                for q in range(4):
                    B.kreis(x + .03 + p * .054, .055 + q * .056, .022, f, n=12)
            B.recht(x + .045, .265, .08, .055, '#f3efe4')
            B.recht(x + .058, .285, .05, .006, '#4a4038')
            B.recht(x + .058, .300, .035, .006, '#4a4038')
    # Teller, Fächer, Tücher
    B.feld('teller', .3, .3, '#e8e6dd')
    for r, i_ in ((.145, .132), (.105, .098), (.05, .0)):
        B.kreis(.15, .15, r, '#33508a', i_, 40)
    B.feld('teller2', .3, .3, '#7f9a82')
    B.kreis(.15, .15, .10, '#5e7a64', .085, 40)
    for name, grund, muster in (('faecher1', '#b33a34', '#e6c25a'), ('faecher2', '#e9e2d0', '#3f6a94'), ('faecher3', '#3c3357', '#d9b45c')):
        B.feld(name, .56, .32, grund)
        for i in range(7):
            B.kreis(.06 + i * .075, .20 + .05 * math.sin(i * 2.1), .026, muster, n=12)
        B.recht(-.02, .0, .60, .02, muster)
    for name, grund, muster in (('tuch1', '#2f4470', '#e8e2d0'), ('tuch2', '#e4dcc8', '#a03a35'), ('tuch3', '#6d7f52', '#ece4cc')):
        B.feld(name, .34, .84, grund)
        for i in range(5):
            for j in range(12):
                if name == 'tuch1':
                    B.kreis(.04 + i * .075 + (j % 2) * .037, .04 + j * .072, .036, muster, .028, 16)
                elif name == 'tuch2':
                    B.vieleck([(.05 + i * .068, .02 + j * .07), (.075 + i * .068, .055 + j * .07), (.05 + i * .068, .09 + j * .07), (.025 + i * .068, .055 + j * .07)], muster)
                else:
                    B.recht(.02 + i * .068, .0, .02, .84, muster)
    return B.render()


BOGEN = os.path.join(a[1], '_bogen_machiya.png')
FELD, BS = male_bogen(BOGEN)
if os.environ.get('MACHIYA_BOGEN'):
    sys.exit(0)

K = Bausatz('machiya', a[0], a[1])
K.sc.world.light_settings.distance = .7
druck = jh.Druck(K, BOGEN, FELD, BS)

PX = .265            # Breite einer Ziegelbahn
NZ = 8               # Bahnen je Stück
ZB = NZ * PX         # Länge eines Vordach- und Traufstücks, zugleich Kantenlänge der Dachkachel
RL = ZB / 9          # sichtbare Länge einer Ziegelreihe
BW, HE = 1.92, 3.1   # Entwurfsmaß eines Erdgeschossfeldes
X, PF = BW / 2, .055 # halbe Feldbreite, halbe Pfostenbreite
NEIG = 24            # Neigung von Vordach und Dach
TN = math.tan(R(NEIG))
UE = .65             # Dachüberstand


# ---------- eigene Hilfen: Abwicklung ohne Verzerrung, gleiche Flächen im ganzen Bausatz auf demselben Platz ----------


def Q(b, p, mat, key=None):
    """Ebenes Vieleck mit eigener Abwicklung; gleicher key und gleiche Form = gleicher Platz im Atlas, auch über Teile hinweg"""
    uv = jh.eben(p, 0.)
    if key is None:
        o = b._insel()
    else:
        k = (key, mat, tuple(round(c, 3) for q in uv for c in q))
        o = jh.platz(b, k)
    b.flaeche([tuple(q) for q in p], mat, [(o + u, v) for u, v in uv])


def vorn(b, x0, y0, x1, y1, z, mat, key=None):
    Q(b, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, key)


def beid(b, p, mat, key=None):
    """Dünnes Blatt mit Vorder- und Rückseite (3 mm Abstand, damit rampe die Seiten nicht zusammenlegt)"""
    Q(b, p, mat, key)
    n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))
    n = n / (np.linalg.norm(n) or 1) * .0015
    Q(b, [tuple(np.subtract(q, n)) for q in p[::-1]], mat, key and key + 'r')


def leiste(b, x, w, y0, y1, z0, z1, mat, key, seiten=True, mat_s=None):
    """Senkrechter Stab: Vorderseite und beide Flanken"""
    vorn(b, x - w / 2, y0, x + w / 2, y1, z1, mat, key)
    if seiten:
        ms = mat_s or mat
        Q(b, [(x + w / 2, y0, z1), (x + w / 2, y0, z0), (x + w / 2, y1, z0), (x + w / 2, y1, z1)], ms, key + '_s')
        Q(b, [(x - w / 2, y0, z0), (x - w / 2, y0, z1), (x - w / 2, y1, z1), (x - w / 2, y1, z0)], ms, key + '_s')


def staebe(b, x0, x1, w, schritt, y0, y1, z0, z1, mat, key, seiten=True, mat_s=None):
    n = int((x1 - x0 - w) / schritt) + 1
    s = (x0 + x1) / 2 - (n - 1) * schritt / 2
    for i in range(n):
        leiste(b, s + i * schritt, w, y0, y1, z0, z1, mat, key, seiten, mat_s)
    return n


def rundeck(w, h, r, seg=3):
    p = []
    for cx, cy, a0 in ((w / 2 - r, r, -90), (w / 2 - r, h - r, 0), (-w / 2 + r, h - r, 90), (-w / 2 + r, r, 180)):
        for i in range(seg + 1):
            t = R(a0 + 90 * i / seg)
            p.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return p


# ---------- eigene Materialien ----------
def bild(k, tex, karte, breite, daten=False, quer=False):
    p = K._tex(tex, karte)
    if not p:
        return None
    out = k.bild(p, breite, daten)
    if quer:   # Maserung waagrecht: das Foto um die Wandnormale drehen
        out.node.inputs[0].links[0].from_node.inputs['Rotation'].default_value = (0, math.pi / 2, 0)
    return out


def holz(name, tex='rough_wood', breite=.6, grund=.40, spritz=0., silber=.65, quer=False, bretter=0., dichte=1., tint='akzent', farbe=None):
    """Altes dunkles Holz, farblos gebacken (die Holzfarbe des Hauses kommt von der Seite). Verwitterte Stellen sind heller und kühler: mit braunem Ton
    malgenommen ergibt das Silbergrau. spritz: bis zu dieser Höhe bleicht Spritzwasser das Holz aus"""
    k = K._neu(name, tint, dichte)
    c = bild(k, tex, 'color', breite, quer=quer)
    m = K._mittel(tex)
    c = k.farbmal(c, tuple(float(grund / max(x, .02)) for x in m))
    r0 = bild(k, tex, 'rough', breite, True, quer)
    r = k.spanne(k.grau(r0), 0, 1, .62, .92) if r0 is not None else .8
    hoehe = None
    if bretter:
        fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, bretter)), .5)), .46, .5, 1, 0)
        c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, .3, 1)] * 3))
        hoehe = k.mal(fuge, .008)
    w = k.plus(k.mal(k.rauschen(1.3, 3, versatz=21.), .5), k.mal(k.rauschen(5, 3, sx=1, sy=.1, versatz=23.), .5))
    if spritz:
        w = k.plus(w, k.spanne(k.y, .12, spritz, .5, 0, weich=True))
    w = k.mal(k.spanne(w, .45, .8, 0, silber, weich=True), k.spanne(k.ritzen(.2), .5, .95, .25, 1.))
    c = k.mix(w, c, k.farbmal(c, (1.25, 1.85, 2.4)))
    if farbe:
        c = k.farbmal(c, farbe)
    c, r, nrm = K._altern(k, c, r, .6, .12, .2, 0, (.05, .045, .04), .003, .45, (.55, .72, .9) if not farbe else (.5, .45, .38))
    if hoehe is not None:
        nrm = k.relief(hoehe, 1., 1., nrm)
    d = bild(k, tex, 'disp', breite, True, quer)
    if d is not None:
        nrm = k.relief(k.grau(d), .8, .006, nrm)
    k.fertig(c, r, nrm)
    return name


def ziegelton(k, sp, rh, stirn):
    """Farbe geräucherter Kawara (Ibushi): silbergrau, jeder Ziegel nur wenig anders. sp, rh: Nummer von Bahn und Reihe; stirn: 0 oben bis 1 an der eigenen Stirn"""
    wn = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(wn.inputs['Vector'], k.vek(sp, rh, 0.))
    ton = k.spanne(wn.outputs['Value'], 0, 1, .92, 1.08)      # größere Sprünge ergäben dunkle Einzelziegel, die sich alle zwei Meter wiederholen
    c = k.farbmal((.370, .371, .374), k.vek(ton, ton, ton))
    fein = k.spanne(k.rauschen(55, 2, versatz=31.), .2, .8, .92, 1.07)
    c = k.farbmal(c, k.vek(fein, fein, fein))
    c = k.mix(k.spanne(stirn, .9, 1., 0, .25), c, (.46, .46, .46))
    return c, k.spanne(ton, .92, 1.08, .52, .40)


def kawara(name, winkel):
    """Ziegel für Vordach und Traufe: die Welle ist Form, die Reihen kommen aus dem Bild (Schatten unter der Stirn, Stufe im Relief)"""
    k = K._neu(name, None, 1.)
    s = k.plus(k.mal(k.z, math.cos(R(winkel))), k.mal(k.y, -math.sin(R(winkel))))   # Weg die Schräge hinab
    reihe = k.math('DIVIDE', s, RL)
    fr = k.math('FRACT', reihe)
    c, r = ziegelton(k, k.math('FLOOR', k.math('DIVIDE', k.x, PX)), k.math('FLOOR', reihe), fr)
    c = k.farbmal(c, k.vek(*[k.spanne(fr, 0, .13, .42, 1., weich=True)] * 3))
    c, r, nrm = K._altern(k, c, r, .35, .03, .1, 0, (.05, .05, .05), .004, 0, None)
    nrm = k.relief(k.mal(fr, .02), 1., 1., nrm)
    k.fertig(c, r, nrm)
    return name


def noshi(name, hoch):
    """Firstziegel: hoch > 0 flache Lagen (Noshigawara) dieser Höhe, im Verband versetzt; hoch = 0 runder Deckziegel, nur Stöße alle 27 cm mit hellem Kragen"""
    k = K._neu(name, None, 1.)
    if hoch:
        lage = k.math('DIVIDE', k.plus(k.y, .15), hoch)
        nr, fl = k.math('FLOOR', lage), k.math('FRACT', lage)
        u = k.plus(k.math('DIVIDE', k.x, .27), k.mal(k.math('WRAP', nr, 2, 0), .5))
    else:
        u = k.math('DIVIDE', k.x, .27)
        nr, fl = k.math('FLOOR', u), k.math('FRACT', u)
    fu = k.math('FRACT', u)
    c, r = ziegelton(k, k.math('FLOOR', u), nr, fl)
    f = k.spanne(k.math('MINIMUM', fu, k.math('SUBTRACT', 1., fu)), 0, .014, .5, 1.)     # Stoßfuge
    if hoch:
        f = k.mal(f, k.spanne(fl, 0, .2, .4, 1., weich=True))                              # Schatten unter der Lage darüber
    c = k.farbmal(c, k.vek(f, f, f))
    c, r, nrm = K._altern(k, c, r, .35, .03, .1, 0, (.05, .05, .05), .004, 0, None)
    k.fertig(c, r, k.relief(k.mal(f, .006), 1., 1., nrm))
    return name


KNR, KNX = .047, .83   # Halbmesser der Traufscheibe, ihre Mitte in der Bahn


def knauf(name, cy):
    """Schauseite der runden Traufziegel: erhabener Rand, darin das Dreierwirbel-Zeichen (Tomoe)"""
    k = K._neu(name, None, 1.6)
    u = k.mal(k.math('SUBTRACT', k.math('FRACT', k.plus(k.math('DIVIDE', k.x, PX), .5 - KNX)), .5), PX)
    v = k.math('SUBTRACT', k.y, cy)
    r = k.math('SQRT', k.plus(k.mal(u, u), k.mal(v, v)))
    rand = k.spanne(r, KNR * .74, KNR * .80, 0, 1)
    w = k.plus(k.math('DIVIDE', k.math('ARCTAN2', v, u), 2 * math.pi / 3), k.math('MULTIPLY', k.math('DIVIDE', r, KNR), .55))
    tropfen = k.mal(k.spanne(k.math('FRACT', k.plus(w, 9.)), .30, .42, 1, 0), k.mal(k.spanne(r, KNR * .10, KNR * .18, 0, 1), k.spanne(r, KNR * .58, KNR * .66, 1, 0)))
    h = k.math('MAXIMUM', rand, tropfen)
    c = k.mix(h, (.085, .09, .095), (.20, .21, .22))
    k.fertig(c, .5, k.relief(k.mal(h, .006), 1., 1.))
    return name


def papier(name):
    """Shoji hinter dem Gitter: mattes Papier mit dunklem Leistenraster"""
    k = K._neu(name, None, .4)
    gx = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .15)), .5)), .44, .5, 0, 1)
    gy = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .27)), .5)), .47, .5, 0, 1)
    c = k.mix(k.math('MAXIMUM', gx, gy), (.46, .43, .36), (.04, .033, .027))
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(1.2, 2, versatz=41.), .3, .7, .75, 1.)] * 3))
    k.fertig(c, .9, None)
    return name


def sudare(name):
    """Bambusrollo: feine waagrechte Halme, senkrechte Bindefäden"""
    k = K._neu(name, None, 1.)
    halm = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .018)), .5)), .22, .5, 1., .5)
    faden = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .24)), .5)), .465, .5, 1., .3)
    c = k.farbmal((.40, .31, .15), k.vek(*[k.mal(halm, faden)] * 3))
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.5, 3, sx=.15, sy=1, versatz=61.), .3, .7, .78, 1.12)] * 3))
    c, r, nrm = K._altern(k, c, .8, .4, .1, .15, 0, (.10, .085, .07), 0, 0, None)
    nrm = k.relief(k.mal(halm, .003), 1., 1., nrm)
    k.fertig(c, r, nrm)
    return name


def bambus(name):
    """Inuyarai: gebogene gespaltene Bambusstreifen, grau verwittert, von drei dunklen Latten gehalten"""
    k = K._neu(name, None, 1.)
    mitte = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .034)), .5))
    rund = k.spanne(mitte, .28, .5, 1., .3)
    c = k.mix(k.spanne(k.rauschen(3, 3, sx=1, sy=.2, versatz=71.), .35, .7), (.225, .172, .125), (.168, .152, .125))
    c = k.farbmal(c, k.vek(rund, rund, rund))
    for yb in (.50, .28, .07):
        c = k.mix(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.y, yb)), .016, .022, 1, 0), c, (.085, .060, .042))
    c, r, nrm = K._altern(k, c, .55, .6, .1, .2, .5, (.06, .055, .045), 0, 0, None)
    nrm = k.relief(k.mal(k.spanne(mitte, 0, .5, 1, 0), .007), 1., 1., nrm)
    k.fertig(c, r, nrm)
    return name


NA = .29   # Raster der Namako-Platten samt Fuge


def namako(name):
    """Namako-Wand: schwarze Platten auf der Spitze, dazwischen weiße gewölbte Putzwülste"""
    k = K._neu(name, None, 1.)
    A = NA * math.sqrt(2)
    u, v = k.math('DIVIDE', k.plus(k.x, k.y), A), k.math('DIVIDE', k.math('SUBTRACT', k.x, k.y), A)
    e = k.math('MAXIMUM', k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', u), .5)), k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', v), .5)))
    fuge = k.spanne(e, .405, .425, 0, 1)
    wn = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(wn.inputs['Vector'], k.vek(k.math('FLOOR', u), k.math('FLOOR', v), 0.))
    ton = k.spanne(wn.outputs['Value'], 0, 1, .7, 1.3)
    c = k.mix(fuge, k.farbmal((.04, .042, .048), k.vek(ton, ton, ton)), (.70, .69, .64))
    c, r, nrm = K._altern(k, c, k.spanne(fuge, 0, 1, .42, .85), .1, 0, 0, 0, (.10, .085, .07), .003, 0, None)   # ohne Flecken: jeder läge in jedem Stück an derselben Stelle und bräche an der Fuge ab. Die runde Kante muss sein, sonst ist das gebackene Relief über die ganze Platte verbogen
    nrm = k.relief(k.mal(k.spanne(e, .405, .5, 0, 1, weich=True), .014), 1., 1., nrm)
    k.fertig(c, r, nrm)
    return name


def laterne(name, feld):
    """Papierlaterne: Papier über Bambusreifen mit aufgemaltem Zeichen"""
    k = K._neu(name, None, 1.)
    rip = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .026)), .5)), .3, .5, 1., .78)
    c = k.farbmal(druck.farbe(k, feld, k.spanne(k.x, -.13, .13, 0, 1), k.spanne(k.y, -.40, -.13, 0, 1)), k.vek(rip, rip, rip))
    c, r, nrm = K._altern(k, c, .8, .3, .05, .08, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, k.relief(k.mal(rip, .003), 1., 1., nrm))
    return name


def stoff(name, farbe):
    """Einfarbiger Stoff der kurzen Behänge und Stoffballen"""
    k = K._neu(name, None, .8)
    m = K._mittel('Fabric062')
    c = k.farbmal(k.farbmal(bild(k, 'Fabric062', 'color', .4), tuple(float(1 / max(x, .02)) for x in m)), farbe)
    f = k.spanne(k.rauschen(5, 2, sx=1, sy=.08, versatz=51.), .3, .7, .72, 1.05)
    c, r, nrm = K._altern(k, k.farbmal(c, k.vek(f, f, f)), .9, .25, .06, .08, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, nrm)
    return name


def blatt(name, farbe):
    """Laub: hellere Mittelrippe wäre auf diese Größe unsichtbar, wichtig sind Farbunterschiede von Blatt zu Blatt und der helle Rücken zur Sonne"""
    k = K._neu(name, None, .8)
    f = k.spanne(k.rauschen(14, 2, versatz=81.), .25, .75, .65, 1.45)
    c = k.farbmal(farbe, k.vek(f, k.mal(f, 1.02), k.mal(f, .9)))
    k.fertig(c, .5, None)
    return name


holz('holz', spritz=1.15, grund=.36, silber=.42)
holz('holz_s', spritz=1.15, grund=.36, silber=.42, dichte=.5)                         # Flanken der Gitterstäbe
holz('holz_q', quer=True, grund=.34, silber=.36)                                   # liegende Balken, Sparren
holz('holz_o', grund=.36, silber=.36)                                   # Holz im Obergeschoss
holz('bretter', 'weathered_planks', 2.0, spritz=1.0, grund=.40, silber=.45, dichte=.7)
holz('naturholz', 'weathered_planks', 1.2, tint=None, grund=.34, silber=.4, farbe=(1., .74, .46), dichte=.8)
holz('innenholz', 'weathered_planks', 1.2, tint=None, grund=.42, silber=.15, farbe=(1., .74, .48), dichte=.5)
K.foto('putz', 'clay_plaster', 2.0, tint='wand', hell=.80, schmutz=.45, var=.05, streifen=.25, relief=.5, kante=.006, dichte=.5)
K.foto('kalk', 'Plaster001', 2.0, tint='wand', hell=.84, schmutz=.55, var=.05, streifen=.4, relief=.4, kante=.012, dichte=.55)
K.foto('lehm', 'clay_plaster', 1.6, hell=.60, farbe=(1.05, .92, .70), schmutz=.3, var=.05, streifen=0, relief=.4, kante=0, dichte=.35)   # Wände drinnen
K.foto('granit', 'Granite002B', 1.0, schmutz=.7, var=.10, streifen=.25, moos=.3, relief=.6, kante=.01, farbe=(.8, .8, .78), dichte=.6)
K.foto('ishigaki', 'japanese_stone_wall', 2.0, schmutz=.35, var=0, streifen=0, moos=0, relief=1.4, kante=0)   # nichts, was an der Stoßfuge zweier Stücke springt: das Foto wiederholt sich genau nach einem Stück
kawara('kawara', NEIG)
noshi('noshi', .034)
noshi('first_rund', 0)
papier('papier')
K.farbton('papier_hell', (.74, .68, .54), rau=.9, schmutz=.1, var=.08, dichte=.35)   # Papier im Licht des Hofs dahinter
K.farbton('dunkel', (.05, .045, .04), rau=.9, tint='akzent', schmutz=0, var=.3, dichte=.2)   # Dunkel hinter den Gittern: trägt die Holzfarbe, damit das flache Fernbild das Gitter nicht für Wand hält
K.farbton('weiss', (.78, .77, .72), rau=.85, schmutz=.15, var=.03)
K.farbton('schwarz', (.02, .02, .022), rau=.45, schmutz=.3, var=.1)
K.farbton('filz', (.24, .024, .021), rau=.95, schmutz=.2, var=.1, dichte=.5)
K.farbton('ton', (.16, .085, .05), rau=.6, schmutz=.5, var=.2)
K.farbton('topfblau', (.05, .09, .17), rau=.2, schmutz=.4, var=.2)
K.farbton('stroh', (.40, .31, .15), rau=.9, schmutz=.5, var=.25)
K.farbton('glasur_w', (.70, .69, .63), rau=.15, schmutz=.2, var=.08)
K.farbton('glasur_s', (.26, .34, .27), rau=.15, schmutz=.2, var=.2)      # Seladon
K.farbton('glasur_b', (.10, .055, .035), rau=.18, schmutz=.2, var=.35)   # Eisenbraun
K.farbton('dose_r', (.33, .05, .04), rau=.35, schmutz=.2, var=.1)
K.farbton('dose_g', (.07, .12, .05), rau=.35, schmutz=.2, var=.1)
K.farbton('dose_s', (.55, .42, .20), rau=.35, schmutz=.2, var=.1)
blatt('blatt', (.045, .105, .028))
LAUB = jh.laubkachel(K, a[1], blatt=.034)                       # dichtes Laub aus einzelnen Blattfotos für die Topfsträucher
jh.laub(K, 'busch', LAUB, dichte=.8)
jh.laub(K, 'busch_h', LAUB, farbe=(1.30, 1.16, .80), dichte=.8)
stoff('tuch_ai', (.030, .050, .125))
stoff('tuch_enji', (.17, .028, .03))
stoff('tuch_kaki', (.42, .15, .055))
stoff('tuch_gruen', (.115, .15, .055))
stoff('tuch_creme', (.66, .60, .47))
K.glas('glas', vorhang=.35)
K.eisen('eisen')
sudare('sudare')
bambus('bambus')
namako('namako')
laterne('laterne_w', 'lat_w')
laterne('laterne_r', 'lat_r')


# ---------- Ziegelwelle, Sparren ----------
WELLE = [(0, .004), (.42, -.016), (.74, .024), (.92, .024), (1, .004)]   # Querschnitt einer Bahn: Anteil der Breite, Höhe; für die hohe Traufe
WELLE_NAH = [(0, .010), (.17, -.014), (.55, -.014), (.74, .024), (.92, .024), (1, .010)]   # Vordach und Gartenmauer liegen vor den Augen: breite Mulde statt V


def ziegelbahn(b, n, zo, yo, zu, yu, zh, siegel, seg=16, welle=WELLE_NAH):
    """n Ziegelbahnen ab x = 0: gewellte Fläche von (zo, yo) oben bis (zu, yu) an der Traufe, dort die hängende Lippe der Traufziegel, geschlossen bis zum Traufbrett bei zh,
    und auf jedem Wulst die runde Scheibe, die ohne Spalt auf dem Ziegel sitzt. siegel: Name des Scheibenmaterials (seine Höhe gehört zum Teil)"""
    L = math.hypot(zu - zo, yu - yo)
    ca, sa = (zu - zo) / L, (yo - yu) / L
    pts = [((i + u) * PX, h) for i in range(n) for u, h in (welle[:-1] if i < n - 1 else welle)]
    us = [0.]
    for (xa, ha), (xb, hb) in zip(pts, pts[1:]):
        us.append(us[-1] + math.hypot(xb - xa, hb - ha))
    P = lambda x, h, z, y: (x, y + h * ca, z + h * sa)
    tief = lambda h: yu + min(h - .042, -.038)
    o, o2 = b._insel(), b._insel()
    for q in range(len(pts) - 1):
        (xa, ha), (xb, hb) = pts[q], pts[q + 1]
        b.viereck(P(xa, ha, zu, yu), P(xb, hb, zu, yu), P(xb, hb, zo, yo), P(xa, ha, zo, yo), 'kawara', [(o + us[q], 0), (o + us[q + 1], 0), (o + us[q + 1], L), (o + us[q], L)])
        A, B = P(xa, ha, zu, yu), P(xb, hb, zu, yu)
        b.viereck((A[0], tief(ha), zu), (B[0], tief(hb), zu), B, A, 'kawara', [(o2 + us[q], 0), (o2 + us[q + 1], 0), (o2 + us[q + 1], B[1] - tief(hb)), (o2 + us[q], A[1] - tief(ha))])
    Q(b, [(0, yu - .038, zh), (n * PX, yu - .038, zh), (n * PX, yu - .038, zu), (0, yu - .038, zu)], 'kawara')
    # Die Scheibe liegt dicht vor der Lippe und schließt den Wulst ab; ihr Rand und das Zeichen stecken im Relief des Materials. 16 Ecken in Augennähe, 10 oben an der Traufe: vom Weg aus rund
    cy, cz = yu - .013, zu + .005
    knauf(siegel, cy)
    for i in range(n):
        cx = (i + KNX) * PX
        Q(b, [(cx + KNR * math.cos(R((t + .5) * 360 / seg)), cy + KNR * math.sin(R((t + .5) * 360 / seg)), cz) for t in range(seg)], siegel)


def sparren(b, xs, w, h, z0, y0, z1, y1, mat='holz_q'):
    """Sparren unter einer Schräge: Oberkante läuft von (z0, y0) an der Wand nach (z1, y1); je zwei Flanken und Unterseite; die Stirn verdeckt das Traufbrett"""
    for x in xs:
        xl, xr = x - w / 2, x + w / 2
        Q(b, [(xr, y1 - h, z1), (xr, y0 - h, z0), (xr, y0, z0), (xr, y1, z1)], mat, 'sp_r')
        Q(b, [(xl, y0 - h, z0), (xl, y1 - h, z1), (xl, y1, z1), (xl, y0, z0)], mat, 'sp_l')
        Q(b, [(xl, y0 - h, z0), (xr, y0 - h, z0), (xr, y1 - h, z1), (xl, y1 - h, z1)], mat, 'sp_u')


def enden(b, prof, x0, x1, mat, key=None):
    """Schließt ein Stück an beiden Enden mit dem Querschnitt [(z, y), ...], gegen den Uhrzeigersinn bei z nach rechts und y nach oben"""
    Q(b, [(x0, y, z) for z, y in prof], mat, key and key + 'l')
    Q(b, [(x1, y, z) for z, y in reversed(prof)], mat, key and key + 'r')


def ohne_vorsprung(b):
    """Das Stück endet an der Hausecke statt um seine Tiefe darüber hinauszulaufen (sonst ragt es an Ecken über das Dach)"""
    lo, hi = b.grenzen()
    b.meta['kasten'] = [round(float(v), 3) for v in (*lo, hi[0], hi[1], 0.)]


def dreh(b, prof, cx, cz, y0, mat, key, n=6, a0=-108, a1=108):
    """Drehkörper, nur die Seite zur Straße; gleiche Form und Farbe teilt sich den Platz im Atlas. n = 6 reicht für Schalen von 15 cm"""
    k = ('dreh', key, mat, n)
    o, t, br = jh.platz(b, k), 0., R(a1 - a0) / n * max(r for r, _ in prof)
    for (ra, ya), (rb, yb) in zip(prof, prof[1:]):
        l = math.hypot(rb - ra, yb - ya)
        for i in range(n):
            w0, w1 = R(a0 + (a1 - a0) * i / n), R(a0 + (a1 - a0) * (i + 1) / n)
            p = lambda r, y, w: (cx + r * math.sin(w), y0 + y, cz + r * math.cos(w))
            u0, u1 = o + i * br, o + (i + 1) * br
            if ra < 1e-6:
                b.flaeche([p(0, ya, w0), p(rb, yb, w1), p(rb, yb, w0)][::-1], mat, [((u0 + u1) / 2, t), (u1, t + l), (u0, t + l)][::-1])
            elif rb < 1e-6:
                b.flaeche([p(ra, ya, w0), p(ra, ya, w1), p(0, yb, w0)], mat, [(u0, t), (u1, t), ((u0 + u1) / 2, t + l)])
            else:
                b.viereck(p(ra, ya, w0), p(ra, ya, w1), p(rb, yb, w1), p(rb, yb, w0), mat, [(u0, t), (u1, t), (u1, t + l), (u0, t + l)])
        t += l


# ---------- Erdgeschoss: ganze Felder von Pfosten zu Pfosten ----------
STEIN, STURZ = .13, 2.36
VOLL = [(-X, 0), (X, 0), (X, HE), (-X, HE)]     # genau das Feld: ein Rand von 1 cm stand als heller Streifen neben den Pfosten
XA, XB = -X + PF, X - PF                        # lichte Breite zwischen den Pfosten


def feld(name, art, gewicht, offen=False, **meta):
    """Gerüst eines Feldes: Steinschwelle, halbe Pfosten an beiden Rändern, Sturzbalken, Putzstreifen bis unter das Vordach, Kragarme für die Vordachpfette.
    Hinter allem liegt eine geschlossene dunkle Rückwand, nur offene Räume bringen ihre eigene mit"""
    meta = {'vorn': 1, **meta}                          # Gitter, Läden, Noren und Kragarme gibt es nur zur Straße; hinten stehen die schlichten Teile unten
    b = K.teil(name, 'eg', art=art, loch=VOLL, voll=1, breite=BW, boden=1, gewicht=gewicht, **meta)
    b.quader(-X, 0, -.05, X, STEIN, .09, 'granit', ohne='hulr')
    for s in (-1, 1):
        xa, xb = (-X, -X + PF) if s < 0 else (X - PF, X)
        vorn(b, xa, STEIN, xb, HE, .03, 'holz', 'pf')
        xi, xo = (xb, xa) if s < 0 else (xa, xb)
        for x, za, dreh_, key in ((xi, -.12, s > 0, 'pfs'), (xo, 0., s < 0, 'pfo')):   # innen über die ganze Höhe bis hinter die Wandebene, außen bis zur Wand
            p = [(x, STEIN, .03), (x, STEIN, za), (x, HE, za), (x, HE, .03)]
            Q(b, p[::-1] if dreh_ else p, 'holz_s', key)
        if meta['vorn'] < 0:
            continue
        # Kragarm (Udegi), halbe Breite: der Nachbar bringt die andere Hälfte
        ya, yb, za, zb, xk = HE - .29, HE - .19, .03, .84, (-X + .04 if s < 0 else X - .04)
        p = [(xk, ya, zb), (xk, ya, za), (xk, yb, za), (xk, yb, zb)]
        Q(b, p if s < 0 else p[::-1], 'holz_q', 'arm')
        xl, xr = min(xk, s * X), max(xk, s * X)
        Q(b, [(xl, ya, za), (xr, ya, za), (xr, ya, zb), (xl, ya, zb)], 'holz_q', 'arm_u')
        vorn(b, xl, ya, xr, yb, zb, 'holz_q', 'arm_v')
    b.quader(XA, STURZ, -.12, XB, STURZ + .16, .045, 'holz_q', ohne='hlro')
    Q(b, [(XA, STURZ + .16, .045), (XB, STURZ + .16, .045), (XB, STURZ + .16, 0), (XA, STURZ + .16, 0)], 'holz_q', 'sturz_o')
    for x, d_ in ((XA, 1), (XB, -1)):                 # der Balken steht 15 mm vor den Pfosten: ohne diese Stirnen sah man seitlich durch ihn hindurch
        Q(b, [(x, STURZ, .028), (x, STURZ, .045), (x, STURZ + .16, .045), (x, STURZ + .16, .028)][::d_], 'holz_q', 'sturz_s')
    vorn(b, XA, STURZ + .16, XB, HE, 0, 'putz', 'feld')
    if not offen:
        vorn(b, XA, STEIN, XB, STURZ, -.12, 'dunkel', 'rueck')
    return b


def raum(b, xa, xb, T, wand='lehm', boden='granit', yb=STEIN):
    """Der Raum hinter einer offenen Front: Rückwand, Seiten, Boden, Decke"""
    vorn(b, xa, yb, xb, STURZ, T, wand, 'raum')
    # Seiten und Decke beginnen dort, wo Pfosten und Sturz enden (12 cm): 2 cm Überdeckung in derselben Ebene flimmerten
    Q(b, [(xa, yb, -.12), (xa, yb, T), (xa, STURZ, T), (xa, STURZ, -.12)], wand, 'rauml')
    Q(b, [(xb, yb, T), (xb, yb, -.12), (xb, STURZ, -.12), (xb, STURZ, T)], wand, 'raumr')
    Q(b, [(xa, yb, -.05), (xb, yb, -.05), (xb, yb, T), (xa, yb, T)], boden, 'raumb')
    Q(b, [(xa, STURZ, T), (xb, STURZ, T), (xb, STURZ, -.12), (xa, STURZ, -.12)], 'innenholz', 'raumd')


# feines Gitter (Senbon-Koshi) über einer Bretterbrüstung
b = feld('eg_koshi', 'fenster', 3)
vorn(b, XA, STEIN, XB, .62, -.01, 'bretter')
b.quader(XA, .62, -.03, XB, .68, .028, 'holz_q', ohne='hlru')
staebe(b, XA, XB, .034, .076, .68, STURZ, -.03, .012, 'holz', 'stab', mat_s='holz_s')
for y in (1.12, 1.72):
    vorn(b, XA, y, XB, y + .045, -.028, 'holz_q', 'riegel')
vorn(b, XA, .68, XB, STURZ, -.05, 'dunkel')

# vortretender Gitterkasten (Degoshi)
b = feld('eg_degoshi', 'fenster', 3)
x0, x1, zk = XA + .05, XB - .05, .20
for xa, xb in ((XA, x0), (x1, XB)):
    vorn(b, xa, STEIN, xb, STURZ, 0, 'holz', 'rand')
vorn(b, x0, 2.02, x1, STURZ, 0, 'holz_q', 'rando')
vorn(b, x0, STEIN, x1, .55, zk, 'bretter')
Q(b, [(x0, STEIN, 0), (x0, STEIN, zk), (x0, 2.02, zk), (x0, 2.02, 0)], 'holz_s', 'wange')
Q(b, [(x1, STEIN, zk), (x1, STEIN, 0), (x1, 2.02, 0), (x1, 2.02, zk)], 'holz_s', 'wange')
Q(b, [(x0, STEIN, .09), (x1, STEIN, .09), (x1, STEIN, zk), (x0, STEIN, zk)], 'dunkel')
b.quader(x0 - .015, .55, 0, x1 + .015, .61, zk + .03, 'holz_q', ohne='hu')
staebe(b, x0 + .02, x1 - .02, .034, .076, .61, 2.02, zk - .04, zk, 'holz', 'stab', mat_s='holz_s')
vorn(b, x0, .61, x1, 2.02, zk - .055, 'dunkel')
b.quader(x0 - .02, 2.02, 0, x1 + .02, 2.07, zk + .035, 'holz_q', ohne='ho')
Q(b, [(x0 - .03, 2.065, zk + .06), (x1 + .03, 2.065, zk + .06), (x1 + .03, 2.185, 0), (x0 - .03, 2.185, 0)], 'holz_q')
for x, s in ((x0 - .03, 1), (x1 + .03, -1)):   # seitlicher Abschluss des kleinen Schrägbretts
    Q(b, [(x, 2.065, 0), (x, 2.065, zk + .06), (x, 2.185, 0)][::s], 'holz_q', 'zwickel')

# grobes Gitter mit Bambusschürze (Inuyarai) davor
b = feld('eg_grob', 'fenster', 2.2)
vorn(b, XA, STEIN, XB, .50, -.01, 'bretter')
b.quader(XA, .50, -.03, XB, .56, .028, 'holz_q', ohne='hlru')
staebe(b, XA, XB, .052, .132, .56, STURZ, -.035, .018, 'holz', 'stab', mat_s='holz_s')
for y in (.98, 1.42, 1.86):
    vorn(b, XA, y, XB, y + .05, -.035, 'holz_q', 'riegel')
vorn(b, XA, .56, XB, STURZ, -.075, 'papier')
bg = [(.04 + .38 * math.sin(R(t)), .64 * math.cos(R(t))) for t in (90, 75, 60, 45, 30, 15, 0)]   # Viertelbogen vom Boden hinauf an die Wand; hört vor den Pfosten auf, auch an Hausecken
b.profil(bg, XA + .10, XB - .10, 'bambus')
enden(b, [(0, 0)] + bg + [(0, .64)], XA + .10, XB - .10, 'holz', 'schuerze')

# Eltern-Kind-Gitter (Oyako-Koshi): dicke Stäbe durchlaufend, dünne oben gekürzt
b = feld('eg_oyako', 'fenster', 2.2)
vorn(b, XA, STEIN, XB, .45, -.01, 'bretter')
b.quader(XA, .45, -.03, XB, .51, .028, 'holz_q', ohne='hlru')
g, n = .178, int((XB - XA - .045) / .178)
s0 = (XA + XB) / 2 - n * g / 2
for i in range(n + 1):
    leiste(b, s0 + i * g, .045, .51, STURZ, -.03, .016, 'holz', 'dick', mat_s='holz_s')
    if i < n:
        for j in (1, 2):
            leiste(b, s0 + i * g + j * g / 3 + (j - 1.5) * .006, .024, .51, 1.80, -.03, .008, 'holz', 'duenn', mat_s='holz_s')
b.quader(XA, 1.80, -.03, XB, 1.845, .0, 'holz_q', ohne='hlru')
vorn(b, XA, .51, XB, STURZ, -.06, 'papier')

# Bretterwand mit Deckleisten
b = feld('eg_wand', 'fenster', 1.1)
vorn(b, XA, STEIN, XB, STURZ, -.005, 'bretter')
staebe(b, XA + .1, XB - .1, .034, .29, STEIN, STURZ, -.005, .012, 'holz', 'stab', mat_s='holz_s')
b.quader(XA, 1.0, -.005, XB, 1.07, .03, 'holz_q', ohne='hlr')


def tuerblatt(b, xa, xb, z, key):
    """Schiebetür (Koshido): Rahmen, unten Bretter, oben feine Stäbe vor Papier"""
    ya, yb, r = STEIN, STURZ, .055
    for x in (xa, xb - r):
        vorn(b, x, ya, x + r, yb, z, 'holz', key + 'h')
    for y, h in ((ya, .08), (.78, .06), (yb - .07, .07)):
        vorn(b, xa + r, y, xb - r, y + h, z, 'holz_q', key + 'q%d' % round(h * 100))
    vorn(b, xa + r, ya + .08, xb - r, .78, z - .012, 'bretter')
    vorn(b, xa + r, .84, xb - r, yb - .07, z - .02, 'papier')
    staebe(b, xa + r, xb - r, .02, .056, .84, yb - .07, z - .02, z - .003, 'holz', key + 's', seiten=False)


def stufe(b):
    b.quader(-.94, 0, .09, .94, STEIN - .01, .42, 'granit', ohne='hu')


# Haustür 1: zwei Schiebeblätter, darüber ein Strohgebinde (Chimaki vom Gion-Fest)
b = feld('eg_tuer', 'tuer', 1.5)
stufe(b)
tuerblatt(b, XA, .03, -.03, 'a')
tuerblatt(b, -.03, XB, -.07, 'b')
b.quader(-.05, STURZ - .34, .045, .05, STURZ + .0, .075, 'stroh', ohne='h')
vorn(b, -.03, STURZ - .30, .03, STURZ - .12, .078, 'weiss')

# Haustür 2: ein Blatt, daneben Lehmwand mit rundem Gitterfenster und Briefkasten
b = feld('eg_tuer_wand', 'tuer', 1.3)
stufe(b)
tuerblatt(b, XA, .10, -.05, 'c')
leiste(b, .14, .08, STEIN, STURZ, -.12, .02, 'holz', 'mittel', mat_s='holz_s')
rf = [(.545 + .24 * math.cos(R(t)), 1.52 + .24 * math.sin(R(t))) for t in range(0, 360, 20)]
i0 = b._insel()      # Putz mit rundem Loch: Fächer aus Vierecken zwischen Kreis und Rechteck
aussen = []
for t in range(0, 360, 20):
    c_, s_ = math.cos(R(t)), math.sin(R(t))
    m = min((XB - .545) / c_ if c_ > 1e-6 else (.18 - .545) / c_ if c_ < -1e-6 else 9, (STURZ - 1.52) / s_ if s_ > 1e-6 else (.62 - 1.52) / s_ if s_ < -1e-6 else 9)
    aussen.append((.545 + c_ * m, 1.52 + s_ * m))
ecken = {}
for q in [(XB, STURZ), (.18, STURZ), (.18, .62), (XB, .62)]:
    w = math.degrees(math.atan2(q[1] - 1.52, q[0] - .545)) % 360
    ecken[int(w // 20)] = q
for i in range(18):
    j = (i + 1) % 18
    p = [rf[i], aussen[i]] + ([ecken[i]] if i in ecken else []) + [aussen[j], rf[j]]
    b.flaeche([(x, y, -.01) for x, y in p], 'putz', [(i0 + x, y) for x, y in p])
b.zug([(.03, -.01), (.03, .012), (0, .012), (0, -.10)], rf, 'holz_o')
b.scheibe(rf, -.10, 'papier_hell')
staebe(b, .36, .73, .022, .072, 1.28, 1.76, -.07, -.04, 'holz', 'rund', mat_s='holz_s')
vorn(b, .18, STEIN, XB, .58, -.01, 'bretter')
b.quader(.18, .58, -.03, XB, .63, .02, 'holz_q', ohne='hlru')
b.quader(.40, .80, -.01, .70, 1.02, .07, 'naturholz', ohne='h')
b.quader(.45, .94, .07, .65, .965, .073, 'schwarz', ohne='h')

# ---------- offene Eingänge: ein Blatt zur Seite geschoben, dahinter der Flur mit Trittstufe und hellen Shoji, davor der Noren ----------
def eingang(b):
    stufe(b)
    tuerblatt(b, XA, -.02, -.07, 'a')
    T, xa = -.95, -.02
    raum(b, xa, XB, T)
    Q(b, [(xa, STEIN, -.12), (xa, STURZ, -.12), (xa, STURZ, -.07), (xa, STEIN, -.07)][::-1], 'holz_s', 'kante')
    b.quader(xa, STEIN, -.95, XB, .46, -.52, 'innenholz', ohne='hulr')                       # Trittstufe (Agari-kamachi)
    b.quader(xa + .12, STEIN, -.52, XB - .12, .25, -.30, 'granit', ohne='hu')                 # Schuhstein
    vorn(b, xa + .06, .50, XB - .06, 2.10, T + .03, 'papier_hell', 'shoji')
    for x in (xa + .06, (xa + XB) / 2, XB - .06):
        leiste(b, x, .035, .46, 2.13, T, T + .05, 'innenholz', 'shojip', seiten=False)
    for i in range(1, 6):
        vorn(b, xa + .06, .50 + i * .267, XB - .06, .514 + i * .267, T + .04, 'innenholz', 'shojiq')
    for x in (xa + .27, XB - .27):
        vorn(b, x - .006, .50, x + .006, 2.10, T + .042, 'innenholz', 'shojis')
    vorn(b, xa, 2.10, XB, 2.17, T + .054, 'innenholz', 'shojio')


for nr in range(8):
    b = feld('eg_noren%d' % (nr + 1), 'tuer', .32, offen=True, familie='noren')
    eingang(b)
    YS = 2.30                                     # Stange unter dem Sturz
    b.stab((XA + .01, YS, .075), (XB - .01, YS, .075), .026, 'naturholz')
    for x in (XA + .05, XB - .05):
        b.quader(x - .012, YS - .02, .03, x + .012, YS + .02, .075, 'eisen', ohne='hv')
    m = druck('noren%d' % (nr + 1), 'x', -NB / 2, NB / 2, YS + .015 - NH, YS + .015, rau=.9, schmutz=.25, dichte=.9, tex='Fabric062', breite=.4, streifen=.05, falten=.22)
    ys, w = [YS + .015, YS - .14, 1.72, YS + .015 - NH], NB / 4
    welle = lambda x, y: .092 + .012 * math.sin(x * 9.1 + y * 2.3 + nr) * (YS + .015 - y) + .012 * math.sin(x * 21. + nr * 1.7) * min(1, (YS - y) * 5 + .1)
    for i in range(4):
        xa = -NB / 2 + i * w
        for j in range(3):
            for q in range(2):
                e = lambda q_, j_: xa + (q_ * w / 2 if j_ == 0 else .007 + q_ * (w - .014) / 2)
                pt = [(e(q, j + 1), ys[j + 1]), (e(q + 1, j + 1), ys[j + 1]), (e(q + 1, j), ys[j]), (e(q, j), ys[j])]
                o = jh.platz(b, ('noren', nr))
                b.flaeche([(x, y, welle(x, y)) for x, y in pt], m, [(o + x, y) for x, y in pt])

# ---------- Läden: offene Auslage ohne Scheibe, wie in Ninenzaka und Sannenzaka ----------
GEF = {
    'schale': [(.032, 0), (.075, .060), (.0, .022)],
    'becher': [(.032, 0), (.038, .088), (0, .074)],
    'vase': [(.040, 0), (.079, .075), (.030, .185), (.037, .213), (0, .19)],
    'dose': [(.047, 0), (.047, .150), (0, .157)],
    'krug': [(.10, 0), (.168, .15), (.15, .30), (.088, .37), (.103, .395), (0, .36)],
}


def gefaesse(b, reihe, y, z, mats, x0=XA + .12, x1=XB - .12):
    n = len(reihe)
    for i, g in enumerate(reihe):
        if g:
            dreh(b, GEF[g], x0 + (x1 - x0) * (i + .5) / n, z + .012 * ((i * 7) % 3 - 1), y, mats[i % len(mats)], g, 7 if g == 'krug' else 5)


def bord(b, y, z0, z1, mat='innenholz'):
    b.quader(XA, y - .03, z0, XB, y, z1, mat, ohne='hlr')


def behang(b, mat, y0=2.03):
    """kurzer Stoffstreifen unter dem Sturz, vier Bahnen"""
    b.stab((XA, STURZ - .035, .062), (XB, STURZ - .035, .062), .022, 'naturholz')
    w = (XB - XA - .06) / 4
    for i in range(4):
        xa = XA + .03 + i * w
        for q in range(2):
            pt = [(xa + q * w / 2, y0), (xa + (q + 1) * w / 2 - .012 * q, y0), (xa + (q + 1) * w / 2 - .012 * q, STURZ - .02), (xa + q * w / 2, STURZ - .02)]
            o = jh.platz(b, ('behang', mat))
            b.flaeche([(x, y, .076 + .013 * math.sin(x * 15. + y * 3)) for x, y in pt], mat, [(o + x, y) for x, y in pt])


def tafel(b, key):
    y0, m = STURZ + .035, druck('tafel_' + key, 'x', -TFB / 2, TFB / 2, STURZ + .035, STURZ + .035 + TFH, rau=.7, schmutz=.35, dichte=1.2, tex='weathered_planks', breite=1.6, streifen=.15)
    b.quader(-TFB / 2, y0, .045, TFB / 2, y0 + TFH, .085, 'naturholz', ohne='hv')
    vorn(b, -TFB / 2, y0, TFB / 2, y0 + TFH, .085, m)


def bruestung(b, y):
    vorn(b, XA, STEIN, XB, y - .06, -.01, 'bretter')
    b.quader(XA, y - .06, -.62, XB, y, .028, 'innenholz', ohne='hlr')


def laden(name, ware, tf, stoff_, v):
    b = feld(name, 'laden', .30, offen=True, familie=ware)
    raum(b, XA, XB, -.62)
    tafel(b, tf)
    behang(b, stoff_)
    if ware == 'keramik':
        bruestung(b, .52)
        bord(b, 1.02, -.62, -.26)
        bord(b, 1.48, -.62, -.34)
        gl = ['glasur_w', 'glasur_s', 'glasur_b', 'topfblau'][v:] + ['glasur_w', 'glasur_s', 'glasur_b', 'topfblau'][:v]
        gefaesse(b, ['schale', 'schale', 'krug', 'schale', 'becher', 'becher'] if v else ['krug', 'schale', 'schale', 'becher', 'schale', 'krug'], .52, -.16, gl)
        gefaesse(b, ['becher', 'becher', 'vase', 'schale', 'schale', 'becher', 'vase'], 1.02, -.40, gl[1:] + gl[:1])
        gefaesse(b, ['vase', None, 'vase', None, 'krug', None], 1.48, -.46, gl[2:] + gl[:2])
        for i, x in enumerate((-.42, .02, .46) if not v else (-.30, .30)):      # Teller lehnen an der Rückwand
            f = 'teller' if (i + v) % 2 == 0 else 'teller2'
            m = druck(f, 'x', x - .15, x + .15, 1.04 if i != 1 else 1.50, 1.34 if i != 1 else 1.80, rau=.2, schmutz=.1, dichte=1.)
            yc = 1.19 if i != 1 else 1.65
            Q(b, [(x + .145 * math.cos(R(t)), yc + .145 * math.sin(R(t)), -.56 - .03 * math.sin(R(t))) for t in range(0, 360, 24)], m)
    elif ware == 'suess':
        bruestung(b, .72)
        for (y0, z0, y1, z1), f in (((.735, .01, .93, -.34), 'suess%d' % (1 + v)), ((1.08, -.34, 1.24, -.60), 'suess%d' % (2 - v))):      # schräge Auslagen
            m = druck(f, 'x', -.85, .85, y0, y1, rau=.55, schmutz=.1, dichte=1.4)
            Q(b, [(-.85, y0, z0), (.85, y0, z0), (.85, y1, z1), (-.85, y1, z1)], m)
            b.quader(-.87, y0 - .03, z0, .87, y0 + .018, z0 + .021, 'innenholz', ohne='h')      # Leiste steht 3 mm vor der Tresenkante, sonst liegen beide in einer Ebene
        b.quader(-.85, .93, -.36, .85, 1.08, -.34, 'innenholz', ohne='hlrou')
        for i, x in enumerate((-.66, -.40, .30, .60)):      # eingepackte Schachteln auf dem oberen Bord
            for j in range(1 + (i + v) % 3):
                b.quader(x - .11, 1.49 + j * .075, -.60, x + .11, 1.56 + j * .075, -.44, ['tuch_creme', 'dose_r', 'tuch_gruen'][(i + j) % 3], ohne='hu')
        bord(b, 1.48, -.62, -.40)
    elif ware == 'stoff':
        bruestung(b, .62)
        for i, x in enumerate((-.62, -.21, .21, .62)):      # gefärbte Tücher an einer Stange
            m = druck('tuch%d' % (1 + (i + v) % 3), 'x', x - .17, x + .17, 1.12, 1.96, rau=.95, schmutz=.1, dichte=.9, tex='Fabric062', breite=.4, streifen=0, falten=.18)
            for q in range(2):
                xa, xb = x - .17 + q * .17, x + q * .17
                Q(b, [(xa, 1.12, -.50 + .02 * (q == 1)), (xb, 1.12, -.50 + .02 * (q == 0)), (xb, 1.96, -.52), (xa, 1.96, -.52)], m)
        b.stab((XA, 1.97, -.51), (XB, 1.97, -.51), .022, 'naturholz')
        for i, x in enumerate((-.58, 0, .58)):              # aufgeklappte Fächer
            m = druck('faecher%d' % (1 + (i + 2 * v) % 3), 'x', x - .28, x + .28, .66, .98, rau=.7, schmutz=.1, dichte=1.3)
            au = [(x + .27 * math.cos(R(t)), .68 + .27 * math.sin(R(t))) for t in range(12, 169, 13)]
            inn = [(x + .10 * math.cos(R(t)), .68 + .10 * math.sin(R(t))) for t in range(12, 169, 13)]
            o = b._insel()
            for q in range(len(au) - 1):
                p = [inn[q], au[q], au[q + 1], inn[q + 1]]
                b.flaeche([(px_, py_, -.17 - .10 * (py_ - .68)) for px_, py_ in p], m, [(o + px_, py_) for px_, py_ in p])
            Q(b, [(x - .012, .625, -.155), (x + .012, .625, -.155), (x + .10, .70, -.165), (x - .10, .70, -.165)], 'innenholz', 'griff')
        for i, x in enumerate((-.74, -.60, .60, .74) if v else (-.70, .70)):   # Stoffballen
            for j in range(3):
                b.quader(x - .06, .62 + j * .055, -.44, x + .06, .67 + j * .055, -.20, ['tuch_ai', 'tuch_enji', 'tuch_kaki', 'tuch_gruen', 'tuch_creme'][(i * 2 + j + v) % 5], ohne='hu')
    else:   # Tee
        bruestung(b, .56)
        bord(b, 1.02, -.62, -.30)
        bord(b, 1.40, -.62, -.36)
        ds = ['dose_g', 'dose_r', 'dose_s'][v:] + ['dose_g', 'dose_r', 'dose_s'][:v]
        gefaesse(b, ['krug', None, 'becher', 'becher', 'schale', None, 'krug'] if v else [None, 'becher', 'schale', 'krug', 'becher', 'becher', None], .56, -.18, ['glasur_b', 'glasur_s', 'glasur_w'])
        gefaesse(b, ['dose'] * 9, 1.02, -.42, ds)
        gefaesse(b, ['dose'] * 9, 1.40, -.46, ds[1:] + ds[:1])
        for i, x in enumerate((-.56, .50)):
            for j in range(2):
                b.quader(x - .16, .56 + j * .13, -.58, x + .16, .68 + j * .13, -.36, 'naturholz', ohne='hu')
    return b


for i, (ware, stoffe) in enumerate((('keramik', ('tuch_ai', 'tuch_creme')), ('suess', ('tuch_enji', 'tuch_creme')), ('stoff', ('tuch_kaki', 'tuch_ai')), ('tee', ('tuch_gruen', 'tuch_creme')))):
    for v in (0, 1):
        laden('eg_%s%d' % (ware, v + 1), ware, 'abcd'[i] + str(v + 1), stoffe[v], v)

# ---------- Obergeschoss: Öffnungen im Lehmputz ----------
PUTZRAND = [(.065, 0), (.065, .022), (0, .022), (0, -.13)]


def mushiko(name, W, H, sitz, gewicht, r=.10, schritt=.105):
    L = rundeck(W, H, r)
    b = K.teil(name, 'og', loch=L, sitz=sitz, gewicht=gewicht, familie='mushiko', vorn=1)
    b.zug(PUTZRAND, L, 'putz')
    staebe(b, -W / 2 + r * .7, W / 2 - r * .7, .05, schritt, .0, H, -.10, -.035, 'putz', 'stab')
    b.scheibe(L, -.13, 'dunkel')
    return b


mushiko('og_mushiko', 1.26, .52, .95, 5)
mushiko('og_mushiko_lang', 1.5, .40, 1.02, 2.5)
mushiko('og_mushiko_klein', .46, .30, 1.12, 1.5, r=.06, schritt=.1)


def fenster(name, gewicht, rollo, gitter=False):
    """Fenster mit Holzrahmen und niedrigem Geländer, davor ein Sudare (rollo = Anteil der Höhe, den es verdeckt)"""
    W, H = 1.44, 1.06
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    b = K.teil(name, 'og', loch=L, sitz=.62, gewicht=gewicht, familie='fenster', vorn=1)
    b.zug([(.07, 0), (.07, .03), (0, .03), (0, -.10)], L, 'holz_o')
    b.scheibe(L, -.10, 'papier' if not gitter else 'glas')
    leiste(b, 0, .045, 0, H, -.10, -.06, 'holz_o', 'pfosten')
    b.quader(-W / 2, .40, -.10, W / 2, .44, -.07, 'holz_q', ohne='hlr')
    if gitter:
        staebe(b, -W / 2 + .03, W / 2 - .03, .022, .075, 0, H, -.06, -.02, 'holz_o', 'stab')
    # Geländer
    b.quader(-W / 2 - .07, .33, .03, W / 2 + .07, .38, .11, 'holz_q', ohne='h')
    b.quader(-W / 2 - .07, .03, .04, W / 2 + .07, .07, .10, 'holz_q', ohne='h')
    staebe(b, -W / 2 - .04, W / 2 + .04, .028, .168, .07, .33, .05, .09, 'holz_o', 'gel')
    if rollo:
        yu = H + .04 - rollo * (H - .36)
        vorn(b, -W / 2 + .02, yu, W / 2 - .02, H + .04, .05, 'sudare')
        b.quader(-W / 2 + .01, H + .03, .035, W / 2 - .01, H + .065, .065, 'holz_q', ohne='h')
        b.quader(-W / 2 + .02, yu - .02, .04, W / 2 - .02, yu + .005, .062, 'holz_q', ohne='h')
    return b


fenster('og_sudare', 3, .55)
fenster('og_sudare_zu', 2, 1.)
fenster('og_fenster', 3, 0, gitter=True)

# ---------- Rück- und Seitenwände: schlicht, wie es hinter den Häusern wirklich aussieht ----------
def schiebe(b, xa, xb, ya, yb, z, mat='papier', n=2):
    """Schiebefenster aus Holz: Rahmen als Leisten vor der Scheibe, je Flügel eine Quersprosse"""
    vorn(b, xa, ya, xb, yb, z - .03, mat)
    w = (xb - xa) / n
    for i in range(n + 1):
        vorn(b, max(xa, xa + i * w - .025), ya, min(xb, xa + i * w + .025), yb, z, 'holz_o', 'hf%d' % (0 < i < n))
    for y, h in ((ya, .045), ((ya + yb) / 2 - .012, .024), (yb - .045, .045)):
        vorn(b, xa, y, xb, y + h, z + .004, 'holz_q', 'hq%d' % round(h * 1000))      # 4 mm vor den Senkrechten, 1 mm flimmerte


b = feld('eg_hinten', 'fenster', 3, vorn=-1)
vorn(b, XA, STEIN, XB, .92, -.005, 'bretter')
b.quader(XA, .92, -.07, XB, .98, .02, 'holz_q', ohne='hlru')
schiebe(b, XA, XB, .98, STURZ, -.04, 'glas')

b = feld('eg_hinten_wand', 'fenster', 3, vorn=-1)       # Bretterwand mit kleinem Gitterfenster
vorn(b, XA, STEIN, XB, 1.30, -.005, 'bretter')
for xa, xb in ((XA, -.42), (.42, XB)):
    vorn(b, xa, 1.30, xb, STURZ, -.005, 'bretter')
vorn(b, -.42, 2.02, .42, STURZ, -.005, 'bretter')
vorn(b, -.42, 1.30, .42, 2.02, -.06, 'papier')
b.quader(-.46, 1.26, -.02, .46, 1.31, .03, 'holz_q', ohne='h')
b.quader(-.46, 2.01, -.02, .46, 2.06, .03, 'holz_q', ohne='h')
for i in range(5):
    x = -.336 + i * .168
    vorn(b, x - .02, 1.30, x + .02, 2.02, .005, 'holz', 'hstab')

b = feld('eg_hinten_tuer', 'tuer', 1, vorn=-1)          # Küchentür: unten Bretter, oben Glas
b.quader(-.94, 0, .09, .94, STEIN - .01, .40, 'granit', ohne='hu')
vorn(b, XA, STEIN, XB, .80, -.035, 'bretter')
b.quader(XA, .80, -.05, XB, .86, -.02, 'holz_q', ohne='hlru')
schiebe(b, XA, XB, .86, STURZ, -.03, 'glas')

for nm, gw, mt in (('og_hinten', 3, 'glas'), ('og_hinten_zu', 2, 'papier')):
    L = bogen('gerade', -.62, .62, 0, .92)
    b = K.teil(nm, 'og', loch=L, sitz=.80, gewicht=gw, familie='hinten', vorn=-1)
    b.zug([(.06, 0), (.06, .025), (0, .025), (0, -.07)], L, 'holz_o')
    schiebe(b, -.62, .62, 0, .92, -.04, mt)

# ---------- Eckpfosten ----------
b = K.teil('ecke', 'ecke')
b.quader(-.064, 0, 0, .064, HE, .043, 'holz', ohne='hou')      # etwas stärker als die Feldpfosten (11 cm, 3,6 cm vor der Wand) und der Geschossbalken (4 cm): gleich stark lagen beide an Hausecken in einer Ebene

# ---------- Vordach (Hisashi) als Band auf Höhe der Geschossdecke ----------
YO, ZE = .36, .98
YE = YO - ZE * TN
b = K.teil('lauf_vordach', 'lauf', breite=ZB, vorn=1, ebene=[1], anteil=1, ab=2, kernton='#6f7276', kern=[[0, YO - .05], [ZE, YE - .085], [ZE, YE + .03], [0, YO + .05]])
ziegelbahn(b, NZ, 0, YO, ZE, YE, ZE - .03, 'siegel_vordach')
Q(b, [(0, YO - .035, .11), (ZB, YO - .035, .11), (ZB, YO + .09, 0), (0, YO + .09, 0)], 'kawara')      # Anschluss an die Wand
Q(b, [(ZB, YE - .04, ZE - .03), (0, YE - .04, ZE - .03), (0, YO - .05, 0), (ZB, YO - .05, 0)], 'bretter')   # Schalung von unten
sparren(b, [(i + .5) * ZB / 5 for i in range(5)], .045, .055, 0, YO - .05, ZE - .05, YO - .05 - (ZE - .05) * TN)
yp = YO - .105 - .76 * TN
b.quader(0, yp - .11, .71, ZB, yp, .81, 'holz_q', ohne='lro')    # Pfette auf den Kragarmen
vorn(b, 0, YE - .085, ZB, YE - .03, ZE - .025, 'holz_q')         # Traufbrett
Q(b, [(0, YE - .085, ZE - .05), (ZB, YE - .085, ZE - .05), (ZB, YE - .085, ZE - .025), (0, YE - .085, ZE - .025)], 'holz_q')
enden(b, [(0, YO - .105), (ZE - .05, YO - .105 - (ZE - .05) * TN), (ZE, YE - .05), (ZE, YE + .006), (0, YO + .012)], 0, ZB, 'holz_q')
ohne_vorsprung(b)

b = K.teil('lauf_balken', 'lauf', breite=ZB, vorn=-1, ebene=[1], anteil=1, ab=2)      # Seiten und Rückseite: nur der Geschossbalken
b.quader(0, -.08, 0, ZB, .07, .04, 'holz_q', ohne='hlr')

# ---------- Traufe: Balken, Sparren, Schalung, davor die Reihe der Traufziegel ----------
def traufe(name, ue, tn, balken, sp, tief=.26, welle=WELLE_NAH):
    """ue Überstand, tn Steigung des Dachs; nur an Wänden mit wirklicher Traufe"""
    b = K.teil(name, 'sims', breite=ZB, traufe=1)
    yr = lambda z: .04 - z * tn                       # Dachfläche der Seite
    sn = (ue * tn - .04) / ue                         # Neigung der Untersicht
    ua = ue + .005                                    # die Untersicht reicht bis ans Traufbrett: 2 cm davor blieb eine Haarlinie Himmel
    Q(b, [(ZB, -.03 - sn * ua, ua), (0, -.03 - sn * ua, ua), (0, -.03, 0), (ZB, -.03, 0)], 'bretter')
    sparren(b, [(i + .5) * ZB / 5 for i in range(5)], *sp, 0, -.03, ue - .04, -.03 - sn * (ue - .04))
    b.quader(0, balken[0], 0, ZB, balken[1], balken[2], 'holz_q', ohne='hlro')
    vorn(b, 0, yr(ue) - .085, ZB, yr(ue) - .02, ue + .005, 'holz_q')
    # Die Reihe taucht oben unter die Dachfläche: über ihr stehend zeigte sie dort offene Zungen. Nur 3 cm, tiefer stachen die Wellen durch die Untersicht
    ziegelbahn(b, NZ, ue - tief, yr(ue - tief) - .03, ue + .035, yr(ue + .035) + .03, ue + .005, 'siegel_' + name, 10, welle)
    enden(b, [(0, -.09), (ue - .04, -.09 - sn * (ue - .04)), (ue + .035, yr(ue + .035) - .02), (ue + .035, yr(ue + .035) + .034), (0, .0)], .003, ZB - .003, 'holz_q')      # 3 mm innen: bündig lag die Stirn in einer Ebene mit dem Ortgang
    ohne_vorsprung(b)


traufe('sims', UE, TN, (-.24, -.09, .08), (.05, .06), welle=WELLE)

# ---------- First: Lagen flacher Ziegel mit rundem Deckziegel, am Ende der Onigawara ----------
b = K.teil('dach_first', 'first', breite=2.0)
fp = [(.19, -.15), (.19, .05), (.15, .06), (.15, .12), (.11, .13), (.11, .19)] + [(.08 * math.cos(R(t)), .21 + .08 * math.sin(R(t))) for t in (0, 45, 90, 135, 180)]
b.profil(fp[:7], 0, 2., 'noshi')                               # Lagen flacher Ziegel: ohne Fugen las sich der First als glattes graues Band
b.profil(fp[6:], 0, 2., 'first_rund')
b.profil([(-z, y) for z, y in reversed(fp[:7])], 0, 2., 'noshi')
b = K.teil('dach_first_ende', 'first_ende')
on = [(-.24, -.17), (.24, -.17), (.27, .02), (.26, .10), (.20, .15), (.185, .25), (.15, .34), (.08, .41), (0, .44), (-.08, .41), (-.15, .34), (-.185, .25), (-.20, .15), (-.26, .10), (-.27, .02)]
Q(b, [(x, y, .07) for x, y in on], 'kawara')                  # Schauseite zeigt nach +z
b.zug([(0, 0), (0, .07)], on, 'kawara')
kr = [(.095 * math.cos(R(t)), .19 + .095 * math.sin(R(t))) for t in range(0, 360, 30)]
b.zug([(0, .07), (0, .10)], kr, 'kawara')
Q(b, [(x, y, .10) for x, y in kr], 'kawara')
b.quader(-.05, .36, -.12, .05, .46, .22, 'kawara', ohne='h')   # Toribusuma: Ziegel, der über dem Onigawara nach vorn ragt

# ---------- Anbauten ----------
for nm, m in (('anbau_laterne', 'laterne_w'), ('anbau_laterne_rot', 'laterne_r')):
    b = K.teil(nm, 'anbau', platz='mitte', an=['noren', 'eg_tuer'] if m == 'laterne_w' else ['noren'], hoehe=2.26, anteil=.42 if m == 'laterne_w' else .3)
    b.quader(-.014, -.03, 0, .014, 0, .40, 'holz_q', ohne='h')
    b.quader(-.004, -.11, .356, .004, -.03, .364, 'schwarz', ohne='ou')
    b.dreh([(.0, -.425), (.062, -.425), (.062, -.395)], 0, .36, 12, 'schwarz')
    b.dreh([(.062, -.395), (.105, -.362), (.125, -.265), (.105, -.168), (.062, -.135)], 0, .36, 12, m)
    b.dreh([(.062, -.135), (.062, -.105), (.0, -.105)], 0, .36, 12, 'schwarz')
    b.v = [(x + .72, y, z) for x, y, z in b.v]       # hängt neben dem Eingang unter dem Vordach, nicht vor der Schrift

for i in range(8):          # Namensschilder am Pfosten
    b = K.teil('anbau_name%d' % (i + 1), 'anbau', hoehe=1.62, anteil=.035)
    m = druck('name%d' % (i + 1), 'x', -.05, .05, -.135, .135, rau=.6, schmutz=.25, dichte=1.6, tex='weathered_planks', breite=1.2, streifen=.1)
    b.quader(-.05, -.135, .03, .05, .135, .046, 'naturholz', ohne='hv')
    vorn(b, -.05, -.135, .05, .135, .046, m)

b = K.teil('anbau_eimer', 'anbau', platz='mitte', an=['eg_koshi', 'eg_wand'], hoehe=0, anteil=.13)       # Löscheimer aus Holz mit Bügel
b.dreh([(.125, .0), (.15, .30), (.135, .30), (.125, .27), (.0, .27)], 0, .32, 14, 'naturholz')
for x in (-.14, .14):
    b.quader(x - .018, .26, .30, x + .018, .44, .34, 'naturholz', ohne='u')
b.quader(-.14, .40, .308, .14, .43, .332, 'naturholz', ohne='lr')
b.quader(-.2, 0, .14, .2, .02, .5, 'granit', ohne='hu')


def langblatt(b, cx, y0, cz, w, lang, breit, kipp, mat, key):
    """gebogenes Blatt in drei Stücken, von beiden Seiten zu sehen"""
    dx, dz, p = math.sin(w), math.cos(w), []
    for i in range(5):
        t = i / 4
        r, h = lang * kipp * t ** 1.5, lang * (t - .62 * kipp * t ** 2.4)
        br = breit * (.25, .8, 1., .7, .05)[i] / 2
        p.append(((cx + dx * r - dz * br, y0 + h, cz + dz * r + dx * br), (cx + dx * r + dz * br, y0 + h, cz + dz * r - dx * br)))
    for i in range(4):
        beid(b, [p[i][1], p[i][0], p[i + 1][0], p[i + 1][1]], mat, '%s%d' % (key, i))


def strauch(b, cx, cy, cz, r, mat, seed, hoch=1.):
    """Runder Topfstrauch um die Mitte (cx, cy, cz): geschlossener Körper mit Laubbild. Lose Blattkarten standen als eckige Rauten ab (Abnahme 28.12.)"""
    jh.klumpen(b, cx, cy - r * .66 * hoch, cz, r, r * 1.34 * hoch, seed, mat, n=10, fuss=.42, triebe=7)


b = K.teil('anbau_topf', 'anbau', platz='mitte', an=['eg_koshi', 'eg_oyako', 'eg_wand'], hoehe=0, anteil=.2)        # Schusterpalme und kleiner runder Strauch in Tontöpfen
b.dreh([(.095, 0), (.13, .20), (.142, .205), (.142, .235), (.12, .235), (.115, .20), (0, .20)], -.17, .30, 10, 'ton')
for i in range(15):
    langblatt(b, -.17 + .04 * math.sin(i * 2.4), .20, .30 + .04 * math.cos(i * 2.4), i * 2.4, (.44, .54, .36)[i % 3], .058, (.55, .30, .80)[i % 3], 'blatt', 'lang%d' % (i % 3))
b.dreh([(.075, 0), (.10, .15), (.11, .155), (.11, .18), (.09, .18), (.085, .155), (0, .155)], .19, .25, 9, 'ton')
strauch(b, .19, .30, .25, .14, 'busch_h', 3)

b = K.teil('anbau_topf2', 'anbau', platz='mitte', an=['eg_koshi', 'eg_oyako', 'eg_wand'], hoehe=0, anteil=.2)       # blauer Kübel mit hohem Strauch, daneben eine niedrige Schale
b.dreh([(.11, 0), (.155, .10), (.165, .24), (.15, .29), (.165, .30), (.15, .305), (.14, .27), (0, .27)], .10, .30, 10, 'topfblau')
for x, z in ((.08, .29), (.13, .32), (.10, .33)):
    b.stab((x, .27, z), (x, .62, z), .014, 'holz_o')
strauch(b, .10, .68, .30, .20, 'busch', 9, 1.25)
b.dreh([(.07, 0), (.12, .07), (.13, .11), (.115, .11), (.10, .08), (0, .08)], -.21, .24, 12, 'ton')
strauch(b, -.21, .15, .24, .105, 'busch_h', 5, .7)

b = K.teil('anbau_shime', 'anbau', platz='mitte', an=['eg_tuer', 'eg_tuer_wand'], hoehe=2.3, anteil=.3)     # Shimenawa: Strohseil mit weißen Papierstreifen
b.quader(-.26, -.025, .03, .26, .025, .075, 'stroh', ohne='h')
for x in (-.15, 0, .15):
    Q(b, [(x - .028, -.07, .078), (x + .012, -.07, .078), (x + .012, .0, .078), (x - .028, .0, .078)], 'weiss', 'sh1')
    Q(b, [(x - .012, -.15, .08), (x + .028, -.15, .08), (x + .028, -.07, .08), (x - .012, -.07, .08)], 'weiss', 'sh2')
for x in (-.23, .23):
    b.quader(x - .02, -.20, .035, x + .02, -.02, .07, 'stroh', ohne='ho')

b = K.teil('anbau_bank', 'anbau', platz='mitte', an=['laden', 'noren'], hoehe=0, anteil=.22)   # Bank mit rotem Filz vor Läden und Teehäusern
b.quader(-.78, .40, .46, .78, .455, .86, 'holz_q')
for x in (-.66, .66):
    b.quader(x - .035, 0, .74, x + .035, .40, .81, 'holz', ohne='ou')
    b.quader(x - .035, 0, .51, x + .035, .40, .58, 'holz', ohne='ou')
Q(b, [(-.62, .459, .862), (.62, .459, .862), (.62, .459, .47), (-.62, .459, .47)], 'filz')
vorn(b, -.62, .29, .62, .459, .864, 'filz')

b = K.teil('anbau_koma', 'anbau', platz='mitte', an=['eg_koshi', 'eg_oyako', 'eg_grob', 'eg_wand'], hoehe=0, anteil=.17)   # Komayose: niedriger Holzzaun vor den Gittern der Teehäuser
for i, x in enumerate((-.80, -.533, -.267, 0, .267, .533, .80)):
    h, w = (.92, .036) if i in (0, 6) else (.80, .023)
    b.quader(x - w, 0, .46 - w, x + w, h, .46 + w, 'holz', ohne='hu' if i not in (0, 6) else 'u')
for y in (.24, .60):
    b.quader(-.80, y - .025, .445, .80, y + .025, .475, 'holz_q', ohne='lr')
for x in (-.80, .80):
    for y in (.24, .60):
        b.quader(x - .014, y - .025, .04, x + .014, y + .025, .43, 'holz_q', ohne='hv')
b.quader(-.86, .92, .42, .86, .955, .50, 'holz_q', ohne='h')

# ---------- Kura: weißes Lagerhaus ----------
SB = 5 * NA * math.sqrt(2)   # fünf Rauten: das Muster geht von Stück zu Stück auf
b = K.teil('kura_sockel', 'sockel', breite=SB, boden=1)       # Platten und Abschluss in einer Ebene, 5 cm vor der Wand: so schließen sich die Stücke an der Hausecke zu einer Kante
b.profil([(.05, 0), (.05, 1.24)], 0, SB, 'namako')
b.profil([(.05, 1.24), (.05, 1.33), (0, 1.36)], 0, SB, 'kalk')
enden(b, [(0, 0), (.05, 0), (.05, 1.33), (0, 1.36)], 0, SB, 'kalk', 'sockel')

KR = [(.19, 0), (.19, .09), (.11, .09), (.11, .05), (.05, .05), (.05, .012), (0, .012), (0, -.22)]   # gestufter Putzrahmen


def laden_dick(b, xa, xb, y0, y1, z0=0.):
    """Feuerfester Fensterladen aus Putz, offen an die Wand geklappt: zwei Stufen, die in den Rahmen greifen"""
    b.quader(xa, y0, z0, xb, y1, z0 + .09, 'kalk', ohne='h')
    b.quader(xa + .05, y0 + .05, z0 + .09, xb - .05, y1 - .05, z0 + .14, 'kalk', ohne='h')
    for y in (y0 + (y1 - y0) * .25, y0 + (y1 - y0) * .75):
        xi = xa if abs(xa) < abs(xb) else xb
        vorn(b, xi - .05, y - .025, xi + .05, y + .025, z0 + .093, 'eisen', 'band')


def kura_fenster(name, zu):
    W, H = .62, .82
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    b = K.teil(name, 'og', loch=L, sitz=1.0, gewicht=1 if zu else 3, familie='kura')
    b.zug(KR, L, 'kalk')
    b.quader(-W / 2 - .27, H + .23, 0, W / 2 + .27, H + .29, .20, 'kalk', ohne='h')   # kleines Schutzdach aus Putz
    if zu:
        for xa, xb in ((-W / 2 + .003, -.003), (.003, W / 2 - .003)):
            b.quader(xa, .003, -.06, xb, H - .003, .05, 'kalk', ohne='h')
        b.scheibe(L, -.06, 'dunkel')
        b.quader(-.2, H / 2 - .02, .05, .2, H / 2 + .02, .065, 'eisen', ohne='h')
    else:
        b.scheibe(L, -.2, 'dunkel')
        for x in (-.16, 0, .16):
            b.stab((x, 0, -.12), (x, H, -.12), .022, 'eisen')
        laden_dick(b, -W / 2 - .19 - .37, -W / 2 - .19, -.02, H + .02)
        laden_dick(b, W / 2 + .19, W / 2 + .19 + .37, -.02, H + .02)
    return b


kura_fenster('kura_fenster', False)
kura_fenster('kura_fenster_zu', True)

# Wandfeld ohne Öffnung: nur die eisernen Haken (Orekugi) auf Putzbuckeln, an denen bei Arbeiten das Gerüst hängt. Ein Lagerhaus hat wenige kleine Luken
b = K.teil('kura_haken', 'og', sitz=1.45, gewicht=1.5, familie='kura')
for x, y in ((-.62, 0.), (.62, 0.), (0., .62)):       # drei Haken in zwei Reihen; das Feld ist damit hoch genug, um auch in der flachen Fassung als Wandfeld mit Zubehör zu zählen
    b.quader(x - .075, y - .075, 0, x + .075, y + .075, .022, 'kalk', ohne='h')
    b.quader(x - .045, y - .045, .022, x + .045, y + .045, .04, 'kalk', ohne='h')
    b.stab((x, y, .04), (x, y, .13), .022, 'eisen')
    b.stab((x, y + .011, .119), (x, y + .10, .119), .022, 'eisen')

WK, HK = 1.16, 2.0
LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
b = K.teil('kura_tuer', 'eg', art='tuer', loch=LK, sitz=.12, gewicht=1, boden=1, breit=1)
b.zug(KR, LK, 'kalk')
b.scheibe(LK, -.2, 'bretter')
b.quader(-.012, 0, -.2, .012, HK, -.18, 'holz', ohne='hou')
for y in (.5, 1.5):
    b.quader(-WK / 2, y - .035, -.2, WK / 2, y + .035, -.188, 'eisen', ohne='hlr')
laden_dick(b, -WK / 2 - .19 - .62, -WK / 2 - .19, -.02, HK + .02)
laden_dick(b, WK / 2 + .19, WK / 2 + .19 + .62, -.02, HK + .02)
b.quader(-WK / 2 - .3, -.12, 0, WK / 2 + .3, -.004, .42, 'granit', ohne='hu')

KN, KU = 28, .32   # Dach des Kura
kt = math.tan(R(KN))
b = K.teil('kura_sims', 'sims', breite=ZB, traufe=1)   # dicker Putzwulst unter kurzem Dachrand
ye = .04 - KU * kt
wulst = [(0, -.62), (.05, -.62), (.05, -.46), (.12, -.40), (.12, -.28), (KU - .02, ye - .06), (KU + .012, ye - .06), (KU + .012, ye - .005)]
b.profil(wulst, 0, ZB, 'kalk')
ziegelbahn(b, NZ, KU - .2, .04 - (KU - .2) * kt - .06, KU + .04, .04 - (KU + .04) * kt + .03, KU + .012, 'siegel_kura')
enden(b, wulst + [(0, .02)], .003, ZB - .003, 'kalk')
ohne_vorsprung(b)

# ---------- Tempelmauer (Tsuijibei): Steinfuß, heller Putz (die Wand der Seite) mit fünf weißen Streifen, Holzpfosten alle vier Meter, Tor, Ziegelkrone ----------
MH = 2.3
b = K.teil('mauer_sockel', 'sockel', breite=2.0, boden=1)
b.profil([(.09, 0), (.09, .44), (.07, .47), (0, .48)], 0, 2.0, 'ishigaki')
enden(b, [(0, 0), (.09, 0), (.09, .44), (.07, .47), (0, .48)], 0, 2.0, 'granit', 'mauer')
b = K.teil('mauer_streifen', 'lauf', breite=2.0, ebene=[0], ecke=0)
for i in range(5):
    vorn(b, 0, .80 + i * .25, 2.0, .855 + i * .25, .006, 'weiss', 'streif')
b = K.teil('mauer_pfosten', 'eg', art='fenster', gewicht=1, sitz=0)
b.quader(-.09, .49, 0, .09, MH - .20, .035, 'holz', ohne='hou')
b = K.teil('mauer_ecke', 'ecke')
b.quader(-.11, .48, 0, .11, MH, .035, 'holz', ohne='hou')      # steht auf dem Steinfuß, nicht in ihm
Q(b, [(-.11, 0, 0), (.11, 0, 0), (.11, 0, .035), (-.11, 0, .035)], 'holz')      # liegt unsichtbar am Boden im Stein: das Haussystem misst ab dem Boden, sonst steht der Pfosten 60 cm über das Dach hinaus

WT, HT = 1.72, 1.92
LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
b = K.teil('mauer_tor', 'eg', art='tuer', loch=LT, sitz=.10, gewicht=1, boden=1, breit=1)
b.scheibe(LT, -.10, 'dunkel')
for s in (-1, 1):
    xa, xb = (-WT / 2, -.006) if s < 0 else (.006, WT / 2)
    vorn(b, xa, .02, xb, HT, -.05, 'bretter')
    for y in (.30, .96, 1.62):                                   # Eisenbänder mit gewölbten Nagelköpfen (Chichi-Kanamono): flach aufgemalt blieb das Tor ein Brett
        b.quader(xa, y - .045, -.05, xb, y + .045, -.036, 'eisen', ohne='hlr')
        for i in range(3):
            x = xa + (xb - xa) * (i + .5) / 3
            fuss = [(x + .030 * math.cos(R(t)), y + .030 * math.sin(R(t)), -.036) for t in range(0, 360, 60)]
            kopf = [(x + .015 * math.cos(R(t)), y + .015 * math.sin(R(t)), -.012) for t in range(0, 360, 60)]
            for j in range(6):
                Q(b, [fuss[j], fuss[(j + 1) % 6], kopf[(j + 1) % 6], kopf[j]], 'schwarz', 'nagelf%d' % j)
            Q(b, kopf, 'schwarz', 'nagel')
    if s > 0:                                                    # Schlagleiste am rechten Flügel deckt die Fuge
        b.quader(-.03, .02, -.05, .03, HT, -.028, 'holz', ohne='hou')
    b.quader(s * (WT / 2) - (.0 if s > 0 else .16), 0, -.10, s * (WT / 2) + (.16 if s > 0 else .0), HT, .07, 'holz', ohne='huo')      # steht auf der Schwelle, trägt den Balken
b.quader(-WT / 2 - .24, HT, -.10, WT / 2 + .24, HT + .14, .09, 'holz_q', ohne='h')
b.quader(-WT / 2 - .16, -.10, -.10, WT / 2 + .16, .0, .34, 'granit', ohne='hu')

MN, MU = 30, .30
traufe('mauer_sims', MU, math.tan(R(MN)), (-.20, -.07, .07), (.04, .045), MU)      # Ziegelwellen bis an die Wand: darüber bleibt nur die Dachfläche des Hauses bis zum First

jh.ordne(K)
jh.bilanz(K)


# ---------- Dachkachel: Kawara als echte Form gebaut und von oben abgebacken ----------
def backe_kawara(ordner, n):
    sc = K.sc
    nx, ny, STUFE = 20, 12, .024
    welle = lambda u: -.019 * math.sin(math.pi * u / .68) ** 2 if u < .68 else .027 * math.sin(math.pi * (u - .68) / .32)
    bm = bmesh.new()
    oben = None
    for r in range(-1, 10):   # hangaufwärts = +Y; jede Reihe liegt mit ihrem unteren Ende auf der Reihe darunter
        git = []
        for j in range(ny + 1):
            t = j / ny
            git.append([bm.verts.new(((c + (i / nx if i < nx else 1.)) * PX, (r + t) * RL + (.014 if j == 0 else 0.), welle(i / nx if i < nx else 0.) + STUFE * (1 - t))) for c in range(-1, 9) for i in range(nx + (1 if c == 8 else 0))])
        for j in range(ny):
            for i in range(len(git[0]) - 1):
                bm.faces.new((git[j][i], git[j][i + 1], git[j + 1][i + 1], git[j + 1][i]))
        if oben:
            for i in range(len(git[0]) - 1):
                bm.faces.new((oben[i], oben[i + 1], git[0][i + 1], git[0][i]))
        oben = git[ny]
    for f in bm.faces:
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('ziegelfeld')
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=R(40))
    hoch = bpy.data.objects.new('ziegelfeld', me)
    sc.collection.objects.link(hoch)
    mat = bpy.data.materials.new('ziegelfeld')
    k = rampe.Knoten(mat)
    sp, rh = k.math('DIVIDE', k.x, PX), k.math('DIVIDE', k.z, RL)
    c, r = ziegelton(k, k.math('WRAP', k.math('FLOOR', sp), 8, 0), k.math('WRAP', k.math('FLOOR', rh), 9, 0), k.math('FRACT', rh))
    mulde = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', sp), .34)), 0, .3, .8, 1.)   # Staub und Wasserlauf in der Mulde
    fs = k.math('FRACT', sp)
    naht = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', fs, .70)), 0, .04, .5, 1.)                        # Kehle zwischen Mulde und Wulst
    stoss = k.spanne(k.math('MINIMUM', fs, k.math('SUBTRACT', 1., fs)), 0, .03, .55, 1.)                     # Stoß zum Nachbarziegel
    wulst = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', fs, .85)), 0, .13, 1.16, 1.)                      # der Wulst fängt das Licht
    f = k.mal(k.mal(mulde, naht), k.mal(stoss, wulst))
    c = k.farbmal(c, k.vek(f, f, f))
    k.fertig(c, r, None)
    me.materials.append(mat)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UVMap')
    f = bm.faces.new([bm.verts.new(p) for p in ((0, 0, 0), (ZB, 0, 0), (ZB, ZB, 0), (0, ZB, 0))])
    for l, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uvl].uv = q
    pm = bpy.data.meshes.new('ziel')
    bm.to_mesh(pm)
    bm.free()
    ziel = bpy.data.objects.new('ziel', pm)
    sc.collection.objects.link(ziel)
    zm = bpy.data.materials.new('ziel')
    zk = rampe.Knoten(zm)
    zk.fertig((.5, .5, .5), .5)
    pm.materials.append(zm)
    alt = sc.world.light_settings.distance
    sc.world.light_settings.distance = .2
    aus = {}
    for name, art, proben, kw in (('c', 'DIFFUSE', 16, {'pass_filter': {'COLOR'}}), ('r', 'ROUGHNESS', 4, {}), ('n', 'NORMAL', 16, {}), ('ao', 'AO', 128, {})):
        img = bpy.data.images.new('k' + name, n, n, alpha=True, float_buffer=True)
        img.colorspace_settings.name = 'Non-Color'
        zk.ziel.image = img
        zm.node_tree.nodes.active = zk.ziel
        sc.cycles.samples = max(2, proben // 4) if K.schnell else proben
        for o in bpy.context.selected_objects:
            o.select_set(False)
        hoch.select_set(True)
        ziel.select_set(True)
        bpy.context.view_layer.objects.active = ziel
        bpy.ops.object.bake(type=art, margin=0, use_clear=True, target='IMAGE_TEXTURES', use_selected_to_active=True, cage_extrusion=.15, max_ray_distance=.4, **kw)
        aus[name] = pixel(img).copy()
        bpy.data.images.remove(img)
    sc.world.light_settings.distance = alt
    bpy.data.objects.remove(hoch)
    bpy.data.objects.remove(ziel)
    ao = aus['ao'][:, :, 0]
    # Reihen und Wellen stehen im Farbbild: Schatten in Kehle und unter der Stirn, Licht auf dem Wulst. Nur mit dem Relief las sich das Dach als glattes Blech mit Strichraster.
    # Licht ohne Anteil längs der Schräge, damit es stimmt, gleich wie herum die Kachel auf dem Dach liegt; mittlere Helligkeit wie vorher (Farbmessung gegen die Fotos)
    licht = np.clip((aus['n'][:, :, :3] * 2 - 1) @ np.array([-.2, 0., .98], np.float32) / .98, .3, 1.3)
    alt, neu = aus['c'][:, :, :3] * (.5 + .5 * ao)[:, :, None], aus['c'][:, :, :3] * ((.25 + .75 * ao ** 1.6) * (.4 + .6 * licht))[:, :, None]
    farbe = nach_srgb(neu * float(alt.mean() / max(float(neu.mean()), 1e-4)))
    orm = np.stack([ao, aus['r'][:, :, 0], np.zeros_like(ao)], 2)
    os.makedirs(ordner, exist_ok=True)
    schreibe(os.path.join(ordner, 'machiya_kawara_c.webp'), farbe, 88)
    schreibe(os.path.join(ordner, 'machiya_kawara_c_k.webp'), halb(farbe), 86)
    schreibe(os.path.join(ordner, 'machiya_kawara_n.webp'), aus['n'][:, :, :3], 92)
    schreibe(os.path.join(ordner, 'machiya_kawara_orm.webp'), orm, 90)
    schreibe(os.path.join(ordner, 'machiya_kawara.png'), farbe)   # nur zum Ansehen


KD = ['machiya_kawara_c.webp', 'machiya_kawara_c_k.webp', 'machiya_kawara_n.webp', 'machiya_kawara_orm.webp']
lager = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'kawara' + ('_schnell' if K.schnell else ''))   # einmal gebacken, bei Probeläufen wiederverwendet
if os.environ.get('RAMPE_KAWARA') or not all(os.path.exists(os.path.join(lager, d)) for d in KD):
    backe_kawara(lager, 512 if K.schnell else 1024)
for d in KD:
    shutil.copyfile(os.path.join(lager, d), os.path.join(a[1], d))
K.kacheln['dach'] = {'c': KD[0], 'c_k': KD[1], 'n': KD[2], 'orm': KD[3], 'breite': round(ZB, 3)}
K.quellen['machiya_kawara'] = {'id': 'machiya_kawara', 'quelle': 'eigene Form, in Blender gebaut und gebacken (scripts/blender/machiya.py)', 'lizenz': 'CC0 1.0'}
e_ = K.kachel('wand', 'clay_plaster', 2.0, hell=.82)
nw = lade(os.path.join(a[1], e_['n']), None, True)[:, :, :3]      # im Streiflicht warf das Foto Beulen wie Rauputz: Lehmputz ist fein gezogen
schreibe(os.path.join(a[1], 'machiya_wand_n.webp'), .5 + (nw - .5) * np.array([.42, .42, 1.], np.float32), 92)
e_['n'] = 'machiya_wand_n.webp'
K.kachel('holzwand', 'weathered_planks', 2.0)   # Bretterwand: manche Obergeschosse und alle offenen Brandwände (dieselbe Datei wie in alpen, darum ohne eigene Helligkeit)

# ---------- Regeln ----------
HOLZ = ['#8a5149', '#7a4943', '#683d38', '#5b3733', '#4d322f', '#96564b', '#8e403c', '#7c3634', '#8a7d78', '#6f423d', '#5f3b36', '#74493f']   # dunkelbraun bis fast schwarz, Bengara-Rot, silbergrau verwittert
DACH = {'flecken': .12, 'flechten': .06, 'raster': 0}     # große dunkle Flecken lägen auf jedem Dach an derselben Stelle der Kachel
K.regeln = {
    'feld': [1.76, 2.1], 'geschoss': 2.85, 'erdgeschoss': 3.25, 'rand': 0,   # 5 m (Höhe unbekannt) und 7,3 m (zwei Geschosse laut Karte) geben beide zwei Geschosse
    'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .2, 'algen': .05, 'flecken': .25},
    'farben': {'wand': ['#c4ab7c', '#b89f74', '#cdbd98', '#c9b388', '#e2dccb', '#e9e4d7', '#c6c1b4', '#bba57b', '#d3c4a0', '#c2ad84', '#94503c'], 'akzent': HOLZ},
    'dach': {'form': 'sattel', 'zurStrasse': -1, 'neigung': NEIG, 'ueberstand': UE, 'ortgang': .22, 'giebelfenster': .3, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#e8e9ec', '#d4d7dc', '#e9e6df', '#c8ccd2'], 'kamine': 0, **DACH},
    'haus': {'breite': [4.6, 7.6], 'traufsprung': .1},
    'waende': [{'name': 'holzwand', 'kachel': 'holzwand', 'gewicht': .3, 'farben': ['#b3957b', '#9a8069', '#bfa288', '#8a715c'], 'familien': ['fenster'], 'bis': 2, 'abplatzen': 0, 'feucht': .2, 'algen': .05, 'flecken': .3}],
    'brandwand': {'farbe': '#97806c', 'art': 'holzwand'},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .1, 'tueren': {'abstand': 6.5, 'mitte': .25, 'wand': 3.2},
    'glas': {'spiegel': .08},   # Scheiben unter tiefen Vordächern spiegeln kaum Himmel
}
KURA = {
    'feld': [4.4, 6.6], 'geschoss': 2.9, 'erdgeschoss': 3.2, 'rand': .7,      # breite Felder: eine Wand von 5 bis 10 m bekommt ein oder zwei Luken, nicht ein Fensterraster wie ein Wohnhaus
    'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .3, 'algen': .05, 'flecken': .25},
    'farben': {'wand': ['#f1eee4', '#e9e5d9', '#f4f1e8', '#ded9cc'], 'akzent': ['#6b423b', '#7d4c44']},
    'dach': {'form': 'sattel', 'neigung': KN, 'ueberstand': KU, 'ortgang': .28, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#e8e9ec', '#d4d7dc', '#e9e6df', '#c8ccd2'], 'kamine': 0, **DACH},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .5, 'tueren': {'abstand': 40, 'mitte': .7, 'wand': 3},
}
MAUER = {
    'feld': [3.5, 4.5], 'geschoss': 9, 'erdgeschoss': MH, 'rand': .0,
    'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .25, 'algen': .05, 'flecken': .3},
    'farben': {'wand': ['#dbcda6', '#e2d6b4', '#d5c59b', '#e7dfc8'], 'akzent': ['#7d4c44', '#5f3b36']},
    'dach': {'form': 'sattel', 'neigung': MN, 'ueberstand': MU, 'ortgang': .12, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#e8e9ec', '#d4d7dc', '#e9e6df', '#c8ccd2'], 'kamine': 0, **DACH},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 40, 'mitte': .5, 'wand': 3},
}
K.quellen['YujiSyuku'] = {'id': 'YujiSyuku', 'quelle': 'https://github.com/google/fonts/tree/main/ofl/yujisyuku (nur als Bild eingebacken)', 'lizenz': 'SIL OFL 1.1'}
K.fertig(None)
for f_ in LAUB:
    if os.path.exists(f_):
        os.remove(f_)
jh.fern_hell(K, .12, akzent=HOLZ, tief=1.4)     # hinter den Gittern ist es dunkel, auch von weitem

# ---------- Drei Bausätze aus einem Atlas: je eigene JSON und GLB, die Bilder sind dieselben ----------
pj = os.path.join(a[1], 'machiya.json')
js = json.load(open(pj, encoding='utf-8'))
nach = {t['name']: t for t in js['teile']}
netze = {b.name: K._netz(b) for b in K.teile}


def satz(name, regeln, teile):
    """teile: Liste von Namen oder (Name, Änderungen): so dient ein Teil in zwei Rollen"""
    ts = []
    for t in teile:
        t, mehr = (t, {}) if isinstance(t, str) else t
        ts.append({**nach[t], **mehr})
    d = {**js, 'name': name, 'regeln': regeln, 'teile': ts}
    json.dump(d, open(os.path.join(a[1], name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    namen = list(dict.fromkeys(t['name'] for t in ts))
    schreibe_glb(os.path.join(a[1], name + '.glb'), [netze[n] for n in namen])
    print('Satz %s: %d Teile, %d Dreiecke' % (name, len(ts), sum(nach[n]['dreiecke'] for n in namen)))


haupt = [b.name for b in K.teile if not b.name.startswith(('kura_', 'mauer_'))]
satz('machiya', K.regeln, haupt)
satz('machiya_kura', KURA, ['kura_sockel', 'kura_fenster', 'kura_fenster_zu', 'kura_haken', ('kura_haken', {'rolle': 'eg', 'art': 'fenster', 'sitz': 2.3, 'gewicht': 1}), 'kura_tuer', 'kura_sims', 'dach_first', 'dach_first_ende'])
satz('machiya_mauer', MAUER, ['mauer_sockel', 'mauer_streifen', 'mauer_pfosten', 'mauer_ecke', 'mauer_tor', 'mauer_sims', 'dach_first', 'dach_first_ende'])

# ---------- Vorschau: Hauptsatz, dann Kura ----------
if len(a) > 2:
    alle = K.teile
    K.teile = [b for b in alle if b.name in haupt]
    eg = ['eg_koshi', 'eg_noren1', 'eg_keramik1', 'eg_tuer', 'eg_suess1', 'eg_grob', 'eg_noren2', 'eg_stoff1', 'eg_tuer_wand', 'eg_tee1']
    eg2 = ['eg_noren3', 'eg_noren4', 'eg_noren5', 'eg_noren6', 'eg_noren7', 'eg_noren8', 'eg_keramik2', 'eg_suess2', 'eg_stoff2', 'eg_tee2']
    K.vorschau(a[2], [eg, ['og_mushiko', 'og_sudare', 'og_fenster', 'og_mushiko', 'og_sudare_zu'] * 2], wand=(.56, .40, .19), akzent=(.16, .10, .07), feld=BW)
    K.vorschau(a[2].replace('.png', '-b.png'), [eg2, ['og_mushiko_lang', 'og_fenster'] * 5], wand=(.56, .40, .19), akzent=(.16, .10, .07), feld=BW)
    K.teile = [b for b in alle if b.name.startswith('kura_')]
    K.regeln = {**KURA, 'feld': [3.2, 3.2]}
    K.vorschau(a[2].replace('.png', '-kura.png'), [['kura_fenster_zu', 'kura_tuer', None], ['kura_fenster', 'kura_fenster_zu', 'kura_fenster']], wand=(.86, .84, .78), akzent=(.07, .055, .045))
    K.teile = alle
