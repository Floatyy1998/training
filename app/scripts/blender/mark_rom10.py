# Wahrzeichen Rom, zehnter Teil: trevi (Trevibrunnen: Schauwand des Palazzo Poli mit Triumphbogen, Oceanus in der Muschel, Felsen, Rossebändiger, Becken).
# Achsen: Blick vom Platz; x nach rechts, y zur Wand hin, z hoch; 0 = Platz. Maße: Umriss der Karte (47 m breit) und zwei Fotos von vorn. Wände a -> b so, dass außen rechts liegt.
# Aufruf: blender -b --factory-startup -P mark_rom10.py -- <Texturensammlung> <Ausgabeordner> [trevi]
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bau import Reliefs, welt  # noqa: E402
from mark_rom2 import deckel, rechteck  # noqa: E402
from mark_rom4 import korinth, zeig  # noqa: E402
from mark_rom8 import ionisch  # noqa: E402
from mark_teile_sued import MalS, Teile, feld, figur_scan, friesband, meergott  # noqa: E402
from mark_venedig import SCAN, bronzepferd, pferd_klein  # noqa: E402

TIEF = -2.
PUNKT = 41.900953, 12.483317
YB, YW, YH = 10.6, 11.9, 15.5  # Mittelbau, Flügel, Rückseite
XM, XF = 10.95, 23.3  # halbe Breite Mittelbau, ganze Wand
ZF, ZK, ZG, ZS, ZO, ZB = 3.6, 15.6, 18.3, 20.5, 22.7, 23.7  # Säulenfuß, Säulenkopf, Gebälk, Attika der Flügel, der Mitte, Brüstung
SX = (-10.2, -4.73, 4.73, 10.2)  # Säulen
FX, PX = (12.4, 16.45, 20.4), (14.4, 18.4, 22.4)  # Fensterachsen, Pfeiler der Flügel
RN, ZN = 2.6, 11.  # Mittelnische: Halbmesser, Kämpfer
RAND = [(-23.0, 11.9), (-22.5, 9.), (-21.9, 7.6), (-21.2, 5.6), (-20.4, -7.1), (-20.3, -8.), (-19.7, -9.5), (-18.9, -10.6), (-17.8, -11.6), (-16.6, -12.5), (-15.2, -13.3), (-13.6, -14.1), (-12.1, -14.5), (-10.5, -14.8), (-7., -15.), (.4, -15.2), (7.6, -15.3), (11.7, -15.1), (13.4, -14.8), (15., -14.2), (16.1, -13.7), (17., -13.), (17.6, -12.2), (22., 3.7), (22.7, 6.4), (23., 11.9)]


def flaeche_unter(N, ring, y, z, mat):
    """Waagrechte Fläche zwischen einem Linienzug und der Geraden y"""
    for a, b in zip(ring, ring[1:]):
        if abs(b[0] - a[0]) > .01:
            zeig(N, [(*a, z), (*b, z), (b[0], y, z), (a[0], y, z)], (0, 0, 1), mat)


def fenster_putz(B, a, b, u, z0, z1, br, art):
    """Fenster der Flügel: Rahmen, kleine Brüstung mit Docken, Giebel gerade oder rund"""
    if B.st:
        if B.st == 1:
            B.kasten(a, b, u - br / 2 - .5, u + br / 2 + .5, z1 + .55, z1 + 1., 0, .3, 'trav')
        return
    P, N = B.lage(a, b), B.N
    for s in (-1, 1):
        x0, x1 = sorted((u + s * br / 2, u + s * (br / 2 + .28)))
        B.kasten(a, b, x0, x1, z0, z1 + .25, 0, .16, 'trav', ohne='u')
        x0, x1 = sorted((u + s * (br / 2 + .28), u + s * (br / 2 + .5)))
        B.kasten(a, b, x0, x1, z0 - .1, z1 + .3, 0, .1, 'trav', ohne='u')
        B.kasten(a, b, x0 - .1, x1 + .1, z0 - 1.35, z0 - .95, 0, .4, 'trav')  # Konsole
    B.kasten(a, b, u - br / 2 - .28, u + br / 2 + .28, z1, z1 + .28, 0, .18, 'trav')
    w = br / 2 + .75
    B.kasten(a, b, u - w, u + w, z1 + .42, z1 + .62, 0, .42, 'trav')
    B.kasten(a, b, u - w, u + w, z0 - .95, z0 - .78, 0, .5, 'trav')
    B.kasten(a, b, u - w + .1, u + w - .1, z0 - .16, z0, 0, .42, 'trav')
    for i in range(7):  # Docken
        x, y, _ = P(u - w + .3 + (2 * w - .6) * i / 6, 0, .28)
        N.dreh([(.05, z0 - .78), (.085, z0 - .55), (.045, z0 - .16)], 'trav', n=4, mitte=(x, y), zu=False)
    B.kasten(a, b, u - w + .1, u + w - .1, z0 - .78, z0 - .16, 0, .06, 'schatten', ohne='uo')
    if art == 'rund':
        k = [(w * math.sin(math.radians(q)) / math.sin(math.radians(58)), (math.cos(math.radians(q)) - math.cos(math.radians(58))) * w / math.sin(math.radians(58))) for q in range(-58, 59, 29)]
    else:
        k = [(-w, 0), (0, .62), (w, 0)]
    z = z1 + .62
    N.flaeche([P(u + x, z + h, .1) for x, h in k][::-1], 'trav')
    for (x0, h0), (x1, h1) in zip(k, k[1:]):
        o = .18
        N.flaeche([P(u + x0, z + h0, .45), P(u + x1, z + h1, .45), P(u + x1, z + h1 + o, .45), P(u + x0, z + h0 + o, .45)], 'trav')
        zeig(N, [P(u + x0, z + h0 + o, .45), P(u + x1, z + h1 + o, .45), P(u + x1, z + h1 + o, 0), P(u + x0, z + h0 + o, 0)], (0, 0, 1), 'trav')
        zeig(N, [P(u + x0, z + h0, .45), P(u + x1, z + h1, .45), P(u + x1, z + h1, .1), P(u + x0, z + h0, .1)], (0, 0, -1), 'trav')


def fluegelwand(B, s):
    """Seitlicher Flügel: drei Fensterachsen, Pfeiler, Attika mit kleinen Fenstern"""
    N, st = B.N, B.st
    x0, x1 = sorted((s * XM, s * XF))
    a, b = (x0, YW), (x1, YW)
    u = lambda x: s * x - x0
    if st < 2:
        W = dict(bogen='recht', fuell='glas', sprosse='sprosse' if st == 0 else None, sprossenbreit=.05, tief=.3)
        W = {k: v for k, v in W.items() if v is not None}
        l = [dict(u=u(x), z=z, b=1.05, h=h, **W) for x in FX for z, h in ((6.3, 2.05), (12.6, 2.05))]
        N.wand(a, b, ZF, ZK + 2.2, 'trav', l)
        N.wand((x0, YW + .25), (x1, YW + .25), ZG - .3, ZS, 'trav', [dict(u=u(x), z=ZG + .55, b=1.05, h=1., **W) for x in FX])
    else:
        N.wand(a, b, ZF, ZK + 2.2, 'trav')
        N.wand((x0, YW + .25), (x1, YW + .25), ZG - .3, ZS, 'trav')
        P = B.lage(a, b)
        for x in FX:
            for z in (6.3, 12.6):
                N.flaeche([P(u(x) - .5, z, .03), P(u(x) + .5, z, .03), P(u(x) + .5, z + 2., .03), P(u(x) - .5, z + 2., .03)], 'glas')
    # Unterbau, Seite, Rücken
    N.quader(x0, YW - .5, TIEF, x1, YH, ZF - .25, 'trav', ohne='un')
    B.profil([(x0, YW), (x1, YW)] if s > 0 else [(x0, YW), (x1, YW)], [(.5, ZF - .25), (.42, ZF - .1), (.15, ZF), (0, ZF + .02)], 'trav', zu=False)
    e = s * XF
    zeig(N, [(e, YW, ZF - .3), (e, YH, ZF - .3), (e, YH, ZG), (e, YW, ZG)], (s, 0, 0), 'trav'), zeig(N, [(e, YW + .25, ZG - .3), (e, YH, ZG - .3), (e, YH, ZS), (e, YW + .25, ZS)], (s, 0, 0), 'trav')
    if st < 2:
        for x in FX:
            B.kasten((x0, YW - .5), (x1, YW - .5), u(x) - .55, u(x) + .55, .9, 2.7, 0, .02, 'schatten')
            fenster_putz(B, a, b, u(x), 6.3, 8.35, 1.05, 'spitz'), fenster_putz(B, a, b, u(x), 12.6, 14.65, 1.05, 'rund')
        B.kasten(a, b, 0, x1 - x0, 10.2, 10.42, 0, .22, 'trav'), B.kasten(a, b, 0, x1 - x0, 10.42, 10.8, 0, .1, 'trav')
        for x in PX:
            B.kasten(a, b, u(x) - .78, u(x) + .78, ZF, ZK, 0, .32, 'trav', ohne='uo')
            if st == 0:
                B.kasten(a, b, u(x) - .95, u(x) + .95, ZF, ZF + .5, 0, .5, 'trav', ohne='u')
                korinth(B, s * x, YW + .15, ZK - 1.75, .62, 1.6, 'trav')
                B.kasten(a, b, u(x) - 1.05, u(x) + 1.05, ZK - .18, ZK, 0, .85, 'trav')
            else:
                N.dreh([(.8, ZK - 1.7), (1.25, ZK)], 'trav', n=4, mitte=(s * x, YW), zu=False)
    ring = [(x0, YW), (x1, YW), (x1, YH)] if s > 0 else [(x0, YH), (x0, YW), (x1, YW)]
    p = [(.32, ZK), (.32, ZK + .3), (.37, ZK + .32), (.37, ZK + .75), (.5, ZK + .9), (.34, ZK + .95), (.34, ZK + 1.55), (.5, ZK + 1.7), (.55, ZK + 1.9), (1.05, ZK + 1.98), (1.15, ZK + 2.25), (-.3, ZK + 2.3)] if st == 0 else [(.32, ZK), (.34, ZK + 1.5), (1.1, ZK + 1.95), (1.1, ZK + 2.25), (-.3, ZK + 2.3)]
    B.profil(ring, p, 'trav', zu=False)
    if st == 0:
        n = round((x1 - x0) / .42)
        for k in range(n):
            B.kasten(a, b, (x1 - x0) * (k + .5) / n - .11, (x1 - x0) * (k + .5) / n + .11, ZK + 1.72, ZK + 1.96, .4, .8, 'trav', ohne='o')
    r2 = [(x0, YW + .25), (x1, YW + .25), (x1, YH)] if s > 0 else [(x0, YH), (x0, YW + .25), (x1, YW + .25)]
    B.profil(r2, [(0, ZS - .3), (.12, ZS - .25), (.4, ZS - .08), (.4, ZS), (-.3, ZS + .02)] if st < 2 else [(0, ZS - .3), (.4, ZS), (-.3, ZS)], 'trav', zu=False)
    N.flaeche([(x0, YW + .3, ZS + .01), (x1, YW + .3, ZS + .01), (x1, YH, ZS + .01), (x0, YH, ZS + .01)], 'dach')


def nische(B):
    """Mittelnische: Halbrund mit vier ionischen Säulen, Gebälk, Halbkuppel mit Rautenkassetten"""
    N, st = B.N, B.st
    y0 = YB + .02
    n = (18, 10, 6)[st]
    K = lambda r, w: (-r * math.cos(w), y0 + r * math.sin(w))
    ww = [math.pi * i / n for i in range(n + 1)]
    for a, b in zip(ww, ww[1:]):
        zeig(N, [(*K(RN, a), ZF), (*K(RN, b), ZF), (*K(RN, b), ZN), (*K(RN, a), ZN)], (math.cos(a), -math.sin(a) - .01, 0), 'nische')
        zeig(N, [(*K(RN, a), ZF), (*K(RN, b), ZF), (0, y0, ZF)], (0, 0, 1), 'trav')
    m = (7, 4, 2)[st]
    D = lambda w, t, r=RN: (*K(r * math.cos(t), w), ZN + r * math.sin(t))
    tt = [math.pi / 2 * i / m for i in range(m + 1)]
    for a, b in zip(ww, ww[1:]):
        for c, d in zip(tt, tt[1:]):
            q = [D(a, c), D(b, c), D(b, d), D(a, d)] if d < 1.57 else [D(a, c), D(b, c), D(a, d)]
            zeig(N, q, (math.cos((a + b) / 2), -math.sin((a + b) / 2) - .01, -math.tan((c + d) / 2)), 'gewoelbe')
    if st == 2:
        return
    if st == 0:  # Rippen der Rautenkassetten: gegenläufige Schraubenlinien
        for e in (-1, 1):
            for k in range(-6, 19):
                p = []
                for i in range(9):
                    t = math.radians(82) * i / 8
                    w = math.pi * k / 12 + e * math.radians(75) * i / 8
                    p.append((w, t))
                for (wa, ta), (wb, tb) in zip(p, p[1:]):
                    if min(wa, wb) < .02 or max(wa, wb) > math.pi - .02:
                        continue
                    f = .034 / max(.25, math.cos(ta)), .034 / max(.25, math.cos(tb))
                    zeig(N, [D(wa - f[0], ta, RN - .06), D(wa + f[0], ta, RN - .06), D(wb + f[1], tb, RN - .06), D(wb - f[1], tb, RN - .06)], (math.cos(wa), -math.sin(wa) - .01, -math.tan(ta)), 'trav')
    pfad = [K(RN, a) for a in ww]
    B.profil(pfad, [(0, 9.95), (.34, 9.96), (.34, 10.2), (.3, 10.22), (.3, 10.6), (.38, 10.65), (.6, 10.85), (.6, ZN - .02), (0, ZN)] if st == 0 else [(0, 9.95), (.34, 9.96), (.34, 10.6), (.6, 10.85), (.6, ZN), (0, ZN)], 'trav', zu=False)
    for w in (13., 48., 132., 167.):
        x, y = K(2.24, math.radians(w))
        N.dreh([(.44, ZF), (.44, ZF + .35), (.36, ZF + .5), (.29, ZF + .6), (.25, 9.45)] if st == 0 else [(.4, ZF), (.25, 9.45)], 'trav', n=(14, 6)[st], mitte=(x, y), zu=False)
        if st == 0:
            ionisch(B, x, y, 9.4, .25, .55, 'trav')


def mittelbau(B, rel):
    """Triumphbogen: vier Säulen, Mittelnische, Seitennischen, Reliefs, Attika mit Inschrift, Wappen"""
    N, st = B.N, B.st
    a, b = (-XM, YB), (XM, YB)
    P, L = B.lage(a, b), 2 * XM
    if st < 2:
        seit = [dict(u=XM + s * 7.35, z=4.75, b=2.7, h=5.1, bogen='recht', fuell='nische', tief=1.) for s in (-1, 1)]
        N.wand(a, b, ZF, ZK, 'trav', [dict(u=XM, z=ZF + .01, b=2 * RN, h=ZN - ZF - .01, bogen='rund', fuell=None, tief=.02, fein=(12, 7)[st])] + seit)
    else:
        N.wand(a, b, ZF, ZK, 'trav', [dict(u=XM, z=ZF + .01, b=2 * RN, h=ZN - ZF - .01, bogen='rund', fuell=None, tief=.02, fein=4)])
        for s in (-1, 1):
            B.kasten(a, b, XM + s * 7.35 - 1.3, XM + s * 7.35 + 1.3, 4.75, 9.8, 0, .03, 'nische')
    nische(B)
    N.quader(-XM, YB - .5, TIEF, XM, YH, ZF, 'trav', ohne='un')
    for s in (-1, 1):
        zeig(N, [(s * XM, YB, ZF), (s * XM, YW + .3, ZF), (s * XM, YW + .3, ZK), (s * XM, YB, ZK)], (s, 0, 0), 'trav')
    if st < 2:
        B.profil([(-XM, YW), a, b, (XM, YW)], [(.5, ZF - .3), (.42, ZF - .1), (.12, ZF + .05), (0, ZF + .07)], 'trav', zu=False)
        B.bogenring(P, XM, ZN, RN, RN + .85, 0, .2, 'trav', n=(26, 10)[st])
        if st == 0:
            B.bogenring(P, XM, ZN, RN + .85, RN + 1.02, 0, .32, 'trav', n=26), B.bogenring(P, XM, ZN, RN, RN + .14, 0, .28, 'trav', n=26)
            for k in range(31):  # Blütenkranz im Bogen
                w = math.pi * (k + .5) / 31
                x, y, z = P(XM + (RN + .5) * math.cos(w), ZN + (RN + .5) * math.sin(w), .2)
                m = N.marke()
                N.dreh([(.17, -.02), (.12, .1), (0, .13)], 'trav', n=5, zu=False)
                N.v[m:] = [(x + p, y - r, z + q) for p, q, r in N.v[m:]]
        for s in (-1, 1):
            u = XM + s * 7.35
            for u0, u1, z0, z1, v in ((u - 1.65, u - 1.35, 4.75, 9.85, .14), (u + 1.35, u + 1.65, 4.75, 9.85, .14), (u - 1.65, u + 1.65, 9.85, 10.15, .16), (u - 1.75, u + 1.75, 4.35, 4.75, .3), (u - 1.75, u + 1.75, 10.35, 10.55, .3), (u - 1.75, u + 1.75, 10.55, 10.9, .12)):
                B.kasten(a, b, u0, u1, z0, z1, 0, v, 'trav')
            for u0, u1, z0, z1 in ((u - 1.4, u + 1.4, 11.25, 11.5), (u - 1.4, u + 1.4, 14.55, 14.8), (u - 1.4, u - 1.15, 11.5, 14.55), (u + 1.15, u + 1.4, 11.5, 14.55)):
                B.kasten(a, b, u0, u1, z0, z1, 0, .2, 'trav')
            u0, u1 = sorted((XM + s * (RN + .1), XM + s * 3.75))
            B.kasten(a, b, u0, u1, ZN - .4, ZN - .02, 0, .3, 'trav')
            friesband(N, P, u - 1.15, u + 1.15, 11.5, 14.55, .03, 1 if s < 0 else 0, .40 if s < 0 else .12)
    # Säulen
    r = .66
    for x in SX:
        y = YB - .5
        if st < 2:
            N.quader(x - 1.05, y - 1.05, ZF - .5, x + 1.05, YB, ZF, 'trav', ohne='u')
        N.quader(x - 1.15, y - 1.15, TIEF, x + 1.15, YB - .4, ZF - .5, 'trav', ohne='un')
        hk = 1.75
        N.dreh([(r * 1.42, ZF), (r * 1.42, ZF + .22), (r * 1.2, ZF + .34), (r * 1.3, ZF + .5), (r, ZF + .62), (r, ZF + 4.), (r * .87, ZK - hk)] if st == 0 else [(r * 1.3, ZF), (r * .87, ZK - hk)], 'trav', n=(20, 9, 5)[st], mitte=(x, y), zu=False)
        korinth(B, x, y, ZK - hk, r * .86, hk - .15, 'trav')
        N.quader(x - 1.02, y - 1.02, ZK - .16, x + 1.02, YB, ZK, 'trav', ohne='n')
        if st < 2:
            B.kasten(a, b, x + XM - .8, x + XM + .8, ZF, ZK, 0, .16, 'trav', ohne='uo')
    # Gebälk, über den Säulen verkröpft
    v, w = YB - .16, YB - 1.12
    ring = [(-XM, YW + .3)]
    for x in SX:
        q = .78
        x0, x1 = max(-XM, x - q), min(XM, x + q)
        ring += ([(x0, v)] if x0 > -XM else []) + [(x0, w), (x1, w)] + ([(x1, v)] if x1 < XM else [])
    ring.append((XM, YW + .3))
    p = [(0, ZK), (0, ZK + .35), (.05, ZK + .37), (.05, ZK + .8), (.18, ZK + .98), (.02, ZK + 1.), (.02, ZK + 1.7), (.18, ZK + 1.86), (.25, ZK + 2.1), (.72, ZK + 2.2), (.85, ZG - .1), (.85, ZG), (-.1, ZG + .01)] if st == 0 else [(0, ZK), (.05, ZK + 1.7), (.8, ZK + 2.2), (.85, ZG), (-.1, ZG)]
    B.profil(ring, p, 'trav', zu=False)
    N.flaeche([(-XM, v - .05, ZG), (XM, v - .05, ZG), (XM, YB + 1., ZG), (-XM, YB + 1., ZG)], 'trav')
    zeig(N, [(-XM, v, ZK), (XM, v, ZK), (XM, YB + .1, ZK), (-XM, YB + .1, ZK)], (0, 0, -1), 'trav')
    for x in SX:
        x0, x1 = max(-XM, x - .9), min(XM, x + .9)
        N.flaeche([(x0, w - .1, ZG), (x1, w - .1, ZG), (x1, YB, ZG), (x0, YB, ZG)], 'trav')
        zeig(N, [(x0, w, ZK), (x1, w, ZK), (x1, YB, ZK), (x0, YB, ZK)], (0, 0, -1), 'trav')
        N.quader(x - .85, YB - .95, ZG, x + .85, YB + .6, ZG + .55, 'trav', ohne='u')
    if st == 0:
        for c, d in zip(ring, ring[1:]):
            l = math.dist(c, d)
            if l > 1. and abs(c[1] - d[1]) < .1:
                for k in range(max(1, round(l / .45))):
                    u = l * (k + .5) / max(1, round(l / .45))
                    B.kasten(c, d, u - .12, u + .12, ZK + 1.9, ZK + 2.18, .15, .6, 'trav', ohne='o')
        for x0, x1, t in ((-9.3, -5.6, feld(0, 530, 256, 40)), (-3.8, 3.8, feld(256, 530, 512, 40)), (5.6, 9.3, feld(768, 530, 256, 40))):  # Friesinschrift
            zeig(N, [(x0, v - .06, ZK + 1.02), (x1, v - .06, ZK + 1.02), (x1, v - .06, ZK + 1.68), (x0, v - .06, ZK + 1.68)], (0, -1, 0), 'schrift', uv=[t(0, 0), t(1, 0), t(1, 1), t(0, 1)])
    # Attika
    ya = YB + .45
    N.quader(-XM + .1, ya, ZG - .2, XM - .1, YH, ZO, 'trav', ohne='uo')
    c, d = (-XM + .1, ya), (XM - .1, ya)
    X = lambda x: x + XM - .1
    if st < 2:
        s = feld(512, 200, 512, 192)
        Q = B.lage(c, d)
        N.flaeche([Q(X(-3.75), ZG + .75, .1), Q(X(3.75), ZG + .75, .1), Q(X(3.75), ZO - .7, .1), Q(X(-3.75), ZO - .7, .1)], 'schrift', uv=[s(0, 0), s(1, 0), s(1, 1), s(0, 1)])
        for u0, u1 in ((-3.75, 3.75),) + ((-9.1, -5.9), (5.9, 9.1)):
            for x0, x1, z0, z1 in ((u0 - .18, u1 + .18, ZG + .57, ZG + .75), (u0 - .18, u1 + .18, ZO - .7, ZO - .52), (u0 - .18, u0, ZG + .75, ZO - .7), (u1, u1 + .18, ZG + .75, ZO - .7)):
                B.kasten(c, d, X(x0), X(x1), z0, z1, 0, .2, 'trav')
        for x in SX:
            B.kasten(c, d, X(x) - .75, X(x) + .75, ZG, ZO, 0, .22, 'trav', ohne='u')
    r = rechteck(-XM + .1, ya, XM - .1, YH)
    B.profil(r, [(0, ZO - .35), (.2, ZO - .28), (.5, ZO - .08), (.55, ZO + .05), (-.4, ZO + .08)] if st < 2 else [(0, ZO - .3), (.5, ZO), (-.4, ZO)], 'trav')
    deckel(N, r, ZO + .05, 'dach')
    for s in (-1, 1):
        g = sorted((s * 3.4, s * (XM - .4)))
        if st == 0:
            B.balustrade([(g[0], ya + .3), (g[1], ya + .3)], ZO + .05, 1.05, 'trav', abst=.36, pf=9., d=.3)
        else:
            N.quader(g[0], ya + .15, ZO, g[1], ya + .45, ZB + .1, 'trav', ohne='u')
        for x in (4.73, 10.2):
            N.quader(s * x - .6, ya - .05, ZO, s * x + .6, ya + .65, ZB + .22, 'trav', ohne='u')
    # Wappen Clemens' XII.
    N.quader(-3.3, ya + .02, ZO, 3.3, ya + .8, ZO + .75, 'trav', ohne='u')
    y = ya - .1
    m = N.marke()
    N.dreh([(0, -1.75), (.62, -1.35), (1., -.5), (1.08, .4), (.95, 1.1), (.5, 1.5), (0, 1.55)] if st == 0 else [(0, -1.7), (1., -.2), (0, 1.5)], 'figur', n=(16, 8, 4)[st], zu=False)
    N.strecke(1., .3, 1., ab=m), N.schiebe(0, y, ZO + 2.35, ab=m)
    if st == 0:
        Z = B.lage((-5, y), (5, y))
        for k in range(16):  # gerollte Kartusche ringsum
            w = 2 * math.pi * k / 16
            m = N.marke()
            N.dreh([(0, -.3), (.26, -.18), (.34, 0), (.26, .18), (0, .3)], 'figur', n=6, zu=False)
            N.schiebe(1.22 * math.cos(w), y + .05, ZO + 2.3 + 1.72 * math.sin(w), ab=m)
        for u0, z0, u1, z1 in ((3.9, -1.2, 5.4, .9), (4.6, -1.2, 6.1, .9), (3.9, .9, 6.1, 1.05)):  # Balken des Wappens
            pass
        B.kasten((-5, y), (5, y), 4.25, 5.75, ZO + 2.75, ZO + 2.95, .2, .33, 'figur')
        for s in (-1, 1):  # gekreuzte Schlüssel
            m = N.marke()
            N.quader(-.09, -.08, -1.9, .09, .08, 1.5, 'figur'), N.quader(-.09, -.07, 1.0, .55, .07, 1.45, 'figur')
            q = math.radians(52) * s
            N.v[m:] = [(a * math.cos(q) * 1. + c * math.sin(q), y + .1 + b, ZO + 4.1 - a * math.sin(q) + c * math.cos(q)) for a, b, c in N.v[m:]]
    if st < 2:  # Tiara
        N.dreh([(.42, ZO + 3.95), (.58, ZO + 4.2), (.5, ZO + 4.25), (.64, ZO + 4.6), (.54, ZO + 4.65), (.6, ZO + 5.), (.48, ZO + 5.05), (.35, ZO + 5.4), (.1, ZO + 5.6), (.12, ZO + 5.75), (0, ZO + 5.9)] if st == 0 else [(.45, ZO + 3.9), (.6, ZO + 4.6), (0, ZO + 5.8)], 'figur', n=(12, 6)[st], mitte=(0, y + .1), zu=False)


# ---------- Brunnen ----------
def rausch(x, y, s=0):
    """Weiches Zufallsfeld 0..1"""
    f = lambda i, j: (math.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453) % 1
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (f(i, j) * (1 - u) + f(i + 1, j) * u) * (1 - v) + (f(i, j + 1) * (1 - u) + f(i + 1, j + 1) * u) * v


BECKEN = ((0, 8.4, 1.5, 3.75), (0, 6.7, 2.5, 3.05), (0, 4.0, 4.3, 2.15))  # Mitte, Halbmesser, Wasserspiegel


def felshoehe(x, y):
    ax = abs(x)
    vorn = -1.2 + .05 * ax + 5.2 * max(0, (ax - 13) / 9) ** 1.4 + 2.6 * (rausch(x * .45, 3.3) - .5) * 1.6  # vordere Grenze des Felsens
    t = (y - vorn) / max(2., 10.8 - vorn)
    if t < 0:
        return -.6
    h = 3.9 * t ** .62 * (.72 + .62 * rausch(x * .38, y * .5, 2))
    h = h * (1.05 if ax < 12 else .95 if x < 0 else 1.25)
    st = .85  # Bänke: abgetreppter Travertin
    q = h / st
    k = math.floor(q)
    h = st * (k + min(1., max(0., (q - k - .25) / .35))) + .35 * (rausch(x * 1.3, y * 1.4, 5) - .5)
    for bx, by, r, z in BECKEN:
        d = math.dist((x, y), (bx, by))
        if d < r + .3:
            h = min(h, z - .5)
        elif d < r + 1. and y > by - r * .3:
            h = max(h, z + .15 + .5 * rausch(x * 1.7, y * 1.7, 8))
    if ax < 2.4 and y > 9.2:
        h = 3.9 + .5 * rausch(x * 1.5, y * 1.5, 9)
    return h


def felsen(B, fein=False):
    N, st = B.N, B.st
    nx, ny = (270, 88) if fein else ((90, 28), (32, 9), (14, 4))[st]
    r = random.Random(5)
    Y0, Y1, X = -2.8, 11.6, 22.4
    G = []
    for i in range(nx + 1):
        z = []
        for j in range(ny + 1):
            x, y = -X + 2 * X * i / nx, Y0 + (Y1 - Y0) * j / ny
            if st == 0 and 0 < i < nx and 0 < j < ny and not fein:
                x, y = x + r.uniform(-.14, .14), y + r.uniform(-.14, .14)
            h = felshoehe(x, y)
            if fein:  # Löcher und Schichten des Travertins, nur zum Einbacken
                h += .16 * (rausch(x * 3.1, y * 3.3, 11) - .5) + .10 * (rausch(x * 6.7, y * 7.1, 12) - .5) - .22 * max(0, rausch(x * 2.3, y * 4.6, 13) - .72) / .28
            z.append((x, y, h))
        G.append(z)
    for i in range(nx):
        for j in range(ny):
            q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]
            if max(p[2] for p in q) < .25:
                continue
            for d in ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if (i + j) % 2 else ((q[0], q[1], q[3]), (q[1], q[2], q[3])):
                zeig(N, list(d), (0, 0, 1), 'fels')


def wasserspiel(B):
    """Becken mit Rand, Wasserspiegel, Kaskade über drei Schalen"""
    N, st = B.N, B.st
    B.profil(RAND, [(1.0, TIEF), (1.0, .2), (.5, .21), (.5, .5), (.56, .55), (.56, .68), (0, .7), (0, .1)] if st < 2 else [(.9, TIEF), (.5, .65), (0, .65), (0, .1)], 'rand', zu=False)
    flaeche_unter(N, RAND, 11.5, .34, 'wasser')
    r = random.Random(2)
    n = (40, 16, 8)[st]
    for k, (x, y, R, z) in enumerate(BECKEN):
        beul = [1 + .09 * math.sin(3 * 2 * math.pi * w / n + k * 2) + .055 * math.sin(7 * 2 * math.pi * w / n + k) + .035 * math.sin(11 * 2 * math.pi * w / n) for w in range(n)]
        K = lambda i, q, h: (x + R * q * beul[i % n] * math.cos(2 * math.pi * i / n), y + R * q * beul[i % n] * math.sin(2 * math.pi * i / n), h)
        unter = .3 if k == 2 else BECKEN[k + 1][3]
        for i in range(n):
            for (q0, z0), (q1, z1) in zip(((.86, unter - .4), (.80, z - .75), (1., z - .12), (1.02, z + .02)), ((.80, z - .75), (1., z - .12), (1.02, z + .02), (.94, z + .05))):
                w = 2 * math.pi * (i + .5) / n
                zeig(N, [K(i, q0, z0), K(i + 1, q0, z0), K(i + 1, q1, z1), K(i, q1, z1)], (math.cos(w), math.sin(w), .3 if z1 > z0 and q1 <= 1 and q0 < q1 else 1. if q1 < q0 and z1 > z - .1 else 0), 'fels')
            N.flaeche([K(i, .96, z), K(i + 1, .96, z), (x, y, z)], 'wasser')
        if st == 2:
            continue
        strom = [r.uniform(200, 340) for _ in range((5, 6, 9)[k])]  # das Wasser fällt in Bündeln, dazwischen bleibt der Stein frei
        for i in range((55, 75, 170)[k] if st == 0 else (12, 16, 30)[k]):  # Fäden über den Rand, vorn
            w = math.radians(r.choice(strom) + r.gauss(0, 6.) if r.random() < .8 else r.uniform(196, 344))
            b = r.uniform(.012, .05) * (1, 3.5)[st] / R
            pos = w / 2 / math.pi * n % n
            q, f = R * (beul[int(pos)] * (1 - pos % 1) + beul[(int(pos) + 1) % n] * (pos % 1)), r.uniform(.0, .10)
            zu = unter + (r.uniform(-.05, .5) if r.random() < .5 else 0)
            v = [(q * .97, z + .03), (q * 1.045, z - .03), (q * 1.07 + f * .4, (z + zu) / 2), (q * 1.08 + f, zu)]
            for (r0, z0), (r1, z1) in zip(v, v[1:]):
                p = [(x + r0 * math.cos(w - b), y + r0 * math.sin(w - b), z0), (x + r0 * math.cos(w + b), y + r0 * math.sin(w + b), z0), (x + r1 * math.cos(w + b), y + r1 * math.sin(w + b), z1), (x + r1 * math.cos(w - b), y + r1 * math.sin(w - b), z1)]
                zeig(N, p, (math.cos(w), math.sin(w), .5), 'gischt')
        if st == 0:  # Schaum am Fuß
            for i in range((14, 20, 60)[k]):
                w, q = math.radians(r.uniform(182, 358)), R * 1.09 + r.uniform(-.05, .35)
                N.dreh([(r.uniform(.10, .26), unter + .02), (0, unter + r.uniform(.06, .12))], 'gischt', n=5, mitte=(x + q * math.cos(w), y + q * math.sin(w)), zu=False)


def figuren(M, B, lager):
    N, st = B.N, B.st
    probe = getattr(M, 'probe', False)
    # Muschel des Oceanus
    if st < 2:
        n, m = ((28, 5), (10, 2))[st]
        def Q(i, j):
            w, q = math.radians(-12 + 204 * i / n), j / m
            r = 2.55 * q * (1 + (.045 if i % 2 else -.03) * q)
            return r * math.cos(w), 10.35 - 1.05 * q ** 2.2 - (.09 if i % 2 else 0) * q, 4.55 + r * 1.0 * math.sin(w)
        for i in range(n):
            for j in range(m):
                q = [Q(i, j), Q(i, j + 1), Q(i + 1, j + 1), Q(i + 1, j)]
                q = q[1:] if j == 0 else q
                N.schraeg(q, 'figur'), N.schraeg(q[::-1], 'figur')
        N.dreh([(1.7, 3.7), (1.5, 4.3), (.9, 4.75), (0, 4.8)], 'fels', n=(11, 7)[st], mitte=(0, 9.5))

    def fig(name, n):
        if probe:
            return None
        if (name, n) not in lager:
            lager[name, n] = figur_scan(M, SCAN[name][0], n, **SCAN[name][1])
        return lager[name, n]
    if st == 2:
        N.dreh([(.8, 4.2), (1., 7.), (.3, 10.)], 'figur', n=5, mitte=(0, 9.5))
        for x in SX:
            N.dreh([(.6, ZG + .5), (.5, ZG + 2.8), (.2, ZG + 4.1)], 'figur', n=4, mitte=(x, YB - .4))
        return
    k = lambda a, b: (a, b)[st]
    def gott(n, spiegel, arme):  # bärtig, nackter Oberkörper, Hüfttuch
        if getattr(M, 'probe', False) or not n:
            return None
        if (n, spiegel) not in lager:
            lager[n, spiegel] = meergott(M, n, spiegel, arme)
        return lager[n, spiegel]
    B.standbild(gott(k(2900, 400), False, (45., 62.)), 0, 9.35, 4.75, 5.5, 0, 'figur')
    for s, wer in ((-1, 'frau'), (1, 'dame')):
        N.quader(s * 7.35 - 1., YB - .05, 4.75, s * 7.35 + 1., YB + .9, 5.1, 'trav', ohne='u')
        B.standbild(fig(wer, k(900, 90)), s * 7.35, YB + .4, 5.1, 4.2, 0, 'figur')
    for i, x in enumerate(SX):
        B.standbild(fig(('frau', 'dame')[i % 2], k(500, 50)), x, YB - .35, ZG + .55, 3.5, (12, -8, 8, -12)[i], 'figur')
    for s in (-1, 1):  # die beiden Famen am Wappen
        B.standbild(fig('frau', k(500, 50)), s * 2.25, YB + .5, ZO + .7, 3.3, s * -28, 'figur')
        B.fluegel(s * 2.25, YB + .55, ZO + .7, 3.3, s * -12, 'figur', breit=True)
    # geflügelte Rosse, halb im Fels, und die Tritonen
    for s, x, dr, nick in ((-1, -5.6, 205., 30.), (1, 4.7, 176., 14.)):
        m = N.marke()
        if st == 0 and not probe:
            key = 'ross', s
            if key not in lager:
                lager[key] = bronzepferd(M, s, 10 * s, 900)
            N.aus(lager[key], 'figur')
        else:
            f = len(N.f)
            pferd_klein(N, s, 10 * s)
            N.f[f:] = [(a, 'figur', *rest) for a, _, *rest in N.f[f:]]
        c, q = math.cos(math.radians(nick)), math.sin(math.radians(nick))
        N.v[m:] = [(a, b * c - z * q, b * q + z * c) for a, b, z in N.v[m:]]
        N.strecke(1.3, 1.3, 1.3, ab=m), N.drehe(dr, ab=m), N.schiebe(x, 4.4, (2.1, 1.7)[s > 0], ab=m)
        for e in (-1, 1):  # Schwingen
            Fl = lambda a, b: (x + e * (.45 + .9 * a), 5.0 + .9 * a + .3 * b, (4.2, 3.9)[s > 0] + 1.15 * a * (1 - .2 * b) - .75 * b * (1 - .5 * a) + .5 * a * a)
            for i in range(5 if st == 0 else 2):
                n = 5 if st == 0 else 2
                q4 = [Fl(i / n, 0), Fl((i + 1) / n, 0), Fl((i + 1) / n, 1 - .1 * (i % 2)), Fl(i / n, 1)]
                N.schraeg(q4, 'figur'), N.schraeg(q4[::-1], 'figur')
        tx = -3.4 if s < 0 else 7.0
        B.standbild(gott(k(1500, 200), s > 0, (4., 48.)), tx, 4.6, 2.2, 3.1, s * 22, 'figur')


def trevi(lib, aus):
    NORD = -20.
    LAT, LON = PUNKT
    M = MalS('trevi-fountain', lib, aus, name='Fontana di Trevi', gross=4., atlas=(2048, 1024, 512))
    M.foto('trav', 'white_stucco_02', 4., einfarbig=True, nk=.6, hell=.74, farbe=(1.14, .99, .80), schmutz=.7, var=.12, streifen=.6, kante=.02, dreck=(.21, .18, .135))
    M.foto('nische', 'white_stucco_02', 4., einfarbig=True, nk=.6, hell=.42, farbe=(1.07, 1., .87), schmutz=.6, var=.12, streifen=.5, kante=0, dreck=(.17, .145, .11))
    M.foto('gewoelbe', 'white_stucco_02', 3., einfarbig=True, nk=.5, hell=.27, farbe=(1.25, 1., .66), schmutz=.5, var=.14, streifen=.1, kante=0, dreck=(.12, .09, .05))
    M.foto('fels', 'quarry_wall_02', 3.4, einfarbig=True, nk=1., hell=.47, farbe=(1.16, 1., .76), schmutz=1., var=.22, streifen=.8, kante=.03, dreck=(.17, .13, .075))
    M.foto('fries', 'ro_fries', 12., einfarbig=True, hell=.72, farbe=(1.12, .99, .82), schmutz=.5, var=.08, streifen=.3, kante=0, dreck=(.21, .18, .135))
    M.foto('rand', 'white_stucco_02', 3., einfarbig=True, nk=.6, hell=.50, farbe=(1.05, 1., .90), schmutz=.5, var=.12, streifen=.3, kante=.02, dreck=(.18, .15, .11))
    M.foto('figur', 'white_stucco_02', 2.6, einfarbig=True, nk=.15, hell=.64, farbe=(1.04, 1., .90), schmutz=.8, var=.08, streifen=.5, kante=0, dreck=(.22, .185, .14))
    M.foto('schrift', 'ro_inschrift2', 7.5, hell=.72, farbe=(1.14, .99, .80), schmutz=.4, var=.06, streifen=.3, kante=0, dreck=(.21, .18, .135))
    M.foto('dach', 'white_stucco_02', 4., einfarbig=True, hell=.30, farbe=(1.08, 1., .85), schmutz=.5, var=.1, streifen=.1, kante=0)
    for n, f, r in (('glas', (.085, .115, .10), .3), ('sprosse', (.30, .36, .31), .7), ('schatten', (.10, .088, .07), .8), ('wasser', (.16, .40, .37), .12), ('gischt', (.80, .86, .85), .5)):
        M.farbton(n, f, rau=r, schmutz=.05, var=.08, streifen=0, kante=0)
    M.winkel = 38.
    probe, rel, lager = getattr(M, 'probe', False), Reliefs(M, 'trav', tief=.16), {}

    def bau(st, rel=None, fein=False):
        B = Teile(M, 'trevi%d%s' % (st, 'fein' if fein else ''), st)
        for s in (-1, 1):
            fluegelwand(B, s)
        mittelbau(B, rel)
        B.N.flaeche([(XF, YH, TIEF), (-XF, YH, TIEF), (-XF, YH, ZS), (XF, YH, ZS)], 'dach')
        felsen(B, fein), wasserspiel(B), figuren(M, B, lager)
        return B.N
    urbild = None
    for st in (0, 1, 2):
        M.stufe(st, bau(st), quelle=urbild if st == 0 else None, kaefig=(.2, .6, 1.5)[st])
    w = welt(LAT, LON, NORD)
    um = [(-24., 16), (-24., 9), (-22.4, 5.4), (-21.6, -7.3), (-19.6, -11.5), (-13.8, -15.3), (.4, -16.4), (12., -16.3), (18.2, -13.), (23.2, 3.4), (24.2, 9.), (24.2, 16)]
    M.fertig(LAT, LON, NORD, wikidata='Q185382', name_lokal='Fontana di Trevi', sicht=900., grund=[w(*p) for p in um], eigen=[[w(*p) for p in um]])


ALLE = {'trevi': trevi}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
