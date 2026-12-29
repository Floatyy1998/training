# Place de la Concorde: die beiden gleichen Schaufronten von Ange-Jacques Gabriel (Hôtel de la Marine und Hôtel de Crillon), je 92 m lang.
# Maße: Umrisse der Karte (Vorsprünge der Eckbauten), Höhen aus Fotos über die Fassadenlänge geeicht. Achsen: x entlang der Front, Front bei y = 0 nach -y, hinten y = 66.
import math
import sys

sys.path.insert(0, __file__.replace('\\', '/').rsplit('/', 1)[0])
from mark import Mal, argumente
from mark_bau import Figuren, balustrade, docken, eckig, front, gebaelk, giebelfeld, saeule, welt
from mark_paris4 import kalk, versetzt
from typ_kirchen import Bau, rund

XL, XP, XQ, XE, YT = 24.2, 27.6, 41.9, 45.9, 66.  # halbe Laube, Mittelteil des Eckbaus von bis, Ecke, Tiefe
ZA, ZK, ZG, ZB = 7.9, 18.4, 20.9, 22.3  # Laubenboden, Oberkante Säulen, Hauptgesims, Brüstung


def trophaee(N, x, y, z, st, gross=1.):
    """Waffenbündel auf der Attika: Harnisch mit Helm, Schilde und schräge Fahnen, als Haufen aus runden Körpern"""
    n, g = (9, 6, 4)[st], gross
    kugel = lambda m, r, h: N.dreh([(.05 * g, m[2] - h * .5), (r * .8, m[2] - h * .32), (r, m[2]), (r * .72, m[2] + h * .33), (.05 * g, m[2] + h * .5)], 'stein', n=n, mitte=(m[0], m[1]), zu=False)
    N.quader(x - 1.5 * g, y - .7 * g, z, x + 1.5 * g, y + .7 * g, z + .5 * g, 'stein', ohne='u')
    kugel((x, y, z + 1.25 * g), .55 * g, 1.6 * g)
    kugel((x, y, z + 2.25 * g), .28 * g, .6 * g)
    if st == 2:
        return
    for s in (-1, 1):
        kugel((x + s * .85 * g, y - .1, z + .85 * g), .5 * g, .95 * g)
        kugel((x + s * 1.4 * g, y, z + .62 * g), .32 * g, .6 * g)
        for w, l in ((28., 2.3), (52., 2.1)):  # Fahnenstangen mit Tuch
            a, d = math.radians(w), .01
            p, q = (x + s * .3 * g, z + .8 * g), (x + s * (.3 + l * math.sin(a)) * g, z + (.8 + l * math.cos(a)) * g)
            r = (q[0] - s * .25 * g, q[1] - .95 * g)
            for v, ob in ((-d, 1), (d, -1)):
                f = [(p[0], y + v, p[1]), (r[0], y + v, r[1]), (q[0], y + v, q[1])]
                N.flaeche(f if ob * s > 0 else f[::-1], 'stein')


def palastform(M, name, st, F=None):
    B = Bau(M, name, st, hoch=.9)
    N = B.N
    nah = st < 2
    fen = lambda u, z, b, h, **k: eckig(u, z, b, h, rahmen=.16, tief=.45, eisen='holz', sprosse='holz', **k)
    # --- Laube: elf Bögen, dahinter der Gang; darüber Säulen vor der zurückgesetzten Wand
    n, w = 11, 2 * XL / 11
    ar = lambda i, u: rund(u, .15, 2.6, 4.35, fuell='' if st == 0 else 'dunkel', rahmen=.3, tief=.95)
    front(B, (-XL, .5), (XL, .5), -1.5, ZA - .55, 'rustika', n, ar if nah else None, offen=True, sockel=False)
    if st == 2:
        P = B.lage((-XL, .5), (XL, .5))
        for i in range(n):
            u = (i + .5) * w
            N.flaeche([P(u - 1.3, .1, .06), P(u + 1.3, .1, .06), P(u + 1.3, 4.7, .06), P(u, 5.8, .06), P(u - 1.3, 4.7, .06)], 'dunkel')
    if st == 0:  # Gang hinter den Bögen
        front(B, (-XL, 5.4), (XL, 5.4), -.5, ZA - .55, 'putzwand', n, lambda i, u: eckig(u, .1, 2., 4.4, rahmen=.16, tief=.3, sprosse='holz'), offen=True, sockel=False)
        N.flaeche([(-XL, .5, 7.1), (-XL, 5.4, 7.1), (XL, 5.4, 7.1), (XL, .5, 7.1)], 'putzwand')
        for s in (-1, 1):  # Stirnwände des Gangs
            p, q = ((-XL, 5.4), (-XL, .5)) if s < 0 else ((XL, .5), (XL, 5.4))
            B.wand(q, p, 7.2, 'putzwand', [], z0=-.5, ecke=0., sockel=False)
        N.flaeche([(-XL, .4, .1), (XL, .4, .1), (XL, 5.4, .1), (-XL, 5.4, .1)], 'pflaster')
        for i in range(n):  # Schlussstein und Kämpfer
            u = (i + .5) * w
            B.kasten((-XL, .5), (XL, .5), u - .28, u + .28, 5.9, 7.0, 0., .22, 'stein')
        for i in range(n + 1):
            u = min(max(i * w, .5), 2 * XL - .5)
            B.kasten((-XL, .5), (XL, .5), u - .62, u + .62, 4.3, 4.6, 0., .12, 'stein')
    B.kasten((-XL, .5), (XL, .5), 0., 2 * XL, ZA - .55, ZA, -.2, .42, 'stein')
    N.flaeche([(-XL, .7, ZA), (XL, .7, ZA), (XL, 4.6, ZA), (-XL, 4.6, ZA)], 'pflaster')
    # Rückwand der Laube: hohe Fenster mit Verdachung, darüber kleinere
    lf = lambda i, u: [fen(u, ZA + .35, 1.75, 4.1), fen(u, ZA + 6.6, 1.5, 2.3)]
    front(B, (-XL, 4.6), (XL, 4.6), ZA, ZK, 'quader', n, lf if nah else None, pfeiler=.7, vor=.14, pmat='stein', offen=True, sockel=False)
    P = B.lage((-XL, 4.6), (XL, 4.6))
    for i in range(n):
        u = (i + .5) * w
        if st == 2:
            for z, b, h in ((ZA + .35, 1.75, 4.1), (ZA + 6.6, 1.5, 2.3)):
                N.flaeche([P(u - b / 2, z, .06), P(u + b / 2, z, .06), P(u + b / 2, z + h, .06), P(u - b / 2, z + h, .06)], 'glas')
        elif st == 0:
            B.kasten((-XL, 4.6), (XL, 4.6), u - 1.2, u + 1.2, ZA + 4.75, ZA + 5.05, 0., .34, 'stein', fase=.1)
            B.kasten((-XL, 4.6), (XL, 4.6), u - .95, u + .95, ZA + 5.35, ZA + 6.2, 0., .10, 'stein')
    N.flaeche([(-XL, .3, ZK - .01), (-XL, 4.6, ZK - .01), (XL, 4.6, ZK - .01), (XL, .3, ZK - .01)], 'stein')
    for i in range(1, n):
        x = -XL + i * w
        saeule(B, x, 1.0, ZA, ZK - ZA, .54)
        if st == 0:  # Deckenbalken von der Säule zur Wand
            N.quader(x - .4, 1.5, ZK - .55, x + .4, 4.6, ZK - .04, 'stein', ohne='on')
    for i in range(n):  # Brüstung zwischen den Säulen
        x = -XL + i * w
        balustrade(B, [(x + (.75 if i else 0.), .62), (x + w - (.75 if i < n - 1 else 0.), .62)], ZA, 1.0, zu=False, feld=3.4, d=.3)
    # --- Eckbauten: Rustikageschoss mit drei Türen, darüber vier Säulen, seitlich Nischen mit Rundbild
    for s in (-1, 1):
        S = lambda p, q: (p, q) if s > 0 else ((-q[0], q[1]), (-p[0], p[1]))
        m = lambda pts: [(s * x, y) for x, y in pts][::s]
        yv = -1.0  # Mittelteil steht vor
        unten = [((XL, .5), (XL, 0.)), ((XL, 0.), (XP, 0.)), ((XP, 0.), (XP, yv)), ((XP, yv), (XQ, yv)), ((XQ, yv), (XQ, 0.)), ((XQ, 0.), (XE, 0.)), ((XE, 0.), (XE, YT))]
        for a, b in unten:
            L = math.dist(a, b)
            if L < 1.2:
                B.wand(*S(a, b), ZA - .55, 'rustika', [], z0=-1.5, ecke=0., sockel=False)
            elif a[1] == yv:
                front(B, *S(a, b), -1.5, ZA - .55, 'rustika', 3, (lambda i, u: eckig(u, .12, 2.1, 4.5, rahmen=.2, tief=.7, fuell='dunkel', sprosse='holz')) if nah else None, offen=True, sockel=False)
            elif L > 20:
                front(B, *S(a, b), -1.5, ZA - .55, 'rustika', 14, (lambda i, u: rund(u, 1.1, 1.7, 2.9, rahmen=.2, tief=.4, sprosse='holz')) if st == 0 else None, offen=True, sockel=False)
            else:
                B.wand(*S(a, b), ZA - .55, 'rustika', [], z0=-1.5, ecke=0., sockel=False)
        ringu = m([(XL, .5), (XL, 0.), (XP, 0.), (XP, yv), (XQ, yv), (XQ, 0.), (XE, 0.), (XE, YT)])
        B.profil(ringu, [(0, ZA - .55), (.3, ZA - .45), (.3, ZA), (-.6 if nah else -.2, ZA + .02)], 'stein', False)
        # Obergeschosse: Mittelteil mit drei Achsen hinter den Säulen
        yw = .5
        ob = lambda i, u: [fen(u, ZA + .5, 1.85, 4.2), fen(u, ZA + 6.7, 1.6, 2.4)]
        a, b = S((XP, yw), (XQ, yw))
        front(B, a, b, ZA, ZK, 'quader', 3, ob if nah else None, offen=True, sockel=False)
        P, w3 = B.lage(a, b), (XQ - XP) / 3
        for i in range(3):
            u = (i + .5) * w3
            if st == 2:
                for z, bb, h in ((ZA + .5, 1.85, 4.2), (ZA + 6.7, 1.6, 2.4)):
                    N.flaeche([P(u - bb / 2, z, .06), P(u + bb / 2, z, .06), P(u + bb / 2, z + h, .06), P(u - bb / 2, z + h, .06)], 'glas')
            elif st == 0:
                B.kasten(a, b, u - 1.35, u + 1.35, ZA + 5.0, ZA + 5.35, 0., .4, 'stein', fase=.12)
                B.kasten(a, b, u - 1.1, u + 1.1, ZA + 5.6, ZA + 6.4, 0., .10, 'stein')
        N.flaeche([(x, y, ZA + .02) for x, y in m([(XP, yv), (XQ, yv), (XQ, yw), (XP, yw)])], 'pflaster')
        for i in range(4):
            x = XP + .75 + (XQ - XP - 1.5) * i / 3
            saeule(B, s * x, -.45, ZA, ZK - ZA, .54)
            if i < 3:
                x2 = XP + .75 + (XQ - XP - 1.5) * (i + 1) / 3
                p, q = S((x + .75, -.72), (x2 - .75, -.72))
                balustrade(B, [p, q], ZA, 1.0, zu=False, feld=3.4, d=.3)
        for a, b in (((XL, 0.), (XP, 0.)), ((XQ, 0.), (XE, 0.))):  # Eckfelder: Nische unten, Rundbild oben
            p, q = S(a, b)
            L = math.dist(p, q)
            B.wand(p, q, ZK, 'quader', [rund(L / 2, ZA + 1.5, 1.35, 2.2, fuell='stein', rahmen=.16, tief=.55)] if nah else [], z0=ZA, ecke=0., sockel=False)
            if nah:
                P = B.lage(p, q)
                nk = (16, 8)[st]
                for r0, r1, v0, v1 in ((1.0, 1.0, 0., .2), (1.0, .72, .2, .16), (.72, .0, .16, .22)):
                    for k in range(nk):
                        f = lambda r, v, j: P(L / 2 + r * math.cos(2 * math.pi * j / nk), ZA + 7.9 + 1.18 * r * math.sin(2 * math.pi * j / nk), v)
                        N.flaeche([f(r0, v0, k), f(r0, v0, k + 1), f(r1, v1, k + 1), f(r1, v1, k)] if r1 else [f(r0, v0, k), f(r0, v0, k + 1), P(L / 2, ZA + 7.9, v1)], 'stein')
                B.kasten(p, q, L / 2 - .9, L / 2 + .9, ZA + 4.9, ZA + 5.1, 0., .26, 'stein')
                B.kasten(p, q, L / 2 - .75, L / 2 + .75, ZA + 9.15, ZA + 9.4, 0., .2, 'stein')
        for x in (XL, XP, XQ):  # Wangen
            for a, b in ((((x, 4.6), (x, 0.)),) if x == XL else (((x, 0.), (x, yw)),) if x == XP else (((x, yw), (x, 0.)),)):
                B.wand(*S(a, b), ZK, 'quader', [], z0=ZA, ecke=0., sockel=False)
        # Seite an der Straße: vier Dreiviertelsäulen vorn, dann schlichte Fensterachsen
        a, b = S((XE, 0.), (XE, YT))
        front(B, a, b, ZA, ZK, 'quader', 15, (lambda i, u: [fen(u, ZA + .5, 1.7, 4.0), fen(u, ZA + 6.7, 1.5, 2.3)]) if st == 0 else None, offen=True, sockel=False)
        if st:
            P = B.lage(a, b)
            for i in range(15):
                for z, bb, h in ((1.1, 1.7, 3.4), (ZA + .5, 1.7, 4.0), (ZA + 6.7, 1.5, 2.3)):
                    u = (i + .5) * YT / 15
                    N.flaeche([P(u - bb / 2, z, .06), P(u + bb / 2, z, .06), P(u + bb / 2, z + h, .06), P(u - bb / 2, z + h, .06)], 'glas')
        # Giebel über dem Mittelteil und Trophäen auf den Ecken
        a, b = S((XP - .3, yv + .1), (XQ + .3, yv + .1))
        giebelfeld(B, a, b, ZG, 3.6, .55)
        if F:  # Figurengruppe im Giebelfeld: Mitte aufrecht, zum Rand hin sitzend kleiner
            for i, h in enumerate((1.0, 1.5, 2.1, 2.7, 2.1, 1.5, 1.0)):
                F.figur(s * (XP + XQ) / 2 + (i - 3) * 1.55, yv - .02, ZG + .3, h, 25. * (1 if i % 2 else -1), 1.5)
        d, yg = 7., yv - .4 if nah else yv + .1
        k, ue, hg = (XP + XQ) / 2, .85 if nah else .3, 3.95 if nah else 3.6  # in Stufe 2 ohne Überstand, sonst sähe man die Unterseite nicht
        N.flaeche([(x, y, z) for x, y, z in [(s * (XP - ue), yg, ZG), (s * k, yg, ZG + hg), (s * k, d, ZG + hg), (s * (XP - ue), d, ZG)][::s]], 'dach')
        N.flaeche([(x, y, z) for x, y, z in [(s * k, yg, ZG + hg), (s * (XQ + ue), yg, ZG), (s * (XQ + ue), d, ZG), (s * k, d, ZG + hg)][::s]], 'dach')
        for x in (XL + 1.7, XQ + 2.):
            N.quader(s * x - 1.7, -.2, ZG, s * x + 1.7, 1.6, ZB + .1, 'stein', ohne='u')
            trophaee(N, s * x, .7, ZB + .1, st)
    # --- Hauptgesims ringsum, Attika mit Brüstung, Dach
    vorn = [(-XE, 0.), (-XQ, 0.), (-XQ, -1.), (-XP, -1.), (-XP, 0.), (-XL, 0.), (-XL, .35), (XL, .35), (XL, 0.), (XP, 0.), (XP, -1.), (XQ, -1.), (XQ, 0.), (XE, 0.)]
    ring = vorn + [(XE, YT), (-XE, YT)]
    gebaelk(B, ring, ZK, ZG - ZK, .95)
    N.flaeche([(x, y, ZK - .02) for x, y in [(-XQ, -1.), (-XQ, .5), (-XP, .5), (-XP, -1.)]], 'stein')
    N.flaeche([(x, y, ZK - .02) for x, y in [(XP, -1.), (XP, .5), (XQ, .5), (XQ, -1.)]], 'stein')
    balustrade(B, [(-XL, .55), (XL, .55)], ZG, 1.35, zu=False, feld=w)
    for a, b in (((XE, 2.), (XE, YT)), ((XE, YT), (-XE, YT)), ((-XE, YT), (-XE, 2.))):
        B.kasten(a, b, 0., math.dist(a, b), ZG, ZG + .9, -.5, 0., 'stein', ohne='')
    B.wand((XE, YT), (-XE, YT), ZK, 'quader', [], z0=-1.5, ecke=0., sockel=False)
    N.flaeche([(x, y, ZG) for x, y in ring], 'dach')
    # Zinkdach hinter der Brüstung mit Schornsteinen
    x0, y0, x1, y1 = -XE + 3., 6., XE - 3., YT - 3.
    q = [(x0, y0, ZG), (x1, y0, ZG), (x1, y1, ZG), (x0, y1, ZG)]
    o = [(x0 + 4., y0 + 4., ZG + 2.), (x1 - 4., y0 + 4., ZG + 2.), (x1 - 4., y1 - 4., ZG + 2.), (x0 + 4., y1 - 4., ZG + 2.)]
    for i in range(4):
        j = (i + 1) % 4
        N.flaeche([q[i], q[j], o[j], o[i]], 'dach')
    N.flaeche(o, 'dach')
    for x, y in ((-33., 14.), (-21., 11.), (-8., 11.), (4., 11.), (17., 11.), (31., 14.), (-30., 40.), (0., 44.), (28., 40.)):
        N.quader(x - 1.1, y - .5, ZG + 1., x + 1.1, y + .5, ZG + 4.2, 'ziegelkamin', ohne='u')
    if nah:  # Fahnenmast
        N.dreh([(.09, ZG), (.05, ZG + 12.5), (.01, ZG + 12.6)], 'mast', n=6, mitte=(0., 1.6), zu=False)
        for v in (-1, 1):
            for i, mat in enumerate(('blau', 'weiss', 'rot')):
                f = [(.06 + i * .8, 1.6 + .02 * v + .16 * math.sin(i * 1.1), ZG + 10.6 - i * .10), (.06 + (i + 1) * .8, 1.6 + .02 * v + .16 * math.sin((i + 1) * 1.1), ZG + 10.5 - i * .10),
                     (.06 + (i + 1) * .8, 1.6 + .02 * v + .16 * math.sin((i + 1) * 1.1), ZG + 12.1 - i * .10), (.06 + i * .8, 1.6 + .02 * v + .16 * math.sin(i * 1.1), ZG + 12.2 - i * .10)]
                N.flaeche(f if v < 0 else f[::-1], mat)
    return N


def palaeste(lib, aus):
    # Achsen der Karte aus osm: Ursprung am Obelisken (48.865475, 2.321126, Achse 334), Fassadenmitten aus den Umrissen
    NORD = 25.4
    ost, west = versetzt(48.865475, 2.321126, 334., 175.35, 62.4), versetzt(48.865475, 2.321126, 334., 103.4, 152.2)
    M = Mal('hotel-de-la-marine', lib, aus, name='Hôtel de la Marine', gross=3., atlas=(2048, 1024, 512), orm=False, glatt=32.)
    kalk(M)
    docken(M)
    alt = dict(einfarbig=True, streu=True, schmutz=.42, var=.08, streifen=.4, patina=.06, kante=.012, dreck=(.20, .17, .125))
    M.foto('rustika', 'large_sandstone_blocks_01', 3.2, hell=.47, farbe=(1.14, 1., .76), **alt)
    M.farbton('putzwand', (.42, .36, .27), rau=.85, schmutz=.4, var=.1, streifen=.2, kante=0, dichte=.4)
    M.farbton('pflaster', (.33, .31, .28), rau=.85, schmutz=.4, var=.14, streifen=0, kante=0, dichte=.3)
    M.farbton('ziegelkamin', (.33, .16, .10), rau=.85, schmutz=.5, var=.2, streifen=.3, kante=0, dichte=.4)
    M.farbton('mast', (.60, .60, .58), rau=.5, schmutz=.2, var=.05, streifen=0, kante=0, dichte=.3)
    for n, c in (('blau', (.01, .03, .17)), ('weiss', (.70, .70, .69)), ('rot', (.42, .012, .015))):
        M.farbton(n, c, rau=.8, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.6)
    for st in (0, 1, 2):
        F = Figuren(M, 'stein', (420, 110, 0))
        N = palastform(M, 'gabriel%d' % st, st, F)
        M.stufe(st, [N, F.netz(st)] if st < 2 else [N])
    um = [(-XE - .3, -1.5), (XE + .3, -1.5), (XE + .3, YT + 1.), (-XE - .3, YT + 1.)]
    r = lambda ort, tief: [welt(ort[0], ort[1], NORD)(x, min(y, tief)) for x, y in um]
    M.fertig(ost[0], ost[1], NORD, name_lokal='Hôtel de la Marine', deckt=['hotel-de-la-marine'], sicht=1600, grund=r(ost, 99.),
             auch=[{'id': 'hotel-de-crillon', 'name': 'Hôtel de Crillon', 'lat': west[0], 'lon': west[1], 'nord': NORD, 'grund': r(west, 99.)}])


ALLE = {'gabriel': palaeste}

if __name__ == '__main__':
    a = argumente()
    for w_ in a[2:] or ALLE:
        ALLE[w_](a[0], a[1])
