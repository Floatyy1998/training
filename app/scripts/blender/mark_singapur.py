# Wahrzeichen Singapur: Marina Bay Sands (drei Türme aus je zwei Scheiben, die östliche schwingt nach unten aus, darüber der 340 m lange Dachpark). Umrisse aus der Karte (OSM), Höhen 193 m und 207 m,
# Fassaden nach Fotos: Glas zur Bucht (Westen), weiße Balkone nach Osten, helle Stirnseiten. Achsen: x nach Osten, y nach Norden
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_streifen import STREIFEN, grund_eben  # noqa: E402
from mark_teile_asien import UNTEN, MalA, arbeite, welt  # noqa: E402
from mark_pudong import GLAS, METALL, _rohr  # noqa: E402

MBS = (1.283697, 103.860723, 0.)
TURMOBEN = 190.
# Turm: (Mitte der Westkante über dem Boden, Richtung nach Norden, halbe Länge, Abstände quer zur Westkante nach Osten: West unten, West oben, Ost oben, Ost unten)
TUERME = (((-60.0, -113.6), (.571, .821), 29.2, (-4., 1.6, 26.5, 41.7), -.6), ((-3.5, -12.), (.426, .905), 30.4, (-13., -10., 15., 27.3), 0.), ((27.3, 86.), (.272, .962), 27.4, (-9.5, -6.5, 18.5, 20.5), 0.))
WEST = [(-100.1, -132.2), (-83.8, -111.9), (-60.3, -79.), (-43.6, -53.4), (-25.2, -19.), (-11.2, 12.), (2.6, 47.5), (13.7, 82.6), (21.3, 111.5), (28.9, 133.4), (32.8, 148.6), (35.7, 154.7), (39.8, 159.6)]
OST = [(-70.3, -156.3), (-35.4, -112.3), (-20.4, -87.4), (1.6, -51.6), (16.9, -20.3), (30.8, 11.4), (40.5, 39.6), (47.1, 62.6), (52.7, 84.2), (56.4, 107.5), (59.4, 128.4), (57.8, 140.8), (56.6, 149.5), (54.9, 154.9), (52.4, 158.6)]
SUED, NORDEN = [(-94.4, -143.5), (-85., -151.9)], (46., 162.)


def _teile(linie, n):
    """n + 1 Punkte gleichen Abstands auf einer Linie"""
    s = [0.]
    for a, b in zip(linie, linie[1:]):
        s.append(s[-1] + math.dist(a, b))
    r, k = [], 0
    for i in range(n + 1):
        t = s[-1] * i / n
        while k < len(linie) - 2 and s[k + 1] < t:
            k += 1
        f = (t - s[k]) / (s[k + 1] - s[k])
        r.append(tuple(p + (q - p) * f for p, q in zip(linie[k], linie[k + 1])))
    return r


def _turm(N, st, mitte, d, L, quer, st_nr):
    H, dick = TURMOBEN, 10.4
    e = (d[1], -d[0])  # quer nach Osten
    P = lambda t, q, z: (mitte[0] + d[0] * t + e[0] * q, mitte[1] + d[1] * t + e[1] * q, z)
    wu, wo, oo, ou = quer
    w = lambda z: wo + (wu - wo) * (1 - z / H) ** 1.6
    o = lambda z: oo + (ou - oo) * (1 - z / H) ** 2.0
    n = (14, 7, 3)[st]
    Z = [UNTEN] + [H * (i / n) for i in range(1, n + 1)]
    z_ = lambda z: max(z, 0.)
    W, O = lambda z: w(z_(z)), lambda z: o(z_(z))
    lauf = [0.]
    for a, b in zip(Z, Z[1:]):
        lauf.append(lauf[-1] + math.hypot(b - a, O(b) - O(a)))
    bg, bb = (N.mal.mats[m]['breite'] for m in ('glaswand', 'balkone'))
    kg, kb = round(2 * L / bg * 2) / 2, round(2 * L / bb * 3) / 3
    for i, (a, b) in enumerate(zip(Z, Z[1:])):
        v = lambda z, br: (z - H) / br
        N.flaeche([P(L, W(a), a), P(-L, W(a), a), P(-L, W(b), b), P(L, W(b), b)], 'glaswand', uv=[(0, v(a, 13.6)), (kg, v(a, 13.6)), (kg, v(b, 13.6)), (0, v(b, 13.6))])
        N.flaeche([P(-L, O(a), a), P(L, O(a), a), P(L, O(b), b), P(-L, O(b), b)], 'balkone', uv=[(0, v(a, 13.6)), (kb, v(a, 13.6)), (kb, v(b, 13.6)), (0, v(b, 13.6))])
        for s in (-1, 1):  # Stirnseiten der beiden Scheiben, dazwischen der verglaste Spalt
            t, t1 = s * L, s * (L - 2.6)
            for q0, q1 in ((W, lambda z: W(z) + dick), (lambda z: O(z) - dick, O)):
                p = [P(t, q0(a), a), P(t, q1(a), a), P(t, q1(b), b), P(t, q0(b), b)]
                N.flaeche(p if s < 0 else p[::-1], 'stirn')
            i0, i1 = (lambda z: W(z) + dick), (lambda z: O(z) - dick)
            p = [P(t1, i0(a), a), P(t1, i1(a), a), P(t1, i1(b), b), P(t1, i0(b), b)]
            N.flaeche(p if s < 0 else p[::-1], 'spalt')
            if st < 2:
                for f, kl in ((i0, -1), (i1, 1)):
                    p = [P(t, f(a), a), P(t1, f(a), a), P(t1, f(b), b), P(t, f(b), b)]
                    N.flaeche(p if (s < 0) == (kl < 0) else p[::-1], 'stirn')
    N.flaeche([P(-L, W(H), H), P(-L, O(H), H), P(L, O(H), H), P(L, W(H), H)], 'dach')
    for s in (-1, 1):  # Unterseite des Dachs über dem Spalt
        p = [P(s * L, W(H) + dick, H - .02), P(s * L, O(H) - dick, H - .02), P(s * (L - 2.6), O(H) - dick, H - .02), P(s * (L - 2.6), W(H) + dick, H - .02)]
        N.flaeche(p if s > 0 else p[::-1], 'stirn')
    if st < 2:  # zurückgesetztes Dachgeschoss und die V-Stützen
        l, q0, q1 = L - 4., W(H) + 2.5, O(H) - 2.5
        r = [P(-l, q0, 0), P(-l, q1, 0), P(l, q1, 0), P(l, q0, 0)]
        for a, b in zip(r, r[1:] + r[:1]):
            N.flaeche([(*a[:2], H), (*b[:2], H), (*b[:2], H + 3.6), (*a[:2], H + 3.6)], 'spalt')
        N.flaeche([(*a[:2], H + 3.6) for a in r], 'dach')
        for s in (-1, 1):
            for q in (W(H) + 4., O(H) - 4.):
                for k in (-1, 1):
                    _rohr(N, P(s * (L - 1.), q, H), P(s * (L - 1.) + s * 1.5, q + k * 3.4, H + 7.6), .55, (8, 4)[st], 'metall')


def _dachpark(N, st):
    n, m = (40, 20, 9)[st], (10, 6, 4)[st]
    ws = _teile([(-90., -148.6)] + SUED[:1] + WEST + [NORDEN], n)
    os_ = _teile([(-90., -148.6)] + SUED[1:] + OST + [NORDEN], n)
    zr, b = 200.6, N.mal.mats['rumpf']['breite']
    ringe, lauf = [], 0.
    mitten = [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) for p, q in zip(ws, os_)]
    laeufe = [0.]
    for p, q in zip(mitten, mitten[1:]):
        laeufe.append(laeufe[-1] + math.dist(p, q))
    for i, (p, q) in enumerate(zip(ws, os_)):
        br = math.dist(p, q)
        tief = 6.4 * min(1., br / 34.) ** .8
        r = []
        for k in range(m + 1):  # Rumpf wie ein Bootsrumpf, von West nach Ost
            f = -math.cos(math.pi * k / m)
            r.append((p[0] + (q[0] - p[0]) * (f + 1) / 2, p[1] + (q[1] - p[1]) * (f + 1) / 2, zr - tief * math.sqrt(max(0., 1 - abs(f) ** 2.4))))
        ringe.append(r)
    for i, (A, B) in enumerate(zip(ringe, ringe[1:])):
        va, vb, u = [0.], [0.], (laeufe[i] / b, laeufe[i + 1] / b)
        for R, v in ((A, va), (B, vb)):
            for p, q in zip(R, R[1:]):
                v.append(v[-1] + math.dist(p, q) / b)
        for k in range(m):
            q = [A[k + 1], A[k], B[k], B[k + 1]]
            uv = [(u[0], va[k + 1]), (u[0], va[k]), (u[1], vb[k]), (u[1], vb[k + 1])]
            if i == 0:
                q, uv = q[1:], uv[1:]
            elif i == n - 1:
                q, uv = q[:3], uv[:3]
            N.flaeche(q, 'rumpf', uv=uv)
        # senkrechter Rand mit Glasbrüstung, Deck
        for p, q in ((B[0], A[0]), (A[-1], B[-1])):
            if math.dist(p, q) > .05:
                N.flaeche([p, q, (*q[:2], zr + 1.3), (*p[:2], zr + 1.3)], 'rand')
                if st < 2:
                    N.flaeche([(*p[:2], zr + 1.3), (*q[:2], zr + 1.3), (*q[:2], zr), (*p[:2], zr)], 'rand')
        d = [A[0], A[-1], B[-1], B[0]]
        d = [(*p[:2], zr + .4) for p in d]
        N.flaeche(d if 0 < i < n - 1 else d[1:] if i == 0 else d[:3], 'deck')
    # Aufbauten: zwei helle Kästen, niedrige Pavillons, das lange Becken am Westrand, Palmen
    def ort(f, g):  # f: Anteil der Länge von Süden, g: quer -1 West bis 1 Ost
        x = f * n
        i = min(int(x), n - 1)
        t = x - i
        p, q = (tuple(u + (v - u) * t for u, v in zip(R[i], R[i + 1])) for R in (ws, os_))
        return tuple(u + (v - u) * (g + 1) / 2 for u, v in zip(p, q))

    def kasten(f0, f1, g0, g1, z0, z1, mat, oben='dach'):
        r = [ort(f0, g0), ort(f0, g1), ort(f1, g1), ort(f1, g0)]
        for a, c in zip(r, r[1:] + r[:1]):
            N.flaeche([(*a, z0), (*c, z0), (*c, z1), (*a, z1)], mat)
        N.flaeche([(*p, z1) for p in r], oben)
    z = zr + .4
    kasten(.115, .160, -.30, .45, z, z + 8.6, 'kasten', 'kasten')
    kasten(.735, .780, -.30, .45, z, z + 7.6, 'kasten', 'kasten')
    kasten(.045, .20, -.62, .70, z, z + 3.6, 'pavillon')
    kasten(.70, .87, -.55, .62, z, z + 3.4, 'pavillon')
    kasten(.42, .50, .10, .60, z, z + 3.2, 'pavillon')
    if st < 2:
        kasten(.30, .66, -.93, -.62, z, z + .25, 'rand', 'wasser')
        zufall = lambda k: math.sin(k * 127.1 + 3.7) * 43758.5453 % 1
        for k in range((70, 28)[st]):
            f, g = .215 + .48 * zufall(k), -.45 + 1.25 * zufall(k + 200)
            if k % 5 == 0:
                f = .885 + .06 * zufall(k + 50)
            x, y = ort(f, g)
            h = 3.6 + 3.2 * zufall(k + 400)
            if st == 0:
                _rohr(N, (x, y, z), (x, y, z + h), .16, 4, 'stamm')
            r = 1.5 + 1.1 * zufall(k + 600)
            N.dreh([(0., z + h - r * .75), (r, z + h - r * .1), (r * .62, z + h + r * .5), (0., z + h + r * .8)], 'laub', n=(6, 5)[st], mitte=(x, y), zu=False)
    else:
        kasten(.22, .68, -.2, .75, z, z + 4., 'laub', 'laub')


def _mbs(M, st):
    N = M.netz('mbs%d' % st)
    for i, (m, d, L, quer, _) in enumerate(TUERME):
        _turm(N, st, m, d, L, quer, i)
    _dachpark(N, st)
    return N


def mbs(lib, aus):
    M = MalA('marina-bay-sands', lib, aus, name='Marina Bay Sands', gross=6., atlas=(2048, 1024, 512))
    M.foto('glaswand', 'asien_mbsglas', 12., hell=.19, farbe=(.60, .98, 1.42), rau=.8, dichte=1., **GLAS)
    M.foto('balkone', 'asien_mbsbalkon', 13.5, hell=.24, farbe=(1.02, 1.0, .97), rau=1., dichte=1., **GLAS)
    M.foto('stirn', 'asien_haustein', 24., einfarbig=True, hell=.47, farbe=(1.03, 1., .95), nk=.4, rau=.85, schmutz=.2, var=.05, streifen=.12, moos=0, kante=0, dichte=.6)
    M.farbton('spalt', (.045, .070, .095), rau=.35, schmutz=.1, var=.08, streifen=0., kante=0., dichte=.4)
    M.foto('rumpf', 'asien_haustein', 14., einfarbig=True, hell=.36, farbe=(1.0, 1., 1.0), nk=.4, rau=.6, schmutz=.2, var=.05, streifen=.05, moos=0, kante=0, dichte=.8)
    M.farbton('rand', (.44, .44, .43), rau=.55, **METALL)
    M.farbton('metall', (.56, .56, .55), rau=.45, **METALL)
    M.farbton('deck', (.27, .22, .17), rau=.9, schmutz=.3, var=.15, streifen=0., kante=0., dichte=.4)
    M.farbton('dach', (.26, .26, .25), rau=.9, schmutz=.3, var=.08, streifen=0., kante=0., dichte=.2)
    M.farbton('kasten', (.60, .60, .58), rau=.7, **METALL)
    M.farbton('pavillon', (.20, .19, .18), rau=.6, schmutz=.2, var=.15, streifen=0., kante=0., dichte=.5)
    M.farbton('wasser', (.05, .19, .25), rau=.15, schmutz=0, var=.05, streifen=0., kante=0., dichte=.3)
    M.farbton('laub', (.060, .115, .030), rau=.95, schmutz=.3, var=.35, streifen=0., kante=0., dichte=.6)
    M.farbton('stamm', (.12, .085, .055), rau=.95, schmutz=.2, var=.1, streifen=0., kante=0., dichte=.3)
    for st in (0, 1, 2):
        M.stufe(st, _mbs(M, st), kaefig=(.6, 1.2, 2.)[st])
    w = welt(*MBS)
    um = []
    for m, d, L, q, _ in TUERME:
        e = (d[1], -d[0])
        um.append([w(m[0] + d[0] * t + e[0] * v, m[1] + d[1] * t + e[1] * v) for t, v in ((-L, q[0]), (-L, q[3]), (L, q[3]), (L, q[0]))])
    g = [p for p in um[0][:2]] + um[1][1:2] + um[2][1:3] + um[2][3:] + um[1][3:] + um[0][3:]
    M.fertig(*MBS, wikidata='Q548679', name_lokal='Marina Bay Sands', deckt=['marina-bay-sands'], hoehe=4.2, eben=[grund_eben(g, 4.2), STREIFEN['sg_sands']], sicht=6000, front=295., grund=g, weg=um)

# ---------- Supertree Grove ----------
HAIN, GOLD = (1.2819, 103.8640, 0.), (1.282409, 103.865795, 0.)
BAEUME = [(-7.4, 4.6, 50., 4.6), (-30., -35., 42., 3.9), (18., 47., 42., 3.9), (36., 11., 37., 3.2), (-45.5, 44., 37., 3.2), (53., 32., 33., 2.9), (-17.7, 59., 30., 2.6), (-59.5, 10.8, 30., 2.6), (46.3, -16.5, 30., 2.6), (14.4, -27., 28., 2.5), (-38., -66., 25., 2.3), (44.6, 66., 25., 2.3)]
STEG = [(-36., -31.8), (-42., -21.2), (-45.6, -13.5), (-47.7, -3.2), (-47.6, 9.4), (-44.9, 18.9), (-40.1, 29.3), (-34., 38.), (-25.4, 46.7), (-17., 52.2), (-8., 55.2), (2., 55.6), (9.5, 53.)]


def _baum(N, st, x, y, h, r, nr, kanzel=False):
    """Stahlbaum: bewachsener Stamm, heller Trichter aus Beton, darum purpurne Rippen, die sich zweimal gabeln und oben zur Krone ausladen"""
    zufall = lambda k: math.sin(k * 91.7 + nr * 13.3) * 43758.5453 % 1
    n = (14, 8, 6)[st]
    N.dreh([(r * 1.12, UNTEN), (r, h * .10), (r * .86, h * .35), (r * .80, h * .57), (r * .62, h * .60)], 'gruen', n=n, mitte=(x, y), zu=False)
    N.dreh([(r * .66, h * .56), (r * .70, h * .66), (r * 1.15, h * .75), (r * 1.8, h * .83), (r * 1.95, h * .86)], 'trichter', n=n, mitte=(x, y), zu=False)
    N.dreh([(r * 1.95, h * .86), (0., h * .865)], 'dachgruen', n=n, mitte=(x, y), zu=False)
    if kanzel:  # der höchste Baum trägt ein verglastes Restaurant und eine Plattform
        N.dreh([(r * 1.0, h * .70), (r * 2.0, h * .76), (r * 2.2, h * .77)], 'kanzel', n=n * 2, mitte=(x, y), zu=False)
        N.dreh([(r * 2.2, h * .77), (r * 2.3, h * .845)], 'glas', n=n * 2, mitte=(x, y), zu=False)
        N.dreh([(r * 2.3, h * .845), (r * 2.45, h * .85), (r * 2.45, h * .872), (0., h * .875)], 'kanzel', n=n * 2, mitte=(x, y), zu=False)
    R = lambda t: r * (.86 + .02 * t) + (h * .425 - r * .86) * max(0., t) ** 1.75  # t: 0 am Stamm bis 1 am Kronenrand
    Z = lambda t: h * (.52 + .48 * (1 - (1 - max(0., t)) ** 1.45))
    P = lambda w, t, dz=0.: (x + math.cos(w) * R(t), y + math.sin(w) * R(t), Z(t) + dz)
    m = (22, 14, 9)[st]
    dicke = (.17, .22, .30)[st] * (h / 40.) ** .5

    def stab(a, b, d, mat='rippe'):
        if st == 0:
            return _rohr(N, a, b, d, 3, mat)
        q = (b[0] - a[0], b[1] - a[1])
        l = math.hypot(*q) or 1.
        qx, qy = -q[1] / l * d * 1.3, q[0] / l * d * 1.3
        p = [(a[0] + qx, a[1] + qy, a[2]), (a[0] - qx, a[1] - qy, a[2]), (b[0] - qx, b[1] - qy, b[2]), (b[0] + qx, b[1] + qy, b[2])]
        N.flaeche(p, mat), N.flaeche(p[::-1], mat)
    T1, T2 = .55, .78
    for i in range(m):
        w, dw = 2 * math.pi * (i + .5 * (nr % 2)) / m, 2 * math.pi / m
        zug = [0., .28, T1] if st < 2 else [.12, T1]
        for a, b in zip(zug, zug[1:]):
            stab(P(w, a), P(w, b), dicke * 1.15, 'rippe' if i % 3 else 'rippegruen')
        for s in (-1, 1):
            w1 = w + s * dw * .25
            t2 = T2 + .05 * (zufall(i * 7 + s) - .5)
            stab(P(w, T1), P(w1, t2), dicke * .9)
            if st == 2:
                stab(P(w1, t2), P(w1, 1.), dicke * .8)
                continue
            for q in (-1, 1):
                w2, t3 = w1 + q * dw * .125, .94 + .06 * zufall(i * 11 + s * 3 + q)
                if st == 1:
                    stab(P(w1, t2), P(w2, t3), dicke * .7)
                    continue
                tm = (t2 + t3) / 2 + .02 * q
                stab(P(w1, t2), P(w2 + q * dw * .05, tm), dicke * .75)
                stab(P(w2 + q * dw * .05, tm), P(w2 - q * dw * .03, t3), dicke * .65)
    if st == 0:  # Drahtringe
        for t in (.40, .70, .90):
            for i in range(m):
                a, b = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m
                stab(P(a, t), P(b, t), dicke * .35)
    N.dreh([(r * 1.35, UNTEN), (r * 1.35, .45), (0., .5)], 'beet', n=n, mitte=(x, y), zu=False)


def _steg(N, st, linie, z=22.):
    """Hängesteg in 22 m Höhe: schmales Deck, gelbes Geländer, Ringe um die beiden 42 m hohen Bäume, Tragseile zu ihren Kronen"""
    def band(pfad, br, zu):
        for (a, b) in zip(pfad, pfad[1:] + (pfad[:1] if zu else [])):
            l = math.dist(a, b)
            nx, ny = (b[1] - a[1]) / l * br, -(b[0] - a[0]) / l * br
            q = [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]
            N.flaeche([(*p, z) for p in q], 'deck'), N.flaeche([(*p, z - .25) for p in q[::-1]], 'gelb')
            for p, r in ((q[0], q[1]), (q[2], q[3])):
                N.flaeche([(*p, z - .25), (*r, z - .25), (*r, z + .05), (*p, z + .05)], 'gelb')
                for h0, h1 in ((.55, .62), (1.05, 1.16)) if st == 0 else ((.5, 1.15),) if st == 1 else ():
                    k = [(*p, z + h0), (*r, z + h0), (*r, z + h1), (*p, z + h1)]
                    N.flaeche(k, 'gelb'), N.flaeche(k[::-1], 'gelb')
                if st == 0:
                    for i in range(max(1, round(l / 1.4))):
                        t = i / max(1, round(l / 1.4))
                        u = (p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t)
                        _rohr(N, (*u, z), (*u, z + 1.1), .035, 3, 'gelb')
    band(linie, 1.0, False)
    for x, y, h, r in BAEUME[1:3]:
        n = (18, 12, 8)[st]
        band([(x + math.cos(-2 * math.pi * i / n) * (r + 1.2), y + math.sin(-2 * math.pi * i / n) * (r + 1.2)) for i in range(n)], .9, True)
    if st == 0:
        for k, (px, py) in enumerate(linie[1:-1]):
            x, y, h, r = min(BAEUME[1:3], key=lambda b: math.dist(b[:2], (px, py)))
            _rohr(N, (px, py, z), (x, y, h * .78), .05, 3, 'gelb')


def _hainfarben(M):
    M.foto('gruen', 'Foliage003', 3.2, einfarbig=True, hell=.085, farbe=(.98, 1.12, .52), schmutz=.4, var=.45, streifen=0, moos=0, kante=0, dichte=.8, rau=1.)
    M.farbton('trichter', (.46, .40, .41), rau=.8, schmutz=.25, var=.08, streifen=.15, kante=0, dichte=.8)
    M.farbton('dachgruen', (.12, .22, .07), rau=.95, schmutz=.2, var=.2, streifen=0, kante=0, dichte=.3)
    M.farbton('kanzel', (.30, .29, .29), rau=.6, schmutz=.2, var=.08, streifen=.05, kante=0, dichte=.6)
    M.farbton('glas', (.035, .045, .05), rau=.25, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.4)
    M.farbton('rippe', (.185, .040, .105), rau=.55, schmutz=.1, var=.08, streifen=0, kante=0, dichte=.35)
    M.farbton('rippegruen', (.16, .30, .06), rau=.55, schmutz=.1, var=.08, streifen=0, kante=0, dichte=.35)
    M.farbton('beet', (.14, .15, .07), rau=1., schmutz=.4, var=.3, streifen=0, kante=0, dichte=.5)
    M.farbton('gelb', (.62, .30, .035), rau=.55, schmutz=.15, var=.06, streifen=0, kante=0, dichte=.4)
    M.farbton('deck', (.17, .165, .16), rau=.9, schmutz=.2, var=.08, streifen=0, kante=0, dichte=.3)


def _hain(M, st):
    N = M.netz('hain%d' % st)
    for i, (x, y, h, r) in enumerate(BAEUME):
        _baum(N, st, x, y, h, r, i, kanzel=i == 0)
    _steg(N, st, STEG)
    return N


def _goldhain(M, st):
    N = M.netz('goldhain%d' % st)
    for i, (x, y, h, r) in enumerate(((-15.8, 12.6, 27., 2.4), (.2, -18.9, 34., 3.0), (15., 7.1, 27., 2.4))):
        _baum(N, st, x, y, h, r, i + 20)
    return N


def _hainaus(lib, aus, id_, name, bau, ort, baeume, **kw):
    M = MalA(id_, lib, aus, name=name, gross=4., atlas=(2048, 1024, 512))
    _hainfarben(M)
    for st in (0, 1, 2):
        M.stufe(st, bau(M, st), kaefig=(.15, .4, 1.)[st])
    w = welt(*ort)
    kreis = lambda x, y, r: [w(x + math.cos(math.pi * k / 4) * r, y + math.sin(math.pi * k / 4) * r) for k in range(8)]
    M.fertig(*ort, name_lokal='Supertree Grove', hoehe=4.2, eben=grund_eben(kreis(0., 0., 62.), 4.2), grund=kreis(*baeume[0][:2], 7.), weg=[kreis(x, y, r * 1.5) for x, y, _, r in baeume], **kw)


def hain(lib, aus):
    _hainaus(lib, aus, 'gardens-by-the-bay', 'Supertree Grove', _hain, HAIN, BAEUME, wikidata='Q630135', sicht=3000)


def goldhain(lib, aus):
    _hainaus(lib, aus, 'supertrees-golden-garden', 'Supertrees im Golden Garden', _goldhain, GOLD, [(-15.8, 12.6, 27., 2.4), (.2, -18.9, 34., 3.0), (15., 7.1, 27., 2.4)], sicht=2500)


if __name__ == '__main__':
    arbeite(globals(), argumente())
