# London: London Eye. Maße aus der Karte (136,5 m, Rad 135 m, Achse der Straße entlang der Themse) und aus Fotos (S/mark/europa/ref/eye): dreigurtiger Fachwerkring, 32 Glaskapseln außen, Speichenseile, zwei schräge Stützen, vier Abspannseile.
# Achsen: das Rad steht in der Ebene x = 0, +x zum Ufer (Stützen), -x zur Flussmitte.
# Aufruf: blender -b --factory-startup -P mark_london2.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, weltpunkt  # noqa: E402
from mark_dresden import boden, stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402

Z, RA, RI = 69.2, 60.4, 55.6                                      # Nabe, äußere Gurte, innerer Gurt


def rohr(B, p, q, r0, r1, n, mat, deckel=False):
    """Rohr von p nach q, außen glatt"""
    p, q = np.array(p, float), np.array(q, float)
    a = (q - p) / np.linalg.norm(q - p)
    u = np.cross(a, (0, 0, 1.) if abs(a[2]) < .9 else (1., 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(a, u)
    k = lambda c, r, i: tuple(c + r * (math.cos(math.tau * i / n) * u + math.sin(math.tau * i / n) * v))
    for i in range(n):
        B.q([k(p, r0, i), k(p, r0, i + 1), k(q, r1, i + 1), k(q, r1, i)], mat)
    if deckel:
        B.q([k(p, r0, i) for i in range(n)][::-1], mat)
        B.q([k(q, r1, i) for i in range(n)], mat)


def auge(B):
    st, q = B.st, B.q
    n = (64, 32, 32)[st]
    R = lambda r, w, x=0.: (x, r * math.sin(w), Z + r * math.cos(w))
    w = lambda i: math.tau * i / n
    gr = ((RA, 3.4, .30), (RA, -3.4, .30), (RI, 0., .36))
    for i in range(n):
        a, b = w(i), w(i + 1)
        if st < 2:
            for r, x, d in gr:
                rohr(B, R(r, a, x), R(r, b, x), d, d, 5 if st == 0 else 3, 'weiss')
        t = 64 / n * 1.2
        for (r0, x0, _), (r1, x1, _) in ((gr[0], gr[1]), (gr[0], gr[2]), (gr[1], gr[2])) if st < 2 else ((gr[0], gr[1]), ((RA, 0, 0), (RI, 0, 0))):
            q([R(r0, a, x0), R(r0, b, x0), R(r1, b, x1), R(r1, a, x1)], 'fachwerk', [(i * t, 0), (i * t + t, 0), (i * t + t, 1), (i * t, 1)])
        if st == 0:
            rohr(B, R(RA, a, -3.4), R(RA, a, 3.4), .16, .16, 4, 'weiss')
    # Speichen
    m = (64, 32, 32)[st]
    for i in range(m):
        a = math.tau * (i + .5) / m
        x = 3.6 if i % 2 else -3.6
        if st < 2:
            rohr(B, R(1.6, a + (.5 if i % 4 < 2 else -.5), x), R(RI, a), .06, .06, 3, 'seil')
        else:
            p0, p1 = R(1.6, a, x), R(RI, a)
            d = (0, math.cos(a) * .09, -math.sin(a) * .09)
            f = [tuple(p0[k] - d[k] for k in range(3)), tuple(p0[k] + d[k] for k in range(3)), tuple(p1[k] + d[k] for k in range(3)), tuple(p1[k] - d[k] for k in range(3))]
            q(f, 'seil')
            q(f[::-1], 'seil')
    # Kapseln: 8 m lang, 4 m dick, Glas mit weißen Ringen und dunklem Boden
    ns, nr = ((10, 8), (6, 6), (3, 4))[st]
    for i in range(32):
        a = math.tau * (i + .5) / 32
        c = R(RA + 3.4, a)
        prof = [(-4. * math.cos(math.pi * j / ns), 2.05 * math.sin(math.pi * j / ns) ** .62) for j in range(ns + 1)]
        P = lambda j, k: (c[0] + prof[j][0], c[1] + prof[j][1] * math.cos(math.tau * k / nr), c[2] + prof[j][1] * math.sin(math.tau * k / nr))
        for j in range(ns):
            for k in range(nr):
                f = [P(j, k), P(j + 1, k), P(j + 1, k + 1), P(j, k + 1)]
                f = f[:3] if j == 0 else f[:2] + f[3:] if j == ns - 1 else f
                unten = math.sin(math.tau * (k + .5) / nr) < -.6
                q(f[::-1], 'boden' if unten else 'kapsel')
        if st == 0:
            for x in (-1.75, 1.75):                               # Halteringe zum Rad hin
                e = [(x, 2.2 * math.cos(math.tau * k / 12), 2.2 * math.sin(math.tau * k / 12)) for k in range(12)]
                for (xa, ya, za), (xb, yb, zb) in zip(e, e[1:] + e[:1]):
                    q([(c[0] + x - .14, c[1] + ya, c[2] + za), (c[0] + x + .14, c[1] + ya, c[2] + za), (c[0] + x + .14, c[1] + yb, c[2] + zb), (c[0] + x - .14, c[1] + yb, c[2] + zb)], 'weiss')
        if st < 2:
            for x in (-1.75, 1.75):
                rohr(B, R(RA - .1, a, x * 1.6), R(RA + 1.4, a, x), .15, .15, 3, 'weiss')
    # Nabe, Achse, Stützen, Abspannung
    e = (16, 8, 5)[st]
    rohr(B, (-4.4, 0, Z), (4.4, 0, Z), 1.65, 1.65, e, 'weiss', True)
    for x in (-3.9, 3.9) if st < 2 else ():
        rohr(B, (x - .25, 0, Z), (x + .25, 0, Z), 2.3, 2.3, e, 'weiss', True)
    rohr(B, (4.4, 0, Z), (18.5, 0, Z), 1.25, 1.25, e, 'weiss', True)
    for s in (-1, 1):
        o, u = np.array((13., s * 1.4, Z - .6)), np.array((43., s * 19., -.6))
        k = [(0., .75), (.18, 1.35), (.5, 1.75), (.82, 1.35), (1., .8)] if st < 2 else [(0., .9), (.5, 1.75), (1., .9)]
        for (t0, r0), (t1, r1) in zip(k, k[1:]):
            rohr(B, o + (u - o) * t0, o + (u - o) * t1, r0, r1, e, 'weiss')
        klotz(B, lambda a, z, v: (u[0] + a, u[1] - v, z), -2.4, 2.4, -1., .9, -2., 2., 'beton', 'u')
        for y in (.5, 1.1) if st < 2 else (.8,):
            rohr(B, (18., s * y, Z + .4), (74., s * (6. + y * 4), 0.), .11, .11, 4 if st == 0 else 3, 'seil')
    if st < 2:
        klotz(B, lambda a, z, v: (74. + a, -v, z), -2., 2., -1., 1.2, -11., 11., 'beton', 'u')
        klotz(B, lambda a, z, v: (11.5 + a, -v, z), -3., 5., Z - 2.4, Z - 2.15, -1.8, 1.8, 'weiss')   # Wartungssteg unter der Achse
    # Einstieg am Ufer: Steg, Haltetürme mit Antrieb, Dach
    klotz(B, lambda a, z, v: (a, -v, z), -9., 13., 1.2, 2.0, -46., 46., 'beton')
    for s in (-1, 1):
        for x in (-7.2, 7.2):
            klotz(B, lambda a, z, v: (x + a, s * 27. - v, z), -1.1, 1.1, -6. if x < 0 else 0., 13.5, -1.4, 1.4, 'weiss', 'u')
        klotz(B, lambda a, z, v: (a, s * 27. - v, z), -8.3, -4.6, 9.5, 11.5, -5., 5., 'antrieb')
        klotz(B, lambda a, z, v: (a, s * 27. - v, z), 4.6, 8.3, 9.5, 11.5, -5., 5., 'antrieb')
        if st < 2:
            for y in range(12, 46, 8):                            # Pfähle im Fluss
                rohr(B, (-7.5, s * y, -7.), (-7.5, s * y, 1.2), .45, .45, 6, 'beton')
    if st == 0:
        for x, y0, y1 in ((-8.9, -46., 46.), (12.9, -46., 46.)):
            f = [(x, y0, 2.), (x, y1, 2.), (x, y1, 3.1), (x, y0, 3.1)]
            q(f, 'gelaender', [(0, 0), (70, 0), (70, 1), (0, 1)])


def london_eye(lib, aus):
    lat, lon, nord = 51.503342, -.119677, 7.
    M = Mal('london-eye', lib, aus, name='London Eye', gross=2.5, atlas=(1024, 512, 256))
    M.farbton('weiss', (.66, .68, .69), rau=.45, schmutz=.25, var=.05, streifen=.2, kante=0)
    M.farbton('seil', (.42, .44, .46), rau=.5, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.2)
    M.farbton('kapsel', (.14, .19, .22), rau=.12, schmutz=.05, var=.10, streifen=0, kante=0, dichte=1.)
    M.farbton('boden', (.30, .32, .33), rau=.5, schmutz=.2, var=.05, streifen=0, kante=0)
    M.farbton('antrieb', (.10, .11, .12), rau=.6, schmutz=.3, var=.1, streifen=0, kante=0)
    M.foto('beton', 'eu_glatt', 4.8, einfarbig=True, hell=.34, farbe=(1.02, 1., .95), schmutz=.4, var=.1, streifen=.3, kante=0)
    M.foto('fachwerk', 'eu_glatt', 4.8, einfarbig=True, hell=.62, farbe=(.97, 1., 1.02), schmutz=.1, var=.05, streifen=0, kante=0, dichte=.4, gitter=(1, 1.2, .055, .06))
    M.foto('gelaender', 'eu_glatt', 4.8, einfarbig=True, hell=.55, farbe=(.97, 1., 1.02), schmutz=.1, var=.05, streifen=0, kante=0, dichte=.3, gitter=(3, 1., .12, .10))
    for st in (0, 1, 2):
        B = Gotik(M, 'auge%d' % st, st)
        auge(B)
        stufe(M, st, B.N, (.05, .3, 1.))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q160659', name_lokal='London Eye', sicht=6000, hoehe=5., grund=[w(*p) for p in ((-9., -68.), (13., -68.), (13., 68.), (-9., 68.))])


if __name__ == '__main__':
    a = argumente()
    london_eye(a[0], a[1])
