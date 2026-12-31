# Hamburg, St. Pauli-Landungsbrücken: Abfertigungsgebäude aus Tuffstein (1909) mit Pegelturm, zwei Kuppeltoren, Westpavillon, Rundbau des Alten Elbtunnels, Ponton mit Laufbrücken und Vordächern, Hafenfähren.
# Grundriss aus der Karte, Höhen und Achsen ausgezählt aus der Ansicht von Steinwerder (S/mark/europa/ref/landung/w1, 11,7 Bildpunkte je Meter). x nach Osten, y nach Norden, z = 0 Promenade vor dem Haus. Keine Schriftzüge.
# Aufruf: blender -b --factory-startup -P mark_landungsbruecken.py -- <Texturensammlung> <Ausgabeordner> [landung]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Barock, stoffe_barock, weltpunkt  # noqa: E402
from mark_dresden import stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402
from mark_hafen import rumpf, linie, stab, reling  # noqa: E402

LAT, LON, HOCH = 53.545316, 9.96665, 6.65                         # Kern: wie der Weg der Strecke elbufer auf der Promenade. Vorher 8 (Weg am Turm, dort beginnt sie nicht mehr): Der Läufer lief 1,3 m unter dem Pflaster
WASSER = 3.4                                                       # Höhe der Elbe in der Welt vor dem Haus
ZW = WASSER - HOCH                                                 # Wasserspiegel
ZP = ZW + 1.7                                                      # Deck des Pontons
FU, ZT, YN = -6., 7.8, 45.                                         # Fuß der Mauern, Terrasse, Nordfront
sued = lambda x: 35. - (x - 36.) * .0863                           # Südfront läuft schräg


def nadel(B, l, z0, z1, mat):
    """Prisma über dem Umriss l (gegen den Uhrzeigersinn) ohne Boden"""
    for a, b in zip(l, l[1:] + l[:1]):
        B.q([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mat)
    B.N.flaeche([(*p, z1) for p in l], mat)


def walm(B, x0, y0, x1, y1, z0, z1, k, mat, vor=.6, knick=None):
    """Walmdach, Traufe vor Meter über der Wand, First um k eingezogen; knick = (Einzug, Höhe) für ein Mansarddach"""
    r = lambda d, z: [(x0 + d, y0 + d, z), (x1 - d, y0 + d, z), (x1 - d, y1 - d, z), (x0 + d, y1 - d, z)]
    e = r(-vor, z0)
    B.q(e[::-1], 'stein')
    if knick:
        m = r(*knick)
        for i in range(4):
            j = (i + 1) % 4
            B.q([e[i], e[j], m[j], m[i]], mat)
        e = [(x + (.35 if x > (x0 + x1) / 2 else -.35), y + (.35 if y > (y0 + y1) / 2 else -.35), z - .02) for x, y, z in m]
    if x1 - x0 > y1 - y0:
        f, g = (x0 + k, (y0 + y1) / 2, z1), (x1 - k, (y0 + y1) / 2, z1)
        B.q([e[0], e[1], g, f], mat); B.q([e[2], e[3], f, g], mat); B.q([e[1], e[2], g], mat); B.q([e[3], e[0], f], mat)
    else:
        f, g = ((x0 + x1) / 2, y0 + k, z1), ((x0 + x1) / 2, y1 - k, z1)
        B.q([e[1], e[2], g, f], mat); B.q([e[3], e[0], f, g], mat); B.q([e[0], e[1], f], mat); B.q([e[2], e[3], g], mat)


def fenster(u, z, b, h, bogen='recht', **kw):
    return dict(u=u, z=z, b=b, h=h, bogen=bogen, fuell='glas', sprosse='rahmen', sprossenbreit=.05, tief=.28, fein=4, **kw)


def fassade(B, a, b, z0, z1, fen, mat='quader', fuss=FU):
    """Wand mit Fenstern; in den ferneren Stufen glatte Scheiben davor"""
    st = B.st
    P = B.lage(a, b)
    if st == 0:
        B.N.wand(a, b, fuss, z1, mat, fen, laibung='stein', plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
    else:
        B.q([(*a, fuss), (*b, fuss), (*b, z1), (*a, z1)], mat)
        for f in fen if st == 1 else ():
            w, h = f['b'] / 2, f['h']
            k = [(-w, 0), (w, 0), (w, h)] + ([(w * .6, h + w * .8), (-w * .6, h + w * .8)] if f['bogen'] == 'rund' else []) + [(-w, h)]
            B.q([P(f['u'] + x, f['z'] + z, .05) for x, z in k], 'scheibe')
    return P


def fluegel(B, a, b, n, rund_):
    """Zweigeschossiger Flügel mit Terrasse: n Achsen, oben Rundbogen (Flügel an den Kuppeln) oder Rechteckfenster, dazwischen Säulchen"""
    l, st = math.dist(a, b), B.st
    w, fen = l / n, []
    for i in range(n):
        m = (i + .5) * w
        if st == 1:
            fen += [dict(u=m, z=1.4, b=2.7, h=1.7, bogen='recht'), dict(u=m, z=4.4, b=2.7, h=.75 if rund_ else 1.9, bogen='rund' if rund_ else 'recht')]
            continue
        for d in (-1., 0., 1.):
            fen.append(fenster(m + d * .95, 1.4, .74, 1.7))
            fen.append(fenster(m + d * .95, 4.4, .74, (1.25 if d else 1.65) if rund_ else 1.9, 'rund' if rund_ and not d else 'recht'))
    P = fassade(B, a, b, 0, ZT, fen)
    if st == 2:
        return                                                     # Fenster aus dem Backen von Stufe 0
    for i in range(n):
        m = (i + .5) * w
        if rund_ and st == 0:                                      # Überfangbogen
            k = [(1.62 * math.cos(math.pi * j / 8), 5.15 + 1.62 * math.sin(math.pi * j / 8)) for j in range(9)]
            for (xa, za), (xb, zb) in zip(k, k[1:]):
                f = 1.86 / 1.62
                p = [(xa, za), (xa * f, 5.15 + (za - 5.15) * f), (xb * f, 5.15 + (zb - 5.15) * f), (xb, zb)]
                B.q([P(m + x, z, .14) for x, z in p], 'stein')
                B.q([P(m + xa, za, .14), P(m + xb, zb, .14), P(m + xb, zb, 0), P(m + xa, za, 0)], 'stein')
        klotz(B, P, m - 1.55, m + 1.55, 3.55, 3.85, 0., .12, 'stein')
        klotz(B, P, m - 1.55, m + 1.55, 1.15, 1.35, 0., .14, 'stein')
        if i and not rund_:                                        # Lisene mit Konsole zwischen den Achsen
            klotz(B, P, i * w - .28, i * w + .28, 3.4, 7.05, 0., .22, 'stein')
        elif i and st == 0:
            klotz(B, P, i * w - .22, i * w + .22, 1.6, 3.4, 0., .26, 'stein')
    klotz(B, P, 0, l, 7.05, 7.35, 0., .22, 'stein')
    klotz(B, P, 0, l, 7.35, ZT + .05, 0., .5, 'stein')
    B.balustrade([P(0, 0, .2)[:2], P(l, 0, .2)[:2]], ZT + .05, 1.05, mat='stein')


def tor(B, x0, x1, ys, yn, zo, w, spring, kron, offen=True):
    """Torbau quer durch das Haus: große Flachbogen vorn und hinten, dazwischen die Tonne. w: halbe Breite, kron: Scheitelhöhe"""
    st, m = B.st, (x0 + x1) / 2
    n = (10, 6, 4)[st]
    bo = [(-w, FU if offen else 0.)] + [(-w * math.cos(math.pi * i / n), spring + (kron - spring) * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(w, FU if offen else 0.)]
    ecken = [(x0, ys(x0)), (x1, ys(x1)), (x1, yn), (x0, yn)]
    for a, b in ((ecken[0], ecken[1]), (ecken[2], ecken[3])):
        P, l = B.lage(a, b), math.dist(a, b)
        c = l / 2
        k = [(c + x, z) for x, z in bo]
        B.q([P(0, FU, 0), P(k[0][0], FU, 0), P(k[1][0], k[1][1], 0), P(0, spring, 0)], 'quader')
        B.q([P(k[-1][0], FU, 0), P(l, FU, 0), P(l, spring, 0), P(k[-2][0], k[-2][1], 0)], 'quader')
        h = len(k) // 2
        links = [P(0, spring, 0)] + [P(*q, 0) for q in k[1:h + 1]] + [P(c, zo, 0), P(0, zo, 0)]
        rechts = [P(c, zo, 0)] + [P(*q, 0) for q in k[h:-1]] + [P(l, spring, 0), P(l, zo, 0)]
        B.q(links, 'quader'); B.q(rechts, 'quader')
        if not offen:
            B.q([P(c - w, FU, 0), P(c + w, FU, 0), P(c + w, 0, 0), P(c - w, 0, 0)], 'quader')
        if st < 2:                                                 # Bogenrahmen aus Keilsteinen
            f = 1 + .75 / w
            for (xa, za), (xb, zb) in zip(bo[1:-1], bo[2:-1]):
                g = lambda x, z: (x * f, spring + (z - spring) * (1 + .75 / (kron - spring)))
                p = [(xa, za), (xb, zb), g(xb, zb), g(xa, za)]
                B.q([P(c + x, z, .12) for x, z in p], 'keil')
                if st == 0:
                    B.q([P(c + p[3][0], p[3][1], 0), P(c + p[2][0], p[2][1], 0), P(c + p[2][0], p[2][1], .12), P(c + p[3][0], p[3][1], .12)], 'keil')
    vorn, hinten = ys(m), yn                                       # Tonne
    for (xa, za), (xb, zb) in zip(bo, bo[1:]) if offen else ():
        f = lambda x, z, y: (m + x, y, z)
        B.q([f(xa, za, hinten), f(xb, zb, hinten), f(xb, zb, vorn), f(xa, za, vorn)], 'quader' if xa == xb else 'gewoelbe')
    for a, b in ((ecken[1], ecken[2]), (ecken[3], ecken[0])):
        B.q([(*a, FU), (*b, FU), (*b, zo), (*a, zo)], 'quader')
    B.N.flaeche([(*p, zo) for p in ecken], 'platte')
    return m, bo


def glas(B, P, c, bo, v):
    """Glaswand in einem Bogen, v Meter hinter der Front"""
    k = [(x, z) for x, z in bo]
    B.q([P(c + x, z, v) for x, z in k[::-1]], 'scheibe')
    if B.st == 0:
        w = -bo[0][0]
        for i in range(1, 7):
            x = -w + 2 * w * i / 7
            z = linie([(q[0], q[1]) for q in bo[1:-1]], x)[0]
            klotz(B, P, c + x - .06, c + x + .06, 0, z, v, v + .1, 'eisen', 'uo')
        klotz(B, P, c - w, c + w, 2.7, 2.9, v, v + .1, 'eisen')


def kuppeltor(B, x0, x1):
    st, N = B.st, B.N
    ys = lambda x: sued(x) - 1.
    m, _ = tor(B, x0, x1, ys, YN + 1., 9.4, 5., 3.4, 6.6)
    e = [(x0, ys(x0)), (x1, ys(x1)), (x1, YN + 1.), (x0, YN + 1.)]
    for i in (0, 2):
        a, b = e[i], e[(i + 1) % 4]
        P, l = B.lage(a, b), math.dist(a, b)
        if st < 2:
            klotz(B, P, 0, l, 9.15, 9.4, 0., .25, 'stein')
            for u0, u1, h in ((0, 1.9, 11.), (l - 1.9, l, 11.), (1.9, l - 1.9, 10.3)):
                klotz(B, P, u0, u1, 9.4, h, -.7, 0., 'quader', 'u')
    c = (m, (ys(m) + YN + 1.) / 2)
    n = (32, 14, 6)[st]
    N.dreh([(6.6, 9.4), (6.6, 10.9), (6.9, 11.1), (6.9, 11.35), (6.25, 11.6)] if st == 0 else [(6.6, 9.4), (6.9, 11.3), (6.2, 11.5)] if st == 1 else [(6.6, 9.4), (6.6, 11.3)], 'quader', n=n, mitte=c, zu=False)
    N.dreh([(6.15, 11.5), (6.15, 12.7), (6.4, 12.9), (6.4, 13.1), (5.85, 13.3), (5.6, 15.1), (5.95, 15.25), (5.95, 15.5), (5.3, 15.6)] if st == 0 else [(6.15, 11.5), (6.15, 12.7), (6.4, 13.), (5.85, 13.3), (5.6, 15.1), (5.95, 15.5)] if st == 1 else [(6.15, 11.5), (5.6, 15.5)], 'quader', n=n, mitte=c, zu=False)
    if st < 2:                                                     # kleine und große Fenster der Trommel
        for i in range(24 if st == 0 else 0):
            if i % 3:
                for z0, z1, r0, r1, h in ((11.75, 12.5, 6.19, 6.19, .32), (13.45, 14.95, 5.86, 5.66, .40)):
                    w = math.tau * i / 24 - .13
                    f = lambda r, s, z: (c[0] + r * math.cos(w) - s * math.sin(w), c[1] + r * math.sin(w) + s * math.cos(w), z)
                    B.q([f(r0, -h, z0), f(r0, h, z0), f(r1, h, z1), f(r1, -h, z1)], 'scheibe')
        for i in range(8):
            w = math.tau * i / 8 - .13
            f = lambda r, s, z: (c[0] + r * math.cos(w) - s * math.sin(w), c[1] + r * math.sin(w) + s * math.cos(w), z)
            for r0, r1, z0, z1, h in ((6.55, 6.55, 11.4, 12.9, .5), (6.1, 5.85, 13.1, 15.3, .32)):
                B.q([f(r0, -h, z0), f(r0, h, z0), f(r1, h, z1), f(r1, -h, z1)], 'stein')
                B.q([f(r0, h, z0), f(r0 - .6, h, z0), f(r1 - .6, h, z1), f(r1, h, z1)], 'stein')
                B.q([f(r0 - .6, -h, z0), f(r0, -h, z0), f(r1, -h, z1), f(r1 - .6, -h, z1)], 'stein')
                B.q([f(r1, -h, z1), f(r1, h, z1), f(r1 - .6, h, z1), f(r1 - .6, -h, z1)], 'stein')
    k = (8, 4, 2)[st]
    N.dreh(([(5.7, 15.45), (5.7, 15.65)] if st < 2 else []) + [(5.35 * math.cos(math.pi / 2 * i / k), 15.65 + 3.1 * math.sin(math.pi / 2 * i / k)) for i in range(k)] + [(0, 18.8)], 'gruen', n=n, mitte=c, zu=False)


def giebeltor(B, x0, x1):
    """Torbau zwischen zwei Pfeilern, darüber der runde Giebel"""
    st = B.st
    ys = lambda x: sued(x) - .6
    m, bo = tor(B, x0 + 1.6, x1 - 1.6, ys, YN + .6, 8.4, 3.95, 3.0, 6.7, offen=False)
    for s, y in ((1, 0), (-1, 1)):
        a, b = ((x0 + 1.6, ys(x0 + 1.6)), (x1 - 1.6, ys(x1 - 1.6))) if s > 0 else ((x1 - 1.6, YN + .6), (x0 + 1.6, YN + .6))
        P, l = B.lage(a, b), math.dist(a, b)
        glas(B, P, l / 2, bo, -.9 if st == 0 else .04)
        if st == 0:                                                # Laibung vor der Glaswand
            for (xa, za), (xb, zb) in zip(bo, bo[1:]):
                B.q([P(l / 2 + xa, za, -.9), P(l / 2 + xb, zb, -.9), P(l / 2 + xb, zb, 0), P(l / 2 + xa, za, 0)], 'stein')
        n = (8, 5, 2)[st]
        g = [(l * i / n, 8.4 + 2.0 * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
        B.q([P(u, z, 0) for u, z in g][::-1], 'quader')
        B.q([P(u, z, -.8) for u, z in g], 'quader')
        for (ua, za), (ub, zb) in zip(g, g[1:]):                   # Abdeckung aus grünem Kupfer
            B.q([P(ua, za - .32, .18), P(ub, zb - .32, .18), P(ub, zb, .18), P(ua, za, .18)], 'gruen')
            B.q([P(ua, za, .18), P(ub, zb, .18), P(ub, zb, -.9), P(ua, za, -.9)], 'gruen')
        for u0, u1 in ((-1.6, 0.), (l, l + 1.6)):
            klotz(B, P, u0, u1, FU, 12.6, -1.6, .5, 'quader', 'uo' if st < 2 else 'u')
            if st < 2:
                klotz(B, P, u0 - .14, u1 + .14, 12.6, 12.9, -1.75, .64, 'stein', '')
                klotz(B, P, u0 + .1, u1 - .1, 12.9, 13.5, -1.5, .4, 'quader', 'u')
                klotz(B, P, u0 - .02, u1 + .02, 13.5, 13.75, -1.62, .52, 'stein', '')


def glashaus(B, x0, x1):
    """Der braune Glasbau zwischen den Kuppeln (siebziger Jahre)"""
    st = B.st
    for a, b in (((x0, sued(x0) - .4), (x1, sued(x1) - .4)), ((x1, YN + .4), (x0, YN + .4))):
        P, l = B.lage(a, b), math.dist(a, b)
        B.q([P(0, FU, 0), P(l, FU, 0), P(l, 1.6, 0), P(0, 1.6, 0)], 'braun')
        for z0, z1, m in ((1.6, 3.1, 'scheibe'), (3.1, 4.6, 'braun'), (4.6, 6.3, 'scheibe'), (6.3, 7.8, 'braun'), (7.8, 9.4, 'scheibe'), (9.4, 11., 'braun')) if st < 2 else ((1.6, 11., 'braun'),):
            B.q([P(0, z0, 0), P(l, z0, 0), P(l, z1, 0), P(0, z1, 0)], m)
        n = 28 if st == 0 else 0
        for i in range(n + 1 if n else 0):
            u = l * i / n
            klotz(B, P, u - .07, u + .07, 1.6, 11., 0., .28, 'braun', 'uo')
        if st < 2:
            for z in (3.0, 6.2, 9.3, 10.9):
                klotz(B, P, 0, l, z, z + .14, 0., .3, 'braun')
    r = [(x0, sued(x0) - .4), (x1, sued(x1) - .4), (x1, YN + .4), (x0, YN + .4)]
    B.N.flaeche([(*p, 11.) for p in r], 'platte')
    y0 = sued(x0) + 3.2                                            # zurückgesetztes Dachgeschoss mit heller Kante
    klotz_ = lambda *k: B.N.quader(*k, ohne='u')
    klotz_(x0 + 3.5, y0, 11., x1 - 2.5, YN - 2., 12.6, 'scheibe')
    klotz_(x0 + 3., y0 - .5, 12.6, x1 - 2., YN - 1.5, 14.1, 'segel')


def pavillon(B, x0, x1):
    """Westpavillon über Brücke 6: Tor, Obergeschoss, grünes Mansarddach, Türmchen mit Radarbalken"""
    st, N = B.st, B.N
    ys = lambda x: 34.4
    m, _ = tor(B, x0, x1, ys, YN + 1., 11., 5.2, 3., 6.5)
    for (a, b) in (((x0, 34.4), (x1, 34.4)), ((x1, YN + 1.), (x0, YN + 1.)), ((x1, 34.4), (x1, YN + 1.)), ((x0, YN + 1.), (x0, 34.4))):
        P, l = B.lage(a, b), math.dist(a, b)
        for u in ((2.9, 6.8, 10.2, 11.3, 12.4, 13.5) if l > 13 else (2.5, 3.8, 7.2, 8.5)) if st < 2 else ():
            b_ = 1.1 if u == 2.9 and l > 13 else .40
            B.q([P(u - b_ - .14, 8.2, .05), P(u + b_ + .14, 8.2, .05), P(u + b_ + .14, 10.35, .05), P(u - b_ - .14, 10.35, .05)], 'rahmen')
            for z0, z1 in ((8.35, 9.2), (9.3, 10.2)) if st == 0 else ((8.35, 10.2),):
                for d0, d1 in ((-b_, -.03), (.03, b_)) if st == 0 else ((-b_, b_),):
                    B.q([P(u + d0, z0, .08), P(u + d1, z0, .08), P(u + d1, z1, .08), P(u + d0, z1, .08)], 'scheibe')
        if st < 2:
            klotz(B, P, 0, l, 10.6, 11., 0., .45, 'stein')
            for u in ((3.6, 10.5) if l > 13 else (5.5,)):          # Gauben
                w = 1.6 if u > 9 else 1.05
                klotz(B, P, u - w, u + w, 11.9, 13.7, -1.6, -.25, 'gruen', 'u')
                B.q([P(u - w + .15, 12.1, -.22), P(u + w - .15, 12.1, -.22), P(u + w - .15, 13.5, -.22), P(u - w + .15, 13.5, -.22)], 'rahmen')
                k = 4 if u > 9 else 3
                for i in range(k):
                    q = (2 * w - .5) / k
                    x = u - w + .3 + q * i
                    B.q([P(x, 12.2, -.19), P(x + q - .1, 12.2, -.19), P(x + q - .1, 13.4, -.19), P(x, 13.4, -.19)], 'scheibe')
    walm(B, x0, 34.4, x1, YN + 1., 11., 19., 5.6, 'gruen', knick=(1.1, 14.3))
    c = (x0 + 2.2, YN + .2)
    N.quader(c[0] - 2.1, c[1] - 2.1, FU, c[0] + 2.1, c[1] + 2.1, 19.2, 'quader', ohne='u')
    n = (16, 10, 6)[st]
    if st < 2:
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            P = B.lage((c[0] + a[0] * 2.1, c[1] + a[1] * 2.1), (c[0] + b[0] * 2.1, c[1] + b[1] * 2.1))
            B.q([P(1.1, 15.6, .04), P(3.1, 15.6, .04), P(3.1, 17.8, .04), P(1.1, 17.8, .04)], 'scheibe')
            for u in (1.0, 1.75, 2.45, 3.2):
                klotz(B, P, u - .15, u + .15, 15.5, 17.9, 0., .2, 'stein')
            klotz(B, P, .9, 3.3, 17.9, 18.3, 0., .25, 'stein')
            for u in (.42, 3.78):
                klotz(B, P, u - .42, u + .42, 14.6, 19.6, 0., .16, 'quader')
    N.dreh([(1.95, 19.2), (1.65, 20.6), (1.55, 21.), (1.55, 21.9), (1.75, 22.), (1.75, 22.2)] if st < 2 else [(1.95, 19.2), (1.6, 22.2)], 'quader', n=n, mitte=c, zu=False)
    N.dreh([(1.7, 22.2), (1.62, 23.), (1.3, 24.1), (.75, 24.8), (0, 25.)] if st < 2 else [(1.75, 22.2), (1.3, 24.1), (0, 25.)], 'gruen', n=n, mitte=c, zu=False)
    N.quader(c[0] - .2, c[1] - .2, 24.9, c[0] + .2, c[1] + .2, 25.4, 'weiss', ohne='u')
    N.quader(c[0] - 3.2, c[1] - .25, 25.4, c[0] + 3.2, c[1] + .25, 25.8, 'weiss')


def ostblock(B, x0, x1):
    """Eckbau an Brücke 3 mit Walmdach, offene Arkade nach Osten; auf der Terrasse daneben der flache Glaspavillon"""
    st = B.st
    y0, y1 = 19.4, 40.
    r = [(x0, y0), (x1, y0), (x1 + 1.2, y1), (x0, y1)]
    for i, (a, b) in enumerate(zip(r, r[1:] + r[:1])):
        P, l = B.lage(a, b), math.dist(a, b)
        n = {0: 1, 1: 4}.get(i, 0)
        w = l / n if n else 0
        if st == 0 and n:
            fen = [dict(u=(j + .5) * w, z=0., b=3.5 if n > 1 else 4.6, h=2.6, bogen='rund', fuell='dunkel', tief=1.6, fein=6) for j in range(n)]
            fassade(B, a, b, 0, 11.3, fen)
        else:
            B.q([(*a, FU), (*b, FU), (*b, 11.3), (*a, 11.3)], 'quader')
            for j in range(n):
                B.bogenloch(P, (j + .5) * w, 0., 1.75 if n > 1 else 2.7, 2.6, rahmen=.5)
        if st == 2:
            B.q([P(.8, 8.7, .05), P(l - .8, 8.7, .05), P(l - .8, 10.8, .05), P(.8, 10.8, .05)], 'scheibe')
            continue
        klotz(B, P, 0, l, 6.9, 7.2, 0., .25, 'stein')
        klotz(B, P, 0, l, 8.2, 8.45, 0., .22, 'stein')
        klotz(B, P, 0, l, 11., 11.35, 0., .4, 'stein')
        k = 3 if l < 14 else 5
        for j in range(k):
            u, h = (j + .5) * l / k, l / k * .37
            B.q([P(u - h, 8.65, .05), P(u + h, 8.65, .05), P(u + h, 10.8, .05), P(u - h, 10.8, .05)], 'rahmen')
            m = max(2, round(h * 2 / .75))
            for e in range(m):
                p, q = u - h + .08 + (2 * h - .08) * e / m, u - h + (2 * h - .08) * (e + 1) / m
                for z0, z1 in ((8.75, 9.7), (9.8, 10.7)) if st == 0 else ((8.75, 10.7),):
                    B.q([P(p, z0, .08), P(q, z0, .08), P(q, z1, .08), P(p, z1, .08)], 'scheibe')
    walm(B, x0 - 3., y0, x1 + .6, y1, 11.3, 16.6, 4.6, 'dachbraun', .9, knick=(1.9, 13.1))
    B.N.quader(x0 + 1., 24., 13., x0 + 2.1, 25.2, 18., 'quader', ohne='u')
    B.N.quader(x0 + .85, 23.85, 18., x0 + 2.25, 25.35, 18.35, 'stein')
    B.N.quader(x0 - 14., 25., ZT, x0, 37., 10.6, 'scheibe', ohne='ue')
    B.N.quader(x0 - 15.2, 23.8, 10.6, x0, 38.2, 11.1, 'dachbraun', ohne='e')


def pegelturm(B, c):
    """Uhr- und Pegelturm: geböschter Fuß, Drillingsfenster, vier Uhren, Kranz auf Konsolen, runde Laterne mit grüner Haube"""
    st, N = B.st, B.N
    ring = lambda h, z: [(c[0] - h, c[1] - h, z), (c[0] + h, c[1] - h, z), (c[0] + h, c[1] + h, z), (c[0] - h, c[1] + h, z)]
    stufen_ = [(3.6, FU), (3.45, 1.5), (3.3, 6.6), (3.2, 7.4), (3.05, 12.6), (3.0, 21.), (3.0, 23.7)] if st < 2 else [(3.6, FU), (3.2, 7.4), (3.0, 23.7)]
    halb = lambda z: linie([(b, a) for a, b in stufen_], z)[0]
    for (h0, z0), (h1, z1) in zip(stufen_, stufen_[1:]):
        a, b = ring(h0, z0), ring(h1, z1)
        for i in range(4):
            j = (i + 1) % 4
            B.q([a[i], a[j], b[j], b[i]], 'quader')
    k0, k1 = 3.0, 3.45
    for i in range(4):
        a, b, d, e = ring(k0, 23.7), ring(k1, 24.4), ring(k1, 25.9), ring(k1 - .35, 25.9)
        j = (i + 1) % 4
        B.q([a[i], a[j], b[j], b[i]], 'stein')
        B.q([b[i], b[j], d[j], d[i]], 'quader')
        if st == 2:
            continue
        B.q([d[i], d[j], e[j], e[i]], 'stein')
        f = ring(k1 - .35, 24.8)
        B.q([f[j], f[i], e[i], e[j]], 'quader')
    B.q(ring(k1 - .35, 24.8) if st < 2 else ring(k1, 25.9), 'platte')
    if st < 2:
        for i in range(4):
            j = (i + 1) % 4
            g = ring(3.0, 0.)
            P = B.lage(g[i][:2], g[j][:2])
            klotz(B, P, -.45, 6.45, 24.35, 24.6, .4, .62, 'stein')  # helles Band am Kranz
            for u in (.15, 5.85):                                  # Eckkonsolen neben der Uhr
                klotz(B, P, u - .45, u + .45, 20.6, 23.9, 0., .42, 'quader')
                klotz(B, P, u - .3, u + .3, 25.9, 26.5, -.35, .4, 'stein')
            r, z = 1.42, 21.9
            n = 24 if st == 0 else 10
            rg = lambda q, v: [P(3. + q * math.cos(math.tau * o / n), z + q * math.sin(math.tau * o / n), v) for o in range(n)]
            B.q(rg(r * 1.12, .10), 'stein')
            B.q(rg(r, .14), 'weiss')
            if st == 0:
                def strich(w, li, la, br, v=.17):
                    co, si = math.cos(w), math.sin(w)
                    B.q([P(3. + (l * co - q * si) * r, z + (l * si + q * co) * r, v) for l, q in ((li, -br), (la, -br), (la, br), (li, br))], 'eisen')
                for o in range(12):
                    strich(math.pi / 6 * o, .68, .92, .045 if o % 3 else .07)
                strich(math.radians(125), -.12, .55, .05, .19)
                strich(math.radians(20), -.12, .82, .035, .21)
            hz = lambda zz: halb(zz) - 3.0
            B.q([P(2.75, 17.6, hz(17.6) + .05), P(3.25, 17.6, hz(17.6) + .05), P(3.25, 19., .05 + hz(19.)), P(2.75, 19., .05 + hz(19.))], 'dunkel')
            B.q([P(2.2, 13.6, hz(13.6) + .05), P(3.8, 13.6, hz(13.6) + .05), P(3.8, 15.9, hz(15.9) + .05), P(2.2, 15.9, hz(15.9) + .05)], 'scheibe')  # Pegelanzeige
            for u in (2.05, 3.95):
                klotz(B, P, u - .14, u + .14, 13.4, 16.1, 0., hz(13.6) + .14, 'stein')
            klotz(B, P, 1.9, 4.1, 16.1, 16.4, 0., hz(16.) + .2, 'stein')
            for u in (1.75, 3., 4.25):                             # Drillingsfenster mit Säulchen
                B.q([P(u - .38, 8.6, hz(8.6) + .06), P(u + .38, 8.6, hz(8.6) + .06), P(u + .38, 10.7, hz(10.7) + .06), P(u - .38, 10.7, hz(10.7) + .06)], 'dunkel')
            for u in (1.12, 2.37, 3.62, 4.87):
                klotz(B, P, u - .2, u + .2, 8.4, 10.9, 0., hz(8.4) + .22, 'stein')
            klotz(B, P, .9, 5.1, 10.9, 11.2, 0., hz(10.9) + .28, 'stein')
            klotz(B, P, .9, 5.1, 8.1, 8.4, 0., hz(8.2) + .30, 'stein')
            if i == 2:                                             # Tür zur Straße
                v = hz(0.)
                for u0, u1, z0, z1, d in ((2.05, 2.3, -1., 2.45, .10), (3.7, 3.95, -1., 2.45, .10), (1.95, 4.05, 2.45, 2.8, .16)):
                    klotz(B, P, u0, u1, z0, z1, 0., v + d, 'stein')
                klotz(B, P, 2.3, 3.7, -1., 2.45, 0., v + .03, 'holztuer', 'uo')
                klotz(B, P, 2.96, 3.04, 0., 2.45, 0., v + .055, 'dunkel', 'uo')
                for z in (.25, 1.2):
                    for u in (2.4, 3.12):
                        klotz(B, P, u, u + .48, z, z + (.75 if z < 1 else 1.05), 0., v + .05, 'holztuer', 'u')
            for u in (.6, 5.4) if i < 2 else ():                   # Vorlagen mit Halbsäulen am Fuß, nicht zum Weg hin
                klotz(B, P, u - .62, u + .62, FU, 2.6, 0., 1.45, 'quader', 'u')
                klotz(B, P, u - .42, u + .42, 2.6, 5.9, 0., 1.15, 'stein', 'u')
                if st:
                    continue
                klotz(B, P, u - .60, u + .60, 5.9, 6.5, 0., 1.30, 'stein', '')
            o = [P(3. + .62 * math.cos(math.tau * q / 10), 4.2 + 1.05 * math.sin(math.tau * q / 10), hz(5.2) + .22) for q in range(10)]
            B.q(o, 'scheibe')
    n = (20, 12, 6)[st]
    N.dreh([(2.35, 24.8), (2.35, 26.1), (2.15, 26.2), (2.15, 28.2), (2.45, 28.4), (2.45, 28.75)], 'quader', n=n, mitte=c, zu=False)
    if st < 2:
        for i in range(8):
            w = math.tau * (i + .5) / 8
            f = lambda r, s, z: (c[0] + r * math.cos(w) - s * math.sin(w), c[1] + r * math.sin(w) + s * math.cos(w), z)
            B.q([f(2.17, -.42, 26.4), f(2.17, .42, 26.4), f(2.17, .42, 28.), f(2.17, -.42, 28.)], 'dunkel')
            w += math.pi / 8
            N.quader(c[0] + 2.0, c[1] - .24, 26.1, c[0] + 2.42, c[1] + .24, 28.4, 'stein', ohne='uow', dreh=math.degrees(w), um=c)
    N.dreh([(2.62, 28.7), (2.62, 28.9), (2.25, 29.4), (1.8, 30.6), (1.15, 32.0), (.5, 33.0), (.28, 33.3), (.5, 33.7), (.42, 34.1), (0, 34.25)] if st < 2 else [(2.62, 28.7), (1.8, 30.6), (0, 34.)], 'gruen', n=n, mitte=c, zu=False)


def tunnel(B, c):
    """Eingangsbau des Alten Elbtunnels: Rundbau mit hohen Fenstern, drei Portalbauten, braune Kuppel"""
    st, N = B.st, B.N
    n = (48, 24, 10)[st]
    N.dreh([(12.9, FU), (12.9, 11.2)], 'quader', n=n, mitte=c, zu=False)
    if st < 2:
        N.dreh([(13., 11.), (13.6, 11.35), (13.6, 11.75), (12.7, 11.9)], 'stein', n=n, mitte=c, zu=False)
    for i in range(16):
        w = math.tau * (i + .5) / 16 + math.pi / 16
        g = lambda r, s, z, v=w: (c[0] + r * math.cos(v) - s * math.sin(v), c[1] + r * math.sin(v) + s * math.cos(v), z)
        if st < 2:
            v0 = 12.98
            B.q([g(v0, -1.45, .3), g(v0, 1.45, .3), g(v0, 1.45, 9.9), g(v0, -1.45, 9.9)], 'stein')
            B.q([g(v0 + .04, -1.05, .5), g(v0 + .04, 1.05, .5), g(v0 + .04, 1.05, 9.3), g(v0 + .04, -1.05, 9.3)], 'scheibe')
            if st == 0:
                for s in (-.55, 0., .55):
                    B.q([g(v0 + .08, s - .035, .5), g(v0 + .08, s + .035, .5), g(v0 + .08, s + .035, 9.3), g(v0 + .08, s - .035, 9.3)], 'rahmen')
                for z in (2.6, 4.8, 7.):
                    B.q([g(v0 + .09, -1.05, z), g(v0 + .09, 1.05, z), g(v0 + .09, 1.05, z + .12), g(v0 + .09, -1.05, z + .12)], 'rahmen')
            v = w + math.pi / 16                                   # breite Lisenen aus Bossensteinen
            r0, r1 = 12.6, 13.35
            h = 1.0
            B.q([g(r1, -h, FU, v), g(r1, h, FU, v), g(r1, h, 11.1, v), g(r1, -h, 11.1, v)], 'quader')
            if st:
                continue
            B.q([g(r1, h, FU, v), g(r0, h, FU, v), g(r0, h, 11.1, v), g(r1, h, 11.1, v)], 'quader')
            B.q([g(r0, -h, FU, v), g(r1, -h, FU, v), g(r1, -h, 11.1, v), g(r0, -h, 11.1, v)], 'quader')
    k = (9, 5, 2)[st]
    N.dreh([(13.8, 11.7), (13.8, 11.9), (12.6, 13.4), (11.9, 15.1), (12.15, 15.3), (12.15, 15.55)] if st == 0 else [(13.8, 11.7), (12.6, 13.4), (11.8, 15.5)], 'dachbraun', n=n, mitte=c, zu=False)
    N.dreh([(11.8, 15.5)] + [(11.8 * math.cos(math.pi / 2 * (i / k) ** .95), 15.6 + 6.1 * math.sin(math.pi / 2 * (i / k) ** .95)) for i in range(1, k)] + [(0, 21.8)], 'dachbraun', n=n, mitte=c, zu=False)
    if st < 2:                                                     # runde Fenster im Dachsaum
        for i in range(16):
            w = math.tau * i / 16 + math.pi / 16
            g = lambda s, z: (c[0] + (13. - (z - 12.4) * .42) * math.cos(w) - s * math.sin(w), c[1] + (13. - (z - 12.4) * .42) * math.sin(w) + s * math.cos(w), z)
            e = 10 if st == 0 else 6
            B.q([g(.95 * math.cos(math.tau * o / e), 13.6 + .95 * math.sin(math.tau * o / e)) for o in range(e)], 'scheibe')
    for w in (0, 90, 180):                                         # Portalbauten Ost, Nord, West mit Giebel
        co, si = math.cos(math.radians(w)), math.sin(math.radians(w))
        g = lambda x, y, z: (c[0] + x * co - y * si, c[1] + x * si + y * co, z)
        x0, x1, h = 11., 16.6, 6.2
        B.q([g(x1, -h, FU), g(x1, h, FU), g(x1, h, 11.), g(x1, 0, 13.6), g(x1, -h, 11.)], 'quader')
        B.q([g(x1, h, FU), g(x0, h, FU), g(x0, h, 11.), g(x1, h, 11.)], 'quader')
        B.q([g(x0, -h, FU), g(x1, -h, FU), g(x1, -h, 11.), g(x0, -h, 11.)], 'quader')
        for s in (-1, 1):
            f = [g(x1 + .6, s * (h + .5), 10.95), g(x1 + .6, 0, 14.), g(x0, 0, 14.), g(x0, s * (h + .5), 10.95)]
            B.q(f if s < 0 else f[::-1], 'dachbraun')
            if st < 2:
                f = [g(x1 + .55, s * (h + .5), 10.5), g(x1 + .55, 0, 13.55), g(x1 + .55, 0, 14.), g(x1 + .55, s * (h + .5), 10.95)]
                B.q(f[::-1] if s > 0 else f, 'stein')
        e = 8 if st == 0 else 4
        B.q([g(x1 + .06, -3.2, FU), g(x1 + .06, 3.2, FU)] + [g(x1 + .06, 3.2 * math.cos(math.pi * o / e), 2.6 + 2.6 * math.sin(math.pi * o / e)) for o in range(e + 1)], 'dunkel')
        if st < 2:
            for s in (-4.6, 4.6):
                B.q([g(x1 + .05, s - .7, 2.), g(x1 + .05, s + .7, 2.), g(x1 + .05, s + .7, 9.), g(x1 + .05, s - .7, 9.)], 'scheibe')


# Kante der Promenade über dem Wasser, von West nach Ost
KAI = [(-60., 40.), (-19., 38.), (-3.6, 35.13), (3.4, 33.83), (24., 30.), (60., 25.6), (100., 21.), (150., 15.6), (207., 11.2), (222., 10.6)]
PONTON = [(-120., 20.), (-39., 13.), (2., 10.), (5., 9.), (119., 0.), (124., -1.), (225., -9.), (238., -10.)]        # Landseite
FRONT = [(-120., 4.), (-23., -6.), (26., -10.), (88., -16.), (144., -21.), (176., -23.), (211., -27.), (238., -28.)]  # Wasserseite
BRUECKEN = [((214., 12.5), (212.6, -9.)), ((147.4, 16.2), (145., -3.)), ((97.6, 21.6), (96., 1.6)), ((28., 30.2), (27., 7.5)), ((-19., 38.6), (-22., 11.6))]


def promenade(B):
    """Fußweg vor dem Haus mit Flutschutzmauer aus Beton, Pfosten und Geländer"""
    st = B.st
    haus = [(-60., 48.), (-19., 48.), (24., 34.4), (60., 33.), (100., 29.5), (150., 25.2), (207., 20.3), (222., 19.4)]
    for a, b in ((KAI[-1], haus[-1]), (haus[0], KAI[0])):          # Stirnseiten der Promenade
        B.q([(*a, ZW - 1.5), (*b, ZW - 1.5), (*b, 0.), (*a, 0.)], 'beton')
    haus[2:2] = [(-3.6, 43.13), (3.4, 40.92)]                      # wie KAI: dort geht die Strecke durch
    for i, (a, b) in enumerate(zip(KAI, KAI[1:])):
        B.q([(*a, 0.), (*b, 0.), (*haus[i + 1], 0.), (*haus[i], 0.)], 'pflaster')
        if i == 2:                                                  # Kern: offenes Tor in der Flutschutzmauer
            B.q([(*a, ZW - 1.5), (*b, ZW - 1.5), (*b, 0.), (*a, 0.)], 'beton')
            for (p, s) in ((a, 1), (b, -1)):
                q = (p[0] + .073 * 1., p[1] + .393)
                B.q([(*p, 0.), (*q, 0.), (*q, .9), (*p, .9)][::s], 'beton')
            continue
        P, l = B.lage(a, b), math.dist(a, b)
        B.q([P(0, ZW - 1.5, 0), P(l, ZW - 1.5, 0), P(l, .9, 0), P(0, .9, 0)], 'beton')
        if st == 2:
            continue
        B.q([P(l, 0, -.4), P(0, 0, -.4), P(0, .9, -.4), P(l, .9, -.4)], 'beton')
        B.q([P(0, .9, 0), P(l, .9, 0), P(l, .9, -.4), P(0, .9, -.4)], 'beton')
        if st < 2:
            n = max(1, round(l / (4. if st == 0 else 8.)))
            for k in range(n):
                u = (k + .5) * l / n
                klotz(B, P, u - .14, u + .14, -2.4, 1.05, 0., .28, 'stahl', 'u')
            if st == 1:                                            # Orte 4: ein Gitterband statt einzelner Pfosten, vier Dreiecke je Stück
                klotz(B, P, 0, l, 1.27, 1.33, -.23, -.17, 'stahl')
                B.q([P(0, .9, -.2), P(l, .9, -.2), P(l, 1.27, -.2), P(0, 1.27, -.2)], 'gitter', [(0, 0), (l, 0), (l, 1), (0, 1)])
            else:
                klotz(B, P, 0, l, 1.25, 1.33, -.24, -.16, 'stahl')
                for k in range(n * 2):
                    u = (k + .5) * l / n / 2
                    klotz(B, P, u - .03, u + .03, .9, 1.25, -.23, -.17, 'stahl', 'uo')


def pontons(B):
    """Schwimmende Anlage: Deck, dunkle Bordkante, Ladenzeile mit langem hellem Dach"""
    st, N = B.st, B.N
    land = lambda x: linie(PONTON, x)[0]
    front = lambda x: linie(FRONT, x)[0]
    xs = sorted({p[0] for p in PONTON + FRONT})
    xs = xs if st < 2 else [xs[0], 26., 124., xs[-1]]
    for a, b in zip(xs, xs[1:]):
        fa, fb, la, lb = front(a), front(b), land(a), land(b)
        B.q([(a, fa, ZP), (b, fb, ZP), (b, lb, ZP), (a, la, ZP)], 'planken')
        B.q([(a, fa, ZW - .6), (b, fb, ZW - .6), (b, fb, ZP), (a, fa, ZP)], 'teer')
        B.q([(b, lb, ZW - .6), (a, la, ZW - .6), (a, la, ZP), (b, lb, ZP)], 'teer')
    for x, s in ((xs[0], 1), (xs[-1], -1)):
        B.q([(x, land(x), ZW - .6), (x, front(x), ZW - .6), (x, front(x), ZP), (x, land(x), ZP)][::s], 'teer')
    # Ladenzeilen zwischen den Brücken: Glas und Läden im Schatten, Dach mit heller Kante
    # Kern: Lücke bei x = -0,7, dort läuft die Strecke elbufer über den Ponton
    for x0, x1 in ((-112., -32.), (-12., -4.), (2.6, 17.), (37., 86.), (106., 135.), (155., 202.)):
        n = max(1, round((x1 - x0) / 26.)) if st < 2 else 1
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n + .25, x0 + (x1 - x0) * (i + 1) / n - .25
            p = lambda x, t: (x, land(x) + (front(x) - land(x)) * t)
            for r, z0, z1, m in (([p(a, .42), p(b, .42), p(b, .10), p(a, .10)], ZP, ZP + 2.9, 'laden'), ([p(a, .70), p(b, .70), p(b, .03), p(a, .03)], ZP + 2.9, ZP + 3.35, 'segel')):
                for q, w in zip(r, r[1:] + r[:1]):
                    B.q([(*q, z0), (*w, z0), (*w, z1), (*q, z1)], m)
                N.flaeche([(*q, z1) for q in r], 'blech')
                if z0 > ZP + 1:
                    N.flaeche([(*q, z0) for q in r[::-1]], 'segel')
            if st == 0:                                            # Stützen vorn, Bänder in den Schaufenstern
                k = max(2, round((b - a) / 5.))
                for j in range(k + 1):
                    x = a + .3 + (b - a - .6) * j / k
                    stab(B, (*p(x, .66), ZP), (*p(x, .66), ZP + 2.95), .09, .09, 'stahl', 5)
                P, l = B.lage(p(a, .42), p(b, .42)), math.dist(p(a, .42), p(b, .42))
                for j in range(round(l / 3.)):
                    u = (j + .5) * l / round(l / 3.)
                    B.q([P(u - 1.25, ZP + .5, .04), P(u + 1.25, ZP + .5, .04), P(u + 1.25, ZP + 2.3, .04), P(u - 1.25, ZP + 2.3, .04)], ('scheibe', 'warm', 'scheibe', 'rotstoff')[(j * 7 + i) % 4])
                for j in range(round((b - a) / 7.)):               # Sonnenschirme vor den Lokalen
                    x = a + 3. + j * 7.
                    c = p(x, .84)
                    if x < b - 1.:
                        stab(B, (*c, ZP), (*c, ZP + 2.3), .04, .04, 'stahl', 3)
                        N.dreh([(1.5, ZP + 2.15), (0, ZP + 2.85)], ('rotstoff', 'segel')[i % 2], n=8, mitte=c, zu=False)
    if st < 2:                                                     # Dalben aus rostigem Stahl
        for x in (-60., 18., 66., 118., 174., 232.):
            y = land(x) + .7
            N.quader(x - 1.1, y - .5, ZW - 1.5, x - .3, y + .5, ZP + 6.2, 'rost', ohne='u')
            N.quader(x + .3, y - .5, ZW - 1.5, x + 1.1, y + .5, ZP + 6.2, 'rost', ohne='u')


def bruecke(B, a, b):
    """Laufbrücke als Fachwerk mit hellem Dach, von der Promenade zum Ponton; am unteren Ende das trapezförmige Glasdach auf zwei Betonpfeilern"""
    st = B.st
    P, l = B.lage(a, b), math.dist(a, b)
    za, zb, w, h = .1, ZP + .9, 2.6, 3.5
    Z = lambda u: za + (zb - za) * u / l
    f = lambda u, v, dz=0.: P(u, Z(u) + dz, v)
    B.q([f(0, w), f(l, w), f(l, -w), f(0, -w)], 'planken')
    B.q([f(0, -w, -.5), f(l, -w, -.5), f(l, w, -.5), f(0, w, -.5)], 'stahl')
    B.q([f(-.6, w + .5, h), f(l + .6, w + .5, h), f(l + .6, -w - .5, h), f(-.6, -w - .5, h)], 'blech')
    B.q([f(-.6, -w - .5, h - .22), f(l + .6, -w - .5, h - .22), f(l + .6, w + .5, h - .22), f(-.6, w + .5, h - .22)], 'segel')
    for s in (-1, 1):
        for z0, z1, v in ((-.5, .1, w + .02), (h - .24, h + .02, w + .5)):
            k = [f(0, s * v, z0), f(l, s * v, z0), f(l, s * v, z1), f(0, s * v, z1)]
            B.q(k if s > 0 else k[::-1], 'stahl' if z0 < 0 else 'segel')
        if st < 2:                                                  # Orte 4: Das Fachwerk beginnt hinter der Flutschutzmauer. Vorher stachen seine Enden aus dem Pflaster
            n, u0 = (8 if st == 0 else 5), 2.2
            stab(B, f(u0, s * w, 0.), f(u0, s * w, h - .1), .13, .13, 'stahl', 4 if st == 0 else 3)
            for i in range(n):
                u, v_, m = u0 + (l - u0) * i / n, u0 + (l - u0) * (i + 1) / n, u0 + (l - u0) * (i + .5) / n
                stab(B, f(u, s * w, 0.), f(m, s * w, h - .2), .11, .11, 'stahl', 4 if st == 0 else 3)
                stab(B, f(m, s * w, h - .2), f(v_, s * w, 0.), .11, .11, 'stahl', 4 if st == 0 else 3)
            stab(B, f(0, s * w, 1.05), f(l, s * w, 1.05), .05, .05, 'stahl', 4 if st == 0 else 3)
            k = [f(0, s * (w - .05), .15), f(l, s * (w - .05), .15), f(l, s * (w - .05), .95), f(0, s * (w - .05), .95)]
            B.q(k, 'gitter', [(0, 0), (l, 0), (l, 1), (0, 1)])
            B.N.quader(a[0] + s * (w + .55) - .5, a[1] - .2, -1.3, a[0] + s * (w + .55) + .5, a[1] + .8, 2.1, 'beton', ohne='u')      # Pfeiler am Brückenkopf
    # Glasdach: Trapez, zur Wasserseite ansteigend
    d = lambda q, v, z: (b[0] + q, b[1] + v, z)
    o = [d(-6.5, 3.5, ZP + 6.0), d(6.5, 3.5, ZP + 6.0), d(11., -9., ZP + 7.6), d(-11., -9., ZP + 7.6)]
    o = [o[3], o[2], o[1], o[0]]
    B.q(o, 'glasdach')
    if st == 2:
        return
    B.q([(x, y, z - .25) for x, y, z in o[::-1]], 'glasdach')
    for p, q in zip(o, o[1:] + o[:1]):
        B.q([(p[0], p[1], p[2] - .25), (q[0], q[1], q[2] - .25), q, p], 'stahl')
    if st < 2:
        for i in range(1, 6 if st == 0 else 1):
            t = i / 6
            mix = lambda p, q: tuple(x + (y - x) * t for x, y in zip(p, q))
            u, v = mix(o[0], o[1]), mix(o[3], o[2])
            stab(B, (u[0], u[1], u[2] - .3), (v[0], v[1], v[2] - .3), .13, .13, 'stahl', 4)
        for s in (-1, 1):
            B.N.quader(b[0] + s * 4.6 - .45, b[1] - 3.2, ZP, b[0] + s * 4.6 + .45, b[1] - 1.6, ZP + 6.2, 'beton', ohne='uo')
            if st == 0:
                stab(B, d(s * 4.6, -2.4, ZP + 5.2), d(s * 7.6, -7.6, ZP + 7.1), .14, .10, 'stahl', 4)
        B.q([d(-w, -6., ZP + .05), d(w, -6., ZP + .05), d(w, .2, zb), d(-w, .2, zb)], 'planken')


def faehre(B, x, y, dreh, l, hell='weiss', zwei=True, farbe='blau'):  # Stufe 2: nur Kästen
    """Fahrgastschiff der Hafenrundfahrt: flacher weißer Rumpf mit farbigem Streifen, ein oder zwei Decks mit Fensterband"""
    ab_v = len(B.N.v)
    st = B.st
    h = l / 2
    w = l * .105
    form = [(0., -h, -h - .4, w * .75, w * .9, 2.1), (.12, -h * .8, -h * .8, w * .95, w, 2.0), (.6, h * .3, h * .3, w, w, 2.0), (.8, h * .64, h * .67, w * .7, w * .88, 2.3), (.93, h * .88, h * .94, w * .28, w * .5, 2.7), (1., h * .97, h * 1.06, .06, .15, 3.0)]
    k = (12, 5, 4)[st]
    sp = [tuple(linie(form, i / k)) for i in range(k + 1)]
    if st == 2:
        nadel(B, [(-h, -w), (h * .6, -w), (h, 0.), (h * .6, w), (-h, w)], -.5, 1.9, hell)
    else:
        rumpf(B, sp, [(.35, 'rot'), (1.35, hell), (1.7, farbe), (None, hell)] if st == 0 else [(.35, 'rot'), (None, hell)], zu=-.5, deck='blech', schanz=.6, innen=hell)
    decks = [(-h * .92, h * .62, w * .92, 1.4, 4.0)] + ([(-h * .72, h * .36, w * .86, 4.15, 6.6)] if zwei else [])
    for x0, x1, b, z0, z1 in decks:
        r = [(x0, -b), (x1 - b * .8, -b), (x1, -b * .45), (x1, b * .45), (x1 - b * .8, b), (x0, b)] if st < 2 else [(x0, -b), (x1, -b), (x1, b), (x0, b)]
        for p, q in zip(r, r[1:] + r[:1]):
            B.q([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], hell)
            P, m = B.lage(p, q), math.dist(p, q)
            n = max(1, round(m / 2.4)) if st == 0 else 1
            for i in range(n if st < 2 else 0):
                u0, u1 = m * i / n + .16, m * (i + 1) / n - .16
                B.q([P(u0, z0 + 1.0, .04), P(u1, z0 + 1.0, .04), P(u1, z1 - .35, .04), P(u0, z1 - .35, .04)], 'scheibe')
            if st == 0:
                klotz(B, P, 0, m, z1 - .02, z1 + .2, 0., .22, farbe)
        B.N.flaeche([(*p, z1 + .2) for p in r], 'blech')
    x0, x1, b, z0, z1 = decks[-1]
    if st < 2:
        reling(B, [(x0 + .3, -b, z1 + .2), (x1 - b, -b, z1 + .2)], 1., 'weiss')
        reling(B, [(x0 + .3, b, z1 + .2), (x1 - b, b, z1 + .2)], 1., 'weiss')
        B.N.quader(x1 - b * 2.6, -b * .55, z1 + .2, x1 - b * 1.1, b * .55, z1 + 2.1, hell, ohne='u')
        B.N.quader(x1 - b * 2.65, -b * .57, z1 + 1.0, x1 - b * 1.05, b * .57, z1 + 1.75, 'scheibe', ohne='uo')
        stab(B, (x1 - b * 1.9, 0, z1 + 2.), (x1 - b * 2.2, 0, z1 + 5.), .08, .04, 'weiss', 4)
    N, c, s = B.N, math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
    N.v[ab_v:] = [(x + p * c - q * s, y + p * s + q * c, z + ZW) for p, q, z in N.v[ab_v:]]


def landung(lib, aus):
    M = Mal('st-pauli-landing-stages', lib, aus, name='St. Pauli-Landungsbrücken', gross=2.6, atlas=(2048, 1024, 512))
    tuff = dict(hell=.37, farbe=(1.24, 1., .60), schmutz=.45, var=.16, streifen=.35, patina=.06, kante=0, dreck=(.10, .085, .065))
    stoffe_barock(M, tuff, kupfer=(.21, .47, .37), quader=('eu_quader', 3.))
    M.foto('keil', 'eu_quader', 2.6, einfarbig=True, **tuff)
    M.foto('gewoelbe', 'eu_glatt', 4.8, einfarbig=True, **{**tuff, 'hell': .28})
    M.foto('gruen', 'eu_schar', 2.4, einfarbig=True, hell=.56, farbe=(.64, 1.10, .88), schmutz=.30, var=.10, streifen=.35, patina=0, kante=0)
    M.foto('dachbraun', 'eu_schar', 2.4, einfarbig=True, hell=.075, farbe=(1.26, .98, .74), schmutz=.3, var=.12, streifen=.25, patina=0, kante=0)
    M.foto('pflaster', 'eu_glatt', 4.8, einfarbig=True, hell=.27, farbe=(1.02, 1., .95), schmutz=.35, var=.12, streifen=0, patina=0, kante=0)
    M.foto('beton', 'eu_glatt', 4.8, einfarbig=True, hell=.40, farbe=(1., 1., .97), schmutz=.5, var=.10, streifen=.6, patina=0, kante=0)
    M.foto('planken', 'weathered_planks', 1.8, einfarbig=True, hell=.17, farbe=(1.08, 1., .88), schmutz=.3, var=.12, streifen=0, patina=0, kante=0, dichte=.4)
    M.farbton('holztuer', (.085, .045, .025), rau=.6, schmutz=.3, var=.15, streifen=.2, kante=0, dichte=1.2)
    F = lambda n, f, rau=.6, **k: M.farbton(n, f, rau=rau, **{**dict(schmutz=.2, var=.08, streifen=.1, kante=0, dichte=.6), **k})
    F('glas', (.045, .060, .068), .15, schmutz=.1); F('scheibe', (.035, .046, .052), .12, schmutz=.05, var=.25); F('laden', (.05, .045, .042), .4); F('warm', (.42, .29, .13), .5); F('rotstoff', (.44, .035, .030), .85)
    F('rahmen', (.70, .69, .63)); F('weiss', (.74, .75, .74), .45); F('dunkel', (.022, .021, .020), .8); F('eisen', (.030, .032, .034), .5); F('braun', (.060, .036, .026), .35)
    F('stahl', (.36, .38, .38), .5); F('segel', (.66, .64, .58)); F('blech', (.44, .45, .44), .55); F('teer', (.028, .026, .025), .8); F('rost', (.13, .055, .030), .9, schmutz=.5, var=.2, streifen=.4)
    F('glasdach', (.26, .32, .30), .2); F('platte', (.24, .23, .21), .9, dichte=.3); F('blau', (.045, .20, .46), .4); F('rot', (.30, .025, .03), .6); F('gelb', (.70, .46, .03), .5); F('gruenlack', (.02, .15, .10), .4)
    M.foto('gitter', 'eu_glatt', 4.8, einfarbig=True, gitter=(3, .13, .042, .07), dichte=.4, hell=.2, farbe=(.95, 1., 1.), schmutz=.2, var=.05, streifen=0, patina=0, kante=0)
    for st in (0, 1, 2):
        B = Barock(M, 'landung%d' % st, st, [])
        pavillon(B, 19.5, 36.)
        kuppeltor(B, 92.4, 106.6)
        glashaus(B, 106.6, 143.4)
        kuppeltor(B, 143.4, 157.6)
        giebeltor(B, 55., 69.)
        giebeltor(B, 176.6, 190.6)
        for x0, x1, n, r in ((36., 55., 5, False), (69., 92.4, 5, True), (157.6, 176.6, 5, True), (190.6, 210., 5, False)):
            fluegel(B, (x0, sued(x0)), (x1, sued(x1)), n, r)
            fluegel(B, (x1, YN), (x0, YN), n, r)
            B.N.flaeche([(x0, sued(x0), ZT), (x1, sued(x1), ZT), (x1, YN, ZT), (x0, YN, ZT)], 'platte')
        ostblock(B, 210., 218.)
        for a, b in (((219., 40.), (219., YN)), ((210., YN), (210., 40.)), ((219., YN), (210., YN))):  # Tor Brücke 3 zur Straße
            B.q([(*a, FU), (*b, FU), (*b, 9.6), (*a, 9.6)], 'quader')
        B.bogenloch(B.lage((219., YN), (210., YN)), 4.5, 0., 2.6, 2.4, rahmen=.6)
        B.N.flaeche([(210., 40., 9.6), (219., 40., 9.6), (219., YN, 9.6), (210., YN, 9.6)], 'platte')
        pegelturm(B, (221.6, 39.6))                                # gut zwei Meter vom wahren Platz: Die Strecke beginnt genau an seiner Ecke
        tunnel(B, (-3., 61.))
        promenade(B)
        pontons(B)
        for a, b in BRUECKEN:
            bruecke(B, a, b)
        faehre(B, 176., -31., 184.5, 46., farbe='blau')
        faehre(B, 112., -24.4, 5., 28., zwei=False, farbe='blau')
        faehre(B, 60., -20.2, 185., 30., hell='gruenlack', farbe='rahmen')
        faehre(B, -60., -9., 6., 34., farbe='rot')
        stufe(M, st, B.N, (.08, .5, 1.6))                            # mittlere Fassung höchstens 8.000 Dreiecke: darüber zeigt "Sparsam" nur noch die ferne (NAH in worldmark.ts)
    w = weltpunkt(LAT, LON, 0.)
    wr = lambda r: [w(*p) for p in r]
    M.fertig(LAT, LON, 0., wikidata='Q2322102', name_lokal='St. Pauli-Landungsbrücken', sicht=5000, hoehe=HOCH,
             eben=dict(ring=wr([(-60., 40.), (-19., 38.), (24., 30.), (60., 25.6), (100., 21.), (150., 15.6), (207., 11.2), (222., 10.6), (222., 19.4), (207., 20.3), (150., 25.2), (100., 29.5), (60., 33.), (24., 34.4), (-19., 48.), (-60., 48.)]), hoehe=HOCH + .02, rand=2, saum=25),
             grund=wr([(-125., 0.), (-23., -8.), (88., -18.), (211., -29.), (241., -30.), (241., -8.), (224., 10.), (221.5, 19.), (228., 37.), (228., 46.5), (18., 47.), (17., 60.), (14., 66.), (4., 79.), (-10., 79.), (-21., 67.), (-21., 40.), (-125., 24.)]))


if __name__ == '__main__':
    a = argumente()
    landung(a[0], a[1])
