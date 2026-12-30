# Quito (Strecke quito): Basílica del Voto Nacional, Palacio de Carondelet, Kathedrale und Denkmal an der Plaza Grande, La Merced, Arco de la Circasiana.
# Achsen: Schauseite bei -y (nord = Schauseite - 180). z = 0 Boden vor dem Eingang.
# Aufruf: blender -b --factory-startup -P mark_quito.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402
from mark_bau import docken, giebelfeld  # noqa: E402
from mark_latein import *  # noqa: E402,F403
from mark_latein import F  # noqa: E402
from mark_lissabon import scheibe  # noqa: E402
from mark_teile_europa import Gotik, bogenlinie, fensterwand, stoffe_gotik  # noqa: E402


# ---------- Basílica del Voto Nacional ----------
TW, TO = (-30.7, -31.9, -17.4, -18.8), (-6.8, -31.9, 6.2, -18.8)
BX = -12.25                                                      # Längsachse


def rose(B, a, b, u, z, r, v=.05):
    """Rosenfenster: dunkle Scheibe, Rahmen, Speichen und Pässe"""
    P, st = B.lage(a, b), B.st
    n = (24, 12, 8)[st]
    scheibe(B, a, b, u, z, r, 'fenster_', v, n, None if st else 'stein')
    if st:
        return
    for i in range(12):
        w = 2 * math.pi * i / 12
        c, s = math.cos(w), math.sin(w)
        q = lambda e, t: P(u + c * e - s * t, z + s * e + c * t, v + .10)
        B.q([q(r * .22, -.07), q(r * .72, -.07), q(r * .72, .07), q(r * .22, .07)], 'stein')
        m = (u + math.cos(w + math.pi / 12) * r * .80, z + math.sin(w + math.pi / 12) * r * .80)
        for k in range(8):
            x0, x1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
            f = lambda x, e: P(m[0] + math.cos(x) * e, m[1] + math.sin(x) * e, v + .10)
            B.q([f(x0, r * .13), f(x0, r * .19), f(x1, r * .19), f(x1, r * .13)], 'stein')
    scheibe(B, a, b, u, z, r * .16, 'fenster_', v + .06, 10, 'stein')


def portal(B, P, u, w, h, steil, tief=2.2):
    """Tiefes Spitzbogenportal: Holztor, darüber steinernes Bogenfeld"""
    B.q([P(u - w * .5, 0, -tief + .1), P(u + w * .5, 0, -tief + .1), P(u + w * .5, h * .86, -tief + .1), P(u - w * .5, h * .86, -tief + .1)], 'tor')
    if B.st == 0:
        B.kasten(P(u - w * .5, 0, -tief)[:2], P(u + w * .5, 0, -tief)[:2], 0, w, h * .86, h * .95, 0, .4, 'stein')
        B.kasten(P(u - w * .5, 0, -tief)[:2], P(u + w * .5, 0, -tief)[:2], w / 2 - .16, w / 2 + .16, 0, h * .9, 0, .35, 'stein')


def giebelrand(B, P, u0, z0, um, zs, v0, v1, d=.55):
    """Giebelschräge als Balken von (u0, z0) zum First (um, zs), Tiefe v0 bis v1, nach innen d stark"""
    s = 1 if u0 < um else -1
    l = math.hypot(um - u0, zs - z0)
    a, b, c, e = (u0, z0), (um, zs), (um, zs - d * l / abs(um - u0)), (u0 + s * d * l / (zs - z0), z0)
    B.q([P(*a, v1), P(*e, v1), P(*c, v1), P(*b, v1)][::s], 'stein')
    B.q([P(*a, v0), P(*b, v0), P(*c, v0), P(*e, v0)][::s], 'stein')
    B.q([P(*a, v0), P(*a, v1), P(*b, v1), P(*b, v0)][::s], 'stein')
    if B.st == 0:
        B.q([P(*e, v1), P(*e, v0), P(*c, v0), P(*c, v1)][::s], 'stein')


def turm(B, r):
    x0, y0, x1, y1 = r
    st = B.st
    b = x1 - x0
    c = ((x0 + x1) / 2, (y0 + y1) / 2)
    e = 1.7                                                     # Strebepfeiler an den Ecken
    for s in 'senw':
        a, d = seite(x0, y0, x1, y1, s)
        L = math.dist(a, d)
        m = L / 2
        innen = s == ('e' if x0 < BX else 'w')
        # unten: Portal oder Fenster
        if s == 's':
            P = fensterwand(B, a, d, F, 17., [dict(u=m, z=0, b=6.2, h=6.4, bi=3.8, tief=2.2, sohle=0., mat='tympanon', gross=True, wimp=dict(w=4.6, z0=8.6, z1=18.6, blume=1.9, frei=17.))])
            portal(B, P, m, 3.8, 6.4, .87)
        elif s == 'n' or innen:
            B.N.wand(a, d, F, 17., 'quader')
            P = B.lage(a, d)
        else:
            P = fensterwand(B, a, d, F, 17., [dict(u=m, z=5.2, b=3.2, h=6., bi=2.3, tief=1., bahnen=2, wimp=dict(w=2.6, z0=11.6, z1=16.6))])
        # Mitte: hoher Spitzbogen mit zwei Fenstern
        k0 = 17. if not (innen or s == 'n') else 28.
        if k0 < 20:
            fensterwand(B, a, d, 17., 33.2, [dict(u=m, z=19.2, b=5.4, h=7.4, bi=4.2, tief=1.1, gross=True, wimp=dict(w=3.9, z0=27.6, z1=34.4, blume=1.4, frei=33.))])
        else:
            B.N.wand(a, d, 17., 33.2, 'quader')
        # Glockengeschoss: zwei Reihen schmaler Öffnungen
        g = lambda z, h, n, br: [dict(u=e + (L - 2 * e) * (i + .5) / n, z=z, b=br, h=h, bi=br * .8, tief=.9, bahnen=2, mat='schall', gross=True) for i in range(n)]
        fensterwand(B, a, d, 33.2, 42., g(35., 3.6, 3, 2.1))
        fensterwand(B, a, d, 42., 50.4, g(43.6, 3.6, 2, 2.7))
        for z in (17., 33.2, 42.):
            if st < 2:
                B.kasten(a, d, .2, L - .2, z - .35, z + .25, 0, .4, 'stein')
        if st < 2:
            B.fries(P, e, L - e, 31.2 if k0 > 20 else 16.0, 32.4 if k0 > 20 else 17., .06) if innen else None
        # Uhrgiebel
        u0, u1 = m - 3.6, m + 3.6
        B.kasten(a, d, u0, u1, 50.4, 54.6, -.8, .5, 'quader', ohne='u')
        for v, q in ((.5, 1), (-.8, -1)):
            g_ = [P(u0, 54.6, v), P(u1, 54.6, v), P(m, 61.6, v)]
            B.q(g_[::q], 'quader')
        for q in (1, -1):
            uu = u0 if q > 0 else u1
            giebelrand(B, P, uu - .25 * q, 54.3, m, 62., -.9, .75)
            if st == 0:
                B.krabben(P(uu, 54.8, 0), P(m, 62., 0), (-q * .87, .49), P, 6, .5)
        a_, d_ = P(0, 0, .52)[:2], P(L, 0, .52)[:2]
        B.uhr(a_, d_, m, 54.4, 2.1, 'zifferblatt', 'eisen_') if st < 2 else scheibe(B, a_, d_, m, 54.4, 2.1, 'zifferblatt', .06, 8)
        B.kreuzblume(P(m, 61.8, 0), 1.6)
    # Eckpfeiler, nach oben in Absätzen schmaler
    for i, (px, py) in enumerate(((x0, y0), (x1, y0), (x1, y1), (x0, y1))):
        sx, sy = (1 if px > c[0] else -1), (1 if py > c[1] else -1)
        innen = (sx > 0) == (x0 < BX)
        for z0, z1, w, v in ((F, 17., 1.9, 1.5), (17., 33.2, 1.75, 1.0), (33.2, 50.4, 1.5, .55)):
            for d, (tx, ty) in (((sx, 0), (px, py - sy * w / 2)), ((0, sy), (px - sx * w / 2, py))):
                if z0 < 30 and (innen and d[0] or d[1] > 0 and sx * (1 if x0 > BX else -1) < 0):
                    continue
                B.pfeiler(tx, ty, d, z0, z1, w, -.2, v, 1.9, .9, hinten=False, deckel=True, kopf=st == 0)
                if st == 0 and z1 < 50:
                    B.fiale(tx + d[0] * v * .5, ty + d[1] * v * .5, z1 + .2, .95, 4.2)
        B.fiale(px - sx * .9, py - sy * .9, 50.4, 2.7, 13.5, schaft=.46)
    ring = rechteck(x0, y0, x1, y1)
    B.bruestung(ring, 50.4, 1.5, .1, True)
    # Helm
    for k in (0,):
        q = [(5.0, 50.4), (4.6, 57.), (2.7, 66.), (.28, 81.)]
        n = 8
        R = [B.ringn(rr, c) for rr, _ in q]
        for j in range(3):
            for i in range(n):
                l = (i + 1) % n
                B.q([(*R[j][i], q[j][1]), (*R[j][l], q[j][1]), (*R[j + 1][l], q[j + 1][1]), (*R[j + 1][i], q[j + 1][1])], 'blende' if j < 2 else 'stein', [(0, .03), (.5, .03), (.45, .6), (.05, .6)] if j < 2 else None)
                if st == 0 and j:
                    A, C = (*R[j][i], q[j][1]), (*R[j + 1][i], q[j + 1][1])
                    dx, dy = (A[0] - c[0]) / q[j][0], (A[1] - c[1]) / q[j][0]
                    f = lambda p, h: (p[0] + dx * h, p[1] + dy * h, p[2])
                    m = max(4, round(math.dist(A, C) / 1.1))
                    B.q([f(A, -.05), f(C, -.05), f(C, .38), f(A, .5)], 'krabbe', [(0, .3), (m, .3), (m, .7), (0, .7)])
        for i in range(4):                                       # Lukarnen am Helm
            w = math.pi / 2 * i
            a, d = (c[0] + 3.3 * math.cos(w) + 1.2 * math.sin(w), c[1] + 3.3 * math.sin(w) - 1.2 * math.cos(w)), (c[0] + 3.3 * math.cos(w) - 1.2 * math.sin(w), c[1] + 3.3 * math.sin(w) + 1.2 * math.cos(w))
            P = B.lage(a, d)
            if st < 2:
                B.q([P(0, 60.6, 0), P(2.4, 60.6, 0), P(2.4, 64., 0), P(1.2, 68., 0), P(0, 64., 0)], 'blende', [(0, .03), (.5, .03), (.5, .5), (.25, .648), (0, .5)])
                for q0, q1 in ((0, 1), (2.4, -1)):
                    g_ = [P(q0, 60.6, 0), P(q0, 64., 0), P(q0, 64., -2.), P(q0, 60.6, -2.)]
                    B.q(g_[::q1], 'stein')
                    g_ = [P(q0, 64., 0), P(1.2, 68., 0), P(1.2, 68., -2.6), P(q0, 64., -2.)]
                    B.q(g_[::q1], 'stein')
        B.kreuzblume((c[0], c[1], 80.4), 1.8)
        B.kreuz(c[0], c[1], 82., 2.6, 'eisen_', .2)


def westfeld(B):
    """Mitte zwischen den Türmen: Hauptportal, Rose unter großem Spitzbogen, Giebel"""
    a, b = (TW[2], -30.6), (TO[0], -30.6)
    L, st = math.dist(a, b), B.st
    m = L / 2
    P = fensterwand(B, a, b, F, 17.4, [dict(u=m, z=0, b=7.8, h=7.2, bi=4.8, tief=2.6, sohle=0., mat='tympanon', gross=True, wimp=dict(w=5.1, z0=9.6, z1=19.6, blume=2., frei=17.4))])
    portal(B, P, m, 4.8, 7.2, .87, 2.6)
    B.wand(a, b, 33.2, 'quader', [B.loch(m, 19.6, 8.6, 4.8)] if st < 2 else [], z0=17.4, sockel=False, lai='stein')
    w, zs = 4.3, 24.4
    bo = [(-w, 19.6)] + [(x, zs + y) for x, y in bogenlinie(w, n=4 if st == 0 else 2)]
    ring = bo + [(-x, y) for x, y in bo[-2::-1]]
    if st < 2:
        for (xa, za), (xb, zb) in zip(ring, ring[1:]):
            B.q([P(m + xb, zb, 0), P(m + xa, za, 0), P(m + xa, za, -1.3), P(m + xb, zb, -1.3)], 'stein')
        B.q([P(m - w, 19.6, -1.3), P(m + w, 19.6, -1.3), P(m + w, 19.6, 0), P(m - w, 19.6, 0)], 'stein')
        B.q([P(m + x, z, -1.3) for x, z in ring[::-1]], 'quader')
        a_, b_ = P(0, 0, -1.3)[:2], P(L, 0, -1.3)[:2]
        rose(B, a_, b_, m, 24.9, 3.35)
    else:
        rose(B, a, b, m, 24.9, 3.35)
    B.fries(P, .4, L - .4, 31., 32.6, .08)
    B.kasten(a, b, 0, L, 33., 33.6, -.6, .5, 'stein')
    B.bruestung([a, b], 33.6, 1.5, .3)
    # Giebel mit kleiner Rose
    y = -27.6
    g = [(BX - 5.3, y, 33.2), (BX + 5.3, y, 33.2), (BX, y, 46.2)]
    B.q(g, 'quader')
    B.q([(x, y + .9, z) for x, _, z in g[::-1]], 'quader')
    PG = B.lage((BX - 5.3, y), (BX + 5.3, y))
    for s in (1, -1):
        giebelrand(B, PG, 5.3 + s * 5.6, 33.2, 5.3, 46.8, -1.2, .3)
        if st == 0:
            B.krabben((BX + s * 5.6, y, 33.6), (BX, y, 46.8), (s * .92, .4), PG, 13, .5)
    rose(B, (BX - 5.3, y), (BX + 5.3, y), 5.3, 37.6, 2.0)
    B.kreuzblume((BX, y + .4, 46.6), 2.4)
    B.N.quader(TW[2], -29.2, 33., TO[0], -20., 33.3, 'quader', ohne='u')


def schiff(B):
    st = B.st
    ya, yb, n = -18.8, 20.7, 6                                    # Joche zwischen Türmen und Querhaus
    x0, x1 = -30.6, 5.5
    j = (yb - ya) / n
    kl, kr = -18.4, -6.1                                           # Obergaden
    for s in (1, -1):
        aussen, hoch_ = (x1, kr) if s > 0 else (x0, kl)
        fe = lambda y: (y - ya) if s > 0 else (yb - y)
        a, b = ((aussen, ya), (aussen, yb))[::s]
        ls = [dict(u=fe(ya + (i + .5) * j), z=3.2, b=3.9, h=5., bi=3.0, tief=.9, gross=True, bahnen=4, wimp=dict(w=2.75, z0=9.2, z1=14.2, blume=1.1, frei=12.6)) for i in range(n)]
        P = fensterwand(B, a, b, F, 12.4, ls)
        B.kasten(a, b, 0, yb - ya, 12.2, 12.7, -.5, .35, 'stein')
        B.bruestung([a, b], 12.7, 1.3, .1)
        a, b = ((hoch_, ya), (hoch_, yb))[::s]
        ls = [dict(u=fe(ya + (i + .5) * j), z=16.6, b=4.1, h=5.6, bi=3.3, tief=.8, gross=True, bahnen=4, wimp=dict(w=2.8, z0=23., z1=28.4, blume=1.2, frei=25.8)) for i in range(n)]
        fensterwand(B, a, b, 12., 25.6, ls)
        B.kasten(a, b, 0, yb - ya, 25.4, 25.9, -.5, .4, 'stein')
        B.bruestung([a, b], 25.9, 1.3, .15)
        # Pultdach der Seitenschiffe
        q = [(aussen, ya, 12.5), (aussen, yb, 12.5), (hoch_, yb, 16.2), (hoch_, ya, 16.2)]
        B.N.schraeg(q[::s], 'dach')
        for i in range(n + 1):
            y = min(max(ya + i * j, ya + .7), yb - .7)
            B.pfeiler(aussen, y, (s, 0), F, 12.4, 1.25, -.2, 1.6, 1.4, 1.4, kopf=st == 0)
            if 0 < i < n:
                B.N.quader(aussen - .65 - (s > 0) * .1, y - .62, 12.4, aussen + .65, y + .62, 17.4, 'blende' if False else 'stein', ohne='uo') if st < 2 else None
                B.fiale(aussen, y, 17.4 if st < 2 else 12.4, 1.45, 6.6)
                B.strebebogen(hoch_, y, (s, 0), abs(aussen - hoch_) - .4, 14.6, .1, 21., .55, 1.1)
                B.fiale(hoch_ + s * .3, y, 25.6, 1.0, 4.6)
    # Dach des Hochschiffs, läuft bis in den Chor
    for s in (1, -1):
        q = [(BX + s * 6.0, -27., 25.8), (BX + s * 6.0, 52., 25.8), (BX, 52., 34.6), (BX, -27., 34.6)]
        B.N.schraeg(q[::s], 'dach')
    if st == 0:
        B.N.quader(BX - .15, -26.6, 34.5, BX + .15, 52., 35.1, 'krabbe' if False else 'blei', ohne='u')


def querhaus(B):
    st = B.st
    y0, y1 = 20.7, 35.
    for s in (1, -1):
        x = 7.4 if s > 0 else -32.
        a, b = ((x, y0), (x, y1))[::s]
        L = y1 - y0
        m = L / 2
        P = fensterwand(B, a, b, F, 13., [dict(u=m, z=0, b=6.2, h=5.6, bi=3.8, tief=1.8, sohle=0., mat='tympanon', gross=True, wimp=dict(w=4.4, z0=7.6, z1=15.6, blume=1.6, frei=13.))])
        portal(B, P, m, 3.8, 5.6, .87, 1.8)
        B.N.wand(a, b, 13., 26., 'quader')
        rose(B, a, b, m, 19.6, 4.3, .12)
        if st < 2:
            w = 5.2
            bo = [(-w, 14.6), (-w, 19.4)] + [(p, 19.4 + q) for p, q in bogenlinie(w, .75, 4 if st == 0 else 2)[1:]]
            bo += [(-p, q) for p, q in bo[-2::-1]]
            for (p, q), (r, t) in zip(bo, bo[1:]):
                l = math.hypot(r - p, t - q)
                nx, nz = (t - q) / l * .35, -(r - p) / l * .35
                B.q([P(m + p, q, .5), P(m + p - nx, q - nz, .5), P(m + r - nx, t - nz, .5), P(m + r, t, .5)][::-1], 'stein')
                B.q([P(m + p, q, 0), P(m + p, q, .5), P(m + r, t, .5), P(m + r, t, 0)][::-1], 'stein')
        B.kasten(a, b, 0, L, 25.6, 26.1, -.4, .5, 'stein')
        B.bruestung([a, b], 26.1, 1.4, .3)
        g = [P(m - 6.2, 26., -.8), P(m + 6.2, 26., -.8), P(m, 37.4, -.8)]
        B.q(g, 'quader')
        B.q([(p - s * .8, q, z) for p, q, z in g[::-1]], 'quader')
        for t in (1, -1):
            giebelrand(B, P, m + t * 6.4, 26., m, 37.8, -1.8, -.5)
            if st == 0:
                B.krabben(P(m + t * 6.4, 26.3, -1.2), P(m, 37.8, -1.2), (t * .87, .48), P, 11, .5)
        rose(B, P(0, 0, -.8)[:2], P(L, 0, -.8)[:2], m, 30.2, 2.1)
        B.kreuzblume(P(m, 37.6, -1.2), 2.2)
        for u in (.9, L - .9):                                      # Ecktürmchen
            c = P(u, 0, -.2)
            B.pfeiler(c[0] - s * 0, c[1], (s, 0), F, 26., 1.9, -.4, 1.2, 1.6, .8, hinten=False)
            B.fiale(c[0], c[1], 26., 2.3, 12.5, schaft=.45)
        # Seiten des Querhauses
        for y, t in ((y0, 's'), (y1, 'n')):
            i_ = kante = (-18.4 if s < 0 else -6.1)
            p, q = (min(x, i_), y), (max(x, i_), y)
            p, q = (p, q) if t == 's' else (q, p)
            B.N.wand(p, q, F if abs(x - i_) else 12., 26., 'quader')
        for t in (1, -1):                                          # Satteldach quer
            q = [(x - s * .8, (y0 + y1) / 2 - t * 6.3, 26.), (BX, (y0 + y1) / 2 - t * 6.3, 26.), (BX, (y0 + y1) / 2, 34.6 + .2), (x - s * .8, (y0 + y1) / 2, 34.8 + 1.4)]
            q = [(p, y, z) for p, y, z in q]
            B.N.schraeg(q[::t * s * -1], 'dach')
    # Vierungsturm: durchbrochenes Achteck mit Helm
    c = (BX, 28.)
    B.eck([(5.2, 26.), (5.2, 39.)], 'quader', c)
    R = B.ringn(5.2, c)
    for i in range(8):
        a, b = R[i], R[(i + 1) % 8]
        L = math.dist(a, b)
        P = fensterwand(B, a, b, 39., 48., [dict(u=L / 2, z=40.4, b=2.2, h=4.2, bi=1.8, tief=.6, bahnen=2, mat='schall', gross=True, wimp=dict(w=1.9, z0=44.8, z1=50.6, blume=1.1, frei=48.))])
        B.fiale(a[0], a[1], 39. if st == 0 else 46., 1.3, 13.5 if st == 0 else 6.5)
    B.bruestung(R, 48., 1.3, .1, True)
    q = [(3.9, 48.), (3.5, 53.), (.25, 73.)]
    R = [B.ringn(rr, c) for rr, _ in q]
    for j in range(2):
        for i in range(8):
            l = (i + 1) % 8
            B.q([(*R[j][i], q[j][1]), (*R[j][l], q[j][1]), (*R[j + 1][l], q[j + 1][1]), (*R[j + 1][i], q[j + 1][1])], 'blende', [(0, .03), (.5, .03), (.5 if j == 0 else .28, .24 if j else .6), (0 if j == 0 else .22, .24 if j else .6)])
            if st == 0 and j:
                A, C = (*R[1][i], 53.), (*R[2][i], 73.)
                dx, dy = (A[0] - c[0]) / 3.5, (A[1] - c[1]) / 3.5
                f = lambda p, h: (p[0] + dx * h, p[1] + dy * h, p[2])
                B.q([f(A, -.05), f(C, -.05), f(C, .4), f(A, .6)], 'krabbe', [(0, .3), (16, .3), (16, .7), (0, .7)])
            if st == 0 and j:
                B.fiale(R[1][i][0], R[1][i][1], 53., .9, 5.2)
    B.kreuzblume((*c, 72.4), 1.8)
    B.kreuz(c[0], c[1], 74., 2.2, 'eisen_', .18)


def chor(B):
    """Chor mit Umgang und Kapellenkranz, dahinter die Sakramentskapelle"""
    st = B.st
    ya = 35.
    for s in (1, -1):
        x, i_ = (5.5, -6.1) if s > 0 else (-30.6, -18.4)
        a, b = ((x, ya), (x, 52.))[::s]
        fe = lambda y: (y - ya) if s > 0 else (52. - y)
        ls = [dict(u=fe(ya + (i + .5) * 17. / 3), z=3.2, b=3.2, h=5., bi=2.5, tief=.9, bahnen=2, gross=True, wimp=dict(w=2.3, z0=9.2, z1=13.8, blume=1., frei=12.4)) for i in range(3)]
        fensterwand(B, a, b, F - 4, 12.4, ls)
        B.bruestung([a, b], 12.4, 1.3, .1)
        a, b = ((i_, ya), (i_, 52.))[::s]
        fensterwand(B, a, b, 12., 25.6, [dict(u=fe(ya + (i + .5) * 17. / 3), z=16.6, b=3.4, h=5.6, bi=2.7, tief=.8, bahnen=2, gross=True, wimp=dict(w=2.4, z0=23., z1=27.8, blume=1.1, frei=25.8)) for i in range(3)])
        q = [(x, ya, 12.5), (x, 52., 12.5), (i_, 52., 16.2), (i_, ya, 16.2)]
        B.N.schraeg(q[::s], 'dach')
        for i in range(1, 4):
            y = ya + i * 17. / 3
            B.pfeiler(x, y, (s, 0), F - 4, 12.4, 1.2, -.2, 1.5, 1.4, 1.2, kopf=st == 0)
            B.fiale(x, y, 12.4, 1.4, 8.)
            B.strebebogen(i_, y, (s, 0), abs(x - i_) - .4, 14.6, .1, 21., .55, 1.1)
            B.fiale(i_ + s * .3, y, 25.6, 1., 4.6)
    # Halbrund
    n = 6
    W = lambda r, i: (BX + r * math.cos(math.pi * i / n), 52. + r * .98 * math.sin(math.pi * i / n))
    for i in range(n):
        a, b = W(18., i), W(18., i + 1)
        a, b = (a[0], a[1]), (b[0], b[1])
        L = math.dist(a, b)
        fensterwand(B, a, b, F - 5, 12.4, [dict(u=L / 2, z=3.2, b=3.2, h=5., bi=2.5, tief=.9, bahnen=2, gross=True, wimp=dict(w=2.3, z0=9.2, z1=13.8, blume=1., frei=12.4))])
        B.bruestung([a, b], 12.4, 1.3, .1)
        c, d = W(6.1, i), W(6.1, i + 1)
        l = math.dist(c, d)
        fensterwand(B, c, d, 12., 25.6, [dict(u=l / 2, z=16.6, b=2.0, h=6., bi=1.6, tief=.6, bahnen=2, wimp=dict(w=1.45, z0=23., z1=27.4, blume=1., frei=25.8))])
        B.N.schraeg([(*a, 12.5), (*b, 12.5), (*d, 16.2), (*c, 16.2)], 'dach')
        B.N.schraeg([(*c, 25.8), (*d, 25.8), (BX, 52., 34.6)], 'dach')
        if i:
            w = math.pi * i / n
            q = (math.cos(w), math.sin(w))
            B.pfeiler(a[0], a[1], q, F - 5, 12.4, 1.2, -.2, 1.5, 1.4, 1.2, kopf=st == 0)
            B.fiale(a[0], a[1], 12.4, 1.4, 8.)
            B.strebebogen(BX, 52., q, 17.4, 14.6, 6.2, 21., .55, 1.1)
            B.fiale(c[0], c[1], 25.6, 1., 4.6)
    x0, x1, y0, y1 = BX - 7.2, BX + 7.2, 69., 100.
    for s in 'enw':
        a, b = seite(x0, y0, x1, y1, s)
        L = math.dist(a, b)
        k = 1 if s == 'n' else 4
        fensterwand(B, a, b, F - 6, 11.6, [dict(u=L * (i + .5) / k, z=2.4, b=2.8, h=5., bi=2.2, tief=.8, bahnen=2, wimp=dict(w=2.1, z0=8.2, z1=12.8, blume=.9, frei=11.6)) for i in range(k)])
        for i in range(k + 1) if s != 'n' else ():
            u = min(max(L * i / k, .7), L - .7)
            p = B.lage(a, b)(u, 0, 0)
            B.pfeiler(p[0], p[1], (1 if s == 'e' else -1, 0), F - 6, 11.4, 1.1, -.2, 1.3, 1.4, 1.1, kopf=st == 0)
            B.fiale(p[0], p[1], 11.4, 1.2, 5.6)
    B.sattel(7.2, y0, y1, 11.6, 19.4, .3, .2, x=BX, first='blei')
    B.N.flaeche([(x1, y1, 11.6), (x0, y1, 11.6), (BX, y1, 19.4)], 'quader')


def basilica(lib, aus):
    LA, LO, NO = -.215, -78.507389, 39.1
    M = Mal('basilica-del-voto-nacional', lib, aus, name='Basílica del Voto Nacional', gross=2., orm=True, atlas=(2048, 1024, 512))
    allgemein(M)
    stein = dict(hell=.30, farbe=(1.04, 1., .93), schmutz=.5, var=.12, streifen=.5, patina=.05, dreck=(.10, .095, .085))
    stoffe_gotik(M, stein, gitterhell=.85)
    M.foto('schall', 'eu_fenster', 4.5, hell=.02, schmutz=.2, rau=.9)
    M.foto('tympanon', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .22})
    M.farbton('fenster_', (.025, .026, .03), rau=.4)
    M.farbton('zifferblatt', (.62, .62, .58), rau=.6)
    M.foto('tor', 'brown_planks_05', 1.6, kachel=False, einfarbig=True, hell=.055, farbe=(1.4, 1., .65), dichte=3.)
    M.foto('dach', 'Rock019', 3., einfarbig=True, hell=.24, farbe=(1., 1., 1.), schmutz=.5, var=.12, streifen=.5)
    M.foto('blei', 'Rock019', 3., einfarbig=True, hell=.22, schmutz=.4)
    M.farbton('unter', (.05, .05, .05), rau=.9)
    M.foto('sockel', 'eu_quader', 4.8, einfarbig=True, **{**stein, 'hell': .22})

    def netze(st):
        B = Gotik(M, 'bas%d' % st, st, hoch=1.2)
        for t in (TW, TO):
            turm(B, t)
        westfeld(B)
        schiff(B)
        querhaus(B)
        chor(B)
        N = B.N
        for i in range((7, 3, 1)[st]):                              # Freitreppe und Vorplatz
            k = i * 7 / (7, 3, 1)[st]
            N.quader(-34. - .4 * k, -38. - .4 * k, F - 3, 9.4 + .4 * k, -31., .02 - .17 * k, 'sockel', ohne='u')
        return [N, B.urbild()] if st == 0 and False else [N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Basílica del Voto Nacional', wikidata='Q2887014', sicht=5000, front=219.1, hoehe=2850.8,
             grund=[w(*p) for p in ((-36, -42), (10, -42), (10, 20), (10, 37), (8, 60), (-3, 72), (-3, 102), (-21, 102), (-21, 72), (-32, 60), (-34, 37), (-34, 20))])


# ---------- Weiße Kolonialbauten der Altstadt ----------
def weiss(M):
    allgemein(M)
    M.foto('putz', 'plastered_wall', 2.5, einfarbig=True, hell=.66, farbe=(1.03, 1., .94), schmutz=.35, var=.06, streifen=.4, dreck=(.30, .27, .22))
    M.foto('stein', 'plastered_wall', 2.5, einfarbig=True, hell=.60, farbe=(1.02, 1., .95), schmutz=.4, var=.05, streifen=.4, dreck=(.26, .24, .20))
    M.foto('sockel', 'sandstone_blocks_05', 2.6, einfarbig=True, hell=.17, farbe=(1.05, 1., .94), schmutz=.45, var=.14, streifen=.3)
    M.foto('dach', 'clay_roof_tiles_02', 2.5, einfarbig=True, hell=.16, farbe=(1.75, 1., .60), schmutz=.4, var=.16, patina=.1, streifen=.2)
    M.farbton('unter', (.10, .07, .05), rau=.9)
    M.foto('tuer', 'brown_planks_05', 1.6, kachel=False, einfarbig=True, hell=.06, farbe=(1.5, 1., .6), dichte=3.)
    M.foto('gruen', 'Rock019', 2., einfarbig=True, hell=.10, farbe=(.55, 1.15, .85), schmutz=.3, var=.18, rau=.5)
    M.foto('gitter', 'Rock019', 2., einfarbig=True, hell=.045, farbe=(.7, 1.1, 1.05), gitter=(4, 1., .20, .12), dichte=.5)
    docken(M, 'docke', .55, (1.02, 1., .95))


def carondelet_bau(B):
    st, N = B.st, B.N
    X0, X1, Y0, YW, Y1 = -37.3, 38.6, -13.1, -8.6, 17.
    xm = (X0 + X1) / 2
    a, b = (X0, Y0), (X1, Y0)
    L = X1 - X0
    T = 4.1                                                      # Höhe der Terrasse über dem Platz
    n = 20
    w = L / n
    ls = []
    for i in range(n):
        u = (i + .5) * w
        ls.append(eckig(u, F, 2.1, 2.95 - F, 'tuer', 'stein', .22, tief=.55, gross=i % 2 == 0))
    wand(B, a, b, F, T, 'sockel', ls)
    for s in 'enw':
        wand(B, *seite(X0, Y0, X1, Y1, s), F, T, 'sockel')
    B.kasten(a, b, -.1, L + .1, T - .3, T + .05, 0, .3, 'stein')
    flach(B, X0, Y0, X1, YW + .1, T + .05, 'sockel')
    # Eckbauten mit zwei Geschossen
    E = 7.6
    H = 11.
    balustrade(B, [(X0 + E, Y0 + .3), (X1 - E, Y0 + .3)], T + .05, 1.0, 'stein', zu=False)
    fen = lambda u, z, h, k=1.25: eckig(u, z, k, h, 'glas', 'stein', .25)
    for x0 in (X0, X1 - E):
        for s in 'sewn':
            c, d = seite(x0, Y0, x0 + E, YW + .5, s)
            l = math.dist(c, d)
            wand(B, c, d, T, H, 'putz', [fen(l * q, T + .9, 2.6) for q in ((.3, .7) if s == 's' else (.5,))])
            if st < 2 and s == 's':
                for u in (.35, l / 2, l - .35):
                    B.kasten(c, d, u - .3, u + .3, T, H, 0, .18, 'stein', ohne='uo')
                for q in (.3, .7):
                    B.kasten(c, d, l * q - 1., l * q + 1., T + 4.05, T + 4.3, 0, .4, 'stein')
    # Säulengang
    c, d = (X0 + E, YW), (X1 - E, YW)
    l = d[0] - c[0]
    m = 18
    wand(B, c, d, T, H, 'putz', [eckig(l * (i + .5) / m, T, 1.5, 3.3, 'tuer', 'stein', .22) for i in range(m)])
    for i in range(m + 1):
        if i == 0 or i == m or st == 2 and i % 2:
            continue
        saeule(B, X0 + E + l * i / m, Y0 + 1.05, T + .05, H - T - .05, .36, 'stein', art='dorisch', schlicht=True)
    N.flaeche([(X0, Y0 + .4, H + .01), (X0, YW, H + .01), (X1, YW, H + .01), (X1, Y0 + .4, H + .01)], 'putz')
    ring = [(X0, Y0 + .45), (X1, Y0 + .45), (X1, Y1), (X0, Y1)]
    for s in 'enw':
        c_, d_ = seite(X0, YW, X1, Y1, s)
        k = int(math.dist(c_, d_) / 5)
        wand(B, c_, d_, T, H, 'putz', [fen(math.dist(c_, d_) * (i + .5) / k, T + .9, 2.6) for i in range(k)])
    gebaelk(B, ring, H, 1.5, .6, 'stein')
    balustrade(B, ring, H + 1.5, 1.0, 'stein')
    flach(B, X0, Y0 + .4, X1, Y1, H + 1.5, 'sockel')
    # Zurückgesetztes Obergeschoss mit Ziegeldach
    x0, x1, y0 = X0 + 1.4, X1 - 1.4, YW - .4
    H2 = H + 5.6
    c, d = (x0, y0), (x1, y0)
    k = 22
    lu = [(x1 - x0) * (i + .5) / k for i in range(k)]
    wand(B, c, d, H + 1.4, H2, 'putz', [fen(u, H + 2.7, 1.7, 1.3) for u in lu if abs(u + x0 - xm) > 4.6])
    for s in 'enw':
        wand(B, *seite(x0, y0, x1, Y1 - 1., s), H + 1.4, H2, 'putz')
    B.kasten(c, d, 0, x1 - x0, H2 - .35, H2, 0, .45, 'stein')
    walm(B, x0 - .6, y0 - .7, x1 + .6, Y1 - .3, H2, H2 + 3., 6., 'dach', 'dach')
    # Mitte: Giebel über vier Säulen, darüber der Aufsatz mit Uhr, Glocke und Fahne
    p, q = (xm - 5.4, Y0 + .5), (xm + 5.4, Y0 + .5)
    N.quader(p[0], p[1], H + 1.4, q[0], y0 + .3, H + 2.2, 'stein', ohne='uo')
    giebelfeld(B, p, q, H + 2.2, 2.5, .5, 'stein')
    N.schraeg([(p[0], p[1], H + 2.2), (xm, p[1], H + 4.7), (xm, y0 + .3, H + 4.7), (p[0], y0 + .3, H + 2.2)][::-1], 'dach')
    N.schraeg([(xm, p[1], H + 4.7), (q[0], p[1], H + 2.2), (q[0], y0 + .3, H + 2.2), (xm, y0 + .3, H + 4.7)][::-1], 'dach')
    for i in (0, 1, 2, 3):
        saeule(B, xm - 4.8 + 3.2 * i, Y0 + .9, T + .05, H - T - .05, .46, 'stein', art='dorisch', schlicht=True)
    koerper(B, xm - 2.6, y0 - .5, xm + 2.6, y0 + 3., H + 3., H2 + 3.6, 'putz')
    e, f_ = (xm - 2.6, y0 - .5), (xm + 2.6, y0 - .5)
    B.kasten(e, f_, -.2, 5.4, H2 + 3.4, H2 + 3.8, -3.6, .3, 'stein')
    if st < 2:
        B.uhr(e, f_, 2.6, H2 + 1.9, .95, 'zifferblatt', 'eisen_')
        for u in (.4, 4.8):
            B.kasten(e, f_, u - .35, u + .35, H + 3., H2 + 3.4, 0, .2, 'stein', ohne='uo')
    rundgiebel(B, e, f_, 2.6, 2.2, H2 + 3.8, 1.5, .1, -.3, 'stein', 'putz', .4)
    N.quader(xm - .06, y0 + .4, H2 + 5., xm + .06, y0 + .52, H2 + 12., 'eisen_', ohne='u')
    for i, (mat, z0, z1) in enumerate((('gelb', 1.0, 2.), ('blau', .5, 1.), ('rot', 0., .5))):
        z = H2 + 9.8
        n_ = (6, 3, 1)[st]
        for j in range(n_):
            y_ = lambda t: y0 + .46 + .25 * math.sin(t * 5.) * t
            P = [(xm + .06 + 3. * t, y_(t), z + zz - .35 * t) for t, zz in ((j / n_, z0), ((j + 1) / n_, z0), ((j + 1) / n_, z1), (j / n_, z1))]
            N.flaeche(P, mat)
            N.flaeche(P[::-1], mat)


def carondelet(lib, aus):
    LA, LO, NO = -.219756, -78.512591, 309.5
    M = Mal('carondelet-palace', lib, aus, name='Palacio de Carondelet', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    weiss(M)
    M.farbton('zifferblatt', (.62, .62, .58), rau=.6)
    M.farbton('gelb', (.80, .52, .02), rau=.8)
    M.farbton('blau', (.01, .06, .32), rau=.8)
    M.farbton('rot', (.55, .015, .02), rau=.8)

    def netze(st):
        B = Bau(M, 'car%d' % st, st)
        carondelet_bau(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Palacio de Carondelet', wikidata='Q2745540', sicht=1500, front=129.5, hoehe=HOEHE['carondelet'],
             grund=[w(*p) for p in ((-38.5, -14.5), (39.8, -14.5), (39.8, 18), (-38.5, 18))])


def kathedrale_bau(B):
    st, N = B.st, B.N
    X0, X1, Y0, Y1 = -40.9, 38.6, -12., 14.
    H = 12.6
    a, b = (X0, Y0), (X1, Y0)
    L = X1 - X0
    xt = 1.                                                      # Seitenportal
    T0 = X1 - 7.4                                                # Turm an der Ecke zum Palast
    n = 9
    us = [L * (i + .5) / n for i in range(n)]
    f_ = lambda u: eckig(u, 5.4, 1.7, 3.0, 'dunkel', 'stein', .0)
    wand(B, a, b, F, H, 'putz', [f_(u) for u in us if abs(u + X0 - xt) > 6])
    for s in 'enw':
        l = math.dist(*seite(X0, Y0, X1, Y1, s))
        k = max(2, int(l / 8))
        wand(B, *seite(X0, Y0, X1, Y1, s), F, H, 'putz', [f_(l * (i + .5) / k) for i in range(k)] + ([bogen(l * .55, F, 3., 4. - F, 'tuer', .7, .4, st, gross=True)] if s == 'e' else []))
    sockel(B, a, b, 1.1, .14, 'sockel')
    if st < 2:
        for i in range(n + 1):
            u = min(max(L * i / n, .6), L - .6)
            B.kasten(a, b, u - .55, u + .55, F, H - .3, 0, .4, 'putz', ohne='uo')
    r = rechteck(X0, Y0, X1, Y1)
    gebaelk(B, r, H - .4, 1.3, .8, 'stein')
    # Dunkelgrüner durchbrochener Kranz mit kleinen Giebeln
    if st < 2:
        for i in range(4):
            p, q = r[i], r[(i + 1) % 4]
            l = math.dist(p, q)
            P = B.lage(p, q)
            k = round(l / 1.1)
            N.flaeche([P(0, H + .9, .4), P(l, H + .9, .4), P(l, H + 1.9, .4), P(0, H + 1.9, .4)], 'gitter', [(0, 0), (k, 0), (k, 1), (0, 1)])
            if i in (0, 1) and st == 0:
                for j in range(round(l / 8.8)):
                    u = l * (j + .5) / round(l / 8.8)
                    N.flaeche([P(u - 1.2, H + 1.7, .45), P(u + 1.2, H + 1.7, .45), P(u, H + 2.7, .45)], 'gruen')
                    N.flaeche([P(u + 1.2, H + 1.7, .3), P(u - 1.2, H + 1.7, .3), P(u, H + 2.7, .3)], 'gruen')
    # Ziegeldächer, Kuppeln mit grünen Ziegeln
    walm(B, X0 + .3, Y0 + .3, X1 - .3, Y1 - .3, H + .9, H + 5.2, 10., 'dach', 'dach')
    for x, y, rr, h in ((-12., 1., 4.6, 3.), (-26., 1., 2.6, 1.8), (17., 1., 2.6, 1.8)):
        z = H + 4.6
        B.eck([(rr, z - 1.4), (rr, z + h)], 'putz', (x, y))
        if st < 2:
            B.eck([(rr * 1.1, z + h - .3), (rr * 1.1, z + h)], 'stein', (x, y), zu=True)
            R = B.ringn(rr, (x, y))
            for i in range(8) if st == 0 else ():
                p, q = R[i], R[(i + 1) % 8]
                tafel(B, p, q, math.dist(p, q) / 2, z + h * .3, rr * .28, h * .5, 'dunkel', .03)
        kuppel(B, (x, y), halbkugel(rr * 1.04, z + h, rr * .85, rr * .16, 7), 'gruen', (24, 14, 8), 8 if rr > 3 else 0, .4, .12, 'putz')
        laterne(B, (x, y), rr * .2, z + h + rr * .82, rr * .32, 'putz', 'gruen', False)
    # Turm
    c = ((T0 + X1) / 2, Y0 + 3.7)
    t = 3.9
    koerper(B, c[0] - t, c[1] - t, c[0] + t, c[1] + t, H - 1., H + 5.6, 'putz')
    rt = rechteck(c[0] - t, c[1] - t, c[0] + t, c[1] + t)
    for i in range(4):
        p, q = rt[i], rt[(i + 1) % 4]
        if st < 2:
            for u in (.5, 2 * t - .5):
                B.kasten(p, q, u - .5, u + .5, H + .9, H + 5.2, 0, .3, 'stein', ohne='uo')
        scheibe(B, p, q, t, H + 3.2, .75, 'dunkel', .04, 14 if st == 0 else 8, 'stein' if st == 0 else None)
        giebelfeld(B, p, q, H + 5.6, 1.5, .4, 'stein')
    gebaelk(B, rt, H + 5., .7, .5, 'stein')
    B.eck([(4.1, H + 5.6), (3.7, H + 7.)], 'putz', c, zu=True)
    B.eck([(3.9, H + 7.), (3.9, H + 7.4)], 'stein', c, zu=True)
    B.eck([(2.9, H + 7.4), (2.9, H + 12.2)], 'putz', c)
    R = B.ringn(2.9, c)
    for i in range(8):
        p, q = R[i], R[(i + 1) % 8]
        l = math.dist(p, q)
        P = B.lage(p, q)
        if st < 2:
            k = [(-.5, H + 8.), (.5, H + 8.), (.5, H + 10.4), (.35, H + 10.8), (0, H + 11.), (-.35, H + 10.8), (-.5, H + 10.4)]
            N.flaeche([P(l / 2 + x, z, .05) for x, z in k], 'dunkel')
        if st == 0:
            for x in (-.62, .62):
                B.kasten(p, q, l / 2 + x - .1, l / 2 + x + .1, H + 7.8, H + 11.1, 0, .16, 'stein', ohne='u')
            zinnchen(B, c[0] + (p[0] - c[0]) * 1.24, c[1] + (p[1] - c[1]) * 1.24, H + 7.4, 1.5, 'stein')
    B.eck([(3.3, H + 12.2), (3.3, H + 12.6), (2.2, H + 13.1)], 'stein', c, zu=True)
    B.N.dreh([(1.75, H + 13.), (1.65, H + 13.4), (1.6, H + 15.6), (1.95, H + 15.8), (1.95, H + 16.1), (1.7, H + 16.2), (1.55, H + 17.3), (1.0, H + 18.3), (.35, H + 18.9), (.3, H + 19.4), (0, H + 19.6)][::1 if st == 0 else 2], 'stein', n=(16, 10, 6)[st], mitte=c, zu=False)
    B.kreuz(c[0], c[1], H + 19.4, 1.9, 'eisen_', .2)
    # Templete: Säulenportal mit Kuppel und halbrunder Treppe zum Platz
    y0, y1 = -20.4, Y0
    x0, x1 = xt - 4.55, xt + 4.55
    z0 = 1.5
    for s in 'sew':
        p, q = seite(x0, y0, x1, y1, s)
        l = math.dist(p, q)
        wand(B, p, q, z0, 8.2, 'sockel', [bogen(l / 2, z0, 3.6 if s == 's' else 3.2, 3.2, 'dunkel' if s != 's' else None, 1.0, .35, st, gross=True)])
    for x, s in ((x0 + 1.02, 1), (x1 - 1.02, -1)):                 # Innenwände
        N.flaeche([(x, y1, z0), (x, y0, z0), (x, y0, 8.), (x, y1, 8.)][::s], 'sockel')
    flach(B, x0, y0, x1, y1, z0 + .02, 'sockel')
    tafel(B, (x0 + 2.6, y1), (x1 - 2.6, y1), (x1 - x0 - 5.2) / 2, z0, 3., 4.6, 'tuer', .08)
    N.flaeche([(x0, y0, 8.), (x0, y1, 8.), (x1, y1, 8.), (x1, y0, 8.)], 'sockel')
    if st < 2:
        for x in (x0 + .55, x0 + 1.75, x1 - 1.75, x1 - .55):
            saeule(B, x, y0 - .5, z0, 6.5, .36, 'sockel', art='dorisch', schlicht=True)
    gebaelk(B, [(x0, y1), (x0, y0 - .5), (x1, y0 - .5), (x1, y1)], 8., 1.2, .5, 'sockel', zu=False)
    flach(B, x0, y0 - .5, x1, y1, 9.2, 'sockel')
    giebelfeld(B, (x0, y0 - .5), (x1, y0 - .5), 9.2, 1.7, .4, 'sockel')
    B.eck([(3.2, 9.2), (3.2, 10.8)], 'sockel', (xt, -16.4))
    B.N.dreh(halbkugel(3.3, 10.8, 2.6, 0, (7, 5, 3)[st]), 'sockel', n=(20, 12, 8)[st], mitte=(xt, -16.4), zu=False)
    n = (9, 4, 1)[st]
    for i in range(n):
        rr = 4.6 + .42 * (n - i) * 9 / n
        z = z0 * (i + 1) / n
        k = (16, 10, 6)[st]
        R = [(xt + rr * math.cos(math.pi * j / k), y0 - .2 - rr * math.sin(math.pi * j / k)) for j in range(k + 1)][::-1]
        N.flaeche([(x, y, z) for x, y in R], 'sockel')
        for p, q in zip(R, R[1:]):
            N.flaeche([(*p, z - z0 / n - (2.5 if i == 0 else 0)), (*q, z - z0 / n - (2.5 if i == 0 else 0)), (*q, z), (*p, z)], 'sockel')


def quito_cathedral(lib, aus):
    LA, LO, NO = -.2205, -78.512468, 214.4
    M = Mal('quito-cathedral', lib, aus, name='Catedral Metropolitana de Quito', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    weiss(M)

    def netze(st):
        B = Bau(M, 'qkath%d' % st, st)
        kathedrale_bau(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Catedral Metropolitana de Quito', wikidata='Q2942371', sicht=1500, front=34.4, hoehe=HOEHE['kathedrale'],
             grund=[w(*p) for p in ((-42, -13), (-5, -13), (-5, -24), (7, -24), (7, -13), (40, -13), (40, 15), (-42, 15))])


def merced_bau(B):
    st, N = B.st, B.N
    X0, X1, Y0, Y1 = -10., 17., -37.9, 36.7
    H = 13.5
    a, b = (X0, Y0), (X1, Y0)
    xm = 5.
    wand(B, a, b, F, H, 'putz', [bogen(xm - X0, F, 3.2, 4.4 - F, 'tuer', .8, .4, st, gross=True), bogen(xm - X0, 9., 1.8, 1.8, 'dunkel', .5, .3, st)])
    schauwand(B, a, b, xm - X0, [dict(z0=0, z1=7.4, w=4.4, s=(2.5, 3.8), r=.34, v=1.1), dict(z0=7.4, z1=12.6, w=3.2, s=(1.7, 2.7), r=.27, v=.8)], 'sockel')
    N.flaeche([(X0, Y0, H), (X1, Y0, H), (X1, Y0, H + 1.2), (xm + 4.5, Y0, H + 1.6), (xm, Y0, H + 5.), (xm - 4.5, Y0, H + 1.6), (X0, Y0, H + 1.2)], 'putz')
    kr = [(X1, H + 1.2), (xm + 4.5, H + 1.6), (xm, H + 5.), (xm - 4.5, H + 1.6), (X0, H + 1.2)]
    for (p, q), (r, s) in zip(kr, kr[1:]):
        N.flaeche([(p, Y0, q), (p, Y0 + .7, q), (r, Y0 + .7, s), (r, Y0, s)], 'stein')
    N.flaeche([(X0, Y0 + .7, H), (X1, Y0 + .7, H), (X1, Y0 + .7, H + 1.2), (xm + 4.5, Y0 + .7, H + 1.6), (xm, Y0 + .7, H + 5.), (xm - 4.5, Y0 + .7, H + 1.6), (X0, Y0 + .7, H + 1.2)][::-1], 'putz')
    n = 7
    L = Y1 - Y0
    for s in 'enw':
        p, q = seite(X0, Y0, X1, Y1, s)
        l = math.dist(p, q)
        k = n if s != 'n' else 2
        ls = [bogen(l * (i + .5) / k, 9., 1.5, 1.6, 'dunkel', .5, .2, st) for i in range(k)]
        if s == 'w':
            ls.append(bogen(l * .5, 1.6, 2.8, 3.8, 'tuer', .7, .4, st, gross=True))
        wand(B, p, q, F, H, 'putz', ls)
        sockel(B, p, q, 1.2, .14, 'sockel', [(l * .5, 4.)] if s == 'w' else ())
        if st < 2 and s != 'n':
            for i in range(k + 1):
                u = min(max(l * i / k, .7), l - .7)
                if s == 'w' and u > l - 11.:
                    continue
                B.kasten(p, q, u - .7, u + .7, F, H - 1.6, 0, 1.1, 'putz', ohne='u', fase=.8)
        if s == 'w':
            schauwand(B, p, q, l * .5, [dict(z0=1.6, z1=8., w=3.6, s=(2.2, 3.1), r=.28, v=.9)], 'sockel')
    gebaelk(B, [(X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)], H - .5, .9, .5, 'stein', zu=False)
    # Ziegeldach und Kuppeln
    B.sattel((X1 - X0) / 2, Y0 + .8, Y1, H + .4, H + 4.2, .3, .1, x=(X0 + X1) / 2, first='dach')
    N.flaeche([(X1, Y1, H), (X0, Y1, H), ((X0 + X1) / 2, Y1, H + 4.2)], 'putz')
    c = (3.5, 17.)
    koerper(B, c[0] - 6., 11., c[0] + 6., 23., H, H + 4.6, 'putz')
    flach(B, c[0] - 6., 11., c[0] + 6., 23., H + 4.6, 'dach')
    for x, y, r, z, h in ((c[0], c[1], 5.4, H + 4.6, 3.), (-5.6, -16., 2.4, H + .6, 1.6), (-5.6, -2., 2.4, H + .6, 1.6), (-5.6, 30., 2.4, H + .6, 1.6), (12.6, -16., 2.4, H + .6, 1.6), (12.6, -2., 2.4, H + .6, 1.6)):
        B.eck([(r, z), (r, z + h)], 'putz', (x, y))
        if st < 2:
            B.eck([(r * 1.1, z + h - .3), (r * 1.1, z + h)], 'stein', (x, y), zu=True)
        if st == 0:
            R = B.ringn(r, (x, y))
            for i in range(8):
                p, q = R[i], R[(i + 1) % 8]
                tafel(B, p, q, math.dist(p, q) / 2, z + h * .3, r * .26, h * .5, 'dunkel', .03)
        kuppel(B, (x, y), halbkugel(r * 1.03, z + h, r * .9, r * .14, 7), 'gruen', (24, 14, 8), 8 if r > 3 else 0, .4, .12, 'putz')
        laterne(B, (x, y), r * .2, z + h + r * .88, r * .34, 'putz', 'gruen', False)
    # Turm an der Straßenecke: schlichter Schaft, zwei Glockengeschosse, Kuppelhaube, vier Ecktürmchen
    x0, y0, t = X0 - .5, Y0 - .5, 9.
    x1, y1 = x0 + t, y0 + t
    ls = [eckig(t / 2, z, .9, 1.5, 'dunkel', 'stein', .15) for z in (7., 13., 19.)]
    koerper(B, x0, y0, x1, y1, F, 27., 'putz', {s: ls for s in 'senw'})
    r = rechteck(x0, y0, x1, y1)
    for z in (9.6, 18.):
        for i in range(4) if st < 2 else ():
            B.kasten(r[i], r[(i + 1) % 4], 0, t, z, z + .35, 0, .25, 'stein')
    gebaelk(B, r, 26., 1., .6, 'stein')
    flach(B, x0, y0, x1, y1, 27., 'putz')
    i = .5
    turmstube(B, x0 + i, y0 + i, x1 - i, y1 - i, 27., 34., 'putz', 2, 1.8, .5, pf=1., ges=.55)
    flach(B, x0 + i, y0 + i, x1 - i, y1 - i, 34.8, 'putz')
    c = ((x0 + x1) / 2, (y0 + y1) / 2)
    for p, q in r:
        zinnchen(B, c[0] + (p - c[0]) * .82, c[1] + (q - c[1]) * .82, 34.8, 3.4, 'putz')
    B.eck([(2.9, 34.8), (2.9, 39.2)], 'putz', c)
    R = B.ringn(2.9, c)
    for k in range(8) if st < 2 else ():
        p, q = R[k], R[(k + 1) % 8]
        tafel(B, p, q, math.dist(p, q) / 2, 35.6, .9, 2.6, 'dunkel', .04)
    B.eck([(3.3, 39.2), (3.3, 39.6)], 'stein', c, zu=True)
    kuppel(B, c, halbkugel(3., 39.6, 3.2, .4, 7), 'gruen', (20, 12, 8), 8, .35, .12, 'putz')
    laterne(B, c, .5, 42.6, 1.4, 'putz', 'gruen', False)


def la_merced(lib, aus):
    LA, LO, NO = -.218101, -78.513817, 310.6
    M = Mal('la-merced-quito', lib, aus, name='Iglesia de La Merced', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    weiss(M)

    def netze(st):
        B = Bau(M, 'mer%d' % st, st)
        merced_bau(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Basílica de La Merced', wikidata='Q5911147', sicht=2000, front=130.6, hoehe=HOEHE['merced'],
             grund=[w(*p) for p in ((-12, -39.5), (18.5, -39.5), (18.5, 38), (-12, 38))])


# Höhe von z = 0 über dem Meer, mit strecken-grund.ts am Eingang gemessen
HOEHE = dict(carondelet=2825.8, kathedrale=2824.6, merced=2836.0)


def circasiana_bau(B):
    """Triumphtor aus dunklem Andesit: ein Rundbogen, seitlich Säulenpaare vor Pfeilern mit Reliefs, Gebälk, Attika"""
    st, N = B.st, B.N
    X, Y, H = 8., 2.6, 9.2
    for s in 'sn':
        a, b = seite(-X, -Y, X, Y, s)
        P = B.lage(a, b)
        wand(B, a, b, F, H, 'stein', [bogen(X, F, 5., 4.6 - F, None, Y, .5, st, gross=True)])
        for q in (-1, 1):
            B.kasten(a, b, X + q * 5.4 - 2.5, X + q * 5.4 + 2.5, F, 1.5, 0, 1.3, 'glatt', ohne='u', fase=.1)
            B.kasten(a, b, X + q * 5.4 - 1.1, X + q * 5.4 + 1.1, 3.4, 7., 0, .16, 'glatt')
            if st < 2:
                N.flaeche([P(X + q * 5.4 + u, z, .3) for u, z in ((-.95, 3.55), (.95, 3.55), (.95, 6.85), (-.95, 6.85))], 'relief')
            for d in (-1.8, 1.8):
                x, y, _ = P(X + q * 5.4 + d, 0, .75)
                saeule(B, x, y, 1.5, H - 1.5, .42, 'glatt', art='dorisch', schlicht=False)
            B.kasten(a, b, X + q * 5.4 - 2.6, X + q * 5.4 + 2.6, H, H + 1.3, 0, 1.35, 'glatt')
    for s in 'ew':
        a, b = seite(-X, -Y, X, Y, s)
        wand(B, a, b, F, H, 'stein')
        B.kasten(a, b, -.1, 2 * Y + .1, F, 1.5, 0, .3, 'glatt', ohne='u', fase=.1)
        P = B.lage(a, b)
        N.flaeche([P(u, z, .06) for u, z in ((.7, 3.4), (2 * Y - .7, 3.4), (2 * Y - .7, 7.), (.7, 7.))], 'relief')
    r = rechteck(-X, -Y, X, Y)
    gebaelk(B, r, H, 1.4, .7, 'glatt')
    koerper(B, -X + .3, -Y + .3, X - .3, Y - .3, H + 1.4, H + 4., 'stein')
    for s in 'sn':
        a, b = seite(-X + .3, -Y + .3, X - .3, Y - .3, s)
        P = B.lage(a, b)
        l = math.dist(a, b)
        N.flaeche([P(u, z, .06) for u, z in ((1.2, H + 1.7), (l - 1.2, H + 1.7), (l - 1.2, H + 3.6), (1.2, H + 3.6))], 'relief')
    gebaelk(B, rechteck(-X + .3, -Y + .3, X - .3, Y - .3), H + 3.8, .6, .4, 'glatt', zahn=False)
    flach(B, -X + .3, -Y + .3, X - .3, Y - .3, H + 4.4, 'glatt')


def circasiana(lib, aus):
    LA, LO, NO = -.208108, -78.497286, 45.
    M = Mal('arco-de-la-circasiana', lib, aus, name='Arco de la Circasiana', gross=1.2, orm=True, atlas=(1024, 512, 256))
    allgemein(M)
    M.foto('stein', 'sandstone_blocks_05', 3., einfarbig=True, hell=.17, farbe=(1.06, 1., .95), schmutz=.5, var=.16, streifen=.4)
    M.foto('glatt', 'Rock019', 2.4, einfarbig=True, hell=.19, farbe=(1.05, 1., .94), schmutz=.5, var=.1, streifen=.45)
    M.foto('relief', 'Rock019', 1.3, einfarbig=True, hell=.20, farbe=(1.05, 1., .94), schmutz=.7, var=.25, streifen=.3, nk=2.6)

    def netze(st):
        B = Bau(M, 'cir%d' % st, st)
        circasiana_bau(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Arco de la Circasiana', sicht=900, front=225., grund=[w(*p) for p in ((-8.6, -4.2), (8.6, -4.2), (8.6, 4.2), (-8.6, 4.2))])

ALLE = {'basilica': basilica, 'carondelet': carondelet, 'kathedrale': quito_cathedral, 'merced': la_merced, 'circasiana': circasiana}

if __name__ == '__main__':
    a = argumente()
    for k in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[k](a[0], a[1])
