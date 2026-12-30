# Salzburger Dom und (unten) Festung Hohensalzburg. Dom: helle Doppelturmfassade, Vierungskuppel, drei runde Konchen aus dunklerem Nagelfluh. Grundriss aus der Karte, Höhen nach S/mark/europa/ref/salzburg (a, b, c Westseite, d Luftbild von Osten).
# Achsen: -y Westfassade (Domplatz), +y Chor, x nach Süden, Nullpunkt 47.797866, 13.046606; z = 0 Domplatz (424,3 m). Die Strecke läuft dicht vor der Fassade vorbei: vor y -51,5 steht nichts.
# Aufruf: blender -b --factory-startup -P mark_salzburg.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Barock, figurensatz, stoffe_barock, weltpunkt  # noqa: E402
from mark_dresden import boden, stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402
from mark_florenz2 import Werk, aussen, sincos, zinnen  # noqa: E402

F, G1, G2, G3 = -2., 20.8, 36.2, 49.2                          # Fuß, Oberkanten der drei Hauptgesimse
TX, TY, TW = 18.8, -43.4, 6.9                                  # Turmmitte, halbe Breite
KY, KR = 17.7, 34.4                                            # Querachse der Konchen, größter Abstand
KONCHE = [(24.4, 5.3), (28.6, 6.8), (31.5, 9.3), (33.6, 12.7), (34.5, 16.2), (34.5, 19.4), (33.5, 23.), (31.3, 26.3), (28.6, 28.7), (24.4, 30.4)]
APSIS = [(11.4, 42.6), (11.4, 45.2), (9.8, 47.8), (7., 50.2), (3.6, 51.7), (0., 52.3), (-3.6, 51.7), (-7., 50.2), (-9.8, 47.8), (-11.4, 45.2), (-11.4, 42.6)]


def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def fensterfeld(B, P, u, z, b, h, giebel=None, tief=.35, dunkel='glas', v=0.):
    """Schlichtes Rechteckfenster: dunkle Scheibe, flacher Rahmen, auf Wunsch Dreiecks- ('spitz') oder Bogengiebel ('rund')"""
    w, r, st = b / 2, .30, B.st
    B.q([P(u - w, z, v + .04), P(u + w, z, v + .04), P(u + w, z + h, v + .04), P(u - w, z + h, v + .04)], dunkel)
    if st == 2:
        return
    if st == 0:
        klotz(B, P, u - w - r, u - w, z - r, z + h + r, v, v + .22, 'stein', 'hou')
        klotz(B, P, u + w, u + w + r, z - r, z + h + r, v, v + .22, 'stein', 'hou')
        klotz(B, P, u - w, u + w, z + h, z + h + r, v, v + .22, 'stein', 'hos')
        klotz(B, P, u - w - r - .15, u + w + r + .15, z - r - .2, z - r + .12, v, v + .38, 'stein', 'h')
        for i in range(1, max(2, round(b / .8))):                  # Sprossen
            x = u - w + b * i / max(2, round(b / .8))
            B.q([P(x - .035, z, v + .07), P(x + .035, z, v + .07), P(x + .035, z + h, v + .07), P(x - .035, z + h, v + .07)], 'stab')
    if giebel:
        zg, wg = z + h + r + .35, w + r + .35
        klotz(B, P, u - wg, u + wg, zg, zg + .3, v, v + .5, 'stein', 'h')
        if giebel == 'spitz':
            B.q([P(u - wg, zg + .3, v + .28), P(u + wg, zg + .3, v + .28), P(u, zg + 1.25, v + .28)], 'stein')
            for s in (-1, 1) if st == 0 else ():
                q = [(u + s * wg, zg + .3), (u, zg + 1.25), (u, zg + 1.6), (u + s * (wg + .12), zg + .55)]
                for t, k in ((v + .5, s), ):
                    B.q([P(x, y, t) for x, y in q][::-k], 'stein')
                o = [P(u + s * (wg + .12), zg + .55, v), P(u + s * (wg + .12), zg + .55, v + .5), P(u, zg + 1.6, v + .5), P(u, zg + 1.6, v)]
                B.q(o[::-s] if s > 0 else o, 'stein')
        elif st == 0:
            B.rundgiebel(P, u, wg - .1, zg + .3, .7, v + .5, feld=v + .28)


def lisenen(B, P, us, z0, z1, b, v=.28):
    """Flache Pilaster mit Fuß und Kopfplatte, wie an den Untergeschossen"""
    if B.st == 2:
        return
    for u in us:
        klotz(B, P, u - b / 2, u + b / 2, z0, z1, 0, v, 'quader', 'hou' if B.st == 0 else 'hous')
        if B.st == 0:
            klotz(B, P, u - b / 2 - .1, u + b / 2 + .1, z0, z0 + .9, 0, v + .12, 'stein', 'hu')
            klotz(B, P, u - b / 2 - .12, u + b / 2 + .12, z1 - .7, z1 - .25, 0, v + .16, 'stein', 'h')


def kapitelle(B, P, us, z0, z1, b, v=.30):
    """Pilaster mit Volutenkapitell"""
    if B.st == 2:
        return
    for u in us:
        klotz(B, P, u - b / 2, u + b / 2, z0, z1, 0, v, 'quader', 'hou' if B.st == 0 else 'hous')
        if B.st == 0:
            klotz(B, P, u - b / 2 - .1, u + b / 2 + .1, z0, z0 + .7, 0, v + .12, 'stein', 'hu')
            klotz(B, P, u - b / 2 - .2, u + b / 2 + .2, z1 - .35, z1, 0, v + .3, 'stein', 'h')
            klotz(B, P, u - b / 2 - .05, u + b / 2 + .05, z1 - 1.15, z1 - .35, 0, v + .16, 'stein', 'ho')


def uhr(B, P, u, z, r=2.):
    n = (16, 8, 6)[B.st]
    k = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    B.q([P(u + c * r, z + s * r, .16) for c, s in k], 'uhr')
    if B.st == 2:
        return
    for r0, r1, v, mat in ((r, r * 1.16, .26, 'stein'), (r * .66, r * .74, .2, 'gold'), (r * .28, r * .34, .2, 'gold')) if B.st == 0 else ((r, r * 1.16, .2, 'stein'),):
        for (a, b), (c, d) in zip(k, k[1:] + k[:1]):
            B.q([P(u + a * r0, z + b * r0, v), P(u + a * r1, z + b * r1, v), P(u + c * r1, z + d * r1, v), P(u + c * r0, z + d * r0, v)], mat)
    if B.st == 0:
        for i in range(12):                                       # Stundenstriche und Zeiger, keine Ziffern
            c, s = math.cos(math.pi * i / 6), math.sin(math.pi * i / 6)
            q = [(.78, -.05), (.96, -.05), (.96, .05), (.78, .05)]
            B.q([P(u + (a * c - b * s) * r, z + (a * s + b * c) * r, .22) for a, b in q], 'dunkel')
        for g, l in ((2.2, .62), (.5, .9)):
            c, s = math.cos(g), math.sin(g)
            B.q([P(u + (a * c - b * s) * r, z + (a * s + b * c) * r, .25) for a, b in ((-.15, -.035), (l, -.02), (l, .02), (-.15, .035))], 'gold')


def turm(B, s):
    N, st, cx = B.N, B.st, s * TX
    ring = rechteck(cx - 7.2, -49.8, cx + 7.2, -36.6)
    for i in range(4):
        a, b = ring[i], ring[(i + 1) % 4]
        l, m = math.dist(a, b), math.dist(a, b) / 2
        vorn = i == 0
        P = B.fwand(a, b, F, 19., [])
        lisenen(B, P, (1.0, 3.0, l - 3.0, l - 1.0) if vorn or st == 0 else (1.0, l - 1.0), 0., 18.9, 1.55)
        if i != 2:
            fensterfeld(B, P, m, 6.3, 1.7, 2.1)
            fensterfeld(B, P, m, 12.4, 2., 3.3)
        P = B.fwand(a, b, G1, 34.2, [])
        kapitelle(B, P, (1.0, 2.9, l - 2.9, l - 1.0) if vorn or st == 0 else (1.0, l - 1.0), G1 + .2, 33.4, 1.4)
        if i != 2:
            fensterfeld(B, P, m, 22.4, 2.1, 4., 'spitz')
        uhr(B, P, m, 31., 1.95)
    B.gebaelk(ring, 18.8, G1, 1.0, ranke=False, zahn=False)
    B.gebaelk(ring, 33.4, G2, 1.05, ranke=False, zahn=False)
    N.flaeche([(x, y, G1) for x, y in ring], 'blech')
    N.flaeche([(x, y, G2) for x, y in ring], 'blech')
    # drittes Geschoss: Schallfenster zwischen Pilastern
    c = (cx, -43.2)
    r3 = rechteck(c[0] - 6.4, c[1] - 6.2, c[0] + 6.4, c[1] + 6.2)
    for i in range(4):
        a, b = r3[i], r3[(i + 1) % 4]
        l, m = math.dist(a, b), math.dist(a, b) / 2
        P = B.lage(a, b)
        N.wand(a, b, G2, 47., 'quader', [dict(u=m, z=39.2, b=2.1, h=3.2, bogen='rund', fuell='dunkel', tief=.9, fein=5)] if st == 0 else ())
        if st:
            B.q([P(m - 1., 39.2, .05), P(m + 1., 39.2, .05), P(m + 1., 42.8, .05), P(m, 43.5, .05), P(m - 1., 42.8, .05)], 'dunkel')
        kapitelle(B, P, (.95, 2.6, l - 2.6, l - .95) if st == 0 else (1., l - 1.), G2 + .6, 46.4, 1.25)
        if st < 2:
            klotz(B, P, m - 1.95, m - 1.1, 38.6, 44.1, 0, .25, 'stein', 'hou')
            klotz(B, P, m + 1.1, m + 1.95, 38.6, 44.1, 0, .25, 'stein', 'hou')
            klotz(B, P, m - 2.2, m + 2.2, 44.1, 44.5, 0, .6, 'stein', 'h')
            B.q([P(m - 2.2, 44.5, .4), P(m + 2.2, 44.5, .4), P(m, 45.6, .4)], 'stein')
            if st == 0:
                for t in (-1, 1):
                    q = [P(m + t * 2.3, 44.5, .6), P(m, 45.6, .6), P(m, 45.95, .6), P(m + t * 2.3, 44.85, .6)]
                    B.q(q[::-t], 'stein')
                    q = [P(m + t * 2.3, 44.85, .6), P(m, 45.95, .6), P(m, 45.95, 0), P(m + t * 2.3, 44.85, 0)]
                    B.q(q[::-t], 'stein')
                klotz(B, P, m - 1.95, m + 1.95, 38.1, 38.6, 0, .4, 'stein', 'h')
    B.gebaelk(r3, 46.4, G3, 1., ranke=False, zahn=False)
    N.flaeche([(x, y, G3) for x, y in r3], 'blech')
    B.balustrade(rechteck(c[0] - 6.6, c[1] - 6.4, c[0] + 6.6, c[1] + 6.4), G3, 1.35, True, posten=[(c[0] + i * 6.6, c[1] + j * 6.4) for i in (-1, 1) for j in (-1, 1)] if st == 0 else (), pb=.7)
    # Achteck mit ovalen Fenstern
    acht = lambda r, z=None: [(c[0] + r * math.cos(math.radians(22.5 + 45 * k)), c[1] + r * math.sin(math.radians(22.5 + 45 * k))) + (() if z is None else (z,)) for k in range(8)]
    o = acht(5.15)
    for i in range(8):
        a, b = o[i], o[(i + 1) % 8]
        P, m = B.lage(a, b), math.dist(a, b) / 2
        B.q([P(0, G3, 0), P(2 * m, G3, 0), P(2 * m, 57.2, 0), P(0, 57.2, 0)], 'quader')
        n = (10, 6, 4)[st]
        k = [(m + 1.15 * math.cos(2 * math.pi * j / n), 54.6 + .8 * math.sin(2 * math.pi * j / n)) for j in range(n)]
        B.q([P(x, y, .05) for x, y in k], 'dunkel')
        if st == 0:
            for (x0, y0), (x1, y1) in zip(k, k[1:] + k[:1]):
                f = lambda x, y: (m + (x - m) * 1.22, 54.6 + (y - 54.6) * 1.3)
                B.q([P(x0, y0, .16), P(*f(x0, y0), .16), P(*f(x1, y1), .16), P(x1, y1, .16)], 'stein')
            klotz(B, P, .75, 2 * m - .75, 50.9, 52.9, 0, .1, 'stein', 'hu')
    B.gebaelk(o, 56.6, 57.7, .55, ranke=False, zahn=False, knapp=True)
    # Haube: steile achtseitige Kupferkuppel, offene Laterne, Knauf und Kreuz
    prof = [(5.55, 57.7), (5.35, 58.6), (5.2, 60.2), (4.75, 62.), (3.95, 63.6), (2.9, 64.8), (2.2, 65.3)]
    B.haut([acht(r, z) for r, z in (prof if st == 0 else prof[::2] if st == 1 else [prof[0], prof[3], prof[-1]])], 'kupfer', 8, kantig=False)
    if st == 0:
        for k in range(8):                                       # kleine Gauben auf halber Höhe
            g = math.radians(45 * k)
            d, q = (math.cos(g), math.sin(g)), (-math.sin(g), math.cos(g))
            f = lambda u, t, z: (c[0] + d[0] * t + q[0] * u, c[1] + d[1] * t + q[1] * u, z)
            B.q([f(-.4, 5.0, 61.3), f(.4, 5.0, 61.3), f(.4, 5.0, 62.2), f(-.4, 5.0, 62.2)], 'dunkel')
            B.q([f(-.5, 5.1, 62.2), f(.5, 5.1, 62.2), f(.5, 3.7, 62.5), f(-.5, 3.7, 62.5)], 'kupfer')
    N.flaeche(acht(2.3, 65.35), 'kupfer')
    if st < 2:
        N.flaeche([(x, y, z) for x, y, z in acht(1.95, 65.9)], 'kupferd')
        for k in range(8):
            a, b = acht(1.95)[k], acht(1.95)[(k + 1) % 8]
            P, m = B.lage(a, b), math.dist(a, b) / 2
            if st == 0:
                N.wand(a, b, 65.3, 70.3, 'kupferd', [dict(u=m, z=66.4, b=.8, h=2.3, bogen='rund', fuell=None, tief=.25, fein=3)])
            else:
                B.q([P(0, 65.3, 0), P(2 * m, 65.3, 0), P(2 * m, 70.3, 0), P(0, 70.3, 0)], 'kupferd')
                B.q([P(m - .4, 66.4, .04), P(m + .4, 66.4, .04), P(m + .4, 69., .04), P(m - .4, 69., .04)], 'dunkel')
        B.haut([acht(r, z) for r, z in ((2.5, 70.2), (2.55, 70.5), (1.5, 71.5), (.75, 73.), (.28, 74.9))], 'kupfer', 8)
        N.dreh([(0, 74.6), (.55, 75.), (.68, 75.5), (.5, 76.), (0, 76.3)], 'gold', n=8 if st == 0 else 5, mitte=c, zu=False)
        N.quader(c[0] - .09, c[1] - .09, 76., c[0] + .09, c[1] + .09, 79., 'gold', ohne='u')
        N.quader(c[0] - .85, c[1] - .08, 77.6, c[0] + .85, c[1] + .08, 77.8, 'gold')
    else:
        B.haut([acht(r, z) for r, z in ((2., 65.3), (2., 70.4), (.2, 75.5))], 'kupferd', 8)


def mitte(B):
    """Mittelteil der Westfassade: drei Portalbögen mit Vorhalle, Balustrade mit Evangelisten, Obergeschoss, Volutengiebel"""
    N, st = B.N, B.st
    a, b, y = (-11.6, -49.), (11.6, -49.), -49.
    P, X = B.lage(a, b), 11.6
    JOCH = (-5.3, 0., 5.3)
    if st < 2:                                                   # auch die mittlere Stufe: Stufe 0 der Grafik sieht nur sie, und der Weg führt dicht vorbei
        N.wand(a, b, F, 19., 'quader', [dict(u=X + x, z=.3, b=3.2, h=5.5, bogen='rund', fuell=None, tief=1.4, fein=6) for x in JOCH])
        y1 = -43.8                                               # Vorhalle
        N.flaeche([(-9.5, y1, .3), (-9.5, y + 1.4, .3), (9.5, y + 1.4, .3), (9.5, y1, .3)], 'boden')
        Q = B.lage((-9.5, y1), (9.5, y1))
        B.q([Q(0, .3, 0), Q(19., .3, 0), Q(19., 9., 0), Q(0, 9., 0)], 'halle')
        B.q([(-9.5, y1, 9.), (9.5, y1, 9.), (9.5, y + 1.4, 9.), (-9.5, y + 1.4, 9.)], 'halle')
        for s in (-1, 1):
            q = [(s * 9.5, y + 1.4, .3), (s * 9.5, y1, .3), (s * 9.5, y1, 9.), (s * 9.5, y + 1.4, 9.)]
            B.q(q if s > 0 else q[::-1], 'halle')
        for x in JOCH:
            B.q([Q(9.5 + x - 1.35, .3, .06), Q(9.5 + x + 1.35, .3, .06), Q(9.5 + x + 1.35, 5.4, .06), Q(9.5 + x - 1.35, 5.4, .06)], 'tor')
            for t in (-.68, .68):
                klotz(B, Q, 9.5 + x + t - .5, 9.5 + x + t + .5, .8, 2.5, .06, .14, 'tor', 'h')
                klotz(B, Q, 9.5 + x + t - .5, 9.5 + x + t + .5, 2.9, 5., .06, .14, 'tor', 'h')
            for t in (-1, 1):
                klotz(B, P, X + x + t * 1.9 - .3, X + x + t * 1.9 + .3, .3, 5.9, 0, .16, 'stein', 'hu')
                klotz(B, P, X + x + t * 1.9 - .4, X + x + t * 1.9 + .4, 5.5, 5.9, 0, .28, 'stein', 'h')
            n = 6
            bo = lambda r: [(X + x - r * math.cos(math.pi * i / n), 5.8 + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
            for p0, p1, q0, q1 in zip(bo(2.2), bo(2.2)[1:], bo(1.6), bo(1.6)[1:]):
                B.q([P(*p0, .16), P(*q0, .16), P(*q1, .16), P(*p1, .16)], 'stein')
                B.q([P(*p0, .16), P(*p1, .16), P(*p1, 0), P(*p0, 0)], 'stein')
            B.tafel(P, 'gehaenge' if x else 'kartusche', X + x - 1.6, X + x + 1.6, 8.3, 10.3 if x else 10.6, .1)
        klotz(B, P, 0, 2 * X, F, .3, 0, .5, 'stein', 'h')
        for x in (-8., -2.65, 2.65, 8.):                         # vier Standbilder neben den Bögen: Rupert, Virgil, Petrus, Paulus
            xx, yy, _ = P(X + x, 0, 1.35)
            B.sockel_(xx, yy, F, 2.1, 1.35)
            B.sockel_(xx, yy, 2.1, 2.35, 1.6)
            B.statue(xx, yy, 2.35, 3.4)
    else:
        B.fwand(a, b, F, 19., [])
        for x in JOCH:
            w = [(-1.6, .3), (1.6, .3), (1.6, 5.8)] + ([(1.13, 6.95), (0., 7.4), (-1.13, 6.95)] if st == 1 else [(0, 7.4)]) + [(-1.6, 5.8)]
            B.q([P(X + x + p, z, .05) for p, z in w], 'halle')
        if st == 1:
            for x in (-8., -2.65, 2.65, 8.):
                xx, yy, _ = P(X + x, 0, 1.35)
                B.sockel_(xx, yy, F, 2.35, 1.35)
                B.statue(xx, yy, 2.35, 3.4)
    lisenen(B, P, [X + x for x in (-8., -2.65, 2.65, 8.)] + ([.6, 2 * X - .6] if st < 2 else []), 0., 18.9, 1.45)
    for x in JOCH:
        fensterfeld(B, P, X + x, 12.4, 1.9, 3.2)
    B.gebaelk([(-11.6, y), (11.6, y)], 18.8, G1, 1., zu=False, ranke=False, zahn=False)
    yo = -47.4                                                   # Obergeschoss etwas zurück
    N.flaeche([(-11.6, y - .9, G1), (11.6, y - .9, G1), (11.6, yo, G1), (-11.6, yo, G1)], 'stein')
    a, b = (-11.6, yo), (11.6, yo)
    P = B.fwand(a, b, G1, 34.2, [])
    B.balustrade([(-11.6, y - .3), (11.6, y - .3)], G1, 1.25, posten=[(x, y - .3) for x in (-8., -2.65, 2.65, 8.)], pb=.95)
    for x in (-8., -2.65, 2.65, 8.):
        B.statue(x, y - .3, G1 + 1.33, 3.)
    kapitelle(B, P, [X + x for x in (-10.6, -8., -2.65, 2.65, 8., 10.6)] if st < 2 else [X + x for x in (-8., -2.65, 2.65, 8.)], G1 + .2, 33.4, 1.3)
    for x in JOCH:
        fensterfeld(B, P, X + x, 22.4, 1.9, 4.2, 'spitz' if x else 'rund')
        if st < 2:
            if x:
                fensterfeld(B, P, X + x, 29.4, 1.7, 1.2, 'rund', dunkel='stein')
                if st == 0:
                    B.tafel(P, 'gehaenge', X + x - .8, X + x + .8, 29.5, 30.6, .12)
            else:
                B.tafel(P, 'kartusche', X - 1.9, X + 1.9, 28.9, 32.6, .3)
                if st == 0:
                    klotz(B, P, X - .75, X + .75, 31.7, 32.4, .3, .55, 'gold', 'h')
    B.gebaelk([(-11.6, yo), (11.6, yo)], 33.4, G2, 1.05, zu=False, ranke=False, zahn=False)
    # Volutengiebel: hohes Mittelfeld mit zwei Wappen zwischen Pilastern, geschwungene Flanken, Dreiecksgiebel, drei Standbilder
    yg, t, W, z1 = yo - .1, 1.6, 5.1, 43.2
    N.flaeche([(-11.6, yo - 1., G2), (11.6, yo - 1., G2), (11.6, yg + t, G2), (-11.6, yg + t, G2)], 'blech')
    klotz(B, B.lage((-11.6, yg), (11.6, yg)), 0, 23.2, G2, 37.5, -t, .1, 'stein')
    n = (7, 4, 3)[st]
    kurve = [(8.7 - (8.7 - W) * math.sin(math.pi / 2 * i / n), 37.5 + 4.4 * (1 - math.cos(math.pi / 2 * i / n))) for i in range(n + 1)]
    for s in (-1, 1):
        for (x0, z0), (x1, z2) in zip(kurve, kurve[1:]):
            for yy, k in ((yg, s), (yg + t, -s)):
                q = [(s * x1, yy, 37.5), (s * x0, yy, 37.5), (s * x0, yy, z0), (s * x1, yy, z2)]
                if abs(z0 - 37.5) < 1e-6:
                    q = [q[0], q[1], q[3]]
                B.q(q if k > 0 else q[::-1], 'quader')
            q = [(s * x0, yg - .25, z0), (s * x0, yg + t, z0), (s * x1, yg + t, z2), (s * x1, yg - .25, z2)]
            B.q(q if s > 0 else q[::-1], 'stein')
            if st == 0:
                q = [(s * x1, yg - .25, z2 - .45), (s * x0, yg - .25, max(37.5, z0 - .45)), (s * x0, yg - .25, z0), (s * x1, yg - .25, z2)]
                B.q(q if s > 0 else q[::-1], 'stein')
    r = rechteck(-W, yg, W, yg + t)
    for i in range(4):
        B.q([(*r[i], 37.5), (*r[(i + 1) % 4], 37.5), (*r[(i + 1) % 4], z1), (*r[i], z1)], 'quader')
    P = B.lage((-W, yg), (W, yg))
    kapitelle(B, P, (.75, 2 * W - .75), 37.7, 42.5, 1.1, .25)
    if st < 2:
        for x in (-1.5, 1.5):
            B.tafel(P, 'kartusche', W + x - 1.4, W + x + 1.4, 38.5, 42., .15)
    B.gebaelk(r, 42.4, 43.6, .7, ranke=False, zahn=False, knapp=True)
    B.giebeldreieck((-W - .4, yg), (W + .4, yg), 43.6, 1.9, .6, relief='muschel', tief=t)
    N.flaeche([(W + .4, yg + t, 43.5), (-W - .4, yg + t, 43.5), (0, yg + t, 45.4)], 'quader')
    B.sockel_(0, yg + .6, 44.6, 46.7, 1.3)
    B.statue(0, yg + .6, 46.7, 4.)
    for x in (-9.7, 9.7):
        B.sockel_(x, yg + .5, 37.4, 38.6, 1.4)
        B.statue(x, yg + .5, 38.6, 3.6)
    if st == 0:
        for x in (-W, W):
            B.vase(x, yg + .5, 44.2, 1.7)


def dachflaeche(B, pts, mat='blech'):
    B.N.schraeg(pts, mat)


def langhaus(B):
    """Seitenschiffe mit Emporen, Obergaden, Satteldach, niedrige Eckbauten am Chor"""
    st = B.st
    for s in (-1, 1):
        a, b = (s * 23., -36.6), (s * 23., 5.4)
        if s < 0:
            a, b = b, a
        P = B.fwand(a, b, F, 19.6, [], 'nagel')
        l = 42.
        for i in range(4):
            u = l * (i + .5) / 4
            fensterfeld(B, P, u, 12., 2.2, 3.6)
            if st < 2:
                fensterfeld(B, P, u, 5., 2.2, 1.6)
        B.gebaelk([a, b], 19.2, G1, .7, zu=False, ranke=False, zahn=False, knapp=True)
        q = [(s * 23.6, -36.6, G1), (s * 23.6, 5.4, G1), (s * 11.8, 5.4, 26.), (s * 11.8, -36.6, 26.)]
        dachflaeche(B, q if s > 0 else q[::-1])
        a, b = (s * 11.8, -46.), (s * 11.8, 5.4)
        if s < 0:
            a, b = b, a
        P = B.fwand(a, b, 24., 32., [], 'nagel')
        for i in range(4):
            fensterfeld(B, P, (l * (i + .5) / 4) if s < 0 else 9.4 + l * (i + .5) / 4, 27.4, 2.6, 2.6)
        B.gebaelk([a, b], 31.4, 32.6, .6, zu=False, ranke=False, zahn=False, knapp=True)
        q = [(s * 12.4, -46.2, 32.6), (s * 12.4, 7., 32.6), (0, 7., 39.), (0, -46.2, 39.)]
        dachflaeche(B, q if s > 0 else q[::-1])
        # Eckbauten zwischen Querarm und Chor
        e = [(s * 24.7, 30.2), (s * 24.7, 42.6), (s * 11.4, 42.6)]
        if s < 0:
            e = e[::-1]
        for a, b in zip(e, e[1:]):
            P = B.fwand(a, b, F, 19.6, [], 'nagel')
            for z, h in ((4.8, 2.), (12., 3.6)):
                fensterfeld(B, P, math.dist(a, b) / 2, z, 2.4, h)
        B.gebaelk(e, 19.2, G1, .7, zu=False, ranke=False, zahn=False, knapp=True)
        q = [(s * 25.3, 30.2, G1), (s * 25.3, 43.2, G1), (s * 11.4, 43.2, 27.), (s * 11.4, 30.2, 27.)]
        dachflaeche(B, q if s > 0 else q[::-1])
        q = [(s * 25.3, 43.2, G1), (s * 11.4, 43.2, G1), (s * 11.4, 43.2, 27.)]
        B.q(q if s > 0 else q[::-1], 'nagel')
    B.q([(12.4, -46.2, 32.6), (0, -46.2, 39.), (-12.4, -46.2, 32.6)][::-1], 'nagel')


def konche(B, bogen, ansatz, spitze):
    """Runder Arm: zwei Geschosse, unten Rundfenster und Rechteckfenster, oben Fenster und Ovale unter dem Traufgesims, halbes Kegeldach. ansatz: gerade Stücke der Traufe bis zum Kern, spitze: Firstpunkt"""
    st, z1 = B.st, 31.
    ring = ansatz[0] + bogen + ansatz[1]
    if st == 2:
        ring = ansatz[0] + bogen[::3] + ([bogen[-1]] if (len(bogen) - 1) % 3 else []) + ansatz[1]
    n = len(ring)
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        l = math.dist(a, b)
        P = B.fwand(a, b, F, z1 - .6, [], 'nagel')
        m = l / 2
        if l < 2.6:
            continue
        k = i - len(ansatz[0])
        if len(bogen) > 4 and (k % 2 == 0 or l > 6) and st < 2:
            w = min(1.15, l * .28)
            fensterfeld(B, P, m, 12., 2 * w, 3.6)
            fensterfeld(B, P, m, 22.4, 2 * w, 3.2)
        if st < 2 and l < 6:
            e = (10, 6)[st]
            q = [(m + .85 * math.cos(2 * math.pi * j / e), 27.9 + .6 * math.sin(2 * math.pi * j / e)) for j in range(e)]
            if k % 2:
                B.q([P(x, y, .05) for x, y in q], 'glas')
                if st == 0:
                    for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]):
                        f = lambda x, y: (m + (x - m) * 1.35, 27.9 + (y - 27.9) * 1.42)
                        B.q([P(x0, y0, .14), P(*f(x0, y0), .14), P(*f(x1, y1), .14), P(x1, y1, .14)], 'stein')
            elif st == 0:
                B.tafel(P, 'kartusche', m - .9, m + .9, 26.9, 28.9, .1)
    B.gebaelk(ring, 19.6, G1, .55, zu=False, ranke=False, zahn=False, knapp=True, mat='nagel')
    B.gebaelk(ring, 30., z1 + .3, .75, zu=False, ranke=False, zahn=False, knapp=True, mat='nagel')
    # Traufe außen, Kegel zur Spitze
    r = [(x + (x - spitze[0]) * .03, y + (y - spitze[1]) * .03, z1 + .3) for x, y in ring]
    lang = [0.]
    for p, q in zip(r, r[1:]):
        lang.append(lang[-1] + math.dist(p, q))
    for p, q, u0, u1 in zip(r, r[1:], lang, lang[1:]):
        m = (p[0] + (q[0] - p[0]) / 2, p[1] + (q[1] - p[1]) / 2)
        h = math.dist((*m, z1), spitze)
        B.q([p, q, spitze], 'kupfer', [(u0 / 2.6, 0), (u1 / 2.6, 0), ((u0 + u1) / 5.2, h / 2.6)])


def kuppel(B):
    st, N, c = B.st, B.N, (0., KY)
    q = rechteck(-11.8, KY - 11.8, 11.8, KY + 11.8)
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        B.q([(*a, 30.), (*b, 30.), (*b, 37.6), (*a, 37.6)], 'nagel')
    N.flaeche([(*p, 37.6) for p in q], 'blech')
    acht = lambda r, z=None: [(c[0] + r / math.cos(math.pi / 8) * math.cos(math.radians(22.5 + 45 * k)), c[1] + r / math.cos(math.pi / 8) * math.sin(math.radians(22.5 + 45 * k))) + (() if z is None else (z,)) for k in range(8)]
    o = acht(11.2)
    for i in range(8):
        a, b = o[i], o[(i + 1) % 8]
        l = math.dist(a, b)
        P = B.fwand(a, b, 37.4, 48.6, [], 'nagel')
        kapitelle(B, P, (.9, l - .9), 38.4, 48., 1.2, .25)
        fensterfeld(B, P, l / 2, 40.6, 2.5, 4.4, 'spitz')
    B.gebaelk(o, 47.8, 49.8, .8, ranke=False, zahn=False)
    n = (32, 16, 8)[st]
    rund = lambda r, z, f: [(c[0] + r * math.cos(2 * math.pi * k / n + math.pi / n) * (1 + f * .05 * math.cos(8 * (2 * math.pi * k / n + math.pi / n))), c[1] + r * math.sin(2 * math.pi * k / n + math.pi / n) * (1 + f * .05 * math.cos(8 * (2 * math.pi * k / n + math.pi / n))), z) for k in range(n)]
    N.flaeche(acht(11.9, 49.85), 'kupfer')
    prof = [(11.7, 49.85), (11.55, 51.4), (11.2, 53.6), (10.5, 56.), (9.3, 58.6), (7.7, 60.9), (5.7, 62.7), (3.6, 63.8)]
    B.haut([rund(r, z, 0) for r, z in (prof if st == 0 else prof[::2] + [prof[-1]] if st == 1 else [prof[0], prof[3], prof[5], prof[-1]])], 'kupfer', 28)
    if st == 0:
        for k in range(16):                                      # Rippen und kleine Gauben
            g = 2 * math.pi * (k + .5) / 16
            d, t = (math.cos(g), math.sin(g)), (-math.sin(g), math.cos(g))
            for (r0, z0), (r1, z2) in zip(prof, prof[1:]):
                f = lambda u, r, z: (c[0] + d[0] * r + t[0] * u, c[1] + d[1] * r + t[1] * u, z)
                B.q([f(-.14, r0 + .16, z0), f(.14, r0 + .16, z0), f(.14, r1 + .16, z2), f(-.14, r1 + .16, z2)], 'kupfer')
        for k in range(8):
            g = 2 * math.pi * k / 8
            d, t = (math.cos(g), math.sin(g)), (-math.sin(g), math.cos(g))
            f = lambda u, r, z: (c[0] + d[0] * r + t[0] * u, c[1] + d[1] * r + t[1] * u, z)
            B.q([f(-.5, 10.9, 55.9), f(.5, 10.9, 55.9), f(.5, 10.9, 57.1), f(-.5, 10.9, 57.1)], 'dunkel')
            B.q([f(-.65, 11., 57.1), f(.65, 11., 57.1), f(.65, 9.4, 57.6), f(-.65, 9.4, 57.6)], 'kupfer')
            for s in (-1, 1):
                q = [f(s * .5, 10.9, 55.9), f(s * .5, 9.9, 57.1), f(s * .5, 10.9, 57.1)]
                B.q(q[::-s], 'kupfer')
    # Laterne: heller Achteckbau mit Fenstern, geschweifter Kupferhelm
    a3 = lambda r, z=None: [(c[0] + r * math.cos(math.radians(22.5 + 45 * k)), c[1] + r * math.sin(math.radians(22.5 + 45 * k))) + (() if z is None else (z,)) for k in range(8)]
    o = a3(3.1)
    N.flaeche(a3(3.9, 64.), 'kupfer')
    for i in range(8):
        a, b = o[i], o[(i + 1) % 8]
        P, m = B.lage(a, b), math.dist(a, b) / 2
        B.q([P(0, 63.6, 0), P(2 * m, 63.6, 0), P(2 * m, 69.6, 0), P(0, 69.6, 0)], 'quader')
        if st < 2:
            B.q([P(m - .55, 64.7, .05), P(m + .55, 64.7, .05), P(m + .55, 67.9, .05), P(m - .55, 67.9, .05)], 'dunkel')
            if st == 0:
                klotz(B, P, m - .8, m + .8, 67.9, 68.15, 0, .25, 'stein', 'h')
                klotz(B, P, -.2, .2, 63.6, 69.2, 0, .22, 'stein', 'hou')
    B.balustrade(a3(3.95), 64., 1.05, True)
    B.gebaelk(o, 69., 70., .5, ranke=False, zahn=False, knapp=True)
    B.haut([a3(r, z) for r, z in ((3.6, 70.), (2.5, 70.9), (1.4, 72.4), (.75, 74.), (.3, 75.6))][::1 if st < 2 else 4], 'kupfer', 8)
    if st < 2:
        N.dreh([(0, 75.4), (.6, 75.8), (.72, 76.3), (.55, 76.8), (0, 77.1)], 'gold', n=8 if st == 0 else 5, mitte=c, zu=False)
        N.quader(c[0] - .09, c[1] - .09, 76.8, c[0] + .09, c[1] + .09, 79.3, 'gold', ohne='u')
        N.quader(c[0] - .8, c[1] - .08, 78.1, c[0] + .8, c[1] + .08, 78.3, 'gold')


def bau(B):
    for s in (-1, 1):
        turm(B, s)
    mitte(B)
    langhaus(B)
    konche(B, KONCHE, ([(11.8, 5.4)], [(11.8, 30.2)]), (9., KY, 38.6))
    konche(B, [(-x, y) for x, y in KONCHE[::-1]], ([(-11.8, 30.2)], [(-11.8, 5.4)]), (-9., KY, 38.6))
    konche(B, APSIS, ([(11.4, 30.2)], [(-11.4, 30.2)]), (0., 27., 38.6))
    kuppel(B)


def salzburger_dom(lib, aus):
    lat, lon, nord = 47.797866, 13.046606, 94.7
    M = Mal('salzburg-cathedral', lib, aus, name='Salzburger Dom', gross=2.6, atlas=(2048, 1024, 512))
    stein = dict(hell=.74, farbe=(1.05, 1., .95), schmutz=.28, var=.10, streifen=.30, patina=.03, kante=0, dreck=(.16, .14, .12))
    stoffe_barock(M, stein, quader=('eu_hell', 4.8), figur=(.46, .43, .39))
    M.foto('nagel', 'eu_quader', 4.8, einfarbig=True, **{**stein, 'hell': .30, 'farbe': (1.05, 1., .92), 'var': .14, 'schmutz': .4})
    M.foto('kupfer', 'eu_schar', 2.6, einfarbig=True, hell=.33, farbe=(.62, 1.14, 1.02), schmutz=.35, var=.14, streifen=.4, patina=.05, kante=0, dreck=(.05, .09, .08))
    M.foto('blech', 'eu_schar', 2.6, einfarbig=True, hell=.10, farbe=(1.06, 1., .96), schmutz=.3, var=.12, streifen=.3, patina=.05, kante=0)
    M.farbton('kupferd', (.045, .11, .09), rau=.75, schmutz=.4, var=.16, streifen=.35, kante=0, dichte=1.)
    M.farbton('glas', (.042, .046, .052), rau=.4, schmutz=.2, var=.2, streifen=.1, kante=0, dichte=1.)
    M.farbton('stab', (.16, .16, .15), rau=.7, schmutz=.2, var=.1, streifen=.1, kante=0, dichte=.5)
    M.farbton('dunkel', (.030, .028, .026), rau=.95, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.6)
    M.farbton('halle', (.34, .31, .27), rau=.9, schmutz=.3, var=.1, streifen=.1, kante=0, dichte=.6)
    M.farbton('boden', (.30, .28, .25), rau=.8, schmutz=.3, var=.1, streifen=0, kante=0, dichte=.4)
    M.farbton('tor', (.060, .055, .042), rau=.5, schmutz=.3, var=.2, streifen=.1, kante=0, dichte=1.)
    M.farbton('uhr', (.55, .50, .42), rau=.8, schmutz=.2, var=.1, streifen=.1, kante=0, dichte=1.)
    M.farbton('gold', (.72, .50, .13), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=1.5)
    Fi = figurensatz(M, ('alter', 'prophet', 'dame'), 260)
    Fi[1] = Fi[0]
    for st in (0, 1, 2):
        B = Barock(M, 'salzburg%d' % st, st, Fi[st])
        bau(B)
        stufe(M, st, B.N, (.08, .4, 1.6))
    w = weltpunkt(lat, lon, nord)
    u = [(-26.2, -50.), (26.2, -50.), (26.2, -36.4), (23.2, -36.4), (23.2, 5.)] + KONCHE + [(24.9, 42.8)] + APSIS + [(-24.9, 42.8)] + [(-x, y) for x, y in KONCHE[::-1]] + [(-23.2, 5.), (-23.2, -36.4), (-26.2, -36.4)]
    M.fertig(lat, lon, nord, wikidata='Q258908', name_lokal='Salzburger Dom', sicht=7000, **boden([w(*p) for p in u], 424.3, rand=1., saum=12.))


# ---------- Festung Hohensalzburg ----------
# z = 0 liegt auf 505 m (untere Höfe), der Burghof bei z 35; das Gelände trägt den Fels schon selbst, die Mauern reichen überall tief hinein. Achsen: x Osten, y Norden, Nullpunkt 47.795117, 13.047913
def firstdach(B, ring, z, zf, ue=.5, mat='dach', anteil=.55):
    """Walmdach: jeder Eckpunkt läuft zum First, der in der längsten Richtung des Hauses liegt"""
    r = aussen(ring, ue)
    m = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
    xx, yy, xy = (sum((p[i] - m[i]) * (p[j] - m[j]) for p in ring) for i, j in ((0, 0), (1, 1), (0, 1)))
    w = .5 * math.atan2(2 * xy, xx - yy)
    d = (math.cos(w), math.sin(w))
    f = lambda p: tuple(m[i] + d[i] * anteil * ((p[0] - m[0]) * d[0] + (p[1] - m[1]) * d[1]) for i in (0, 1))
    for a, b in zip(r, r[1:] + r[:1]):
        fa, fb = f(a), f(b)
        B.N.schraeg([(*a, z), (*b, z), (*fb, zf)], mat)
        if math.dist(fa, fb) > .3:
            B.N.schraeg([(*a, z), (*fb, zf), (*fa, zf)], mat)
    if B.st < 2:
        for (a, b), (c, e) in zip(zip(r, r[1:] + r[:1]), zip(ring, ring[1:] + ring[:1])):
            B.q([(*c, z), (*e, z), (*b, z), (*a, z)], 'balken')


def luken(B, a, b, z, n, br=1.1, h=1.5, laden=False, rand=3., erker=False):
    """Fensterreihe auf einer Wand; Läden dunkel, Rahmen hell"""
    if B.st == 2:
        return
    L, P = math.dist(a, b), B.lage(a, b)
    for i in range(n):
        u = rand + (L - 2 * rand) * (i + .5) / n
        B.kasten(a, b, u - br / 2 - .15, u + br / 2 + .15, z - .15, z + h + .15, 0., .06, 'rahmen', 'uolr' if B.st else '')
        B.q([P(u - br / 2, z, .08), P(u + br / 2, z, .08), P(u + br / 2, z + h, .08), P(u - br / 2, z + h, .08)], 'glas')
        if laden:
            for s in (-1, 1):
                q = sorted((u + s * (br / 2 + .05), u + s * (br * .95 + .1)))
                B.kasten(a, b, *q, z, z + h, 0., .14, 'laden', 'uolr' if B.st else '')


def rundturm(B, m, r, z0, z1, kranz=.35, n=20, mat='putz'):
    n = (n, 12, 8)[B.st]
    B.N.dreh([(r * 1.06, z0), (r, z0 + (z1 - z0) * .45), (r, z1 - 2.)], mat, n=n, mitte=m, zu=False)
    B.N.dreh([(r, z1 - 2.), (r + kranz, z1 - 1.5), (r + kranz, z1)], mat, n=n, mitte=m, zu=False)
    ring = [(m[0] + (r + kranz) * math.cos(2 * math.pi * i / n), m[1] + (r + kranz) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    B.q([(*p, z1 - .2) for p in ring], 'dach')
    return ring


def turmzinnen(B, ring, z, h=1.5, mat='putz'):
    if B.st < 2:
        for a, b in list(zip(ring, ring[1:] + ring[:1]))[::2]:
            L, P = math.dist(a, b), B.lage(a, b)
            B.kasten(a, b, 0., L, z, z + h, -.6, 0., mat, 'u')
            B.q([P(L, z, -.6), P(0, z, -.6), P(0, z + h, -.6), P(L, z + h, -.6)], mat)


HAUS = [  # Ring gegen den Uhrzeigersinn, Fuß, Traufe, First, Fensterreihen [(z, Abstand, Läden)]
    ([(-62, -19), (-29, -19), (-29, 6), (-34, 17), (-63, 15), (-68, 0)], 8, 48., 51.5, 0),
    ([(-29, 6), (-18, 7), (-18, 20), (-28, 21.5), (-34, 21.5), (-34, 17)], 0, 50., 52.5, 0),
    ([(-18, 8), (4, 15), (4, 22), (-18, 20)], 2, 34., 36., [(28., 5.5, 0)]),
    ([(-3, 15), (5, 16), (4, 22), (-3, 24)], 2, 39., 43., [(33., 4., 0)]),
    ([(7, 15), (9, 10), (24, 15), (21, 22), (7, 19)], 8, 38., 43.5, [(32., 4., 0)]),
    ([(21, 15), (39, 18), (49, 21), (49, 27), (47, 30), (23, 24)], 0, 32., 35.5, [(26., 5., 0), (20., 9., 0)]),
    ([(54, 21), (73, 12), (77, 20), (74, 32), (66, 52), (60, 50), (60, 28)], -14, 26., 31., [(20., 5., 0), (14., 7., 0)]),
    ([(87, 29), (89, 32), (78, 66), (74, 63), (78, 50)], -26, 15., 19.5, [(9., 6., 0)]),
    ([(44, -24), (54, -14), (76, -6), (82, 1), (73, 9), (63, 5), (36, -11)], -14, 36., 42.5, [(29., 5., 0), (22., 7., 0)]),
    ([(1, -37), (8, -52), (36, -32), (31, -24)], -24, 36., 42., [(30., 5., 0), (23., 5., 0)]),
    ([(-34, -64), (-10, -62), (8, -53), (0, -36), (-36, -49)], -14, 38., 43., [(32., 5., 0), (26., 6., 0)]),
    ([(-89, -52), (-81, -55), (-67, -59), (-42, -57), (-38, -50), (-67, -50), (-82, -45)], -6, 37., 41., [(31., 5., 0), (25., 7., 0)]),
    ([(-31, -27), (-9, -21), (-11, 0), (-20, 2), (-29, -10)], 26, 44., 48.5, [(38., 5., 0)]),
    ([(-4, -18), (-1, -29), (13, -21), (8, -12)], 22, 42., 46., [(37., 4., 0)]),
    ([(-128, -35), (-100, -61), (-95, -57), (-108, -31), (-115, -12), (-122, -13)], -16, 25., 30., [(19., 5., 0)]),
    ([(-101, -24), (-90, -48), (-81, -45), (-95, -9), (-101, -11)], 2, 35., 39., [(29., 6., 0)]),
    ([(-42, -65), (-33, -65), (-34, -56), (-42, -57)], -10, 43., 48., [(37., 3., 0)]),
    ([(38, -31), (45, -29), (44, -23), (37, -24)], -14, 41., 46., [(35., 3., 0)]),
    ([(-98, -62), (-93, -65), (-90, -59), (-95, -57)], -14, 32., 36., [(27., 3., 0)]),
    ([(-46, -85), (-41, -85), (-41, -80), (-46, -80)], -8, 24., 28., [(19., 3., 0)]),
]
# Wehrmauern: Oberkante als Linienzug, außen liegt rechts der Laufrichtung; je Punkt (x, y, Krone, Fuß). Verlauf nach der Karte, Höhen aus S/salzburg2/ref (castle, kap1): Der Fuß folgt dem Fels
KUENBURG = [(59, 28, 22, -4), (62, 43, 22, -8), (60, 47, 22, -14), (54, 41, 22, -16), (14, 33, 22, -16), (8, 34, 22, -14), (8, 30, 22, 0), (4, 20, 22, 10)]  # Große Kuenburgbastei
HASENGRABEN = [(-76, 17, 17, 4), (-83, 25, 17, -8), (-86, 25, 17, -10), (-99, 10, 16.4, -12), (-121, 3, 14.2, -16), (-136, -3, 12.4, -18), (-124, -23, 13, -10), (-116, -30, 14, -6)]  # Obere Hasengrabenbastei
MAUER = [  # helle Vormauern
    [(83, 108, -13, -30), (79, 104, -13, -30), (75, 82, -1., -20)],
    [(66, 77, -1, -20), (50, 66, -2, -20), (38, 60, -2, -20), (22, 55, -1, -18), (8, 50, 0, -16)],
    [(-1, 52, -4, -20), (-14, 54, -7, -23), (-26, 56, -10.5, -27), (-38, 58, -13.5, -30), (-50, 60, -16, -32), (-64, 62.5, -19, -35), (-78, 65, -21.5, -38)],
    [(108, 8, 4, -14), (124, 10, -5, -24), (130, 15, -7, -26), (124, 16, -5, -24), (122, 28, -3, -20), (119, 54, -2, -20), (123, 57, -5, -24), (117, 61, -4, -24), (103, 78, -4, -22), (101, 86, -7, -24), (106, 93, -12, -30), (83, 108, -13, -30)],
    [(8, -54, 26, 2), (38, -34, 15, -10), (56, -16, 13, -14), (84, -4, 12, -18), (102, 8, 9, -18), (97, 23, 9, -16)],
    [(-128, -35, 9, -10), (-100, -61, 20, 2), (-98, -70, 15, -4), (-96, -76, 11, -8), (-82, -71, 19, 0), (-68, -67, 26, 8), (-59, -71, 25, 6), (-61, -79, 17, -2), (-49, -86, 13, -8), (-40, -87, 13, -8), (-37, -75, 23, 4), (-15, -67, 21, 2), (14, -64, 16, -4), (8, -52, 28, 8)],
]


def wehrmauer(B, zug, mat, an=.13, bruest=2.4, kordon=True, dick=1.4, teil=9., boden=None):
    """Geböschte Mauer: der Fuß tritt um an je Meter Höhe vor, unter der Brustwehr läuft ein runder Steinkranz, die Krone fällt nach außen ab"""
    st = B.st
    p = [q[:2] for q in zug]
    eck = [(a[0] - b[0], a[1] - b[1]) for a, b in zip(aussen(p, 1., False), p)]
    fein = []
    for i in range(len(p)):                                    # lange Wände in Stücke, damit Krone und Fuß dem Fels folgen und der Atlas Flecken trägt
        fein.append((*zug[i], *eck[i]))
        if i < len(p) - 1:
            L = math.dist(p[i], p[i + 1])
            n = max(1, round(L / teil)) if st < 2 else 1
            d = ((p[i + 1][0] - p[i][0]) / L, (p[i + 1][1] - p[i][1]) / L)
            for k in range(1, n):
                t = k / n
                fein.append((*[zug[i][j] + (zug[i + 1][j] - zug[i][j]) * t for j in range(4)], d[1], -d[0]))
    R = lambda q, z, v=0.: (q[0] + q[4] * (an * max(0., q[2] - bruest - z) + v), q[1] + q[5] * (an * max(0., q[2] - bruest - z) + v), z)
    for a, b in zip(fein, fein[1:]):
        ka, kb = a[2] - bruest, b[2] - bruest
        h = 2 if st == 0 and a[2] - a[3] > 14 else 1
        for i in range(h):
            za, zb, ya, yb = a[3] + (ka - a[3]) * i / h, b[3] + (kb - b[3]) * i / h, a[3] + (ka - a[3]) * (i + 1) / h, b[3] + (kb - b[3]) * (i + 1) / h
            B.N.schraeg([R(a, za), R(b, zb), R(b, yb), R(a, ya)], mat)
        if st < 2 and kordon:
            for (v0, z0), (v1, z1) in (((0., -.1), (.32, .1)), ((.32, .1), (.32, .34)), ((.32, .34), (0., .55))):
                B.N.schraeg([R(a, ka + z0, v0), R(b, kb + z0, v0), R(b, kb + z1, v1), R(a, ka + z1, v1)], mat)
        B.N.schraeg([R(a, ka), R(b, kb), R(b, b[2] - .25), R(a, a[2] - .25)], mat)
        B.N.schraeg([R(a, a[2] - .25), R(b, b[2] - .25), R(b, b[2], -dick), R(a, a[2], -dick)], 'krone')
        if st < 2:
            B.N.schraeg([R(b, b[2] - bruest + .3, -dick), R(a, a[2] - bruest + .3, -dick), R(a, a[2], -dick), R(b, b[2], -dick)], mat)
    if boden:
        B.q([(q[0] - q[4] * dick, q[1] - q[5] * dick, (q[2] if st == 2 else q[2] - bruest + .3)) for q in [(*z, *e) for z, e in zip(zug, eck)]] + list(boden), 'platz')


def eckturm(B, x, y, z):
    """Wachtürmchen auf der Mauerecke: Kragstein, sechseckiger Schaft, dunkler geschweifter Helm"""
    if B.st == 2:
        B.N.dreh([(1.7, z - 2.), (1.7, z + 2.4), (0, z + 5.8)], 'bruch', n=4, mitte=(x, y), zu=False)
        return
    B.N.dreh([(.25, z - 4.4), (1.1, z - 3.), (1.72, z - 1.5), (1.72, z + 2.4)], 'bruch', n=6, mitte=(x, y), zu=False)
    B.N.dreh([(1.72, z + 2.4), (2.2, z + 2.3), (1.25, z + 3.6), (.42, z + 5.2), (0, z + 6.4)], 'dach', n=6, mitte=(x, y), zu=False)
    for w in range(30, 390, 60):
        c, s = sincos(w)
        m, r = (x + c * 1.53, y + s * 1.53), (-s * .32, c * .32)
        B.q([(m[0] - r[0], m[1] - r[1], z + .6), (m[0] + r[0], m[1] + r[1], z + .6), (m[0] + r[0], m[1] + r[1], z + 1.7), (m[0] - r[0], m[1] - r[1], z + 1.7)], 'schatten')


def wappen(B, a, b, u, z, an=.13, oben=0.):
    """Helles Marmorwappen der Erzbischöfe auf der geböschten Wand: Schild, Schriftrollen zu beiden Seiten, Hut"""
    P0 = B.lage(a, b)
    P = lambda x, y, v: P0(u + x, z + y, an * (oben - z - y) + v)
    flach = lambda pts, v, mat='krone': B.q([P(x, y, v) for x, y in pts], mat)
    if B.st == 2:
        return flach([(-2.6, 0), (2.6, 0), (2.6, 4.6), (-2.6, 4.6)], .3)
    for pts, v in (([(-.0, -2.2), (1.7, -.9), (2.1, 1.), (1.9, 3.), (0, 3.3), (-1.9, 3.), (-2.1, 1.), (-1.7, -.9)], .75), ([(2., -.6), (3.9, .1), (4.3, 1.5), (3.6, 2.8), (2., 2.5)], .5), ([(-2., 2.5), (-3.6, 2.8), (-4.3, 1.5), (-3.9, .1), (-2., -.6)], .5),
                   ([(-2.9, 3.3), (2.9, 3.3), (2.1, 3.9), (1., 4.2), (.8, 5.), (-.8, 5.), (-1., 4.2), (-2.1, 3.9)], .8)):
        flach(pts, v)
        for c, d in zip(pts, pts[1:] + pts[:1]):
            B.q([P(*c, -.2), P(*d, -.2), P(*d, v), P(*c, v)], 'krone')
    flach([(0, -1.4), (1.1, -.5), (1.4, .9), (1.25, 2.4), (-1.25, 2.4), (-1.4, .9), (-1.1, -.5)], .82, 'schatten')
    flach([(0, -1.), (.8, -.3), (1.05, .9), (0, .9)], .88)
    flach([(-1.05, .9), (0, .9), (0, 2.1), (-.95, 2.1)], .88)


def felsband(B, zug, mat='fels', teil=3.2):
    """Blanker Fels unter einer Mauer. zug: (x, y, oben, unten, Ausladung am Fuß), außen rechts der Laufrichtung"""
    if B.st == 2:
        return
    import random
    w = random.Random(7)
    p = [q[:2] for q in zug]
    eck = [(a[0] - b[0], a[1] - b[1]) for a, b in zip(aussen(p, 1., False), p)]
    sp = []
    for i in range(len(p) - 1):
        n = max(1, round(math.dist(p[i], p[i + 1]) / (teil * (1, 2)[B.st])))
        for k in range(n + (i == len(p) - 2)):
            t = k / n
            sp.append([x + (y - x) * t for x, y in zip((*zug[i], *eck[i]), (*zug[i + 1], *eck[i + 1]))])
    m = (6, 3)[B.st]
    gitter = []
    for i, q in enumerate(sp):
        kluft = w.random() < .22
        reihe = []
        for k in range(m + 1):
            t = k / m
            v = q[4] * (1 - t) ** .8 * (.72 + .5 * w.random()) - (1.1 if kluft and 0 < k < m else 0.) + (.4 if k in (1, 3) else 0.)
            z = q[3] + (q[2] - q[3]) * t + (w.uniform(-.7, .7) if 0 < k < m else 0.)
            reihe.append((q[0] + q[5] * v, q[1] + q[6] * v, z))
        gitter.append(reihe)
    for a, b in zip(gitter, gitter[1:]):
        for k in range(m):
            B.N.schraeg([a[k], b[k], b[k + 1]], mat)
            B.N.schraeg([a[k], b[k + 1], a[k + 1]], mat)


def bastionen(B):
    wehrmauer(B, KUENBURG, 'bruch', boden=[(20, 24, 19.9)])
    wehrmauer(B, HASENGRABEN, 'bruch', boden=[(-104, -10, 13.), (-84, 9, 14.9)])
    for x, y, z in ((60.4, 47.4, 22.), (9.6, 33.4, 22.), (-85.2, 25.2, 17.), (-135.6, -2.6, 12.4)):
        eckturm(B, x, y, z)
    wappen(B, (54, 41), (14, 33), 20., 11.5, oben=19.6)
    # Portal der Standseilbahn und dunkle Schießscharten in der Hasengrabenbastei
    P0 = B.lage((-102, 9), (-121, 3))
    wehr = lambda x, z, v: P0(x, z, .13 * max(0., 12.6 - z) + v)
    if B.st < 2:
        B.q([wehr(x, z, .12) for x, z in ((12.4, -12), (16.6, -12), (16.6, -2.6), (15.9, -1.4), (14.5, -.8), (13.1, -1.4), (12.4, -2.6))], 'glas')
        B.q([wehr(x, z, .1) for x, z in ((2., 9.), (10.5, 9.), (10.5, 10.6), (2., 10.6))], 'krone')
    for z in MAUER:
        wehrmauer(B, z, 'kalk', an=.09, bruest=1.5, kordon=B.st == 0, dick=.8, teil=11.)
    # Keutschachbogen: weißes Torhaus zwischen Vormauer und Kuenburgbastei
    r = [(7, 39), (8, 50), (-1, 52), (-3, 40)]
    for a, b in zip(r, r[1:] + r[:1]):
        B.wand(a, b, 5., 'putz', z0=-16., sockel=False)
        luken(B, a, b, 1.6, 3, .9, 1.2, rand=1.)
        luken(B, a, b, -2.4, 2, .8, .9, rand=1.5)
    firstdach(B, r, 5., 8.6)
    felsband(B, [(8, 27, 12, -4, 4.), (-3, 25.5, 15, -2, 4.5), (-18, 22, 14, 0, 5.5), (-28, 23.5, 13, 0, 5.5), (-36, 22, 15, 2, 5.), (-48, 17.5, 19, 6, 4.), (-60, 16.5, 21, 8, 3.)])
    q = [(62, 53), (67, 54), (67, 59), (62, 59)]              # Bürgermeistertor: weißes Türmchen zwischen Kuenburgbastei und Rundturm
    for a, b in zip(q, q[1:] + q[:1]):
        B.wand(a, b, 23., 'putz', z0=-14., sockel=False)
        luken(B, a, b, 18.5, 1, .8, 1.1, rand=0.)
    firstdach(B, q, 23., 28.5, anteil=.02)


def burg(B):
    st, N = B.st, B.N
    for i, (r, z0, z1, zf, reihen) in enumerate(HAUS):
        for a, b in zip(r, r[1:] + r[:1]):
            B.wand(a, b, z1, 'putz', z0=z0, sockel=False)
            for z, ab, l in reihen or ():
                luken(B, a, b, z, max(1, int(math.dist(a, b) / ab)), laden=bool(l), rand=1.) if math.dist(a, b) > 5 else None
        firstdach(B, r, z1, zf)
    # Hoher Stock: Nordseite mit den Erkern des Fürstenzimmers, Süd- und Ostseite
    a, b = (-34, 17), (-63, 15)
    P, L = B.lage(a, b), math.dist(a, b)
    luken(B, a, b, 44.4, 6, 1.2, 1.9, rand=1.5)
    luken(B, a, b, 33., 3, .9, .9)
    luken(B, a, b, 27.5, 4, 1.3, 1.)
    if st < 2:
        for i in range(8):                                     # Bogenkranz mit Kragsteinen vor den gotischen Fenstern
            u = 3. + 2.05 * i
            B.kasten(a, b, u - .16, u + .16, 38.6, 41.2, 0., .8, 'putz', 'o', 0.)
            if i < 7:
                B.kasten(a, b, u + .16, u + 1.89, 40.9, 42., 0., .8, 'putz', 'lr')
                B.q([P(u + .2, 38.9, .05), P(u + 1.85, 38.9, .05), P(u + 1.85, 40.9, .05), P(u + .2, 40.9, .05)], 'glas' if i in (0, 2, 4) else 'schatten')
        for u, z, w, h in ((5.6, 35.4, 2., 3.), (19.4, 41., 2.2, 6.), (19.4, 37.6, 1.8, 2.4)):
            B.kasten(a, b, u - w / 2, u + w / 2, z, z + h, 0., 1.3, 'putz', '', .5)
            B.kasten(a, b, u - w / 2 + .35, u + w / 2 - .35, z + h * .35, z + h * .8, 1.3, 1.36, 'glas', 'uolr')
            for s in (-1, 1):
                B.kasten(a, b, u + s * (w / 2 - .25) - .18, u + s * (w / 2 - .25) + .18, z - 1., z, 0., .9, 'putz', 'o')
    luken(B, (-51, 15.8), (-63, 15), 41., 2, 1.3, 1.7, True, 1.)
    luken(B, (-51, 15.8), (-63, 15), 36.5, 2, 1.2, 1.3, True, 1.)
    luken(B, (-51, 15.8), (-63, 15), 45., 2, 1.2, 1.5, True, 1.)
    luken(B, (-62, -19), (-29, -19), 42., 7, 1.2, 1.8, True)
    luken(B, (-62, -19), (-29, -19), 37., 7, 1.2, 1.6)
    luken(B, (-68, 0), (-62, -19), 42., 3, 1.2, 1.8, True, 1.)
    for z, n in ((44.5, 2), (40., 2), (35., 2), (30., 1), (24., 1)):
        luken(B, (-18, 20), (-28, 21.5), z, n, 1.3, 1.7, z > 38, 1.)
        luken(B, (-18, 7), (-18, 20), z, n, 1.3, 1.7, z > 38, 1.)
    if st < 2:                                                 # kleine Grabendächer und Kamine
        for i in range(5):
            x = -59 + 6. * i
            for s in (-1, 1):
                d = [(x + s * 2.8, 15.6, 48.), (x + s * 2.8, -2, 49.), (x, -2, 51.), (x, 15.4, 50.4)]
                N.schraeg(d if s < 0 else d[::-1], 'dach')
            B.q([(x + 2.8, 15.6, 48.), (x - 2.8, 15.6, 48.), (x, 15.4, 50.4)], 'putz')
        for x, y in ((-47, 8), (-38, -4), (-56, -8), (-20, -8), (-24, 12), (-20, -52), (15, -38), (60, 0)):
            N.quader(x - .7, y - .5, 40., x + .7, y + .5, 53.6 if x < -17 and y > -20 else 44.6, 'putz', ohne='u')
    # Glockenturm mit Zinnen und Laternenhelm
    r = rundturm(B, (-72., 13.), 5.4, 6., 51., .45)
    turmzinnen(B, r, 51., 1.6)
    N.dreh([(4.2, 50.8), (3.2, 52.6), (1.3, 53.6)], 'dach', n=(14, 8, 6)[st], mitte=(-72., 13.), zu=False)
    N.dreh([(1.25, 53.5), (1.25, 55.4), (1.75, 55.5), (1.9, 56.), (1.2, 56.9), (.45, 57.6), (.35, 58.3), (.12, 59.), (0, 60.6)], 'dach', n=(12, 8, 4)[st], mitte=(-72., 13.), zu=False)
    if st < 2:
        N.dreh([(0, 60.2), (.28, 60.6), (0, 61.)], 'gold', n=8, mitte=(-72., 13.), zu=False)
        for w, z in ((95, 45.), (60, 41.), (120, 36.), (85, 31.), (60, 26.)):
            c, s = sincos(w)
            a, b = (-72 + 5.55 * c - s * -.6, 13 + 5.55 * s + c * -.6), (-72 + 5.55 * c + s * -.6, 13 + 5.55 * s - c * -.6)
            luken(B, a, b, z, 1, .9, 1.4, rand=0.)
    # Westmauer mit Wachhaus, Reckturm mit Fahne
    q = [(-101, -16), (-74, 4), (-76, 13), (-84, 11), (-104, -8)]
    for i, (a, b) in enumerate(zip(q, q[1:] + q[:1])):
        P, L = B.lage(a, b), math.dist(a, b)
        B.q([P(0, 4.), P(L, 4.), P(L, 35.4 if i == 3 else 36.5), P(0, 36.5)], 'putz')
    B.q([(-101, -16, 36.5), (-74, 4, 36.5), (-76, 13, 36.5), (-84, 11, 36.5), (-104, -8, 35.4)], 'dach')
    luken(B, (-84, 11), (-104, -8), 24., 4, .9, .8)
    luken(B, (-84, 11), (-104, -8), 31., 3, .6, .7)
    if st < 2:
        P = B.lage((-84, 11), (-104, -8))
        B.kasten((-84, 11), (-104, -8), 10.2, 12.8, 31.5, 37.2, 0., 1., 'putz')
        e = [P(9.8, 0, 1.4)[:2], P(13.2, 0, 1.4)[:2], P(13.2, 0, -1.6)[:2], P(9.8, 0, -1.6)[:2]]
        B.helm(e if B.lage else e, 37.2, tuple(sum(p[i] for p in e) / 4 for i in (0, 1)), 40.6, 'dach')
    q = [(-110, -20), (-101, -20), (-101, -10), (-109, -9)]
    for a, b in zip(q, q[1:] + q[:1]):
        B.wand(a, b, 40., 'putz', z0=0., sockel=False)
        luken(B, a, b, 34., 1, .8, 1.2)
    zinnen(B, q, 40., 1.3, 1.5, 1., .6, mat='putz')
    B.q([(*p, 39.8) for p in q], 'dach')
    if st < 2:
        N.quader(-105.05, -14.05, 39.8, -104.95, -13.95, 49., 'laden', ohne='u')
        B.q([(-105, -14, 46.4), (-101.6, -14.2, 46.2), (-101.6, -14.2, 48.6), (-105, -14, 48.8)], 'rot')
        B.q([(-105, -13.9, 48.8), (-101.6, -14.1, 48.6), (-101.6, -14.1, 46.2), (-105, -13.9, 46.4)], 'rot')
    # runde Türme der Ostseite und Kuchlturm
    for m, r, z0, z1, helm in (((70., 70.), 9., -34., 14.5, 17.6), ((51., 31.), 4.2, -12., 38., 0), ((-14., -25.), 4.6, 24., 47., 53.)):
        ring = rundturm(B, m, r, z0, z1)
        if helm:
            if r > 8:
                for w in (15, 50, 85, 120, 155):
                    for q, dz in ((w, 5.), (w + 17, 11.)):
                        c, s = sincos(q)
                        p = (m[0] + (r + .16) * c, m[1] + (r + .16) * s)
                        luken(B, (p[0] + s * .6, p[1] - c * .6), (p[0] - s * .6, p[1] + c * .6), z1 - dz, 1, 1., 1., rand=0.)
            N.dreh([(r + .7, z1 - .2), (r * .5, z1 + (helm - z1) * .55), (0, helm)], 'dach', n=(16, 10, 6)[st], mitte=m, zu=False)
        else:
            turmzinnen(B, ring, z1)
            N.quader(m[0] - .06, m[1] - .06, z1 - .2, m[0] + .06, m[1] + .06, z1 + 10., 'laden', ohne='u')
            for w in (30, 75, 120):
                c, s = sincos(w)
                p = (m[0] + (r + .12) * c, m[1] + (r + .12) * s)
                luken(B, (p[0] + s * .6, p[1] - c * .6), (p[0] - s * .6, p[1] + c * .6), z1 - 7, 1, .9, .9, rand=0.)
    # Dachreiter der Georgskirche
    if st < 2:
        N.quader(12.2, 14.2, 42., 14.2, 16.2, 46., 'putz', ohne='u')
        B.helm([(11.9, 13.9), (14.5, 13.9), (14.5, 16.5), (11.9, 16.5)], 46., (13.2, 15.2), 55., 'dach')
    bastionen(B)


def festung(lib, aus):
    lat, lon, nord = 47.795117, 13.047913, 0.
    M = Mal('hohensalzburg-fortress', lib, aus, name='Festung Hohensalzburg', gross=3.2, atlas=(2048, 1024, 512))
    M.foto('putz', 'plastered_wall', 3.4, einfarbig=True, hell=.70, farbe=(1.02, 1., .94), schmutz=.5, var=.12, streifen=.75, kante=0, dreck=(.20, .18, .15))
    M.foto('bruch', 'yellow_stone_wall', 4.2, einfarbig=True, hell=.27, farbe=(1.04, 1., .92), schmutz=.45, var=.24, streifen=.7, moos=.08, kante=0, dreck=(.10, .095, .08))
    M.foto('kalk', 'stone_wall', 2.6, einfarbig=True, hell=.46, farbe=(1.05, 1., .90), schmutz=.45, var=.2, streifen=.5, moos=.10, kante=0, dreck=(.17, .16, .13))
    M.foto('krone', 'plastered_wall', 3.4, einfarbig=True, hell=.52, farbe=(1.03, 1., .94), schmutz=.4, var=.16, streifen=.3, kante=0, dreck=(.18, .17, .14))
    M.foto('fels', 'marble_cliff_03', 9., einfarbig=True, hell=.40, farbe=(1.04, 1., .92), schmutz=.5, var=.2, streifen=.5, moos=.15, kante=0, dreck=(.14, .13, .10))
    M.foto('dach', 'eu_schar', 2.6, einfarbig=True, hell=.13, farbe=(1.04, 1., .94), schmutz=.35, var=.16, streifen=.3, kante=0)
    M.foto('platz', 'plastered_wall', 3.4, einfarbig=True, hell=.22, farbe=(1.0, 1., .72), schmutz=.4, var=.2, streifen=0, kante=0)
    M.farbton('glas', (.035, .038, .042), rau=.4, schmutz=.2, var=.2, streifen=.1, kante=0, dichte=1.)
    M.farbton('schatten', (.16, .145, .125), rau=.9, schmutz=.3, var=.1, streifen=.2, kante=0, dichte=1.)
    M.farbton('rahmen', (.42, .39, .34), rau=.8, schmutz=.3, var=.1, streifen=.2, kante=0, dichte=1.)
    M.farbton('laden', (.045, .032, .028), rau=.8, schmutz=.2, var=.15, streifen=.2, kante=0, dichte=1.)
    M.farbton('balken', (.12, .10, .08), rau=.9, schmutz=.3, var=.1, streifen=.1, kante=0, dichte=.5)
    M.farbton('rot', (.50, .035, .03), rau=.8, schmutz=.1, var=.05, streifen=0, kante=0, dichte=1.)
    M.farbton('gold', (.72, .50, .13), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=1.5)
    for st in (0, 1, 2):
        B = Werk(M, 'festung%d' % st, st)
        burg(B)
        if st == 2:                                            # aus einem Kilometer (Mirabellgarten) bestimmt sie noch das Bild: mehr als die üblichen 990 Dreiecke
            M.stufe(2, B.N, quelle=[M.objekt(M.nahnetz, 'nah2'), M.objekt(B.N, 'selbst2')] if hasattr(M, 'objekt') else None, kaefig=1.6)
        else:
            stufe(M, st, B.N, (.08, .4, 1.6))
    w = weltpunkt(lat, lon, nord)
    # Baugrund: keine Häuser und Bäume auf der Burg und auf dem Streifen vor den Mauern; das geglättete Gelände der Höhendaten tritt vor den Basteien auf den wahren Fuß zurück
    u = [(-142, -4), (-128, -38), (-102, -70), (-96, -80), (-62, -84), (-38, -92), (-32, -74), (18, -68), (12, -52), (40, -40), (58, -20), (86, -8), (134, 9), (136, 17), (127, 20), (125, 36), (128, 58), (122, 66), (108, 80), (112, 94), (84, 114), (74, 106), (70, 84), (60, 78), (38, 66), (8, 56), (-4, 58), (-6, 44), (-12, 31), (-38, 29), (-62, 22), (-78, 24), (-84, 33), (-100, 26), (-124, 13), (-140, 7)]
    m = MAUER[2]
    n = aussen([p[:2] for p in m], 5., False)
    streif = n + [p[:2] for p in m][::-1]
    eben = [dict(ring=[w(*p[:2]) for p in e], hoehe=[505. + p[2] for p in e], rand=1, saum=9) for e in (
        [(8, 39, -5), (54, 46, -4), (61, 51, -4), (62, 62, -5), (62, 69, -6), (50, 62, -7), (38, 56, -7), (22, 51, -7), (9, 47, -7)],
        [(-87, 31, -1), (-96, 34, -4), (-107, 21, -4), (-123, 14, -6), (-140, 8, -9), (-139, 2, -8), (-122, 7, -5), (-103, 13, -2), (-101, 14, -1), (-89, 28, -1)])]
    M.fertig(lat, lon, nord, wikidata='Q697252', name_lokal='Festung Hohensalzburg', sicht=9000, hoehe=505., grund=[w(*p) for p in u], weg=[[w(*p) for p in streif]], eben=eben)


# ---------- Mariensäule auf dem Domplatz ----------
def mariensaeule(lib, aus):
    """Mariensäule der Brüder Hagenauer vor der Westfront des Doms (nach Foto): Stufen und durchbrochene Brüstung, heller Marmorsockel mit vier Sitzfiguren, Wolkenberg mit Weltkugel, darauf Maria aus Blei, zusammen 13 m"""
    lat, lon, nord = 47.79792, 13.04531, 94.7
    M = Mal('mariensaeule-salzburg', lib, aus, name='Mariensäule Salzburg', gross=.9, atlas=(1024, 1024, 256))
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, hell=.50, farbe=(1.10, 1., .84), schmutz=.4, var=.1, streifen=.35, kante=0, dreck=(.16, .13, .10))
    M.foto('stufen', 'eu_glatt', 4.8, einfarbig=True, hell=.36, farbe=(1.04, 1., .92), schmutz=.4, var=.12, streifen=0, kante=0, dreck=(.14, .13, .11))
    M.farbton('figur', (.155, .150, .145), rau=.6, schmutz=.45, var=.25, streifen=.5, kante=0, dichte=1.)
    M.farbton('dunkel', (.12, .11, .095), rau=.9, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.6)
    Fi = figurensatz(M, ('dame', 'alter', 'prophet'), 900)
    Fi[1] = Fi[0]
    acht = lambda r, f=.62: [(x * r, y * r) for x, y in ((-f, -1), (f, -1), (1, -f), (1, f), (f, 1), (-f, 1), (-1, f), (-1, -f))]
    for st in (0, 1, 2):
        B = Barock(M, 'maria%d' % st, st, Fi[st])
        N = B.N
        def block(ring, z0, z1, mat='stein', deckel=True, unten=False):
            for a, b in zip(ring, ring[1:] + ring[:1]):
                B.q([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mat)
            if deckel:
                B.q([(*q, z1) for q in ring], mat)
            if unten:
                B.q([(*q, z0) for q in ring[::-1]], mat)
        if st == 2:
            block(rechteck(-5.7, -5.7, 5.7, 5.7), -.6, .5, 'stufen')
        else:
            for i in range(3):
                block(rechteck(-5.75 + .38 * i, -5.75 + .38 * i, 5.75 - .38 * i, 5.75 - .38 * i), -.6 if i == 0 else .17 * i, .17 * (i + 1), 'stufen')
        r = rechteck(-4.4, -4.4, 4.4, 4.4)
        for i in range(4):                                     # Brüstung: je Seite zwei Felder, in der Mitte offen
            a, b = r[i], r[(i + 1) % 4]
            P = B.lage(a, b)
            for u0, u1 in ((0, 3.2), (5.6, 8.8)):
                if st == 2:
                    continue
                klotz(B, P, u0, u1, .5, 1.56, -.14, .14, 'stein', 'hu')
                B.q([P(u1, .5, -.14), P(u0, .5, -.14), P(u0, 1.56, -.14), P(u1, 1.56, -.14)], 'stein')
                for u in (u0 + .25, u1 - .25):
                    klotz(B, P, u - .26, u + .26, .5, 1.66, -.22, .22, 'stein', 'hu')
                    B.q([P(u + .26, .5, -.22), P(u - .26, .5, -.22), P(u - .26, 1.66, -.22), P(u + .26, 1.66, -.22)], 'stein')
                if st == 0:                                     # Kreise im Maßwerk
                    for k in range(4):
                        m, n = u0 + .75 + (u1 - u0 - 1.5) * k / 3, 10
                        c = [(math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)) for j in range(n)]
                        for v, s in ((.15, 1), (-.15, -1)):
                            q = [P(m + x * .30, 1.02 + y * .30, v) for x, y in c]
                            B.q(q[::s], 'dunkel')
                            q = [P(m + x * .14, 1.02 + y * .14, v * 1.12) for x, y in c]
                            B.q(q[::s], 'stein')
        block(acht(2.95, .55), .4, 2.7, 'stein')
        block(acht(3.1, .55), .4, .95, 'stein')
        block(acht(3.05, .55), 2.5, 2.75, 'stein')
        block(acht(1.65), 2.7, 6.3, 'stein', False)
        if st < 2:
            block(acht(1.8), 2.7, 3.1, 'stein')
            for i in range(4):                                  # Wappen und Schrifttafeln aus Blei
                e = rechteck(-1.65, -1.65, 1.65, 1.65)
                P = B.lage(e[i], e[(i + 1) % 4])
                klotz(B, P, .95, 2.35, 3.6, 5.5, 0, .12, 'figur', 'hu')
                klotz(B, P, .75, 2.55, 5.75, 6.05, 0, .16, 'figur', 'hu')
        block(acht(1.85), 6.2, 6.4, 'stein', unten=True)
        block(acht(2.1), 6.4, 6.75, 'stein', unten=True)
        N.dreh([(1.55, 6.75), (1.5, 7.2), (1.05, 7.7), (.8, 8.3), (.7, 8.7)], 'figur', n=(12, 9, 5)[st], mitte=(0, 0), zu=False)
        N.dreh([(.35, 8.45), (.82, 8.8), (.98, 9.3), (.82, 9.8), (.3, 10.1)], 'stein', n=(12, 8, 5)[st], mitte=(0, 0), zu=True)
        if st == 2:
            N.dreh([(.6, 9.9), (.6, 11.8), (.2, 13.2)], 'figur', n=5, mitte=(0, 0), zu=False)
        else:
            B.statue(0, 0, 9.95, 3.3)
            for i, (x, y) in enumerate(((-2.25, -2.25), (2.25, -2.25), (2.25, 2.25), (-2.25, 2.25))):
                B.fz = 1 + i % 2
                B.statue(x * .92, y * .92, 2.65, 2.9, blick=(-45, 45, 135, 225)[i])
            for i, g in enumerate((60, 180, 300)):              # Putten am Wolkenberg
                B.fz = 1
                B.statue(1.15 * math.sin(math.radians(g)), -1.15 * math.cos(math.radians(g)), 7.1, 1.65, blick=g)
        stufe(M, st, N, (.05, .2, .8))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, name_lokal='Mariensäule', sicht=1500, grund=[w(*p) for p in rechteck(-5.9, -5.9, 5.9, 5.9)])


# ---------- Glockenspielturm ----------
def glockenspiel(lib, aus):
    """Turm der Neuen Residenz mit dem Glockenspiel (nach Foto vom Mönchsberg): weißer Schaft mit Zifferblättern, Achteck mit ovalen Fenstern, offene Glockenstube, geschweifte Kupferhaube. Umriss 12,5 x 13 m aus der Karte, Höhen aus den Verhältnissen im Foto"""
    lat, lon, nord = 47.798449, 13.04749, -4.6
    M = Mal('glockenspielturm-salzburg', lib, aus, name='Glockenspielturm Salzburg', gross=1.8, atlas=(1024, 1024, 256))
    M.foto('putz', 'plastered_wall', 3.4, einfarbig=True, hell=.74, farbe=(1.0, 1., .97), schmutz=.3, var=.07, streifen=.4, kante=0, dreck=(.24, .22, .20))
    M.foto('stein', 'plastered_wall', 3.4, einfarbig=True, hell=.58, farbe=(1.02, 1., .95), schmutz=.3, var=.1, streifen=.3, kante=0, dreck=(.18, .17, .15))
    M.foto('kupfer', 'eu_schar', 2.6, einfarbig=True, hell=.24, farbe=(.62, 1.14, .98), schmutz=.4, var=.2, streifen=.4, patina=.05, kante=0, dreck=(.05, .08, .07))
    M.foto('holz', 'eu_schar', 1.2, einfarbig=True, hell=.075, farbe=(1.1, 1., .88), schmutz=.4, var=.2, streifen=.3, kante=0)
    M.farbton('glas', (.042, .046, .052), rau=.4, schmutz=.2, var=.2, streifen=.1, kante=0, dichte=1.)
    M.farbton('stab', (.40, .39, .36), rau=.7, schmutz=.2, var=.1, streifen=.1, kante=0, dichte=.5)
    M.farbton('dunkel', (.035, .032, .030), rau=.9, schmutz=.2, var=.15, streifen=.1, kante=0, dichte=.6)
    M.farbton('uhr', (.30, .27, .24), rau=.8, schmutz=.2, var=.1, streifen=.1, kante=0, dichte=1.)
    M.farbton('rot', (.30, .10, .07), rau=.8, schmutz=.2, var=.1, streifen=.1, kante=0, dichte=1.)
    M.farbton('gold', (.72, .50, .13), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=1.5)
    X, Y, H = 6.25, 6.5, 27.
    ring = rechteck(-X, -Y, X, Y)
    for st in (0, 1, 2):
        B = Werk(M, 'glocken%d' % st, st)
        N = B.N
        acht = lambda r, z=None: [(r * math.cos(math.radians(22.5 + 45 * k)), r * math.sin(math.radians(22.5 + 45 * k))) + (() if z is None else (z,)) for k in range(8)]
        for i in range(4):
            a, b = ring[i], ring[(i + 1) % 4]
            l, m, P = math.dist(a, b), math.dist(a, b) / 2, B.lage(a, b)
            B.wand(a, b, H, 'putz', z0=-1.5, sockel=False)
            for z in (4.4, 9.2, 14., 18.6) if st < 2 else (9.2, 18.6):
                for s in (-1, 1):
                    fensterfeld(B, P, m + s * 1.15, z, 1.25, 2.3)
            for z in (0., 7.6, 17.2, 22.2) if st < 2 else ():
                klotz(B, P, -.1, l + .1, z + .1, z + .4, 0, .14, 'stein', 'h')
            B.q([P(m - 1.9, 22.7, .1), P(m + 1.9, 22.7, .1), P(m + 1.9, 26.3, .1), P(m - 1.9, 26.3, .1)], 'rot')
            uhr(B, P, m, 24.5, 1.5)
            klotz(B, P, -.45, l + .45, H - .5, H, 0, .45, 'stein', 'h')
        e = [(x * 1.1, y * 1.1, H) for x, y in ring]             # Schürze zwischen Viereck und Achteck
        o = acht(6.1, H + 1.3)
        for k in range(8):
            B.q([o[k], (o[k][0] * 1.12, o[k][1] * 1.12, H + .02), (o[(k + 1) % 8][0] * 1.12, o[(k + 1) % 8][1] * 1.12, H + .02), o[(k + 1) % 8]], 'kupfer')
        N.flaeche(e, 'kupfer')
        r8 = acht(6.1)
        for k in range(8):
            a, b = r8[k], r8[(k + 1) % 8]
            P, l = B.lage(a, b), math.dist(a, b)
            B.q([P(0, H + .6, 0), P(l, H + .6, 0), P(l, 33., 0), P(0, 33., 0)], 'putz')
            n = (12, 8, 6)[st]
            c = [(math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)) for j in range(n)]
            if st < 2:
                B.q([P(l / 2 + x * 1.0, 30.6 + y * 1.5, .06) for x, y in c], 'stein')
            B.q([P(l / 2 + x * .75, 30.6 + y * 1.25, .1) for x, y in c], 'glas')
            klotz(B, P, -.15, l + .15, 32.6, 33., 0, .3, 'stein', 'h')
        N.flaeche(acht(6.4, 33.), 'stein')
        q8 = acht(4.7)
        for k in range(8):                                     # Glockenstube: Pfeiler mit Rundbögen, dazwischen offen
            a, b = q8[k], q8[(k + 1) % 8]
            P, l = B.lage(a, b), math.dist(a, b)
            if st < 2:
                N.wand(a, b, 33., 39.4, 'holz', [dict(u=l / 2, z=33.9, b=2.3, h=3.6, bogen='rund', fuell=None, tief=.5, fein=(5, 3)[st])])
                Q = B.lage(acht(6.2)[k], acht(6.2)[(k + 1) % 8])
                L = math.dist(acht(6.2)[k], acht(6.2)[(k + 1) % 8])
                klotz(B, Q, 0, L, 34., 34.1, -.05, .05, 'dunkel', 'u')
                for j in range(5 if st == 0 else 3):
                    u = L * j / (5 if st == 0 else 3)
                    klotz(B, Q, u - .05, u + .05, 33., 34., -.05, .05, 'dunkel', 'ou')
            else:
                B.q([P(0, 33., 0), P(l, 33., 0), P(l, 39.4, 0), P(0, 39.4, 0)], 'holz')
                B.q([P(l / 2 - 1.1, 34., .05), P(l / 2 + 1.1, 34., .05), P(l / 2 + 1.1, 38.3, .05), P(l / 2 - 1.1, 38.3, .05)], 'dunkel')
        if st < 2:                                             # Glocken in Reihen
            for i, (x, y) in enumerate(((-1.6, -1.2), (0, -1.6), (1.6, -1.2), (-1.6, 1.2), (0, 1.6), (1.6, 1.2), (0, 0))):
                N.dreh([(.62, 36.), (.45, 36.5), (.36, 37.), (0, 37.2)], 'dunkel', n=7 if st == 0 else 5, mitte=(x, y), zu=False)
            N.quader(-3.4, -.12, 37.2, 3.4, .12, 37.45, 'dunkel')
            N.flaeche(acht(5.3, 39.2)[::-1], 'dunkel')
        prof = ((5.3, 39.2), (5.35, 39.5), (4.7, 40.1), (3.9, 40.5), (3.6, 41.), (3.7, 41.8), (3.1, 42.7), (1.9, 43.3), (1.1, 43.6), (1.1, 44.3), (.9, 44.6), (.3, 45.2), (.08, 46.4))
        B.haut([acht(r, z) for r, z in (prof if st == 0 else prof[::2])], 'kupfer', 8)
        N.dreh([(0, 46.2), (.38, 46.5), (.38, 46.9), (0, 47.2)], 'gold', n=6 if st == 0 else 4, mitte=(0, 0), zu=False)
        stufe(M, st, N, (.06, .3, 1.2))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, name_lokal='Glockenspielturm', sicht=4000, grund=[w(*p) for p in rechteck(-X - .4, -Y - .4, X + .4, Y + .4)])


# ---------- Rathausturm ----------
def rathausturm(lib, aus):
    """Turm des Rathauses am Kranzlmarkt (nach Foto): weißer Schaft mit grauen Eckstreifen, vier Zifferblätter, Plattform mit Geländer, darauf achteckige Laterne mit grüner Haube. Steht im Blick vom Fluss vor der Festung; Umriss 7,1 x 6,2 m und 28 m Höhe aus der Karte"""
    lat, lon, nord = 47.800072, 13.04471, 17.
    M = Mal('rathausturm-salzburg', lib, aus, name='Rathausturm Salzburg', gross=1.2, atlas=(1024, 512, 256))
    M.foto('putz', 'plastered_wall', 3.4, einfarbig=True, hell=.72, farbe=(1.01, 1., .96), schmutz=.3, var=.08, streifen=.4, kante=0, dreck=(.22, .20, .18))
    M.foto('stein', 'plastered_wall', 3.4, einfarbig=True, hell=.34, farbe=(1.02, 1., .97), schmutz=.3, var=.1, streifen=.3, kante=0, dreck=(.14, .13, .12))
    M.foto('kupfer', 'eu_schar', 2.6, einfarbig=True, hell=.24, farbe=(.55, 1.2, .95), schmutz=.35, var=.14, streifen=.4, patina=.05, kante=0, dreck=(.05, .09, .08))
    M.farbton('glas', (.042, .046, .052), rau=.4, schmutz=.2, var=.2, streifen=.1, kante=0, dichte=1.)
    M.farbton('stab', (.40, .39, .36), rau=.7, schmutz=.2, var=.1, streifen=.1, kante=0, dichte=.5)
    M.farbton('dunkel', (.035, .032, .030), rau=.9, schmutz=.2, var=.15, streifen=.1, kante=0, dichte=.6)
    M.farbton('uhr', (.62, .60, .55), rau=.8, schmutz=.2, var=.1, streifen=.1, kante=0, dichte=1.)
    M.farbton('gold', (.72, .50, .13), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=1.5)
    X, Y, H = 3.1, 3.55, 28.
    ring = rechteck(-X, -Y, X, Y)
    for st in (0, 1, 2):
        B = Werk(M, 'rathausturm%d' % st, st)
        N = B.N
        acht = lambda r, z=None: [(r * math.cos(math.radians(22.5 + 45 * k)), r * math.sin(math.radians(22.5 + 45 * k))) + (() if z is None else (z,)) for k in range(8)]
        for i in range(4):
            a, b = ring[i], ring[(i + 1) % 4]
            l, m, P = math.dist(a, b), math.dist(a, b) / 2, B.lage(a, b)
            B.wand(a, b, H, 'putz', z0=-1.5, sockel=False)
            if st < 2:
                for u0, u1 in ((0, .55), (l - .55, l)):
                    B.q([P(u0, -1.5, .06), P(u1, -1.5, .06), P(u1, H - .5, .06), P(u0, H - .5, .06)], 'stein')
                for z in (3., 7.4, 11.6, 15.6, 19.4):
                    fensterfeld(B, P, m, z, .95, 1.7 if z > 3 else 2.2)
            uhr(B, P, m, 24.6, 1.35)
            klotz(B, P, -.35, l + .35, H - .55, H, 0, .35, 'stein', 'h')
            if st < 2:                                         # Geländer der Plattform
                for z in (H + .5, H + 1.):
                    klotz(B, P, -.2, l + .2, z, z + .07, .1, .2, 'dunkel', 'hu')
                for k in range(8 if st == 0 else 4):
                    u = l * k / (8 if st == 0 else 4)
                    klotz(B, P, u - .04, u + .04, H, H + 1., .1, .2, 'dunkel', 'lr')
                    B.q([P(u - .04, H, .2), P(u + .04, H, .2), P(u + .04, H + 1., .2), P(u - .04, H + 1., .2)], 'dunkel')
        N.flaeche([(x * 1.11, y * 1.1, H) for x, y in ring], 'stein')
        for k in range(8):                                     # Laterne
            a, b = acht(1.75)[k], acht(1.75)[(k + 1) % 8]
            P, m = B.lage(a, b), math.dist(a, b) / 2
            B.q([P(0, H, 0), P(2 * m, H, 0), P(2 * m, H + 3.9, 0), P(0, H + 3.9, 0)], 'putz')
            B.q([P(m - .32, H + 1.2, .04), P(m + .32, H + 1.2, .04), P(m + .32, H + 3., .04), P(m, H + 3.3, .04), P(m - .32, H + 3., .04)], 'dunkel')
        prof = ((2.15, H + 3.8), (2.1, H + 4.05), (1.35, H + 4.7), (.95, H + 5.5), (.62, H + 6.2), (.8, H + 6.6), (.78, H + 7.), (.3, H + 7.7), (.1, H + 9.2))
        B.haut([acht(r, z) for r, z in (prof if st == 0 else prof[::2])], 'kupfer', 8)
        N.quader(-.7, -.03, H + 9.3, .5, .03, H + 9.65, 'gold')
        stufe(M, st, N, (.05, .2, .8))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, name_lokal='Rathausturm Salzburg', sicht=3000, grund=[w(*p) for p in rechteck(-X - .3, -Y - .3, X + .3, Y + .3)])


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['salzburger_dom']):
        globals()[w](a[0], a[1])
