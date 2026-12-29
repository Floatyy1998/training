# Wahrzeichen Rom, erster Teil: kolosseum (heutiger Zustand: Außenring im Norden bis 48,5 m, im Westen Valadiers Ziegelstufen, im Osten Sterns Strebe, im Süden steht die innere Mauer frei).
# Ursprung Mitte der Ellipse, +y nach Norden (Kompass 18,7) entlang der kurzen Achse, z 0 = Pflaster. 80 Joche, gezählt von Osten (0) über Norden (20), Westen (40), Süden (60).
# Die Strecke beginnt am Rand der Arena und läuft durch den Südeingang (Joch 60) hinaus. Maße: Karte (Umriss auf zwei Ellipsen eingepasst), Geschosshöhen 10,5 / 11,85 / 11,6 / 14,6 m, Fotos.
# Aufruf: blender -b --factory-startup -P mark_rom.py -- <Texturensammlung> <Ausgabeordner> [kolosseum]
import math, os, random, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS, Teile, welt  # noqa: E402

KLAT, KLON, KNORD = 41.8901834 + 1.4 * math.sin(math.radians(18.7)) / 110950, 12.4923129 - 1.4 * math.cos(math.radians(18.7)) / 82870, 18.7
A, Bk = 94.3, 78.6  # halbe Achsen der Außenmauer
T_AMB, T_INN = 7.4, 15.2  # Tiefe der mittleren und der inneren Mauer hinter der Außenflucht
GES = ((0., 10.5, .0, 4.95), (10.5, 22.35, 12.25, 16.6), (22.35, 33.9, 24.05, 28.3))  # Geschoss: unten, oben, Brüstung, Kämpfer
RB = 2.12  # halbe lichte Weite der Bögen


class Oval:
    """80 gleich lange Joche auf der Außenellipse; u = Jochnummer (Mitte des Jochs), off = Meter nach innen"""

    def __init__(self, n=80):
        t = np.linspace(0, 2 * math.pi, 7201)
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(A * np.cos(t)), np.diff(Bk * np.sin(t))))])
        self.n, self.l, self.t, self.s = n, s[-1], t, s

    def w(self, u):
        return float(np.interp((u / self.n % 1) * self.l, self.s, self.t))

    def __call__(self, u, off=0.):
        t = self.w(u)
        return ((A - off) * math.cos(t), (Bk - off) * math.sin(t))


O = Oval()


class Kolos:
    def __init__(self, M, st):
        self.M, self.st, self.B = M, st, Teile(M, 'kolos%d' % st, st, kap=(), saat=80)
        self.N, self.r = self.B.N, random.Random(80)

    # ---------- Grundformen ----------
    def fl(self, P, pkt, mat, s0=0., plan=-1, art='uz'):
        """Fläche aus (u, z, v); das Foto läuft in der Wand mit (s0: Lauflänge am Anfang der Wand). art: welche beiden Maße das Foto legen"""
        b = self.M.mats[mat]['breite']
        k = {'uz': lambda u, z, v: (u + s0, z), 'uv': lambda u, z, v: (u + s0, v), 'vz': lambda u, z, v: (v + s0, z)}[art]
        self.N.flaeche([P(u, z, v) for u, z, v in pkt], mat, uv=[(k(*q)[0] / b, k(*q)[1] / b) for q in pkt], plan=plan)

    def zg(self, q, mat, ziel, breite=None):
        """Freie Fläche so herum, dass sie in Richtung ziel weist; das Foto liegt in der Fläche (waagrecht entlang, aufrecht den Hang hinauf)"""
        p = np.array(q, float)
        n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
        if n @ np.array(ziel, float) < 0:
            q = q[::-1]
        self.N.schraeg(q, mat)

    def lage(self, u0, u1, off):
        a, b = O(u0, off), O(u1, off)
        return self.B.lage(a, b), math.dist(a, b), a, b

    def leiste(self, P, u0, u1, z0, z1, v0, v1, mat, s0=0., ohne=''):
        """Balken vor der Wand: vorn, oben, unten, seitlich"""
        self.fl(P, [(u0, z0, v1), (u1, z0, v1), (u1, z1, v1), (u0, z1, v1)], mat, s0)
        if 'o' not in ohne:
            self.fl(P, [(u0, z1, v1), (u1, z1, v1), (u1, z1, v0), (u0, z1, v0)], mat, s0, art='uv')
        if 'u' not in ohne:
            self.fl(P, [(u0, z0, v0), (u1, z0, v0), (u1, z0, v1), (u0, z0, v1)], mat, s0, art='uv')
        if 'l' not in ohne:
            self.fl(P, [(u0, z0, v0), (u0, z0, v1), (u0, z1, v1), (u0, z1, v0)], mat, s0, art='vz')
        if 'r' not in ohne:
            self.fl(P, [(u1, z0, v1), (u1, z0, v0), (u1, z1, v0), (u1, z1, v1)], mat, s0, art='vz')

    def bogenwand(self, P, L, z0, z1, sohle, kz, r, tief, mat, laib=None, s0=0., n=None, hinten=True, c=None, vorn=True, hn=4):
        """Wandstück mit offenem Rundbogen: Stirn, Leibung, Rückseite"""
        n, c = n or (10, 4)[self.st], L / 2 if c is None else c
        g = [1.]  # die gröbere Rückseite liegt außerhalb des Bogens, sonst ragt sie in die Öffnung
        x = lambda i, m: (c - g[0] * r * math.cos(math.pi * i / m), kz + g[0] * r * math.sin(math.pi * i / m))
        def stirn(m, v, dreh):
            h = m // 2
            li = [(0, sohle, v), (c - g[0] * r, sohle, v)] + [(*x(i, m), v) for i in range(h + 1)] + [(c, z1, v), (0, z1, v)]
            re = [(c + g[0] * r, sohle, v), (L, sohle, v), (L, z1, v), (c, z1, v)] + [(*x(i, m), v) for i in range(h, m + 1)]
            un = [(0, z0, v), (L, z0, v), (L, sohle, v), (0, sohle, v)] if sohle > z0 + .02 else None
            for q in (li, re, un):
                if q:
                    self.fl(P, q[::-1] if dreh else q, mat, s0)
        if vorn:
            stirn(n, 0., False)
        if hinten:
            m = hn if self.st == 0 else n
            g[0] = 1 / math.cos(math.pi / m / 2) if m < n else 1.
            stirn(m, -tief, True)
            g[0] = 1.
        laib = laib or mat
        q = [(c - r, sohle)] + [x(i, n) for i in range(n + 1)] + [(c + r, sohle)]
        w = 0.
        for (ua, za), (ub, zb) in zip(q, q[1:]):  # Leibung, das Foto läuft den Bogen entlang
            b, d = self.M.mats[laib]['breite'], math.hypot(ub - ua, zb - za)
            self.N.flaeche([P(ua, za, 0), P(ua, za, -tief), P(ub, zb, -tief), P(ub, zb, 0)], laib, uv=[(0, w / b), (tief / b, w / b), (tief / b, (w + d) / b), (0, (w + d) / b)])
            w += d
        if sohle > z0 + .02 and (self.st == 0 or sohle < 13):
            self.fl(P, [(c - r, sohle, 0), (c + r, sohle, 0), (c + r, sohle, -tief), (c - r, sohle, -tief)], laib, s0, art='uv')

    def flachbogen(self, P, L, z0, z1, sohle, kz, r, mat, s0=0.):
        """Mittlere Stufe, Seiten weitab der Strecke: glatte Wand, der Bogen als dunkles Feld davor"""
        self.fl(P, [(0, z0, 0), (L, z0, 0), (L, z1, 0), (0, z1, 0)], mat, s0)
        c = L / 2
        self.N.flaeche([P(c - r, sohle, .04), P(c + r, sohle, .04), P(c + r, kz, .04), P(c + r * .5, kz + r * .87, .04), P(c - r * .5, kz + r * .87, .04), P(c - r, kz, .04)], 'schatten')

    def gitter(self, P, c, r, v):
        """Eisengitter im Erdgeschossbogen: Stäbe vom Boden bis knapp unter den Kämpfer, drei Querriegel"""
        if self.st:
            return
        n = max(6, round(2 * r / .29))
        for i in range(1, n):
            u = c - r + 2 * r * i / n
            self.fl(P, [(u - .025, .1, v), (u + .025, .1, v), (u + .025, 3.95, v), (u - .025, 3.95, v)], 'eisen')
        for z in (.42, 2.1, 3.7):
            self.fl(P, [(c - r, z, v + .02), (c + r, z, v + .02), (c + r, z + .07, v + .02), (c - r, z + .07, v + .02)], 'eisen')

    def halbsaeule(self, P, u, z0, z1, r, mat, s0):
        """Halbsäule auf der Jochgrenze mit Sockelplatte und schlichtem Kapitell"""
        m, zk = (5, 2)[self.st], z1 - .75
        k = [(u - r * math.cos(math.pi * i / m), r * .92 * math.sin(math.pi * i / m)) for i in range(m + 1)] if self.st == 0 else [(u - r, 0), (u, r * 1.05), (u + r, 0)]
        for (a, v), (b, w) in zip(k, k[1:]):
            self.fl(P, [(a, z0, v), (b, z0, w), (b, zk if self.st == 0 else z1, w * .93), (a, zk if self.st == 0 else z1, v * .93)], mat, s0)
        if self.st == 0:
            self.leiste(P, u - r * 1.28, u + r * 1.28, z0 - .02, z0 + .42, 0, r * 1.25, mat, s0, ohne='u')
            self.leiste(P, u - r * 1.1, u + r * 1.1, zk, z1 - .28, 0, r * 1.08, mat, s0, ohne='o')
            self.leiste(P, u - r * 1.38, u + r * 1.38, z1 - .28, z1, 0, r * 1.38, mat, s0, ohne='o')

    def gebaelk(self, P, L, z0, z1, mat, s0, kragt=.72, schaden=0., flach=False):
        """Drei Streifen und eine vorstehende Traufe"""
        if self.st == 1:
            self.leiste(P, 0, L, z1 - .75, z1, 0, kragt * .85, mat, s0, ohne='olr' if flach else 'lr')
            return
        h = z1 - z0
        self.leiste(P, 0, L, z0, z0 + h * .34, 0, .16, mat, s0, ohne='olr')
        self.leiste(P, 0, L, z0 + h * .34, z0 + h * .66, 0, .24, mat, s0, ohne='olr')
        k = kragt - schaden
        self.leiste(P, 0, L, z0 + h * .66, z0 + h * .80, 0, .24 + (k - .24) * .5, mat, s0, ohne='olr')
        self.leiste(P, 0, L, z0 + h * .80, z1, 0, k, mat, s0, ohne='')

    def keil(self, P, umriss, tief, mat, s0=0.):
        """Ziegelstrebe: Umriss (u, z) in der Wandfläche, mit Dicke nach hinten"""
        self.fl(P, [(u, z, 0) for u, z in umriss], mat, s0)
        self.fl(P, [(u, z, -tief) for u, z in umriss][::-1], mat, s0)
        m = len(umriss)
        for i in range(m):
            (a, za), (b, zb) = umriss[i], umriss[(i + 1) % m]
            if min(za, zb) > .05 or abs(za - zb) > .05:
                d = 0
                B = self.M.mats[mat]['breite']
                l = math.hypot(b - a, zb - za)
                self.N.flaeche([P(a, za, 0), P(a, za, -tief), P(b, zb, -tief), P(b, zb, 0)], mat, uv=[(0, d), (tief / B, d), (tief / B, d + l / B), (0, d + l / B)])

    # ---------- Außenring ----------
    def aussen(self):
        st, r = self.st, self.r
        ende = (38, 37, 36)
        for g, (z0, z1, so, kz) in enumerate(GES):
            for k in range(3 if g else 2, ende[g] + 1):
                neu = k >= (37, 36, 36)[g] or k <= 5  # im 19. Jahrhundert mit Ziegeln ergänzt
                P, L, a, b = self.lage(k - .5, k + .5, 0)
                s0, mat = k * 6.8, 'ziegelneu' if neu else 'trav'
                zu = k <= 4
                gz = (8.3, 19.75, 31.55)[g]
                if zu:  # Sterns Strebe: Bögen zugemauert, glatte Ziegelwand davor
                    continue
                flach = st == 1 and k < 27
                if flach:
                    self.flachbogen(P, L, z0, z1, so, kz, RB, mat, s0)
                else:
                    self.bogenwand(P, L, z0, z1, so, kz, RB, 2.5, mat, s0=s0, hinten=g == 2 or st == 0)
                if st == 0:
                    self.B.bogenring(P, L / 2, kz, RB, RB + .62, 0, .13, mat, n=10, innen=False, aussen=False)
                    for u in (L / 2 - RB - .62, L / 2 + RB):
                        self.leiste(P, u, u + .62, kz - .38, kz, 0, .2, mat, s0)
                self.halbsaeule(P, 0, so if g else .0, gz, .56, mat, s0)
                if k == ende[g]:
                    self.halbsaeule(P, L, so if g else .0, gz, .56, mat, s0)
                if g and st == 0:
                    self.leiste(P, 0, L, so - .3, so, 0, .3, mat, s0, ohne='lru')
                if not g and not flach:
                    self.gitter(P, L / 2, RB, -.7)
                self.gebaelk(P, L, gz, z1, 'trav' if k < 36 else 'ziegelneu', s0, schaden=0. if neu else r.choice((0, 0, .1, .25, .4)), flach=flach)
                # Umgang dahinter: Boden, Gewölbe, mittlere Mauer mit dunklen Bögen
                o0, o1 = O(k - .5, 2.5), O(k + .5, 2.5)
                i0, i1 = O(k - .5, T_AMB), O(k + .5, T_AMB)
                if g == 2 and flach:
                    self.fl(P, [(L, z0, -2.), (0, z0, -2.), (0, z1, -2.), (L, z1, -2.)], 'ziegel', s0)
                if g < 2 and not flach:
                    self.zg([(*o0, z1 - .4), (*i0, z1 - .4), (*i1, z1 - .4), (*o1, z1 - .4)], 'beton', (0, 0, -1))
                    self.zg([(*o0, z1), (*o1, z1), (*i1, z1), (*i0, z1)], 'beton', (0, 0, 1))
                    Q, L2, _, _ = self.lage(k - .5, k + .5, T_AMB)
                    self.fl(Q, [(0, z0, 0), (L2, z0, 0), (L2, z1, 0), (0, z1, 0)], 'ziegel' if g else 'trav', s0)
                    c = L2 / 2
                    n = (8, 4)[st]
                    self.N.flaeche([Q(c - 1.7, z0 + .1, .03), Q(c + 1.7, z0 + .1, .03)] + [Q(c + 1.7 * math.cos(math.pi * i / n), kz - .6 + 1.7 * math.sin(math.pi * i / n), .03) for i in range(n + 1)], 'schatten')
        # Attika: geschlossene Wand mit Pilastern, Fenstern, Konsolen
        for k in range(5, 36):
            P, L, a, b = self.lage(k - .5, k + .5, 0)
            s0 = k * 6.8
            if k % 2:
                self.fenster(P, L, 33.9, 46.2, L / 2, .85, 38.9, 41.0, 1.6, 'trav', s0)
            else:
                self.fenster(P, L, 33.9, 46.2, L / 2, .55, 34.7, 35.8, 1.6, 'trav', s0)
            self.fl(P, [(L, 33.9, -1.9), (0, 33.9, -1.9), (0, 48.5, -1.9), (L, 48.5, -1.9)], 'ziegel', s0)
            self.leiste(P, -.45, .45, 36.1, 46.2, 0, .22, 'trav', s0, ohne='uo' if st == 0 else 'uolr')
            if st == 0:
                self.leiste(P, 0, L, 35.75, 36.1, 0, .28, 'trav', s0, ohne='lr')
                for u in (.17, .5, .83):
                    self.leiste(P, u * L - .34, u * L + .34, 41.9, 42.75, 0, .72, 'trav', s0, ohne='')
                self.leiste(P, 0, L, 46.2, 47.1, 0, .25, 'trav', s0, ohne='olr')
                for u in (.12, .37, .62, .87):
                    self.leiste(P, u * L - .24, u * L + .24, 46.75, 47.4, .25, .85, 'trav', s0, ohne='o')
                k1 = r.choice((1.05, 1.05, .95, .7))
                self.leiste(P, 0, L, 47.4, 48.5, -1.9, k1, 'trav', s0)
                self.fl(P, [(0, 47.1, .25), (L, 47.1, .25), (L, 47.4, .25), (0, 47.4, .25)], 'trav', s0)
            else:
                self.leiste(P, 0, L, 47.3, 48.5, -1.9, .95, 'trav', s0, ohne='lr')
                self.fl(P, [(0, 46.2, 0), (L, 46.2, 0), (L, 47.3, 0), (0, 47.3, 0)], 'trav', s0)
        # Westende: Ziegelstufen von Valadier
        P, L, a, b = self.lage(35.5, 36.5, 0)
        self.keil(P, [(0, 33.9), (5.3, 33.9), (5.3, 38.2), (3.4, 38.4), (0, 48.4)], 1.9, 'ziegelneu')
        P, L, a, b = self.lage(36.5, 37.5, 0)
        self.keil(P, [(0, 22.35), (3.4, 22.35), (1.5, 29.), (.62, 33.0), (0, 33.0)], 2.4, 'ziegelneu')
        P, L, a, b = self.lage(37.5, 38.5, 0)
        self.keil(P, [(0, 10.5), (3.3, 10.5), (1.5, 17.), (.62, 21.5), (0, 21.5)], 2.4, 'ziegelneu')
        P, L, a, b = self.lage(38.5, 39.5, 0)
        self.keil(P, [(0, 0), (4.4, 0), (.62, 9.6), (0, 9.6)], 2.4, 'ziegelneu')
        # Querwände am Ende der Umgänge, mit Bogen
        for u, (z0, z1, so, kz) in ((38.5, GES[0]), (37.5, GES[1])):
            p, q = O(u, 2.4), O(u, T_AMB)
            Q, L = self.B.lage(p, q), math.dist(p, q)
            self.bogenwand(Q, L, z0, z1, z0 + .02, kz, 1.7, .8, 'ziegelneu', n=(8, 4)[st])
        # Osten: Sterns Strebe, eine glatte schräge Ziegelmasse
        um = [(4.5, 48.4), (3.75, 36.), (3.2, 24.), (2.55, 11.), (2.1, 0.)]
        for (ua, za), (ub, zb) in zip(um, um[1:]):
            self.schraege(ua, za, ub, zb, T_AMB)

    def schraege(self, ua, za, ub, zb, tief):
        """Stück der östlichen Strebe zwischen zwei Höhen: Stirn, schräge Kante, Rückseite"""
        V, H = [O(ub, 0), O(4.5, 0), O(4.5, 0), O(ua, 0)], [O(ub, tief), O(4.5, tief), O(4.5, tief), O(ua, tief)]
        z = (zb, zb, za, za)
        L, l, b = math.dist(V[0], V[1]), math.dist(V[3], V[2]), self.M.mats['ziegelneu']['breite']
        self.N.flaeche([(*p, h) for p, h in zip(V, z)], 'ziegelneu', uv=[(-L / b, zb / b), (0, zb / b), (0, za / b), (-l / b, za / b)])
        self.N.flaeche([(*p, h) for p, h in zip(H, z)][::-1], 'ziegelneu', uv=[(-l / b, za / b), (0, za / b), (0, zb / b), (-L / b, zb / b)])
        d = math.dist((*V[0], zb), (*V[3], za))
        self.N.flaeche([(*H[0], zb), (*V[0], zb), (*V[3], za), (*H[3], za)], 'ziegelneu', uv=[(0, 0), (tief / b, 0), (tief / b, d / b), (0, d / b)])

    def fenster(self, P, L, z0, z1, c, h, za, zb, tief, mat, s0):
        """Wand mit einem rechteckigen, dunkel hinterlegten Loch"""
        f = lambda a, b, c0, d: self.fl(P, [(a, c0, 0), (b, c0, 0), (b, d, 0), (a, d, 0)], mat, s0)
        if self.st == 1:
            f(0, L, z0, z1)
            if h > .6:  # die kleinen Luken sieht man auf die Entfernung nicht
                self.fl(P, [(c - h, za, .03), (c + h, za, .03), (c + h, zb, .03), (c - h, zb, .03)], 'schatten')
            return
        f(0, L, z0, za), f(0, L, zb, z1), f(0, c - h, za, zb), f(c + h, L, za, zb)
        t = .9
        for q in ([(c - h, za, 0), (c - h, za, -t), (c - h, zb, -t), (c - h, zb, 0)], [(c + h, za, -t), (c + h, za, 0), (c + h, zb, 0), (c + h, zb, -t)]):
            self.fl(P, q, mat, art='vz')
        self.fl(P, [(c - h, zb, 0), (c - h, zb, -t), (c + h, zb, -t), (c + h, zb, 0)], mat, art='uv')
        self.fl(P, [(c - h, za, -t), (c - h, za, 0), (c + h, za, 0), (c + h, za, -t)], mat, art='uv')
        self.fl(P, [(c - h, za, -t), (c + h, za, -t), (c + h, zb, -t), (c - h, zb, -t)], 'schatten')

    # ---------- mittlere und innere Mauer ----------
    def innen(self):
        st, r = self.st, self.r
        for k in range(38, 41):  # Stück der mittleren Mauer mit der Inschrift Pius' IX.
            P, L, a, b = self.lage(k - .5, k + .5, T_AMB)
            s0 = k * 6.3
            for g in (0, 1):
                z0, z1, so, kz = GES[g]
                self.bogenwand(P, L, z0, z1, z0 if g == 0 else 11.9, kz, 1.95, 2.2, 'ziegelneu' if k > 38 or g else 'trav', s0=s0)
                self.leiste(P, 0, L, z1 - 1.0, z1, 0, .35, 'ziegelneu' if k > 38 else 'trav', s0, ohne='lr')
                if g == 0:
                    self.gitter(P, L / 2, 1.95, -.7)
                if st == 0:
                    for u in (0, L):
                        self.leiste(P, u - .6, u + .6, z1 - 2.1, z1 - 1.0, 0, .32, 'trav', s0)
            self.fl(P, [(0, 22.35, 0), (L, 22.35, 0), (L, 24.6, 0), (0, 24.6, 0)], 'ziegelneu', s0)
            self.fl(P, [(L, 22.35, -1.2), (0, 22.35, -1.2), (0, 24.6, -1.2), (L, 24.6, -1.2)], 'ziegelneu', s0)
            self.fl(P, [(0, 24.6, 0), (L, 24.6, 0), (L, 24.6, -1.2), (0, 24.6, -1.2)], 'beton', s0, art='uv')
            if k == 40:
                self.leiste(P, L / 2 - 1.9, L / 2 + 1.9, 10.7, 14.2, 0, .16, 'tafel', 0, ohne='' if st == 0 else 'uo')
        for k in (82, 83, 84):  # hinter Sterns Strebe geht die innere Mauer geschlossen weiter
            P, L, a, b = self.lage(k - .5, k + .5, T_INN)
            self.fl(P, [(0, 0, 0), (L, 0, 0), (L, 22.35, 0), (0, 22.35, 0)], 'ziegel', k * 5.7)
            self.fl(P, [(L, 0, -.6), (0, 0, -.6), (0, 22.35, -.6), (L, 22.35, -.6)], 'ziegel', k * 5.7)
        P, L, a, b = self.lage(40.5, 41.5, T_AMB)
        self.keil(P, [(0, 0), (4.6, 0), (2.6, 9.8), (2.6, 10.5), (1.6, 17), (.5, 24.6), (0, 24.6)], 2.2, 'ziegelneu')
        for k in range(38, 82):  # innere Mauer: heutige Front im Süden
            P, L, a, b = self.lage(k - .5, k + .5, T_INN)
            s0, achse, c = k * 5.7, k in (40, 60, 80), L / 2
            frei = k > 40
            for g in (0, 1):
                z0, z1, so, kz = GES[g]
                so = z0 if g == 0 else 12.0
                ro = 2.6 if k == 60 and g == 0 else 1.62 + r.uniform(-.08, .1)
                zu = g == 1 and r.random() < .12
                if st == 1 and k > 63 and not achse:
                    self.flachbogen(P, L, z0, z1, so, kz - (.1 if g else .5), ro, 'ziegel' if g else 'trav', s0)
                    if g:
                        self.fl(P, [(L, 12., -2.), (0, 12., -2.), (0, z1, -2.), (L, z1, -2.)], 'ziegel', s0)
                    continue
                self.bogenwand(P, L, z0, z1, so, 4.0 if k == 60 and g == 0 else kz - (.1 if g else .5), ro, 2.0, r.choice(('ziegel', 'ziegel', 'beton')) if g else r.choice(('ziegel', 'trav', 'trav')), laib='trav', s0=s0, n=(8, 4)[st], hinten=st == 0 or g == 1, hn=8)
                if g and not zu and k != 60:  # im Obergeschoss sieht man von unten ins dunkle Gewölbe, manchmal den Himmel
                    if r.random() < .62 or st:
                        self.fl(P, [(c - 1.8, so, -1.95), (c + 1.8, so, -1.95), (c + 1.8, kz + 1.9, -1.95), (c - 1.8, kz + 1.9, -1.95)], 'schatten')
                        self.fl(P, [(c - 1.8, 12.4, -2.02), (c + 1.8, 12.4, -2.02), (c + 1.8, kz + 1.9, -2.02), (c - 1.8, kz + 1.9, -2.02)][::-1], 'schatten')
                elif zu:
                    self.fl(P, [(c - 1.8, so, -.5), (c + 1.8, so, -.5), (c + 1.8, kz + 1.9, -.5), (c - 1.8, kz + 1.9, -.5)], 'ziegel', s0)
                    self.fl(P, [(c - 1.8, 12.4, -2.02), (c + 1.8, 12.4, -2.02), (c + 1.8, kz + 1.9, -2.02), (c - 1.8, kz + 1.9, -2.02)][::-1], 'ziegel', s0)
                elif g == 0 and k != 60:  # nur durch das Südtor geht der Blick (und die Strecke) hinein
                    self.gitter(P, c, ro, -.6)
                    self.fl(P, [(c - 1.8, 0, -1.95), (c + 1.8, 0, -1.95), (c + 1.8, kz + 1.6, -1.95), (c - 1.8, kz + 1.6, -1.95)], 'schatten')
            tor = -.65 if k == 60 else .65 if k == 61 else 0  # am Südtor neben die Öffnung gerückt
            # Pfeiler aus Travertin, von Steinräubern angenagt: Stücke verschieden breit und tief
            if st == 0:
                z = 0.
                while z < 21.6:
                    h = min(r.uniform(1.4, 3.4), 21.9 - z)
                    b0, v = r.uniform(.62, .95), r.uniform(.18, .55)
                    if 9.3 < z + h / 2 < 11.6:
                        b0, v = b0 + .25, v + .15
                    d = r.uniform(-.12, .12)
                    if tor:
                        d, b0 = tor, .6
                    self.leiste(P, d - b0, d + b0, z, z + h, 0, v, 'trav', s0 + z, ohne='u' if z < .1 else '')
                    z += h + (0 if r.random() < .8 else r.uniform(.2, .7))
                if r.random() < .75:
                    self.leiste(P, .9, L - .9, 9.6, 10.45, 0, r.uniform(.12, .3), r.choice(('trav', 'ziegel')), s0, ohne='')
            else:
                self.leiste(P, tor - (.6 if tor else .75), tor + (.6 if tor else .75), 0, 21.8, 0, .36, 'trav', s0, ohne='u' if k < 64 else 'ulr')
            # Ziegelwand darüber mit Fenstern, an zwei Stellen abgebrochen
            hoch = 29.2 + r.uniform(-.25, .25)
            if k in (63, 64, 65) or k in (76,):
                hoch = 22.35 + r.uniform(.2, 1.2)
            elif k in (62, 66, 75, 77):
                hoch = 26 + r.uniform(-1, 1)
            v0 = -.25
            f = lambda q, m='ziegel', a='uz': self.fl(P, q, m, s0, art=a)
            if hoch > 28 and k % 2 == 0:
                self.loch(P, L, 22.35, hoch, c, .62, 24.9, 27.0, v0, 1.1, 'ziegel', s0)
            else:
                f([(0, 22.35, v0), (L, 22.35, v0), (L, hoch, v0), (0, hoch, v0)])
                f([(L, 22.35, v0 - 1.1), (0, 22.35, v0 - 1.1), (0, hoch, v0 - 1.1), (L, hoch, v0 - 1.1)])
            f([(0, 22.35, 0), (L, 22.35, 0), (L, 22.35, v0), (0, 22.35, v0)], 'beton', 'uv')
            f([(0, hoch, v0), (L, hoch, v0), (L, hoch, v0 - 1.1), (0, hoch, v0 - 1.1)], 'beton', 'uv')
            if st == 0 or k in (38, 61, 62, 63, 65, 66, 67, 74, 75, 76, 77, 78, 81):
                f([(L, hoch, v0), (L, 22.35, v0), (L, 22.35, v0 - 1.1), (L, hoch, v0 - 1.1)], 'ziegel', 'vz')
                f([(0, hoch, v0 - 1.1), (0, 22.35, v0 - 1.1), (0, 22.35, v0), (0, hoch, v0)], 'ziegel', 'vz')
            if st == 0 and k % 4 == 1 and hoch > 28:
                self.leiste(P, c - .35, c + .35, 22.35, 23.9, v0, .1, 'trav', s0)

    def loch(self, P, L, z0, z1, c, h, za, zb, v, d, mat, s0):
        """Wand der Dicke d mit durchgehendem Fenster (Himmel dahinter), von beiden Seiten"""
        if self.st == 1:
            for w, e, dr in ((v, .03, False), (v - d, 0, True)):
                for q, m in (([(0, z0, w), (L, z0, w), (L, z1, w), (0, z1, w)], mat), ([(c - h, za, w + e), (c + h, za, w + e), (c + h, zb, w + e), (c - h, zb, w + e)], 'schatten'))[:1 if dr else 2]:
                    self.fl(P, q[::-1] if dr else q, m, s0)
            return
        for w, dr in ((v, False), (v - d, True)):
            for a, b, e, g in ((0, L, z0, za), (0, L, zb, z1), (0, c - h, za, zb), (c + h, L, za, zb)):
                q = [(a, e, w), (b, e, w), (b, g, w), (a, g, w)]
                self.fl(P, q[::-1] if dr else q, mat, s0)
        q = [(c - h, za), (c + h, za), (c + h, zb), (c - h, zb)]
        for (a, e), (b, g) in zip(q, q[1:] + q[:1]):
            self.fl(P, [(a, e, v - d), (a, e, v), (b, g, v), (b, g, v - d)], mat, s0, art='uv' if e == g else 'vz')

    # ---------- Ränge ----------
    def raenge(self):
        st, r = self.st, self.r
        N = self.N
        gang = lambda k: k % 20 == 0  # Eingänge an den vier Enden der Achsen
        p = lambda u, off, z: (*O(u, off), z)
        for u, s, a, b, h in ((.5, -1, T_INN + .6, T_INN + 2., 23.), (4.5, -1, T_INN + .6, T_INN + 2., 28.2), (36.5, 1, T_INN + .6, T_INN + 2., 28.2), (8.5, -1, 7.6, 9., 33.), (33.5, 1, 7.6, 9., 33.)):
            x, y = O(u, 30.)
            self.zg([p(u, a, 12.), p(u, b, 12.), p(u, b, h), p(u, a, h)], 'ziegel', (-y * s, x * s, 0))
        joche = [(k, 1) for k in range(80)] if st == 0 else [(k, 2 if 0 < k % 20 < 19 else 1) for k in range(80) if k % 20 in (0, *range(1, 20, 2))]
        for k, br in joche:
            u0, u1 = k - .5, k - .5 + br
            mx, my = O(k, 30.)
            hoch_, tief_, ein, aus_ = (0, 0, 1), (0, 0, -1), (-mx, -my, 0), (mx, my, 0)
            quer = lambda s: (-my * s, mx * s, 0)  # in Zählrichtung der Joche (s = 1) oder dagegen
            fl = lambda q, m='beton', z=(0, 0, 1): self.zg(q, m, z)
            # Rückwand der inneren Mauer im Norden, mit zwei Fensterreihen
            if not 41 <= k <= 80 and k != 0:
                Q, L, _, _ = self.lage(u1, u0, T_INN + 2.)
                hoch = 28.4 + r.uniform(-.3, .3) if 4 < k < 37 else 23.
                self.fl(Q, [(0, 12.4, 0), (L, 12.4, 0), (L, hoch, 0), (0, hoch, 0)], 'ziegel', k * 5.6)
                self.fl(Q, [(0, hoch, 0), (L, hoch, 0), (L, hoch, -1.4), (0, hoch, -1.4)], 'beton', art='uv')
                if 4 < k < 37 and k % 2 == 0:
                    self.fl(Q, [(L / 2 - .6, 24.6, .03), (L / 2 + .6, 24.6, .03), (L / 2 + .6, 26.6, .03), (L / 2 - .6, 26.6, .03)], 'schatten')
                if 8 < k < 34:  # zweiter Absatz, näher an der Außenmauer
                    Q, L, _, _ = self.lage(u1, u0, 9.)
                    h2 = 33.8 + r.uniform(-1.2, 1.6)
                    self.fl(Q, [(0, 26., 0), (L, 26., 0), (L, h2, 0), (0, h2, 0)], r.choice(('ziegel', 'trav')), k * 6.)
                    fl([p(u0, 9., h2), p(u1, 9., h2), p(u1, 7.6, h2), p(u0, 7.6, h2)])
                    fl([p(u0, 7.6, 22.4), p(u1, 7.6, 22.4), p(u1, 7.6, h2), p(u0, 7.6, h2)], 'ziegel', aus_)
                    fl([p(u0, 16.6, 28.), p(u1, 16.6, 28.), p(u1, 9., 28.), p(u0, 9., 28.)])
            if not 41 <= k <= 80 and k != 0:  # dieselbe Mauer von außen, durch die Bögen des dritten Geschosses zu sehen
                fl([p(u0, T_INN + .6, 12.), p(u1, T_INN + .6, 12.), p(u1, T_INN + .6, hoch), p(u0, T_INN + .6, hoch)], 'ziegel', aus_)
            # obere Ränge: schräges Gewölbe von 21 m auf 14,5 m, halb eingestürzt; Rippen aus Ziegeln
            za, zb = 21.2 + r.uniform(-.6, .4), 14.8
            o0, o1 = T_INN + 2., 25.5
            decke = r.random() < .6
            if decke:
                fl([p(u0, o1, zb), p(u1, o1, zb), p(u1, o0, za), p(u0, o0, za)])
                if st == 0:
                    fl([p(u1, o1, zb - .6), p(u0, o1, zb - .6), p(u0, o0, za - .6), p(u1, o0, za - .6)], z=tief_)
                fl([p(u1, o1, zb - .6), p(u1, o1, zb), p(u0, o1, zb), p(u0, o1, zb - .6)], 'ziegel', ein)
            for s in ((-1, 1) if st == 0 else ()):  # Rippe
                e = k + .5 + s * .09
                q = [p(e, o1, 12.4), p(e, o1, zb + .15), p(e, o0, za + .15), p(e, o0, 12.4)]
                fl(q, 'ziegel', quer(s))
            if st == 0:
                fl([p(k + .59, o1, zb + .15), p(k + .59, o0, za + .15), p(k + .41, o0, za + .15), p(k + .41, o1, zb + .15)], 'beton')
                fl([p(k + .59, o1, 12.4), p(k + .59, o1, zb + .15), p(k + .41, o1, zb + .15), p(k + .41, o1, 12.4)], 'ziegel', ein)
            elif not decke:
                fl([p(u1, o1, 12.4), p(u1, o1, zb), p(u1, o0, za), p(u1, o0, 12.4)], 'ziegel', quer(1))
                fl([p(u1, o1, 12.4), p(u1, o1, zb), p(u1, o0, za), p(u1, o0, 12.4)], 'ziegel', quer(-1))
            # Laufgang auf 12,4 m und die hohe Ziegelwand darunter
            fl([p(u0, 28.6, 12.4), p(u1, 28.6, 12.4), p(u1, o0, 12.4), p(u0, o0, 12.4)])
            if 41 <= k <= 80 or k == 0:
                fl([p(u0, o0, 11.9), p(u1, o0, 11.9), p(u1, o0, 12.4), p(u0, o0, 12.4)], 'beton', aus_)
            Q, L, _, _ = self.lage(u1, u0, 28.6)
            if gang(k):
                self.bogenwand(Q, L, 0, 12.4, 0, 3.6, self.gangweite(k), .4, 'ziegel', s0=k * 5., n=(8, 4)[st], hn=8)
            else:
                self.fl(Q, [(0, 5.5, 0), (L, 5.5, 0), (L, 12.4, 0), (0, 12.4, 0)], 'ziegel', k * 5.)
                if st == 0 and k % 2:
                    self.fl(Q, [(L / 2 - .5, 8.9, .03), (L / 2 + .5, 8.9, .03), (L / 2 + .5, 10.1, .03), (L / 2 - .5, 10.1, .03)], 'schatten')
            # untere Ränge: teils glatte Schräge, teils nur noch Rippen, vorn Arkaden
            va, vb, n0, n1 = 8.6, 5.4, 28.6, 40.5
            if gang(k):
                continue
            if r.random() < .5 or 24 < k < 33:
                fl([p(u0, n1, vb), p(u1, n1, vb), p(u1, n0, va), p(u0, n0, va)])
                for e, s in ((u0, -1), (u1, 1)) if st == 0 else ():
                    fl([p(e, n1, 3.2), p(e, n1, vb), p(e, n0, va), p(e, n0, 3.2)], 'ziegel', quer(s))
            else:
                fl([p(u0, n1, 3.2), p(u1, n1, 3.2), p(u1, n0, 5.6), p(u0, n0, 5.6)], 'erde')
                for e in ((k - .1, k + .1) if st == 0 else ()):
                    fl([p(e, n1, 3.2), p(e, n1, vb), p(e, n0, va), p(e, n0, 3.2)], 'ziegel', quer(-1 if e < k else 1))
                if st == 0:
                    fl([p(k + .1, n1, vb), p(k + .1, n0, va), p(k - .1, n0, va), p(k - .1, n1, vb)])
                    fl([p(k + .1, n1, 3.2), p(k + .1, n1, vb), p(k - .1, n1, vb), p(k - .1, n1, 3.2)], 'ziegel', ein)
            Q, L, _, _ = self.lage(u1, u0, n1)
            if True:
                self.fl(Q, [(0, 1.6, 0), (L, 1.6, 0), (L, vb, 0), (0, vb, 0)], 'ziegel', k * 4.)
                n = 6 if st == 0 else 3
                N.flaeche([Q(L / 2 - 1.1, 1.8, .03), Q(L / 2 + 1.1, 1.8, .03)] + [Q(L / 2 + 1.1 * math.cos(math.pi * i / n), 3.5 + 1.1 * math.sin(math.pi * i / n), .03) for i in range(n + 1)], 'schatten')
            # Podium
            fl([p(u0, 47.6, 2.4), p(u1, 47.6, 2.4), p(u1, n1, 2.6), p(u0, n1, 2.6)], 'erde')
            Q, L, _, _ = self.lage(u1, u0, 47.6)
            h = 2.4 + (r.uniform(-.5, .7) if 1 < k % 20 < 18 + (br == 1) * 1 else 0)
            self.fl(Q, [(0, 0, 0), (L, 0, 0), (L, h, 0), (0, h, 0)], r.choice(('ziegel', 'beton')), k * 3.)
            self.fl(Q, [(0, h, 0), (L, h, 0), (L, h, -1.), (0, h, -1.)], 'beton', art='uv')
            if st == 0:
                self.fl(Q, [(L, 2.0, -1.), (0, 2.0, -1.), (0, h, -1.), (L, h, -1.)], 'ziegel', k * 3.)
                self.fl(Q, [(0, 1.8, -1.), (0, 1.8, 0), (0, h, 0), (0, h, -1.)], 'ziegel', art='vz')
                self.fl(Q, [(L, 1.8, 0), (L, 1.8, -1.), (L, h, -1.), (L, h, 0)], 'ziegel', art='vz')

    def gaenge(self):
        """Tonnengewölbe unter den Rängen, vom Süd-, Nord-, Ost- und Westeingang bis zur Arena; zur Arena hin enger, weil auch die Joche schmaler werden"""
        st, n = self.st, (8, 4)[self.st]
        for k in (0, 20, 40, 60):
            innen, aussen = O(k, 47.6), O(k, T_INN + 1.9)
            P, L = self.B.lage(innen, aussen), math.dist(innen, aussen)  # u von der Arena nach draußen, v quer dazu
            mx, my = O(k, 30.)
            ein, quer = (-mx, -my, 0), (lambda v: tuple(np.subtract(P(0, 0, v), P(0, 0, 0))))
            h0, h1, h2 = min(1.9, self.k_halb(k, 47.6) - .03), self.gangweite(k), {60: 2.6, 20: 1.9}.get(k, 1.35)
            kz1, kz2 = 3.6, 4. if k == 60 else 3.6
            ld, la = math.dist(innen, O(k, 40.5)), math.dist(innen, O(k, 28.2))  # Beginn des Gewölbes, hohe Wand
            v0, vf, va = self.k_halb(k, 40.5), self.k_halb(k, 47.6) * 1.05, min(h2, self.k_halb(k, 28.6) - .02)
            for s in (1, -1):
                self.zg([P(0, 0, s * h0), P(ld, 0, s * h1), P(ld, 2.4, s * h1), P(0, 2.4, s * h0)], 'ziegel', quer(-s))
                self.zg([P(0, 2.4, s * h0), P(ld, 2.4, s * h1), P(ld, 2.6, s * v0 * 1.05), P(0, 2.4, s * vf)], 'erde', (0, 0, 1))
                self.zg([P(0, 0, s * h0), P(0, 0, s * vf), P(0, 2.4, s * vf), P(0, 2.4, s * h0)], 'ziegel', ein)
                self.zg([P(ld, 0, s * h1), P(la, 0, s * h1), P(la, kz1, s * h1), P(ld, kz1, s * h1)], 'ziegel', quer(-s))
                self.zg([P(la, 0, s * va), P(L, 0, s * h2), P(L, kz2, s * h2), P(la, kz2, s * va)], 'ziegel', quer(-s))
                self.zg([P(ld, 0, s * h1), P(ld, 0, s * v0 * 1.05), P(ld, kz1, s * v0 * 1.05), P(ld, kz1, s * h1)], 'ziegel', ein)
            for ua, ub, ha, hb, kz in ((ld, la, h1, h1, kz1), (la, L, va, h2, kz2)):
                x = lambda h, i: (kz + h * math.sin(math.pi * i / n), h * math.cos(math.pi * i / n))
                for i in range(n):
                    self.zg([P(ua, *x(ha, i)), P(ua, *x(ha, i + 1)), P(ub, *x(hb, i + 1)), P(ub, *x(hb, i))], 'beton', tuple(np.subtract(P(0, kz, 0), P(0, *x(ha, i + .5)))))
            x, m, v0 = [(h1 * math.cos(math.pi * i / n), kz1 + h1 * math.sin(math.pi * i / n)) for i in range(n + 1)], n // 2, v0 * 1.05
            for seite in ([P(ld, kz1, v0), P(ld, 6.4, v0), P(ld, 6.4, 0)] + [P(ld, z, a) for a, z in x[:m + 1]][::-1], [P(ld, 6.4, 0), P(ld, 6.4, -v0), P(ld, kz1, -v0)] + [P(ld, z, a) for a, z in x[m:]][::-1]):
                self.zg(seite, 'ziegel', ein)
            self.zg([P(ld, 6.4, v0), P(la, 8.6, v0 * 1.2), P(la, 8.6, -v0 * 1.2), P(ld, 6.4, -v0)], 'beton', (0, 0, 1))
            for s in (1, -1):
                self.zg([P(ld, 3., s * v0), P(ld, 6.4, s * v0), P(la, 8.6, s * v0 * 1.2), P(la, 3., s * v0 * 1.2)], 'ziegel', quer(s))
            if k != 60:  # nur der Südeingang geht durch
                self.zg([P(L - 3, 0, h2), P(L - 3, 0, -h2), P(L - 3, 6., -h2), P(L - 3, 6., h2)], 'schatten', ein)

    def gangweite(self, k):
        """Halbe lichte Weite des Eingangs k unter den unteren Rängen, nie breiter als das Joch dort"""
        return min({60: 2.05, 20: 1.9}.get(k, 1.35), self.k_halb(k, 40.5) - .03)

    def k_halb(self, k, off):
        """Halbe Breite des Jochs k in der Tiefe off"""
        return math.dist(O(k - .5, off), O(k + .5, off)) / 2

    def boden(self):
        """Pflaster ringsum und innen, Arena mit Holzboden im Osten, dahinter die offenen Kellermauern"""
        N, m = self.N, (80, 40)[self.st]
        ring = lambda i, off, z=.1: (*O(i * 80 / m, off), z)
        for i in range(m):
            N.flaeche([ring(i, -3.5), ring(i + 1, -3.5), ring(i + 1, T_INN + 2), ring(i, T_INN + 2)], 'platten')
        s = 1 if self.st == 0 else 2
        for i in range(0, m, s):
            for a, b, mat in ((T_INN + 2, 47.6, 'erde'), (47.6, 51.2, 'platten')):
                N.flaeche([ring(i, a), ring(i + s, a), ring(i + s, b), ring(i, b)], mat)
            self.zg([ring(i + s, 51.2, .1), ring(i, 51.2, .1), ring(i, 51.2, -5.), ring(i + s, 51.2, -5.)], 'ziegel', (-ring(i, 60)[0], -ring(i, 60)[1], 0))
        a, b = A - 51.2, Bk - 51.2
        t = [2 * math.pi * i / m for i in range(m)]
        N.flaeche([(a * math.cos(w), b * math.sin(w), -5.) for w in t], 'erde')
        xo = a * .62  # Holzboden über dem östlichen Drittel
        w0 = math.acos(.62)
        q = [(a * math.cos(w0 - 2 * w0 * i / 12), b * math.sin(w0 - 2 * w0 * i / 12), .12) for i in range(13)]
        N.flaeche(q[::-1], 'holz')
        N.flaeche([(xo, -b * math.sin(w0), .12), (xo, b * math.sin(w0), .12), (xo, b * math.sin(w0), -.6), (xo, -b * math.sin(w0), -.6)][::-1], 'holzd')
        r = random.Random(5)
        for j in range(-4, 5) if self.st == 0 else (-2, 0, 2):  # Kellermauern: innen gerade, außen dem Oval folgend
            y0, d = j * b * .105 * 2 * (1 if abs(j) < 3 else 1.02), .45
            ns = 7 if self.st == 0 else 2
            weit = a * math.sqrt(max(.05, 1 - (y0 / b) ** 2)) * .93
            xs = [-weit + (min(xo - .5, weit) + weit) * i / ns for i in range(ns + 1)]
            krumm = lambda x: y0 * (1 - .22 * (x / a) ** 2) if abs(j) > 2 else y0
            hs = [-.5 - r.uniform(0, 1.5) for _ in xs]
            for i in range(ns):
                x0, x1, ya, yb = xs[i], xs[i + 1], krumm(xs[i]), krumm(xs[i + 1])
                N.flaeche([(x0, ya - d, -5), (x1, yb - d, -5), (x1, yb - d, hs[i + 1]), (x0, ya - d, hs[i])], 'ziegel')
                N.flaeche([(x1, yb + d, -5), (x0, ya + d, -5), (x0, ya + d, hs[i]), (x1, yb + d, hs[i + 1])], 'ziegel')
                N.flaeche([(x0, ya - d, hs[i]), (x1, yb - d, hs[i + 1]), (x1, yb + d, hs[i + 1]), (x0, ya + d, hs[i])], 'beton')
            for x, y, h, s in ((xs[0], krumm(xs[0]), hs[0], 1), (xs[-1], krumm(xs[-1]), hs[-1], -1)):
                q = [(x, y + d, -5), (x, y - d, -5), (x, y - d, h), (x, y + d, h)]
                N.flaeche(q if s > 0 else q[::-1], 'ziegel')

    def fern(self):
        """Ab etwa 400 m: 40 Seiten, Bögen als dunkle Felder"""
        st = self.st
        def ring(ks, off, z0, z1, mat, dick=0.):
            for k in ks:
                P, L, _, _ = self.lage(k - .5, k + 1.5, off)
                self.fl(P, [(0, z0, 0), (L, z0, 0), (L, z1, 0), (0, z1, 0)], mat, k * 6.8)
                self.fl(P, [(L, z0, -2.), (0, z0, -2.), (0, z1, -2.), (L, z1, -2.)], 'ziegel', k * 6.8)
                self.fl(P, [(0, z1, 0), (L, z1, 0), (L, z1, -2.), (0, z1, -2.)], 'trav', art='uv')
                yield k, P, L
        def dunkel(P, L, so, kz, h):
            for c in (.25, .75):
                self.N.flaeche([P(c * L - h, so, .04), P(c * L + h, so, .04), P(c * L + h, kz, .04), P(c * L, kz + h, .04), P(c * L - h, kz, .04)], 'schatten')
        for g, (z0, z1, so, kz) in enumerate(GES):
            for k, P, L in ring(range(5, 37, 2), 0, z0, z1, 'trav'):
                dunkel(P, L, so, kz, RB)
        for _ in ring(range(5, 35, 2), 0, 33.9, 48.5, 'trav'):
            pass
        for k, P, L in ring(range(37, 83, 2), T_INN, 0, 22.35, 'beton'):
            dunkel(P, L, 0, 4.4, 1.6), dunkel(P, L, 12, 16.5, 1.6)
        for _ in ring(range(37, 83, 2), T_INN + .3, 22.35, 29., 'ziegel'):
            pass
        for (ua, za), (ub, zb) in (((4.5, 48.4), (3.2, 24.)), ((3.2, 24.), (2.1, 0.))):
            self.schraege(ua, za, ub, zb, T_AMB)
        for u, z0, z1 in ((34.5, 33.9, 48.4), (36.5, 0, 33.)):
            P, L, _, _ = self.lage(u, u + 1, 0)
            self.keil(P, [(0, z0), (4.2, z0), (0, z1)], 2.4, 'ziegelneu')
        for k in range(0, 80, 4):  # Ränge als schräger Trichter
            for (a, za), (b, zb), m in (((T_INN + 2, 21.), (28.6, 12.4), 'beton'), ((28.6, 12.4), (28.7, 7.), 'ziegel'), ((28.7, 7.), (47.6, 2.4), 'beton')):
                self.zg([(*O(k, b), zb), (*O(k + 4, b), zb), (*O(k + 4, a), za), (*O(k, a), za)], m, (-O(k + 2)[0], -O(k + 2)[1], 40.))
        self.N.flaeche([(*O(k, 47.6), .1) for k in range(0, 80, 4)], 'erde')


def kolosseum(lib, aus):
    M = MalS('colosseum', lib, aus, name='Colosseo', atlas=(2048, 1024, 256), gross=8., orm=False)
    M.foto('trav', 'ro_travertin', 8., hell=.54, farbe=(1.38, .98, .64), schmutz=.6, var=.14, streifen=.5, patina=.2, kante=.03, dreck=(.13, .105, .08))
    M.foto('ziegel', 'ro_ziegel', 3.2, hell=.26, farbe=(1.80, 1., .48), schmutz=.5, var=.16, streifen=.35, dreck=(.10, .075, .055))
    M.foto('ziegelneu', 'ro_ziegel', 3.2, hell=.33, farbe=(1.70, 1., .52), schmutz=.35, var=.10, streifen=.3, dreck=(.13, .09, .065))
    M.foto('beton', 'coral_stone_wall', 3., hell=.29, farbe=(1.26, 1., .68), schmutz=.5, var=.16, streifen=.2, streu=True, dreck=(.10, .085, .07))
    M.foto('erde', 'rocks_ground_01', 4., hell=.27, farbe=(1.16, 1., .78), schmutz=.3, var=.14, streifen=0, streu=True)
    M.foto('platten', 'large_grey_tiles', 3., hell=.36, farbe=(1.08, 1., .88), schmutz=.4, var=.1, streifen=0)
    M.foto('holz', 'plank_flooring_03', 2.4, hell=.42, farbe=(1.12, 1., .84), schmutz=.3, var=.08, streifen=0)
    M.farbton('holzd', (.09, .05, .035), schmutz=.2)
    M.farbton('eisen', (.085, .082, .080), rau=.7, schmutz=.15, var=.1, streifen=0, kante=0)
    M.farbton('tafel', (.52, .47, .40), schmutz=.3)
    M.farbton('schatten', (.030, .024, .020), rau=.95, schmutz=0, var=0, streifen=0)
    for st in (0, 1, 2):
        K = Kolos(M, st)
        if st == 2:
            K.fern()
        else:
            K.aussen(), K.innen(), K.raenge(), K.gaenge(), K.boden()
        M.stufe(st, K.N, kaefig=(.3, .8, 2.)[st])
    W = welt(KLAT, KLON, KNORD)
    um = lambda off: [W(*O(k, off)) for k in range(0, 80, 2)]
    M.fertig(KLAT, KLON, KNORD, wikidata='Q10285', name_lokal='Colosseo', sicht=2500., grund=um(-2.), loch=[W((A - 51.2) * math.cos(t), (Bk - 51.2) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)],
             eigen=[um(-3.5)])


ALLE = {'kolosseum': kolosseum}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
