# Istanbul: Hagia Sophia (mit den Türben davor), Sultan-Ahmed-Moschee, Neue Moschee, Galataturm, Galatabrücke (Restaurantdeck, Geländer, Angeln), Denkmal am Taksim mit der alten Straßenbahn.
# Achsen je Bau: y nach nord (Kompass, siehe fertig), x rechts davon, z oben. Grundrisse aus der Karte, Höhen aus Fotos und dem Aufmaß von Gurlitt 1912 (gemeinfrei). Nullpunkt = Mitte der Hauptkuppel.
# Aufruf: blender -b --factory-startup -P mark_istanbul.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_dresden import stufe  # noqa: E402
from mark_teile_europa import weltpunkt  # noqa: E402
from mark_teile_sued import MalS as Mal, Teile  # noqa: E402

PI, TAU = math.pi, math.tau
R_ = math.radians
KALK = dict(hell=.40, farbe=(1.07, 1., .88), schmutz=.45, var=.13, streifen=.45, patina=.12, kante=0, dreck=(.115, .10, .08))


def stoffe(M, blei=.30, putz=False, kalk=None):
    """Werkstoffe aller osmanischen Bauten: heller Kalkstein in Lagen, glatte Werkstücke, Bleidächer, Fenster mit Gipsgitter, vergoldete Spitzen"""
    k = {**KALK, **(kalk or {})}
    M.foto('kalk', 'eu_quader', 3.2, einfarbig=True, **k)
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, **{**k, 'hell': k['hell'] * 1.12, 'var': .08})
    M.foto('blei', 've_bleibahn', 4.28, einfarbig=True, hell=blei, farbe=(.95, 1., 1.05), schmutz=.3, var=.13, streifen=.35, patina=.05, kante=0, dreck=(.10, .10, .10))
    M.foto('fenster', 'eu_scheiben', 1.3, einfarbig=True, hell=.105, farbe=(.98, 1., .98), schmutz=.2, var=.12, streifen=.1, kante=0)
    M.farbton('dunkel', (.030, .028, .026), rau=.85, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.5)
    M.farbton('gold', (.80, .50, .09), rau=.32, schmutz=.12, var=.06, streifen=.05, kante=0, dichte=1.2)
    if putz:
        p = dict(einfarbig=True, streu=True, schmutz=.45, var=.16, streifen=.5, patina=.12, kante=0, dreck=(.20, .15, .12))
        M.foto('putz', 'plastered_wall', 3., hell=.37, farbe=(1.42, 1., .80), **p)
        M.foto('rot', 'plastered_wall', 3., hell=.145, farbe=(3.0, .92, .46), **{**p, 'patina': .05})
        M.foto('ziegel', 'ro_ziegel', 1.6, einfarbig=True, hell=.21, farbe=(1.75, 1., .68), schmutz=.4, var=.12, streifen=.3, kante=0)


def kreis(r, n, m=(0., 0.), w0=0., w1=360.):
    zu = abs(w1 - w0 - 360.) < 1e-6
    return [(m[0] + r * math.cos(math.radians(w0 + (w1 - w0) * i / n)), m[1] + r * math.sin(math.radians(w0 + (w1 - w0) * i / n))) for i in range(n if zu else n + 1)]


class Ist(Teile):
    """Bauteile osmanischer und byzantinischer Kuppelbauten in drei Feinheiten"""

    def q(self, pts, mat, uv=None, **kw):
        self.N.flaeche(pts, mat, uv=uv, **kw)

    def w(self, a, b, z0, z1, mat, ls=(), lai=None, **kw):
        """Wand a -> b, außen rechts, mit echten Öffnungen"""
        self.N.wand(a, b, z0, z1, mat, ls if self.st < 2 else (), laibung=lai or mat, plan=self.M.plan((b[1] - a[1], a[0] - b[0], 0.)), fein=(6, 3, 2)[self.st], **kw)

    def ring(self, pts, z0, z1, mat, zu=True):
        for a, b in zip(pts, pts[1:] + (pts[:1] if zu else [])):
            self.w(a, b, z0, z1, mat)

    def platte(self, pts, z, mat):
        self.q([(x, y, z) for x, y in pts], mat)

    def fen(self, P, u, z, b, h, v=.0, rahmen=.2, tief=False, mat='fenster', rmat='stein', bogen=True):
        """Fenster vor der Wand: Gipsgitter mit Rahmen. z Sohle, h bis zum Bogenansatz"""
        st, r = self.st, b / 2
        if st == 2:
            return
        n = (5 if b > 1.55 else 4, 3)[st]
        def um(q, k):
            if not bogen:
                return [(u - q, z - (0 if q == r else rahmen)), (u + q, z - (0 if q == r else rahmen)), (u + q, z + h + q - r), (u - q, z + h + q - r)]
            return [(u - q, z), (u + q, z)] + [(u + q * math.cos(PI * i / k), z + h + q * 1.12 * math.sin(PI * i / k)) for i in range(k + 1)]
        i = um(r, n)
        self.q([P(x, y, v + .03) for x, y in i], mat)
        if st:
            return
        a, V, seit = um(r + rahmen, n), v + (.10 if b > 1.55 else .06), b > 1.55
        for k in range(1 if bogen else 0, len(i)):
            j = (k + 1) % len(i)
            self.q([P(*i[k], V), P(*a[k], V), P(*a[j], V), P(*i[j], V)], rmat)
            if seit:
                self.q([P(*a[k], V), P(*a[k], v), P(*a[j], v), P(*a[j], V)], rmat)
            if tief:
                self.q([P(*i[j], V), P(*i[j], v), P(*i[k], v), P(*i[k], V)], rmat)
        if bogen and seit:
            self.kasten(P(0, 0)[:2], P(1, 0)[:2], u - r - rahmen, u + r + rahmen, z - .16, z, v, v + .18, rmat)

    def fenrund(self, pts, z, b, h, zu=True, jede=1, **kw):
        """Je Feld eines Vielecks ein Fenster in der Mitte"""
        for i, (a, c) in enumerate(zip(pts, pts[1:] + (pts[:1] if zu else []))):
            if i % jede == 0:
                self.fen(self.lage(a, c), math.dist(a, c) / 2, z, b, h, **kw)

    def dreh(self, prof, mat, m=(0., 0.), n=(32, 16, 8), w0=0., w1=360., bahnen=None):
        """Drehkörper über einen Winkelbereich; das Foto läuft mit"""
        k = max(2, round(n[self.st] * (w1 - w0) / 360.)) if not isinstance(n, int) else n
        br = self.M.mats[mat]['breite']
        bahnen = bahnen or max(1, round(TAU * max(r for r, _ in prof) / br))
        zu, v, rg = abs(w1 - w0 - 360.) < 1e-6, 0., []
        for i, (r, z) in enumerate(prof):
            v += math.dist(prof[i - 1], prof[i]) / br if i else 0
            rg.append(([(*p, z) for p in kreis(r, k, m, w0, w1)] if r > 1e-6 else None, v, z))
        t = bahnen * (w1 - w0) / 360.
        for (a, va, za), (c, vc, zc) in zip(rg, rg[1:]):
            for i in range(k):
                j = (i + 1) % k if zu else i + 1
                u0, u1 = t * i / k, t * (i + 1) / k
                if c is None:
                    self.q([a[i], a[j], (*m, zc)], mat, [(u0, va), (u1, va), ((u0 + u1) / 2, vc)])
                elif a is None:
                    self.q([(*m, za), c[j], c[i]], mat, [((u0 + u1) / 2, va), (u1, vc), (u0, vc)])
                else:
                    self.q([a[i], a[j], c[j], c[i]], mat, [(u0, va), (u1, va), (u1, vc), (u0, vc)])

    def kappe(self, m, r, z, h, n=(32, 16, 8), k=(8, 4, 3), w0=0., w1=360., mat='blei', rippen=0):
        """Bleikuppel als Kugelkappe: Halbmesser r, Stich h; Traufe steht etwas vor"""
        R0 = (r * r + h * h) / (2 * h)
        e = math.asin(min(1., r / R0)) if h <= r else PI / 2
        kk = k[self.st]
        p = [(R0 * math.sin(e * (1 - i / kk)), z + h - R0 + R0 * math.cos(e * (1 - i / kk))) for i in range(kk + 1)]
        p[-1] = (0., z + h)
        if self.st == 0:
            p = [(r + (.2 if r > 3 else .08), z - .12)] + p
        self.dreh(p, mat, m, n, w0, w1)
        if rippen and self.st == 0:                                  # Bleifalze, die sich als Rippen abzeichnen
            for i in range(rippen):
                w = math.radians(w0 + (w1 - w0) * (i + .5) / rippen)
                c, s = math.cos(w), math.sin(w)
                for (r0, z0), (r1, z1) in zip(p[1:-1], p[2:]):
                    b0, b1 = .05 + r0 * .010, .05 + r1 * .010
                    g = lambda r, z, t, o: (m[0] + (r + o) * c - t * s, m[1] + (r + o) * s + t * c, z + o * .8)
                    self.q([g(r0, z0, -b0, 0), g(r0, z0, 0, .13), g(r1, z1, 0, .13), g(r1, z1, -b1, 0)], mat)
                    self.q([g(r0, z0, 0, .13), g(r0, z0, b0, 0), g(r1, z1, b1, 0), g(r1, z1, 0, .13)], mat)

    def alem(self, x, y, z, h):
        """Vergoldete Spitze: Glocke, Kugeln, Halbmond"""
        if self.st == 2:
            if h > 5:
                self.N.dreh([(h * .10, z), (0, z + h)], 'gold', n=4, mitte=(x, y), zu=False)
            return
        if self.st == 1:
            self.N.dreh([(h * .20, z - .1), (h * .05, z + h * .28), (h * .07, z + h * .5), (0, z + h)], 'gold', n=5, mitte=(x, y), zu=False)
            return
        if h < 1.2:
            self.N.dreh([(h * .13, z - .05), (0, z + h)], 'gold', n=4, mitte=(x, y), zu=False)
            return
        if h < 2.2:
            self.N.dreh([(0, z - .05), (h * .22, z - .02), (h * .06, z + h * .25), (h * .09, z + h * .42), (h * .02, z + h * .6), (0, z + h)], 'gold', n=5, mitte=(x, y), zu=False)
            return
        p = [(0, -.05), (.24, -.02), (.21, .08), (.09, .22), (.035, .28), (.09, .36), (.03, .43), (.07, .50), (.022, .56), (.05, .62), (.012, .68), (.012, .80)]
        self.N.dreh([(r * h, z + t * h) for r, t in p], 'gold', n=8, mitte=(x, y), zu=False)
        g, r, c = [], h * .10, z + h * .90
        for i in range(9):
            w = math.radians(-235 + 290 * i / 8)
            d = .30 * r * math.sin(PI * i / 8)
            g.append(((r + d * .2) * math.cos(w), (r + d * .2) * math.sin(w), (r - d - .02) * math.cos(w), (r - d - .02) * math.sin(w)))
        for a, b in zip(g, g[1:]):
            f = [(x + a[0], y, c + a[1]), (x + b[0], y, c + b[1]), (x + b[2], y, c + b[3]), (x + a[2], y, c + a[3])]
            self.q(f, 'gold'), self.q(f[::-1], 'gold')

    def minarett(self, x, y, r, z0, z1, balkone, zk, zs, zt, b=None, mat='kalk', fuss='kalk', kanten=16, dreh=0., alem=4.):
        """Minarett: Sockel b breit bis z0, Übergang bis z1, Schaft r, Umgänge auf Stalaktiten in den Höhen balkone, Bleihelm von zk bis zs, Spitze bis zt"""
        st, m, b = self.st, (x, y), b or r * 3.2
        n = (kanten, 8, 4)[st]
        k = b / 2 * math.sqrt(2)
        self.N.dreh([(k, -2.), (k, z0)], fuss, n=4, mitte=m, zu=False)
        self.N.drehe(45. + dreh, um=m, ab=self.N.marke() - 8)
        # Übergang: vom Viereck zum Schaft
        e = kreis(k, 4, m, 45. + dreh, 405. + dreh)
        nn = (n if n % 4 == 0 else 8) if st < 2 else 4
        o = kreis(r * 1.12, nn, m, 45. + dreh, 405. + dreh)
        q = nn // 4
        for i in range(4):
            c, d = e[i], e[(i + 1) % 4]
            for j in range(q):
                u0, u1 = j / q, (j + 1) / q
                l = lambda t: (c[0] + (d[0] - c[0]) * t, c[1] + (d[1] - c[1]) * t, z0)
                self.q([l(u0), l(u1), (*o[(i * q + j + 1) % nn], z1), (*o[i * q + j], z1)], fuss)
        p, z = [(r * 1.12, z1), (r * 1.12, z1 + .5), (r, z1 + .7)] if st == 0 else [(r * 1.05, z1)], z1
        for i, h in enumerate(balkone):
            if st == 2 and i == 1 and len(balkone) > 2:
                continue
            f, R = 1 - .045 * (i + 1), r * 1.78
            if st == 0:
                p += [(r * (f + .045), h - r * 1.25), (r * 1.17, h - r * 1.05), (r * 1.17, h - r * .85), (r * 1.40, h - r * .65), (r * 1.40, h - r * .45), (r * 1.66, h - r * .25), (R, h - .02), (R, h + 1.15), (R - .16, h + 1.15), (R - .16, h + .05), (r * f, h + .05)]
            elif st == 1:
                p += [(r * (f + .045), h - r * 1.2), (R, h - .05), (R, h + 1.15), (r * f, h + 1.0)]
            else:
                p += [(r * (f + .045), h - r), (R, h + .3), (r * f, h + 1.4)]
        f = 1 - .045 * (len(balkone) + 1)
        p += [(r * f, zk - .7), (r * 1.10, zk - .2), (r * 1.10, zk)] if st == 0 else [(r * f, zk)]
        for (r0, a), (r1, c) in zip(p, p[1:]):
            if max(r0, r1) <= r * 1.13 and c - a > 1.5:
                self.N.dreh([(r0, a), (r1, c)], mat, n=n, mitte=m, zu=False)
            else:
                self.N.dreh([(r0, a), (r1, c)], 'stein' if st < 2 else mat, n=n, mitte=m, zu=False)
        self.N.dreh([(r * .8, zk - .1), (r * 1.2, zk - .05), (r * .62, zk + (zs - zk) * .46), (0, zs)] if st == 0 else [(r * (f + .05), zk - .05), (0, zs)], 'blei', n=n, mitte=m, zu=False)
        if st == 0:
            for h in balkone:                                           # Tür zum Umgang
                self.q([(x + r * .97 * c - s * t, y + r * .97 * s + c * t, h + q) for c, s in ((math.cos(math.radians(dreh)), math.sin(math.radians(dreh))),) for t, q in ((-.4, .05), (.4, .05), (.4, 1.9), (-.4, 1.9))], 'dunkel')
        self.alem(x, y, zs - .4, zt - zs + .4)

    def arkade(self, a, b, n, z0, zk, zo, r, d=.6, mat='kalk', hinten=True, saeulen=True, enden=True, smat='stein', auf=1.):
        """Bogenreihe auf Säulen: n Bögen, Kämpfer zk, Oberkante zo, Säulenhalbmesser r, Wandstärke d nach innen. auf: Höhe des Bogens zur halben Weite"""
        P, L, st = self.lage(a, b), math.dist(a, b), self.st
        w, k = L / n, (6, 4, 2)[st]
        if st == 2:
            self.q([P(0, zk, 0), P(L, zk, 0), P(L, zo, 0), P(0, zo, 0)], mat)
            return
        hinten = hinten and st == 0
        for i in range(n):
            u0, u1, c = i * w, (i + 1) * w, (i + .5) * w
            R = w / 2 - r * 1.1
            g = [(c - R * math.cos(PI * j / k), zk + R * auf * math.sin(PI * j / k)) for j in range(k + 1)]
            for v, s in ((0., 1), (-d, -1)) if hinten else ((0., 1),):
                h = k // 2
                f1, f2 = [(u0, zk), g[0]] + g[1:h + 1] + [(c, zo), (u0, zo)], [g[h]] + g[h + 1:] + [(u1, zk), (u1, zo), (c, zo)]
                for f in (f1, f2):
                    self.q([P(x, y, v) for x, y in f][::s], mat)
            for p, q in zip(g, g[1:]):
                self.q([P(*p, 0), P(*p, -d), P(*q, -d), P(*q, 0)], mat)
            self.q([P(u0, zk, 0), P(u0, zk, -d), P(g[0][0], zk, -d), P(g[0][0], zk, 0)], mat)
            self.q([P(g[-1][0], zk, 0), P(g[-1][0], zk, -d), P(u1, zk, -d), P(u1, zk, 0)], mat)
        for i in range(0 if enden else 1, n + (1 if enden else 0)) if saeulen else ():
            x, y, _ = P(min(max(i * w, r), L - r), 0, -d / 2)
            s = r
            self.N.dreh([(s * 1.3, z0), (s * 1.3, z0 + s), (s, z0 + s * 1.3), (s * .92, zk - s * 3), (s * 1.75, zk - .02)] if st == 0 else [(s, z0), (s, zk - s * 2.5), (s * 1.6, zk)], smat, n=(8, 5)[st], mitte=(x, y), zu=False)

    def dachkranz(self, ring, z, h=.55, v=.35, mat='stein', zu=True):
        """Hauptgesims: Hohlkehle und Platte"""
        if self.st == 0:
            self.profil(ring, [(0, z - h), (v * .35, z - h * .7), (v * .45, z - h * .4), (v, z - h * .25), (v, z), (0, z - .12)], mat, zu)
        elif self.st == 1:
            self.profil(ring, [(0, z - h), (v, z - h * .3), (v, z), (0, z - .12)], mat, zu)

    def trommel(self, m, r, z0, z1, n, b, h, zf, mat='kalk', streben=0., w0=0., w1=360., sims=.3, jede=1):
        """Fensterkranz unter einer Kuppel: n Felder; streben: so weit springen die Pfeiler zwischen den Fenstern vor"""
        zu = abs(w1 - w0 - 360) < 1e-6
        k = n if self.st == 0 else n // 2 if self.st == 1 else max(4, n // 4)
        p = kreis(r, k, m, w0, w1)
        self.dreh([(r, z0), (r, z1)], mat, m, k, w0, w1)
        if self.st == 0:
            self.fenrund(p, zf, b, h, zu, jede, rahmen=.13)
        elif self.st == 1:                                              # halb so viele Felder, je zwei Fenster
            for a, c in zip(p, p[1:] + (p[:1] if zu else [])):
                P, l = self.lage(a, c), math.dist(a, c)
                for u in (.25, .75):
                    self.fen(P, l * u, zf, b, h, v=.02)
        if streben and self.st == 0:
            for i in range(n if zu else n + 1):
                w = math.radians(w0 + (w1 - w0) * i / n)
                c, s = math.cos(w), math.sin(w)
                g = lambda q, t, z: (m[0] + q * c - t * s, m[1] + q * s + t * c, z)
                t, R, zs = streben * .42, r + streben, z1 - streben * .7
                self.q([g(R, -t, z0), g(R, t, z0), g(R, t, zs), g(R, -t, zs)], mat)
                self.q([g(r - .2, -t, z0), g(R, -t, z0), g(R, -t, zs), g(r - .2, -t, z1)], mat)
                self.q([g(R, t, z0), g(r - .2, t, z0), g(r - .2, t, z1), g(R, t, zs)], mat)
                self.q([g(R, -t, zs), g(R, t, zs), g(r - .2, t, z1), g(r - .2, -t, z1)], 'blei')
        if self.st < 2 and sims:
            self.dreh([(r, z1 - sims), (r + sims * .8, z1 - .05), (r + sims * .8, z1 + .05), (r - .3, z1 + .12)] if self.st == 0 else [(r, z1 - sims), (r + sims * .8, z1), (r - .3, z1 + .1)], 'stein', m, k, w0, w1)

    def pult(self, a, b, c, d, mat='blei'):
        """Bleidach: a, b Traufe, c, d oben"""
        self.N.schraeg([a, b, c, d], mat)

    def kastenring(self, x0, y0, x1, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def block(self, x0, y0, x1, y1, z0, z1, mat, dach='blei', sims=True):
        r = self.kastenring(x0, y0, x1, y1)
        self.ring(r, z0, z1, mat)
        self.platte(r, z1, dach)
        if sims:
            self.dachkranz(r, z1 + .02, .4, .22)

    def keil(self, x0, y0, x1, y1, z0, za, zb, seite, mat='kalk', deck='stein'):
        """Strebemauer: Kasten mit schräger Oberseite. seite 'e' 'w' 'n' 's': dort ist sie am niedrigsten (Höhe za), gegenüber zb"""
        z = {'e': (zb, za, za, zb), 'w': (za, zb, zb, za), 'n': (zb, zb, za, za), 's': (za, za, zb, zb)}[seite]
        p = self.kastenring(x0, y0, x1, y1)
        o = [(x, y, h) for (x, y), h in zip(p, z)]
        for i in range(4):
            j = (i + 1) % 4
            self.q([(*p[i], z0), (*p[j], z0), o[j], o[i]], mat)
        self.N.schraeg(o, deck)


# ---------- Hagia Sophia ----------
def tuerbe(B, c, r, zw, h, n=8, b=1.2, vorhalle=None):
    """Grabbau eines Sultans: Vieleck mit zwei Fensterreihen, Fensterkranz und Bleikuppel"""
    st = B.st
    p = kreis(r / math.cos(PI / n), n, c, 180 / n, 360 + 180 / n)
    B.ring(p, -2., zw, 'kalk')
    B.platte(p, zw, 'blei')
    B.dachkranz(p, zw + .05, .5, .3)
    for a, d in zip(p, p[1:] + p[:1]):
        P, l = B.lage(a, d), math.dist(a, d)
        k = max(1, int(l / 3.2))
        for i in range(k):
            u = l * (i + .5) / k
            B.fen(P, u, 1.6, b, 2.1, bogen=False, mat='dunkel')
            B.fen(P, u, zw * .56, b, 1.7)
    B.trommel(c, r * .80, zw, zw + 1.5, 16, .8, .5, zw + .3)
    B.kappe(c, r * .80, zw + 1.5, h - zw - 1.5, (24, 12, 6), (6, 3, 1))
    B.alem(*c, h - .1, 2.4)
    if vorhalle and st < 2:                                                        # Eingang mit Säulen und Pultdach
        x0, y0, x1, y1 = vorhalle
        g = B.kastenring(x0, y0, x1, y1)
        B.arkade(g[0], g[1], 3, -1., 3.6, 6., .28), B.arkade(g[1], g[2], 2, -1., 3.6, 6., .28)
        B.arkade(g[3], g[0], 2, -1., 3.6, 6., .28)
        B.platte(B.kastenring(x0 - .4, y0 - .4, x1 + .4, y1), 6.05, 'blei')
        B.dachkranz(g, 6.05, .4, .4)


def hagia(B):
    st, N = B.st, B.N
    # Hauptkuppel: 40 Fenster zwischen 40 Strebepfeilern
    B.dreh([(20., 40.6), (18.9, 41.2)], 'blei', n=(40, 20, 8))
    B.trommel((0., 0.), 16.7, 41., 46.3, 40, 1.15, 2.5, 42., mat='blei', streben=1.9, sims=.45)
    B.dreh([(17.1, 46.25), (15.9, 46.9)], 'blei', n=(40, 20, 8))
    B.kappe((0., 0.), 15.8, 46.9, 8.7, (40, 20, 10), (9, 5, 3), rippen=40)
    B.alem(0., 0., 55.5, 5.2)
    # Kuppelwürfel mit den großen Schildbögen nach Süden und Norden
    X, Y, ZB, ZK = 22.6, 20., 24., 40.6
    for s in (1, -1):
        a, b = ((X, -Y), (X, Y)) if s > 0 else ((-X, Y), (-X, -Y))
        if st < 2:
            B.w(a, b, ZB, ZK, 'putz', [{'u': Y, 'z': ZB + .02, 'b': 22.2, 'h': 1.6, 'bogen': 'rund', 'fuell': 'rot', 'tief': 4.2, 'fein': (12, 6)[st]}], lai='rot')
        else:
            B.w(a, b, ZB, ZK, 'putz')
            P = B.lage(a, b)
            B.q([P(Y + 10.8 * math.cos(PI * i / 6), ZB + 1.6 + 10.8 * math.sin(PI * i / 6), .15) for i in range(7)] + [P(Y - 10.8, ZB, .15), P(Y + 10.8, ZB, .15)], 'rot')
        P = B.lage(a, b)
        for i in range(7):
            B.fen(P, Y + (i - 3) * 2.75, ZB + 1.7, 1.45, 1.9, v=-4.2, rahmen=.22)
        for i in range(5):
            B.fen(P, Y + (i - 2) * 2.9, ZB + 6.1, 1.7, (1.6, 2.4, 2.9)[2 - abs(i - 2)], v=-4.2, rahmen=.22)
        if st == 0:                                                      # Bogenrand, wenig vor der Wand
            B.bogenring(P, Y, ZB + 1.6, 11.1, 12., 0., .16, 'stein', n=16)
        # Strebetürme links und rechts des Schildbogens
        for t0, t1 in ((-18.8, -11.4), (11.2, 18.6)):
            x0, x1 = (X - .1, 36.6) if s > 0 else (-36.6, -X + .1)
            r = B.kastenring(x0, t0, x1, t1)
            B.ring(r, 14., 34.6, 'putz')
            # Kopf mit Rundgiebel an der Stirn, dahinter Bleidach
            e0, e1 = (x1 - 5.2, x1) if s > 0 else (x0, x0 + 5.2)
            f, m = (e1 if s > 0 else e0), (t0 + t1) / 2
            h = (e0 if s > 0 else e1)
            nb = (8, 4, 3)[st]
            bog = [(m + 3.7 * math.cos(PI * i / nb), 36.8 + 2.1 * math.sin(PI * i / nb)) for i in range(nb + 1)]
            stirn = [(f, t0, 34.6), (f, t1, 34.6)] + [(f, y, z) for y, z in bog]
            rueck = [(h, t0, 34.6), (h, t1, 34.6)] + [(h, y, z) for y, z in bog]
            B.q(stirn if s > 0 else stirn[::-1], 'putz'), B.q(rueck[::-1] if s > 0 else rueck, 'putz')
            for i in range(2, len(stirn)):
                j = i + 1 if i + 1 < len(stirn) else 0
                g = [stirn[i], rueck[i], rueck[j], stirn[j]]
                B.q(g[::-1] if s < 0 else g, 'blei' if 2 <= i < len(stirn) - 1 else 'putz')
            g = [stirn[1], rueck[1], rueck[2], stirn[2]]
            B.q(g[::-1] if s < 0 else g, 'putz')
            if s > 0:
                B.pult((h, t0, 34.6), (h, t1, 34.6), (x0, t1, 36.2), (x0, t0, 36.2))
            else:
                B.pult((h, t1, 34.6), (h, t0, 34.6), (x1, t0, 36.2), (x1, t1, 36.2))
            i0, i1 = sorted((x0 if s > 0 else x1, h))
            for y, d in ((t0, 1), (t1, -1)):
                g = [(i0, y, 34.5), (i1, y, 34.5), (h, y, 34.65), (x0 if s > 0 else x1, y, 36.2)] if s < 0 else [(i0, y, 34.5), (i1, y, 34.5), (h, y, 34.65), (x0, y, 36.2)]
                B.q((g if s > 0 else [g[0], g[1], g[3], g[2]])[::d], 'putz')
            if st == 0:                                                  # Rundscheibe im Giebel, Gurte, Schlitze
                P2 = B.lage((f, t0), (f, t1)) if s > 0 else B.lage((f, t1), (f, t0))
                B.q([P2(3.7 + .85 * math.cos(TAU * i / 12), 36.9 + .85 * math.sin(TAU * i / 12), .06) for i in range(12)], 'stein')
                B.dachkranz(B.kastenring(x0, t0, x1, t1), 26.2, .5, .3, 'blei')
                for z in (18.5, 22.2, 28.6, 31.8):
                    B.fen(P2, 3.7, z, .7, .9, rahmen=.12, mat='dunkel')
                for u in (3., 8.):
                    for A in (B.lage((x0, t0), (x1, t0)), B.lage((x1, t1), (x0, t1))):
                        B.fen(A, u + (0 if s > 0 else 2), 29.5, .9, 1.3, rahmen=.14, mat='dunkel')
    for s in (1, -1):
        a, b = ((X, Y), (-X, Y)) if s > 0 else ((-X, -Y), (X, -Y))
        B.w(a, b, ZB, ZK, 'putz')
    B.platte(B.kastenring(-X, -Y, X, Y), ZK, 'blei')
    B.dachkranz(B.kastenring(-X, -Y, X, Y), ZK + .05, .6, .4, 'blei')
    # Halbkuppeln nach Osten (y+) und Westen, mit Fensterkranz; darunter die kleinen Exedren und die Apsis
    for s in (1, -1):
        c, w0, w1 = (0., s * 19.2), (0. if s > 0 else 180.), (180. if s > 0 else 360.)
        B.trommel(c, 16.4, 28.5, 33.8, 15, 1.35, 1.7, 30.6, mat='putz', streben=.9, w0=w0, w1=w1, sims=.35)
        B.kappe(c, 16.6, 33.9, 6.4, (36, 18, 8), (7, 4, 2), w0, w1, rippen=30)
        B.dreh([(18.4, 25.1), (18.4, 27.3)], 'putz', c, (36, 18, 8), w0, w1), B.dreh([(18.4, 27.3), (16.3, 29.2)], 'blei', c, (36, 18, 8), w0, w1)
        B.platte(B.kastenring(-22.6, *sorted((s * 19.9, s * 30.))[:1], 22.6, sorted((s * 19.9, s * 30.))[1]), 25.2, 'blei')
        for t in (-1, 1):                                                 # Exedren in den Ecken
            e = (t * 14.2, s * 26.)
            W0 = {(1, 1): -30., (-1, 1): 60., (-1, -1): 150., (1, -1): 240.}[(t, s)]
            B.trommel(e, 6.4, 22., 27.2, 8, 1.2, 1.6, 23.6, mat='putz', w0=W0, w1=W0 + 150., sims=.25)
            B.kappe(e, 6.6, 27.2, 3.6, (20, 12, 6), (4, 3, 2), W0, W0 + 150.)
        if s < 0:                                                         # Treppentürmchen der Westseite
            for t in (-1, 1):
                tc = (t * 10.2, -35.2)
                B.dreh([(1.7, 20.), (1.7, 31.)], 'putz', tc, (10, 6, 4))
                B.kappe(tc, 1.8, 31., 1.7, (10, 6, 4), (3, 2, 1))
    # Apsis
    p = kreis(7., 6, (0., 37.6), -10., 190.)
    B.ring(p, -2., 24., 'putz', zu=False)
    if st < 2:
        for z, h in ((5.5, 2.4), (13., 3.2), (18.4, 1.9)):
            for a, b in list(zip(p, p[1:]))[1:5]:
                B.fen(B.lage(a, b), math.dist(a, b) / 2, z, 1.7, h)
    B.kappe((0., 37.6), 7.1, 24., 3.4, (24, 12, 6), (4, 3, 2), -10., 190.)
    # Seitenschiffe und Emporen: Mauern bis 20 m, Bleidächer steigen zum Kuppelwürfel; Tonnengiebel mit großen Fenstern
    XA, YA, ZA = 37.4, 38.6, 19.6
    k = B.kastenring(-XA, -YA, XA, YA)
    B.ring(k, -2., ZA, 'putz')
    B.dachkranz(k, ZA + .05, .5, .35, 'blei')
    Xi, Yi, Zi = X, 30., 25.2
    B.pult((XA + .3, -YA, ZA), (XA + .3, YA, ZA), (Xi, Yi, Zi), (Xi, -Yi, Zi))
    B.pult((-XA - .3, YA, ZA), (-XA - .3, -YA, ZA), (-Xi, -Yi, Zi), (-Xi, Yi, Zi))
    B.pult((XA, YA + .3, ZA), (-XA, YA + .3, ZA), (-Xi, Yi, Zi), (Xi, Yi, Zi))
    B.pult((-XA, -YA - .3, ZA), (XA, -YA - .3, ZA), (Xi, -Yi, Zi), (-Xi, -Yi, Zi))
    if st < 2:
        def tonne(a, b, u, r, z, tief, fen=3):
            """Giebel eines Tonnengewölbes über der Traufe mit Bogenfenstern"""
            P, n = B.lage(a, b), (8, 4)[st]
            g = [(u + r * math.cos(PI * i / n), z + r * math.sin(PI * i / n)) for i in range(n + 1)]
            B.q([P(x, y, .25) for x, y in g] + [P(u - r, z - 2., .25), P(u + r, z - 2., .25)], 'putz')
            g = [(u + r, z - 2.)] + g + [(u - r, z - 2.)]
            for p, q in zip(g, g[1:]):
                B.q([P(*p, .25), P(*q, .25), P(*q, -tief), P(*p, -tief)][::-1], 'blei')
            for i in range(fen):
                d = (i - (fen - 1) / 2) * r * .56
                B.fen(P, u + d, z - 1.5, r * .36, r * .42 + .9 - abs(d) * .3, v=.25, rahmen=.14)
        for a, b in ((k[1], k[2]), (k[3], k[0])):
            for u in (8.5, 38.6, 68.7):
                tonne(a, b, u, 4.6, 18.6, 12.)
            P = B.lage(a, b)
            for u in (3., 8.5, 14., 32.5, 38.6, 44.7, 63., 68.7, 74.4):
                B.fen(P, u, 9.6, 1.9, 2.6), B.fen(P, u, 2.6, 1.6, 2.2)
        for u in (8., 17., 26., 49., 58., 67.):                           # Ostseite neben der Apsis
            B.fen(B.lage(k[2], k[3]), u, 11., 1.8, 2.8), B.fen(B.lage(k[2], k[3]), u, 3.4, 1.6, 2.2)
    # Narthex und Exonarthex nach Westen, davor vier Strebebögen
    n1 = B.kastenring(-XA, -49.5, XA, -YA + .1)
    B.ring(n1, -2., 17.6, 'putz'), B.pult((-XA, -49.8, 17.6), (XA, -49.8, 17.6), (XA, -YA, 19.75), (-XA, -YA, 19.75))
    for s, (a, b) in ((1, ((XA, -49.5), (XA, -YA))), (-1, ((-XA, -YA), (-XA, -49.5)))):
        P, l = B.lage(a, b), YA * 0 + 10.9
        B.q([P(0, 17.5), P(l, 17.5), P(l if s > 0 else 0, 19.65)], 'putz')
        B.fen(P, 5.4, 9.5, 2., 2.8), B.fen(P, 5.4, 2.6, 1.8, 2.4)
    B.dachkranz(n1[:2], 17.6, .5, .35, 'blei', zu=False)
    P = B.lage(n1[0], n1[1])
    for i in range(9):
        B.fen(P, 5.4 + i * 8., 11.2, 2.5, 2.7)
    n2 = B.kastenring(-36., -57., 29.4, -49.4)
    B.ring(n2, -2., 8.4, 'putz'), B.pult((-36.2, -57.3, 8.4), (29.6, -57.3, 8.4), (29.6, -49.5, 10.4), (-36.2, -49.5, 10.4))
    B.dachkranz(n2[:2], 8.4, .4, .3, 'blei', zu=False)
    P = B.lage(n2[0], n2[1])
    for i, u in enumerate((3.4, 11.8, 18., 27.2, 31.2, 35.9, 40.6, 48.6, 55.)):
        if i == 4 or i == 1 or i == 6:
            B.fen(P, u, .2, 2.4, 3.6, mat='dunkel', rahmen=.35)
        else:
            B.fen(P, u, 2.4, 1.8, 2.8)
    for x0, x1 in ((-28.2, -25.8), (-13.5, -11.1), (-6.3, -3.8), (1., 3.5), (7.6, 10.9), (21.8, 24.6)):
        B.keil(x0, -61.4, x1, -49.4, -2., 6.6, 13.6, 's')
    # Strebemauern der Süd- und Nordseite, Anbauten
    for y0, y1, x, za, zb in ((-21.6, -11.3, 49.5, 9., 16.), (-6.2, 2.1, 48.3, 8., 16.5), (9.2, 19.2, 47.6, 6.5, 17.), (26.1, 38.4, 47.4, 7., 17.)):
        if st == 2:
            B.keil(XA - .2, y0, x, y1, -2., za - 3., zb - 3., 'e')
            continue
        B.keil(XA - .2, y0, x, y0 + 3.2, -2., za, zb, 'e'), B.keil(XA - .2, y1 - 3.2, x, y1, -2., za, zb, 'e')
        B.keil(XA - .2, y0 + 3.1, x - 2.5, y1 - 3.1, -2., 6., 7.6, 'e', mat='putz', deck='blei')
        if st < 2:
            B.fen(B.lage((x - 2.5, y0), (x - 2.5, y1)), (y1 - y0) / 2, 1.2, 1.9, 2.2)
    for y0, y1, x in ((-40.3, -33.4, -49.7), (-21.7, -6.8, -50.1), (-3.9, 10.6, -47.4), (10.6, 20.9, -55.)):
        if st == 2:
            B.keil(x, y0, -XA + .2, y1, -2., 5., 13., 'w')
            continue
        B.keil(x, y0, -XA + .2, y0 + 3.2, -2., 8., 16., 'w'), B.keil(x, y1 - 3.2, -XA + .2, y1, -2., 8., 16., 'w')
        B.keil(x + 2.5, y0 + 3.1, -XA + .2, y1 - 3.1, -2., 6., 7.6, 'w', mat='putz', deck='blei')
    for x0, y0, x1, y1, za, zb in ((-22., 38.4, -18.4, 51., 8., 16.), (-11., 38.4, -7.6, 51., 8., 16.), (8.4, 38.4, 12., 51.5, 8., 16.), (20., 38.4, 24., 51.5, 8., 16.)) if st < 2 else ():
        B.keil(x0, y0, x1, y1, -2., za, zb, 'n')
    # Baptisterium (Grab Mustafas I.) im Südwesten
    tuerbe(B, (54., -27.6), 7.6, 9.5, 14.8, 8, 1.3)
    # Minarette: zwei dicke von Sinan im Westen, das rote aus Ziegeln im Südosten, das schlanke im Nordosten
    for x, y in ((32.9, -53.3), (-39.4, -53.3)):
        B.minarett(x, y, 2.35, 14., 25.5, (48.,), 57.5, 69.5, 73.5, b=8.4, kanten=16)
    B.minarett(33., 43.4, 2.05, 17.5, 22.5, (48.,), 56.5, 69.5, 74., b=6.8, mat='ziegel', kanten=12)
    B.minarett(-39.5, 52.9, 1.75, 9., 17., (48.5,), 56.5, 69.5, 73.5, b=7., kanten=12)
    # Grabbauten der Sultane im Garten der Südseite, Bau des Schatzhauses und der Brunnen
    tuerbe(B, (77.6, 34.6), 9.4, 12.5, 21., 8, 1.3, (69., 21., 82., 26.))
    tuerbe(B, (73., 12.2), 8.6, 12., 20., 8, 1.3)
    tuerbe(B, (85.6, -4.6), 9.2, 12.5, 21., 6, 1.3)
    if st < 2:
        tuerbe(B, (77.5, -15.4), 4., 7., 10.6, 8, 1.)
    c = (-50.8, 30.4)
    B.dreh([(7.8, -2.), (7.8, 11.)], 'putz', c, (20, 12, 6)), B.kappe(c, 7.9, 11., 3.6, (20, 12, 6), (4, 3, 2))
    if st == 2:
        return
    c = (67.2, -61.8)
    p8 = kreis(4.6, 8, c, 22.5, 382.5)
    for a, b in zip(p8, p8[1:] + p8[:1]):
        B.arkade(a, b, 1, -1., 3.2, 5.4, .22, .4, 'stein')
    B.dreh([(7.9, 5.1), (4.4, 6.4), (4.2, 7.)], 'blei', c, 8, 22.5, 382.5), B.dreh([(4.6, 5.4), (7.9, 5.05)], 'stein', c, 8, 22.5, 382.5)
    B.kappe(c, 4.2, 7., 3., (16, 8, 6), (4, 2, 2)), B.alem(*c, 9.9, 1.8)


def hagia_sophia(lib, aus):
    lat, lon, nord = 41.008526, 28.980048, 123.
    M = Mal('hagia-sophia', lib, aus, name='Hagia Sophia', gross=4., atlas=(2048, 1024, 512))
    stoffe(M, .30, True)
    for st in (0, 1, 2):
        B = Ist(M, 'hagia%d' % st, st)
        hagia(B)
        stufe(M, st, B.N, (.10, .5, 1.6))
    w = weltpunkt(lat, lon, nord)
    haus = [(-57., -28.), (-55., -50.), (-44., -71.5), (30.5, -71.5), (55., -69.), (76., -70.), (76., -53.), (62., -40.), (99., -20.), (99., 6.), (93., 46.), (62., 46.), (39., 51.), (-14., 64.), (-44., 64.), (-60., 40.), (-60., 10.)]
    platz = [q for q in haus if q not in ((76., -70.), (76., -53.), (62., -40.), (99., -20.))]           # der Vorplatz bleibt frei von erzeugten Häusern: dort stehen in Wahrheit nur niedrige Mauern
    platz[5:5] = [(52., -88.), (80., -88.), (100., -62.), (105., -20.)]
    M.fertig(lat, lon, nord, wikidata='Q12506', name_lokal='Ayasofya', sicht=9000, hoehe=HOEHE['hagia'], front=303., grund=[w(*p) for p in platz], eben=dict(ring=[w(*p) for p in haus], hoehe=HOEHE['hagia'], rand=2., saum=22.))


# ---------- Osmanische Vierkuppelmoscheen ----------
def moschee(B, D):
    """Sultan-Ahmed-Moschee und Neue Moschee: Hauptkuppel, vier Halbkuppeln mit Exedren, vier Eckkuppeln, Stütztürme, abgetreppte Schildbögen. D: Maße in Metern"""
    st, N = B.st, B.N
    r, z1, z2, z3 = D['kuppel']                                         # Halbmesser, Unterkante und Oberkante Fensterkranz, Scheitel
    bx, y0, y1, zw = D['haus']                                           # halbe Breite, Ende zum Hof, Ende zur Qibla, Traufe
    s_, rh, zh0, zh1, zh2 = D['halb']                                    # Abstand der Halbkuppel, Halbmesser, Fensterkranz unten, oben, Scheitel
    t, rt, zt = D['turm']                                                # Lage, Halbmesser, Höhe der Stütztürme
    ec, re, ze1, ze2 = D['eck']                                          # Lage, Halbmesser, Traufe und Scheitel der Eckkuppeln
    nf = D['fenster']
    B.dreh([(r + .5, zh1), (r + .5, z1)], 'kalk', n=(28, 14, 8))
    B.trommel((0., 0.), r + .35, z1, z2, nf, 1.15, 1.7, z1 + .9, streben=.75, sims=.4)
    B.kappe((0., 0.), r + .15, z2 + .1, z3 - z2 - .1, (nf * 2 if nf < 24 else 40, 20, 10), (9, 5, 3), rippen=40)
    B.alem(0., 0., z3 - .1, D['alem'])
    # vier Seiten: Schildbogen mit Treppen, Halbkuppel, Unterbau mit Fenstern
    for i in range(4):
        ab = N.marke()
        a, b = (-t, -s_), (t, -s_)                                       # Seite nach -y, danach gedreht
        k = 6 if st == 0 else 3
        x0, zf = t, zh1 + .4
        prof = []
        for j in range(k):
            u0, u1 = t * (1 - j / k * .72), t * (1 - (j + 1) / k * .72)
            z = zf + (z1 + .3 - zf) * (j + 1) / k
            prof += [(u0, z), (u1, z)]
        vorn = [(-t, zh0 - 2.), (t, zh0 - 2.)] + prof + [(-u, z) for u, z in prof[::-1]]
        if st < 2:
            for y, d in ((-s_ - .9, 1), (-s_ + 1.2, -1)):
                B.q([(u, y, z) for u, z in vorn][::d], 'kalk')
            for (u0, za), (u1, zb) in zip(vorn[1:], vorn[2:]):
                B.q([(u0, -s_ - .9, za), (u0, -s_ + 1.2, za), (u1, -s_ + 1.2, zb), (u1, -s_ - .9, zb)], 'blei' if abs(za - zb) < .01 else 'kalk')
        else:
            B.q([(-t, -s_, zh0), (t, -s_, zh0), (t * .3, -s_, z1), (-t * .3, -s_, z1)], 'kalk')
        c = (0., -s_ - .4)
        B.trommel(c, rh, zh0, zh1, 14, 1.05, 1.35, zh0 + .7, w0=180., w1=360., sims=.3)
        B.kappe(c, rh + .05, zh1 + .1, zh2 - zh1 - .1, (32, 16, 8), (6, 4, 2), 180., 360., rippen=16)
        # Unterbau der Exedren: halbes Vieleck, darauf Bleidach und zwei kleine Halbkuppeln
        R1 = rh + 3.
        zu = zh0 - 3.
        B.trommel(c, R1, zw - .4, zu, 14, 1.05, 1.3, zu - 2.6, w0=180., w1=360., sims=.3)
        B.dreh([(R1 + .2, zu), (rh - .1, zh0 + .1)], 'blei', c, (28, 14, 6), 180., 360.)
        for w in (-1, 0, 1) if st < 2 else ():
            g = math.radians(270 + w * 52)
            B.kappe((c[0] + (R1 - 4.6) * math.cos(g), c[1] + (R1 - 4.6) * math.sin(g)), 4.7, zu - .1, 3.1, (14, 8, 6), (4, 3, 2))
        N.drehe(90. * i, ab=ab)
    yc = (y0 + y1) / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            m = (sx * t, sy * t)                                          # Stütztürme mit Kappe
            B.dreh([(rt, zw - .5), (rt, zt)], 'kalk', m, (8, 8, 6), 22.5, 382.5)
            if st < 2:
                B.dreh([(rt, zt - .35), (rt + .3, zt), (rt - .1, zt + .1)], 'stein', m, 8, 22.5, 382.5)
            B.kappe(m, rt - .1, zt + .05, rt * .86, (16, 8, 6), (4, 2, 2))
            B.alem(*m, zt + rt * .84, 1.7)
            m2 = (sx * (t + rt * .5), sy * (s_ + rh * .74))                # niedrige Strebetürmchen
            for p, z in ((m2, zh0 + 1.5), ((m2[1] * sx * sy, m2[0] * sx * sy), zh0 + 1.5)) if st < 1 else ():
                B.dreh([(1.35, zw - .5), (1.35, z)], 'kalk', p, (8, 6, 4)), B.kappe(p, 1.4, z, 1.1, (10, 6, 4), (3, 2, 1))
            m = (sx * ec, sy * ec + (yc if sy else 0))                      # Eckkuppeln
            B.trommel(m, re, zw - .3, ze1, 12, .95, 1.2, ze1 - 2.1, sims=.25)
            B.kappe(m, re + .05, ze1 + .05, ze2 - ze1, (20, 12, 5), (5, 3, 1), rippen=12)
            B.alem(*m, ze2, 1.9)
    # Außenmauern des Betsaals: große Bögen mit drei Fenstern, Traufe, Strebepfeiler
    ring = B.kastenring(-bx, y0, bx, y1)
    B.ring(ring, -2., zw, 'kalk')
    B.platte(ring, zw, 'blei')
    B.dachkranz(ring, zw + .1, .6, .4)
    zg = D['galerie']
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        P, L = B.lage(a, b), math.dist(a, b)
        f = L / 5
        breit = (0., f * 1.02, f * 1.96, f * 3.04, f * 3.98, L)
        for j in range(5):
            u0, u1 = breit[j], breit[j + 1]
            c, w = (u0 + u1) / 2, (u1 - u0) / 2 - .9
            if st == 0:
                B.bogenring(P, c, zg + 2.2, w - .1, w + .35, 0., .16, 'stein', n=10, sz=min(1., (zw - zg - 3.2) / w))
            hh = min(zw - zg - 4.4, 3.4)
            for d in (-1, 0, 1):
                B.fen(P, c + d * w * .56, zg + .9, w * .30, hh - 1.6 * abs(d), rahmen=.16)
        if i in (1, 3):                                                  # Langseiten: zweistöckige Arkaden zwischen den Strebepfeilern
            for u in (f * 1.02, f * 3.98):
                B.kasten(a, b, u - 1.3, u + 1.3, -2., zw + 1.6, 0., 3.6, 'kalk')
                if st < 2:
                    B.q([P(u + 1.3, zw - .2), P(u - 1.3, zw - .2), P(u - 1.3, zw + 1.6), P(u + 1.3, zw + 1.6)], 'kalk')
                    m = P(u, 0, 1.8)[:2]
                    B.kappe(m, 1.35, zw + 1.6, 1.2, (10, 6, 4), (3, 2, 1))
            g0, g1 = P(f * 1.02 + 1.3, 0, 3.4)[:2], P(f * 3.98 - 1.3, 0, 3.4)[:2]
            zm = zg * .52
            if st < 2:
                B.arkade(g0, g1, (10, 6)[st], .6, zm - 1.7, zm, .2, .5), B.arkade(g0, g1, (10, 6)[st], zm + .1, zg - 2., zg - .3, .17, .5)
                Q, l = B.lage(g0, g1), math.dist(g0, g1)
                B.q([Q(0, zm, 0), Q(l, zm, 0), Q(l, zm, -3.4), Q(0, zm, -3.4)], 'stein'), B.q([Q(0, zm - .05, -3.4), Q(l, zm - .05, -3.4), Q(l, zm - .05, 0), Q(0, zm - .05, 0)], 'stein')
                B.q([Q(0, -2., 0), Q(l, -2., 0), Q(l, .6, 0), Q(0, .6, 0)], 'kalk'), B.q([Q(0, .6, 0), Q(l, .6, 0), Q(l, .6, -3.4), Q(0, .6, -3.4)], 'stein')
                for e in range(5):
                    B.fen(Q, l * (e + .5) / 5, 1.6, 1.3, 1.9, v=-3.38, mat='dunkel', bogen=False), B.fen(Q, l * (e + .5) / 5, zm + 1., 1.2, 1.5, v=-3.38, mat='dunkel')
            else:
                Q, l = B.lage(g0, g1), math.dist(g0, g1)
                B.q([Q(0, -1., 0), Q(l, -1., 0), Q(l, zg - .3, 0), Q(0, zg - .3, 0)], 'kalk')
            Q, l = B.lage(g0, g1), math.dist(g0, g1)
            B.pult(Q(0, zg - .3, .6), Q(l, zg - .3, .6), Q(l, zg + .8, -3.4), Q(0, zg + .8, -3.4))
            if st < 2:
                B.q([Q(l, zg - .45, .6), Q(0, zg - .45, .6), Q(0, zg - .45, -3.4), Q(l, zg - .45, -3.4)], 'stein'), B.q([Q(0, zg - .45, .6), Q(l, zg - .45, .6), Q(l, zg - .3, .6), Q(0, zg - .3, .6)], 'blei')
        elif i == 2 and st < 2:
            for u in (f * 1.02, f * 3.98):
                B.kasten(a, b, u - 1.2, u + 1.2, -2., zw + 1., 0., 1.8, 'kalk'), B.q([P(u + 1.2, zw - .2), P(u - 1.2, zw - .2), P(u - 1.2, zw + 1.), P(u + 1.2, zw + 1.)], 'kalk')
        if st < 2 and i != 0:                                             # unterste Fensterreihe mit Rechteckfenstern
            for u in (3.2, 7.4, L - 7.4, L - 3.2) if i in (1, 3) else [L * (e + .5) / 9 for e in range(9)]:
                B.fen(P, u, 1.8, 1.5, 2.4, mat='dunkel', bogen=False, rahmen=.3)


def prachttor(B, P, u, w, h, H, v, tief):
    """Hoftor der Sultan-Ahmed-Moschee, durch das der Läufer startet: Marmordurchgang mit Tonne, innen und außen Bogen aus hellen und roten Steinen, Ecksäulchen, grün-goldene Tafel, offene Torflügel, außen Nische mit Stalaktiten. P: Lage der Außenwand, tief: Dicke bis zur Innenwand"""
    st = B.st
    r, zk = w / 2, h - w / 2                                             # Halbmesser und Kämpfer
    def z(pts, blick, mat):                                               # Fläche, die zum Punkt blick (u, z, v) schaut
        q = [P(*p) for p in pts]
        n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[-1], q[0]))
        B.q(q if np.dot(n, np.subtract(P(*blick), q[0])) > 0 else q[::-1], mat)
    n = (11, 9)[st]
    bo = [(u + r * math.cos(PI * i / n), zk + r * math.sin(PI * i / n)) for i in range(n + 1)]
    mitte = (u, zk - .5, -tief / 2)
    for s in (-1, 1):                                                     # Wangen und Tonne des Durchgangs
        z([(u + s * r, -.5, -tief), (u + s * r, -.5, v), (u + s * r, zk, v), (u + s * r, zk, -tief)], mitte, 'marmor')
    for (ua, za), (ub, zb) in zip(bo, bo[1:]):
        z([(ua, za, -tief), (ua, za, v), (ub, zb, v), (ub, zb, -tief)], mitte, 'marmor')
    for vf, f in ((-tief - .05, -1), (v - .55, 1)):                       # Bogensteine abwechselnd hell und rot, innen und in der Nische außen
        for i in range(n):
            a0, a1 = PI * i / n, PI * (i + 1) / n
            k = lambda t, q: (u + q * math.cos(t), zk + q * math.sin(t), vf + f * .05)
            z([k(a0, r), k(a1, r), k(a1, r + .52), k(a0, r + .52)], (u, zk, vf + f * 9), 'rotstein' if i % 2 else 'marmor')
            if f < 0:
                z([k(a0, r + .52), k(a1, r + .52), tuple(np.subtract(k(a1, r + .52), (0, 0, f * .09))), tuple(np.subtract(k(a0, r + .52), (0, 0, f * .09)))], (u + 9 * math.cos(a0), zk + 9 * math.sin(a0) + 1, vf), 'marmor')
    # Innenseite: Marmorrahmen, Tafel, Säulchen
    vi, zo = -tief - .02, h + 1.75
    A, C = P(0, 0, vi)[:2], P(1, 0, vi)[:2]
    def leiste(u0, u1, z0, z1, d, mat):                                   # Quader auf der Innenwand, d nach innen
        z([(u0, z0, vi - d), (u1, z0, vi - d), (u1, z1, vi - d), (u0, z1, vi - d)], (u0, z0, vi - 9), mat)
        for q, x in ((u0, -9), (u1, 9)):
            z([(q, z0, vi), (q, z1, vi), (q, z1, vi - d), (q, z0, vi - d)], (q + x, z0, vi), mat)
        for q, x in ((z0, -9), (z1, 9)):
            z([(u0, q, vi), (u1, q, vi), (u1, q, vi - d), (u0, q, vi - d)], (u0, q + x, vi), mat)
    rb = r + .62
    for s in (-1, 1):
        leiste(*sorted((u + s * rb, u + s * (rb + .42))), -.5, zo, .16, 'marmor')
        leiste(*sorted((u + s * (rb + .12), u + s * (rb + .30))), .5, zo - .2, .20, 'stein')
        leiste(*sorted((u + s * r, u + s * rb)), -.5, .34, .10, 'marmor')
        if st == 0:                                                       # Ecksäulchen mit Sanduhrkapitell
            B.dreh([(.15, -.2), (.15, .18), (.10, .26), (.085, .34), (.085, zk - .55), (.11, zk - .48), (.15, zk - .30), (.09, zk - .20), (.15, zk - .04), (.15, zk)], 'marmor', P(u + s * (r + .13), 0, vi - .12)[:2], 6)
    leiste(u - rb - .42, u + rb + .42, zo, zo + .34, .24, 'marmor')
    leiste(u - r - .1, u + r + .1, h + .72, h + 1.52, .05, 'gold')
    leiste(u - r - .04, u + r + .04, h + .78, h + 1.46, .06, 'gruen')
    for i in range(5 if st == 0 else 0):                                  # Sterne aus zwei Quadraten, keine erfundene Schrift
        c = u + (i - 2) * r * .42
        for w0 in (0, 45):
            q = [(c + .21 * math.cos(R_(w0 + 90 * k)), h + 1.12 + .21 * math.sin(R_(w0 + 90 * k)), vi - .066 - w0 * .0002) for k in range(4)]
            z(q, (c, h, vi - 9), 'gold')
        z([(c + .10 * math.cos(R_(90 * k)), h + 1.12 + .10 * math.sin(R_(90 * k)), vi - .085) for k in range(4)], (c, h, vi - 9), 'gruen')
    # Torflügel, nach außen aufgeschlagen und an die Wangen gelegt: Kassetten mit Messingnägeln
    b, t0 = r - .06, -tief + .22
    for s in (-1, 1):
        x = u + s * (r - .10)
        z([(x, .03, t0), (x, .03, t0 + b), (x, zk + .35, t0 + b), (x, zk + .35, t0)], mitte, 'holztor')
        for q in (t0, t0 + b):
            z([(x, .03, q), (u + s * r, .03, q), (u + s * r, zk + .35, q), (x, zk + .35, q)], (x, 1., q + (-9 if q == t0 else 9)), 'holztor')
        x -= s * .035
        for j in range(4 if st == 0 else 0):
            z0, z1 = .16 + j * (zk + .1) / 4, .06 + (j + 1) * (zk + .1) / 4
            m0, m1 = t0 + .12, t0 + b - .12
            z([(x, z0, m0), (x, z0, m1), (x, z1, m1), (x, z1, m0)], mitte, 'marmorholz')
            z([(x - s * .01, (z0 + z1) / 2, m0 + .1), (x - s * .01, z0 + .08, (m0 + m1) / 2), (x - s * .01, (z0 + z1) / 2, m1 - .1), (x - s * .01, z1 - .08, (m0 + m1) / 2)], mitte, 'holztor')
            z([(x - s * .02, (z0 + z1) / 2 + .07 * math.sin(R_(90 * k)), (m0 + m1) / 2 + .07 * math.cos(R_(90 * k))) for k in range(4)], mitte, 'gold')
    # Außenseite: hoher Rahmen, darin die Nische mit Stalaktiten
    rn, zn = r + .55, h + 1.7
    for s in (-1, 1):
        x0, x1 = sorted((u + s * rn, u + s * (rn + 1.15)))
        z([(x0, -2., v), (x1, -2., v), (x1, H, v), (x0, H, v)], (u, 0, 99), 'marmor')
        z([(u + s * rn, -2., v - .6), (u + s * rn, -2., v), (u + s * rn, zn, v), (u + s * rn, zn, v - .6)], (u, 1, v), 'marmor')
        q = u + s * (rn + 1.15)
        z([(q, -2., -.1), (q, -2., v), (q, H, v), (q, H, -.1)], (q + s * 9, 1, v), 'marmor')
        a_, c_ = (u + s * r, u + s * rn)
        z([(a_, -2., v - .6), (c_, -2., v - .6), (c_, zk, v - .6), (a_, zk, v - .6)], (u, 1, 99), 'marmor')
        B.kasten(P(0, 0)[:2], P(1, 0)[:2], *sorted((u + s * (rn + .35), u + s * (rn + .80))), .6, H - .9, v, v + .08, 'stein')
    for (ua, za), (ub, zb) in zip(bo, bo[1:]):                            # Rückwand der Nische über dem Bogen
        z([(ua, za, v - .6), (ub, zb, v - .6), (ub, zn, v - .6), (ua, zn, v - .6)], (u, 1, 99), 'marmor')
    m0 = (u, zn - 1., v + 3.)
    k, hoch = (5, 4)[st], H - 1.1 - zn
    def kranz(j):                                                         # Zickzackrand der Stufe j auf einem Halbkreis, der nach oben enger wird
        q, m = rn * (1 - j / k) ** .8, max(4, 2 * (k - j))
        return [(u + (q - (.10 * (i % 2) if q > .3 else 0)) * math.cos(PI * i / m), zn + hoch * j / k, v - .6 * min(1., q / rn * 1.1) * math.sin(PI * i / m) * (.86 if i % 2 else 1.)) for i in range(m + 1)]
    for j in range(k):
        a_, c_ = kranz(j), kranz(j + 1) if j + 1 < k else None
        o = [(x, zn + hoch * (j + .72) / k, y) for x, _, y in a_]
        for i in range(len(a_) - 1):
            z([a_[i], a_[i + 1], o[i + 1], o[i]], m0, 'marmor')
            if c_:
                i0, i1 = round(i * (len(c_) - 1) / (len(a_) - 1)), round((i + 1) * (len(c_) - 1) / (len(a_) - 1))
                z([o[i], o[i + 1], c_[i1]] + ([c_[i0]] if i0 != i1 else []), m0, 'stein')
            else:
                z([o[i], o[i + 1], (u, H - 1.1, v)], m0, 'stein')
        for s in (0, -1):                                                 # Stirn neben der Nische bis zum Rahmen
            e = a_[s]
            f = c_[s] if c_ else (u, H - 1.1, v)
            z([(e[0], e[1], v), (f[0], f[1], v), (u + (rn if s == 0 else -rn), f[1], v), (u + (rn if s == 0 else -rn), e[1], v)], (u, 1, 99), 'marmor')
    z([(u - rn, H - 1.1, v), (u + rn, H - 1.1, v), (u + rn, H, v), (u - rn, H, v)], (u, 1, 99), 'marmor')
    B.kasten(P(0, 0)[:2], P(1, 0)[:2], u - r, u + r, H - .95, H - .25, v, v + .05, 'gold'), B.kasten(P(0, 0)[:2], P(1, 0)[:2], u - r + .06, u + r - .06, H - .89, H - .31, v + .04, v + .07, 'gruen')
    z([(u - rn - 1.15, H, v), (u + rn + 1.15, H, v), (u + rn + 1.15, H, -.3), (u - rn - 1.15, H, -.3)], (u, 99, 0), 'blei')


def hof(B, x1, y0, y1, zh, nx, ny, rd, kern, tore, zt, brust=True, pracht=False):
    """Vorhof: Außenmauer mit zwei Fensterreihen, innen Säulengang mit Kuppeln. kern: Tiefe des Gangs; tore: [(Seite, u, breit, hoch, offen)]"""
    st = B.st
    ring = B.kastenring(-x1, y0, x1, y1)
    innen = B.kastenring(-x1 + kern, y0 + kern, x1 - kern, y1 - kern)
    d = .9
    for i in (0, 1, 3):
        a, b = ring[i], ring[(i + 1) % 4]
        P, L = B.lage(a, b), math.dist(a, b)
        t = [q for q in tore if q[0] == i]
        ls = [{'u': u, 'z': -.02, 'b': w + .12 * pracht, 'h': h - w / 2, 'bogen': 'rund', 'fuell': None, 'tief': d} for _, u, w, h, offen in t if offen]
        B.w(a, b, -2., zh, 'kalk', ls)
        n = nx if i == 0 else ny
        for j in range(n):
            u = L * (j + .5) / n
            if any(abs(u - q[1]) < q[2] / 2 + 2.2 for q in t):
                continue
            B.fen(P, u, zh * .56, 1.35, 1.8, rahmen=.2), B.fen(P, u, 1.5, 1.6, 2.3, mat='dunkel', bogen=False, rahmen=.3)
        for _, u, w, h, offen in t:                                         # Portal: vorspringender Rahmen mit tiefer Nische
            H = zt if i == 0 else zh + 1.3
            v = 1.3
            if offen and pracht and st < 2:
                prachttor(B, P, u, w, h, H, v, 1.1)
                continue
            if offen:
                for s in (-1, 1):
                    B.kasten(a, b, *sorted((u + s * w / 2, u + s * (w / 2 + 1.7))), -2., H, 0., v, 'stein')
                B.kasten(a, b, u - w / 2, u + w / 2, h + .5, H, 0., v, 'stein')
            else:
                B.kasten(a, b, u - w / 2 - 1.9, u + w / 2 + 1.9, -2., H, 0., v, 'stein')
                B.fen(P, u, .1, w, h - w / 2, v=v, mat='dunkel', rahmen=.45, tief=True)
                if st == 0:
                    B.fen(P, u, h + .9, w * .9, .9, v=v, mat='gold', bogen=False, rahmen=.15)
            if st < 2:
                B.q([P(u + w / 2 + 1.9, zh - .2), P(u - w / 2 - 1.9, zh - .2), P(u - w / 2 - 1.9, H), P(u + w / 2 + 1.9, H)], 'stein')
            if st == 0:
                q = [P(x, 0, y)[:2] for x, y in ((u - w / 2 - 1.95, 0), (u - w / 2 - 1.95, v), (u + w / 2 + 1.95, v), (u + w / 2 + 1.95, 0))]
                B.dachkranz(q, H + .12, .6, .35, zu=False)
            if i == 0:
                m = P(u, 0, -1.4)[:2]
                B.dreh([(2.6, zh), (2.6, H + .8)], 'kalk', m, (12, 8, 6)), B.kappe(m, 2.7, H + .8, 1.7, (16, 10, 6), (4, 3, 2)), B.alem(*m, H + 2.4, 1.8)
    # Dach des Gangs, Kuppeln, Säulen
    for i in range(4):
        a, b, c, e = ring[i], ring[(i + 1) % 4], innen[(i + 1) % 4], innen[i]
        B.q([(*a, zh), (*b, zh), (*c, zh), (*e, zh)], 'blei')
        if st < 2:                                                         # Hofseite: Arkaden, Rückwand, Decke
            n = nx - 2 if i in (0, 2) else ny - 2
            B.arkade(c, e, n, .2, zh * .46, zh, .30, .7, enden=False)
            q = 1.1 if i != 2 else .2
            A, C = [(p[0] + (q if p[0] < 0 else -q), p[1] + (q if p[1] < (y0 + y1) / 2 else -q)) for p in (a, b)]
            P, L = B.lage(C, A), math.dist(A, C)
            ls = [{'u': L - (u - q), 'z': -.02, 'b': w + .12 * pracht, 'h': h - w / 2, 'bogen': 'rund', 'fuell': None, 'tief': .24} for s, u, w, h, offen in tore if s == i and offen]
            if i != 2:
                B.w(C, A, -.5, zh - .3, 'kalk', ls)
                for j in range(n):
                    u = L * (j + .5) / n
                    if all(abs(u - l['u']) > l['b'] / 2 + 1.2 for l in ls):
                        B.fen(P, u, 1.5, 1.4, 2.1, mat='dunkel', bogen=False, rahmen=.25)
            B.q([(*c, zh - .3), (*b, zh - .3), (*a, zh - .3), (*e, zh - .3)], 'kalk')
    B.dachkranz(ring[3:] + ring[:3], zh + .1, .6, .35, zu=False)
    for j in range(nx if st < 2 else 0):
        for y in (y0 + kern / 2, y1 - kern / 2):
            m = (-x1 + kern / 2 + (2 * x1 - kern) * j / (nx - 1), y)
            B.kappe(m, rd, zh + .1, rd * .72, (12, 5, 4), (4, 2, 1))
            if st == 0:
                B.alem(*m, zh + rd * .72, 1.)
    for j in range(1, ny - 1 if st < 2 else 0):
        for x in (-x1 + kern / 2, x1 - kern / 2):
            m = (x, y0 + kern / 2 + (y1 - y0 - kern) * j / (ny - 1))
            B.kappe(m, rd, zh + .1, rd * .72, (12, 5, 4), (4, 2, 1))
            if st == 0:
                B.alem(*m, zh + rd * .72, 1.)
    if st < 2:
        g = B.kastenring(-x1 + 1., y0 + 1., x1 - 1., y1)
        B.platte(g, .10, 'platten')
        B.dreh([(2.4, 0.), (2.4, 2.6), (2.7, 2.8), (2.7, 3.)], 'stein', (0., (y0 + y1) / 2), 6), B.kappe((0., (y0 + y1) / 2), 2.7, 3., 1.5, (12, 6, 6), (3, 2, 1))


def blaue_moschee(lib, aus):
    lat, lon, nord = 41.005252, 28.976879, 133.
    M = Mal('sultan-ahmed-mosque', lib, aus, name='Sultan-Ahmed-Moschee', gross=3.6, atlas=(2048, 1024, 512))
    stoffe(M, .185, kalk=dict(hell=.41, farbe=(1.04, 1., .91)))
    M.foto('marmor', 'eu_glatt', 2.6, einfarbig=True, hell=.56, farbe=(1.03, 1., .93), schmutz=.4, var=.10, streifen=.3, patina=.05, kante=0, dreck=(.14, .125, .10))
    M.farbton('rotstein', (.36, .13, .085), rau=.6, schmutz=.35, var=.16, streifen=.1, kante=0)
    M.farbton('gruen', (.018, .085, .055), rau=.5, schmutz=.15, var=.1, streifen=0, kante=0)
    M.farbton('holztor', (.085, .045, .024), rau=.55, schmutz=.3, var=.2, streifen=.1, kante=0)
    M.farbton('marmorholz', (.15, .080, .040), rau=.5, schmutz=.3, var=.2, streifen=.1, kante=0)
    M.foto('platten', 'eu_quader', 5., einfarbig=True, hell=.42, farbe=(1.03, 1., .93), schmutz=.35, var=.1, streifen=0, kante=0)
    for st in (0, 1, 2):
        B = Ist(M, 'blau%d' % st, st)
        moschee(B, dict(kuppel=(12.4, 33.6, 38.2, 45.8), haus=(27.9, -26.2, 27.6, 18.), halb=(13.8, 10.3, 23.8, 26.8, 31.8), turm=(15.2, 3., 35.6), eck=(21.6, 4.6, 21.6, 25.), fenster=28, galerie=10.6, alem=6.6))
        hof(B, 32.4, -82.6, -26.4, 10.4, 9, 9, 2.85, 6.6, [(0, 32.4, 3.4, 7.2, False), (3, 8.5, 3.6, 5.3, True), (1, 48.3, 3.6, 6.6, False)], 14.2, pracht=True)
        for x, y in ((-30.6, -24.4), (30.9, -25.5), (-30.9, 29.), (31.8, 29.1)):
            B.minarett(x, y, 1.62, 10.5, 15.5, (27.5, 36.7, 46.), 54., 64.5, 69., b=4.6)
        for x, y in ((30.8, -82.2), (-32.2, -81.2)):
            B.minarett(x, y, 1.62, 8.5, 13.5, (30.5, 40.), 47.5, 56.5, 60.5, b=4.6)
        # Sultanspavillon an der Ostecke
        g = [(-40.2, 20.5), (-31., 20.5), (-31., 30.), (-59.8, 42.8), (-59.8, 33.)]
        if st < 2:
            x0, y0, x1, y1 = -59.6, 31., -31.5, 42.6
            B.ring(B.kastenring(x0, y0, x1, y1), -2., 8.4, 'kalk')
            o = [(x0 - 1.2, y0 - 1.2, 8.3), (x1, y0 - 1.2, 8.3), (x1, y1 + 1.2, 8.3), (x0 - 1.2, y1 + 1.2, 8.3)]
            f0, f1 = (x0 + 5., (y0 + y1) / 2, 11.4), (x1, (y0 + y1) / 2, 11.4)
            B.N.schraeg([o[0], o[1], f1, f0], 'blei'), B.N.schraeg([o[2], o[3], f0, f1], 'blei'), B.N.schraeg([o[3], o[0], f0], 'blei')
            B.q(o[::-1], 'stein')
            P = B.lage((x0, y0), (x1, y0))
            for i in range(7):
                B.fen(P, 2.6 + i * 3.6, 4.4, 1.4, 1.9), B.fen(P, 2.6 + i * 3.6, 1., 1.4, 1.8, mat='dunkel', bogen=False)
        stufe(M, st, B.N, (.10, .5, 1.6))
    w = weltpunkt(lat, lon, nord)
    haus = [w(*p) for p in ((-34.4, -84.5), (34.4, -84.5), (34.4, 32.), (-31., 32.), (-31., 44.), (-61., 44.), (-61., 30.), (-34.4, 30.))]
    h = HOEHE['blau']
    M.fertig(lat, lon, nord, wikidata='Q80541', name_lokal='Sultan Ahmet Camii', sicht=8000, hoehe=h, front=313., grund=haus, eben=dict(ring=haus, hoehe=h, rand=2., saum=16.),
             eigen=[[w(*p) for p in ((-31.4, -81.6), (31.4, -81.6), (31.4, -26.6), (-31.4, -26.6))]], enge=[{'a': [-22., -34.4], 'b': [-37., -34.9], 'frei': 2., 'hoch': 6.}])


def neue_moschee(lib, aus):
    lat, lon, nord = 41.016953, 28.972069, 139.
    M = Mal('new-mosque', lib, aus, name='Neue Moschee', gross=3., atlas=(2048, 1024, 512))
    stoffe(M, .24, kalk=dict(hell=.35, farbe=(1.08, 1., .87)))
    M.foto('platten', 'eu_quader', 5., einfarbig=True, hell=.42, farbe=(1.03, 1., .93), schmutz=.35, var=.1, streifen=0, kante=0)
    k = 15.8                                                             # Kuppelmitte vor dem Nullpunkt der Karte
    for st in (0, 1, 2):
        B = Ist(M, 'neu%d' % st, st)
        moschee(B, dict(kuppel=(8.6, 32.6, 36.9, 43.6), haus=(20.6, -19.6, 20.4, 18.8), halb=(10., 7.6, 23.7, 27., 32.6), turm=(10.9, 2.1, 35.2), eck=(15.6, 3.9, 22.2, 26.4), fenster=20, galerie=12.2, alem=5.4))
        hof(B, 20.2, -57., -19.8, 14., 7, 7, 2.5, 5.6, [(0, 20.2, 2.8, 7.6, False), (3, 6., 2.8, 7.4, False), (1, 31.2, 2.8, 7.4, False)], 17.)
        for x in (-20.4, 20.4):
            B.minarett(x, -18.2, 1.5, 11., 18., (33.6, 39.9, 46.), 53.6, 64., 67.5, b=4.6)
        stufe(M, st, B.N, (.10, .5, 1.5))
    w = weltpunkt(lat, lon, nord)
    la, lo = w(0., k)[::-1]
    w = weltpunkt(la, lo, nord)
    haus = [w(*p) for p in ((-22., -58.8), (22., -58.8), (22., -22.), (25.5, -22.), (25.5, 22.), (-25.5, 22.), (-25.5, -22.), (-22., -22.))]
    h = HOEHE['neu']
    M.fertig(la, lo, nord, wikidata='Q571411', name_lokal='Yeni Cami', sicht=6000, hoehe=h, front=319., grund=haus, eben=dict(ring=haus, hoehe=h, rand=2., saum=14.))


# ---------- Galataturm ----------
def galata(B):
    st, N = B.st, B.N
    n = (48, 24, 12)
    def rand(p, mat):
        B.dreh(p, mat, (0., 0.), n)
    # Schaft aus Bruchstein, leicht verjüngt, mit Ziegelbändern
    prof = [(8.75, -9.), (8.6, 0.), (8.3, 18.), (8.1, 34.2)]
    baender = (6.4, 11.8, 17.2, 22.6, 28.) if st < 2 else ()
    r = lambda z: 8.6 - (z / 34.2) * .5 if z > 0 else 8.6 - z * .017
    z = -9.
    for b in baender:
        rand([(r(z), z), (r(b), b)], 'bruch'), rand([(r(b), b), (r(b + .45), b + .45)], 'band')
        z = b + .45
    rand([(r(z), z), (r(34.2), 34.2)], 'bruch')
    p24 = kreis(8.36, 24, (0., 0.), 7.5, 367.5)
    F = lambda z: kreis(r(z) + .05, 24, (0., 0.), 7.5, 367.5)
    if st < 2:
        for z, jede, b, h, ab in ((30.8, 2, .8, .9, 0), (26.4, 2, 1.1, 1.5, 1), (20.6, 6, .9, 1.2, 2), (15., 6, .8, 1.1, 5), (9.2, 8, .8, 1.1, 1)):
            q = F(z + 1)
            for i in range(ab, 24, jede):
                a, c = q[i], q[(i + 1) % 24]
                B.fen(B.lage(a, c), math.dist(a, c) / 2, z, b, h, rahmen=.28, mat='dunkel', rmat='band')
        # Tür mit Treppe nach Süden
        q = kreis(8.62, 24, (0., 0.), 262.5, 622.5)
        P = B.lage(q[0], q[1])
        B.fen(P, 1.12, .4, 1.6, 2.2, v=.05, mat='dunkel', rahmen=.4, rmat='stein', tief=True)
    # erstes Kranzgesims
    if st == 0:
        rand([(8.1, 34.1), (8.5, 34.4), (8.5, 34.8), (9.2, 35.5), (9.35, 35.6), (9.35, 36.), (8.7, 36.2)], 'stein')
        for i in range(56):                                               # kleine Kragsteine
            w = TAU * i / 56
            N.quader(8.2, -.16, 34.5, 9.15, .16, 35.35, 'stein', ohne='wo', dreh=math.degrees(w), um=(0., 0.))
    else:
        rand([(8.1, 34.1), (9.35, 35.6), (9.35, 36.), (8.7, 36.2)], 'stein')
    # Bogengeschoss: 14 tiefe Rundbogennischen auf Pfeilern
    k = 14
    ra, ri, z0, zk, zo = 8.75, 7.2, 36.1, 39.3, 42.4
    e = kreis(ra, k, (0., 0.), 0., 360.)
    if st < 2:
        for a, c in zip(e, e[1:] + e[:1]):
            P, L = B.lage(a, c), math.dist(a, c)
            B.w(a, c, z0, zo, 'bruch', [{'u': L / 2, 'z': z0 + .5, 'b': 2.75, 'h': 2.6, 'bogen': 'rund', 'fuell': 'bruch', 'tief': 1.3}], lai='band')
            B.fen(P, L / 2, z0 + .9, 1.15, 1.7, v=-1.28, rahmen=.18, mat='glas')
            if st == 0:
                B.bogenring(P, L / 2, z0 + 3.1, 1.4, 1.85, 0., .12, 'band', n=8)
    else:
        rand([(ra, z0), (ra, zo)], 'bruch')
    # Umgang mit Eisengeländer, zurückgesetztes Aussichtsgeschoss, Kegeldach
    rand([(8.6, zo - .5), (9.1, zo - .1), (9.5, zo + .25), (9.5, zo + .6), (7.2, zo + .62)], 'stein')
    if st < 2:
        g = kreis(9.38, (28, 14)[st])
        for a, c in zip(g, g[1:] + g[:1]):
            L = math.dist(a, c)
            q = [(*a, zo + .6), (*c, zo + .6), (*c, zo + 1.75), (*a, zo + 1.75)]
            B.q(q, 'gelaender', [(0, 0), (L, 0), (L, 1), (0, 1)])
    zd = zo + 4.1
    rand([(7.2, zo + .6), (7.2, zd)], 'bruch')
    q = kreis(7.2, 28)
    if st < 2:
        for i in range(0, 28, 2 if st == 0 else 2):
            B.fen(B.lage(q[i], q[(i + 1) % 28]), .8, zo + 1.1, 1.1, 1.6, rahmen=.16, mat='glas')
    rand([(7.2, zd - .5), (7.9, zd - .1), (7.9, zd + .2), (7.3, zd + .3)] if st < 2 else [(7.2, zd - .3), (7.8, zd + .2)], 'stein')
    ZT = 60.4
    B.dreh([(7.75, zd + .15), (6.4, zd + 1.7), (0.45, ZT)] if st < 2 else [(7.75, zd + .15), (0.2, ZT)], 'blei', (0., 0.), (40, 20, 10), bahnen=11)
    if st == 0:                                                            # Falze des Kegels
        for i in range(24):
            w = TAU * i / 24
            c, s = math.cos(w), math.sin(w)
            G = lambda r, z, t, o: (r * c - t * s + o * c, r * s + t * c + o * s, z + o * .5)
            B.q([G(6.4, zd + 1.7, -.10, .02), G(6.4, zd + 1.7, .10, .02), G(.45, ZT, .02, .06), G(.45, ZT, -.02, .06)], 'blei')
    for i in range(8 if st < 2 else 0):                                      # Dachgauben
        w = TAU * i / 8
        c, s = math.cos(w), math.sin(w)
        G = lambda x, t, z: (x * c - t * s, x * s + t * c, z)
        zz, x0 = zd + 2.1, 6.5
        B.q([G(x0, -.55, zz), G(x0, .55, zz), G(x0, .55, zz + 1.1), G(x0, 0, zz + 1.75), G(x0, -.55, zz + 1.1)], 'blei')
        B.q([G(x0 + .02, -.33, zz + .15), G(x0 + .02, .33, zz + .15), G(x0 + .02, .33, zz + 1.05), G(x0 + .02, -.33, zz + 1.05)], 'dunkel')
        for t in (-1, 1):
            f = [G(x0 + .04, t * .6, zz + 1.05), G(x0 + .04, 0, zz + 1.8), G(x0 - 2., 0, zz + 1.8), G(x0 - 2., t * .6, zz + 1.05)]
            B.q(f[::-1] if t > 0 else f, 'blei')
            f = [G(x0, t * .55, zz - .3), G(x0, t * .55, zz + 1.1), G(x0 - 2., t * .55, zz + 1.1), G(x0 - 2., t * .55, zz - .3)]
            B.q(f[::-1] if t > 0 else f, 'blei')
    if st == 0:
        N.dreh([(.6, ZT - .3), (.62, ZT + .3), (.35, ZT + .8), (.3, ZT + 1.6), (.7, ZT + 2.2), (.72, ZT + 2.9), (.3, ZT + 3.5), (.22, ZT + 4.6), (.12, ZT + 5.2), (0, ZT + 7.4)], 'gold', n=10, zu=False)
    else:
        N.dreh([(.6, ZT - .3), (.3, ZT + 1.6), (.7, ZT + 2.6), (0, ZT + 7.4)], 'gold', n=(10, 6, 4)[st], zu=False)


def galataturm(lib, aus):
    lat, lon = 41.025634, 28.974213
    M = Mal('galata-tower', lib, aus, name='Galataturm', gross=2.2, atlas=(2048, 1024, 512))
    M.foto('bruch', 'castle_wall_slates', 3.4, einfarbig=True, hell=.235, farbe=(1.24, 1., .74), schmutz=.4, var=.16, streifen=.4, patina=.12, kante=0, dreck=(.12, .095, .07))
    M.foto('band', 'ro_ziegel', 1.5, einfarbig=True, hell=.20, farbe=(1.5, 1., .72), schmutz=.4, var=.14, streifen=.3, kante=0)
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, hell=.30, farbe=(1.14, 1., .82), schmutz=.5, var=.12, streifen=.45, patina=.12, kante=0, dreck=(.12, .10, .075))
    M.foto('blei', 've_bleibahn', 4.28, einfarbig=True, hell=.27, farbe=(.97, 1., 1.02), schmutz=.35, var=.14, streifen=.4, patina=.05, kante=0, dreck=(.1, .1, .1))
    M.foto('gelaender', 'PaintedMetal012', 1., einfarbig=True, gitter=(3, .16, .035, .05), hell=.05, farbe=(1., 1., 1.), schmutz=.2, var=.05, streifen=0, kante=0, dichte=.3)
    M.farbton('dunkel', (.028, .026, .024), rau=.85, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.8)
    M.farbton('glas', (.045, .055, .065), rau=.25, schmutz=.2, var=.2, streifen=.1, kante=0, dichte=.8)
    M.farbton('gold', (.80, .50, .09), rau=.32, schmutz=.12, var=.06, streifen=.05, kante=0, dichte=1.2)
    for st in (0, 1, 2):
        B = Ist(M, 'galata%d' % st, st)
        galata(B)
        stufe(M, st, B.N, (.06, .35, 1.))
    w = weltpunkt(lat, lon, 0.)
    M.fertig(lat, lon, 0., wikidata='Q204126', name_lokal='Galata Kulesi', sicht=6000, hoehe=HOEHE['turm'], grund=[w(*p) for p in kreis(9.6, 16)])


# ---------- Galatabrücke ----------
# Die Brücke selbst (Fahrbahn, Träger, Pfeiler) baut die Welt aus der Karte. Hier kommt dazu, was sie unverkennbar macht. Werte je Stelle längs der Brücke: Westkante x, Ostkante x, Höhe der Fahrbahn, abgelesen aus dem Werk der Welt
GB = [(-205., -13.8, 32., 1.98), (-181., -14.1, 31.9, 2.31), (-151., -14.3, 32., 2.79), (-121., -14.6, 32., 3.38), (-91., -14.9, 32., 3.99), (-73., -15.2, 32., 4.35), (-67., -16., 32.1, 4.46), (-61., -18.2, 34.4, 4.57), (-55., -19.7, 39.7, 4.68), (-49., -19.4, 42.7, 4.78), (-43., -17.3, 39.3, 4.88), (-37., -15.4, 32.4, 4.97), (-31., -14.9, 28.7, 5.06), (-1., -15.2, 27.7, 5.46), (17., -15.4, 27.4, 5.68), (23., -15.8, 27.4, 5.75), (29., -18.2, 28.9, 5.82), (35., -22.5, 34., 5.9), (41., -24.7, 39., 5.98), (47., -22.6, 39.5, 6.05), (53., -18.2, 36., 6.14), (59., -15.5, 32.4, 6.23), (65., -15.1, 31.3, 6.31), (107., -15.2, 31., 6.91), (149., -15.4, 30.8, 7.5), (205., -15.6, 30.5, 8.27)]


def gb(y, k):
    """Wert k (1 West, 2 Ost, 3 Höhe) an der Stelle y"""
    for a, b in zip(GB, GB[1:]):
        if y <= b[0]:
            return a[k] + (b[k] - a[k]) * max(0., (y - a[0]) / (b[0] - a[0]))
    return GB[-1][k]


def bruecke(B):
    st, N = B.st, B.N
    for s in (-1, 1):
        k = 1 if s < 0 else 2
        # Geländer: Sockel, Rautenfeld, Handlauf; Pfosten mit runder Haube
        n = (132, 66, 22)[st]
        ys = [-205. + 410. * i / n for i in range(n + 1)]
        for i in range(n):
            y0, y1 = ys[i], ys[i + 1]
            a, b = (gb(y0, k), y0), (gb(y1, k), y1)
            if s < 0:
                a, b = b, a
            P, l, D = B.lage(a, b), math.dist(a, b), (gb(y0, 3) + gb(y1, 3)) / 2
            if st == 2:
                B.q([P(0, D - .4, .06), P(l, D - .4, .06), P(l, D + 1.3, .06), P(0, D + 1.3, .06)], 'tuerkis'), B.q([P(l, D - .1, -.60), P(0, D - .1, -.60), P(0, D + 1.3, -.60), P(l, D + 1.3, -.60)], 'tuerkis')
                continue
            for v, r in ((.06, 1), (-.60, -1)):
                B.q([P(0, D - .4, v), P(l, D - .4, v), P(l, D + .3, v), P(0, D + .3, v)][::r], 'tuerkis')
                if r < 0:                                                  # ein Gitter genügt: zwei hintereinander flimmern
                    B.q([P(l, D + .3, v + .05), P(0, D + .3, v + .05), P(0, D + 1.2, v + .05), P(l, D + 1.2, v + .05)], 'rauten', [(0, 0), (l / .9, 0), (l / .9, 1), (0, 1)])
                B.q([P(0, D + 1.18, v * 1.14), P(l, D + 1.18, v * 1.14), P(l, D + 1.34, v * 1.14), P(0, D + 1.34, v * 1.14)][::r], 'lauf')
            B.q([P(0, D + .3, .06), P(l, D + .3, .06), P(l, D + .3, -.60), P(0, D + .3, -.60)], 'tuerkis')
            B.q([P(0, D + 1.34, .05), P(l, D + 1.34, .05), P(l, D + 1.34, -.68), P(0, D + 1.34, -.68)], 'lauf')
            if st == 0:
                B.q([P(0, D + 1.18, -.68), P(l, D + 1.18, -.68), P(l, D + 1.18, .05), P(0, D + 1.18, .05)], 'lauf')
        for y in ys:
            x, D = gb(y, k) - s * .28, gb(y, 3)
            if st == 0:
                N.quader(x - .38, y - .19, D - .4, x + .38, y + .19, D + 1.42, 'tuerkis', ohne='u')
                N.dreh([(.30, D + 1.42), (.25, D + 1.56), (0, D + 1.66)], 'tuerkis', n=6, mitte=(x, y), zu=False)
            elif st == 1:
                N.quader(x - .38, y - .19, D - .1, x + .38, y + .19, D + 1.55, 'tuerkis', ohne='u')
        # Restaurantdeck unter der Fahrbahn: Laufgang vor den Fenstern, Markisen und farbige Tafeln, Stützen, Geländer
        for e0, e1 in ((-108., -68.), (64., 190.)):
            m = round((e1 - e0) / (4.5, 9., 42.)[st])
            for i in range(m):
                y0, y1 = e0 + (e1 - e0) * i / m, e0 + (e1 - e0) * (i + 1) / m
                a, b = (gb(y0, k), y0), (gb(y1, k), y1)
                if s < 0:
                    a, b = b, a
                P, l, D = B.lage(a, b), math.dist(a, b), (gb(y0, 3) + gb(y1, 3)) / 2
                F = max(.15, D - 3.5)
                T = D - .55
                f = lambda z0, z1, v, mat, u0=0., u1=1., r=1: B.q([P(l * u0, z0, v), P(l * u1, z0, v), P(l * u1, z1, v), P(l * u0, z1, v)][::r], mat)
                h = lambda z, v0, v1, mat, r=1: B.q([P(0, z, v1), P(l, z, v1), P(l, z, v0), P(0, z, v0)][::r], mat)
                f(F - .3, F, 2.1, 'beton'), h(F, .1, 2.1, 'diele'), h(F - .3, -.2, 2.1, 'beton', -1)
                f(T - .3, T, 2.3, 'beton'), h(T, 0., 2.3, 'beton'), h(T - .3, .1, 2.3, 'beton', -1)
                f(F, T - .3, .15, 'glas')
                if st == 2:
                    continue
                f(F + .02, F + 1., 2.02, 'gelaender', 0., 1.) if False else B.q([P(0, F, 2.02), P(l, F, 2.02), P(l, F + 1., 2.02), P(0, F + 1., 2.02)], 'gelaender', [(0, 0), (l, 0), (l, 1), (0, 1)])
                ton = ('rot', 'weiss', 'blau', 'gelb', 'rot', 'blau', 'weiss')[(i * 3 + (s > 0)) % 7]
                f(T - .95, T - .32, .32, ton), B.q([P(l, T - .95, .32), P(0, T - .95, .32), P(0, T - .95, .15), P(l, T - .95, .15)], ton)
                if i % 3 != 1:                                             # Markise
                    q = [P(.1, T - .62, 1.75), P(l - .1, T - .62, 1.75), P(l - .1, T - .34, .3), P(.1, T - .34, .3)]
                    B.q(q, ton), B.q(q[::-1], ton)
                    q = [P(.1, T - .86, 1.76), P(l - .1, T - .86, 1.76), P(l - .1, T - .62, 1.76), P(.1, T - .62, 1.76)]
                    B.q(q, ton), B.q(q[::-1], ton)
                B.kasten(a, b, 0., .2, F, T - .3, 1.88, 2.08, 'beton', ohne='uo')
                if st == 0:
                    for j in range(4):
                        B.kasten(a, b, l * j / 4 + .01, l * j / 4 + .10, F, T - .95, .15, .24, 'rahmen', ohne='uo')
                    f(F, F + .5, .2, 'rahmen')
        # Steuertürme an den Pfeilern der Klappe
        for y in (-52., 42.):
            x, D = gb(y, k) + s * 2.6, gb(y, 3)
            q = lambda b, t, z0, z1, mat, **kw: N.quader(x - b, y - t, z0, x + b, y + t, z1, mat, **kw)
            q(2.6, 3.4, -4., D + .1, 'beton', ohne='u'), q(2.2, 3., D + .1, D + 6.2, 'weiss', ohne='u')
            q(2.7, 3.5, D + 6.2, D + 6.7, 'rot'), q(2.45, 3.25, D + 6.7, D + 8.3, 'glas', ohne='uo'), q(2.9, 3.7, D + 8.3, D + 8.75, 'weiss')
            if st < 2:
                r = B.kastenring(x - 2.2, y - 3., x + 2.2, y + 3.)
                for i in range(4):
                    a, b = r[i], r[(i + 1) % 4]
                    P, l = B.lage(a, b), math.dist(a, b)
                    B.kasten(a, b, .7, l - .7, D + 2.6, D + 5.6, 0., .05, 'glas')
                    B.kasten(a, b, 0., l, D + 1.5, D + 1.9, 0., .06, 'rot')
                    if st == 0:
                        for j in range(1, 4):
                            B.kasten(a, b, .7 + (l - 1.4) * j / 4 - .05, .7 + (l - 1.4) * j / 4 + .05, D + 2.6, D + 5.6, .05, .1, 'weiss')
                        a, b = [(x + (p - x) * 1.115, y + (o - y) * 1.083) for p, o in (a, b)]
                        for j in range(5):
                            u = math.dist(a, b) * j / 4
                            B.kasten(a, b, max(0., u - .07), min(math.dist(a, b), u + .07), D + 6.7, D + 8.3, 0., .05, 'weiss')
                N.dreh([(.12, D + 8.7), (.05, D + 12.)], 'weiss', n=5, mitte=(x, y), zu=False)
    if st == 2:
        return
    # Angler: Ruten über dem Geländer, Eimer und Kisten dahinter (die Leute selbst stellt die Welt)
    z = 7
    for s, k, y0, y1, w in ((-1, 1, -196., -72., 3.1), (-1, 1, -30., 24., 2.7), (-1, 1, 62., 200., 2.9), (1, 2, -190., -72., 5.3), (1, 2, 64., 196., 5.9)):
        y = y0
        while y < y1:
            z = (z * 73 + 41) % 997
            t = z / 997
            y += w * (.45 + 1.1 * t)
            if t < .16 or y > y1:
                continue
            x, D = gb(y, k), gb(y, 3)
            q = .45 + .75 * ((z * 7) % 10) / 10                            # liegt auf dem Handlauf auf und steigt mit q
            A, C = (x - s * 1.36, D + 1.42 - .7 * q), (x + s * (2.1 + t), D + 1.42 + q * (2.76 + t))
            m = .25 + .02 * (z % 9)
            dy = (t - .55) * 2.2
            for (r0, u0), (r1, u1) in (((.032, 0.), (.022, m)), ((.022, m), (.010, 1.))) if st == 0 else (((.03, 0.), (.012, 1.)),):
                g = lambda r, u, i: (A[0] + (C[0] - A[0]) * u + r * math.cos(TAU * i / 3), y + dy * u + r * math.sin(TAU * i / 3), A[1] + (C[1] - A[1]) * u)
                for i in range(3):
                    B.q([g(r0, u0, i), g(r0, u0, i + 1), g(r1, u1, i + 1), g(r1, u1, i)][::-1 if s < 0 and False else 1], 'rute')
            if z % 2:
                N.dreh([(.13, D - .05), (.17, D + .3), (0, D + .27)], ('weiss', 'gelb', 'blau')[z % 3], n=(8, 5)[st], mitte=(x - s * 1.05, y + .5), zu=False)
            elif z % 3 == 0 and st == 0:
                N.quader(x - s * 1.1 - .25, y - .7, D - .05, x - s * 1.1 + .25, y - .3, D + .32, ('blau', 'rot')[z % 4 // 2], ohne='u', dreh=t * 60)


def galatabruecke(lib, aus):
    lat, lon, nord = 41.020077, 28.973088, 28.7
    M = Mal('galata-bridge', lib, aus, name='Galatabrücke', gross=3., atlas=(2048, 1024, 512))
    lack = dict(einfarbig=True, schmutz=.35, var=.10, streifen=.3, kante=0)
    M.foto('tuerkis', 'eu_glatt', 3.4, hell=.40, farbe=(.84, 1.05, 1.0), **{**lack, 'streifen': .45, 'dreck': (.20, .16, .11)})
    M.foto('rauten', 'eu_glatt', 1., gitter=(2, .28, .075, .05), hell=.44, farbe=(.88, 1.05, 1.0), dichte=.3, **lack)
    M.foto('gelaender', 'PaintedMetal012', 1., gitter=(3, .14, .03, .06), hell=.12, farbe=(1., 1., 1.), dichte=.3, **lack)
    M.foto('lauf', 'eu_glatt', 3., einfarbig=True, hell=.27, farbe=(1.24, 1., .76), schmutz=.5, var=.15, streifen=.3, kante=0, dreck=(.16, .11, .07))
    M.foto('beton', 'eu_glatt', 4.8, einfarbig=True, hell=.34, farbe=(1.03, 1., .95), schmutz=.5, var=.12, streifen=.5, kante=0, dreck=(.12, .10, .08))
    M.foto('diele', 'eu_quader', 3., einfarbig=True, hell=.26, farbe=(1.1, 1., .86), schmutz=.3, var=.1, streifen=0, kante=0)
    f = lambda n, c, r=.5: M.farbton(n, c, rau=r, schmutz=.25, var=.08, streifen=.25, kante=0, dichte=.7)
    f('weiss', (.66, .67, .66)), f('rot', (.50, .045, .035)), f('blau', (.045, .16, .42)), f('gelb', (.72, .42, .05)), f('rahmen', (.16, .13, .10)), f('rute', (.05, .05, .055), .4)
    f('glas', (.05, .085, .11), .12)
    for st in (0, 1, 2):
        B = Ist(M, 'gbruecke%d' % st, st)
        bruecke(B)
        stufe(M, st, B.N, (.05, .3, 1.2))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q838435', name_lokal='Galata Köprüsü', sicht=3500, hoehe=0., grund=[w(*p) for p in ((-27., -110.), (48., -110.), (48., 192.), (-27., 192.))])


# ---------- Denkmal der Republik am Taksim ----------
def denkmal(B):
    st, N = B.st, B.N

    def F(o, z, k=(6, 4, 2)[st], a=3.0, b=1.75, r=1.9, c=1.15):
        """Grundriss des Sockels: Rechteck mit runden Vorbauten nach Süden und Norden, um o vergrößert"""
        w, p = math.degrees(math.asin((b - c) / r)), []
        for s in (-1, 1):
            g0 = 180 + w if s < 0 else w
            bog = [(r * math.cos(math.radians(g0 + (180 - 2 * w) * i / k)), s * c + r * math.sin(math.radians(g0 + (180 - 2 * w) * i / k))) for i in range(k + 1)]
            p += [(s * a, s * b)] + bog + [(-s * a, s * b)]
        m = lambda v, q: v * (1 + o / q)
        return [(m(x, a), m(y, 2.6), z) for x, y in p]

    def schicht(stufen, mat):
        for (o0, z0), (o1, z1) in zip(stufen, stufen[1:]):
            u, v = F(o0, z0), F(o1, z1)
            for i in range(len(u)):
                j = (i + 1) % len(u)
                B.q([u[i], u[j], v[j], v[i]], mat)
    # Rondell: Kiesbeet, niedrige weiße Einfassung
    n = (40, 20, 8)[st]
    if st < 2:
        B.platte(kreis(8.2, n), .10, 'kies')
        B.dreh([(8.95, -.4), (8.95, .32), (8.85, .40), (8.35, .40), (8.25, .32), (8.25, .05)], 'weiss', n=(40, 20, 8))
        if st == 0:
            for i in range(8):
                N.dreh([(.30, .1), (.30, .50), (.2, .66), (0, .70)], 'weiss', n=8, mitte=(8.6 * math.cos(TAU * (i + .5) / 8), 8.6 * math.sin(TAU * (i + .5) / 8)), zu=False)
    # Sockel
    if st == 0:
        schicht([(.55, -.4), (.55, .35), (.42, .45), (.42, 1.25), (.55, 1.35), (.55, 1.55), (.30, 1.75), (.12, 2.1), (.02, 2.6), (.02, 3.0), (.14, 3.1), (.14, 3.3)], 'rosa')
    else:
        schicht([(.5, -.4), (.5, 1.5), (.02, 2.2), (.12, 3.3)], 'rosa')
    B.q(F(.13, 3.3), 'rosa')
    for s in (-1, 1) if st < 2 else ():                                    # Brunnentröge an den Schmalseiten
        x = s * 4.75
        N.quader(x - .45, -1., -.3, x + .45, 1., .45, 'rosa', ohne='u'), N.quader(x - .7, -1.35, .45, x + .7, 1.35, 1.05, 'rosa')
    # Torbau
    X, Y, Z0, Z1, zk = 2.05, 1.32, 3.3, 11., 8.0
    r = B.kastenring(-X, -Y, X, Y)
    for i in range(4):
        a, b = r[i], r[(i + 1) % 4]
        P, l = B.lage(a, b), math.dist(a, b)
        if i in (0, 2):
            B.w(a, b, Z0, Z1, 'rosa', [{'u': l / 2, 'z': Z0 + .02, 'b': 2.4, 'h': zk - Z0, 'bogen': 'spitz', 'fuell': None, 'tief': Y, 'fein': (10, 6)[min(st, 1)]}] if st < 2 else ())
            if st == 2:
                B.q([P(l / 2 - 1.2, Z0, .05), P(l / 2 + 1.2, Z0, .05), P(l / 2 + 1.2, zk, .05), P(l / 2, zk + 1.5, .05), P(l / 2 - 1.2, zk, .05)], 'schatten')
                continue
            for s in (-1, 1):                                               # grüne Felder auf Pfeilern und Zwickeln
                u = l / 2 + s * 1.62
                B.q([P(u - .25, Z0 + .45, .03), P(u + .25, Z0 + .45, .03), P(u + .25, zk - .75, .03), P(u - .25, zk - .75, .03)], 'gruen')
                B.kasten(a, b, u - .43, u + .43, zk - .6, zk - .22, 0., .10, 'rosa')
                g = [(0., 1.95), (.42, 1.72), (.85, 1.32), (1.2, .78), (1.42, .1)]
                q = [(1.88, .1), (1.88, 2.62), (0., 2.62)] + g
                q = [P(l / 2 + s * x, zk + y, .03) for x, y in q]
                B.q(q if s > 0 else q[::-1], 'gruen')
                m, k = (l / 2 + s * 1.42, zk + 1.95), (14, 8)[st]
                o = [(m[0] + .30 * math.cos(TAU * i / k), m[1] + .30 * math.sin(TAU * i / k)) for i in range(k)]
                B.q([P(*p, .10) for p in o], 'creme')
                for p, q in zip(o, o[1:] + o[:1]):
                    B.q([P(*p, .02), P(*q, .02), P(*q, .10), P(*p, .10)], 'creme')
            g = [(-1.2, 0.), (-1.12, .55), (-.86, 1.0), (-.48, 1.36), (0., 1.62), (.48, 1.36), (.86, 1.0), (1.12, .55), (1.2, 0.)]
            for (x0, y0), (x1, y1) in zip(g, g[1:]):                        # Bogenrand
                f = lambda x, y, d, v: P(l / 2 + x * d, zk + y * d, v)
                B.q([f(x1, y1, 1., .10), f(x0, y0, 1., .10), f(x0, y0, 1.17, .10), f(x1, y1, 1.17, .10)][::-1], 'rosa')
                if st == 0:
                    B.q([f(x0, y0, 1.17, 0), f(x0, y0, 1.17, .10), f(x1, y1, 1.17, .10), f(x1, y1, 1.17, 0)], 'rosa'), B.q([f(x0, y0, 1., .10), f(x0, y0, 1., -.05), f(x1, y1, 1., -.05), f(x1, y1, 1., .10)], 'rosa')
        else:
            B.w(a, b, Z0, Z1, 'rosa', [{'u': l / 2, 'z': Z0 + .02, 'b': 1.15, 'h': 3.3, 'bogen': 'rund', 'fuell': 'schatten', 'tief': .5}] if st < 2 else ())
            if st < 2:
                B.q([P(l / 2, zk + 1.1, .03), P(l / 2 + .5, zk + 1.75, .03), P(l / 2, zk + 2.4, .03), P(l / 2 - .5, zk + 1.75, .03)], 'creme'), B.q([P(l / 2, zk + 1.32, .05), P(l / 2 + .33, zk + 1.75, .05), P(l / 2, zk + 2.18, .05), P(l / 2 - .33, zk + 1.75, .05)], 'gruen')
                for s in (-1, 1):
                    B.q([P(l / 2 + s * .95 - .16, Z0 + .5, .03), P(l / 2 + s * .95 + .16, Z0 + .5, .03), P(l / 2 + s * .95 + .16, zk + 2.4, .03), P(l / 2 + s * .95 - .16, zk + 2.4, .03)], 'gruen')
    if st < 2:                                                              # Schale über den Figuren: Zwischenwand im Bogen
        for d in (1, -1):
            B.q([(x, -d * .02, z) for x, z in ((-1.22, 7.35), (1.22, 7.35), (1.22, 9.7), (-1.22, 9.7))][::d], 'rosa')
        k = (8, 5)[st]                                                      # Muschelnische
        for d in (-1, 1):
            for i in range(k):
                w0, w1 = PI * i / k, PI * (i + 1) / k
                f = lambda w, t: (1.16 * math.cos(w) * (1 - t), d * (Y - .1) * (1 - t) + d * .05, 7.75 + (.2 + 1.35 * math.sin(w)) * (1 - t))
                q = [f(w0, 0), f(w1, 0), f(w1, .85), f(w0, .85)]
                B.q(q[::-d], 'rosa')
    B.platte(r, Z1, 'rosa')
    B.dachkranz(r, Z1 + .25, .55, .26, 'rosa')
    B.platte(B.kastenring(-X - .02, -Y - .02, X + .02, Y + .02), Z1 + .14, 'rosa')
    if st == 0:                                                             # Zahnschnitt
        for i in range(4):
            a, b = r[i], r[(i + 1) % 4]
            l, k = math.dist(a, b), 14 if i in (0, 2) else 9
            for j in range(k):
                B.kasten(a, b, l * (j + .25) / k, l * (j + .7) / k, Z1 - .5, Z1 - .32, 0., .14, 'creme', ohne='o')

    # Bronze: Gründer im Süden, Soldaten im Norden, Fahnenträger an den Schmalseiten
    def mann(x, y, z, h, blick, art=0, arm=(0, 0)):
        if st == 2:
            N.dreh([(.14 * h, z), (.16 * h, z + .75 * h), (0, z + h)], 'bronze', n=4, mitte=(x, y), zu=False)
            return
        ab, n = N.marke(), (10, 6)[st]
        lang = art == 1                                                     # langer Mantel
        for s in (-1, 1):
            N.dreh([(.055, 0.), (.045, .06), (.052, .28), (.07, .48)] if st == 0 else [(.055, 0.), (.07, .48)], 'bronze', n=(7, 4)[st], mitte=(s * .065, .0), zu=False)
            if st == 0:
                N.quader(s * .065 - .04, -.13, 0., s * .065 + .04, .04, .045, 'bronze', ohne='u')
        u = .20 if lang else .38
        N.dreh([(.155 if lang else .135, u), (.13, .52), (.115, .60), (.150, .74), (.135, .80), (.05, .835), (.045, .86)] if st == 0 else [(.15, u), (.115, .6), (.145, .77), (.04, .85)], 'bronze', n=n, sy=.66, zu=False)
        N.dreh([(0, .835), (.05, .855), (.063, .90), (.060, .94), (.035, .985), (0, .995)] if st == 0 else [(.05, .85), (.06, .92), (0, 1.)], 'bronze', n=(8, 5)[st], zu=False)
        if art == 2:                                                        # Fellmütze oder Schirmmütze
            N.dreh([(.066, .935), (.072, .95), (.066, 1.02), (0, 1.03)], 'bronze', n=(8, 5)[st], zu=False)
        for s, w in zip((-1, 1), arm):
            e = (s * .175, -.02 - .05 * w, .62 + .02 * w)
            h1 = (s * (.16 - .10 * w), -.05 - .13 * w, .47 + .16 * w)
            for (p, r0), (q, r1) in ((((s * .125, 0., .785), .045), (e, .038)), ((e, .038), (h1, .026))):
                g = lambda c, r, i: (c[0] + r * math.cos(TAU * i / 4), c[1] + r * math.sin(TAU * i / 4), c[2])
                for i in range(4):
                    B.q([g(q, r1, i), g(q, r1, i + 1), g(p, r0, i + 1), g(p, r0, i)], 'bronze')
        N.strecke(h, h, h, ab=ab), N.drehe(blick, ab=ab), N.schiebe(x, y, z, ab=ab)

    def fahne(x, y, z, h, dx, dy, tuch=1., haengt=0.):
        o = (x + dx, y + dy, z + h)
        k = 4
        g = lambda t, r, i: (x + dx * t + r * math.cos(TAU * i / k), y + dy * t + r * math.sin(TAU * i / k), z + h * t)
        for i in range(k):
            B.q([g(0, .035, i), g(0, .035, i + 1), g(1, .025, i + 1), g(1, .025, i)], 'bronze')
        N.dreh([(0, z + h - .05), (.07, z + h + .05), (0, z + h + .28)], 'bronze', n=4, mitte=o[:2], zu=False)
        if not tuch:
            return
        s = 1 if tuch > 0 else -1                                           # Tuch in Falten, nach y ausgebreitet
        m = (5, 3)[st]
        f = lambda i, t: (o[0] - dx * t * .3 + .10 * math.sin(i * 2.4 + t * 2), o[1] - dy * t * .3 + s * abs(tuch) * i / m * (1 - .25 * t), o[2] - .08 - t * 1.75 - .45 * i / m)
        for i in range(m):
            q = [f(i, 0.), f(i + 1, 0.), f(i + 1, 1.), f(i, 1.)]
            B.q(q, 'bronze'), B.q(q[::-1], 'bronze')
    for d, w in ((-1, 0.), (1, 180.)):
        for x, y, z, h, a, arm in ((0., 2.45, 0., 2.42, 0, (0, .5)), (-.80, 2.05, 0., 2.34, 1, (.8, 0)), (.82, 2.05, 0., 2.34, 2, (1., 1.)), (-.42, 1.45, .22, 2.32, 0, (0, 0)), (.42, 1.45, .22, 2.36, 2, (0, 0)), (-.98, 1.25, .30, 2.2, 2, (0, 0)), (.98, 1.25, .30, 2.24, 0, (0, 0)), (0., .85, .5, 2.4, 2, (0, 0))):
            mann(x * -d, d * y, Z0 + z, h, w + x * 14 * d * -1, a if d < 0 else 2, arm)
        if st < 2:
            N.quader(-1.18, min(d * .5, d * 1.6), Z0, 1.18, max(d * .5, d * 1.6), Z0 + .24, 'bronze', ohne='u')
            fahne(-.35 * d, d * .75, Z0 + .3, 4.1, .1, 0., .0), fahne(.4 * d, d * .75, Z0 + .3, 3.9, .25 * d, 0., .0), fahne(0., d * .7, Z0 + .3, 4.5, -.1, 0., .0)
    for s in (-1, 1):
        mann(s * 2.62, 0., Z0, 2.35, 90. * s, 2, (.6, .6))
        if st < 2:
            fahne(s * 2.95, -.75 * s, Z0 - .1, 4.3, 0., 0., .95 * s)


def taksim(lib, aus):
    lat, lon = 41.036999, 28.985118
    M = Mal('republic-monument-taksim', lib, aus, name='Denkmal der Republik', gross=1.6, atlas=(2048, 1024, 512))
    M.foto('rosa', 'Marble016', 1.9, einfarbig=True, hell=.45, farbe=(1.40, .98, .80), schmutz=.35, var=.14, streifen=.35, patina=.05, kante=0, dreck=(.16, .10, .08))
    M.foto('gruen', 'Marble016', 1.2, einfarbig=True, hell=.19, farbe=(.93, 1.05, .84), schmutz=.25, var=.2, streifen=.2, kante=0)
    M.foto('creme', 'eu_glatt', 3., einfarbig=True, hell=.50, farbe=(1.12, 1., .72), schmutz=.35, var=.1, streifen=.3, kante=0)
    M.foto('weiss', 'eu_glatt', 3., einfarbig=True, hell=.50, farbe=(1.02, 1., .97), schmutz=.4, var=.1, streifen=.3, kante=0)
    M.foto('kies', 'eu_glatt', 2.2, einfarbig=True, hell=.42, farbe=(1.03, 1., .94), schmutz=.4, var=.2, streifen=0, kante=0)
    M.farbton('schatten', (.10, .07, .055), rau=.9, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.8)
    M.farbton('bronze', (.048, .066, .055), rau=.42, schmutz=.35, var=.35, streifen=.35, kante=.1, dichte=1.3)
    for st in (0, 1, 2):
        B = Ist(M, 'taksim%d' % st, st)
        denkmal(B)
        stufe(M, st, B.N, (.03, .2, .6))
    w = weltpunkt(lat, lon, 0.)
    M.fertig(lat, lon, 0., wikidata='Q612870', name_lokal='Taksim Cumhuriyet Anıtı', sicht=2500, front=180., hoehe=HOEHE['taksim'], grund=[w(*p) for p in kreis(9.4, 16)], eben=dict(ring=[w(*p) for p in kreis(10., 16)], hoehe=HOEHE['taksim'], rand=.5, saum=9.))


# ---------- Alte Straßenbahn der Istiklal ----------
def bahn(B):
    """Triebwagen, 8,4 m lang, 2,2 m breit; y in Fahrtrichtung"""
    st, N = B.st, B.N
    W, L, e = 1.08, 4.2, .62                                                # halbe Breite, halbe Länge, Tiefe des runden Bugs
    k = (5, 3, 1)[st]

    def F(o=0., bug=True):
        p = []
        for s in (-1, 1):
            p += [(s * (W + o) * math.cos(PI * i / k), s * (L - e + (e + o) * math.sin(PI * i / k) ** .8)) for i in range(k + 1)]
        return p
    ring = F()
    m = len(ring)

    def band(z0, z1, mat, o=0., o1=None):
        a, b = F(o), F(o if o1 is None else o1)
        for i in range(m):
            j = (i + 1) % m
            B.q([(*a[i], z0), (*a[j], z0), (*b[j], z1), (*b[i], z1)], mat)
    band(.55, 1.50, 'rot'), band(1.50, 2.62, 'weiss'), band(2.62, 2.74, 'weiss', .0, .10), band(2.74, 2.96, 'dach', .10, -.22)
    B.q([(*p, 2.96) for p in F(-.22)], 'dach')
    B.q([(*p, .55) for p in ring][::-1], 'schwarz')
    N.quader(-.62, -2.9, 2.94, .62, 2.9, 3.22, 'dach', ohne='u')
    if st == 2:
        N.quader(-.8, -3., .02, .8, 3., .55, 'schwarz', ohne='uo')
        return
    band(1.44, 1.52, 'creme', .025)
    band(.72, .76, 'creme', .012)
    band(.38, .62, 'schwarz', -.10)
    for i in range(m):                                                      # Fenster: Langseiten in Felder, Bug je Feld eines
        a, b = ring[i], ring[(i + 1) % m]
        P, l = B.lage(a, b), math.dist(a, b)
        if l < .25:
            continue
        n = 6 if l > 3 else 1
        for j in range(n):
            u0, u1 = l * j / n + .07, l * (j + 1) / n - .07
            tuer = n > 1 and j in (0, 5)
            B.q([P(u0, .62 if tuer else 1.62, .014), P(u1, .62 if tuer else 1.62, .014), P(u1, 2.48, .014), P(u0, 2.48, .014)], 'glas')
            if st == 0:
                if tuer:
                    B.kasten(a, b, (u0 + u1) / 2 - .03, (u0 + u1) / 2 + .03, .62, 2.48, 0., .04, 'rot'), B.kasten(a, b, u0, u1, 1.45, 1.52, 0., .04, 'creme')
                else:
                    B.kasten(a, b, u0, u1, 2.16, 2.20, 0., .035, 'weiss')
                    if n > 1:
                        B.q([P(u0 + .04, .84, .012), P(u1 - .04, .84, .012), P(u1 - .04, 1.36, .012), P(u0 + .04, 1.36, .012)], 'creme'), B.q([P(u0 + .06, .86, .016), P(u1 - .06, .86, .016), P(u1 - .06, 1.34, .016), P(u0 + .06, 1.34, .016)], 'rot')
    for s in (-1, 1):
        a, b = ((-.62, -L - .02), (.62, -L - .02)) if s < 0 else ((.62, L + .02), (-.62, L + .02))
        P = B.lage(a, b)
        c = (.62, 1.06)                                                     # Scheinwerfer
        for r, v0, v1, mat in ((.20, -.1, .10, 'schwarz'), (.15, .0, .115, 'lampe')):
            n = (11, 9)[st]
            o = [(c[0] + r * math.cos(TAU * i / n), c[1] + r * math.sin(TAU * i / n)) for i in range(n)]
            B.q([P(*p, v1) for p in o], mat)
            if r > .16:
                for p, q in zip(o, o[1:] + o[:1]):
                    B.q([P(*p, v0), P(*q, v0), P(*q, v1), P(*p, v1)], mat)
        # rote Schürze über dem Fänger
        for q in ([P(.02, .42, .36), P(1.22, .42, .36), P(1.22, .74, -.02), P(.02, .74, -.02)], [P(-.42, .42, .0), P(.02, .42, .36), P(.02, .74, -.02), P(-.34, .74, -.32)], [P(1.22, .42, .36), P(1.66, .42, .0), P(1.58, .74, -.32), P(1.22, .74, -.02)]):
            B.q(q, 'rot'), B.q([(x * .99, y * .995, z - .02) for x, y, z in q][::-1], 'schwarz')
        B.kasten(a, b, .02, 1.22, .26, .42, -.3, .36, 'schwarz')
        # Schild mit Liniennummer, Laternen daneben
        B.kasten(a, b, .02, 1.22, 2.98, 3.32, -.55, -.45, 'rot')
        B.q([P(1.22, 2.7, -.55), P(.02, 2.7, -.55), P(.02, 3.32, -.55), P(1.22, 3.32, -.55)], 'rot')
        if st == 0:
            for i, (u, bb) in enumerate(((.12, .07), (.22, .05), (.30, .06), (.39, .03), (.45, .04), (.54, .07), (.66, .05), (.76, .07), (.86, .06), (.95, .04), (1.02, .06))):
                B.q([P(u, 3.07, -.445), P(u + bb, 3.07, -.445), P(u + bb, 3.23, -.445), P(u, 3.23, -.445)], 'weiss')
            o = [(.62 + .21 * math.cos(PI * i / 8), 3.32 + .21 * math.sin(PI * i / 8)) for i in range(9)]
            B.q([P(*p, -.45) for p in o], 'rot'), B.q([P(*p, -.55) for p in o][::-1], 'rot'), [B.q([P(*p, -.55), P(*q, -.55), P(*q, -.45), P(*p, -.45)], 'rot') for p, q in zip(o, o[1:])], B.q([P(.595, 3.35, -.445), P(.645, 3.35, -.445), P(.645, 3.48, -.445), P(.595, 3.48, -.445)], 'weiss')
            for u in (-.16, 1.40):
                B.kasten(a, b, u - .11, u + .11, 2.98, 3.22, -.62, -.38, 'schwarz')
                B.q([P(u + .08 * math.cos(TAU * i / 8), 3.1 + .08 * math.sin(TAU * i / 8), -.37) for i in range(8)], 'rot')
    for y in (-1.25, 1.25):                                                 # Räder
        for x in (-.72, .72):
            n = (14, 8)[st]
            o = [(y + .38 * math.cos(TAU * i / n), .36 + .38 * math.sin(TAU * i / n)) for i in range(n)]
            for d, v in ((1, .07), (-1, -.07)):
                B.q([(x + v, *p) for p in o][::d], 'schwarz')
            for p, q in zip(o, o[1:] + o[:1]):
                B.q([(x - .07, *p), (x - .07, *q), (x + .07, *q), (x + .07, *p)], 'schwarz')
    N.quader(-.8, -2.2, .30, .8, 2.2, .56, 'schwarz')

    def stab(p, q, r=.022):
        d = [q[i] - p[i] for i in range(3)]
        l = math.sqrt(sum(v * v for v in d))
        d = [v / l for v in d]
        h = (0., 0., 1.) if abs(d[2]) < .9 else (1., 0., 0.)
        u = [d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]]
        lu = math.sqrt(sum(v * v for v in u))
        u = [v / lu for v in u]
        v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
        g = lambda c, i: tuple(c[j] + r * (u[j] * math.cos(TAU * i / 3) + v[j] * math.sin(TAU * i / 3)) for j in range(3))
        for i in range(3):
            B.q([g(p, i), g(p, i + 1), g(q, i + 1), g(q, i)], 'schwarz')
    # Bügel auf dem Dach
    for s in (-1, 1):
        stab((s * .5, -.5, 3.2), (s * .16, .15, 4.35)), stab((s * .5, .5, 3.2), (s * .16, .15, 4.35)), stab((s * .16, .15, 4.35), (s * .55, .25, 4.75))
        stab((s * .55, .25, 4.75), (s * .72, .27, 4.92)), stab((s * .72, .27, 4.92), (s * .5, .3, 5.08))
    stab((-.5, .3, 5.08), (.5, .3, 5.08)), stab((-.55, .25, 4.75), (.55, .25, 4.75))


def strassenbahn(lib, aus):
    lat, lon, nord = 41.036999, 28.985118, 43.
    w = weltpunkt(lat, lon, 0.)
    lo, la = w(*BAHN)
    M = Mal('istiklal-tram', lib, aus, name='Straßenbahn der Istiklal', gross=.9, atlas=(1024, 512, 256))
    f = lambda n, c, r=.4: M.farbton(n, c, rau=r, schmutz=.2, var=.06, streifen=.15, kante=0, dichte=1.)
    f('rot', (.52, .022, .024), .3), f('weiss', (.70, .69, .64)), f('creme', (.72, .66, .50)), f('dach', (.26, .26, .25), .6), f('schwarz', (.022, .022, .024), .6), f('glas', (.045, .055, .06), .1), f('lampe', (.80, .78, .66), .15)
    for st in (0, 1, 2):
        B = Ist(M, 'bahn%d' % st, st)
        bahn(B)
        stufe(M, st, B.N, (.02, .1, .3))
    w = weltpunkt(la, lo, nord)
    M.fertig(la, lo, nord, name_lokal='Nostaljik Tramvay', sicht=700, grund=[w(*p) for p in ((-1.6, -5.), (1.6, -5.), (1.6, 5.), (-1.6, 5.))])


BAHN = (2., -46.5)                                                          # Standplatz von der Mitte des Denkmals aus: Ost, Nord
HOEHE = dict(hagia=38.6, blau=38.7, neu=3.4, turm=51.4, taksim=79.4)

if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['hagia_sophia', 'blaue_moschee', 'neue_moschee', 'galataturm', 'galatabruecke', 'taksim', 'strassenbahn']):
        globals()[w](a[0], a[1])
