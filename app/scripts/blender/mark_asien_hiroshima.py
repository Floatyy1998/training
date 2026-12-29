# Wahrzeichen Hiroshima: Friedensdenkmal (Atombombenkuppel), die Ruine der Industrie- und Handelsausstellungshalle von 1915, so wie sie heute erhalten wird. Grundriss und Mauerhöhen aus OpenStreetMap, Öffnungen nach Fotos
# Achsen: x Osten, y Norden, z oben, Meter, Ursprung Mitte. Aufruf: blender -b --factory-startup -P mark_asien_hiroshima.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente  # noqa: E402
from mark_teile_asien import UNTEN, MalA, arbeite, boden, quaderz, welt  # noqa: E402


class Mauer:
    """Mauer entlang eines Linienzugs, außen rechts der Laufrichtung. oben: Höhenverlauf [(Weg, z), ...], dazwischen kleine Ausbrüche (rauh); oeff: Öffnungen (von, bis, unten, oben)"""

    def __init__(s, N, st, pfad, dick, oben, oeff=(), aussen='putz', innen='ziegel', rauh=.10, saat=1, zu=False, kappe='bruch', unten=UNTEN, schlicht=False):
        s.schlicht = schlicht
        s.N, s.st, s.pfad, s.d, s.zu, s.oeff, s.unten = N, st, pfad, dick, zu, [tuple(o) for o in oeff], unten
        s.mat = (aussen, innen)
        blind = []
        if st == 2 and schlicht:  # Fernstufe: Öffnungen als dunkle Felder statt Löcher
            blind, s.oeff = s.oeff, []
            oben = [oben[0]] + [b for a, b, c in zip(oben, oben[1:], oben[2:]) if b[0] - a[0] > .8 or abs(b[1] - a[1]) > 1.2] + [oben[-1]]
        P = pfad + ([pfad[0]] if zu else [])
        s.weg = [0.]
        for a, b in zip(P, P[1:]):
            s.weg.append(s.weg[-1] + math.dist(a, b))
        s.P, s.L = P, s.weg[-1]
        s.nor = []  # Gehrung je Ecke
        m = len(P) - 1
        r = [((b[1] - a[1]) / math.dist(a, b), -(b[0] - a[0]) / math.dist(a, b)) for a, b in zip(P, P[1:])]
        for i in range(m + 1):
            p, q = (r[i - 1] if i else (r[-1] if zu else r[0])), (r[i] if i < m else (r[0] if zu else r[-1]))
            k = 1 + p[0] * q[0] + p[1] * q[1]
            s.nor.append(((p[0] + q[0]) / k, (p[1] + q[1]) / k))
        s.r = r
        z0 = lambda u: next((za + (zb - za) * (u - a) / max(b - a, 1e-6) for (a, za), (b, zb) in zip(oben, oben[1:]) if a <= u <= b), oben[-1][1])
        rnd, stufe = random.Random(saat), (.55, 2.1, 4.)[st]
        us = {0., s.L} | set(s.weg) | {u for u, _ in oben if 0 < u < s.L} | {o[k] for o in s.oeff for k in (0, 1) if 0 < o[k] < s.L}
        if rauh and st < 2:
            us |= {stufe * (k + rnd.random() * .7) for k in range(1, int(s.L / stufe))}
        us = sorted(us)
        s.us = [us[0]] + [b for a, b in zip(us, us[1:]) if b - a > .04 or b in s.weg or any(b in o[:2] for o in s.oeff)]
        zz = {u: z0(u) + (rnd.uniform(-1.6, .6) * rauh if st < 2 and u not in s.weg else 0.) for u in s.us}
        s.zz = zz
        for a, b in zip(s.us, s.us[1:]):
            s._spalte(a, b, zz[a], zz[b], kappe, rnd)
        for a, b, c, d in blind:
            q = [a] + [w for w in s.weg if a + .05 < w < b - .05] + [b]
            for a, b in zip(q, q[1:]):
                a, b = a + 1e-6, b - 1e-6
                N.flaeche([s.p(a, 0, c, .02), s.p(b, 0, c, .02), s.p(b, 0, d, .02), s.p(a, 0, d, .02)], 'nacht')
        if not zu:
            for u, v in ((0., 1), (s.L, -1)):
                q = [s.p(u, 0, s.unten), s.p(u, 1, s.unten), s.p(u, 1, zz[s.us[0] if v > 0 else s.us[-1]]), s.p(u, 0, zz[s.us[0] if v > 0 else s.us[-1]])]
                N.flaeche(q if v < 0 else q[::-1], kappe)

    def ort(s, u):
        i = max(0, min(len(s.r) - 1, next((k for k in range(len(s.r)) if u <= s.weg[k + 1] + 1e-6), len(s.r) - 1)))
        return i, (u - s.weg[i]) / max(s.weg[i + 1] - s.weg[i], 1e-9)

    def p(s, u, tief, z, vor=0.):
        """Punkt am Weg u; tief 0 = Außenseite, 1 = Innenseite"""
        i, t = s.ort(u)
        a, b = s.P[i], s.P[i + 1]
        n0, n1 = s.nor[i], s.nor[i + 1]
        o = s.d * (.5 - tief) + (vor if tief < .5 else -vor)
        return (a[0] + n0[0] * o + (b[0] + n1[0] * o - a[0] - n0[0] * o) * t, a[1] + n0[1] * o + (b[1] + n1[1] * o - a[1] - n0[1] * o) * t, z)

    def _spalte(s, a, b, za, zb, kappe, rnd):
        N, m = s.N, (a + b) / 2
        i = s.ort(m)[0]
        aus = s.mat[0] if isinstance(s.mat[0], str) else s.mat[0][i]  # je Abschnitt eigene Außenseite
        a_, b_ = a + 1e-7, b - 1e-7
        lo = sorted((o[2], o[3]) for o in s.oeff if o[0] < m < o[1])
        st, z = [], s.unten
        for u, o in lo:
            if u >= min(za, zb):
                break
            st.append((z, z, u, u, False))
            z = o
        if z < min(za, zb) - .05:
            st.append((z, z, za, zb, True))
        pa, pi = N.mal.plan((*s.r[i], 0)), N.mal.plan((-s.r[i][0], -s.r[i][1], 0))
        L = s.weg
        for k, (u0, u1, o0, o1, ganz) in enumerate(st):
            N.flaeche([s.p(a_, 0, u0), s.p(b_, 0, u1), s.p(b_, 0, o1), s.p(a_, 0, o0)], aus, plan=pa)
            N.flaeche([s.p(b_, 1, u1), s.p(a_, 1, u0), s.p(a_, 1, o0), s.p(b_, 1, o1)], s.mat[1], plan=pi)
            N.flaeche([s.p(a_, 0, o0), s.p(b_, 0, o1), s.p(b_, 1, o1), s.p(a_, 1, o0)], kappe if ganz else aus)
            if k:
                N.flaeche([s.p(a_, 1, u0), s.p(b_, 1, u1), s.p(b_, 0, u1), s.p(a_, 0, u0)], aus)
        for o in s.oeff:  # Leibungen
            for u, v in ((o[0], 1), (o[1], -1)):
                if (abs(u - a) < 1e-6 and v > 0) or (abs(u - b) < 1e-6 and v < 0):
                    zo = min(o[3], za if v > 0 else zb)
                    if zo > o[2]:
                        q = [s.p(u, 0, o[2]), s.p(u, 1, o[2]), s.p(u, 1, zo), s.p(u, 0, zo)]
                        N.flaeche(q if v > 0 else q[::-1], aus)

    def leiste(s, z0, z1, vor, mat, von=0., bis=None, tief=.05):
        """Gesims entlang der Außenseite"""
        bis = s.L if bis is None else bis
        us = [von] + [w for w in s.weg if von + .05 < w < bis - .05] + [bis]
        for a, b in zip(us, us[1:]):
            a_, b_ = a + 1e-7, b - 1e-7
            q = lambda u, v, z: s.p(u, 0, z, v)
            s.N.flaeche([q(a_, vor, z0), q(b_, vor, z0), q(b_, vor, z1), q(a_, vor, z1)], mat)
            s.N.flaeche([q(a_, vor, z1), q(b_, vor, z1), q(b_, -tief, z1), q(a_, -tief, z1)], mat)
            s.N.flaeche([q(a_, -tief, z0), q(b_, -tief, z0), q(b_, vor, z0), q(a_, vor, z0)], mat)
        for u, v in ((von, 1), (bis, -1)):
            p = [s.p(u, 0, z0, -tief), s.p(u, 0, z0, vor), s.p(u, 0, z1, vor), s.p(u, 0, z1, -tief)]
            s.N.flaeche(p if v > 0 else p[::-1], mat)

    def pfeiler(s, u0, u1, z0, z1, vor, mat, tief=.05, innen=False):
        """Lisene oder Fensterpfosten: Kasten vor der Außenseite"""
        a, b = s.p(u0, 0, 0), s.p(u1, 0, 0)
        L = math.dist(a, b)
        F = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (b[1] - a[1]) / L, -(b[0] - a[0]) / L)
        quaderz(s.N, F, -L / 2, L / 2, -tief, vor, z0, z1, mat, '' if innen else 'h')

    def pfosten(s, mat='putz', breit=.20):
        """Zwei stehen gebliebene Betonpfosten in jeder breiten Öffnung"""
        for o in s.oeff:
            b = o[1] - o[0]
            if b > 1.7 and s.st < 2 and not (s.st and s.schlicht):
                zo = min(o[3], min(z for u, z in s.zz.items() if o[0] - .1 <= u <= o[1] + .1))
                for k in (1, 2):
                    u = o[0] + b * k / 3
                    s.pfeiler(u - breit / 2, u + breit / 2, o[2], zo, -.10, mat, .10 + breit, True)

    def baenke(s, mat='putz'):
        """Fensterbänke und ein flaches Feld darunter"""
        for o in s.oeff:
            if s.st == 0 and o[2] > .7:
                s.pfeiler(o[0] - .12, o[1] + .12, o[2] - .16, o[2], .12, mat)

    def belag(s, mat, u0, u1, z0, z1, saat=1, seite=0, zack=.35):
        """Großes, ausgefranstes Feld stehen gebliebenen Putzes"""
        if s.st == 2:
            return
        rnd, sch = random.Random(saat), (.45, .9)[s.st]
        w = lambda: rnd.uniform(0, zack)
        a, b = max(1, int((u1 - u0) / sch)), max(1, int((z1 - z0) / sch))
        um = [(u0 + (u1 - u0) * i / a, z0 + w()) for i in range(a)] + [(u1 - w(), z0 + (z1 - z0) * i / b) for i in range(b)] + [(u1 - (u1 - u0) * i / a, z1 - w()) for i in range(a)] + [(u0 + w(), z1 - (z1 - z0) * i / b) for i in range(b)]
        p = [s.p(u, seite, z, .014) for u, z in um]
        s.N.flaeche(p if seite == 0 else p[::-1], mat)

    def flecken(s, mat, wieviel, r0, r1, seite=0, saat=5, z0=.3, z1=99., bei=None):
        """Unregelmäßige Flecken: freigelegte Ziegel oder stehen gebliebener Putz, nie über Öffnungen oder den Rand hinaus"""
        if s.st == 2:
            return
        rnd, n = random.Random(saat), 0
        for versuch in range(wieviel * 12):
            if n >= wieviel:
                break
            u, r = rnd.uniform(.2, s.L - .2), rnd.uniform(r0, r1)
            if bei:
                u = rnd.uniform(*bei)
            ob = min(z for w, z in s.zz.items() if abs(w - u) < r + .7) if any(abs(w - u) < r + .7 for w in s.zz) else 0
            z = rnd.uniform(z0, min(z1, ob))
            m, h = 11 if s.st == 0 else 7, r * rnd.uniform(.7, 1.6)
            dreh = rnd.random()
            um = [(u + r * q * math.cos(w), z + h * q * math.sin(w)) for w, q in ((2 * math.pi * (k + dreh) / m, rnd.uniform(.62, 1.12)) for k in range(m))]
            ul, ur, zu, zo = min(p[0] for p in um), max(p[0] for p in um), min(p[1] for p in um), max(p[1] for p in um)
            if ul < .05 or ur > s.L - .05 or zu < .05 or zo > ob - .12:
                continue
            if any(ul < w < ur for w in s.weg[1:-1]) or any(o[0] < ur + .04 and o[1] > ul - .04 and o[2] < zo + .1 and o[3] > zu - .1 for o in s.oeff):
                continue
            p = [s.p(w, seite, q, .012 + .004 * (n % 3)) for w, q in um]
            s.N.flaeche(p if seite == 0 else p[::-1], mat)
            n += 1


def stab(N, a, b, r, mat, n=4):
    """Stahlstab von a nach b"""
    import numpy as np
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    l = np.linalg.norm(d)
    if l < 1e-6:
        return
    d /= l
    h = np.array((0, 0, 1.)) if abs(d[2]) < .9 else np.array((1., 0, 0))
    e = np.cross(d, h)
    e /= np.linalg.norm(e)
    f = np.cross(d, e)
    k = [e * math.cos(2 * math.pi * i / n) * r + f * math.sin(2 * math.pi * i / n) * r for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        N.flaeche([tuple(a + k[i]), tuple(a + k[j]), tuple(b + k[j]), tuple(b + k[i])], mat)


MX, MY, KA, KB = -6.15, -1.5, 5.22, 4.36  # Trommel: Mitte und halbe Achsen der Mauermitte


def _kuppel(N, st):
    """Stahlgerippe der Kuppel: zwölf Binder aus Ober- und Untergurt, Zwischenrippen, Ringe und Schrägen, leicht verbogen"""
    rnd, H, z0 = random.Random(8), 5.15, 19.75
    n, m = (24, 16, 10)[st], (7, 5, 2)[st]
    wack = {}

    def P(i, k, innen=0.):
        """i: Rippe, k: Höhe 0..m"""
        w, t = 2 * math.pi * i / n, k / m * math.pi / 2 * .93
        q = wack.setdefault((i % n, k), [rnd.uniform(-1, 1) * .055 * (k > 0) for _ in range(3)])
        a, b, h = KA + .05 - innen, KB + .05 - innen, H - innen
        return (MX + a * math.cos(t) * math.cos(w) + q[0], MY + b * math.cos(t) * math.sin(w) + q[1], z0 + h * math.sin(t) + q[2])
    r = (.050, .060, .085)[st]
    for i in range(n):
        for k in range(m):
            stab(N, P(i, k), P(i, k + 1), r if i % 2 == 0 else r * .75, 'stahl', 4 if st == 0 else 3)
    for k in range(1, m + 1):
        for i in range(n):
            stab(N, P(i, k), P(i + 1, k), r * .75, 'stahl', 4 if st == 0 else 3)
    if st < 2:
        for i in range(0, n, 2):  # Untergurt der Binder mit Streben
            for k in range(m - 1):
                stab(N, P(i, k, .42), P(i, k + 1, .42), .038, 'stahl', 3)
                if st == 0:
                    stab(N, P(i, k), P(i, k + 1, .42), .024, 'stahl', 3)
                    stab(N, P(i, k, .42), P(i, k), .024, 'stahl', 3)
    if st == 0:
        for i in range(n):
            for k in range(m - 1):
                if rnd.random() < .62:
                    stab(N, P(i, k), P(i + 1, k + 1), .022, 'stahl', 3)
                if rnd.random() < .35:  # Stummel der abgerissenen Schalung
                    a = P(i, k + 1)
                    stab(N, a, (a[0] + (a[0] - MX) * .035, a[1] + (a[1] - MY) * .035, a[2] + .16), .022, 'stahl', 3)
    # Fußring aus Stahl
    k = 40 if st == 0 else 20 if st == 1 else 10
    q = [(math.cos(2 * math.pi * i / k), math.sin(2 * math.pi * i / k)) for i in range(k)]
    for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
        p = lambda u, v, o, z: (MX + (KA + o) * u, MY + (KB + o) * v, z)
        N.flaeche([p(a, b, .30, 19.45), p(c, d, .30, 19.45), p(c, d, .22, 19.95), p(a, b, .22, 19.95)], 'ringstahl')
        N.flaeche([p(a, b, .22, 19.95), p(c, d, .22, 19.95), p(c, d, -.25, 19.95), p(a, b, -.25, 19.95)], 'ringstahl')
        N.flaeche([p(c, d, -.25, 19.5), p(a, b, -.25, 19.5), p(a, b, -.25, 19.95), p(c, d, -.25, 19.95)], 'ringstahl')


def _dom(M, st):
    N = M.netz('dom%d' % st)
    F = lambda us, *z: [(a, b, z0, z1) for z0, z1 in z for a, b in us]
    # ---- Trommel mit acht Fensterachsen in vier Geschossen
    k = (48, 24, 12)[st]
    el = [(MX + KA * math.cos(2 * math.pi * i / k), MY + KB * math.sin(2 * math.pi * i / k)) for i in range(k)]
    U = [0.]
    for a, b in zip(el, el[1:] + el[:1]):
        U.append(U[-1] + math.dist(a, b))
    L = U[-1]
    ax = [L * (i + .5) / 8 for i in range(8)]
    D = Mauer(N, st, el, .55, [(0, 19.45), (L, 19.45)], F([(u - 1.12, u + 1.12) for u in ax], (.4, 3.1), (4.75, 8.1), (10.5, 13.6), (15.9, 18.15)) if st < 2 else F([(u - 1.0, u + 1.0) for u in ax], (15.9, 18.1)), 'putz', 'putzinnen', 0., 3, True, 'putz')
    D.pfosten(breit=.24)
    if st < 2:
        D.leiste(18.75, 19.05, .16, 'putz')
        D.leiste(19.05, 19.45, .26, 'putz')
        D.leiste(14.75, 14.95, .10, 'putz')
        D.leiste(9.75, 9.95, .08, 'putz')
    if st == 0:
        for i in range(8):  # Lisenen zwischen den Achsen, Brüstungsfelder mit Kästchen
            u = L * i / 8 or .001
            D.pfeiler(max(u - .55, .001), u + .55, 4.2, 18.75, .10, 'putz')
            for z0, z1 in ((8.45, 9.55), (13.95, 14.65)):
                for q in (-.74, 0, .74):
                    D.pfeiler(ax[i] + q - .30, ax[i] + q + .30, z0, z1, .07, 'putz')
    D.flecken('hell', 10, .3, .9, 0, 11, 4.5, 19)
    D.flecken('ziegel', 6, .25, .6, 0, 12, 4.5, 12)
    _kuppel(N, st)
    # ---- Mittelbau zum Fluss: zwei mächtige Pfeiler, dazwischen offene Fenster
    g = 15.9022  # hier beginnt die Südseite
    B = Mauer(N, st, [(-9.6, 1.75), (-17.4, .1), (-15.75, -7.65), (-7.8, -5.95), (-4.1, -5.55)], .62, [(0, 16.2), (3.2, 15.4), (5.5, 16.6), (7.97, 16.7), (9.5, 16.6), (9.55, 14.2), (13.1, 13.9), (13.15, 17.), (g + 4.9, 16.95), (g + 5., 16.3), (g + 6.3, 16.9), (g + 7.2, 16.95), (g + 8.4, 15.5), (g + 9.6, 14.6), (g + 11.8, 14.)],
              F([(9.75, 12.95)], (9.35, 12.7), (4.95, 8.15)) + [(10.2, 12.5, .1, 3.2)] + F([(2.2, 3.7)], (10., 12.2), (5.2, 7.4)) + F([(g + 2.05, g + 2.95)], (14.2, 15.7), (9.6, 12.4), (4.9, 7.6)) + F([(g + 6.05, g + 7.55)], (13., 15.), (8.6, 11.3), (4.2, 6.9), (.1, 2.8)), ['putz', 'putz', 'ziegelp', 'ziegelp'], 'ziegel', .09, 21)
    B.pfosten(breit=.26)
    B.baenke()
    if st < 2:
        # Betonecke mit Lisenen links, daneben das Ziegelmauerwerk mit Putzresten
        B.pfeiler(g + .001, g + 1.75, 4.9, 16.35, .10, 'putz')
        B.pfeiler(g + 3.2, g + 4.7, 4.9, 16.35, .10, 'putz')
        for z0, z1 in ((4.2, 4.9), (7.6, 9.6), (12.4, 14.2), (15.7, 16.35)):
            B.pfeiler(g + 1.75, g + 3.2, z0, z1, .06, 'putz')
        B.pfeiler(8., 9.55, 4.9, 15.9, .10, 'putz')
        B.pfeiler(13.1, g - .001, 4.9, 16.35, .10, 'putz')
        B.leiste(16.35, 16.62, .20, 'putz', 13.1, g + 4.9)
        B.leiste(16.62, 17.02, .34, 'putz', 13.1, g + 4.9)
        B.leiste(15.95, 16.45, .16, 'putz', 7.97, 9.5)
        B.leiste(13.55, 13.95, .12, 'putz', 9.55, 13.1)
        B.leiste(8.35, 8.6, .08, 'putz', 9.55, 13.1)
        # Quadersockel mit schwerem Gesims
        B.leiste(3.75, 4.05, .42, 'putz', 5.2, g + 1.9)
        B.leiste(4.05, 4.95, .22, 'putz', 5.2, g + 1.9)
        if st == 0:
            for a, b in ((8.05, 15.85), (g + .1, g + 1.8)):  # Würfelreihe über dem Gesims
                n = round((b - a) / .62)
                for i in range(n):
                    u = a + (b - a) * (i + .5) / n
                    B.pfeiler(u - .17, u + .17, 4.25, 4.75, .30, 'putz')
                    B.pfeiler(u - .10, u + .10, 3.50, 3.75, .32, 'putz')
            for i in range(9):  # Fugen des Quadersockels als vorstehende Lagen
                for a, b in ((8.0, 10.1), (12.6, 15.85)):
                    B.pfeiler(a, b, .06 + i * .38, .40 + i * .38, .10, 'sockel')
            for i in range(7):  # Zahnreihen an den Pfeilerköpfen
                for a, b in ((8.0, 9.55), (13.1, 15.9), (g, g + 1.7), (g + 3.25, g + 4.65)):
                    u = a + (b - a) * (i + .5) / 7
                    B.pfeiler(u - .07, u + .07, 14.6, 15.4, .15, 'putz')
    B.flecken('putzrest', 16, .6, 1.7, 0, 31, .4, 12.6, (g + 5., g + 11.6))
    for i, q in enumerate(((5., 6.02, 7.2, 12.3), (5.05, 8.1, 11.45, 12.75), (7.58, 8.1, 8., 11.6), (5.05, 6.02, 4.3, 6.9), (7.58, 8.1, 4.4, 7.4), (6.1, 8.1, 7.15, 8.45), (8.17, 10.2, 8.8, 12.2), (8.17, 11.6, 4.4, 8.2))):
        B.belag('putzrest' if i % 3 else 'hell', g + q[0], g + q[1], q[2], q[3], 40 + i)
    B.flecken('misch', 12, .5, 1.3, 0, 32, 3., 15.5, (g + 5., g + 11.6))
    B.flecken('putzrest', 12, .5, 1.3, 1, 33)
    B.flecken('hell', 6, .3, .8, 0, 34, 5., bei=(.2, g))
    # ---- Ziegelwände südlich der Kuppel
    C = Mauer(N, st, [(-4.05, -5.6), (-2.1, -13.3)], .55, [(0, 14.7), (1.1, 15.1), (4.3, 14.9), (5.6, 14.3), (6.5, 13.4), (7.1, 12.4), (7.94, 11.3)], F([(.85, 2.95), (4.35, 6.45)], (9.3, 12.3), (4.6, 7.7), (.4, 3.1)), 'ziegel', 'ziegelp', .20, 41, schlicht=True)
    C.pfosten()
    E = Mauer(N, st, [(-2.1, -13.3), (5., -11.4)], .55, [(0, 11.3), (.5, 12.5), (1.1, 12.1), (1.2, 10.1), (1.9, 10.3), (2.3, 11.2), (3.0, 11.1), (3.05, 9.0), (4.6, 8.8), (6.2, 8.5), (7.35, 8.2)], [(1.15, 2.2, 5.4, 8.5), (4.0, 5.1, 4.7, 6.4), (4.0, 5.1, .4, 2.8)], 'ziegel', 'ziegelp', .18, 42, schlicht=True)
    for W, q in ((C, 51), (E, 54)):
        W.flecken('misch', 9, .4, 1.2, 0, q)
        W.flecken('putzrest', 6, .4, 1.0, 1, q + 1)
        if st < 2:
            for z in (3.9, 8.6):
                W.leiste(z, z + .22, .05, 'putzrest', .05, W.L - .3)
    # ---- Flügel nördlich der Kuppel
    H = Mauer(N, st, [(-5.85, 3.1), (-6.8, 10.85)], .55, [(0, 14.2), (1.0, 14.8), (2.6, 14.1), (4.2, 14.9), (6.3, 14.2), (7.0, 13.6), (7.8, 13.7)], F([(1.0, 3.1), (4.5, 6.6)], (9.4, 12.5), (4.8, 7.9), (.5, 3.1)), 'putz', 'ziegel', .16, 61, schlicht=True)
    I = Mauer(N, st, [(-5.2, 11.1), (-6.8, 10.85), (-11.35, 10.2)], .55, [(0, 12.), (1.6, 13.6), (3.6, 13.4), (4.1, 12.7), (5.0, 11.2), (5.6, 9.4), (6.2, 8.8)], [], 'ziegel', 'ziegelp', .22, 62)
    H.pfosten()
    H.baenke()
    if st < 2:
        H.leiste(13.1, 13.45, .22, 'putz', .1, 6.9)
        H.leiste(8.55, 8.8, .08, 'putz', .1, 7.6)
        for u in (.45, 3.8, 7.15):
            H.pfeiler(u - .35, u + .35, 4.2, 13.1, .10, 'putz')
    I.flecken('misch', 6, .4, 1.1, 0, 63)
    H.flecken('ziegel', 5, .3, .7, 0, 64, 4.)
    # ---- niedriger Flügel zum Fluss: geschwungene Fassade, zwei Geschosse, an der Nordecke ein hoher Rest
    bogen = [(-8.35, 20.75), (-14., 20.2), (-15.75, 20.), (-17.1, 19.5), (-18.2, 18.25), (-18.7, 17.05), (-19., 16.), (-18.95, 14.5), (-18.65, 13.3), (-18.2, 12.), (-17.4, 10.95), (-16.3, 10.1), (-14.85, 9.65), (-14.9, 7.9), (-14.65, 4.85), (-14.2, 2.9), (-13.6, 1.15)]
    w = [0.]
    for a, b in zip(bogen, bogen[1:]):
        w.append(w[-1] + math.dist(a, b))
    W = Mauer(N, st, bogen, .50, [(0, 8.0), (1.5, 8.5), (w[2] - .2, 8.6), (w[2], 12.8), (w[3], 13.5), (w[3] + .9, 13.3), (w[3] + 1.0, 10.9), (w[4] + .4, 10.8), (w[4] + .5, 13.2), (w[5] - .3, 13.4), (w[5], 9.0), (w[5] + .5, 8.6), (w[13], 8.5), (w[14] - .1, 8.5), (w[14] + .1, 12.6), (w[15], 13.4), (w[16], 12.7)],
              F([(1., 3.1), (4.2, 6.3), (w[3] - .1, w[4] - .25), (w[5] + .15, w[7] - .1), (w[8] - .1, w[10] - .25), (w[12] + .5, w[13] + 1.0)], (4.75, 7.35), (.45, 3.15)), 'putz', 'ziegel', .12, 71, schlicht=True)
    W.pfosten()
    W.baenke()
    if st < 2:
        W.leiste(3.75, 4.0, .12, 'putz', .1, w[14] - .1)
        W.leiste(7.95, 8.2, .10, 'putz', .1, w[14] - .1)
        if st == 0:
            for a, b in ((1., 3.1), (4.2, 6.3), (w[5] + .15, w[7] - .1), (w[8] - .1, w[10] - .25), (w[12] + .5, w[13] + 1.)):
                for q in (1 / 6, .5, 5 / 6):  # Brüstungskästchen
                    u = a + (b - a) * q
                    W.pfeiler(u - .24, u + .24, 4.12, 4.5, .06, 'putz')
    W.flecken('ziegel', 8, .25, .7, 0, 72, 1.)
    W.flecken('misch', 8, .4, 1.0, 0, 73, 1.)
    W.flecken('putzrest', 8, .4, 1.1, 1, 74, 1.)
    # ---- eingeschossiger Kranz ringsum
    ring = [(-11.8, -7.0), (-11.85, -9.7), (-11.2, -12.4), (-9.6, -15.4), (-11.3, -16.6), (-12.1, -18.3), (-12.2, -19.9), (-11.9, -21.3), (-11.2, -22.8), (-9.7, -24.65), (-8.5, -25.1), (-6.95, -25.1), (16.8, -18.35), (12.75, -3.), (10.2, 13.), (9.2, 22.6), (-8.35, 20.75)]
    v = [0.]
    for a, b in zip(ring, ring[1:]):
        v.append(v[-1] + math.dist(a, b))
    of = [(.6, 2.4), (v[1] + .3, v[2] - .3), (v[4] - .2 - 1.0, v[4] + .9), (v[6] - .6, v[7] + .4)]
    n = 5
    of += [(v[11] + 24.65 * (i + .5) / n - 1.2, v[11] + 24.65 * (i + .5) / n + 1.2) for i in range(n)]
    of += [(v[12] + 15.9 * (i + .5) / 3 - 1.25, v[12] + 15.9 * (i + .5) / 3 + 1.25) for i in range(3)]
    of += [(v[13] + 2., v[13] + 4.4), (v[13] + 11.6, v[13] + 14.)]
    of += [(v[14] + 3., v[14] + 5.4)] + [(v[15] + 17.65 * (i + .5) / 4 - 1.2, v[15] + 17.65 * (i + .5) / 4 + 1.2) for i in range(4)]
    tor = v[13] + 8.
    K = Mauer(N, st, ring, .50, [(0, 4.0), (v[2], 4.1), (v[3] - 1.4, 4.2), (v[3] - .5, 5.1), (v[3] + .4, 5.2), (v[3] + 1.5, 4.2), (v[8], 4.1), (v[11], 4.2), (v[11] + 9., 4.25), (v[11] + 10.5, 4.9), (v[11] + 11.6, 4.3), (v[12], 4.3), (v[13], 4.2), (tor - 1.9, 4.2), (tor - 1.8, 4.7), (tor + 1.8, 4.7), (tor + 1.9, 4.2), (v[14], 4.1), (v[15], 4.0), (v[16], 4.1)],
              [(a, b, .75, 3.15) for a, b in of] + [(tor - .9, tor + .9, .05, 3.1)], 'putz', 'ziegelp', .06, 81, schlicht=True)
    K.pfosten()
    if st < 2:
        K.leiste(3.55, 3.75, .10, 'putz', .1, v[16] - .1)
        for s in (-1, 1):  # Eingang im Osten
            a, b = sorted((tor + s * .95, tor + s * 1.75))
            K.pfeiler(a, b, 0., 4.2, .28, 'sockel')
        K.leiste(4.2, 4.72, .45, 'sockel', tor - 1.95, tor + 1.95)
        if st == 0:
            for a, b in of:
                for u in (a - .32, b + .32):
                    if any(abs(u - w) < .2 for w in v):  # säße genau auf einer Ecke
                        continue
                    K.pfeiler(u - .16, u + .16, .3, 3.55, .07, 'putz')
    K.flecken('ziegel', 14, .25, .8, 0, 82, .5)
    K.flecken('hell', 10, .3, .8, 0, 83, .5)
    K.flecken('misch', 10, .4, .9, 1, 84, .5)
    if st == 0:  # Innenmauern des Erdgeschosses, Stahlträger, die das Innere stützen
        J = Mauer(N, st, [(-2.4, 20.9), (-1.3, 11.6), (.3, 7.8)], .4, [(0, 4.), (6, 3.6), (9.4, 4.), (13.5, 3.5)], [(2., 3.6, .1, 2.6), (6., 7.4, .1, 2.6)], 'ziegelp', 'ziegel', .15, 91)
        Q = Mauer(N, st, [(-8.8, -14.4), (-3., -13.4)], .4, [(0, 3.6), (3, 3.2), (5.9, 3.8)], [(1.5, 3., .1, 2.6)], 'ziegelp', 'ziegel', .15, 92)
        for a, b in (((-6.6, 10.4, 8.4), (-15.9, 9.9, 8.3)), ((-11.4, 10.2, 8.4), (-16.6, 18.9, 8.9)), ((-11.4, 10.2, 8.4), (-15.6, 19.6, 12.4)), ((-11.4, 10.2, .3), (-11.4, 10.2, 8.6)), ((-7., 2.9, 8.7), (-14.4, 3.2, 8.6)), ((-15.3, -7., 9.2), (-17., -.4, 9.2)), ((-9.5, -5.6, 9.2), (-9.5, 1.6, 9.2)), ((-2.6, -5., 9.1), (-9.6, 1.2, 9.1)), ((-10.8, -3.6, 14.9), (-1.9, .8, 14.9)), ((-10.6, .6, 14.9), (-2.4, -4., 14.9)), ((1.2, -12.1, 9.0), (2.2, -11.8, 11.9)), ((2.2, -11.8, 11.9), (3.1, -11.7, 9.0))):
            stab(N, a, b, .085, 'stahl', 4)
    # Schutt- und Kiesboden im Inneren
    innen = [(-11.6, -7.2), (-11.6, -9.7), (-11., -12.3), (-9.3, -15.4), (-11., -16.7), (-11.9, -18.4), (-11.9, -19.9), (-11.6, -21.2), (-11., -22.6), (-9.6, -24.4), (-8.4, -24.85), (-7., -24.85), (16.5, -18.2), (12.5, -3.), (9.95, 13.), (8.95, 22.3), (-8.35, 20.5), (-14., 19.95), (-15.7, 19.75), (-17., 19.3), (-18., 18.2), (-18.45, 17.), (-18.75, 16.), (-18.7, 14.5), (-18.4, 13.4), (-18., 12.1), (-17.2, 11.1), (-16.2, 10.35), (-14.6, 9.8), (-14.6, 7.9), (-14.4, 4.9), (-13.9, 2.9), (-13.4, .9), (-17.1, -.2), (-15.5, -7.4)]
    N.flaeche([(x, y, .12) for x, y in innen], 'kies', plan=M.plan((0, 0, 1)))
    if st == 0:  # Trümmerstücke, wie sie im Hof liegen
        rnd = random.Random(4)
        for x, y in ((-6.5, -18.), (-2., -17.), (3., -15.5), (8., -8.), (6., 2.), (4., 16.), (-4.5, 15.5), (-9.5, 15.), (-14.5, 14.5), (-16.5, 14.), (7.5, 8.), (-7.5, -10.5), (.5, -8.5), (10., -14.5)):
            for _ in range(5):
                a, b, w, l, h, t = x + rnd.uniform(-1.6, 1.6), y + rnd.uniform(-1.6, 1.6), rnd.uniform(.12, .5), rnd.uniform(.15, .8), rnd.uniform(.08, .38), rnd.uniform(0, math.pi)
                quaderz(N, (a, b, math.cos(t), math.sin(t)), -l / 2, l / 2, -w / 2, w / 2, .05, .12 + h, rnd.choice(('putz', 'ziegel', 'putz')), 'u')
    return N


DOM = (34.395483, 132.453592, 0.)


def _domfarben(M):
    alt = dict(einfarbig=True, patina=0., kante=.010)
    M.foto('putz', 'Concrete036', 2.6, hell=.255, farbe=(1.10, 1., .80), schmutz=.62, var=.20, streifen=.70, moos=.05, nk=.8, dreck=(.050, .046, .038), **alt)
    M.foto('putzinnen', 'Concrete036', 2.6, hell=.20, farbe=(1.08, 1., .84), schmutz=.6, var=.22, streifen=.5, nk=.8, dreck=(.050, .046, .038), **alt)
    M.foto('hell', 'Concrete036', 1.8, hell=.36, farbe=(1.07, 1., .84), schmutz=.25, var=.16, streifen=.3, nk=.8, dreck=(.12, .11, .09), **alt)
    M.foto('putzrest', 'damaged_plaster', 3.2, hell=.30, farbe=(1.09, 1., .85), schmutz=.35, var=.22, streifen=.35, nk=1., dreck=(.09, .075, .06), **alt)
    M.foto('misch', 'damaged_plaster', 2.4, schmutz=.35, var=.18, streifen=.3, nk=1., dreck=(.07, .055, .045), patina=0., kante=0.)
    M.foto('ziegel', 'Bricks097', 1.5, schmutz=.40, var=.18, streifen=.35, nk=1., dreck=(.06, .045, .036), patina=0., kante=0.)
    M.foto('ziegelp', 'Bricks094', 1.7, schmutz=.40, var=.24, streifen=.4, nk=1., dreck=(.07, .055, .045), patina=0., kante=0.)
    M.foto('bruch', 'Bricks097', 1.1, schmutz=.55, var=.25, streifen=0., nk=1.2, dreck=(.07, .06, .05), patina=0., kante=0., dichte=.7)
    M.foto('sockel', 'Granite002B', 1.6, hell=.24, farbe=(1.07, 1., .86), schmutz=.55, var=.2, streifen=.5, nk=.8, dreck=(.05, .046, .038), einfarbig=True, patina=0., kante=.012)
    M.foto('kies', 'Concrete036', 3., hell=.20, farbe=(1.08, 1., .82), schmutz=.4, var=.3, streifen=0., nk=1., dichte=.35, einfarbig=True, patina=0., kante=0.)
    M.farbton('nacht', (.022, .020, .018), rau=.95, dichte=.3)
    M.farbton('stahl', (.300, .165, .150), rau=.7, schmutz=.45, var=.25, streifen=.1, kante=.003, dichte=.6, dreck=(.10, .04, .025))
    M.farbton('ringstahl', (.46, .31, .27), rau=.7, schmutz=.4, var=.18, streifen=.3, kante=.004, dichte=.8, dreck=(.14, .06, .035))


def dom(lib, aus):
    M = MalA('hiroshima-peace-memorial', lib, aus, name='Friedensdenkmal in Hiroshima', gross=1.5, atlas=(2048, 1024, 512))
    _domfarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _dom(M, st), kaefig=(.08, .4, 1.)[st])
    w = welt(*DOM)
    M.fertig(*DOM, wikidata='Q231140', name_lokal='原爆ドーム', deckt=['hiroshima-peace-memorial'], sicht=3500, **boden(w, ((-33., -48.), (20., -48.), (20., 36.), (-33., 36.)), 7., 2., 25.), grund=[w(x, y) for x, y in ((-19.5, 21.5), (-19.5, 9.), (-18.3, .5), (-16.4, -8.6), (-12.8, -9.), (-13., -22.), (-10., -25.8), (-6.5, -25.8), (17.6, -18.8), (13.4, -3.), (10.8, 13.), (9.8, 23.3))])


if __name__ == '__main__':
    arbeite(globals(), argumente())
