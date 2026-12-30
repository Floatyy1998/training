# Bautypen Ägypten: sphinx_mensch (Allee von Luxor, Nektanebos I.), sphinx_widder (Karnak, Widderkopf mit Königsfigur unter dem Kinn), sphinx_rest (kopflos, zerbrochen), sphinx_sockel (leerer, bestoßener Sockel),
# saeule_papyrus_gross (offenes Kapitell, 21 m), saeule_papyrus_klein (geschlossenes Kapitell, 14,7 m), obelisk_aegypten, koloss_sitz. Vorderseite +y, Boden z 0. Feste Plätze: models/typ/stellen (S/mark/stellen.mjs).
# Aufruf: blender -b --factory-startup -P typ_aegypten.py -- <Sammlung> <Ausgabeordner> [Namen ...]
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402
from mark_figur import netzhaut  # noqa: E402

R = math.radians
LICHT = [1.55, 1.34, 1.02]  # warmes Streulicht vom Sandboden, siehe mark_luxor.py


def _spiegel(l):
    """Linkes Teil zu jedem rechten: x wird gespiegelt, Drehungen um y und z auch"""
    out = []
    for t in l:
        out.append(t)
        if not isinstance(t, tuple):
            continue
        m = lambda p: (-p[0],) + tuple(p[1:])
        w = lambda g: [(a, -q if a in 'yz' else q) for a, q in g]
        out.append((t[0], m(t[1]), m(t[2])) + t[3:] if t[0] in 'kz' else (t[0], m(t[1]), t[2], *w(t[3:])) if t[0] == 'e' else (t[0], m(t[1]), m(t[2])) + t[3:] if t[0] == 'r' else (t[0], m(t[1]), t[2], t[3], *w(t[4:])))
    return out


def loewe(l=1.):
    """Liegender Löwenleib ohne Kopf auf flacher Platte: Länge 2,7 m, Rücken 0,86 m, Brust bei y 0,55, Pranken bis y 1,3. l streckt den Rumpf"""
    T = [.03, ('q', (0, 0, .07), (.44, 1.36, .07), .015)]
    T += [.12, ('k', (0, -.62, .52), (0, .38, .60), .29, .29), ('e', (0, -.80, .50), (.35, .46, .38)), ('e', (0, -.1, .40), (.30, .75, .27)), ('e', (0, .52, .60), (.31, .28, .45)), ('k', (0, .46, .80), (0, .56, 1.10), .25, .19)]
    T += [.05] + _spiegel([('e', (.30, -.70, .42), (.155, .43, .33), ('x', -14)), ('e', (.33, -.46, .30), (.12, .22, .17)), ('k', (.40, -.62, .21), (.41, -.10, .20), .075, .07), ('e', (.41, -.02, .205), (.085, .13, .075)),
                           ('e', (.27, .42, .56), (.135, .27, .33), ('x', 12)), ('k', (.27, .50, .30), (.27, 1.05, .245), .125, .10), ('e', (.27, 1.16, .225), (.115, .16, .095))])
    T += [.012] + _spiegel([('k', (.27 + d, 1.16, .235), (.27 + d, 1.30, .195), .034, .036) for d in (-.072, -.024, .024, .072)] + [('k', (.41 + d, .02, .20), (.41 + d, .11, .17), .024, .025) for d in (-.045, 0., .045)])
    T += [.03, ('k', (.12, -1.24, .36), (.36, -1.12, .20), .045, .042), ('k', (.36, -1.12, .20), (.475, -.72, .185), .042, .04), ('k', (.475, -.72, .185), (.485, -.32, .19), .04, .048)]  # Schweif um den rechten Schenkel
    T += [.02] + _spiegel([('k', (.285, .12 - .13 * i, .60 - .03 * i), (.30, .10 - .13 * i, .36), .018, .02) for i in range(3)])  # Rippen
    return T


def _horn(m, r, dick, seite, n=22, dreh=335.):
    """Widderhorn: Schnecke in der Ebene der Kopfseite, vom Scheitel nach hinten, unten und wieder nach vorn, dabei nach außen"""
    p = []
    for i in range(n + 1):
        t = i / n
        a, q = R(62. + dreh * t), r * (1.02 - .50 * t)
        p.append(((m[0] + .02 + .16 * t) * seite, m[1] + math.cos(a) * q, m[2] + math.sin(a) * q, dick * (1.05 - .62 * t ** 1.4)))
    return [('k', a[:3], b[:3], a[3], b[3]) for a, b in zip(p, p[1:])]


def widderkopf():
    """Widderkopf mit Hörnern, Perücke und der kleinen Königsfigur unter dem Kinn; passt auf loewe()"""
    T = [.06, ('k', (0, .50, .95), (0, .60, 1.36), .27, .24), ('e', (0, .68, 1.50), (.235, .28, .235)), ('k', (0, .80, 1.49), (0, 1.12, 1.375), .185, .125), ('e', (0, 1.15, 1.36), (.105, .10, .085)), ('e', (0, .86, 1.62), (.13, .22, .07), ('x', -20))]
    T += [.05, ('q', (0, .62, 1.05), (.215, .10, .40), .06)] + _spiegel([('q', (.22, .60, .98), (.07, .10, .36), .04)])  # Perücke fällt auf Brust und Schultern
    T += [.015] + _spiegel([('e', (.158, .90, 1.535), (.026, .055, .034)), ('r', (.163, .90, 1.535), (1, .28, .15), .05, .014), ('k', (.20, .62, 1.52), (.33, .50, 1.44), .052, .024), ('e', (.055, 1.235, 1.385), (.022, .025, .016))])  # Augen, Ohren, Nüstern
    T += [.004, ('k', (-.085, 1.17, 1.315), (0, 1.255, 1.325), .012, .012), ('k', (.085, 1.17, 1.315), (0, 1.255, 1.325), .012, .012)]
    T += [.03] + _spiegel([('e', (.20, .60, 1.49), (.075, .17, .17))]) + [.02] + _horn((.135, .62, 1.50), .235, .108, 1) + _horn((.135, .62, 1.50), .235, .108, -1)
    k = .90  # Königsfigur vor der Brust: steht auf den Läufen, Arme gekreuzt, Kopftuch
    T += [.03, ('q', (0, .90, .28), (.13, .14, .16), .02), ('k', (0, k, .42), (0, k - .02, .86), .105, .125), ('e', (0, k - .01, .90), (.155, .095, .14)), ('k', (-.12, k + .06, .90), (.06, k + .10, .82), .035, .035), ('k', (.12, k + .06, .90), (-.06, k + .10, .82), .035, .035),
          .02, ('e', (0, k + .02, 1.12), (.078, .085, .10)), ('e', (0, k - .02, 1.13), (.125, .07, .12)), ('q', (0, k - .02, 1.02), (.115, .055, .07), .02), ('k', (0, k + .09, 1.045), (0, k + .085, .95), .020, .026), ('q', (0, .86, .95), (.085, .10, .34), .02), ('q', (0, .74, .70), (.10, .12, .52), .03)]
    return T


FORMEN = {'widder': lambda: loewe() + widderkopf(), 'loewe': loewe}


def bueste(M, mass, mitte, unten=52., weit=0.):
    """Königskopf mit Kopftuch aus dem Scan KAS576 (CC0), Blick nach +y. mitte: Lage der Nasenwurzel am Modell; unten: Schnitthöhe am Scan (Kinn 84, Scheitel 130); weit > 0 zieht das Tuch in die Breite"""
    ob = M.scan('kas576')
    M.schneide(ob, (0, 0, unten), (0, 0, 1))
    return M.forme(ob, lambda co, _: kopflage(co, mass, mitte, weit))


def kopflage(co, mass, mitte, weit=0.):
    x, y, z = -(co[:, 0] - 53.8) * mass, -(co[:, 1] - 5.) * mass, (co[:, 2] - 107.) * mass
    k = np.clip((78. - co[:, 2]) / 6., 0, 1)  # Schultern der Büste fallen weg, nur die Tuchlappen bleiben
    x = np.sign(x) * np.minimum(np.abs(x), (60. - 28. * k) * mass)
    return np.stack([mitte[0] + x * (1 + weit), mitte[1] + y, mitte[2] + z], 1)


def koloss():
    """Sitzender Ramses, 7,9 m bis zur Kronenspitze, Hände auf den Knien, Rückenpfeiler. Blick nach +y; der Kopf kommt aus dem Scan"""
    T = [.03, ('q', (0, .30, .40), (1.35, 2.25, .40), .04), ('q', (0, -.80, 1.95), (1.28, 1.10, 1.45), .04), ('q', (0, -1.75, 3.7), (.62, .30, 3.3), .05), ('q', (0, .75, 1.85), (.62, .50, 1.25), .05)]
    T += [.18, ('k', (0, -.75, 3.5), (0, -.70, 5.1), .72, .86), ('k', (-.95, -.72, 5.50), (.95, -.72, 5.50), .40, .40), ('e', (.44, -.16, 5.12), (.50, .24, .34)), ('e', (-.44, -.16, 5.12), (.50, .24, .34)), ('k', (0, -.65, 5.6), (0, -.42, 6.2), .46, .40)]
    T += [.10] + _spiegel([('k', (.56, -.5, 3.32), (.56, 1.12, 3.28), .52, .47), ('k', (.56, 1.24, 3.12), (.56, 1.30, 1.05), .43, .33), ('e', (.56, 1.18, 2.35), (.40, .42, .60)), ('q', (.56, 1.78, .95), (.27, .62, .17), .12)])
    T += [.06, ('q', (0, .25, 3.45), (.98, 1.02, .30), .12), .10] + _spiegel([('k', (1.28, -.70, 5.42), (1.27, -.55, 4.10), .36, .29), ('k', (1.27, -.55, 4.05), (.74, .55, 3.92), .28, .20), ('q', (.66, .95, 3.88), (.21, .40, .09), .07)])
    T += [.05, ('k', (0, -.38, 7.62), (0, -.52, 8.35), .62, .44), ('k', (0, -.52, 8.35), (0, -.60, 9.1), .30, .20), ('e', (0, -.61, 9.18), (.27, .27, .30)), ('k', (0, .26, 6.35), (0, .36, 5.62), .12, .16)]  # Doppelkrone, Bart
    return T


KOPF = {'mensch': (.0112, (0, .90, 1.37), 64., .02), 'koloss': (.0305, (0, .36, 7.02), 74., 0.)}
FORMEN.update({'mensch': lambda: loewe() + [.10, ('k', (0, .50, .92), (0, .56, 1.12), .23, .17), .05, ('q', (0, .62, 1.0), (.20, .12, .20), .06)], 'koloss': koloss})


def verwittert(M, ob, tief=.012, bank=.007, saat=0.):
    """Sandstein: weiche Mulden und feine waagrechte Bänke, alles nur wenig tief"""
    def f(co, no):
        x, y, z = co.T
        a = np.sin(9.1 * x + 2.2 * np.sin(6.3 * z + saat) + saat) * np.sin(7.7 * y + 1.9 * np.sin(5.1 * x + saat * 1.7)) + .6 * np.sin(17. * y + 9. * z + saat) * np.sin(15. * x - 6. * z)
        b = np.sin(z * 47. + 1.6 * np.sin(x * 2.3 + saat) + 1.3 * np.sin(y * 1.9)) + .5 * np.sin(z * 113. + 2. * np.sin(y * 3.1))
        return co + no * (tief * (a - .7) + bank * np.minimum(b, 0))[:, None]
    return M.forme(ob, f)


def brocken(M, b, t, h, saat, z0=0., rau=.05, ecken=4):
    """Bestoßener Steinblock: Quader mit abgeschlagenen Ecken und unebener Oberseite"""
    ob = M.koerper('kasten', (0, 0, z0 + h / 2), (b, t, h))
    ob = M.verschmelze([ob], max(.035, max(b, t, h) / 60), 1)
    r = np.random.default_rng(saat)
    for i in range(ecken):
        sx, sy, w = (-1, 1)[i % 2], (-1, 1)[i // 2 % 2], r.uniform(.10, .30)
        n = np.array([-sx * r.uniform(.4, 1.), -sy * r.uniform(.4, 1.), -r.uniform(.5, 1.3)])
        n /= np.linalg.norm(n)
        M.schneide(ob, np.array([sx * b / 2, sy * t / 2, z0 + h]) + n * w, n)
    ph = r.uniform(0, 6, 4)

    def f(co, no):
        x, y, z = co.T
        k = np.clip((z - z0) / h, 0, 1)
        a = np.sin(3.1 * x + ph[0]) * np.sin(2.3 * y + ph[1]) + .5 * np.sin(7.3 * x + 5.1 * y + ph[2]) + .35 * np.sin(15. * y - 9. * z + ph[3])
        return co + no * (rau * (a - .8) * (.35 + .65 * k))[:, None]
    return M.forme(ob, f)


def ringe(N, l, mat, zu=True):
    """Rechteckige Ringe (halbe Breite, halbe Länge, Höhe) von unten nach oben zu einem geschlossenen Mantel"""
    q = [[(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)] for w, d, z in l]
    for a, b in zip(q, q[1:]):
        for i in range(4):
            j = (i + 1) % 4
            N.flaeche([a[i], a[j], b[j], b[i]], mat)
    if zu:
        N.flaeche(q[-1], mat)


def sockel_kehle(N, w, d, h, st, mat='sockel'):
    """Geböschter Sockel mit Rundstab und Hohlkehle wie vor dem Tempel von Karnak"""
    a, k = .055 * h, .20 * h
    l = [(w + a + .10, d + a + .10, -.35), (w + a + .10, d + a + .10, .16), (w + a, d + a, .17), (w, d, h - k - .10)]
    if st == 0:
        l += [(w + .045, d + .045, h - k - .085), (w + .06, d + .06, h - k - .045), (w + .045, d + .045, h - k - .01), (w + .005, d + .005, h - k)] + [(w + .005 + .15 * (1 - math.cos(R(18. * i))), d + .005 + .15 * (1 - math.cos(R(18. * i))), h - k + (k - .10) * math.sin(R(18. * i))) for i in range(1, 6)]
    elif st == 1:
        l += [(w + .05, d + .05, h - k - .05), (w + .01, d + .01, h - k + .02), (w + .06, d + .06, h - .16)]
    ringe(N, l + [(w + .16, d + .16, h - .10), (w + .16, d + .16, h)], mat)


class Relief:
    """Eingemeißelte Zeichen, Namensringe und Figuren als flache Plättchen mit schrägen Kanten, nur fürs Urbild. P(u, z, d): Stelle auf der Fläche, u nach rechts, d nach außen (Meter)"""

    def __init__(self, N, P, mat, saat, dick=.03):
        self.N, self.P, self.mat, self.r, self.d = N, P, mat, np.random.default_rng(saat), dick

    def form(self, pts, dick=None):
        d = dick or self.d
        p = np.array(pts, float)
        fl = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
        p = p if fl > 0 else p[::-1]
        m = p.mean(0)
        k = np.maximum(np.linalg.norm(p - m, axis=1), 1e-3)
        o = m + (p - m) * np.maximum(.45, 1 - d * .9 / k)[:, None]
        n = len(p)
        self.N.flaeche([self.P(u, z, d) for u, z in o], self.mat)
        for i in range(n):
            j = (i + 1) % n
            self.N.flaeche([self.P(p[i][0], p[i][1], -.004), self.P(p[j][0], p[j][1], -.004), self.P(o[j][0], o[j][1], d), self.P(o[i][0], o[i][1], d)], self.mat)

    def leiste(self, u0, u1, z, b=.05, n=1):
        for i in range(n):
            a, c = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
            self.form([(a, z), (c, z), (c, z + b), (a, z + b)], min(self.d, b * .45))

    def zeichen(self, u, z, s):
        """Ein Zeichen in einem Feld der Kantenlänge s"""
        q = lambda pts: self.form([(u + x * s / 2, z + y * s) for x, y in pts], min(self.d, s * .10))
        kreis = lambda x, y, r, n=9: [(x + math.cos(2 * math.pi * i / n) * r, y + math.sin(2 * math.pi * i / n) * r * .5) for i in range(n)]
        a = int(self.r.integers(0, 9))
        if a == 0:
            q(kreis(0, .5, .62))
        elif a == 1:
            for y in (.18, .45, .72):
                q([(-.85, y), (.85, y), (.85, y + .12), (-.85, y + .12)])
        elif a == 2:  # Lebenszeichen
            q(kreis(0, .76, .32)); q([(-.6, .46), (.6, .46), (.6, .58), (-.6, .58)]); q([(-.12, .04), (.12, .04), (.12, .46), (-.12, .46)])
        elif a == 3:  # Vogel
            q([(-.85, .30), (-.15, .22), (.35, .45), (.45, .75), (.25, .92), (-.02, .80), (-.10, .58)]); q([(.40, .78), (.72, .72), (.42, .86)]); q([(0, .04), (.1, .04), (.1, .26), (0, .26)])
        elif a == 4:
            q([(-.85, .12), (.85, .12), (.6, .42), (-.6, .42)]); q(kreis(0, .72, .26))
        elif a == 5:  # Schilfblätter
            for x in (-.5, .1):
                q([(x, .05), (x + .12, .05), (x + .34, .6), (x + .2, .95), (x, .8)])
        elif a == 6:
            q([(-.9, .4), (-.3, .62), (.3, .62), (.9, .4), (.3, .26), (-.3, .26)])
        elif a == 7:  # Käfer
            q([(-.35, .15), (.35, .15), (.48, .5), (.3, .85), (-.3, .85), (-.48, .5)]); q([(-.8, .3), (-.5, .4), (-.5, .52), (-.85, .5)]); q([(.5, .4), (.8, .3), (.85, .5), (.5, .52)])
        else:
            q([(-.12, .05), (.12, .05), (.12, .95), (-.12, .95)]); q([(-.6, .7), (-.2, .62), (-.2, .78)]); q([(.2, .62), (.6, .7), (.2, .78)])

    def spalte(self, u, z0, z1, s):
        z = z1 - s
        while z > z0:
            self.zeichen(u, z, s * .92)
            z -= s * 1.08

    def zeile(self, u0, u1, z, s):
        n = max(1, int((u1 - u0) / (s * 1.05)))
        for i in range(n):
            self.zeichen(u0 + (u1 - u0) * (i + .5) / n, z, s * .92)

    def ring(self, u, z, b, h):
        """Namensring: ovaler Wulst mit drei Zeichen, unten ein Knoten"""
        n, d = 18, min(self.d, b * .09)
        aus = [(u + math.cos(2 * math.pi * i / n) * b / 2, z + h / 2 + math.copysign(abs(math.sin(2 * math.pi * i / n)) ** .55, math.sin(2 * math.pi * i / n)) * h / 2) for i in range(n)]
        for i in range(n):
            a, c = aus[i], aus[(i + 1) % n]
            f = lambda p, k: (u + (p[0] - u) * k, z + h / 2 + (p[1] - z - h / 2) * (1 - (1 - k) * b / h))
            self.form([a, c, f(c, .80), f(a, .80)], d)
        self.form([(u - b * .55, z - b * .16), (u + b * .55, z - b * .16), (u + b * .55, z - b * .02), (u - b * .55, z - b * .02)], d)
        for i in range(3):
            self.zeichen(u, z + h * (.12 + .27 * i), min(b * .56, h * .25))

    def figur(self, u, z, h, sp=1, art=0):
        """Schreitende Gestalt im Profil mit Krone: art 0 König (weiße Krone), 1 Gott (Federn), 2 Göttin (Scheibe). sp = 1 blickt nach rechts"""
        q = lambda pts, d=1.: self.form([(u + sp * x * h, z + y * h) for x, y in pts], self.d * d)
        if art == 2:
            q([(-.055, 0), (.06, 0), (.075, .30), (.05, .52), (-.06, .52), (-.075, .30)])
        else:
            q([(-.115, 0), (.0, 0), (-.03, .05), (-.02, .30), (.0, .42), (-.075, .42), (-.09, .20)]); q([(.07, 0), (.19, 0), (.135, .05), (.09, .24), (.075, .42), (-.005, .42), (.03, .22)])
            q([(-.085, .33), (.115, .30), (.055, .52), (-.06, .52)], 1.3)
        q([(-.055, .51), (.05, .51), (.105, .715), (.06, .745), (-.07, .745), (-.115, .715)], 1.2)
        q([(-.035, .74), (.03, .74), (.075, .80), (.05, .865), (-.03, .87), (-.055, .80)], 1.3)
        q([(.085, .69), (.10, .73), (.26, .66), (.33, .69), (.335, .655), (.25, .615)]); q([(-.10, .73), (-.075, .69), (-.12, .57), (-.12, .43), (-.15, .43), (-.155, .58)])
        if art == 0:
            q([(-.05, .85), (.05, .85), (.03, .95), (.0, 1.03), (-.03, 1.03), (-.045, .95)], 1.3); q([(.32, .02), (.335, .02), (.335, .86), (.32, .86)], .7)
        elif art == 1:
            q([(-.04, .86), (-.005, .86), (.0, 1.08), (-.025, 1.12), (-.05, 1.08)]); q([(.0, .86), (.04, .86), (.05, 1.08), (.025, 1.12), (.003, 1.08)])
        else:
            q([(math.cos(R(40. * i)) * .058, .945 + math.sin(R(40. * i)) * .058) for i in range(9)], 1.3)

    def szene(self, u0, u1, z0, h, dicht=1.):
        """Bildstreifen: Paare aus König und Gott, darüber Schriftspalten, unten und oben eine Leiste"""
        b = h * .95 / dicht
        n = max(1, round((u1 - u0) / b))
        self.leiste(u0, u1, z0, h * .012, max(1, int((u1 - u0) / 3))); self.leiste(u0, u1, z0 + h * .985, h * .012, max(1, int((u1 - u0) / 3)))
        for i in range(n):
            m = u0 + (u1 - u0) * (i + .5) / n
            self.figur(m - h * .26, z0 + h * .02, h * .80, 1, 0); self.figur(m + h * .30, z0 + h * .02, h * .80, -1, int(self.r.integers(1, 3)))
            for k in (-.03, .06):
                self.spalte(m + k * h, z0 + h * .66, z0 + h * .97, h * .075)


def rohr(rad):
    """Fläche eines Drehkörpers: rad(z) = Halbmesser; u läuft als Bogenlänge am Halbmesser bei z 0 gemessen"""
    def P(u, z, d):
        r = rad(z)
        a = u / rad.bezug
        return ((r + d) * math.cos(a), (r + d) * math.sin(a), z)
    return P


def saeulenform(M, name, st, gross, fein=False):
    """Papyrussäule: gross = offene Dolde (Mittelschiff von Karnak, 21 m), sonst geschlossene Knospe (14,7 m). Mit Fußscheibe und Deckplatte"""
    N, n = M.netz(name), ((30, 16, 8) if gross else (24, 14, 7))[st]
    if gross:
        fuss, schaft = [(2.35, -.5), (2.42, .12), (2.30, .48)], [(1.60, .48), (1.74, 1.1), (1.79, 2.2), (1.74, 5.), (1.66, 9.), (1.57, 13.), (1.53, 15.0)]
        band, dolde = [(1.53, 15.0), (1.61, 15.06), (1.60, 16.15), (1.52, 16.2)], [(1.52, 16.2), (1.55, 16.9), (1.68, 17.6), (1.93, 18.2), (2.28, 18.65), (2.66, 18.95), (2.74, 19.12), (2.68, 19.3)]
        platte, hoch = 1.46, 20.9
    else:
        fuss, schaft = [(1.80, -.5), (1.85, .10), (1.76, .40)], [(1.20, .40), (1.33, .9), (1.38, 1.8), (1.34, 4.), (1.26, 7.), (1.18, 9.6)]
        band, dolde = [(1.18, 9.6), (1.24, 9.65), (1.23, 10.5), (1.17, 10.55)], [(1.17, 10.55), (1.40, 10.95), (1.44, 11.4), (1.38, 12.2), (1.24, 13.0), (1.13, 13.35)]
        platte, hoch = 1.10, 14.45
    weg = lambda l: l if st == 0 else [l[0]] + l[1:-1][::(2 if st == 1 else 3)] + [l[-1]]
    N.dreh(fuss if st < 2 else [fuss[0], fuss[-1]], 'fuss', n, zu=False)
    f, s = fuss[-1], schaft[0]
    N.dreh([f, s], 'fuss', n, zu=False)
    N.dreh(weg(schaft), 'stein', n, zu=False)
    if st == 0:
        N.dreh(band, 'stein', n, zu=False)
    N.dreh(([band[-1]] if st == 0 else [schaft[-1]]) + weg(dolde)[1:], 'stein', n, zu=False)
    ob = dolde[-1]
    N.dreh([ob, (platte * .9, ob[1] + .01)], 'stein', n, zu=False)
    N.quader(-platte, -platte, ob[1], platte, platte, hoch, 'stein', ohne='u' if gross else '')
    if fein:
        l = schaft + dolde[1:]
        rad = lambda z: float(np.interp(z, [q[1] for q in l], [q[0] for q in l]))
        rad.bezug = schaft[3][0]
        U = 2 * math.pi * rad.bezug
        K = Relief(N, rohr(rad), 'stein', 7 if gross else 5, .035)
        k = 1. if gross else .72
        for i in range(12):  # Blattkranz am Fuß
            u, b = U * i / 12, U / 24
            for q, h in ((1., 2.1), (.62, 1.55)):
                K.form([(u - b * q, .75 * k), (u + b * q, .75 * k), (u + b * q * .55, (.75 + h * .55) * k), (u, (.75 + h) * k), (u - b * q * .55, (.75 + h * .55) * k)], .02)
        z = 3.05 * k
        K.leiste(0, U, z, .08 * k, 16)
        for i in range(8):
            K.ring(U * (i + .5) / 8, z + .42 * k, .72 * k, 1.55 * k)
        z = 5.35 * k
        K.leiste(0, U, z, .08 * k, 16)
        K.szene(0, U, z + .15 * k, (6.2 if gross else 3.4) * (1. if gross else 1.), 1.35)
        z = 11.8 if gross else 7.45
        K.leiste(0, U, z, .08 * k, 16)
        for i in range(8):
            K.ring(U * (i + .5) / 8, z + .35 * k, .70 * k, 1.5 * k)
        K.leiste(0, U, z + 2.2 * k, .08 * k, 16)
        for i in range(5 if gross else 0):
            K.leiste(0, U, 15.1 + .2 * i, .10, 16)
        if gross:  # Blätter an der Dolde
            for i in range(16):
                u, b = U * i / 16, U / 32
                K.form([(u - b, 16.3), (u + b, 16.3), (u + b * .5, 17.4), (u, 18.2), (u - b * .5, 17.4)], .03)
    return N


SAND = (.30, .235, .165)
STEIN = dict(einfarbig=True, streu=True, var=.10, schmutz=.32, dreck=(.13, .10, .075), streifen=.16, patina=.10)


def stoffe(M, hell=.31):
    M.foto('stein', 'Rock019', 3.2, hell=hell, farbe=(1.34, 1., .72), rau=1.4, kante=.012, **STEIN)
    M.foto('sockel', 'sandstone_blocks_05', 2.6, nk=.5, hell=hell * .97, farbe=(1.32, 1., .74), kante=.02, **{**STEIN, 'streu': False})
    M.foto('fuss', 'Rock019', 3., hell=hell * 1.06, farbe=(1.30, 1., .76), rau=1.3, kante=.03, **STEIN)


def sphinx(kopf):
    """kopf: 'mensch', 'widder' oder 'rest'"""
    def bau(lib, aus):
        name = {'mensch': 'Sphinx der Allee von Luxor', 'widder': 'Widdersphinx', 'rest': 'Zerbrochene Sphinx'}[kopf]
        M = Mal('sphinx_' + kopf, lib, aus, name=name, art='typ', atlas=(1024, 512, 128), gross=.5, glatt=48.)
        stoffe(M)
        from mark_figur import figur
        k, hs = (1.42, 1.52) if kopf == 'widder' else (1., 1.02)
        teile = {'mensch': FORMEN['mensch'], 'widder': FORMEN['widder'], 'rest': loewe}[kopf]()
        ob = figur(*netzhaut(teile, .018 if kopf == 'widder' else .022), name='leib')
        if kopf == 'mensch':
            m, mitte, unten, weit = KOPF['mensch']
            ob = M.verschmelze([ob, bueste(M, m, mitte, unten, weit)], .0125, 1)
        elif kopf == 'rest':
            M.schneide(ob, (0, .20, .86), (.12, -.62, -.78))
            M.schneide(ob, (.10, 1.12, .2), (-.35, -.93, .1))
            ob = M.verschmelze([ob], .02, 1)
        verwittert(M, ob, .008 if kopf != 'rest' else .030, .0018 if kopf != 'rest' else .009, {'mensch': 1.3, 'widder': 4.1, 'rest': 2.2}[kopf])
        M.forme(ob, lambda co, _: co * k + np.array([[0, 0, hs]]))
        M.material(ob, 'stein')
        soc = [M.netz('sockel%d' % st) for st in (0, 1, 2)]
        fein = [ob]
        for st in (0, 1, 2):
            if kopf == 'widder':
                sockel_kehle(soc[st], .44 * k + .05, 1.36 * k + .05, hs, st)
            else:
                ringe(soc[st], [(.60, 1.62, -.35), (.60, 1.62, .30), (.545, 1.52, .305), (.53, 1.50, hs)] if st < 2 else [(.60, 1.62, -.35), (.53, 1.50, hs)], 'sockel')
        for st in (0, 1, 2):
            N = M.netz('leib%d' % st)
            # Kopf und, beim Widder, das Königsbild vor der Brust bekommen mehr Dreiecke als ihr Flächenanteil
            oben = {'mensch': lambda c: (c[:, 2] > hs + 1.0) & (c[:, 1] > .45), 'widder': lambda c: (c[:, 1] > .55 * k) & (c[:, 2] > hs + .42 * k), 'rest': None}[kopf]
            N.aus(M.dezimiere(ob, (3000, 760, 100)[st], 'l%d' % st, (oben, (.52, .5, .4)[st]) if oben else None), 'stein')
            M.stufe(st, [N, soc[st]], quelle=[ob, M.objekt([soc[0]], 'sockelfein')], kaefig=(.03, .07, .20)[st])
        M.fertig(licht=LICHT, b=1.3 if kopf == 'widder' else 1.1, t=4.0 if kopf == 'widder' else 3.05, h=hs + (1.86 * k if kopf != 'rest' else .95), vorn='y', gleich=True)
    return bau


def leer(lib, aus):
    """Sockel, von dem die Sphinx fehlt: bestoßen, daneben ein Rest"""
    M = Mal('sphinx_sockel', lib, aus, name='Leerer Sockel', art='typ', atlas=(512, 256, 128), gross=.5, glatt=50.)
    stoffe(M)
    a, b = brocken(M, 1.12, 3.06, 1.05, 11, -.35, .035), brocken(M, .80, 1.15, .50, 12, .62, .05)
    M.forme(b, lambda co, _: co + np.array([[.04, -.72, 0.]]))
    ob = M.verschmelze([a, b], .035, 1)
    verwittert(M, ob, .012, .006, 3.3)
    M.material(ob, 'sockel')
    for st in (0, 1, 2):
        N = M.netz('block%d' % st)
        N.aus(M.dezimiere(ob, (620, 200, 48)[st], 'b%d' % st), 'sockel')
        M.stufe(st, [N], quelle=[ob], kaefig=(.03, .07, .15)[st])
    M.fertig(licht=LICHT, b=1.12, t=3.06, h=1.1, vorn='y', gleich=True)


def saeule(gross):
    def bau(lib, aus):
        M = Mal('saeule_papyrus_' + ('gross' if gross else 'klein'), lib, aus, name='Papyrussäule', art='typ', atlas=(2048, 1024, 256), gross=1.6, glatt=38.)
        stoffe(M, .30)
        netze = [saeulenform(M, 's%d' % st, st, gross) for st in (0, 1, 2)]
        fein = M.objekt([saeulenform(M, 'fein', 0, gross, True)], 'urbild')
        for st in (0, 1, 2):
            M.stufe(st, [netze[st]], quelle=[fein], kaefig=(.06, .16, .4)[st])
        M.fertig(licht=LICHT, b=4.8 if gross else 3.7, t=4.8 if gross else 3.7, h=20.9 if gross else 14.45, vorn='y', gleich=True)
    return bau


def ramses(lib, aus):
    from mark_figur import figur
    M = Mal('koloss_sitz', lib, aus, name='Sitzender Ramses', art='typ', atlas=(1024, 1024, 256), gross=1.2, glatt=48.)
    M.foto('granit', 'Granite002B', 2.2, einfarbig=True, hell=.24, farbe=(1.12, 1., .86), schmutz=.35, var=.14, streifen=.25, kante=.012, rau=.9)
    m, mitte, unten, weit = KOPF['koloss']
    ob = M.verschmelze([figur(*netzhaut(koloss(), .06), name='leib'), bueste(M, m, mitte, unten, weit)], .034, 1)
    verwittert(M, ob, .02, .0, .7)
    M.material(ob, 'granit')
    for st in (0, 1, 2):
        N = M.netz('k%d' % st)
        N.aus(M.dezimiere(ob, (4200, 1000, 150)[st], 'k%d' % st), 'granit')
        M.stufe(st, [N], quelle=[ob], kaefig=(.08, .2, .5)[st])
    M.fertig(licht=LICHT, b=3.3, t=4.7, h=9.45, vorn='y', gleich=True)


def obelisk(lib, aus):
    from mark_paris2 import obeliskform
    M = Mal('obelisk_aegypten', lib, aus, name='Obelisk', art='typ', atlas=(2048, 512, 128), gross=1.2)
    gr = dict(einfarbig=True, schmutz=.35, var=.12, streifen=.3, kante=.006, rau=.7)
    M.foto('rosa', 'Granite002B', 1.6, hell=.25, farbe=(1.22, 1., .80), **gr)
    M.farbton('rosazeichen', (.16, .12, .085), rau=.85, schmutz=0, var=.05, kante=0)
    M.foto('sockel', 'Granite002B', 1.8, hell=.24, farbe=(1.18, 1., .82), **gr)
    M.winkel = 40.

    def ganz(name, st, fein=False):
        B = obeliskform(M, name, st, z0=1.1, h=23.9, u=1.25, o=.80, fein=fein, spitze='rosa', sockel=False)
        ringe(B.N, [(1.95, 1.95, -.5), (1.95, 1.95, 1.1)], 'sockel')
        return B.N
    fein = M.objekt([ganz('fein', 0, True)], 'urbild')
    for st in (0, 1, 2):
        M.stufe(st, [ganz('o%d' % st, st)], quelle=[fein], kaefig=(.05, .1, .25)[st])
    M.fertig(licht=LICHT, b=3.9, t=3.9, h=25., vorn='y', gleich=True)


ALLE = {'sphinx_mensch': sphinx('mensch'), 'sphinx_widder': sphinx('widder'), 'sphinx_rest': sphinx('rest'), 'sphinx_sockel': leer, 'saeule_papyrus_gross': saeule(True), 'saeule_papyrus_klein': saeule(False), 'koloss_sitz': ramses, 'obelisk_aegypten': obelisk}

if __name__ == '__main__':
    a = argumente()
    for n in a[2:] or ALLE:
        ALLE[n](a[0], a[1])
