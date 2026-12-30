# Wahrzeichen Bangkok, dritter Teil: Wat Pho. Die Strecke beginnt im inneren Hof neben dem Ubosot, führt durch die nördliche Halle und zwischen den kleinen Porzellan-Chedis hinaus. Umrisse aus der Karte (OSM, ODbL), Höhen und Farben nach Fotos.
# Achsen: x nach Osten, y nach Norden, z oben, Meter; die Tempelachse steht 16,6 Grad gegen den Uhrzeigersinn dazu (Gestell T)
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bangkok import _farben, _halle  # noqa: E402
from mark_streifen import STREIFEN, grund_eben  # noqa: E402
from mark_teile_asien import UNTEN, Gestellt, MalA, arbeite, quaderz, rahmen, welt  # noqa: E402
from mark_teile_thai import loft, pfeiler, redent, ringspitze, thaidach  # noqa: E402

PHO = (13.7465, 100.4930, 0.)
MITTE, DREH, HOCH = (31., 5.), 16.6, 7.6
# kleine Chedis: Ost, Nord (Karte); die in den Fünfergruppen sind in der Mitte höher
KLEIN = [(77.4, 73.), (74.5, 52.5), (73.8, 58.7), (81.2, 54.4), (70.4, 64.), (65.2, 62.6), (57.5, 66.6), (55., 72.8), (48.2, 71.7), (41.2, 69.), (34.6, 67.), (27.1, 64.8), (-13.9, 52.3), (-7., 54.1), (-28.4, 48.9), (-26.6, 42.), (-36.5, 32.), (-34.9, 25.5), (-32.4, 20.3), (-46.2, 16.1), (-43.9, 9.8), (-39.8, -2.4), (-39.4, 18.6), (-32., -28.4), (-30., -34.8), (-28.1, -41.6), (-20.1, -46.), (-11.7, -49.5), (-9.4, -55.7), (-2.3, -52.8), (3.3, -51.9), (1.6, -59.8), (11.4, -65.7), (18.2, -63.4), (23.5, -61.9), (35.3, -57.1), (43.9, -58.4), (55.4, -55.2), (59.7, -48.), (67.7, -46.2), (76.1, -44.1), (87., -35.6), (84.6, -28.4), (91.5, -26.2), (96., -18.3), (93.9, -11.3), (99.7, -9.6), (104.9, -1.7), (101.9, 4.6), (98.1, 14.5), (104.1, 19.8), (89.7, 49.), (88.2, 55.4), (89.8, 42.4), (91.5, 36.5), (83.7, -42.2), (101.6, 30.), (100., 9.7), (-31.8, 34.4), (-25.6, 36.1), (-.9, 55.4)]
GRUPPEN = [(82.5, 74.9), (103.9, -28.), (-14.4, -68.6), (-48.2, 35.)]
GROSS = [((-64.4, -28.6), 'pgruen'), ((-57.3, -48.3), 'pweiss'), ((-71., -9.), 'pgelb'), ((-84.6, -35.5), 'pblau')]  # die vier großen Chedis: grün, weiß, gelb, blau
INNEN = [[(-47., 6.), (-47., 36.), (-6.4, 36.)], [(6.4, 36.), (46., 36.), (46., 6.)], [(46., -6.), (46., -36.), (6.4, -36.)], [(-6.4, -36.), (-47., -36.), (-47., -5.)]]
AUSSEN = [[(-37., 41.), (-37., 52.), (-8., 52.)], [(8., 52.), (36., 52.), (36., 41.)], [(36., -41.), (36., -53.), (8., -53.)], [(-8., -53.), (-36., -53.), (-36., -41.)], [(-63.5, 7.), (-63.5, 26.5), (-52., 26.5)], [(-52., -27.), (-63.5, -27.), (-63.5, -6.)], [(52., 26.), (63., 26.), (63., 6.)], [(63., -6.), (63., -27.), (52., -27.)]]
WEIT = [[(76., -40.), (75., -68.), (48., -68.)], [(-52., -74.), (-80., -74.), (-80., -48.)], [(-82.5, 38.), (-84., 67.5), (-59., 67.5)]]


def _versetzt(P, d):
    """Linienzug um d nach links versetzt, Ecken auf Gehrung"""
    r = []
    for i, p in enumerate(P):
        n = []
        for s in ([(P[i - 1], p)] if i else []) + ([(p, P[i + 1])] if i < len(P) - 1 else []):
            l = math.dist(*s)
            n.append((-(s[1][1] - s[0][1]) / l, (s[1][0] - s[0][0]) / l))
        m = (sum(e[0] for e in n), sum(e[1] for e in n))
        q = m[0] ** 2 + m[1] ** 2
        f = 2 * d / q if len(n) == 2 else d
        r.append((p[0] + m[0] * f, p[1] + m[1] * f))
    return r


def _gang(N, st, P, b, h, first, bilder=False):
    """Wandelgang entlang P (im Uhrzeigersinn um den Hof: Hof rechts). b halbe Breite, h Traufe, first Firsthöhe; zum Hof hin Pfeiler vor dunklem Gang, bei bilder mit vergoldeten Buddhas"""
    A, I = _versetzt(P, b), _versetzt(P, -b)
    q = lambda t, i: (A[i][0] + (I[i][0] - A[i][0]) * t, A[i][1] + (I[i][1] - A[i][1]) * t)
    zm = h + (first - h) * .42
    platten = [(.5, first, .20, zm + .12), (.23, zm - .18, -.09, h - .5), (.5, first, .80, zm + .12), (.77, zm - .18, 1.09, h - .5)]
    for i in range(len(P) - 1):
        L = math.dist(P[i], P[i + 1])
        a, c = q(0., i), q(0., i + 1)
        N.flaeche([(*c, UNTEN), (*a, UNTEN), (*a, h), (*c, h)], 'mauer')
        t = .62 if st < 2 else .97
        p, r = q(t, i), q(t, i + 1)
        N.flaeche([(*p, UNTEN), (*r, UNTEN), (*r, h), (*p, h)], 'galerie' if st < 2 else 'mauer')
        if st < 2:
            for (t0, t1), z, mat in (((t, .99), .55, 'marmor'),):  # Sockelstufe zum Hof
                e = [q(t0, i), q(t0, i + 1), q(t1, i + 1), q(t1, i)]
                N.flaeche([(*e[3], z), (*e[2], z), (*e[1], z), (*e[0], z)], mat)
                N.flaeche([(*e[3], UNTEN), (*e[2], UNTEN), (*e[2], z), (*e[3], z)], mat)
        for k, (t0, z0, t1, z1) in enumerate(platten):
            R = (0., .16, .84, 1.) if st < 2 else (0., 1.)
            H = lambda j, s: (*q(t0 + (t1 - t0) * s, j), z0 + (z1 - z0) * s)
            w = math.hypot(z0 - z1, math.dist(H(i, 0.), H(i, 1.)))
            for j, (s0, s1) in enumerate(zip(R, R[1:])):
                f = [H(i, s1), H(i + 1, s1), H(i + 1, s0), H(i, s0)]
                uv = [(0., -s1 * w / 1.9), (L / 1.9, -s1 * w / 1.9), (L / 1.9, -s0 * w / 1.9), (0., -s0 * w / 1.9)]
                m = 'gruen' if st < 2 and j != 1 else 'orange'
                N.flaeche(f if k >= 2 else f[::-1], m, uv=uv if k >= 2 else uv[::-1])
            f = [H(i, 1.), H(i + 1, 1.)]
            f = [(*f[0][:2], z1 - .22), (*f[1][:2], z1 - .22), (*f[1][:2], z1 + .03), (*f[0][:2], z1 + .03)]
            N.flaeche(f if k >= 2 else f[::-1], 'weiss')
            if st < 2 and k in (1, 3):  # Untersicht
                g = [(*q(0. if k == 1 else .62, i), h - .2), (*q(0. if k == 1 else .62, i + 1), h - .2), f[1], f[0]]
                N.flaeche(g if k == 3 else g[::-1], 'rot')
        if st < 2:
            F, _ = rahmen(q(.5, i), q(.5, i + 1))
            quaderz(N, F, -L / 2, L / 2, -.17, .17, first - .15, first + .2, 'weiss', 'ulr')
            n = max(1, round(L / (3.4, 14.)[st]))
            for k in range(n + 1):
                x, y = (q(.93, i)[e] + (q(.93, i + 1)[e] - q(.93, i)[e]) * (k + .02) / (n + .04) for e in (0, 1))
                pfeiler(N, x, y, .5, h - .3, .27, max(st, 1), 'mauer', 'mauer')
            if bilder and st == 0:
                n = max(1, round(L / 1.9))
                for k in range(n):  # Reihe sitzender Buddhas auf Sockeln
                    x, y = (q(.71, i)[e] + (q(.71, i + 1)[e] - q(.71, i)[e]) * (k + .5) / n for e in (0, 1))
                    N.dreh([(.62, .55), (.55, 1.25)], 'marmor', n=4, mitte=(x, y))
                    N.dreh([(.52, 1.25), (.50, 1.45), (.27, 1.6), (.31, 2.0), (.10, 2.15), (.155, 2.32), (.13, 2.5), (.0, 2.8)], 'gold', n=6, mitte=(x, y), zu=False)
    for i, s in ((0, 1), (-1, -1)):  # Giebelwände an den Enden
        g = [(*q(-.02, i), UNTEN), (*q(1.02, i), UNTEN), (*q(1.02, i), h - .4), (*q(.5, i), first - .1), (*q(-.02, i), h - .4)]
        N.flaeche(g if s > 0 else g[::-1], 'mauer')


def porzellan(N, st, x, y, h, w, mat, grad=0., stein=True):
    """Chedi mit abgetreppten Ecken, Stufensockel, Glocke und langer Ringspitze, ganz mit Porzellan belegt. h Höhe, w halbe Breite des Sockels"""
    G = Gestellt(N, x, y, grad)
    if st > 2:  # ferne Fassung: nur der Umriss
        loft(G, 0., 0., [(w, UNTEN, mat), (w * .93, h * .06, mat), (w * .42, h * .335, mat), (w * .28, h * .52, mat), (w * .14, h * .575, mat), (0., h, mat)], [(1, -1), (1, 1), (-1, 1), (-1, -1)], False)
        return
    um = redent(1., (2 if h > 20 else 1, 1, 0)[st]) if st < 2 else [(1, -1), (1, 1), (-1, 1), (-1, -1)]
    prof = [(w, UNTEN, 'marmor' if stein else mat), (w, h * .055, 'marmor' if stein else mat), (w * .93, h * .056, mat)]
    ran = (5 if h > 20 else 4, 3, 2)[st]
    z0, z1 = h * .056, h * .335
    for i in range(ran):
        a, b = i / ran, (i + 1) / ran
        f = lambda t: w * (.93 - .50 * t)
        za, zb = z0 + (z1 - z0) * a, z0 + (z1 - z0) * b
        if st == 0:
            prof += [(f(a), za + (zb - za) * .28, mat), (f(a) * .90, za + (zb - za) * .40, mat), (f(a) * .90, za + (zb - za) * .62, mat), (f(a) * .97, za + (zb - za) * .74, mat), (f(a) * .97, zb, mat)]
        else:
            prof += [(f(a), za + (zb - za) * .5, mat), (f(b) * 1.02, zb, mat)]
    prof += [(w * .40, z1 + h * .004, mat), (w * .37, h * .40, mat), (w * .27, h * .52, mat), (w * .17, h * .545, mat), (w * .20, h * .555, mat), (w * .15, h * .575, mat)]
    loft(G, 0., 0., prof, um, True, {mat: (1.6, max(1., round(h / 30.)))})
    G.dreh([(w * .15, h * .572)] + ringspitze(h * .575, h, w * .145, (10 if h > 20 else 6, 4, 2)[st]), mat if h > 20 else 'pgold', n=((10 if h > 20 else 6), 5, 4)[st], zu=False)


def _durchhalle(T, st):
    """Nördliche Halle, durch die der Weg führt: Längsachse y, vorn und hinten ein offenes Tor, innen weiße Wände, dunkelroter Himmel"""
    X, y0, y1, hw = 5.0, 31.5, 56., 6.6
    b, hd = 1.75, 4.6  # halbe Torbreite und Höhe
    for s in (-1, 1):
        T.quader(*(sorted((s * X, s * (X - .55)))[0], y0, UNTEN), *(sorted((s * X, s * (X - .55)))[1], y1, hw), 'mauer', ohne='uo')
        if st < 2:
            for k in range(5):
                F = (s * X, y0 + 4.4 + k * (y1 - y0 - 8.8) / 4, s, 0.)
                quaderz(T, F, -.62, .62, 0., .13, 2.2, 4.7, 'gold', 'h')
                quaderz(T, F, -.42, .42, .05, .17, 2.4, 4.5, 'dunkel', 'hlrou')
    for y, s in ((y0, -1), (y1, 1)):
        a, c = sorted((y, y - s * .6))
        for q in (-1, 1):
            T.quader(min(q * X, q * b), a, UNTEN, max(q * X, q * b), c, hw, 'mauer', ohne='uo')
        T.quader(-b, a, hd, b, c, hw, 'mauer', ohne='olr')
        if st < 2:  # vergoldeter Torrahmen mit Spitzgiebel
            F = (0., y, 0., s)
            for q in (-1, 1):
                quaderz(T, F, q * (b + .28) - .26, q * (b + .28) + .26, 0., .22, 0., hd + .3, 'gold', 'uh')
            quaderz(T, F, -b - .6, b + .6, 0., .26, hd + .05, hd + .55, 'gold', 'h')
            P = lambda u, z, v: (-F[3] * u, y + s * v, z)
            for f in ([P(-b - .5, hd + .55, .16), P(b + .5, hd + .55, .16), P(0., hd + 2.6, .16)],):
                T.flaeche(f, 'gold')
    T.flaeche([(-X, y0, hw - .1), (-X, y1, hw - .1), (X, y1, hw - .1), (X, y0, hw - .1)], 'rot')
    laengen = [(8.0, 8.0), (11.5, 11.5), (15.4, 15.4)]
    D = Gestellt(T, 0., (y0 + y1) / 2)
    thaidach(D, st, 6.6, 6.3, 7.8, laengen, .7, spitze=1.8)
    for s in (-1, 1):  # Vorhallen: Pfeiler, Weg dazwischen frei
        for x in (-5.6, -2.7, 2.7, 5.6):
            pfeiler(D, x, s * 14.6, UNTEN, 4.6 if abs(x) > 3 else 6., .34, max(st, 1), 'mauer', 'mauer')


def _pho(M, st):
    """Wandelgänge, Hallen und Ubosot"""
    N = M.netz('pho%d' % st)
    T = Gestellt(N, *MITTE, DREH)
    for P in INNEN:
        _gang(T, st, P, 4.3, 4.6, 8.4, bilder=True)
    for P in AUSSEN:
        _gang(T, st, P, 2.4, 3.7, 6.0)
    for P in WEIT:
        _gang(T, min(st + 1, 2), P, 4., 4.4, 7.8)
    _durchhalle(T, st)
    for y, x, g in ((0., -54., 90.), (0., 53., 90.), (-44., 0., 0.)):  # die drei übrigen Hallen in den Achsen
        _halle(Gestellt(N, *MITTE, DREH), 2 if st and g else st, x, y, g, 5.6, 12.5 if g else 13., 6.0, 8.0, (4.6, 1.6, -.8), feld='orange')
    # Ubosot auf Marmorterrasse mit weißer Brüstung
    T.quader(-25., -16.2, UNTEN, 25., 16.2, 1.5, 'marmor', ohne='u')
    if st < 2:
        for a, b in (((-25., -16.2), (25., -16.2)), ((25., -16.2), (25., 16.2)), ((25., 16.2), (-25., 16.2)), ((-25., 16.2), (-25., -16.2))):
            F, L = rahmen(a, b)
            quaderz(T, F, -L / 2, L / 2, -.35, 0., 1.5, 2.6, 'mauer', 'u')
            for k in range(round(L / 4.) + 1):
                u = -L / 2 + L * k / round(L / 4.)
                quaderz(T, F, u - .22, u + .22, -.40, .06, 1.5, 3.0, 'mauer', 'u')
    _halle(Gestellt(N, *MITTE, DREH, 1.), st, 0., 0., 90., 10.6, 20.5, 9.4, 11.6, (7.6, 3.0, -.8), feld='orange', spitze=2.4)
    return N


NAH = [(-1., -1.), (-7., 17.), (6., 23.), (17., 32.), (15., 55.), (20., 67.), (41., 71.), (61., 72.), (77., 65.), (97., 60.)]  # so läuft die Strecke


def _chedis(M, st):
    N = M.netz('phochedis%d' % st)
    weit = lambda x, y: min(math.dist((x, y), (p[0] + (q[0] - p[0]) * t / 8, p[1] + (q[1] - p[1]) * t / 8)) for p, q in zip(NAH, NAH[1:]) for t in range(9))
    for i, (x, y) in enumerate(KLEIN):
        if weit(x, y) < 2.9:  # stünde auf dem Weg
            continue
        porzellan(N, (0 if weit(x, y) < 12. else 1 if weit(x, y) < 20 else 2) if st == 0 else 2 if st == 1 and weit(x, y) < 14. else 3, x, y, 8.6 + .5 * (i % 3), 1.5, ('pweiss', 'pgelb', 'pweiss', 'pgruen')[i % 4], DREH)
    c, s = math.cos(math.radians(DREH)), math.sin(math.radians(DREH))
    for x, y in GRUPPEN:
        porzellan(N, st + 1, x, y, 14.5, 2.9, 'pweiss', DREH)
        for a, b in ((4.6, 0.), (-4.6, 0.), (0., 4.6), (0., -4.6)):
            porzellan(N, 2 + (st > 0), x + a * c - b * s, y + a * s + b * c, 9.5, 1.5, 'pgelb', DREH)
    for (x, y), mat in GROSS:
        porzellan(N, st, x, y, 42., 8.6, mat, DREH)
    # weiße Mauer um die großen Chedis, mit Ziegelkappe
    W = [(-45., -62.), (-45., -57.), (-48., -40.), (-59.5, -11.), (-64., 0.), (-69., 9.5), (-82., 5.), (-91., -7.)]
    for a, b in zip(W, W[1:]):
        F, L = rahmen(a, b)
        quaderz(N, F, -L / 2, L / 2, -.7, 0., UNTEN, 3.6, 'mauer', 'ulr')
        for q in (-1, 1):
            P = lambda u, v, z: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)
            f = [P(-L / 2, -.35 + q * .75, 3.5), P(L / 2, -.35 + q * .75, 3.5), P(L / 2, -.35, 4.4), P(-L / 2, -.35, 4.4)]
            N.flaeche(f if q > 0 else f[::-1], 'orange')
    return N


RING = [(-98., -52.), (-40., -92.), (0., -86.), (52., -76.), (96., -58.), (130., -44.), (112., 26.), (100., 62.), (84., 84.), (56., 78.), (20., 76.), (-18., 68.), (-42., 60.), (-74., 50.), (-78., 14.), (-96., 4.)]


def chedis(lib, aus):
    M = MalA('wat-pho-chedis', lib, aus, name='Wat Pho, die Chedis', gross=3., atlas=(2048, 1024, 512))
    _farben(M)
    M.foto('pgold', 'asien_prang', 1.6, hell=.27, farbe=(1.12, 1.0, .66), rau=.6, bild=True, schmutz=.25, var=.10, streifen=.2, patina=0., kante=0., dichte=.45)
    for st in (0, 1, 2):
        M.stufe(st, _chedis(M, st), kaefig=(.12, .5, 1.4)[st])
    w = welt(*PHO)
    M.fertig(*PHO, name_lokal='วัดโพธิ์', sicht=4000, hoehe=HOCH, grund=[w(*p) for p in RING[:3]])


def pho(lib, aus):
    M = MalA('wat-pho', lib, aus, name='Wat Pho', gross=4., atlas=(2048, 2048, 1024))
    _farben(M)
    M.foto('pgold', 'asien_prang', 1.6, hell=.27, farbe=(1.12, 1.0, .66), rau=.6, bild=True, schmutz=.25, var=.10, streifen=.2, patina=0., kante=0., dichte=.45)
    for st in (0, 1, 2):
        M.stufe(st, _pho(M, st), kaefig=(.12, .5, 1.4)[st])
    w = welt(*PHO)
    ring = RING
    t = lambda x, y: [round(MITTE[0] + x * math.cos(math.radians(DREH)) - y * math.sin(math.radians(DREH)), 2), round(MITTE[1] + x * math.sin(math.radians(DREH)) + y * math.cos(math.radians(DREH)), 2)]
    M.fertig(*PHO, wikidata='Q1068436', name_lokal='วัดโพธิ์', deckt=['wat-pho'], sicht=4000, licht=[1.9, 1.8, 1.55], grund=[w(*p) for p in ring], enge=[{'a': t(-.6, 28.), 'b': t(-.6, 59.), 'frei': 1.6, 'hoch': 4.2}], hoehe=HOCH, eben=[grund_eben([w(*p) for p in ring], HOCH, 2., 14.), STREIFEN['bk_pho'], STREIFEN['bk_nord']])


ALLE = {'pho': pho, 'chedis': chedis}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
