# Preikestolen über dem Lysefjord: die ebene Granitplatte mit ihren senkrechten Wänden, an der die Strecke endet. Das Höhenmodell (30 m) macht daraus einen Hang, der zum Ende um 29 m abfällt.
# Umriss nach dem Verlauf der Strecke und Fotos (Wikimedia Commons), etwas größer als in echt (dort rund 25 mal 25 m), damit der Weg der Karte ganz auf dem Fels liegt.
# Achsen: x Ost, y Nord, z = 0 auf 577 m (Höhe des Geländemodells am Zugang). Aufruf: blender -b --factory-startup -P mark_preikestolen.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_bau import welt  # noqa: E402

LAT, LON, NULL = 58.98639, 6.18776, 577.
MX, MY = 56., 42.                                                                       # Modellmitte
# Umriss gegen den Uhrzeigersinn, dritte Zahl: Tiefe der Wand darunter (0: Übergang in den Hang)
RAND = [(22., -16., 90.), (60., -22., 170.), (66., 4., 180.), (71., 34., 180.), (88., 70., 170.), (96., 110., 90.), (76., 112., 5.), (56., 108., 5.), (44., 80., 5.), (26., 50., 5.), (18., 20., 8.)]
SPALT = [(20., 33.), (31., 29.5), (44., 27.), (52., 22.5), (68.5, 20.)]                 # der bekannte Riss quer durch die Platte
# feinere Risse: Punkte, halbe Breite
RISSE = [([(30., 8.), (38., 12.), (49., 11.), (63., 6.)], .05), ([(47., -14.), (45., -2.), (49., 11.), (46., 26.5)], .06), ([(33., 60.), (47., 55.), (62., 58.), (80., 55.)], .07), ([(55., 23.), (58., 40.), (56., 56.5), (63., 78.), (66., 108.)], .05), ([(48., 84.), (62., 79.), (77., 82.), (90., 80.)], .06), ([(31., 30.), (36., 43.), (34., 59.)], .05)]
TAB = zufall(604).uniform(-1, 1, 8192)


def rau(s, k):
    """Glattes Rauschen, -1 bis 1"""
    s += k * 37.7
    i = math.floor(s)
    f = s - i
    f = f * f * (3 - 2 * f)
    return float(TAB[i % 8192] * (1 - f) + TAB[(i + 1) % 8192] * f)


def rau2(x, y, k):
    j = math.floor(y)
    f = y - j
    f = f * f * (3 - 2 * f)
    return rau(x, k + 3.3 * j) * (1 - f) + rau(x, k + 3.3 * (j + 1)) * f


def linie(schritt):
    """Rand in Schritten: x, y, Tiefe, Länge, Richtung nach außen"""
    out, s = [], 0.
    for a, b in zip(RAND, RAND[1:] + RAND[:1]):
        l = math.dist(a[:2], b[:2])
        n = max(1, round(l / schritt))
        for i in range(n):
            t = i / n
            out.append([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, s + l * t])
        s += l
    for i, p in enumerate(out):
        a, b = out[i - 1], out[(i + 1) % len(out)]
        d = math.dist(a[:2], b[:2])
        p += [(b[1] - a[1]) / d, -(b[0] - a[0]) / d]
    return out


def platte(N, st):
    L = linie((3., 7., 16.)[st])
    reihen = ((0, .012, .05, .10, .17, .25, .35, .47, .6, .78, 1.) if st == 0 else (0, .05, .17, .4, 1.) if st == 1 else (0, 1.))
    ringe = []
    for x, y, tief, s, nx, ny in L:
        zacke = .9 * rau(s / 7., 3) * (tief > 20)                                          # Kante in Zacken ausgebrochen
        spalte = max(0., rau(s / 5.3, 7) - .35) * 2.6 * (st < 2)                           # senkrechte Klüfte
        l = [N.punkt((x + nx * zacke - MX, y + ny * zacke - MY, .1))]
        for t in reihen[1:]:
            tafel = 1.6 * round(rau2(s / 9., t * 4.5, 11) * 2) / 2 * min(1., t * 12)        # Tafeln, die vor- und zurückspringen
            v = zacke + tafel + 9. * t - spalte * min(1., t * 30) + .5 * rau2(s / 3., t * 9, 17) * (st == 0)
            l.append(N.punkt((x + nx * v - MX, y + ny * v - MY, .1 - tief * t)))
        ringe.append(l)
    for a, b in zip(ringe, ringe[1:] + ringe[:1]):
        for j in range(len(reihen) - 1):
            q = (a[j + 1], b[j + 1], b[j], a[j])
            N.flaeche([q[0], q[1], q[2]], 'wand'), N.flaeche([q[0], q[2], q[3]], 'wand')
    # Oberseite: eben, damit Weg und Fels überall zusammenpassen
    N.flaeche([l[0] for l in ringe], 'granit')
    for l, halb in [(SPALT, .16)] + (RISSE if st == 0 else []):
        for a, b in zip(l, l[1:]):
            if st == 2:
                continue
            d = math.dist(a, b)
            q = (-(b[1] - a[1]) / d * halb, (b[0] - a[0]) / d * halb)
            N.flaeche([(a[0] - q[0] - MX, a[1] - q[1] - MY, .115), (b[0] - q[0] - MX, b[1] - q[1] - MY, .115), (b[0] + q[0] - MX, b[1] + q[1] - MY, .115), (a[0] + q[0] - MX, a[1] + q[1] - MY, .115)], 'spalt')
    # Blöcke am Fuß der Bergwand, links und rechts vom Weg frei
    for i, (x, y, r) in enumerate([(27., 41., 1.5), (30., 47., 1.), (24., 34., 1.9), (36., 60., 1.3), (41., 68., 1.8), (46., 78., 1.1), (52., 92., 1.6), (22., 24., 1.2), (57., 101., 1.2)]):
        n, h = ((9, 4), (6, 2), (5, 1))[st]
        ob = [[N.punkt((x - MX + math.cos(2 * math.pi * k / n) * r * math.cos(j / h * 1.45) * (1 + .25 * rau(k * 1.3 + i, 23)), y - MY + math.sin(2 * math.pi * k / n) * r * .8 * math.cos(j / h * 1.45) * (1 + .25 * rau(k * 1.7 + i, 29)),
                        r * .75 * math.sin(j / h * 1.45) * (1 + .2 * rau(k + j * 2. + i, 31)) - .1 * (j == 0))) for k in range(n)] for j in range(h + 1)]
        for a, b in zip(ob, ob[1:]):
            for k in range(n):
                N.flaeche([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], 'granit')
        N.flaeche(ob[-1], 'granit')


def preikestolen(lib, aus):
    M = Mal('preikestolen', lib, aus, name='Preikestolen', atlas=(2048, 1024, 512), gross=1.5)
    kw = dict(einfarbig=True, var=.14, dreck=(.09, .08, .07))
    M.foto('wand', 'cliff_side', 17., hell=.22, farbe=(1.12, 1., .85), rau=1., schmutz=.5, streifen=.9, moos=.08, **kw)
    M.foto('granit', 'rock_face', 7., hell=.235, farbe=(1.15, 1., .82), rau=1., schmutz=.6, streifen=0., moos=.16, streu=True, **{**kw, 'var': .24})
    M.farbton('spalt', (.035, .032, .03), rau=1.)
    for st in (0, 1, 2):
        N = M.netz('platte%d' % st)
        platte(N, st)
        M.stufe(st, N, kaefig=(.4, 1.5, 5.)[st])
    la, lo = LAT + MY / 110950, LON + MX / (111320 * math.cos(math.radians(LAT)))
    w = welt(la, lo, 0.)
    ring = [w(x - MX, y - MY) for x, y, _ in RAND]
    # Das Raster des Geländes ist 13 m weit: an den Abstürzen endet die ebene Fläche deshalb vorher, sonst stünde der Hang vor der Wand
    innen = [(26., -5.), (50., -9.), (54., 6.), (60., 38.), (77., 74.), (84., 112.), (56., 108.), (44., 80.), (26., 50.), (18., 20.)]
    M.fertig(la, lo, 0., wikidata='Q208465', sicht=6000, hoehe=NULL, grund=ring, eigen=[ring], ao=.8,
             eben=dict(ring=[w(x - MX, y - MY) for x, y in innen], hoehe=NULL, rand=0., saum=5.))


if __name__ == '__main__':
    a = argumente()
    preikestolen(a[0], a[1])
