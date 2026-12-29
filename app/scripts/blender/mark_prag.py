# Prag: Veitsdom (großer Südturm mit Umgang und Kupferhelm, zwei durchbrochene Westtürme, Goldene Pforte, Netz aus Strebepfeilern um den Chor, Rautendach).
# Eigene Achsen des Doms: +y = Osten (Chor, Kompass 70,6), +x = Süden, z oben, Meter, z = 0 am Pflaster des dritten Burghofs. Maße aus dem Umriss der Karte und aus entzerrten Fotos.
# Aufruf: blender -b --factory-startup -P mark_prag.py -- <Texturensammlung> <Ausgabeordner> [veitsdom]
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark import R, argumente  # noqa: E402
from mark_teile_europa import Gotik, bogenlinie, fensterwand, kappe, stoffe_gotik, wandlage, weltpunkt  # noqa: E402
from mark_koeln import dachkamm, giebelfeld, pfeilerbuendel, ringband, ringzug, strebefuss, vorbau  # noqa: E402

VEIT = 50.090859, 14.400564, 70.6
TIEF = -4.
BM, BA, TS, TR, FI = 6.9, 20.4, 15.4, 36.4, 50.   # Hochwand, Außenwand der Kapellen, Traufe Kapellen und Hochschiff, First
JS = [-47.6, -40.1, -32.6, -25.6]                 # Joche Langhaus Süd (bis zum großen Turm)
JN = [-47.6, -40.1, -32.6, -25.1, -16.8, -8.]     # Nord
JC = [8., 15., 22., 29., 36.2, 43.5]           # Chor
YC = 43.5                                         # Mitte des Chorschlusses
WI = [math.radians(-90 + 36 * k) for k in range(6)]
TX, TY = 18.1, -17.1                              # Achse des großen Turms
WX, WY, WK = 11.1, -54.3, 4.3                     # Westtürme


def rad(w, r):
    return (math.sin(w) * r, YC + math.cos(w) * r)


def obergaden(u, b=5.3):
    return dict(u=u, z=18.3, b=b, h=9.4, bi=b * .82, tief=.9, sohle=.3)


def hochwand(B, a, b, fen):
    """Wand des Hochschiffs: Maßwerkfenster, darüber ein Band schmaler Blendbögen, Gesims, Brüstung"""
    l = math.dist(a, b)
    P = fensterwand(B, a, b, TS - .3, TR, fen)
    if B.st < 2:
        B.blende(P, 0, l, 33.1, 35.9, .06, 1.1)
        ringzug(B, a, b, 33., .3, .5)
        ringzug(B, a, b, TR, .5, .7)
        B.bruestung([a, b], TR + .2, 1.5, .4)


def unterwand(B, a, b, fen, mat='quader', zo=TS):
    fensterwand(B, a, b, TIEF, zo, fen, mat=mat)
    if B.st < 2:
        ringzug(B, a, b, zo, .5, .7)
        B.bruestung([a, b], zo + .2, 1.35, .35)


def zeltdach(B, x, y, r, z0, z1):
    """Steiles vierseitiges Zeltdach über einer Kapelle"""
    e = [(x - r, y - r, z0), (x + r, y - r, z0), (x + r, y + r, z0), (x - r, y + r, z0)]
    for p, q in zip(e, e[1:] + e[:1]):
        B.N.schraeg([p, q, (x, y, z1)], 'gruen', kantig=True)


def langhaus(B):
    st = B.st
    for s, ls in ((1, JS), (-1, JN)):
        d = (s, 0.)
        for y0, y1 in zip(ls, ls[1:]):
            l, ym = y1 - y0, (y0 + y1) / 2
            a, b = wandlage((s * BA, ym), d, l / 2)
            unterwand(B, a, b, [dict(u=l / 2, z=2.8, b=5.2, h=6.6, bi=4.1, tief=.9)])
            f = lambda *p: B.N.schraeg([(s * x, y, z) for x, y, z in (p if s > 0 else p[::-1])], 'gruen')
            f((BA - .1, y0, TS + .1), (BA - .1, y1, TS + .1), (BM, y1, 17.9), (BM, y0, 17.9))
            if y1 < -20:
                zeltdach(B, s * 16.9, ym, 2.75, TS + .5, 21.6)
            a, b = wandlage((s * BM, ym), d, l / 2)
            hochwand(B, a, b, [obergaden(l / 2)])
        for y in ls[1:-1]:
            strebe(B, 0, y, d, chor=False)
    a, b = wandlage((BM, -16.8), (1, 0), 8.8)   # Hochwand hinter dem Turm
    B.N.wand(a, b, TS, TR, 'quader', [])
    for s in (1, -1):  # Anschluss an die Westtürme: Stirn der Kapellen und kurzes Stück Hochwand
        a, b = wandlage((s * (BM + BA) / 2, JS[0]), (0, -1), (BA - BM) / 2)
        unterwand(B, a, b, [])
        B.N.flaeche([(*a, TS), (*b, TS), (*(a if s > 0 else b), 18.)], 'quader')
        a, b = wandlage((s * BM, JS[0] - 1.7), (s, 0), 1.7)
        B.N.wand(a, b, TIEF, TR + .2, 'quader', [])
    for o in (1, -1):  # Querhaus Nord: Seitenwände unterhalb der Kapellentraufe
        a, b = wandlage((-22.3, o * 8.), (0, o), 1.95)
        B.N.wand(a, b, TIEF, TS + .1, 'quader', [])


def strebe(B, x, y, d, chor, r0=0.):
    """Strebepfeiler vor der Kapellenwand, hoher Pfeiler auf dem Dach, zwei Bögen übereinander zur Hochwand, Fialen über dem Hauptgesims"""
    st = B.st
    if st < 2 or not chor:
        strebefuss(B, x, y, d, 1.5, BA - .3 - r0, BA + 1.3 - r0, 12.6)
    if chor:
        pfeilerbuendel(B, x, y, d, 16.6 - r0, 19.6 - r0, 14.5, 31., 41.5, b=1.55, reich=2)
        pfeilerbuendel(B, x, y, d, 11.6 - r0, 13.3 - r0, 16., 32.5, 43., b=1.3, reich=1)
        if st < 2:
            for ta, za, ti, zi in ((16.6, 20., 13.3, 24.2), (16.6, 26.4, 13.3, 30.2), (11.6, 23.6, BM, 29.), (11.6, 29.6, BM, 34.2)):
                B.strebebogen(x, y, d, ta - r0, za, ti - (r0 if ti > 8 else 0.), zi, b=.55, hoch=1.2)
    else:
        pfeilerbuendel(B, x, y, d, 13.4, 17.2, 14.5, 29.5, 39.6, b=1.35, reich=2)
        if st < 2:
            for za, zi in ((21., 27.), (27.4, 33.)):
                B.strebebogen(x, y, d, 13.4, za, BM, zi, b=.55, hoch=1.2)
    if st < 2:
        B.fiale(x + d[0] * (BM + .55), y + d[1] * (BM + .55), 33.2, .95, 9.6, ax=d, schaft=.42)


# ---------- Westfront ----------
def westturm(B, s):
    N, st, cx, cy = B.N, B.st, s * WX, WY
    for i, d in enumerate([(0, -1), (s, 0), (0, 1), (-s, 0)]):  # Westen, außen, Osten, innen
        a, b = wandlage((cx + d[0] * WK, cy + d[1] * WK), d, WK)
        m = WK
        unten = [dict(u=m, z=3.4, b=3.6, h=6.4, bi=2.6, tief=.8, bahnen=2)] if i == 1 else []
        if i != 3:
            fensterwand(B, a, b, TIEF, TS + .6, unten)
        if i != 3 or st == 0:
            fensterwand(B, a, b, TS + .6, 33.1, [dict(u=m, z=18.6, b=4.0, h=8.6, bi=2.7, tief=1.1, bahnen=2, feld=(m - 2.9, m + 2.9, 32.8), gross=1)] if i in (0, 1) else [])
        P = fensterwand(B, a, b, 33.1, 38.2, [])
        if st < 2:
            B.blende(P, 1.0, 2 * WK - 1.0, 33.7, 37.6, .1, 1.15)
        fensterwand(B, a, b, 38.2, 54.7, [dict(u=m, gross=1, feld=(m - 2.7, m + 2.7, 54.3), z=39.4, b=3.9, h=10.4, bi=2.5, tief=1.3, bahnen=2, wimp=dict(w=2.6, z0=50.6, z1=58., v=.5, frei=55.2))])
        if st < 2:
            a1, b1 = wandlage((cx + d[0] * WK, cy + d[1] * WK), d, WK - 1.)
            for z in ((TS + .6, 33.1, 38.2, 54.7) if i != 3 else (54.7,)):
                ringzug(B, a1, b1, z, .5, .6)
            B.bruestung([a1, b1], 54.9, 1.5, .5)
    for ix, iy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):  # Ecken: je zwei Strebepfeiler, nach oben schmaler, mit Fialen vor jedem Absatz
        innen = ix * s < 0
        for z0, z1, v, e in ((TIEF, TS + .6, 1.75, 2.0), (TS + .6, 33.1, 1.45, 1.8), (33.1, 46.8, 1.05, 1.6)):
            for d, q in (((ix, 0), (0, iy)), ((0, iy), (ix, 0))):
                if innen and d[0] and z1 < 40 or iy > 0 and d[1] and z1 < 34 and st:
                    continue
                x, y = cx + q[0] * (WK - e / 2 + .35), cy + q[1] * (WK - e / 2 + .35)
                B.pfeiler(x, y, d, z0, z1, e, WK - .3, WK + v, einheit=e, hinten=False, dach=.9, glatt=z0 < 0)
                if st == 0:
                    c = (x + d[0] * (WK + v), y + d[1] * (WK + v))
                    h = (z1 - max(0, z0))
                    B.pfeiler(*c, d, max(0, z0), z0 + (z1 - z0) * .56, e * .62, -.05, .42, einheit=e, hinten=False)
                    B.fiale(c[0] + d[0] * .15, c[1] + d[1] * .15, z0 + (z1 - z0) * .56, e * .6, h * .30, ax=d, schaft=.42, blume=False)
                if st < 2:
                    B.fiale(x + d[0] * (WK + v - .75), y + d[1] * (WK + v - .75), z1, e * .72, 7.2 if z1 < 40 else 8.6, ax=d, schaft=.42)
        mx, my = cx + ix * (WK - .15), cy + iy * (WK - .15)  # Eckfialen neben dem Achteck
        B.pfeiler(mx, my, (0, 1), 46. if st < 2 else 33., 55.4, 1.9, -.95, .95, einheit=1.9)
        B.fiale(mx, my, 55.4, 1.6, 9.6, schaft=.42)
    N.flaeche([(cx - WK, cy - WK, 54.8), (cx + WK, cy - WK, 54.8), (cx + WK, cy + WK, 54.8), (cx - WK, cy + WK, 54.8)], 'stein')
    o8 = B.ringn(3.05, (cx, cy))
    for k in range(8):
        a, b = o8[k], o8[(k + 1) % 8]
        l = math.dist(a, b)
        fensterwand(B, a, b, 54.7, 61.9, [dict(u=l / 2, z=55.9, b=1.7, h=3.6, bi=1.15, tief=.5, bahnen=2, sohle=.2, gross=1)] if k % 2 == 0 and st < 2 else [])
        if st < 2:
            c = ((a[0] - cx) / 3.3, (a[1] - cy) / 3.3)
            B.fiale(a[0] + c[0] * .15, a[1] + c[1] * .15, 57., .85, 7.6, ax=c, schaft=.6, blume=False)
            B.bruestung([a, b], 62., 1.1, .3)
    ringband(B, o8, 61.9, .4, .6)
    # Helm: acht Rippen, waagrechte Ringe, dazwischen offenes Maßwerk
    zf, zt = 61.9, 80.4
    rh = lambda z: .28 + (zt - z) * .122
    lagen = [zf, 63.8, 65.7, 67.6, 69.4, 71.2, 73., 75., 77.4, zt] if st == 0 else [zf, 68., 74., zt] if st == 1 else [zf, zt]
    kk = 1 / math.cos(math.pi / 8)
    ec = lambda k, z, v=0.: (cx + (rh(z) * kk + v) * math.sin(math.pi / 8 + math.pi / 4 * k), cy - (rh(z) * kk + v) * math.cos(math.pi / 8 + math.pi / 4 * k), z)
    for k in range(8):
        for z0, z1 in zip(lagen, lagen[1:]):
            q = [ec(k - 1, z0), ec(k, z0), ec(k, z1), ec(k - 1, z1)]
            if st == 2:
                N.flaeche(q, 'helmfern')
                continue
            N.flaeche(q, 'helm', uv=[(0, .30), (1, .30), (1, 1), (0, 1)] if z0 < 75 else [(.5, .5), (1.5, .5), (1.5, .52), (.5, .52)])
            if st == 0 and z0 > zf:
                a, b, c, e = ec(k - 1, z0 - .22, .03), ec(k, z0 - .22, .03), ec(k, z0, .16), ec(k - 1, z0, .16)
                N.flaeche([a, b, c, e], 'stein')
                N.flaeche([e, c, ec(k, z0 + .08), ec(k - 1, z0 + .08)], 'stein')
        if st < 2:
            w1 = math.pi / 8 + math.pi / 4 * k
            t = (math.cos(w1), math.sin(w1))
            bb = lambda z: .10 + .20 * (zt - z) / (zt - zf)
            f = lambda z, sg, v: (ec(k, z, v)[0] + t[0] * bb(z) * sg, ec(k, z, v)[1] + t[1] * bb(z) * sg, z)
            for p0, p1 in (((-1, -.08), (0, .26)), ((0, .26), (1, -.08)), ((1, -.08), (-1, -.08)))[:3 if st == 0 else 2]:
                N.flaeche([f(zf, *p0), f(zf, *p1), f(zt, *p1), f(zt, *p0)], 'stein')
            if st == 0:
                n = 15
                N.flaeche([ec(k, zf, .15), ec(k, zf, .85), ec(k, zt, .62), ec(k, zt, .10)], 'krabbe', uv=[(0, .3), (0, .7), (n, .7), (n, .3)])
    if st < 2:
        N.dreh([(.35, zt - .3), (.5, zt + .3), (.2, zt + .8), (.16, zt + 1.6), (.2, zt + 2.), (0, zt + 2.6)], 'stein', n=6 if st == 0 else 4, mitte=(cx, cy), zu=False)
        B.blattkreuz(cx, cy, zt + .9, .85, .9, .16)
    else:
        N.dreh([(.3, zt), (.7, zt + 1.4), (0, zt + 2.6)], 'stein', n=4, mitte=(cx, cy), zu=False)


def rose(B, P, u, z, r, tief=.5):
    """Fensterrose: Kreis mit Strahlenmaßwerk aus dem Bogen eu_prag, tiefe runde Laibung"""
    n = {0: 28, 1: 14, 2: 8}[B.st]
    k = [(math.cos(TAU * i / n), math.sin(TAU * i / n)) for i in range(n)]
    B.q([P(u + x * r, z + y * r, -tief) for x, y in k], 'rose', [(.25 + x * .247, .25 + y * .247) for x, y in k])
    if B.st < 2:
        for (x0, y0), (x1, y1) in zip(k, k[1:] + k[:1]):
            B.q([P(u + x0 * r, z + y0 * r, -tief), P(u + x1 * r, z + y1 * r, -tief), P(u + x1 * r * 1.05, z + y1 * r * 1.05, .1), P(u + x0 * r * 1.05, z + y0 * r * 1.05, .1)][::-1], 'stein')


TAU = 2 * math.pi


def westmitte(B):
    st, w = B.st, 6.6
    a, b = wandlage((0, WY - WK + .2), (0, -1), w)
    fensterwand(B, a, b, TIEF, TS + .6, [])
    vorbau(B, (0, WY - WK - 1.3), (0, -1), 4.2, 7.6, 1.5, 3.3, 5.2, 2.0, 15.4, 4.0)
    for s in (1, -1):
        vorbau(B, (s * WX, WY - WK - 1.0), (0, -1), 2.6, 6.6, 1.1, 2.0, 4.6, 1.3, 12.4, 2.5)
    P = fensterwand(B, a, b, TS + .6, 36.6, [])
    zr, r = 23.6, 5.15
    rose(B, P, w, zr, r, -.12)
    if st < 2:  # großer Spitzbogen um die Rose, Zwickel mit Blendmaßwerk, Band darüber
        n = 5 if st == 0 else 3
        bo = [(x, 24.4 + y) for x, y in bogenlinie(5.75, .72, n)]
        li = [(-5.75, 17.6)] + bo + [(-x, z) for x, z in bo[-2::-1]] + [(5.75, 17.6)]
        for (x0, z0), (x1, z1) in zip(li, li[1:]):
            f = lambda x, z, k, v: P(w + x * k, z if z < 18 else 24.4 + (z - 24.4) * k, v)
            B.q([f(x1, z1, 1.0, .62), f(x0, z0, 1.0, .62), f(x0, z0, .90, .05), f(x1, z1, .90, .05)], 'blende', [(.5, .2), (.5, .02), (0, .02), (0, .2)])
            B.q([f(x0, z0, 1.0, .62), f(x1, z1, 1.0, .62), f(x1, z1, 1.05, .62), f(x0, z0, 1.05, .62)], 'stein')
        ap = bo[-1][1]
        for q in ([(-w, 24.4), (-5.75, 24.4)] + bo[1:] + [(-w, ap)], [(5.75, 24.4), (w, 24.4), (w, ap)] + [(-x, z) for x, z in bo[:0:-1]]):
            B.q([P(w + x, z, .45) for x, z in q], 'blende', [((x + w) / 3, .02 + (z - 24.4) / (ap - 24.4) * .2) for x, z in q])
        B.blende(P, 0, 2 * w, ap, 36.4, .45, 1.3)
        ringzug(B, a, b, 36.6, .8, .6)
        B.bruestung([a, b], 36.8, 1.6, .6)
        ringzug(B, a, b, TS + .6, .5, .6)
    a, b = wandlage((0, WY - WK + 1.6), (0, -1), 5.5)
    giebelfeld(B, a, b, 36.6, 52.2, 2.4)


# ---------- Großer Südturm ----------
def zifferblatt(B, P, u, z, r, v):
    n = {0: 24, 1: 10, 2: 6}[B.st]
    k = [(math.cos(TAU * i / n), math.sin(TAU * i / n)) for i in range(n)]
    B.q([P(u + x * r, z + y * r, v) for x, y in k], 'uhr', [(.75 + x * .247, .25 + y * .247) for x, y in k])
    if B.st == 0:
        for (x0, y0), (x1, y1) in zip(k, k[1:] + k[:1]):
            B.q([P(u + x0 * r, z + y0 * r, v), P(u + x0 * r, z + y0 * r, v - .3), P(u + x1 * r, z + y1 * r, v - .3), P(u + x1 * r, z + y1 * r, v)], 'gold')


def suedturm(B):
    N, st, cx, cy = B.N, B.st, TX, TY
    kern, e = 7.2, 4.35
    # Stufen der Ecken: (von, bis, halbe Breite außen)
    stufen = [(TIEF, TS + .2, 9.1), (TS + .2, 33.4, 8.85), (33.4, 45.5, 8.5), (45.5, 55.2, 7.9)]
    seiten = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    for i, d in enumerate(seiten):  # Süden, Osten, Norden, Westen
        a, b = wandlage((cx + d[0] * kern, cy + d[1] * kern), d, kern)
        P = B.lage(a, b)
        m = kern
        if i == 0:
            fensterwand(B, a, b, TIEF, TS + .2, [dict(u=m, gross=1, z=2.6, b=5.6, h=5.4, bi=3.0, tief=1.2, sohle=1., feld=(m - 3.4, m + 3.4, 14.8))])
            fensterwand(B, a, b, TS + .2, 33.4, [dict(u=m, gross=1, z=18.4, b=5.7, h=8.4, bi=3.7, tief=1.1, sohle=1.6, mat='goldgitter')])
        elif i == 3:
            fensterwand(B, a, b, TS + .2, 33.4, [dict(u=m, gross=1, z=18.4, b=5.7, h=8.4, bi=3.7, tief=1.1, sohle=1.6)])
        elif i == 1:
            fensterwand(B, a, b, 30., 33.4, [])
        if i != 2:
            P = fensterwand(B, a, b, 33.4, 37.8, [])
            if st < 2:
                B.fries(P, m - 3.6, m + 3.6, 36.3, 37.7, .12)
                B.blende(P, m - 3.6, m + 3.6, 33.8, 36.3, .12, 1.0)
                for z in (33.4, 37.8):
                    ringzug(B, P(m - 3.7, 0)[:2], P(m + 3.7, 0)[:2], z, .9 if z < 35 else 1.3, .7)
            if i == 0 and st < 2:  # untere Uhr: nur vergoldete Ziffern auf dem Stein
                zifferblatt(B, P, m, 35.7, 1.55, .5)
        z0 = 37.8 if i != 2 else 40.
        P = fensterwand(B, a, b, z0, 55.4, [dict(u=m, gross=1, z=38.4 if i != 2 else 41., b=5.6, h=8.9 if i != 2 else 6.3, bi=3.9, tief=1.2, sohle=.9, bahnen=2, mat='schall', wimp=dict(w=3.5, z0=48.6, z1=54.6, v=.35, hinten=False, blume=0))])
        if i != 2:
            zifferblatt(B, P, m, 46.6, 1.95, -.55)
    for ix, iy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        for n, (z0, z1, h) in enumerate(stufen):
            if ix < 0 and iy > 0 and z1 < 40:
                continue
            eb = e - (9.1 - h) * .55
            r = eb / 2
            mx, my = cx + ix * (h - r), cy + iy * (h - r)
            for d in ((ix, 0), (0, iy), (-ix, 0), (0, -iy)):
                if (ix < 0 or iy > 0 and n == 0) and d[0] * ix > 0 and z1 < 34 and ix < 0:
                    continue
                aussen = d[0] * ix > 0 or d[1] * iy > 0
                a, b = wandlage((mx + d[0] * r, my + d[1] * r), d, r)
                P = B.lage(a, b)
                zq = z1 - (z1 - max(z0, 0)) * .42
                N.wand(a, b, z0, z1 if not aussen or n == 0 else zq, 'quader', [])
                if aussen and n:
                    B.blende(P, 0, eb, zq, z1, 0., 1.45)
                if aussen and st == 0:  # zwei schlanke Vorlagen mit Fialen je Seite: das dichte Stabwerk der Turmecken
                    for q, t, hz in ((-r * .52, .55, .62), (r * .52, .55, .62), (0., .95, .44)):
                        zz = max(z0, 0) + (z1 - max(z0, 0)) * hz
                        c = P(r + q, 0, 0)
                        B.pfeiler(c[0], c[1], d, max(z0, 0), zz, .95, -.05, t, einheit=.95, hinten=False, glatt=n == 0)
                        B.fiale(c[0] + d[0] * (t - .42), c[1] + d[1] * (t - .42), zz, .8, (z1 - zz) * .92, ax=d, schaft=.40, blume=False)
                elif aussen and st == 1:
                    c = P(r, 0, 0)
                    zz = max(z0, 0) + (z1 - max(z0, 0)) * .55
                    B.pfeiler(c[0], c[1], d, max(z0, 0), zz, 1.7, -.05, .8, einheit=1.7, hinten=False)
                    B.fiale(c[0] + d[0] * .1, c[1] + d[1] * .1, zz, 1.75, (z1 - zz) * .95, ax=d, schaft=.4, blume=False)
            q = [(mx - r, my - r), (mx + r, my - r), (mx + r, my + r), (mx - r, my + r)]
            N.flaeche([(x, y, z1) for x, y in q], 'stein')
            if st == 0:
                ringband(B, q, z1 + .1, .3, .6)
        if st < 2:  # Fialen auf den Turmecken
            for ox, oy in ((0, 0), (1.35, -1.2), (-1.2, 1.35)):
                B.fiale(cx + ix * (6.35 + ox * .5), cy + iy * (6.35 + oy * .5), 50.5, 1.3, 7.4, schaft=.5, blume=False)
    if st < 2:  # Brüstung über dem Unterbau
        B.bruestung([(cx + 9.1, cy - 9.1), (cx + 9.1, cy + 9.1)], TS + .4, 1.4, .35)
        ringzug(B, (cx + 9.1, cy - 9.1), (cx + 9.1, cy + 9.1), TS + .2, .5, .7)
        B.bruestung([(cx - 1., cy - 9.1), (cx + 9.1, cy - 9.1)], TS + .4, 1.4, .35)
    helm(B)


def helm(B):
    """Umgang der Renaissance (heller Stein, drei Öffnungen je Seite zwischen achteckigen Ecktürmchen) und der barocke Kupferhelm mit zwei Laternen"""
    N, st, cx, cy = B.N, B.st, TX, TY
    seiten = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    k, z0, z1 = 7.15, 55.2, 60.4
    for d in seiten:
        a, b = wandlage((cx + d[0] * k, cy + d[1] * k), d, k)
        P = B.lage(a, b)
        us = [k - 2.75, k, k + 2.75]
        N.wand(a, b, z0, z1, 'putz', [dict(u=u, z=56.4, b=2.05, h=1.75, bogen='rund', fuell=None, tief=.0, fein=3 if st == 0 else 1) for u in us] if st < 2 else [])
        for u in us:
            w = 1.02
            if st < 2:
                for q in ([P(u - w, 56.4, 0), P(u - w, 58.4, 0), P(u - w, 58.4, -.8), P(u - w, 56.4, -.8)], [P(u + w, 58.4, 0), P(u + w, 56.4, 0), P(u + w, 56.4, -.8), P(u + w, 58.4, -.8)], [P(u + w, 56.4, 0), P(u - w, 56.4, 0), P(u - w, 56.4, -.8), P(u + w, 56.4, -.8)]):
                    B.q(q, 'putz')
                B.q([P(u - w - .2, 56.2, -.8), P(u + w + .2, 56.2, -.8), P(u + w + .2, 59.1, -.8), P(u - w - .2, 59.1, -.8)], 'dunkel')
                B.q([P(u - w, 56.4, -.25), P(u + w, 56.4, -.25), P(u + w, 57.3, -.25), P(u - w, 57.3, -.25)], 'bruestung', [(0, 0), (2, 0), (2, 1), (0, 1)])
            else:
                B.q([P(u - w, 56.4, .05), P(u + w, 56.4, .05), P(u + w, 58.6, .05), P(u - w, 58.6, .05)], 'dunkel')
    ring = [(cx - k, cy - k), (cx + k, cy - k), (cx + k, cy + k), (cx - k, cy + k)]
    B.profil(ring, [(0, 60.), (.75, 60.6), (.85, 61.0), (.55, 61.3), (-1.6, 61.9)], 'kupferdunkel')
    N.flaeche([(x + (cx - x) * .2, y + (cy - y) * .2, 61.88) for x, y in ring], 'kupfer')
    n = 8 if st < 2 else 4
    for ix, iy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):  # Ecktürmchen mit Zwiebeln
        c = (cx + ix * 6.55, cy + iy * 6.55)
        B.eck([(1.72, 54.2), (1.72, 60. if st < 2 else 61.)], 'putz', c, n)
        if st < 2:
            B.eck([(1.72, 60.), (2.35, 60.6), (2.4, 61.0), (1.9, 61.4), (1.2, 62.0), (1.15, 62.9)], 'kupferdunkel', c, n)
        if st < 2:
            for o in range(8):
                a, b = B.ringn(1.72, c)[o], B.ringn(1.72, c)[(o + 1) % 8]
                Q = B.lage(a, b)
                l = math.dist(a, b)
                if st == 0 and o % 2 == 0:
                    B.q([Q(l / 2 - .28, 57., .03), Q(l / 2 + .28, 57., .03), Q(l / 2 + .28, 58., .03), Q(l / 2, 58.35, .03), Q(l / 2 - .28, 58., .03)], 'dunkel')
        N.dreh([(1.1, 62.8), (1.55, 63.5), (1.65, 64.1), (1.3, 64.9), (.62, 65.6), (.35, 66.6), (.22, 68.2)] if st < 2 else [(1.6, 61.), (1.6, 64.6), (0, 69.)], 'kupfer', n=(10, 6, 4)[st], mitte=c, zu=False)
        if st < 2:
            N.dreh([(0, 68.), (.34, 68.4), (0, 68.8)], 'gold', n=6, mitte=c, zu=False)
            N.quader(c[0] - .03, c[1] - .03, 68.7, c[0] + .03, c[1] + .03, 70.6, 'gold', ohne='u')
            N.flaeche([(c[0], c[1], 69.7), (c[0] + .1, c[1] + .9, 69.8), (c[0] + .1, c[1] + .9, 70.3), (c[0], c[1], 70.4)], 'gold')
            N.flaeche([(c[0], c[1], 69.7), (c[0] + .1, c[1] + .9, 69.8), (c[0] + .1, c[1] + .9, 70.3), (c[0], c[1], 70.4)][::-1], 'gold')
    c = (cx, cy)
    if st < 2:
        B.eck([(6.9, 61.6), (6.35, 62.6), (5.85, 64.1), (5.6, 65.8)], 'kupfer', c)
        B.eck([(5.6, 65.7), (6.15, 66.0), (6.2, 66.4), (5.55, 66.7)], 'kupferdunkel', c)
        B.eck([(5.55, 66.6), (5.5, 67.8), (5.05, 69.1), (4.1, 70.3), (3.15, 70.9)], 'kupfer', c)
        B.eck([(3.15, 70.8), (3.5, 71.0), (3.5, 71.5), (2.9, 71.7)], 'kupferdunkel', c)
        B.eck([(1.5, 71.6), (1.4, 76.)], 'dunkel', c)
        N.flaeche([(x, y, 71.65) for x, y in B.ringn(2.95, c)], 'kupfer')
        B.eck([(2.5, 75.6), (3.2, 76.1), (3.25, 76.5), (2.75, 76.7)], 'kupferdunkel', c)
        B.eck([(2.75, 76.6), (2.85, 77.7), (2.5, 79.1), (1.8, 80.2), (1.4, 81.)], 'kupfer', c)
        B.eck([(1.4, 80.9), (1.7, 81.1), (1.7, 81.4), (1.2, 81.6)], 'kupferdunkel', c)
        B.eck([(.6, 81.5), (.6, 85.)], 'dunkel', c)
        B.eck([(1.2, 84.8), (1.75, 85.1), (1.75, 85.4), (1.35, 85.6)], 'kupferdunkel', c)
        B.eck([(1.35, 85.5), (1.15, 87.1), (.6, 89.4), (.3, 91.8), (.22, 93.8)], 'kupfer', c)
        for r, za, zb, b in ((2.55, 71.6, 75.8, .24), (1.2, 81.5, 85., .15)):  # offene Laternen: acht Pfosten mit Bögen
            for o in range(8):
                p, q = B.ringn(r, c)[o], B.ringn(r, c)[(o + 1) % 8]
                w = math.atan2(p[1] - cy, p[0] - cx)
                N.dreh([(b * 1.3, za), (b, za + .5), (b, zb - .6), (b * 1.4, zb)], 'kupfer', n=4, mitte=p, zu=False)
                if st == 0:
                    Q, l = B.lage(p, q), math.dist(p, q)
                    bo = [(0, zb - 1.), (l * .2, zb - .55), (l * .5, zb - .35), (l * .8, zb - .55), (l, zb - 1.), (l, zb + .1), (0, zb + .1)]
                    B.q([Q(x, z) for x, z in bo], 'kupfer')
                    B.q([Q(x, z) for x, z in bo[::-1]], 'kupfer')
        N.dreh([(0, 93.6), (.5, 94.1), (.5, 94.7), (0, 95.2)], 'gold', n=8, mitte=c, zu=False)
        N.quader(cx - .06, cy - .06, 95., cx + .06, cy + .06, 98.8, 'gold', ohne='u')
        loewe = [(-1., 96.3), (-.2, 96.), (.5, 96.1), (.9, 96.9), (.7, 97.9), (.2, 97.6), (-.1, 96.9), (-.8, 97.3)]  # Wetterfahne mit dem Löwen als Umriss
        N.flaeche([(cx, cy + y, z) for y, z in loewe], 'gold')
        N.flaeche([(cx, cy + y, z) for y, z in loewe[::-1]], 'gold')
    else:
        B.eck([(7., 61.6), (5.7, 65.), (6., 66.3), (5.2, 69.), (3.1, 71.)], 'kupfer', c, 6)
        B.eck([(2.6, 71.), (2.6, 75.8)], 'laternefern', c, 6)
        B.eck([(3.2, 75.8), (2.6, 78.2), (1.3, 82.), (1.5, 85.4), (0., 97.)], 'kupfer', c, 5)


# ---------- Querhaus ----------
def pforte(B):
    """Goldene Pforte: drei Spitzbögen zwischen schlanken Pfeilern, darüber das Mosaik, Brüstung; dahinter das große Fenster mit Maßwerkgiebel, rechts die durchbrochene Wendeltreppe"""
    N, st = B.N, B.st
    y0, y1, x = -8., 8.6, 30.6
    a, b = (x, y0), (x, y1)
    l, m = y1 - y0, (y1 - y0) / 2
    us = [m - 3.75, m, m + 3.75]
    bh = [(us[0], 2.9, 4.4), (us[1], 2.9, 4.8), (us[2], 2.9, 4.4)]
    P = fensterwand(B, a, b, TIEF, TS + .2, [dict(u=u, gross=1, z=0., b=q, h=h, bi=q - .5, tief=2.8, sohle=.02, mat='holz', bahnen=2, lai='quader') for u, q, h in bh])
    # Mosaik: Tafel mit den drei Spitzbögen als Unterkante
    v = .06
    for u in us:
        bo = [(u + x_, 4.75 + y_ + .55) for x_, y_ in bogenlinie(1.75, n=3 if st == 0 else 2)]
        li = [(u - 1.72, 5.3)] + bo[1:] + [(2 * u - x_, z) for x_, z in bo[-2:0:-1]] + [(u + 1.72, 5.3), (u + 1.72, 13.1), (u - 1.72, 13.1)]
        B.q([P(x_, z, v) for x_, z in li], 'mosaik', [((x_ - m) / 11.4 + .5, .5 + (z - 5.3) / 16.2) for x_, z in li])
        if u != us[1] and st < 2:
            f = [(-.42, 10.2), (.42, 10.2), (.42, 11.5), (0, 12.2), (-.42, 11.5)]
            B.q([P(u + q, z, v + .04) for q, z in f], 'dunkel')
    for u in (us[0] - 1.87, us[0] + 1.87, us[2] - 1.87, us[2] + 1.87):  # Dienste zwischen den Feldern
        c = P(u, 0, 0)
        if st < 2:
            B.pfeiler(c[0], c[1], (1, 0), 0., 13.2, .36, -.05, .45, einheit=.5, hinten=False)
            if st == 0:
                B.fiale(c[0] + .15, c[1], 13., .5, 2., schaft=.4, blume=False)
    for u in (1.1, l - 1.1):
        c = P(u, 0, 0)
        strebefuss(B, c[0], c[1], (1, 0), 2.1, -.2, 1.5, 13.4)
    if st < 2:
        ringzug(B, a, b, TS + .2, .6, .7)
        B.bruestung([a, b], TS + .4, 1.4, .4)
    for q in (((25.6, y0), a), (b, (20., y1))):
        N.wand(*q, TIEF, TS + .2, 'quader', [])
        if st < 2:
            ringzug(B, *q, TS + .2, .6, .7)
            B.bruestung(list(q), TS + .4, 1.4, .4)
    N.flaeche([(20, y0, TS + .3), (x, y0, TS + .3), (x, y1, TS + .3), (20, y1, TS + .3)], 'gruen')
    # Stirnwand des Querhauses mit dem großen Fenster
    xq = 26.2
    a, b = wandlage((xq, 0.), (1, 0), 8.2)
    P = fensterwand(B, a, b, TS, TR - 1.6, [dict(u=8.2, gross=1, z=17.6, b=10.6, h=6.6, bi=9.2, tief=1.2, sohle=.3, bahnen=8, feld=(8.2 - 6.6, 8.2 + 6.6, 34.4))])
    if st < 2:
        ringzug(B, a, b, TR - 1.6, .6, .7)
        B.bruestung([a, b], TR - 1.4, 3.0, .5)
        for u in (8.2 - 3.4, 8.2 + 3.4):  # durchbrochene Ziergiebel in der Brüstung
            B.wimperg(P, u, 1.6, TR - 2., 3.3, TR - 1.4, TR + 4.4, v=.55, frei=TR - 1.3, blume=1.2)
        for u in (8.2 - 6.9, 8.2, 8.2 + 6.9):
            c = P(u, 0, .7)
            B.fiale(c[0], c[1], TR - 5., 1.0, 12.5 if u == 8.2 else 14., schaft=.45)
        c = P(8.2, 0, 0)
    for iy in (-1, 1):  # Eckpfeiler; im Osten die offene Wendeltreppe
        y = iy * 7.9
        if iy > 0:
            B.pfeiler(xq, y + .6, (1, 0), TS, 32.5, 3.2, -1.2, 2.6, einheit=1.6, hinten=False)
            c = (xq + 1.4, y + .6)
            if st < 2:
                for z in (32.5, 35.6, 38.7) if st == 0 else (32.5, 37.):
                    h = 3.1 if st == 0 else 4.5
                    for w in range(6):
                        p = [(c[0] + 1.45 * math.cos(TAU * q / 6), c[1] + 1.45 * math.sin(TAU * q / 6)) for q in (w, w + 1)]
                        N.flaeche([(*p[0], z), (*p[1], z), (*p[1], z + h), (*p[0], z + h)], 'helm', uv=[(0, .30), (1, .30), (1, 1), (0, 1)])
                N.dreh([(.5, 32.5), (.5, 41.8)], 'stein', n=5, mitte=c, zu=False)
                for w in range(6):
                    B.fiale(c[0] + 1.45 * math.cos(TAU * w / 6), c[1] + 1.45 * math.sin(TAU * w / 6), 41.4, .6, 2.6, schaft=.4, blume=False)
        else:
            pfeilerbuendel(B, xq - 1., y, (1, 0), 0., 2.6, TS, 34., 43.5, b=1.6, reich=1)


def querhaus(B):
    st, N = B.st, B.N
    for y, o in ((-8., -1), (8., 1)):  # Hochwände des Querhauses, Süden hinter Turm und Pforte
        for x0, x1 in ((BM, 16.5), (16.5, 26.2)):
            a, b = wandlage(((x0 + x1) / 2, y), (0, o), (x1 - x0) / 2)
            hochwand(B, a, b, [obergaden((x1 - x0) / 2, 5.6)] if o > 0 else [])
    for y, o in ((-8., -1), (8., 1)):
        for x0, x1 in ((BM, 15.6), (15.6, 24.)):
            a, b = wandlage((-(x0 + x1) / 2, y), (0, o), (x1 - x0) / 2)
            hochwand(B, a, b, [obergaden((x1 - x0) / 2, 5.4)])
    # Norden: Stirnwand mit großem Fenster, zwei Pfeiler, Giebel
    a, b = wandlage((-24.2, 0.), (-1, 0), 8.)
    P = fensterwand(B, a, b, TIEF, TS + 1., [])
    vorbau(B, (-24.6, 0.), (-1, 0), 3., 7.4, 1.3, 2.4, 5., 1.6, 13.6, 2.9)
    P = fensterwand(B, a, b, TS + 1., TR, [dict(u=8., gross=1, z=18.4, b=9., h=7.6, bi=7.6, tief=1.2, sohle=.3, bahnen=8, feld=(1.9, 14.1, 35.8))])
    if st < 2:
        ringzug(B, a, b, TR, .6, .7)
        B.bruestung([a, b], TR + .2, 1.6, .5)
    for iy in (-1, 1):
        strebefuss(B, -24., iy * 7.2, (-1, 0), 2.2, -.2, 3.2, 17.8)
        pfeilerbuendel(B, -24., iy * 7.2, (-1, 0), -.3, 2.4, 17.6, 35.5, 46., b=1.9, reich=2)


# ---------- Chor ----------
def chor(B):
    N, st = B.N, B.st
    for s in (1, -1):
        d = (s, 0.)
        for y0, y1 in zip(JC, JC[1:]):
            l, ym = y1 - y0, (y0 + y1) / 2
            xa = 25.4 if s > 0 and y0 < 14 else BA  # Wenzelskapelle neben der Pforte
            a, b = wandlage((s * xa, ym), d, l / 2)
            unterwand(B, a, b, [dict(u=l / 2, z=3.6, b=3.6, h=6.6, bi=2.6, tief=.8, bahnen=2)])
            f = lambda *p: N.schraeg([(s * x, y, z) for x, y, z in (p if s > 0 else p[::-1])], 'gruen')
            f((xa - .1, y0, TS + .1), (xa - .1, y1, TS + .1), (BM, y1, 17.9), (BM, y0, 17.9))
            zeltdach(B, s * 16.4, ym, 2.2, TS + .5, 20.6)
            a, b = wandlage((s * BM, ym), d, l / 2)
            hochwand(B, a, b, [obergaden(l / 2, 5.0)])
        for y in JC[1:-1]:
            strebe(B, 0, y, d, True)
    N.wand((25.4, JC[1]), (BA, JC[1]), TIEF, TS + .2, 'quader', [])
    ra, rf, ri = 17.2, 19.4, BM / math.cos(math.radians(18))
    vier = math.radians(7.6)
    for k in range(5):
        w0, w1 = WI[k], WI[k + 1]
        m = (w0 + w1) / 2
        a, b = rad(w1, ri), rad(w0, ri)
        hochwand(B, a, b, [obergaden(math.dist(a, b) / 2, 3.5) | {'bahnen': 2, 'tief': .7}])
        ecken = [rad(w1, ra), rad(m + vier, rf + .4), rad(m - vier, rf + .4), rad(w0, ra)]
        for p, q in zip(ecken, ecken[1:]):
            l = math.dist(p, q)
            unterwand(B, p, q, [dict(u=l / 2, z=3.6, b=min(3.2, l * .7), h=6.6, bi=min(2.4, l * .54), tief=.8, bahnen=2)])
        sp = rad(m, 14.6)
        for p, q in zip(ecken, ecken[1:]):
            N.schraeg([(*p, TS + .1), (*q, TS + .1), (*sp, 20.4)], 'gruen')
        inn = [rad(w1, ri), rad(w0, ri)]
        N.schraeg([(*ecken[3], TS + .1), (*inn[1], 18.), (*sp, 20.4)], 'gruen')
        N.schraeg([(*inn[0], 18.), (*ecken[0], TS + .1), (*sp, 20.4)], 'gruen')
        N.schraeg([(*inn[1], 18.), (*inn[0], 18.), (*sp, 20.4)], 'gruen')
        for q in (vier, -vier):
            e = (math.sin(m + q), math.cos(m + q))
            strebefuss(B, 0, YC, e, 1.3, rf - .8, rf + 1.9, 12.6)
            if st < 2:
                B.fiale(*rad(m + q, rf + .9), 12.8, 1.05, 8.4, ax=e, schaft=.4)
    for k, w in enumerate(WI):
        strebe(B, 0, YC, (math.sin(w), math.cos(w)), True, r0=.4)


def daecher(B):
    N, st = B.N, B.st
    t, z0 = BM - .35, TR + .15
    ys, ye = WY + 4., YC - 1.2
    for s in (1, -1):
        f = lambda *p: N.schraeg([(s * x, y, z) for x, y, z in (p if s > 0 else p[::-1])], 'raute')
        xe, xf = (25.4, 19.6) if s > 0 else (23.6, 18.6)
        f((t, ys, z0), (t, -7.6, z0), (0, 0, FI), (0, ys, FI))
        f((t, 7.6, z0), (BM / math.cos(math.radians(18)) - .36, YC, z0), (0, ye, FI), (0, 0, FI))
        f((t, -7.6, z0), (xe, -7.6, z0), (xf, 0, FI), (0, 0, FI))
        f((xe, 7.6, z0), (t, 7.6, z0), (0, 0, FI), (xf, 0, FI))
        f((xe, -7.6, z0), (xe, 7.6, z0), (xf, 0, FI))
    r = BM / math.cos(math.radians(18)) - .36
    for w0, w1 in zip(WI, WI[1:]):
        N.schraeg([(*rad(w1, r), z0), (*rad(w0, r), z0), (0, ye, FI)], 'raute', kantig=True)
    dachkamm(B, (0, ys, FI), (0, ye, FI))
    dachkamm(B, (-18.6, 0, FI), (19.6, 0, FI))
    # Dachreiter aus Kupfer über der Vierung
    c = (0., 0.)
    if st == 2:
        B.eck([(2.6, 46.), (2.2, 57.), (1.9, 61.), (0., 80.)], 'kupfer', c, 5)
        return
    B.eck([(2.7, 45.5), (2.3, 52.4), (2.7, 52.8), (2.7, 53.2)], 'kupfer', c)
    B.eck([(1.2, 53.), (1.2, 60.4)], 'dunkel', c)
    N.flaeche([(x, y, 53.15) for x, y in B.ringn(2.6, c)], 'kupfer')
    o8 = B.ringn(2.05, c)
    for k in range(8):
        a, b = o8[k], o8[(k + 1) % 8]
        P, l = B.lage(a, b), math.dist(a, b)
        N.dreh([(.26, 53.), (.24, 62.), (.34, 62.2), (0, 65.6)], 'kupfer', n=4, mitte=a, zu=False)
        bo = [(l / 2 + x, 58. + y) for x, y in bogenlinie(l / 2, n=2)]
        q = bo + [(2 * (l / 2) - x, z) for x, z in bo[-2::-1]] + [(l, 60.8), (0, 60.8)]
        B.q([P(x, z) for x, z in q], 'kupfer')
        B.q([P(x, z) for x, z in q[::-1]], 'kupfer')
        B.q([P(0, 60.4, .2), P(l, 60.4, .2), P(l / 2, 63.8, .1)], 'kupfer')
        B.q([P(l, 60.4, .2), P(0, 60.4, .2), P(l / 2, 63.8, .1)], 'kupfer')
    prof = [(2.0, 60.8)]
    for z in range(63, 78, 3) if st == 0 else ():
        r = 2.0 * (80.2 - z) / 19.6
        prof += [(r, z - .2), (r + .16, z), (r * .985, z + .1)]
    B.eck(prof + [(.1, 79.8)], 'kupfer', c)
    N.dreh([(0, 79.6), (.36, 80.), (0, 80.4)], 'gold', n=6, mitte=c, zu=False)
    N.quader(-.04, -.04, 80.2, .04, .04, 82., 'gold', ohne='u')


def fern(B):
    """Umriss aus der Ferne: Wände mit flachen Fenstern, Pfeiler als Stäbe mit Spitze, Türme als abgestufte Kästen"""
    N = B.N

    def q(pts, mat, uv=None):  # Fenster und Zierflächen kommen auch ins Urbild, damit der Backstrahl sie trifft
        for n in (B.urbild(),) if mat == 'fenster' else (N, B.urbild()) if mat in ('goldgitter', 'schall', 'uhr', 'mosaik') else (N,):
            n.flaeche(pts, mat, uv=uv)

    def wand(a, b, z0, z1, mat='quader', oben=None):
        c, e = oben or (a, b)
        q([(*a, z0), (*b, z0), (*e, z1), (*c, z1)], mat, [(0, .02), (3, .02), (3, .24), (0, .24)] if mat == 'blende' else None)
        return B.lage(a, b)

    def fen(P, u, z, w, h, v=.12, mat='fenster'):  # w halbe Breite, h bis zum Bogenansatz
        q([P(u - w, z, v), P(u + w, z, v), P(u + w, z + h, v), P(u, z + h + w * 1.6, v), P(u - w, z + h, v)], mat, [(0, .01), (1, .01), (1, .49), (.5, .49), (0, .49)])

    def stab(x, y, r, z0, z1, z2, d=(1., 0.), t=None):
        """Pfeiler mit Spitze; r halbe Breite, t halbe Tiefe entlang d"""
        t = t or r
        e = [(x + d[0] * i * t - d[1] * j * r, y + d[1] * i * t + d[0] * j * r) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for a, b in zip(e, e[1:] + e[:1]):
            if z1 > z0 and (a, b) != (e[3], e[0]):
                q([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], 'blende', [(0, .02), (.5, .02), (.5, .24), (0, .24)])
            q([(*a, z1), (*b, z1), (x, y, z2)], 'stein')

    def bogen(p, d, l, za, zi):
        f = [(p[0] + d[0] * l, p[1] + d[1] * l, za), (*p, zi), (*p, zi + 1.8), (p[0] + d[0] * l, p[1] + d[1] * l, za + 2.6)]
        q(f, 'stein')
        q(f[::-1], 'stein')

    def kasten(cx, cy, k0, k1, z0, z1, mat='blende', seiten=((1, 0), (0, 1), (-1, 0), (0, -1))):
        for d in seiten:
            wand(*wandlage((cx + d[0] * k0, cy + d[1] * k0), d, k0), z0, z1, mat, wandlage((cx + d[0] * k1, cy + d[1] * k1), d, k1))
    # Langseiten: Kapellen, Dach, Hochwand, Pfeiler
    for s in (1, -1):
        d = (s, 0.)
        for ls, y0, y1, chor_ in ((JS if s > 0 else JN, -50., TY if s > 0 else -8., False), (JC, 8., 43.5, True)):
            a, b = wandlage((s * BA, (y0 + y1) / 2), d, (y1 - y0) / 2)
            P = wand(a, b, TIEF, TS + 1.)
            c, e = wandlage((s * BM, (y0 + y1) / 2), d, (y1 - y0) / 2)
            q([(*a, TS + 1.), (*b, TS + 1.), (*e, 18.), (*c, 18.)], 'gruen')
            H = wand(c, e, 17., TR + 1.)
            for y2, y3 in zip(ls, ls[1:]):
                u = (y2 + y3) / 2 - y0 if s > 0 else y1 - (y2 + y3) / 2
                fen(P, u, 2.8, 2.1, 7.)
                fen(H, u, 18.6, 2.3, 9.6)
                if not chor_ and y3 < -20:
                    e4 = [(s * 16.9 + i * 2.7, (y2 + y3) / 2 + j * 2.7) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    for g, h in zip(e4, e4[1:] + e4[:1]):
                        q([(*g, TS + 1.), (*h, TS + 1.), (s * 16.9, (y2 + y3) / 2, 21.6)], 'gruen')
            for y in ls[1:-1]:
                stab(s * (18.1 if chor_ else 16.), y, .8, TIEF if chor_ else TS, 31., 41., d, 2.4)
                if chor_:
                    stab(s * 12.4, y, .9, 31., 31., 43., d)
                bogen((s * BM, y), d, 9.5, 24., 31.)
    a, b = wandlage((0, JS[0] - 2.), (0, -1), BA - .2)
    wand(a, b, TIEF, TS + .5)
    # Chorschluss
    ri = BM / math.cos(math.radians(18))
    for w0, w1 in zip(WI, WI[1:]):
        a, b, c, e = rad(w1, 19.6), rad(w0, 19.6), rad(w1, ri), rad(w0, ri)
        P, H = wand(a, b, TIEF, TS + 1.), wand(c, e, 17., TR + 1.)
        q([(*a, TS + 1.), (*b, TS + 1.), (*e, 18.5), (*c, 18.5)], 'gruen')
        l = math.dist(a, b)
        fen(P, l * .28, 3.6, 1.4, 7.)
        fen(P, l * .72, 3.6, 1.4, 7.)
        fen(H, math.dist(c, e) / 2, 18.6, 1.5, 10.)
    for w in WI:
        d = (math.sin(w), math.cos(w))
        stab(*rad(w, 18.), .8, TIEF, 31., 41., d, 2.2)
        stab(*rad(w, 12.), .9, 31., 31., 43., d)
        bogen(rad(w, ri), d, 10., 24., 31.)
    # Westfront
    for s in (1, -1):
        cx = s * WX
        for z0, z1, k0, k1 in ((TIEF, 33.1, 6., 5.7), (33.1, 55., 5.1, 4.6)):
            kasten(cx, WY, k0, k1, z0, z1)
        for d in ((0, -1), (s, 0), (0, 1), (-s, 0)):
            P = B.lage(*wandlage((cx + d[0] * 5.1, WY + d[1] * 5.1), d, 5.1))
            fen(P, 5.1, 39.4, 1.7, 10.4, .1)
            if d in ((0, -1), (s, 0)):
                P = B.lage(*wandlage((cx + d[0] * 6., WY + d[1] * 6.), d, 6.))
                fen(P, 6., 18.6, 1.7, 8.6)
        for ix, iy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            stab(cx + ix * 4.2, WY + iy * 4.2, .9, 50., 57., 65.)
        N.dreh([(3.2, 54.), (3.0, 61.9), (.25, 81.5), (0, 83.)], 'helmfern', n=6, mitte=(cx, WY), zu=False)
    a, b = wandlage((0, WY - 5.), (0, -1), 6.)
    P = wand(a, b, TIEF, 37.6)
    q([(*a, 37.6), (*b, 37.6), (0, a[1], 52.)], 'blende', [(.02, .66), (.48, .66), (.25, .98)])
    rose(B, P, 6., 23.6, 5.1, -.15)
    # Großer Südturm
    for z0, z1, k0, k1 in ((TIEF, TS + .2, 9.2, 9.2), (TS + .2, 33.4, 8.9, 8.8), (33.4, 55.2, 8.4, 7.7)):
        kasten(TX, TY, k0, k1, z0, z1, 'quader' if z0 < 0 else 'blende')
    for d in ((1, 0), (0, 1), (0, -1)):
        P = B.lage(*wandlage((TX + d[0] * 8.9, TY + d[1] * 8.9), d, 8.9))
        fen(P, 8.9, 39., 2.1, 8.4, -.2, 'schall')
        zifferblatt(B, P, 8.9, 46.6, 1.95, 0.)
        if d[0]:
            fen(P, 8.9, 3.2, 1.6, 5., .4)
            fen(P, 8.9, 20., 1.9, 6.8, .1, 'goldgitter')
        elif d[1] < 0:
            fen(P, 8.9, 20., 1.9, 6.8, .1)
    for ix, iy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        stab(TX + ix * 6.9, TY + iy * 6.9, 1.1, 50., 54., 59.)
    helm(B)
    # Querhaus und Goldene Pforte
    a, b = (30.8, -8.2), (30.8, 8.6)
    P = wand(a, b, TIEF, TS + 1.)
    wand((25., -8.2), a, TIEF, TS + 1.)
    wand(b, (20., 8.6), TIEF, TS + 1.)
    q([(20., -8.2, TS + 1.), (*a, TS + 1.), (*b, TS + 1.), (20., 8.6, TS + 1.)], 'gruen')
    m = 8.4
    q([P(m - 5.6, 5.3, .1), P(m + 5.6, 5.3, .1), P(m + 5.6, 13.1, .1), P(m - 5.6, 13.1, .1)], 'mosaik', [(.01, .5), (.99, .5), (.99, .98), (.01, .98)])
    for u in (m - 3.75, m, m + 3.75):
        q([P(u - 1.3, 0, .2), P(u + 1.3, 0, .2), P(u + 1.3, 4.8, .2), P(u, 7., .2), P(u - 1.3, 4.8, .2)], 'dunkel')
    for s, x in ((1, 26.2), (-1, 24.2)):
        P = wand(*wandlage((s * x, 0.), (s, 0), 8.2), TS if s > 0 else TIEF, TR + 1.5)
        fen(P, 8.2, 18., 4.6, 7.)
        for o in (1, -1):
            wand(*wandlage((s * (BM + x) / 2, o * 8.), (0, o), (x - BM) / 2), TIEF if s < 0 else TS, TR + 1.)
            stab(s * (x + .6), o * 7.9, 1.3, TIEF if s < 0 else TS, 35., 45., (s, 0.))


def dom(M, name, st):
    B = Gotik(M, name, st, hoch=1.2)
    if st == 2:
        fern(B)
        daecher(B)
        return B.N
    langhaus(B)
    westmitte(B)
    for s in (1, -1):
        westturm(B, s)
    suedturm(B)
    pforte(B)
    querhaus(B)
    chor(B)
    daecher(B)
    return B.N


def veitsdom(lib, aus):
    lat, lon, nord = VEIT
    M = Mal('st-vitus-cathedral', lib, aus, name='Veitsdom', gross=2.8, atlas=(2048, 1024, 512), glatt=28.)
    stein = dict(hell=.24, farbe=(1.20, 1., .66), schmutz=.8, var=.34, streifen=.74, patina=.25, kante=0, dreck=(.040, .033, .026))
    stoffe_gotik(M, stein)
    M.foto('helmfern', 'Rock019', 3., einfarbig=True, **{**stein, 'hell': .10})
    M.foto('kamm', 'Rock019', 3., einfarbig=True, gitter=(4, 1., .12, .06), hell=.12, farbe=(1.05, 1., .9), dichte=.4, kante=0)
    M.foto('putz', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .42, 'schmutz': .35, 'streifen': .3, 'farbe': (1.2, 1., .68)})
    kupfer = dict(schmutz=.45, var=.18, streifen=.55, patina=0, kante=0, dreck=(.10, .13, .10))
    M.foto('kupfer', 'eu_schar', 2.6, einfarbig=True, hell=.27, farbe=(.66, 1.10, .90), **kupfer)
    M.foto('gruen', 'eu_schar', 2.6, einfarbig=True, hell=.25, farbe=(.74, 1.08, .92), **kupfer)
    M.farbton('kupferdunkel', (.055, .085, .068), rau=.7, schmutz=.5, var=.2, streifen=.4, kante=0, dichte=1.)
    M.farbton('laternefern', (.09, .15, .12), rau=.8, schmutz=.4, var=.2, streifen=.4, kante=0, dichte=1.)
    M.farbton('holz', (.055, .045, .030), rau=.6, schmutz=.4, var=.15, streifen=.2, kante=0, dichte=2.)
    M.farbton('dunkel', (.030, .026, .022), rau=.95, schmutz=.3, var=.15, streifen=.2, kante=0, dichte=1.)
    M.farbton('gold', (.72, .50, .13), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=1.5)
    M.foto('raute', 'eu_raute', 4.4, hell=.30, farbe=(.98, 1.02, .98), schmutz=.35, var=.10, streifen=.35, patina=.1, kante=0)
    for n in ('rose', 'uhr', 'mosaik'):
        M.foto(n, 'eu_prag', 4.5, schmutz=.2, var=.08, streifen=.15, kante=0)
    M.foto('goldgitter', 'eu_gitter', 3.7, schmutz=.15, var=.08, streifen=.1, kante=0)
    M.foto('schall', 'eu_fenster', 4.5, hell=.055, farbe=(1.15, 1., .8), schmutz=.25, var=.12, streifen=.2, kante=0, rau=.75)
    nah = None
    for st in (0, 1, 2):
        n = kappe(dom(M, 'veit%d' % st, st), (10 ** 6, 7950, 990)[st], fern=st == 2)
        nah = nah or n
        ur = getattr(M, 'urnetze', {}).get(st)
        M.stufe(st, n, quelle=[M.objekt(nah, 'nah%d' % st), M.objekt(ur, 'scheiben%d' % st)] if ur and hasattr(M, 'objekt') else None, kaefig=(.12, .5, 1.6)[st])
    w = weltpunkt(lat, lon, nord)
    U = [(-19, -62), (17, -62), (19, -57), (18, -50), (23.5, -48), (23, -27), (29, -27.5), (32.5, -20), (28.5, -17), (32.6, -9), (32.6, 10), (28, 17), (24.5, 23), (22.5, 32), (21.5, 48), (17, 58), (9, 64), (-6, 65.5), (-17, 60), (-24.5, 50), (-25.5, 32), (-27.5, 22), (-28.8, 5), (-28.8, -8), (-26.5, -26), (-23.5, -32), (-23.5, -50), (-20, -52)]
    M.fertig(lat, lon, nord, wikidata='Q5949', name_lokal='Veitsdom', sicht=9000, grund=[w(x, y) for x, y in U])


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['veitsdom']):
        globals()[w](a[0], a[1])
