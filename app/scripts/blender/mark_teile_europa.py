# Bauteile für die Wahrzeichen der Region europa: gotische Fenster, Wimperge, Fialen, Strebepfeiler und Strebebögen, durchbrochene Helme und Brüstungen, Krabben.
# Feinzeichnung kommt aus den eigenen Kacheln eu_fenster, eu_blende, eu_schar (mark_kacheln_europa.py): deshalb haben diese Flächen eigene Kachel-Koordinaten.
# Alle Wände wie in typ_kirchen.Bau: von a nach b, außen rechts der Laufrichtung; u entlang, z hoch, v nach außen.
import math
import re

from typ_kirchen import Bau

TAU = 2 * math.pi


def bogenlinie(w, steil=.87, n=4):
    """Halber Spitzbogen über halber Breite w vom Ansatz links bis zum Scheitel: [(x von der Mitte, Höhe über dem Ansatz), ...]"""
    st = steil * 2 * w
    r = (w * w + st * st) / (2 * w)
    a1 = math.asin(min(1., st / r))
    return [(-w + r - r * math.cos(a1 * k / n), r * math.sin(a1 * k / n)) for k in range(n + 1)]


class Gotik(Bau):
    """st: 0 nah, 1 mittel, 2 fern. Werkstoffe: quader, stein (glatt), blende (Blendmaßwerk), fenster, krabbe / bruestung / helm (durchbrochen), dach"""
    bg = 4  # Bogenpunkte je Seite

    def q(self, pts, mat, uv=None, **kw):
        self.N.flaeche(pts, mat, uv=uv, **kw)

    def urbild(self):
        """Zusatznetz, aus dem diese Stufe neben Stufe 0 gebacken wird (glatte Scheiben vor tiefen Nischen)"""
        d = self.M.__dict__.setdefault('urnetze', {})
        return d.setdefault(self.st, None) or d.update({self.st: self.M.netz('ur%d' % self.st)}) or d[self.st]

    # ---------- Flächen mit Blendmaßwerk ----------
    def blende(self, P, u0, u1, z0, z1, v=0., einheit=2.2, kopf=True, v1=None):
        """Feld aus Rundstäben, oben zweibahnige Köpfe mit kleinen Giebeln. einheit: Breite einer Einheit in Metern. v1: Tiefe am rechten Rand (schräge Fläche)"""
        b = u1 - u0
        n = max(.5, round(b / einheit * 2) / 2)
        ua, ub, vr = 0., n * .5, v if v1 is None else v1
        zk = z1 - min((z1 - z0) * .55, 1.6 * b / n) if kopf and self.st == 0 else z1
        if zk > z0 + .01:
            self.q([P(u0, z0, v), P(u1, z0, vr), P(u1, zk, vr), P(u0, zk, v)], 'blende', [(ua, .01), (ub, .01), (ub, .24), (ua, .24)])
        if zk < z1 - .01:
            self.q([P(u0, zk, v), P(u1, zk, vr), P(u1, z1, vr), P(u0, z1, v)], 'blende', [(ua, .252), (ub, .252), (ub, .648), (ua, .648)])

    def fries(self, P, u0, u1, z0, z1, v=0.):
        """Band aus Vierpässen im Quadrat"""
        n = max(1, round((u1 - u0) / (z1 - z0))) / 6
        self.q([P(u0, z0, v), P(u1, z0, v), P(u1, z1, v), P(u0, z1, v)], 'blende', [(.5, .652), (.5 + n, .652), (.5 + n, .816), (.5, .816)])

    # ---------- Fenster ----------
    def loch(self, u, z, b, h, **kw):
        """Öffnung für wand(): nur das Loch, Laibung und Füllung macht fenster()"""
        return dict(u=u, z=z, b=b, h=h, bogen='spitz', fuell=None, tief=0., fein=self.bg if self.st == 0 else 2, **kw)

    def fenster(self, P, u, z, b, h, bi=None, tief=1.0, mat='fenster', bahnen=4, sohle=.5, lai='blende', teil=None):
        """Maßwerkfenster in der Öffnung b x h (bis zum Bogenansatz): abgeschrägte, profilierte Laibung bis zur Glasfläche der Breite bi. teil: Höhe eines Steinbands (Triforium)"""
        n = self.bg if self.st == 0 else 2
        w, wi = b / 2, (bi or b * .72) / 2
        aus = [(-w, z)] + [(x, z + h + y) for x, y in bogenlinie(w, n=n)]
        inn = [(-wi, z + sohle)] + [(x, z + h + y) for x, y in bogenlinie(wi, n=n)]
        f = lambda l, v: [P(u + x, y, v) for x, y in l] + [P(u - x, y, v) for x, y in l[-2::-1]]
        A, I = f(aus, 0.), f(inn, -tief)
        l = 0.
        for i in range(len(A) - 1):  # Laibung: Rundstäbe laufen den Bogen entlang
            d = math.dist(A[i], A[i + 1]) / 9.
            self.q([A[i + 1], A[i], I[i], I[i + 1]], lai, [(.5, .02 + min(.2, d)), (.5, .02), (0, .02), (0, .02 + min(.2, d))])
        self.q([A[0], A[-1], I[-1], I[0]], 'stein')  # Sohlbank
        zs, k = z + h, max(1, round((h - sohle) / (2.2 * wi * 1.1 / (bahnen / 4.)))) if self.st < 2 else 1
        fu = bahnen / 4.
        for i in range(k):
            z0, z1 = z + sohle + (h - sohle) * i / k, z + sohle + (h - sohle) * (i + 1) / k
            self.q([P(u - wi, z0, -tief), P(u + wi, z0, -tief), P(u + wi, z1, -tief), P(u - wi, z1, -tief)], mat, [(0, .001), (fu, .001), (fu, .498), (0, .498)])
        kopf = [(x, zs + y) for x, y in bogenlinie(wi, n=n)]
        pk = [(-wi, zs)] + kopf[1:] + [(-x, y) for x, y in kopf[-2:0:-1]] + [(wi, zs)]
        pk = pk[::-1]
        if bahnen == 4:
            uv = lambda x, y: (.5 + x / (2 * wi), .502 + (y - zs) / (2 * wi) / 1.8)
        else:  # zwei Bahnen: die linke Hälfte des Kopfs, etwas gestreckt
            uv = lambda x, y: (.25 + x / (4 * wi), .502 + (y - zs) / (2 * wi) * .5 / 1.8)
        self.q([P(u + x, y, -tief) for x, y in pk], mat, [uv(x, y) for x, y in pk])
        if teil and self.st < 2:  # Steinband zwischen Triforium und Obergaden
            t0, t1 = teil
            self.q([P(u - wi, t0, -tief + .12), P(u + wi, t0, -tief + .12), P(u + wi, t1, -tief + .12), P(u - wi, t1, -tief + .12)], 'blende', [(.5, .652), (.5 + 1 / 6 * max(2, round(2 * wi / (t1 - t0))), .652), (.5 + 1 / 6 * max(2, round(2 * wi / (t1 - t0))), .816), (.5, .816)])
            self.q([P(u - wi, t1, -tief + .12), P(u + wi, t1, -tief + .12), P(u + wi, t1 + .1, -tief), P(u - wi, t1 + .1, -tief)], 'stein')

    # ---------- Wimperg: Ziergiebel über einem Bogen ----------
    def wimperg(self, P, u, wi, zs, w, z0, z1, v=.45, frei=None, blume=1.3, hinten=True, einfach=False):
        """Bogen mit halber Öffnung wi, Ansatz zs; Giebel mit halber Breite w von z0 bis z1. frei: ab dieser Höhe steht er vor dem Himmel (Rückseite)"""
        if self.st == 2 or einfach:
            zu = max(z0, zs + wi * 1.5)
            x = w * (z1 - zu) / (z1 - z0)
            for s in (1, -1) if hinten else (1,):
                self.q([P(u - x * s, zu, v * .5), P(u + x * s, zu, v * .5), P(u, z1, v * .5)], 'blende', [(.02, .66), (.48, .66), (.25, .98)])
            return
        n = 3 if self.st == 0 else 2
        li = [(x, zs + y) for x, y in bogenlinie(wi, n=n)]
        uv = lambda x, z: (.25 + x / (2 * w) * .5, .652 + .345 * (z - z0) / (z1 - z0))
        i0 = [p for p in li if p[1] >= z0 - .01] or li[-1:]
        rand = lambda z: w * (z1 - z) / (z1 - z0)
        xs = i0[0]
        li2 = [(-min(rand(xs[1]), 9e9), xs[1])] if xs[1] > z0 + .01 else [(-w, z0)]
        poly = li2 + i0 + [(0, z1)]
        self.q([P(u + x, z, v) for x, z in poly], 'blende', [uv(x, z) for x, z in poly])
        self.q([P(u - x, z, v) for x, z in poly[::-1]], 'blende', [uv(-x, z) for x, z in poly[::-1]])
        for (xa, za), (xb, zb) in zip(i0, i0[1:]) if self.st == 0 else ():  # Unterseite des Bogens
            self.q([P(u + xa, za, v), P(u + xa, za, 0), P(u + xb, zb, 0), P(u + xb, zb, v)], 'stein')
            self.q([P(u - xb, zb, v), P(u - xb, zb, 0), P(u - xa, za, 0), P(u - xa, za, v)], 'stein')
        xa, za = li2[0]
        d = v * .5
        for s in (-1, 1):  # Schrägen mit Dicke, Rückseite, Krabben
            q = [P(u + s * xa, za, v), P(u, z1, v), P(u, z1, v - d if hinten else 0), P(u + s * xa, za, v - d if hinten else 0)]
            self.q(q if s > 0 else q[::-1], 'stein')
            if self.st == 0:
                l = math.hypot(xa, z1 - za)
                self.krabben(P(u + s * xa, za, v - d * .5), P(u, z1, v - d * .5), (s * -1. * (z1 - za) / l, abs(xa) / l), P, max(3, round(l / .95)), .42 * min(1.4, l / 6))
        if hinten:
            zf = max(frei or 0, za, i0[-1][1] + .05)
            x = rand(zf) if zf > za else -xa
            self.q([P(u + x, zf, v - d), P(u - x, zf, v - d), P(u, z1, v - d)], 'blende', [(.0, .66), (.5, .66), (.25, .99)])
        if blume:
            self.kreuzblume(P(u, z1, v - d * .5), blume)

    def krabben(self, a, b, quer, P, n, hoch):
        """Blattreihe auf einer Kante a -> b: ein Streifen, dessen Lücken die Seite ausstanzt. quer: Richtung (u, z) nach außen"""
        o, dx, dz = P(0, 0, 0), P(1, 0, 0), P(0, 1, 0)
        e = [quer[0] * (dx[i] - o[i]) + quer[1] * (dz[i] - o[i]) for i in range(3)]
        k = lambda p, h: tuple(p[i] + e[i] * h for i in range(3))
        self.q([k(a, -.05), k(b, -.05), k(b, hoch), k(a, hoch)], 'krabbe', [(0, .3), (n, .3), (n, .7), (0, .7)])

    def kreuzblume(self, p, h, n=4):
        """Kreuzblume: schlanker Schaft, ausladender Blattkranz, Knospe"""
        x, y, z = p
        if h > 2.6 and self.st < 2:  # große Kreuzblume mit vier Blättern
            self.N.dreh([(h * .09, z - h * .3), (h * .06, z + h * .3), (h * .11, z + h * .72), (0., z + h)], 'stein', n=5, mitte=(x, y), zu=False)
            self.blattkreuz(x, y, z + h * .22, h * .30, h * .36, h * .07)
        elif self.st == 0 and h < 1.3:  # auf kleinen Fialen: Knospe genügt, an Dom und Prager Veitsdom stehen Hunderte davon
            self.N.dreh([(h * .08, z - h * .2), (h * .33, z + h * .5), (0., z + h)], 'stein', n=n, mitte=(x, y), zu=False)
        elif self.st == 0:
            self.N.dreh([(h * .07, z - h * .3), (h * .09, z + h * .3), (h * .34, z + h * .52), (h * .10, z + h * .66), (0., z + h)], 'stein', n=n, mitte=(x, y), zu=False)
        elif self.st == 1 and h > 1.7:
            self.N.dreh([(h * .08, z - h * .2), (h * .30, z + h * .5), (0., z + h)], 'stein', n=3, mitte=(x, y), zu=False)

    def blattkreuz(self, x, y, z, r, h, b=.5):
        """Vier ausladende, aufgebogene Blätter: Kranz einer großen Kreuzblume"""
        pr = [(.1, z), (r * .55, z + h * .05), (r, z + h * .42), (r * .96, z + h), (r * .70, z + h * .72), (.1, z + h * .62)] if self.st == 0 else [(.1, z), (r, z + h * .4), (r * .9, z + h), (.1, z + h * .6)]
        for k in range(4):
            dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]
            p = lambda t, q, zz: (x + dx * t - dy * q, y + dy * t + dx * q, zz)
            self.q([p(t, -b, zz) for t, zz in pr], 'stein')
            self.q([p(t, b, zz) for t, zz in pr[::-1]], 'stein')
            for (t0, z0), (t1, z1) in zip(pr, pr[1:]):
                self.q([p(t0, b, z0), p(t0, -b, z0), p(t1, -b, z1), p(t1, b, z1)][::-1], 'stein')

    # ---------- Fialen ----------
    def fiale(self, x, y, z0, b, h, ax=(1., 0.), schaft=.42, blume=True, grob=0, unten=False):
        """Türmchen: vierseitiger Schaft mit Blendgiebeln, steile Spitze mit Krabben, Knospe. b: Breite, h: ganze Höhe, ax: Richtung einer Seite, grob: ab dieser Stufe nur noch die Spitze"""
        if self.st > 1 and h < 7:
            return
        r, zs = b / 2, z0 + h * schaft
        ex, ey = ax, (-ax[1], ax[0])
        p = lambda i, j, z: (x + ex[0] * i + ey[0] * j, y + ex[1] * i + ey[1] * j, z)
        if self.st and b < 1.7:  # kleine Fialen: nur noch ein Stachel
            for (i, j), (k, l) in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((r, r), (-r, r)), ((-r, r), (-r, -r))):
                self.q([p(i, j, z0), p(k, l, z0), p(0, 0, z0 + h)], 'stein')
            return
        e = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        gi = b * .95 if self.st == 0 else 0.  # kleine Giebel am Fuß der Spitze
        for k in range(4):
            (ia, ja), (ib, jb) = e[k], e[(k + 1) % 4]
            a, c = (ia * r, ja * r), (ib * r, jb * r)
            if self.st == 0:
                m = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2)
                self.q([p(*a, z0), p(*c, z0), p(*c, zs), p(*m, zs + gi), p(*a, zs)], 'blende', [(0, .03), (.5, .03), (.5, .50), (.25, .648), (0, .50)])
            else:
                self.q([p(*a, z0), p(*c, z0), p(*c, zs), p(*a, zs)], 'blende', [(0, .05), (.5, .05), (.5, .64), (0, .64)])
            t = 1.08 if self.st == 0 else 1.12
            self.q([p(a[0] * t, a[1] * t, zs - .02), p(c[0] * t, c[1] * t, zs - .02), p(0, 0, z0 + h)], 'stein')
        if self.st == 0:
            n, w = max(4, round(h * (1 - schaft) / .8)), min(.34, b * .24)
            for s in (-1, 1):  # Krabben: eine Fläche durch jede Diagonale, steht rundum über die Spitze hinaus
                d = r * 1.08 + w
                self.q([p(-d, -s * d, zs + gi * .4), p(d, s * d, zs + gi * .4), p(w * .62, s * w * .62, z0 + h * .985), p(-w * .62, -s * w * .62, z0 + h * .985)], 'krabbe', [(0, .3), (0, .7), (n, .7), (n, .3)])
        if blume and b > .7:
            self.kreuzblume(p(0, 0, z0 + h), min(1.7, b * .95))

    # ---------- Strebewerk ----------
    def pfeiler(self, x, y, d, z0, z1, b, t0, t1, einheit=2., dach=0., kopf=True, hinten=True, seiten=True, deckel=True, glatt=False):
        """Freier oder angelehnter Strebepfeiler: Mitte der Achse (x, y), d nach außen, Breite b, von t0 bis t1 entlang d. dach: Anstieg der Abdeckung nach innen"""
        q = (-d[1], d[0])
        P = lambda s, t, z: (x + q[0] * s + d[0] * t, y + q[1] * s + d[1] * t, z)
        k = b / 2
        # Seiten in Laufrichtung gegen den Uhrzeigersinn, außen rechts
        for (sa, ta), (sb, tb), art in (((-k, t1), (k, t1), 'v'), ((k, t1), (k, t0), 's'), ((k, t0), (-k, t0), 'h'), ((-k, t0), (-k, t1), 's')):
            if art == 'h' and not hinten or art == 's' and not seiten:
                continue
            A, C = P(sa, ta, 0), P(sb, tb, 0)
            l = math.dist(A, C)
            F = lambda u, z, v=0.: (A[0] + (C[0] - A[0]) * u / l, A[1] + (C[1] - A[1]) * u / l, z)
            if glatt:  # schlichtes Mauerwerk
                self.q([F(0, z0), F(l, z0), F(l, z1), F(0, z1)], 'quader', plan=self.M.plan((C[1] - A[1], A[0] - C[0], 0.)))
            else:
                self.blende(F, 0, l, z0, z1, 0., einheit, kopf)
            if art == 's' and dach:
                o = [P(sa, ta, z1), P(sb, tb, z1), P(sa, ta, z1 + dach) if ta < tb else P(sb, tb, z1 + dach)]
                self.q(o, 'stein')
        if deckel:
            self.q([P(-k, t1, z1), P(k, t1, z1), P(k, t0, z1 + dach), P(-k, t0, z1 + dach)], 'stein')
        return P

    def strebebogen(self, x, y, d, ta, za, ti, zi, b=.62, hoch=1.5, steig=None):
        """Strebebogen vom Pfeiler (Abstand ta, Bogenfuß za) zur Wand (Abstand ti, Scheitel zi); Unterseite Viertelbogen, Oberseite gerade mit Krabben"""
        if self.st == 2:
            return
        q, n = (-d[1], d[0]), 4 if self.st == 0 else 1
        P = lambda s, t, z: (x + q[0] * s + d[0] * t, y + q[1] * s + d[1] * t, z)
        un = [(ta + (ti - ta) * (1 - math.cos(math.pi / 2 * i / n)), za + (zi - za) * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)] if self.st == 0 else [(ta, za), (ti, zi)]
        oa, oi = za + (zi - za) * .42 + hoch, zi + hoch
        k = b / 2
        seite = un + [(ti, oi), (ta, oa)]
        self.q([P(k, t, z) for t, z in seite], 'stein')
        self.q([P(-k, t, z) for t, z in seite[::-1]], 'stein')
        self.q([P(-k, ta, oa), P(k, ta, oa), P(k, ti, oi), P(-k, ti, oi)], 'stein')
        for (t0, z0), (t1, z1) in zip(un, un[1:]) if self.st == 0 else ():
            self.q([P(-k, t1, z1), P(k, t1, z1), P(k, t0, z0), P(-k, t0, z0)], 'stein')
        if self.st == 0:
            l = math.hypot(ti - ta, oi - oa)
            n = max(3, round(l / 1.1))
            self.q([P(0, ta, oa - .05), P(0, ti, oi - .05), P(0, ti, oi + .42), P(0, ta, oa + .42)], 'krabbe', [(0, .3), (n, .3), (n, .7), (0, .7)])

    def bruestung(self, ring, z, h=1.5, v=.15, zu=False, mat='bruestung'):
        """Durchbrochene Brüstung an einem Linienzug; je Feld ein Kreis"""
        if self.st == 2:
            return
        n = len(ring)
        for i in range(n if zu else n - 1):
            a, b = ring[i], ring[(i + 1) % n]
            l = math.dist(a, b)
            P, k = self.lage(a, b), max(1, round(l / h / .8))
            self.q([P(0, z, v), P(l, z, v), P(l, z + h, v), P(0, z + h, v)], mat, [(0, 0), (k, 0), (k, 1), (0, 1)])


def stoffe_gotik(M, stein, dunkel=(.05, .045, .038), dach=None, **eigen):
    """stein: dict mit hell, farbe, schmutz ... für alle Steinflächen"""
    M.foto('quader', 'eu_quader', 4.8, einfarbig=True, **stein)
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, **stein)
    M.foto('blende', 'eu_blende', 2.4, einfarbig=True, nk=1.15, **stein)
    M.foto('fenster', 'eu_fenster', 4.5, hell=eigen.get('fenster', .075), farbe=eigen.get('fensterton', (1.08, 1., .92)), schmutz=.25, var=.12, streifen=.2, kante=0, rau=.75)
    for n, g in (('krabbe', (3, 1., .52, 0.)), ('bruestung', (4, 1., .19, .13)), ('helm', (4, 1., .23, .12))):
        M.foto(n, 'eu_glatt', 4.8, einfarbig=True, gitter=g, dichte=.5, **{**stein, 'hell': stein['hell'] * eigen.get('gitterhell', .8), 'kante': 0})


def wandlage(c, d, w):
    """Endpunkte a, b einer Wand der halben Länge w um den Mittelpunkt c mit Außenrichtung d"""
    r = (-d[1], d[0])
    return (c[0] - r[0] * w, c[1] - r[1] * w), (c[0] + r[0] * w, c[1] + r[1] * w)


def fensterwand(B, a, b, z0, z1, fen, mat='quader', sockel=False, fern=True):
    """Wand mit Maßwerkfenstern. fen: [dict(u, z, b, h, bi, tief, bahnen, teil, wimp=dict für wimperg() oder None), ...]"""
    P = B.lage(a, b)
    offen = lambda f: B.st == 0 or B.st == 1 and f.get('gross')  # Stufe 1: nur große Fenster als echte Nische
    plan = B.M.plan((b[1] - a[1], a[0] - b[0], 0.))
    B.N.wand(a, b, z0, z1, mat, [B.loch(f['u'], f['z'], f['b'], f['h']) for f in fen if offen(f)], plan=plan)
    for f in fen:
        g = {k: v for k, v in f.items() if k not in ('wimp', 'feld', 'gross')}
        if offen(f):
            B.fenster(P, **g)
        elif fern:
            w, zs, k = f['b'] * .42, f['z'] + f['h'], f.get('bahnen', 4) / 4
            for netz, v in ((B.N, .05), (B.urbild(), .03)):  # das Urbild bekommt dieselbe Scheibe: sonst fände der Backstrahl dort die tiefe Nische nicht
                B.N, haupt = netz, B.N
                B.q([P(f['u'] - w, f['z'], v), P(f['u'] + w, f['z'], v), P(f['u'] + w, zs, v), P(f['u'] - w, zs, v)], 'fenster', [(0, .01), (k, .01), (k, .49), (0, .49)])
                B.q([P(f['u'] - w, zs, v), P(f['u'] + w, zs, v), P(f['u'] + w * .62, zs + w * 1.1, v), P(f['u'], zs + w * 1.74, v), P(f['u'] - w * .62, zs + w * 1.1, v)], 'fenster', [(0, .502), (k, .502), (k * .81, .8), (k * .5, .97), (k * .19, .8)])
                B.N = haupt
        if f.get('feld') and offen(f):  # Blendmaßwerk über und neben dem Bogen
            u0, u1, zo = f['feld']
            zs, w, ei = f['z'] + f['h'], f['b'] / 2, 1.5
            bo = [(x, zs + y) for x, y in bogenlinie(w, n=B.bg if B.st == 0 else 2)]
            ap = bo[-1][1]
            uv = lambda l: [(x / ei / 2, .02 + .2 * (z - zs) / (ap - zs)) for x, z in l]
            for l in ([(u0, zs), (f['u'] - w, zs)] + [(f['u'] + x, z) for x, z in bo[1:]] + [(u0, ap)], [(f['u'] + w, zs), (u1, zs), (u1, ap)] + [(f['u'] - x, z) for x, z in bo[:0:-1]]):
                B.q([P(x, z, .04) for x, z in l], 'blende', uv(l))
            B.blende(P, u0, u1, ap, zo, .04, ei * 2)
        if f.get('wimp'):
            w = f['wimp']
            B.wimperg(P, f['u'], f['b'] / 2, f['z'] + f['h'], einfach=not offen(f), **w)
    return P


# ---------- Barock: Feinzeichnung aus dem Bogen eu_barock ----------
FELD = {'bogen': (0, 0, .25, .5, 2), 'giebel': (.25, 0, .5, .5, 2), 'pilaster': (.5, 0, .625, .5, 4), 'lisene': (.625, 0, .75, .5, 4), 'tuer': (.75, 0, 1, .5, 2),
        'kartusche': (0, .75, .25, 1, 1), 'gehaenge': (.25, .75, .5, 1, 1), 'oval': (.5, .75, .75, 1, 1), 'muschel': (.75, .75, 1, 1, 1)}
OEFF = {'bogen': (.30, .16, 1.42), 'giebel': (.28, .16, 1.34), 'tuer': (.32, .0, 1.36)}  # halbe Breite, Unterkante, Kämpfer oder Sturz der Öffnung, in Feldbreiten


def buv(art, x, y):
    u0, v0, u1, v1, hoch = FELD[art]
    e = .0012
    return (u0 + e + (u1 - u0 - 2 * e) * x, v0 + e + (v1 - v0 - 2 * e) * y / hoch)


class Barock(Bau):
    """Werkstoffe: quader, stein, fass (Bogen eu_barock), baluster (durchbrochen), dach, figur. figuren: Liste ausgedünnter Scans (Höhe 1) für diese Stufe oder leer"""

    def __init__(self, M, name, st, figuren=(), **kw):
        super().__init__(M, name, st, **kw)
        self.figuren, self.fz = list(figuren), 0

    def q(self, pts, mat, uv=None, **kw):
        self.N.flaeche(pts, mat, uv=uv, **kw)

    def tafel(self, P, art, u0, u1, z0, z1, v=.04, mat='fass'):
        """Ein Feld des Bogens glatt auf die Wand"""
        h = FELD[art][4]
        self.q([P(u0, z0, v), P(u1, z0, v), P(u1, z1, v), P(u0, z1, v)], mat, [buv(art, 0, 0), buv(art, 1, 0), buv(art, 1, h), buv(art, 0, h)])

    def fenster(self, P, u, z, b, h, art='bogen', tief=.4, v=.05, flach=False):
        """Fenster samt Rahmen: Feldbreite b, Feldhöhe h ab z. Rahmen, Kopf und Sohlbank bleiben maßstäblich, nur der Schaft streckt sich. Liefert nichts; das Loch macht loch()"""
        w, yb, ys = OEFF[art]
        zb, zs = z + yb * b, z + h - (2 - ys) * b
        X = lambda x: u + (x - .5) * b
        def Z(y):
            return z + y * b if y <= yb else zb + (y - yb) / (ys - yb) * (zs - zb) if y <= ys else zs + (y - ys) * b
        f = lambda l, t: self.q([P(X(x), Z(y), t) for x, y in l], 'fass', [buv(art, x, y) for x, y in l])
        if flach or self.st:
            if self.st == 2:
                return self.tafel(P, art, u - b / 2, u + b / 2, z, z + h, v)
            for y0, y1 in ((0, yb), (yb, ys), (ys, 2)):
                if y1 > y0:
                    f([(0, y0), (1, y0), (1, y1), (0, y1)], v)
            return
        n = 4
        if yb:
            f([(0, 0), (1, 0), (1, yb), (0, yb)], v)
        f([(0, yb), (.5 - w, yb), (.5 - w, ys), (0, ys)], v)
        f([(.5 + w, yb), (1, yb), (1, ys), (.5 + w, ys)], v)
        rund = art != 'giebel'
        bo = [(.5 - w * math.cos(math.pi / 2 * k / n), ys + w * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)] if rund else [(.5 - w, ys), (.5, ys)]
        if rund:
            f([(0, ys)] + bo + [(.5, 2), (0, 2)], v)
            f([(1 - x, y) for x, y in ([(0, ys)] + bo + [(.5, 2), (0, 2)])[::-1]], v)
        else:
            f([(0, ys), (1, ys), (1, 2), (0, 2)], v)
        um = [(.5 - w, yb)] + bo + [(1 - x, y) for x, y in bo[-2::-1]] + [(.5 + w, yb)]
        for (xa, ya), (xb, y2) in zip(um, um[1:] + um[:1]):
            if xa == xb and ya == y2:
                continue
            self.q([P(X(xb), Z(y2), v), P(X(xa), Z(ya), v), P(X(xa), Z(ya), -tief), P(X(xb), Z(y2), -tief)][::1], 'stein')
        f([(.5 - w, yb), (.5 + w, yb), (.5 + w, ys), (.5 - w, ys)], -tief)
        if rund:
            f([(1 - x, y) for x, y in bo[:-1]] + bo[::-1], -tief)

    def rechteck(self, P, u, z, b, h, v=.05):
        """Schlichtes Rechteckfenster ohne Verdachung (Ausschnitt des Fensters mit Giebel)"""
        self.q([P(u - b / 2, z, v), P(u + b / 2, z, v), P(u + b / 2, z + h, v), P(u - b / 2, z + h, v)], 'fass', [buv('giebel', *e) for e in ((.10, .09), (.90, .09), (.90, 1.44), (.10, 1.44))])

    def bogenloch(self, P, u, z, w, h, tief=1.2, rahmen=.35, dunkel='dunkel', v=.0):
        """Offener Rundbogen vor der geschlossenen Wand: Rahmen steht vor, dahinter dunkle Tiefe. w: halbe Breite, h: Höhe bis zum Kämpfer"""
        n = 4 if self.st == 0 else 2
        bo = lambda r: [(-r, z)] + [(-r * math.cos(math.pi / 2 * k / n), z + h + r * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]
        i = bo(w)
        i += [(-x, y) for x, y in i[-2::-1]]
        self.q([P(u + x, y, .04) for x, y in i[::-1]], dunkel)
        if self.st == 2:
            return
        a = bo(w + rahmen)
        a += [(-x, y) for x, y in a[-2::-1]]
        t = .22 + v
        for p0, p1, q1, q0 in zip(a, a[1:], i[1:], i):
            self.q([P(u + p0[0], p0[1], t), P(u + q0[0], q0[1], t), P(u + q1[0], q1[1], t), P(u + p1[0], p1[1], t)], 'stein')
            if self.st == 0:
                self.q([P(u + p0[0], p0[1], t), P(u + p1[0], p1[1], t), P(u + p1[0], p1[1], 0), P(u + p0[0], p0[1], 0)], 'stein')
                self.q([P(u + q0[0], q0[1], t), P(u + q0[0], q0[1], .04), P(u + q1[0], q1[1], .04), P(u + q1[0], q1[1], t)], 'stein')

    def loch(self, u, z, b, h, art='bogen', **_):
        w, yb, ys = OEFF[art]
        zb, zs = z + yb * b, z + h - (2 - ys) * b
        return dict(u=u, z=zb, b=2 * w * b, h=zs - zb, bogen='recht' if art == 'giebel' else 'rund', fuell=None, tief=0., fein=4)

    def fwand(self, a, b, z0, z1, fen, mat='quader'):
        """Wand mit Fenstern: fen [dict(u, z, b, h, art, tief, flach), ...]"""
        P = self.lage(a, b)
        self.N.wand(a, b, z0, z1, mat, [self.loch(**f) for f in fen if self.st == 0 and not f.get('flach')], plan=self.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
        for f in fen:
            self.fenster(P, **f)
        return P

    def pilaster(self, P, u, z0, z1, b, v=.22, art='pilaster', v0=0.):
        """Pilaster: Fuß und Kapitell maßstäblich, Schaft gestreckt"""
        if self.st == 2:
            return
        yb, yk = (.5, 3.1) if art == 'pilaster' else (.2, 3.55)
        za, zk = z0 + yb * b, z1 - (4 - yk) * b
        h = b / 2
        n = 1 if art == 'pilaster' else max(1, round((zk - za) / (3.2 * b)))
        t = [(z0, za, 0, yb)] + [(za + (zk - za) * i / n, za + (zk - za) * (i + 1) / n, yb if n == 1 else .4, yk if n == 1 else 3.6) for i in range(n)] + [(zk, z1, yk, 4)]
        for a, c, y0, y1 in t:
            self.q([P(u - h, a, v), P(u + h, a, v), P(u + h, c, v), P(u - h, c, v)], 'fass', [buv(art, 0, y0), buv(art, 1, y0), buv(art, 1, y1), buv(art, 0, y1)])
        if self.st == 0 and v - v0 > .08:
            k = h * .90
            self.q([P(u - k, z0, v0), P(u - k, z0, v), P(u - k, z1, v), P(u - k, z1, v0)], 'stein')
            self.q([P(u + k, z0, v), P(u + k, z0, v0), P(u + k, z1, v0), P(u + k, z1, v)], 'stein')

    def band(self, P, u0, u1, z0, z1, v, art):
        """Laufendes Band: 'ranke' oder 'zahn'"""
        l, h = u1 - u0, z1 - z0
        va, vb, k = (.5015, .6235, .125) if art == 'ranke' else (.6265, .7485, .125)
        n = max(1, round(l / h)) * k
        self.q([P(u0, z0, v), P(u1, z0, v), P(u1, z1, v), P(u0, z1, v)], 'fass', [(0, va), (n, va), (n, vb), (0, vb)])

    def gebaelk(self, ring, z0, z1, v=.6, zu=True, ranke=True, zahn=True, mat='stein', knapp=False):
        """Gebälk an einem Linienzug: Architrav und Fries, Zahnschnitt, weit vorstehende Platte; knapp: nur Platte und Architrav"""
        n, h = len(ring), z1 - z0
        zf, zz = z0 + h * (.52 if zahn else .70), z0 + h * .74
        if self.st == 0 and knapp:
            self.profil(ring, [(0, z0), (.10, z0 + h * .12), (.05, z0 + h * .14), (.05, zz), (v * .9, z0 + h * .84), (v, z1), (0, z1 + .06)], mat, zu)
        elif self.st == 0:
            for i in range(n if zu else n - 1):
                a, b = ring[i], ring[(i + 1) % n]
                P, l = self.lage(a, b), math.dist(a, b)

                def knick(p, q, s):  # halber Knick an der Ecke: so weit reicht ein Band im Abstand 1 über die Ecke hinaus
                    w = math.atan2(s[1] - q[1], s[0] - q[0]) - math.atan2(q[1] - p[1], q[0] - p[0])
                    return math.tan(max(-1.6, min(1.6, (w + math.pi) % (2 * math.pi) - math.pi)) / 2)
                e0 = knick(ring[i - 1], a, b) if zu or i else 0
                e1 = knick(a, b, ring[(i + 2) % n]) if zu or i < n - 2 else 0
                if ranke:
                    self.band(P, -.05 * e0, l + .05 * e1, z0 + h * .12, zf, .05, 'ranke')
                if zahn:
                    d = v * .30
                    self.band(P, -d * e0, l + d * e1, zf, zz, d, 'zahn')
                    if ranke:
                        self.q([P(-.05 * e0, zf, .05), P(l + .05 * e1, zf, .05), P(l + d * e1, zf, d), P(-d * e0, zf, d)], mat)
            self.profil(ring, [(0, z0 - .02), (.10, z0), (.10, z0 + h * .12), (.05, z0 + h * .13)] + ([] if ranke else [(.05, zf)] + ([(v * .3, zf)] if zahn else [(v * .3, zz)])), mat, zu)
            self.profil(ring, [(v * .30, zz), (v * .88, zz + h * .04), (v * .92, z0 + h * .87), (v, z0 + h * .96), (v, z1), (0, z1 + .06)], mat, zu)
        elif self.st == 1 and knapp:
            self.profil(ring, [(0, z0), (v, z0 + h * .84), (v, z1), (0, z1 + .06)], mat, zu)
        elif self.st == 1:
            self.profil(ring, [(.05, z0), (.05, zf), (v, z0 + h * .84), (v, z1), (0, z1 + .06)], mat, zu)
        else:
            self.profil(ring, [(0, z0 - .03), (v, z1), (-v * .6, z1 + .02)], mat, zu)

    def balustrade(self, ring, z, h=1.2, zu=False, posten=(), pb=.8, d=.30, mat='stein', enden=True):
        """Durchbrochene Brüstung mit Handlauf; posten: (x, y) der Sockel, auf denen Figuren stehen"""
        if self.st == 2:
            return
        n = len(ring)
        for i in range(n if zu else n - 1):
            a, b = ring[i], ring[(i + 1) % n]
            l = math.dist(a, b)
            if l < .05:
                continue
            P, k = self.lage(a, b), max(1, round(l / (h * .30)))
            self.q([P(0, z, 0), P(l, z, 0), P(l, z + h, 0), P(0, z + h, 0)], 'baluster', [(0, 0), (k, 0), (k, 1), (0, 1)])
            if self.st == 0:
                t = d / 2
                self.q([P(0, z + h * .86, t), P(l, z + h * .86, t), P(l, z + h, t), P(0, z + h, t)], mat)
                self.q([P(0, z + h, t), P(l, z + h, t), P(l, z + h, -t), P(0, z + h, -t)], mat)
                self.q([P(l, z + h * .86, -t), P(0, z + h * .86, -t), P(0, z + h, -t), P(l, z + h, -t)], mat)
                if not getattr(self, 'sparsam', False):
                    self.q([P(0, z + h * .86, -t), P(l, z + h * .86, -t), P(l, z + h * .86, t), P(0, z + h * .86, t)], mat)
        for x, y in posten:
            self.sockel_(x, y, z, z + h * 1.06, pb)

    def sockel_(self, x, y, z0, z1, b, ax=(1., 0.), mat='stein'):
        e = [(x + (ax[0] * i - ax[1] * j) * b / 2, y + (ax[1] * i + ax[0] * j) * b / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for a, c in zip(e, e[1:] + e[:1]):
            self.q([(*a, z0), (*c, z0), (*c, z1), (*a, z1)], mat)
        self.q([(*p, z1) for p in e], mat)

    def statue(self, x, y, z, h=3., blick=0., mat='figur'):
        """Standbild; blick: Richtung in Grad, 0 = -y, 90 = +x"""
        if self.st == 2 or self.st == 1 and h < 1.6:
            return
        N, m = self.N, self.N.marke()
        if not self.figuren:
            if self.st == 0:
                N.dreh([(.20 * h, z), (.15 * h, z + .30 * h), (.19 * h, z + .62 * h), (.15 * h, z + .80 * h), (.055 * h, z + .84 * h), (.08 * h, z + .93 * h), (0, z + h)], mat, n=6, mitte=(x, y), sy=.8, zu=False)
            else:
                N.dreh([(.17 * h, z), (.17 * h, z + .7 * h), (.06 * h, z + .85 * h), (0, z + h)], mat, n=4, mitte=(x, y), zu=False)
            return
        N.aus(self.figuren[self.fz % len(self.figuren)], mat)
        self.fz += 1
        N.strecke(h, h, h, ab=m)
        N.drehe(blick, ab=m)
        N.schiebe(x, y, z, ab=m)

    def vase(self, x, y, z, h=1.6, mat='stein'):
        if self.st == 0:
            self.N.dreh([(.16 * h, z), (.10 * h, z + .18 * h), (.27 * h, z + .50 * h), (.12 * h, z + .70 * h), (.18 * h, z + .80 * h), (0, z + h)], mat, n=6 if h > 1.6 else 5, mitte=(x, y), zu=False)
        elif self.st == 1 and h > 1.8:
            self.N.dreh([(.12 * h, z), (.25 * h, z + .5 * h), (0, z + h)], mat, n=4, mitte=(x, y), zu=False)

    def giebeldreieck(self, a, b, z, hoch, v=.5, relief='kartusche', mat='stein', tief=0., oben=None):
        """Dreiecksgiebel über dem Gebälk: Feld, zwei schräge Gesimse, Relief; tief: Rückseite in diesem Abstand"""
        P, l = self.lage(a, b), math.dist(a, b)
        w = l / 2
        k = .11 * hoch + .25
        if self.st < 2:  # bis an die Unterseite der schrägen Gesimse
            e = z + (hoch + .3) * .3 / (w + .3) - k * .1
            self.q([P(0, z, 0), P(l, z, 0), P(l, e, 0), P(w, z + hoch + .3 - k * .1, 0), P(0, e, 0)], 'quader', plan=self.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
        else:
            self.q([P(0, z, 0), P(l, z, 0), P(w, z + hoch, 0)], 'quader', plan=self.M.plan((b[1] - a[1], a[0] - b[0], 0.)))
        for s in (-1, 1) if self.st < 2 else ():
            f = lambda x, o, t: P(w + s * (w + .3) * (1 - x), z + (hoch + .3) * x + o, t)
            q = [[f(0, -k * .1, v), f(1, -k * .1, v), f(1, k, v), f(0, k, v)], [f(0, k, v), f(1, k, v), f(1, k, -tief), f(0, k, -tief)], [f(0, -k * .1, 0), f(1, -k * .1, 0), f(1, -k * .1, v), f(0, -k * .1, v)]]
            for i, p in enumerate(q[:3 if self.st == 0 else 2]):
                self.q(p if s < 0 else p[::-1], oben or mat if i == 1 else mat)
            if self.st == 0:  # Stirn am unteren Ende
                p = [f(0, -k * .1, -tief), f(0, -k * .1, v), f(0, k, v), f(0, k, -tief)]
                self.q(p if s < 0 else p[::-1], mat)
            if tief and self.st == 0:
                p = [f(1, -.3, -tief), f(0, -.3, -tief), f(0, k, -tief), f(1, k, -tief)]
                self.q(p if s < 0 else p[::-1], mat)
        if relief and self.st < 2:
            g = hoch * .62
            self.tafel(P, relief, w - g / 2, w + g / 2, z + hoch * .08, z + hoch * .08 + g, .06)

    def rundfenster(self, P, u, z, r, v, tief=0., n=12):
        """Rundes Fenster samt Rahmen (aus dem Feld 'oval'), auf Wunsch als vorstehende Trommel"""
        k = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        self.q([P(u + c * r, z + s * r, v) for c, s in k], 'fass', [buv('oval', .5 + c * .44, .5 + s * .44) for c, s in k])
        for (a, b), (c, d) in zip(k, k[1:] + k[:1]) if tief else ():
            self.q([P(u + a * r, z + b * r, v - tief), P(u + c * r, z + d * r, v - tief), P(u + c * r, z + d * r, v), P(u + a * r, z + b * r, v)], 'stein')

    def haut(self, ringe, mat, k, zu=True, **kw):
        """Haut über Ringe gleicher Punktzahl von unten nach oben; der Werkstoff läuft k-mal um und bleibt an den Fugen geschlossen"""
        n, lang = len(ringe[0]), [0.]
        for a, b in zip(ringe, ringe[1:]):
            lang.append(lang[-1] + sum(math.dist(p, q) for p, q in zip(a, b)) / n)
        br = self.M.mats[mat]['breite']
        for a, b, la, lb in zip(ringe, ringe[1:], lang, lang[1:]):
            for i in range(n if zu else n - 1):
                j = (i + 1) % n
                self.q([a[i], a[j], b[j], b[i]], mat, [(i / n * k, la / br), ((i + 1) / n * k, la / br), ((i + 1) / n * k, lb / br), (i / n * k, lb / br)], **kw)

    def saeule(self, x, y, z0, z1, r, n=8, mat='stein', kap=True):
        """Glatte Säule mit Fuß und ausladendem Kapitell"""
        if self.st == 2:
            return
        if self.st == 1:
            self.N.dreh([(r * 1.1, z0), (r, z1 - r * 2), (r * 1.35, z1)], mat, n=5, mitte=(x, y), zu=False)
            return
        self.N.dreh([(r * 1.35, z0), (r * 1.35, z0 + r * .5), (r * 1.02, z0 + r * .9), (r * .86, z1 - r * 2.3), (r * .98, z1 - r * 2.2), (r * 1.0, z1 - r * 1.2), (r * 1.45, z1 - r * .3), (r * 1.45, z1)], mat, n=n, mitte=(x, y), zu=False)

    def rundgiebel(self, P, u, w, z, hoch, v=.5, mat='stein', n=5, feld=None, tief=0., oben=None):
        """Segmentgiebel: Bogen über [u - w, u + w], Stich hoch"""
        r = (w * w + hoch * hoch) / (2 * hoch)
        a0 = math.asin(min(1., w / r))
        p = [(u + r * math.sin(a), z + hoch - r + r * math.cos(a)) for a in (-a0 + 2 * a0 * i / n for i in range(n + 1))]
        self.q([P(x, y, v * .3 if feld is None else feld) for x, y in p[::-1]], mat if feld is None else 'quader')
        if tief:
            self.q([P(x, y, -tief) for x, y in p], mat)
        k = .16 * w + .12 if feld is None else .10 * w + .2
        if self.st == 2:
            return
        for (xa, ya), (xb, yb) in zip(p, p[1:]):
            self.q([P(xa, ya, v), P(xb, yb, v), P(xb, yb + k, v), P(xa, ya + k, v)], mat)
            self.q([P(xa, ya + k, v), P(xb, yb + k, v), P(xb, yb + k, -tief), P(xa, ya + k, -tief)], oben or mat)
            if tief:
                self.q([P(xb, yb, -tief), P(xa, ya, -tief), P(xa, ya + k, -tief), P(xb, yb + k, -tief)], mat)
            if self.st == 0:
                self.q([P(xa, ya, 0), P(xb, yb, 0), P(xb, yb, v), P(xa, ya, v)], mat)
        for (x, y), s in ((p[0], 1), (p[-1], -1)) if tief else ():  # Stirnseiten des Bogens, sonst schwebt sein Rücken
            self.q([P(x, y, -tief), P(x, y, v), P(x, y + k, v), P(x, y + k, -tief)][::s], mat)


def stoffe_barock(M, stein, dach=None, kupfer=(.17, .36, .27), figur=None, **eigen):
    """stein: dict mit hell, farbe, schmutz ...; dach: dict für das Blechdach eu_schar"""
    M.foto('quader', *eigen.get('quader', ('eu_quader', 4.8)), einfarbig=True, **stein)
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, **stein)
    M.foto('fass', 'eu_barock', 10., nk=1.2, **{**stein, 'hell': stein['hell'] * .88, 'kante': 0, 'streifen': stein.get('streifen', .3) * .6})
    M.foto('baluster', 'eu_glatt', 4.8, einfarbig=True, gitter=(3, 1., .56, .15), dichte=.5, **{**stein, 'hell': stein['hell'] * .85, 'kante': 0})
    if dach:
        M.foto('dach', 'eu_schar', 2.6, einfarbig=True, **dach)
    M.farbton('kupfer', kupfer, rau=.75, schmutz=.5, var=.16, streifen=.45, kante=0, dichte=1.)
    if figur:
        M.farbton('figur', figur, rau=.9, schmutz=.7, var=.2, streifen=.4, kante=.1, dichte=1.6)


def kappe(N, ziel, weit=3.2, fern=False):
    """Dreiecke einer Stufe auf ziel begrenzen: lose Kleinteile (Vasen, Schornsteine, Kugeln) fallen weg, gleiche immer alle zusammen, zuerst die mit der kleinsten sichtbaren Fläche je Dreieck.
    Wände, Dächer und alles mit Glas bleiben, ihre Zeichnung kommt ohnehin aus dem Backen von Stufe 0. weit: größte Ausdehnung eines Kleinteils in m. fern (Stufe 2): vorher gehen Flächen, die man aus über einem Kilometer nie sieht: Unterseiten, alles unter der Erde und Streifen unter 75 cm Breite, die schmalsten zuerst"""
    import numpy as np
    zahl = [max(0, len(f[0]) - 2) for f in N.f]
    weg = sum(zahl) - ziel
    if weg <= 0:
        return N
    if fern:
        flach, spitze = [], .72 * max(p[2] for p in N.v)
        for j, f in enumerate(N.f):
            p = np.array([N.v[i] for i in f[0]])
            n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)) if len(p) > 2 else np.zeros(3)
            a, l = np.linalg.norm(n) / 2, max(np.linalg.norm(p[i] - p[i - 1]) for i in range(len(p)))
            breit = a / max(l, 1e-6)
            if p[:, 2].max() < -1. or n[2] < -.9 * 2 * a:
                breit = 0.
            elif p[:, 2].max() > spitze and np.ptp(p[:, 2]) > 2.:      # Spitzen, Kreuze und Stangen am Himmel bleiben
                continue
            if breit < .75:
                flach.append((breit / zahl[j] if zahl[j] else 0., j))
        aus = set()
        for _, j in sorted(flach):
            if weg <= 0:
                break
            aus.add(j)
            weg -= zahl[j]
        N.f = [f for j, f in enumerate(N.f) if j not in aus]
        zahl = [z for j, z in enumerate(zahl) if j not in aus]
    nr, wurzel = {}, []

    def oben(i):
        while wurzel[i] != i:
            wurzel[i] = wurzel[wurzel[i]]
            i = wurzel[i]
        return i
    ecke = []
    for p in N.v:
        k = tuple(round(c * 200) for c in p)
        if k not in nr:
            nr[k] = len(wurzel)
            wurzel.append(nr[k])
        ecke.append(nr[k])
    for f in N.f:
        a = oben(ecke[f[0][0]])
        for i in f[0][1:]:
            wurzel[oben(ecke[i])] = a
    teile = {}
    for j, f in enumerate(N.f):
        teile.setdefault(oben(ecke[f[0][0]]), []).append(j)
    sorten = {}
    for js in teile.values():
        p = np.array([N.v[i] for j in js for i in N.f[j][0]])
        d = np.sort(p.max(0) - p.min(0))
        if d[2] > weit or any(re.search('glas|fenster|mass|rose|uhr|blatt|schall', N.f[j][1]) for j in js):
            continue
        n = sum(zahl[j] for j in js)
        g = sorten.setdefault((n, round(d[2] * 2), N.f[js[0]][1]), [0., 0, []])
        g[0], g[1], g[2] = max(g[0], d[2] * max(d[1], .05) / n), g[1] + n, g[2] + js
    fort = set()
    for _, n, js in sorted(sorten.values(), key=lambda g: g[0]):
        if weg <= 0:
            break
        fort.update(js)
        weg -= n
    N.f = [f for j, f in enumerate(N.f) if j not in fort]
    alt = sorted({i for f in N.f for i in f[0]})
    um = {i: k for k, i in enumerate(alt)}
    N.v = [N.v[i] for i in alt]
    N.f = [([um[i] for i in f[0]], *f[1:]) for f in N.f]
    if weg > 0:
        print('kappe: %s noch %d zu viel' % (N.name, weg))
    return N


def weltpunkt(lat, lon, nord):
    """(x, y) in Modellachsen -> [Länge, Breite]; nord: Kompassrichtung der y-Achse"""
    c, s = math.cos(math.radians(nord)), math.sin(math.radians(nord))
    return lambda x, y: [round(lon + (x * c + y * s) / (111320 * math.cos(math.radians(lat))), 7), round(lat + (y * c - x * s) / 110950, 7)]


def spiegel(halb, x0=0.):
    """Halber Umriss (rechte Seite, von -y nach +y) -> ganzer Ring gegen den Uhrzeigersinn um die Achse x = x0"""
    return [(x + x0, y) for x, y in halb] + [(x0 - x, y) for x, y in halb[::-1] if abs(x) > 1e-6]


OHNE = ((0, .125, .65), (0, -1, -.17))  # Schnittebene hinter dem Rücken: aus dem Engel wird ein Mann im Mantel
SCAN = {'engel': ('kas1221k', {}), 'alter': ('kas1221k', {'ohne': OHNE}), 'prophet': ('kas1221k', {'ohne': OHNE, 'spiegel': True}), 'frau': ('kas199k', {}), 'dame': ('kas396k', {'achse': 'y'}), 'muse': ('kas252', {})}


def figurensatz(M, namen, dreiecke):
    """Ausgedünnte Scans stehender Figuren (Höhe 1, Blick nach -y) für alle Stufen: {0: [...], 1: [...], 2: []}"""
    if getattr(M, 'probe', False):
        return {0: [], 1: [], 2: []}
    from mark_teile_sued import figur_scan
    s = {0: [], 1: [], 2: []}
    for k in namen:
        ob = M.verschmelze([figur_scan(M, SCAN[k][0], 9000, **SCAN[k][1])], .014, 1)  # erst geschlossen, dann lässt er sich weit ausdünnen
        s[0].append(M.dezimiere(ob, dreiecke, 'figur_%s_%d' % (k, dreiecke)))
    return s
