# Wahrzeichen Taipeh: Nationale Chiang-Kai-shek-Gedächtnishalle. Grundrisse aus der Karte (OSM: drei Terrassen, Treppen mit 94 Stufen, Dachumrisse, Terrasse 14,5 m), Höhe 76 m, Wände und Dachkanten nach Fotos ausgemessen.
# Nullpunkt: Mitte der Halle, Schauseite -y (Westnordwest); die Strecke läuft links die Freitreppe hinauf bis vor das Bogentor
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import UNTEN, Dach, MalA, arbeite, boden, feld, kanten, quaderz, rahmen, ring, treppe, welt  # noqa: E402
from mark_palast import _farben  # noqa: E402

PUNKT, NORD = (25.034655, 121.521781), 118.4
_lon, _lat = welt(*PUNKT, NORD)(-.2, 4.45)
MITTE = (_lat, _lon, NORD)
Z1, Z2, ZP = 6.95, 10.9, 14.5  # Oberkanten der drei Terrassen
GRUND = 12.3                  # Vorplatz über dem Meer
YV, YT = 39.7, 85.4           # obere und untere Kante der Freitreppe
T8 = math.tan(math.pi / 8)


def _gelaender(N, a, b, za, zb, st, h=1.15):
    """Marmorgeländer von a nach b, auch schräg: Pfosten mit Kopf, Handlauf, Brüstungsplatte"""
    F, L = rahmen(a, b)
    x, y, nx, ny = F
    P = lambda u, v, dz: (x - ny * u + nx * v, y + nx * u + ny * v, za + (zb - za) * (u / L + .5) + dz)
    band = lambda u0, u1, d, z0, z1, oben=True, unten=False: [N.flaeche(q, 'marmor') for q in ([P(u0, d, z0), P(u1, d, z0), P(u1, d, z1), P(u0, d, z1)], [P(u1, -d, z0), P(u0, -d, z0), P(u0, -d, z1), P(u1, -d, z1)], [P(u0, d, z1), P(u1, d, z1), P(u1, -d, z1), P(u0, -d, z1)], [P(u0, -d, z0), P(u1, -d, z0), P(u1, d, z0), P(u0, d, z0)])[:3 + unten if oben else 2]]
    if st:
        return band(-L / 2, L / 2, .1, 0., h * .85)
    n = max(1, round(L / 3.9))
    for k in range(n + 1):
        u = -L / 2 + L * k / n
        p = P(u, 0, 0)
        quaderz(N, (p[0], p[1], nx, ny), -.17, .17, -.17, .17, p[2] - .1, p[2] + h * 1.02, 'marmor', 'u')
        N.dreh([(.12, p[2] + h * 1.02), (.20, p[2] + h * 1.2), (0., p[2] + h * 1.42)], 'marmor', n=6, mitte=p[:2], zu=False)
        if k < n:
            u1 = -L / 2 + L * (k + 1) / n
            band(u + .17, u1 - .17, .09, h * .74, h * .88, unten=True)
            band(u + .17, u1 - .17, .06, 0., h * .52)
            m = (u + u1) / 2
            band(m - .3, m + .3, .055, h * .52, h * .74, oben=False)


def _lauf(N, x, y, nx, ny, w, l, z, st, innen=0.):
    """Freitreppe mit Wangen und Geländern, von der oberen Kante (x, y) nach außen"""
    F = (x, y, nx, ny)
    treppe(N, F, w, l, 0., z, st, mat='stufen', wange=.36, steig=.16)
    P = lambda u, v: (x - ny * u + nx * v, y + nx * u + ny * v)
    for e in (-1, 1):
        u = e * (w + .18)
        _gelaender(N, P(u, 0), P(u, l), z + .16, .2, st)


def _terrassen(N, st):
    stufen = ((62., 61.7, 0., Z1), (49.9, 49.7, Z1, Z2), (39.9, 39.7, Z2, ZP))
    for i, (X, Y, z0, z1) in enumerate(stufen):
        for s, (a, b) in enumerate(kanten(ring(X, Y))):
            F, L = rahmen(a, b)
            feld(N, a, b, UNTEN if i == 0 else z0, z1, 'quader')
            luecke = (-20.2, 20.2) if s == 0 else (-4.9, 4.9) if s in (1, 3) else None
            p = lambda u: (F[0] - F[3] * u - F[2] * .15, F[1] + F[2] * u - F[3] * .15)
            for u0, u1 in ((-L / 2 + .15, luecke[0]), (luecke[1], L / 2 - .15)) if luecke else ((-L / 2 + .15, L / 2 - .15),):
                v = .3 if s % 2 == 0 else -.15
                e0, e1 = u0 - v * (u0 < -L / 2 + 1), u1 + v * (u1 > L / 2 - 1)
                quaderz(N, F, e0, e1, -.5, .15, z1 - .38, z1 + .025, 'marmor', 'hu' + ('lr' if s % 2 else ''))
                if st == 0:
                    quaderz(N, F, e0, e1, 0., .12, z0, z0 + .5, 'marmor', 'hu' + ('lr' if s % 2 else ''))
                if st < 2:
                    _gelaender(N, p(u0), p(u1), z1, z1, st)
                else:
                    feld(N, p(u0), p(u1), z1, z1 + 1., 'marmor'), feld(N, p(u1), p(u0), z1, z1 + 1., 'marmor')
        N.flaeche([(-X, -Y, z1), (X, -Y, z1), (X, Y, z1), (-X, Y, z1)], 'pflaster')
    l = YT - YV
    for s in (-1, 1):
        _lauf(N, s * 13.75, -YV, 0, -1, 5.9, l, ZP, st)
        _lauf(N, s * 39.9, .0, s, 0, 4.3, 43.1, ZP, st)
        for y in (-9.6, 9.6):  # Bogentore im Sockel neben den Seitentreppen
            n = (10, 6, 4)[st]
            um = lambda r, h: [(r, 0.)] + [(math.cos(math.pi * k / n) * r, h + math.sin(math.pi * k / n) * r) for k in range(n + 1)] + [(-r, 0.)]
            q = lambda r, h, d: [(s * (62. + d), y + s * u, z + .02) for u, z in um(r, h)]
            N.flaeche(q(2.45, 2.7, .10), 'tor')
            A, B = q(3.1, 2.7, .22), q(2.45, 2.7, .22)
            for i in range(len(A) - 1):
                N.flaeche([A[i], A[i + 1], B[i + 1], B[i]], 'marmor')
                if st == 0:
                    N.flaeche([A[i + 1], A[i], (s * 62., *A[i][1:]), (s * 62., *A[i + 1][1:])], 'marmor')
                    N.flaeche([B[i], B[i + 1], (s * 62.1, *B[i + 1][1:]), (s * 62.1, *B[i][1:])], 'marmor')
    _gelaender(N, (-7.4, -YV + .16), (7.4, -YV + .16), ZP, ZP, st)  # oben quer hinter der Reliefplatte
    # Marmorplatte mit Relief zwischen den Treppen (ohne Wappen)
    N.flaeche([(-7.35, -YT, .35), (7.35, -YT, .35), (7.35, -YV, ZP + .06), (-7.35, -YV, ZP + .06)], 'relief')
    N.flaeche([(-7.5, -YT, UNTEN), (7.5, -YT, UNTEN), (7.5, -YT, .35), (-7.5, -YT, .35)], 'marmor')


def _bogenwand(N, st, hc, c):
    """Vorderwand mit dem großen Bogentor; hc(z): Abstand der geneigten Wand von der Mitte"""
    zo, w, zk = 36.8, 5.3, ZP + 7.5
    n = (20, 10, 6)[st]
    P = lambda x, z, d=0.: (x, -hc(z) - d, z)
    for s in (-1, 1):
        p = [P(s * c(ZP), ZP), P(s * w, ZP), P(s * w, zk), P(s * w, zo), P(s * c(zo), zo)]
        N.flaeche(p if s < 0 else p[::-1], 'quader')
    B = [(math.cos(math.pi * (1 - k / n)) * w, zk + math.sin(math.pi * k / n) * w) for k in range(n + 1)]
    for (x0, z0), (x1, z1) in zip(B, B[1:]):
        N.flaeche([P(x0, z0), P(x1, z1), P(x1, zo), P(x0, zo)], 'quader')
    um = [(-w, ZP)] + B + [(w, ZP)]
    yt = -17.4
    for (x0, z0), (x1, z1) in zip(um, um[1:]):  # Laibung
        N.flaeche([P(x0, z0), (x0, yt, z0), (x1, yt, z1), P(x1, z1)], 'marmor')
    N.flaeche([(x, yt, z) for x, z in um[::-1]], 'tor')
    N.flaeche([P(-w, ZP + .02), P(w, ZP + .02), (w, yt, ZP + .02), (-w, yt, ZP + .02)], 'pflaster')
    if st == 0:  # Türflügel mit Füllungen
        F = (0., yt, 0., -1.)
        quaderz(N, F, -.10, .10, 0., .12, ZP, ZP + 12.5, 'bronze', 'hu')
        for z in (ZP + 1.6, ZP + 7.4, ZP + 9.0):
            b = 5.2 if z < zk else math.sqrt(max(.1, w * w - (z - zk) ** 2)) - .1
            quaderz(N, F, -b, b, 0., .10, z, z + .35, 'bronze', 'hlr')
        for x in (-3.4, -1.7, 1.7, 3.4):
            quaderz(N, F, x - .09, x + .09, 0., .07, ZP, ZP + 7.4, 'bronze', 'hou')
    # Rahmen mit Mäander, 35 cm vor der Wand
    r1 = 7.3
    A = [(-r1, ZP), (-r1, zk)] + [(math.cos(math.pi * (1 - k / n)) * r1, zk + math.sin(math.pi * k / n) * r1) for k in range(1, n)] + [(r1, zk), (r1, ZP)]
    I = [(-w, ZP), (-w, zk)] + B[1:-1] + [(w, zk), (w, ZP)]
    lauf = 0.
    for i in range(len(A) - 1):
        l = math.dist(I[i], I[i + 1]) * 1.18
        N.flaeche([P(*A[i], .35), P(*I[i], .35), P(*I[i + 1], .35), P(*A[i + 1], .35)][::1], 'maeander', uv=[(lauf / 1.9, 1.), (lauf / 1.9, 0.), ((lauf + l) / 1.9, 0.), ((lauf + l) / 1.9, 1.)])
        lauf += l
        if st < 2:
            N.flaeche([P(*A[i + 1]), P(*A[i]), P(*A[i], .35), P(*A[i + 1], .35)], 'marmor')
            N.flaeche([P(*I[i]), P(*I[i + 1]), P(*I[i + 1], .35), P(*I[i], .35)], 'marmor')


def _dreh4(k, p):
    x, y, z = p
    return ((x, y, z), (-y, x, z), (-x, -y, z), (y, -x, z))[k]


def _koerper(N, st):
    """Vier geneigte Eckblöcke, dazwischen die zurückgesetzte Wand mit dem Bogentor, oben mit abgeschrägten Ecken"""
    zo, ze, kappe = 36.8, 31.6, 1.7
    hc = lambda z: 24.2 - (z - ZP) / (zo - ZP) * 2.8
    c = lambda z: hc(z) - 7.
    ha = lambda z: 27.4 - (z - ZP) / (ze - ZP) * 2.8
    I = 11.6
    _bogenwand(N, st, hc, c)
    for k in range(4):
        R = lambda *p: [_dreh4(k, q) for q in p]
        if k:
            N.flaeche(R((-c(ZP), -hc(ZP), ZP), (c(ZP), -hc(ZP), ZP), (c(zo), -hc(zo), zo), (-c(zo), -hc(zo), zo)), 'quader')
        N.flaeche(R((c(ZP), -hc(ZP), ZP), (hc(ZP), -c(ZP), ZP), (hc(zo), -c(zo), zo), (c(zo), -hc(zo), zo)), 'quader')
        # Eckblock rechts vorn: zwei geneigte Außenseiten, zwei Innenseiten
        a0, a1 = ha(ZP), ha(ze)
        N.flaeche(R((I, -a0, ZP), (a0, -a0, ZP), (a1, -a1, ze), (I, -a1, ze)), 'quader')
        N.flaeche(R((a0, -a0, ZP), (a0, -I, ZP), (a1, -I, ze), (a1, -a1, ze)), 'quader')
        N.flaeche(R((I, -20., ZP), (I, -a0, ZP), (I, -a1, ze), (I, -20., ze)), 'quader')
        N.flaeche(R((a0, -I, ZP), (20., -I, ZP), (20., -I, ze), (a1, -I, ze)), 'quader')
        b, i = a1 + .55, I - .45  # Abdeckplatte
        U = [(i, -b), (b, -b), (b, -i), (20., -i), (20., -20.), (i, -20.)]
        zk = ze + kappe
        for p, q in zip(U[:3] + U[-1:], U[1:4] + U[:1]):
            N.flaeche(R((*p, ze), (*q, ze), (*q, zk), (*p, zk)), 'marmor')
        N.flaeche(R(*[(*p, zk) for p in U]), 'marmor')
        N.flaeche(R(*[(*p, ze) for p in U[::-1]]), 'marmor')
        for A, B in (((-c(zo) - .1, -hc(zo) - .2), (c(zo) + .1, -hc(zo) - .2)), ((c(zo) + .1, -hc(zo) - .2), (hc(zo) + .2, -c(zo) - .1))):  # Gesims
            N.flaeche(R((*A, zo - .7), (*B, zo - .7), (*B, zo), (*A, zo)), 'marmor')
    v = hc(zo) + .2, c(zo) + .1
    N.flaeche([(-v[1], -v[0], zo), (v[1], -v[0], zo), (v[0], -v[1], zo), (v[0], v[1], zo), (v[1], v[0], zo), (-v[1], v[0], zo), (-v[0], v[1], zo), (-v[0], -v[1], zo)], 'marmor')


def _achtdach(N, st, at, ecke, zt, auf, ao, zo, hohl, aw, zw, zi, grat=.42):
    """Achteckiges Dach: at Abstand der Traufe von der Mitte, ecke: so weit ziehen die Ecken nach außen, auf: so hoch steigen sie, (ao, zo) oberer Rand, aw: Wand darunter von zw an, zi: Oberkante der Untersicht an der Wand"""
    M, b = N.mal, N.mal.mats['ziegel']['breite']
    nt, ns = (12, 6, 4)[st], ((5, 3, 2) if ao > 3 else (9, 5, 3))[st]
    T = [-1 + 2 * i / nt for i in range(nt + 1)]
    dick = .55
    for k in range(8):
        w = -math.pi / 2 + k * math.pi / 4
        nx, ny = math.cos(w), math.sin(w)

        def P(t, a, zz, e=1.):
            h = a * T8 * t
            x, y = nx * a - ny * h, ny * a + nx * h
            l, g = math.hypot(x, y), e * abs(t) ** 3
            return x * (1 + ecke * g / l), y * (1 + ecke * g / l), zz + auf * g

        def D(t, s, dz=0.):
            return P(t, at + (ao - at) * s, zt + (zo - zt) * ((1 - hohl) * s + hohl * s * s) + dz, (1 - s) ** 2)
        S = [i / ns for i in range(ns + 1)]
        weg = [0.]
        for s0, s1 in zip(S, S[1:]):
            weg.append(weg[-1] + math.dist(D(0, s0), D(0, s1)))
        for j in range(ns):
            for t0, t1 in zip(T, T[1:]):
                u = lambda t, s: (at + (ao - at) * s) * T8 * t / b
                N.flaeche([D(t0, S[j]), D(t1, S[j]), D(t1, S[j + 1]), D(t0, S[j + 1])], 'ziegel', uv=[(u(t0, S[j]), weg[j] / b), (u(t1, S[j]), weg[j] / b), (u(t1, S[j + 1]), weg[j + 1] / b), (u(t0, S[j + 1]), weg[j + 1] / b)])
        ai = aw + (1.9 if st < 2 else .1)
        for t0, t1 in zip(T, T[1:]):  # Ziegelkante, weiße Traufe, Untersicht mit weißen Sparren
            q = lambda t, dz, a=at: P(t, a, zt + dz)
            N.flaeche([q(t0, -.16), q(t1, -.16), q(t1, .02), q(t0, .02)], 'rand')
            N.flaeche([q(t0, -dick, at - .12), q(t1, -dick, at - .12), q(t1, -.16, at - .12), q(t0, -.16, at - .12)], 'weiss')
            if st < 2:
                N.flaeche([q(t0, -.16, at - .12), q(t1, -.16, at - .12), q(t1, -.16), q(t0, -.16)], 'rand')
            i0, i1 = P(t0, ai, zi, .25), P(t1, ai, zi, .25)
            u = lambda t, a: a * T8 * t / 1.9
            N.flaeche([P(t0, aw, zi, 0.), P(t1, aw, zi, 0.), i1, i0], 'weiss')
            N.flaeche([i0, i1, q(t1, -dick, at - .12), q(t0, -dick, at - .12)], 'sparren', uv=[(u(t0, at), 1.), (u(t1, at), 1.), (u(t1, at), 0.), (u(t0, at), 0.)])
        # Wand dahinter und Konsolen
        A, B = ((nx * aw + ny * aw * T8, ny * aw - nx * aw * T8), (nx * aw - ny * aw * T8, ny * aw + nx * aw * T8))
        feld(N, A, B, zw, zi + .3, 'weiss')
        if st < 2:
            m = 4 if ao > 3 else 4
            orte = [((A[0] + (B[0] - A[0]) * (i + .5) / m, A[1] + (B[1] - A[1]) * (i + .5) / m), (nx, ny)) for i in range(m)] + [(B, (math.cos(w + math.pi / 8), math.sin(w + math.pi / 8)))]
            lagen, hz = (5, 2)[st], (zi - zw) * .96
            for i, (p, n) in enumerate(orte):
                F, x = (*p, *n), 1.2 if i == m else 1.
                for j in range(lagen):
                    z0, z1 = zw + .1 + hz * j / lagen, zw + .1 + hz * (j + 1) / lagen
                    aus = (.35 + 2.3 * (j + 1) / lagen) * x
                    quaderz(N, F, -.26, .26, 0., aus, z0, z1 - hz / lagen * .25, 'weiss', 'h' if st == 0 else 'ho')
                    if st == 0:
                        br = .55 + .16 * j
                        quaderz(N, F, -br, br, aus - .62, aus - .1, z1 - hz / lagen * .62, z1 - hz / lagen * .12, 'weiss', '')
        # Grat auf der Kante zum nächsten Feld
        g = Dach(N, st, 1., 1., 0., 1., 'kirizuma')
        pf = [D(1., s) for s in S]
        g.grat([(x, y, z - .05) for x, y, z in pf[::-1]], grat, grat * 1.1, mat='first', kappe='first')
        if st == 0:
            x, y, z = pf[0]
            l = math.hypot(x, y)
            quaderz(N, (x, y, x / l, y / l), -.28, .28, -.5, .25, z - .15, z + .95, 'first', 'u')


def _halle(M, st):
    N = M.netz('cks%d' % st)
    _terrassen(N, st)
    _koerper(N, st)
    _achtdach(N, st, 24.4, 2.5, 40.5, 1.75, 16.4, 44.4, .25, 18.4, 36.8, 41.4)
    _achtdach(N, st, 21.9, 2.5, 47.2, 1.75, .9, 69.2, .42, 16.2, 43.9, 48.2)
    N.dreh([(1.5, 68.4), (1.95, 69.3), (1.75, 70.1), (1.25, 70.6), (1.35, 71.1), (2.05, 72.0), (2.3, 73.1), (2.15, 74.3), (1.5, 75.3), (.5, 75.9), (0., 76.)] if st < 2 else [(1.6, 68.4), (1.3, 70.8), (2.3, 73.1), (1.5, 75.3), (0., 76.)], 'knauf', n=(20, 12, 7)[st], zu=False)
    # Namenstafel ohne Schrift unter der unteren Traufe
    F = (0., -23.0, 0., -1.)
    quaderz(N, F, -2.0, 2.0, -.25, .25, 33.6, 39.0, 'tafelrahmen', '')
    quaderz(N, F, -1.25, 1.25, 0., .32, 34.4, 38.2, 'tafel', 'h')
    return N


def _cksfarben(M):
    _farben(M)
    hell = dict(einfarbig=True, moos=0, patina=0)
    M.foto('quader', 'asien_haustein', 4.8, hell=.60, farbe=(1.0, 1., .975), schmutz=.35, var=.10, streifen=.35, kante=.01, dichte=.35, rau=.8, **hell)
    M.foto('marmor', 'asien_putz', 1.6, hell=.62, farbe=(1.0, 1., .97), schmutz=.35, var=.08, streifen=.2, kante=.01, dichte=.5, rau=.7, nk=.5, **hell)
    M.foto('relief', 'asien_putz', 1.1, hell=.62, farbe=(1.0, 1., .97), schmutz=.3, var=.12, streifen=.1, kante=.01, nk=1., dichte=.4, **hell)
    M.foto('stufen', 'asien_mauer', 3.4, hell=.16, farbe=(1., 1., .97), schmutz=.4, var=.12, streifen=.1, kante=0, nk=.6, dichte=.3, **hell)
    M.foto('pflaster', 'asien_mauer', 3.4, hell=.40, farbe=(1.01, 1., .96), schmutz=.4, var=.10, streifen=0, kante=0, nk=.6, dichte=.25, **hell)
    M.foto('maeander', 'asien_raimonhell', 1.9, hell=.58, farbe=(1.0, 1., .96), schmutz=.3, var=.05, streifen=.1, kante=0, dichte=.6, **hell)
    M.foto('sparren', 'asien_sparren', 1.9, hell=.52, farbe=(.965, 1., 1.045), dichte=.4, schmutz=.08, var=.04, streifen=0, kante=0, dreck=(.22, .23, .24), **hell)
    M.farbton('weiss', (.565, .590, .620), rau=.85, schmutz=.14, var=.06, streifen=.08, kante=0, dichte=.6, dreck=(.24, .25, .26))
    blau = (.42, .74, 1.95)  # fast nachtblau glasiert, nach Fotos gemessen
    M.dachreihen = 8
    M.foto('ziegel', 'asien_kawara8j', .36 * 8, einfarbig=True, hell=.030, farbe=blau, rau=.45, schmutz=.15, var=.10, streifen=.15, patina=0, kante=0, dichte=.35, dreck=(.03, .03, .05))
    M.farbton('first', (.012, .022, .060), rau=.45, schmutz=.2, var=.10, streifen=.1, kante=.004, dichte=.7)
    M.farbton('rand', (.012, .022, .060), rau=.45, schmutz=.2, var=.10, streifen=.1, kante=.004, dichte=.7)
    M.farbton('knauf', (.42, .155, .060), rau=.5, schmutz=.2, var=.12, streifen=.2, kante=.004, dichte=1.)
    M.farbton('tafelrahmen', (.50, .33, .24), rau=.7, schmutz=.3, var=.1, streifen=.1, kante=.01, dichte=.8)
    M.farbton('tafel', (.085, .022, .017), rau=.6, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.6)
    M.farbton('tor', (.022, .018, .016), rau=.6, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.4)


def halle(lib, aus):
    M = MalA('chiang-kai-shek-memorial-hall', lib, aus, name='Nationale Chiang-Kai-shek-Gedächtnishalle', gross=3., atlas=(2048, 1024, 512))
    _cksfarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _halle(M, st), kaefig=(.12, .5, 1.2)[st])
    w = welt(*MITTE)
    um = [(-62.5, -62.2), (-20.6, -62.2), (-20.6, -86.), (20.6, -86.), (20.6, -62.2), (62.5, -62.2), (62.5, -5.), (83.5, -5.), (83.5, 5.), (62.5, 5.), (62.5, 62.2), (-62.5, 62.2), (-62.5, 5.), (-83.5, 5.), (-83.5, -5.), (-62.5, -5.)]
    platz = [(-88., -96.), (88., -96.), (88., 68.), (-88., 68.)]
    linie = [(-13.4, -93., GRUND), (-13.6, -YT, GRUND + .05), (-13.9, -YV, GRUND + ZP), (-10.8, -33.6, GRUND + ZP), (-1.5, -26.6, GRUND + ZP), (.1, -23.5, GRUND + ZP), (.1, -19., GRUND + ZP)]
    M.fertig(*MITTE, wikidata='Q540794', name_lokal='中正紀念堂', deckt=['chiang-kai-shek-memorial-hall'], sicht=5000, front=(NORD + 180) % 360, **boden(w, platz, GRUND, 2., 45.), grund=[w(x, y) for x, y in um],
             enge=[{'a': [0., -25.], 'b': [0., -18.], 'frei': 4.8, 'hoch': ZP + 12.4}], bahn=dict(linie=[[*w(x, y), round(z, 2)] for x, y, z in linie], breite=11., anlauf=6))


if __name__ == '__main__':
    arbeite(globals(), argumente())
