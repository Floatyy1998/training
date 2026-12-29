# Hof des Dresdner Zwingers als eigener Boden: rötlicher Kies, Pflasterkreuz, vier Rasenfelder mit Palmetten, vier Brunnenbecken, Wandbrunnen der Langgalerie, dazu Graben mit Kaimauern und die Holzbrücke am Kronentor.
# Umrisse der Rasen, Becken und des Grabens aus OpenStreetMap (gemittelt und gespiegelt), Farben und Aufbau nach Fotos (S/mark/europa/ref/zwinger). Achsen wie mark_dresden.zwinger.
# Aufruf: blender -b --factory-startup -P mark_zwingerhof.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Barock, stoffe_barock, weltpunkt  # noqa: E402

MX, MY = 6.9, -.1                                             # Schnittpunkt der beiden Wege
P_ = lambda s: [tuple(map(float, q.split(','))) for q in s.split()]
# Ein Viertel des Hofs, von der Mitte aus gemessen (x nach außen, y nach außen)
RASEN = P_('18.7,28.3 19.6,27.5 20.2,28.7 23.2,30.2 23.9,29.8 25.4,30.3 26.5,29.2 28.2,29.4 29.1,28.6 29.2,26.5 30.3,25.4 29.5,24.5 30.2,22.7 28.8,21.4 29.1,20.2 27.8,19.4 29.6,16.6 29.1,13.2 31,8 39,8 39,9.6 40.6,9.8 40.6,31.5 37.4,33 35,36.8 15,36.8 14.8,35 8.1,35 8,30.4 10.9,30 13.1,28.7 14.6,29.2 16.8,29.2')
STREIFEN = P_('7.7,30.2 7.5,35.6 14.3,35.6 14.8,37.3 35.7,37.3 37.6,33.5 41.2,31.9 41.2,9.2 39.4,9.2 39.4,7.4 30.3,7.4 29.9,10.6 28.6,13.3 29.1,15.4 28.1,18.3 25,21.2 23.6,21.2 22.9,19.4 24.1,18.4 25.3,19.2 27.5,16.5 26.9,13.1 29.2,6 41.8,6 41.8,7.5 43,7.5 43,33.5 40.6,33.7 39,34.9 37.4,37.4 37.2,39.1 12.7,39.1 12.7,37.3 5.8,37.3 5.8,28.1 11.2,27.5 13.1,26.5 14.6,27 17.5,26.6 19.3,25.1 18.4,24.5 19.1,22.7 20.1,22.5 20.9,23.4 21,25.3 20.2,26.6 17.9,28.2 16.1,28.8 12.8,28.5')
BECKEN = P_('6.5,16.7 7.2,16.7 7.4,23.1 8.7,24.2 13.2,23 14.9,23.7 20.4,20 23.9,15.2 23.2,13.4 25,9.2 24,8.6 23.7,7 17,7 14.1,6.8 13.2,8.9 11.7,9.2 10.3,10.6 9.3,13 6.5,13.9')
PALMETTE = (23.6, 24.2)                                        # Mitte der Palmette, die Blätter zeigen nach außen
QUER1 = P_('2.9,71 2.8,78.7 6.3,78.4 6.9,82 8.2,84.4 10.4,85 12.7,83.9 13.1,86.5 11.1,86.8 13.5,90.4 16.6,86 16.6,71.1 13.6,72.2 12.3,73 11.2,75 9.6,72.9 8.4,72.2')
QUER2 = P_('2.7,62.4 9.9,60.2 10.7,58.6 11.6,58.6 12.4,60.2 16.6,62.2 16.6,51.5 15.8,49.7 14.7,49.2 13.6,49.4 12.8,52.4 12.2,50.5 12.6,49.1 10,49.1 10,51 9,52.7 8.5,49.6 7.8,48.9 6.7,49.3 6.3,51.3 2.8,51.5')
SCHMAL = P_('48.5,10.2 49.2,33 53.4,33 50.8,34.4 50.2,33 48.5,33')
AUSSEN = P_('48.4,24.6 50.8,25.7 52.8,26 55.2,24.2 55.2,32.3 54.4,32.5 53.3,34.1 51,34 49.6,33.4 49,32.6 48.4,32.6')
AUSSEN2 = P_('48.4,19.8 48.2,12 49,11.6 50,10.2 52.2,10.2 53.6,11.2 54.8,11.2 55.1,19.5 52.7,18.2 50.3,18.3')
HOF = [(-52.6, -52.4), (-16.7, -52.4), (-16.6, -84.1), (-14.9, -87.9), (-11.1, -93.1), (-4.8, -97.7), (17.6, -97.8), (23.4, -93.8), (28.1, -87.8), (29.6, -84.), (29.5, -52.1), (65.6, -52.1), (65.9, -5.8), (66.6, .3), (65.9, 6.4), (67.2, 53.2),
       (31.8, 53.2), (32.1, 87.), (28.1, 94.3), (22.7, 98.7), (19.4, 100.2), (-3.3, 100.3), (-10.5, 96.1), (-15.4, 89.6), (-16.5, 86.7), (-16.6, 53.5), (-52.5, 53.5)]
# Graben aus OpenStreetMap, gegen den Uhrzeigersinn: links die Mauer des Zwingers, rechts die Ostra-Allee
GRABEN = [(62.9, -164.2), (92.8, -166.8), (100.9, -1.5), (101.3, 18.2), (104.5, 53.4), (104.4, 62.3), (88.4, 63.1), (81., 51.4), (72., -63.3), (70.6, -85.9), (68.1, -121.5), (63.9, -160.5)]


def ohren(ring):
    """Zerlegt einen Ring ohne Selbstüberschneidung in Dreiecke (Ohrenverfahren), gegen den Uhrzeigersinn"""
    p = list(ring)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) < 0:
        p.reverse()
    kreuz = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    aus = []
    while len(p) > 3:
        gut = None
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
            k = kreuz(a, b, c)
            if k <= 1e-9 or any(kreuz(a, b, q) >= -1e-9 and kreuz(b, c, q) >= -1e-9 and kreuz(c, a, q) >= -1e-9 for q in p if q not in (a, b, c)):
                continue
            w = k / max(math.dist(a, b), math.dist(b, c), math.dist(c, a)) ** 2      # möglichst keine Splitter
            if gut is None or w > gut[0]:
                gut = (w, i)
        if gut is None:
            break
        i = gut[1]
        aus.append((p[i - 1], p[i], p[(i + 1) % len(p)]))
        p.pop(i)
    return aus + [tuple(p)]


def viertel(ring):
    """Ein Umriss im Viertel -> die vier gespiegelten im Hof"""
    for sx in (1, -1):
        for sy in (1, -1):
            yield [(MX + sx * x, MY + sy * y) for x, y in ring]


def decke(N, ring, z, mat, rand=0., rmat='stein'):
    for t in ohren(ring):
        N.flaeche([(*q, z) for q in t], mat)
    if rand:
        r = ring if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) > 0 else ring[::-1]
        for a, b in zip(r, r[1:] + r[:1]):
            N.flaeche([(*a, z - rand), (*b, z - rand), (*b, z), (*a, z)], rmat)


def versetzt(ring, d):
    """Ring um d nach außen geschoben (Gehrung begrenzt)"""
    r = ring if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) > 0 else ring[::-1]
    aus = []
    for i, p in enumerate(r):
        a, b = r[i - 1], r[(i + 1) % len(r)]
        n1, n2 = [((q[1] - o[1]) / math.dist(o, q), -(q[0] - o[0]) / math.dist(o, q)) for o, q in ((a, p), (p, b))]
        m = (n1[0] + n2[0], n1[1] + n2[1])
        k = d / max(.45, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        aus.append((p[0] + m[0] * k, p[1] + m[1] * k))
    return aus


def becken(N, st, ring):
    """Brunnenbecken: Sandsteinrand mit Wulst, innen dunkle Wand, Wasser knapp unter dem Rand, in der Mitte ein niedriger Stock mit Schale"""
    innen = ring if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) > 0 else ring[::-1]
    decke(N, innen, .26, 'wasser')
    if st == 2:
        return
    s = [(.52, .06), (.52, .16), (.40, .20), (.36, .40), (.46, .46), (.44, .54), (0, .54), (0, .22)] if st == 0 else [(.46, .06), (.42, .52), (0, .52), (0, .22)]
    ringe = [versetzt(innen, d) if d else innen for d, _ in s]
    n = len(innen)
    for (ra, (_, za)), (rb, (_, zb)) in zip(zip(ringe, s), zip(ringe[1:], s[1:])):
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([(*ra[i], za), (*ra[j], za), (*rb[j], zb), (*rb[i], zb)], 'stein')
    c = (sum(p[0] for p in innen) / n, sum(p[1] for p in innen) / n)
    N.dreh([(.9, .2), (.8, .5), (.35, .7), (.3, 1.1), (.75, 1.35), (.7, 1.42), (0, 1.36)] if st == 0 else [(.8, .2), (.3, .9), (.6, 1.4), (0, 1.41)], 'stein', n=12 if st == 0 else 6, mitte=c, zu=False)


def wandbrunnen(N, st, x, y):
    """Schalenbrunnen vor den Pfeilern der Langgalerie: drei Muschelschalen übereinander, obenauf eine Figur"""
    p = [(1.5, .05), (1.5, .45), (1.3, .5), (1.3, .3), (.5, .3), (.42, 1.2), (.95, 1.5), (1., 1.62), (.38, 1.7), (.34, 2.5), (.7, 2.75), (.74, 2.87), (.28, 2.95), (.26, 3.5), (.42, 3.7), (.30, 4.2), (.20, 4.6), (.16, 4.95), (0, 5.05)]
    N.dreh(p if st == 0 else [(1.4, .05), (1.3, .45), (.45, .5), (.9, 1.55), (.35, 1.7), (.7, 2.8), (.3, 2.95), (.3, 4.3), (0, 5.)], 'stein', n=9 if st == 0 else 5, mitte=(x, y), zu=False)


def gelaende(x, y):
    """Höhe des Geländes am Graben über dem Hof: am Zwinger eben, jenseits des Grabens gut einen Meter tiefer (gemessen im Höhenmodell der Welt)"""
    d = max(0., min(1., ((x - 76 if y > -87 else math.hypot(max(0., x - 72), y + 87)) - 3) / 25))
    return (-1.1 + .0127 * min(y, 0.) + .004 * max(y, 0.)) * d * d * (3 - 2 * d)


def balken(N, a, b, y0, y1, dick, mat='holz', enden=False):
    """Schräger Balken längs x: a, b = (x, Oberkante)"""
    (xa, za), (xb, zb) = a, b
    N.flaeche([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], mat)
    N.flaeche([(xa, y1, za - dick), (xb, y1, zb - dick), (xb, y0, zb - dick), (xa, y0, za - dick)], mat)
    N.flaeche([(xa, y0, za - dick), (xb, y0, zb - dick), (xb, y0, zb), (xa, y0, za)], mat)
    N.flaeche([(xb, y1, zb - dick), (xa, y1, za - dick), (xa, y1, za), (xb, y1, zb)], mat)
    if enden:
        N.flaeche([(xa, y1, za - dick), (xa, y0, za - dick), (xa, y0, za), (xa, y1, za)], mat)
        N.flaeche([(xb, y0, zb - dick), (xb, y1, zb - dick), (xb, y1, zb), (xb, y0, zb)], mat)


def holzbruecke(N, st):
    """Hölzerne Grabenbrücke zum Kronentor: Bohlen auf Jochen, Geländer mit Andreaskreuzen"""
    x0, x1, b, m = 74.6, 102.2, 2.7, .3
    zu, h = gelaende(x1, m) + .10, lambda x: .12 + (zu - .12) * (x - x0) / (x1 - x0)
    balken(N, (x0, .12), (x1, zu), m - b, m + b, .44, enden=True)
    if st == 2:
        return
    n, w = 9, (x1 - x0 - .2) / 9
    for s in (-1, 1):
        y = m + s * (b - .12)
        balken(N, (x0, 1.24), (x1, zu + 1.12), y - .07, y + .07, .12, enden=True)
        for i in range(n + 1):
            x = x0 + .1 + w * i
            N.quader(x - .08, y - .08, h(x) - .02, x + .08, y + .08, h(x) + 1.2, 'holz', ohne='u')
            if i < n and st == 0:
                xa, xb = x + .08, x + w - .08
                balken(N, (xa, h(xa) + .20), (xb, h(xb) + 1.02), y - .035, y + .035, .10)
                balken(N, (xa, h(xa) + 1.02), (xb, h(xb) + .20), y - .03, y + .03, .10)
    for i in range(1, 5):
        x = x0 + (x1 - x0) * i / 5
        for s in (-1, 0, 1):
            N.quader(x - .16, m + s * 2. - .16, -6.5, x + .16, m + s * 2. + .16, h(x) - .4, 'holz', ohne='uo')
        N.quader(x - .18, m - b, h(x) - .75, x + .18, m + b, h(x) - .42, 'holz', ohne='o')


def kaimauer(N, st):
    """Futtermauern rings um den Graben mit Abdeckplatte, oben dem Gelände nach"""
    dicht = []
    for a, b in zip(GRABEN, GRABEN[1:] + GRABEN[:1]):
        k = max(1, round(math.dist(a, b) / (9 if st == 0 else 24)))
        dicht += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    innen, wulst, aussen = (versetzt(dicht, d) for d in (-.12, -.22, .45))
    z = [gelaende(*p) for p in dicht]
    n = len(dicht)
    for i in range(n):
        j = (i + 1) % n
        reihe = lambda r, dz: ((*r[i], z[i] + dz), (*r[j], z[j] + dz))
        def band(r, u, q, o, mat):
            (a, b), (d, c) = reihe(r, u), reihe(q, o)
            N.flaeche([b, a, d, c], mat)
        band(innen, -6.5, innen, .06, 'quader')
        if st < 2:
            band(wulst, .06, wulst, .30, 'stein')
            band(innen, .06, wulst, .06, 'stein')
        band(innen if st == 2 else wulst, .30 if st < 2 else .06, aussen, .30, 'stein')
        if st < 2:
            band(aussen, .30, aussen, -1.2, 'stein')


def zwingerhof(lib, aus):
    lat, lon, nord = 51.053035, 13.73384, 147.7
    M = Mal('zwinger-courtyard', lib, aus, name='Zwingerhof', gross=2.2, atlas=(1024, 512, 256))
    stoffe_barock(M, dict(hell=.33, farbe=(1.16, 1., .79), schmutz=.62, var=.22, streifen=.60, patina=.22, kante=0, dreck=(.055, .048, .038)))
    # Kies gemessen an zwei Fotos: 227/181/174 in der Sonne, 174/142/121 im Schatten
    M.foto('kies', 'Gravel022', 1.6, einfarbig=True, hell=.38, farbe=(1.28, .92, .82), schmutz=.12, var=.12, streifen=0, patina=0, kante=0, dichte=.12, nk=.4, streu=True)
    M.foto('platten', 'cobblestone_floor_08', 3.2, einfarbig=True, hell=.40, farbe=(1.10, .97, .94), schmutz=.15, var=.10, streifen=0, patina=0, kante=0, dichte=.2, nk=.6)
    M.foto('rasen', 'grass_medium_01', 2.4, einfarbig=True, hell=.145, farbe=(1.04, 1.20, .64), schmutz=0, var=.12, streifen=0, patina=0, kante=0, dichte=.2, streu=True)
    M.farbton('buchs', (.035, .060, .018), rau=.95, schmutz=.2, var=.3, streifen=0, kante=0, dichte=.6)
    M.farbton('wasser', (.045, .070, .055), rau=.08, schmutz=0, var=.10, streifen=0, kante=0, dichte=.15)
    M.foto('holz', 'weathered_planks', 1.6, einfarbig=True, hell=.16, farbe=(1.1, 1., .86), schmutz=.4, var=.15, streifen=.2, patina=0, kante=0, dichte=.5)
    for st in (0, 1, 2):
        N = Barock(M, 'hof%d' % st, st, {0: [], 1: [], 2: []}).N
        decke(N, HOF, .10, 'kies')
        for x0, y0, x1, y1 in ((-52.4, MY - 2.7, 66., MY + 3.7), (MX - 2.7, -90., MX + 2.7, MY - 2.7), (MX - 2.7, MY + 3.7, MX + 2.7, 93.5)):  # Pflasterkreuz
            N.flaeche([(x0, y0, .115), (x1, y0, .115), (x1, y1, .115), (x0, y1, .115)], 'platten')
        for r in (RASEN, STREIFEN):
            for q in viertel(r):
                decke(N, q, .15, 'rasen', .06 if st == 0 else 0., 'stein')
        for q in viertel(BECKEN):
            becken(N, st, q)
        for q in viertel(AUSSEN):
            decke(N, q, .15, 'rasen')
        for q in viertel(AUSSEN2):
            decke(N, q, .15, 'rasen')
        for sx in (1, -1):
            for r in (QUER1, QUER2):
                decke(N, [(MX + sx * x, y) for x, y in r], .15, 'rasen')
            N.flaeche([(MX + sx * 9.7 + 4.9 * math.cos(math.pi * i / 6), 66.7 + 3.4 * math.sin(math.pi * i / 6), .15) for i in range(12)], 'rasen')
            N.flaeche([(MX + 51.8 + 3.4 * math.cos(math.pi * i / 5), MY + sx * 22. + 2.3 * math.sin(math.pi * i / 5), .15) for i in range(10)], 'rasen')
        for y0, y1 in ((10., 45.8), (-45., -10.4)):                          # Rasenstreifen vor der Sempergalerie
            N.flaeche([(-52.2, y0, .15), (-48.2, y0, .15), (-48.2, y1, .15), (-52.2, y1, .15)], 'rasen')
        if st < 2:
            for sx in (1, -1):                                               # Palmetten aus Rasenblättern
                for sy in (1, -1):
                    for i in range(9):
                        g = math.radians(45 + (i - 4) * 36)
                        l, b = (5., .75) if abs(i - 4) < 3 else (4.2, .6)
                        c, s = math.cos(g), math.sin(g)
                        f = lambda r, q: (MX + sx * (PALMETTE[0] + r * c - q * s), MY + sy * (PALMETTE[1] + r * s + q * c), .16)
                        q = [f(1.6, -.25), f(l * .72, -b), f(l - .15, -b * .75), f(l, 0), f(l - .15, b * .75), f(l * .72, b), f(1.6, .25)]
                        N.flaeche(q if sx * sy > 0 else q[::-1], 'rasen')
            for y in (-40.5, -32.5, -25.5, -18.5, -12.8, 13.2, 19.8, 26.8, 34., 41.5):
                wandbrunnen(N, st, 64.9 if y < 0 else 65.2, y)
        kaimauer(N, st)
        holzbruecke(N, st)
        M.stufe(st, N, kaefig=(.08, .3, .8)[st])
    w = weltpunkt(lat, lon, nord)
    ring = [w(*p) for p in HOF]
    M.fertig(lat, lon, nord, name_lokal='Zwingerhof', sicht=900, hoehe=116., grund=ring, eben={'ring': ring, 'hoehe': 116., 'rand': 3., 'saum': 25.}, eigen=[ring])


if __name__ == '__main__':
    a = argumente()
    zwingerhof(a[0], a[1])
