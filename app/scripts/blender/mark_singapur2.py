# Wahrzeichen Singapur, zweiter Teil: ArtScience Museum (Lotus aus zehn Blättern), Riesenrad, Helixbrücke, Esplanade mit den Stachelkuppeln, Merlion. Umrisse aus der Karte (OSM, ODbL), Höhen und Formen nach Fotos.
# Achsen: x nach Osten, y nach Norden, z oben, Meter. Aufruf: blender -b --factory-startup -P mark_singapur2.py -- <Texturensammlung> <Ausgabeordner> <funktion,…>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_pudong import GLAS, METALL, _rohr  # noqa: E402
from mark_streifen import STREIFEN, grund_eben  # noqa: E402
from mark_teile_asien import UNTEN, MalA, arbeite, welt  # noqa: E402

WEISS = dict(schmutz=.12, var=.05, streifen=.10, kante=0., dichte=.8)


def _kreis(w, x, y, r, n=16):
    return [w(x + math.cos(2 * math.pi * k / n) * r, y + math.sin(2 * math.pi * k / n) * r) for k in range(n)]


# ---------- ArtScience Museum ----------
LOTUS = (1.286063, 103.859248, 0.)
# Blatt: Richtung (Grad ab Ost gegen den Uhrzeiger), Reichweite, Höhe der Spitze, halbe Breite an der dicksten Stelle. Das höchste zeigt nach Norden, im Uhrzeigersinn werden sie kleiner (Foto von der Helixbrücke)
BLAETTER = [(88., 35., 60., 11.4), (38., 36., 56., 11.4), (-3., 40., 48., 11.2), (-44., 43., 40., 10.8), (-85., 45., 33., 10.4), (-122., 37., 27., 9.6), (-156., 38., 23., 9.0), (177., 39., 21., 8.6), (149., 40., 24., 8.8), (120., 39., 30., 9.4)]


def _blatt(N, st, w, R, H, B, nr):
    """Ein Blatt: gebogener Rumpf mit gewölbter Außenhaut, flacherer Innenseite und schräg abgeschnittener, verglaster Spitze"""
    n, m = (16, 9, 5)[st], (8, 5, 3)[st]
    c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
    r0, z0, ende = 2.0, 6.5, math.radians(100. if H > 38 else 78.)
    ringe = []
    for i in range(n + 1):
        t = i / n
        a = ende * t
        r = r0 + (R - r0) * math.sin(a) / (1. if ende > math.pi / 2 else math.sin(ende))
        z = z0 + (H - z0) * (1 - math.cos(a)) / (1 - math.cos(ende))
        dr, dz = (R - r0) * math.cos(a), (H - z0) * math.sin(a) / (1 - math.cos(ende))
        l = math.hypot(dr, dz) or 1.
        nr_, nz = dz / l, -dr / l  # nach außen und unten
        b = B * (.30 + .70 * math.sin(min(1., t / .62) * math.pi / 2) ** 1.1) * (1. - .38 * max(0., (t - .62) / .38) ** 1.6)
        woelb, dick = b * .40, min(6.8, 2.6 + b * .42) * (1. - .30 * t)
        ring = []
        for k in range(m + 1):  # Außenhaut von rechts nach links
            f = 1. - 2. * k / m
            ring.append((b * f, woelb * (1 - abs(f) ** 2.2)))
        ring += [(-b * .80, -dick), (0., -dick * .86), (b * .80, -dick)]  # Innenseite
        ringe.append([((r + nr_ * v) * c - u * s, (r + nr_ * v) * s + u * c, z + nz * v) for u, v in ring])
    q = len(ringe[0])
    br = N.mal.mats['haut']['breite']
    lauf = [0.]
    for A, B_ in zip(ringe, ringe[1:]):
        lauf.append(lauf[-1] + math.dist(A[m // 2], B_[m // 2]))
    for i, (A, B_) in enumerate(zip(ringe, ringe[1:])):
        um = [0.]
        for k in range(q):
            um.append(um[-1] + math.dist(B_[k], B_[(k + 1) % q]))
        for k in range(q):
            j = (k + 1) % q
            N.flaeche([A[j], A[k], B_[k], B_[j]], 'haut', uv=[(um[k + 1] / br, lauf[i] / br), (um[k] / br, lauf[i] / br), (um[k] / br, lauf[i + 1] / br), (um[k + 1] / br, lauf[i + 1] / br)])
    T = ringe[-1]
    mitte = tuple(sum(p[k] for p in T) / q for k in range(3))
    innen = [tuple(e + (g - e) * .10 for e, g in zip(p, mitte)) for p in T]
    for k in range(q):
        j = (k + 1) % q
        N.flaeche([T[j], T[k], innen[k], innen[j]], 'haut')
        N.flaeche([innen[j], innen[k], mitte], 'glas')
    if nr == 1 and st < 2:  # das einzelne Fenster in der Flanke
        A, B_ = ringe[int(n * .42)], ringe[int(n * .42) + 1]
        p = [A[1], A[0], B_[0], B_[1]]
        z = tuple(sum(e[k] for e in p) / 4 for k in range(3))
        d = (z[0] - c * 20., z[1] - s * 20., 0.)
        l = math.hypot(d[0], d[1])
        o = (d[0] / l * .10, d[1] / l * .10, -.05)
        N.flaeche([tuple(z[k] + (e[k] - z[k]) * .8 + o[k] for k in range(3)) for e in p], 'glas')


def _lotus(M, st):
    N = M.netz('lotus%d' % st)
    for i, (w, R, H, B) in enumerate(BLAETTER):
        _blatt(N, st, w, R, H, B, i)
    n = (24, 14, 8)[st]
    N.dreh([(8.5, 6.0), (13.5, 9.2), (15., 12.5)], 'haut', n=n, zu=False)  # Schale, in der die Blätter zusammenlaufen
    N.dreh([(7.2, UNTEN), (7.2, 7.)], 'glas', n=n, zu=False)  # verglastes Erdgeschoss
    N.dreh([(17.5, UNTEN), (17.5, .45), (16.9, .45), (16.9, .2), (0., .2)], 'stein', n=n, zu=False)
    if st < 2:
        for k in range(10):
            a = 2 * math.pi * (k + .5) / 10
            b = a + 2 * math.pi / 10
            u, o = (math.cos(a) * 13.2, math.sin(a) * 13.2, 0.), (math.cos(a) * 12.4, math.sin(a) * 12.4, 9.6)
            _rohr(N, u, o, .42, (8, 5)[st], 'stahl')
            if st == 0 and k % 2 == 0:  # Gitterstreben zwischen je zwei Stützen
                v, p = (math.cos(b) * 13.2, math.sin(b) * 13.2, 0.), (math.cos(b) * 12.4, math.sin(b) * 12.4, 9.6)
                for f0, f1 in ((0., .33), (.33, .66), (.66, 1.)):
                    X = lambda q0, q1, f: tuple(e + (g - e) * f for e, g in zip(q0, q1))
                    _rohr(N, X(u, o, f0), X(v, p, f1), .16, 4, 'stahl')
                    _rohr(N, X(v, p, f0), X(u, o, f1), .16, 4, 'stahl')
                    _rohr(N, X(u, o, f1), X(v, p, f1), .16, 4, 'stahl')
    return N


def lotus(lib, aus):
    M = MalA('artscience-museum', lib, aus, name='ArtScience Museum', gross=3., atlas=(2048, 1024, 512))
    M.foto('haut', 'asien_haustein', 9., einfarbig=True, hell=.60, farbe=(1.01, 1., .975), nk=.35, rau=.62, schmutz=.14, var=.05, streifen=.16, moos=0, kante=0, dichte=1.)
    M.farbton('glas', (.030, .042, .052), rau=.12, glanz=1., schmutz=.1, var=.08, streifen=0., kante=0., dichte=.5)
    M.farbton('stahl', (.11, .115, .12), rau=.55, **METALL)
    M.foto('stein', 'asien_haustein', 6., einfarbig=True, hell=.36, farbe=(1.02, 1., .95), rau=.9, schmutz=.3, var=.1, streifen=.1, moos=0, kante=0, dichte=.4)
    for st in (0, 1, 2):
        M.stufe(st, _lotus(M, st), kaefig=(.3, .8, 1.6)[st])
    w = welt(*LOTUS)
    M.fertig(*LOTUS, licht=[1.6, 1.55, 1.45], wikidata='Q4797757', name_lokal='ArtScience Museum', deckt=['artscience-museum'], sicht=5000, grund=_kreis(w, 0., 0., 49.), hoehe=4., eben=[grund_eben(_kreis(w, 0., 0., 49.), 4.), STREIFEN['sg_garten']])


# ---------- Singapore Flyer ----------
RAD = (1.289405, 103.863126, 51.8)  # +y des Modells zeigt in die Radebene
NABE, RR = 90., 73.


def _flyer(M, st):
    N = M.netz('flyer%d' % st)
    n = (84, 56, 28)[st]
    P = lambda a, r, x: (x, math.cos(a) * r, NABE + math.sin(a) * r)
    W = [2 * math.pi * i / n for i in range(n + 1)]
    seg = (6, 4, 3)[st]
    for x in (-2., 2.):
        for r, d in ((RR, .42), (RR - 3.2, .26)) if st < 2 else ((RR - 1.4, 1.1),):
            for a, b in zip(W, W[1:]):
                _rohr(N, P(a, r, x), P(b, r, x), d, seg, 'stahl')
    if st < 2:
        for i, (a, b) in enumerate(zip(W, W[1:])):  # Leiter und Fachwerk des Kranzes
            _rohr(N, P(a, RR, -2.), P(a, RR, 2.), .20, 4, 'stahl')
            if st == 0:
                k = 1 if i % 2 else -1
                _rohr(N, P(a, RR - 3.2, -2.), P(a, RR - 3.2, 2.), .14, 3, 'stahl')
                _rohr(N, P(a, RR, -2. * k), P(b, RR, 2. * k), .13, 3, 'stahl')
                for x in (-2., 2.):
                    _rohr(N, P(a, RR if i % 2 else RR - 3.2, x), P(b, RR - 3.2 if i % 2 else RR, x), .13, 3, 'stahl')
    # Speichen: gespannte Seile von beiden Nabenscheiben
    s = (56, 28, 14)[st]
    for i in range(s):
        a = 2 * math.pi * (i + .5) / s
        x = 7.2 if i % 2 else -7.2
        _rohr(N, P(a + (.05 if i % 4 < 2 else -.05), 1.5, x), P(a, RR - 3.2, -x * .28), (.085, .11, .16)[st], 3, 'seil')
    # Nabe
    f = (20, 12, 8)[st]
    ring = lambda x, r: [(x, math.cos(2 * math.pi * i / f) * r, NABE + math.sin(2 * math.pi * i / f) * r) for i in range(f)]
    pr = [(-11., 1.3), (-7.8, 1.3), (-7.8, 2.4), (-6.8, 2.4), (-6.8, 1.35), (6.8, 1.35), (6.8, 2.4), (7.8, 2.4), (7.8, 1.3), (11., 1.3)]
    R_ = [ring(*q) for q in pr]
    for A, B in zip(R_, R_[1:]):
        for i in range(f):
            j = (i + 1) % f
            N.flaeche([A[i], A[j], B[j], B[i]], 'stahl')
    N.flaeche(R_[0][::-1], 'stahl')
    N.flaeche(R_[-1], 'stahl')
    # Stützen: je Seite zwei schräge Rohre, unten 2,85 m dick, dazu Abspannseile quer zum Rad
    for sx in (-1, 1):
        for sy in (-1, 1):
            _rohr(N, (sx * 19., sy * 25., UNTEN), (sx * 9.2, sy * 1.2, NABE - .4), 1.42, (12, 8, 5)[st], 'stahl')
        if st < 2:
            for sy in (-1, 1):
                for v in (0., 1.2):
                    _rohr(N, (sx * (62. + v), sy * 12., 0.), (sx * 10.6, sy * .5, NABE + .6), .10, 3, 'seil')
    # 28 Kabinen, außen neben dem Kranz, bleiben waagrecht
    for i in range(28):
        a = 2 * math.pi * i / 28
        x, y, z = P(a, RR + 2.6, 0.)
        k, l = (10, 6, 4)[st], 3.6
        kp = [(-l, .7), (-l * .86, 1.72), (l * .86, 1.72), (l, .7)] if st < 2 else [(-l, 1.6), (l, 1.6)]
        Q = [[(x + u, y + math.cos(2 * math.pi * (e + .5) / k) * r, z + math.sin(2 * math.pi * (e + .5) / k) * r) for e in range(k)] for u, r in kp]
        for A, B in zip(Q, Q[1:]):
            for e in range(k):
                j = (e + 1) % k
                unten = math.sin(2 * math.pi * (e + 1.) / k) < -.35
                N.flaeche([A[e], A[j], B[j], B[e]], 'kabine' if unten or st == 2 else 'glas')
        N.flaeche(Q[0][::-1], 'kabine')
        N.flaeche(Q[-1], 'kabine')
        if st == 0:
            for u in (-2.2, 2.2):  # Tragringe
                G = [(x + u, y + math.cos(2 * math.pi * e / 12) * 1.95, z + math.sin(2 * math.pi * e / 12) * 1.95) for e in range(13)]
                for p, q in zip(G, G[1:]):
                    _rohr(N, p, q, .10, 3, 'stahl')
    # Empfangsbau unter dem Rad: drei runde Geschosse mit Glasband und weißen Decken
    for (x0, y0, r), g in (((0., 0., 30.), 3),):
        for e in range(g):
            z, q = 4.6 * e, r - 1.6 * e
            N.dreh([(q - 1.6, UNTEN if e == 0 else z), (q - 1.6, z + 4.)], 'glas', n=(40, 24, 12)[st], mitte=(x0, y0), sy=1.25, zu=False)
            N.dreh([(q - 1.7, z + 3.9), (q, z + 3.9), (q, z + 4.6), (q - (3.4 if e < g - 1 else q), z + 4.6)], 'decke', n=(40, 24, 12)[st], mitte=(x0, y0), sy=1.25, zu=False)
    return N


def flyer(lib, aus):
    M = MalA('singapore-flyer', lib, aus, name='Singapore Flyer', gross=5., atlas=(2048, 1024, 512))
    M.farbton('stahl', (.60, .61, .61), rau=.5, **METALL)
    M.farbton('seil', (.42, .43, .44), rau=.5, **METALL)
    M.farbton('kabine', (.52, .53, .54), rau=.5, **METALL)
    M.farbton('glas', (.050, .075, .092), rau=.12, glanz=1., schmutz=.1, var=.1, streifen=0., kante=0., dichte=.4)
    M.farbton('decke', (.58, .57, .54), rau=.8, **WEISS)
    for st in (0, 1, 2):
        M.stufe(st, _flyer(M, st), kaefig=(.2, .5, 1.2)[st])
    w = welt(*RAD)
    M.fertig(*RAD, hoehe=4., eben=grund_eben([w(x * 40., y * 80.) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 4.), wikidata='Q631914', name_lokal='Singapore Flyer', deckt=['singapore-flyer'], sicht=7000, front=321.8, grund=[w(x * 40., y * 80.) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


# ---------- Esplanade ----------
ESPL = (1.289675, 103.855799, 0.)
KONZERT = [(-54.6, -58.3), (-66.7, -63.9), (-75.8, -68.0), (-82.1, -69.9), (-91.0, -70.4), (-97.2, -69.0), (-103.5, -65.8), (-109.2, -59.9), (-113.5, -53.4), (-116.4, -41.5), (-115.9, -30.9), (-112.6, -22.5), (-106.2, -14.0), (-95.3, -8.6), (-71.4, -2.8), (-47.4, 3.0), (-39.8, 3.1), (-34.4, .3), (-28.7, -7.2), (-24.6, -15.3), (-20.6, -28.1), (-20.5, -35.2), (-23.2, -43.1), (-27.6, -48.0), (-41., -53.2)]
THEATER = [(-61.6, 60.0), (-65.2, 68.2), (-68.0, 74.4), (-68.1, 84.1), (-64.5, 92.7), (-60.4, 99.9), (-53.6, 107.3), (-45.6, 110.8), (-35.0, 112.6), (-25.7, 110.9), (-16.4, 105.8), (-9.8, 99.5), (-5.4, 89.3), (1.6, 65.7), (10.1, 32.1), (10.0, 25.7), (8.0, 21.0), (5.1, 18.1), (-3.9, 11.9), (-13.4, 7.8), (-24.6, 5.5), (-33.4, 6.6), (-39.6, 10.6), (-42.5, 15.7), (-52., 37.8)]
FOYER = [(-28.7, -44.), (-20.6, -33.), (-24.6, -12.), (-37., 2.), (-39.6, 10.), (-20., 6.), (5., 17.), (10., 30.), (20.3, 54.), (36., 51.), (57., 43.), (69., 20.), (66., 0.), (62., -50.), (40., -62.), (10., -66.), (-15., -58.)]


def _auf(P, n):
    """Umriss in n gleich lange Stücke geteilt, gegen den Uhrzeigersinn"""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) < 0:
        P = P[::-1]
    P = P + P[:1]
    s = [0.]
    for a, b in zip(P, P[1:]):
        s.append(s[-1] + math.dist(a, b))
    r, k = [], 0
    for i in range(n):
        t = s[-1] * i / n
        while s[k + 1] < t:
            k += 1
        f = (t - s[k]) / (s[k + 1] - s[k])
        r.append((P[k][0] + (P[k + 1][0] - P[k][0]) * f, P[k][1] + (P[k + 1][1] - P[k][1]) * f))
    return r


def _stachel(N, st, P, H, z0=7.5):
    """Kuppel aus Glas, darauf Reihe für Reihe dreieckige Blenden aus Aluminium, die wie Stacheln abstehen"""
    n, m = (84, 40, 20)[st], (18, 9, 5)[st]
    U = _auf(P, n)
    for _ in range(2):  # Ecken glätten
        U = [tuple((U[i - 1][k] + 2 * U[i][k] + U[(i + 1) % n][k]) / 4 for k in (0, 1)) for i in range(n)]
    c = (sum(p[0] for p in U) / n, sum(p[1] for p in U) / n)

    def pkt(i, j):
        t = j / m
        a = t * math.pi / 2
        r, z = math.cos(a) ** .72, z0 + (H - z0) * math.sin(a) ** 1.15
        p, q = U[int(i) % n], U[(int(i) + 1) % n]
        f = i - int(i)
        return (c[0] + ((p[0] + (q[0] - p[0]) * f) - c[0]) * r, c[1] + ((p[1] + (q[1] - p[1]) * f) - c[1]) * r, z)
    for i in range(n):  # Glaswand unter der Kuppel
        a, b = U[i], U[(i + 1) % n]
        k = lambda p: (c[0] + (p[0] - c[0]) * .97, c[1] + (p[1] - c[1]) * .97)
        a, b = k(a), k(b)
        N.flaeche([(*a, UNTEN), (*b, UNTEN), (*b, z0 + .3), (*a, z0 + .3)], 'glaswand')
    q = lambda p, r, z: (c[0] + (p[0] - c[0]) * r, c[1] + (p[1] - c[1]) * r, z)
    for i in range(n):  # heller Betonkranz, auf dem die Kuppel aufliegt
        a, b = U[i], U[(i + 1) % n]
        N.flaeche([q(a, 1.012, z0 - .75), q(b, 1.012, z0 - .75), q(b, 1.012, z0 + .1), q(a, 1.012, z0 + .1)], 'beton')
        if st < 2:
            N.flaeche([q(a, .97, z0 - .75), q(b, .97, z0 - .75), q(b, 1.012, z0 - .75), q(a, 1.012, z0 - .75)], 'beton')
    V = _auf(P, 84)  # in jeder Stufe dieselben Stützen: die mittlere erbt ihr Bild von der feinen
    for _ in range(2):
        V = [tuple((V[i - 1][k] + 2 * V[i][k] + V[(i + 1) % 84][k]) / 4 for k in (0, 1)) for i in range(84)]
    for i in range(0, 84, 3) if st < 2 else ():  # V-Stützen davor
        u, o1, o2 = V[i], V[(i - 1) % 84], V[(i + 1) % 84]
        for o in (o1, o2):
            t = (o[0] - u[0], o[1] - u[1])
            l = math.hypot(*t) or 1.
            t = (t[0] / l * .3, t[1] / l * .3)
            if o is o1:
                t = (-t[0], -t[1])
            A, B = q(u, 1.004, UNTEN), q(o, 1.004, z0 - .7)
            I, J = q(u, .992, UNTEN), q(o, .992, z0 - .7)
            P = lambda p, s: (p[0] + t[0] * s, p[1] + t[1] * s, p[2])
            N.flaeche([P(A, -1), P(A, 1), P(B, 1), P(B, -1)], 'beton')
            if st == 0:
                N.flaeche([P(A, 1), P(I, 1), P(J, 1), P(B, 1)], 'beton')
                N.flaeche([P(I, -1), P(A, -1), P(B, -1), P(J, -1)], 'beton')
    for j in range(m):
        for i in range(n):
            v = .5 * (j % 2) if j < m - 1 else 0.
            A, B = pkt(i + v, j), pkt(i + 1 + v, j)
            if j == m - 1:
                N.flaeche([A, B, (*c, H)], 'alu')
                continue
            v2 = .5 * ((j + 1) % 2) if j + 1 < m - 1 else 0.
            C, D = pkt(i + 1 + v2, j + 1), pkt(i + v2, j + 1)
            if st == 2:
                N.flaeche([A, B, C, D], 'alu')
                continue
            mi = tuple((A[k] + B[k] + C[k] + D[k]) / 4 for k in range(3))
            o = (mi[0] - c[0], mi[1] - c[1], (mi[2] - z0) * 1.6 + 2.)
            l = math.sqrt(sum(e * e for e in o))
            b = math.dist(A, B)
            h = min(1.9, .42 * b) * (1. if st == 0 else .8)
            S = tuple(mi[k] + o[k] / l * h for k in range(3))  # Spitze, zur Unterkante hin gezogen: von unten sieht man das Glas, von oben die Blende
            S = tuple(S[k] + ((A[k] + B[k]) / 2 - mi[k]) * .55 for k in range(3))
            N.flaeche([A, B, S], 'glas')
            N.flaeche([B, C, S], 'alu')
            N.flaeche([C, D, S], 'alu')
            N.flaeche([D, A, S], 'alu')


def _esplanade(M, st):
    N = M.netz('esplanade%d' % st)
    _stachel(N, st, KONZERT, 35.)
    _stachel(N, st, THEATER, 35.)
    P = _auf(FOYER, (40, 24, 14)[st])
    for a, b in zip(P, P[1:] + P[:1]):
        N.flaeche([(*a, UNTEN), (*b, UNTEN), (*b, 11.6), (*a, 11.6)], 'glaswand')
        N.flaeche([(*a, 11.6), (*b, 11.6), (*b, 13.), (*a, 13.)], 'stein')
    N.flaeche([(*p, 13.) for p in P], 'dach')
    return N


def esplanade(lib, aus):
    M = MalA('esplanade-theatres-on-the-bay', lib, aus, name='Esplanade, Theatres on the Bay', gross=4., atlas=(2048, 1024, 512))
    M.farbton('alu', (.50, .485, .43), rau=.5, schmutz=.2, var=.10, streifen=0., kante=0., dichte=.8)
    M.farbton('glas', (.055, .070, .075), rau=.15, glanz=1., schmutz=.1, var=.15, streifen=0., kante=0., dichte=.4)
    M.foto('glaswand', 'asien_vorhang', 24., hell=.16, farbe=(.90, 1.01, 1.05), rau=.6, dichte=.6, **GLAS)
    M.foto('stein', 'asien_haustein', 6., einfarbig=True, hell=.24, farbe=(1.14, .97, .80), rau=.9, schmutz=.25, var=.08, streifen=.2, moos=0, kante=0, dichte=.6)
    M.farbton('beton', (.50, .49, .46), rau=.9, schmutz=.2, var=.06, streifen=0., kante=0., dichte=2.2)
    M.farbton('dach', (.30, .29, .27), rau=.9, schmutz=.3, var=.1, streifen=0., kante=0., dichte=.3)
    for st in (0, 1, 2):
        M.stufe(st, _esplanade(M, st), kaefig=(.25, .8, 1.6)[st])
    w = welt(*ESPL)
    g = [w(*p) for p in ((-119., -73.), (-20., -73.), (62., -66.), (71., 20.), (62., 45.), (22., 58.), (4., 72.), (-8., 104.), (-34., 116.), (-60., 108.), (-71., 84.), (-64., 56.), (-46., 8.), (-119., -8.))]
    M.fertig(*ESPL, wikidata='Q1142069', name_lokal='Esplanade', deckt=['esplanade-theatres-on-the-bay'], sicht=4500, front=160., grund=g, hoehe=4., eben=[grund_eben(g, 4.), STREIFEN['sg_nord']])


ALLE = {'lotus': lotus, 'flyer': flyer, 'esplanade': esplanade}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
