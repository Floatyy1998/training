# London: St Paul's Cathedral. Umriss und Höhen aus der Karte (Teile), Ordnungen und Türme nach Fotos (S/mark/europa/ref/paul).
# Achsen: x längs der Kirche (Westfront bei -84, Chor bei +70), y nach Norden, Nullpunkt unter der Kuppel, z = 0 Straße. Höhe über alles 111 m.
# Aufruf: blender -b --factory-startup -P mark_stpaul.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Barock, figurensatz, stoffe_barock, weltpunkt  # noqa: E402
from mark_dresden import achtring, boden, stufe, turmstufe  # noqa: E402

TIEF = -3.
Z1, Z2, Z3, Z4, Z5, Z6, Z7 = 2.4, 13.2, 15.8, 16.8, 25.4, 28.4, 30.9   # Sockel, Gebälk unten, oben, Fuß der oberen Ordnung, Gebälk unten, oben, Brüstung
SUED = [(-84., -27.2), (-54.2, -27.2), (-54.2, -18.8), (-25.2, -18.8), (-25.2, -25.), (-18.7, -25.), (-18.7, -37.), (18.4, -37.), (18.4, -25.), (24.6, -25.), (24.6, -18.8), (62.8, -18.8), (62.8, -8.)]
APSIS = [(62. + 8.1 * math.cos(math.radians(w)), 8.1 * math.sin(math.radians(w))) for w in (-54, -18, 18, 54)]


def umriss():
    return SUED + APSIS + [(x, -y) for x, y in SUED[::-1]] + [(-84., 12.6), (-77.5, 12.6), (-77.5, -12.6), (-84., -12.6)]


def wandfeld(B, a, b, front=False):
    """Wandstück mit zwei Ordnungen gekuppelter Pilaster, unten Rundbogenfenster, oben Fensterädikulen"""
    st, l = B.st, math.dist(a, b)
    P = B.lage(a, b)
    n = max(1, round(l / (9.9 if st < 2 else 19.)))
    w = l / n
    unten, oben = [], []
    if l > 5.5:
        for i in range(n):
            u = (i + .5) * w
            b_ = min(4.2, (w - 3.6) * .72)
            unten.append(dict(u=u, z=4.2, b=b_, h=min(7.4, b_ * 2.05), art='bogen', tief=.7))
            oben.append(dict(u=u, z=17.4, b=b_ * .96, h=min(7.2, b_ * 1.9), art='giebel', tief=.5))
    if st == 2:                                                    # die Fenster kommen aus dem Backen von Stufe 0
        return B.fwand(a, b, TIEF, Z6, [])
    B.fwand(a, b, TIEF, Z3, unten)
    B.fwand(a, b, Z3, Z6, oben)
    if st < 2:
        paare = [1.9] if l < 5.5 else [0.] if False else [i * w for i in range(n + 1)]
        for u0 in ([l / 2] if l < 5.5 else paare):
            for d in (-.95, .95) if 0 < u0 < l else ((1., 2.75) if u0 == 0 else (-2.75, -1.)):
                u = u0 + d
                if .6 < u < l - .6 and (l > 3.8 or d > 0):
                    B.pilaster(P, u, Z1, Z2, 1.25, .28) if st == 0 else B.tafel(P, 'pilaster', u - .62, u + .62, Z1, Z2, .10)
                    B.pilaster(P, u, Z4, Z5, 1.1, .26) if st == 0 else B.tafel(P, 'pilaster', u - .55, u + .55, Z4, Z5, .10)
    return P


def haus(B):
    st, N = B.st, B.N
    r = umriss()
    n = len(r)
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]
        if a[0] == b[0] == -77.5 or a == (-84., 12.6) or b == (-84., -12.6):
            continue                                               # Vorhalle: eigene Wände
        wandfeld(B, a, b)
    band = [(-84., -12.6)] + r[:len(r) - 3]                                          # Gesimse laufen an der Westfront über die Vorhalle durch
    if st < 2:
        B.gebaelk(band, Z2, Z3, .75, zahn=st == 0)
    B.gebaelk(band, Z5, Z6, 1.05, zahn=st == 0)
    if st < 2:
        B.profil(band, [(.45, TIEF), (.45, 1.9), (.30, 2.2), (0, 2.4)] if st == 0 else [(.45, TIEF), (.45, 1.9), (0, 2.4)], 'stein')
        B.profil(band, [(.0, Z4 - 1.), (.18, Z4 - .3), (0, Z4 - .1)], 'stein')
        m = [(-84., -12.6)] + [(x, y) for x, y in r[:len(r) - 4]] + [(-84., 12.6)]
        for a, b in zip(m, m[1:]):
            l = math.dist(a, b)
            k = max(1, round(l / 9.9))
            d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
            B.balustrade([a, b], Z6, Z7 - Z6, posten=[(a[0] + d[0] * l * j / k, a[1] + d[1] * l * j / k) for j in range(k)] if st == 0 else (), pb=1.5)
    # Dächer: flache Seitenschiffe hinter der Schauwand, Bleisättel über Schiff, Chor und Querhaus
    if st < 2:
        N.flaeche([(x, y, 26.6) for x, y in r], 'dach')
    else:
        for x0, y0, x1, y1 in ((-77.5, -17., 62., 17.), (-16., -36.5, 16., -17.), (-16., 17., 16., 36.5)):
            B.q([(x0, y0, 26.6), (x1, y0, 26.6), (x1, y1, 26.6), (x0, y1, 26.6)], 'dach')
    for x0, x1, y0, y1 in ((-62., -14., -8.6, 8.6), (14., 62., -8.6, 8.6)):
        for s in (-1, 1):
            f = [(x0, s * 8.6, 29.2), (x1, s * 8.6, 29.2), (x1, 0, 34.4), (x0, 0, 34.4)]
            N.flaeche(f if s < 0 else f[::-1], 'dach')
            f = [(x0, s * 8.6, 26.6), (x1, s * 8.6, 26.6), (x1, s * 8.6, 29.2), (x0, s * 8.6, 29.2)]
            N.flaeche(f if s < 0 else f[::-1], 'quader')
    N.flaeche([(62., -8.6, 26.6), (62., 8.6, 26.6), (62., 8.6, 29.2), (62., 0, 34.4), (62., -8.6, 29.2)], 'quader')
    for sy in (-1, 1):
        for s in (-1, 1):
            f = [(s * 8.6, sy * 14., 29.2), (s * 8.6, sy * 36.4, 29.2), (0, sy * 36.4, 34.4), (0, sy * 14., 34.4)]
            N.flaeche(f if s * sy > 0 else f[::-1], 'dach')
            f = [(s * 8.6, sy * 14., 26.6), (s * 8.6, sy * 36.4, 26.6), (s * 8.6, sy * 36.4, 29.2), (s * 8.6, sy * 14., 29.2)]
            N.flaeche(f if s * sy > 0 else f[::-1], 'quader')
    # Apsis: Halbkuppel aus Blei
    k = [(62., -8.), *APSIS, (62., 8.)]
    for a, b in zip(k, k[1:]):
        N.schraeg([(*a, 28.6), (*b, 28.6), (62., 0., 32.6)], 'dach', kantig=True)


def querhaus(B, s):
    """Stirn des Querhauses: Dreiecksgiebel mit Figuren, unten halbrunde Vorhalle"""
    st, N = B.st, B.N
    a, b = ((-9.2, -37.05), (9.2, -37.05)) if s < 0 else ((9.2, 37.05), (-9.2, 37.05))
    B.giebeldreieck(a, b, Z6, 5.2, .9, tief=1.6)
    if st < 2:
        P = B.lage(a, b)
        for u, z in ((.2, Z6 + .9), (9.2, Z6 + 6.), (18.2, Z6 + .9), (4.7, Z6 + 3.3), (13.7, Z6 + 3.3)):
            x, y, _ = P(u, 0, -.1)
            B.sockel_(x, y, z - 1.4, z + .2, 1.1)
            B.statue(x, y, z + .2, 3.6, 0 if s < 0 else 180)
    c = (0., s * 37.)
    m = (14, 8, 4)[st]
    kr = lambda r: [(c[0] + r * math.cos(w), c[1] + r * math.sin(w)) for w in ((math.pi if s < 0 else 0.) + math.pi * i / m for i in range(m + 1))]
    if st < 2:
        for i, r in enumerate((8.6, 7.9, 7.2) if st == 0 else (8.,)):
            ring = kr(r)
            z = .6 * (i + 1) if st == 0 else 1.6
            N.flaeche([(*p, z) for p in ring], 'stein')
            for p, q in zip(ring, ring[1:]):
                B.q([(*p, TIEF), (*q, TIEF), (*q, z), (*p, z)], 'stein')
        for i in range(6):
            w = (math.pi if s < 0 else 0.) + math.pi * (i + .5) / 6
            B.saeule(c[0] + 6.1 * math.cos(w), c[1] + 6.1 * math.sin(w), 1.8, 11.2, .58, n=9)
    ring = kr(6.6)
    if st == 2:
        for p, q in zip(ring, ring[1:]):
            B.q([(*p, TIEF), (*q, TIEF), (*q, 13.1), (*p, 13.1)], 'stein')
    else:
        N.flaeche([(*p, 11.2) for p in ring[::-1]], 'stein')
    if st < 2:
        B.gebaelk(ring, 11.2, 13.1, .5, zu=False, ranke=False, zahn=False)
    ring = kr(6.7)
    for p, q in zip(ring, ring[1:]):
        N.schraeg([(*p, 13.1), (*q, 13.1), (c[0], c[1], 15.6)], 'dach', kantig=True)


def westfront(B):
    st, N = B.st, B.N
    yp = (-14.3, -8.6, -2.9, 2.9, 8.6, 14.3)
    # Freitreppe
    for i in range(6 if st == 0 else 2 if st == 1 else 1):
        k = 6 if st == 0 else 2 if st == 1 else 1
        z, x = Z1 * (i + 1) / k, -91.5 + 4.2 * i / k
        y = 18.6 - .5 * i / k
        B.q([(x, y, z), (x, -y, z), (-84., -y, z), (-84., y, z)], 'stufen')
        B.q([(x, y, TIEF), (x, -y, TIEF), (x, -y, z), (x, y, z)], 'stufen')
        for s in (-1, 1):
            f = [(x, s * y, TIEF), (-84., s * y, TIEF), (-84., s * y, z), (x, s * y, z)]
            B.q(f if s < 0 else f[::-1], 'stufen')
    N.flaeche([(-86.6, 18., Z1), (-86.6, -18., Z1), (-77.5, -12.6, Z1), (-77.5, 12.6, Z1)], 'stufen')
    # zwei Hallen übereinander: dunkle Rückwand mit Türen, Decke
    a, b = (-77.5, 12.6), (-77.5, -12.6)
    P = B.lage(a, b)
    for z0, z1, xv, h in ((Z1, Z2, -86.6, 'unten'), (Z4 - 1., Z5, -85.4, 'oben')):
        B.fwand(a, b, z0 - .1, z1, [])
        for s in (-1, 1):
            f = [(-84., s * 12.6, z0 - .1), (-77.5, s * 12.6, z0 - .1), (-77.5, s * 12.6, z1), (-84., s * 12.6, z1)]
            B.q(f[::-1] if s < 0 else f, 'quader')
        ye = 17.6 if h == 'unten' else 11.6
        N.flaeche([(xv, -ye, z1), (xv, ye, z1), (-77.5, 12.6, z1), (-77.5, -12.6, z1)], 'stein')
        if st < 2:
            for u, br, hh in ((12.6, 4.6, 8.6), (4.2, 3., 6.4), (21., 3., 6.4)) if h == 'unten' else ((12.6, 3.4, 6.6), (5.2, 2.6, 5.4), (20., 2.6, 5.4)):
                B.tafel(P, 'tuer' if h == 'unten' else 'bogen', u - br / 2, u + br / 2, z0, z0 + hh, .06)
        for y in yp if h == 'unten' else yp[1:-1]:
            for d in (-1.05, 1.05) if st < 2 else (0.,):
                r = .74 if h == 'unten' else .64
                if st < 2:
                    B.saeule(xv + .75, y + d, z0 + (.05 if h == 'unten' else 1.), z1, r, n=10)
                    if st == 0:
                        B.sockel_(xv + .75, y + d, z0 - .05, z0 + (.35 if h == 'unten' else 1.05), r * 2.8)
                else:
                    N.dreh([(1.2, z0), (1.2, z1)], 'stein', n=3, mitte=(xv + .75, y + d), zu=False)
    # Gebälk der unteren Halle mit Altan, Gebälk und Giebel der oberen
    r1 = [(-84., 17.4), (-86.6, 17.4), (-86.6, -17.4), (-84., -17.4)]
    B.gebaelk(r1, Z2, Z3, .75, zu=False, zahn=st == 0)
    N.flaeche([(-86.6, 17.4, Z3 + .02), (-86.6, -17.4, Z3 + .02), (-77.5, -12.6, Z3 + .02), (-77.5, 12.6, Z3 + .02)], 'stein')
    r2 = [(-84., 11.4), (-85.4, 11.4), (-85.4, -11.4), (-84., -11.4)]
    B.gebaelk(r2, Z5, Z6, 1.05, zu=False, zahn=st == 0)
    B.giebeldreieck((-85.4, 11.4), (-85.4, -11.4), Z6, 7., 1., relief=None, tief=9.)
    N.flaeche([(-85.4, 11.4, Z6 - .05), (-85.4, -11.4, Z6 - .05), (-70., -11.4, Z6 - .05), (-70., 11.4, Z6 - .05)], 'dach')
    N.flaeche([(-76.4, -11.4, Z6), (-76.4, 11.4, Z6), (-76.4, 0., Z6 + 7.2)], 'quader')
    if st == 2:                                                    # Dachflächen hinter dem Giebel
        B.q([(-85.4, -11.4, Z6), (-76.4, -11.4, Z6), (-76.4, 0., Z6 + 7.2), (-85.4, 0., Z6 + 7.)], 'dach')
        B.q([(-76.4, 11.4, Z6), (-85.4, 11.4, Z6), (-85.4, 0., Z6 + 7.), (-76.4, 0., Z6 + 7.2)], 'dach')
    if st < 2:
        P = B.lage((-85.4, 11.4), (-85.4, -11.4))
        for u in (5.6, 9.4, 13.2, 17.) if st == 0 else ():         # Bekehrung des Paulus im Giebelfeld, grob als Relief
            B.tafel(P, 'kartusche', u - 1.9, u + 1.9, Z6 + .5, Z6 + (4.9 if 8. < u < 15. else 3.), .10)
        for y, z, h in ((0., Z6 + 7.6, 4.4), (11.2, Z6 + 1., 3.9), (-11.2, Z6 + 1., 3.9)):
            B.sockel_(-85.2, y, z - 1.5, z + .2, 1.4)
            B.statue(-85.2, y, z + .2, h, 270)


def westturm(B, s):
    """s = -1 Süd (Uhr), 1 Nord (leeres Rund)"""
    st, N = B.st, B.N
    c = (-77.4, s * 19.9)
    q4 = lambda h: [(c[0] - h, c[1] - h), (c[0] + h, c[1] - h), (c[0] + h, c[1] + h), (c[0] - h, c[1] + h)]
    r = q4(6.2)
    for i in range(4):
        a, b = r[i], r[(i + 1) % 4]
        P = B.fwand(a, b, 26.6, 40.2, [])
        if st < 2:
            for u in (.8, 11.6):
                B.pilaster(P, u, Z6 + 1.2, 39., 1.3, .22, art='lisene')
        n = (24, 12, 6)[st]
        k = lambda r_, v: [P(6.2 + r_ * math.cos(math.tau * j / n), 34.9 + r_ * math.sin(math.tau * j / n), v) for j in range(n)]
        if i == 3 or i == (0 if s < 0 else 2):                     # Westen und Außenseite
            if st < 2:
                B.q(k(3.0, .10), 'stein')
            B.q(k(2.55, .14), 'dunkel')
            if s < 0 and st < 2:
                for j in range(12):
                    w = math.tau * j / 12
                    f = [(1.75, -.10), (2.35, -.13), (2.35, .13), (1.75, .10)]
                    B.q([P(6.2 + math.cos(w) * x - math.sin(w) * y, 34.9 + math.sin(w) * x + math.cos(w) * y, .18) for x, y in f], 'gold')
                for w, l, br in ((62, 1.3, .13), (-28, 2.1, .09)):
                    w = math.radians(w)
                    B.q([P(6.2 + math.cos(w) * x - math.sin(w) * y, 34.9 + math.sin(w) * x + math.cos(w) * y, .21) for x, y in ((-.4, -br), (l, -br * .5), (l, br * .5), (-.4, br))], 'gold')
        elif st < 2:
            B.tafel(P, 'oval', 6.2 - 2.8, 6.2 + 2.8, 32.1, 37.7, .08)
    B.gebaelk(r, 38.8, 41., .8, ranke=False, zahn=st == 0)
    N.flaeche([(*p, 41.02) for p in r], 'stein')
    if st < 2:
        for x, y in q4(5.9):                                       # Vasen über Eck
            B.sockel_(x, y, 41., 42.2, 1.3)
            B.vase(x, y, 42.2, 2.4)
        for w in (0, 90, 180, 270) if st == 0 else ():
            x, y = c[0] + 7. * math.cos(math.radians(w + 45)), c[1] + 7. * math.sin(math.radians(w + 45))
            B.statue(c[0] + 5.2 * math.cos(math.radians(w + 45)) * 1.55, c[1] + 5.2 * math.sin(math.radians(w + 45)) * 1.55, 30.9, 3.2, w + 135)
    # offenes Säulengeschoss: runder Kern mit Durchblicken, vier über Eck vortretende Säulenpaare
    turmstufe(B, c, 41., 51.2, 3.5, 3.5, 1.7, True, .46, 1.1, .60, 4)
    if st == 2:
        N.dreh([(2.6, 41.), (2.6, 51.2)], 'dunkel', n=4, mitte=c, zu=False)
    r8 = achtring(c, 5.4, 5.4, .52)
    N.flaeche([(*p, 51.1) for p in r8[::-1]], 'stein')
    B.gebaelk(r8, 51., 53., .7, ranke=False, zahn=st == 0)
    N.flaeche([(*p, 53.02) for p in r8], 'stein')
    if st < 2:
        for x, y in achtring(c, 5.2, 5.2, .52):
            B.vase(x, y, 53., 2.2)
    # Aufsatz mit Voluten, geschweifte Haube, vergoldeter Zapfen
    r8 = achtring(c, 3.3, 3.3, .45)
    for i in range(8):
        a, b = r8[i], r8[(i + 1) % 8]
        P, l = B.lage(a, b), math.dist(a, b)
        B.fwand(a, b, 53., 57.4 if st < 2 else 58.3, [])
        if st < 2 and i % 2 == 0:
            B.tafel(P, 'oval', l / 2 - 1., l / 2 + 1., 54.2, 56.4, .06)
    if st < 2:
        B.gebaelk(r8, 57., 58.2, .5, ranke=False, zahn=False)
    p = [(3.4, 58.2), (3.0, 59.), (2.2, 59.8), (1.8, 60.8), (1.75, 61.6), (1.45, 62.4), (.8, 63.), (.55, 63.4), (.7, 63.7), (.35, 64.)]
    N.dreh(p if st == 0 else p[::3] if st == 1 else [(3.2, 58.2), (1.6, 61.), (.3, 64.)], 'dach', n=(12, 8, 5)[st], mitte=c, zu=False)
    N.dreh([(.2, 63.9), (.62, 64.4), (.80, 65.2), (.55, 66.1), (.0, 67.2)] if st < 2 else [(.7, 64.), (0, 67.2)], 'gold', n=(9, 6, 3)[st], mitte=c, zu=False)


def kuppel(B):
    st, N = B.st, B.N
    n = (32, 16, 8)[st]
    kr = lambda r, z, m=n, v=0.: [(r * math.cos(math.tau * (i + v) / m), r * math.sin(math.tau * (i + v) / m), z) for i in range(m)]
    flach = lambda r, m=n, v=0.: [p[:2] for p in kr(r, 0, m, v)]
    # glatter Unterbau mit kleinen Fenstern
    B.haut([kr(20.4, 26.6), kr(20.4, 40.2)], 'quader', 24)
    if st < 2:
        N.dreh([(20.4, 33.4), (20.75, 33.8), (20.4, 34.1)], 'stein', n=n, zu=False)
        ring = flach(20.4)
        for i in range(0, n, 2 if st == 0 else 1):
            a, b = ring[i], ring[(i + 1) % n]
            B.rechteck(B.lage(a, b), math.dist(a, b) / 2, 35.4, 1.3, 2.6, .06)
    N.dreh([(20.4, 39.8), (21.1, 40.4), (21.1, 41.), (16., 41.05)] if st < 2 else [(20.4, 39.8), (21.1, 41.), (16., 41.05)], 'stein', n=n, zu=False)
    # Säulenring: 32 Säulen, jedes vierte Zwischenfeld geschlossen
    B.haut([kr(16.6, 41.), kr(16.6, 52.3)], 'quader', 20)
    if st < 2:
        ring = flach(16.6, 32)
        for i in range(32):
            a, b = ring[i], ring[(i + 1) % 32]
            P, l = B.lage(a, b), math.dist(a, b)
            if i % 4 == 0:                                         # geschlossenes Feld mit Nische
                w0, w1 = math.tau * (i + .02) / 32, math.tau * (i + .98) / 32
                e = [(r * math.cos(w), r * math.sin(w)) for r, w in ((16.5, w0), (19.5, w0), (19.5, w1), (16.5, w1))]
                for p, r in ((e[0], e[1]), (e[1], e[2]), (e[2], e[3])):
                    B.q([(*p, 41.), (*r, 41.), (*r, 52.3), (*p, 52.3)], 'quader')
                Q, m = B.lage(e[1], e[2]), math.dist(e[1], e[2])
                B.tafel(Q, 'bogen', m / 2 - .95, m / 2 + .95, 43.2, 49.6, .05)
            else:
                B.fenster(P, l / 2, 42., 2.5, 8.6, 'giebel', v=.05, flach=True)
        for i in range(32):
            w = math.tau * i / 32
            B.saeule(19.35 * math.cos(w), 19.35 * math.sin(w), 41., 52., .60 if st == 0 else .66, n=7)
    else:
        for i in range(8):
            w0, w1 = math.tau * (i + .25) / 8, math.tau * (i + .75) / 8
            B.q([(19.4 * math.cos(w), 19.4 * math.sin(w), z) for w, z in ((w0, 41.), (w1, 41.), (w1, 52.), (w0, 52.))], 'stein')
    N.flaeche([(*p, 52.) for p in flach(20.2)[::-1]], 'stein')
    B.gebaelk(flach(20.1), 52., 54.4, .85, ranke=False, zahn=st == 0)
    N.flaeche([(*p, 54.42) for p in flach(20.3)], 'stein')
    B.balustrade(flach(20.3), 54.4, 1.6, True)                     # Stone Gallery
    # Attika mit Fenstern
    B.haut([kr(16.4, 54.4), kr(16.4, 64.8 if st < 2 else 66.)], 'quader', 20)
    if st < 2:
        ring = flach(16.4, 32, .5)
        for i in range(32):
            a, b = ring[i], ring[(i + 1) % 32]
            P, l = B.lage(a, b), math.dist(a, b)
            if st == 0 or i % 2 == 0:
                B.rechteck(P, l / 2, 57.6, 1.8, 3.4, .22)
            if st == 0:
                B.pilaster(P, 0., 56., 63.4, .9, .34, art='lisene')
    if st < 2:
        B.gebaelk(flach(16.5), 63.6, 66., .8, ranke=False, zahn=False)
    # Bleikuppel mit 32 Rippen
    pr = [(16.4, 66.), (16.2, 68.), (15.7, 70.4), (14.8, 73.), (13.4, 75.7), (11.6, 78.2), (9.3, 80.6), (6.7, 82.6), (4.1, 84.)]
    pr = pr if st == 0 else pr[::2] if st == 1 else [pr[0], pr[3], pr[6], pr[8]]
    B.haut([kr(r, z) for r, z in pr], 'dach', 32)
    if st < 2:
        for i in range(32 if st == 0 else 16):
            w = math.tau * i / (32 if st == 0 else 16)
            c, s = math.cos(w), math.sin(w)
            for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
                b0, b1 = .10 + r0 * .022, .10 + r1 * .022
                g = lambda r, z, t, h: ((r + h) * c - t * s, (r + h) * s + t * c, z + h * .5)
                B.q([g(r0, z0, -b0, .22), g(r0, z0, b0, .22), g(r1, z1, b1, .22), g(r1, z1, -b1, .22)], 'rippe')
                if st == 0:
                    B.q([g(r0, z0, -b0, 0), g(r0, z0, -b0, .22), g(r1, z1, -b1, .22), g(r1, z1, -b1, 0)], 'rippe')
                    B.q([g(r0, z0, b0, .22), g(r0, z0, b0, 0), g(r1, z1, b1, 0), g(r1, z1, b1, .22)], 'rippe')
    # Laterne: Golden Gallery, vier Säulenhallen, Tambour, Haube, Kugel und Kreuz
    m = (12, 8, 6)[st]
    N.dreh([(4.1, 83.9), (4.7, 84.4), (4.7, 85.2), (3.2, 85.25)] if st < 2 else [(4.1, 83.9), (4.7, 85.2)], 'stein', n=m, zu=False)
    B.balustrade(flach(4.55, 8, .5), 85.2, 1.2, True)
    turmstufe(B, (0., 0.), 85.2, 94.6, 2.05, 2.05, 1.25, True, .30, 1.1, .62, 4)
    if st == 2:
        N.dreh([(1.7, 85.), (1.7, 94.6)], 'dunkel', n=4, zu=False)
    r8 = achtring((0., 0.), 3.35, 3.35, .5)
    N.flaeche([(*p, 94.5) for p in r8[::-1]], 'stein')
    if st < 2:
        B.gebaelk(r8, 94.4, 96., .5, ranke=False, zahn=False)
    N.flaeche([(*p, 96.02) for p in r8], 'stein')
    if st < 2:
        for x, y in achtring((0., 0.), 3.1, 3.1, .5)[::1 if st == 0 else 2]:
            B.vase(x, y, 96., 1.9)
    N.dreh([(2., 96.), (2., 99.2), (2.35, 99.5), (2.35, 99.9)] if st < 2 else [(2., 96.), (2., 99.9)], 'stein', n=m, zu=False)
    N.dreh([(2.2, 99.9), (2.05, 100.8), (1.5, 101.8), (.8, 102.5), (.5, 103.2), (.42, 104.)] if st == 0 else [(2.2, 99.9), (1.4, 101.8), (.4, 104.)], 'dach', n=m, zu=False)
    N.dreh([(0, 103.9), (.62, 104.25), (.92, 104.9), (.62, 105.55), (0, 105.9)] if st < 2 else [(0, 103.8), (.95, 104.9), (0, 106.)], 'gold', n=(10, 6, 4)[st], zu=False)
    N.quader(-.12, -.12, 105.7, .12, .12, 111., 'gold', ohne='u')
    N.quader(-.11, -1.25, 108.9, .11, 1.25, 109.2, 'gold')


def stpaul(lib, aus):
    lat, lon, nord = 51.513785, -.098307, -5.2
    M = Mal('st-paul-s-cathedral', lib, aus, name="St Paul's Cathedral", gross=3.2, atlas=(2048, 1024, 512))
    portland = dict(hell=.56, farbe=(1.03, 1., .92), schmutz=.52, var=.14, streifen=.48, patina=.14, kante=0, dreck=(.10, .093, .082))
    stoffe_barock(M, portland, quader=('eu_glatt', 4.8), dach=dict(hell=.30, farbe=(.93, 1., 1.05), schmutz=.3, var=.12, streifen=.4, patina=.05, kante=0), figur=(.44, .42, .37))
    M.foto('rippe', 'eu_glatt', 4.8, einfarbig=True, hell=.36, farbe=(.94, 1., 1.04), schmutz=.3, var=.10, streifen=.3, kante=0)
    M.foto('stufen', 'eu_quader', 4.8, einfarbig=True, hell=.20, farbe=(1., 1., .97), schmutz=.4, var=.12, streifen=0, kante=0)
    M.farbton('dunkel', (.030, .030, .032), rau=.8, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.8)
    M.farbton('gold', (.76, .52, .13), rau=.35, schmutz=.15, var=.08, streifen=.05, kante=0, dichte=1.5)
    F = figurensatz(M, ('alter', 'prophet'), 235)
    for st in (0, 1, 2):
        B = Barock(M, 'paul%d' % st, st, F[st])
        haus(B)
        westfront(B)
        for s in (-1, 1):
            querhaus(B, s)
            westturm(B, s)
        kuppel(B)
        stufe(M, st, B.N, (.08, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    u = [(-93., -20.), (-85.5, -20.), (-85.5, -29.), (-53., -29.), (-53., -20.5), (-27., -20.5), (-27., -27.), (-20., -27.), (-20., -38.5), (-9.5, -38.5), (-6., -46.5), (6., -46.5), (9.5, -38.5), (20., -38.5), (20., -27.), (26., -27.), (26., -20.5), (64.5, -20.5), (64.5, -9.), (71.5, -4.5)]
    M.fertig(lat, lon, nord, wikidata='Q173882', name_lokal="St Paul's Cathedral", sicht=8000, **boden([w(*p) for p in u + [(x, -y) for x, y in u[::-1]]], 16.4, rand=4., saum=20.))


if __name__ == '__main__':
    a = argumente()
    stpaul(a[0], a[1])
