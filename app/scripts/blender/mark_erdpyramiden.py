# Erdpyramiden am Ritten (Finsterbachgraben): schlanke Säulen aus rötlichem Moränenlehm mit Decksteinen auf ihrem kahlen Hang, 2 Reihen feiner Grate dazwischen.
# Lage aus OpenStreetMap, an den oberen Rand des Grabens gerückt, wo man sie vom Weg aus sieht. Formen nach Fotos (Wikimedia Commons), frei nachgebaut.
# Achsen: x Ost, y Nord, z = 0 auf 973 m. Aufruf: blender -b --factory-startup -P mark_erdpyramiden.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_bau import welt  # noqa: E402

LAT, LON, NULL = 46.52005, 11.40050, 973.
R0 = zufall(1977)
TAB = R0.uniform(-1, 1, 8192)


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


# Gelände der Welt um die Gruppe, alle 20 m (Zeilen von 60 m Nord nach 60 m Süd, Spalten von 60 m West nach 60 m Ost), über NULL
HOEHEN = ((38, 22, 19, 15, 15, 12, 8), (38, 21, 20, 16, 9, 9, 2), (36, 18, 14, 13, 8, 1, -3), (14, 9, 10, 0, 1, -3, -8), (5, 7, 6, -6, -5, -7, -12), (4, 5, -1, -11, -9, -13, -16), (3, -3, -9, -14, -16, -18, -21))


def hang(x, y):
    """Gelände der Welt an dieser Stelle (aus der gerechneten Kachel abgelesen)"""
    a, b = min(5.999, max(0., (x + 60) / 20)), min(5.999, max(0., (60 - y) / 20))
    i, j = int(a), int(b)
    a, b = a - i, b - j
    return (HOEHEN[j][i] * (1 - a) + HOEHEN[j][i + 1] * a) * (1 - b) + (HOEHEN[j + 1][i] * (1 - a) + HOEHEN[j + 1][i + 1] * a) * b


def boden(x, y):
    """Der kahle Lehm: Rinnen hangabwärts, am Rand unter das Gelände gezogen"""
    e = math.hypot(x / 34., y / 44.) + .12 * rau2(x / 11., y / 11., 3)
    rinne = 1.8 * abs(rau(x / 5.5 + .8 * rau(y / 17., 5), 7)) + .5 * rau2(x / 3., y / 6., 9)
    return hang(x, y) + 1.5 + rinne * min(1., max(0., (1.05 - e) / .3)) - 7. * max(0., e - .82) / .18


# Die Säulen: x, y, Höhe, Fußhalbmesser, Deckstein (Halbmesser oder 0)
SAEULEN = [(-4., 12., 23., 3.3, 2.5), (6., 16., 17., 2.7, 1.5), (-13., 17., 19., 3., 1.6), (14., 9., 14., 2.6, 0.), (-21., 9., 15., 2.8, 1.3), (1., 2., 16., 2.8, 1.7), (-10., 1., 18., 2.9, 0.), (10., -3., 13., 2.4, 1.2)]
# Dazu Grate hangabwärts: Spitzen dicht an dicht, am Fuß miteinander verwachsen
for _g, (_gx, _ya, _yb) in enumerate(((-23., 24., -14.), (-15., 30., -28.), (-6.5, 27., -34.), (3., 30., -34.), (11.5, 24., -30.), (20., 20., -18.))):
    _y = _ya
    while _y > _yb:
        _x, _h = _gx + float(R0.uniform(-1.6, 1.6)), float(R0.uniform(7., 15.5)) * (1. - .35 * abs(_gx) / 23.)
        if all(math.hypot(_x - q[0], _y - q[1]) > 2.4 for q in SAEULEN):
            SAEULEN.append((_x, _y, _h, 1.5 + _h * .13, float(R0.uniform(.7, 1.1)) if R0.uniform() < .2 else 0.))
        _y -= float(R0.uniform(3.2, 5.6))


def stein(N, x, y, z, r, st, i):
    n, h = ((9, 4), (6, 3), (4, 1))[st]
    ob = []
    for j in range(h + 1):
        w = -.9 + (.9 + 1.2) * j / h if st < 2 else (0., 1.)[j]
        ob.append([N.punkt((x + math.cos(2 * math.pi * k / n) * r * math.cos(w) * (1 + .34 * rau(k * 1.31 + i, 23)), y + .8 * math.sin(2 * math.pi * k / n) * r * math.cos(w) * (1 + .34 * rau(k * 1.31 + i, 23)), z + r * .55 * (math.sin(w) + .75) + (.22 * math.cos(2 * math.pi * k / n + i * 2.1) + .14 * rau(k + i, 31)) * r)) for k in range(n)])
    for a, b in zip(ob, ob[1:]):
        for k in range(n):
            N.flaeche([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], 'stein')
    N.flaeche(ob[-1], 'stein')
    N.flaeche(ob[0][::-1], 'stein')


def pyramiden(lib, aus):
    M = Mal('erdpyramiden-ritten', lib, aus, name='Erdpyramiden am Ritten', atlas=(2048, 1024, 512), gross=1.2)
    kw = dict(einfarbig=True, var=.12, dreck=(.13, .10, .08))
    M.foto('lehm', 'red_laterite_soil_stones', 5., hell=.27, farbe=(1.42, 1., .68), rau=1., schmutz=.35, streifen=1., streu=True, **kw)
    M.foto('stein', 'rock_face', 3., hell=.17, farbe=(1.12, 1., .9), rau=1., schmutz=.3, streifen=0., moos=.12, **kw)
    for st in (0, 1, 2):
        N = M.netz('hang%d' % st)
        g = (3., 6., 13.)[st]
        nx, ny = round(88 / g), round(100 / g)
        P = [[N.punkt((-44 + 88 * i / nx, -50 + 100 * j / ny, boden(-44 + 88 * i / nx, -50 + 100 * j / ny))) for j in range(ny + 1)] for i in range(nx + 1)]
        for i in range(nx):
            for j in range(ny):
                if math.hypot((-44 + 88 * (i + .5) / nx) / 34., (-50 + 100 * (j + .5) / ny) / 44.) < 1.16:
                    N.flaeche([P[i][j], P[i + 1][j], P[i + 1][j + 1]], 'lehm'), N.flaeche([P[i][j], P[i + 1][j + 1], P[i][j + 1]], 'lehm')
        n, h = ((11, 6), (7, 3), (4, 1))[st]
        for i, (x, y, hoch, r, deck) in enumerate(SAEULEN):
            if st == 2 and hoch < 10.5:
                continue
            r = r * 1.3 if deck > 1.2 else r
            z0, spitze = hang(x, y) - 2.5, (deck * .40 if deck else .12)
            ringe = []
            for j in range(h + 1):
                t = j / h
                q = spitze + (r - spitze) * (1 - t) ** (1.05 if deck else 1.15)                # unter dem Stein schlank, sonst spitz
                sx, sy = .5 * rau(t * 2. + i, 41) * t, .5 * rau(t * 2. + i, 43) * t
                ringe.append([N.punkt((x + sx + math.cos(2 * math.pi * k / n) * q * (1 + (.34 * rau(k * 1.9 + i * 5, 47) + .2 * rau2(k * 2.3 + i, t * 6, 53)) * (st < 2)),
                                       y + sy + math.sin(2 * math.pi * k / n) * q * (1 + (.34 * rau(k * 1.9 + i * 5, 47) + .2 * rau2(k * 2.3 + i, t * 6, 53)) * (st < 2)), z0 + (hoch + 2.5) * t)) for k in range(n)])
            for a, b in zip(ringe, ringe[1:]):
                for k in range(n):
                    N.flaeche([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], 'lehm')
            N.flaeche(ringe[-1], 'lehm')
            if deck and (st < 2 or deck > 1.4):
                stein(N, x + .5 * rau(2. + i, 41), y + .5 * rau(2. + i, 43), z0 + hoch + 2.4, deck, st, i)
        M.stufe(st, N, kaefig=(.25, 1., 3.)[st])
    w = welt(LAT, LON, 0.)
    grund = [w(math.cos(2 * math.pi * i / 20) * 46., math.sin(2 * math.pi * i / 20) * 52.) for i in range(20)]
    # freie Sicht vom Weg, der von Nordosten darauf zuläuft und oben herum führt (2010 bis 2350 m)
    sicht = [(-44., 10.), (46., -20.), (52., 100.), (96., 255.), (62., 268.), (12., 150.), (-14., 72.), (-44., 105.), (-58., 60.)]
    M.fertig(LAT, LON, 0., wikidata='Q1354823', sicht=2500, hoehe=NULL, grund=grund, weg=[[w(*p) for p in sicht]], ao=.85)


if __name__ == '__main__':
    a = argumente()
    pyramiden(a[0], a[1])
