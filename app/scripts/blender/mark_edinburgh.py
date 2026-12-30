# Edinburgh (Strecke edinburgh): Burg auf ihrem Felsen, St Giles mit der Kronenkuppel, The Hub (Tolbooth Kirk), Tron Kirk, Holyrood Palace, Scott Monument.
# Maße: Umrisse und Teilhöhen aus OpenStreetMap, Rest an Fotos abgegriffen (nur angesehen). Achsen je Bau in der ersten Zeile der Funktion; z = 0 Boden.
# Aufruf: blender -b --factory-startup -P mark_edinburgh.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_bau import balustrade, docken, eckig, front, gebaelk, saeule, welt  # noqa: E402
from mark_teile_nord import abschluss, brustwehr, eck8, fels, fiale, flaechig, gauben, huelle, kreisring, raster, rechteck, satt, schornstein, seiten, spitze, spitzfenster, strebe  # noqa: E402
from typ_kirchen import UNTEN, rund, tuer  # noqa: E402

SAND = dict(einfarbig=True, schmutz=.55, var=.12, streifen=.5, patina=.12, dreck=(.07, .062, .052))


def stoffe(M, hell=.24, farbe=(1.24, 1., .76), fels_=False):
    """Craigleith-Sandstein, graubraun und in den Fugen verrußt; schottischer Schiefer; Blei"""
    M.foto('stein', 'sandstone_blocks_05', 2.4, hell=hell, farbe=farbe, **SAND)
    M.foto('dach', 'roof_slates_02', 2.4, einfarbig=True, hell=.085, farbe=(.97, 1., 1.06), schmutz=.35, var=.16, patina=.15, streifen=.25)
    M.farbton('glas', (.020, .026, .034), rau=.08, glanz=1.)
    M.farbton('unter', (.10, .092, .08), rau=.85)
    M.farbton('dunkel', (.014, .013, .012), rau=.95)
    M.farbton('blei', (.17, .175, .18), rau=.6, var=.15, streifen=.4)
    M.farbton('weiss', (.55, .54, .50), rau=.5)
    M.farbton('holz', (.10, .030, .022), rau=.6)
    M.farbton('laden', (.055, .02, .016), rau=.7)
    docken(M, hell=hell, farbe=farbe)
    M.farbton('gold', (.75, .53, .14), rau=.3)
    M.farbton('uhr', (.02, .024, .04), rau=.4)
    if fels_:
        M.foto('fels', 'cliff_side', 14., einfarbig=True, streu=True, hell=.085, farbe=(1.18, 1., .80), schmutz=.4, var=.25, streifen=.45, moos=.2, dreck=(.05, .048, .035))
        M.foto('gras', 'Grass001', 3., einfarbig=True, streu=True, hell=.085, farbe=(.92, 1.15, .42), schmutz=.2, var=.25)


# ---------- St Giles ----------
def krone(B, c, r, z, spitz):
    """Kronenkuppel: acht Bogenrippen von Ecken und Seitenmitten zur mittleren Fiale"""
    N, st = B.N, B.st
    n = (7, 4, 3)[st]
    for k in range(8):
        w = math.pi / 4 * k
        R = r * (1.36 if k % 2 else 1.)
        dx, dy = math.cos(w), math.sin(w)
        qx, qy = -dy, dx
        zh = 7.6 if k % 2 else 7.2
        b = .42 if k % 2 else .34
        aus, inn = [], []
        for i in range(n + 1):
            t = math.pi / 2 * i / n
            aus.append((R * math.cos(t) * .93 + .55, z + zh * math.sin(t) + .85 * i / n + .25))
            inn.append((max(.3, (R - .75) * math.cos(t) * .95 + .3), z + (zh - .7) * math.sin(t) - .1))
        Q = lambda p, s: (c[0] + dx * p[0] + qx * s, c[1] + dy * p[0] + qy * s, p[1])
        for i in range(n):
            N.flaeche([Q(aus[i], -b), Q(aus[i], b), Q(aus[i + 1], b), Q(aus[i + 1], -b)], 'stein')
            N.flaeche([Q(inn[i], b), Q(inn[i], -b), Q(inn[i + 1], -b), Q(inn[i + 1], b)], 'stein')
            N.flaeche([Q(inn[i], -b), Q(aus[i], -b), Q(aus[i + 1], -b), Q(inn[i + 1], -b)], 'stein')
            N.flaeche([Q(aus[i], b), Q(inn[i], b), Q(inn[i + 1], b), Q(aus[i + 1], b)], 'stein')
            if st == 0 and i:
                p = Q(((aus[i][0] + aus[i + 1][0]) / 2, (aus[i][1] + aus[i + 1][1]) / 2 - .1), 0)
                spitze(B, p[0], p[1], p[2], p[2] + 1.5, .36, 'stein')
        fiale(B, c[0] + dx * R, c[1] + dy * R, z - .3, .95 if k % 2 else .75, 5.6 if k % 2 else 4.4)
    zk = z + 7.6
    fiale(B, c[0], c[1], zk, 1.5, spitz - zk, schaft=.42)
    if st == 0:
        for k in range(4):
            fiale(B, c[0] + 1.05 * math.cos(math.pi / 2 * k), c[1] + 1.05 * math.sin(math.pi / 2 * k), zk, .5, 3.6)
        B.N.dreh([(0, zk - 1.2), (1.5, zk - .3), (1.5, zk + .5), (1.0, zk + .5)], 'stein', n=8, mitte=c, zu=False)
        B.kreuz(c[0], c[1], spitz - .1, 1.4, 'gold', .2)


def giles(B):
    N, st = B.N, B.st
    X0, X1, Y0, Y1, SX0, SX1 = -15., 16., -32., 30.5, -9.5, 1.3                      # Seitenschiffe, Mittelschiff
    H, HK, F, cx = 10.6, 17.6, 21.6, -4.1
    fe = lambda u, b=3., z=2.6, h=3.6: spitzfenster(u, z, b, h)
    # Seitenschiffe: Nord (x = X0, zur Straße), Süd, je zwei Stücke neben dem Querhaus
    for a, b, n in (((X0, -7.6), (X0, Y0), 4), ((X0, Y1), (X0, 3.1), 5), ((X1, Y0), (X1, -7.), 4), ((X1, 3.1), (X1, Y1), 5)):
        L = math.dist(a, b)
        ls = [fe(L * (i + .5) / n) for i in range(n)]
        if a == (X0, -7.6) and st < 2:
            ls[0] = tuer(L * .5 / n, 2., 2.6, 'spitz', rahmen=.4)
        B.wand(a, b, H, 'stein', ls)
        for i in range(n + 1):
            strebe(B, a, b, min(max(L * i / n, .5), L - .5), H - .4, 1.35, 1., turm=4.6)
    for a, b in (((X0, Y0), (SX0, Y0)), ((SX1, Y0), (X1, Y0)), ((SX0, Y1), (X0, Y1)), ((X1, Y1), (SX1, Y1))):
        L = math.dist(a, b)
        B.wand(a, b, H, 'stein', [fe(L / 2, min(3., L * .42))] if L < 8 else [fe(L * .28, 2.8), fe(L * .74, 2.8)])
        strebe(B, a, b, .5, H - .4, 1.35, 1., turm=4.6)
        strebe(B, a, b, L - .5, H - .4, 1.35, 1., turm=4.6)
    for ring in ([(X0, -7.6), (X0, Y0), (SX0, Y0)], [(SX0, Y1), (X0, Y1), (X0, 3.1)], [(SX1, Y0), (X1, Y0), (X1, -7.)], [(X1, 3.1), (X1, Y1), (SX1, Y1)]):
        B.gesims(ring, H, v=.25, h=.35, zu=False)
        brustwehr(B, ring, H, 1., .35, zinne=.6, zu=False)
    N.schraeg([(X0 + .3, Y0, H), (SX0, Y0, 13.4), (SX0, Y1, 13.4), (X0 + .3, Y1, H)], 'dach')
    N.schraeg([(X1 - .3, Y1, H), (SX1, Y1, 13.4), (SX1, Y0, 13.4), (X1 - .3, Y0, H)], 'dach')
    # Mittelschiff mit Obergaden, Westgiebel mit großem Fenster und Portal, Ostgiebel
    for a, b in (((SX0, Y1), (SX0, Y0)), ((SX1, Y0), (SX1, Y1))):
        L = math.dist(a, b)
        B.wand(a, b, HK, 'stein', [spitzfenster(L * (i + .5) / 10, 13.9, 1.9, 1.5) for i in range(10) if not 3.4 < i < 5.7], z0=11., sockel=False)
        B.gesims([a, b], HK, v=.2, h=.35, zu=False)
        brustwehr(B, [a, b], HK, .8, .3, zu=False)
    g = F - HK
    W = SX1 - SX0
    B.wand((SX0, Y0 - .3), (SX1, Y0 - .3), HK, 'stein', [tuer(W / 2, 2.5, 2.7, 'spitz', rahmen=.75, tief=1.3), spitzfenster(W / 2, 7.4, 5.6, 5.6, tief=.7)], giebel=g)
    B.wand((SX1, Y1 + .3), (SX0, Y1 + .3), HK, 'stein', [spitzfenster(W / 2, 4.6, 5.6, 7.2, tief=.6)], giebel=g)
    satt(B, (cx, Y0 - .1), (cx, Y1 + .1), W / 2, HK + .12, F + .12, ue=0, og=.35)
    for y in (Y0 - .3, Y1 + .3):
        for x in (SX0 + .2, SX1 - .2):                                               # achteckige Treppentürmchen neben den Giebeln
            eck8(B, (x, y), 1.05, UNTEN, 21.3, 'stein')
            B.eck([(1.25, 20.9), (1.25, 21.4), (1.0, 21.4), (0, 26.6)], 'stein', (x, y))
    # Querhaus
    for s in (-1, 1):
        x0, x1 = (-20., SX0) if s < 0 else (SX1, 20.)
        a, b = ((x0, 3.), (x0, -7.5)) if s < 0 else ((x1, -7.5), (x1, 3.))
        B.wand(a, b, HK, 'stein', [spitzfenster(5.25, 4.4, 4.8, 6.6, tief=.6)], giebel=g)
        for y, p, q in ((-7.5, (x0, -7.5), (x1, -7.5)), (3., (x1, 3.), (x0, 3.))):
            B.wand(p, q, HK, 'stein', [spitzfenster(math.dist(p, q) * (.3 if (s < 0) == (y < 0) else .7), 12.6, 1.9, 2.)] if st == 0 else ())
        satt(B, (x0 + .1, -2.25) if s < 0 else (cx, -2.25), (cx, -2.25) if s < 0 else (x1 - .1, -2.25), 5.25, HK + .12, F + .12, ue=0, og=.15)
        for y in (-7.4, 2.9):
            eck8(B, (x0 + .2 if s < 0 else x1 - .2, y), 1., UNTEN, 21., 'stein')
            B.eck([(1.2, 20.6), (1.2, 21.1), (.95, 21.1), (0, 26.)], 'stein', (x0 + .2 if s < 0 else x1 - .2, y))
    # Turm: je Seite drei schlanke Schallöffnungen, Brüstung, Krone
    q = rechteck(-9.6, -7.4, 1.4, 3.1)
    zt = 32.6
    for a, b in seiten(q):
        L = math.dist(a, b)
        B.wand(a, b, zt, 'stein', [dict(u=L / 2 + k * 2.75, z=24.6, b=1.55, h=4.8, bogen='spitz', fuell='dunkel', gewaende='stein', rahmen=.25, lamellen='blei', schritt=.5, tief=.7) for k in (-1, 0, 1)], z0=16., sockel=False)
        for u in (.7, L - .7):
            B.kasten(a, b, u - .7, u + .7, 17., zt - .6, 0, .45, 'stein', ohne='u', fase=.5)
    for z in (22.6, zt):
        B.gesims(q, z, v=.4, h=.5)
    brustwehr(B, q, zt + .4, 1.2, .4, zinne=.7)
    flaechig(B, q, zt + .3, 'blei')
    krone(B, (-4.1, -2.15), 4.7, zt + .8, 49.)


def st_giles(lib, aus):
    """x Süd, y Ost (nord 82): Westfront bei -y, die Strecke läuft nördlich vorbei (x -30)"""
    M = Mal('st-giles-cathedral', lib, aus, name='St Giles’ Cathedral', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, .165, (1.20, 1., .78))

    def netze(st):
        B = huelle(M, 'giles', st, hoch=.8)
        giles(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(55.949482, -3.190856, 82.)
    M.fertig(55.949482, -3.190856, 82., wikidata='Q1547466', sicht=5000, front=262., deckt=['st-giles-cathedral'], grund=[w(*p) for p in rechteck(-22, -35, 22, 33)])


# ---------- Turm mit achteckigem Helm ----------
def helmturm(B, c, r, zt, spitz, stufen, fenster, eckturm=7., gaupen=2, band=()):
    """Quadratischer Turm der halben Breite r mit Eckstreben und Fialen, darauf ein achteckiger Steinhelm. stufen: Gesimshöhen, fenster(i, L): Öffnungen je Seite"""
    q = rechteck(c[0] - r, c[1] - r, c[0] + r, c[1] + r)
    for i, (a, b) in enumerate(seiten(q)):
        B.wand(a, b, zt, 'stein', fenster(i, 2 * r))
        for u in (.55, 2 * r - .55):
            strebe(B, a, b, u, zt - 1., 1.3, 1.1)
    for z in stufen:
        B.gesims(q, z, v=.3, h=.45)
    brustwehr(B, q, zt, 1.1, .35, zinne=.6)
    for x, y in q:
        fiale(B, x, y, zt - 1.2, 1.7, eckturm + 1.2)
    rh = r * .86
    n = (6, 3, 1)[B.st]
    prof = [(rh, zt)] + [(rh * (1 - k / (n + .0) * .97), zt + .6 + (spitz - zt - .6) * k / n) for k in range(1, n + 1)]
    m = B.N.marke()
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        a, b = B.ringn(r0, c), B.ringn(r1, c)
        for i in range(8):
            j = (i + 1) % 8
            B.N.schraeg([(*a[i], z0), (*a[j], z0), (*b[j], z1), (*b[i], z1)], 'stein')
        if B.st == 0:
            B.eck([(r0 + .02, z0 - .16), (r0 + .13, z0 - .05), (r0 + .13, z0 + .1), (r0 - .05, z0 + .2)], 'stein', c)
    if B.st < 2:                                                                    # Lukarnen im Helm
        for lage in range(gaupen):
            z = zt + 1. + (spitz - zt) * (.0 if lage == 0 else .34)
            rr = rh * (1 - (z - zt) / (spitz - zt))
            h, bb = (4.6, 1.5) if lage == 0 else (2.6, .8)
            for k in range(4):
                w = math.pi / 2 * k
                dx, dy = math.cos(w), math.sin(w)
                e = rr + .15
                a, b = (c[0] + dx * e + dy * bb / 2, c[1] + dy * e - dx * bb / 2), (c[0] + dx * e - dy * bb / 2, c[1] + dy * e + dx * bb / 2)
                P, f, d = B.lage(a, b), B.N.flaeche, 1.2
                f([P(0, z), P(bb, z), P(bb, z + h * .7), P(bb / 2, z + h), P(0, z + h * .7)], 'stein')
                f([P(bb * .2, z + .3, .03), P(bb * .8, z + .3, .03), P(bb * .8, z + h * .6, .03), P(bb / 2, z + h * .8, .03), P(bb * .2, z + h * .6, .03)], 'dunkel')
                f([P(0, z, -d), P(0, z), P(0, z + h * .7), P(0, z + h * .7, -d)], 'stein')
                f([P(bb, z), P(bb, z, -d), P(bb, z + h * .7, -d), P(bb, z + h * .7)], 'stein')
                f([P(bb, z + h * .7), P(bb, z + h * .7, -d), P(bb / 2, z + h, -d), P(bb / 2, z + h)], 'stein')
                f([P(0, z + h * .7, -d), P(0, z + h * .7), P(bb / 2, z + h), P(bb / 2, z + h, -d)], 'stein')
    return m


def the_hub(lib, aus):
    """x Süd, y Ost (nord 69): Turm am Ostende, der Start liegt nördlich davor (x -16)"""
    M = Mal('the-hub', lib, aus, name='The Hub (Tolbooth Kirk)', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, .095, (1.16, 1., .80))

    def netze(st):
        B = huelle(M, 'hub', st, hoch=.9)
        x0, x1, y0, y1, H, F = -10.6, 8.4, -21., 19.8, 13.2, 21.
        for a, b in (((x0, y1), (x0, y0)), ((x1, y0), (x1, y1))):
            L = math.dist(a, b)
            B.wand(a, b, H, 'stein', [spitzfenster(L * (i + .5) / 6, 3.4, 2.5, 5.2) for i in range(6)])
            for i in range(7):
                strebe(B, a, b, min(max(L * i / 6, .5), L - .5), H - .6, 1.3, .95, turm=4.8)
            B.gesims([a, b], H, v=.25, h=.35, zu=False)
            brustwehr(B, [a, b], H, 1., .35, zinne=.6, zu=False)
        W = x1 - x0
        B.wand((x0, y0), (x1, y0), H, 'stein', [spitzfenster(W / 2, 4.6, 5., 6.4)], giebel=F - H)
        B.wand((x1, y1), (x0, y1), H, 'stein', [spitzfenster(3.2, 3.4, 1.9, 4.6), spitzfenster(W - 3.2, 3.4, 1.9, 4.6)] if st == 0 else (), giebel=F - H)
        satt(B, (-1.1, y0 + .1), (-1.1, y1 - .1), W / 2, H + .12, F + .12, ue=0, og=.15)
        # niedrige Anbauten am Westende
        B.wand((14.4, -22.4), (14.4, -9.4), 7., 'stein', [spitzfenster(3., 2., 1.3, 1.8), spitzfenster(9., 2., 1.3, 1.8)] if st == 0 else ())
        B.wand((14.4, -9.4), (x1, -9.4), 7., 'stein', giebel=3.3), B.wand((x1, -22.4), (14.4, -22.4), 7., 'stein', giebel=3.3)
        satt(B, (11.4, -22.4), (11.4, -9.4), 3., 7., 10.4, og=0)
        c, r = (-1.15, 24.3), 4.6

        def oeffnung(i, L):
            schall = [dict(u=L / 2 + s * 1.5, z=25.2, b=1.5, h=5.4, bogen='spitz', fuell='dunkel', gewaende='stein', rahmen=.25, lamellen='blei', schritt=.5, tief=.6) for s in (-1, 1)]
            if i == 2:                                                              # Ostseite zur Royal Mile: Portal, darüber das hohe Fenster
                return [tuer(L / 2, 2.5, 3., 'spitz', rahmen=.7, tief=1.2), spitzfenster(L / 2, 8.2, 3.6, 7.6, tief=.7)]
            return [spitzfenster(L / 2, 9., 2.2, 5.6)] if i != 0 and st == 0 else []
        helmturm(B, c, r, 34.5, 73., (7.4, 19.5, 23.8, 34.4), oeffnung, 9.)
        if st < 2:                                                                  # Uhr über dem Portalfenster und an den Seiten
            for a, b in seiten(rechteck(c[0] - r, c[1] - r, c[0] + r, c[1] + r))[1:]:
                B.uhr(a, b, r, 21.6, 1.35)
        if st < 2:                                                                  # Schallöffnungen: zwei Lanzetten je Seite, vor die geschlossene Wand gesetzt
            for a, b in seiten(rechteck(c[0] - r, c[1] - r, c[0] + r, c[1] + r)):
                P = B.lage(a, b)
                for u in (r - 1.5, r + 1.5):
                    pts = [(u - .7, 25.), (u + .7, 25.), (u + .7, 30.4), (u + .4, 31.3), (u, 32.), (u - .4, 31.3), (u - .7, 30.4)]
                    B.N.flaeche([P(x, z, .04) for x, z in pts], 'dunkel')
                    if st == 0:
                        for (xa, za), (xb, zb) in zip(pts[1:], pts[2:] + pts[:1]):
                            k = lambda x, z: (u + (x - u) * 1.3, 28. + (z - 28.) * 1.08)
                            B.N.flaeche([P(xa, za, .2), P(*k(xa, za), .2), P(*k(xb, zb), .2), P(xb, zb, .2)], 'stein')
        return [B.N]
    abschluss(M, netze)
    w = welt(55.948799, -3.195127, 69.)
    M.fertig(55.948799, -3.195127, 69., wikidata='Q1453649', sicht=6000, front=69., deckt=['the-hub'], grund=[w(*p) for p in rechteck(-13, -24, 15.6, 30)])


def tron_kirk(lib, aus):
    """x Süd, y Ost (nord 73): Turm in der Mitte der Nordseite (-x) zur Straße"""
    M = Mal('tron-kirk', lib, aus, name='Tron Kirk', gross=1.6, orm=True, atlas=(1024, 1024, 512))
    stoffe(M, .20)

    def netze(st):
        B = huelle(M, 'tron', st, hoch=.8)
        N = B.N
        x0, x1, y0, y1, H = -9.4, 9.9, -9.5, 9.6, 10.6
        for s, (a, b) in enumerate(seiten(rechteck(x0, y0, x1, y1))):
            L = math.dist(a, b)
            us = (L * .17, L * .83) if s == 3 else (L * .2, L * .5, L * .8)
            B.wand(a, b, H, 'stein', [rund(u, 3., 2.7, 3.6, masswerk='stein', rahmen=.3) for u in us])
            for u in (.55, L - .55) + ((L * .35, L * .65) if s != 3 else (L * .33, L * .67)):
                B.kasten(a, b, u - .5, u + .5, .7, H - .5, 0, .28, 'stein', ohne='u')
        r = rechteck(x0, y0, x1, y1)
        gebaelk(B, r, H - .5, 1.1, .55, zahn=False)
        balustrade(B, r, H + .6, 1.)
        satt(B, (.2, y0 + .5), (.2, y1 - .5), 9., H + .6, 15.6, ue=0, og=0, walm=(6., 6.))
        c, t = (-9.6, .1), 2.75
        q = rechteck(c[0] - t, c[1] - t, c[0] + t, c[1] + t)
        for i, (a, b) in enumerate(seiten(q)):
            ls = [tuer(t, 1.9, 2.9, rahmen=.4), rund(t, 7., 1.5, 2.2), rund(t, 18.6, 1.7, 3.2, 'dunkel', lamellen='blei', schritt=.5)] if i == 3 else [rund(t, 18.6, 1.7, 3.2, 'dunkel', lamellen='blei', schritt=.5)]
            B.wand(a, b, 24.6, 'stein', ls)
            for u in (.4, 2 * t - .4):
                B.kasten(a, b, u - .4, u + .4, .7, 24., 0, .22, 'stein', ohne='u')
            if st < 2:
                B.uhr(a, b, t, 14.6, 1.25, 'weiss', 'dunkel')
        for z in (11.4, 16.9):
            B.gesims(q, z, v=.35, h=.5)
        gebaelk(B, q, 24., 1.1, .6, zahn=False)
        balustrade(B, q, 25.1, 1.1, feld=2.4)
        for x, y in q:
            fiale(B, x, y, 25., .9, 4.6)
        flaechig(B, q, 25.1, 'blei')
        B.eck([(2.1, 25.1), (2.1, 31.)], 'stein', c)
        if st < 2:
            for i in range(8):
                a, b = B.ringn(2.1, c)[i], B.ringn(2.1, c)[(i + 1) % 8]
                L = math.dist(a, b)
                P = B.lage(a, b)
                N.flaeche([P(L * .25, 26.6, .03), P(L * .75, 26.6, .03), P(L * .75, 29.6, .03), P(L * .5, 30.2, .03), P(L * .25, 29.6, .03)], 'dunkel')
        B.eck([(2.1, 30.8), (2.5, 31.1), (2.5, 31.4), (1.75, 31.5), (1.7, 33.6), (1.95, 33.9), (1.55, 34.1), (.12, 50.)] if st < 2 else [(2.1, 31.), (1.6, 34.), (0.05, 50.)], 'stein', c)
        B.kreuz(c[0], c[1], 50.1, 2., 'gold', .28)
        return [N]
    abschluss(M, netze)
    w = welt(55.949955, -3.187713, 73.)
    M.fertig(55.949955, -3.187713, 73., wikidata='Q11839033', sicht=3500, front=343., deckt=['tron-kirk'], grund=[w(*p) for p in rechteck(-13, -11, 11.5, 11)])


# ---------- Holyrood Palace ----------
def holyrood(B):
    N, st = B.N, B.st
    fen = lambda u, z, h, b=1.25: eckig(u, z, b, h, rahmen=.22, sprosse='weiss')
    # Eckturmblöcke mit runden Türmchen: hohe Rechtecke mit Zinnen, Kegeldach
    HT = 16.4
    for x0, x1, tu in ((-33.7, -24., ((-33.4, -34.9), (-24., -35.), (-32.6, -15.9))), (21.3, 31., ((21.2, -35.1), (30.9, -35.3), (30.9, -18.8)))):
        q = rechteck(x0, -34.9, x1, -15.1)
        for i, (a, b) in enumerate(seiten(q)):
            n = 1 if i in (0, 2) else 4
            ls = lambda i_, u: [fen(u, 2.2, 1.7), fen(u, 5.6, 2.5, 1.45), fen(u, 9.7, 2.3, 1.45), fen(u, 13.5, 1.4)]
            front(B, a, b, None, HT, 'stein', n, ls, rand=2.6 if n == 1 else 1.6, boden=True)
        B.gesims(q, 9., v=.12, h=.3)
        B.gesims(q, HT - .4, v=.3, h=.5)
        brustwehr(B, q, HT, .8, .4, zinne=.8)
        satt(B, ((x0 + x1) / 2, -34.), ((x0 + x1) / 2, -16.), 4.2, HT + .1, HT + 3.4, ue=0, og=0, walm=(3.5, 3.5))
        for c in tu:
            n = (20, 12, 8)[st]
            N.dreh([(2.6, UNTEN), (2.6, .9), (2.45, 1.), (2.45, HT)] if st == 0 else [(2.5, UNTEN), (2.45, HT)], 'stein', n=n, mitte=c, zu=False)
            N.dreh([(2.45, HT - .5), (2.8, HT), (2.8, HT + 1.4), (2.4, HT + 1.4), (2.4, HT + .4), (0, HT + .4)] if st < 2 else [(2.6, HT - .1), (2.6, HT + 1.4)], 'stein', n=n, mitte=c, zu=False)
            N.dreh([(2.2, HT + .4), (2.2, HT + 2.), (2.45, HT + 2.05), (1.0, HT + 4.8), (.05, HT + 7.4)], 'dach' if st == 2 else 'blei', n=n, mitte=c, zu=False)
            if st == 0:
                N.dreh([(0, HT + 7.2), (.22, HT + 7.4), (0, HT + 7.65)], 'gold', n=6, mitte=c, zu=False)
                N.quader(c[0] - .03, c[1] - .03, HT + 7.5, c[0] + .03, c[1] + .03, HT + 9., 'gold')
                for w in range(-2, 3):                                              # schmale Fenster rundum, nach Westen
                    t = -math.pi / 2 + w * .62
                    for z, h in ((5.8, 1.7), (9.9, 1.6), (13.6, 1.1)):
                        e, f = math.cos(t), math.sin(t)
                        P = lambda s, zz, v=2.5: (c[0] + e * v - f * s, c[1] + f * v + e * s, zz)
                        N.flaeche([P(-.32, z), P(.32, z), P(.32, z + h), P(-.32, z + h)], 'glas')
    # niedriger Eingangsflügel mit Balustrade, Portal mit vier Säulen, Kuppelchen mit Krone
    a, b = (-24., -23.), (21.3, -23.)
    front(B, a, b, None, 8.4, 'stein', 11, lambda i, u: [fen(u, 1.2, 2., 1.2), fen(u, 4.8, 2., 1.2)] if i != 5 else tuer(u, 2.2, 3.2, rahmen=.4), boden=True)
    B.gesims([a, b], 4.2, v=.14, h=.3, zu=False)
    gebaelk(B, [a, b], 7.6, 1.2, .55, zu=False, zahn=False)
    balustrade(B, [a, b], 8.8, 1.1, zu=False)
    B.wand((21.3, -14.), (-24., -14.), 8.8, 'stein')
    flaechig(B, rechteck(-24., -23., 21.3, -14.), 8.8, 'blei')
    m = -1.55
    N.quader(m - 3.9, -25.9, UNTEN, m + 3.9, -23., .35, 'stein', ohne='un')
    for x in (-3.3, -1.9, 1.9, 3.3):
        saeule(B, m + x, -25.1, .35, 5.2, .42, art='dorisch')
    N.quader(m - 4., -25.9, 5.55, m + 4., -23., 6.9, 'stein', ohne='n')
    if st < 2:
        P = B.lage((m - 4., -25.), (m + 4., -25.))
        for s in (-1, 1):                                                          # gebrochener Segmentgiebel, dazwischen das Wappen
            N.flaeche([P(4 + s * x, 6.9 + z) for x, z in ((1.6, 0), (3.9, 0), (3.6, .55), (2.7, 1.15), (1.6, 1.5))][::s], 'stein')
        N.quader(m - 1.25, -24.9, 6.9, m + 1.25, -23.3, 10.4, 'stein', ohne='u')
        N.flaeche([P(4 + x, z, .06) for x, z in ((-.9, 7.4), (0, 7.1), (.9, 7.4), (.9, 9.6), (-.9, 9.6))], 'gold')
    for z0, z1, r in ((8.8, 12.4, 1.75),):
        eck8(B, (m, -22.6), r, z0, z1, 'stein')
        B.eck([(r, z1 - .3), (r + .3, z1), (r + .3, z1 + .2), (r - .1, z1 + .25), (r - .3, z1 + 1.1), (.7, z1 + 1.9), (.25, z1 + 2.2), (.25, z1 + 2.8), (0, z1 + 3.)], 'blei', (m, -22.6))
        B.kreuz(m, -22.6, z1 + 3.1, 1.1, 'gold', .2)
        if st == 0:
            B.uhr((m - 1., -24.35), (m + 1., -24.35), 1., z0 + 2., .8)
    # Vierflügelbau um den Hof
    H, F = 13.4, 18.4
    aussen, hof = rechteck(-33., -15.1, 31.3, 30.2), rechteck(-15.8, -15., 12.4, 14.)
    alle = lambda i, u: [fen(u, 1.4, 2.), fen(u, 5.4, 2.9, 1.4), fen(u, 10.2, 1.9)]
    for i, (a, b) in enumerate(seiten(aussen)):
        if i:
            front(B, a, b, None, H, 'stein', 17 if i == 2 else 11, alle, boden=True)
    front(B, (-24., -15.1), (-15.8, -15.1), 0, H, 'stein', 2, alle), front(B, (12.4, -15.1), (21.3, -15.1), 0, H, 'stein', 2, alle)
    for i, (a, b) in enumerate(seiten(hof)):
        if i:
            B.wand(b, a, H, 'stein', z0=0, sockel=False)
    if st < 2:
        B.gesims(aussen, H - .4, v=.35, h=.5)
    satt(B, (-24.4, -15.1), (-24.4, 30.2), 8.5, H, F, ue=.3, og=0, walm=(4.5, 4.5))
    satt(B, (21.9, -15.1), (21.9, 30.2), 9.4, H, F, ue=.3, og=0, walm=(4.5, 4.5))
    satt(B, (-24.4, 22.1), (21.9, 22.1), 8., H, F - .01, ue=.3, og=0)
    for x, y in ((-24.4, -6), (-24.4, 4), (-24.4, 14), (21.9, -6), (21.9, 4), (21.9, 14), (-10, 22.1), (0, 22.1), (10, 22.1)):
        schornstein(B, x, y, F - 1., F + 2.6, 2.6 if abs(y - 22.1) < .1 else .9, .9 if abs(y - 22.1) < .1 else 2.6, 'stein', 5 if abs(y - 22.1) < .1 else 1)


def holyrood_palace(lib, aus):
    """x Süd, y Ost (nord 73): Schauseite nach Westen (-y), die Strecke kommt von dort und biegt nach Süden ab"""
    M = Mal('holyrood-palace', lib, aus, name='Holyrood Palace', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, .185, (1.20, 1., .78))

    def netze(st):
        B = huelle(M, 'holy', st, hoch=.9)
        holyrood(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(55.952732, -3.172004, 73.)
    M.fertig(55.952732, -3.172004, 73., wikidata='Q505950', hoehe=40.7, sicht=5000, front=253., deckt=['holyrood-palace'], grund=[w(*p) for p in rechteck(-37, -38.5, 34.5, 32)])


# ---------- Scott Monument ----------
def scott_monument(lib, aus):
    """Quadratischer neugotischer Turmhelm, x Süd, y Ost (nord 74), Mitte im Nullpunkt"""
    M = Mal('scott-monument', lib, aus, name='Scott Monument', gross=1.6, orm=True, atlas=(1024, 1024, 512))
    stoffe(M, .085, (1.08, 1., .86))

    def netze(st):
        B = huelle(M, 'scott', st, hoch=.8)
        N = B.N
        N.quader(-8.7, -8.7, UNTEN, 8.7, 8.7, .5, 'stein', ohne='u'), N.quader(-7.6, -7.6, .5, 7.6, 7.6, 1.2, 'stein', ohne='u')
        n = (6, 4, 2)[st]

        def geschoss(r, z0, zs, z1, w, pf, tief):
            """Vier Pfeiler und vier Spitzbögen: r halbe Breite, zs Kämpfer, w halbe Öffnung"""
            q = rechteck(-r, -r, r, r)
            for a, b in seiten(q):
                N.wand(a, b, z0, z1, 'stein', [dict(u=r, z=z0, b=2 * w, h=zs - z0, bogen='spitz', fuell=None, tief=tief, gewaende='stein' if st == 0 else None, rahmen=.35, fein=n)])
                if st < 2:                                                          # Rückseite des Bogens: ins Innere schaut man überall hinein
                    d = B.lage(a, b)
                    e, f = d(2 * r - tief, 0, -tief)[:2], d(tief, 0, -tief)[:2]
                    N.wand(e, f, z0, z1 - .02, 'stein', [dict(u=r - tief, z=z0, b=2 * w, h=zs - z0, bogen='spitz', fuell=None, tief=.01, fein=n)])
            for x, y in q:
                N.quader(x - pf, y - pf, z0, x + pf, y + pf, z1 - 1., 'stein', ohne='u')
            flaechig(B, q, z1, 'stein')
            N.flaeche([(x * .98, y * .98, z1 - .6) for x, y in q[::-1]], 'stein')
            brustwehr(B, q, z1, 1., .3, zinne=.5)
        geschoss(4.6, 1.2, 8.8, 16.4, 2.5, .85, 1.1)
        for x, y in rechteck(-6.6, -6.6, 6.6, 6.6):                                 # vier Eckpfeiler mit Fialen, durch Bögen mit dem Schaft verbunden
            for z0, z1, b in ((1.2, 7., 1.35), (7., 12., 1.05)):
                N.quader(x - b, y - b, z0, x + b, y + b, z1, 'stein', ohne='u', dreh=45.)
            fiale(B, x, y, 12., 1.7, 11., schaft=.4)
            for d in (-1, 1) if st < 2 else ():
                fiale(B, x + d * 1.25, y - d * 1.25 * (1 if x * y > 0 else -1), 7., .7, 6.5)
            sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
            m = N.marke()
            for (t0, u0, o0), (t1, u1, o1) in zip([(6.6, 8.4, 12.), (5.6, 10.9, 13.3), (4.6, 12., 15.)], [(5.6, 10.9, 13.3), (4.6, 12., 15.)]):
                A, C, k = (t0 * sx, t0 * sy), (t1 * sx, t1 * sy), .32
                l = [(A[0] - sy * k, A[1] + sx * k), (A[0] + sy * k, A[1] - sx * k), (C[0] + sy * k, C[1] - sx * k), (C[0] - sy * k, C[1] + sx * k)]
                N.flaeche([(*l[0], o0), (*l[3], o1), (*l[2], o1), (*l[1], o0)], 'stein')
                N.flaeche([(*l[1], u0), (*l[2], u1), (*l[3], u1), (*l[0], u0)], 'stein')
                N.flaeche([(*l[1], u0), (*l[1], o0), (*l[2], o1), (*l[2], u1)], 'stein')
                N.flaeche([(*l[0], o0), (*l[0], u0), (*l[3], u1), (*l[3], o1)], 'stein')
        geschoss(3.5, 16.4, 23., 28.6, 1.5, .6, .8)
        geschoss(2.5, 28.6, 34., 38.6, 1., .5, .6)
        for r, z, h in ((4.6, 16.4, 9.), (3.5, 28.6, 7.5), (2.5, 38.6, 5.5)):
            for x, y in rechteck(-r, -r, r, r):
                fiale(B, x, y, z - 1., 1.15, h + 1.)
            if st == 0:
                for a, b in seiten(rechteck(-r, -r, r, r)):                          # Wimperg über jedem Bogen
                    P = B.lage(a, b)
                    N.flaeche([P(r - r * .55, z - 1.2, .25), P(r + r * .55, z - 1.2, .25), P(r, z + r * .75, .25)], 'stein')
                    N.flaeche([P(r + r * .55, z - 1.2, -.1), P(r - r * .55, z - 1.2, -.1), P(r, z + r * .75, -.1)], 'stein')
        B.eck([(1.9, 38.6), (1.55, 44.), (1.75, 44.3), (1.75, 45.), (1.2, 45.2), (.9, 51.), (1.05, 51.2), (.6, 51.6), (.1, 60.6), (0, 61.1)] if st < 2 else [(1.9, 38.6), (1.2, 46.), (0, 61.1)], 'stein', (0, 0))
        N.quader(-1.7, -1.7, 1.2, 1.7, 1.7, 3., 'weiss', ohne='u')                   # Sockel und sitzender Scott aus weißem Marmor
        if st < 2:
            N.dreh([(1.3, 3.), (1.25, 4.2), (.95, 5.2), (.5, 5.9), (.42, 6.1), (.4, 6.5), (0, 6.8)], 'weiss', n=10, zu=False)
        return [N]
    abschluss(M, netze)
    w = welt(55.952362, -3.193259, 74.)
    M.fertig(55.952362, -3.193259, 74., wikidata='Q2502213', hoehe=63.9, sicht=4500, deckt=['scott-monument'], grund=[w(*p) for p in rechteck(-9.5, -9.5, 9.5, 9.5)])


# ---------- Burg ----------
XS = [-160 + 20 * i for i in range(18)]
YS = [-110 + 20 * i for i in range(12)]
G = [[70.8, 70.8, 70.9, 70.7, 72, 74.3, 76.7, 78.9, 80.4, 81.4, 83.1, 85.1, 86.1, 86.8, 87.7, 87.5, 87.2, 86.9],
     [69.1, 70.1, 71.3, 72.1, 74, 76.8, 79.5, 81.7, 83.2, 84.5, 86.7, 89.4, 90.9, 91.4, 91.9, 91.4, 90.3, 89.8],
     [67.8, 70.4, 72.7, 74.2, 76.2, 78.9, 81.6, 83.2, 84.2, 85.6, 88.4, 92.1, 94.1, 94.6, 95, 94.7, 93.8, 93.5],
     [66.8, 70.9, 74.1, 76.2, 78.2, 80.7, 82.9, 83.9, 84.3, 85.6, 88.9, 93, 95.5, 96.3, 97, 97.5, 97.4, 97.6],
     [66, 71.4, 75.4, 78.2, 80.6, 83, 85, 86.1, 86.2, 87.1, 90.2, 93.4, 95.6, 96.9, 98, 99, 99.4, 99.9],
     [65.7, 71.8, 76.7, 80.2, 83, 85.4, 87.2, 88.4, 88.3, 88.6, 90.4, 91.9, 93.4, 95.3, 97.1, 98.7, 99.7, 100.3],
     [65.7, 72, 77.4, 81.6, 84.8, 87, 88.2, 88.8, 88.7, 88.4, 88.2, 87.9, 88.7, 91.1, 93.8, 96.5, 98.4, 99.2],
     [65.6, 71.1, 76.6, 81.4, 85, 87.1, 88, 88.4, 88.4, 87.7, 86.4, 84.5, 84.1, 86, 89.1, 92.2, 94.8, 96.2],
     [65.2, 69.2, 74, 79.3, 83.4, 85.6, 86.6, 87, 87, 86.2, 84.4, 81.4, 79.7, 80.8, 83.7, 86.9, 89.6, 91.6],
     [64.3, 66.5, 70, 75.1, 79.8, 82.5, 83.4, 83.6, 83.3, 82.4, 80.1, 76.4, 74.3, 75.3, 78, 81, 83.6, 85.6],
     [62.6, 63.9, 66.2, 70.3, 75, 78.5, 79.7, 79.7, 79.2, 77.8, 75.1, 71.3, 69.5, 70.7, 73.3, 76, 78.2, 79.9],
     [60.8, 61.5, 62.8, 65.4, 69.4, 73.5, 75.3, 75.1, 74.5, 72.7, 69.7, 66.6, 65.4, 67, 69.4, 71.5, 73.2, 74.5]]
NULL = 98.5                                                                          # Meereshöhe von z = 0: Vorplatz am Tor im Höhenmodell
GR = raster(XS, YS, G)
RAND = [(143, -35), (133, 21), (121, 20), (109, 18), (102, 18.8), (89, 21.5), (76, 24.3), (68, 35), (62, 29.5), (56, 36.6), (47, 45), (34, 53), (30.5, 65.6), (18.5, 62.5), (9.9, 69.3), (-2, 61.7), (-10, 60.4), (-21, 67.8),
        (-28.9, 71), (-42.4, 77.1), (-55.7, 84.9), (-60.3, 81.8), (-72, 87), (-83.4, 92.4), (-99.9, 78), (-103.9, 71.3), (-113, 52), (-123, 33), (-112.3, 17.5), (-101, .8), (-99.9, -8.4), (-80, -30), (-62.6, -48),
        (-56.1, -59.4), (-41, -70), (-26.6, -75.7), (-12.9, -72.7), (3.3, -65.2), (12.1, -68), (28.2, -78.2), (43.6, -77), (60, -76), (76, -74.6), (87.5, -73), (91.7, -64), (91, -52), (99, -46), (111.9, -41.7), (126.7, -38.6)]


def plateau(x, y):
    """Höhe der Felskrone über z = 0: am Tor 0, unterer Hof steigt an, westliche Höfe 9 bis 12"""
    return 0. if x > 112 else (112 - x) / 40 * 12.5 if x > 72 and y > -46 else 14. if y < -40 and x > -10 else 11.5 if x > -20 else max(7.5, 11.5 + (x + 20) * .05)


OBEN = 21.                                                                           # Höhe des Kronenhofs


def haus(B, ring, z0, z1, n, fz, f=None, dach=4., mat='stein', achse='y', walm=0., staffel=False, kamin=2, breite=1.15):
    """Schottisches Burghaus: Rechteck ring (x0, y0, x1, y1), Fensterreihen fz [(z, h)], Schieferdach, Staffelgiebel, Kamine auf den Giebeln"""
    x0, y0, x1, y1 = ring
    lang = achse == 'y'
    for i, (a, b) in enumerate(seiten(rechteck(*ring))):
        L = math.dist(a, b)
        gi = (i in (0, 2)) == lang and not walm
        k = max(1, round(n * L / (y1 - y0 if lang else x1 - x0)))
        ls = [eckig(L * (j + .5) / k, z0 + z, breite, h, rahmen=.2) for j in range(k) for z, h in fz]
        B.wand(a, b, z1, mat, ls if B.st == 0 else (), z0=z0 - 6, sockel=False, giebel=dach if gi else None)
        if gi and staffel and B.st < 2:
            m = 7
            for s in range(m):
                for v in (-1, 1):
                    u = L / 2 + v * L / 2 * (1 - (s + .5) / m)
                    B.kasten(a, b, u - L / 4 / m, u + L / 4 / m, z1 + dach * s / m - .3, z1 + dach * (s + 1) / m + .45, -.6, .02, mat, ohne='u')
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    p, q, h = ((cx, y0), (cx, y1), (x1 - x0) / 2) if lang else ((x0, cy), (x1, cy), (y1 - y0) / 2)
    satt(B, p, q, h, z1, z1 + dach, ue=.25, og=0 if not walm else .25, walm=(walm, walm))
    for i in range(kamin):
        t = .04 + .92 * i / max(1, kamin - 1)
        schornstein(B, p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z1 + dach * .5, z1 + dach + 1.8, 2.2 if lang else .9, .9 if lang else 2.2, mat, 4 if lang else 1)


def mauer(B, pfad, z0, z1, scharten=0., d=1.2, mat='stein'):
    """Wehrmauer entlang eines offenen Pfads (außen rechts) mit Brustwehr; z0, z1 je Punkt oder fest; scharten: Abstand der Geschützscharten"""
    zz = lambda z, i: z[i] if isinstance(z, (list, tuple)) else z
    for i, (a, b) in enumerate(zip(pfad, pfad[1:])):
        L = math.dist(a, b)
        P, f = B.lage(a, b), B.N.flaeche
        ua, ub, oa, ob = zz(z0, i), zz(z0, i + 1), zz(z1, i), zz(z1, i + 1)
        f([P(0, ua), P(L, ub), P(L, ob), P(0, oa)], mat)
        f([P(0, oa), P(L, ob), P(L, ob, -d), P(0, oa, -d)], mat)
        f([P(L, ob - 4.4, -d), P(0, oa - 4.4, -d), P(0, oa, -d), P(L, ob, -d)], mat)
        if scharten and B.st == 0 and L > scharten:
            n = int(L / scharten)
            for k in range(n):                                                      # Zwischen den Scharten steht die Brustwehr höher
                u0, u1 = L * (k + .18) / n, L * (k + .82) / n
                z = oa + (ob - oa) * (k + .5) / n
                B.kasten(a, b, u0, u1, z - .3, z + 1.1, -d, 0, mat, ohne='u')
                f([P(u1, z, -d), P(u0, z, -d), P(u0, z + 1.1, -d), P(u1, z + 1.1, -d)], mat)


def burg(B):
    N, st = B.N, B.st
    oben = lambda x, y: max(plateau(x, y), GR(x, y) - NULL + .3)
    unten = lambda x, y: GR(x, y) - NULL
    ring = RAND if st < 2 else RAND[::2]
    if st < 2:                                                                      # feiner teilen: der Fels braucht Punkte alle 6 bis 8 m
        ring = [((a[0] * (k - i) + b[0] * i) / k, (a[1] * (k - i) + b[1] * i) / k) for a, b in seiten(RAND) for k in [max(1, round(math.dist(a, b) / 6.5))] for i in range(k)]
    fels(B, ring, oben, unten, 'fels', 11, .42, 5., (8, 8, 3)[st], 1.4, 'gras')
    # Ringmauer auf der Felskante; vor dem Tor bleibt sie offen
    kr = [p for p in RAND[1:]]
    mauer(B, kr, [oben(*p) - 3. for p in kr], [oben(*p) + 3.4 for p in kr], 5.5)
    # Oberer Hof: Fels und Stützmauer bis auf OBEN
    hof = [(28.2, -77.5), (43.6, -76.5), (76, -74.2), (87, -72.6), (91.2, -64), (90.4, -52), (92, -44), (86, -8), (66, -1), (38, 9), (18, 10), (8, -4), (12, -38), (15.5, -52), (13, -67.5)]
    fr = hof if st == 2 else [((a[0] * (k - i) + b[0] * i) / k, (a[1] * (k - i) + b[1] * i) / k) for a, b in seiten(hof) for k in [max(1, round(math.dist(a, b) / (5.5 if st < 2 else 11)))] for i in range(k)]
    fels(B, fr, lambda x, y: OBEN - 5., lambda x, y: min(oben(x, y), OBEN - 5.5), 'fels', 23, .3, 1.5, (5, 5, 2)[st], .9, 'gras')
    mauer(B, hof + hof[:1], OBEN - 6., OBEN + 1.2, 0.)
    flaechig(B, hof, OBEN - .6, 'gras' if st == 2 else 'stein')
    # Half Moon Battery: mächtiges Halbrund vor dem Palast, acht Scharten
    c, r, zh = (84.5, -27.), 24.5, 18.2
    bogen = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in [math.radians(-68 + 136 * i / (16, 9, 6)[st]) for i in range((16, 9, 6)[st] + 1)]]
    B.N.flaeche([(x, y, zh - 1.) for x, y in bogen] + [(c[0] - 4, c[1] + 22, zh - 1.), (c[0] - 4, c[1] - 22, zh - 1.)], 'stein')
    for a, b in zip(bogen, bogen[1:]):
        P, L = B.lage(a, b), math.dist(a, b)
        N.flaeche([P(-.12, -8., .9), P(L + .12, -8., .9), P(L, zh), P(0, zh)], 'stein')
        N.flaeche([P(L, zh - 1., -2.2), P(0, zh - 1., -2.2), P(0, zh, -2.2), P(L, zh, -2.2)], 'stein')
        N.flaeche([P(0, zh), P(L, zh), P(L, zh, -2.2), P(0, zh, -2.2)], 'stein')
        if st < 2:
            for u0, u1 in ((0, L * .32), (L * .68, L)):
                B.kasten(a, b, u0, u1, zh, zh + 1.5, -2.2, 0, 'stein', ohne='u')
                N.flaeche([P(u1, zh, -2.2), P(u0, zh, -2.2), P(u0, zh + 1.5, -2.2), P(u1, zh + 1.5, -2.2)], 'stein')
            B.kasten(a, b, 0, L, zh - 2., zh - 1.65, -.05, .3, 'stein')
    # Königlicher Palast: hoher Ostbau mit Zinnen und achteckigem Uhrturm
    zp = OBEN + 13.5
    q = rechteck(73., -73., 90.6, -36.5)
    for i, (a, b) in enumerate(seiten(q)):
        L = math.dist(a, b)
        n = 4 if i in (0, 2) else 8
        B.wand(a, b, zp, 'stein', [eckig(L * (k + .5) / n, z, 1.3, h, rahmen=.22) for k in range(n) for z, h in ((OBEN + 1.5, 1.6), (OBEN + 5.6, 2.6), (OBEN + 10., 2.))] if st == 0 else (), z0=OBEN - 12 if i in (0, 1) else OBEN - 1, sockel=False)
    B.gesims(q, zp - .4, v=.35, h=.5)
    brustwehr(B, q, zp, .9, .45, zinne=.9)
    satt(B, (81.8, -72.), (81.8, -37.5), 7.6, zp + .2, zp + 3.6, ue=0, og=0, walm=(4, 4))
    for x, y in q:
        N.dreh([(.3, zp - 2.6), (1.5, zp - .9), (1.5, zp + 1.9)], 'stein', n=(10, 6, 4)[st], mitte=(x, y), zu=False)
        N.dreh([(1.6, zp + 1.9), (0, zp + 4.4)], 'dach', n=(10, 6, 4)[st], mitte=(x, y), zu=False)
    uhr_ = (72.4, -47.2)
    eck8(B, uhr_, 2.1, OBEN - 1, OBEN + 19.5, 'stein', deckel=True)
    B.eck([(2.1, OBEN + 19.), (2.5, OBEN + 19.4), (2.5, OBEN + 20.8), (2.1, OBEN + 20.8)], 'stein', uhr_)
    N.quader(uhr_[0] - .07, uhr_[1] - .07, OBEN + 19.5, uhr_[0] + .07, uhr_[1] + .07, OBEN + 29.5, 'weiss', ohne='u')
    if st < 2:                                                                      # Fahne
        x, y, z = uhr_[0] + .07, uhr_[1], OBEN + 27.2
        for s in (1, -1):
            N.flaeche([(x, y, z), (x + 3.4, y + .5, z - .15), (x + 3.4, y + .5, z + 1.8), (x, y, z + 2.)][::s], 'fahne')
        for i in range(8):
            a, b = B.ringn(2.1, uhr_)[i], B.ringn(2.1, uhr_)[(i + 1) % 8]
            if i % 2 == 0:
                B.uhr(a, b, math.dist(a, b) / 2, OBEN + 16.8, .75)
    # Große Halle, Queen Anne Building, Kriegerdenkmal, St Margaret's Chapel
    haus(B, (43.5, -75.5, 69., -63.), OBEN, OBEN + 8.5, 6, [(3.5, 3.4)], dach=6., achse='x', staffel=True, kamin=0, breite=1.6)
    haus(B, (24., -75., 37., -39.), OBEN, OBEN + 8.8, 7, [(1.2, 1.7), (5., 1.7)], dach=4.2, staffel=True, kamin=3)
    haus(B, (37., -33., 71., -21.), OBEN, OBEN + 9.5, 5, [(3., 4.)], dach=3.6, achse='x', walm=3., kamin=0, breite=1.7)
    m = (52.4, -15.5)
    eck8(B, m, 5.6, OBEN - 3, OBEN + 13.5, 'stein')
    brustwehr(B, B.ringn(5.6, m), OBEN + 13.5, .7, .4, zinne=.7)
    B.eck([(5.2, OBEN + 13.6), (0, OBEN + 17.2)], 'dach', m)
    haus(B, (18., -2., 29., 4.), OBEN, OBEN + 4., 3, [(1.6, 1.2)], dach=2.6, achse='x', kamin=0, breite=.6)
    # Neue Kaserne: langer fünfgeschossiger Block im Südwesten
    ab = N.marke()
    haus(B, (-31., -8.5, 31., 8.5), 10., 27., 13, [(2., 1.7), (5.4, 1.8), (8.8, 1.8), (12.2, 1.6), (15., 1.3)], dach=5., achse='x', walm=5., kamin=7, breite=1.05)
    N.drehe(-50.5, ab=ab)                                                           # Achse nach Karte: von (-60, -20) bis (-22, -62)
    N.schiebe(-39., -41., 0., ab=ab)
    # Gouverneurshaus und Lazarett
    for (cx, cy, w), (l, b), h, n in (((-32., 5., 116.), (28., 9.5), 9., 6), ((-41., 8., 116.), (28., 8.), 9., 6), ((-66., 11.7, 7.6), (36., 10.6), 11., 8), ((-71., 49.5, 7.9), (36., 10.4), 12.5, 8)):
        ab = N.marke()
        haus(B, (-l / 2, -b / 2, l / 2, b / 2), 9., 9. + h, n, [(1.2, 1.7), (4.6, 1.7)] + ([(8., 1.5)] if h > 10 else []), dach=4., achse='x', staffel=True, kamin=3)
        N.drehe(w, ab=ab)
        N.schiebe(cx, cy, 0., ab=ab)
    # Torhaus am Vorplatz: Bogen zwischen zwei Halbrundtürmen, Zinnen, Staffelgiebel dahinter
    ab = N.marke()                                                                  # gebaut mit Front nach +x, Mitte (0, 0)
    T = 10.4
    a, b = (4., -9.), (4., 9.)
    B.wand(a, b, T, 'stein', [dict(u=9., z=.1, b=3.4, h=3.3, bogen='rund', fuell='dunkel', gewaende='stein', rahmen=.7, tief=2.2)] + [eckig(9. + s * 1.7, 7., 1., 1.4, rahmen=.18) for s in ()], z0=-6., sockel=False)
    for p, q_ in (((-5., 9.), (-5., -9.)), ((-5., -9.), a), (b, (-5., 9.))):
        B.wand(p, q_, T, 'stein', z0=-6., sockel=False)
    r4 = rechteck(-5., -9., 4., 9.)
    brustwehr(B, r4, T, .8, .5, zinne=.9)
    B.gesims(r4, T - .5, v=.4, h=.5)
    flaechig(B, r4, T - .2, 'blei')
    for y in (-4.6, 4.6):
        N.dreh([(2.5, -6.), (2.3, 1.), (2.3, T - .7), (2.7, T - .2), (2.7, T + 1.7), (2.2, T + 1.7), (2.2, T + .6), (0, T + .6)] if st < 2 else [(2.4, -6.), (2.4, T + 1.6)], 'stein', n=(16, 10, 6)[st], mitte=(4., y), zu=st == 2)
        if st == 0:                                                                 # Nischen mit Bruce und Wallace
            N.quader(6.2, y - .75, 2.4, 6.75, y + .75, 2.9, 'stein')
            N.dreh([(.34, 2.9), (.42, 3.6), (.5, 4.3), (.22, 4.7), (.2, 5.), (0, 5.2)], 'unter', n=8, mitte=(6.45, y), zu=False)
    haus(B, (-4.5, -7., 2.5, 7.), T, T + 2.6, 4, [], dach=3.2, staffel=True)
    if st < 2:                                                                      # Wappen über dem Tor
        P = B.lage(a, b)
        N.flaeche([P(8., 5.6, .1), P(10., 5.6, .1), P(10., 7.8, .1), P(8., 7.8, .1)], 'gold')
    N.quader(5., -1.9, -4., 15., 1.9, .06, 'stein', ohne='u')                       # Brücke über den trockenen Graben
    for y in (-2.1, 1.8):
        N.quader(5., y, -4., 15., y + .3, 1.1, 'stein', ohne='u')
    N.drehe(-7.5, ab=ab)
    N.schiebe(119.5, -6.4, 0., ab=ab)
    mauer(B, [(112., -41.), (117.5, -15.2)], -8., 7.4, 4.5)
    mauer(B, [(121.5, 2.6), (124.5, 19.5)], -8., 6.4, 4.5)
    # Portcullis Gate mit Argyle-Turm im unteren Hof
    haus(B, (70., 2., 78., 13.), 12., 24., 2, [(6., 1.8)], dach=3.4, achse='x', staffel=True, kamin=0)


def edinburgh_castle(lib, aus):
    """x Ost, y Nord (nord 0), z = 0 am Vorplatz vor dem Tor; der Fels reicht im Norden, Westen und Süden bis in die Gärten hinunter"""
    M = Mal('edinburgh-castle', lib, aus, name='Edinburgh Castle', gross=1.6, orm=True, atlas=(2048, 2048, 1024))
    stoffe(M, .19, (1.22, 1., .77), True)
    M.farbton('fahne', (.02, .05, .22), rau=.8)

    def netze(st):
        B = huelle(M, 'burg', st, hoch=.9)
        burg(B)
        return [B.N]
    abschluss(M, netze, (.15, .8, 2.5))
    w = welt(55.94861, -3.200602, 0.)
    M.fertig(55.94861, -3.200602, 0., wikidata='Q212065', sicht=9000, front=95., hoehe=NULL, deckt=['edinburgh-castle', 'scottish-national-war-memorial', 'gate-house-edinburgh-castle'], grund=[w(*p) for p in RAND])


# ---------- Salisbury Crags ----------
# Kante aus OpenStreetMap (natural=cliff), alle 6,5 m: x, y, Richtung talwärts, Geländehöhe 18 und 10 m dahinter, an der Kante, 18, 24 und 42 m davor (Höhendaten Terrarium)
CRAGS = [
    (160.3, 385.6, -0.766, 0.643, 73.9, 70.8, 66.8, 59.6, 57.3, 50.8), (156.3, 380.6, -0.762, 0.648, 75.9, 72.7, 68.6, 61.3, 58.9, 52.2), (152.2, 375.7, -0.764, 0.646, 77.8, 74.6, 70.5, 63, 60.5, 53.6), (147.9, 370.9, -0.771, 0.637, 79.7, 76.5, 72.3, 64.7, 62.2, 55),
    (143.6, 366.1, -0.779, 0.627, 81.6, 78.4, 74.2, 66.5, 64, 56.6), (139.5, 361.1, -0.792, 0.61, 83.5, 80.4, 76.2, 68.5, 65.9, 58.3), (135.7, 355.9, -0.806, 0.592, 85.6, 82.5, 78.4, 70.7, 68.1, 60.1), (132.1, 350.5, -0.814, 0.581, 87.8, 84.8, 80.7, 73, 70.3, 62),
    (128.6, 345.1, -0.811, 0.585, 90.2, 87.1, 83.1, 75.1, 72.3, 63.7), (125, 339.7, -0.794, 0.608, 92.5, 89.5, 85.3, 77.1, 74.2, 65.2), (121.2, 334.6, -0.763, 0.646, 94.9, 91.7, 87.4, 78.8, 75.7, 66.4), (117, 329.8, -0.72, 0.694, 97, 93.7, 89.3, 80.1, 76.9, 67.2),
    (112.3, 325.4, -0.664, 0.748, 98.8, 95.4, 90.8, 81.2, 77.8, 67.7), (107.4, 321.3, -0.599, 0.801, 100.3, 96.8, 91.9, 81.9, 78.4, 68.1), (102.1, 317.6, -0.528, 0.849, 101.6, 97.8, 92.7, 82.4, 78.8, 68.3), (96.6, 314.5, -0.463, 0.886, 102.7, 98.3, 93, 82.6, 79, 68.4),
    (90.9, 312, -0.421, 0.907, 102.9, 98.3, 92.9, 82.3, 78.7, 68.3), (85.1, 310, -0.419, 0.908, 102.6, 98.1, 92.3, 81.7, 78.1, 67.7), (79.4, 308.2, -0.461, 0.887, 102.2, 97.8, 91.6, 81, 77.4, 66.9), (74, 305.8, -0.538, 0.843, 101.9, 97.8, 91.3, 80.6, 77, 66.4),
    (69.3, 302.5, -0.628, 0.778, 102.1, 98, 91.6, 80.9, 77.2, 66.6), (65.2, 298.2, -0.705, 0.709, 102.8, 98.8, 93.3, 81.8, 78.1, 67.6), (61.6, 293.2, -0.757, 0.653, 103.8, 99.9, 94.6, 83.1, 79.5, 68.9), (57.9, 288.1, -0.784, 0.621, 104.9, 101.1, 95.8, 85, 80.8, 70.2),
    (54.1, 283.1, -0.792, 0.61, 105.9, 102.2, 96.9, 86.3, 82.7, 71.3), (50.1, 278.1, -0.789, 0.615, 106.9, 103.1, 97.8, 87.2, 83.6, 72.1), (46.1, 273.2, -0.78, 0.626, 107.8, 104, 98.7, 88.1, 84.5, 73.5), (42.1, 268.2, -0.77, 0.638, 108.8, 105, 99.8, 89.2, 85.5, 74.6),
    (38.1, 263.2, -0.762, 0.648, 109.9, 106.1, 100.9, 90.3, 86.7, 75.4), (34, 258.2, -0.755, 0.656, 110.9, 107.2, 102, 91.5, 87.8, 76.1), (29.6, 253.5, -0.752, 0.659, 111.9, 108.2, 103.1, 92.6, 88.8, 76.6), (25.2, 248.8, -0.758, 0.652, 112.9, 109.3, 104.2, 93.7, 89.8, 77),
    (20.8, 244.1, -0.776, 0.631, 114, 110.4, 105.5, 94.8, 90.7, 77.4), (16.7, 239.2, -0.803, 0.596, 115.2, 111.8, 107, 96.2, 92, 78.1), (13.1, 234, -0.832, 0.554, 116.6, 113.4, 108.7, 97.9, 93.6, 79.4), (9.8, 228.5, -0.856, 0.517, 118.4, 115.3, 110.8, 99.8, 95.4, 81.1),
    (6.9, 222.9, -0.867, 0.498, 120.4, 117.5, 112.9, 101.9, 97.4, 83.1), (4.2, 217.2, -0.864, 0.504, 122.6, 119.7, 115.1, 103.8, 99.4, 84.8), (1.2, 211.7, -0.846, 0.534, 124.9, 122, 117.1, 105.5, 100.9, 86.2), (-2.2, 206.3, -0.816, 0.577, 127.1, 123.9, 118.8, 106.7, 102, 87.1),
    (-6, 201.3, -0.784, 0.621, 129, 125.5, 120, 107.5, 102.7, 87.7), (-10.3, 196.7, -0.757, 0.653, 130.4, 126.6, 120.8, 107.9, 103.1, 88), (-14.8, 192.1, -0.745, 0.667, 131.5, 127.4, 121.4, 108.2, 103.3, 88.4), (-19.3, 187.6, -0.748, 0.664, 132.4, 128.1, 121.9, 108.6, 103.7, 88.9),
    (-23.6, 182.9, -0.764, 0.646, 133.2, 128.9, 122.6, 109.3, 104.5, 90), (-27.6, 177.9, -0.785, 0.619, 134.2, 129.9, 123.6, 110.5, 105.8, 91.6), (-31.4, 172.8, -0.806, 0.592, 135.4, 131, 124.8, 112, 107.5, 93.5), (-34.9, 167.5, -0.821, 0.571, 136.6, 132.4, 126.3, 113.8, 109.4, 95.6),
    (-38.5, 162.1, -0.831, 0.556, 138, 133.8, 127.9, 115.8, 111.5, 97.8), (-41.9, 156.8, -0.84, 0.542, 139.3, 135.3, 129.5, 117.8, 113.6, 100), (-45.4, 151.5, -0.85, 0.527, 140.7, 136.8, 131.3, 119.9, 115.7, 102.2), (-48.8, 146.2, -0.86, 0.511, 142.1, 138.3, 133.1, 122, 117.8, 104.3),
    (-51.9, 140.9, -0.868, 0.497, 143.6, 140.1, 135, 124.2, 120, 106.3), (-54.8, 135.4, -0.875, 0.483, 145.2, 141.9, 137.1, 126.4, 122.1, 108.2), (-57.6, 129.8, -0.884, 0.467, 146.9, 143.8, 139.1, 128.2, 123.7, 109.9), (-60.5, 124.3, -0.894, 0.449, 148.4, 145.5, 140.9, 129.5, 124.7, 111.4),
    (-63.5, 118.8, -0.901, 0.433, 149.9, 147.1, 142.2, 130, 124.9, 112.9), (-66.2, 113.2, -0.905, 0.425, 151.4, 148.4, 143.2, 130, 124.9, 114.3), (-68.7, 107.5, -0.904, 0.427, 152.8, 149.7, 143.8, 130, 125.1, 115.7), (-71, 101.8, -0.896, 0.443, 154.1, 150.5, 144.2, 130, 125.4, 116.6),
    (-73.4, 96.2, -0.881, 0.473, 154.8, 151, 144.2, 130, 125.7, 117.2), (-76.3, 90.9, -0.859, 0.511, 155, 150.7, 143.6, 129.7, 125.6, 117.3), (-79.8, 85.7, -0.839, 0.544, 154.5, 149.9, 142.6, 129.2, 125.4, 117.2), (-83.7, 80.7, -0.831, 0.556, 153.6, 148.7, 141.5, 128.6, 124.9, 116.8),
    (-87.6, 75.8, -0.841, 0.54, 152.5, 147.6, 140.5, 128.1, 124.7, 116.4), (-91.1, 70.7, -0.864, 0.504, 151.7, 146.8, 140, 128.3, 125.1, 116.7), (-94.1, 65.3, -0.886, 0.464, 151.3, 146.6, 140, 129.1, 126.1, 117.5), (-96.3, 59.7, -0.9, 0.436, 151.2, 146.8, 140.6, 130.3, 127.4, 118.5),
    (-98.3, 54, -0.903, 0.431, 151.2, 147.1, 141.4, 131.5, 128.6, 119.1), (-100.6, 48.4, -0.896, 0.443, 150.9, 147.2, 141.8, 132.3, 129.4, 119.2), (-103.5, 43, -0.885, 0.466, 150.1, 146.7, 141.8, 132.4, 129.4, 118.6), (-106.8, 37.9, -0.874, 0.487, 148.9, 145.8, 141.2, 131.9, 128.7, 117.2),
    (-110.2, 32.7, -0.869, 0.496, 147.5, 144.6, 140.2, 130.8, 127.4, 115.4), (-113.4, 27.4, -0.875, 0.485, 146.1, 143.3, 139, 129.4, 125.7, 113.3), (-116.2, 22, -0.893, 0.45, 144.8, 142, 137.6, 127.6, 123.8, 111), (-118.7, 16.7, -0.92, 0.393, 143.6, 140.7, 136.2, 125.7, 121.7, 108.6),
    (-121, 11.3, -0.949, 0.315, 142.5, 139.4, 134.6, 123.8, 119.6, 106.5), (-123, 5.8, -0.976, 0.22, 141.5, 138.3, 133.3, 122.1, 117.9, 104.8), (-124.1, 0.1, -0.994, 0.11, 140.7, 137.3, 132.2, 121, 116.9, 104.1), (-124.4, -5.9, -1, 0.001, 140.1, 136.7, 131.6, 120.7, 116.7, 104.5),
    (-123.8, -11.8, -0.995, -0.097, 139.8, 136.4, 131.5, 121, 117.2, 105.6), (-122.5, -17.8, -0.984, -0.176, 139.5, 136.2, 131.5, 121.6, 118.1, 107), (-121.1, -23.6, -0.973, -0.231, 139.2, 136.1, 131.5, 122.2, 118.8, 108.3), (-119.5, -29.3, -0.966, -0.258, 138.9, 135.8, 131.5, 122.6, 119.4, 109.3),
    (-118, -34.6, -0.966, -0.257, 138.5, 135.6, 131.5, 123, 119.8, 109.9), (-116.4, -39.6, -0.969, -0.246, 138.1, 135.3, 131.4, 123.2, 120.1, 110.5), (-115.1, -44.3, -0.969, -0.247, 137.6, 134.9, 131.1, 123.1, 120.2, 110.7), (-114.2, -49.3, -0.963, -0.27, 137, 134.3, 130.6, 122.8, 119.9, 110.6),
    (-113.2, -54.6, -0.949, -0.315, 136.4, 133.6, 130, 122.3, 119.4, 110.3), (-111.7, -60.1, -0.925, -0.379, 135.8, 133.1, 129.4, 121.7, 118.9, 109.9), (-109.3, -65.6, -0.887, -0.461, 135.5, 132.7, 129, 121.4, 118.6, 109.6), (-106, -70.8, -0.832, -0.555, 135.4, 132.6, 128.9, 121.2, 118.4, 109.6),
    (-102.2, -75.8, -0.76, -0.649, 135.5, 132.7, 128.9, 121.3, 118.5, 109.8), (-98, -80.4, -0.676, -0.737, 135.7, 132.9, 129.2, 121.7, 118.9, 110.2), (-93.3, -84.4, -0.585, -0.811, 136, 133.4, 129.8, 122.4, 119.8, 111.3), (-88.1, -87.7, -0.496, -0.868, 136.5, 134.1, 130.8, 123.8, 121.3, 113.2),
    (-82.5, -90.1, -0.423, -0.906, 137.3, 135.1, 132.1, 125.7, 123.3, 115.6), (-76.6, -92.1, -0.38, -0.925, 138.3, 136.4, 133.7, 127.8, 125.6, 118.3), (-70.6, -93.9, -0.378, -0.926, 139.3, 137.6, 135.2, 129.8, 127.6, 120.5), (-64.8, -95.9, -0.417, -0.909, 140.3, 138.7, 136.5, 131.4, 129.3, 122.1),
    (-59.4, -98.3, -0.481, -0.877, 141, 139.6, 137.6, 132.6, 130.5, 123), (-54.4, -101.5, -0.546, -0.837, 141.4, 140.1, 138.3, 133.4, 131.3, 123.7), (-49.7, -105.2, -0.598, -0.802, 141.5, 140.4, 138.7, 134.1, 132, 124.2), (-45, -109.4, -0.627, -0.779, 141.5, 140.4, 138.9, 134.5, 132.5, 124.7),
    (-40.3, -113.6, -0.635, -0.772, 141.3, 140.4, 138.9, 134.8, 132.9, 125.3), (-35.4, -117.8, -0.623, -0.782, 141.2, 140.2, 138.9, 135, 133.2, 125.9), (-30.3, -121.7, -0.598, -0.801, 141.1, 140.1, 138.7, 135, 133.3, 126.3), (-25.1, -125.5, -0.57, -0.822, 141.1, 140, 138.5, 134.9, 133.2, 126.5),
    (-19.8, -129, -0.546, -0.838, 141, 139.9, 138.3, 134.6, 133, 126.5), (-14.4, -132.3, -0.532, -0.847, 141, 139.8, 138.2, 134.4, 132.9, 126.6), (-9, -135.4, -0.528, -0.849, 141.1, 139.8, 138.1, 134.3, 132.7, 126.7), (-3.5, -138.6, -0.533, -0.846, 141, 139.7, 138, 134.1, 132.6, 126.7),
    (1.8, -141.9, -0.545, -0.838, 140.9, 139.6, 137.8, 134, 132.4, 126.7), (7.1, -145.5, -0.562, -0.827, 140.7, 139.5, 137.7, 133.8, 132.2, 126.6), (12.3, -149.3, -0.582, -0.813, 140.5, 139.3, 137.5, 133.7, 132.1, 126.5), (17.5, -153, -0.608, -0.794, 140.3, 139.1, 137.4, 133.6, 132.1, 126.5),
    (22.6, -156.8, -0.648, -0.761, 140, 138.9, 137.3, 133.6, 132.1, 126.5), (27.4, -160.7, -0.706, -0.708, 139.8, 138.7, 137.2, 133.6, 132.1, 126.5), (31.7, -164.8, -0.775, -0.632, 139.6, 138.5, 137, 133.5, 132, 126.6), (35.1, -169.3, -0.841, -0.541, 139.5, 138.3, 136.8, 133.3, 131.9, 126.5),
    (37.4, -174.3, -0.886, -0.464, 139.3, 138.1, 136.4, 132.9, 131.4, 126.2), (39.1, -179.6, -0.905, -0.426, 139.1, 137.7, 135.9, 132.2, 130.7, 125.3), (40.7, -184.9, -0.899, -0.438, 138.9, 137.4, 135.4, 131.3, 129.8, 124.1), (42.8, -190, -0.87, -0.494, 138.8, 137.2, 134.9, 130.5, 128.7, 122.7),
    (45.8, -194.8, -0.818, -0.575, 138.8, 137.1, 134.7, 129.8, 127.9, 121.4), (49.5, -199.1, -0.751, -0.661, 139, 137.3, 134.7, 129.4, 127.4, 120.5), (53.8, -203.2, -0.68, -0.734, 139.2, 137.5, 134.9, 129.2, 127, 119.9), (58.4, -207.1, -0.621, -0.784, 139.5, 137.8, 135.2, 129.2, 126.9, 119.6),
    (63.3, -210.6, -0.584, -0.812, 139.8, 138.2, 135.6, 129.4, 127, 119.4), (68.5, -213.8, -0.569, -0.822, 140.1, 138.7, 136, 129.7, 127.3, 119.5), (73.6, -216.8, -0.565, -0.825, 140.4, 139, 136.5, 130.1, 127.6, 119.6), (78.5, -219.9, -0.561, -0.828, 140.5, 139.2, 136.7, 130.2, 127.7, 119.6),
    (83, -223.4, -0.552, -0.834, 140.5, 139.2, 136.6, 130.1, 127.6, 119.4), (87.3, -226.8, -0.541, -0.841, 140.3, 138.9, 136.5, 129.9, 127.3, 119), (91.6, -229.8, -0.524, -0.852, 140.1, 138.8, 136.3, 129.8, 127.2, 118.8), (96.2, -232.2, -0.493, -0.87, 139.9, 138.6, 136.2, 129.9, 127.4, 118.9),
    (101, -234.4, -0.448, -0.894, 139.6, 138.4, 136.1, 130, 127.5, 119.2), (105.7, -236.7, -0.4, -0.917, 139.2, 138, 135.8, 130, 127.6, 119.5), (110.5, -238.9, -0.358, -0.934, 138.8, 137.5, 135.4, 129.8, 127.5, 119.7), (115.4, -240.9, -0.32, -0.947, 138.3, 137.1, 135, 129.7, 127.5, 120.1),
    (120.7, -242.5, -0.275, -0.961, 137.8, 136.6, 134.6, 129.6, 127.5, 120.6), (126.4, -243.8, -0.216, -0.976, 137.2, 136, 134.1, 129.4, 127.5, 121.1), (132.3, -245, -0.144, -0.99, 136.6, 135.4, 133.5, 128.9, 127.2, 121.4), (138.3, -246, -0.059, -0.998, 135.9, 134.7, 132.8, 128.3, 126.7, 121.4),
    (144.3, -246.4, 0.033, -0.999, 135.3, 134, 132, 127.6, 126, 121.1), (150.3, -246, 0.121, -0.993, 134.7, 133.4, 131.3, 127, 125.4, 120.7), (156.2, -244.6, 0.182, -0.983, 134.1, 132.8, 130.7, 126.4, 124.9, 120.3), (162.1, -242.6, 0.195, -0.981, 133.5, 132.2, 130.2, 126, 124.5, 120),
    (168, -240.6, 0.141, -0.99, 132.6, 131.4, 129.6, 125.6, 124.1, 119.8), (173.8, -239.4, 0.014, -1, 131.3, 130.3, 128.7, 125.2, 123.9, 120)]


def crags(B):
    """Doleritwand: Säulen und Kerben über einer Halde. Das Gelände der Welt kennt hier nur einen Hang, darum steht die Wand gut 10 m davor"""
    N, st, r = B.N, B.st, zufall(41)
    n0 = len(CRAGS)
    rausch = [[float(r.uniform(-1, 1)) for _ in range(n0)] for _ in range(10)]
    idx = list(range(n0)) if st == 0 else list(range(0, n0, 2 if st == 1 else 5))
    if idx[-1] != n0 - 1:
        idx.append(n0 - 1)
    L = (7, 5, 2)[st]
    ringe = []
    for i in idx:
        x, y, nx, ny, h18, h10, h0, t18, t24, t42 = CRAGS[i]
        e = min(1., i / 7., (n0 - 1 - i) / 12.)                                       # zu den Enden läuft die Wand in den Hang aus
        kerbe = max(0., math.sin(i * .37) * math.sin(i * .113 + 1.) - .55) * 9.       # Rinnen wie Cat's Nick
        lippe = (11.5 + rausch[0][i] * 1.6 + math.sin(i * .5) * 1.2 - kerbe) * e - 8. * (1 - e)
        oben = h10 + .6 + (rausch[1][i] * .8 + 1.4 - kerbe * .5) * e
        fuss = t24 + min(6., (h10 - t24) * .22) * e
        P = lambda d, z: N.punkt((x + nx * d, y + ny * d, z - CNULL))
        reihe = [P(-20., h18 - 1.4), P(-9., h10 + .25), P(lippe, oben)]
        for k in range(1, L + 1):
            f = k / L
            vor = f * 5.5 * e + (rausch[9][i] * 1.7 * math.sin(math.pi * f) + rausch[1 + k][i] * .45 + math.sin(k * 2.3 + i * .2) * .4) * e * (k < L)  # Säulen
            reihe.append(P(lippe + vor, oben + (fuss - oben) * f + (rausch[1 + k][i] * .8 * e if k < L else 0.)))
        reihe.append(P(max(lippe + 14., 31.), t24 - .2 + (t42 - t24) * .38 + .5 * e))
        reihe.append(P(44., t42 - 2.2))
        ringe.append(reihe)
    m = len(ringe[0])
    for a, b in zip(ringe, ringe[1:]):
        for k in range(m - 1):
            mat = 'gras' if k < 2 else 'fels' if k < 2 + L else 'halde'
            if (k + ringe.index(a)) % 2:
                N.flaeche([a[k], a[k + 1], b[k + 1]], mat), N.flaeche([a[k], b[k + 1], b[k]], mat)
            else:
                N.flaeche([a[k], a[k + 1], b[k]], mat), N.flaeche([a[k + 1], b[k + 1], b[k]], mat)


CNULL = 60.


def salisbury_crags(lib, aus):
    """x Ost, y Nord (nord 0), z = 0 auf 60 m über dem Meer"""
    M = Mal('salisbury-crags', lib, aus, name='Salisbury Crags', gross=2.4, orm=True, atlas=(2048, 1024, 1024))
    stoffe(M, .19, (1.22, 1., .77), True)
    M.foto('halde', 'Grass001', 3.4, einfarbig=True, streu=True, hell=.075, farbe=(1.08, 1.02, .50), schmutz=.5, var=.35)

    def netze(st):
        B = huelle(M, 'crags', st)
        crags(B)
        return [B.N]
    abschluss(M, netze, (.3, 1.2, 4.))
    w = welt(55.9465, -3.1725, 0.)
    um = CRAGS[::12] + CRAGS[-1:]
    band = [w(q[0] - q[2] * 16, q[1] - q[3] * 16) for q in um] + [w(q[0] + q[2] * 38, q[1] + q[3] * 38) for q in um[::-1]]
    M.fertig(55.9465, -3.1725, 0., sicht=6000, front=290., hoehe=CNULL, grund=band)


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['st_giles', 'the_hub', 'tron_kirk', 'holyrood_palace', 'scott_monument', 'edinburgh_castle', 'salisbury_crags']):
        globals()[w](a[0], a[1])
