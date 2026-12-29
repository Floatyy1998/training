# Kölner Dom: zwei gleiche Westtürme (157 m) mit durchbrochenen Helmen und Kreuzblumen, fünfschiffig, Querhaus mit Maßwerkgiebeln (70 m), Chor mit sieben Kapellen, zwei Kränze von Strebepfeilern
# mit doppelten Strebebögen, helles Bleidach mit Dachkamm, heller Dachreiter (109 m). Dunkelgrauer, warmer Stein, von Ruß geschwärzt.
# Eigene Achsen: +y = Osten (Chor, Kompass 88,4), +x = Süden, z oben, Meter. Maße aus dem Umriss und den Bauteilen der Karte (Türme, Achteck, Ringe der Helme, Joche) und aus Fotos.
# Aufruf: blender -b --factory-startup -P mark_koeln.py -- <Texturensammlung> <Ausgabeordner> [koelner_dom]
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark import R, argumente  # noqa: E402
from mark_teile_europa import Gotik, bogenlinie, fensterwand, kappe, stoffe_gotik, wandlage  # noqa: E402

LAT, LON, NORD = 50.941311, 6.958088, 88.4
TIEF = -7.                                  # so weit reichen die Mauern in den Boden (im Osten fällt das Gelände)
TX, TY, TK = 16.5, -56.6, 9.5               # Turmachse und halbe Breite des Turmkerns
S1, S2, S3, S4 = 20.3, 45.8, 71., 95.8      # Geschosse der Türme
BM, BI, BA, TS, TR, FI = 7.35, 15.1, 23.2, 19.3, 45.6, 61.1  # Hochwand, innere Pfeiler, Außenwand; Traufe Seitenschiff und Hochschiff, First
JN = [-44.6, -37.6, -30., -22.4, -14.8, -7.3]  # Jochgrenzen Langhaus
JC = [23.4, 30.9, 38.4, 45.9, 53.4]            # Chor
Q0, Q1, Q2, Q3, QX = -7.3, .35, 15.75, 23.4, 38.3  # Querhaus: Seitenschiff, Mittelschiff, Seitenschiff; Stirnwand
YC = 54.6                                      # Mitte des Chorschlusses (sieben Seiten eines Zwölfecks)
WI = [math.radians(-105 + 30 * k) for k in range(8)]  # Ecken des Chorschlusses, 0 = Osten


def rad(w, r):
    return (math.sin(w) * r, YC + math.cos(w) * r)


def joch_fenster(u, unten=4.):
    return dict(u=u, z=unten, b=5.5, h=12.4 - unten, bi=4.3, tief=1.1)


def obergaden(u, b=6.0, bi=4.9):
    return dict(u=u, z=22.6, b=b, h=37.9 - 22.6, bi=bi, tief=.9, sohle=.3, teil=(27.2, 28.3), wimp=dict(w=b / 2 + .25, z0=39.2, z1=50.2, v=.5, frei=46.))


def pfeilerbuendel(B, x, y, d, t0, t1, z0, zk, zs, b=1.9, reich=1):
    """Oberteil eines Strebepfeilers: schlanker Block, davor kleinere Fialen, darüber die große Spitze bis zs"""
    m, q = (t0 + t1) / 2, (-d[1], d[0])
    p = lambda s, t: (x + q[0] * s + d[0] * t, y + q[1] * s + d[1] * t)
    B.pfeiler(x, y, d, z0, zk, b, t0, t1, einheit=1.7, deckel=B.st == 0, hinten=B.st == 0)
    B.fiale(*p(0, m), zk, min(b, t1 - t0) * .86, zs - zk, ax=d, schaft=.40)
    if B.st == 0 and reich:
        v = .42
        for s, t in ((0, t1 + v * .6),) + (((b / 2 + v * .5, m), (-b / 2 - v * .5, m)) if reich > 1 else ()):  # kleine Fialen vor den Seiten
            B.fiale(*p(s, t), zk - (zk - z0) * .42, v * 2, (zk - z0) * .42 + (zs - zk) * .42, ax=d, schaft=.52, blume=False)


# ---------- Türme ----------
def ringband(B, ring, z, v, h, mat='stein'):
    if B.st == 0:
        B.profil(ring, [(0, z - h), (v, z - h * .35), (v, z), (0, z + h * .25)], mat)
    elif B.st == 1:
        B.profil(ring, [(0, z - h), (v, z), (0, z + .1)], mat)


def turmring(cx, cy, k, e, v):
    """Umriss des Turms mit vorspringenden Ecken: k halbe Kernbreite, e Breite der Eckblöcke, v ihr Vorsprung"""
    h, i = k + v, k + v - e
    q = [(-h, -h), (-i, -h), (-i, -k), (i, -k), (i, -h), (h, -h)]
    r = []
    for n in range(4):
        c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][n]
        r += [(cx + x * c - y * s, cy + x * s + y * c) for x, y in q[:-1]]
    return r


def tor(B, P, u, w, zs, wi, tief, z1, w1, v, hoch=.3):
    """Portal: tiefes Gewände mit Rundstäben, Bogenfeld mit Reliefs, zweiflügelige Bronzetür, Wimperg bis z1"""
    n = 4 if B.st == 0 else 2
    if B.st == 2:
        return
    B.fenster(P, u, hoch, 2 * w, zs - hoch, bi=2 * wi, tief=tief, mat='blende', bahnen=4, sohle=.0)
    P2 = lambda x, z, t=0.: P(x, z, t - tief + .04)
    zt = zs * .78
    B.q([P2(u - wi * .92, hoch), P2(u - .12, hoch), P2(u - .12, zt), P2(u - wi * .92, zt)], 'holz')
    B.q([P2(u + .12, hoch), P2(u + wi * .92, hoch), P2(u + wi * .92, zt), P2(u + .12, zt)], 'holz')
    B.wimperg(P, u, w, zs, w1, zs + .4, z1, v=v)


def vorbau(B, c, d, w, z1, tief, bo, zs, wi, zg, wg):
    """Portalvorbau: halbe Breite w, Höhe z1, Tiefe tief; Bogen bo / zs, Tür wi, Wimperg wg bis zg"""
    if B.st == 2:
        return
    a, b = wandlage(c, d, w)
    P = B.lage(a, b)
    bl = [(x, zs + y) for x, y in bogenlinie(bo, n=4 if B.st == 0 else 3)]
    k = next(i for i, q in enumerate(bl) if q[1] > z1)
    (xa, za), (xb, zb) = bl[k - 1], bl[k]
    li = [(-bo, .3)] + bl[:k] + [(xa + (xb - xa) * (z1 - za) / (zb - za), z1)]
    plan = B.M.plan((b[1] - a[1], a[0] - b[0], 0.))
    B.q([P(0, TIEF), P(2 * w, TIEF), P(2 * w, .3), P(0, .3)], 'quader', plan=plan)
    B.q([P(0, .3)] + [P(w + x, z) for x, z in li] + [P(0, z1)], 'quader', plan=plan)
    B.q([P(2 * w, .3), P(2 * w, z1)] + [P(w - x, z) for x, z in li[::-1]], 'quader', plan=plan)
    tor(B, P, w, bo, zs, wi, tief - .15, zg, wg, .5)
    B.q([P(2 * w, TIEF, 0), P(2 * w, TIEF, -tief), P(2 * w, z1, -tief), P(2 * w, z1, 0)], 'quader')
    B.q([P(0, TIEF, -tief), P(0, TIEF, 0), P(0, z1, 0), P(0, z1, -tief)], 'quader')
    x = w + li[-1][0]  # Abdeckung nur beiderseits des Bogens, der über sie hinausragt
    B.q([P(0, z1, 0), P(x, z1, 0), P(x, z1 + 1, -tief), P(0, z1 + 1, -tief)], 'stein')
    B.q([P(2 * w - x, z1, 0), P(2 * w, z1, 0), P(2 * w, z1 + 1, -tief), P(2 * w - x, z1 + 1, -tief)], 'stein')


def turm(B, s):
    N, st, cx, cy = B.N, B.st, s * TX, TY
    seiten = [(0, -1), (s, 0), (0, 1), (-s, 0)]
    for i, d in enumerate(seiten):  # Westen, außen, Osten, innen
        a, b = wandlage((cx + d[0] * TK, cy + d[1] * TK), d, TK)
        um = (lambda q: TK + q * s) if i == 0 else (lambda q: TK + q)  # Lage der Fenster von der Turmachse aus
        frei1, frei2 = i in (0, 1), i != 3
        zw = 6.0
        f1 = dict(gross=1, z=2.4, b=zw, h=9.8, bi=3.6, tief=1.5, wimp=dict(w=3.75, z0=12.9, z1=23.2, v=.6, frei=20.6))
        f2 = dict(gross=1, z=24.4, b=zw, h=11.2, bi=3.6, tief=1.4, wimp=dict(w=3.75, z0=36.4, z1=49.4, v=.6, frei=46.2))
        aussen, innen = 3.75 if i != 0 else 3.4, -3.75 if i != 0 else -4.35
        if i == 0:
            P = fensterwand(B, a, b, TIEF, S1, [dict(u=um(aussen), feld=(um(aussen) - 3.4, um(aussen) + 3.4, S1 - .5), **f1)] + ([dict(u=um(innen), z=13.2, b=4.6, h=2.4, bi=3., tief=1., wimp=dict(w=3.5, z0=15.6, z1=23.2, v=.5, frei=20.6))] if st < 2 else []))
            m = P(um(innen), 0, 1.7)
            vorbau(B, m[:2], (0, -1), 3.2, 8.4, 1.6, 2.6, 6.0, 1.75, 14.9, 3.2)
        elif i == 1:
            P = fensterwand(B, a, b, TIEF, S1, [dict(f1, u=um(q), feld=(um(q) - 3.6, um(q) + 3.6, S1 - .5), gross=0) for q in (aussen, innen)])
        elif i == 2:
            P = fensterwand(B, a, b, TIEF if st < 2 else 0., S1, [])
        if frei2:
            P = fensterwand(B, a, b, S1, S2, [dict(u=um(q), feld=(um(q) - 3.6, um(q) + 3.6, S2 - .6), **f2) for q in (aussen, innen)])
        if i != 3 or st < 2:
            z0 = S2 if i != 3 else 44.
            P = fensterwand(B, a, b, z0, S3, [dict(u=TK, gross=1, feld=(TK - 6.6, TK + 6.6, S3 - .6), z=47.6, b=7.2, h=14.2, bi=3.9, tief=1.9, wimp=dict(w=4.3, z0=62.8, z1=76.2, v=.7, frei=71.4))])
            if st == 0:  # schmale Blendnischen neben dem Fenster
                for q in (1, -1):
                    B.blende(P, TK + q * 5.35 - 1.05, TK + q * 5.35 + 1.05, 48.4, 67.5, .22, 2.1)
                    B.q([P(TK + q * 5.35 - 1.15, 67.4, .22), P(TK + q * 5.35 + 1.15, 67.4, .22), P(TK + q * 5.35, 71.6, .22)], 'blende', [(0, .66), (.5, .66), (.25, .99)])
        if st < 2 and (frei2 or i == 3):
            for z0, z1, br, vo in ((TIEF, S1 - 1.2, 1.75, 1.5), (S1, S2 - 1.0, 1.6, 1.25)) if frei2 else ():  # Pfeiler zwischen den Fenstern
                if z0 < 0 and i == 2:
                    continue
                m = P(um((aussen + innen) / 2), 0, 0)
                B.pfeiler(m[0], m[1], d, z0, z1, br, -.1, vo, einheit=1.7, dach=.8, hinten=False)
            if frei2:
                m = P(um((aussen + innen) / 2), 0, .75)
                B.fiale(m[0], m[1], S2 - .4, 1.25, 10.5, ax=d, schaft=.45)
            for z, h in ((S1, 1.5), (S2, 1.7), (S3, 1.8)):
                if (z > S1 or frei1 or i == 2) and (frei2 or z > S2 - 1):
                    a1, b1 = wandlage((cx + d[0] * TK, cy + d[1] * TK), d, TK - 2.4)
                    B.bruestung([a1, b1], z + .2, h, .55)
    # Ecken: massive Blöcke, je Geschoss schmaler, vor jeder Außenseite ein eigener Strebepfeiler mit Fiale
    for ix, iy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        ost, innen_ = iy > 0, ix * s < 0
        for z0, z1, v, e in ((TIEF, S1, 1.9, 4.3), (S1, S2, 1.7, 4.1), (S2, S3, 1.35, 3.7)):
            h, r = TK + v, e / 2
            mx, my = cx + ix * (h - r), cy + iy * (h - r)
            for d in ((ix, 0), (0, iy), (-ix, 0), (0, -iy)):
                aussen = d[0] * ix > 0 or d[1] * iy > 0
                if innen_ and d[0] * ix > 0 and z1 < S2 - 1:
                    continue
                a, b = wandlage((mx + d[0] * r, my + d[1] * r), d, r)
                P = B.lage(a, b)
                if not aussen:
                    B.q([P(0, z0, 0), P(e, z0, 0), P(e, z1, 0), P(0, z1, 0)], 'quader')
                    continue
                zm = z0 if z0 > 0 else 0.
                hm = (z1 - zm) / 2
                if z0 < 0:
                    B.q([P(0, z0, 0), P(e, z0, 0), P(e, 0, 0), P(0, 0, 0)], 'quader')
                if st == 0:
                    B.blende(P, 0, e, zm, zm + hm, 0., 2.0)
                    B.blende(P, 0, e, zm + hm, z1, 0., 2.0)
                else:
                    B.blende(P, 0, e, zm, z1, 0., 2.0)
                if st == 0 and not (innen_ and d[0] and z1 < S3 - 1) and not (ost and d[1] and z0 < 0):  # Vorlage mit Fiale
                    zo = z0 + (z1 - max(z0, 0)) * (.62 if z0 >= 0 else .60) + (0 if z0 >= 0 else -z0)
                    c = P(e / 2, 0, 0)
                    B.pfeiler(c[0], c[1], d, z0, zo, 2.1, -.05, .95, einheit=2.1, hinten=False)
                    for q in (-.62, .62):
                        c = P(e / 2 + q, 0, .45)
                        B.fiale(c[0], c[1], zo, .98, 6.6 if z0 < S2 else 8., ax=d, schaft=.42, blume=False)
            N.flaeche([(mx - r, my - r, z1), (mx + r, my - r, z1), (mx + r, my + r, z1), (mx - r, my + r, z1)], 'stein')
            if st == 0:  # Gesims um den Block
                ringband(B, [(mx - r, my - r), (mx + r, my - r), (mx + r, my + r), (mx - r, my + r)], z1 + .1, .2, .5)
        # Riesenfialen neben dem Achteck
        mx, my = cx + ix * 8.55, cy + iy * 8.55
        w = R(45)
        B.pfeiler(mx, my, (0, 1), S3, 85.5, 3.5, -1.75, 1.75, einheit=1.75)
        B.fiale(mx, my, 85.5, 2.7, 16.2, schaft=.42)
        if st == 0:
            for ox, oy, z0, br, h in ((1.75, 0, S3, 1.5, 20.5), (0, 1.75, S3, 1.5, 20.5), (1.45, 1.45, S3, 1.6, 23.5), (-1.45, 1.55, 82., 1.1, 11.), (1.55, -1.45, 82., 1.1, 11.), (2.2, 2.2, S3, .95, 13.), (1.2, 1.2, 85.5, 1.1, 10.5)):
                B.fiale(mx + ix * ox, my + iy * oy, z0, br, h, schaft=.62, blume=br > 1.2)
        elif st == 1:
            B.fiale(mx + ix * 1.6, my + iy * 1.6, S3, 1.7, 22., schaft=.6)
    N.flaeche([(cx - TK, cy - TK, S3 + .05), (cx + TK, cy - TK, S3 + .05), (cx + TK, cy + TK, S3 + .05), (cx - TK, cy + TK, S3 + .05)], 'stein')
    # Achteck mit hohen offenen Fenstern und Wimpergen
    o8 = B.ringn(9.1, (cx, cy))
    for k in range(8):
        a, b = o8[k], o8[(k + 1) % 8]
        l = math.dist(a, b)
        d = ((b[1] - a[1]) / l, (a[0] - b[0]) / l)
        gerade = k % 2 == 0
        fensterwand(B, a, b, S3, S4, [dict(u=l / 2, gross=gerade, feld=(.2, l - .2, S4 - .4), z=73.2, b=6.0, h=11.3, bi=3.9, tief=1.4, wimp=dict(w=3.7, z0=86., z1=102.2, v=.6, frei=96.2))] if gerade or st < 2 else [])
        c = (a[0] - cx, a[1] - cy)
        cl = math.hypot(*c)
        c = (c[0] / cl, c[1] / cl)
        if st < 2:
            B.pfeiler(a[0], a[1], c, S3, 92.5, 1.6, -.5, 1.1, einheit=1.6, hinten=False)
            B.fiale(a[0] + c[0] * .3, a[1] + c[1] * .3, 92.5, 1.45, 10.5, ax=c, schaft=.46)
            B.bruestung([a, b], S4 + .1, 1.8, .35)
    ringband(B, o8, S4, .5, .8)
    N.flaeche([(x, y, S4 + .02) for x, y in o8], 'stein')
    # Helm: acht Rippen mit Krabben, dazwischen Felder mit Maßwerkkreisen, waagrechte Ringe (Höhen aus der Karte), oben lange Schlitze
    rh = lambda z: 4.45 + (123.65 - z) * .160
    lagen = [S4, 99.2, 102.6, 106.2, 110., 113., 115.7, 118.1, 123.65, 134.5, 144.9] if st == 0 else [S4, 104., 111., 118.1, 144.9] if st == 1 else [S4, 123.65, 144.9]
    kk = 1 / math.cos(math.pi / 8)
    ec = lambda k, z, v=0.: (cx + (rh(z) * kk + v) * math.sin(math.pi / 8 + math.pi / 4 * k), cy - (rh(z) * kk + v) * math.cos(math.pi / 8 + math.pi / 4 * k), z)
    for k in range(8):
        for z0, z1 in zip(lagen, lagen[1:]):
            q = [ec(k - 1, z0), ec(k, z0), ec(k, z1), ec(k - 1, z1)]
            if st == 2:
                N.flaeche(q, 'helmfern')
                continue
            if z0 >= 118:  # hohe Schlitze: Stäbe
                N.flaeche(q, 'helm', uv=[(0, .30), (1, .30), (1, .31), (0, .31)] if z0 < 118 or st == 0 and z0 < 123 else [(.5, .5), (1.5, .5), (1.5, .52), (.5, .52)])
            else:
                N.flaeche(q, 'helm', uv=[(0, .30), (1, .30), (1, 1), (0, 1)])
            if st == 0 and z0 > S4:  # Ring
                v, h = .22, .34
                a, b, c, e = ec(k - 1, z0 - h, .05), ec(k, z0 - h, .05), ec(k, z0, v), ec(k - 1, z0, v)
                N.flaeche([a, b, c, e], 'stein')
                N.flaeche([e, c, ec(k, z0 + .1), ec(k - 1, z0 + .1)], 'stein')
        if st < 2:  # Rippe als Kante mit Krabben
            zz = [S4, 123.65, 144.9] if st == 0 else [S4, 144.9]
            w1 = math.pi / 8 + math.pi / 4 * k
            for z0, z1 in zip(zz, zz[1:]):
                bb = lambda z: .30 + .52 * (144.9 - z) / 49
                t = (math.cos(w1), math.sin(w1))
                f = lambda z, sg, v: (ec(k, z, v)[0] + t[0] * bb(z) * sg, ec(k, z, v)[1] + t[1] * bb(z) * sg, z)
                for p0, p1 in (((-1, -.15), (-.55, .45)), ((-.55, .45), (.55, .45)), ((.55, .45), (1, -.15)), ((1, -.15), (-1, -.15))) if st == 0 else (((-1, -.1), (0, .5)), ((0, .5), (1, -.1))):
                    N.flaeche([f(z0, *p0), f(z0, *p1), f(z1, *p1), f(z1, *p0)], 'stein')
            if st == 0:
                n = 25
                N.flaeche([ec(k, S4, .35), ec(k, S4, 1.6), ec(k, 144.9, 1.3), ec(k, 144.9, .3)], 'krabbe', uv=[(0, .3), (0, .7), (n, .7), (n, .3)])
                f = lambda z, sg, v: (ec(k, z, v)[0] + t[0] * sg, ec(k, z, v)[1] + t[1] * sg, z)  # quer dazu, damit die Blätter auch von vorn zu sehen sind
                N.flaeche([f(S4, -.75, .8), f(S4, .75, .8), f(144.9, .55, .7), f(144.9, -.55, .7)], 'krabbe', uv=[(0, .3), (0, .7), (n, .7), (n, .3)])
    # Kreuzblume: Kragen, zwei übereinander ausladende Blattkreuze, Knospe (Höhen aus dem Foto)
    if st < 2:
        c, n8 = (cx, cy), 8 if st == 0 else 4
        N.dreh([(1.0, 144.4), (1.65, 145.6), (1.65, 146.9), (.95, 148.4), (.60, 150.2), (.62, 152.4), (.45, 153.4), (.5, 155.6), (.75, 156.3), (.55, 157.), (0, 157.4)] if st == 0 else [(1.2, 144.4), (1.7, 146.), (.7, 149.), (.6, 156.3), (0, 157.4)], 'stein', n=n8, mitte=c, zu=False)
        B.blattkreuz(cx, cy, 148.6, 2.45, 2.7, .38)
        B.blattkreuz(cx, cy, 152.6, 1.3, 2.6, .30)
    else:
        N.dreh([(.9, 144.9), (2.3, 150.8), (.5, 152.6), (1., 155.), (0, 157.4)], 'stein', n=4, mitte=(cx, cy), zu=False)


# ---------- Westfront zwischen den Türmen ----------
def mitte_west(B):
    a, b = wandlage((0, TY - TK + .3), (0, -1), TX - TK)
    w, st = TX - TK, B.st
    fensterwand(B, a, b, TIEF, S1 + .6, [])
    vorbau(B, (0, TY - TK - 2.1), (0, -1), 5.2, 9.2, 2.4, 4.1, 6.7, 2.7, 22., 5.2)  # Hauptportal
    P = fensterwand(B, a, b, S1 + .6, S2 + .6, [dict(u=w, gross=1, feld=(.6, 2 * w - .6, S2 - .2), z=25.2, b=9.4, h=8.4, bi=6.4, tief=1.6, wimp=dict(w=5.3, z0=34.2, z1=50.2, v=.8, frei=47.))])
    if st < 2:
        B.bruestung([P(.6, 0)[:2], P(2 * w - .6, 0)[:2]], S1 + .8, 1.6, .5)
        B.bruestung([P(.6, 0)[:2], P(2 * w - .6, 0)[:2]], S2 + .8, 1.8, .4)
        B.blende(P, 2.6, 2 * w - 2.6, 22.2, 24.9, .12, 1.0)
    # Giebel des Mittelschiffs zwischen den Türmen
    a, b = wandlage((0, TY - TK + 2.), (0, -1), 5.6)
    giebelfeld(B, a, b, S2 + .4, 62.2, 4.2)


def giebelfeld(B, a, b, z0, z1, blume):
    """Hoher Maßwerkgiebel vor dem Dach: Stäbe, großer Kreis, Krabben, Kreuzblume"""
    P, l, st = B.lage(a, b), math.dist(a, b), B.st
    w = l / 2
    h = lambda x: z0 + (z1 - z0) * (1 - abs(x) / w)
    if st < 2:  # senkrechte Bahnen unten, Rosette oben
        n = 6
        zq = z0 + (z1 - z0) * .46
        xq = w * .54
        B.q([P(0, z0), P(l, z0), P(w + xq, zq), P(w - xq, zq)], 'blende', [(0, .26), (1.5, .26), (1.5 * (w + xq) / l, .64), (1.5 * (w - xq) / l, .64)])
        B.q([P(w - xq, zq), P(w + xq, zq), P(w, z1)], 'blende', [(.0, .655), (.5, .655), (.25, .995)])
        d = .9
        B.q([P(l, z0, -d), P(0, z0, -d), P(w, z1, -d)], 'stein')
        for s in (0, l):
            q = [P(s, z0, 0), P(w, z1, 0), P(w, z1, -d), P(s, z0, -d)]
            B.q(q[::-1] if s else q, 'stein')
        if st == 0:
            ll = math.hypot(w, z1 - z0)
            for s in (-1, 1):
                B.krabben(P(w + s * w, z0, -d / 2), P(w, z1, -d / 2), (s * (z1 - z0) / ll, w / ll), P, max(4, round(ll / 1.5)), .85)
        x, y, _ = P(w, 0, -d / 2)
        B.kreuzblume((x, y, z1), blume * .9, n=6)
    else:
        B.q([P(0, z0), P(l, z0), P(w, z1)], 'blende', [(.02, .66), (.48, .66), (.25, .98)])
        B.q([P(l, z0), P(0, z0), P(w, z1)], 'stein')


# ---------- Schiffe ----------
def zeltdach(B, s, y0, y1, xa, xi, zt=TS + .3, zf=24.4):
    """Dach über einem Joch des Seitenschiffs: Sattel quer zum Schiff, außen abgewalmt"""
    ym, xw = (y0 + y1) / 2, xa - 3.4
    f = lambda *p: B.N.schraeg([(s * x, y, z) for x, y, z in (p if s > 0 else p[::-1])], 'dach')
    f((xa, y0, zt), (xw, ym, zf), (xi, ym, zf), (xi, y0, zt))
    f((xa, y1, zt), (xi, y1, zt), (xi, ym, zf), (xw, ym, zf))
    f((xa, y0, zt), (xa, y1, zt), (xw, ym, zf))


def strebefuss(B, x, y, d, b, t0, t1, zo=17.8):
    """Unterteil eines Strebepfeilers: glattes Mauerwerk, das in halber Höhe zurückspringt; vorn oben ein Blendfeld"""
    if B.st:
        B.pfeiler(x, y, d, TIEF, zo, b, t0, t1, dach=1.4, hinten=False, glatt=True)
        return
    B.pfeiler(x, y, d, TIEF, 2.4, b + .36, t0, t1 + .3, dach=.25, hinten=False, glatt=True)
    B.pfeiler(x, y, d, 2.4, 9.2, b, t0, t1, dach=.9, hinten=False, glatt=True)
    B.pfeiler(x, y, d, 9.2, zo, b, t0, t1 - .55, dach=1.3, hinten=False, glatt=True)
    q = (-d[1], d[0])
    a, c = [(x + q[0] * s * b * .5 + d[0] * (t1 - .55), y + q[1] * s * b * .5 + d[1] * (t1 - .55)) for s in (-1, 1)]
    B.blende(B.lage(a, c), b * .1, b * .9, zo - 5.2, zo - .4, .05, b * .8)


def strebewerk(B, s, y, chor):
    """Eine Reihe quer zum Schiff: äußerer Pfeiler vom Boden bis zur Spitze, innerer Pfeiler auf dem Seitenschiff, doppelte Bögen"""
    d, st = (s, 0.), B.st
    strebefuss(B, 0, y, d, 2.1, BA - .2, 27.0)
    pfeilerbuendel(B, 0, y, d, 23.1, 26.0, 17.6, 33., 46.5, b=1.9, reich=2)
    pfeilerbuendel(B, 0, y, d, BI - 1.1, BI + 1.1, 19., 34.5, 48., b=1.55, reich=1)
    if st < 2:
        for ta, za, ti, zi in ((23.1, 21.6, BI + 1.1, 26.6), (23.1, 28., BI + 1.1, 33.), (BI - 1.1, 25.4, BM, 31.6), (BI - 1.1, 33., BM, 39.4)):
            B.strebebogen(0, y, d, ta, za, ti, zi)


def schiff(B, felder, chor):
    st = B.st
    for s in (1, -1):
        y0, y1 = (Q2, Q3) if chor else (Q0, Q1)  # Hochwand neben der Vierung, über dem Seitenschiff des Querhauses
        a, b = wandlage((s * BM, (y0 + y1) / 2), (s, 0), (y1 - y0) / 2)
        fensterwand(B, a, b, TS - .3, TR, [obergaden((y1 - y0) / 2)])
        if st < 2:
            ringzug(B, a, b, TR, .45, .7)
            B.bruestung([a, b], TR + .2, 1.5, .35)
        for y0, y1 in zip(felder, felder[1:]):
            l, ym = y1 - y0, (y0 + y1) / 2
            a, b = wandlage((s * BA, ym), (s, 0), l / 2)
            fensterwand(B, a, b, TIEF, TS, [joch_fenster(l / 2)])
            if st < 2:
                ringzug(B, a, b, TS, .4, .6)
                B.bruestung([a, b], TS + .2, 1.35, .3)
            zeltdach(B, s, y0, y1, BA - .1, BM)
            a, b = wandlage((s * BM, ym), (s, 0), l / 2)
            fensterwand(B, a, b, TS - .3, TR, [obergaden(l / 2)])
            if st < 2:
                ringzug(B, a, b, TR, .45, .7)
                B.bruestung([a, b], TR + .2, 1.5, .35)


def ringzug(B, a, b, z, v, h):
    P, l = B.lage(a, b), math.dist(a, b)
    if B.st == 0:
        B.q([P(0, z - h, 0), P(l, z - h, 0), P(l, z - h * .3, v), P(0, z - h * .3, v)], 'stein')
        B.q([P(0, z - h * .3, v), P(l, z - h * .3, v), P(l, z + .1, v), P(0, z + .1, v)], 'stein')
        B.q([P(0, z + .1, v), P(l, z + .1, v), P(l, z + .2, -.2), P(0, z + .2, -.2)], 'stein')


def dachkamm(B, p, q, h=1.1):
    """Durchbrochener Kamm auf dem First"""
    if B.st:
        return
    n = max(1, round(math.dist(p, q) / 1.1))
    B.q([(p[0], p[1], p[2] - .05), (q[0], q[1], q[2] - .05), (q[0], q[1], q[2] + h), (p[0], p[1], p[2] + h)], 'kamm', [(0, .36), (n, .36), (n, .97), (0, .97)])


def daecher(B):
    N, st = B.N, B.st
    k = (FI - TR - .2) / (BM - .35)
    t, z0 = BM - .35, TR + .15
    ys, yv0, yv1 = TY + 8., Q1 + .35, Q2 - .35
    ym = (Q1 + Q2) / 2
    kq = (FI - z0) / (yv1 - ym)
    # Langhaus und Chor
    for s in (1, -1):
        f = lambda *p: N.schraeg([(s * x, y, z) for x, y, z in (p if s > 0 else p[::-1])], 'dach')
        f((t, ys, z0), (t, yv0, z0), (0, ym, FI), (0, ys, FI))
        f((t, yv1, z0), (t, YC - 1.9, z0), (0, YC - 1.9, FI), (0, ym, FI))
        f((t, yv0, z0), (QX - .5, yv0, z0), (QX - .5, ym, FI), (0, ym, FI))
        f((QX - .5, yv1, z0), (t, yv1, z0), (0, ym, FI), (QX - .5, ym, FI))
    r = BM / math.cos(math.radians(15)) - .36
    for w0, w1 in zip(WI, WI[1:]):
        a, b = rad(w0, r), rad(w1, r)
        N.schraeg([(*b, z0), (*a, z0), (0, YC - 1.9, FI)], 'dach', kantig=True)
    dachkamm(B, (0, ys, FI), (0, YC - 1.9, FI))
    dachkamm(B, (-QX + 1, ym, FI), (QX - 1, ym, FI))
    if st < 2:  # vergoldetes Kreuz über dem Chor
        x, y = 0, YC - 1.9
        N.quader(-.09, y - .09, FI, .09, y + .09, FI + 5.6, 'gold', ohne='u')
        N.quader(-.95, y - .08, FI + 3.9, .95, y + .08, FI + 4.1, 'gold')
        N.dreh([(.0, FI + .9), (.42, FI + 1.3), (0, FI + 1.7)], 'gold', n=6, mitte=(x, y), zu=False)
    if st == 0:  # kleine Luken in den Dachflächen
        for s in (1, -1):
            for y in [-40, -34, -27, -21, -14, -8, 26, 32, 38, 44, 50]:
                for q in (.28, .62):
                    x, z = t * (1 - q), z0 + (FI - z0) * q
                    N.flaeche([(s * (x + .28), y - .28, z - .1), (s * (x + .28), y + .28, z - .1), (s * (x + .28), y, z + .55)][::s], 'dach')


def querhaus(B):
    N, st = B.N, B.st
    ym = (Q1 + Q2) / 2
    fx = [BM, 15.1, 22.8, 30.6, QX]
    for s in (1, -1):
        d = (s, 0.)
        for y, o in ((Q0, -1), (Q3, 1)):  # Seitenschiffe des Querhauses, Außenwand neben dem Langhaus
            e = (0., o)
            for x0, x1 in ((BA, 30.6), (30.6, QX)):
                a, b = wandlage((s * (x0 + x1) / 2, y), e, (x1 - x0) / 2)
                fensterwand(B, a, b, TIEF, TS, [joch_fenster((x1 - x0) / 2)])
                if st < 2:
                    ringzug(B, a, b, TS, .4, .6)
                    B.bruestung([a, b], TS + .2, 1.35, .3)
            yi = Q1 if o < 0 else Q2
            for x0, x1 in zip(fx, fx[1:]):
                a, b = wandlage((s * (x0 + x1) / 2, yi), e, (x1 - x0) / 2)
                fensterwand(B, a, b, TS - .3, TR, [obergaden((x1 - x0) / 2)])
                if st < 2:
                    ringzug(B, a, b, TR, .45, .7)
                    B.bruestung([a, b], TR + .2, 1.5, .35)
            yw = lambda t: ym + o * t   # Abstand von der Achse des Querhauses
            strebefuss(B, s * 30.6, ym, e, 1.9, abs(Q0 - ym) - .2, abs(Q0 - ym) + 2.2)
            for x in (15.1, 22.8, 30.6):
                pfeilerbuendel(B, s * x, ym, e, abs(Q0 - ym) - 1.1, abs(Q0 - ym) + 1.1, 17.5, 34., 47.5, b=1.6, reich=1)
                if st < 2:
                    for za, zi in ((25.4, 31.6), (33., 39.4)):
                        B.strebebogen(s * x, ym, e, abs(Q0 - ym) - 1.1, za, 7.7, zi)
            for x in fx[1:-1]:
                if st < 2:
                    B.fiale(s * x, yi + o * .5, 43., .95, 11.5, schaft=.4)
            # Dach des Seitenschiffs: Sattel längs des Arms
            y0, y1 = (Q0, Q1) if o < 0 else (Q2, Q3)
            m = (y0 + y1) / 2
            f = lambda *p: N.schraeg([(s * x, yy, z) for x, yy, z in (p if s > 0 else p[::-1])], 'dach')
            f((BM, y0 + .1, TS + .3), (QX - .4, y0 + .1, TS + .3), (QX - .4, m, 24.4), (BM, m, 24.4))
            f((QX - .4, y1 - .1, TS + .3), (BM, y1 - .1, TS + .3), (BM, m, 24.4), (QX - .4, m, 24.4))
        stirn(B, s, d, ym)


def stirn(B, s, d, ym):
    """Querhausfront: Mitte mit Portal, großem Fenster und Giebel zwischen zwei hohen Pfeilern; seitlich je ein Portal und ein Fensterband, darüber Strebebögen"""
    st, N = B.st, B.N
    a, b = wandlage((s * QX, ym), d, 7.7)
    P = fensterwand(B, a, b, TIEF, 22., [])
    P = fensterwand(B, a, b, 22., TR + .8, [dict(u=7.7, gross=1, z=22.6, b=10.2, h=11.6, bi=8.0, tief=1.6, sohle=.4, teil=(27., 28.2), wimp=dict(w=6.1, z0=36.2, z1=54.4, v=.9, frei=47.))])
    if st < 2:
        B.bruestung([P(.8, 0)[:2], P(14.6, 0)[:2]], TR + 1., 1.7, .4)
        B.bruestung([P(.8, 0)[:2], P(14.6, 0)[:2]], 22.2, 1.4, .45)
        vorbau(B, (s * (QX + 2.4), ym), d, 6.3, 10.4, 2.4, 4.2, 6.9, 2.9, 24.4, 5.2)
    giebelfeld(B, *wandlage((s * (QX - .6), ym), d, 7.2), TR + .6, 65.2, 5.2)
    for o in (-1, 1):  # hohe Pfeiler neben dem Mittelfeld, Eckpfeiler außen
        y = ym + o * 8.0
        B.pfeiler(0, y, d, TIEF, 21.5, 2.9, QX - .6, QX + 4., einheit=1.45, hinten=False, dach=1.)
        B.pfeiler(0, y, d, 21.5, 47.5, 2.7, QX - 1.4, QX + 1.9, einheit=1.35)
        B.fiale(s * (QX + .2), y, 47.5, 2.5, 23., schaft=.52)
        if st == 0:
            for t, q in ((QX + 2.2, 0), (QX + 1.6, 1.25), (QX + 1.6, -1.25)):
                B.fiale(s * t, y + q, 36.5, .95, 17., schaft=.62, blume=False)
            for q in (-.7, .7):
                B.fiale(s * (QX + 3.2), y + q, 21.5, 1.1, 10.5, schaft=.45, blume=False)
        y = ym + o * 14.6
        B.pfeiler(0, y, d, TIEF, 21.5, 2.7, QX - .6, QX + 4., einheit=1.35, hinten=False, dach=1.)
        pfeilerbuendel(B, 0, y, d, QX - 1.2, QX + 1.6, 21., 34., 48., b=2.3, reich=2)
        if st == 0:
            B.fiale(s * (QX + 3.1), y, 21.5, 1.3, 11., schaft=.45)
        # Seitenfeld: Portal, Fensterband, Brüstung, dahinter die Bögen zur Mitte
        yf = ym + o * 11.4
        a, b = wandlage((s * QX, yf), d, 3.6)
        P = fensterwand(B, a, b, TIEF, 26., [dict(u=3.6, z=18.6, b=4.6, h=3., bi=3.7, tief=.8, sohle=.2)] if st < 2 else [])
        if st < 2:
            B.q([P(7.2, 19, -1.2), P(0, 19, -1.2), P(0, 26, -1.2), P(7.2, 26, -1.2)], 'quader')
            B.q([P(0, 26, 0), P(7.2, 26, 0), P(7.2, 26, -1.2), P(0, 26, -1.2)], 'stein')
            B.bruestung([P(.6, 0)[:2], P(6.6, 0)[:2]], 26., 1.4, .2)
            vorbau(B, (s * (QX + 1.7), yf), d, 2.4, 8.4, 1.6, 2.1, 5.5, 1.5, 15.6, 2.55)
            for za, zi in ((27., 32.6), (34., 40.4)):
                B.strebebogen(s * (QX - .4), ym, (0., o), 13.3, za, 8.8, zi, b=.8)


def chorschluss(B):
    """Umgang, sieben Kapellen, zwei Kränze Pfeiler, doppelte Bögen zum Hochchor"""
    N, st = B.N, B.st
    ra, rf, ri = 17.9, 19.6, BM / math.cos(math.radians(15))
    vier = math.radians(6.6)
    for k in range(7):
        w0, w1 = WI[k], WI[k + 1]
        m = (w0 + w1) / 2
        # Hochchor
        a, b = rad(w1, ri), rad(w0, ri)
        l = math.dist(a, b)
        fensterwand(B, a, b, TS - .3, TR, [obergaden(l / 2, 3.3, 2.7) | {'bahnen': 2, 'tief': .7}])
        if st < 2:
            ringzug(B, a, b, TR, .45, .7)
            B.bruestung([a, b], TR + .2, 1.5, .35)
        # Kapelle: drei Seiten
        ecken = [rad(w1, ra), rad(m + vier, rf + .5), rad(m - vier, rf + .5), rad(w0, ra)]
        dachring = []
        for i in range(3):
            a, b = ecken[i], ecken[i + 1]
            l = math.dist(a, b)
            fensterwand(B, a, b, TIEF, TS - .4, [dict(u=l / 2, z=3.4, b=min(3.3, l * .72), h=9.6, bi=min(2.6, l * .56), tief=.8, bahnen=2)])
            if st < 2:
                ringzug(B, a, b, TS - .4, .4, .6)
                B.bruestung([a, b], TS - .2, 1.3, .3)
        sp = rad(m, 14.6)
        for i in range(3):
            a, b = ecken[i], ecken[i + 1]
            N.schraeg([(*a, TS), (*b, TS), (*sp, 25.2)], 'dach')
        inn = [rad(w1, ri), rad(w0, ri)]
        N.schraeg([(*ecken[3], TS), (*inn[1], 22.4), (*sp, 25.2)], 'dach')
        N.schraeg([(*inn[0], 22.4), (*ecken[0], TS), (*sp, 25.2)], 'dach')
        N.schraeg([(*inn[1], 22.4), (*inn[0], 22.4), (*sp, 25.2)], 'dach')
        for q in (vier, -vier):  # Strebepfeiler der Kapelle
            e = (math.sin(m + q), math.cos(m + q))
            strebefuss(B, 0, YC, e, 1.35, rf - .8, rf + 2.1, 15.6)
            if st < 2:
                B.fiale(*rad(m + q, rf + 1.1), 15.8, 1.1, 9.2, ax=e, schaft=.4, unten=True)
    for q in ([(BA, JC[-1]), (13., JC[-1])], [(-13., JC[-1]), (-BA, JC[-1])]):  # Stirn des letzten Chorjochs neben der ersten Kapelle
        fensterwand(B, *q, TIEF, TS + .3, [])
    for k, w in enumerate(WI):  # große Pfeiler zwischen den Kapellen
        e = (math.sin(w), math.cos(w))
        if 0 < k < 7:
            strebefuss(B, 0, YC, e, 1.9, ra - 1.2, rf + 1.4)
        pfeilerbuendel(B, 0, YC, e, 17.2, 20.2, 17.4, 33., 46.5, b=1.8, reich=2)
        pfeilerbuendel(B, 0, YC, e, 12.4, 14.4, 19., 34.5, 48., b=1.45, reich=1)
        if st < 2:
            for ta, za, ti, zi in ((17.2, 22., 14.4, 26.2), (17.2, 28.4, 14.4, 32.6), (12.4, 25.4, ri, 31.6), (12.4, 33., ri, 39.4)):
                B.strebebogen(0, YC, e, ta, za, ti, zi)
            B.fiale(*rad(w, ri + .5), 43., .95, 11.5, ax=e, schaft=.4)


def dachreiter(B):
    """Heller Dachreiter über der Vierung: Achteck mit offener Laterne, Wimpergkranz, geschuppter Helm, Stern"""
    N, st, ym = B.N, B.st, (Q1 + Q2) / 2
    c = (0, ym)
    if st == 2:
        B.eck([(2.9, FI - 5.5), (2.5, 78.), (0., 107.)], 'blei', c, 5)
        return
    B.eck([(3.0, FI - 5.5), (2.75, 63.5), (2.75, 66.5), (3.1, 66.9), (3.1, 67.3)], 'blei', c)
    o8 = B.ringn(2.45, c)
    for k in range(8):
        a, b = o8[k], o8[(k + 1) % 8]
        l = math.dist(a, b)
        d = ((a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1])
        P = B.lage(a, b)
        if st < 2:  # Pfosten, dazwischen offen; oben Spitzbogenblende
            e = (a[0] - c[0], a[1] - c[1])
            r = math.hypot(*e)
            e = (e[0] / r, e[1] / r)
            f = lambda s, t, z: (a[0] - e[1] * s + e[0] * t, a[1] + e[0] * s + e[1] * t, z)
            for (s0, t0), (s1, t1) in (((-.3, .35), (.3, .35)), ((.3, .35), (.3, -.3)), ((.3, -.3), (-.3, -.3)), ((-.3, -.3), (-.3, .35))):
                B.q([f(s0, t0, 67.2), f(s1, t1, 67.2), f(s1, t1, 77.4), f(s0, t0, 77.4)], 'blei')
            li = [(l / 2 + x, 74.6 + y) for x, y in bogenlinie(l / 2 - .32, n=3)]
            for q in ([P(0, 74.6), *[P(x, z) for x, z in li], P(l / 2, 78.2), P(0, 78.2)], [P(l / 2, 78.2), *[P(l - x, z) for x, z in li[::-1]], P(l, 74.6), P(l, 78.2)]):
                B.q(q, 'blei')
                B.q(q[::-1], 'blei')
            B.q([P(-.1, 77.6, .25), P(l + .1, 77.6, .25), P(l / 2, 81.4, .1)], 'blei')
            B.q([P(l + .1, 77.6, .25), P(-.1, 77.6, .25), P(l / 2, 81.4, .1)], 'blei')
            if st == 0:
                x, y = a[0] + e[0] * .35, a[1] + e[1] * .35
                N.dreh([(.36, 77.), (.3, 79.4), (.42, 79.6), (0., 83.)], 'blei', n=4, mitte=(x, y), zu=False)
        else:
            B.q([P(0, 67), P(l, 67), P(l, 78.2), P(0, 78.2)], 'blei')
    B.eck([(1.2, 67.2), (1.0, 78.)], 'blei', c)  # Kern der Laterne
    N.flaeche([(x, y, 67.3) for x, y in o8], 'blei')
    prof = [(2.3, 78.)]
    if st == 0:
        for z in range(80, 104, 3):  # Kränze kleiner Blätter
            r = 2.3 * (106. - z) / 28.
            prof += [(r, z - .25), (r + .20, z), (r * .985, z + .12)]
    prof += [(.14, 105.6)]
    B.eck(prof, 'blei', c)
    if st < 2:
        N.dreh([(0, 105.4), (.45, 105.9), (0, 106.4)], 'gold', n=6, mitte=c, zu=False)
        N.quader(-.05, ym - .05, 106.2, .05, ym + .05, 108.2, 'gold', ohne='u')
        for k in range(4):  # Stern
            w = math.pi / 4 * k
            x, z = math.cos(w), math.sin(w)
            N.flaeche([(-x * .8, ym, 108.3 - z * .8), (z * .16, ym - .06, 108.3 - x * .16), (x * .8, ym, 108.3 + z * .8), (-z * .16, ym + .06, 108.3 + x * .16)], 'gold')


def walmdach(B, x0, y0, x1, y1, z0, z1, ue=.35):
    """Bleigedecktes Walmdach, First entlang der längeren Seite"""
    x0, y0, x1, y1 = x0 - ue, y0 - ue, x1 + ue, y1 + ue
    b = min(x1 - x0, y1 - y0) / 2 * .92
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    f = ((x0 + b, my, z1), (x1 - b, my, z1)) if x1 - x0 > y1 - y0 else ((mx, y0 + b, z1), (mx, y1 - b, z1))
    e = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    for q in ([e[0], e[1], f[1], f[0]], [e[1], e[2], f[1]], [e[2], e[3], f[0], f[1]], [e[3], e[0], f[0]]) if x1 - x0 > y1 - y0 else ([e[0], e[1], f[0]], [e[1], e[2], f[1], f[0]], [e[2], e[3], f[1]], [e[3], e[0], f[0], f[1]]):
        B.N.schraeg(q, 'dach', kantig=True)


def sakristei(B):
    """Sakristei nördlich des Chors: gelber Sandstein, Spitzbogenfenster, zwei Walmdächer aus Blei, Treppentürmchen an der Ostseite"""
    st, zt = B.st, 11.4
    xw, xo, y0, ym, y1 = -46., -27.4, 29.5, 42.1, 53.8  # xw = Nordseite, y1 = Ostseite
    f = lambda u, b=3., h=4.6, z=2.8: dict(u=u, z=z, b=b, h=h, bi=b * .74, tief=.6, bahnen=2, sohle=.3)
    for a, b, fen in (((xo, y1), (xw, y1), [f(4.6), f(10.6)]), ((xw, y1), (xw, ym), [f(3.4, 2.4), f(8.2, 2.4)]), ((xw, ym), (-39.4, ym), []), ((-39.4, ym), (-39.4, y0), [f(6.3)]), ((xo, y0), (xo, y1), [])):
        fensterwand(B, a, b, TIEF, zt, fen, mat='gelb')
        if st < 2:
            B.profil([a, b], [(0, zt - .5), (.35, zt - .1), (.35, zt + .15), (0, zt + .2)] if st == 0 else [(0, zt - .4), (.35, zt + .1), (0, zt + .2)], 'stein', False)
    walmdach(B, -39.4, y0, xo + 3., y1 - 4., zt + .1, 18.2)
    walmdach(B, xw, ym, xo, y1, zt + .1, 18.6)
    if st == 2:
        return
    for x, y, d in ((xw, y1, (-.7071, .7071)), (xw, ym, (-1., 0.)), (-33.2, y1, (0., 1.))):
        B.pfeiler(x, y, d, TIEF, 8.6, 1.1, -.3, 1.1, dach=1., hinten=False, glatt=True)
    c, n = (-42.6, y1 + .7), 8 if st == 0 else 6
    B.N.dreh([(1.5, TIEF), (1.5, 7.2)], 'gelb', n=n, mitte=c, zu=False)
    B.N.dreh([(1.75, 7.1), (0, 10.6)], 'dach', n=n, mitte=c, zu=False)


def fern(B):
    """Umriss aus der Ferne: Türme, Dächer, Reihen der Strebepfeiler, Fenster als Flächen"""
    N = B.N

    def q(pts, mat, uv=None):  # Fenster kommen auch ins Urbild: der Backstrahl soll die Scheibe treffen, nicht Pfeiler und Nischen dahinter
        for n in (N, B.urbild()) if mat == 'fenster' else (N,):
            n.flaeche(pts, mat, uv=uv)

    def turmfenster(P, u, z, w, h, v=.1):
        q([P(u - w, z, v), P(u + w, z, v), P(u + w, z + h, v), P(u, z + h + w * 1.6, v), P(u - w, z + h, v)], 'fenster', [(0, .01), (1, .01), (1, .49), (.5, .49), (0, .49)])
        if z < 70:
            q([P(u - w * 1.4, z + h + w, v + .3), P(u + w * 1.4, z + h + w, v + .3), P(u, z + h + w * 5.2, v + .3)], 'blende', [(.02, .66), (.48, .66), (.25, .98)])

    def stachel(x, y, z0, z1, r, ax=(1., 0.)):
        e = [(x + ax[0] * i * r - ax[1] * j * r, y + ax[1] * i * r + ax[0] * j * r) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for a, b in zip(e, e[1:] + e[:1]):
            q([(*a, z0), (*b, z0), (x, y, z1)], 'stein')
    for s in (1, -1):
        cx = s * TX
        for d in ((0, -1), (s, 0), (0, 1), (-s, 0)):
            for z0, z1, k0, k1 in ((TIEF, S2, 11.9, 11.4), (S2, S3, 11.1, 10.5), (S3, 90., 10.1, 8.9)):
                a, b = wandlage((cx + d[0] * k0, TY + d[1] * k0), d, k0)
                a1, b1 = wandlage((cx + d[0] * k1, TY + d[1] * k1), d, k1)
                q([(*a, z0), (*b, z0), (*b1, z1), (*a1, z1)], 'blende', [(0, .02), (5, .02), (5, .24), (0, .24)])
                P = B.lage(a, b)
                if z0 == S2:
                    turmfenster(P, k0, 47.6, 2.6, 14.)
                elif z0 == S3:
                    turmfenster(P, k0, 73., 2.4, 11.)
                elif d[0] != -s:
                    for u in (k0 - 3.75, k0 + 3.75):
                        turmfenster(P, u, 24.4, 2.3, 11.)
        for ix in (1, -1):
            for iy in (1, -1):
                stachel(cx + ix * 8.5, TY + iy * 8.5, 86., 101.8, 1.9)
        r = lambda z: (4.45 + (123.65 - z) * .160) / math.cos(math.pi / 8)
        N.dreh([(r(S4 - 8), S4 - 8), (r(144.9), 144.9)], 'helmfern', n=8, mitte=(cx, TY), zu=False)
        N.dreh([(.9, 144.9), (2.4, 150.6), (.6, 152.6), (1.1, 155.), (0, 157.4)], 'stein', n=4, mitte=(cx, TY), zu=False)
        # Langseiten
        ym = (Q1 + Q2) / 2
        for y0, y1, ls in ((JN[0], Q0, JN), (Q3, JC[-1], JC)):
            a, b = wandlage((s * BA, (y0 + y1) / 2), (s, 0), (y1 - y0) / 2)
            q([(*a, TIEF), (*b, TIEF), (*b, TS + 1), (*a, TS + 1)], 'quader')
            c, e = wandlage((s * BM, (y0 + y1) / 2), (s, 0), (y1 - y0) / 2)
            q([(*a, TS + 1), (*b, TS + 1), (*e, 24.), (*c, 24.)], 'dach')
            for y2, y3 in zip(ls, ls[1:]):
                m, w = (y2 + y3) / 2, 2.6
                for x, z0, z1 in ((BA + .1, 4., 14.5), (BM + .1, 24., 41.)):
                    a, b = wandlage((s * x, m), (s, 0), w)
                    q([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], 'fenster', [(0, .01), (1, .01), (1, .9), (0, .9)])
        a, b = wandlage((s * BM, (JN[0] + YC) / 2), (s, 0), (YC - JN[0]) / 2)
        q([(*a, TS), (*b, TS), (*b, TR + 1), (*a, TR + 1)], 'quader')
        for y in JN[1:-1] + JC[1:-1]:
            reihe(B, (s * BM, y), (s, 0.), BA - BM, 3.2)
        # Querhaus
        for o in (1, -1):
            for y, z0, z1 in ((ym + o * 7.7, TS, TR + 1), (ym + o * 15.35, TIEF, TS + 1)):
                a, b = wandlage((s * (BM + QX) / 2, y), (0, o), (QX - BM) / 2)
                q([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], 'quader')
            a, b = wandlage((s * (BM + QX) / 2, ym + o * 15.35), (0, o), (QX - BM) / 2)
            c, e = wandlage((s * (BM + QX) / 2, ym + o * 7.7), (0, o), (QX - BM) / 2)
            q([(*a, TS + 1), (*b, TS + 1), (*e, 24.), (*c, 24.)], 'dach')
            for x in (18.6, 30.6):
                reihe(B, (s * x, ym + o * 7.7), (0., o), 7.6, 2.2)
            B.pfeiler(0, ym + o * 8., (s, 0.), TIEF, 48., 2.8, QX - 1., QX + 2.6, einheit=1.4, deckel=False)
            stachel(s * (QX + .4), ym + o * 8., 46., 70.5, 1.5)
            stachel(s * (QX + .4), ym + o * 14.6, 30., 48., 1.5)
        a, b = wandlage((s * QX, ym), (s, 0), 16.)
        q([(*a, TIEF), (*b, TIEF), (*b, 24.), (*a, 24.)], 'blende', [(0, .02), (7, .02), (7, .24), (0, .24)])
        a, b = wandlage((s * QX, ym), (s, 0), 7.7)
        q([(*a, 24.), (*b, 24.), (*b, 47.), (s * QX, ym, 69.5), (*a, 47.)], 'blende', [(0, .02), (3, .02), (3, .14), (1.5, .24), (0, .14)])
        turmfenster(B.lage(a, b), 7.7, 25., 4.4, 9.5)
    a, b = wandlage((0, TY - 8.), (0, -1), 6.)
    q([(*a, TIEF), (*b, TIEF), (*b, 47.), (0, a[1], 65.), (*a, 47.)], 'blende', [(0, .02), (2.5, .02), (2.5, .14), (1.2, .24), (0, .14)])
    turmfenster(B.lage(a, b), 6., 25., 3.4, 8.)
    ri = BM / math.cos(math.radians(15))
    for w0, w1 in zip(WI, WI[1:]):  # Chorschluss
        a, b, c, e = rad(w1, 19.6), rad(w0, 19.6), rad(w1, ri), rad(w0, ri)
        q([(*a, TIEF), (*b, TIEF), (*b, TS + 1), (*a, TS + 1)], 'quader')
        q([(*a, TS + 1), (*b, TS + 1), (*e, 24.), (*c, 24.)], 'dach')
        q([(*c, TS), (*e, TS), (*e, TR + 1), (*c, TR + 1)], 'fenster', [(0, .01), (.7, .01), (.7, .9), (0, .9)])
        l = math.dist(a, b)
        P = B.lage(a, b)
        q([P(l * .25, 4, .1), P(l * .75, 4, .1), P(l * .75, 15, .1), P(l * .25, 15, .1)], 'fenster', [(0, .01), (1, .01), (1, .9), (0, .9)])
    for w in WI:
        reihe(B, rad(w, ri), (math.sin(w), math.cos(w)), 11.6, 2.4)


def reihe(B, p, d, l, t):
    """Strebepfeiler mit Spitze und ein Bogen zur Hochwand, aus der Ferne: p an der Hochwand, l bis zum Pfeiler, t dessen Tiefe"""
    k, qx = 1., (-d[1], d[0])
    P = lambda s, r, z: (p[0] + d[0] * r + qx[0] * s, p[1] + d[1] * r + qx[1] * s, z)
    for (s0, r0), (s1, r1) in (((-k, l + t), (k, l + t)), ((k, l + t), (k, l)), ((-k, l), (-k, l + t))):
        B.q([P(s0, r0, TIEF), P(s1, r1, TIEF), P(s1, r1, 33.), P(s0, r0, 33.)], 'blende', [(0, .02), (.6, .02), (.6, .24), (0, .24)])
    e = [(-k, l), (-k, l + t), (k, l + t), (k, l)]
    for a, b in zip(e[::-1], e[::-1][1:] + e[::-1][:1]):
        B.q([P(*a, 33.), P(*b, 33.), P(0, l + t / 2, 46.5)][::-1], 'stein')
    f = [P(0, l, 30.), P(0, 0, 40.), P(0, 0, 43.), P(0, l, 34.)]
    B.q(f, 'stein')
    B.q(f[::-1], 'stein')


def dom(M, name, st):
    B = Gotik(M, name, st, hoch=1.2)
    if st == 2:
        fern(B)
        daecher(B)
        dachreiter(B)
        return B.N
    for s in (1, -1):
        turm(B, s)
    mitte_west(B)
    schiff(B, JN, False)
    schiff(B, JC, True)
    for s in (1, -1):
        for y in JN[1:-1] + JC[1:-1]:
            strebewerk(B, s, y, y > 0)
        for y in JN[1:-1] + JC[1:-1]:
            if st < 2:
                B.fiale(s * (BM + .5), y, 43., .95, 11.5, schaft=.4)
    querhaus(B)
    chorschluss(B)
    daecher(B)
    dachreiter(B)
    sakristei(B)
    return B.N


def welt(x, y):
    c, s = math.cos(R(NORD)), math.sin(R(NORD))
    return [round(LON + (x * c + y * s) / (111320 * math.cos(R(LAT))), 7), round(LAT + (y * c - x * s) / 110950, 7)]


def russ(k, c):
    """Ruß auf dem Trachyt: sitzt schwarz in Kehlen, Nischen und unter Gesimsen, wo der Regen nicht hinkommt; freie Flächen sind hell, nur einzelne Bahnen und Flecken laufen darüber. Nach oben wird der Stein insgesamt dunkelbraun: Fotos der Westseite 121 auf Fensterhöhe, 90 bis 95 an Achteck und Helmen"""
    schutz = k.math('SUBTRACT', 1., k.ritzen(2.2))
    w = k.plus(k.plus(k.mal(k.rauschen(.16, 3, versatz=21.), .24), k.mal(k.rauschen(.9, 3, sx=1, sy=.09, versatz=17.), .32)), k.mal(schutz, .56))
    c = k.mix(k.spanne(k.y, 42., 112., 0., .58, weich=True), c, (.100, .076, .058))
    return k.mix(k.spanne(k.plus(w, k.spanne(k.y, 10., 125., 0., .06)), .375, .62, 0., .90, weich=True), c, (.038, .030, .023))


def koelner_dom(lib, aus):
    M = Mal('cologne-cathedral', lib, aus, name='Kölner Dom', gross=3.2, atlas=(2048, 1024, 512), glatt=28.)
    stein = dict(hell=.72, farbe=(1.13, .98, .88), schmutz=.44, var=.26, streifen=.56, patina=.30, mehr=russ, kante=.0, dreck=(.050, .043, .034))
    stoffe_gotik(M, stein, gitterhell=.68)
    M.foto('kamm', 'Rock019', 3., einfarbig=True, gitter=(4, 1., .12, .06), hell=.12, farbe=(1.05, 1., .9), dichte=.4, kante=0)
    M.foto('helmfern', 'Rock019', 3., einfarbig=True, **{**stein, 'hell': .42})
    M.foto('dach', 'eu_schar', 2.6, einfarbig=True, hell=.40, farbe=(.93, 1., 1.06), schmutz=.2, var=.07, streifen=.30, patina=.06, kante=0, dreck=(.20, .20, .19), rau=1.1)
    M.foto('gelb', 'eu_quader', 4.8, einfarbig=True, hell=.36, farbe=(1.18, 1., .66), schmutz=.6, var=.2, streifen=.5, patina=.12, kante=0, dreck=(.09, .075, .05))
    M.farbton('blei', (.42, .45, .47), rau=.6, schmutz=.5, var=.1, streifen=.35, kante=0, dichte=1.)
    M.farbton('holz', (.055, .050, .036), rau=.5, schmutz=.4, var=.15, streifen=.2, kante=0, dichte=2.)
    M.farbton('gold', (.72, .50, .13), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=1.5)
    nah = None
    for st in (0, 1, 2):
        n = kappe(dom(M, 'dom%d' % st, st), (10 ** 6, 7950, 990)[st], fern=st == 2)
        nah = nah or n
        ur = getattr(M, 'urnetze', {}).get(st)
        M.stufe(st, n, quelle=[M.objekt(nah, 'nah%d' % st), M.objekt(ur, 'scheiben%d' % st)] if ur and hasattr(M, 'objekt') else None, kaefig=(.12, .5, 1.6)[st])
    U = [(-31.5, -70.5), (31.5, -70.5), (31.5, -44), (28.4, -43), (28.4, -9), (45, -9), (45, 28.5), (29, 28.5), (28.5, 52), (24, 63), (17, 71), (6, 76.5), (-6, 76.5), (-17, 71), (-24, 63), (-28.5, 57), (-48, 57), (-48, 28.5), (-45, -9), (-28.4, -9), (-28.4, -43), (-31.5, -44)]
    M.fertig(LAT, LON, NORD, wikidata='Q4176', name_lokal='Kölner Dom', sicht=9000, hoehe=56.5, grund=[welt(x, y) for x, y in U], eben={'ring': [welt(x, y) for x, y in U], 'hoehe': 56.5, 'rand': 4., 'saum': 30.})


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['koelner_dom']):
        globals()[w](a[0], a[1])
