# Wahrzeichen Petra: das Schatzhaus (Chasnat al-Firaun), 25 m breit und 39 m hoch, samt der Felsnische, aus der es gehauen ist, und dem Überhang darüber.
# Maße: Breite und Höhe nach Wikipedia, Teilung aus zwei Fotos (Wikimedia Commons, nur zum Vergleich). y zeigt nach vorn auf den Platz (Ostnordost), Boden z 0.
# Aufruf: blender -b --factory-startup -P mark_petra.py -- <Sammlung> <Ausgabeordner> [Namen ...]
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark_ruine as U  # noqa: E402
from mark import Mal, argumente  # noqa: E402
from mark_bau import Figuren, Reliefs, gebaelk, saeule, welt  # noqa: E402
from typ_kirchen import Bau  # noqa: E402

LAT, LON, NORD = 30.322076, 35.451525, 69.
Z1, H1 = 1.2, 12.6      # Säulen unten: Fuß und Höhe
ZG, HG = 13.8, 2.5      # Gebälk unten
ZA, ZO = 16.3, 20.9     # Attika, Boden des Obergeschosses
H2, HG2 = 8.2, 2.1      # Säulen und Gebälk oben
ZE = ZO + H2 + HG2      # Oberkante des oberen Gebälks
RUND = (0., -1.4)       # Mitte des Rundtempels


def stoffe(M):
    dreck = (.12, .07, .052)

    def band(k, c):  # Farbbänder des Sandsteins: dunkelrot, blass, dazwischen der Grundton; dazu dunkler Wüstenlack in senkrechten Streifen
        lage = dict(sx=.05, sz=.05, sy=1.)
        c = k.mix(k.mal(k.spanne(k.rauschen(.42, 4, versatz=3.1, **lage), .50, .66, 0, 1, weich=True), .62), c, (.215, .088, .060))
        c = k.mix(k.mal(k.spanne(k.rauschen(.7, 3, versatz=9.4, **lage), .54, .70, 0, 1, weich=True), .5), c, (.46, .315, .245))
        # Vom Platz aus rechts (x < 0) frisch und rosa, links grauschwarzer Wüstenlack, oben über dem Überhang beides in Bahnen
        rechts = k.spanne(k.plus(k.x, k.mal(k.rauschen(.16, 3, versatz=4.1), 7.)), -9., -14., 0, .5, weich=True)
        c = k.mix(rechts, c, (.355, .165, .125))
        c = k.mix(k.mal(k.spanne(k.rauschen(.22, 4, versatz=5.7, sx=1., sz=1., sy=.12), .54, .72, 0, 1, weich=True), .55), c, (.105, .078, .072))
        links = k.spanne(k.plus(k.x, k.mal(k.rauschen(.12, 4, versatz=7.7, sx=1., sz=1., sy=.45), 8.)), 13.5, 18.5, 0, .82, weich=True)
        hoch = k.mal(k.spanne(k.y, 36., 44., 0, .72, weich=True), k.spanne(k.rauschen(.3, 4, versatz=2.9, sx=1., sz=1., sy=.10), .40, .60, .25, 1, weich=True))
        return k.mix(k.math('MAXIMUM', links, hoch), c, k.mix(k.rauschen(.5, 4, versatz=1.3, sy=.3), (.105, .092, .088), (.215, .175, .160)))

    def zart(k, c):  # Fassade: unten stumpf rosa, die Attika rötlich, oben warm und heller; darin die Schichten des Sandsteins, an den Säulen der dunkle Wasserrand
        lage = dict(sx=.06, sz=.06, sy=1.)
        welle = k.plus(k.y, k.mal(k.rauschen(.25, 3, versatz=8.3), 1.6))
        c = k.mix(k.spanne(welle, 17.5, 14., 0, .62, weich=True), c, (.27, .175, .150))
        c = k.mix(k.math('MULTIPLY', k.spanne(welle, 15.6, 16.8, 0, 1, weich=True), k.spanne(welle, 21.6, 20.4, 0, .60, weich=True)), c, (.34, .165, .128))
        c = k.mix(k.mal(k.spanne(k.rauschen(.55, 4, versatz=1.7, **lage), .50, .66, 0, 1, weich=True), .46), c, (.29, .125, .092))
        c = k.mix(k.mal(k.spanne(k.rauschen(.9, 3, versatz=6.2, **lage), .55, .72, 0, 1, weich=True), .42), c, (.52, .37, .275))
        c = k.mix(k.mal(k.spanne(k.rauschen(2.6, 3, versatz=2.4, sx=.09, sz=.09, sy=1.), .54, .68, 0, 1, weich=True), .30), c, (.24, .12, .095))
        return k.mix(k.math('MULTIPLY', k.spanne(welle, 4.0, 4.7, 0, 1, weich=True), k.spanne(welle, 6.6, 5.3, 0, .34, weich=True)), c, (.105, .070, .058))
    # 28.12.: im Weltbild (Schlucht, Schatten) Farbton 19 statt 8 bis 12 der Fotos, die Felswand daneben 12 bis 14: röter gestellt, vorher (1.74, 1, .74) und (1.58, 1, .72); mit (1.86, 1, .80) kam erst 18 heraus (die Farbe wirkt nach der Gammakurve nur halb so stark), daher (2.0, 1, .86)
    M.foto('stein', 'Rock019', 3.6, einfarbig=True, streu=True, hell=.335, farbe=(2.0, 1., .86), rau=1.3, var=.10, schmutz=.34, dreck=dreck, streifen=.34, kante=.02, mehr=zart)
    M.foto('fels', 'cliff_side', 7., einfarbig=True, streu=True, hell=.265, farbe=(1.52, 1., .84), rau=1.2, var=.14, schmutz=.22, dreck=dreck, streifen=.25, kante=0, mehr=band, dichte=.8)
    M.foto('hell', 'Rock019', 4.5, einfarbig=True, streu=True, hell=.43, farbe=(1.84, 1., .84), rau=1.3, var=.10, schmutz=.2, dreck=dreck, streifen=.3, kante=.02, mehr=zart)
    M.farbton('dunkel', (.018, .012, .010), rau=.95)


def klumpen(N, x, y, z, r, n):
    """Verwitterte Figur: ein unrunder Brocken"""
    m = N.marke()
    N.dreh([(.02, -r * .7)] + [(r * math.cos(w), r * .8 * math.sin(w)) for w in (-.6, 0., .55, 1.05)] + [(.02, r * .8)], 'stein', n=n * 2, zu=False)
    for i in range(m, len(N.v)):
        a, b, c = N.v[i]
        f = 1. + .22 * math.sin(a * 3.1 + x) * math.cos(b * 2.7 + z) + .14 * math.sin(c * 4.3 + x * 2.)
        N.v[i] = (x + a * f * 1.05, y + b * f * .85, z + c * f)


def brocken(N, kugeln, h, fein=False, saat=0):
    """Bis zur Unkenntlichkeit verwitterte Figurengruppe: verschmolzene Kugeln (x, y, z, r) als eine Haut"""
    K = np.array(kugeln, np.float32)
    lo, hi = (K[:, :3] - K[:, 3:]).min(0) - 2 * h, (K[:, :3] + K[:, 3:]).max(0) + 2 * h
    X, Y, Z = np.meshgrid(*(np.arange(a, b + h, h, dtype=np.float32) for a, b in zip(lo, hi)), indexing='ij')
    D = np.full(X.shape, -9., np.float32)
    for x, y, z, r in K:
        D = -U.rundmin(-D, np.sqrt((X - x) ** 2 + ((Y - y) * 1.25) ** 2 + (Z - z) ** 2) - r, .45)
    D += .16 * U.rausch(X / .9, Y / .9, Z / .8, 71 + saat) + (.09 * U.fbm(X / .5, Y / .5, Z / .22, 72 + saat, 3) if fein else 0.)
    p, v = U.haut(D, tuple(float(q) for q in lo), h)
    for f in v:
        N.flaeche([tuple(float(q) for q in p[i]) for i in f], 'stein')


def verwittert(N, st, fein=False):
    """Reiter mit Pferd zwischen den äußeren Säulen, darüber die Amazonen: von beiden sind nur rundliche Reste übrig"""
    if st == 2:
        return
    h = .11 if fein else (.26, .5)[st]
    for s in (-1, 1):
        x = s * 8.9
        brocken(N, [(x - .85, 1.55, 6.4, .80), (x - 1.0, 1.55, 7.5, .46), (x + .7, 1.6, 6.3, .95), (x + .35, 1.55, 7.7, .48), (x - .1, 1.5, 5.3, .8), (x + 1.15, 1.5, 5.4, .6), (x - .1, 1.4, 6.3, .95), (x - 1.05, 1.5, 5.2, .5), (x - .9, 1.45, 4.4, .36), (x + .55, 1.45, 4.4, .40), (x + 1.2, 1.45, 4.5, .32)], h, fein, 3 + s)
        brocken(N, [(q[0] - s * .7, *q[1:]) for q in ((x, .42, ZO + 3.8, .85), (x - .1, .40, ZO + 2.95, .72), (x + .1 * s, .42, ZO + 4.9, .42), (x - .95, .36, ZO + 4.0, .52), (x + 1.0, .36, ZO + 4.2, .50), (x - 1.3, .32, ZO + 4.5, .32), (x + 1.35, .32, ZO + 4.6, .30), (x + .5, .36, ZO + 2.5, .42), (x - .5, .36, ZO + 2.4, .42))], h, fein, 9 + s)
        if st == 0:  # ausgewaschene Bänke unter den Reitern
            for z, t, b in ((2.0, .75, 1.75), (2.75, .5, 1.6), (3.55, .7, 1.7)):
                N.quader(x - b, 1.35, z, x + b, 1.35 + t, z + .42, 'stein', ohne='s')


# ---------- Fels: Nische mit Überhang ----------
def felsfeld(h, fein=True):
    """Dichtefeld des Felsens. fein=False: nur die großen Flächen und Absätze, daraus entsteht das sichtbare Netz; kleine Bänke, Löcher und Grus kommen über das Urbild in die Lichtkarte"""
    x, y, z = (np.arange(a, b + h, h, dtype=np.float32) for a, b in ((-21.8, 21.8), (-12.4, 11.), (-2.6, 60.)))
    X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
    ax = np.abs(X)
    grob = U.fbm(X / 13., .3, Z / 17., 5, 3)
    vorn = 6.4 + .10 * X - .075 * Z + 1.7 * grob + 1.2 * np.maximum(0., U.rausch(X / 6.5, 2.2, Z / 26., 21)) - 1.3 * np.exp(-((ax - 17.3) / .55) ** 2)
    oben = 53.5 + 3.4 * U.rausch(X / 13., Y / 13., 0., 8) - .9 * np.maximum(0., Y) - .02 * X * X
    D = U.rundmin(U.rundmin(vorn - Y, oben - Z, 5.), 20.6 + .5 * U.rausch(3., Y / 6., Z / 9., 12) - ax, 3.)
    D = np.minimum(D, Y + 11.5)
    # Decke der Nische: gebrochener, flacher Bogen; seitlich reicht sie weniger hoch
    decke = 42.6 - .020 * X * X + 1.3 * U.rausch(X / 3.4, Y / 5., 1., 31) + .5 * U.rausch(X / 1.3, Y / 2., 4., 32)
    rand = 13.1 + .035 * np.maximum(0., 20. - Z) + .25 * U.rausch(2., Y / 4., Z / 6., 33)
    a = np.minimum(np.minimum(rand - ax, Y - .35 - .12 * U.rausch(X / 2., 0., Z / 2., 35)), decke - Z)
    b = np.minimum(np.minimum(11.35 - ax, Y + 4.), np.minimum(Z - 18., decke - Z))
    c = np.minimum(np.minimum(6.7 - ax, Y + 5.3), 13.7 - Z)
    D = np.minimum(D, -np.maximum(np.maximum(a, b), c))
    # Verwitterung in Bänken, in der glatt gehauenen Nische kaum
    nah = np.abs(D) < 1.4
    px, py, pz = X[nah], Y[nah], Z[nah]
    zahm = np.clip(np.maximum(np.abs(px) - 12.6, np.maximum(py - 1.2, pz - 41.)) / 1.5, .10, 1.)
    absatz = np.maximum(0., U.rausch(px / 15., py / 15., pz / 4.2 + .5 * U.rausch(px / 12., py / 12., 0., 41), 45))
    D[nah] -= zahm * .9 * absatz
    if not fein:
        return D, (x[0], y[0], z[0])
    bank = np.maximum(0., U.fbm(px / 10., py / 10., pz / 1.15 + .6 * U.rausch(px / 8., py / 8., pz / 5., 41), 42, 3))
    grus = U.fbm(px / 3.2, py / 3.2, pz / 2.6, 43, 3)
    loch = np.maximum(0., U.rausch(px / 1.5, py / 1.5, pz / .8, 44) - .42)
    D[nah] -= zahm * (.42 * bank + .26 * np.maximum(0., grus + .1) + .5 * loch)
    # Reihen kleiner Trittlöcher beiderseits der Fassade
    if h < .3:
        for s in (-1, 1):
            for q in (0, 1):
                for i in range(16):
                    x0, z0 = s * (12.0 + .72 * q), 17.5 + i * .98
                    g = tuple(slice(max(0, int((a - o) / h)), int((b - o) / h) + 2) for a, b, o in ((x0 - .6, x0 + .6, x[0]), (-1., 1.6, y[0]), (z0 - .6, z0 + .6, z[0])))
                    D[g] = np.minimum(D[g], -np.minimum(np.minimum(.18 - np.abs(X[g] - x0), .20 - np.abs(Z[g] - z0)), Y[g] + .3))
    return D, (x[0], y[0], z[0])


def fels(M, h, fein=True):
    if getattr(M, 'probe', False):  # Formansicht ohne Blender: grobe Haut
        return felsfeld(1.1, fein)
    D, u = felsfeld(h, fein)
    ob = U.objekt(*U.ohne_boden(*U.haut(D, u, h), -1.6), name='fels' if fein else 'felsgrob')
    M.material(ob, 'fels')
    return ob


# ---------- Fassade ----------
def kapitell(N, x, y, z, r):
    """Nur fürs Urbild: zwei Reihen Blätter und vier Eckranken rund um den Kelch"""
    for k, (n, z0, h, a) in enumerate(((8, z, 1.0, 1.0), (8, z + .75 * r, 1.05, 1.06))):
        for i in range(n):
            w = 2 * math.pi * (i + .5 * k) / n
            c, s = math.cos(w), math.sin(w)
            P = lambda q, v, t: (x + c * r * a * t - s * q, y + s * r * a * t + c * q, z0 + v * r)
            b = .30 * r
            m = [(b, 0., .92), (b * 1.1, .5 * h, 1.02), (b * .8, .85 * h, 1.18), (b * .25, .98 * h, 1.34)]
            for (b0, v0, t0), (b1, v1, t1) in zip(m, m[1:]):
                N.flaeche([P(-b0, v0, t0), P(0, v0, t0 + .10), P(0, v1, t1 + .10), P(-b1, v1, t1)], 'stein')
                N.flaeche([P(0, v0, t0 + .10), P(b0, v0, t0), P(b1, v1, t1), P(0, v1, t1 + .10)], 'stein')
    for i in range(4):
        w = math.pi * (.25 + .5 * i)
        N.quader(x + math.cos(w) * r * 1.42 - .16 * r, y + math.sin(w) * r * 1.42 - .16 * r, z + 1.62 * r, x + math.cos(w) * r * 1.42 + .16 * r, y + math.sin(w) * r * 1.42 + .16 * r, z + 2.0 * r, 'stein')


def halbgiebel(B, s):
    """Gesprengter Giebel über einem Seitenbau: außen niedrig, zur Mitte hin hoch und senkrecht abgeschnitten"""
    N, xa, xi, y, z, h = B.N, 10.9, 5.45, 1.0, ZE, 2.75
    f = lambda pts, mat='stein': N.flaeche([(s * p[0], p[1], p[2]) for p in (pts if s > 0 else pts[::-1])], mat)
    k = h / (xa - xi)
    f([(xa, y, z), (xi, y, z), (xi, y, z + h)])                                        # Giebelfeld
    f([(xi, y, z), (xi, -4., z), (xi, -4., z + h), (xi, y, z + h)])                    # Schnittfläche zur Mitte
    f([(xa, -4., z), (xa, y, z), (xi, y, z + h), (xi, -4., z + h)])                    # Dach
    if B.st == 2:
        return
    e, d = .62, .42
    a0, a1 = (xa + e, z - e * k), (xi - .12, z + h + .12 * k)
    f([(a0[0], y + e, a0[1]), (a1[0], y + e, a1[1]), (a1[0], y + e, a1[1] + d), (a0[0], y + e, a0[1] + d)])     # Stirn des Schräggesimses
    f([(a0[0], y, a0[1]), (a1[0], y, a1[1]), (a1[0], y + e, a1[1]), (a0[0], y + e, a0[1])])                    # Untersicht
    f([(a0[0], y + e, a0[1] + d), (a1[0], y + e, a1[1] + d), (a1[0], -4., a1[1] + d), (a0[0], -4., a0[1] + d)])  # Oberseite
    f([(a1[0], y + e, a1[1]), (a1[0], -4., a1[1]), (a1[0], -4., a1[1] + d), (a1[0], y + e, a1[1] + d)])        # Kopf innen
    f([(a0[0], -4., a0[1]), (a0[0], y + e, a0[1]), (a0[0], y + e, a0[1] + d), (a0[0], -4., a0[1] + d)])        # Kopf außen
    f([(xa, -4., z), (xa, y, z), (a0[0], y, a0[1]), (a0[0], -4., a0[1])])                                      # Untersicht der Überstände
    f([(a1[0], -4., a1[1]), (a1[0], y, a1[1]), (xi, y, z + h), (xi, -4., z + h)])


def fassade(M, st, fein=False):
    B = Bau(M, 'front%d' % st + ('f' if fein else ''), st, hoch=.4)
    N, st0 = B.N, st == 0
    q = lambda *a, **k: N.quader(*a[:6], a[6] if len(a) > 6 else 'stein', **k)
    # Unterbau mit Stufen
    q(-13., -.4, -.8, 13., 3.4, Z1, ohne='u')
    if st < 2:
        q(-13.4, 3.4, -.8, 13.4, 4.1, .55, ohne='us')
        for i in range(3):
            q(-3.1, -4.4, Z1, 3.1, -1.6 - .55 * i, Z1 + .42 * (i + 1), ohne='us')
    # Säulen unten; die äußeren stehen dicht vor der Wand
    r = .74
    for x in (-11., -6.7, -2.8, 2.8, 6.7, 11.):
        saeule(B, x, 2.2, Z1, H1, r)
        if fein:
            kapitell(N, x, 2.2, Z1 + H1 - 2.2 * r, r * .92)
    # Wände der Seitenfelder und die Vorhalle mit den Türen
    B.wand((11.9, 1.35), (6.1, 1.35), ZG, 'stein', z0=Z1, sockel=False)
    B.wand((-6.1, 1.35), (-11.9, 1.35), ZG, 'stein', z0=Z1, sockel=False)
    tuer = dict(bogen='recht', fuell='dunkel', gewaende='stein')
    B.wand((6.1, -4.2), (-6.1, -4.2), ZG, 'stein', [dict(u=6.1, z=2.46, b=4.1, h=7.9, rahmen=.62, tief=1.1, **tuer), dict(u=6.1, z=11.5, b=1.5, h=.95, rahmen=0., tief=.8, bogen='recht', fuell='dunkel')], z0=Z1, sockel=False, lai='stein')
    for a, b in (((6.1, 1.35), (6.1, -4.2)), ((-6.1, -4.2), (-6.1, 1.35))):
        B.wand(a, b, ZG, 'stein', [dict(u=2.8, z=1.5, b=1.7, h=5.0, rahmen=.42, tief=.8, **tuer)], z0=Z1, sockel=False, lai='stein')
    N.flaeche([(-6.1, 1.35, 13.35), (6.1, 1.35, 13.35), (6.1, -4.2, 13.35), (-6.1, -4.2, 13.35)], 'stein')
    if st0:  # Verdachung über der großen Tür
        B.kasten((6.1, -4.2), (-6.1, -4.2), 6.1 - 3.1, 6.1 + 3.1, 11.0, 11.35, 0., .42, 'stein')
    # Gebälk unten, die Mitte springt vor
    ring = [(12.15, .2), (12.15, 2.1), (7.75, 2.1), (7.75, 2.75), (-7.75, 2.75), (-7.75, 2.1), (-12.15, 2.1), (-12.15, .2)]
    q(-12.15, .2, ZG, 12.15, 2.1, ZG + HG, ohne='n')
    q(-7.75, 1.3, ZG, 7.75, 2.75, ZG + HG, ohne='ns')
    gebaelk(B, ring, ZG, HG, .72, zu=False)
    # Giebel über der Mitte, dahinter läuft sein Dach bis an die Attika
    from mark_berlin import giebel
    giebel(B, (7.75, 2.75), (-7.75, 2.75), ZA, 2.75, .6)
    for s in (-1, 1):
        p = [(s * 7.75, 2.75, ZA), (0, 2.75, ZA + 2.75 + (.42 if st < 2 else 0)), (0, .9, ZA + 2.75 + (.42 if st < 2 else 0)), (s * 7.75, .9, ZA)]
        N.flaeche(p if s > 0 else p[::-1], 'stein')
    if st < 2:
        N.flaeche([(7.75, 2.74, ZA), (-7.75, 2.74, ZA), (0, 2.74, ZA + 3.17)], 'stein')  # schließt den Spalt unter dem Schräggesims
    # Attika
    q(-11.35, -4., ZA, 11.35, 1.0, ZO - .55, ohne='uo')
    B.profil([(11.35, -4.), (11.35, 1.0), (-11.35, 1.0), (-11.35, -4.)], [(0, ZO - .75), (.10, ZO - .70), (.38, ZO - .32), (.38, ZO), (0, ZO + .02)] if st < 2 else [(0, ZO - .6), (.35, ZO), (0, ZO)], 'stein', False)
    N.flaeche([(-11.35, -4., ZO), (11.35, -4., ZO), (11.35, 1., ZO), (-11.35, 1., ZO)], 'stein')
    for s in (-1, 1):  # verwitterte Reste der Löwen an den Ecken
        q(min(s * 9.1, s * 11.6), 1., ZA, max(s * 9.1, s * 11.6), 1.9, ZA + .9, ohne='u')
    # Seitenbauten oben
    r2 = .52
    for s in (-1, 1):
        x0, x1 = min(s * 5.85, s * 10.55), max(s * 5.85, s * 10.55)
        q(x0, -4., ZO, x1, .15, ZO + H2, ohne='uos')
        for x in (6.35, 10.05):
            saeule(B, s * x, .62, ZO, H2, r2)
            if fein:
                kapitell(N, s * x, .62, ZO + H2 - 2.2 * r2, r2 * .92)
        q(s * 8.2 - 1.15, .15, ZO, s * 8.2 + 1.15, .62, ZO + 1.7, ohne='us')
        if st < 2:
            q(s * 8.2 - 1.32, .15, ZO + 1.7, s * 8.2 + 1.32, .78, ZO + 1.95, ohne='s')
        a, b = min(s * 5.7, s * 10.7), max(s * 5.7, s * 10.7)
        q(a, -4., ZO + H2, b, 1.0, ZE, ohne='nweo')
        gebaelk(B, [(a, -4.), (b, -4.), (b, 1.), (a, 1.)], ZO + H2, HG2, .52)
        halbgiebel(B, s)
        q(min(s * 6.0, s * 9.5), -4.1, ZE + .3, max(s * 6.0, s * 9.5), -1.3, 42.2, 'hell', ohne='uos')  # heller Pfeiler bis zum Überhang
    if st < 2:  # Adler auf den Giebeln, bis auf rundliche Klumpen verwittert
        for s in (-1, 1):
            for x, z, r in ((s * 6.05, ZE + 3.75, 1.05), (s * 10.9, ZE + 1.05, .8)):
                klumpen(N, x, .55, z, r, 7 if st == 0 else 4)
    # Rücksprung dazwischen: Halbsäulen vor der Rückwand
    B.wand((5.9, -3.75), (-5.9, -3.75), ZE, 'stein', z0=ZO, sockel=False)
    for x in (-5.25, -3.55, 3.55, 5.25):
        saeule(B, x, -3.3, ZO, H2, .42, schlicht=not fein)
    B.profil([(5.9, -3.1), (-5.9, -3.1)], [(-.6, ZO + H2), (0, ZO + H2), (.05, ZO + H2 + .9), (.35, ZO + H2 + 1.4), (.35, ZE), (-.6, ZE)], 'stein', False)
    # Rundtempel mit Kegeldach, Kapitell und Urne
    n = (28, 14, 8)[st]
    N.dreh([(1.75, ZO), (1.75, ZO + H2)], 'stein', n=n, mitte=RUND, zu=False)
    for w in (-37., 37., -92., 92.):
        x, y = RUND[0] + 2.4 * math.sin(math.radians(w)), RUND[1] + 2.4 * math.cos(math.radians(w))
        saeule(B, x, y, ZO, H2, r2)
        if fein:
            kapitell(N, x, y, ZO + H2 - 2.2 * r2, r2 * .92)
    g = ZO + H2
    prof = [(1.7, g), (2.85, g), (2.95, g + .7), (2.85, g + .8), (2.85, g + 1.2), (3.1, g + 1.4), (3.45, g + 1.75), (3.55, g + 2.1), (3.2, g + 2.25), (2.3, g + 2.75), (1.45, g + 3.45), (.85, g + 4.1), (.74, g + 4.3)] if st < 2 else [(1.7, g), (2.9, g), (3.5, ZE), (1.45, g + 3.45), (.74, g + 4.3)]
    N.dreh(prof, 'stein', n=n, mitte=RUND, zu=False)
    u = g + 4.3  # breites Kapitell, darauf die Urne, zerschossen und rund gewittert
    urne = [(.74, u), (.80, u + .5), (1.02, u + 1.0), (1.48, u + 1.42), (1.52, u + 1.62), (1.0, u + 1.72), (.55, u + 1.85), (.62, u + 2.1), (1.28, u + 2.65), (1.42, u + 3.2), (1.25, u + 3.7), (.80, u + 3.9), (.86, u + 4.1), (.45, u + 4.5), (.02, u + 4.6)]
    N.dreh(urne if st0 else urne[::3] + [urne[-1]], 'stein', n=(16, 8, 6)[st], mitte=RUND, zu=False)
    q(-.95, .2, ZO, .95, 1.1, ZO + 2.1, ohne='us')
    if fein:  # Zierrat, der nur gebacken wird: Rosetten an der Attika, Ranken in Fries und Giebel, Kranz am Rundtempel
        for i in range(20):
            x = -10.6 + i * 1.115
            m = N.marke()
            N.dreh([(.27, 1.0), (.25, 1.10), (.12, 1.13), (.10, 1.08), (.02, 1.15)], 'stein', n=10, zu=False)
            N.v[m:] = [(x - a, c, ZO - 1.45 + b) for a, b, c in N.v[m:]]
    return B, N


def figuren(M, st, F):
    for s in (-1, 1):
        F.figur(s * 4.4, -3.5, ZO + .4, 4.2, 180., 1.3)   # Siegesgöttinnen im Rücksprung
    F.figur(0., .65, ZO + 2.1, 4.3, 180., 1.15)           # Isis-Tyche
    return F.netz(st)


def schatzhaus(lib, aus):
    M = Mal('al-khazneh', lib, aus, name='Schatzhaus (Chasnat al-Firaun)', gross=2.4, ao_weite=5., glatt=42., atlas=(4096, 2048, 512))
    stoffe(M)
    F = Figuren(M, 'stein', (420, 110, 0))
    _, Nf = fassade(M, 0, True)
    verwittert(Nf, 0, True)
    Rl = Reliefs(M, 'stein', 900)
    Rl.reihe((7.75, 2.86), (-7.75, 2.86), .5, 15., ZG + .95, 1.0, 16, .16, 1.6, 40.)
    Rl.reihe((7.75, 2.76), (-7.75, 2.76), 3.2, 12.3, ZA + .15, 1.35, 7, .20, 1.7, 30.)
    urbild = [M.objekt([Nf, figuren(M, 0, F)], 'urbild')] + Rl.aus
    grob, glatt = fels(M, .24), fels(M, .45, False)
    netze = []
    for st in (0, 1, 2):
        _, N = fassade(M, st)
        verwittert(N, st)
        N.eng = (.16, .45, 1.3)[st]  # die Fassade liegt dicht am Urbild, der Fels weicht weiter ab
        Fn = M.netz('fels%d' % st)
        if getattr(M, 'probe', False):
            p, v = U.ohne_boden(*U.haut(*glatt, 1.1), -1.6)
            for q in v:
                Fn.flaeche([tuple(p[i]) for i in q], 'fels')
        else:
            Fn.aus(M.dezimiere(glatt, (4600, 1400, 320)[st], 'felsnetz%d' % st), 'fels')
        netze.append([N, Fn, figuren(M, st, F)])
    for st in (0, 1, 2):
        M.stufe(st, netze[st], quelle=urbild + [grob], kaefig=(1.1, 1.4, 1.8)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, wikidata='Q1259626', name_lokal='الخزنة', sicht=900,
             grund=[w(*p) for p in ((-20.3, -11.2), (20.3, -11.2), (20.3, 5.5), (13.4, 7.), (13.4, 4.3), (-13.4, 4.3), (-13.4, 5.), (-20.3, 4.))])


ALLE = {'schatzhaus': schatzhaus}
if __name__ == '__main__':
    lib, aus, namen = argumente()[0], argumente()[1], argumente()[2:]
    for n in namen or ALLE:
        ALLE[n](lib, aus)
