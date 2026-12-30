# Burgruine Drachenfels auf ihrem Trachytfelsen über Königswinter: der gesprengte Bergfried (drei Wände, nach Südosten offen) und zwei Mauerreste nördlich davon.
# Das Höhenmodell glättet die Kuppe auf 270 m, der Fels darüber kommt deshalb mit dem Modell. Maße nach Fotos (Wikimedia Commons), frei nachgebaut.
# Achsen: x Ost, y Nord, z = 0 auf 269 m über dem Meer, Nullpunkt: Bergfried. Aufruf: blender -b --factory-startup -P mark_drachenfels.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_bau import welt  # noqa: E402

LAT, LON, NULL = 50.66532, 7.21014, 269.
TAB = zufall(1138).uniform(-1, 1, 8192)


def rau(s, k):
    """Glattes Rauschen, -1 bis 1"""
    s += k * 37.7
    i = math.floor(s)
    f = s - i
    f = f * f * (3 - 2 * f)
    return float(TAB[i % 8192] * (1 - f) + TAB[(i + 1) % 8192] * f)


def rau2(x, y, k):
    j = math.floor(y)
    f = y - j
    f = f * f * (3 - 2 * f)
    return rau(x, k + 3.3 * j) * (1 - f) + rau(x, k + 3.3 * (j + 1)) * f


def oben(x, y):
    """Höhe der Felsoberseite: am Bergfried 14 m, nach Norden abfallend"""
    t = max(0., min(1., (y - 8.) / 16.))
    return 14. - 5. * t * t * (3 - 2 * t) + .5 * rau2(x / 5., y / 5., 3) * min(1., max(0., math.hypot(x, y) - 8.) / 5.)


def fels(N, st):
    """Der Fels: steile, senkrecht geklüftete Wände auf einem länglichen Grundriss, oben fast eben"""
    n, h = ((84, 9), (40, 5), (18, 3))[st]
    ringe = []
    for i in range(n):
        w = 2 * math.pi * i / n
        c, s = math.cos(w), math.sin(w)
        r0 = 1. / math.hypot(c / 15., s / (27. if s > 0 else 14.)) * (1 + .13 * rau2(c * 2.2, s * 2.2, 7)) + 1.
        kluft = 1.5 * rau2(w * 7, 0., 11) * (st < 2) + (.9 * abs(rau(w * 16, 17)) if st == 0 else 0.)
        l = []
        for j in range(h + 1):
            t = j / h                                                     # 0 oben am Rand, 1 unten im Boden
            q1, q2 = .30 + .14 * rau2(c * 2.6, s * 2.6, 51), .62 + .12 * rau2(c * 2.6, s * 2.6, 53)                # zwei Absätze, nicht überall gleich hoch
            stufe = (1.6 + 1.6 * rau2(c * 3., s * 3., 57)) * max(0., min(1., (t - q1) / .10)) + (2.4 + 2.2 * rau2(c * 3., s * 3., 59)) * max(0., min(1., (t - q2) / .11))
            r = r0 + stufe + 3.5 * t ** 2 - kluft * (1 - .4 * t) + (.7 * rau2(w * 11, t * 5, 23) if 0 < j < h and st == 0 else 0.)
            x, y = c * r, s * r
            z = oben(c * r0, s * r0) * (1 - t) - 15. * t + (.8 * rau2(w * 9, t * 4, 31) if 0 < j < h else -.4)
            l.append(N.punkt((x, y, z)))
        ringe.append(l)
    def flachheit(q):
        a, b, c = (N.v[k] for k in q)
        u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
        n_ = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        return n_[2] / (math.hypot(*n_) or 1.)

    def dreieck(*q):
        N.flaeche(list(q), 'gras' if flachheit(q) > .80 else 'fels')
    for a, b in zip(ringe, ringe[1:] + ringe[:1]):
        for j in range(h):
            dreieck(a[j], b[j + 1], b[j]), dreieck(a[j], a[j + 1], b[j + 1])
    # Oberseite: Ringe nach innen
    k = (4, 2, 1)[st]
    lagen = [[r[0] for r in ringe]]
    for q in range(1, k + 1):
        f = 1 - q / (k + .5)
        lagen.append([N.punkt((x * f, y * f, oben(x * f, y * f))) for x, y, _ in (N.v[r[0]] for r in ringe)])
    for a, b in zip(lagen, lagen[1:]):
        for i in range(n):
            j = (i + 1) % n
            dreieck(a[i], a[j], b[j]), dreieck(a[i], b[j], b[i])
    m = N.punkt((0., 3., oben(0., 3.)))
    for i in range(n):
        dreieck(lagen[-1][i], lagen[-1][(i + 1) % n], m)


def mauer(N, a, b, dick, z0, hoch, zelle, fenster=(), saat=1, links=True, rechts=True):
    """Bruchsteinwand von a nach b (außen rechts der Laufrichtung), Oberkante hoch(u) in m über z0. Aus Zellen, damit Krone und Bruchkanten zackig ausbrechen"""
    L = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = uy, -ux
    top = max(hoch(L * i / 20) for i in range(21))
    n, m = max(2, round(L / zelle)), max(2, round(top / zelle))
    du, dv = L / n, top / m
    da = [[(j + .5) * dv < hoch((i + .5) * du) and not any(f[0] < (i + .5) * du < f[1] and f[2] < (j + .5) * dv < f[3] for f in fenster) for j in range(m)] for i in range(n)]
    offen = lambda i, j: j >= 0 and not (0 <= i < n and j < m and da[i][j])
    P = {}

    def p(i, j, tief):
        if (i, j, tief) not in P:
            rand = sum(offen(q, r) for q in (i - 1, i) for r in (j - 1, j)) if 0 < i < n else 0          # Ausbruchkanten verschoben, Ecken des Baus fest
            s = i * 1.7 + j * 2.3 + saat * 11
            k = .08 if any(f[0] - du < i * du < f[1] + du and f[2] - dv < j * dv < f[3] + dv for f in fenster) else .43    # Fensterkanten bleiben gerade
            u, v = i * du + (k * du * rau(s, 41) if rand else 0.), j * dv + (k * dv * rau(s, 43) if rand and j else 0.)
            t = tief * dick + (.13 * rau2(i * .9, j * .9, saat + tief * 5) if zelle < 1.2 else 0.)
            P[i, j, tief] = N.punkt((a[0] + ux * u - nx * t, a[1] + uy * u - ny * t, z0 + v))
        return P[i, j, tief]
    for i in range(n):
        for j in range(m):
            if not da[i][j]:
                continue
            q = lambda t: (p(i, j, t), p(i + 1, j, t), p(i + 1, j + 1, t), p(i, j + 1, t))
            A, I = q(0), q(1)
            N.flaeche(list(A), 'mauer')
            N.flaeche(list(I[::-1]), 'kern')
            if offen(i, j + 1):
                N.flaeche([A[3], A[2], I[2], I[3]], 'kern')
            if j and offen(i, j - 1):
                N.flaeche([A[1], A[0], I[0], I[1]], 'kern')
            if (i or links) and offen(i - 1, j):
                N.flaeche([A[0], A[3], I[3], I[0]], 'kern')
            if (i < n - 1 or rechts) and offen(i + 1, j):
                N.flaeche([A[2], A[1], I[1], I[2]], 'kern')


def drachenfels(lib, aus):
    M = Mal('drachenfels-ruine', lib, aus, name='Burgruine Drachenfels', atlas=(2048, 1024, 512), gross=1.)
    kw = dict(einfarbig=True, schmutz=.45, var=.14, dreck=(.10, .09, .07))
    M.foto('mauer', 'castle_wall_slates', 3.4, hell=.40, farbe=(1.08, 1., .86), rau=1., streifen=.45, moos=.05, **kw)
    M.foto('kern', 'medieval_wall_01', 4., hell=.36, farbe=(1.08, 1., .88), rau=1., streifen=.4, moos=.08, **kw)
    M.foto('fels', 'cliff_side', 12., hell=.33, farbe=(1.16, 1., .80), rau=1., streifen=.55, moos=.15, **kw)
    M.foto('gras', 'Grass001', 3.2, streu=True, hell=.11, farbe=(.90, 1.06, .45), rau=1., streifen=0., moos=.3, **kw)
    for st in (0, 1, 2):
        N = M.netz('ruine%d' % st)
        fels(N, st)
        z = (.95, 1.9, 3.9)[st]
        H, B, T = 25., 5.5, 1.9                                                          # Höhe, halbe Breite außen, Wanddicke
        zinne = lambda u: 1.3 * (st < 2 and math.floor(u / 1.9) % 2)
        g = 13.
        # Westwand und Nordwand stehen voll, die Ostwand bricht nach Süden ab, von der Südwand steht nur die Ecke. Lauf gegen den Uhrzeigersinn, außen rechts
        mauer(N, (-B, B), (-B, -B), T, g, lambda u: H - 1. + zinne(u) - 2.2 * max(0., (u - 8.6) / 2.4), z, [(4.6, 6.4, 18.2, 20.6), (5., 6.2, 9.5, 11.2)], 1)
        mauer(N, (B, B), (-B + T, B), T, g, lambda u: H - 2.2 + zinne(u + 1.) - 3. * max(0., (2.6 - u) / 2.6), z, [(3.4, 5.2, 17.5, 19.8), (4.2, 5.4, 8.8, 10.4)], 2, rechts=False)
        mauer(N, (B, -B), (B, B - T), T, g, lambda u: max(2., 3.4 + 17. * max(0., min(1., (u - 3.) / 5.8)) ** .8 + 1.2 * rau(u * .9, 61)), z, [(6.1, 7.5, 9., 11.)], 3, rechts=False)
        mauer(N, (-B + T, -B), (B - T, -B), T, g, lambda u: max(1.4, 17. - 7.5 * u + 1.5 * rau(u * .8, 67)), z, [], 4, links=False, rechts=False)
        # Mauerreste im Norden
        zN = 8.
        mauer(N, (-5.4, 23.), (-6.2, 17.6), 1.7, zN, lambda u: 11.5 - 1.1 * abs(u - 2.2) + .8 * rau(u, 71), z, [(2., 3.2, 5.6, 7.4)], 5)
        mauer(N, (-6.6, 14.6), (-6.9, 11.2), 1.7, zN, lambda u: 12.6 - .8 * u + .6 * rau(u, 73), z, [], 6)
        mauer(N, (4., 20.), (-1., 21.), 1.4, zN, lambda u: 4.6 + 1.4 * rau(u, 79), z, [], 7)
        M.stufe(st, N, kaefig=(.2, .9, 2.5)[st])
    w = welt(LAT, LON, 0.)
    n = 28
    grund = [w(math.cos(q) * 24., 5. + math.sin(q) * (33. if math.sin(q) > 0 else 26.)) for q in (2 * math.pi * i / n for i in range(n))]
    # freie Sicht: kein Wald zwischen der letzten Steigung und dem Fels
    sicht = [(-158., 92.), (-112., 90.), (-30., 50.), (24., 48.), (29., -30.), (8., -58.), (-14., -84.), (-28., -58.), (-34., -34.), (-42., -8.), (-55., 12.), (-76., 25.), (-100., 36.), (-124., 43.), (-146., 56.)]
    M.fertig(LAT, LON, 0., wikidata='Q22676903', sicht=6000, hoehe=NULL, grund=grund, weg=[[w(*p) for p in sicht]], ao=.8)


if __name__ == '__main__':
    a = argumente()
    drachenfels(a[0], a[1])
