# Bautypen Türme der Altstädte: turm_gotisch (Stadtturm, Mitteleuropa: Quader, Umgang mit Ecktürmchen, steiles Walmdach aus Schiefer), turm_gotisch_tor (dasselbe mit Durchfahrt, Brückenturm und Stadttor),
# wehrturm_eckig, wehrturm_rund (Bergfried und Mauerturm), turm_campanile (frei stehender Glockenturm, Italien und Iberien). Achsen: x quer zum Weg, y längs (die Durchfahrt läuft entlang y), z oben, Boden z 0.
# Aufruf: blender -b --factory-startup -P typ_tuerme.py -- <Texturensammlung> <Ausgabeordner> [Namen ...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from typ_kirchen import MOENCH, ROM_ZIEGEL, SCHIEFER, UNTEN, Bau, backe, rund, stoffe, tuer  # noqa: E402


def spitz(u, z, b, h, fuell='glas', gewaende='stein', rahmen=.2, **kw):
    q = dict(u=u, z=z, b=b, h=h, bogen='spitz', fuell=fuell, gewaende=gewaende, rahmen=rahmen)
    if fuell == 'glas':
        q['eisen'] = 'blei'
    return {**q, **kw}


def ring4(w, d, x=0., y=0.):
    """Rechteck gegen den Uhrzeigersinn: Seite 0 nach Süden (-y), 1 Osten, 2 Norden, 3 Westen"""
    return [(x - w, y - d), (x + w, y - d), (x + w, y + d), (x - w, y + d)]


def block(B, a, b, u0, u1, z0, z1, d, mat, ohne=''):
    """Freistehendes Mauerstück der Dicke d auf der Wand a -> b, außen bündig: von allen Seiten geschlossen; ohne: u unten, o oben, s Seiten"""
    P, f = B.lage(a, b), B.N.flaeche
    f([P(u0, z0), P(u1, z0), P(u1, z1), P(u0, z1)], mat)
    f([P(u1, z0, -d), P(u0, z0, -d), P(u0, z1, -d), P(u1, z1, -d)], mat)
    if 's' not in ohne:
        f([P(u0, z0, -d), P(u0, z0), P(u0, z1), P(u0, z1, -d)], mat)
        f([P(u1, z0), P(u1, z0, -d), P(u1, z1, -d), P(u1, z1)], mat)
    if 'o' not in ohne:
        f([P(u0, z1), P(u1, z1), P(u1, z1, -d), P(u0, z1, -d)], mat)
    if 'u' not in ohne:
        f([P(u0, z0, -d), P(u1, z0, -d), P(u1, z0), P(u0, z0)], mat)


def zinnen(B, ring, z, mat, breit=1.15, luecke=.8, bruest=.95, hoch=1.15, d=.5):
    """Brüstung mit Zinnen um einen Ring; fern nur die Brüstung in halber Höhe der Zinnen"""
    n = len(ring)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        L = math.dist(a, b)
        block(B, a, b, 0, L, z, z + bruest + (hoch * .55 if B.st == 2 else 0), d, mat, 'us')
        if B.st == 2:
            continue
        k = max(1, round((L + luecke) / (breit + luecke)))
        w = (L - (k - 1) * luecke) / k if L > breit else L
        for j in range(k):
            block(B, a, b, j * (w + luecke), j * (w + luecke) + w, z + bruest, z + bruest + hoch, d, mat, 'u')


def gotisch(M, name, st, tor=False):
    B = Bau(M, name, st, hoch=1.1)
    N = B.N
    W, D, HT = (6.3, 5.3, 31.) if tor else (5.4, 5.4, 31.)  # halbe Breite, halbe Tiefe, Boden des Umgangs
    q = ring4(W, D)
    stock = [(0., 11.6), (11.6, 20.8), (20.8, HT)]
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        L = math.dist(a, b)
        c, vorn = L / 2, i % 2 == 0
        for k, (z0, z1) in enumerate(stock if B.auf or tor and vorn else [(0., HT)]):
            ls = []
            if k == 0 and tor and vorn:
                ls = [dict(u=c, z=-1.4, b=6.4, h=5.8, bogen='spitz', steil=.62, fuell=None, tief=D, fein=(7, 5, 4)[st], **({'gewaende': 'stein', 'rahmen': .42} if st == 0 else {}))]
            elif k == 0 and i == 0:
                ls = [tuer(c, 1.7, 2.5, bogen='spitz', gewaende='stein', rahmen=.3, tief=.7), spitz(c, 7.0, .7, 1.4, fuell='dunkel', rahmen=.16)]
            elif k == 0:
                ls = [spitz(c, z, .32, 1.2, fuell='dunkel', gewaende=None, bogen='recht') for z in (3.4, 7.4)]
            elif k == 1:
                ls = [spitz(c + s * L * .19, z0 + 2.6, 1.35, 3.1, masswerk='stein', tief=.45) for s in (-1, 1)] if vorn else [spitz(c, z0 + 3.0, 1.1, 2.6, masswerk='stein', tief=.45)]
            else:
                ls = [spitz(c + s * L * .2, z0 + 3.2, 1.5, 3.3, fuell='laden', masswerk='stein', tief=.5) for s in (-1, 1)]
            if st == 2 and not (tor and vorn and k == 0):
                ls = []
            z0w = None if k == 0 else z0
            if st == 2 and tor and vorn and k == 0:
                N.wand(a, b, UNTEN + 1.6, z1, 'quader', ls, plan=M.plan((b[1] - a[1], a[0] - b[0], 0.)), fein=4)
            else:
                B.wand(a, b, z1, 'quader', ls, z0=z0w, lai='quader', sockel=not (tor and vorn), ecke=.0)
            if B.auf:
                for u in (.62, L - .62):  # Eckstreben, nach oben schlanker
                    B.kasten(a, b, u - .62, u + .62, UNTEN if k == 0 else z0 + .3, z1 - .05, 0., (.62, .44, .28)[k], 'quader', ohne='u', fase=.25)
                if k and st == 0:  # Blendleisten zwischen den Fenstern
                    for u in ((c,) if len(ls) > 1 else ()):
                        B.kasten(a, b, u - .16, u + .16, z0 + 1.4, z1 - 1.5, 0., .16, 'stein', ohne='u', fase=.2)
                    B.kasten(a, b, 1.3, L - 1.3, z0 + 1.6, z0 + 1.85, 0., .14, 'stein', ohne='lr', fase=.1)
    if B.auf:
        for z in (11.6, 20.8):
            B.gesims(ring4(W + .30, D + .30), z, 'stein', .26, .5)
            N.flaeche([(x, y, z + .5) for x, y in ring4(W + .3, D + .3)], 'stein')
            N.flaeche([(x, y, z - .17) for x, y in ring4(W + .3, D + .3)][::-1], 'stein')  # Untersicht: zwischen Wand und Gesims schaut man von unten sonst in die Platte
    # Umgang auf Konsolen, Zinnen, Boden
    A = .75
    g = ring4(W + A, D + A)
    B.profil(q, [(0, HT - 1.5), (.25, HT - 1.2), (.3, HT - .8), (A, HT - .3), (A, HT + .12)] if st == 0 else [(0, HT - 1.4), (A, HT - .3), (A, HT + .12)], 'stein')
    if st == 0:
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            L = math.dist(a, b)
            n = round(L / 1.25)
            for j in range(1, n):
                u = L * j / n
                B.kasten(a, b, u - .17, u + .17, HT - 1.65, HT - .3, 0., .6, 'stein', ohne='o')
    N.flaeche([(x, y, HT + .12) for x, y in g], 'stein')
    zinnen(B, g, HT + .12, 'quader', 1.05, .75, .9, 1.0, .42)
    # Ecktürmchen mit spitzem Helm
    nr = (8, 8, 6)[st]
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        m = (sx * (W + A - .75), sy * (D + A - .75))
        B.eck([(.3, HT - 3.0), (.95, HT - 1.5), (1.05, HT - .6), (1.05, HT + 4.4)] if st < 2 else [(.05, HT - 2.6), (1.05, HT - .9), (1.05, HT + 4.4)], 'quader', m, nr)
        if st == 0:
            r8 = B.ringn(1.05, m)
            for i in range(8):
                a, b = r8[i], r8[(i + 1) % 8]
                B.kasten(a, b, .27, .6, HT + 2.2, HT + 3.6, -.01, .012, 'laden', ohne='lro')
            B.profil(r8, [(0, HT + 4.0), (.16, HT + 4.3), (.16, HT + 4.5), (0, HT + 4.6)], 'stein')
        B.eck([(1.0, HT + 4.4), (1.24, HT + 4.4), (.92, HT + 5.4), (.42, HT + 8.2), (.03, HT + 11.2)] if st == 0 else [(1.0, HT + 4.35), (1.24, HT + 4.4), (.03, HT + 11.2)] if st else [(1.24, HT + 4.4), (.03, HT + 11.2)], 'dach', m, nr)
        if st < 2:
            N.dreh([(0, HT + 11.0), (.17, HT + 11.2), (.2, HT + 11.35), (.03, HT + 11.6), (.02, HT + 12.4), (0, HT + 12.4)], 'gold', n=6, mitte=m, zu=False)
    # steiles Walmdach mit kurzem First quer zum Weg
    w, d, z, fi = W - .75, D - .75, HT + .12, HT + 15.4
    if B.auf:
        for i in range(4):
            r = ring4(w, d)
            B.wand(r[i], r[(i + 1) % 4], z + 1.5, 'quader', z0=z, sockel=False)
    f = max(1.6, w * .42)
    k, t = z + (1.5 if B.auf else 0), .3
    e = ring4(w + t, d + t)
    F = [(-f, 0., fi), (f, 0., fi)]
    for pkt in ([(*e[0], k), (*e[1], k), F[1], F[0]], [(*e[1], k), (*e[2], k), F[1]], [(*e[2], k), (*e[3], k), F[0], F[1]], [(*e[3], k), (*e[0], k), F[0]]):
        B.dach(pkt, (0,), 'dach', 'unter', .14)
    if st == 0:
        B.first((-f, 0, fi), (f, 0, fi), 'blei', .2)
        for i, (px, py) in enumerate(((0., -1.), (0., 1.))):  # Gauben in den großen Dachflächen
            h0, h1 = k + 2.6, k + 4.6
            tiefe = lambda h: (d + t) * (1 - (h - k) / (fi - k))
            y0 = tiefe(h0)
            a, b = ((-.8, -y0), (.8, -y0)) if py < 0 else ((.8, y0), (-.8, y0))
            B.wand(a, b, h1 - .4, 'quader', [spitz(.8, h0 + .3, .7, .55, fuell='laden', gewaende=None, tief=.15)], z0=h0 - .3, sockel=False)
            for s in (-1, 1):
                p = [(s * .8, py * y0, h0 - .3), (s * .8, py * tiefe(h1), h1 - .4), (s * .8, py * y0, h1 - .4)]
                N.flaeche(p[::-1] if s * py > 0 else p, 'quader')
                p = [(s * 1.0, py * (y0 + .15), h1 - .55), (s * 1.0, py * (tiefe(h1) - .1), h1 - .55), (0, py * (tiefe(h1 + 1.) - .1), h1 + 1.1), (0, py * (y0 + .15), h1 + 1.1)]
                B.dach(*((p, (0, 3)) if s * py < 0 else (p[::-1], (2, 3))), 'dach', 'unter', .05)  # mit Untersicht: der Überstand vor dem Giebel ist von unten zu sehen
            p = [(-.8, py * y0, h1 - .4), (.8, py * y0, h1 - .4), (0, py * y0, h1 + 1.0)]
            N.flaeche(p if py < 0 else p[::-1], 'quader')
    for s in (-1, 1):
        if st < 2:
            N.dreh([(0, fi - .2), (.12, fi), (.32, fi + .35), (.32, fi + .55), (.05, fi + .9), (.025, fi + 2.4), (0, fi + 2.4)], 'gold', n=8, mitte=(s * f, 0.), zu=False)
    return N


def eckig(M, name, st):
    """Bergfried: glatter Schaft aus Bruchstein, Schlitze, hoch gelegener Eingang, Zinnen und niedriges Zeltdach dahinter"""
    B = Bau(M, name, st, hoch=.9)
    N, W, HT = B.N, 3.9, 20.
    q = ring4(W, W)
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        ls = [tuer(W, 1.1, 1.6, z=5.6, rahmen=.24, tief=.6), rund(W, 13.5, .3, 1.1, fuell='dunkel', gewaende=None)] if i == 0 else [dict(u=W + .8 * (i - 2), z=z, b=.26, h=1.2, bogen='recht', fuell='dunkel', tief=.45, gewaende=None) for z in (4.5, 9.8)]  # seitlich neben der Schallöffnung darüber: Öffnungen einer Wand dürfen sich in der Breite nicht überlappen, außer sie stehen genau übereinander
        ls.append(rund(W, 16.6, .9, 1.1, fuell='dunkel', rahmen=.18))
        B.wand(a, b, HT, 'bruch', sorted(ls, key=lambda l: l['z']) if B.auf else [], lai='stein', ecke=.0)
        if st == 0:  # Eckquader
            for j, z in enumerate([.9 + .62 * k for k in range(30)]):
                w = .85 if j % 2 else .5
                for u0, u1 in ((0, w), (2 * W - (1.35 - w), 2 * W)):
                    B.kasten(a, b, u0, u1, z, min(HT, z + .58), 0., .03, 'stein', ohne='' if z < 5 else 'o')  # von unten sieht man die Unterseiten, nah am Boden auch die Oberseiten
    A = .45
    g = ring4(W + A, W + A)
    B.profil(q, [(0, HT - .9), (A, HT - .15), (A, HT + .1)], 'bruch')
    B.bogenfries(q[0], q[1], .1, 2 * W - .1, HT - 1.3, 'stein', .9, .16)
    for i in (1, 2, 3):
        B.bogenfries(q[i], q[(i + 1) % 4], .1, 2 * W - .1, HT - 1.3, 'stein', .9, .16)
    N.flaeche([(x, y, HT + .1) for x, y in g], 'stein')
    zinnen(B, g, HT + .1, 'bruch', 1.2, .8, .95, 1.1, .5)
    e = [(x, y, HT + 1.4) for x, y in ring4(W - .5, W - .5)]
    for i in range(4):
        B.dach([e[i], e[(i + 1) % 4], (0, 0, HT + 5.4)], (0,), 'dach', 'unter', .14)
    if B.auf:
        for i in range(4):
            r = ring4(W - .8, W - .8)
            B.wand(r[i], r[(i + 1) % 4], HT + 1.6, 'bruch', z0=HT + .1, sockel=False)
        N.dreh([(0, HT + 5.3), (.12, HT + 5.45), (.03, HT + 5.7), (.02, HT + 6.9), (0, HT + 6.9)], 'blei', n=6, zu=False)
    return N


def runder(M, name, st):
    """Runder Mauerturm: leicht geböschter Schaft, Bogenfries, Zinnenkranz und Kegeldach"""
    B = Bau(M, name, st)
    N, n, R, HT = B.N, (28, 18, 10)[st], 4.2, 17.
    N.dreh([(R * 1.12, UNTEN), (R * 1.10, .4), (R * 1.03, 3.2), (R, 6.), (R, HT - 1.1), (R + .5, HT - .3), (R + .5, HT + .1)], 'bruch', n=n, zu=False)
    if B.auf:
        for z, w0 in ((4.6, .2), (9.4, 1.9), (9.4, 4.2), (13.2, .9), (13.2, 3.1), (13.2, 5.3)):
            c, s = math.cos(w0), math.sin(w0)
            a, b = (c * (R + .03) + s * .16, s * (R + .03) - c * .16), (c * (R + .03) - s * .16, s * (R + .03) + c * .16)
            B.kasten(a, b, 0, .32, z, z + 1.25, -.25, 0., 'dunkel')
            for u0, u1, za, zb in ((-.18, 0, z - .15, z + 1.4), (.32, .5, z - .15, z + 1.4), (0, .32, z + 1.25, z + 1.4), (0, .32, z - .15, z)):
                B.kasten(a, b, u0, u1, za, zb, -.3, .06, 'stein')
    if st == 0:
        k = 22
        for i in range(k):  # Kragsteine
            w = 2 * math.pi * (i + .5) / k
            c, s = math.cos(w), math.sin(w)
            a, b = (c * R + s * .16, s * R - c * .16), (c * R - s * .16, s * R + c * .16)
            B.kasten(a, b, 0, .32, HT - 1.55, HT - .5, -.1, .46, 'stein', ohne='o')
    r = [(math.cos(2 * math.pi * i / n) * (R + .5), math.sin(2 * math.pi * i / n) * (R + .5)) for i in range(n)]
    N.flaeche([(x, y, HT + .1) for x, y in r], 'stein')
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]
        L = math.dist(a, b)
        block(B, a, b, 0, L, HT + .1, HT + (1. if st < 2 else 1.6), .45, 'bruch', 'us')
        if st < 2 and i % 2 == 0:
            block(B, a, b, 0, L, HT + 1., HT + 2.1, .45, 'bruch', 'u')
    N.dreh([(R - .8, HT + .1), (R - .8, HT + 1.6)], 'bruch', n=n, zu=False)
    N.dreh([(R - .4, HT + 1.35), (R - .45, HT + 1.5), (.05, HT + 7.2)], 'dach', n=n, zu=False)
    if B.auf:
        N.dreh([(0, HT + 7.0), (.14, HT + 7.15), (.03, HT + 7.5), (.02, HT + 8.6), (0, HT + 8.6)], 'blei', n=6, zu=False)
    return N


def glockenturm(M, name, st):
    """Frei stehender Campanile: Backstein, Ecklisenen, Bogenfriese, nach oben mehr Klangarkaden, flaches Zeltdach"""
    B = Bau(M, name, st, hoch=.8)
    N, T, HT = B.N, 3.3, 34.5
    q = ring4(T, T)
    stock = [(0., 9.4), (9.4, 15.8), (15.8, 22.2), (22.2, 28.2), (28.2, HT)]
    ark = {2: (1, 1.1), 3: (2, 1.05), 4: (3, 1.0)}
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        for k, (z0, z1) in enumerate(stock if B.auf else [(0., HT)]):
            ls = ([tuer(T, 1.2, 2.0, rahmen=.24, tief=.5)] if i == 0 else [rund(T, 4.4, .35, 1.3, fuell='dunkel', gewaende=None)]) if k == 0 else [rund(T, z0 + 2., .4, 1.4, fuell='dunkel', gewaende=None)] if k == 1 else []
            if k in ark:
                m, w = ark[k]
                ls = [rund(T + (j - (m - 1) / 2) * (w + .28), z0 + 1.4, w, 2.5 if k < 4 else 2.7, fuell='dunkel', gewaende=None, tief=.7) for j in range(m)]
            B.wand(a, b, z1, 'ziegel', ls if B.auf else [], z0=None if k == 0 else z0, lai='ziegel', ecke=.0)
            if not B.auf:
                continue
            for u in (.48, 2 * T - .48):
                B.kasten(a, b, u - .48, u + .48, (z0 + .3) if k else B.hoch, z1 - .02, 0., .14, 'ziegel', ohne='uo')
            B.bogenfries(a, b, .96, 2 * T - .96, z1 - .9, 'ziegel', .78, .14)
            if k in ark and st == 0:
                m, w = ark[k]
                for j in range(m - 1):
                    u = T + (j - (m - 2) / 2) * (w + .28)
                    B.kasten(a, b, u - .12, u + .12, z0 + 1.4, z0 + 3.6, 0., .04, 'marmor', ohne='uo')
                    B.kasten(a, b, u - .22, u + .22, z0 + 3.6, z0 + 3.95, -.4, .1, 'marmor')
    for z0, z1 in stock:
        if st < 2:
            B.profil(q, [(.14, z1 - .12), (.24, z1 - .02), (.24, z1 + .1), (.34, z1 + .18), (.34, z1 + .28), (0, z1 + .4)] if st == 0 else [(0, z1 - .1), (.34, z1 + .16), (.34, z1 + .28), (0, z1 + .4)], 'ziegel')
    e = [(x, y, HT + .24) for x, y in ring4(T + .5, T + .5)]
    for i in range(4):
        B.dach([e[i], e[(i + 1) % 4], (0, 0, HT + 4.2)], (0,), d=.12)
    B.kreuz(0, 0, HT + 4.3, 2., 'blei', .2)
    return N


def stadttor(M, name, st):
    """Stadttor einer Kleinstadt: breiter Torturm aus Bruchstein, Durchfahrt entlang y, zwei Geschosse, steiles Walmdach"""
    B = Bau(M, name, st, hoch=.8)
    N, W, D, HT = B.N, 4.9, 3.7, 14.2
    q = ring4(W, D)
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        L = math.dist(a, b)
        vorn = i % 2 == 0
        tor = [dict(u=L / 2, z=-1.4, b=5., h=4.3, bogen='rund', fuell=None, tief=D, fein=(7, 5, 4)[st], **({'gewaende': 'stein', 'rahmen': .4} if st == 0 else {}))] if vorn else []
        if st == 2:
            N.wand(a, b, UNTEN + 1.6 if vorn else UNTEN, HT, 'bruch', tor, plan=M.plan((b[1] - a[1], a[0] - b[0], 0.)), fein=4)
            continue
        B.wand(a, b, 7.2, 'bruch', tor or [dict(u=L / 2, z=3.4, b=.26, h=1.1, bogen='recht', fuell='dunkel', tief=.45, gewaende=None)], lai='bruch', sockel=not vorn, ecke=.0)
        ls = [rund(L / 2 + s * L * .22, 9.4, .85, 1.35, rahmen=.17) for s in ((-1, 1) if vorn else (0,))]
        B.wand(a, b, HT, 'bruch', ls, z0=7.2, lai='stein', ecke=.0)
        B.bogenfries(a, b, .5, L - .5, HT - 1.0, 'stein', .8, .13)
        if st == 0:
            for j, z in enumerate([(.0 if vorn else .8) + .6 * k for k in range(23)]):
                w = .8 if j % 2 else .48
                for u0, u1 in ((0, w), (L - (1.28 - w), L)):
                    if z + .56 < HT - 1.:
                        B.kasten(a, b, u0, u1, z, z + .56, 0., .03, 'stein', ohne='' if z < 5 else 'o')
            if vorn:  # Wappentafel über dem Tor
                B.kasten(a, b, L / 2 - .55, L / 2 + .55, 7.75, 9.1, 0., .1, 'stein')
    B.gesims(q, 7.1, 'stein', .12, .26)  # Gurt um den ganzen Turm, an den Ecken geschlossen
    B.gesims(q, HT, 'stein', .3, .3)
    f, t, k, fi = W - D * .72, .45, HT + .12, HT + 7.6
    e = ring4(W + t, D + t)
    F = [(-f, 0., fi), (f, 0., fi)]
    for pkt in ([(*e[0], k), (*e[1], k), F[1], F[0]], [(*e[1], k), (*e[2], k), F[1]], [(*e[2], k), (*e[3], k), F[0], F[1]], [(*e[3], k), (*e[0], k), F[0]]):
        B.dach(pkt, (0,), 'dach', 'unter', .14)
    if st == 2:
        N.flaeche([(x, y, k) for x, y in e[::-1]], 'unter')
    if st == 0:
        B.first(F[0], F[1], 'blei', .18)
    for s in (-1, 1):
        if st < 2:
            N.dreh([(0, fi - .1), (.16, fi + .15), (.03, fi + .4), (.02, fi + 1.4), (0, fi + 1.4)], 'blei', n=6, mitte=(s * f, 0.), zu=False)
    return N


SANDSTEIN = lambda M: lambda n: M.foto(n, 'sandstone_blocks_08', 3.0, einfarbig=True, hell=.20, farbe=(1.16, 1., .76), schmutz=.6, var=.16, streifen=.55, moos=.08, patina=.3, kante=.014, dreck=(.055, .05, .042))
BRUCH = lambda M: lambda n: M.foto(n, 'castle_wall_slates', 3.0, hell=.27, farbe=(1.14, 1., .80), schmutz=.45, var=.12, streifen=.4, moos=.2, patina=.25, kante=.014, dreck=(.09, .08, .06))


def _gotisch(tor):
    def bau(lib, aus):
        k = 'turm_gotisch_tor' if tor else 'turm_gotisch'
        backe(k, 'Brückenturm' if tor else 'Stadtturm', lib, aus, lambda M, name, st: gotisch(M, name, st, tor),
              lambda M: stoffe(M, 'quader', 'stein', 'dach', 'unter', 'blei', 'glas', 'holz', 'laden', 'dunkel', 'gold', quader=SANDSTEIN(M), dach=SCHIEFER(M),
                               stein=lambda n: M.foto(n, 'sandstone_blocks_05', 2.0, hell=.24, farbe=(1.14, 1., .78), schmutz=.55, var=.12, streifen=.45, moos=.1, kante=.015, dreck=(.07, .062, .05))),
              b=12.6 if tor else 10.8, t=10.6 if tor else 10.8, h=48.8, **({'enge': [{'a': [0., -5.3], 'b': [0., 5.3], 'frei': 3.2, 'hoch': 8.3}]} if tor else {}))
    return bau


def _wehr(k, name, form, b, h, t=0., **meta):
    return lambda lib, aus: backe(k, name, lib, aus, form, lambda M: stoffe(M, 'bruch', 'stein', 'dach', 'unter', 'blei', 'glas', 'holz', 'laden', 'dunkel', bruch=BRUCH(M), dach=SCHIEFER(M)), b=b, t=t or b, h=h, **meta)


def _campanile(lib, aus):
    backe('turm_campanile', 'Campanile', lib, aus, glockenturm,
          lambda M: stoffe(M, 'ziegel', 'marmor', 'stein', 'dach', 'first', 'unter', 'blei', 'holz', 'laden', 'dunkel', ziegel=ROM_ZIEGEL(M), dach=MOENCH(M),
                           marmor=lambda n: M.farbton(n, (.56, .53, .47), rau=.6, schmutz=.5, var=.1, streifen=.3, kante=.01)), b=6.6, t=6.6, h=40.8)


ALLE = {'turm_gotisch': _gotisch(False), 'turm_gotisch_tor': _gotisch(True), 'wehrturm_eckig': _wehr('wehrturm_eckig', 'Bergfried', eckig, 7.8, 26.9), 'wehrturm_rund': _wehr('wehrturm_rund', 'Runder Wehrturm', runder, 9.4, 25.6), 'turm_campanile': _campanile,
        'stadttor': _wehr('stadttor', 'Stadttor', stadttor, 9.8, 23.2, 7.4, enge=[{'a': [0., -3.7], 'b': [0., 3.7], 'frei': 2.5, 'hoch': 5.4}])}

if __name__ == '__main__':
    a = argumente()
    for n in a[2:] or ALLE:
        ALLE[n](a[0], a[1])
