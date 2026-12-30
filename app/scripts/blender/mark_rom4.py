# Wahrzeichen Rom, vierter Teil: pantheon (Vorhalle mit 16 Granitsäulen, Zwischenbau, Rotunde aus Ziegeln, Stufenkuppel mit Auge).
# Achsen: y zur Piazza della Rotonda (etwa Norden), x nach Westen gesehen vom Platz links, z hoch; 0 = Pflaster des Platzes. Ursprung = Mitte der Rotunde. Wände a -> b so, dass außen rechts liegt.
# Aufruf: blender -b --factory-startup -P mark_rom4.py -- <Texturensammlung> <Ausgabeordner> [pantheon]
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bau import welt  # noqa: E402
from mark_rom2 import deckel, rechteck, rund  # noqa: E402
from mark_teile_sued import MalS, Teile, feld  # noqa: E402

A, YF, YW = 4.52, 48.0, 34.2  # Säulenabstand, Achse der vorderen Reihe, Rückwand der Vorhalle
Z0, ZK, ZA, ZF, ZG = .28, 14.42, 15.55, 16.95, 17.85  # Boden, Oberkante Säulen, Architrav, Fries, Gesims
XS = 3.5 * A
XA, YA = XS + .68, YF + .68  # Außenkante des Gebälks
KRAG, NEIG = 1.42, .345
BX, BY, BZ = 17.3, 21., 30.6  # Zwischenbau
RR = 27.75
SCHRIFT = [feld(0, y, 1024, 124) for y in (40, 190)]


def zeig(N, q, hin, mat, **kw):
    """Fläche so herum anlegen, dass sie in die Richtung hin blickt"""
    n = [0., 0., 0.]
    for (x0, y0, z0), (x1, y1, z1) in zip(q, q[1:] + q[:1]):
        n[0] += (y0 - y1) * (z0 + z1)
        n[1] += (z0 - z1) * (x0 + x1)
        n[2] += (x0 - x1) * (y0 + y1)
    N.flaeche(q if sum(a * b for a, b in zip(n, hin)) > 0 else q[::-1], mat, **kw)


def korinth(B, x, y, z, r, h, mat):
    """Korinthisches Kapitell: Kelch, zwei Kränze überfallender Akanthusblätter, Eckvoluten, eingezogene Deckplatte"""
    N, st = B.N, B.st
    m = N.marke()
    if st:
        N.dreh([(r, 0), (r * 1.05, h * .5), (r * 1.45, h * .86), (r * 1.5, h)], mat, n=(0, 6, 4)[st], zu=False)
        N.schiebe(x, y, z, ab=m)
        return
    N.dreh([(r * .98, 0), (r * 1.12, .03 * h), (r * .92, .07 * h), (r * .92, h * .55), (r * 1.2, h * .84)], mat, n=10, zu=False)
    for kranz, (zb, hb, n, w0) in enumerate(((.05, .36, 8, 22.5), (.08, .62, 8, 0.))):
        for i in range(n):
            w = math.radians(w0 + 360 * i / n)
            c, s = math.cos(w), math.sin(w)
            Q = lambda q, v, t: (c * v - s * q, s * v + c * q, t * h)
            b = r * (.36, .33)[kranz]
            # gelappter Rand, erhabene Mittelrippe, überfallende Spitze: (halbe Breite, Abstand, Höhe)
            l = [(.60, .98, 0.), (1., 1.04, .28), (.62, 1.08, .40), (.98, 1.15, .64), (.60, 1.22, .78), (.78, 1.38, 1.), (.24, 1.58, .84)]
            l = [(b * f, r * v, zb + hb * h_) for f, v, h_ in l]
            for k, ((b0, v0, t0), (b1, v1, t1)) in enumerate(zip(l, l[1:])):
                m0, m1 = v0 + r * .15, v1 + r * (.15 if k < 4 else .08 if k < 5 else .02)
                a, b_, c_, d, o, u = Q(-b0, v0, t0), Q(b0, v0, t0), Q(b1, v1, t1), Q(-b1, v1, t1), Q(0, m1, t1), Q(0, m0, t0)
                for q in ([a, u, o], [a, o, d], [u, b_, c_], [u, c_, o]):  # Dreiecke: Vorder- und Rückseite gleich zerlegt
                    N.flaeche(q, mat)
                    if k > 1:
                        N.flaeche(q[::-1], mat)
    for i in range(4):  # Voluten unter den Ecken
        w = math.radians(45 + 90 * i)
        c, s = math.cos(w), math.sin(w)
        Q = lambda q, v, t: (c * v - s * q, s * v + c * q, t * h)
        b = r * .16
        l = [(r * 1.02, .52), (r * 1.30, .74), (r * 1.66, .84), (r * 1.70, .74), (r * 1.52, .70)]
        for (v0, t0), (v1, t1) in zip(l, l[1:]):
            zeig(N, [Q(-b, v0, t0), Q(b, v0, t0), Q(b, v1, t1), Q(-b, v1, t1)], (c, s, -.4), mat)
        for (v0, t0), (v1, t1) in zip(l[1:3], l[2:4]):  # Wangen der Volute
            for d in (-1, 1):
                zeig(N, [Q(d * b, v0, t0), Q(d * b, v1, t1), Q(d * b, l[4][0], l[4][1])], (-s * d, c * d, 0), mat)
    o, e = r * 1.62, r * 1.34  # Deckplatte mit eingezogenen Seiten
    ring = [(e, 0), (o, o * .86), (o * .86, o), (0, e), (-o * .86, o), (-o, o * .86), (-e, 0), (-o, -o * .86), (-o * .86, -o), (0, -e), (o * .86, -o), (o, -o * .86)]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        N.flaeche([(*p, h * .86), (*q, h * .86), (*q, h), (*p, h)], mat)
        N.flaeche([(*q, h * .86), (*p, h * .86), (0, 0, h * .86)], mat)
        N.flaeche([(*p, h), (*q, h), (0, 0, h)], mat)
    N.schiebe(x, y, z, ab=m)


def saeulen(B):
    N, st = B.N, B.st
    n = (20, 9, 5)[st]
    orte = [(i, 0) for i in range(8)] + [(i, k) for k in (1, 2) for i in (0, 2, 5, 7)]
    for i, k in orte:
        x, y = (i - 3.5) * A, YF - 4.6 * k
        mat = 'rosa' if k or i == 7 else 'grau'  # vordere Reihe grau; die östliche Ecke ist ein späterer Ersatz in rotem Granit
        N.dreh([(.68, Z0 + .62), (.735, Z0 + .8), (.725, Z0 + 5.), (.64, ZK - 1.72)] if st < 2 else [(.74, Z0), (.64, ZK - 1.6)], mat, n=n, mitte=(x, y), zu=False)
        if st < 2:
            N.quader(x - 1.02, y - 1.02, Z0, x + 1.02, y + 1.02, Z0 + .26, 'marmor', ohne='u')
            N.dreh([(1.0, Z0 + .26), (1.04, Z0 + .36), (.98, Z0 + .46), (.82, Z0 + .50), (.86, Z0 + .58), (.74, Z0 + .66)] if st == 0 else [(1.0, Z0 + .26), (.74, Z0 + .66)], 'marmor', n=n, mitte=(x, y), zu=False)
        korinth(B, x, y, ZK - 1.72, .65, 1.72, 'marmor')


def konsolen(B, a, b, z, v0, v1, schritt=.92, hoch=.34):
    """Kragsteine unter der Hängeplatte"""
    L = math.dist(a, b)
    n = max(1, round(L / schritt))
    for i in range(n):
        u = L * (i + .5) / n
        B.kasten(a, b, u - .19, u + .19, z - hoch, z, v0, v1, 'marmor', ohne='o')


def gebaelk(B):
    N, st = B.N, B.st
    ring = [(XA, YW), (XA, YA), (-XA, YA), (-XA, YW)]
    if st == 2:
        B.profil(ring, [(0, ZK), (0, ZF), (KRAG, ZG - .3), (KRAG, ZG), (0, ZG)], 'marmor', zu=False)
    else:
        B.profil(ring, [(0, ZK), (0, ZK + .30), (.05, ZK + .31), (.05, ZK + .66), (.10, ZK + .67), (.10, ZA - .16), (.24, ZA), (.02, ZA + .03), (.02, ZF - .12), (.16, ZF), (.34, ZF + .16), (.36, ZF + .50), (KRAG - .06, ZF + .54), (KRAG, ZG - .06), (KRAG, ZG), (-.3, ZG + .03)]
                 if st == 0 else [(0, ZK), (.10, ZA - .1), (.24, ZA), (.02, ZA + .03), (.02, ZF - .1), (.34, ZF + .16), (.36, ZF + .5), (KRAG, ZF + .56), (KRAG, ZG), (-.3, ZG + .03)], 'marmor', zu=False)
    # Schrift auf dem Fries
    P = B.lage((XA, YA), (-XA, YA))
    for k, f in enumerate(SCHRIFT):
        u0 = XA - 11.2 + 11.2 * k
        N.flaeche([P(u0, ZA + .05, .05), P(u0 + 11.2, ZA + .05, .05), P(u0 + 11.2, ZF - .13, .05), P(u0, ZF - .13, .05)], 'schrift', uv=[f(0, 0), f(1, 0), f(1, 1), f(0, 1)], plan=B.M.plan((0, 1, 0)))
    if st == 2:
        return
    if st == 0:
        for a, b in zip(ring, ring[1:]):
            konsolen(B, a, b, ZF + .54, .34, KRAG - .22)
    # Balken innen: über den vorderen Säulen und über den vier Säulenreihen nach hinten
    N.quader(-XA + 1.3, YF - .66, ZK, XA - 1.3, YF + .1, ZG - .9, 'marmor', ohne='on')
    N.flaeche([(XA, YF - .66, ZK), (-XA, YF - .66, ZK), (-XA, YA, ZK), (XA, YA, ZK)], 'marmor')
    for i in (0, 2, 5, 7):
        x = (i - 3.5) * A
        N.quader(x - .64, YW, ZK, x + .64, YF - .6, ZA + .5 if i in (2, 5) else ZG - .1, 'marmor', ohne='ns')
    # offener Dachstuhl im Dunkeln
    dach = lambda x: ZG + (XA + KRAG - abs(x)) * NEIG - .5
    for x0, x1 in ((XA, 0), (0, -XA)):
        N.flaeche([(x0, YA - .4, dach(x0)), (x0, YW, dach(x0)), (x1, YW, dach(x1)), (x1, YA - .4, dach(x1))], 'dunkel')
    zeig(N, [(XA, YA - .7, ZG - .9), (-XA, YA - .7, ZG - .9), (-XA, YA - .7, ZG), (0, YA - .7, dach(0)), (XA, YA - .7, ZG)], (0, -1, 0), 'dunkel')
    if st == 0:
        for y in (YF - 3.2, YF - 6.4, YF - 9.6):
            N.quader(-XA + 1.2, y - .16, ZA + .6, XA - 1.2, y + .16, ZA + .95, 'balken')


def giebel(B):
    """Giebeldreieck mit den Dübellöchern des verlorenen Bronzeschmucks, Schräggesims mit Kragsteinen, Dach"""
    N, st, r = B.N, B.st, random.Random(5)
    hw = XA + KRAG
    zf = lambda x: ZG + (hw - abs(x)) * NEIG  # Oberkante des Schräggesimses
    vf = YA - .10
    N.flaeche([(hw - 1.9, vf, ZG), (0, vf, zf(0) - .65), (-hw + 1.9, vf, ZG)][::-1], 'giebel', plan=B.M.plan((0, 1, 0)))
    if st == 0:
        n = 0
        while n < 130:
            x, z = r.uniform(-14.4, 14.4), r.uniform(ZG + .2, ZG + 5.4)
            if z > zf(x) - 1.15:
                continue
            s = r.uniform(.045, .085)
            N.flaeche([(x + s, vf + .012, z - s), (x - s, vf + .012, z - s), (x - s, vf + .012, z + s), (x + s, vf + .012, z + s)], 'loch')
            n += 1
    c, s = 1 / math.hypot(1, NEIG), NEIG / math.hypot(1, NEIG)
    for e in (1, -1):  # Schräggesims je Seite: Querschnitt senkrecht zur Neigung, Tiefe nach vorn
        prof = [(-.85, 0), (-.72, .22), (-.42, .30), (-.36, KRAG - .06), (-.10, KRAG), (0, KRAG)] if st == 0 else [(-.8, 0), (-.40, .3), (-.36, KRAG), (0, KRAG)] if st == 1 else [(-.4, 0), (-.4, KRAG), (0, KRAG)]
        for (h0, v0), (h1, v1) in zip(prof, prof[1:]):
            xs = lambda h: hw + h / c / NEIG  # hier trifft die Leiste auf das waagrechte Gesims
            q = [(e * xs(h0), vf + v0, ZG), (0, vf + v0, zf(0) + h0 / c), (0, vf + v1, zf(0) + h1 / c), (e * xs(h1), vf + v1, ZG)]
            zeig(N, q, (0, .3 if h1 > -.05 and v0 == v1 else 1, -.5 if v1 > v0 else 1), 'marmor')
        if st == 0:
            L = hw / c
            n = round(L / .95)
            for i in range(1, n):
                l = L * (i + .5) / n
                x, z = e * (hw - l * c), ZG + l * s
                if l < 2.2:
                    continue
                d, o, u = .19, -.38 / c, -.72 / c
                pts = [(x + k * d, z + h - k * d * NEIG * e) for k, h in ((-1, u), (1, u), (1, o), (-1, o))]
                v, w = vf + .24, vf + KRAG - .22
                zeig(N, [(px, w, pz) for px, pz in pts], (0, 1, 0), 'marmor')
                for k, hin in ((0, (0, 0, -1)), (1, (1, 0, 0)), (3, (-1, 0, 0))):
                    (x0, za), (x1, zb) = pts[k], pts[(k + 1) % 4]
                    zeig(N, [(x0, v, za), (x0, w, za), (x1, w, zb), (x1, v, zb)], hin, 'marmor')
        m = 4 if st == 0 else 1  # Dachfläche
        for i in range(m):
            y0, y1 = YA + KRAG - .1 - (YA + KRAG - .1 - YW) * i / m, YA + KRAG - .1 - (YA + KRAG - .1 - YW) * (i + 1) / m
            q = [(e * hw, y0, zf(hw)), (0, y0, zf(0)), (0, y1, zf(0)), (e * hw, y1, zf(hw))]
            l = hw / c / 2.2
            N.flaeche(q if e > 0 else q[::-1], 'dach', uv=[(y0 / 2.2, 0), (y0 / 2.2, l), (y1 / 2.2, l), (y1 / 2.2, 0)] if e > 0 else [(y1 / 2.2, 0), (y1 / 2.2, l), (y0 / 2.2, l), (y0 / 2.2, 0)])


def halle(B):
    """Boden, Rückwand mit zwei Nischen und dem Gang zur Bronzetür"""
    N, st = B.N, B.st
    N.quader(-XS - 1.6, YW - 6.4, -.5, XS + 1.6, YF + 1.75, Z0, 'boden', ohne='u')
    if st < 2:
        N.quader(-XS - 2., YW, -.5, XS + 2., YF + 2.15, Z0 / 2, 'marmor', ohne='u')
    a, b = (BX, YW), (-BX, YW)
    P = B.lage(a, b)
    g = 3.55
    zt = ZK + 1.2
    if st == 2:
        N.flaeche([P(BX - g, 0, .05), P(BX + g, 0, .05), P(BX + g, 12.6, .05), P(BX - g, 12.6, .05)], 'dunkel')
        for u in (BX - 9.2, BX + 9.2):
            N.flaeche([P(u - 2.6, Z0, .05), P(u + 2.6, Z0, .05), P(u + 2.6, 9.6, .05), P(u - 2.6, 9.6, .05)], 'dunkel')
        return
    N.wand(a, b, 0, zt, 'marmor', [dict(u=BX, z=0, b=2 * g, h=12.7, bogen='recht', fuell=None, tief=6.4), *[dict(u=BX + d * 9.2, z=Z0, b=5.6, h=8.2, bogen='rund', fuell=None, tief=.3, fein=(8, 4)[st]) for d in (-1, 1)]], plan=B.M.plan((0, 1, 0)))
    for d in (-1, 1):  # halbrunde Nischen
        n, r, u = (8, 4)[st], 2.8, BX + d * 9.2
        k = [(u - r * math.cos(math.pi * i / n), -.3 - r * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for (u0, v0), (u1, v1) in zip(k, k[1:]):
            N.flaeche([P(u0, Z0, v0), P(u1, Z0, v1), P(u1, 8.48, v1), P(u0, 8.48, v0)], 'ziegel')
        m = (4, 2)[st]
        for j in range(m):  # Viertelkugel
            w0, w1 = math.pi / 2 * j / m, math.pi / 2 * (j + 1) / m
            for (u0, v0), (u1, v1) in zip(k, k[1:]):
                K = lambda uu, vv, w: P(u + (uu - u) * math.cos(w), 8.48 + r * math.sin(w), -.3 + (vv + .3) * math.cos(w))
                N.flaeche([K(u0, v0, w0), K(u1, v1, w0), K(u1, v1, w1), K(u0, v0, w1)], 'ziegel')
    # Gang: Wandpfeiler, Bronzetür mit Oberlicht
    y = YW - 6.4
    N.flaeche([(g, y, 0), (-g, y, 0), (-g, y, 12.7), (g, y, 12.7)], 'marmor')
    N.quader(-2.75, y, Z0, 2.75, y + .35, 11.9, 'marmor', ohne='un')
    N.flaeche([(2.75, y + .35, Z0), (2.2, y + .35, Z0), (2.2, y + .35, 11.3), (-2.2, y + .35, 11.3), (-2.2, y + .35, Z0), (-2.75, y + .35, Z0), (-2.75, y + .35, 11.9), (2.75, y + .35, 11.9)], 'marmor')
    N.flaeche([(2.2, y + .36, Z0), (-2.2, y + .36, Z0), (-2.2, y + .36, 11.3), (2.2, y + .36, 11.3)], 'dunkel')
    if st == 0:
        for x0, x1 in ((.04, 1.75), (-1.75, -.04)):
            N.quader(x0, y + .36, Z0, x1, y + .5, 7.6, 'bronze', ohne='un')
            for zz0, zz1 in ((.7, 2.2), (2.5, 4.6), (4.9, 7.2)):
                N.quader(x0 + .25, y + .5, zz0, x1 - .25, y + .56, zz1, 'bronze', ohne='un')
                N.flaeche([(x1 - .25, y + .56, zz0), (x0 + .25, y + .56, zz0), (x0 + .25, y + .56, zz1), (x1 - .25, y + .56, zz1)], 'bronze')
            N.flaeche([(x1, y + .5, Z0), (x0, y + .5, Z0), (x0, y + .5, 7.6), (x1, y + .5, 7.6)], 'bronze')
        N.quader(-2.2, y + .36, 7.6, 2.2, y + .55, 8.0, 'bronze', ohne='n')
        N.flaeche([(2.2, y + .55, 7.6), (-2.2, y + .55, 7.6), (-2.2, y + .55, 8.), (2.2, y + .55, 8.)], 'bronze')
        for i in range(7):
            x = -1.95 + .65 * i
            N.quader(x - .05, y + .36, 8., x + .05, y + .46, 11.3, 'bronze', ohne='uo')
    for x in (g + .75, 7.0 - .55, XS - 1.1 + .55):  # Wandpfeiler der Rückwand
        for d in (-1, 1):
            u = BX - d * x
            w = .66 if x < 16 else .7
            B.kasten(a, b, u - w, u + w, Z0, ZK - 1.72, 0, .32, 'marmor', ohne='uo')
            B.kasten(a, b, u - w * 1.15, u + w * 1.15, Z0, Z0 + .6, 0, .44, 'marmor', ohne='u')
            B.kasten(a, b, u - w * 1.05, u + w * 1.05, ZK - 1.72, ZK - .25, 0, .42, 'marmor', ohne='o')
            B.kasten(a, b, u - w * 1.45, u + w * 1.45, ZK - .25, ZK, 0, .72, 'marmor', ohne='o')


def bloc(B):
    """Zwischenbau aus Ziegeln und die Rotunde mit drei Gesimsen, Entlastungsbögen, Stufen und Bleikuppel"""
    N, st = B.N, B.st
    for a, b in (((BX, BY), (BX, YW)), ((BX, YW), (-BX, YW)), ((-BX, YW), (-BX, BY))):
        vorn = a[1] == b[1]
        z0 = ZK + 1.2 if vorn else -.5
        N.flaeche([(*a, z0), (*b, z0), (*b, BZ - .9), (*a, BZ - .9)], 'ziegel', plan=B.M.plan((0, 1, 0) if vorn else (1 if a[0] > 0 else -1, 0, 0)))
        if st < 2 and not vorn:  # Fensterschlitze der Treppen
            P = B.lage(a, b)
            for u, z in ((6.5, 13.), (6.5, 18.2), (6.5, 24.5), (9.6, 21.6)):
                N.flaeche([P(u - .45, z, .02), P(u + .45, z, .02), P(u + .45, z + 1.7, .02), P(u - .45, z + 1.7, .02)], 'dunkel')
    ring = [(BX, BY), (BX, YW), (-BX, YW), (-BX, BY)]
    sims = [(0, BZ - .95), (.18, BZ - .85), (.22, BZ - .5), (.95, BZ - .42), (1.0, BZ), (-.4, BZ + .05)] if st == 0 else [(0, BZ - .95), (.9, BZ - .4), (.95, BZ), (-.4, BZ + .05)]
    B.profil(ring, sims, 'marmor2', zu=False)
    if st == 0:
        for a, b in zip(ring, ring[1:]):
            L = math.dist(a, b)
            for i in range(round(L / 1.15)):
                u = (i + .5) * L / round(L / 1.15)
                B.kasten(a, b, u - .2, u + .2, BZ - .82, BZ - .45, .15, .82, 'marmor2', ohne='o')
    N.flaeche([(BX, BY, BZ + .03), (BX, YW, BZ + .03), (-BX, YW, BZ + .03), (-BX, BY, BZ + .03)], 'dach')
    # zweites Giebelgesims am Zwischenbau: Rest des höher geplanten Tempels
    if st < 2:
        for e in (1, -1):
            for v, o in ((.45, 0.),):
                q = [(e * BX, YW + v, 22.1), (0, YW + v, 27.6), (0, YW + v, 28.2), (e * BX, YW + v, 22.7)]
                N.flaeche(q if e > 0 else q[::-1], 'marmor2')
                u = [(e * BX, YW, 22.1), (0, YW, 27.6), (0, YW + v, 27.6), (e * BX, YW + v, 22.1)]
                N.flaeche(u if e > 0 else u[::-1], 'marmor2')
                u = [(e * BX, YW + v, 22.7), (0, YW + v, 28.2), (0, YW, 28.2), (e * BX, YW, 22.7)]
                N.flaeche(u if e > 0 else u[::-1], 'marmor2')
    n = (72, 36, 20)[st]
    w0 = math.degrees(math.asin(BX / RR))  # der Zwischenbau verdeckt die Vorderseite
    winkel = [90 + w0 + (360 - 2 * w0) * i / n for i in range(n + 1)]
    pk = lambda w, r, z: (r * math.cos(math.radians(w)), r * math.sin(math.radians(w)), z)
    br = B.M.mats['ziegel']['breite']
    stufen = ((-.5, 12.3), (12.9, 21.3), (21.9, 29.6))
    for z0, z1 in stufen:
        for a, b in zip(winkel, winkel[1:]):
            N.flaeche([pk(a, RR, z0), pk(b, RR, z0), pk(b, RR, z1), pk(a, RR, z1)], 'ziegel', uv=[(math.radians(w) * RR / br, z / br) for w, z in ((a, z0), (b, z0), (b, z1), (a, z1))])
    for z, h, v in ((12.3, .6, .5), (21.3, .6, .55), (29.6, 1.0, 1.0)):
        prof = [(RR, z), (RR + v * .4, z + h * .3), (RR + v, z + h * .6), (RR + v, z + h), (RR - .1, z + h + .04)] if st < 2 else [(RR, z), (RR + v, z + h * .5), (RR, z + h + .04)]
        for (r0, za), (r1, zb) in zip(prof, prof[1:]):
            for a, b in zip(winkel, winkel[1:]):
                N.flaeche([pk(a, r0, za), pk(b, r0, za), pk(b, r1, zb), pk(a, r1, zb)], 'marmor2')
        if st == 0:
            m = round((360 - 2 * w0) / 360 * 2 * math.pi * RR / 1.5)
            for i in range(m):
                w = 90 + w0 + (360 - 2 * w0) * (i + .5) / m
                a, b = pk(w - .45, RR + .02, 0)[:2], pk(w + .45, RR + .02, 0)[:2]
                B.kasten(a, b, 0, math.dist(a, b), z + h * .15, z + h * .55, 0, v * .85, 'marmor2', ohne='o')
    if st == 0:  # Entlastungsbögen, eben in der Wand: ein Ring hochkant gestellter Ziegel
        for z, r, m in ((14.2, 3.9, 16), (23.0, 3.9, 16), (5.5, 4.4, 8)):
            for i in range(m):
                w = 90 + w0 + (360 - 2 * w0) * (i + .5) / m
                pt = lambda t, rr: pk(w + math.degrees(rr * math.cos(t) / RR), RR + .03, z + rr * math.sin(t))
                for k in range(8):
                    t0, t1 = math.pi * k / 8, math.pi * (k + 1) / 8
                    N.flaeche([pt(t0, r), pt(t0, r + .75), pt(t1, r + .75), pt(t1, r)], 'bogen')
    # Stufenringe und Kuppel
    r, z, p = RR + .4, BZ + .04, []
    p.append((r, z))
    for i in range(7):
        r1 = 25.6 - i * 1.28
        p += [(r1, z), (r1, z + (1.75 if i == 0 else 1.0))]
        z += 1.75 if i == 0 else 1.0
    hoch, ende = 44.3, 4.7
    rk = p[-1][0] - .5
    p.append((rk, z))
    m = 7
    for i in range(1, m + 1):
        q = rk + (ende - rk) * i / m
        p.append((q, z + (hoch - z) * (1 - ((q - ende) / (rk - ende)) ** 2.0)))
    p += [(4.75, 44.75), (4.35, 44.75), (4.35, 43.9)]
    if st == 2:
        p = [p[0], p[2], p[8], p[14], p[16], p[19], p[22], (4.35, 44.75), (4.35, 43.9)]
    n = (64, 32, 16)[st]
    s = next(i for i, q in enumerate(p) if q[1] > 36) if st < 2 else 3
    N.dreh(p[:s + 1], 'marmor2', n=n, zu=False)
    N.dreh(p[s:], 'blei', n=n, zu=False)
    N.flaeche([(4.4 * math.cos(2 * math.pi * k / 16), 4.4 * math.sin(2 * math.pi * k / 16), 44.) for k in range(16)], 'dunkel')


def pantheon(lib, aus):
    LAT, LON, NORD = 41.8985544, 12.4768351, -3.75
    M = MalS('pantheon-q99309', lib, aus, name='Pantheon', gross=4., atlas=(2048, 1024, 256))
    M.foto('marmor', 'white_stucco_02', 2.6, einfarbig=True, hell=.33, farbe=(1.08, 1., .85), schmutz=.75, var=.18, streifen=.7, patina=.2, kante=.02, dreck=(.10, .085, .065))
    M.foto('marmor2', 'ro_travertin', 6., hell=.30, farbe=(1.14, 1., .78), schmutz=.7, var=.18, streifen=.6, kante=0, dreck=(.11, .09, .065))
    M.foto('giebel', 'ro_travertin', 6., hell=.38, farbe=(1.12, 1., .82), schmutz=.7, var=.2, streifen=.8, kante=0, dreck=(.13, .11, .085))
    M.foto('schrift', 'ro_inschrift', 11.2, farbe=(.71, .75, .79), schmutz=.5, var=.1, streifen=.5, kante=0, bild=True, dreck=(.12, .10, .08))
    M.foto('ziegel', 'ro_ziegel', 3.2, hell=.235, farbe=(1.42, 1., .68), schmutz=.6, var=.2, streifen=.45, dreck=(.10, .075, .055))
    M.foto('bogen', 'ro_ziegel', 1.6, hell=.25, farbe=(1.5, 1., .64), schmutz=.4, var=.2, streifen=.3, kante=0, dreck=(.10, .075, .055))
    M.foto('grau', 'assuan_granit', 3., einfarbig=True, hell=.27, farbe=(1.02, 1., .97), schmutz=.5, var=.14, streifen=.5, kante=0, dreck=(.09, .085, .08))
    M.foto('rosa', 'assuan_granit', 3., einfarbig=True, hell=.23, farbe=(1.28, .96, .86), schmutz=.5, var=.14, streifen=.5, kante=0, dreck=(.09, .075, .07))
    M.foto('blei', 've_blei', 4., einfarbig=True, hell=.34, farbe=(1., 1., 1.), schmutz=.4, var=.15, streifen=.3, kante=0)
    M.foto('dach', 'clay_roof_tiles_03', 2.2, einfarbig=True, hell=.16, farbe=(1.5, .95, .68), schmutz=.5, var=.2, streifen=.2)
    M.foto('boden', 'large_grey_tiles', 3., hell=.30, farbe=(1.08, 1., .88), schmutz=.4, var=.12, streifen=0)
    M.farbton('dunkel', (.020, .017, .015), rau=.95, schmutz=0, var=0, streifen=0)
    M.farbton('loch', (.05, .042, .034), rau=.95, schmutz=0, var=0, streifen=0, dichte=.2)
    M.farbton('balken', (.07, .045, .03), rau=.9, schmutz=.2, var=.1, streifen=0)
    M.farbton('bronze', (.06, .055, .038), rau=.5, schmutz=.4, var=.2, streifen=.3, kante=0)
    for st in (0, 1, 2):
        B = Teile(M, 'pan%d' % st, st)
        for f in (halle, saeulen, gebaelk, giebel, bloc):
            f(B)
        M.stufe(st, B.N, kaefig=(.2, .4, .9)[st])
    w = welt(LAT, LON, NORD)
    t0, t1 = math.pi / 2 + math.asin(17.6 / 28.2), math.pi * 2.5 - math.asin(17.6 / 28.2)
    grund = [(28.2 * math.cos(t0 + (t1 - t0) * k / 20), 28.2 * math.sin(t0 + (t1 - t0) * k / 20)) for k in range(21)] + [(17.6, YF + 1.8), (-17.6, YF + 1.8)]
    M.fertig(LAT, LON, NORD, wikidata='Q99309', name_lokal='Pantheon', sicht=1800., front=356.25, licht=[2.6, 2.45, 2.2], grund=[w(*p) for p in grund], eigen=[[w(*p) for p in rechteck(-XS - 2., YW, XS + 2., YF + 2.15)]])


ALLE = {'pantheon': pantheon}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
