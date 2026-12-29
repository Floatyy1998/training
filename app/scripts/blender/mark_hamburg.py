# Hamburg: Elbphilharmonie. Umriss aus der Karte, Dachlinie, Fensterraster und Fugen aus Fotos (S/mark/europa/ref/elphi). +x zeigt nach Süden (Elbe), +y nach Osten (HafenCity).
# Aufruf: blender -b --factory-startup -P mark_hamburg.py -- <Texturensammlung> <Ausgabeordner> [elbphilharmonie]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import weltpunkt  # noqa: E402

NW, SW, SO, NO = (-28.6, -64.8), (-7.6, -64.8), (53.6, 43.8), (-29.3, 43.0)
TIEF, STEIN, GLAS = -7., 37.2, 41.4       # Backsteinspeicher bis zur Plaza, darüber der offene Umgang, ab GLAS der Glaskörper
REIHE, FELD = 3.4, 4.3
FEN = [35., 31., 27., 23.1, 19.2, 15.2, 11.3]  # Fensterreihen im Backstein, die oberste dreimal so dicht
# Dachkante je Seite: (Anteil, Höhe) der Spitzen, dazwischen der Durchhang gegen die Gerade
OST = ([(0., 88.), (.53, 88.), (1., 83.5)], (5.4, 6.6))
NORD = ([(0., 83.5), (.30, 88.), (.745, 100.5), (1., 102.)], (4.6, 10.6, 7.6))
WEST = ([(0., 102.), (1., 110.)], (3.6,))
SUED = ([(0., 110.), (.33, 103.), (.70, 91.), (1., 88.)], (10.6, 10.4, 5.2))


def lage(a, b):
    """P(u, z, v): Punkt auf der Wand von a nach b, v nach außen (rechts der Laufrichtung)"""
    l = math.dist(a, b)
    dx, dy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
    return lambda u, z, v=0.: (a[0] + dx * u + dy * v, a[1] + dy * u - dx * v, z)


def bogen(kante, t):
    sp, dh = kante
    for (a, za), (b, zb), d in zip(sp, sp[1:], dh):
        if t <= b + 1e-9:
            s = (t - a) / (b - a)
            return za + (zb - za) * s - 4 * d * s * (1 - s)
    return sp[-1][1]


def teile(kante, n):
    """Stützstellen: jede Spitze genau getroffen, dazwischen gleichmäßig"""
    sp, aus = kante[0], [0.]
    for (a, _), (b, _) in zip(sp, sp[1:]):
        k = max(2, round(n * (b - a)))
        aus += [a + (b - a) * i / k for i in range(1, k + 1)]
    return aus


def glaswand(N, a, b, kante, n, plan, felder, versatz):
    """Glasseite bis zur geschwungenen Dachkante; das Fugenraster geht auf jeder Seite in ganzen Feldern auf"""
    P, L = lage(a, b), math.dist(a, b)
    t = teile(kante, n)
    U = lambda s, z: ((s * felder + versatz) / 8, (z - GLAS) / REIHE / 8)
    for s0, s1 in zip(t, t[1:]):
        z0, z1 = bogen(kante, s0), bogen(kante, s1)
        N.flaeche([P(s0 * L, GLAS), P(s1 * L, GLAS), P(s1 * L, z1), P(s0 * L, z0)], 'glas', uv=[U(s0, GLAS), U(s1, GLAS), U(s1, z1), U(s0, z0)], plan=plan)
        if n > 12:  # dunkle Dachkante
            N.flaeche([P(s0 * L, z0 - .3, .10), P(s1 * L, z1 - .3, .10), P(s1 * L, z1 + .12, .10), P(s0 * L, z0 + .12, .10)], 'rand')
            N.flaeche([P(s0 * L, z0 + .12, .10), P(s1 * L, z1 + .12, .10), P(s1 * L, z1 + .12, -.3), P(s0 * L, z0 + .12, -.3)], 'rand')


def coons(N, c, n, mat, k):
    """Dachmulde zwischen vier Randkurven c = (unten(s), oben(s), links(t), rechts(t)), jede liefert (x, y, z)"""
    u0, u1, v0, v1 = c
    def pt(s, t):
        a, b, l, r = u0(s), u1(s), v0(t), v1(t)
        e = [u0(0), u0(1), u1(0), u1(1)]
        return tuple((1 - t) * a[i] + t * b[i] + (1 - s) * l[i] + s * r[i] - ((1 - s) * (1 - t) * e[0][i] + s * (1 - t) * e[1][i] + (1 - s) * t * e[2][i] + s * t * e[3][i]) for i in range(3))
    g = [[N.punkt(pt(i / n, j / n)) for i in range(n + 1)] for j in range(n + 1)]
    q = [[N.v[g[j][i]] for i in range(n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(n):
            ids, p = [g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]], [q[j][i], q[j][i + 1], q[j + 1][i + 1], q[j + 1][i]]
            nz = sum((p[a][0] * p[(a + 1) % 4][1] - p[(a + 1) % 4][0] * p[a][1]) for a in range(4))
            if nz < 0:
                ids, p = ids[::-1], p[::-1]
            N.flaeche(ids, mat, uv=[(x / k, y / k) for x, y, _ in p])


def elphi_dach(N, n):
    """Vier Zeltmulden: Grate laufen von Spitze zu Spitze quer über das Haus"""
    def rand(a, b, kante, s0, s1):
        return lambda t: (lambda s: (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, bogen(kante, s)))(s0 + (s1 - s0) * t)
    def grat(p, q, d):
        return lambda t: tuple(p[i] + (q[i] - p[i]) * t - (4 * d * t * (1 - t) if i == 2 else 0) for i in range(3))
    n1, n2 = rand(NO, NW, NORD, 0, 1)(.30), rand(NO, NW, NORD, 0, 1)(.745)
    s2, s1 = rand(SW, SO, SUED, 0, 1)(.33), rand(SW, SO, SUED, 0, 1)(.70)
    om = rand(SO, NO, OST, 0, 1)(.53)
    m1 = tuple((n1[i] + s1[i]) / 2 for i in (0, 1)) + (89.,)
    g2, g1a, g1b, gm = grat(n2, s2, 6.), grat(n1, m1, 3.), grat(m1, s1, 3.), grat(m1, om, 4.6)
    um = lambda f: lambda t: f(1 - t)
    k = 8.
    coons(N, (rand(NO, NW, NORD, .745, 1.), um(rand(SW, SO, SUED, 0, .33)), g2, rand(NW, SW, WEST, 0, 1)), n, 'dach', k)
    ga = lambda t: g1a(t * 2) if t <= .5 else g1b(t * 2 - 1)
    coons(N, (rand(NO, NW, NORD, .30, .745), um(rand(SW, SO, SUED, .33, .70)), ga, g2), n + n % 2, 'dach', k)
    coons(N, (rand(NO, NW, NORD, 0, .30), um(gm), um(rand(SO, NO, OST, .53, 1.)), g1a), n, 'dach', k)
    coons(N, (um(gm), um(rand(SW, SO, SUED, .70, 1.)), um(rand(SO, NO, OST, 0, .53)), g1b), n, 'dach', k)


def innen(d):
    """Umriss um d nach innen versetzt"""
    r, aus = [NW, SW, SO, NO], []
    for i in range(4):
        a, b, c = r[i - 1], r[i], r[(i + 1) % 4]
        n = []
        for p, q in ((a, b), (b, c)):
            l = math.dist(p, q)
            n.append((-(q[1] - p[1]) / l, (q[0] - p[0]) / l))
        k = d / (1 + n[0][0] * n[1][0] + n[0][1] * n[1][1])
        aus.append((b[0] + (n[0][0] + n[1][0]) * k, b[1] + (n[0][1] + n[1][1]) * k))
    return aus


def elphi_bau(M, name, st):
    N = M.netz(name)
    seiten = [(NO, NW, NORD, 23, 0, 0.), (NW, SW, WEST, 5, 1, 3.), (SW, SO, SUED, 26, 2, 2.), (SO, NO, OST, 18, 3, 4.)]
    for a, b, kante, felder, pl, vers in seiten:
        L = math.dist(a, b)
        P = lage(a, b)
        glaswand(N, a, b, kante, (44, 22, 10)[st] * L / 100, M.elphi_plan[pl], felder, vers)
        spalten = max(1, round(L / 5.27))
        w = L / spalten
        # Backstein mit den kleinen quadratischen Speicherfenstern
        if st == 0:
            unten = [dict(u=(i + .5) * w, z=z - .40, b=.8, h=.8, bogen='recht', fuell='scheibe', tief=.45) for i in range(spalten) for z in FEN[1:]]
            oben = [dict(u=(i + .5) * w / 3, z=FEN[0] - .40, b=.8, h=.8, bogen='recht', fuell='scheibe', tief=.45) for i in range(3 * spalten)]
            if pl == 1:
                unten, oben = [], [o for i, o in enumerate(oben) if i % 3 == 1]
            N.wand(a, b, 33., STEIN, 'ziegel', oben, plan=M.elphi_plan[pl])
            N.wand(a, b, TIEF, 33., 'ziegel', unten, plan=M.elphi_plan[pl])
        else:
            N.flaeche([P(0, TIEF), P(L, TIEF), P(L, STEIN), P(0, STEIN)], 'ziegel', plan=M.elphi_plan[pl])
            if st == 1 and pl != 1:
                for z in FEN:
                    k, h = (3, .42) if z == FEN[0] else (1, .42)
                    for i in range(spalten * k):
                        u = (i + .5) * w / k
                        N.flaeche([P(u - h, z - h, .04), P(u + h, z - h, .04), P(u + h, z + h, .04), P(u - h, z + h, .04)], 'scheibe')
        if st < 2:  # Tore und Eingänge im Erdgeschoss, dunkle Laderäume an der Südseite mit schwarzen Austritten
            tore = {0: [(18., 5., 4.), (46., 8., 4.4), (74., 5., 4.)], 3: [(41., 27., 5.2)], 2: [(30., 9., 4.4), (62., 9., 4.4)], 1: []}[pl]
            for u, bb, h in tore:
                N.flaeche([P(u - bb / 2, 0., .05), P(u + bb / 2, 0., .05), P(u + bb / 2, h, .05), P(u - bb / 2, h, .05)], 'scheibe')
                if st == 0:
                    for q in range(int(bb / 1.6) + 1):
                        x = u - bb / 2 + bb * q / int(bb / 1.6)
                        N.flaeche([P(x - .05, 0., .09), P(x + .05, 0., .09), P(x + .05, h, .09), P(x - .05, h, .09)], 'rand')
            if pl == 2:
                for u in (L - 13.5, L - 52., 22.):
                    N.flaeche([P(u - 3., 9., .06), P(u + 3., 9., .06), P(u + 3., STEIN, .06), P(u - 3., STEIN, .06)], 'rand')
                    for z in (12.6, 18.4, 24.2, 30.):
                        kiste(N, P, u - 3.2, u + 3.2, z, z + 1.35, 1.9, 'rand')
    # Plaza: Boden, zurückgesetzte Glaswand, helle Untersicht, gläserne Brüstung
    i6, i1 = innen(6.5), innen(.35)
    r = [NW, SW, SO, NO]
    N.flaeche([(x, y, STEIN) for x, y in r], 'plaza')
    N.flaeche([(x, y, GLAS) for x, y in r[::-1]], 'sicht')
    for k in range(4):
        a, b = i6[k], i6[(k + 1) % 4]
        N.flaeche([(*a, STEIN), (*b, STEIN), (*b, GLAS), (*a, GLAS)], 'scheibe')
        if st == 0:
            P, L = lage(a, b), math.dist(a, b)
            m = max(2, round(L / 6))
            for q in range(m + 1):
                u = min(L - .1, max(.1, L * q / m))
                N.flaeche([P(u - .09, STEIN, .06), P(u + .09, STEIN, .06), P(u + .09, GLAS, .06), P(u - .09, GLAS, .06)], 'rand')
            c, d = i1[k], i1[(k + 1) % 4]
            Q, l = lage(c, d), math.dist(c, d)
            z0, z1 = STEIN + 1.02, STEIN + 1.10
            N.flaeche([Q(0, z0), Q(l, z0), Q(l, z1), Q(0, z1)], 'rand')
            N.flaeche([Q(l, z0, -.06), Q(0, z0, -.06), Q(0, z1, -.06), Q(l, z1, -.06)], 'rand')
            N.flaeche([Q(0, z1), Q(l, z1), Q(l, z1, -.06), Q(0, z1, -.06)], 'rand')
            m = max(2, round(l / 2.2))
            for q in range(m + 1):
                u = l * q / m
                N.flaeche([Q(u - .025, STEIN, .01), Q(u + .025, STEIN, .01), Q(u + .025, z0, .01), Q(u - .025, z0, .01)], 'rand')
                N.flaeche([Q(u + .025, STEIN, -.07), Q(u - .025, STEIN, -.07), Q(u - .025, z0, -.07), Q(u + .025, z0, -.07)], 'rand')
    elphi_dach(N, (12, 7, 4)[st])
    return N


def kiste(N, P, u0, u1, z0, z1, v, mat):
    e = [(u0, 0.), (u0, v), (u1, v), (u1, 0.)]
    for (a, va), (b, vb) in zip(e, e[1:]):
        N.flaeche([P(a, z0, va), P(b, z0, vb), P(b, z1, vb), P(a, z1, va)], mat)
    N.flaeche([P(u0, z1, v), P(u1, z1, v), P(u1, z1, 0.), P(u0, z1, 0.)], mat)
    N.flaeche([P(u0, z0, 0.), P(u1, z0, 0.), P(u1, z0, v), P(u0, z0, v)], mat)


def elbphilharmonie(lib, aus):
    lat, lon, nord = 53.541331, 9.98425, 86.
    M = Mal('elbphilharmonie', lib, aus, name='Elbphilharmonie', gross=4., atlas=(2048, 1024, 512))
    M.foto('ziegel', 'Bricks094', 1.8, einfarbig=True, hell=.185, farbe=(1.36, .88, .82), nk=.6, schmutz=.35, var=.10, streifen=.25, patina=0, kante=0)
    M.foto('glas', 'eu_elphi', 34.4, schmutz=0, var=.05, streifen=0, patina=0, kante=0)
    M.foto('dach', 'eu_scheiben', 8., hell=.70, schmutz=.15, var=.04, streifen=0, patina=0, kante=0)
    M.farbton('sicht', (.50, .48, .43), rau=.7, schmutz=.1, var=.03, streifen=0, kante=0, dichte=.4)
    M.farbton('plaza', (.26, .15, .11), rau=.8, schmutz=.2, var=.05, streifen=0, kante=0, dichte=.4)
    M.farbton('scheibe', (.018, .024, .032), rau=.12, schmutz=0, var=.2, streifen=0, kante=0, glanz=1., dichte=.6)
    M.farbton('rand', (.022, .024, .027), rau=.5, schmutz=0, var=.05, streifen=0, kante=0, dichte=.6)
    M.elphi_plan = []
    for a, b in ((NO, NW), (NW, SW), (SW, SO), (SO, NO)):
        l = math.dist(a, b)
        M.elphi_plan.append(M.plan(((b[1] - a[1]) / l, (a[0] - b[0]) / l, 0.)))
    for st in (0, 1, 2):
        M.stufe(st, elphi_bau(M, 'elphi%d' % st, st), kaefig=(.08, .5, .8)[st])
    w = weltpunkt(lat, lon, nord)
    ring = [w(*p) for p in ((-32., -68.), (-6., -68.), (57., 46.5), (-32.5, 46.))]
    M.fertig(lat, lon, nord, wikidata='Q673223', name_lokal='Elbphilharmonie', sicht=6000, hoehe=8.1, grund=ring, eben={'ring': ring, 'hoehe': 8.1, 'rand': 2., 'saum': 4.})


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['elbphilharmonie']):
        globals()[w](a[0], a[1])
