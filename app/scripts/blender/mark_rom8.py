# Wahrzeichen Rom, achter Teil: die Ruinen an der Via dei Fori Imperiali und auf dem Forum. Jede Ruine ist ein eigenes kleines Modell, damit sie auf ihrer eigenen Bodenhöhe steht.
# maxentius, venusgenetrix, augustus, ulpia, nerva, venusroma, maerkte, saturn, castor, vespasian, phokas, severus, titus
# Achsen: x rechts, y nach hinten bzw. in Richtung NORD (Grad auf der Kompassrose), z hoch; 0 = Boden am Fuß. Wände a -> b so, dass außen rechts liegt.
# Aufruf: blender -b --factory-startup -P mark_rom8.py -- <Texturensammlung> <Ausgabeordner> [maxentius,...]
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bau import welt  # noqa: E402
from mark_rom2 import deckel, rechteck  # noqa: E402
from mark_rom4 import korinth, zeig  # noqa: E402
from mark_teile_sued import MalS, Teile, feld, friesband, friesfeld  # noqa: E402

TIEF = -2.5  # so weit reichen Mauern unter den Boden, falls das Gelände schräg ist


def stoffe(M, namen):
    d = dict(schmutz=.6, var=.18, streifen=.5)
    alle = dict(
        marmor=lambda n: M.foto(n, 'white_stucco_02', 3.4, einfarbig=True, nk=.8, hell=.46, farbe=(1.10, 1., .85), patina=.3, kante=.02, dreck=(.13, .115, .10), **d),
        kalk=lambda n: M.foto(n, 'ro_travertin', 6., hell=.42, farbe=(1.14, 1., .80), patina=.25, kante=0, dreck=(.13, .11, .085), **d),
        ziegel=lambda n: M.foto(n, 'ro_ziegel', 3.2, hell=.30, farbe=(1.42, 1., .70), kante=0, dreck=(.12, .09, .065), **d),
        bogen=lambda n: M.foto(n, 'ro_ziegel', 1.6, hell=.34, farbe=(1.46, 1., .68), kante=0, dreck=(.12, .09, .065), **{**d, 'streifen': .2}),
        guss=lambda n: M.foto(n, 'quarry_wall_02', 5., einfarbig=True, hell=.26, farbe=(1.22, 1., .78), kante=0, dreck=(.10, .085, .065), **{**d, 'var': .3}),
        tuff=lambda n: M.foto(n, 'large_sandstone_blocks_01', 3.6, einfarbig=True, hell=.20, farbe=(1.10, 1., .84), kante=0, dreck=(.07, .062, .05), **{**d, 'var': .25}),
        granit=lambda n: M.foto(n, 'assuan_granit', 3., einfarbig=True, hell=.34, farbe=(1., 1., .98), kante=0, dreck=(.12, .10, .08), **d),
        rosa=lambda n: M.foto(n, 'assuan_granit', 3., einfarbig=True, hell=.33, farbe=(1.16, 1., .90), kante=0, dreck=(.12, .10, .08), **d),
        schrift=lambda n: M.foto(n, 'ro_inschrift2', 11.2, hell=.42, farbe=(1.14, 1., .80), schmutz=.4, var=.1, streifen=.4, kante=0, dreck=(.13, .11, .085)),
        fries=lambda n: M.foto(n, 'ro_fries', 3.9, einfarbig=True, hell=.42, farbe=(1.13, 1., .81), schmutz=.6, var=.14, streifen=.4, kante=0, dreck=(.13, .11, .085)),
        dunkel=lambda n: M.farbton(n, (.035, .03, .025), rau=.95, schmutz=0, var=0, streifen=0),
        eisen=lambda n: M.farbton(n, (.07, .065, .06), rau=.6, schmutz=.2, var=.1, streifen=0))
    for n in namen.split():
        alle[n](n)


# ---------- Säulen ----------
def schaft(B, x, y, z0, z1, r0, r1, mat, gekehlt=True, bruch=0.):
    """Säulenschaft, gekehlt oder glatt; bruch: so weit (m) ist das obere Ende ausgebrochen"""
    N, st, r = B.N, B.st, B.r
    n = (40 if gekehlt else 18, 10, 5)[st]
    h = z1 - z0
    ring = [(z0, r0), (z0 + h * .38, r0 * .985), (z1, r1)] if st == 0 else [(z0, r0), (z1, r1)]
    G = []
    for i, (z, q) in enumerate(ring):
        oben = bruch and i == len(ring) - 1
        w0 = r.random() * 6
        G.append([N.punkt((x + q * f * math.cos(w), y + q * f * math.sin(w), z - (bruch * (.5 + .35 * math.sin(w + w0) + .15 * math.sin(3 * w + w0)) if oben else 0)))
                  for k in range(n) for w, f in ((2 * math.pi * k / n, .9 if gekehlt and st == 0 and k % 2 else 1.),)])
    for a, b in zip(G, G[1:]):
        for k in range(n):
            j = (k + 1) % n
            N.flaeche([a[k], a[j], b[j], b[k]], mat)
    if bruch:
        m = N.punkt((x + r1 * .2, y, z1 - bruch * .45))
        for k in range(n):
            N.flaeche([G[-1][k], G[-1][(k + 1) % n], m], mat)


def fuss(B, x, y, z, r, mat, platte=True, zu=False):
    """Attischer Fuß: Platte, zwei Wülste mit Kehle; liefert die Höhe, auf der der Schaft beginnt"""
    N, st = B.N, B.st
    if st == 2:
        N.quader(x - r * 1.3, y - r * 1.3, z, x + r * 1.3, y + r * 1.3, z + r * .9, mat, ohne='u')
        return z + r * .9
    if platte:
        N.quader(x - r * 1.42, y - r * 1.42, z, x + r * 1.42, y + r * 1.42, z + r * .34, mat, ohne='u')
    p = [(1.36, .34), (1.42, .46), (1.36, .60), (1.18, .64), (1.14, .76), (1.24, .82), (1.24, .92), (1.0, 1.0)] if st == 0 else [(1.4, .34), (1.4, .58), (1.0, 1.0)]
    N.dreh([(r * a, z + r * b) for a, b in p], mat, n=(20, 10)[st], mitte=(x, y), zu=zu)
    return z + r


def saeule(B, x, y, z0, z1, r, mat='marmor', gekehlt=True, kap=True, bruch=0., stein='marmor'):
    z = fuss(B, x, y, z0, r, stein)
    hk = r * 2.3 if kap else 0
    schaft(B, x, y, z, z1 - hk, r, r * .87 if not bruch else r * .93, mat, gekehlt, bruch)
    if kap:
        if B.st < 2:
            B.N.dreh([(r * .87, z1 - hk - r * .14), (r * .97, z1 - hk - r * .07), (r * .87, z1 - hk)], stein, n=(20, 10)[B.st], mitte=(x, y), zu=False)
        korinth(B, x, y, z1 - hk, r * .86, hk, stein)


def ionisch(B, x, y, z, r, h, mat):
    """Spätes ionisches Kapitell: Eierstabwulst, vier schräge Schnecken unter der Deckplatte"""
    N, st = B.N, B.st
    N.dreh([(r, z), (r * 1.08, z + h * .1), (r * 1.3, z + h * .5), (r * 1.2, z + h * .7)] if st == 0 else [(r, z), (r * 1.25, z + h * .7)], mat, n=(18, 9, 5)[st], mitte=(x, y), zu=False)
    o = r * 1.42
    N.quader(x - o, y - o, z + h * .72, x + o, y + o, z + h, mat)
    if st == 2:
        return
    m, q = (10, 6)[st], h * .42
    for i in range(4):
        c, s = math.cos(math.radians(45 + 90 * i)), math.sin(math.radians(45 + 90 * i))
        P = lambda k, t: (x + c * (r * 1.52 + q * math.cos(2 * math.pi * k / m)) - s * t, y + s * (r * 1.52 + q * math.cos(2 * math.pi * k / m)) + c * t, z + h * .42 + q * math.sin(2 * math.pi * k / m))
        for t in (-1, 1):
            zeig(N, [P(k, t * r * .2) for k in range(m)], (-s * t, c * t, 0), mat)
        for k in range(m):
            w = 2 * math.pi * (k + .5) / m
            zeig(N, [P(k, -r * .2), P(k + 1, -r * .2), P(k + 1, r * .2), P(k, r * .2)], (c * math.cos(w), s * math.cos(w), math.sin(w)), mat)


def balken(B, x0, y0, x1, y1, z, h, vor, mat, sims=True, zahn=True, schrift=None):
    """Stück Gebälk über Säulen: Architrav mit drei Bändern, Fries, Zahnschnitt, Hängeplatte; rundum geschlossen. schrift: Seite (0 vorn, 1 rechts ...), die eine Inschrift trägt"""
    N, st = B.N, B.st
    q = rechteck(x0, y0, x1, y1)
    a, f = (.36, .66) if sims else (.52, 1.)
    p = [(0, 0), (0, a * .3), (.03, a * .31), (.03, a * .62), (.06, a * .63), (.06, a * .9), (.14, a), (.02, a + .01), (.02, f - .02)] if st == 0 else [(0, 0), (.1, a), (.02, a + .01), (.02, f - .02)]
    if sims:
        p += [(.12, f), (.2, f + .05), (.22, f + .13), (vor * .9, f + .16), (vor, f + .24), (vor, 1.)] if st == 0 else [(.2, f + .08), (vor, f + .2), (vor, 1.)]
    else:
        p.append((.02, 1.))
    B.profil(q, [(v, z + h * t) for v, t in p], mat)
    e = p[-1][0]
    deckel(N, rechteck(x0 - e, y0 - e, x1 + e, y1 + e), z + h, mat)
    deckel(N, q, z, mat, True)
    for i, (a_, b_) in enumerate(zip(q, q[1:] + q[:1])):
        L = math.dist(a_, b_)
        if st == 0 and sims and zahn:
            n = max(1, round(L / .62))
            for k in range(n):
                u = L * (k + .5) / n
                B.kasten(a_, b_, u - .15, u + .15, z + h * (f + .05), z + h * (f + .15), .1, vor * .82, mat, ohne='o')
        if schrift == i and st < 2:
            P = B.lage(a_, b_)
            z0, z1, g, s = z + h * .06, z + h * (f - .03), L - .6, feld(0, 400, 1024, 66)
            N.flaeche([P(.3, z0, .15), P(.3 + g, z0, .15), P(.3 + g, z1, .15), P(.3, z1, .15)], 'schrift', uv=[s(0, 0), s(1, 0), s(1, 1), s(0, 1)])


# ---------- Mauern und Trümmer ----------
def mauer(B, pkt, dick, hoch, mat, z0=TIEF, oben=None):
    """Mauerrest entlang pkt = [(x, y), ...] mit eigener Höhe je Punkt: unregelmäßige Krone"""
    N, n = B.N, len(pkt)
    if B.st == 2 and n > 4:
        w = sorted({0, n - 1, *range(0, n, 3)})
        pkt, hoch, n = [pkt[i] for i in w], [hoch[i] for i in w], len(w)
    q = []
    for i, p in enumerate(pkt):
        a, b = pkt[max(i - 1, 0)], pkt[min(i + 1, n - 1)]
        l = math.dist(a, b)
        dx, dy = (b[1] - a[1]) / l * dick / 2, -(b[0] - a[0]) / l * dick / 2
        q.append(((p[0] + dx, p[1] + dy), (p[0] - dx, p[1] - dy)))
    for (r0, l0), (r1, l1), h0, h1 in zip(q, q[1:], hoch, hoch[1:]):
        N.flaeche([(*r0, z0), (*r1, z0), (*r1, h1), (*r0, h0)], mat)
        N.flaeche([(*l1, z0), (*l0, z0), (*l0, h0), (*l1, h1)], mat)
        N.flaeche([(*r0, h0), (*r1, h1), (*l1, h1), (*l0, h0)], oben or mat)
    for (r, l), h, s in ((q[0], hoch[0], 1), (q[-1], hoch[-1], -1)):
        N.flaeche([(*l, z0), (*r, z0), (*r, h), (*l, h)][::s], mat)


def zacken(B, a, b, h, n, wild, ende=None):
    """Punkte und Höhen für mauer(): von a nach b in n Schritten, Höhe h (oder von h nach ende) mit Ausbrüchen"""
    r = B.r
    return ([(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)],
            [h + ((ende if ende is not None else h) - h) * i / n + r.uniform(-1, 1) * wild for i in range(n + 1)])


def brocken(B, x, y, z, a, b, h, dreh=0., mat='marmor', wild=.16):
    """Liegender Steinblock mit abgeschlagenen Ecken"""
    r, N = B.r, B.N
    c, s = math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
    p = []
    for k in range(2):
        for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            f = 1 - (.12 if k else 0)
            u_, v_ = u * a / 2 * f * (1 + r.uniform(-wild, wild)), v * b / 2 * f * (1 + r.uniform(-wild, wild))
            p.append(N.punkt((x + u_ * c - v_ * s, y + u_ * s + v_ * c, z + (h * (1 + r.uniform(-wild, wild) * 1.6) if k else -.25))))
    for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        N.flaeche([p[i] for i in q], mat)
    N.flaeche([p[4], p[5], p[6]], mat)
    N.flaeche([p[4], p[6], p[7]], mat)


def trommel(B, x, y, z, r, l, dreh, mat):
    """Umgestürzte Säulentrommel"""
    N, n = B.N, (12, 7, 4)[B.st]
    c, s = math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
    P = lambda k, t: (x + c * t - s * r * math.cos(2 * math.pi * k / n), y + s * t + c * r * math.cos(2 * math.pi * k / n), z + r * .85 + r * math.sin(2 * math.pi * k / n))
    for k in range(n):
        w = 2 * math.pi * (k + .5) / n
        zeig(N, [P(k, -l / 2), P(k + 1, -l / 2), P(k + 1, l / 2), P(k, l / 2)], (-s * math.cos(w), c * math.cos(w), math.sin(w)), mat)
    for e in (-1, 1):
        zeig(N, [P(k, e * l / 2) for k in range(n)], (c * e, s * e, 0), mat)


def truemmer(B, x0, y0, x1, y1, n, mat='marmor', gross=1.):
    r = B.r
    for _ in range(n if B.st == 0 else n // 2 if B.st == 1 else 0):
        x, y, g = r.uniform(x0, x1), r.uniform(y0, y1), gross * r.uniform(.6, 1.3)
        if r.random() < .22:
            trommel(B, x, y, 0, .45 * g, 1.5 * g, r.uniform(0, 180), mat)
        else:
            brocken(B, x, y, 0, 1.1 * g, .8 * g, .6 * g, r.uniform(0, 180), mat)


def podium(B, ring, z, mat, oben, sims=None):
    """Tempelunterbau mit Deckfläche"""
    N = B.N
    for a, b in zip(ring, ring[1:] + ring[:1]):
        N.flaeche([(*a, TIEF), (*b, TIEF), (*b, z), (*a, z)], mat)
    if sims and B.st < 2:
        B.profil(ring, [(0, z - .5), (.22, z - .4), (.25, z - .05), (0, z)], sims)
    N.flaeche([(*p, z) for p in ring], oben)


def treppe(B, a, b, z, stufen, tief, mat, wange=0.):
    """Freitreppe, deren oberste Stufe auf der Linie a -> b liegt und die nach rechts (außen) hinabführt"""
    P, L = B.lage(a, b), math.dist(a, b)
    n = (stufen, max(3, stufen // 3), 1)[B.st]
    if n == 1:
        B.N.flaeche([P(0, 0, tief), P(L, 0, tief), P(L, z, 0), P(0, z, 0)], mat)
    for i in range(n if n > 1 else 0):
        v, z1, z0 = tief * (i + 1) / n, z * (n - i) / n - z / n * 0, z * (n - i - 1) / n
        B.N.flaeche([P(0, z0, v), P(L, z0, v), P(L, z1, v), P(0, z1, v)], mat)
        B.N.flaeche([P(0, z1, v), P(L, z1, v), P(L, z1, v - tief / n), P(0, z1, v - tief / n)], mat)
    for u, s in ((0, 1), (L, -1)):
        B.N.flaeche([P(u, TIEF, tief), P(u, 0, tief), P(u, z, 0), P(u, TIEF, 0)][::s], mat)


def baue(kennung, name, wikidata, lat, lon, nord, lib, aus, mats, form, grund, eigen=None, sicht=1500., atlas=(1024, 512, 256), gross=2., schritt=None, kaefig=(.2, .5, 1.), saat=5, **mehr):
    M = MalS(kennung, lib, aus, name=name, gross=gross, atlas=atlas)
    stoffe(M, mats)
    M.winkel = 50.
    for st in (0, 1, 2):
        B = Teile(M, '%s%d' % (form.__name__, st), st, saat=saat)
        form(B)
        M.stufe(st, B.N, kaefig=kaefig[st])
    w = welt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata=wikidata, name_lokal=name, sicht=sicht, grund=[w(*p) for p in grund], **mehr, **({'eigen': [[w(*p) for p in e] for e in eigen]} if eigen else {}))


# ---------- Maxentiusbasilika: drei kassettierte Tonnen der Nordseite, Rückwand mit zwei Reihen Bogenfenstern, Apsis ----------
MX, MW, MY0, MY1, MZ, MO = (-34., -6., 22.), 11.5, 14., 36., 13., 28.


def maxentius_form(B):
    N, st, r = B.N, B.st, B.r
    fein = (12, 6, 4)[st]
    x0, x1, yi = -48.5, 36.5, MY1 - 2.4
    fenster = lambda um: [dict(u=um(cx + d), z=z, b=4.2, h=h, bogen='rund', fuell=None, gewaende=None, tief=1.2, fein=fein) for cx in (MX[0], MX[2]) for d in (-6., 0, 6.) for z, h in ((3.4, 5.4), (14., 4.6))]
    apsis = lambda um: [dict(u=um(MX[1]), z=.3, b=20., h=11., bogen='rund', fuell=None, gewaende=None, tief=1.2, fein=(20, 10, 6)[st])]
    N.wand((x1, MY1), (x0, MY1), TIEF, MO, 'ziegel', fenster(lambda x: x1 - x) + apsis(lambda x: x1 - x), tiefe=1.2, laibung='ziegel', plan=B.M.plan((0, 1, 0)), fein=fein)
    if st < 2:  # hochkant gemauerte Bögen
        P = B.lage((x1, MY1), (x0, MY1))
        for cx in (MX[0], MX[2]):
            for d in (-6., 0, 6.):
                for z in (8.8, 18.6):
                    B.bogenring(P, x1 - cx - d, z, 2.1, 3.25, 0, .05, 'bogen', n=(12, 6)[st], innen=False, aussen=False)
        if st == 0:  # Löcher der Gerüstbalken
            for z in (12.6, 23.4, 26.):
                for i in range(26):
                    u = 2 + i * 3.2 + r.uniform(-.4, .4)
                    if not 27 < u < 58:
                        N.flaeche([P(u, z, .02), P(u + .28, z, .02), P(u + .28, z + .3, .02), P(u, z + .3, .02)], 'dunkel')
    for k, cx in enumerate(MX):
        a, b = (cx - MW, yi), (cx + MW, yi)
        um = lambda x: x - cx + MW
        N.wand(a, b, TIEF, 24.6, 'ziegel', apsis(um) if k == 1 else [l for l in fenster(um) if 0 < l['u'] < 2 * MW], tiefe=1.2, laibung='ziegel', plan=B.M.plan((0, -1, 0)), fein=fein)
        for s in (-1, 1):  # Seitenwände der Halle, zwischen den Hallen Durchgänge
            aussen = (k == 0 and s < 0) or (k == 2 and s > 0)
            p, q = ((cx + s * MW, MY0), (cx + s * MW, yi))[::-s]
            tor = [] if aussen else [dict(u=9.8, z=.2, b=7.4, h=7.2, bogen='rund', fuell=None, gewaende=None, tief=2.5, fein=fein)]
            N.wand(p, q, TIEF, MZ, 'ziegel', tor, tiefe=2.5, laibung='ziegel', plan=B.M.plan((-s, 0, 0)), fein=fein)
        # Tonne mit achteckigen Kassetten
        n, m = (7, 5) if st < 2 else (6, 1)
        ya, yb, rv = yi, MY0 + .02, MW - .05
        F = lambda u, v, t=0.: (cx - (rv + t) * math.cos(math.pi * u / n), ya + (yb - ya) * v / m, MZ + (rv + t) * math.sin(math.pi * u / n))
        for i in range(n):
            hin = (math.cos(math.pi * (i + .5) / n), 0, -math.sin(math.pi * (i + .5) / n))
            for j in range(m):
                if st or i in (0, n - 1):
                    for h in ((0, .5), (.5, 1)):
                        zeig(N, [F(i + h[0], j), F(i + h[0], j + 1), F(i + h[1], j + 1), F(i + h[1], j)], hin, 'guss')
                    continue
                k8 = [(.5 + .43 * math.cos(math.pi * (2 * q + 1) / 8), .5 + .43 * math.sin(math.pi * (2 * q + 1) / 8)) for q in range(8)]
                eck = [(1, 1), (0, 1), (0, 0), (1, 0)]
                for e in range(4):  # Fläche um das Achteck
                    c0, a0, a1 = eck[e], k8[2 * e], k8[2 * e + 1]
                    c1, a2 = eck[(e + 1) % 4], k8[(2 * e + 2) % 8]
                    for q in ([c0, a1, a0], [c0] + ([(.5, c0[1])] if c0[1] == c1[1] else []) + [c1, a2, a1]):
                        zeig(N, [F(i + u, j + v) for u, v in q], hin, 'guss')
                for f0, f1, t0, t1 in ((1, .94, 0, .45), (.94, .68, .45, .45), (.68, .62, .45, .85)):
                    for q in range(8):
                        g = lambda p, f: (i + .5 + (p[0] - .5) * f, j + .5 + (p[1] - .5) * f)
                        p0, p1 = k8[q], k8[(q + 1) % 8]
                        N.flaeche([F(*g(p0, f0), t0), F(*g(p1, f0), t0), F(*g(p1, f1), t1), F(*g(p0, f1), t1)], 'guss')
                zeig(N, [F(i + .5 + (p[0] - .5) * .62, j + .5 + (p[1] - .5) * .62, .85) for p in k8], hin, 'guss')
    # Südseite: die drei großen Bogenöffnungen, darüber die abgebrochenen Ansätze des Mittelschiffs
    N.wand((x0, MY0), (x1, MY0), TIEF, MO, 'ziegel', [dict(u=cx - x0, z=0, b=2 * MW, h=MZ, bogen='rund', fuell=None, gewaende=None, tief=.4, fein=(14, 14, 12)[st]) for cx in MX], tiefe=.4, laibung='ziegel', plan=B.M.plan((0, -1, 0)), fein=(14, 14, 12)[st])
    if st < 2:
        P = B.lage((x0, MY0), (x1, MY0))
        for cx in MX:
            B.bogenring(P, cx - x0, MZ, MW, MW + 1.5, 0, .06, 'bogen', n=(20, 10)[st], innen=False, aussen=False)
    for x, l in ((-47., 1.5), (-20., 2.5), (8., 2.5), (35., 1.5)):
        q = [(16.5, 0.), (20., 1.6), (24., 3.6), (27., 4.6 + r.uniform(0, 1.)), (29. + r.uniform(0, 1.4), 3.0), (MO, -2.)]
        for s in (-1, 1):
            zeig(N, [(x + s * l, MY0 - v, z) for z, v in q], (s, 0, 0), 'guss')
        for (za, va), (zb, vb) in zip(q, q[1:]):
            zeig(N, [(x - l, MY0 - va, za), (x + l, MY0 - va, za), (x + l, MY0 - vb, zb), (x - l, MY0 - vb, zb)], (0, -.2, 1) if vb < va else (0, -1, -.5), 'guss')
    for x, s in ((x0, -1), (x1, 1)):  # Stirnseiten: das rohe Gusswerk
        a, b = ((x, MY0), (x, MY1))[::s]
        if st == 2:
            N.flaeche([(*a, TIEF), (*b, TIEF), (*b, MO), (*a, MO)], 'ziegel')
            continue
        # Nach dem Foto des Nordwestendes: unten Ziegelschale bis zum Gurt, darüber zurückgesetzt, oben ausgebrochen bis aufs Gusswerk, zwei Strebepfeiler, Reihen von Rüstlöchern
        P, L, n = B.lage(a, b), MY1 - MY0, (11, 5)[st]
        bruch = [(L * i / n, (0 if i in (0, n) else r.uniform(-1.4, 1.4)) + 20.5 + 3.5 * math.sin(3.1 * i / n)) for i in range(n + 1)]
        N.flaeche([P(0, TIEF, .5), P(L, TIEF, .5), P(L, 12.6, .5), P(0, 12.6, .5)], 'ziegel')
        N.flaeche([P(0, 12.6, .5), P(L, 12.6, .5), P(L, 13., .1), P(0, 13., .1)], 'guss')
        for (u0, h0), (u1, h1) in zip(bruch, bruch[1:]):
            N.flaeche([P(u0, 13., .1), P(u1, 13., .1), P(u1, h1, .1), P(u0, h0, .1)], 'ziegel')
            N.flaeche([P(u0, h0, .1), P(u1, h1, .1), P(u1, h1 + .3, -.35), P(u0, h0 + .3, -.35)], 'guss')
            N.flaeche([P(u0, h0 + .3, -.35), P(u1, h1 + .3, -.35), P(u1, MO, -.35), P(u0, MO, -.35)], 'guss')
        for u in (0, L):
            zeig(N, [P(u, TIEF, .5), P(u, 12.6, .5), P(u, 13., .1), P(u, 13., 0), P(u, TIEF, 0)], tuple(q - o for o, q in zip(P(L / 2, 0, 0), P(u, 0, 0))), 'ziegel')
        for u0, u1, h in ((3.2, 5.6, 17.5), (14.6, 17.2, 15.8)):
            B.kasten(a, b, u0, u1, TIEF, h, 0, 1.5, 'ziegel')
        for z in ((4.2, 8.4, 11.4, 15.2, 18.4) if st == 0 else ()):
            v = .52 if z < 12.6 else .12
            for i in range(9):
                u = 1.2 + i * 2.35 + r.uniform(-.3, .3)
                if not (3. < u + .3 and u < 5.8 or 14.4 < u + .3 and u < 17.4) and u < L - .5:
                    N.flaeche([P(u, z, v), P(u + .3, z, v), P(u + .3, z + .32, v), P(u, z + .32, v)], 'dunkel')
    deckel(N, rechteck(x0, MY0, x1, MY1), MO, 'guss')
    n = (24, 10, 3)[st]
    p, h = zacken(B, (x1 - .8, MY1 - .85), (x0 + .8, MY1 - .85), MO + .9, n, .5 if st < 2 else 0)
    mauer(B, p, 1.6, h, 'guss', MO - .3)
    if st < 2:
        for x in (-41., -20., -9., 8., 21.):
            brocken(B, x, 26. + r.uniform(-4, 6), MO, 6., 5., 1.6 + r.random(), r.uniform(0, 40), 'guss', .25)
    # Apsis im Norden: außen flach gerundet, Gesims, Betonkuppel; innen Halbkuppel
    na = (18, 9, 5)[st]
    E = lambda i, hw, tief, z, y0=MY1: (MX[1] + hw * math.cos(math.pi * i / na), y0 + tief * math.sin(math.pi * i / na), z)
    zone = [(TIEF, 14., 9.5, 'ziegel'), (21.2, 14., 9.5, 'kalk'), (21.5, 14.6, 10.1, 'kalk'), (22.3, 14.7, 10.2, 'kalk'), (22.4, 14., 9.5, 'guss')]
    zone += [(22.4 + 4.4 * math.sin(math.pi / 2 * j / 4), 14. * math.cos(math.pi / 2 * j / 4), 9.5 * math.cos(math.pi / 2 * j / 4), 'guss') for j in range(1, 4)]
    for (z, a, t, m), (z2, a2, t2, _) in zip(zone, zone[1:]):
        for i in range(na):
            N.flaeche([E(i, a, t, z), E(i, a2, t2, z2), E(i + 1, a2, t2, z2), E(i + 1, a, t, z)][::-1], m)
    z, a, t, _ = zone[-1]
    for i in range(na):
        N.flaeche([E(i, a, t, z), E(i + 1, a, t, z), (MX[1], MY1, 26.8)], 'guss')
    for z, j0, j1 in ((None, 0, 0),):  # innen
        ni = (16, 8, 4)[st]
        I = lambda i, c, z: (MX[1] + 10.2 * c * math.cos(math.pi * i / ni), MY1 - .1 + 7.8 * c * math.sin(math.pi * i / ni), z)
        k = (5, 3, 1)[st]
        prof = [(1., .0), (1., 11.3)] + [(math.cos(math.pi / 2 * q / k), 11.3 + 10.2 * math.sin(math.pi / 2 * q / k)) for q in range(1, k + 1)]
        for (c0, z0), (c1, z1) in zip(prof, prof[1:]):
            for i in range(ni):
                q = [I(i, c0, z0), I(i, c1, z1), I(i + 1, c1, z1), I(i + 1, c0, z0)]
                if c1 < 1e-6:
                    q = [q[0], q[1], q[3]]
                N.flaeche(q, 'guss' if c1 < 1 else 'ziegel')
        N.flaeche([I(i, 1., .3) for i in range(ni + 1)], 'guss')
    # Mauerreste: Straßenmauer im Norden, Pfeilerstümpfe und Außenmauern im Süden
    f = 0 if st == 2 else 1
    p, h = zacken(B, (58., 41.), (13., 41.), 5.6, (12, 6, 2)[st], .35 * f, 4.6)
    mauer(B, p, 1.4, h, 'ziegel', oben='guss')
    p, h = zacken(B, (-24., 41.), (-49., 38.), 3.6, (8, 4, 2)[st], .4 * f, 2.2)
    mauer(B, p, 1.2, h, 'ziegel', oben='guss')
    for a, b, h0, h1 in (((42., -35.), (44., 6.), 3.2, 1.6), ((-20., -38.), (31., -40.), 1.8, 2.8), ((-48., -33.), (-49., -14.), 2.6, 1.6), ((-55., -9.), (-52., 3.), 4.2, 3.4)):
        p, h = zacken(B, a, b, h0, (8, 4, 2)[st], .5 * f, h1)
        mauer(B, p, 1.6, h, 'ziegel', oben='guss')
    if st < 2:
        for x in (-20., 8.):
            brocken(B, x, -13., 0, 5., 4., 2.4, 0, 'guss', .1)
        truemmer(B, -44, -30, 34, 8, 14, 'kalk', 1.4)


def maxentius(lib, aus):
    baue('basilica-of-maxentius', 'Basilica di Massenzio', 'Q371921', 41.891828, 12.488353, 22.7, lib, aus, 'ziegel bogen guss kalk dunkel', maxentius_form,
         [(-49, 13.5), (37, 13.5), (37, 36.5), (8.5, 37), (0, 46), (-12, 46), (-20.5, 37), (-49, 36.5)], [rechteck(-57, -40, 58, 42)], sicht=2200., atlas=(2048, 1024, 256), gross=4., kaefig=(.3, .7, 1.4), front=22.7, licht=[2.4, 2.3, 2.1])


# ---------- Drei Säulen des Tempels der Venus Genetrix ----------
def venus_form(B):
    N, st, r = B.N, B.st, B.r
    podium(B, rechteck(-13., -16., 13.5, 17.), 1.5, 'guss', 'guss')
    N.quader(-13.2, -6., TIEF, -10., 3.2, 1.9, 'kalk', ohne='u')
    for i in range(3):
        y = -4.2 + 2.75 * i
        saeule(B, -11.6, y, 1.9, 13.1, .57, 'marmor')
        if st == 0:
            for z in (4.2, 9.4, 11.2):
                if (i + int(z)) % 3:
                    N.dreh([(.60, z), (.60, z + .14)], 'eisen', n=16, mitte=(-11.6, y))
    balken(B, -12.1, -4.8, -11.1, 1.9, 13.1, 2.2, .62, 'marmor')
    if st < 2:
        for y in (-4., -1.4, 1.2):
            brocken(B, -11.7, y, 15.3, 1.2, 1.5, .55, 90, 'marmor', .2)
        truemmer(B, -9, -14, 11, 15, 16)
        truemmer(B, -20, -14, -15, 14, 8)
    p, h = zacken(B, (12.6, -14.), (12.6, 15.), 3.0, (8, 4, 2)[st], .5 if st < 2 else 0)
    mauer(B, p, 1.5, h, 'ziegel', oben='guss')


def venusgenetrix(lib, aus):
    baue('temple-of-venus-genetrix', 'Tempio di Venere Genitrice', 'Q2459870', 41.894153, 12.484856, -42., lib, aus, 'marmor kalk guss ziegel eisen', venus_form, rechteck(-13.2, -16., 13.5, 17.), [rechteck(-21, -17, 14, 18)])


# ---------- Augustusforum: Brandmauer aus grauem Tuff, Tempel des Mars Ultor mit Freitreppe und drei Säulen, zwei Halbrunde ----------
def augustus_form(B):
    N, st, r = B.N, B.st, B.r
    fl = 0 if st == 2 else 1
    # Tempel: vorn (-y) die Freitreppe mit 17 Stufen
    podium(B, rechteck(-17.5, -14., 17.5, 20.), 3.5, 'kalk', 'kalk')
    treppe(B, (-15., -14.), (15., -14.), 3.5, 17, 7.2, 'marmor')
    for x in (-16.2, 16.2):
        N.quader(x - 1.3, -17.5, TIEF, x + 1.3, -13.9, 3.5, 'marmor', ohne='u')
    zk = 3.5 + 17.7
    for y in (5.2, 9.7, 14.2):  # rechts die drei stehenden Säulen mit Wandpfeiler
        saeule(B, 15.2, y, 3.5, zk, .89, 'marmor')
    N.quader(8.6, 1.2, 3.5, 10.4, 18.6, zk, 'marmor', ohne='uo')
    balken(B, 14.4, 4.2, 16.0, 18.6, zk, 2.0, .5, 'marmor', sims=False)
    balken(B, 8.5, 1.1, 10.5, 18.6, zk, 2.0, .3, 'marmor', sims=False)
    N.quader(10.5, 5., zk + .8, 14.4, 18.6, zk + 1.6, 'marmor', ohne='we')
    for x, y, z in ((-15.2, -9.5, 10.6), (-3., -9.5, 7.4), (4., -9.5, 7.6), (15.2, -9.5, 7.9)):
        saeule(B, x, y, 3.5, z, .89, 'marmor', kap=False, bruch=1.1)
    p, h = zacken(B, (-9.4, 2.), (-9.4, 16.), 6.6, (6, 4, 2)[st], .8 * fl, 9.5)
    mauer(B, p, 1.6, h, 'marmor', 3.4)
    # Brandmauer 33 m, mit Kalksteinbändern
    ecken = [(46., 8.), (39., 21.5), (18., 22.), (-19., 22.), (-27., 27.), (-45., 24.)]
    hs = [(17., 23.), (23., 31.), (31., 33.), (33., 32.), (32., 24.)]
    for (a, b), (h0, h1) in zip(zip(ecken, ecken[1:]), hs):
        n = max(1, round(math.dist(a, b) / (3.2, 8., 40.)[st]))
        p, h = zacken(B, a, b, h0, n, .45 * fl, h1)
        h[0], h[-1] = h0, h1
        mauer(B, [q for q in p], 1.7, h, 'tuff')
        if st < 2:
            for z in (9.8, 19.6):
                L = math.dist(a, b)
                if min(h) < z + 1.5:
                    continue
                B.kasten(b, a, .0, L, z, z + .8, .85, 1.0, 'kalk')
    for x in (18., -19.):
        N.quader(x - 1.1, 20.2, TIEF, x + 1.1, 22.8, 33.6, 'tuff', ohne='u')
        N.quader(x - 1.5, 19.8, 25.6, x + 1.5, 23., 26.5, 'kalk')
    if st == 0:
        for i in range(34):
            x, z = r.uniform(-17, 16), r.uniform(6, 30)
            N.quader(x, 21.1, z, x + .5, 21.14, z + .55, 'dunkel', ohne='nu')
    # Halbrund links und rechts mit zwei Reihen Nischen
    for s, cx, cy, rr in ((-1, -30., 6., 15.), (1, 30., 6., 15.)):
        m = (14, 8, 4)[st]
        q = [(cx + s * rr * math.sin(math.pi * i / m), cy - rr * math.cos(math.pi * i / m)) for i in range(m + 1)]
        q = q if s < 0 else q
        hh = [12. + 7. * i / m + r.uniform(-.7, .7) * fl for i in range(m + 1)]
        mauer(B, q, 1.5, hh, 'tuff')
        if st == 0:
            for a, b in zip(q, q[1:]):
                a_, b_ = (a, b) if s < 0 else (b, a)
                L = math.dist(a, b)
                B.kasten(a_, b_, L * .12, L * .88, 6.6, 7.2, .72, .95, 'kalk') if s > 0 else B.kasten(b_, a_, L * .12, L * .88, 6.6, 7.2, .72, .95, 'kalk')
    # vorn die Reste des Platzes
    for i in range(7):
        x = -30. + i * 1.
        if i % 2 == 0 and st < 2:
            saeule(B, -34. - i * 1.6, -14. + i * 3., 0, 6.2 + (i % 3) * .6, .42, 'rosa', gekehlt=False, kap=i == 2)
    if st < 2:
        truemmer(B, -30, -32, 28, -23, 20, gross=1.5)
        truemmer(B, -14, -12, 6, 12, 0)


def augustus(lib, aus):
    baue('forum-of-augustus', 'Foro di Augusto', 'Q770797', 41.89432, 12.486886, 50., lib, aus, 'marmor kalk tuff rosa dunkel', augustus_form, rechteck(-46, -21, 46, 28), sicht=1800., atlas=(2048, 1024, 256), gross=3., kaefig=(.25, .6, 1.2))


# ---------- Basilica Ulpia: Reihen grauer Granitsäulen auf dem Trajansforum ----------
def ulpia_form(B):
    N, st, r = B.N, B.st, B.r
    for k, (y, n, kaps) in enumerate(((-14., 8, (7,)), (-8.6, 7, (0,)), (10., 7, ()), (15.4, 6, ()))):
        for i in range(n):
            x = -18.5 + 5.25 * i
            steht = k < 2 or (i * 5 + k) % 3 == 0
            if not steht:
                fuss(B, x, y, 0, .54, 'kalk', zu=True)
                continue
            ka = i in kaps
            oben = 10.2 if ka else 8.7 + r.uniform(-.8, .5) - (k > 1) * 2.
            # unten geflicktes Ziegelstück, darüber der graue Granit
            z = fuss(B, x, y, 0, .54, 'kalk')
            t = z + r.choice((0., 1.2, 1.9, .8))
            if t > z:
                schaft(B, x, y, z, t, .54, .535, 'ziegel', False)
            zk = oben - (1.24 if ka else 0)
            schaft(B, x, y, t, zk, .535, .47 if ka else .50, 'granit', False, 0 if ka else .35)
            if ka:
                korinth(B, x, y, zk, .47, 1.24, 'marmor')
            if st == 0 and i % 2:
                N.dreh([(.56, oben * .5), (.56, oben * .5 + .12)], 'eisen', n=18, mitte=(x, y))
    if st < 2:
        truemmer(B, -22, -24, 22, -17, 16, gross=1.2)
        truemmer(B, -22, -5, 22, 7, 22, gross=1.2)
        truemmer(B, -22, 18, 22, 25, 8)
        for x, y, w in ((-12., -19.5, 12.), (9., -2., 60.), (14., 5., 100.)):
            trommel(B, x, y, 0, .5, 4.6, w, 'granit')
    for y in (-16.4, 18.):
        N.quader(-23., y - .6, TIEF, 23., y + .6, .35, 'kalk', ohne='u')


def ulpia(lib, aus):
    baue('basilica-ulpia', 'Basilica Ulpia', 'Q1266234', 41.895545, 12.484573, -42., lib, aus, 'granit kalk marmor ziegel eisen', ulpia_form, rechteck(-24, -25, 24, 25))


# ---------- Nervaforum: die beiden „Colonnacce“ vor der Mauer mit dem Minervarelief ----------
def nerva_form(B):
    N, st, r = B.N, B.st, B.r
    p, h = zacken(B, (12., 1.6), (-16., 1.6), 13.6, (10, 5, 2)[st], .3 if st < 2 else 0, 10.6)
    h[:(5, 3, 1)[st]] = [15.6] * (5, 3, 1)[st]
    mauer(B, p, 1.6, h, 'tuff')
    zk = 9.6
    for x in (1.2, 6.6):
        saeule(B, x, -1.6, .0, zk, .52, 'marmor')
        balken(B, x - .55, -2.2, x + .55, .85, zk, 2., .5, 'marmor')
        N.quader(x - .75, -2.0, zk + 2., x + .75, .85, zk + 4.6, 'marmor', ohne='u')
    balken(B, -1., -.1, 10.5, .85, zk, 2., .5, 'marmor')
    N.quader(-.8, .1, zk + 2., 10.3, .84, zk + 4.6, 'marmor', ohne='u')
    B.profil(rechteck(-.8, .1, 10.3, .84), [(0, zk + 4.3), (.35, zk + 4.6), (.4, zk + 4.9), (0, zk + 4.95)], 'marmor')
    deckel(N, rechteck(-.8, .1, 10.3, .84), zk + 4.95, 'marmor')
    if st == 0:  # Minerva im Feld zwischen den Säulen
        N.quader(3.2, -.05, zk + 2.15, 4.6, .12, zk + 4.35, 'marmor', ohne='n')
        N.dreh([(.32, zk + 2.2), (.22, zk + 3.3), (.27, zk + 3.6), (.1, zk + 3.8), (.15, zk + 3.95), (0, zk + 4.2)], 'marmor', n=8, mitte=(3.9, -.12), zu=False)
        truemmer(B, -14, -9, 10, -4, 10)


def nerva(lib, aus):
    baue('forum-nervae', 'Foro di Nerva', 'Q686911', 41.89341, 12.48668, 50., lib, aus, 'marmor tuff', nerva_form, rechteck(-16.5, -3, 12.5, 2.6))


# ---------- Tempel der Venus und der Roma: Apsis mit Rautenkassetten zum Kolosseum hin, Reihen grauer Granitsäulen ----------
def venusroma_form(B):
    """y nach Westnordwest (113 + 180 Grad), -y blickt aufs Kolosseum"""
    N, st, r = B.N, B.st, B.r
    fl = 0 if st == 2 else 1
    n = (12, 7, 4)[st]
    # Cella-Apsis: innen (zum Kolosseum) offen, 10 m Halbmesser, Kuppel mit Rautenfeldern
    A = lambda i, rr, z, c=1.: (rr * c * math.cos(math.pi * i / n), rr * c * math.sin(math.pi * i / n), z)
    ri, ra, zs, zt = 9.6, 12.2, 11.5, 22.5
    for i in range(n):
        N.flaeche([A(i, ri, TIEF), A(i, ri, zs), A(i + 1, ri, zs), A(i + 1, ri, TIEF)], 'ziegel')
        N.flaeche([A(i + 1, ra, TIEF), A(i + 1, ra, zt), A(i, ra, zt), A(i, ra, TIEF)][::1], 'ziegel')
        N.flaeche([A(i, ra, zt), A(i + 1, ra, zt), (0, 0, zt + .4)], 'guss')
    k = (6, 3, 2)[st]
    K = lambda i, j, t=0.: (lambda b: ((ri + t) * math.cos(b) * math.cos(math.pi * i / n), (ri + t) * math.cos(b) * math.sin(math.pi * i / n), zs + (ri + t) * math.sin(b)))(math.pi / 2 * j / k)
    for i in range(n):
        for j in range(k):
            q = [K(i, j), K(i, j + 1), K(i + 1, j + 1), K(i + 1, j)] if j < k - 1 else [K(i, j), K(0, k), K(i + 1, j)]
            if st or j == k - 1:
                N.flaeche(q, 'guss')
                continue
            m = [(i + .5, j), (i, j + .5), (i + .5, j + 1), (i + 1, j + .5)]  # Raute, 30 cm vertieft
            e = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            for a in range(4):
                N.flaeche([K(*e[a]), K(*m[(a + 1) % 4]), K(*m[a])], 'guss')
                p0, p1 = m[a], m[(a + 1) % 4]
                g = lambda p: (i + .5 + (p[0] - i - .5) * .8, j + .5 + (p[1] - j - .5) * .8)
                N.flaeche([K(*p0), K(*p1), K(*g(p1), .4), K(*g(p0), .4)], 'guss')
            N.flaeche([K(i + .5 + (p[0] - i - .5) * .8, j + .5 + (p[1] - j - .5) * .8, .4) for p in m], 'guss')
    P = B.lage((-ra, 0), (ra, 0))
    N.wand((-ra, 0), (ra, 0), TIEF, zt, 'ziegel', [dict(u=ra, z=0, b=2 * ri - .3, h=zs, bogen='rund', fuell=None, gewaende=None, tief=.01, fein=2 * k)], tiefe=.01, plan=B.M.plan((0, -1, 0)), fein=2 * k)
    p, h = zacken(B, (ra - 1.2, .5), (-ra + 1.2, .5), zt + .9, (8, 4, 2)[st], .7 * fl)
    mauer(B, p, 2., h, 'guss', zt - .2)
    for s in (-1, 1):  # Längswände der Cella, nach vorn abfallend
        p, h = zacken(B, (s * 11., 0.), (s * 11., -26.), 12., (8, 4, 2)[st], .9 * fl, 3.4)
        mauer(B, p, 2.4, h, 'ziegel', oben='guss')
        if st == 0:
            for i in range(3):
                saeule(B, s * 8.9, -4. - 5. * i, 0, 5.8, .36, 'rosa', gekehlt=False, kap=i == 0)
    # Säulenreihen der Umfassung, im Süden dicht, im Norden Stümpfe
    for x, y0, m, voll in ((-40., -38., 12, 1), (-34.5, -38., 6, 1), (37., -34., 7, 0)):
        for i in range(m):
            y = y0 + 5.2 * i
            if (i * 7 + int(x)) % 5 == 0:
                fuss(B, x, y, 0, .6, 'marmor', zu=True)
                continue
            z1 = 11.4 if voll and (i % 3) else r.uniform(4., 8.5)
            saeule(B, x, y, 0, z1, .6, 'granit', gekehlt=False, kap=voll and i % 3 == 1, bruch=0 if voll and i % 3 == 1 else .5)
    if st < 2:
        truemmer(B, -30, -36, 30, -28, 16, gross=1.4)
    p, h = zacken(B, (-46., -46.), (44., -46.), 1.1, (14, 6, 2)[st], .25 * fl)
    mauer(B, p, 2., h, 'kalk', -9.)


def venusroma(lib, aus):
    baue('temple-of-venus-and-roma', 'Tempio di Venere e Roma', 'Q430792', 41.890802, 12.489797, -67., lib, aus, 'ziegel guss granit rosa marmor kalk', venusroma_form, rechteck(-13, -27, 13, 13), [rechteck(-46, -47, 44, 14)], sicht=1800., atlas=(2048, 1024, 256), gross=3.)


# ---------- Trajansmärkte: das große Halbrund aus Ziegeln ----------
def maerkte_form(B):
    """Mittelpunkt des Halbrunds bei 0, die Front blickt nach -y (Südwesten) auf das Trajansforum"""
    N, st, r = B.N, B.st, B.r
    n = (26, 13, 6)[st]
    q = [(28. * math.cos(math.pi * i / n), 28. * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for i, (b, a) in enumerate(zip(q[1:], q)):  # innen liegt rechts, wenn man von b (links) nach a (rechts) geht
        L = math.dist(a, b)
        unten = [dict(u=L / 2, z=.2, b=L * .62, h=3.6, bogen='recht', fuell='dunkel', gewaende=None, tief=.5)] if (st == 0 and i % 2 == 0) or st == 1 else []
        N.wand(b, a, TIEF, 5.6, 'ziegel', unten, tiefe=.5, laibung='kalk')
        if unten:
            for u0, u1, z0, z1 in ((L * .19 - .3, L * .19, .1, 4.1), (L * .81, L * .81 + .3, .1, 4.1), (L * .19 - .3, L * .81 + .3, 3.8, 4.15)):
                B.kasten(b, a, u0, u1, z0, z1, 0, .1, 'kalk', ohne='u')
        ob = [dict(u=L / 2, z=7.2, b=min(1.5, L * .5), h=1.7, bogen='rund', fuell='dunkel', gewaende=None, tief=.7, fein=(8, 4, 3)[st])] if st < 2 else []
        N.wand(b, a, 5.6, 12.2, 'ziegel', ob, tiefe=.7, laibung='ziegel')
        B.profil([b, a], [(0, 5.3), (.35, 5.6), (.35, 5.85), (0, 5.9)], 'kalk', zu=False)
        if st == 0:  # Pilaster und Giebelchen aus Ziegeln
            B.kasten(b, a, -.28, .28, 6.2, 11., 0, .22, 'ziegel')
            B.kasten(b, a, -.36, .36, 10.6, 11., .0, .32, 'kalk')
            P = B.lage(b, a)
            if i % 2:
                N.flaeche([P(L * .1, 11.35, .24), P(L * .9, 11.35, .24), P(L / 2, 12.1, .24)], 'bogen')
                for s, (u0, z0, u1, z1) in enumerate(((L * .9, 11.35, L / 2, 12.1), (L / 2, 12.1, L * .1, 11.35))):
                    N.flaeche([P(u0, z0, .24), P(u0, z0, 0), P(u1, z1, 0), P(u1, z1, .24)], 'bogen')
        B.profil([b, a], [(0, 11.0), (.3, 11.15), (.32, 11.32), (0, 11.36)], 'kalk', zu=False)
        # Terrasse, zurückgesetztes drittes Geschoss
        f = 32.5 / 28
        c, d = (b[0] * f, b[1] * f), (a[0] * f, a[1] * f)
        N.flaeche([(*b, 12.2), (*a, 12.2), (*d, 12.2), (*c, 12.2)], 'guss')
        L2 = math.dist(c, d)
        t = [dict(u=L2 / 2, z=12.5, b=1.6, h=2.6, bogen='recht', fuell='dunkel', gewaende='kalk' if st == 0 else None, tief=.5)] if st < 2 and (i % 3 == 1 or st) else []
        N.wand(c, d, 12.1, 17.4, 'ziegel', t, tiefe=.5, laibung='ziegel')
        e, g = (b[0] * 1.45, b[1] * 1.45), (a[0] * 1.45, a[1] * 1.45)
        N.flaeche([(*c, 17.4), (*d, 17.4), (*g, 17.4), (*e, 17.4)], 'guss')
        N.flaeche([(*g, TIEF), (*g, 17.4), (*e, 17.4), (*e, TIEF)][::-1], 'ziegel')
    for s in (-1, 1):  # Stirnen des Halbrunds
        x0, x1 = sorted((s * 28., s * 40.6))
        a, b, L = (x0, 0.), (x1, 0.), x1 - x0
        ls = [dict(u=L * (i + .5) / 3, z=z, b=bb, h=hh, bogen='recht', fuell='dunkel', gewaende=None, tief=.7) for i in range(3) for z, bb, hh in ((.3, 2.9, 3.4), (6.3, 2.3, 2.7))] + [dict(u=L * (i + .5) / 4, z=13.4, b=1.3, h=1.9, bogen='rund', fuell='dunkel', gewaende=None, tief=.5, fein=(6, 3, 3)[st]) for i in range(4)] if st < 2 else []
        N.wand(a, b, TIEF, 17.4, 'ziegel', ls, tiefe=.7, laibung='ziegel')
        for z, d in ((5.3, .3), (11.4, .32), (17.1, .3)) if st < 2 else ():
            B.kasten(a, b, 0, L, z, z + .4, 0, d, 'kalk')
        if st == 0:
            for i in range(3):  # Ziegelstürze über den Läden
                B.kasten(a, b, L * (i + .5) / 3 - 1.75, L * (i + .5) / 3 + 1.75, 3.75, 4.3, 0, .06, 'bogen')
    # Obergeschosse dahinter: große Halle mit Strebebögen
    for x0, x1, y0, y1, h in ((-34., -6., 34., 47., 25.), (-6., 16., 36., 50., 21.5), (16., 30., 30., 42., 23.5)):
        ring = rechteck(x0, y0, x1, y1)
        for j, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
            L = math.dist(a, b)
            m = max(1, round(L / 4.2))
            ls = [dict(u=L * (i + .5) / m, z=z, b=1.5, h=1.5, bogen='rund', fuell='dunkel', gewaende=None, tief=.4, fein=(6, 3, 3)[st]) for i in range(m) for z in (18.6,) + ((22.,) if h > 24 else ())] if st < 2 else []
            N.wand(a, b, TIEF, h, 'ziegel', ls, tiefe=.4, laibung='ziegel')
        B.profil(ring, [(0, h - .3), (.3, h - .1), (.3, h + .1), (0, h + .15)], 'kalk')
        deckel(N, ring, h + .12, 'guss')
    # Torre delle Milizie dahinter auf dem Hang: glatter Unterbau, darüber schmaler mit Ecklisenen, Krone abgebrochen
    for k, (h0, h1, bx, by) in enumerate(((TIEF, 41., 5.3, 4.8), (41., 53., 4.2, 3.8))):
        ring = rechteck(31. - bx, 75. - by, 31. + bx, 75. + by)
        for j, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
            L = math.dist(a, b)
            ls = [dict(u=L * u, z=z, b=.9, h=1.5, bogen='recht', fuell='dunkel', gewaende=None, tief=.4) for u, z in (((.5, 27.), (.5, 35.)) if not k else ((.35, 46.), (.65, 46.)))] if st < 2 else []
            N.wand(a, b, h0, h1, 'ziegel', ls, tiefe=.4, laibung='ziegel')
            if st < 2 and k:
                for u in (.45, L / 2, L - .45):
                    B.kasten(a, b, u - .45, u + .45, 41.2, 52., 0, .3, 'ziegel')
                for i in range(4):  # Zinnenreste
                    u, h = L * (i + .5) / 4, r.uniform(.5, 1.9)
                    B.kasten(a, b, u - L * .085, u + L * .085, 53., 53. + h, -.9, 0, 'ziegel')
        if not k:
            B.profil(ring, [(0, 40.4), (.35, 40.8), (.35, 41.05), (0, 41.1)], 'kalk')
        deckel(N, ring, h1, 'guss')


def maerkte(lib, aus):
    w = welt(41.895656, 12.486118, 48.)
    lon, lat = w(10.6, -37.)
    baue('trajan-s-market', 'Mercati di Traiano', 'Q478642', lat, lon, 48., lib, aus, 'ziegel bogen kalk guss dunkel', maerkte_form,
         [(-41, 0), (-28, 0)] + [(28 * math.cos(math.pi * (1 - i / 10)), 28 * math.sin(math.pi * (1 - i / 10))) for i in range(1, 10)] + [(28, 0), (41, 0), (38, 20), (30, 42), (16, 50), (-6, 50), (-34, 47), (-38, 20)], sicht=1800., atlas=(2048, 1024, 256), gross=3.)


# ---------- Tempel des Saturn: acht ionische Säulen auf hohem Unterbau ----------
def saturn_form(B):
    N, st, r = B.N, B.st, B.r
    podium(B, rechteck(-12.4, 5., 12.4, 17.), 4.5, 'kalk', 'guss', 'kalk')
    p, h = zacken(B, (-11., 4.), (-11., -16.), 3.4, (8, 4, 2)[st], .5 if st < 2 else 0, 1.8)
    mauer(B, p, 2.4, h, 'guss')
    p, h = zacken(B, (11., 4.), (11., -16.), 3.0, (8, 4, 2)[st], .5 if st < 2 else 0, 1.4)
    mauer(B, p, 2.4, h, 'guss')
    zk = 4.5 + 12.2
    orte = [(-10.75 + 4.3 * i, 15.4) for i in range(6)] + [(-10.75, 11.), (10.75, 11.)]
    for i, (x, y) in enumerate(orte):
        z = fuss(B, x, y, 4.5, .72, 'marmor')
        schaft(B, x, y, z, zk - .8, .72, .62, 'rosa' if i > 5 else 'granit', False)
        ionisch(B, x, y, zk - .8, .62, .8, 'marmor')
    balken(B, -11.4, 14.7, 11.4, 16.1, zk, 2.6, .75, 'marmor', schrift=2)
    for s in (-1, 1):
        x0, x1 = sorted((s * 11.4, s * 10.1))
        balken(B, x0, 10.3, x1, 14.7, zk, 1.7, .1, 'marmor', sims=False)
    p, h = zacken(B, (5.6, 15.3), (-1.4, 15.3), zk + 5.2, (6, 3, 2)[st], .5 if st < 2 else 0, zk + 3.6)
    mauer(B, p, 1.0, h, 'ziegel', zk + 2.5)


def saturn(lib, aus):
    baue('temple-of-saturn', 'Tempio di Saturno', 'Q746721', 41.892403, 12.484087, 35., lib, aus, 'marmor kalk guss granit rosa ziegel schrift', saturn_form, rechteck(-12.8, -17.5, 12.8, 17.5))


# ---------- Tempel des Castor und Pollux: drei Säulen mit hohem Gebälkrest ----------
def drei(B, x, y0, schritt, z0, z1, rr, hoch, quer=False):
    """Drei Säulen in einer Reihe entlang y mit abgetrepptem Gebälkrest"""
    for i in range(3):
        saeule(B, x, y0 + schritt * i, z0, z1, rr, 'marmor')
    a, b = y0 - rr * .5, y0 + 2 * schritt + rr * .5
    balken(B, x - rr * .9, a, x + rr * .9, b, z1, hoch * .32, .08, 'marmor', sims=False)
    N = B.N
    for k, (z, h, v, e) in enumerate(((.32, .24, .1, .8), (.56, .16, .35, .7), (.72, .28, .2, 1.4))):
        N.quader(x - rr * .9 - v, a + e, z1 + hoch * z, x + rr * .9 + v, b - e * 1.1, z1 + hoch * (z + h), 'marmor')


def castor_form(B):
    N, st, r = B.N, B.st, B.r
    podium(B, [(-14., -20.), (16.5, -20.), (17., 14.), (12., 20.), (-13., 19.)], 5.6, 'guss', 'guss')
    N.quader(13.6, -3.4, 4., 17.2, 6.6, 6., 'kalk', ohne='u')
    drei(B, 15.4, -2.1, 3.75, 6., 6. + 14.8, .74, 3.75)
    if st < 2:
        truemmer(B, -11, -17, 11, 16, 12)
        for m in ((-14., -20., 16., -20.), (-13., 19., 12., 20.)):
            for i in range(4):
                t = (i + r.random()) / 4
                brocken(B, m[0] + (m[2] - m[0]) * t, m[1] + (m[3] - m[1]) * t, 0, 3., 2.4, 2., r.uniform(0, 90), 'guss', .3)


def castor(lib, aus):
    baue('temple-of-castor-and-pollux', 'Tempio dei Dioscuri', 'Q380530', 41.891679, 12.48563, 24., lib, aus, 'marmor kalk guss', castor_form, [(-14., -20.), (17., -20.), (17.4, 14.), (12., 20.), (-13., 19.)])


def vespasian_form(B):
    N, st, r = B.N, B.st, B.r
    podium(B, rechteck(-10., -8., 11., 8.), 3., 'guss', 'guss')
    z0, z1 = 3.3, 3.3 + 15.2
    N.quader(6., -7.8, TIEF, 11.2, 1., z0, 'kalk', ohne='u')
    for x, y in ((9.6, -6.4), (9.6, -2.2), (5.4, -6.4)):
        saeule(B, x, y, z0, z1, .78, 'marmor')
    balken(B, 8.8, -7.2, 10.4, -1.5, z1, 4., .9, 'marmor')
    balken(B, 4.7, -7.2, 8.8, -5.7, z1, 4., .9, 'marmor')
    if st < 2:
        truemmer(B, -9, -7, 4, 7, 9)


def vespasian(lib, aus):
    baue('temple-of-vespasian-and-titus', 'Tempio di Vespasiano', 'Q731284', 41.892731, 12.483921, -67., lib, aus, 'marmor kalk guss', vespasian_form, rechteck(-10.2, -8.2, 11.4, 8.2))


def phokas_form(B):
    N, st = B.N, B.st
    for i in range((9, 4, 1)[st]):
        n = (9, 4, 1)[st]
        a = 5.4 - 3.6 * i / n
        N.quader(-a, -a, 3.2 * i / n if i else TIEF, a, a, 3.2 * (i + 1) / n, 'ziegel' if i < n // 2 else 'kalk', ohne='u')
    N.quader(-1.35, -1.35, 3.2, 1.35, 1.35, 6.3, 'marmor', ohne='u')
    B.profil(rechteck(-1.35, -1.35, 1.35, 1.35), [(0, 5.8), (.25, 6.0), (.28, 6.3), (0, 6.32)], 'marmor')
    saeule(B, 0, 0, 6.3, 6.3 + 13.6, .70, 'marmor')
    N.quader(-.95, -.95, 19.9, .95, .95, 20.7, 'marmor')


def phokas(lib, aus):
    baue('column-of-phocas', 'Colonna di Foca', 'Q369075', 41.892445, 12.484848, 23., lib, aus, 'marmor kalk ziegel', phokas_form, rechteck(-5.4, -5.4, 5.4, 5.4), atlas=(512, 256, 128))


# ---------- Triumphbögen: Septimius Severus (drei Durchgänge), Titus (einer) ----------
def triumph(B, W, T, boegen, saeulen, zp, zk, zg, zo, rr, vor, schrift, bild):
    """W x T: Grundriss; boegen: [(x, breit, Kämpferhöhe)]; saeulen: x der vorgestellten Säulen; zp Sockel, zk Kapitell, zg Gebälk, zo Attika oben"""
    N, st = B.N, B.st
    w, t = W / 2, T / 2
    fein = (14, 7, 4)[st]
    for s in (1, -1):
        a, b = (-w * s, -t * s), (w * s, -t * s)
        ls = [dict(u=w + x * s, z=0, b=br, h=h, bogen='rund', fuell=None, gewaende=None, tief=t, fein=fein) for x, br, h in boegen]
        N.wand(a, b, TIEF, zg, 'kalk', ls, tiefe=t, laibung='kalk', plan=B.M.plan((0, -s, 0)), fein=fein)
        P = B.lage(a, b)
        if st < 2:
            for x, br, h in boegen:
                B.bogenring(P, w + x * s, h, br / 2, br / 2 + br * .11, 0, .12, 'kalk', n=fein, innen='kalk', aussen=st == 0)
                B.kasten(a, b, w + x * s - .3, w + x * s + .3, h + br / 2 - .05, h + br / 2 + br * .11 + .35, 0, .4, 'kalk')
                for e in (-1, 1):
                    u0, u1 = sorted((w + x * s + e * (br / 2 - .14), w + x * s + e * (br / 2 + .5)))
                    B.kasten(a, b, u0, u1, h - .45, h, -t, .16, 'kalk')
        for x in saeulen:
            u = w + x * s
            B.kasten(a, b, u - rr * 1.7, u + rr * 1.7, TIEF, zp, 0, vor + rr * .9, 'kalk', ohne='u')
            if st == 0:
                B.kasten(a, b, u - rr * 1.95, u + rr * 1.95, zp - .35, zp, 0, vor + rr * 1.15, 'kalk')
                B.kasten(a, b, u - rr * 1.95, u + rr * 1.95, 0, .45, 0, vor + rr * 1.15, 'kalk', ohne='u')
            x_, y_, _ = P(u, 0, vor * .62)
            saeule(B, x_, y_, zp, zk, rr, 'marmor', stein='kalk')
            balk = rechteck(*[f(p, q) for f in (min, max) for p, q in zip(P(u - rr * 1.25, 0, -.1)[:2], P(u + rr * 1.25, 0, vor)[:2])])
            B.profil(balk, [(0, zk), (.08, zk + (zg - zk) * .33), (.02, zk + (zg - zk) * .35), (.02, zk + (zg - zk) * .62), (.45, zk + (zg - zk) * .8), (.5, zg), (0, zg + .02)], 'kalk')
            deckel(N, balk, zg + .01, 'kalk')
            deckel(N, balk, zk, 'kalk', True)
        if st < 2:  # glatte Bildfelder: Siegesgöttinnen in den Zwickeln, Friese und Bilder über den Seitentoren, Sockel
            for x, br, h in boegen:
                u, r = w + x * s, br * .61 + .01
                x1, z1 = (min(abs(c) for c in saeulen) - rr * 1.3, zk - .28) if x == 0 else (2.15, 7.33)
                for e in (-1, 1):
                    ww = [q for q in (math.radians(12 + 8 * i) for i in range(10)) if r * math.cos(q) < x1 and h + r * math.sin(q) < z1]
                    bg = [(u + e * r * math.cos(q), h + r * math.sin(q)) for q in ww]
                    for p, q in zip(bg, bg[1:]):
                        g, mi = br * .58, (u + e * r * .82, h + r * .82)
                        friesfeld(N, P, [(u + e * x1, z1), p, q][::-e], .02, 3 if e > 0 else 1, g, mi[1] - g * .5, mi[0], .385 if e > 0 else .24, e * 52., mi)
                if x:
                    a_ = Q_ = P(0, 0, 0)[0] * .013 + x * .07
                    friesband(N, P, u - 2.2, u + 2.2, 7.5, 8.3, .02, 2, a_)
                    for k in range(4):  # Belagerungen in vier Streifen übereinander
                        friesband(N, P, u - 2.2, u + 2.2, 8.5 + .975 * k, 9.475 + .975 * k, .02, (k + (x > 0)) % 4, a_ + .3 * k)
            if len(boegen) == 1:  # Titusbogen: Triumphzug an den Innenwänden des Durchgangs
                q = boegen[0][1] / 2 - .02
                a_, b_ = ((q, t), (q, -t)) if s > 0 else ((-q, -t), (-q, t))
                Q = B.lage(a_, b_)
                friesband(N, Q, .45, T - .45, 2.5, 4.7, .01, 0 if s > 0 else 2, .2)
                for u0, u1, z0, z1 in ((.3, T - .3, 2.35, 2.5), (.3, T - .3, 4.7, 4.85), (.3, .45, 2.5, 4.7), (T - .45, T - .3, 2.5, 4.7)):
                    B.kasten(a_, b_, u0, u1, z0, z1, 0, .08, 'kalk')
        # Inschrift über die Breite der Attika
        zs = zg + (zo - zg) * .2, zo - (zo - zg) * .2
        if st < 2:
            N.flaeche([P(w - schrift, zs[0], .02), P(w + schrift, zs[0], .02), P(w + schrift, zs[1], .02), P(w - schrift, zs[1], .02)], 'schrift', uv=[bild(0, 0), bild(1, 0), bild(1, 1), bild(0, 1)])
            for u0, u1, z0, z1 in ((w - schrift - .2, w + schrift + .2, zs[0] - .2, zs[0]), (w - schrift - .2, w + schrift + .2, zs[1], zs[1] + .2), (w - schrift - .2, w - schrift, zs[0], zs[1]), (w + schrift, w + schrift + .2, zs[0], zs[1])):
                B.kasten(a, b, u0, u1, z0, z1, 0, .1, 'kalk')
    q = rechteck(-w, -t, w, t)
    for i, (a, b) in enumerate(zip(q, q[1:] + q[:1])):
        n = [(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)][i]
        N.flaeche([(*a, zg), (*b, zg), (*b, zo), (*a, zo)], 'kalk', plan=B.M.plan(n))
        if i % 2:
            N.flaeche([(*a, TIEF), (*b, TIEF), (*b, zg), (*a, zg)], 'kalk', plan=B.M.plan(n))
    B.profil(q, [(0, zk), (.08, zk + (zg - zk) * .33), (.02, zk + (zg - zk) * .35), (.02, zk + (zg - zk) * .62), (.45, zk + (zg - zk) * .8), (.5, zg), (0, zg + .02)] if st < 2 else [(0, zk), (.4, zg), (0, zg + .02)], 'kalk')
    B.profil(q, [(0, zo - .7), (.12, zo - .6), (.4, zo - .3), (.45, zo), (0, zo + .04)] if st < 2 else [(0, zo - .6), (.4, zo), (0, zo + .04)], 'kalk')
    deckel(N, q, zo + .03, 'kalk')
    if boegen and st == 0 and len(boegen) == 3:
        for s in (1, -1):  # große Relieffelder über den Seitentoren
            a, b = (-w * s, -t * s), (w * s, -t * s)
            for x in (boegen[0][0], boegen[2][0]):
                for z0, z1 in ((7.35, 7.5), (8.3, 8.5), (12.4, 12.6)):
                    B.kasten(a, b, w + x * s - 2.2, w + x * s + 2.2, z0, z1, 0, .18, 'kalk')


def severus(lib, aus):
    baue('arch-of-septimius-severus-roman-forum', 'Arco di Settimio Severo', 'Q162353', 41.892834, 12.484739, -53.6, lib, aus, 'marmor kalk schrift fries',
         lambda B: triumph(B, 23.2, 7.6, [(-7.6, 3., 4.9), (0, 6.8, 8.6), (7.6, 3., 4.9)], (-10.6, -4.65, 4.65, 10.6), 4.2, 12.7, 14.9, 20.9, .5, 1.5, 9.8, feld(0, 0, 1024, 190)), rechteck(-11.8, -5.6, 11.8, 5.6))


def titus(lib, aus):
    baue('arch-of-titus', 'Arco di Tito', 'Q723887', 41.890672, 12.488584, 113., lib, aus, 'marmor kalk schrift fries',
         lambda B: triumph(B, 13.5, 4.75, [(0, 5.36, 5.6)], (-5.9, -3.45, 3.45, 5.9), 2.6, 9.0, 10.9, 15.4, .33, .75, 3.6, feld(0, 200, 512, 192)), rechteck(-6.9, -3.4, 6.9, 3.4))


ALLE = dict(maxentius=maxentius, venusgenetrix=venusgenetrix, augustus=augustus, ulpia=ulpia, nerva=nerva, venusroma=venusroma, maerkte=maerkte, saturn=saturn, castor=castor, vespasian=vespasian, phokas=phokas, severus=severus, titus=titus)

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
