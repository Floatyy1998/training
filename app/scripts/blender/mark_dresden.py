# Dresden: Katholische Hofkirche, Frauenkirche, Semperoper, Zwinger. Umrisse, Höhen und Standorte der Figuren aus der Karte, Formen aus Fotos (S/mark/europa/ref).
# Aufruf: blender -b --factory-startup -P mark_dresden.py -- <Texturensammlung> <Ausgabeordner> [hofkirche,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Barock, buv, figurensatz, kappe, spiegel, stoffe_barock, wandlage, weltpunkt  # noqa: E402

TIEF = -2.5


def boden(ring, h, rand=3., saum=25.):
    """Baugrund: Sperrfläche für Kartenhäuser und eingeebnetes Gelände in Höhe des Wegs daneben (das Höhenmodell trägt die Dächer als Hügel)"""
    return dict(grund=ring, hoehe=h, eben={'ring': ring, 'hoehe': h, 'rand': rand, 'saum': saum})


def nahe(B, *a):
    return B.st == 0


# ---------- Hofkirche ----------
HX = .2                                                        # Achse der Kirche in x
HP = [-26.3, -21., -14.4, -7.6, -.3, 6.6, 13.6, 20., 25.7]     # Pfeiler der Langseiten (Figuren stehen genau darüber)
HB = [(3.4, -46.6), (7., -44.), (7.9, -41.6), (10.4, -40.1), (13.4, -39.9), (15.9, -41.3), (17.9, -39.6), (21.8, -35.9), (23.5, -34.3), (23.4, -28.3)]
HE = [(23.5, 26.8), (23.5, 33.9), (21.9, 35.6), (18.2, 39.2), (16.2, 41.2), (14.3, 39.6), (10.2, 39.7), (8.4, 42.8), (5.4, 45.), (4.4, 47.2)]
HO = [(4.4, -30.4), (8., -27.9), (10.3, -24.5), (11.1, -19.), (11.1, 18.), (10.4, 20.6), (8.2, 24.2), (4.9, 26.3)]  # Hochschiff
HOP = [-16.7, -9.4, -2.3, 4.8, 12.]
G0, G1, O0, O1 = 12.2, 15., 33.6, 36.7                          # Gebälk unten und oben


def unterring(st):
    m = []
    for y in HP if st == 0 else ():
        m += [(26., y - 1.35), (26.9, y - .95), (26.9, y + .95), (26., y + 1.35)]
    if st:
        m = [(26.3, -27.4), (26.3, 26.6)]
    return spiegel(HB + ([(26., -27.4)] if st else [(23.6, -27.7)]) + m[(0 if st else 1):] + HE, HX) if st else spiegel(HB + m + HE, HX)


def hof_unten(B):
    st = B.st
    ring = unterring(st)
    n = len(ring)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        l = math.dist(a, b)
        dx, dy = (b[1] - a[1]) / l, (a[0] - b[0]) / l
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        diag = min(abs(abs(dx) - .7), abs(abs(dy) - .7)) < .06 and 4.6 < l < 6 and abs(m[0]) > 15
        fen = []
        if l > 50:  # Langseite in der Ferne in einem Stück
            for y0, y1 in zip(HP, HP[1:]):
                u = abs((y0 + y1) / 2 - a[1])
                fen += [dict(u=u, z=2.7, b=2.9, h=6.6, art='bogen')]
        elif diag:
            pass
        elif l > 3.9 and st < 2 and not (abs(m[0] - HX) < 1 and m[1] > 40):
            br = min(2.9, l * .62)
            fen = [dict(u=l / 2, z=2.7, b=br, h=br * 2.25, art='bogen', tief=.55)]
        P = B.fwand(a, b, TIEF, G0, fen)
        if st < 2:
            for f in fen:
                g = f['b'] * .62
                B.tafel(P, 'oval', f['u'] - g / 2, f['u'] + g / 2, 10.0 - g / 2, 10.0 + g / 2, .05)
                if st == 0:
                    B.rundgiebel(P, f['u'], f['b'] * .42, 2.7 + f['h'] - .1, .45, .42, n=3)
        # Sockel
        if st == 0:
            B.q([P(0, TIEF, .22), P(l, TIEF, .22), P(l, 1.9, .22), P(0, 1.9, .22)], 'quader', plan=B.M.plan((dx, dy, 0)))
            B.q([P(0, 1.9, .22), P(l, 1.9, .22), P(l, 2.15, 0), P(0, 2.15, 0)], 'stein')
        # Pilaster: auf den Vorsprüngen und beiderseits der übrigen Felder
        if st < 2 and l < 50:
            if abs(l - 1.9) < .05:
                B.pilaster(P, l / 2, 2.15, G0, 1.55, .12)
            elif l > 3.9:
                for u in (.62, l - .62):
                    B.pilaster(P, u, 2.15, G0, 1.05, .16)
        elif st == 1:
            for y in HP:
                B.pilaster(P, abs(y - a[1]), 2.15, G0, 1.9, .5)
        if diag and st < 2:  # Nische mit Figur
            nische(B, P, l / 2, 3.0, 1.15, 4.6, 1.0, 2.9)
            B.tafel(P, 'oval', l / 2 - .85, l / 2 + .85, 9.2, 10.9, .05)
            B.rundgiebel(P, l / 2, 1.5, 8.2, .55, .5, n=3)
    B.gebaelk(ring, G0, G1, .75, ranke=False)
    posten = [(HX + s * 26., y) for s in (1, -1) for y in HP]
    ecken = [(3.2, -45.9), (5.9, -44.), (7.4, -41.), (16., -40.2), (21.6, -34.9), (22.3, 32.9), (18.6, 36.7), (16.4, 39.3)]
    posten += [(HX + s * x, y) for s in (1, -1) for x, y in ecken]
    innen = [(x - (.55 if x > HX else -.55), y) for x, y in ring]
    B.balustrade(ring if st else innen, G1, 1.45, True, posten if st == 0 else (), pb=1.15)
    for x, y in posten:
        w = math.degrees(math.atan2(x - HX, -(y + 2) * .55))
        if abs(y) < 27:
            w = 90. if x > 0 else -90.
        B.statue(x, y, G1 + 1.5, 3.1, w)
    # Pultdach rund um das Hochschiff
    ob = spiegel(HO, HX)
    dachring(B, ring, ob, G1 + .05, 19.4)


def stufe(M, st, N, kaefig):
    """Stufe festlegen. Mittlere und ferne Stufen backen aus Stufe 0 und dazu aus sich selbst: wo die nahe Fläche tiefer liegt als die eigene, trifft der Strahl die eigene statt einer Rückseite dahinter"""
    kappe(N, (10 ** 6, 7950, 990)[st], fern=st == 2)
    if not st:
        M.nahnetz = N
    M.stufe(st, N, quelle=[M.objekt(M.nahnetz, 'nah%d' % st), M.objekt(N, 'selbst%d' % st)] if st and hasattr(M, 'objekt') else None, kaefig=kaefig[st])


def dachring(B, aussen, innen, z0, z1, unten='dach', oben='zink'):
    """Dachfläche zwischen zwei Ringen: jeder äußere Punkt läuft zum nächsten Punkt des inneren Rings"""
    mitte = lambda r: (sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))
    n, k = len(aussen), len(innen)

    def lot(p):  # nächster Punkt auf dem inneren Ring
        b = None
        for i in range(k):
            a, c = innen[i], innen[(i + 1) % k]
            dx, dy = c[0] - a[0], c[1] - a[1]
            t = max(0., min(1., ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
            q = (a[0] + dx * t, a[1] + dy * t)
            d = math.dist(p, q)
            if b is None or d < b[0]:
                b = (d, q)
        return b[1]
    L = [lot(p) for p in aussen]
    for i in range(n):
        a, b, c, d = aussen[i], aussen[(i + 1) % n], L[(i + 1) % n], L[i]
        if math.dist(c, d) < .02 and B.st:
            B.N.schraeg([(*a, z0), (*b, z0), (*c, z1)], unten)
        else:
            m1, m2 = [(p[0] + (q[0] - p[0]) * .8, p[1] + (q[1] - p[1]) * .8) for p, q in ((a, d), (b, c))]
            zm = z0 + (z1 - z0) * .62
            if B.st == 0:
                B.N.schraeg([(*a, z0), (*b, z0), (*m2, zm), (*m1, zm)], unten)
                B.N.schraeg([(*m1, zm), (*m2, zm), (*c, z1)] + ([] if math.dist(c, d) < .02 else [(*d, z1)]), oben)
            else:
                B.N.schraeg([(*a, z0), (*b, z0), (*c, z1), (*d, z1)], unten)


def nische(B, P, u, z, w, h, tief, fig):
    """Halbrunde Nische (halbe Breite w, Höhe h bis zum Kämpfer) mit Muschel und Standbild, als dunkle Mulde vor der Wand gebaut"""
    n = 5 if B.st == 0 else 2
    v = .10
    um = [(-w, z)] + [(-w * math.cos(math.pi / 2 * k / 3), z + h + w * math.sin(math.pi / 2 * k / 3)) for k in range(4)]
    um += [(-x, y) for x, y in um[-2::-1]]
    r = w * 1.32
    au = [(-r, z - .3)] + [(-r * math.cos(math.pi / 2 * k / 3), z + h + r * math.sin(math.pi / 2 * k / 3)) for k in range(4)]
    au += [(-x, y) for x, y in au[-2::-1]]
    for (a, b, c, d) in zip(au, au[1:], um[1:], um):  # Rahmen steht vor der Wand
        B.q([P(u + a[0], a[1], .45), P(u + d[0], d[1], .45), P(u + c[0], c[1], .45), P(u + b[0], b[1], .45)], 'stein')
        B.q([P(u + a[0], a[1], .45), P(u + b[0], b[1], .45), P(u + b[0], b[1], 0), P(u + a[0], a[1], 0)], 'stein')
        B.q([P(u + d[0], d[1], .45), P(u + d[0], d[1], .03), P(u + c[0], c[1], .03), P(u + c[0], c[1], .45)], 'stein')
    B.q([P(u - x, y, .03) for x, y in um], 'dunkel')
    B.q([P(u - w, z, .45), P(u + w, z, .45), P(u + w, z, .03), P(u - w, z, .03)], 'stein')
    B.kasten(P(0, 0)[:2], P(1, 0)[:2], u - w * 1.3, u + w * 1.3, z - .75, z - .02, 0., .75, 'stein')
    if B.st == 0:
        x, y, _ = P(u, 0, .32)
        ox, oy = P(0, 0, 1)[0] - P(0, 0, 0)[0], P(0, 0, 1)[1] - P(0, 0, 0)[1]
        B.statue(x, y, z, fig, math.degrees(math.atan2(ox, -oy)))


def hof_oben(B):
    st = B.st
    ring = spiegel(HO, HX)
    n = len(ring)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        l = math.dist(a, b)
        fen, us = [], []
        if l > 30:
            ys = [-19.] + HOP + [18.] if a[1] < b[1] else ([-19.] + HOP + [18.])[::-1]
            for y0, y1 in zip(ys, ys[1:]):
                if abs(y1 - y0) > 5:
                    fen.append(dict(u=abs((y0 + y1) / 2 - a[1]), z=21.6, b=3.3, h=6.9, art='bogen', tief=.6))
            us = [abs(y - a[1]) for y in HOP]
        elif l > 3.6 and st < 2:
            br = min(3., l * .62)
            fen, us = [dict(u=l / 2, z=21.8, b=br, h=br * 2.1, art='bogen', tief=.6)], [.45, l - .45]
        P = B.fwand(a, b, 16., O0, fen)
        if st < 2:
            for f in fen:
                g = f['b'] * .66
                B.tafel(P, 'oval', f['u'] - g / 2, f['u'] + g / 2, 30.9 - g / 2, 30.9 + g / 2, .05)
                if st == 0:
                    B.rundgiebel(P, f['u'], f['b'] * .44, 21.7 + f['h'], .5, .45, n=3)
            for u in us:
                B.pilaster(P, u, 20.4, O0, 1.5 if l > 30 else .9, .35)
    B.gebaelk(ring, O0, O1, .7, ranke=False)
    posten = [(HX + s * 11., y) for s in (1, -1) for y in HOP] + [(HX + s * x, y) for s in (1, -1) for x, y in ((9.7, -24.4), (4.1, -30.), (10.2, 20.2), (4.6, 25.9))]
    B.balustrade(ring, O1, 1.5, True, posten if st == 0 else (), pb=1.1)
    for x, y in posten:
        w = (90. if x > 0 else -90.) if abs(y) < 18 else math.degrees(math.atan2(x - HX, -y * .4))
        B.statue(x, y, O1 + 1.55, 3.2, w)
    # flaches Walmdach
    z0, zf = O1 + .1, 42.2
    f0, f1 = (HX, -20.), (HX, 16.)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        o = lambda p: f0 if p[1] < -15 else f1
        pts = [(*a, z0), (*b, z0), (*o(b), zf)] + ([(*o(a), zf)] if o(a) != o(b) else [])
        B.N.schraeg(pts, 'dach')


def turmstufe(B, c, z0, z1, rx, ry, w, offen, sr, sockel=1.4, bogen=.62, saeulen=4):
    """Offenes Turmgeschoss: vier schräge Pfeiler mit Säulen davor, dazwischen Rundbögen. rx, ry: Abstand der Pfeiler, w: ihre Breite"""
    N, st = B.N, B.st
    for ix in (1, -1):
        for iy in (1, -1):
            l = math.hypot(rx, ry)
            d = (ix * rx / l, iy * ry / l)
            m = (c[0] + ix * rx, c[1] + iy * ry)
            B.sockel_(*m, z0, z1, w, d, 'quader')
            q = (-d[1], d[0])
            if st < 2:
                for s, t in ((-.62, .95), (.62, .95)) + (((-1.25, .1), (1.25, .1)) if st == 0 and saeulen == 4 else ()):
                    x, y = m[0] + q[0] * s * w + d[0] * t * w * .8, m[1] + q[1] * s * w + d[1] * t * w * .8
                    if st == 0:
                        B.sockel_(x, y, z0, z0 + sockel, sr * 2.9, d)
                    B.saeule(x, y, z0 + sockel, z1, sr, n=7)
    if st < 2:  # Bögen zwischen den Pfeilern
        for (x0, y0), (x1, y1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            a, b = (c[0] + x0 * rx, c[1] + y0 * ry), (c[0] + x1 * rx, c[1] + y1 * ry)
            L = math.dist(a, b)
            P = B.lage(a, b)
            h = L / 2 - w * .55
            zs = z0 + (z1 - z0) * bogen
            n = 4 if st == 0 else 2
            bo = [(L / 2 - h * math.cos(math.pi * k / (2 * n)), zs + h * math.sin(math.pi * k / (2 * n))) for k in range(2 * n + 1)]
            for v, s in ((w * .32, 1), (-w * .32, -1)):
                for l_ in ([(L / 2 - h, zs)] + bo[1:n + 1] + [(L / 2, z1), (L / 2 - h, z1)], [(L / 2 + h, z1), (L / 2, z1)] + bo[n:2 * n] + [(L / 2 + h, zs)]):
                    B.q([P(x, z, v) for x, z in l_][::s], 'quader')
            for (xa, za), (xb, zb) in zip(bo, bo[1:]) if st == 0 else ():
                B.q([P(xb, zb, w * .32), P(xa, za, w * .32), P(xa, za, -w * .32), P(xb, zb, -w * .32)], 'stein')


def achtring(c, rx, ry, k=.55):
    """Achteckiger Turmgrundriss mit halben Breiten rx, ry; k: Anteil der geraden Seiten"""
    return [(c[0] + x, c[1] + y) for x, y in ((rx * k, -ry), (rx, -ry * k), (rx, ry * k), (rx * k, ry), (-rx * k, ry), (-rx, ry * k), (-rx, -ry * k), (-rx * k, -ry))]


def hof_turm(B):
    N, st, c = B.N, B.st, (HX, 40.6)
    # Portalbau im Erdgeschoss: Säulen, Tür, Wappen
    a, b = (HX + 4.4, 47.2), (HX - 4.4, 47.2)
    P = B.lage(a, b)
    if st < 2:
        B.tafel(P, 'tuer', 2.6, 6.2, 1.2, 8.8, .06)
        for u in (1.0, 7.8):
            x, y, _ = P(u, 0, .9)
            B.sockel_(x, y, TIEF, 2.4, 1.7)
            B.saeule(x, y, 2.4, G0, .62, n=10)
            B.kasten(a, b, u - .9, u + .9, G0, G1, 0., 1.7, 'stein')
        B.rundgiebel(P, 4.4, 2.3, 8.9, .8, .7)
        B.tafel(P, 'kartusche', 2.9, 5.9, 9.4, 12.1, .08)
        for i in range(4 if st == 0 else 1):  # Stufen
            t = 3.2 - i * .55
            B.kasten(a, b, 1.6 - t * .3, 7.2 + t * .3, TIEF, .30 * (i + 1), 0., t, 'stein', ohne='u')
    # Untergeschoss des Turms bis 31 m
    r1 = achtring(c, 7., 5.6, .52)
    for i in range(8):
        a, b = r1[i], r1[(i + 1) % 8]
        l = math.dist(a, b)
        gerade = i % 2 == 1 or i in (3, 7)
        f = [dict(u=l / 2, z=19.4, b=min(3.6, l * .62), h=8.2, art='bogen', tief=.9)] if abs(a[0] - b[0]) < .01 or abs(a[1] - b[1]) < .01 else []
        P = B.fwand(a, b, 12., 28.4, f)
        if st < 2:
            if not f:
                nische(B, P, l / 2, 20.6, .85, 3.2, .8, 2.6)
            for u in (.55, l - .55):
                x, y, _ = P(u, 0, .55)
                B.sockel_(x, y, 15., 18.6, 1.25, ((b[0] - a[0]) / l, (b[1] - a[1]) / l))
                B.saeule(x, y, 18.6, 28.4, .46, n=8)
    r1b = achtring(c, 7.9, 6.5, .54)
    B.gebaelk(r1b if st < 2 else r1, 28.4, 31., .7, ranke=False)
    N.flaeche([(x, y, 31.) for x, y in r1b], 'stein')
    B.balustrade(achtring(c, 7.6, 6.2, .54), 31., 1.3, True)
    # erstes offenes Geschoss
    turmstufe(B, c, 31., 44., 3.9, 3.7, 1.9, True, .42, 2.0)
    r2 = achtring(c, 6.4, 5.6, .56)
    B.gebaelk(r2, 43.6, 46., .75, ranke=False)
    N.flaeche([(x, y, 46.02) for x, y in r2], 'stein')
    N.flaeche([(x, y, 43.6) for x, y in r2[::-1]], 'stein')
    if st < 2:
        for i, (x, y) in enumerate(achtring(c, 6.6, 5.6, .55)):
            B.sockel_(x, y, 46., 46.9, .9)
            B.statue(x, y, 46.9, 2.6, math.degrees(math.atan2(x - c[0], -(y - c[1]))))
            x2, y2 = c[0] + (x - c[0]) * 1.02, c[1] + (y - c[1]) * 1.02
            if st == 0:
                B.sockel_(x2, y2, 31., 32.4, 1.)
                B.statue(x2, y2, 32.4, 2.7, math.degrees(math.atan2(x - c[0], -(y - c[1]))))
    # zweites offenes Geschoss über geschlossener Brüstung
    r3 = achtring(c, 4.4, 4.4, .52)
    for i in range(8):
        B.fwand(r3[i], r3[(i + 1) % 8], 46., 50.4, [])
    N.flaeche([(x, y, 50.4) for x, y in r3], 'stein')
    turmstufe(B, c, 50.4, 61.4, 2.55, 2.55, 1.35, True, .33, .9, .66)
    r4 = achtring(c, 4.0, 4.0, .5)
    B.gebaelk(r4, 61.2, 63.4, .55, ranke=False)
    N.flaeche([(x, y, 63.4) for x, y in r4], 'stein')
    N.flaeche([(x, y, 61.2) for x, y in r4[::-1]], 'stein')
    if st < 2:
        for ix in (1, -1):
            for iy in (1, -1):
                x, y = c[0] + ix * 3.1, c[1] + iy * 3.1
                N.dreh([(.42, 63.4), (.30, 64.3), (.62, 65.2), (.50, 65.9), (.16, 66.3), (.30, 66.8), (0., 67.6)] if st == 0 else [(.4, 63.4), (.6, 65.2), (0, 67.6)], 'kupfer', n=6 if st == 0 else 4, mitte=(x, y), zu=False)
    # Haube: geschweifter Fuß, Zwiebel, schlanker Hals, Kugel und Kreuz
    B.eck([(2.5, 63.4), (2.3, 65.6), (2.55, 65.9), (2.55, 66.3)], 'stein', c)
    p = [(2.4, 66.3), (1.5, 67.), (1.25, 67.7), (1.75, 68.4), (2.35, 69.5), (2.40, 70.4), (1.95, 71.5), (1.1, 72.5), (.72, 73.6), (.62, 75.6), (.80, 75.9), (.42, 76.4), (.22, 78.2)]
    N.dreh(p if st == 0 else p[::2] + [(.22, 78.2)] if st == 1 else [(1.4, 66.3), (2.4, 70.), (.6, 74.), (.1, 80.)], 'kupfer', n=(14, 8, 5)[st], mitte=c, zu=False)
    if st < 2:
        N.dreh([(0, 78.), (.55, 78.5), (.68, 79.), (.55, 79.5), (0, 80.)], 'gold', n=8, mitte=c, zu=False)
        N.quader(c[0] - .08, c[1] - .08, 79.9, c[0] + .08, c[1] + .08, 83.3, 'gold', ohne='u')
        N.quader(c[0] - .8, c[1] - .07, 81.3, c[0] + .8, c[1] + .07, 81.5, 'gold')


RUSS = dict(ab=.47, bis=.72, zu=.80, hoch=0.)


def elbsand(**w):
    """Verwitterter Elbsandstein: Schwarz sitzt in weichen, mehrere Steine großen Flächen, in Regenbahnen und dort, wo Gesimse und Nischen den Regen abhalten; freie Flächen wäscht er hell. hoch: so viel mehr je Meter Höhe"""
    def f(k, c):
        r = {**RUSS, **w}
        schutz = k.math('SUBTRACT', 1., k.ritzen(2.6))
        s = k.plus(k.mal(k.rauschen(.11, 4, versatz=41.), .34), k.mal(k.rauschen(.42, 3, versatz=47.), .22))
        s = k.plus(s, k.mal(k.rauschen(1.1, 3, sx=1, sy=.07, versatz=17.), .22))
        s = k.plus(s, k.plus(k.mal(schutz, .42), k.mal(k.y, r['hoch'])))
        if r.get('fuss'):                                             # Sockel fast schwarz, wie auf den Fotos der Hofkirche
            s = k.plus(s, k.spanne(k.y, .8, 3.4, r['fuss'], 0., weich=True))
        for a, b, zu, rand in r.get('zonen', ()):                    # schwarze Bänder: Gesims mit Brüstung, der ganze Turm
            s = k.plus(s, k.mal(k.spanne(k.y, a - rand, a, 0., zu, weich=True), k.spanne(k.y, b, b + .5, 1., 0., weich=True)))
        return k.mix(k.spanne(s, r['ab'], r['bis'], 0., r['zu'], weich=True), c, (.045, .038, .030))
    return f


SANDSTEIN = dict(hell=.40, farbe=(1.17, 1., .74), schmutz=.45, var=.16, streifen=.45, patina=.16, kante=0, dreck=(.050, .043, .034))


HOFRUSS = ((14.3, 16.6, .24, .8), (36., 38.4, .22, .8), (40., 99., .22, 4.))    # Brüstungen unten und oben, Turm
SEMPERRUSS = ((.0, 8.8, .10, .1), (16.6, 18.7, .22, .7), (24., 25.6, .19, .6))   # Erdgeschoss, Hauptgesims, Aufbau


def hofkirche(lib, aus):
    lat, lon, nord = 51.053502, 13.737352, 64.
    M = Mal('dresden-cathedral', lib, aus, name='Katholische Hofkirche', gross=2.4, atlas=(2048, 1024, 512))
    stoffe_barock(M, {**SANDSTEIN, 'hell': .73, 'schmutz': .38, 'streifen': .40, 'farbe': (1.20, 1., .72), 'mehr': elbsand(ab=.355, bis=.62, zu=.87, hoch=.0018, fuss=.26, zonen=HOFRUSS)}, quader=('eu_elbfleck', 9.6), dach=dict(hell=.085, farbe=(.98, 1., .98), schmutz=.3, var=.14, streifen=.3, patina=.18, kante=0), figur=(.085, .075, .062))
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, **{**SANDSTEIN, 'hell': .63, 'schmutz': .38, 'streifen': .42, 'farbe': (1.20, 1., .72), 'mehr': elbsand(ab=.35, bis=.63, zu=.90, zonen=HOFRUSS)})  # Gesimse, Säulen und Gewände dunkler als die Wand
    M.farbton('zink', (.36, .39, .40), rau=.5, schmutz=.5, var=.12, streifen=.5, kante=0, dichte=1.)
    M.farbton('dunkel', (.10, .088, .07), rau=.95, schmutz=.6, var=.15, streifen=.3, kante=0, dichte=1.)
    M.farbton('gold', (.72, .50, .13), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=1.5)
    F = figurensatz(M, ('alter', 'frau', 'prophet', 'dame'), 270)
    for st in (0, 1, 2):
        B = Barock(M, 'hof%d' % st, st, F[st])
        hof_unten(B)
        hof_oben(B)
        hof_turm(B)
        stufe(M, st, B.N, (.08, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    u = spiegel([(3.6, -48.), (8.6, -43.2), (16.2, -42.4), (24.5, -34.8), (24.6, -28.6), (28., -28.4), (28., 27.6), (24.8, 27.8), (24.8, 34.6), (16.4, 42.6), (9.6, 43.8), (5.2, 48.8)], HX)
    M.fertig(lat, lon, nord, wikidata='Q666935', name_lokal='Katholische Hofkirche', sicht=5000, **boden([w(*p) for p in u], 114.9))


# ---------- Frauenkirche ----------
# Achsen um die Mitte der Kuppel: -y Westen (Luther), +y Chor. Ecktürme schräg gestellt; der nordwestliche (-x, -y) und der Chor sind schwarze Reste der Ruine.
FM = (-.1, -1.35)
FG, FP, FC, FO = 7., 9., 21.9, 25.8                            # Gurt, Fuß und Oberkante der Pilaster, Hauptgesims
KUPPEL = [(12.95, 45.1), (12.8, 47.), (12.35, 50.), (11.45, 53.2), (10.05, 56.6), (8.35, 59.6), (6.7, 61.9)]


def rot4(k, p):
    x, y = p
    for _ in range(k % 4):
        x, y = -y, x
    return x, y


def altern(B, nach={'quader': 'altstein', 'stein': 'altstein', 'fass': 'altfass'}):
    """Chor und nordwestlicher Treppenturm bis zum Hauptgesims: stehengebliebene, schwarze Ruine"""
    V = B.N.v
    for i, f in enumerate(B.N.f):
        x, y, z = (sum(V[j][k] for j in f[0]) / len(f[0]) for k in range(3))
        if z < FO + .1 and (y > 20.3 and abs(x) < 9.6 or x + y < -33.2):
            B.N.f[i] = (f[0], nach.get(f[1], f[1]), *f[2:])


def erneuert(B, ab):
    """Kuppel und Laterne sind ganz neu gemauert: heller Stein, kaum alte Blöcke. ab: Nummer der ersten Fläche"""
    for i in range(ab, len(B.N.f)):
        f = B.N.f[i]
        if f[1] == 'quader':
            B.N.f[i] = (f[0], 'neustein', *f[2:])


def saalfenster(B, a, b, us, w, z1=FO):
    """Obere Wand: hohe Rundbogennische, darin unten ein rechteckiges und oben ein rundbogiges Fenster"""
    st = B.st
    zs, zf = 19.4, 8.6
    plan = B.M.plan((b[1] - a[1], a[0] - b[0], 0.))
    B.N.wand(a, b, FG, z1, 'quader', [dict(u=u, z=zf, b=2 * w, h=zs - zf, bogen='rund', fuell=None, tief=.5, fein=5) for u in us] if st == 0 else [], laibung='stein', plan=plan)
    P = B.lage(a, b)
    for u in us:
        t = 0.
        if st == 0:
            t = -.5
            B.q([P(u - w, zf, t), P(u + w, zf, t), P(u + w, zs + w, t), P(u - w, zs + w, t)], 'quader', plan=plan)
        br = 2 * w * .92
        B.fenster(P, u, 13.7, br, 7.6, 'bogen', v=t + .06, flach=True)
        if st < 2:
            B.rechteck(P, u, 9.1, br * .60, 4.6, t + .06)
    return P


def fr_wand(B, a, b, art):
    """Ein Wandstück mit Erdgeschoss: 'feld' zwischen Vorbau und Turm, 'mitte' mit Dreiecksgiebel, 'turm' schräg mit Bogengiebel, 'chor', 'glatt'"""
    st, l = B.st, math.dist(a, b)
    P = B.lage(a, b)
    w = {'feld': 1.8, 'mitte': 2.25, 'turm': 2.1, 'chor': 1.35, 'seite': 1.9}.get(art)
    B.fwand(a, b, TIEF, FG, [])
    if not w:
        B.fwand(a, b, FG, FO, [])
        return
    saalfenster(B, a, b, [l / 2] if art != 'seite' else [l * .15, l / 2, l * .85], w, FO)
    if st == 2:
        if art == 'seite':
            B.giebeldreieck(P(l / 2 - 7, 0, .8)[:2], P(l / 2 + 7, 0, .8)[:2], FO, 4.6, 0, relief=None)
        return
    if art in ('feld', 'chor'):
        B.rechteck(P, l / 2, 2.6, w * 1.2, 3., .05)
        if art == 'feld':
            B.rechteck(P, l / 2, 22.9, 2.6, 1.5, .12)
        for u in ((.42, l - .42) if art == 'chor' else ()):
            B.pilaster(P, u, FP, FC, .8, .22)
        return
    # Vorbauten: Tür, gekuppelte oder einzelne Pilaster auf Sockeln, Giebel mit Rundfenster
    g = 4. if art == 'mitte' else 3.5
    B.tafel(P, 'tuer', l / 2 - g / 2, l / 2 + g / 2, .7, .7 + g * 1.5, .06)
    B.rundgiebel(P, l / 2, g * .52, .6 + g * 1.5, .7, .6, n=4)
    if st == 0:
        for i in range(3):
            B.kasten(a, b, l / 2 - 1.7 - .4 * i, l / 2 + 1.7 + .4 * i, TIEF, .75 - .25 * i, 0., .9 + .4 * i, 'stein', ohne='u')
    us, b_ = ((.8, 2.4), 1.25) if art == 'mitte' else ((.95,), 1.5)
    for u in us:
        for x in (u, l - u):
            B.pilaster(P, x, FP, FC, b_, .28)
            if st == 0:
                B.kasten(a, b, x - b_ * .58, x + b_ * .58, FG + .6, FP, 0., .42, 'stein', ohne='u')
    if art == 'mitte':
        B.giebeldreieck(a, b, FO - .1, 4.7, 1., relief=None, tief=3.4, oben='haube')
        B.tafel(P, 'oval', l / 2 - 2.1, l / 2 + 2.1, 23.6, 27.8, .10)
    else:
        B.rundgiebel(P, l / 2, l / 2 + .5, FO - .1, 2.7, 1., n=7 if st == 0 else 4, feld=.02, tief=1.9, oben='haube')
        B.tafel(P, 'oval', l / 2 - 1.9, l / 2 + 1.9, 22.9, 26.7, .10)


def fr_haus(B):
    st, N = B.st, B.N
    ring, arten = [], []
    for k in range(4):
        if k == 2:  # Chor
            s = [((-13., -20.), 'feld'), ((-8.1, -20.), 'glatt'), ((-8.1, -23.4), 'chor'), ((-6.2, -27.), 'chor'), ((-2.6, -28.9), 'chor'), ((2.6, -28.9), 'chor'), ((6.2, -27.), 'chor'), ((8.1, -23.4), 'glatt'), ((8.1, -20.), 'feld')]
        else:
            s = [((-13., -20.), 'feld'), ((-6.9, -20.), 'glatt'), ((-6.9, -21.3), 'mitte'), ((6.9, -21.3), 'glatt'), ((6.9, -20.), 'feld')]
        if st == 2 and k != 2:
            s = [((-13., -20.6), 'seite')]
        elif st == 2:
            s = [((-8.1, -20.6), 'glatt'), ((-8.1, -23.4), 'chor'), ((-2.6, -28.9), 'chor'), ((2.6, -28.9), 'chor'), ((8.1, -23.4), 'glatt')]
        for p, art in s + ([((13., -20.6), 'glatt')] if st < 2 or k != 2 else [((8.1, -20.6), 'glatt')]) + [((14.4, -21.6), 'turm'), ((21.6, -14.4), 'glatt')]:
            ring.append(rot4(k, p))
            arten.append((art, k))
    n = len(ring)
    for i in range(n):
        fr_wand(B, ring[i], ring[(i + 1) % n], arten[i][0])
    # Gurtgesims und Sockel ringsum
    if st < 2:
        B.profil(ring, [(0, FG - .1), (.30, FG + .15), (.36, FG + .5), (0, FG + .75)] if st == 0 else [(0, FG - .1), (.36, FG + .4), (0, FG + .6)], 'stein')
        if st == 0:
            B.profil(ring, [(.22, TIEF), (.22, 1.1), (0, 1.35)], 'stein')
    # Hauptgesims: verkröpft über den Pilastern, unterbrochen unter den Giebeln
    auf = lambda i, u, v=0.: B.lage(ring[i], ring[(i + 1) % n])(u if u >= 0 else math.dist(ring[i], ring[(i + 1) % n]) + u, 0, v)[:2]
    giebel = [i for i in range(n) if arten[i][0] in ('mitte', 'turm')]
    if st == 2:
        B.gebaelk(ring, FC + 1, FO, .8)
    else:
        for i, j in zip(giebel, giebel[1:] + [giebel[0] + n]):
            ui, uj = -3.2 if arten[i][0] == 'mitte' else -1.85, 3.2 if arten[j % n][0] == 'mitte' else 1.85
            weg = [auf(i, ui, -.9), auf(i, ui)] + [ring[m % n] for m in range(i + 1, j + 1)] + [auf(j % n, uj), auf(j % n, uj, -.9)]
            B.gebaelk(weg, FC, FO, .85, False, ranke=False, zahn=st == 0)
    N.flaeche([(*p, FO + .06) for p in ring], 'haube')
    # Balustraden zwischen den Türmen
    for k in range(4):
        a, b = rot4(k, (-12.6, -18.9)), rot4(k, (12.6, -18.9))
        if st < 2 and k != 2:
            B.kasten(a, b, 0, math.dist(a, b), FO, FO + .7, -.3, .2, 'stein', ohne='uolr')
            B.balustrade([a, b], FO + .7, 1.5, False)
    # Chordach
    ch = [rot4(2, p) for p in ((-8.1, -18.), (-8.1, -23.4), (-6.2, -27.), (-2.6, -28.9), (2.6, -28.9), (6.2, -27.), (8.1, -23.4), (8.1, -18.))]
    for a, b in zip(ch, ch[1:]):
        N.schraeg([(*a, FO + .1), (*b, FO + .1), (0, 12.6, 36.2)], 'quader', kantig=True)


def fr_kuppel(B):
    st, N = B.st, B.N
    n = (32, 16, 10)[st]
    w = [2 * math.pi * (i + (.5 if st == 2 else 0)) / n for i in range(n)]
    kreis = lambda r, z, m=n: [(math.cos(2 * math.pi * i / m) * r, math.sin(2 * math.pi * i / m) * r, z) for i in range(m)]

    def dachring_(t):  # vom Quadrat mit gebrochenen Ecken zum Kreis, immer steiler
        aus = []
        for g in w:
            c, s = math.cos(g), math.sin(g)
            r = min(18.7 / max(abs(c), abs(s)), 20.6 / max(abs(c + s), abs(c - s)) * math.sqrt(2) * .98)
            r = 13.05 + (r - 13.05) * (1 - t) ** 1.15
            aus.append((c * r, s * r, FO + 1.3 + 9.9 * t ** 2.1))
        return aus
    B.haut([dachring_(t) for t in ((0, .28, .5, .68, .84, 1.), (0, .4, .75, 1.), (0, .6, 1.))[st]], 'quader', 11)
    kr = [p[:2] for p in kreis(13.05, 0)]
    B.haut([kreis(13.05, 37. if st < 2 else 35.6), kreis(13.05, 37.6)], 'quader', 9)
    B.gebaelk(kr, 37.4, 40.7, .95, zahn=st == 0)
    N.dreh([(13.95, 40.72), (13.3, 41.5)], 'haube', n=n, zu=False)
    B.haut([kreis(13.1, 41.), kreis(13.1, 44.5 if st < 2 else 45.3)], 'quader', 9)
    if st < 2:
        k = [p[:2] for p in kreis(13.1, 0, 16)]
        if st == 0:
            for a, b in zip(kr, kr[1:] + kr[:1]):
                B.band(B.lage(a, b), 0, math.dist(a, b), 41.9, 44.2, .08, 'ranke')
        N.dreh([(13.15, 44.3), (13.75, 44.6), (13.75, 44.9), (12.9, 45.15)], 'stein', n=n, zu=False)
    pr = KUPPEL if st == 0 else KUPPEL[::2] if st == 1 else KUPPEL[::3]
    B.haut([kreis(r, z) for r, z in pr], 'quader', 8)
    if st < 2:  # dunkle Bleifugen, je zwei neben einer Gaubenachse
        for i in range(16):
            g = math.pi / 8 * (i + .5)
            q = (-math.sin(g) * .13, math.cos(g) * .13)
            f = lambda r, z: [((r + .10) * math.cos(g) + s * q[0], (r + .10) * math.sin(g) + s * q[1], z) for s in (-1, 1)]
            for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
                (a, b), (d, c) = f(r0, z0), f(r1, z1)
                B.q([a, b, c, d], 'haube')
    # Gauben: acht große unten, acht kleine oben, vier im Dach auf den Achsen
    for i in range(0, 8, 2 if st == 2 else 1):
        g = math.pi / 4 * i
        gaube(B, g, 13.35, 45.7, 3., 5., 1.5, 3.)
        if st < 2:
            gaube(B, g, 10.1, 56.6, 2.1, 2.7, .9, 3., 'oval')
        if i % 2 == 0:
            gaube(B, g, 17.2, 27., 5.4, 6.6, 2.1, 6.)


def gaube(B, g, r, z, b, h, hoch, tief, art='bogen'):
    """Steinerne Gaube in Richtung g: Stirn im Abstand r, Fenster, Giebel, Bleidach nach innen"""
    st = B.st
    d, q = (math.cos(g), math.sin(g)), (-math.sin(g), math.cos(g))
    pk = lambda s, t: (d[0] * (r - t) + q[0] * s, d[1] * (r - t) + q[1] * s)
    a, c = pk(-b / 2, 0), pk(b / 2, 0)
    P = B.lage(a, c)
    f = lambda u, x, t: P(u, x, -t)
    B.fwand(a, c, z, z + h, [])
    if art == 'bogen':
        B.fenster(P, b / 2, z + .1, b * .82, h - .15, 'bogen', v=.06, flach=True)
    else:
        B.tafel(P, 'oval', b * .06, b * .94, z + .2, z + .2 + b * .88, .06)
    B.q([f(b, z, 0), f(b, z, tief), f(b, z + h, tief), f(b, z + h, 0)], 'stein')
    B.q([f(0, z, tief), f(0, z, 0), f(0, z + h, 0), f(0, z + h, tief)], 'stein')
    B.giebeldreieck(a, c, z + h, hoch, .3, relief=None, tief=.15, oben='haube')
    for s in (-1, 1):
        p = [f(b / 2 + s * (b / 2 + .15), z + h - .05, -.2), f(b / 2 + s * (b / 2 + .15), z + h - .05, tief), f(b / 2, z + h + hoch + (.12 if st == 2 else .45), tief), f(b / 2, z + h + hoch + (.12 if st == 2 else .45), -.2)]
        B.q(p if s > 0 else p[::-1], 'haube')
    if st == 0 and b > 2.5:
        B.vase(*pk(0, .1), z + h + hoch + .2, 1.5)


def fr_eckturm(B, k):
    """Treppenturm über der schrägen Ecke: Schallöffnungen mit Voluten, Uhr oder Rundfenster, vier Giebel, Kugel mit Rundfenstern, Spitze"""
    st, N = B.st, B.N
    d = rot4(k, (1 / math.sqrt(2), -1 / math.sqrt(2)))
    q = (-d[1], d[0])
    m = (d[0] * 20.35, d[1] * 20.35)
    pk = lambda s, t: (m[0] + q[0] * s + d[0] * t, m[1] + q[1] * s + d[1] * t)
    vier = lambda h: [pk(-h, h), pk(h, h), pk(h, -h), pk(-h, -h)]  # außen beginnend, gegen den Uhrzeigersinn
    B.sockel_(*m, FO, 30.4, 6.6, d, 'quader')
    if st < 2:
        B.profil(vier(3.3), [(0, 29.9), (.3, 30.2), (.3, 30.5), (0, 30.6)], 'stein')
    if st == 0:
        B.balustrade(vier(3.1), 30.5, 1.1, True)
    v4 = vier(2.35)
    for i in range(4):
        a, b = v4[i], v4[(i + 1) % 4]
        l = math.dist(a, b)
        P = B.lage(a, b)
        B.fwand(a, b, 30.4, 42.2, [])
        if st == 2:
            B.q([P(l / 2 - 1, 31.6, .05), P(l / 2 + 1, 31.6, .05), P(l / 2 + 1, 36., .05), P(l / 2 - 1, 36., .05)], 'dunkel')
        else:
            B.bogenloch(P, l / 2, 31.4, .95, 3.5, rahmen=.4)
            if st == 0:
                B.rundgiebel(P, l / 2, 1.7, 36.4, .6, .55, n=4)
            if k == 0 and i != 2:  # Zifferblatt
                for r_, mat, v in ((1.35, 'stein', .10), (1.15, 'dunkel', .14)):
                    B.q([P(l / 2 + math.cos(2 * math.pi * j / 14) * r_, 39.6 + math.sin(2 * math.pi * j / 14) * r_, v) for j in range(14)], mat)
                for j in range(12 if st == 0 else 0):
                    c, s = math.cos(math.pi * j / 6), math.sin(math.pi * j / 6)
                    p = [(.80, -.05), (1.02, -.05), (1.02, .05), (.80, .05)]
                    B.q([P(l / 2 + c * x - s * y, 39.6 + s * x + c * y, .17) for x, y in p], 'gold')
                for w, r_ in ((62, .62), (-28, .85)) if st == 0 else ():
                    c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
                    B.q([P(l / 2 + c * x - s * y, 39.6 + s * x + c * y, .19) for x, y in ((-.15, -.05), (r_, -.03), (r_, .03), (-.15, .05))], 'gold')
            else:
                B.tafel(P, 'oval', l / 2 - 1.45, l / 2 + 1.45, 38.1, 41., .06)
        if st < 2 or i % 2 == 0:
            B.giebeldreieck(a, b, 43., 1.7, .45, relief=None, tief=.2, oben='haube')
    B.gebaelk(v4, 41.6, 43., .5, ranke=False, zahn=False)
    if st == 0:  # Voluten über Eck
        for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            e = ((q[0] * sx + d[0] * sy) / math.sqrt(2), (q[1] * sx + d[1] * sy) / math.sqrt(2))
            o = (-e[1] * .45, e[0] * .45)
            pr = [(2.9, 30.5), (5.0, 30.5), (4.85, 31.7), (4.0, 33.2), (3.65, 35.), (3.75, 36.3), (3.1, 37.2)]
            f = lambda r_, z, s: (m[0] + e[0] * r_ + o[0] * s, m[1] + e[1] * r_ + o[1] * s, z)
            B.q([f(*p, -1) for p in pr], 'stein')
            B.q([f(*p, 1) for p in pr[::-1]], 'stein')
            for p0, p1 in zip(pr[1:], pr[2:]):
                B.q([f(*p0, -1), f(*p0, 1), f(*p1, 1), f(*p1, -1)], 'stein')
            B.vase(*pk(sx * 2.4, sy * 2.4), 43., 2.)
    B.haut([[(*p, z) for p in vier(h)] for h, z in (((2.35, 42.9), (1.75, 44.3), (1.3, 45.1), (1.2, 45.6)) if st == 0 else ((2.35, 42.9), (1.2, 45.6)))], 'stein', 4)
    kugel = [(1.35, 45.5), (1.9, 46.2), (2.05, 47.), (1.85, 47.9), (1.1, 48.6)]
    N.dreh(kugel if st == 0 else kugel[::2], 'stein', n=(8, 6, 4)[st], mitte=m, zu=False)
    if st == 0:
        for i in range(4):
            a, b = vier(1.98)[i], vier(1.98)[(i + 1) % 4]
            P = B.lage(a, b)
            B.rundfenster(P, 1.98, 47., 1.3, .12, .9, 10)
    sp = [(1.35, 48.6), (1.4, 48.9), (.8, 49.4), (.55, 50.6), (.85, 51.), (.45, 51.4), (.32, 52.2), (.65, 53.), (.36, 53.8), (0, 55.2)]
    N.dreh(sp if st == 0 else [(1.3, 48.6), (.5, 50.6), (.6, 53.), (0, 55.2)] if st == 1 else [(1., 48.6), (0, 55.2)], 'haube', n=(8, 5, 3)[st], mitte=m, zu=False)


def fr_laterne(B):
    st, N = B.st, B.N
    n = (16, 12, 8)[st]
    c = (0., 0.)
    N.dreh([(6.7, 61.8), (7., 62.1), (7., 62.5), (5.75, 62.9)] if st < 2 else [(6.7, 61.8), (5.75, 62.9)], 'haube', n=n, zu=False)
    r = B.ringn(5.6, c, 8 if st else 16)
    for i in range(len(r)):
        a, b = r[i], r[(i + 1) % len(r)]
        P, l = B.lage(a, b), math.dist(a, b)
        B.fwand(a, b, 62.5, 66., [])
        if st < 2 and i % 2 == 0:
            B.fenster(P, l / 2, 62.9, 1.5, 2.8, 'bogen', v=.05, flach=True)
        elif st == 0:
            B.pilaster(P, l / 2, 62.9, 65.6, .7, .15)
    B.gebaelk(r, 65.4, 67., .6, ranke=False)
    N.flaeche([(*p, 67.02) for p in r], 'stein')
    B.balustrade(B.ringn(5.5, c, 8), 67., 1.2, True)
    turmstufe(B, c, 67., 76.6, 3.05, 3.05, 2.1, True, .36, 1.5, .60, 2)
    if st == 2:
        N.dreh([(2.2, 67.), (2.2, 76.6)], 'dunkel', n=4, zu=False)
    r8 = achtring(c, 4.6, 4.6, .55)
    N.flaeche([(*p, 76.4) for p in r8[::-1]], 'innen')
    B.gebaelk(r8, 76.2, 78.1, .65, ranke=False)
    if st == 0:
        for k in range(4):
            a, b = rot4(k, (-2.5, -4.6)), rot4(k, (2.5, -4.6))
            B.rundgiebel(B.lage(a, b), 2.5, 2.4, 77.6, 1.05, .75, n=5, feld=.3)
    p = [(5.1, 78.1), (4.3, 78.7), (4.25, 79.6), (4.45, 80.6), (4.2, 81.9), (3.3, 83.), (2., 83.7), (1.4, 84.), (1.1, 84.5), (.95, 85.1), (1.25, 85.4), (.6, 85.8), (.42, 86.8), (.3, 87.5)]
    N.dreh(p if st == 0 else p[::2] if st == 1 else [(5., 78.1), (4.4, 80.6), (1.4, 84.), (.3, 87.5)], 'haube', n=n, zu=False)
    N.dreh([(0, 87.4), (.58, 87.7), (.78, 88.2), (.58, 88.7), (0, 89.)] if st < 2 else [(0, 87.4), (.8, 88.2), (0, 90.6)], 'gold', n=(10, 6, 4)[st], zu=False)
    if st < 2:
        N.quader(-.09, -.09, 88.9, .09, .09, 91.3, 'gold', ohne='u')
        N.quader(-.8, -.08, 90.2, .8, .08, 90.42, 'gold')


def frauenkirche(lib, aus):
    lat, lon, nord = 51.051951, 13.741603, 103.
    M = Mal('church-of-our-lady', lib, aus, name='Dresdner Frauenkirche', gross=2.4, atlas=(2048, 1024, 512))
    neu = dict(hell=.36, farbe=(1.34, 1., .52), schmutz=.42, var=.12, streifen=.38, patina=.12, kante=0, dreck=(.12, .10, .075))
    alt = dict(hell=.062, farbe=(1.20, 1., .70), schmutz=.5, var=.35, streifen=.4, patina=.2, kante=0, dreck=(.03, .027, .023))
    stoffe_barock(M, neu, quader=('eu_alt', 12.8))
    M.foto('neustein', 'eu_neu', 12.8, einfarbig=True, **neu)
    M.foto('altstein', 'eu_quader', 4.8, einfarbig=True, **alt)
    M.foto('altfass', 'eu_barock', 10., nk=1.2, **{**alt, 'hell': .075})
    M.farbton('haube', (.085, .080, .080), rau=.6, schmutz=.4, var=.16, streifen=.35, kante=0, dichte=1.)
    M.farbton('dunkel', (.045, .038, .030), rau=.95, schmutz=.3, var=.15, streifen=.2, kante=0, dichte=1.)
    M.farbton('innen', (.62, .42, .18), rau=.9, schmutz=.2, var=.05, streifen=0, kante=0, dichte=1.)
    M.farbton('gold', (.72, .50, .13), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=1.5)
    for st in (0, 1, 2):
        B = Barock(M, 'frauen%d' % st, st)
        fr_haus(B)
        altern(B)
        ab = len(B.N.f)
        fr_kuppel(B)
        erneuert(B, ab)
        for k in range(4):
            fr_eckturm(B, k)
        ab = len(B.N.f)
        fr_laterne(B)
        erneuert(B, ab)
        B.N.schiebe(*FM, 0)
        stufe(M, st, B.N, (.08, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    u = []
    for k in range(4):
        u += [rot4(k, p) for p in ([(-13., -21.), (-9., -21.), (-9., -24.), (-7., -28.), (-3., -30.), (3., -30.), (7., -28.), (9., -24.), (9., -21.), (13., -21.)] if k == 2 else [(-13., -21.), (-8., -22.6), (8., -22.6), (13., -21.)]) + [(14.4, -23.), (23., -14.4)]]
    M.fertig(lat, lon, nord, wikidata='Q157229', name_lokal='Dresdner Frauenkirche', sicht=6000, **boden([w(x + FM[0], y + FM[1]) for x, y in u], 118.3))


# ---------- Semperoper ----------
SR, SM, SD = 33.2, 6.4, 28.8                              # Bogen der Schauseite: Halbmesser, Mitte in y, Halbmesser des Aufbaus
SW = [math.radians(10.3 + 32.9 * i / 5) for i in range(6)]  # Achsen der fünf Joche je Seite
SG, SO, SB, ST = 8.2, 9.2, 15.2, 17.3                      # Gurt unten/oben, Gebälk unten/oben


def bogenpunkt(w, r):
    return (math.sin(w) * r, SM + math.cos(w) * r)


def zwei_geschosse(B, a, b, n, saeulen=True, unten='bogen', oben='bogen', nische_=False, rand=.0):
    """Wandstück mit n Achsen in zwei Geschossen: unten Quaderwerk mit Bögen, oben Fenster zwischen gekuppelten Halbsäulen oder Pilastern"""
    st, l = B.st, math.dist(a, b)
    P = B.lage(a, b)
    d = l / n
    us = [(i + .5) * d for i in range(n)]
    bu, bo = min(2.9, d * .74), min(2.7, d * .66)
    fu = [dict(u=u, z=.9, b=bu, h=6.6, art=unten, tief=.7) for u in us]
    fo = [] if nische_ else [dict(u=u, z=10.1, b=bo, h=min(5.1, bo * 2.1), art=oben, tief=.5) for u in us]
    B.fwand(a, b, TIEF, SG, fu)
    B.fwand(a, b, SG, SB, fo)
    if st == 2:
        return P
    if nische_ and st == 0:
        nische(B, P, l / 2, 10.6, .75, 2.4, .6, 2.1)
    for i in range(n + 1):
        u = min(max(i * d, .45), l - .45)
        B.pilaster(P, u, .9, SG - .1, .95, .16, 'lisene')
        for s in (-.52, .52) if st == 0 and saeulen else (0,):
            if 0 < i * d + s < l or not saeulen:
                w = i * d + s if saeulen else u
                if saeulen and st == 0:
                    x, y, _ = P(w, 0, .30)
                    B.saeule(x, y, 10.2, SB, .36, n=6)
                    B.kasten(a, b, w - .5, w + .5, SO, 10.2, 0., .78, 'stein', ohne='u')
                else:
                    B.pilaster(P, w, 10.2, SB, .8, .2)
    if st == 0:
        B.kasten(a, b, 0, l, TIEF, .9, 0., .16, 'stein', ohne='ulr', fase=.1)
        for u in us:
            B.kasten(a, b, u - bo * .5, u + bo * .5, 9.3, 9.45, .0, .22, 'stein')
    return P


def panther(schritt=0., kopf=0.):
    """Schreitender Panther, Blick nach +y, Schulterhöhe etwa 1,1 m, Pfoten auf z = 0"""
    T = [.12, ('e', (0, .62, 1.02), (.26, .42, .32)), ('e', (0, .0, .98), (.23, .75, .26)), ('e', (0, -.70, 1.0), (.25, .42, .32)), ('k', (0, .85, 1.12), (kopf * .1, 1.22, 1.34), .20, .16),
         .06, ('e', (kopf * .18, 1.36, 1.40), (.155, .20, .155)), ('k', (kopf * .2, 1.44, 1.36), (kopf * .28, 1.60, 1.32), .10, .075), .02, ('k', (kopf * .18 - .11, 1.28, 1.50), (kopf * .18 - .14, 1.26, 1.60), .045, .02), ('k', (kopf * .18 + .11, 1.28, 1.50), (kopf * .18 + .14, 1.26, 1.60), .045, .02)]
    for x, y0, dy in ((.17, .72, .30 + schritt), (-.17, .72, -.12 - schritt), (.17, -.78, -.28 - schritt), (-.17, -.78, .18 + schritt)):
        k = -.10 if y0 < 0 else .05
        T += [.10, ('k', (x, y0, .92), (x, y0 + dy * .5 + k, .50), .15, .085), .04, ('k', (x, y0 + dy * .5 + k, .50), (x, y0 + dy, .10), .08, .06), ('e', (x, y0 + dy + .07, .06), (.085, .14, .065))]
    k = [(0, -1.05, 1.05, .07), (.05, -1.40, .85, .06), (.12, -1.62, .60, .05), (.18, -1.85, .55, .05), (.2, -2.02, .75, .04)]
    return T + [.06] + [('k', p[:3], q[:3], p[3], q[3]) for p, q in zip(k, k[1:])]


def pantherquadriga(M, st, z, y):
    """Vier Panther ziehen den Wagen mit Dionysos und Ariadne"""
    from mark_figur import figur, netzhaut, rad
    if st == 2:
        return []
    aus = []
    for i, (x, dreh, ko) in enumerate(((-1.75, 14, -1), (-.62, 4, .6), (.62, -4, -.5), (1.75, -14, 1))):
        ob = figur(*netzhaut(panther(.08 * (i % 2), ko), .035), name='panther%d' % i)
        aus.append((ob, dreh, (x, y + 1.2, z), 1.12, (420, 90)[st]))
    T = [.03, ('z', (0, 0, .45), (0, 0, .55), .85, .85), ('z', (0, .05, .55), (0, .05, 1.35), .74, .86), ('r', (0, .05, 1.36), (0, 0, 1), .84, .06), ('k', (0, .6, .5), (0, 2.2, .8), .06, .05)]
    for s in (-1, 1):
        T += rad((s * 1.0, 0, .55), .55, .06, 6)
    aus.append((figur(*netzhaut(T, .035), name='wagen'), 0, (0, y - 1.5, z), 1.12, (900, 160)[st]))
    return aus


def semper_bau(M, name, st, F, tiere):
    B = Barock(M, name, st, F)
    N = B.N
    # ---- Rundbau und Seitenflügel, zwei Geschosse
    bog = [bogenpunkt(w, SR) for w in SW]                 # von der Exedra nach außen
    ecke = [(32.5, 29.5), (24.0, 29.5)]
    for s in (1, -1):
        f = lambda p, q: (p, q) if s > 0 else ((-q[0], q[1]), (-p[0], p[1]))
        zwei_geschosse(B, *f((32.5, .8), (32.5, 29.5)), 5, saeulen=False, oben='giebel')
        zwei_geschosse(B, *f(*ecke), 1, saeulen=False, nische_=True)
        P = B.lage(*f(ecke[1], bog[5]))
        B.fwand(*f(ecke[1], bog[5]), TIEF, SB, [])
        for i in range(5, 0, -1):
            zwei_geschosse(B, *f(bog[i], bog[i - 1]), 1)
        # hinterer Seitenflügel
        zwei_geschosse(B, *f((32.5, -34.4), (32.5, .8)), 7, saeulen=False, oben='giebel')
        zwei_geschosse(B, *f((16.3, -34.4), (32.5, -34.4)), 4, saeulen=False, oben='giebel')
        # Kutschenvorfahrt mit Terrasse
        for a, b, n in (((32.4, 26.2), None, 1), ((41., .8), (41., 26.2), 5), ((32.5, .8), (41., .8), 2)):
            if b is None:
                a, b = (41., 26.2), (32.5, 26.2)
            a, b = f(a, b)
            l = math.dist(a, b)
            P = B.lage(a, b)
            B.fwand(a, b, TIEF, 7.2, [])
            for i in range(n):
                B.bogenloch(P, (i + .5) * l / n, 0, 2.4 if n == 1 else 1.45, 3.9 if n == 1 else 3.7, rahmen=.45)
            if st == 0:
                for i in range(n + 1):
                    B.pilaster(P, min(max(i * l / n, .6), l - .6), 0, 6.4, .95, .2, 'lisene')
        rv = [f((41., .8), (41., 26.2)), f((41., 26.2), (32.5, 26.2))]
        ring = [rv[0][0], rv[0][1], rv[1][1]] if s > 0 else [rv[1][0], rv[1][1], rv[0][1]]
        ring = ([f((32.5, .8), (41., .8))[0]] + ring) if s > 0 else (ring + [f((32.5, .8), (41., .8))[1]])
        B.gebaelk(ring, 6.4, 7.6, .45, False, ranke=False, zahn=False)
        B.balustrade(ring, 7.6, 1.1)
        N.flaeche([(s * x, y, 7.62) for x, y in ((32.5, .8), (41., .8), (41., 26.2), (32.5, 26.2))][::s], 'boden')
    halb = [(16.3, -34.4), (32.5, -34.4)] + ecke + bog[::-1]
    ring = halb + [(-x, y) for x, y in halb[::-1]]
    offen = ring  # die Rückseite schließt am Bühnenhaus an, vorn unterbricht die Exedra
    for teil in (offen[:len(halb)], offen[len(halb):]):
        if st < 2:
            B.profil(teil, [(0, SG - .1), (.28, SG + .25), (.34, SG + .7), (.34, SO - .15), (0, SO)], 'stein', False)
        B.gebaelk(teil, SB, ST, .62, False)
    posten = []
    for s in (1, -1):
        posten += [(s * x, y) for x, y in ([(31.9, 28.9), (24.4, 28.9)] + [bogenpunkt(w, SR - .5) for w in SW[1:5]] + [(31.9, y) for y in (-33.8, -28.8, -23.7, -18.7, -13.7, -8.7, -3.7)] + [(27., -33.8), (21.5, -33.8)])]
    inn = lambda T: [(x * .985, y - .45 if y > 0 else y + .45) for x, y in T]
    for teil in (offen[:len(halb)], offen[len(halb):]):
        B.balustrade(inn(teil), ST, 1.2, False)
    for x, y in posten if st == 0 else ():
        B.sockel_(x, y, ST, ST + 1.3, .8)
        if y < 0:
            B.statue(x, y, ST + 1.3, 2.3, 90. if x > 0 else -90.)
        else:
            B.vase(x, y, ST + 1.3, 1.3)
    # ---- Aufbau über dem Zuschauerraum
    dr = [(19.8, 1.), (19.8, SM + math.sqrt(SD ** 2 - 19.8 ** 2))] + [bogenpunkt(w, SD) for w in [math.radians(g) for g in (34., 24.5, 15., 5.)]]
    dr = dr + [(-x, y) for x, y in dr[::-1]]
    B.N.schraeg([(*p, ST + .06) for p in ring], 'kupferdach')
    for a, b in zip(dr, dr[1:]):
        l = math.dist(a, b)
        n = max(1, round(l / 2.45))
        P = B.lage(a, b)
        B.fwand(a, b, ST, 23., [])
        for i in range(n):
            u = (i + .5) * l / n
            B.rechteck(P, u, 19.5, 1.35, 2.2)
            if st == 0:
                B.pilaster(P, i * l / n + .3, 18.6, 23., .55, .14, 'lisene')
    B.gebaelk(dr, 23., 24.6, .5, False, ranke=st == 0)
    if st < 2:
        B.balustrade(dr, 24.6, .8, False)
        for i, (x, y) in enumerate(dr[1:-1]):
            B.vase(x * .985, y - .3, 24.6, 2.0)
    kuppe = [(x, y, 24.7) for x, y in dr]
    for a, b in zip(kuppe, kuppe[1:]):
        B.N.schraeg([a, b, (0, 12., 28.)], 'kupferdach')
    B.N.schraeg([kuppe[-1], (-16.4, 5., 24.7), (0, 5., 28.4), (0, 12., 28.)], 'kupferdach')
    B.N.schraeg([(16.4, 5., 24.7), kuppe[0], (0, 12., 28.), (0, 5., 28.4)], 'kupferdach')
    # ---- Bühnenhaus mit Giebeln
    x, y0, y1, zt = 16.4, -23.2, 5., 34.
    for a, b, n in (((x, y0), (x, y1), 7), ((x, y1), (-x, y1), 7), ((-x, y1), (-x, y0), 7), ((-x, y0), (x, y0), 7)):
        l = math.dist(a, b)
        P = B.lage(a, b)
        B.fwand(a, b, ST - .5, 32.2, [])
        r = 2.2
        for i in range(n):
            u = r + (i + .5) * (l - 2 * r) / n
            B.rechteck(P, u, 28.1, 1.9, 3.1)
            if st == 0:
                B.pilaster(P, r + i * (l - 2 * r) / n, 27.6, 32.2, .7, .16, 'pilaster')
        for u in (1.0, l - 1.0) if st < 2 else ():
            B.pilaster(P, u, ST, 32.2, 1.8, .22, 'lisene')
        if st == 0:
            B.pilaster(P, l - r, 27.6, 32.2, .7, .16)
            B.kasten(a, b, 0, l, 27.0, 27.6, 0., .3, 'stein')
    br = [(x, y0), (x, y1), (-x, y1), (-x, y0)]
    B.gebaelk(br, 32.2, zt, .7)
    for a, b in ((br[1], br[2]), (br[3], br[0])):
        B.giebeldreieck(a, b, zt, 4.7, .55, 'kartusche', tief=.4)
    k = .3
    for s in (1, -1):
        q = [(s * (x + k), y0 - .2, zt + .02), (s * (x + k), y1 + .2, zt + .02), (0, y1 + .2, zt + 4.9), (0, y0 - .2, zt + 4.9)]
        N.schraeg(q if s > 0 else q[::-1], 'kupferdach')
        if st < 2:
            for y, w in ((y1 - .3, 180.), (y0 + .3, 0.)):
                B.sockel_(s * (x - .6), y, zt + .1, zt + 1.4, 1.2)
                B.statue(s * (x - .6), y, zt + 1.4, 2.3, w)
    for y, w in ((y1 - .2, 180.), (y0 + .2, 0.)):
        if st < 2:
            B.sockel_(0, y, zt + 4.4, zt + 5.6, 1.4)
            B.statue(0, y, zt + 5.6, 2.7, w)
    # ---- Hinterbühne
    for a, b, n in (((16.3, -43.), (16.3, -23.2), 4), ((-16.2, -43.), (16.3, -43.), 7), ((-16.2, -23.2), (-16.2, -43.), 4)):
        l = math.dist(a, b)
        P = B.lage(a, b)
        B.fwand(a, b, TIEF, 23.6, [])
        for i in range(n if st < 2 else 0):
            for z, h in ((2., 4.6), (10., 4.6), (18.4, 3.)):
                B.rechteck(P, (i + .5) * l / n, z, 2.1, h)
    hr = [(16.3, -43.), (16.3, -23.2), (-16.2, -23.2), (-16.2, -43.)]
    B.gebaelk(hr, 23.4, 25., .5, ranke=False)
    N.flaeche([(*p, 25.) for p in hr], 'kupferdach')
    exedra(B, st)
    for ob, dreh, wo, m, n in tiere:
        ab = N.marke()
        N.aus(M.dezimiere(ob, n, ob.name + '_%d' % st), 'bronze')
        N.strecke(m, m, m, ab=ab)
        N.drehe(-dreh, ab=ab)
        N.schiebe(*wo, ab=ab)
    if tiere:
        for x, w in ((-.28, 180.), (.30, 165.)):
            B.statue(x, 42.4 - 1.5, 26.7 + .6, 2.6, w, 'bronze')
    return B


def exedra(B, st):
    """Mittelbau: Portal, darüber die große Nische zwischen gekuppelten Säulen, Attika, runder Sockel der Quadriga"""
    N, x, y0, y1 = B.N, 5.9, 38.4, 46.2
    ring = [(x, y0), (x, y1 - 1.6), (x - 1.3, y1), (1.3 - x, y1), (-x, y1 - 1.6), (-x, y0)]
    for i, (a, b) in enumerate(zip(ring, ring[1:])):
        l = math.dist(a, b)
        P = B.lage(a, b)
        B.fwand(a, b, TIEF, SG, [])
        if i != 2:
            B.fwand(a, b, SG, 22., [])
            if st < 2 and l > 3:
                B.pilaster(P, l - .6, 10.2, SB + .6, .9, .2)
                B.pilaster(P, .6, 10.2, SB + .6, .9, .2)
        if st < 2:
            for u in (.55, l - .55):
                B.pilaster(P, u, .9, SG - .1, .9, .2, 'lisene')
        if i == 2:
            B.bogenloch(P, l / 2, 0.9, 1.65, 4.1, rahmen=.55, dunkel='putz')
            B.tafel(P, 'tuer', l / 2 - 1.5, l / 2 + 1.5, .9, 5.9, .08)
            for s in (-1, 1):  # Goethe und Schiller auf Sockeln
                u = l / 2 + s * 3.15
                px, py, _ = P(u, 0, 1.0)
                if st < 2:
                    B.sockel_(px, py, TIEF, 2.4, 1.6)
                    B.statue(px, py, 2.4, 2.3, 180.)
            for k in range(3 if st == 0 else 0):
                B.kasten(a, b, .3 - k * .1, l - .3 + k * .1, TIEF, .9 - k * .3, 0., 1.2 + k * .45, 'stein', ohne='u')
    if st < 2:
        B.profil(ring, [(0, SG - .1), (.28, SG + .25), (.34, SG + .7), (.34, SO - .15), (0, SO)], 'stein', False)
        B.balustrade(ring[1:5], SO, 1.1, False)
    # obere Nische
    a, b = ring[2], ring[3]
    l = math.dist(a, b)
    P = B.lage(a, b)
    w, zs, n = 2.75, 16.6, 5 if st == 0 else 3
    bo = [(-w * math.cos(math.pi / 2 * k / n), zs + w * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]
    m = l / 2
    B.q([P(0, SG), P(m - w, SG)] + [P(m + p, z) for p, z in bo] + [P(m, 22.), P(0, 22.)], 'quader')
    B.q([P(m + w, SG), P(l, SG), P(l, 22.), P(m, 22.)] + [P(m - p, z) for p, z in bo[::-1]], 'quader')
    um = [(-w, SG)] + bo + [(-p, z) for p, z in bo[-2::-1]] + [(w, SG)]
    if st == 2:
        B.q([P(m + p, z, .02) for p, z in um[::-1]], 'malerei', [((p / w + 1) / 2, .45 * (z - SG) / (zs - SG) if z <= zs else .45 + .55 * min(1., (z - zs) / w)) for p, z in um[::-1]])
    else:  # halbrunde Mulde: Zylinder und Viertelkugel
        k = 6 if st == 0 else 4
        g = [math.pi * i / k for i in range(k + 1)]
        c = lambda t, r, z: P(m - r * math.cos(t), z, -r * math.sin(t) * .8)
        for t0, t1 in zip(g, g[1:]):
            u0, u1 = t0 / math.pi, t1 / math.pi
            B.q([c(t0, w, SG), c(t0, w, zs), c(t1, w, zs), c(t1, w, SG)][::-1], 'malerei', [(u0, 0.), (u0, .45), (u1, .45), (u1, 0.)][::-1])
            h = [(w * math.cos(math.pi / 2 * j / 3), zs + w * math.sin(math.pi / 2 * j / 3)) for j in range(4)]
            for j, ((r0, z0), (r1, z1)) in enumerate(zip(h, h[1:])):
                q = [c(t0, r0, z0), c(t1, r0, z0), c(t1, r1, z1), c(t0, r1, z1)]
                v0, v1 = .45 + .55 * j / 3, .45 + .55 * (j + 1) / 3
                uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                B.q(q if r1 > .01 else q[:3], 'malerei', uv if r1 > .01 else uv[:2] + [((u0 + u1) / 2, v1)])
        if st == 0:
            for (p0, z0), (p1, z1) in zip(um[1:-1], um[2:-1]):  # Archivolte
                f = 1.16
                o = lambda p, z: (p * f, zs + (z - zs) * f)
                B.q([P(m + o(p0, z0)[0], o(p0, z0)[1], .2), P(m + p0, z0, .2), P(m + p1, z1, .2), P(m + o(p1, z1)[0], o(p1, z1)[1], .2)], 'stein')
        for s in (-1, 1):
            for dx in ((.0, 1.15) if st == 0 else (.5,)):
                q = P(m + s * (w + .55 + dx), 0, .75)
                B.saeule(q[0], q[1], 10.4, 16.4, .40, n=8)
                B.sockel_(q[0], q[1], SO, 10.4, 1.05)
            u = m + s * (w + 1.1)
            B.kasten(a, b, u - 1.2, u + 1.2, 16.4, 18.0, 0., 1.35, 'stein')
            q = P(u, 0, .75)
            B.statue(q[0], q[1], 18., 2.6, 180.)
    B.gebaelk(ring, 22., 23.6, .7, False, ranke=st == 0)
    N.flaeche([(*p, 23.6) for p in ring], 'kupferdach')
    N.flaeche([(*p, SO + .01) for p in ring[1:5]], 'stein')
    B.q([(-x, y0, ST), (x, y0, ST), (x, y0, 23.6), (-x, y0, 23.6)], 'quader')
    B.balustrade(ring[1:5], 23.6, .9, False)
    if st < 2:
        for s in (-1, 1):
            B.sockel_(s * 4.7, 44.6, 23.6, 25., 1.1)
            N.dreh([(.5, 25.), (.42, 26.2), (.55, 26.4), (0, 28.)], 'stein', n=4, mitte=(s * 4.7, 44.6), zu=False)
    N.dreh([(2.75, 23.6), (2.75, 24.3), (2.35, 24.6), (2.35, 26.1), (2.6, 26.3), (2.6, 26.7), (0, 26.71)], 'stein', n=(12, 8, 6)[st], mitte=(0, 42.4), zu=False)
    if st == 2:
        N.dreh([(1.8, 26.7), (1.4, 28.4), (0, 30.5)], 'bronze', n=4, mitte=(0, 42.4), zu=False)


def semperoper(lib, aus):
    lat, lon, nord = 51.054528, 13.735168, 147.
    M = Mal('semperoper', lib, aus, name='Semperoper', gross=2.2, atlas=(2048, 1024, 512))
    stoffe_barock(M, {**SANDSTEIN, 'hell': .80, 'schmutz': .30, 'streifen': .32, 'farbe': (1.22, 1., .68), 'mehr': elbsand(ab=.41, bis=.67, zu=.88, fuss=.14, zonen=SEMPERRUSS)}, quader=('eu_elbfleck', 9.6), dach=dict(hell=.17, farbe=(1.08, 1., .92), schmutz=.3, var=.1, streifen=.25, patina=0, kante=0), figur=(.085, .078, .064))
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, **{**SANDSTEIN, 'hell': .70, 'schmutz': .32, 'streifen': .35, 'farbe': (1.22, 1., .68), 'mehr': elbsand(ab=.39, bis=.67, zu=.90, zonen=SEMPERRUSS)})  # Gesimse, Säulen und Gewände dunkler als die Wand
    M.foto('kupferdach', 'eu_schar', 2.6, einfarbig=True, hell=.33, farbe=(.74, 1.06, .95), schmutz=.4, var=.16, streifen=.5, patina=0, kante=0, dreck=(.16, .17, .14))
    M.farbton('boden', (.20, .19, .17), rau=.9, schmutz=.5, var=.1, streifen=0, kante=0, dichte=.4)
    M.farbton('putz', (.42, .33, .21), rau=.8, schmutz=.3, var=.1, streifen=.1, kante=0, dichte=.8)
    M.foto('malerei', 'eu_semper', 7.8, schmutz=.25, var=.06, streifen=.05, kante=0, dichte=1.2, bild=True)
    M.farbton('dunkel', (.035, .032, .028), rau=.95, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.5)
    M.farbton('bronze', (.075, .11, .085), rau=.55, schmutz=.6, var=.2, streifen=.5, kante=0, dichte=2.)
    probe = getattr(M, 'probe', False)
    F = figurensatz(M, ('frau', 'alter', 'dame', 'prophet'), 180)
    for st in (0, 1, 2):
        T = [] if probe else pantherquadriga(M, st, 26.7, 42.4)
        stufe(M, st, semper_bau(M, 'oper%d' % st, st, F[st], T).N, (.08, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    u = [(33.5, -35.6), (33.5, -.2), (42., -.2), (42., 27.2), (33.8, 27.4), (33.6, 30.6), (24., 31.2), (13., 38.5), (7., 40.4), (7., 47.6)]
    M.fertig(lat, lon, nord, wikidata='Q127097', name_lokal='Semperoper', sicht=4000, **boden([w(*p) for p in [(17.5, -44.2), (17.5, -35.6)] + u + [(-x, y) for x, y in u[::-1]] + [(-17.5, -35.6), (-17.5, -44.2)]], 116.8))


# ---------- Zwinger ----------
# Achsen um den Hof: +x Südwesten (Kronentor), +y Südosten (Glockenspiel); die Strecke läuft vom Hof entlang -x durch den Bogen der Sempergalerie.
ZG0, ZG1 = 6.7, 7.9                                       # Gebälk der Galerien, darüber die Brüstung
ZI1 = [(-4.8, -97.7), (-7.3, -96.1), (-9.3, -94.7), (-11.1, -93.1), (-13.3, -90.6), (-14.9, -87.9), (-15.7, -86.4), (-16.6, -84.1), (-16.7, -52.4)]
ZA1 = [(-27.4, -62.9), (-27., -85.), (-25., -88.8), (-22.5, -94.3), (-18.9, -99.3), (-12.2, -104.7), (-7.7, -107.3), (-5.9, -102.6)]
ZI2 = [(29.5, -52.1), (29.6, -84.), (28.1, -87.8), (26.5, -90.4), (25., -92.2), (23.4, -93.8), (21.3, -95.6), (19.2, -97.), (17.6, -97.8)]
ZA2 = [(18.4, -102.9), (19.7, -107.5), (23.5, -105.5), (28.3, -102.1), (32.5, -97.9), (35.8, -93.), (38.2, -87.9), (39., -85.5), (39.4, -62.9)]
ZI3 = [(-16.6, 53.5), (-16.5, 86.7), (-15.4, 89.6), (-13.4, 93.), (-10.5, 96.1), (-7.1, 98.8), (-3.3, 100.3)]
ZA3 = [(-3.3, 108.3), (-8.1, 107.), (-12.4, 104.7), (-17.5, 100.4), (-21.2, 95.6), (-23.9, 89.4), (-26.9, 86.7), (-27.2, 63.7)]
ZI4 = [(19.4, 100.2), (22.7, 98.7), (25.2, 97.), (28.1, 94.3), (30.5, 91.1), (31.5, 89.1), (32.1, 87.), (31.8, 53.2)]
ZA4 = [(41.1, 63.7), (40.8, 86.8), (39., 91.9), (35.3, 98.4), (29.9, 103.5), (25.1, 106.4), (19.4, 108.2)]
WP = [(3.6, -106.6), (9., -106.5), (9.7, -103.5), (15., -103.), (15.3, -101.1), (17.5, -97.6), (15., -93.5), (10.4, -91.9), (2.4, -91.8), (-2., -93.2), (-4.8, -97.9), (-2.8, -100.5), (-2.4, -102.9), (2.6, -103.3)]
GP = [(4.4, 94.5), (11.5, 94.6), (16., 96.), (19.4, 100.2), (19.3, 108.2), (16.7, 112.), (11., 113.7), (4.4, 113.8), (-.5, 112.3), (-3.3, 108.2), (-3.3, 100.3), (-.3, 95.9)]
SG1 = [(-80.6, -63.5), (-63.6, -63.5), (-63.6, -48.7), (-56.5, -48.7), (-56.5, -44.3), (-52.6, -44.3), (-52.6, -9.), (-54.6, -9.), (-54.6, -7.4), (-53.3, -7.4), (-53.3, 8.2), (-54.6, 8.2), (-54.6, 9.4), (-52.6, 9.4), (-52.6, 46.1), (-56.4, 46.1),
       (-56.4, 49.2), (-63.4, 49.2), (-62.6, 63.2), (-81.2, 63.2), (-80.4, 50.), (-80.4, 8.9), (-83., 8.9), (-83., -8.1), (-80.4, -8.1)]


def teilung(weg, n):
    """Linienzug in n gleich lange Stücke teilen"""
    l = [0.]
    for p, q in zip(weg, weg[1:]):
        l.append(l[-1] + math.dist(p, q))
    aus, j = [], 0
    for i in range(n + 1):
        s = l[-1] * i / n
        while j < len(weg) - 2 and l[j + 1] < s:
            j += 1
        t = (s - l[j]) / max(1e-9, l[j + 1] - l[j])
        aus.append((weg[j][0] + (weg[j + 1][0] - weg[j][0]) * t, weg[j][1] + (weg[j + 1][1] - weg[j][1]) * t))
    return aus


def arkaden(B, weg, soll=3.9, reich=True, vasen=True, bruest=True, tief=False):
    """Bogengalerie: je Joch ein hohes Rundbogenfenster zwischen Pilastern, Gebälk, Balustrade mit Vasen"""
    st = B.st
    L = sum(math.dist(p, q) for p, q in zip(weg, weg[1:]))
    n = max(1, round(L / (soll if st == 0 or st == 1 and reich else 13. if st == 1 else 34.)))
    p = teilung(weg, n)
    for i, (a, b) in enumerate(zip(p, p[1:])):
        l = math.dist(a, b)
        if st == 2:
            P = B.fwand(a, b, TIEF, ZG0, [])
            for u in (.5,) if reich and l > 8 else ():
                B.tafel(P, 'bogen', l * u - 3., l * u + 3., 1.8, 6.4, .05)
            continue
        P = B.fwand(a, b, TIEF, ZG0, [dict(u=l / 2, z=1.6, b=l * 1.02, h=5.05, art='bogen', tief=.35, flach=not tief)] if st == 0 or reich else [])
        if reich and st == 0:
            for u in (0., l) if i == n - 1 else (0.,):
                B.pilaster(P, u, 1.6, ZG0, .74, .2)
        if st == 0 and reich:
            B.kasten(a, b, 0, l, TIEF, 1.5, 0., .24, 'stein', ohne='ulr', fase=.1)
    B.gebaelk(p, ZG0, ZG1, .42, False, ranke=False, zahn=False, knapp=True)
    if st == 2:
        return p
    if bruest and reich:
        B.balustrade(p, ZG1, 1.1, False)
    elif bruest and st == 0:
        for a, b in zip(p, p[1:]):
            k = max(1, round(math.dist(a, b) / .33))
            B.q([(*a, ZG1), (*b, ZG1), (*b, ZG1 + 1.1), (*a, ZG1 + 1.1)], 'baluster', [(0, 0), (k, 0), (k, 1), (0, 1)])
    if vasen and st == 0:
        for i in range(1, n, 2):
            P = B.lage(p[i], p[i + 1])
            x, y, _ = P(0, 0, -.1)
            B.sockel_(x, y, ZG1, ZG1 + 1.2, .6)
            B.vase(x, y, ZG1 + 1.2, 1.3)
    return p


def pavillon(B, a, b, tiefe, n, dach, dicht=1):
    """Eckpavillon: Obergeschoss über der Galerie (Schauseite a -> b, tiefe nach hinten), Mansarddach mit Figuren davor"""
    st, N = B.st, B.N
    P, l = B.lage(a, b), math.dist(a, b)
    e = [P(0, 0, -tiefe)[:2], a, b, P(l, 0, -tiefe)[:2]]  # hinten links ... gegen den Uhrzeigersinn: Seite, Schauseite, Seite, Rücken
    z1, z2 = 13.7, 15.2
    for i in range(4):
        p, q = e[i], e[(i + 1) % 4]
        m = math.dist(p, q)
        k = n if i in (1, 3) else 3
        Q = B.lage(p, q)
        d = m / k
        f = [dict(u=(j + .5) * d, z=9.0, b=d * 1.0, h=4.75, art='bogen', tief=.3, flach=i != 1 or st > 0) for j in range(k)] if st < 2 else []
        B.fwand(p, q, ZG1 - .4 if i != 3 else TIEF, z1, f)
        for j in range(2) if st == 2 and i == 1 else ():
            B.tafel(Q, 'bogen', m * (j + .5) / 2 - 3.6, m * (j + .5) / 2 + 3.6, 8.9, 13.6, .05)
        for j in range(k + 1) if i != 3 and st == 0 else ():
            B.pilaster(Q, min(max(j * d, .4), m - .4), 9., z1, .68, .2)
    B.gebaelk(e, z1, z2, .5, True, ranke=False, zahn=False, knapp=True)
    ein = lambda r, z: [(*P(r, 0, -r)[:2], z), (*P(l - r, 0, -r)[:2], z), (*P(l - r, 0, r - tiefe)[:2], z), (*P(r, 0, r - tiefe)[:2], z)]
    k0, k1, k2 = ein(0, z2 + .05), ein(1.5, 17.6), ein(1.3, 17.75)
    for u, o in ((k0, k1), (k1, k2)) if st == 0 else ((k0, k2),):
        for i in range(4):
            j = (i + 1) % 4
            N.schraeg([u[i], u[j], o[j], o[i]], dach)
    f0, f1 = (*P(tiefe / 2 + .6, 0, -tiefe / 2)[:2], 19.), (*P(l - tiefe / 2 - .6, 0, -tiefe / 2)[:2], 19.)
    N.schraeg([k2[0], k2[1], f1, f0], dach)
    N.schraeg([k2[1], k2[2], f1], dach)
    N.schraeg([k2[2], k2[3], f0, f1], dach)
    N.schraeg([k2[3], k2[0], f0], dach)
    if st == 2:
        return
    w = math.degrees(math.atan2(P(0, 0, 1)[0] - a[0], -(P(0, 0, 1)[1] - a[1])))
    for f in (f0, f1):
        B.vase(f[0], f[1], 18.9, 1.9, 'gold')
    for j in range(n + 1) if st == 0 else ():
        if j in (n // 2, n // 2 + 1) or j % dicht:
            continue
        x, y, _ = P(min(max(j * l / n, .5), l - .5), 0, -.1)
        B.sockel_(x, y, z2, z2 + .9, .75)
        B.statue(x, y, z2 + .9, 1.9, w)
    # Kartusche mit geschweiftem Giebel in der Mitte
    for s in (-1, 1):
        q = [P(l / 2 + s * 1.9, z2, .1), P(l / 2 + s * 1.9, z2, -.6), P(l / 2 + s * 1.9, 17., -.6), P(l / 2 + s * 1.9, 17., .1)]
        B.q(q if s > 0 else q[::-1], 'stein')
    B.q([P(l / 2 - 1.9, z2, .1), P(l / 2 + 1.9, z2, .1), P(l / 2 + 1.9, 16.9, .1), P(l / 2 - 1.9, 16.9, .1)], 'quader')
    B.q([P(l / 2 + 1.9, z2, -.6), P(l / 2 - 1.9, z2, -.6), P(l / 2 - 1.9, 16.9, -.6), P(l / 2 + 1.9, 16.9, -.6)], 'quader')
    B.rundgiebel(P, l / 2, 1.9, 16.9, .9, .45, n=4, feld=.1, tief=.6)
    B.tafel(P, 'kartusche', l / 2 - 1.5, l / 2 + 1.5, 14.6, 17.6, .16)
    for s in (-1.5, 0, 1.5) if st == 0 else ():
        x, y, _ = P(l / 2 + s, 0, -.2)
        B.statue(x, y, 17.4 + (.75 if s == 0 else .2), 2.2 if s == 0 else 1.7, w)


def prunk(B, ring, vorn, mitte, glocken):
    """Wallpavillon und Glockenspielpavillon: unten offene Bögen zwischen Hermenpfeilern, oben hohe Fenster, Kartuschengiebel, Kupferhaube. vorn: Nummern der Hofseiten, mitte: die mittlere"""
    st, N = B.st, B.N
    if st == 2:
        ring = [ring[i] for i in range(len(ring)) if i in (mitte, mitte + 1) or i % 3 == 1]
        vorn, mitte = (0, 1), next(i for i in range(len(ring)) if math.dist(ring[i], ring[(i + 1) % len(ring)]) > 6.5)
    n = len(ring)
    c = (sum(x for x, _ in ring) / n, sum(y for _, y in ring) / n)
    if st == 2:  # die wenigen Ecken liegen innen: so weit aufziehen, dass die Galerien wieder anstoßen
        ring = [(c[0] + (x - c[0]) * 1.09, c[1] + (y - c[1]) * 1.09) for x, y in ring]
    z0, z1, z2 = 8.1, 14.0, 15.4
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        l = math.dist(a, b)
        P = B.lage(a, b)
        gross = l > 3.9
        B.fwand(a, b, TIEF, z0, [])
        B.fwand(a, b, z0, z1, [dict(u=l / 2, z=8.5, b=min(5.4, l * .94), h=5.45, art='bogen', tief=.35, flach=st > 0 or i not in vorn)] if gross and st < 2 else [])
        if gross and (st == 0 or st == 1 and i in vorn):
            B.bogenloch(P, l / 2, 1.2, min(1.9, l * .29), 6.35 - 1.2 - min(1.9, l * .29), rahmen=.4)
        if st == 2:
            if gross:
                B.tafel(P, 'bogen', l * .1, l * .9, 8.4, 13.9, .05)
            continue
        for u in (.5, l - .5) if l > 2.4 and (st == 0 or i in vorn) else ():
            B.pilaster(P, u, 8.4, z1, .8, .3)
            if st == 0:
                B.pilaster(P, u, 1.2, 6.9, .8, .3)
            if i in vorn[1:4] and st == 0:  # Hermen tragen das Gebälk
                x, y, _ = P(u, 0, .72)
                d = P(0, 0, 1)[0] - a[0], P(0, 0, 1)[1] - a[1]
                B.sockel_(x, y, TIEF, 3.7, .85, (-d[1], d[0]))
                B.statue(x, y, 3.7, 3.0, math.degrees(math.atan2(d[0], -d[1])))
        w = math.degrees(math.atan2(P(0, 0, 1)[0] - a[0], -(P(0, 0, 1)[1] - a[1])))
        if i == mitte:
            B.q([P(l / 2 - 2.8, z2 - .4, .3), P(l / 2 + 2.8, z2 - .4, .3), P(l / 2 + 2.4, 18.4, .3), P(l / 2 - 2.4, 18.4, .3)], 'quader')
            B.q([P(l / 2 + 2.8, z2 - .4, -.6), P(l / 2 - 2.8, z2 - .4, -.6), P(l / 2 - 2.4, 18.4, -.6), P(l / 2 + 2.4, 18.4, -.6)], 'quader')
            for s in (-1, 1):
                q = [P(l / 2 + s * 2.8, z2 - .4, .3), P(l / 2 + s * 2.8, z2 - .4, -.6), P(l / 2 + s * 2.4, 18.4, -.6), P(l / 2 + s * 2.4, 18.4, .3)]
                B.q(q if s > 0 else q[::-1], 'stein')
            B.rundgiebel(P, l / 2, 2.4, 18.4, 1.5, .75, n=6, feld=.3, tief=.6)
            B.tafel(P, 'kartusche', l / 2 - 2.3, l / 2 + 2.3, 14.3, 18.9, .4)
            x, y, _ = P(l / 2, 0, -.1)
            if glocken:  # Zifferblatt vor dem mittleren Fenster
                for r_, mat, v in ((1.25, 'gold', .30), (1.1, 'blau', .34)):
                    B.q([P(l / 2 + math.cos(2 * math.pi * j / 14) * r_, 11.6 + math.sin(2 * math.pi * j / 14) * r_, v) for j in range(14)], mat)
                for g, r_ in ((62, .6), (-28, .9)) if st == 0 else ():
                    co, si = math.cos(math.radians(g)), math.sin(math.radians(g))
                    B.q([P(l / 2 + co * x_ - si * y_, 11.6 + si * x_ + co * y_, .38) for x_, y_ in ((-.15, -.05), (r_, -.03), (r_, .03), (-.15, .05))], 'gold')
                B.vase(x, y, 20.4, 2.2)
            else:  # Herkules trägt die Weltkugel
                B.sockel_(x, y, 20., 20.7, .9)
                B.statue(x, y, 20.7, 2.0, w)
                N.dreh([(0, 22.5), (.62, 22.75), (.85, 23.3), (.62, 23.9), (0, 24.15)], 'figur', n=8 if st == 0 else 5, mitte=(x, y), zu=False)
        elif gross and (st == 0 or i in vorn):
            B.rundgiebel(P, l / 2, l * .30, z2 - .1, 1.0, .6, n=4, feld=.15, tief=.5)
            if i in vorn:
                B.tafel(P, 'kartusche', l / 2 - 1.1, l / 2 + 1.1, 14.3, 16.5, .3)
    B.gebaelk(ring, 6.9, z0, .5, ranke=False, zahn=False, knapp=True)
    B.gebaelk(ring, z1, z2, .55, ranke=False, zahn=False)
    if st == 0:
        for i, (x, y) in enumerate(ring):
            if i in vorn or (i - 1) % n in vorn:
                d = (x - c[0], y - c[1])
                B.sockel_(x - d[0] * .02, y - d[1] * .02, z2, z2 + .8, .9)
                B.statue(x - d[0] * .02, y - d[1] * .02, z2 + .8, 2.1, math.degrees(math.atan2(d[0], -d[1])))
            else:
                B.vase(x, y, z2, 1.8)
    skal = lambda k, z: [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k, z) for x, y in ring]
    B.haut([skal(.94, z2 + .05), skal(.74, 18.3), skal(.77, 18.45), skal(.34, 19.9)] if st == 0 else [skal(.94, z2 + .05), skal(.76, 18.4), skal(.34, 19.9)][::st], 'kupferdach', 14, kantig=True)
    N.flaeche(skal(.34, 19.9), 'kupferdach')
    v0 = ring[vorn[0]]
    weg = [v0] + [ring[(i + 1) % n] for i in vorn]
    if st < 2:  # Freitreppe
        s = [(3.4, TIEF), (3.4, .3), (2.8, .3), (2.8, .6), (2.2, .6), (2.2, .9), (1.6, .9), (1.6, 1.2), (0, 1.2)] if st == 0 else [(3.4, TIEF), (3.4, .1), (1.6, 1.2), (0, 1.2)]
        B.profil(weg, s, 'stein', False)


def kronentor(B):
    st, N, c = B.st, B.N, (69.6, .3)
    ring = [(65.9, -5.8), (74., -5.8), (74.8, -2.9), (74.8, 3.5), (74., 6.4), (65.9, 6.4), (64.4, 3.5), (64.4, -2.9)]
    if st == 2:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            B.fwand(a, b, TIEF, ZG1 + .3, [])
        N.flaeche([(*p, ZG1 + .32) for p in ring], 'stein')
        for k in range(4):
            B.sockel_(c[0] + (3.2, 3.2, -3.2, -3.2)[k], c[1] + (3.2, -3.2, 3.2, -3.2)[k], ZG1, 15., 2.2)
        B.haut([[(c[0] + q[0], c[1] + q[1], z) for q in (rot4(k, (-5., -5.)) for k in range(4))] for z in (13.4, 16.2)], 'stein', 4)
        N.dreh([(4.4, 16.2), (2.5, 18.1), (3.4, 20.3), (1.2, 23.2)], 'haube', n=6, mitte=c, zu=False)
        N.dreh([(1.1, 23.2), (1.3, 26.), (0, 27.9)], 'gold', n=4, mitte=c, zu=False)
        return
    for i in range(8):
        a, b = ring[i], ring[(i + 1) % 8]
        l = math.dist(a, b)
        P = B.fwand(a, b, TIEF, ZG1, [])
        if i in (2, 6):
            B.bogenloch(P, l / 2, 0, 1.75, 4.5, rahmen=.45)
        if st == 2:
            continue
        for u in (.55, l - .55) if i in (2, 6) else (l / 2,):
            x, y, _ = P(u, 0, .7)
            if i % 4 != 0:
                B.sockel_(x, y, TIEF, 1.8, 1.2)
                B.saeule(x, y, 1.8, ZG0, .36, n=8)
    B.gebaelk(ring, ZG0, ZG1 + .3, .85, ranke=False, zahn=False)
    N.flaeche([(*p, ZG1 + .32) for p in ring], 'stein')
    turmstufe(B, c, ZG1 + .3, 14.8, 3.0, 3.0, 1.75, True, .30, .9, .60)
    if st == 2:
        N.dreh([(2., 8.), (2., 14.8)], 'dunkel', n=4, mitte=c, zu=False)
    r8 = achtring(c, 5.0, 5.0, .52)
    N.flaeche([(*p, 14.7) for p in r8[::-1]], 'stein')
    B.gebaelk(r8, 14.6, 16.2, .55, ranke=False, zahn=False)
    if st == 0:
        for k in range(4):
            a, b = [(c[0] + q[0], c[1] + q[1]) for q in (rot4(k, (-2.6, -5.)), rot4(k, (2.6, -5.)))]
            P = B.lage(a, b)
            B.rundgiebel(P, 2.6, 2.2, 15.9, 1.1, .65, n=5, feld=.3, tief=.4)
            B.tafel(P, 'kartusche', 1.5, 3.7, 14.7, 16.9, .4)
        for x, y in r8:
            B.statue(x - (x - c[0]) * .06, y - (y - c[1]) * .06, 16.2, 2.2, math.degrees(math.atan2(x - c[0], -(y - c[1]))))
    n = (16, 10, 6)[st]
    N.flaeche([(*p, 16.22) for p in r8], 'stein')
    N.dreh([(4.5, 16.2), (3.3, 17.1), (2.5, 18.1)], 'haube', n=n, mitte=c, zu=False)
    zw = [(2.75, 18.5), (3.25, 19.3), (3.45, 20.3), (3.25, 21.2), (2.5, 22.), (1.7, 22.6), (1.15, 23.2), (.95, 24.)]
    N.dreh([(2.5, 18.1), (2.85, 18.2), (2.85, 18.5), (2.7, 18.55)] if st < 2 else [(2.6, 18.1), (2.7, 18.55)], 'gold', n=n, mitte=c, zu=False)
    N.dreh(zw if st == 0 else zw[::2] + [zw[-1]], 'haube', n=n, mitte=c, zu=False)
    if st < 2:
        for i in range(8 if st == 0 else 0):  # goldene Blattranken auf der Haube
            g = math.pi / 4 * i + math.pi / 8
            for ((r0, z0), (r1, z1)), b0, b1 in zip(zip(zw[:5], zw[1:6]), (.16, .42, .30, .44, .22), (.42, .30, .44, .22, .06)):
                f = lambda r_, z, b_, s: (c[0] + math.cos(g) * (r_ + .07) - math.sin(g) * b_ * s, c[1] + math.sin(g) * (r_ + .07) + math.cos(g) * b_ * s, z)
                B.q([f(r0, z0, b0, -1), f(r0, z0, b0, 1), f(r1, z1, b1, 1), f(r1, z1, b1, -1)], 'gold')
    N.dreh([(.95, 24.), (1.3, 24.2), (1.2, 24.6), (.8, 24.9), (1.25, 25.7), (1.35, 26.1), (1.0, 26.8), (.35, 27.1), (.25, 27.4), (0, 27.9)] if st == 0 else [(.9, 24.), (1.2, 26.), (0, 27.9)], 'gold', n=(10, 6, 4)[st], mitte=c, zu=False)


SG2 = [(-80.6, -63.5), (-63.6, -63.5), (-56.5, -46.5), (-53., -44.3), (-53., -7.4), (-53., 8.2), (-53., 46.1), (-56.4, 48.), (-62.6, 63.2), (-81.2, 63.2), (-81., 8.9), (-83., 8.9), (-83., -8.1), (-81., -8.1)]


def sempergalerie(B):
    """Gemäldegalerie zwischen Hof und Theaterplatz: zwei Bogengeschosse, Mitte als Triumphbogen mit offener Durchfahrt, Attika, Kuppel"""
    st, N = B.st, B.N
    SG_ = SG2 if st == 2 else SG1
    n = len(SG_)
    zt, zs = 3.35, 5.2                                    # Durchfahrt: halbe Breite, Kämpfer
    ym = .4
    for i in range(n):
        a, b = SG_[i], SG_[(i + 1) % n]
        l = math.dist(a, b)
        P = B.lage(a, b)
        tor = abs(a[0] - b[0]) < .1 and a[1] * b[1] < 0 and l < 20
        hof = abs(a[0] + 52.6) < 1.5
        if tor:
            u = abs(ym - a[1])
            N.wand(a, b, TIEF, 9.6, 'quader', [dict(u=u, z=TIEF, b=2 * zt, h=zs - TIEF, bogen='rund', fuell=None, tief=0., fein=(5, 3, 1)[st])], plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
            B.fwand(a, b, 9.6, 19.4, [dict(u=u + s * 5., z=11.2, b=3.9 if s else 4.6, h=7.8, art='bogen', tief=.5, flach=st > 0) for s in (-1, 0, 1)] if st < 2 else [])
            for s in (-1, 1) if st < 2 else ():
                nische(B, P, u + s * 5.3, 2.6, .85, 3.4, .6, 2.5)
                for q in (4.1, 6.6):
                    B.pilaster(P, u + s * q if abs(s * q) < l / 2 else l / 2 + s * (l / 2 - .7), 1.0, 9.4, 1.1, .35, 'lisene')
                    B.pilaster(P, u + s * (2.5 if q < 5 else 7.), 10.8, 19.4, 1.1, .35)
            if st == 0:  # Archivolte der Durchfahrt
                w = [(-zt * math.cos(math.pi * k / 10), zs + zt * math.sin(math.pi * k / 10)) for k in range(11)]
                o = [(x * 1.18, zs + (z - zs) * 1.18) for x, z in w]
                for (p0, p1, q1, q0) in zip(o, o[1:], w[1:], w):
                    B.q([P(u + x, z, .2) for x, z in (p0, q0, q1, p1)], 'stein')
                    B.q([P(u + p0[0], p0[1], .2), P(u + p1[0], p1[1], .2), P(u + p1[0], p1[1], 0), P(u + p0[0], p0[1], 0)], 'stein')
                    B.q([P(u + q0[0], q0[1], .2), P(u + q0[0], q0[1], 0), P(u + q1[0], q1[1], 0), P(u + q1[0], q1[1], .2)], 'stein')
            continue
        k = max(1, round(l / (4.95 if st < 2 else 17))) if l > (4 if st < 2 else 20) else 0
        d = l / max(k, 1)
        us = [(j + .5) * d for j in range(k)]
        eng = st == 0 and l > 20
        B.fwand(a, b, TIEF, 9.6, [dict(u=u, z=1.9, b=3.5 if st < 2 else 8., h=6.7, art='bogen', tief=.5, flach=not eng) for u in us])
        B.fwand(a, b, 9.6, 19.4, [dict(u=u, z=11.1, b=3.9 if st < 2 else 9., h=7.7, art='bogen', tief=.5, flach=True) for u in us])
        if st < 2 and l > 4:
            for j in range(k + 1):
                u = min(max(j * d, .6), l - .6)
                if st == 0:
                    B.pilaster(P, u, 1.0, 9.5, .95, .2, 'lisene')
                if st == 0 or j % 2:
                    B.pilaster(P, u, 10.8, 19.4, .95, .24)
    if st < 2:
        B.profil(SG_, [(0, 9.5), (.3, 9.8), (.38, 10.3), (.38, 10.6), (0, 10.8)] if st == 0 else [(0, 9.5), (.38, 10.3), (0, 10.8)], 'stein')
        if st == 0:
            for teil in (SG_[-2:] + SG_[:10], SG_[10:23]):
                B.profil(teil, [(.2, TIEF), (.2, .9), (0, 1.1)], 'stein', False)
    B.gebaelk(SG_, 19.4, 21.7, .7, ranke=False, zahn=st == 0, knapp=st == 1)
    B.balustrade(SG_, 21.7, 1.2, True)
    N.flaeche([(*p, 21.72) for p in SG_], 'boden')
    # Attika
    for y0, y1 in ((-60.2, -8.3), (9.2, 59.8)):
        x0, x1 = -77.6, -56.4
        e = [(x0, y0), (-66.5 if y0 < -20 else x1, y0), (x1, max(y0, -45.)), (x1, min(y1, 45.)), (-66.5 if y1 > 20 else x1, y1), (x0, y1)]
        e = [p for i, p in enumerate(e) if p != e[i - 1]]
        for a, b in zip(e, e[1:] + e[:1]):
            B.fwand(a, b, 21.7, 24.6, [])
            k = round(math.dist(a, b) / 4.95)
            for j in range(k if st == 0 else 0):
                B.rechteck(B.lage(a, b), (j + .5) * math.dist(a, b) / k, 22.7, 2.4, 1.2)
        if st < 2:
            B.profil(e, [(0, 24.3), (.35, 24.5), (.35, 24.95), (0, 25.)], 'stein')
        N.flaeche([(*p, 25.) for p in e], 'dach')
        for j in range(8 if st < 2 else 2):  # Oberlichter
            y = y0 + (y1 - y0) * (j + .5) / (8 if st < 2 else 2)
            for x in (-72.5, -61.8):
                if not (abs(y) > 44 and x > -65):
                    h = 1.9 if st < 2 else 9.
                    N.flaeche([(x - 2.2, y - h, 25.3), (x + 2.2, y - h, 25.3), (x + 2.2, y + h, 25.3), (x - 2.2, y + h, 25.3)], 'glas')
    # Mittelbau: Attika mit Figuren, Trommel, Kuppel
    m = [(-81.8, -8.), (-54.4, -8.), (-54.4, 8.8), (-81.8, 8.8)]
    for i, (a, b) in enumerate(zip(m, m[1:] + m[:1])):
        P = B.fwand(a, b, 21.7, 24.6, [])
        l = math.dist(a, b)
        if i % 2 and st < 2:
            for s in (-1, 0, 1):
                B.tafel(P, 'kartusche', l / 2 + s * 4.8 - 1.4, l / 2 + s * 4.8 + 1.4, 21.9, 24.7, .06)
            for u in (.9, l / 2 - 2.5, l / 2 + 2.5, l - .9):
                x, y, _ = P(u, 0, -.3)
                B.statue(x, y, 25., 2.4, 90. if i == 1 else -90.)
    B.profil(m, [(0, 24.4), (.4, 24.6), (.4, 25.), (0, 25.05)] if st < 2 else [(0, 24.4), (0, 25.05)], 'stein')
    N.flaeche([(*p, 25.05) for p in m], 'boden')
    c = (-69.6, .4)
    r8 = B.ringn(6.3, c)
    for a, b in zip(r8, r8[1:] + r8[:1]) if st < 2 else ():
        P, l = B.lage(a, b), math.dist(a, b)
        B.fwand(a, b, 25., 26.6, [])
        if st < 2:
            B.rechteck(P, l / 2, 25.3, 2.2, 1.1)
    if st < 2:
        B.profil(r8, [(0, 26.3), (.35, 26.6), (.35, 26.9), (0, 27.)], 'stein')
    B.haut([[(*p, z) for p in B.ringn(r_, c)] for r_, z in ((6.3, 26.95 if st < 2 else 25.), (5.7, 28.2), (4.3, 29.3), (2.3, 30.), (2.3, 30.9), (0.6, 31.6))][::(1, 2, 5)[st]] + ([[(*p, 31.6) for p in B.ringn(.6, c)]] if st == 1 else []), 'dach', 8, kantig=True)
    # Durchfahrt: Wände, Tonne, Gurtbögen
    x0, x1 = -53.3, -83.
    bo = [(ym + zt * math.cos(math.pi * k / 10), zs + zt * math.sin(math.pi * k / 10)) for k in range(0, 11, (1, 2, 5)[st])]
    for s in (1, -1):
        y = ym + s * zt
        q = [(x0, y, TIEF), (x1, y, TIEF), (x1, y, zs), (x0, y, zs)]
        B.q(q if s < 0 else q[::-1], 'quader')
        if st == 0:
            for k in range(1, 6):
                B.pilaster(B.lage((x0, y), (x1, y)) if s > 0 else B.lage((x1, y), (x0, y)), k * 29.7 / 6, .2, zs, .9, .14, 'lisene')
    for (y0, z0), (y1, z1) in zip(bo, bo[1:]):
        B.q([(x0, y1, z1), (x1, y1, z1), (x1, y0, z0), (x0, y0, z0)], 'stein')


def terrasse(B, weg, wand, h=1.5):
    """Vorgelegte Terrasse eines Eckpavillons mit Balustrade; der Bogen in der Mitte trägt die Treppe. weg: Vorderkante samt Enden, wand: Anschluss an das Haus"""
    st, N = B.st, B.N
    if st == 2:
        return
    for a, b in zip(weg, weg[1:]):
        B.fwand(a, b, TIEF, h, [])
        if st == 0:
            B.kasten(a, b, 0, math.dist(a, b), h - .25, h, 0., .14, 'stein', ohne='lr')
    N.flaeche([(*p, h + .01) for p in weg + wand], 'boden')
    k = next(i for i, (a, b) in enumerate(zip(weg, weg[1:])) if .9 < math.dist(a, b) < 3.2)  # erste kurze Kante: Beginn des Bogens
    e = len(weg) - 1 - next(i for i, (a, b) in enumerate(zip(weg[::-1], weg[-2::-1])) if .9 < math.dist(a, b) < 3.2)
    B.balustrade(weg[:k + 1], h, 1., False)
    B.balustrade(weg[e:], h, 1., False)
    if st < 2:
        s = [(1.9, TIEF), (1.9, .3), (1.4, .3), (1.4, .6), (.9, .6), (.9, .9), (.45, .9), (.45, 1.2), (0, 1.2)] if st == 0 else [(1.9, TIEF), (1.9, .1), (0, 1.4)]
        B.profil(weg[k:e + 1], s, 'stein', False)
        for p in (weg[k], weg[e]):
            B.sockel_(*p, h, h + 1.15, .7)
            B.vase(*p, h + 1.15, 1.5)


def zwinger(lib, aus):
    lat, lon, nord = 51.053035, 13.73384, 147.7
    M = Mal('zwinger', lib, aus, name='Dresdner Zwinger', gross=2.2, atlas=(2048, 1024, 512))
    stein = dict(hell=.33, farbe=(1.16, 1., .79), schmutz=.62, var=.22, streifen=.60, patina=.22, kante=0, dreck=(.055, .048, .038))
    stoffe_barock(M, stein, dach=dict(hell=.10, farbe=(1.04, 1., .92), schmutz=.3, var=.14, streifen=.3, patina=.1, kante=0), figur=(.27, .24, .19))
    M.foto('kupferdach', 'eu_schar', 2.6, einfarbig=True, hell=.36, farbe=(.74, 1.06, .95), schmutz=.4, var=.16, streifen=.5, patina=0, kante=0, dreck=(.16, .17, .14))
    M.farbton('boden', (.27, .24, .20), rau=.9, schmutz=.5, var=.1, streifen=0, kante=0, dichte=.4)
    M.farbton('dunkel', (.035, .032, .028), rau=.95, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.5)
    M.farbton('haube', (.030, .030, .034), rau=.5, schmutz=.3, var=.16, streifen=.25, kante=0, dichte=1.)
    M.farbton('gold', (.72, .47, .10), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=1.5)
    M.farbton('blau', (.10, .20, .42), rau=.4, schmutz=.1, var=.05, streifen=0, kante=0, dichte=2.)
    M.farbton('glas', (.30, .36, .38), rau=.3, schmutz=.3, var=.1, streifen=.1, kante=0, dichte=.5)
    F = figurensatz(M, ('frau', 'alter', 'dame', 'prophet'), 64)
    for st in (0, 1, 2):
        B = Barock(M, 'zwinger%d' % st, st, F[st])
        B.sparsam = True
        N = B.N
        for innen, aussen in ((ZI1, ZA1), (ZI2, ZA2), (ZI3, ZA3), (ZI4, ZA4)):
            p = arkaden(B, innen)
            q = arkaden(B, aussen, 4.6, reich=False, vasen=False)
            N.flaeche([(*w, ZG1 + .02) for w in p + q], 'boden')
            for a, b in ((p[-1], q[0]), (q[-1], p[0])) if st == 2 else ():  # Stirnseiten: aus der Ferne sind die Pavillons davor schmaler
                B.fwand(a, b, TIEF, ZG1, [])
        # Untergeschoss der Eckpavillons, dahinter flache Säle
        for a, b in (((-16.7, -52.4), (-52.3, -52.4)), ((65.6, -52.1), (29.5, -52.1)), ((-52.5, 53.5), (-16.6, 53.5)), ((31.8, 53.2), (67.2, 53.2))):
            arkaden(B, [a, b], 3.25, vasen=False, tief=a[0] < 0 and b[0] < 0)
        for a, b, dach in (((-23.2, -52.5), (-52.3, -52.5), 'kupferdach'), ((66.4, -52.2), (36.2, -52.2), 'dach'), ((-52.5, 53.6), (-23.4, 53.6), 'kupferdach'), ((37.7, 53.3), (67.3, 53.3), 'dach')):
            pavillon(B, a, b, 10.4, 9, dach, 1 if a[0] < 0 and b[0] < 0 else 2)
        N.flaeche([(x, y, ZG1 + .02) for x, y in ((-23.4, -62.9), (-16.7, -62.9), (-16.7, -52.4), (-23.4, -52.4))], 'boden')
        N.flaeche([(x, y, ZG1 + .02) for x, y in ((29.5, -62.9), (36.4, -62.9), (36.4, -52.1), (29.5, -52.1))], 'boden')
        N.flaeche([(x, y, ZG1 + .02) for x, y in ((-23.5, 53.5), (-16.6, 53.5), (-16.6, 63.7), (-23.5, 63.7))], 'boden')
        N.flaeche([(x, y, ZG1 + .02) for x, y in ((31.8, 53.2), (37.8, 53.2), (37.8, 63.7), (31.8, 63.7))], 'boden')
        for weg in ([(-26.9, 86.7), (-50.5, 86.4), (-53.8, 83.5), (-53.8, 65.8), (-52.5, 63.6)], [(67.3, 63.9), (69., 66.9), (69.2, 83.4), (66., 86.6), (41., 86.8)]):
            p = arkaden(B, weg, 4.6, reich=False, vasen=False)
            N.flaeche([(*w, ZG1 + .02) for w in p + [(p[0][0], p[-1][1]) if p[-1][0] < 0 else (41.1, 63.8)]], 'boden')
            m = (sum(x for x, _ in p) / len(p), 75.)
            N.dreh([(6., ZG1), (5.6, ZG1 + .8), (0, ZG1 + 3.2)] if st < 2 else [(6., ZG1), (0, ZG1 + 3.2)], 'glas', n=4, mitte=m, zu=False)
        # Übergänge zur Sempergalerie, Atelier, Mauer des Nymphenbads
        for a, b in (((-52.2, -58.9), (-63.6, -58.9)), ((-63.4, 57.6), (-52.4, 57.6))):
            arkaden(B, [a, b], 3.8, reich=False, vasen=False, bruest=False)
            s = 4. if a[1] > 0 else -4.
            N.flaeche([(x, y, ZG1 + .02) for x, y in ((a[0], a[1]), (b[0], b[1]), (b[0], b[1] + s), (a[0], a[1] + s))], 'boden')
            B.fwand((b[0], b[1] + s), (a[0], a[1] + s), TIEF, ZG1, [])
        at = [(-63.8, -85.6), (-48.8, -85.6), (-48.8, -62.9), (-63.8, -62.9)]
        for a, b in zip(at, at[1:] + at[:1]):
            P, l = B.fwand(a, b, TIEF, 7.4, []), math.dist(a, b)
            for j in range(round(l / 4) if st < 2 else 0):
                B.rechteck(P, (j + .5) * l / round(l / 4), 2., 1.6, 3.2)
        if st < 2:
            B.profil(at, [(0, 7.), (.35, 7.3), (.35, 7.6), (0, 7.7)], 'stein')
        N.flaeche([(*p, 7.5) for p in at], 'dach')
        ny = [(-48.8, -86.), (-47.9, -90.2), (-42., -97.8), (-37.3, -101.6), (-33., -98.), (-28.6, -90.), (-27.2, -86.)]
        for a, b in zip(ny, ny[1:]) if st < 2 else ():
            B.fwand(a, b, TIEF, 5., [])
            B.fwand(b, a, TIEF, 5., [])
        # Langgalerie mit Kronentor
        i1 = arkaden(B, [(67.2, 53.2), (66.9, 14.1), (65.9, 6.4)], 4.0)
        i2 = arkaden(B, [(65.9, -5.8), (65.6, -52.1)], 4.0)
        a = arkaden(B, [(72., -65.9), (74., -5.8)], 4.6, reich=False, vasen=False)
        b = arkaden(B, [(74., 6.4), (75., 64.6)], 4.6, reich=False, vasen=False)
        N.flaeche([(*w, ZG1 + .02) for w in i2 + [(65.6, -52.), (66.4, -52.), (66.4, -65.9)] + a], 'boden')
        N.flaeche([(*w, ZG1 + .02) for w in b + [(68.9, 66.9), (67.3, 63.9), (67.3, 53.)] + i1], 'boden')
        B.fwand((59., -65.9), (72., -65.9), TIEF, ZG1, [])
        B.fwand((75., 64.6), (68.9, 66.9), TIEF, ZG1, [])
        kronentor(B)
        prunk(B, WP, (5, 6, 7, 8, 9), 7, False)
        prunk(B, GP, (10, 11, 0, 1, 2), 0, True)
        sempergalerie(B)
        terrasse(B, [(-16.8, -48.4), (-34.9, -48.5), (-35.7, -46.9), (-37.4, -45.7), (-39.6, -45.7), (-41.1, -46.7), (-42., -48.5), (-52.8, -48.6), (-52.8, -52.4)], [(-16.8, -52.4)])
        terrasse(B, [(65.5, -48.1), (54.7, -48.1), (53.9, -46.1), (52.2, -44.9), (50., -44.9), (48.5, -45.9), (47.5, -48.1), (29.6, -48.2), (29.6, -52.)], [(65.5, -52.)])
        terrasse(B, [(-52.6, 53.4), (-52.6, 49.4), (-41.6, 49.6), (-40.8, 47.8), (-39.1, 46.6), (-37.2, 46.5), (-35.4, 47.6), (-34.4, 49.7), (-16.7, 49.8), (-16.7, 53.4)], [])
        terrasse(B, [(31.9, 53.1), (31.9, 50.4), (49.3, 50.4), (50., 49.), (51.7, 47.8), (53.5, 47.7), (55.4, 48.8), (56.3, 50.5), (67.2, 50.6), (67.2, 53.1)], [])
        stufe(M, st, N, (.08, .4, 1.8))
    w = weltpunkt(lat, lon, nord)
    u = [(-84., -65.), (-66., -87.), (-51., -90.), (-46., -99.), (-37., -103.), (-30., -99.), (-24., -97.), (-12., -107.), (3., -112.), (13., -112.), (28., -104.), (38., -93.), (41., -86.), (72., -87.), (74., -60.), (76.5, -6.), (76.5, 7.), (77., 66.), (70.5, 68.),
         (70.5, 86.), (58., 91.), (42., 92.), (33., 103.), (20., 110.), (12., 115.), (4., 115.), (-8., 109.), (-19., 101.), (-26., 92.), (-44., 91.), (-52., 87.), (-57., 74.), (-63., 70.), (-82., 65.), (-84.5, 9.), (-84.5, -10.)]
    M.fertig(lat, lon, nord, wikidata='Q155107', name_lokal='Zwinger', sicht=3000, enge=[{'a': [-53.3, .4], 'b': [-83., .4], 'frei': 3.3, 'hoch': 5.2}], **boden([w(*p) for p in u], 116.), deckt=['semper-gallery', 'mathematisch-physikalischer-salon', 'franzosischer-pavillon-zwinger-dresden', 'deutscher-pavillon', 'glockenspielpavillon'])


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['hofkirche', 'frauenkirche', 'semperoper', 'zwinger']):
        globals()[w](a[0], a[1])
