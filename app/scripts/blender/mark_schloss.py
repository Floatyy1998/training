# Dresden: Residenzschloss mit Hausmannsturm, Ecktürmen, Zwerchhäusern, Georgenbau und dem Übergang zur Hofkirche.
# Umriss, Türme und Höhen aus der Karte (S/wahrzeichen/teile/dresden-castle.json), Gliederung nach Fotos (S/mark/europa/ref/schloss, ref/georg). Achsen: -x Elbe und Hofkirche, +y Altmarkt-Seite (Osten).
# Aufruf: blender -b --factory-startup -P mark_schloss.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Barock, figurensatz, stoffe_barock, weltpunkt  # noqa: E402
from mark_dresden import boden, elbsand, stufe  # noqa: E402

E, F, GE = 17., 30., 25.2                                       # Traufe und First der Flügel, Traufe des Georgenbaus
TIEF = -1.6
C8 = math.cos(math.pi / 8)


def achteck(c, sw, z=None):
    """Achteck der Schlüsselweite sw, Seiten längs der Achsen, gegen den Uhrzeigersinn"""
    r = sw / 2 / C8
    p = [(c[0] + r * math.cos(math.pi / 8 + math.pi / 4 * k), c[1] + r * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]
    return p if z is None else [(*q, z) for q in p]


def klotz(B, P, u0, u1, z0, z1, v0, v1, mat, ohne=''):
    q = B.q
    q([P(u0, z0, v1), P(u1, z0, v1), P(u1, z1, v1), P(u0, z1, v1)], mat)
    if 'o' not in ohne:
        q([P(u0, z1, v1), P(u1, z1, v1), P(u1, z1, v0), P(u0, z1, v0)], mat)
    if 'u' not in ohne:
        q([P(u0, z0, v0), P(u1, z0, v0), P(u1, z0, v1), P(u0, z0, v1)], mat)
    if 's' not in ohne:
        q([P(u0, z0, v0), P(u0, z0, v1), P(u0, z1, v1), P(u0, z1, v0)], mat)
        q([P(u1, z0, v1), P(u1, z0, v0), P(u1, z1, v0), P(u1, z1, v1)], mat)
    if 'h' not in ohne:
        q([P(u1, z0, v0), P(u0, z0, v0), P(u0, z1, v0), P(u1, z1, v0)], mat)


def paar(B, P, u, z, h, b=1.45, v=.06, verdachung=True):
    """Gekuppeltes Fenster: zwei Lichter in gemeinsamem Sandsteinrahmen, Sohlbank und Sturzgesims"""
    if B.st:
        return
    for s in (-1, 1):
        B.rechteck(P, u + s * b * .52, z, b, h, v)
    klotz(B, P, u - b * 1.22, u + b * 1.22, z - .22, z, 0, .22, 'stein', 'hu')
    if verdachung:
        klotz(B, P, u - b * 1.25, u + b * 1.25, z + h, z + h + .26, 0, .30, 'stein', 'h')


def fassade(B, a, b, frei=(), reihen=((6.9, 3.5), (12.1, 3.4)), z1=E, teil=6.2, mat='putz', sockel=5.3, grund=True, rand=1.):
    """Schlossfront: Quadersockel mit kleinen Fenstern, darüber geputzte Geschosse mit gekuppelten Fenstern, Traufgesims"""
    P, l, st = B.lage(a, b), math.dist(a, b), B.st
    pl = B.M.plan((b[1] - a[1], a[0] - b[0], 0.))
    if st == 2:
        B.N.wand(a, b, TIEF, z1, mat, plan=pl)
        return P
    B.N.wand(a, b, TIEF, sockel, 'quader', plan=pl)
    B.N.wand(a, b, sockel, z1, mat, plan=pl)
    klotz(B, P, 0, l, sockel - .2, sockel + .2, 0, .16, 'stein', 'hs' if st else 'h')
    klotz(B, P, 0, l, z1 - .75, z1 + .05, 0, .46, 'stein', 'hs' if st else 'h')
    if st:
        return P
    n = max(1, round((l - 2 * rand) / teil))
    for i in range(n):
        u = rand + (l - 2 * rand) * (i + .5) / n
        if any(x0 < u < x1 for x0, x1 in frei):
            continue
        for z, h in reihen:
            paar(B, P, u, z, h)
        if grund:
            B.rechteck(P, u, 1.9, 1.25, 1.9, .06)
    return P


def zwerchhaus(B, P, u, w, k, z=E, h=(4.4, 3.7, 2.1), first=F, mat='putz', zier=True, b1=None):
    """Zwerchhaus der Renaissance: zwei Geschosse und ein kleines drittes, Schneckenvoluten, Gesimse, Dreiecksgiebel, Kegel; k: Steigung des Hauptdachs"""
    st, v, d = B.st, .14, .55
    z1, z2, z3 = z + h[0], z + h[0] + h[1], z + sum(h)
    r1, r2, r3 = w / 2, w * .28, w * .155
    zr = min(first - .5, z1 + r1 * 1.0)
    t = lambda y: -max(.3, (y - z) / k)                          # Tiefe, in der das Hauptdach die Höhe y erreicht
    if st == 2:
        o = [(-r1, z - .6), (r1, z - .6), (r1, z1), (r2, z2), (0, z3 + 1.), (-r2, z2), (-r1, z1)]
        B.q([P(u + x, y, v) for x, y in o], mat)
        B.q([P(u + x, y, -d) for x, y in ((r1, z1), (-r1, z1), (-r2, z2), (0, z3 + 1.), (r2, z2))], 'stein')
    else:
        B.q([P(u - r1, z - .8, v), P(u + r1, z - .8, v), P(u + r1, z1, v), P(u - r1, z1, v)], mat)
        klotz(B, P, u - r2, u + r2, z1, z2, -d, v, mat, 'uo')
        klotz(B, P, u - r3, u + r3, z2, z3, -d, v, 'stein', 'uo')
        for zo, r, a in ((z1, r1, .30), (z2, r2, .26), (z3, r3, .30)):
            klotz(B, P, u - r - .16, u + r + .16, zo - .22, zo + .16, -d - .1, v + a, 'stein', 'h')
        zg = z3 + .16
        g, hg = r3 + .45, r3 * .95 + .35
        B.q([P(u - g, zg, v + .25), P(u + g, zg, v + .25), P(u, zg + hg, v + .25)], 'stein')
        B.q([P(u + g, zg, -d), P(u - g, zg, -d), P(u, zg + hg, -d)], 'stein')
        B.q([P(u + g, zg, v + .25), P(u + g, zg, -d), P(u, zg + hg, -d), P(u, zg + hg, v + .25)], 'stein')
        B.q([P(u - g, zg, -d), P(u - g, zg, v + .25), P(u, zg + hg, v + .25), P(u, zg + hg, -d)], 'stein')
        n = 4 if st == 0 else 2
        for ra, rb, za, zb in ((r2, r1 - .1, z1 + .16, z2 - .3), (r3, r2 - .05, z2 + .16, z3 - .1)):
            bo = [(rb - (rb - ra) * math.sin(math.pi / 2 * i / n), zb - (zb - za) * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
            for s in (-1, 1):
                for (xa, ya), (xb, yb) in zip(bo, bo[1:]):
                    f = [P(u + s * ra, za, v - .04), P(u + s * xa, ya, v - .04), P(u + s * xb, yb, v - .04)]
                    r = [P(u + s * ra, za, -d + .1), P(u + s * xa, ya, -d + .1), P(u + s * xb, yb, -d + .1)]
                    o = [P(u + s * xa, ya, v - .04), P(u + s * xa, ya, -d + .1), P(u + s * xb, yb, -d + .1), P(u + s * xb, yb, v - .04)]
                    B.q(f if s > 0 else f[::-1], 'stein')
                    B.q(r[::-1] if s > 0 else r, 'stein')
                    B.q(o if s > 0 else o[::-1], 'stein')
                if st == 0 and zier:                              # Schneckenrolle und Kegel
                    x, y, _ = P(u + s * (rb - .35), 0, -.2)
                    B.N.dreh([(.24, za), (.30, za + .2), (.16, za + .35), (.22, za + .55), (0, za + 1.7)], 'stein', n=4, mitte=(x, y), zu=False)
        if st == 0:
            if zier:
                x, y, _ = P(u, 0, -.15)
                B.N.dreh([(.2, zg + hg - .1), (.26, zg + hg + .2), (0, zg + hg + 1.5)], 'stein', n=4, mitte=(x, y), zu=False)
            for x in ((-w * .235, w * .235) if w > 7.5 else (0.,)):
                paar(B, lambda a, c, e: P(a, c, e + v), u + x, z + .85, h[0] * .62, b1 or 1.3)
            for x in (-r2 * .46, r2 * .46):
                B.fenster(lambda a, c, e: P(a, c, e + v), u + x, z1 + .35, min(1.7, r2 * .85), h[1] * .80, 'bogen', flach=True)
            if r3 > .9:
                B.rundfenster(P, u, z2 + h[2] * .52, min(.62, r3 * .5), v + .05, n=8)
        for s in (-1, 1):                                         # Wangen bis ins Hauptdach
            f = [P(u + s * r1, z - .8, 0), P(u + s * r1, z - .8, v), P(u + s * r1, z1, v), P(u + s * r1, z1, t(z1))]
            B.q(f if s < 0 else f[::-1], mat)
    if st < 2:                                                    # Giebelwand hinter den Voluten
        B.q([P(u - r1, z1, -.31), P(u + r1, z1, -.31), P(u, zr, -.31)], mat)
    for s in (-1, 1):
        f = [P(u + s * r1, z1 + .05, -.3), P(u, zr, -.3), P(u, zr, t(zr) - .4), P(u + s * r1, z1 + .05, t(z1) - .4)]
        B.N.schraeg(f if s < 0 else f[::-1], 'ziegel')


def gaube(B, P, u, k, z=E, b=2.7, h=2.9):
    """Kleine Steingaube auf der Traufe mit gekuppeltem Fenster und Dreiecksgiebel"""
    if B.st == 2:
        return
    v, zo, g = -.25, z + h, 1.25
    t = lambda y: -(y - z) / k - .3
    f = [P(u - b / 2, z, v), P(u + b / 2, z, v), P(u + b / 2, zo, v), P(u, zo + g, v), P(u - b / 2, zo, v)]
    B.q(f, 'stein')
    for s in (-1, 1):
        w = [P(u + s * b / 2, z, -.3), P(u + s * b / 2, z, v), P(u + s * b / 2, zo, v), P(u + s * b / 2, zo, t(zo))]
        B.q(w if s < 0 else w[::-1], 'stein')
        w = [P(u + s * (b / 2 + .2), zo - .08, v + .15), P(u, zo + g + .16, v + .15), P(u, zo + g + .16, t(zo + g)), P(u + s * (b / 2 + .2), zo - .08, t(zo))]
        B.q(w if s < 0 else w[::-1], 'stein')
    if B.st == 0:
        for s in (-1, 1):
            B.rechteck(P, u + s * .62, z + .7, 1.15, 1.95, v + .05)
        klotz(B, P, u - b / 2 - .15, u + b / 2 + .15, zo - .12, zo + .1, v, v + .22, 'stein', 'h')


def fluegel(B, a, b, t, first=F, z=E, walm=(0., 0.), innen=None, ov=.42, mat='ziegel', stirn='putz'):
    """Flügel mit Satteldach: a, b Traufe außen (Außenseite rechts), t Tiefe; walm: Einzug des Firsts an den Enden. Liefert (P, Steigung)"""
    l = math.dist(a, b)
    d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
    p = lambda s, q, h: (a[0] + d[0] * s - d[1] * q, a[1] + d[1] * s + d[0] * q, h)
    S, m = B.N.schraeg, t / 2
    S([p(0, -ov, z), p(l, -ov, z), p(l - walm[1], m, first), p(walm[0], m, first)], mat)
    S([p(l, t + ov, z), p(0, t + ov, z), p(walm[0], m, first), p(l - walm[1], m, first)], mat)
    for s, w, r in ((0, walm[0], 1), (l, l - walm[1], -1)):
        f = [p(s, t + ov, z), p(s, -ov, z), p(w, m, first)][::r]
        S(f, mat) if abs(w - s) > .1 else B.q(f, stirn)
    if innen:
        B.N.wand(p(l, t, 0)[:2], p(0, t, 0)[:2], 0., z, innen)
    if B.st == 0:
        for i in range(max(1, int(l / 14))):                      # Schornsteine am First
            s = walm[0] + (l - walm[0] - walm[1]) * (i + .5) / max(1, int(l / 14))
            q0, q1 = p(s - .8, m - .5, 0), p(s + .8, m + .5, 0)
            B.N.quader(min(q0[0], q1[0]), min(q0[1], q1[1]), first - 1.2, max(q0[0], q1[0]), max(q0[1], q1[1]), first + 1.5, 'stein', ohne='u')
    return B.lage(a, b), (first - z) / (m + ov)


# ---------- Hausmannsturm ----------
HT = (-43.9, -.8)
HAUBE = [(60.1, 13.9), (60.5, 13.3), (61.3, 12.85), (62.6, 12.6), (64., 12.1), (65.4, 11.1), (66.7, 9.6), (67.7, 7.9), (68.3, 6.7)]
KRONE = [(75.9, 7.1), (76.3, 5.7), (77., 4.5), (77.9, 3.4), (78.7, 2.9)]
KNAUF = [(78.7, 2.9), (79.3, 4.), (80.1, 4.75), (80.9, 4.85), (81.6, 4.3), (82.2, 3.1), (82.7, 2.1)]
NADEL = [(82.7, 2.1), (83.3, 1.45), (84.4, 1.1), (90., .68), (97.1, .22)]


def acht(B, prof, mat, c=HT, k=8):
    """Achtseitige Haut aus (Höhe, Schlüsselweite)"""
    B.haut([achteck(c, w, z) for z, w in prof], mat, k)


def bogenwand(B, a, b, z0, z1, w, zs, d, mat):
    """Wandstück mit offenem Rundbogen, von beiden Seiten sichtbar: w halbe Breite, zs Kämpfer, d Dicke"""
    P, l = B.lage(a, b), math.dist(a, b)
    m, n = l / 2, 3 if B.st == 0 else 2
    bo = [(m - w * math.cos(math.pi * i / (2 * n)), zs + w * math.sin(math.pi * i / (2 * n))) for i in range(2 * n + 1)]
    e = d * math.tan(math.pi / 8)
    for v, x0, x1, r in ((0., 0., l, 1), (-d, e, l - e, -1)):
        for f in ([(x0, z0), (m - w, z0), (m - w, zs), (x0, zs)], [(m + w, z0), (x1, z0), (x1, zs), (m + w, zs)], [(x0, zs)] + bo[:n + 1] + [(m, z1), (x0, z1)], [(x1, zs), (x1, z1), (m, z1)] + bo[n:]):
            B.q([P(x, z, v) for x, z in f][::r], mat)
    um = [(m - w, z0)] + bo + [(m + w, z0)]
    for (xa, ya), (xb, yb) in zip(um, um[1:]):
        B.q([P(xb, yb, 0.), P(xa, ya, 0.), P(xa, ya, -d), P(xb, yb, -d)], mat)
    return P, m


def hausmannsturm(B):
    st, N, c = B.st, B.N, HT
    ring = lambda sw: achteck(c, sw)
    seiten = lambda sw: list(zip(ring(sw), ring(sw)[1:] + ring(sw)[:1]))
    diag = lambda a, b: abs(abs(a[0] + b[0] - 2 * c[0]) - abs(a[1] + b[1] - 2 * c[1])) < 1.
    if st == 2:
        acht(B, [(14., 12.7), (47.6, 12.7), (49.4, 14.6), (50.4, 14.6)], 'quader', k=9)
        acht(B, [(50.4, 11.7), (58.6, 11.7), (60.1, 13.9)], 'altstein', k=8)
        N.flaeche(achteck(c, 14.6, 50.4), 'gold')
        acht(B, [HAUBE[0], HAUBE[3], HAUBE[6], HAUBE[8]], 'haube')
        acht(B, [(68.3, 6.2), (75.2, 5.7), (75.9, 7.1), (77., 4.5), (78.7, 2.9), (80.5, 4.85), (82.7, 2.1), (84.4, 1.1)], 'haube', k=6)
        N.dreh([(.6, 84.4), (.12, 97.1)], 'haube', n=4, mitte=c, zu=False)
        N.dreh([(.12, 97.), (.5, 97.6), (.12, 98.2), (0, 100.3)], 'gold', n=4, mitte=c, zu=False)
        return
    # Schaft
    for a, b in seiten(12.7):
        P, l = B.lage(a, b), math.dist(a, b)
        N.wand(a, b, 12., 47.4, 'quader', plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
        for u0, u1 in ((0, .5), (l - .5, l)):                      # dunkle Eckquader
            klotz(B, P, u0, u1, 19., 47.2, 0, .07, 'altstein', 'hou' + ('s' if st else ''))
        if diag(a, b):                                            # Uhr: rotes Zifferblatt mit blauer Mitte und Goldrand
            m = l / 2
            k = [(math.cos(2 * math.pi * i / 20), math.sin(2 * math.pi * i / 20)) for i in range(20)] if st == 0 else [(math.cos(2 * math.pi * i / 8), math.sin(2 * math.pi * i / 8)) for i in range(8)]
            for r, v, mat in ((1.72, .16, 'gold'), (1.60, .18, 'uhrrot'), (.92, .20, 'gold'), (.84, .22, 'uhrblau')) if st == 0 else ((1.72, .1, 'uhrrot'), (.88, .14, 'uhrblau')):
                B.q([P(m + x * r, 45. + y * r, v) for x, y in k], mat)
            if st == 0:
                for (x, y), (x1, y1) in zip(k, k[1:] + k[:1]):
                    B.q([P(m + x * 1.72, 45. + y * 1.72, 0), P(m + x1 * 1.72, 45. + y1 * 1.72, 0), P(m + x1 * 1.72, 45. + y1 * 1.72, .16), P(m + x * 1.72, 45. + y * 1.72, .16)], 'gold')
                for i in range(12):                                # Ziffern als goldene Striche
                    g = math.pi / 6 * i
                    s, o = math.sin(g), math.cos(g)
                    B.q([P(m + s * r + o * q, 45. + o * r - s * q, .21) for r, q in ((1.02, .07), (1.02, -.07), (1.50, -.10), (1.50, .10))][::-1], 'gold')
                for g, lz, bz in ((math.radians(140), .85, .09), (math.radians(35), 1.35, .06)):
                    s, o = math.sin(g), math.cos(g)
                    B.q([P(m + s * r + o * q, 45. + o * r - s * q, .27) for r, q in ((-.25, bz), (-.25, -bz), (lz, -.02), (lz, .02))][::-1], 'gold')
        elif st == 0:
            B.fenster(P, l / 2, 38.6, 1.9, 3.3, 'bogen', flach=True)
        if st == 0:
            if diag(a, b):
                B.rechteck(P, l / 2, 34.6, 1.2, 2., .06)
            B.fenster(P, l / 2, 29., 2., 3., 'giebel', flach=True)
            for i in range(5):                                    # Kragsteine unter dem Umgang
                x = (i + .5) * l / 5
                klotz(B, P, x - .27, x + .27, 47.3, 48.3, 0, .42, 'altstein', 'ho')
                klotz(B, P, x - .27, x + .27, 48.2, 49.1, 0, .82, 'altstein', 'ho')
    B.profil(ring(12.7), [(0, 47.), (.16, 47.15), (.16, 47.5), (.08, 47.6), (.08, 49.), (.95, 49.1), (1.02, 49.4), (1.02, 49.6), (0, 49.62)] if st == 0 else [(0, 47.), (.95, 49.1), (1., 49.6), (0, 49.62)], 'altstein')
    # Umgang mit vergoldetem Gitter
    for a, b in seiten(14.5):
        P, l = B.lage(a, b), math.dist(a, b)
        B.q([P(0, 49.62, 0), P(l, 49.62, 0), P(l, 50.62, 0), P(0, 50.62, 0)], 'goldgitter', [(0, 0), (6, 0), (6, 1), (0, 1)])
        if st == 0:
            klotz(B, P, 0, l, 50.58, 50.70, -.06, .06, 'gold', 's')
            klotz(B, P, 0, l, 49.60, 49.70, -.06, .06, 'gold', 'su')
        N.dreh([(.40, 49.6), (.40, 50.75), (.48, 50.85), (.0, 51.25)] if st == 0 else [(.4, 49.6), (0, 51.2)], 'altstein', n=6 if st == 0 else 4, mitte=a, zu=False)
    # Oberes Geschoss: gequaderte Ecken, Blendbogen, Rechteckfenster, darüber Ochsenauge in weißem Rahmen
    for a, b in seiten(11.7):
        P, l = B.lage(a, b), math.dist(a, b)
        N.wand(a, b, 49.5, 58.8, 'altstein', plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
        if st == 0:
            m, w, zs = l / 2, 1.35, 55.6
            for u0, u1 in ((0, .72), (l - .72, l)):
                for i in range(7):                                # Bossenquader
                    klotz(B, P, u0, u1, 50. + i * 1.2, 51. + i * 1.2, 0, .20, 'altstein', 'h')
            bo = [(m - w * math.cos(math.pi * i / 8), zs + w * math.sin(math.pi * i / 8)) for i in range(9)]
            um, ao = [(m - w, 50.)] + bo + [(m + w, 50.)], [(m - w - .34, 50.)] + [(m - (w + .34) * math.cos(math.pi * i / 8), zs + (w + .34) * math.sin(math.pi * i / 8)) for i in range(9)] + [(m + w + .34, 50.)]
            for (p, q), (r, s) in zip(zip(um, um[1:]), zip(ao, ao[1:])):
                B.q([P(*r, .20), P(*p, .20), P(*q, .20), P(*s, .20)], 'altstein')
                B.q([P(*p, .20), P(*p, 0), P(*q, 0), P(*q, .20)], 'altstein')
                B.q([P(*s, .20), P(*s, 0), P(*r, 0), P(*r, .20)], 'altstein')
            klotz(B, P, m - .85, m + .85, 51., 53.7, 0, .10, 'hell', 'hu')
            B.rechteck(P, m, 51.15, 1.35, 2.4, .13)
            B.rundfenster(P, m, 55.35, 1.12, .16, .16, n=12)
            klotz(B, P, m - .32, m + .32, 56.85, 57.9, 0, .55, 'altstein', 'h')
        else:
            B.rundfenster(P, l / 2, 55.35, 1.12, .08, n=6)
    N.flaeche(achteck(c, 14.5, 49.63), 'altstein')
    B.profil(ring(11.7), [(0, 58.3), (.22, 58.5), (.22, 58.9), (.5, 59.1), (.5, 59.3), (1.0, 59.75), (1.1, 60.), (1.1, 60.12), (0, 60.14)] if st == 0 else [(0, 58.4), (1.1, 59.8), (1.1, 60.1), (0, 60.14)], 'altstein')
    # Welsche Haube mit acht hellen Ochsenaugen
    acht(B, HAUBE if st == 0 else HAUBE[::2], 'haube')
    for a, b in seiten(12.9) if st < 2 else ():
        P, l = B.lage(a, b), math.dist(a, b)
        n = 12 if st == 0 else 6
        k = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        for (x, y), (x1, y1) in zip(k, k[1:] + k[:1]):
            m, zz = l / 2, 63.
            B.q([P(m + x * 1.12, zz + y * 1.12, -1.3), P(m + x1 * 1.12, zz + y1 * 1.12, -1.3), P(m + x1 * 1.12, zz + y1 * 1.12, .12), P(m + x * 1.12, zz + y * 1.12, .12)], 'hell')
            if st == 0:
                B.q([P(m + x * 1.12, zz + y * 1.12, .12), P(m + x1 * 1.12, zz + y1 * 1.12, .12), P(m + x1 * .66, zz + y1 * .66, -.05), P(m + x * .66, zz + y * .66, -.05)], 'hell')
        B.q([P(l / 2 + x * (.66 if st == 0 else 1.12), 63. + y * (.66 if st == 0 else 1.12), -.05 if st == 0 else .12) for x, y in k], 'dunkel' if st == 0 else 'hell')
    # Laterne: acht offene Bögen, vergoldete Brüstungen und Kugeln
    acht(B, [(68.2, 6.7), (68.7, 6.6), (69.5, 5.8), (70.1, 5.8), (70.2, 6.1), (70.4, 6.1), (70.42, 5.8)] if st == 0 else [(68.2, 6.7), (69.5, 5.8), (70.4, 5.8)], 'haube', k=6)
    N.flaeche(achteck(c, 5.8, 70.42), 'haube')
    for a, b in seiten(5.7):
        P, m = bogenwand(B, a, b, 70.42, 74.3, .62, 73., .34, 'haube')
        B.q([P(m - .62, 70.5, -.1), P(m + .62, 70.5, -.1), P(m + .62, 71.35, -.1), P(m - .62, 71.35, -.1)], 'goldgitter', [(0, 0), (1.5, 0), (1.5, 1), (0, 1)])
        if st == 0:
            klotz(B, P, m - .16, m + .16, 73.6, 74.1, 0, .12, 'haube', 'h')
    for a, b in seiten(5.95):
        N.dreh([(0, 74.35), (.30, 74.45), (.40, 74.75), (.30, 75.05), (0, 75.15)] if st == 0 else [(0, 74.35), (.38, 74.75), (0, 75.15)], 'gold', n=8 if st == 0 else 4, mitte=a, zu=False)
        if st == 0:
            P, l = B.lage(a, b), math.dist(a, b)
            klotz(B, P, -.17, .17, 70.45, 74.3, -.35, .10, 'haube', 'hou')
    N.flaeche(achteck(c, 5.7, 74.3)[::-1], 'haube')
    acht(B, [(74.3, 5.2), (75.1, 5.3)], 'haube', k=5)
    B.profil(ring(5.3), [(0, 75.), (.55, 75.15), (.75, 75.5), (.9, 75.7), (.9, 75.92), (0, 75.95)] if st == 0 else [(0, 75.), (.9, 75.7), (.9, 75.95)], 'haube')
    acht(B, KRONE if st == 0 else KRONE[::2], 'haube', k=6)
    acht(B, KNAUF if st == 0 else KNAUF[::2], 'haube', k=4)
    for a, b in seiten(4.86) if st == 0 else ():                  # ovale Durchbrüche im Knauf
        P, l = B.lage(a, b), math.dist(a, b)
        k = [(math.cos(2 * math.pi * i / 10), math.sin(2 * math.pi * i / 10)) for i in range(10)]
        B.q([P(l / 2 + x * .42, 80.55 + y * .72, .06) for x, y in k], 'dunkel')
        for (x, y), (x1, y1) in zip(k, k[1:] + k[:1]):
            B.q([P(l / 2 + x * .70, 80.55 + y * 1.02, -.02), P(l / 2 + x1 * .70, 80.55 + y1 * 1.02, -.02), P(l / 2 + x1 * .42, 80.55 + y1 * .72, .18), P(l / 2 + x * .42, 80.55 + y * .72, .18)], 'haube')
            B.q([P(l / 2 + x1 * .42, 80.55 + y1 * .72, .06), P(l / 2 + x * .42, 80.55 + y * .72, .06), P(l / 2 + x * .42, 80.55 + y * .72, .18), P(l / 2 + x1 * .42, 80.55 + y1 * .72, .18)], 'haube')
    acht(B, NADEL if st == 0 else NADEL[::2], 'haube', k=2)
    # Kugel und Wetterfahne
    N.dreh([(.10, 97.), (.42, 97.25), (.56, 97.6), (.42, 97.95), (.10, 98.2), (.09, 98.6), (.26, 98.9), (.16, 99.4), (.05, 99.7), (0, 100.9)] if st == 0 else [(.12, 97.), (.5, 97.6), (.12, 98.2), (0, 100.7)], 'gold', n=10 if st == 0 else 5, mitte=c, zu=False)
    if st == 0:
        for r in (1, -1):
            N.flaeche([(c[0] + .02 * r, c[1] + y, z) for y, z in ((.1, 98.95), (1.5, 98.85), (1.35, 99.1), (1.6, 99.35), (.1, 99.35))][::r], 'gold')
            N.flaeche([(c[0] + .02 * r, c[1] + y, z) for y, z in ((-1.3, 99.12), (-.1, 99.08), (-.1, 99.2), (-1.3, 99.16))][::r], 'gold')


def turmfuss(B):
    """Fuß des Hausmannsturms in der Nordfront: glatte Quaderwand, oben mit Schneckenvoluten an den Schaft gezogen"""
    x, y0, y1, st = -51.75, -9.2, 7.6, B.st
    P, l = B.lage((x, y1), (x, y0)), y1 - y0
    if st == 2:
        B.q([P(0, TIEF, 0), P(l, TIEF, 0), P(l, 19.5, 0), P(l - 3.2, 24.6, 0), (P(3.2, 24.6, 0)), P(0, 19.5, 0)], 'quader')
        return
    n = 5 if st == 0 else 2
    bo = [(3.4 * math.sin(math.pi / 2 * i / n), 24.6 - 5.4 * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    pl = B.M.plan((-1., 0., 0.))
    B.N.wand((x, y1), (x, y0), TIEF, 19.2, 'quader', plan=pl)
    B.q([P(3.4, 19.2, 0), P(l - 3.4, 19.2, 0), P(l - 3.4, 24.6, 0), P(3.4, 24.6, 0)], 'quader', plan=pl)
    for s in (0, 1):
        q = lambda u, z, v: P(l - u if s else u, z, v)
        for (ua, za), (ub, zb) in zip(bo, bo[1:]):
            f = [q(ua, za, 0), q(3.4, 19.2, 0), q(ub, zb, 0)]
            o = [q(ua, za, .16), q(ub, zb, .16), q(ub, zb, -5.), q(ua, za, -5.)]
            r = [q(ua, za, .16), q(ua, za - .45, .16), q(ub, zb - .45, .16), q(ub, zb, .16)]
            for w, m in ((f, 'quader'), (o, 'dach'), (r, 'stein')):
                B.q(w[::-1] if s else w, m)
        e = [q(0, TIEF, 0), q(0, 19.2, 0), q(0, 19.2, -5.), q(0, TIEF, -5.)]
        B.q(e[::-1] if s else e, 'quader')
    B.q([P(3.4, 24.6, 0), P(l - 3.4, 24.6, 0), P(l - 3.4, 24.9, -2.), P(3.4, 24.9, -2.)], 'dach')
    if st == 0:
        m = l / 2
        B.fenster(P, m, 13.2, 2.4, 4.4, 'bogen', flach=True)
        B.fenster(P, m, 19.6, 2.6, 3.6, 'giebel', flach=True)
        for z in (5.3, 17.):
            klotz(B, P, 0, l, z - .3, z + .15, 0, .24, 'stein', 'h')
        # Grünes Tor: Portal mit gekuppelten Säulen und Altan
        B.bogenloch(P, m, 0, 1.55, 3.3)
        for s in (-1, 1):
            for u in (2.3, 3.4):
                x_, y_, _ = P(m + s * u, 0, .75)
                B.saeule(x_, y_, .9, 5.1, .34)
                B.sockel_(x_, y_, -.3, .9, .95)
        klotz(B, P, m - 4.1, m + 4.1, 5.1, 6.1, 0, 1.25, 'altstein', 'h')
        klotz(B, P, m - 3.9, m + 3.9, 6.1, 7.2, .85, 1.1, 'altstein', 'u')


# ---------- Ecktürme und Treppentürme ----------
def welsch(B, c, r, z, n, spitze=39.4):
    """Haube, offene Laterne, kleine Kupferhaube, Spitze"""
    st, N, k = B.st, B.N, (spitze - z) / 13.4
    if st == 2:
        N.dreh([(r * 1.08, z), (r * .95, z + 1.8 * k), (r * .4, z + 5.1 * k)], 'haube', n=n, mitte=c, zu=False)
        N.dreh([(r * .33, z + 5. * k), (r * .3, z + 8. * k), (.1, z + 9.6 * k), (0, spitze)], 'kupfer', n=4, mitte=c, zu=False)
        return
    N.dreh([(r * 1.10, z), (r * 1.0, z + .55 * k), (r * .99, z + 1.6 * k), (r * .84, z + 3.3 * k), (r * .56, z + 4.6 * k), (r * .42, z + 5.1 * k)] if st == 0 else [(r * 1.1, z), (r * .98, z + 1.5 * k), (r * .7, z + 4. * k), (r * .42, z + 5.1 * k)], 'haube', n=n, mitte=c, zu=False)
    m = 8 if st == 0 else 5
    N.dreh([(r * .42, z + 5.1 * k), (r * .42, z + 5.4 * k), (r * .30, z + 5.5 * k), (r * .30, z + 7.5 * k), (r * .43, z + 7.7 * k), (r * .43, z + 7.9 * k)] + ([(r * .34, z + 8.3 * k), (r * .30, z + 8.8 * k), (r * .12, z + 9.4 * k), (.09, z + 9.9 * k)] if st == 0 else [(r * .3, z + 8.8 * k), (.1, z + 9.8 * k)]), 'kupfer', n=m, mitte=c, zu=False)
    if st == 0:
        for i in range(m):
            g = 2 * math.pi * (i + .5) / m
            q, s = r * .30 * math.cos(math.pi / m) + .03, r * .30 * math.sin(math.pi / m) * .62
            f = lambda t, h: (c[0] + q * math.cos(g) - t * math.sin(g), c[1] + q * math.sin(g) + t * math.cos(g), z + h * k)
            N.flaeche([f(-s, 5.6), f(s, 5.6), f(s, 7.), f(s * .6, 7.3), f(-s * .6, 7.3), f(-s, 7.)], 'dunkel')
    N.dreh([(.09, z + 9.8 * k), (.26, z + 10.2 * k), (.07, z + 10.6 * k), (0, spitze)], 'gold', n=6 if st == 0 else 4, mitte=c, zu=False)


def eckturm(B, c, eckig):
    """Eckturm: unten Quadrat oder Rund bis zur Traufe, Altan mit Balustrade, darüber die Rundbogenstube und die Haube"""
    st, N = B.st, B.N
    n = (8 if st < 2 else 4) if eckig else (16, 10, 6)[st]
    pol = lambda r, m=n: [(c[0] + r * (1.2 if m == 4 else 1.) * math.cos(2 * math.pi * (i + .5) / m), c[1] + r * (1.2 if m == 4 else 1.) * math.sin(2 * math.pi * (i + .5) / m)) for i in range(m)]
    unten = [(c[0] + x * 3.55, c[1] + y * 3.55) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] if eckig else pol(5.25 if st == 2 else 4.75)
    for a, b in zip(unten, unten[1:] + unten[:1]):
        P, l = B.lage(a, b), math.dist(a, b)
        N.wand(a, b, TIEF, 17.6, 'quader', plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
        if st == 0:
            for z, h in ((6.9, 3.5), (12.1, 3.4)):
                if eckig:
                    paar(B, P, l / 2, z, h)
                else:
                    B.rechteck(P, l / 2, z, 1.5, h, .05)
            B.rechteck(P, l / 2, 1.9, 1.2, 1.9, .05)
    if st < 2:
        for z, v in ((5.3, .2), (11.4, .16), (17.2, .5)):
            B.profil(unten, [(0, z - .35), (v, z), (v, z + .3), (0, z + .34)], 'stein')
        B.balustrade(unten if not eckig else [(c[0] + (x - c[0]) * 1.06, c[1] + (y - c[1]) * 1.06) for x, y in unten], 17.5, 1.1, zu=True)
    N.flaeche([(*p, 17.55) for p in unten], 'stein')
    r = 3.35 if eckig else 3.75
    oben = pol(r)
    for i, (a, b) in enumerate(zip(oben, oben[1:] + oben[:1])):
        P, l = B.lage(a, b), math.dist(a, b)
        N.wand(a, b, 17.5, 26.1, 'quader', plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
        if st == 0 and (eckig or i % 2 == 0):
            B.fenster(P, l / 2, 19.2, min(2.1, l * .98), 4.9, 'bogen', flach=True)
        if st == 0 and eckig:
            B.pilaster(B.lage(a, b), .0, 18.2, 25., .55, .14)
    B.profil(oben, [(0, 25.2), (.16, 25.4), (.45, 25.95), (.45, 26.2), (0, 26.24)] if st < 2 else [(0, 25.6), (.45, 26.2)], 'stein')
    welsch(B, c, r * (C8 if eckig else 1.) + .1, 26.2, 6 if st == 2 else 8 if eckig else n)


def treppenturm(B, c):
    """Wendelstein in der Hofecke: heller Schaft, dunkle Haube"""
    N, st = B.N, B.st
    if st == 2:
        N.dreh([(3.3, 19.), (3.3, 23.5), (.4, 27.4), (0, 31.5)], 'haube', n=5, mitte=c, zu=False)
        return
    N.dreh([(3.4, 0.), (3.4, 23.3), (3.8, 23.6), (3.8, 23.9)], 'putzw', n=12 if st == 0 else 8, mitte=c, zu=False)
    N.dreh([(3.8, 23.9), (3.3, 24.8), (2.4, 26.4), (1., 27.4), (.8, 28.3), (1., 28.6), (.12, 29.6), (0, 32.)] if st == 0 else [(3.8, 23.9), (2.4, 26.4), (.7, 27.8), (0, 32.)], 'haube', n=12 if st == 0 else 8, mitte=c, zu=False)


# ---------- Georgenbau ----------
F1, F2, S1, R1 = (-71., 56.2), (-65.1, 78.8), (-54., 52.3), (-47.6, 74.6)
AN = [(-46.4, 86.4), (-55.2, 90.6), (-60.3, 80.4), (-47.6, 74.6)]


def tuermchen(B, c, z0, z1):
    """Runder Eckerker auf Kragkegel mit Kupferhaube"""
    N, st, r = B.N, B.st, 1.75
    n = 12 if st == 0 else 6
    N.dreh([(.3, z0 - 2.8), (1.1, z0 - 2.2), (1.75, z0 - .7), (1.9, z0)] if st == 0 else [(.3, z0 - 2.6), (1.9, z0)], 'stein', n=n, mitte=c, zu=False)
    N.dreh([(r, z0), (r, z1)], 'quader', n=n, mitte=c, zu=False)
    if st == 0:
        for z in (z0 + .1, z0 + 5.6, z0 + 7.3, z1 - 2.9, z1 - .3):
            N.dreh([(r, z - .2), (r + .22, z), (r + .22, z + .22), (r, z + .26)], 'stein', n=n, mitte=c, zu=False)
        for i in range(n):
            g0, g1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            a, b = [(c[0] + r * math.cos(g), c[1] + r * math.sin(g)) for g in (g0, g1)]
            P, l = B.lage(a, b), math.dist(a, b)
            if i % 2:
                for z in (z0 + 1., z0 + 8.2):
                    B.rechteck(P, l / 2, z, l * 1.05, 3.4, .05)
            else:
                B.rundfenster(P, l / 2, z1 - 1.5, .36, .05, n=8)
    N.dreh([(r + .3, z1), (r * .96, z1 + .4), (r * .88, z1 + 1.1), (r * .55, z1 + 1.9), (r * .3, z1 + 2.1)] if st == 0 else [(r + .3, z1), (r * .85, z1 + 1.2), (r * .3, z1 + 2.1)], 'kupfer', n=n, mitte=c, zu=False)
    N.dreh([(.5, z1 + 2.), (.5, z1 + 2.7), (.75, z1 + 2.9), (.25, z1 + 3.4), (.06, z1 + 4.2), (0, z1 + 5.6)] if st == 0 else [(.6, z1 + 2.), (.6, z1 + 2.8), (0, z1 + 5.5)], 'kupfer', n=8 if st == 0 else 4, mitte=c, zu=False)


def georgenbau(B, fig):
    st, N = B.st, B.N
    reihen = ((8.7, 3.6), (14.6, 3.5), (20.5, 3.2))
    P, l = B.lage(F2, F1), math.dist(F1, F2)
    m = l / 2
    fassade(B, F1, S1, (), reihen, GE, 5.6, 'quader', 8.2)
    fassade(B, S1, R1, (), (), GE, 6., 'quader', 8.2, False)
    fassade(B, AN[0], AN[1], (), reihen, GE, 5., 'quader', 8.2)
    fassade(B, AN[1], AN[2], (), reihen, GE, 5.4, 'quader', 8.2)
    fassade(B, AN[3], AN[0], (), (), GE, 6., 'quader', 8.2, False)
    fassade(B, F2, F1, (), (), GE, 6., 'quader', 7.6, False)
    fassade(B, R1, F2, (), (), GE, 6., 'quader', 8.2, False)
    if st < 2:
        # Erdgeschoss: großer Torbogen zur Schlossstraße, zwei Nebenbögen, Balkon
        B.bogenloch(P, m, -.3, 2.95, 2.5, rahmen=.55)
        for s in (-1, 1):
            B.bogenloch(P, m + s * 7.3, -.3, 1.4, 2.9, rahmen=.45)
        klotz(B, P, .6, l - .6, 6.5, 7.1, 0, 1.5, 'altstein', 'h')
        if st == 0:
            for a, b in ((.6, m - 4.3), (m - 4.3, m + 4.3), (m + 4.3, l - .6)):
                B.balustrade([P(a, 0, 1.35)[:2], P(b, 0, 1.35)[:2]], 7.1, 1.15, posten=[P(a, 0, 1.35)[:2]], pb=.55, mat='altstein')
            for i in range(9):
                u = 1.6 + (l - 3.2) * i / 8
                klotz(B, P, u - .2, u + .2, 5.7, 6.5, 0, .9, 'altstein', 'ho')
            for s in (-1, 1):                                    # Atlanten neben dem Bogen
                x, y, _ = P(m + s * 3.95, 0, .85)
                g = math.degrees(math.atan2(P(0, 0, 1)[0] - P(0, 0, 0)[0], -(P(0, 0, 1)[1] - P(0, 0, 0)[1])))
                B.sockel_(x, y, -.3, 1.5, 1.2)
                B.statue(x, y, 1.5, 4.3, g)
            for s in (-1, 1):
                for z, h in reihen:
                    paar(B, P, m + s * 6.6, z, h, 1.55)
            # Mittlerer Vorbau mit Säulen, zwei Geschosse und Blechhaube
            klotz(B, P, m - 4., m + 4., 7.1, 18.6, 0, .75, 'quader', 'hu')
            Q = lambda u, z, v: P(u, z, v + .75)
            for z in (8.7, 14.6):
                for u, b in ((-2.55, 1.45), (0, 2.1), (2.55, 1.45)):
                    B.rechteck(Q, m + u, z, b, 3.5, .05)
                klotz(B, P, m - 4.25, m + 4.25, z + 3.75, z + 4.3, 0, 1.3, 'altstein', 'h')
                for u in (-3.6, -1.42, 1.42, 3.6):
                    x, y, _ = Q(m + u, 0, .28)
                    B.saeule(x, y, z - .5, z + 3.75, .25, n=7)
            klotz(B, P, m - 2.1, m + 2.1, 18.6, 21.2, 0, .8, 'stein', 'hu')
            B.tafel(P, 'kartusche', m - 1.1, m + 1.1, 18.8, 21., .84)
            for s in (-1, 1):
                f = [P(m + s * 4.2, 18.9, 1.1), P(m + s * 2.1, 20.2, .5), P(m + s * 2.1, 20.2, 0), P(m + s * 4.2, 18.9, 0)]
                B.q(f if s < 0 else f[::-1], 'dach')
                f = [P(m + s * 2.1, 18.9, 1.1), P(m + s * 4.2, 18.9, 1.1), P(m + s * 2.1, 20.2, .5)]
                B.q(f if s > 0 else f[::-1], 'stein')
            h = [(21.2, 1.2, 2.5), (21.9, .7, 2.), (23., .3, 1.6)]
            for (za, va, ua), (zb, vb, ub) in zip(h, h[1:]):
                B.q([P(m - ua, za, va), P(m + ua, za, va), P(m + ub, zb, vb), P(m - ub, zb, vb)], 'dach')
                for s in (-1, 1):
                    f = [P(m + s * ua, za, va), P(m + s * ua, za, 0), P(m + s * ub, zb, 0), P(m + s * ub, zb, vb)]
                    B.q(f if s > 0 else f[::-1], 'dach')
        else:
            klotz(B, P, m - 4., m + 4., 7.1, 18.8, 0, .9, 'quader', 'hu')
            klotz(B, P, m - 2.2, m + 2.2, 18.8, 22.4, 0, .8, 'dach', 'hu')
    # Hauptdach: Walmdach, First quer zur Front, darauf die Kupferlaterne
    d = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    vo, hi = d(F1, F2, .5), d(S1, R1, .5)
    r1, r2, fh = d(vo, hi, .36), d(vo, hi, .74), 38.2
    ec = [F2, F1, S1, R1]
    aus = [(p[0] + (p[0] - (vo[0] + hi[0]) / 2) * .035, p[1] + (p[1] - (vo[1] + hi[1]) / 2) * .035, GE) for p in ec]
    N.schraeg([aus[0], aus[1], (*r1, fh)], 'ziegel')
    N.schraeg([aus[1], aus[2], (*r2, fh), (*r1, fh)], 'ziegel')
    N.schraeg([aus[2], aus[3], (*r2, fh)], 'ziegel')
    N.schraeg([aus[3], aus[0], (*r1, fh), (*r2, fh)], 'ziegel')
    zwerchhaus(B, P, m, 15., (fh - GE) / math.dist(vo, r1), GE, (4.9, 4., 2.4), fh, 'quader', b1=1.5)
    ag = [(p[0], p[1], GE) for p in AN]
    a1, a2 = d(AN[0], AN[1], .5), d(AN[3], AN[2], .5)
    N.schraeg([ag[0], ag[1], (*d(a1, a2, .4), 33.5)], 'ziegel')
    N.schraeg([ag[1], ag[2], (*a2, 33.5), (*d(a1, a2, .4), 33.5)], 'ziegel')
    N.schraeg([ag[3], ag[0], (*d(a1, a2, .4), 33.5), (*a2, 33.5)], 'ziegel')
    N.flaeche([ag[2], ag[3], (*a2, 33.5)], 'quader')
    N.wand(AN[2], (-60.95, 77.75), TIEF, GE, 'quader')
    zwerchhaus(B, B.lage(AN[1], AN[2]), math.dist(AN[1], AN[2]) * .52, 6.6, 1.7, GE, (3.7, 3., 1.6), 33.2, 'quader')
    if st < 2:
        q = lambda p, x: (p[0] - .966 * x, p[1] + .25 * x)
        tuermchen(B, q(F1, .1), 10.6, 24.8)
        tuermchen(B, q(F2, .1), 10.6, 24.8)
    c = d(r1, r2, .5)
    if st == 2:
        N.dreh([(2.6, 36.5), (2.3, 43.), (2.5, 44.6), (.9, 47.), (0, 53.)], 'kupfer', n=6, mitte=c, zu=False)
        return
    n = 8 if st == 0 else 6
    N.dreh([(3.1, 35.8), (2.7, 38.4), (3.1, 38.7), (3.1, 39.), (2.1, 39.1), (2.1, 42.9), (2.75, 43.3), (2.75, 43.6)] if st == 0 else [(3.1, 35.8), (3., 39.), (2.1, 39.1), (2.1, 42.9), (2.75, 43.5)], 'haube', n=n, mitte=c, zu=False)
    N.dreh([(2.75, 43.6), (2.3, 44.2), (2.5, 45.), (2.35, 45.8), (1.5, 46.9), (.95, 47.4), (.95, 48.9), (1.25, 49.1), (.95, 49.9), (.3, 50.6), (.08, 51.4)] if st == 0
           else [(2.75, 43.5), (2.5, 45.3), (.95, 47.4), (1.2, 49.1), (.1, 51.4)], 'kupfer', n=n, mitte=c, zu=False)
    N.dreh([(.08, 51.2), (.3, 51.6), (.08, 52.), (0, 54.)], 'gold', n=6 if st == 0 else 4, mitte=c, zu=False)
    if st == 0:
        ring = [(c[0] + 3. * math.cos(math.pi * i / 4), c[1] + 3. * math.sin(math.pi * i / 4)) for i in range(8)]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            Q, w = B.lage(a, b), math.dist(a, b)
            B.q([Q(0, 39., 0), Q(w, 39., 0), Q(w, 39.9, 0), Q(0, 39.9, 0)], 'baluster', [(0, 0), (5, 0), (5, 1), (0, 1)])
            i0 = lambda t: [(c[0] + (p[0] - c[0]) * t, c[1] + (p[1] - c[1]) * t) for p in (a, b)]
            Q = B.lage(*i0(.705))
            w = math.dist(*i0(.705))
            B.q([Q(w * .25, 39.6, .02), Q(w * .75, 39.6, .02), Q(w * .75, 41.7, .02), Q(w * .5, 42.4, .02), Q(w * .25, 41.7, .02)], 'dunkel')


def uebergang(B):
    """Kupferner Übergang zur Hofkirche über die Chiaverigasse"""
    a, b = (-51.6, 15.3), (-64.6, 8.4)
    P, l, st = B.lage(a, b), math.dist(a, b), B.st
    w = 1.9
    n = 6 if st == 0 else 2
    bo = [(l * i / n, 5.6 + 1.7 * math.sin(math.pi * i / n) ** .6 if 0 < i < n else 5.6) for i in range(n + 1)]
    for s in (1, -1):
        for (ua, za), (ub, zb) in zip(bo, bo[1:]):
            f = [P(ua, za, s * w), P(ub, zb, s * w), P(ub, 8.1, s * w), P(ua, 8.1, s * w)]
            B.q(f[::s], 'kupfer')
        f = [P(0, 8.1, s * w), P(l, 8.1, s * w), P(l, 11.9, s * w), P(0, 11.9, s * w)]
        B.q(f[::s], 'schwarz')
        if st == 0:
            Q = lambda u, z, v: P(l - u if s < 0 else u, z, s * (w + v))
            for i in range(5):
                B.fenster(Q, l * (i + .5) / 5, 8.3, 1.75, 3.1, 'bogen', flach=True, v=.04)
            klotz(B, Q, 0, l, 7.9, 8.15, 0, .2, 'schwarz', 'hs')
            klotz(B, Q, 0, l, 11.7, 12.05, 0, .28, 'schwarz', 'hs')
            B.balustrade([Q(0, 0, .05)[:2], Q(l, 0, .05)[:2]], 12.05, .9, mat='schwarz')
    for (ua, za), (ub, zb) in zip(bo, bo[1:]):
        B.q([P(ua, za, -w), P(ub, zb, -w), P(ub, zb, w), P(ua, za, w)], 'schwarz')
    B.q([P(l, 5.6, w), P(l, 5.6, -w), P(l, 11.95, -w), P(l, 11.95, w)], 'schwarz')
    B.q([P(0, 11.95, w), P(l, 11.95, w), P(l, 11.95, -w), P(0, 11.95, -w)], 'schwarz')


def schloss_bau(B):
    st = B.st
    # Nordflügel (Theaterplatz, Hofkirche), Hausmannsturm darin
    A, C, D = (-51.2, -53.5), (-51.4, 47.), (19.5, -56.3)
    P, k = fluegel(B, (-51.45, 52.2), A, 15.2, walm=(7.2, 0.), innen='putzw')
    P = B.lage(C, A)
    fassade(B, C, (C[0] + (A[0] - C[0]) * .392, 7.6), ((6.5, 12.),))
    fassade(B, (-51.3, -9.2), A)
    zwerchhaus(B, P, 47. - 25., 11.2, k)
    zwerchhaus(B, P, 47. + 27.5, 10.4, k)
    zwerchhaus(B, P, 47. + 46.4, 7.6, k)
    for y in (39., 13., -15., -35.5):
        gaube(B, P, 47. - y, k)
    # Westflügel (Sophienstraße) mit breitem Mittelgiebel
    P, k = fluegel(B, (-51., -57.2), D, 21.5, walm=(9., 9.), innen='putzw')
    fassade(B, (-44.8, -57.2), (16.4, -56.6))
    zwerchhaus(B, P, 51. - 40., 7.6, k)
    zwerchhaus(B, P, 51. - 13.3, 15.5, k, h=(4.6, 4., 2.6), first=F + .4)
    zwerchhaus(B, P, 51. + 10.6, 9., k)
    for x in (-33.2, -27.4, -1.6, 3.6):
        gaube(B, P, 51. + x, k)
    # Südwestliche Ecke mit dem Innenhof
    fassade(B, D, (19.3, -36.))
    fassade(B, (19.3, -36.), (30.6, -35.8), reihen=((6.9, 3.5),), z1=13.)
    fassade(B, (30.6, -35.8), (30.2, -14.2), reihen=((6.9, 3.5),), z1=13.)
    B.q([(4., -36., 13.), (30.6, -36., 13.), (30.3, -14.2, 13.), (4., -14.2, 13.)], 'folie')
    fluegel(B, (30.2, -14.2), (58., -14.6), 9., first=26.)
    fassade(B, (30.2, -14.2), (54., -14.6))
    # Südflügel (Taschenberg)
    P, k = fluegel(B, (64.2, -10.), (68.3, 37.), 16.)
    fassade(B, (64.2, -8.), (68.2, 35.4))
    zwerchhaus(B, P, 9.6, 8.8, k)
    zwerchhaus(B, P, 34.5, 10., k)
    for u in (18., 25.):
        gaube(B, P, u, k)
    # Ostflügel (Schlossstraße)
    a, b, c = (62., 43.2), (6.2, 44.2), (-39.3, 51.9)
    P, k = fluegel(B, a, b, 15.2, innen='putzw')
    fassade(B, (60.2, 43.2), b)
    for u, w in ((7.6, 9.), (35.6, 14.), (52., 7.)):
        zwerchhaus(B, P, u, w, k)
    for u in (16., 21.6, 26., 45.):
        gaube(B, P, u, k)
    P, k = fluegel(B, b, c, 15.2, innen='putzw')
    fassade(B, b, c)
    for u, w in ((9., 10.), (27., 10.)):
        zwerchhaus(B, P, u, w, k)
    for u in (1.5, 18., 36.):
        gaube(B, P, u, k)
    fassade(B, c, S1, (), ())
    B.N.wand(S1, (-51.4, 47.), TIEF, E, 'putz')
    B.N.flaeche([(-51.4, 47., E), (-49., 52.4, E), (-54., 52.4, E)], 'dach')
    # Querflügel zwischen den Höfen, Glasdach des kleinen Schlosshofs
    fluegel(B, (4.6, 34.), (4.6, -36.), 10., first=28., innen='putzw')
    B.N.wand((4.6, 34.), (4.6, -36.), 0., E, 'putzw')
    x0, x1, y0, y1 = 14.5, 41., -6.5, 30.5
    if st == 2:
        B.N.dreh([(1., 20.), (.85, 26.), (.4, 30.4), (0, 31.)], 'folie', n=8, mitte=(27.7, 12.), sx=15., sy=20., zu=False)
    else:
        n, m = (8, 10) if st == 0 else (4, 5)
        h = lambda i, j: 22.5 + 8.8 * (max(0., 1 - abs(2 * i / n - 1) ** 2.6) * max(0., 1 - abs(2 * j / m - 1) ** 2.6)) ** .55
        g = lambda i, j: (x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m, h(i, j))
        for i in range(n):
            for j in range(m):
                B.q([g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], 'folie', [(x / 6., y / 6.) for x, y in ((i * 3.3, j * 3.7), (i * 3.3 + 3.3, j * 3.7), (i * 3.3 + 3.3, j * 3.7 + 3.7), (i * 3.3, j * 3.7 + 3.7))])
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            B.N.wand(a, b, 15., 22.5, 'putzw')
    B.q([(41., -7., 19.), (53., -7., 19.), (55., 30., 19.), (41., 30., 19.)], 'dach')
    # Türme
    turmfuss(B)
    hausmannsturm(B)
    eckturm(B, (-48.2, -57.), True)
    eckturm(B, (19.8, -56.4), True)
    eckturm(B, (58.6, -11.5), False)
    eckturm(B, (64.2, 39.), False)
    for c in ((6., -32.7), (4.3, 26.9), (-34.7, 31.6), (-33., -32.)):
        treppenturm(B, c)


def schloss(lib, aus):
    lat, lon, nord = 51.052632, 13.736967, 98.
    M = Mal('dresden-castle', lib, aus, name='Residenzschloss Dresden', gross=2.4, atlas=(2048, 1024, 512))
    stein = dict(hell=.54, farbe=(1.15, 1., .80), schmutz=.36, var=.16, streifen=.36, patina=.16, kante=0, dreck=(.050, .043, .034))
    stoffe_barock(M, {**stein, 'mehr': elbsand(ab=.55, bis=.82, zu=.74, hoch=0.)}, quader=('eu_elbe', 4.8), dach=dict(hell=.09, farbe=(.97, 1., 1.02), schmutz=.3, var=.14, streifen=.3, patina=.10, kante=0), kupfer=(.21, .40, .32), figur=(.17, .15, .12))
    M.foto('altstein', 'eu_elbe', 4.8, einfarbig=True, **{**stein, 'hell': .36, 'mehr': elbsand(ab=.44, bis=.70, zu=.84, hoch=0.)})
    M.foto('hell', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .50, 'farbe': (1.08, 1., .87), 'schmutz': .25})
    M.foto('putz', 'Plaster001', 2.6, einfarbig=True, hell=.56, farbe=(1.20, 1., .72), schmutz=.30, var=.10, streifen=.26, patina=.05, kante=0, dreck=(.12, .10, .08), nk=.5)
    M.foto('putzw', 'Plaster001', 2.6, einfarbig=True, hell=.52, farbe=(1.04, 1., .92), schmutz=.3, var=.10, streifen=.25, patina=0, kante=0, nk=.5)
    M.foto('ziegel', 'clay_roof_tiles_03', 2.4, einfarbig=True, hell=.215, farbe=(1.90, .78, .48), schmutz=.30, var=.16, streifen=.20, patina=.05, kante=0, dreck=(.06, .04, .035))
    M.foto('haube', 'eu_schar', 2.6, einfarbig=True, hell=.27, farbe=(.96, 1.02, .98), schmutz=.30, var=.16, streifen=.36, patina=.12, kante=0, dreck=(.13, .15, .13))
    M.farbton('schwarz', (.030, .032, .034), rau=.6, schmutz=.4, var=.18, streifen=.3, kante=0, dichte=1.)
    M.farbton('dunkel', (.018, .018, .020), rau=.9, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.6)
    M.farbton('gold', (.76, .50, .11), rau=.32, schmutz=.15, var=.08, streifen=.05, kante=0, dichte=1.8)
    M.foto('goldgitter', 'eu_glatt', 4.8, einfarbig=True, hell=.42, farbe=(1.5, 1., .28), schmutz=.1, var=.05, streifen=0, patina=0, kante=0, gitter=(3, 1., .60, .15), dichte=.6)
    M.farbton('uhrrot', (.30, .030, .022), rau=.5, schmutz=.1, var=.05, streifen=0, kante=0, dichte=2.)
    M.farbton('uhrblau', (.20, .42, .66), rau=.4, schmutz=.1, var=.05, streifen=0, kante=0, dichte=2.)
    M.farbton('folie', (.62, .68, .74), rau=.35, schmutz=.2, var=.10, streifen=.1, kante=0, dichte=.6)
    fig = figurensatz(M, ('alter', 'prophet'), 360)
    for st in (0, 1, 2):
        B = Barock(M, 'schloss%d' % st, st, fig[st])
        B.sparsam = True
        schloss_bau(B)
        georgenbau(B, fig)
        uebergang(B)
        stufe(M, st, B.N, (.08, .4, 1.6))
    w = weltpunkt(lat, lon, nord)
    u = [(-52.5, -61.), (-44., -61.), (-44., -58.5), (16., -58.), (16.2, -60.5), (24., -60.3), (24., -36.8), (31.4, -36.6), (31., -15.5), (54., -16.2), (58.6, -16.8), (63.4, -12.), (65.4, 0.), (69.4, 36.5), (69., 41.), (64., 44.2), (35.5, 45.), (6.5, 45.5),
         (-37., 53.), (-24.6, 73.), (-46., 78.), (-45.4, 87.), (-55.4, 91.6), (-61., 81.5), (-66., 80.6), (-73.4, 55.6), (-55.4, 51.), (-52.6, 46.), (-52.6, 17.4), (-52.6, -5.)]
    M.fertig(lat, lon, nord, wikidata='Q167314', name_lokal='Residenzschloss', sicht=6000, **boden([w(*p) for p in u], 115.2), deckt=['georgentor', 'hausmannsturm'])


if __name__ == '__main__':
    a = argumente()
    schloss(a[0], a[1])
