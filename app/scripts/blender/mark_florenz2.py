# Florenz ohne die Brücke: Dom, Campanile, Baptisterium, Palazzo Vecchio, Santa Croce, David am Piazzale Michelangelo. Grundrisse aus der Karte, Höhen aus Karte und Fotos (S/florenz2/ref).
# Die Marmorflächen sind selbst gezeichnete Bilder (mark_kacheln_florenz.mjs); Fenster und Portale liegen als echte Vertiefungen genau an den Stellen im Bild, an denen sie gemalt sind.
# Kirchen: x läuft nach Osten zum Chor, y nach Norden, Fassade bei kleinem x. z = 0: Pflaster am Bau.
# Aufruf: blender -b --factory-startup -P mark_florenz2.py -- <Texturensammlung> <Ausgabeordner> [dom,campanile,baptisterium,vecchio,croce,david]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal, Teile, figur_scan  # noqa: E402
from mark_teile_europa import Barock, figurensatz, weltpunkt  # noqa: E402
from mark_dresden import boden, stufe  # noqa: E402

MASS = {'fi_dom_u': (23., 26.), 'fi_dom_o': (23., 31.), 'fi_dom_s': (28., 36.), 'fi_dom_t': (24., 30.), 'fi_camp': (21.675, 32.), 'fi_bapt': (18.5, 26.8), 'fi_croce': (25., 38.), 'fi_pv': (16., 16.)}
C8 = math.cos(math.pi / 8)
sincos = lambda g: (math.cos(math.radians(g)), math.sin(math.radians(g)))


def aussen(ring, v, zu=True):
    """Ring (gegen den Uhrzeigersinn) um v nach außen, Ecken auf Gehrung"""
    n, nr, p = len(ring), [], []
    for i in range(n if zu else n - 1):
        (ax, ay), (bx, by) = ring[i], ring[(i + 1) % n]
        l = math.hypot(bx - ax, by - ay)
        nr.append(((by - ay) / l, (ax - bx) / l))
    for i in range(n):
        a, b = nr[i - 1] if zu or i else nr[0], nr[i] if i < len(nr) else nr[-1]
        q = v / max(.35, 1 + a[0] * b[0] + a[1] * b[1])
        p.append((ring[i][0] + (a[0] + b[0]) * q, ring[i][1] + (a[1] + b[1]) * q))
    return p


def halb(poly, u, links):
    """Vieleck [(u, Punkt)] an der Senkrechten u abschneiden"""
    aus = []
    for (ua, pa), (ub, pb) in zip(poly, poly[1:] + poly[:1]):
        ia, ib = (ua <= u + 1e-6, ub <= u + 1e-6) if links else (ua >= u - 1e-6, ub >= u - 1e-6)
        if ia:
            aus.append((ua, pa))
        if ia != ib and abs(ub - ua) > 1e-9:
            t = (u - ua) / (ub - ua)
            aus.append((u, tuple(x + (y - x) * t for x, y in zip(pa, pb))))
    return aus


class Werk(Barock):
    """Wände, auf die ein gezeichnetes Bild gelegt wird. px, py: Ausschnitt des Bildes in Metern (links/unten, rechts/oben); spiegel: die Wandmitte ist die Bildachse"""

    standbild, gelaender = Teile.standbild, Teile.balustrade  # Barock.balustrade ist die gerade Dachbrüstung

    def uv(self, mat, x, y):
        return (x / MASS[mat][0], y / MASS[mat][1])

    def bild(self, a, b, z0, z1, mat, px, py, ls=(), spiegel=False, v=0., tief=.6):
        N, L = self.N, math.dist(a, b)
        d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        a, b = [(p[0] + d[1] * v, p[1] - d[0] * v) for p in (a, b)]
        i0 = len(N.f)
        N.wand(a, b, z0, z1, mat, [dict(l, fuell=l.get('fuell', mat)) for l in ls] if self.st == 0 else [], tiefe=tief, laibung=mat, plan=self.M.plan((d[1], -d[0], 0.)), fein=3)
        neu, N.f[i0:] = N.f[i0:], []
        for idx, m, _, plan, kantig, norm in neu:
            poly = []
            for i in idx:
                p = N.v[i]
                poly.append(((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1], p))
            teile = [poly]
            if spiegel and min(u for u, _ in poly) < L / 2 - 1e-4 and max(u for u, _ in poly) > L / 2 + 1e-4:
                teile = [halb(poly, L / 2, True), halb(poly, L / 2, False)]
            for t in teile:
                if len(t) < 3:
                    continue
                w = []
                for u, p in t:
                    q = abs(u - L / 2) / (L / 2) if spiegel else u / L
                    innen = -((p[0] - a[0]) * d[1] - (p[1] - a[1]) * d[0])
                    w.append(self.uv(m, px[0] + (px[1] - px[0]) * q + innen * .1, py[0] + (py[1] - py[0]) * (p[2] - z0) / (z1 - z0)))
                N.flaeche([p for _, p in t], m, uv=w, plan=plan, kantig=kantig, norm=norm)

    def kiste(self, a, b, u0, u1, z0, z1, v0, v1, mat, px, py, ohne='', deckel='weiss', um=False):
        """Vorlage mit Bild vorn und an den Seiten; um: Bild spiegelverkehrt"""
        P, x = self.lage(a, b), (px[1], px[0]) if um else px
        U, d = self.uv, min(abs(px[1] - px[0]), abs(v1 - v0))
        self.q([P(u0, z0, v1), P(u1, z0, v1), P(u1, z1, v1), P(u0, z1, v1)], mat, [U(mat, x[0], py[0]), U(mat, x[1], py[0]), U(mat, x[1], py[1]), U(mat, x[0], py[1])])
        if self.st == 2 and v1 - v0 < 1.:
            return
        s = 1 if x[1] > x[0] else -1
        if 'l' not in ohne:
            self.q([P(u0, z0, v0), P(u0, z0, v1), P(u0, z1, v1), P(u0, z1, v0)], mat, [U(mat, x[0] + s * d, py[0]), U(mat, x[0], py[0]), U(mat, x[0], py[1]), U(mat, x[0] + s * d, py[1])])
        if 'r' not in ohne:
            self.q([P(u1, z0, v1), P(u1, z0, v0), P(u1, z1, v0), P(u1, z1, v1)], mat, [U(mat, x[1], py[0]), U(mat, x[1] - s * d, py[0]), U(mat, x[1] - s * d, py[1]), U(mat, x[1], py[1])])
        if 'o' not in ohne:
            self.q([P(u0, z1, v1), P(u1, z1, v1), P(u1, z1, v0), P(u0, z1, v0)], deckel)
        if 'u' not in ohne:
            self.q([P(u0, z0, v0), P(u1, z0, v0), P(u1, z0, v1), P(u0, z0, v1)], deckel)

    def band(self, ring, z0, z1, mat, px, py, v, zu=True, deckel='weiss', breit=None):
        """Vorstehender Kranz rund um einen Linienzug, das Bild wiederholt sich je Wand ganzzahlig"""
        o, w = aussen(ring, v, zu), breit or px[1] - px[0]
        for i in range(len(ring) if zu else len(ring) - 1):
            j = (i + 1) % len(ring)
            a, b, L = o[i], o[j], math.dist(o[i], o[j])
            n = max(1, round(L / w)) if self.st < 2 else 1
            P = self.lage(a, b)
            for k in range(n):
                u0, u1 = L * k / n, L * (k + 1) / n
                self.q([P(u0, z0), P(u1, z0), P(u1, z1), P(u0, z1)], mat, [self.uv(mat, x, y) for x, y in ((px[0], py[0]), (px[1], py[0]), (px[1], py[1]), (px[0], py[1]))])
            if v > (.2 if self.st < 2 else 1.):
                self.q([(*ring[i], z0), (*ring[j], z0), (*b, z0), (*a, z0)], deckel)
                self.q([(*a, z1), (*b, z1), (*ring[j], z1), (*ring[i], z1)], deckel)

    def poly(self, P, pts, mat, bildpunkt, v):
        """Vieleck aus Bildpunkten (x, y); bildpunkt: (x, y) -> (u, z)"""
        p = [P(*bildpunkt(x, y), v) for x, y in pts]
        n = [q for q in pts]
        f = sum((bildpunkt(*a)[0] * bildpunkt(*b)[1] - bildpunkt(*b)[0] * bildpunkt(*a)[1]) for a, b in zip(pts, pts[1:] + pts[:1]))
        w = [self.uv(mat, *q) for q in n]
        self.q(p if f > 0 else p[::-1], mat, w if f > 0 else w[::-1])

    def ziegel(self, pkt, mat='ziegel'):
        self.N.schraeg(pkt, mat)

    def helm(self, ring, z, spitze, zs, mat):
        for a, b in zip(ring, ring[1:] + ring[:1]):
            self.N.schraeg([(*a, z), (*b, z), (*spitze, zs)], mat)

    def figur(self, x, y, z, h, dreh, art=0, mat='figur'):
        if self.figuren or getattr(self.M, 'probe', False):
            self.standbild(self.figuren[art % len(self.figuren)] if self.figuren else None, x, y, z, h, dreh, mat)


def stoffe(M, *bilder):
    for b in bilder:
        M.foto(b, b, MASS[b][0], bild=True, schmutz=.10, var=.05, streifen=.12, kante=0)
    marmor = dict(einfarbig=True, schmutz=.28, var=.08, streifen=.3, kante=0, dreck=(.17, .15, .12))
    M.foto('weiss', 'eu_glatt', 4.8, hell=.60, farbe=(1.05, 1., .89), **marmor)
    M.foto('platte', 'eu_glatt', 4.8, hell=.56, farbe=(1.02, 1., .95), **{**marmor, 'schmutz': .4, 'var': .14})
    M.foto('ziegel', 'clay_roof_tiles_02', 3.4, einfarbig=True, hell=.17, farbe=(1.95, .84, .52), schmutz=.32, var=.16, streifen=.3, patina=.08, kante=0, dreck=(.10, .06, .04))
    M.farbton('dunkel', (.024, .022, .020), rau=.9, schmutz=.2, var=.15, streifen=.1, kante=0, dichte=.6)
    M.farbton('gold', (.72, .50, .13), rau=.35, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=1.5)
    M.farbton('figur', (.56, .52, .45), rau=.9, schmutz=.6, var=.15, streifen=.35, kante=.1, dichte=1.6)
    M.farbton('eisen', (.05, .05, .05), rau=.6, schmutz=.2, var=.1, streifen=.1, kante=0, dichte=.6)


# ---------- Dom ----------
DOM = (43.7731286, 11.2565784, 1.7)
CX, RA, SZ, FX, FB = 29.5, 26.2, .93, -78., 22.05              # Kuppelmitte, Achteck, Höhenmaß von Fassade und Seiten, Fassade, halbe Breite
segel = lambda z: -14.5 + math.sqrt(max(0., 40.3 ** 2 - (z - 55.5) ** 2))


def dom_fassade(B):
    a, b, st, k = (FX, FB), (FX, -FB), B.st, FB / 23.
    P = B.lage(a, b)
    B.q([P(0, -2), P(2 * FB, -2), P(2 * FB, 0), P(0, 0)], 'weiss')
    tor = [dict(u=FB, z=0., b=7.3 * k, h=11.4 * SZ, steil=.86 * SZ / k, bogen='spitz', tief=1.5, fein=8)] + [dict(u=FB + s * 15.6 * k, z=0., b=6.1 * k, h=7.5 * SZ, steil=.64 * SZ / k, bogen='spitz', tief=1.1, fein=6) for s in (-1, 1)]
    B.bild(a, b, 0., 26 * SZ, 'fi_dom_u', (0, 23), (0, 26), tor, True)
    zo = 26 * SZ
    m = 8.4 * k
    B.bild(P(FB - m, 0)[:2], P(FB + m, 0)[:2], zo, zo + 21.9 * SZ, 'fi_dom_o', (0, 8.4), (0, 21.9), [dict(u=m, z=zo + (10.7 - 3.6) * SZ, b=7.2 * k, h=1, bogen='kreis', tief=.8, fein=5)], True)
    for s in (-1, 1):
        f = lambda x, y, s=s: (FB + s * x * k, zo + y * SZ)
        g = lambda x, y, s=s: (FB + s * x * k, y * SZ)
        B.poly(P, [(0, 21.9), (8.4, 21.9), (8.4, 25.6), (0, 31)], 'fi_dom_o', f, 0.)
        B.poly(P, [(11.6, 0), (23, 0), (23, 9.7), (11.6, 9.7)], 'fi_dom_o', f, 0.)
        for x0, x1, h in ((8., 11.5, 29.), (19.7, 22.95, 9.75)):
            q = sorted((FB + s * x0 * k, FB + s * x1 * k))
            B.kiste(a, b, *q, 0., 26 * SZ, 0., 1.1, 'fi_dom_u', (x0, min(x1, 11.1) if x0 < 9 else 22.8), (0, 26), 'ou', um=s < 0)
            B.kiste(a, b, *q, 26 * SZ, 26 * SZ + h * SZ, 0., 1.1, 'fi_dom_o', (x0, x1), (0, h), 'u', um=s < 0)
        # Bekrönung vorgezogen: Konsolkranz an Seite und Giebel
        q = sorted((FB + s * 11.5 * k, FB + s * 23 * k))
        B.kiste(a, b, *q, zo + 6.7 * SZ, zo + 9.7 * SZ, 0., 1.5, 'fi_dom_o', (11.5, 23), (6.7, 9.7), um=s < 0)
        if st < 2:
            B.poly(P, [(0, 28.3), (8.2, 22.95), (8.2, 25.7), (0, 31)], 'fi_dom_o', f, 1.1)
            o = [P(*f(0, 31), 1.1), P(*f(8.2, 25.7), 1.1), P(*f(8.2, 25.7), -4), P(*f(0, 31), -4)]
            u = [P(*f(0, 28.3), 0), P(*f(8.2, 22.95), 0), P(*f(8.2, 22.95), 1.1), P(*f(0, 28.3), 1.1)]
            B.q(o if s > 0 else o[::-1], 'weiss')
            B.q(u if s > 0 else u[::-1], 'weiss')
            for tri in ([(0, 16.), (4.6, 16.), (0, 25.7)], ) + (([(12., 9.6), (19.2, 9.6), (15.6, 17.6)],) if True else ()):
                B.poly(P, tri, 'fi_dom_u', g, .95)
                for i in range(3):                             # Kanten der Wimperge
                    p, r = tri[i], tri[(i + 1) % 3]
                    if p[0] == r[0] == 0:
                        continue
                    w = [P(*g(*p), 0), P(*g(*r), 0), P(*g(*r), .95), P(*g(*p), .95)]
                    B.q(w if s > 0 else w[::-1], 'weiss')
        # Seiten und Rücken der hohen Mitte
        y = s * 11.5 * k
        e = [(FX, y), (FX + 4.5, y)] if s < 0 else [(FX + 4.5, y), (FX, y)]
        B.bild(*e, 30., 26 * SZ + 29 * SZ, 'fi_dom_o', (12.6, 17.1), (10.3, 30.9))
        y = s * FB
        e = [(FX, y), (FX + 4.5, y)] if s < 0 else [(FX + 4.5, y), (FX, y)]
        B.bild(*e, 0., 32.5 * SZ, 'fi_dom_s', (10.5, 15.), (0, 32.5))
        B.band(e, 32.5 * SZ, 35.8 * SZ, 'fi_dom_s', (10.5, 15.), (32.5, 35.8), 1.2, False)
        t = [P(FB + s * 11.5 * k, 35.8 * SZ, 0), P(FB + s * 23 * k, 35.8 * SZ, 0), P(FB + s * 23 * k, 35.8 * SZ, -4.5), P(FB + s * 11.5 * k, 35.8 * SZ, -4.5)]
        B.q(t if s > 0 else t[::-1], 'platte')
    h = 11.5 * k
    z = lambda y: zo + y * SZ
    B.q([P(FB + h, 30, -4.5), P(FB - h, 30, -4.5), P(FB - h, z(29), -4.5), P(FB - 8.2 * k, z(29), -4.5), P(FB - 8.2 * k, z(25.7), -4.5), P(FB, z(31), -4.5), P(FB + 8.2 * k, z(25.7), -4.5), P(FB + 8.2 * k, z(29), -4.5), P(FB + h, z(29), -4.5)], 'platte')


def dom_schiff(B):
    st, X0, X1, n = B.st, FX + 4.5, CX - 20., 8
    for s in (-1, 1):
        w = [(X0, -21.), (X1, -21.)] if s < 0 else [(X1, 21.), (X0, 21.)]
        L = X1 - X0
        P = B.lage(*w)
        B.q([P(0, -2), P(L, -2), P(L, 0), P(0, 0)], 'weiss')
        for i in range(n):
            u0, u1 = L * i / n, L * (i + 1) / n
            f = i % 2 if s < 0 else 1 - i % 2
            B.bild(P(u0, 0)[:2], P(u1, 0)[:2], 0., 32.5 * SZ, 'fi_dom_s', (0, 10.5) if f else (10.5, 21.), (0, 32.5), [dict(u=(u1 - u0) / 2, z=5.6 * SZ, b=2.3, h=9.6 * SZ, steil=1., bogen='spitz', tief=.9)] if f else [])
            if st < 2:
                B.kiste(*w, u0 - .65, u0 + .65, 0., 32.5 * SZ, 0., .8, 'fi_dom_s', (0, .62), (0, 32.5), 'ou')
        B.band(w, 32.5 * SZ, 35.8 * SZ, 'fi_dom_s', (0, 10.5), (32.5, 35.8), 1.1, False)
        d = [(X0, s * 21.9, 33.), (X1 + 6, s * 21.9, 33.), (X1 + 6, s * 10.4, 36.4), (X0, s * 10.4, 36.4)]
        B.ziegel(d if s < 0 else d[::-1])
        d = [(X0, s * 21.9, 33.), (X0, s * 10.4, 36.4), (X0, s * 10.4, 33.)]
        B.q(d if s > 0 else d[::-1], 'weiss')
        w = [(X0, -10.5), (CX - RA, -10.5)] if s < 0 else [(CX - RA, 10.5), (X0, 10.5)]
        L, P = CX - RA - X0, B.lage(*w)
        for i in range(4):
            u0, u1 = L * i / 4, L * (i + 1) / 4
            B.bild(P(u0, 0)[:2], P(u1, 0)[:2], 35., 43., 'fi_dom_t', (0, 14), (22, 30), [dict(u=(u1 - u0) / 2, z=38.5 - 1.6, b=3.2, h=1, bogen='kreis', tief=.7, fein=4)])
            if st == 0:
                B.kasten(*w, u0 - .7, u0 + .7, 35., 43., 0., .6, 'weiss', 'ou')
        B.gesims(w if s < 0 else w, 42.7, 'weiss', .7, .7, False)
        d = [(X0, s * 11.3, 43.2), (CX - RA + 1, s * 11.3, 43.2), (CX - RA + 1, 0, 47.4), (X0, 0, 47.4)]
        B.ziegel(d if s < 0 else d[::-1])


def dom_konche(B, w):
    """Eine der drei Konchen: fünf Seiten eines Achtecks, oben zurückgesetzt, darüber die Halbkuppel aus Ziegeln"""
    st, (c, s) = B.st, sincos(w)
    M = (CX + 28.5 * c, 28.5 * s)
    ecke = lambda r, k: (M[0] + r / C8 * sincos(w + 45 * k - 22.5)[0], M[1] + r / C8 * sincos(w + 45 * k - 22.5)[1])
    R = lambda r: [ecke(r, k) for k in range(-2, 4)]
    u, o = R(20.), R(14.5)
    B.profil(u, [(0, -2.), (.5, -2.), (.5, .6), (0, 1.)], 'weiss', False)
    for a, b in zip(u, u[1:]):
        P, L = B.lage(a, b), math.dist(a, b)
        for i in (0, 1):
            B.bild(P(L * i / 2, 0)[:2], P(L * (i + 1) / 2, 0)[:2], 0., 22.7, 'fi_dom_s', (21, 28), (0, 22.7), [dict(u=L / 4, z=3.1, b=1.75, h=5.2, steil=.9, bogen='spitz', tief=.8)])
    B.band(u, 22.7, 25.8, 'fi_dom_s', (21, 28), (22.7, 25.8), .9, False)
    ue = aussen(u, .6, False)
    for i in range(5):
        a, b, d, e = ue[i], ue[i + 1], o[i + 1], o[i]
        B.ziegel([(*a, 25.7), (*b, 25.7), (*d, 28.8), (*e, 28.8)])
        L, P = math.dist(e, d), B.lage(e, d)
        B.bild(e, d, 26., 36.2, 'fi_dom_s', (21, 28), (25.9, 36.), [dict(u=L / 2, z=26.7, b=2.4, h=3.6, steil=.9, bogen='spitz', tief=.8)])
    if st < 2:                                                 # schräge Strebemauern über den Kapellen
        for k in range(-1, 3):
            q = sincos(w + 45 * k - 22.5)
            t = (-q[1] * .7, q[0] * .7)
            p = lambda r, z, v: (M[0] + q[0] * r / C8 + t[0] * v, M[1] + q[1] * r / C8 + t[1] * v, z)
            f = [(19.6, 25.2), (19.6, 28.6), (14.4, 34.8), (14.4, 25.2)]
            for v in (-1, 1):
                B.q([p(r, z, v) for r, z in f][::-v], 'weiss')
            for (r0, z0), (r1, z1) in zip(f[:2], f[1:3]):
                B.q([p(r0, z0, -1), p(r0, z0, 1), p(r1, z1, 1), p(r1, z1, -1)], 'weiss')
    B.gesims(o, 36., 'weiss', .7, .7, False)
    prof = [(15., 36.4), (12.6, 40.), (8.6, 42.9), (3.2, 44.6), (0, 44.9)] if st < 2 else [(15., 36.4), (0, 44.9)]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for k in range(-2, 3):
            a, b = ecke(r0, k), ecke(r0, k + 1)
            B.ziegel([(*a, z0), (*b, z0)] + ([(*ecke(r1, k + 1), z1), (*ecke(r1, k), z1)] if r1 else [(*M, z1)]))
        if st == 0 and r1:
            for k in range(-1, 3):
                rippe(B, [(M, r0, z0), (M, r1, z1)], w + 45 * k - 22.5, .35, .3)
    if st < 2:
        B.N.dreh([(1.1, 44.5), (1.1, 47.), (.2, 48.4), (.35, 48.8), (0, 49.2)], 'weiss', n=8, mitte=M, zu=False)


def rippe(B, prof, w, breit, hoch, mat='weiss'):
    """Marmorrippe auf einem Grat; prof: [(Mitte, halbe Weite, z), ...]"""
    q = sincos(w)
    t = (-q[1], q[0])
    p = lambda m, r, z, v, h: (m[0] + q[0] * (r / C8 + h) + t[0] * v, m[1] + q[1] * (r / C8 + h) + t[1] * v, z)
    for (m0, r0, z0), (m1, r1, z1) in zip(prof, prof[1:]):
        for (va, ha), (vb, hb) in (((-breit, -.35), (-breit * .8, hoch)), ((-breit * .8, hoch), (breit * .8, hoch)), ((breit * .8, hoch), (breit, -.35))):
            B.q([p(m0, r0, z0, va, ha), p(m0, r0, z0, vb, hb), p(m1, r1, z1, vb, hb), p(m1, r1, z1, va, ha)], mat)


def dom_kuppel(B):
    N, st, c = B.N, B.st, (CX, 0.)
    o = B.ringn(RA, c)
    for i in range(8):
        a, b = o[i], o[(i + 1) % 8]
        for j in (0, 1):
            m = [tuple(p + (q - p) * t for p, q in zip(a, b)) for t in (j / 2, (j + 1) / 2)]
            B.bild(*m, 24., 42.4, 'fi_dom_o', (12.5, 23), (12.7, 31.))
        B.bild(a, b, 42.4, 53.2, 'fi_dom_t', (0, 21.6), (0, 13), [dict(u=math.dist(a, b) / 2, z=42.4 + 6.5 * 10.8 / 13 - 2.5, b=5., h=1, bogen='kreis', tief=1.6, fein=4)])
        B.bild(a, b, 53.2, 57.2, 'fi_dom_t', (0, 21.6), (13, 17.5), v=.25)
        if st < 2:
            for u in (0, math.dist(a, b)):
                B.kasten(a, b, u - .9 * (u > 0), u + .9 * (u == 0), 42.4, 53.2, 0., .45, 'weiss', 'ou')
        # Exedren über den Sakristeien
        if i % 2:
            w = -90 + 45 * i
            q = sincos(w)
            m = (CX + RA * q[0], RA * q[1])
            r = [(m[0] + 6.3 * sincos(w + g)[0], m[1] + 6.3 * sincos(w + g)[1]) for g in range(-90, 91, 36)]
            B.profil(r, [(.3, 24.), (.3, 29.), (0, 29.4)], 'weiss', False)
            for e, f in zip(r, r[1:]):
                B.bild(e, f, 29.4, 38.4, 'fi_dom_t', (14, 19), (22, 30), [dict(u=math.dist(e, f) / 2, z=30.6, b=2., h=3.4, bogen='rund', tief=.8)])
                B.N.schraeg([(*e, 38.4), (*f, 38.4), (*m, 42.2)], 'ziegel')
            B.gesims(r, 38.1, 'weiss', .5, .5, False)
            if q[0] > 0:                                       # Sakristei zwischen zwei Konchen
                s = 1 if q[1] > 0 else -1
                e = [(CX + 26.8, s * 19.9), (CX + 19.9, s * 26.8)][::s]
                B.q([(*e[0], -2), (*e[1], -2), (*e[1], 0), (*e[0], 0)], 'weiss')
                B.bild(*e, 0., 25.8, 'fi_dom_s', (21, 28), (0, 25.8))
                g = [(CX + 10.8, s * 26.2), (CX + 26.2, s * 10.8)][::s]
                B.ziegel([(*e[0], 25.8), (*e[1], 25.8), (*g[0], 28.4), (*g[1], 28.4)])
    B.gesims(o, 42.1, 'weiss', .7, .6)
    B.gesims(o, 53., 'weiss', .9, .6)
    a, b = o[1], o[2]                                          # nur an der Südostseite fertig: die weiße Galerie
    B.kiste(a, b, 0., math.dist(a, b), 53.3, 57.8, 0., 1.5, 'fi_dom_t', (0, 21.6), (17.5, 22))
    zs = [55.5 + 35.5 * t for t in ((0, .14, .28, .41, .54, .66, .77, .87, .94, 1.) if st == 0 else (0, .28, .54, .77, 1.) if st == 1 else (0, .4, .75, 1.))]
    prof, v = [(segel(z), z) for z in zs], 0.
    br = B.M.mats['ziegel']['breite']
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        p, q, l = B.ringn(r0, c), B.ringn(r1, c), math.dist((r0, z0), (r1, z1))
        for i in range(8):
            j, h0, h1 = (i + 1) % 8, r0 * .4142, r1 * .4142
            N.flaeche([(*p[i], z0), (*p[j], z0), (*q[j], z1), (*q[i], z1)], 'ziegel', uv=[(-h0 / br, v), (h0 / br, v), (h1 / br, v + l / br), (-h1 / br, v + l / br)])
        v += l / br
    for i in range(8):
        w = -90 + 45 * i
        rippe(B, [(c, r, z) for r, z in prof], w + 22.5, 1.0 if st < 2 else 1.3, .85)
        if st == 0:                                            # Luken im Segel
            q = sincos(w)
            for z in (62., 70., 78.5):
                r, r1 = segel(z - .45) + .06, segel(z + .45) + .06
                for u in ((-6., 0., 6.) if z < 75 else (-3., 3.)):
                    B.q([(CX + q[0] * a - q[1] * (u + b), q[1] * a + q[0] * (u + b), h) for a, b, h in ((r, -.4, z - .45), (r, .4, z - .45), (r1, .4, z + .45), (r1, -.4, z + .45))], 'dunkel')
    # Laterne
    p = B.ringn(5.6, c)
    B.profil(p, [(-.9, 89.6), (.3, 90.4), (.3, 91.8), (-2.6, 91.8)], 'weiss')
    e = B.ringn(2.9, c)
    for i in range(8):
        B.bild(e[i], e[(i + 1) % 8], 91.6, 101.6, 'fi_dom_t', (19, 24), (22, 30), [dict(u=math.dist(e[0], e[1]) / 2, z=92.4, b=1.05, h=6., bogen='rund', tief=.5)] if st == 0 else [])
        if st < 2:
            q = sincos(-90 + 45 * i + 22.5)
            t = (-q[1] * .28, q[0] * .28)
            f = [(5.4, 91.8), (5.4, 97.4), (4.6, 98.2), (3.8, 98.8), (3.1, 100.4), (2.9, 91.8)]
            for s in (-1, 1):
                B.q([(CX + q[0] * r + t[0] * s, q[1] * r + t[1] * s, z) for r, z in f][::-s], 'weiss')
            for (r0, z0), (r1, z1) in zip(f[:4], f[1:5]):
                B.q([(CX + q[0] * r + t[0] * s, q[1] * r + t[1] * s, z) for r, z, s in ((r0, z0, -1), (r0, z0, 1), (r1, z1, 1), (r1, z1, -1))], 'weiss')
    B.profil(e, [(0, 101.2), (.8, 102.), (.8, 102.7), (-.4, 103.2)], 'weiss')
    f = B.ringn(2.6, c)
    B.helm(f, 103., c, 111., 'weiss')
    n = (12, 6, 5)[st]
    N.dreh([(0, 109.4)] + [(1.2 * math.sin(math.pi * k / 6), 110.6 - 1.2 * math.cos(math.pi * k / 6)) for k in range(1, 6)] + [(0, 111.8)] if st == 0 else [(0, 109.4), (1.15, 110.6), (0, 111.8)], 'gold', n=n, mitte=c, zu=False)
    if st < 2:
        N.quader(CX - .1, -.1, 111.6, CX + .1, .1, 114.6, 'gold', ohne='u')
        N.quader(CX - .1, -.85, 113.2, CX + .1, .85, 113.45, 'gold')


def dom(lib, aus):
    lat, lon, nord = DOM
    M = Mal('florence-cathedral', lib, aus, name='Dom Santa Maria del Fiore', gross=2.6, atlas=(2048, 1024, 512))
    stoffe(M, 'fi_dom_u', 'fi_dom_o', 'fi_dom_s', 'fi_dom_t')
    for st in (0, 1, 2):
        B = Werk(M, 'dom%d' % st, st)
        dom_fassade(B)
        dom_schiff(B)
        for w in (90, 0, -90):
            dom_konche(B, w)
        dom_kuppel(B)
        stufe(M, st, B.N, (.08, .4, 1.6))
    w = weltpunkt(lat, lon, nord)
    k = lambda g: [(CX + 28.5 * sincos(g)[0] + 21. / C8 * sincos(g + 45 * i - 22.5)[0], 28.5 * sincos(g)[1] + 21. / C8 * sincos(g + 45 * i - 22.5)[1]) for i in range(-2, 4)]
    u = [(FX - 1.5, -22.6), (FX + 5, -22.6), (CX - 20.5, -22.2)] + k(-90) + k(0) + k(90) + [(CX - 20.5, 22.2), (FX + 5, 22.6), (FX - 1.5, 22.6)]
    M.fertig(lat, lon, nord, wikidata='Q191739', name_lokal='Cattedrale di Santa Maria del Fiore', sicht=9000, **boden([w(*p) for p in u], 52.6, rand=1., saum=14.))


# ---------- Campanile ----------
def campanile(lib, aus):
    lat, lon, nord = 43.773128 - 30.9 / 110950, 11.256628 - 74.8 / 80384, 1.7
    M = Mal('giotto-s-campanile', lib, aus, name='Campanile di Giotto', gross=1.9, atlas=(2048, 1024, 512))
    stoffe(M, 'fi_camp')
    # heller, neutraler Marmor: das Gelbweiß des Doms machte den schlanken Turm in der Welt braun
    M.foto('weiss', 'eu_glatt', 4.8, einfarbig=True, hell=.74, farbe=(1.01, 1., .95), schmutz=.2, var=.06, streifen=.25, kante=0, dreck=(.20, .19, .16))
    Fi = figurensatz(M, ('alter', 'prophet'), 262)
    H, W = 7.225, 6.75
    for st in (0, 1, 2):
        B = Werk(M, 'campanile%d' % st, st, Fi[st])
        e = [(-W, -W), (W, -W), (W, W), (-W, W)]
        lagen = [(0., 31.8, 0, 0.), (31.8, 47.5, 1, 0.), (47.5, 63.2, 1, 0.), (63.2, 80.2, 2, 0.)]
        k = W / H
        for i in range(4):
            a, b = e[i], e[(i + 1) % 4]
            P = B.lage(a, b)
            B.q([P(0, -2), P(2 * W, -2), P(2 * W, 0), P(0, 0)], 'weiss')
            for z0, z1, sp, _ in lagen:
                ls = []
                for s in (-1, 1):
                    if sp == 0:
                        for c in (1.55, 4.15):
                            ls += [dict(u=W + s * c * k, z=17., b=1.3, h=2.6, bogen='spitz', tief=.95), dict(u=W + s * c * k, z=23.1, b=.95, h=2.9, bogen='spitz', tief=.35)]
                            B.figur(*P(W + s * c * k, 0, -.45)[:2], 17., 2.95, 90 * i, i + (c > 2))
                    elif sp == 1:
                        ls.append(dict(u=W + s * 2.15 * k, z=z0 + 3.2, b=2.6 * k, h=5.4, steil=.9, bogen='spitz', tief=1.1, fein=5))
                if sp == 2:
                    ls = [dict(u=W, z=z0 + 3.1, b=5.2 * k, h=6.8, steil=.78, bogen='spitz', tief=1.3, fein=6)]
                B.bild(a, b, z0, z1, 'fi_camp', (sp * H, sp * H + H), (0, z1 - z0), ls, True)
                if st < 2 and sp:                              # Wimperge
                    for c, w, y0, y1 in ((2.15, 1.85, 9.1, 12.9),) if sp == 1 else ((0., 3.45, 11.5, 17.),):
                        for s in (-1, 1) if sp == 1 else (1,):
                            if sp == 1:
                                f = lambda x, y, s=s: (W + s * (x - H) * k, z0 + y)
                                B.poly(P, [(H + c - w, y0), (H + c + w, y0), (H + c, y1)], 'fi_camp', f, .4)
                            else:
                                for t in (-1, 1):
                                    f = lambda x, y, t=t: (W + t * (x - 2 * H) * k, z0 + y)
                                    B.poly(P, [(2 * H, y0), (2 * H + w, y0), (2 * H, y1)], 'fi_camp', f, .4)
                            p = [(W + s * c * k - w * k, z0 + y0), (W + s * c * k + w * k, z0 + y0), (W + s * c * k, z0 + y1)]
                            for q, r in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0])):
                                B.q([P(*q, 0), P(*r, 0), P(*r, .4), P(*q, .4)], 'weiss')
        # achteckige Eckpfeiler
        for x, y in e:
            m = (x * .885, y * .885)
            o = B.ringn(1.62, m) if st < 2 else [(m[0] + 1.62 * p, m[1] + 1.62 * q) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            B.profil(o, [(.25, -2.), (.25, 1.2), (0, 1.6)], 'weiss')
            for a, b in zip(o, o[1:] + o[:1]):
                n = (b[1] - a[1], a[0] - b[0])
                if n[0] * x < -.1 and n[1] * y < .1 or n[1] * y < -.1 and n[0] * x < .1:
                    continue                                   # steckt im Turm
                for z0, z1, sp, _ in lagen:
                    B.bild(a, b, z0, z1, 'fi_camp', (sp * H + 5.25, sp * H + H), (0, z1 - z0))
        g = [(-7.45, -7.45), (7.45, -7.45), (7.45, 7.45), (-7.45, 7.45)]
        for z, v in ((5.9, .25), (12.2, .3), (21.6, .2), (30.9, .45), (46.8, .4), (62.5, .4)):
            B.gesims([(x * .995, y * .995) for x, y in g], z, 'weiss', v, .7)
        B.band([(x * .88, y * .88) for x, y in g], 80.2, 85.2, 'fi_camp', (2 * H, 3 * H), (17, 22), 2.2)
        B.helm([(x * 1.05, y * 1.05) for x, y in g], 84.6, (0., 0.), 88.4, 'ziegel')
        if st < 2:
            B.N.quader(-.09, -.09, 88., .09, .09, 95., 'eisen', ohne='u')
        stufe(M, st, B.N, (.08, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q1031480', name_lokal='Campanile di Giotto', sicht=8000, **boden([w(*p) for p in ((-8, -8), (8, -8), (8, 8), (-8, 8))], 52.9, rand=1., saum=8.))


# ---------- Baptisterium ----------
def baptisterium(lib, aus):
    lat, lon, nord = 43.773128 + 2.2 / 110950, 11.256628 - 126.6 / 80384, 1.7
    M = Mal('florence-baptistery', lib, aus, name='Baptisterium San Giovanni', gross=1.8, atlas=(2048, 1024, 512))
    stoffe(M, 'fi_bapt')
    M.farbton('gruen', (.045, .075, .058), rau=.6, schmutz=.3, var=.15, streifen=.2, kante=0, dichte=.8)
    T, k = 'fi_bapt', .9
    f3 = [1.17 + i * 3.86 for i in range(4)]
    for st in (0, 1, 2):
        B = Werk(M, 'baptisterium%d' % st, st)
        N, o = B.N, B.ringn(17., (0., 0.))
        L = math.dist(o[0], o[1])
        s = L / 13.9
        B.profil(o, [(.6, -2.), (.6, .35), (.25, .5), (.25, .9), (0, 1.)], 'weiss')
        for i in range(8):                                     # 0 Süd, 2 Ost, 4 Nord, 6 West
            a, b = o[i], o[(i + 1) % 8]
            P = B.lage(a, b)
            ls = [dict(u=(x + 1.93) * s, z=8.05 * k, b=3.05 * s, h=7.3 * k, bogen='rund', tief=.4, fein=6) for x in f3[:3]]
            B.bild(a, b, 0., 18.9 * k, T, (0, 13.9), (0, 18.9), ls)
            B.bild(a, b, 18.9 * k, 26.8 * k, T, (0, 13.9), (18.9, 26.8), v=-.3)
            if st < 2:
                for x, e in ((0, 0), (12.75, 1)):              # gestreifte Eckpfeiler
                    B.kiste(a, b, x * s, (x + 1.15) * s, .9 * k, 18.9 * k, 0., .35, T, (x, x + 1.15), (.9, 18.9), 'ou' + 'lr'[e])
                for x in f3:                                   # Pilaster unten, Halbsäulen oben
                    B.kiste(a, b, (x - .26) * s, (x + .26) * s, .9 * k, 7. * k, 0., .38, T, (x - .24, x + .24), (.9, 7.), 'ou')
                    B.kiste(a, b, (x - .22) * s, (x + .22) * s, 8.3 * k, 15.3 * k, 0., .36, T, (x - .2, x + .2), (8.3, 15.3), 'u')
                if i in (0, 2, 4):
                    c = L / 2
                    B.kiste(a, b, c - 2.35, c + 2.35, .0, 7.6, 0., .7, T, (14, 18.5), (0, 8))
                    B.kasten(a, b, c - 2.9, c + 2.9, -.5, .18, 0., 1.6, 'weiss', 'u')
        B.gesims(o, 7. * k, 'weiss', .65, .8)
        B.gesims(o, 18.9 * k, 'weiss', .6, 1.4)
        B.gesims(o, 26. * k, 'weiss', .75, .9)
        # Scarsella im Westen
        q = [(-16., 6.6), (-20.7, 6.6), (-20.7, -6.6), (-16., -6.6)]
        for a, b in zip(q, q[1:]):
            B.q([(*a, -2), (*b, -2), (*b, 0), (*a, 0)], 'weiss')
            t = math.dist(a, b) / 13.2 * 13.9
            B.bild(a, b, 0., 14.6, T, (0, t) if t < 13 else (0, 13.9), (0, 16.))
        B.band(q, 14.6, 15.8, T, (0, 13.9), (25.35, 26.8), .4, False)
        B.ziegel([(-21.1, 7., 15.7), (-21.1, -7., 15.7), (-16., -7., 17.), (-16., 7., 17.)], 'platte')
        # Zeltdach aus weißen Platten mit Graten
        ue, z0 = B.ringn(17.3, (0., 0.)), 26.6 * k
        B.helm(ue, z0, (0., 0.), 32.4, 'platte')
        if st < 2:
            for i in range(8):
                q = ue[i]
                w = math.degrees(math.atan2(q[1], q[0]))
                rippe(B, [((0, 0), 17.2, z0), ((0, 0), 1.6 * C8, 31.6)], w, .28, .22)
        r = B.ringn(1.75, (0., 0.))
        B.profil(r, [(.5, 30.9), (.5, 32.3), (0, 32.4)], 'weiss')
        if st < 2:
            for x, y in r:
                N.dreh([(.26, 32.3), (.24, 35.2)], 'weiss', n=6 if st == 0 else 4, mitte=(x, y), zu=False)
            N.dreh([(1.2, 32.3), (1.2, 35.2)], 'dunkel', n=8, zu=False)
        else:
            N.dreh([(1.75, 32.3), (1.75, 35.2)], 'platte', n=8, zu=False)
        B.profil(r, [(-.6, 35.1), (.45, 35.1), (.45, 35.7), (0, 35.9)], 'weiss')
        B.helm(B.ringn(2.1, (0., 0.)), 35.7, (0., 0.), 39.4, 'platte')
        if st < 2:
            N.dreh([(0, 39.1), (.45, 39.6), (0, 40.1)], 'gold', n=8, zu=False)
            N.quader(-.05, -.05, 40., .05, .05, 41.4, 'gold', ohne='u')
            N.quader(-.05, -.4, 40.7, .05, .4, 40.82, 'gold')
        stufe(M, st, B.N, (.08, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    u = B.ringn(18.3, (0., 0.))
    M.fertig(lat, lon, nord, wikidata='Q917454', name_lokal='Battistero di San Giovanni', sicht=5000, **boden([w(*p) for p in u], 52.2, rand=1., saum=10.))


# ---------- Palazzo Vecchio ----------
def zinnen(B, ring, z, b, h, luecke, d=.7, schwalbe=False, mat='mauer'):
    """Zinnenkranz; schwalbe: ghibellinisch eingekerbt"""
    if B.st == 2:
        return
    for a, c in zip(ring, ring[1:] + ring[:1]):
        L, P = math.dist(a, c), B.lage(a, c)
        n = max(2, round((L + luecke) / (b + luecke)))
        t = (L - n * b) / (n - 1)
        for i in range(n):
            u = i * (b + t)
            if schwalbe:
                f = [(u, z), (u + b, z), (u + b, z + h), (u + b / 2, z + h * .62), (u, z + h)]
                B.q([P(x, y, 0) for x, y in f], mat)
                B.q([P(x, y, -d) for x, y in f][::-1], mat)
                for (x0, y0), (x1, y1) in zip(f[1:], f[2:] + f[:1]):
                    B.q([P(x0, y0, 0), P(x0, y0, -d), P(x1, y1, -d), P(x1, y1, 0)], mat)
            else:
                B.kasten(a, c, u, u + b, z, z + h, -d, 0., mat, 'u')
                B.q([P(u + b, z, -d), P(u, z, -d), P(u, z + h, -d), P(u + b, z + h, -d)], mat)


def wehrgang(B, ring, z, v, hk, hw, teil, wappen=True):
    """Vorkragender Wehrgang: Bögen auf Konsolen über dem Ring, z = Unterkante der Bögen, hk Bogenhöhe, hw Wandhöhe darüber. Liefert den äußeren Ring"""
    o, st = aussen(ring, v), B.st
    for a, b in zip(o, o[1:] + o[:1]):
        L, P = math.dist(a, b), B.lage(a, b)
        n = max(2, round(L / teil))
        t = L / n
        w = t * .78
        if st == 2:
            B.q([P(0, z), P(L, z), P(L, z + hk + hw), P(0, z + hk + hw)], 'mauer')
            continue
        i0 = len(B.N.f)
        B.N.wand(a, b, z, z + hk + hw, 'mauer', [dict(u=(i + .5) * t, z=z, b=w, h=hk - w / 2, bogen='rund', fuell='fi_pv' if wappen else 'mauer', tief=v if 0 < i < n - 1 else .35) for i in range(n)], laibung='stein', plan=B.M.plan((b[1] - a[1], a[0] - b[0], 0.)), fein=4 if st == 0 else 2)
        for j in range(i0, len(B.N.f)):
            idx, m, *r = B.N.f[j]
            if m == 'fi_pv':
                p = [B.N.v[i] for i in idx]
                u = [((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / L for x, y, _ in p]
                c = (min(u) + max(u)) / 2
                B.N.f[j] = (idx, m, [B.uv(m, 5.2 + (q - c) / w * 2.4, .05 + (e[2] - z) / hk * 3.8) for q, e in zip(u, p)], *r[1:])
        for i in range(n + 1):                                 # Konsolen
            u0, u1 = max(0, i * t - (t - w) / 2), min(L, i * t + (t - w) / 2)
            f = [(0, z), (0, z - hk * .28), (-v * .5, z - hk * .7), (-v, z - hk * 1.05)]
            for (v0, z0), (v1, z1) in zip(f, f[1:]):
                B.q([P(u0, z1, v1), P(u1, z1, v1), P(u1, z0, v0), P(u0, z0, v0)], 'stein')
            for u, s in ((u0, -1), (u1, 1)):
                B.q(([P(u, z_, v_) for v_, z_ in f] + [P(u, z, -v)])[::s], 'stein')
    return o


def pv_fenster(B, a, b, us, z, art='zwei', g=1.):
    x, y, w, h = {'zwei': (0, 0, 3.4, 4.95), 'klein': (12.2, .1, 1.6, 2.2), 'rund': (14., .1, 1.8, 2.35), 'tor': (0, 5.4, 5, 5.7), 'uhr': (7., 0, 5, 5)}[art]
    if B.st == 2 and art not in ('zwei', 'uhr'):
        return
    for u in us:
        B.kiste(a, b, u - w * g / 2, u + w * g / 2, z, z + h * g, 0., .16, 'fi_pv', (x, x + w), (y, y + h), 'ou', 'stein')


def vecchio(lib, aus):
    lat, lon, nord = 43.769212 + 14.8 / 110950, 11.256682 - 57.45 / 80384, 11.7
    c, s = sincos(nord)
    n = lambda e, no: ((e + 57.45) * c - (no - 14.8) * s, (e + 57.45) * s + (no - 14.8) * c)
    M = Mal('palazzo-vecchio', lib, aus, name='Palazzo Vecchio', gross=2.3, atlas=(2048, 1024, 512))
    stoffe(M, 'fi_pv')
    M.foto('mauer', 've_rustika', 3.2, einfarbig=True, hell=.30, farbe=(1.24, 1., .66), schmutz=.5, var=.16, streifen=.45, kante=0, dreck=(.08, .06, .04))
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, hell=.33, farbe=(1.22, 1., .68), schmutz=.45, var=.12, streifen=.4, kante=0, dreck=(.10, .08, .05))
    M.foto('putz', 'plastered_wall', 2.6, einfarbig=True, hell=.40, farbe=(1.25, 1., .62), schmutz=.45, var=.10, streifen=.5, kante=0, dreck=(.18, .13, .07))
    M.farbton('kupfer', (.16, .26, .20), rau=.7, schmutz=.4, var=.16, streifen=.4, kante=0, dichte=1.)
    R = [n(*p) for p in ((-52.9, 36.8), (-62, -7.2), (-34.8, -18.7), (-24.8, 30.7))]
    H = [n(*p) for p in ((-34.8, -18.7), (-20.5, -25.2), (-1.6, -33.2), (21.6, -51.7), (39, -29.4), (63.4, 23), (12, 30), (-24.8, 30.7))]
    TU = [n(*p) for p in ((-57.3, 15.1), (-59.5, 4.4), (-52.6, 3.1), (-50.4, 13.7))]
    for st in (0, 1, 2):
        B = Werk(M, 'vecchio%d' % st, st)
        B.profil(R, [(.7, -2.), (.7, .9), (.2, 1.2), (.2, 1.6), (0, 1.8)], 'stein')
        for i in range(4):
            a, b = R[i], R[(i + 1) % 4]
            L = math.dist(a, b)
            B.wand(a, b, 33.6, 'mauer', z0=-1., sockel=False)
            if i == 2:
                continue
            k = max(2, round(L / 7.4))
            us = [L * (j + .5) / k for j in range(k)]
            pv_fenster(B, a, b, us, 13.2)
            pv_fenster(B, a, b, us, 22.6)
            pv_fenster(B, a, b, us, 7.6, 'klein')
            pv_fenster(B, a, b, us[::2], 29.2, 'klein', .8)
            pv_fenster(B, a, b, [L * .56 if i == 0 else L * .5], 0., 'tor')
        for z in (12.2, 21.6):
            B.gesims(R, z, 'stein', .3, .5)
        o = wehrgang(B, R, 33.6, 1.9, 2.9, 4.2, 3.1)
        B.gesims(o, 36.7, 'stein', .15, .3)
        for a, b in zip(o, o[1:] + o[:1]):
            L = math.dist(a, b)
            k = round(L / 3.1)
            pv_fenster(B, a, b, [L * (j + .5) / k for j in range(k)][::1 if st == 0 else 2], 37.3, 'rund', .95)
        zinnen(B, o, 40.7, 1.7, 2.3, 1.25)
        B.q([(*p, 40.4) for p in o], 'stein')
        B.helm(aussen(R, -4.), 40.5, tuple(sum(p[i] for p in R) / 4 for i in (0, 1)), 43.6, 'ziegel')
        # hintere Flügel
        for i in range(7):
            a, b = H[i], H[i + 1]
            L = math.dist(a, b)
            B.wand(a, b, 25.5, 'putz' if i > 1 else 'mauer', z0=-2., sockel=False)
            k = max(1, round(L / 6.5))
            for z in (9., 17.):
                pv_fenster(B, a, b, [L * (j + .5) / k for j in range(k)], z, 'klein', 1.3)
        B.gesims(H, 25., 'stein', .6, .5, False)
        m = (sum(p[0] for p in H) / 8, sum(p[1] for p in H) / 8)
        for a, b in zip(H, H[1:] + H[:1]):
            q = [tuple(t + (y - t) * .5 for t, y in zip(m, p)) for p in (a, b)]
            B.ziegel([(*a, 25.4), (*b, 25.4), (*q[1], 30.), (*q[0], 30.)])
            B.ziegel([(*q[0], 30.), (*q[1], 30.), (*m, 30.6)])
        # Arnolfo-Turm, aus der Mitte gerückt und bündig über dem Wehrgang
        T0 = aussen(TU, .5)
        for i in range(4):
            a, b = T0[i], T0[(i + 1) % 4]
            L = math.dist(a, b)
            B.wand(a, b, 70., 'mauer', z0=39., sockel=False)
            pv_fenster(B, a, b, [L * .5], 58., 'klein', .6)
            pv_fenster(B, a, b, [L * .5], 65., 'klein', .6)
        pv_fenster(B, T0[0], T0[1], [math.dist(T0[0], T0[1]) / 2], 46.6, 'uhr', .92)
        o = wehrgang(B, T0, 70., 1.6, 2.4, 6.2, 2.2, False)
        for a, b in zip(o, o[1:] + o[:1]):
            L = math.dist(a, b)
            k = round(L / 2.4)
            pv_fenster(B, a, b, [L * (j + .5) / k for j in range(k)], 73.6, 'rund', .85)
        zinnen(B, o, 78.6, 1.25, 1.9, .95, .5, True)
        B.q([(*p, 78.) for p in o], 'stein')
        q = aussen(TU, -.4)                                    # Glockenstube: vier dicke Rundsäulen
        for x, y in q:
            if st < 2:
                B.N.dreh([(1.15, 78.), (1.05, 78.8), (1.0, 84.4), (1.35, 85.6), (1.35, 86.)], 'stein', n=10 if st == 0 else 6, mitte=(x, y), zu=False)
            else:
                B.N.quader(x - .9, y - .9, 78., x + .9, y + .9, 86., 'stein', ohne='uo')
        q = aussen(TU, .9)
        B.q([(*p, 85.9) for p in q][::-1], 'stein')
        for a, b in zip(q, q[1:] + q[:1]):
            B.wand(a, b, 88.6, 'mauer', z0=85.9, sockel=False)
        B.profil(q, [(0, 87.2), (.45, 87.7), (.45, 88.6), (-.6, 88.6)], 'stein')
        zinnen(B, aussen(q, .45), 88.6, 1., 1.6, .8, .45, True)
        B.q([(*p, 88.5) for p in q], 'stein')
        m = tuple(sum(p[i] for p in TU) / 4 for i in (0, 1))
        B.helm(aussen(TU, -.9), 88.6, m, 93.6, 'kupfer')
        if st < 2:
            B.N.quader(m[0] - .07, m[1] - .07, 93., m[0] + .07, m[1] + .07, 97., 'eisen', ohne='u')
            B.N.dreh([(0, 94.2), (.35, 94.6), (0, 95.)], 'gold', n=8, mitte=m, zu=False)
            B.N.quader(m[0] - .05, m[1] - .6, 96.2, m[0] + .05, m[1] + .6, 96.9, 'gold')
        stufe(M, st, B.N, (.08, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q271928', name_lokal='Palazzo Vecchio', sicht=6000, **boden([w(*p) for p in [R[0], R[1]] + H], 51.6, rand=1.5, saum=12.))


# ---------- Santa Croce ----------
def croce(lib, aus):
    lat, lon, nord = 43.768378 + 28.95 / 110950, 11.262901 - 52.95 / 80384, 29.
    M = Mal('basilica-of-santa-croce', lib, aus, name='Santa Croce', gross=2.2, atlas=(2048, 1024, 512))
    stoffe(M, 'fi_croce')
    M.foto('bruch', 'medieval_blocks_02', 3., einfarbig=True, hell=.34, farbe=(1.16, 1., .74), schmutz=.5, var=.16, streifen=.4, kante=0, dreck=(.12, .10, .07))
    Fi = figurensatz(M, ('alter',), 900)
    T, HB, SY = 'fi_croce', 18.75, 1.115
    for st in (0, 1, 2):
        B = Werk(M, 'croce%d' % st, st, Fi[st])
        N = B.N
        a, b = (0., HB), (0., -HB)
        P = B.lage(a, b)
        B.q([P(0, -2), P(2 * HB, -2), P(2 * HB, 0), P(0, 0)], 'weiss')
        tor = [dict(u=HB, z=0., b=6.6, h=8.8, steil=.84, bogen='spitz', tief=1.2, fein=7)] + [dict(u=HB + s * 13.3, z=0., b=3.9, h=6.6, steil=.84, bogen='spitz', tief=.9) for s in (-1, 1)]
        B.bild(a, b, 0., 18.2, T, (0, HB), (0, 18.2), tor, True)
        B.bild((0, 10.1), (0, -10.1), 18.2, 28.3, T, (0, 10.1), (18.2, 28.3), [dict(u=10.1, z=23.95 - 2.55, b=5.1, h=1, bogen='kreis', tief=.6, fein=7)], True)
        for s in (-1, 1):
            f = lambda x, y, s=s: (HB + s * x, y)
            B.poly(P, [(0, 28.3), (10.1, 28.3), (10.1, 29.4), (0, 38)], T, f, 0.)
            B.poly(P, [(9.9, 18.2), (16.7, 18.2), (13.3, 22.3)], T, f, 0.)
            if st < 2:
                g = lambda x, y, s=s: (HB + s * x, y)
                def platte(pts, v, unten=True):
                    B.poly(P, pts, T, g, v)
                    for i in range(len(pts)):
                        p, r = pts[i], pts[(i + 1) % len(pts)]
                        if p[0] == r[0] == 0:
                            continue
                        w = [P(*g(*p), 0), P(*g(*r), 0), P(*g(*r), v), P(*g(*p), v)]
                        B.q(w if s > 0 else w[::-1], 'weiss')
                platte([(0, 11.95), (4.1, 11.95), (0, 17.1)], .7)
                platte([(10.7, 8.45), (15.9, 8.45), (13.3, 12.4)], .55)
                platte([(0, 35.6), (9.9, 27.3), (9.9, 29.2), (0, 37.9)], .6)
                platte([(9.9, 18.2), (16.7, 18.2), (13.3, 22.3)], .45)
            for x0, x1, h in ((8.05, 10.15, 29.4), (16.7, 18.75, 18.3)):
                q = sorted((HB + s * x0, HB + s * x1))
                B.kiste(a, b, *q, 0., h, 0., .9, T, (x0, x1), (0, h), 'u', um=s < 0)
                m = P((q[0] + q[1]) / 2, 0, -.05)[:2]          # Fialen
                r = .85 if x0 < 10 else .75
                h1 = 35.4 if x0 < 10 else 22.6
                if st < 2:
                    N.quader(m[0] - r, m[1] - r, h, m[0] + r, m[1] + r, h + (h1 - h) * .45, 'weiss', ohne='u')
                    e = [(m[0] - r * 1.15, m[1] - r * 1.15), (m[0] + r * 1.15, m[1] - r * 1.15), (m[0] + r * 1.15, m[1] + r * 1.15), (m[0] - r * 1.15, m[1] + r * 1.15)]
                    B.helm(e, h + (h1 - h) * .45, m, h1, 'weiss')
            if st < 2:
                for z in (8.6, 12.9, 17.3):
                    q = sorted((HB + s * 4.9, HB + s * 8.05)) if z < 14 else sorted((HB + s * 0., HB + s * 8.05))
                    B.kasten(a, b, *q, z + .3, z + .7, 0., .4, 'weiss', 'lr')
                    B.kasten(a, b, *sorted((HB + s * 10.15, HB + s * 16.7)), z + .3, z + .7, 0., .4, 'weiss', 'lr')
                B.kasten(a, b, *sorted((HB, HB + s * 8.05)), 27.95, 28.35, 0., .5, 'weiss', 'lr')
            # Schirmwand von hinten und an den Seiten
            y = s * HB
            e = [(0, y), (2., y)] if s < 0 else [(2., y), (0, y)]
            B.q([(*e[0], -2), (*e[1], -2), (*e[1], 18.2), (*e[0], 18.2)], 'weiss')
            y = s * 10.1
            e = [(0, y), (2., y)] if s < 0 else [(2., y), (0, y)]
            B.q([(*e[0], 15), (*e[1], 15), (*e[1], 29.4), (*e[0], 29.4)], 'weiss')
            d = [(0, s * 10.1, 29.4), (2., s * 10.1, 29.4), (2., 0, 38.), (0, 0, 38.)]
            B.q(d if s < 0 else d[::-1], 'weiss')
            d = [(2., s * 18.75, 0), (2., s * 18.75, 18.2), (2., s * 16.7, 18.2), (2., s * 13.3, 22.3), (2., s * 9.9, 18.2), (2., s * 9.9, 0)]
            B.q(d if s > 0 else d[::-1], 'bruch')
            for (y0, z0), (y1, z1) in (((16.7, 18.2), (13.3, 22.3)), ((13.3, 22.3), (9.9, 18.2))):
                d = [(0, s * y0, z0), (2., s * y0, z0), (2., s * y1, z1), (0, s * y1, z1)]
                B.q(d if s < 0 else d[::-1], 'weiss')
            # Seitenschiffe mit Quergiebeln, Obergaden, Dächer
            X1, k = 90.5, 7
            t = (X1 - 2.) / k
            w = [(2., -18.), (X1, -18.)] if s < 0 else [(X1, 18.), (2., 18.)]
            Q, L = B.lage(*w), X1 - 2.
            for i in range(k):
                for j in (0, 1):
                    u0, u1 = L * (i + j / 2) / k, L * (i + j / 2 + .5) / k
                    B.bild(Q(u0, 0)[:2], Q(u1, 0)[:2], -1.5, 14., T, (18.85, 24.95), (0, 15.5), [dict(u=(u1 - u0) / 2, z=3.05, b=1.6, h=4.9, steil=.95, bogen='spitz', tief=.6)])
                u0, u1 = L * i / k, L * (i + 1) / k
                m = (u0 + u1) / 2
                B.q([Q(u0, 14.), Q(u1, 14.), Q(m, 17.6)], 'bruch')
                tief = -8.4
                B.ziegel([Q(u0, 13.95, tief), Q(u0, 13.95, .5), Q(m, 17.7, .5), Q(m, 17.7, tief)])
                B.ziegel([Q(u1, 13.95, .5), Q(u1, 13.95, tief), Q(m, 17.7, tief), Q(m, 17.7, .5)])
                if st < 2:
                    B.kasten(*w, u0 - .55, u0 + .55, -1.5, 13., 0., .7, 'bruch', 'u', .6)
                    for p, r in (((u0, 13.95), (m, 17.7)), ((m, 17.7), (u1, 13.95))):
                        B.q([Q(p[0], p[1] - .25, .5), Q(r[0], r[1] - .25, .5), Q(r[0], r[1], .5), Q(p[0], p[1], .5)], 'ziegel')
                        B.q([Q(p[0], p[1] - .25, 0), Q(r[0], r[1] - .25, 0), Q(r[0], r[1] - .25, .5), Q(p[0], p[1] - .25, .5)], 'bruch')
            w = [(2., -9.6), (X1, -9.6)] if s < 0 else [(X1, 9.6), (2., 9.6)]
            Q = B.lage(*w)
            for i in range(k):
                u0, u1 = L * i / k, L * (i + 1) / k
                B.bild(Q(u0, 0)[:2], Q(u1, 0)[:2], 13., 22.6, T, (18.85, 24.95), (18.4, 28.))
            B.gesims(w, 22.3, 'bruch', .4, .4, False)
            d = [(X1, s * 10.4, 22.4), (X1, 0, 30.2), (X1, 0, 22.4)]
            B.q(d if s > 0 else d[::-1], 'bruch')
            d = [(1.9, s * 10.4, 22.4), (X1, s * 10.4, 22.4), (X1, 0, 30.2), (1.9, 0, 30.2)]
            B.ziegel(d if s < 0 else d[::-1])
        B.q([(2., -10.1, 15.), (2., 10.1, 15.), (2., 10.1, 29.4), (2., 0, 38.), (2., -10.1, 29.4)], 'bruch')
        # Querhaus und Chor
        q = [(90.5, -30.5), (110.5, -30.5), (110.5, -9.), (117., -9.), (117., 9.), (110.5, 9.), (110.5, 30.5), (90.5, 30.5)]
        for p, r in zip(q, q[1:] + q[:1]):
            h = 26. if abs(p[1]) < 20 and abs(r[1]) < 20 else 21.
            B.wand(p, r, h if p[0] != r[0] or h > 21 else 21., 'bruch', z0=-2., sockel=False)
        for s in (-1, 1):
            d = [(89.9, s * 31., 20.9), (89.9, 0, 20.9), (100.5, 0, 27.6), (100.5, s * 31., 27.6)]
            B.ziegel(d if s > 0 else d[::-1])
            d = [(111.1, s * 31., 20.9), (111.1, 0, 20.9), (100.5, 0, 27.6), (100.5, s * 31., 27.6)]
            B.ziegel(d if s < 0 else d[::-1])
            d = [(90.5, s * 30.5, 21.), (110.5, s * 30.5, 21.), (100.5, s * 30.5, 27.4)]
            B.q(d if s < 0 else d[::-1], 'bruch')
            d = [(98., s * 9.5, 25.9), (117.5, s * 9.5, 25.9), (117.5, 0, 31.), (98., 0, 31.)]
            B.ziegel(d if s < 0 else d[::-1])
        B.q([(117., -9., 26.), (117., 9., 26.), (117., 0, 30.8)], 'bruch')
        # Glockenturm rechts hinten
        m, r = (100., -15.), 3.6
        e = [(m[0] - r, m[1] - r), (m[0] + r, m[1] - r), (m[0] + r, m[1] + r), (m[0] - r, m[1] + r)]
        for p, q in zip(e, e[1:] + e[:1]):
            B.wand(p, q, 62., 'bruch', [dict(u=r, z=z, b=2.2, h=h, bogen='spitz', fuell='dunkel', tief=.8) for z, h in ((34., 3.), (44., 4.5), (53., 5.))], z0=15., sockel=False, lai='bruch')
        for z in (31., 41.5, 51., 61.5):
            B.gesims(e, z, 'bruch', .4, .5)
        for p, q in zip(e, e[1:] + e[:1]):
            B.q([(*p, 62.), (*q, 62.), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 66.5)], 'bruch')
        B.helm(e, 62., m, 78., 'bruch')
        N.strecke(1., SY, 1.)                                 # das Bild ist 37,5 m breit gezeichnet, die Fassade misst 41,8
        # Stufen und Dante-Denkmal links der Fassade
        a, b = (0., HB * SY), (0., -HB * SY)
        for i in range(3):
            B.kasten(a, b, -1. if i == 0 else 0., 2 * HB * SY + (1. if i == 0 else 0), -1., .18 * (i + 1) - .18, 0., 3.2 - i * .7, 'weiss', 'u') if i else B.kasten(a, b, -1., 2 * HB * SY + 1., -1., .06, 0., 3.4, 'weiss', 'u')
        x, y = -6.2, 17.4
        for r, z0, z1 in ((2.3, -1., .45), (1.7, .45, .95), (1.15, .95, 3.9), (1.45, 3.9, 4.3)):
            N.quader(x - r, y - r, z0, x + r, y + r, z1, 'weiss', ohne='u')
        if st < 2:
            for i in range(4):                                 # Löwen mit Wappenschild an den Ecken des Sockels
                g = sincos(45 + 90 * i)
                p = (x + g[0] * 1.95, y + g[1] * 1.95)
                N.dreh([(.42, .95), (.46, 1.6), (.3, 2.1), (.33, 2.4), (.2, 2.75), (0, 2.8)], 'figur', n=8 if st == 0 else 5, mitte=p, zu=False)
            B.figur(x, y, 4.3, 5.4, -90, 0, 'figur')
            if st == 1 and not getattr(M, 'probe', False):
                N.dreh([(.95, 4.3), (.75, 6.5), (.8, 8.2), (.38, 8.8), (.4, 9.5), (0, 9.7)], 'figur', n=7, mitte=(x, y), zu=False)
        stufe(M, st, B.N, (.08, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    u = [(-3.5, -21.6), (90., -21.3), (90., -35.), (111., -35.), (118.5, -11.), (118.5, 11.), (111., 38.), (90., 38.), (90., 21.3), (-3.5, 21.6)]
    aus = u[:-1] + [(71., 21.3), (71., 30.), (47., 30.), (47., 21.3), (-3.5, 21.6)]  # die Zunge trifft die Mitte des niedrigen Anbaus der Karte an der Nordseite, sonst stünde dort ein Haus vor der Kirche
    M.fertig(lat, lon, nord, wikidata='Q51182', name_lokal='Basilica di Santa Croce', sicht=5000, **{**boden([w(*p) for p in u], 51.6, rand=1., saum=10.), 'grund': [w(*p) for p in aus]})


# ---------- David am Piazzale Michelangelo ----------
def david_figur(M, dreiecke):
    """David, Höhe 1, Blick nach -y: Körper des Speerträgers (linker Unterarm zur Schulter gehoben, wie er die Schleuder hält) mit dem echten Kopf des David; beide Scans CC0"""
    if getattr(M, 'probe', False):
        return None
    import numpy as np

    def punkte(ob):
        co = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get('co', co)
        return co.reshape(-1, 3)
    leib = figur_scan(M, 'kas11', 90000, schnitt=.066)
    E = np.array((.135, .055, .665))                           # linker Ellbogen

    def arm(co, _):
        co = co.copy()
        t = np.clip((E[1] + .02 - co[:, 1]) / .07, 0, 1) * np.clip((co[:, 0] - .114) / .010, 0, 1) * ((co[:, 2] > .56) & (co[:, 2] < .74))
        w = math.radians(-82) * t * t * (3 - 2 * t)
        y, z = co[:, 1] - E[1], co[:, 2] - E[2]
        co[:, 1], co[:, 2] = E[1] + y * np.cos(w) - z * np.sin(w), E[2] + y * np.sin(w) + z * np.cos(w)
        return co
    M.forme(leib, arm)
    co = punkte(leib)
    hals = co[(co[:, 2] > .845) & (co[:, 2] < .862) & (abs(co[:, 0]) < .06)].mean(0)
    M.schneide(leib, (0, 0, .858), (0, 0, -1))
    kopf = figur_scan(M, 'kas2232', 60000, drehen=90)
    co = punkte(kopf)
    o = co[(co[:, 2] > .33) & (co[:, 2] < .37)].mean(0)
    M.schneide(kopf, (0, 0, .33), (0, 0, 1))
    g = .222
    M.forme(kopf, lambda c, _: np.stack([hals[0] + g * (c[:, 0] - o[0]), hals[1] - .004 + g * (c[:, 1] - o[1]), .836 + g * (c[:, 2] - .33)], 1))
    ob = M.verschmelze([leib, kopf], .0045, 1)
    return M.dezimiere(ob, dreiecke, 'david_%d' % dreiecke, wichtig=(lambda c: c[:, 2] > .86, .28))


def liegend(M, dreiecke, spiegel):
    """Liegende Figur der vier Tageszeiten: ruhender Adonis (CC0), Höhe 1, Länge 2,6"""
    if getattr(M, 'probe', False):
        return None
    ob = figur_scan(M, 'kas472', 30000, schnitt=.10, spiegel=spiegel)
    return M.dezimiere(M.verschmelze([ob], .02, 1), dreiecke, 'liegend_%d%d' % (dreiecke, spiegel))


def david(lib, aus):
    """Denkmal in der Platzmitte und die Balustrade der Terrasse zur Stadt; wo die Strecke auf die Terrasse kommt und sie verlässt, ist die Brüstung offen"""
    lat, lon, nord = 43.76293, 11.26507, 0.
    M = Mal('piazzale-michelangelo-david', lib, aus, name='David am Piazzale Michelangelo', gross=1.2, atlas=(2048, 1024, 512))
    stoffe(M)
    M.foto('gelaender', 'eu_glatt', 4.8, einfarbig=True, gitter=(3, 1., .56, .15), dichte=.5, hell=.5, farbe=(1.05, 1., .88), schmutz=.3, var=.1, streifen=.3, kante=0)
    M.foto('sockel', 'eu_quader', 4.8, einfarbig=True, hell=.50, farbe=(1.03, 1., .92), schmutz=.4, var=.12, streifen=.4, kante=0, dreck=(.14, .13, .10))
    M.foto('dunkelstein', 'eu_quader', 4.8, einfarbig=True, hell=.17, farbe=(1.04, 1., .88), schmutz=.5, var=.15, streifen=.5, kante=0, dreck=(.05, .05, .04))
    M.farbton('rotmarmor', (.29, .155, .12), rau=.6, schmutz=.5, var=.35, streifen=.2, kante=0, dichte=1.2)
    M.farbton('bronze', (.095, .160, .135), rau=.6, schmutz=.6, var=.22, streifen=.6, kante=.12, dreck=(.03, .045, .035), dichte=2.)
    pr = getattr(M, 'probe', False)
    voll = None if pr else david_figur(M, 9000)
    D = {0: voll, 1: None if pr else M.dezimiere(voll, 1900, 'david_mittel', wichtig=(lambda c: c[:, 2] > .86, .25)), 2: None if pr else M.dezimiere(voll, 260, 'david_fern')}
    Li = {0: [liegend(M, 2200, s) for s in (False, True)], 1: [liegend(M, 420, s) for s in (False, True)], 2: []}
    ZUG = [[(-27.5, 22.8), (-20.5, 21.2), (-17.6, 23.2)], [(-.5, 28.7), (7., 27.2), (13.2, 25.6)], [(22.3, 11.7), (28.3, 10.2), (41., 7.3), (59.3, 3.2), (66.5, 1.6), (72.6, -6.8), (72.2, -14.5)]]
    for st in (0, 1, 2):
        B = Werk(M, 'david%d' % st, st)
        N = B.N
        q = lambda r, z0, z1, mat='sockel', ohne='u': N.quader(-r, -r, z0, r, r, z1, mat, ohne=ohne)
        q(4.1, -1.8, .18, 'platte')
        q(3.7, .18, .36, 'platte')
        ring = lambda r, e=0.: [(-r, -r + e), (-r + e, -r), (r - e, -r), (r, -r + e), (r, r - e), (r - e, r), (-r + e, r), (-r, r - e)] if e else [(-r, -r), (r, -r), (r, r), (-r, r)]
        B.profil(ring(2.95, .9), [(.2, .3), (.2, .7), (0, .85), (0, 1.75), (.14, 1.85), (.14, 2.), (-.35, 2.05)], 'dunkelstein')
        B.profil(ring(2.5, .75), [(.1, 2.), (.1, 2.2), (0, 2.3), (0, 3.2), (.2, 3.35), (.2, 3.55), (-1.4, 3.65)], 'sockel')
        B.profil(ring(1.2), [(.35, 3.6), (.22, 4.), (0, 4.3), (0, 6.), (.12, 6.15), (.28, 6.35), (.28, 6.55), (-.3, 6.65)], 'sockel')
        B.profil(ring(.98), [(.06, 6.6), (0, 6.75), (0, 7.05), (.06, 7.1), (.06, 7.2), (-.9, 7.2)], 'sockel')
        if st < 2:
            for i in range(4):
                c, s = sincos(90 * i - 90)
                r = ring(1.2)
                B.kasten(r[i], r[(i + 1) % 4], .35, 2.05, 4.55, 5.75, 0., .05, 'rotmarmor')
                r = ring(2.5)
                B.kasten(r[i], r[(i + 1) % 4], 1.75, 3.25, 2.45, 3.05, 0., .05, 'rotmarmor')
                for u in (.95, 3.65):
                    B.kasten(r[i], r[(i + 1) % 4], u - .28, u + .28, 2.45, 3.05, 0., .05, 'rotmarmor')
                B.standbild(Li[st][i % 2] if Li[st] else None, 1.86 * c, 1.86 * s, 3.55, 1.06, 90 * i, 'bronze')
        B.standbild(D[st], 0., 0., 7.17, 5.1, 180., 'bronze')
        for zug in ZUG:
            for a, b in zip(zug, zug[1:]):                     # Mauer der Terrasse unter der Brüstung
                B.kasten(a, b, 0., math.dist(a, b), -3., .32, -.25, .25, 'sockel', 'u')
                B.kasten(b, a, 0., math.dist(a, b), -3., .32, -.25, .25, 'sockel', 'uolr')
            if st < 2:
                B.gelaender(zug, .32, .82, 'weiss', abst=.32)
            else:
                for a, b in zip(zug, zug[1:]):
                    B.kasten(a, b, 0., math.dist(a, b), .32, 1.1, -.12, .12, 'sockel', 'u')
                    B.kasten(b, a, 0., math.dist(a, b), .32, 1.1, -.12, .12, 'sockel', 'uolr')
        stufe(M, st, N, (.03, .12, .5))
    w = weltpunkt(lat, lon, nord)
    p = [(-24, -22), (60, -22), (64, 2), (58, 24), (38, 42), (0, 46), (-22, 34)]
    M.fertig(lat, lon, nord, name_lokal='Piazzale Michelangelo', sicht=1500, hoehe=89.6, grund=[w(*e) for e in ((-4.2, -4.2), (4.2, -4.2), (4.2, 4.2), (-4.2, 4.2))], eben={'ring': [w(*e) for e in p], 'hoehe': 89.6, 'rand': 2., 'saum': 22.})


# ---------- Torre San Niccolò ----------
def niccolo(lib, aus):
    """Stadttor am Arno, 45 m: Außenseite nach Osten mit Torbogen, zwei Reihen zu drei Fenstern und Wehrgang auf Kragsteinen; zur Stadt hin offen in drei gewölbten Geschossen. Maße aus Umriss (Karte) und S/salzburg2/ref2/n3"""
    lat, lon, nord = 43.764482, 11.264865, -2.
    M = Mal('tower-of-san-niccolo', lib, aus, name='Torre San Niccolò', gross=1.5, atlas=(1024, 1024, 512))
    M.foto('mauer', 've_rustika', 3.2, einfarbig=True, hell=.30, farbe=(1.18, 1., .72), schmutz=.5, var=.2, streifen=.5, kante=0, dreck=(.08, .06, .04))
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, hell=.33, farbe=(1.16, 1., .74), schmutz=.45, var=.12, streifen=.4, kante=0, dreck=(.10, .08, .05))
    M.farbton('dunkel', (.024, .022, .020), rau=.9, schmutz=.2, var=.15, streifen=.1, kante=0, dichte=.6)
    X, Y, D = 6.1, 7.9, 1.6
    for st in (0, 1, 2):
        B = Werk(M, 'niccolo%d' % st, st)
        N = B.N
        nah = st < 2
        fe = [dict(u=Y + s * 3.3, z=z, b=1.15, h=1.9, bogen='rund', tief=D, fein=3) for z in (18.3, 30.) for s in (-1, 0, 1)] if nah else []
        tor = dict(u=Y, z=0., b=7.8, h=7.4, bogen='rund', tief=D, fein=(8, 5, 4)[st])
        N.wand((X, -Y), (X, Y), 0., 41.4, 'mauer', [tor] + [q for q in fe if q['u'] != Y] + [q for q in fe if q['u'] == Y])
        N.wand((X - D, Y), (X - D, -Y), 0., 41.4, 'mauer', [dict(q, tief=.01) for q in [tor] + fe])
        for a, b in (((-X, -Y), (X, -Y)), ((X, Y), (-X, Y))):
            B.wand(a, b, 41.4, 'mauer', sockel=False)
        for y, r in ((-Y + D, 1), (Y - D, -1)):                # Innenseiten der beiden Flanken
            p = [(-X, y, 0), (X - D, y, 0), (X - D, y, 41.4), (-X, y, 41.4)]
            B.q(p[::-1] if r > 0 else p, 'mauer')
        N.wand((-X, Y), (-X, -Y), 0., 41.4, 'mauer', [dict(u=Y, z=z, b=10.2, h=h, bogen='rund', tief=1.2, fein=(8, 5, 3)[st]) for z, h in ((0., 7.4), (14.4, 6.), (27.4, 6.8))])
        for z in (13.4, 26.4, 41.2):                           # Gewölbedecken
            B.q([(-X, -Y, z), (X, -Y, z), (X, Y, z), (-X, Y, z)], 'stein')
            B.q([(-X, Y, z - .9), (X, Y, z - .9), (X, -Y, z - .9), (-X, -Y, z - .9)], 'mauer')
        for a, b in (((X, -Y), (X, Y)), ((-X, -Y), (X, -Y)), ((X, Y), (-X, Y)), ((-X, Y), (-X, -Y))):
            B.q([B.lage(a, b)(u, z) for u, z in ((0, -2.5), (math.dist(a, b), -2.5), (math.dist(a, b), 0), (0, 0))], 'mauer')
        # Wehrgang: nur nach Osten auf hohen Kragsteinen vorgezogen
        P = B.lage((X, -Y), (X, Y))
        V, K = 1.35, 11
        if nah:
            for i in range(K + 1):
                u = .25 + (2 * Y - .5) * i / K
                for s in (-1, 1):
                    q = [P(u + s * .24, 36.6, 0), P(u + s * .24, 40.6, V), P(u + s * .24, 41.6, V), P(u + s * .24, 41.6, 0)]
                    B.q(q if s > 0 else q[::-1], 'stein')
                B.q([P(u - .24, 36.6, 0), P(u + .24, 36.6, 0), P(u + .24, 40.6, V), P(u - .24, 40.6, V)], 'stein')
                if i < K:
                    w = (2 * Y - .5) / K
                    B.kasten((X, -Y), (X, Y), u + .24, u + w - .24, 40.6, 41.6, 0., V - .1, 'mauer', 'lro')
            B.q([P(0, 40.4, .02), P(2 * Y, 40.4, .02), P(2 * Y, 41.4, .02), P(0, 41.4, .02)], 'dunkel')
        else:
            B.q([P(0, 37., 0), P(2 * Y, 37., 0), P(2 * Y, 41.4, V), P(0, 41.4, V)], 'stein')
        r = [(-X - .12, -Y - .12), (X + V, -Y - .12), (X + V, Y + .12), (-X - .12, Y + .12)]
        for a, b in zip(r, r[1:] + r[:1]):
            B.wand(a, b, 43.2, 'mauer', z0=41.4, sockel=False)
        B.q([(*p, 41.4) for p in r][::-1], 'stein')
        B.q([(*p, 43.) for p in r], 'stein')
        if not nah:                                            # im Stadtblick (150 m) steht schon die ferne Form: Fenster und Zinnen gehören zum Umriss
            for z in (18.3, 30.):
                for s in (-1, 0, 1):
                    B.q([P(Y + s * 3.3 - .57, z, .04), P(Y + s * 3.3 + .57, z, .04), P(Y + s * 3.3 + .57, z + 1.9, .04), P(Y + s * 3.3 - .57, z + 1.9, .04)], 'dunkel')
        for a, b, n in ((r[0], r[1], 5), (r[1], r[2], 5), (r[2], r[3], 5), (r[3], r[0], 5)):
            L = math.dist(a, b)
            w = 1.55
            for i in range(n):
                u = (L - w) * i / (n - 1)
                B.kasten(a, b, u, u + w, 43.2, 45., -.7, 0., 'mauer', 'u')
                Q = B.lage(a, b)
                B.q([Q(u + w, 43.2, -.7), Q(u, 43.2, -.7), Q(u, 45., -.7), Q(u + w, 45., -.7)], 'mauer')
        if nah:
            # Torbogen, Nischen mit Spitzgiebel, kleine Türen der Südflanke
            for s in (-1, 1):
                u = Y + s * 5.7
                B.q([P(u - .55, 11.6, .06), P(u + .55, 11.6, .06), P(u + .55, 13.2, .06), P(u, 14.6, .06), P(u - .55, 13.2, .06)], 'dunkel')
                for x in (-1, 1):
                    q = [P(u + x * 1.1, 13., .3), P(u, 15.4, .3), P(u, 14.7, .3), P(u + x * .75, 13., .3)]
                    B.q(q if x > 0 else q[::-1], 'stein')
                B.kasten((X, -Y), (X, Y), u - 1.1, u + 1.1, 10.7, 11.2, 0., .8, 'stein', '')
            for a, b in (((-X, -Y), (X, -Y)), ((X, Y), (-X, Y))):
                Q = B.lage(a, b)
                for u, z, w, h in ((1.8, 11.4, .5, 1.9), (10.4, 11.4, .5, 1.9), (6.1, 9.4, .75, 2.4), (6.6, 37.4, .4, .9)):
                    B.q([Q(u - w, z, .04), Q(u + w, z, .04), Q(u + w, z + h, .04), Q(u + w * .5, z + h + w * .8, .04), Q(u - w * .5, z + h + w * .8, .04), Q(u - w, z + h, .04)], 'dunkel')
                B.kasten(a, b, 4.6, 7.6, 8.9, 9.3, 0., 1.3, 'stein', '')
        stufe(M, st, N, (.08, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q3908806', name_lokal='Torre San Niccolò', sicht=6000, **boden([w(*p) for p in ((-X - .5, -Y - .5), (X + .5, -Y - .5), (X + .5, Y + .5), (-X - .5, Y + .5))], 51.5, rand=4., saum=26.))


ALLE = {'dom': dom, 'campanile': campanile, 'baptisterium': baptisterium, 'vecchio': vecchio, 'croce': croce, 'david': david, 'niccolo': niccolo}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
