# Prag: Prager Burg um den Veitsdom. Neuer Palast mit drei Höfen, Matthiastor, Mitteltrakt, langem Südflügel; Alter Königspalast mit Ludwigsflügel, Allerheiligen, Damenstift, Georgsbasilika mit den zwei weißen Türmen, Lobkowitz.
# Mittellinien und Breiten der Trakte aus der Karte (Umriss r3367557), Ansichten nach S/mark/europa/ref/prag/lesser.jpg und petrin.jpg. Achsen: +x Osten, +y Norden, Nullpunkt 50.0906, 14.4005; z = 0 dritter Hof (259 m).
# Die Strecke läuft durch das Gittertor, das Matthiastor und den Durchgang des Mitteltrakts.
# Aufruf: blender -b --factory-startup -P mark_burg.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, stoffe_gotik, weltpunkt  # noqa: E402
from mark_dresden import stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402
from mark_budapest import licht  # noqa: E402

F = -16.


def seite(pfad, d, zu=False):
    """Parallele zum Streckenzug im Abstand d (positiv: rechts der Laufrichtung), an den Ecken auf Gehrung"""
    n = len(pfad)
    r = []
    for i, p in enumerate(pfad):
        k = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if zu or (a >= 0 and b < n):
                a, b = pfad[a % n], pfad[b % n]
                l = math.dist(a, b)
                k.append(((b[1] - a[1]) / l, -(b[0] - a[0]) / l))
        q = (sum(x[0] for x in k) / len(k), sum(x[1] for x in k) / len(k))
        s = d / (q[0] ** 2 + q[1] ** 2)
        r.append((p[0] + q[0] * s, p[1] + q[1] * s))
    return r


def reihen(zt, art):
    """Fensterreihen von oben: (Unterkante, Breite, Höhe)"""
    if art == 'palast':
        return ((zt - 3.1, 1.25, 1.45), (zt - 6.9, 1.35, 2.3), (zt - 11.0, 1.35, 2.5), (zt - 15.0, 1.35, 2.2), (zt - 18.6, 1.2, 1.4))
    if art == 'stift':
        return ((zt - 3.4, 1.2, 1.9), (zt - 7.2, 1.2, 2.2), (zt - 11.2, 1.2, 2.2))
    if art == 'saal':
        return ((zt - 8.4, 2.6, 5.4),)
    return ((zt - 3.4, 1.7, 2.3), (zt - 8.6, 1.7, 2.8), (zt - 13.4, 1.4, 1.8))


def schauseite(B, a, b, zt, mat, art, tor=None, joch=4.2, boden=-3.):
    """Eine Wand mit Fensterachsen, Lisenen und Traufgesims. tor: (u, Breite, Kämpfer) offener Durchgang"""
    st, P, l = B.st, B.lage(a, b), math.dist(a, b)
    B.N.wand(a, b, F, zt, mat, [dict(u=tor[0], z=F + .5, b=tor[1], h=tor[2] - F - .5, bogen='rund', fuell=None, tief=.05, fein=5)] if tor else ())
    if st == 2 or l < 5:
        return
    n = max(1, int((l - 1.) / joch))
    f = l / n
    for z, w, h in reihen(zt, art):
        if z < boden:
            continue
        for i in range(n):
            u = f * (i + .5)
            if tor and abs(u - tor[0]) < tor[1] / 2 + 1. and z < tor[2] + tor[1] / 2 + .4:
                continue
            q = lambda d, z0, z1, v, m: B.q([P(u - d, z0, v), P(u + d, z0, v), P(u + d, z1, v), P(u - d, z1, v)], m)
            if st == 0:
                q(w / 2 + .20, z - .22, z + h + .22, .04, 'stein')
            q(w / 2, z, z + h, .08, 'fensterg')
            if st == 0:                                           # helles Fensterkreuz
                q(.06, z, z + h, .11, 'stab')
                B.q([P(u - w / 2, z + h * .62, .11), P(u + w / 2, z + h * .62, .11), P(u + w / 2, z + h * .62 + .11, .11), P(u - w / 2, z + h * .62 + .11, .11)], 'stab')
    if art == 'palast' and st == 0:
        for i in range(n + 1):
            u = min(max(f * i, .5), l - .5)
            if tor and abs(u - tor[0]) < tor[1] / 2 + .8:
                continue
            klotz(B, P, u - .45, u + .45, max(zt - 15.6, boden), zt - 3.9, 0, .16, 'stein', 'ho')
        klotz(B, P, 0, l, zt - 3.95, zt - 3.55, 0, .28, 'stein', 'hs')
        klotz(B, P, 0, l, zt - 16., zt - 15.6, 0, .28, 'stein', 'hs')
    klotz(B, P, -.3, l + .3, zt - .55, zt, 0, .5, 'stein', 'h')


def trakt(B, pfad, b, zt, hf, mat='putz', dach='schiefer', art='palast', gauben=0, zu=False, tore=(), enden=(True, True), kamine=0, joch=4.2, boden=-3., walm=.55):
    """Gebäudetrakt entlang einer Mittellinie: Wände, Walmdach, Gauben, Kamine. tore: [(Abschnitt, Anteil, Breite, Kämpfer)] Durchgänge quer hindurch"""
    st, n = B.st, len(pfad)
    r, l = seite(pfad, b / 2, zu), seite(pfad, -b / 2, zu)
    ro, lo = seite(pfad, b / 2 + .5, zu), seite(pfad, -b / 2 - .5, zu)
    first = [(*p, zt + hf) for p in pfad]
    if not zu:
        for i, j in ((0, 1), (n - 1, n - 2)):
            a, c = pfad[i], pfad[j]
            d = b * walm / math.dist(a, c)
            first[i] = (a[0] + (c[0] - a[0]) * d, a[1] + (c[1] - a[1]) * d, zt + hf)
    for i in range(n if zu else n - 1):
        j = (i + 1) % n
        t = [x for x in tore if x[0] == i]
        tr = tl = None
        if t:
            _, s, w, k = t[0]
            m = (pfad[i][0] + (pfad[j][0] - pfad[i][0]) * s, pfad[i][1] + (pfad[j][1] - pfad[i][1]) * s)
            e = ((pfad[j][0] - pfad[i][0]) / math.dist(pfad[i], pfad[j]), (pfad[j][1] - pfad[i][1]) / math.dist(pfad[i], pfad[j]))
            u = lambda q: (m[0] - q[0]) * e[0] + (m[1] - q[1]) * e[1]
            tr, tl = (u(r[i]), w, k), (math.dist(l[j], l[i]) - u(l[i]), w, k)
            h, x = b / 2, w / 2                                   # Durchgang: Tonne
            bo = [(-x, F)] + [(-x * math.cos(math.pi * q / 8), k + x * math.sin(math.pi * q / 8)) for q in range(9)] + [(x, F)]
            G = lambda y, z, v: (m[0] + e[0] * y + e[1] * v, m[1] + e[1] * y - e[0] * v, z)
            for (ya, za), (yb, zb) in zip(bo, bo[1:]):
                B.q([G(ya, za, h), G(ya, za, -h), G(yb, zb, -h), G(yb, zb, h)], 'stein')
        schauseite(B, r[i], r[j], zt, mat, art, tr, joch, boden)
        schauseite(B, l[j], l[i], zt, mat, art, tl, joch, boden)
        B.N.schraeg([(*ro[i], zt), (*ro[j], zt), first[j], first[i]], dach)
        B.N.schraeg([(*lo[j], zt), (*lo[i], zt), first[i], first[j]], dach)
        L = math.dist(pfad[i], pfad[j])
        for s, o in ((1, ro), (-1, lo)) if st == 0 else ():
            for k in range(int(L / gauben) if gauben else 0):
                t_ = (k + .5) / int(L / gauben)
                e = ((pfad[j][0] - pfad[i][0]) / L, (pfad[j][1] - pfad[i][1]) / L)
                m = (o[i][0] + (o[j][0] - o[i][0]) * t_, o[i][1] + (o[j][1] - o[i][1]) * t_)
                nn = (-e[1] * s, e[0] * s)                        # nach innen
                y = .30
                c = (m[0] + nn[0] * b * .5 * y, m[1] + nn[1] * b * .5 * y)
                z = zt + hf * y
                g = lambda uu, zz, v: (c[0] + e[0] * uu * s - nn[0] * v, c[1] + e[1] * uu * s - nn[1] * v, zz)
                B.q([g(-.6, z - .1, .1), g(.6, z - .1, .1), g(.6, z + .7, .1), g(-.6, z + .7, .1)], 'dunkel')
                t1 = 1.3 / (hf / (b * .5))
                B.q([g(-.8, z + .7, .35), g(.8, z + .7, .35), g(.8, z + 1.3, -t1), g(-.8, z + 1.3, -t1)], dach)
        for k in range(kamine if st < 2 else 0):
            t_ = (k + .5) / kamine
            x, y = pfad[i][0] + (pfad[j][0] - pfad[i][0]) * t_, pfad[i][1] + (pfad[j][1] - pfad[i][1]) * t_
            d = 1.9 if k % 2 else -1.9
            e = ((pfad[j][0] - pfad[i][0]) / L, (pfad[j][1] - pfad[i][1]) / L)
            B.N.quader(x - e[1] * d - .7, y + e[0] * d - .45, zt + hf - 2.2, x - e[1] * d + .7, y + e[0] * d + .45, zt + hf + 1.0, 'putz', ohne='u', dreh=math.degrees(math.atan2(e[1], e[0])))
    if not zu:
        for i, a, c, ao, co in ((0, l[0], r[0], lo[0], ro[0]), (n - 1, r[-1], l[-1], ro[-1], lo[-1])):
            if enden[0 if i == 0 else 1]:
                schauseite(B, a, c, zt, mat, art, None, joch, boden)
                B.N.schraeg([(*ao, zt), (*co, zt), first[i]], dach)


def plus(*p):
    """Kartenpunkte im Achsenkreuz des Plans (Nullpunkt 14.4010) auf den Nullpunkt des Modells"""
    return [(x + 35.7, y) for x, y in p]


def neuer_palast(B):
    st = B.st
    trakt(B, [(-136., -125.5), (-106., -111.5), (-76., -91.)], 17., 20., 6., enden=(True, False), kamine=2, boden=-2.)
    trakt(B, [(-78., -91.), (-5., -90.), (46., -42.5)], 17.5, 19., 6.4, enden=(False, True), gauben=11., kamine=4, boden=-6.)
    trakt(B, [(-106., -101.), (-130., -57.), (-159., 4.)], 15.5, 21., 5.6, gauben=12., kamine=2, tore=[(0, .575, 5.6, 9.2)], boden=3.)
    trakt(B, [(-171., -70.), (-141., -50.)], 13., 20., 5.2, enden=(True, False), kamine=2, boden=3.)
    trakt(B, [(-168., 19.), (-104., 36.)], 24., 20.5, 6.5, enden=(True, True), kamine=3, joch=5.2)
    trakt(B, [(-97., 38.), (-70.5, -30.), (-47., -84.)], 20.5, 18., 7., mat='gelb', dach='ziegel', gauben=8., kamine=4, tore=[(0, .665, 5.6, 5.8)], boden=0.)
    if st < 2:                                                    # Matthiastor: Triumphbogen vor der Mitte des Westtrakts
        a, b = (-106., -101.), (-130., -57.)
        r = seite([a, b, (-159., 4.)], 15.5 / 2)
        l = seite([a, b, (-159., 4.)], -15.5 / 2)
        w = math.dist(a, b)
        e = ((b[0] - a[0]) / w, (b[1] - a[1]) / w)
        m = (a[0] + (b[0] - a[0]) * .575 - e[1] * 7.75, a[1] + (b[1] - a[1]) * .575 + e[0] * 7.75)
        P = lambda u, z, v: (m[0] - e[0] * u - e[1] * v, m[1] - e[1] * u + e[0] * v, z)
        for s in (-1, 1):
            for x in (3.4, 5.6):
                klotz(B, P, s * x - .55, s * x + .55, -2., 14.2, 0, .8, 'torstein', 'h')
                klotz(B, P, s * x - .75, s * x + .75, 14.2, 15., 0, 1., 'torstein', 'h')
        klotz(B, P, -6.6, 6.6, 15., 17.4, 0, .95, 'torstein', 'h')
        klotz(B, P, -7., 7., 17.4, 18., 0, 1.5, 'torstein', 'h')
        klotz(B, P, -4.6, 4.6, 18., 21.5, -.4, .7, 'torstein')
        B.q([P(-5., 21.5, .9), P(5., 21.5, .9), P(0, 24.2, .9)], 'torstein')
        B.q([P(5., 21.5, .9), P(5., 21.5, -1.), P(0, 24.2, -1.), P(0, 24.2, .9)], 'torstein')
        B.q([P(-5., 21.5, -1.), P(-5., 21.5, .9), P(0, 24.2, .9), P(0, 24.2, -1.)], 'torstein')
        # Gitter des Ehrenhofs mit den Kämpfenden Riesen (Sockel und Figurenblock), Durchfahrt 7 m
        a, b = (-160., -88.), (-137.5, -124.)
        L = math.dist(a, b)
        P = B.lage(a, b)
        t = L * .40
        for u in (.0, 7., t - 4.3, t + 4.3, t + 11., t + 18., L):
            tor = abs(abs(u - t) - 4.3) < .1
            klotz(B, P, u - (1.1 if tor else .55), u + (1.1 if tor else .55), 0., 9.6 if tor else 8.6, -(1.1 if tor else .55), 1.1 if tor else .55, 'torstein', 'u')
            if tor:
                x, y, _ = P(u, 0, 0)
                B.N.dreh([(.95, 9.6), (.8, 10.6), (.95, 11.3), (.6, 12.3), (.35, 12.9), (0, 13.3)], 'figur', n=7 if st == 0 else 4, mitte=(x, y), zu=False)
        for u0, u1 in ((.5, t - 5.4), (t + 5.4, L - .5)):
            klotz(B, P, u0, u1, 0., 6.1, -.3, .3, 'torstein', 's')
            for v in (.02, -.02):
                f = [P(u0, 6.1, v), P(u1, 6.1, v), P(u1, 8.6, v), P(u0, 8.6, v)]
                k = max(1, round((u1 - u0) / 3.))
                uv = [(0, 0), (k, 0), (k, 1), (0, 1)]
                B.q(f if v > 0 else f[::-1], 'bruestung', uv if v > 0 else uv[::-1])


def alter_palast(B):
    st, N = B.st, B.N
    trakt(B, [(43.7, 9.), (53.5, -33.)], 14., 17., 6.2, mat='gelb', dach='ziegel', boden=-4., gauben=9.)
    trakt(B, [(43., -44.5), (68., -21.)], 14.5, 16.6, 5.8, mat='gelb', dach='ziegel', boden=-6., gauben=8., kamine=1)  # rot gedeckter Zwischenbau neben dem Südflügel
    trakt(B, [(57.7, -14.), (119.7, 11.)], 19., 17.5, 13., mat='quader', dach='ziegel', art='saal', joch=8.2, gauben=8., walm=.35)
    trakt(B, [(75., -18.), (81.5, -41.5)], 14., 16.5, 7.5, mat='quader', dach='ziegel', art='ludwig', joch=4.4, boden=-8.)
    trakt(B, [(97.7, 36.), (107., 8.)], 17., 14., 9., mat='quader', dach='ziegel', art='saal', joch=7.)
    # Allerheiligenkirche: hohe Spitzbogenfenster, steiles Dach
    trakt(B, [(122., 11.), (149., 21.5)], 15., 13.5, 9., mat='quader', dach='ziegel', art='saal', joch=6., walm=.6)
    # Alte Propstei
    trakt(B, [(-41.5, -22.), (-23., -14.)], 19., 14.5, 5.5, dach='ziegel', art='stift', joch=3.8, boden=0.)
    # Obelisk im dritten Hof
    c = (-29.3, -39.)
    N.quader(c[0] - 1.3, c[1] - 1.3, -2., c[0] + 1.3, c[1] + 1.3, 2., 'torstein', ohne='u', dreh=25)
    N.dreh([(1.25, 2.), (.95, 16.2), (0, 17.4)] if st < 2 else [(1.2, 2.), (0, 17.4)], 'torstein', n=4, mitte=c, zu=False)


def osten(B):
    st, N = B.st, B.N
    # Damenstift (Rosenberger Palast) und Lobkowitz: lange Südfront über dem Hang
    trakt(B, plus((121., 15.), (152., 34.), (240., 84.)), 15., 9., 7., dach='ziegel', art='stift', gauben=7., kamine=5, boden=-16., joch=4.)
    trakt(B, plus((100., 37.), (141., 61.), (196., 98.), (236., 109.)), 12., 6.5, 6., dach='ziegel', art='stift', gauben=9., kamine=3, boden=-14., joch=4.)
    trakt(B, plus((238., 80.), (232., 113.)), 11., 7., 6., dach='ziegel', art='stift', boden=-14.)
    trakt(B, plus((249., 97.), (302., 119.)), 24., 3.5, 7.5, mat='gelb', dach='ziegel', art='stift', gauben=9., kamine=3, boden=-20., joch=4.4)
    # Georgskloster um seinen Hof
    trakt(B, [(112., 110.), (153., 122.), (163.5, 92.5), (128., 75.5)], 9.5, 2.5, 5., dach='ziegel', art='stift', zu=True, boden=-9., joch=5.)
    # Georgsbasilika: rotes Schiff, zwei weiße romanische Türme
    p = plus((93., 60.), (133., 75.5))
    trakt(B, p, 16., 0., 0.01, mat='quader', dach='ziegel', art='saal', joch=50.)
    trakt(B, p, 8., 7.5, 5., mat='quader', dach='ziegel', art='stift', joch=4., boden=0., walm=.2)
    e = (.932, .361)
    a = plus((93., 60.))[0]
    P = lambda u, z, v: (a[0] - e[1] * u - e[0] * v, a[1] + e[0] * u - e[1] * v, z)
    P_ = lambda u, z, v: P(-u, z, v)
    klotz(B, P_, -8.4, 8.4, -12., 1.5, -.5, .6, 'kirchrot')
    klotz(B, P_, -5., 5., 1.5, 7., -.5, .6, 'kirchrot')
    f = [P_(-5.6, 7., .7), P_(5.6, 7., .7), P_(0, 10.8, .7)]
    B.q(f, 'kirchrot')
    B.q([P_(5.6, 7., -.5), P_(-5.6, 7., -.5), P_(0, 10.8, -.5)], 'kirchrot')
    if st < 2:
        for u in (-7.6, -4.4, 4.4, 7.6):
            klotz(B, P_, u - .35, u + .35, -9., 1., .6, .85, 'putz', 'h')
        for u, z, w, h in ((0., -8.4, 1.8, 3.6), (-2.2, -2.6, 1., 2.6), (0., -2.6, 1., 2.6), (2.2, -2.6, 1., 2.6), (0., 3., 1.4, 2.6)):
            licht(B, P_, u, z, w, h, .66, 'dunkel')
    for s, dz in ((-1, 0.), (1, .8)):                             # Adam (Süd, dicker) und Eva
        w = 3.1 if s < 0 else 2.8
        c = (a[0] + e[0] * 27.5 + e[1] * 7.6 * -s, a[1] + e[1] * 27.5 - e[0] * 7.6 * -s)
        k = [(c[0] + e[0] * x * w - e[1] * y * w, c[1] + e[1] * x * w + e[0] * y * w) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            p, q = k[i], k[(i + 1) % 4]
            N.wand(p, q, F, 20.5 + dz, 'opuka')
            G = B.lage(p, q)
            for j, z in enumerate((4.5, 8.7, 12.7, 16.6)) if st < 2 else ():
                for x in (0.,) if j < 1 else (-.62, .62) if j < 2 else (-1.2, 0., 1.2):
                    licht(B, G, w + x, z + dz, .8, 1.9, .04, 'dunkel')
                if st == 0:
                    klotz(B, G, 0, 2 * w, z - .75 + dz, z - .5 + dz, 0, .14, 'opuka', 'hs')
        for i in range(4):
            N.schraeg([(*k[i], 20.5 + dz), (*k[(i + 1) % 4], 20.5 + dz), (*c, 29. + dz)], 'opuka')


def bau(B):
    neuer_palast(B)
    alter_palast(B)
    osten(B)


def burg(lib, aus):
    lat, lon, nord = 50.0906, 14.4005, 0.
    M = Mal('prague-castle', lib, aus, name='Prager Burg', gross=2.6, atlas=(2048, 1024, 512))
    stein = dict(hell=.40, farbe=(1.12, 1., .80), schmutz=.36, var=.12, streifen=.30, patina=.05, kante=0, dreck=(.09, .075, .055))
    stoffe_gotik(M, stein, gitterhell=.12)
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .52})
    M.foto('putz', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .40, 'farbe': (1.10, 1., .84)})
    M.foto('gelb', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .46, 'farbe': (1.16, 1., .72)})
    M.foto('quader', 'eu_elbe', 4.8, einfarbig=True, **{**stein, 'hell': .32, 'farbe': (1.20, 1., .68)})
    M.foto('torstein', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .30, 'farbe': (1.14, 1., .78)})
    M.foto('opuka', 'eu_hell', 4.8, einfarbig=True, **{**stein, 'hell': .52, 'farbe': (1.10, 1., .80)})
    M.foto('kirchrot', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .20, 'farbe': (1.9, .74, .56)})
    M.foto('figur', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .24})
    M.farbton('fensterg', (.045, .050, .056), rau=.4, schmutz=.2, var=.25, streifen=.1, kante=0, dichte=1.)
    M.farbton('stab', (.44, .42, .37), rau=.7, schmutz=.2, var=.1, streifen=.1, kante=0, dichte=.5)
    M.foto('schiefer', 'roof_slates_02', 2., einfarbig=True, hell=.13, farbe=(.97, 1., 1.02), schmutz=.3, var=.12, streifen=.25, patina=0, kante=0)
    M.foto('ziegel', 'clay_roof_tiles_03', 2.4, einfarbig=True, hell=.19, farbe=(1.85, .74, .50), schmutz=.25, var=.14, streifen=.2, patina=0, kante=0, dreck=(.07, .04, .03))
    M.farbton('dunkel', (.035, .031, .028), rau=.8, schmutz=.2, var=.15, streifen=.1, kante=0, dichte=.6)
    for st in (0, 1, 2):
        B = Gotik(M, 'burg%d' % st, st)
        bau(B)
        stufe(M, st, B.N, (.08, .5, 1.8))
    w = weltpunkt(lat, lon, nord)
    ring = [(-179., 14.), (-147., -44.), (-176., -63.), (-168., -78.), (-141., -119.), (-134., -134.), (-88., -112.), (-74., -101.), (-1., -100.5), (53., -52.), (88., -47.), (92., -40.), (125., -16.), (156., 5.), (285., 80.), (347., 106.), (344., 128.), (300., 130.), (268., 118.), (172., 98.),
            (156., 131.), (103., 116.), (121., 71.), (97., 45.), (62., 52.), (-40., 62.), (-66., 46.), (-112., 47.), (-176., 35.)]
    M.fertig(lat, lon, nord, wikidata='Q193369', name_lokal='Pražský hrad', sicht=8000, hoehe=259., grund=[w(*p) for p in ring])


if __name__ == '__main__':
    a = argumente()
    burg(a[0], a[1])
