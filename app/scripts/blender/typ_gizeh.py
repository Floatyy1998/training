# Bautypen für das Plateau von Gizeh: was heute zwischen den Pyramiden steht. Stellplätze: src/welt/worldgizeh.ts
#   gizeh_bus (Reisebus), gizeh_kasse (Eingangs- und Kassenbau), gizeh_wache (Posten der Touristenpolizei), gizeh_stand (Andenkenstand), gizeh_mauer (niedrige Bruchsteinmauer, 4 m),
#   gizeh_lampe (Mast mit zwei Strahlern der Licht-und-Ton-Schau), gizeh_fels (anstehender Kalkfels in flachen Bänken), gizeh_schutt (Bruchsteine), gizeh_rand (Steine am Wegrand, 6 m)
# Aufruf: blender -b --factory-startup -P typ_gizeh.py -- <Texturensammlung> <Ausgabeordner> [bus,kasse,...]
# x längs, Schauseite nach -y. Keine Schrift, keine Marken.
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark_ruine as U  # noqa: E402
from mark import Mal, argumente, zufall  # noqa: E402

KALK, KALKHELL = (1.24, 1., .70), (1.16, 1., .78)


def rohr(N, a, b, r, mat, n=6):
    """Stange von a nach b"""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    q = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0))
    q /= np.linalg.norm(q)
    w = np.cross(d, q)
    ring = lambda p: [tuple(p + r * (q * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n))) for i in range(n)]
    A, B = ring(a), ring(b)
    for i in range(n):
        j = (i + 1) % n
        N.flaeche([A[i], A[j], B[j], B[i]], mat)
    N.flaeche(B, mat)


# ---------- Reisebus ----------
def busform(N, st):
    L, W = 12., 2.52
    # Umriss längs: x, unten, oben, halbe Breite (vorn bei +x)
    laengs = [(-6., .62, 3.02, 1.10), (-5.88, .42, 3.36, 1.22), (-5.4, .36, 3.52, 1.26), (-1.8, .36, 3.55, 1.26), (1.8, .36, 3.55, 1.26), (4.9, .36, 3.52, 1.26), (5.62, .38, 3.38, 1.24), (5.88, .42, 2.9, 1.20), (6., .55, 1.35, 1.12)]
    if st == 2:
        laengs = [laengs[i] for i in (0, 2, 5, 8)]
    elif st == 1:
        laengs = [laengs[i] for i in (0, 2, 4, 5, 6, 8)]
    quer = [(0., 1., 'lack'), (.24, 1., 'streif'), (.31, 1., 'lack'), (.36, 1., 'glas'), (.80, .965, 'lack'), (.93, .90, 'lack'), (1., .70, 'dach')]
    if st == 2:
        quer = [quer[i] for i in (0, 3, 4, 6)]
    ringe = []
    for x, u, o, w in laengs:
        z = lambda f: u + (o - u) * f
        ringe.append([(x, s * w * b, z(f)) for f, b, _ in quer for s in (1,)])
    for (A, B), i in zip(zip(ringe, ringe[1:]), range(len(ringe))):
        for j in range(len(quer) - 1):
            m = quer[j][2]
            for s in (1, -1):
                p = [(q[0], q[1] * s, q[2]) for q in (A[j], B[j], B[j + 1], A[j + 1])]
                N.flaeche(p if s < 0 else p[::-1], m)
        a, b = A[-1], B[-1]
        N.flaeche([(a[0], -a[1], a[2]), (b[0], -b[1], b[2]), b, a], 'dach' if laengs[i][0] < 5.5 else 'glas')
    for R, s in ((ringe[0], -1), (ringe[-1], 1)):
        for j in range(len(quer) - 1):
            a, b = R[j], R[j + 1]
            p = [(a[0], -a[1], a[2]), (a[0], a[1], a[2]), (b[0], b[1], b[2]), (b[0], -b[1], b[2])]
            N.flaeche(p if s > 0 else p[::-1], 'lack' if s > 0 or quer[j][2] != 'glas' else 'glas')
    # Räder
    n = (18, 10, 6)[st]
    for x in (3.55, -2.75, -4.05):
        for s in (1, -1):
            y0, y1 = s * 1.02, s * 1.285
            P = lambda r, y, k: (x + r * math.cos(2 * math.pi * k / n), y, .5 + r * math.sin(2 * math.pi * k / n))
            for k in range(n):
                f = lambda p: N.flaeche(p if s < 0 else p[::-1], 'reifen')
                f([P(.5, y0, k), P(.5, y0, k + 1), P(.5, y1, k + 1), P(.5, y1, k)][::-1])
                f([P(.5, y1, k), P(.5, y1, k + 1), P(.3, y1, k + 1), P(.3, y1, k)])
                N.flaeche(([P(.3, y1, k), P(.3, y1, k + 1), (x, y1 - s * .05, .5)])[::(1 if s < 0 else -1)], 'felge')
            if st < 2:  # Radkasten: dunkler Bogen auf der Bordwand
                for k in range(8):
                    a0, a1 = math.pi * k / 8, math.pi * (k + 1) / 8
                    Q = lambda r, a: (x + r * math.cos(a), s * 1.268, .5 + r * math.sin(a))
                    p = [Q(.5, a0), Q(.62, a0), Q(.62, a1), Q(.5, a1)]
                    N.flaeche(p[::-1] if s < 0 else p, 'schwarz')
    if st < 2:
        for x in np.arange(-4.2, 5., 1.5):  # Fensterstege, sehr schmal wie bei geklebten Scheiben
            for s in (1, -1):
                p = [(x, s * 1.272, 1.52), (x + .06, s * 1.272, 1.52), (x + .06, s * 1.232, 2.86), (x, s * 1.232, 2.86)]
                N.flaeche(p if s < 0 else p[::-1], 'schwarz')
        for s in (1, -1):
            N.quader(5.93, s * .92 - .16, .82, 6.03, s * .92 + .16, 1.0, 'licht')
            N.quader(-6.04, s * .95 - .1, .9, -5.95, s * .95 + .1, 1.35, 'ruecklicht')
            N.quader(5.75, s * 1.42 - .1, 2.1, 5.9, s * 1.42 + .1, 2.6, 'schwarz')
            rohr(N, (5.6, s * 1.18, 2.95), (5.82, s * 1.42, 2.6), .03, 'schwarz', 4)
        N.quader(-1.7, -.8, 3.5, 1.2, .8, 3.74, 'dach', ohne='u')
        N.quader(-4.4, -.7, 3.48, -3.0, .7, 3.68, 'dach', ohne='u')
        N.quader(5.98, -.75, .5, 6.03, .75, .75, 'schwarz')
        for y0, y1 in ((-1.268, -1.274),):  # Türen rechts
            for x in (5.0, -.6):
                for d in (0, .46):
                    N.flaeche([(x + d, y1, .42), (x + d + .42, y1, .42), (x + d + .42, y1, 2.75), (x + d, y1, 2.75)], 'glas')
    N.quader(-5.6, -1.05, .28, 5.6, 1.05, .45, 'schwarz', ohne='o')


def bus(lib, aus):
    M = Mal('gizeh_bus', lib, aus, name='Reisebus', art='typ', atlas=(1024, 512, 128), gross=.6, glatt=38.)
    M.farbton('lack', (.74, .74, .71), rau=.32, schmutz=.35, var=.03, streifen=.1, dreck=(.45, .36, .24))
    M.farbton('dach', (.70, .69, .65), rau=.55, schmutz=.5, var=.05, streifen=0., dreck=(.45, .36, .24))
    M.farbton('streif', (.05, .16, .34), rau=.35, schmutz=.3, var=.03, dreck=(.45, .36, .24))
    M.farbton('glas', (.022, .028, .032), rau=.10, schmutz=.12, var=.02, streifen=0., kante=0, dreck=(.3, .25, .18))
    M.farbton('schwarz', (.03, .03, .03), rau=.7, schmutz=.3, dreck=(.3, .25, .18))
    M.farbton('reifen', (.035, .034, .032), rau=.9, schmutz=.5, dreck=(.32, .26, .18))
    M.farbton('felge', (.42, .42, .41), rau=.45, schmutz=.4, dreck=(.3, .25, .18))
    M.farbton('licht', (.80, .80, .76), rau=.15, schmutz=.1)
    M.farbton('ruecklicht', (.45, .03, .02), rau=.25, schmutz=.1)
    for st in (0, 1, 2):
        N = M.netz('b%d' % st)
        busform(N, st)
        M.stufe(st, N, quelle=None if st == 0 else None, kaefig=(.03, .08, .3)[st])
    M.fertig(b=12.06, t=2.95, h=3.74, vorn='x', gleich=True, dehnbar={'b': [.7, 1.05]}, hinweis='fährt nach +x')


# ---------- Kasse, Wache ----------
def kasse(lib, aus):
    M = Mal('gizeh_kasse', lib, aus, name='Eingangsbau', art='typ', atlas=(1024, 512, 256), gross=1.2, glatt=30.)
    M.foto('wand', 'sandstone_blocks_08', 2.2, einfarbig=True, hell=.52, farbe=KALKHELL, schmutz=.3, dreck=(.34, .26, .17), streifen=.25)
    M.foto('putz', 'white_rough_plaster', 2.5, einfarbig=True, streu=True, hell=.56, farbe=(1.14, 1., .80), schmutz=.35, dreck=(.34, .26, .17), streifen=.3)
    M.foto('dach', 'concrete_layers_02', 3., einfarbig=True, streu=True, hell=.42, farbe=(1.12, 1., .82), schmutz=.4, dreck=(.34, .26, .17))
    M.farbton('glas', (.03, .04, .045), rau=.12, schmutz=.1, var=.02, kante=0)
    M.farbton('rahmen', (.10, .085, .07), rau=.5, schmutz=.2)
    M.farbton('metall', (.42, .42, .41), rau=.5, schmutz=.35)
    M.farbton('tafel', (.10, .20, .30), rau=.5, schmutz=.25, var=.05)
    B, T, H = 18., 8., 4.1
    for st in (0, 1, 2):
        N = M.netz('k%d' % st)
        fen = lambda u, b=1.7, z=.95, h=1.75, f='glas': dict(u=u, z=z, b=b, h=h, bogen='recht', fuell=f, tief=.28, **({'sprosse': 'rahmen'} if st == 0 else {}))
        vorn = [fen(u) for u in (2., 4.4, 13.6, 16.)] + [fen(u, 1.5, .02, 2.6) for u in (7., 9., 11.)] if st < 2 else []
        N.wand((-B / 2, -T / 2), (B / 2, -T / 2), -.6, H, 'wand', luecken=vorn, laibung='putz')
        N.wand((B / 2, -T / 2), (B / 2, T / 2), -.6, H, 'wand', luecken=[fen(2.2), fen(5.8)] if st < 2 else [])
        N.wand((B / 2, T / 2), (-B / 2, T / 2), -.6, H, 'putz', luecken=[fen(u, 1., 2., .8) for u in (3., 7., 11., 15.)] if st < 2 else [])
        N.wand((-B / 2, T / 2), (-B / 2, -T / 2), -.6, H, 'wand', luecken=[fen(2.2), fen(5.8)] if st < 2 else [])
        if st < 2:  # Brüstung mit Rückseite, Dach tiefer
            N.quader(-B / 2, -T / 2, H, B / 2, -T / 2 + .25, H + .55, 'putz', ohne='u')
            N.quader(-B / 2, T / 2 - .25, H, B / 2, T / 2, H + .55, 'putz', ohne='u')
            N.quader(-B / 2, -T / 2 + .25, H, -B / 2 + .25, T / 2 - .25, H + .55, 'putz', ohne='uns')
            N.quader(B / 2 - .25, -T / 2 + .25, H, B / 2, T / 2 - .25, H + .55, 'putz', ohne='uns')
            N.quader(-6., 1., H, -4.4, 2.2, H + .95, 'metall', ohne='u')
            N.quader(3., .6, H, 4.4, 1.8, H + .95, 'metall', ohne='u')
        N.flaeche([(-B / 2, -T / 2, H + .02), (B / 2, -T / 2, H + .02), (B / 2, T / 2, H + .02), (-B / 2, T / 2, H + .02)], 'dach')
        # Vordach auf Pfeilern: Schatten für die Schlange
        N.quader(-5.4, -T / 2 - 4., 3.05, 5.4, -T / 2, 3.38, 'putz', ohne='n')
        for x in (-5., -1.7, 1.7, 5.):
            N.quader(x - .2, -T / 2 - 3.8, -.6, x + .2, -T / 2 - 3.4, 3.05, 'wand', ohne='uo')
        if st < 2:
            N.quader(-3.2, -T / 2 - 4.06, 3.42, 3.2, -T / 2 - 3.9, 4.0, 'tafel')
            for i in range(5):  # Geländer der Warteschlange
                y = -T / 2 - .8 - i * .62
                rohr(N, (-4.2, y, .95), (4.2, y, .95), .025, 'metall', 4 if st else 6)
                for x in (-4.2, -1.4, 1.4, 4.2):
                    rohr(N, (x, y, -.05), (x, y, .95), .025, 'metall', 4)
        N.quader(-5.8, -T / 2 - 4.3, -.6, 5.8, -T / 2, .06, 'dach', ohne='un')
        M.stufe(st, N, kaefig=(.05, .15, .5)[st])
    M.fertig(b=B, t=T + 4.3, h=4.65, vorn='-y', gleich=True, dehnbar={'b': [.6, 1.15]})


def wache(lib, aus):
    M = Mal('gizeh_wache', lib, aus, name='Posten der Touristenpolizei', art='typ', atlas=(512, 256, 64), gross=.5, glatt=30.)
    M.farbton('weiss', (.66, .65, .61), rau=.45, schmutz=.45, var=.04, streifen=.35, dreck=(.42, .33, .22))
    M.farbton('blau', (.04, .10, .24), rau=.45, schmutz=.35, streifen=.3, dreck=(.42, .33, .22))
    M.farbton('glas', (.03, .04, .045), rau=.12, schmutz=.15, kante=0)
    M.farbton('metall', (.35, .35, .34), rau=.5, schmutz=.4)
    M.foto('beton', 'concrete_layers_02', 2., einfarbig=True, hell=.40, farbe=(1.12, 1., .82), schmutz=.4)
    for st in (0, 1, 2):
        N = M.netz('w%d' % st)
        N.quader(-1.25, -1.25, -.4, 1.25, 1.25, .12, 'beton', ohne='u')
        ec = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for i in range(4):
            a, b = ec[i], ec[(i + 1) % 4]
            tuer = i == 1
            l = [dict(u=1., z=.14 if tuer else 1.1, b=.8 if tuer else 1.5, h=2. if tuer else .95, bogen='recht', fuell='weiss' if tuer else 'glas', tief=.05)] if st < 2 else []
            N.wand(a, b, 1.02, 2.4, 'weiss', luecken=[q for q in l if not tuer])
            N.wand(a, b, .12, 1.02, 'blau')
            if tuer and st < 2:
                N.quader(1., -.45, .16, 1.03, .4, 2.15, 'weiss', ohne='wu')
        N.quader(-1.3, -1.3, 2.4, 1.3, 1.3, 2.56, 'blau')
        if st < 2:
            N.quader(-.35, -.3, 2.56, .35, .3, 2.9, 'metall', ohne='u')
            for s in (-1, 1):  # Schranke daneben
                rohr(N, (1.9, -1.2, -.2), (1.9, -1.2, 1.0), .07, 'metall', 6)
            for k in range(6):
                rohr(N, (1.95 + k * .55, -1.2, .95), (1.95 + (k + 1) * .55, -1.2, .95), .045, 'blau' if k % 2 else 'weiss', 6)
        M.stufe(st, N, kaefig=(.03, .06, .2)[st])
    M.fertig(b=2.6, t=2.6, h=2.9, vorn='-y', gleich=True, dehnbar={'b': [.9, 1.1]})


# ---------- Andenkenstand ----------
def stand(lib, aus):
    M = Mal('gizeh_stand', lib, aus, name='Andenkenstand', art='typ', atlas=(1024, 512, 128), gross=.6, glatt=45.)
    M.foto('holz', 'wood_planks_grey', 1.4, kachel=False, hell=.24, farbe=(1.25, 1., .74), schmutz=.4, dreck=(.32, .25, .16))
    M.foto('plane', 'Fabric062', .8, kachel=False, hell=.62, farbe=(1.12, 1., .80), schmutz=.35, dreck=(.42, .33, .22), streifen=.3)
    M.foto('decke', 'Fabric062', .6, kachel=False, hell=.14, farbe=(2.1, .55, .42), schmutz=.3, dreck=(.42, .33, .22))
    for n, c in (('t1', (.52, .06, .05)), ('t2', (.05, .18, .42)), ('t3', (.70, .42, .06)), ('t4', (.06, .30, .20)), ('t5', (.62, .56, .46)), ('t6', (.38, .08, .30))):
        M.farbton(n, c, rau=.9, schmutz=.2, var=.14, streifen=.1)
    M.farbton('stein', (.50, .40, .26), rau=.6, schmutz=.15, var=.12)
    M.farbton('schwarz', (.05, .045, .04), rau=.4, schmutz=.1, var=.1)
    M.farbton('messing', (.42, .29, .09), rau=.35, schmutz=.25, var=.1)
    r = zufall(5)
    B, T = 3.4, 1.7
    for st in (0, 1, 2):
        N = M.netz('s%d' % st)
        n = (5, 3, 2)[st]
        for x in (-B / 2, B / 2):
            for y, h in ((-T / 2 - .35, 2.15), (T / 2, 2.45)):
                rohr(N, (x, y, -.3), (x, y, h), .035, 'holz', (6, 4, 3)[st])
        P = [[(-B / 2 - .12 + (B + .24) * i / n, -T / 2 - .5 + (T + .62) * j / n, 2.12 + .33 * j / n - .16 * math.sin(math.pi * i / n) * (.5 + .5 * math.sin(math.pi * j / n))) for j in range(n + 1)] for i in range(n + 1)]
        for i in range(n):  # durchhängende Plane, von beiden Seiten
            for j in range(n):
                q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]
                N.flaeche(q, 'plane')
                N.flaeche([(a, b, c - .012) for a, b, c in q[::-1]], 'plane')
        for i in range(n):  # Volant
            a, b = P[i][0], P[i + 1][0]
            q = [(a[0], a[1] - .01, a[2] - .22), (b[0], b[1] - .01, b[2] - .22), b, a]
            N.flaeche(q, 'plane'); N.flaeche([(x, y + .02, z) for x, y, z in q[::-1]], 'plane')
        N.quader(-B / 2 + .08, -T / 2, .80, B / 2 - .08, .25, .86, 'holz')
        N.quader(-B / 2 + .06, -T / 2 - .02, .08, B / 2 - .06, -T / 2 + .02, .868, 'decke')
        N.quader(-B / 2 + .06, -T / 2, .1, -B / 2 + .1, .25, .868, 'decke')
        N.quader(B / 2 - .1, -T / 2, .1, B / 2 - .06, .25, .868, 'decke')
        N.flaeche([(-B / 2 + .06, -T / 2, .872), (B / 2 - .06, -T / 2, .872), (B / 2 - .06, .25, .872), (-B / 2 + .06, .25, .872)], 'decke')
        # Tücher an der Rückwand
        k = (9, 6, 3)[st]
        for i in range(k):
            x0, x1 = -B / 2 + .1 + (B - .2) * i / k, -B / 2 + .1 + (B - .2) * (i + .93) / k
            y, z0 = T / 2 - .03 - .03 * (i % 2), .55 + .5 * r.random()
            q = [(x0, y, z0), (x1, y + .02, z0 + .05), (x1, y, 2.33), (x0, y, 2.33)]
            m = 't%d' % (1 + (i * 5 + st) % 6 if st == 0 else 1 + (i * 5) % 6)
            N.flaeche(q, m); N.flaeche([(a, b + .01, c) for a, b, c in q[::-1]], m)
        if st < 2:  # Pyramiden, Katzen, Skarabäen in Reihen
            s2 = zufall(11)
            for i in range(17 if st == 0 else 8):
                for j in range(4 if st == 0 else 2):
                    x, y, g = -B / 2 + .2 + (B - .4) * (i + .5) / (17 if st == 0 else 8), -T / 2 + .14 + j * (.24 if st == 0 else .5), s2.uniform(.05, .10) * (1 if st == 0 else 1.4)
                    m = ('stein', 'schwarz', 'messing', 'stein', 't2')[int(s2.integers(5))]
                    if (i + j) % 3:
                        e = [(x - g, y - g, .872), (x + g, y - g, .872), (x + g, y + g, .872), (x - g, y + g, .872)]
                        for a in range(4):
                            N.flaeche([e[a], e[(a + 1) % 4], (x, y, .872 + g * 1.4)], m)
                    else:
                        N.dreh([(g * .55, .872), (g * .5, .872 + g * 1.5), (g * .3, .872 + g * 1.9), (g * .38, .872 + g * 2.4), (0, .872 + g * 2.9)], m, n=6, mitte=(x, y), zu=False)
        M.stufe(st, N, kaefig=(.012, .05, .15)[st])
    M.fertig(b=B, t=T + .6, h=2.47, vorn='-y', gleich=True, dehnbar={'b': [.8, 1.2]})


# ---------- Mauer, Lampe ----------
def mauer(lib, aus):
    M = Mal('gizeh_mauer', lib, aus, name='Bruchsteinmauer', art='typ', atlas=(1024, 512, 128), gross=.6, glatt=50., ao_weite=.5)
    U.stoffe(M)
    M.foto('kalk', 'cliff_side', 4.5, einfarbig=True, streu=True, rau=1.15, hell=.62, farbe=(1.24, 1., .74), var=.10, schmutz=.2, dreck=(.30, .23, .14), streifen=.15, kante=0)  # draußen auf dem Plateau ist der Kalk heller als in den Gruben
    M.winkel, M.rund = 70., True
    B, T, H = 4.1, .56, .86
    ring = [(-B / 2 - .5, -T / 2), (B / 2 + .5, -T / 2), (B / 2 + .5, T / 2), (-B / 2 - .5, T / 2)]  # die Enden stecken in den Nachbarn
    innen = lambda X, Y: U.abstand(X, Y, ring)
    hoch = lambda X, Y: H * (.93 + .12 * U.rausch(X / .5, Y / .5, 3., 5))
    D, u = U.mauerwerk((-B / 2 - .1, -T / 2 - .25, -.5, B / 2 + .1, T / 2 + .25, H + .35), .032, innen, hoch, [-.5, -.22, 0., .19, .36, .55, .71, .88, 1.05], (.42, .3), 8, luecken=.03, tiefe=.05, fuge=.05, zahn=.03, rund=.06)
    p, f = U.haut(D, u, .032)
    p, f = U.ohne_boden(p, f, -.35)
    voll = M.material(U.objekt(p, f, 'voll'), 'kalk')
    for st in (0, 1, 2):
        N = M.netz('m%d' % st)
        N.aus(M.dezimiere(voll, (900, 170, 24)[st], 'k%d' % st), 'kalk')
        M.stufe(st, N, quelle=[voll], kaefig=(.05, .1, .25)[st])
    M.fertig(b=4., t=.56, h=.86, gleich=False, dehnbar={'b': [.3, 1.15], 't': [.8, 1.6], 'h': [.6, 3.6]}, hinweis='längs x, Enden stoßen aneinander')


def lampe(lib, aus):
    M = Mal('gizeh_lampe', lib, aus, name='Strahlermast', art='typ', atlas=(256, 128, 64), gross=.4, glatt=40.)
    M.farbton('mast', (.30, .28, .24), rau=.55, schmutz=.4, var=.05, streifen=.3, dreck=(.36, .28, .18))
    M.farbton('kopf', (.12, .12, .115), rau=.45, schmutz=.35, dreck=(.36, .28, .18))
    M.farbton('glas', (.55, .56, .55), rau=.15, schmutz=.15)
    M.foto('beton', 'concrete_layers_02', 2., einfarbig=True, hell=.42, farbe=(1.14, 1., .80), schmutz=.4)
    for st in (0, 1, 2):
        N, n = M.netz('l%d' % st), (10, 6, 4)[st]
        N.quader(-.35, -.35, -.5, .35, .35, .22, 'beton', ohne='u')
        N.dreh([(.085, .2), (.055, 5.6), (.0, 5.64)], 'mast', n=n, zu=False)
        rohr(N, (-.55, 0, 5.3), (.55, 0, 5.3), .035, 'mast', n if n > 4 else 3)
        for s in (-1, 1):
            x = s * .5
            N.quader(x - .24, -.34, 5.02, x + .24, .02, 5.42, 'kopf')
            N.flaeche([(x - .2, -.345, 5.06), (x + .2, -.345, 5.06), (x + .2, -.345, 5.38), (x - .2, -.345, 5.38)], 'glas')
        M.stufe(st, N, kaefig=(.02, .05, .1)[st])
    M.fertig(b=1.5, t=.7, h=5.64, vorn='-y', gleich=True, dehnbar={'b': [.7, 1.4]})


# ---------- Fels, Schutt, Wegrand ----------
def fels(lib, aus):
    """Flacher Buckel aus anstehendem Kalk: drei bis fünf Bänke mit ausgebrochener Kante, oben glatt gewittert, in den Tritten Sand"""
    M = Mal('gizeh_fels', lib, aus, name='Kalkfels', art='typ', atlas=(1024, 512, 256), gross=1.2, glatt=55., ao_weite=1.)
    U.stoffe(M)
    M.foto('kalk', 'cliff_side', 4.5, einfarbig=True, streu=True, rau=1.15, hell=.62, farbe=(1.24, 1., .74), var=.10, schmutz=.2, dreck=(.30, .23, .14), streifen=.15, kante=0)  # draußen auf dem Plateau ist der Kalk heller als in den Gruben
    M.winkel, M.rund = 70., True
    B, T, H, h = 15., 10., 1.7, .11
    x, y = np.arange(-B / 2 - 1., B / 2 + 1., h), np.arange(-T / 2 - 1., T / 2 + 1., h)
    X, Y = np.meshgrid(x, y, indexing='ij')
    X2, Y2 = X + 1.1 * U.rausch(X / 2.2, Y / 2.2, 1., 3), Y + 1.1 * U.rausch(X / 2.2, Y / 2.2, 9., 4)
    d = np.sqrt((X2 / (B / 2)) ** 2 + (Y2 / (T / 2)) ** 2)
    roh = 1.28 - 1.32 * d + .30 * U.fbm(X / 3.4, Y / 3.4, 2., 12, 3)  # 0 am Rand, 1 in der Mitte
    n = 4.
    kante = roh * n + .22 * U.fbm(X / .8, Y / .8, 5., 14, 2)
    stufe = np.floor(kante) + np.clip((kante - np.floor(kante) - .0) / .16, 0, 1) - 1. + .10 * (kante - np.floor(kante))  # steile Kante, leicht geneigter Tritt
    Z = H * np.clip(stufe / (n - .4), -.6, 1.15) + .05 * U.fbm(X / .45, Y / .45, 7., 15, 3)
    spalt = np.abs(U.rausch(X / 2.6 + .3 * U.rausch(X, Y, 3., 6), Y / 7., 4., 21))  # senkrechte Klüfte
    Z = Z - .32 * np.clip(1 - spalt / .045, 0, 1) * (Z > .1)
    Z = np.where(d > 1.12, -.9, Z)
    p = np.stack([X, Y, Z], -1).reshape(-1, 3)
    nx, ny = X.shape
    i = np.arange(nx * ny).reshape(nx, ny)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    f = f[(p[f][:, :, 2] > -.55).any(1)]
    da, neu = np.unique(f, return_inverse=True)
    voll = M.material(U.objekt(p[da], neu.reshape(-1, 4), 'voll'), 'kalk')
    for st in (0, 1, 2):
        N = M.netz('f%d' % st)
        N.aus(M.dezimiere(voll, (3200, 620, 110)[st], 'k%d' % st), 'kalk')
        M.stufe(st, N, quelle=[voll], kaefig=(.12, .3, .6)[st])
    M.fertig(b=B, t=T, h=H, gleich=False, dehnbar={'b': [.3, 1.8], 't': [.3, 1.8], 'h': [.4, 2.2]}, hinweis='darf frei gedreht werden')


def schutt(lib, aus):
    M = Mal('gizeh_schutt', lib, aus, name='Bruchsteine', art='typ', atlas=(512, 256, 64), gross=.5, glatt=40., ao_weite=.4)
    U.stoffe(M)
    M.foto('brocken', 'cliff_side', 3., einfarbig=True, streu=True, rau=1.15, hell=.62, farbe=(1.24, 1., .74), var=.16, schmutz=.3, dreck=(.30, .22, .135), streifen=0, kante=.02)
    for st in (0, 1, 2):
        N, r = M.netz('s%d' % st), zufall(31)
        for i in range(46):
            w, d = r.uniform(0, 6.283), abs(r.normal(0, 1.5))
            g = float(np.clip(r.lognormal(-1.55, .55), .09, .75))
            a = (g * r.uniform(1., 1.7), g * r.uniform(.8, 1.2), g * r.uniform(.5, .85))
            q = zufall(100 + i)
            if st == 0 or st == 1 and g > .22 or st == 2 and g > .42:
                U.findling(N, q, 1.35 * d * math.cos(w), d * math.sin(w), -.35 * a[2], *a, mat='brocken')
        M.stufe(st, N, kaefig=(.02, .05, .15)[st])
    M.fertig(b=7., t=5., h=.6, gleich=True, dehnbar={'b': [.4, 1.8]}, hinweis='darf frei gedreht werden')


def rand(lib, aus):
    M = Mal('gizeh_rand', lib, aus, name='Randsteine', art='typ', atlas=(512, 256, 64), gross=.4, glatt=40., ao_weite=.3)
    U.stoffe(M)
    M.foto('brocken', 'cliff_side', 3., einfarbig=True, streu=True, rau=1.15, hell=.66, farbe=(1.20, 1., .77), var=.13, schmutz=.25, dreck=(.30, .22, .135), streifen=0, kante=.02)
    for st in (0, 1, 2):
        N, r = M.netz('r%d' % st), zufall(77)
        for i in range(12):
            g, q = r.uniform(.17, .28), zufall(200 + i)
            if st == 2 and i % 2:
                continue
            U.findling(N, q, -3. + .25 + i * .5 + r.normal(0, .04), r.normal(0, .03), -.3 * g, g * 1.45, g, g * .9, mat='brocken')
        M.stufe(st, N, kaefig=(.02, .05, .15)[st])
    M.fertig(b=6., t=.5, h=.3, gleich=True, dehnbar={'b': [.8, 1.2]}, hinweis='längs x')


ALLE = {'bus': bus, 'kasse': kasse, 'wache': wache, 'stand': stand, 'mauer': mauer, 'lampe': lampe, 'fels': fels, 'schutt': schutt, 'rand': rand}

if __name__ == '__main__':
    a = argumente()
    for w_ in a[2].split(',') if len(a) > 2 else ALLE:
        ALLE[w_](a[0], a[1])
