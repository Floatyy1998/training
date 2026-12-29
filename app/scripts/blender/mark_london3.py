# London: The Shard und 30 St Mary Axe. Maße aus der Karte (Teile mit Höhen) und aus Fotos (S/mark/europa/ref/shard, ref/gherkin).
# Aufruf: blender -b --factory-startup -P mark_london3.py -- <Texturensammlung> <Ausgabeordner> [shard|gherkin]
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, weltpunkt  # noqa: E402
from mark_dresden import boden, stufe  # noqa: E402
from mark_london2 import rohr  # noqa: E402

# ---------- The Shard ----------
# acht Glasscherben gegen den Uhrzeigersinn: Fußlinie a-b, Mitte der oberen Kante, Höhe, Breite oben
SCH = [((17.4, -17.4), (28.6, 10.3), (3., 4.2), 290., 5.), ((27.9, 15.4), (11.6, 29.9), (1.2, 9.8), 306., 6.), ((12.8, 33.1), (-6.9, 43.2), (-3.6, 18.), 252., 5.5), ((-6.9, 43.2), (-30.5, 22.5), (-6.4, 11.), 309.6, 6.5),
       ((-29., 19.6), (-38.9, -2.6), (-13.4, 7.), 260., 7.), ((-39.6, -4.), (-21., -16.1), (-14.6, 1.4), 235., 4.5), ((-21.3, -16.2), (-1.1, -29.8), (-7.6, 1.), 304., 6.), ((-1.1, -29.8), (16., -18.8), (-.6, -3.), 254., 6.)]
UMR = [(22.5, -51.3), (31.5, -32.1), (16., -18.8), (17.4, -17.4), (22.3, -21.), (34.4, -5.5), (25.2, 1.9), (25., 8.6), (27.9, 15.4), (11.6, 29.9), (12.8, 33.1), (-6.9, 43.2), (-30.5, 22.5), (-29., 19.6), (-39.6, -4.), (-21.3, -16.2), (-1.1, -29.8), (4.9, -35.2)]


def scherben():
    """Ebene je Scherbe: Fußpunkt, Richtung, Neigung nach innen je Meter Höhe; dazu linke und rechte Kante als Gerade über die Höhe"""
    r = []
    for a, b, c, h, w in SCH:
        a, b, c = (np.array(p) for p in (a, b, c))
        l = float(np.linalg.norm(b - a))
        d = (b - a) / l
        n = np.array((-d[1], d[0]))                                # nach innen
        m = float((c - a) @ d)
        r.append((a, d, n, float((c - a) @ n) / h, h, ((0., (m - w / 2) / h), (l, (m + w / 2 - l) / h))))
    return r


def shard(B):
    st, q = B.st, B.q
    K = 48.
    for i, (a, d, n, s, h, ((l0, l1), (r0, r1))) in enumerate(scherben()):
        fuge = .35
        def P(z, seite, tief=0.):
            l, r = l0 + l1 * z + fuge, r0 + r1 * z - fuge
            if r - l < 2.2:
                m = (l + r) / 2
                l, r = m - 1.1, m + 1.1
            t = l if seite == 0 else r
            p = a + d * t + n * (s * z + tief)
            return (float(p[0]), float(p[1]), z), t
        lang = math.hypot(1., s)
        zz = [0., 5.] + [h * j / (14, 5, 2)[st] for j in range(1, (14, 5, 2)[st] + 1)]
        for z0, z1 in zip(zz, zz[1:]):
            e = [P(z0, 0), P(z0, 1), P(z1, 1), P(z1, 0)]
            q([p for p, _ in e], 'glas' if z0 else 'eingang', [(t / K + i * .37, p[2] * lang / K) for p, t in e])
            if st < 2:                                             # Kanten der Scherbe: 1,3 m tief, dunkel
                for sd in (0, 1):
                    f = [P(z0, sd, 1.3)[0], P(z0, sd)[0], P(z1, sd)[0], P(z1, sd, 1.3)[0]]
                    q(f if sd == 0 else f[::-1], 'kante')
            if z1 > 236.:                                          # Rückseiten der freien Spitzen
                y0 = max(z0, 225.)
                e = [P(y0, 1, .25), P(y0, 0, .25), P(z1, 0, .25), P(z1, 1, .25)]
                q([p for p, _ in e], 'innen', [(t / K, p[2] / K) for p, t in e])
    # dunkler Kern hinter den Fugen bis zur letzten Decke
    E = scherben()
    def ring(z, t):
        m = np.array((-4.6, 6.4))
        o = []
        for i in range(8):                                         # Mitte der Fuge zwischen zwei Scherben, etwas nach innen
            a, d, n, s, h, ((l0, l1), _) = E[i]
            a2, d2, n2, s2, _, (_, (r0, r1)) = E[i - 1]
            p = (a + d * (l0 + l1 * z) + n * s * z + a2 + d2 * (r0 + r1 * z) + n2 * s2 * z) / 2
            v = m - p
            o.append(tuple(p + v / np.linalg.norm(v) * t) + (z,))
        return o
    zs = (0., 60., 120., 180., 234.) if st == 0 else (0., 120., 234.)
    for z0, z1 in zip(zs, zs[1:]):
        u, o = ring(z0, 1.7), ring(z1, 1.7)
        for i in range(8):
            l = math.dist(u[i][:2], u[(i + 1) % 8][:2]) / K
            q([u[i], u[(i + 1) % 8], o[(i + 1) % 8], o[i]], 'kern', [(0, z0 / K), (l, z0 / K), (l, z1 / K), (0, z1 / K)])
    q(ring(234., 1.7), 'dach')
    # Stahlspitze: Kern mit Decken und schrägen Stielen zwischen den offenen Scherben
    if st < 2:
        m = (-4.4, 6.6)
        for x, y in ((-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6)):
            rohr(B, (m[0] + x, m[1] + y, 234.), (m[0] + x * .45, m[1] + y * .45, 292.), .28, .2, 4 if st == 0 else 3, 'stahl')
        for j, z in enumerate(range(240, 292, 6 if st == 0 else 13)):
            g = 3.7 - (z - 234) / 58 * 2.2
            e = [(m[0] - g, m[1] - g), (m[0] + g, m[1] - g), (m[0] + g, m[1] + g), (m[0] - g, m[1] + g)]
            q([(x, y, z + .35) for x, y in e], 'stahl')
            q([(x, y, z) for x, y in e[::-1]], 'stahl')
            for (xa, ya), (xb, yb) in zip(e, e[1:] + e[:1]):
                q([(xa, ya, z), (xb, yb, z), (xb, yb, z + .35), (xa, ya, z + .35)], 'stahl')
    # niedrige Flügel im Osten und Süden
    for r, h in (([(17.4, -17.4), (22.3, -21.), (34.4, -5.5), (25.2, 1.9)], 74.), ([(-1.1, -29.8), (4.9, -35.2), (22.5, -51.3), (31.5, -32.1), (16., -18.8)], 70.)):
        for (xa, ya), (xb, yb) in zip(r, r[1:] + r[:1]):
            l = math.dist((xa, ya), (xb, yb))
            q([(xa, ya, 5.), (xb, yb, 5.), (xb, yb, h), (xa, ya, h)], 'glas', [(0, 5 / K), (l / K, 5 / K), (l / K, h / K), (0, h / K)])
            q([(xa, ya, 0.), (xb, yb, 0.), (xb, yb, 5.), (xa, ya, 5.)], 'eingang')
        q([(x, y, h - 1.2) for x, y in r], 'dach')
        if st < 2:
            for (xa, ya), (xb, yb) in zip(r, r[1:] + r[:1]):
                q([(xb, yb, h - 1.2), (xa, ya, h - 1.2), (xa, ya, h), (xb, yb, h)], 'kante')


def the_shard(lib, aus):
    lat, lon, nord = 51.504408, -.086438, 0.
    M = Mal('the-shard', lib, aus, name='The Shard', gross=4., atlas=(2048, 1024, 512))
    M.foto('glas', 'eu_scherbe', 48., schmutz=0, var=.05, streifen=0, patina=0, kante=0)
    M.foto('innen', 'eu_scherbe', 48., hell=.30, schmutz=0, var=.05, streifen=0, patina=0, kante=0, dichte=.5)
    M.farbton('eingang', (.030, .040, .050), rau=.15, schmutz=0, var=.2, streifen=0, kante=0, dichte=.4)
    M.farbton('kante', (.30, .36, .40), rau=.35, schmutz=0, var=.05, streifen=0, kante=0, dichte=.3)
    M.foto('kern', 'eu_scherbe', 48., hell=.11, schmutz=0, var=.05, streifen=0, patina=0, kante=0, dichte=.3)
    M.farbton('stahl', (.46, .48, .49), rau=.5, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.4)
    M.farbton('dach', (.24, .25, .25), rau=.8, schmutz=.3, var=.1, streifen=0, kante=0, dichte=.3)
    for st in (0, 1, 2):
        B = Gotik(M, 'shard%d' % st, st)
        shard(B)
        stufe(M, st, B.N, (.05, .8, 2.))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q18536', name_lokal='The Shard', sicht=9000, **boden([w(*p) for p in UMR], 3.9, rand=3., saum=20.))


# ---------- 30 St Mary Axe ----------
PZ = (0., 8., 20.5, 37., 53.5, 70., 88., 106., 122., 136., 148., 158., 166., 172., 176.5, 179.2, 180.)
PR = (24.65, 25.1, 26.1, 27.2, 27.9, 28.15, 27.85, 26.7, 24.7, 22.0, 18.8, 15.6, 12.3, 9., 5.5, 2.3, 0.)
G = 4.15                                                           # Geschosshöhe


def halbmesser(z):
    m = np.gradient(np.array(PR[:-1]), np.array(PZ[:-1]))
    if z >= PZ[-2]:
        return PR[-2] * math.sqrt(max(0., (PZ[-1] - z) / (PZ[-1] - PZ[-2])))
    i = max(0, int(np.searchsorted(PZ, z, 'right')) - 1)
    h = PZ[i + 1] - PZ[i]
    t = (z - PZ[i]) / h
    return float((1 + 2 * t) * (1 - t) ** 2 * PR[i] + t * (1 - t) ** 2 * h * m[i] + t * t * (3 - 2 * t) * PR[i + 1] + t * t * (t - 1) * h * m[i + 1])


def gurke(B):
    st, q = B.st, B.q
    n = (72, 36, 18)[st]
    P = lambda z, w, d=0.: ((halbmesser(z) + d) * math.cos(w), (halbmesser(z) + d) * math.sin(w), z)
    zz = [2 * G * j / 2 for j in range(2, 39)] + [160.5, 163.5, 166.5, 169.5, 172., 174.5, 176.5, 178.2, 179.2] if st == 0 else [G * j for j in ((2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35, 38) if st == 1 else (0, 8, 17, 25, 32, 38))] + ([163., 168., 173., 177., 179.2] if st == 1 else [168., 176.])
    for z0, z1 in zip(zz, zz[1:]):
        mat = 'haut' if z1 < 36.5 * G else 'kuppel'
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n
            q([P(z0, a), P(z0, b), P(z1, b), P(z1, a)], mat, [(6 * i / n, z0 / 12 / G), (6 * (i + 1) / n, z0 / 12 / G), (6 * (i + 1) / n, z1 / 12 / G), (6 * i / n, z1 / 12 / G)])
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n
        q([P(zz[-1], a), P(zz[-1], b), (0, 0, 180.)], 'gurt')
    # Ring am Fuß der Kuppel mit Geländer
    z = 36 * G
    for z0, z1, d in ((z - .9, z + .1, .45), (z + 1.0, z + 1.25, .75)) if st < 2 else ():
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n
            r = halbmesser(z) + d
            k = lambda w, zq, rq: (rq * math.cos(w), rq * math.sin(w), zq)
            q([k(a, z0, r), k(b, z0, r), k(b, z1, r), k(a, z1, r)], 'ring')
            q([k(a, z1, r), k(b, z1, r), k(b, z1, r - d - .3), k(a, z1, r - d - .3)], 'ring')
            q([k(b, z0, r), k(a, z0, r), k(a, z0, r - d - .1), k(b, z0, r - d - .1)], 'ring')
    if st == 2:
        return
    # Erdgeschoss: zurückgesetzte Halle, die Haut endet in Rautenzacken auf weißen V-Stützen
    z = 2 * G
    for i in range(36):
        a, b = math.tau * i / 36, math.tau * (i + 1) / 36
        k = lambda w, zq, rq: (rq * math.cos(w), rq * math.sin(w), zq)
        q([k(a, 0, 22.2), k(b, 0, 22.2), k(b, z, 22.2), k(a, z, 22.2)], 'halle')
        q([k(b, z, 25.2), k(a, z, 25.2), k(a, z, 22.2), k(b, z, 22.2)], 'gurt')
        p, o = ((a, 0.), (b, z)) if i % 2 else ((b, 0.), (a, z))
        rohr(B, P(p[1], p[0], .1), P(o[1], o[0], .1), .42, .42, 6 if st == 0 else 3, 'gurt')
        if i % 2:                                                  # Glas zwischen den beiden Beinen eines V, darunter offene Dreiecke
            c, l = math.tau / 36, 1 / 12 / G
            q([P(z, a - c), P(.4, a), P(z, a + c)], 'haut', [(6 * (a - c) / math.tau, z * l), (6 * a / math.tau, 0.), (6 * (a + c) / math.tau, z * l)])


def gherkin(lib, aus):
    lat, lon, nord = 51.514475, -.080387, 0.
    M = Mal('30-st-mary-axe', lib, aus, name='30 St Mary Axe', gross=3., atlas=(2048, 1024, 512))
    M.foto('haut', 'eu_gurke', 49.8, schmutz=0, var=.04, streifen=0, patina=0, kante=0)
    M.foto('kuppel', 'eu_gurke', 49.8, einfarbig=True, hell=.24, farbe=(.93, 1., 1.06), schmutz=0, var=.04, streifen=0, patina=0, kante=0)
    M.farbton('ring', (.045, .050, .056), rau=.45, schmutz=0, var=.05, streifen=0, kante=0, dichte=.4)
    M.farbton('gurt', (.60, .63, .64), rau=.45, schmutz=.1, var=.04, streifen=0, kante=0, dichte=.4)
    M.farbton('halle', (.030, .042, .052), rau=.12, schmutz=0, var=.2, streifen=0, kante=0, dichte=.3)
    for st in (0, 1, 2):
        B = Gotik(M, 'gurke%d' % st, st)
        gurke(B)
        stufe(M, st, B.N, (.05, .5, 1.6))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q191161', name_lokal='30 St Mary Axe', sicht=7000, **boden([w(29.5 * math.cos(math.tau * i / 24), 29.5 * math.sin(math.tau * i / 24)) for i in range(24)], 14.6, rand=3., saum=20.))


if __name__ == '__main__':
    a = argumente()
    {'the_shard': the_shard, 'gherkin': gherkin}[a[2] if len(a) > 2 else 'the_shard'](a[0], a[1])
