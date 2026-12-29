# Wahrzeichen Rom, sechster Teil: peterskirche (Petersdom: Fassade Madernos mit Inschrift, Uhren und 13 Standbildern, Michelangelos Kuppel, Langhaus, Freitreppe).
# Achsen: Blick vom Platz; x nach rechts (Norden), y in die Kirche hinein (Westen), z hoch; 0 = Boden der Vorhalle, der Platz liegt 5 m tiefer. Ursprung = Mitte der Fassade. Wände a -> b so, dass außen rechts liegt.
# Maße: Umriss der Karte (Fassade 115 m, Kuppel 136 m dahinter) und Foto vom Platz (11,25 Bildpunkte je Meter), Höhe 136,6 m bis zur Kreuzspitze.
# Aufruf: blender -b --factory-startup -P mark_rom6.py -- <Texturensammlung> <Ausgabeordner> [peterskirche]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bau import welt  # noqa: E402
from mark_rom2 import deckel, rechteck  # noqa: E402
from mark_rom4 import korinth, zeig  # noqa: E402
from mark_teile_sued import MalS, Teile, feld, figur_scan  # noqa: E402
from mark_venedig import SCAN  # noqa: E402

LAT, LON, NORD = 41.90224 - 8.9 / 110950, 12.457261 - 185.9 / 82857, 269.45
PZ = -5.0  # Platz vor der Treppe
W = 57.2  # halbe Breite der Fassade
ZK0, ZK1, ZG, ZA, ZB = 24.6, 27.9, 33.9, 43.3, 45.1  # Kapitell unten und oben, Hauptgesims, Attika, Brüstung
RISA = ((-W, -42.4, 0.), (-42.4, -30.6, .4), (-30.6, -15., 1.3), (-15., 15., 2.7), (15., 30.6, 1.3), (30.6, 42.4, .4), (42.4, W, 0.))  # von, bis, Vorsprung der Wand
SAEULEN = (-27.4, -16.7, -12.85, -5.3, 5.3, 12.85, 16.7, 27.4)
KX, KY = .2, 136.  # Mitte der Kuppel
TEXT = [feld(0, 100 * i + 2, 1024, 96) for i in range(3)]
UHR = (160 / 1024, 1 - 480 / 1024, 156 / 1024)
STATUEN = (-55.3, -39.4, -27.4, -16.7, -12.7, -5.5, 0., 5.5, 12.7, 16.7, 27.4, 39.4, 55.3)


class Dom(Teile):
    def kiste(self, x0, x1, z0, z1, v0, v1, mat, ohne=''):
        """Quader vor der Fassade: x, z und Abstand v nach vorn"""
        self.kasten((x0 - 1, 0), (x1 + 1, 0), 1, 1 + x1 - x0, z0, z1, v0, v1, mat, ohne=ohne)

    def tafel(self, x0, x1, z0, z1, v, mat, bogen=0, uv=None):
        """Fläche in der Fassade, oben auf Wunsch mit Rundbogen (z1 = Kämpfer)"""
        c, r = (x0 + x1) / 2, (x1 - x0) / 2
        p = [(x0, z0), (x1, z0)] + ([(c + r * math.cos(math.pi * i / bogen), z1 + r * math.sin(math.pi * i / bogen)) for i in range(bogen + 1)] if bogen else [(x1, z1), (x0, z1)])
        self.N.flaeche([(x, -v, z) for x, z in p], mat, uv=uv)

    def ringstein(self, c, z, r0, r1, v0, v1, mat, n=None):
        P = lambda u, zz, v=0.: (u, -v, zz)
        self.bogenring(P, c, z, r0, r1, v0, v1, mat, n=n, innen=False)

    def giebel_(self, c, z, b, h, v0, v1, mat, rund=False):
        """Kleiner Fenstergiebel, dreieckig oder als Segment"""
        n = (6, 2)[self.st] if rund else 2
        o = [(c + b * (2 * i / n - 1), z + h * (math.cos(math.pi * (i / n - .5)) if rund else 1 - abs(2 * i / n - 1))) for i in range(n + 1)]
        self.kiste(c - b, c + b, z - .28, z, v0, v1, mat)
        zeig(self.N, [(x, -(v1 - .25), zz) for x, zz in o], (0, -1, 0), mat)
        for (xa, za), (xb, zb) in zip(o, o[1:]):
            d = .3
            for q, hin in (([(xa, -v1, za), (xb, -v1, zb), (xb, -v1, zb + d), (xa, -v1, za + d)], (0, -1, 0)), ([(xa, -v1, za + d), (xb, -v1, zb + d), (xb, -v0, zb + d), (xa, -v0, za + d)], (0, 0, 1)), ([(xa, -v1, za), (xb, -v1, zb), (xb, -v1 + .25, zb), (xa, -v1 + .25, za)], (0, 0, -1))):
                zeig(self.N, q, hin, mat)
        if not rund:  # Stirnseiten der Schrägen
            for s in (-1, 1):
                zeig(self.N, [(c + s * b, -v1, z), (c + s * b, -v1, z + .3), (c + s * b, -v0, z + .3), (c + s * b, -v0, z)], (s, 0, 0), mat)

    def rahmen(self, c, z0, z1, b, v, mat, rund=False, fuell='glas', bogen=True, balkon=0., gross=1.):
        """Fensternische: Öffnung (Halbmaß b), Gewände, zwei Pilaster, Gebälk mit Giebel, Balkon"""
        st, n = self.st, (8, 3)[self.st]
        self.tafel(c - b, c + b, z0, z1 - (b if bogen else 0), v + .04, fuell, n if bogen else 0)
        if st == 0:
            for e in (-1, 1):
                x = c + e * (b + .22)
                self.kiste(x - .2, x + .2, z0, z1 - (b if bogen else 0), v, v + .22, mat, ohne='u')
                x = c + e * (b + .85) * gross
                self.kiste(x - .28, x + .28, z0 - .3, z1 + .35, v, v + .45, mat, ohne='')
                self.kiste(x - .36, x + .36, z1, z1 + .4, v, v + .55, mat)
            if bogen:
                self.ringstein(c, z1 - b, b, b + .4, v, v + .24, mat, n=8)
        w = b + 1.3 * gross
        self.kiste(c - w, c + w, z1 + .4, z1 + .95, v, v + .5, mat, ohne='u' if st else '')
        self.giebel_(c, z1 + 1.2, w + .15, 1.25 if rund else 1.35, v, v + .8, mat, rund)
        if balkon:
            self.kiste(c - w - .2, c + w + .2, z0 - .75, z0 - .35, v, v + balkon, mat)
            if st == 0:
                self.balustrade([(c - w, -(v + balkon - .2)), (c + w, -(v + balkon - .2))], z0 - .35, 1.15, mat, abst=.36, pf=3., d=.22)
                for x in (-w * .75, -w * .25, w * .25, w * .75):
                    self.kiste(c + x - .22, c + x + .22, z0 - 1.6, z0 - .75, v, v + balkon * .75, mat, ohne='o')
            else:
                self.kiste(c - w, c + w, z0 - .35, z0 + .7, v + balkon - .3, v + balkon - .1, mat, ohne='u')

    def pilkap(self, x0, x1, v0, v1, mat):
        """Kapitell eines Wandpfeilers: Blattkränze als kleine vorgewölbte Zungen, Eckrollen, Platte"""
        N, b, h = self.N, x1 - x0, ZK1 - ZK0
        self.kiste(x0, x1, ZK0, ZK1 - .5, v0, v1 + .1, mat, ohne='uo')
        self.kiste(x0 - .45, x1 + .45, ZK1 - .5, ZK1, v0, v1 + .75, mat)
        if self.st:
            N.flaeche([(x0, -v1 - .1, ZK0 + .8), (x1, -v1 - .1, ZK0 + .8), (x1 + .4, -v1 - .7, ZK1 - .5), (x0 - .4, -v1 - .7, ZK1 - .5)], mat)
            return
        self.kiste(x0 - .1, x1 + .1, ZK0 - .2, ZK0, v0, v1 + .2, mat)
        for k, (z, hb, vv) in enumerate(((ZK0, 1.25, .12), (ZK0 + .55, 1.6, .2))):
            n = max(3, round(b / .85)) + k
            for i in range(n):
                c, r = x0 + b * (i + .5) / n, b / n * .46
                l = [(1., 0, 0), (1.05, .1, .45), (.85, .22, .8), (.6, .5, 1.), (.25, .55, .86)]
                for (f0, d0, t0), (f1, d1, t1) in zip(l, l[1:]):
                    for s in (-1, 1):
                        q = [(c, -(v1 + vv + d0 + .1), z + hb * t0), (c + s * r * f0, -(v1 + vv + d0), z + hb * t0), (c + s * r * f1, -(v1 + vv + d1), z + hb * t1), (c, -(v1 + vv + d1 + .1), z + hb * t1)]
                        zeig(N, q, (0, -1, .1 if t1 >= t0 else -.6), mat)
        for s, x in ((-1, x0), (1, x1)):
            N.schraeg([(x + s * .5, -(v1 + .85), ZK1 - .5), (x - s * .5, -(v1 + .5), ZK1 - .5), (x - s * .3, -(v1 + .35), ZK1 - 1.3), (x + s * .35, -(v1 + .75), ZK1 - 1.2)][::s], mat)

    def pfeiler(self, x0, x1, v0, v1, mat='hell'):
        self.kiste(x0, x1, 1.3, ZK0, v0, v1, mat, ohne='uo')
        self.kiste(x0 - .3, x1 + .3, 0., .7, v0, v1 + .3, mat, ohne='u')
        self.kiste(x0 - .15, x1 + .15, .7, 1.3, v0, v1 + .15, mat, ohne='u')
        self.pilkap(x0, x1, v0, v1, mat)

    def linie(self, vor=0., von=-W, bis=W):
        """Linienzug der Fassade mit allen Vorsprüngen, von links nach rechts, um vor herausgerückt"""
        q = []
        for x0, x1, v in RISA:
            v += vor + (.7 if v < .5 else 1.75)
            q += [(x0, -v), (x1, -v)]
        for i in range(1, len(q) - 1):  # Kanten der Vorsprünge gehen mit nach außen
            pass
        return q


def fassade(B):
    N, st = B.N, B.st
    # Wandstücke: warmer Travertin; die Durchgänge an den Enden offen
    for i, (x0, x1, v) in enumerate(RISA):
        if i in (0, 6):
            c, r = (-47.5, 47.5)[i > 0], 3.45
            P = lambda u, z, w=0.: (u, -w, z)
            n = (12, 5)[st]
            bg = [(c + r * math.cos(math.pi * k / n), 11.4 + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
            rechts, links = bg[:n // 2 + 1], bg[n // 2:]
            m = bg[n // 2]
            N.flaeche([P(c + r, PZ), P(x1, PZ), P(x1, ZK1), P(m[0], ZK1)] + [P(*q) for q in rechts[::-1]], 'warm')
            N.flaeche([P(m[0], ZK1), P(x0, ZK1), P(x0, PZ), P(c - r, PZ)] + [P(*q) for q in links[::-1]], 'warm')
            t = 5.8
            l = [(c + r, PZ)] + bg + [(c - r, PZ)]
            for (xa, za), (xb, zb) in zip(l, l[1:]):
                zeig(N, [P(xa, za), P(xb, zb), P(xb, zb, -t), P(xa, za, -t)], (c - (xa + xb) / 2, 0, (11.4 - (za + zb) / 2) if za + zb > 23 else 0), 'warm')
            B.tafel(c - r, c + r, PZ, 11.4, -t + .05, 'schatten', n)
            B.ringstein(c, 11.4, r, r + .75, 0, .35, 'hell', n=n)
            for e in (-1, 1):
                x = c + e * (r + .75)
                B.kiste(x - .72, x + .72, PZ, 10.6, 0, .4, 'hell', ohne='u')
                B.kiste(x - .95, x + .95, 10.6, 11.4, 0, .65, 'hell')
            if st == 0:
                N.quader(c - r, 1.0, -.5, c + r, 2.4, 0., 'hell')
                B.balustrade([(c - r, 1.2), (c + r, 1.2)], 0., 1.1, 'hell', abst=.4, pf=3.4, d=.22)
        else:
            B.tafel(x0, x1, 0, ZK1, v, 'warm')
        nx = RISA[i + 1] if i < 6 else None
        if nx:  # Seiten der Vorsprünge
            a, b = sorted((v, nx[2]))
            zeig(N, [(x1, -a, PZ if a == 0 else 0), (x1, -b, 0), (x1, -b, ZK1), (x1, -a, ZK1)], (1 if v > nx[2] else -1, 0, 0), 'warm')
    # Wandpfeiler und Säulen
    for s in (-1, 1):
        a, b = sorted((s * W, s * (W - 3.6)))
        B.pfeiler(a, b, 0, .55), B.kiste(a, b, PZ, 0., 0, .85, 'hell', ohne='u')
        a, b = sorted((s * 36.4, s * 42.2))
        B.pfeiler(a, b, .4, 1.15)
        if st == 0:
            B.kiste(s * 39.3 - 1.75, s * 39.3 + 1.75, 1.3, ZK0, 1.15, 1.4, 'hell', ohne='uo')
        a, b = sorted((s * 43.2, s * 42.4))
    for x in SAEULEN:
        v = 1.3 if abs(x) > 15 else 2.7
        y, r = -(v + .55), 1.36
        n = (16, 8)[st]
        N.dreh([(r * 1.32, .5), (r * 1.36, .75), (r * 1.1, 1.1), (r * 1.18, 1.3), (r, 1.6), (r, 9.), (r * .87, ZK0)] if st == 0 else [(r * 1.25, .4), (r, 1.4), (r * .87, ZK0)], 'hell', n=n, mitte=(x, y), zu=False)
        N.quader(x - r * 1.4, y - r * 1.4, 0, x + r * 1.4, y + r * 1.4, .5, 'hell', ohne='u')
        korinth(B, x, y, ZK0, r * .87, ZK1 - ZK0, 'hell')
    # Gebälk mit Inschrift, Kanten folgen den Vorsprüngen
    q = B.linie()
    stufen = [(-.25, ZK1), (-.25, ZK1 + .7), (-.1, ZK1 + .72), (-.1, ZK1 + 1.6), (.15, ZK1 + 1.75), (-.15, ZK1 + 1.8), (-.15, ZK1 + 4.), (.1, ZK1 + 4.1), (.45, ZK1 + 4.6), (1.1, ZK1 + 4.9), (1.45, ZK1 + 5.7), (1.45, ZG), (-1.8, ZG + .1)]
    if st:
        stufen = [(-.2, ZK1), (-.15, ZK1 + 4.), (1.35, ZK1 + 5.), (1.4, ZG), (-1.8, ZG + .1)]
    ring = [(-W - .7, 6.)] + [(-W - .7, q[0][1])] + q[1:-1] + [(W + .7, q[-1][1]), (W + .7, 6.)]
    B.profil(ring, stufen, 'warm')
    N.flaeche([(-W, -.6, ZK1), (W, -.6, ZK1), (W, 6., ZK1), (-W, 6., ZK1)][::-1], 'warm')
    for x0, x1, v in RISA[1:6]:  # Unterseite über den Wänden
        w = v + (.7 if v < .5 else 1.75) - .25
        zeig(N, [(x0, -v, ZK1), (x0, -w, ZK1), (x1, -w, ZK1), (x1, -v, ZK1)], (0, 0, -1), 'warm')
    def schrift(x0, x1, v, f, s0, s1):
        w = v + (.7 if v < .5 else 1.75) - .15 + .03
        B.tafel(x0, x1, ZK1 + 1.85, ZK1 + 3.95, w, 'schrift', uv=[f(s0, 0), f(s1, 0), f(s1, 1), f(s0, 1)])
    schrift(-42.2, -30.5, .4, TEXT[0], 0, .43), schrift(-30.4, -15.2, 1.3, TEXT[0], .43, 1), schrift(-14.8, 14.8, 2.7, TEXT[1], 0, 1), schrift(15.2, 30.4, 1.3, TEXT[2], 0, .57), schrift(30.5, 42.2, .4, TEXT[2], .57, 1)
    # Giebel über den vier mittleren Säulen
    v = 2.7 + 1.75
    N.flaeche([(-13.6, -v + .3, ZG), (13.6, -v + .3, ZG), (0, -v + .3, 40.)], 'warm')
    for s in (-1, 1):
        for d0, d1, z0 in ((0., .55, 0.), (.55, 1.25, .55)):
            a, b = (s * 15.9, ZG + z0 * 1.05), (0., 40.05 + z0 * 1.05)
            h = .55 if z0 == 0 else .6
            zeig(N, [(a[0], -v - d1, a[1]), (0, -v - d1, b[1]), (0, -v - d1, b[1] + h), (a[0], -v - d1, a[1] + h)], (0, -1, 0), 'warm')
            zeig(N, [(a[0], -v - d1, a[1]), (0, -v - d1, b[1]), (0, -v + .3, b[1]), (a[0], -v + .3, a[1])], (0, 0, -1), 'warm')
        zeig(N, [(s * 15.9, -v - 1.25, ZG + 1.17), (0, -v - 1.25, 41.23), (0, -.3, 41.23), (s * 15.9, -.3, ZG + 1.17)], (0, 0, 1), 'hell')
        zeig(N, [(s * 15.9, -v - 1.25, ZG), (s * 15.9, -v - 1.25, ZG + 1.17), (s * 15.9, -.3, ZG + 1.17), (s * 15.9, -.3, ZG)], (s, 0, 0), 'warm')
    if st == 0:  # Wappen mit Schlüsseln und Tiara
        for (bb, hh, z, dv) in ((1.5, 2.6, 35.0, .5), (1.05, 2., 35.3, .75), (.8, 1.2, 37.6, .6), (.5, .7, 38.7, .5)):
            N.dreh([(0, z), (bb, z + hh * .3), (bb * .95, z + hh * .75), (0, z + hh)], 'warm', n=8, mitte=(0, 0), sy=dv / bb, zu=False)

    oeffnungen(B)
    attika(B)


def oeffnungen(B):
    """Portale, Mezzaninfenster, Loggien und Nischen zwischen den Säulen"""
    N, st = B.N, B.st
    for c, v, b in ((-22.05, 1.3, 2.35), (0., 2.7, 2.2), (22.05, 1.3, 2.35)):  # drei hohe Portale mit Säulen im Gewände
        B.tafel(c - b - 1.1, c + b + 1.1, 0, 10., v + .03, 'schatten')
        for e in (-1, 1):
            N.dreh([(.62, 0), (.5, .5), (.47, 8.9), (.68, 9.9)], 'grau', n=(10, 5)[st], mitte=(c + e * (b + .55), -(v + .3)), zu=False)
        B.kiste(c - b - 1.5, c + b + 1.5, 10., 10.9, v, v + .7, 'warm')
        if st == 0:
            B.tafel(c - b, c + b, 0, 4.2, v + .1, 'gitter')
    for c in (-9.1, 9.1):  # zwei Bogentüren
        B.tafel(c - 1.7, c + 1.7, 0, 5., 2.74, 'schatten', (8, 4)[st])
        B.ringstein(c, 5., 1.7, 2.15, 2.7, 2.95, 'warm', n=(8, 4)[st])
        if st == 0:
            for e in (-1, 1):
                B.kiste(c + e * 1.95 - .25, c + e * 1.95 + .25, 0, 5., 2.7, 2.95, 'warm', ohne='u')
            B.tafel(c - 1.7, c + 1.7, 0, 3.6, 2.8, 'gitter')
            B.kiste(c - 1.9, c + 1.9, 8., 10., 2.7, 2.95, 'warm')
    for c, v, b in ((-22.05, 1.3, 2.1), (-9.1, 2.7, 1.6), (9.1, 2.7, 1.6), (22.05, 1.3, 2.1)):  # dunkle Querfenster darüber
        B.kiste(c - b - .35, c + b + .35, 12.5, 15.2, v, v + .16, 'warm')
        B.tafel(c - b, c + b, 12.85, 14.85, v + .19, 'schatten')
    B.kiste(-2.3, 2.3, 12.6, 15.6, 2.7, 3., 'hell')  # Relief der Schlüsselübergabe
    B.rahmen(0., 18.7, 25.1, 1.75, 2.7, 'warm', rund=True, balkon=1.5)
    for c in (-22.05, 22.05):
        B.rahmen(c, 18.5, 25., 1.9, 1.3, 'warm', rund=True, balkon=1.5)
    for c in (-9.1, 9.1):
        B.rahmen(c, 18.5, 23.8, 1.35, 2.7, 'warm', balkon=.7, gross=.9)
    for c in (-47.5, 47.5):
        B.rahmen(c, 18.3, 24.6, 1.6, 0., 'warm', rund=True, balkon=.6)
    for c in (-33.3, 33.3):  # Blindnischen
        B.rahmen(c, 18.3, 23.9, 1.35, .4, 'warm', fuell='nische', balkon=.55)
        B.kiste(c - 1.8, c + 1.8, 12.6, 15.3, .4, .6, 'warm')
        B.rahmen(c, 2.6, 8.6, 1.3, .4, 'warm', rund=True, fuell='nische')


def attika(B):
    """Helles Obergeschoss: Lisenen mit Volutenkapitell, Fenster, Glockenstube, Brüstung, Uhren"""
    N, st = B.N, B.st
    zu = lambda v: v + (0. if v < .5 else .35)
    for i, (x0, x1, v) in enumerate(RISA):
        w = zu(v)
        B.tafel(x0, x1, ZG, ZA, w, 'hell')
        if i < 6:
            a, b = sorted((w, zu(RISA[i + 1][2])))
            zeig(N, [(x1, -a, ZG), (x1, -b, ZG), (x1, -b, ZA + .2), (x1, -a, ZA + .2)], (1 if v > RISA[i + 1][2] else -1, 0, 0), 'hell')
        q = [(x0, -w), (x1, -w)]
        B.profil(q, [(0, ZA - .4), (.3, ZA - .3), (.55, ZA), (.55, ZA + .25), (-1.8, ZA + .3)] if st == 0 else [(0, ZA - .3), (.55, ZA), (-1.8, ZA + .3)], 'hell')
        if st == 0:
            B.kiste(x0, x1, ZG, ZG + .8, w, w + .2, 'hell', ohne='u')
            if i not in (0, 6):
                B.balustrade([(x0 + .3, -w + .1), (x1 - .3, -w + .1)], ZA + .16, ZB - ZA - .16, 'hell', abst=.55, pf=9., d=.3)
        elif i not in (0, 6):
            B.tafel(x0, x1, ZA + .3, ZB, w - .1, 'gelaender', uv=[(0, 0), ((x1 - x0) / 1.5, 0), ((x1 - x0) / 1.5, 1), (0, 1)])
    for x in [*SAEULEN, -39.4, 39.4, -55.4, 55.4, -43.6, 43.6]:
        v = zu(next(v for a, b, v in RISA if a <= x <= b))
        b = 1.75 if abs(x) == 39.4 else .75 if abs(x) == 43.6 else 1.15
        if abs(x) < 6:
            continue  # vor dem Mittelteil steht der Giebel
        B.kiste(x - b, x + b, ZG, ZA - .4, v, v + .35, 'hell', ohne='uo')
        if st == 0:
            B.kiste(x - b - .1, x + b + .1, ZA - 2.6, ZA - .4, v + .2, v + .7, 'hell')
            B.kiste(x - b * .55, x + b * .55, ZA - 3.6, ZA - 2.6, v + .2, v + .5, 'hell')
    for x in STATUEN:  # Sockel der Standbilder
        v = zu(next(v for a, b, v in RISA if a <= x <= b))
        B.kiste(x - .95, x + .95, ZA + .3, ZB + .1, v - 1.5, v + .2, 'hell')
    for c in (-33.3, 33.3):
        v = zu(.4)
        B.kiste(c - 1.9, c + 1.9, 35.6, 39.5, v, v + .25, 'hell')
        B.tafel(c - 1.35, c + 1.35, 36.1, 39., v + .28, 'ocker')
    for c in (-22.05, 22.05):
        v = zu(1.3)
        B.kiste(c - 2.7, c + 2.7, 35.6, 39.6, v, v + .3, 'hell'), B.tafel(c - 2.15, c + 2.15, 36., 39.1, v + .33, 'ocker')
        B.giebel_(c, 40.6, 3.7, 1.9, v, v + .8, 'hell')
        if st == 0:
            N.flaeche([(c + 1.2 * math.cos(math.pi * i / 6), -(v + .85), 41.2 + .7 * math.sin(math.pi * i / 6)) for i in range(12)], 'schatten')
            for e in (-1, 1):
                B.kiste(c + e * 3.1 - .3, c + e * 3.1 + .3, 36., 40.3, v, v + .45, 'hell')
    for c in (-9.1, 9.1):
        v = zu(2.7)
        B.kiste(c - 2., c + 2., 36., 40., v, v + .25, 'hell'), B.tafel(c - 1.45, c + 1.45, 36.4, 39.6, v + .28, 'ocker')
    for s in (-1, 1):  # Glockenstube links, rechts dasselbe Fenster; darüber die Uhren
        c = s * 47.4
        B.kiste(c - 3., c + 3., 34.9, 42.2, 0, .35, 'hell'), B.tafel(c - 2.2, c + 2.2, 35.6, 41., .38, 'schatten')
        if st == 0:
            for e in (-1, 1):
                B.kiste(c + e * 3.5 - .4, c + e * 3.5 + .4, 34.9, 41.9, 0, .55, 'hell')
            if s < 0:
                N.dreh([(1.05, 36.6), (.95, 36.9), (.62, 38.2), (.5, 39.2), (0, 39.5)], 'glocke', n=10, mitte=(c, -.85), zu=False)
                N.flaeche([(c + 1.04 * math.cos(math.pi * i / 5), -.85 + 1.04 * math.sin(math.pi * i / 5), 36.62) for i in range(10)][::-1], 'schatten')
            else:
                for u in (-1.2, 0, 1.2):
                    B.kiste(c + u - .08, c + u + .08, 35.6, 41., .4, .5, 'hell')
        uhr(B, c)


def uhr(B, c):
    """Valadiers Uhr: Zifferblatt, wulstiger Rahmen mit Schwüngen, Tiara obenauf, zwei Engel daneben"""
    N, st = B.N, B.st
    v, z = .3, 47.9
    B.kiste(c - 6.6, c + 6.6, ZA + .3, 44.6, -1.6, .35, 'hell')
    n = (24, 12)[st]
    u, w, r = UHR
    N.flaeche([(c + 2.35 * math.cos(2 * math.pi * i / n), -(v + .25), z + 2.35 * math.sin(2 * math.pi * i / n)) for i in range(n)], 'uhr', uv=[(u + r * math.cos(2 * math.pi * i / n), w + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
    P = lambda a, zz, d=0.: (c + a, -(v + d), zz)
    for i in range(n):  # Rahmen als Wulst
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for (r0, d0), (r1, d1) in (((2.35, .25), (2.6, .55)), ((2.6, .55), (3., .5)), ((3., .5), (3.25, -.9))):
            zeig(N, [P(r0 * math.cos(a0), z + r0 * math.sin(a0), d0), P(r0 * math.cos(a1), z + r0 * math.sin(a1), d0), P(r1 * math.cos(a1), z + r1 * math.sin(a1), d1), P(r1 * math.cos(a0), z + r1 * math.sin(a0), d1)], (math.cos(a0) * (r1 - 2.8), -1, math.sin(a0) * (r1 - 2.8)), 'hell')
    N.flaeche([P(3.25 * math.cos(2 * math.pi * i / n), z + 3.25 * math.sin(2 * math.pi * i / n), -.9) for i in range(n)][::-1], 'hell')
    for s in (-1, 1):  # Rankenschwünge zu beiden Seiten
        l = [(6.2, 44.6, .5), (5.2, 45.6, .75), (4.2, 46.2, .7), (3.5, 47.4, .6), (3.2, 49., .55), (2.2, 50.6, .5), (1.2, 51.2, .4)]
        for (x0, z0, b0), (x1, z1, b1) in zip(l, l[1:]):
            q = [P(s * x0, z0 - b0, .2), P(s * x1, z1 - b1, .2), P(s * x1, z1 + b1, .2), P(s * x0, z0 + b0, .2)]
            zeig(N, q, (0, -1, 0), 'hell'), zeig(N, [(x, y + 1.1, zz) for x, y, zz in q], (0, 1, 0), 'hell')
            for g, h in ((3, 2), (0, 1)):
                zeig(N, [q[g], q[h], (q[h][0], q[h][1] + 1.1, q[h][2]), (q[g][0], q[g][1] + 1.1, q[g][2])], (s, 0, 1) if g else (-s, 0, -1), 'hell')
        for (x0, z0, b0), hin in ((l[0], (s, 0, -.3)), (l[-1], (-s, 0, .3))):  # Enden schließen
            zeig(N, [P(s * x0, z0 - b0, .2), P(s * x0, z0 + b0, .2), P(s * x0, z0 + b0, -.9), P(s * x0, z0 - b0, -.9)], hin, 'hell')
    N.dreh([(.9, 50.6), (1.15, 51.2), (1.05, 51.9), (.8, 52.7), (.35, 53.3), (.2, 53.6), (0, 53.9)], 'hell', n=(10, 5)[st], mitte=(c, -v + .4), zu=False)  # Tiara


def kuppel(B):
    """Tambour mit 16 Strebepfeilern und Doppelsäulen, gerippte Bleikuppel mit drei Reihen Gauben, Laterne, Kugel und Kreuz"""
    N, st, n = B.N, B.st, (48, 24, 16)[B.st]
    k = lambda p, mat, bahnen=16, m=None: B.kuppel(KX, KY, p, mat, bahnen=bahnen, n=m or n)
    k([(31., 44.), (31., 50.), (30.2, 50.3), (30.2, 54.4), (29.6, 55.)], 'hell'), k([(29.6, 55.), (24.2, 55.1), (24.2, 69.4)], 'hell')
    O = lambda r, w, z: (KX + r * math.cos(w), KY + r * math.sin(w), z)
    def klotz(w, b, r0, r1, z0, z1, mat, ohne=''):
        c, s = math.cos(w), math.sin(w)
        Q = lambda r, q, z: (KX + r * c - q * s, KY + r * s + q * c, z)
        N.flaeche([Q(r1, -b, z0), Q(r1, b, z0), Q(r1, b, z1), Q(r1, -b, z1)], mat)
        N.flaeche([Q(r1, b, z0), Q(r0, b, z0), Q(r0, b, z1), Q(r1, b, z1)], mat), N.flaeche([Q(r0, -b, z0), Q(r1, -b, z0), Q(r1, -b, z1), Q(r0, -b, z1)], mat)
        if 'o' not in ohne:
            N.flaeche([Q(r0, -b, z1), Q(r1, -b, z1), Q(r1, b, z1), Q(r0, b, z1)], mat)
        if 'u' not in ohne:
            N.flaeche([Q(r1, -b, z0), Q(r0, -b, z0), Q(r0, b, z0), Q(r1, b, z0)], mat)
        return Q
    for i in range(16):
        w = 2 * math.pi * (i + .5) / 16  # Rippen und Strebepfeiler
        Q = klotz(w, 1.25, 24., 27.6, 55., 69., 'hell', 'uo')
        for e in (-1, 1) if st == 0 else (0,):  # Doppelsäulen
            x, y, _ = Q(28.1, e * 1.25, 0)
            N.dreh([(.95, 55.), (.8, 55.9), (.7, 67.), (1.05, 69.)], 'hell', n=(8, 4)[st] if st < 2 else 3, mitte=(x, y), zu=False)
        klotz(w, 2.5, 24., 29.3, 69., 71.2, 'hell'), klotz(w, 2.75, 24., 29.7, 70.6, 71.25, 'hell') if st == 0 else None
        klotz(w, 1.7, 24., 27.2, 71.2, 77., 'hell', 'u')
        w = 2 * math.pi * i / 16  # Fenster dazwischen, abwechselnd mit Dreiecks- und Segmentgiebel
        c, s = math.cos(w), math.sin(w)
        F = lambda q, z, r=24.35: (KX + r * c - q * s, KY + r * s + q * c, z)
        N.flaeche([F(-1.6, 57.4), F(1.6, 57.4), F(1.6, 64.), F(-1.6, 64.)], 'fenster')
        if st == 0:
            for q0, q1, z0, z1 in ((-2.3, -1.6, 57., 64.6), (1.6, 2.3, 57., 64.6), (-2.7, 2.7, 64.6, 65.4), (-2.6, 2.6, 56.4, 57.)):
                for q, hin in (([F(q0, z0, 24.8), F(q1, z0, 24.8), F(q1, z1, 24.8), F(q0, z1, 24.8)], (c, s, 0)), ([F(q0, z1, 24.8), F(q1, z1, 24.8), F(q1, z1, 24.), F(q0, z1, 24.)], (0, 0, 1)), ([F(q0, z0, 24.8), F(q0, z1, 24.8), F(q0, z1, 24.), F(q0, z0, 24.)], (s, -c, 0)), ([F(q1, z0, 24.8), F(q1, z1, 24.8), F(q1, z1, 24.), F(q1, z0, 24.)], (-s, c, 0))):
                    zeig(N, q, hin, 'hell')
            g = [(-2.7, 65.4), (2.7, 65.4)] + ([(0, 67.)] if i % 2 else [(1.8, 66.4), (0, 66.9), (-1.8, 66.4)])
            N.flaeche([F(q, z, 24.95) for q, z in g], 'hell')
    k([(24.2, 69.), (25.2, 69.2), (25.4, 71.), (26., 71.2), (26., 71.4), (25.7, 71.5), (25.7, 76.2), (26.5, 76.6), (26.6, 77.2), (25.9, 77.4)] if st == 0 else [(24.2, 69.), (25.6, 70.5), (25.7, 76.), (26.6, 77.), (25.9, 77.4)], 'hell')
    pr = [(25.9, 77.4), (25.5, 80.5), (24.6, 84.6), (23.2, 88.6), (21.2, 92.8), (18.7, 96.8), (15.7, 100.7), (12.3, 104.4), (8.9, 107.6), (8.3, 108.2)]
    pr = pr if st == 0 else pr[::2] + pr[-1:] if st == 1 else pr[::3]
    k(pr, 'blei', 32)
    for i in range(16):  # Rippen
        w = 2 * math.pi * (i + .5) / 16
        c, s = math.cos(w), math.sin(w)
        if st == 2:
            break
        for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
            b0, b1, d = .35 + r0 * .036, .35 + r1 * .036, .55
            Q = lambda r, q, z: (KX + r * c - q * s, KY + r * s + q * c, z)
            N.schraeg([Q(r0 + d, -b0, z0), Q(r0 + d, b0, z0), Q(r1 + d, b1, z1 + d * .6), Q(r1 + d, -b1, z1 + d * .6)], 'rippe')
            if st == 0:
                N.schraeg([Q(r0 - .1, -b0, z0), Q(r0 + d, -b0, z0), Q(r1 + d, -b1, z1 + d * .6), Q(r1 - .1, -b1, z1)], 'rippe'), N.schraeg([Q(r0 + d, b0, z0), Q(r0 - .1, b0, z0), Q(r1 - .1, b1, z1), Q(r1 + d, b1, z1 + d * .6)], 'rippe')
    r_an = lambda z: next(r0 + (r1 - r0) * (z - z0) / (z1 - z0) for (r0, z0), (r1, z1) in zip(pr, pr[1:]) if z0 <= z <= z1)
    for z, b, h in ((84., 1.15, 2.4), (93.6, .9, 1.9), (101.3, .62, 1.3)) if st < 2 else ():  # drei Reihen Gauben
        for i in range(16):
            w = 2 * math.pi * i / 16
            c, s, rr = math.cos(w), math.sin(w), r_an(z) + .55
            Q = lambda q, zz, r=rr: (KX + r * c - q * s, KY + r * s + q * c, zz)
            if st == 0:
                m = [(-b * 1.5, z), (b * 1.5, z), (b * 1.5, z + h * .8), (b * .8, z + h * 1.25), (0, z + h * 1.4), (-b * .8, z + h * 1.25), (-b * 1.5, z + h * .8)]
                N.flaeche([Q(q, zz) for q, zz in m], 'rippe')
                for (q0, z0), (q1, z1) in zip(m[1:], m[2:] + m[:1]):
                    ri = r_an(min(107., z + h * 1.4)) - .3
                    zeig(N, [Q(q0, z0), Q(q1, z1), Q(q1, z1, ri), Q(q0, z0, ri)], (-s * (q0 + q1), c * (q0 + q1), .6), 'rippe')
            N.flaeche([Q(b * math.cos(2 * math.pi * j / (8 - 3 * st)), z + h * .62 + h * .45 * math.sin(2 * math.pi * j / (8 - 3 * st)), rr + .05) for j in range(8 - 3 * st)], 'schatten')
    # Laterne
    m = (32, 12, 8)[st]
    k([(8.3, 108.2), (8.9, 108.6), (9., 109.4), (8.4, 109.5), (8.4, 109.8)], 'hell', m=m), k([(8.4, 109.8), (8.4, 111.2), (8.3, 111.2)], 'gitter' if st == 0 else 'rippe', m=m), k([(8.4, 109.6), (4.4, 109.7), (4.4, 111.6), (4.2, 111.7), (4.2, 118.6)], 'hell', m=m)
    for i in range(16):
        w = 2 * math.pi * (i + .5) / 16
        if st == 2:
            break
        for e in (-.42, .42) if st == 0 else ():
            c, s = math.cos(w), math.sin(w)
            N.dreh([(.42, 111.4), (.32, 112.), (.29, 117.6), (.46, 118.6)], 'hell', n=(6, 3)[st], mitte=(KX + 5.4 * c - e * s, KY + 5.4 * s + e * c), zu=False)
        w = 2 * math.pi * i / 16
        c, s = math.cos(w), math.sin(w)
        N.flaeche([(KX + 4.27 * c - q * s, KY + 4.27 * s + q * c, z) for q, z in ((-.45, 112.4), (.45, 112.4), (.45, 117.4), (-.45, 117.4))], 'schatten')
        if st == 0:
            N.dreh([(.42, 120.4), (.5, 121.), (.25, 121.8), (.3, 122.2), (0, 123.)], 'hell', n=5, mitte=(KX + 5.5 * math.cos(w + math.pi / 16), KY + 5.5 * math.sin(w + math.pi / 16)), zu=False)
    k([(4.2, 118.6), (6., 118.7), (6.2, 119.6), (6.1, 120.4), (4.6, 120.5), (4.4, 122.4), (3.6, 122.8), (2.6, 124.6), (1.5, 127.6), (1., 129.4), (1.2, 129.6), (.9, 129.9)] if st == 0 else [(4.2, 118.6), (6.2, 119.6), (4.5, 120.5), (4.3, 122.4), (2.6, 124.6), (1., 129.6)], 'hell', m=m)
    N.dreh([(0, 129.7), (.9, 130.), (1.25, 131.), (.9, 132.), (0, 132.3)], 'gold', n=(12, 6, 4)[st], mitte=(KX, KY), zu=False)
    N.quader(KX - .13, KY - .13, 132.2, KX + .13, KY + .13, 136.6, 'gold'), N.quader(KX - 1.25, KY - .12, 134.6, KX + 1.25, KY + .12, 134.9, 'gold')


UMRISS = [(-46., 6.), (-46., 22.), (-37.2, 22.), (-37., 60.), (-50., 60.), (-50., 72.), (-53., 84.), (-53., 107.), (-62., 113.), (-70., 122.), (-77., 131.), (-78., 137.), (-74., 147.), (-64., 153.), (-53., 165.), (-53., 190.), (-30., 192.), (-18., 203.), (-10., 212.), (0., 216.), (10., 212.), (18., 203.), (30., 192.), (53., 190.), (53., 167.), (64., 154.), (74., 147.), (78., 137.), (76., 128.), (68., 121.), (58., 113.), (53., 105.), (53., 84.), (50., 72.), (50., 60.), (37., 60.), (37.2, 22.), (46., 22.), (46., 6.)]


def koerper(B):
    """Baukörper hinter der Fassade: Kolossalordnung als Wandpfeiler, Attika, Dächer, zwei Nebenkuppeln"""
    N, st = B.N, B.st
    ring = UMRISS[::-1] if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(UMRISS, UMRISS[1:] + UMRISS[:1])) < 0 else UMRISS
    offen = ring
    if st < 2:
        B.profil(offen, [(0, PZ), (0, 28.), (.5, 28.2), (.5, 31.8), (1.6, 32.9), (1.6, ZG), (0, ZG + .1), (0, ZA - .4), (.6, ZA), (.6, ZA + .4), (0, ZA + .5), (0, ZB)], 'hell', True)
    else:
        B.profil(offen, [(0, PZ), (0, 32.), (1.6, 33.), (0, ZG), (0, ZB)], 'hell', True)
    deckel(N, ring, ZB - .6, 'dach')
    if st == 0:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            L = math.dist(a, b)
            if L < 9 or min(a[1], b[1]) < 7 and max(a[1], b[1]) < 7:
                continue
            m = max(1, round(L / 11.))
            for i in range(m + 1):
                u = min(L - 1.4, max(1.4, L * i / m))
                B.kasten(a, b, u - 1.3, u + 1.3, PZ, 28., 0, .5, 'hell', ohne='uo')
            for i in range(m):
                u = L * (i + .5) / m
                P = B.lage(a, b)
                for z0, z1, b_ in ((8., 13., 1.2), (17.5, 23.5, 1.4), (36., 39.6, 1.5)):
                    B.kasten(a, b, u - b_ - .4, u + b_ + .4, z0 - .4, z1 + .5, 0, .2, 'hell'), N.flaeche([P(u - b_, z0, .23), P(u + b_, z0, .23), P(u + b_, z1, .23), P(u - b_, z1, .23)], 'fenster')
    # Rückseite der Fassade und Dach dahinter
    N.flaeche([(W, 0.1, PZ), (W, 6., PZ), (W, 6., ZA + .28), (W, 0.1, ZA + .28)], 'hell'), N.flaeche([(-W, 6., PZ), (-W, 0.1, PZ), (-W, 0.1, ZA + .28), (-W, 6., ZA + .28)], 'hell')
    N.flaeche([(W, 6., PZ), (-W, 6., PZ), (-W, 6., ZB - 1.5), (W, 6., ZB - 1.5)], 'hell')
    for x0, x1, v in RISA:
        N.flaeche([(x0, -v, ZA + .28), (x1, -v, ZA + .28), (x1, 6., ZA + .28), (x0, 6., ZA + .28)], 'dach')
    # Satteldächer des Langhauses und der Kreuzarme
    for q, f in (((14.5, 8., 14.5, 108.), None),):
        b, y0, _, y1 = q
        for s in (-1, 1):
            zeig(N, [(s * b, y0, 46.5), (s * b, y1, 46.5), (0, y1, 53.), (0, y0, 53.)], (s, 0, 2), 'ziegel'), zeig(N, [(s * b, y0, 44.4), (s * b, y1, 44.4), (s * b, y1, 46.5), (s * b, y0, 46.5)], (s, 0, 0), 'hell')
        N.flaeche([(-b, y0, 44.4), (b, y0, 44.4), (b, y0, 46.5), (0, y0, 53.), (-b, y0, 46.5)], 'hell')
    for x, y in ((-33.5, 104.), (33.5, 104.)):  # Nebenkuppeln über den Eckkapellen
        n = (24, 12, 8)[st]
        B.kuppel(x, y, [(10., 44.), (10., 47.), (8.6, 47.2), (8.6, 56.), (9.8, 56.4), (9.8, 57.6), (9., 57.8)], 'hell', bahnen=8, n=n)
        B.kuppel(x, y, [(9., 57.8), (8.6, 60.6), (7.2, 63.8), (4.9, 66.4), (2., 68.)] if st < 2 else [(9., 57.8), (7., 64.), (2., 68.)], 'blei', bahnen=12, n=n)
        B.kuppel(x, y, [(2., 68.), (1.7, 72.6), (2.2, 73.), (.4, 76.2), (.05, 78.)], 'hell', bahnen=2, n=8)
        if st == 0:
            for i in range(8):
                w = 2 * math.pi * i / 8
                c, s = math.cos(w), math.sin(w)
                N.flaeche([(x + 8.72 * c - q * s, y + 8.72 * s + q * c, z) for q, z in ((-1.2, 48.6), (1.2, 48.6), (1.2, 54.), (-1.2, 54.))], 'fenster')
                for e in (-1, 1):
                    w1 = w + math.pi / 8 + e * .1
                    N.dreh([(.6, 47.2), (.45, 55.), (.65, 56.)], 'hell', n=5, mitte=(x + 9.2 * math.cos(w1), y + 9.2 * math.sin(w1)), zu=False)


def treppe(B):
    """Dreistufig gegliederte Freitreppe vor den Portalen"""
    N, st = B.N, B.st
    n = (22, 8, 1)[st]
    v0, v1, b0, b1 = 9.5, 33., 43., 47.
    N.flaeche([(-b0, -.2, 0), (-b0, -v0, 0), (b0, -v0, 0), (b0, -.2, 0)], 'platten')
    for i in range(n):
        a, c = i / n, (i + 1) / n
        va, vc, ba, bc, za, zc = v0 + (v1 - v0) * a, v0 + (v1 - v0) * c, b0 + (b1 - b0) * a, b0 + (b1 - b0) * c, PZ * a, PZ * c
        N.flaeche([(-ba, -va, zc), (ba, -va, zc), (ba, -va, za), (-ba, -va, za)], 'stufe')
        N.flaeche([(-bc, -vc, zc), (bc, -vc, zc), (ba, -va, zc), (-ba, -va, zc)], 'stufe')
        for s in (-1, 1):
            zeig(N, [(s * ba, -va, PZ), (s * bc, -vc, PZ), (s * bc, -vc, zc), (s * ba, -va, zc)], (s, 0, 0), 'stufe')
    for s in (-1, 1):
        zeig(N, [(s * b0, -.2, PZ), (s * b0, -v0, PZ), (s * b0, -v0, 0), (s * b0, -.2, 0)], (s, 0, 0), 'stufe')
        N.quader(s * 52. - 3.2, -30. - 3.2, PZ, s * 52. + 3.2, -30. + 3.2, PZ + 1., 'hell', ohne='u'), N.quader(s * 52. - 2.1, -30. - 2.1, PZ + 1., s * 52. + 2.1, -30. + 2.1, PZ + 5., 'hell', ohne='u')


def peterskirche(lib, aus):
    M = MalS('st-peter-s-basilica', lib, aus, name='Basilica di San Pietro', gross=5., atlas=(2048, 1024, 512))
    M.foto('hell', 'white_stucco_02', 4., einfarbig=True, hell=.53, farbe=(1.07, 1., .87), schmutz=.5, var=.08, streifen=.5, kante=.02, dreck=(.19, .165, .13))
    M.foto('warm', 'white_stucco_02', 4., einfarbig=True, hell=.40, farbe=(1.22, 1., .74), schmutz=.45, var=.08, streifen=.4, kante=.02, dreck=(.16, .12, .08))
    M.foto('schrift', 'ro_petrus', 30., schmutz=.3, var=.05, streifen=.3, kante=0, bild=True, dreck=(.15, .12, .08))
    M.foto('uhr', 'ro_petrus', 30., schmutz=.2, var=.04, streifen=.2, kante=0, bild=True)
    M.foto('grau', 'assuan_granit', 3., einfarbig=True, hell=.24, farbe=(1., 1., 1.), schmutz=.4, var=.1, streifen=.3, kante=0)
    M.foto('blei', 've_blei', 5., einfarbig=True, hell=.33, farbe=(.93, 1., 1.05), schmutz=.4, var=.16, streifen=.5, kante=0, dreck=(.16, .13, .10))
    M.foto('rippe', 've_blei', 4., einfarbig=True, hell=.40, farbe=(.97, 1., 1.), schmutz=.5, var=.14, streifen=.6, kante=0, dreck=(.17, .13, .09))
    M.foto('ziegel', 'clay_roof_tiles_03', 2.6, einfarbig=True, hell=.20, farbe=(1.4, 1., .74), schmutz=.5, var=.2, streifen=.2)
    M.foto('dach', 'large_grey_tiles', 4., hell=.27, farbe=(1.1, 1., .88), schmutz=.5, var=.15, streifen=0)
    M.foto('platten', 'large_grey_tiles', 3., hell=.38, farbe=(1.05, 1., .92), schmutz=.4, var=.1, streifen=0)
    M.foto('stufe', 'white_stucco_02', 4., einfarbig=True, hell=.47, farbe=(1.05, 1., .90), schmutz=.5, var=.1, streifen=.1, kante=.02)
    M.foto('figur', 'white_stucco_02', 2.6, einfarbig=True, nk=.2, hell=.42, farbe=(1.07, 1., .88), schmutz=.8, var=.1, streifen=.6, kante=.01, dreck=(.13, .11, .09))
    M.foto('gitter', 'Metal046B', 1.2, einfarbig=True, hell=.05, schmutz=.1, streifen=0, kante=0, gitter=(3, .16, .03, .06))
    M.foto('gelaender', 'white_stucco_02', 1.5, hell=.50, farbe=(1.08, 1., .87), schmutz=.4, var=.1, streifen=.2, kante=0, gitter=(3, .34, .13, .13))
    M.farbton('schatten', (.030, .025, .021), rau=.95, schmutz=0, var=0, streifen=0)
    M.farbton('nische', (.24, .165, .10), rau=.9, schmutz=.4, var=.1, streifen=.3)
    M.farbton('ocker', (.40, .29, .14), rau=.9, schmutz=.3, var=.1, streifen=.2)
    M.farbton('glas', (.20, .24, .30), rau=.25, schmutz=.2, var=.15, streifen=.1, kante=0)
    M.farbton('fenster', (.06, .07, .085), rau=.3, schmutz=.2, var=.1, streifen=.1, kante=0)
    M.farbton('glocke', (.045, .06, .05), rau=.5, schmutz=.3)
    M.farbton('gold', (.62, .40, .11), rau=.35, schmutz=.3, var=.08, streifen=.1, kante=0)
    M.winkel = 50.
    for st in (0, 1, 2):
        B = Dom(M, 'peter%d' % st, st)
        N = B.N
        if st == 2:
            N.flaeche([(-W, 0, PZ), (W, 0, PZ), (W, 0, ZB), (-W, 0, ZB)], 'hell'), N.flaeche([(-W, -1., 0), (W, -1., 0), (W, -1., ZG), (-W, -1., ZG)], 'warm')
            for x in SAEULEN:
                N.dreh([(1.4, 0), (1.3, ZK1)], 'hell', n=4, mitte=(x, -2.4), zu=False)
            for x0, x1, v in RISA[1:6]:
                B.kiste(x0, x1, ZK1, ZG, 0, v + 2.2, 'warm')
            N.flaeche([(-15.5, -5., ZG), (15.5, -5., ZG), (0, -5., 41.2)], 'warm')
        else:
            fassade(B)
            lager = {}
            for i, x in enumerate(STATUEN):  # Christus mit Kreuz in der Mitte, Johannes der Täufer und elf Apostel
                v = next(v for a, b, v in RISA if a <= x <= b)
                wer, g = ('alter', 'prophet', 'dame')[(0, 1, 2, 0, 1, 1, 0, 2, 0, 1, 0, 2, 1)[i]], (390, 50)[st]
                if not getattr(M, 'probe', False) and wer not in lager:
                    lager[wer] = figur_scan(M, SCAN[wer][0], g, **SCAN[wer][1])
                y = -(v + (0. if v < .5 else .35) - .65)
                B.standbild(lager.get(wer), x, y, ZB + .1, 5.7, (-8, 12, 5, -14, 9, 6, 0, -9, 12, -6, 10, -12, 4)[i], 'figur')
                if i in (6, 7, 3, 9):
                    N.quader(x + .95, y - .75, ZB + .8, x + 1.12, y - .58, ZB + 7.4, 'figur')
                    if i == 6:
                        N.quader(x + .1, y - .75, ZB + 6., x + 1.95, y - .58, ZB + 6.2, 'figur')
            for i, x in enumerate((-51.9, -42.9, 42.9, 51.9)):  # Engel, die neben den Uhren lehnen
                e = 1 if x < (-47.4 if x < 0 else 47.4) else -1
                B.standbild(lager.get('dame'), x, -.75, 44.55, 3.3, e * 38., 'figur')
            for e in (-1, 1):  # Petrus und Paulus neben der Treppe
                B.standbild(lager.get('alter' if e < 0 else 'prophet'), e * 52., -30., PZ + 5., 5.5, 0., 'figur')
        koerper(B), kuppel(B), treppe(B)
        M.stufe(st, N, kaefig=(.3, .8, 3.)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, wikidata='Q12512', name_lokal='Basilica di San Pietro', sicht=6000., grund=[w(*p) for p in [(-W - .5, 0), (-b_, -33.) if False else (-47.5, -33.5), (47.5, -33.5), (W + .5, 0), *UMRISS[::-1]]])


ALLE = {'peterskirche': peterskirche}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
