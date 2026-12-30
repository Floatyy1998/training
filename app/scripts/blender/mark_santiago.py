# Santiago de Chile (Strecke santiago, Cerro San Cristóbal): Marienstatue auf dem Gipfel, Standseilbahn mit Talstation, Gleis und Bergstation, Türme des Blicks: Gran Torre, Titanium, Torres de Santa María.
# Achsen: Statue und Talstation mit Schauseite bei -y, Gleis von der Talstation (y = 0) bergauf entlang y; das Gleis legt sich in der Welt auf das Gelände (lose = 2).
# Aufruf: blender -b --factory-startup -P mark_santiago.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_latein import *  # noqa: E402,F403
from mark_latein import F  # noqa: E402


def ort(la0, lo0, nord):
    """[Breite, Länge] -> Modellachsen"""
    kx, c, s = 111320 * math.cos(math.radians(la0)), math.cos(math.radians(nord)), math.sin(math.radians(nord))

    def f(la, lo):
        e, n = (lo - lo0) * kx, (la - la0) * 110950
        return e * c - n * s, e * s + n * c
    return f


def bruchstein(M, name='bruch', hell=.17, farbe=(1.08, 1., .90)):
    M.foto(name, 'sandstone_blocks_05', 2.2, einfarbig=True, hell=hell, farbe=farbe, schmutz=.6, var=.22, streifen=.35, dreck=(.05, .047, .04))


# ---------- Virgen de la Inmaculada Concepción ----------
def virgen(lib, aus):
    LA, LO, NO = -33.425286, -70.633162, 55.
    M = Mal('virgen-cerro-san-cristobal', lib, aus, name='Virgen de la Inmaculada Concepción', gross=1.2, orm=True, atlas=(1024, 512, 512))
    allgemein(M)
    M.foto('weiss_', 'plastered_wall', 2.5, einfarbig=True, hell=.72, farbe=(1.01, 1., .97), schmutz=.35, var=.04, streifen=.4, dreck=(.32, .30, .26))
    bruchstein(M)
    M.foto('platte', 'Rock019', 2.5, einfarbig=True, hell=.27, farbe=(1.05, 1., .92), schmutz=.4, var=.1)
    M.foto('gelaender', 'Rock019', 1., einfarbig=True, hell=.55, gitter=(3, 5., .14, .07), dichte=.5)

    def netze(st):
        B = Bau(M, 'vir%d' % st, st)
        N = B.N
        n = (32, 20, 10)[st]
        # Terrassen: bergseitig flach, zur Stadt hin breite Stufen wie in einem Theater
        ringe = [(7.4, .0), (10., -.9), (12.6, -1.8), (15.2, -2.7), (17.8, -3.6), (20.4, -4.5)]
        for i, (r, z) in enumerate(ringe):
            un = ringe[i + 1][1] if i + 1 < len(ringe) else -11.
            N.dreh([(r, un - .1), (r, z), (ringe[i - 1][0] - .05 if i else 0., z)], 'bruch' if i % 2 else 'platte', n=n, mitte=(0, 1.2 - i * .8), zu=False)
            if st == 0 and i:                                       # Sitzstufen
                for k in range(-6, 7):
                    if k == 0:
                        continue
                    w0, w1 = [math.radians(-90 + (k + e) * 13. * (1 if k > 0 else 1)) for e in (-.42, .42)]
                    c = (0, 1.2 - i * .8)
                    q = lambda w, e: (c[0] + (r - e) * math.cos(w), c[1] + (r - e) * math.sin(w))
                    a, b = q(w0, .5), q(w1, .5)
                    B.kasten(a, b, 0, math.dist(a, b), z, z + .42, -.6, 0, 'platte', ohne='u')
        # Freitreppe zur Stadt
        for i in range(10) if st < 2 else ():
            N.quader(-1.7, -8. - 1.55 * i, -.5 * (i + 1) - 1.4, 1.7, -6.2 - 1.55 * i, -.5 * i + .05, 'platte', ohne='un')
        # Sockel mit Pfeilern und Kapelle
        N.dreh([(5.1, -1.), (5.1, .7), (4.6, .9)], 'weiss_', n=n, mitte=(0, 0), zu=False)
        N.dreh([(4.0, .8), (4.0, 6.7), (4.5, 7.0), (4.5, 7.6), (3.2, 7.8), (3.2, 8.3), (0, 8.35)], 'weiss_', n=n, mitte=(0, 0), zu=False)
        N.dreh([(4.6, .9), (4.0, .95)], 'weiss_', n=n, mitte=(0, 0), zu=False)
        if st < 2:
            for i in range(12):
                w = 2 * math.pi * (i + .5) / 12
                c, s = math.cos(w), math.sin(w)
                a, b = (4. * c + .32 * s, 4. * s - .32 * c), (4. * c - .32 * s, 4. * s + .32 * c)
                B.kasten(a, b, 0, .64, .9, 6.8, -.2, .32, 'weiss_', ohne='uo')
            N.flaeche([(x, -4.1, z) for x, z in ((-.7, .9), (.7, .9), (.7, 3.2), (.45, 3.8), (0, 4.0), (-.45, 3.8), (-.7, 3.2))], 'dunkel')
            k, R = (24, 16)[st], 7.1
            P = [(R * math.cos(2 * math.pi * i / k), 1.2 + R * math.sin(2 * math.pi * i / k)) for i in range(k)]
            for i in range(k):
                a, b = P[i], P[(i + 1) % k]
                if a[1] < -5.6 and b[1] < -5.6 and abs(a[0] + b[0]) < 3.4:
                    continue
                N.flaeche([(*a, 0.), (*b, 0.), (*b, 1.05), (*a, 1.05)], 'gelaender', [(0, 0), (1, 0), (1, 1), (0, 1)])
        jungfrau(N, st, 8.3, 14., 'weiss_', 0., 'offen')
        return [N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Virgen de la Inmaculada Concepción', wikidata='Q5911177', sicht=4000, front=235., hoehe=851.3,
             grund=[w(20.4 * math.cos(math.pi * i / 6), -2.8 + 20.4 * math.sin(math.pi * i / 6)) for i in range(12)])


# ---------- Standseilbahn ----------
TAL = (-33.4300645, -70.6358689, 29.3)
LAENGE = 446.


def talstation(lib, aus):
    LA, LO, NO = TAL
    M = Mal('funicular-santiago-pio-nono', lib, aus, name='Funicular de Santiago, Talstation', gross=1.1, orm=True, atlas=(1024, 512, 256))
    allgemein(M)
    bruchstein(M, 'stein', .20, (1.06, 1., .93))
    bruchstein(M, 'hell_', .27, (1.08, 1., .88))
    M.foto('sockel', 'cobblestone_floor_08', 2.5, einfarbig=True, hell=.2, schmutz=.4)
    M.farbton('gruen_', (.02, .10, .07), rau=.5)

    def zinnenkranz(B, a, b, z, n):
        L = math.dist(a, b)
        for i in range(n):
            u = L * (i + .5) / n
            B.kasten(a, b, u - L / n * .28, u + L / n * .28, z, z + .9, -.55, 0, 'stein', ohne='u')
            if B.st == 0:
                B.kasten(b, a, L - u - L / n * .28, L - u + L / n * .28, z, z + .9, 0, .55, 'stein', ohne='uo')

    def rundturm(B, c, r, h, fen):
        n = (18, 12, 8)[B.st]
        N = B.N
        N.dreh([(r * 1.06, F), (r, 1.), (r * .96, h - 2.2), (r * 1.14, h - 1.4), (r * 1.14, h), (r * .8, h)], 'stein', n=n, mitte=c, zu=False)
        N.dreh([(r * .8, h), (0, h - .02)], 'sockel', n=n, mitte=c, zu=False)
        for i in range(8) if B.st < 2 else ():
            w = 2 * math.pi * i / 8
            x, y = c[0] + r * 1.0 * math.cos(w), c[1] + r * 1.0 * math.sin(w)
            a, b = (x + math.sin(w) * .45 + math.cos(w) * .14 * r, y - math.cos(w) * .45 + math.sin(w) * .14 * r), (x - math.sin(w) * .45 + math.cos(w) * .14 * r, y + math.cos(w) * .45 + math.sin(w) * .14 * r)
            B.kasten(a, b, 0, .9, h, h + .85, -.6, 0, 'stein', ohne='u')
        for w, z in fen:
            w = math.radians(w)
            x, y = c[0] + r * 1.03 * math.cos(w), c[1] + r * 1.03 * math.sin(w)
            a, b = (x + math.sin(w) * .4, y - math.cos(w) * .4), (x - math.sin(w) * .4, y + math.cos(w) * .4)
            P = B.lage(a, b)
            N.flaeche([P(.4 + u, z + k, .02) for u, k in ((-.32, 0), (.32, 0), (.32, 1.3), (0, 1.75), (-.32, 1.3))], 'dunkel')

    def netze(st):
        B = Bau(M, 'tal%d' % st, st)
        X, Y0, Y1, H = 9.5, -15., -1., 10.2
        a, b = (-X, Y0), (X, Y0)
        wand(B, a, b, F, H, 'stein', [bogen(X, F, 4.6, 2.6 - F, 'dunkel', 1.4, .55, st, gross=True, gewaende='hell_')] + [eckig(X + u, 6.0, 1.0, 2.0, 'glas', 'hell_', .22) for u in (-3.3, 0., 3.3)])
        if st < 2:                                                    # Bogenfries unter der Brüstung
            for i in range(13):
                u = 1.4 + (2 * X - 2.8) * i / 12
                B.kasten(a, b, u - .22, u + .22, H - 1.5, H - .8, 0, .5, 'hell_', ohne='', fase=.0)
            B.kasten(a, b, .2, 2 * X - .2, H - .8, H, -.1, .55, 'stein')
            for u in (-3.3, 0., 3.3):
                B.kasten(a, b, X + u - .8, X + u + .8, 8.05, 8.4, 0, .14, 'hell_')
        for s in 'ew':
            c, d = seite(-X, Y0, X, Y1, s)
            wand(B, c, d, F, H, 'stein', [eckig(14. * q, 5.6, 1., 1.8, 'glas', 'hell_', .2) for q in (.35, .7)])
            zinnenkranz(B, c, d, H, 6)
        c, d = seite(-X, Y0, X, Y1, 'n')                                # offen zum Gleis
        wand(B, c, d, F, H, 'stein', [bogen(X, F, 7.6, 4.2 - F, 'dunkel', 3., .5, st, gross=True, gewaende='hell_')])
        zinnenkranz(B, c, d, H, 8)
        zinnenkranz(B, a, b, H, 9)
        flach(B, -X, Y0, X, Y1, H - .3, 'sockel')
        rundturm(B, (-X - .4, Y0 + 1.2), 2.7, 13.4, ((-90, 2.2), (-120, 10.), (-60, 10.), (180, 6.)))
        rundturm(B, (X + .8, Y0 + 1.8), 3.3, 9.6, ((-90, 3.), (-60, 6.4), (-120, 6.4), (0, 4.)))
        B.N.quader(-1.9, Y0 + 1.5, 0, 1.9, Y0 + 1.58, 2.4, 'gruen_') if st == 0 else None
        for i in range((5, 2, 1)[st]):                                  # Stufen vor dem Tor
            k = i * 5 / (5, 2, 1)[st]
            B.N.quader(-6. - .35 * k, Y0 - 1.6 - .35 * k, -1.6 - .17 * k, 6. + .35 * k, Y0, .02 - .17 * k, 'sockel', ohne='u')
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Funicular de Santiago, Estación Pío Nono', wikidata='Q6437790', sicht=1200, front=209.3, hoehe=590.8,
             eben=dict(ring=[w(*p) for p in ((-13.5, -20), (14.5, -20), (14.5, -.5), (-13.5, -.5))], hoehe=590.8, rand=1, saum=9),
             grund=[w(*p) for p in ((-13.5, -18), (14.5, -18), (14.5, 0), (-13.5, 0))])


def gleis(lib, aus):
    LA, LO, NO = TAL
    M = Mal('funicular-santiago-gleis', lib, aus, name='Funicular de Santiago', gross=1.4, orm=True, atlas=(1024, 512, 256))
    allgemein(M)
    M.foto('schotter', 'cobblestone_floor_08', 1.6, einfarbig=True, hell=.13, farbe=(1.12, 1., .86), schmutz=.5, var=.2, lose=2)
    M.foto('schwelle', 'brown_planks_05', 1.4, einfarbig=True, hell=.07, farbe=(1.2, 1., .8), schmutz=.4, lose=2)
    M.foto('schiene', 'PaintedMetal012', 1., einfarbig=True, hell=.22, farbe=(1.15, 1., .9), schmutz=.4, lose=2)
    M.foto('wagen', 'PaintedMetal012', 1.6, einfarbig=True, hell=.13, farbe=(.35, 1.2, .85), schmutz=.3, var=.05, lose=2)
    M.foto('wagendach', 'plastered_wall', 2., einfarbig=True, hell=.42, farbe=(.60, 1.1, .95), schmutz=.3, lose=2)
    M.foto('wagendunkel', 'plastered_wall', 2., einfarbig=True, hell=.03, lose=2)

    def netze(st):
        B = Bau(M, 'gls%d' % st, st)
        N = B.N
        dy = (4., 8., 16.)[st]
        n = round(LAENGE / dy)
        aus_ = lambda y: 1.75 * max(0., min(1., (y - 176.) / 18., (270. - y) / 18.))   # Ausweiche in der Mitte
        ys = [LAENGE * i / n for i in range(n + 1)]
        for y0, y1 in zip(ys, ys[1:]):
            b0, b1 = 2.3 + aus_(y0), 2.3 + aus_(y1)
            N.flaeche([(-b0, y0, .10), (b0, y0, .10), (b1, y1, .10), (-b1, y1, .10)], 'schotter')
            for s in (-1, 1):
                f = [(s * b0, y0, -.8), (s * b1, y1, -.8), (s * b1, y1, .10), (s * b0, y0, .10)]
                N.flaeche(f[::s], 'schotter')
            for g in (-1, 1) if aus_(y0) + aus_(y1) > 0 else (0,):
                for s in (-1, 1) if st < 2 else ():
                    x0, x1 = g * aus_(y0) + s * .5, g * aus_(y1) + s * .5
                    N.flaeche([(x0 - .05, y0, .30), (x0 + .05, y0, .30), (x1 + .05, y1, .30), (x1 - .05, y1, .30)], 'schiene')
                    for q in (-1, 1) if st == 0 else ():
                        f = [(x0 + q * .05, y0, .12), (x1 + q * .05, y1, .12), (x1 + q * .05, y1, .30), (x0 + q * .05, y0, .30)]
                        N.flaeche(f[::q], 'schiene')
        for i in range(int(LAENGE / 1.3)) if st == 0 else ():
            y = .6 + i * 1.3
            for g in (-1, 1) if aus_(y) > .9 else (0,):
                x = g * aus_(y)
                N.flaeche([(x - .95, y - .13, .19), (x + .95, y - .13, .19), (x + .95, y + .13, .19), (x - .95, y + .13, .19)], 'schwelle')
                N.flaeche([(x - .95, y - .13, .08), (x + .95, y - .13, .08), (x + .95, y - .13, .19), (x - .95, y - .13, .19)], 'schwelle')
        for y in (58., 388.):                                            # zwei grüne Wagen mit gewölbtem Dach, stehen auf Gegenseiten
            l, w, k = 8.4, 1.15, 4
            for x0, y0, x1, y1, z0, z1, m in ((-w, y, w, y + l, .55, 1.55, 'wagen'), (-w + .1, y + .1, w - .1, y + l - .1, 1.55, 1.75, 'wagendunkel')):
                N.quader(x0, y0, z0, x1, y1, z1, m)
            for i in range(k + 1):
                for s in (-1, 1):
                    yy = y + .06 + (l - .12) * i / k
                    N.quader(s * w - .06, yy - .06, 1.55, s * w + .06, yy + .06, 2.85, 'wagen', ohne='uo')
            for i in range(k):                                           # Bänke
                yy = y + .5 + l * i / k
                N.quader(-w + .1, yy, 1.0, w - .1, yy + .25, 2.1, 'wagendunkel', ohne='u') if st == 0 else None
            pr = [(-w - .2, 2.75), (-w * .7, 3.05), (0, 3.2), (w * .7, 3.05), (w + .2, 2.75)]
            for (xa, za), (xb, zb) in zip(pr, pr[1:]):
                N.flaeche([(xa, y - .2, za), (xb, y - .2, zb), (xb, y + l + .2, zb), (xa, y + l + .2, za)], 'wagendach')
                N.flaeche([(xb, y - .2, zb - .05), (xa, y - .2, za - .05), (xa, y + l + .2, za - .05), (xb, y + l + .2, zb - .05)], 'wagendunkel')
            for yy, s in ((y - .2, 1), (y + l + .2, -1)):
                N.flaeche([(x, yy, z) for x, z in [(-w - .2, 2.6), (w + .2, 2.6)] + pr[::-1]][::s], 'wagendach')
        return [N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Funicular de Santiago', wikidata='Q6437790', sicht=1500, front=209.3,
             grund=[w(*p) for p in ((-3.5, 1), (3.5, 1), (4.8, 180), (4.8, 268), (3.5, 445), (-3.5, 445), (-4.8, 268), (-4.8, 180))])


def bergstation(lib, aus):
    LA, LO, NO = -33.42659, -70.63354, 29.3
    M = Mal('funicular-santiago-cumbre', lib, aus, name='Funicular de Santiago, Bergstation', gross=1.1, orm=True, atlas=(1024, 512, 256))
    allgemein(M)
    bruchstein(M, 'stein', .20, (1.06, 1., .93))
    bruchstein(M, 'hell_', .27, (1.08, 1., .88))
    M.foto('dach', 'clay_roof_tiles_02', 2.5, einfarbig=True, hell=.14, farbe=(1.8, 1., .6), schmutz=.5, var=.16)
    M.farbton('unter', (.06, .04, .03), rau=.9)
    M.foto('holz', 'brown_planks_05', 1.4, einfarbig=True, hell=.09, farbe=(1.4, 1., .65), schmutz=.4)
    M.foto('sockel', 'cobblestone_floor_08', 2.5, einfarbig=True, hell=.2, schmutz=.4)

    def netze(st):
        B = Bau(M, 'ber%d' % st, st)
        N = B.N
        # Bahnsteighalle: Steinmauern bis Brusthöhe, Holzstützen, Ziegeldach
        for x0, x1 in ((-5.2, -2.2), (2.2, 5.2)):
            N.quader(x0, -10., -7., x1, 9., .3, 'stein', ohne='u')
            N.quader(x0 if x0 < 0 else x1 - .4, -10., .3, x0 + .4 if x0 < 0 else x1, 9., 1.3, 'stein', ohne='u')
            for i in range(6):
                x, y = (x0 + .25 if x0 < 0 else x1 - .25), -9.7 + 18.4 * i / 5
                N.quader(x - .16, y - .16, 1.3, x + .16, y + .16, 4.2, 'holz', ohne='u')
        B.sattel(5.2, -10.2, 9.2, 4.2, 6.6, .8, .4, first='dach')
        # Steinhaus dahinter mit Bogen und kleinem Turm
        koerper(B, -7., 9., 8., 19., F - 2, 6., 'stein', {'s': [bogen(7., .3, 3.2, 2.4, 'dunkel', 1., .4, st, gross=True, gewaende='hell_')], 'n': [bogen(u, 0, 1.6, 2., 'glas', .5, .3, st, gewaende='hell_') for u in (3., 7.5, 12.)],
                                                        'e': [eckig(u, 1.4, 1.2, 1.6, 'glas', 'hell_', .2) for u in (3., 7.)], 'w': [eckig(u, 1.4, 1.2, 1.6, 'glas', 'hell_', .2) for u in (3., 7.)]})
        walm(B, -7.7, 8.3, 8.7, 19.7, 6., 9., 6., 'dach', 'dach')
        n = (16, 10, 6)[st]
        c = (8.4, 9.6)
        N.dreh([(2.3, F - 2), (2.15, 8.4), (2.5, 8.8), (2.5, 9.2)], 'stein', n=n, mitte=c, zu=False)
        N.dreh([(2.9, 9.1), (0, 11.6)], 'dach', n=n, mitte=c, zu=False)
        N.dreh([(0, 9.1), (2.9, 9.1)], 'unter', n=n, mitte=c, zu=False)
        return [N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Funicular de Santiago, Estación Cumbre', wikidata='Q6437790', sicht=1200, front=209.3, hoehe=814.,
             grund=[w(*p) for p in ((-7.8, -10.5), (11, -10.5), (11, 20), (-7.8, 20))])


# ---------- Türme ----------
def glasstoffe(M, ton=(.075, .115, .135)):
    allgemein(M)
    M.farbton('scheibe', ton, rau=.12, glanz=1.)
    M.foto('band', 'PaintedMetal012', 2., einfarbig=True, hell=.30, farbe=(.92, 1., 1.06), schmutz=.2, var=.05)
    M.foto('stab_', 'PaintedMetal012', 2., einfarbig=True, hell=.45, farbe=(.97, 1., 1.03), schmutz=.2, var=.05)
    M.foto('beton', 'plastered_wall', 3., einfarbig=True, hell=.40, schmutz=.4, streifen=.4)


def huelle(B, ring_, zz, mat='scheibe', band='band', bh=.9, v=.10, stockwerk=4.):
    """Glashaut zwischen den Ringen ring_(z) mit Deckenbändern je Stockwerk. zz: Höhenstufen der Haut"""
    N = B.N
    for z0, z1 in zip(zz, zz[1:]):
        A, C = ring_(z0), ring_(z1)
        n = len(A)
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([(*A[i], z0), (*A[j], z0), (*C[j], z1), (*C[i], z1)], mat)
    if B.st == 2:
        return
    s = stockwerk * (1 if B.st == 0 else 3)
    for k in range(1, int((zz[-1] - zz[0]) / s)):
        z = zz[0] + k * s
        A = ring_(z)
        n = len(A)
        m = (sum(p[0] for p in A) / n, sum(p[1] for p in A) / n)
        W = [(m[0] + (x - m[0]) * (1 + v / 20.), m[1] + (y - m[1]) * (1 + v / 20.)) for x, y in A]
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([(*W[i], z), (*W[j], z), (*W[j], z + bh), (*W[i], z + bh)], band)


def gran_torre(lib, aus):
    LA, LO, NO = -33.416944, -70.606667, 37.7
    M = Mal('gran-torre-santiago', lib, aus, name='Gran Torre Santiago', gross=2.2, orm=True, atlas=(1024, 512, 512))
    glasstoffe(M)
    P = ort(LA, LO, NO)
    kx = 111320 * math.cos(math.radians(LA))
    c0 = math.cos(math.radians(NO)), math.sin(math.radians(NO))
    dreh = lambda e, n: (e * c0[0] - n * c0[1], e * c0[1] + n * c0[0])
    m = dreh(-11.5, 2.)

    def ring(z):
        t = max(0., (z - 110.) / 190.)
        h = 22.2 - 1.2 * z / 110. if z < 110 else 21. - 5.6 * t ** 1.5      # halbe Breite, oben schmaler
        w, b = h * .62, h * .93                                              # gewölbte Seiten: Mitte steht vor, Ecken gebrochen
        p = [(-w, -h), (w, -h), (b, -b), (h, -w), (h, w), (b, b), (w, h), (-w, h), (-b, b), (-h, w), (-h, -w), (-b, -b)]
        return [(m[0] + x, m[1] + y) for x, y in p]

    def netze(st):
        B = Bau(M, 'gra%d' % st, st)
        N = B.N
        zz = ([0, 55, 110, 150, 185, 215, 240, 262, 284], [0, 110, 185, 240, 284], [0, 110, 200, 284])[st]
        huelle(B, ring, [F - 6 if z == 0 else z for z in zz])
        # Krone: vier Glasschirme über der Dachterrasse
        A, C = ring(284.), ring(300.)
        N.flaeche([(*p, 284.) for p in A], 'beton')
        for i, j in ((0, 1), (3, 4), (6, 7), (9, 10)):
            a, b, c, d = (*A[i], 284.), (*A[j], 284.), (*C[j], 300.), (*C[i], 300.)
            N.flaeche([a, b, c, d], 'scheibe')
            N.flaeche([d, c, b, a], 'scheibe')
        if st < 2:
            for i in range(12):                                               # Kanten als helle Stäbe
                for z0, z1 in zip(zz, zz[1:]):
                    p, q = ring(z0)[i], ring(z1)[i]
                    d0, d1 = (p[0] - m[0], p[1] - m[1]), (q[0] - m[0], q[1] - m[1])
                    l = math.hypot(*d0)
                    t = (-d0[1] / l * .22, d0[0] / l * .22)
                    e = 1.012
                    N.flaeche([(m[0] + d0[0] * e - t[0], m[1] + d0[1] * e - t[1], z0), (m[0] + d0[0] * e + t[0], m[1] + d0[1] * e + t[1], z0), (m[0] + d1[0] * e + t[0], m[1] + d1[1] * e + t[1], z1), (m[0] + d1[0] * e - t[0], m[1] + d1[1] * e - t[1], z1)], 'stab_')
            N.quader(m[0] - 7, m[1] - 7, 284., m[0] + 7, m[1] + 7, 292., 'band', ohne='u')
        # Nachbarn: Torre 4 (109 m), zwei Bürohäuser, Einkaufszentrum
        for pts, h in (([(-33.4180883, -70.6055622), (-33.4180136, -70.6057246), (-33.4186474, -70.6061564), (-33.418804, -70.605846)], 109.),):
            R = [P(*q) for q in pts][::-1]
            A2 = sum(R[i][0] * R[(i + 1) % 4][1] - R[(i + 1) % 4][0] * R[i][1] for i in range(4))
            R = R if A2 > 0 else R[::-1]
            huelle(B, lambda z, R=R: R, [F - 6, h], 'scheibe')
            N.flaeche([(*p, h) for p in R], 'beton')
        for E, h in (([(77, -20), (59, -52), (109, -80), (126, -48)], 50.), ([(-82, -68), (-108, -111), (-72, -133), (-38, -78)], 45.), ([(-21, -83), (54, -134), (92, -121), (88, -84), (20, -42)], 32.)):
            R = [dreh(*q) for q in E]
            n = len(R)
            A2 = sum(R[i][0] * R[(i + 1) % n][1] - R[(i + 1) % n][0] * R[i][1] for i in range(n))
            R = R if A2 > 0 else R[::-1]
            huelle(B, lambda z, R=R: R, [F - 6, h], 'scheibe' if h > 40 else 'beton')
            N.flaeche([(*p, h) for p in R], 'beton')
        return [N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    g = [w(*dreh(*q)) for q in ((-46, -2), (-83, -65), (-110, -111), (-72, -136), (47, -192), (76, -208), (105, -127), (128, -48), (78, -18), (22, 5), (-15, 36))]
    M.fertig(LA, LO, NO, name_lokal='Gran Torre Santiago', wikidata='Q1542757', sicht=6000, grund=g)


def titanium(lib, aus):
    LA, LO, NO = -33.41318, -70.60376, 17.
    M = Mal('titanium-la-portada', lib, aus, name='Titanium La Portada', gross=2., orm=True, atlas=(1024, 512, 256))
    glasstoffe(M, (.085, .115, .125))

    def netze(st):
        B = Bau(M, 'tit%d' % st, st)
        n = (24, 16, 10)[st]
        ring = lambda z: [(17. * math.cos(2 * math.pi * i / n), 30. * math.sin(2 * math.pi * i / n)) for i in range(n)]
        huelle(B, ring, [F - 6, 176.], stockwerk=3.8)
        A = ring(0)
        o = lambda y: 176. + 20. * (.5 + y / 60.)                             # schräg geschnittene Krone
        for i in range(n):
            j = (i + 1) % n
            f = [(*A[i], 176.), (*A[j], 176.), (*A[j], o(A[j][1])), (*A[i], o(A[i][1]))]
            B.N.flaeche(f, 'scheibe')
            B.N.flaeche(f[::-1], 'band')
        B.N.flaeche([(*p, 176.) for p in A], 'beton')
        for s in (-1, 1) if st < 2 else ():                                     # Lamellen an den Schmalseiten
            B.N.quader(-1.2, s * 30. - .8, 0, 1.2, s * 30. + .8, 186. if s < 0 else 198., 'stab_', ohne='u')
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Titanium La Portada', wikidata='Q2436240', sicht=6000, grund=[w(17 * math.cos(math.pi * i / 6), 30 * math.sin(math.pi * i / 6)) for i in range(12)])


def santa_maria(lib, aus):
    LA, LO, NO = -33.423081, -70.622266, 323.9
    M = Mal('torres-de-santa-maria', lib, aus, name='Torres de Santa María', gross=1.6, orm=True, atlas=(1024, 512, 256))
    glasstoffe(M, (.05, .055, .06))
    M.foto('braun', 'plastered_wall', 2., einfarbig=True, hell=.20, farbe=(1.12, 1., .88), schmutz=.3, streifen=.3)
    M.foto('hell_', 'plastered_wall', 2., einfarbig=True, hell=.52, farbe=(.98, 1., 1.03), schmutz=.3, streifen=.3)
    c0 = math.cos(math.radians(NO)), math.sin(math.radians(NO))
    dreh = lambda e, n: (e * c0[0] - n * c0[1], e * c0[1] + n * c0[0])

    def netze(st):
        B = Bau(M, 'sma%d' % st, st)
        N = B.N
        for (mx, my), h, r, mat, k in ((dreh(-4, 1), 110., 13., 'braun', 14), (dreh(27, 39), 110., 13.5, 'hell_', 16)):
            R = rechteck(mx - r, my - r, mx + r, my + r)
            huelle(B, lambda z: R, [F - 8, h], 'scheibe', mat, 1.35, .04, 3.3)
            for i in range(4):
                a, b = R[i], R[(i + 1) % 4]
                n = (k, k // 2, 0)[st]
                for j in range(n + 1) if n else ():                              # senkrechte Rippen über die ganze Höhe
                    u = min(max(2 * r * j / n, .3), 2 * r - .3)
                    B.kasten(a, b, u - .3, u + .3, F - 8, h, 0, .55, mat, ohne='uo')
                B.kasten(a, b, -.3, 2 * r + .3, h - 3., h + 1., -.4, .6, mat)
            flach(B, mx - r, my - r, mx + r, my + r, h, 'beton')
            N.quader(mx - 5, my - 5, h, mx + 5, my + 5, h + 4.5, mat, ohne='u') if st < 2 else None
        return [N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Torres de Santa María', wikidata='Q6121120', sicht=4000,
             grund=[w(*p) for p in ((-17.5, -11.5), (60, 2), (60, 31), (31, 31), (-17.5, 18))], deckt=['torre-santa-maria'])


ALLE = dict(virgen=virgen, talstation=talstation, gleis=gleis, bergstation=bergstation, gran=gran_torre, titanium=titanium, santamaria=santa_maria)
if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[w](a[0], a[1])
