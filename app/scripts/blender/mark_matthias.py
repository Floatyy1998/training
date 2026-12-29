# Budapest: Matthiaskirche auf dem Burgberg. Hoher achteckiger Südturm mit durchbrochener Krone, Giebel mit Rose, Bélaturm mit Zsolnay-Dach, bunte Ziegeldächer, Dachreiter, vieleckiger Chor, Ladislauskapelle.
# Grundriss aus der Karte und dem Plan S/mark/europa/ref/budapest/m3.jpg, Höhen nach m1, m2 (Turm 78 m), Nordseite nach m4, Chor nach m5, m6. Achsen: +y zum Chor (68,6 Grad), +x nach Süden; z = 0 Pflaster.
# Aufruf: blender -b --factory-startup -P mark_matthias.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, fensterwand, stoffe_gotik, weltpunkt  # noqa: E402
from mark_dresden import boden, stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402
from mark_london import spitzboegen  # noqa: E402
from mark_budapest import bogenband, first, giebel, gitter, kasten, licht, strebe  # noqa: E402

F = -3.                                                          # Fuß der Mauern unter dem Pflaster
MX = 3.15                                                        # Achse des Mittelschiffs


def ecken(c, r, n, dreh=.5):
    """Eckpunkte eines n-Ecks, r: Abstand der Flächen"""
    q = r / math.cos(math.pi / n)
    return [(c[0] + q * math.cos(math.tau * (k + dreh) / n), c[1] + q * math.sin(math.tau * (k + dreh) / n)) for k in range(n)]


def simse(B, P, l, zs, v=.3, u=0.):
    if B.st == 0:
        for z in zs:
            klotz(B, P, u, l, z, z + .4, 0, v, 'stein', 'hs')


def pyramide(B, c, w, z, h, mat='bunt', spitz=2.5, n=4, kante=True):
    """Steiles buntes Ziegeldach mit Knauf und Wetterfahne"""
    e = ecken(c, w, n)
    for k in range(n):
        B.N.schraeg([(*e[k], z), (*e[(k + 1) % n], z), (*c, z + h)], mat)
    if B.st < 2:
        B.N.dreh([(.16, z + h * .95), (.10, z + h + spitz * .3), (.24, z + h + spitz * .38), (.05, z + h + spitz * .5), (.05, z + h + spitz)] if B.st == 0 else [(.15, z + h * .95), (0, z + h + spitz)], 'eisen', n=4 if B.st == 0 else 3, mitte=c, zu=False)
        if B.st == 0:
            t = z + h + spitz * .72
            B.N.quader(c[0] - .55, c[1] - .05, t, c[0] + .55, c[1] + .05, t + .12, 'eisen')


def kleinhaus(B, x, y, z, r, h, oben, mat='stein'):
    """Achteckiges Fialenhäuschen auf einem Strebepfeiler mit Steinkegel"""
    n = 6 if B.st == 0 else 3
    if B.st == 2:
        return
    B.N.dreh([(r, z), (r, z + h), (r * 1.2, z + h + .15), (r * .8, z + h + .5), (.10, oben - .4), (.22, oben - .2), (0, oben)] if B.st == 0 else [(r, z), (r, z + h), (0, oben)], mat, n=n, mitte=(x, y), zu=False)
    if B.st == 0:
        for k in range(6):
            w = math.tau * (k + .5) / 6
            c, s = math.cos(w), math.sin(w)
            P = lambda u, zz, v: (x + c * v - s * u, y + s * v + c * u, zz)
            licht(B, P, 0, z + h * .15, r * .55, h * .7, r * .88, 'dunkel')


def suedturm(B):
    st, N = B.st, B.N
    c, w = (12.3, -23.4), 4.85
    # quadratischer Fuß
    e = [(c[0] - w, c[1] - w), (c[0] + w, c[1] - w), (c[0] + w, c[1] + w), (c[0] - w, c[1] + w)]
    for k in range(4):
        P = fensterwand(B, e[k], e[(k + 1) % 4], F, 19.3, [dict(u=w, z=2.6, b=1.5, h=3., bi=1., tief=.7, bahnen=2), dict(u=w, z=9.6, b=1.6, h=5.8, bi=1.05, tief=.8, bahnen=2)] if k < 2 else ())
        if k < 2:
            simse(B, P, 2 * w, (.9, 7.7, 18.9), .35)
    N.schraeg([(*p, 19.3) for p in e], 'stein')
    # Eckpfeiler: an der Südwestecke ein dicker runder Treppenturm, sonst gestufte Pfeiler mit Fialen
    if st < 2:
        x, y = c[0] + w - .2, c[1] - w + .3
        N.dreh([(2.5, F), (2.5, 1.), (2.25, 1.3), (2.25, 7.7), (2., 8.2), (2., 19.), (2.2, 19.4), (1.75, 19.8), (1.75, 23.4), (2., 23.8), (1.6, 24.2), (.8, 26.2), (.3, 27.2), (0, 28.2)] if st == 0 else [(2.3, F), (2.1, 19.), (1.75, 24.), (0, 28.)], 'quader', n=10 if st == 0 else 6, mitte=(x, y), zu=False)
        if st == 0:
            for k in range(5):
                a = math.radians(-170 + 40 * k)
                B.fiale(x + 2.15 * math.cos(a), y + 2.15 * math.sin(a), 8.2, .55, 7.4, blume=False)
                B.fiale(x + 2.05 * math.cos(a), y + 2.05 * math.sin(a), 19.3, .6, 8., blume=False)
            for k in range(6):
                P = lambda u, z, v, a=math.tau * (k + .5) / 6: (x + math.cos(a) * v - math.sin(a) * u, y + math.sin(a) * v + math.cos(a) * u, z)
                licht(B, P, 0, 20.6, .5, 2.4, 1.72, 'dunkel')
        P = B.lage(e[0], e[1])
        strebe(B, P, .3, F, 17.6, 1.1, 1.1, 10.)
        strebe(B, P, 7.1, F, 21., 1., 1., 9.)
        P = B.lage(e[1], e[2])
        strebe(B, P, 3.4, F, 21., 1., 1., 9.)
        strebe(B, P, 2 * w - .5, F, 17.6, 1.2, 1.1, 9.)
    # drei achteckige Geschosse
    n = 8
    o = ecken(c, 4.85, n)
    ge = ((19.3, 29.9, 20.6, 5.2), (29.9, 40.3, 31.2, 4.7), (40.3, 55., 41.6, 4.6))
    for k in range(n):
        a, b = o[k], o[(k + 1) % n]
        l = math.dist(a, b)
        for i, (z0, z1, z, h) in enumerate(ge):
            P = fensterwand(B, a, b, z0, z1, [dict(u=l / 2, z=z, b=2.5, h=h, bi=1.25, tief=1.0, bahnen=2)])
            if st < 2:
                bogenband(B, P, l / 2, z + h, 1.32, .26, .26, .87)
            simse(B, P, l, (z0,), .3)
        if st == 0:
            B.wimperg(P, l / 2, 1.3, 36.2, 1.75, 37., 40.9, hinten=False, blume=0, v=.3)
            B.blende(P, .3, l - .3, 49.6, 54.4, .08, 1.7)
            B.wimperg(P, l / 2, 1.3, 46.4, 1.8, 47.4, 52.6, hinten=False, blume=.9, v=.34)
            gitter(B, P, 0, l, 55.3, 1.4, .35, .9)
        elif st == 1:
            gitter(B, P, 0, l, 55.3, 1.4, .1, .9)
        if st < 2:                                                # Eckstäbe
            x, y = a
            N.dreh([(.34, 19.3), (.34, 55.)], 'stein', n=4 if st == 0 else 3, mitte=(x, y), zu=False)
    # Treppentürmchen an der Nordwestseite
    x, y = c[0] - 4.9, c[1] - 1.9
    N.dreh([(1.2, 19.), (1.2, 54.5), (1.4, 54.9), (1.05, 55.4), (1.05, 57.2), (1.25, 57.5), (.1, 61.6), (.24, 61.9), (0, 62.3)] if st == 0 else [(1.2, 19.), (1.2, 56.5), (0, 62.)], 'quader', n=8 if st == 0 else 4, mitte=(x, y), zu=False)
    if st == 0:
        for z in range(23, 54, 5):
            licht(B, lambda u, zz, v: (x - 1.1 - v, y - u, zz), 0, z, .3, .8, .06, 'dunkel', 0)
    # Erkertürmchen auf den vier Schrägseiten
    for k in range(4) if st < 2 else ():
        a = math.pi / 4 + math.pi / 2 * k
        x, y = c[0] + 5.2 * math.cos(a), c[1] + 5.2 * math.sin(a)
        N.dreh([(.1, 48.6), (1.05, 50.4), (1.2, 50.8), (1.0, 51.), (1.0, 56.6), (1.2, 56.9), (.1, 60.4), (0, 60.8)] if st == 0 else [(.1, 48.6), (1.1, 50.8), (1.05, 56.8), (0, 60.8)], 'stein', n=6 if st == 0 else 4, mitte=(x, y), zu=False)
        if st == 0:
            for j in range(-1, 2):
                q = a + j * math.pi / 3
                P = lambda u, z, v: (x + math.cos(q) * v - math.sin(q) * u, y + math.sin(q) * v + math.cos(q) * u, z)
                for z in (51.5, 54.3):
                    licht(B, P, 0, z, .46, 1.3, .9, 'dunkel')
    # durchbrochene Krone
    N.schraeg([(*p, 55.) for p in o], 'stein')
    q = ecken(c, 3.7, n)
    if st < 2:
        for k in range(n):
            a, b = q[k], q[(k + 1) % n]
            P, l = B.lage(a, b), math.dist(a, b)
            if st == 0:
                N.dreh([(.34, 55.), (.30, 62.)], 'stein', n=5, mitte=a, zu=False)
                N.dreh([(.12, 55.), (.12, 60.4)], 'stein', n=4, mitte=P(l / 2, 0)[:2], zu=False)
            for s in (1, -1):                                     # Bogenfeld von beiden Seiten
                R = P if s > 0 else (lambda u, z, v, P=P, l=l: P(l - u, z, -v - .3))
                spitzboegen(B, R, [0., l / 2, l], 0., 59.8, 61.7, l / 4 - .14, 0, 'stein')
            gitter(B, P, -.2, l + .2, 62.3, 1.1, .5, .7)
            simse(B, P, l, (61.6,), .45)
            B.fiale(*a, 61.9, .75, 5., blume=False)
    else:
        N.dreh([(3.6, 55.), (3.6, 62.)], 'blende', n=5, mitte=c, zu=False)
    N.dreh([(.9, 55.), (.9, 62.)], 'stein', n=6 if st == 0 else 4, mitte=c, zu=False) if st < 2 else None
    B.q([(*p, 61.75) for p in ecken(c, 4.1, n)][::-1], 'stein') if st < 2 else None
    N.dreh([(4.3, 62.2), (3., 62.7), (2.75, 63.), (.42, 74.6)] if st < 2 else [(3.8, 62.), (.3, 75.)], 'stein', n=8 if st < 2 else 4, mitte=c, zu=False)
    if st == 0:
        for k in range(8):
            a = math.pi / 4 * k
            d = (math.cos(a), math.sin(a))
            P = lambda v, z: (c[0] + d[0] * v, c[1] + d[1] * v, z)
            B.q([P(2.7, 63.), P(3.35, 63.), P(.95, 74.6), P(.4, 74.6)], 'krabbe', [(0, .3), (0, .7), (13, .7), (13, .3)])
    B.kreuzblume((*c, 74.6), 3.4)
    if st == 2:
        N.dreh([(.6, 74.6), (0, 78.)], 'stein', n=3, mitte=c, zu=False)


def portal(B, P, u, z, w, h, stufen=4, d=.32, tor='holz'):
    """Rundbogiges Stufenportal, das in die Wand zurücktritt; w: halbe Breite außen, h: Kämpfer"""
    n = 7
    k = lambda r, i: (r * math.cos(math.pi * i / n), r * math.sin(math.pi * i / n))
    linie = lambda r: [(r, z)] + [(x, h + y) for x, y in (k(r, i) for i in range(n + 1))] + [(-r, z)]
    for s in range(stufen):
        r, v = w - s * d, -s * d
        a, b = linie(r), linie(r - d)
        for (x0, y0), (x1, y1), (x2, y2), (x3, y3) in zip(a, a[1:], b[1:], b):
            B.q([P(u + x3, y3, v), P(u + x0, y0, v), P(u + x1, y1, v), P(u + x2, y2, v)], 'stein')
            B.q([P(u + x3, y3, v - d), P(u + x3, y3, v), P(u + x2, y2, v), P(u + x2, y2, v - d)], 'stein')
    r, v = w - stufen * d, -stufen * d
    B.q([P(u + x, y, v) for x, y in linie(r)], 'stein')
    B.q([P(u - r * .8, z, v + .05), P(u + r * .8, z, v + .05), P(u + r * .8, h * .94, v + .05), P(u - r * .8, h * .94, v + .05)], tor)


def rose(B, P, u, z, r, v):
    n = 16 if B.st == 0 else 8
    w = [math.tau * (k + .5) / n for k in range(n)]
    B.q([P(u + r * math.cos(a), z + r * math.sin(a), v) for a in w], 'rose', [(.25 + .245 * math.cos(a), .25 + .245 * math.sin(a)) for a in w])
    if B.st == 0:
        for a, b in zip(w, w[1:] + w[:1]):
            c = lambda q, t, vv: P(u + q * math.cos(t), z + q * math.sin(t), vv)
            B.q([c(r, a, v), c(r * 1.17, a, .22), c(r * 1.17, b, .22), c(r, b, v)], 'stein')


def westbau(B):
    st, q = B.st, B.q
    # Giebelwand mit Portalvorbau und Rose
    a, b = (-1.2, -28.), (7.6, -28.)
    P, l = B.lage(a, b), 8.8
    m = MX + 1.2
    B.N.wand(a, b, F, 18.7, 'quader')
    simse(B, P, l, (16.6, 18.4), .3)
    if st < 2:
        rose(B, P, m, 13.4, 2.15, .04)
        giebel(B, P, m, 5.7, 18.7, 13., 4., 0, 7, 'ziegel')
        for i in range(9) if st == 0 else ():
            licht(B, P, m - 4.4 + 1.1 * i, 19.1, .62, 1.7, .16, 'dunkel')
        R = lambda u, z, v=0.: P(u, z, v + 1.)
        u0, u1 = m - 3.4, m + 3.4
        if st == 0:                                               # Vorbau mit Stufenportal
            w, h = 2.45, 4.2
            n = 7
            bo = [(m + w * math.cos(math.pi * i / n), h + w * math.sin(math.pi * i / n)) for i in range(n + 1)]
            q([R(m + w, F), R(u1, F), R(u1, 9.2), R(m + w, 9.2)], 'quader')
            q([R(u0, F), R(m - w, F), R(m - w, 9.2), R(u0, 9.2)], 'quader')
            for (xa, za), (xb, zb) in zip(bo, bo[1:]):
                q([R(xb, zb), R(xa, za), R(xa, 9.2), R(xb, 9.2)], 'quader')
            portal(B, R, m, 0., w, h, 4, .235)
            q([R(m - w, 0., 0.), R(m + w, 0., 0.), R(m + w, 0., -1.6), R(m - w, 0., -1.6)], 'stein')
        else:
            q([R(u0, F), R(u1, F), R(u1, 9.2), R(u0, 9.2)], 'quader')
            licht(B, R, m, 0., 4.4, 6.4, .04, 'tief')
        q([R(u1, F, 0), R(u1, F, -1.), R(u1, 9.2, -1.), R(u1, 9.2, 0)], 'quader')
        q([R(u0, F, -1.), R(u0, F, 0), R(u0, 9.2, 0), R(u0, 9.2, -1.)], 'quader')
        q([R(u0 - .2, 9.2, .3), R(u1 + .2, 9.2, .3), R(u1 + .2, 10., -1.), R(u0 - .2, 10., -1.)], 'kupfer')
        simse(B, R, u1, (8.8,), .25, u0)
        strebe(B, P, m - 4.2, F, 17., .7, .8, 0)
        strebe(B, P, l - .4, F, 19., .9, .9, 8.)
    else:
        q([P(m - 5.7, 18.7, .1), P(m + 5.7, 18.7, .1), P(m, 31.7, .1)], 'stein')
    # Bélaturm
    e = [(-10.9, -28.2), (-.9, -28.2), (-.9, -18.), (-10.9, -18.)]
    for k in range(4):
        a, b = e[k], e[(k + 1) % 4]
        P, l = B.lage(a, b), math.dist(a, b)
        B.N.wand(a, b, F, 21.5, 'quader')
        simse(B, P, l, (7.7, 16., 21.1), .28)
        if k in (0, 3) and st < 2:
            licht(B, P, l / 2, 9.2, .95, 5.4, .05, 'dunkel')
            bogenband(B, P, l / 2, 14., .5, .3, .2)
            q([P(l / 2 - .4 + .75 * math.cos(math.tau * (i + .5) / 8), 3.4 + .75 * math.sin(math.tau * (i + .5) / 8), .05) for i in range(8)], 'dunkel')
            for x in (-1.6, -.55, .5, 1.55, 3.7, -3.7):
                licht(B, P, l / 2 + x, 17.5, .62, 2.2, .06, 'dunkel')
            if st == 0:
                for i in range(12):                               # Bogenfries
                    licht(B, P, l * (i + .5) / 12, 15.1, .5, .8, .06, 'tief')
        if st < 2:
            for u in (.5, l - .5):
                klotz(B, P, u - .5, u + .5, F, 21.1, 0, .25, 'quader', 'hu')
    q([(*p, 21.5) for p in e], 'kupfer')
    pyramide(B, (-4.3, -22.6), 3.4, 21.5, 15., spitz=4.2)
    pyramide(B, (-9.2, -26.5), 1.7, 21.5, 7.2, spitz=2.)
    pyramide(B, (-2.5, -26.7), 1.4, 21.5, 8.4, spitz=2.)
    if st < 2:
        P = B.lage(e[0], e[1])
        giebel(B, P, 4.6, 1.3, 21.5, 3.1, 3., 0, 2, 'bunt', v=-.2)


def langhaus(B):
    st, q, N = B.st, B.q, B.N
    x0, x1 = MX - 5.6, MX + 5.6
    ya, yb = -28., 14.6
    # Hochschiff
    for a, b in (((x1, ya), (x1, 20.4)), ((x0, 20.4), (x0, ya))):
        P, l = B.lage(a, b), math.dist(a, b)
        N.wand(a, b, 9., 18.8, 'quader')
        simse(B, P, l, (18.4,), .45)
        for i in range(6) if st < 2 else ():
            u = (l - 9.6) * (i + .5) / 6 + (9.6 if a[0] > MX else 0.)
            for s in (-.5, .5):
                licht(B, P, u + s, 13.6, .8, 3.2, .05, 'fensterg')
            bogenband(B, P, u, 15.8, 1.1, .25, .2)
            if st == 0:
                B.blende(P, u - 2.6, u + 2.6, 17.4, 18.4, .06, 1.2)
    first(B, x0 - .5, x1 + .5, ya + .1, 26.3, 18.8, 12.6, 'bunt')
    # Südliches Seitenschiff
    a, b = (16.5, -18.6), (16.5, 6.)
    P = fensterwand(B, a, b, F, 10.2, [dict(u=u, z=3., b=2., h=4., bi=1.4, tief=.7, bahnen=2) for u in (9., 14.5, 20.)])
    simse(B, P, 24.6, (1., 9.8), .35)
    N.schraeg([(16.9, -18.6, 10.1), (16.9, 6.5, 10.1), (x1, 6.5, 16.6), (x1, -18.6, 16.6)], 'bunt')
    if st < 2:
        gitter(B, P, 0, 24.6, 10.2, 1.1, .3, .8)
        for u in (6.8, 11.8, 17.3, 23.):
            strebe(B, P, u, F, 10.4, 1.6, 1., 0)
            x, y, _ = P(u, 0, .4)
            kleinhaus(B, x, y, 10.4, .62, 1.9, 16.)
    # Südliches Querhaus mit Giebel und Eckturm (Rabe auf der Spitze)
    a, b = (16.5, 6.), (16.5, 14.6)
    P = fensterwand(B, a, b, F, 15.2, [dict(u=4.3, z=4.4, b=2.6, h=5.6, bi=1.9, tief=.8, bahnen=4)])
    simse(B, P, 8.6, (1., 14.8), .35)
    N.wand((16.5, 14.6), (8., 14.6), F, 15.2, 'quader')
    N.wand((8., 6.), (16.5, 6.), 8., 15.2, 'quader')
    first(B, 5., 16.3, 5.8, 14.8, 15.2, 9.4, 'bunt')
    giebel(B, P, 4.3, 4.5, 15.2, 10.4, 2.5, 1., 5, 'bunt')
    if st < 2:
        strebe(B, P, .5, F, 15.2, 1.5, 1.1, 7.)
    N.dreh([(2., F), (2., 1.), (1.75, 1.3), (1.75, 15.8), (1.95, 16.2), (1.6, 16.6), (1.6, 18.8), (1.9, 19.2), (.16, 27.2), (0, 27.4)] if st == 0 else [(1.8, F), (1.7, 19.), (0, 27.3)], 'quader', n=8 if st == 0 else 5, mitte=(17., 15.4), zu=False)
    if st == 0:
        N.dreh([(.28, 27.1), (.3, 27.6), (0, 28.3)], 'eisen', n=4, mitte=(17., 15.4), zu=False)
        for k in range(8):
            w = math.pi / 4 * (k + .5)
            P = lambda u, z, v: (17. + math.cos(w) * v - math.sin(w) * u, 15.4 + math.sin(w) * v + math.cos(w) * u, z)
            licht(B, P, 0, 16.8, .55, 1.7, 1.52, 'dunkel')
            q([P(-.62, 19., 1.72), P(.62, 19., 1.72), P(0, 20.7, 1.5)], 'stein')
    # Marienportal: Vorhalle zwischen Turm und Seitenschiff
    e = [(16.5, -19.), (22.8, -19.), (22.8, -12.), (16.5, -12.)]
    for k in (0, 2):
        N.wand(e[k], e[k + 1], F, 9.8, 'quader')
        simse(B, B.lage(e[k], e[k + 1]), 6.3, (1., 9.4), .3)
    P, l = B.lage(e[1], e[2]), 7.
    N.wand(e[1], e[2], F, 9.8, 'quader', [dict(u=3.5, z=0., b=3.8, h=4., bogen='spitz', fuell=None, tief=.9, fein=5, steil=.9)] if st == 0 else ())
    if st == 0:
        R = lambda u, z, v=0.: P(u, z, v - .85)
        q([R(1.2, 0.), R(5.8, 0.), R(5.8, 8.2), R(1.2, 8.2)], 'stein')
        for s in (-.72, .72):
            q([R(3.5 + s - .62, 0., .06), R(3.5 + s + .62, 0., .06), R(3.5 + s + .62, 3.6, .06), R(3.5 + s - .62, 3.6, .06)], 'holz')
        B.wimperg(P, 3.5, 1.95, 4., 2.7, 5.4, 13.6, frei=11., blume=1.7)
        gitter(B, P, 0, l, 9.8, 1.3, .2, .8)
        B.blende(P, .9, l - .9, 7.6, 9.4, .05, 1.1)
        for u in (.4, 1.35, 5.65, l - .4):
            strebe(B, P, u, F, 9.8, .9, .72, 7.4 if u < 1 or u > 6 else 5.6)
    elif st == 1:
        licht(B, P, 3.5, 0., 3.8, 7.3, .05, 'tief')
        giebel(B, P, 3.5, 2.7, 9.8, 4., .5, 0, 0, 'stein')
        for u in (.4, l - .4):
            strebe(B, P, u, F, 9.8, .9, .8, 7.4)
    N.schraeg([(23., -19.2, 9.8), (23., -11.8, 9.8), (16.5, -11.8, 13.2), (16.5, -19.2, 13.2)], 'bunt')
    q([(16.5, -19., 9.8), (22.8, -19., 9.8), (16.5, -19., 13.1)], 'quader')
    q([(22.8, -12., 9.8), (16.5, -12., 9.8), (16.5, -12., 13.1)], 'quader')
    # Nördlicher Anbau mit Balustrade, darüber Strebebögen zum Hochschiff
    a, b = (-17.6, 11.), (-17.6, -19.1)
    P = fensterwand(B, a, b, F, 10.6, [dict(u=u, z=3.4, b=1.6, h=3.9, bi=1.05, tief=.6, bahnen=2) for u in (3., 6.8, 10.6, 14.4, 18.)])
    simse(B, P, 30.1, (1., 2.8, 10.2), .35)
    N.wand((-17.6, -19.1), (-10.8, -19.1), F, 10.6, 'quader')
    q([(-17.6, -19.1, 10.6), (-11., -19.1, 10.6), (-11., 11., 10.6), (-17.6, 11., 10.6)], 'kupfer')
    N.wand((-11., 11.), (-11., -18.), 10.6, 12.8, 'quader')
    N.schraeg([(x0, -18., 14.8), (x0, 14.6, 14.8), (-11.3, 14.6, 12.7), (-11.3, -18., 12.7)], 'blei')
    if st < 2:
        gitter(B, P, 0, 30.1, 10.6, 1.2, .3, .6)
        for u in (4.9, 12.5, 20.4, 26.5):
            strebe(B, P, u, F, 10.6, 1.4, 1.1, 0)
            y = 11. - u
            klotz(B, lambda uu, z, v: (-11. - v, y - uu, z), -.55, .55, 10.6, 15.4, -.2, 1.5, 'quader', 'hu')
            kleinhaus(B, -11.8, y, 15.4, .72, 2.1, 22.)
            for s in (-1, 1):                                     # schräger Strebebogen mit gerader Oberkante
                f = [(-11.2, 12.6), (x0, 15.6), (x0, 17.4), (-11.2, 14.6)]
                q([(x, y - s * .35, z) for x, z in f][::s], 'stein')
            q([(-11.2, y - .35, 14.6), (-11.2, y + .35, 14.6), (x0, y + .35, 17.4), (x0, y - .35, 17.4)][::-1], 'stein')
        if st == 0:                                               # Nebenpforte mit Wimperg
            portal(B, lambda u, z, v: P(u, z, v + .36), 22.4, 0., 1.35, 3.1, 1, .3)
            bogenband(B, P, 22.4, 3.1, 1.36, .3, .38, .5)
            B.wimperg(P, 22.4, 1.35, 3.1, 1.9, 4., 9.2, hinten=False, blume=1.2, v=.35)


def chor(B):
    st, q, N = B.st, B.q, B.N
    c, r = (MX, 26.4), 6.1
    # Vieleck: sieben Seiten nach Osten
    w = [math.radians(-6 + 32 * k) for k in range(7)]
    p = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in w]
    p = [(MX + 6.1, 20.2)] + p + [(MX - 6.1, 20.2)]
    for i, (a, b) in enumerate(zip(p, p[1:])):
        l = math.dist(a, b)
        P = fensterwand(B, a, b, F, 19.6, [dict(u=l / 2, z=5., b=1.5, h=3., bi=1., tief=.6, bahnen=2), dict(u=l / 2, z=11.6, b=1.9, h=4., bi=1.4, tief=.6, bahnen=2)])
        simse(B, P, l, (1., 10., 19.2), .35)
        if st == 0:
            for j in range(5):
                licht(B, P, l * (j + .5) / 5, 18.2, .5, .8, .06, 'tief')
        N.schraeg([(*a, 19.8), (*b, 19.8), (*c, 32.6)], 'bunt')
        if st == 0:                                               # Traufe
            q([P(-.2, 19.6, .55), P(l + .2, 19.6, .55), P(l, 19.9, 0), P(0, 19.9, 0)], 'kupfer')
            q([P(0, 19.6, 0), P(l, 19.6, 0), P(l + .2, 19.6, .55), P(-.2, 19.6, .55)], 'stein')
    for k, a in enumerate(w) if st < 2 else ():
        d = (math.cos(a), math.sin(a))
        G = lambda u, z, v: (c[0] + d[0] * (r - .1 + v) - d[1] * u, c[1] + d[1] * (r - .1 + v) + d[0] * u, z)
        strebe(B, G, 0., F, 15.4, 1.6, 1., 0)
    if st < 2:
        N.dreh([(.35, 32.), (.6, 33.), (.3, 33.6), (.75, 34.6), (.25, 35.2), (.5, 36.1), (0, 37.4)] if st == 0 else [(.5, 32.), (0, 37.)], 'stein', n=5 if st == 0 else 3, mitte=c, zu=False)
    # Kapelle südlich des Chors
    kasten(B, 9., 15.6, 14.6, 20.4, F, 10., 'quader', 'kupfer')
    P = B.lage((9., 20.4), (15.6, 20.4))
    P = B.lage((15.6, 14.6), (15.6, 20.4))
    if st < 2:
        licht(B, P, 3., 3.6, 1.5, 5., .06, 'fensterg')
        bogenband(B, P, 3., 7.6, .85, .3, .25)
        gitter(B, P, 0, 5.8, 10., 1.1, .1, .7)
    # Verbindungsbau mit Pforte und Vierpassbrüstung
    a, b = (-2.6, 26.2), (-11.6, 26.2)
    P = fensterwand(B, a, b, F, 9.6, [dict(u=u, z=5.6, b=1.7, h=1.9, bi=1.2, tief=.5, bahnen=2) for u in (1.6, 4.5, 7.4)])
    simse(B, P, 9., (1., 5., 9.2), .3)
    q([(-11.6, 14., 9.6), (-2.6, 14., 9.6), (-2.6, 26.2, 9.6), (-11.6, 26.2, 9.6)], 'kupfer')
    if st < 2:
        gitter(B, P, 0, 9., 9.6, 1.2, .2, .8)
        for u in (3., 6.):
            strebe(B, P, u, F, 7., 1.3, .9, 6.4)
        if st == 0:
            portal(B, lambda u, z, v: P(u, z, v + .33), 4.5, 0., 1.05, 2.1, 1, .25, 'eisen')
            bogenband(B, P, 4.5, 2.1, 1.1, .3, .35)
    # Nördlicher Querbau mit steilem bunten Dach
    kasten(B, -17.6, -11., 11., 20.2, F, 14.2, 'quader')
    a, b = (-17.6, 20.2), (-17.6, 11.)
    P = B.lage(a, b)
    first(B, -17.4, MX, 11., 20.2, 14.2, 9.6, 'bunt')
    giebel(B, P, 4.6, 4.6, 14.2, 10.6, 2.5, 1., 5, 'bunt')
    simse(B, P, 9.2, (1., 13.8), .35)
    if st < 2:
        licht(B, P, 4.6, 4.6, 2.2, 7.6, .06, 'fensterg')
        bogenband(B, P, 4.6, 10.2, 1.25, .35, .3)
        for u in (.5, 8.7):
            strebe(B, P, u, F, 14.4, 1.5, 1.1, 7.)
    # Ladislauskapelle
    c = (-14.5, 25.6)
    p = [(-11.5, 20.2), (-11.5, 26.9), (-13.2, 29.4), (-15.8, 29.4), (-17.5, 26.9), (-17.5, 20.2)]
    for i, (a, b) in enumerate(zip(p, p[1:])):
        l = math.dist(a, b)
        us = (l / 2,) if l < 5 else (l * .28, l * .72)
        P = fensterwand(B, a, b, F, 14.6, [dict(u=u, z=5.8, b=1.9, h=4.6, bi=1.4, tief=.6, bahnen=2) for u in us])
        simse(B, P, l, (1.2, 5., 14.1), .35)
        if st == 0:
            B.blende(P, .2, l - .2, 12.7, 14.1, .06, 1.1)
        gitter(B, P, 0, l, 14.6, 1.7, .2, .9)
        for u in ((0., l) if i == 2 else (l,) if i > 2 else (0.,)) if st < 2 else ():
            x, y, _ = P(u, 0, 0.)
            d = math.dist((x, y), c)
            d = ((x - c[0]) / d, (y - c[1]) / d) if y > 21 else (math.copysign(1., x - c[0]), 0.)
            G = lambda uu, z, v: (x + d[0] * (v - .1) - d[1] * uu, y + d[1] * (v - .1) + d[0] * uu, z)
            strebe(B, G, 0., F, 14.6, 1.1, .9, 6.)
    q([(*a, 14.6) for a in p], 'kupfer')
    d = ecken(c, 2.7, 8)
    for k in range(8):
        N.schraeg([(*d[k], 14.8), (*d[(k + 1) % 8], 14.8), (*c, 23.4)], 'bunt')
    if st < 2:
        N.dreh([(.22, 22.8), (.1, 24.6), (.3, 24.9), (.06, 25.2), (.06, 28.)] if st == 0 else [(.2, 22.8), (0, 28.)], 'eisen', n=4 if st == 0 else 3, mitte=c, zu=False)
        if st == 0:
            N.quader(c[0] - .7, c[1] - .05, 26.7, c[0] + .7, c[1] + .05, 26.85, 'eisen')
    # Dachreiter
    c = (MX, 9.)
    N.dreh([(1.5, 27.), (1.4, 33.), (1.7, 33.3), (1.7, 33.7), (1.35, 33.8), (1.3, 37.2), (1.75, 37.5), (1.1, 38.8), (.5, 45.), (.16, 49.), (.3, 49.4), (.06, 49.8), (.06, 53.4)] if st == 0 else [(1.5, 27.), (1.45, 37.4), (.5, 45.), (0, 52.)], 'schwarz', n=8 if st == 0 else 4, mitte=c, zu=False)
    if st == 0:
        N.dreh([(.02, 49.1), (.34, 49.4), (.02, 49.8)], 'gold', n=5, mitte=c, zu=False)
        N.quader(c[0] - .05, c[1] - .8, 51.9, c[0] + .05, c[1] + .8, 52.05, 'schwarz')
        N.quader(c[0] - .05, c[1] - .5, 52.6, c[0] + .05, c[1] + .5, 52.75, 'schwarz')
        for k in range(8):
            a = math.pi / 4 * (k + .5)
            P = lambda u, z, v: (c[0] + math.cos(a) * v - math.sin(a) * u, c[1] + math.sin(a) * v + math.cos(a) * u, z)
            licht(B, P, 0, 34.2, .62, 2.6, 1.32, 'tief')
            q([P(-.55, 37.3, 1.6), P(.55, 37.3, 1.6), P(0, 39., 1.3)], 'schwarz')
        N.dreh([(1.74, 33.3), (1.74, 33.6)], 'gold', n=8, mitte=c, zu=False)


def bau(B):
    B.aussen = True
    suedturm(B)
    westbau(B)
    langhaus(B)
    chor(B)


def matthias(lib, aus):
    lat, lon, nord = 47.502018, 19.034251, 68.6
    M = Mal('matthias-church', lib, aus, name='Matthias Church', gross=2.2, atlas=(2048, 1024, 512))
    stein = dict(hell=.62, farbe=(1.02, 1., .95), schmutz=.36, var=.16, streifen=.42, patina=.05, kante=0, dreck=(.085, .075, .062))
    stoffe_gotik(M, stein, gitterhell=.92)
    M.foto('quader', 'eu_hell', 4.8, einfarbig=True, **stein)
    M.foto('fensterg', 'eu_fenster', 4.5, hell=.085, farbe=(.96, 1., 1.06), schmutz=.25, var=.12, streifen=.2, kante=0, rau=.6)
    M.foto('bunt', 'eu_zsolnay', 6., hell=.150, schmutz=.25, var=.10, streifen=.20, patina=0, kante=0, rau=.7)
    M.foto('ziegel', 'eu_zsolnay', 6., hell=.10, schmutz=.3, var=.10, streifen=.20, patina=0, kante=0)
    M.foto('rose', 'eu_prag', 4.5, hell=.20, farbe=(1., 1., 1.), schmutz=.2, var=.08, streifen=.1, kante=0)
    M.foto('kupfer', 'eu_schar', 2.6, einfarbig=True, hell=.24, farbe=(.70, 1.08, .94), schmutz=.35, var=.18, streifen=.3, patina=.1, kante=0)
    M.foto('blei', 'eu_schar', 2.6, einfarbig=True, hell=.13, farbe=(.97, 1., 1.04), schmutz=.3, var=.15, streifen=.3, patina=.05, kante=0)
    M.farbton('eisen', (.045, .042, .040), rau=.6, schmutz=.3, var=.2, streifen=.2, kante=0, dichte=1.)
    M.farbton('schwarz', (.022, .022, .025), rau=.45, schmutz=.3, var=.2, streifen=.2, kante=0, dichte=1.)
    M.farbton('gold', (.72, .48, .12), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=1.5)
    M.farbton('glas', (.040, .036, .034), rau=.55, schmutz=.2, var=.25, streifen=.1, kante=0, dichte=1.)
    M.farbton('tief', (.11, .095, .075), rau=.9, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.6)
    M.farbton('dunkel', (.028, .025, .024), rau=.95, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.6)
    M.farbton('holz', (.075, .040, .024), rau=.6, schmutz=.3, var=.15, streifen=.2, kante=0, dichte=1.5)
    for st in (0, 1, 2):
        B = Gotik(M, 'matthias%d' % st, st)
        bau(B)
        stufe(M, st, B.N, (.06, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    ring = [(-12., -30.), (20., -30.5), (20., -20.5), (25., -20.5), (25., -10.5), (19., -10.5), (19.5, 18.), (17., 22.), (11.5, 22.), (11.5, 29.), (6., 34.5), (0., 34.5), (-4., 29.), (-10., 28.5), (-12., 32.), (-17., 32.), (-19.5, 28.), (-19.5, -20.5), (-12., -20.5)]
    M.fertig(lat, lon, nord, wikidata='Q493133', name_lokal='Mátyás-templom', sicht=6000, **boden([w(*p) for p in ring], 167.6, rand=2., saum=14.))


if __name__ == '__main__':
    a = argumente()
    matthias(a[0], a[1])
