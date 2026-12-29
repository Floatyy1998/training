# Prag: Teynkirche (zwei Türme mit Kranz aus kleinen Spitzen, Giebel mit goldener Madonna) und Altstädter Brückenturm (Durchgang, durch den die Strecke läuft).
# Grundrisse aus der Karte, Höhen, Fenster und Schmuck nach Fotos (S/mark/europa/ref/tyn, ref/bturm). z = 0 Pflaster.
# Aufruf: blender -b --factory-startup -P mark_prag2.py -- <Texturensammlung> <Ausgabeordner> [tyn | brueckenturm]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Barock, Gotik, bogenlinie, figurensatz, stoffe_gotik, weltpunkt  # noqa: E402
from mark_dresden import stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402

SANDSTEIN = dict(schmutz=.55, var=.18, streifen=.45, patina=.10, kante=0, dreck=(.040, .035, .028))


def strang(B, P, l, b, v, mat='stein', v0=0., seiten=True):
    """Erhabenes Band der Breite b entlang einer Linie l = [(u, z), ...] auf der Wand"""
    n = len(l)
    k = []
    for i in range(n):
        a, c = l[max(i - 1, 0)], l[min(i + 1, n - 1)]
        d = math.dist(a, c) or 1.
        k.append((-(c[1] - a[1]) / d * b / 2, (c[0] - a[0]) / d * b / 2))
    li, re = [(p[0] + q[0], p[1] + q[1]) for p, q in zip(l, k)], [(p[0] - q[0], p[1] - q[1]) for p, q in zip(l, k)]
    for i in range(n - 1):
        B.q([P(*re[i], v), P(*re[i + 1], v), P(*li[i + 1], v), P(*li[i], v)], mat)
        if seiten and B.st == 0:
            B.q([P(*re[i], v0), P(*re[i + 1], v0), P(*re[i + 1], v), P(*re[i], v)], mat)
            B.q([P(*li[i + 1], v0), P(*li[i], v0), P(*li[i], v), P(*li[i + 1], v)], mat)


def achteck(c, r, n=8):
    return [(c[0] + r * math.cos(math.tau * (i + .5) / n), c[1] + r * math.sin(math.tau * (i + .5) / n)) for i in range(n)]


def spitze(B, c, z, r, zs, zk, zt, kugel=.3, zier='stern', n=8):
    """Schieferspitze von z bis zs, Kupferhülse bis zur Goldkugel bei zk, Stern oder Wetterfahne bis zt"""
    st, N = B.st, B.N
    m = n if st == 0 else max(4, n // 2)
    N.dreh([(r * .75, z), (r, z), (r * .80, z + (zs - z) * .16), (.13, zs)] if st < 2 else [(r, z), (.08, zs)], 'schiefer', n=m, mitte=c, zu=False)
    if st == 2:
        return N.dreh([(.12, zs - .3), (0, zt)], 'gold', n=3, mitte=c, zu=False)
    N.dreh([(.15, zs - .1), (.06, zk)], 'kupfer', n=5 if st == 0 else 3, mitte=c, zu=False)
    k = kugel
    N.dreh([(0, zk - k), (k * .8, zk - k * .6), (k, zk), (k * .8, zk + k * .6), (0, zk + k)] if st == 0 else [(0, zk - k), (k, zk), (0, zk + k)], 'gold', n=7 if st == 0 else 4, mitte=c, zu=False)
    N.quader(c[0] - .03, c[1] - .03, zk, c[0] + .03, c[1] + .03, zt - k * .5, 'gold', ohne='u')
    if st == 0 and zier == 'stern':
        for w in (20, 65, 110, 155):
            e = k * 1.05
            a = math.radians(w)
            x, y = e * math.cos(a), e * math.sin(a)
            B.q([(c[0] - x, c[1], zt - y), (c[0] + y * .14, c[1], zt - x * .14), (c[0] + x, c[1], zt + y), (c[0] - y * .14, c[1], zt + x * .14)], 'gold')
            B.q([(c[0] - y * .14, c[1] + .03, zt + x * .14), (c[0] + x, c[1] + .03, zt + y), (c[0] + y * .14, c[1] + .03, zt - x * .14), (c[0] - x, c[1] + .03, zt - y)], 'gold')
    elif st == 0:
        N.quader(c[0] - .02, c[1], zt - .75, c[0] + .02, c[1] + .8, zt - .35, 'gold', dreh=-30, um=c)


def korb(B, c, z0, zb, z1, r, mat='schiefer', loch='dunkel', fuss='schiefer'):
    """Achteckiger Ausbau auf einem Kelch: Kelch ab z0, Körper von zb bis z1"""
    st, N = B.st, B.N
    if st == 2:
        return N.dreh([(.1, z0), (r, zb), (r, z1)], mat, n=5, mitte=c, zu=False)
    m = 8 if st == 0 else 5
    h = zb - z0
    N.dreh([(.06, z0), (r * .42, z0 + h * .36), (r * .52, z0 + h * .48), (r * 1.06, z0 + h * .84), (r * 1.06, zb)] if st == 0 else [(.06, z0), (r * 1.05, zb)], fuss, n=m, mitte=c, zu=False)
    ring = achteck(c, r, m)
    for i in range(m):
        a, b = ring[i], ring[(i + 1) % m]
        P, l = B.lage(a, b), math.dist(a, b)
        B.q([(*a, zb), (*b, zb), (*b, z1), (*a, z1)], mat)
        if st == 0:
            q = zb + (z1 - zb) * .45
            B.q([P(l * .22, q, .03), P(l * .78, q, .03), P(l * .78, z1 - (z1 - zb) * .18, .03), P(l * .5, z1 - .06, .03), P(l * .22, z1 - (z1 - zb) * .18, .03)], loch)
    ring = achteck(c, r * 1.12, m)
    for i in range(m):
        a, b = ring[i], ring[(i + 1) % m]
        B.q([(*a, z1 - .1), (*b, z1 - .1), (*b, z1 + .08), (*a, z1 + .08)], fuss)


def kranz(B, r, z, vor, hoch, mat='stein', zu=True):
    """Umlaufendes Gesims am Ring r"""
    B.profil(r, [(0, z - hoch * .5), (vor * .45, z - hoch * .15), (vor, z), (vor, z + hoch * .35), (0, z + hoch * .5)] if B.st == 0 else [(0, z - hoch * .4), (vor, z), (0, z + hoch * .5)], mat, zu)


# ---------- Teynkirche ----------
# Achsen: x längs der Kirche zum Chor (Kompass 72), y nach Norden (Kompass -18), Nullpunkt wie die Karte. Westfront bei x = -27.
TT = ((-22.0, -9.5), (-22.1, 10.7))
G1, G2, ZG = 38.4, 53.4, 55.                                       # untere Galerie, Gesims und Boden des Umgangs


def teynturm(B, c, s):
    """s = -1 Süd, 1 Nord"""
    st, N = B.st, B.N
    h = 4.75
    r = [(c[0] - h, c[1] - h), (c[0] + h, c[1] - h), (c[0] + h, c[1] + h), (c[0] - h, c[1] + h)]
    for i in range(4):
        a, b = r[i], r[(i + 1) % 4]
        P, l = B.lage(a, b), 2 * h
        west, innen = i == 3, i == (2 if s < 0 else 0)
        f = [dict(u=l / 2, z=44.4, b=3., h=4.4)]
        if west:
            f += [dict(u=l / 2, z=28.6, b=1.5, h=2.2), dict(u=l / 2, z=18., b=1.5, h=2.4)]
        if st == 0:
            N.wand(a, b, -3., G2, 'quader', [B.loch(**q) for q in f], plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
            for q in f:
                B.fenster(P, **q, bi=q['b'] * .62, tief=.75, mat='laden' if q['z'] > 40 else 'fenster', bahnen=2, sohle=.15, lai='stein')
        else:
            B.q([(*a, -3.), (*b, -3.), (*b, G2), (*a, G2)], 'quader')
            for q in f:
                k = [(-q['b'] * .33, q['z'] + .3)] + [(x, q['z'] + q['h'] + y) for x, y in bogenlinie(q['b'] * .33, n=2)]
                k += [(-x, y) for x, y in k[-2::-1]]
                B.q([P(q['u'] + x, y, .05) for x, y in k[::-1]], 'laden' if q['z'] > 40 else 'dunkel')
        if st < 2:                                                 # dunkle Eckquader und Lisenen, Wappenreihe
            for u in (.45, l - .45):
                B.q([P(u - .45, G1 + 1.6, .05), P(u + .45, G1 + 1.6, .05), P(u + .45, G2 - .6, .05), P(u - .45, G2 - .6, .05)], 'eckstein')
            for u in (2.0, 3.35, 4.75, 6.15, 7.5) if s < 0 and st == 0 else ():
                B.q([P(u - .42, 51.6, .14), P(u, 51.25, .14), P(u + .42, 51.6, .14), P(u + .42, 52.5, .14), P(u - .42, 52.5, .14)], 'eckstein')
        if st == 0 and (west or i == (0 if s < 0 else 2)):         # kleine Rundfenster über der unteren Galerie
            k = [(l / 2 + .75 * math.cos(math.tau * j / 10), 40.7 + .75 * math.sin(math.tau * j / 10)) for j in range(10)]
            B.q([P(u, z, .10) for u, z in k], 'stein')
            B.q([P(l / 2 + (u - l / 2) * .7, 40.7 + (z - 40.7) * .7, .13) for u, z in k], 'dunkel')
    kranz(B, r, 42.6, .22, .5)
    # Umgang: Kragsteine, Maßwerkbrüstung, Ecktürmchen
    kranz(B, r, G2 + .3, .55, 1.6)
    o = [(c[0] + x * (h + .5), c[1] + y * (h + .5)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    N.flaeche([(*p, ZG - .4) for p in o], 'platte')
    for i in range(4):
        B.q([(*o[i], G2 + .2), (*o[(i + 1) % 4], G2 + .2), (*o[(i + 1) % 4], ZG - .4), (*o[i], ZG - .4)], 'eckstein')
    B.bruestung(o, ZG - .4, 1.35, 0., True)
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        e = (c[0] + x * (h + .3), c[1] + y * (h + .3))
        korb(B, e, G2 - 2.6, G2 + .9, ZG + 1.9, .82, 'eckstein', 'dunkel', 'eckstein')
        spitze(B, e, ZG + 1.9, 1.0, ZG + 6.6, ZG + 9.0, ZG + 10.2, .27)
        if st < 2:                                                 # Dächlein vom Eckturm zum Helm
            q = (c[0] + x * 2.1, c[1] + y * 2.1)
            for s_ in (-1, 1):
                n = (-(y) * .7 * s_, x * .7 * s_)
                f = [(*e, ZG + 1.8), (*q, ZG + 2.3), (q[0] + n[0], q[1] + n[1], ZG + .4), (e[0] + n[0], e[1] + n[1], ZG + .4)]
                B.q(f if s_ > 0 else f[::-1], 'schiefer')
    # Helm: Achteck mit breiten Hauptseiten, darin vier Erkertürmchen
    def ring(r_, z, k=.50):
        return [(c[0] + r_ * x, c[1] + r_ * y, z) for x, y in ((-k, -1), (k, -1), (1, -k), (1, k), (k, 1), (-k, 1), (-1, k), (-1, -k))]
    pr = [(3.45, ZG - .4), (2.62, 60.5), (.22, 73.8)]
    a = [ring(q, z) for q, z in pr]
    for p, q in zip(a, a[1:]):
        for i in range(8):
            j = (i + 1) % 8
            N.schraeg([p[i], p[j], q[j], q[i]], 'schiefer')
    spitze(B, c, 73.6, .24, 74.2, 78.4, 80., .52)
    for x, y in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        e = (c[0] + 2.35 * x, c[1] + 2.35 * y)
        korb(B, e, 57.6, 60., 62.2, .80)
        spitze(B, e, 62.2, .94, 66.8, 69., 70.2, .25)


def teyngiebel(B):
    """Giebel zwischen den Türmen mit Fialenreihe, Blendmaßwerk und goldener Madonna; darunter das große Westfenster"""
    st, N = B.st, B.N
    a, b = (-26.3, 6.1), (-26.3, -4.9)
    P, l = B.lage(a, b), math.dist(a, b)
    f = dict(u=l / 2, z=16., b=6.6, h=14.4)
    if st < 2:
        if st == 0:
            N.wand(a, b, -3., G1, 'quader', [B.loch(**f)], plan=B.M.plan((-1., 0, 0)))
        else:
            B.fw = None
            B.q([(*a, -3.), (*b, -3.), (*b, G1), (*a, G1)], 'quader')
        if st == 0:
            B.fenster(P, **f, bi=4.9, tief=1.1, bahnen=4, sohle=.6)
        else:
            B.q([P(l / 2 - 2.6, 16.6, .05), P(l / 2 + 2.6, 16.6, .05), P(l / 2 + 2.6, 30.4, .05), P(l / 2, 35., .05), P(l / 2 - 2.6, 30.4, .05)], 'fenster', [(0, 0), (1, 0), (1, .5), (.5, .95), (0, .5)])
        # Portal
        k = [(l / 2 - 2., -.5)] + [(l / 2 + x, 5. + y) for x, y in bogenlinie(2., n=4)]
        k += [(l - x, y) for x, y in k[-2::-1]]
        B.q([P(u, z, .06) for u, z in k[::-1]], 'dunkel')
        strang(B, P, k, .7, .4)
    else:
        B.q([(*a, -3.), (*b, -3.), (*b, G1), (*a, G1)], 'quader')
        B.q([P(l / 2 - 2.6, 16.6, .05), P(l / 2 + 2.6, 16.6, .05), P(l / 2 + 2.6, 30.4, .05), P(l / 2, 35., .05), P(l / 2 - 2.6, 30.4, .05)], 'dunkel')
    g0, g1, m = G1 + 1.2, 50.4, l / 2
    B.q([P(.1, G1, 0), P(l - .1, G1, 0), P(l - .1, g0, 0), P(m, g1, 0), P(.1, g0, 0)], 'eckstein')
    B.q([P(l - .1, G1, -.9), P(.1, G1, -.9), P(.1, g0, -.9), P(m, g1, -.9), P(l - .1, g0, -.9)], 'eckstein')
    for s in (-1, 1):
        x = m - .1
        q = [P(m + s * x, g0, 0), P(m, g1, 0), P(m, g1, -.9), P(m + s * x, g0, -.9)]
        B.q(q if s > 0 else q[::-1], 'eckstein')
    if st == 2:
        return
    # Blendmaßwerk in Stufen, je weiter oben desto schmaler
    for z, h in ((g0 - .6, 2.3), (g0 + 2., 2.2), (g0 + 4.5, 1.8)):
        w = m * (g1 - z - h) / (g1 - g0)
        B.blende(P, m - w, m + w, z, z + h, .10, 1.5)
        if st == 0:
            strang(B, P, [(m - w, z - .08), (m + w, z - .08)], .18, .22)
    for s in (-1, 1):                                              # Schräge mit Krabben, davor stehen Fialen
        strang(B, P, [(m + s * (m - .2), g0), (m, g1)][::s], .35, .3)
        for i in range(4):
            t = (i + .35) / 4.4
            u, z = m + s * (m - .1) * (1 - t), g0 + (g1 - g0) * t
            x, y, _ = P(u, 0, -.45)
            B.fiale(x, y, z - .4, .62, 4.4 if i else 5.4, ax=(0., 1.), blume=False)
            if st == 0:
                B.kreuzblume((x, y, z - .4 + (4.4 if i else 5.4)), .8)
    # goldene Madonna im Strahlenkranz, Kelch darunter
    c = (m, 45.6)
    n = 20 if st == 0 else 8
    B.q([P(c[0] + (1.25 if i % 2 else 1.0) * math.cos(math.tau * i / n), c[1] + (1.6 if i % 2 else 1.3) * math.sin(math.tau * i / n), .42) for i in range(n)], 'gold')
    if st == 0:
        B.q([P(c[0] + x, c[1] + z, .52) for x, z in ((-.42, -1.05), (.42, -1.05), (.36, .1), (.24, .45), (.2, .95), (-.2, .95), (-.24, .45), (-.36, .1))], 'eckstein')
        B.q([P(c[0] + x, c[1] + z, .58) for x, z in ((-.24, -.95), (.24, -.95), (.22, .1), (.12, .8), (-.12, .8), (-.22, .1))], 'gold')
        B.q([P(m + x, 42. + z, .30) for x, z in ((-.2, -.5), (.2, -.5), (.08, -.1), (.32, .5), (-.32, .5), (-.08, -.1))], 'gold')
    # großes Steinkreuz auf der Spitze
    x, y, _ = P(m, 0, -.45)
    for x0, y0, z0, x1, y1, z1 in ((-.14, -.14, g1 - .4, .14, .14, g1 + 4.2), (-.12, -1.35, g1 + 2.4, .12, 1.35, g1 + 2.7), (-.12, -.8, g1 + 3.3, .12, .8, g1 + 3.55)):
        N.quader(x + x0, y + y0, z0, x + x1, y + y1, z1, 'eckstein')


def teynschiff(B):
    st, N = B.st, B.N
    ym = .55
    # Strebepfeiler der Westfront bis zur unteren Galerie, davor Blendgiebel
    for y in (-14.95, -5.4, 6.6, 16.1):
        x0 = -29.
        N.quader(x0, y - .85, -3., -26.6 if abs(y) > 10 else -26.2, y + .85, G1 - .3, 'eckstein', ohne='uoe' if abs(y) < 10 else 'uo')
        if st < 2:
            P = B.lage((x0, y + .85), (x0, y - .85))
            for z in (12., 22., 31.):
                B.wimperg(P, .85, .5, z, .85, z + .2, z + 3.4, v=.3, blume=1., hinten=False, einfach=st > 0)
    k = [(-26.9, 17.), (-29.1, 17.), (-29.1, 5.7), (-26.9, 5.7), (-26.9, -4.6), (-29.1, -4.6), (-29.1, -16.2), (-26.9, -16.2)]
    kranz(B, k, G1, .4, .9, zu=False)
    N.flaeche([(*p, G1 + .35) for p in k], 'platte')
    N.flaeche([(*p, G1 + .25) for p in k[::-1]], 'platte')
    B.bruestung(k, G1 + .35, 1.3, .3)
    # Hochschiff mit steilem Ziegeldach, Chor polygonal
    chor = [(23.4, ym - 5.85), (28.2, ym - 3.6), (29.6, ym), (28.2, ym + 3.6), (23.4, ym + 5.85)]
    r = [(-17.2, ym - 5.85), *chor, (-17.2, ym + 5.85)]
    zt, zf = 33., 47.6
    for a, b in zip(r, r[1:]):
        l = math.dist(a, b)
        P = B.lage(a, b)
        n = max(1, round(l / 6.9))
        lang = l > 20
        z, h = (25.6, 3.4) if lang else (13., 14.5)
        f = [dict(u=(i + .5) * l / n, z=z, b=3.2 if lang else 2.9, h=h) for i in range(n)]
        if st == 0:
            N.wand(a, b, -3., zt, 'putz' if lang else 'quader', [B.loch(**q) for q in f], plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
            for q in f:
                B.fenster(P, **q, bi=q['b'] * .74, tief=.7, bahnen=4 if lang else 2, sohle=.3)
        else:
            B.q([(*a, -3.), (*b, -3.), (*b, zt), (*a, zt)], 'putz' if lang else 'quader')
            for q in f:
                w = q['b'] * .37
                B.q([P(q['u'] - w, z + .3, .05), P(q['u'] + w, z + .3, .05), P(q['u'] + w, z + h, .05), P(q['u'], z + h + 2.2, .05), P(q['u'] - w, z + h, .05)], 'dunkel')
    kranz(B, r, zt, .4, .7, zu=False)
    d0, d1 = [(x, y + (.3 if y > ym else -.3 if y < ym else 0), zt) for x, y in r], ((-17.2, ym, zf), (22.6, ym, zf))
    N.schraeg([d0[0], d0[1], d1[1], d1[0]], 'ziegel')
    N.schraeg([d0[-2], d0[-1], d1[0], d1[1]], 'ziegel')
    for a, b in zip(d0[1:-2], d0[2:-1]):
        N.schraeg([a, b, d1[1]], 'ziegel')
    N.flaeche([d0[-1], d0[0], d1[0]], 'putz')
    # Dachreiter
    if st < 2:
        c = (14.2, ym)
        N.dreh([(.8, zf - 1.4), (.8, zf + 2.6)], 'schiefer', n=8 if st == 0 else 5, mitte=c, zu=False)
        spitze(B, c, zf + 2.6, .95, zf + 8., zf + 9.6, zf + 10.8, .24)
    # Seitenschiffe mit Pultdach, eigener Chorschluss, Strebepfeiler
    for s in (-1, 1):
        ya, yi = (-14.2, ym - 5.85) if s < 0 else (15.6, ym + 5.85)
        zu = [(20.8, ya), (24.2, ya - s * 2.8), (24.2, yi)]
        q = [(-17.2, ya), *zu]
        q = q if s < 0 else q[::-1]
        z1, z2 = 20.6, 25.2
        for a, b in zip(q, q[1:]):
            l = math.dist(a, b)
            if l < 1.5:
                continue
            P = B.lage(a, b)
            n = max(1, round(l / 7.4))
            f = [dict(u=(i + .5) * l / n, z=5.2, b=3. if l > 4.5 else 1.9, h=9.8) for i in range(n)]
            if st == 0:
                N.wand(a, b, -3., z1, 'quader', [B.loch(**w) for w in f], plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
                for w in f:
                    B.fenster(P, **w, bi=w['b'] * .74, tief=.7, bahnen=2, sohle=.3)
            else:
                B.q([(*a, -3.), (*b, -3.), (*b, z1), (*a, z1)], 'quader')
                for w in f:
                    e = w['b'] * .37
                    B.q([P(w['u'] - e, 5.5, .05), P(w['u'] + e, 5.5, .05), P(w['u'] + e, 15., .05), P(w['u'], 17., .05), P(w['u'] - e, 15., .05)], 'dunkel')
            if st < 2 and l > 20:
                for i in range(1, n):
                    u = i * l / n
                    klotz(B, P, u - .8, u + .8, -3., 17., 0., 1.9, 'quader', 'uh')
                    B.q([P(u - .8, 17., 1.9), P(u + .8, 17., 1.9), P(u + .8, 19.8, 0.), P(u - .8, 19.8, 0.)], 'stein')
        kranz(B, q, z1, .35, .6, zu=False)
        w = [(-17.2, ya + s * .3), (20.9, ya + s * .3), (24.5, ya - s * 2.8), (24.4, yi)]
        N.schraeg(([(*w[0], z1), (*w[1], z1), (20., yi, z2), (-17.2, yi, z2)] if s < 0 else [(*w[1], z1), (*w[0], z1), (-17.2, yi, z2), (20., yi, z2)]), 'ziegel')
        for a, b in ((w[1], w[2]), (w[2], w[3])):
            t = [(*a, z1), (*b, z1), (20., yi, z2)]
            N.schraeg(t if s < 0 else [t[1], t[0], t[2]], 'ziegel')
        t = [(-17.2, ya, z1), (-17.2, yi, z1), (-17.2, yi, z2)]
        N.flaeche(t[::-1] if s < 0 else t, 'quader')


def tyn(lib, aus):
    lat, lon, nord = 50.087714, 14.422721, -18.
    M = Mal('church-of-our-lady-before-tyn', lib, aus, name='Teynkirche', gross=2.8, atlas=(2048, 1024, 512))
    stoffe_gotik(M, {**SANDSTEIN, 'hell': .16, 'farbe': (1.14, 1., .76)})
    M.foto('quader', 'eu_elbfleck', 9.6, einfarbig=True, **{**SANDSTEIN, 'hell': .40, 'farbe': (1.16, 1., .70)})
    M.foto('eckstein', 'eu_elbfleck', 9.6, einfarbig=True, **{**SANDSTEIN, 'hell': .13, 'farbe': (1.12, 1., .80)})
    M.foto('putz', 'eu_glatt', 4.8, einfarbig=True, **{**SANDSTEIN, 'hell': .42, 'farbe': (1.14, 1., .74), 'schmutz': .4})
    M.foto('ziegel', 'eu_schar', 1.2, einfarbig=True, hell=.20, farbe=(1.9, .74, .46), schmutz=.4, var=.16, streifen=.3, patina=.05, kante=0)
    stoffe_prag(M)
    M.farbton('laden', (.16, .062, .035), rau=.8, schmutz=.3, var=.2, streifen=.3, kante=0, dichte=1.)
    for st in (0, 1, 2):
        B = Gotik(M, 'tyn%d' % st, st)
        for c, s in zip(TT, (-1, 1)):
            teynturm(B, c, s)
        teyngiebel(B)
        teynschiff(B)
        stufe(M, st, B.N, (.10, .5, 1.6))
    w = weltpunkt(lat, lon, nord)
    u = [(-30., -17.5), (18., -17.), (25., -14.), (26.5, -7.5), (30.5, -4.), (31.5, .5), (30.5, 5.), (26.5, 8.5), (25.5, 14.5), (20., 17.5), (-30., 18.2)]
    M.fertig(lat, lon, nord, wikidata='Q1453427', name_lokal='Matka Boží před Týnem', sicht=8000, grund=[w(*p) for p in u])


def stoffe_prag(M):
    M.foto('schiefer', 'roof_slates_02', 2., einfarbig=True, hell=.075, farbe=(.96, 1., 1.04), schmutz=.3, var=.14, streifen=.2, patina=0, kante=0)
    M.farbton('kupfer', (.27, .44, .36), rau=.7, schmutz=.3, var=.1, streifen=.2, kante=0, dichte=.8)
    M.farbton('gold', (.80, .55, .14), rau=.3, schmutz=.1, var=.08, streifen=.05, kante=0, dichte=1.5)
    M.farbton('dunkel', (.026, .026, .028), rau=.6, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.8)
    M.farbton('platte', (.17, .165, .15), rau=.9, schmutz=.4, var=.15, streifen=0, kante=0, dichte=.4)


# ---------- Altstädter Brückenturm ----------
# Achsen: x längs der Karlsgasse nach Osten (Kompass 105), y nach Norden (Kompass 15), Nullpunkt Turmmitte. Die Strecke läuft bei y = 0 bis 1 hindurch.
HX, HY = 5.45, 5.6
C1, C2, C3, C4 = 10.2, 18., 25.5, 27.8                             # Gesimse der Geschosse, Fuß und Oberkante der Zinnenbrüstung


def torwand(B, a, b, ost):
    """Schauseite mit Durchfahrt (Ost: Altstadt mit Wappen und Standbildern, West: Brücke mit Gedenktafel)"""
    st, N = B.st, B.N
    P, l = B.lage(a, b), math.dist(a, b)
    m = l / 2
    wa, wi, zk, steil = 4.35, 3.2, 3.9, .63
    n = (7, 4, 3)[st]
    N.wand(a, b, -6., C1, 'quader', [dict(u=m, z=-6., b=2 * wa, h=zk + 6., bogen='spitz', steil=steil, fuell=None, tief=0., fein=n)], plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
    bo = lambda w, r=steil: [(-w, -6.)] + [(x, zk + y) for x, y in bogenlinie(w, r, n)]
    voll = lambda k: k + [(-x, y) for x, y in k[-2::-1]]
    A, I = voll(bo(wa)), voll(bo(wi, .70))
    # gekehlte Laibung in zwei Stufen
    M_ = [((x + u) / 2, (y + v) / 2 + .10) for (x, y), (u, v) in zip(A, I)]
    for q, r, v0, v1 in ((A, M_, 0., -.35), (M_, I, -.35, -1.15)) if st == 0 else ((A, I, 0., -1.15),):
        for i in range(len(q) - 1):
            B.q([P(m + q[i + 1][0], q[i + 1][1], v0), P(m + q[i][0], q[i][1], v0), P(m + r[i][0], r[i][1], v1), P(m + r[i + 1][0], r[i + 1][1], v1)], 'stein')
    if st == 0:
        strang(B, P, [(m + x * 1.02, y + .06) for x, y in A[1:-1]][::-1], .28, .16)
    # Obergeschosse
    B.q([P(0, C1, 0), P(l, C1, 0), P(l, C2, 0), P(0, C2, 0)], 'quader')
    B.q([P(0, C2, 0), P(l, C2, 0), P(l, C3, 0), P(0, C3, 0)], 'quader')
    if st < 2:
        massbogen(B, P, l, (1, 2, 5, 6))
    if ost and st < 2:
        # Wappenreihe über dem Bogen
        for i in range(10):
            u = .75 + (l - 1.5) * i / 9
            z = 8.95
            if 3 < i < 6:
                z = 9.15
            B.q([P(u - .36, z, .12), P(u, z - .36, .12), P(u + .36, z, .12), P(u + .36, z + .55, .12), P(u - .36, z + .55, .12)], 'wappen')
        # großer Bogen mit Kielspitze, darunter drei Baldachine und Standbilder
        k = [(x, 12.6 + y) for x, y in bogenlinie(3.0, .55, 4)]
        k += [(-x, y) for x, y in k[-2::-1]]
        strang(B, P, [(m + x, y) for x, y in k[::-1]], .34, .34)
        for s in (-1, 1):
            strang(B, P, [(m + s * 5.2, C1 + 1.6), (m + s * 3.9, 13.1), (m + s * 2.5, 14.7), (m, 17.2)][::-s], .24, .28)
            if st == 0:
                x, y, _ = P(m + s * 3.05, 0, .22)
                B.fiale(x, y, 10.9, .5, 6.6, ax=(0., 1.), blume=False)
        B.kreuzblume(P(m, 17.2, .2), 1.3)
        for d, z, h in ((0., 12.1, 2.7), (-2.05, 11.4, 2.2), (2.05, 11.4, 2.2)):
            klotz(B, P, m + d - .5, m + d + .5, z - .55, z, 0., .8, 'stein')
            x, y, _ = P(m + d, 0, .42)
            Barock.statue(B, x, y, z, h, 90, 'figur')
            strang(B, P, [(m + d - .6, z + h + .1), (m + d, z + h + 1.3), (m + d + .6, z + h + .1)][::-1], .2, .6)
        for d in (-1.05, 1.05):
            B.q([P(m + d - .4, 12.2, .2), P(m + d, 11.75, .2), P(m + d + .4, 12.2, .2), P(m + d + .4, 12.9, .2), P(m + d - .4, 12.9, .2)], 'wappen')
        for d in (-.62, .62):                                      # Adalbert und Sigismund im dritten Geschoss
            klotz(B, P, m + d - .4, m + d + .4, 19., 19.5, 0., .6, 'stein')
            x, y, _ = P(m + d, 0, .36)
            Barock.statue(B, x, y, 19.5, 2.5, 90, 'figur')
        for s in (-1, 1):
            u = m + s * 3.55
            B.q([P(u - .28, 12., .05), P(u + .28, 12., .05), P(u + .28, 12.9, .05), P(u - .28, 12.9, .05)], 'dunkel')
    elif st < 2:
        # Gedenktafel mit Stadtwappen zwischen Pfeilern
        klotz(B, P, m - 1.85, m - 1.25, 11.4, 17., 0., .22, 'stein', 'uh')
        klotz(B, P, m + 1.25, m + 1.85, 11.4, 17., 0., .22, 'stein', 'uh')
        B.q([P(m - 1.25, 11.6, .10), P(m + 1.25, 11.6, .10), P(m + 1.25, 14.2, .10), P(m - 1.25, 14.2, .10)], 'platte')
        n = 12 if st == 0 else 7
        B.q([P(m + 1.0 * math.cos(math.tau * i / n), 15.6 + 1.2 * math.sin(math.tau * i / n), .30) for i in range(n)], 'eckstein')
        if st == 0:
            B.q([P(m + x, 15.4 + z, .40) for x, z in ((-.5, .1), (0, -.7), (.5, .1), (.5, .75), (-.5, .75))], 'stein')
            for s in (-1, 1):
                B.q([P(m + s * .8 + .45 * math.cos(math.tau * i / 8), 15.4 + 1.0 * math.sin(math.tau * i / 8), .36) for i in range(8)], 'eckstein')


def massbogen(B, P, l, licht=()):
    """Drittes Geschoss: acht Felder zwischen Stäben, Kielbogen mit Kreuzblume, oben Dreipässe, unten Vierpassband. licht: Felder mit Fenster"""
    st = B.st
    w = l / 8
    for i in range(9):
        u = min(max(i * w, .1), l - .1)
        strang(B, P, [(u, C2 + .3), (u, C3 - .2)], .16, .20)
    if st == 1:
        strang(B, P, [(0, 19.35), (l, 19.35)], .2, .18, seiten=False)
    else:
        klotz(B, P, 0., l, 19.3, 19.5, 0., .26, 'stein', 'hs')
    for i in range(8):
        u = (i + .5) * w
        if i in licht:
            B.q([P(u - .40, 19.6, .06), P(u + .40, 19.6, .06), P(u + .40, 21.5, .06), P(u - .40, 21.5, .06)], 'scheibe')
        h = w / 2
        if st == 0:
            strang(B, P, [(u + h, 21.7), (u + h * .72, 22.35), (u, 23.)], .15, .18, seiten=False)
            strang(B, P, [(u, 23.), (u - h * .72, 22.35), (u - h, 21.7)], .15, .18, seiten=False)
            B.kreuzblume(P(u, 23., .12), 1.0)
            B.krabben(P(u + h * .8, 22.2, .12), P(u, 23.1, .12), (.6, .8), P, 2, .2)
            for s in (-1, 1):
                strang(B, P, [(u + h, 24.3), (u + h * .55, 24.75), (u, 24.95), (u - h * .55, 24.75), (u - h, 24.3)] if s > 0 else [(u + h * .5, 24.7), (u, 24.45), (u - h * .5, 24.7)], .11, .14, seiten=False)
            for x in (-1, 1):                                      # Vierpass: vier kleine Bogen
                strang(B, P, [(u + x * h * .9, C2 + .35), (u + x * h * .25, C2 + .8), (u + x * h * .9, C2 + 1.2)][::-x], .10, .14, seiten=False)
        else:
            strang(B, P, [(u + h, 21.7), (u, 23.2), (u - h, 21.7)], .2, .16, seiten=False)


def brueckenturm(lib, aus):
    lat, lon, nord = 50.0861704, 14.4136074, 15.
    M = Mal('old-town-bridge-tower', lib, aus, name='Altstädter Brückenturm', gross=2., atlas=(2048, 1024, 512))
    stoffe_gotik(M, {**SANDSTEIN, 'hell': .105, 'farbe': (1.12, 1., .78)})
    M.foto('quader', 'eu_prager', 9.6, einfarbig=True, **{**SANDSTEIN, 'hell': .150, 'farbe': (1.10, 1., .78), 'schmutz': .4, 'streifen': .3})
    M.foto('eckstein', 'eu_glatt', 4.8, einfarbig=True, **{**SANDSTEIN, 'hell': .06, 'farbe': (1.10, 1., .80)})
    stoffe_prag(M)
    M.farbton('figur', (.42, .36, .24), rau=.9, schmutz=.5, var=.15, streifen=.3, kante=.1, dichte=1.4)
    M.farbton('wappen', (.24, .13, .075), rau=.8, schmutz=.4, var=.3, streifen=.2, kante=0, dichte=1.)
    M.foto('putzgewoelbe', 'eu_glatt', 4.8, einfarbig=True, **{**SANDSTEIN, 'hell': .16, 'farbe': (1.12, 1., .78)})
    M.farbton('scheibe', (.09, .13, .17), rau=.25, schmutz=.1, var=.2, streifen=0, kante=0, dichte=1.)
    F = figurensatz(M, ('prophet', 'alter', 'frau'), 420)
    for st in (0, 1, 2):
        B = Gotik(M, 'bturm%d' % st, st)
        B.figuren, B.fz = list(F[st]), 0
        nr, st = st, 0 if st == 1 else st                          # die volle Form passt in die mittlere Stufe, nur die Figuren sind leichter
        B.st = st
        N, q = B.N, B.q
        r = [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)]
        torwand(B, r[1], r[2], True)
        torwand(B, r[3], r[0], False)
        for a, b in ((r[0], r[1]), (r[2], r[3])):
            P, l = B.lage(a, b), math.dist(a, b)
            for z0, z1 in ((-6., C1), (C1, C2), (C2, C3)):
                q([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], 'quader')
            if st < 2:
                massbogen(B, P, l, (2, 5))
                for u in (3.1, 7.8):                               # Rechteckfenster im zweiten Geschoss
                    q([P(u - .75, 11.6, .06), P(u + .75, 11.6, .06), P(u + .75, 13.9, .06), P(u - .75, 13.9, .06)], 'stein')
                    q([P(u - .52, 11.8, .10), P(u + .52, 11.8, .10), P(u + .52, 13.7, .10), P(u - .52, 13.7, .10)], 'dunkel')
        # Durchfahrt: Tonne mit Rippen
        wi, zk = 3.2, 3.9
        k = [(-wi, -6.)] + [(x, zk + y) for x, y in bogenlinie(wi, .70, (7, 4, 3)[st])]
        k += [(-x, y) for x, y in k[-2::-1]]
        x0 = HX - 1.15
        for (ya, za), (yb, zb) in zip(k, k[1:]):
            q([(-x0, ya, za), (x0, ya, za), (x0, yb, zb), (-x0, yb, zb)][::-1], 'quader' if za < 4. and zb < 4. else 'putzgewoelbe')
        # Gesimse, Zinnenbrüstung mit durchbrochenen Öffnungen und Deckplatte
        for z, v in ((C1, .32), (C2, .34), (C3, .36)):
            kranz(B, r, z, v, .55)
        o = [(x * (1 + .22 / HX), y * (1 + .22 / HY)) for x, y in r]
        i_ = [(x * (1 - .35 / HX), y * (1 - .35 / HY)) for x, y in r]
        for j in range(4):
            a, b, l = o[j], o[(j + 1) % 4], math.dist(o[j], o[(j + 1) % 4])
            f = [dict(u=l * t, z=C3 + 1., b=1.05, h=.95, bogen='recht', fuell=None, tief=.3) for t in (.20, .40, .60, .80)]
            N.wand(a, b, C3 + .1, C4 - .12, 'quader', f if st == 0 else ())
            a, b, d = i_[(j + 1) % 4], i_[j], math.dist(i_[j], i_[(j + 1) % 4])
            if st < 2:
                g = [dict(e, u=d - (e['u'] - (l - d) / 2)) for e in f][::-1]
                N.wand(a, b, C3 + .1, C4 - .12, 'quader', g if st == 0 else ())
            if st == 1:
                P = B.lage(o[j], o[(j + 1) % 4])
                for e in f:
                    q([P(e['u'] - .52, e['z'], .05), P(e['u'] + .52, e['z'], .05), P(e['u'] + .52, e['z'] + .95, .05), P(e['u'] - .52, e['z'] + .95, .05)], 'dunkel')
            a, b, c, e = o[j], o[(j + 1) % 4], i_[(j + 1) % 4], i_[j]
            q([(*a, C4 - .12), (*b, C4 - .12), (*b, C4), (*a, C4)], 'kupfer')
            q([(*a, C4), (*b, C4), (*c, C4), (*e, C4)], 'kupfer')
        N.flaeche([(*p, C3 + .15) for p in i_], 'platte')
        # vier Ecktürmchen mit schlanken Säulen, Schieferspitze, Kugel und Fahne
        for x, y in r:
            e = (x * 1.02, y * 1.02)
            if st == 0:
                N.dreh([(.22, C2 + .4), (.24, 21.4), (.55, 22.2), (.80, 22.5), (.80, 22.8)], 'stein', n=8, mitte=e, zu=False)
                for u, v in achteck(e, .66):
                    N.dreh([(.09, 22.8), (.09, 24.9)], 'stein', n=4, mitte=(u, v), zu=False)
                N.dreh([(.40, 22.8), (.40, 24.9)], 'eckstein', n=6, mitte=e, zu=False)
                N.dreh([(.62, 24.7), (.80, 25.1), (.92, 25.5), (.86, 25.7)], 'stein', n=8, mitte=e, zu=False)
                korb(B, e, 25.3, 25.7, 28.1, .84, 'quader', 'dunkel', 'stein')
            else:
                N.dreh([(.2, C2 + .4), (.75, 22.4), (.75, 28.1)] if st == 1 else [(.3, 21.), (.8, 23.), (.8, 28.)], 'stein', n=6 if st == 1 else 4, mitte=e, zu=False)
            spitze(B, e, 28.1, .95, 31.6, 33.1, 34.3, .22, 'fahne')
        # Keildach: schmale Schauseiten, First quer zur Straße, zwei Stangen mit Kugel und Sonnenscheibe
        zf = 39.
        u = [(-3.7, -1.95), (-1.9, -3.55), (1.9, -3.55), (3.7, -1.95), (3.7, 1.95), (1.9, 3.55), (-1.9, 3.55), (-3.7, 1.95)]
        zu = C3 + .9 if st < 2 else C4
        F0 = [(-.12, -1.75), (.12, -1.75), (.12, 1.75), (-.12, 1.75)]
        t = lambda i, j: (*u[i], zu) if j < 0 else (*F0[j], zf)
        for f in ((t(3, -1), t(4, -1), t(0, 2), t(0, 1)), (t(7, -1), t(0, -1), t(0, 0), t(0, 3)), (t(1, -1), t(2, -1), t(0, 1), t(0, 0)), (t(5, -1), t(6, -1), t(0, 3), t(0, 2)),
                  (t(0, -1), t(1, -1), t(0, 0)), (t(2, -1), t(3, -1), t(0, 1)), (t(4, -1), t(5, -1), t(0, 2)), (t(6, -1), t(7, -1), t(0, 3))):
            N.schraeg(list(f), 'schiefer')
        N.flaeche([(*p, zf) for p in F0], 'kupfer')
        if st < 2:
            for s in (-1, 1):                                      # Grate in Kupfer, Dachluke
                for i, j in ((3, 1), (4, 2), (7, 3), (0, 0)):
                    a, b = u[i], F0[j]
                    if (a[1] > 0) == (s > 0):
                        d = .07
                        x = d if a[0] > 0 else -d
                        f = [(a[0] + x, a[1] - d, zu), (a[0] + x, a[1] + d, zu), (b[0] + x, b[1] + d, zf), (b[0] + x, b[1] - d, zf)]
                        q(f if a[0] > 0 else f[::-1], 'kupfer')
                N.quader(s * 1.75 - .35, -.4, 33.6, s * 1.75 + .35, .4, 34.2, 'kupfer', ohne='u')
        for s in (-1, 1):
            c = (0., s * 1.75)
            N.dreh([(.12, zf), (.05, zf + 2.2)], 'kupfer', n=4 if st == 0 else 3, mitte=c, zu=False)
            N.dreh([(0, zf + 1.95), (.30, zf + 2.35), (0, zf + 2.8)] if st else [(0, zf + 1.9), (.26, zf + 2.1), (.33, zf + 2.4), (.24, zf + 2.75), (0, zf + 2.9)], 'gold', n=7 if st == 0 else 4, mitte=c, zu=False)
            N.quader(c[0] - .03, c[1] - .03, zf + 2.8, c[0] + .03, c[1] + .03, zf + 3.3, 'gold', ohne='u')
            if st < 2:
                m = 14 if st == 0 else 7
                for w in (1, -1):
                    f = [(c[0] + .05 * w, c[1] + (.42 if i % 2 else .30) * math.cos(math.tau * i / m), zf + 3.55 + (.42 if i % 2 else .30) * math.sin(math.tau * i / m)) for i in range(m)]
                    q(f if w > 0 else f[::-1], 'gold')
        # Treppenturm an der Südseite
        a, b = (-4.4, -HY - 2.35), (-1.5, -HY - 2.35)
        s_ = [(a[0], -HY), a, b, (b[0], -HY)]
        for p, w in zip(s_, s_[1:]):
            q([(*p, -8.), (*w, -8.), (*w, 23.2), (*p, 23.2)], 'quader')
            q([(*p, 23.2), (*w, 23.2), (*w, 25.7), (*p, 25.7)], 'schiefer')
            P, l = B.lage(p, w), math.dist(p, w)
            for z in range(3, 23, 3) if st == 0 else ():
                q([P(l / 2 - .16, z, .05), P(l / 2 + .16, z, .05), P(l / 2 + .16, z + 1., .05), P(l / 2 - .16, z + 1., .05)], 'dunkel')
        kranz(B, s_, 23.2, .22, .3, zu=False)
        kranz(B, s_, 25.7, .16, .2, 'kupfer', zu=False)
        g = [(s_[1][0] - .2, s_[1][1] - .2, 25.7), (s_[2][0] + .2, s_[2][1] - .2, 25.7), (s_[2][0] + .2, -HY, 25.7), (s_[1][0] - .2, -HY, 25.7)]
        c = ((a[0] + b[0]) / 2, -HY - 1.2)
        for j in range(4):
            N.schraeg([g[j], g[(j + 1) % 4], (*c, 32.2)], 'schiefer', kantig=True)
        spitze(B, c, 32., .16, 32.4, 33.8, 35., .24, 'fahne')
        stufe(M, nr, B.N, (.10, .5, 1.4))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q445762', name_lokal='Staroměstská mostecká věž', sicht=5000, hoehe=192., grund=[w(*p) for p in ((-6., -8.4), (6., -8.4), (6., 6.2), (-6., 6.2))])


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['tyn', 'brueckenturm']):
        globals()[w](a[0], a[1])
