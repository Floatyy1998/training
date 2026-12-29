# London: Elizabeth Tower (Big Ben). Maße aus der Karte (Grundriss, 96 m) und aus Fotos (S/mark/europa/ref/bigben): Schaft in fünf Geschossen, Kragbögen, Uhrgeschoss, Glockenarkade, Eisendach, vergoldete Laterne, Spitze.
# Feinzeichnung aus den eigenen Kacheln eu_perp (Blendmaßwerk mit Schlitzfenstern) und eu_uhr (Zifferblatt), beide in mark_kacheln_europa.py. Die Inschrift unter dem Zifferblatt ist nur ein Goldband.
# Aufruf: blender -b --factory-startup -P mark_london.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, bogenlinie, weltpunkt  # noqa: E402
from mark_dresden import boden, stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402

RICHTUNG = [(0, -1), (1, 0), (0, 1), (-1, 0)]


def seite(k, c=(0., 0.)):
    """P(u, z, w) einer Seite eines quadratischen Turms: u von der Mitte aus nach rechts (von außen gesehen), w Abstand von der Turmachse"""
    d = RICHTUNG[k]
    t = (-d[1], d[0])
    return lambda u, z, w: (c[0] + d[0] * w + t[0] * u, c[1] + d[1] * w + t[1] * u, z)


def mantel(B, prof, mat, c=(0., 0.), eck=0.):
    """Quadratischer Ring aus einem Profil [(halbe Breite, Höhe), ...] von unten nach oben; eck: gekappte Ecken"""
    for k in range(4):
        P = seite(k, c)
        for (w0, z0), (w1, z1) in zip(prof, prof[1:]):
            B.q([P(-w0 + eck, z0, w0), P(w0 - eck, z0, w0), P(w1 - eck, z1, w1), P(-w1 + eck, z1, w1)], mat)
            if eck:
                Q = seite((k + 1) % 4, c)
                B.q([P(w0 - eck, z0, w0), Q(-w0 + eck, z0, w0), Q(-w1 + eck, z1, w1), P(w1 - eck, z1, w1)], mat)


def tafel(B, P, u0, u1, z0, z1, w, t, mat='perp', plan=-1):
    """Rechteck mit eigenem Ausschnitt t = (u0, u1, v0, v1) der Kachel"""
    B.q([P(u0, z0, w), P(u1, z0, w), P(u1, z1, w), P(u0, z1, w)], mat, [(t[0], t[2]), (t[1], t[2]), (t[1], t[3]), (t[0], t[3])], plan=plan)


def nadel(B, x, y, z0, zs, z1, r, mat, n=4, knauf=True):
    """Schlankes Türmchen: Schaft, Kragen, Spitze"""
    pr = [(r, z0), (r, zs), (r * 1.7, zs + r), (r * 1.7, zs + r * 1.6), (r * .8, zs + r * 2.2), (0, z1)] if knauf and B.st == 0 else [(r, z0), (r, zs), (0, z1)]
    B.N.dreh(pr, mat, n=n, mitte=(x, y), zu=False)


def spitzboegen(B, P, us, w, zs, zo, br, tief, mat, dunkel=None):
    """Bogenreihe zwischen den Achsen us in der Ebene w: Zwickel über spitzbogigen Öffnungen der halben Breite br, Kämpfer zs, Oberkante zo; Pfeiler dazwischen macht der Aufrufer"""
    bo = bogenlinie(br, .87, 3 if B.st == 0 else 2)
    for a, b in zip(us, us[1:]):
        m = (a + b) / 2
        l = [(m + x, zs + y) for x, y in bo]
        r = [(m - x, zs + y) for x, y in bo[::-1]]
        B.q([P(a, zs, w), *[P(*p, w) for p in l], P(m, zo, w), P(a, zo, w)], mat)
        B.q([*[P(*p, w) for p in r], P(b, zs, w), P(b, zo, w), P(m, zo, w)], mat)
        if tief:
            g = l + r[1:]
            for p, q in zip(g, g[1:]):
                B.q([P(*p, w), P(*p, w - tief), P(*q, w - tief), P(*q, w)], mat)


def elizabeth(B):
    st, q, N = B.st, B.q, B.N
    W, FE = 6.4, 3.9                                              # halbe Schaftbreite, halbe Breite des Fensterfelds
    nah, fein = st < 2, st == 0                                   # die mittlere Stufe zeigt der Prüfstand schon ab 60 m: sie behält Kragbögen, Goldsäulen, Schilde und Gauben
    pl = [B.M.plan((d[0], d[1], 0.)) for d in RICHTUNG]
    GS = [7. + 8.3 * i for i in range(6)]
    # ---- Fuß ----
    if st < 2:
        mantel(B, [(7.15, -1.5), (7.15, .9), (7., 1.15), (6.9, 1.15)], 'stein', eck=.5)
        mantel(B, [(6.9, 6.35), (6.98, 6.45), (6.98, 6.7), (6.45, 7.15)], 'stein', eck=.5)
    for k in range(4):
        P = seite(k)
        Q = seite((k + 1) % 4)
        if st == 2:
            q([P(-6.95, -1.5, 6.95), P(6.95, -1.5, 6.95), P(W, 7., W), P(-W, 7., W)], 'stein', plan=pl[k])
            for i in range(5):
                tafel(B, P, -W, W, GS[i], GS[i + 1], W, (-.24, .99, 0, .8), plan=pl[k])
            q([P(-W, 48.5, W), P(W, 48.5, W), P(6.9, 49., 6.9), P(-6.9, 49., 6.9)], 'stein')
            tafel(B, P, -6.8, 6.8, 49., 51.4, 6.8, (.05, 1.36, .8, 1.), plan=pl[k])
            q([P(-6.8, 51.4, 6.8), P(6.8, 51.4, 6.8), P(6.8, 62.2, 6.8), P(-6.8, 62.2, 6.8)], 'stein', plan=pl[k])
            tafel(B, P, -4.45, 4.45, 51.5, 60.4, 6.9, (0, 1, 0, 1), 'uhr', plan=pl[k])
            q([P(-5.7, 61.8, 5.7), P(5.7, 61.8, 5.7), P(5.7, 65.6, 5.7), P(-5.7, 65.6, 5.7)], 'stein', plan=pl[k])
            q([P(-4.6, 62.2, 5.75), P(4.6, 62.2, 5.75), P(4.6, 65.1, 5.75), P(-4.6, 65.1, 5.75)], 'dunkel', plan=pl[k])
            continue
        # Fuß: Felder ohne Fries
        tafel(B, P, -FE, FE, 1.15, 6.35, 6.72, (0, .75, .15, .645), plan=pl[k])
        for s in (-1, 1):
            a, b = sorted((s * FE, s * 6.4))
            tafel(B, P, a, b, 1.15, 6.35, 6.9, (.75, .99, .15, .645), plan=pl[k])
            q([P(s * FE, 1.15, 6.72), P(s * FE, 1.15, 6.9), P(s * FE, 6.35, 6.9), P(s * FE, 6.35, 6.72)][::s], 'stein')
        q([P(6.4, 1.15, 6.9), Q(-6.4, 1.15, 6.9), Q(-6.4, 6.35, 6.9), P(6.4, 6.35, 6.9)], 'stein')
        q([P(-FE, 6.35, 6.9), P(FE, 6.35, 6.9), P(FE, 6.35, 6.7), P(-FE, 6.35, 6.7)][::-1], 'stein')
        # ---- Schaft ----
        T, E = 6.12, .42                                          # Ebene des Fensterfelds, Kappung der Ecken
        for i in range(5):
            z0, z1 = GS[i], GS[i + 1]
            tafel(B, P, -FE, FE, z0, z1, T, (0, .75, 0, .8), plan=pl[k])
            for s in (-1, 1):
                a, b = sorted((s * FE, s * (W - E)))
                tafel(B, P, a, b, z0, z1, W, (.75, .952, 0, .8), plan=pl[k])
            q([P(W - E, z0, W), Q(-W + E, z0, W), Q(-W + E, z1, W), P(W - E, z1, W)], 'stein')
            if fein:
                for j in range(1, 6):                             # Dienste zwischen den Bahnen
                    u, r, v = -FE + 1.3 * j, .17 if j == 3 else .10, T + (.26 if j == 3 else .14)
                    a, b, c = (u - r, T), (u, v), (u + r, T)
                    for (ua, wa), (ub, wb) in ((a, b), (b, c)):
                        q([P(ua, z0, wa), P(ub, z0, wb), P(ub, z1 - 1.6, wb), P(ua, z1 - 1.6, wa)], 'stein')
        for s in (-1, 1):
            q([P(s * FE, GS[0], T), P(s * FE, GS[0], W), P(s * FE, 49., W), P(s * FE, 49., T)][::s], 'stein')
        # Kragbögen über dem Schaft, zweite Bogenreihe unter der Uhr
        us = [-FE + 1.3 * j for j in range(7)]
        for zs, zo, w, wi in ((47.05, 48.5, 6.62, T), (50.25, 51.4, 6.78, 6.25)):
            if nah:
                spitzboegen(B, P, us, w, zs, zo, .50, w - wi - .05, 'stein')
                for u in us:                                      # Kragsteine
                    f = [(wi - .02, zs - 1.75), (wi + .16, zs - 1.55), (wi + .2, zs - .8), (w, zs - .25), (w, zs)]
                    for (wa, za), (wb, zb) in zip(f, f[1:]):
                        q([P(u - .15, za, wa), P(u + .15, za, wa), P(u + .15, zb, wb), P(u - .15, zb, wb)], 'stein')
                    for s in (-1, 1):
                        q([P(u + s * .15, z, x) for x, z in f + [(wi - .02, zs)]][::-s], 'stein')
            else:
                tafel(B, P, -FE, FE, zs - .5, zo, w, (0, .75, .8, 1.), plan=pl[k])
                q([P(-FE, zs - 1.7, wi), P(FE, zs - 1.7, wi), P(FE, zs - .5, w), P(-FE, zs - .5, w)], 'stein')
        # Uhrgeschoss
        U, UF = 6.78, 4.5
        q([P(-FE, 49., 6.25), P(FE, 49., 6.25), P(FE, 51.4, 6.25), P(-FE, 51.4, 6.25)], 'altstein', plan=pl[k])
        for s in (-1, 1):
            a, b = sorted((s * FE, s * (U - .4)))
            tafel(B, P, a, b, 49., 51.4, U, (.02, .26, .8, 1.), plan=pl[k])
            q([P(s * FE, 49., 6.25), P(s * FE, 49., U), P(s * FE, 50.25, U), P(s * FE, 50.25, 6.25)][::s], 'stein')
            a, b = sorted((s * UF, s * (U - .4)))
            tafel(B, P, a, b, 51.4, 61.3, U, (.765, .985, .03, .8), plan=pl[k])
        q([P(U - .4, 49., U), Q(-U + .4, 49., U), Q(-U + .4, 61.3, U), P(U - .4, 61.3, U)], 'stein')
        q([P(-UF, 60.4, U), P(UF, 60.4, U), P(UF, 61.3, U), P(-UF, 61.3, U)], 'schildgrund', plan=pl[k])
        klotz(B, P, -UF, UF, 51.42, 51.98, U, U + .10, 'goldmatt', 'h' if nah else 'hsu')
        tafel(B, P, -UF, UF, 51.98, 60.4, U - .02, (0., 1., .0270, .9730), 'uhr', plan=pl[k])
        if nah:                                                   # Goldring um das Zifferblatt
            n, m = 40 if fein else 20, (0., 56.19)
            ring = lambda r, w, i: P(m[0] + r * math.sin(math.tau * i / n), m[1] - r * math.cos(math.tau * i / n), w)
            for i in range(n):
                for (r0, w0), (r1, w1) in (((3.70, U), (3.62, U + .20)), ((3.62, U + .20), (3.44, U + .20)), ((3.44, U + .20), (3.40, U))):
                    q([ring(r0, w0, i), ring(r0, w0, i + 1), ring(r1, w1, i + 1), ring(r1, w1, i)], 'gold')
            for s in (-1, 1):                                     # Goldsäulen mit Krone
                x, y, _ = P(s * (UF + .22), 0, U + .08)
                N.dreh([(.10, 50.9), (.24, 51.3), (.17, 51.5), (.17, 56.), (.23, 56.1), (.17, 56.2), (.17, 61.2), (.24, 61.35), (.17, 61.5), (.17, 63.1), (.36, 63.45), (.30, 63.8), (.08, 63.95), (.05, 64.6), (0, 64.9)], 'gold', n=6, mitte=(x, y), zu=False)
            for j in range(6):                                    # Schilde mit dem Georgskreuz
                u, z, v = (j - 2.5) * 1.42, 60.85, U + .05
                q([P(u - .27, z + .32, v), P(u - .27, z - .05, v), P(u, z - .36, v), P(u + .27, z - .05, v), P(u + .27, z + .32, v)], 'weiss')
                q([P(u - .05, z - .30, v + .01), P(u + .05, z - .30, v + .01), P(u + .05, z + .32, v + .01), P(u - .05, z + .32, v + .01)], 'rot')
                q([P(u - .27, z + .04, v + .012), P(u + .27, z + .04, v + .012), P(u + .27, z + .14, v + .012), P(u - .27, z + .14, v + .012)], 'rot')
        else:
            q([P(-UF, 60.6, U + .02), P(UF, 60.6, U + .02), P(UF, 61.1, U + .02), P(-UF, 61.1, U + .02)], 'weiss')
        # Brüstung mit Zacken, Kugeln darauf
        v, n = 6.86, 6
        for j in range(n):
            u0, u1 = -UF + 2 * UF * j / n, -UF + 2 * UF * (j + 1) / n
            m = (u0 + u1) / 2
            q([P(u0, 61.45, v), P(u1, 61.45, v), P(u1, 62.35, v), P(m, 62.75, v), P(u0, 62.35, v)], 'bruestung', [(j, 0), (j + 1, 0), (j + 1, .82), (j + .5, 1.), (j, .82)])
            if nah:
                klotz(B, P, m - .045, m + .045, 62.7, 63.05, v - .045, v + .045, 'gold', 'uh')
                x, y, _ = P(m, 0, v)
                N.dreh([(0, 63.0), (.13, 63.16), (0, 63.45)], 'gold', n=4, mitte=(x, y), zu=False)
        for s in (-1, 1):
            a, b = sorted((s * UF, s * 6.8))
            q([P(a, 61.45, v), P(b, 61.45, v), P(b, 62.35, v), P(a, 62.35, v)], 'bruestung', [(0, 0), (2, 0), (2, 1), (0, 1)])
        # ---- Glockenarkade ----
        G, us = 5.72, [-4.62 + 1.32 * j for j in range(8)]
        q([P(-5., 61.4, G - 1.), P(5., 61.4, G - 1.), P(5., 65.5, G - 1.), P(-5., 65.5, G - 1.)], 'dunkel')
        for s in (-1, 1):
            a, b = sorted((s * 4.62, s * G))
            tafel(B, P, a, b, 61.3, 65.5, G, (.76, .87, .1, .5), plan=pl[k])
        if nah:
            spitzboegen(B, P, us, G, 64.05, 65.5, .50, .5, 'stein')
            for u in us:
                r = .16 if abs(u) < 4.6 else .16
                f = [(u - r, G - .5), (u - r, G - .12), (u - r * .4, G + .10), (u + r * .4, G + .10), (u + r, G - .12), (u + r, G - .5)]
                for (ua, wa), (ub, wb) in zip(f, f[1:]):
                    q([P(ua, 61.3, wa), P(ub, 61.3, wb), P(ub, 64.1, wb), P(ua, 64.1, wa)], 'stein')
            for a, b in zip(us, us[1:]) if fein else ():          # Nasen im Bogen
                m = (a + b) / 2
                for s in (-1, 1):
                    q([P(m + s * .50, 63.95, G - .2), P(m + s * .13, 64.22, G - .2), P(m + s * .40, 64.55, G - .2)][::-s], 'stein')
        else:
            q([P(-4.62, 61.3, G), P(4.62, 61.3, G), P(4.62, 65.5, G), P(-4.62, 65.5, G)], 'stein', plan=pl[k])
            for a, b in zip(us, us[1:]):
                q([P(a + .2, 61.5, G + .04), P(b - .2, 61.5, G + .04), P(b - .2, 64.2, G + .04), P((a + b) / 2, 64.95, G + .04), P(a + .2, 64.2, G + .04)], 'dunkel')
        # Strebetürmchen an den Ecken der Brüstung
        x, y, _ = P(6.45, 0, 6.45)
        nadel(B, x, y, 61.2, 64.3, 66.4, .24, 'stein')
        if nah:
            q([P(5.6, 63.4, 5.62), P(6.4, 62.6, 6.42), P(6.4, 63.0, 6.42), P(5.6, 63.9, 5.62)], 'stein')
            q([P(5.6, 63.9, 5.60), P(6.4, 63.0, 6.40), P(6.4, 62.6, 6.40), P(5.6, 63.4, 5.60)], 'stein')
            X, Y, _ = P(6.9, 0, 6.9)                              # Wasserspeier
            n = (X / abs(X) * .707, Y / abs(Y) * .707)
            for z in (61.35, 51.3, 48.9):
                p = lambda l, b, h: (X + n[0] * l - n[1] * b, Y + n[1] * l + n[0] * b, z + h)
                q([p(-.3, -.14, .15), p(-.3, .14, .15), p(.55, 0, .20)][::-1], 'stein')
                q([p(-.3, .14, .15), p(-.3, 0, -.2), p(.55, 0, .20)][::-1], 'stein')
                q([p(-.3, 0, -.2), p(-.3, -.14, .15), p(.55, 0, .20)][::-1], 'stein')
        # ---- Dach: Zierkamm, Gauben ----
        K = 6.12
        q([P(-K, 66.45, K), P(K, 66.45, K), P(K, 67.2, K), P(-K, 67.2, K)], 'eisenkamm', [(0, 0), (16, 0), (16, 1), (0, 1)])
        dach = lambda z: 5.75 - (z - 66.4) * (2.62 / 6.3)          # halbe Breite des Eisendachs in der Höhe z
        for reihe, (z, us) in enumerate(((67.35, (-3.45, -1.15, 1.15, 3.45)), (69.75, (-2.1, 0., 2.1)))):
            for u in us:
                b, h, g, w = .30, .95, .62, dach(z) + .22
                q([P(u - b, z, w), P(u + b, z, w), P(u + b, z + h, w), P(u, z + h + g, w), P(u - b, z + h, w)], 'gold' if nah else 'dunkel')
                if not nah:
                    continue
                if not fein:                                      # ohne Dach und Knauf
                    q([P(u - b * .62, z + .12, w + .02), P(u + b * .62, z + .12, w + .02), P(u + b * .62, z + h, w + .02), P(u, z + h + .3, w + .02), P(u - b * .62, z + h, w + .02)], 'dunkel')
                    continue
                q([P(u - b * .62, z + .12, w + .02), P(u + b * .62, z + .12, w + .02), P(u + b * .62, z + h, w + .02), P(u, z + h + .3, w + .02), P(u - b * .62, z + h, w + .02)], 'dunkel')
                for s in (-1, 1):
                    f = [P(u + s * b, z, w), P(u + s * b, z, dach(z) - .1), P(u + s * b, z + h, dach(z + h) - .1), P(u + s * b, z + h, w)]
                    q(f if s > 0 else f[::-1], 'eisen')
                    f = [P(u + s * (b + .1), z + h - .1, w + .1), P(u + s * (b + .1), z + h - .1, dach(z + h) - .1), P(u, z + h + g + .1, dach(z + h + g) - .1), P(u, z + h + g + .1, w + .1)]
                    q(f, 'eisen')
                    q(f[::-1], 'eisen')
                x, y, _ = P(u, 0, w + .05)
                N.dreh([(.05, z + h + g), (.10, z + h + g + .2), (0, z + h + g + .5)], 'gold', n=4, mitte=(x, y), zu=False)
        x, y, _ = P(5.95, 0, 5.95)                                 # Goldstangen mit Blattkreuz
        N.dreh([(.13, 66.3), (.13, 68.2), (.05, 68.4), (.05, 71.2), (0, 71.5)] if nah else [(.13, 66.3), (0, 71.4)], 'gold', n=4, mitte=(x, y), zu=False)
        if nah:
            for d in ((1, 0), (0, 1)):
                e = lambda a, z: (x + d[0] * a, y + d[1] * a, z)
                f = [e(-.42, 70.3), e(0, 69.9), e(.42, 70.3), e(.30, 70.55), e(0, 70.3), e(-.30, 70.55)]
                q(f, 'gold')
                q(f[::-1], 'gold')
        # ---- Laterne ----
        L, us = 2.62, [-2.25 + .75 * j for j in range(7)]
        q([P(-3.45, 72.98, 3.45), P(3.45, 72.98, 3.45), P(3.45, 73.75, 3.45), P(-3.45, 73.75, 3.45)], 'goldkamm', [(0, 0), (9, 0), (9, 1), (0, 1)])
        q([P(-2.2, 72.9, 2.15), P(2.2, 72.9, 2.15), P(2.2, 77., 2.15), P(-2.2, 77., 2.15)], 'dunkel')
        if nah:
            spitzboegen(B, P, us, L, 75.6, 76.9, .27, .25, 'gold')
            for u in us:
                klotz(B, P, u - .085, u + .085, 72.9, 75.65, L - .25, L + .06, 'gold', 'ouh')
        else:
            q([P(-2.3, 72.9, L), P(2.3, 72.9, L), P(2.3, 77., L), P(-2.3, 77., L)], 'gold', plan=pl[k])
            for a, b in zip(us, us[1:]):
                q([P(a + .13, 73.1, L + .03), P(b - .13, 73.1, L + .03), P(b - .13, 76.1, L + .03), P(a + .13, 76.1, L + .03)], 'dunkel')
        x, y, _ = P(3.2, 0, 3.2)
        nadel(B, x, y, 72.9, 76.6, 77.9, .13, 'gold')
        if nah:
            klotz(B, P, 2.22, L + .05, 72.9, 76.95, L - .4, L + .05, 'gold', 'ouh')
            q([P(L + .05, 72.9, L + .05), P(L + .05, 72.9, L - .4), P(L + .05, 76.95, L - .4), P(L + .05, 76.95, L + .05)], 'gold')
            klotz(B, P, -L - .05, -2.22, 72.9, 76.95, L - .4, L + .05, 'gold', 'ouh')
        x, y, _ = P(3.02, 0, 3.02)
        nadel(B, x, y, 77.4, 80.2, 82.6, .09, 'gold', knauf=False)
        q([P(-3.12, 77.72, 3.12), P(3.12, 77.72, 3.12), P(3.12, 78.3, 3.12), P(-3.12, 78.3, 3.12)], 'eisenkamm', [(0, 0), (10, 0), (10, 1), (0, 1)])
        # Wappenschilde auf dem Goldband
        if nah:
            for z, w, n, t in ((65.98, 6.10, 9, 1.24), (77.32, 3.12, 5, 1.08)):
                for j in range(n):
                    u = (j - (n - 1) / 2) * t
                    q([P(u - .2, z - .05, w), P(u, z - .27, w), P(u + .2, z - .05, w), P(u + .2, z + .24, w), P(u - .2, z + .24, w)], ('gruen', 'rot', 'gruen')[j % 3])
        # Gauben der Spitze
        helm = lambda z: spitz(z)
        if fein:
            for z, us in ((79.1, (-1.3, 0., 1.3)), (81.1, (-.65, .65)), (83.2, (0.,)), (85.4, (0.,))):
                for u in us:
                    b, h, w = .17, .42, helm(z) + .14
                    q([P(u - b, z, w), P(u + b, z, w), P(u + b, z + h, w), P(u, z + h + .38, w), P(u - b, z + h, w)], 'gold')
                    q([P(u - b * .55, z + .06, w + .015), P(u + b * .55, z + .06, w + .015), P(u, z + h + .12, w + .015)], 'dunkel')
                    for s in (-1, 1):
                        f = [P(u + s * b, z, w), P(u + s * b, z, helm(z) - .1), P(u, z + h + .38, helm(z + h + .4) - .1), P(u, z + h + .38, w)]
                        q(f if s > 0 else f[::-1], 'eisen')
    # ---- umlaufende Gesimse ----
    if st < 2:
        for z in GS[1:5]:
            mantel(B, [(6.42, z - .22), (6.56, z - .12), (6.56, z + .04), (6.42, z + .16)] if nah else [(6.42, z - .2), (6.56, z), (6.42, z + .16)], 'stein', eck=.42)
            if nah:
                mantel(B, [(6.41, z - 1.72), (6.50, z - 1.62), (6.41, z - 1.50)], 'stein', eck=.42)
        mantel(B, [(6.2, 48.49), (6.6, 48.5), (6.95, 48.72), (6.95, 48.92), (6.8, 49.05)] if nah else [(6.2, 48.49), (6.6, 48.5), (6.95, 48.8), (6.8, 49.05)], 'stein', eck=.4)
        mantel(B, [(6.78, 51.12), (6.90, 51.22), (6.90, 51.36), (6.78, 51.44)], 'stein', eck=.4)
        mantel(B, [(6.78, 61.2), (7.0, 61.34), (7.0, 61.46), (5.7, 61.5)], 'stein', eck=.4)
        mantel(B, [(5.72, 65.4), (5.95, 65.55), (6.08, 65.75), (6.08, 66.25)], 'goldmatt')
        mantel(B, [(6.08, 66.25), (6.24, 66.32), (6.24, 66.45), (5.75, 66.45)], 'eisen')
        mantel(B, [(3.1, 72.5), (3.35, 72.62), (3.52, 72.85), (3.52, 72.98), (2.2, 73.)], 'goldmatt')
        mantel(B, [(2.67, 76.9), (2.85, 77.), (3.1, 77.1), (3.1, 77.55)], 'goldmatt')
        mantel(B, [(3.1, 77.55), (3.2, 77.6), (3.2, 77.72), (2.7, 77.75)], 'eisen')
    else:
        mantel(B, [(6.95, 62.2), (5.7, 62.25)], 'stein')
        mantel(B, [(5.7, 65.5), (6.2, 65.7), (6.2, 66.6), (5.75, 66.6)], 'goldmatt')
        mantel(B, [(2.62, 72.7), (2.62, 77.), ], 'laterne')
        mantel(B, [(3.1, 72.5), (3.4, 72.9), (2.62, 73.)], 'goldmatt')
        mantel(B, [(2.62, 76.9), (3.15, 77.1), (3.15, 77.7), (2.8, 77.75)], 'goldmatt')
    # ---- Eisendach und Spitze ----
    dp = [(5.75, 66.4), (4.42, 69.5), (3.13, 72.7)]
    sp = SPITZE if nah else [SPITZE[0], SPITZE[2], SPITZE[-1]]
    for prof in (dp, sp):
        for (w0, z0), (w1, z1) in zip(prof, prof[1:]):
            for k in range(4):
                P = seite(k)
                N.schraeg([P(-w0, z0, w0), P(w0, z0, w0), P(w1, z1, w1), P(-w1, z1, w1)], 'eisen')
    if fein:                                                       # vergoldete Grate mit Krabben
        for prof, m in ((dp, 8), (SPITZE, 22)):
            for k in range(4):
                P = seite(k)
                D = lambda w, z, a=0.: P(w + a, z, w + a)
                for (w0, z0), (w1, z1) in zip(prof, prof[1:]):
                    l = [P(w0 - .10, z0, w0 + .03), D(w0, z0, .07), D(w1, z1, .07), P(w1 - .10, z1, w1 + .03)]
                    q(l, 'gold')
                    Q = seite((k + 1) % 4)
                    q([D(w0, z0, .07), Q(-w0 + .10, z0, w0 + .03), Q(-w1 + .10, z1, w1 + .03), D(w1, z1, .07)], 'gold')
                    a = max(2, round((z1 - z0) / .75))
                    h = .30 if prof is dp else .20
                    q([D(w0, z0, .02), D(w1, z1, .02), D(w1, z1, .02 + h), D(w0, z0, .02 + h)], 'goldkrabbe', [(0, .3), (a, .3), (a, .7), (0, .7)])
    # ---- Bekrönung ----
    if st < 2:
        N.dreh([(.33, 90.2), (.36, 90.6), (.78, 91.1), (.80, 91.3), (.30, 91.45), (.16, 91.8), (.14, 92.6), (.42, 92.95), (.42, 93.2), (.12, 93.5), (.07, 94.9), (.2, 95.1), (0, 95.35)] if nah else [(.33, 90.2), (.8, 91.2), (.16, 91.6), (.4, 93.), (.1, 93.5), (0, 96.)], 'gold', n=8 if nah else 5, zu=False)
        if nah:
            for d in ((1, 0), (0, 1)):
                e = lambda a, z: (d[0] * a, d[1] * a, z)
                for f in ([e(-.07, 95.2), e(.07, 95.2), e(.05, 96.3), e(-.05, 96.3)], [e(-.45, 95.55), e(.45, 95.55), e(.45, 95.72), e(-.45, 95.72)],
                          [e(-.75, 92.2), e(0, 92.0), e(.75, 92.2), e(.95, 92.8), e(.7, 92.5), e(0, 92.3), e(-.7, 92.5), e(-.95, 92.8)]):
                    q(f, 'gold')
                    q(f[::-1], 'gold')
    else:
        N.dreh([(.42, 90.2), (.5, 91.4), (0, 96.2)], 'gold', n=4, zu=False)


SPITZE = [(2.85, 77.6), (2.42, 78.9), (1.98, 80.6), (1.50, 83.2), (.95, 86.8), (.33, 90.6)]


def spitz(z):
    """Halbe Breite der Turmspitze in der Höhe z"""
    for (w0, z0), (w1, z1) in zip(SPITZE, SPITZE[1:]):
        if z <= z1:
            return w0 + (w1 - w0) * (z - z0) / (z1 - z0)
    return SPITZE[-1][0]


ANSTON = dict(hell=.50, farbe=(1.36, 1., .54), schmutz=.40, var=.14, streifen=.35, patina=.05, kante=0, dreck=(.10, .075, .045))


def stoffe_london(M):
    M.foto('perp', 'eu_perp', 10.4, einfarbig=True, nk=1.2, **ANSTON)
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, **ANSTON)
    M.foto('altstein', 'eu_glatt', 4.8, einfarbig=True, **{**ANSTON, 'hell': .27})
    M.foto('eisen', 'eu_schar', 2.2, einfarbig=True, hell=.155, farbe=(1.02, 1., .95), schmutz=.30, var=.10, streifen=.30, patina=.05, kante=0)
    M.farbton('gold', (.80, .53, .12), rau=.32, schmutz=.15, var=.08, streifen=.05, kante=0, dichte=1.5)
    M.farbton('goldmatt', (.40, .25, .055), rau=.5, schmutz=.3, var=.25, streifen=.1, kante=0, dichte=1.)
    M.farbton('laterne', (.30, .20, .06), rau=.5, schmutz=.3, var=.2, streifen=.1, kante=0, dichte=1.)
    M.farbton('dunkel', (.020, .020, .022), rau=.9, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.5)
    M.farbton('schildgrund', (.24, .17, .06), rau=.6, schmutz=.3, var=.25, streifen=.1, kante=0, dichte=1.)
    M.farbton('weiss', (.74, .73, .70), rau=.5, schmutz=.1, var=.05, streifen=0, kante=0, dichte=2.)
    M.farbton('rot', (.42, .025, .03), rau=.5, schmutz=.1, var=.05, streifen=0, kante=0, dichte=2.)
    M.farbton('gruen', (.02, .16, .055), rau=.5, schmutz=.1, var=.05, streifen=0, kante=0, dichte=2.)
    M.foto('uhr', 'eu_uhr', 8.9, hell=.36, schmutz=.05, var=.03, streifen=0, kante=0, bild=True, dichte=1.4)
    M.foto('bruestung', 'eu_glatt', 4.8, einfarbig=True, gitter=(4, 1., .19, .13), dichte=.5, **{**ANSTON, 'hell': .42})
    M.foto('eisenkamm', 'eu_glatt', 4.8, einfarbig=True, gitter=(3, 1., .32, .20), dichte=.5, hell=.17, farbe=(1.3, 1., .6), schmutz=.2, var=.2, streifen=0, kante=0)
    M.foto('goldkamm', 'eu_glatt', 4.8, einfarbig=True, gitter=(4, 1., .19, .13), dichte=.5, hell=.36, farbe=(1.5, 1., .28), schmutz=.1, var=.1, streifen=0, kante=0)
    M.foto('goldkrabbe', 'eu_glatt', 4.8, einfarbig=True, gitter=(3, 1., .52, 0.), dichte=.5, hell=.45, farbe=(1.5, 1., .25), schmutz=.1, var=.05, streifen=0, kante=0)


def bigben(lib, aus):
    lat, lon, nord = 51.500701, -.124574, 6.4
    M = Mal('big-ben', lib, aus, name='Elizabeth Tower (Big Ben)', gross=2., atlas=(2048, 1024, 512))
    stoffe_london(M)
    for st in (0, 1, 2):
        B = Gotik(M, 'bigben%d' % st, st)
        elizabeth(B)
        stufe(M, st, B.N, (.06, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q41225', name_lokal='Elizabeth Tower', sicht=6000, **boden([w(*p) for p in ((-7.4, -7.4), (7.4, -7.4), (7.4, 7.4), (-7.4, 7.4))], 4., rand=5., saum=30.))


if __name__ == '__main__':
    a = argumente()
    bigben(a[0], a[1])
