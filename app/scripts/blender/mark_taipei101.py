# Wahrzeichen Taipei 101: Turm mit acht nach oben ausladenden Körben, Sockel mit Rippen und Münzen, Krone, Nadel, dazu das Einkaufszentrum daneben.
# Eigene Achsen: Nord nach +y, z oben, Meter, Nullpunkt Boden in der Turmmitte. Maße: Umrisse der Karte (OpenStreetMap, ODbL), Höhen 508/448/439/391 m, Rest an Fotos vom Elefantenberg gemessen
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import MalA, arbeite, kanten, rahmen, ring, quaderz, welt  # noqa: E402

UNTEN = -3.
ZENTRUM = (25.0336685, 121.5648094, 1.2)
KORB, KORBH, Z0 = 8, 33.6, 121.8   # acht Körbe zu acht Geschossen, Unterkante des ersten


def _p(u, v, i):
    """Punkt der Seite i (0 Süd, 1 Ost, 2 Nord, 3 West): u entlang, v nach außen"""
    return ((u, -v), (v, u), (-u, v), (-v, -u))[i]


def _um(h, a):
    """Umriss eines Korbs: Seite im Abstand h, halbe Breite a, an den Ecken eine Kerbe mit vortretender Rippe. Ein Viertel ab der Südseite, gegen den Uhrzeigersinn"""
    k = h - 3.1
    return [(-a, h), (a, h), (a, k), (k - .75, k)], k


def _glas(N, i, q, mat, plan, b, um=0.):
    """Vieleck auf Seite i aus (u, v, z): Foto nach Breite und Höhe aufgelegt"""
    N.flaeche([(*_p(u, v, i), z) for u, v, z in q], mat, uv=[(u / b + .5 + um, z / b) for u, v, z in q], plan=plan)


def korb(N, z, h0, h1, st, pl, hoehe=KORBH, zier=True, bogen=1.5, mat='glas'):
    """Ein Korb: unten schmal (h0), oben breit (h1). Die Oberkante jeder Seite ist ein flacher Bogen mit heller Kante, in der Mitte das Ruyi-Zeichen"""
    B = N.mal.mats[mat]['breite']
    f = lambda t: h0 + (h1 - h0) * t
    a = lambda t: f(t) * .79
    z1 = z + hoehe
    n = (10, 4, 2)[st]
    for i in range(4):
        w0, w1 = a(0), a(1)
        oben = lambda u: z1 - bogen * (u / w1) ** 2
        for k in range(n):
            s, e = -1 + 2 * k / n, -1 + 2 * (k + 1) / n
            _glas(N, i, [(s * w0, f(0), z), (e * w0, f(0), z), (e * w1, f(1), oben(e * w1)), (s * w1, f(1), oben(s * w1))], mat, pl[i], B)
            if st < 2:  # helle Kante
                d, v = .55, .35
                p, q = s * w1, e * w1
                V = lambda u, r, o: (*_p(u, f(1) + r, i), oben(u) + o)
                N.flaeche([V(p, v, -d), V(q, v, -d), V(q, v, .25), V(p, v, .25)], 'metall')
                N.flaeche([V(p, v, .25), V(q, v, .25), V(q, -1.2, .25), V(p, -1.2, .25)], 'metall')
                if st == 0:
                    N.flaeche([V(p, -.1, -d), V(q, -.1, -d), V(q, v, -d), V(p, v, -d)], 'metall')
        # Kerbe an der rechten Ecke der Seite: zwei dunkle Wangen, zwei Rückwände, dazwischen die Rippe
        c0, c1 = f(0) - 3.1, f(1) - 3.1
        zk = z1 - bogen
        for q in ([(w0, f(0)), (w0, c0), (w1, c1), (w1, f(1))], [(w0, c0), (c0, c0), (c1, c1), (w1, c1)]):
            N.flaeche([(*_p(*q[0], i), z), (*_p(*q[1], i), z), (*_p(*q[2], i), zk), (*_p(*q[3], i), zk)], 'kerbe')
        j = (i + 1) % 4
        for q in ([(-w0, c0), (-w0, f(0)), (-w1, f(1)), (-w1, c1)], [(-c0, c0), (-w0, c0), (-w1, c1), (-c1, c1)]):
            N.flaeche([(*_p(*q[0], j), z), (*_p(*q[1], j), z), (*_p(*q[2], j), zk), (*_p(*q[3], j), zk)], 'kerbe')
        if st < 2:  # senkrechte Eckrippe, diagonal vortretend
            r = lambda c, e, s: (*_p(c + e * .7071 + s * .22, c + e * .7071 - s * .22, i),)
            A = [(*r(c0, 1.2, -1), z), (*r(c0, 1.2, 1), z), (*r(c1, 1.2, 1), zk), (*r(c1, 1.2, -1), zk)]
            N.flaeche(A, 'metall')
            for s in (-1, 1):
                q = [(*r(c0, 1.2, s), z), (*r(c0, 0., s), z), (*r(c1, 0., s), zk), (*r(c1, 1.2, s), zk)]
                N.flaeche(q if s > 0 else q[::-1], 'metall')
        # Boden und Deckel
        for k in range(n):
            u, v = w1 * (-1 + 2 * k / n), w1 * (-1 + 2 * (k + 1) / n)
            N.flaeche([(*_p(u, f(1), i), oben(u)), (*_p(v, f(1), i), oben(v)), (0., 0., z1 + .2)], 'dach')
        e = [_p(w1, f(1), i), _p(w1, c1, i), _p(c1, c1, i), _p(-w1, c1, j), _p(-w1, f(1), j)]
        for u, v in zip(e, e[1:]):
            N.flaeche([(*u, zk), (*v, zk), (0., 0., z1 + .2)], 'dach')
        N.flaeche([(*_p(w0, f(0), i), z), (*_p(-w0, f(0), i), z), (0., 0., z)], 'metall')
        if zier and st < 2:
            _ruyi(N, i, f, z, z1, st)
            # Eckzier: heller Drachenkopf in der Kerbe
            for o, g in ((-1.4, .85), (-3.6, .55)) if st == 0 else ((-2., .9),):
                x, y = _p(c1 + 1.6, c1 + 1.6, i)
                N.quader(x - g, y - g, zk + o - g, x + g, y + g, zk + o + g, 'zier', dreh=45.)


def _ruyi(N, i, f, z, z1, st):
    """Ruyi-Zeichen in der Seitenmitte: Platte mit Wolkenbogen, runde Scheibe, darunter ein Stab mit Knauf"""
    h = z1 - z
    V = lambda zz: f((zz - z) / h)
    x, y = _p(0., V(z1 - 1.5) + .2, i)
    nx, ny = _p(0., 1., i)
    F = (x, y, nx, ny)
    quaderz(N, F, -3.6, 3.6, 0., .55, z1 - 2.5, z1 - .5, 'zier', 'h')
    if st == 0:
        for s in (-1, 1):
            u = s * 4.4
            quaderz(N, F, min(u, s * 3.6), max(u, s * 3.6), 0., .4, z1 - 2.3, z1 - 1.4, 'zier', 'h')
    n = (14, 8)[st]
    r, zc = 1.75, z1 - 1.9
    P = lambda a, rr, v: (x + nx * v - ny * math.cos(a) * rr, y + ny * v + nx * math.cos(a) * rr, zc + math.sin(a) * rr)
    K = [2 * math.pi * k / n for k in range(n)]
    N.flaeche([P(a, r, 1.1) for a in K], 'zier')
    for a, b in zip(K, K[1:] + [2 * math.pi]):
        N.flaeche([P(a, r, 0.), P(b, r, 0.), P(b, r, 1.1), P(a, r, 1.1)], 'zier')
    zs = z1 - 7.2
    quaderz(N, F, -.32, .32, -1.2, .75, zs, z1 - 3.4, 'zier', 'h')
    quaderz(N, F, -.7, .7, -1.2, 1., zs - 1.2, zs, 'zier', 'h')


def _scheibe(N, x, y, nx, ny, z, r, d, st):
    """Riesige Münze über dem Sockel: Ring, Glasfläche mit quadratischem Mittelfeld"""
    n = (32, 16, 8)[st]
    P = lambda a, rr, v: (x + nx * v - ny * math.cos(a) * rr, y + ny * v + nx * math.cos(a) * rr, z + math.sin(a) * rr)
    K = [2 * math.pi * k / n for k in range(n + 1)]
    for a, b in zip(K, K[1:]):
        N.flaeche([P(a, r, -3.), P(b, r, -3.), P(b, r, d), P(a, r, d)], 'metall')
        N.flaeche([P(a, r, d), P(b, r, d), P(b, r * .88, d), P(a, r * .88, d)], 'metall')
        if st < 2:
            N.flaeche([P(a, r * .88, d), P(b, r * .88, d), P(b, r * .88, d - .5), P(a, r * .88, d - .5)], 'metall')
    B = N.mal.mats['muenze']['breite']
    N.flaeche([P(a, r * .88, d - .5) for a in K[:-1]], 'muenze', uv=[(math.cos(a) * r * .88 / B, math.sin(a) * r * .88 / B) for a in K[:-1]])
    if st == 0:
        F = (x + nx * (d - .5), y + ny * (d - .5), nx, ny)
        for s, w in ((1.5, .25), (3.1, .2)):
            for u0, u1, z0, z1 in ((-s, s, s - w, s), (-s, s, -s, -s + w), (-s, -s + w, -s + w, s - w), (s - w, s, -s + w, s - w)):
                quaderz(N, F, u0, u1, 0., .25, z + z0, z + z1, 'metall', 'h')


def sockel(N, st, pl):
    """Sockel bis 111 m: vier um 5 Grad geneigte Glasseiten mit heller Eckkante, in der Mitte weiße Rippen, dazwischen Technikgeschosse; darüber das Band mit den vier Münzen"""
    zt = 111.
    W = lambda z: 24.6 + (zt - z) * math.tan(math.radians(4.9))
    B = N.mal.mats['glas']['breite']
    zf = [UNTEN, 8.4, zt]
    for i in range(4):
        for za, zb, m in ((UNTEN, 8.4, 'halle'), (8.4, zt, 'glas')):
            _glas(N, i, [(-W(za), W(za), za), (W(za), W(za), za), (W(zb), W(zb), zb), (-W(zb), W(zb), zb)], m, pl[i], N.mal.mats[m]['breite'])
        if st > 1:
            for za, zb in ((60.5, 69.), (13.5, 23.)):
                _glas(N, i, [(-6., W(za) + .12, za), (6., W(za) + .12, za), (6., W(zb) + .12, zb), (-6., W(zb) + .12, zb)], 'lamelle', pl[i], N.mal.mats['lamelle']['breite'])
            continue
        # Rahmen auf der geneigten Seite: Kästen, die der Neigung folgen
        def kasten(u0, u1, z0, z1, v, mat, ohne=''):
            q = lambda u, z, d: (*_p(u, W(z) + d, i), z)
            N.flaeche([q(u0, z0, v), q(u1, z0, v), q(u1, z1, v), q(u0, z1, v)], mat)
            N.flaeche([q(u0, z1, v), q(u1, z1, v), q(u1, z1, 0.), q(u0, z1, 0.)], mat)
            N.flaeche([q(u0, z0, 0.), q(u1, z0, 0.), q(u1, z0, v), q(u0, z0, v)], mat)
            N.flaeche([q(u0, z0, 0.), q(u0, z0, v), q(u0, z1, v), q(u0, z1, 0.)], mat)
            N.flaeche([q(u1, z0, v), q(u1, z0, 0.), q(u1, z1, 0.), q(u1, z1, v)], mat)
        # Rippen: in jedem Geschoss ein weißer Balken, in den Technikgeschossen Lamellenfelder
        z = 105.2
        while z > 24.:
            if not 59. < z < 69.5:
                kasten(-6.1, 6.1, z, z + 1.05, .8, 'rippe')
            z -= 4.2
        for za, zb in ((60.5, 69.), (13.5, 23.)):
            kasten(-6.1, 6.1, za, zb, .25, 'lamelle')
            for s in (-1, 1):
                a, b = sorted((s * 9.4, s * 11.))
                kasten(a, b, za - 2.5, zb + 1., .25, 'lamelle')
                a, b = sorted((s * 11.8, s * (W(za + 4) - 1.6)))
                kasten(a, b, za + 3.6, za + 4.5, .7, 'rippe')
            # Zier an der Gebäudekante
            zz = za + 4.
            x, y = _p(W(zz) + .1, W(zz) + .1, i)
            N.quader(x - .9, y - .9, zz - 1.6, x + .9, y + .9, zz + 1.6, 'zier', dreh=45.)
        # helle Kante der Ecke
        for za, zb in ((8.4, zt),):
            e = .45
            p = lambda z, a, b: (*_p(W(z) + a, W(z) + b, i), z)
            N.flaeche([p(za, -e, .12), p(za, .12, .12), p(zb, .12, .12), p(zb, -e, .12)], 'metall')
            N.flaeche([p(za, .12, .12), p(za, .12, -e), p(zb, .12, -e), p(zb, .12, .12)], 'metall')
        # Vordach über der Halle
        kasten(-W(8.4), W(8.4), 8., 8.9, 1.5, 'metall')
    N.flaeche([(*_p(-24.6, 24.6, i), zt) for i in range(4)], 'dach')
    # Band mit den Münzen
    h = 23.4
    r = ring(h, h)
    for i, (p, q) in enumerate(kanten(r)):
        N.flaeche([(*p, zt), (*q, zt), (*q, Z0), (*p, Z0)], 'band', plan=pl[i])
        if st < 2:
            F, L = rahmen(p, q)
            for s in (-1, 1):
                for u in (9.5, 12.6, 15.8, 19.0):
                    quaderz(N, F, s * u - 1.1, s * u + 1.1, 0., .12, zt + 3.6, Z0 - 2.2, 'fenster', 'h')
            quaderz(N, F, -L / 2 - .5, L / 2 + .5, 0., .9, zt - .2, zt + .9, 'metall', 'h')
            quaderz(N, F, -L / 2 - .5, L / 2 + .5, 0., .9, Z0 - .9, Z0, 'metall', 'h')
        x, y = _p(0., h, i)
        nx, ny = _p(0., 1., i)
        _scheibe(N, x, y, nx, ny, 117.6, 6.9, 3.4, st)


def _kasten(N, h, z0, z1, mat, st, plan=None, h1=None):
    """Quadratischer Aufbau, halbe Breite h unten, h1 oben, mit Deckel"""
    h1 = h if h1 is None else h1
    B = N.mal.mats[mat]['breite']
    for i in range(4):
        _glas(N, i, [(-h, h, z0), (h, h, z0), (h1, h1, z1), (-h1, h1, z1)], mat, -1 if plan is None else plan[i], B)
    N.flaeche([(*_p(-h1, h1, i), z1) for i in range(4)], 'dach')


def _platte(N, h, z0, z1, aus=.6, mat='metall'):
    """Ausladendes Gesims: unten schmaler als oben"""
    for i in range(4):
        N.flaeche([(*_p(-h, h, i), z0), (*_p(h, h, i), z0), (*_p(h + aus, h + aus, i), z1), (*_p(-h - aus, h + aus, i), z1)], mat)
        N.flaeche([(*_p(-h - aus, h + aus, i), z1), (*_p(h + aus, h + aus, i), z1), (*_p(h + aus, h + aus, i), z1 + .35), (*_p(-h - aus, h + aus, i), z1 + .35)], mat)
    N.flaeche([(*_p(-h - aus, h + aus, i), z1 + .35) for i in range(4)], 'dach')


def krone(N, st, pl):
    zt = Z0 + KORB * KORBH  # 390.6
    n = (40, 20, 10)[st]
    N.dreh([(24.6, zt - 1.6), (25.2, zt - .2), (25.2, zt + .7), (23.6, zt + 1.4), (18., zt + 2.6), (0., zt + 2.8)], 'metall', n=n, zu=False)
    _kasten(N, 15.6, zt + 1.5, zt + 9.4, 'glas', st, pl, 16.4)
    _platte(N, 16.4, zt + 9.4, zt + 10.4, .9)
    _kasten(N, 12.2, zt + 10.4, zt + 14.6, 'glas', st, pl, 12.8)
    _platte(N, 12.8, zt + 14.6, zt + 15.4, .7)
    z0, z1 = zt + 15.4, 437.2
    if st < 2:
        for i in range(4):  # Böcke vor den vier Seiten und Gitterantennen auf den Ecken
            nx, ny = _p(0., 1., i)
            for s in (-1, 1):
                a, b = (*_p(s * 5.4, 12.6, i), zt + 10.6), (*_p(s * 1.3, 8.8, i), zt + 22.)
                w = .75
                q = lambda p, d, e: (p[0] - ny * d + nx * e, p[1] + nx * d + ny * e, p[2])
                R = [(-w, 0.), (w, 0.), (w, 1.3), (-w, 1.3)]
                for (d0, e0), (d1, e1) in zip(R, R[1:] + R[:1]):
                    N.flaeche([q(a, d1, -e1), q(b, d1, -e1), q(b, d0, -e0), q(a, d0, -e0)], 'metall')
            if st == 0:
                x, y = _p(13.6, 13.6, i)
                for k in range(4):
                    N.quader(x - 1.7 + k * 1.1, y - .12, z0, x - 1.5 + k * 1.1, y + .12, z0 + 5., 'metall', dreh=45., um=(x, y))
                for k in range(4):
                    N.quader(x - 1.8, y - .1, z0 + .8 + k * 1.3, x + 1.8, y + .1, z0 + 1. + k * 1.3, 'metall', dreh=45., um=(x, y))
    # kleiner Korb mit umlaufenden Bändern
    h = lambda z: 7.7 + (z - z0) / (z1 - z0) * 1.9
    _kasten(N, h(z0), z0, z1, 'krone', st, pl, h(z1))
    if st < 2:
        k = 0
        while z0 + 2.4 + k * 2.5 < z1 - 3:
            z = z0 + 2.4 + k * 2.5
            for p, q in kanten(ring(h(z), h(z))):
                F, L = rahmen(p, q)
                quaderz(N, F, -L / 2 - .45, L / 2 + .45, 0., .45, z, z + .45, 'metall', 'h')
            k += 1
        for i in range(4):
            x, y = _p(0., h(z1), i)
            F = (x, y, *_p(0., 1., i))
            quaderz(N, F, -1.5, 1.5, 0., 1.1, z1 - 2.6, z1 - .4, 'zier', 'h')
            quaderz(N, F, -.4, .4, -.6, .8, z1 - 6.2, z1 - 2.6, 'zier', 'h')
            x, y = _p(h(z1) + .6, h(z1) + .6, i)
            N.quader(x - .9, y - .9, z1 - 4., x + .9, y + .9, z1 - .4, 'zier', dreh=45.)
    # gestapelte Gesimse
    for k in range(4):
        _platte(N, 8.5 + .55 * k, z1 + 2.95 * k, z1 + 2.95 * k + 2.6, 1.)
    zc = z1 + 11.8
    _kasten(N, 5.1, zc, 461.6, 'lamelle', st, None, 4.7)
    if st < 2:
        for z in (zc + 3., zc + 7.):
            for p, q in kanten(ring(4.95, 4.95)):
                F, L = rahmen(p, q)
                quaderz(N, F, -L / 2 - .3, L / 2 + .3, 0., .3, z, z + .5, 'metall', 'h')
    m = (20, 12, 6)[st]
    N.dreh([(3.4, 461.6), (3.8, 463.2), (6.4, 465.), (7., 465.8), (7., 466.6), (5.2, 467.2), (3.1, 467.4)] if st < 2 else [(3.4, 461.6), (7., 465.8), (3., 467.4)], 'metall', n=m, zu=False)
    # Nadel: unten glatter Schaft, oben Ringe
    prof = [(2.9, 467.4), (2.0, 491.)]
    if st < 2:
        z = 491.
        while z < 504.6:
            prof += [(1.95, z + .1), (1.95, z + .9), (1.35, z + 1.), (1.35, z + 1.6)]
            z += 1.7
        prof += [(1.5, 505.), (1.5, 506.4), (.7, 507.6), (0., 508.2)]
    else:
        prof += [(1.7, 505.), (0., 508.2)]
    N.dreh(prof, 'nadel', n=(16, 8, 5)[st])


ZENTRUMSBAU = [(-83.9, -22.5), (-76.8, -22.7), (-57., -23.1), (-56.8, -13.7), (-56.2, 13.7), (-32., 13.5), (-32., 30.), (-11.8, 42.7), (-11.4, 57.), (25.4, 56.2), (25.7, 68.2), (26.2, 95.), (-1.5, 95.6), (-46., 96.6), (-93.5, 97.5), (-94.7, 37.8), (-95.5, 1.8), (-96., -22.3)]


def zentrum(N, st):
    """Einkaufszentrum neben dem Turm: heller Stein mit Glasfeldern, zurückgesetztes Obergeschoss, quer darüber die gewölbte Glashalle"""
    r = ZENTRUMSBAU
    H = 27.
    B = N.mal.mats['mall']['breite']
    for a, b in kanten(r):
        L = math.dist(a, b)
        N.flaeche([(*a, UNTEN), (*b, UNTEN), (*b, H), (*a, H)], 'mall', uv=[(0., UNTEN / B), (L / B, UNTEN / B), (L / B, H / B), (0., H / B)], plan=N.mal.pl((b[1] - a[1], a[0] - b[0], 0)))
        if st < 2 and L > 9:
            F, _ = rahmen(a, b)
            quaderz(N, F, -L / 2 - .6, L / 2 + .6, 0., .9, H - 1.4, H + .5, 'stein', 'h')
            quaderz(N, F, -L / 2 - .4, L / 2 + .4, 0., .6, 7.2, 8.4, 'stein', 'h')
            m = max(2, round(L / 8.4))
            for k in range(m + 1):  # Pfeiler
                u = -L / 2 + L * k / m
                quaderz(N, F, u - .75, u + .75, 0., .7, UNTEN, H - 1.4, 'stein', 'hou')
            if L > 16:  # Glasfelder mit grünem Schein
                for k in range(m):
                    u = -L / 2 + L * (k + .5) / m
                    quaderz(N, F, u - 2.7, u + 2.7, 0., .15, 1., 6.6, 'halle', 'h')
                    quaderz(N, F, u - 2.7, u + 2.7, 0., .15, 10., 23.8, 'glas', 'h')
    # Dach aus einfachen Stücken (Umriss ist hohl gewinkelt)
    for x0, y0, x1, y1 in ((-95.9, -22.4, -56.8, 13.6), (-95.4, 13.6, -32., 57.), (-94.6, 57., 25.9, 95.7), (-32., 42., -11.6, 57.)):
        N.flaeche([(x0, y0, H), (x1, y0, H), (x1, y1, H), (x0, y1, H)], 'dach')
    # Glashalle: flache Tonne auf der Diagonale von Südwest nach Nordost
    c, s = math.cos(math.radians(45)), math.sin(math.radians(45))
    n = (14, 8, 4)[st]
    P = lambda t, a, k=1.: (-49. + t * c * k - math.cos(a) * 15 * s, 55. - t * s * -k * -1 + math.cos(a) * -15 * c, H + 2. + math.sin(a) * 11.)
    BB = N.mal.mats['glas']['breite']
    for k in range(n):
        a, b = math.pi * k / n, math.pi * (k + 1) / n
        q = [P(-34, a), P(34, a), P(34, b), P(-34, b)]
        N.flaeche(q, 'glas', uv=[(0, a * 14 / BB), (68 / BB, a * 14 / BB), (68 / BB, b * 14 / BB), (0, b * 14 / BB)])
    for t in (-34, 34):
        q = [P(t, math.pi * k / n) for k in range(n + 1)]
        N.flaeche(q if t < 0 else q[::-1], 'glas')


def _turm(M, st):
    N = M.netz('taipei%d' % st)
    pl = [M.pl(n) for n in ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))]
    sockel(N, st, pl)
    for k in range(KORB):
        korb(N, Z0 + k * KORBH, 24.3, 27.2, st, pl)
    krone(N, st, pl)
    zentrum(N, st)
    return N


def taipei101(lib, aus):
    M = MalA('taipei-101', lib, aus, name='Taipei 101', gross=12., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 40.
    glas = dict(schmutz=.12, var=.05, streifen=.05, patina=0., kante=0., bild=True)
    M.foto('glas', 'asien_taipei', 16.8, hell=.125, farbe=(.78, 1.05, 1.10), rau=.8, dichte=.7, **glas)
    M.foto('halle', 'asien_taipei', 16.8, hell=.075, farbe=(.80, 1.04, 1.10), rau=.7, dichte=.6, **glas)
    M.foto('krone', 'asien_taipei', 12., hell=.08, farbe=(1.36, .97, .91), rau=.9, dichte=.8, **glas)
    M.foto('muenze', 'asien_taipei', 9., hell=.15, farbe=(.85, 1.04, 1.08), rau=.8, dichte=1., **glas)
    M.foto('lamelle', 'asien_lamelle', 8., hell=.13, farbe=(1.08, .99, .92), rau=1., dichte=.7, schmutz=.2, var=.06, streifen=.1, kante=0.)
    M.foto('band', 'asien_lamelle', 12., hell=.21, farbe=(1.04, 1., .95), rau=1., dichte=.8, schmutz=.2, var=.06, streifen=.1, kante=0.)
    M.foto('mall', 'Granite002B', 3., hell=.40, farbe=(1.08, 1., .90), schmutz=.25, var=.05, streifen=.12, kante=0., dichte=.5)
    M.foto('stein', 'Granite002B', 3., hell=.46, farbe=(1.07, 1., .91), schmutz=.25, var=.05, streifen=.12, kante=.03, dichte=.5)
    M.farbton('metall', (.40, .39, .36), rau=.45, schmutz=.25, var=.06, streifen=.08, kante=0., dichte=.8)
    M.farbton('zier', (.60, .59, .55), rau=.4, schmutz=.3, var=.05, streifen=.05, kante=0., dichte=1.2)
    M.farbton('rippe', (.66, .68, .64), rau=.5, schmutz=.2, var=.05, streifen=.08, kante=0., dichte=.8)
    M.farbton('nadel', (.44, .42, .38), rau=.5, schmutz=.25, var=.06, streifen=.1, kante=0., dichte=1.2)
    M.farbton('kerbe', (.028, .050, .056), rau=.35, schmutz=.1, var=.06, streifen=0., kante=0., dichte=.6)
    M.farbton('fenster', (.045, .060, .064), rau=.3, schmutz=.1, var=.1, streifen=0., kante=0., dichte=.6)
    M.farbton('dach', (.24, .23, .22), rau=.9, schmutz=.3, var=.08, streifen=0., kante=0., dichte=.2)
    for st in (0, 1, 2):
        M.stufe(st, _turm(M, st), kaefig=(.5, 1.5, 4.)[st])
    w = welt(*ZENTRUM)
    g = [(34., -34.)] + [(34., 55.)] + [(x, y) for x, y in ZENTRUMSBAU[8:]] + [(-84., -34.)]
    M.fertig(*ZENTRUM, wikidata='Q83101', name_lokal='台北101', sicht=12000, ao=.55, grund=[w(x, y) for x, y in g])


ALLE = {'taipei101': taipei101}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
