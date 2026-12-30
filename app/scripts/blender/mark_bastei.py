# Bastei in der Sächsischen Schweiz: Basteibrücke (76 m, sieben Bögen, 1851) zwischen den Felstürmen, Neurathen, Wehltürme und der Fels der Aussicht.
# Felsen aus dem Geländemodell DGM1 des Landes Sachsen (GeoSN, dl-de/by-2-0), 1 m Raster, nur hier abgeleitet; die Rohdaten liegen neben der Texturensammlung (<Texturensammlung>/../erbe/dgm1_bastei.f32).
# Der Talboden kommt als Gitter ins Register (eben), die Welt formt ihr Gelände danach. Achsen: Nord nach +y, z = 0 auf 230 m, Nullpunkt 50,96174 N 14,0730 O.
# Kachel elbsandstein aus tex_elbsand.py (eigenes Werk, CC0). Aufruf: blender -b --factory-startup -P mark_bastei.py -- <Texturensammlung> <Ausgabeordner> [bruecke,neurathen,wehltuerme,aussicht]
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mark import argumente  # noqa: E402
from mark_bayon import zufall  # noqa: E402
from mark_teile_asien import MalA, arbeite, quaderz, welt  # noqa: E402

ORT, NULL = (50.96174, 14.0730), 230.
A, B, DECK = np.array((-37., 17.45)), np.array((38., -16.95)), 281.75  # Achse der Brücke, Belag über dem Meer
LA = float(np.hypot(*(B - A)))
U = (B - A) / LA
V = np.array((-U[1], U[0]))  # quer, nach Norden
# Weg über die Brücke zur Aussicht: aus der Karte, Höhen aus dem Geländemodell
# Von der Schlucht bis kurz vor die Brücke genau die Strecke (bastei_aufstieg.json, Höhen der Strecke): Der frühere Verlauf stieg auf 17 m um 14 m, man lief gegen eine Felswand
_auf = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bastei_aufstieg.json'), encoding='utf-8'))['weg']
STEIG = [(q[1], q[2], q[3]) for q in _auf if 1395 <= q[0] <= 1552.5 and q[0] % 7.5 == 0] + [(57., -18., 279.6), (43., -20., 281.2),
         (38., -16.95, DECK), (1., 0., DECK), (-37., 17.45, DECK), (-46., 26., 0), (-55., 42., 0), (-77., 57., 0), (-84., 65., 0), (-96., 73., 0), (-88., 40., 0), (-80., 14., 0)]


def daten(lib):
    return os.environ.get('BASTEI_DATEN') or os.path.join(lib, '..', 'erbe')


class Gelaende:
    def __init__(self, lib):
        ordner = daten(lib)
        self.D = np.fromfile(os.path.join(ordner, 'dgm1_bastei.f32'), np.float32).reshape(601, 601).astype(float)
        self.g = json.load(open(os.path.join(ordner, 'ba_gitter.json')))
        self.F = np.fromfile(os.path.join(ordner, 'ba_F.f32'), np.float32).reshape(601, 601).astype(float)
        self.weg = np.array([[float(q) for q in z.replace('x', ' ').split()[1:4:2]] for z in open(os.path.join(ordner, 'ba_weg.txt'))])
        y, x = np.mgrid[-300:301, -300:301].astype(float)
        self.x, self.y = x, y
        # Unter der Brücke steht das Geländemodell teils auf dem Bauwerk: dort höchstens bis unter die Bögen
        s, q = (x - A[0]) * U[0] + (y - A[1]) * U[1], (x - A[0]) * V[0] + (y - A[1]) * V[1]
        k = (s > .5) & (s < LA - .5) & (np.abs(q) < 2.6)
        self.D[k] = np.minimum(self.D[k], 279.4)
        k = (s > 17.) & (s < 26.5) & (np.abs(q) < 3.2)
        self.D[k] = np.minimum(self.D[k], 262.)
        # Steig: 2,2 m breit eben in den Fels gelegt
        self.steig = [(x_, y_, h or float(np.median(self.D[int(y_) + 299:int(y_) + 302, int(x_) + 299:int(x_) + 302]))) for x_, y_, h in STEIG]
        for i, (a, b) in enumerate(zip(self.steig, self.steig[1:])):
            if a[2] == b[2] == DECK:
                continue
            ex, ey = b[0] - a[0], b[1] - a[1]
            l2 = ex * ex + ey * ey
            t = np.clip(((x - a[0]) * ex + (y - a[1]) * ey) / l2, 0, 1)
            d = np.hypot(x - a[0] - ex * t, y - a[1] - ey * t)
            ziel = a[2] + (b[2] - a[2]) * t
            w = np.where(ziel > self.D, np.clip((6.5 - d) / 4., 0, 1), np.clip((3.5 - d) / 1.4, 0, 1))  # Gasse im Fels, wo der Weg tiefer liegt; breiter Felsrücken, wo er höher liegt
            self.D = self.D * (1 - w) + (ziel - .24 * np.clip((1.6 - d) / .5, 0, 1)) * w  # unter dem Belag etwas tiefer: Die Verwitterung (bis 17 cm) stand sonst über den Stufen
        wd = np.full(x.shape, 99.)
        for px, py in self.weg:
            if abs(px) < 300 and abs(py) < 300:
                wd = np.minimum(wd, np.hypot(x - px, y - py))
        M = (self.D - self.F > 3.2) & (wd > 3.2) & ~np.isnan(self.F)
        # nur zusammenhängende Felsen, die wirklich hoch sind
        nr = np.zeros(M.shape, int)
        n = 0
        self.M = np.zeros(M.shape, bool)
        for j0, i0 in zip(*np.where(M)):
            if nr[j0, i0]:
                continue
            n += 1
            nr[j0, i0], st, alle = n, [(j0, i0)], []
            while st:
                j, i = st.pop()
                alle.append((j, i))
                for b, a in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
                    if 0 <= b < 601 and 0 <= a < 601 and M[b, a] and not nr[b, a]:
                        nr[b, a] = n
                        st.append((b, a))
            al = np.array(alle)
            h = self.D[al[:, 0], al[:, 1]] - self.F[al[:, 0], al[:, 1]]
            if len(alle) > 60 and h.max() > 8:
                self.M[al[:, 0], al[:, 1]] = True

    def bei(self, Q, x, y):
        x, y = np.asarray(x, float) + 300, np.asarray(y, float) + 300
        i, j = np.clip(x.astype(int), 0, 599), np.clip(y.astype(int), 0, 599)
        a, b = x - i, y - j
        return (Q[j, i] * (1 - a) + Q[j, i + 1] * a) * (1 - b) + (Q[j + 1, i] * (1 - a) + Q[j + 1, i + 1] * a) * b


def rauschen(x, y, z, saat):
    """Glattes Rauschen 0 bis 1 im Raum"""
    T = np.random.RandomState(saat).rand(32, 32, 32)
    p = [np.asarray(q, float) + 1000. for q in (x, y, z)]
    i = [np.floor(q).astype(int) for q in p]
    f = [q - k for q, k in zip(p, i)]
    f = [q * q * (3 - 2 * q) for q in f]
    o = 0.
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                o = o + T[(i[0] + a) % 32, (i[1] + b) % 32, (i[2] + c) % 32] * (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2])
    return o


_r = np.random.RandomState(4)
LAGEN = np.cumsum(np.concatenate([[90.], _r.uniform(.9, 3.4, 110)]))
VOR = _r.uniform(-1., 1., 112)


def verwittert(co, no):
    """Wände in waagrechte Lagen zerlegt: jede wölbt sich vor, dazwischen Kehlen, dazu Rundung und Grübchen"""
    x, y, z = co.T
    z = z + NULL
    steil = np.clip(1.25 - np.abs(no[:, 2]) * 1.5, 0, 1)
    h = np.hypot(no[:, 0], no[:, 1]) + 1e-6
    q = z + 2.2 * (rauschen(x / 26, y / 26, z / 60, 1) - .5) + .02 * x
    i = np.clip(np.searchsorted(LAGEN, q) - 1, 0, len(LAGEN) - 2)
    t = (q - LAGEN[i]) / (LAGEN[i + 1] - LAGEN[i])
    dick = LAGEN[i + 1] - LAGEN[i]
    stark = .35 + .9 * rauschen(x / 14, y / 14, z / 9, 2)
    d = (.26 * VOR[i] + .30 * (1 - np.abs(2 * t - 1) ** 3) - .34 * np.exp(-(np.minimum(t, 1 - t) * dick / .22) ** 2)) * stark
    d += .55 * (rauschen(x / 4.5, y / 4.5, z / 7, 3) - .5) + .22 * (rauschen(x / 1.6, y / 1.6, z / 1.2, 5) - .5)
    # senkrechte Klüfte
    for f, saat, tief in ((11., 11, 1.1), (5., 12, .5)):
        d -= tief * np.exp(-((rauschen(x / f, y / f, z / 90, saat) - .5) / .045) ** 2)
    co[:, 0] += no[:, 0] / h * d * steil
    co[:, 1] += no[:, 1] / h * d * steil
    co[:, 2] += (1 - steil) * .35 * (rauschen(x / 2.2, y / 2.2, 0 * z, 7) - .5)
    return co


def felskoerper(M, G, kasten, weite=.5):
    """Geschlossener Körper über dem Talboden im Kasten (x0, x1, y0, y1), aus dem Höhenfeld, dann neu vernetzt und verwittert"""
    import bpy
    x0, x1, y0, y1 = kasten
    nx, ny = int((x1 - x0) / weite) + 1, int((y1 - y0) / weite) + 1
    X, Y = np.meshgrid(x0 + np.arange(nx) * weite, y0 + np.arange(ny) * weite)
    m = G.bei(G.M.astype(float), X, Y) > .5
    T = G.bei(G.D, X, Y) - NULL
    U_ = np.minimum(G.bei(G.F, X, Y) - NULL - 3.5, T - 2.)
    z = m[:-1, :-1] & m[1:, :-1] & m[:-1, 1:] & m[1:, 1:]
    ecken = np.zeros((ny, nx), bool)
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
        ecken[a:ny - 1 + a, b:nx - 1 + b] |= z
    nr = np.full((ny, nx), -1)
    k = int(ecken.sum())
    nr[ecken] = np.arange(k)
    v = np.concatenate([np.stack([X[ecken], Y[ecken], T[ecken]], 1), np.stack([X[ecken], Y[ecken], U_[ecken]], 1)])
    j, i = np.where(z)
    a, b, c, d = nr[j, i], nr[j, i + 1], nr[j + 1, i + 1], nr[j + 1, i]
    f = [np.stack([a, b, c, d], 1), np.stack([d, c, b, a], 1) + k]
    Zp = np.pad(z, 1)
    for dj, di, p, q in ((-1, 0, a, b), (0, 1, b, c), (1, 0, c, d), (0, -1, d, a)):
        r = ~Zp[j + 1 + dj, i + 1 + di]
        f.append(np.stack([p[r] + k, q[r] + k, q[r], p[r]], 1))
    f = np.concatenate(f)
    me = bpy.data.meshes.new('fels')
    me.from_pydata(v.tolist(), [], f.tolist())
    me.update()
    ob = bpy.data.objects.new('fels', me)
    bpy.context.scene.collection.objects.link(ob)
    ob = M.verschmelze([ob], .55, 1)
    M.forme(ob, verwittert)
    print('Urbild', len(ob.data.polygons), 'Flächen', flush=True)
    return ob


STOFF = lambda m, n: 'decke' if n[2] > .87 else 'fels'


def zu_netz(M, G, ob, name):
    """Vereinfachten Körper als Netz mit Stoffen, ohne alles, was im Boden steckt"""
    N = M.netz(name)
    me = ob.data
    me.calc_loop_triangles()
    co = np.array([v.co[:] for v in me.vertices])
    tief = co[:, 2] < G.bei(G.F, co[:, 0], co[:, 1]) - NULL - 2.6
    for t in me.loop_triangles:
        k = list(t.vertices)
        if tief[k].all() or t.normal[2] < -.8 and tief[k].any():
            continue
        stoff, uv = STOFF(None, t.normal), None
        if stoff == 'fels':  # Schichten der Kachel überall waagrecht, auch auf schrägen Flächen
            q_ = 1 if abs(t.normal[0]) > abs(t.normal[1]) else 0
            uv = [(float(co[q][q_]) / 7., float(co[q][2]) / 7.) for q in k]
        N.flaeche([tuple(co[q]) for q in k], stoff, uv)
    return N


# ---------- Brücke ----------
BOGEN = [(7.4, 5.2), (21.8, 11.2), (41.2, 7.6), (57.8, 9.6), (67.6, 3.6), (72.6, 3.0), (77.4, 2.8)]  # Mitte vom Westende, lichte Weite


def bruecke_netz(N, G, st):
    s0 = lambda s, q, z: (*(A + U * s + V * q), z - NULL)
    HB = 1.62  # halbe Breite des Mauerwerks
    n = (12, 6, 4)[st]
    kaempfer = DECK - 1.15
    grund = lambda s: min(float(G.bei(G.D, *(A + U * k + V * q))) for k in (s - 1., s, s + 1.) for q in (-2., 0., 2.)) - 1.5
    teile, letzt = [], -2.2
    for i, (m, w) in enumerate(BOGEN):
        teile += [('p', letzt, m - w / 2), ('b', m - w / 2, m + w / 2)]
        letzt = m + w / 2
    teile.append(('p', letzt, LA + 2.2))
    oben = DECK - .28
    for art, a, b in teile:
        if art == 'p':
            k = max(1, round((b - a) / (3., 6., 99.)[st]))
            for i in range(k):
                p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k
                gp, gq = min(grund(p), oben - 3), min(grund(q), oben - 3)
                for e in (-1, 1):
                    f = [s0(p, e * HB, gp), s0(q, e * HB, gq), s0(q, e * HB, oben), s0(p, e * HB, oben)]
                    N.flaeche(f if e < 0 else f[::-1], 'mauer')
            continue
        m, w = (a + b) / 2, b - a
        h = min(w / 2, 5.6)
        z0 = kaempfer - h
        for e in (-1, 1):  # Zwickel über dem Bogen
            for i in range(n):
                t, u = math.pi * i / n, math.pi * (i + 1) / n
                p, q = (m - w / 2 * math.cos(t), z0 + h * math.sin(t)), (m - w / 2 * math.cos(u), z0 + h * math.sin(u))
                f = [s0(p[0], e * HB, p[1]), s0(q[0], e * HB, q[1]), s0(q[0], e * HB, oben), s0(p[0], e * HB, oben)]
                N.flaeche(f if e < 0 else f[::-1], 'mauer')
                if st < 2:  # vorstehender Bogenkranz
                    r = 1 + .62 / (w / 2)
                    P_ = lambda t_, k_: (m - w / 2 * k_ * math.cos(t_), z0 + h * k_ * math.sin(t_))
                    x = [P_(t, 1.), P_(u, 1.), P_(u, r), P_(t, r)]
                    f = [s0(c[0], e * (HB + .09), min(c[1], oben)) for c in x]
                    N.flaeche(f if e < 0 else f[::-1], 'quader')
        for i in range(n):  # Leibung
            t, u = math.pi * i / n, math.pi * (i + 1) / n
            p, q = (m - w / 2 * math.cos(t), z0 + h * math.sin(t)), (m - w / 2 * math.cos(u), z0 + h * math.sin(u))
            N.flaeche([s0(p[0], HB, p[1]), s0(q[0], HB, q[1]), s0(q[0], -HB, q[1]), s0(p[0], -HB, p[1])], 'quader')
        for s, e in ((a, 1), (b, -1)):  # Pfeilerseiten im Bogen
            g = min(grund(s), z0 - .5)
            f = [s0(s, HB, g), s0(s, -HB, g), s0(s, -HB, z0), s0(s, HB, z0)]
            N.flaeche(f[::-1] if e > 0 else f, 'quader')
    F = (*(A + U * LA / 2), -V[0], -V[1])  # Blick nach Süden: Längsrichtung = U
    Q = lambda a, b, v0, v1, z, z_, mat, ohne='': quaderz(N, F, a - LA / 2, b - LA / 2, v0, v1, z - NULL, z_ - NULL, mat, ohne)
    Q(-2.2, LA + 2.2, -HB - .22, HB + .22, oben, DECK - .02, 'quader', '')
    N.flaeche([s0(-2.2, -1.4, DECK + .06), s0(LA + 2.2, -1.4, DECK + .06), s0(LA + 2.2, 1.4, DECK + .06), s0(-2.2, 1.4, DECK + .06)], 'belag')
    for e in (-1, 1):
        luecke = [(28.4, 32.4)] if e > 0 else [(28.4, 32.4)]
        for a, b in ((-2.2, luecke[0][0]), (luecke[0][1], LA + 2.2)):
            v0, v1 = sorted((e * 1.42, e * 1.72))
            Q(a, b, v0, v1, DECK - .1, DECK + .80, 'quader', 'u')
            if st < 2:
                k = max(1, round((b - a) / 2.35))
                for i in range(k + 1):
                    s = a + (b - a) * i / k
                    w0, w1 = sorted((e * 1.36, e * 1.86))
                    Q(s - .24, s + .24, w0, w1, DECK - .1, DECK + .98, 'quader', 'uo' if st == 0 else 'u')
                    if st == 0:  # runde Köpfe
                        r = [(s - .24, .98), (s - .17, 1.09), (s, 1.14), (s + .17, 1.09), (s + .24, .98)]
                        for (p, z), (q, z_) in zip(r, r[1:]):
                            N.flaeche([s0(p, w1 * -1, DECK + z), s0(q, w1 * -1, DECK + z_), s0(q, w0 * -1, DECK + z_), s0(p, w0 * -1, DECK + z)], 'quader')
                        for v in (w0, w1):
                            f = [s0(p, -v, DECK + z) for p, z in r]
                            N.flaeche(f if v == w0 else f[::-1], 'quader')
        # runde Kanzel in der Mitte
        k = (12, 8, 6)[st]
        c = A + U * 30.4 + V * e * 1.4
        P = lambda t, r, z: (c[0] + (U[0] * math.cos(t) + V[0] * e * math.sin(t)) * r, c[1] + (U[1] * math.cos(t) + V[1] * e * math.sin(t)) * r, z - NULL)
        fuss = min(grund(30.4), 276.)
        for i in range(k):
            t, u = math.pi * i / k, math.pi * (i + 1) / k
            for r, z, z_, mat, s in ((2.0, fuss, oben, 'mauer', 1), (2.25, oben, DECK + .85, 'quader', 1), (1.9, DECK, DECK + .85, 'quader', -1)):
                f = [P(t, r, z), P(u, r, z), P(u, r, z_), P(t, r, z_)]
                N.flaeche(f if s * e > 0 else f[::-1], mat)
            f = [P(t, 2.25, DECK + .85), P(u, 2.25, DECK + .85), P(u, 1.9, DECK + .85), P(t, 1.9, DECK + .85)]
            N.flaeche(f if e > 0 else f[::-1], 'quader')
            f = [P(t, 2.0, oben), P(u, 2.0, oben), P(u, 2.25, oben), P(t, 2.25, oben)]
            N.flaeche(f if e > 0 else f[::-1], 'quader')
            f = [P(t, 1.95, DECK + .05), P(u, 1.95, DECK + .05), (*c, DECK + .05 - NULL)]
            N.flaeche(f if e > 0 else f[::-1], 'belag')


def gelaender(N, pfad, st, h=1.05):
    """Eisengeländer an den Aussichten: pfad = [(x, y, z über dem Meer)]"""
    for a, b in zip(pfad, pfad[1:]):
        L = math.dist(a[:2], b[:2])
        n = max(1, round(L / (1.5, 3.)[min(st, 1)]))
        w = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        for i in range(n):
            t = i / n
            x, y, z = (a[k] + (b[k] - a[k]) * t for k in range(3))
            N.quader(x - .03, y - .03, z - NULL - .3, x + .03, y + .03, z - NULL + h, 'eisen', 'u')
        for q in (h, h * .52):
            m = [(a[k] + b[k]) / 2 for k in range(3)]
            N.quader(m[0] - L / 2, m[1] - .025, m[2] - NULL + q - .025, m[0] + L / 2, m[1] + .025, m[2] - NULL + q + .025, 'eisen', '', dreh=w)


def pfad(N, G, k, st):
    """Der Steig über die Felsen als Band aus Sand und Schotter, steile Stücke als Steinstufen; Geländer, wo es daneben abfällt"""
    schritt = (1.5, 3., 6.)[st]
    P = []
    for a, b in zip(G.steig, G.steig[1:]):
        if a[2] == b[2] == DECK:
            P.append(None)
            continue
        n = max(1, round(math.dist(a[:2], b[:2]) / schritt))
        P += [tuple(a[q] + (b[q] - a[q]) * i / n for q in range(3)) for i in range(n)] + [b]
    drin = lambda p: k[0] + 1 <= p[0] < k[1] - 1 and k[2] < p[1] < k[3]
    zaun = {1: [], -1: []}
    for i, (a, b) in enumerate(zip(P, P[1:])):
        if a is None or b is None or a[:2] == b[:2] or not drin(a):
            for l in zaun.values():
                l.append(None)
            continue
        richtung = lambda j: np.array(b[:2]) - np.array(a[:2])
        d = richtung(i)
        q = np.array((-d[1], d[0])) / np.hypot(*d)
        f = lambda p, t, z: (p[0] + q[0] * t, p[1] + q[1] * t, p[2] - NULL + z)
        steil = (b[2] - a[2]) / np.hypot(*d)

        def wangen(m, o, t, z, stoff):  # Seiten bis in den Fels
            for e in (t, -t):
                x = [f(m, e, z - .5), f(o, e, z - .5), f(o, e, z), f(m, e, z)]
                N.flaeche(x[::-1] if e > 0 else x, stoff)
        if abs(steil) > .15 and st < 2:  # Stufen
            n = max(1, round(abs(b[2] - a[2]) / (.19, .45)[st]))
            for j in range(n):
                m, o = [tuple(a[c] + (b[c] - a[c]) * t for c in range(3)) for t in (j / n, (j + 1) / n)]
                hoch = max(m[2], o[2])
                m, o = (*m[:2], hoch), (*o[:2], hoch)
                N.flaeche([f(m, -.85, .05), f(o, -.85, .05), f(o, .85, .05), f(m, .85, .05)], 'quader')
                wangen(m, o, .85, .05, 'quader')
                u = abs(b[2] - a[2]) / n
                v = m if steil > 0 else o
                x = [f(v, -.85, .05 - u), f(v, .85, .05 - u), f(v, .85, .05), f(v, -.85, .05)]
                N.flaeche(x[::-1] if steil > 0 else x, 'quader')
        else:
            g = tuple(a[c] - (b[c] - a[c]) * .35 / np.hypot(*d) for c in range(3))  # etwas zurück, sonst klafft die Außenkante am Knick
            N.flaeche([f(g, -.95, .06), f(b, -.95, .06), f(b, .95, .06), f(g, .95, .06)], 'pfad')
            wangen(g, b, .95, .06, 'quader')
        for e, l in zaun.items():
            z = lambda p: float(G.bei(G.D, p[0] + q[0] * e * 3.6, p[1] + q[1] * e * 3.6))
            tief = a[2] - z(a) > 1.6 or b[2] - z(b) > 1.6
            l += [f(a, e * 1.25, 0.), f(b, e * 1.25, 0.)] if tief else [None]
    if st == 0:
        for l in zaun.values():
            for a, b in zip(l, l[1:]):
                if a and b and math.dist(a, b) > .5:
                    N.quader(a[0] - .03, a[1] - .03, a[2] - .3, a[0] + .03, a[1] + .03, a[2] + 1.05, 'eisen', 'u')
                    w = np.array((b[0] - a[0], b[1] - a[1]))
                    w = np.array((-w[1], w[0])) / np.hypot(*w) * .025
                    for h in (1.05, .55):
                        for e in (1, -1):
                            x = [(a[0] + w[0] * e, a[1] + w[1] * e, a[2] + h - .05), (b[0] + w[0] * e, b[1] + w[1] * e, b[2] + h - .05), (b[0] + w[0] * e, b[1] + w[1] * e, b[2] + h), (a[0] + w[0] * e, a[1] + w[1] * e, a[2] + h)]
                            N.flaeche(x[::-1] if e > 0 else x, 'eisen')
                        N.flaeche([(a[0] - w[0], a[1] - w[1], a[2] + h), (b[0] - w[0], b[1] - w[1], b[2] + h), (b[0] + w[0], b[1] + w[1], b[2] + h), (a[0] + w[0], a[1] + w[1], a[2] + h)][::1], 'eisen')


# ---------- Stoffe ----------
def stoffe(M):
    def mehr(k, c):
        dunkel = k.spanne(k.rauschen(.09, 5, .65, versatz=27.), .44, .70, 0, .62, weich=True)
        ocker = k.spanne(k.rauschen(.13, 4, .6, versatz=33.), .50, .72, 0, .60, weich=True)
        return k.mix(ocker, k.mix(dunkel, c, (.15, .143, .125)), (.44, .33, .18))
    S = dict(schmutz=.30, var=.10, kante=0., dreck=(.10, .095, .08), patina=0.)
    M.foto('fels', 'elbsandstein', 7., hell=.255, farbe=(1.13, 1., .76), rau=.95, moos=.10, streifen=.65, dichte=.6, mehr=mehr, **S)
    M.foto('decke', 'forest_leaves_02', 2.6, einfarbig=True, hell=.15, farbe=(1.14, 1., .56), rau=.97, moos=.45, streifen=0., dichte=.3, streu=True, **S)
    M.foto('pfad', 'Gravel022', 2.2, einfarbig=True, hell=.27, farbe=(1.14, 1., .78), rau=.97, streifen=0., dichte=.3, streu=True, **{**S, 'schmutz': .1})
    M.foto('mauer', 'sandstone_blocks_08', 3.2, einfarbig=True, hell=.33, farbe=(1.14, 1., .76), streifen=.45, dichte=.5, **S)
    M.foto('quader', 'old_sandstone_02', 2.4, einfarbig=True, hell=.36, farbe=(1.12, 1., .78), streifen=.45, dichte=.4, **{**S, 'schmutz': .45})
    M.foto('belag', 'Concrete034', 3., einfarbig=True, hell=.33, farbe=(1.04, 1., .92), streifen=0., dichte=.3, streu=True, **{**S, 'schmutz': 0.})
    M.farbton('eisen', (.05, .052, .055), rau=.6, schmutz=.1, var=0., streifen=0., kante=0., dichte=.2)


TEILE = {'bruecke': (-62., 53., -56., 53.), 'neurathen': (51., 198., -80., 72.), 'wehltuerme': (-62., 62., 51., 146.), 'aussicht': (-112., -60., -62., 74.)}
ZIEL = {'bruecke': (27000, 5200, 1500), 'neurathen': (33000, 7200, 1800), 'wehltuerme': (32000, 7200, 1800), 'aussicht': (18000, 4600, 1200)}


def umrisse(M_, k):
    """Umrisse der Felsen im Kasten auf 3-m-Raster, für die Sperrfläche der Welt"""
    x0, x1, y0, y1 = k
    g = 3.
    nx, ny = int((x1 - x0) / g), int((y1 - y0) / g)
    z = np.array([[M_[int(y0 + j * g) + 300:int(y0 + j * g) + 303, int(x0 + i * g) + 300:int(x0 + i * g) + 303].any() for i in range(nx)] for j in range(ny)])
    kanten = {}
    for j, i in zip(*np.where(z)):
        for (a, b), (c, d), frei in (((i, j), (i + 1, j), j == 0 or not z[j - 1, i]), ((i + 1, j), (i + 1, j + 1), i == nx - 1 or not z[j, i + 1]), ((i + 1, j + 1), (i, j + 1), j == ny - 1 or not z[j + 1, i]), ((i, j + 1), (i, j), i == 0 or not z[j, i - 1])):
            if frei:
                kanten.setdefault((a, b), []).append((c, d))
    aus = []
    while kanten:
        p = start = next(iter(kanten))
        r = []
        while p in kanten:
            r.append(p)
            q = kanten[p].pop()
            if not kanten[p]:
                del kanten[p]
            p = q
        fl = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) / 2
        if fl < 4:  # Löcher und Kleines
            continue
        # vereinfachen: Punkte weglassen, solange die Kante höchstens 1 Feld daneben liegt
        s = [r[0]]
        i = 0
        while i < len(r) - 1:
            j = min(len(r) - 1, i + 24)
            while j > i + 1:
                a, b = np.array(r[i], float), np.array(r[j], float)
                d = b - a
                l = np.hypot(*d) or 1.
                if max(abs(d[0] * (q[1] - a[1]) - d[1] * (q[0] - a[0])) / l for q in r[i + 1:j]) <= 1.01:
                    break
                j -= 1
            s.append(r[j])
            i = j
        if len(s) > 2:  # eine schmale Zeile kann auf zwei Punkte zusammenfallen, das ist keine Fläche
            aus.append([(x0 + a * g, y0 + b * g) for a, b in s])
    return aus


def talboden(G, w):
    """Baugrund: Gitter aus 33-m-Feldern mit der Höhe des Talbodens, dazu Felder entlang des Wegs von Osten"""
    g, aus = G.g, []
    H_ = np.array(g['h']).reshape(g['ny'], g['nx'])
    X, Y, Z = g['x0'], g['y0'], g['z']
    for j in range(g['ny'] - 1):
        for i in range(g['nx'] - 1):
            r = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            aus.append(dict(ring=[w(X + Z * a, Y + Z * b) for a, b in r], hoehe=[round(float(H_[b, a]), 1) for a, b in r], rand=2., saum=34.))
    P = [[float(q) for q in np.array(z.split())[[2, 4, 6, 12]]] + [float(z.split()[0])] for z in G.zeilen]
    P = [p for p in P if p[0] > X + Z * (g['nx'] - 1) - 8]
    st = P[::12] + [P[-1]]
    for a, b in zip(st, st[1:]):
        d = np.array((b[0] - a[0], b[1] - a[1]))
        l = np.hypot(*d) or 1.
        q = np.array((-d[1], d[0])) / l * 20.
        z = [p[2] + (p[3] - p[2]) * max(0., 1 - p[4] / 260.) for p in (a, b)]
        aus.append(dict(ring=[w(a[0] - q[0], a[1] - q[1]), w(b[0] - q[0], b[1] - q[1]), w(b[0] + q[0], b[1] + q[1]), w(a[0] + q[0], a[1] + q[1])], hoehe=[round(z[0], 1), round(z[1], 1), round(z[1], 1), round(z[0], 1)], rand=2., saum=48.))
    return aus


def bau(lib, aus, teil, kennung, name, **mehr):
    M = MalA(kennung, lib, aus, glatt=28., name=name, gross=2.4, atlas=(2048, 1024, 512))
    M.winkel = 60.
    stoffe(M)
    G = Gelaende(lib)
    G.zeilen = [z for z in open(os.path.join(daten(lib), 'ba_weg.txt'))]
    k = TEILE[teil]
    ort = ((k[0] + k[1]) / 2, (k[2] + k[3]) / 2)
    ur = felskoerper(M, G, k)
    M.material(ur, STOFF)
    netze = []
    for st in (0, 1, 2):
        ob = M.dezimiere(ur, ZIEL[teil][st], 'st%d' % st)
        N = [zu_netz(M, G, ob, '%s%d' % (teil, st))]
        extra = M.netz('bau%d' % st)
        if teil == 'bruecke':
            bruecke_netz(extra, G, st)
        if teil == 'aussicht' and st < 2:
            z = G.steig[-1][2]
            gelaender(extra, [(-86., 13., z), (-81., 8., z), (-75., 8.5, z), (-72.5, 14., z)], st)
        if teil in ('bruecke', 'neurathen', 'aussicht'):
            pfad(extra, G, {'bruecke': (-62., 52., -56., 53.), 'neurathen': (50., 198., -80., 72.), 'aussicht': (-112., -60., -62., 74.)}[teil], st)
        if extra.f:
            N.append(extra)
        netze.append((N, extra))
        for n in N:
            n.v[:] = [(p[0] - ort[0], p[1] - ort[1], p[2]) for p in n.v]
    import bpy
    for v in ur.data.vertices:
        v.co.x -= ort[0]
        v.co.y -= ort[1]
    ur.data.update()
    for st, (N, extra) in enumerate(netze):
        M.stufe(st, N, quelle=[ur] + ([M.objekt([netze[0][1]], 'bauurbild')] if netze[0][1].f else []), kaefig=(.45, 1.1, 2.6)[st])
    w = welt(*ORT, 0.)
    lon, lat = w(*ort)
    M.fertig(lat, lon, sicht=4000, ao=.9, hoehe=NULL, weg=[[w(*p) for p in r] for r in umrisse(G.M, k)], quelle_daten='Geländemodell DGM1: GeoSN, dl-de/by-2-0', **{a: (b(G, w) if callable(b) else b) for a, b in mehr.items()})


def bruecke(lib, aus):
    bau(lib, aus, 'bruecke', 'bastei-bruecke', 'Basteibrücke', wikidata='Q316012', deckt=['bastei', 'basteibruecke'], eben=talboden,
        bahn=lambda G, w: {'linie': [[*w(p[0], p[1]), round(p[2] + .05, 2)] for p in G.steig], 'breite': 2.2, 'anlauf': 22.})


def neurathen(lib, aus):
    bau(lib, aus, 'neurathen', 'bastei-neurathen', 'Felsenburg Neurathen')


def wehltuerme(lib, aus):
    bau(lib, aus, 'wehltuerme', 'bastei-wehltuerme', 'Ferdinandstein und Wehltürme')


def aussicht(lib, aus):
    bau(lib, aus, 'aussicht', 'bastei-aussicht', 'Basteiaussicht')


ALLE = {'bruecke': bruecke, 'neurathen': neurathen, 'wehltuerme': wehltuerme, 'aussicht': aussicht}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
