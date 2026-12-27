# Bausatz Mittelmeer: Italien außerhalb Venedigs, Spanien, Portugal, Südfrankreich, Kroatien, türkische Westküste.
# Zwei Sätze mit je einem Teile-Bild, daraus mehrere Spielarten (eigene Regeln, gleiche Bilder):
#   mittelmeer (Stadt: Fugenputz im Erdgeschoss, Fenstertüren, Eisenbalkone, Rollläden, schweres Kranzgesims), mittelmeer_flach (Dachterrassen),
#   mittelmeer_azulejo (Lissabon: Wand aus Fliesen), mittelmeer_dorf (Dorfhäuser, Putz über Bruchstein, Génoise-Traufe), mittelmeer_stein (Bruchstein), mittelmeer_ligurien (bunt, gemalte Rahmen)
# Aufruf: blender -b --factory-startup -P mittelmeer.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]     RAMPE_NUR=stadt|dorf backt nur einen der beiden Sätze, RAMPE_NUR=kacheln schreibt nur die eigenen Wand- und Dachbilder
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb

a = argumente()
NUR = os.environ.get('RAMPE_NUR', '')
DACHTON = ['#ffffff', '#f1e2d4', '#fff0de', '#e4d2c2', '#f8e6d6', '#ecdccf', '#ffffff', '#dcc6b4']   # je Haus ein Ton: alte und neuere, hellere und dunklere Ziegeldächer nebeneinander
V = lambda *p: np.array(p, float)
DRECK = (.10, .085, .07)
K = None


# ---------- eigene Materialien ----------
def stein_mat(name, tex, breite, hell, farbe, fugen=None, dichte=1., patina=.45, moos=0., schmutz=.8, streifen=.55):
    """Werkstein aus einem Foto, farblos gestellt und neu getönt. fugen = (Lagenhöhe, Quaderlänge, Fugenbreite): eingeschnittene Lager- und versetzte Stoßfugen wie beim Fugenputz der Erdgeschosse"""
    k = K._neu(name, None, dichte)
    c = k.farbmal(k.farbmal(k.bild(K._tex(tex, 'color'), breite), tuple(float(hell / max(x, .02)) for x in K._mittel(tex))), farbe)
    r = k.spanne(k.grau(k.bild(K._tex(tex, 'rough'), breite, True)), 0, 1, .64, .88)
    if patina:
        pt = k.spanne(k.plus(k.rauschen(1.6, 4, .6, versatz=11.3), k.mal(k.rauschen(9, 3, versatz=12.9), .25)), .52, .80, 0, patina, weich=True)
        c = k.mix(pt, c, (.20, .19, .17))
    m = None
    if fugen:
        hoch, lang, fb = fugen
        reihe = k.math('FLOOR', k.math('DIVIDE', k.y, hoch))
        fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, hoch)), .5))
        fx = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.plus(k.math('DIVIDE', k.x, lang), k.mal(k.math('MODULO', k.math('ABSOLUTE', reihe), 2.), .5))), .5))
        m = k.math('MAXIMUM', k.spanne(fy, .5 - fb / 2 / hoch, .5, 0, 1), k.spanne(fx, .5 - fb * .6 / 2 / lang, .5, 0, 1))   # 1 in der Fuge
        # jeder Quader eine Spur anders: das Rauschen wird an der Quadermitte abgelesen
        c = k.farbmal(c, k.vek(*[k.spanne(m, 0, 1, 1., .40)] * 3))
    c, r, nrm = K._altern(k, c, r, schmutz, .13, streifen, moos, DRECK, .006, 0, None)
    if m is not None:
        nrm = k.relief(k.math('SUBTRACT', 1., m), 1., .024, nrm)
    nrm = k.relief(k.grau(k.bild(K._tex(tex, 'disp'), breite, True)), .45, .012, nrm)
    k.fertig(c, r, nrm)
    return name


def genoise_mat(name, unten=False, p=.165, h=.075, yoff=.07, R=.066, wand=.015):
    """Génoise: Reihen vermörtelter Hohlziegel unter der Traufe, von vorn als Bögen über dunklen Höhlungen zu sehen. unten: Untersicht einer Reihe"""
    k = K._neu(name, None, 1.)
    yy = k.plus(k.y, yoff + (.012 if unten else 0.))
    reihe = k.math('FLOOR', k.math('DIVIDE', yy, h))
    u = k.mal(k.math('SUBTRACT', k.math('FRACT', k.plus(k.math('DIVIDE', k.x, p), k.mal(k.math('MODULO', k.math('ABSOLUTE', reihe), 2.), .5))), .5), p)
    if unten:
        d = k.math('ABSOLUTE', u)
    else:
        v = k.mal(k.math('FRACT', k.math('DIVIDE', yy, h)), h)
        d = k.math('SQRT', k.plus(k.math('POWER', u, 2.), k.math('POWER', v, 2.)))
    ring = k.mal(k.spanne(d, R - wand - .003, R - wand, 0, 1), k.spanne(d, R, R + .003, 1, 0))
    hohl = k.spanne(d, R - wand - .003, R - wand, 1, 0)
    ton = k.mix(k.spanne(k.rauschen(2.6, 2, versatz=3.3), .3, .7), (.42, .17, .08), (.64, .33, .17))
    moertel = k.mix(k.spanne(k.rauschen(6, 3, versatz=1.2), .3, .7), (.50, .45, .36), (.66, .61, .50))
    c = k.mix(k.mal(hohl, .8), k.mix(ring, moertel, ton), (.07, .055, .045))
    c, r, nrm = K._altern(k, c, .9, .7, .1, .45, 0, DRECK, .004, 0, None)
    nrm = k.relief(k.plus(ring, k.mal(k.math('SUBTRACT', 1., hohl), .6)), 1., .02, nrm)
    k.fertig(c, r, nrm)
    return name


def streifen_mat(name, breite=.13, tint='akzent'):
    """Markisenstoff: Ton in Ton gestreift, die Farbe kommt vom Haus"""
    k = K._neu(name, tint, .5)
    s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, breite * 2)), .5)), .24, .26, 0, 1)
    c = k.mix(s, (.92, .90, .84), (.50, .50, .50))
    c, r, nrm = K._altern(k, c, .88, .45, .1, .35, 0, DRECK, .003, 0, None)
    k.fertig(c, r, nrm)
    return name


def klima_mat(name, cx, cy, rad=.2):
    """Vorderseite eines Klimageräts: helles Blech mit rundem Lüftergitter"""
    k = K._neu(name, None, .8)
    d = k.math('SQRT', k.plus(k.math('POWER', k.math('SUBTRACT', k.x, cx), 2.), k.math('POWER', k.math('SUBTRACT', k.y, cy), 2.)))
    rund = k.spanne(d, rad - .008, rad, 1, 0)
    ringe = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', d, .022)), .5)), .18, .3, .25, 1.)
    nabe = k.spanne(d, .045, .05, 1, 0)
    c = k.mix(rund, (.70, .70, .66), k.farbmal((.11, .11, .12), k.vek(ringe, ringe, ringe)))
    c = k.mix(nabe, c, (.55, .55, .53))
    c, r, nrm = K._altern(k, c, .5, .6, .08, .6, 0, DRECK, .004, 0, None)
    nrm = k.relief(k.math('SUBTRACT', 1., rund), 1., .012, nrm)
    k.fertig(c, r, nrm)
    return name


def blumen_mat(name):
    """Topfpflanze: dunkles Laub mit roten Blüten (Geranien, Oleander)"""
    k = K._neu(name, None, .8)
    laub = k.mix(k.spanne(k.rauschen(34, 3, versatz=2.2), .3, .7), (.035, .075, .02), (.11, .19, .05))
    blau = k.spanne(k.rauschen(15, 2, versatz=7.1), .58, .64, 0, 1)
    c = k.mix(blau, laub, k.mix(k.spanne(k.rauschen(3, 1, versatz=5.5), .4, .6), (.62, .05, .04), (.75, .22, .28)))
    nrm = k.relief(k.rauschen(40, 3, versatz=9.9), 1., .03)
    k.fertig(c, .7, nrm)
    return name


def schilf_mat(name):
    """Schilfmatte als Sonnenschutz über der Pergola: Halme laufen von der Wand weg, alle paar Handbreit ein Bindedraht"""
    k = K._neu(name, None, .8)
    halm = k.spanne(k.rauschen(90, 2, .5, sz=.02, versatz=4.1), .3, .7)
    c = k.mix(halm, (.36, .27, .13), (.66, .54, .31))
    c = k.mix(k.mal(k.spanne(k.rauschen(2.2, 3, versatz=8.3), .45, .75), .5), c, (.30, .25, .17))   # vergraute Stellen
    draht = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.z, .32)), .5)), .465, .5, 0, 1)
    c = k.mix(k.mal(draht, .6), c, (.10, .08, .06))
    nrm = k.relief(halm, 1., .008)
    k.fertig(c, .85, nrm)
    return name


def fugen_kachel(schluessel, tex, breite, reihen=6, steine=2, hell=.82, n=1024, f=.024, tiefe=.024):
    """Kachelbares Wandbild für das Erdgeschoss: Quaderputz mit eingeschnittenen Lagerfugen und versetzten Stoßfugen, farblos gestellt wie der Wandputz.
    Entsteht aus einem Foto der Sammlung; die Fugen kommen als Schatten ins Farbbild und als Kerbe ins Reliefbild"""
    lin = von_srgb(lade(K._tex(tex, 'color'), n)[:, :, :3])
    lin = (lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) - 1) * .4 * hell + hell
    putz = von_srgb(lade(K._tex('yellow_plaster', 'color'), n)[:, :, :3])
    lin = lin * (.55 + .45 * putz / np.maximum(putz.reshape(-1, 3).mean(0), .02))
    y, x = np.meshgrid((np.arange(n) + .5) / n * breite, (np.arange(n) + .5) / n * breite, indexing='ij')   # Meter, Zeile 0 ist unten
    p, q = breite / reihen, breite / steine
    ry = (y / p + .5) % 1. - .5                                        # Lage zur nächsten Lagerfuge, in Reihenhöhen
    reihe = np.floor(y / p)
    rx = ((x / q + (reihe % 2) * .5) + .5) % 1. - .5                   # Lage zur nächsten Stoßfuge, jede zweite Reihe versetzt
    gy, gx = np.clip(1 - np.abs(ry) * p / f, 0, 1), np.clip(1 - np.abs(rx) * q / (f * .55), 0, 1)
    stein = np.floor(x / q + (reihe % 2) * .5) * 7.13 + reihe * 3.71   # jeder Quader eine Spur anders
    ton = 1 + (np.sin(stein * 12.9898) * 43758.5453 % 1. - .5) * .05
    lin = lin * ton[:, :, None] * (1 - .66 * np.maximum(gy, gx * .7) ** .8)[:, :, None]
    lin = lin * (1 + .10 * np.clip(1 - np.abs(ry * p + f * 1.5) / f, 0, 1))[:, :, None]   # helle Kante unter der Fuge, wo das Licht aufliegt
    c = nach_srgb(lin).astype(np.float32)
    name = 'mittelmeer_%s' % schluessel
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    nm = lade(K._tex(tex, 'normal'), n, True)[:, :, :3] * 2 - 1
    st = tiefe / f
    nm[:, :, 1] -= np.where(gy > 0, np.sign(ry), 0) * st * .9
    nm[:, :, 0] -= np.where((gx > 0) & (gy <= 0), np.sign(rx), 0) * st * .6
    nm = nm / np.linalg.norm(nm, axis=2, keepdims=True)
    schreibe(os.path.join(K.aus, name + '_n.webp'), (nm * .5 + .5).astype(np.float32), 92)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'n': name + '_n.webp', 'breite': breite}


def eigene_kachel(schluessel, tex, breite, name, hell=None, relief=1., n=1024):
    """Wie K.kachel, aber unter eigenem Dateinamen und mit gedämpftem Relief: für Fotos, die erst nach einer Korrektur passen"""
    c = lade(K._tex(tex, 'color'), n)[:, :, :3]
    if hell:
        lin = von_srgb(c)
        c = nach_srgb(lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell).astype(np.float32)
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    nm = lade(K._tex(tex, 'normal'), n, True)[:, :, :3] * 2 - 1
    nm[:, :, :2] *= relief
    nm = nm / np.linalg.norm(nm, axis=2, keepdims=True)
    schreibe(os.path.join(K.aus, name + '_n.webp'), (nm * .5 + .5).astype(np.float32), 92)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'n': name + '_n.webp', 'breite': breite}


def dach_kachel(schluessel, tex, breite, n=1024):
    """Dachbild aus Mönch-und-Nonne-Ziegeln, nachgetönt: das Foto ist grell orange; alte Dächer am Mittelmeer sind blasser, mit ockerfarbenen, grauen und dunklen Ziegeln und hellen Flechtenflecken"""
    e = K.kachel(schluessel, tex, breite, n=n, orm=True)
    lin = von_srgb(lade(K._tex(tex, 'color'), n)[:, :, :3])
    lum = (lin * np.array([.3, .59, .11], np.float32)).sum(2, keepdims=True)
    v, u = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n, indexing='ij')

    def wolke(saat):      # weiche Flecken, die an den Rändern der Kachel nahtlos weiterlaufen
        r, w = np.random.RandomState(saat), 0.
        for a, b2 in ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (2, 3), (3, 1), (3, 4), (5, 2)):
            w = w + np.sin(2 * math.pi * (a * u * r.choice((-1, 1)) + b2 * v) + r.rand() * 6.28) / math.hypot(a, b2)
        return np.clip(w / 3.2 + .5, 0, 1)[:, :, None]
    lin = lin * .56 + lum * np.array([1.26, .95, .69], np.float32) * .44
    lin = lin * (.88 + .24 * wolke(3))
    fl = np.clip((wolke(8) - .62) / .2, 0, 1) * np.clip((lum - .12) / .2, 0, 1)
    lin = lin * (1 - .45 * fl) + np.array([.52, .50, .40], np.float32) * lum / .3 * .45 * fl
    c = nach_srgb(lin).astype(np.float32)
    name = 'mittelmeer_%s' % schluessel
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    K.kacheln[schluessel] = dict(e, c=name + '_c.webp', c_k=name + '_c_k.webp')


# ---------- Bauhilfen ----------
class Lage:
    """Bezugsrahmen in beliebiger Lage: a nach rechts, b nach oben, c = a x b nach vorn. Für Ladenflügel, die von der Wand abstehen oder ausgestellt sind"""

    def __init__(self, b, O, A, B):
        self.b, self.O = b, V(*O)
        self.A, self.B = V(*A) / np.linalg.norm(A), V(*B) / np.linalg.norm(B)
        self.C = np.cross(self.A, self.B)

    def p(self, x, y, z=0.):
        return tuple(self.O + self.A * x + self.B * y + self.C * z)

    def vorn(self, x0, y0, x1, y1, z, mat):
        self.b.viereck(self.p(x0, y0, z), self.p(x1, y0, z), self.p(x1, y1, z), self.p(x0, y1, z), mat)

    def hinten(self, x0, y0, x1, y1, z, mat):
        self.b.viereck(self.p(x1, y0, z), self.p(x0, y0, z), self.p(x0, y1, z), self.p(x1, y1, z), mat)

    def rand(self, x0, y0, x1, y1, z0, z1, mat, ohne=''):
        p = self.p
        if 'l' not in ohne:
            self.b.viereck(p(x0, y0, z0), p(x0, y0, z1), p(x0, y1, z1), p(x0, y1, z0), mat)
        if 'r' not in ohne:
            self.b.viereck(p(x1, y0, z1), p(x1, y0, z0), p(x1, y1, z0), p(x1, y1, z1), mat)
        if 'o' not in ohne:
            self.b.viereck(p(x0, y1, z1), p(x1, y1, z1), p(x1, y1, z0), p(x0, y1, z0), mat)
        if 'u' not in ohne:
            self.b.viereck(p(x0, y0, z0), p(x1, y0, z0), p(x1, y0, z1), p(x0, y0, z1), mat)


def fluegel(b, O, A, B, w, h, seiten='v', art='lam', quer=1, d=.032, r=.055, rand=True, ohne=''):
    """Ladenflügel als Platte. O = untere Ecke am Band, A = Richtung der Breite, B = Richtung der Höhe; 'v' ist die Seite, auf die A x B zeigt.
    art 'lam': Rahmen mit Lamellenfeldern, 'brett': Bretter, auf der Rückseite mit Querleisten"""
    L = Lage(b, O, A, B)
    if rand:
        L.rand(0, 0, w, h, -d / 2, d / 2, 'lack', ohne + 'o')
    for s in seiten:
        f, e, ei = (L.vorn, d / 2, d * .12) if s == 'v' else (L.hinten, -d / 2, -d * .12)
        if art == 'brett':
            f(0, 0, w, h, e, 'bretter')
            continue
        f(0, 0, r, h, e, 'lack')
        f(w - r, 0, w, h, e, 'lack')
        ys = [0, r * 1.3] + sum(([h * (i + 1) / (quer + 1) - r * .6, h * (i + 1) / (quer + 1) + r * .6] for i in range(quer)), []) + [h - r, h]
        for i in range(0, len(ys), 2):
            f(r, ys[i], w - r, ys[i + 1], e, 'lack')
        for i in range(1, len(ys) - 1, 2):
            f(r, ys[i], w - r, ys[i + 1], ei, 'lamellen')
    return L


def laden_auf(b, w, h, seite, winkel=10., y0=.03, quer=1, z0=.045, beid=False, art='lam', breit=None):
    """Offener Laden neben dem Fenster, um `winkel` Grad von der Wand abstehend; seite -1 links, 1 rechts"""
    c, s, d = math.cos(math.radians(winkel)), math.sin(math.radians(winkel)), .032
    return fluegel(b, (seite * (w / 2 + .012), y0, z0 + d / 2), (seite * c, 0, s), (0, 1, 0), breit or w / 2 - .005, h - y0 - .02, seiten='vh' if beid else ('v' if seite > 0 else 'h'), quer=quer, d=d, art=art)


def laden_zu(b, w, h, seite, y0=.012, quer=1, z=-.07, art='lam'):
    """Geschlossener Flügel in der Laibung"""
    return fluegel(b, (-w / 2 + .006 if seite < 0 else .003, y0, z), (1, 0, 0), (0, 1, 0), w / 2 - .009, h - y0 - .012, seiten='v', quer=quer, rand=False, art=art)


def vstab(b, x, y0, y1, z, d=.02, mat='eisen', quer=0):
    """Gitterstab, über Eck gestellt: zwei Flächen mit der Kante zur Straße. quer -1 / 1: Stab eines Seitengeländers, Kante nach links / rechts; dann ist x die Tiefe und z die Lage an der Wand entlang"""
    o, l, s, d = b._insel(), (y1 - y0) / 2.5, d * .7, d * 2.5
    P = (lambda u, y, w: (u, y, w)) if not quer else (lambda u, y, w: (z + quer * (w - z), y, x - quer * (u - x)))
    b.viereck(P(x - s, y0, z), P(x, y0, z + s), P(x, y1, z + s), P(x - s, y1, z), mat, [(o, 0), (o + d, 0), (o + d, l), (o, l)])
    b.viereck(P(x, y0, z + s), P(x + s, y0, z), P(x + s, y1, z), P(x, y1, z + s), mat, [(o + d, 0), (o + 2 * d, 0), (o + 2 * d, l), (o + d, l)])


def strebe(b, P, Q, d, mat, n=3, deckel=False):
    """Stab mit n Seiten zwischen zwei beliebigen Punkten"""
    P, Q = V(*P), V(*Q)
    ax = Q - P
    l = float(np.linalg.norm(ax))
    ax = ax / l
    h = np.cross(ax, V(0, 1, 0)) if abs(ax[1]) < .9 else np.cross(ax, V(1, 0, 0))
    h = h / np.linalg.norm(h)
    g = np.cross(ax, h)
    rr = d / 2 / math.cos(math.pi / n)
    e = [(h * math.cos(2 * math.pi * i / n) + g * math.sin(2 * math.pi * i / n)) * rr for i in range(n)]
    o, bw, l = b._insel(), 2 * rr * math.sin(math.pi / n) * 2.5, l / 2.5
    for i in range(n):
        e0, e1 = e[i], e[(i + 1) % n]
        b.viereck(tuple(P + e0), tuple(P + e1), tuple(Q + e1), tuple(Q + e0), mat, [(o + i * bw, 0), (o + (i + 1) * bw, 0), (o + (i + 1) * bw, l), (o + i * bw, l)])
    if deckel:
        b.flaeche([tuple(Q + x) for x in e], mat)
        b.flaeche([tuple(P + x) for x in reversed(e)], mat)


def konsole(b, x, y, tiefe, hoehe, breite=.12, mat='stein'):
    """Kragstein unter Balkon oder Gesims: oben bei y an der Wand, lädt um `tiefe` aus"""
    pr = [(0, 0), (tiefe, 0), (tiefe, -.05), (tiefe * .58, -hoehe * .5), (0, -hoehe)]   # (z, y)
    xa, xb = x - breite / 2, x + breite / 2
    b.flaeche([(xa, y + py, pz) for pz, py in reversed(pr)], mat)
    b.flaeche([(xb, y + py, pz) for pz, py in pr], mat)
    for (za, ya), (zb, yb) in zip(pr[1:], pr[2:]):
        b.viereck((xa, y + yb, zb), (xb, y + yb, zb), (xb, y + ya, za), (xa, y + ya, za), mat)


def gelaender(b, x0, x1, zv, y0, h, n, ns=2, wand=0., d=.02, pfosten=True):
    """Eisengeländer eines Balkons: vorn von x0 bis x1 in der Tiefe zv, an beiden Seiten zurück zur Wand"""
    yo = y0 + h
    for y, dd in ((yo - .022, .026), (yo - .14, .014), (y0 + .08, .018)):
        b.quader(x0, y, zv - .013, x1, y + dd, zv + .013, 'eisen', ohne='lrh')
    for y, dd in ((yo - .022, .026), (y0 + .08, .018)):
        for s, x in ((-1, x0), (1, x1)):
            b.quader(x - .013, y, wand, x + .013, y + dd, zv - .013, 'eisen', ohne='hv' + ('r' if s < 0 else 'l'))
    for i in range(n):
        vstab(b, x0 + (x1 - x0) * (i + .5) / n, y0 + .09, yo - .02, zv - .006, d)
    for s, x in ((-1, x0), (1, x1)):
        if pfosten:
            b.stab((x, y0, zv), (x, yo + .035, zv), .032, 'eisen')
        for j in range(ns):
            z = wand + (zv - wand) * (j + .5) / (ns + .5)
            vstab(b, z, y0 + .09, yo - .02, x, d, quer=s)


def gitterchen(b, w, h=.95, z=.03, n=6, y0=.0):
    """Brüstungsgitter einer Fenstertür ohne Balkon, knapp vor der Wand"""
    x0, x1 = -w / 2 - .004, w / 2 + .004
    for y, dd, ohne in ((y0 + h - .022, .026, 'lrh'), (y0 + .07, .018, 'lrhu')):
        b.quader(x0, y, z - .012, x1, y + dd, z + .012, 'eisen', ohne=ohne)
    for i in range(n):
        vstab(b, x0 + (x1 - x0) * (i + .5) / n, y0 + .08, y0 + h - .02, z - .006)


def schuessel(b, O, richtung, r=.36, tiefe=.08, n=10, mat='blech'):
    """Satellitenschüssel: flache Schale mit der Öffnung in `richtung`, dazu der Arm mit dem Empfangskopf"""
    O, C = V(*O), V(*richtung) / np.linalg.norm(richtung)
    A = np.cross(V(0, 1, 0), C)
    A = A / np.linalg.norm(A)
    B = np.cross(C, A)
    rand = [O + (A * math.cos(2 * math.pi * i / n) + B * math.sin(2 * math.pi * i / n)) * r for i in range(n)]
    mitte = [O - C * tiefe * .75 + (A * math.cos(2 * math.pi * i / n) + B * math.sin(2 * math.pi * i / n)) * r * .5 for i in range(n)]
    grund = O - C * tiefe
    for i in range(n):
        j = (i + 1) % n
        for dreh in (False, True):
            f1, f2 = [tuple(grund), tuple(mitte[i]), tuple(mitte[j])], [tuple(mitte[i]), tuple(rand[i]), tuple(rand[j]), tuple(mitte[j])]
            b.flaeche(f1[::-1] if dreh else f1, mat)
            b.flaeche(f2[::-1] if dreh else f2, mat)
    kopf = O + C * r * 1.05 - B * r * .25
    strebe(b, tuple(O - B * r * .98), tuple(kopf), .02, 'eisen')
    strebe(b, tuple(kopf - C * .05), tuple(kopf + C * .07), .06, mat, n=4, deckel=True)


def bank(b, w, y=0., aus=.09, ueber=.19, mat='stein'):
    """Fensterbank aus Stein mit Tropfkante"""
    b.profil([(0, y - .12), (aus - .03, y - .12), (aus, y - .09), (aus, y - .012), (0, y + .012)], -w / 2 - ueber, w / 2 + ueber, mat, enden=True)


def topf(b, x, z, y=0., r=.17, h=.30, pflanze=.34, n=6):
    """Tontopf mit Pflanze"""
    b.dreh([(r * .62, 0), (r, h * .9), (r, h), (r * .82, h)], x, z, n, 'ton', y0=y)
    if pflanze:
        b.dreh([(r * .8, h - .02), (r * 1.35, h + pflanze * .22), (r * 1.5, h + pflanze * .5), (r * 1.2, h + pflanze * .8), (r * .6, h + pflanze * .98), (0, h + pflanze * 1.04)] if n >= 10 else
               [(r * .8, h - .02), (r * 1.45, h + pflanze * .4), (r * 1.05, h + pflanze * .85), (0, h + pflanze * 1.04)], x, z, n, 'blumen', y0=y)
    else:
        b.dreh([(r * .82, h - .03), (0, h - .02)], x, z, n, 'dunkel', y0=y)


def spielart(name, regeln, teile=None, mehr=None):
    """Schreibt eine Spielart des gerade gebackenen Satzes: gleiche Bilder und dieselbe Modelldatei (Angabe glb), eigene Regeln, nur die genannten Teile. mehr: {Teilname: geänderte Angaben}"""
    js = json.loads(K.basis)
    js['name'], js['regeln'], js['spielart_von'] = name, regeln, K.name
    if name != K.name:
        js['glb'] = K.name
    js['teile'] = [dict(t, **(mehr or {}).get(t['name'], {})) for t in js['teile'] if teile is None or t['name'] in teile]
    fehlt = set(teile or []) - {t['name'] for t in js['teile']}
    if fehlt:
        raise ValueError('Spielart %s nennt unbekannte Teile: %s' % (name, fehlt))
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile' % (name, len(js['teile'])))


def grundstoffe():
    """Materialien, die beide Sätze brauchen"""
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05)
    K.lack('lack', 'PaintedWood009C', 1.1, dichte=.8)
    K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.60, schmutz=.6, abrieb=.3, dichte=.6)
    K.glas('glas')
    K.eisen('eisen')
    K.farbton('dunkel', (.02, .018, .016), rau=.95, schmutz=0, var=0, dichte=.3)
    K.farbton('blech', (.52, .54, .55), rau=.45, schmutz=.6, var=.12)
    K.farbton('tuch_w', (.80, .79, .74), rau=.9, schmutz=.15, var=.05)
    K.farbton('tuch_b', (.20, .33, .50), rau=.9, schmutz=.15, var=.08)
    K.farbton('tuch_r', (.62, .20, .16), rau=.9, schmutz=.15, var=.08)
    K.foto('ton', 'Clay002', 1.4, hell=.34, farbe=(1.25, .78, .52), schmutz=.7, var=.16, streifen=.5, relief=.4, kante=.004, dichte=.8)
    K.foto('pfanne', 'clay_roof_tiles_02', 2.5, schmutz=.5, var=.1, streifen=.15, relief=1.4, kante=0, dichte=.7)
    blumen_mat('blumen')


def waesche(b, breite=1.7, aus=.42):
    """Wäscheleine auf zwei Eisenarmen, quer vor der Wand zwischen zwei Fenstern"""
    for s in (-1, 1):
        x = s * breite / 2
        strebe(b, (x, 0, 0), (x, .04, aus + .06), .018, 'eisen')
        strebe(b, (x, -.22, 0), (x, .02, aus * .6), .014, 'eisen')
    for z in (aus, aus - .16):
        strebe(b, (-breite / 2, .04, z), (breite / 2, .04, z), .008, 'blech')
    for x0, x1, l, mat, z in ((-.78, -.30, .62, 'tuch_w', aus), (-.24, .02, .44, 'tuch_b', aus), (.10, .44, .52, 'tuch_r', aus), (.50, .76, .36, 'tuch_w', aus), (-.55, .25, .78, 'tuch_w', aus - .16)):
        b.viereck((x0, .045 - l, z + .02), (x1, .045 - l, z + .03), (x1, .045, z), (x0, .045, z), mat)
        b.viereck((x1, .045 - l, z + .03), (x0, .045 - l, z + .02), (x0, .045, z), (x1, .045, z), mat)


def antenne(b):
    """Fernsehantenne: Mast mit zwei Yagi-Antennen in verschiedene Richtungen"""
    b.stab((0, -.6, 0), (0, 3.0, 0), .04, 'blech')
    strebe(b, (-.62, 2.85, 0), (.62, 2.85, 0), .022, 'blech')
    for i in range(7):
        x, l = -.56 + i * .18, .34 - i * .028
        strebe(b, (x, 2.85, -l), (x, 2.85, l), .012, 'blech')
    strebe(b, (0, 2.25, -.5), (0, 2.25, .45), .02, 'blech')
    for i in range(4):
        z, l = -.44 + i * .26, .30 - i * .035
        strebe(b, (-l, 2.25, z), (l, 2.25, z), .012, 'blech')


def kamin(b, deckel='pfanne'):
    """Verputzter Kamin mit offenen Seiten unter einem kleinen Ziegeldach, wie rund ums Mittelmeer üblich"""
    b.quader(-.30, -.7, -.22, .30, 1.10, .22, 'putz', ohne='uo')
    b.quader(-.34, 1.10, -.26, .34, 1.17, .26, 'putz')
    b.quader(-.24, 1.17, -.16, .24, 1.42, .16, 'dunkel', ohne='uo')
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.quader(sx * .30 - .05, 1.17, sz * .22 - .05, sx * .30 + .05, 1.42, sz * .22 + .05, 'putz', ohne='uo')
    b.quader(-.36, 1.42, -.28, .36, 1.47, .28, 'putz', ohne='o')
    b.viereck((-.42, 1.45, .34), (.42, 1.45, .34), (.42, 1.66, 0), (-.42, 1.66, 0), deckel)
    b.viereck((.42, 1.45, -.34), (-.42, 1.45, -.34), (-.42, 1.66, 0), (.42, 1.66, 0), deckel)
    b.flaeche([(.36, 1.47, .28), (.36, 1.47, -.28), (.36, 1.64, 0)], 'putz')
    b.flaeche([(-.36, 1.47, -.28), (-.36, 1.47, .28), (-.36, 1.64, 0)], 'putz')


def gew(b, prof, pfad, zu=True):
    """Gewände um eine Öffnung: die Ansicht in voller Schärfe, die Laibung (letztes Stück des Profils) mit halber"""
    b.zug(prof[:-1], pfad, 'stein', zu=zu)
    b.zug(prof[-2:], pfad, 'laibung', zu=zu)


# =====================================================================================================================
# Satz 1: Stadt
# =====================================================================================================================
def stadt(aus, vorschau):
    global K
    K = Bausatz('mittelmeer', a[0], aus)
    grundstoffe()
    stein_mat('stein', 'Travertine009', 1.2, .58, (1., .95, .85))
    stein_mat('laibung', 'Travertine009', 1.2, .58, (1., .95, .85), dichte=.5)
    stein_mat('steinfuss', 'Travertine009', 1.2, .50, (1., .95, .86), moos=.45, patina=.6, schmutz=.9, dichte=.7)
    K.foto('putz', 'plastered_wall', 2., tint='wand', hell=.80, schmutz=.6, var=.08, streifen=.4, relief=.6, kante=.004, dichte=.4)
    K.lack('tuer', 'PaintedWood009C', 1.1, hell=.50, abrieb=.6, dichte=.7)
    K.lack('tor', 'PaintedWood009C', 1.1, hell=.46, bretter=.15, abrieb=.7, dichte=.6)
    K.lack('rollo', 'PaintedWood009C', 1.1, lamellen=.042, hell=.70, abrieb=.3, dichte=.6)
    K.foto('rolltor', 'painted_metal_shutter', 2., hell=.40, farbe=(.92, .96, 1.), schmutz=.7, var=.12, streifen=.6, relief=1., kante=0, dichte=.6)
    K.farbton('schild', (.78, .78, .78), rau=.6, tint='akzent', schmutz=.5, var=.1, dichte=.4)
    streifen_mat('markise')
    klima_mat('klimagitter', -.13, .28)
    K.farbton('klima', (.70, .70, .66), rau=.5, schmutz=.6, var=.08, dichte=.5)
    K.glas('solar', vorhang=0, farbe=(.012, .02, .05))

    G, E = 3.3, 4.1
    # ---------- Obergeschoss, Familie 1: Fenster mit Brüstung und Lamellenläden (Rom, Florenz, Nizza) ----------
    W, H, SITZ = 1.0, 1.72, .88
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    GEW = [(.15, 0), (.15, .035), (.03, .035), (0, .015), (0, -.20)]

    b = K.teil('og_a', 'og', loch=L, sitz=SITZ, gewicht=5, familie='persiane')
    gew(b, GEW, L)
    bank(b, W)
    b.fenster(L, .14, 'rahmen', 'glas', nx=2, ny=3)
    laden_auf(b, W, H, -1, 7)
    laden_auf(b, W, H, 1, 13)

    b = K.teil('og_zu', 'og', loch=L, sitz=SITZ, gewicht=3, familie='persiane')
    gew(b, GEW, L)
    bank(b, W)
    b.scheibe(L, -.11, 'dunkel')
    laden_zu(b, W, H, -1)
    laden_zu(b, W, H, 1)

    b = K.teil('og_halb', 'og', loch=L, sitz=SITZ, gewicht=2.5, familie='persiane')
    gew(b, GEW, L)
    bank(b, W)
    b.fenster(L, .14, 'rahmen', 'glas', nx=2, ny=3)
    laden_zu(b, W, H, -1)
    laden_auf(b, W, H, 1, 62, beid=True)

    # ---------- Familie 2: Fenstertüren mit Eisenbalkon oder Brüstungsgitter (Barcelona, Lissabon, Madrid, Neapel) ----------
    WT, HT, ST = 1.05, 2.30, .08
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    GEWT = [(.16, 0), (.16, .04), (.03, .04), (0, .02), (0, -.22)]

    def tuerfenster(b, laeden, sturz=True, glas=True, schwelle=True):
        gew(b, GEWT, [(WT / 2, 0), (WT / 2, HT), (-WT / 2, HT), (-WT / 2, 0)], zu=False)
        if sturz:
            b.profil([(0, HT + .17), (.05, HT + .18), (.10, HT + .23), (.10, HT + .26), (0, HT + .28)], -WT / 2 - .21, WT / 2 + .21, 'stein', enden=True)
        if schwelle:
            b.profil([(0, -.07), (.07, -.07), (.08, -.05), (.08, 0), (-.22, 0)], -WT / 2 - .16, WT / 2 + .16, 'stein', enden=True)
        if glas:
            b.fenster(LT, .14, 'rahmen', 'glas', nx=2, ny=4)
        else:
            b.scheibe(LT, -.11, 'dunkel')
        if laeden == 'auf':
            laden_auf(b, WT, HT, -1, 9, quer=2)
            laden_auf(b, WT, HT, 1, 5, quer=2)
        elif laeden == 'zu':
            laden_zu(b, WT, HT, -1, quer=2)
            laden_zu(b, WT, HT, 1, quer=2)

    def balkon(b, bx, bz, n, konsolen, ns=2):
        b.profil([(0, -.10), (bz - .03, -.10), (bz, -.075), (bz, -.02), (bz - .02, 0), (0, 0)], -bx, bx, 'stein', enden=True)
        for x in konsolen:
            konsole(b, x, -.10, bz - .12, .36)
        gelaender(b, -bx + .035, bx - .035, bz - .045, 0, 1.0, n, ns)

    b = K.teil('og_tuer', 'og', loch=LT, sitz=ST, gewicht=3, familie='balkone')        # Brüstungsgitter, Läden offen
    tuerfenster(b, 'auf')
    gitterchen(b, WT)

    b = K.teil('og_tuer_zu', 'og', loch=LT, sitz=ST, gewicht=2.4, familie='balkone')   # Läden geschlossen
    tuerfenster(b, 'zu', glas=False)
    gitterchen(b, WT)

    b = K.teil('og_tuer_balkon', 'og', loch=LT, sitz=ST, gewicht=1.5, familie='balkone')   # eigener kleiner Balkon
    tuerfenster(b, 'auf', schwelle=False)
    balkon(b, .80, .50, 8, (-.56, .56))

    b = K.teil('og_tuer_rollo', 'og', loch=LT, sitz=ST, gewicht=1.1, familie='balkone')    # Balkon mit Rollo, das über das Geländer hängt (persiana)
    tuerfenster(b, None, schwelle=False)
    balkon(b, .80, .50, 8, (-.56, .56))
    xa, xb, pts = -WT / 2 + .03, WT / 2 - .03, [(HT - .02, -.06), (1.035, .47), (.40, .485)]
    for (ya, za), (yb, zb) in zip(pts, pts[1:]):
        b.viereck((xa, yb, zb), (xb, yb, zb), (xb, ya, za), (xa, ya, za), 'rollo')
        b.viereck((xb, yb, zb - .006), (xa, yb, zb - .006), (xa, ya, za - .006), (xb, ya, za - .006), 'rollo')
    b.quader(xa - .01, .36, .47, xb + .01, .40, .50, 'lack', ohne='h')

    b = K.teil('og_balkon', 'og', loch=LT, sitz=ST, gewicht=1, balkon=1)                   # breiter Balkon auf der Mittelachse
    tuerfenster(b, 'auf', schwelle=False)
    balkon(b, 1.16, .74, 12, (-.86, 0, .86), ns=3)
    topf(b, -.92, .48, r=.14, h=.24, pflanze=.30)
    topf(b, .90, .50, r=.12, h=.22, pflanze=.26)

    # Hauptgeschoss: Fenstertür mit Gesims auf Konsolen und Fries
    b = K.teil('og_edel', 'og', loch=LT, sitz=ST, gewicht=1, edel=1)
    tuerfenster(b, 'auf', sturz=False)
    b.quader(-WT / 2 - .16, HT + .16, 0, WT / 2 + .16, HT + .27, .03, 'stein', ohne='hu')
    b.profil([(.03, HT + .27), (.09, HT + .28), (.16, HT + .33), (.16, HT + .36), (0, HT + .38)], -WT / 2 - .32, WT / 2 + .32, 'stein', enden=True)
    for s in (-1, 1):
        konsole(b, s * (WT / 2 + .235), HT + .27, .14, .30, breite=.11)
    gitterchen(b, WT)

    # ---------- Familie 3: jüngere Häuser, breite Fenster mit Rollladen ----------
    WR, HR, SR = 1.25, 1.48, .95
    LR = bogen('gerade', -WR / 2, WR / 2, 0, HR)
    for name, gewicht, anteil in (('og_r_halb', 4.5, .42), ('og_r_zu', 2, 1.)):
        b = K.teil(name, 'og', loch=LR, sitz=SR, gewicht=gewicht, familie='rollladen')
        b.laibung(LR, .17, 'putz')
        b.profil([(0, -.06), (.05, -.06), (.065, -.045), (.065, -.005), (0, .012)], -WR / 2 - .07, WR / 2 + .07, 'stein', enden=True)
        if anteil < 1:
            b.fenster(LR, .17, 'rahmen', 'glas', nx=2, ny=1)
        else:
            b.scheibe(LR, -.2, 'dunkel')
        yu = HR * (1 - anteil)
        b.viereck((-WR / 2, yu, -.10), (WR / 2, yu, -.10), (WR / 2, HR, -.10), (-WR / 2, HR, -.10), 'rollo')
        b.quader(-WR / 2, yu - .035, -.118, WR / 2, yu, -.088, 'lack', ohne='hlr')

    # ---------- Dachgeschoss: niedrige Fenster unter dem Kranzgesims ----------
    WD, HD, SD = .90, .95, 1.0
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    GEWD = [(.12, 0), (.12, .03), (0, .03), (0, -.20)]
    b = K.teil('dg_a', 'dg', loch=LD, sitz=SD, gewicht=3)
    gew(b, GEWD, LD)
    bank(b, WD, aus=.07, ueber=.15)
    b.fenster(LD, .14, 'rahmen', 'glas', nx=2, ny=2)
    laden_auf(b, WD, HD, -1, 6, quer=0)
    laden_auf(b, WD, HD, 1, 10, quer=0)
    b = K.teil('dg_zu', 'dg', loch=LD, sitz=SD, gewicht=1.6)
    gew(b, GEWD, LD)
    bank(b, WD, aus=.07, ueber=.15)
    b.scheibe(LD, -.11, 'dunkel')
    laden_zu(b, WD, HD, -1, quer=0)
    laden_zu(b, WD, HD, 1, quer=0)

    # ---------- Erdgeschoss: Portal, Haustür, Läden, Bar, Gitterfenster, Tor. Die Wand dahinter ist die Wandart 'fugen' (gebänderter Quaderputz) ----------
    def rahmen(b, x0, x1, yo, breite=.14, tiefe=.18):
        """Steinrahmen um eine Ladenöffnung, unten offen"""
        pf = [(x1, 0), (x1, yo), (x0, yo), (x0, 0)]
        b.zug([(breite, 0), (breite, .04), (0, .04)], pf, 'stein', zu=False)
        b.zug([(0, .04), (0, -tiefe)], pf, 'laibung', zu=False)

    # Portal: Rundbogen mit Keilsteinen und Quadern am Gewände, schwere Flügeltür mit Füllungen, Oberlicht mit Eisenfächer
    RP, HP = .76, 2.05
    LP = bogen('rund', -RP, RP, 0, HP, n=9)
    b = K.teil('eg_portal', 'eg', art='tuer', loch=LP, sitz=0, gewicht=1, boden=1)
    b.zug([(0, .03), (0, -.30)], LP[1:] + LP[:1], 'laibung', zu=False)
    n = 9
    for i in range(n):
        t0, t1, mitte = math.pi * i / n, math.pi * (i + 1) / n, i == n // 2
        ra, v = RP + (.40 if mitte else .34), (.085 if mitte else .06 if i % 2 == 0 else .035)
        P = lambda rr, t, z: (rr * math.cos(t), HP + rr * math.sin(t), z)
        b.viereck(P(RP, t0, v), P(ra, t0, v), P(ra, t1, v), P(RP, t1, v), 'stein')
        b.viereck(P(RP, t0, 0), P(ra, t0, 0), P(ra, t0, v), P(RP, t0, v), 'stein')
        b.viereck(P(ra, t1, 0), P(RP, t1, 0), P(RP, t1, v), P(ra, t1, v), 'stein')
        b.viereck(P(ra, t0, v), P(ra, t0, 0), P(ra, t1, 0), P(ra, t1, v), 'stein')
        b.viereck(P(RP, t0, 0), P(RP, t0, v), P(RP, t1, v), P(RP, t1, 0), 'stein')
    for s in (-1, 1):       # Quader am Gewände, abwechselnd vortretend
        for j in range(5):
            ya, yb, v = .05 + j * (HP - .05) / 5, .05 + (j + 1) * (HP - .05) / 5, (.06 if j % 2 else .035)
            xa, xb = sorted((s * RP, s * (RP + (.34 if j % 2 else .28))))
            b.quader(xa, ya, 0, xb, yb, v, 'stein', ohne='h' + ('' if j % 2 else 'ou'))
    b.scheibe(bogen('gerade', -RP, RP, 0, HP), -.28, 'tuer')
    b.quader(-.014, 0, -.28, .014, HP, -.262, 'tuer', ohne='hou')
    for s in (-1, 1):
        for ya, yb in ((.16, .68), (.80, 1.52), (1.64, 1.92)):
            b.quader(s * .41 - .26, ya, -.28, s * .41 + .26, yb, -.258, 'tuer', ohne='h')
        b.quader(s * .09 - .022, .98, -.28, s * .09 + .022, 1.10, -.235, 'eisen', ohne='h')
    b.quader(-RP, HP, -.28, RP, HP + .09, -.22, 'tuer', ohne='hlr')
    b.scheibe([(RP * math.cos(t * math.pi / 9), HP + .09 + (RP - .09) * math.sin(t * math.pi / 9)) for t in range(10)], -.27, 'glas')
    for i in range(1, 8):
        t = math.pi * i / 8
        strebe(b, (.0, HP + .09, -.255), ((RP - .04) * math.cos(t), HP + .09 + (RP - .13) * math.sin(t), -.255), .02, 'eisen')
    b.quader(-RP, 0, -.30, RP, .05, .12, 'steinfuss', ohne='hu')

    # Haustür eines einfacheren Hauses: Steinrahmen mit Gesims, Oberlicht mit Gitter
    XH, HH = .60, 2.62
    LH = bogen('gerade', -XH, XH, 0, HH)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LH, sitz=0, gewicht=1.3, boden=1)
    gew(b, [(.17, 0), (.17, .045), (.03, .045), (0, .025), (0, -.26)], LH[1:] + LH[:1], zu=False)
    b.profil([(.045, HH + .17), (.09, HH + .18), (.15, HH + .23), (.15, HH + .26), (0, HH + .28)], -XH - .24, XH + .24, 'stein', enden=True)
    b.scheibe(bogen('gerade', -XH, XH, 0, 2.08), -.24, 'tuer')
    b.quader(-.012, 0, -.24, .012, 2.08, -.224, 'tuer', ohne='hou')
    for s in (-1, 1):
        for ya, yb in ((.14, .82), (.94, 1.94)):
            b.quader(s * .31 - .21, ya, -.24, s * .31 + .21, yb, -.22, 'tuer', ohne='h')
        b.quader(s * .07 - .02, 1.0, -.24, s * .07 + .02, 1.11, -.20, 'eisen', ohne='h')
    b.quader(-XH, 2.08, -.24, XH, 2.16, -.19, 'tuer', ohne='hlr')
    b.scheibe([(-XH, 2.16), (XH, 2.16), (XH, HH), (-XH, HH)], -.23, 'glas')
    b.gitter(-XH, 2.16, XH, HH, -.20, 6, 1, 'eisen')
    b.quader(-XH, 0, -.26, XH, .05, .10, 'steinfuss', ohne='hu')

    # Laden mit heruntergelassenem Rolltor
    XS, HS = 1.05, 3.0
    LS = bogen('gerade', -XS, XS, 0, HS)
    b = K.teil('eg_laden_zu', 'eg', art='laden', loch=LS, sitz=0, gewicht=2.2, boden=1)
    rahmen(b, -XS, XS, HS)
    b.viereck((-XS, 0, -.15), (XS, 0, -.15), (XS, 2.58, -.15), (-XS, 2.58, -.15), 'rolltor')
    b.quader(-XS, 2.58, -.18, XS, HS, -.03, 'schild', ohne='hlro')
    for s in (-1, 1):
        b.quader(s * XS - (.055 if s > 0 else 0), 0, -.17, s * XS + (0 if s > 0 else .055), 2.58, -.115, 'blech', ohne='hou' + ('r' if s > 0 else 'l'))
    b.quader(-XS + .055, 0, -.16, XS - .055, .10, -.125, 'blech', ohne='hlru')

    # Bar oder Geschäft: verglaste Front mit Mitteltür, Schildfeld und ausgestellter Markise
    b = K.teil('eg_bar', 'eg', art='laden', loch=LS, sitz=0, gewicht=2, boden=1)
    rahmen(b, -XS, XS, HS)
    b.scheibe([(-XS, 0), (XS, 0), (XS, 2.58), (-XS, 2.58)], -.16, 'glas')
    for xa, xb in ((-XS, -.48), (.48, XS)):
        b.quader(xa, 0, -.16, xb, .50, -.10, 'stein', ohne='hlru')
    for x in (-XS + .035, -.48, .48, XS - .035):
        b.quader(x - .035, 0 if abs(x) < .6 else .50, -.16, x + .035, 2.58, -.10, 'tuer', ohne='hou')
    b.quader(-XS, 2.08, -.16, XS, 2.15, -.105, 'tuer', ohne='hlr')
    b.quader(-.48, 0, -.155, .48, .22, -.125, 'tuer', ohne='hlru')
    b.quader(-.02, .22, -.155, .02, 2.08, -.125, 'tuer', ohne='hou')
    b.quader(-XS, 2.58, -.18, XS, HS, -.03, 'schild', ohne='hlro')
    ya, za, yb, zb, xm = HS + .10, .08, HS - .58, 1.22, XS + .10
    b.viereck((-xm, yb, zb), (xm, yb, zb), (xm, ya, za), (-xm, ya, za), 'markise')
    b.viereck((xm, yb, zb), (-xm, yb, zb), (-xm, ya, za), (xm, ya, za), 'markise')
    b.viereck((-xm, yb - .22, zb), (xm, yb - .22, zb), (xm, yb, zb), (-xm, yb, zb), 'markise')
    b.viereck((xm, yb - .22, zb), (-xm, yb - .22, zb), (-xm, yb, zb), (xm, yb, zb), 'markise')
    for s in (-1, 1):
        strebe(b, (s * (xm - .03), HS - 1.25, 0), (s * (xm - .03), yb + .01, zb - .02), .022, 'eisen')
        strebe(b, (s * (xm - .03), ya - .03, za), (s * (xm - .03), yb + .01, zb - .02), .016, 'eisen')

    # Hochparterre-Fenster mit vorgebautem Eisengitter (reja)
    XG, SG0, HG0 = .55, 1.45, 1.55
    LG = bogen('gerade', -XG, XG, 0, HG0)
    b = K.teil('eg_gitter', 'eg', art='fenster', loch=LG, sitz=SG0, gewicht=2.8)
    gew(b, [(.14, 0), (.14, .04), (.03, .04), (0, .02), (0, -.20)], LG)
    b.profil([(0, -.14), (.09, -.14), (.12, -.11), (.12, -.012), (0, .012)], -XG - .22, XG + .22, 'stein', enden=True)
    for s in (-1, 1):
        konsole(b, s * (XG + .06), -.14, .11, .26, breite=.10)
    b.fenster(LG, .16, 'rahmen', 'glas', nx=2, ny=3)
    zg = .17
    for y in (.03, HG0 / 2, HG0 - .06):
        b.quader(-XG - .06, y, zg - .008, XG + .06, y + .03, zg + .008, 'eisen', ohne='lrh')
    for y in (.03, HG0 - .06):
        for s in (-1, 1):
            b.quader(s * (XG + .06) - .008, y, .04, s * (XG + .06) + .008, y + .03, zg + .008, 'eisen', ohne='hv')
    for i in range(7):
        vstab(b, -XG - .06 + (2 * XG + .12) * (i + .5) / 7, -.02, HG0 + .04, zg, .02)

    # Tor: Segmentbogen mit Brettertor, Prellsteine an den Gewänden (Einfahrt, Werkstatt, Garage)
    XT, HT2 = 1.05, 2.45
    LTo = bogen('segment', -XT, XT, 0, HT2, .36, n=8)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LTo, sitz=0, gewicht=1, boden=1)
    gew(b, [(.16, 0), (.16, .05), (0, .05), (0, -.26)], LTo[1:] + LTo[:1], zu=False)
    b.scheibe(LTo, -.22, 'tor')
    b.quader(-.014, 0, -.22, .014, HT2 + .34, -.203, 'tor', ohne='hou')
    for s in (-1, 1):
        for y in (.45, 1.95):
            xa, xb = sorted((s * XT, s * (XT - .62)))
            b.viereck((xa, y, -.214), (xb, y, -.214), (xb, y + .07, -.214), (xa, y + .07, -.214), 'eisen')
        b.dreh([(.15, 0), (.13, .30), (.07, .50), (0, .54)], s * (XT - .03), .10, 5, 'steinfuss')

    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)      # Steinsockel am Wandfuß
    b.profil([(.05, 0), (.05, .50), (.03, .56), (0, .56)], 0, 2.0, 'steinfuss')

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=1.2)      # Kranzgesims mit Kragsteinen; die Dachkante liegt knapp darüber
    b.profil([(0, -.64), (.03, -.64), (.05, -.60), (.05, -.48), (.10, -.44), (.10, -.37), (.31, -.35), (.31, -.25), (.35, -.21), (.37, -.15), (.37, -.125), (0, -.10)], 0, 1.2, 'stein')
    for i in range(3):
        x = .2 + i * .4
        b.quader(x - .065, -.455, .10, x + .065, -.36, .29, 'stein', ohne='ho')

    b = K.teil('band', 'band', breite=2.0)      # Gurtgesims über dem Erdgeschoss
    b.profil([(0, -.15), (.04, -.15), (.065, -.11), (.065, -.03), (.12, .03), (.12, .075), (.085, .105), (0, .12)], 0, 2.0, 'stein')

    b = K.teil('krone', 'krone', breite=6.0)    # Eisengeländer einer Dachterrasse auf der Brüstung
    for x in (.05, 1.5, 3.0, 4.5, 5.95):
        b.stab((x, .50, -.10), (x, 1.12, -.10), .035, 'eisen')
    for y in (.72, .90, 1.08):
        b.quader(0, y, -.112, 6.0, y + .024, -.088, 'eisen', ohne='lr')

    # ---------- Dach ----------
    K.foto('dachputz', 'plastered_wall', 2., tint='wand', hell=.80, schmutz=.7, var=.1, streifen=.5, relief=.6, kante=.006, dichte=.35)
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=2)
    kamin(b)
    b = K.teil('dach_antenne', 'dach', art='antenne', gewicht=2.4)
    antenne(b)
    b = K.teil('dach_schuessel', 'dach', art='antenne', gewicht=1)
    b.stab((0, -.6, 0), (0, 1.0, 0), .045, 'blech')
    schuessel(b, (0, 1.05, .16), (.3, .5, .8), r=.40)
    b = K.teil('dach_tank', 'dach', art='tank', gewicht=1, nur='flach')       # Wassertank auf gemauertem Sockel
    b.quader(-.58, -.6, -.58, .58, .30, .58, 'dachputz', ohne='u')
    b.dreh([(.52, .30), (.52, 1.42), (.44, 1.52), (.12, 1.56), (.12, 1.62), (0, 1.62)], 0, 0, 10, 'blech')
    strebe(b, (.50, .30, 0), (.50, 1.3, 0), .03, 'eisen')
    b = K.teil('dach_solar', 'dach', art='tank', gewicht=1, nur='flach')      # Sonnenkollektor mit liegendem Speicher, wie an der türkischen Küste und auf den Inseln
    Lg = Lage(b, (-.52, .12, .75), (1, 0, 0), (0, .68, -.73))
    Lg.vorn(0, 0, 1.04, 1.9, 0, 'solar')
    Lg.rand(0, 0, 1.04, 1.9, -.06, 0, 'blech')
    Lg.hinten(0, 0, 1.04, 1.9, -.06, 'blech')
    strebe(b, (-.62, 1.52, -.70), (.62, 1.52, -.70), .46, 'blech', n=8, deckel=True)
    for x in (-.45, .45):
        strebe(b, (x, -.5, -.66), (x, 1.36, -.66), .035, 'eisen')
        strebe(b, (x, -.5, .70), (x, .12, .70), .035, 'eisen')
        strebe(b, (x, .0, .70), (x, 1.2, -.66), .03, 'eisen')

    # ---------- Anbauten ----------
    b = K.teil('anbau_klima', 'anbau', hoehe=.18, anteil=.05, geschosse='og')    # Außengerät einer Klimaanlage auf zwei Konsolen
    b.quader(-.40, .0, .05, .40, .54, .33, 'klima', ohne='v')
    b.viereck((-.40, .0, .33), (.40, .0, .33), (.40, .54, .33), (-.40, .54, .33), 'klimagitter')
    for x in (-.30, .30):
        strebe(b, (x, -.02, 0), (x, -.02, .34), .03, 'eisen')
        strebe(b, (x, -.30, 0), (x, -.03, .28), .022, 'eisen')
    b = K.teil('anbau_waesche', 'anbau', hoehe=-.16, anteil=.05, geschosse='og', platz='fenster')
    waesche(b)
    b = K.teil('anbau_lampe', 'anbau', hoehe=3.45, anteil=.07)                   # Laterne am geschwungenen Eisenarm
    strebe(b, (0, 0, 0), (0, .10, .30), .022, 'eisen')
    strebe(b, (0, .10, .30), (0, .06, .55), .022, 'eisen')
    strebe(b, (0, -.34, 0), (0, .08, .28), .016, 'eisen')
    strebe(b, (0, .06, .55), (0, -.02, .55), .012, 'eisen')
    b.dreh([(.0, -.50), (.065, -.48), (.12, -.14), (.135, -.12), (.05, -.03), (.0, -.02)], 0, .55, 4, 'glas')
    b.dreh([(.135, -.12), (.15, -.11), (.05, -.02), (.0, .0)], 0, .55, 4, 'eisen')

    # ---------- Kachelbare Flächen ----------
    K.kachel('wand', 'yellow_plaster', 2.0, hell=.82)        # fleckiger, verkratzter Putz, farblos gestellt
    K.kachel('mauer', 'Bricks094', 1.8)                     # Ziegel unter abgeplatztem Putz
    dach_kachel('dach', 'clay_roof_tiles_02', 2.5)           # Mönch und Nonne in gemischten Tönen
    eigene_kachel('terrasse', 'Concrete036', 2.4, 'mittelmeer_terrasse', hell=.62, relief=.7)   # fleckiger Estrich der Dachterrassen
    K.kachel('azulejo', 'Tiles101', 1.0)                     # blau-weiße Fliesen als Wandbelag
    fugen_kachel('fugen', 'Travertine009', 2.76)             # Quaderputz der Erdgeschosse

    FARBEN = {'wand': ['#d9a65a', '#cf8d4a', '#e3c58c', '#d9a28a', '#c9743f', '#e6d3a8', '#b85c3c', '#dcb06e', '#e0b9a0', '#d2c3a4', '#c98a52', '#e2c27c', '#d8cdb8', '#cf9a7c'],
              'akzent': ['#2e4a36', '#3b5a45', '#4a3524', '#5b6b76', '#33443c', '#6b4a30', '#4e5f55', '#274034']}
    FUGEN = {'name': 'fugen', 'kachel': 'fugen', 'mauer': 'mauer', 'abplatzen': .08, 'feucht': .8, 'algen': .25, 'flecken': .6, 'nur': 'eg', 'farben': ['#cfc3aa', '#d9cfbb', '#c2b7a0', '#e0d6c2', '#b9ad98', '#cbbfa8', '#d6ccb6', '#c8c2b4']}
    K.regeln = {
        'feld': [2.5, 3.2], 'geschoss': G, 'erdgeschoss': E, 'rand': .3,
        'wand': {'kachel': 'wand', 'mauer': 'mauer', 'abplatzen': .30, 'feucht': .5, 'algen': .15, 'flecken': .85, 'eg': 'fugen', 'egAnteil': .8},
        'waende': [FUGEN],
        'farben': FARBEN,
        'dach': {'form': 'walm', 'neigung': 19, 'ueberstand': .42, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': DACHTON, 'kamine': 1.3},
        'haus': {'breite': [9, 17], 'traufsprung': 1.6},
        'balkon': .45, 'balkonGeschosse': [1, 2, 3], 'edel': .35, 'band': 1, 'baender': 'eg', 'dg': .45, 'krone': 0, 'symmetrie': .5,
        'tueren': {'abstand': 15, 'mitte': .5, 'wand': 5},
    }
    K.fertig(None)
    K.basis = open(os.path.join(K.aus, K.name + '.json'), encoding='utf-8').read()
    alle = [t.name for t in K.teile]
    ziegeldach = [n for n in alle if n not in ('krone', 'dach_tank', 'dach_solar')]
    spielart('mittelmeer', K.regeln, ziegeldach)
    spielart('mittelmeer_flach', dict(K.regeln, dach={'form': 'flach', 'neigung': 3, 'ueberstand': 0, 'kachel': 'terrasse', 'farbe': '#efe3cf', 'farben': ['#efe3cf', '#e4d6c0', '#f3ebda', '#d9cab4', '#eadccb'], 'kamine': 2.3, 'attika': .55}, krone=.6, dg=.2,
                                      wand=dict(K.regeln['wand'], abplatzen=.2, flecken=.7, egAnteil=.55),
                                      farben={'wand': ['#e6d3a8', '#dcb06e', '#d9c7a6', '#e3c58c', '#cfa77a', '#d8cbb4', '#e0b9a0', '#c9a06a', '#ead9b8'], 'akzent': FARBEN['akzent'] + ['#6f7f6a', '#7a6248']}), alle)
    spielart('mittelmeer_azulejo', dict(K.regeln, wand={'kachel': 'azulejo', 'mauer': 'wand', 'abplatzen': .16, 'feucht': .35, 'algen': .1, 'flecken': .3, 'eg': 'fugen', 'egAnteil': .85}, edel=.15, balkon=.5, dg=.3,
                                        waende=[{'name': 'putz', 'kachel': 'wand', 'mauer': 'mauer', 'abplatzen': .3, 'feucht': .5, 'algen': .15, 'flecken': .85, 'gewicht': .7, 'eg': 'fugen', 'egAnteil': .6, 'farben': ['#e8c9c0', '#ead79a', '#f0ece0', '#c9d6e0', '#e3b5a0', '#f2e3b8']}, FUGEN],
                                        farben={'wand': ['#e9e9e4', '#dde8dc', '#efe7c6', '#e8dcd6', '#d9e2ea', '#e9e9e4'], 'akzent': ['#23452f', '#6a2420', '#2b3f5c', '#3b5a45', '#d8d6cc']}),
              ziegeldach, mehr={'og_tuer_balkon': {'gewicht': 2.4}, 'og_r_halb': {'gewicht': .5}, 'og_r_zu': {'gewicht': .2}})
    if vorschau:
        R = lambda *n: list(n)
        K.vorschau(vorschau, reihen=[R('eg_gitter', 'eg_portal', 'eg_laden_zu', 'eg_bar', 'eg_tor', 'eg_tuer'), R('og_tuer', 'og_tuer_balkon', 'og_edel', 'og_tuer_rollo', 'og_tuer_zu', 'og_tuer'), R('og_a', 'og_halb', 'og_balkon', 'og_zu', 'og_r_halb', 'og_a'), R('dg_a', 'dg_zu', 'og_r_halb', 'og_r_zu', 'dg_a', 'dg_zu')],
                   feld=2.85, wand=(.69, .39, .12), akzent=(.03, .07, .04))


# =====================================================================================================================
# Satz 2: Dorf, Bruchstein, Ligurien
# =====================================================================================================================
def dorf(aus, vorschau):
    global K
    K = Bausatz('mittelmeer_dorf', a[0], aus)
    grundstoffe()
    stein_mat('stein', 'sandstone_blocks_08', 3., .56, (1., .88, .66), patina=.4, schmutz=.65)
    stein_mat('laibung', 'sandstone_blocks_08', 3., .56, (1., .88, .66), patina=.4, schmutz=.65, dichte=.5)
    stein_mat('steinfuss', 'sandstone_blocks_08', 3., .43, (1., .92, .77), moos=.5, patina=.65, schmutz=.9, dichte=.7)
    K.foto('bruch', 'yellow_stone_wall', 2., schmutz=.7, var=.1, streifen=.4, moos=.2, relief=1.2, kante=.01, dichte=.6)
    K.foto('putz', 'plastered_wall', 2., tint='wand', hell=.80, schmutz=.6, var=.08, streifen=.4, relief=.6, kante=.004, dichte=.4)
    K.foto('dachputz', 'plastered_wall', 2., tint='wand', hell=.80, schmutz=.7, var=.1, streifen=.5, relief=.6, kante=.006, dichte=.35)
    K.foto('holz', 'Wood051', .8, hell=.30, farbe=(1.08, .95, .80), schmutz=.6, var=.14, streifen=.3, relief=.8, kante=.004, dichte=.6)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.125, abrieb=.85)
    K.lack('tuer', 'PaintedWood009C', 1.1, hell=.50, bretter=.15, abrieb=.75, dichte=.7)
    K.foto('rolltor', 'painted_metal_shutter', 2., hell=.40, farbe=(.92, .96, 1.), schmutz=.7, var=.12, streifen=.6, relief=1., kante=0, dichte=.6)
    K.farbton('gemalt', (.80, .76, .66), rau=.9, schmutz=.55, var=.14, dichte=.6)
    schilf_mat('schilf')
    genoise_mat('genoise')
    genoise_mat('genoise_u', unten=True)

    G, E = 2.9, 3.2

    def brettladen(b, w, h, seite, winkel=6., z0=.03, y0=.02):
        """Offener Bretterladen; die Innenseite mit ihren zwei Querleisten zeigt zur Straße"""
        Lg = laden_auf(b, w, h, seite, winkel, y0=y0, z0=z0, art='brett')
        bw, hh, e = w / 2 - .005, h - y0 - .02, (.016 if seite > 0 else -.016)
        for ya in (hh * .14, hh * .76):
            (Lg.vorn if seite > 0 else Lg.hinten)(.02, ya, bw - .02, ya + .085, e + (.014 if seite > 0 else -.014), 'lack')
            Lg.rand(.02, ya, bw - .02, ya + .085, min(e, e * 1.875), max(e, e * 1.875), 'lack', ohne='lr')

    # ---------- Obergeschoss, Familie 1: kleine Fenster mit Bretterläden (Bauernhäuser der Toskana, der Provence, Dalmatiens) ----------
    WK, HK, SK = .82, 1.16, 1.0
    LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
    GEWK = [(.12, 0), (.12, .022), (0, .022), (0, -.22)]

    def klein(name, gewicht, links, rechts, blume=False):
        b = K.teil(name, 'og', loch=LK, sitz=SK, gewicht=gewicht, familie='bretter')
        gew(b, GEWK, LK)
        bank(b, WK, aus=.07, ueber=.13)
        if links == 'zu' and rechts == 'zu':
            b.scheibe(LK, -.13, 'dunkel')
        else:
            b.fenster(LK, .17, 'holz', 'glas', nx=2, ny=2)
        for seite, wie in ((-1, links), (1, rechts)):
            if wie == 'auf':
                brettladen(b, WK, HK, seite, 5 if seite < 0 else 9)
            elif wie == 'zu':
                laden_zu(b, WK, HK, seite, art='brett', z=-.06)
        if blume:
            topf(b, .16, -.07, y=.012, r=.085, h=.15, pflanze=.2)
        return b
    klein('og_k_a', 4, 'auf', 'auf')
    klein('og_k_zu', 2, 'zu', 'zu')
    klein('og_k_halb', 2, 'zu', 'auf')
    klein('og_k_blume', 1.5, 'auf', 'auf', blume=True)

    # ---------- Familie 2: höhere Fenster mit Lamellenläden, ohne Steinrahmen (Dorfhäuser der Provence, Kleinstädte in Italien und Spanien) ----------
    WL, HL, SL = .95, 1.42, .88
    LL = bogen('gerade', -WL / 2, WL / 2, 0, HL)

    def pers(name, gewicht, links, rechts, familie='persiennes'):
        b = K.teil(name, 'og', loch=LL, sitz=SL, gewicht=gewicht, familie=familie)
        b.laibung(LL, .17, 'putz')
        b.profil([(0, -.07), (.045, -.07), (.06, -.055), (.06, -.005), (0, .012)], -WL / 2 - .08, WL / 2 + .08, 'stein', enden=True)
        if links == 'zu' and rechts == 'zu':
            b.scheibe(LL, -.13, 'dunkel')
        else:
            b.fenster(LL, .17, 'rahmen', 'glas', nx=2, ny=3)
        for seite, wie in ((-1, links), (1, rechts)):
            if wie == 'auf':
                laden_auf(b, WL, HL, seite, 6 if seite < 0 else 11, z0=.012)
            elif wie == 'halb':
                laden_auf(b, WL, HL, seite, 58, z0=.012, beid=True)
            elif wie == 'zu':
                laden_zu(b, WL, HL, seite, z=-.06)
        return b
    pers('og_l_a', 4, 'auf', 'auf')
    pers('og_l_zu', 2.5, 'zu', 'zu')
    pers('og_l_halb', 2, 'halb', 'zu')

    # ---------- Familie 3: Ligurien. Gemalte Rahmen, grüne Läden mit ausgestellter Klappe, aufgemalte Scheinfenster ----------
    def gemalt(b, w, h, z=.008):
        """Aufgemalter Fensterrahmen: Band rundum, Sturzfeld darüber, Brüstungsfeld darunter. Liegt flach auf der Wand"""
        for xa, ya, xb, yb in ((-w / 2 - .13, 0, -w / 2, h), (w / 2, 0, w / 2 + .13, h), (-w / 2 - .13, h, w / 2 + .13, h + .13), (-w / 2 - .20, h + .13, w / 2 + .20, h + .20), (-w / 2 - .13, -.20, w / 2 + .13, -.02)):
            b.viereck((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), 'gemalt')

    def klappladen(b, w, h, seite, z=-.06, hm=.46, kipp=24.):
        """Geschlossener Flügel nach Genueser Art: der untere Teil ist an der Oberkante angeschlagen und nach außen gestellt"""
        x0, bw = (-w / 2 + .006 if seite < 0 else .003), w / 2 - .009
        ym = h * hm
        fluegel(b, (x0, ym, z), (1, 0, 0), (0, 1, 0), bw, h - ym - .012, seiten='v', quer=0, rand=False)
        t = math.radians(kipp)
        fluegel(b, (x0 + bw, ym, z), (-1, 0, 0), (0, -math.cos(t), math.sin(t)), bw, ym - .02, seiten='vh', quer=0, d=.028)

    WG, HG, SG = .95, 1.45, .85
    LGm = bogen('gerade', -WG / 2, WG / 2, 0, HG)

    def lig(name, gewicht, wie):
        b = K.teil(name, 'og', loch=LGm, sitz=SG, gewicht=gewicht, familie='gemalt')
        gemalt(b, WG, HG)
        b.laibung(LGm, .17, 'putz')
        b.profil([(0, -.06), (.045, -.06), (.06, -.045), (.06, -.005), (0, .012)], -WG / 2 - .06, WG / 2 + .06, 'stein', enden=True)
        if wie == 'auf':
            b.fenster(LGm, .17, 'rahmen', 'glas', nx=2, ny=3)
            laden_auf(b, WG, HG, -1, 4, z0=.016)
            laden_auf(b, WG, HG, 1, 8, z0=.016)
        else:
            b.scheibe(LGm, -.13, 'dunkel')
            for seite in (-1, 1):
                if wie == 'kipp':
                    klappladen(b, WG, HG, seite)
                else:
                    laden_zu(b, WG, HG, seite, z=-.06)
        return b
    lig('og_g_a', 3, 'auf')
    lig('og_g_kipp', 3, 'kipp')
    lig('og_g_zu', 2, 'zu')
    b = K.teil('og_g_finta', 'og', sitz=SG, gewicht=.8, familie='gemalt')    # Scheinfenster: Rahmen und geschlossene Läden nur aufgemalt
    gemalt(b, WG, HG)
    for s in (-1, 1):
        xa, xb = sorted((s * .004, s * WG / 2))
        b.viereck((xa, 0, .008), (xb, 0, .008), (xb, HG, .008), (xa, HG, .008), 'lamellen')
        for ya, yb in ((0, .07), (HG * .46 - .03, HG * .46 + .03), (HG - .06, HG)):
            b.viereck((xa, ya, .010), (xb, ya, .010), (xb, yb, .010), (xa, yb, .010), 'lack')

    # Fenstertür mit schmalem Eisenbalkon und Blumentöpfen
    WB, HB, SB = .95, 2.08, .08
    LB = bogen('gerade', -WB / 2, WB / 2, 0, HB)
    for name, band in (('og_balkon_d', False), ('og_balkon_g', True)):
        b = K.teil(name, 'og', loch=LB, sitz=SB, gewicht=1, balkon=1)
        if band:
            gemalt(b, WB, HB)
        b.laibung(LB, .17, 'putz', unten=False)
        b.fenster(LB, .17, 'rahmen', 'glas', nx=2, ny=4)
        laden_auf(b, WB, HB, -1, 7, quer=2, z0=.016)
        laden_auf(b, WB, HB, 1, 4, quer=2, z0=.016)
        b.profil([(0, -.08), (.42, -.08), (.44, -.06), (.44, -.015), (.425, 0), (-.17, 0)], -.78, .78, 'stein', enden=True)
        for x in (-.60, .60):
            strebe(b, (x, -.45, 0), (x, -.09, .36), .028, 'eisen', n=4)
            strebe(b, (x, -.09, 0), (x, -.09, .40), .028, 'eisen', n=4)
        gelaender(b, -.75, .75, .40, 0, .98, 9, 2)
        topf(b, -.56, .26, r=.11, h=.20, pflanze=.26)
        topf(b, .50, .28, r=.13, h=.22, pflanze=.30)

    # ---------- Erdgeschoss ----------
    XU, HU, SU = .50, 1.83, .14
    LU = bogen('segment', -XU, XU, 0, HU, .12, n=6)
    GEWU = [(.16, 0), (.16, .03), (0, .03), (0, -.22)]

    def tuerblatt(b, loch, z=-.20, ring=True):
        xs, ys = [p[0] for p in loch], [p[1] for p in loch]
        b.scheibe(loch, z, 'tuer')
        for y in (.32, max(ys) - .50):
            b.viereck((min(xs) + .02, y, z + .006), (max(xs) - .25, y, z + .006), (max(xs) - .25, y + .06, z + .006), (min(xs) + .02, y + .06, z + .006), 'eisen')
        if ring:
            b.quader(max(xs) - .16, 1.0, z, max(xs) - .11, 1.12, z + .03, 'eisen', ohne='h')

    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LU, sitz=SU, gewicht=2, boden=1)       # Brettertür im Steingewände mit flachem Bogen
    gew(b, GEWU, LU[1:] + LU[:1], zu=False)
    tuerblatt(b, LU)
    b.quader(-XU - .20, -SU, 0, XU + .20, 0, .30, 'steinfuss', ohne='hu')

    XV, HV, SV = .48, 1.90, .12
    LV = bogen('gerade', -XV, XV, 0, HV)
    b = K.teil('eg_tuer_dach', 'eg', art='tuer', loch=LV, sitz=SV, gewicht=1.2, boden=1)  # Tür unter einem Ziegelvordach auf Holzkonsolen
    gew(b, [(.14, 0), (.14, .025), (0, .025), (0, -.22)], LV[1:] + LV[:1], zu=False)
    tuerblatt(b, LV)
    b.quader(-XV - .18, -SV, 0, XV + .18, 0, .28, 'steinfuss', ohne='hu')
    ya, yb, zv, xd = HV + .44, HV + .17, .72, .82
    b.viereck((-xd, yb, zv), (xd, yb, zv), (xd, ya, 0), (-xd, ya, 0), 'pfanne')
    b.viereck((xd, yb - .035, zv), (-xd, yb - .035, zv), (-xd, ya - .035, 0), (xd, ya - .035, 0), 'holz')
    b.viereck((-xd, yb - .035, zv), (xd, yb - .035, zv), (xd, yb, zv), (-xd, yb, zv), 'pfanne')
    for s in (-1, 1):
        b.flaeche([(s * xd, yb - .035, zv), (s * xd, yb, zv), (s * xd, ya, 0), (s * xd, ya - .035, 0)][::-s], 'holz')
        x = s * (XV + .20)
        strebe(b, (x, HV + .11, 0), (x, HV + .15, zv - .06), .07, 'holz', n=4)
        strebe(b, (x, HV - .32, 0), (x, HV + .11, zv - .22), .06, 'holz', n=4)

    ST_ = .45      # Tür über einer Außentreppe: Podest und zwei Stufen an der Wand entlang, Eisengeländer
    b = K.teil('eg_treppe', 'eg', art='tuer', loch=LV, sitz=ST_, gewicht=1, boden=1, breit=1)
    gew(b, [(.14, 0), (.14, .025), (0, .025), (0, -.22)], LV[1:] + LV[:1], zu=False)
    tuerblatt(b, LV)
    b.quader(-.64, -ST_, 0, .64, -.05, .86, 'bruch', ohne='hou')
    b.quader(-.67, -.05, 0, .67, 0, .90, 'stein', ohne='h')
    for i in (1, 2):
        xa, yo = .64 + (i - 1) * .29, -ST_ / 3 * i
        b.quader(xa, -ST_, 0, xa + .29, yo - .04, .86, 'bruch', ohne='houl')
        b.quader(xa, yo - .04, 0, xa + .31, yo, .90, 'stein', ohne='hl')
    for x, y in ((-.62, 0), (.62, 0), (1.20, -ST_ * 2 / 3)):
        b.stab((x, y, .84), (x, y + .92, .84), .025, 'eisen')
    strebe(b, (-.62, .92, .84), (.62, .92, .84), .03, 'eisen', n=4)
    strebe(b, (.62, .92, .84), (1.20, .92 - ST_ * 2 / 3, .84), .03, 'eisen', n=4)
    strebe(b, (-.62, .92, .84), (-.62, .92, 0), .03, 'eisen', n=4)

    XF_, HF, SF = .36, .86, 1.30
    LF = bogen('gerade', -XF_, XF_, 0, HF)
    b = K.teil('eg_fenster', 'eg', art='fenster', loch=LF, sitz=SF, gewicht=4)           # kleines vergittertes Fenster
    gew(b, GEWK, LF)
    bank(b, 2 * XF_, aus=.06, ueber=.12)
    b.fenster(LF, .18, 'holz', 'glas', nx=2, ny=2)
    b.gitter(-XF_, 0, XF_, HF, -.05, 4, 3, 'eisen')

    RK, HK2, SK2 = .72, 1.28, .06
    LKe = bogen('rund', -RK, RK, 0, HK2, n=8)
    b = K.teil('eg_keller', 'eg', art='tor', loch=LKe, sitz=SK2, gewicht=1.3, boden=1)   # Rundbogentor zu Keller, Stall oder Bootslager
    gew(b, [(.20, 0), (.20, .035), (0, .035), (0, -.26)], LKe[1:] + LKe[:1], zu=False)
    b.scheibe(LKe, -.22, 'tuer')
    b.quader(-.012, 0, -.22, .012, HK2 + RK, -.205, 'tuer', ohne='hou')
    for s in (-1, 1):
        for y in (.35, 1.15):
            xa, xb = sorted((s * RK, s * (RK - .5)))
            b.viereck((xa, y, -.214), (xb, y, -.214), (xb, y + .06, -.214), (xa, y + .06, -.214), 'eisen')
    b.quader(-RK - .2, -SK2, 0, RK + .2, 0, .12, 'steinfuss', ohne='hu')

    XL, HL2, SL2 = .95, 2.18, .04
    LLa = bogen('gerade', -XL, XL, 0, HL2)
    b = K.teil('eg_laden', 'eg', art='laden', loch=LLa, sitz=SL2, gewicht=.9, boden=1, breit=1)   # kleiner Laden oder Garage mit Rolltor
    gew(b, [(.14, 0), (.14, .03), (0, .03), (0, -.20)], LLa[1:] + LLa[:1], zu=False)
    b.viereck((-XL, 0, -.15), (XL, 0, -.15), (XL, HL2 - .28, -.15), (-XL, HL2 - .28, -.15), 'rolltor')
    b.quader(-XL, HL2 - .28, -.18, XL, HL2, -.04, 'blech', ohne='hlro')
    b.quader(-XL + .0, 0, -.16, XL, .09, -.125, 'blech', ohne='hlru')

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=1.32)     # Génoise: drei Reihen vermörtelter Hohlziegel, jede weiter vorn als die darunter
    h, yo, zs = .075, .07, (0, .07, .14, .21)
    for r in range(3):
        yb = -yo - (3 - r) * h
        b.profil([(zs[r], yb), (zs[r + 1], yb)], 0, 1.32, 'genoise_u')
        b.profil([(zs[r + 1], yb), (zs[r + 1], yb + h)], 0, 1.32, 'genoise')
    b.profil([(.21, -yo), (.275, -yo), (.275, -yo + .03), (0, .0)], 0, 1.32, 'pfanne')

    b = K.teil('sims_kehle', 'sims', breite=2.0)   # schlichtes gemaltes Putzgesims mit Hohlkehle (Ligurien)
    b.profil([(0, -.40), (.03, -.40), (.05, -.36), (.05, -.30), (.13, -.18), (.20, -.15), (.20, -.10), (0, -.07)], 0, 2.0, 'gemalt')

    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
    b.profil([(.04, 0), (.04, .40), (.025, .45), (0, .45)], 0, 2.0, 'steinfuss')

    b = K.teil('band_gemalt', 'band', breite=2.0)  # aufgemaltes Gurtband
    b.viereck((0, -.10, .008), (2.0, -.10, .008), (2.0, .08, .008), (0, .08, .008), 'gemalt')

    HEc = 2.9
    b = K.teil('ecke', 'ecke')                     # Eckquader aus behauenem Stein, abwechselnd stärker vortretend
    for i in range(8):
        ya, yb, vor = i * HEc / 8, (i + 1) * HEc / 8, (.045 if i % 2 else .026)
        b.quader(-.17, ya, 0, .17, yb, vor, 'stein', ohne='h' + ('' if i % 2 else 'ou'))
    b = K.teil('ecke_gemalt', 'ecke')              # aufgemalte Eckquader
    for i in range(8):
        ya, yb, br = i * HEc / 8 + .015, (i + 1) * HEc / 8 - .015, (.18 if i % 2 else .14)
        b.viereck((-br, ya, .008), (br, ya, .008), (br, yb, .008), (-br, yb, .008), 'gemalt')

    # ---------- Dach ----------
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3)
    kamin(b)
    b = K.teil('dach_antenne', 'dach', art='antenne', gewicht=1.5)
    antenne(b)

    # ---------- Anbauten ----------
    b = K.teil('anbau_toepfe', 'anbau', hoehe=0, anteil=.14)       # Tontöpfe mit Geranien und Oleander am Wandfuß
    topf(b, -.34, .30, r=.21, h=.38, pflanze=.62, n=10)
    topf(b, .16, .24, r=.15, h=.26, pflanze=.34, n=10)
    topf(b, .50, .36, r=.12, h=.20, pflanze=0, n=8)
    b = K.teil('anbau_bank', 'anbau', hoehe=0, anteil=.06)         # Steinbank an der Hauswand
    b.quader(-.75, .40, .02, .75, .47, .42, 'stein', ohne='h')
    for x in (-.55, .55):
        b.quader(x - .09, 0, .05, x + .09, .40, .38, 'bruch', ohne='ou')
    b = K.teil('anbau_pergola', 'anbau', hoehe=2.25, anteil=.03)   # Pergola: Holzgerüst vor der Wand, darüber Schilfmatten gegen die Sonne
    PA, PB = 1.5, 2.2
    for s2 in (-1, 1):
        x = s2 * PB / 2
        b.stab((x, -2.25, PA), (x, 0, PA), .10, 'holz')
        b.quader(x - .045, 0, 0, x + .045, .11, PA + .16, 'holz', ohne='h')
    for i in range(5):
        z = .22 + i * (PA - .22) / 4
        b.quader(-PB / 2 - .2, .11, z - .03, PB / 2 + .2, .17, z + .03, 'holz')
    b.quader(-PB / 2 - .12, .17, .16, PB / 2 + .12, .192, PA + .12, 'schilf')          # zwei Schilfmatten, die zweite liegt versetzt darüber
    b.quader(-PB / 2 - .04, .192, .34, PB * .16, .212, PA + .21, 'schilf')
    b = K.teil('anbau_lampe', 'anbau', hoehe=2.75, anteil=.06)     # Wandarm mit Blechschirm
    strebe(b, (0, 0, 0), (0, .14, .42), .02, 'eisen')
    strebe(b, (0, -.2, 0), (0, .08, .26), .014, 'eisen')
    b.dreh([(0, -.02), (.16, -.02), (.175, -.01), (.05, .10), (0, .13)], 0, .44, 8, 'blech', y0=.0)
    b = K.teil('anbau_waesche', 'anbau', hoehe=-.16, anteil=.06, geschosse='og', platz='fenster')
    waesche(b, breite=1.5)

    # ---------- Kachelbare Flächen ----------
    eigene_kachel('wand', 'medieval_wall_01', 2.0, 'mittelmeer_altputz', hell=.82, relief=.55)   # buckliger alter Kalkputz, farblos gestellt, Relief gedämpft
    K.kachel('glatt', 'yellow_plaster', 2.0, hell=.82)      # glatterer Putz für die bemalten Häuser der Küste
    K.kachel('bruch', 'plaster_stone_wall_02', 2.12)        # Bruchstein in Mörtel: zeigt sich, wo der Putz fehlt
    K.kachel('stein', 'yellow_stone_wall', 2.0)             # honigfarbener Kalkbruchstein als ganze Wand
    dach_kachel('dach', 'clay_roof_tiles_02', 2.5)

    STEINTON = ['#ece6da', '#ded7cc', '#f2eadc', '#d8d1c6', '#e6dccb']
    K.regeln = {
        'feld': [2.3, 3.1], 'geschoss': G, 'erdgeschoss': E, 'rand': .5,
        'wand': {'kachel': 'wand', 'mauer': 'bruch', 'abplatzen': .5, 'feucht': .5, 'algen': .3, 'flecken': .9},
        'waende': [{'name': 'stein', 'kachel': 'stein', 'abplatzen': 0, 'feucht': .3, 'algen': .3, 'flecken': .3, 'gewicht': .3, 'familien': ['bretter'], 'farben': STEINTON}],
        'farben': {'wand': ['#e3cfa6', '#d9b37a', '#e8dcc0', '#cf9f6a', '#d6a58a', '#efe4cc', '#dcc08a', '#e0c8a8', '#c9a070'],
                   'akzent': ['#a3a8c8', '#8aa088', '#8fa5b8', '#6a4c38', '#4a6a50', '#7aaaa8', '#8a3c30', '#a8b0a8', '#5a6c88']},
        'dach': {'form': 'sattel', 'neigung': 17, 'ueberstand': .30, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': DACHTON, 'kamine': .9},
        'haus': {'breite': [5, 9.5], 'traufsprung': 1.4},
        'balkon': .15, 'balkonGeschosse': [1], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .25,
        'tueren': {'abstand': 8, 'mitte': .35, 'wand': 2.6},
    }
    K.fertig(None)
    K.basis = open(os.path.join(K.aus, K.name + '.json'), encoding='utf-8').read()
    gemeinsam = ['eg_tuer', 'eg_fenster', 'eg_keller', 'dach_kamin', 'anbau_toepfe', 'anbau_lampe']
    spielart('mittelmeer_dorf', K.regeln, gemeinsam + ['og_k_a', 'og_k_zu', 'og_k_halb', 'og_k_blume', 'og_l_a', 'og_l_zu', 'og_l_halb', 'og_balkon_d', 'eg_tuer_dach', 'eg_treppe', 'eg_laden', 'sims', 'sockel', 'ecke',
                                                       'dach_antenne', 'anbau_bank', 'anbau_pergola', 'anbau_waesche'])
    spielart('mittelmeer_stein', dict(K.regeln, wand={'kachel': 'stein', 'abplatzen': 0, 'feucht': .3, 'algen': .3, 'flecken': .3}, balkon=0, symmetrie=.15,
                                      waende=[{'name': 'putz', 'kachel': 'wand', 'mauer': 'bruch', 'abplatzen': .7, 'feucht': .5, 'algen': .3, 'flecken': .9, 'gewicht': .22, 'farben': ['#e3cfa6', '#d9b37a', '#e8dcc0', '#d6a58a']}],
                                      farben={'wand': STEINTON, 'akzent': ['#a3a8c8', '#8aa088', '#8fa5b8', '#6a4c38', '#4a6a50', '#8a3c30', '#a8b0a8']}),
              gemeinsam + ['og_k_a', 'og_k_zu', 'og_k_halb', 'og_k_blume', 'eg_tuer_dach', 'eg_treppe', 'sims', 'ecke', 'anbau_bank', 'anbau_pergola'])
    spielart('mittelmeer_ligurien', dict(K.regeln, feld=[2.2, 2.9], geschoss=3.05, erdgeschoss=3.3, rand=.45, waende=[],
                                         wand={'kachel': 'glatt', 'mauer': 'bruch', 'abplatzen': .22, 'feucht': .7, 'algen': .25, 'flecken': .8},
                                         farben={'wand': ['#d9694a', '#e8ae4a', '#e68a55', '#e39a92', '#c9d3a8', '#f0d58a', '#c94c3a', '#e6c39a', '#d98a6a', '#f2e0b0', '#e07a5a'], 'akzent': ['#2e5a3c', '#35604a', '#2a4d3a', '#3d6a50']},
                                         dach={'form': 'sattel', 'neigung': 20, 'ueberstand': .28, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': DACHTON, 'kamine': 1.1},
                                         haus={'breite': [4.5, 7.5], 'traufsprung': 2.4}, balkon=.3, balkonGeschosse=[1, 2, 3], band=.75, baender='alle', symmetrie=.4, tueren={'abstand': 7, 'mitte': .4, 'wand': 2.6}),
              gemeinsam + ['og_g_a', 'og_g_kipp', 'og_g_zu', 'og_g_finta', 'og_balkon_g', 'eg_laden', 'sims_kehle', 'sockel', 'band_gemalt', 'ecke_gemalt', 'dach_antenne', 'anbau_waesche'],
              mehr={'anbau_waesche': {'anteil': .12}, 'eg_keller': {'gewicht': 2.2}, 'anbau_toepfe': {'anteil': .08}})
    if vorschau:
        R = lambda *n: list(n)
        K.vorschau(vorschau, reihen=[R('eg_fenster', 'eg_tuer', 'eg_keller', 'eg_tuer_dach', 'eg_laden', 'eg_treppe'), R('og_k_a', 'og_k_halb', 'og_balkon_d', 'og_k_blume', 'og_l_a', 'og_l_halb'), R('og_g_a', 'og_g_kipp', 'og_g_finta', 'og_g_zu', 'og_l_zu', 'og_k_zu')],
                   feld=2.6, wand=(.70, .52, .30), akzent=(.22, .27, .38))


if NUR == 'kacheln':      # nur die selbst gemachten Wand- und Dachbilder neu schreiben: Sekunden statt Minuten
    K = Bausatz('mittelmeer', a[0], a[1])
    dach_kachel('dach', 'clay_roof_tiles_02', 2.5)
    fugen_kachel('fugen', 'Travertine009', 2.76)
    eigene_kachel('terrasse', 'Concrete036', 2.4, 'mittelmeer_terrasse', hell=.62, relief=.7)
    eigene_kachel('wand', 'medieval_wall_01', 2.0, 'mittelmeer_altputz', hell=.82, relief=.55)
if NUR in ('', 'stadt'):
    stadt(a[1], a[2] if len(a) > 2 else None)
if NUR in ('', 'dorf'):
    dorf(a[1], a[2].replace('.png', '-dorf.png') if len(a) > 2 else None)
