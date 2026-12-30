# Mont Ventoux: Gipfelstation. Weißer Betonturm des Senders mit rot-weißem Mast, Terrassenbau davor, Observatorium und Wetterdienst nach Osten, brauner Richtfunkturm im Nordosten.
# Grundrisse aus der Karte (w83909060 Turm, w83906300 Terrasse, w1563876173 Observatorium, w79340872 Richtfunkturm). Höhen aus einem Seitenfoto, geeicht an 78 m Gesamthöhe (Karte; Mastspitze amtlich 1975,49 m).
# Achsen: +x Osten, +y Norden, Nullpunkt Turmachse 44.17376, 5.27778; z = 0 Terrasse am Turmfuß. Die Strecke läuft bei y -28 vorbei und endet östlich davon oben auf dem Gipfel.
# Aufruf: blender -b --factory-startup -P mark_ventoux.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, weltpunkt  # noqa: E402
from mark_dresden import stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402

TIEF = -12.                                                       # das Gelände der Welt liegt am Westende gut 6 m tiefer
Z1, Z2, ZO = 16.7, 20.4, 47.8                                     # Knick unten, Knick oben, Dachkante
UNTEN, OBEN = (6.15, 6.05), (5.05, 5.0)                           # halbe Breiten


def halb(z, k):
    t = min(1., max(0., (z - Z1) / (Z2 - Z1)))
    return UNTEN[k] + (OBEN[k] - UNTEN[k]) * t


def oeffnung(B, P, u, z, b, h, rahmen='weiss', bank=True, gitter=False):
    """Fenster: dunkle Scheibe, davor Rahmen und Sohlbank (nah), sonst nur die Scheibe"""
    B.q([P(u - b / 2, z, .03), P(u + b / 2, z, .03), P(u + b / 2, z + h, .03), P(u - b / 2, z + h, .03)], 'glas')
    if B.st:
        return
    for u0, u1, z0, z1 in ((-b / 2 - .1, -b / 2, 0, h), (b / 2, b / 2 + .1, 0, h), (-b / 2 - .1, b / 2 + .1, h, h + .1), (-.03, .03, 0, h)):
        klotz(B, P, u + u0, u + u1, z + z0, z + z1, 0, .09, rahmen, 'hu' if z0 < h else 'h')
    if bank:
        klotz(B, P, u - b / 2 - .16, u + b / 2 + .16, z - .12, z, 0, .2, 'beton', 'h')
    if gitter:
        B.q([P(u - b / 2, z, .16), P(u + b / 2, z, .16), P(u + b / 2, z + h, .16), P(u - b / 2, z + h, .16)], 'gitter', [(0, 0), (b, 0), (b, 1), (0, 1)])


def gelaender(B, pfad, z, h=1.05):
    if B.st == 2:
        return
    for a, b in zip(pfad, pfad[1:]):
        l = math.dist(a, b)
        B.q([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], 'gelaender', [(0, 0), (l, 0), (l, 1), (0, 1)])


def turm(B):
    N, st = B.N, B.st
    for k, (nx, ny) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        tx, ty = -ny, nx
        i, j = (1, 0) if nx == 0 else (0, 1)                      # i: Achse der Flächentiefe, j: halbe Breite der Fläche
        P = lambda u, z, v: (nx * (halb(z, i) + v) + tx * u, ny * (halb(z, i) + v) + ty * u, z)
        for z0, z1 in ((TIEF, Z1), (Z1, Z2), (Z2, ZO)):
            w0, w1 = halb(z0, j), halb(z1, j)
            B.q([P(-w0, z0, 0), P(w0, z0, 0), P(w1, z1, 0), P(-w1, z1, 0)], 'weiss')
        w, wu = halb(ZO, j), halb(0, j)
        schmal = .0 if k % 2 == 0 else .35                        # die Ost- und Westseite ist etwas anders geteilt
        # Verkleidung des obersten Geschosses, glatte Tafeln
        n = 5 if st == 0 else 1
        for q in range(n):
            klotz(B, P, -w + 2 * w * q / n + .04, -w + 2 * w * (q + 1) / n - .04, 44.4, ZO - .1, 0, .14, 'tafel', 'h')
        klotz(B, P, -w - .1, w + .1, ZO - .1, ZO + .25, -.3, .28, 'beton', 'u' if st else '')
        def feld(u0, u1, z0, z1, schlitz=0.):
            if schlitz and st < 2:                                # Lüftungsschlitz über der Tafel: dunkel mit hellen Stegen
                B.q([P(u0, z1 - schlitz, .03), P(u1, z1 - schlitz, .03), P(u1, z1, .03), P(u0, z1, .03)], 'dunkel')
                for q in range(1, 4 if st == 0 else 0):
                    u = u0 + (u1 - u0) * q / 4
                    klotz(B, P, u - .06, u + .06, z1 - schlitz, z1, 0, .1, 'weiss', 'hou')
                z1 -= schlitz + .12
            if st == 0:                                           # Schattenfuge ringsum, darin die vortretende Tafel
                B.q([P(u0 - .09, z0 - .09, .02), P(u1 + .09, z0 - .09, .02), P(u1 + .09, z1 + .09, .02), P(u0 - .09, z1 + .09, .02)], 'fuge')
            if st < 2:
                klotz(B, P, u0, u1, z0, z1, 0, .16, 'tafel', 'h')
        f = lambda *a: oeffnung(B, P, *a, 'beton', False)
        g = 1.75 - schmal
        for z0, z1, s in ((37.8, 43.4, 1.), (28.8, 33.2, .7), (11.8, 16.1, .7)):   # Geschosse mit großer Mitteltafel
            b = halb(z0, j) - .55
            feld(-g, g, z0, z1)
            feld(-b, -g - .5, z0, z1, s)
            feld(g + .5, b, z0, z1, s)
        for u in (-3.05, 3.05) if st < 2 else ():
            B.q([P(u - 1.45, 35.4, .03), P(u + 1.45, 35.4, .03), P(u + 1.45, 36.3, .03), P(u - 1.45, 36.3, .03)], 'dunkel')
            for q in range(1, 5 if st == 0 else 0):
                klotz(B, P, u - 1.45 + 2.9 * q / 5 - .05, u - 1.45 + 2.9 * q / 5 + .05, 35.4, 36.3, 0, .1, 'weiss', 'hou')
            feld(u - 1.45, u + 1.45, 24.2, 27.6)
        if st < 2:
            f(0., 34.4, .7, 1.7)
            f(0., 24.9, .7, 1.7)
            for u in (-1.6, 0., 1.6):
                f(u, 21.0, .75, 1.9)
            for q in range(5):
                f(-4.4 + 2.2 * q, 7.9, .8, 1.7)
                f(-4.4 + 2.2 * q, 3.4, .8, 1.7)
        for z in (34.0, 28.2, 23.6, 11.1, 6.6) if st == 0 else ():  # Deckenbänder
            b = halb(z, j)
            klotz(B, P, -b, b, z - .16, z + .16, 0, .07, 'beton', 'h')
        for z, s in ((40.5, 1), (32., -1), (26.4, 1), (31., 1)) if st == 0 else ():  # Antennen an den Kanten
            u = s * (w + .1)
            klotz(B, P, u - .05, u + .05, z - 1.6, z + 1.6, .55, .65, 'stahl', '')
            for q in (-1.1, 1.1):
                klotz(B, P, u - .04, u + .04, z + q - .04, z + q + .04, -.1, .6, 'stahl', 'h')
    a, b = OBEN
    N.flaeche([(-a, -b, ZO + .2), (a, -b, ZO + .2), (a, b, ZO + .2), (-a, b, ZO + .2)], 'kies')
    gelaender(B, [(-a - .15, -b - .15), (a + .15, -b - .15), (a + .15, b + .15), (-a - .15, b + .15), (-a - .15, -b - .15)], ZO + .25, 1.15)
    # Antennentrommel auf Betonfüßen, darüber der Mast
    n = (28, 14, 8)[st]
    for x, y in ((1.7, 1.7), (-1.7, 1.7), (-1.7, -1.7), (1.7, -1.7)) if st < 2 else ((0, 0),):
        d = .45 if st < 2 else 1.6
        N.quader(x - d, y - d, ZO, x + d, y + d, 51.2, 'beton', ohne='uo')
    N.dreh([(0, 51.0), (2.75, 51.0), (3.1, 51.4)], 'stahl', n=n, zu=False)
    N.dreh([(3.1, 51.4), (3.1, 57.9)], 'rot', n=n, zu=False)
    N.dreh([(3.1, 57.9), (3.1, 61.8)], 'hell', n=n, zu=False)
    N.dreh([(3.18, 61.8), (3.18, 62.1), (.8, 62.5)], 'rot', n=n, zu=False)
    m = (14, 8, 5)[st]
    for r, z0, z1, mat in ((.92, 62.4, 66.1, 'rot'), (.86, 66.1, 71.9, 'hell'), (.80, 71.9, 77.4, 'rot')):
        N.dreh([(r, z0), (r, z1)], mat, n=m, zu=False)
        if st == 0:
            N.dreh([(r + .1, z1 - .12), (r + .1, z1), (r - .06, z1 + .05)], mat, n=m, zu=False)
    N.dreh([(.95, 77.4), (.95, 77.7), (0, 78.)], 'stahl', n=m, zu=False)


def haus(B, x0, y0, x1, y1, z0, z1, mat='putz', fen=None, traufe=.3, dach='kies'):
    """Kastenbau mit flachem Dach. fen: je Seite (s, e, n, w) Liste (u, z, b, h[, vergittert]) von links gesehen"""
    N, e = B.N, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i, s in enumerate('senw'):
        a, b = e[i], e[(i + 1) % 4]
        N.wand(a, b, z0, z1, mat)
        P, l = B.lage(a, b), math.dist(a, b)
        for u, z, br, h, *g in (fen or {}).get(s, ()) if B.st < 2 else ():
            oeffnung(B, P, u, z, br, h, 'hellrahmen', True, bool(g and g[0]))
        if B.st < 2:
            klotz(B, P, -traufe, l + traufe, z1 - .28, z1 + .06, 0, traufe, 'beton', 'h')
    N.flaeche([(*p, z1 + .06) for p in e], dach)


def reihe(l, n, z, b=1., h=1.6, g=False, rand=1.6):
    return [(rand + (l - 2 * rand) * i / (n - 1), z, b, h, g) for i in range(n)]


def bauten(B):
    N, st = B.N, B.st
    # Terrassenbau um den Turm, darüber ein zurückgesetztes Geschoss
    haus(B, -9.9, -14.6, 29., 5.2, TIEF, 4.4, 'putz', {'s': reihe(38.9, 9, 1.4, 1.1, 1.7), 'e': reihe(19.8, 4, 1.2), 'n': reihe(38.9, 8, 1.4, 1., 1.4), 'w': reihe(19.8, 4, 1.2)})
    haus(B, 7.5, -13., 28., 4.2, 4.4, 7.7, 'putz', {'s': reihe(20.5, 8, 5.3, 1.3, 1.5), 'e': reihe(17.2, 5, 5.3, 1.3, 1.5), 'w': reihe(17.2, 4, 5.3)})
    haus(B, 6.6, 1.5, 9.6, 4.6, 4.4, 11.4, 'putz', {'e': [(1.5, 8.6, .8, 1.2)]})
    gelaender(B, [(-9.7, 5.), (-9.7, -14.4), (7.4, -14.4)], 4.46)
    # Vorderhaus an der Straße, zwei Geschosse mit vergitterten Fenstern
    ff = [(2.4, -.2, 1., 1.9, True), (6.2, -.2, 1.1, 2., True), (10., -.2, 1.1, 2., True), (13.6, -.2, 1.1, 2., True), (17.2, -.2, 1., 1.9, True), (4.2, -4.1, 1., 1.8, True), (8.2, -4.1, 1.1, 1.8, True), (15.6, -4.1, 1., 1.8, True)]
    haus(B, -9.9, -22.8, 9.7, -14.6, TIEF, 3.2, 'putz', {'s': ff, 'e': reihe(8.2, 3, 0., 1., 1.8), 'w': reihe(8.2, 3, 0., 1., 1.8)}, .45, 'blech')
    P = B.lage((-9.9, -22.8), (9.7, -22.8))
    if st < 2:
        klotz(B, P, 11.2, 12.6, -6., -1.9, 0, .06, 'hellrahmen', 'h')  # Tür
        for u, z in ((-8.5, 3.2), (5.5, 3.2)):
            N.quader(u - .55, -18., z - .1, u + .55, -16.9, z + 1.5, 'putz', ohne='u')
            N.quader(u - .7, -18.15, z + 1.5, u + .7, -16.75, z + 1.68, 'beton')
    # Werkstatt und Garagen im Westen, tiefer am Hang
    haus(B, -20.2, -22.4, -9.9, -15.8, TIEF, .2, 'putz', {'s': [(2.6, -3.4, 1.4, 1.4), (6., -3.4, 1.4, 1.4)], 'w': [(3.2, -3.2, 1.2, 1.4)]})
    haus(B, -31., -22.4, -20.2, -15.7, TIEF, -1.6, 'putz', {'s': [(2.4, -5.6, 2.6, 2.6), (6.8, -5.6, 2.6, 2.6)], 'w': [(3.2, -4.6, 1.4, 1.3)]})
    # Verbindung und Observatorium: langer zweigeschossiger Steinbau, weiß verputzt
    haus(B, 29., -18.4, 33.8, -6.2, TIEF, 5.6, 'putz', {'s': [(2.4, 2.6, 1.1, 1.7), (2.4, -.6, 1.2, 2.2)]})
    zwei = reihe(30.2, 9, 5.2, 1.05, 1.8) + reihe(30.2, 9, 1.4, 1.05, 2.)
    haus(B, 33.8, -16.5, 64., -6.4, TIEF, 8.3, 'putz', {'s': zwei, 'n': reihe(30.2, 9, 5.2, 1.05, 1.8), 'w': [(3., 5.8, 1., 1.6), (7., 5.8, 1., 1.6)], 'e': [(3., 5.2, 1., 1.8), (7., 5.2, 1., 1.8)]}, .4, 'blech')
    P = B.lage((33.8, -16.5), (64., -16.5))
    if st < 2:
        klotz(B, P, 0, 30.2, 4.3, 4.55, 0, .12, 'beton', 'h')     # Gurtgesims
        for x in (39., 49., 59.):
            N.quader(x - .5, -12.2, 8.2, x + .5, -11.2, 10., 'putz', ohne='u')
            N.quader(x - .65, -12.35, 10., x + .65, -11.05, 10.2, 'beton')
    # Wetterdienst mit Terrasse, rundes Ende am Gipfel
    haus(B, 64., -16.1, 75.6, -6.5, TIEF, 6.8, 'putz', {'s': reihe(11.6, 4, 4.4, 1.2, 1.5) + reihe(11.6, 4, 1.4, 1.1, 1.6), 'e': reihe(9.6, 3, 4.4)})
    haus(B, 75.6, -10., 87.3, -2.8, TIEF, 5.6, 'putz', {'s': reihe(11.7, 3, 3., 1.4, 1.5), 'e': reihe(7.2, 2, 3., 1.3, 1.5)})
    gelaender(B, [(75.8, -9.8), (87.1, -9.8), (87.1, -3.)], 5.66)
    haus(B, 48.2, -6.4, 50.7, 16., TIEF, 3.4, 'bruch')
    # rot-weiße Stangen und kleine Masten auf den Dächern
    for x, y, z, h in ((14., -6., 7.7, 5.5), (20., -8., 7.7, 7.), (25.5, -4., 7.7, 6.), (45., -9., 8.3, 5.), (62.5, -9., 8.3, 6.5), (70.7, 1., 3., 13.)) if st < 2 else ():
        n = 5
        for q in range(n):
            N.dreh([(.09, z + h * q / n), (.09, z + h * (q + 1) / n)], 'hell' if q % 2 else 'rot', n=6 if st == 0 else 3, mitte=(x, y), zu=False)
    # Parabolspiegel auf der Terrasse
    for x, y, r in ((-6.5, -10.5, 1.1), (3.5, -11.5, .8), (24., 2.6, 1.2)) if st == 0 else ():
        N.quader(x - .1, y - .1, 4.3, x + .1, y + .1, 6.2, 'stahl', ohne='u')
        for vorn in (1, -1):
            k = [(x + r * math.cos(w * math.pi / 5) * vorn, y - .35, 6.2 + r + r * math.sin(w * math.pi / 5)) for w in range(10)]
            N.flaeche(k, 'hell')
        N.flaeche([(x - r * .3, y - .3, 6.1), (x + r * .3, y - .3, 6.1), (x + r * .3, y - .3, 6.3 + r), (x - r * .3, y - .3, 6.3 + r)][::-1], 'stahl')


def richtfunk(B):
    """Brauner Turm aus Holzschindeln mit verglaster Kanzel, 27 m hoch, 130 m nordöstlich"""
    N, st = B.N, B.st
    x, y, G = 95.8, 93.2, 1.4
    N.quader(x - 4.4, y - 4., TIEF, x + 4.4, y + 4., G + 14.2, 'schindel', ohne='uo')
    N.quader(x - 5.3, y - 4.8, G + 14.2, x + 5.3, y + 4.8, G + 17.6, 'schindel', ohne='o')
    N.quader(x - 4.8, y - 4.3, G + 17.6, x + 4.8, y + 4.3, G + 22.2, 'dunkelglas', ohne='uo')
    N.quader(x - 5.5, y - 5., G + 22.2, x + 5.5, y + 5., G + 22.8, 'schindel')
    haus(B, x - 8.6, y - 4.5, x + 5.4, y + 7.6, TIEF, G + 3.4, 'schindel', {'s': [(1.8, G + .8, 1., 1.2)], 'w': [(4., G + .8, 1., 1.2)]}, .3, 'blech')
    if st == 2:
        return
    for i, (nx, ny) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        d, w = (4.3, 4.8) if nx == 0 else (4.8, 4.3)
        P = lambda u, z, v: (x + nx * (d + v) - ny * u, y + ny * (d + v) + nx * u, z)
        for q in range(6):
            u = -w + 2 * w * q / 5
            klotz(B, P, u - .12, u + .12, G + 17.6, G + 22.2, 0, .14, 'schindel', 'hou')
        klotz(B, P, -w, w, G + 19.7, G + 19.9, 0, .1, 'schindel', 'h')
        klotz(B, P, -w - .8, w + .8, G + 17.4, G + 17.75, .3, .65, 'beton', 'h')
        d, w = (4., 4.4) if nx == 0 else (4.4, 4.)
        oeffnung(B, P, 1.6, G + 9.5, .8, 1.2, 'hellrahmen', False)
    gelaender(B, [(x - 5.4, y - 4.9), (x + 5.4, y - 4.9), (x + 5.4, y + 4.9), (x - 5.4, y + 4.9), (x - 5.4, y - 4.9)], G + 22.8, 1.1)
    N.dreh([(.12, G + 22.8), (.06, G + 31.)], 'stahl', n=5, mitte=(x, y), zu=False)
    for u, v, r, h in ((-4., -3., .9, 2.4), (-2., -3.5, .6, 2.), (2.6, -3.5, .7, 2.2), (4.4, 1., .8, 2.6)):
        N.dreh([(0, G + 22.8 + h - .5), (r, G + 22.8 + h), (0, G + 22.8 + h + .3)], 'hell', n=9 if st == 0 else 5, mitte=(x + u, y + v), zu=False)
        N.dreh([(.06, G + 22.8), (.06, G + 22.8 + h)], 'stahl', n=4, mitte=(x + u, y + v), zu=False)


def gasthaus(B):
    """Gasthaus an der Straße westlich unter dem Turm: Bruchstein, flaches Satteldach mit dunkler Kante, weiße Giebel, zwei Kamine. Der Bausatz der Welt machte daraus ein Hochhaus"""
    N, e = B.N, [(-69.6, -67.8), (-39.2, -75.9), (-36.2, -66.), (-66.6, -57.9)]
    d, f, v = 1.6, 3.7, .5
    mitte = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    west, ost = mitte(e[0], e[3]), mitte(e[1], e[2])
    for i in range(4):
        a, b = e[i], e[(i + 1) % 4]
        P, l = B.lage(a, b), math.dist(a, b)
        N.wand(a, b, TIEF, d, 'bruch')
        for k in range(8 if l > 20 else 2) if B.st < 2 else ():
            u = l * (k + .5) / (8 if l > 20 else 2)
            oeffnung(B, P, u, -1.3, 1., 1.6, 'hellrahmen', True)
            if i == 0 and k in (1, 4, 6):
                oeffnung(B, P, u, -4.6, 2.2, 2.3, 'hellrahmen', False)
        if l < 20:                                               # Giebel
            g = ost if i == 1 else west
            N.flaeche([(*a, d), (*b, d), (*g, f)], 'weiss')
    ex, ey = 30.4 / 31.46 * v, -8.1 / 31.46 * v                  # Überstand längs
    W, O = (west[0] - ex, west[1] - ey, f + .12), (ost[0] + ex, ost[1] + ey, f + .12)
    qx, qy = 3. / 10.34 * v, 9.9 / 10.34 * v                     # und quer
    s0, s1 = (e[0][0] - ex - qx, e[0][1] - ey - qy, d - .1), (e[1][0] + ex - qx, e[1][1] + ey - qy, d - .1)
    n1, n0 = (e[2][0] + ex + qx, e[2][1] + ey + qy, d - .1), (e[3][0] - ex + qx, e[3][1] - ey + qy, d - .1)
    N.schraeg([s0, s1, O, W], 'blech')
    N.schraeg([n1, n0, W, O], 'blech')
    if B.st == 2:
        return
    t = lambda p: (p[0], p[1], p[2] - .22)
    for p, q in ((s0, s1), (s1, O), (O, n1), (n1, n0), (n0, W), (W, s0)):
        N.flaeche([t(p), t(q), q, p], 'dunkel')
        N.flaeche([p, q, t(q), t(p)], 'dunkel')
    for x, y in ((west[0] + 3.4, west[1] - 2.6), (west[0] + 14., west[1] - 3.2)):
        N.quader(x - .55, y - .55, d, x + .55, y + .55, f + 1.1, 'putz', ohne='u')


def terrassen(B):
    """Stützmauern aus Bruchstein um den Turmfuß; das Gelände der Welt ist hier glatter als der Berg"""
    N = B.N
    ring = [(-9.9, -15.6), (-9.9, 5.3), (13.5, 9.8), (-2.9, 9.4), (-14.5, 7.1), (-17.6, -6.2), (-17.6, -15.6)]
    N.flaeche([(*p, .0) for p in ((-17.6, -15.6), (-9.9, -15.6), (-9.9, 5.2), (28.8, 5.2), (28.8, 9.6), (-2.9, 9.4), (-14.5, 7.1), (-17.6, -6.2))], 'kies')
    k = [(28.8, 5.2), (28.8, 9.6), (-2.9, 9.4), (-14.5, 7.1), (-17.6, -6.2), (-17.6, -15.6)]
    for a, b in zip(k, k[1:]):
        N.wand(a, b, TIEF, .5, 'bruch')
        l = math.dist(a, b)
        nx, ny = -(b[1] - a[1]) / l * .45, (b[0] - a[0]) / l * .45  # nach innen
        i, j = (a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny)
        N.flaeche([(*a, .5), (*b, .5), (*j, .5), (*i, .5)], 'bruch')
        N.flaeche([(*j, 0.), (*i, 0.), (*i, .5), (*j, .5)], 'bruch')
    gelaender(B, k, .5, 1.)


def gipfel(lib, aus):
    lat, lon, nord = 44.17376, 5.27778, 0.
    M = Mal('mont-ventoux', lib, aus, name='Mont Ventoux, Gipfelstation', gross=2.4, atlas=(2048, 1024, 512))
    weiss = dict(einfarbig=True, schmutz=.32, var=.07, streifen=.45, patina=.05, kante=0, dreck=(.30, .28, .25))
    M.foto('weiss', 'PaintedPlaster017', 3., hell=.60, farbe=(1.01, 1., .97), **weiss)
    M.foto('tafel', 'PaintedPlaster017', 3., hell=.74, farbe=(1., 1., .985), **{**weiss, 'schmutz': .2})
    M.foto('putz', 'plastered_wall', 3., hell=.62, farbe=(1.05, 1., .90), **weiss)
    M.foto('beton', 'concrete_wall_003', 3., hell=.44, farbe=(1.03, 1., .95), **weiss)
    M.foto('kies', 'concrete_wall_003', 3., hell=.34, farbe=(1.04, 1., .93), **weiss)
    M.foto('bruch', 'plaster_stone_wall_02', 2.6, einfarbig=True, hell=.42, farbe=(1.07, 1., .86), schmutz=.35, var=.14, streifen=.2, kante=0)
    M.foto('schindel', 'weathered_planks', 1.6, einfarbig=True, hell=.055, farbe=(1.35, .98, .78), schmutz=.3, var=.16, streifen=.3, kante=0)
    M.foto('blech', 'eu_schar', 2.4, einfarbig=True, hell=.46, farbe=(.98, 1., 1.02), schmutz=.3, var=.1, streifen=.3, kante=0)
    F = lambda n, f, rau=.6, **k: M.farbton(n, f, rau=rau, **{**dict(schmutz=.2, var=.07, streifen=.2, kante=0, dichte=.7), **k})
    F('rot', (.40, .028, .026), .5); F('hell', (.74, .74, .72), .5); F('stahl', (.30, .31, .32), .5); F('fuge', (.27, .26, .245), .9); F('dunkel', (.045, .046, .048), .8)
    F('glas', (.040, .050, .060), .15, schmutz=.1); F('dunkelglas', (.16, .13, .075), .2, schmutz=.1); F('hellrahmen', (.66, .65, .61), .6)
    M.foto('gelaender', 'eu_glatt', 4.8, einfarbig=True, gitter=(3, .9, .05, .055), dichte=.4, hell=.5, farbe=(1., 1., 1.), schmutz=.2, var=.05, streifen=0, patina=0, kante=0)
    M.foto('gitter', 'eu_glatt', 4.8, einfarbig=True, gitter=(3, .13, .025, .03), dichte=.4, hell=.6, farbe=(1., 1., .97), schmutz=.2, var=.05, streifen=0, patina=0, kante=0)
    for st in (0, 1, 2):
        B = Gotik(M, 'ventoux%d' % st, st)
        turm(B)
        bauten(B)
        richtfunk(B)
        gasthaus(B)
        terrassen(B)
        stufe(M, st, B.N, (.08, .4, 1.2))
    w = weltpunkt(lat, lon, nord)
    ring = [(-31.5, -23.4), (10., -23.4), (10.2, -19.4), (64., -17.4), (88., -11.), (88., -2.), (75., 3.5), (52., 17.5), (47., 17.), (46., 0.), (29.5, 10.2), (-3., 10.), (-15.2, 7.5), (-18.3, -6.), (-18.3, -15.), (-31.5, -15.)]
    funk = [(86.4, 88.), (101.8, 88.), (101.8, 101.4), (86.4, 101.4)]
    gast = [(-71.5, -68.9), (-38.2, -77.8), (-34.4, -65.), (-45.5, -59.), (-66., -54.5)]
    M.fertig(lat, lon, nord, wikidata='Q30739164', name_lokal='Mont Ventoux', sicht=9000, hoehe=1875., front=180., deckt=['emetteur-du-mont-ventoux'], grund=[w(*p) for p in ring], weg=[[w(*p) for p in funk], [w(*p) for p in gast]])


if __name__ == '__main__':
    a = argumente()
    gipfel(a[0], a[1])
