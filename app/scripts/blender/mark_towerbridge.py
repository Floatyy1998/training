# London: Tower Bridge. Zwei gotische Türme mit vier Rundtürmchen, Laufgänge oben, hellblaue Ketten mit rot-weißen Scheiben, Pfeiler, Klappen und die beiden Tortürme an den Ufern.
# Achsen: +y nach Norden über die Brücke (Kompass 23 Grad), +x flussab (Osten); z = 0 Fahrbahn an den Türmen. Fahrbahn, Brüstung und Träger der Seitenfelder baut das Brückensystem (worldbridgetyp.ts, TOWER).
# Lage der Türme und Pfeiler aus der Karte, Höhen aus dem Foto Crossing_Tower_Bridge (20,5 Bildpunkte je Meter), Tiefe der Türme aus zwei Schrägaufnahmen gerechnet.
# Aufruf: blender -b --factory-startup -P mark_towerbridge.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import weltpunkt  # noqa: E402
from mark_dresden import stufe  # noqa: E402

C = 41.1                                                         # Mitte eines Turms ab Brückenmitte
TX, TY, TR = 8.2, 6.0, 1.77                                      # Türmchen: Mitte und Halbmesser
WX, WY = 8.9, 6.7                                                # Wandflächen ab Turmmitte
KX = 8.95                                                        # Ebene der Ketten, genau über der Brüstung
SCHEIBE = (107.3, 3.2)                                           # Bolzen mit der roten Scheibe
TOR = 137.7                                                      # Mitte des Torturms am Ufer
P0 = 10.6                                                        # halbe Pfeilerbreite längs der Brücke
BAND = [(12.9, 13.4, .2), (14.8, 15.25, .26), (21.6, 22.0, .24), (22.9, 23.3, .2), (29.0, 29.4, .26), (30.1, 30.5, .2)]


class Bau:
    """Eine Stufe des Modells. s = -1: diese Hälfte wird danach um 180 Grad gedreht (Südseite), die Abwickelrichtungen drehen mit"""

    def __init__(self, M, st):
        self.M, self.st, self.N, self.s = M, st, M.netz('towerbridge%d' % st), 1

    def q(self, p, mat, uv=None, **kw):
        self.N.flaeche(p, mat, uv=uv, **kw)

    def lage(self, a, b):
        """P(u, z, v): u Meter von a nach b, z hoch, v nach außen (rechts der Laufrichtung)"""
        l = math.dist(a, b)
        dx, dy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
        return lambda u, z, v=0.: (a[0] + dx * u + dy * v, a[1] + dy * u - dx * v, z)

    def plan(self, a, b):
        return self.M.plan((self.s * (b[1] - a[1]), self.s * (a[0] - b[0]), 0.))

    def klotz(self, P, u0, u1, z0, z1, v0, v1, mat, ohne='hu'):
        """Kasten vor einer Wand. ohne: v vorn, h hinten, l links, r rechts, o oben, u unten"""
        k = {'v': [(u0, z0, v1), (u1, z0, v1), (u1, z1, v1), (u0, z1, v1)], 'h': [(u1, z0, v0), (u0, z0, v0), (u0, z1, v0), (u1, z1, v0)], 'l': [(u0, z0, v0), (u0, z0, v1), (u0, z1, v1), (u0, z1, v0)],
             'r': [(u1, z0, v1), (u1, z0, v0), (u1, z1, v0), (u1, z1, v1)], 'o': [(u0, z1, v1), (u1, z1, v1), (u1, z1, v0), (u0, z1, v0)], 'u': [(u0, z0, v0), (u1, z0, v0), (u1, z0, v1), (u0, z0, v1)]}
        for n, p in k.items():
            if n not in ohne:
                self.q([P(*e) for e in p], mat)

    def stab(self, p, r, b, h, mat, quer=(1., 0., 0.), seiten='abcd'):
        """Balken von p nach r: b breit in Richtung quer, h hoch"""
        d = [r[i] - p[i] for i in range(3)]
        l = math.sqrt(sum(x * x for x in d)) or 1.
        d = [x / l for x in d]
        n = (quer[1] * d[2] - quer[2] * d[1], quer[2] * d[0] - quer[0] * d[2], quer[0] * d[1] - quer[1] * d[0])
        e = lambda o, a, c: tuple(o[i] + quer[i] * a * b / 2 + n[i] * c * h / 2 for i in range(3))
        for k, (a, c, f, g) in zip('abcd', ((-1, 1, 1, 1), (1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1))):
            if k in seiten:
                self.q([e(p, a, c), e(r, a, c), e(r, f, g), e(p, f, g)], mat)


def bogen(w, zs, n, h=None):
    """Punkte eines Rundbogens der halben Breite w über dem Kämpfer zs, von links nach rechts"""
    return [(-w * math.cos(math.pi * i / n), zs + (h or w) * math.sin(math.pi * i / n)) for i in range(n + 1)]


def bogenring(B, P, u, zs, w0, w1, v, mat, n, fuss=None):
    """Profilierter Bogen vor der Wand, auf Wunsch mit geraden Stücken bis zum Fuß"""
    i, a = bogen(w0, zs, n), bogen(w1, zs, n)
    if fuss is not None:
        i, a = [(-w0, fuss)] + i + [(w0, fuss)], [(-w1, fuss)] + a + [(w1, fuss)]
    for k in range(len(i) - 1):
        B.q([P(u + i[k][0], i[k][1], v), P(u + i[k + 1][0], i[k + 1][1], v), P(u + a[k + 1][0], a[k + 1][1], v), P(u + a[k][0], a[k][1], v)], mat)
        B.q([P(u + a[k][0], a[k][1], v), P(u + a[k + 1][0], a[k + 1][1], v), P(u + a[k + 1][0], a[k + 1][1], 0), P(u + a[k][0], a[k][1], 0)], mat)
        B.q([P(u + i[k + 1][0], i[k + 1][1], v), P(u + i[k][0], i[k][1], v), P(u + i[k][0], i[k][1], 0), P(u + i[k + 1][0], i[k + 1][1], 0)], mat)


def fenster(B, P, u, z, b, h, n=2, quer=1, v=0., spitz=False, zahn=True):
    """Fenster mit weißem Steinrahmen, n Bahnen und Querhölzern, an den Seiten versetzte helle Quader"""
    if B.st == 2:
        return
    w, r, k = b / 2, .2, b * .55 if spitz else 0.
    kopf = [(w, z + h - k), (w * .55, z + h - k * .3), (0, z + h), (-w * .55, z + h - k * .3), (-w, z + h - k)] if spitz else [(w, z + h), (-w, z + h)]
    glas = [(-w, z), (w, z)] + kopf
    if B.st == 1:
        B.q([P(u - w - r, z - r, v + .05), P(u + w + r, z - r, v + .05), P(u + w + r, z + h + r, v + .05), P(u - w - r, z + h + r, v + .05)], 'stein')
        return B.q([P(u + x, y, v + .09) for x, y in glas], 'glas')
    B.q([P(u + x, y, v + .02) for x, y in glas], 'glas')
    a = v + .17
    for x0, x1, z0, z1, o in ((-w - r, -w, z - r, z + h + r, 'h'), (w, w + r, z - r, z + h + r, 'h'), (-w, w, z - r - .06, z, 'hlr'), (-w, w, z + h, z + h + r, 'hlr')):
        B.klotz(P, u + x0, u + x1, z0, z1, v, a, 'stein', o)
    if spitz:                                                    # Zwickel über dem Spitzbogen
        for s in (1, -1):
            e = [(s * x, y) for x, y in ((w, z + h - k), (w, z + h), (0, z + h), (w * .55, z + h - k * .3))]
            B.q([P(u + x, y, a - .05) for x, y in (e if s > 0 else e[::-1])], 'stein')
    B.klotz(P, u - w - r - .12, u + w + r + .12, z + h + r, z + h + r + .14, v, a + .12, 'stein', 'h')
    for i in range(1, n):
        x = u - w + b * i / n
        B.klotz(P, x - .06, x + .06, z, z + h - (k * .5 if spitz else 0), v, a - .05, 'stein', 'huo')
    for i in range(1, quer + 1):
        y = z + (h - k) * i / (quer + 1)
        B.klotz(P, u - w, u + w, y - .05, y + .05, v, a - .06, 'stein', 'hlr')
    if zahn:
        m = max(2, round(h / .85))
        for i in range(0, m, 2):
            if n < 4:
                for s in (-1, 1):
                    x = u + s * (w + r + .16)
                    B.q([P(x - .16, z + h * i / m, v + .06), P(x + .16, z + h * i / m, v + .06), P(x + .16, z + h * (i + 1) / m, v + .06), P(x - .16, z + h * (i + 1) / m, v + .06)], 'stein')


def erker(B, P, u, w, z0, z1, v=.85, fuss=1.1):
    """Balkon auf einer Konsole, die Brüstung mit Feldern"""
    if B.st == 2:
        return
    B.klotz(P, u - w, u + w, z0, z1, 0, v, 'stein', 'hu')
    B.q([P(u - w * .8, z0 - fuss, .05), P(u + w * .8, z0 - fuss, .05), P(u + w, z0, v), P(u - w, z0, v)], 'stein')
    for s in (-1, 1):
        B.q([P(u + s * w, z0, v), P(u + s * w * .8, z0 - fuss, .05), P(u + s * w, z0, 0)][::-s], 'stein')
    if B.st == 0:
        n = max(2, round(2 * w / .8))
        for i in range(n):
            x, d = u - w + 2 * w * (i + .5) / n, w / n * .62
            B.q([P(x - d, z0 + .3, v + .01), P(x + d, z0 + .3, v + .01), P(x + d, z1 - .3, v + .01), P(x - d, z1 - .3, v + .01)], 'schatten')
        B.klotz(P, u - w - .1, u + w + .1, z1, z1 + .16, 0, v + .1, 'stein', 'h')
        B.klotz(P, u - w - .06, u + w + .06, z0 - .12, z0 + .06, 0, v + .06, 'stein', 'h')


def giebel(B, P, u, w, z0, zs, z1, tief):
    """Ziergiebel aus hellem Stein vor dem Dach, zwei Spitzbogenfenster, dahinter ein kleines Schieferdach"""
    p = lambda x, z, v=.3: P(u + x, z, v)
    B.q([p(-w, z0), p(w, z0), p(w, zs), p(0, z1), p(-w, zs)], 'stein')
    for s in (-1, 1):
        B.q([p(s * w, z0), p(s * w, z0, -tief), p(s * w, zs, -tief), p(s * w, zs)][::s], 'stein')
        B.N.schraeg([p(s * w, zs), p(s * w, zs, -tief), p(0, z1, -tief), p(0, z1)][::s], 'schiefer')
        if B.st == 0:
            l = math.hypot(w, z1 - zs)
            a, b = (s * w, zs), (0., z1)
            nx, nz = s * (z1 - zs) / l * .28, w / l * .28
            e = [(a[0], a[1]), (a[0] + nx, a[1] + nz), (b[0], b[1] + .42), (b[0], b[1])]
            B.q([p(x, z, .42) for x, z in (e[::-1] if s < 0 else e)], 'stein')
            f = [p(a[0] + nx, a[1] + nz, .42), p(b[0], b[1] + .42, .42), p(b[0], b[1] + .42, 0.), p(a[0] + nx, a[1] + nz, 0.)]
            B.q(f if s < 0 else f[::-1], 'stein')
            B.klotz(P, u + s * w - .3, u + s * w + .3, z0, zs + 1.2, .3, .72, 'stein', 'hu')
            x, y, _ = p(s * w, 0, .5)
            B.N.dreh([(.42, zs + 1.2), (.1, zs + 2.6), (.2, zs + 2.75), (0, zs + 3.1)], 'stein', n=4, mitte=(x, y), zu=False)
    if B.st < 2:
        h = (zs - z0) * .86
        for s in (-1, 1):
            fenster(B, P, u + s * w * .42, z0 + .9, w * .52, h, 2, 1, .3, spitz=True, zahn=False)
    if B.st == 0:
        for x, z, r in ((0, zs + (z1 - zs) * .42, .42), (-w * .4, zs + .28, .3), (w * .4, zs + .28, .3)):
            B.q([p(x + r * math.cos(math.tau * i / 8), z + r * math.sin(math.tau * i / 8), .33) for i in range(8)], 'schatten')
        x, y, _ = p(0, 0, .2)
        B.N.dreh([(.16, z1 + .2), (.12, z1 + .9), (.34, z1 + 1.15), (.12, z1 + 1.4), (0, z1 + 1.9)], 'stein', n=4, mitte=(x, y), zu=False)


def zinnen(B, P, u0, u1, z, v=.3, hoch=.85):
    if B.st == 2 or u1 - u0 < 1.:
        return
    B.klotz(P, u0, u1, z, z + .75, -.35, v, 'stein', 'ulr')
    if B.st == 0:
        n = max(1, round((u1 - u0) / 1.45))
        d = (u1 - u0) / n
        for i in range(n):
            m = u0 + d * (i + .5)
            B.klotz(P, m - d * .29, m + d * .29, z + .75, z + .75 + hoch, -.35, v, 'stein', 'u')


def tuermchen(B, x, y):
    st, N = B.st, B.N
    r = TR
    pr = [(r + .28, -.6), (r + .28, 1.1), (r, 1.45)]
    if st == 0:
        for a, b, v in BAND:
            pr += [(r, a), (r + v, a + .08), (r + v, b - .06), (r, b)]
    pr += [(r, 30.5), (r + .16, 31.4), (r + .16, 36.9), (r + .5, 37.3), (r + .5, 37.8), (r - .06, 38.0), (r - .06, 42.2), (r + .3, 42.6), (r + .3, 43.05), (r - .12, 43.2), (.24, 48.2)]
    if st == 0:
        pr += [(.36, 48.35), (.36, 48.55), (.13, 48.7), (.11, 49.5), (.24, 49.6), (0, 50.4)]
    else:
        pr = [(r + .1, -.6), (r + .1, 37.2), (r + .45, 37.5), (r, 38.1), (r, 42.4), (r + .2, 43.), (0, 49.4)] if st == 1 else [(r, -.6), (r, 43.), (0, 49.4)]
    i = next(k for k, p in enumerate(pr) if p[1] >= 42.9)
    n = (8, 7, 4)[st]
    N.dreh(pr[:i + 1], 'quader', n=n, mitte=(x, y), zu=False)
    N.dreh(pr[i:], 'helm', n=n, mitte=(x, y), zu=False)
    if st == 0:
        for d in ((1, 0), (0, 1)):                               # Kreuzarme
            N.quader(x - (.52 if d[0] else .09), y - (.52 if d[1] else .09), 49.55, x + (.52 if d[0] else .09), y + (.52 if d[1] else .09), 49.8, 'stein')
        for k in range(8):                                       # Blendfelder am oberen Geschoss
            w = math.tau * (k + .5) / 8
            c, s, e, d = math.cos(w), math.sin(w), r + .0, .34
            B.q([(x + c * e - s * a, y + s * e + c * a, z) for a, z in ((-d, 38.9), (d, 38.9), (d, 41.3), (0, 41.9), (-d, 41.3))], 'schatten')


def schmuck(B, P, m, innen):
    """Fenster und Erker der Schauseite (über der Fahrbahn), m: Mitte der Wand"""
    if B.st == 2:
        return
    # Erstes Geschoss: fünf Bahnen in der Mitte, daneben je zwei, außen Nischen
    fenster(B, P, m, 16.2, 3.9, 3.5, 5, 2, .25)
    for s in (-1, 1):
        fenster(B, P, m + s * 3.4, 16.2, 1.5, 2.6, 2, 1, 0., zahn=False)
        fenster(B, P, m + s * 5.35, 16.1, .85, 2.9, 1, 0, .1, spitz=True, zahn=False)
        fenster(B, P, m + s * 4.55, 24.7, 1.35, 2.1, 2, 1)
        fenster(B, P, m + s * 1.0, 33.3, 1.25, 2.9, 2, 1, .12, zahn=False)
        fenster(B, P, m + s * 3.1, 33.3, 1.15, 2.9, 2, 1)
        if B.st == 0:
            for z in (28.0, 20.3):                               # kleine Aufsätze über den Seitenfenstern
                x, y, _ = P(m + s * (4.55 if z > 25 else 3.4), 0, .2)
                B.N.dreh([(.28, z - .9), (.3, z - .4), (.08, z + .3), (.2, z + .45), (0, z + .8)], 'stein', n=4, mitte=(x, y), zu=False)
            B.klotz(P, m + s * 2.2 - .16, m + s * 2.2 + .16, 15.3, 23.3, .1, .62, 'stein')
            B.klotz(P, m + s * 2.05 - .14, m + s * 2.05 + .14, 23.3, 29.0, 0, .32, 'stein')
    if B.st == 0:
        n = 14                                                   # Relieffelder unter den Fenstern
        for i in range(n):
            u = m - 5.9 + 11.8 * (i + .5) / n
            B.q([P(u - .3, 14.0, .02), P(u + .3, 14.0, .02), P(u + .3, 14.65, .02), P(u - .3, 14.65, .02)], 'schatten')
        B.klotz(P, m - 6.2, m + 6.2, 13.4, 14.8, 0, .015, 'stein', 'hulro')
    erker(B, P, m, 2.35, 21.4, 23.2)
    erker(B, P, m, 2.3, 30.9, 32.7)
    # Großes Bogenfenster
    w, zs, n = 1.75, 25.9, 8 if B.st == 0 else 4
    B.q([P(m + x, z, .05) for x, z in [(-w, 24.)] + [(w, 24.)] + bogen(w, zs, n)[::-1]], 'glas')
    bogenring(B, P, m, zs, w, w + .42, .3, 'stein', n, 23.9)
    if B.st == 0:
        for i in range(1, 5):
            x = -w + 2 * w * i / 5
            B.klotz(P, m + x - .06, m + x + .06, 24., zs + math.sqrt(w * w - x * x) - .05, 0, .2, 'stein', 'huo')
        for z in (25.0, 25.95):
            B.klotz(P, m - w, m + w, z - .05, z + .05, 0, .18, 'stein', 'hlr')
    if innen and B.st == 0:                                      # Konsolfries und türkise Signalkästen auf der Klappenseite
        for i in range(17):
            u = m - 6.1 + 12.2 * (i + .5) / 17
            B.klotz(P, u - .2, u + .2, 11.9, 12.9, 0, .45, 'quader', 'ho')
        for s in (-1, 1):
            B.klotz(P, m + s * 4.75 - .42, m + s * 4.75 + .42, 10.2, 11.9, 0, .8, 'tuerkis', 'h')
            for t in (-1, 1):
                B.q([P(m + s * 4.75 + t * .55, 11.8, .9), P(m + s * 4.75 + t * .55, 11.8, 0), P(m + s * 4.75, 12.8, 0), P(m + s * 4.75, 12.8, .9)][::t], 'tuerkis')
            B.q([P(m + s * 4.75 - .55, 11.8, .9), P(m + s * 4.75 + .55, 11.8, .9), P(m + s * 4.75, 12.8, .9)], 'tuerkis')


def turm(B):
    N, st = B.N, B.st
    fr = [((TX - .6, C + WY), (-TX + .6, C + WY), False), ((-TX + .6, C - WY), (TX - .6, C - WY), True)]
    m, nb = TX - .6, (10, 6, 3)[st]
    for a, b, innen in fr:
        P, pl = B.lage(a, b), B.plan(a, b)
        l = 2 * m
        N.wand(a, b, -.6, 12.9 if st == 0 else 37.7, 'quader', [dict(u=m, z=-.6, b=10., h=5.7, bogen='rund', fuell=None, tief=WY, fein=nb)], laibung='rippe', plan=pl)
        if st == 0:                                              # oben bossierter Granit, unten und in den Bändern glatte Quader
            N.wand(a, b, 12.9, 37.7, 'bruch', plan=pl)
            for z0, z1, v in BAND + [(28.0, 29.0, .1), (36.9, 37.7, .42)]:
                B.klotz(P, 0, l, z0, z1, 0, v, 'quader', 'hlr')
            for z0, z1, v in ((22.0, 22.9, .06), (29.4, 30.1, .08), (30.5, 32.2, .06)):
                B.klotz(P, 0, l, z0, z1, 0, v, 'quader', 'hlr')
            bogenring(B, P, m, 5.1, 5., 5.35, .22, 'quader', 20, -.6)
            bogenring(B, P, m, 5.1, 5.35, 5.8, .42, 'quader', 20)
            for s in (-1, 1):                                    # Pfeiler mit Aufsatz neben dem Tor
                B.klotz(P, m + s * 6.0 - .5, m + s * 6.0 + .5, -.6, 4.6, 0, 1.0, 'quader', 'hu')
                x, y, _ = P(m + s * 6.0, 0, .5)
                N.dreh([(.7, 4.6), (.6, 5.6), (.66, 5.7), (.1, 7.6), (.2, 7.8), (0, 8.2)], 'stein', n=4, mitte=(x, y), zu=False)
        elif st == 1:
            bogenring(B, P, m, 5.1, 5., 5.8, .35, 'quader', 8)
            for z0, z1, v in ((12.9, 15.2, .2), (21.6, 23.3, .2), (29.0, 30.5, .2)):
                B.klotz(P, 0, l, z0, z1, 0, v, 'quader', 'hlr')
        schmuck(B, P, m, innen)
        for u0, u1 in ((.6, m - 3.2), (m + 3.2, l - .6)):
            zinnen(B, P, u0, u1, 37.7)
        giebel(B, P, m, 2.95, 37.7, 42.6, 45.7, 4.2)
    if st == 0:                                                  # türkise Stahlrippen im Tor
        for k in range(9):
            y, i, a = C - 5.8 + 11.6 * k / 8, bogen(4.72, 5.1, 12), bogen(5.0, 5.1, 12)
            i, a = [(-4.72, 0)] + i + [(4.72, 0)], [(-5., 0)] + a + [(5., 0)]
            for j in range(len(i) - 1):
                p, q, r, t = i[j], i[j + 1], a[j + 1], a[j]
                B.q([(p[0], y - .14, p[1]), (p[0], y + .14, p[1]), (q[0], y + .14, q[1]), (q[0], y - .14, q[1])], 'tuerkis')
                B.q([(p[0], y - .14, p[1]), (q[0], y - .14, q[1]), (r[0], y - .14, r[1]), (t[0], y - .14, t[1])], 'tuerkis')
                B.q([(q[0], y + .14, q[1]), (p[0], y + .14, p[1]), (t[0], y + .14, t[1]), (r[0], y + .14, r[1])], 'tuerkis')
    for a, b in (((WX, C - TY + .8), (WX, C + TY - .8)), ((-WX, C + TY - .8), (-WX, C - TY + .8))):
        P, pl, l = B.lage(a, b), B.plan(a, b), math.dist(a, b)
        N.wand(a, b, -.6, 37.7, 'bruch' if st == 0 else 'quader', plan=pl)
        m2 = l / 2
        if st < 2:
            for z0, z1, v in BAND + [(28.0, 29.0, .1), (36.9, 37.7, .42), (-.6, 1.1, .2)] if st == 0 else ((12.9, 15.2, .2), (21.6, 23.3, .2), (29.0, 30.5, .2)):
                B.klotz(P, 0, l, z0, z1, 0, v, 'quader', 'hlr')
            fenster(B, P, m2, .3, 1.9, 3.0, 2, 1, 0., spitz=True)
            for z, h in ((5.6, 2.6), (9.2, 2.6), (16.6, 3.0), (24.4, 2.7)):
                fenster(B, P, m2, z, 1.7, h, 2, 1)
                for s in (-1, 1):
                    fenster(B, P, m2 + s * 2.55, z, 1.2, h, 2, 1)
            for s in (-1, 1):
                fenster(B, P, m2 + s * .95, 33.3, 1.3, 2.9, 2, 1, .1)
            erker(B, P, m2, 2.2, 30.9, 32.7)
        for u0, u1 in ((.4, m2 - 2.4), (m2 + 2.4, l - .4)):
            zinnen(B, P, u0, u1, 37.7)
        giebel(B, P, m2, 2.2, 37.7, 42.4, 45.4, 4.2)
    # Steiles Schieferdach, oben abgeplattet, mit goldener Krone
    g, h = [(-7.6, C - 5.5), (7.6, C - 5.5), (7.6, C + 5.5), (-7.6, C + 5.5)], [(-2.0, C - 1.05), (2.0, C - 1.05), (2.0, C + 1.05), (-2.0, C + 1.05)]
    B.q([(*p, 37.9) for p in g], 'schiefer')
    for i in range(4):
        N.schraeg([(*g[i], 37.9), (*g[(i + 1) % 4], 37.9), (*h[(i + 1) % 4], 50.6), (*h[i], 50.6)], 'schiefer')
    N.quader(-2.25, C - 1.3, 50.5, 2.25, C + 1.3, 51.1, 'blei')
    e = [(sx * 1.8, C + sy * .95) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if st == 2:
        return N.dreh([(1.5, 51.1), (0, 55.4)], 'gold', n=4, mitte=(0, C), zu=False)
    for i in range(4):
        a, b = e[i], e[(i + 1) % 4]
        k = max(2, round(math.dist(a, b) / .55))
        for t in range(k):                                       # Zackenkranz
            p, q = [(a[0] + (b[0] - a[0]) * x / k, a[1] + (b[1] - a[1]) * x / k) for x in (t, t + 1)]
            o = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            B.q([(*p, 51.1), (*q, 51.1), (*q, 51.6), (*o, 52.25), (*p, 51.6)], 'gold')
            B.q([(*q, 51.1), (*p, 51.1), (*p, 51.6), (*o, 52.25), (*q, 51.6)], 'gold')
        N.dreh([(.14, 51.1), (.14, 52.3), (.28, 52.5), (.08, 52.8), (0, 53.3)], 'gold', n=5 if st == 0 else 3, mitte=a, zu=False)
        d = math.atan2(C - a[1], -a[0])
        B.stab((*a, 51.9), (0, C, 53.9), .14, .14, 'gold', (-math.sin(d), math.cos(d), 0.))
    N.dreh([(.12, 51.1), (.12, 53.9), (.34, 54.1), (.1, 54.4), (.08, 55.), (.22, 55.2), (0, 55.7)], 'gold', n=5 if st == 0 else 3, mitte=(0, C), zu=False)


def laufgang(B):
    """Halber Laufgang von der Mitte bis zum Turm: Gitterträger an beiden Seiten, unten helle Verbände"""
    st, y1 = B.st, C - WY
    for s in (-1, 1):
        x0, x1 = s * 6.6 - 2.9, s * 6.6 + 2.9
        B.q([(x0 + .3, y1, 31.35), (x1 - .3, y1, 31.35), (x1 - .3, 0, 31.35), (x0 + .3, 0, 31.35)], 'creme')
        B.q([(x0, 0, 36.0), (x1, 0, 36.0), (x1, y1, 36.0), (x0, y1, 36.0)], 'blech')
        for x, a in ((x0, -1), (x1, 1)):
            w = lambda y0, ya, z0, z1, mat, v=0., uv=None: B.q([(x + a * v, *p) for p in ([(y0, z0), (ya, z0), (ya, z1), (y0, z1)] if a > 0 else [(ya, z0), (y0, z0), (y0, z1), (ya, z1)])], mat, uv)
            w(0, y1, 31.5, 35.9, 'glas', -.45)                   # verglaster Gang hinter dem Gitter
            for z, h in ((31.5, .7), (35.8, .55)):
                B.stab((x, 0, z), (x, y1, z), .45, h, 'tuerkis')
            u = y1 / 2.9
            w(0, y1, 32.0, 35.4, 'gitter', .05, [(0, 0), (u, 0), (u, 1), (0, 1)] if a > 0 else [(u, 0), (0, 0), (0, 1), (u, 1)])
            if st < 2:
                for k in range(1, 6):
                    y = y1 * k / 5 - (.25 if k == 5 else 0)
                    B.klotz(B.lage((x, y - .3), (x, y + .3)) if a > 0 else B.lage((x, y + .3), (x, y - .3)), 0, .6, 31.3, 36.1 + (.9 if k == 3 else 0), -.2, .3, 'tuerkis', 'hu' if k < 3 else 'h')
        if st == 0:
            n = 9
            for k in range(n):                                   # Kreuzverband an der Unterseite
                ya, yb = y1 * k / n, y1 * (k + 1) / n
                for p, q in (((x0 + .5, ya), (x1 - .5, yb)), ((x1 - .5, ya), (x0 + .5, yb))):
                    B.stab((*p, 31.25), (*q, 31.25), .22, .2, 'creme', (yb - ya, -(q[0] - p[0]), 0.) if False else tuple(v / math.hypot(yb - ya, q[0] - p[0]) for v in (yb - ya, -(q[0] - p[0]))) + (0.,), 'bcd')
                B.stab((x0 + .3, ya, 31.2), (x1 - .3, ya, 31.2), .3, .3, 'creme', (0., 1., 0.), 'bcd')
        if st < 2:                                               # Konsolen am Turm
            for x in (x0 + .6, x1 - .6):
                B.klotz(B.lage((x - .45, y1), (x + .45, y1)), 0, .9, 28.9, 31.2, 0, .9, 'stein', 'ho')
    if st < 2:                                                   # Wappen in der Mitte, außen
        P = B.lage((9.5, -2.1), (9.5, 2.1))
        B.klotz(P, 0, 4.2, 31.4, 36.9, 0, .5, 'tuerkis', 'h')
        B.klotz(P, .5, 3.7, 32.2, 36.6, .5, .62, 'weiss', 'hu')
        if st == 0:
            B.q([P(2.1 + 1.15 * math.cos(math.tau * i / 12), 34.4 + 1.5 * math.sin(math.tau * i / 12), .68) for i in range(12)], 'gold')
            B.q([P(2.1 + .8 * math.cos(math.tau * i / 10), 34.3 + 1.05 * math.sin(math.tau * i / 10), .72) for i in range(10)], 'rot')
            for u in (.25, 3.95):
                x, y, _ = P(u, 0, .3)
                B.N.dreh([(.3, 36.9), (.3, 37.7), (.42, 37.9), (.1, 38.5), (0, 39.)], 'tuerkis', n=6, mitte=(x, y), zu=False)
            x, y, _ = P(2.1, 0, .3)
            B.N.dreh([(1., 36.9), (.7, 37.6), (.85, 38.), (.2, 38.7), (0, 39.4)], 'gold', n=6, mitte=(x, y), sx=.5, zu=False)


def kette(B, x, a, e, so, su, n, haenger):
    """Linse aus zwei Gurten von a nach e (y, z), so und su: Durchhang oben und unten, dazwischen Streben. haenger: Stangen zur Fahrbahn"""
    st = B.st
    f = lambda t, s: (a[0] + (e[0] - a[0]) * t, a[1] + (e[1] - a[1]) * t - s * 4 * t * (1 - t))
    n = max(3, n // (1, 2, 4)[st])
    for s, h in ((so, .8), (su, .75)):
        for k in range(n):
            p, q = f(k / n, s), f((k + 1) / n, s)
            B.stab((x, *p), (x, *q), .85, h, 'tuerkis')
            if st == 0:                                          # breite Deckbleche oben und unten am Gurt
                B.stab((x, p[0], p[1] + h / 2), (x, q[0], q[1] + h / 2), 1.15, .1, 'tuerkis', seiten='abd')
                B.stab((x, p[0], p[1] - h / 2), (x, q[0], q[1] - h / 2), 1.15, .1, 'tuerkis', seiten='bcd')
    if st:                                                       # weiter weg: Streben als durchbrochene Fläche
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            l = (e[0] - a[0]) / 5.5
            B.q([(x, *f(t0, su)), (x, *f(t1, su)), (x, *f(t1, so)), (x, *f(t0, so))], 'streben', [(t0 * l, 0), (t1 * l, 0), (t1 * l, 1), (t0 * l, 1)])
    else:
        m = n // 2
        for k in range(1, m):
            t = k / m
            o, u = f(t, so), f(t, su)
            if o[1] - u[1] > .9:
                B.stab((x, *u), (x, *o), .34, .34, 'weiss')
            if k < m - 1:
                o2, u2 = f((k + 1) / m, so), f((k + 1) / m, su)
                if min(o[1] - u[1], o2[1] - u2[1]) > 1.2:
                    for p, q in ((o, u2), (u, o2)):
                        B.stab((x, *p), (x, *q), .3, .3, 'weiss')
    if haenger and st < 2:
        m = 11
        for k in range(1, m):
            y, z = f(k / m, su)
            if z > 1.9:
                if st == 0:                                      # Lasche unter dem Gurt
                    B.stab((x, y, z - .3), (x, y, z - 1.5 if z > 3.6 else 1.3), .3, .7, 'weiss')
                    B.N.dreh([(.085, .9), (.085, z - .4)], 'weiss', n=4, mitte=(x, y), zu=False)
                else:
                    B.q([(x, y - .1, .9), (x, y + .1, .9), (x, y + .1, z), (x, y - .1, z)], 'weiss')
                    B.q([(x, y + .1, .9), (x, y - .1, .9), (x, y - .1, z), (x, y + .1, z)], 'weiss')


def ketten(B):
    st = B.st
    for x in (-KX, KX):
        kette(B, x, (C + TY + 1.2, 32.4), SCHEIBE, 5.6, 11.2, 24, True)
        kette(B, x, SCHEIBE, (TOR - 4.6, 12.2), .9, 3.0, 8, False)
        y, z = SCHEIBE
        # Bolzen: weiße Scheibe, roter Kern, darunter der blaue Sockel mit dem Stadtwappen
        for s in (-1, 1) if st < 2 else ():
            n = 14 if st == 0 else 8
            for r, v0, v1, mat in ((1.35, .4, .62, 'weiss'), (.78, .62, .8, 'rot')):
                k = [(y + r * math.cos(math.tau * i / n) * s, z + r * math.sin(math.tau * i / n)) for i in range(n)]
                B.q([(x + s * v1, *p) for p in k], mat)
                for i in range(n):
                    p, q = k[i], k[(i + 1) % n]
                    B.q([(x + s * v0, *p), (x + s * v0, *q), (x + s * v1, *q), (x + s * v1, *p)], mat)
        B.N.quader(x - .5, y - 1.3, z - 1.4, x + .5, y + 1.3, z + 1.25, 'tuerkis')
        if st < 2:
            B.N.quader(x - .5, y - 1.5, -.9, x + .5, y + 1.5, 1.75, 'blau')
            B.N.quader(x - .62, y - 1.65, 1.6, x + .62, y + 1.65, 1.85, 'blau')
            for s in (-1, 1):
                w = [(y - 1., .3), (y + 1., .3), (y + 1., 1.5), (y - 1., 1.5)][::s]
                B.q([(x + s * .53, *p) for p in w], 'weiss')
                if st == 0:
                    for a, b, c, d in ((-.12, .12, .4, 1.4), (-.5, .5, .82, 1.02)):
                        B.q([(x + s * .55, *p) for p in [(y + a, c), (y + b, c), (y + b, d), (y + a, d)][::s]], 'rot')


def pfeiler(B):
    """Strompfeiler: oben rund, unten spitz gegen den Strom, dazwischen eine gewölbte Haube"""
    st, N = B.st, B.N
    n = (10, 5, 3)[st]
    halb = lambda s: [(s * (13.5 + P0 * math.sin(math.pi * i / n)), s * -P0 * math.cos(math.pi * i / n)) for i in range(n + 1)]
    spitz = lambda s, f=1.: [(s * (13.5 + (14.7 * f) * math.sin(math.pi * i / n) ** .82), s * -P0 * (math.cos(math.pi * i / n) if f < 1 else math.copysign(abs(math.cos(math.pi * i / n)) ** 1.25, math.cos(math.pi * i / n)))) for i in range(n + 1)]
    oben, unten = halb(1) + halb(-1), spitz(1) + spitz(-1)
    setz = lambda r, z, v=0.: [(x + (math.copysign(v, x) if abs(x) > 13.6 else 0), y + C + (math.copysign(v, y) if abs(y) > 1 else 0), z) for x, y in r]
    N.flaeche(setz(oben, -.09), 'pflaster')
    ringe = [(setz(unten, -17.), 'algen'), (setz(unten, -9.6), 'algen'), (setz(unten, -6.6), 'quader'), (setz([((a[0] * .55 + b[0] * .45), (a[1] * .5 + b[1] * .5)) for a, b in zip(unten, oben)], -5.0), 'quader'), (setz(oben, -3.7), 'quader'), (setz(oben, -.09), 'quader')]
    m = len(oben)
    for (a, _), (b, mat) in zip(ringe, ringe[1:]):
        for i in range(m):
            j = (i + 1) % m
            B.q([a[i], a[j], b[j], b[i]], mat)
    if st == 2:
        return
    if st == 0:
        for z0, z1, v in ((-1.15, -.6, .32), (-2.35, -2.05, .16)):   # Gesimse
            for r0, r1 in ((setz(oben, z0), setz(oben, z0, v)), (setz(oben, z0, v), setz(oben, z1, v)), (setz(oben, z1, v), setz(oben, z1))):
                for i in range(m):
                    j = (i + 1) % m
                    B.q([r0[i], r0[j], r1[j], r1[i]], 'quader')
    for s in (1, -1):                                            # Brüstung um die Plattform, an der Fahrbahn offen
        ring = [(s * 9.5, s * -P0 + C)] + [(x, y + C) for x, y in halb(s)] + [(s * 9.5, s * P0 + C)]
        for i in range(len(ring) - 1):
            a, b = ring[i], ring[i + 1]
            P, l = B.lage(a, b), math.dist(a, b)
            B.klotz(P, 0, l, -.09, .75, -.4, .05, 'quader', 'lru')
            if st == 0:
                B.klotz(P, 0, l, 1.12, 1.2, -.22, -.12, 'tuerkis', 'lr')
                for k in range(max(1, round(l / 1.6))):
                    u = (k + .5) * l / max(1, round(l / 1.6))
                    B.klotz(P, u - .04, u + .04, .75, 1.12, -.21, -.13, 'tuerkis', 'uo')
        x = s * 21.9                                             # Wärterhaus
        N.quader(x - 1.75, C - 2.6, -.1, x + 1.75, C + 2.6, 2.9, 'quader', ohne='uo')
        N.quader(x - 2.1, C - 2.95, 2.9, x + 2.1, C + 2.95, 3.25, 'quader')
        N.quader(x - 1.8, C - 2.0, 1.1, x + 1.8, C + 2.0, 2.4, 'glas', ohne='uons')
        for y in (C - 8.2, C + 8.2):                             # Laternen
            u = s * 13.8
            N.dreh([(.3, -.1), (.3, .35), (.17, .5), (.13, 1.4), (.17, 1.5), (.09, 1.65), (.07, 4.2), (.2, 4.3)] if st == 0 else [(.18, -.1), (.08, 4.3)], 'tuerkis', n=6 if st == 0 else 3, mitte=(u, y), zu=False)
            N.dreh([(.17, 4.3), (.3, 4.95)], 'lampe', n=6 if st == 0 else 3, mitte=(u, y), zu=False)
            N.dreh([(.36, 4.95), (.1, 5.3), (.12, 5.4), (0, 5.65)], 'tuerkis', n=6 if st == 0 else 3, mitte=(u, y), zu=False)


def klappe(B):
    """Halbe Mittelöffnung: vier Bogenträger, die zur Mitte flacher werden"""
    st, y1 = B.st, C - P0
    n = (8, 4, 2)[st]
    d = lambda y: -1.9 - 4.3 * (y / y1) ** 1.9
    for x in (-8.5, 8.5) + ((-2.9, 2.9) if st == 0 else ()):
        a = 1 if x > 0 else -1
        for k in range(n):
            ya, yb = y1 * k / n, y1 * (k + 1) / n
            B.q([(x, ya, d(ya)), (x, yb, d(yb)), (x, yb, -1.2), (x, ya, -1.2)], 'traeger', [(ya / 3.4, 0), (yb / 3.4, 0), (yb / 3.4, 1), (ya / 3.4, 1)])
            B.stab((x, ya, d(ya)), (x, yb, d(yb)), .5, .42, 'tuerkis')
            if st == 0 and abs(x) > 5:
                B.stab((x, yb - .15, d(yb)), (x, yb - .15, -1.2), .4, .3, 'tuerkis')
    for k in range(n):                                           # dunkle Unterseite zwischen den Trägern
        ya, yb = y1 * k / n, y1 * (k + 1) / n
        z = lambda y: d(y) * .45 - .9
        B.q([(-8.3, yb, z(yb)), (8.3, yb, z(yb)), (8.3, ya, z(ya)), (-8.3, ya, z(ya))], 'dunkel')
        if st == 0:
            B.stab((-8.3, yb - .3, d(yb) * .9), (8.3, yb - .3, d(yb) * .9), .3, .5, 'tuerkis', (0., 1., 0.), 'bcd')


def torturm(B):
    """Torturm am Ufer: Bogen über der Straße, Zinnen, Giebel und ein Schieferdach"""
    st, N, t, w = B.st, B.N, 4.5, 11.5
    for a, b in (((w, TOR + t), (-w, TOR + t)), ((-w, TOR - t), (w, TOR - t))):
        P, pl = B.lage(a, b), B.plan(a, b)
        N.wand(a, b, -.6, 14.6, 'quader', [dict(u=w, z=-.6, b=10., h=5.7, bogen='rund', fuell=None, tief=t, fein=(10, 5, 3)[st])], plan=pl)
        B.q([P(0, -17., 0), P(2 * w, -17., 0), P(2 * w, -.6, 0), P(0, -.6, 0)], 'quader', plan=pl)
        if st < 2:
            bogenring(B, P, w, 5.1, 5., 5.8, .35, 'quader', 18 if st == 0 else 8, -.6 if st == 0 else None)
            for z0, z1, v in ((11.6, 12.1, .22), (14.0, 14.6, .4)):
                B.klotz(P, 0, 2 * w, z0, z1, 0, v, 'stein', 'hlr')
            for s in (-1, 1):
                fenster(B, P, w + s * 8.4, 3.2, 1.3, 2.6, 2, 1)
                fenster(B, P, w + s * 8.4, 8.2, 1.3, 2.4, 2, 1)
                zinnen(B, P, w + min(s * 3., s * 7.2), w + max(s * 3., s * 7.2), 14.6)
        giebel(B, P, w, 2.6, 14.6, 17.2, 19.8, 3.2)
    for s in (-1, 1):
        a, b = ((w, TOR - t), (w, TOR + t)) if s > 0 else ((-w, TOR + t), (-w, TOR - t))
        P, pl = B.lage(a, b), B.plan(a, b)
        B.q([P(0, -17., 0), P(2 * t, -17., 0), P(2 * t, 14.6, 0), P(0, 14.6, 0)], 'quader', plan=pl)
        if st < 2:
            for z0, z1, v in ((11.6, 12.1, .22), (14.0, 14.6, .4), (-.6, .4, .25)):
                B.klotz(P, 0, 2 * t, z0, z1, 0, v, 'stein', 'hlr')
            for u in (2.6, 6.4):
                fenster(B, P, u, 8.2, 1.3, 2.4, 2, 1)
                fenster(B, P, u, 3.2, 1.3, 2.6, 2, 1)
        # Eckaufbau mit Zinnen und vier Spitzen
        x0, x1 = (7.4, w + .15) if s > 0 else (-w - .15, -7.4)
        N.quader(x0, TOR - t - .15, 14.6, x1, TOR + t + .15, 16.6, 'quader', ohne='u')
        if st == 0:
            for x in (x0 + .5, x1 - .5):
                for y in (TOR - t + .35, TOR + t - .35):
                    N.dreh([(.62, 16.6), (.62, 18.2), (.75, 18.3), (.1, 20.4), (.24, 20.6), (0, 21.)], 'stein', n=4, mitte=(x, y), zu=False)
            for a2, b2 in (((x0, TOR - t - .15), (x1, TOR - t - .15)), ((x1, TOR + t + .15), (x0, TOR + t + .15))):
                zinnen(B, B.lage(a2, b2), 1.1, x1 - x0 - 1.1, 16.6, 0.)
    g, h = [(-7.4, TOR - 3.9), (7.4, TOR - 3.9), (7.4, TOR + 3.9), (-7.4, TOR + 3.9)], [(-5., TOR - .5), (5., TOR - .5), (5., TOR + .5), (-5., TOR + .5)]
    for i in range(4):
        N.schraeg([(*g[i], 14.5), (*g[(i + 1) % 4], 14.5), (*h[(i + 1) % 4], 21.4), (*h[i], 21.4)], 'schiefer')
    N.quader(-5.1, TOR - .6, 21.3, 5.1, TOR + .6, 21.7, 'blei')


def haelfte(B):
    vier = lambda b: [tuermchen(b, sx * TX, C + sy * TY) for sx in (-1, 1) for sy in (-1, 1)]
    for name, f in (('Turm', turm), ('Türmchen', vier), ('Laufgang', laufgang), ('Ketten', ketten), ('Pfeiler', pfeiler), ('Klappe', klappe), ('Torturm', torturm)):
        ab = B.N.marke()
        f(B)
        if B.s > 0:
            print('Flächen Stufe %d %s: %s bis %s' % (B.st, name, ab, B.N.marke()))


def bruecke(lib, aus):
    lat, lon, nord = 51.5055157, -.0753606, 23.
    M = Mal('tower-bridge', lib, aus, name='Tower Bridge', gross=3., atlas=(2048, 1024, 1024))
    granit = dict(hell=.33, farbe=(1.22, .99, .73), schmutz=.35, var=.10, streifen=.30, patina=.06, kante=0, dreck=(.10, .085, .068))
    M.foto('quader', 'eu_quader', 4.2, einfarbig=True, **granit)
    M.foto('bruch', 'sandstone_blocks_05', 3., einfarbig=True, **{**granit, 'hell': .27})
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, **{**granit, 'hell': .47, 'farbe': (1.12, 1., .82), 'schmutz': .45})
    M.foto('helm', 'eu_quader', 2.4, einfarbig=True, **{**granit, 'hell': .19, 'farbe': (1.10, 1., .80)})
    M.foto('algen', 'eu_quader', 4.2, einfarbig=True, **{**granit, 'hell': .10, 'farbe': (1., 1.05, .62)})
    M.foto('pflaster', 'eu_quader', 3., einfarbig=True, **{**granit, 'hell': .24, 'farbe': (1.05, 1., .9), 'streifen': 0, 'dichte': .25})
    M.foto('schiefer', 'roof_slates_02', 2.2, einfarbig=True, hell=.17, farbe=(1.0, 1.04, .90), schmutz=.3, var=.14, streifen=.35, patina=.05, kante=0, dreck=(.06, .06, .05))
    lack = dict(einfarbig=True, schmutz=.25, var=.05, streifen=.12, patina=0, kante=0, dreck=(.05, .05, .045))
    tk = (.42, 1.13, 1.45)
    M.farbton('tuerkis', (.135, .45, .58), rau=.5, schmutz=.15, var=.06, streifen=.12, kante=0, dichte=.45)
    M.farbton('rippe', (.035, .135, .185), rau=.6, schmutz=.3, var=.08, streifen=.15, kante=0, dichte=.3)
    M.farbton('blau', (.030, .115, .285), rau=.5, schmutz=.25, var=.06, streifen=.1, kante=0, dichte=.5)
    M.farbton('weiss', (.86, .86, .83), rau=.55, schmutz=.1, var=.05, streifen=.1, kante=0, dichte=.45)
    M.farbton('creme', (.47, .44, .36), rau=.6, schmutz=.35, var=.08, streifen=.2, kante=0, dichte=.3)
    M.farbton('blech', (.30, .32, .32), rau=.6, schmutz=.3, var=.1, streifen=.2, kante=0, dichte=.25)
    M.farbton('rot', (.52, .035, .020), rau=.5, schmutz=.2, var=.05, streifen=.1, kante=0, dichte=.6)
    M.farbton('gold', (.76, .46, .075), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=.6)
    M.farbton('glas', (.030, .034, .036), rau=.35, schmutz=.2, var=.25, streifen=.1, kante=0, dichte=.8)
    M.farbton('lampe', (.70, .66, .52), rau=.4, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.5)
    M.farbton('schatten', (.24, .20, .145), rau=.9, schmutz=.3, var=.12, streifen=.1, kante=0, dichte=.6)
    M.farbton('blei', (.055, .058, .062), rau=.6, schmutz=.3, var=.1, streifen=.2, kante=0, dichte=.4)
    M.farbton('dunkel', (.040, .045, .050), rau=.9, schmutz=.3, var=.12, streifen=.1, kante=0, dichte=.2)
    # Durchbrochene Flächen: u längs, v quer; Teilung, Stabbreite und Rand in Einheiten der Höhe
    M.foto('gitter', 'PaintedMetal012', 1., gitter=(1, .5, .10, .08), hell=.60, farbe=(.98, 1.01, 1.), dichte=.3, **lack)
    M.foto('streben', 'PaintedMetal012', 1., gitter=(1, 1., .09, .02), hell=.62, farbe=(1., 1., .97), dichte=.3, **lack)
    M.foto('traeger', 'PaintedMetal012', 1., gitter=(1, 1., .13, .10), hell=.26, farbe=tk, dichte=.3, **lack)
    for st in (0, 1, 2):
        B = Bau(M, st)
        for B.s in (1, -1):
            ab = B.N.marke()
            haelfte(B)
            if B.s < 0:
                B.N.drehe(180., ab=ab)
        stufe(M, st, B.N, (.08, .5, 1.6))
    w = weltpunkt(lat, lon, nord)
    umriss = [(-12.5, -150.), (12.5, -150.), (12.5, -57.), (29., -50.), (29., -32.), (12.5, -26.), (12.5, 26.), (29., 32.), (29., 50.), (12.5, 57.), (12.5, 150.), (-12.5, 150.), (-12.5, 57.), (-29., 50.), (-29., 32.), (-12.5, 26.), (-12.5, -26.), (-29., -32.), (-29., -50.), (-12.5, -57.)]
    # Die Straße kommt an beiden Ufern auf einer Rampe herauf
    rampe = lambda l: {'ring': [w(x, y) for x, y, _ in l], 'hoehe': [h for *_, h in l], 'rand': 0., 'saum': 8.}
    M.fertig(lat, lon, nord, wikidata='Q83125', name_lokal='Tower Bridge', sicht=8000, hoehe=10.6, grund=[w(*p) for p in umriss], front=113,
             eben=[rampe([(-12., -218.7, 7.2), (13., -218.7, 7.2), (13., -190., 8.2), (13., -160., 9.3), (-12., -160., 9.3), (-12., -190., 8.2)]), rampe([(-11., 164., 9.3), (11., 164., 9.3), (11., 205., 7.5), (11., 250., 5.7), (-11., 250., 5.7), (-11., 205., 7.5)])])


if __name__ == '__main__':
    a = argumente()
    bruecke(a[0], a[1])
