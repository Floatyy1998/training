# Marrakesch (Strecke marrakesch, Medina): Koutoubia-Moschee mit Minarett, Stände auf dem Jemaa el-Fna. Bab Agnaou und die Stadtmauer sieht man von der Strecke aus nie (693 und 308 m entfernt, hinter Häusern).
# Maße: Umrisse und Höhen aus OpenStreetMap, Gliederung an Fotos in S/iberia/ref abgegriffen (nur angesehen). Bausteine aus mark_lissabon.py. z = 0 Boden
# Aufruf: blender -b --factory-startup -P mark_marrakesch.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_bau import front, welt  # noqa: E402
from mark_lissabon import F, abschluss, rechteck, seite, tafel, zinnen  # noqa: E402
from typ_kirchen import Bau  # noqa: E402


# ---------- Koutoubia ----------
def koutoubia(lib, aus):
    """Almohadisches Minarett (um 1195), 12,6 x 13,6 m, Schaft bis 62 m, Laterne mit Rippenkuppel und drei Kupferkugeln, 77 m; südlich davon die Moschee mit 17 Dächern. Achsen der Moschee, nord -20,7; die Strecke wendet 3 bis 9 m östlich des Turms"""
    M = Mal('koutoubia-mosque', lib, aus, name='Koutoubia-Moschee', gross=1.5, orm=True, atlas=(2048, 1024, 512))
    M.foto('stein', 'castle_wall_slates', 3.2, einfarbig=True, hell=.33, farbe=(1.52, 1., .60), schmutz=.4, var=.16, streifen=.3, patina=.12, dreck=(.20, .12, .07))
    M.foto('glatt', 'sandstone_blocks_05', 2.2, einfarbig=True, hell=.38, farbe=(1.42, 1., .64), schmutz=.35, var=.1, streifen=.3, dreck=(.22, .14, .08))
    M.foto('lehm', 'plastered_wall', 3., einfarbig=True, hell=.27, farbe=(1.85, 1., .62), schmutz=.45, var=.12, streifen=.4, dreck=(.24, .12, .06))
    M.foto('ziegel', 'clay_roof_tiles_02', 2.5, einfarbig=True, hell=.12, farbe=(.72, 1., .62), schmutz=.35, var=.2, patina=.1)
    M.farbton('tuerkis', (.035, .25, .24), rau=.25, var=.25, schmutz=.2)
    M.farbton('fliese', (.55, .55, .48), rau=.3, var=.15)
    M.farbton('dunkel', (.018, .014, .011), rau=.9)
    M.farbton('holz', (.13, .06, .028), rau=.6, var=.15)
    M.farbton('kupfer', (.60, .36, .09), rau=.28, glanz=1.)

    def netze(st):
        B = Bau(M, 'kout%d' % st, st)
        N, X, Y = B.N, 6.3, 6.8

        def bogenband(a, b, m, z, r, dick, mat, v, n=12, zacken=0):
            """Hufeisenbogen als flaches Band auf der Wand, zacken: Vielpass"""
            P = B.lage(a, b)
            w = [math.radians(-28 + 236 * i / n) for i in range(n + 1)]
            q = lambda t, k: r * (1 + (.07 * abs(math.sin(zacken * t)) if zacken else 0)) + k
            for s, t in zip(w, w[1:]):
                N.flaeche([P(m + math.cos(s) * q(s, 0), z + math.sin(s) * q(s, 0), v), P(m + math.cos(s) * q(s, dick), z + math.sin(s) * q(s, dick), v), P(m + math.cos(t) * q(t, dick), z + math.sin(t) * q(t, dick), v), P(m + math.cos(t) * q(t, 0), z + math.sin(t) * q(t, 0), v)], mat)

        def fenster(a, b, m, z, w, h):
            """Schmales Bogenfenster mit Hufeisenkopf"""
            P = B.lage(a, b)
            r = w / 2
            k = [(m - r, z), (m + r, z), (m + r, z + h)] + [(m + 1.12 * r * math.cos(math.radians(g)), z + h + .35 * r + 1.12 * r * math.sin(math.radians(g))) for g in range(-10, 191, 25)] + [(m - r, z + h)]
            N.flaeche([P(u, q, .03) for u, q in k], 'dunkel')
            bogenband(a, b, m, z + h + .35 * r, 1.15 * r, .28, 'glatt', .06, 10)

        def feld(a, b, u0, u1, z0, z1, mat='glatt', t=.22):
            """Rechteckiger Rahmen um ein Blendfeld (alfiz)"""
            for q in ((u0, u1, z0, z0 + t), (u0, u1, z1 - t, z1), (u0, u0 + t, z0 + t, z1 - t), (u1 - t, u1, z0 + t, z1 - t)):
                B.kasten(a, b, *q, 0, .1, mat)

        for i, s in enumerate('senw'):
            a, b = seite(-X, -Y, X, Y, s)
            L = math.dist(a, b)
            N.wand(a, b, F, 58.6, 'stein', plan=M.plan((b[1] - a[1], a[0] - b[0], 0)))
            c = L / 2
            if st < 2:
                B.kasten(a, b, 0, L, 8.8, 9.1, 0, .12, 'glatt')
                B.kasten(a, b, 0, L, 55.4, 55.7, 0, .15, 'glatt')
                # Fliesenband unter den Zinnen: türkis mit hellen Sternfeldern
                B.kasten(a, b, .3, L - .3, 55.8, 58.0, 0, .08, 'tuerkis')
                n = 9 if st == 0 else 0
                for k in range(n):
                    u = .3 + (k + .5) * (L - .6) / n
                    P = B.lage(a, b)
                    N.flaeche([P(u, 56.15, .11), P(u + .45, 56.9, .11), P(u, 57.65, .11), P(u - .45, 56.9, .11)], 'fliese')
                B.kasten(a, b, 0, L, 58.1, 58.6, 0, .25, 'glatt')
            if st == 0:
                # von unten: Schlitzfenster, großes Vielpassfeld, Doppelfenster, Dreierfeld, Netzwerk aus verschränkten Bögen
                for d in (-1.7, 1.7):
                    fenster(a, b, c + d, 13.5, 1., 2.4)
                feld(a, b, c - 3.4, c + 3.4, 12.6, 19.)
                fenster(a, b, c, 24., 1.5, 3.)
                bogenband(a, b, c, 28., 2.5, .35, 'glatt', .1, 18, 6)
                feld(a, b, c - 3.5, c + 3.5, 22.8, 32.6)
                for d in (-1.5, 1.5):
                    fenster(a, b, c + d, 36., 1.25, 2.8)
                    bogenband(a, b, c + d, 39.2, 1.25, .25, 'glatt', .1, 14, 5)
                feld(a, b, c - 4., c + 4., 34.8, 42.4)
                w = (L - 2.2) / 5
                for k in range(5):
                    m = 1.1 + (k + .5) * w
                    fenster(a, b, m, 45.4, .85, 2.2) if k in (1, 2, 3) else None
                    bogenband(a, b, m, 48.6, w * .47, .22, 'glatt', .1, 10)
                    for z, q in ((50.3, .5), (51.9, 0), (53.4, .5)):
                        if m + q * w < L - .8:
                            bogenband(a, b, m + q * w, z, w * .46, .2, 'glatt', .08, 8)
                feld(a, b, .7, L - .7, 44., 55.1)
            elif st == 1:
                for z, h, w in ((13.5, 4., 3.8), (24., 5., 2.2), (36., 4., 4.), (45.4, 3.5, 6.)):
                    tafel(B, a, b, c, z, w * .7, h, 'dunkel', .03) if w < 3 else [tafel(B, a, b, c + d * w * .4, z, 1., h, 'dunkel', .03) for d in (-1, 1)]
            # Stufenzinnen
            if st == 0:
                n = 9
                for k in range(n):
                    u = (k + .5) * L / n
                    for w, z0, z1 in ((.55, 58.6, 59.5), (.36, 59.5, 60.3), (.17, 60.3, 61.1)):
                        B.kasten(a, b, u - w, u + w, z0, z1, -.45, 0, 'glatt', ohne='u')
            else:
                B.kasten(a, b, 0, L, 58.6, 60.2, -.45, 0, 'glatt', ohne='u')
            # Laterne
            a, b = seite(-3.4, -3.4, 3.4, 3.4, s)
            N.wand(a, b, 58.4, 68.4, 'stein', plan=M.plan((b[1] - a[1], a[0] - b[0], 0)))
            if st < 2:
                B.kasten(a, b, 0, 6.8, 66.6, 67.6, 0, .08, 'tuerkis')
                for d in (-1.35, 1.35):
                    tafel(B, a, b, 3.4 + d, 61., .9, 2.4, 'dunkel', .03)
                    if st == 0:
                        bogenband(a, b, 3.4 + d, 63.6, .85, .25, 'glatt', .06, 10, 5)
                if st == 0:
                    feld(a, b, .4, 6.4, 60.4, 66.3)
                    for k in range(5):
                        u = (k + .5) * 1.36
                        B.kasten(a, b, u - .4, u + .4, 68.4, 69., -.35, 0, 'glatt', ohne='u')
                        B.kasten(a, b, u - .2, u + .2, 69., 69.5, -.35, 0, 'glatt', ohne='u')
        for r, z in ((X, 58.6), (3.4, 68.4)):
            N.flaeche([(x, y, z) for x, y in rechteck(-r, -min(r, Y) if r < 5 else -Y, r, r if r < 5 else Y)], 'glatt')
        N.dreh([(2.5, 68.4), (2.6, 69.4), (2.35, 70.6), (1.5, 71.7), (.35, 72.3), (0, 72.35)], 'glatt', n=(16, 10, 6)[st], zu=False)
        N.dreh([(.09, 72.2), (.09, 72.9), (.55, 73.3), (.55, 73.7), (.09, 74.1), (.42, 74.4), (.42, 74.7), (.08, 75.), (.28, 75.3), (.28, 75.5), (.05, 75.7), (.04, 77.), (0, 77.)], 'kupfer', n=(12, 7, 4)[st], zu=False)
        # Moschee: Lehmputzmauer mit Zinnen und Hufeisentoren, 17 grün gedeckte Schiffe quer zur Rückwand
        x0, x1, y0, y1 = -79.2, 5.7, -52.4, -1.8
        for s in 'senw':
            a, b = seite(x0, y0, x1, y1, s)
            L = math.dist(a, b)
            n = max(2, round(L / 10.))
            front(B, a, b, F, 7.6, 'lehm', n, lambda i, u: dict(u=u, z=F, b=2.6, h=3.2 - F, bogen='rund', fuell='holz', tief=.5, gewaende='glatt', rahmen=.45, fein=5) if s in 'ew' or i % 3 == 1 else dict(u=u, z=3.6, b=1., h=1.6, bogen='rund', fuell='dunkel', tief=.4, fein=4), sockel=False)
            if st < 2:
                B.kasten(a, b, 0, L, 7.2, 7.6, 0, .18, 'glatt')
                for i in range(n + 1):
                    u = min(max(.6, i * L / n), L - .6)
                    B.kasten(a, b, u - .6, u + .6, F, 7.2, 0, .45, 'lehm', ohne='u', fase=.3)
            zinnen(B, a, b, 7.6, 'lehm', .8, .75, .9, .45)
        w = (x1 - x0 - 1.4) / 17
        for i in range(17):
            u0 = x0 + .7 + i * w
            f, e0, e1 = u0 + w / 2, y0 + .7, y1 - .7
            hoch = 2.9 if i == 8 else 2.
            N.schraeg([(u0, e1, 7.7), (u0, e0, 7.7), (f, e0 + 2.4, 7.7 + hoch), (f, e1 - 2.4, 7.7 + hoch)], 'ziegel')
            N.schraeg([(u0 + w, e0, 7.7), (u0 + w, e1, 7.7), (f, e1 - 2.4, 7.7 + hoch), (f, e0 + 2.4, 7.7 + hoch)], 'ziegel')
            N.schraeg([(u0, e0, 7.7), (u0 + w, e0, 7.7), (f, e0 + 2.4, 7.7 + hoch)], 'ziegel')
            N.schraeg([(u0 + w, e1, 7.7), (u0, e1, 7.7), (f, e1 - 2.4, 7.7 + hoch)], 'ziegel')
        N.quader(-5.2, y0 - 6., F, 0., y0, 7.6, 'lehm', ohne='un')
        N.quader(-73., y0 - 6., F, -9., y0, 7., 'lehm', ohne='un')
        for x in (-38.5, -58., -19.):                            # Kuppelbauten an der Gebetswand
            N.quader(x - 3.4, y0 - .5, 7.6, x + 3.4, y0 + 6.3, 11.4, 'lehm', ohne='u')
            for k in range(4):
                p = rechteck(x - 3.7, y0 - .8, x + 3.7, y0 + 6.6)
                N.schraeg([(*p[k], 11.4), (*p[(k + 1) % 4], 11.4), (x, y0 + 2.9, 14.)], 'ziegel')
        return [N]
    abschluss(M, netze, (.12, .5, 1.6))
    la, lo = 31.624087, -7.993281
    w = welt(la, lo, -20.7)
    M.fertig(la, lo, -20.7, name_lokal='جامع الكتبية', wikidata='Q1137533', sicht=6000, front=69., hoehe=465.3, grund=[w(*p) for p in ((-81, -62), (8, -62), (8, 9), (-9, 9), (-9, 1), (-81, 1))])


# ---------- Jemaa el-Fna ----------
# Saftstände der Karte: x, y, Länge, Tiefe, Drehung; Ursprung 31.62585, -7.98915, genordet. Stände näher als 4,5 m an der Strecke entfallen
STAENDE = [(-3, 70.2, 4.2, 5.4, -128), (1.5, 67.2, 4.4, 5, -123), (6.3, 64.3, 4.4, 4.2, -121), (10.8, 61.5, 4.6, 4.4, -129), (7.4, 56.3, 5, 4.1, -123), (15.6, 58.5, 4.7, 6, -128), (12.2, 53.6, 5.4, 5.4, -121), (-8.6, 57, 4.6, 5.1, -113), (-10.8, 52, 3.9, 4.6, -114), (-12.6, 47.4, 4.3, 4.6, -115), (-14.1, 42, 4.4, 5.2, -117), (-16, 37.8, 3.7, 5.2, -114), (-17.8, 33, 3.9, 5.2, -114), (-19.5, 27.9, 4.3, 4.7, -109), (-20.3, 22.7, 4.4, 5, -115), (-21.8, 18, 3.5, 3.8, -108), (-17.6, 16.8, 3.8, 4.1, -110), (-16.4, 21.4, 4.1, 3.2, -106), (-14.6, 25.6, 4.1, 5, -112), (-12.4, 30.4, 4.1, 5.2, -115), (-10.7, 34.8, 3.6, 4.9, -111), (-9.8, 39.3, 4.4, 3.6, -110), (-7.3, 44.1, 4.1, 4.6, -119), (-4.9, 47.7, 3.9, 4.8, -117), (-25, 48.2, 5.1, 4.3, -117), (-27.6, 42.4, 4.1, 4.8, -126), (-30.3, 37, 4.2, 4.5, -118), (-32.5, 32.7, 3.9, 4.9, -122), (-35, 28.8, 2.7, 4.6, -126), (-37.7, 24.8, 4, 4.3, -117)]
HOEHEN = [[466.8, 466.8, 468., 468., 469.2], [467.5, 467.5, 468., 468., 467.4], [468., 468., 468., 467.9, 467.], [468., 468., 467.8, 467.1, 467.7], [468., 468., 468.3, 468.3, 469.], [468.8, 469.4, 469.8, 469.8, 469.]]   # y -50 bis 75, x -50 bis 50, je 25 m

# Madrid2: Sonnenschirme der Händler auf den leeren Teilen des Platzes, mindestens 6 m neben der Strecke (nachgerechnet mit S/madrid2/platz.ts): x, y, Farbe
SCHIRME = [(12.5, 34, 'rot'), (18, 38.5, 'plane'), (23.5, 34.5, 'gruen'), (28.5, 39.5, 'plane'), (34.5, 33.5, 'blau'), (40.5, 37.5, 'plane'), (19.5, 43.5, 'blau'), (26, 46.5, 'rot'), (32.5, 44.5, 'gruen'), (22.5, 53, 'plane'), (29.5, 51.5, 'rot'), (46, 32, 'rot'),
           (-6, -24, 'plane'), (-13, -17, 'rot'), (-20, -10, 'gruen'), (-11, -8, 'plane'), (-3, -13, 'blau'), (-22, -21, 'plane'), (-29, -15, 'rot'), (2, -24, 'gruen'), (-1, -3, 'rot'), (-9, 2, 'plane'), (-29, -27, 'blau'), (-14, -28, 'gruen'), (4, -34, 'rot'), (-5, -34.5, 'plane')]


def boden(x, y):
    u, v = min(max((x + 50) / 25, 0), 3.999), min(max((y + 50) / 25, 0), 4.999)
    i, j = int(u), int(v)
    u, v = u - i, v - j
    h = HOEHEN
    return (h[j][i] * (1 - u) + h[j][i + 1] * u) * (1 - v) + (h[j + 1][i] * (1 - u) + h[j + 1][i + 1] * u) * v - 468.


def jemaa(lib, aus):
    """Saftstände auf ihren Plätzen aus der Karte und Garküchen mit weißen Planen auf der freien Mitte des Platzes. Genordet"""
    M = Mal('jemaa-el-fna', lib, aus, name='Jemaa el-Fna', gross=.8, orm=True, atlas=(2048, 1024, 512))
    M.foto('plane', 'plastered_wall', 2., einfarbig=True, hell=.60, farbe=(1.05, 1., .88), schmutz=.4, var=.08, streifen=.3, dreck=(.34, .30, .24))
    M.farbton('holz', (.20, .10, .045), rau=.6, var=.2, schmutz=.3)
    M.farbton('gruen', (.03, .14, .07), rau=.45, var=.1, schmutz=.25)
    M.farbton('gold', (.55, .35, .08), rau=.4, var=.1)
    M.farbton('metall', (.30, .30, .29), rau=.4)
    M.farbton('dunkel', (.025, .02, .016), rau=.9)
    M.farbton('orange', (.75, .22, .012), rau=.5, var=.25, dichte=2.)
    M.farbton('gelb', (.72, .44, .03), rau=.5, var=.2, dichte=2.)
    M.farbton('rot', (.42, .035, .02), rau=.6, var=.2, dichte=2.)
    M.farbton('blau', (.045, .12, .27), rau=.7, var=.15, schmutz=.35)                   # Madrid2
    M.farbton('kraut', (.08, .19, .03), rau=.7, var=.3, dichte=2.)
    M.farbton('licht', (.90, .80, .55), rau=.3)

    def netze(st):
        B = Bau(M, 'jemaa%d' % st, st)
        N = B.N
        r = zufall(28)

        def platte(p, mat):
            """Beidseitig sichtbare Fläche"""
            N.flaeche(p, mat)
            N.flaeche([(x, y, z - .02) for x, y, z in p[::-1]], mat)

        def plane(x0, y0, x1, y1, z0, z1, mat='plane'):
            """Planendach mit First entlang x und Volant ringsum"""
            m = (y0 + y1) / 2
            platte([(x0, y0, z0), (x1, y0, z0), (x1, m, z1), (x0, m, z1)], mat)
            platte([(x1, y1, z0), (x0, y1, z0), (x0, m, z1), (x1, m, z1)], mat)
            if st < 2:
                for s in 'senw':
                    a, b = seite(x0, y0, x1, y1, s)
                    P, L = B.lage(a, b), math.dist(a, b)
                    n = max(3, round(L / .8)) if st == 0 else 1
                    for i in range(n):
                        u0, u1 = L * i / n, L * (i + 1) / n
                        for v in (0, -.02):
                            q = [P(u0, z0 - .16, v), P((u0 + u1) / 2, z0 - .34, v), P(u1, z0 - .16, v), P(u1, z0, v), P(u0, z0, v)]
                            N.flaeche(q[::-1] if v else q, mat)

        def haufen(x, y, z, b, h, mat, lagen=3):
            """Aufgeschichtetes Obst: Pyramide aus Kugellagen"""
            if st == 0:
                k = .12
                for l in range(lagen):
                    e = b * (1 - l / lagen) / 2
                    n = max(1, int(e * 2 / (2 * k)))
                    for i in range(n):
                        px = x - e + (i + .5) * 2 * e / n
                        for py in (y - e * .55, y + e * .55) if l < lagen - 1 else (y,):
                            N.dreh([(0, z + l * h / lagen - .02), (k, z + l * h / lagen + k), (0, z + l * h / lagen + 2 * k)], mat, n=4, mitte=(px, py), zu=False)
            N.quader(x - b * .42, y - b * .24, z, x + b * .42, y + b * .24, z + h * .62, mat, ohne='u')

        def saftstand(L, T):
            """Hölzerner Wagen, vorn (-y) die Theke mit Orangen, geschwungenes Dach mit Zierblende"""
            x, y = L / 2, T / 2
            N.quader(-x + .15, -y + .3, F * .4, x - .15, y - .3, 1.05, 'gruen', ohne='u')
            N.quader(-x + .05, -y + .1, 1.05, x - .05, -y + 1.1, 1.13, 'holz')
            N.quader(-x + .2, y - .5, 1.05, x - .2, y - .35, 2.5, 'holz', ohne='u')
            for sx in (-1, 1):
                for sy in (-1, 1) if st < 2 else ():
                    N.quader(sx * (x - .2) - .05, sy * (y - .3) - .05, 0, sx * (x - .2) + .05, sy * (y - .3) + .05, 2.55, 'gold' if st == 0 else 'holz', ohne='uo')
            plane(-x, -y - .35, x, y, 2.6, 3.15)
            if st < 2:
                B.kasten((-x, -y - .3), (x, -y - .3), 0, L, 2.36, 2.6, 0, .05, 'gold')
                for i in range(4 if st == 0 else 2):
                    q = -x + .55 + i * (L - 1.1) / (3 if st == 0 else 1)
                    haufen(q, -y + .55, 1.13, .85, .5, ('orange', 'orange', 'gelb', 'orange')[i])
                B.kasten((-x + .15, -y + .3), (x - .15, -y + .3), .3, L - .6, .25, .85, 0, .03, 'gold')

        def garkueche(L, T, k):
            """Garküche: weiße Plane auf Stangen, Theke mit Auslage, Bänke, Lampen"""
            x, y = L / 2, T / 2
            plane(-x, -y, x, y, 2.7, 3.7, 'plane')
            for px in (-x + .1, 0, x - .1) if st == 0 else (-x + .1, x - .1) if st == 1 else ():
                for py in (-y + .1, y - .1):
                    N.quader(px - .035, py - .035, F * .3, px + .035, py + .035, 2.72, 'metall', ohne='uo')
            N.quader(-x + 1., -1.1, F * .3, x - 1., 1.1, .92, 'metall' if k % 2 else 'holz', ohne='u')
            N.quader(-x + .9, -1.2, .92, x - .9, 1.2, .98, 'plane')
            if st < 2:
                for i, mat in enumerate(('kraut', 'rot', 'orange', 'gelb')[:4 if st == 0 else 3]):
                    haufen(-x + 1.6 + i * (L - 3.2) / (3 if st == 0 else 2), 0, .98, 1., .42, mat, 2)
                for s in (-1, 1):
                    N.quader(-x + .7, s * 1.95 - .18, .4, x - .7, s * 1.95 + .18, .46, 'holz')
                    for px in (-x + 1., x - 1.) if st == 0 else ():
                        N.quader(px - .04, s * 1.95 - .14, F * .3, px + .04, s * 1.95 + .14, .4, 'holz', ohne='uo')
            if st == 0:
                for px in (-x * .55, 0, x * .55):
                    N.dreh([(.02, 3.), (.02, 2.5), (.09, 2.4), (.09, 2.3), (0, 2.22)][::-1], 'licht', n=6, mitte=(px, 0), zu=False)

        def schirm(k, mat):
            """Madrid2: verblichener Sonnenschirm, darunter Tisch oder Matte mit Ware, Körbe und Hocker"""
            n, R, z = (8, 8, 6)[st], 1.45 + .25 * (k % 3), 2.05 + .1 * (k % 2)
            N.dreh([(R, z), (R * .5, z + .34), (0, z + .52)] if st == 0 else [(R, z), (0, z + .5)], mat, n=n, zu=False)
            N.dreh([(0, z + .47), (R, z - .02)], mat, n=n, zu=False)
            if st == 2:
                return
            N.dreh([(R, z - .16), (R, z)], mat, n=n, zu=False)
            N.quader(-.03, -.03, F * .3, .03, .03, z + .45, 'metall' if k % 2 else 'holz', ohne='uo')
            if k % 3:                                            # Tisch mit Obst, Gebäck oder Gewürzen
                N.quader(-.95, -.45, .1, .95, .45, .74, 'holz' if k % 2 else 'plane', ohne='u')
                for i, ware in enumerate(('orange', 'gelb', 'kraut', 'rot')[k % 2:][:3 if st == 0 else 2]):
                    haufen(-.6 + i * (.6 if st == 0 else 1.1), 0, .74, .5, .3, ware, 1)
            else:                                                # Matte mit Körben
                N.quader(-1.2, -.8, F * .2, 1.2, .8, .05, 'rot' if mat != 'rot' else 'blau', ohne='u')
                for i in range(4 if st == 0 else 2):
                    q = -.8 + i * (.53 if st == 0 else 1.4)
                    N.dreh([(.14, .05), (.23, .3)], 'holz', n=6 if st == 0 else 4, mitte=(q, .25), zu=False)
                    N.quader(q - .15, .1, .2, q + .15, .4, .33, ('gelb', 'rot', 'kraut', 'orange')[i], ohne='u')
            for q in ((-.5, .95), (.45, 1.05)) if st == 0 else ():
                N.quader(q[0] - .17, q[1] - .17, F * .1, q[0] + .17, q[1] + .17, .4, 'holz', ohne='u')

        def setzen(x, y, w, fn):
            m = N.marke()
            fn()
            N.drehe(w, ab=m)
            N.schiebe(x, y, boden(x, y), ab=m)

        for x, y, L, T, w in STAENDE:                             # Theke zur Laufgasse: Nordostreihe nach außen, Innenreihe nach Osten, Westreihe zur Gasse
            quer = y > 53 and x > -4
            w, L, T = (148 if y > 58 else -32, T, L) if quer else (w + (180 if x < -24.5 or x > -18 and x + 17.6 > (y - 16.8) * .41 - 2 else 0), L, T)
            setzen(x, y, w, lambda: saftstand(L, T))
        for i, x in enumerate((14., 25., 36., 47.)):
            for j, y in enumerate((21., 11., 1., -9., -19.)):
                setzen(x + float(r.uniform(-.8, .8)), y + float(r.uniform(-.8, .8)), 8. + float(r.uniform(-4, 4)), lambda: garkueche(8. + (i + j) % 2, 5.4, i + j))
        for k, (x, y, mat) in enumerate(SCHIRME):
            setzen(x, y, 40. * k % 180 + 10, lambda: schirm(k, mat))
        return [N]
    abschluss(M, netze, (.03, .12, .5))
    la, lo = 31.62585, -7.98915
    w = welt(la, lo, 0.)

    def eck(x, y, L, T, g, rand=.4):
        c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
        return [w(x + u * c - v * s, y + u * s + v * c) for u, v in rechteck(-L / 2 - rand, -T / 2 - rand, L / 2 + rand, T / 2 + rand)]
    nah = [(-6.3, 66.1, 4.1, 5.2, -127), (-1.9, 62.7, 4.8, 4.4, -127), (3.3, 59, 5, 4.6, -124), (-2.7, 53.3, 4.3, 4.5, -121)]
    M.fertig(la, lo, 0., name_lokal='جامع الفناء', wikidata='Q739099', sicht=1200, hoehe=468., grund=[w(*p) for p in rechteck(8, -24, 53, 26)], weg=[eck(*q) for q in STAENDE + nah])


if __name__ == '__main__':
    a = argumente()
    for name in (a[2].split(',') if len(a) > 2 else ['koutoubia', 'jemaa']):
        globals()[name](a[0], a[1])
