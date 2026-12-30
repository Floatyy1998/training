# Wahrzeichen Busan: Gwangan-Brücke über die Bucht und die Glastürme von Marine City (Haeundae): drei Zenith-Türme mit Kleeblatt-Grundriss, drei I'Park-Türme mit Segelspitze, Hotel als Viertelbogen.
# Umrisse und Höhen aus der Karte (OpenStreetMap, ODbL), Formen nach Fotos (Wikimedia Commons, S/ostasien/ref). Eigene Kachel oa_geschoss aus scratchpad ostasien/tex.mjs (CC0). Keine Schriften, keine Firmenzeichen.
# Aufruf: blender -b --factory-startup -P mark_busan.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_asien_tuerme import rohr  # noqa: E402
from mark_pudong import GLAS, METALL  # noqa: E402
from mark_pudong_reihe import himmel  # noqa: E402
from mark_teile_asien import UNTEN, MalA, arbeite, welt  # noqa: E402
from mark_yokohama import _gegen, deckel, haut  # noqa: E402

# ---------- Gwangan-Brücke ----------
GWANGAN = (35.14568, 129.12838, 38.)
TURM, ANKER, NORD = 250., 450., 1190.  # Türme bei ±250, Ankerblöcke bei ±450, danach Fachwerkfelder von 120 m
KOPF, OBEN, UNTERGURT = 116.5, 48.6, 37.
XB = 12.2  # halber Abstand der Fachwerkwände


def _pylon(N, st, y):
    """Zwei weiße Kastenstiele, dazwischen Scheiben mit Bogenöffnungen; über dem obersten Riegel bleibt ein U offen"""
    n = (14, 8, 4)[st]
    for s in (-1, 1):
        a, b = s * 12.6, s * 11.6
        P = lambda c, z: [(c - 3.1, y - 3.6, z), (c + 3.1, y - 3.6, z), (c + 3.1, y + 3.6, z), (c - 3.1, y + 3.6, z)]
        u, o = P(a, 5.), P(b, KOPF - (0. if s > 0 else .0))
        for i in range(4):
            j = (i + 1) % 4
            N.flaeche([u[i], u[j], o[j], o[i]], 'weiss')
        N.flaeche(o, 'weiss')
        if st < 2:  # Sattel und Sockelwulst
            N.quader(b - 3.6, y - 2.2, KOPF, b + 3.6, y + 2.2, KOPF + 1.8, 'weiss', ohne='u')
            N.quader(a - 4.2, y - 4.8, 5., a + 4.2, y + 4.8, 8.2, 'weiss', ohne='u')
    r, d = 9.6, 2.4  # halbe Öffnung, halbe Dicke der Scheibe
    ell = lambda x, h: h * (1 - math.sqrt(max(0., 1 - (x / r) ** 2)))
    xs = [-r * math.cos(math.pi * k / n) for k in range(n + 1)]
    for zu, hu, zo, ho in ((96., 20., 103.5, 10.), (30.5, 15., 36., 0.)):
        for a, b in zip(xs, xs[1:]):
            ua, ub, oa, ob = zu - ell(a, hu), zu - ell(b, hu), zo + ell(a, ho), zo + ell(b, ho)
            N.flaeche([(a, y - d, ua), (b, y - d, ub), (b, y - d, ob), (a, y - d, oa)], 'weiss')
            N.flaeche([(b, y + d, ub), (a, y + d, ua), (a, y + d, oa), (b, y + d, ob)], 'weiss')
            N.flaeche([(a, y + d, ua), (b, y + d, ub), (b, y - d, ub), (a, y - d, ua)], 'weiss')
            N.flaeche([(a, y - d, oa), (b, y - d, ob), (b, y + d, ob), (a, y + d, oa)], 'weiss')
    N.quader(-24., y - 12.5, -6., 24., y + 12.5, 5., 'beton', ohne='u')


def _deck(N, st, y0, y1):
    """Zweistöckige Fahrbahn: oben und unten eine Platte, dazwischen das Fachwerk"""
    N.quader(-XB - 1.4, y0, OBEN - 1.5, XB + 1.4, y1, OBEN, 'weiss')
    N.quader(-XB - .6, y0, UNTERGURT, XB + .6, y1, UNTERGURT + 1.3, 'weiss')
    feld = (12.5, 25., 25.)[st]
    n = max(1, round((y1 - y0) / feld))
    r = (.55, .7, .9)[st]
    zu, zo = UNTERGURT + 1., OBEN - 1.2
    for s in (-1, 1):
        x = s * XB
        for k in range(n):
            a, b = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
            rohr(N, (x, a, zu if k % 2 == 0 else zo), (x, b, zo if k % 2 == 0 else zu), r, r, 'weiss', 4 if st == 0 else 3)
            if st < 2:
                rohr(N, (x, b, zu), (x, b, zo), r * .7, r * .7, 'weiss', 4 if st == 0 else 3)
        if st < 2:  # Geländer und Lampen
            N.quader(x + s * 1.2 - .1, y0, OBEN, x + s * 1.2 + .1, y1, OBEN + 1.1, 'weiss', ohne='u')
        for k in range(int((y1 - y0) / 50.) if st == 0 else 0):
            rohr(N, (x + s * .9, y0 + 25. + 50. * k, OBEN), (x + s * .9, y0 + 25. + 50. * k, OBEN + 10.), .16, .10, 'weiss', 3)


BOGEN = [(0., NORD), (-6.4, 1213.), (-20., 1256.), (-38., 1309.), (-66., 1357.), (-101., 1407.), (-140.5, 1448.7), (-194., 1488.), (-251., 1522.), (-335., 1557.), (-392., 1577.), (-481., 1607.), (-580., 1630.)]


def _rampe(N, st):
    """Zufahrt an Land: zwei Fahrbahnen übereinander aus hellem Beton auf Rahmenstützen, im Bogen nach Nordwesten und fallend"""
    P = BOGEN if st < 2 else BOGEN[::2]
    weg = [0.]
    for a, b in zip(P, P[1:]):
        weg.append(weg[-1] + math.dist(a, b))
    zo = lambda w: OBEN - (OBEN - 24.) * min(1., w / weg[-1]) ** 1.2
    quer = []
    for i in range(len(P)):  # Querrichtung an jedem Knick, links der Laufrichtung
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        l = math.dist(a, b)
        quer.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
    B = lambda i, v, z: (P[i][0] + quer[i][0] * v, P[i][1] + quer[i][1] * v, z)
    for i in range(len(P) - 1):
        j = i + 1
        for h, breit, d in ((0., 11.4, 2.2), (-8.6, 11., 1.9)):
            a, b = zo(weg[i]) + h, zo(weg[j]) + h
            N.flaeche([B(i, breit, a), B(i, -breit, a), B(j, -breit, b), B(j, breit, b)], 'beton')
            N.flaeche([B(i, -breit, a - d), B(i, breit, a - d), B(j, breit, b - d), B(j, -breit, b - d)], 'beton')
            for v in (1, -1):
                q = [B(i, v * breit, a - d), B(i, v * breit, a + 1.), B(j, v * breit, b + 1.), B(j, v * breit, b - d)]
                N.flaeche(q if v > 0 else q[::-1], 'beton')
                q = [B(i, v * (breit - .3), a), B(i, v * (breit - .3), a + 1.), B(j, v * (breit - .3), b + 1.), B(j, v * (breit - .3), b)]
                N.flaeche(q[::-1] if v > 0 else q, 'beton')
    # Rahmenstützen
    n = 12 if st < 2 else 8
    for k in range(1, n + 1):
        w = weg[-1] * k / n - (3. if k == n else 0.)
        i = max(m for m in range(len(P) - 1) if weg[m] <= w)
        t = (w - weg[i]) / (weg[i + 1] - weg[i])
        x, y = P[i][0] + (P[i + 1][0] - P[i][0]) * t, P[i][1] + (P[i + 1][1] - P[i][1]) * t
        qx, qy = quer[i]
        z = zo(w)
        for v in (-10., 10.):
            N.dreh([(2., -6.), (1.8, z - 2.)], 'beton', n=4 if st else 8, mitte=(x + qx * v, y + qy * v), zu=False)
        for z1 in (z - 2.2, z - 10.5):  # Querbalken als Kasten quer zur Fahrt
            u = (qy, -qx)
            E = lambda v, s, zz: (x + qx * v + u[0] * s, y + qy * v + u[1] * s, zz)
            for s in (1.5, -1.5):
                q = [E(11., s, z1 - 1.8), E(-11., s, z1 - 1.8), E(-11., s, z1), E(11., s, z1)]
                N.flaeche(q[::-1] if s > 0 else q, 'beton')
            N.flaeche([E(11., 1.5, z1 - 1.8), E(-11., 1.5, z1 - 1.8), E(-11., -1.5, z1 - 1.8), E(11., -1.5, z1 - 1.8)], 'beton')


def _gwangan(M, st):
    N = M.netz('gwangan%d' % st)
    for y in (-TURM, TURM):
        _pylon(N, st, y)
    for y0, y1 in ((-ANKER, -TURM), (-TURM, TURM), (TURM, ANKER)):
        _deck(N, st, y0, y1)
    # Ankerblöcke: helles Trapez im Wasser, zur Brückenmitte hin schräg
    for s in (-1, 1):
        q = [(ANKER - 22., -6.), (ANKER + 32., -6.), (ANKER + 32., 4.), (ANKER + 25., UNTERGURT), (ANKER - 2., UNTERGURT), (ANKER - 22., 4.)]
        f = [(s * y, z) for y, z in q]
        for x, v in ((19., 1), (-19., -1)):
            p = [(x, y, z) for y, z in f]
            N.flaeche(p if (s > 0) == (v > 0) else p[::-1], 'beton')
        for (a, za), (b, zb) in zip(f[1:], f[2:] + f[:1]):
            p = [(-19., a, za), (19., a, za), (19., b, zb), (-19., b, zb)]
            N.flaeche(p[::-1] if s > 0 else p, 'beton')
        y0, y1 = sorted((s * ANKER, s * (ANKER + 25.)))
        N.quader(-16., y0, UNTERGURT, 16., y1, OBEN + .3, 'beton', ohne='u')
    # Tragkabel und Hänger
    m = (24, 12, 6)[st]
    haupt = lambda y: OBEN + 6. + (KOPF - OBEN - 5.) * (y / TURM) ** 2
    seite = lambda t: KOPF + 1. + (OBEN - KOPF) * t - 34. * t * (1 - t) * .55
    for s in (-1, 1):
        L = [(s * 11.8, -TURM + 2 * TURM * k / (2 * m), haupt(-TURM + 2 * TURM * k / (2 * m))) for k in range(2 * m + 1)]
        for p, q in zip(L, L[1:]):
            rohr(N, p, q, (.42, .5, .7)[st], (.42, .5, .7)[st], 'weiss', (5, 4, 3)[st])
        for v in (-1, 1):
            L = [(s * 11.8, v * (TURM + (ANKER - TURM + 8.) * k / m), seite(k / m)) for k in range(m + 1)]
            for p, q in zip(L, L[1:]):
                rohr(N, p, q, (.42, .5, .7)[st], (.42, .5, .7)[st], 'weiss', (5, 4, 3)[st])
        if st < 2:
            dy = (12.5, 25.)[st]
            for k in range(1, int((2 * ANKER) / dy)):
                y = -ANKER + k * dy
                if min(abs(abs(y) - TURM), abs(abs(y) - ANKER)) < 5.:
                    continue
                z = haupt(y) if abs(y) < TURM else seite((abs(y) - TURM) / (ANKER - TURM + 8.))
                if z > OBEN + 2.:
                    rohr(N, (s * 11.8, y, OBEN), (s * 11.8, y, z), (.13, .20)[st], (.13, .20)[st], 'seil', 3)
    # Zufahrt nach Norden: Fachwerkfelder auf Doppelstützen, sechs Felder von 119 m
    a = ANKER + 25.
    n = 6
    ys = [a + (NORD - a) * k / n for k in range(n + 1)]
    for y0, y1 in zip(ys, ys[1:]):
        _deck(N, st, y0, y1)
    for y in ys[1:]:
        N.quader(-16., y - 7., -6., 16., y + 7., 4., 'beton', ohne='u')
        for s in (-1, 1):
            N.dreh([(3.2, 4.), (2.8, UNTERGURT - 3.)], 'beton', n=(12, 8, 5)[st], mitte=(s * 9., y), zu=False)
        N.quader(-15., y - 3.2, UNTERGURT - 3.2, 15., y + 3.2, UNTERGURT, 'beton')
    _rampe(N, st)
    return N


def gwangan(lib, aus):
    M = MalA('gwangan-bridge', lib, aus, name='Gwangan-Brücke', gross=6., atlas=(2048, 1024, 512))
    M.winkel = 35.
    M.farbton('weiss', (.60, .61, .62), rau=.6, **METALL)
    M.farbton('seil', (.55, .56, .57), rau=.6, schmutz=.1, var=.04, streifen=0., kante=0., dichte=.3)
    M.foto('beton', 'eu_glatt', 9., einfarbig=True, hell=.46, farbe=(1.03, 1., .95), schmutz=.35, var=.08, streifen=.25, patina=0., kante=0, dichte=.5)
    for st in (0, 1, 2):
        M.stufe(st, _gwangan(M, st), kaefig=(.2, .8, 2.)[st])
    w = welt(*GWANGAN)
    M.fertig(*GWANGAN, wikidata='Q482501', name_lokal='광안대교', sicht=9000, hoehe=0., grund=[w(x, y) for x, y in ((-24., -485.), (24., -485.), (24., 1200.), (-24., 1200.))])


# ---------- Marine City ----------
MARINE = (35.1567, 129.145, 0.)
ZENITH = [  # Höhe, Umriss
    (300., [(65.7, 2.2), (71.2, -0.7), (78.0, 1.3), (83.3, 4.5), (88.1, 7.8), (93.7, 6.5), (95.7, 0.6), (98.6, -8.2), (103.8, -11.5), (108.2, -5.7), (108.2, 4.4), (105.1, 15.1), (108.0, 22.3), (118.5, 29.2), (125.4, 39.4), (124.6, 43.8), (119.6, 44.5), (111.5, 41.2), (104.1, 35.7), (98.1, 38.9), (96.1, 48.2), (88.9, 57.0), (83.5, 56.1), (80.8, 48.5), (81.5, 40.2), (85.2, 32.4), (83.1, 25.3), (79.6, 20.1), (71.6, 14.3), (67.3, 10.7)]),
    (268., [(21.3, -72.8), (13.5, -80.5), (5.5, -86.6), (5.2, -94.2), (12.1, -94.2), (19.6, -90.5), (25.2, -87.1), (31.8, -89.8), (36.2, -100.3), (42.6, -107.8), (46.7, -102.2), (46.5, -94.2), (43.3, -85.4), (43.3, -78.1), (48.4, -71.6), (54.5, -67.2), (59.6, -60.6), (61.6, -55.0), (59.2, -50.6), (53.1, -53.3), (43.5, -59.4), (40.1, -60.6), (35.2, -57.4), (33.0, -48.7), (28.4, -41.1), (22.5, -40.4), (19.9, -47.2), (20.4, -57.2), (24.0, -65.2)]),
    (284., [(-21.2, 57.8), (-27.6, 49.0), (-36.1, 43.9), (-39.1, 33.7), (-33.0, 32.5), (-23.4, 37.6), (-17.6, 41.0), (-11.5, 39.3), (-8.5, 30.5), (-3.7, 22.3), (2.2, 23.5), (3.4, 31.0), (0.5, 39.8), (-0.2, 48.6), (4.9, 57.1), (14.2, 64.1), (17.3, 70.4), (16.1, 76.0), (10.5, 75.8), (3.4, 70.7), (-1.7, 66.8), (-9.3, 70.7), (-11.7, 78.5), (-17.1, 88.2), (-23.7, 86.0), (-24.9, 76.8), (-21.2, 68.7), (-19.8, 62.4)]),
]


def _bogen(t, t0, t1, z0, z1):
    """Viertelbogen: bei t0 noch z0 hoch, bei t1 auf z1 gefallen (dort senkrecht)"""
    u = min(1., max(0., (t - t0) / (t1 - t0)))
    return z1 + (z0 - z1) * math.sqrt(max(0., 1 - u * u))


SEGEL = [  # Name, Umriss, Höhe über y, Schnittstellen in y (dichter, wo der Bogen fällt)
    ('nord', [(-274.4, 35.7), (-252.2, 15.6), (-221.7, 4.6), (-211.9, 33.6), (-193.6, 28.7), (-185.3, 61.3), (-221.2, 65.9), (-247.8, 57.9), (-269.8, 43.0)], lambda y: 256. + .16 * y if y < 46. else _bogen(y, 46., 66., 273., 205.), (4.6, 28.7, 45.99, 46.01, 52., 57., 61., 64., 65.9)),
    ('mitte', [(-314.3, -79.4), (-271.7, -95.1), (-233.0, -92.0), (-231.6, -78.0), (-232.7, -65.2), (-235.8, -57.1), (-258.8, -54.0), (-287.7, -47.6), (-300.9, -53.7), (-309.8, -64.3)], lambda y: 293. - .9 * max(0., -82. - y) if y < -82. else _bogen(y, -84., -47.5, 293.3, 118.), (-95.1, -82., -76., -70., -64., -59., -55., -52., -49.5, -48.2, -47.6)),
    ('sued', [(-264.5, -170.5), (-235.5, -193.9), (-219.9, -201.9), (-204.0, -168.6), (-229.9, -159.6), (-218.1, -129.4), (-234.7, -122.4), (-256.2, -123.6), (-279.9, -148.9)], lambda y: 168. + 38. * min(1., max(0., (-140. - y) / 62.)) ** 1.7, (-201.9, -193., -184., -174., -162., -150., -140., -122.4)),
    ('hotel', [(-316.7, -6.2), (-305.9, -23.0), (-311.6, -40.1), (-277.0, -32.5), (-262.3, -25.9), (-256.4, -8.1), (-266.4, -4.1), (-298.0, 3.7), (-314.6, 2.9)], lambda y: 170. if y > -4. else _bogen(-y, 4., 40.2, 170., 62.), (-40.1, -38.5, -35.5, -31., -25., -18., -11., -4., 3.7)),
]


def _band(P, y0, y1):
    """Schneidet den Umriss auf den Streifen y0..y1"""
    for g, v in ((y0, 1), (y1, -1)):
        Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            da, db = v * (a[1] - g), v * (b[1] - g)
            if da >= 0:
                Q.append(a)
            if da * db < 0:
                t = da / (da - db)
                Q.append((a[0] + (b[0] - a[0]) * t, g))
        P = Q
    return P


def _segel(N, st, P, H, ys, mat):
    """Turm, dessen Dach als gebogene Glashaut fällt: Wände bis zur Höhe H(y), Dach in Streifen"""
    b = N.mal.mats[mat]['breite']
    P = _gegen(P)
    for i, (p, q) in enumerate(zip(P, P[1:] + P[:1])):
        lo, hi = sorted((p[1], q[1]))
        s = [0.] + sorted(((y - p[1]) / (q[1] - p[1]) for y in ys if lo + .05 < y < hi - .05)) + [1.]
        L = max(1, round(math.dist(p, q) / 2.)) * 2. / b
        for u, v in zip(s, s[1:]):
            A, B = [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for t in (u, v)]
            e = .002 if B[1] > A[1] else -.002
            za, zb = H(A[1] + e), H(B[1] - e)
            N.flaeche([(*A, UNTEN), (*B, UNTEN), (*B, zb), (*A, za)], mat, uv=[(u * L, UNTEN / b), (v * L, UNTEN / b), (v * L, zb / b), (u * L, za / b)])
    weg = 0.
    for y0, y1 in zip(ys, ys[1:]):
        z0, z1 = H(y0 + .002), H(y1 - .002)
        l = math.hypot(y1 - y0, z1 - z0)
        Q = _band(P, y0, y1)
        if len(Q) > 2 and y1 - y0 > .1:
            f = [(x, y, z0 + (z1 - z0) * (y - y0) / (y1 - y0)) for x, y in Q]
            if abs(z1 - z0) < 12. and l < 60. and abs(z1 - z0) < (y1 - y0) * .4:
                N.flaeche(f, 'dach')
            else:
                N.flaeche(f, mat, uv=[(x / b, (weg + l * (y - y0) / (y1 - y0)) / b) for x, y in Q])
        elif y1 - y0 <= .1:  # Stufe: senkrechte Wand quer durch den Turm
            xs = sorted(c[0] for c in _band(P, y0 - .01, y1 + .01))
            f = [(xs[0], y0, min(z0, z1)), (xs[-1], y0, min(z0, z1)), (xs[-1], y0, max(z0, z1)), (xs[0], y0, max(z0, z1))]
            N.flaeche(f if z1 > z0 else f[::-1], mat)
        weg += l


def _innen(P, k):
    m = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
    return [(m[0] + (a - m[0]) * k, m[1] + (b - m[1]) * k) for a, b in P]


def _marine(M, st):
    N = M.netz('marine%d' % st)
    for h, P in ZENITH:
        P = _gegen(P)
        if st == 2:
            P = P[::2]
        # Sockel mit hoher Glashalle, darüber der Schaft; oben treten die Flügel in Stufen zurück
        haut(N, _innen(P, .985), UNTEN, 9., 'halle', 2.)
        G = _innen(P, 1.012)
        haut(N, G, 9., 10.4, 'kante', 2.)
        deckel(N, G, 10.4, 'kante')
        N.flaeche([(*p, 9.) for p in G[::-1]], 'kante')
        haut(N, P, 10.4, h - 27., 'zenith', 2.)
        for k, z0, z1 in ((.90, h - 27., h - 12.), (.74, h - 12., h - 2.)):
            deckel(N, P if k == .90 else _innen(P, .90), z0, 'kante')
            haut(N, _innen(P, k), z0, z1, 'zenith', 2.)
        deckel(N, _innen(P, .74), h - 2., 'dach')
        haut(N, _innen(P, .5), h - 2., h, 'kante', 2.)
        deckel(N, _innen(P, .5), h, 'dach')
        if st == 0:  # Technikgeschosse als helle Bänder, dazu die unteren Deckenkanten als echte Stufen
            for z in (94., 184.):
                haut(N, _innen(P, 1.008), z, z + 3., 'kante', 2.)
                deckel(N, _innen(P, 1.008), z + 3., 'kante')
                N.flaeche([(*p, z) for p in _innen(P, 1.008)[::-1]], 'kante')
            for k in range(8):
                z = 12. + 3. * k
                Q = _innen(P, 1.006)
                haut(N, Q, z + 2.4, z + 3., 'kante', 2.)
                deckel(N, Q, z + 3., 'kante')
                N.flaeche([(*p, z + 2.4) for p in Q[::-1]], 'kante')
    for name, P, H, ys in SEGEL:
        _segel(N, st, P, H, ys if st < 2 else ys, 'hotel' if name == 'hotel' else 'ipark')
    return N


def marine(lib, aus):
    M = MalA('busan-marine-city', lib, aus, name='Marine City, Haeundae', gross=10., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 32.
    g = dict(GLAS, dichte=.5, mehr=himmel)
    M.foto('zenith', 'oa_geschoss', 48., hell=.30, farbe=(.86, 1.02, 1.10), rau=.6, **g)
    M.foto('ipark', 'oa_geschoss', 48., hell=.36, farbe=(1.0, 1., 1.0), rau=.6, **g)
    M.foto('hotel', 'oa_geschoss', 48., hell=.33, farbe=(1.04, 1., .94), rau=.6, **g)
    M.farbton('halle', (.085, .11, .125), rau=.3, schmutz=.1, var=.08, streifen=0., kante=0., dichte=.4)
    M.farbton('kante', (.50, .52, .53), rau=.5, **METALL)
    M.farbton('dach', (.20, .205, .21), rau=.9, schmutz=.3, var=.08, streifen=0., kante=0., dichte=.15)
    for st in (0, 1, 2):
        M.stufe(st, _marine(M, st), kaefig=(.4, 1., 2.5)[st])
    w = welt(*MARINE)
    teile = [_innen(_gegen(P), 1.05) for P in [p for _, p in ZENITH] + [s[1] for s in SEGEL]]
    r = []
    for P in teile:
        r += P + [P[0]]
    r += [P[0] for P in teile[-2::-1]]
    M.fertig(*MARINE, name_lokal='마린시티', sicht=9000, ao=.5, grund=[w(*p) for p in r])


ALLE = {'gwangan': gwangan, 'marine': marine}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
