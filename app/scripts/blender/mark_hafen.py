# Hamburg, Hafenkante: Museumsschiffe Rickmer Rickmers (Bark von 1896, grün) und Cap San Diego (Stückgutfrachter von 1962, weiß), beide an ihrem Liegeplatz.
# Maße der Rümpfe aus der Karte (79 und 159 m), Höhen aus Fotos ausgezählt (S/mark/europa/ref/landung). x zum Bug, y nach Backbord, z = 0 Wasserlinie. Keine Schriftzüge.
# Aufruf: blender -b --factory-startup -P mark_hafen.py -- <Texturensammlung> <Ausgabeordner> [rickmer | capsandiego]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Barock, weltpunkt  # noqa: E402
from mark_dresden import stufe  # noqa: E402


def stab(B, p, q, r0, r1, mat, n=4):
    """Rundholz oder Tau von p nach q mit den Halbmessern r0 und r1"""
    d = [b - a for a, b in zip(p, q)]
    l = math.sqrt(sum(x * x for x in d)) or 1.
    d = [x / l for x in d]
    h = (0., 0., 1.) if abs(d[2]) < .9 else (1., 0., 0.)
    u = [d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]]
    w = math.sqrt(sum(x * x for x in u))
    u = [x / w for x in u]
    v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
    ring = lambda c, r: [tuple(c[k] + r * (math.cos(math.tau * i / n) * u[k] + math.sin(math.tau * i / n) * v[k]) for k in range(3)) for i in range(n)]
    a, b = ring(p, r0), ring(q, r1)
    for i in range(n):
        j = (i + 1) % n
        B.q([a[i], a[j], b[j], b[i]], mat)
    if r1 > .06:
        B.q(b, mat)
    if r0 > .06:
        B.q(a[::-1], mat)


def kasten(B, x0, y0, z0, x1, y1, z1, mat, ohne='u', **kw):
    B.N.quader(x0, y0, z0, x1, y1, z1, mat, ohne=ohne, **kw)


def rumpf(B, sp, baender, zu=-1.6, deck='deck', schanz=1.05, innen='weiss'):
    """Schiffsrumpf aus Spanten sp = [(x an der Wasserlinie, x am Deck, halbe Breite Wasserlinie, halbe Breite Deck, Höhe Deck), ...] vom Heck zum Bug; baender = [(Oberkante z oder None = Deck, Farbe), ...]"""
    def punkt(s, z):
        xw, xd, bw, bd, h = s
        t = max(z, 0.) / h
        f = t ** .8
        return xw + (xd - xw) * t ** 1.25, (bw + (bd - bw) * f) * (1. if z >= 0 else 1 + z * .12)
    hoehen = []
    u = zu
    for o, mat in baender:
        hoehen.append((u, o, mat))
        u = o
    teile = (2 if B.st == 0 else 1)
    for a, b in zip(sp, sp[1:]):
        for z0, z1, mat in hoehen:
            f = lambda s, t: s[4] if t is None else min(t, s[4])
            k = teile if z1 is None else 1
            for i in range(k):
                q = lambda s, g: f(s, z0) + (f(s, z1) - f(s, z0)) * g / k
                ab, ae, bb, be = q(a, i), q(a, i + 1), q(b, i), q(b, i + 1)
                (xa, ya), (xc, yc), (xb, yb), (xd, yd) = punkt(a, ab), punkt(a, ae), punkt(b, bb), punkt(b, be)
                B.q([(xb, yb, bb), (xa, ya, ab), (xc, yc, ae), (xd, yd, be)], mat)
                B.q([(xa, -ya, ab), (xb, -yb, bb), (xd, -yd, be), (xc, -yc, ae)], mat)
        # Deck und Innenseite der Verschanzung
        (xc, yc), (xd, yd) = (a[1], a[3]), (b[1], b[3])
        za, zb = a[4] - schanz, b[4] - schanz
        ya, yb = max(yc - .12, .02), max(yd - .12, .02)
        (ua, va), (ub, vb) = punkt(a, za), punkt(b, zb)
        va, vb = max(va - .12, .02), max(vb - .12, .02)
        B.q([(ua, -va, za), (ub, -vb, zb), (ub, vb, zb), (ua, va, za)], deck)
        if B.st < 2:
            B.q([(ua, va, za), (ub, vb, zb), (xd, yb, b[4]), (xc, ya, a[4])], innen)
            B.q([(ub, -vb, zb), (ua, -va, za), (xc, -ya, a[4]), (xd, -yb, b[4])], innen)
            B.q([(xc, ya, a[4]), (xd, yb, b[4]), (xd, yd, b[4]), (xc, yc, a[4])], innen)
            B.q([(xd, -yb, b[4]), (xc, -ya, a[4]), (xc, -yc, a[4]), (xd, -yd, b[4])], innen)
    for s, bug_ in ((sp[0], False), (sp[-1], True)):               # Heckspiegel und Vorsteven
        for z0, z1, mat in hoehen:
            z1 = s[4] if z1 is None else z1
            for i in range(teile):
                u, o = z0 + (z1 - z0) * i / teile, z0 + (z1 - z0) * (i + 1) / teile
                (xa, ya), (xb, yb) = punkt(s, u), punkt(s, o)
                f = [(xa, ya, u), (xa, -ya, u), (xb, -yb, o), (xb, yb, o)]
                B.q(f[::-1] if bug_ else f, mat)
    return punkt


def linie(tab, x):
    """Zwischen Stützpunkten [(x, Wert...), ...] mitteln"""
    for a, b in zip(tab, tab[1:]):
        if a[0] <= x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            return [p + (q - p) * t for p, q in zip(a[1:], b[1:])]
    return list(tab[0][1:] if x < tab[0][0] else tab[-1][1:])


def reling(B, l, h=1., mat='weiss', abst=2.2):
    """Geländer aus Pfosten und zwei Zügen entlang l"""
    if B.st:
        return
    for p, q in zip(l, l[1:]):
        for z in (h * .55, h):
            stab(B, (p[0], p[1], p[2] + z), (q[0], q[1], q[2] + z), .03, .03, mat, 3)
        k = max(1, round(math.dist(p, q) / abst))
        for i in range(k):
            m = [a + (b - a) * i / k for a, b in zip(p, q)]
            stab(B, m, (m[0], m[1], m[2] + h), .03, .03, mat, 3)


# ---------- Rickmer Rickmers ----------
RR = [(-39.5, 0.), (39.5, 0.)]


def mast(B, x, h, zd, zm, rahen, kopf=True):
    """Stahlmast aus Untermast, Mars und Stenge; rahen = [(Höhe, halbe Länge), ...]"""
    st = B.st
    fall = .035                                                    # Fall nach achtern
    X = lambda z: x - (z - zd) * fall
    n = (8, 5, 3)[st]
    stab(B, (X(zd - .5), 0, zd - .5), (X(zm + 2.5), 0, zm + 2.5), .40, .33, 'mast', n)
    stab(B, (X(zm), 0, zm), (X(h), 0, h), .27, .09, 'mast', n)
    if st < 2:                                                     # Mars mit Rand
        B.N.dreh([(.35, zm - 1.), (1.25, zm), (1.25, zm + .12), (0, zm + .12)], 'mast', n=8 if st == 0 else 5, mitte=(X(zm), 0.), zu=False)
        z2 = zm + (h - zm) * .52
        for s in (-1, 1):
            stab(B, (X(z2), 0, z2), (X(z2), s * 1.1, z2 + .1), .06, .04, 'mast', 3)
    w = math.radians(24)                                           # Rahen leicht gebrasst
    for z, l in rahen:
        c, s = l * math.sin(w), l * math.cos(w)
        r = .24 if l > 9 else .17
        x0 = X(z) + .42
        if st < 2:
            stab(B, (x0, 0, z), (x0 + c, s, z), r, r * .5, 'mast', 5 if st == 0 else 3)
            stab(B, (x0, 0, z), (x0 - c, -s, z), r, r * .5, 'mast', 5 if st == 0 else 3)
        else:
            stab(B, (x0 - c, -s, z), (x0 + c, s, z), r, r, 'mast', 3)
    return X


def wanten(B, X, x, zd, zm, h, bd):
    """Wanten beiderseits mit Webeleinen, darüber Stengewanten und Pardunen"""
    st = B.st
    if st == 2:
        return
    for s in (-1, 1):
        fuss = [(x - .4 - i * 1.15, s * (bd - .1), zd) for i in range(5 if st == 0 else 2)]
        top = (X(zm) - .1, s * .45, zm - .3)
        for f in fuss:
            stab(B, f, top, .035, .03, 'tau', 3)
        if st == 0:
            for i in range(1, 13):                                 # Webeleinen
                t = i / 13.
                p, q = ([a + (b - a) * t for a, b in zip(f, top)] for f in (fuss[0], fuss[-1]))
                stab(B, p, q, .022, .022, 'tau', 3)
        z2 = zm + (h - zm) * .52
        for f, z in ((x - 6.2, h - 1.5), (x - 7.4, z2)):
            stab(B, (f, s * (bd - .2), zd), (X(z), 0, z), .03, .02, 'tau', 3)
        if st == 0:
            for d in (0., .9):
                stab(B, (X(zm) - d + .2, s * 1.2, zm), (X(z2), s * .1, z2), .025, .02, 'tau', 3)


def rickmer(lib, aus):
    lat, lon, nord = 53.544581, 9.972963, 204.1
    M = Mal('rickmer-rickmers', lib, aus, name='Rickmer Rickmers', gross=1.6, atlas=(2048, 1024, 512))
    glanz = dict(schmutz=.25, var=.10, streifen=.35, kante=0)
    M.farbton('gruen', (.018, .125, .050), rau=.45, dichte=.8, **glanz)
    M.farbton('rot', (.40, .022, .030), rau=.55, dichte=.8, **glanz)
    M.farbton('weiss', (.70, .70, .67), rau=.5, dichte=.8, **glanz)
    M.farbton('mast', (.66, .62, .52), rau=.5, schmutz=.3, var=.08, streifen=.3, kante=0, dichte=.8)
    M.farbton('tau', (.05, .045, .04), rau=.9, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.3)
    M.farbton('dunkel', (.02, .022, .024), rau=.4, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.5)
    M.farbton('leuchtrot', (.52, .03, .025), rau=.5, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.6)
    M.farbton('gold', (.62, .42, .12), rau=.4, schmutz=.2, var=.1, streifen=0, kante=0, dichte=1.)
    M.foto('deck', 'weathered_planks', 1.8, einfarbig=True, hell=.24, farbe=(1.2, 1., .74), schmutz=.3, var=.12, streifen=0, patina=0, kante=0, dichte=.5)
    # x Wasserlinie, x Deck, halbe Breite Wasserlinie, halbe Breite Deck, Deckshöhe über Wasser
    form = [(0., -36.6, -39.6, .5, 3.6, 7.9), (.03, -34.6, -37.4, 1.9, 4.7, 7.6), (.08, -31.2, -33.4, 3.7, 5.5, 7.2), (.16, -25.5, -26.8, 5.2, 5.95, 6.8), (.28, -16.5, -17.2, 5.95, 6.1, 6.5), (.42, -6., -6.2, 6.1, 6.1, 6.3),
            (.56, 5., 5., 6.1, 6.1, 6.4), (.68, 14., 14.2, 5.95, 6.05, 6.7), (.78, 21.8, 22.6, 5.2, 5.8, 7.1), (.86, 27.6, 29.4, 3.9, 5.2, 7.6), (.92, 31.6, 34.4, 2.5, 4.1, 8.1), (.965, 34.4, 38., 1.2, 2.5, 8.6), (1., 36.4, 41.4, .10, .25, 9.2)]
    n = (26, 13, 7)[2]
    for st in (0, 1, 2):
        B = Barock(M, 'rickmer%d' % st, st, [])
        N = B.N
        k = (28, 14, 7)[st]
        sp = [tuple(linie(form, i / k)) for i in range(k + 1)]
        p = rumpf(B, sp, [(1.9, 'rot'), (2.55, 'weiss'), (None, 'gruen')], schanz=1.0)
        d = lambda x: linie([(s[1], s[4] - 1.0, s[3]) for s in sp], x)
        # weißes Band unter der Reling, Bullaugen
        if st < 2:
            for a, b in zip(sp, sp[1:]):
                for s in (-1, 1):
                    f = [(a[1], s * (a[3] + .05), a[4] - .28), (b[1], s * (b[3] + .05), b[4] - .28), (b[1], s * (b[3] + .05), b[4] + .02), (a[1], s * (a[3] + .05), a[4] + .02)]
                    B.q(f if s < 0 else f[::-1], 'weiss')
        if st == 0:
            for i in range(16):
                x = -26. + i * 3.4
                z = 4.6
                s0 = linie([(s[0], *s) for s in sp], x)
                y = p(s0, z)[1] + .04
                for s in (-1, 1):
                    f = [(x + .19 * math.cos(math.tau * j / 7), s * y, z + .19 * math.sin(math.tau * j / 7)) for j in range(7)]
                    B.q(f if s < 0 else f[::-1], 'dunkel')
        # Back und Poop, Deckshäuser, Luken
        if st < 2:
            for x0, x1, dz in ((25.5, 38.5, .95), (-37.6, -21.5, .95)):
                r = [x0 + (x1 - x0) * i / 5 for i in range(6)]
                for a, b in zip(r, r[1:]):
                    (za, ya), (zb, yb) = d(a), d(b)
                    B.q([(a, -ya, za + dz), (b, -yb, zb + dz), (b, yb, zb + dz), (a, ya, za + dz)], 'deck')
                e = x0 if x0 > 0 else x1
                z, y = d(e)
                f = [(e, -y, z), (e, y, z), (e, y, z + dz), (e, -y, z + dz)]
                B.q(f if e < 0 else f[::-1], 'weiss')
                for s in (-1, 1):
                    reling(B, [(a, s * (d(a)[1] - .1), d(a)[0] + 1.0) for a in r], 1.0)
            for x0, x1, w, h, m in ((12.5, 19., 2.3, 2.3, 'weiss'), (-10.5, -3., 2.4, 2.3, 'weiss'), (4., 8.4, 1.9, 1.1, 'gruen'), (-17.5, -13.5, 1.9, 1.1, 'gruen'), (-32., -26., 1.9, 2.8, 'weiss')):
                z = d((x0 + x1) / 2)[0] - .05
                kasten(B, x0, -w, z, x1, w, z + h, m)
                if m == 'weiss' and st == 0:
                    kasten(B, x0 - .15, -w - .15, z + h, x1 + .15, w + .15, z + h + .10, 'deck', '')
                    for i in range(round((x1 - x0) / 1.7)):
                        u = x0 + .9 + i * 1.7
                        for s in (-1, 1):
                            f = [(u - .24, s * (w + .02), z + 1.2), (u + .24, s * (w + .02), z + 1.2), (u + .24, s * (w + .02), z + 1.7), (u - .24, s * (w + .02), z + 1.7)]
                            B.q(f if s < 0 else f[::-1], 'dunkel')
            if st == 0:                                            # Rettungsboote auf den Deckshäusern, Spill, roter Lüfter
                for x, y in ((-6.7, 1.6), (-6.7, -1.6), (15.8, 1.5), (15.8, -1.5)):
                    z = d(x)[0] + 2.75
                    b = [(-2.7, 0, .1, .7), (-1.7, .72, .1, .6), (0, .92, 0., .55), (1.7, .72, .1, .6), (2.7, 0, .1, .7)]
                    for (u0, w0, a0, t0), (u1, w1, a1, t1) in zip(b, b[1:]):
                        for s in (-1, 1):
                            f = [(x + u0, y, z + a0 - .15), (x + u1, y, z + a1 - .15), (x + u1, y + s * w1, z + t1), (x + u0, y + s * w0, z + t0)]
                            B.q(f if s < 0 else f[::-1], 'weiss')
                        B.q([(x + u0, y - w0, z + t0), (x + u1, y - w1, z + t1), (x + u1, y, z + t1 + .22), (x + u0, y, z + t0 + .1)], 'deck')
                        B.q([(x + u1, y + w1, z + t1), (x + u0, y + w0, z + t0), (x + u0, y, z + t0 + .1), (x + u1, y, z + t1 + .22)], 'deck')
                N.dreh([(.42, d(30.)[0] + .9), (.42, d(30.)[0] + 2.2), (.1, d(30.)[0] + 2.7)], 'leuchtrot', n=8, mitte=(30., 1.2), zu=False)
                for y in (-1.5, 1.5):
                    N.dreh([(.5, d(33.)[0] + .9), (.26, d(33.)[0] + 1.3), (.26, d(33.)[0] + 1.7), (.5, d(33.)[0] + 1.9), (0, d(33.)[0] + 1.95)], 'dunkel', n=7, mitte=(33., y), zu=False)
                for s in (-1, 1):                                  # Anker an der Bordwand
                    z, y = d(35.)
                    stab(B, (35.6, s * (y + .3), z + 1.), (33.6, s * (y + .65), z - .9), .11, .09, 'dunkel', 4)
                    stab(B, (32.9, s * (y + .8), z - .3), (34.3, s * (y + .75), z - 1.4), .10, .10, 'dunkel', 4)
        # Bugspriet mit Klüverbaum, Galion in Gold
        stab(B, (35.5, 0, 9.0), (55.2, 0, 14.6), .42, .13, 'mast', (7, 5, 3)[st])
        if st < 2:
            for s in (-1, 1):
                stab(B, (54.6, 0, 14.4), (36.8, s * 1.6, 7.2), .03, .03, 'tau', 3)
                f = [(36.6, s * 1.55, 7.9), (40.2, s * .42, 8.3), (40.7, s * .30, 8.9), (36.9, s * 1.85, 8.6)]
                B.q(f if s < 0 else f[::-1], 'gold')
            stab(B, (48., 0, 12.5), (48.6, 0, 9.9), .10, .05, 'mast', 3)
            stab(B, (54.6, 0, 14.4), (48.6, 0, 9.9), .03, .03, 'tau', 3)
            stab(B, (48.6, 0, 9.9), (38.6, 0, 5.2), .03, .03, 'tau', 3)
        # Masten: Fock und Groß mit Rahen, Besan nur mit Gaffel
        MASTE = ((17.3, 42.5, 16.5, ((13.6, 13.2), (19.4, 11.6), (21.9, 11.2), (27.2, 9.0), (29.8, 8.6), (34.6, 6.4), (38.2, 5.))), (-8.5, 43.8, 16.8, ((13.8, 13.4), (19.8, 11.8), (22.4, 11.4), (27.8, 9.2), (30.5, 8.7), (35.4, 6.5), (39.2, 5.1))),
                 (-28.4, 35.5, 14.8, ()))
        spitz = []
        for x, h, zm, rahen in MASTE:
            z, y = d(x)
            X = mast(B, x, h, z, zm, rahen if st < 2 else rahen[::2])
            wanten(B, X, x, z + .9, zm, h, y)
            spitz.append((X, x, h, zm, z))
        if st < 2:                                                 # Stage nach vorn und Gaffel mit Flagge
            for (X, x, h, zm, z), ziel in zip(spitz, (((53.8, 0, 14.3), (48., 0, 12.6), (38.4, 0, 9.6)), ((18.4, 0, 16.), (19.4, 0, 8.), (18.6, 0, 7.)), ((-7., 0, 15.), (-7.4, 0, 8.), (-7.4, 0, 7.)))):
                for q, t in zip(ziel, (h - 1., zm + (h - zm) * .52, zm)):
                    stab(B, (X(t), 0, t), q, .03, .03, 'tau', 3)
            X = spitz[2][0]
            stab(B, (X(12.8), 0, 12.8), (-37.6, 0, 19.4), .15, .08, 'mast', 5 if st == 0 else 3)
            stab(B, (X(9.), 0, 9.), (-41., 0, 10.2), .17, .10, 'mast', 5 if st == 0 else 3)
        for s in (-1, 1) if st < 2 else ():
            x, z = spitz[1][0](spitz[1][2]), spitz[1][2]
            f = [(x, 0, z - 1.5), (x - 2.3, .3, z - 1.55), (x - 2.3, .3, z - .15), (x, 0, z - .1)]
            B.q(f if s > 0 else f[::-1], 'leuchtrot')
        stufe(M, st, N, (.05, .3, 1.2))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q479965', name_lokal='Rickmer Rickmers', sicht=3500, hoehe=WASSER[0], grund=[w(*q) for q in ((-41., -7.), (30., -7.), (42., 0.), (30., 7.), (-41., 7.))])


WASSER = 3.4, 4.0                                                  # Höhe der Elbe in der Welt an den beiden Liegeplätzen, abgelesen im Weltbild vom 28.12. (der Spiegel richtet sich dort nach der Strecke)


# ---------- Cap San Diego ----------
def aufbau(B, r, z0, z1, mat='weiss', fenster=None, dach='grau'):
    """Aufbau über dem Umriss r (gegen den Uhrzeigersinn) mit Fensterband fenster = (u, o, Teilung, Anteil)"""
    N, st = B.N, B.st
    for a, b in zip(r, r[1:] + r[:1]):
        B.q([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mat)
        if fenster and st < 2:
            u, o, t, w = fenster
            P, l = B.lage(a, b), math.dist(a, b)
            k = max(1, round(l / t)) if st == 0 else 1
            for i in range(k) if l > 1.2 else ():
                m, h = (i + .5) * l / k, l / k * w / 2
                B.q([P(m - h, z0 + u, .03), P(m + h, z0 + u, .03), P(m + h, z0 + o, .03), P(m - h, z0 + o, .03)], 'dunkel')
    N.flaeche([(*p, z1) for p in r], dach)


def bug(x0, x1, w, rund=2.6):
    """Umriss eines Decks: vorn gerundet"""
    return [(x0, -w), (x1 - rund, -w), (x1 - rund * .35, -w * .78), (x1, -w * .4), (x1, w * .4), (x1 - rund * .35, w * .78), (x1 - rund, w), (x0, w)]


def ladepfosten(B, x, zd, h, w, breite, baeume):
    """Mast mit Quersaling und Ladebäumen; baeume = [(Fuß x, Fuß y, Nock x, Nock y, Nock z), ...]"""
    st = B.st
    n = (10, 6, 3)[st]
    stab(B, (x, 0, zd), (x, 0, h), w, w * .55, 'weiss', n)
    if st < 2:
        stab(B, (x, 0, h), (x, 0, h + 5.), .16, .05, 'weiss', 4)
        for z in (h - 1.2,):
            kasten(B, x - .5, -breite, z, x + .5, breite, z + .35, 'weiss', '')
        reling(B, [(x + .5, -breite, h - .85), (x + .5, breite, h - .85)], .9)
        kasten(B, x - 2.4, -3.2, zd, x + 2.4, 3.2, zd + 2.7, 'weiss')
    for fx, fy, nx, ny, nz in baeume:
        stab(B, (fx, fy, zd + 2.8), (nx, ny, nz), .26, .15, 'grau', 5 if st == 0 else 3)
        if st < 2:
            stab(B, (nx, ny, nz), (x, math.copysign(breite, fy), h - .9), .03, .03, 'tau', 3)


def capsandiego(lib, aus):
    lat, lon, nord = 53.543191, 9.976243, NORD_CSD
    M = Mal('cap-san-diego', lib, aus, name='Cap San Diego', gross=2., atlas=(2048, 1024, 512))
    lack = dict(schmutz=.30, var=.08, streifen=.40, kante=0)
    M.farbton('weiss', (.72, .73, .73), rau=.45, dichte=.7, **lack)
    M.farbton('rot', (.33, .030, .040), rau=.6, dichte=.6, **lack)
    M.farbton('dachrot', (.42, .055, .045), rau=.5, dichte=.6, **lack)
    M.farbton('grau', (.52, .54, .55), rau=.5, schmutz=.3, var=.08, streifen=.3, kante=0, dichte=.6)
    M.farbton('deck', (.21, .085, .06), rau=.9, schmutz=.4, var=.15, streifen=0, kante=0, dichte=.4)
    M.farbton('luke', (.34, .36, .36), rau=.8, schmutz=.4, var=.12, streifen=0, kante=0, dichte=.4)
    M.farbton('dunkel', (.022, .026, .030), rau=.3, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.6)
    M.farbton('tau', (.06, .06, .06), rau=.9, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.3)
    M.farbton('orange', (.62, .16, .03), rau=.6, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.6)
    form = [(0., -73.5, -79.7, .6, 4.6, 11.6), (.02, -71., -77.4, 2.2, 7.2, 11.4), (.06, -66., -71.4, 5.0, 9.4, 11.1), (.13, -56.5, -59., 8.2, 10.5, 10.7), (.22, -43.5, -44.6, 10.2, 10.75, 10.4), (.34, -25., -25.4, 10.75, 10.75, 10.1), (.5, 0., 0., 10.75, 10.75, 10.0),
            (.62, 18.6, 18.8, 10.4, 10.75, 10.3), (.72, 34., 35., 8.8, 10.4, 10.9), (.80, 46., 48., 6.6, 9.6, 11.7), (.87, 56.5, 59.6, 4.3, 8.1, 12.6), (.93, 65., 69.4, 2.2, 5.8, 13.5), (.975, 70.8, 76.4, .8, 3.0, 14.2), (1., 73.4, 79.6, .08, .5, 14.7)]
    for st in (0, 1, 2):
        B = Barock(M, 'csd%d' % st, st, [])
        N = B.N
        k = (32, 16, 8)[st]
        sp = [tuple(linie(form, i / k)) for i in range(k + 1)]
        p = rumpf(B, sp, [(3.6, 'rot'), (None, 'weiss')], schanz=1.1)
        d = lambda x: linie([(s[1], s[4] - 1.1, s[3]) for s in sp], x)
        if st == 0:                                                # Bullaugen in zwei Reihen
            for z, xs in ((7.4, [-38 + i * 2.3 for i in range(24)]), (5.6, [-30 + i * 4.6 for i in range(10)])):
                for x in xs:
                    y = p(linie([(s[0], *s) for s in sp], x), z)[1] + .04
                    for s in (-1, 1):
                        f = [(x + .22 * math.cos(math.tau * j / 6), s * y, z + .22 * math.sin(math.tau * j / 6)) for j in range(6)]
                        B.q(f if s < 0 else f[::-1], 'dunkel')
        # Luken auf dem Vor- und Achterdeck
        if st < 2:
            for x0, x1, w in ((52.5, 62., 3.4), (31., 42.5, 5.0), (19.5, 29., 5.2), (-60., -50.5, 5.0), (-70., -63., 3.8)):
                z = d((x0 + x1) / 2)[0]
                kasten(B, x0, -w, z - .3, x1, w, z + 1.25, 'weiss')
                N.flaeche([(x0 + .2, -w + .2, z + 1.3), (x1 - .2, -w + .2, z + 1.3), (x1 - .2, w - .2, z + 1.3), (x0 + .2, w - .2, z + 1.3)], 'luke')
        # Aufbau mittschiffs, vier Decks, vorn gerundet; roter gewölbter Dachabschluss, Schornstein dahinter
        z = d(-15.)[0]
        aufbau(B, bug(-38., 6.5, 10.1), z, z + 2.8, fenster=(1.1, 1.8, 2.4, .30))
        aufbau(B, bug(-35.5, 5.6, 8.9), z + 2.8, z + 5.5, fenster=(1.0, 1.8, 2.2, .40))
        aufbau(B, bug(-30., 4.6, 8.3), z + 5.5, z + 8.2, fenster=(1.0, 1.9, 2.0, .45))
        aufbau(B, bug(-20., 3.6, 7.6), z + 8.2, z + 10.9, fenster=(1.15, 2.05, 1.25, .80))
        r0, r1 = bug(-19., 3., 7.1, 3.), bug(-17.5, 1.0, 4.6, 3.)
        for i in range(8):
            j = (i + 1) % 8
            B.q([(*r0[i], z + 10.9), (*r0[j], z + 10.9), (*r1[j], z + 12.6), (*r1[i], z + 12.6)], 'dachrot')
        N.flaeche([(*q, z + 12.6) for q in r1], 'dachrot')
        if st < 2:
            for s in (-1, 1):                                      # Brückennocken, Rettungsboote mit Davits
                kasten(B, 1., min(s * 7.4, s * 10.6), z + 8.2, 3.4, max(s * 7.4, s * 10.6), z + 9.3, 'weiss', '')
                for x in (-14., -23.):
                    b = [(-3.6, 0, .5, 1.3), (-2.4, .95, .1, 1.15), (0, 1.2, 0., 1.05), (2.4, .95, .1, 1.15), (3.6, 0, .5, 1.3)]
                    y, h = s * 9.8, z + 5.9
                    for (u0, w0, a0, t0), (u1, w1, a1, t1) in zip(b, b[1:]):
                        for q in (-1, 1):
                            f = [(x + u0, y, h + a0), (x + u1, y, h + a1), (x + u1, y + q * w1, h + t1), (x + u0, y + q * w0, h + t0)]
                            B.q(f if q < 0 else f[::-1], 'weiss')
                        for q in (-1, 1):
                            f = [(x + u0, y + q * w0, h + t0), (x + u1, y + q * w1, h + t1), (x + u1, y, h + t1 + .5), (x + u0, y, h + t0 + .2)]
                            B.q(f if q < 0 else f[::-1], 'orange')
                for w, zz, x0, x1 in ((10.0, z + 2.8, -37.5, 3.6), (8.8, z + 5.5, -35., 2.8), (8.2, z + 8.2, -29.6, 1.)):
                    reling(B, [(x0, s * w, zz), (x1, s * w, zz)], 1.0)
        for s in (-1, 1):                                          # statt eines Schornsteins zwei schlanke Abgaspfosten hinter dem Aufbau
            N.dreh([(1.15, z + 2.), (1.05, z + 17.4), (.8, z + 17.9), (.8, z + 17.9)], 'weiss', n=(12, 7, 4)[st], mitte=(-36.4, s * 3.1), zu=False)
            N.flaeche([(-36.4 + .8 * math.cos(math.tau * i / 6), s * 3.1 + .8 * math.sin(math.tau * i / 6), z + 17.85) for i in range(6)], 'dunkel')
        if st < 2:
            kasten(B, -36.8, -3.1, z + 14.6, -36., 3.1, z + 15.1, 'weiss', '')
        stab(B, (-6., 0, z + 12.6), (-6., 0, z + 22.5), .5, .2, 'weiss', (8, 5, 3)[st])
        if st < 2:
            kasten(B, -6.3, -2.2, z + 18.4, -5.7, 2.2, z + 18.7, 'weiss', '')
        # Lademasten
        f, g, a = d(47.)[0], d(15.)[0], d(-46.5)[0]
        ladepfosten(B, 47.5, f, f + 25., 1.25, 5.2, [(49.6, 2.2, 60., 7.5, f + 21.), (49.6, -2.2, 60., -7.5, f + 21.), (45.4, 2.2, 36., 8.5, f + 21.), (45.4, -2.2, 36., -8.5, f + 21.)])
        ladepfosten(B, 15.2, g, g + 21., 1.05, 4.8, [(17.4, 2.2, 27.5, 8.5, g + 18.), (17.4, -2.2, 27.5, -8.5, g + 18.)])
        ladepfosten(B, -46.8, a, a + 18., .9, 4.4, [(-49., 2.2, -59., 8., a + 15.5), (-49., -2.2, -59., -8., a + 15.5)])
        stab(B, (68.5, 0, d(68.5)[0]), (68.5, 0, d(68.5)[0] + 7.5), .55, .3, 'weiss', (7, 4, 3)[st])                                    # Bordkran auf der Back
        if st < 2:                                                 # Reling der Back und am Heck, Ankerspill, Lüfter
            for s in (-1, 1):
                for x in (47., 58.5, 60.8, 30., -47., -62.):
                    zz = d(x)[0]
                    N.dreh([(.38, zz), (.38, zz + 1.9), (.75, zz + 2.1), (.62, zz + 2.6), (0, zz + 2.7)], 'weiss', n=7 if st == 0 else 4, mitte=(x, s * 6.2), zu=False)
            stab(B, (-79., 0, 10.6), (-80.6, 0, 15.6), .08, .05, 'weiss', 4)
        stufe(M, st, N, (.06, .4, 1.5))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q858079', name_lokal='Cap San Diego', sicht=4500, hoehe=WASSER[1], grund=[w(*q) for q in ((-81., -11.), (50., -11.), (81., 0.), (50., 11.), (-81., 11.))])


NORD_CSD = 298. - 90.                                              # Bug nach Westen (stromab), Backbord zur Stadt gedreht


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['rickmer', 'capsandiego']):
        globals()[w](a[0], a[1])
