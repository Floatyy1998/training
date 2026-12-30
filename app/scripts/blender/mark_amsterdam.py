# Amsterdam (Strecke amsterdam, Grachtenrunde): Westerkerk, Königlicher Palast am Dam, Munttoren, Hauptbahnhof und Sint-Nicolaaskerk am Start und Ziel. Die Grachtenhäuser kommen aus dem Baukasten amsterdam.
# Umrisse und Teilhöhen aus OpenStreetMap, Rest an Fotos abgegriffen (nur angesehen). z = 0 Boden, Achsen in der ersten Zeile jeder Funktion.
# Aufruf: blender -b --factory-startup -P mark_amsterdam.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402
from mark_bau import Figuren, balustrade, docken, eckig, front, gebaelk, giebelfeld, halbkugel, kuppel, saeule, welt  # noqa: E402
from mark_kopenhagen import Boot, glatt, stab  # noqa: E402
from mark_teile_nord import abschluss, eck8, flaechig, gauben, huelle, kreisring, rechteck, satt, schornstein, seiten, spitze  # noqa: E402
from typ_kirchen import UNTEN, rund, tuer  # noqa: E402


def stoffe(M, stein=(.40, (1.10, 1., .82)), ziegel=(.12, (1.75, .92, .66)), dach=.06, kupfer=(.22, .40, .32)):
    M.foto('stein', 'sandstone_blocks_05', 2.8, einfarbig=True, hell=stein[0], farbe=stein[1], schmutz=.5, var=.10, streifen=.5, dreck=(.10, .092, .078))
    M.foto('ziegel', 'Bricks097', 1.5, einfarbig=True, hell=ziegel[0], farbe=ziegel[1], schmutz=.4, var=.12, streifen=.35)
    M.foto('dach', 'roof_slates_02', 2.4, einfarbig=True, hell=dach, farbe=(.97, 1., 1.06), schmutz=.3, var=.15, patina=.15, streifen=.25)
    M.farbton('glas', (.020, .027, .034), rau=.08, glanz=1.)
    M.farbton('unter', (.13, .115, .10), rau=.85)
    M.farbton('dunkel', (.014, .013, .012), rau=.95)
    M.farbton('blei', (.19, .205, .21), rau=.6, var=.15, streifen=.4)
    M.farbton('weiss', (.66, .65, .61), rau=.5)
    M.farbton('holz', (.04, .075, .05), rau=.5)
    M.farbton('laden', (.025, .05, .034), rau=.6)
    M.farbton('gold', (.82, .57, .14), rau=.28)
    M.farbton('uhr', (.02, .05, .13), rau=.4)
    M.farbton('kupfer', kupfer, rau=.6, schmutz=.45, var=.14, streifen=.65)
    docken(M, hell=stein[0], farbe=stein[1])


def geschoss(B, c, r, z0, z1, mat, oeffnung, saeulen=None, sims=.45, h=.8, smat='stein'):
    """Turmgeschoss der halben Breite r; oeffnung(L): Öffnungen je Seite; saeulen: (Halbmesser, Abstand) freistehend an den Ecken"""
    q, r0 = rechteck(c[0] - r, c[1] - r, c[0] + r, c[1] + r), r
    for a, b in seiten(q):
        B.wand(a, b, z1, mat, oeffnung(2 * r), z0=z0, sockel=z0 is None)
    if saeulen and B.st < 2:
        s, d = saeulen
        for i in (-1, 1):
            for j in (-1, 1):
                for u, v in ((r + d, r - .5), (r - .5, r + d)) if B.st == 0 else ((r + d * .7, r + d * .7),):
                    saeule(B, c[0] + i * u, c[1] + j * v, z0, z1 - z0 - h, s, smat, 'dorisch', True)
        r += d + s
        q = rechteck(c[0] - r, c[1] - r, c[0] + r, c[1] + r)
    B.profil(q, [(r0 - r, z1 - h), (0, z1 - h), (.1, z1 - h * .9), (.1, z1 - h * .5), (sims, z1 - h * .3), (sims, z1), (-r * .6, z1 + .25)], smat)


# ---------- Westerkerk ----------
def westerkerk(lib, aus):
    """x 93°, y 3° (nord 3): Turm im Westen (-x), dort läuft die Strecke vorbei"""
    M = Mal('westerkerk', lib, aus, name='Westerkerk', gross=1.8, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (.30, (1.09, 1., .83)), (.072, (1.42, .97, .78)))
    M.farbton('kblau', (.035, .10, .32), rau=.45, var=.06), M.farbton('krot', (.42, .03, .03), rau=.5, var=.06)

    def netze(st):
        B = huelle(M, 'wester', st, hoch=.9)
        N = B.N
        x0, x1, y0, y1, ym, H, HK, F = -22., 26.8, -17.6, 12.2, -2.6, 13.6, 22.5, 31.5
        fe = lambda u, z=3.4, b=2.5, h=5.6: rund(u, z, b, h, rahmen=.32, eisen='blei', masswerk='stein')
        for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1))):
            L = math.dist(a, b)
            us = [L * (i + .5) / 8 for i in range(8)]
            B.wand(a, b, H, 'ziegel', [fe(u) for u in us])
            for i in range(9):
                u = min(max(L * i / 8, .5), L - .5)
                B.kasten(a, b, u - .5, u + .5, UNTEN, H - .9, 0, .9, 'ziegel', ohne='u', fase=.3)
                B.kasten(a, b, u - .56, u + .56, 1.0, 1.5, 0, .98, 'stein')
            gebaelk(B, [a, b], H - .9, 1.1, .6, zu=False, zahn=False)
            balustrade(B, [a, b], H + .2, 1.1, zu=False)
        # Ostwand mit Eckteilen
        B.wand((x1, y0), (x1, y1), H, 'ziegel', [fe(3.6), fe(26.2)])
        gebaelk(B, [(x1, y0), (x1, y1)], H - .9, 1.1, .6, zu=False, zahn=False)
        B.wand((x0, y1), (x0, y0), H, 'ziegel', [fe(3.6, 4.2), fe(26.2, 4.2)])
        gebaelk(B, [(x0, y1), (x0, y0)], H - .9, 1.1, .6, zu=False, zahn=False)
        for y, s in ((y0, 1), (y1, -1)):                                            # Pultdächer der Seitenschiffe
            k = [(x0, y + s * .3, H + .2), (x1, y + s * .3, H + .2), (x1, ym - s * 7., H + 2.6), (x0, ym - s * 7., H + 2.6)]
            N.schraeg(k if s > 0 else k[::-1], 'dach')
            for x, f in ((x0, 1), (x1, -1)):                                        # Giebeldreiecke der Seitenschiffe
                k = [(x, y, H), (x, y, H + .2), (x, ym - s * 7., H + 2.6), (x, ym - s * 7., H)]
                N.flaeche(k if s * f > 0 else k[::-1], 'ziegel')
        # Hochschiff
        for a, b in (((x0 + .5, ym - 7.), (x1 + 1.4, ym - 7.)), ((x1 + 1.4, ym + 7.), (x0 + .5, ym + 7.))):
            L = math.dist(a, b)
            B.wand(a, b, HK, 'ziegel', [rund(L * (i + .5) / 8, 16.8, 2., 2.6, rahmen=.28, eisen='blei') for i in range(8)], z0=H, sockel=False)
            gebaelk(B, [a, b], HK - .8, 1., .55, zu=False, zahn=False)
        B.wand((x1 + 1.4, ym - 7.), (x1 + 1.4, ym + 7.), HK, 'ziegel', [rund(7., 7., 5., 9., rahmen=.4, eisen='blei', masswerk='stein')], giebel=F - HK)
        B.wand((x0 + .5, ym + 7.), (x0 + .5, ym - 7.), HK, 'ziegel', giebel=F - HK)
        satt(B, (x0 + .4, ym), (x1 + 1.5, ym), 7., HK + .2, F + .2, ue=.5, og=0)
        # zwei Querschiffe mit geschwungenen Giebeln
        for xa, xb in ((-14., -4.), (9.9, 19.9)):
            for a, b in (((xa, y0 - .5), (xb, y0 - .5)), ((xb, y1 + .4), (xa, y1 + .4))):
                P = B.lage(a, b)
                B.wand(a, b, HK - 1., 'ziegel', [rund(5., 3.4, 3.6, 7.6, rahmen=.4, eisen='blei', masswerk='stein'), rund(5., 16.2, 2.4, 2.8, rahmen=.3, eisen='blei')])
                for u in (.6, 9.4):
                    B.kasten(a, b, u - .6, u + .6, 1., HK - 1.9, 0, .35, 'stein', ohne='u')
                gebaelk(B, [a, b], HK - 1.9, 1., .55, zu=False, zahn=False)
                g = [(0, HK - .9), (10., HK - .9), (9.9, HK + .9), (8.4, HK + 1.6), (8., HK + 4.2), (6.9, HK + 5.4), (6.7, HK + 6.6), (5., HK + 8.4), (3.3, HK + 6.6), (3.1, HK + 5.4), (2., HK + 4.2), (1.6, HK + 1.6), (.1, HK + .9)]
                N.flaeche([P(u, z, .15) for u, z in g], 'ziegel'), N.flaeche([P(u, z, -.35) for u, z in g[::-1]], 'ziegel')
                for (u, z), (u2, z2) in zip(g[1:], g[2:] + g[:1]):
                    if abs(z - z2) + abs(u - u2) > .2 and st < 2:                  # heller Rand
                        N.schraeg([P(u, z, .32), P(u, z, -.4), P(u2, z2, -.4), P(u2, z2, .32)], 'stein')
                        k = lambda uu, zz: (uu + (5. - uu) * .07, zz - .35)
                        N.schraeg([P(u, z, .32), P(u2, z2, .32), P(*k(u2, z2), .32), P(*k(u, z), .32)], 'stein')
                if st < 2:
                    N.flaeche([P(5 + .9 * math.cos(math.tau * i / 12), HK + 2.6 + .9 * math.sin(math.tau * i / 12), .18) for i in range(12)], 'dunkel')
            for a, b in (((xb, y0 - .5), (xb, ym - 7.)), ((xb, ym + 7.), (xb, y1 + .4)), ((xa, ym - 7.), (xa, y0 - .5)), ((xa, y1 + .4), (xa, ym + 7.))):
                B.wand(a, b, HK - .9, 'ziegel', z0=H - 1., sockel=False)
            satt(B, ((xa + xb) / 2, y0 - .4), ((xa + xb) / 2, y1 + .3), 5., HK - .8, F - .6, ue=.3, og=-.1)
        # Turm: Backsteinschaft, Haustein, Holz unter Blei, Kaiserkrone
        c, r = (-26.4, ym), 4.9
        q = rechteck(c[0] - r, c[1] - r, c[0] + r, c[1] + r)
        for i, (a, b) in enumerate(seiten(q)):
            o = [tuer(r, 2.2, 3.6, rahmen=.5)] if i == 3 else []
            o += [rund(r, z, 1.5, 2.8, rahmen=.3, eisen='blei') for z in (9.4, 17.6)] + [rund(r, 26.6, 2.4, 5.4, 'dunkel', rahmen=.4, lamellen='blei', schritt=.55)]
            B.wand(a, b, 37., 'ziegel', o)
            for z in (0, 8.2, 16.4, 24.6):                                          # Eckquader
                for u in (.55, 2 * r - .55):
                    B.kasten(a, b, u - .55, u + .55, z + .8, z + 7.6, 0, .16, 'stein')
        for z in (7.9, 16.1, 24.3):
            B.gesims(q, z, v=.35, h=.55)
        gebaelk(B, q, 35.4, 1.7, .9, zahn=False)
        balustrade(B, q, 37.1, 1.3)
        flaechig(B, q, 37.1, 'blei')
        geschoss(B, c, 3.3, 37.1, 47.4, 'stein', lambda L: [rund(L / 2, 38.6, 2., 5.2, 'dunkel', rahmen=.35, lamellen='blei', schritt=.5)], (.42, .75), .5, 1.2)
        for a, b in seiten(rechteck(c[0] - 3.3, c[1] - 3.3, c[0] + 3.3, c[1] + 3.3)):  # Zifferblätter über dem Hausteingeschoss
            if st < 2:
                B.kasten(a, b, 3.3 - 1.7, 3.3 + 1.7, 46.4, 50.2, .9, 1.35, 'stein', ohne='u')
                P = B.lage(a, b)
                v = B.lage(P(0, 0, 1.36)[:2], P(6.6, 0, 1.36)[:2])
                B.uhr(P(0, 0, 1.36)[:2], P(6.6, 0, 1.36)[:2], 3.3, 48.3, 1.45)
        geschoss(B, c, 2.7, 47.4, 57., 'blei', lambda L: [rund(L / 2, 50.8, 1.5, 3.6, 'dunkel', rahmen=.3, gewaende='blei', lamellen='blei', schritt=.5)], (.34, .55), .45, 1., 'blei')
        geschoss(B, c, 1.95, 57., 66.6, 'blei', lambda L: [rund(L / 2, 58.4, 1.4, 5., 'dunkel', rahmen=.25, gewaende='blei')], (.26, .4), .4, .9, 'blei')
        n = (20, 12, 8)[st]
        N.dreh([(1.7, 66.6), (1.5, 68.2), (1.1, 69.)], 'blei', n=n, mitte=c, zu=False)
        # Krone: goldener Reif, blaue Haube mit goldenen Bügeln und roter Kern, Reichsapfel, Wetterfahne
        N.dreh([(1.1, 69.), (1.9, 69.4), (2.05, 70.4), (1.75, 70.6)], 'gold', n=n, mitte=c, zu=False)
        N.dreh([(1.75, 70.5), (2.35, 71.8), (2.45, 72.9), (1.9, 74.3), (.9, 75.2), (.35, 75.5)], 'kblau', n=n, mitte=c, zu=False)
        if st < 2:
            for k in range(8):
                w = math.tau * k / 8
                S = Boot(B, c, math.degrees(w))
                pr = [(1.95, 70.4), (2.45, 71.8), (2.56, 72.9), (2., 74.4), (.95, 75.35), (.3, 75.6)]
                for (ra, za), (rb, zb) in zip(pr, pr[1:]):
                    stab(S, (ra, 0, za), (rb, 0, zb), .11, .11, 'gold', 4)
                N.dreh([(0, 70.2), (.28, 70.7), (0, 71.3)], 'krot' if k % 2 else 'gold', n=6, mitte=(c[0] + 2. * math.cos(w), c[1] + 2. * math.sin(w)), zu=False)
        N.dreh([(.3, 75.4), (.55, 75.9), (.3, 76.4), (.1, 76.6), (.07, 83.5), (0, 85.)], 'gold', n=(8, 6, 4)[st], mitte=c, zu=False)
        if st < 2:
            N.quader(c[0] - .9, c[1] - .03, 80.6, c[0] + .9, c[1] + .03, 81.6, 'gold')
        return [N]
    abschluss(M, netze, (.1, .4, 1.5))
    w = welt(52.374542, 4.883934, 3.)
    M.fertig(52.374542, 4.883934, 3., wikidata='Q591077', sicht=6000, front=273., deckt=['westerkerk'], grund=[w(*p) for p in ((-32, -8.5), (-23, -8.5), (-23, -20), (29, -20), (29, 14.5), (-23, 14.5), (-23, 3.3), (-32, 3.3))])


# ---------- Königlicher Palast ----------
def paleis_op_de_dam(lib, aus):
    """x 91°, y 1° (nord 1): Schauseite +x zum Dam"""
    M = Mal('royal-palace-amsterdam', lib, aus, name='Royal Palace of Amsterdam', gross=1.8, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (.30, (1.18, 1., .78)), kupfer=(.30, .56, .43))

    def netze(st):
        B, F = huelle(M, 'palast', st, hoch=1.), Figuren(M, 'kupfer', (900, 160, 0))
        N = B.N
        H = 24.6
        fen = lambda u, z, h, b=1.5: eckig(u, z, b, h, rahmen=.24, sprosse='weiss')
        def achse(i, u):
            return [fen(u, 1.6, 1.7, 1.3), fen(u, 6.2, 4.2), fen(u, 11.4, 1.7), fen(u, 15.4, 3.6), fen(u, 20.2, 1.5)]
        reihen = ((1.6, 1.3, 1.7), (6.2, 1.5, 4.2), (11.4, 1.5, 1.7), (15.4, 1.5, 3.6), (20.2, 1.5, 1.5))

        def ordnung(a, b, n, rand=0.):                                              # zwei Pilasterordnungen übereinander
            if st == 2:
                return
            L = math.dist(a, b)
            for i in range(n + 1):
                u = min(max(rand + (L - 2 * rand) * i / n, .55), L - .55)
                for z0, z1 in ((5.2, 13.1), (14.6, 22.4)):
                    B.kasten(a, b, u - .45, u + .45, z0, z1, 0, .3, 'stein', ohne='u')
                    if st == 0:
                        B.kasten(a, b, u - .6, u + .6, z1 - .95, z1 - .1, 0, .48, 'stein')
                        B.kasten(a, b, u - .58, u + .58, z0, z0 + .45, 0, .42, 'stein', ohne='u')
        # Front in fünf Stücken: Ecken 3, Zwischenstück 5, Mitte 7 Achsen
        x0, xe, xz, xm = -28., 31., 28.6, 33.
        P5 = [(-40.3, -29.4, xe, 3), (-29.4, -13., xz, 5), (-13., 13., xm, 7), (13., 29.4, xz, 5), (29.4, 40.3, xe, 3)]
        for ya, yb, x, n in P5:
            tor = (lambda i, u: [rund(u, .15, 1.35, 2.5, 'dunkel', rahmen=.25)] + achse(i, u)[1:]) if n == 7 else achse
            front(B, (x, ya), (x, yb), None, H, 'stein', n, tor, boden=True)
            ordnung((x, ya), (x, yb), n)
        for (ya, yb, x, n), (yc, yd, xx, m) in zip(P5, P5[1:]):
            a, b = ((x, yb), (xx, yb)) if xx < x else ((x, yb), (xx, yb))
            B.wand((max(x, xx), yb) if xx < x else (min(x, xx), yb), (min(x, xx), yb) if xx < x else (max(x, xx), yb), H, 'stein')
        # Seiten und Rückseite glatt mit aufgesetzten Fenstern
        r = [(x0, -40.3), (xe, -40.3), (xe, 40.3), (x0, 40.3)]
        for a, b, n in ((r[0], r[1], 15), (r[2], r[3], 15), (r[3], r[0], 21)):
            glatt(B, a, b, H, 'stein', n, reihen)
            ordnung(a, b, n)
        um = [(x0, -40.3), (xe, -40.3), (xe, -29.4), (xz, -29.4), (xz, -13.), (xm, -13.), (xm, 13.), (xz, 13.), (xz, 29.4), (xe, 29.4), (xe, 40.3), (x0, 40.3)]
        B.gesims(um, 5., v=.3, h=.5), B.gesims(um, 13.2, v=.45, h=1.1)
        gebaelk(B, um, 22.5, 2.1, 1.)
        # Giebelfeld mit Relief und drei Standbildern
        giebelfeld(B, (xm, -13.), (xm, 13.), H, 6.2)
        satt(B, (xm - .2, 0), (12., 0), 13., H, H + 6., ue=.0, og=0)
        if st == 0:
            for y, h in ((-7.6, 1.8), (-5.4, 2.4), (-3.3, 3.), (-1.4, 3.5), (0, 3.9), (1.5, 3.5), (3.4, 3.), (5.5, 2.4), (7.7, 1.8)):
                N.dreh([(.7, H + .5), (.62, H + h * .55), (.35, H + h * .8), (.42, H + h * .9), (0, H + h + .3)], 'stein', n=6, mitte=(xm + .12, y), zu=False)
        for y, z, h in ((0, H + 6.4, 4.4), (-12.6, H + .5, 3.6), (12.6, H + .5, 3.6)):
            N.quader(xm - .9, y - .7, z - .6, xm + .4, y + .7, z, 'stein', ohne='u')
            F.figur(xm - .3, y, z, h, 90.)
        # Walmdächer der vier Flügel, Eckpavillons höher
        T = H + .1
        for p, q_, h in (((19.6, -39.), (19.6, 39.), 9.), ((-18.6, -39.), (-18.6, 39.), 9.), ((-20., -31.), (20., -31.), 9.), ((-20., 31.), (20., 31.), 9.), ((-20, 0), (20, 0), 9.)):
            satt(B, p, q_, h, T, T + 5.4, ue=.3, og=0, walm=(6., 6.) if abs(p[0] - q_[0]) < 1 else (0., 0.))
        for y in (-34.8, 34.8):
            satt(B, (30.8, y), (14., y), 5.4, T, T + 5.8, ue=.2, og=0, walm=(4., 0.))
        for x, y in ((19.6, -22), (19.6, -14), (19.6, 14), (19.6, 22), (-18.6, -20), (-18.6, 20), (0, -31), (0, 31)):
            schornstein(B, x, y, T + 3., T + 7.6, 1.2, 2.4, 'stein', 2)
        if st < 2:
            for y in (-24., -18., 18., 24.):                                        # runde Dachgauben zum Dam
                N.quader(25.2, y - .7, T + 1.2, 27., y + .7, T + 2.9, 'dach', ohne='u')
                N.flaeche([(27.03, y - .45, T + 1.5), (27.03, y + .45, T + 1.5), (27.03, y + .45, T + 2.6), (27.03, y - .45, T + 2.6)], 'glas')
        flaechig(B, rechteck(x0 + .5, -40., xz - .3, 40.), H + .05, 'blei')
        # Kuppelturm: Sockel, Tambour mit Säulen, Kuppel, Laterne mit dem Schiff als Wetterfahne
        c, n = (21.6, 0.), (32, 16, 8)[st]
        eck8(B, c, 6.1, T + 2., T + 7.6, 'stein')
        B.eck([(6.1, T + 7.2), (6.7, T + 7.6), (6.7, T + 8.2), (4., T + 8.3)], 'stein', c)
        z0, z1 = T + 8.2, T + 16.2
        N.dreh([(4.2, z0), (4.2, z1)], 'stein', n=n, mitte=c, zu=False)
        for i in range(8 if st < 2 else 0):
            w = math.tau * i / 8
            e, f = math.cos(w), math.sin(w)
            G = lambda s, z, v=4.24: (c[0] + e * v - f * s, c[1] + f * v + e * s, z)
            N.flaeche([G(-.75, z0 + 1.), G(.75, z0 + 1.), G(.75, z0 + 4.6), G(.4, z0 + 5.3), G(-.4, z0 + 5.3), G(-.75, z0 + 4.6)], 'dunkel')
            for s in (-.25, .25):
                saeule(B, c[0] + 5. * math.cos(w + math.pi / 8 + s * .45), c[1] + 5. * math.sin(w + math.pi / 8 + s * .45), z0, z1 - z0, .33, schlicht=True)
        N.dreh([(4.1, z1 - .2), (5.5, z1), (5.5, z1 + .7), (6., z1 + .9), (6., z1 + 1.3), (4.9, z1 + 1.5)], 'stein', n=n, mitte=c, zu=False)
        kuppel(B, c, halbkugel(4.9, z1 + 1.4, 5.2, 1.4, 8), 'kupfer', rippen=8, breit=.4, dick=.18, rmat='kupfer')
        zl = z1 + 6.4
        N.dreh([(1.5, zl - .1), (1.7, zl + .2), (1.1, zl + .4), (1.1, zl + 3.), (1.6, zl + 3.2), (1.5, zl + 3.5), (.9, zl + 4.6), (.2, zl + 5.4), (.08, zl + 7.4)], 'blei', n=(12, 8, 6)[st], mitte=c, zu=False)
        if st < 2:
            for i in range(6):
                w = math.tau * i / 6
                e, f = math.cos(w), math.sin(w)
                N.flaeche([(c[0] + e * 1.12 - f * s, c[1] + f * 1.12 + e * s, z) for s, z in ((-.3, zl + .7), (.3, zl + .7), (.3, zl + 2.7), (-.3, zl + 2.7))], 'dunkel')
            N.flaeche([(c[0], c[1] + y, z) for y, z in ((-.9, zl + 7.8), (-.6, zl + 7.3), (.6, zl + 7.3), (1., zl + 7.9), (.2, zl + 9.), (-.5, zl + 8.8))], 'gold')
            N.flaeche([(c[0] - .02, c[1] + y, z) for y, z in ((-.9, zl + 7.8), (-.6, zl + 7.3), (.6, zl + 7.3), (1., zl + 7.9), (.2, zl + 9.), (-.5, zl + 8.8))][::-1], 'gold')
        return [N, F.netz(st)]
    abschluss(M, netze, (.12, .4, 1.5))
    w = welt(52.373148, 4.891336, 1.)
    M.fertig(52.373148, 4.891336, 1., wikidata='Q1056152', name_lokal='Koninklijk Paleis', sicht=4000, front=91., deckt=['royal-palace-of-amsterdam', 'royal-palace-amsterdam'], grund=[w(*p) for p in rechteck(-30, -42, 35, 42)])


# ---------- Munttoren ----------
def munttoren(lib, aus):
    """x 146°, y 56° (nord 56): runder Rest des Stadttors, darauf der Glockenturm von 1620"""
    M = Mal('munttoren', lib, aus, name='Munttoren', gross=1.2, orm=True, atlas=(1024, 1024, 512))
    stoffe(M, (.42, (1.09, 1., .84)), (.14, (1.7, .92, .66)))

    def netze(st):
        B = huelle(M, 'munt', st, hoch=.7)
        N, c, R, n = B.N, (0., 0.), 4.25, 8
        k = B.ringn(R, c, n)
        for i, (a, b) in enumerate(seiten(k)):
            L = math.dist(a, b)
            o = [tuer(L / 2, 1.3, 2.3, rahmen=.28)] if i == 0 else [eckig(L / 2, 1.8, .9, 1.7, rahmen=.18, sprosse='weiss')]
            o += [rund(L / 2, 5.8, 1.3, 1.7, 'ziegel', rahmen=.22, gewaende='ziegel'), rund(L / 2, 10., 1.6, 2.4, 'ziegel', rahmen=.22, gewaende='ziegel')]
            B.wand(a, b, 14.6, 'ziegel', o)
            for z in ((.9, 2.3, 3.7) if st == 0 else ()):                            # helle Ecksteine
                for u in (.22, L - .22):
                    B.kasten(a, b, u - .22, u + .22, z, z + .5, 0, .06, 'stein')
        for z in (4.9, 9.3):
            B.gesims(k, z, v=.16, h=.32)
        gebaelk(B, k, 14.0, .8, .45, zahn=False)
        # achteckiges Geschoss unter Bleiplatten mit Schallbögen, geschweifte Haube mit vier Zifferblättern
        r = 3.75
        q = B.ringn(r, c, n)
        for i, (a, b) in enumerate(seiten(q)):
            L, P = math.dist(a, b), B.lage(a, b)
            B.wand(a, b, 23.6, 'blei', [rund(L / 2, 16.2, 1.5, 4.2, 'laden', rahmen=.24, gewaende='blei', lamellen='blei', schritt=.4)] if i % 2 == 0 else (), z0=14.6, sockel=False)
            B.kasten(a, b, 0, .3, 15., 22.8, 0, .22, 'blei', ohne='u'), B.kasten(a, b, L - .3, L, 15., 22.8, 0, .22, 'blei', ohne='u')
            if i % 2 == 0 and st < 2:
                N.flaeche([P(L / 2 + 1.25 * math.cos(math.pi * s / 8), 23.6 + .9 * math.sin(math.pi * s / 8), .5) for s in range(9)], 'blei')
        B.eck([(r, 22.8), (r + .15, 23.), (r + .6, 23.4), (r + .6, 23.8), (r + .05, 24.1), (3.1, 24.8), (2.55, 25.8), (2.3, 27.4), (2.3, 28.2), (2.5, 28.3), (2.5, 28.6), (1.9, 28.7)], 'blei', c)
        for i in range(4 if st < 2 else 0):
            w = math.tau * i / 4
            e, f = math.cos(w), math.sin(w)
            a, b = (2.95 * e + 2. * f, 2.95 * f - 2. * e), (2.95 * e - 2. * f, 2.95 * f + 2. * e)
            B.kasten(a, b, .6, 3.4, 24.6, 27.6, -.7, -.02, 'blei', ohne='u')
            B.uhr(a, b, 2., 26.2, 1.6, 'dunkel')
        # offene Laterne mit dem Glockenspiel
        for i in range(8 if st < 2 else 0):
            w = math.tau * (i + .5) / 8
            N.quader(2.05 * math.cos(w) - .22, 2.05 * math.sin(w) - .22, 28.6, 2.05 * math.cos(w) + .22, 2.05 * math.sin(w) + .22, 32.8, 'blei', ohne='ou')
        N.dreh([(.8 if st < 2 else 2., 28.6), (.8 if st < 2 else 2., 33.)], 'dunkel', n=8, zu=False)
        if st == 0:
            for i in range(8):
                w = math.tau * i / 8
                for z in (29.4, 31.):
                    N.dreh([(0, z), (.42, z), (.28, z + .2), (.22, z + .6), (0, z + .7)], 'kupfer', n=7, mitte=(1.5 * math.cos(w), 1.5 * math.sin(w)), zu=False)
        B.eck([(0, 32.6), (2.1, 32.6), (2.75, 32.9), (2.75, 33.3), (1.7, 33.8), (1.2, 34.2), (1.2, 34.6)], 'blei', c)
        # durchbrochene Krone, goldene Kugel, Wetterfahne
        for i in range(8 if st < 2 else 4):
            S = Boot(B, c, 360. * i / (8 if st < 2 else 4))
            pr = [(1.15, 34.4), (1.55, 35.3), (1.45, 36.2), (.95, 37.), (.15, 37.5)]
            for (ra, za), (rb, zb) in zip(pr, pr[1:]):
                stab(S, (ra, 0, za), (rb, 0, zb), .13, .12, 'weiss', 4)
        N.dreh([(.1, 37.3), (.42, 37.8), (.42, 38.2), (.1, 38.7), (.05, 40.2), (0, 41.6)], 'gold', n=7, zu=False)
        if st < 2:
            N.quader(-.5, -.02, 40.4, .5, .02, 40.9, 'gold')
        return [N]
    abschluss(M, netze, (.07, .3, 1.))
    w = welt(52.367057, 4.893212, 56.)
    M.fertig(52.367057, 4.893212, 56., wikidata='Q1149661', sicht=4000, front=56., deckt=['munttoren'], grund=[w(*p) for p in kreisring((0, 0), 4.7, 10)])


# ---------- Hauptbahnhof ----------
def centraal(lib, aus):
    """x 120°, y 30° (nord 30), Nullpunkt in der Mitte der Schauseite -y zur Stadt: Mittelbau mit zwei Uhrtürmen, Eckbauten, dahinter die Bahnsteighallen"""
    M = Mal('amsterdam-centraal', lib, aus, name='Amsterdam Centraal', gross=1.8, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (.42, (1.16, 1., .74)), (.13, (1.9, .86, .58)), .07)
    M.farbton('stahl', (.10, .115, .12), rau=.5, var=.1), M.farbton('hallenglas', (.09, .115, .125), rau=.18, glanz=.8, var=.1)

    def netze(st):
        B = huelle(M, 'centraal', st, hoch=1.)
        N = B.N
        fe = lambda u, z, h, b=1.7: rund(u, z, b, h, rahmen=.28, gewaende='stein', eisen=None, sprosse='weiss')

        def dach(x0, x1, y0, y1, z, h, k=5.):                                       # steiles gekapptes Dach
            a, b = rechteck(x0, y0, x1, y1), rechteck(x0 + k * .8, y0 + k * .8, x1 - k * .8, y1 - k * .8)
            for i in range(4):
                j = (i + 1) % 4
                N.schraeg([(*a[i], z), (*a[j], z), (*b[j], z + h), (*b[i], z + h)], 'dach')
            flaechig(B, b, z + h, 'blei')

        def trakt(x0, x1, y0, y1, H, n, vorn, hinten=True):
            q = rechteck(x0, y0, x1, y1)
            front(B, q[0], q[1], None, H, 'ziegel', n, vorn, boden=True)
            for a, b in ((q[1], q[2]), (q[3], q[0])) + (((q[2], q[3]),) if hinten else ()):
                B.wand(a, b, H, 'ziegel')
            for z in (5.4, 10.6):
                if z < H - 2:
                    B.gesims(q[:2], z, v=.2, h=.5, zu=False)
            if st < 2:                                                             # helle Bänder im Backstein
                P, L = B.lage(q[0], q[1]), x1 - x0
                for z in (1.6, 3.2, 7.2, 8.8, 12.4):
                    if z < H - 1:
                        w = L / n
                        for i in range(n + 1):
                            u0, u1 = max(0, (i - .5) * w + 1.2), min(L, (i + .5) * w - 1.2)
                            if u1 - u0 > .2:
                                N.flaeche([P(u0, z, .03), P(u1, z, .03), P(u1, z + .3, .03), P(u0, z + .3, .03)], 'stein')
            gebaelk(B, q, H - 1., 1.2, .6, zahn=False)
        zwei = lambda i, u: [fe(u, 1., 3.2), fe(u, 6.8, 2.6)]
        drei = lambda i, u: [fe(u, 1., 3.2), fe(u, 6.8, 2.8), fe(u, 12.2, 2., 1.5)]
        for s in (-1, 1):
            a, b = sorted((s * 22., s * 76.))
            trakt(a, b, -.5, 17., 12.4, 13, zwei)                                   # Flügel
            satt(B, (a, 8.2), (b, 8.2), 8.7, 12.6, 18.4, ue=.3, og=0)
            gauben(B, (a, 8.2), (b, 8.2), 8.7, 12.6, 18.4, 7, 1.7, 1.3, .2, 'ziegel', beide=False)
            a, b = sorted((s * 76., s * 91.))                                       # Eckbau
            trakt(a, b, -4., 17., 16.6, 4, drei)
            dach(a, b, -4., 17., 16.8, 7.)
            a, b = sorted((s * 91., s * 118.))
            trakt(a, b, 1., 15., 9., 7, lambda i, u: [fe(u, 1., 3.4)])
            satt(B, (a, 8.), (b, 8.), 7., 9.2, 13.2, ue=.3, og=0)
        # Mittelbau: drei große Bögen, Giebel, zwei Türme
        trakt(-22., 22., -7., 18., 19.4, 9, lambda i, u: [rund(u, .2, 3., 4., 'dunkel', rahmen=.35), fe(u, 7., 3., 1.9), fe(u, 12.6, 3.4, 2.2)])
        dach(-22., 22., -7., 18., 19.6, 8.5, 6.)
        P = B.lage((-7., -7.6), (7., -7.6))
        B.kasten((-7., -7.6), (7., -7.6), 0, 14., UNTEN, 21., -.6, 0, 'ziegel', ohne='u')
        if st < 2:
            for u in (2.6, 7., 11.4):
                k = [(u - 1.6, .2), (u + 1.6, .2), (u + 1.6, 4.2), (u + 1.1, 5.4), (u, 6.), (u - 1.1, 5.4), (u - 1.6, 4.2)]
                N.flaeche([P(x, z, .04) for x, z in k], 'dunkel')
                k = [(u - 1.4, 8.2), (u + 1.4, 8.2), (u + 1.4, 14.), (u + 1., 15.2), (u, 15.8), (u - 1., 15.2), (u - 1.4, 14.)]
                N.flaeche([P(u + (x - u) * 1.2, 12. + (z - 12.) * 1.09, .04) for x, z in k], 'stein'), N.flaeche([P(x, z, .07) for x, z in k], 'glas')
            for z in (6.6, 16.8, 20.4):
                B.kasten((-7., -7.6), (7., -7.6), 0, 14., z, z + .5, 0, .3, 'stein')
        N.flaeche([P(0, 21.), P(14., 21.), P(11., 23.6), P(10.4, 25.6), P(7., 28.4), P(3.6, 25.6), P(3., 23.6)], 'ziegel')
        N.flaeche([P(3., 23.6, -.6), P(3.6, 25.6, -.6), P(7., 28.4, -.6), P(10.4, 25.6, -.6), P(11., 23.6, -.6), P(14., 21., -.6), P(0, 21., -.6)], 'ziegel')
        if st < 2:
            N.flaeche([P(7. + 1.9 * math.cos(math.tau * i / 14), 23.6 + 1.9 * math.sin(math.tau * i / 14), .05) for i in range(14)], 'stein')
            g = [(14., 21.), (11., 23.6), (10.4, 25.6), (7., 28.4), (3.6, 25.6), (3., 23.6), (0, 21.)]
            for (u, z), (u2, z2) in zip(g, g[1:]):
                N.schraeg([P(u, z, .25), P(u, z, -.7), P(u2, z2, -.7), P(u2, z2, .25)][::-1], 'stein')
        for s in (-1, 1):
            c, t = (s * 12.4, -6.2), 3.6
            q = rechteck(c[0] - t, c[1] - t, c[0] + t, c[1] + t)
            for i, (a, b) in enumerate(seiten(q)):
                B.wand(a, b, 29.4, 'ziegel', [fe(t, 1.2, 3., 1.5), fe(t, 7.4, 2.8, 1.5), fe(t, 13., 2.6, 1.5)] if i == 0 else ())
                for u in (.45, 2 * t - .45):
                    B.kasten(a, b, u - .45, u + .45, .8, 28.4, 0, .25, 'stein' if st else 'ziegel', ohne='u')
                if st < 2:
                    B.uhr(a, b, t, 24., 1.9)
                    B.kasten(a, b, 0, 2 * t, 19.4, 20., 0, .3, 'stein'), B.kasten(a, b, 0, 2 * t, 27., 27.4, 0, .28, 'stein')
            gebaelk(B, q, 28.4, 1.2, .6, zahn=False)
            for x, y in q:
                spitze(B, x, y, 29.6, 33., .8, 'stein')
            spitze(B, *c, 29.6, 39.4, t * 1.38, 'dach')
            if st < 2:
                N.dreh([(.12, 39.2), (.3, 39.7), (.06, 40.2), (.04, 42.4)], 'gold', n=6, mitte=c, zu=False)
        # Bahnsteighallen: zwei lange Tonnen quer dahinter
        n = (12, 8, 5)[st]
        for y0, y1, h in ((19., 62., 20.), (64., 108., 20.)):
            m, rr = (y0 + y1) / 2, (y1 - y0) / 2
            k = [(m - rr * math.cos(math.pi * i / n), 7. + (h - 7.) * math.sin(math.pi * i / n)) for i in range(n + 1)]
            for i, ((ya, za), (yb, zb)) in enumerate(zip(k, k[1:])):
                N.schraeg([(-150., ya, za), (150., ya, za), (150., yb, zb), (-150., yb, zb)], 'hallenglas' if n // 4 <= i < n - n // 4 else 'dach')
            for x, f in ((-150., 1), (150., -1)):
                N.flaeche([(x, y, z) for y, z in k][::f], 'hallenglas')
            for a, b in (((-150., y0), (150., y0)), ((150., y1), (-150., y1)), ((150., y0), (150., y1)), ((-150., y1), (-150., y0))):
                B.wand(a, b, 7., 'ziegel')
            if st == 0:
                for j in range(26):
                    x = -148. + 296. * j / 25
                    for (ya, za), (yb, zb) in zip(k, k[1:]):
                        N.schraeg([(x - .18, ya, za + .06), (x + .18, ya, za + .06), (x + .18, yb, zb + .06), (x - .18, yb, zb + .06)], 'stahl')
        return [N]
    abschluss(M, netze, (.1, .4, 1.6))
    lon, lat = welt(52.379134, 4.90053, 30.)(17., -88.)
    w = welt(lat, lon, 30.)
    M.fertig(lat, lon, 30., wikidata='Q800587', name_lokal='Amsterdam Centraal', sicht=4000, front=210., deckt=['amsterdam-central-station'], grund=[w(*p) for p in ((-218, -14), (218, -14), (218, 182), (-218, 182))])


# ---------- Sint-Nicolaaskerk ----------
def sint_nicolaas(lib, aus):
    """x 240°, y 150° (nord 150): zwei Fronttürme bei -y zum Wasser, achteckige Vierungskuppel"""
    M = Mal('sint-nicolaaskerk', lib, aus, name='Basilica of Saint Nicholas', gross=1.6, orm=True, atlas=(1024, 1024, 512))
    stoffe(M, (.27, (1.10, 1., .82)), (.075, (1.38, .98, .80)))

    def netze(st):
        B = huelle(M, 'nicolaas', st, hoch=.9)
        N = B.N
        fe = lambda u, z, h, b=1.7: rund(u, z, b, h, rahmen=.28, eisen='blei')
        x0, x1, y0, y1, H, HK = -10.8, 10.8, -20., 20., 9.6, 17.4
        for a, b in (((x0, y1), (x0, y0)), ((x1, y0), (x1, y1))):
            B.wand(a, b, H, 'ziegel', [fe(40 * (i + .5) / 7, 3., 3.6) for i in range(7)])
            gebaelk(B, [a, b], H - .8, 1., .5, zu=False, zahn=False)
        for s in (-1, 1):
            k = [(s * 10.8, y0, H + .2), (s * 10.8, y1, H + .2), (s * 5.6, y1, H + 2.8), (s * 5.6, y0, H + 2.8)]
            N.schraeg(k if s > 0 else k[::-1], 'dach')
            a, b = ((5.6, y0), (5.6, y1)) if s > 0 else ((-5.6, y1), (-5.6, y0))
            B.wand(a, b, HK, 'ziegel', [fe(40 * (i + .5) / 7, 13., 2.2, 1.5) for i in range(7)], z0=H, sockel=False)
            # Querhaus
            q = ((s * 13., 3.), (s * 13., 13.)) if s > 0 else ((s * 13., 13.), (s * 13., 3.))
            B.wand(*q, HK, 'ziegel', [rund(5., 6., 4., 6., rahmen=.35, eisen='blei', masswerk='stein')], giebel=5.4)
            B.wand((min(0, s * 13.), 3.), (max(0, s * 13.), 3.), HK, 'ziegel'), B.wand((max(0, s * 13.), 13.), (min(0, s * 13.), 13.), HK, 'ziegel')
            satt(B, (s * 13., 8.), (0, 8.), 5., HK + .1, HK + 5.5, ue=.3, og=.2)
        satt(B, (0, y0), (0, y1), 5.6, HK + .1, HK + 5.9, ue=.3, og=.2)
        B.wand((5.6, y1), (-5.6, y1), HK, 'ziegel', giebel=5.8), B.wand((x1, y1), (x0, y1), H, 'ziegel')
        k = [(5. * math.cos(math.pi * i / 8), y1 + 4.4 * math.sin(math.pi * i / 8)) for i in range(9)]
        for a, b in zip(k, k[1:]):
            B.wand(a, b, 13., 'ziegel', [fe(math.dist(a, b) / 2, 5., 3.4, 1.)] if st < 2 else ())
            N.schraeg([(*a, 13.), (*b, 13.), (0, y1, 17.)], 'dach')
        # Schauseite mit Rosette zwischen den Türmen
        B.wand((-5.4, -21.8), (5.4, -21.8), HK, 'ziegel', [tuer(5.4, 2.6, 3.8, rahmen=.6, tief=.9), tuer(1.9, 1.4, 2.8, rahmen=.35), tuer(8.9, 1.4, 2.8, rahmen=.35)], giebel=5.6)
        P = B.lage((-5.4, -21.8), (5.4, -21.8))
        if st < 2:
            for r, m, v in ((2.7, 'stein', .06), (2.2, 'glas', .1)):
                N.flaeche([P(5.4 + r * math.cos(math.tau * i / 20), 11.6 + r * math.sin(math.tau * i / 20), v) for i in range(20)], m)
            for i in range(8):
                w = math.tau * i / 8
                e, f = math.cos(w), math.sin(w)
                N.flaeche([P(5.4 + e * r - f * d, 11.6 + f * r + e * d, .14) for r, d in ((.4, -.07), (2.2, -.07), (2.2, .07), (.4, .07))], 'stein')
            for z in (7.4, 15.6):
                B.kasten((-5.4, -21.8), (5.4, -21.8), 0, 10.8, z, z + .4, 0, .25, 'stein')
        N.schraeg([(-5.4, -21.8, HK), (0, -21.8, HK + 5.6), (0, y0, HK + 5.6), (-5.4, y0, HK)][::-1], 'dach'), N.schraeg([(5.4, -21.8, HK), (0, -21.8, HK + 5.6), (0, y0, HK + 5.6), (5.4, y0, HK)], 'dach')
        for s in (-1, 1):
            c, t = (s * 8.2, -22.), 3.
            q = rechteck(c[0] - t, c[1] - t, c[0] + t, c[1] + t)
            for a, b in seiten(q):
                B.wand(a, b, 27., 'ziegel', [fe(t, 3., 2.8, 1.3), fe(t, 11., 2.6, 1.2)] + [rund(t + d, 20.6, 1.1, 3., 'dunkel', rahmen=.22, lamellen='blei', schritt=.45) for d in (-1., 1.)])
                for u in (.4, 2 * t - .4):
                    B.kasten(a, b, u - .4, u + .4, .8, 26., 0, .2, 'stein', ohne='u')
            for z in (8.6, 18.6):
                B.gesims(q, z, v=.25, h=.4)
            gebaelk(B, q, 26., 1.1, .55, zahn=False)
            B.eck([(2.9, 27.1), (2.7, 28.6), (2.0, 29.8), (1.5, 30.2), (1.5, 32.6), (1.85, 32.8), (1.7, 33.6), (1., 34.8), (.2, 35.8), (.1, 37.6)], 'dach', c)
            B.kreuz(*c, 37.4, 1.8, 'gold', .14)
        # Vierungsturm mit Kuppel
        c = (0., 8.)
        eck8(B, c, 5.6, HK, 29., 'ziegel')
        for i, (a, b) in enumerate(seiten(B.ringn(5.62, c))):
            L, P = math.dist(a, b), B.lage(a, b)
            if st < 2:
                for u in (L * .3, L * .7):
                    for r, m, v in ((1.25, 'stein', .04), (1., 'glas', .07)):
                        N.flaeche([P(u - .6 * r, 23.2, v), P(u + .6 * r, 23.2, v), P(u + .6 * r, 26., v), P(u + .3 * r, 26.7, v), P(u - .3 * r, 26.7, v), P(u - .6 * r, 26., v)], m)
                B.kasten(a, b, 0, .5, 20., 28.4, 0, .25, 'stein', ohne='u')
        B.eck([(5.6, 28.4), (6.3, 29.), (6.3, 29.6), (5.5, 29.8), (5.4, 32.), (4.7, 35.2), (3.4, 37.8), (1.9, 39.4)], 'blei', c)
        if st < 2:
            B.eck([(5.62, 28.3), (6.35, 28.9), (6.35, 29.65), (5.5, 29.85)], 'stein', c)
        B.eck([(1.6, 39.2), (1.6, 43.4), (2., 43.7), (1.8, 44.4), (1., 45.8), (.2, 46.8), (.1, 49.)], 'blei', c)
        for i in range(8 if st < 2 else 0):
            w = math.tau * i / 8
            e, f = math.cos(w), math.sin(w)
            N.flaeche([(c[0] + e * 1.63 - f * s, c[1] + f * 1.63 + e * s, z) for s, z in ((-.4, 40.), (.4, 40.), (.4, 42.6), (0, 43.), (-.4, 42.6))], 'dunkel')
        B.kreuz(*c, 48.8, 3., 'gold', .2)
        return [N]
    abschluss(M, netze, (.09, .35, 1.3))
    w = welt(52.376435, 4.901162, 150.)
    M.fertig(52.376435, 4.901162, 150., wikidata='Q1973804', name_lokal='Sint-Nicolaaskerk', sicht=4000, front=330., deckt=['church-of-st-nicholas'], grund=[w(*p) for p in ((-12, -26), (12, -27), (12, 0), (14, 2), (14, 14), (12, 15), (12, 22), (5, 26), (-5, 26), (-12, 22))])


if __name__ == '__main__':
    a = argumente()
    for w_ in (a[2].split(',') if len(a) > 2 else ['westerkerk', 'paleis_op_de_dam', 'munttoren', 'centraal', 'sint_nicolaas']):
        globals()[w_](a[0], a[1])
