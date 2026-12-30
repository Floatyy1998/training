# Wahrzeichen Singapur, dritter Teil: Helixbrücke. Sechs äußere und fünf innere gegenläufige Rohre um den Steg, Aussichtskanzeln zur Bucht, umgekehrte Dreibeine auf Pfahlköpfen. Mittellinie aus der Karte (OSM, ODbL), Maße aus Beschreibungen (Rohr 273 mm, Außenmaß 10,8 m, Steg 6 m), Formen nach Fotos.
# Achsen: x nach Osten, y nach Norden, z oben, Meter; z = 0 ist der Belag des Stegs. Aufruf: blender -b --factory-startup -P mark_helix.py -- <Texturensammlung> <Ausgabeordner> helix
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_pudong import GLAS, METALL  # noqa: E402
from mark_streifen import STREIFEN  # noqa: E402
from mark_teile_asien import MalA, arbeite, welt  # noqa: E402

ORT = (1.2875, 103.8605, 0.)
LINIE = [(-20.4, 158.5), (-8.9, 128.3), (1.5, 97.5), (2.8, 92.4), (8.6, 63.2), (12., 42.2), (12.6, 26.4), (13.5, 9.1), (12.2, -23.7), (9.1, -38.7), (6.1, -53.6), (-.8, -76.9), (-3.4, -84.8), (-10.4, -100.5), (-17.9, -117.9), (-27.4, -134.5)][::-1]  # von Süden nach Norden: Bucht links
RA, RI, ACHSE, HALB = 5.27, 4.45, 2.7, 3.0  # Halbmesser außen, innen, Achse über dem Belag, halbe Stegbreite
GANG_A, GANG_I = 58., -48.  # Meter je Umdrehung
WASSER = -7.2


def _glatt(P, je=6):
    """Linienzug als weiche Kurve (Catmull-Rom), gleichmäßig nach Länge abgetastet"""
    Q = [P[0]] + P + [P[-1]]
    r = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(je):
            t = k / je
            r.append(tuple(.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in (0, 1)))
    r.append(P[-1])
    s = [0.]
    for a, b in zip(r, r[1:]):
        s.append(s[-1] + math.dist(a, b))
    return r, s


KURVE, WEG = _glatt(LINIE)
LANG = WEG[-1]


def _bei(s):
    """Punkt und Richtung bei s Metern"""
    s = max(0., min(LANG, s))
    i = max(1, next((i for i, w in enumerate(WEG) if w >= s), len(WEG) - 1))
    a, b = KURVE[i - 1], KURVE[i]
    t = (s - WEG[i - 1]) / (WEG[i] - WEG[i - 1])
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def _rahmen(s):
    (x0, y0), (x1, y1) = _bei(s - 3.), _bei(s + 3.)
    l = math.hypot(x1 - x0, y1 - y0)
    return (*_bei(s), (x1 - x0) / l, (y1 - y0) / l)


def P3(s, u, z):
    """u quer zum Weg nach rechts (Osten), z hoch"""
    x, y, tx, ty = _rahmen(s)
    return (x + ty * u, y - tx * u, z)


def _schlauch(N, P, r, n, mat):
    """Rohr entlang eines Linienzugs, r Zahl oder je Punkt"""
    R = []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        t = [b[k] - a[k] for k in range(3)]
        l = math.sqrt(sum(e * e for e in t)) or 1.
        t = [e / l for e in t]
        h = (0., 0., 1.) if abs(t[2]) < .9 else (1., 0., 0.)
        u = (t[1] * h[2] - t[2] * h[1], t[2] * h[0] - t[0] * h[2], t[0] * h[1] - t[1] * h[0])
        l = math.sqrt(sum(e * e for e in u))
        u = [e / l for e in u]
        v = (u[1] * t[2] - u[2] * t[1], u[2] * t[0] - u[0] * t[2], u[0] * t[1] - u[1] * t[0])
        q = r[i] if isinstance(r, (list, tuple)) else r
        R.append([tuple(p[k] + (u[k] * math.cos(2 * math.pi * e / n) + v[k] * math.sin(2 * math.pi * e / n)) * q for k in range(3)) for e in range(n)])
    for A, B in zip(R, R[1:]):
        for e in range(n):
            j = (e + 1) % n
            N.flaeche([A[j], A[e], B[e], B[j]], mat)


KANZELN = [46., 92., 140., 188., 234.]
PFEILER = [42., 107., 172., 237.]


def _offen(p, q):
    """Öffnung nach Osten: Hier zweigt der Verbindungssteg zur Bayfront-Brücke ab, die Strecke läuft hindurch"""
    x, y, z = ((p[k] + q[k]) / 2 for k in range(3))
    return -50.5 < y < -32.5 and x > 9.4 + (y + 41.) * .14 and -.4 < z < 3.5


def _rohre(N, P, r, n, mat):
    """Rohr, das an der Öffnung aussetzt"""
    teil = [P[0]]
    for a, b in zip(P, P[1:]):
        if _offen(a, b):
            if len(teil) > 1:
                _schlauch(N, teil, r, n, mat)
            teil = [b]
        else:
            teil.append(b)
    if len(teil) > 1:
        _schlauch(N, teil, r, n, mat)


def _wendel(s, r, gang, ph):
    """Punkt auf einer Schraubenlinie; an den Enden öffnet sich das Rohrbündel nicht, es wird abgeschnitten"""
    w = 2 * math.pi * s / gang + ph
    return P3(s, math.cos(w) * r, ACHSE + math.sin(w) * r)


def _helix(M, st):
    N = M.netz('helix%d' % st)
    schritt, n = (3.2, 7.4, 9.6)[st], (5, 3, 3)[st]
    m = round(LANG / schritt)
    S = [LANG * i / m for i in range(m + 1)]
    for k in range(6):
        _rohre(N, [_wendel(s, RA, GANG_A, 2 * math.pi * k / 6) for s in S], (.137, .15, .19)[st], n, 'stahl')
    for k in range(5):
        _rohre(N, [_wendel(s, RI, GANG_I, 2 * math.pi * k / 5) for s in S], (.137, .15, .19)[st], n, 'stahl')
    # Spanten: dünne Stäbe zwischen innerem und äußerem Bündel, Ringe aus Zugstäben
    ab = (2.75, 8.25)[st] if st < 2 else 0
    if ab:
        q = round(LANG / ab)
        for i in range(q + 1):
            s = LANG * i / q
            for k in range(6):
                w = 2 * math.pi * s / GANG_A + 2 * math.pi * k / 6
                a = P3(s, math.cos(w) * RA, ACHSE + math.sin(w) * RA)
                for d in ((-.42, .42) if st == 0 else (.42,)):
                    b = P3(s, math.cos(w + d) * RI, ACHSE + math.sin(w + d) * RI)
                    if _offen(a, b):
                        continue
                    _schlauch(N, [a, b], .045 if st == 0 else .07, 3, 'stahl')
                if st == 0:
                    _schlauch(N, [P3(s, math.cos(w + .42) * RI, ACHSE + math.sin(w + .42) * RI), P3(s, math.cos(w + math.pi / 3 - .42) * RI, ACHSE + math.sin(w + math.pi / 3 - .42) * RI)], .035, 3, 'stahl')
    # Steg: Platte, dunkler Belag, Glasbrüstung mit Handlauf
    T = S if st < 2 else S[:-1:2] + S[-1:]
    for a, b in zip(T, T[1:]):
        if b - a < .1:
            continue
        N.flaeche([P3(a, HALB, 0.), P3(b, HALB, 0.), P3(b, -HALB, 0.), P3(a, -HALB, 0.)], 'belag')
        N.flaeche([P3(a, -HALB, -.35), P3(b, -HALB, -.35), P3(b, HALB, -.35), P3(a, HALB, -.35)], 'stahl')
        for q in (1, -1):
            f = [P3(a, q * HALB, -.35), P3(b, q * HALB, -.35), P3(b, q * HALB, .06), P3(a, q * HALB, .06)]
            N.flaeche(f if q > 0 else f[::-1], 'stahl')
            if st < 2 and not _offen(P3(a, q * HALB, 1.), P3(b, q * HALB, 1.)):
                g = [P3(a, q * (HALB - .06), .1), P3(b, q * (HALB - .06), .1), P3(b, q * (HALB - .06), 1.12), P3(a, q * (HALB - .06), 1.12)]
                N.flaeche(g, 'glas'), N.flaeche([(p[0] + .01, p[1], p[2]) for p in g[::-1]], 'glas')
    for q in (1, -1):
        if st < 2:
            _rohre(N, [P3(s, q * (HALB - .06), 1.16) for s in T], .04, 3, 'stahl')
    # Schattendächer aus Lochblech und Glas: Streifen auf der inneren Schale, abschnittsweise
    for i in range(12):
        s0 = 8. + i * (LANG - 16.) / 12
        s1 = s0 + 14.
        k = (5, 3, 2)[st]
        W = [math.radians(28. + 100. * e / k + (24. if i % 2 else 0.)) for e in range(k + 1)]
        for a, b in ((s0, (s0 + s1) / 2), ((s0 + s1) / 2, s1)):
            for w0, w1 in zip(W, W[1:]):
                f = [P3(a, math.cos(w0) * 4.25, ACHSE + math.sin(w0) * 4.25), P3(b, math.cos(w0) * 4.25, ACHSE + math.sin(w0) * 4.25), P3(b, math.cos(w1) * 4.25, ACHSE + math.sin(w1) * 4.25), P3(a, math.cos(w1) * 4.25, ACHSE + math.sin(w1) * 4.25)]
                N.flaeche(f, 'dach'), N.flaeche(f[::-1], 'dach')
    # Aussichtskanzeln zur Bucht (Westen): runde Plattform mit Glasbrüstung auf Kragarmen
    for s in KANZELN:
        x, y, _ = P3(s, -8.6, 0.)
        k = (24, 14, 8)[st]
        N.dreh([(1.6, -1.5), (4.9, -.45), (5.15, -.45), (5.15, .06), (0., .06)], 'stahl', n=k, mitte=(x, y), zu=False)
        N.dreh([(5.0, .07), (0., .07)], 'belag', n=k, mitte=(x, y), zu=False)
        if st < 2:
            N.dreh([(5.0, .1), (5.05, 1.15)], 'glas', n=k, mitte=(x, y), zu=False)
            N.dreh([(4.98, 1.15), (4.98, .1)], 'glas', n=k, mitte=(x, y), zu=False)
            N.dreh([(5.08, 1.1), (5.12, 1.2), (4.95, 1.2)], 'stahl', n=k, mitte=(x, y), zu=False)
        for d in (-2.4, 2.4):
            _schlauch(N, [P3(s + d * .6, -8.4, -1.0), P3(s + d, -2.6, -1.9)], .16, (5, 3, 3)[st], 'stahl')
    # Träger unter dem Steg: zwei Gurte
    for q in (1, -1):
        _schlauch(N, [P3(s, q * 1.7, -2.0) for s in T], .16, 3, 'stahl')
    # Pfeiler: umgekehrte Dreibeine auf flachen Pfahlköpfen im Wasser
    for s in PFEILER:
        for q in (1, -1):
            for d in (-9., 0., 9.):
                _schlauch(N, [P3(s + d * .16, q * 1.4, WASSER + 1.), P3(s + d, q * (2.4 if d else 3.6), -2.0)], [.30, .22], (8, 5, 3)[st], 'stahl')
        ecken = [P3(s + a, b, 0.)[:2] for a, b in ((-3.2, 5.4), (-1.9, 6.6), (1.9, 6.6), (3.2, 5.4), (3.2, -5.4), (1.9, -6.6), (-1.9, -6.6), (-3.2, -5.4))]
        for a, b in zip(ecken, ecken[1:] + ecken[:1]):
            N.flaeche([(*a, WASSER - 4.), (*b, WASSER - 4.), (*b, WASSER + 1.1), (*a, WASSER + 1.1)], 'beton')
        N.flaeche([(*p, WASSER + 1.1) for p in ecken], 'beton')
    # Widerlager an beiden Ufern
    for s, a in ((0., 5.), (LANG, -5.)):
        e = sorted((s - math.copysign(1.5, a), s + a))
        r = [P3(e[0], HALB + 1.2, 0.)[:2], P3(e[1], HALB + 1.2, 0.)[:2], P3(e[1], -HALB - 1.2, 0.)[:2], P3(e[0], -HALB - 1.2, 0.)[:2]]
        for p, q in zip(r, r[1:] + r[:1]):
            N.flaeche([(*p, WASSER - 4.), (*q, WASSER - 4.), (*q, -.36), (*p, -.36)], 'beton')
        N.flaeche([(*p, -.36) for p in r], 'beton')
    return N


def helix(lib, aus):
    M = MalA('helix-bridge', lib, aus, name='Helixbrücke', gross=2.4, atlas=(2048, 1024, 512))
    M.farbton('stahl', (.42, .42, .425), rau=.34, schmutz=.12, var=.05, streifen=.1, kante=0., dichte=.7)
    M.foto('belag', 'plastered_wall', 3., einfarbig=True, hell=.20, farbe=(1.08, 1., .92), rau=.9, schmutz=.35, var=.10, streifen=0., patina=0., kante=0., dichte=.5)
    M.farbton('glas', (.80, .88, .90), rau=.08, glanz=1., schmutz=0., var=.03, streifen=0., kante=0., dichte=.4, durch=.13)
    M.farbton('dach', (.72, .76, .78), rau=.45, schmutz=.1, var=.08, streifen=.1, kante=0., dichte=.4, durch=.42)
    M.foto('beton', 'plastered_wall', 3.5, einfarbig=True, hell=.36, farbe=(1.02, 1., .94), rau=.95, schmutz=.45, var=.10, streifen=.4, patina=0., kante=.01, dichte=.5)
    for st in (0, 1, 2):
        M.stufe(st, _helix(M, st), kaefig=(.05, .10, .22)[st])
    w = welt(*ORT)
    band = [P3(s, 6.2, 0.) for s in range(0, int(LANG) + 1, 28)] + [P3(s, -6.2, 0.) for s in range(int(LANG), -1, -28)]
    M.fertig(*ORT, wikidata='Q1475498', name_lokal='The Helix', deckt=['helix-bridge', 'the-helix', 'helix'], hoehe=8.5, eben=[STREIFEN['sg_bruecke']], eigen=[[w(p[0], p[1]) for p in band]], sicht=3000, front=270., grund=[w(p[0], p[1]) for p in band])


ALLE = {'helix': helix}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
