# Wahrzeichen Pudong (Shanghai), gesehen vom Bund aus 1 bis 2,5 km: Fernsehturm mit den Kugeln, verdrehter Glasturm, Turm mit der Öffnung, gestufter Turm.
# Eigene Achsen: Nord nach +y, z oben, Meter. Umrisse und Höhen aus der Karte (OpenStreetMap, ODbL), Knicke und Bänder an Fotos vom Bund gemessen. Keine Schriften, keine Firmenzeichen
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import MalA, arbeite, kanten, quaderz, rahmen, welt  # noqa: E402

UNTEN = -3.
GLAS = dict(schmutz=.1, var=.05, streifen=.04, patina=0., kante=0., bild=True)
METALL = dict(schmutz=.22, var=.06, streifen=.08, kante=0., dichte=.4)


def mantel(N, ringe, mat, um=None, oben=None):
    """Haut zwischen gleich langen Umrissen [(Punkte, z oder [z je Punkt])]. mat: Name oder Funktion (Schicht, Kante). Das Foto läuft mit ganzer Zahl um den Umfang"""
    P0 = ringe[0][0]
    n = len(P0)
    s = [0.]
    for a, b in kanten(P0):
        s.append(s[-1] + math.dist(a, b))
    h = lambda z, i: z[i] if isinstance(z, (list, tuple)) else z
    for k, ((A, za), (B, zb)) in enumerate(zip(ringe, ringe[1:])):
        for i in range(n):
            j = (i + 1) % n
            m = mat(k, i) if callable(mat) else mat
            if not m:
                continue
            b = N.mal.mats[m]['breite']
            w = max(1, round(s[-1] * .8 / b)) / s[-1]
            q = [(*A[i], h(za, i)), (*A[j], h(za, j)), (*B[j], h(zb, j)), (*B[i], h(zb, i))]
            if math.dist(q[2], q[3]) < 1e-3:
                q = q[:3]
            N.flaeche(q, m, uv=[(s[i] * w, q[0][2] / b), (s[i + 1] * w, q[1][2] / b), (s[i + 1] * w, q[2][2] / b), (s[i] * w, q[-1][2] / b)][:len(q)])


def deckel(N, P, z, mat='dach'):
    mx, my = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
    for a, b in kanten(P):
        N.flaeche([(*a, z), (*b, z), (mx, my, z)], mat)


# ---------------------------------------------------------------- Fernsehturm mit den Kugeln
PERLE = (31.241892, 121.495260, 4.)


def _kugel(N, r, zc, z0, z1, mat, n, m, rb=None):
    """Kugelzone von z0 bis z1, Foto in Scheiben aufgelegt"""
    b = N.mal.mats[mat]['breite']
    um = max(2, round(2 * math.pi * r / b))
    P = lambda i, z: (math.cos(2 * math.pi * i / n) * R(z), math.sin(2 * math.pi * i / n) * R(z), z)
    R = lambda z: math.sqrt(max(0., r * r - (z - zc) ** 2)) + (rb or 0.)
    w0, w1 = math.asin((z0 - zc) / r), math.asin((z1 - zc) / r)
    Z = [zc + r * math.sin(w0 + (w1 - w0) * k / m) for k in range(m + 1)]
    for k in range(m):
        for i in range(n):
            q = [P(i, Z[k]), P(i + 1, Z[k]), P(i + 1, Z[k + 1]), P(i, Z[k + 1])]
            v0, v1 = [r * (w0 + (w1 - w0) * (k + e) / m) / b for e in (0, 1)]
            u0, u1 = um * i / n, um * (i + 1) / n
            if R(Z[k + 1]) < .05:
                N.flaeche(q[:3], mat, uv=[(u0, v0), (u1, v0), (u1, v1)])
            else:
                N.flaeche(q, mat, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def _rohr(N, a, b, r, n, mat):
    """Rundes Rohr von a nach b (auch schräg)"""
    d = [q - p for p, q in zip(a, b)]
    L = math.sqrt(sum(e * e for e in d))
    d = [e / L for e in d]
    u = (-d[1], d[0], 0.)
    l = math.hypot(*u) or 1.
    u = (u[0] / l, u[1] / l, 0.) if math.hypot(d[0], d[1]) > 1e-6 else (1., 0., 0.)
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    P = lambda p, i: tuple(p[k] + r * (math.cos(2 * math.pi * i / n) * u[k] + math.sin(2 * math.pi * i / n) * v[k]) for k in range(3))
    B = N.mal.mats[mat]['breite']
    w = max(1, round(2 * math.pi * r / B))
    for i in range(n):
        N.flaeche([P(a, i), P(a, i + 1), P(b, i + 1), P(b, i)], mat, uv=[(w * i / n, 0.), (w * (i + 1) / n, 0.), (w * (i + 1) / n, L / B), (w * i / n, L / B)])


def _perle(M, st):
    N = M.netz('perle%d' % st)
    n, k = (48, 28, 16)[st], (18, 12, 8)[st]
    D = lambda prof, mat, m=n, zu=False: N.dreh(prof, mat, n=m, zu=zu)
    # Sockel: flacher runder Bau mit Glasband
    D([(41., UNTEN), (41., 1.2)], 'beton')
    D([(39., 1.2), (39., 6.4)], 'fenster')
    D([(43., 6.4), (43.6, 8.2), (30., 10.4), (12., 11.4), (0., 11.6)], 'hell')
    # drei Säulen und drei schräge Beine
    S = [(-5.5, 7.3), (9.1, 1.7), (-3.3, -8.5)]
    for x, y in S:
        _rohr(N, (x, y, UNTEN), (x, y, 262.), 4.5, k, 'beton')
    for (x0, y0), (x1, y1) in zip([(20.6, 50.6), (36.8, -40.5), (-54.3, -7.8)], [(2.7, 6.7), (4.9, -5.3), (-7.2, -.8)]):
        _rohr(N, (x0, y0, UNTEN), (x1, y1, 88.), 3.3, k, 'beton')
    # untere Kugel: Rippen hell, in der Mitte das farbige Band, darin die dunkle Fensterreihe
    r, zc = 24.4, 96.4
    m = (4, 3, 2)[st]
    _kugel(N, r, zc, 72.2, 89.6, 'hell', n, m + 1)
    _kugel(N, r + .25, zc, 89.6, 94.4, 'rosa', n, 1)
    D([(24.7, 94.4), (25.1, 94.8), (25.1, 95.2), (24., 95.3), (24., 96.9), (25.1, 97.), (25.1, 97.5), (24.6, 97.9)] if st < 2 else [(24.7, 94.4), (24.2, 94.5), (24.2, 97.8), (24.6, 97.9)], 'fenster')
    _kugel(N, r + .25, zc, 97.9, 104.6, 'rosa', n, m - 1)
    _kugel(N, r, zc, 104.6, 119.8, 'hell', n, m + 1)
    if st == 0:
        for z in (75.5, 79., 82.6, 86.2, 107.6, 110.4, 113., 115.4):  # Fugen der Schale als feine Reifen
            q = math.sqrt(r * r - (z - zc) ** 2)
            D([(q, z - .18), (q + .28, z - .1), (q + .28, z + .1), (q, z + .18)], 'beton')
    D([(9., 119.4), (9.6, 120.4), (9.6, 121.4), (0., 121.6)], 'beton', k)
    # kleine Kapseln zwischen den Säulen
    for z in (122.5, 145., 167.4, 189.9, 212.3, 234.8):
        if st == 2:
            D([(2., z - 4.4), (6., z), (6., z + 3.6), (0., z + 4.)], 'rosa2', 10)
            continue
        D([(1.8, z - 6.), (3.2, z - 3.6), (6.2, z - .8), (6.6, z)], 'hell', k)
        D([(6.6, z), (6.9, z + .2), (6.9, z + 1.2), (6.4, z + 1.3), (6.4, z + 2.2), (6.9, z + 2.3), (6.9, z + 3.3), (6.2, z + 3.6)], 'rosa2', k)
        D([(6.2, z + 3.6), (3., z + 4.6), (0., z + 4.8)], 'hell', k)
        for i in range(3):  # Stege zu den Säulen
            a = math.radians(127 + 120 * i)
            F = (0., 0., math.cos(a), math.sin(a))
            quaderz(N, F, -1., 1., 3., 9.2, z + .4, z + 2.8, 'beton', 'hv')
    D([(1.9, 121.), (1.9, 262.)], 'fenster', 8)
    # obere Kugel: Trichter, Umgang, farbige Kuppel
    r, zc = 22.4, 273.4
    D([(0., 250.9), (8.8, 251.), (9.6, 252.4), (14., 254.6), (19.6, 259.6), (22.2, 262.4)], 'hell')
    D([(22.2, 262.4), (23.2, 262.6), (23.2, 263.8), (22.4, 264.), (22.4, 265.8), (23.2, 266.), (23.2, 266.8), (21.7, 267.2)], 'hell')
    _kugel(N, r - .2, zc, 267., 270., 'fenster', n, 1)
    _kugel(N, r, zc, 270., 292.8, 'rosa', n, (6, 5, 4)[st])
    if st < 2:
        D([(22., 269.6), (22.7, 269.9), (22.7, 270.4), (22.2, 270.6)], 'hell')
    # Schaft, kleine Kugel, Mast
    D([(11.2, 292.4), (10.6, 293.4), (6.8, 294.6), (4.9, 306.), (4.9, 308.)], 'beton', k)
    D([(4.6, 307.9), (5.9, 308.), (5.9, 309.), (4.7, 309.2), (4.7, 335.4)], 'schaft', k)
    if st < 2:
        for z in range(312, 335, 4):
            D([(4.7, z), (5.1, z + .1), (5.1, z + .7), (4.7, z + .8)], 'beton', k)
    D([(4.7, 335.4), (5.8, 338.), (6.8, 341.)], 'hell', k)
    _kugel(N, 7.3, 346.6, 341.6, 352.6, 'rosa2', k, (4, 3, 2)[st])
    D([(6.8, 341.), (7.5, 341.2), (7.5, 341.9), (5.3, 342.)], 'hell', k)
    D([(4.4, 352.4), (5.2, 352.8), (5.2, 353.6), (2.75, 354.)], 'hell', k)
    f = (12, 8, 6)[st]
    D([(2.7, 353.8), (2.6, 385.)], 'schaft', f)
    D([(2.6, 385.), (3.5, 385.4), (3.5, 386.6), (2.1, 387.)], 'hell', f)
    D([(2., 386.8), (1.9, 419.)], 'schaft', f)
    D([(1.9, 419.), (2.7, 419.4), (2.7, 420.4), (1.5, 420.8)], 'hell', f)
    D([(1.4, 420.6), (1.2, 446.)], 'mast', f)
    D([(1.2, 446.), (1.6, 446.4), (1.6, 447.2), (.8, 447.6)], 'mast', f)
    D([(.8, 447.4), (.55, 463.), (0., 468.)], 'mast', f)
    return N


def perle(lib, aus):
    M = MalA('oriental-pearl-tower', lib, aus, name='Oriental Pearl Tower', gross=10., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 40.
    M.foto('rosa', 'asien_perle', 9.6, hell=.17, farbe=(1.95, .58, .92), rau=.6, dichte=1., **{**GLAS, 'streifen': .08})
    M.foto('beton', 'Concrete034', 6., hell=.42, farbe=(1.06, 1., .93), schmutz=.3, var=.06, streifen=.18, kante=0., dichte=.5)
    M.farbton('rosa2', (.33, .085, .13), rau=.4, schmutz=.2, var=.08, streifen=.06, kante=0., dichte=.8)
    M.farbton('hell', (.50, .49, .47), rau=.45, **METALL)
    M.farbton('schaft', (.30, .285, .265), rau=.6, **METALL)
    M.farbton('mast', (.52, .52, .53), rau=.5, **METALL)
    M.farbton('fenster', (.035, .040, .046), rau=.3, schmutz=.1, var=.1, streifen=0., kante=0., dichte=.4)
    for st in (0, 1, 2):
        M.stufe(st, _perle(M, st), kaefig=(.5, 1.2, 3.)[st])
    w = welt(*PERLE)
    M.fertig(*PERLE[:2], wikidata='Q209163', name_lokal='东方明珠塔', sicht=12000, ao=.6, grund=[w(math.cos(i * math.pi / 6) * 45, math.sin(i * math.pi / 6) * 45) for i in range(12)])


# ---------------------------------------------------------------- verdrehter Glasturm
WOLKEN = (31.23554, 121.5014)
# Umriss in 450 m Höhe (Karte): gerundetes Dreieck mit einer Kerbe
UMRISS = [(-24.1, 27.9), (-19.8, 29.1), (-18.7, 29.3), (-7.6, 29.4), (3.4, 28.7), (7.8, 27.5), (10., 24.6), (13.9, 14.8), (15., 4.4), (12.6, -3.3), (6.9, -15.), (.8, -27.2), (-2.9, -29.1), (-7.6, -28.6), (-12.3, -27.1), (-22.3, -23.4), (-27.1, -19.2), (-30.6, -16.3),
          (-38.5, -3.1), (-43.8, 8.), (-40.9, 10.), (-42.8, 12.3), (-37.2, 20.7), (-31.7, 24.7)]
MITTE, KERBE = (-13.6, 2.4), 165.
FUGEN = [50., 114., 178., 242., 306., 370., 434., 498., 562.]


def _wolken(M, st):
    N = M.netz('wolken%d' % st)
    U = [(math.hypot(x - MITTE[0], y - MITTE[1]), math.atan2(y - MITTE[1], x - MITTE[0])) for x, y in UMRISS]
    U = U[::-1]  # gegen den Uhrzeigersinn
    U.sort(key=lambda u: (u[1] - math.radians(KERBE) - .02) % (2 * math.pi))  # beginnt gleich nach der Kerbe
    n = len(U)
    mass = lambda z: math.exp(-(z - 450.) * .00121)
    dreh = lambda z: math.radians(218. - 120. * max(0., z) / 632. - KERBE)

    def ring(z, innen=0.):
        return [((r * mass(z) - innen) * math.cos(a + dreh(z)), (r * mass(z) - innen) * math.sin(a + dreh(z))) for r, a in U]
    # Haut mit dunklen Fugen: in jeder Zone einige Schichten, an der Fuge zwei schmale Einschnitte
    Z, art = [UNTEN, 0.], ['haut']
    teile = (4, 3, 2)[st]
    for a, b in zip([0.] + FUGEN, FUGEN + [590.]):
        for k in range(1, teile + 1):
            Z.append(a + (b - a) * k / teile)
            art.append('haut')
        if b < 590.:
            Z.append(b + (4.4 if st < 2 else 5.))
            art.append('fuge')
    # Schichten nach der Fuge beginnen erst über ihr
    schicht = [(ring(z), z) for z in Z]
    # Öffnung der Technik unter der Krone: dunkles Feld zum Fluss
    west = lambda i, z: math.cos(U[i][1] + dreh(z) - math.radians(165.)) > .80
    ziel = FUGEN[-1] + 4.4
    mantel(N, schicht, lambda k, i: 'fuge' if art[k] == 'fuge' or (Z[k] > ziel - 1. and Z[k + 1] < 582. and west(i, 570.) and west((i + 1) % n, 570.)) else 'haut')
    if st < 2:  # vorstehende Reifen an den Fugen
        for z in FUGEN:
            for za in (z - .9, z + 1.7, z + 4.3):
                a, b = ring(za), ring(za, -.7)
                mantel(N, [(a, za), (b, za), (b, za + .7), (a, za + .7)], 'reif')
    # Krone: Brüstung steigt von der Kerbe aus im Uhrzeigersinn um 40 m, innen offen
    w0 = U[0][1]
    lauf = [((u[1] - w0) % (2 * math.pi)) / (2 * math.pi) for u in U]
    top = [632. - 41. * t for t in lauf]
    mitte = [590. + (t - 590.) * .55 for t in top]
    A = [ring(590.)[i] for i in range(n)]
    B = [ring(t)[i] for i, t in enumerate(mitte)]
    C = [ring(t)[i] for i, t in enumerate(top)]
    mantel(N, [(A, 590.), (B, mitte), (C, top)], lambda k, i: ('haut', 'krone')[k])
    I = [(x * .96, y * .96) for x, y in C]
    J = [(x * .96, y * .96) for x, y in A]
    mantel(N, [(C, top), (I, top)], 'reif')
    mantel(N, [(I, top), (J, 588.)], 'reif')
    deckel(N, J, 588.5)
    return N


def wolken(lib, aus):
    M = MalA('shanghai-tower', lib, aus, name='Shanghai Tower', gross=12., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 30.
    M.foto('haut', 'asien_wolken', 18., hell=.45, farbe=(.80, 1.0, 1.22), rau=.8, dichte=1., **GLAS)
    M.foto('krone', 'asien_wolken', 9., hell=.50, farbe=(.88, 1.0, 1.14), rau=.9, dichte=1., **GLAS)
    M.farbton('fuge', (.040, .048, .056), rau=.4, schmutz=.1, var=.08, streifen=0., kante=0., dichte=.6)
    M.farbton('reif', (.24, .26, .28), rau=.45, **METALL)
    M.farbton('dach', (.16, .165, .17), rau=.9, schmutz=.3, var=.08, streifen=0., kante=0., dichte=.2)
    for st in (0, 1, 2):
        M.stufe(st, _wolken(M, st), kaefig=(.5, 2., 5.)[st])
    k = (WOLKEN[0] + MITTE[1] / 110900, WOLKEN[1] + MITTE[0] / (111320 * math.cos(math.radians(WOLKEN[0]))))
    w = welt(*k, 0.)
    M.fertig(*k, wikidata='Q475166', name_lokal='上海中心大厦', sicht=14000, ao=.6, grund=[w(math.cos(i * math.pi / 6) * 48, math.sin(i * math.pi / 6) * 48) for i in range(12)])


# ---------------------------------------------------------------- Turm mit der Öffnung
OFFEN = (31.236577, 121.50304)


def _offen(M, st):
    """Quadrat, dessen Nordwest- und Südostecke mit der Höhe weggeschnitten werden, bis oben nur eine Scheibe über der Diagonale bleibt; darin die Öffnung"""
    N = M.netz('offen%d' % st)
    e = 30.6
    H = 492.
    d = lambda z: 43.3 - 35.6 * (max(0., z) / H) ** 1.45
    # Achsen: s entlang der Diagonale (Ecke Südwest bis Nordost), t quer dazu nach Nordwest
    D = e * math.sqrt(2)
    c, s_ = math.cos(math.radians(49.7)), math.sin(math.radians(49.7))
    P = lambda s, t, z: (s * c - t * s_, s * s_ + t * c, z)
    halb = lambda z: D - min(d(z), D)          # halbe Breite der Schnittfläche
    Z = [UNTEN, 0.] + [H * k / m for m in [(16, 9, 5)[st]] for k in range(1, m)] + [441., 468.5, 484.4, H]
    Z = sorted(set(z for z in Z if z in (441., 468.5, 484.4, H) or min(abs(z - q) for q in (441., 468.5, 484.4, H)) > 8.))
    o0, o1 = (19., 441.), (28., 468.5)
    auf = lambda z: o0[0] + (o1[0] - o0[0]) * (z - o0[1]) / (o1[1] - o0[1])
    B = N.mal.mats['haut']['breite']
    def f(q, mat, u):
        b = N.mal.mats[mat]['breite']
        N.flaeche(q, mat, uv=[(x / b, p[2] / b) for x, p in zip(u, q)])
    for za, zb in zip(Z, Z[1:]):
        a, b, da, db = halb(za), halb(zb), min(d(za), D), min(d(zb), D)
        offen = za >= 440.9 and zb <= 468.6
        for v in (1, -1):  # Schnittflächen
            if b > .01:
                R = lambda s, t, z: P(s * v, t * v, z)
                # von außen (t nach vorn) liegt +s links
                if offen:
                    for x0, x1, y0, y1 in ((a, auf(za), b, auf(zb)), (-auf(za), -a, -auf(zb), -b)):
                        f([R(x0, da, za), R(x1, da, za), R(y1, db, zb), R(y0, db, zb)], 'haut', (-x0, -x1, -y1, -y0))
                else:
                    q = [R(a, da, za), R(-a, da, za), R(-b, db, zb), R(b, db, zb)]
                    u = [-a, a, b, -b]
                    if a < .01:
                        q, u = [q[0], q[2], q[3]], [0., b, -b]
                    f(q, 'haut', u)
            # senkrechte Seiten: von der Schnittkante bis zur Ecke auf der Diagonale (Nordost v = 1, Südwest v = -1), beide Seiten der Ecke
            for t in (1, -1):
                q = [P(v * D, 0., za), P(v * a, t * da, za), P(v * b, t * db, zb), P(v * D, 0., zb)]
                L = [0., math.dist(q[0], q[1]), math.dist(q[3], q[2]), 0.]
                if v * t < 0:
                    q, L = q[::-1], [-l for l in L[::-1]]
                f(q, 'seite', L)
        if offen:  # Laibung
            for v in (1, -1):
                q = [P(v * auf(za), -da, za), P(v * auf(za), da, za), P(v * auf(zb), db, zb), P(v * auf(zb), -db, zb)]
                N.flaeche(q if v < 0 else q[::-1], 'laibung')
    # Boden der Öffnung, Unterseite des Riegels, Dach
    t0, t1 = d(441.), d(468.5)
    N.flaeche([P(-19., -t0, 441.), P(19., -t0, 441.), P(19., t0, 441.), P(-19., t0, 441.)], 'dach')
    N.flaeche([P(-28., t1, 468.5), P(28., t1, 468.5), P(28., -t1, 468.5), P(-28., -t1, 468.5)], 'laibung')
    a, t = halb(H), d(H)
    N.flaeche([P(D, 0., H), P(a, t, H), P(-a, t, H), P(-D, 0., H), P(-a, -t, H), P(a, -t, H)], 'dach')
    if st < 2:
        for v in (1, -1):
            nx, ny = -s_ * v, c * v
            for z, u, h, vor in ((468.9, 27., 2.6, .1), (438.2, 18., 1., .5), (474.6, 33., 1.2, .1)):  # Aussichtsbänder über und unter der Öffnung
                x, y, _ = P(0., d(z) * v, 0.)
                quaderz(N, (x, y, nx, ny), -u, u, -1., vor + .25, z, z + h, 'laibung' if h > 2 else 'reif', 'h')
    # flacher Vorbau am Fuß
    for x0, y0, x1, y1, h in ((-36., -37., 36., -33., 14.), (33., -37., 38., 30., 14.)):
        N.quader(x0, y0, UNTEN, x1, y1, h, 'stein')
    return N


def offen(lib, aus):
    M = MalA('shanghai-world-financial-center', lib, aus, name='Shanghai World Financial Center', gross=12., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 30.
    M.foto('haut', 'asien_wolken', 16.8, hell=.31, farbe=(.72, 1.0, 1.36), rau=.8, dichte=.9, **GLAS)
    M.foto('seite', 'asien_wolken', 16.8, hell=.27, farbe=(.70, 1.0, 1.40), rau=.8, dichte=.9, **GLAS)
    M.farbton('laibung', (.040, .050, .065), rau=.35, schmutz=.1, var=.08, streifen=0., kante=0., dichte=.6)
    M.farbton('reif', (.30, .33, .37), rau=.45, **METALL)
    M.farbton('dach', (.18, .185, .19), rau=.9, schmutz=.3, var=.08, streifen=0., kante=0., dichte=.2)
    M.foto('stein', 'Granite002B', 3., hell=.30, farbe=(1.04, 1., .95), schmutz=.25, var=.05, streifen=.1, kante=0., dichte=.3)
    for st in (0, 1, 2):
        M.stufe(st, _offen(M, st), kaefig=(.5, 1.2, 3.)[st])
    w = welt(*OFFEN, 0.)
    M.fertig(*OFFEN, wikidata='Q192201', name_lokal='上海环球金融中心', sicht=12000, ao=.55, grund=[w(*p) for p in ((-38, -39), (40, -39), (40, 35), (-38, 35))])


# ---------------------------------------------------------------- gestufter Turm
STUFEN = [(0., 31.), (76., 30.2), (134., 29.4), (184., 28.6), (226., 27.8), (260., 26.8), (287., 25.6), (308., 24.), (324., 21.8), (336.5, 19.), (346.5, 15.8), (355., 12.6), (362., 9.8), (368.5, 7.4), (374.5, 5.2)]
JINMAO = (31.2372 + 5.75 / 110900, 121.5013 + 9.2 / (111320 * math.cos(math.radians(31.2372))))


def _jinmao(M, st):
    N = M.netz('jinmao%d' % st)

    def umriss(h):
        """Quadrat mit abgetreppten Ecken und vortretendem Mittelfeld je Seite. h: Abstand des Mittelfelds"""
        m, e, k = h * .29, h * .875, h * .60
        v = [(-e, -k), (-k * 1.2, -k * 1.2), (-k, -e), (-m, -e), (-m, -h), (m, -h), (m, -e), (k, -e)] if st < 2 else [(-e, -e * .8), (-e * .8, -e), (-m, -e), (-m, -h), (m, -h), (m, -e), (e * .8, -e)]
        r = []
        for i in range(4):
            c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]
            r += [(x * c - y * s, x * s + y * c) for x, y in v]
        return r
    nm = 8 if st < 2 else 7
    feld = lambda k, i: 'rippe' if i % nm in (3, 5) else 'haut'
    for (z, h), (z1, h1) in zip(STUFEN, STUFEN[1:] + [(379., 0.)]):
        za = UNTEN if z == 0. else z
        aus = .55 if z1 - z > 14 else .35
        L = z1 - z
        A, B = umriss(h - aus), umriss(h + aus * .4)
        kr = min(3.2, L * .2)
        mantel(N, [(A, za), (B, z1 - kr)], feld)
        # auskragender Kranz: helle Metallkante, schräg nach außen
        C, E = umriss(h + aus * 1.6), umriss(h - 1.4)
        mantel(N, [(B, z1 - kr), (C, z1), (E, z1 + .6)], 'metall')
        deckel(N, E, z1 + .6)
        if st < 2:
            for i in range(4):  # Doppelrippen am Mittelfeld, laufen bis über den Kranz
                c, s = ((0, -1), (1, 0), (0, 1), (-1, 0))[i]
                F = (c * h, s * h, c, s)
                for v in ((-1, 1) if st else (-1, -.36, .36, 1)):
                    u = v * (h * .29 - .5)
                    quaderz(N, F, u - .45, u + .45, -.8, .95, za, z1 + (1.6 if L < 30 else .9), 'metall', 'hu')
    # Krone: aufgefächerte Blätter und Nadel
    for i in range(8 if st < 2 else 4):
        a = math.radians(45 * i if st < 2 else 90 * i)
        F = (0., 0., math.cos(a), math.sin(a))
        for z0, z1, v0, v1, w in ((374., 388., 2.4, 5.6, .7), (380., 396., 1.2, 3.4, .5)) if st < 2 else ((374., 390., 1.6, 5., 1.2),):
            x, y = math.cos(a), math.sin(a)
            P = lambda v, u, z: (x * v - y * u, y * v + x * u, z)
            q = [(v0 - 1.2, z0), (v0 + .8, z0), (v1, z1), (v1 - .5, z1)]
            N.flaeche([P(v, -w, z) for v, z in q[::-1]], 'metall')
            N.flaeche([P(v, w, z) for v, z in q], 'metall')
            for (va, z2), (vb, z3) in kanten(q):
                N.flaeche([P(va, w, z2), P(vb, w, z3), P(vb, -w, z3), P(va, -w, z2)][::-1], 'metall')
    N.dreh([(3.6, 374.), (2.4, 384.), (1.7, 398.), (1.9, 398.4), (1.9, 399.4), (.9, 400.), (.45, 412.), (0., 420.5)], 'metall', n=(12, 8, 5)[st], zu=False)
    # Eingangsbau
    for x0, y0, x1, y1 in ((-42.3, -9.2, -30., 9.), (30., -9.1, 46.7, 9.1), (-8.6, 30., 9.4, 47.), (-8.6, -47.4, 9.6, -30.)):
        N.quader(x0, y0, UNTEN, x1, y1, 17., 'haut')
        N.quader(x0 - .8, y0 - .8, 17., x1 + .8, y1 + .8, 18.2, 'metall')
    return N


def jinmao(lib, aus):
    M = MalA('jin-mao-tower', lib, aus, name='Jin Mao Tower', gross=12., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 30.
    M.foto('haut', 'asien_jinmao', 12., hell=.35, farbe=(.92, 1.0, 1.11), rau=.8, dichte=1., **GLAS)
    M.foto('rippe', 'asien_jinmao', 6., hell=.45, farbe=(.95, 1.0, 1.07), rau=.9, dichte=.8, **GLAS)
    M.farbton('metall', (.50, .51, .53), rau=.4, **METALL)
    M.farbton('dach', (.18, .185, .19), rau=.9, schmutz=.3, var=.08, streifen=0., kante=0., dichte=.2)
    for st in (0, 1, 2):
        M.stufe(st, _jinmao(M, st), kaefig=(.4, 1., 2.5)[st])
    w = welt(*JINMAO, 0.)
    M.fertig(*JINMAO, wikidata='Q83155', name_lokal='金茂大厦', sicht=12000, ao=.55, grund=[w(*p) for p in ((-44, -49), (48, -49), (48, 49), (-44, 49))])


ALLE = {'perle': perle, 'wolken': wolken, 'offen': offen, 'jinmao': jinmao}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
