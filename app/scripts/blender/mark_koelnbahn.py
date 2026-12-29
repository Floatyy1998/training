# Köln: Umgebung des Doms zum Rhein hin. Bahnsteighalle des Hauptbahnhofs, Bahnsteigdächer, Museum Ludwig mit Werkstatt, Musical Dome. Ohne sie stehen dort Kartenhäuser mitten im Blick von der Hohenzollernbrücke.
# Umrisse aus der Karte, Höhen aus Karte und Fotos (S/mark/europa/ref/hbf). Achsen: x Ost, y Nord, Nullpunkt wie der Dom, Boden = Gleis- und Domplattenhöhe.
# Aufruf: blender -b --factory-startup -P mark_koelnbahn.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, weltpunkt  # noqa: E402
from mark_dresden import stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402
from mark_london2 import rohr  # noqa: E402

LAT, LON, H0 = 50.941311, 6.958088, 56.5
A0, A1, BREIT = (82.5, 127.), (-59., 339.5), 62.
DACH = [(114., 172.), (93., 199.), (64., 242.), (45., 271.), (-18., 366.), (-32., 357.), (109., 144.), (56., 110.), (-86., 322.), (-89., 320.), (-55., 267.), (-62., 262.), (45., 99.), (49., 101.), (70., 77.), (75., 76.), (104., 53.), (121., 40.), (143., 39.), (170., 74.), (172., 89.)]
STEIG = [(114., 174.), (144., 129.), (157., 112.), (167., 100.), (181., 86.), (199., 70.), (202., 73.), (186., 91.), (166., 114.), (157., 126.), (149., 137.), (121., 179.)]
PLATTE = [(330., -25.), (330., 44.), (281., 44.), (257., 45.), (234., 59.), (204., 79.), (178., 106.), (155., 134.), (122., 179.), (92., 224.), (-18., 366.), (-89., 320.), (-62., 262.), (45., 99.), (104., 53.), (126., 30.), (178., 5.), (180., -24.)]


def gerade(a, b):
    """Rahmen zu einer Strecke a-b: P(u, z, v) mit v nach rechts der Laufrichtung"""
    l = math.dist(a, b)
    d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
    return (lambda u, z, v=0.: (a[0] + d[0] * u + d[1] * v, a[1] + d[1] * u - d[0] * v, z)), l


def halle(B):
    st, q = B.st, B.q
    P, l = gerade(A0, A1)
    h = BREIT / 2
    n, m = (16, 10, 6)[st], (30, 6, 2)[st]
    # Querschnitt: flacher Korbbogen auf 7 m hohen Seiten, oben eine Laterne
    pr = [(-h * math.cos(math.pi * i / n), 7. + 15.5 * math.sin(math.pi * i / n) ** .82) for i in range(n + 1)]
    for i, ((v0, z0), (v1, z1)) in enumerate(zip(pr, pr[1:])):
        glas = st < 2 and (i + .5) / n > .16 and (i + .5) / n < .84 and not .40 < (i + .5) / n < .60
        for j in range(m):
            a, b = l * j / m, l * (j + 1) / m
            q([P(a, z0, v0), P(a, z1, v1), P(b, z1, v1), P(b, z0, v0)], 'dachglas' if glas and i % 2 == 0 else 'dach', None)
    if st < 2:
        for v0, v1, z in ((-7.5, 7.5, 23.9),):                     # Laterne über dem First
            Q = lambda a, zz, v: P(a, zz, v)
            q([P(3., z, v0), P(3., z, v1), P(l - 3., z, v1), P(l - 3., z, v0)], 'dach')
            for v, s in ((v0, 1), (v1, -1)):
                f = [P(3., 21.6, v), P(3., z, v), P(l - 3., z, v), P(l - 3., 21.6, v)]
                q(f if s > 0 else f[::-1], 'dachglas')
            for a, s in ((3., 1), (l - 3., -1)):
                f = [P(a, 21.6, v0), P(a, 21.6, v1), P(a, z, v1), P(a, z, v0)]
                q(f if s > 0 else f[::-1], 'dachglas')
    if st == 0:                                                    # Binder zeichnen sich als Rippen ab
        for j in range(m + 1):
            a = l * j / m
            for (v0, z0), (v1, z1) in zip(pr, pr[1:]):
                q([P(a - .22, z0 + .28, v0), P(a - .22, z1 + .28, v1), P(a + .22, z1 + .28, v1), P(a + .22, z0 + .28, v0)], 'stahl')
                for s in (-1, 1):
                    f = [P(a + s * .22, z0, v0), P(a + s * .22, z1, v1), P(a + s * .22, z1 + .28, v1), P(a + s * .22, z0 + .28, v0)]
                    q(f if s < 0 else f[::-1], 'stahl')
    # Seitenwände: oben Glas, unten offen und dunkel
    for v, s in ((-h, 1), (h, -1)):
        for z0, z1, mat in ((0., 4.6, 'innen'), (4.6, 7., 'schuerze')):
            f = [P(0, z0, v), P(0, z1, v), P(l, z1, v), P(l, z0, v)]
            q(f if s > 0 else f[::-1], mat)
    # Giebel: Glasschürze mit Sprossen unter dem Stahlbogen, darunter die offenen Gleise
    for a, s in ((0., 1), (l, -1)):
        o = [P(a, z, v) for v, z in pr]
        k = [P(a, 7., v) for v, z in pr]
        for i in range(n):
            f = [k[i], k[i + 1], o[i + 1], o[i]]
            f = f if s > 0 else f[::-1]
            f = [p for t, p in enumerate(f) if p != f[t - 1]]
            if len(f) > 2:
                q(f, 'schuerze')
        q([P(a + s * 9., 0, -h), P(a + s * 9., 0, h), P(a + s * 9., 7., h), P(a + s * 9., 7., -h)][::s], 'innen')
        q([P(a, 7., h), P(a, 7., -h), P(a + s * 9., 7., -h), P(a + s * 9., 7., h)][::-s], 'innen')
        if st < 2:
            for (v0, z0), (v1, z1) in zip(pr, pr[1:]):             # Randbogen
                rohr(B, P(a - s * .3, z0 + .1, v0), P(a - s * .3, z1 + .1, v1), .55, .55, 5 if st == 0 else 3, 'stahl')
            rohr(B, P(a - s * .3, 7., -h), P(a - s * .3, 7., h), .45, .45, 4 if st == 0 else 3, 'stahl')
            for i in range(1, 16 if st == 0 else 6):
                v = -h + 2 * h * i / (16 if st == 0 else 6)
                x = min(1., abs(v) / h)
                zt = 7. + 15.5 * math.sin(math.acos(x)) ** .82
                b = .11 if i % 3 else .24
                f = [P(a - s * .16, 7., v - b), P(a - s * .16, 7., v + b), P(a - s * .16, zt, v + b), P(a - s * .16, zt, v - b)]
                q(f if s > 0 else f[::-1], 'stahl')
                if i % 3 == 0 or st:                               # Stützen zwischen den Gleisen
                    rohr(B, P(a, 0, v), P(a, 7., v), .3, .3, 4 if st == 0 else 3, 'stahl')
            for z in (11.2, 15.4):
                x = h * math.cos(math.asin(((z - 7.) / 15.5) ** (1 / .82)))
                f = [P(a - s * .18, z - .12, -x), P(a - s * .18, z - .12, x), P(a - s * .18, z + .12, x), P(a - s * .18, z + .12, -x)]
                q(f if s > 0 else f[::-1], 'stahl')


def flachdach(B, ring, z0, z1, stuetzen=True, abstand=11.):
    st, q = B.st, B.q
    fl = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))
    ring = ring if fl > 0 else ring[::-1]
    q([(x, y, z1) for x, y in ring], 'platte')
    q([(x, y, z0) for x, y in ring[::-1]], 'unter')
    for a, b in zip(ring, ring[1:] + ring[:1]):
        q([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], 'blende')
        if st == 0 and stuetzen:
            P, l = gerade(a, b)
            m = int(l // abstand)
            for i in range(m + 1):
                u = l * (i + .5) / (m + 1)
                klotz(B, lambda x, z, v: P(u + x, z, v - 1.2), -.22, .22, 0., z0, -.22, .22, 'stahl', 'ou')


def shed(B, x0, x1, y0, y1, zf, z0, z1, mat, wellen):
    """Baukörper des Museums: Wände bis zum Boden zf, oben Tonnensheds. Jede Welle steigt im Süden steil und rund an und läuft nach Norden flach aus, dort sitzt ein Glasstreifen"""
    st, q = B.st, B.q
    n = (9, 5, 3)[st]
    wellen = wellen if st < 2 else max(1, wellen // 2)
    t = [i / n for i in range(n + 1)]
    form = lambda s: math.sqrt(max(0., 1 - ((.42 - s) / .42) ** 2)) if s < .42 else 1 - .62 * ((s - .42) / .58) ** 1.7
    w = (y1 - y0) / wellen
    kontur = []
    for k in range(wellen):
        for s in t:
            kontur.append((y0 + w * (k + s ** (1.5 if s < .42 else 1.)), z0 + (z1 - z0) * form(s ** (1.5 if s < .42 else 1.))))
    for (ya, za), (yb, zb) in zip(kontur, kontur[1:]):
        if yb - ya < 1e-6:
            q([(x1, ya, min(za, zb)), (x0, ya, min(za, zb)), (x0, ya, max(za, zb)), (x1, ya, max(za, zb))], 'streifen')
            continue
        q([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], 'shedglas' if zb < za - .04 * (z1 - z0) else 'zink')
        q([(x1, ya, zf), (x1, yb, zf), (x1, yb, zb), (x1, ya, za)], mat)
        q([(x0, yb, zf), (x0, ya, zf), (x0, ya, za), (x0, yb, zb)], mat)
    q([(x0, y0, zf), (x1, y0, zf), (x1, y0, kontur[0][1]), (x0, y0, kontur[0][1])], mat)
    q([(x1, y1, zf), (x0, y1, zf), (x0, y1, kontur[-1][1]), (x1, y1, kontur[-1][1])], mat)
    if st < 2:                                                     # schmale Glasfugen zwischen den Körpern, breites Fensterband im Erdgeschoss
        for x, s in ((x1, 1), (x0, -1)):
            for k in range(wellen):
                y = y0 + w * (k + .93)
                f = [(x + s * .05, y - .34, z0 - 5.), (x + s * .05, y + .34, z0 - 5.), (x + s * .05, y + .34, z0 + .3 * (z1 - z0)), (x + s * .05, y - .34, z0 + .3 * (z1 - z0))]
                q(f if s > 0 else f[::-1], 'streifen')


def museum(B):
    # Umriss der Karte in Körper zerlegt, zur Mitte höher; unten bis in den Boden, weil das Gelände zum Rhein fällt
    zf = -12.
    for x0, x1, y0, y1, z0, z1, mat, n in (
            (95., 108., -78., -34., 6.5, 10., 'zink', 6), (108., 122., -78., -30., 9.5, 13., 'zink', 6), (122., 136., -80., -24., 12.5, 16.5, 'zink', 7),
            (136., 150., -82., -23., 14.5, 18.5, 'zink', 7), (150., 164., -96., -33., 12.5, 16.5, 'zink', 8), (164., 178., -96., -45., 10.5, 14.5, 'zink', 7),
            (178., 192., -96., -60., 8.5, 12.5, 'zink', 5), (192., 206., -95.5, -64., 7., 11., 'zink', 4), (206., 220., -95., -66., 5., 9., 'zink', 4),
            (220., 238., -92., -68., 3., 7., 'ziegel', 3), (238., 255., -89., -71., 0., 4., 'ziegel', 2),
            (131., 152., -15.5, 11.5, 5., 8.6, 'zink', 4), (152., 174., -15., 7., 4.2, 7.8, 'ziegel', 3), (174., 196., -10.5, 2., 2.8, 6.4, 'zink', 2), (196., 210., -9., -1., 1., 4., 'ziegel', 1)):
        shed(B, x0, x1, y0, y1, zf, z0, z1, mat, n)


def musical_dome(B):
    """Blaues Zelt am Breslauer Platz: Halbtonne mit gewölbten Seiten unter zwei weißen Fachwerkbögen"""
    st, q = B.st, B.q
    c, ax = (253., 167.), math.atan2(-23., 58.)
    ux, uy = math.cos(ax), math.sin(ax)
    P = lambda u, v, z: (c[0] + ux * u - uy * v, c[1] + uy * u + ux * v, z - 6.5)
    n, m = (20, 10, 6)[st], (14, 8, 4)[st]
    rand = lambda t: (31. * math.cos(t), 27. * math.sin(t))
    def pt(i, j):                                                  # j: Ring vom Rand zur Spitze
        s, t = j / m, math.tau * i / (2 * n)
        r = math.cos(s * math.pi / 2)
        return P(31. * r * math.copysign(abs(math.cos(t)) ** .8, math.cos(t)), 27. * r * math.copysign(abs(math.sin(t)) ** .8, math.sin(t)), 7. + 19. * math.sin(s * math.pi / 2))
    for i in range(2 * n):
        for j in range(m):
            f = [pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)]
            q(f[:3] if j == m - 1 else f, 'zelt')
        a, b = pt(i, 0), pt(i + 1, 0)
        q([(a[0], a[1], -14.), (b[0], b[1], -14.), b, a], 'sockel')
    if st < 2:
        k = 14 if st == 0 else 8
        for v in (-9., 9.):
            for dv, dz in ((-1.1, 0.), (1.1, 0.), (0., 1.9)) if st == 0 else ((0., 1.),):
                for i in range(k):
                    a, b = math.pi * i / k, math.pi * (i + 1) / k
                    g = lambda t: P(-36. * math.cos(t), v + dv, -4. + 31. * math.sin(t) ** .8 + dz)
                    rohr(B, g(a), g(b), .24 if st == 0 else .5, .24 if st == 0 else .5, 4 if st == 0 else 3, 'weiss')
            if st == 0:
                for i in range(2 * k):
                    a, b = math.pi * i / 2 / k, math.pi * (i + 1) / 2 / k
                    g = lambda t, dv, dz: P(-36. * math.cos(t), v + dv, -4. + 31. * math.sin(t) ** .8 + dz)
                    rohr(B, g(a, 1.1 if i % 2 else -1.1, 0.), g(b, 0., 1.9), .11, .11, 3, 'weiss')
                    rohr(B, g(a, -1.1 if i % 2 else 1.1, 0.), g(b, 1.1 if i % 2 else -1.1, 0.), .11, .11, 3, 'weiss')


def mauern(B):
    """Stützmauern der Gleisrampe zum Rhein, mit Abdeckung und Geländer"""
    st, q = B.st, B.q
    for r in ([(331., 45.), (281., 45.), (257., 46.), (234., 60.), (204., 80.), (178., 107.), (155., 135.), (123., 180.)], [(296., -26.), (331., -26.)]):
        for a, b in zip(r, r[1:]):
            P, l = gerade(a, b)
            q([P(0, -16.), P(l, -16.), P(l, .25), P(0, .25)], 'mauer')
            klotz(B, lambda u, z, v: P(u, z, v), 0, l, .25, .55, -.55, .18, 'abdeck', 's')
            if st == 0:
                m = max(1, round(l / 2.4))
                for i in range(m + 1):
                    u = min(l - .04, max(.04, l * i / m))
                    klotz(B, lambda x, z, v: P(u + x, z, v), -.035, .035, .55, 1.6, -.22, -.15, 'gelaender', 'ou')
                for z in (1.05, 1.56):
                    klotz(B, lambda x, zz, v: P(x, zz, v), 0, l, z, z + .05, -.21, -.16, 'gelaender', 's')


def bahnhof(lib, aus):
    M = Mal('cologne-station-ludwig', lib, aus, name='Köln Hauptbahnhof und Museum Ludwig', gross=4., atlas=(2048, 1024, 512))
    M.foto('dach', 'eu_schar', 2.6, einfarbig=True, hell=.17, farbe=(.92, 1.04, .98), schmutz=.35, var=.10, streifen=.35, patina=0, kante=0)
    M.foto('zink', 'eu_schar', 2.2, einfarbig=True, hell=.40, farbe=(1., 1., .99), schmutz=.25, var=.10, streifen=.35, patina=0, kante=0)
    M.foto('ziegel', 'Bricks094', 1.8, einfarbig=True, hell=.25, farbe=(1.55, .82, .68), nk=.5, schmutz=.2, var=.08, streifen=.15, patina=0, kante=0)
    M.foto('mauer', 'eu_quader', 4.8, einfarbig=True, hell=.17, farbe=(1.04, 1., .93), schmutz=.5, var=.2, streifen=.5, patina=.1, kante=0)
    M.farbton('dachglas', (.055, .075, .078), rau=.35, schmutz=.3, var=.15, streifen=.2, kante=0, dichte=.4)
    M.farbton('schuerze', (.050, .072, .078), rau=.18, schmutz=.1, var=.2, streifen=0, kante=0, dichte=.4)
    M.farbton('shedglas', (.20, .26, .28), rau=.3, schmutz=.2, var=.12, streifen=.1, kante=0, dichte=.5)
    M.farbton('streifen', (.050, .080, .090), rau=.15, schmutz=0, var=.2, streifen=0, kante=0, dichte=.4)
    M.farbton('innen', (.020, .021, .022), rau=.9, schmutz=.1, var=.2, streifen=0, kante=0, dichte=.2)
    M.farbton('stahl', (.115, .150, .140), rau=.55, schmutz=.2, var=.05, streifen=0, kante=0, dichte=.4)
    M.farbton('platte', (.20, .21, .21), rau=.85, schmutz=.4, var=.15, streifen=0, kante=0, dichte=.3)
    M.farbton('unter', (.20, .20, .195), rau=.8, schmutz=.2, var=.05, streifen=0, kante=0, dichte=.2)
    M.farbton('blende', (.36, .37, .37), rau=.6, schmutz=.3, var=.05, streifen=.2, kante=0, dichte=.4)
    M.farbton('zelt', (.045, .075, .27), rau=.55, schmutz=.2, var=.10, streifen=.2, kante=0, dichte=.4)
    M.farbton('sockel', (.23, .25, .29), rau=.7, schmutz=.2, var=.1, streifen=.2, kante=0, dichte=.3)
    M.farbton('weiss', (.62, .64, .65), rau=.5, schmutz=.1, var=.04, streifen=0, kante=0, dichte=.4)
    M.farbton('abdeck', (.33, .32, .30), rau=.85, schmutz=.4, var=.1, streifen=.2, kante=0, dichte=.4)
    M.farbton('gelaender', (.05, .065, .06), rau=.5, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.4)
    for st in (0, 1, 2):
        B = Gotik(M, 'bahnhof%d' % st, st)
        halle(B)
        flachdach(B, [(114., 172.), (109., 144.), (82.5, 127.), (56., 110.), (45., 99.), (49., 101.), (70., 77.), (75., 76.), (104., 53.), (121., 40.), (143., 39.), (170., 74.), (172., 89.)], 6.1, 7.)
        P, l = gerade(A0, A1)
        flachdach(B, [P(0, 0, 32.)[:2], P(l, 0, 32.)[:2], P(l, 0, 48.)[:2], P(20, 0, 48.)[:2]], 6.1, 7.)
        flachdach(B, [P(0, 0, -32.)[:2], P(l, 0, -32.)[:2], P(l, 0, -42.)[:2], P(10, 0, -42.)[:2]], 6.1, 7.)
        flachdach(B, STEIG, 4.9, 5.4)
        museum(B)
        musical_dome(B)
        mauern(B)
        stufe(M, st, B.N, (.05, .4, 1.2))
    w = lambda x, y: weltpunkt(LAT, LON, 0.)(x, y)
    wr = lambda r: [w(x, y) for x, y in r]
    ring = [(332., -27.), (332., 46.), (296., 46.), (258., 47.), (235., 61.), (205., 81.), (180., 108.), (157., 136.), (160., 215.), (45., 291.), (-18., 367.), (-90., 322.), (-62., 262.), (45., 99.), (104., 53.), (90., 40.), (90., -80.), (144., -98.), (258., -96.), (258., -60.), (180., -27.)]
    dome = [(211., 153.), (276., 129.), (300., 165.), (293., 183.), (232., 206.)]
    M.fertig(LAT, LON, 0., wikidata='Q133932', name_lokal='Köln Hauptbahnhof', sicht=5000, hoehe=H0, grund=wr(ring + []), eben=[{'ring': wr(PLATTE), 'hoehe': H0, 'rand': 1., 'saum': 14.}, {'ring': wr(dome), 'hoehe': H0 - 6.5, 'rand': 2., 'saum': 18.}])


if __name__ == '__main__':
    a = argumente()
    bahnhof(a[0], a[1])
