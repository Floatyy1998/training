# Washington, National Mall: Washington Monument mit Fahnenring, Lincoln Memorial, Kapitol, Weltkriegsdenkmal (Zweiter Weltkrieg).
# Achsen: +x nach Osten, +y nach Norden, z nach oben. Grundrisse und Höhen aus den Gebäudeteilen der Karte (OSM), Gliederung nach Fotos.
# Aufruf: blender -b --factory-startup -P mark_washington.py -- <Texturensammlung> <Ausgabeordner> [Funktionen]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bau import Figuren, balustrade, docken, eckig, front, gebaelk, giebelfeld, halbkugel, kuppel, saeule, welt  # noqa: E402
from mark_usa_bruecken import Mal, fahne, flaggenfarben  # noqa: E402
from typ_kirchen import Bau  # noqa: E402

MARMOR = dict(einfarbig=True, dreck=(.16, .15, .13), kante=.01)


def stufe(M, st, netze, kaefig):
    """Mittlere und ferne Stufen backen aus Stufe 0 und aus sich selbst"""
    if not st:
        M.nah = netze
    M.stufe(st, netze, quelle=[M.objekt(M.nah, 'nah%d' % st), M.objekt(netze, 'selbst%d' % st)] if st and hasattr(M, 'objekt') else None, kaefig=kaefig[st])


kreis = lambda r, n, x=0., y=0., w=0.: [(x + r * math.cos(2 * math.pi * i / n + w), y + r * math.sin(2 * math.pi * i / n + w)) for i in range(n)]


def monument(tex, aus):
    M = Mal('washington-monument', tex, aus, name='Washington Monument', atlas=(1024, 1024, 256))
    M.foto('hell', 'white_sandstone_blocks_02', 4.4, hell=.60, farbe=(1.05, 1., .90), schmutz=.35, var=.12, streifen=.35, **MARMOR)
    M.foto('dunkler', 'white_sandstone_blocks_02', 4.4, hell=.53, farbe=(1.08, 1., .87), schmutz=.35, var=.12, streifen=.35, **MARMOR)
    M.foto('platten', 'PavingStones046', 3., einfarbig=True, hell=.36, farbe=(1.04, 1., .93), schmutz=.3, var=.1, streifen=0)
    M.farbton('mast', (.55, .55, .55), rau=.4, schmutz=.1, var=.04, streifen=0, kante=0, dichte=.4)
    M.farbton('kugel', (.62, .42, .08), rau=.35, schmutz=.1, var=.04, streifen=0, kante=0, dichte=.4)
    M.farbton('luke', (.05, .05, .05), rau=.9, schmutz=0, var=0, streifen=0, kante=0, dichte=.3)
    M.foto('bank', 'concrete_wall_004', 3., einfarbig=True, hell=.42, farbe=(1.04, 1., .92), schmutz=.3, var=.08, streifen=.2)
    flaggenfarben(M)
    H, K, U, O = 152.4, 45.7, 8.4, 5.25
    b = lambda z: U + (O - U) * z / H
    for st in (0, 1, 2):
        N = M.netz('monument%d' % st)
        for w in range(4):
            c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[w]
            P = lambda q, z: (q * c - -b(z) * s, q * s + -b(z) * c, z)
            zs = [-3., K, 100., H]
            for z0, z1 in zip(zs, zs[1:]):
                N.flaeche([P(-b(z0), z0), P(b(z0), z0), P(b(z1), z1), P(-b(z1), z1)], 'hell' if z0 < K else 'dunkler', plan=M.plan((s, -c, 0.)))
            N.flaeche([P(-O, H), P(O, H), (0., 0., 169.05)], 'hell')
            if st == 0:  # Aussichtsluken
                for q in (-1.6, 1.6):
                    f = lambda q, z: (lambda p: (p[0] * 1.012, p[1] * 1.012, z))((lambda t: (q * c + t * s, q * s - t * c))(O * (169.05 - z) / (169.05 - H)))
                    N.flaeche([f(q - .35, 153.4), f(q + .35, 153.4), f(q + .35, 154.1), f(q - .35, 154.1)], 'luke')
        # runder Platz mit Rand, Bänke aus Stein, 50 Fahnen
        n = (50, 25, 25)[st]
        A, I = kreis(41.5, n), kreis(8.2 * 1.3, n)
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([(*I[i], .06), (*A[i], .06), (*A[j], .06), (*I[j], .06)], 'platten')
            N.flaeche([(*A[i], -1.6), (*A[j], -1.6), (*A[j], .06), (*A[i], .06)], 'bank')
        if st < 2:
            m = 24 if st == 0 else 12
            for i in range(m):  # niedrige Sitzmauer, innen vor den Fahnen, mit Lücken
                if i % (m // 4) == 0:
                    continue
                a0, a1 = 2 * math.pi * (i + .06) / m, 2 * math.pi * (i + .94) / m
                p = [(r * math.cos(a), r * math.sin(a)) for r, a in ((36.4, a0), (37., a0), (37., a1), (36.4, a1))]
                for k in range(4):
                    N.flaeche([(*p[k], .0), (*p[(k + 1) % 4], .0), (*p[(k + 1) % 4], .5), (*p[k], .5)], 'bank')
                N.flaeche([(*q, .5) for q in p], 'bank')
        for i, (x, y) in enumerate(kreis(39.6, 50)):
            if st < 2:
                N.dreh([(.09, 0.), (.05, 7.6)], 'mast', 6 if st == 0 else 3, (x, y), zu=False)
                fahne(N, x, y, 5.7, 2.3, 1.5, 35. + 7. * math.sin(i * 2.3), st == 0)
            if st == 0:
                N.dreh([(0., 7.55), (.11, 7.68), (0., 7.82)], 'kugel', 5, (x, y), zu=False)
        stufe(M, st, N, (.1, .4, 1.))
    w = welt(38.889475, -77.035242, 0.)
    r = [w(*p) for p in kreis(42.5, 24)]
    M.fertig(38.889475, -77.035242, 0., wikidata='Q178114', sicht=9000, hoehe=11.4, grund=r, eben={'ring': r, 'hoehe': 11.4, 'rand': 1., 'saum': 6.}, eigen=[r])


# ---------------------------------------------------------------- Lincoln Memorial ----------------------------------------------------------------
FLOOR = 10.42
WEG = [(57., 9.05), (50., 9.2), (38.5, 9.45), (35.3, 9.85), (27., 10.28), (19.3, 10.4)]  # Osttreppe: x, Höhe der Strecke dort


def dorisch(N, st, x, y, z, h, r, mat='marmor'):
    """Dorische Säule mit Kanneluren, Wulst und Platte"""
    n = (40, 10, 6)[st]
    rad = lambda i, k: k * (1. if st or i % 2 == 0 else .925)
    ringe = [[N.punkt((x + rad(i, k) * math.cos(2 * math.pi * i / n), y + rad(i, k) * math.sin(2 * math.pi * i / n), z + t)) for i in range(n)] for t, k in ((0., r), (h * .5, r * .93), (h * .93, r * .80))][::1 if st < 2 else 2]
    for a, b in zip(ringe, ringe[1:]):
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([a[i], a[j], b[j], b[i]], mat)
    N.dreh([(r * .80, z + h * .93), (r * 1.12, z + h * .965)], mat, (14, 8, 5)[st], (x, y), zu=False)
    q = r * 1.16
    N.quader(x - q, y - q, z + h * .965, x + q, y + q, z + h, mat)


def lincolnfigur(M, st, x, z):
    """Der sitzende Lincoln nach dem Standbild von Daniel Chester French, aus Grundkörpern verschmolzen, blickt nach Osten. z: Oberkante des Sockels"""
    k = lambda form, m, g, d=(0., 0., 0.): M.koerper(form, (x + m[0], m[1], z + m[2]), g, d)
    t = [k('kasten', (-.55, 0., 1.0), (2.1, 2.3, .9)), k('kasten', (-1.45, 0., 2.2), (.5, 2.5, 3.0)),                                  # Sitz und Lehne
         k('kugel', (-.75, 0., 2.55), (1.35, 1.75, 2.3)), k('kugel', (-.75, 0., 3.35), (1.05, 2.1, .95)),                                # Rumpf, Schultern
         k('walze', (-.68, 0., 3.95), (.42, .44, .6)), k('kugel', (-.6, 0., 4.45), (.74, .60, .92)), k('kugel', (-.70, 0., 4.62), (.78, .70, .72)),  # Hals, Kopf, Haar
         k('kugel', (-.36, 0., 4.12), (.34, .40, .42)), k('kugel', (-.24, 0., 4.44), (.16, .13, .26)), k('kugel', (-.30, 0., 4.62), (.18, .50, .12))]  # Bart, Nase, Brauen
    for s in (-1, 1):
        t += [k('kasten', (-.35, s * 1.22, 1.15), (2.2, .42, 2.3)), k('walze', (.72, s * 1.22, 1.15), (.46, .46, 2.3)),                 # Armlehnen mit Rutenbündeln
              k('walze', (-.75, s * 1.02, 2.95), (.52, .52, 1.25), (0., s * 0. + 8., 0.)), k('walze', (.02, s * 1.18, 2.42), (.42, .42, 1.45), (0., 82., 0.)), k('kugel', (.78, s * 1.2, 2.42), (.52, .38, .26)),  # Arme, Hände
              k('walze', (.18, s * .5, 1.72), (.66, .70, 1.75), (0., 86., s * 4.)), k('walze', (.92, s * .52, .92), (.52, .52, 1.65), (0., -4., 0.)), k('kugel', (1.15, s * .55, .14), (.95, .40, .36)),  # Beine, Schuhe
              k('kasten', (-.1, s * .95, 1.5), (1.7, .22, 1.0), (0., 0., s * 5.))]                                                      # Rockschoß
    ob = M.verschmelze(t, .055, 3)
    return M.dezimiere(ob, (2600, 700, 0)[st], 'lincoln%d' % st)


def lincoln(tex, aus):
    M = Mal('lincoln-memorial', tex, aus, name='Lincoln Memorial', atlas=(2048, 1024, 512))
    M.foto('marmor', 'Marble005', 3., einfarbig=True, hell=.60, farbe=(1.10, 1., .86), schmutz=.35, var=.06, streifen=.35, dreck=(.17, .16, .14), kante=.01)
    M.foto('halle', 'Marble005', 4., einfarbig=True, hell=.34, farbe=(1.12, 1., .80), schmutz=.35, var=.07, streifen=.4, relief=.6, dreck=(.15, .13, .10), kante=.01)  # Wand hinter den Säulen: liegt im Schatten
    M.foto('wandstein', 'Marble005', 4., einfarbig=True, hell=.57, farbe=(1.10, 1., .85), schmutz=.35, var=.07, streifen=.4, relief=.6, dreck=(.17, .16, .14), kante=.01)
    M.foto('innen', 'Travertine009', 4., einfarbig=True, hell=.42, farbe=(1.12, 1., .82), schmutz=.2, var=.06, streifen=.1, dreck=(.17, .15, .11))
    M.foto('granit', 'concrete_wall_004', 4., einfarbig=True, hell=.40, farbe=(1.04, 1., .93), schmutz=.4, var=.1, streifen=.25)
    M.foto('decke', 'concrete_wall_004', 4., einfarbig=True, hell=.20, farbe=(1.15, 1., .75), schmutz=.2, var=.05, streifen=0)
    M.foto('dach', 'concrete_wall_004', 6., einfarbig=True, hell=.42, farbe=(1.02, 1., .95), schmutz=.4, var=.08, streifen=0)
    M.farbton('statue', (.74, .72, .67), rau=.5, schmutz=.35, var=.04, streifen=.1, kante=.01, dichte=2.2)
    XS, YS, HS = 17.05, 27.15, 13.4
    ring = lambda x, y: [(-x, -y), (x, -y), (x, y), (-x, y)]
    for st in (0, 1, 2):
        B = Bau(M, 'lincoln%d' % st, st)
        N = B.N
        # Stylobat: drei Stufen, darunter Terrasse
        for i, (d, z1) in enumerate(((0., 0.), (.7, -.35), (1.4, -.7), (3.4, -1.05))):
            x, y = XS + 1.55 + d, YS + 1.55 + d
            if i == 0:
                N.quader(-x, -y, -4., x, y, 0., 'granit', 'u')
            else:
                # nach Osten endet die Stufe an der Treppe
                for (x0, y0, x1, y1) in ((-x, -y, x, -14.), (-x, 14., x, y), (-x, -14., -XS, 14.)):
                    N.quader(x0, y0, -5., x1, y1, z1, 'granit', 'u')
        # Osttreppe: so hoch, wie die Strecke hier heraufkommt. Wangen nur oben: weiter unten kommt die Strecke schräg von der Seite auf die Treppe
        n = (10, 5, 3)[st]
        h0, h1 = WEG[0][1], WEG[-1][1]
        prev = WEG[-1][0] - .6
        for i in range(n):
            z = h1 - (h1 - h0) * i / n
            zu = h1 - (h1 - h0) * (i + 1) / n
            k = next(j for j in range(len(WEG) - 1) if WEG[j][1] <= z <= WEG[j + 1][1] + 1e-6)
            (xa, za), (xb, zb) = WEG[k], WEG[k + 1]
            x = xb + (xa - xb) * (zb - z) / (zb - za)
            x = max(x, 19.3)
            nxt = z - (h1 - h0) / n
            if i == n - 1:
                x1 = WEG[0][0]
            else:
                k = next(j for j in range(len(WEG) - 1) if WEG[j][1] <= nxt <= WEG[j + 1][1] + 1e-6)
                (xa, za), (xb, zb) = WEG[k], WEG[k + 1]
                x1 = xb + (xa - xb) * (zb - nxt) / (zb - za)
            N.quader(prev, -14., -5., x1, 14., nxt - FLOOR - .03, 'granit', 'uw')
            prev = x1
        for s in (-1, 1):
            for x0, x1, z in ((18., 27., -.2), (27., 33.4, -.55)):
                y0, y1 = sorted((s * 14., s * 18.2))
                N.quader(x0, y0, -5.5, x1, y1, z + .75, 'granit', 'uw')
                N.quader(x0 - .15, y0 - .2, z + .75, x1 + .2, y1 + .2, z + 1.05, 'marmor', 'u')
            if st < 2:  # Dreifüße auf den Wangen
                N.dreh([(.5, .15), (.35, .5), (.22, 1.4), (.75, 2.4), (.95, 2.6), (.4, 2.75)], 'marmor', (12, 7)[st], (30.6, s * 16.1), zu=True)
        # Säulen: 12 an den langen, 8 an den kurzen Seiten, zwei im Eingang
        orte = [(sx * XS, YS * (2 * i / 11 - 1)) for sx in (-1, 1) for i in range(12)] + [(XS * (2 * i / 7 - 1), sy * YS) for sy in (-1, 1) for i in range(1, 7)]
        for x, y in orte:
            dorisch(N, st, x, y, 0., HS, 1.12)
        for y in (-2.75, 2.75):
            dorisch(N, st, 12.2, y, .18, 13.2, 1.08)
        # Cella: Wände mit großem Eingang nach Osten, dahinter die Halle
        x0, x1, y1 = -13.6, 12.9, 21.8
        zw = 16.8
        B.wand((x0, y1), (x0, -y1), zw, 'halle', z0=0., sockel=False)
        B.wand((x0, -y1), (x1, -y1), zw, 'halle', z0=0., sockel=False)
        B.wand((x1, y1), (x0, y1), zw, 'halle', z0=0., sockel=False)
        B.wand((x1, -y1), (x1, -6.9), zw, 'halle', z0=0., sockel=False)
        B.wand((x1, 6.9), (x1, y1), zw, 'halle', z0=0., sockel=False)
        N.quader(x1 - 1.6, -6.9, 13.38, x1, 6.9, zw, 'halle', 'nso')
        for s in (-1, 1):  # Leibungen und Pfeiler am Eingang
            N.quader(x1 - 1.6, min(s * 6.9, s * 8.6), 0., x1 + .25, max(s * 6.9, s * 8.6), 13.4, 'marmor', 'uo')
        I = [(-11.6, -9.2), (11.3, -9.2), (11.3, 9.2), (-11.6, 9.2)]
        N.flaeche([(*p, .30 if p[0] < 0 else .18) for p in I], 'granit')
        N.flaeche([(x, y, 15.6) for x, y in I[::-1]], 'decke')
        for a, b in (((11.3, -9.2), (-11.6, -9.2)), ((-11.6, -9.2), (-11.6, 9.2)), ((-11.6, 9.2), (11.3, 9.2))):  # von innen gesehen
            N.flaeche([(*b, 0.), (*a, 0.), (*a, 15.6), (*b, 15.6)][::-1], 'innen')
        if st == 0:  # innere Säulenreihen, Nische hinter dem Standbild, Deckenbalken
            for x in (-7.5, -1.2, 5.1):
                for s in (-1, 1):
                    N.dreh([(.95, .2), (.95, .6), (.82, .75), (.70, 13.6), (.95, 13.9)], 'marmor', 12, (x, s * 7.9), zu=False)
                N.quader(x - .5, -9.2, 14.2, x + .5, 9.2, 15.6, 'decke', 'ons')
            for s in (-1, 1):
                N.quader(-11.6, min(s * 7.2, s * 8.6), 13.9, 11.3, max(s * 7.2, s * 8.6), 14.5, 'marmor', 'ew')
                N.quader(-11.6, min(s * 2.9, s * 3.5), .3, -11.1, max(s * 2.9, s * 3.5), 10.6, 'marmor', 'uw')
            N.quader(-11.6, -3.9, 10.6, -10.9, 3.9, 11.4, 'marmor', 'w')
        # Sockel und Standbild
        if st < 2:
            N.quader(-9.9, -3.4, .2, -4.2, 3.4, .55, 'marmor', 'u')
            N.quader(-9.5, -2.5, .55, -5.0, 2.5, 3.45, 'marmor', 'u')
            N.quader(-9.6, -2.6, 3.45, -4.9, 2.6, 3.75, 'marmor', 'u')
            if hasattr(M, 'koerper') and not getattr(M, 'probe', False):
                N.aus(lincolnfigur(M, st, -7.3, 3.75), 'statue')
            else:
                N.quader(-8.9, -1.4, 3.75, -6., 1.4, 8.6, 'statue', 'u')
        # Gebälk mit Fries, Gesims; Decke des Umgangs; zurückgesetzte Attika
        G = ring(XS + 1.05, YS + 1.05)
        N.flaeche([(x, y, HS) for x, y in G[::-1]], 'dach')
        for a, b in zip(G, G[1:] + G[:1]):
            B.wand(a, b, HS + 2.6, 'wandstein', z0=HS, sockel=False)
        gebaelk(B, G, HS + 2.2, 1.9, .95, 'marmor', zahn=False)
        N.flaeche([(x, y, HS + 4.05) for x, y in G], 'dach')
        if st == 0:  # Kränze im Fries, Palmetten am Gesims
            for a, b in zip(G, G[1:] + G[:1]):
                l, P = math.dist(a, b), B.lage(a, b)
                for i in range(round(l / 4.93) + 1):
                    u = min(max(i * l / round(l / 4.93), .8), l - .8)
                    for q in range(8):
                        w0, w1 = 2 * math.pi * q / 8, 2 * math.pi * (q + 1) / 8
                        p = lambda r, w, v: P(u + r * math.cos(w), HS + 1.55 + r * math.sin(w), v)
                        N.flaeche([p(.62, w0, .12), p(.62, w1, .12), p(.38, w1, .12), p(.38, w0, .12)], 'marmor')
                        N.flaeche([p(.62, w0, .01), p(.62, w1, .01), p(.62, w1, .12), p(.62, w0, .12)], 'marmor')
                k = round(l / 1.6)
                for i in range(k + 1):
                    c = P(i * l / k, HS + 4.05, .8)
                    N.quader(c[0] - .16, c[1] - .16, c[2], c[0] + .16, c[1] + .16, c[2] + .42, 'marmor', 'u')
        A = ring(12.1, 20.45)
        z0 = HS + 4.0
        for a, b in zip(A, A[1:] + A[:1]):
            B.wand(a, b, z0 + 5.6, 'wandstein', z0=z0, sockel=False)
        gebaelk(B, A, z0 + 5.0, 1.1, .55, 'marmor', zahn=False)
        N.flaeche([(x, y, z0 + 6.1) for x, y in A], 'dach')
        if st == 0:  # Girlanden zwischen Adlern: flache Bögen
            for a, b in zip(A, A[1:] + A[:1]):
                l, P = math.dist(a, b), B.lage(a, b)
                m = round(l / 3.4)
                for i in range(m):
                    for q in range(5):
                        t0, t1 = q / 5, (q + 1) / 5
                        u = lambda t: (i + .1 + .8 * t) * l / m
                        h = lambda t: z0 + 3.5 - 1.1 * math.sin(math.pi * t)
                        d = lambda t: .16 + .18 * math.sin(math.pi * t)
                        N.flaeche([P(u(t0), h(t0) - d(t0), .02), P(u(t1), h(t1) - d(t1), .02), P(u(t1), h(t1), .2), P(u(t0), h(t0), .2)], 'marmor')
                        N.flaeche([P(u(t0), h(t0), .2), P(u(t1), h(t1), .2), P(u(t1), h(t1) + d(t1), .02), P(u(t0), h(t0) + d(t0), .02)], 'marmor')
        stufe(M, st, N, (.12, .5, 1.2))
    w = welt(38.889272, -77.050172, 0.)
    # nach Osten bis 82 m: dort kennt die Karte eine Bauhütte, die als Wohnhaus vor der Treppe stand
    g = [w(*p) for p in ((-22.5, -32.5), (22.5, -32.5), (22.5, -22.), (82., -22.), (82., 23.5), (22.5, 23.5), (22.5, 32.5), (-22.5, 32.5))]
    e = [w(*p) for p in ((-20., -30.), (20., -30.), (20., 30.), (-20., 30.))]
    r = [w(*p) for p in ((19., -14.), (57., -14.), (57., 14.), (19., 14.))]
    M.fertig(38.889272, -77.050172, 0., wikidata='Q213559', sicht=5000, hoehe=FLOOR, front=90, grund=g, eben=[{'ring': e, 'hoehe': FLOOR - .35, 'rand': 1., 'saum': 10.}, {'ring': r, 'hoehe': [10.25, 8.8, 8.8, 10.25], 'rand': 0., 'saum': 5.}], eigen=[e, r])


# ---------------------------------------------------------------- Kapitol ----------------------------------------------------------------
def kapitol(tex, aus):
    M = Mal('united-states-capitol', tex, aus, name='United States Capitol', atlas=(2048, 1024, 512))
    M.foto('stein', 'Marble005', 4., einfarbig=True, hell=.60, farbe=(1.04, 1., .92), schmutz=.35, var=.07, streifen=.3, relief=.6, **{k: v for k, v in MARMOR.items() if k != 'einfarbig'})
    M.foto('glatt', 'Marble005', 3., einfarbig=True, hell=.62, farbe=(1.04, 1., .93), schmutz=.3, var=.05, streifen=.25, dreck=(.17, .16, .14), kante=.01)
    M.foto('eisen', 'Paint001', 3., einfarbig=True, hell=.62, farbe=(1.04, 1., 1.34), schmutz=.35, var=.04, streifen=.3, kante=0, dreck=(.20, .19, .16))
    M.foto('treppe', 'concrete_wall_004', 4., einfarbig=True, hell=.45, farbe=(1.04, 1., .93), schmutz=.35, var=.08, streifen=.2)
    M.foto('dach', 'concrete_wall_004', 6., einfarbig=True, hell=.34, farbe=(.95, 1., .98), schmutz=.4, var=.08, streifen=0)
    M.farbton('glas', (.035, .040, .045), rau=.3, schmutz=.2, var=.3, streifen=0, kante=0, dichte=.6)
    M.farbton('bronze', (.045, .060, .055), rau=.5, schmutz=.2, var=.1, streifen=.2, kante=0, dichte=1.5)
    M.farbton('mast', (.6, .6, .58), rau=.5, schmutz=.1, var=.04, streifen=0, kante=0, dichte=.3)
    docken(M, hell=.60, farbe=(1.04, 1., .93), tex='Marble005')
    flaggenfarben(M)
    Z1, Z2, Z3 = 6.1, 17.2, 20.0                                  # Oberkante Sockelgeschoss, Säulenordnung, Gebälk
    DX, DY = -6.1, -0.9                                           # Mitte der Kuppel
    figuren = Figuren(M, 'bronze', (600, 160, 0))
    for st in (0, 1, 2):
        B = Bau(M, 'kapitol%d' % st, st, sockel='stein', hoch=.7)
        N = B.N

        def fassade(a, b, z3=Z3, tief=0.):
            """Wand mit Sockelgeschoss, zwei Fensterreihen zwischen Wandpfeilern, Gebälk"""
            l = math.dist(a, b)
            if l < 3.5:
                B.wand(a, b, z3 - 1.4, 'stein', z0=-tief - 1.6, sockel=False)
                return
            n = max(1, round(l / 7.))
            B.wand(a, b, .5, 'stein', z0=-tief - 1.6, sockel=False) if tief else None
            front(B, a, b, -1.6 if not tief else .5, Z1, 'stein', n, lambda i, u: [eckig(u, 1.5, 1.25, 2.9, rahmen=.18, gewaende=None)], sockel=False)
            front(B, a, b, Z1, z3 - 1.4, 'stein', n, lambda i, u: [eckig(u, Z1 + 1.3, 1.45, 3.9, gewaende=None), eckig(u, Z1 + 7.6, 1.35, 1.9, gewaende=None)], pfeiler=.95 if st == 0 else 0., vor=.32, pmat='glatt', ez=z3 - 2.8, sockel=False)
            if st < 2:
                B.kasten(a, b, 0., l, Z1 - .45, Z1, 0., .38, 'glatt', ohne='')

        def koerper(ringe, z3=Z3, tief=None):
            r = ringe
            for i, (a, b) in enumerate(zip(r, r[1:] + r[:1])):
                fassade(a, b, z3, (tief or {}).get(i, 0.))
            gebaelk(B, r, z3 - 1.4 - 1.4, 2.8, 1.0, 'glatt', zahn=False)
            if st < 2:
                balustrade(B, r, z3, 1.35, 'glatt', feld=5.2 if st == 0 else 16.)
            N.flaeche([(x, y, z3 + .02) for x, y in r], 'dach')

        # Mittelbau, Verbindungsgänge, Flügel: Grundriss der Karte, gegen den Uhrzeigersinn
        koerper([(-24., -53.3), (24., -53.3), (24., -26.), (28., -26.), (28., 25.), (24., 25.), (24., 53.), (-24., 53.), (-24., 26.3), (-46., 26.3), (-46., 16.), (-49.5, 16.), (-49.5, -16.8), (-46., -16.8), (-46., -27.), (-24., -27.)], tief={8: 9., 9: 9., 10: 9., 11: 9., 12: 9., 13: 9., 14: 9., 7: 6., 15: 6.})
        for s in (-1, 1):
            q = lambda l: l if s > 0 else [(x, -y) for x, y in l[::-1]]
            koerper(q([(-13.5, 53.), (17.5, 53.), (17.5, 67.3), (-13.5, 67.3)]), Z3 - .6)
            koerper(q([(-42.1, 67.4), (31., 67.4), (31., 111.), (-42.1, 111.)]), Z3 + 1.6, {3: 7., 2: 4.} if s > 0 else {3: 7., 0: 4.})
            # Portikus der Flügel nach Osten: zehn Säulen, Giebel, breite Treppe
            portikus(B, 31., s * 89.1, 38., 5., 10, Z1, Z2 + 1.6, 46.4, 15.2)
            # nach Westen und an den Enden vorgestellte Säulen
            if st < 2:
                for i in range(12 if st == 0 else 0):
                    saeule(B, -43.6, s * (69.4 + i * 3.6), Z1, Z2 + 1.6 - Z1 - 1.4, .55, 'glatt', schlicht=True)
                B.kasten((-42.1, 111. if s > 0 else -67.4), (-42.1, 67.4 if s > 0 else -111.), 0., 43.6, -7., Z1, 0., 2.6, 'stein', ohne='u')
                B.kasten((-42.1, 111. if s > 0 else -67.4), (-42.1, 67.4 if s > 0 else -111.), 0., 43.6, Z2 + .2, Z3 + 1.5, 0., 2.4, 'glatt', ohne='')
            # kleine Kuppeln über den alten Flügeln
            kuppel(B, (-6.4, s * 38.9), [(4.6, Z3), (4.6, 23.), (4.3, 23.4)] + halbkugel(4.1, 23.4, 2.6, .6, 5), 'eisen', (20, 12, 7))
            N.dreh([(.7, 25.9), (.7, 27.2), (0., 27.9)], 'eisen', (10, 6, 4)[st], (-6.4, s * 38.9), zu=False)
        portikus(B, 28., -.4, 32.4, 11.8, 8, Z1, Z2, 37.4, 10.6)
        # Westterrasse mit Freitreppen
        for y0, y1 in ((-74., -31.), (-31., 31.), (31., 74.)):
            x = -58. if abs(y0 + y1) < 1 else -54.
            N.quader(x, y0, -13., -44., y1, -5.2, 'stein', 'u' + 'e')
            if st < 2:
                balustrade(B, [(x, y1), (x, y0)], -5.2, 1.1, 'glatt', zu=False, feld=6. if st == 0 else 14.)
        for s in (-1, 1):
            m = 8 if st == 0 else 3
            for i in range(m):
                z = -5.2 - 7. * (i + 1) / m
                y0, y1 = sorted((s * (31. + i * 0.), s * 43.))
                N.quader(-58.5 - 14. * (i + 1) / m, y0, -14., -54. - 14. * i / m, y1, z, 'treppe', 'ue')
        # Kuppel: achteckiger Unterbau, Säulenkranz, Tambour, Schale mit Rippen, Laterne, Freiheitsstatue
        c = (DX, DY)
        B.eck([(20.6, Z3 - .2), (20.6, 26.2), (20.9, 26.6), (20.9, 27.)], 'eisen', c, 8, True)
        n = (72, 36, 18)[st]
        N.dreh([(18.7, 27.), (18.7, 29.6), (19.0, 29.8), (19.0, 30.3), (15.2, 30.3)], 'eisen', n, c, zu=False)
        N.dreh([(15.2, 30.3), (15.2, 39.2)], 'eisen', n, c, zu=False)
        m = 36 if st < 2 else 18
        for i in range(m):
            w = 2 * math.pi * (i + .5) / m
            x, y = c[0] + 17.9 * math.cos(w), c[1] + 17.9 * math.sin(w)
            if st == 0:
                N.dreh([(.72, 30.3), (.72, 30.7), (.52, 30.9), (.44, 38.), (.66, 38.7)], 'eisen', 8, (x, y), zu=False)
            else:
                N.dreh([(.6, 30.3), (.5, 38.7)], 'eisen', 5 if st == 1 else 3, (x, y), zu=False)
            fenster(N, c, 15.28, w, 32.4, 1.5, 4.6, st) if st == 0 else None
        N.dreh([(16.9, 38.6), (18.6, 38.7), (18.6, 39.6), (19.2, 40.2), (19.2, 40.7), (16.4, 40.8)], 'eisen', n, c, zu=False)
        if st < 2:  # Brüstung über dem Säulenkranz
            N.dreh([(18.7, 40.7), (18.7, 41.8), (18.3, 41.8), (18.3, 40.7)], 'eisen', n, c, zu=False)
        N.dreh([(16.3, 40.8), (16.3, 48.4), (17.2, 49.0), (17.2, 49.7), (14.7, 49.8), (14.7, 51.6), (14.9, 51.9), (13.9, 52.0)], 'eisen', n, c, zu=False)
        for i in range(m):
            w = 2 * math.pi * (i + .5) / m
            fenster(N, c, 16.38, w, 42.6, 1.35, 3.9, st)
            if st == 0:
                v = 2 * math.pi * i / m
                pfosten(N, c, 16.25, 16.75, v, .42, 41., 48.4)
                pfosten(N, c, 14.6, 15.1, v, .5, 49.8, 51.7)
        prof = [(13.5 * math.cos(e), 51.9 + 15.0 * math.sin(e) ** .96) for e in [i / 11 * 1.19 for i in range(12)]]
        kuppel(B, c, prof, 'eisen', (72, 36, 18), 36 if st == 0 else 18, 1.0, .34)
        if st == 0:  # ovale Fenster in der Schale
            for i in range(18):
                w = 2 * math.pi * (i + .5) / 18
                luke(N, c, 13.05, w, 56.4, .55, .85, .25)
        r, z = prof[-1]
        N.dreh([(r + .2, z - .1), (5.4, z + .3), (5.4, z + 1.2), (4.1, z + 1.3)], 'eisen', (36, 18, 9)[st], c, zu=False)
        z += 1.3
        N.dreh([(2.6, z), (2.6, 74.)], 'glas', (12, 8, 6)[st], c, zu=False)
        for i in range(12 if st < 2 else 6):
            w = 2 * math.pi * (i + .5) / (12 if st < 2 else 6)
            N.dreh([(.34, z), (.27, 74.)], 'eisen', (7, 4, 3)[st], (c[0] + 3.4 * math.cos(w), c[1] + 3.4 * math.sin(w)), zu=False)
        N.dreh([(3.2, 73.6), (4.0, 73.9), (4.0, 74.9), (3.0, 75.1), (2.3, 76.6), (1.25, 78.2), (1.25, 79.2), (1.5, 79.4), (1.5, 81.6), (1.1, 82.)], 'eisen', (24, 12, 6)[st], c)
        if st == 2:
            N.dreh([(.8, 82.), (.75, 85.5), (0., 87.8)], 'bronze', 4, c, zu=False)
        else:
            figuren.figur(c[0], c[1], 82., 5.9, 90.)
        for x, y in ((8., 45.), (8., -45.)) if st < 2 else ():
            N.dreh([(.12, Z3), (.05, Z3 + 11.)], 'mast', 5, (x, y), zu=False)
            fahne(N, x, y, Z3 + 8.6, 3.6, 2.1, 40., st == 0)
        stufe(M, st, [N, figuren.netz(st)], (.12, .6, 1.5))
    # 12 m nach Westen gerückt: Die Strecke beginnt auf der Osttreppe des wirklichen Baus, der Läufer stünde sonst im Säulengang
    la, lo = 38.889813, -77.009001 - 12. / (111320 * math.cos(math.radians(38.889813)))
    w = welt(la, lo, 0.)
    # Der Karte nach stehen hier noch ein Sockel von 1 m Höhe, die Oberlichter und die Abgänge des Besucherzentrums unter dem Ostplatz und Wachhäuschen von 3 mal 5 m: Die Welt macht daraus Wohnhäuser
    haus = [[w(x + a, y + b) for a, b in ((-6., -8.), (6., -8.), (6., 8.), (-6., 8.))] for x, y in ((52., 148.), (85., 151.), (67., 194.), (53., -144.), (78., -150.), (67., -192.))] + [[w(*p) for p in ((-70., -136.), (125., -136.), (125., 136.), (-70., 136.))]]
    g = [w(*p) for p in ((-60., -76.), (-44., -76.), (-44., -112.), (47., -112.), (47., -72.), (29., -72.), (29., -13.), (38., -13.), (38., 13.), (29., 13.), (29., 72.), (47., 72.), (47., 112.), (-44., 112.), (-44., 76.), (-60., 76.))]
    e = [w(*p) for p in ((-12., -112.), (47., -112.), (47., 112.), (-12., 112.))]
    M.fertig(round(la, 7), round(lo, 7), 0., wikidata='Q54109', sicht=9000, weg=haus, hoehe=25.9, front=90, grund=g, eben={'ring': e, 'hoehe': 25.8, 'rand': 1., 'saum': 14.})


def fenster(N, c, r, w, z, b, h, st):
    """Hohes Fenster mit Rundbogen auf einer runden Wand, als dunkle Fläche knapp davor"""
    if st == 2:
        return
    u = (-math.sin(w), math.cos(w))
    P = lambda q, t: (c[0] + r * math.cos(w) + u[0] * q, c[1] + r * math.sin(w) + u[1] * q, t)
    bog = [(b / 2 * math.cos(math.pi * k / 4), z + h - b / 2 + b / 2 * math.sin(math.pi * k / 4)) for k in range(5)] if st == 0 else [(b / 2, z + h), (-b / 2, z + h)]
    N.flaeche([P(-b / 2, z), P(b / 2, z)] + [P(q, t) for q, t in bog], 'glas')


def pfosten(N, c, r0, r1, w, b, z0, z1):
    """Wandpfeiler auf einer runden Wand"""
    k, s = math.cos(w), math.sin(w)
    P = lambda r, q, z: (c[0] + r * k - q * s, c[1] + r * s + q * k, z)
    N.flaeche([P(r1, -b, z0), P(r1, b, z0), P(r1, b, z1), P(r1, -b, z1)], 'eisen')
    N.flaeche([P(r0, -b, z0), P(r1, -b, z0), P(r1, -b, z1), P(r0, -b, z1)], 'eisen')
    N.flaeche([P(r1, b, z0), P(r0, b, z0), P(r0, b, z1), P(r1, b, z1)], 'eisen')


def luke(N, c, r, w, z, a, b, neig):
    k, s = math.cos(w), math.sin(w)
    p = [(a * math.cos(2 * math.pi * i / 8), b * math.sin(2 * math.pi * i / 8)) for i in range(8)]
    N.flaeche([(c[0] + (r + .35 - neig * v) * k - q * s, c[1] + (r + .35 - neig * v) * s + q * k, z + v) for q, v in p], 'glas')


def portikus(B, x0, my, x1, halb, n, z0, z1, xt, treppe):
    """Säulenvorbau nach Osten: n Säulen vorn bei x1, Unterbau, Gebälk mit Giebel und Freitreppe bis xt. treppe: ihre halbe Breite"""
    N, st = B.N, B.st
    h = max(halb, (n - 1) * 3.3 / 2 + 1.2)
    N.quader(x0 - .5, my - h, -1.6, x1 + 1., my + h, z0, 'stein', 'uw')
    for i in range(n):
        y = my - h + 1.2 + (2 * h - 2.4) * i / (n - 1)
        saeule(B, x1, y, z0, z1 - 2.4 - z0, .52, 'glatt', schlicht=st > 0)
        if st == 0 and i in (0, n - 1):
            saeule(B, x1 - 3.4, y, z0, z1 - 2.4 - z0, .52, 'glatt', schlicht=True)
    G = [(x0 - .3, my - h), (x1 + .75, my - h), (x1 + .75, my + h), (x0 - .3, my + h)]
    N.flaeche([(x, y, z1 - 2.4) for x, y in G[::-1]], 'glatt')
    gebaelk(B, G, z1 - 2.4, 2.4, .8, 'glatt', zahn=False)
    giebelfeld(B, G[1], G[2], z1, h * .24, .7, 'glatt')
    f = z1 + h * .24
    for s in (-1, 1):
        p = [(x1 + .75, my + s * h, z1), (x1 + .75, my, f), (x0 - 4., my, f), (x0 - 4., my + s * h, z1)]
        N.flaeche(p[::-1] if s > 0 else p, 'dach')
    m = (18, 7, 3)[st]
    for i in range(m):
        a, b = x1 + 1. + (xt - x1 - 1.) * i / m, x1 + 1. + (xt - x1 - 1.) * (i + 1) / m
        N.quader(a, my - treppe, -1.6, b, my + treppe, z0 * (1 - (i + 1) / (m + 1)), 'treppe', 'uwns')
    for s in (-1, 1):  # Wangen
        y0, y1 = sorted((my + s * treppe, my + s * (treppe + 1.5)))
        N.quader(x1 + 1., y0, -1.6, (x1 + xt) / 2 + .5, y1, z0 + .3, 'stein', 'uw')
        N.quader((x1 + xt) / 2 + .5, y0, -1.6, xt + .3, y1, z0 * .45, 'stein', 'uw')


# ---------------------------------------------------------------- Weltkriegsdenkmal ----------------------------------------------------------------
BOGEN = [(21.9, 27.3), (19.0, 34.1), (16.2, 40.2), (12.9, 45.3), (9.2, 49.7), (4.4, 53.5), (-.8, 56.3), (-6.1, 58.3), (-12.4, 59.), (-18.3, 59.), (-23.6, 58.), (-29., 56.2), (-33.3, 53.8), (-37.1, 51.), (-40.9, 47.1), (-44.9, 41.3), (-47.7, 36.4), (-50.5, 29.2)]


def ww2(tex, aus):
    M = Mal('world-war-ii-memorial', tex, aus, name='World War II Memorial', atlas=(1024, 512, 256))
    M.foto('granit', 'concrete_wall_004', 3.5, einfarbig=True, hell=.44, farbe=(1.05, 1., .92), schmutz=.4, var=.08, streifen=.3)
    M.foto('mauer', 'white_sandstone_blocks_02', 5., einfarbig=True, hell=.42, farbe=(1.05, 1., .92), schmutz=.4, var=.08, streifen=.3)
    M.farbton('kranz', (.075, .095, .075), rau=.55, schmutz=.2, var=.1, streifen=.2, kante=0, dichte=.8)
    for st in (0, 1, 2):
        N = M.netz('ww2_%d' % st)
        for s in (-1, 1):
            p = [(x + (-14.5 - x) * .035, (y - .6) * .965) for x, y in BOGEN]
            l = [0.]
            for a, b in zip(p, p[1:]):
                l.append(l[-1] + math.dist(a, b))

            def an(d):
                k = max(i for i in range(len(l) - 1) if l[i] <= d + 1e-9)
                t = (d - l[k]) / (l[k + 1] - l[k])
                return p[k][0] + (p[k + 1][0] - p[k][0]) * t, p[k][1] + (p[k + 1][1] - p[k][1]) * t, math.degrees(math.atan2(p[k + 1][1] - p[k][1], p[k + 1][0] - p[k][0]))
            m0 = l[-1] / 2
            for i in range(28):  # Pfeiler, in der Mitte steht der Bogen
                d = 1.2 + (l[-1] - 2.4) * i / 27
                if abs(d - m0) < 6.2:
                    d += 6.4 if d > m0 else -6.4
                if not .5 < d < l[-1] - .5:
                    continue
                x, y, w = an(d)
                y *= s
                w *= s
                ab = N.marke()
                N.quader(x - .68, y - .45, -1.6, x + .68, y + .45, 5.2, 'granit', 'u', dreh=w)
                if st == 0:
                    N.quader(x - .82, y - .58, -1.6, x + .82, y + .58, .7, 'granit', 'u', dreh=w)
                    for v in (-1, 1):
                        N.dreh([(.58, 0.), (.44, .11), (.32, 0.)], 'kranz', 8, (0., 0.), zu=False)
                        ab2 = len(N.v) - 24
                        c, z = math.cos(math.radians(w)), math.sin(math.radians(w))
                        N.v[ab2:] = [(x + a * c - v * (.45 + h) * z, y + a * z + v * (.45 + h) * c, 3.9 - b * v) for a, b, h in N.v[ab2:]]
            x, y, _ = an(m0)
            y *= s
            # Torbau mit vier Bögen
            for i, j in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                N.quader(x + i * 2.6 - .95, y + j * 2.6 - .95, -1.6, x + i * 2.6 + .95, y + j * 2.6 + .95, 9., 'mauer', 'u')
            N.quader(x - 3.7, y - 3.7, 9., x + 3.7, y + 3.7, 11.2, 'mauer')
            N.quader(x - 4., y - 4., 11.2, x + 4., y + 4., 11.8, 'granit')
            N.quader(x - 3.2, y - 3.2, 11.8, x + 3.2, y + 3.2, 13.1, 'mauer', 'u')
        # Freiheitsmauer mit Sternen im Westen
        N.quader(-61., -12.6, -1.6, -59.6, 12.6, 2.7, 'mauer', 'u')
        stufe(M, st, N, (.1, .4, 1.))
    w = welt(38.889404, -77.040351, 0.)
    M.fertig(38.889404, -77.040351, 0., wikidata='Q1470020', sicht=1800, grund=[w(x, y) for x, y in ((21., 27.), (12., 46.), (-3., 58.), (-14., 61.), (-26., 58.), (-41., 48.), (-52., 28.), (-62., 13.), (-62., -13.), (-52., -28.), (-41., -48.), (-26., -58.), (-14., -61.), (-3., -58.), (12., -46.), (21., -27.))])


if __name__ == '__main__':
    a = argumente()
    for f in (a[2] if len(a) > 2 else 'monument,lincoln,kapitol,ww2').split(','):
        globals()[f](a[0], a[1])
