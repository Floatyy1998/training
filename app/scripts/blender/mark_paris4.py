# Wahrzeichen Paris, vierter Teil: palais_tokyo (Säulenhof und zwei glatte Flügel von 1937, die Strecke läuft außen daran entlang), grand_palais (Steinring mit Säulenreihen, Glastonne,
# Vierungskuppel, Eckgespanne). Umrisse aus der Karte (OpenStreetMap), Höhen nach Fotos.
# Aufruf: blender -b --factory-startup -P mark_paris4.py -- <Texturensammlung> <Ausgabeordner> [Namen ...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402
from mark_bau import balustrade, docken, eckig, Figuren, front, gebaelk, saeule, welt  # noqa: E402
from typ_kirchen import Bau, rund, stoffe  # noqa: E402


def versetzt(lat, lon, nord, dx, dy):
    """Lage des Modellursprungs, der dx, dy Meter (Modellachsen) neben dem Punkt der Karte liegt"""
    p = welt(lat, lon, nord)(dx, dy)
    return p[1], p[0]


def kalk(M, extra=(), **eigen):
    """Heller Pariser Kalkstein in großen Quadern, glatter Haustein, Zink, Glas"""
    alt = dict(einfarbig=True, streu=True, schmutz=.32, var=.08, streifen=.35, patina=.06, kante=.01, dreck=(.24, .205, .155))
    stoffe(M, 'quader', 'stein', 'dach', 'unter', 'blei', 'glas', 'holz', 'dunkel', 'bronze', *extra, **{**dict(
        quader=lambda n: M.foto(n, 'large_sandstone_blocks_01', 3.6, hell=.54, farbe=(1.13, 1., .78), **alt),
        stein=lambda n: M.foto(n, 'Rock019', 2.8, hell=.55, farbe=(1.13, 1., .79), **alt),
        dach=lambda n: M.farbton(n, (.33, .34, .345), rau=.6, schmutz=.35, var=.12, streifen=.35, kante=0, dichte=.5),
        bronze=lambda n: M.farbton(n, (.055, .075, .06), rau=.5, schmutz=.5, var=.2, streifen=.5, kante=0, dichte=2.)), **eigen})


# ---------- Palais de Tokyo ----------
ZD, ZF, ZH = 6.3, 15.6, 20.4  # Terrasse des Säulenhofs, Oberkante der vorderen Flügel, Oberkante hinten
VORN_W = [(-73.3, -46.7), (-47.2, -46.7), (-42.4, -46.1), (-39.1, -44.8), (-36., -43.), (-33.9, -41.1), (-31.3, -37.7), (-29.7, -34.5), (-28.7, -29.3), (-28.6, 3.4), (-73.3, 3.4)]
VORN_O = [(28.2, 3.4), (28.3, -29.6), (28.9, -33.5), (31.1, -38.3), (34.5, -42.2), (38.9, -45.1), (45.7, -46.7), (73.1, -46.7), (84.2, -43.3), (89.5, -36.9), (84.9, 3.4)]
HINTEN_W = [(-73.3, 3.4), (-18.7, 3.4), (-18.7, 35.5), (-13.4, 35.5), (-13.4, 39.3), (-9.3, 39.3), (-9.2, 45.1), (-10.6, 50.8), (-13.8, 52.9), (-20.2, 60.1), (-73., 72.6)]
HINTEN_O = [(18.5, 3.4), (84.9, 3.4), (78.6, 35.9), (26.8, 48.7), (23.8, 47.8), (18.6, 45.9), (13.5, 45.4), (13.3, 41.1), (9.3, 40.8), (9.3, 39.4), (13.6, 39.3), (13.6, 35.3), (18.5, 35.2)]

# Straße an den Flanken über Modellnull (37,6 m), aus den Höhenkacheln (S/mark/gelaende.mjs, 28.12.): y von -50 bis 70 in Schritten von 10 m; West bei x = -75, Ost bei x = 90
HANG_W = [-1.55, -.65, .2, 1.1, 2.15, 3.45, 4.65, 5.85, 7.1, 8.05, 9.05, 10.15, 11.15]
HANG_O = [1.4, 3.2, 4., 4.3, 4.8, 5.8, 7., 7.8, 8.4, 9.3, 10., 10.9, 11.7]


def strasse(p, y):
    t = min(max((y + 50.) / 10., 0.), len(p) - 1.001)
    return p[int(t)] + (p[int(t) + 1] - p[int(t)]) * (t - int(t))


def tokyoform(M, name, st):
    B = Bau(M, name, st)
    N = B.N
    hoch = lambda u, z, b, h: eckig(u, z, b, h, gewaende='stein', rahmen=.22, tief=.55, sprosse='bronze')

    def reihe(a, b, z, bb, h, teil, ab=1.8):
        L = math.dist(a, b) - 2 * ab
        n = max(1, round(L / teil)) if L > bb else 0
        return [hoch(ab + L * (i + .5) / n, z, bb, h) for i in range(n)]

    def sprossen(a, b, ls):
        """Stahlfenster von 1937 vor dem Glas: Rahmen, zwei Pfosten, Riegel alle 1,1 m; in der mittleren Stufe nur Rahmen und Kreuz. Ohne sie steht jedes Fenster als schwarzes Loch in der Wand"""
        for l in ls:
            u0, u1, za, zb, v = l['u'] - l['b'] / 2, l['u'] + l['b'] / 2, l['z'], l['z'] + l['h'], -l.get('tief', .35)
            ns, nw = (2 if l['b'] > 2. else 1, max(1, round(l['h'] / 1.1) - 1)) if st == 0 else (1, 1 if l['h'] > 3. else 0)
            for i in range(ns + 2):
                x, w = u0 + (u1 - u0) * i / (ns + 1), .06 if i in (0, ns + 1) else .035
                x = min(max(x, u0 + w), u1 - w)
                B.kasten(a, b, x - w, x + w, za, zb, v, v + .07, 'sprosse', ohne='ou' if st == 0 else 'oulr')
            for j in range(nw + 2):
                z, w = za + (zb - za) * j / (nw + 1), .06 if j in (0, nw + 1) else .035
                z = min(max(z, za + w), zb - w)
                B.kasten(a, b, u0, u1, z - w, z + w, v, v + .055, 'sprosse', ohne='lr' if st == 0 else 'oulr')

    def zug(ring, z0, z1, fenster, fuss=None, gurt=None, hang=None):
        """Mauerzug mit Fensterreihe und doppelter Gesimsplatte. fuss: Oberkante des Sockels, er reicht bis unter den Boden und tritt 12 cm vor. gurt: Oberkante eines glatten Bands in Höhe der Terrasse (hintere Flügel: ihr Fuß liegt am Hang verschieden tief, ein Sockel bis dort hinauf wäre eine sieben Meter hohe Fläche). hang = (Höhen der Straße, von, bis): an den Mauern von bis bis folgt der Sockel der Straße in Stufen von höchstens 8 m Länge; Fenster, deren Brüstung unter der Straße läge, werden gehoben oder entfallen; das Band endet, wo die Straße es erreicht"""
        for i, (a, b) in enumerate(zip(ring, ring[1:])):
            ls = fenster(i, a, b) if st < 2 else []
            am = hang is not None and hang[1] <= i < hang[2]
            bo = lambda u: strasse(hang[0], a[1] + (b[1] - a[1]) * u / math.dist(a, b))
            if am:
                neu = []
                for l in ls:
                    t = bo(l['u'])
                    z = l['z'] if l['z'] > t + .7 else math.ceil((t + .9) / .15) * .15
                    if l['z'] + l['h'] - z > 1.6:
                        neu.append(dict(l, z=z, h=l['z'] + l['h'] - z))
                ls = neu
            L = B.wand(a, b, z1, 'quader', ls, z0=z0, ecke=0., sockel=False)
            sprossen(a, b, ls)
            if am and st < 2:
                k = max(1, math.ceil(L / 8.))
                for j in range(k):
                    t, u0, u1 = bo(L * (j + .5) / k), L * j / k - (.12 if j == 0 else 0.), L * (j + 1) / k + (.12 if j == k - 1 else 0.)
                    top = round((t + .45) / .15) * .15
                    if z0 + .3 < top < z1 - 2.:
                        B.kasten(a, b, u0, u1, max(z0, top - 2.2), top, 0., .12, 'sockel', ohne='u', fase=.08)
                    if gurt is not None and t < gurt - 1.5:
                        B.kasten(a, b, u0, u1, gurt - .5, gurt, 0., .1, 'stein', fase=.06)
                continue
            if fuss is not None and st < 2:
                B.kasten(a, b, -.12, L + .12, z0, fuss, 0., .12, 'sockel', ohne='u', fase=.08)
            if gurt is not None and st < 2:
                B.kasten(a, b, -.1, L + .1, gurt - .5, gurt, 0., .1, 'stein', fase=.06)
        if st < 2:
            B.profil(ring, [(0, z1 - 1.5), (.22, z1 - 1.4), (.22, z1 - .95), (.12, z1 - .9), (.12, z1 - .5), (.5, z1 - .3), (.5, z1), (-.5, z1 + .02)] if st == 0 else [(0, z1 - 1.5), (.22, z1 - .9), (.5, z1 - .3), (.5, z1), (-.5, z1 + .02)], 'stein', zu=False)

    # vordere Flügel: hohe Fenster zum Becken und zum Fluss, an der Westflanke (hier läuft die Strecke) Fenster über einem hohen Sockel
    zug(VORN_W[:10], -9., ZF, lambda i, a, b: reihe(a, b, .9, 2.7, 6.6, 6.4) if i in (0, 8) else [hoch(math.dist(a, b) / 2, .9, 2.2, 6.6)] if math.dist(a, b) > 4 else [], fuss=.45)
    zug([VORN_W[10], VORN_W[0]], -9., ZF, lambda i, a, b: reihe(a, b, 5.4, 2.5, 5.6, 5.9) + reihe(a, b, .9, 1.5, 1.7, 5.9), fuss=.45, hang=(HANG_W, 0, 1))
    zug(VORN_O, -9., ZF, lambda i, a, b: reihe(a, b, .9, 2.7, 6.6, 6.4) if i in (0, 6, 9) else [hoch(math.dist(a, b) / 2, .9, 2.2, 6.6)] if math.dist(a, b) > 4 else [], fuss=.45, hang=(HANG_O, 8, 10))
    zug([HINTEN_W[-1], HINTEN_W[0]], -4., ZH, lambda i, a, b: reihe(a, b, 10.6, 2.5, 5.6, 5.9), gurt=7.1, hang=(HANG_W, 0, 1))
    zug(HINTEN_W[9:], 1., ZH, lambda i, a, b: reihe(a, b, 9.2, 2.7, 5.8, 8.), gurt=7.1)
    zug(HINTEN_O[1:4], 1., ZH, lambda i, a, b: reihe(a, b, 9.6, 2.7, 5.8, 8.), gurt=7.1, hang=(HANG_O, 0, 1))
    for w in (HINTEN_W[:2], HINTEN_O[:2]):  # Rückstufe über den vorderen Flügeln, zur Treppe hin bis auf den Boden
        zug(w, ZF - .1, ZH, lambda i, a, b: [])
    for a, b in (((-28.6, 3.4), (-18.7, 3.4)), ((18.5, 3.4), (28.2, 3.4))):
        B.wand(a, b, ZF, 'quader', [], z0=-2., ecke=0., sockel=False)
    # Wände des Säulenhofs: Pfeilervorlagen und dunkle hohe Türen dazwischen
    tuer = lambda u, h=8.6: dict(u=u, z=ZD + .15, b=2.2, h=h, bogen='recht', fuell='dunkel', gewaende='stein', rahmen=.18, tief=.5)
    for a, b in (((-18.7, 3.4), (-18.7, 35.5)), ((18.5, 35.2), (18.5, 3.4))):
        L = math.dist(a, b)
        B.wand(a, b, ZH, 'quader', [tuer(L * (i + .5) / 8) for i in range(1, 7)] if st < 2 else [], z0=0., ecke=0., sockel=False)
        for i in range(1, 8) if st == 0 else ():
            B.kasten(a, b, L * i / 8 - .55, L * i / 8 + .55, ZD, ZH - 1.5, 0., 1.1, 'stein', ohne='uo')
    for ring in (HINTEN_W[2:10], HINTEN_O[3:]):
        for a, b in zip(ring, ring[1:]):
            B.wand(a, b, ZH, 'quader', [], z0=ZD - 1., ecke=0., sockel=False)
    # Dächer
    zf, zh = ZF, ZH
    N.flaeche([(x, y, zf) for x, y in VORN_W], 'dach')
    N.flaeche([(x, y, zf) for x, y in VORN_O], 'dach')
    for p in ([(-73.3, 3.4), (-18.7, 3.4), (-18.7, 58.4), (-20.2, 60.1), (-73., 72.6)], [(-18.7, 35.5), (-13.4, 35.5), (-9.3, 39.3), (-9.2, 45.1), (-10.6, 50.8), (-13.8, 52.9), (-18.7, 58.4)],
              [(18.5, 3.4), (84.9, 3.4), (78.6, 35.9), (26.8, 48.7), (18.5, 45.9)], [(13.5, 45.4), (9.3, 40.8), (13.6, 35.3), (18.5, 35.2), (18.5, 45.9)]):
        N.flaeche([(x, y, zh) for x, y in p], 'dach')
    if st < 2:  # flache Oberlichter
        for x0, y0, x1, y1, z in ((-66, -40, -44, -34, zf), (-66, -28, -36, -22, zf), (-66, -14, -36, -8, zf), (36, -28, 80, -22, zf), (36, -14, 78, -8, zf), (-66, 14, -28, 22, zh), (-66, 32, -28, 40, zh), (28, 12, 74, 20, zh)):
            N.quader(x0, y0, z, x1, y1, z + 1.1, 'glasdach', ohne='u')
    # Säulenhof: Terrasse, U aus glatten Säulen, Deckenplatte mit dunkler Untersicht
    N.flaeche([(-18.7, 7., ZD), (18.5, 7., ZD), (18.5, 46., ZD), (-18.7, 52., ZD)], 'platten')
    B.wand((-18.7, 7.), (18.5, 7.), ZD, 'quader', [], z0=-1., ecke=0., sockel=False)
    n = (14, 8, 5)[st]
    for x, y in [(-13.8 + 3.93 * i, 31.8) for i in range(8)] + [(s, 7.6 + 4.03 * i) for s in (-13.8, 13.7) for i in range(6)]:
        N.dreh([(.66, ZD), (.6, ZH - 1.7)] if st else [(.66, ZD), (.64, ZD + 6), (.58, ZH - 1.7)], 'stein', n=n, mitte=(x, y), zu=False)
        for z in (ZD + 3.1, ZD + 6.2, ZD + 9.3) if st == 0 else ():  # Lagerfugen der Trommeln
            N.dreh([(.65, z - .03), (.668, z), (.65, z + .03)], 'fuge', n=n, mitte=(x, y), zu=False)
    for x, y, w in ((-8., 48.6, 20), (-4.8, 47., 15), (-1.4, 45.8, 9), (2.1, 44.9, 3), (5.9, 44.5, -2), (9.5, 44.4, -3)):  # Pfeiler zur Avenue hin
        m = N.marke()
        N.quader(x - .45, y - .8, ZD - 1., x + .45, y + .8, ZH - 1.6, 'stein', ohne='uo')
        N.drehe(-w, um=(x, y), ab=m)
    zu, innen = ZH - 1.7, [(-13., 7.), (-13., 31.1), (12.9, 31.1), (12.9, 7.)]
    for p in ([(-18.7, 7.), (-13., 7.), (-13., 48.), (-18.7, 48.)], [(12.9, 7.), (18.5, 7.), (18.5, 45.), (12.9, 45.)], [(-13., 31.1), (12.9, 31.1), (12.9, 45.2), (-13., 49.)]):
        N.flaeche([(x, y, ZH) for x, y in p], 'dach')
        N.flaeche([(x, y, zu) for x, y in p[::-1]], 'decke')
    for a, b in [((-18.7, 7.), (-13., 7.))] + list(zip(innen, innen[1:])) + [((12.9, 7.), (18.5, 7.)), ((13.5, 45.4), (7., 44.2)), ((7., 44.2), (1., 44.7)), ((1., 44.7), (-6., 47.2)), ((-6., 47.2), (-10.6, 50.8))]:
        B.wand(a, b, ZH, 'stein', [], z0=zu, ecke=0., sockel=False)
        if st < 2:
            B.kasten(a, b, -.35, math.dist(a, b) + .35, ZH - .45, ZH, 0., .4, 'stein')
    if st < 2:  # doppelläufige Treppe vor der Terrassenmauer, Brüstung als schräge Platte
        for s in (-1, 1):
            for y0, y1, x0, z0, x1, z1 in ((5.2, 7., 9.4, ZD, 3.4, 3.3), (3.4, 5.2, 3.4, 3.3, 9.4, .1)):
                k = 11 if st == 0 else 3
                for i in range(k):
                    xa, xb = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k
                    z = z0 + (z1 - z0) * (i + .5) / k
                    a, b = sorted((s * xa, s * xb))
                    N.quader(a, y0, -.5, b, y1, z, 'stein', ohne='u')
                p = [(s * x0, y0, z0 + 1.), (s * x0, y0, -.5), (s * x1, y0, -.5), (s * x1, y0, z1 + 1.)]
                q = [(x, y - .3, z) for x, y, z in p]
                N.flaeche(q if (x1 - x0) * s > 0 else q[::-1], 'quader')
                N.flaeche(p[::-1] if (x1 - x0) * s > 0 else p, 'quader')
                o = [q[0], q[3], p[3], p[0]]
                N.flaeche(o if (x1 - x0) * s > 0 else o[::-1], 'stein')
                for x, z, r in ((s * x0, z0 + 1., (x0 - x1) * s), (s * x1, z1 + 1., (x1 - x0) * s)):  # Stirnseiten
                    e = [(x, y0 - .3, -.5), (x, y0, -.5), (x, y0, z), (x, y0 - .3, z)]
                    N.flaeche(e if r > 0 else e[::-1], 'stein')
        N.quader(-3.4, 3.1, -.5, 3.4, 7., 3.3, 'stein', ohne='u')
        N.quader(-1.1, 6.1, -.5, 1.1, 8., ZD + 1.6, 'stein', ohne='u')  # Sockel der France
        N.dreh([(.05, ZD + 3.), (.04, ZD + 11.4), (0, ZD + 12.)], 'bronze', n=5, mitte=(.95, 6.9), zu=False)
    # Vorplatz mit Becken, breite Stufen hinab zum Fluss
    x0, x1 = -28.5, 28.2
    N.flaeche([(x0, -47., .1), (x1, -47., .1), (x1, 7., .1), (x0, 7., .1)], 'platten')
    N.flaeche([(-27., -47., -2.2), (27., -47., -2.2), (27., -47., .1), (-27., -47., .1)], 'platten')  # oberste Stufe
    if st < 2:
        for a, b, c, d in ((-12.2, -41.2, 12., -40.5), (-12.2, -9., 12., -8.3), (-12.2, -40.5, -11.5, -9.), (11.3, -40.5, 12., -9.)):
            N.quader(a, b, 0., c, d, .6, 'stein', ohne='u')
        for x, y in [(s * 17.9, y) for s in (-1, 1) for y in (-8.7, -14.7, -20.8, -26.8, -32.8)]:
            N.quader(x - .45, y - .45, 0., x + .45, y + .45, 1.1, 'stein', ohne='u')
        for x in (-12.1, 11.7, -18., 18.):
            N.quader(x - .6, -41.5, 0., x + .6, -38.6, 1.8, 'stein', ohne='u')
    N.flaeche([(-11.6, -40.6, .14), (11.4, -40.6, .14), (11.4, -8.9, .14), (-11.6, -8.9, .14)], 'becken')  # das Becken steht seit Jahrzehnten meist leer: heller, fleckiger Boden
    if st == 0:  # 32 Stufen zu 17,5 cm; alle Tritte und alle Setzstufen liegen je in einem Stück im Atlas, sonst bekommt jeder schmale Tritt eigene Ränder und die Treppe flimmert
        k, pt, ps = 32, M.plan((0, 0, 1)), M.plan((0, -1, 0))
        for i in range(k):
            y0, y1, z = -47. - 11. * i / k, -47. - 11. * (i + 1) / k, .1 - 5.6 * (i + 1) / k
            N.flaeche([(-27., y1, z), (27., y1, z), (27., y0, z), (-27., y0, z)], 'platten', plan=pt)
            N.flaeche([(-27., y1, z - 5.6 / k), (27., y1, z - 5.6 / k), (27., y1, z), (-27., y1, z)], 'platten', plan=ps)
    else:  # weiter weg eine schräge Fläche, die Stufen sind hineingebacken
        N.flaeche([(-27., -58., -5.5), (27., -58., -5.5), (27., -47., .1), (-27., -47., .1)], 'platten')
    for s in (-1, 1):  # Wangen
        N.flaeche([(s * 27., -58., -8.), (s * 27., -47., -8.), (s * 27., -47., .1), (s * 27., -58., -5.5)][::s], 'platten')
        if st == 0:  # der Keil über den Tritten ist auch von der Treppe aus zu sehen
            N.flaeche([(s * 26.97, -58., -5.5 - 5.6 / 32), (s * 26.97, -58., -5.5), (s * 26.97, -47., .1), (s * 26.97, -47., .1 - 5.6 / 32)][::s], 'platten')
    N.flaeche([(-27., -58., -8.), (27., -58., -8.), (27., -58., -5.5 - (5.6 / 32 if st == 0 else 0.)), (-27., -58., -5.5 - (5.6 / 32 if st == 0 else 0.))], 'platten')
    return N


def palais_tokyo(lib, aus):
    NORD = 342.
    LAT, LON = versetzt(48.86419, 2.2972, NORD, -3.1, 0.)
    M = Mal('palais-de-tokyo', lib, aus, name='Palais de Tokyo', gross=2.8, atlas=(2048, 1024, 512), orm=True, glatt=30.)
    # glatte helle Kalksteinplatten von 1937 (Foto: Farbton 41, Sättigung 17 %, Helligkeit 212); die verwitterte Kachel large_sandstone_blocks_01 sah in der Welt fleckig wie ein Tarnmuster aus
    def lagen(k, c):  # Plattenlagen von 92 cm (eine Reihe der Kachel bei 4,6 m Breite): jede zweite Lage eine Spur dunkler, an jeder Lagerfuge ein dunkler Strich. So liest man die Schichtung auch aus 30 m, wo die feine Fuge der Kachel längst unter einem Bildpunkt liegt
        c = k.mix(k.mal(k.math('GREATER_THAN', k.math('FRACT', k.math('DIVIDE', k.y, 1.84)), .5), .08), c, (.40, .355, .28))
        return k.mix(k.mal(k.math('LESS_THAN', k.math('FRACT', k.math('DIVIDE', k.y, .92)), .1), .24), c, (.29, .255, .20))

    kalk(M, bronze=lambda n: M.farbton(n, (.05, .055, .045), rau=.5, schmutz=.5, var=.2, streifen=.5, kante=0, dichte=2.),
         quader=lambda n: M.foto(n, 'sandstone_blocks_08', 4.6, einfarbig=True, hell=.60, farbe=(1.15, 1., .76), schmutz=.22, var=.09, streifen=.28, patina=.05, kante=.01, dreck=(.24, .205, .155), mehr=lagen),
         # Fensterglas: heller und blauer als das Kirchenglas, damit der gespiegelte Himmel zu sehen ist und die Stahlsprossen sich davor abheben
         glas=lambda n: M.farbton(n, (.075, .105, .14), rau=.06, schmutz=.15, var=.25, streifen=.1, kante=0, glanz=1., dichte=.8))
    M.farbton('sprosse', (.10, .105, .10), rau=.45, schmutz=.3, var=.1, streifen=.2, kante=0, dichte=.6)
    M.foto('sockel', 'sandstone_blocks_08', 4.6, einfarbig=True, hell=.47, farbe=(1.12, 1., .79), schmutz=.5, var=.1, streifen=.4, moos=.06, patina=.08, kante=.012, dreck=(.20, .175, .135))
    M.foto('platten', 'sandstone_blocks_08', 2.4, einfarbig=True, hell=.46, farbe=(1.08, 1., .85), schmutz=.45, var=.1, streifen=0, kante=0, dreck=(.2, .18, .145))
    M.farbton('fuge', (.27, .235, .18), rau=.95, schmutz=.3, var=.1, streifen=0, kante=0, dichte=.4)
    M.farbton('decke', (.30, .27, .22), rau=.9, schmutz=.3, var=.1, streifen=0, kante=0, dichte=.4)
    M.farbton('glasdach', (.20, .23, .245), rau=.25, schmutz=.35, var=.15, streifen=.2, kante=0, dichte=.5)
    M.farbton('becken', (.50, .485, .44), rau=.85, schmutz=.55, var=.16, streifen=0, kante=.01, dichte=.5, dreck=(.20, .20, .17))
    for st in (0, 1, 2):
        N, F, D = tokyoform(M, 'tokyo%d' % st, st), Figuren(M, 'stein', (420, 90, 0)), Figuren(M, 'bronze', (1500, 300, 0))
        D.figur(0., 7., ZD + 1.6, 7.2, 0.)
        for s in (-1, 1):  # große Reliefs von Janniot neben der Treppe und an der Terrassenmauer: Figuren halb in der Wand
            for j, (z, h, n) in enumerate(((.6, 3.4, 5), (4.3, 3.3, 5), (7.9, 3.3, 4))):
                for i in range(n):
                    F.figur(s * (23.6 + (i - (n - 1) / 2) * 1.75), 3.35, z + .25 * (i % 2), h, (17 * i + 40 * j) % 50 - 25, 1.35)
            for i in range(5):
                F.figur(s * (10.6 + i * 1.6), 6.95, .9 + .3 * (i % 2), 3.7, 23 * i % 60 - 30, 1.4)
        M.stufe(st, [N, F.netz(st), D.netz(st)])
    w = welt(LAT, LON, NORD)
    aussen = [(-74.5, -48), (-28, -48), (-28, -58.5), (28, -58.5), (28, -48), (74, -48), (91.5, -40), (91.5, -25), (80, 37), (26, 50), (7, 44.5), (-10, 52), (-20, 61.5), (-74.5, 74)]
    hof = [(-28.4, -46.9), (28.1, -46.9), (28.1, 6.9), (-28.4, 6.9)]
    M.fertig(LAT, LON, NORD, wikidata='Q1549842', name_lokal='Palais de Tokyo', deckt=['palais-de-tokyo', 'musee-d-art-moderne-de-paris'], sicht=1500, hoehe=37.6,
             eben=[dict(ring=[w(*p) for p in hof], hoehe=37.6, rand=.5, saum=3.), dict(ring=[w(*p) for p in ((-18.4, 8.), (18.2, 8.), (18.2, 45.), (-18.4, 51.))], hoehe=43.6, rand=0., saum=6.)],
             eigen=[[w(*p) for p in ((-28.6, -57.), (28.2, -57.), (28.2, 7.), (18.4, 7.), (18.4, 45.), (-18.6, 51.), (-18.6, 7.), (-28.6, 7.))]], grund=[w(*p) for p in aussen])



# ---------- Grand Palais ----------
class Glasdach:
    """Gewölbte Glasfläche mit Eisenrippen: S(u, t, h) gibt den Punkt, u entlang, t von 0 bis 1 quer über die Wölbung, h Meter über dem Glas"""

    def __init__(self, B, glas='glasdach', eisen='eisen'):
        self.B, self.N, self.g, self.e = B, B.N, glas, eisen

    def bau(self, S, us, nt, dreh=1, fein=(), stark=(), quer=(), w=.05, W=.28):
        f, ts = self.N.flaeche, [i / nt for i in range(nt + 1)]
        q = lambda p, m: f(p[::dreh], m)
        for a, b in zip(us, us[1:]):
            for c, d in zip(ts, ts[1:]):
                q([S(a, c, 0), S(b, c, 0), S(b, d, 0), S(a, d, 0)], self.g)
        for l, br, h in ((fein if self.B.st == 0 else (), w, .06), (stark if self.B.st < 2 else (), W, .22)):
            for u in l:
                for c, d in zip(ts, ts[1:]):
                    q([S(u - br, c, h), S(u + br, c, h), S(u + br, d, h), S(u - br, d, h)], self.e)
                    if br > .1 and self.B.st == 0:
                        q([S(u - br, c, 0), S(u - br, c, h), S(u - br, d, h), S(u - br, d, 0)], self.e)
                        q([S(u + br, c, h), S(u + br, c, 0), S(u + br, d, 0), S(u + br, d, h)], self.e)
        for t, br in quer if self.B.st < 2 else ():
            for a, b in zip(us, us[1:]):
                q([S(a, t - br, .16), S(b, t - br, .16), S(b, t + br, .16), S(a, t + br, .16)], self.e)


def reihe(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


GX, GY, HS = 46., 114., 18.2  # halbe Breite und Länge des Steinrings, Oberkante des Hauptgesimses


def grandform(M, name, st):
    B = Bau(M, name, st, hoch=1.2)
    N, U = B.N, -3.
    fe = lambda u, z, b, h, **k: rund(u, z, b, h, rahmen=.28, **k)

    def halle(a, b, n):
        """Säulenreihe vor zurückliegender Wand auf hohem Sockel, darüber Gebälk und Balustrade"""
        L = math.dist(a, b)
        P = B.lage(a, b)
        w = L / n
        N.flaeche([P(0, U, 0), P(L, U, 0), P(L, 4.4, 0), P(0, 4.4, 0)], 'quader')
        if st < 2:
            B.kasten(a, b, 0, L, 3.9, 4.4, 0., .3, 'stein', ohne='lr')
        ia, ib = P(0, 0, -3.6)[:2], P(L, 0, -3.6)[:2]
        N.flaeche([P(0, 4.4, 0), P(L, 4.4, 0), P(L, 4.4, -3.6), P(0, 4.4, -3.6)], 'stein')
        B.wand(ia, ib, 15.2, 'quader', [fe(w * (i + .5), 5.6, 1.9, 4.6) for i in range(n)] if st < 2 else [], z0=4.4, ecke=0.)
        if st < 2:
            B.kasten(ia, ib, 0, L, 12.3, 14.6, 0., .1, 'mosaik', ohne='lr')
        for i in range(n + 1):
            x, y, _ = P(min(max(w * i, .8), L - .8), 0, -.75)
            saeule(B, x, y, 4.4, 10.8, .62, art='korinth', schlicht=True)
        N.flaeche([P(L, 15.2, 0), P(0, 15.2, 0), P(0, 15.2, -3.6), P(L, 15.2, -3.6)], 'stein')
        oben(a, b)

    def oben(a, b):
        L, P = math.dist(a, b), B.lage(a, b)
        gebaelk(B, [a, b], 15.2, HS - 15.2, .95, zu=False, zahn=False)
        N.flaeche([P(0, HS, 0), P(L, HS, 0), P(L, HS + .3, -6.), P(0, HS + .3, -6.)], 'dach')
        balustrade(B, [P(0, 0, -.3)[:2], P(L, 0, -.3)[:2]], HS, 1.3, zu=False, feld=4.)

    def mauer(a, b, n, tor=False):
        """Wandfeld mit Bogenfenstern oben und Rechteckfenstern unten, flache Wandpfeiler"""
        front(B, a, b, 0, 15.2, 'quader', n, lambda i, u: [eckig(u, 1.4, 1.7, 2.), fe(u, 5.8, 2.1, 5.)], pfeiler=1., vor=.35, boden=True, offen=True, pmat='stein')
        if st < 2:
            B.kasten(a, b, 0, math.dist(a, b), 4., 4.5, 0., .4, 'stein', ohne='lr')
        oben(a, b)

    # Ostfront an der Avenue: zwei lange Säulenreihen, dazwischen das Portal
    halle((GX, -98.), (GX, -32.4), 16)
    halle((GX, 32.4), (GX, 98.), 16)
    for s in (-1, 1):
        # Türme des Portals mit gestaffelten Vorlagen und Figurengruppen
        for x1, y0, y1, z in ((51.6, 18., 32.4, 22.4), (54.2, 21.6, 29.2, 19.4)):
            p = sorted((s * y0, s * y1))
            N.quader(GX - 6., p[0], U, x1, p[1], z, 'quader', ohne='u')
            r = [(GX - 6., p[1]), (GX - 6., p[0]), (x1, p[0]), (x1, p[1])]
            if x1 < 52:
                gebaelk(B, r, 19.6, 2.8, 1.1, zahn=False)
            else:
                gebaelk(B, r[1:], 16.4, 2.4, .8, zu=False, zahn=False)
        if st < 2:
            for y in (19.1, 31.3):  # Säulen an den Ecken der Türme
                saeule(B, 52.6, s * y, 4.4, 12., .7)
                N.quader(51.5, s * y - 1.2, U, 53.8, s * y + 1.2, 4.4, 'quader', ohne='u')
                N.quader(51.5, s * y - 1.1, 16.4, 53.7, s * y + 1.1, 19.4, 'stein')
    a, b = (48., -18.), (48., 18.)
    B.wand(a, b, 19.6, 'quader', [rund(18. + d, .3, 5.6, 9.4, fuell='dunkel', gewaende='stein', rahmen=.6, tief=2.) for d in (-11., 0., 11.)] if st < 2 else [], ecke=0.)
    gebaelk(B, [a, b], 19.6, 2.8, 1.1, zu=False, zahn=False)
    N.quader(41., -18., 22.3, 48.2, 18., 25.2, 'stein', ohne='u')
    for y in (-16.6, -5.5, 5.5, 16.6) if st < 2 else ():  # gekuppelte Säulen vor den Pfeilern
        for d in (-.95, .95):
            saeule(B, 50.2, y + d, 3., 15., .68)
        N.quader(48., y - 2., U, 51.4, y + 2., 3., 'quader', ohne='u')
        gebaelk(B, [(48., y - 1.9), (51.2, y - 1.9), (51.2, y + 1.9), (48., y + 1.9)], 18., 1.7, .5, zu=False, zahn=False)
        N.flaeche([(48., y - 1.9, 19.7), (51.2, y - 1.9, 19.7), (51.2, y + 1.9, 19.7), (48., y + 1.9, 19.7)], 'stein')
        N.flaeche([(48., y - 1.9, 18.), (48., y + 1.9, 18.), (51.2, y + 1.9, 18.), (51.2, y - 1.9, 18.)], 'stein')
    for i in range((9, 3, 1)[st]):  # Freitreppe
        N.quader(48., -17.9, U, 58. - 5.4 * i / (9, 3, 1)[st], 17.9, .15 * 9 * (i + 1) / (9, 3, 1)[st], 'stein', ohne='un' if st else 'u')
    # Ecken im Osten: schräge Vorhalle, darauf das Viergespann
    for s in (-1, 1):
        k = [(GX, 98.), (GX, 102.5), (36.5, 111.6), (32., 111.6)]
        ls = [tuple(p) for p in zip(k, k[1:])] if s > 0 else [((q[0], -q[1]), (p[0], -p[1])) for p, q in zip(k, k[1:])]
        for i, (a, b) in enumerate(ls):
            L = math.dist(a, b)
            B.wand(a, b, 15.2, 'quader', [rund(L / 2, .3, 4.6, 7.6, fuell='dunkel', gewaende='stein', rahmen=.5, tief=1.4)] if i == 1 and st < 2 else [], ecke=0.)
            gebaelk(B, [a, b], 15.2, HS - 15.2, .95, zu=False, zahn=False)
            if i == 1:
                for u in (.9, L - .9, 2.7, L - 2.7) if st < 2 else ():
                    x, y, _ = B.lage(a, b)(u, 0, 1.)
                    saeule(B, x, y, 3.2, 12., .62)
                for u in (1.8, L - 1.8):
                    B.kasten(a, b, u - 1.9, u + 1.9, U, 3.2, 0., 1.9, 'quader', ohne='u')
                    B.kasten(a, b, u - 1.8, u + 1.8, 15.2, HS, 0., 1.8, 'stein')
                B.kasten(a, b, 1.2, L - 1.2, HS, 20.8, -6.5, .6, 'stein', ohne='u')
        N.flaeche([(p[0], s * p[1], HS + .05) for p in (k + [(32., 98.)])[::s]], 'dach')
    # Nord- und Südfront in flachem Bogen, Westseite
    bogen = lambda x: 111.6 + 6.4 * (1 - (x / 32.) ** 2)
    xs = reihe(32., -32., 9)
    for x0, x1 in zip(xs, xs[1:]):
        for s in (-1, 1):
            a, b = (x0, s * bogen(x0)), (x1, s * bogen(x1))
            mauer(*((a, b) if s > 0 else (b, a)), 2)
    for s in (-1, 1):
        e = [(-32., 111.6), (-GX, 111.6), (-GX, 51.)]
        for (p, q), n in zip(zip(e, e[1:]), (3, 14)):
            a, b = (p, q) if s > 0 else ((q[0], -q[1]), (p[0], -p[1]))
            mauer(a, b, n)
    mauer((-GX, 51.), (-108., 51.), 14)
    mauer((-108., -51.), (-GX, -51.), 14)
    # Dächer: flacher Rand, Glastonne mit runden Enden, Quertonne, Vierungskuppel
    G = Glasdach(B)
    N.flaeche([(x, y, HS + .12) for x, y in ((41., -97.), (45., -97.), (45., 97.), (35.8, 111.), (22., 114.4), (0., 117.4), (-22., 114.4), (-35., 111.), (-45., 111.), (-45., -111.), (-35., -111.), (-22., -114.4), (0., -117.4), (22., -114.4), (35.8, -111.))], 'dach')
    N.flaeche([(x, y, HS + .3) for x, y in ((-40., -50.), (-40., 50.), (-108., 50.), (-108., -50.))], 'dach')
    A, H, Z, YE, EE = 25.5, 16.5, 20.5, 82., 24.
    th = lambda t: math.pi * t
    tonne = lambda y, t, h: ((A + h) * math.cos(th(t)), y, Z + (H + h) * math.sin(th(t)))
    n = (12, 10, 6)[st]
    G.bau(tonne, reihe(-YE, YE, 1 if st == 2 else 4), n, 1, fein=reihe(-YE, YE, 124), stark=reihe(-YE, YE, 20), quer=[(t, .004) for t in (.12, .25, .38, .62, .75, .88)])
    for s in (-1, 1):  # Viertelkugeln an den Enden
        ende = lambda p, t, h, s=s: ((A + h) * math.cos(math.pi / 2 * t) * math.cos(p), s * (YE + (EE + h) * math.cos(math.pi / 2 * t) * math.sin(p)), Z + (H + h) * math.sin(math.pi / 2 * t))
        us = reihe(0., math.pi, (18, 12, 6)[st])
        G.bau(ende, us, n // 2, s, fein=reihe(0., math.pi, 54), stark=reihe(0., math.pi, 9), quer=[(.3, .008), (.6, .008)], w=.002, W=.011)
        # schräge Glasdächer über den Seitenschiffen
        seite = lambda y, t, h, s=s: (s * (39.5 - 15. * t), y, HS + .4 + 4.4 * t + h)
        G.bau(seite, reihe(-YE - 6., YE + 6., 2), 1, s, fein=reihe(-YE - 6., YE + 6., 90), stark=reihe(-YE - 6., YE + 6., 22), W=.14)
        N.flaeche([(s * 24.5, -YE - 6., HS), (s * 24.5, YE + 6., HS), (s * 24.5, YE + 6., 22.95), (s * 24.5, -YE - 6., 22.95)][::s], 'eisen')
    quer = lambda x, t, h: (x, -(18. + h) * math.cos(th(t)), Z + 1.5 + (15.6 + h) * math.sin(th(t)))
    G.bau(quer, reihe(-GX, 43.5, 2), n, 1, fein=reihe(-GX, 43.5, 62), stark=reihe(-GX, 43.5, 10), quer=[(t, .005) for t in (.2, .35, .65, .8)])
    west = lambda x, t, h: (x, -(15. + h) * math.cos(th(t)), HS + .4 + (11. + h) * math.sin(th(t)))
    G.bau(west, reihe(-107., -GX, 2), n, 1, fein=reihe(-107., -GX, 40), stark=reihe(-107., -GX, 7), quer=[(t, .005) for t in (.25, .75)])
    # Bogenfeld der Quertonne zur Avenue: Glas mit Strahlenrippen, breiter Bogenrand
    k = (18, 10, 6)[st]
    pb = lambda r, t, x: (x, r * math.cos(math.pi * t), Z + 1.5 + r * 15.6 / 18. * math.sin(math.pi * t))
    for i in range(k):
        t0, t1 = i / k, (i + 1) / k
        N.flaeche([pb(0., 0, 43.4), pb(17., t0, 43.4), pb(17., t1, 43.4)], 'glasdach')
        N.flaeche([pb(17., t0, 44.6), pb(19., t0, 44.6), pb(19., t1, 44.6), pb(17., t1, 44.6)], 'zink')
        N.flaeche([pb(19., t0, 44.6), pb(19., t0, 42.), pb(19., t1, 42.), pb(19., t1, 44.6)], 'zink')
        N.flaeche([pb(17., t0, 42.), pb(19., t0, 42.), pb(19., t1, 42.), pb(17., t1, 42.)][::-1], 'zink')
        if st < 2:
            N.flaeche([pb(17., t0, 43.4), pb(17., t0, 44.6), pb(17., t1, 44.6), pb(17., t1, 43.4)], 'zink')
    if st < 2:
        for i in range(1, 12):
            t, d = i / 12, .008
            N.flaeche([pb(4., t - d * 3, 43.55), pb(17., t - d, 43.55), pb(17., t + d, 43.55), pb(4., t + d * 3, 43.55)], 'eisen')
        for r in (4., 10.5):
            for i in range(k):
                N.flaeche([pb(r - .2, i / k, 43.6), pb(r + .2, i / k, 43.6), pb(r + .2, (i + 1) / k, 43.6), pb(r - .2, (i + 1) / k, 43.6)], 'eisen')
    for x, a_, z_, h_ in ((-GX - .4, 18., Z + 1.5, 15.6), (-107., 15., HS + .4, 11.)):  # Giebel der Quertonnen nach Westen
        N.flaeche([(x, a_ * math.cos(math.pi * i / k), z_ + h_ * math.sin(math.pi * i / k)) for i in range(k + 1)][::-1], 'zink')
    B.wand((-108., 51.), (-108., -51.), HS, 'quader', [], z0=U, ecke=0.)
    prof = [(20., 33.6), (19.6, 36.4), (17.6, 39.6), (14., 42.4), (9.6, 44.6), (5.4, 45.9)]
    kup = lambda p, t, h: (lambda r, z: ((r + h) * math.cos(p), (r + h) * math.sin(p), z + h * .6))(*[(1 - (q := min(t * 5, 4.9999)) % 1) * prof[int(q)][j] + q % 1 * prof[int(q) + 1][j] for j in (0, 1)])
    G.bau(kup, reihe(0., 2 * math.pi, (32, 16, 10)[st]), 5, 1, fein=reihe(0., 2 * math.pi, 96), stark=reihe(0., 2 * math.pi, 16), quer=[(.4, .012), (.8, .012)], w=.0025, W=.016)
    m = (24, 14, 8)[st]
    N.dreh([(19.6, 29.), (20.4, 33.2), (20.7, 33.6), (20.7, 34.2), (19.7, 34.3)], 'zink', n=m, zu=False)
    N.dreh([(5.6, 45.7), (5.9, 46.), (5.9, 46.5), (4.6, 46.6), (4.6, 49.6), (5.4, 49.9), (5.4, 50.4), (4., 51.2), (2.9, 52.8), (2.1, 54.2), (2.1, 55.6), (2.5, 55.9), (1.5, 57.), (.7, 58.6), (.25, 60.6), (0, 61.4)] if st < 2 else [(5.7, 45.7), (5., 50.4), (2.2, 54.), (2.2, 56.), (0, 61.4)], 'zink', n=(16, 10, 6)[st], zu=False)
    if st == 0:
        for i in range(16):  # Fensterchen der Laterne
            w = 2 * math.pi * i / 16 + math.pi / 16
            c, q = math.cos(w), math.sin(w)
            N.flaeche([(4.58 * c - e * q, 4.58 * q + e * c, z) for e, z in ((-.55, 46.9), (.55, 46.9), (.55, 49.3), (-.55, 49.3))], 'dunkel')
    if st < 2:  # Mast mit Trikolore
        N.dreh([(.09, 61.), (.06, 69.)], 'zink', n=5, zu=False)
        for i, mat in enumerate(('blau', 'weiss', 'rot')):
            p = [(0., .1 + 1.3 * i, 66.2 - .1 * i), (0., 1.4 + 1.3 * i, 66.1 - .1 * i), (0., 1.4 + 1.3 * i, 68.7 - .1 * i), (0., .1 + 1.3 * i, 68.8 - .1 * i)]
            N.flaeche(p, mat)
            N.flaeche(p[::-1], mat)
    return N


def grand_palais(lib, aus):
    import mark_berlin as T
    NORD = 4.3
    LAT, LON = versetzt(48.86614, 2.31247, NORD, 9., 1.)
    M = Mal('grand-palais', lib, aus, name='Grand Palais', gross=2.8, atlas=(2048, 1024, 512), orm=True, glatt=30.)
    kalk(M)
    docken(M, hell=.52, farbe=(1.13, 1., .79))
    M.farbton('glasdach', (.115, .165, .215), rau=.16, schmutz=.25, var=.16, streifen=.2, kante=0, glanz=.8, dichte=.4)
    M.farbton('eisen', (.36, .42, .415), rau=.5, schmutz=.35, var=.1, streifen=.3, kante=0, dichte=.4)
    M.farbton('zink', (.27, .345, .335), rau=.5, schmutz=.4, var=.14, streifen=.45, kante=0, dichte=.6)
    M.farbton('mosaik', (.34, .235, .12), rau=.6, schmutz=.3, var=.35, streifen=.1, kante=0, dichte=.8)
    M.farbton('kupfer', (.17, .345, .275), rau=.55, schmutz=.6, var=.16, streifen=.7, kante=0, dichte=2.)
    for n, f in (('blau', (.012, .03, .16)), ('weiss', (.7, .7, .7)), ('rot', (.42, .02, .025))):
        M.farbton(n, f, rau=.8, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.3)
    pferde = [] if getattr(M, 'probe', False) else T.standbilder(M)
    for st in (0, 1, 2):
        N, F, Q = grandform(M, 'grand%d' % st, st), Figuren(M, 'stein', (320, 70, 0)), M.netz('gespanne%d' % st)
        for s in (-1, 1):
            for x, y, z, h in ((52.6, 23.4, 19.4, 5.2), (52.9, 25.4, 19.4, 6.4), (52.6, 27.4, 19.4, 5.2), (53.6, 23., 4.6, 4.4), (54.6, 25.4, 4.6, 5.), (53.6, 27.8, 4.6, 4.4), (49.6, 20., 22.4, 4.2), (49.6, 30.4, 22.4, 4.2)):
                F.figur(x, s * y, z, h, 90., 1.2)
            for i in range(17):  # Figuren zwischen den Säulen auf der Balustrade
                if i % 4 == 2:
                    F.figur(GX - .5, s * (34. + 3.9 * i), HS + 1.4, 3.1, 90.)
            for j, (ob, n) in enumerate(pferde):  # Viergespann, Blick schräg zur Ecke hinaus
                if st < 2:
                    m = Q.marke()
                    Q.aus(M.dezimiere(ob, n[st + 0] // 2, 'g%d_%d_%d' % (st, s, j)), 'kupfer')
                    w = math.radians(135. if s > 0 else 45.)
                    c, q = math.cos(w), math.sin(w)
                    Q.v[m:] = [(39.2 + 1.35 * (x * c - y * q), s * 105. + 1.35 * (x * q + y * c), 20.8 + 1.35 * (z - T.HQ)) for x, y, z in Q.v[m:]]
        M.stufe(st, [N, F.netz(st), Q])
    w = welt(LAT, LON, NORD)
    um = [(59, -19), (59, 19), (55, 33), (47, 33), (47, 103), (37, 113), (30, 113.5), (0, 119.5), (-30, 113.5), (-47, 113), (-47, 52), (-108, 52), (-108, -52), (-47, -52), (-47, -113), (-30, -113.5), (0, -119.5), (30, -113.5), (37, -113), (47, -103), (47, -33), (55, -33)]
    M.fertig(LAT, LON, NORD, wikidata='Q59888', name_lokal='Grand Palais', deckt=['grand-palais'], sicht=3000, hoehe=38.6, grund=[w(*p) for p in um], eben=dict(ring=[w(*p) for p in um], hoehe=38.4, rand=4., saum=25.))


ALLE = {'palais_tokyo': palais_tokyo, 'grand_palais': grand_palais}

if __name__ == '__main__':
    a = argumente()
    for w_ in a[2:] or ALLE:
        ALLE[w_](a[0], a[1])
