# Wahrzeichen Luxor: luxor (Pylon des Luxor-Tempels), chons (Tor des Ptolemaios und Chons-Tempel, die Strecke führt hindurch), saal (Säulensaal von Karnak mit zweitem und drittem Pylon), pylon1 (erster Pylon von Karnak).
# Säulen, Kolosse, Obelisken und Sphingen sind Bautypen (typ_aegypten.py) auf festen Plätzen (S/mark/stellen.mjs). Boden z 0, y zeigt nach vorn.
# Aufruf: blender -b --factory-startup -P mark_luxor.py -- <Sammlung> <Ausgabeordner> [Namen ...]
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402
from mark_bau import welt  # noqa: E402
from typ_aegypten import STEIN, Relief, ringe  # noqa: E402

R = math.radians
KURS = 1.02  # Höhe einer Steinlage
LICHT = [1.55, 1.34, 1.02]  # heller Sandboden davor wirft warmes Licht in die Schattenseiten; ohne das färbt der blaue Himmel sie grau


def material(M, hell=.31, ton=(1.33, 1., .73)):
    # Breite = Höhe einer Steinlage: bei steine=True ist eine Kachelbreite genau eine Lage (mit 3 m standen die Pylone aus neun Riesenlagen da, in Wirklichkeit sind es rund 24)
    M.foto('block', 'sandstone_blocks_05', KURS, steine=True, hell=hell, farbe=ton, kante=.03, **{**STEIN, 'streu': False, 'streifen': .22, 'var': .13})
    M.foto('glatt', 'Rock019', 4., hell=hell * 1.03, farbe=(ton[0] * .99, 1., ton[2] * 1.02), rau=1.4, kante=.02, **STEIN)
    M.foto('bruch', 'cliff_side', 4., hell=hell * .92, farbe=(ton[0] * 1.03, 1., ton[2] * .95), rau=1.2, kante=.02, **STEIN)
    M.farbton('dunkel', (.030, .024, .018), rau=.95)
    M.foto('lehm', 'Rock019', 2.6, einfarbig=True, streu=True, hell=.20, farbe=(1.28, 1., .74), rau=1.5, var=.16, schmutz=.35, dreck=(.12, .09, .065), streifen=.3, kante=.03)


def zack(saat, n, unten, oben, sprung=3):
    """n Höhen zwischen unten und oben, in ganzen Steinlagen und mit wenigen Stufen: so bricht eine Quadermauer ab"""
    r = np.random.default_rng(saat)
    h, out = r.uniform(unten, oben), []
    for i in range(n):
        if r.random() < 1 / sprung:
            h = r.uniform(unten, oben)
        out.append(round(h / KURS) * KURS)
    return out


def mauerwerk(N, us, vs, H, mat='block', unten=-.7, nischen=(), neig=(0., 0., 0., 0.), oben='bruch', innen=None):
    """Volle Mauer als Raster: us, vs = Linien in x und y, H[i][j] = Höhe der Zelle. nischen: (Seite s|n|w|o, von, bis, unten, oben, Tiefe[, Material der Rückwand]) schneidet Fahnenmastnuten, Fenster, Türen in die Außenseite;
    ihre Kanten müssen auf Rasterlinien liegen. neig: Anzug je Meter Höhe nach (Süden, Osten, Norden, Westen)"""
    ab, nu, nv = N.marke(), len(us) - 1, len(vs) - 1
    f = N.flaeche
    h = lambda i, j: H[i][j] if 0 <= i < nu and 0 <= j < nv else unten
    innen = innen or mat
    # Deckflächen, benachbarte gleich hohe Zellen einer Reihe zusammengefasst
    for j in range(nv):
        i = 0
        while i < nu:
            k = i
            while k + 1 < nu and H[k + 1][j] == H[i][j]:
                k += 1
            if H[i][j] > unten:
                z = H[i][j]
                f([(us[i], vs[j], z), (us[k + 1], vs[j], z), (us[k + 1], vs[j + 1], z), (us[i], vs[j + 1], z)], oben)
            i = k + 1

    def steil(p, q, a, b, au, m):  # senkrechtes Stück zwischen a und b, außen ist rechts von p -> q
        if b - a > 1e-6:
            f([(p[0], p[1], a), (q[0], q[1], a), (q[0], q[1], b), (p[0], p[1], b)], m)
    for i in range(nu):
        for j in range(nv):
            z = H[i][j]
            for s, (di, dj), p, q, w0, w1 in (('s', (0, -1), (us[i], vs[j]), (us[i + 1], vs[j]), us[i], us[i + 1]), ('o', (1, 0), (us[i + 1], vs[j]), (us[i + 1], vs[j + 1]), vs[j], vs[j + 1]),
                                              ('n', (0, 1), (us[i + 1], vs[j + 1]), (us[i], vs[j + 1]), us[i], us[i + 1]), ('w', (-1, 0), (us[i], vs[j + 1]), (us[i], vs[j]), vs[j], vs[j + 1])):
                t = h(i + di, j + dj)
                if t >= z:
                    continue
                rand = not (0 <= i + di < nu and 0 <= j + dj < nv)
                ni = sorted([n for n in nischen if rand and n[0] == s and n[1] <= w0 + 1e-6 and n[2] >= w1 - 1e-6 and n[3] < z], key=lambda n: n[3])
                a = t
                for n in ni:
                    b = min(n[4], z)
                    steil(p, q, a, n[3], s, mat)
                    d, nx, ny = n[5], -di, -dj  # nach innen
                    P, Q = (p[0] + nx * d, p[1] + ny * d), (q[0] + nx * d, q[1] + ny * d)
                    z0 = max(a, n[3])
                    steil(P, Q, z0, b, s, n[6] if len(n) > 6 else mat)
                    if n[3] > a + .01:
                        f([(p[0], p[1], z0), (q[0], q[1], z0), (Q[0], Q[1], z0), (P[0], P[1], z0)], mat)
                    if n[4] < z:
                        f([(q[0], q[1], b), (p[0], p[1], b), (P[0], P[1], b), (Q[0], Q[1], b)], mat)
                    if abs((w0 if s in 'so' else w1) - (n[1] if s in 'so' else n[2])) < 1e-6:
                        f([(p[0], p[1], z0), (P[0], P[1], z0), (P[0], P[1], b), (p[0], p[1], b)], mat)
                    if abs((w1 if s in 'so' else w0) - (n[2] if s in 'so' else n[1])) < 1e-6:
                        f([(Q[0], Q[1], z0), (q[0], q[1], z0), (q[0], q[1], b), (Q[0], Q[1], b)], mat)
                    a = b
                steil(p, q, a, z, s, mat if rand else innen)
    x0, x1, y0, y1 = us[0], us[-1], vs[0], vs[-1]
    S, O, No, W = neig
    for k in range(ab, len(N.v)):
        x, y, z = N.v[k]
        u, v = (x - x0) / (x1 - x0), (y - y0) / (y1 - y0)
        N.v[k] = (x + z * (W * (1 - u) - O * u), y + z * (S * (1 - v) - No * v), z)
    return N


def linien(*g):
    """Rasterlinien: feste Kanten, dazwischen höchstens g[-1] Meter"""
    fest, weit = sorted(set(g[0])), g[1]
    out = []
    for a, b in zip(fest, fest[1:]):
        n = max(1, math.ceil((b - a) / weit - 1e-6))
        out += [a + (b - a) * i / n for i in range(n)]
    return out + [fest[-1]]


def wulst(N, a, b, r=.28, mat='glatt', n=5, st=0):
    """Rundstab an einer Mauerkante von a nach b"""
    n = (6, 4, 3)[st]
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 0, 1.) if abs(d[2]) < .8 else (0, 1., 0))
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    q = [u * math.cos(2 * math.pi * i / n) * r + w * math.sin(2 * math.pi * i / n) * r for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        N.flaeche([tuple(a + q[i]), tuple(b + q[i]), tuple(b + q[j]), tuple(a + q[j])][::-1], mat)


def kehle(N, x, y, w, d, z, h=1.7, st=0, mat='glatt', aus=.75, boden=False):
    """Hohlkehle mit Rundstab rund um einen Block: Mitte x, y, halbe Maße w, d, Unterkante z"""
    m = N.marke()
    k = h * .72
    bogen = [] if st > 1 else [(aus * (1 - math.cos(R(90 * i / (4 - st)))), h * .16 + k * math.sin(R(90 * i / (4 - st)))) for i in range(1, 5 - st)]
    l = [(w, d, z), (w + h * .10, d + h * .10, z + h * .05), (w + h * .10, d + h * .10, z + h * .13), (w, d, z + h * .16)] if st < 2 else [(w, d, z)]
    ringe(N, l + [(w + a, d + a, z + b) for a, b in bogen] + [(w + aus, d + aus, z + h * .88), (w + aus, d + aus, z + h)], mat)
    if boden:
        N.flaeche([(-w, d, z), (w, d, z), (w, -d, z), (-w, -d, z)], mat)
    N.schiebe(x, y, 0, ab=m)


def torbau(N, x, y, b, t, h, lw, lh, st, mat='block', neig=.035, bruch=None):
    """Torbau: zwei Pfosten, Sturz, Hohlkehle. lw, lh: lichte Weite und Höhe; Durchgang entlang y. bruch: (links, rechts) Höhen der Pfosten ohne Sturz"""
    m = N.marke()
    w = (b - lw) / 2
    for s in (-1, 1):
        x0, x1 = (-b / 2, -lw / 2) if s < 0 else (lw / 2, b / 2)
        hh = bruch[0 if s < 0 else 1] if bruch else lh
        grob = not (bruch and st == 0)
        us, vs = [x0, x1] if grob else linien([x0, x1], 2.2), [-t / 2, t / 2] if grob else linien([-t / 2, t / 2], 2.6)
        mauerwerk(N, us, vs, [[hh - (0 if grob else KURS * ((i + 2 * j) % 3)) for j in range(len(vs) - 1)] for i in range(len(us) - 1)], mat, neig=(neig, neig if s > 0 else 0, neig, neig if s < 0 else 0), oben='bruch' if bruch else mat)
    if not bruch:
        e = neig * lh
        z0, z1 = lh, h - 2.
        q = lambda z: (b / 2 - neig * z, t / 2 - neig * z)
        (a0, c0), (a1, c1) = q(z0), q(z1)
        f = N.flaeche
        for (p, r) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            f([(p[0] * a0, p[1] * c0, z0), (r[0] * a0, r[1] * c0, z0), (r[0] * a1, r[1] * c1, z1), (p[0] * a1, p[1] * c1, z1)], mat)
        f([(-lw / 2, c0, z0), (lw / 2, c0, z0), (lw / 2, -c0, z0), (-lw / 2, -c0, z0)], mat)  # Unterseite des Sturzes
        kehle(N, 0, 0, a1, c1, z1, 2., st)
        if st < 2:
            for sy in (-1, 1):  # geflügelte Sonnenscheibe über dem Durchgang
                for r, d in ((.95, .14),):
                    pts = [(math.cos(2 * math.pi * i / 12) * r, z0 + (z1 - z0) * .5 + math.sin(2 * math.pi * i / 12) * r) for i in range(12)]
                    yy = sy * (c0 - neig * (z1 - z0) * .5 + d)
                    f([(-u * sy, yy, z) for u, z in pts], 'glatt')
    N.schiebe(x, y, 0, ab=m)


def pylon(M, N, x0, x1, y0, y1, h, st, saat, innen_links, masten=2, fenster=2, bruch=.18, neig=(.075, .06), kehlen=True, einriss=None):
    """Pylonturm: geböschter Block mit Mastnuten, Fensterlöchern und abgebrochener Oberkante. innen_links: das Tor liegt auf der Seite x0. Front ist y1 (Norden im Modell)"""
    b = x1 - x0
    t = 1.9
    um = [x0 + b * (.24 + .52 * i / max(1, masten - 1)) if masten > 1 else (x0 + x1) / 2 for i in range(masten)]
    nis = []
    for u in um:
        nis.append(('n', u - t / 2, u + t / 2, -.7, h * .52, 1.15, 'block'))
    for i in range(fenster):
        u = um[i] + (.1 if i else -.1)
        nis.append(('n', u - .95, u + .95, h * .79, h * .79 + 1.5, 1.7, 'dunkel'))
    us = linien([x0, x1] + [k for n in nis for k in n[1:3]], (2.4, 5., 99.)[st])
    vs = linien([y0, y1], (2.2, 4.5, 99.)[st])
    nu, nv = len(us) - 1, len(vs) - 1
    r = np.random.default_rng(saat)
    kopf = zack(saat, nu, h * (1 - bruch * .45), h, 3)
    H = [[kopf[i] - (KURS * int(r.integers(0, 3)) if st == 0 and bruch and 0 < j < nv - 1 else 0) for j in range(nv)] for i in range(nu)] if st < 2 else [[h * (1 - bruch * .3)] * nv for i in range(nu)]
    k = range(nu) if innen_links else range(nu - 1, -1, -1)
    if einriss and st < 2:  # zum Tor hin ausgebrochen
        for i, e in zip(k, einriss):
            H[i] = [min(v, round(h * e / KURS) * KURS) for v in H[i]]
    a, c = neig
    mauerwerk(N, us, vs, H, 'block', nischen=nis if st < 2 else [n for n in nis if n[3] < 0], neig=(a, c if innen_links else c * .35, a, c * .35 if innen_links else c))
    if st < 2 and kehlen:  # Rundstäbe an den Außenkanten
        xe = x1 if innen_links else x0
        s = -1 if innen_links else 1
        zz = min(H[nu - 1 if innen_links else 0]) - .3
        for yy, sy in ((y1, -1), (y0, 1)):
            wulst(N, (xe, yy, 0), (xe + s * c * zz, yy + sy * a * zz, zz), .26, st=st)
    return us, H


def flaechenbild(N, x0, x1, y1, a, saat, mat, dick=.06):
    """Reliefgrund auf der Front y1 mit Anzug a"""
    return Relief(N, lambda u, z, d: (x1 - u, y1 - a * z + d, z), mat, saat, dick)


# ---------- Luxor-Tempel ----------
def luxor(lib, aus):
    LAT, LON, NORD = 25.700291, 32.639710, 40.4
    M = Mal('luxor-temple', lib, aus, name='Luxor-Tempel', gross=2.4, atlas=(2048, 1024, 256))
    material(M)

    def bau(st, fein=False):
        N = M.netz('luxor%d' % st + ('f' if fein else ''))
        # Zum Tor hin fehlt nur ein schmaler Streifen, der Turm selbst steht bis zur Innenkante; dort sitzt der letzte Rest der Hohlkehle
        U1, H1 = pylon(M, N, 3.4, 32.4, -7.6, 0., 23.6, st, 5, True, einriss=(.66,))
        U2, H2 = pylon(M, N, -32.2, -3.4, -7.6, 0., 24.6, st, 8, False, einriss=(.60,))
        torbau(N, 0, -4.2, 10.4, 6.6, 0, 5.2, 0, st, bruch=(10.4, 11.8))
        if st < 2:  # letzte Stücke der Hohlkehle an den Innenseiten
            for (a, b), h in (((U1[1], U1[2]), H1[1]), ((U2[-3], U2[-2]), H2[-2])):
                w = min(1.35, (b - a) / 2)
                kehle(N, a + w if a > 0 else b - w, -3.8, w, 1.98, min(h) - .04, 1.7, st, aus=.6, boden=True)
        # Seitenmauern des ersten Hofs, dahinter niedrige Reste
        for x0, x1 in ((27.6, 30.2), (-30.2, -27.6)):
            vs = linien([-58., -7.6], (3.4, 8., 60.)[st])
            mauerwerk(N, [x0, x1], vs, [[z for z in zack(int(abs(x0)), len(vs) - 1, 4.5, 11., 4)]], 'block', neig=(0, .03, 0, .03))
        if fein:
            for x0, x1, s in ((3.4, 32.4, 3), (-32.2, -3.4, 4)):
                K = flaechenbild(N, x0, x1, 0., .075, s, 'block', .055)
                b = x1 - x0
                K.szene(1.6, b - 1.4, 1.5, 3.6, 1.5)
                K.szene(1.8, b - 1.8, 6.2, 5.6, 1.2)
                for i, u in enumerate((b * .5, b * .14, b * .86)):
                    K.figur(u, 12.6, 5.2, 1 if i % 2 else -1, i % 3)
                for i in range(10):
                    K.spalte(b * (.30 + .045 * i), 12.8, 17.8, .8)
        return N
    fein = M.objekt([bau(0, True)], 'urbild')
    for st in (0, 1, 2):
        M.stufe(st, [bau(st)], quelle=[fein], kaefig=(.12, .4, 1.4)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, licht=LICHT, wikidata='Q214508', name_lokal='معبد الأقصر', sicht=1800, grund=[w(*p) for p in ((-33.5, -9.), (33.5, -9.), (33.5, 1.5), (-33.5, 1.5))], enge=[{'a': [0., -9.], 'b': [0., 1.], 'frei': 2.6}])


# ---------- Tor des Ptolemaios III. und Chons-Tempel ----------
def chons(lib, aus):
    LAT, LON, NORD = 25.716121, 32.655469, 26.
    M = Mal('bab-el-amara', lib, aus, name='Tor des Ptolemaios und Chons-Tempel', gross=2.2, atlas=(2048, 1024, 256))
    material(M, .33)

    def bau(st, fein=False):
        N = M.netz('chons%d' % st + ('f' if fein else ''))
        torbau(N, 0, 0, 12.2, 10., 21.2, 5.6, 14.6, st, neig=.022)
        # Lehmziegelmauer beiderseits, verwittert
        for x0, x1, a, b, s in ((-41., -6.2, -4.4, 4.2, 2), (18.8, 54., -2.4, 6.6, 9)):
            us, vs = linien([x0, x1], (3.2, 7., 99.)[st]), linien([a, b], (2.9, 9., 99.)[st])
            k = zack(s, len(us) - 1, 2.0, 5.4, 2)
            r = np.random.default_rng(s)
            mauerwerk(N, us, vs, [[max(.8, k[i] - (r.uniform(.3, 1.3) if j in (0, len(vs) - 2) and st == 0 else 0)) for j in range(len(vs) - 1)] for i in range(len(us) - 1)], 'lehm', neig=(.10, .05, .10, .05), oben='lehm')
        # Chons-Tempel: Pylon 32 m breit, 18 m hoch, Tor in der Mitte; Rumpf 9,5 m hoch mit Hohlkehle. Front zeigt nach Süden (-y): im Modell gedreht gebaut
        m = N.marke()
        pylon(M, N, 2.6, 16., -9.6, 0., 17.6, st, 21, True, masten=2, fenster=2, bruch=0, neig=(.085, .085))
        pylon(M, N, -16., -2.6, -9.6, 0., 17.6, st, 22, False, masten=2, fenster=2, bruch=0, neig=(.085, .085))
        for s in (-1, 1):
            kehle(N, s * 8.82, -4.8, 5.72, 3.33, 17.28, 1.9, st, aus=.8, boden=True)
        torbau(N, 0, -4.8, 7.4, 8.4, 12.6, 2.9, 8.2, st, neig=.02)
        us, vs = [-13.6, -12.4, 12.4, 13.6], linien([-66., -9.6], (99., 99., 99.)[st])
        mauerwerk(N, us, vs, [[9.4] * (len(vs) - 1), [8.4] * (len(vs) - 1), [9.4] * (len(vs) - 1)], 'block', neig=(.03, .03, 0, .03), oben='glatt')
        for a, b in (((-13.32, -66.), (-13.32, -9.6)), ((13.32, -9.6), (13.32, -66.)), ((13.32, -65.7), (-13.32, -65.7))):
            wulst(N, (*a, 9.35), (*b, 9.35), .22, st=st)
        if fein:
            for x0, x1, s in ((2.6, 16., 31), (-16., -2.6, 32)):
                K = flaechenbild(N, x0, x1, 0., .085, s, 'block', .05)
                for z, h in ((1.2, 3.8), (5.4, 3.8), (9.7, 3.2)):
                    K.szene(.8, x1 - x0 - .8, z, h, 1.3)
        N.drehe(180., ab=m)
        N.schiebe(1., 49.4, 0, ab=m)
        if fein:
            for sy in (1, -1):  # beide Stirnseiten der Torpfosten und die Wände des Durchgangs
                for s in (-1, 1):
                    K = Relief(N, (lambda sy, s: lambda u, z, d: (s * 4.45 - sy * u, sy * (5. - .022 * z + d), z))(sy, s), 'block', 40 + s + sy * 3, .04)
                    for i in range(4):
                        K.szene(-1.45, 1.45, 1.0 + 3.4 * i, 3.1, 1.)
                K = Relief(N, (lambda sy: lambda u, z, d: (-sy * u, sy * (5. - .022 * z + d), z))(sy), 'block', 50 + sy, .04)
                for s in (-1, 1):
                    K.szene(min(s * .6, s * 5.4) + (.6 if s > 0 else 0), max(s * .6, s * 5.4) - (.6 if s < 0 else 0), 15.2, 2.9, 1.1)
            for s in (-1, 1):
                K = Relief(N, (lambda s: lambda u, z, d: (s * (2.8 - d), s * u, z))(s), 'block', 60 + s, .04)
                for i in range(4):
                    K.szene(-4.6, 4.6, 1.0 + 3.4 * i, 3.1, 1.2)
        return N
    fein = M.objekt([bau(0, True)], 'urbild')
    for st in (0, 1, 2):
        M.stufe(st, [bau(st)], quelle=[fein], kaefig=(.10, .35, 1.2)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, licht=LICHT, wikidata='Q2705385', name_lokal='باب العمارة', sicht=1500,
             grund=[w(*p) for p in ((-42., -6.), (55., -4.), (55., 9.), (19., 8.), (18., 47.), (18., 117.), (-14., 119.), (-17., 50.), (-7., 6.), (-42., 6.))], enge=[{'a': [0., -5.], 'b': [0., 5.], 'frei': 2.8, 'hoch': 14.6}])


# ---------- Karnak: Säulensaal ----------
GROSS = [(x, s * 5.7) for s in (-1, 1) for x in (-20.6, -12.4, -4.2, 4., 12.2, 20.4)]
KLEIN = [(x, s * y) for s in (-1, 1) for k, y in enumerate((12.7, 18.4, 24.1, 29.8, 35.5, 41.2, 46.9)) for x in ([-22.4, -16.8, -11.2, -5.6, 0., 5.6, 11.2, 16.8, 22.4] if k else [-22.4, -14., -7.6, -1.2, 5.2, 11.6, 18.])]


def saal(lib, aus):
    LAT, LON, NORD = 25.718573, 32.657923, 28.
    M = Mal('karnak-hypostyle', lib, aus, name='Säulensaal von Karnak', gross=2.4, atlas=(2048, 1024, 256))
    material(M)

    def bau(st, fein=False):
        N = M.netz('saal%d' % st + ('f' if fein else ''))
        weit = (4.4, 10., 99.)[st]
        # Außenmauern Nord und Süd: außen Schlachtenbilder, oben unregelmäßig abgebrochen
        for sy, saat, lo, hi in ((-1, 3, 10., 16.4), (1, 14, 8., 15.4)):
            y0, y1 = (-53.2, -50.2) if sy < 0 else (48.4, 51.4)
            us = linien([-26., -2.6, 2.6, 27.], weit)
            mauerwerk(N, us, [y0, y1], [[z] if not (-2.7 < (a + b) / 2 < 2.7) else [5.1] for z, a, b in zip(zack(saat, len(us) - 1, lo, hi, 3) if st < 2 else [13.] * 9, us, us[1:])], 'block', neig=(.03 if sy < 0 else 0, 0, .03 if sy > 0 else 0, 0))
        # Zweiter Pylon (Westen): Mauer im Osten des Vorhofs, Tor in der Mitte. Dritter Pylon (Osten): nur noch Stümpfe
        for x0, x1, a, b, lo, hi, s in ((-39., -27., 4.6, 53., 9., 19., 33), (-39., -27., -52.6, -4.6, 13., 24., 34), (28., 40., 5., 47., 4., 11., 35), (28., 40., -48., -5., 5., 13., 36)):
            us, vs = linien([x0, x1], (4., 6., 99.)[st]), linien([a, b], weit)
            k, r = zack(s, len(vs) - 1, lo, hi, 3) if st < 2 else [(lo + hi) / 2] * 9, np.random.default_rng(s)
            mauerwerk(N, us, vs, [[max(2., k[j] - (KURS * int(r.integers(0, 4)) if st == 0 else 0)) for j in range(len(vs) - 1)] for i in range(len(us) - 1)], 'block', neig=(.03, .06, .03, .06))
        for s in (-1, 1):  # Torpfosten des zweiten Pylons mit Bildern, 24 m
            mauerwerk(N, [-41.5, -37.], [min(s * 3.6, s * 8.4), max(s * 3.6, s * 8.4)], [[24.5 - (3. if s > 0 else 0.)]], 'block', neig=(.01, 0, .01, .01), oben='bruch')
        # Architrave: über den zwölf großen Säulen beide Reihen, darauf die Fensterwand; über den kleinen nur, was steht
        for s in (-1, 1):
            N.quader(-23.4, s * 5.7 - 1.1, 20.88, 23.2, s * 5.7 + 1.1, 22.9, 'block')
            y = s * 12.7
            N.quader(-25.6, y - .95, 14.43, 20.6, y + .95, 16.3, 'block')
            for i, (a, b) in enumerate(((-25.6, -19.8), (-17.4, -11.6), (-9.2, -3.4)) if st < 2 else ()):  # Pfeiler und Steingitter der Fensterwand
                N.quader(a, y - .55, 16.3, a + .9, y + .55, 22.7 - (i % 2) * 1.0, 'block', ohne='u')
                N.quader(b - .9, y - .55, 16.3, b, y + .55, 22.7, 'block', ohne='u')
                if st == 0 and i != 1:
                    for q in range(6):
                        u = a + 1.25 + q * (b - a - 2.5) / 5
                        N.quader(u - .14, y - .2, 17.3, u + .14, y + .2, 21.4, 'glatt', ohne='u')
                    N.quader(a + .9, y - .3, 21.4, b - .9, y + .3, 22.2, 'block')
                    N.quader(a + .9, y - .3, 16.3, b - .9, y + .3, 17.3, 'block', ohne='u')
        r = np.random.default_rng(6)
        for i in range(8):  # Querbalken der Seitenschiffe (Nord-Süd) über den kleinen Säulen
            for s in (-1, 1):
                x = [-22.4, -16.8, -11.2, -5.6, 0., 5.6, 11.2, 16.8][i]
                a = 17.4 + 5.7 * int(r.integers(0, 2))
                b = a + 5.7 * int(r.integers(2, 5)) + 2.
                N.quader(x - .8, min(s * a, s * b), 14.43, x + .8, max(s * a, s * b), 16.1, 'block')
        if fein:
            for x0, x1, s in ((-26., -2.6, 71), (2.6, 27., 72)):
                K = Relief(N, (lambda x0: lambda u, z, d: (x0 + u, -53.2 + .03 * z - d, z))(x0), 'block', s, .05)
                for z, h in ((1.2, 3.6), (5.2, 4.2)):
                    K.szene(.8, x1 - x0 - .8, z, h, 1.25)
                K = Relief(N, (lambda x1: lambda u, z, d: (x1 - u, 51.4 - .03 * z + d, z))(x1), 'block', s + 5, .05)
                K.szene(.8, x1 - x0 - .8, 1.4, 4.6, 1.25)
            for s in (-1, 1):
                K = Relief(N, (lambda s: lambda u, z, d: (-41.5 + .01 * z - d, s * 6. - u, z))(s), 'block', 80 + s, .05)
                for i in range(5):
                    K.szene(-2.1, 2.1, 1.4 + 3.9 * i, 3.6, 1.)
        return N
    fein = M.objekt([bau(0, True)], 'urbild')
    for st in (0, 1, 2):
        M.stufe(st, [bau(st)], quelle=[fein], kaefig=(.10, .35, 1.2)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, licht=LICHT, wikidata='Q1258601', name_lokal='بهو الأعمدة الكبير', sicht=1500, grund=[w(*p) for p in ((-42.5, -54.), (41., -54.), (41., 52.5), (-42.5, 54.))])


def pylon1(lib, aus):
    """Erster Pylon von Karnak: nie fertig geworden, der Südturm 31 m im heutigen Zustand, der Nordturm 22 m. Front zeigt nach Westen"""
    LAT, LON, NORD = 25.719116, 32.656740, 298.
    M = Mal('karnak-first-pylon', lib, aus, name='Erster Pylon von Karnak', gross=2.8, atlas=(2048, 1024, 256))
    material(M, .32, (1.30, 1., .76))

    def bau(st, fein=False):
        N = M.netz('pylon%d' % st + ('f' if fein else ''))
        # y zeigt nach Westen (Kompass 298): x wächst nach Norden
        pylon(M, N, 4.2, 56., -14.6, 0., 23., st, 51, True, masten=4, fenster=0, bruch=.22, neig=(.06, .06), kehlen=False, einriss=(.72, .9))
        pylon(M, N, -56., -4.2, -14.6, 0., 32., st, 52, False, masten=4, fenster=4, bruch=.14, neig=(.06, .06), kehlen=False, einriss=(.62, .78, .94))
        torbau(N, 0, -7.4, 15., 13., 0, 7.4, 0, st, bruch=(19.4, 16.3))
        return N
    for st in (0, 1, 2):
        M.stufe(st, [bau(st)], kaefig=(.12, .4, 1.4)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, licht=LICHT, name_lokal='الصرح الأول', sicht=2200, grund=[w(*p) for p in ((-57., -15.5), (57., -15.5), (57., 1.), (-57., 1.))], enge=[{'a': [0., -15.], 'b': [0., 0.], 'frei': 3.7}])


ALLE = {'luxor': luxor, 'chons': chons, 'saal': saal, 'pylon1': pylon1}

if __name__ == '__main__':
    a = argumente()
    for n in a[2:] or ALLE:
        ALLE[n](a[0], a[1])
