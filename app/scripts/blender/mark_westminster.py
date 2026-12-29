# London: Palace of Westminster mit Flussfront, Pavillons, Victoria Tower, Central Tower und Westminster Hall (der Uhrturm steht in mark_london.py).
# Grundriss und Lage der Türme aus der Karte (S/wahrzeichen/teile/palace-of-westminster.json), Höhen und Fensterreihen aus Fotos (S/mark/europa/ref/palace/e.jpg). Achsen: +x Themse, +y Norden (Uhrturm).
# Aufruf: blender -b --factory-startup -P mark_westminster.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, weltpunkt  # noqa: E402
from mark_dresden import boden, stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402
from mark_london import ANSTON, mantel, nadel, seite, stoffe_london, tafel  # noqa: E402

U = -9.                                                          # Unterkante der Ufermauer
REIHEN = {20: ((3.9, 4.9, 'f'), (9.4, 1.7, 'w'), (11.7, 5.3, 'f'), (17.6, 1.6, 'w')),
          24: ((3.9, 4.9, 'f'), (9.4, 1.7, 'w'), (11.7, 5.3, 'f'), (17.6, 1.2, 'w'), (19.2, 2.4, 'f'), (22.2, 1.4, 'w'))}


def fenster(B, P, u, z, b, h, v=.05, bahnen=3):
    """Rechteckiges Fenster mit Stabwerk; nah mit Rahmen"""
    if B.st == 2:                                                 # fern stecken die Fenster nur im gebackenen Bild
        return
    k = bahnen / 4
    B.q([P(u - b / 2, z, v), P(u + b / 2, z, v), P(u + b / 2, z + h, v), P(u - b / 2, z + h, v)], 'fenster', [(0, .02), (k, .02), (k, .02 + .47 * min(1., h / 5)), (0, .02 + .47 * min(1., h / 5))])
    if B.st == 0:
        r = .16
        for u0, u1, z0, z1 in ((u - b / 2 - r, u - b / 2, z, z + h), (u + b / 2, u + b / 2 + r, z, z + h), (u - b / 2 - r, u + b / 2 + r, z + h, z + h + r)):
            klotz(B, P, u0, u1, z0, z1, 0, .16, 'stein', 'huo' if z1 - z0 > 1 else 'hs')
        if h > 3.5:
            klotz(B, P, u - b / 2, u + b / 2, z + h * .56, z + h * .56 + .18, v, .12, 'stein', 'hs')


def front(B, a, b, n, hoch, z0=0., zinnen=True, bw=2.7, enden=(True, True), nadeln=True):
    """Lange Front in n Achsen: Strebepfeiler mit Türmchen, zwei hohe Fensterreihen, Wappenfriese, durchbrochene Brüstung"""
    st, P, l = B.st, B.lage(a, b), math.dist(a, b)
    pl = B.M.plan((b[1] - a[1], a[0] - b[0], 0.))
    B.N.wand(a, b, z0, hoch, 'stein' if st else 'perpglatt', plan=pl)
    t = l / n
    for i in range(n):
        m = t * (i + .5)
        for z, h, art in REIHEN[hoch]:
            if art == 'f':
                fenster(B, P, m, z, min(bw, t * .62) if z < 19 else min(1.9, t * .45), h)
            elif st < 2:
                k = max(1, round(t / 1.5)) * .125
                tafel(B, P, t * i, t * (i + 1), z, z + h, .10, (0, k, .647, .798), plan=pl)
        if st == 0:
            fenster(B, P, m, 1.2, 1.5, 1.2, bahnen=2)
    if st == 0:
        for z in (3.1, 9.2, 11.25, hoch - 2.5):
            klotz(B, P, 0, l, z, z + .22, 0, .24, 'stein', 'hs')
    if st < 2:
        klotz(B, P, 0, l, hoch - .3, hoch + .1, 0, .34, 'stein', 'hs')
        B.q([P(0, hoch + .1, .2), P(l, hoch + .1, .2), P(l, hoch + 1.3, .2), P(0, hoch + 1.3, .2)], 'bruestung', [(0, 0), (n * 4, 0), (n * 4, 1), (0, 1)])
    for i in range(0 if enden[0] else 1, n + (1 if enden[1] else 0)) if nadeln else ():
        u = t * i
        x, y, _ = P(u, 0, .35)
        if st == 0:
            for (ua, va), (ub, vb) in (((-.55, 0), (-.55, .55)), ((-.55, .55), (-.22, .85)), ((-.22, .85), (.22, .85)), ((.22, .85), (.55, .55)), ((.55, .55), (.55, 0))):
                B.q([P(u + ua, z0, va), P(u + ub, z0, vb), P(u + ub, hoch + .6, vb), P(u + ua, hoch + .6, va)], 'stein')
            nadel(B, x, y, hoch + .6, hoch + 3.4, hoch + 6.6, .42, 'stein')
        elif st == 1:
            B.N.dreh([(.62, 0. if z0 >= 0 else z0), (.55, hoch + 3.), (0, hoch + 6.6)], 'stein', n=4, mitte=(x, y), zu=False)
        elif i % 3 == 0:
            B.N.dreh([(.75, hoch - .5), (0, hoch + 6.8)], 'stein', n=3, mitte=(x, y), zu=False)
    return P


def sattel(B, x0, x1, y0, y1, z, h, mat='dach', stirn='stein', kamm=True):
    """Satteldach über einem Rechteck, First längs der langen Seite; nah mit eisernem Firstkamm"""
    S = B.N.schraeg
    if y1 - y0 >= x1 - x0:
        m = (x0 + x1) / 2
        S([(x1, y0, z), (x1, y1, z), (m, y1, z + h), (m, y0, z + h)], mat)
        S([(x0, y1, z), (x0, y0, z), (m, y0, z + h), (m, y1, z + h)], mat)
        B.q([(x0, y0, z), (x1, y0, z), (m, y0, z + h)], stirn)
        B.q([(x1, y1, z), (x0, y1, z), (m, y1, z + h)], stirn)
        g = [(m, y0, z + h), (m, y1, z + h)]
    else:
        m = (y0 + y1) / 2
        S([(x0, y0, z), (x1, y0, z), (x1, m, z + h), (x0, m, z + h)], mat)
        S([(x1, y1, z), (x0, y1, z), (x0, m, z + h), (x1, m, z + h)], mat)
        B.q([(x0, y1, z), (x0, y0, z), (x0, m, z + h)], stirn)
        B.q([(x1, y0, z), (x1, y1, z), (x1, m, z + h)], stirn)
        g = [(x0, m, z + h), (x1, m, z + h)]
    if B.st == 0 and kamm:
        n = max(1, round(math.dist(*g) / .7))
        a, b = g
        B.q([a, b, (*b[:2], b[2] + .7), (*a[:2], a[2] + .7)], 'eisenkamm', [(0, 0), (n, 0), (n, 1), (0, 1)])


def achtturm(B, x, y, r, z0, z1, oben, mat='stein', kopf=True):
    """Achteckiges Ecktürmchen: Schaft mit Ringen, offene Laterne, steiler Helm mit Knauf"""
    st = B.st
    if st == 2:
        B.N.dreh([(r, z0), (r, z1 + (oben - z1) * .35), (0, oben)], mat, n=3, mitte=(x, y), zu=False)
        return
    d = oben - z1
    pr = [(r, z0), (r, z1), (r * 1.22, z1 + .3), (r * 1.22, z1 + .7), (r * .92, z1 + .8), (r * .92, z1 + d * .42), (r * 1.15, z1 + d * .45), (r * 1.15, z1 + d * .50), (r * .72, z1 + d * .56), (r * .30, z1 + d * .80), (r * .12, z1 + d * .93), (r * .3, z1 + d * .95), (0, oben)] if st == 0 else \
         [(r, z0), (r, z1 + d * .45), (r * .72, z1 + d * .56), (0, oben)]
    B.N.dreh(pr, mat, n=8 if st == 0 else 5, mitte=(x, y), zu=False)
    if st == 0 and kopf:                                          # dunkle Schlitze der Laterne
        for k in range(8):
            w = math.pi / 8 + k * math.pi / 4
            c, s, q, h = math.cos(w), math.sin(w), r * .87, r * .17
            z2, z3 = z1 + 1.1, z1 + d * .38
            p = lambda t, z: (x + c * q - s * t, y + s * q + c * t, z)
            B.q([p(-h, z2), p(h, z2), p(h, z3 - h), p(0, z3), p(-h, z3 - h)], 'dunkel')


def pavillon(B, x0, x1, y0, y1, hoch, oben, z0=0., r=1.35, reihen=((3.9, 4.9, .52), (11.7, 5.6, .52), (23.6, 4.2, .34)), innen=True):
    """Turm der Flussfront: großes Fenster je Geschoss, vier Ecktürmchen, steiles Eisendach"""
    st = B.st
    for a, b in (((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0))):
        P, l = B.lage(a, b), math.dist(a, b)
        pl = B.M.plan((b[1] - a[1], a[0] - b[0], 0.))
        B.N.wand(a, b, z0, hoch, 'stein', plan=pl)
        for z, h, w in reihen:
            fenster(B, P, l / 2, z, l * w, h, bahnen=4 if w > .4 else 2)
        if st < 2:
            for z, h in ((9.4, 1.7), (18.3, 1.7), (hoch - 1.9, 1.6)):
                tafel(B, P, r * .7, l - r * .7, z, z + h, .10, (0, round((l - 2 * r) / 1.4) * .125, .647, .798), plan=pl)
            klotz(B, P, 0, l, hoch - .3, hoch + .1, 0, .36, 'stein', 'hs')
            B.q([P(0, hoch + .1, .2), P(l, hoch + .1, .2), P(l, hoch + 1.5, .2), P(0, hoch + 1.5, .2)], 'bruestung', [(0, 0), (6, 0), (6, 1), (0, 1)])
        if st == 0:
            for z in (3.1, 9.2, 11.25, 20.2, 22.8):
                klotz(B, P, 0, l, z, z + .22, 0, .24, 'stein', 'hs')
            x, y, _ = P(l / 2, 0, .1)
            nadel(B, x, y, hoch + .1, hoch + 3.2, hoch + 5.6, .32, 'stein')
    e = 1.
    d = [(x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e)]
    m = [(x0 + 3.2, y0 + 3.), (x1 - 3.2, y0 + 3.), (x1 - 3.2, y1 - 3.), (x0 + 3.2, y1 - 3.)]
    for i in range(4):
        j = (i + 1) % 4
        B.N.schraeg([(*d[i], hoch - .2), (*d[j], hoch - .2), (*m[j], hoch + 5.4), (*m[i], hoch + 5.4)], 'eisen')
        if st == 0:
            B.q([(*m[i], hoch + 5.4), (*m[j], hoch + 5.4), (*m[j], hoch + 6.2), (*m[i], hoch + 6.2)], 'eisenkamm', [(0, 0), (6, 0), (6, 1), (0, 1)])
    B.q([(*p, hoch + 5.4) for p in m], 'eisen')
    B.q([(x0, y0, hoch - .2), (x1, y0, hoch - .2), (x1, y1, hoch - .2), (x0, y1, hoch - .2)], 'dach')
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        achtturm(B, x, y, r, z0, hoch, oben)


def victoria(B, cx=-40.4, cy=-115.4, w=11.45):
    st, q = B.st, B.q
    H, r = 76., 2.35
    for k in range(4):
        P = seite(k, (cx, cy))
        pl = B.M.plan((*[(0, -1), (1, 0), (0, 1), (-1, 0)][k], 0.))
        q([P(-w, 0, w), P(w, 0, w), P(w, H, w), P(-w, H, w)], 'stein', plan=pl)
        f = w - r - .3
        if st < 2:
            for z, h in ((22.5, 2.), (39.2, 1.9), (45.6, 1.9), (62.4, 1.9), (71., 1.9), (73.6, 1.9)):   # Wappen- und Bogenfriese
                tafel(B, P, -f, f, z, z + h, w + .10, (0, 1.375, .647, .798), plan=pl)
        for z, h, b, bo in ((27.4, 10.4, 3.1, 1), (48.6, 12.2, 3.1, 1)):   # je drei hohe Fenster
            for u in (-5.2, 0., 5.2) if st < 2 else (0.,):
                bb = b if st < 2 else 14.
                e = bb / 2
                pts = [(u - e, z), (u + e, z), (u + e, z + h - 2.), (u + e * .62, z + h - .7), (u, z + h), (u - e * .62, z + h - .7), (u - e, z + h - 2.)]
                q([P(x, y, w + .05) for x, y in pts], 'fenster', [((x - u + e) / bb * (.75 if st < 2 else 3.), .02 + .9 * (y - z) / h) for x, y in pts])
                if st == 0:
                    for s in (-1, 1):
                        klotz(B, P, u + s * e - .22, u + s * e + .22, z - .5, z + h - 1.8, w, w + .35, 'stein', 'hu')
                    for i in range(2, 6):
                        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
                        q([P(xa, ya, w + .05), P(xa, ya, w + .35), P(xb, yb, w + .35), P(xb, yb, w + .05)], 'stein')
                        o = lambda x, y: (u + (x - u) * 1.14, y + (.35 if abs(x - u) < e * .9 else .1))
                        q([P(xa, ya, w + .35), P(*o(xa, ya), w + .35), P(*o(xb, yb), w + .35), P(xb, yb, w + .35)], 'stein')
        for z, h in ((42., 3.), (66.8, 3.4)):                       # Reihen kleiner Fenster
            n = 9
            for i in range(n) if st < 2 else ():
                u = (i - (n - 1) / 2) * 1.75
                q([P(u - .5, z, w + .04), P(u + .5, z, w + .04), P(u + .5, z + h, w + .04), P(u - .5, z + h, w + .04)], 'dunkel')
        bo = [(-5.2, 0), (5.2, 0), (5.2, 11.), (3.2, 14.8), (0, 17.), (-3.2, 14.8), (-5.2, 11.)]      # hohes Königsportal
        if k in (0, 3) or st == 0:
            q([P(x, y, w + .04) for x, y in bo], 'dunkel')
            if st == 0:
                for (xa, ya), (xb, yb) in list(zip(bo, bo[1:] + bo[:1]))[1:]:
                    o = lambda x, y: (x * 1.16, y + (1. if abs(x) < 4 else 0))
                    q([P(xa, ya, w + .3), P(*o(xa, ya), w + .3), P(*o(xb, yb), w + .3), P(xb, yb, w + .3)], 'stein')
        if st < 2:
            q([P(-w, H + .3, w + .3), P(w, H + .3, w + .3), P(w, H + 3.2, w + .3), P(-w, H + 3.2, w + .3)], 'bruestung', [(0, 0), (8, 0), (8, 1), (0, 1)])
            q([P(-w + 1, H + 6.2, w - 1.8), P(w - 1, H + 6.2, w - 1.8), P(w - 1, H + 7.6, w - 1.8), P(-w + 1, H + 7.6, w - 1.8)], 'eisenkamm', [(0, 0), (12, 0), (12, 1), (0, 1)])
            for u in (-3.4, 3.4) if st == 0 else ():
                x, y, _ = P(u, 0, w + .2)
                nadel(B, x, y, H, H + 5., H + 8.6, .45, 'stein')
        x, y, _ = P(w - .2, 0, w - .2)
        achtturm(B, x, y, r, 0., H + 1.5, 98.5)
        if st == 0:
            for z in (22., 40.8, 44.8, 62., 70.4):
                B.N.dreh([(r, z), (r + .28, z + .2), (r + .28, z + .55), (r, z + .8)], 'stein', n=8, mitte=(x, y), zu=False)
                klotz(B, P, -f, f, z, z + .4, w, w + .32, 'stein', 'hs')
    c = (cx, cy)
    mantel(B, [(w, H - .3), (w + .45, H), (w + .45, H + .3), (w - .4, H + .35)], 'stein', c)
    for k in range(4):
        P = seite(k, c)
        B.N.schraeg([P(-w + .6, H + .3, w - .6), P(w - .6, H + .3, w - .6), P(w - 1.8, H + 6.2, w - 1.8), P(-w + 1.8, H + 6.2, w - 1.8)], 'eisen')
        B.N.schraeg([P(-w + 1.8, H + 6.2, w - 1.8), P(w - 1.8, H + 6.2, w - 1.8), P(0, H + 9., 0)], 'eisen')
        if st < 2:                                                # eiserne Bügel unter dem Mast
            q([P(-.2, H + 6.4, 7.), P(.2, H + 6.4, 7.), P(.2, 97., .3), P(-.2, 97., .3)], 'gold')
    B.N.dreh([(.42, H + 8.), (.30, 100.), (.16, 119.), (.5, 119.5), (0, 120.5)] if st == 0 else [(.42, H + 8.), (.2, 120.)], 'mast', n=6 if st == 0 else 3, mitte=c, zu=False)
    f = [(cx, cy, 110.5), (cx - 3.2, cy + 5.6, 110.2), (cx - 3.4, cy + 5.8, 113.6), (cx, cy, 114.2)]  # Unionsflagge
    if st < 2:
        for g in (f, f[::-1]):
            q(g, 'blau')
        p = lambda s, t, o: tuple(f[0][i] + (f[1][i] - f[0][i]) * s + (f[3][i] - f[0][i]) * t + (o * (.87 if i == 0 else .5 if i == 1 else 0)) for i in range(3))
        for o, sinn in ((.03, 1), (-.03, -1)):
            for mat, b, t in (('weiss', .10, .17), ('rot', .06, .10)):
                oo = o * (1 if mat == 'weiss' else 1.6)
                for r4 in ([p(0, .5 - t, oo), p(1, .5 - t, oo), p(1, .5 + t, oo), p(0, .5 + t, oo)], [p(.5 - b, 0, oo), p(.5 + b, 0, oo), p(.5 + b, 1, oo), p(.5 - b, 1, oo)]):
                    q(r4[::sinn], mat)
                    q(r4[::-sinn], mat)


def oktogon(B, c, w, z0, z1, fen=None, bahnen=2, mat='stein', glas='fenster', plaene=True):
    """Achteck der Schlüsselweite 2w mit einem Fenster (z, h, b) je Seite"""
    r = w / math.cos(math.pi / 8)
    p = [(c[0] + r * math.cos(math.pi / 8 + math.pi / 4 * k), c[1] + r * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]
    for k in range(8):
        a, b = p[k], p[(k + 1) % 8]
        P, l = B.lage(a, b), math.dist(a, b)
        B.N.wand(a, b, z0, z1, mat)
        if fen:
            z, h, br = fen
            e = br * l / 2
            B.q([P(l / 2 + x, y, .05) for x, y in ((-e, z), (e, z), (e, z + h - e), (0, z + h), (-e, z + h - e))], glas, [(0, .02), (bahnen / 4, .02), (bahnen / 4, .8), (bahnen / 8, .95), (0, .8)])
    return p


def central(B, c=(-11.2, 6.4)):
    st, N = B.st, B.N
    p = oktogon(B, c, 8.9, 20., 52., (33., 16.5, .62), 3)
    if st < 2:
        for x, y in p:
            achtturm(B, x, y, .95, 20., 52., 60., kopf=False)
        N.dreh([(9.9, 51.2), (10.3, 51.6), (10.3, 52.1), (4.6, 54.)], 'stein', n=8, mitte=c, zu=False)
    else:
        N.dreh([(9.6, 52.), (4.7, 54.)], 'stein', n=8, mitte=c, zu=False)
    p = oktogon(B, c, 4.3, 52., 67.5, (57., 9., .55), 1, glas='dunkel')
    if st < 2:
        for x, y in p:
            achtturm(B, x, y, .42, 52., 67., 72., kopf=False)
            if st == 0:                                           # Strebebögen
                d = ((x - c[0]) / math.dist((x, y), c), (y - c[1]) / math.dist((x, y), c))
                for s in (-1, 1):
                    f = [(4.6, 60.), (9.4, 55.), (9.4, 56.), (4.6, 61.6)]
                    B.q([(c[0] + d[0] * a - d[1] * s * .2, c[1] + d[1] * a + d[0] * s * .2, z) for a, z in f][::-s], 'stein')
                B.q([(c[0] + d[0] * a - d[1] * s * .2, c[1] + d[1] * a + d[0] * s * .2, z) for a, z, s in ((9.4, 56., -1), (9.4, 56., 1), (4.6, 61.6, 1), (4.6, 61.6, -1))], 'stein')
    N.dreh([(4.9, 67.3), (5.1, 67.8), (3., 68.6)], 'stein', n=8, mitte=c, zu=False)
    p = oktogon(B, c, 2.6, 68., 73.5, (69.3, 3.4, .5), 1, glas='dunkel')
    if st == 0:
        for x, y in p:
            nadel(B, x, y, 68., 73.4, 76.6, .24, 'stein')
    N.dreh([(3.05, 73.4), (3.05, 73.9), (2.1, 74.6), (1.1, 81.), (.35, 88.8), (.6, 89.2), (.2, 89.7), (0, 91.4)] if st < 2 else [(2.8, 73.4), (0, 91.4)], 'stein', n=8 if st < 2 else 5, mitte=c, zu=False)


def luftturm(B, c, r, z0, z1, oben, mat='eisen', sockel=None):
    """Lüftungsturm mit eiserner Laterne"""
    if sockel:
        klotz(B, lambda u, z, v: (c[0] + u, c[1] - v, z), -r - .3, r + .3, 18., z0, -r - .3, r + .3, 'stein')
    if B.st == 2:
        B.N.dreh([(r, 18. if not sockel else z0), (r, z1), (0, oben)], mat, n=5, mitte=c, zu=False)
        return
    oktogon(B, c, r * .92, z0 if sockel else 18., z1, (z0 + 1., z1 - z0 - 1.6, .7), 2, mat, 'dunkel')
    d = oben - z1
    B.N.dreh([(r * 1.1, z1 - .1), (r * 1.15, z1 + .3), (r * .45, z1 + d * .28), (r * .42, z1 + d * .58), (r * .5, z1 + d * .60), (0, oben)], mat, n=8, mitte=c, zu=False)
    if B.st == 0:
        for k in range(8):
            w = math.pi / 8 + k * math.pi / 4
            nadel(B, c[0] + math.cos(w) * r, c[1] + math.sin(w) * r, z0, z1 + .4, z1 + 2.2, .14, mat, knauf=False)


def kasten(B, x0, x1, y0, y1, z0, z1, mat='stein', deckel='dach'):
    for a, b in (((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0))):
        B.N.wand(a, b, z0, z1, mat)
    if deckel:
        B.q([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], deckel)


def palast(B):
    st, q, N = B.st, B.q, B.N
    # ---- Terrasse am Fluss ----
    pl = B.M.plan((1., 0., 0.))
    N.wand((47., -98.), (47., 111.), U, 0.9, 'ufer', plan=pl)
    q([(35.9, -98., 0.05), (47., -98., .05), (47., 111., .05), (35.9, 111., .05)], 'terrasse')
    q([(46.5, 111., .9), (46.5, -98., .9), (47., -98., .9), (47., 111., .9)], 'stein')
    if st < 2:
        N.wand((46.5, 111.), (46.5, -98.), 0., .9, 'stein')
    # ---- Flussfront ----
    front(B, (36., 46.), (36., 110.4), 11, 20)
    front(B, (36., -24.8), (36., 37.4), 11, 24)
    front(B, (36., -97.6), (36., -33.3), 11, 20)
    for y0, y1, h in ((46., 110.4, 20), (-24.8, 37.4, 24), (-97.6, -33.3, 20)):
        sattel(B, 25.4, 35.7, y0, y1, h + .1, 4.2)
        N.wand((25.4, y1), (25.4, y0), 18., h + .1, 'stein')
    pavillon(B, 25.6, 36.6, 37.4, 46., 33., 46.)
    pavillon(B, 25.6, 36.6, -33.3, -24.8, 33., 46.)
    for s, (ya, yb, yc, yd) in ((1, (110.4, 119., 130.6, 139.4)), (-1, (-126.4, -117.7, -106.2, -97.6))):
        pavillon(B, 35.6, 47., ya, yb, 31., 44., z0=U)
        pavillon(B, 35.6, 47., yc, yd, 31., 44., z0=U)
        front(B, (46.6, yb), (46.6, yc), 3, 20, z0=U, enden=(False, False), bw=1.6)
        sattel(B, 36.5, 46.3, yb, yc, 20.1, 4.2)
    # ---- Nord, West, Süd ----
    front(B, (35.6, 139.4), (-13.3, 139.4), 9, 20)
    sattel(B, -13.3, 35.6, 130., 139.2, 20.1, 4.2)
    front(B, (-13.3, 139.4), (-13.3, 146.), 1, 20, nadeln=False)
    front(B, (-13.3, 146.), (-23.8, 146.), 2, 20, enden=(False, True))
    front(B, (-23.8, 146.), (-23.8, 94.), 9, 20, enden=(False, True))
    sattel(B, -23.6, -13.3, 94., 145.8, 20.1, 4.2)
    N.wand((-13.3, 94.), (-13.3, 130.), 18., 20.1, 'stein')
    N.wand((-13.3, 130.), (35.6, 130.), 18., 20.1, 'stein')
    N.wand((35.6, -117.4), (-28.8, -117.4), 18., 20.1, 'stein')
    front(B, (-23.8, 94.), (-45.8, 94.), 4, 20, enden=(False, True))
    front(B, (-45.8, 94.), (-45.8, 86.), 1, 20, nadeln=False)
    sattel(B, -45.8, -23.4, 86.2, 93.8, 20.1, 4.)
    N.wand((-45.8, 86.2), (-23.4, 86.2), 0., 20.1, 'stein')
    front(B, (-49.8, .4), (-49.8, -104.), 18, 20)
    sattel(B, -49.6, -40.7, -104., .4, 20.1, 4.)
    front(B, (-24., .4), (-49.8, .4), 4, 20)
    N.wand((-40.7, -104.), (-40.7, .4), 18., 20.1, 'stein')
    front(B, (-28.8, -126.4), (35.6, -126.4), 11, 20)
    sattel(B, -28.8, 35.6, -126.2, -117.4, 20.1, 4.2)
    N.wand((-24., 86.2), (-24., .4), 0., 20., 'stein')
    # ---- Höfe und Säle: flache Dächer, darüber die hohen Dächer beider Kammern ----
    q([(-41., -118., 19.), (36., -118., 19.), (36., .4, 19.), (-41., .4, 19.)], 'dach')
    q([(-24., .4, 19.), (36., .4, 19.), (36., 131., 19.), (-24., 131., 19.)], 'dach')
    for x0, x1, y0, y1, z, h in ((-19.2, -2.3, 48.6, 95.8, 24.5, 5.), (-19., -3.2, -110.3, -34.7, 24.5, 5.), (-14., -8.4, 14., 48.6, 24., 3.), (-14., -8.6, -34.7, -1., 24., 3.), (-2., 25.6, 3.8, 8.6, 24., 3.), (-24., -20., 1., 12., 24., 5.)):
        kasten(B, x0, x1, y0, y1, 18.8, z, deckel=None)
        sattel(B, x0 - .2, x1 + .2, y0, y1, z, h)
        if st == 0 and y1 - y0 > 40:
            for s, x in ((1, x1), (-1, x0)):
                n = int((y1 - y0) / 5.5)
                for i in range(n + 1):
                    y = y0 + (y1 - y0) * i / n
                    nadel(B, x + s * .2, y, 19., z + 1.6, z + 4., .32, 'stein')
    # ---- Westminster Hall ----
    for a, b in (((-24.4, 86.), (-45.6, 86.)), ((-45.6, 86.), (-45.6, 11.)), ((-45.6, 11.), (-24.4, 11.))):
        P = B.lage(a, b)
        N.wand(a, b, 0., 14.5, 'altstein')
        if math.dist(a, b) > 30:
            for i in range(12):
                u = 3.2 + i * 6.2
                if st < 2:
                    klotz(B, P, u - 3.4, u - 2.6, 0, 12., 0, 1.6, 'altstein', 'hu')
                fenster(B, P, u, 6.5, 2.6, 5.5)
    sattel(B, -46.2, -23.8, 11., 86., 14.5, 14., 'schiefer', 'altstein', kamm=False)
    # ---- Türme ----
    victoria(B)
    central(B)
    luftturm(B, (23.7, 6.2), 3.6, 28., 41., 50.)
    luftturm(B, (-19.2, -28.8), 4., 28., 44., 57.)
    luftturm(B, (23.6, 113.), 1.9, 31., 37.5, 46., sockel=True)
    luftturm(B, (23.3, -99.6), 1.9, 31., 37.5, 46., sockel=True)
    luftturm(B, (-10.6, 91.5), 2.1, 34., 40.5, 48.5, sockel=True)


def westminster(lib, aus):
    lat, lon, nord = 51.499317, -.124576, 7.
    M = Mal('palace-of-westminster', lib, aus, name='Palace of Westminster', gross=3., atlas=(2048, 1024, 512))
    stoffe_london(M)
    M.foto('perpglatt', 'eu_quader', 4.8, einfarbig=True, **ANSTON)
    M.foto('fenster', 'eu_fenster', 4.5, hell=.075, farbe=(1.02, 1., .98), schmutz=.25, var=.12, streifen=.2, kante=0, rau=.75)
    M.foto('dach', 'eu_schar', 2.6, einfarbig=True, hell=.24, farbe=(1., 1., .99), schmutz=.35, var=.14, streifen=.35, patina=.05, kante=0)
    M.foto('schiefer', 'eu_schar', 1.8, einfarbig=True, hell=.13, farbe=(.98, 1., 1.03), schmutz=.35, var=.14, streifen=.35, patina=.10, kante=0)
    M.foto('ufer', 'eu_quader', 4.8, einfarbig=True, hell=.24, farbe=(1.05, 1., .88), schmutz=.7, var=.2, streifen=.6, patina=.3, kante=0, dreck=(.05, .05, .035))
    M.foto('terrasse', 'eu_quader', 4.8, einfarbig=True, hell=.34, farbe=(1.06, 1., .90), schmutz=.3, var=.1, streifen=0, kante=0, dichte=.3)
    M.farbton('mast', (.55, .54, .50), rau=.5, schmutz=.2, var=.1, streifen=0, kante=0)
    M.farbton('blau', (.012, .035, .20), rau=.7, schmutz=.1, var=.05, streifen=0, kante=0, dichte=1.)
    for st in (0, 1, 2):
        B = Gotik(M, 'palast%d' % st, st)
        palast(B)
        stufe(M, st, B.N, (.08, .5, 2.))
    w = weltpunkt(lat, lon, nord)
    ring = [(47., -127.), (47., 140.), (-13., 140.), (-13., 146.), (-24.2, 146.), (-24.2, 94.4), (-46.2, 94.4), (-46.2, 0.8), (-50.4, .8), (-50.4, -104.), (-52.4, -104.), (-52.4, -127.4)]
    M.fertig(lat, lon, nord, wikidata='Q62408', name_lokal='Palace of Westminster', sicht=6000, **boden([w(*p) for p in ring], 4., rand=4., saum=30.))


if __name__ == '__main__':
    a = argumente()
    westminster(a[0], a[1])
