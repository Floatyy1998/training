# Kreuzung von Shibuya (Tokio): Platz mit den Zebrastreifen, Glasecke mit dem gewölbten Bildschirm, Rundturm, Hochhaus am Bahnhof, Bahnhof mit der grünen Bahnbrücke.
# Eigene Achsen: Ursprung C = Mitte der Kreuzung, Ost nach +x, Nord nach +y, z oben, Meter. Umrisse aus der Karte (OpenStreetMap, ODbL). Alle Namen und Schriften sind erfunden, keine Firmenzeichen.
# Kacheln shib_* aus S/shibuya/kacheln.mjs (eigene Zeichnung, CC0). Tafeln und Bildschirme hängt src/welt/worldshibuya.ts dazu
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector  # noqa: E402
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon  # noqa: E402
from mark import argumente  # noqa: E402
from mark_teile_asien import MalA, arbeite, welt  # noqa: E402

C = (35.65952, 139.70052)
HOCH = 36.75      # Höhe der Kreuzung in den Höhendaten der Welt (an der Strecke gemessen)
W = welt(*C, 0.)
GLAS = dict(schmutz=.06, var=.04, streifen=.03, patina=0., kante=0., bild=True)


def ort(x, y):
    lon, lat = W(x, y)
    return lat, lon


def flaeche(P):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) / 2


ccw = lambda P: list(P) if flaeche(P) > 0 else list(P)[::-1]


def drin(P, x, y):
    ja = False
    for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            ja = not ja
    return ja


def deckel(N, P, z, mat, **kw):
    P = ccw(P)
    for t in tessellate_polygon([[Vector((*p, 0)) for p in P]]):
        q = [P[i] for i in t]
        N.flaeche([(*p, z) for p in ccw(q)], mat, **kw)


def lauf(N, P, z0, z1, mat, v0=0., v1=None, zu=False, s0=0., stueck=None):
    """Wand entlang des Linienzugs P (außen rechts der Laufrichtung). Das Bild läuft mit u entlang der Wand; v von v0 an, bis v1 gestreckt, sonst nach echter Höhe. z1: Zahl oder je Punkt"""
    b, s = N.mal.mats[mat]['breite'], s0
    Q = list(P) + ([P[0]] if zu else [])
    h = lambda i: z1[i % len(P)] if isinstance(z1, (list, tuple)) else z1
    for i, (p, q) in enumerate(zip(Q, Q[1:])):
        l = math.dist(p, q)
        if stueck:  # ganze Zahl von Feldern je Wand, damit an der Ecke kein halbes Fenster steht
            n = max(1, round(l / stueck)) * stueck / b
            u0, u1 = 0., n
        else:
            u0, u1 = s / b, (s + l) / b
        va, vb = [(v1 if v1 is not None else v0 + (h(k) - z0) / b) for k in (i, i + 1)]
        N.flaeche([(*p, z0), (*q, z0), (*q, h(i + 1)), (*p, h(i))], mat, uv=[(u0, v0), (u1, v0), (u1, vb), (u0, va)])
        s += l


def gesims(N, P, z, vor, dick, mat, zu=False):
    """Kasten, der vor der Wand herläuft: Oberseite, Stirn, Unterseite"""
    n = len(P)
    R = []
    for i, p in enumerate(P):
        a, b = (P[i - 1] if i or zu else p), (P[(i + 1) % n] if i < n - 1 or zu else p)
        r = []
        for q0, q1 in ((a, p), (p, b)):
            l = math.dist(q0, q1)
            if l > 1e-6:
                r.append(((q1[1] - q0[1]) / l, -(q1[0] - q0[0]) / l))
        nx, ny = sum(e[0] for e in r) / len(r), sum(e[1] for e in r) / len(r)
        l2 = max(.35, nx * nx + ny * ny)
        R.append((p[0] + nx / l2 * vor, p[1] + ny / l2 * vor))
    m = range(n if zu else n - 1)
    for i in m:
        j = (i + 1) % n
        a, b, c, d = P[i], P[j], R[j], R[i]
        N.flaeche([(*d, z), (*c, z), (*c, z + dick), (*d, z + dick)], mat)
        N.flaeche([(*d, z + dick), (*c, z + dick), (*b, z + dick), (*a, z + dick)], mat)
        N.flaeche([(*a, z), (*b, z), (*c, z), (*d, z)], mat)
    if not zu:
        for i in (0, n - 1):
            q = [(*P[i], z), (*R[i], z), (*R[i], z + dick), (*P[i], z + dick)]
            N.flaeche(q if i == 0 else q[::-1], mat)


def stoffe(M):
    M.foto('glas', 'shib_glas', 12., hell=.17, farbe=(.93, 1., 1.08), rau=.7, dichte=.8, **GLAS)
    M.foto('band', 'shib_band', 12., hell=.36, rau=.85, dichte=.7, **GLAS)
    M.foto('laden', 'shib_laden', 12., hell=.24, rau=.8, dichte=1., **GLAS)
    M.foto('bahn', 'shib_bahn', 20., hell=.30, rau=.8, dichte=.9, **GLAS)
    M.foto('rippe', 'shib_rippe', 6., hell=.50, farbe=(1.03, 1., .95), schmutz=.2, var=.05, streifen=.12, kante=0., dichte=.7, bild=True)
    M.foto('paneel', 'shib_paneel', 6., hell=.56, rau=.75, schmutz=.14, var=.04, streifen=.08, kante=0., dichte=.7, bild=True)
    M.farbton('metall', (.42, .43, .44), rau=.42, schmutz=.18, var=.05, streifen=.05, kante=0.)
    M.farbton('dunkel', (.045, .048, .052), rau=.5, schmutz=.1, var=.05, streifen=0., kante=0.)
    M.farbton('dach', (.27, .27, .265), rau=.95, schmutz=.35, var=.12, streifen=0., kante=0., dichte=.3)


def aufbau(N, x, y, z, st, dreh=0.):
    """Klimageräte und Tank auf dem Dach"""
    if st == 2:
        N.quader(x - 3, y - 2, z, x + 3, y + 2, z + 2.6, 'metall', dreh=dreh, um=(x, y))
        return
    N.quader(x - 3.4, y - 2.2, z, x + .6, y + 2.2, z + 2.9, 'paneel', dreh=dreh, um=(x, y))
    for k in range(4):
        N.quader(x + 1.4 + (k % 2) * 1.9, y - 2 + (k // 2) * 2.2, z + .25, x + 2.9 + (k % 2) * 1.9, y - .5 + (k // 2) * 2.2, z + 1.7, 'metall', dreh=dreh, um=(x, y))


# ---------------------------------------------------------------- Glasecke mit dem gewölbten Bildschirm
G_A, G_M, G_B = (-31.5, 39.7), (-17., 22.5), (.2, 27.8)          # Bezierbogen der Schauseite, ebenso in worldshibuya.ts
bogen = lambda t: tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * m + t * t * b for a, m, b in zip(G_A, G_M, G_B))


def _glasecke(M, st):
    N = M.netz('glasecke%d' % st)
    ox, oy = -15., 40.
    n = (18, 12, 6)[st]
    F = [bogen(k / n) for k in range(n + 1)]
    re, hi, li = (3., 46.), (-24., 55.), (-33.2, 41.5)
    H = 43.5
    um = F + [re, hi, li]
    # zwei Ladengeschosse, Vordach, darüber die Glashaut
    lauf(N, F, -1., 0., 'dunkel')
    lauf(N, F, 0., 4.1, 'laden', 1 / 3, 2 / 3)
    lauf(N, F, 4.1, 8.4, 'glas', 0., 1 / 3, s0=5.)
    lauf(N, F, 9.3, H, 'glas', 0.)
    lauf(N, F, 8.4, 9.3, 'metall')
    top = [H + 6.6 - 3.4 * k / n for k in range(n + 1)]
    lauf(N, F, H, top, 'glas', .15)
    E = [(x + .5 * (-15 - x) / 30, y + .5) for x, y in F]
    lauf(N, E[::-1], H, top[::-1], 'dunkel')                     # Rückseite der Krone
    for i in range(n):
        N.flaeche([(*F[i], top[i]), (*F[i + 1], top[i + 1]), (*E[i + 1], top[i + 1]), (*E[i], top[i])], 'metall')
    if st < 2:
        gesims(N, F, 8.35, 1.5, .55, 'metall')
        for j in range(9 if st == 0 else 5):
            gesims(N, F, 9.3 + 4. * j * (1 if st == 0 else 2) - .08, .28, .16, 'metall')
        for i in range(0, n + 1, 1 if st == 0 else 2):           # senkrechte Schwerter
            x, y = F[i]
            a, b = F[max(0, i - 1)], F[min(n, i + 1)]
            l = math.dist(a, b)
            nx, ny, tx, ty = (b[1] - a[1]) / l, -(b[0] - a[0]) / l, (b[0] - a[0]) / l * .05, (b[1] - a[1]) / l * .05
            P = [(x - tx, y - ty), (x + nx * .42 - tx, y + ny * .42 - ty), (x + nx * .42 + tx, y + ny * .42 + ty), (x + tx, y + ty)]
            for p, q in ((P[0], P[1]), (P[1], P[2]), (P[2], P[3])):
                N.flaeche([(*p, 9.3), (*q, 9.3), (*q, top[i] + .3), (*p, top[i] + .3)], 'metall')
    # steinerne Seiten, an den Kanten der Schauseite ein vorstehender Pfeiler
    for P in ([F[-1], re], [li, F[0]]):
        lauf(N, P, -1., 8.4, 'rippe')
        lauf(N, P, 8.4, H + (4.4 if P[0] == F[-1] else 7.4), 'rippe', .4)
    lauf(N, [re, hi, li], -1., H, 'band', 0., stueck=2.)
    for (x, y), h, w in ((F[-1], H + 4.4, 14.), (F[0], H + 7.4, -34.)):
        N.quader(x - .9, y - .9, -1., x + .9, y + .9, h, 'rippe', ohne='u', dreh=w)
    # Seite zur Straße: Läden unten, Fensterband
    a, b = F[-1], re
    d = lambda f, r=.12: (a[0] + (b[0] - a[0]) * f + (b[1] - a[1]) / math.dist(a, b) * r, a[1] + (b[1] - a[1]) * f - (b[0] - a[0]) / math.dist(a, b) * r)
    lauf(N, [d(.1), d(.95)], .1, 4.1, 'laden', 2 / 3, 1.)
    if st < 2:
        lauf(N, [d(.42), d(.78)], 12., 40., 'glas')
        for z in (8.4, 12., 40.):
            gesims(N, [d(.1 if z < 9 else .40, 0.), d(.95 if z < 9 else .80, 0.)], z, .5, .3, 'metall')
    deckel(N, um, H - .3, 'dach')
    gesims(N, [re, hi, li], H - .3, .25, 1., 'metall')
    aufbau(N, -13., 45., H - .3, st, 20.)
    if st == 0:
        aufbau(N, -5., 39., H - .3, st, -8.)
    N.schiebe(-ox, -oy)
    return N


def glasecke(lib, aus):
    M = MalA('shibuya-glasecke', lib, aus, name='Glasecke an der Kreuzung', gross=5., atlas=(2048, 1024, 512), orm=True)
    stoffe(M)
    for st in (0, 1, 2):
        M.stufe(st, _glasecke(M, st), kaefig=(.4, .8, 2.)[st])
    M.fertig(*ort(-15., 40.), sicht=2500, front=165, hoehe=HOCH, grund=[W(*p) for p in ((-33.5, 41), (-18, 27.6), (-6, 25.6), (.6, 26.2), (3.4, 46), (-24, 55.4))])


# ---------------------------------------------------------------- Rundturm mit dem Modekaufhaus dahinter
def _rundturm(M, st):
    N = M.netz('rund%d' % st)
    K = (-136.4, 4.8)
    n = (36, 22, 12)[st]
    ring = lambda r: [(K[0] + r * math.cos(2 * math.pi * k / n), K[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    A = ring(6.9)
    lauf(N, A, -3., 0., 'dunkel', zu=True)
    lauf(N, A, 0., 4.6, 'laden', 0., 1 / 3, zu=True)
    lauf(N, A, 4.6, 41., 'paneel', zu=True)
    B = ring(7.35)
    lauf(N, B, 41., 49.5, 'paneel', .5, zu=True)
    for i in range(n):
        j = (i + 1) % n
        N.flaeche([(*A[i], 41.), (*A[j], 41.), (*B[j], 41.), (*B[i], 41.)], 'metall')
    deckel(N, B, 49.5, 'dach')
    if st < 2:
        for z, v, d in ((4.5, 1.3, .5), (40.6, .6, .5), (49.2, .25, .7)) + (tuple((8.6 + 4. * k, .1, .12) for k in range(8)) if st == 0 else ()):
            gesims(N, A if z < 41 else B, z, v, d, 'metall', zu=True)
        N.dreh([(4.6, 49.5), (4.6, 53.), (0, 53.2)], 'paneel', n=n // 2, mitte=K, zu=False)
        for k in range(3):
            a = 2.1 * k
            N.quader(K[0] + 2 * math.cos(a) - .06, K[1] + 2 * math.sin(a) - .06, 53., K[0] + 2 * math.cos(a) + .06, K[1] + 2 * math.sin(a) + .06, 58. - k, 'metall')
    P = ccw([(-174, -17), (-139.5, -6.5), (-133.5, 11.5), (-145, 9.5), (-156, 22.5), (-180, 34), (-191, 20), (-180, -3)])
    lauf(N, P, -4., 0., 'dunkel', zu=True)
    lauf(N, P, 0., 4.3, 'laden', 1 / 3, 2 / 3, zu=True, stueck=4.)
    lauf(N, P, 4.3, 36., 'paneel', zu=True, stueck=1.5)
    i = P.index((-174, -17))
    a, b = P[i], P[(i + 1) % len(P)]
    if st < 2:                                                   # Fensterbänder zur großen Straße
        l = math.dist(a, b)
        d = lambda f, r=.15: (a[0] + (b[0] - a[0]) * f + (b[1] - a[1]) / l * r, a[1] + (b[1] - a[1]) * f - (b[0] - a[0]) / l * r)
        for z in (9., 17., 25.):
            lauf(N, [d(.08), d(.62)], z, z + 4., 'glas')
            gesims(N, [d(.07, 0.), d(.63, 0.)], z - .25, .4, .25, 'metall')
            gesims(N, [d(.07, 0.), d(.63, 0.)], z + 4., .4, .25, 'metall')
        gesims(N, P, 4.2, 1., .4, 'metall', zu=True)
    gesims(N, P, 35.6, .3, 1., 'metall', zu=True)
    deckel(N, P, 35.8, 'dach')
    aufbau(N, -165., 5., 35.8, st, 18.)
    N.schiebe(-K[0], -K[1])
    return N


def rundturm(lib, aus):
    M = MalA('shibuya-rundturm', lib, aus, name='Rundturm am Hang', gross=5., atlas=(2048, 1024, 512), orm=True)
    stoffe(M)
    for st in (0, 1, 2):
        M.stufe(st, _rundturm(M, st), kaefig=(.4, .8, 2.)[st])
    M.fertig(*ort(-136.4, 4.8), sicht=2500, front=95, grund=[W(*p) for p in ((-174, -17.5), (-129, -4), (-127.5, 8), (-132, 12.5), (-145, 15), (-156, 23.5), (-180, 34.5), (-191.5, 20), (-180.5, -3))])


# ---------------------------------------------------------------- Hochhaus über dem Bahnhof
def _hochturm(M, st):
    N = M.netz('turm%d' % st)
    ox, oy = 154., -128.
    P = ccw([(169, -85), (194, -149), (139, -172), (114, -107)])
    m = (sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4)

    def ring(z, f, k):
        """f: Verkleinerung, k: Anteil der Kante, der an zwei gegenüberliegenden Ecken weggeschnitten ist"""
        r = []
        for i in range(4):
            p, a, b = P[i], P[i - 1], P[(i + 1) % 4]
            e = k if i % 2 == 0 else .03
            for q in (a, b):
                x, y = p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e
                r.append((m[0] + (x - m[0]) * f, m[1] + (y - m[1]) * f))
        return r
    Z = [(-4., 1., .03), (0., 1., .03), (5., 1., .03)]
    lauf(N, ring(0, 1., .03), -4., 0., 'dunkel', zu=True)
    lauf(N, ring(0, 1., .03), 0., 5., 'laden', 1 / 3, 2 / 3, zu=True)
    lauf(N, ring(0, 1., .03), 5., 44., 'band', zu=True)
    deckel(N, ring(0, 1., .03), 44., 'dach')
    gesims(N, ring(0, 1., .03), 43.6, .4, 1.2, 'metall', zu=True)
    k = (10, 6, 3)[st]
    S = [(44. + 186. * i / k, .90 - .05 * i / k, .05 + .30 * (i / k) ** 1.3) for i in range(k + 1)]
    b = M.mats['glas']['breite'] * 1.35
    for (za, fa, ka), (zb, fb, kb) in zip(S, S[1:]):
        A, B = ring(za, fa, ka), ring(zb, fb, kb)
        s = 0.
        for i in range(8):
            j = (i + 1) % 8
            l = math.dist(A[i], A[j])
            l2 = math.dist(B[i], B[j])
            N.flaeche([(*A[i], za), (*A[j], za), (*B[j], zb), (*B[i], zb)], 'glas', uv=[((s + l / 2 + e) / b, z / b) for e, z in ((-l / 2, za), (l / 2, za), (l2 / 2, zb), (-l2 / 2, zb))])
            s += l
            if st < 2 and i % 2 == 1:                            # heller Grat entlang der gefalteten Kanten
                pass
        if st < 2:
            for i in range(8):
                p, q = A[i], B[i]
                w = .45
                dx, dy = p[0] - m[0], p[1] - m[1]
                l = math.hypot(dx, dy)
                nx, ny = dx / l, dy / l
                Q = lambda r, z, o, v: (r[0] + nx * o - ny * v, r[1] + ny * o + nx * v, z)
                for v0, v1, o0, o1 in ((-w, 0., 0., .5), (0., w, .5, 0.)):
                    N.flaeche([Q(p, za, o0, v0), Q(p, za, o1, v1), Q(q, zb, o1, v1), Q(q, zb, o0, v0)], 'paneel')
    T = ring(230., S[-1][1], S[-1][2])
    deckel(N, T, 229., 'dach')
    lauf(N, T, 230., 233.5, 'metall', zu=True)
    lauf(N, T[::-1], 229., 233.5, 'dunkel', zu=True)
    N.schiebe(-ox, -oy)
    return N


def hochturm(lib, aus):
    M = MalA('shibuya-hochturm', lib, aus, name='Hochhaus am Bahnhof', gross=12., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 30.
    stoffe(M)
    M.foto('glas', 'shib_glas', 12., hell=.26, farbe=(.92, 1., 1.08), rau=.6, dichte=.5, **GLAS)
    for st in (0, 1, 2):
        M.stufe(st, _hochturm(M, st), kaefig=(.6, 1.5, 4.)[st])
    M.fertig(*ort(154., -128.), sicht=9000, front=315, grund=[W(*p) for p in ((169, -84), (195, -149), (139, -173), (113, -107))])


# ---------------------------------------------------------------- Bahnhof mit der grünen Bahnbrücke
def _bahnhof(M, st):
    N = M.netz('bahnhof%d' % st)
    ox, oy = 66., -20.
    R0 = lambda r: ((3 - r) / 4 + .002, (4 - r) / 4 - .002)      # Reihe r von oben im Bogen shib_bahn
    zug, traeger, wand, beton = R0(0), R0(1), R0(2), R0(3)
    # Empfangsgebäude zum Platz: Erdgeschoss mit Eingängen, zwei Geschosse, großes Schild
    P = [(94., -62.), (84.6, -20.4), (44., -21.), (49.4, -67.), (62., -67.)][::-1]
    P = ccw(P)
    lauf(N, P, -3., .15, 'dunkel', zu=True)
    lauf(N, P, .15, 4.6, 'laden', 0., 1 / 3, zu=True, stueck=4.)
    lauf(N, P, 5.4, 10.4, 'bahn', *wand, zu=True)
    lauf(N, P, 10.4, 15.4, 'bahn', *wand, zu=True, s0=7.)
    lauf(N, P, 4.6, 5.4, 'metall', zu=True)
    gesims(N, P, 15.2, .3, .9, 'metall', zu=True)
    deckel(N, P, 15.4, 'dach')
    aufbau(N, 60., -40., 15.4, st, 5.)
    a, b = (44., -21.), (49.4, -67.)                             # Westwand, schaut auf den Platz
    l = math.dist(a, b)
    d = lambda f, r: (a[0] + (b[0] - a[0]) * f + (b[1] - a[1]) / l * r, a[1] + (b[1] - a[1]) * f - (b[0] - a[0]) / l * r)
    if st < 2:
        W0 = [d(.12, 0.), d(.9, 0.)]
        gesims(N, W0, 4.5, 3.2, .45, 'metall')
        for k in range(6):
            x, y = d(.16 + .14 * k, 2.8)
            N.dreh([(.16, 0.), (.16, 4.5)], 'metall', n=8 if st == 0 else 5, mitte=(x, y), zu=False)
    # Schild: 9 x 1,6 m, Ausschnitt aus Reihe 3 (rechte Hälfte)
    s0, s1 = d(.30, .35), d(.62, .35)
    N.flaeche([(*s0, 5.5), (*s1, 5.5), (*s1, 7.9), (*s0, 7.9)], 'bahn', uv=[(.5, .02), (1., .02), (1., .135), (.5, .135)])
    # Brücke: Überbau 4,55 bis 6,3 m, grüne Vollwandträger außen, dazwischen Gleise; nördlich der Straße ein Damm mit Betonmauern
    x0, x1, y0, y1, u, o = 54.2, 84.4, -20., 8.5, 4.75, 6.35
    b20 = M.mats['bahn']['breite']
    for x, w in ((x0, 1), (x1, -1)):
        q = [(x, y1), (x, y0)] if w > 0 else [(x, y0), (x, y1)]
        lauf(N, q, u, o + 1.15, 'bahn', *traeger)
        lauf(N, [(p[0] + w * .35, p[1]) for p in q[::-1]], o, o + 1.15, 'bahn', *traeger)
        N.quader(min(x - .12, x + w * .47), y0, o + 1.15, max(x + .12, x + w * .47), y1, o + 1.3, 'gruen')
        N.quader(min(x - .12, x + w * .47), y0, u - .12, max(x + .12, x + w * .47), y1, u, 'gruen')
    N.flaeche([(x0, y0, u), (x0, y1, u), (x1, y1, u), (x1, y0, u)], 'gruen')
    N.flaeche([(x0, y0, o), (x1, y0, o), (x1, y1, o), (x0, y1, o)], 'schotter')
    if st < 2:
        for k in range(9 if st == 0 else 4):                     # Querträger an der Unterseite
            y = y0 + 1.5 + k * (3.1 if st == 0 else 7.)
            N.quader(x0 + .2, y - .14, u - .42, x1 - .2, y + .14, u, 'gruen', ohne='o')
    yn = 96.
    dx = lambda y: (y - y1) * .10
    D0, D1 = [(x0, y1), (x0 + dx(yn) * .7, yn)], [(x1, y1), (x1 - dx(yn) * .3, yn)]
    lauf(N, D0[::-1], -3., 2., 'bahn', *beton)
    lauf(N, D0[::-1], 2., o + .9, 'bahn', *beton, s0=3.)
    lauf(N, D1, -3., 2., 'bahn', *beton)
    lauf(N, D1, 2., o + .9, 'bahn', *beton)
    for x in (x0, x1 - 30.2 / 2):
        lauf(N, [(x, y1), (x + 15.1, y1)], -3., o, 'bahn', *beton)
    N.flaeche([(*D0[0], o), (*D1[0], o), (*D1[1], o), (*D0[1], o)], 'schotter')
    lauf(N, [D1[1], D0[1]], -3., o + .9, 'bahn', *beton)
    # Zug auf dem vorderen Gleis, ein zweiter auf dem dritten
    def wagen(p, q):
        l = math.dist(p, q)
        tx, ty = (q[0] - p[0]) / l, (q[1] - p[1]) / l
        L = lambda e, v, z: (p[0] + tx * e + ty * v, p[1] + ty * e - tx * v, z)
        g = o + .25
        kante = [(1.45, g), (1.45, g + 3.0), (1.05, g + 3.55), (0., g + 3.7)]
        for s in (1, -1):
            w = [L(.1, s * 1.45, g), L(l - .1, s * 1.45, g), L(l - .1, s * 1.45, g + 3.35), L(.1, s * 1.45, g + 3.35)]
            uv = [(0., zug[0] + .02), (1., zug[0] + .02), (1., zug[1]), (0., zug[1])]
            N.flaeche(w if s > 0 else w[::-1], 'bahn', uv=uv if s > 0 else uv[::-1])
            dach = [L(.1, s * 1.45, g + 3.35), L(l - .1, s * 1.45, g + 3.35), L(l - .1, s * .9, g + 3.75), L(.1, s * .9, g + 3.75)]
            N.flaeche(dach if s > 0 else dach[::-1], 'metall')
        N.flaeche([L(.1, .9, g + 3.75), L(l - .1, .9, g + 3.75), L(l - .1, -.9, g + 3.75), L(.1, -.9, g + 3.75)], 'metall')
        for e, w in ((.1, -1), (l - .1, 1)):
            s = [L(e, 1.45, g), L(e, -1.45, g), L(e, -1.45, g + 3.35), L(e, -.9, g + 3.75), L(e, .9, g + 3.75), L(e, 1.45, g + 3.35)]
            N.flaeche(s if w > 0 else s[::-1], 'metall')
            s = [L(e + w * .02, 1.1, g + 1.5), L(e + w * .02, -1.1, g + 1.5), L(e + w * .02, -1.1, g + 3.1), L(e + w * .02, 1.1, g + 3.1)]
            N.flaeche(s if w > 0 else s[::-1], 'dunkel')
        if st == 0:
            N.quader(*[f(L(l * .3, -.7, 0)[k], L(l * .5, .7, 0)[k]) for f, k in ((min, 0), (min, 1))], g + 3.75, *[f(L(l * .3, -.7, 0)[k], L(l * .5, .7, 0)[k]) for f, k in ((max, 0), (max, 1))], g + 4.05, 'metall', ohne='u')
    for x, y, m in ((59.4, 72., 5), (72.8, 34., 3)):
        for k in range(m):
            wagen((x + (y - 20.2 * k) * .015, y - 20.2 * k), (x + (y - 20.2 * (k + 1)) * .015, y - 20.2 * (k + 1)))
    N.schiebe(-ox, -oy)
    return N


def bahnhof(lib, aus):
    M = MalA('shibuya-bahnhof', lib, aus, name='Bahnhof und Bahnbrücke', gross=5., atlas=(2048, 1024, 512), orm=True)
    stoffe(M)
    M.farbton('gruen', (.075, .19, .10), rau=.55, schmutz=.35, var=.08, streifen=.25, kante=0.)
    M.foto('schotter', 'Gravel022', 2., hell=.20, schmutz=.3, var=.1, streifen=0, kante=0, dichte=.3)
    for st in (0, 1, 2):
        M.stufe(st, _bahnhof(M, st), kaefig=(.4, .8, 2.)[st])
    M.fertig(*ort(66., -20.), sicht=2000, front=280, hoehe=37.55, grund=[W(*p) for p in ((43.5, -20.5), (85, -19.8), (94.5, -62), (62, -67.5), (49, -67.5))])


# ---------------------------------------------------------------- der Platz
KN = [(-69, 12.5), (-50, 12.3), (-34, 11.4), (-24, 9.4), (-12, 8.6), (-5, 9.4), (0, 12.), (3.6, 16.5), (6., 24.), (9., 34.), (13., 47.), (16.2, 58)]
KO = [(27., 58), (22., 36.), (19.9, 25.), (19.7, 18.), (21.5, 12.4), (26., 7.6), (33., 4.4), (42., 3.), (50, 2.4)]
KS = [(50, -14.), (36., -14.6), (24., -15.2), (17.5, -16.8), (12.6, -20.4), (9.6, -26.), (6.6, -36.), (3., -47.), (-3.4, -64)]
KW = [(-35.5, -64), (-31.6, -48.), (-28.2, -34.), (-27.6, -24.), (-29.4, -16.4), (-34.5, -10.6), (-44., -7.4), (-56., -6.), (-69, -5.6)]
WAND = {'n': [(6.4, 58), (3.2, 46), (.6, 26.4), (-6, 25.8), (-18, 27.8), (-33, 41), (-37, 47), (-50, 47), (-34.2, 26), (-36, 23.8), (-68, 18.4), (-69, 18.4)],
        'o': [(50, 7.6), (47, 7.6), (36, 8.4), (30, 13), (24, 16.4), (28.4, 45), (32.4, 58)],
        's': [(-3.4, -64), (-3.4, -66), (49, -67), (43.6, -21), (50, -20)],
        'w': [(-69, -12), (-66, -12), (-48, -12), (-38, -25), (-45, -59), (-47, -64)]}
STRASSE = KN + KO + KS + KW
GEHWEG = {'n': KN + WAND['n'], 'o': KO + WAND['o'], 's': KS + WAND['s'][1:], 'w': KW + WAND['w']}
RAND = KN + [(32.4, 58)] + WAND['o'][:6][::-1]                    # nur zum Nachschlagen
AUSSEN = [(-69, -12), (-69, 18.4), (-68, 18.4), (-36, 23.8), (-34.2, 26), (-50, 47), (-37, 47), (-33, 41), (-18, 27.8), (-6, 25.8), (.6, 26.4), (3.2, 46), (6.4, 58), (32.4, 58), (28.4, 45), (24, 16.4), (30, 13), (36, 8.4), (47, 7.6), (50, 7.6),
          (50, -20), (43.6, -21), (49, -67), (-3.4, -66), (-47, -64), (-45, -59), (-38, -25), (-48, -12)]
# Überwege: Mitte am einen und am andern Bordstein, Breite
ZEBRA = [((-25., 9.2), (-32.6, -12.), 6.), ((6.9, 27.2), (20., 26.), 6.), ((31.5, 5.), (30., -14.9), 6.), ((7.6, -32.5), (-28., -29.), 6.), ((14.6, -18.6), (-11.5, 8.8), 9.)]
HALT = [((-38., 11.2), (-37.6, 2.8)), ((14.4, 31.6), (20.6, 30.6)), ((36.6, -14.2), (36.4, -6.4)), ((-28.4, -35.6), (-11., -36.6))]
LINIEN = [((-68, 3.1), (-41., 2.6)), ((21.2, 57.), (15.4, 34.)), ((49., -5.8), (39., -6.)), ((-26., -62.), (-18., -38.)), ((-14., -63.), (-6., -38.))]
BAEUME = [(15.5, -31.), (21., -40.), (12.6, -43.), (30., -25.5), (37.5, -31.), (18.5, -58.), (28., -61.), (39.5, -60.), (-49., 15.4), (-59., 15.2)]  # ebenso in worldshibuya.ts


def rechteck(a, b, breit):
    l = math.dist(a, b)
    nx, ny = -(b[1] - a[1]) / l * breit / 2, (b[0] - a[0]) / l * breit / 2
    return ccw([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)])


def zebraflaechen():
    """Je Überweg das Rechteck vom ersten bis zum letzten Streifen, sein Anfang und seine Laufrichtung"""
    aus = []
    for a, b, br in ZEBRA:
        l = math.dist(a, b)
        t = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        n = int((l - .5) / .9)
        s0 = (l - (n * .9 - .45)) / 2
        p, q = [(a[0] + t[0] * s, a[1] + t[1] * s) for s in (s0, l - s0)]
        aus.append((rechteck(p, q, br), p, t))
    return aus


def streifen():
    """Jeder Streifen 45 cm, dazwischen 45 cm; lang quer zur Laufrichtung, also in Fahrtrichtung"""
    aus = []
    for a, b, br in ZEBRA:
        l = math.dist(a, b)
        tx, ty = (b[0] - a[0]) / l, (b[1] - a[1]) / l
        n = int((l - .5) / .9)
        s0 = (l - (n * .9 - .45)) / 2
        for k in range(n):
            p, q = [(a[0] + tx * (s0 + k * .9 + e), a[1] + ty * (s0 + k * .9 + e)) for e in (0, .45)]
            aus.append(rechteck(p, q, br))
    return aus


def netzflaeche(N, P, loops, weite, wahl, z):
    """Fläche P in Dreiecke, die den Linien der loops folgen; Rasterpunkte alle weite Meter, damit sie sich dem Gelände anschmiegt"""
    P = ccw(P)
    V, E = [], []
    kanten = []
    for r in [P] + loops:                                        # lange Kanten teilen, sonst spannt sich ein Dreieck über den Knick im Gelände
        r = [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for p, q in zip(r, r[1:] + r[:1]) for n in [max(1, math.ceil(math.dist(p, q) / weite))] for k in range(n)]
        b = len(V)
        V += [Vector(p) for p in r]
        E += [(b + i, b + (i + 1) % len(r)) for i in range(len(r))]
        kanten += list(zip(r, r[1:] + r[:1]))

    def fern(x, y):
        for a, b in kanten:
            ex, ey = b[0] - a[0], b[1] - a[1]
            t = max(0, min(1, ((x - a[0]) * ex + (y - a[1]) * ey) / (ex * ex + ey * ey or 1e-9)))
            if math.hypot(x - a[0] - ex * t, y - a[1] - ey * t) < weite * .3:
                return False
        return True
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    x = min(xs) + weite / 2
    while x < max(xs):
        y = min(ys) + weite / 2
        while y < max(ys):
            if drin(P, x, y) and fern(x, y):
                V.append(Vector((x, y)))
            y += weite
        x += weite
    co, _, F, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-4)
    n = 0
    for f in F:
        q = [tuple(co[i]) for i in f]
        m = (sum(p[0] for p in q) / 3, sum(p[1] for p in q) / 3)
        if abs(flaeche(q)) < 1e-5 or not drin(P, *m):
            continue
        mat = wahl(*m)
        b = N.mal.mats[mat]['breite']
        uv = [(p[0] / b, p[1] / b) for p in ccw(q)]
        if mat == 'zebra':
            _, a, t = next(r for r in zebraflaechen() if drin(r[0], *m))
            uv = [(((p[0] - a[0]) * t[0] + (p[1] - a[1]) * t[1]) / b, ((p[1] - a[1]) * t[0] - (p[0] - a[0]) * t[1]) / b) for p in ccw(q)]
        N.flaeche([(*p, z) for p in ccw(q)], mat, uv=uv, plan=PL[mat in ('strich', 'gelb', 'zebra')])
        n += 1
    return n


PL = [-1, -1]  # Abwicklung für Belag und, getrennt davon, für Striche: sonst verliefe im Atlas das Weiß in den Asphalt
ROT = 'mast'


def poller(N, x, y, st):
    N.dreh([(.06, .08), (.06, .82), (.04, .86)], 'metall', n=(8, 5, 3)[st], mitte=(x, y))


def gelaender(N, P, st):
    """Weißes Rohrgeländer am Bordstein"""
    for a, b in zip(P, P[1:]):
        l = math.dist(a, b)
        n = max(1, round(l / 2.))
        w = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        for k in range(n + 1 if b == P[-1] else n):
            x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            N.quader(x - .035, y - .035, .08, x + .035, y + .035, .92, 'weiss', ohne='u')
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        for z in (.88, .62, .36) if st == 0 else (.88, .5):
            N.quader(mx - l / 2, my - .025, z - .03, mx + l / 2, my + .025, z + .03, 'weiss', dreh=w)


def leuchte(N, x, y, w, st, rot=False):
    """Mast mit geschwungenem Arm, wie sie an der Kreuzung stehen"""
    m = N.marke()
    n = (10, 6, 4)[st]
    f = ROT if rot else 'metall'
    N.dreh([(.24, .08), (.24, .5), (.13, .62), (.09, 7.6)], f, n=n, mitte=(0, 0), zu=False)
    k = (7, 4, 2)[st]
    P = [(0., .0)] + [(1.9 * math.sin(math.pi / 2 * i / k), 7.6 + 1.5 * (1 - math.cos(math.pi / 2 * i / k)) if False else 7.6 + 1.5 * math.sin(math.pi / 2 * i / k) ** .8) for i in range(k + 1)][0:]
    P = P[1:]
    for (a, z0), (b, z1) in zip(P, P[1:]):
        for dy0, dy1, h0, h1 in ((-.07, -.07, -.07, .07), (-.07, .07, .07, .07), (.07, .07, .07, -.07), (.07, -.07, -.07, -.07)):
            N.flaeche([(a, dy0, z0 + h0), (b, dy0, z1 + h0), (b, dy1, z1 + h1), (a, dy1, z0 + h1)][::-1], f)
    N.quader(1.7, -.17, 8.98, 2.6, .17, 9.14, 'metall')
    N.quader(1.75, -.14, 8.95, 2.55, .14, 8.98, 'lampe')
    N.drehe(w, ab=m)
    N.schiebe(x, y, 0., ab=m)


def hund(M, st):
    """Sitzender Akita aus verschmolzenen Körpern, Blick nach -x"""
    k = lambda *a, **b: M.koerper(*a, **b)
    q = [k('kugel', (.10, 0, .30), (.52, .40, .52)), k('kugel', (-.10, 0, .52), (.40, .36, .60), (0, 20, 0)), k('kugel', (-.20, 0, .80), (.28, .27, .36)), k('kugel', (-.28, 0, 1.0), (.31, .29, .28)),
         k('kegel', (-.45, 0, .955), (.17, .16, .20), (0, -96, 0)), k('kugel', (-.49, 0, .95), (.10, .10, .09)), k('kugel', (.33, .05, .20), (.26, .15, .16))]
    for s in (-1, 1):
        q += [k('walze', (-.27, s * .115, .26), (.10, .10, .54), (0, -3, 0)), k('kugel', (-.33, s * .115, .035), (.19, .12, .09)), k('kugel', (.06, s * .19, .17), (.40, .17, .34)), k('kugel', (-.10, s * .21, .04), (.30, .11, .09)),
              k('kegel', (-.23, s * .10, 1.155), (.10, .06, .15), (s * -8, 6, 0))]
    ob = M.verschmelze(q, .014, 3)
    return M.dezimiere(ob, (3600, 700, 160)[st], 'hund%d' % st)


def _platz(M, st):
    N = M.netz('platz%d' % st)
    PL[0], PL[1] = M.plan((0, 0, 1)), M.plan((0, 0, 1))
    zs = [r for r, *_ in zebraflaechen()]
    linien = [rechteck(a, b, .45) for a, b in HALT]
    for a, b in LINIEN:
        l = math.dist(a, b)
        n = int(l // 7)
        for k in range(n + 1):
            p, q = [(a[0] + (b[0] - a[0]) * e / l, a[1] + (b[1] - a[1]) * e / l) for e in (k * 7., min(l, k * 7. + 4.))]
            if math.dist(p, q) > 1:
                linien.append(rechteck(p, q, .15))
    S = ccw(STRASSE)
    linien = [r for r in linien if all(drin(S, *p) for p in r)]
    netzflaeche(N, STRASSE, zs + linien, (5., 8., 16.)[st], lambda x, y: 'zebra' if any(drin(r, x, y) for r in zs) else 'strich' if any(drin(r, x, y) for r in linien) else 'asphalt', .06)
    # Gehwege: Randstein, an den Überwegen ein gelber Streifen mit Noppen
    def rand(K, breit):
        aus = []
        for i, p in enumerate(K):
            a, b = K[max(0, i - 1)], K[min(len(K) - 1, i + 1)]
            l = math.dist(a, b)
            aus.append((p[0] - (b[1] - a[1]) / l * breit, p[1] + (b[0] - a[0]) / l * breit))
        return aus
    gelb = []
    for a, b, br in ZEBRA:
        l = math.dist(a, b)
        for p, s in ((a, -1), (b, 1)):
            x, y = p[0] + (b[0] - a[0]) / l * s * 1.1, p[1] + (b[1] - a[1]) / l * s * 1.1
            nx, ny = -(b[1] - a[1]) / l * br / 2, (b[0] - a[0]) / l * br / 2
            gelb.append(rechteck((x - nx, y - ny), (x + nx, y + ny), .6))
    for k, K in (('n', KN), ('o', KO), ('s', KS), ('w', KW)):
        innen = rand(K, .22)
        stein = K + innen[::-1]
        P = ccw(GEHWEG[k])
        g = [r for r in gelb if all(drin(P, *p) for p in r)] if st < 2 else []
        loops = g + ([ccw(stein)] if st < 2 else [])
        sc = ccw(stein)
        netzflaeche(N, P, loops, (4., 5., 10.)[st], lambda x, y: 'gelb' if any(drin(r, x, y) for r in g) else 'stein' if drin(sc, x, y) else 'platten', .10)
        lauf(N, K[::-1], .0, .10, 'stein')
    A = ccw(AUSSEN)
    lauf(N, A, -.5, .10, 'platten', zu=True)
    # Baumscheiben mit rundem Sitzring
    n = (18, 10, 6)[st]
    for x, y in BAEUME:
        r = 1.55 if y < 0 else .95
        N.dreh([(r, .1), (r, .50), (r - .1, .55), (r - .42, .55), (r - .45, .42)], 'stein', n=n, mitte=(x, y), zu=False)
        N.dreh([(r - .45, .42), (0., .47)], 'erde', n=n, mitte=(x, y), zu=False)
    # Hundefigur auf Granitsockel, Blick zum Bahnhof
    hx, hy = 24.5, -50.
    m = N.marke()
    N.aus(hund(M, st), 'bronze')
    N.strecke(1.05, 1.05, 1.05, ab=m)
    N.schiebe(0, 0, 1.62, ab=m)
    N.quader(-.62, -.42, 1.5, .52, .42, 1.63, 'granit', ohne='u')
    N.quader(-.72, -.52, .3, .62, .52, 1.5, 'granit', ohne='uo')
    N.quader(-1.05, -.85, .05, .95, .85, .3, 'granit', ohne='u')
    if st < 2:
        N.quader(-.74, -.26, .85, -.70, .26, 1.15, 'bronze')
    N.drehe(-150, ab=m)
    N.schiebe(hx, hy, ab=m)
    # Geländer am Bordstein, offen an den Überwegen
    zu = [(K, s) for K in (KN, KO, KS, KW) for s in (0,)]
    for K, _ in zu:
        I = rand(K, .55)
        lang, stueck = 0., []
        for a, b in zip(I, I[1:]):
            l = math.dist(a, b)
            lauf_ = None
            for e in range(int(l // 2)):
                p, q = [(a[0] + (b[0] - a[0]) * (e + d) * 2. / l, a[1] + (b[1] - a[1]) * (e + d) * 2. / l) for d in (0, 1)]
                frei = min(min(math.dist(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), z) for z in (u, v)) - br / 2 for u, v, br in ZEBRA)
                weg = abstand((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                if frei > 1.6 and weg > 3.4 and st < 2:          # bis zu drei Felder haben durchgehende Rohre
                    lauf_ = [lauf_[0], q, lauf_[2] + 1] if lauf_ else [p, q, 1]
                    if lauf_[2] == 3:
                        gelaender(N, lauf_[:2], st)
                        lauf_ = None
                elif lauf_:
                    gelaender(N, lauf_[:2], st)
                    lauf_ = None
            if lauf_:
                gelaender(N, lauf_[:2], st)
    for x, y, w, rot in ((-20.5, 12., -70, True), (4., 20.6, -20, True), (22.5, 15.6, 215, True), (35.5, -16.8, 95, True), (15., -22.6, 140, True), (-31.8, -16.4, 25, True), (-31.6, -38.5, 10, False), (5.4, -44.5, 170, False), (-46., 14.6, -90, False), (24.4, 40., 165, False), (44., -17., 90, False), (30., -45., 0, False)):
        if abstand(x, y) > 2.4:
            leuchte(N, x, y, w, st, rot)
    # Eingänge zur U-Bahn: Glaswände, flaches Dach, blaues Schild
    for x, y, w in ((-26., 16.8, 24), (-41., -24., 76), (-42.2, -44., 78), (33.5, -47., 8)):
        m = N.marke()
        for s in (-1, 1):
            N.quader(-3.6, s * 1.5 - .05, .1, 3.6, s * 1.5 + .05, 2.75, 'scheibe', ohne='u')
            for x0 in (-3.6, -1.2, 1.2, 3.6) if st < 2 else (-3.6, 3.6):
                N.quader(x0 - .07, s * 1.5 - .09, .1, x0 + .07, s * 1.5 + .09, 2.8, 'metall', ohne='u')
        N.quader(3.5, -1.5, .1, 3.6, 1.5, 2.75, 'scheibe', ohne='u')
        N.quader(-3.4, -1.4, .11, 3.4, 1.4, .13, 'dunkel', ohne='u')
        N.quader(-4.2, -1.95, 2.8, 4.0, 1.95, 3.02, 'metall')
        N.quader(-4.26, -1.6, 2.86, -4.18, 1.6, 3.4, 'blau')
        N.drehe(w, ab=m)
        N.schiebe(x, y, ab=m)
    if st < 2:                                                   # Bänke
        for x, y, w in ((26., -31., 20), (33.5, -37.5, -30), (24., -56., 95)):
            N.quader(x - 1.1, y - .25, .5, x + 1.1, y + .25, .58, 'platten', dreh=w)
            for s in (-.8, .8):
                N.quader(x - .06 + s, y - .2, .1, x + .06 + s, y + .2, .5, 'metall', dreh=w, um=(x, y))
    return N


WEG = [(50, -6.), (28, -6), (0, -3), (-4, 10), (5, 32), (12, 66), (12, 66), (5, 32), (-4, 10), (-3, 0), (-9, -2), (-38, 2), (-64, 2), (-52, 7), (-22, 4), (-4, 10)]


def abstand(x, y):
    d = 1e9
    for (ax, ay), (bx, by) in zip(WEG, WEG[1:]):
        l = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-9
        f = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l))
        d = min(d, math.hypot(x - ax - (bx - ax) * f, y - ay - (by - ay) * f))
    return d


def platz(lib, aus):
    M = MalA('shibuya-kreuzung', lib, aus, name='Kreuzung von Shibuya', gross=2., atlas=(2048, 1024, 512), orm=True)
    M.stapel = False
    eben = dict(streifen=0, kante=0, lose=2)
    M.foto('asphalt', 'clean_asphalt', 3.2, einfarbig=True, streu=True, hell=.105, farbe=(1., 1., 1.02), schmutz=.35, var=.10, dichte=.35, dreck=(.05, .05, .05), **eben)
    M.foto('strich', 'clean_asphalt', 3.2, einfarbig=True, hell=.56, farbe=(1., 1., .985), schmutz=.30, var=.10, dichte=.35, dreck=(.22, .22, .21), **eben)
    M.foto('zebra', 'shib_zebra', 3.6, hell=.33, schmutz=.3, var=.08, dichte=.35, dreck=(.12, .12, .12), bild=True, **eben)
    M.foto('platten', 'large_grey_tiles', 2.4, einfarbig=True, hell=.27, farbe=(1.05, 1., .93), schmutz=.35, var=.10, dichte=.35, dreck=(.12, .115, .10), **eben)
    M.foto('gelb', 'TactilePaving001', 1.2, einfarbig=True, hell=.42, farbe=(1.25, .92, .13), schmutz=.3, var=.08, dichte=.5, dreck=(.25, .18, .06), **eben)
    M.foto('stein', 'Granite002B', 2., hell=.40, farbe=(1., 1., .98), schmutz=.35, var=.08, dichte=.6, dreck=(.15, .15, .14), **eben)
    for n, f, r in (('erde', (.075, .055, .035), .95), ('granit', (.23, .225, .22), .55), ('bronze', (.115, .085, .05), .42), ('metall', (.42, .43, .44), .45), ('mast', (.20, .062, .045), .5), ('weiss', (.70, .70, .68), .5), ('dunkel', (.03, .032, .035), .6), ('lampe', (.85, .84, .78), .4), ('blau', (.03, .12, .42), .4)):
        M.farbton(n, f, rau=r, schmutz=.3, var=.08, streifen=.1 if n in ('granit', 'bronze') else 0, kante=0, dichte=1.8 if n in ('bronze', 'granit') else .9)
        M.mats[n]['lose'] = 1
    M.farbton('scheibe', (.55, .66, .70), rau=.08, schmutz=.05, var=.02, streifen=0, kante=0, durch=.32)
    M.mats['scheibe']['lose'] = 1
    for st in (0, 1, 2):
        M.stufe(st, _platz(M, st), kaefig=(.06, .12, .3)[st])
    ring = [W(*p) for p in ccw(AUSSEN)]
    boden = dict(ring=[W(*p) for p in ((-95, -30), (-50, -96), (50, -96), (60, -20), (58, 12), (36, 66), (4, 66), (-40, 60), (-95, 24))], hoehe=[36.8, 36.5, 36.9, 37.7, 37.7, 37.4, 37.3, 36.8, 36.9], rand=4., saum=32.)
    M.fertig(*C, name_lokal='渋谷スクランブル交差点', sicht=900., front=150, hoehe=HOCH, eben=boden, grund=ring, eigen=[ring])


ALLE = {'platz': platz, 'glasecke': glasecke, 'rundturm': rundturm, 'hochturm': hochturm, 'bahnhof': bahnhof}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
