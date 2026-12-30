# Wahrzeichen Xi'an: Glockenturm, Trommelturm, Südtor Yongningmen mit Hof und Pfeilturm, Stadtmauer (die Strecke läuft oben auf der Krone), Ehrentor und Schirmmauer der Großen Moschee.
# Grundrisse aus der Karte (OpenStreetMap), Höhen nach veröffentlichten Maßen und Fotos. Achsen: x Ost, y Nord, z oben, Meter. Bauteile in mark_teile_china.py
# Aufruf: blender -b --factory-startup -P mark_xian.py -- <Texturensammlung> <Ausgabeordner> [Funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import UNTEN, Gestellt, MalA, arbeite, bildfeld, feld, kanten, quaderz, rahmen, ring, saeule, welt  # noqa: E402
from mark_teile_china import achsen, chinadach, chinafarben, dougong, malbalken, torsockel, tuerfeld  # noqa: E402
from mark_china_tore import _rotlaterne, _saal  # noqa: E402

TAFEL = dict(wenwu=(0, 1, .75, 1), shengwen=(0, 1, .5, .75), zhonglou=(0, .5, .25, .5), yongning=(.5, 1, .25, .5))


def _farben(M, glasur=(.030, .075, .050), reihe=.34):
    """Grüngraue Glasur, roter Lack, blaugrauer Ziegel mit hellen Fugen"""
    chinafarben(M, mauer=(.30, .050, .036), rot=(.30, .034, .022), reihe=reihe, glasur=glasur, marmor=(.33, .33, .31))
    alt = dict(schmutz=.32, var=.11, streifen=.22, dreck=(.055, .053, .048))
    M.foto('ziegel_', 'asien_mauer', 3.1, einfarbig=True, hell=.150, farbe=(1.02, 1., .97), patina=.12, kante=.012, dichte=.55, **alt)
    M.foto('bogen', 'asien_mauer', 2.2, einfarbig=True, hell=.175, farbe=(1.02, 1., .96), patina=0., kante=.012, dichte=.7, **alt)
    M.foto('innen', 'asien_mauer', 3.1, einfarbig=True, hell=.115, farbe=(1.03, 1., .95), patina=0., kante=.01, dichte=.4, **alt)
    M.foto('pflaster', 'asien_mauerboden', 3.2, einfarbig=True, hell=.155, farbe=(1.03, 1., .95), patina=0., kante=0., dichte=.5, schmutz=.3, var=.10, streifen=0., dreck=(.05, .047, .04))
    M.farbton('laterne', (.52, .020, .012), rau=.6, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.8)


def _tafel(N, F, b, h, z, name, v=.25, neig=.35):
    """Namenstafel mit Rahmen, oben nach vorn geneigt"""
    x, y, nx, ny = F
    P = lambda u, w, zz: (x - ny * u + nx * w, y + nx * u + ny * w, zz)
    f = lambda d, bb, hh, mat, uv=None: N.flaeche([P(-bb / 2, v + d, z - hh / 2), P(bb / 2, v + d, z - hh / 2), P(bb / 2, v + d + neig, z + hh / 2), P(-bb / 2, v + d + neig, z + hh / 2)], mat, **({'uv': uv} if uv else {}))
    a, c, d, e = TAFEL[name]
    f(0, b, h, 'tafel', [(a, d), (c, d), (c, e), (a, e)])
    q = lambda s, t, w: P(s * b / 2, v + w + (neig if t > 0 else 0), z + t * h / 2)
    r = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for (s0, t0), (s1, t1) in zip(r, r[1:] + r[:1]):  # Rand nach hinten
        N.flaeche([q(s0, t0, -.2), q(s1, t1, -.2), q(s1, t1, 0), q(s0, t0, 0)][::-1], 'gold')


def _bruestung(N, a, b, z, st, hoch=1.05, dick=.42, zinnen=False, mat='ziegel_', aussen=.06):
    """Ziegelbrüstung auf der Krone, außen rechts der Laufrichtung; zinnen: 2 m hohe Zinnen mit Scharten"""
    F, L = rahmen(a, b)
    if not zinnen or st == 2:
        return quaderz(N, F, -L / 2, L / 2, -dick, aussen, z, z + (1.55 if zinnen else hoch), mat, 'u')
    quaderz(N, F, -L / 2, L / 2, -dick, aussen, z, z + 1.0, mat, 'u')
    n = max(1, round(L / 2.45))
    for i in range(n):
        u, w = -L / 2 + L * (i + .5) / n, L / n / 2 - .3
        quaderz(N, F, u - w, u + w, -dick, aussen, z + 1.0, z + 1.82, mat, 'uo')
        if st == 0:  # Dachform der Zinne
            x, y, nx, ny = F
            P = lambda q, v, zz: (x - ny * q + nx * v, y + nx * q + ny * v, zz)
            m = (aussen - dick) / 2
            o = [P(u - w, aussen, z + 1.82), P(u + w, aussen, z + 1.82), P(u + w, m, z + 2.0), P(u - w, m, z + 2.0), P(u + w, -dick, z + 1.82), P(u - w, -dick, z + 1.82)]
            N.flaeche([o[0], o[1], o[2], o[3]], mat), N.flaeche([o[4], o[5], o[3], o[2]], mat)
            N.flaeche([o[1], o[4], o[2]], mat), N.flaeche([o[5], o[0], o[3]], mat)
        else:
            quaderz(N, F, u - w, u + w, -dick, aussen, z + 1.82, z + 1.86, mat, 'uvhlr')


def _geschoss(N, st, fx, fy, gang, z, hs, r, balken, dh, aus, ueber, dach, sp=.72, rund=(12, 6), **kw):
    """Ein Geschoss mit offenem Umgang ringsum und umlaufendem Schleppdach. fx, fy: Jochbreiten samt Umgang; dach: (Tiefe, Anstieg). Gibt die Höhe zurück, auf der das Dach oben endet"""
    xs, ys = achsen(fx), achsen(fy)
    X, Y = xs[-1], ys[-1]
    zb, zd = z + hs, z + hs + balken
    if st < 2:
        rand = [(x, s * Y) for x in xs for s in (-1, 1)] + [(s * X, y) for y in ys[1:-1] for s in (-1, 1)]
        for x, y in rand:
            saeule(N, x, y, z, zd, r, st, fuss=None, stein='marmor', n=rund[st])
    ix, iy = [x for x in xs if abs(x) < X - gang + .05], [y for y in ys if abs(y) < Y - gang + .05]
    xi, yi = ix[-1], iy[-1]
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(ix, ix[1:])):
            A, B = ((a, -yi), (b, -yi)) if s < 0 else ((b, yi), (a, yi))
            tuerfeld(N, A, B, z, zd, st, 'fenster' if i in (0, len(ix) - 2) and len(ix) > 4 else 'tuer')
        for a, b in zip(iy, iy[1:]):
            A, B = ((s * xi, a), (s * xi, b)) if s > 0 else ((s * xi, b), (s * xi, a))
            tuerfeld(N, A, B, z, zd, st, 'tuer' if abs(a + b) < .1 else 'fenster')
    N.flaeche([(-X, Y, zd - .1), (X, Y, zd - .1), (X, -Y, zd - .1), (-X, -Y, zd - .1)], 'gruen')
    for s in (0, 2):
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            A, B = ((a, -Y), (b, -Y)) if s == 0 else ((b, Y), (a, Y))
            malbalken(N, A, B, zb, balken, st, i % 2, vor=r * .75, d=r * 1.5)
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(ys, ys[1:])):
            A, B = ((s * X, a), (s * X, b)) if s > 0 else ((s * X, b), (s * X, a))
            malbalken(N, A, B, zb, balken, st, i % 2, vor=r * .75, d=r * 1.5)
    dougong(N, X + .1, Y + .1, zd, dh, aus, st, sp, False)
    zt = zd + dh * .55
    chinadach(N, st, X + ueber, Y + ueber, zt, dach[1], 'rock', tief=dach[0] + ueber, ue=ueber, hohl=.30, auf=.75, lauf=4., weit=.30, dick=.15, kopf=0, maru=st == 0, first=dict(zahl=3, tier=.34, gb=.30, gh=.32, hb=.36, hh=.55), **kw)
    return zt + dach[1]


def _altan(N, st, X, Y, z, h=1.0):
    """Umlaufender Altan des Obergeschosses mit rotem Holzgeländer"""
    N.quader(-X, -Y, z - .75, X, Y, z, 'rot', ohne='u')
    for a, b in kanten(ring(X - .12, Y - .12)):
        F, L = rahmen(a, b)
        if st == 2:
            quaderz(N, F, -L / 2, L / 2, -.05, .05, z, z + h * .9, 'rot', 'u')
            continue
        for za, zb in ((h * .86, h), (h * .46, h * .54), (h * .06, h * .14)):
            quaderz(N, F, -L / 2, L / 2, -.05, .05, z + za, z + zb, 'rot', 'lr')
        n = round(L / (1.5 if st == 0 else 3.))
        for i in range(n + 1):
            u = -L / 2 + L * i / n
            quaderz(N, F, u - .07, u + .07, -.07, .07, z, z + h * 1.12, 'rot', 'u')


# ---------- Glockenturm ----------
def _tor_zu(N, F, w, hs, st, mat='lack'):
    """Bogenblende mit geschlossenem Tor, knapp vor der Mauer"""
    x, y, nx, ny = F
    n = (12, 6, 3)[st]
    P = lambda u, v, z: (x - ny * u + nx * v, y + nx * u + ny * v, z)
    bo = lambda r: [(r, 0.), *[(r * math.cos(math.pi * k / n), hs - w + r * math.sin(math.pi * k / n)) for k in range(n + 1)], (-r, 0.)]
    a, b = bo(w), bo(w + .45)
    N.flaeche([P(u, .03, z) for u, z in a], mat)
    for i in range(len(a) - 1):
        N.flaeche([P(*q) for q in ((a[i][0], .14, a[i][1]), (b[i][0], .14, b[i][1]), (b[i + 1][0], .14, b[i + 1][1]), (a[i + 1][0], .14, a[i + 1][1]))], 'bogen')
        N.flaeche([P(*q) for q in ((b[i][0], .14, b[i][1]), (b[i][0], -.6, b[i][1]), (b[i + 1][0], -.6, b[i + 1][1]), (b[i + 1][0], .14, b[i + 1][1]))], 'bogen')
        N.flaeche([P(*q) for q in ((a[i][0], .03, a[i][1]), (a[i][0], .14, a[i][1]), (a[i + 1][0], .14, a[i + 1][1]), (a[i + 1][0], .03, a[i + 1][1]))], 'bogen')
    if st == 0:
        for k in range(-3, 4):
            for j in range(1, 7):
                u, z = k * w / 4., j * (hs - w * .6) / 7
                if k:
                    N.dreh([(.10, 0.), (.06, .06), (0., .08)], 'gold', n=5) if False else quaderz(N, (x, y, nx, ny), u - .05, u + .05, .03, .09, z - .05, z + .05, 'gold', 'h')


def _glocke(M, st):
    N = M.netz('glocke%d' % st)
    H, X, B = 8.6, 17.75, .85
    torsockel(N, st, X, X, H, B, [(0., 3., 6.)], mat='ziegel_', fuss=0, innen='innen', rahmen_='bogen')
    for s in (-1, 1):
        _tor_zu(N, (s * (X + B * .72), 0., s, 0.), 3., 6., st)
    for a, b in kanten(ring(X, X)):
        F, L = rahmen(a, b)
        for v, z0, z1 in ((.10, H - .75, H - .60), (.2, H - .60, H - .3)) if st < 2 else ((.15, H - .7, H - .3),):  # Ziegelgesims
            quaderz(N, F, -L / 2 - v, L / 2 + v, -.3, v, z0, z1, 'bogen', 'h')
        _bruestung(N, a, b, H, st)
    z = H + .5
    N.quader(-11.6, -11.6, H, 11.6, 11.6, z, 'marmor', ohne='u')
    fx = [2.4, 4.5, 5.4, 4.5, 2.4]
    z1 = _geschoss(N, st, fx, fx, 2.4, z, 4.1, .30, .85, .75, .95, 2.2, (2.0, 1.55))
    _altan(N, st, 8.55, 8.55, z1 + .35)
    zo = _saal(N, st, [1.6, 3.7, 4.6, 3.7, 1.6], 7.6, 1.6, z1 + .4, 3.5, .26, balken=.75, dh=.7, aus=.9, ueber=2.1, unten=(1.7, 1.35), art='zelt', gangseite=1.6, wandseite='tuer', kopf=0, sp=.68, nasen=False, maru=st == 0, rund=(10, 5),
               oben=dict(x=5.9, y=5.9, h=.75, hoch=6.4, ueber=2.1, balken=.65, dh=.7), first=dict(zahl=5, tier=.36, gb=.34, gh=.38, hb=.4, hh=.7))
    zk = zo + .7 * .55 + 6.4
    N.dreh([(1.05, zk - .55), (.95, zk + .1), (.55, zk + .45), (.62, zk + .8), (1.08, zk + 1.5), (1.0, zk + 2.2), (.45, zk + 2.8), (.22, zk + 3.2), (0., zk + 3.9)] if st == 0 else [(1., zk - .5), (.55, zk + .45), (1.05, zk + 1.6), (.4, zk + 2.9), (0., zk + 3.9)], 'gold', n=(16, 8, 5)[st])
    if st < 2:
        _tafel(N, (0., 6.15, 0., 1.), 2.6, 1.3, zo - 1.0, 'zhonglou')
        _tafel(N, (0., -6.15, 0., -1.), 2.6, 1.3, zo - 1.0, 'zhonglou')
        N.quader(X + B, 11., UNTEN, X + B + 2.6, X + B, 3., 'ziegel_', ohne='uw')  # Treppenhaus an der Nordostecke
        N.quader(X + B - .1, 10.8, 3., X + B + 2.8, X + B + .2, 3.25, 'bogen', ohne='')
    return N


GLOCKE = (34.261012, 108.942342, 0.)


def glocke(lib, aus):
    M = MalA('bell-tower-of-xi-an', lib, aus, name='Glockenturm', gross=2.5, atlas=(2048, 1024, 512))
    _farben(M)
    M.foto('tafel', 'asien_xian', 1., rau=.6, bild=True, schmutz=.08, var=.03, streifen=.04, patina=0, kante=0, dichte=.6)
    for st in (0, 1, 2):
        M.stufe(st, _glocke(M, st), kaefig=(.08, .35, .9)[st])
    w = welt(*GLOCKE)
    M.fertig(*GLOCKE, name_lokal='西安钟楼', deckt=['bell-tower-of-xi-an'], sicht=4000, hoehe=409.6, eben=dict(ring=[w(x, y) for x, y in ring(26., 26.)], hoehe=409.6, rand=2., saum=16.), grund=[w(45. * math.cos(a * math.pi / 8), 45. * math.sin(a * math.pi / 8)) for a in range(16)])  # ganze Verkehrsinsel: keine Bäume vor dem Turm


# ---------- Trommelturm ----------
def _trommel(N, x, y, z, r, l, st):
    """Liegende Trommel, Fell nach außen (±y): roter Bauch, helles Fell, auf einem Bock"""
    n = (12, 7)[st]
    p = [(-l / 2, r * .82), (-l * .2, r), (l * .2, r), (l / 2, r * .82)] if st == 0 else [(-l / 2, r * .85), (0, r), (l / 2, r * .85)]
    P = lambda t, q, k: (x + q * math.cos(2 * math.pi * k / n), y + t, z + r + .55 + q * math.sin(2 * math.pi * k / n))
    for (t0, q0), (t1, q1) in zip(p, p[1:]):
        for k in range(n):
            N.flaeche([P(t0, q0, k + 1), P(t0, q0, k), P(t1, q1, k), P(t1, q1, k + 1)], 'rot')
    N.flaeche([P(p[0][0], p[0][1], k) for k in range(n)][::-1], 'papier')
    N.flaeche([P(p[-1][0], p[-1][1], k) for k in range(n)], 'papier')
    N.quader(x - r * .7, y - l * .3, z, x + r * .7, y + l * .3, z + .75, 'rot', ohne='u')


def _trommelturm(M, st):
    N = M.netz('trommel%d' % st)
    H, X, Y, B = 7.8, 25.2, 17.3, .8
    torsockel(N, st, X, Y, H, B, [(0., 3., 6.)], mat='ziegel_', fuss=0, innen='innen', rahmen_='bogen')
    for a, b in kanten(ring(X, Y)):
        F, L = rahmen(a, b)
        for v, z0, z1 in ((.10, H - .75, H - .60), (.2, H - .60, H - .3)) if st < 2 else ((.15, H - .7, H - .3),):
            quaderz(N, F, -L / 2 - v, L / 2 + v, -.3, v, z0, z1, 'bogen', 'h')
        _bruestung(N, a, b, H, st)
    z = H + .45
    N.quader(-21.4, -11.9, H, 21.4, 11.9, z, 'marmor', ohne='u')
    fx, fy = [2.5, 4.7, 4.9, 4.9, 5.2, 4.9, 4.9, 4.7, 2.5], [2.5, 4.9, 5.4, 4.9, 2.5]
    z1 = _geschoss(N, st, fx, fy, 2.5, z, 4.0, .30, .85, .75, .95, 2.2, (2.0, 1.5), sp=.78)
    _altan(N, st, 18.2, 8.75, z1 + .3)
    gx = [1.7, 4.7, 4.9, 4.9, 5.2 - .3, 4.9, 4.9, 4.7, 1.7]
    gx = [q * 34.9 / sum(gx) for q in gx]
    zo = _saal(N, st, gx, 7.9, 1.9, z1 + .35, 3.4, .26, balken=.75, dh=.7, aus=.9, ueber=2.1, unten=(1.8, 1.4), gangseite=gx[0], wandseite='tuer', kopf=1.9, dg=3.2, sp=.78, nasen=False, maru=st == 0, rund=(10, 5),
               oben=dict(x=15.2, y=5.9, h=.7, hoch=5.7, ueber=2.1, balken=.65, dh=.7), first=dict(zahl=5, tier=.36, gb=.30, gh=.36, hb=.45, hh=.85))
    if st < 2:
        for s, name in ((-1, 'wenwu'), (1, 'shengwen')):
            _tafel(N, (0., s * 6.15, 0., s), 6.4, 1.65, zo - 1.15, name)
        for i in range(-7, 8):
            if abs(i) > 0:
                for s in (-1, 1):
                    _trommel(N, i * 2.55, s * 13.6, H, .72, 1.15, st)
    return N


TROMMEL = (34.26176, 108.938842, 0.)


def trommel(lib, aus):
    M = MalA('drum-tower-of-xi-an', lib, aus, name='Trommelturm', gross=2.5, atlas=(2048, 1024, 512))
    _farben(M, glasur=(.046, .074, .056))
    M.foto('tafel', 'asien_xian', 1., rau=.6, bild=True, schmutz=.08, var=.03, streifen=.04, patina=0, kante=0, dichte=.6)
    M.farbton('papier', (.55, .47, .34), rau=.8, schmutz=.25, var=.08, streifen=0, kante=0, dichte=.8)
    for st in (0, 1, 2):
        M.stufe(st, _trommelturm(M, st), kaefig=(.08, .35, .9)[st])
    w = welt(*TROMMEL)
    M.fertig(*TROMMEL, name_lokal='西安鼓楼', deckt=['drum-tower-of-xi-an'], sicht=4000, front=180., hoehe=412.6, eben=dict(ring=[w(x, y) for x, y in ring(28., 20.5)], hoehe=412.6, rand=2., saum=14.), enge=[{'a': [0, -18.5], 'b': [0, 18.5], 'frei': 2.6, 'hoch': 5.2}], grund=[w(x, y) for x, y in ring(26.4, 18.5)])


# ---------- Stadtmauer ----------
HM, S0, N0, LAUF, BOE = 12., 30.3, 43.7, 36.6, 1.3  # Höhe der Krone, Süd- und Nordkante oben (y ab Punkt Yongningmen), Lauflinie, Böschung je Seite
STUECK, GRUNDH = 143.25, 409.
YONGNING = (34.2531, 108.94232)


def _wandfeld(N, a, b, h, st, mat='ziegel_', boe=BOE, e0=0., e1=0.):
    """Geböschte Ziegelwand außen rechts von a -> b (Oberkante), mit Sockel unter dem Boden"""
    F, L = rahmen(a, b)
    x, y, nx, ny = F
    P = lambda u, v, z: (x - ny * u + nx * v, y + nx * u + ny * v, z)
    pl = N.mal.plan((nx, ny, 0))
    N.flaeche([P(-L / 2 - e0, boe, UNTEN), P(L / 2 + e1, boe, UNTEN), P(L / 2 + e1, boe, 0.), P(-L / 2 - e0, boe, 0.)], mat, plan=pl)
    N.flaeche([P(-L / 2 - e0, boe, 0.), P(L / 2 + e1, boe, 0.), P(L / 2, 0., h), P(-L / 2, 0., h)], mat, plan=pl)
    if st == 0:  # Traufband unter der Brüstung
        quaderz(N, F, -L / 2, L / 2, -.05, .12, h - .32, h - .12, 'bogen', 'hlr')


def _lampe(N, x, y, z, st):
    """Mast mit zwei roten Laternen, wie sie auf der ganzen Krone stehen"""
    N.quader(x - .05, y - .05, z, x + .05, y + .05, z + 3.6, 'dunkel', ohne='u')
    N.quader(x - .75, y - .03, z + 3.3, x + .75, y + .03, z + 3.38, 'dunkel')
    for s in (-1, 1):
        _rotlaterne(N, x + s * .65, y, z + 2.45, .30, .62, st)


def _mauerstueck(M, st):
    """Ein Stück Mauer mit einer Bastion nach Süden, Ursprung in der Mitte auf Höhe der Lauflinie"""
    N = M.netz('mauer%d' % st)
    G = Gestellt(N, 0., -LAUF)
    h = STUECK / 2
    t = (8, 3, 1)[st]
    xs = [-h, -12., 12., h]
    teile = lambda a, b: [(a + (b - a) * i / t, a + (b - a) * (i + 1) / t) for i in range(t)] if b - a > 30 else [(a, b)]
    for a, b in teile(-h, -12.) + teile(12., h):
        _wandfeld(G, (a, S0), (b, S0), HM, st)
        _bruestung(G, (a, S0), (b, S0), HM, st, zinnen=True)
    for a, b in teile(-h, -12.) + [(-12., 12.)] + teile(12., h):
        _wandfeld(G, (b, N0), (a, N0), HM, st)
        _bruestung(G, (b, N0), (a, N0), HM, st, hoch=.85)
    B = 18.7  # Vorderkante der Bastion
    for a, b, e0, e1 in (((-12., S0), (-12., B), 0., 1.), ((-12., B), (12., B), 1., 1.), ((12., B), (12., S0), 1., 0.)):
        _wandfeld(G, a, b, HM, st, boe=1.0, e0=e0, e1=e1)
        _bruestung(G, a, b, HM, st, zinnen=True)
    G.flaeche([(-h, S0, HM), (h, S0, HM), (h, N0, HM), (-h, N0, HM)], 'pflaster')
    G.flaeche([(-12., B, HM), (12., B, HM), (12., S0, HM), (-12., S0, HM)], 'pflaster')
    if st < 2:
        for k in range(-2, 3):  # Regenrinnen aus hellem Stein an der Stadtseite
            x = k * 28.6 + 9.
            G.flaeche([(x + .35, N0 + BOE + .12, UNTEN), (x - .35, N0 + BOE + .12, UNTEN), (x - .35, N0 + .10, HM - .5), (x + .35, N0 + .10, HM - .5)], 'marmor')
            for s in (-1, 1):
                q = [(x + s * .35, N0 + BOE + .12, UNTEN), (x + s * .35, N0 + BOE - .1, UNTEN), (x + s * .35, N0 - .1, HM - .5), (x + s * .35, N0 + .10, HM - .5)]
                G.flaeche(q[::-1] if s > 0 else q, 'marmor')
        for k in range(-3, 3):
            _lampe(G, (k + .5) * STUECK / 6, S0 + .75, HM, st)
    return N


def mauer(lib, aus):
    M = MalA('xi-an-city-wall', lib, aus, name='Stadtmauer von Xi’an', gross=2.5, atlas=(2048, 1024, 512))
    _farben(M)
    for st in (0, 1, 2):
        M.stufe(st, _mauerstueck(M, st), kaefig=(.08, .4, .8)[st])
    w0 = welt(*YONGNING, 0.)
    h = STUECK / 2

    def ort(cx, lauf):
        lon, lat = w0(cx, LAUF)
        w = welt(lat, lon, 0.)
        um = [w(x, y) for x, y in ((-h, -8.2), (-13.2, -8.2), (-13.2, -19.2), (13.2, -19.2), (13.2, -8.2), (h, -8.2), (h, 8.6), (-h, 8.6))]
        return lat, lon, dict(grund=um, hoehe=GRUNDH, eben=dict(ring=[w(x, y) for x, y in ((-h, -10.), (h, -10.), (h, 10.), (-h, 10.))], hoehe=GRUNDH, rand=1., saum=14.),
                              bahn=dict(linie=[[*w(-h, 0.), GRUNDH + HM], [*w(h, 0.), GRUNDH + HM]], breite=3.2, anlauf=20) if lauf else None)
    ost = [159.4 + STUECK * i for i in range(4)]
    west = [-150.5 - STUECK * i for i in range(3)]
    la, lo, e = ort(ost[0], True)
    auch = []
    for i, cx in enumerate(ost[1:] + west):
        a, o, f = ort(cx, cx > 0)
        auch.append({'id': 'xi-an-city-wall-%d' % (i + 2), 'lat': a, 'lon': o, 'nord': 0., **f})
    M.fertig(la, lo, 0., name_lokal='西安城墙', sicht=3000, auch=auch, **{k: v for k, v in e.items() if v is not None})


# ---------- Südtor ----------
WEG = [(88., 36.6), (69.9, 36.6), (43.2, 33.3), (23., 28.8), (4.5, 28.9), (1.8, 37.7)]  # Lauflinie der Karte
XO, XU = 78., 36.  # Treppe: obere und untere Kante
yweg = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(WEG[:4], WEG[1:4]) if b[0] <= x <= a[0])
zweg = lambda x: HM * max(0., min(1., (x - XU) / (XO - XU)))
FREI = 2.1


def _suedtor(M, st):
    """Mauer zwischen den Flügeln mit Durchfahrt, Torturm obenauf und der Treppe, über die die Strecke von der Krone in den Torhof kommt"""
    N = M.netz('suedtor%d' % st)
    xw, xo, xt, yn = -78.8, 87.8, 24., 54.  # Enden, halbe Breite der Turmplattform, ihre Nordkante
    tx, tw, th = 1.8, 3.0, 6.4
    nb = (12, 6, 4)[st]
    # Südseite: links bis zum Tor, Bogen, dann bis zur Mündung der Treppe
    pl = N.mal.plan((0, -1, 0))
    f = lambda q: N.flaeche(q, 'ziegel_', plan=pl)
    ys = lambda z: S0 - BOE * .75 * (1 - max(z, 0) / HM)
    for a, b in ((xw, tx - tw), (tx + tw, 20.)):
        n = max(1, round((b - a) / 26)) if st == 0 else 1
        for i in range(n):
            u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            for za, zb in ((UNTEN, 0.), (0., HM)):
                f([(u, ys(za), za), (v, ys(za), za), (v, ys(zb), zb), (u, ys(zb), zb)])
    bo = [(tx - tw * math.cos(math.pi * k / nb), th - tw + tw * math.sin(math.pi * k / nb)) for k in range(nb + 1)]
    for (xa, za), (xb, zb) in zip([(tx - tw, 0.)] + bo, bo + [(tx + tw, 0.)]):
        if xb > xa + 1e-6:
            f([(xa, ys(za), za), (xb, ys(zb), zb), (xb, S0, HM), (xa, S0, HM)])
            N.flaeche([(xb, yn + .9, zb), (xa, yn + .9, za), (xa, yn, HM), (xb, yn, HM)], 'ziegel_', plan=N.mal.plan((0, 1, 0)))
    um = [(tx - tw, UNTEN)] + bo + [(tx + tw, UNTEN)]
    for (xa, za), (xb, zb) in zip(um, um[1:]):
        N.flaeche([(xa, ys(za), za), (xb, ys(zb), zb), (xb, yn + .9, zb), (xa, yn + .9, za)][::-1], 'innen')
    if st < 2:  # Bogenkranz auf beiden Seiten
        kr = [(tx - tw, 0.)] + bo + [(tx + tw, 0.)]
        gr = [(tx + (x - tx) * 1.17, z if z <= th - tw else th - tw + (z - th + tw) * 1.17) for x, z in kr]
        for i in range(len(kr) - 1):
            (a, za), (b, zb), (c, zc), (d, zd) = kr[i], kr[i + 1], gr[i + 1], gr[i]
            N.flaeche([(a, ys(za) - .08, za), (b, ys(zb) - .08, zb), (c, ys(zc) - .08, zc), (d, ys(zd) - .08, zd)], 'bogen')
            N.flaeche([(d, ys(zd) - .08, zd), (c, ys(zc) - .08, zc), (c, ys(zc) + .1, zc), (d, ys(zd) + .1, zd)], 'bogen')
            N.flaeche([(b, yn + .98, zb), (a, yn + .98, za), (d, yn + .98, zd), (c, yn + .98, zc)], 'bogen')
        _tafel(N, (tx, S0 - .42, 0., -1.), 3.6, 1.15, 8.6, 'yongning', v=.12, neig=-.1)
        _tafel(N, (tx, yn + .3, 0., 1.), 3.6, 1.15, 8.6, 'yongning', v=.12, neig=-.1)
    N.flaeche([(20., ys(0), UNTEN), (20., S0, UNTEN), (20., S0, HM), (20., ys(0), 0.)], 'ziegel_', plan=N.mal.plan((1, 0, 0)))
    # Nordseite samt Plattform und den beiden Pferderampen
    for a, b in (((xo, N0), (62., N0)), ((-62., N0), (xw, N0))):
        _wandfeld(N, a, b, HM, st)
    for s in (-1, 1):  # Rampen fallen von der Plattform nach außen
        x0, x1 = s * xt, s * 62.
        yk = N0 + 5.6
        a, b = (x0, yk), (x1, yk)
        q = [(x0, yk, HM), (x1, yk, .1), (x1, N0, .1), (x0, N0, HM)]
        N.flaeche(q if s < 0 else q[::-1], 'pflaster') if s > 0 else N.flaeche(q[::-1] if q[0][0] > q[1][0] else q, 'pflaster')
        q = [(x0, yk, UNTEN), (x1, yk, UNTEN), (x1, yk, .1), (x0, yk, HM)]
        N.flaeche(q[::-1] if s > 0 else q, 'ziegel_', plan=N.mal.plan((0, 1, 0)))
        q = [(x0, N0, .1), (x1, N0, .1), (x1, N0, HM), (x0, N0, HM)]
        N.flaeche(q[::-1] if s > 0 else q, 'ziegel_', plan=N.mal.plan((0, 1, 0)))
        k = (8, 3, 1)[st]
        for i in range(k):  # Rampenbrüstung in Stufen
            u0, u1 = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k
            zz = HM + (.1 - HM) * i / k
            N.quader(min(u0, u1), yk - .4, max(-.5, zz - 12. / k), max(u0, u1), yk + .05, zz + .95, 'ziegel_', ohne='u')
        # Stirn der Plattform über der Rampe und Rest bis zur Nordkante
        q = [(x0, yk, UNTEN), (x0, yn + .9, UNTEN), (x0, yn, HM), (x0, yk, HM)]
        N.flaeche(q if s > 0 else q[::-1], 'ziegel_', plan=N.mal.plan((s, 0, 0)))
        a, b = sorted((x0, tx + s * tw))
        for za, zb in ((UNTEN, 0.), (0., HM)):
            r = lambda z: yn + .9 * (1 - max(z, 0) / HM)
            N.flaeche([(b, r(za), za), (a, r(za), za), (a, r(zb), zb), (b, r(zb), zb)], 'ziegel_', plan=N.mal.plan((0, 1, 0)))
        _bruestung(N, *(((x0, yk), (x0, yn)) if s > 0 else ((x0, yn), (x0, yk))), HM, st, hoch=.9)
    _bruestung(N, (xt, yn), (-xt, yn), HM, st, hoch=.9)
    for a, b in (((xo, N0), (62., N0)), ((62., N0), (xt, N0)), ((-xt, N0), (-62., N0)), ((-62., N0), (xw, N0))):
        _bruestung(N, a, b, HM, st, hoch=.9)
    # Krone, um den Treppenschacht herum
    xs = sorted({20., 23., 30., XU, 43.2, 52., 61., 69.9, XO})
    N.flaeche([(xw, S0, HM), (20., S0, HM), (20., N0, HM), (xw, N0, HM)], 'pflaster')
    N.flaeche([(XO, S0, HM), (xo, S0, HM), (xo, N0, HM), (XO, N0, HM)], 'pflaster')
    N.flaeche([(-xt, N0, HM), (xt, N0, HM), (xt, yn, HM), (-xt, yn, HM)], 'pflaster')
    no = lambda x: max(S0, yweg(max(x, 23.)) + FREI) if x > 20.1 else S0
    su = lambda x: yweg(x) - FREI
    spitze = 37.2  # hier endet die Zunge zwischen Schacht und Hof
    for a, b in zip(xs, xs[1:]):
        N.flaeche([(a, no(a), HM), (b, no(b), HM), (b, N0, HM), (a, N0, HM)], 'pflaster')
        N.flaeche([(b, no(b), UNTEN), (a, no(a), UNTEN), (a, no(a), HM), (b, no(b), HM)][::-1], 'ziegel_', plan=N.mal.plan((.14, -1, 0)))
        _bruestung(N, (a, no(a)), (b, no(b)), HM, st, hoch=.9)
        if b > spitze:
            a_ = max(a, spitze)
            N.flaeche([(a_, S0, HM), (b, S0, HM), (b, su(b), HM), (a_, su(a_), HM)], 'pflaster')
            N.flaeche([(a_, su(a_), UNTEN), (b, su(b), UNTEN), (b, su(b), HM), (a_, su(a_), HM)], 'ziegel_', plan=N.mal.plan((-.14, 1, 0)))
            for za, zb in ((UNTEN, 0.), (0., HM)):
                f([(a_, S0, za), (b, S0, za), (b, S0, zb), (a_, S0, zb)])
            _bruestung(N, (b, su(b)), (a_, su(a_)), HM, st, hoch=.9)
    N.flaeche([(spitze, su(spitze), UNTEN), (spitze, S0, UNTEN), (spitze, S0, HM), (spitze, su(spitze), HM)], 'bogen')
    for za, zb in ((UNTEN, 0.), (0., HM)):
        f([(XO, S0, za), (xo, S0, za), (xo, S0, zb), (XO, S0, zb)])
    N.flaeche([(XO, no(XO), 0.), (XO, su(XO), 0.), (XO, su(XO), HM), (XO, no(XO), HM)], 'ziegel_') if False else None
    for a, b in ((xw, -36.), (37.4, xo)):
        for i in range((4, 2, 1)[st]):
            k = (4, 2, 1)[st]
            _bruestung(N, (a + (b - a) * i / k, S0), (a + (b - a) * (i + 1) / k, S0), HM, st, zinnen=True)
    _bruestung(N, (-36., S0), (20., S0), HM, st, hoch=.9)
    # Stufen
    m = (72, 12, 1)[st]
    for i in range(m):
        x0, x1 = XU + (XO - XU) * i / m, XU + (XO - XU) * (i + 1) / m
        z0, z1 = zweg(x0), zweg(x1)
        P = lambda x, z: [(x, su(x) - .05, z), (x, no(x) + .05, z)]
        (a, b), (c, d) = P(x0, z1), P(x1, z1)
        if st == 0:
            (e, g) = P(x0, z0)
            N.flaeche([e, a, b, g], 'bogen', plan=N.mal.pl((-1, 0, 0), 'stufe'))
            N.flaeche([a, c, d, b], 'pflaster')
        else:
            (e, g) = P(x0, z0)
            N.flaeche([e, c, d, g], 'pflaster')
    if st < 2:
        for x in (-70., -58., -46., -34., 84.):
            _lampe(N, x, S0 + .8, HM, st)
    # Torturm: zwei Geschosse, dreifache Traufe, Fußwalmdach
    G = Gestellt(N, 0., 42.8)
    G.quader(-20.6, -9.6, HM, 20.6, 9.6, HM + .45, 'marmor', ohne='u')
    fx, fy = [2.3, 4.6, 4.8, 4.8, 5.2, 4.8, 4.8, 4.6, 2.3], [2.3, 4.0, 4.4, 4.0, 2.3]
    z1 = _geschoss(G, st, fx, fy, 2.3, HM + .45, 4.3, .30, .85, .75, .95, 2.1, (2.0, 1.5), sp=.80)
    _altan(G, st, 17.6, 7.2, z1 + .3)
    gx = [1.7, 4.5, 4.7, 4.7, 5.0, 4.7, 4.7, 4.5, 1.7]
    gx = [q * 33.6 / sum(gx) for q in gx]
    _saal(G, st, gx, 6.5, 1.6, z1 + .35, 3.5, .26, balken=.75, dh=.7, aus=.9, ueber=2.0, unten=(1.7, 1.35), gangseite=gx[0], wandseite='tuer', kopf=1.9, dg=2.9, sp=.80, nasen=False, maru=st == 0, rund=(10, 5),
          oben=dict(x=14.8, y=4.7, h=.7, hoch=5.0, ueber=2.0, balken=.65, dh=.7), first=dict(zahl=5, tier=.36, gb=.30, gh=.36, hb=.45, hh=.85))
    return N


def suedtor(lib, aus):
    M = MalA('yongningmen', lib, aus, name='Südtor Yongningmen', gross=2.5, atlas=(2048, 1024, 512))
    _farben(M, glasur=(.075, .080, .078))
    M.foto('tafel', 'asien_xian', 1., rau=.6, bild=True, schmutz=.08, var=.03, streifen=.04, patina=0, kante=0, dichte=.6)
    for st in (0, 1, 2):
        M.stufe(st, _suedtor(M, st), kaefig=(.08, .4, .9)[st])
    w = welt(*YONGNING, 0.)
    li = [[*w(x, y), round(GRUNDH + z, 2)] for x, y, z in ((87.8, 36.6, HM), (XO, 36.6, HM), (69.9, 36.6, zweg(69.9)), (43.2, 33.3, zweg(43.2)), (XU, yweg(XU), .06), (23., 28.8, .06))]
    M.fertig(*YONGNING, 0., name_lokal='永宁门', deckt=['yongningmen'], sicht=4000, front=180., hoehe=GRUNDH,
             eben=dict(ring=[w(x, y) for x, y in ((-80., -46.), (88., -46.), (88., 58.), (-80., 58.))], hoehe=GRUNDH, rand=1., saum=14.),
             enge=[{'a': [XO, 36.6], 'b': [43.2, 33.3], 'frei': 1.9}, {'a': [43.2, 33.3], 'b': [30., 30.4], 'frei': 1.9}, {'a': [1.8, 29.], 'b': [1.8, 55.], 'frei': 2.6, 'hoch': 5.6}],
             bahn=dict(linie=li, breite=2.6, anlauf=6),
             grund=[w(x, y) for x, y in ((-78.8, 29.), (87.8, 29.), (87.8, 45.2), (62., 45.2), (62., 50.), (24.5, 50.), (24.5, 55.), (-24.5, 55.), (-24.5, 50.), (-62., 50.), (-62., 45.2), (-78.8, 45.2))])


def _pfeilturm(M, st):
    """Torhof südlich des Tors: hohe Mauern ringsum und darauf der Pfeilturm mit vier Reihen Schießscharten nach außen, zur Stadt hin offen gebaut mit Säulengang"""
    N = M.netz('pfeil%d' % st)
    t = (3, 2, 1)[st]
    XI, XA, YI, YA = 36.4, 48.8, -20.3, -41.2  # Innen- und Außenkanten oben
    def lauf(p, q, mat='ziegel_', **kw):
        for i in range(t):
            a, b = [tuple(p[j] + (q[j] - p[j]) * k / t for j in (0, 1)) for k in (i, i + 1)]
            _wandfeld(N, a, b, HM, st, e0=BOE if a == (XA, YA) else 0., e1=BOE if b == (-XA, YA) else 0.)
            _bruestung(N, a, b, HM, st, **kw)
    tw, th, nb = 3., 6.4, (10, 5, 3)[st]
    bo = [(-tw * math.cos(math.pi * k / nb), th - tw + tw * math.sin(math.pi * k / nb)) for k in range(nb + 1)]
    for y, s in ((YA, -1), (YI, 1)):
        yy = lambda z: y + s * BOE * (1 - max(z, 0) / HM)
        pl = N.mal.plan((0, s, 0))
        F = lambda q: N.flaeche(q if s < 0 else q[::-1], 'ziegel_', plan=pl)
        X = XA if s < 0 else XI
        for a, b in ((-X, -tw), (tw, X)):
            for za, zb in ((UNTEN, 0.), (0., HM)):
                k = lambda x, z_: x + math.copysign(BOE * (1 - max(z_, 0.) / HM), x) if abs(x) > XI + 1 else x  # Außenecken mit der Böschung
                F([(k(a, za), yy(za), za), (k(b, za), yy(za), za), (k(b, zb), yy(zb), zb), (k(a, zb), yy(zb), zb)])
        for (xa, za), (xb, zb) in zip(bo, bo[1:]):
            F([(xa, yy(za), za), (xb, yy(zb), zb), (xb, y, HM), (xa, y, HM)])
        if st < 2:
            kr = [(-tw, 0.)] + bo + [(tw, 0.)]
            for i in range(len(kr) - 1):
                (a, za), (b, zb) = kr[i], kr[i + 1]
                g = lambda x, z: (x * 1.17, z if z <= th - tw else th - tw + (z - th + tw) * 1.17)
                (d, zd), (c, zc) = g(a, za), g(b, zb)
                q = [(a, yy(za) + s * .08, za), (b, yy(zb) + s * .08, zb), (c, yy(zc) + s * .08, zc), (d, yy(zd) + s * .08, zd)]
                N.flaeche(q if s < 0 else q[::-1], 'bogen')
    um = [(-tw, UNTEN)] + bo + [(tw, UNTEN)]
    for (xa, za), (xb, zb) in zip(um, um[1:]):
        ya = lambda z: BOE * (1 - max(z, 0) / HM)
        N.flaeche([(xa, YA - ya(za), za), (xb, YA - ya(zb), zb), (xb, YI + ya(zb), zb), (xa, YI + ya(za), za)][::-1], 'innen')
    for i in range(2 * t):
        a, b = [-XA + 2 * XA * k / (2 * t) for k in (i, i + 1)]
        _bruestung(N, (a, YA), (b, YA), HM, st, zinnen=True)
    _bruestung(N, (XI, YI), (-XI, YI), HM, st, hoch=.9)
    lauf((XA, YA), (XA, 29.), zinnen=True)
    lauf((-XA, 29.), (-XA, YA), zinnen=True)
    lauf((XI, 29.), (XI, YI), hoch=.9)
    lauf((-XI, YI), (-XI, 29.), hoch=.9)
    N.flaeche([(-XA, YA, HM), (XA, YA, HM), (XA, YI, HM), (-XA, YI, HM)], 'pflaster')
    for s in (-1, 1):
        a, b = sorted((s * XI, s * XA))
        N.flaeche([(a, YI, HM), (b, YI, HM), (b, 30., HM), (a, 30., HM)], 'pflaster')
    # Turm
    G = Gestellt(N, 0., (YA + YI) / 2)
    X, Y, z, h = 21.2, 5.6, HM, 11.2
    G.quader(-X - .5, -Y - .5, z, X + .5, Y + .5, z + .5, 'marmor', ohne='u')
    for i, (a, b) in enumerate(kanten(ring(X, Y))):
        F, L = rahmen(a, b)
        G.flaeche([(*a, z + .5), (*b, z + .5), (*b, z + h), (*a, z + h)], 'ziegel_', plan=G.mal.plan((F[2], F[3], 0)))
        n = 12 if i % 2 == 0 else 3
        if st < 2 and i != 2:
            for r in range(4):
                for k in range(n):
                    u, zz = -L / 2 + L * (k + .5) / n, z + 1.7 + r * 2.35
                    quaderz(G, F, u - .48, u + .48, -.02, .05, zz, zz + 1.25, 'rot', 'h')
                    if st == 0:
                        quaderz(G, F, u - .6, u + .6, -.02, .10, zz - .14, zz, 'bogen', 'h'), quaderz(G, F, u - .6, u + .6, -.02, .10, zz + 1.25, zz + 1.39, 'bogen', 'h')
    xs = achsen([4.6] * 9)
    for a, b in zip(xs, xs[1:]):  # Stadtseite: Säulen, Türen, bemalte Balken
        tuerfeld(G, (b, Y), (a, Y), z + .5, z + 5., st, 'tuer', vor=.06)
        malbalken(G, (b, Y), (a, Y), z + 4.6, .8, st, vor=.35, d=.3)
        tuerfeld(G, (b, Y), (a, Y), z + 6.2, z + 10., st, 'fenster', vor=.06)
    if st < 2:
        for x in xs[1:-1]:
            saeule(G, x, Y + .25, z + .5, z + h, .26, st, fuss=None, stein='marmor', n=(8, 5)[st])
    dougong(G, X + .05, Y + .05, z + h, .7, .85, st, .8, False)
    chinadach(G, st, X + 2., Y + 2., z + h + .4, 1.3, 'rock', tief=3.5, ue=2., hohl=.30, auf=.7, lauf=4., weit=.3, dick=.15, kopf=0, maru=st == 0, first=dict(zahl=3, tier=.34, gb=.30, gh=.32, hb=.36, hh=.55))
    zz = z + h + 1.7
    G.quader(-X + 1.6, -Y + 1.4, zz - 1., X - 1.6, Y - 1.4, zz + .9, 'rot', ohne='uo')
    dougong(G, X - 1.5, Y - 1.3, zz + .9, .65, .85, st, .8, False)
    chinadach(G, st, X + .5, Y + .7, zz + 1.25, 4.4, 'irimoya', ue=2., dg=2.6, ein=.8, hohl=.34, auf=.75, lauf=4.5, weit=.3, dick=.15, kopf=1.8, maru=st == 0, first=dict(zahl=5, tier=.34, gb=.30, gh=.34, hb=.42, hh=.8))
    return N


def pfeilturm(lib, aus):
    M = MalA('yongningmen-jianlou', lib, aus, name='Südtor, Torhof und Pfeilturm', gross=2.5, atlas=(2048, 1024, 512))
    _farben(M, glasur=(.075, .080, .078))
    for st in (0, 1, 2):
        M.stufe(st, _pfeilturm(M, st), kaefig=(.08, .4, .9)[st])
    w = welt(*YONGNING, 0.)
    M.fertig(*YONGNING, 0., name_lokal='永宁门箭楼', sicht=3000, hoehe=GRUNDH, grund=[w(x, y) for x, y in ((-50.2, -42.6), (50.2, -42.6), (50.2, 29.), (35.2, 29.), (35.2, -19.), (-35.2, -19.), (-35.2, 29.), (-50.2, 29.))])


# ---------- Große Moschee ----------
MOSCHEE = (34.263332, 108.93773)  # Mitte des Vorhofs zwischen Schirmmauer und Holztor


def _dachmauer(N, a, b, z0, h, st, d=.45, mat='ziegel_', ue=.35):
    """Ziegelmauer mit kleinem Satteldach"""
    F, L = rahmen(a, b)
    x, y, nx, ny = F
    P = lambda u, v, z: (x - ny * u + nx * v, y + nx * u + ny * v, z)
    quaderz(N, F, -L / 2, L / 2, -d / 2, d / 2, z0, h, mat, 'uo')
    if st == 0:
        quaderz(N, F, -L / 2 - .05, L / 2 + .05, -d / 2 - .1, d / 2 + .1, h - .22, h, 'bogen', '')
    for s in (-1, 1):
        q = [P(-L / 2 - .1, s * (d / 2 + ue), h), P(L / 2 + .1, s * (d / 2 + ue), h), P(L / 2 + .1, 0, h + (d / 2 + ue) * .62), P(-L / 2 - .1, 0, h + (d / 2 + ue) * .62)]
        N.schraeg(q if s > 0 else q[::-1], 'ziegel')
        q = [P(-L / 2 - .1, s * (d / 2 + ue), h - .02), P(L / 2 + .1, s * (d / 2 + ue), h - .02), P(L / 2 + .1, 0, h - .02), P(-L / 2 - .1, 0, h - .02)]
        N.flaeche(q[::-1] if s > 0 else q, 'bogen')
    for s in (-1, 1):  # Giebel
        q = [P(s * L / 2, -d / 2 - ue + .1, h), P(s * L / 2, d / 2 + ue - .1, h), P(s * L / 2, 0, h + (d / 2 + ue) * .60)]
        N.flaeche(q if s < 0 else q[::-1], 'bogen')
    quaderz(N, F, -L / 2 - .1, L / 2 + .1, -.13, .13, h + (d / 2 + ue) * .62 - .05, h + (d / 2 + ue) * .62 + .22, 'rand', 'u')


def _moschee(M, st):
    """Vorhof im Osten: Schirmmauer an der Gasse, rote Außenmauern, das Holztor mit drei Durchgängen und die Fünf-Joch-Halle dahinter"""
    N = M.netz('moschee%d' % st)
    # Schirmmauer (17,5 m lang) mit drei Ziegelreliefs
    X = 8.2  # westlich der Gasse: Die Strecke läuft außen daran vorbei (x = 10,3 bis 12)
    _dachmauer(N, (X, -8.75), (X, 8.75), UNTEN, 6.3, st, d=1.1, ue=.45)
    if st < 2:
        for y in (-5.6, 0., 5.6):
            for s in (-1, 1):
                F = (X + s * .55, y, s, 0.)
                quaderz(N, F, -1.7, 1.7, 0., .12, 1.5, 4.9, 'bogen', 'h'), quaderz(N, F, -1.35, 1.35, .0, .17, 1.85, 4.55, 'marmor', 'h')
                if st == 0:
                    for k in range(8):  # Blütenrosette
                        a = k * math.pi / 4
                        quaderz(N, (F[0], y + .62 * math.cos(a), s, 0.), -.2, .2, .15, .25, 3.2 + .62 * math.sin(a) - .2, 3.2 + .62 * math.sin(a) + .2, 'marmor', 'h')
                    quaderz(N, F, -.34, .34, .15, .28, 2.86, 3.54, 'marmor', 'h')
        for y in (-8.4, 8.4):
            N.quader(X - .63, y - .35, UNTEN, X + .63, y + .35, 6.2, 'bogen', ohne='uo')
    # Hofmauern
    for s in (-1, 1):
        _dachmauer(N, (X + .2, s * 9.2), (X + .2, s * 23.5), UNTEN, 3.6, st, mat='mauer') if s > 0 else _dachmauer(N, (X + .2, -23.5), (X + .2, -9.2), UNTEN, 3.6, st, mat='mauer')
        a, b = (X, s * 23.5), (-44., s * 23.5)
        _dachmauer(N, *((a, b) if s > 0 else (b, a)), UNTEN, 3.6, st, mat='mauer')
    # Holztor: vier Pfosten, drei gestufte Dächer mit weit ausladenden Konsolen, First in y-Richtung
    G = Gestellt(N, 0., 1.0, 90.)
    r = .30
    xs = (-6.6, -2.6, 2.6, 6.6)
    for x in xs:
        saeule(G, x, 0., 0., 7.2 if abs(x) < 3 else 5.2, r, min(st, 1), fuss=None, stein='marmor', n=(12, 6, 4)[st])
        for s in (-1, 1):  # Schrägstreben und Steinfüße
            G.quader(x - .42, s * 1.0 - .42, UNTEN, x + .42, s * 1.0 + .42, .55, 'marmor', ohne='u') if st < 2 else None
            if st < 2:
                P = lambda dx, yy, zz: (x + dx, yy, zz)
                q = [(-.09, s * 1.9, .1), (.09, s * 1.9, .1), (.09, s * .15, 4.4), (-.09, s * .15, 4.4)]
                G.flaeche([P(*k) for k in (q if s < 0 else q[::-1])], 'lack')
                G.flaeche([(x + .09, yy, zz) for yy, zz in ((s * 1.9, .1), (s * 1.65, .1), (s * .15, 3.8), (s * .15, 4.4))][::(-1 if s < 0 else 1)], 'lack')
                G.flaeche([(x - .09, yy, zz) for yy, zz in ((s * 1.9, .1), (s * 1.65, .1), (s * .15, 3.8), (s * .15, 4.4))][::(1 if s < 0 else -1)], 'lack')
    for (a, b), z, hoch in (((-6.6, -2.6), 4.3, 1.5), ((-2.6, 2.6), 6.0, 1.9), ((2.6, 6.6), 4.3, 1.5)):
        m, w = (a + b) / 2, (b - a) / 2
        for s in (-1, 1):
            A, B = ((a, 0.), (b, 0.)) if s < 0 else ((b, 0.), (a, 0.))
            malbalken(G, A, B, z, .75, st, 0, vor=.2, d=.2)
        D = Gestellt(G, m, 0.)
        dougong(D, w + (.25 if abs(m) < 1 else .0), .25, z + .75, 1.05, 1.25, min(st, 1) if st < 2 else 2, .55, st == 0)
        chinadach(D, st, w + (1.55 if abs(m) < 1 else 1.0), 2.05, z + 1.55, hoch, 'irimoya', ue=1.2, dg=.95, ein=.35, hohl=.36, auf=.65, lauf=1.8, weit=.2, dick=.12, kopf=.85, maru=False, relief=False, first=dict(zahl=3, tier=.2, gb=.2, gh=.22, hb=.24, hh=.42))
    if st < 2:
        _tafel(N, (.35, 1.0, 1., 0.), 2.2, .55, 5.55, 'wenwu', v=.1, neig=.12) if False else None
    # Fünf-Joch-Halle (Westseite des Vorhofs)
    G = Gestellt(N, -28., 1.0, 90.)
    G.quader(-9., -3.8, UNTEN, 9., 3.8, .5, 'marmor', ohne='u')
    xs = achsen([3.3, 3.4, 3.6, 3.4, 3.3])
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        for s in (-1, 1):
            A, B = ((a, s * 2.6), (b, s * 2.6)) if s < 0 else ((b, s * 2.6), (a, s * 2.6))
            tuerfeld(G, A, B, .5, 3.9, st, 'offen' if i == 2 else 'tuer' if i in (1, 3) else 'fenster')
            malbalken(G, A, B, 3.4, .5, st, i % 2, vor=.12, d=.2)
            if i != 2:  # Rückseite der Türen, durch das offene Mitteljoch zu sehen
                G.flaeche([(B[0], s * 2.5, .5), (A[0], s * 2.5, .5), (A[0], s * 2.5, 3.9), (B[0], s * 2.5, 3.9)], 'lack')
    for s in (-1, 1):
        q = [(s * 8.5, -s * 2.6, .5), (s * 8.5, s * 2.6, .5), (s * 8.5, s * 2.6, 3.9), (s * 8.5, 0., 6.2), (s * 8.5, -s * 2.6, 3.9)]
        G.flaeche(q, 'ziegel_', plan=G.mal.plan((s, 0, 0)))
    dougong(G, 8.5, 2.7, 3.9, .5, .55, st, .7, False)
    D = chinadach(G, st, 9.3, 3.9, 4.25, 2.7, 'kirizuma', maru=False, kopf=0, ue=1.2, ein=.3, hohl=.3, auf=.25, weit=0., dick=.12)
    zf = D.P(0, 0., D.D, .02)[2]
    D.grat([(-9.3, 0., zf), (9.3, 0., zf)], .32, .5)
    return N


def moschee(lib, aus):
    M = MalA('great-mosque-of-xi-an', lib, aus, name='Große Moschee von Xi’an, Vorhof', gross=2., atlas=(2048, 1024, 512))
    _farben(M, glasur=(.035, .110, .120), reihe=.26)
    for st in (0, 1, 2):
        M.stufe(st, _moschee(M, st), kaefig=(.06, .25, .6)[st])
    w = welt(*MOSCHEE, 0.)
    M.fertig(*MOSCHEE, 0., name_lokal='化觉巷清真大寺', deckt=['great-mosque-of-xi-an'], sicht=900, front=90., hoehe=409.05, **(lambda r: dict(grund=r(9.1), eben=dict(ring=r(12.8), hoehe=409.05, rand=1., saum=6.)))(lambda k: [w(x, y) for x, y in ((-44.5, -24.2), (k, -24.2), (k, 24.2), (-44.5, 24.2))]))


ALLE = dict(glocke=glocke, trommel=trommel, mauer=mauer, suedtor=suedtor, pfeilturm=pfeilturm, moschee=moschee)
if __name__ == '__main__':
    arbeite(ALLE, argumente())
