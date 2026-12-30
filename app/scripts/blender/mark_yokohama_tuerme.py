# Wahrzeichen Yokohama, die drei Türme des Hafens: „Jack“ (Halle der Hafenöffnung, 1917, roter Backstein mit Granitbändern), „Queen“ (Zollamt, 1934, sandfarben, grüne Kuppel), „King“ (Präfektur Kanagawa, 1928, braune Kacheln, Turm mit Stufenhelm).
# Umrisse und Höhen der Bauteile aus der Karte (OpenStreetMap, ODbL), Formen nach Fotos (Wikimedia Commons, S/ostasien/ref). Keine Schriften, die Zifferblätter bleiben ohne Zahlen.
# Aufruf: blender -b --factory-startup -P mark_yokohama_tuerme.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_asien_tuerme import rohr  # noqa: E402
from mark_teile_asien import UNTEN, MalA, arbeite, quaderz, rahmen, welt  # noqa: E402


def ring8(x, y, r, dreh=22.5):
    return [(x + r * math.cos(math.radians(dreh + 45 * k)), y + r * math.sin(math.radians(dreh + 45 * k))) for k in range(8)]


def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def front(N, st, a, b, z0, z1, mat, reihen, achse, band=None, sims=None, rand=1.2, fuell='dunkel', stein='stein'):
    """Wand von a nach b (außen rechts) mit Fensterreihen. reihen: (Unterkante, Breite, Höhe, 'recht'|'rund', Fenster je Achse); band: (Material, Höhen, Dicke) heller Steinbänder zwischen den Fenstern; sims: (Höhe, Dicke, Ausladung)"""
    F, L = rahmen(a, b)
    n = max(0, int((L - 2 * rand + achse * .35) / achse))
    us = [(k - (n - 1) / 2) * achse for k in range(n)]
    fen = []
    for z, w, h, bogen, m in reihen:
        if st == 2 and m > 1:  # ferne Stufe: ein Feld je Fenstergruppe
            w, m = m * w + (m - 1) * .35, 1
        fen += [(u + (i - (m - 1) / 2) * (w + .35), z, w, h, bogen) for u in us for i in range(m)]
    if st == 0:
        N.wand(a, b, z0, z1, mat, [dict(u=u + L / 2, z=z, b=w, h=h - (w / 2 if g == 'rund' else 0.), bogen=g, fuell=fuell, tief=.28, sprosse='rahmen', sprossenbreit=.05) for u, z, w, h, g in fen], laibung=mat, fein=5)
    else:
        P = lambda u, z: (F[0] - F[3] * u, F[1] + F[2] * u, z)
        N.flaeche([P(-L / 2, z0), P(L / 2, z0), P(L / 2, z1), P(-L / 2, z1)], mat)
        for u, z, w, h, _ in fen:
            quaderz(N, F, u - w / 2, u + w / 2, 0., .02, z, z + h, fuell, 'houlr')
    if st < 2:
        for z, w, h, bogen, m in reihen if st == 0 else ():
            for u in us:
                B = m * w + (m - 1) * .35
                quaderz(N, F, u - B / 2 - .18, u + B / 2 + .18, 0., .16, z - .24, z, stein, 'h')
                quaderz(N, F, u - B / 2 - .18, u + B / 2 + .18, 0., .10, z + h + .02, z + h + .34, stein, 'h')
        if band:
            m_, hoehen, d = band
            for z in hoehen:
                luecken = sorted((u - w / 2 - .02, u + w / 2 + .02) for u, zz, w, h, _ in fen if zz - .26 < z + d and z < zz + h + .36)
                u0 = -L / 2
                for p, q in luecken + [(L / 2, L / 2)]:
                    if p - u0 > .12:
                        quaderz(N, F, u0, p, 0., .035, z, z + d, m_, 'houlr' if st else 'hlr')
                    u0 = max(u0, q)
    for z, d, v, *mat_ in sims or ():
        quaderz(N, F, -L / 2 - v, L / 2 + v, 0., v, z, z + d, mat_[0] if mat_ else stein, 'h')


def koerper(N, st, P, z0, z1, mat, reihen, achse, zu=(), dach='flach', **kw):
    """Baukörper über dem Umriss P (gegen den Uhrzeigersinn); zu: Kanten ohne Fenster"""
    for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
        front(N, st, a, b, z0, z1, mat, () if i in zu else reihen, achse, **kw)
    if dach:
        N.flaeche([(*p, z1) for p in P], dach)


def walm(N, x0, y0, x1, y1, z, hoch, ue, mat, ein=None):
    """Mansarddach: steile Seiten, oben flach; ein: wie weit die Flächen nach innen laufen"""
    e = ein or hoch * .8
    U, O = rechteck(x0 - ue, y0 - ue, x1 + ue, y1 + ue), rechteck(x0 + e, y0 + e, x1 - e, y1 - e)
    for i in range(4):
        j = (i + 1) % 4
        N.flaeche([(*U[i], z), (*U[j], z), (*O[j], z + hoch), (*O[i], z + hoch)], mat)
        N.flaeche([(*U[j], z), (*U[i], z), (*U[i], z - .35), (*U[j], z - .35)][::-1], mat)
    N.flaeche([(*p, z + hoch) for p in O], mat)
    N.flaeche([(*p, z - .35) for p in U[::-1]], 'stein')


def haube(N, st, x, y, r, z, profil, mat, n=None, dreh=0.):
    """Drehkörper als Haube: profil = [(Anteil von r, Höhe über z)]"""
    N.dreh([(max(0., q * r), z + h) for q, h in profil], mat, n=n or (12, 8, 5)[st], mitte=(x, y), zu=False)


def spitze(N, st, x, y, h, z, r=.16, mat='kupfer'):
    if st < 2:
        haube(N, st, x, y, 1., z, [(.18, 0.), (.42, .35), (.42, .75), (.12, 1.1), (.05, h), (0., h + .02)], mat, n=6 if st == 0 else 4)


def tuermchen(N, st, x, y, a, z0, z1):
    """Quadratisches Ecktürmchen mit Backsteinbändern und kleiner Kupferhaube"""
    P = rechteck(x - a, y - a, x + a, y + a)
    for p, q in zip(P, P[1:] + P[:1]):
        front(N, st, p, q, z0, z1, 'backstein', ((8.2, .8, 2.2, 'recht', 1),) if st < 2 else (), 2 * a, rand=.2, band=('stein', [1.2 + 1.5 * k for k in range(int((z1 - 1.5) / 1.5))], .45), sims=((z1 - .5, .5, .30),))
    haube(N, st, x, y, a * 1.42, z1, [(1.12, 0.), (1.0, .5), (.62, 1.0), (.50, 1.9), (.30, 2.5), (.10, 3.4), (.0, 4.4)], 'kupfer', n=8 if st < 2 else 4)


# ---------- Jack ----------
JACK = (35.4471, 139.6411, 302.6)
BAND = [2.6 + 1.32 * k for k in range(8)]


def _jack(M, st):
    N = M.netz('jack%d' % st)
    zt = 13.
    FEN = ((2.9, 1.15, 2.7, 'recht', 2), (7.9, 1.15, 3.2, 'rund', 2))
    kw = dict(band=('stein', BAND, .42), sims=((zt - .9, .9, .55), (6.6, .4, .18), (UNTEN, 3.4, .16)))
    # drei Flügel um den Hof
    koerper(N, st, [(-6., -.6), (-.8, -6.1), (35.2, -6.1), (39.3, -3.1), (39.3, 8.), (-6., 8.)], UNTEN, zt, 'backstein', FEN, 3.9, zu=(0, 2), dach=None, **kw)
    koerper(N, st, rechteck(-8.4, 2.7, 13.5, 29.6), UNTEN, zt, 'backstein', FEN, 3.9, dach=None, **kw)
    koerper(N, st, rechteck(19.9, 5.3, 40.4, 32.8), UNTEN, zt, 'backstein', FEN, 3.9, dach=None, **kw)
    N.flaeche([(13.5, 8., 6.), (19.9, 8., 6.), (19.9, 28.9, 6.), (13.5, 28.9, 6.)], 'schiefer')
    walm(N, -5., -5.9, 38.9, 8., zt, 3.8, .5, 'schiefer')
    walm(N, -8.4, 2.7, 13.5, 29.6, zt, 3.8, .5, 'schiefer')
    walm(N, 19.9, 5.3, 40.4, 32.8, zt, 3.8, .5, 'schiefer')
    # Kuppelbau an der Südecke: Achteck mit Kupferkuppel und Laterne
    c = (-4.7, -4.6)
    P = ring8(*c, 4.35)
    koerper(N, st, P, UNTEN, 14.4, 'backstein', ((2.9, 1.1, 2.7, 'recht', 1), (8.4, 1.3, 3.4, 'recht', 1)), 3.3, rand=.6, dach=None, band=('stein', BAND, .42), sims=((13.6, .9, .55), (6.6, .5, .25)))
    if st < 2:
        for p in P:
            N.quader(p[0] - .32, p[1] - .32, 7., p[0] + .32, p[1] + .32, 15.4, 'stein', ohne='u')
    haube(N, st, *c, 4.5, 14.4, [(1.05, 0.), (1.02, .7), (.93, 1.6), (.88, 2.9), (.76, 4.3), (.55, 5.5), (.30, 6.2), (.24, 6.3), (.24, 7.6), (.30, 7.7), (.18, 8.4), (.05, 8.9), (.03, 11.2), (0., 11.3)], 'schiefer', n=(24, 12, 8)[st])
    if st == 0:
        for k in range(8):  # Rundgauben und Rippen auf der Kuppel
            w = math.radians(45 * k)
            F = (c[0] + math.cos(w) * 3.9, c[1] + math.sin(w) * 3.9, math.cos(w), math.sin(w))
            quaderz(N, F, -.75, .75, -.6, .55, 15.1, 16.9, 'kupfer')
            quaderz(N, F, -.42, .42, .55, .57, 15.4, 16.5, 'dunkel', 'houlr')
    for x, y in ((.6, -7.5), (-7.6, 1.), (24.8, -7.4), (34.1, -7.3), (40.8, -1.5), (40.8, 6.8)):
        tuermchen(N, st, x, y, 1.45, UNTEN, 14.6)
    # Giebelportale: großer Halbkreisbogen im hellen Stein, darüber Kupfergiebel
    for F, B in (((29.5, -7.4, 0., -1.), 3.3), ((41.2, 2.65, 1., 0.), 2.7)):
        quaderz(N, F, -B, B, -2., 0., UNTEN, zt + .6, 'stein', 'h')
        P = lambda u, v, z: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)
        r, n = B * .74, (16, 10, 6)[st]
        bogen = [(r * math.cos(math.pi * k / n), 6.9 + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
        N.flaeche([P(u, .03, z) for u, z in bogen], 'dunkel')
        if st < 2:
            aussen = [(u * 1.22, 6.9 + (z - 6.9) * 1.22) for u, z in bogen]
            for (p, q), (a, b) in zip(zip(bogen, bogen[1:]), zip(aussen, aussen[1:])):
                N.flaeche([P(p[0], .16, p[1]), P(a[0], .16, a[1]), P(b[0], .16, b[1]), P(q[0], .16, q[1])], 'stein')
                N.flaeche([P(p[0], .03, p[1]), P(p[0], .16, p[1]), P(q[0], .16, q[1]), P(q[0], .03, q[1])], 'stein')
            for k in range(1, 6) if st == 0 else ():  # Sprossen
                w = math.pi * k / 6
                rohr(N, P(0, .06, 6.9), P(r * math.cos(w), .06, 6.9 + r * math.sin(w)), .06, .06, 'rahmen', 3)
        quaderz(N, F, -B * .8, B * .8, 0., .2, 6.2, 6.9, 'stein', 'h')
        for u in (-.62, 0., .62):
            quaderz(N, F, u * B - .55, u * B + .55, 0., .03, .6, 3.6, 'dunkel', 'houlr')
        quaderz(N, F, -B, B, 0., 2.2, 4.1, 4.5, 'kupfer', 'h')  # Vordach
        for k in range(4 if st == 0 else 0):
            quaderz(N, F, -B * .8, B * .8, 0., 2.6 - .4 * k, UNTEN if k == 0 else .15 * k, .15 * (k + 1), 'stein', 'hu')
        g = [P(-B - .4, .25, zt + .4), P(B + .4, .25, zt + .4), P(0., .25, zt + 3.6)]
        h = [P(-B - .4, -5., zt + .4), P(B + .4, -5., zt + .4), P(0., -5., zt + 3.6)]
        N.flaeche(g, 'stein')
        N.flaeche([g[1], h[1], h[2], g[2]], 'schiefer')
        N.flaeche([g[2], h[2], h[0], g[0]], 'schiefer')
        N.flaeche([g[0], h[0], h[1], g[1]], 'schiefer')
        if st < 2:
            for s in (-1, 1):
                a, b = P(s * (B + .5), .35, zt + .4), P(0., .35, zt + 3.8)
                rohr(N, a, b, .28, .28, 'kupfer', 4)
            N.flaeche([P(.7 * math.cos(math.tau * k / 8), .28, zt + 1.5 + .7 * math.sin(math.tau * k / 8)) for k in range(8)], 'dunkel')
    # Uhrturm an der Ostecke
    x, y, a = 37.9, -5.85, 2.75
    E = lambda a, f=.9: [(x - a + f, y - a), (x + a - f, y - a), (x + a, y - a + f), (x + a, y + a - f), (x + a - f, y + a), (x - a + f, y + a), (x - a, y + a - f), (x - a, y - a + f)]
    P = E(a)
    for i, (p, q) in enumerate(zip(P, P[1:] + P[:1])):
        breit = i % 2 == 0
        front(N, st, p, q, UNTEN, 25.6, 'backstein', ((3., .8, 2.6, 'recht', 1), (8.4, .8, 2.6, 'recht', 1), (13.2, .6, 1.7, 'recht', 1), (17.2, .6, 1.7, 'recht', 1)) if breit and st < 2 else (), 3.2, rand=.3,
              band=('stein', BAND + [14.7, 16.2, 19.2, 20.6, 24.6], .45), sims=((13.0 - .3, .45, .25), (25.0, .6, .45), (UNTEN, 3.4, .16)))
        if breit:  # Zifferblatt ohne Zahlen in hellem Steinring
            F, L = rahmen(p, q)
            Q = lambda r, v, k, n: (F[0] - F[3] * r * math.cos(math.tau * k / n) + F[2] * v, F[1] + F[2] * r * math.cos(math.tau * k / n) + F[3] * v, 22.7 + r * math.sin(math.tau * k / n))
            n = (16, 10, 6)[st]
            N.flaeche([Q(1.32, .10, k, n) for k in range(n)], 'stein')
            N.flaeche([Q(1.02, .14, k, n) for k in range(n)], 'blatt')
            if st == 0:
                rohr(N, (F[0] + F[2] * .17, F[1] + F[3] * .17, 22.7), (F[0] + F[2] * .17, F[1] + F[3] * .17, 23.5), .05, .03, 'dunkel', 3)
                rohr(N, (F[0] + F[2] * .17, F[1] + F[3] * .17, 22.7), (F[0] - F[3] * .5 + F[2] * .17, F[1] + F[2] * .5 + F[3] * .17, 22.9), .06, .04, 'dunkel', 3)
    # Umgang auf Konsolen, darüber Achteck und Kuppel
    N.dreh([(3.1, 25.6), (3.75, 26.5), (3.75, 26.9)], 'stein', n=8, mitte=(x, y), zu=False)
    N.flaeche([(*p, 26.9) for p in ring8(x, y, 3.75, 0.)], 'stein')
    if st < 2:
        for p, q in zip(ring8(x, y, 3.6, 0.), ring8(x, y, 3.6, 45.)):
            for z in (27.5, 28.0) if st == 0 else (28.,):
                rohr(N, (*p, z), (*q, z), .07, .07, 'kupfer', 4 if st == 0 else 3)
            rohr(N, (*p, 26.9), (*p, 28.3), .12, .12, 'stein', 4)
    koerper(N, st, ring8(x, y, 2.35), 26.9, 31., 'backstein', ((27.9, .75, 2.2, 'rund', 1),), 1.7, rand=.2, dach=None, band=('stein', [27.3, 30.2], .4), sims=((30.6, .5, .35),))
    haube(N, st, x, y, 2.6, 31.1, [(1.06, 0.), (.98, .5), (.90, 1.2), (.66, 2.1), (.44, 2.6), (.40, 2.7), (.40, 3.9), (.48, 4.0), (.30, 4.7), (.08, 5.2), (.04, 7.6), (0., 7.7)], 'kupfer', n=(16, 8, 6)[st])
    return N


def _farben(M):
    S = dict(einfarbig=True, schmutz=.32, var=.10, streifen=.25, patina=0., kante=0, dichte=.6)
    M.farbton('dunkel', (.032, .034, .038), rau=.25, schmutz=.1, var=.15, streifen=0, kante=0, dichte=.4)
    M.farbton('rahmen', (.16, .13, .11), rau=.6, schmutz=.2, var=.08, streifen=0, kante=0, dichte=.4)
    M.farbton('kupfer', (.11, .15, .135), rau=.65, schmutz=.35, var=.14, streifen=.35, kante=0, dichte=.6)
    return S


def jack(lib, aus):
    M = MalA('yokohama-jack', lib, aus, name='Halle der Hafenöffnung, Yokohama', gross=1.6, atlas=(2048, 1024, 512))
    S = _farben(M)
    M.foto('backstein', 'brick_wall_10', 2.4, hell=.17, farbe=(2.25, .74, .46), **S)
    M.foto('stein', 'Granite002B', 1.8, hell=.42, farbe=(1.03, 1., .93), **S)
    M.farbton('schiefer', (.085, .095, .10), rau=.6, schmutz=.3, var=.12, streifen=.25, kante=0, dichte=.6)
    M.farbton('blatt', (.66, .65, .60), rau=.4, schmutz=.1, var=.04, streifen=0, kante=0, dichte=.6)
    for st in (0, 1, 2):
        M.stufe(st, _jack(M, st), kaefig=(.08, .3, .9)[st])
    w = welt(*JACK)
    M.fertig(*JACK, name_lokal='横浜市開港記念会館', sicht=2500, grund=[w(x, y) for x, y in ((-9., 1.), (-9.6, -5.), (-4.7, -9.4), (0., -9.6), (41.2, -9.4), (42.8, -5.), (42.6, 33.2), (19., 33.2), (19., 30.2), (-9., 30.2))])


# ---------- Queen ----------
QUEEN = (35.44916, 139.64219, 302.6)


def _kranz(N, st, P, z, mat):
    """Zierkranz auf der Dachkante: kleine Zacken in kurzem Abstand"""
    for a, b in zip(P, P[1:] + P[:1]):
        F, L = rahmen(a, b)
        quaderz(N, F, -L / 2 - .3, L / 2 + .3, -.4, .35, z, z + .55, mat)
        n = int(L / 1.5) if st == 0 else 0
        for k in range(n):
            u = -L / 2 + (k + .5) * L / n
            quaderz(N, F, u - .22, u + .22, -.15, .2, z + .55, z + 1.15, mat, 'u')


def _queen(M, st):
    N = M.netz('queen%d' % st)
    A = [(-19.7, -37.5), (12., -35.7), (15.3, -33.1), (28.1, -19.1), (31., -14.6), (28.5, 30.7), (-23., 28.5), (-21.5, 2.6), (-20.1, -27.1)]
    U = [(-24.2, -40.9), (14.4, -40.6), (28.8, -28.1), (33.4, -15.), (31., 33.4), (-27.6, 31.9), (-26.5, 2.3), (-24.9, -27.4)]
    koerper(N, st, U, UNTEN, 4.4, 'sand', ((1.2, 1.5, 2.2, 'recht', 2),), 5.2, dach='flach', stein='sims', sims=((3.8, .6, .25),))
    koerper(N, st, A, 4.4, 17.1, 'sand', ((6.2, 1.2, 2.5, 'recht', 2), (10., 1.2, 2.5, 'recht', 2), (13.8, 1.2, 2.4, 'recht', 2)), 4.6, dach=None, stein='sims', sims=((17.0, .3, .18),))
    koerper(N, st, A, 17.1, 21.4, 'sand', ((18., .75, 1.7, 'rund', 3),), 4.6, dach='flach', stein='sims')
    _kranz(N, st, A, 21.4, 'sand')
    K = [(9.6, -27.8), (15.2, -32.9), (27.9, -19.), (22.3, -13.9)]  # höherer Kopfbau an der abgeschrägten Ecke
    koerper(N, st, K, 21.4, 25.6, 'sand', ((22.6, .75, 1.7, 'rund', 3),), 4.6, dach='flach', stein='sims')
    _kranz(N, st, K, 25.6, 'sand')
    koerper(N, st, [(-15.9, 2.2), (-5.6, 2.5), (22.9, 3.8), (21.5, 30.2), (-16., 28.8)], 21.4, 30., 'glasbau', ((22.6, 1.6, 2., 'recht', 2), (26.4, 1.6, 2., 'recht', 2)), 4.4, dach='flach', stein='sims')
    # Turm: Quadrat mit gebrochenen Ecken, Umgang, Säulentrommel, grüne Kuppel
    x, y = 13.3, -18.
    dreh = 47.
    def eck(a, f):
        c, s = math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
        return [(x + p * c - q * s, y + p * s + q * c) for p, q in ((-a + f, -a), (a - f, -a), (a, -a + f), (a, a - f), (a - f, a), (-a + f, a), (-a, a - f), (-a, -a + f))]
    for i, (p, q) in enumerate(zip(eck(4.1, 1.2), eck(4.1, 1.2)[1:] + eck(4.1, 1.2)[:1])):
        front(N, st, p, q, 21.4, 37.4, 'sand', ((24.6, .7, 1.9, 'rund', 1), (33.2, .8, 2.1, 'rund', 2)) if i % 2 == 0 else (), 4., rand=.2, stein='sims', sims=((31.6, .4, .28), (36.6, .8, .5)))
    N.flaeche([(*p, 37.4) for p in eck(4.6, 1.3)], 'flach')
    for i, (p, q) in enumerate(zip(eck(3.4, 1.1), eck(3.4, 1.1)[1:] + eck(3.4, 1.1)[:1])):
        front(N, st, p, q, 37.4, 41.6, 'sand', ((38.4, .7, 2.1, 'rund', 2),) if i % 2 == 0 else (), 3.4, rand=.2, stein='sims', sims=((41.1, .5, .4),))
    N.flaeche([(*p, 41.6) for p in eck(3.8, 1.2)], 'flach')
    n = (20, 12, 8)[st]
    N.dreh([(2.5, 41.6), (2.5, 45.2)], 'dunkel' if st < 2 else 'sand', n=n, mitte=(x, y), zu=False)
    for k in range(12 if st < 2 else 0):
        w = math.tau * k / 12
        N.dreh([(.24, 41.6), (.20, 45.2)], 'sand', n=5 if st == 0 else 3, mitte=(x + 2.75 * math.cos(w), y + 2.75 * math.sin(w)), zu=False)
    N.dreh([(3.05, 45.1), (3.2, 45.4), (3.2, 45.9), (2.75, 46.)], 'sand', n=n, mitte=(x, y), zu=False)
    N.dreh([(2.6, 45.9), (2.78, 46.6), (2.72, 47.6), (2.35, 48.7), (1.6, 49.7), (.75, 50.4), (.3, 50.8), (.12, 51.4), (.05, 52.6), (0., 52.7)], 'patina', n=n, mitte=(x, y), zu=False)
    return N


def queen(lib, aus):
    M = MalA('yokohama-queen', lib, aus, name='Zollamt Yokohama', gross=1.8, atlas=(2048, 1024, 512))
    S = _farben(M)
    M.foto('sand', 'eu_glatt', 4.8, hell=.42, farbe=(1.17, 1., .72), **S)
    M.foto('sims', 'eu_glatt', 4.8, hell=.46, farbe=(1.14, 1., .77), **S)
    M.farbton('glasbau', (.42, .41, .38), rau=.6, schmutz=.2, var=.05, streifen=.1, kante=0, dichte=.3)
    M.farbton('flach', (.24, .235, .22), rau=.9, schmutz=.3, var=.08, streifen=0., kante=0., dichte=.15)
    M.farbton('patina', (.22, .46, .37), rau=.6, schmutz=.25, var=.10, streifen=.3, kante=0, dichte=.8)
    for st in (0, 1, 2):
        M.stufe(st, _queen(M, st), kaefig=(.08, .3, .9)[st])
    w = welt(*QUEEN)
    M.fertig(*QUEEN, name_lokal='横浜税関', sicht=3000, grund=[w(x, y) for x, y in ((-24.6, -41.5), (14.6, -41.2), (29.4, -28.4), (34., -15.), (31.6, 34.), (-28.2, 32.5), (-27.2, 2.))])


# ---------- King ----------
KING = (35.44775, 139.64252, 32.6)


def _king(M, st):
    N = M.netz('king%d' % st)
    FEN = ((1.6, 1.25, 2.2, 'recht', 2), (5.6, 1.25, 2.5, 'recht', 2), (9.8, 1.25, 2.5, 'recht', 2), (14., 1.25, 2.3, 'recht', 2), (18.2, 1.25, 1.9, 'recht', 2))
    TR = lambda z, v=1.2: ((z - .75, .55, v, 'kupferg'), (z - .2, .75, v + .15, 'kupferg'))  # ausladende Traufe aus grünem Kupfer
    kw = dict(stein='sims', sims=((4.3, .5, .2), (17.2, .4, .25)) + TR(22.6))
    f = dict(dach='flach', **kw)
    koerper(N, max(st, 1), rechteck(-24.4, -40.5, -12.2, 40.6), UNTEN, 23., 'kachel', FEN, 3.6, **f)
    koerper(N, max(st, 1), rechteck(12.1, -40.3, 25., 40.8), UNTEN, 23., 'kachel', FEN, 3.6, **f)
    koerper(N, max(st, 1), rechteck(-12.2, -40.5, 12.1, -23.4), UNTEN, 23., 'kachel', FEN, 3.6, zu=(1, 3), **f)
    koerper(N, max(st, 1), rechteck(-12.2, 24., 12.1, 40.7), UNTEN, 23., 'kachel', FEN, 3.6, zu=(1, 3), **f)
    koerper(N, max(st, 1), rechteck(-12.2, -10.6, 12.1, 11.3), UNTEN, 19., 'kachel', FEN[:4], 3.6, zu=(1, 3), dach='flach', stein='sims')
    for a, b in (((-24.4, 40.6), (-24.4, -40.5)), ((-24.4, -40.5), (25., -40.5)), ((25., -40.3), (25., -9.9)), ((25., 10.3), (25., 40.8)), ((25., 40.8), (-24.4, 40.8))):  # Sockelgeschoss aus grauem Stein
        F, L = rahmen(a, b)
        n = round(L / 3.6)
        for k in range(n + 1 if st < 2 else 0):
            quaderz(N, F, -L / 2 + k * L / n - .55, -L / 2 + k * L / n + .55, 0., .22, UNTEN, 4.3, 'sims', 'hu')
        quaderz(N, F, -L / 2 - .26, L / 2 + .26, 0., .26, UNTEN, 1.2, 'sims', 'hu')
    for y0, y1 in ((-32.4, -23.4), (24., 32.8)):
        koerper(N, max(st, 1), rechteck(-6.8, y0, 7.8, y1), 23., 26., 'kachel', (), 4.6, dach='flach', stein='sims')
    # Mittelbau nach Osten: hohe helle Steinpfeiler, Vorfahrt mit Kupfertraufe
    koerper(N, max(st, 1), rechteck(24.9, -9.9, 28., 10.3), UNTEN, 25., 'kachel', (), 4.4, zu=(3,), dach='flach', stein='sims', sims=((4.3, .5, .2),) + TR(24.6))
    F = (28., .2, 1., 0.)
    quaderz(N, F, -6.4, 6.4, 0., .10, 4.8, 22.8, 'sims', 'hu')
    for k in range(5):
        quaderz(N, F, -5.2 + 2.6 * k - .55, -5.2 + 2.6 * k + .55, .10, .12, 6.4, 21.6, 'dunkel', 'houlr')
        for z in (10., 14., 18.) if st < 2 else ():
            quaderz(N, F, -5.2 + 2.6 * k - .6, -5.2 + 2.6 * k + .6, .10, .2, z, z + .8, 'sims', 'h')
    N.quader(28., -7.7, 4.6, 34.8, 8.8, 5.2, 'sims')
    N.quader(27.9, -8.3, 5.2, 35.4, 9.4, 5.9, 'kupferg')
    for yy in (-7., -2.6, 3.6, 8.):
        for xx in (29.2, 34.):
            N.quader(xx - .6, yy - .6, UNTEN, xx + .6, yy + .6, 4.6, 'sims', ohne='uo')
    # Turm: zwei Absätze mit senkrechten Lisenen, jeder unter einer Kupfertraufe; flaches Zeltdach und Spitze mit fünf Ringen
    x, y = 10.5, .45
    Q = lambda a: rechteck(x - a, y - a, x + a, y + a)
    for a, z0, z1, n in ((7.35, 19., 37., 5), (5.6, 37.4, 43.6, 4)):
        koerper(N, st, Q(a), z0, z1, 'kachel', ((z1 - 5.2, .8, 3.2, 'recht', 1),) + (((26.4, .8, 4.2, 'recht', 1),) if a > 6 else ()), 2 * a / n, dach='flach', rand=.2, stein='sims', sims=TR(z1, 1.1 if a > 6 else 1.7))
        for p, q in zip(Q(a), Q(a)[1:] + Q(a)[:1]):
            F, L = rahmen(p, q)
            for k in range(n + 1) if st < 2 else (0, n):
                u = -L / 2 + L * k / n
                quaderz(N, F, u - .5, u + .5, 0., .5, z0, z1 - .7, 'kachel', 'h')
        O = Q(a - (1.75 if a > 6 else -1.75))
        z = z1 + .55
        if a < 6:
            for i in range(4):
                N.flaeche([(*O[i], z), (*O[(i + 1) % 4], z), (x, y, z + 2.)], 'kupferg')
            N.flaeche([(*p, z1 - .7) for p in O[::-1]], 'kachel')
            if st == 0:  # Zähne der Kupfertraufe
                for p, q in zip(O, O[1:] + O[:1]):
                    F, L = rahmen(p, q)
                    for k in range(14):
                        quaderz(N, F, -L / 2 + (k + .25) * L / 14, -L / 2 + (k + .75) * L / 14, -.3, .12, z - .5, z + .28, 'kupferg', 'h')
    haube(N, st, x, y, 1., 45.4, [(.7, 0.), (.6, .8), (.2, 1.), (.5, 1.25), (.2, 1.5), (.45, 1.75), (.18, 2.), (.4, 2.2), (.1, 2.6), (.04, 3.8), (0., 3.9)] if st == 0 else [(.7, 0.), (.4, 2.), (0., 3.9)], 'kupferg', n=(10, 6, 4)[st])
    return N


def king(lib, aus):
    M = MalA('yokohama-king', lib, aus, name='Präfektur Kanagawa', gross=2.4, atlas=(2048, 1024, 512))
    S = _farben(M)
    M.foto('kachel', 'brick_wall_10', 2.6, hell=.165, farbe=(1.55, 1., .62), **S)
    M.foto('sims', 'eu_glatt', 4.8, hell=.34, farbe=(1.08, 1., .86), **S)
    M.farbton('flach', (.22, .21, .20), rau=.9, schmutz=.3, var=.08, streifen=0., kante=0., dichte=.15)
    M.farbton('kupferg', (.10, .20, .175), rau=.65, schmutz=.35, var=.16, streifen=.35, kante=0, dichte=.6)
    for st in (0, 1, 2):
        M.stufe(st, _king(M, st), kaefig=(.08, .3, .9)[st])
    w = welt(*KING)
    M.fertig(*KING, name_lokal='神奈川県庁本庁舎', sicht=3000, grund=[w(x, y) for x, y in ((-25., -41.2), (25.6, -41.), (25.6, -10.5), (35.4, -10.5), (35.4, 10.8), (25.6, 10.8), (25.6, 41.4), (-25.2, 41.2))])


ALLE = {'jack': jack, 'queen': queen, 'king': king}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
