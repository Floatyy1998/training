# Wahrzeichen Rom, siebter Teil: obelisk (Vatikanischer Obelisk mit Löwen, Sockel und Bronzekreuz), kolonnaden (Berninis Säulengänge am Petersplatz mit 140 Heiligen, dazu die beiden Flügel bis zur Kirche), maderno (Brunnen).
# Achsen: x nach Osten, y nach Norden, z hoch; 0 = Pflaster; Ursprung = Obelisk. Maße aus dem Umriss der Karte (Kreisbögen: Mitte 27 m neben dem Obelisken, innen 70,6 m, außen 90,7 m) und Höhen 13 m Säule, 17 m Gebälk.
# Aufruf: blender -b --factory-startup -P mark_rom7.py -- <Texturensammlung> <Ausgabeordner> [obelisk,kolonnaden,maderno]
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bau import welt  # noqa: E402
from mark_rom2 import deckel  # noqa: E402
from mark_rom4 import zeig  # noqa: E402
from mark_teile_sued import MalS, Teile, figur_scan  # noqa: E402
from mark_venedig import SCAN  # noqa: E402

LAT, LON = 41.90224, 12.457261
MY, RI, RA, W0, W1, NR = 27., 70.6, 90.7, 203.5, 337., 38  # Kreismitte, Halbmesser, Winkel der südlichen Hälfte, Säulen je Reihe
REIHEN = (72.2, 77.4, 83.9, 89.1)
ZS, ZG, ZB = 13., 16.6, 18.1  # Oberkante Säulen, Gebälk, Brüstung
FLUEGEL = (((-84., -51.), (-179., -64.5)), ((-84., 43.), (-179., 47.2)))  # Platzseite der Flügel: vom Säulengang zur Kirche


def stein(M):
    M.foto('trav', 'white_stucco_02', 4., einfarbig=True, hell=.47, farbe=(1.07, 1., .87), schmutz=.7, var=.12, streifen=.6, kante=.02, dreck=(.15, .13, .10))
    M.foto('figur', 'white_stucco_02', 2.6, einfarbig=True, nk=.2, hell=.44, farbe=(1.07, 1., .88), schmutz=.8, var=.1, streifen=.6, kante=.01, dreck=(.13, .11, .09))


def ruheloewe(M, dreiecke):
    """Liegender Löwe, Blick nach -y, 1,55 m lang, Rücken auf 0,72 m, Boden bei 0, Mitte unter dem Rücken"""
    if getattr(M, 'probe', False):
        return None
    from mark_figur import figur, netzhaut
    T = [.07, ('k', (0, -.22, .44), (0, .52, .40), .27, .25), ('e', (0, .1, .60), (.24, .36, .13)), ('e', (0, -.42, .62), (.32, .26, .36)), ('e', (0, -.62, .74), (.19, .21, .20)), ('e', (0, -.78, .67), (.11, .13, .10))]
    for e in (-1, 1):
        T += [('e', (e * .25, .46, .30), (.15, .27, .28)), .04, ('k', (e * .22, -.40, .30), (e * .20, -.52, .10), .12, .09), ('k', (e * .20, -.50, .09), (e * .20, -.92, .08), .09, .08), ('k', (e * .30, .50, .08), (e * .31, .12, .07), .08, .07), ('e', (e * .13, -.56, .92), (.05, .04, .06)), .07]
    T += [.03, ('k', (.22, .70, .10), (.40, .45, .06), .045, .04), ('e', (.42, .40, .07), (.07, .09, .06))]
    ob = figur(*netzhaut(T, .035), name='ruheloewe')
    return M.dezimiere(ob, dreiecke, 'ruheloewe_%d' % dreiecke)


def obelisk(lib, aus):
    M = MalS('vatican-obelisk', lib, aus, name='Obelisco Vaticano', gross=2., atlas=(1024, 512, 256))
    stein(M)
    M.foto('granit', 'assuan_granit', 3., hell=.27, farbe=(1.30, 1., .82), schmutz=.5, var=.12, streifen=.5, kante=.02, dreck=(.12, .085, .065))
    M.foto('sockel', 'assuan_granit', 2.4, einfarbig=True, hell=.33, farbe=(1.12, 1., .90), schmutz=.6, var=.14, streifen=.5, kante=.02)
    M.farbton('bronze', (.075, .085, .06), rau=.5, schmutz=.4, var=.2, streifen=.4, kante=0)
    for st in (0, 1, 2):
        B = Teile(M, 'obelisk%d' % st, st)
        tier = ruheloewe(M, (900, 90)[st]) if st < 2 else None
        N = B.N
        q = lambda r, z0, z1, mat, ohne='u': N.quader(-r, -r, z0, r, r, z1, mat, ohne=ohne)
        ring = lambda r: [(-r, -r), (r, -r), (r, r), (-r, r)]
        for i, (r, z) in enumerate(((4.1, .3), (3.7, .6), (3.3, .9))):
            q(r, z - .3, z, 'trav')
        B.profil(ring(1.95), [(.5, .9), (.5, 1.5), (.1, 1.75), (0, 1.8), (0, 3.9), (.12, 4.), (.5, 4.3), (.5, 4.6), (.1, 4.75), (-.1, 4.75), (-.1, 7.3), (.1, 7.45), (.45, 7.75), (.45, 8.)] if st < 2 else [(.5, .9), (0, 1.8), (0, 4.), (.4, 4.5), (-.1, 4.8), (-.1, 7.3), (.45, 8.)], 'sockel', True)
        deckel(N, ring(2.4), 8., 'sockel')
        for x in (-1, 1):  # Bronzelöwen an den vier Ecken: der Schaft ruht auf ihren Rücken
            for y in (-1, 1):
                if st < 2:
                    B.standbild(tier, x * 1.42, y * 1.42, 8., 1., {(-1, -1): -45, (1, -1): 45, (1, 1): 135, (-1, 1): 225}[x, y], 'bronze')
                    N.quader(x * 1.12 - .2, y * 1.12 - .2, 8., x * 1.12 + .2, y * 1.12 + .2, 8.72, 'bronze', ohne='u')
        a, b = 1.36, .92
        z0, z1, zs = 8.7, 32.9, 34.2
        A, C = [(*p, z0) for p in ring(a)], [(*p, z1) for p in ring(b)]
        for i in range(4):
            j = (i + 1) % 4
            for k in range((6, 2, 1)[st]):
                K = (6, 2, 1)[st]
                m = lambda p, r, t: tuple(p[c] + (r[c] - p[c]) * t for c in range(3))
                N.flaeche([m(A[i], C[i], k / K), m(A[j], C[j], k / K), m(A[j], C[j], (k + 1) / K), m(A[i], C[i], (k + 1) / K)], 'granit')
            N.flaeche([C[i], C[j], (0, 0, zs)], 'granit')
        N.flaeche([(*p, z0) for p in ring(a)][::-1], 'granit')
        N.dreh([(0, 34.), (.45, 34.3), (.55, 34.9), (.3, 35.6), (.42, 36.1), (.1, 36.8)], 'bronze', n=(8, 5, 4)[st], zu=False)
        N.quader(-.09, -.09, 36.6, .09, .09, 40.2, 'bronze'), N.quader(-.09, -.95, 38.8, .09, .95, 39., 'bronze')
        if st < 2:  # vier Poller mit Laternenstangen ringsum
            for w in range(0, 360, 30 if st == 0 else 45):
                x, y = 8.6 * math.cos(math.radians(w)), 8.6 * math.sin(math.radians(w))
                N.dreh([(.42, 0), (.36, .3), (.36, 1.), (.42, 1.15), (.25, 1.4), (0, 1.5)], 'sockel', n=(14, 5)[st], mitte=(x, y), zu=False)
        M.stufe(st, N, kaefig=(.08, .3, 1.)[st])
    w = welt(LAT, LON, 0.)
    M.fertig(LAT, LON, 0., wikidata='Q1444766', name_lokal='Obelisco Vaticano', sicht=2500., grund=[w(*p) for p in ((-4.2, -4.2), (4.2, -4.2), (4.2, 4.2), (-4.2, 4.2))])


def maderno(lib, aus):
    """Der nördliche Brunnen, der südliche ist sein Zwilling"""
    M = MalS('fountains-of-st-peter-s-square', lib, aus, name='Fontana di Maderno', gross=2., atlas=(1024, 512, 256))
    stein(M)
    M.foto('granit', 'assuan_granit', 3., hell=.27, farbe=(1.15, 1., .88), schmutz=.7, var=.14, streifen=.7, kante=.02)
    M.winkel = 50.
    M.foto('moos', 'assuan_granit', 3., hell=.075, farbe=(1.05, 1., .78), schmutz=.5, var=.3, streifen=.8, kante=0)
    M.farbton('wasser', (.10, .16, .16), rau=.08, schmutz=0, var=.05, streifen=0, kante=0)
    M.farbton('gischt', (.80, .83, .85), rau=.5, schmutz=0, var=.1, streifen=0, kante=0)
    for st in (0, 1, 2):
        B = Teile(M, 'maderno%d' % st, st)
        N = B.N
        for y in (59.5, -59.5):
            d = lambda p, mat, n: N.dreh(p, mat, n=n[st], mitte=(0, y), zu=False)
            g = (32, 16, 8)
            d([(4.6, 0), (4.6, .25), (4.2, .3), (4.35, .5), (4.05, .7), (4.15, 1.2), (4.45, 1.45), (4.4, 1.6), (3.9, 1.6), (3.85, 1.1)] if st == 0 else [(4.6, 0), (4.1, .6), (4.4, 1.5), (3.9, 1.6), (3.85, 1.1)], 'trav', (48, 20, 8))
            d([(3.95, 1.2), (0, 1.25)], 'wasser', g)
            # achteckiger Schaft mit Wappenfeldern, weite dunkle Schale, Fuß mit Voluten, umgekehrte Muschelschale mit Schuppen
            acht = [(1.36 * math.cos(math.pi * (i + .5) / 4), y + 1.36 * math.sin(math.pi * (i + .5) / 4)) for i in range(8)]
            B.profil(acht, [(.12, 1.15), (.12, 1.4), (0, 1.5), (0, 3.0), (.12, 3.1), (.14, 3.25), (-.05, 3.35), (-.35, 3.45)] if st == 0 else [(.1, 1.15), (0, 1.5), (.1, 3.2), (-.35, 3.45)], 'trav')
            if st == 0:
                for i in range(0, 8, 2):
                    a, b = acht[i], acht[(i + 1) % 8]
                    P, L = B.lage(a, b), math.dist(acht[i], acht[(i + 1) % 8])
                    for u0, u1, z0, z1 in ((.1, L - .1, 1.62, 1.7), (.1, L - .1, 2.84, 2.92), (.1, .18, 1.7, 2.84), (L - .18, L - .1, 1.7, 2.84)):
                        B.kasten(a, b, u0, u1, z0, z1, 0, .05, 'trav')
                    wappen = [(.5, 1.78), (.24, 2.0), (.2, 2.45), (.28, 2.62), (.72, 2.62), (.8, 2.45), (.76, 2.0)]
                    m = [P(L * u, z, .07) for u, z in wappen]
                    N.flaeche(m[::-1], 'trav')
                    for p, q in zip(wappen, wappen[1:] + wappen[:1]):
                        N.flaeche([P(L * p[0], p[1], 0), P(L * q[0], q[1], 0), P(L * q[0], q[1], .07), P(L * p[0], p[1], .07)][::-1], 'trav')
            d([(1.02, 3.4), (.95, 3.6), (1.25, 3.72)], 'trav', (24, 8, 5))
            d([(1.2, 3.68), (1.75, 3.85), (2.25, 4.25), (2.45, 4.72), (2.52, 4.86), (2.44, 4.94), (2.3, 4.84)] if st == 0 else [(1.2, 3.68), (2.1, 4.1), (2.5, 4.9), (2.3, 4.84)], 'moos', (44, 14, 7))
            d([(2.34, 4.84), (0, 4.86)], 'wasser', g)
            d([(.62, 4.8), (.5, 5.0), (.42, 5.7), (.62, 5.95), (.9, 6.05)], 'trav', (14, 6, 4))
            if st == 0:
                for i in range(4):  # Voluten unter der Muschel
                    w = math.pi * (i / 2 + .25)
                    N.dreh([(.0, 5.02), (.2, 5.1), (.24, 5.35), (.13, 5.6), (.2, 5.85), (.0, 5.98)], 'trav', n=7, mitte=(.62 * math.cos(w), y + .62 * math.sin(w)), zu=False)
            d([(.8, 6.02), (1.45, 5.95), (1.72, 5.98)], 'trav', (32, 10, 6))
            d([(1.72, 5.98), (1.74, 6.1), (1.55, 6.42), (1.18, 6.72), (.7, 6.92), (0, 7.0)] if st == 0 else [(1.72, 5.98), (1.45, 6.5), (.7, 6.92), (0, 7.0)], 'moos', (32, 10, 6))
            if st == 0:  # Schuppen
                for j, (ra, za, rb, zb) in enumerate(((1.66, 6.26, 1.42, 6.54), (1.36, 6.6, 1.06, 6.8), (1.0, 6.82, .66, 6.95))):
                    k = (30, 24, 17)[j]
                    for i in range(k):
                        w0, w1 = 2 * math.pi * (i + .5 * (j % 2)) / k, 2 * math.pi * (i + 1 + .5 * (j % 2)) / k
                        wm, O = (w0 + w1) / 2, lambda rr, w, z: (rr * math.cos(w), y + rr * math.sin(w), z)
                        N.flaeche([O(ra + .03, wm, za + .0), O(ra - .06, w1, za + .12), O(rb, w1, zb + .03), O(rb, w0, zb + .03), O(ra - .06, w0, za + .12)], 'moos')
            if st < 2:  # Wasser: niedriger schäumender Busch oben, abgerissene Fäden über beide Schalenränder, Schaum am Fuß
                r = random.Random(3 + (y > 0))
                def blatt(p, q, b0, b1):
                    w = r.uniform(0, math.pi)
                    c, s = math.cos(w), math.sin(w)
                    v = [(p[0] - b0 * c, p[1] - b0 * s, p[2]), (p[0] + b0 * c, p[1] + b0 * s, p[2]), (q[0] + b1 * c, q[1] + b1 * s, q[2]), (q[0] - b1 * c, q[1] - b1 * s, q[2])]
                    N.flaeche(v, 'gischt'), N.flaeche(v[::-1], 'gischt')
                for i in range((46, 10)[st]):
                    w, a = 2.4 * i, .5 * math.sqrt((i + .5) / (46, 10)[st])
                    h = 7.0 + (1.75 * (1 - (a / .56) ** 1.4) + .12) * r.uniform(.7, 1.05)
                    blatt((a * math.cos(w), y + a * math.sin(w), 6.9), (1.15 * a * math.cos(w), y + 1.15 * a * math.sin(w), h), .055, .012)
                for rand, oben, unten, n in ((1.74, 6.08, 4.9, (46, 12)[st]), (2.52, 4.9, 1.25, (72, 18)[st])):
                    for i in range(n):
                        w, z, rr = 2 * math.pi * (i + r.uniform(-.45, .45)) / n, oben, rand
                        while z > unten + .1:  # Strähne aus einzelnen Stücken mit Lücken, nach unten zerstäubt
                            t = r.uniform(.18, .75) * (1, 2.5)[st]
                            z1, r1 = max(unten, z - t), rr + .03 * t
                            blatt((rr * math.cos(w), y + rr * math.sin(w), z), (r1 * math.cos(w), y + r1 * math.sin(w), z1), r.uniform(.008, .02), r.uniform(.005, .016))
                            z, rr = z1 - r.uniform(.05, .45) * (oben - z1 + .6) / (oben - unten + .6), r1
                for i in range((60, 0)[st]):
                    w, a = r.uniform(0, 6.283), r.uniform(2.3, 3.1)
                    blatt((a * math.cos(w), y + a * math.sin(w), 1.22), (a * math.cos(w), y + a * math.sin(w), 1.22 + r.uniform(.06, .25)), r.uniform(.05, .12), .02)
        M.stufe(st, N, kaefig=(.08, .3, 1.)[st])
    w = welt(LAT, LON, 0.)
    M.fertig(LAT, LON, 0., wikidata='Q3747467', name_lokal='Fontane di piazza San Pietro', sicht=900., grund=[w(4.7 * math.cos(t * .785), 59.5 + 4.7 * math.sin(t * .785)) for t in range(8)], eigen=[])


def kolonnaden(lib, aus):
    M = MalS('colonnade-in-st-peter-s-square-vatican-city', lib, aus, name='Colonnato di San Pietro', gross=3., atlas=(2048, 1024, 256))
    stein(M)
    M.foto('dach', 'clay_roof_tiles_03', 2.6, einfarbig=True, hell=.20, farbe=(1.4, 1., .74), schmutz=.5, var=.2, streifen=.2)
    M.foto('gelaender', 'white_stucco_02', 1.4, hell=.46, farbe=(1.07, 1., .87), schmutz=.5, var=.1, streifen=.3, kante=0, gitter=(3, .34, .13, .13))
    M.foto('boden', 'large_grey_tiles', 3., hell=.33, farbe=(1.05, 1., .92), schmutz=.4, var=.1, streifen=0)
    M.farbton('glas', (.05, .055, .06), rau=.3, schmutz=.2, var=.1, streifen=.1, kante=0)
    M.foto('tief', 'white_stucco_02', 4., einfarbig=True, hell=.17, farbe=(1.09, 1., .84), schmutz=.7, var=.12, streifen=.5, kante=0, dreck=(.06, .05, .04))  # Schatten im Inneren der Halle
    lager = {}
    for st in (0, 1, 2):
        B = Teile(M, 'kolonnade%d' % st, st)
        N = B.N
        def heiliger(i, x, y, z, w):
            wer = ('alter', 'prophet', 'dame', 'frau')[(i * 7 + i // 3) % 4]
            if st == 2:
                return
            if not getattr(M, 'probe', False) and (wer, st) not in lager:
                lager[wer, st] = figur_scan(M, SCAN[wer][0], (112, 7)[st], **SCAN[wer][1])
            B.standbild(lager.get((wer, st)), x, y, z, 3.2, w + (i * 37 % 40) - 20, 'figur')
        for s in (-1, 1):  # südlicher und nördlicher Bogen, gespiegelt an der Ost-West-Achse
            ort = lambda r, w, z=None: (r * math.cos(w), s * (MY - r * math.sin(w)) if False else (-MY + r * math.sin(w)) * (1 if s < 0 else -1)) + ((z,) if z is not None else ())
            w0, w1 = math.radians(W0 + 1.), math.radians(W1 - 1.)
            wi = [w0 + (w1 - w0) * i / (NR - 1) for i in range(NR)]
            if st < 2:
                for k, r in enumerate(REIHEN):
                    for i, w in enumerate(wi):
                        if st == 1 and k in (1, 2) and i % 2 == k - 1:  # mittlere Stufe: die beiden inneren Reihen auf Lücke
                            continue
                        x, y = ort(r, w)
                        dick = .78 + .03 * k
                        if i in (0, 1, NR - 2, NR - 1, NR // 2 - 3, NR // 2 + 2) and k in (0, 3) or i in (0, NR - 1):  # Pfeiler an den Enden und neben dem mittleren Durchgang
                            m = N.marke()
                            N.quader(-.95, -.95, .3, .95, .95, ZS - .9, 'trav', ohne='uo'), N.quader(-1.15, -1.15, 0, 1.15, 1.15, .5, 'trav', ohne='u'), N.quader(-1.15, -1.15, ZS - .9, 1.15, 1.15, ZS, 'trav', ohne='o')
                            N.drehe(math.degrees(math.atan2(y - (s * MY), x)), ab=m), N.schiebe(x, y, 0, ab=m)
                            continue
                        n = (10, 3)[st] if k in (0, 3) else (6, 3)[st]
                        if st == 0:
                            N.dreh([(dick * 1.35, 0), (dick, .55), (dick * .84, ZS - 1.2), (dick * 1.25, ZS - .5)] if k in (0, 3) else [(dick * 1.3, 0), (dick, .5), (dick * .84, ZS - 1.), (dick * 1.2, ZS - .45)], 'trav', n=n, mitte=(x, y), zu=False)
                            N.quader(x - dick * 1.2, y - dick * 1.2, ZS - .5, x + dick * 1.2, y + dick * 1.2, ZS, 'trav', ohne='uo' if k in (1, 2) else 'o')
                        else:
                            N.dreh([(dick * 1.15, 0), (dick * .95, ZS)], 'trav', n=n, mitte=(x, y), zu=False)
            if st < 2:  # zwischen den Säulen der äußeren Reihe stehen Steinflächen im Schatten: vom Platz aus schließen die vier Reihen das Bild, sonst leuchten die Häuser dahinter durch
                for i in range(NR - 1):
                    if i in (NR // 2 - 1, NR // 2):
                        continue
                    a, b = (ort(REIHEN[3] - .1, wi[k]) for k in (i, i + 1))
                    zeig(N, [(*a, .1), (*b, .1), (*b, ZS), (*a, ZS)], (-a[0], (-MY if s > 0 else MY) * 0 - a[1], 0), 'tief')
            nb = (NR - 1, 14, 10)[st]
            w = [math.radians(W0) + math.radians(W1 - W0) * i / nb for i in range(nb + 1)]
            innen, aussen = [ort(RI, a) for a in w], [ort(RA, a) for a in w]
            if s > 0:
                innen, aussen = innen[::-1], aussen[::-1]
            # außen rechts: Außenbogen gegen den Uhrzeigersinn um die Mitte (Süden: von West über Süd nach Ost)
            zug = aussen + innen[::-1]
            prof = [(0, ZS), (0, ZS + 1.), (.12, ZS + 1.05), (.12, ZS + 2.2), (.3, ZS + 2.4), (.95, ZS + 3.), (1.05, ZG), (-.6, ZG + .05)] if st == 0 else [(0, ZS), (.1, ZS + 2.2), (1., ZS + 3.), (1., ZG), (-.6, ZG)] if st == 1 else [(0, 0), (0, ZS + 2.2), (1., ZG), (-.6, ZG)]
            B.profil(zug, prof, 'trav', True)
            for i in range(nb):  # Unterseite, Pflaster und flaches Ziegeldach
                a, b, c, d = innen[i], innen[i + 1], aussen[i + 1], aussen[i]
                if st < 2:
                    zeig(N, [(*a, ZS), (*b, ZS), (*c, ZS), (*d, ZS)], (0, 0, -1), 'trav')
                    zeig(N, [(*a, .12), (*b, .12), (*c, .12), (*d, .12)], (0, 0, 1), 'boden')
                m0, m1 = [tuple((p[t] + q[t]) / 2 for t in (0, 1)) for p, q in ((a, d), (b, c))]
                zeig(N, [(*a, ZG), (*b, ZG), (*m1, ZG + 2.6), (*m0, ZG + 2.6)], (0, 0, 1), 'dach'), zeig(N, [(*m0, ZG + 2.6), (*m1, ZG + 2.6), (*c, ZG), (*d, ZG)], (0, 0, 1), 'dach')
            for e in (0, nb):
                q = [(*innen[e], ZG), (*aussen[e], ZG), (*(((innen[e][t] + aussen[e][t]) / 2) for t in (0, 1)), ZG + 2.6)]
                h = innen[1][0] - innen[0][0], innen[1][1] - innen[0][1]
                h = h if e == 0 else (innen[nb - 1][0] - innen[nb][0], innen[nb - 1][1] - innen[nb][1])
                zeig(N, q, (-h[0], -h[1], 0), 'trav')
            if st < 2:  # Brüstung und Heilige über der inneren Säulenreihe und an den Enden außen
                g = [ort(RI + .5, a) for a in w]
                for a, b in zip(g, g[1:]):
                    L = math.dist(a, b)
                    f = [(*a, ZG), (*b, ZG), (*b, ZB), (*a, ZB)]
                    uv = [(0, 0), (L / 1.4, 0), (L / 1.4, 1), (0, 1)]
                    N.flaeche(f, 'gelaender', uv=uv), N.flaeche(f[::-1], 'gelaender', uv=uv[::-1])
                for i, a in enumerate(wi):
                    x, y = ort(RI + .6, a)
                    N.quader(x - .6, y - .6, ZG, x + .6, y + .6, ZB + .15, 'trav', ohne='u' if st == 0 else 'uo')
                    heiliger(i + (50 if s > 0 else 0), x, y, ZB + .15, math.degrees(math.atan2(s * MY * 0 - y, -x)) + 90)
                for k, r in enumerate((77., 82., 87.)):
                    for e in (0, NR - 1):
                        x, y = ort(r, wi[e])
                        N.quader(x - .6, y - .6, ZG, x + .6, y + .6, ZB + 1.2, 'trav', ohne='u')
                        heiliger(k + 80 + e, x, y, ZB + 1.2, 90. if e else -90.)
        for f, (a, b) in enumerate(FLUEGEL):  # geschlossene Flügel zwischen Säulengang und Kirche
            nach = -1 if f == 0 else 1
            L = math.dist(a, b)
            d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            q = (-d[1], d[0])
            q = q if q[1] * nach > 0 else (-q[0], -q[1])  # weg vom Platz
            T = 13.
            c, e = (b[0] + q[0] * T, b[1] + q[1] * T), (a[0] + q[0] * T, a[1] + q[1] * T)
            ring = [a, b, c, e]
            if sum(p[0] * r[1] - r[0] * p[1] for p, r in zip(ring, ring[1:] + ring[:1])) < 0:
                ring = ring[::-1]
            B.profil(ring, [(.25, 0), (.25, 1.), (0, 1.1), (0, ZS), (.15, ZS + .1), (.15, ZS + 2.2), (.95, ZS + 3.), (1.05, ZG), (-.6, ZG + .05)] if st == 0 else [(0, 0), (0, ZS + 2.), (1., ZG), (-.6, ZG + .05)], 'trav', True)
            deckel(N, ring, ZG + .04, 'dach')
            i = next(i for i in range(4) if {ring[i], ring[(i + 1) % 4]} == {a, b})
            p0, p1 = ring[i], ring[(i + 1) % 4]
            P, m = B.lage(p0, p1), 22
            if st < 2:
                for k in range(m):
                    u = L * (k + .5) / m
                    if st == 0 or k % 2 == 0:
                        for v in (-.85, .85) if st == 0 else (0,):
                            B.kasten(p0, p1, u + v - .55, u + v + .55, 1.1, ZS, 0, .35, 'trav', ohne='uo')
                    un = L * (k + 1) / m
                    if k < m - 1:
                        if st == 0:
                            B.kasten(p0, p1, un - 1.05, un + 1.05, 3., 9.2, 0, .14, 'trav')
                        N.flaeche([P(un - .75, 3.4, .17), P(un + .75, 3.4, .17), P(un + .75, 8.8, .17), P(un - .75, 8.8, .17)], 'glas')
                    x, y, _ = P(u, 0, -.4)
                    N.quader(x - .6, y - .6, ZG, x + .6, y + .6, ZB + .15, 'trav', ohne='u' if st == 0 else 'uo')
                    heiliger(k + 100 + 30 * f, x, y, ZB + .15, math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])))
                x, y = P(0, ZG, -.4), P(L, ZG, -.4)
                g = [x, y, (*y[:2], ZB), (*x[:2], ZB)]
                N.flaeche(g, 'gelaender', uv=[(0, 0), (L / 1.4, 0), (L / 1.4, 1), (0, 1)])
        M.stufe(st, N, kaefig=(.1, .4, 2.)[st])
    w = welt(LAT, LON, 0.)
    sektor = lambda s: [w(r * math.cos(a), s * (MY - r * math.sin(a))) for r, l in ((RA + 1, range(0, 13)), (RI - 1, range(12, -1, -1))) for a in [math.radians(W0 + (W1 - W0) * i / 12) for i in l]]
    M.fertig(LAT, LON, 0., wikidata='Q20107881', name_lokal='Colonnato del Bernini', sicht=2500., grund=sektor(-1), eigen=[sektor(-1), sektor(1)])


ALLE = {'obelisk': obelisk, 'maderno': maderno, 'kolonnaden': kolonnaden}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
