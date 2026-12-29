# Budapest: Fischerbastei auf dem Burgberg. Sieben Türme mit Steinkegeln, dazwischen Arkadengänge mit Zwillingsfenstern und Aussichtsterrasse; der große Nordturm mit Treppentürmchen.
# Grundriss aus der Karte, Höhen nach S/mark/europa/ref/budapest/b5.jpg (Ostansicht, etwa 24 Bildpunkte je Meter). Achsen: +x Osten, +y Norden; z = 0 Boden der Arkaden (164,5 m), Mauern reichen bis unter den Hang.
# Die Strecke kommt über die Jesuitentreppe durch den Südflügel und den Südwestturm (beides innen hohl), später durch den Durchgang der Schulek-Treppe.
# Aufruf: blender -b --factory-startup -P mark_fischerbastei.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, stoffe_gotik, weltpunkt  # noqa: E402
from mark_dresden import boden, stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402
from mark_budapest import bogenband, licht  # noqa: E402
from mark_matthias import ecken  # noqa: E402

F, W, K = -13., 6.2, 7.3                                          # Mauerfuß, Terrasse, Oberkante der Brüstung


def hin(a, b, t):
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def innen(a, b, d):
    """Dieselbe Wand um d nach innen versetzt und umgedreht"""
    l = math.dist(a, b)
    n = (-(b[1] - a[1]) / l * d, (b[0] - a[0]) / l * d)
    return (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])


def bruest(B, a, b, z=W, h=K - W, d=.45):
    """Innenseite und Deckplatte einer Brüstung"""
    if B.st == 2:
        return
    P, l = B.lage(a, b), math.dist(a, b)
    klotz(B, P, -.1, l + .1, z + h, z + h + .16, -d - .08, .10, 'stein')
    B.q([P(l, z, -d), P(0, z, -d), P(0, z + h, -d), P(l, z + h, -d)], 'stein')


def arkade(B, a, b, felder, hohl=False, tore=(), rand=.0, z=1.1, brust=True, schraeg=True):
    """Arkadenwand mit Terrassenbrüstung: je Feld ein Zwillingsfenster zwischen zwei schmalen Bögen. tore: [(u, Breite, Kämpfer)] offene Durchgänge bis unter den Boden"""
    st, P, l = B.st, B.lage(a, b), math.dist(a, b)
    f = (l - 2 * rand) / felder
    off, hell = [], []
    for i in range(felder):
        m = rand + f * (i + .5)
        for u, w, h in ((m - f * .335, .95, 1.55), (m - .52, .80, 1.55), (m + .52, .80, 1.55), (m + f * .335, .95, 1.55)):
            if all(abs(u - t[0]) > t[1] / 2 + w / 2 + .15 for t in tore):
                off.append((u, w, h))
        if all(abs(m - t[0]) > t[1] / 2 + 1. for t in tore):
            hell.append(m)
    tr = [dict(u=u, z=F + .5, b=w, h=k - F - .5, bogen='rund', fuell=None, tief=.7 if hohl else hohl or 2.4, fein=5) for u, w, k in tore] if st < 2 else []
    if st == 0:
        B.N.wand(a, b, F, K, 'quader', [dict(u=u, z=z, b=w, h=h, bogen='rund', fuell=None if hohl else 'tief', tief=.7, fein=3) for u, w, h in off] + tr, laibung='stein')
        for m in hell:
            bogenband(B, P, m, z + 1.75, 1.05, .24, .14, .55)
            B.q([P(m + .17 * math.cos(math.tau * k / 6), z + 2.42 + .17 * math.sin(math.tau * k / 6), .02) for k in range(6)], 'dunkel')
        for i in range(felder + 1):                               # Kragsteine unter der Terrasse
            u = min(max(rand + f * i, .25), l - .25)
            klotz(B, P, u - .22, u + .22, W - 1.0, W - .5, 0, .5, 'stein')
            klotz(B, P, u - .16, u + .16, W - .5, W - .25, 0, 1.0, 'stein')
        klotz(B, P, 0, l, W - .25, W + .05, 0, .22, 'stein', 'hs')
        if not tore:
            klotz(B, P, 0, l, z - .45, z - .2, 0, .16, 'stein', 'hs')
        if schraeg and not tore:                                  # Böschung des Mauerfußes
            B.q([P(0, F, 1.5), P(l, F, 1.5), P(l, -1.2, .02), P(0, -1.2, .02)], 'quader')
    else:
        B.N.wand(a, b, F, K, 'quader', tr)
        if st == 1:
            for u, w, h in off:
                licht(B, P, u, z, w, h + w / 2, .05, 'tief')
    if hohl and st < 2:
        c, d = innen(a, b, .7)
        g = lambda u: l - u
        B.N.wand(c, d, F, W, 'stein', ([dict(u=g(u), z=z, b=w, h=h, bogen='rund', fuell=None, tief=.02, fein=3) for u, w, h in off] if st == 0 else []) + [dict(u=g(u), z=F + .5, b=w, h=k - F - .5, bogen='rund', fuell=None, tief=.02, fein=5) for u, w, k in tore])
    if brust:
        bruest(B, a, b)


def platte(B, ring, z=W, unten=None):
    B.q([(*p, z) for p in ring], 'platten')
    if unten is not None and B.st < 2:
        B.q([(*p, unten) for p in ring][::-1], 'stein')


def zahnkranz(B, c, r, z, n=26, h=.35, b=.30, v=.28):
    if B.st:
        return
    for k in range(n):
        a = math.tau * k / n
        P = lambda u, zz, t: (c[0] + math.cos(a) * (r + t) - math.sin(a) * u, c[1] + math.sin(a) * (r + t) + math.cos(a) * u, zz)
        klotz(B, P, -b / 2, b / 2, z, z + h, 0, v, 'stein', 'ho')


def kegel(B, c, r, z, h, n=18, schlitz=True):
    """Steinhelm mit ausgestelltem Fuß und Kugel"""
    st = B.st
    p = [(r * .96, z - .02), (r * 1.10, z), (r * 1.12, z + .2), (r * .97, z + .10 * h), (r * .78, z + .24 * h), (.26, z + h)]
    B.N.dreh(p if st < 2 else [(r * 1.08, z), (r * .8, z + .22 * h), (0, z + h + .5)], 'quader', n=(n, 10, 6)[st], mitte=c, zu=False)
    if st < 2:
        t = z + h
        B.N.dreh([(.26, t), (.42, t + .10), (.18, t + .22), (.40, t + .5), (.40, t + .72), (0, t + 1.05)] if st == 0 else [(.26, t), (.4, t + .5), (0, t + 1.05)], 'stein', n=8 if st == 0 else 4, mitte=c, zu=False)
    if st == 0 and schlitz:
        for k in range(4):
            a = math.pi / 2 * k + .5
            e, q = .66, r * .78 + (.26 - r * .78) * (.66 - .24) / .76
            P = lambda u, zz, v: (c[0] + math.cos(a) * (q + v) - math.sin(a) * u, c[1] + math.sin(a) * (q + v) + math.cos(a) * u, zz)
            klotz(B, P, -.13, .13, z + e * h - .4, z + e * h + .35, -.3, .10, 'dunkel')


def laube(B, c, r, z, h, n=12, dreh=.5, b=.62, brust=1.2):
    """Runde Turmlaube: Brüstung, Bogenkranz, Fries"""
    st = B.st
    e = ecken(c, r, n if st < 2 else 8, dreh)
    m = len(e)
    for k in range(m):
        p, q = e[k], e[(k + 1) % m]
        l = math.dist(p, q)
        w = l * b
        ho = h - brust - 1.15 - w / 2
        B.N.wand(p, q, z, z + h, 'quader', [dict(u=l / 2, z=z + brust, b=w, h=ho, bogen='rund', fuell='dunkel', tief=.55, fein=3)] if st == 0 else (), laibung='stein')
        P = B.lage(p, q)
        if st == 1:
            licht(B, P, l / 2, z + brust, w, ho + w / 2, .05, 'dunkel')
        elif st == 0:
            klotz(B, P, 0, l, z + brust - .25, z + brust - .05, 0, .14, 'stein', 'hs')
            klotz(B, P, 0, l, z + h - .45, z + h - .22, 0, .2, 'stein', 'hs')
    zahnkranz(B, c, r + .02, z + h - .22, round(r * 7), .22, .26, .30)


def saeulenturm(B, c, r, r2, h, ht, fenster=(), block=None):
    """Turm: runder oder eckiger Unterbau bis zur Terrasse, darüber Laube und Kegel. fenster: Winkel der Zwillingsfenster im runden Unterbau"""
    st = B.st
    if block:
        for k in range(4):
            p, q = block[k], block[(k + 1) % 4]
            P, l = B.lage(p, q), math.dist(p, q)
            us = (l / 2 - .75, l / 2 + .75)
            B.N.wand(p, q, F, K - .3, 'quader', [dict(u=u, z=1.0, b=1.15, h=1.9, bogen='rund', fuell='tief', tief=.8, fein=4) for u in us] if st == 0 else (), laibung='stein')
            if st < 2:
                if st == 1:
                    for u in us:
                        licht(B, P, u, 1., 1.15, 2.4, .05, 'tief')
                else:
                    bogenband(B, P, l / 2, 3.0, 1.5, .28, .16, .55)
                    B.q([P(l / 2 + .3 * math.cos(math.tau * k / 8), 4.0 + .3 * math.sin(math.tau * k / 8), .03) for k in range(8)], 'dunkel')
                    klotz(B, P, 0, l, .4, .65, 0, .18, 'stein', 'hs')
                    klotz(B, P, 0, l, -2.4, -2.1, 0, .18, 'stein', 'hs')
                    B.q([P(0, F, 1.4), P(l, F, 1.4), P(l, -3., .02), P(0, -3., .02)], 'quader')
                klotz(B, P, 0, l, W - .3, W, 0, .22, 'stein', 'hs')
                B.q([P(l * .16, K - .3, 0), P(l * .84, K - .3, 0), P(l / 2, K + .75, 0)], 'quader')   # flacher Giebel
                B.q([P(l * .84, K - .3, -.4), P(l * .16, K - .3, -.4), P(l / 2, K + .75, -.4)], 'quader')
                B.q([P(l * .84, K - .3, 0), P(l * .84, K - .3, -.4), P(l / 2, K + .75, -.4), P(l / 2, K + .75, 0)], 'stein')
                B.q([P(l * .16, K - .3, -.4), P(l * .16, K - .3, 0), P(l / 2, K + .75, 0), P(l / 2, K + .75, -.4)], 'stein')
                x, y, _ = P(.45, 0, -.45)
                B.N.quader(x - .42, y - .42, K - .3, x + .42, y + .42, K + 1., 'stein', ohne='u', dreh=math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])))
                B.N.dreh([(.6, K + 1.), (.12, K + 1.8), (.24, K + 2.), (0, K + 2.3)] if st == 0 else [(.55, K + 1.), (0, K + 2.3)], 'stein', n=6 if st == 0 else 4, mitte=(x, y), zu=False)
        B.q([(*p, K - .3) for p in block], 'platten')
    else:
        n = (16, 10, 8)[st]
        e = ecken(c, r, n)
        for k in range(n):
            p, q = e[k], e[(k + 1) % n]
            l = math.dist(p, q)
            w = math.degrees(math.tau * (k + 1) / n)
            hat = any(abs((w - f + 180) % 360 - 180) < 180 / n for f in fenster)
            B.N.wand(p, q, F, W, 'quader', [dict(u=l / 2, z=1., b=min(1.15, l * .72), h=1.9, bogen='rund', fuell='tief', tief=.7, fein=4)] if hat and st == 0 else (), laibung='stein')
            if hat and st == 1:
                licht(B, B.lage(p, q), l / 2, 1., 1.1, 2.4, .05, 'tief')
        if st < 2:
            B.N.dreh([(r, W - .35), (r + .28, W - .2), (r + .28, W), (r2 + .1, W + .5)], 'stein', n=(18, 10)[st], mitte=c, zu=False)
            if st == 0:
                B.N.dreh([(r, .4), (r + .2, .5), (r + .2, .65), (r, .72)], 'stein', n=16, mitte=c, zu=False)
                B.N.dreh([(r + 1.4, F), (r + .02, -2.4)], 'quader', n=16, mitte=c, zu=False)
        else:
            B.q([(*p, W) for p in e], 'platten')
    laube(B, c, r2, W + (0. if not block else .6), h - (0. if not block else .6))
    kegel(B, c, r2 * 1.06, W + h, ht)


SW = (31., -23.3)                                                # Südwestturm, 2,3 m nach Südosten gerückt, damit die Kurve der Strecke davor frei bleibt
D, NN = (.79, .613), (-.613, .79)                                # Richtung des Südflügels und seine Innenseite


def dn(d, n):
    return d * D[0] + n * NN[0], d * D[1] + n * NN[1]


def suedfluegel(B):
    """Hohler Südwestturm und Südflügel: die Strecke tritt durch die Außenwand ein und verlässt den Turm nach Westen"""
    st = B.st
    a, b, c, d = dn(5.6, -42.4), dn(15.2, -42.4), dn(15.2, -32.8), dn(5.6, -32.8)
    arkade(B, a, b, 2, hohl=True, rand=.6)
    arkade(B, c, d, 2, hohl=True, rand=.6)
    arkade(B, d, a, 2, hohl=True, tore=[(3.7, 5.4, 1.9)], rand=.4)
    if st < 2:
        P = B.lage(b, c)                                         # Ostseite nur über dem Anschluss des Flügels
        B.q([P(6.9, F, 0), P(9.6, F, 0), P(9.6, K, 0), P(6.9, K, 0)], 'quader')
        B.q([P(9.6, F, -.7), P(6.9, F, -.7), P(6.9, W, -.7), P(9.6, W, -.7)], 'stein')
        B.q([P(6.9, F, -.7), P(6.9, F, 0), P(6.9, W, 0), P(6.9, W, -.7)], 'stein')
    else:
        B.N.wand(b, c, F, K, 'quader')
    platte(B, [a, b, c, d], W, W - .35)
    laube(B, SW, 3.7, W, 5.4)
    kegel(B, SW, 3.9, W + 5.4, 11.8)
    p, q = dn(15.2, -42.4), dn(33.6, -42.4)
    r, s = dn(33.6, -35.5), dn(15.2, -35.5)
    arkade(B, p, q, 4, hohl=True, tore=[(5.3, 5.6, .9)])
    arkade(B, r, s, 4, hohl=True)
    platte(B, [p, q, r, s], W, W - .35)
    if st < 2:                                                   # Boden hinter der Einfahrt
        t, u = dn(24.6, -41.7), dn(24.6, -36.2)
        B.q([(*t, 0.), (*dn(33.6, -41.7), 0.), (*dn(33.6, -36.2), 0.), (*u, 0.)], 'platten')
        B.q([(*t, 0.), (*u, 0.), (*u, F), (*t, F)], 'stein')


def ostfluegel(B):
    a, b = (53.2, -6.9), (37.2, 17.2)
    c, d = (31.6, 13.5), (47.4, -10.4)
    arkade(B, a, b, 6)
    arkade(B, c, d, 6, schraeg=False)
    platte(B, [a, b, c, d])
    saeulenturm(B, (55.2, -10.6), 4.4, 3.8, 5.2, 11.8, fenster=(-80, -35, 10, 55))
    e, f = (-.553, .833), (.833, .553)
    m = (33.2, 16.6)
    ec = [(m[0] + x * f[0] * 4.4 + y * e[0] * 4.4, m[1] + x * f[1] * 4.4 + y * e[1] * 4.4) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    saeulenturm(B, m, 0, 3.95, 6., 13.2, block=ec)


def durchgang(B):
    """Brückenbau mit dem Bogen der Schulek-Treppe und die Brüstungsmauer oberhalb der Treppe"""
    st = B.st
    a, b, c, d = (15.6, 13.6), (30., 13.0), (30., 18.9), (15.6, 18.9)
    for p, q, u in ((a, b, 4.75), (c, d, 9.65)):
        P, l = B.lage(p, q), math.dist(p, q)
        B.N.wand(p, q, F, K, 'quader', [dict(u=u, z=F + .5, b=5.3, h=1.9 - F - .5, bogen='rund', fuell=None, tief=2.75, fein=6)] if st < 2 else ())
        if st == 0:
            klotz(B, P, 0, l, W - .25, W + .05, 0, .22, 'stein', 'hs')
        bruest(B, p, q)
    B.N.wand(d, a, F, K, 'quader')
    bruest(B, d, a)
    platte(B, [a, b, c, d])
    mauer = [(17., 18.9), (16.6, 25.), (14.9, 32.), (13.2, 38.4), (4.1, 50.6)]
    rueck = [(15.2, 18.9), (15., 24.6), (13.3, 31.4), (11.5, 37.6), (2.3, 49.6)]
    for i in range(4):
        p, q, r, s = mauer[i + 1], mauer[i], rueck[i], rueck[i + 1]
        l = math.dist(p, q)
        n = max(2, round(l / 2.1))
        g, h = q, p                                               # Schauseite zur Treppe (Osten)
        G = B.lage(g, h)
        ost = G(0, 0, 1.)[0] > G(0, 0, 0.)[0]
        a1, b1 = (g, h) if ost else (h, g)
        c1, d1 = (s, r) if ost else (r, s)
        B.N.wand(a1, b1, F, .3, 'quader', [dict(u=l * (k + .5) / n, z=-3.4, b=1.25, h=2.2, bogen='rund', fuell='tief', tief=.6, fein=3) for k in range(n)] if st == 0 else (), laibung='stein')
        B.N.wand(c1, d1, F, .3, 'quader')
        B.q([(*a1, .3), (*b1, .3), (*c1, .3), (*d1, .3)], 'platten')
        if st < 2:
            G = B.lage(a1, b1)
            klotz(B, G, 0, l, 1.25, 1.5, -.55, .05, 'stein')
            for k in range(n * 2 if st == 0 else n):              # gedrungene Säulen der Brüstung
                u = l * (k + .5) / (n * 2 if st == 0 else n)
                klotz(B, G, u - .16, u + .16, .3, 1.25, -.42, -.08, 'stein', 'uo')
            klotz(B, G, -.3, .3, .3, 1.75, -.6, .08, 'stein', 'u')
    B.N.wand(mauer[4], rueck[4], F, .3, 'quader')


def nordfluegel(B):
    st = B.st
    saeulenturm(B, (13.3, 60.6), 4.0, 3.45, 4.6, 11.2, fenster=(-60, -15, 30))
    a, b = (17.0, 63.2), (13.6, 105.2)
    c, d = (7.0, 104.4), (9.4, 62.2)
    arkade(B, a, b, 9)
    arkade(B, c, d, 9, schraeg=False)
    platte(B, [a, b, c, d])
    # Balkon vor den ersten Feldern
    if st < 2:
        P = B.lage(a, b)
        klotz(B, P, .5, 11.5, .55, .85, 0, 1.6, 'stein', 'h')
        klotz(B, P, .5, 11.5, 1.55, 1.75, 1.3, 1.65, 'stein')
        for k in range(23 if st == 0 else 8):
            u = .7 + 10.6 * k / (22 if st == 0 else 7)
            klotz(B, P, u - .1, u + .1, .85, 1.55, 1.36, 1.58, 'stein', 'uo')
        for k in range(6):
            klotz(B, P, 1. + 2. * k - .2, 1. + 2. * k + .2, -.6, .55, 0, 1.2, 'stein', 'ho')
    # Westflügel und westlicher Turm
    a, b = (1.4, 117.6), (-24., 111.)
    c, d = (-22., 104.6), (2.2, 109.)
    arkade(B, a, b, 6)
    arkade(B, c, d, 6, schraeg=False)
    platte(B, [a, b, c, d])
    saeulenturm(B, (-23.7, 106.9), 3.9, 3.3, 4.4, 10.4, fenster=(100, 150, 200, 250))
    grosser(B)


def grosser(B):
    """Großer Nordturm: breiter Ring, Laubengeschoss mit Wehrgang, Oberturm mit Giebeln, hoher Kegel; daneben das Treppentürmchen"""
    st, N = B.st, B.N
    c = (7.2, 112.6)
    n = (20, 12, 8)[st]
    e = ecken(c, 8.1, n)
    z1 = W + 4.9
    for k in range(n):
        p, q = e[k], e[(k + 1) % n]
        l = math.dist(p, q)
        w = l * .52
        N.wand(p, q, F, z1 + 1.1, 'quader', [dict(u=l / 2, z=z, b=w, h=h, bogen='rund', fuell='tief', tief=.7, fein=3) for z, h in ((1., 1.9), (W + 1.1, 1.8))] if st == 0 else (), laibung='stein')
        P = B.lage(p, q)
        if st == 1:
            for z in (1., W + 1.1):
                licht(B, P, l / 2, z, w, 2.6, .05, 'tief')
        if st == 0:
            for z in (.4, W - .1, z1 - .1):
                klotz(B, P, 0, l, z, z + .28, 0, .2, 'stein', 'hs')
        if st < 2:
            B.q([P(l, z1, -.45), P(0, z1, -.45), P(0, z1 + 1.1, -.45), P(l, z1 + 1.1, -.45)], 'stein')
            B.q([P(0, z1 + 1.1, 0), P(l, z1 + 1.1, 0), P(l, z1 + 1.1, -.45), P(0, z1 + 1.1, -.45)], 'stein')
    if st == 0:
        N.dreh([(9.6, F), (8.12, -2.4)], 'quader', n=20, mitte=c, zu=False)
    B.q([(*p, z1) for p in e], 'platten')
    # Laubengeschoss
    r, z2 = 6.2, W + 10.6
    e = ecken(c, r, (16, 12, 8)[st])
    m = len(e)
    for k in range(m):
        p, q = e[k], e[(k + 1) % m]
        l = math.dist(p, q)
        w = l * (.70 if k % 2 else .62)
        N.wand(p, q, z1, z2, 'quader', [dict(u=l / 2, z=z1 + 1.1, b=w, h=2.2, bogen='rund', fuell='dunkel', tief=.7, fein=4)] if st == 0 else (), laibung='stein')
        if st == 1:
            licht(B, B.lage(p, q), l / 2, z1 + 1.1, w, 3., .05, 'dunkel')
    if st < 2:
        N.dreh([(r, z2 - .1), (r + .7, z2 + .5), (r + .7, z2 + 1.7), (r + .25, z2 + 1.7), (r + .25, z2 + .6)] if st == 0 else [(r, z2 - .1), (r + .7, z2 + .5), (r + .7, z2 + 1.7), (r + .2, z2 + 1.7)], 'quader', n=(20, 12)[st], mitte=c, zu=False)
        if st == 0:
            for k in range(36):                                   # Bogenfries als Kragsteine
                a = math.tau * k / 36
                P = lambda u, z, v: (c[0] + math.cos(a) * (r + v) - math.sin(a) * u, c[1] + math.sin(a) * (r + v) + math.cos(a) * u, z)
                klotz(B, P, -.2, .2, z2 - .55, z2 + .35, 0, .62, 'stein', 'ho')
                P = lambda u, z, v: (c[0] + math.cos(a) * (r + .7 + v) - math.sin(a) * u, c[1] + math.sin(a) * (r + .7 + v) + math.cos(a) * u, z)
                B.q([P(-.09, z2 + 1.0, .02), P(.09, z2 + 1.0, .02), P(.09, z2 + 1.5, .02), P(-.09, z2 + 1.5, .02)], 'dunkel')
    z3 = z2 + .7
    B.q([(*p, z3) for p in ecken(c, r + .3, 12)], 'platten')
    # Oberturm mit acht Giebeln, Kegel
    r3 = 4.5
    e = ecken(c, r3, 8)
    N.dreh([(r3, z3), (r3, z3 + 3.4), (r3 * .93, z3 + 4.1), (.30, z3 + 16.8)] if st < 2 else [(r3 * 1.03, z3), (r3 * .98, z3 + 3.6), (0, z3 + 17.4)], 'quader', n=(24, 12, 7)[st], mitte=c, zu=False)
    if st < 2:
        t = z3 + 16.8
        N.dreh([(.3, t), (.5, t + .12), (.22, t + .3), (.48, t + .7), (.3, t + 1.05), (.14, t + 1.2), (.34, t + 1.5), (0, t + 1.9)] if st == 0 else [(.3, t), (.45, t + .7), (0, t + 1.9)], 'stein', n=8 if st == 0 else 4, mitte=c, zu=False)
        for k in range(8):
            a = math.pi / 4 * k + math.pi / 8
            P = lambda u, z, v: (c[0] + math.cos(a) * (r3 + v) - math.sin(a) * u, c[1] + math.sin(a) * (r3 + v) + math.cos(a) * u, z)
            v = .42
            B.q([P(-1.15, z3, v), P(1.15, z3, v), P(1.15, z3 + 2.5, v), P(0, z3 + 5.2, v), P(-1.15, z3 + 2.5, v)], 'quader')
            B.q([P(1.15, z3, v), P(1.15, z3, -.5), P(1.15, z3 + 2.5, -.5), P(1.15, z3 + 2.5, v)], 'stein')
            B.q([P(-1.15, z3, -.5), P(-1.15, z3, v), P(-1.15, z3 + 2.5, v), P(-1.15, z3 + 2.5, -.5)], 'stein')
            B.q([P(1.15, z3 + 2.5, v), P(1.15, z3 + 2.5, -.6), P(0, z3 + 5.2, -1.4), P(0, z3 + 5.2, v)], 'stein')
            B.q([P(-1.15, z3 + 2.5, -.6), P(-1.15, z3 + 2.5, v), P(0, z3 + 5.2, v), P(0, z3 + 5.2, -1.4)], 'stein')
            licht(B, P, 0, z3 + .5, 1.0, 2.4, v + .03, 'dunkel')
            if st == 0:
                bogenband(B, lambda u, z, vv: P(u, z, vv + v), 0, z3 + 2.35, .55, .2, .12, .6)
                x, y, _ = P(0, 0, v - .1)
                N.dreh([(.10, z3 + 5.), (.22, z3 + 5.5), (0, z3 + 5.9)], 'stein', n=4, mitte=(x, y), zu=False)
                a += math.pi / 8                                  # Fialen zwischen den Giebeln
                x, y, _ = P(0, 0, .3)
                N.dreh([(.36, z3), (.36, z3 + 3.2), (.46, z3 + 3.3), (.08, z3 + 5.2), (.18, z3 + 5.4), (0, z3 + 5.7)], 'stein', n=6, mitte=(x, y), zu=False)
        if st == 0:
            for a in (.4, 2., 3.5, 5.1):
                q = 2.0
                P = lambda u, z, v: (c[0] + math.cos(a) * (q + v) - math.sin(a) * u, c[1] + math.sin(a) * (q + v) + math.cos(a) * u, z)
                klotz(B, P, -.14, .14, z3 + 11.2, z3 + 12.2, -.3, .32, 'dunkel')
    # Treppentürmchen
    c, r = (3.6, 104.4), 2.45
    z = W
    N.dreh([(r, F), (r, z + 9.6), (r + .2, z + 9.7), (r + .2, z + 9.95), (r, z + 10.1), (r, z + 13.6), (r + .3, z + 14.), (r + .3, z + 14.3), (r * .72, z + 14.9), (r * .72, z + 15.6), (.98, z + 18.4), (.75, z + 18.5), (.75, z + 19.6), (.95, z + 19.8), (.14, z + 22.4), (.26, z + 22.7), (0, z + 23.1)] if st == 0
           else [(r, F), (r, z + 13.8), (r + .3, z + 14.2), (r * .8, z + 15.2), (.8, z + 18.6), (.8, z + 19.8), (0, z + 23.)], 'quader', n=(14, 8, 5)[st], mitte=c, zu=False)
    if st == 0:
        zahnkranz(B, c, r, z + 13.55, 18, .35, .26, .26)
        for k in range(8):
            a = math.pi / 4 * k
            P = lambda u, zz, v: (c[0] + math.cos(a) * (r + v) - math.sin(a) * u, c[1] + math.sin(a) * (r + v) + math.cos(a) * u, zz)
            licht(B, P, 0, z + 11., .7, 1.7, .03, 'dunkel')
            bogenband(B, P, 0, z + 12.3, .42, .18, .12, .55)
            B.q([P(-.62, z + 14.3, .1), P(.62, z + 14.3, .1), P(.62, z + 15.1, .02), P(0, z + 16.5, -.4), P(-.62, z + 15.1, .02)], 'stein')
            B.q([P(.62, z + 14.3, .1), P(.62, z + 14.3, -.8), P(0, z + 16.5, -.9), P(0, z + 16.5, -.4), P(.62, z + 15.1, .02)], 'stein')
            B.q([P(-.62, z + 14.3, -.8), P(-.62, z + 14.3, .1), P(-.62, z + 15.1, .02), P(0, z + 16.5, -.4), P(0, z + 16.5, -.9)], 'stein')
            if k % 2:
                licht(B, P, 0, z + 2.5 + k * .8, .4, 1., .03, 'dunkel', 0)


def bau(B):
    B.aussen = True
    suedfluegel(B)
    ostfluegel(B)
    durchgang(B)
    nordfluegel(B)


def fischerbastei(lib, aus):
    lat, lon, nord = 47.5019, 19.0346, 0.
    M = Mal('fisherman-s-bastion', lib, aus, name="Fisherman's Bastion", gross=2.4, atlas=(2048, 1024, 512))
    stein = dict(hell=.66, farbe=(1.08, 1., .87), schmutz=.32, var=.14, streifen=.36, patina=.05, kante=0, dreck=(.10, .085, .066))
    stoffe_gotik(M, stein, gitterhell=.92)
    M.foto('quader', 'eu_hell', 4.8, einfarbig=True, **stein)
    M.foto('platten', 'eu_quader', 4.8, einfarbig=True, **{**stein, 'hell': .40, 'streifen': 0, 'dichte': .3})
    M.farbton('tief', (.085, .072, .055), rau=.9, schmutz=.3, var=.2, streifen=.1, kante=0, dichte=.6)
    M.farbton('dunkel', (.035, .031, .027), rau=.95, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.6)
    for st in (0, 1, 2):
        B = Gotik(M, 'bastei%d' % st, st)
        bau(B)
        stufe(M, st, B.N, (.06, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    ganz = [(24.6, -29.2), (33.2, -31.8), (41., -21.), (54., -16.5), (59.5, -14.), (60., -7.), (55., -5.), (37.5, 21.5), (29., 22.), (18., 20.), (17.5, 32.), (14.5, 39.), (6., 52.), (14., 55.5), (17.8, 57.), (18., 64.), (15.5, 105.), (16., 114.), (13., 121.), (3., 121.), (-1., 118.),
            (-27., 111.), (-28., 105.), (-23., 102.), (1., 106.), (6.4, 100.), (9., 63.), (1.5, 51.), (11., 38.), (14.4, 25.), (15., 12.5), (28., 12.), (44., -9.5), (31., -17.5), (24., -21.5)]
    M.fertig(lat, lon, nord, wikidata='Q493119', name_lokal='Halászbástya', sicht=5000, hoehe=164.5, grund=[w(*p) for p in ganz])


if __name__ == '__main__':
    a = argumente()
    fischerbastei(a[0], a[1])
