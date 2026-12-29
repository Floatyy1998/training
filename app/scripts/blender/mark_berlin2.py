# Wahrzeichen Berlin, zweiter Teil: fernsehturm, siegessaeule, dom, reichstag. Grundrisse und Höhen aus der Karte (OpenStreetMap), Aufbau nach Fotos. z oben, Meter, Boden z 0.
# Aufruf: blender -b --factory-startup -P mark_berlin2.py -- <Texturensammlung> <Ausgabeordner> [fernsehturm,siegessaeule,dom,reichstag]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, R, argumente  # noqa: E402
from mark_bau import Figuren, balustrade, docken, eckig, front, gebaelk, giebelfeld, halbkugel, kuppel, saeule, welt  # noqa: E402
from typ_kirchen import UNTEN, Bau, kreis, rund, tuer  # noqa: E402


def kreisring(r, n, m=(0., 0.), w0=0.):
    return [(m[0] + r * math.cos(w0 + 2 * math.pi * i / n), m[1] + r * math.sin(w0 + 2 * math.pi * i / n)) for i in range(n)]


def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---------- Fernsehturm: Betonschaft, Kugel aus Edelstahlpyramiden mit zwei Fensterbändern, rot-weiße Antenne ----------
def turmform(M, name, st):
    B = Bau(M, name, st)
    N, n = B.N, (40, 20, 10)[st]
    schaft = [(16., UNTEN), (15.2, .6), (11.6, 3.2), (9.4, 6.4), (7.9, 11.), (6.95, 18.), (6.5, 30.), (6.0, 70.), (5.5, 115.), (5.0, 160.), (4.6, 188.), (4.6, 191.), (5.6, 192.2), (5.6, 193.2), (5.0, 193.6), (5.0, 194.4), (6.0, 195.2), (6.0, 196.0), (5.2, 196.6)]
    N.dreh(schaft if st == 0 else schaft[::2] if st == 1 else [schaft[0], schaft[3], schaft[5], (4.6, 196.)], 'beton', n=n, zu=False)
    ZK, RK = 212., 16.
    # Kugel: Felder aus vierseitigen Pyramiden, dazwischen die Bänder von Aussicht und Café
    baender = ((-9.4, -6.2), (-4.6, -1.6))
    ring = lambda h: math.sqrt(max(0., RK * RK - h * h))
    hs = [-15.2, -13.6, -11.6, -9.4, -6.2, -4.6, -1.6, 1.4, 4.4, 7.2, 9.8, 12., 13.8, 15.1]
    if st == 2:
        N.dreh([(4.6, ZK - 15.4)] + [(ring(h), ZK + h) for h in (-11.6, -9.4)], 'stahl', n=12, zu=False)
        N.dreh([(ring(h), ZK + h) for h in (-9.4, -1.6)], 'glas', n=12, zu=False)
        N.dreh([(ring(h), ZK + h) for h in (-1.6, 4.4, 9.8, 13.8)] + [(3.4, ZK + 15.6)], 'stahl', n=12, zu=False)
    else:
        N.dreh([(4.6, ZK - 16.6), (ring(hs[0]) + .1, ZK + hs[0])], 'stahl', n=n, zu=False)
        for h0, h1 in zip(hs, hs[1:]):
            r0, r1 = ring(h0), ring(h1)
            if (h0, h1) in baender:
                N.dreh([(r0 + .25, ZK + h0), (r0 + .25, ZK + h0 + .3), (r0 - .35, ZK + h0 + .3)], 'stahl', n=n, zu=False)
                N.dreh([(r0 - .35, ZK + h0 + .3), (r1 - .35, ZK + h1 - .3)], 'glas', n=n, zu=False)
                N.dreh([(r1 - .35, ZK + h1 - .3), (r1 + .25, ZK + h1 - .3), (r1 + .25, ZK + h1)], 'stahl', n=n, zu=False)
                if st == 0:
                    for i in range(60):  # Fensterpfosten
                        w = 2 * math.pi * i / 60
                        c, s = math.cos(w), math.sin(w)
                        P = lambda r, q, h: (c * r - s * q, s * r + c * q, ZK + h)
                        N.flaeche([P(r0 - .28, -.06, h0 + .3), P(r0 - .28, .06, h0 + .3), P(r1 - .28, .06, h1 - .3), P(r1 - .28, -.06, h1 - .3)], 'stahl')
                continue
            m = max(10, min(40, round(2 * math.pi * (r0 + r1) / 2 / 2.6)))
            if st == 1:
                N.dreh([(r0, ZK + h0), (r1, ZK + h1)], 'stahl', n=n, zu=False)
                continue
            hm = (h0 + h1) / 2
            rm = ring(hm) + .42
            for i in range(m):
                w0, w1 = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m
                q = [(math.cos(w) * r, math.sin(w) * r, ZK + h) for w, r, h in ((w0, r0, h0), (w1, r0, h0), (w1, r1, h1), (w0, r1, h1))]
                s = (math.cos((w0 + w1) / 2) * rm, math.sin((w0 + w1) / 2) * rm, ZK + hm)
                for j in range(4):
                    N.flaeche([q[j], q[(j + 1) % 4], s], 'stahl')
        N.dreh([(ring(hs[-1]), ZK + hs[-1]), (3.4, ZK + 15.8)], 'stahl', n=n, zu=False)
    # oberer Schaft mit Plattformen, dann die Antenne in rot-weißen Feldern
    k = (18, 10, 6)[st]
    N.dreh([(3.4, ZK + 15.4), (3.2, 248.)], 'technik' if st == 2 else 'beton', n=k, zu=False)
    if st < 2:  # drei Geschosse Technik hinter Stäben, dazwischen Ringe, oben der Kragen
        for z in (228.6, 234.4, 240.2):
            N.dreh([(3.2, z - .2), (6.0, z), (6.0, z + .45), (3.2, z + .5)], 'technik', n=k, zu=False)
            r = kreisring(5.6, k)
            for i in range(k):
                a, b = r[i], r[(i + 1) % k]
                L = math.dist(a, b)
                P = B.lage(a, b)
                N.flaeche([P(0, z + .45), P(L, z + .45), P(L, z + 5.6), P(0, z + 5.6)], 'gitter', uv=[(i * L / 5, 0), ((i + 1) * L / 5, 0), ((i + 1) * L / 5, 1), (i * L / 5, 1)])
            N.dreh([(3.9, z + .4), (3.9, z + 5.6)], 'technik', n=k, zu=False)
        N.dreh([(3.2, 245.6), (6.2, 246.0), (6.2, 246.9), (4.4, 247.3), (4.4, 249.6), (1.9, 250.2)], 'weiss', n=k, zu=False)
    else:
        N.dreh([(5.4, 228.6), (5.4, 246.), (1.9, 250.)], 'technik', n=k, zu=False)
    grenzen = [248.] + [248. + 120. * i / 13 for i in range(1, 14)]
    rad = lambda z: 1.9 if z < 281 else 1.3 if z < 314 else .85 if z < 341 else .42
    for i, (z0, z1) in enumerate(zip(grenzen, grenzen[1:])):
        r = rad(z0 + 1)
        N.dreh([(r, z0), (r, z1 + (0 if i < 12 else .0))] + ([(0, z1)] if i == 12 or rad(z1 + 1) < r else []), 'weiss' if i % 2 else 'rot', n=max(5, k - 6), zu=False)
        if st == 0 and i < 10:  # Antennenfelder
            for j in range(4):
                w = math.pi / 2 * j + .4
                c, s = math.cos(w), math.sin(w)
                N.quader(c * (r + .35) - .22, s * (r + .35) - .22, z0 + .8, c * (r + .35) + .22, s * (r + .35) + .22, z1 - .8, 'weiss' if i % 2 else 'rot')
    return N


def fernsehturm(lib, aus):
    LAT, LON = 52.52082, 13.409421
    M = Mal('fernsehturm-berlin', lib, aus, name='Berliner Fernsehturm', gross=2.6, atlas=(2048, 1024, 512), orm=True)
    M.foto('beton', 'Concrete034', 4.0, einfarbig=True, streu=True, hell=.40, farbe=(1.06, 1., .90), schmutz=.35, var=.08, streifen=.5, kante=0, dreck=(.17, .155, .13))
    M.farbton('stahl', (.40, .415, .43), rau=.34, schmutz=.2, var=.06, streifen=.15, kante=0, glanz=1.)
    M.farbton('glas', (.03, .04, .05), rau=.1, glanz=1., schmutz=.1, kante=0)
    M.farbton('rot', (.42, .045, .035), rau=.6, schmutz=.2, var=.05, kante=0)
    M.farbton('weiss', (.66, .66, .63), rau=.6, schmutz=.25, var=.05, kante=0)
    M.farbton('technik', (.24, .25, .26), rau=.6, schmutz=.4, var=.2, streifen=.4, kante=0)
    M.foto('gitter', 'PaintedMetal012', 1., einfarbig=True, hell=.28, farbe=(1., 1., 1.), kante=0, gitter=(3, .19, .035, .05))
    for st in (0, 1, 2):
        M.stufe(st, turmform(M, 'turm%d' % st, st), kaefig=(.1, .4, 1.5)[st])
    w = welt(LAT, LON, 0.)
    M.fertig(LAT, LON, 0., wikidata='Q151356', name_lokal='Berliner Fernsehturm', deckt=['fernsehturm-berlin'], sicht=9000, ao=.5, grund=[w(*p) for p in kreisring(15.5, 16)])


# ---------- Siegessäule: Sockel aus rotem Granit mit Bronzereliefs, runde Säulenhalle, kannelierter Schaft mit vergoldeten Kanonenrohren, Viktoria ----------
def saeulenform(M, name, st):
    B = Bau(M, name, st, sockel='granit', hoch=.9)
    N = B.N
    n = (48, 28, 14)[st]
    for r, z in ((13.6, .18), (13.1, .36), (12.6, .54)) if st < 2 else ((13.6, .5),):
        N.dreh([(r, UNTEN), (r, z), (0 if st == 2 else r - .55, z)], 'stufe', n=n, zu=False)
    N.dreh([(0.01, .54), (12.1, .54)][::-1], 'stufe', n=n, zu=False)
    q = rechteck(-9.4, -9.4, 9.4, 9.4)
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        L = 18.8
        B.wand(a, b, 7.1, 'granit', [tuer(L / 2, 1.8, 2.6, bogen='recht', gewaende='granit', rahmen=.35, tief=.6, z=.56)] if i == 2 else [], ecke=0., lai='granit')
        if st < 2:
            for z0, z1, v in ((.9, 1.6, .28), (6.1, 6.5, .22), (6.5, 7.1, .5)):
                B.kasten(a, b, -v, L + v, z0, z1, 0., v, 'granit', ohne='', fase=.05)
            if i != 2:  # Bronzerelief mit Figuren
                B.kasten(a, b, 3.2, L - 3.2, 2.5, 5.3, 0., .16, 'bronze')
                if st == 0:
                    for j in range(16):
                        u = 3.75 + (L - 7.5) * j / 15
                        h = 1.7 + .5 * math.sin(j * 2.3)
                        B.kasten(a, b, u - .24, u + .24, 2.65, 2.65 + h, .16, .34, 'bronze', ohne='u')
                        B.kasten(a, b, u - .13, u + .13, 2.65 + h, 2.95 + h, .16, .32, 'bronze', ohne='u')
    N.flaeche([(x, y, 7.12) for x, y in rechteck(-9.9, -9.9, 9.9, 9.9)], 'granit')
    # runde Halle
    for r, z in ((8.9, 7.45), (8.4, 7.8)) if st < 2 else ((8.6, 7.8),):
        N.dreh([(r, 7.1), (r, z), (r - .7, z)], 'granit', n=n, zu=False)
    N.dreh([(5.5, 7.8), (5.5, 13.4)], 'mosaik', n=n, zu=False)
    for i in range(16):
        w = 2 * math.pi * (i + .5) / 16
        saeule(B, 7.5 * math.cos(w), 7.5 * math.sin(w), 7.8, 5.2, .46, 'saeule', 'dorisch')
    N.dreh([(5.5, 13.0), (6.9, 13.0)][::-1], 'granit', n=n, zu=False)
    N.dreh([(6.9, 13.0), (8.1, 13.0), (8.1, 13.7), (8.0, 13.75), (8.0, 14.5), (8.75, 14.9), (8.75, 15.3)] if st == 0 else [(6.9, 13.0), (8.1, 13.0), (8.0, 14.5), (8.75, 15.), (8.75, 15.3)], 'granit', n=n, zu=False)
    N.dreh([(8.75, 15.3), (4.3, 16.1)], 'blech', n=n, zu=False)
    # Schaft in vier Trommeln, zwischen den Kanneluren je zwanzig vergoldete Rohre
    z, r = 16.1, 3.95
    N.dreh([(4.4, z - .1), (4.4, z + .6), (4.0, z + 1.1)], 'sandstein', n=n, zu=False)
    trommeln = ((17.2, 23.6, 3.75), (24.6, 31.0, 3.5), (32.0, 38.4, 3.28), (39.4, 45.4, 3.1))
    for z0, z1, r in trommeln:
        if st == 0:  # Schaft mit zwanzig Kanneluren
            for i in range(20):
                w0, dw = 2 * math.pi * (i + .5) / 20, 2 * math.pi / 20
                pk = [(r, w0), (r * .985, w0 + dw * .14), (r * .925, w0 + dw * .3), (r * .91, w0 + dw * .5), (r * .925, w0 + dw * .7), (r * .985, w0 + dw * .86), (r, w0 + dw)]
                for (ra, wa), (rb, wb) in zip(pk, pk[1:]):
                    N.flaeche([(ra * math.cos(wa), ra * math.sin(wa), z0 - 1.), (rb * math.cos(wb), rb * math.sin(wb), z0 - 1.), (rb * .97 * math.cos(wb), rb * .97 * math.sin(wb), z1), (ra * .97 * math.cos(wa), ra * .97 * math.sin(wa), z1)], 'sandstein')
        else:
            N.dreh([(r, z0 - 1.0), (r * .97, z1)], 'sandstein', n=(40, 20, 10)[st], zu=False)
        if st < 2:
            N.dreh([(r, z1 - .1), (r + .3, z1 + .1), (r + .3, z1 + .35), (r * .95, z1 + .5)], 'sandstein', n=n, zu=False)
        m = (20, 20, 0)[st]
        for i in range(m):
            w = 2 * math.pi * i / m
            c, s = math.cos(w) * (r + .1), math.sin(w) * (r + .1)
            pr = [(.22, z0 - .3), (.24, z0 + .2), (.18, z0 + .9), (.15, z0 + 2.2), (.2, z0 + 2.4), (.17, z0 + 2.6), (0, z0 + 2.6)] if st == 0 else [(.24, z0 - .2), (.16, z0 + 2.6)]
            N.dreh(pr, 'gold', n=6 if st == 0 else 4, mitte=(c, s), zu=False)
            if st == 0:  # Kranz zwischen den Rohren
                N.dreh([(0, z0 + .25), (.42, z0 + .5), (.42, z0 + .8), (0, z0 + 1.05)], 'gold', n=6, mitte=(c * 1.03, s * 1.03), zu=False)
        if st == 2:
            N.dreh([(r + .16, z0 - .2), (r + .14, z0 + 2.4)], 'goldband', n=10, zu=False)
    # Kapitell mit Adlern, Plattform, Geländer, Sockel der Viktoria
    N.dreh([(3.0, 45.8), (3.1, 46.6), (4.3, 49.0), (4.3, 49.3)] if st < 2 else [(3.0, 45.8), (4.8, 49.6), (4.8, 50.4), (0, 50.4)], 'sandstein', n=n, zu=False)
    if st == 0:
        for i in range(8):
            w = 2 * math.pi * i / 8
            N.quader(3.75 * math.cos(w) - .35, 3.75 * math.sin(w) - .35, 47.0, 3.75 * math.cos(w) + .35, 3.75 * math.sin(w) + .35, 48.8, 'sandstein', dreh=math.degrees(w), um=(3.75 * math.cos(w), 3.75 * math.sin(w)))
    if st < 2:
        N.dreh([(4.3, 49.2), (4.95, 49.5), (5.0, 50.4), (0, 50.4)], 'sandstein', n=8, zu=False)
        r = kreisring(4.75, 8)
        for i in range(len(r)):
            a, b = r[i], r[(i + 1) % len(r)]
            L = math.dist(a, b)
            P = B.lage(a, b)
            N.flaeche([P(0, 50.4), P(L, 50.4), P(L, 51.8), P(0, 51.8)], 'gitter', uv=[(0, 0), (L, 0), (L, 1.4), (0, 1.4)])
            for z in (50.42, 51.72):
                B.kasten(a, b, 0, L, z, z + .12, -.06, .06, 'gold')
            N.quader(a[0] - .11, a[1] - .11, 50.4, a[0] + .11, a[1] + .11, 52.1, 'gold', ohne='u')
    N.dreh([(2.0, 50.4), (2.0, 51.6), (1.55, 52.0), (1.55, 53.0), (0, 53.1)] if st < 2 else [(1.9, 50.4), (1.5, 53.), (0, 53.)], 'sandstein', n=(20, 12, 7)[st], zu=False)
    return N


def viktoria():
    """Teile der Göttin für netzhaut(): Gewand mit Falten, ausgebreitete Flügel, Lorbeerkranz in der erhobenen Rechten, Feldzeichen in der Linken. Blick nach -y, Füße z 0, 8,3 m mit Kranz"""
    from mark_figur import fluegel
    T = [.10, ('k', (.12, .18, .15), (0, .02, 3.0), 1.22, .55), ('k', (.35, .75, .3), (.05, .1, 2.6), .75, .4), ('k', (0, .02, 2.55), (0, -.03, 3.9), .86, .50), ('k', (0, 0, 3.6), (0, -.05, 4.5), .48, .62), ('e', (0, -.10, 4.55), (.78, .52, .62)), ('k', (0, -.05, 4.9), (0, -.12, 5.45), .26, .22), ('e', (0, -.18, 5.85), (.36, .42, .48)), ('e', (0, -.05, 6.12), (.42, .46, .28))]
    T += [.05] + [('k', (x * 1.35, -.95 + abs(x) * .5, .12), (x * .5, -.42, 2.9), .2, .08) for x in (-.8, -.5, -.18, .2, .52, .82)] + [('k', (x * 1.15, -.78 + abs(x) * .45, 2.5), (x * .6, -.4, 3.9), .13, .06) for x in (-.7, -.35, 0., .35, .7)] + [('k', (x * 1.4, 1.45 - abs(x) * .6, .12), (x * .5, .4, 3.2), .24, .08) for x in (-.7, -.3, .15, .6)]
    T += [.06, ('k', (.62, -.1, 4.85), (1.15, -.45, 5.75), .24, .19), ('k', (1.15, -.45, 5.75), (1.25, -.95, 6.75), .19, .13), ('e', (1.25, -.98, 6.85), (.17, .17, .2))]
    T += [.03] + [('k', (1.25 + .55 * math.cos(w), -1.0, 7.45 + .55 * math.sin(w)), (1.25 + .55 * math.cos(w + .55), -1.0, 7.45 + .55 * math.sin(w + .55)), .12, .12) for w in [math.pi * 2 * i / 12 for i in range(12)]]
    T += [.06, ('k', (-.62, -.1, 4.85), (-1.15, -.35, 4.1), .24, .19), ('k', (-1.15, -.35, 4.1), (-1.2, -1.0, 4.35), .19, .14), .02, ('k', (-1.2, -1.02, .5), (-1.2, -1.02, 7.0), .06, .06), ('e', (-1.2, -1.02, 6.7), (.42, .08, .30)), ('e', (-1.2, -1.02, 7.25), (.5, .12, .28))]
    for s in (1, -1):
        T += [.05, ('k', (s * .3, .42, 4.7), (s * .8, .85, 5.9), .26, .26), ('k', (s * .8, .85, 5.9), (s * 1.75, 1.35, 6.3), .26, .14), ('k', (s * .55, .7, 5.0), (s * 1.3, 1.15, 5.85), .2, .2)]
        for reihe, (n, l, b) in enumerate(((11, 1., .15), (10, .62, .15), (9, .34, .13))):
            T.append(.02)
            for i in range(n):
                u = i / (n - 1)
                ax, ay, az = s * (.45 + 1.3 * u), .55 + .85 * u - .07 * reihe, 4.55 + 1.75 * u ** .7
                g = R(166. - 82. * u)  # innen hängen die Federn, außen stehen sie waagrecht ab
                L = l * (1.6 + 1.5 * u)
                T.append(('e', (ax + s * math.sin(g) * L / 2, ay + .12 * L, az + math.cos(g) * L / 2), (b, .05, L / 2 + .1), ('y', s * math.degrees(g))))
    return T


def siegessaeule(lib, aus):
    LAT, LON, NORD = 52.514511, 13.350111, 353.6
    M = Mal('berlin-victory-column', lib, aus, name='Siegessäule', gross=2.2, atlas=(2048, 1024, 512), orm=True)
    M.foto('granit', 'Granite002B', 2.4, einfarbig=True, hell=.115, farbe=(1.75, .9, .62), schmutz=.35, var=.08, streifen=.3, kante=.006, dreck=(.05, .036, .028), rau=.6)
    M.foto('saeule', 'Granite002B', 1.6, einfarbig=True, hell=.10, farbe=(1.9, .85, .58), schmutz=.25, var=.06, streifen=.2, kante=0, rau=.45)
    M.foto('stufe', 'Rock019', 3., einfarbig=True, hell=.24, farbe=(1.08, 1., .86), schmutz=.4, var=.08, streifen=.1, kante=.01)
    M.foto('sandstein', 'Rock019', 3., einfarbig=True, streu=True, hell=.19, farbe=(1.12, 1., .80), schmutz=.65, var=.18, streifen=.7, kante=.01, dreck=(.045, .042, .036))
    M.farbton('bronze', (.13, .125, .085), rau=.5, schmutz=.6, var=.18, streifen=.6, kante=.004, dichte=1.6)
    M.farbton('blech', (.26, .33, .27), rau=.6, schmutz=.4, var=.15, streifen=.3, kante=0)
    M.farbton('mosaik', (.30, .20, .10), rau=.35, schmutz=.3, var=.35, streifen=.1, kante=0, dichte=1.4)
    M.farbton('gold', (.80, .55, .13), rau=.28, schmutz=.3, var=.06, streifen=.2, kante=0, glanz=1.)
    M.farbton('goldband', (.52, .38, .14), rau=.4, schmutz=.2, var=.1, kante=0)
    M.farbton('holz', (.07, .05, .035), rau=.6)
    M.farbton('laden', (.05, .04, .03), rau=.7)
    M.foto('gitter', 'PaintedMetal012', 1., einfarbig=True, hell=.42, farbe=(1.35, .95, .28), kante=0, gitter=(2, .28, .04, 0.))
    M.winkel = 55.
    probe = getattr(M, 'probe', False)
    if not probe:
        from mark_figur import figur, netzhaut
        v = figur(*netzhaut(viktoria(), .05), name='viktoria')
        v.data.transform(__import__('mathutils').Matrix.Rotation(R(-90.), 4, 'Z') @ __import__('mathutils').Matrix.Translation((0, 0, 53.0)) @ __import__('mathutils').Matrix.Scale(1.62, 4))
        M.material(v, 'gold')
    bau = [saeulenform(M, 'saeule%d' % st, st) for st in (0, 1, 2)]
    for st in (0, 1, 2):
        N = M.netz('viktoria%d' % st)
        if not probe:
            N.aus(M.dezimiere(v, (5200, 1100, 160)[st], 'v%d' % st), 'gold')
        M.stufe(st, [bau[st], N], quelle=None if probe else [M.objekt([bau[0]], 'fein'), v], kaefig=(.06, .2, .6)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, wikidata='Q154987', name_lokal='Siegessäule', deckt=['berlin-victory-column'], sicht=5000, grund=[w(*p) for p in kreisring(24.5, 20)])


# ---------- Berliner Dom: Westfront mit Bogenportal und zwei Türmen, Tambour mit Kupferkuppel, Kaiserliches Treppenhaus an der Südseite. +y = Westfront am Lustgarten ----------
def domform(M, name, st):
    B = Bau(M, name, st, sockel='quader', hoch=2.4)
    N, H, X = B.N, 28., 3.25  # X: Mitte der Front
    f = N.flaeche
    platte = lambda x0, y0, x1, y1, z, m='dach': f([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m)
    fen = lambda u, z, b, h: eckig(u, z, b, h, sprosse='rahm')

    def seite(a, b, n, oben=True):  # zwei Geschosse, unten Quader mit kleinen Fenstern, oben Bogenfenster zwischen Wandpfeilern
        front(B, a, b, 0, H - 2.4, 'stein', n, lambda i, u: [fen(u, 3.4, 1.6, 2.6), fen(u, 8.4, 1.6, 2.4), rund(u, 15.4, 2.2, 5.2)], pfeiler=1.35, vor=.4, boden=True, rand=.8)
        L = math.dist(a, b)
        if B.auf:
            B.kasten(a, b, 0, L, 12.4, 13.4, 0., .55, 'stein', fase=.08)
            for i in range(n) if st == 0 else ():  # Verdachung über den Bogenfenstern
                u = .8 + (i + .5) * (L - 1.6) / n
                B.kasten(a, b, u - 1.75, u + 1.75, 22.4, 22.8, 0., .4, 'stein', fase=.06)
    seite((-29., -33.), (36., -33.), 9)
    seite((36., -33.), (36., 17.5), 8)
    seite((-29., 17.5), (-29., 5.6), 2)
    seite((-29., -16.5), (-29., -33.), 3)
    B.wand((-29., 5.6), (-29., -16.5), H - 2.4, 'stein', [rund(u, 18.4, 2.2, 3.) for u in (3.7, 7.4, 11.05, 14.7, 18.4)], z0=15., lai='stein', ecke=0.)
    # Kaiserliches Treppenhaus: zweigeschossiger Vorbau mit Bogenreihe und Brüstung
    q = [(-29., 5.6), (-42.6, 5.6), (-42.6, -16.5), (-29., -16.5)]
    for a, b, n in ((q[0], q[1], 3), (q[1], q[2], 5), (q[2], q[3], 3)):
        front(B, a, b, 0, 14.2, 'stein', n, lambda i, u: [fen(u, 3.2, 1.5, 2.3), rund(u, 7.6, 2.3, 3.4)], pfeiler=.9, vor=.35, boden=True, rand=.6)
        if B.auf:
            B.kasten(a, b, 0, math.dist(a, b), 6.2, 6.8, 0., .4, 'stein', fase=.06)
    gebaelk(B, q, 13.6, 1.6, .6, zu=False, zahn=False)
    balustrade(B, [(-29.2, 5.5), (-42.5, 5.5), (-42.5, -16.4), (-29.2, -16.4)], 15.2, 1.2, zu=False)
    platte(-42.6, -16.5, -29., 5.6, 15.25)
    # Türme der Westfront bis zum Hauptgesims: ein hohes Portal mit Giebel, darüber ein Fenster, an den Ecken Säulen
    for cx in (X - 33.4, X + 33.4):
        x0, x1, y0, y1 = cx - 7.1, cx + 7.1, 17.5, 32.5
        innen = cx > X
        for k, (a, b) in enumerate((((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))):
            L = math.dist(a, b)
            if (k == 3 and innen) or (k == 1 and not innen):  # Seite zur Front hin, nur das vordere Stück liegt frei
                B.wand(a, b, H - 2.4, 'stein', ecke=0.)
                continue
            B.wand(a, b, H - 2.4, 'stein', [eckig(L / 2, 1.2, 3.4, 8.6, 'dunkel', tief=1.5, rahmen=.4), eckig(L / 2, 16.6, 2.2, 4.2, sprosse='rahm', rahmen=.35)] if k in (2, 1, 3) else [fen(L / 2, 16.6, 2., 4.)], lai='stein', ecke=0.)
            if B.auf:
                B.kasten(a, b, 0, L, 12.4, 13.4, 0., .5, 'stein', fase=.08)
                for u in (1.1, 3.7, L - 3.7, L - 1.1):
                    B.kasten(a, b, u - .62, u + .62, 2.4, 25.6, 0., .55, 'saeule', ohne='uo')
                    if st == 0:
                        B.kasten(a, b, u - .85, u + .85, 24.1, 25.6, 0., .8, 'saeule', ohne='o')
                        B.kasten(a, b, u - .85, u + .85, 2.4, 3.6, 0., .8, 'stein', ohne='u', fase=.1)
                if k != 0:
                    giebelfeld(B, *[(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (.5 - 3.6 / L, .5 + 3.6 / L)], 13.4, 2.1, .7)
                    for u in (L / 2 - 2.5, L / 2 + 2.5):
                        p = B.lage(a, b)(u, 0, .75)
                        saeule(B, p[0], p[1], 2.4, 10.1, .42)
                        B.kasten(a, b, u - .8, u + .8, UNTEN, 2.4, 0., 1.4, 'quader', ohne='u')
                    B.kasten(a, b, L / 2 - 3.5, L / 2 + 3.5, 12.4, 13.45, 0., 1.4, 'stein')
                    B.kasten(a, b, L / 2 - 1.8, L / 2 + 1.8, 21.6, 22.1, 0., .5, 'stein', fase=.5)
        # Aufsatz: Sockel mit Rundfenster, Glockenstube mit gebrochenen Ecken und Säulenpaaren, Kuppel
        s = rechteck(cx - 6.8, 18.2, cx + 6.8, 31.8)
        m = (cx, 25.)
        for i in range(4):
            B.wand(s[i], s[(i + 1) % 4], 33.4, 'stein', [kreis(6.8, 29.6, 1.9)] if st == 0 else [], z0=H - .2, lai='stein', ecke=0.)
        gebaelk(B, s, 32.8, .9, .45, zahn=False)
        platte(cx - 6.8, 18.2, cx + 6.8, 31.8, 33.65, 'stein')
        g, c = 6.0, 2.1
        r = [(cx + x, 25. + y) for x, y in ((-g + c, -g), (g - c, -g), (g, -g + c), (g, g - c), (g - c, g), (-g + c, g), (-g, g - c), (-g, -g + c))]
        for i in range(8):
            a, b = r[i], r[(i + 1) % 8]
            L = math.dist(a, b)
            B.wand(a, b, 42.2, 'stein', [rund(L / 2, 35.4, 2.7, 3.4, 'dunkel', gewaende='stein', eisen=None, tief=1., fein=5)] if i % 2 == 0 and st < 2 else [], z0=33.6, lai='stein', ecke=0.)
            if i % 2 == 0 and B.auf:
                for u in (.55, 1.75, L - 1.75, L - .55):
                    p = B.lage(a, b)(u, 0, .45)
                    if st == 0:
                        saeule(B, p[0], p[1], 34.4, 7.6, .4, 'saeule', schlicht=True)
                    else:
                        B.kasten(a, b, u - .4, u + .4, 34.4, 42., 0., .7, 'saeule', ohne='uo')
                B.kasten(a, b, 0, L, 33.6, 34.4, 0., 1.1, 'stein')
        gebaelk(B, r, 42., 1.7, 1.1, zahn=False)
        if B.auf:
            for i in (0, 2, 4, 6):
                a, b = r[i], r[i + 1]
                giebelfeld(B, *[(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (.12, .88)], 43.7, 1.7, .9)
        N.dreh([(6.6, 43.6), (5.9, 43.9), (5.9, 46.4), (6.2, 46.6), (6.2, 47.0), (5.7, 47.1)] if st < 2 else [(6.6, 43.6), (5.9, 47.1)], 'stein', n=(28, 16, 8)[st], mitte=m, zu=False)
        kuppel(B, m, halbkugel(5.7, 47.1, 6.2, .3, 6), 'kupfer', (32, 14, 8), rippen=16 if st == 0 else 0, breit=.28, dick=.12)
        if B.auf:
            N.dreh([(.35, 53.2), (.22, 55.2)], 'kupfer', n=8, mitte=m, zu=False)
            N.dreh([(0, 55.0), (.75, 55.5), (.95, 56.), (.75, 56.6), (.1, 57.), (.05, 58.6), (0, 58.6)], 'gold', n=10, mitte=m, zu=False)
        if st == 0:
            for sx in (-1, 1):
                for sy in (-1, 1):  # Vasen auf den Ecken
                    N.dreh([(.5, 43.6), (.35, 44.4), (.55, 45.2), (.3, 45.9), (.12, 46.6), (0, 46.7)], 'stein', n=8, mitte=(cx + sx * 5.6, 25. + sy * 5.6), zu=False)
    # Zwischenstücke mit Vorhalle und Fenster
    for x0, x1 in ((29.75, 20.), (-13.5, -23.25)):
        front(B, (x0, 31.), (x1, 31.), 0, H - 2.4, 'stein', 1, lambda i, u: [eckig(u, 1.2, 5.6, 9.6, 'dunkel', tief=1.8, rahmen=.4), eckig(u, 16.6, 2.4, 4.2, sprosse='rahm', rahmen=.35)], pfeiler=1.2, vor=.5, boden=True, rand=.8)
        if B.auf:
            a, b = (x0, 31.), (x1, 31.)
            B.kasten(a, b, 0, x0 - x1, 12.4, 13.4, 0., .55, 'stein', fase=.08)
            B.kasten(a, b, (x0 - x1) / 2 - 1.9, (x0 - x1) / 2 + 1.9, 21.6, 22.1, 0., .5, 'stein', fase=.5)
            for u in ((x0 - x1) / 2 - 1., (x0 - x1) / 2 + 1.):
                saeule(B, x0 - u, 30.6, 1.2, 9.6, .42)
    # Mittelbau: hoher Bogen mit Mosaik, zu beiden Seiten Riesensäulen auf Sockeln
    a, b = (X + 16.75, 34.), (X - 16.75, 34.)
    B.wand(a, b, H - 2.4, 'stein', [dict(u=16.75, z=1.2, b=13.3, h=15.4, bogen='rund', fuell=None, gewaende='stein', rahmen=.9, tief=3.4, fein=16)] + [eckig(16.75 + s * 12.7, 17.4, 1.5, 2.8, sprosse='rahm') for s in (-1, 1)], lai='stein', ecke=0.)
    for p, q in (((X + 16.75, 31.), a), (b, (X - 16.75, 31.))):
        B.wand(p, q, H - 2.4, 'stein', ecke=0.)
    B.wand((X + 7.2, 30.7), (X - 7.2, 30.7), 24.2, 'stein', [dict(u=7.2, z=16.8, b=11.4, h=.2, bogen='rund', fuell='mosaik', gewaende='stein', rahmen=.3, tief=.25, fein=14), tuer(7.2, 2.6, 5.4, z=1.25)], lai='stein', ecke=0.)
    for u in (2.9, 11.5):  # Seitentüren mit Rahmen
        B.kasten((X + 7.2, 30.7), (X - 7.2, 30.7), u - 1.15, u + 1.15, 1.22, 6.3, 0., .22, 'stein', ohne='u')
        B.kasten((X + 7.2, 30.7), (X - 7.2, 30.7), u - .8, u + .8, 1.22, 5.9, .2, .26, 'holz', ohne='u')
    f([(X - 7., 30.6, 1.22), (X + 7., 30.6, 1.22), (X + 7., 34.1, 1.22), (X - 7., 34.1, 1.22)], 'stufe')
    if B.auf:
        B.kasten((X + 7.2, 30.7), (X - 7.2, 30.7), 0, 14.4, 14.6, 15.8, 0., .7, 'stein')
        for u in (.9, 4.9, 9.5, 13.5):
            saeule(B, X + 7.2 - u, 31.5, 1.22, 13.4, .5)
    for s in (-1, 1):
        m = X + s * 12.7
        N.quader(m - 4.2, 33.9, UNTEN, m + 4.2, 36.5, 8.6, 'quader', ohne='u')
        if B.auf:
            N.quader(m - 4.45, 33.9, 8.0, m + 4.45, 36.75, 8.75, 'stein')
            N.quader(m - 1.6, 36.4, 2.6, m + 1.6, 36.62, 6.6, 'bronze')
        for dx in (-2.35, 2.35):
            saeule(B, m + dx, 35.2, 8.7, 16.9, 1.0, 'saeule')
        f([(m - 4.4, 33.9, H - 2.75), (m - 4.4, 36.55, H - 2.75), (m + 4.4, 36.55, H - 2.75), (m + 4.4, 33.9, H - 2.75)], 'stein')
    # Hauptgesims um den ganzen Bau, über den Säulen verkröpft
    k = lambda s: [(X + s * 17.1, 34.), (X + s * 17.1, 36.5), (X + s * 8.3, 36.5), (X + s * 8.3, 34.)]
    ring = [(-29., -33.), (36., -33.), (36., 17.5), (X + 40.5, 17.5), (X + 40.5, 32.5), (X + 26.3, 32.5), (X + 26.3, 31.), (X + 17.1, 31.)] + k(1) + k(-1)[::-1] + [(X - 17.1, 31.), (X - 26.3, 31.), (X - 26.3, 32.5), (X - 40.5, 32.5), (X - 40.5, 17.5), (-29., 17.5)]
    gebaelk(B, ring, H - 2.8, 2.8, 1.15)
    for r in ((-29., -33., 36., 17.5), (X - 40.5, 17.5, X + 40.5, 31.), (X + 26.3, 31., X + 40.5, 32.5), (X - 40.5, 31., X - 26.3, 32.5), (X - 17.1, 31., X + 17.1, 34.), (X + 8.3, 34., X + 17.1, 36.5), (X - 17.1, 34., X - 8.3, 36.5)):
        platte(*r, H + .03)
    # Stufen vor der Front
    for i in range((7, 3, 1)[st]):
        n = (7, 3, 1)[st]
        z, v = 1.2 * (n - i) / n, 1.2 + 4. * i / n
        N.quader(X - 41.5 - v * .4, 33., UNTEN, X + 41.5 + v * .4, 36.6 + v, z, 'stufe', ohne='u')
    # Attika über dem Portal mit Schriftfeldern, Nische mit Christus, zwei Aufsätze an den Ecken
    B.wand((X + 15.5, 33.2), (X - 15.5, 33.2), 32.8, 'stein', z0=H, ecke=0.)
    B.kasten((X + 15.5, 33.2), (X - 15.5, 33.2), -.3, 31.3, 32.4, 33.0, -4., .4, 'stein')
    for p, q in (((X + 15.5, 27.), (X + 15.5, 33.2)), ((X - 15.5, 33.2), (X - 15.5, 27.)), ((X - 15.5, 27.), (X + 15.5, 27.))):
        B.wand(p, q, 32.8, 'stein', z0=H, ecke=0.)
    platte(X - 15.5, 27., X + 15.5, 33.2, 32.85)
    if B.auf:
        for s in (-1, 1):
            B.kasten((X + 15.5, 33.2), (X - 15.5, 33.2), 15.5 + s * 7.2 - 3., 15.5 + s * 7.2 + 3., 30.2, 31.7, 0., .12, 'goldschrift')
    a, b = (X + 3.6, 34.), (X - 3.6, 34.)
    B.wand(a, b, 37., 'stein', [rund(3.6, 29.2, 2.8, 4.2, 'dunkel', tief=1.2, eisen=None)], z0=H, lai='stein', ecke=0.)
    for p, q in (((X + 3.6, 31.), a), (b, (X - 3.6, 31.)), ((X - 3.6, 31.), (X + 3.6, 31.))):
        B.wand(p, q, 37., 'stein', z0=H, ecke=0.)
    platte(X - 3.6, 31., X + 3.6, 34., 37.)
    giebelfeld(B, a, b, 36.6, 2.3, .6)
    if B.auf:
        for u in (.7, 6.5):
            B.kasten(a, b, u - .5, u + .5, H, 36.6, 0., .4, 'saeule', ohne='u')
        for dx, h in ((0., 3.6), (-1.7, 2.), (1.7, 2.)):  # Kreuz mit Engeln aus Kupfer
            N.dreh([(1.0, 38.2), (.8, 38.2 + h * .4), (.35, 38.2 + h * .8), (0, 38.2 + h)], 'kupferfigur', n=7, mitte=(X + dx, 32.6), zu=False)
        N.quader(X - .14, 32.5, 41., X + .14, 32.75, 45., 'gold')
        N.quader(X - 1.1, 32.5, 43.2, X + 1.1, 32.75, 43.5, 'gold')
    for s in (-1, 1):
        x = X + s * 13.
        q = rechteck(x - 2.4, 28.6, x + 2.4, 33.6)
        for i in range(4):
            B.wand(q[i], q[(i + 1) % 4], 34.6, 'stein', [rund(math.dist(q[i], q[(i + 1) % 4]) / 2, 29.6, 1.5, 2.6, 'dunkel', eisen=None, tief=.6)] if st == 0 else [], z0=H, lai='stein', ecke=0.)
        gebaelk(B, q, 34., 1., .5, zahn=False)
        N.dreh([(3.2, 35.), (2.6, 35.6), (2.2, 36.6), (1.3, 37.6), (.6, 38.2), (.6, 39.), (0, 39.4)] if st == 0 else [(3.2, 35.), (2.2, 36.6), (0, 39.4)], 'stein', n=(12, 8, 6)[st], mitte=(x, 31.1), zu=False)
        # kleine Kuppeln hinter der Attika
        N.dreh([(1.6, H), (1.6, 30.), (1.75, 30.1)], 'stein', n=(14, 8, 5)[st], mitte=(X + s * 18.6, 28.4), zu=False)
        N.dreh(halbkugel(1.75, 30.1, 1.7, 0., 4), 'kupfer', n=(14, 8, 5)[st], mitte=(X + s * 18.6, 28.4), zu=False)
        if B.auf:
            N.dreh([(0, 31.7), (.32, 32.1), (0, 32.5)], 'gold', n=7, mitte=(X + s * 18.6, 28.4), zu=False)
    # Querarm: erhöhter Block mit Giebeln nach Norden und Süden
    C = (3.5, -5.4)
    for a, b in (((-28.9, 6.), (-28.9, -17.)), ((35.9, -17.), (35.9, 6.))):
        B.wand(a, b, 30.6, 'stein', z0=H, ecke=0.)
        giebelfeld(B, a, b, 30.6, 3.6, .8)
    for y, s in ((6., 1), (-17., -1)):
        p, q = ((35.9, y), (-28.9, y))[::s]
        B.wand(p, q, 30.6, 'stein', z0=H, ecke=0.)
    for s in (-1, 1):
        d = [(-29.9, C[1] + s * 12.6, 30.75), (36.9, C[1] + s * 12.6, 30.75), (36.9, C[1], 34.75), (-29.9, C[1], 34.75)]
        B.dach(d if s < 0 else d[::-1], (0, 1, 2, 3), d=.3)
    # Tambour: Achtel mit Bogenfenstern und Säulen, darüber Gesims, Attika, Figuren und die Kuppel
    n = 16
    N.dreh([(22.4, H), (22.4, 32.6), (22.8, 33.), (22.8, 33.6), (20.2, 33.7)] if st < 2 else [(22.4, H), (22.6, 33.6), (20.2, 33.7)], 'stein', n=(48, 24, 12)[st], mitte=C, zu=False)
    r = kreisring(20.3, n, C, math.pi / n)
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]
        L = math.dist(a, b)
        B.wand(a, b, 43.4, 'stein', [rund(L / 2, 35.6, 2.9, 4.6, 'glas' if i % 2 else 'dunkel', gewaende='stein', rahmen=.35, tief=.7, fein=5)] if st < 2 else [], z0=33.6, lai='stein', ecke=0.)
        w = math.atan2(a[1] - C[1], a[0] - C[0])
        if st == 0:
            saeule(B, C[0] + 20.9 * math.cos(w), C[1] + 20.9 * math.sin(w), 33.7, 9.6, .72, 'saeule', schlicht=True)
        elif st == 1:
            N.dreh([(.75, 33.7), (.7, 43.4)], 'saeule', n=5, mitte=(C[0] + 20.7 * math.cos(w), C[1] + 20.7 * math.sin(w)), zu=False)
    m = (48, 24, 12)[st]
    N.dreh([(20.2, 43.2), (21.3, 43.4), (21.3, 44.2), (21.1, 44.4), (21.1, 45.2), (22.3, 45.9), (22.3, 46.4), (20.6, 46.5)] if st == 0 else [(20.2, 43.2), (21.2, 43.4), (22.3, 46.0), (20.6, 46.5)], 'stein', n=m, mitte=C, zu=False)
    if B.auf:
        balustrade(B, kreisring(21.3, (32, 16)[st], C), 46.45, 1.2, feld=9.)
    N.dreh([(20.4, 46.4), (20.4, 49.), (20.9, 49.3), (20.9, 49.8), (19.4, 50.)] if st < 2 else [(20.4, 46.4), (19.4, 50.)], 'stein', n=m, mitte=C, zu=False)
    p = [(19.4, 50.), (19.25, 52.6), (18.8, 55.4), (17.9, 58.4), (16.6, 61.4), (14.8, 64.4), (12.5, 67.3), (9.8, 70.), (6.6, 72.4), (3.4, 74.)]
    kuppel(B, C, p, 'kupfer', (48, 24, 12), rippen=24, breit=.55, dick=.28)
    for k_, (z, rr, d, s) in enumerate(((60., 17.35, 1.5, 0.), (69.2, 10.75, 1.0, .5))) if B.auf else ():  # Rundgauben
        for i in range(8):
            w = 2 * math.pi * (i + s) / 8 + math.pi / 8
            c, e = math.cos(w), math.sin(w)
            nx = .9 if k_ == 0 else .72
            for r0, r1, v, mt in ((d, d * .72, .55, 'kupfer'), (d * .72, 0, .35, 'glas')):
                kr = [(math.cos(math.pi * j / 6), math.sin(math.pi * j / 6)) for j in range(12)]
                Q = lambda q, h, t: (C[0] + c * (rr + t * nx - h * (1 - nx * nx) ** .5) - e * q, C[1] + e * (rr + t * nx - h * (1 - nx * nx) ** .5) + c * q, z + h * nx + t * (1 - nx * nx) ** .5)
                for j in range(12):
                    (ca, sa), (cb, sb) = kr[j], kr[(j + 1) % 12]
                    if r1:
                        f([Q(r0 * ca, r0 * sa, v), Q(r0 * cb, r0 * sb, v), Q(r1 * cb, r1 * sb, v), Q(r1 * ca, r1 * sa, v)], mt)
                        if st == 0:
                            f([Q(r0 * ca, r0 * sa, -.5), Q(r0 * cb, r0 * sb, -.5), Q(r0 * cb, r0 * sb, v), Q(r0 * ca, r0 * sa, v)], mt)
                    else:
                        f([Q(r0 * ca, r0 * sa, v), Q(r0 * cb, r0 * sb, v), Q(0, 0, v)], mt)
    # Laterne mit vergoldeter Spitze und Kreuz
    k = (16, 8, 6)[st]
    N.dreh([(3.6, 73.8), (3.6, 74.6), (0, 74.7)], 'kupfer', n=k, mitte=C, zu=False)
    N.dreh([(1.5, 74.6), (1.5, 81.)], 'dunkel', n=k, mitte=C, zu=False)
    if B.auf:
        for i in range(8):
            w = 2 * math.pi * (i + .5) / 8
            N.dreh([(.3, 74.6), (.26, 80.8)], 'kupfer', n=6, mitte=(C[0] + 2.7 * math.cos(w), C[1] + 2.7 * math.sin(w)), zu=False)
    N.dreh([(1.6, 80.6), (3.3, 80.8), (3.3, 81.6), (2.6, 81.8)], 'kupfer', n=k, mitte=C, zu=False)
    N.dreh([(2.6, 81.8), (1.9, 83.), (1.1, 85.6), (.7, 88.6), (.5, 91.), (0, 91.2)], 'gold', n=k, mitte=C, zu=False)
    N.dreh([(0, 90.8), (.7, 91.3), (.95, 92.1), (.7, 92.9), (0, 93.3)], 'gold', n=k, mitte=C, zu=False)
    N.quader(C[0] - .16, C[1] - .16, 93., C[0] + .16, C[1] + .16, 98.2, 'gold')
    N.quader(C[0] - 1.5, C[1] - .16, 95.8, C[0] + 1.5, C[1] + .16, 96.15, 'gold')
    # Chor im Osten und zwei Ecktürmchen
    r = [(4. + 8.5 * math.cos(w), -33. + 8.5 * math.sin(w)) for w in [math.pi + math.pi * i / 7 for i in range(8)]]
    for a, b in zip(r, r[1:]):
        B.wand(a, b, 22.6, 'stein', [rund(math.dist(a, b) / 2, 14.4, 1.8, 4.6)] if st == 0 else [], lai='stein', ecke=0.)
    gebaelk(B, r, 22.2, 1.6, .7, zu=False, zahn=False)
    for (ax, ay), (bx, by) in zip(r, r[1:]):
        f([(ax, ay, 23.8), (bx, by, 23.8), (4., -33., 27.)], 'dach')
    for c in ((-24.9, -29.4), (32., -28.8)):
        B.eck([(3.6, H), (3.6, 32.6), (4., 32.8), (4., 33.2), (3.4, 33.3)], 'stein', c)
        N.dreh(halbkugel(3.4, 33.2, 3.8, .2, (6, 4, 2)[st]), 'kupfer', n=(20, 10, 6)[st], mitte=c, zu=False)
        if B.auf:
            N.dreh([(.2, 36.8), (.4, 38.), (0, 38.8)], 'gold', n=7, mitte=c, zu=False)
    return N


def dom(lib, aus):
    LAT, LON, NORD = 52.519085, 13.401075, 238.
    M = Mal('berlin-cathedral', lib, aus, name='Berliner Dom', gross=2.6, atlas=(2048, 1024, 512), orm=True)
    st_ = dict(schmutz=.6, var=.16, streifen=.6, patina=.2, kante=.012, dreck=(.05, .045, .038))
    M.foto('stein', 'sandstone_blocks_05', 3.2, einfarbig=True, streu=True, hell=.27, farbe=(1.17, 1., .74), **st_)
    M.foto('quader', 'large_sandstone_blocks_01', 3.4, einfarbig=True, streu=True, hell=.21, farbe=(1.15, 1., .76), **st_)
    M.foto('saeule', 'Rock019', 3.4, einfarbig=True, streu=True, hell=.115, farbe=(1.15, 1., .80), schmutz=.5, var=.2, streifen=.6, kante=.01, dreck=(.03, .027, .023))
    M.foto('stufe', 'Rock019', 3., einfarbig=True, hell=.27, farbe=(1.08, 1., .86), schmutz=.4, var=.08, streifen=.1, kante=.01)
    M.farbton('kupfer', (.20, .36, .27), rau=.55, schmutz=.45, var=.12, streifen=.85, kante=0, dichte=1.1, dreck=(.035, .05, .042))
    M.farbton('kupferfigur', (.17, .36, .28), rau=.55, schmutz=.6, var=.16, streifen=.6, kante=0, dichte=1.6)
    M.farbton('bronze', (.10, .16, .13), rau=.5, schmutz=.5, var=.16, streifen=.5, kante=0)
    M.farbton('dach', (.25, .34, .29), rau=.6, schmutz=.45, var=.12, streifen=.4, kante=0, dichte=.4)
    M.farbton('gold', (.80, .55, .13), rau=.3, schmutz=.2, var=.06, streifen=.15, kante=0, glanz=1.)
    M.farbton('goldschrift', (.42, .30, .10), rau=.4, schmutz=.3, var=.35, streifen=.2, kante=0)
    M.farbton('mosaik', (.36, .25, .12), rau=.45, schmutz=.3, var=.4, streifen=.1, kante=0, dichte=2.)
    M.farbton('glas', (.03, .036, .045), rau=.12, glanz=1., schmutz=.2, var=.25, kante=0)
    M.farbton('blei', (.10, .10, .10), rau=.55, kante=0)
    M.farbton('rahm', (.30, .27, .22), rau=.6, schmutz=.3, kante=0)
    M.farbton('dunkel', (.02, .018, .016), rau=.95, schmutz=0, kante=0, dichte=.25)
    M.farbton('holz', (.08, .055, .035), rau=.6, schmutz=.3, kante=0)
    M.farbton('laden', (.05, .04, .03), rau=.7, kante=0)
    M.farbton('unter', (.12, .10, .08), rau=.9, kante=0, dichte=.4)
    docken(M, hell=.25, farbe=(1.17, 1., .76))
    M.winkel = 50.
    w = welt(LAT, LON, NORD)
    for st in (0, 1, 2):
        K, F = Figuren(M, 'kupferfigur', (230, 60, 0)), Figuren(M, 'stein', (200, 50, 0))
        for i in range(8):  # Engel um den Kuppelfuß
            a = 2 * math.pi * (i + .5) / 8
            K.figur(3.5 + 21.4 * math.cos(a), -5.4 + 21.4 * math.sin(a), 47.6, 4.6, math.degrees(a) + 90., 1.7)
        K.figur(3.25, 33.7, 29.4, 4.4, 180.)
        for s in (-1, 1):
            K.figur(3.25 + s * 12.7, 36.2, 8.75, 3.6, 180., 1.5)
            K.figur(3.25 + s * 7.9, 34.6, 15., 3.2, 180.)
            for sx in (-1, 1):
                F.figur(3.25 + s * 33.4 + sx * 6.6, 31.8, 33.65, 3., 180.)
                F.figur(3.25 + s * 13. + sx * 2.9, 33.9, 28.1, 3.2, 180.)
        M.stufe(st, [domform(M, 'dom%d' % st, st), _anders(K, st, 'k'), _anders(F, st, 'f')], kaefig=(.08, .25, .8)[st])
    um = [(-43.2, -17.), (-29.6, -17.), (-29.6, -33.6), (-5., -33.6), (-1.5, -40.), (4., -42.), (9.5, -40.), (13., -33.6), (36.6, -33.6), (36.6, 17.), (44.3, 17.), (44.3, 41.), (-37.8, 41.), (-37.8, 17.), (-29.6, 17.), (-29.6, 6.2), (-43.2, 6.2)]
    M.fertig(LAT, LON, NORD, front=238., wikidata='Q154562', name_lokal='Berliner Dom', deckt=['berlin-cathedral'], sicht=5000, hoehe=36.6, eben={'ring': [w(*p) for p in um], 'hoehe': 36.6, 'rand': 3.0, 'saum': 16.0}, grund=[w(*p) for p in um])


def _anders(F, st, k):
    """Netz der Figuren unter eigenem Namen, damit zwei Gruppen nebeneinander gehen"""
    alt, F.M.netz = F.M.netz, None
    F.M.netz = lambda n: alt(n + k)
    try:
        return F.netz(st)
    finally:
        F.M.netz = alt


# ---------- Reichstag: rustizierter Sockel, Riesenordnung, vier Ecktürme, Säulenvorhalle im Westen (+y), begehbare Glaskuppel ----------
SCHRIFT = {'D': [(0, 0, 0, 1), (0, 1, .55, .8), (.55, .8, .55, .2), (.55, .2, 0, 0)], 'E': [(0, 0, 0, 1), (0, 1, .5, 1), (0, .5, .4, .5), (0, 0, .5, 0)], 'M': [(0, 0, 0, 1), (0, 1, .35, .3), (.35, .3, .7, 1), (.7, 1, .7, 0)], 'U': [(0, 1, 0, .1), (0, .1, .5, .1), (.5, .1, .5, 1)], 'T': [(0, 1, .6, 1), (.3, 1, .3, 0)],
           'S': [(.5, 1, 0, .9), (0, .9, 0, .6), (0, .6, .5, .4), (.5, .4, .5, .1), (.5, .1, 0, 0)], 'C': [(.5, 1, 0, .8), (0, .8, 0, .2), (0, .2, .5, 0)], 'H': [(0, 0, 0, 1), (.5, 0, .5, 1), (0, .5, .5, .5)], 'N': [(0, 0, 0, 1), (0, 1, .5, 0), (.5, 0, .5, 1)], 'V': [(0, 1, .3, 0), (.3, 0, .6, 1)], 'O': [(.1, 0, 0, .5), (0, .5, .1, 1), (.1, 1, .5, 1), (.5, 1, .6, .5), (.6, .5, .5, 0), (.5, 0, .1, 0)], 'L': [(0, 1, 0, 0), (0, 0, .45, 0)], 'K': [(0, 0, 0, 1), (.5, 1, 0, .45), (0, .45, .5, 0)]}


def schrift(B, a, b, text, z, h, v, mat, weit=.95):
    """Buchstaben aus Strichen, mittig auf der Wand a -> b"""
    if B.st:
        return
    P, L = B.lage(a, b), math.dist(a, b)
    u = L / 2 - len(text) * weit * h / 2
    for c in text:
        for x0, y0, x1, y1 in SCHRIFT.get(c, ()):
            l = math.hypot(x1 - x0, y1 - y0)
            nx, ny = -(y1 - y0) / l * .07, (x1 - x0) / l * .07
            q = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
            B.N.flaeche([P(u + x * h, z + y * h, v) for x, y in q], mat)
        u += weit * h


def reichstagform(M, name, st):
    B = Bau(M, name, st, sockel='quader', hoch=1.6)
    N, f = B.N, B.N.flaeche
    ZB, ZS, ZG = 7.2, 20.6, 23.6  # Oberkante Quadergeschoss, Säulen, Gesims
    platte = lambda x0, y0, x1, y1, z, m='dach': f([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m)
    fen = lambda u, z, b, h, **k: eckig(u, z, b, h, sprosse='rahm', **k)

    def seite(a, b, n):  # Quadergeschoss mit Bogenfenstern, darüber drei Fensterreihen zwischen Halbsäulen
        front(B, a, b, 0, ZB, 'quader', n, lambda i, u: fen(u, 2.6, 1.5, 2.5, gewaende='quader'), boden=True)
        L = math.dist(a, b)
        B.kasten(a, b, 0, L, ZB - .5, ZB, 0., .5, 'stein', fase=.1)
        front(B, a, b, ZB, ZS, 'stein', n, lambda i, u: [fen(u, 8.7, 1.8, 3.0), fen(u, 13.1, 1.7, 2.2), fen(u, 16.6, 1.7, 2.6)], pfeiler=1.1, vor=.4)
        if st == 0:
            for i in range(n):  # Giebel über den oberen Fenstern
                u = (i + .5) * L / n
                p = B.lage(a, b)
                giebelfeld(B, p(u - 1.35, 0)[:2], p(u + 1.35, 0)[:2], 19.35, .75, .3)
    for s in (-1, 1):
        seite(*([(47., 43.), (17., 43.)] if s > 0 else [(-17., 43.), (-47., 43.)]), 6)
        seite(*([(17., -43.), (47., -43.)] if s > 0 else [(-47., -43.), (-17., -43.)]), 6)
        # Schmalseite: Mitte mit Bogenfenster und Giebel
        for y0, y1 in ((-26., -7.5), (7.5, 26.)):
            seite(*([(66.5, y0), (66.5, y1)] if s > 0 else [(-66.5, y1), (-66.5, y0)]), 4)
        a, b = ((67.6, -7.5), (67.6, 7.5)) if s > 0 else ((-67.6, 7.5), (-67.6, -7.5))
        B.wand(a, b, ZS, 'stein', [rund(7.5, 1.6, 4.4, 8.8, rahmen=.5, tief=.9), fen(4.7, 15.2, 1.2, 4.2), fen(7.5, 15.2, 1.2, 4.2), fen(10.3, 15.2, 1.2, 4.2)], lai='stein', ecke=0.)
        for p, q in (((s * 66.5, a[1]), a), (b, (s * 66.5, b[1]))):
            B.wand(p, q, ZS, 'stein', ecke=0.)
        if B.auf:
            for u in (1., 14.):
                B.kasten(a, b, u - .8, u + .8, 1.6, ZS, 0., .5, 'stein', ohne='uo')
        giebelfeld(B, a, b, ZG, 4.2, 1.)
        for y in (-1, 1):
            d = [(s * 67.6, y * 7.9, ZG), (s * 60., y * 7.9, ZG), (s * 60., 0, ZG + 4.3), (s * 67.6, 0, ZG + 4.3)]
            B.dach(d if s * y > 0 else d[::-1], (0, 1, 2, 3), d=.3)
    # Osten: Vorbau mit fünf Bögen und Halbsäulen
    a, b = (-17., -46.8), (17., -46.8)
    B.wand(a, b, ZS, 'stein', [l for i in range(5) for l in (dict(u=4.2 + i * 6.4, z=1.6, b=3.6, h=8.6, bogen='rund', fuell='dunkel', gewaende='stein', rahmen=.4, tief=1.6), fen(4.2 + i * 6.4, 15.8, 1.9, 3.2))], lai='stein', ecke=0.)
    for p, q in (((-17., -43.), a), (b, (17., -43.))):
        B.wand(p, q, ZS, 'stein', ecke=0.)
    for i in range(6) if B.auf else ():
        x = -16. + i * 6.4
        N.quader(x - 1.1, -48.6, UNTEN, x + 1.1, -46.7, ZB, 'quader', ohne='u')
        saeule(B, x, -47.6, ZB, ZS - ZB, .72, schlicht=True)
    B.wand((-16.4, -46.6), (16.4, -46.6), 28., 'stein', z0=ZG, ecke=0.)
    for p, q in (((16.4, -46.6), (16.4, -38.)), ((16.4, -38.), (-16.4, -38.)), ((-16.4, -38.), (-16.4, -46.6))):
        B.wand(p, q, 28., 'stein', z0=ZG, ecke=0.)
    B.gesims(rechteck(-16.4, -46.6, 16.4, -38.), 27.6, v=.5, h=.8)
    platte(-16.4, -46.6, 16.4, -38., 28.2)
    # Westen: Freitreppe, sechs Säulen, Gebälk mit Inschrift, Giebel
    a, b = (17., 45.2), (-17., 45.2)
    B.wand(a, b, ZS, 'stein', [l for i in range(5) for l in (eckig(5. + i * 6., 4.4, 2.8, 7.4, 'dunkel', tief=1.2, rahmen=.4), fen(5. + i * 6., 14.8, 2., 3.2))], lai='stein', ecke=0.)
    for p, q in (((17., 43.), a), (b, (-17., 43.))):
        B.wand(p, q, ZS, 'stein', ecke=0.)
    n = (16, 6, 2)[st]
    for i in range(n):
        N.quader(-18.6, 44., UNTEN, 18.6, 54.2 + 8. * i / n, 4.2 * (n - i) / n, 'stufe', ohne='u')
    for s in (-1, 1):
        N.quader(s * 20. - 1.6, 43., UNTEN, s * 20. + 1.6, 60., 4.6, 'quader', ohne='u')
    for i in range(6):
        saeule(B, -14.75 + i * 5.9, 52.4, 4.2, ZS - 4.2, .95)
    q = [(17., 45.), (17., 53.6), (-17., 53.6), (-17., 45.)]
    f([(17., 45.1, ZS), (-17., 45.1, ZS), (-17., 53.6, ZS), (17., 53.6, ZS)], 'stein')
    ring = [(-17., -46.8), (17., -46.8), (17., -43.), (47., -43.), (47., 43.), (17., 43.), (17., 53.6), (-17., 53.6), (-17., 43.), (-47., 43.), (-47., -43.), (-17., -43.)]
    for r in ([(-17., -43.), (-17., -48.), (17., -48.), (17., -43.)], q, [(47., 43.), (17., 43.)], [(-17., 43.), (-47., 43.)], [(17., -43.), (47., -43.)], [(-47., -43.), (-17., -43.)], [(66.5, -26.), (66.5, -7.5), (67.6, -7.5), (67.6, 7.5), (66.5, 7.5), (66.5, 26.)], [(-66.5, 26.), (-66.5, 7.5), (-67.6, 7.5), (-67.6, -7.5), (-66.5, -7.5), (-66.5, -26.)]):
        gebaelk(B, r, ZS, ZG - ZS, 1., zu=False)
    schrift(B, q[1], q[2], 'DEM DEUTSCHEN VOLKE', ZS + .95, 1.0, .16, 'bronze', 1.25)
    a, b = (17.4, 53.4), (-17.4, 53.4)
    giebelfeld(B, a, b, ZG, 6.2, 1.)
    for s in (-1, 1):
        d = [(s * 18.2, 54.2, ZG), (s * 18.2, 40., ZG), (0, 40., ZG + 6.9), (0, 54.2, ZG + 6.9)]
        B.dach(d if s < 0 else d[::-1], (0, 1, 2, 3), d=.3)
    platte(-66.5, -43., 66.5, 43., ZG - .1)
    for r in ([(46.6, 42.9), (18., 42.9)], [(-18., 42.9), (-46.6, 42.9)], [(18., -42.9), (46.6, -42.9)], [(-46.6, -42.9), (-18., -42.9)], [(66.4, -25.6), (66.4, -8.)], [(66.4, 8.), (66.4, 25.6)], [(-66.4, 25.6), (-66.4, 8.)], [(-66.4, -8.), (-66.4, -25.6)]):
        balustrade(B, r, ZG, 1.5, zu=False, feld=4.6)
    # vier Eckbauten mit Turm
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1, y0, y1 = sorted((sx * 47., sx * 68.9)) + sorted((sy * 26., sy * 47.))
            e = rechteck(x0, y0, x1, y1)
            aussen = {(-1, 0): 3, (1, 0): 1, (0, -1): 0, (0, 1): 2}
            schau = {aussen[(sx, 0)], aussen[(0, sy)]}
            for k in range(4):
                a, b = e[k], e[(k + 1) % 4]
                L, P = math.dist(a, b), B.lage(a, b)
                if k not in schau:
                    B.wand(a, b, ZS, 'stein', ecke=0.)
                    continue
                B.wand(a, b, ZB, 'quader', [rund(L / 2, 1.6, 2.6, 2.2, 'dunkel', gewaende='quader', eisen=None, tief=.8)] + [fen(L / 2 + s * 6.6, 2.6, 1.4, 2.5, gewaende='quader') for s in (-1, 1)], lai='quader', ecke=0.)
                B.kasten(a, b, -.5, L + .5, ZB - .5, ZB, 0., .5, 'stein', fase=.1)
                B.wand(a, b, ZS, 'stein', [rund(L / 2, 8.6, 4.2, 6.8, rahmen=.45, tief=1.)], z0=ZB, lai='stein', ecke=0.)
                for s in (-1, 1):
                    for d in (4.6, 9.2) if st < 2 else (9.2,):
                        x, y, _ = P(L / 2 + s * d, 0, 1.0)
                        if d < 9:
                            B.kasten(a, b, L / 2 + s * d - 1.2, L / 2 + s * d + 1.2, UNTEN, ZB, 0., 2.1, 'quader', ohne='u')
                            saeule(B, x, y, ZB, ZS - ZB, .8, schlicht=sy < 0)
                            B.kasten(a, b, L / 2 + s * d - 1.1, L / 2 + s * d + 1.1, ZS, ZG + .1, 0., 2.2, 'stein')
                            B.kasten(a, b, L / 2 + s * d - .9, L / 2 + s * d + .9, ZG, ZG + 2.1, 0., 1.7, 'stein')
                        else:
                            B.kasten(a, b, L / 2 + s * d - 1.1, L / 2 + s * d + 1.1, ZB, ZS, 0., .6, 'stein', ohne='uo')
            gebaelk(B, e, ZS, ZG - ZS, 1.)
            cx, cy = sx * 57.4, sy * 36.
            t = rechteck(cx - 8.6, cy - 8.6, cx + 8.6, cy + 8.6)
            for k in range(4):
                B.wand(t[k], t[(k + 1) % 4], 28.4, 'stein', z0=ZG, ecke=0.)
            B.gesims(t, 28., v=.4, h=.6)
            platte(x0, y0, x1, y1, ZG + .05)
            f([(x, y, 28.5) for x, y in t], 'stein')
            t = rechteck(cx - 7.25, cy - 7.25, cx + 7.25, cy + 7.25)
            for k in range(4):
                front(B, t[k], t[(k + 1) % 4], 28.4, 38.2, 'stein', 3, lambda i, u: rund(u, 32., 1.7, 3., rahmen=.25, tief=.7, fein=4, eisen=None), pfeiler=.8, vor=.4, rand=1.6)
            gebaelk(B, t, 38., 2., .9, zahn=False)
            r = rechteck(cx - 7.3, cy - 7.3, cx + 7.3, cy + 7.3)
            f([(x, y, 40.4) for x, y in r], 'dach')
            for k in range(4):
                a, b = r[k], r[(k + 1) % 4]
                B.kasten(a, b, 0, 14.6, 40., 41.3, -.4, 0., 'stein')
                if st == 0:
                    for j in range(5):
                        B.kasten(a, b, .1 + j * 3.4, .9 + j * 3.4, 41.3, 42.1, -.4, .05, 'stein', fase=.2)
            if B.auf:  # Fahnenmast; im Nordosten und Südosten Europa, sonst Schwarz-Rot-Gold
                N.dreh([(.14, 40.3), (.07, 53.)], 'rahm', n=5, mitte=(cx, cy), zu=False)
                fa = ('blau', 'blau', 'blau') if (sx, sy) == (-1, -1) else ('schwarz', 'rot', 'goldgelb')
                for j, m in enumerate(fa):
                    z1 = 52.7 - j * 1.1
                    we = [(0, 0), (1.2, .22), (2.4, -.12), (3.7, .2), (5., -.05)]
                    for (u0, v0), (u1, v1) in zip(we, we[1:]):
                        p = [(cx - v0, cy + .1 + u0, z1 - 1.1 - u0 * .06), (cx - v1, cy + .1 + u1, z1 - 1.1 - u1 * .06), (cx - v1, cy + .1 + u1, z1 - u1 * .06), (cx - v0, cy + .1 + u0, z1 - u0 * .06)]
                        f(p, m)
                        f(p[::-1], m)
    # Sockel und Glaskuppel mit 24 Rippen und waagrechten Ringen
    N.dreh([(21.5, ZG - .2), (21.5, 25.6), (20.4, 25.7)], 'stein', n=(48, 24, 12)[st], zu=False)
    K = [(19.9 * math.cos(math.asin(min(1., t)) ** 1.02), 25.6 + 22.4 * t) for t in (0, .14, .28, .42, .55, .67, .78, .87, .94, .975)]
    n = (48, 24, 12)[st]
    N.dreh([(r, z) for r, z in (K if st == 0 else K[::2] + [K[-1]] if st == 1 else [K[0], K[4], K[7], K[-1]])], 'kuppelglas', n=n, zu=False)
    N.dreh([(K[-1][0], K[-1][1]), (K[-1][0] + .3, K[-1][1] + .3), (0, K[-1][1] + .35)], 'rahm', n=n, zu=False)
    if B.auf:
        for i in range(24):
            w = 2 * math.pi * i / 24
            c, s = math.cos(w), math.sin(w)
            Q = lambda r, q, z: (c * r - s * q, s * r + c * q, z)
            for (r0, z0), (r1, z1) in zip(K, K[1:]):
                f([Q(r0 + .3, -.16, z0), Q(r0 + .3, .16, z0), Q(r1 + .3, .16, z1 + .05), Q(r1 + .3, -.16, z1 + .05)], 'rahm')
                if st == 0:
                    f([Q(r0, -.16, z0), Q(r0 + .3, -.16, z0), Q(r1 + .3, -.16, z1 + .05), Q(r1, -.16, z1)], 'rahm')
                    f([Q(r0 + .3, .16, z0), Q(r0, .16, z0), Q(r1, .16, z1), Q(r1 + .3, .16, z1 + .05)], 'rahm')
        for t in [i / 13 for i in range(1, 13)] if st == 0 else ():  # Sonnenschutz und Scheibenstöße als Ringe
            j = max(i for i in range(len(K)) if (K[i][1] - 25.6) / 22.4 <= t * .97)
            (r0, z0), (r1, z1) = K[j], K[min(j + 1, len(K) - 1)]
            z = 25.6 + 22.4 * t * .97
            r = r0 + (r1 - r0) * (z - z0) / max(1e-6, z1 - z0)
            N.dreh([(r + .15, z - .1), (r + .13, z + .12)], 'rahm', n=48, zu=False)
    return N


def reichstag(lib, aus):
    LAT, LON, NORD = 52.518596, 13.3761, 270.
    M = Mal('reichstag-building', lib, aus, name='Reichstagsgebäude', gross=2.8, atlas=(2048, 1024, 512), orm=True)
    st_ = dict(schmutz=.45, var=.12, streifen=.5, patina=.1, kante=.012, dreck=(.10, .088, .07))
    M.foto('stein', 'sandstone_blocks_05', 3.2, einfarbig=True, streu=True, hell=.40, farbe=(1.13, 1., .78), **st_)
    M.foto('quader', 'large_sandstone_blocks_01', 3.6, einfarbig=True, streu=True, hell=.35, farbe=(1.12, 1., .79), **st_)
    M.foto('stufe', 'Rock019', 3., einfarbig=True, hell=.33, farbe=(1.06, 1., .88), schmutz=.35, var=.08, streifen=.1, kante=.01)
    M.farbton('dach', (.24, .26, .26), rau=.7, schmutz=.4, var=.1, streifen=.3, kante=0, dichte=.4)
    M.farbton('bronze', (.09, .075, .05), rau=.45, schmutz=.3, kante=0)
    M.farbton('glas', (.03, .036, .045), rau=.12, glanz=1., schmutz=.2, var=.25, kante=0)
    M.farbton('kuppelglas', (.17, .21, .24), rau=.12, glanz=1., schmutz=.15, var=.18, kante=0)
    M.farbton('blei', (.10, .10, .10), rau=.55, kante=0)
    M.farbton('rahm', (.36, .37, .37), rau=.45, schmutz=.25, kante=0)
    M.farbton('dunkel', (.02, .018, .016), rau=.95, schmutz=0, kante=0, dichte=.25)
    M.farbton('unter', (.16, .14, .11), rau=.9, kante=0, dichte=.4)
    for n, c in (('schwarz', (.012, .012, .014)), ('rot', (.50, .018, .02)), ('goldgelb', (.80, .47, .02)), ('blau', (.012, .035, .26))):
        M.farbton(n, c, rau=.8, schmutz=.05, var=.03, streifen=0, kante=0, dichte=.5)
    docken(M, hell=.36, farbe=(1.13, 1., .78))
    M.winkel = 50.
    for st in (0, 1, 2):
        F = Figuren(M, 'stein', (200, 50, 0))
        for sx in (-1, 1):
            for sy in (-1, 1):
                for d in (-4.6, 4.6):
                    F.figur(sx * 57.95 + d, sy * 47.8, ZF, 3.2, 180. if sy > 0 else 0.)
                    F.figur(sx * 69.7, sy * 36.5 + d, ZF, 3.2, 90. * sx)
        for i in range(15 if st < 2 else 0):  # Figurengruppe im Giebelfeld, zur Mitte hin höher
            x = -10.5 + i * 1.5
            F.figur(x, 53.62, 24.15, max(1.1, (1 - abs(x) / 17.4) * 6.2 - 1.35) * (.84 + .16 * math.sin(i * 2.1)), 180. + 14 * math.sin(i * 1.3), 1.25)
        M.stufe(st, [reichstagform(M, 'reichstag%d' % st, st), F.netz(st)], kaefig=(.08, .25, .8)[st])
    w = welt(LAT, LON, NORD)
    um = [(-69.6, -47.8), (69.6, -47.8), (69.6, 47.8), (22., 47.8), (22., 62.6), (-22., 62.6), (-22., 47.8), (-69.6, 47.8)]
    M.fertig(LAT, LON, NORD, front=270., wikidata='Q151897', name_lokal='Reichstagsgebäude', deckt=['reichstag-building'], sicht=4000, hoehe=36.5, eben={'ring': [w(*p) for p in um], 'hoehe': 36.5, 'rand': 4.0, 'saum': 30.0}, grund=[w(*p) for p in um])


ZF = 25.7  # Füße der Standbilder auf den Eckbauten

ALLE = {'fernsehturm': fernsehturm, 'siegessaeule': siegessaeule, 'dom': dom, 'reichstag': reichstag}


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[w](a[0], a[1])
