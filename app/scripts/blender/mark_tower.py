# London: Tower of London. Grundrisse der Mauern und Türme aus der Karte, Höhen, Fenster und Hauben nach Fotos (S/mark/europa/ref/tol).
# Achsen: x Ost, y Nord, Nullpunkt mitten in der Burg, z = 0 Fuß des Weißen Turms (7,1 m, passend zum feinen Gelände der Welt: ringsum 5 bis 6 m). Der Graben im Westen, Norden und Osten liegt gut 4 m tiefer.
# Aufruf: blender -b --factory-startup -P mark_tower.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Barock, stoffe_barock, weltpunkt  # noqa: E402
from mark_dresden import stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402

RING = [(-69.0, -68.0), (-72.9, -77.7), (-74.0, -77.5), (-75.5, -78.2), (-75.9, -80.3), (-74.5, -81.8), (-72.1, -81.0), (-52.0, -88.7), (-52.0, -89.8), (-51.0, -91.2), (-49.3, -91.4), (-48.3, -90.9), (-47.5, -88.9), (-48.4, -87.4), (-45.6, -80.4), (-44.9, -80.6), (-44.2, -78.8), (25.7, -105.6), (31.8, -106.0), (31.6, -108.5), (36.9, -108.9), (37.1, -106.4), (72.4, -108.5), (72.3, -111.2), (76.9, -111.4), (77.1, -108.8), (99.2, -110.0), (99.5, -105.3), (90.7, -104.8), (98.8, 20.5), (102.8, 20.4), (102.9, 24.1), (99.0, 24.2), (101.0, 54.2), (106.3, 57.5), (108.3, 60.7), (109.3, 65.2), (108.8, 69.5), (106.8, 74.1), (105.0, 76.4), (100.4, 79.3), (95.0, 80.0), (89.8, 78.4), (87.4, 80.5), (27.5, 106.3), (-67.1, 93.1), (-73.1, 94.0), (-77.1, 93.1), (-80.8, 90.8), (-83.2, 86.9), (-83.7, 84.6), (-83.3, 78.4), (-124.2, -29.8), (-125.3, -28.7), (-127.2, -28.4), (-129.1, -29.1), (-130.3, -30.6), (-130.6, -32.5), (-130.0, -34.3), (-128.5, -35.5), (-130.1, -39.6), (-132.0, -39.3), (-133.8, -40.0), (-135.1, -41.5), (-135.4, -43.4), (-134.7, -45.2), (-133.2, -46.4), (-131.3, -46.8), (-129.5, -46.1), (-128.3, -44.7), (-125.1, -45.9), (-126.3, -49.1), (-124.8, -53.4), (-120.6, -51.3), (-119.4, -48.1)]
TUERME = {
    'Byward Tower': [(-125.3, -28.7), (-127.2, -28.4), (-129.1, -29.1), (-130.3, -30.6), (-130.6, -32.5), (-130.0, -34.3), (-128.5, -35.5), (-130.1, -39.6), (-132.0, -39.3), (-133.8, -40.0), (-135.1, -41.5), (-135.4, -43.4), (-134.7, -45.2), (-133.2, -46.4), (-131.3, -46.8), (-129.5, -46.1), (-128.3, -44.7), (-125.1, -45.9), (-126.3, -49.1), (-124.8, -53.4), (-120.6, -51.3), (-119.4, -48.1), (-120.2, -47.7), (-118.3, -42.7), (-122.3, -41.2), (-118.9, -32.3), (-123.2, -30.6)],
    'Legges Mount': [(-73.1, 94.0), (-77.1, 93.1), (-80.8, 90.8), (-83.2, 86.9), (-83.7, 84.6), (-83.3, 78.4), (-75.0, 75.2), (-71.7, 81.8), (-65.8, 85.3), (-67.1, 93.1)],
    'Lanthorne Tower': [(24.9, -84.5), (22.4, -82.8), (22.3, -81.6), (21.2, -80.8), (20.0, -81.0), (19.2, -82.0), (19.3, -82.7), (17.0, -83.9), (15.7, -86.0), (15.7, -89.8), (17.6, -92.2), (20.7, -93.1), (23.0, -92.6), (24.8, -91.1), (26.0, -88.2)],
    'Bloody Tower': [(-49.5, -63.2), (-44.8, -52.4), (-52.6, -49.0), (-57.3, -59.8)],
    'Beauchamp Tower': [(-86.9, 21.8), (-89.1, 21.2), (-90.9, 19.8), (-92.1, 17.8), (-92.4, 15.6), (-91.8, 13.4), (-90.4, 11.5), (-88.3, 10.3), (-89.3, 7.3), (-85.6, 6.0), (-79.4, 24.5), (-83.4, 25.9), (-85.0, 21.5)],
    'Bell Tower': [(-100.5, -42.9), (-99.6, -41.4), (-98.9, -41.7), (-96.2, -35.3), (-103.2, -33.1), (-107.3, -34.2), (-109.4, -37.9), (-108.3, -41.9), (-104.6, -44.0)],
    'Wakefield Tower': [(-45.7, -58.2), (-48.1, -60.9), (-48.9, -64.4), (-48.0, -68.0), (-45.4, -70.7), (-41.7, -71.7), (-38.0, -70.9), (-36.5, -69.7), (-34.5, -66.7), (-33.2, -67.2), (-32.0, -64.3), (-34.2, -63.5), (-35.8, -59.7), (-37.8, -58.1), (-40.5, -57.0), (-44.1, -57.4)],
    'Broad Arrow Tower': [(73.3, -20.9), (70.5, -20.9), (70.5, -31.4), (73.5, -31.4), (73.6, -29.8), (76.4, -29.4), (78.2, -26.9), (78.2, -24.8), (77.2, -23.0), (75.6, -21.9), (73.3, -21.6)],
    'Constable Tower': [(70.1, 19.4), (69.9, 10.1), (74.8, 10.0), (76.8, 10.7), (78.7, 13.3), (78.8, 15.5), (77.9, 17.5), (76.1, 18.9)],
    'Salt Tower': [(73.6, -77.2), (73.7, -74.8), (70.2, -74.7), (70.1, -78.8), (67.8, -79.4), (68.1, -82.0), (68.9, -81.8), (69.4, -84.2), (71.1, -85.7), (74.2, -86.1), (76.1, -85.2), (77.3, -83.5), (77.7, -81.4), (76.4, -78.6)],
    'Brick Tower': [(49.6, 60.3), (52.0, 68.2), (51.5, 71.6), (49.7, 73.7), (48.0, 74.4), (44.5, 74.1), (42.1, 71.9), (39.5, 63.5)],
    'Martin Tower': [(70.4, 53.7), (70.3, 48.8), (73.7, 48.9), (73.6, 51.3), (75.9, 51.0), (78.1, 51.5), (79.9, 52.9), (81.1, 54.9), (81.4, 57.2), (80.8, 59.4), (79.4, 61.2), (77.5, 62.4), (75.2, 62.7), (73.0, 62.1), (71.1, 60.7), (69.9, 57.8), (68.6, 58.1), (67.5, 54.7)],
    'Bowyer Tower': [(19.3, 78.2), (17.6, 79.7), (15.3, 80.4), (12.5, 79.7), (10.6, 77.8), (9.8, 75.1), (10.2, 69.2), (16.5, 69.7), (16.6, 67.9), (20.3, 68.1), (20.0, 76.0)],
    'Flint Tower': [(-19.9, 74.6), (-21.3, 75.7), (-24.6, 76.6), (-28.3, 75.3), (-29.6, 73.8), (-30.5, 70.7), (-30.0, 64.9), (-17.8, 66.0), (-18.3, 70.7)],
    'Devereux Tower': [(-60.3, 67.4), (-61.0, 71.2), (-62.4, 73.0), (-64.4, 74.2), (-66.7, 74.5), (-68.9, 73.9), (-70.7, 72.6), (-71.8, 70.6), (-72.2, 68.3), (-71.6, 66.1), (-70.2, 64.3), (-68.2, 63.1), (-66.0, 62.8), (-57.1, 63.6), (-57.5, 67.6)],
    'Develin Tower': [(89.7, -109.6), (99.2, -110.0), (99.5, -105.3), (90.0, -104.8)],
    'Cradle Tower': [(39.6, -101.9), (39.1, -101.4), (38.4, -102.0), (30.0, -101.5), (29.4, -100.8), (28.9, -101.3), (29.5, -102.1), (29.5, -103.2), (28.3, -103.7), (28.2, -104.6), (29.3, -105.4), (29.3, -105.9), (31.8, -106.0), (31.6, -108.5), (36.9, -108.9), (37.1, -106.4), (38.6, -106.5), (38.8, -102.5)],
    'Well Tower': [(80.0, -109.0), (80.2, -105.5), (74.4, -105.3), (74.5, -97.6), (72.7, -97.6), (72.3, -111.2), (76.9, -111.4), (77.1, -108.8)],
    'St. Thomass Tower': [(-52.0, -88.7), (-52.0, -89.8), (-51.0, -91.2), (-49.3, -91.4), (-48.3, -90.9), (-47.5, -88.9), (-48.4, -87.4), (-45.6, -80.4), (-44.9, -80.6), (-43.3, -76.4), (-47.4, -74.8), (-49.0, -79.0), (-67.4, -71.8), (-66.1, -68.6), (-68.8, -67.5), (-72.9, -77.7), (-74.0, -77.5), (-75.5, -78.2), (-75.9, -80.3), (-74.5, -81.8), (-72.9, -81.7), (-72.1, -81.0)],
    'Brass Mount': [(91.3, 62.7), (90.9, 54.9), (101.0, 54.2), (106.3, 57.5), (109.0, 62.8), (109.1, 67.3), (108.1, 71.7), (105.0, 76.4), (100.4, 79.3), (97.6, 80.0), (95.0, 80.0), (89.8, 78.4), (85.6, 68.7)],
}
INNEN = [
    [(-33.2, -67.2), (15.6, -86.4), (17.0, -83.9), (-32.0, -64.3)],
    [(-86.0, 6.2), (-89.3, 7.3), (-102.1, -33.5), (-99.2, -34.4), (-89.2, -3.8), (-90.0, -3.6), (-88.7, 0.3), (-87.9, 0.1)],
    [(70.8, -74.6), (73.7, -74.7), (73.5, -31.4), (70.5, -31.4)],
    [(25.9, -87.0), (68.1, -82.0), (67.8, -79.4), (24.9, -84.5)],
    [(-17.9, 66.8), (10.2, 69.2), (10.0, 73.2), (-18.2, 70.6)],
    [(73.5, 19.4), (73.7, 48.9), (70.3, 48.8), (70.1, 19.4)],
    [(-30.1, 66.0), (-30.4, 69.6), (-57.5, 67.3), (-57.1, 63.7)],
    [(70.5, -20.9), (73.3, -20.9), (73.2, 10.0), (70.1, 10.1)],
    [(68.6, 58.1), (50.8, 63.6), (49.6, 60.3), (67.5, 54.7)],
    [(40.3, 66.5), (20.1, 72.6), (20.2, 69.4), (39.5, 63.5)],
    [(-73.2, 47.1), (-67.2, 63.0), (-69.6, 63.9), (-75.9, 47.1)],
    [(-99.6, -41.4), (-100.3, -42.5), (-57.3, -59.8), (-56.9, -58.8)],
]
KASEMATTEN = [
    [(-115.4, -33.6), (-75.0, 75.2), (-83.3, 78.4), (-124.2, -29.8)],
    [(26.0, 96.5), (85.6, 68.7), (89.8, 78.4), (87.4, 80.5), (27.5, 106.3), (-67.1, 93.1), (-65.6, 83.6)],
    [(90.9, 54.9), (82.4, -100.8), (90.2, -101.1), (90.5, -95.4), (91.3, -95.5), (98.8, 20.5), (102.8, 20.4), (102.9, 24.1), (99.0, 24.2), (101.0, 54.2)],
    [(41.8, -106.2), (72.4, -108.0), (72.5, -105.3), (71.2, -105.2), (71.5, -99.8), (44.8, -98.3), (44.6, -101.6), (42.0, -101.4)],
]


HOCH = {'Byward Tower': 7., 'Legges Mount': 4.2, 'Lanthorne Tower': 11.5, 'Bloody Tower': 9., 'Beauchamp Tower': 11., 'Bell Tower': 11.5, 'Wakefield Tower': 9.5, 'Broad Arrow Tower': 10.5, 'Constable Tower': 10.5, 'Salt Tower': 12., 'Brick Tower': 11., 'Martin Tower': 12.,
        'Bowyer Tower': 9.5, 'Flint Tower': 11., 'Devereux Tower': 10., 'Develin Tower': 3.5, 'Cradle Tower': 4.5, 'Well Tower': 5., 'St. Thomass Tower': 8.2, 'Brass Mount': 4.5}
AUSSEN = ('Byward Tower', 'Legges Mount', 'Develin Tower', 'Cradle Tower', 'Well Tower', 'St. Thomass Tower', 'Brass Mount')
FUSS = -9.
# Häuser an der Innenseite: Mitte, Maße längs und quer, Drehung, Traufe, First, Wand
HAEUSER = [(-55.7, 44.2, 26.3, 12.6, 2, 5.5, 9., 'bruch'), (57., -50., 43., 14., 90, 8., 12., 'backstein'), (59.6, 17., 26., 18., 89, 9.5, 13., 'hell'), (57.6, -12., 26.4, 11.5, 89, 8., 11.5, 'backstein'),
           (-74.8, 35.4, 21., 9., 71, 7., 11., 'dunkelziegel'), (-81., 9., 24., 8., 71, 7.5, 11.5, 'dunkelziegel'), (-91., -14., 24., 7., 71, 7., 11., 'dunkelziegel'), (-91., -36., 24., 8.5, -22, 6.5, 11.5, 'fachwerk'), (-69., -45., 18., 8.5, -22, 6.5, 11.5, 'fachwerk')]


def zinnen(B, a, b, z, dick=.55, teil=2.5, hoch=1.05, breit=.56):
    """Zinnen auf der Kante a-b: Klötze mit heller Deckplatte, außen bündig mit der Wand"""
    st, l = B.st, math.dist(a, b)
    if st == 2 or l < .9:
        return
    P = B.lage(a, b)
    n = max(1, round(l / (teil if st == 0 else teil * 2.5)))
    w = l / n
    for i in range(n):
        u, h = (i + .5) * w, w * (breit if st == 0 else .5) / 2
        klotz(B, P, u - h, u + h, z, z + hoch - .14 * (st == 0), -dick, 0., 'bruch', 'ou' if st == 0 else 'uh')
        if st == 0:
            klotz(B, P, u - h - .05, u + h + .05, z + hoch - .14, z + hoch, -dick - .04, .05, 'stein', 'u')


def koerper(B, ring, z0, z1, mat='bruch', kante=True, teil=2.5, hof=None):
    """Turm oder Mauer über dem Grundriss: Wände, Plattform hinter der Brüstung, Zinnen"""
    st, N = B.st, B.N
    if st == 2 and len(ring) > 7:
        ring = ring[::2]
    n = len(ring)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        if st < 2:
            B.N.flaeche([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mat)
            P, l = B.lage(a, b), math.dist(a, b)
            if st == 0 and l > .5:                                 # Gurt unter der Brüstung
                B.q([P(0, z1 - 1.25, .10), P(l, z1 - 1.25, .10), P(l, z1 - 1.05, .10), P(0, z1 - 1.05, .10)], 'stein')
                B.q([P(0, z1 - 1.05, .10), P(l, z1 - 1.05, .10), P(l, z1 - .98, 0.), P(0, z1 - .98, 0.)], 'stein')
        else:
            B.N.flaeche([(*a, z0), (*b, z0), (*b, z1 + .7), (*a, z1 + .7)], mat)
        if kante:
            zinnen(B, a, b, z1, teil=teil)
    N.flaeche([(*p, z1 + (.7 if st == 2 else 0.)) for p in ring], 'platte')


def scharte(B, P, u, z, b=.42, h=1.5):
    """Schmales Fenster mit hellem Gewände"""
    if B.st < 2:
        B.q([P(u - b / 2 - .22, z - .2, .05), P(u + b / 2 + .22, z - .2, .05), P(u + b / 2 + .22, z + h + .25, .05), P(u - b / 2 - .22, z + h + .25, .05)], 'stein')
        B.q([P(u - b / 2, z, .08), P(u + b / 2, z, .08), P(u + b / 2, z + h * .8, .08), P(u, z + h, .08), P(u - b / 2, z + h * .8, .08)], 'dunkel')


def ringmauer(B):
    """Äußere Mauer: außen der Umriss der Burg bis in den Graben, drei Meter Wehrgang, innen bis zum Hof"""
    st, N = B.st, B.N
    r = RING if st == 0 else RING[::2] if st == 1 else RING[::3]
    n = len(r)
    hoch = lambda p: 1.6 if p[1] < -60 else 1.6 + (p[1] + 60) / 60 * 1.9 if p[1] < 0 else 3.5
    def innen(i, d):
        a, p, b = r[i - 1], r[i], r[(i + 1) % n]
        q = [(v[0] / math.hypot(*v), v[1] / math.hypot(*v)) for v in ((p[0] - a[0], p[1] - a[1]), (b[0] - p[0], b[1] - p[1]))]
        m = (-(q[0][1] + q[1][1]), q[0][0] + q[1][0])
        l = math.hypot(*m) or 1.
        c = max(.55, l / 2)
        return p[0] + m[0] / l * d / c, p[1] + m[1] / l * d / c
    j = [innen(i, 1.6) for i in range(n)]
    for i in range(n):
        k = (i + 1) % n
        a, b, za, zb = r[i], r[k], hoch(r[i]), hoch(r[k])
        B.q([(*a, FUSS), (*b, FUSS), (*b, zb), (*a, za)], 'bruch')
        B.q([(*a, za), (*b, zb), (*j[k], zb), (*j[i], za)], 'platte')
        B.q([(*j[k], FUSS + 4.), (*j[i], FUSS + 4.), (*j[i], za), (*j[k], zb)], 'bruch')
        l = math.dist(a, b)
        if l > 6. and st < 2:                                      # lange Stücke der Steigung nach teilen, Schießscharten
            m = max(1, round(l / 14.))
            for t in range(m):
                p, q = [(a[0] + (b[0] - a[0]) * x, a[1] + (b[1] - a[1]) * x) for x in (t / m, (t + 1) / m)]
                zinnen(B, p, q, za + (zb - za) * (t + .5) / m, teil=3.1 if st == 0 else 3.4)
                if st == 0:
                    scharte(B, B.lage(p, q), l / m / 2, za + (zb - za) * (t + .5) / m - 3., .3, 1.3)


def haube(B, c, z, r, n=12):
    """Bleihaube mit Knauf und vergoldeter Wetterfahne"""
    st, N = B.st, B.N
    pr = [(r, 0.), (r * 1.01, .7), (r * .93, 1.6), (r * .77, 2.4), (r * .55, 3.1), (r * .32, 3.8), (r * .17, 4.6), (r * .10, 5.6)]
    pr = pr if st == 0 else pr[::2] + [pr[-1]] if st == 1 else [pr[0], pr[3], pr[7]]
    N.dreh([(a, z + b) for a, b in pr], 'dach', n=n if st == 0 else 8 if st == 1 else 5, mitte=c, zu=False)
    if st < 2:
        N.dreh([(.0, z + 5.4), (.5, z + 5.8), (.62, z + 6.25), (.42, z + 6.7), (0, z + 6.9)], 'dach', n=7 if st == 0 else 5, mitte=c, zu=False)
        N.quader(c[0] - .07, c[1] - .07, z + 6.8, c[0] + .07, c[1] + .07, z + 11.4, 'eisen', ohne='u')
        for w in (0, 90):
            N.quader(c[0] - 1.15, c[1] - .06, z + 8.3, c[0] + 1.15, c[1] + .06, z + 8.42, 'eisen', dreh=w, um=c)
        N.quader(c[0] - .1, c[1] - .05, z + 9.3, c[0] + 1.35, c[1] + .05, z + 10.15, 'gold', dreh=35, um=c)
        N.dreh([(.2, z + 10.6), (.48, z + 10.8), (.44, z + 11.3), (0, z + 11.75)], 'gold', n=6 if st == 0 else 4, mitte=c, zu=False)
    else:
        N.dreh([(.35, z + 5.4), (.22, z + 11.5)], 'eisen', n=3, mitte=c, zu=False)


def weisser_turm(B):
    st, N = B.st, B.N
    Z0, ZB, ZO = -4.5, 25.2, 26.6
    sw = [(-12.3, -25.6), (-12.8, -20.2), (-16.8, -20.2), (-17.3, -25.4), (-12.4, -26.)]
    apsis = [(15.1, -28.0), (18., -26.4), (19.7, -24.1), (20.3, -21.7), (20.1, -19.3), (18.9, -17.1), (17., -15.5), (15.2, -14.9)]
    rund = [(15.8 + 4.1 * math.cos(math.radians(w)), 5.9 + 4.1 * math.sin(math.radians(w))) for w in (-75, -45, -15, 15, 45, 75, 105, 135)]
    nw = [(-8.4, 10.2), (-8.4, 10.8), (-13.4, 11.3), (-13.9, 6.3), (-13.3, 6.2)]

    def strebe(P, u, z1=23.6, b=1.45, v=.42):                      # flache helle Lisene, unten stärker
        if st == 2:                                                # aus der Ferne reicht die gebackene Zeichnung
            return
        klotz(B, P, u - b / 2 - .12, u + b / 2 + .12, Z0, 9., 0., v + .22, 'weiss', 'uh')
        klotz(B, P, u - b / 2, u + b / 2, 9., z1, 0., v, 'weiss', 'uho')
        B.q([P(u - b / 2, z1, v), P(u + b / 2, z1, v), P(u + b / 2, z1 + .8, 0.), P(u - b / 2, z1 + .8, 0.)], 'weiss')

    def blendbogen(P, u, r, z):                                    # heller Bogen zwischen den Lisenen
        n = 10 if st == 0 else 5
        k = lambda q, i: P(u + q * math.cos(math.pi * i / n), z + q * math.sin(math.pi * i / n), .10)
        for i in range(n):
            B.q([k(r - .5, i), k(r, i), k(r, i + 1), k(r - .5, i + 1)], 'weiss')

    def front(a, b, felder, reihe3, tuer=None, gross=2.5):
        """Wand mit Lisenen an den Feldgrenzen und drei Fensterreihen"""
        P, l = B.lage(a, b), math.dist(a, b)
        w = l / felder
        f = []
        for i in range(felder):
            u = (i + .5) * w
            if i != tuer:
                f.append(dict(u=u, z=3.5, b=gross, h=4.9, art='bogen', tief=.55))
            f.append(dict(u=u, z=11., b=gross, h=4.7, art='bogen', tief=.55))
            if reihe3[i] == 1:
                f.append(dict(u=u, z=16.6, b=gross * .92, h=4.4, art='bogen', tief=.55))
        if st == 2:
            f = []
        B.fwand(a, b, Z0, ZB, f, 'bruch')
        if st < 2:
            for i in range(felder):
                u = (i + .5) * w
                blendbogen(P, u, w / 2 - .72, 13.2)
                if reihe3[i] == 2:                                 # gekuppelte normannische Bogen
                    for d in (-1.75, -.65, .65, 1.75):
                        B.bogenloch(P, u + d, 17.2, .36, 1.2, rahmen=.16)
                if i == tuer:
                    B.bogenloch(P, u, 3.4, 1.05, 3.0, rahmen=.45)
            for z in (9., 16.1) if st == 0 else ():
                B.q([P(0, z, .14), P(l, z, .14), P(l, z + .28, .14), P(0, z + .28, .14)], 'weiss')
                B.q([P(0, z + .28, .14), P(l, z + .28, .14), P(l, z + .42, 0), P(0, z + .42, 0)], 'weiss')
        for i in range(felder + 1):
            strebe(P, min(max(i * w, .73), l - .73))
        zinnen(B, a, b, ZB, .8, 3.1, 1.45, .60)
        return P

    front((-12.3, -25.6), (15.1, -28.0), 4, (2, 2, 1, 1), tuer=0)
    front((15.2, -14.9), (16.9, 1.95), 3, (1, 1, 1))
    front((14.7, 9.9), (-8.4, 10.2), 4, (1, 1, 1, 1))
    front((-13.3, 6.2), (-16.2, -20.2), 5, (1, 1, 1, 1, 1))
    for i, (a, b) in enumerate(zip(apsis, apsis[1:])):             # Rund der Johanneskapelle
        l = math.dist(a, b)
        f = [dict(u=l / 2, z=z, b=1.75, h=h, art='bogen', tief=.5, flach=st > 0) for z, h in ((3.8, 4.), (11., 4.1), (16.8, 3.9))] if i % 2 == 1 and st < 2 else []
        P = B.fwand(a, b, Z0, ZB, f, 'bruch')
        if st < 2:
            for z in (9., 16.1) if st == 0 else ():
                B.q([P(0, z, .14), P(l, z, .14), P(l, z + .28, .14), P(0, z + .28, .14)], 'weiss')
            if i % 2 == 1:
                blendbogen(P, l / 2, l / 2 - .25, 13.6)
        if i % 2 == 0 and i:
            strebe(P, l / 2, b=1.2)
        zinnen(B, a, b, ZB, .8, 2.6, 1.45, .62)
    # Kerne der Ecktürme, soweit sie unten vor die Wand treten
    for r in (sw, nw):
        for a, b in zip(r, r[1:]):
            l = math.dist(a, b)
            P = B.fwand(a, b, Z0, ZB, [], 'bruch')
            if st < 2 and l > 3.:
                for u in (.6, l - .6):
                    klotz(B, P, u - .55, u + .55, Z0, 34., 0., .22, 'weiss', 'uh')
    for a, b in zip(rund, rund[1:]):
        l = math.dist(a, b)
        P = B.fwand(a, b, Z0, ZB, [], 'bruch')
        if st < 2:
            klotz(B, P, .1, .9, Z0, 24., 0., .25, 'weiss', 'uh')
    N.flaeche([(*p, ZB - .1) for p in [*sw[:1], *apsis, *rund, *nw, (-16.2, -20.2), (-16.8, -20.2), (-17.3, -25.4), (-12.4, -26.)]], 'platte')
    # Satteldächer hinter den Zinnen, flach
    for x0, x1 in ((-12.5, .8), (1.6, 14.5)):
        m = (x0 + x1) / 2
        for f in ([(x0, -23.5, ZB), (m, -23.5, ZB + 2.2), (m, 6., ZB + 2.2), (x0, 6., ZB)], [(m, -23.5, ZB + 2.2), (x1, -23.5, ZB), (x1, 6., ZB), (m, 6., ZB + 2.2)]):
            N.schraeg(f, 'dach')
        N.flaeche([(x0, -23.5, ZB - .1), (x1, -23.5, ZB - .1), (m, -23.5, ZB + 2.2)], 'dach')
        N.flaeche([(x1, 6., ZB - .1), (x0, 6., ZB - .1), (m, 6., ZB + 2.2)], 'dach')
    # vier Aufsätze: drei eckig, der nordöstliche rund
    for c, dr, art in (((-14.75, -23.1), -5.5, 'eck'), ((-11.2, 8.7), -5.5, 'eck'), ((12.2, -24.6), -5.5, 'eck')):
        h = 2.72
        cc, ss = math.cos(math.radians(dr)), math.sin(math.radians(dr))
        e = [(c[0] + x * cc - y * ss, c[1] + x * ss + y * cc) for x, y in ((-h, -h), (h, -h), (h, h), (-h, h))]
        for i in range(4):
            a, b = e[i], e[(i + 1) % 4]
            P, l = B.fwand(a, b, ZB - .2, 34., [], 'bruch'), 2 * h
            if st < 2:
                for u in (.5, l - .5):
                    klotz(B, P, u - .5, u + .5, ZB - .2, 34., 0., .10, 'weiss', 'uho')
                for u, z in ((1.75, 31.3), (l - 1.75, 31.3), (l / 2, 27.6)):
                    B.bogenloch(P, u, z, .34, .85, rahmen=.18)
        g = [(c[0] + (x * cc - y * ss) * 1.13, c[1] + (x * ss + y * cc) * 1.13) for x, y in ((-h, -h), (h, -h), (h, h), (-h, h))]
        for i in range(4):
            a, b = g[i], g[(i + 1) % 4]
            B.q([(*a, 34.), (*b, 34.), (*b, 34.5), (*a, 34.5)], 'dach')
        N.flaeche([(*p, 34.) for p in g[::-1]], 'dach')
        N.flaeche([(*p, 34.5) for p in g], 'dach')
        haube(B, c, 34.5, 2.95)
    c = (15.8, 5.9)
    m = (14, 9, 6)[st]
    kr = lambda r, z: [(c[0] + r * math.cos(math.tau * i / m), c[1] + r * math.sin(math.tau * i / m), z) for i in range(m)]
    B.haut([kr(4.05, ZB - .2), kr(4.05, 33.2)], 'bruch', 8)
    ring = [p[:2] for p in kr(4.05, 0)]
    if st < 2:
        for i in range(m):
            a, b = ring[i], ring[(i + 1) % m]
            for z in (28., 31.) if st == 0 else (31.,):
                if (i + (z > 30)) % 2 == 0:
                    B.bogenloch(B.lage(a, b), math.dist(a, b) / 2, z, .36, .9, rahmen=.18)
    N.dreh([(4.05, 33.2), (4.5, 33.35), (4.5, 33.8), (3.9, 33.9)], 'dach', n=m, mitte=c, zu=False)
    haube(B, c, 33.8, 4.1, 14)
    # Fahnenmast und hölzerne Außentreppe zum hochgelegenen Eingang
    N.dreh([(.13, ZB), (.07, 44.)], 'weiss', n=5 if st == 0 else 3, mitte=(-3., -2.), zu=False)
    if st < 2:
        P = B.lage((-12.3, -25.6), (15.1, -28.))
        klotz(B, P, 1.2, 6.6, 3.1, 3.35, .3, 3.2, 'holz')
        for u in (1.4, 6.4):
            for v in (.6, 3.):
                klotz(B, P, u - .14, u + .14, Z0, 4.4, v - .14, v + .14, 'holz', 'u')
        k = 9 if st == 0 else 3
        for i in range(k):
            u, z = 6.6 + 8. * i / k, 3.2 * (1 - i / k) - 1.9 * i / k
            klotz(B, P, u, u + 8. / k + .05, z - .25, z, .8, 3.1, 'holz')
        for v in (.75, 3.1):
            B.q([P(6.6, 3.1, v), P(14.6, -1.9, v), P(14.6, -.8, v), P(6.6, 4.3, v)], 'holz')
            B.q([P(6.6, 4.3, v - .06), P(14.6, -.8, v - .06), P(14.6, -1.9, v - .06), P(6.6, 3.1, v - .06)], 'holz')


def waterloo(B):
    """Waterloo Barracks: gelber Sandstein, drei Geschosse, Zinnen, Mittelbau mit zwei runden und Ecken mit eckigen Türmen"""
    st, N = B.st, B.N
    r = [(-35.5, 41.), (-2., 41.), (-2., 39.2), (13.4, 39.2), (13.4, 41.), (47.1, 41.), (47.1, 57.4), (11.2, 57.6), (11.2, 62.8), (.2, 62.8), (.2, 57.8), (-35.5, 58.)]
    n = len(r)
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]
        l = math.dist(a, b)
        P = B.lage(a, b)
        z1 = 14. if l < 30 and i in (1, 2, 3) else 12.6
        B.N.flaeche([(*a, -4.), (*b, -4.), (*b, z1), (*a, z1)], 'hell')
        zinnen(B, a, b, z1, .5, 2.2, .9)
        if st < 2 and l > 8:
            m = round(l / 3.7)
            if st == 1:                                            # Fensterbänder statt einzelner Fenster
                for z, h in ((1.2, 2.3), (5.2, 2.3), (9.2, 2.)):
                    for k in range(m // 2):
                        u = (k + .5) * l / (m // 2)
                        B.q([P(u - .85, z, .07), P(u + .85, z, .07), P(u + .85, z + h, .07), P(u - .85, z + h, .07)], 'dunkel')
                continue
            for k in range(m):
                for z, h in ((1.2, 2.3), (5.2, 2.3), (9.2, 2.)):
                    u = (k + .5) * l / m
                    B.q([P(u - .95, z - .2, .04), P(u + .95, z - .2, .04), P(u + .95, z + h + .25, .04), P(u - .95, z + h + .25, .04)], 'stein')
                    for s in (-1, 1):
                        f = [P(u + s * .42 - .34, z, .07), P(u + s * .42 + .34, z, .07), P(u + s * .42 + .34, z + h, .07), P(u + s * .42 - .34, z + h, .07)]
                        B.q(f, 'dunkel')
    N.flaeche([(*p, 12.5) for p in r], 'platte')
    for x, y, h, rr, m in ((-34.4, 43., 16.5, 4.4, 4), (45.2, 42.2, 16.5, 4.4, 4), (-.2, 39.4, 19., 2.4, 8), (11.6, 39.2, 19., 2.4, 8), (-34.8, 56., 15.5, 2.2, 4), (46.6, 56., 15.5, 2.2, 4)):
        q = 1.414 if m == 4 else 1.
        k = [(x + rr * q * math.cos(math.tau * (i + .5) / m), y + rr * q * math.sin(math.tau * (i + .5) / m)) for i in range(m)]
        koerper(B, k, -4., h, 'hell', kante=st == 0 or m == 4, teil=2.)


def haus(B, x, y, l, t, w, z1, z2, mat):
    """Haus mit Satteldach, First längs"""
    st, N = B.st, B.N
    c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
    e = [(x + a * c - b * s, y + a * s + b * c) for a, b in ((-l / 2, -t / 2), (l / 2, -t / 2), (l / 2, t / 2), (-l / 2, t / 2))]
    f = [(x + a * c, y + a * s) for a in (-l / 2, l / 2)]
    for i in range(4):
        a, b = e[i], e[(i + 1) % 4]
        m = math.dist(a, b)
        spitze = [(*f[1 if i == 1 else 0], z2)] if i % 2 else []
        N.flaeche([(*a, -4.), (*b, -4.), (*b, z1), *spitze, (*a, z1)], mat)
        if st < 2:
            P = B.lage(a, b)
            n = max(1, round(m / (3.4 if st == 0 else 8.)))
            for k in range(n):
                for z in (1., 4.2) if z1 > 6 else (1.,):
                    u = (k + .5) * m / n
                    if st == 0:
                        B.q([P(u - .75, z - .1, .04), P(u + .75, z - .1, .04), P(u + .75, z + 2., .04), P(u - .75, z + 2., .04)], 'rahmen')
                    B.q([P(u - .62, z, .06), P(u + .62, z, .06), P(u + .62, z + 1.9, .06), P(u - .62, z + 1.9, .06)], 'dunkel')
            if mat == 'fachwerk' and st == 0:                                  # Ständer, Riegel und Streben vor weißem Putz
                k = round(m / 1.7)
                for j in range(k + 1):
                    u = min(max(m * j / k, .12), m - .12)
                    B.q([P(u - .11, -1., .07), P(u + .11, -1., .07), P(u + .11, z1, .07), P(u - .11, z1, .07)], 'balken')
                for z in (.6, 3.4, z1 - .25):
                    B.q([P(0, z, .08), P(m, z, .08), P(m, z + .24, .08), P(0, z + .24, .08)], 'balken')
    o = .35
    for i in (0, 2):
        a, b = e[i], e[i + 1]
        g = (f[1], f[0]) if i == 0 else (f[0], f[1])
        N.schraeg([(*a, z1 - .1), (*b, z1 - .1), (*g[0], z2 + .05), (*g[1], z2 + .05)], 'schiefer')
    if st < 2:
        for a in (-l * .33, l * .33):
            N.quader(x + a * c - .7, y + a * s - .45, z1, x + a * c + .7, y + a * s + .45, z2 + 1.6, 'backstein', ohne='u', dreh=w)


# Trockener Graben mit Rasen: Fuß der Ringmauer und Futtermauer gegenüber (x, y, Geländehöhe über z 0), von Südost über Norden nach West
GRABEN = [((97., -101.), (112., -100., -1.3)), ((98., -60.), (114.5, -60., -1.6)), ((99., -20.), (117., -20., -1.6)), ((100., 18.), (119., 18., -1.6)), ((104., 30.), (122., 30., -1.4)), ((105., 52.), (124., 52., -1.3)), ((108., 68.), (127., 72., -0.9)),
          ((101., 81.), (112., 97., -1.2)), ((89., 82.), (94., 102., -1.8)), ((58., 95.), (62., 115., -1.5)), ((27.5, 108.), (30., 129., -1)), ((-20., 101.), (-20., 122., -0.8)), ((-67., 95.), (-72., 115., -1.1)), ((-79., 94.), (-97., 103., -1.4)),
          ((-86., 84.), (-103., 84., -2)), ((-102., 32.), (-120., 32., -3.2)), ((-121., -22.), (-138., -20., -4.3))]
SOHLE = -5.9


def graben(B):
    """Rasen im Graben, Futtermauer mit Abdeckung und Geländer, oben ein Streifen Gehweg bis ans Gelände der Welt"""
    N, st = B.N, B.st
    l = [(p, f[:2], f[2]) for p, f in GRABEN]
    n = len(l)
    aus = []                                                       # Richtung nach außen je Punkt der Futtermauer
    for p, f, _ in l:
        d = math.dist(p, f)
        aus.append(((f[0] - p[0]) / d, (f[1] - p[1]) / d))
    rand = lambda i, v: (l[i][1][0] + aus[i][0] * v, l[i][1][1] + aus[i][1] * v)
    for i in range(n - 1):
        j = i + 1
        zi, zj = l[i][2], l[j][2]
        oben = .75
        if i >= 12:                                                # im Westen steigt eine Grasböschung statt der Mauer
            c, d = rand(i, -9. if i > 12 else -.05), rand(j, -9.)
            N.flaeche([(*l[i][0], SOHLE), (*c, SOHLE), (*d, SOHLE), (*l[j][0], SOHLE)], 'rasen')
            N.schraeg([(*c, SOHLE), (*l[i][1], zi + .3), (*l[j][1], zj + .3), (*d, SOHLE)], 'rasen')
            B.q([(*l[j][1], zj + .2), (*l[i][1], zi + .2), (*l[i][1], zi + oben), (*l[j][1], zj + oben)], 'bruch')
        else:
            N.flaeche([(*l[i][0], SOHLE), (*l[i][1], SOHLE), (*l[j][1], SOHLE), (*l[j][0], SOHLE)], 'rasen')
            ziegel = 3 <= i <= 7                                   # Rampe der Tower Bridge: im Norden rote Ziegel mit Blendbögen, im Süden Bruchstein
            B.q([(*l[j][1], SOHLE - .2), (*l[i][1], SOHLE - .2), (*l[i][1], zi + oben), (*l[j][1], zj + oben)], 'backstein' if ziegel else 'bruch')
            if ziegel and st == 0:
                P, w = B.lage(l[j][1], l[i][1]), math.dist(l[i][1], l[j][1])
                k = max(1, round(w / 4.6))
                for m in range(k):
                    u, h = (m + .5) * w / k, 1.45
                    B.q([P(u - h, SOHLE, .04), P(u + h, SOHLE, .04)] + [P(u + h * math.cos(math.pi * a / 6), SOHLE + 3.4 + h * math.sin(math.pi * a / 6), .04) for a in range(7)], 'dunkelziegel')
        a, b = rand(i, .5), rand(j, .5)
        B.q([(*l[j][1], zj + oben), (*l[i][1], zi + oben), (*a, zi + oben), (*b, zj + oben)], 'weiss')
        B.q([(*a, zi - .1), (*b, zj - .1), (*b, zj + oben), (*a, zi + oben)], 'bruch')
        B.q([(*a, zi + .12), (*rand(i, 4.5), zi + .04), (*rand(j, 4.5), zj + .04), (*b, zj + .12)], 'platte')
        if st == 0:                                                # Geländer aus Eisen auf der Mauer
            a, b = rand(i, .25), rand(j, .25)
            for z in (.35, .95):
                for s in (.02, -.02):
                    f = [(*a, zi + oben + z - .025), (*b, zj + oben + z - .025), (*b, zj + oben + z + .025), (*a, zi + oben + z + .025)]
                    B.q(f if s > 0 else f[::-1], 'eisen')
            k = max(1, round(math.dist(a, b) / 4.5))
            for m in range(k):
                x, y, z = (p + (q - p) * m / k for p, q in zip((*a, zi), (*b, zj)))
                N.quader(x - .03, y - .03, z + oben, x + .03, y + .03, z + oben + 1., 'eisen', ohne='u')
    for i, s in ((0, 1), (n - 1, -1)):                            # Stirnmauern an beiden Enden
        p, q, z = l[i][0], l[i][1], l[i][2]
        f = [(*p, SOHLE - .2), (*q, SOHLE - .2), (*q, z + .75), (*p, max(z, -2.) + .75)]
        B.q(f[::-1] if s > 0 else f, 'bruch')
        B.q(f if s > 0 else f[::-1], 'bruch')


def tower(lib, aus):
    lat, lon = 51.508156, -.076098
    M = Mal('tower-of-london', lib, aus, name='Tower of London', gross=3.4, atlas=(2048, 1024, 512))
    rag = dict(schmutz=.30, var=.16, streifen=.22, patina=.06, kante=0, dreck=(.16, .14, .11))
    stoffe_barock(M, dict(hell=.42, farbe=(1.10, 1., .82), schmutz=.45, var=.14, streifen=.35, patina=.1, kante=0, dreck=(.10, .09, .075)), dach=dict(hell=.24, farbe=(.97, 1., 1.03), schmutz=.35, var=.14, streifen=.45, patina=.05, kante=0))
    M.foto('bruch', 'castle_wall_slates', 3., einfarbig=True, hell=.35, farbe=(1.17, 1., .78), nk=1., **rag)
    M.foto('weiss', 'eu_quader', 3.6, einfarbig=True, hell=.48, farbe=(1.07, 1., .85), schmutz=.4, var=.16, streifen=.35, patina=.1, kante=0)
    M.foto('hell', 'castle_wall_slates', 3., einfarbig=True, hell=.41, farbe=(1.2, 1., .72), nk=.8, **rag)
    M.foto('rasen', 'grass_medium_01', 2.4, einfarbig=True, hell=.145, farbe=(1.04, 1.20, .64), schmutz=0, var=.12, streifen=0, patina=0, kante=0, dichte=.12, streu=True)
    M.foto('backstein', 'brick_wall_10', 2., einfarbig=True, hell=.16, farbe=(1.55, .86, .62), schmutz=.4, var=.12, streifen=.2, patina=0, kante=0)
    M.foto('dunkelziegel', 'brick_wall_10', 2., einfarbig=True, hell=.09, farbe=(1.25, .95, .78), schmutz=.4, var=.12, streifen=.2, patina=0, kante=0)
    M.foto('schiefer', 'roof_slates_02', 2., einfarbig=True, hell=.09, farbe=(1.04, 1., .96), schmutz=.4, var=.14, streifen=.2, patina=0, kante=0)
    M.farbton('fachwerk', (.62, .60, .54), rau=.9, schmutz=.3, var=.05, streifen=.2, kante=0, dichte=.5)
    M.farbton('balken', (.035, .028, .022), rau=.8, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.5)
    M.farbton('rahmen', (.55, .53, .48), rau=.7, schmutz=.2, var=.05, streifen=0, kante=0, dichte=.5)
    M.farbton('holz', (.20, .105, .05), rau=.75, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.6)
    M.farbton('platte', (.21, .20, .18), rau=.9, schmutz=.5, var=.15, streifen=0, kante=0, dichte=.3)
    M.farbton('dunkel', (.026, .028, .030), rau=.5, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.6)
    M.farbton('eisen', (.03, .03, .032), rau=.6, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.8)
    M.farbton('gold', (.76, .52, .13), rau=.35, schmutz=.15, var=.08, streifen=.05, kante=0, dichte=1.5)
    for st in (0, 1, 2):
        B = Barock(M, 'tower%d' % st, st, [])
        weisser_turm(B)
        ringmauer(B)
        graben(B)
        for k, r in TUERME.items():
            if st == 2 and k in AUSSEN:
                continue
            koerper(B, r if st == 0 or len(r) < 9 else r[::2], FUSS if k in AUSSEN else -5., HOCH[k] - 1., teil=2.3)
            if st == 0:                                            # Schlitze auf den längeren Seiten
                for a, b in zip(r, r[1:] + r[:1]):
                    l = math.dist(a, b)
                    if 2.4 < l < 9.6 and k != 'St. Thomass Tower':
                        scharte(B, B.lage(a, b), l / 2, HOCH[k] - 5.2)
        a, b = (-72.1, -81.), (-52., -88.7)                        # Verrätertor: flacher Bogen am Wasser, darüber Zwillingsfenster
        P, l = B.lage(a, b), math.dist(a, b)
        if st < 2:
            n = 10 if st == 0 else 5
            k = lambda q, h, i: (l / 2 - q * math.cos(math.pi * i / n), -4.6 + h * math.sin(math.pi * i / n))
            B.q([P(*k(4.6, 2.7, i), .06) for i in range(n, -1, -1)][::1], 'dunkel')
            for i in range(n):
                p, q, s, t = k(4.6, 2.7, i), k(4.6, 2.7, i + 1), k(5.3, 3.4, i + 1), k(5.3, 3.4, i)
                B.q([P(*t, .12), P(*p, .12), P(*q, .12), P(*s, .12)], 'weiss')
            for u in (2.4, 7.4, 13.6, 18.8):
                for d in (-.42, .42):
                    scharte(B, P, u + d, 1.6, .5, 2.1)
            B.bogenloch(B.lage((31.6, -108.5), (36.9, -108.9)), 2.65, -4.4, 1.7, 1.9, rahmen=.5)
        for r in INNEN:
            koerper(B, r, -5., 7.4 if max(p[1] for p in r) > -80 else 5.2, kante=st < 2, teil=2.8)
        for r in KASEMATTEN[:3] if st < 2 else ():
            for a, b in zip(r, r[1:] + r[:1]):
                B.q([(*a, -5.), (*b, -5.), (*b, 3.2), (*a, 3.2)], 'dunkelziegel')
            B.N.flaeche([(*p, 3.2) for p in r], 'schiefer')
        waterloo(B)
        for h in HAEUSER:
            haus(B, *h)
        stufe(M, st, B.N, (.08, .5, 1.6))
    w = weltpunkt(lat, lon, 0.)
    wr = lambda r: [w(*p) for p in r]
    # Graben: eigener Boden im Loch des Geländes; die Sperrfläche reicht bis über die Futtermauer, damit dort keine Bäume und Häuser stehen
    band = [p for p, _ in GRABEN] + [f[:2] for _, f in GRABEN[::-1]]
    r = lambda v: [(f[0] + (f[0] - p[0]) / math.dist(p, f[:2]) * v, f[1] + (f[1] - p[1]) / math.dist(p, f[:2]) * v) for p, f in GRABEN]
    sperre = [(-73., -80.), (-52., -91.), (31., -110.), (99., -112.)] + r(4.) + [(-137., -46.), (-122., -56.)]
    M.fertig(lat, lon, 0., wikidata='Q62378', name_lokal='Tower of London', sicht=5000, hoehe=7.1, grund=wr(sperre),
             eben=[{'ring': wr(RING), 'hoehe': 4.5, 'rand': -1., 'saum': 3.}, {'ring': wr(band), 'hoehe': .9, 'rand': 0., 'saum': 3.}], loch=wr([p for p, _ in GRABEN] + r(.4)[::-1]))


if __name__ == '__main__':
    a = argumente()
    tower(a[0], a[1])
