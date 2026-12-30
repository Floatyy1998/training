# Madrid (Strecke madrid, Retiro-Park): Puerta de Alcalá, Palacio de Cibeles mit der Glasgalerie, Palacio de Cristal, Denkmal für Alfonso XII am Teich.
# Maße: Umrisse aus OpenStreetMap, Höhen an Fotos in S/iberia/ref abgegriffen (nur angesehen). Bausteine aus mark_lissabon.py. z = 0 Boden, Achsen in der Kommentarzeile je Bau.
# Aufruf: blender -b --factory-startup -P mark_madrid.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402
from mark_bau import balustrade, docken, eckig, front, gebaelk, giebelfeld, saeule, welt  # noqa: E402
from mark_lissabon import F, Gestalten, abschluss, pferde_von, rechteck, reitstand, scheibe, seite, tafel, walm  # noqa: E402
from typ_kirchen import Bau, rund  # noqa: E402


def stoffe(M, hell=False):
    """Madrid: grauer Granit von Colmenar, fast weißer Kalkstein, Schiefer, Bronze"""
    if hell:   # Madrid2, Puerta de Alcalá: heller Granit und fast weißer Kalkstein von Colmenar. An alcala-1.jpg und -2.jpg gemessen: Granit 165 163 160 in der Sonne, 118 bis 130 im Schatten, die Welt zeigte 74 bis 90
        M.foto('granit', 'sandstone_blocks_05', 2.6, einfarbig=True, hell=.74, farbe=(1.10, 1., .85), schmutz=.3, var=.10, streifen=.35, patina=.1, dreck=(.30, .28, .24), nk=.42)
        M.foto('stein', 'sandstone_blocks_05', 2.6, einfarbig=True, hell=.95, farbe=(1.06, 1., .89), schmutz=.2, var=.05, streifen=.2, patina=.05, dreck=(.46, .43, .37), nk=.42)
    else:
        M.foto('granit', 'sandstone_blocks_05', 2.6, einfarbig=True, hell=.36, farbe=(1.04, 1., .93), schmutz=.45, var=.12, streifen=.45, patina=.15, dreck=(.15, .14, .12), nk=.6)
        M.foto('stein', 'sandstone_blocks_05', 2.6, einfarbig=True, hell=.52, farbe=(1.05, 1., .90), schmutz=.35, var=.09, streifen=.35, patina=.1, dreck=(.24, .22, .18), nk=.6)
    M.farbton('glas', (.020, .026, .034), rau=.08, glanz=1.)
    M.farbton('dunkel', (.016, .015, .014), rau=.9)
    M.farbton('bronze', (.050, .060, .050), rau=.5, schmutz=.4, var=.12, streifen=.5, kante=0, dichte=2.)
    docken(M, hell=.42, farbe=(1.05, 1., .90))


# ---------- Puerta de Alcalá ----------
def puerta_de_alcala(lib, aus):
    """Tor von 1778: drei Rundbögen, außen zwei gerade Durchgänge, ionische Säulen nach Osten (+y), Pilaster nach Westen, Attika mit Giebel. x nach Süden entlang des Tors, nord 81; die Strecke läuft auf x = 0 durch den Mittelbogen"""
    M = Mal('puerta-de-alcala', lib, aus, name='Puerta de Alcalá', gross=1.4, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, True)
    G = Gestalten(M, 'stein', (900, 170, 0))

    def netze(st):
        B = Bau(M, 'alcala%d' % st, st)
        N, fe = B.N, (9, 6, 3)[st]

        def block(x0, x1, d, z1, loecher):
            """Mauerblock mit durchgehenden Öffnungen (x-Mitte, Breite, Kämpferhöhe, Bogenart)"""
            for s, a, b in ((1, (x0, -d), (x1, -d)), (-1, (x1, d), (x0, d))):
                ls = [dict(u=(x - x0) if s > 0 else (x1 - x), z=F, b=w, h=h - F, bogen=art, fuell=None, tief=2 * d if s > 0 else .02, gewaende='stein', rahmen=.5, fein=fe) for x, w, h, art in loecher]
                N.wand(a, b, F, z1, 'granit', ls, tiefe=2 * d, plan=M.plan((0, -s, 0)), laibung='granit', fein=fe)
            for q in 'ew':
                N.wand(*seite(x0, -d, x1, d, q), F, z1, 'granit')

        block(-8.7, 8.7, 5.4, 12.2, [(0, 5.3, 7.5, 'rund')])
        for s in (-1, 1):
            x0, x1 = sorted((s * 8.7, s * 24.3))
            block(x0, x1, 4.4, 12.2, [(s * 11.9, 5., 7.3, 'rund'), (s * 19.2, 3.3, 5.6, 'recht')])
        # Säulen nach Osten, Pilaster nach Westen, beide mit verkröpftem Gebälk
        for s in (-1, 1):
            for x in (23.1, 16.3, 15.2) if st < 2 else ():
                saeule(B, s * x, 5.1, 1.6, 10.6, .62)
                N.quader(s * x - .85, 4.4, F, s * x + .85, 6., 1.6, 'granit', ohne='u')
                N.quader(s * x - .6, -4.75, F, s * x + .6, -4.4, 12.2, 'stein', ohne='un')
            for x in (7.6, 4.2):
                for q in (-1, 1):
                    saeule(B, s * x, q * 6.3, 1.6, 10.6, .68)
                    N.quader(s * x - .95, min(q * 5.4, q * 7.25), F, s * x + .95, max(q * 5.4, q * 7.25), 1.6, 'granit', ohne='u')
            gebaelk(B, [(s * 24.3, 4.4), (s * 24.3, -4.4)][::1 if s > 0 else -1] if st == 2 else ([(8.7, -4.4), (24.3, -4.4), (24.3, 5.7), (8.7, 5.7)] if s > 0 else [(-8.7, 5.7), (-24.3, 5.7), (-24.3, -4.4), (-8.7, -4.4)]), 12.2, 1.7, .8, 'granit', zu=False)
            x0, x1 = sorted((s * 8.7, s * 24.3))
            N.flaeche([(x0, -4.4, 13.92), (x1, -4.4, 13.92), (x1, 5.7, 13.92), (x0, 5.7, 13.92)], 'granit')
            N.flaeche([(x0, 4.4, 12.2), (x0, 5.7, 12.2), (x1, 5.7, 12.2), (x1, 4.4, 12.2)], 'granit')
            N.quader(x0 + .4, -3.9, 13.9, x1 - .4, 4.9, 15.1, 'granit', ohne='u')
            if st < 2:
                N.quader(x0 + .2, -4.1, 15.1, x1 - .2, 5.1, 15.35, 'granit')
                for q in (-1, 1):                                # Reliefs über den geraden Durchgängen, Löwenköpfe an den Schlusssteinen
                    y = 4.46 if q > 0 else -4.46
                    a, b = ((s * 19.2 + 1.7, 4.4), (s * 19.2 - 1.7, 4.4)) if q > 0 else ((s * 19.2 - 1.7, -4.4), (s * 19.2 + 1.7, -4.4))
                    B.kasten(a, b, 0, 3.4, 7.6, 10.6, 0, .16, 'stein')
                    B.kasten(a, b, .3, 3.1, 7.9, 10.3, .16, .3, 'granit')
                    a, b = ((s * 11.9 + .5, 4.4), (s * 11.9 - .5, 4.4)) if q > 0 else ((s * 11.9 - .5, -4.4), (s * 11.9 + .5, -4.4))
                    B.kasten(a, b, 0, 1., 9.7, 11.3, 0, .5, 'stein', fase=.2)
            # Trophäen und Putten auf der Attika
            for x in (22.6, 16.):
                G.gestalt('kas250', s * x, 1.8, 15.35, 2.9, 180, 1.2)
                G.gestalt('kas202', s * x, -1.8, 15.35, 2.9, 0, 1.2)
        for q in (-1, 1):
            a, b = ((-.55, -5.4), (.55, -5.4)) if q < 0 else ((.55, 5.4), (-.55, 5.4))
            if st < 2:
                B.kasten(a, b, 0, 1.1, 10., 12., 0, .6, 'stein', fase=.2)
        # Mittelbau: Gebälk, Attika mit weißer Inschrifttafel, Dreiecksgiebel
        gebaelk(B, rechteck(-8.9, -7.1, 8.9, 7.1), 12.2, 1.7, .8, 'granit')
        N.flaeche([(x, y, 13.92) for x, y in rechteck(-8.9, -7.1, 8.9, 7.1)], 'granit')
        for q in (-1, 1):
            N.flaeche([(-8.9, q * 7.1, 12.2), (-8.9, q * 5.4, 12.2), (8.9, q * 5.4, 12.2), (8.9, q * 7.1, 12.2)][::-q], 'granit')
        N.quader(-7., -4.9, 13.9, 7., 4.9, 18.7, 'granit', ohne='uo')
        gebaelk(B, rechteck(-7., -4.9, 7., 4.9), 18.0, .9, .55, 'granit', zahn=False)
        for a, b in (((-7.5, -5.4), (7.5, -5.4)), ((7.5, 5.4), (-7.5, 5.4))):
            giebelfeld(B, a, b, 18.9, 2.9, .3, 'granit')
            if st < 2:
                B.kasten(a, b, 4.2, 10.8, 14.6, 17.6, -.5, -.3, 'stein')
                for u in (1.3, 3.2, 11.8, 13.7):
                    B.kasten(a, b, u - .5, u + .5, 13.9, 18., -.5, -.15, 'granit', ohne='uo')
        for s in (-1, 1):
            f = [(s * 7.6, -5.72, 18.88), (s * 7.6, 5.72, 18.88), (0, 5.72, 21.9), (0, -5.72, 21.9)]
            N.schraeg(f if s > 0 else f[::-1], 'granit')
        for s in (-1, 1):                                        # Genien und Wappenhalter auf dem Giebel
            G.gestalt('kas252', s * 2.1, 4.2, 21., 3.4, 180 - 20 * s, 1.2)
            G.gestalt('kas202', s * 3.4, -4., 20.4, 2.8, 15 * s, 1.2)
        if st < 2:
            N.quader(-1.1, 3.9, 21.6, 1.1, 4.6, 24.2, 'stein', ohne='u')
            N.quader(-1.0, -4.6, 21.6, 1.0, -3.9, 23.4, 'stein', ohne='u')
        return [N, G.netz(st)]
    abschluss(M, netze)
    la, lo = 40.419976, -3.688725
    w = welt(la, lo, 81.)
    M.fertig(la, lo, 81., name_lokal='Puerta de Alcalá', wikidata='Q1142059', sicht=2500, front=81., hoehe=666.2, grund=[w(*p) for p in rechteck(-26, -8.5, 26, 8.5)],
             eben=[dict(ring=[w(*p) for p in rechteck(-26, -9, 26, 9)], hoehe=666.2, rand=1., saum=16.)], enge=[dict(a=w(0, -8), b=w(0, 8), frei=2.4, hoch=9.5)])


# ---------- Palacio de Cristal ----------
def kreuz(d, hx=9.9, hy=8.4, lx=18., ly=15.5, vorn=14.):
    """Kleeblatt-Grundriss, um d nach innen gerückt: drei Arme enden als halbes Zwölfeck, der Arm nach -y gerade"""
    a, b = hx - d, hy - d
    bogen = lambda mx, my, r, w0: [(mx + r * math.cos(math.radians(w0 + 30 * i)), my + r * math.sin(math.radians(w0 + 30 * i))) for i in range(7)]
    return [(-b, -vorn + d), (b, -vorn + d), (b, -a)] + bogen(lx, 0, a, -90) + [(b, a)] + bogen(0, ly, b, 0) + [(-b, a)] + bogen(-lx, 0, a, 90) + [(-b, -a)]


def palacio_de_cristal(lib, aus):
    """Glashaus von 1887 auf Backsteinsockel: niedriger Umgang, hohes Schiff, vierseitige Glaskuppel, ionischer Portikus zum Teich (-y = Ost). x nach Norden, nord 259"""
    M = Mal('crystal-palace', lib, aus, name='Palacio de Cristal', gross=1.2, orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    M.farbton('eisen', (.36, .41, .43), rau=.45, schmutz=.3, var=.06, streifen=.3)
    M.farbton('kristall', (.115, .150, .165), rau=.07, glanz=1.)
    M.foto('ziegel', 'Bricks094', 1.6, einfarbig=True, hell=.20, farbe=(1.55, 1., .72), schmutz=.4, var=.12)
    M.farbton('keramik', (.50, .47, .36), rau=.3, var=.2)

    def netze(st):
        B = Bau(M, 'cristal%d' % st, st)
        N = B.N

        def glaswand(ring, z0, z1, feld, ab=0):
            for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
                L = math.dist(a, b)
                n = max(1, round(L / feld / (2 if st else 1)))
                w = L / n
                front(B, a, b, z0, z1, 'eisen', n, lambda i, u: dict(u=u, z=z0 + .1, b=w - .22, h=max(.4, z1 - z0 - .5 - w / 2), bogen='rund', fuell='kristall', tief=.1, fein=3 if st == 0 else 2), offen=st < 2, sockel=False)
                if st == 0 and z1 - z0 > 3:
                    P = B.lage(a, b)
                    for z in (z0 + (z1 - z0) * .36, z0 + (z1 - z0) * .68):
                        N.flaeche([P(.1, z, -.03), P(L - .1, z, -.03), P(L - .1, z + .07, -.03), P(.1, z + .07, -.03)], 'eisen')

        def glasdach(r0, z0, r1, z1, feld):
            """Schräge Glasflächen zwischen zwei Ringen, Sprossen obenauf"""
            for a, b, c, d in zip(r0, r0[1:] + r0[:1], r1[1:] + r1[:1], r1):
                N.flaeche([(*a, z0), (*b, z0), (*c, z1), (*d, z1)], 'kristall')
                n = max(1, round(math.dist(a, b) / feld)) if st == 0 else 1
                for i in range(n):
                    t = i / n
                    p, q = [a[k] + (b[k] - a[k]) * t for k in (0, 1)], [d[k] + (c[k] - d[k]) * t for k in (0, 1)]
                    L = math.dist(a, b)
                    e = [(b[k] - a[k]) / L * .05 for k in (0, 1)]
                    if st < 2:
                        N.flaeche([(p[0] - e[0], p[1] - e[1], z0 + .05), (p[0] + e[0], p[1] + e[1], z0 + .05), (q[0] + e[0], q[1] + e[1], z1 + .05), (q[0] - e[0], q[1] - e[1], z1 + .05)], 'eisen')

        R0, R1 = kreuz(0.), kreuz(3.3)
        for a, b in zip(R0, R0[1:] + R0[:1]):                    # Sockel: Backstein mit Keramikband
            L = math.dist(a, b)
            B.kasten(a, b, 0, L, F, .95, -.3, .12, 'ziegel', ohne='u')
            B.kasten(a, b, 0, L, .95, 1.3, -.3, .16, 'keramik', ohne='u')
        glaswand(R0, 1.3, 7.2, 1.55)
        B.profil(R0, [(0, 7.2), (.12, 7.25), (.12, 7.55), (.4, 7.75), (.4, 7.95), (-.3, 8.)], 'eisen')
        glasdach(kreuz(.2), 8., R1, 9.6, 1.55)
        glaswand(R1, 9.6, 13.4, 1.45)
        B.profil(R1, [(0, 13.4), (.1, 13.45), (.32, 13.7), (.32, 13.85), (-.2, 13.9)], 'eisen')
        R = [(kreuz(3.4), 13.9), (kreuz(4.4), 15.4), (kreuz(6.0), 16.6)]
        for (r0, z0), (r1, z1) in zip(R, R[1:]):
            glasdach(r0, z0, r1, z1, 1.45)
        N.quader(-18., -3.9, 16.4, 18., 3.9, 16.65, 'kristall', ohne='u')
        N.quader(-2.4, -8., 16.4, 2.4, 15.5, 16.65, 'kristall', ohne='u')
        # Vierung: Tambour mit Bogenfenstern und geschweifte Vierkantkuppel
        q = lambda r: rechteck(-r, -r, r, r)
        glaswand(q(6.3), 13.9, 17.6, 1.55)
        B.profil(q(6.3), [(0, 17.6), (.15, 17.65), (.45, 17.9), (.45, 18.1), (-.2, 18.15)], 'eisen')
        K = [(6.2, 18.1), (5.7, 19.4), (4.8, 20.7), (3.4, 21.8), (1.8, 22.5)]
        for (r0, z0), (r1, z1) in zip(K, K[1:]):
            glasdach(q(r0), z0, q(r1), z1, 1.55)
            for sx in (-1, 1) if st < 2 else ():                  # Grate
                for sy in (-1, 1):
                    f = [(sx * r0 - .12, sy * r0 + .12 * sx * sy, z0 + .08), (sx * r0 + .12, sy * r0 - .12 * sx * sy, z0 + .08), (sx * r1 + .12, sy * r1 - .12 * sx * sy, z1 + .08), (sx * r1 - .12, sy * r1 + .12 * sx * sy, z1 + .08)]
                    N.schraeg(f if sy < 0 else f[::-1], 'eisen')
        N.quader(-1.8, -1.8, 22.4, 1.8, 1.8, 22.7, 'eisen', ohne='u')
        N.dreh([(.5, 22.7), (.5, 23.6), (.65, 23.7), (.2, 24.3), (.08, 24.6), (.05, 26.), (0, 26.1)], 'eisen', n=(10, 6, 4)[st], zu=False)
        # Portikus mit vier ionischen Säulenpaaren, Freitreppe zum Wasser
        y0, y1 = -17.6, -14.
        N.quader(-8.4, y0 - .4, F, 8.4, y1, 1.25, 'stein', ohne='un')
        for x in (-7.3, -2.6, 2.6, 7.3):
            for d in (-.55, .55) if st < 2 else (0,):
                saeule(B, x + d, y0 + .7, 1.25, 5.6, .32, 'stein')
        gebaelk(B, [(-8.2, y1), (-8.2, y0), (8.2, y0), (8.2, y1)], 6.85, 1.1, .4, 'stein', zu=False)
        N.flaeche([(-8.2, y0, 6.85), (-8.2, y1, 6.85), (8.2, y1, 6.85), (8.2, y0, 6.85)], 'stein')
        N.flaeche([(-8.2, y0, 7.95), (8.2, y0, 7.95), (8.2, y1, 7.95), (-8.2, y1, 7.95)], 'stein')
        balustrade(B, [(-8., y1), (-8., y0 + .1), (8., y0 + .1), (8., y1)], 7.95, 1., 'stein', zu=False, feld=2.6)
        for i in range(8) if st < 2 else ():
            N.quader(-5.6 - i * .22, y0 - .4 - .42 * (i + 1), F, 5.6 + i * .22, y0 - .4 - .42 * i, 1.08 - i * .3, 'stein', ohne='un')
        if st == 0:                                              # Türen in der Glasfront hinter den Säulen
            for x in (-4.8, 0, 4.8):
                tafel(B, (-8.4, -14.), (8.4, -14.), x + 8.4, 1.3, 1.9, 3.4, 'dunkel', .02)
        return [N]
    abschluss(M, netze, (.06, .3, 1.))
    la, lo = 40.413597, -3.682009
    w = welt(la, lo, 259.)
    M.fertig(la, lo, 259., name_lokal='Palacio de Cristal', wikidata='Q2420025', sicht=900, front=79., hoehe=672.4, grund=[w(*p) for p in ((-9, -19), (9, -19), (9, -11), (20, -11), (29, -5), (29, 5), (20, 11), (9, 11), (9, 17), (4, 25), (-4, 25), (-9, 17), (-9, 11), (-20, 11), (-29, 5), (-29, -5), (-20, -11), (-9, -11))],
             eben=[dict(ring=[w(*p) for p in ((-9, -16), (9, -16), (28, -8), (28, 8), (6, 24), (-6, 24), (-28, 8), (-28, -8))], hoehe=672.4, rand=1., saum=8.)])


# ---------- Denkmal für Alfonso XII ----------
def alfonso_xii(lib, aus):
    """Denkmal am Teich (1922): 30 m hoher Pfeiler mit bronzenem Reiter, halbrunder Säulengang dahinter, Treppe mit Löwen ins Wasser. Blick und Treppe nach -y (Westsüdwest), nord 75"""
    M = Mal('monument-to-king-alfonso-xii', lib, aus, name='Monumento a Alfonso XII', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    M.farbton('gruen', (.050, .060, .050), rau=.5, schmutz=.4, var=.12, streifen=.5, kante=0, dichte=2.)
    G, D, pf = Gestalten(M, 'stein', (520, 210, 0)), Gestalten(M, 'bronze', (500, 40, 0)), [(ob, (n[0], 0, 0)) for ob, n in pferde_von(M)]

    def netze(st):
        B = Bau(M, 'alfonso%d' % st, st)
        N, U = B.N, -4.5
        pt = lambda r, w: (r * math.sin(math.radians(w)), r * math.cos(math.radians(w)))
        ns = (13, 6, 4)[st]
        for s in (-1, 1):                                        # Säulengang: zwei Reihen auf einem Sockel, Gebälk, Balustrade
            W = [12 + (94 - 12) * i / ns for i in range(ns + 1)]
            ai, aa = [pt(24.9, s * w) for w in W], [pt(30.1, s * w) for w in W]
            ring = (ai + aa[::-1]) if s < 0 else (aa + ai[::-1])
            if s > 0:
                ring = ring[::-1]
            fl = 0.
            for i in range(len(ring)):
                fl += ring[i - 1][0] * ring[i][1] - ring[i][0] * ring[i - 1][1]
            ring = ring if fl > 0 else ring[::-1]
            for a, b in zip(ring, ring[1:] + ring[:1]):
                B.kasten(a, b, 0, math.dist(a, b), U, 1.5, -.05, .0, 'stein', ohne='uo')
            for i in range(ns):
                q = lambda r0, r1, z, hoch: [(*pt(r0, s * W[i]), z), (*pt(r0, s * W[i + 1]), z), (*pt(r1, s * W[i + 1]), z), (*pt(r1, s * W[i]), z)][::(-1 if s > 0 else 1) * (-1 if hoch else 1)]
                N.flaeche(q(24.9, 30.1, 1.5, True), 'stein')
                N.flaeche(q(25.2, 29.8, 8.5, False), 'stein')
                N.flaeche(q(25.2, 29.8, 10.1, True), 'stein')
            gi, ga = [pt(25.2, s * w) for w in W], [pt(29.8, s * w) for w in W]
            for pfad, innen in ((gi, True), (ga, False)):
                p = pfad if (s > 0) == innen else pfad[::-1]
                p = p if True else p
                gebaelk(B, p, 8.5, 1.6, .5, 'stein', zu=False, zahn=False)
                if st < 2:
                    balustrade(B, p, 10.1, 1.1, 'stein', zu=False, feld=6.)
            k = (13, 10, 7)[st]
            for i in range(k):
                w = 14.5 + (92 - 14.5) * (i + .5) / k
                for r in (25.75, 29.25):
                    x, y = pt(r, s * w)
                    if st == 0:
                        saeule(B, x, y, 1.5, 7., .42, 'stein', 'dorisch', schlicht=True)
                    else:
                        N.dreh([(.55, 1.5), (.4, 2.1), (.36, 8.1), (.56, 8.5)], 'stein', n=5, mitte=(x, y), zu=False)
            for w, h in ((8.5, 11.4), (97., 12.2)):               # Kopfbauten mit Gruppen
                x, y = pt(27.5, s * w)
                m = N.marke()
                N.quader(-2.9, -2.4, U, 2.9, 2.4, h, 'stein', ohne='u')
                if st < 2:
                    N.quader(-3.2, -2.7, h - 1.5, 3.2, 2.7, h - .9, 'stein')
                    N.quader(-3.2, -2.7, U, 3.2, 2.7, 1.5, 'stein', ohne='u')
                N.drehe(-s * w, ab=m)
                N.schiebe(x, y, 0, ab=m)
                G.gestalt('kas250', x, y, h, 3.2, 0 if w > 50 else 0, 1.2)
        # Stufenunterbau und Pfeiler
        for i, (a, b, z) in enumerate(((9.6, 9., .4), (9., 8.4, .8), (8.4, 7.8, 1.2))):
            N.quader(-a, -b, U, a, b, z, 'stein', ohne='u')
        N.quader(-5.6, -5.2, 1.2, 5.6, 5.2, 4.2, 'stein', ohne='u')
        N.quader(-4., -4., 4.2, 4., 4., 8.4, 'stein', ohne='u')
        gebaelk(B, rechteck(-4., -4., 4., 4.), 7.8, .9, .45, 'stein', zahn=False)
        for z0, z1, r0, r1 in ((8.7, 10.2, 3.6, 3.1), (10.2, 17.8, 2.6, 2.3)):
            a, b = rechteck(-r0, -r0, r0, r0), rechteck(-r1, -r1, r1, r1)
            for k in range(4):
                N.flaeche([(*a[k], z0), (*a[(k + 1) % 4], z0), (*b[(k + 1) % 4], z1), (*b[k], z1)], 'stein')
        N.flaeche([(x, y, 10.2) for x, y in rechteck(-3.1, -3.1, 3.1, 3.1)], 'stein')
        gebaelk(B, rechteck(-2.3, -2.3, 2.3, 2.3), 17.6, 1.9, 1.1, 'stein', zahn=False)
        N.quader(-1.9, -2.9, 19.4, 1.9, 2.9, 21.4, 'stein', ohne='u')
        if st < 2:
            for s in 'senw':                                      # Bronzereliefs, Eckpfeiler
                a, b = seite(-4., -4., 4., 4., s)
                B.kasten(a, b, 1.6, 6.4, 4.8, 7.4, 0, .15, 'bronze')
                a, b = seite(-2.6, -2.6, 2.6, 2.6, s)
                B.kasten(a, b, 1.2, 4., 11., 13.2, -.1, .12, 'bronze')
            for x in (-3.1, 3.1):
                for y in (-3.1, 3.1):
                    if st == 0:                                    # die Scans lassen sich nicht unter 300 Dreiecke bringen
                        G.figur(x * 1.02, y * 1.02, 8.7, 3.6, 0 if y < 0 else 180)
        for x, y, w in ((0, -6.5, 0), (6.9, 0, 90), (-6.9, 0, -90), (0, 6.5, 180)):   # sitzende Gruppen Frieden, Fortschritt, Freiheit
            G.gestalt('kas202', x, y, 1.2, 4.4, w, 1.25)
            if st == 0:
                D.gestalt('kas252', x * .74, y * .74, 4.2, 3.2, w, 1.1)
        Q = M.netz('ross%d' % st)
        reitstand(M, Q, pf, st, 0, 0, 21.4, 2.3, 'bronze')
        if st == 1:                                              # die Scans behalten vereinfacht 4500 Dreiecke, hier genügt die Form: Rumpf, Hals, Beine, Reiter
            Q.dreh([(.55, 24.6), (.42, 25.4), (.55, 26.4), (.2, 26.8), (.26, 27.2), (0, 27.6)], 'bronze', n=7, zu=False)
            Q.dreh([(0, 23.3), (.75, 23.6), (.95, 24.3), (.7, 24.9), (0, 25.1)], 'bronze', n=8, sy=2.2, zu=False)
            Q.dreh([(.6, 24.3), (.45, 25.3), (.4, 26.), (0, 26.4)], 'bronze', n=6, mitte=(0, -1.9), sy=1.5, zu=False)
            for x, y in ((-.5, -1.5), (.5, -1.5), (-.5, 1.5), (.5, 1.5)):
                Q.dreh([(.2, 21.4), (.16, 22.4), (.32, 23.9)], 'bronze', n=5, mitte=(x, y), zu=False)
        if st == 2:
            Q.dreh([(1.1, 21.4), (1.5, 23.8), (.7, 25.8), (.3, 27.9), (0, 28.1)], 'bronze', n=5, sy=1.8)
        # Terrasse und Treppe zum Wasser, seitliche Wangen mit Löwen
        N.quader(-24., -11., U, 24., -8.6, 0., 'stein', ohne='un')
        n = (9, 4, 2)[st]
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            N.quader(-17. + 2. * t0, -11. - 14. * t1, U, 17. - 2. * t0, -11. - 14. * t0, -.3 - 2.6 * t0 - .2, 'stein', ohne='un')
        for s in (-1, 1):
            N.quader(*[s * 17. if s > 0 else -20.4], -19., U, *[20.4 if s > 0 else -17.], -11., 1.0, 'stein', ohne='un')
            N.quader(*[13.6 if s > 0 else -16.4], -27.6, U, *[16.4 if s > 0 else -13.6], -24.4, .6, 'stein', ohne='u')
            if st < 2:
                balustrade(B, [(s * 24., -11.), (s * 20.4, -11.)][::s], 0., 1., 'stein', zu=False, feld=3.)
            for x, y, z in ((s * 18.7, -17., 1.), (s * 15., -26., .6)):   # liegende Löwen: Leib, Kopf, Pranken
                m = N.marke()
                N.dreh([(0, 0), (.62, .15), (.7, .6), (.5, 1.05), (0, 1.2)], 'bronze' if z > .8 else 'stein', n=(10, 6, 4)[st], sy=2.1, zu=False)
                N.dreh([(0, .8), (.62, 1.05), (.7, 1.5), (.45, 1.95), (0, 2.1)], 'bronze' if z > .8 else 'stein', n=(10, 6, 4)[st], mitte=(0, -1.2), zu=False)
                if st < 2:
                    for q in (-.4, .4):
                        N.quader(q - .17, -2.5, 0, q + .17, -1., .4, 'bronze' if z > .8 else 'stein', ohne='u')
                N.schiebe(x, y, z, ab=m)
        return [N, G.netz(st), D.netz(st), Q]
    abschluss(M, netze, (.1, .4, 1.4))
    la, lo = 40.417314, -3.683067
    w = welt(la, lo, 75.)
    ring = [(31 * math.sin(math.radians(a)), 31 * math.cos(math.radians(a))) for a in range(-100, 101, 25)]
    M.fertig(la, lo, 75., name_lokal='Monumento a Alfonso XII', wikidata='Q3862645', sicht=2500, front=255., hoehe=674.2, grund=[w(*p) for p in ring[::-1] + [(-25, -12), (25, -12)]][::1],
             eben=[dict(ring=[w(*p) for p in ring + [(24, -10), (-24, -10)]], hoehe=674.2, rand=1., saum=10.)])


# ---------- Palacio de Cibeles ----------
WEST = [(-60, -58), (-54.5, -10), (-46, -6.5), (-8, 38.5), (-9, 49), (22, 53.4), (22, -70.5), (-56, -65.6)]
OST = [(40, 56.8), (56.4, 59.6), (57.5, -6), (58.7, -73), (40, -71.8)]


def palacio_de_cibeles(lib, aus):
    """Früheres Postamt (1919) am Kibelebrunnen: Schaufront nach Nordwesten mit zwei Türmen, dahinter der Mittelturm; zwischen West- und Ostbau die Glasgalerie, durch die die Strecke läuft (x 22 bis 40). Genordet; z = 0 auf 664 m, das Gelände fällt nach Westen um 6 m"""
    M = Mal('cybele-palace', lib, aus, name='Palacio de Cibeles', gross=2., orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    M.farbton('eisen', (.52, .53, .52), rau=.4)
    M.farbton('scheibe', (.42, .50, .54), rau=.12, glanz=1.)

    def netze(st):
        B = Bau(M, 'cibeles%d' % st, st)
        rund = lambda u, z, b, h, **k: dict(dict(u=u, z=z, b=b, h=h, bogen='rund', fuell='glas', tief=.4, fein=3), **k)
        N, U, H = B.N, -9., 25.

        def fiale(x, y, z, r, h):
            N.quader(x - r, y - r, z, x + r, y + r, z + h * .5, 'stein', ohne='uo')
            N.dreh([(r * 1.5, z + h * .5), (0, z + h)], 'stein', n=4, mitte=(x, y), zu=False)

        def fassade(a, b, h=H, achse=8.3, krone=True, unten=0., fein=True):
            L = math.dist(a, b)
            n = max(1, round(L / achse))
            glatt = lambda u, z, b, h, **k: dict(u=u, z=z, b=b, h=h, bogen='recht', fuell='glas', tief=.4, **k)
            fu = lambda i, u: rund(u, unten, 2.8, 5.4 - unten, fuell='glas', gewaende='stein' if fein else None, rahmen=.25, tief=.5, fein=4)
            fe = lambda i, u: [glatt(u - .8, 9.4, 1.25, 3.5), glatt(u + .8, 9.4, 1.25, 3.5), glatt(u - .8, 14.8, 1.25, 3.2), glatt(u + .8, 14.8, 1.25, 3.2), *[rund(u + d, 20., 1.25, 1.7, fein=2) for d in ((-.8, .8) if fein else ())]]
            front(B, a, b, U, 8.6, 'stein', n, fu, sockel=False)
            front(B, a, b, 8.6, h, 'stein', n, fe, pfeiler=.9 if fein else 0., vor=.35, sockel=False)
            if st == 0 and fein:                                 # Balkone
                for i in range(n):
                    u = (i + .5) * L / n
                    for z in (9.1, 14.5):
                        B.kasten(a, b, u - 1.6, u + 1.6, z, z + .3, 0, .6, 'stein')
            if st < 2:
                for z, v in ((8.4, .45), (18.9, .35)):
                    B.kasten(a, b, 0, L, z, z + .4, 0, v, 'stein')
            gebaelk(B, [a, b], h - 1.2, 1.2, .7, 'stein', zu=False, zahn=False)
            if krone:
                P = B.lage(a, b)
                N.flaeche([P(0, h, 0), P(L, h, 0), P(L, h + 1.3, 0), P(0, h + 1.3, 0)], 'stein')
                N.flaeche([P(L, h, -.4), P(0, h, -.4), P(0, h + 1.3, -.4), P(L, h + 1.3, -.4)], 'stein')
                N.flaeche([P(0, h + 1.3, 0), P(L, h + 1.3, 0), P(L, h + 1.3, -.4), P(0, h + 1.3, -.4)], 'stein')
                for i in range(n + 1) if st == 0 and fein else ():
                    x, y, _ = P(min(max(.4, L * i / n), L - .4), 0, -.1)
                    fiale(x, y, h, .28, 3.4)

        def turm(x, y, r, z0, z1, w=0., grund=U, laterne=True):
            """Vierkantturm mit offenem Kranz aus Fialen"""
            m = N.marke()
            for q in 'senw':
                a, b = seite(-r, -r, r, r, q)
                n = max(1, round(2 * r / 3.4))
                front(B, a, b, grund, z1, 'stein', n, lambda i, u: [rund(u, z, 1.3, 2.2, fuell='glas', gewaende='stein' if z > z1 - 8 else None, rahmen=.2, fein=3) for z in [z1 - 5.4 - 5.4 * k for k in range(6)] if z > max(z0, grund + 1)], sockel=False)
                if st < 2:
                    for z in (z1 - 6.6, z1 - 1.):
                        B.kasten(a, b, 0, 2 * r, z, z + .5, 0, .45, 'stein')
                    for u in (.5, 2 * r - .5):
                        B.kasten(a, b, u - .5, u + .5, grund, z1, 0, .3, 'stein', ohne='uo')
            N.flaeche([(p, q, z1) for p, q in rechteck(-r, -r, r, r)], 'stein')
            for sx in (-1, 1):
                for sy in (-1, 1):
                    fiale(sx * (r - .45), sy * (r - .45), z1, .5, 5.)
            if st < 2 and laterne:
                e = r * .62
                for q in 'senw':                                  # Laterne im Kranz
                    a, b = seite(-e, -e, e, e, q)
                    front(B, a, b, z1, z1 + 3.4, 'stein', 2, lambda i, u: rund(u, z1 + .3, e * .62, 1.6, fuell='dunkel'), offen=True, sockel=False)
                    B.kasten(a, b, 0, 2 * e, z1 + 3.4, z1 + 3.9, -.2, .3, 'stein')
                    x, y = [(a[k] + b[k]) / 2 for k in (0, 1)]
                    fiale(x, y, z1 + 3.8, .28, 2.6)
                N.flaeche([(p, q, z1 + 3.8) for p, q in rechteck(-e, -e, e, e)], 'stein')
            N.drehe(w, ab=m)
            N.schiebe(x, y, 0, ab=m)

        W, O = WEST[::-1], OST[::-1]                              # gegen den Uhrzeigersinn: außen rechts
        for R in (W, O):
            for a, b in zip(R, R[1:] + R[:1]):
                innen = a[0] == b[0] and a[0] in (22, 40)
                fassade(a, b, krone=not innen, unten=-3.6 if not innen else -.6, fein=innen or min(a[1], b[1]) > -12 and max(a[0], b[0]) < 57)
        # Dächer (von unten nie zu sehen): flach in Stücken
        for p in ([(-60, -58), (-56, -65.6), (22, -70.5), (22, 53.4), (-9, 49), (-8, 38.5), (-46, -6.5), (-54.5, -10)], [(40, -71.8), (58.7, -73), (57.5, -6), (56.4, 59.6), (40, 56.8)]):
            m = (sum(x for x, _ in p) / len(p) + (4 if len(p) > 6 else 0), sum(y for _, y in p) / len(p) - (12 if len(p) > 6 else 0))
            for a, b in zip(p, p[1:] + p[:1]):
                N.flaeche([(*a, H), (*b, H), (*m, H)], 'granit')
        # Schaufront im eigenen Achsenkreuz (Blick -y), dann nach Nordwesten gedreht
        m = N.marke()
        x0, y0 = 10.5, -3.6
        for a, b in (((-x0, y0), (x0, y0)), ((x0, y0), (x0, 3)), ((-x0, 3), (-x0, y0))):
            L = math.dist(a, b)
            breit = L > 15
            front(B, a, b, U, 20.5, 'stein', 3 if breit else 1, lambda i, u: [rund(u, -3.6, 4.2 if breit else 1.6, 7.4 if breit else 4, fuell='dunkel' if breit else 'glas', gewaende='stein', rahmen=.4, tief=1.2 if breit else .4, fein=5), rund(u, 10., 4.2 if breit else 1.6, 6.5, gewaende='stein', rahmen=.3, fein=5)], pfeiler=1.2, vor=.6, offen=st < 2, sockel=False)
            front(B, a, b, 20.5, 33., 'stein', 3 if breit else 1, lambda i, u: [rund(u + d, 22.4, 1.2, 4.4, gewaende='stein', rahmen=.15) for d in ((-1.9, 0, 1.9) if breit else (0,))], pfeiler=1.2, vor=.6, offen=st < 2, sockel=False)
            gebaelk(B, [a, b], 31.6, 1.4, .8, 'stein', zu=False, zahn=False)
        N.quader(-x0, y0, 32.9, x0, 3., 33., 'granit', ohne='uwsen')
        N.quader(-5.6, y0 + .3, 33., 5.6, 1., 37.4, 'stein', ohne='u')
        if st < 2:
            scheibe(B, (-5.6, y0 + .3), (5.6, y0 + .3), 5.6, 35.3, 1.35, 'glas', .08, 16, 'stein')
            for x in (-9.9, -5.9, 5.9, 9.9):
                fiale(x, y0 + .7, 33., .55, 6.)
            for x in (-2., 2.):
                fiale(x, y0 + .8, 37.4, .4, 3.6)
        N.drehe(231.5, ab=m)
        N.schiebe(-26.2, 17.2, 0, ab=m)
        turm(-45.5, -5., 5., 24, 40., 51.5)
        turm(-9.5, 39.5, 5., 24, 40., 51.5)
        turm(-55.5, -60., 4.6, 24, 33.5, 5.)
        turm(52., 55.2, 4.6, 24, 33.5, 10.)
        turm(17.6, 49.2, 4.2, 24, 32.5, 8.)
        # Mittelturm: Vierkant, darüber Achteck mit Kranz
        turm(-13., 6.8, 8.2, 25, 47., 51.5, 24., False)
        m = N.marke()
        acht = [(5.6 * math.cos(math.radians(22.5 + 45 * i)), 5.6 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
        for a, b in zip(acht, acht[1:] + acht[:1]):
            L = math.dist(a, b)
            front(B, a, b, 47., 61., 'stein', 1, lambda i, u: [rund(u, 51.3, 1.5, 7., fuell='dunkel', gewaende='stein', rahmen=.3)], offen=st < 2, sockel=False)
            if st < 2:
                B.kasten(a, b, 0, L, 60.2, 61., 0, .7, 'stein')
                B.kasten(a, b, 0, L, 61., 62.2, -.3, .3, 'stein')
            fiale(a[0], a[1], 47. if st == 0 else 61., .5, 18.5 if st == 0 else 5.)
        N.flaeche([(x, y, 61.) for x, y in acht], 'stein')
        N.dreh([(3.2, 61.), (3.2, 64.), (3.7, 64.3), (1.2, 66.6), (.4, 67.4), (.15, 70.5), (0, 71.)], 'stein', n=(8, 8, 5)[st], zu=False)
        N.drehe(51.5, ab=m)
        N.schiebe(-13., 6.8, 0, ab=m)
        # Glasgalerie: Tonnendach zwischen den beiden Bauten, von unten und oben zu sehen
        n, r = (10, 6, 4)[st], 9.
        k = [(31. - r * math.cos(math.pi * i / n), 20.5 + 5.2 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        ys = [55. - 125. * i / (25, 8, 1)[st] for i in range((25, 8, 1)[st] + 1)]
        for (xa, za), (xb, zb) in zip(k, k[1:]):
            f = [(xa, 55., za), (xa, -70., za), (xb, -70., zb), (xb, 55., zb)]
            N.flaeche(f[::-1], 'scheibe')
            N.flaeche([(x, y, z + .06) for x, y, z in f], 'scheibe')
            for y in ys if st < 2 else ():                        # Bögen
                for d in (-1, 1):
                    g = [(xa, y + d * .13, za - .35), (xb, y + d * .13, zb - .35), (xb, y + d * .13, zb), (xa, y + d * .13, za)]
                    N.flaeche(g if d < 0 else g[::-1], 'eisen')
                N.flaeche([(xa, y - .13, za - .35), (xa, y + .13, za - .35), (xb, y + .13, zb - .35), (xb, y - .13, zb - .35)], 'eisen')
        for (xa, za) in k[1:-1] if st == 0 else ():               # Pfetten
            N.flaeche([(xa - .06, 55., za - .1), (xa - .06, -70., za - .1), (xa + .06, -70., za - .1), (xa + .06, 55., za - .1)][::-1], 'eisen')
        return [N]
    abschluss(M, netze, (.14, .6, 2.))
    la, lo = 40.418903, -3.691926
    w = welt(la, lo, 0.)
    M.fertig(la, lo, 0., name_lokal='Palacio de Cibeles', wikidata='Q1849031', sicht=4000, front=308., hoehe=664.,
             grund=[w(*p) for p in WEST], weg=[[w(*p) for p in OST], [w(*p) for p in ((-61, -67), (59, -74), (57, 60), (-12, 51), (-12, 36), (-45, -5), (-57, -9))]], enge=[dict(a=w(35, 53), b=w(29.6, 40), frei=3.5, hoch=16.), dict(a=w(29.6, 40), b=w(32, -72), frei=6., hoch=16.)])


# ---------- Museo del Prado ----------
def prado(lib, aus):
    """Villanueva-Bau (1819): langer Mittelbau aus Granit und Backstein zwischen zwei Eckbauten, Rundbau und Backsteinfront nach Osten zur Strecke, Säulenvorhalle nach Westen. x nach Osten, nord -8; der Dachgarten der Erweiterung bleibt Gelände, dort läuft die Strecke"""
    M = Mal('museo-del-prado', lib, aus, name='Museo del Prado', gross=2., orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    M.foto('ziegel', 'Bricks094', 1.8, einfarbig=True, hell=.24, farbe=(1.50, 1., .74), schmutz=.4, var=.12, streifen=.25)
    M.foto('dach', 'clay_roof_tiles_02', 2.5, einfarbig=True, hell=.17, farbe=(1.55, 1., .72), schmutz=.4, var=.16, patina=.2)

    def netze(st):
        B = Bau(M, 'prado%d' % st, st)
        N, U = B.N, -4.

        def seitenfront(a, b, h, mat='ziegel'):
            L = math.dist(a, b)
            n = max(1, round(L / 4.8))
            w = L / n
            front(B, a, b, U, 5.9, 'granit', n, lambda i, u: dict(u=u, z=1.1, b=1.9, h=2.5, bogen='rund', fuell='glas', tief=.5, gewaende='stein', rahmen=.2, fein=4), sockel=False)
            hoch = 3.4 if h < 15 else 4.6
            front(B, a, b, 5.9, h, mat, n, lambda i, u: eckig(u, 7.3, 1.6, hoch, fuell='glas', gewaende='granit', rahmen=.32, tief=.4), sockel=False)
            if st < 2:
                B.kasten(a, b, 0, L, 5.7, 6.3, 0, .22, 'granit')
                for i in range(n + 1):
                    u = min(max(.45, i * w), L - .45)
                    B.kasten(a, b, u - .45, u + .45, 6.3, h - 1.3, 0, .18, 'granit', ohne='uo')
            gebaelk(B, [a, b], h - 1.3, 1.3, .9, 'granit', zu=False, zahn=False)

        for x0, y0, x1, y1, h, ohne in ((-26., -59., 6., -14., 13.4, 'sn'), (-26., 14., 6., 55., 13.4, 'sn'), (-27.5, -14., 12., 14., 17., ''), (-36., -103.5, 8., -59., 17., ''), (-38.5, 55., 3.6, 103., 17., '')):
            for s in 'senw':
                if s not in ohne:
                    seitenfront(*seite(x0, y0, x1, y1, s), h)
            walm(B, x0 - .8, y0 - (.8 if not ohne else 0), x1 + .8, y1 + (.8 if not ohne else 0), h, h + 3.6, 9.)
        # Rundbau des Velázquez-Saals nach Osten
        r, n = 9., (12, 8, 5)[st]
        k = [(12. + r * math.cos(math.radians(-90 + 180 * i / n)), r * math.sin(math.radians(-90 + 180 * i / n))) for i in range(n + 1)]
        for a, b in zip(k, k[1:]):
            L = math.dist(a, b)
            front(B, a, b, U, 5.9, 'granit', 1, lambda i, u: dict(u=u, z=1.1, b=1.2, h=2.6, bogen='rund', fuell='glas', tief=.4, fein=3), sockel=False)
            front(B, a, b, 5.9, 14.5, 'ziegel', 1, lambda i, u: eckig(u, 7.4, 1.2, 4., fuell='glas', gewaende='granit', rahmen=.25), sockel=False)
        B.profil(k, [(0, 5.7), (.22, 5.75), (.22, 6.3), (0, 6.35)], 'granit', False)
        gebaelk(B, k, 13.2, 1.3, .8, 'granit', zu=False, zahn=False)
        for (xa, ya), (xb, yb) in zip(k, k[1:]):
            q = 1.09
            N.schraeg([(12. + (xa - 12.) * q, ya * q, 14.5), (12. + (xb - 12.) * q, yb * q, 14.5), (12., 0., 17.4)], 'dach')
        # Säulenvorhalle nach Westen: sechs dorische Säulen, Attika mit Relief
        for i in range(6):
            saeule(B, -35.6, -9.5 + 3.8 * i, .6, 10.6, .85, 'stein', 'dorisch')
        N.quader(-37.2, -11.4, U, -27.5, 11.4, .6, 'granit', ohne='ue')
        gebaelk(B, [(-27.5, 11.), (-36.6, 11.), (-36.6, -11.), (-27.5, -11.)], 11.2, 2., .8, 'granit', zu=False)
        N.flaeche([(-36.6, -11., 11.2), (-36.6, 11., 11.2), (-27.5, 11., 11.2), (-27.5, -11., 11.2)], 'granit')
        N.quader(-36., -9., 13.1, -27., 9., 18.2, 'stein', ohne='u')
        gebaelk(B, rechteck(-36., -9., -27., 9.), 17.6, .9, .5, 'granit', zahn=False)
        return [N]
    abschluss(M, netze, (.12, .5, 1.6))
    la, lo = 40.413828, -3.692105
    w = welt(la, lo, -8.)
    M.fertig(la, lo, -8., name_lokal='Museo del Prado', wikidata='Q160112', sicht=1500, front=262., hoehe=647.4, grund=[w(*p) for p in rechteck(-42, -108, 26, 108)], weg=[[w(*p) for p in rechteck(20, -66, 54, 58)]])


if __name__ == '__main__':
    a = argumente()
    for name in (a[2].split(',') if len(a) > 2 else ['puerta_de_alcala', 'palacio_de_cristal', 'alfonso_xii', 'palacio_de_cibeles', 'prado']):
        globals()[name](a[0], a[1])
