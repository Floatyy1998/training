# Wahrzeichen Rom, Osthälfte der Strecke "rom", neuere Fassungen: maerkte (Trajansmärkte als gestaffelte Ruine mit Torre delle Milizie), venusroma (Tempel der Venus und Roma),
# maxentius (Form aus mark_rom8, fleckiger Ziegel), nerva (Colonnacce am richtigen Platz) und die ausgegrabenen Kaiserforen rechts und links der Via dei Fori Imperiali:
# traian, via, augustus, caesar, pace; altare (Vittoriano aus mark_rom9 mit Quaderwänden), aracoeli (Kirche dahinter), kolos (Kolosseum aus mark_rom.py mit geschlossener Rückseite in der mittleren Stufe). Jede Grube bringt Boden, Stützmauer mit Geländer, Mauerzüge und Säulen aus der Karte mit (mark_rom_ost_daten.json, dort auch Baugrund und Randhöhen)
# Alles andere an Kolosseum, Foren und Piazza Venezia steht in mark_rom.py, mark_rom2.py, mark_rom8.py und mark_rom9.py; dieses Skript nimmt deren Werkzeug (Säulen, gebrochene Mauern, Trümmer).
# Achsen wie dort: x rechts, y in Richtung nord (Grad auf der Kompassrose), z hoch; 0 = Boden am Fuß. Wände a -> b so, dass außen rechts liegt.
# Aufruf: blender -b --factory-startup -P mark_rom_ost.py -- <Texturensammlung> <Ausgabeordner> [maerkte,venusroma,…]
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark_rom8 as R8  # noqa: E402
from mark import argumente  # noqa: E402
from mark_rom8 import TIEF, baue, deckel, feld, fuss, mauer, rechteck, saeule, truemmer, welt, zacken  # noqa: E402

ALT = R8.stoffe


def gruen(k, c):
    """Grabungsboden: Gras, dazwischen in großen weichen Flecken trockene Erde"""
    f = k.plus(k.mal(k.rauschen(.055, 3, versatz=2.3), .7), k.mal(k.rauschen(.35, 3, versatz=7.1), .3))
    c = k.mix(k.spanne(f, .44, .56, 0, 1, weich=True), (.105, .150, .034), (.27, .205, .125))
    return k.mix(k.spanne(k.rauschen(.9, 3, versatz=5.7), .55, .75, 0, .4, weich=True), c, (.17, .165, .06))


def stoffe(M, namen):
    """Stoffe von mark_rom8, dazu fleckiger alter Ziegel statt des sauberen, Dachziegel, Fensterbilder und Stuckfelder"""
    d = dict(schmutz=.6, var=.18, streifen=.5)
    neu = dict(
        ziegel=lambda n: M.foto(n, 'ro_ziegelalt', 6.4, hell=.29, farbe=(1.54, 1., .60), kante=0, dreck=(.10, .075, .055), **{**d, 'var': .26}),
        rot=lambda n: M.foto(n, 'ro_ziegelalt', 6.4, hell=.24, farbe=(1.72, 1., .60), kante=0, dreck=(.10, .07, .05), **{**d, 'var': .24}),
        dach=lambda n: M.foto(n, 'clay_roof_tiles_03', 2.6, hell=.19, farbe=(1.35, 1., .74), patina=.35, kante=0, dreck=(.07, .06, .045), **d),
        ziegelneu=lambda n: M.foto(n, 'ro_ziegel', 3.2, hell=.27, farbe=(1.48, 1., .66), kante=0, dreck=(.10, .08, .06), **{**d, 'var': .2}),
        wiese=lambda n: M.foto(n, 'withered_grass', 3., einfarbig=True, streu=True, hell=.13, farbe=(1.08, 1., .5), schmutz=.35, var=.16, streifen=0, kante=0, dreck=(.10, .08, .05), mehr=gruen),
        gitter=lambda n: M.foto(n, 'Metal046B', 1., einfarbig=True, hell=.05, schmutz=.1, streifen=0, kante=0, gitter=(3, .13, .02, .05)),
        oeff=lambda n: M.foto(n, 'ro_fenster', 6., schmutz=.15, var=.05, streifen=0, kante=0, bild=True))
    for n in namen.split():
        if n in neu:
            neu[n](n)
        else:
            ALT(M, n)


R8.stoffe = stoffe


def maerkte_form(B):
    """Mittelpunkt des Halbrunds bei 0, die Front blickt nach -y (Südwesten) auf das Trajansforum. Grundriss aus der Karte, Höhen und Öffnungen nach drei Fotos: unten die Exedra, seitlich gebrochene Ziegelmassen,
    dahinter gestaffelt am Hang Terrassen, der große Ziegelbau, das mittelalterliche Haus aus Tuff und die Torre delle Milizie"""
    N, st, r = B.N, B.st, B.r
    fl = 0 if st == 2 else 1

    def bild(P, u, z, b, h, art, v):
        f = OEFF[art]
        N.flaeche([P(u - b / 2, z, v), P(u + b / 2, z, v), P(u + b / 2, z + h, v), P(u - b / 2, z + h, v)], 'oeff', uv=[f(0, 0), f(1, 0), f(1, 1), f(0, 1)])

    def wand(a, b, z0, z1, mat, ls=(), krone=0., tief=.55):
        """Wand mit Öffnungen (u, Mitte z, Breite, Höhe, Art, Rahmen); krone: so stark (m) ist die Oberkante ausgebrochen"""
        P, L = B.lage(a, b), math.dist(a, b)
        ls = [q if len(q) > 5 else (*q, None) for q in ls]
        loch = [dict(u=u, z=z - h / 2, b=w, h=h - (w / 2 if art in ('bogen', 'tor') else 0), bogen='rund' if art in ('bogen', 'tor') else 'recht', fuell=None, gewaende=None, tief=tief, fein=4) for u, z, w, h, art, _ in ls if art != 'bifore'] if st == 0 else []
        # Öffnungen übereinander mit verschiedener Mitte zerschneiden sich in wand(): deshalb waagrechte Bänder, jedes mit eigenen Öffnungen
        hoch = lambda q: q['z'] + q['h'] + (q['b'] / 2 if q['bogen'] == 'rund' else 0)
        grenzen, stand = [z0], None
        for q in sorted(loch, key=lambda q: q['z']):
            if stand is not None and q['z'] > stand + .1:
                grenzen.append((stand + q['z']) / 2)
            stand = max(stand if stand is not None else -99., hoch(q))
        pl = B.M.plan((b[1] - a[1], a[0] - b[0], 0))
        for u_, o_ in zip(grenzen, grenzen[1:] + [z1]):
            N.wand(a, b, u_, o_, mat, [q for q in loch if u_ <= q['z'] < o_], tiefe=tief, laibung=mat, plan=pl)
        for u, z, w, h, art, rahmen in ls:
            if st == 2 and w * h < 6:
                continue
            bild(P, u, z - h / 2, w + .02, h + .02, art, -tief + .02 if st == 0 and art != 'bifore' else .03)
            if st == 0 and rahmen == 'stein':  # weißer Steinrahmen, vorn 6 cm
                for u0, u1, z0_, z1_ in ((-w / 2 - .24, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + .24, -h / 2, h / 2), (-w / 2 - .30, w / 2 + .30, h / 2, h / 2 + .28), (-w / 2 - .30, w / 2 + .30, -h / 2 - .20, -h / 2)):
                    B.kasten(a, b, u + u0, u + u1, z + z0_, z + z1_, 0, .06, 'kalk')
            elif st == 0 and rahmen == 'sturz':  # flacher Entlastungsbogen aus Ziegeln über der Öffnung
                k = [(u + (w / 2 + .35) * t, z + h / 2 + .18 + .34 * (1 - t * t)) for t in (-1, -.5, 0, .5, 1)]
                for (u0, z0_), (u1, z1_) in zip(k, k[1:]):
                    N.flaeche([P(u0, z0_, .03), P(u1, z1_, .03), P(u1, z1_ + .5, .03), P(u0, z0_ + .5, .03)], 'bogen')
        if krone and st < 2:
            n = max(2, round(L / (1.6 if st == 0 else 5.)))
            p, h = zacken(B, a, b, z1 + krone * .45, n, krone * .5)
            for i in range(1, n):  # einzelne tiefe Lücken und stehengebliebene Zacken
                h[i] += r.choice((0, 0, 0, .9, -.4)) * krone
            nx, ny = (b[1] - a[1]) / L * .5, (a[0] - b[0]) / L * .5
            mauer(B, [(x - nx, y - ny) for x, y in p], .96, [max(z1 + .05, q) for q in h], mat, z1 - .1, oben='guss')

    def masse(vorn, hinten, z1, mat, ls, dach=None, krone=0., z0=TIEF):
        """Baukörper: vorn = Punkte von links nach rechts mit Öffnungen je Abschnitt, hinten = Punkte von rechts nach links; dach: Firsthöhe über der Traufe oder None (offene Ruine)"""
        for i, (a, b) in enumerate(zip(vorn, vorn[1:])):
            wand(a, b, z0, z1, mat, ls[i] if i < len(ls) else (), krone)
        ring = [vorn[-1], *hinten, vorn[0]]
        for a, b in zip(ring, ring[1:]):
            wand(a, b, z0, z1, mat, (), krone if st == 0 else 0)
        alle = vorn + hinten
        c = (sum(p[0] for p in alle) / len(alle), sum(p[1] for p in alle) / len(alle))
        if dach is None:
            N.flaeche([(*p, z1) for p in alle], 'guss')
            return
        aus = [(c[0] + (x - c[0]) * (1 + .7 / math.dist((x, y), c)), c[1] + (y - c[1]) * (1 + .7 / math.dist((x, y), c))) for x, y in alle]
        for a, b in zip(aus, aus[1:] + aus[:1]):
            N.schraeg([(*a, z1 + .05), (*b, z1 + .05), (*c, z1 + dach)], 'dach')
            N.flaeche([(*a, z1 - .12), (*b, z1 - .12), (*b, z1 + .05), (*a, z1 + .05)], 'dach')
        N.flaeche([(*p, z1 - .12) for p in aus][::-1], 'dach')

    # ---- Exedra: elf Läden unten mit Travertinrahmen, darüber 26 Bogenfenster zwischen Ziegelpilastern
    n = (26, 13, 6)[st]
    q = [(28.4 * math.cos(math.pi * i / n), 28.4 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for i, (b, a) in enumerate(zip(q[1:], q)):  # innen liegt rechts, wenn man von b (links) nach a (rechts) geht
        L = math.dist(a, b)
        P = B.lage(b, a)
        unten = [(L / 2, 2., L * .58, 3.6, 'tor' if i % 4 else 'bogen')] if (st == 0 and i % 2 == 0) or st == 1 else []
        wand(b, a, TIEF, 5.6, 'rot', unten)
        if unten and st == 0:
            for u0, u1, z0, z1 in ((L * .21 - .28, L * .21, .1, 2.2), (L * .79, L * .79 + .28, .1, 2.2)):
                B.kasten(b, a, u0, u1, z0, z1, 0, .08, 'kalk', ohne='u')
            B.bogenring(P, L / 2, 3.8 - L * .29, L * .29, L * .29 + .30, 0, .08, 'kalk', n=6, innen=False)
        wand(b, a, 5.6, 11.7, 'rot', [(L / 2, 8.4, min(1.45, L * .5), 2.6, 'bogen')])
        fehlt = r.random() < .22  # ausgebrochene Gesimsstücke
        if st < 2 and not fehlt:
            B.profil([b, a], [(0, 5.35), (.28, 5.6), (.28, 5.8), (0, 5.85)], 'kalk', zu=False)
        if st == 0:
            B.kasten(b, a, -.26, .26, 6.0, 10.4, 0, .18, 'rot')
            B.kasten(b, a, -.32, .32, 10.1, 10.4, 0, .26, 'kalk')
            B.kasten(b, a, -.32, .32, 5.85, 6.1, 0, .24, 'kalk')
            if i % 2 and not fehlt:  # flache Ziegelgiebel, mal dreieckig, mal gebogen
                k = [(L * .08, 10.75), (L * .92, 10.75), (L / 2, 11.4)] if i % 4 == 1 else [(L * .08, 10.75), (L * .92, 10.75), (L * .75, 11.15), (L / 2, 11.32), (L * .25, 11.15)]
                N.flaeche([P(u, z, .16) for u, z in k], 'bogen')
                for (u0, z0), (u1, z1) in zip(k[1:], k[2:] + k[:1]):
                    N.flaeche([P(u0, z0, .16), P(u0, z0, 0), P(u1, z1, 0), P(u1, z1, .16)], 'bogen')
        if st < 2 and r.random() > .12:
            B.profil([b, a], [(0, 11.45), (.26, 11.6), (.28, 11.78), (0, 11.82)], 'rot', zu=False)
        # Brüstung der Terrasse, oben ausgebrochen
        h0, h1 = [12.35 + .55 * math.sin(k * 2.4) * math.sin(k * .7) * fl for k in (i, i + 1)]
        for f, vz in ((1., 1), (1.022, -1)):
            e = [(b[0] * f, b[1] * f, 11.7), (a[0] * f, a[1] * f, 11.7), (a[0] * f, a[1] * f, h0), (b[0] * f, b[1] * f, h1)]
            N.flaeche(e[::vz], 'rot')
        N.flaeche([(*b, h1), (*a, h0), (a[0] * 1.022, a[1] * 1.022, h0), (b[0] * 1.022, b[1] * 1.022, h1)], 'guss')
        c, d = (b[0] * 1.42, max(3., b[1] * 1.42)), (a[0] * 1.42, max(3., a[1] * 1.42))  # an den Enden hinter den Fronten der Flügel bleiben
        N.flaeche([(*b, 11.72), (*a, 11.72), (*d, 11.72), (*c, 11.72)], 'guss')
    # ---- linker Flügel: Saal mit Halbkuppel, vier hohe Läden, darüber drei große Fenster, oben ein flacher Segmentbogen quer über die ganze Front
    g3 = lambda u, z, b, h: (u, z, b, h, 'gitter', 'sturz')
    a, b = (-47., 1.8), (-28.4, .6)
    L, P = math.dist(a, b), B.lage(a, b)
    masse([a, b], [(-29.5, 13.), (-47., 15.)], 10.2, 'rot', [[(2.7, 1.8, 2.5, 3.8, 'gitter', 'sturz'), (7.0, 1.8, 2.5, 3.8, 'gitter', 'sturz'), (11.3, 1.8, 2.5, 3.8, 'gitter', 'sturz'), (15.6, 1.8, 2.3, 3.8, 'gitter', 'sturz'),
                                                              g3(4.4, 7.4, 2.7, 3.2), g3(9.2, 7.4, 2.7, 3.2), g3(14.0, 7.4, 2.7, 3.2)]])
    n = (18, 8, 4)[st]
    kr = [(L * k / n, 10.2 + 3.5 * (1 - (2 * k / n - 1) ** 2) + (r.uniform(-.16, .16) if 0 < k < n and st == 0 else 0)) for k in range(n + 1)]
    for (u0, z0), (u1, z1) in zip(kr, kr[1:]):
        N.flaeche([P(u0, 10.2, 0), P(u1, 10.2, 0), P(u1, z1, 0), P(u0, z0, 0)] if z0 > 10.21 else [P(u0, 10.2, 0), P(u1, 10.2, 0), P(u1, z1, 0)], 'rot')
        N.flaeche([P(u0, z0, 0), P(u1, z1, 0), P(u1, z1, -1.3), P(u0, z0, -1.3)], 'guss')
        N.flaeche([P(u1, 10.2, -1.3), P(u0, 10.2, -1.3), P(u0, z0, -1.3), P(u1, z1, -1.3)], 'rot')
        N.flaeche([P(u0, z0, -1.3), P(u1, z1, -1.3), P(u1, 10.2 + (z1 - 10.2) * .25, -9.), P(u0, 10.2 + (z0 - 10.2) * .25, -9.)], 'guss')  # Schale der Halbkuppel, nach hinten fallend
        if st == 0:                                               # Bogen aus hochkant gestellten Ziegeln, davor ein schmales Gesims
            N.flaeche([P(u0, max(9.75, z0 - 1.0), .05), P(u1, max(9.75, z1 - 1.0), .05), P(u1, z1 - .12, .05), P(u0, z0 - .12, .05)], 'bogen')
    if st < 2:
        B.profil([a, b], [(0, 4.55), (.24, 4.75), (.24, 4.95), (0, 5.0)], 'kalk', zu=False)
    for s in (-1, 1):                                             # Pfeiler an den Enden des Halbrunds, sonst sieht man die Schale von hinten
        N.quader(s * 28.65 - .45, -.12, TIEF, s * 28.65 + .45, 1.0, 12.6, 'rot', ohne='u')
    # ---- rechter Flügel: hohe Ziegelwand, eine hohe Öffnung und zwei breite, ein kleines weißes Fenster
    masse([(28.4, .6), (40.5, 1.1), (47.5, 1.3)], [(43.5, 11.5), (47., 17.), (36., 21.)], 11.9, 'rot', [[(2.2, 9.6, .75, 1.1, 'glas', 'stein'), g3(6.6, 5.2, 2.6, 3.), g3(10.6, 6.6, 2.7, 5.6)], [g3(3.2, 5.1, 2.7, 3.)]], krone=1.3)
    masse([(30.5, 9.5), (43., 11.8)], [(47., 17.), (41., 30.), (33.5, 20.)], 20.6, 'ziegel', [[(1.2, 14.6, .9, 2.6, 'glas', 'stein'), (5.2, 16.6, .5, .7, 'gitter'), (9.2, 17.4, .5, .7, 'gitter')]], krone=1.2)
    # Bogenruine rechts außen: eine Wand mit großem Bogen, sonst Stümpfe
    a, b = (43.5, 11.9), (52.5, 7.)
    P = B.lage(a, b)
    L = math.dist(a, b)
    for s in (0, 1):
        x, y = (a, b) if not s else (P(L, 0, -1.6)[:2], P(0, 0, -1.6)[:2])
        N.wand(x, y, TIEF, 17.8, 'ziegel', [dict(u=4. if not s else L - 4., z=12., b=2.9, h=2.6, bogen='rund', fuell=None, tief=1.6 if not s else .01, gewaende=None, fein=(6, 4, 2)[st])], laibung='ziegel')
    for x, s in ((0, 1), (L, -1)):
        N.flaeche([P(x, TIEF, 0), P(x, TIEF, -1.6), P(x, 17.8, -1.6), P(x, 17.8, 0)][::-s], 'ziegel')
    p, h = zacken(B, P(0, 0, -.8)[:2], P(L, 0, -.8)[:2], 19.2, (8, 4, 2)[st], .8 * fl, 17.9)
    mauer(B, p, 1.6, h, 'ziegel', 17.7, oben='guss')
    p, h = zacken(B, (52.5, 7.4), (68., 18.), 14., (9, 4, 2)[st], 1.3 * fl, 9.5)
    mauer(B, p, 2.2, h, 'ziegel', oben='guss')
    # ---- linke Terrassen am Hang
    w3 = lambda u, z, b=1.4, h=1.9: (u, z, b, h, 'glas', 'stein')
    masse([(-53., 20.), (-41., 23.5), (-28., 28.5), (-19.5, 27.6)], [(-19.5, 40.), (-52., 40.)], 17.6, 'ziegel', [[w3(3., 15.), w3(7., 15.), w3(10.5, 15.)], [w3(2.2, 15.), w3(5.6, 15.), w3(9., 15.), (12., 13.6, 1.2, 1.6, 'gitter')], [(2.4, 15., 1.3, 2., 'gitter'), (6., 14.6, 1., 1.5, 'gitter')]], krone=1.)
    masse([(-51., 31.), (-34., 35.), (-31.5, 34.2)], [(-30., 50.), (-54., 50.)], 23., 'ziegel', [[(3. + 3.6 * i, 20.9, 1.2, 1.1, 'gitter') for i in range(5)], []], krone=.7)
    masse([(-31.5, 33.5), (-18.5, 31.)], [(-18.5, 48.), (-31.5, 48.)], 24.6, 'ziegel', [[(3.4, 20.6, 2., 3.4, 'tor'), (7.2, 20.6, 2.2, 3.6, 'tor'), (10.8, 20.4, 1.4, 2.2, 'bogen')]], krone=1.3)
    masse([(-56., 47.), (-18., 41.)], [(-22., 62.), (-45., 80.), (-60., 60.)], 25.6, 'ziegel', [[(4. + 4.2 * i, 24., .9, .9, 'gitter') for i in range(8)]], krone=.5)
    # ---- der große Ziegelbau in der Mitte
    f = lambda u, z, b=1.35, h=2.3: (u, z, b, h, 'glas')
    masse([(-18.5, 28.6), (-9.7, 32.8), (9.7, 33.5)], [(12., 57.), (-12., 55.), (-19., 52.)], 29.3, 'ziegel',
          [[(2.6, 25.4, 1.3, 2.1, 'bogen'), (6.4, 25.6, 1.3, 2.1, 'bogen'), (2.6, 28., .7, .8, 'gitter'), (6.4, 28., .7, .8, 'gitter'), (1.4, 20.9, 1.2, 2.1, 'bogen'), (3.5, 20.9, 1.2, 2.1, 'bogen'), (6.6, 20.9, 1.9, 2.2, 'glas', 'stein')],
           [f(4.1, 25.8, 1.55, 2.6), f(9.9, 26.9), f(12.6, 26.9), f(15.2, 26.8), (18., 26.6, 1.1, 2.1, 'bogen'), f(4.1, 20.5, 1.55, 2.4), f(9.9, 20.4), f(12.6, 20.4), f(15.2, 20.3), (18., 20.1, 1.4, 2.3, 'glas', 'stein'), (12.6, 23.7, .9, .9, 'gitter'), (18., 23.6, 1., 1., 'gitter'),
            f(4.1, 15.8, 1.5, 2.1), f(9.9, 15.8, 1.4, 2.2), f(12.6, 15.7, 1.3, 2.1), f(15.2, 15.7, 1.3, 2.1), (18., 15.9, .5, 1.8, 'gitter')]], dach=2.6)
    # vorspringende Terrassenmauer links davor
    masse([(-19.5, 27.4), (-13.5, 29.7), (-8.6, 31.9)], [(-9.5, 33.5), (-19., 29.5)], 19.4, 'ziegel', [[], [(2.4, 16.4, 1.4, 2.2, 'glas')]], krone=.7)
    # ---- mittelalterliches Haus aus Tuff, rechts daran zwei niedrigere Teile
    seg = lambda u, z=16.2: (u, z, 1.5, 2.3, 'bogen')
    masse([(9.7, 33.5), (19.4, 29.6)], [(23., 45.), (12., 50.)], 29.4, 'tuff', [[(2.8, 27., 1.3, 2.3, 'bifore'), (7.4, 27., 1.3, 2.3, 'bifore'), (2.9, 23.2, .9, 1.2, 'glas'), (7.8, 23.4, .85, 1.1, 'glas'), (3., 19.4, .95, 1.8, 'glas'), (6.2, 19.5, .95, 1.8, 'glas'), seg(2.6), seg(7.3), (5., 25., .3, .3, 'gitter')]], dach=2.)
    masse([(19.4, 29.6), (24.5, 26.6)], [(28., 38.), (22., 42.)], 26.8, 'tuff', [[(2.5, 23.6, .85, 1.1, 'glas'), (1.6, 20., .9, 1.2, 'gitter'), seg(2.7), (4.4, 25.6, .7, .7, 'gitter')]], dach=1.4)
    masse([(24.5, 26.6), (30.5, 21.9), (35., 17.6)], [(43., 27.), (31., 40.)], 25.6, 'tuff', [[(1.5, 24., .8, 1.2, 'bogen'), (5.4, 24., .8, 1.2, 'bogen'), (3.4, 20.6, .9, 1.1, 'glas'), seg(2.4), (5.6, 16.2, 1.8, 2.9, 'tor')], [(3., 22.6, .8, 1.1, 'glas'), (2.2, 16.2, 1.9, 3., 'tor')]], dach=2.3)
    # ---- Torre delle Milizie auf dem Hang: breiter geböschter Fuß, Stufe, schlanker Schaft mit Lisenen, Zinnenkranz
    cx, cy = -4., 94.5
    def vier(h):
        return [(cx + x * h, cy + y * h) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fuss_, unten, oben = vier(7.7), vier(7.0), vier(5.75)
    for k in range(4):
        a, b, c, d = fuss_[k], fuss_[(k + 1) % 4], unten[(k + 1) % 4], unten[k]
        N.flaeche([(*a, TIEF), (*b, TIEF), (*b, 24.), (*a, 24.)], 'ziegel')
        N.flaeche([(*a, 24.), (*b, 24.), (*c, 27.), (*d, 27.)], 'ziegel')
        wand(d, c, 27., 52., 'ziegel', [(8.6, 40.6, 1., 2.3, 'glas', 'stein'), (6.6, 46., .5, 1.1, 'gitter'), (3.4, 35., .6, 1.2, 'gitter')] if k in (0, 3) else [(7., 41., .9, 1.8, 'gitter')])
        a, b = unten[k], unten[(k + 1) % 4]
        if st < 2:
            for i in range(18 if st == 0 else 0):  # Bogenfries aus kleinen Konsolen unter der Stufe
                u = 14. * (i + .5) / 18
                B.kasten(a, b, u - .16, u + .16, 50.5, 51.3, 0, .22, 'ziegel')
            B.kasten(a, b, -.2, 14.2, 51.3, 52., 0, .25, 'ziegel')
        a, b = oben[k], oben[(k + 1) % 4]
        L = math.dist(a, b)
        wand(a, b, 52., 64.6, 'ziegel', [(L * .5, 58.4, .5, 1.3, 'gitter')] if k % 2 else [])
        if st < 2:
            for u, w in ((.75, 1.5), (L * .36, 1.1), (L * .64, 1.1), (L - .75, 1.5)):
                B.kasten(a, b, u - w / 2, u + w / 2, 52., 63.9 if st else 63.2 + r.uniform(0, 1.2), 0, .42, 'ziegel')
            for i, (u, w) in enumerate(((.7, 1.4), (L * .30, 1.2), (L * .52, 1.0), (L * .74, 1.2), (L - .7, 1.4))):  # Zinnen, verschieden hoch gebrochen
                h = r.uniform(.5, 1.6) + (1.5 if i in (0, 4) and r.random() < .6 else 0)
                B.kasten(a, b, u - w / 2, u + w / 2, 64.6, 64.6 + h, -.95, .42 if i in (0, 4) else 0, 'ziegel')
                p = B.lage(a, b)
                N.flaeche([p(u + w / 2, 64.6, -.95), p(u - w / 2, 64.6, -.95), p(u - w / 2, 64.6 + h, -.95), p(u + w / 2, 64.6 + h, -.95)], 'ziegel')
    deckel(N, unten, 52., 'guss')
    deckel(N, oben, 64.6, 'guss')


OEFF = {'glas': (2, 2, 216, 336), 'gitter': (226, 2, 216, 336), 'bogen': (450, 2, 276, 336), 'tor': (734, 2, 288, 336), 'bifore': (1, 345, 238, 418)}
OEFF = {k: feld(*v) for k, v in OEFF.items()}


def maerkte(lib, aus):
    w = welt(41.895656, 12.486118, 48.)
    lon, lat = w(10.6, -37.)
    baue('trajan-s-market', 'Mercati di Traiano', 'Q478642', lat, lon, 48., lib, aus, 'ziegel rot bogen kalk guss tuff dach oeff', maerkte_form,
         [(-48, 1), (-28.4, 0)] + [(28.4 * math.cos(math.pi * (1 - i / 10)), 28.4 * math.sin(math.pi * (1 - i / 10))) for i in range(1, 10)] + [(28.4, 0), (48, 1), (69, 18), (43, 32), (23, 57), (-12, 56), (-41, 79), (-61, 60), (-54, 20)], sicht=2200., atlas=(2048, 1024, 256), gross=3.)
    # eigene Grundfläche des Turms steckt in grund nicht, er steht frei dahinter


def venusroma_form(B):
    """y nach Westnordwest (113 + 180 Grad), -y blickt aufs Kolosseum. Merkmale: Apsis mit Rautengitter aus Stuck, die Ziegelwand darüber links hoch und nach rechts abgebrochen, geflickte Granitsäulen verschieden hoch"""
    N, st, r = B.N, B.st, B.r
    fl = 0 if st == 2 else 1
    n = (12, 7, 4)[st]
    A = lambda i, rr, z: (rr * math.cos(math.pi * i / n), rr * math.sin(math.pi * i / n), z)
    ri, ra, zs, zt = 9.6, 12.2, 11.5, 21.4
    for i in range(n):
        N.flaeche([A(i, ri, TIEF), A(i, ri, zs), A(i + 1, ri, zs), A(i + 1, ri, TIEF)], 'ziegel')
        N.flaeche([A(i + 1, ra, TIEF), A(i + 1, ra, zt), A(i, ra, zt), A(i, ra, TIEF)], 'ziegel')
        N.flaeche([A(i, ra, zt), A(i + 1, ra, zt), (0, 0, zt + .4)], 'guss')
    k = (6, 3, 2)[st]
    def K(i, j, t=0.):
        b = math.pi / 2 * j / k
        return ((ri + t) * math.cos(b) * math.cos(math.pi * i / n), (ri + t) * math.cos(b) * math.sin(math.pi * i / n), zs + (ri + t) * math.sin(b))
    for i in range(n):
        for j in range(k):
            q = [K(i, j), K(i, j + 1), K(i + 1, j + 1), K(i + 1, j)] if j < k - 1 else [K(i, j), K(0, k), K(i + 1, j)]
            if st or j == k - 1:
                N.flaeche(q, 'kalk')
                continue
            m = [(i + .5, j), (i, j + .5), (i + .5, j + 1), (i + 1, j + .5)]  # Raute, 45 cm vertieft; heller Stuck als Gitter, dunkler Guss im Feld
            e = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            g = lambda p, f=.72: (i + .5 + (p[0] - i - .5) * f, j + .5 + (p[1] - j - .5) * f)
            weg = r.random() < .14  # hier ist das Feld samt Gitter herausgefallen
            for a in range(4):
                N.flaeche([K(*e[a]), K(*m[(a + 1) % 4]), K(*m[a])], 'guss' if weg else 'ziegel')
                p0, p1 = m[a], m[(a + 1) % 4]
                N.flaeche([K(*p0), K(*p1), K(*g(p1), .10), K(*g(p0), .10)], 'guss' if weg else 'kalk')
                N.flaeche([K(*g(p0), .10), K(*g(p1), .10), K(*g(p1, .64), .45), K(*g(p0, .64), .45)], 'guss')
            N.flaeche([K(*g(p, .64), .45) for p in m], 'guss')
    N.wand((-ra, 0), (ra, 0), TIEF, zt, 'ziegel', [dict(u=ra, z=0, b=2 * ri - .3, h=zs, bogen='rund', fuell=None, gewaende=None, tief=.01, fein=2 * k)], tiefe=.01, plan=B.M.plan((0, -1, 0)), fein=2 * k)
    # Krone der Apsiswand: links hoch, rechts abgebrochen, mit Lücken
    p, h = zacken(B, (ra - .9, .95), (-ra + .9, .95), 22.2, (9, 4, 2)[st], .55 * fl, 26.4)
    for i in range(1, len(h) - 1):
        h[i] += r.choice((0, 0, -1.3, .6)) * fl
    mauer(B, p, 1.9, h, 'ziegel', zt - .15, oben='guss')
    for s in (-1, 1):  # Längswände der Cella: links (Süden) hoch, rechts nach vorn abgebrochen
        L = 26.
        p, h = zacken(B, (s * 11.4, -.05), (s * 11.4, -L), 23.5 if s < 0 else 15.5, (10, 5, 2)[st], .8 * fl, 13. if s < 0 else 2.6)
        for i in range(2, len(h)):
            h[i] += r.choice((0, 0, -1.6, .7)) * fl
        mauer(B, p, 2.4, h, 'ziegel', oben='guss')
        if st < 2:  # Nischen mit Stuckrahmen an der Innenseite
            a, b = ((-10.2, -1.), (-10.2, -L)) if s < 0 else ((10.2, -14.), (10.2, -1.))
            for i in range(4 if s < 0 else 2):
                u = 3.4 + 6. * i
                B.kasten(a, b, u - 1.45, u + 1.45, 5.9, 6.4, 0, .30, 'kalk')
                for v in (-1.3, 1.3):
                    B.kasten(a, b, u + v - .16, u + v + .16, 1.1, 5.9, 0, .22, 'kalk')
                B.kasten(a, b, u - 1.1, u + 1.1, 1.3, 5.7, 0, .03, 'guss', ohne='u')
        if st == 0:
            for i in range(3):
                saeule(B, s * 8.9, -4. - 5. * i, 0, 5.8, .36, 'rosa', gekehlt=False, kap=i == 0)
    # Säulen der Umfassung: im Süden dicht, im Norden Stümpfe; jede anders hoch, die geflickten mit Ziegelring und hellem Stück
    for x, y0, m, voll in ((-40., -38., 12, 1), (-34.5, -38., 6, 1), (37., -34., 7, 0)):
        for i in range(m):
            y = y0 + 5.2 * i
            if (i * 7 + int(x)) % 5 == 0:
                fuss(B, x, y, 0, .6, 'marmor', zu=True)
                continue
            kap = bool(voll and i % 4 == 1)
            z1 = 11.4 if kap else r.uniform(7.5, 10.8) if voll else r.uniform(3.5, 7.5)
            saeule(B, x, y, 0, z1, .6, 'granit', gekehlt=False, kap=kap, bruch=0 if kap else .7)
            if st < 2 and i % 2 == 0:
                u = r.uniform(.28, .5) * z1
                for z, dz, mat in ((u, r.uniform(.5, 1.3), 'ziegel'), (u + 2.1, .35, 'marmor')):
                    ring(N, x, y, z, z + dz, .615, mat, (18, 10)[st])
    if st < 2:
        truemmer(B, -30, -36, 30, -28, 16, gross=1.4)
    p, h = zacken(B, (-46., -46.), (44., -46.), 1.1, (14, 6, 2)[st], .25 * fl)
    mauer(B, p, 2., h, 'kalk', -9.)


def ring(N, x, y, z0, z1, rr, mat, n):
    """Band um eine Säule, knapp vor dem Schaft; oben und unten geschlossen genug (1,5 cm Überstand)"""
    q = [(x + rr * math.cos(2 * math.pi * i / n), y + rr * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for a, b in zip(q, q[1:] + q[:1]):
        N.flaeche([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mat)


def venusroma(lib, aus):
    baue('temple-of-venus-and-roma', 'Tempio di Venere e Roma', 'Q430792', 41.890802, 12.489797, -67., lib, aus, 'ziegel guss granit rosa marmor kalk', venusroma_form, rechteck(-13, -27, 13, 13), [rechteck(-46, -47, 44, 14)], sicht=1800., atlas=(2048, 1024, 256), gross=3.)


# ---------- Die ausgegrabenen Kaiserforen ----------
DATEN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mark_rom_ost_daten.json')))


def innen(p, q):
    an = False
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        if (ay > p[1]) != (by > p[1]) and p[0] < (bx - ax) * (p[1] - ay) / (by - ay) + ax:
            an = not an
    return an


def beschnitten(q, x0, y0, x1, y1):
    """Vieleck q auf ein Rechteck beschnitten"""
    for i, v, s in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        aus = []
        for a, b in zip(q, q[1:] + q[:1]):
            da, db = (a[i] - v) * s, (b[i] - v) * s
            if da >= 0:
                aus.append(a)
            if da * db < 0:
                t = da / (da - db)
                aus.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        q = aus
        if len(q) < 3:
            return []
    return q


def randweite(p, q):
    d = 1e9
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        ex, ey = bx - ax, by - ay
        t = max(0., min(1., ((p[0] - ax) * ex + (p[1] - ay) * ey) / (ex * ex + ey * ey or 1)))
        d = min(d, math.hypot(p[0] - ax - ex * t, p[1] - ay - ey * t))
    return d


def grube(name, frei=(), stehend=None, platten=(), hoch=(.25, 1.3), bloecke=26, laeden=False):
    """frei: Rechtecke (Kaiserforen-Achsen), in denen ein anderes Modell steht; stehend(x, y): Höhe einer Säule, 0 = Stumpf; platten: gepflasterte Rechtecke; laeden: Bogennischen in der Stützmauer"""
    T = DATEN['teile'][name]
    mx, my = T['mitte']
    ring = [tuple(p) for p in T['rand']]
    eck = [(x, y) for x, y, _ in ring]
    zu = lambda x, y, r=0.: any(a - r - mx < x < c + r - mx and b - r - my < y < d + r - my for a, b, c, d in frei)

    def form(B):
        N, st, r = B.N, B.st, B.r
        welle = lambda x, y: (.32 * math.sin(x * .19 + 1.3 * math.sin(y * .11)) + .26 * math.sin(y * .23 + 1.7 * math.sin(x * .07 + 2))) * min(1., randweite((x, y), eck) / 5.) * (0 if zu(x, y, 2.) else 1) if st < 2 else 0.
        # Boden
        w = (4., 8., 24.)[st]
        x0, x1, y0, y1 = min(p[0] for p in eck), max(p[0] for p in eck), min(p[1] for p in eck), max(p[1] for p in eck)
        pl = B.M.plan((0, 0, 1))
        for i in range(math.ceil((x1 - x0) / w)):
            for j in range(math.ceil((y1 - y0) / w)):
                q = beschnitten(eck, x0 + i * w, y0 + j * w, x0 + (i + 1) * w, y0 + (j + 1) * w)
                if len(q) > 2:
                    N.flaeche([N.punkt((x, y, welle(x, y))) for x, y in q], 'wiese', plan=pl)
        # Stützmauer: Ziegel, oben Travertin mit Eisengeländer. Der Umriss läuft gegen den Uhrzeigersinn, innen liegt links
        R = ring if st < 2 else ring[::2]
        L = 0.
        for k, ((ax, ay, ah), (bx, by, bh)) in enumerate(zip(R, R[1:] + R[:1])):
            l = math.dist((ax, ay), (bx, by))
            nx, ny = (by - ay) / l, -(bx - ax) / l  # nach außen
            ah, bh = ah + .06, bh + .06
            Q = lambda t, z, v: (ax + (bx - ax) * t + nx * v, ay + (by - ay) * t + ny * v, z + (ah + (bh - ah) * t if z >= -.01 else 0))
            u = lambda z: (z, z)
            N.flaeche([(bx, by, -1.6), (ax, ay, -1.6), (ax, ay, ah), (bx, by, bh)], 'ziegelneu', uv=[((L + l) / 3.2, -.5), (L / 3.2, -.5), (L / 3.2, ah / 3.2), ((L + l) / 3.2, bh / 3.2)])
            if laeden and st < 2 and k % 2 == 0 and min(ah, bh) > 4.6:  # flache Bogennische
                P = B.lage((bx, by), (ax, ay))
                N.flaeche([P(l / 2 + dx, z, .03) for dx, z in ((-1.35, .1), (1.35, .1), (1.35, 2.7), (.95, 3.5), (0, 3.9), (-.95, 3.5), (-1.35, 2.7))], 'guss')
            if st < 2:  # Brüstung 34 cm stark, 45 cm hoch, innen 10 cm Überstand
                i0, a0 = -.10, .36
                N.flaeche([Q(1, .0, i0), Q(0, .0, i0), Q(0, .45, i0), Q(1, .45, i0)], 'kalk')
                N.flaeche([Q(0, .45, i0), Q(0, .45, a0), Q(1, .45, a0), Q(1, .45, i0)], 'kalk')
                N.flaeche([Q(0, .0, a0), Q(1, .0, a0), Q(1, .45, a0), Q(0, .45, a0)], 'kalk')
                z0 = -.9
                N.flaeche([(ax + nx * a0, ay + ny * a0, ah + z0), (bx + nx * a0, by + ny * a0, bh + z0), (bx + nx * a0, by + ny * a0, bh), (ax + nx * a0, ay + ny * a0, ah)], 'kalk')
                N.flaeche([Q(1, .0, i0), Q(1, .0, 0), Q(0, .0, 0), Q(0, .0, i0)][::-1], 'kalk')
                N.flaeche([Q(0, .45, .13), Q(1, .45, .13), Q(1, 1.25, .13), Q(0, 1.25, .13)], 'gitter', uv=[(L, 0), (L + l, 0), (L + l, 1), (L, 1)])
            else:
                N.flaeche([(bx, by, bh), (ax, ay, ah), (ax, ay, ah + .5), (bx, by, bh + .5)], 'kalk')
                N.flaeche([(ax, ay, ah - .8), (bx, by, bh - .8), (bx, by, bh + .5), (ax, ay, ah + .5)], 'kalk')
            L += l
        # Pflasterreste
        for a, b, c, d in platten:
            if st < 2:
                n, m = max(1, round((c - a) / 3)), max(1, round((d - b) / 3))
                for i in range(n):
                    for j in range(m):
                        if r.random() < .8:
                            e = [(a - mx + (c - a) * (i + p) / n, b - my + (d - b) * (j + q) / m) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))]
                            N.flaeche([(x, y, welle(x, y) + .07) for x, y in e], 'kalk')
        # Mauerzüge der Karte, jeder anders hoch
        for l in T['mauern']:
            if any(zu(x, y) for x, y in l) or st == 2 and len(l) < 4:
                continue
            h0, mat = r.uniform(*hoch) * (1.5 if r.random() < .2 else 1.), 'guss' if r.random() < .3 else 'ziegel'
            p = [l[0]]
            for a, b in zip(l, l[1:]):
                n = max(1, round(math.dist(a, b) / (3., 9., 99.)[st]))
                p += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
            if st == 1:
                p = [p[0]] + [q for q in p[1:-1:2]] + [p[-1]]
            if math.dist(p[0], p[-1]) < .01 and len(p) == 2:
                continue
            p = [q for i, q in enumerate(p) if i == 0 or math.dist(q, p[i - 1]) > .05]
            if len(p) > 1:
                mauer(B, p, r.uniform(.55, .95), [max(.12, h0 * r.uniform(.55, 1.25)) + .1 for _ in p], mat, -1., oben='guss')
        # Säulen, Pfeiler und Mauerblöcke der Karte
        for x, y, b, t in T['koerper']:
            if zu(x, y) or max(b, t) > 12:
                continue
            if max(b, t) < 1.6:
                h = stehend(x + mx, y + my) if stehend else 0
                if st == 2 and h < 2:
                    continue
                if h:
                    saeule(B, x, y, .1, h * r.uniform(.8, 1.05), .42, 'granit', gekehlt=False, kap=r.random() < .12, bruch=.4)
                else:
                    fuss(B, x, y, 0, .5, 'marmor', zu=True) if r.random() < .5 else saeule(B, x, y, 0, r.uniform(1., 2.4), .4, 'granit', gekehlt=False, kap=False, bruch=.3)
            elif st < 2:
                h = r.uniform(.8, 2.2)
                n = 5 if st == 0 else 3
                p = [(x + b / 2 * math.copysign(abs(math.cos(a)) ** .5, math.cos(a)) * .95, y + t / 2 * math.copysign(abs(math.sin(a)) ** .5, math.sin(a)) * .95) for a in (2 * math.pi * i / (2 * n) for i in range(2 * n))]
                hh = [h * r.uniform(.6, 1.2) for _ in p]
                for i in range(2 * n):
                    j = (i + 1) % (2 * n)
                    N.flaeche([(*p[i], -1.), (*p[j], -1.), (*p[j], hh[j]), (*p[i], hh[i])], 'ziegel')
                    N.flaeche([(*p[i], hh[i]), (*p[j], hh[j]), (x, y, h * 1.05)], 'guss')
        # lose Blöcke und Trommeln
        n = bloecke if st == 0 else bloecke // 3 if st == 1 else 0
        while n:
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if innen((x, y), eck) and randweite((x, y), eck) > 2 and not zu(x, y, 1.):
                g = r.uniform(.7, 1.5)
                (R8.trommel(B, x, y, welle(x, y), .42 * g, 1.6 * g, r.uniform(0, 180), 'marmor') if r.random() < .3 else R8.brocken(B, x, y, welle(x, y), 1.2 * g, .8 * g, .6 * g, r.uniform(0, 180), 'marmor'))
                n -= 1
    return form


def grabe(kennung, name, wikidata, teil, lib, aus, eben=None, saat=5, **kw):
    """Wie baue(), dazu Loch im Gelände und eigener Boden"""
    T = DATEN['teile'][teil]
    M = R8.MalS(kennung, lib, aus, name=name, gross=3., atlas=(2048, 1024, 256))
    stoffe(M, 'wiese ziegelneu ziegel kalk guss marmor granit gitter')
    M.winkel = 50.
    f = grube(teil, **kw)
    for st in (0, 1, 2):
        B = R8.Teile(M, '%s%d' % (teil, st), st, saat=saat)
        f(B)
        M.stufe(st, B.N, kaefig=(.2, .5, 1.)[st])
    M.fertig(T['lat'], T['lon'], DATEN['nord'], wikidata=wikidata, name_lokal=name, sicht=900., hoehe=T['hoehe'], loch=T['loch'], grund=T['loch'], eigen=[T['loch']], **({'eben': eben} if eben else {}))


def traian(lib, aus):
    grabe('foro-di-traiano', 'Foro di Traiano', 'Q500326', 'traian', lib, aus, frei=[(8, 146, 66, 209), (38, 208, 52, 222)], bloecke=14)


def via(lib, aus):
    grabe('foro-di-traiano-piazza', 'Foro di Traiano, Piazza', 'Q500326', 'via', lib, aus, eben=DATEN['eben'], platten=[(-4, 98, 20, 119), (22, 84, 34, 112), (-16, -40, -6, -20)], bloecke=40, laeden=True)


def augustus(lib, aus):
    grabe('foro-di-augusto-grabung', 'Foro di Augusto e di Nerva', 'Q1070024', 'augustus', lib, aus, frei=[(16, -100, 84, -14)], stehend=lambda x, y: 0, platten=[(26, -10, 60, 24), (-4, -112, 16, -100), (52, 60, 76, 116)], bloecke=34)


def caesar(lib, aus):
    grabe('foro-di-cesare', 'Foro di Cesare', 'Q1072158', 'caesar', lib, aus, frei=[(-88, 46, -54, 85)], stehend=lambda x, y: 5.2 if x < -94 else 0, platten=[(-96, 6, -74, 44), (-92, 86, -64, 98)], bloecke=34, laeden=True)


def pace(lib, aus):
    grabe('foro-della-pace', 'Foro della Pace', 'Q1128560', 'pace', lib, aus, stehend=lambda x, y: 6.4, platten=[(-84, -166, -66, -142)], bloecke=26, laeden=True)


def maxentius(lib, aus):
    R8.maxentius(lib, aus)


def altare(lib, aus):
    """Vittoriano aus mark_rom9. Die Seitenbauten, an denen die Strecke 200 m weit entlangläuft, bekommen gefügte Marmorquader, Gurtgesimse und flache Pfeiler statt einer glatten Wand"""
    import mark_rom9 as R9
    alt, vorher = R9.MalS, R9.vorbauten

    class Quader(alt):
        def foto(self, name, *a, **k):
            if name == 'marmor':
                super().foto('quader', 'sandstone_blocks_08', 5.6, einfarbig=True, hell=.76, farbe=(1.04, 1., .92), nk=1., schmutz=.55, var=.12, streifen=.6, kante=0, dreck=(.26, .225, .18))
            return super().foto(name, *a, **k)

    def vorbauten(B, rel):
        N = B.N
        n = len(N.f)
        vorher(B, rel)
        for i in range(n, len(N.f)):
            idx, mat, *rest = N.f[i]
            q = [N.v[k] for k in idx]
            hoch, lang = max(p[2] for p in q) - min(p[2] for p in q), max(math.dist(p[:2], q[0][:2]) for p in q)
            if mat == 'marmor' and hoch > 12 and lang > 6:
                N.f[i] = (idx, 'quader', *rest)
        if B.st < 2:
            for a, b in (((-65., 60.), (-65., -16.)),) + ((((65., -16.), (65., 60.)),) if B.st == 0 else ()):
                for z0, z1, v in ((9.4, 10.3, .45), (18.5, 19.3, .35)):
                    B.kasten(a, b, 0, 76., z0, z1, 0, v, 'marmor')
                for k in range(8) if a[0] < 0 else ():
                    B.kasten(a, b, 8.4 + 8.2 * k, 9.8 + 8.2 * k, 10.3, 18.5, 0, .28, 'quader', ohne='uo')
                for k in range(9) if a[0] < 0 and B.st == 0 else ():
                    for z0, z1 in ((4., 8.), (12., 17.)):  # seitliche Rahmen, das Vorbild hat nur den Sturz
                        for u in (3.62 + 8.2 * k, 5.9 + 8.2 * k):
                            B.kasten(a, b, u, u + .48, z0 - .3, z1, 0, .2, 'marmor', ohne='uo')

    def treppe(B, a, b, z, stufen, tief, mat, wange=0.):
        """Freitreppe wie in mark_rom8, aber alle Stufen werden als eine geneigte Fläche beleuchtet und gebacken: einzeln waren sie im Atlas nur Punkte breit und wurden fast schwarz"""
        mat = 'wand' if mat == 'marmor' else mat  # begangener Marmor: in der Sonne sonst reinweiß
        P, L, N = B.lage(a, b), math.dist(a, b), B.N
        n = (stufen, 14, 1)[B.st]
        c, d = P(0, 0, 0), P(0, 0, 1)
        l = math.hypot(z, tief)
        norm = tuple((q - o) * z / l for o, q in zip(c[:2], d[:2])) + (tief / l,)
        pl = B.M.plan(norm)
        for i in range(n):
            z1, z0, v = z * (n - i) / n, z * (n - i - 1) / n, tief * i / n
            if n == 1:
                N.flaeche([P(0, 0, tief), P(L, 0, tief), P(L, z, 0), P(0, z, 0)], mat, plan=pl)
                break
            v1 = v + tief / n
            N.flaeche([P(0, z0, v1), P(L, z0, v1), P(L, z1, v1), P(0, z1, v1)], mat, plan=pl, norm=norm)
            N.flaeche([P(0, z1, v1), P(L, z1, v1), P(L, z1, v), P(0, z1, v)], mat, plan=pl, norm=norm)
        for u, s in ((0, 1), (L, -1)):
            N.flaeche([P(u, TIEF, tief), P(u, 0, tief), P(u, z, 0), P(u, TIEF, 0)][::s], mat)

    treppe_alt = R9.treppe
    R9.MalS, R9.vorbauten, R9.treppe = Quader, vorbauten, treppe
    try:
        R9.altare(lib, aus)
    finally:
        R9.MalS, R9.vorbauten, R9.treppe = alt, vorher, treppe_alt


# ---------- Santa Maria in Aracoeli: der große Ziegelbau auf dem Kapitol hinter dem Vittoriano; von der Straße sieht man Chor und Langseite ----------
def aracoeli_form(B):
    """y zum Chor (Osten, zur Via dei Fori Imperiali), -y Fassade; Mittelschiff 17 m breit, Seitenschiffe mit Kapellen verschieden tief"""
    N, st = B.N, B.st
    tief = -24.

    def dach(a, b, c, d, dick=.35):  # a, b Traufe, c, d First; Untersicht und Stirn dazu
        N.schraeg([a, b, c, d], 'dach')
        N.flaeche([(*q[:2], q[2] - dick) for q in (d, c, b, a)], 'ziegelneu')
        for p, q in ((a, b), (b, c), (d, a)):
            N.flaeche([(*p[:2], p[2] - dick), (*q[:2], q[2] - dick), q, p], 'dach')

    def wand(a, b, z0, z1, fen=(), sims=True):
        L, P = math.dist(a, b), B.lage(a, b)
        N.flaeche([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], 'ziegelneu')
        for u, z, br, h in fen if st < 2 else ():
            o = [(-br / 2, 0), (br / 2, 0), (br / 2, h - br / 2)] + [(br / 2 * math.cos(t), h - br / 2 + br / 2 * math.sin(t)) for t in (math.pi / 4, math.pi / 2, 3 * math.pi / 4)] + [(-br / 2, h - br / 2)]
            N.flaeche([P(u + dx * 1.35, z + (dz - .15) * 1.06, .04) for dx, dz in o], 'kalk')
            N.flaeche([P(u + dx, z + dz, .07) for dx, dz in o], 'dunkel')
        if sims and st < 2:
            B.kasten(a, b, 0, L, z1 - .7, z1 - .1, 0, .3, 'ziegelneu', ohne='o' if st else '')
    # Mittelschiff und Chor (Querhaus) unter einem First
    for y0, y1, xx, z1, zf in ((-35., 22.5, 8.6, 20., 24.6), (22.5, 35., 8.6, 18.6, 23.)):
        n = 7 if y1 - y0 > 20 else 1
        fen = [((y1 - y0) * (i + .5) / n, 15.2 if n > 1 else 8., 1.5, 3.2 if n > 1 else 6.) for i in range(n)]
        wand((xx, y0), (xx, y1), tief, z1, fen)
        wand((-xx, y1), (-xx, y0), tief, z1, fen)
        for y, d in ((y0, -1), (y1, 1)):
            a, b = ((-xx, y), (xx, y)) if d < 0 else ((xx, y), (-xx, y))
            wand(a, b, tief, z1, [(xx - 3.6, 8.5, 1.5, 5.6), (xx + 3.6, 8.5, 1.5, 5.6), (xx, 15.4, 2.4, 2.4)] if d > 0 and n == 1 else [(xx, 12.6, 3.2, 3.2)], False)
            N.flaeche([(*a, z1), (*b, z1), (0, y, zf)], 'ziegelneu')
        dach((xx + .7, y0 - .3, z1 - .1), (xx + .7, y1 + .3, z1 - .1), (0, y1 + .3, zf + .3), (0, y0 - .3, zf + .3))
        dach((-xx - .7, y1 + .3, z1 - .1), (-xx - .7, y0 - .3, z1 - .1), (0, y0 - .3, zf + .3), (0, y1 + .3, zf + .3))
    # Seitenschiffe samt Kapellen, Pultdächer
    for s, xa in ((1, 18.), (-1, 25.)):
        a, b = ((s * xa, -35.), (s * xa, 22.5)) if s > 0 else ((s * xa, 22.5), (s * xa, -35.))
        wand(a, b, tief, 10.4, [(57.5 * (i + .5) / 7, 5., 1.3, 2.6) for i in range(7)])
        for y, d in ((-35., -1), (22.5, 1)):
            e = [(s * 8.6, y), (s * xa, y)]
            e = e if (d < 0) == (s > 0) else e[::-1]
            z = [13.6 if abs(q[0]) < 9 else 10.4 for q in e]
            N.flaeche([(*e[0], tief), (*e[1], tief), (*e[1], z[1]), (*e[0], z[0])], 'ziegelneu')
        t, f = [(s * (xa + .6), y, 10.3) for y in (-35.3, 22.8)], [(s * 8.6, y, 13.7) for y in (-35.3, 22.8)]
        dach(*((t[0], t[1], f[1], f[0]) if s > 0 else (t[1], t[0], f[0], f[1])))
        if st == 0:
            for i in range(8):  # Strebepfeiler
                u = 57.5 * i / 7
                B.kasten(a, b, max(0, u - .5), min(57.5, u + .5), -6., 9.2, 0, .8, 'ziegelneu')


def aracoeli(lib, aus):
    baue('santa-maria-in-aracoeli', 'Santa Maria in Aracoeli', 'Q318660', 41.893958, 12.483226, 75.4, lib, aus, 'ziegelneu dach kalk dunkel', aracoeli_form, rechteck(-26, -38, 27, 37), sicht=1500.)


def nerva(lib, aus):
    """Die Colonnacce stehen vor der Südostmauer des Forums, nordöstlich der Straße, und blicken nach Nordwesten"""
    lon, lat = DATEN['nerva']
    baue('forum-nervae', 'Foro di Nerva', 'Q686911', lat, lon, 140., lib, aus, 'marmor tuff', R8.nerva_form, rechteck(-16.5, -3, 12.5, 2.6))


def kolos(lib, aus):
    """Kolosseum aus mark_rom.py; die mittlere Stufe (die nächste auf schwachen Geräten) bekommt am Westende die Rückseite des Außenrings, sonst schweben dort nur die Bogenleibungen"""
    import mark_rom as K0
    form, aussen, halb = K0.kolosseum, K0.Kolos.aussen, K0.Kolos.halbsaeule

    def ring(K):
        if K.st != 1:
            return aussen(K)
        K.halbsaeule = lambda P, u, z0, z1, r, mat, s0: s0 >= 10 * 6.8 and halb(K, P, u, z0, z1, r, mat, s0)  # Nordosten: von der Strecke aus nie zu sehen, spart die Dreiecke ein
        aussen(K)
        del K.halbsaeule
        for (z0, z1, so, kz), ende in zip(K0.GES[:2], (38, 37)):
            for k in range(33, ende + 1):
                P, L, _, _ = K.lage(k - .5, k + .5, 0)
                c, r = L / 2, K0.RB / math.cos(math.pi / 8)
                x = [(c - r * math.cos(math.pi * i / 4), kz + r * math.sin(math.pi * i / 4), -2.5) for i in range(5)]
                q = [[(0, so, -2.5), (c - r, so, -2.5), *x[:3], (c, z1, -2.5), (0, z1, -2.5)], [(c + r, so, -2.5), (L, so, -2.5), (L, z1, -2.5), (c, z1, -2.5), *x[2:]]]
                if so > z0:
                    q.append([(0, z0, -2.5), (L, z0, -2.5), (L, so, -2.5), (0, so, -2.5)])
                for e in q:
                    K.fl(P, e[::-1], 'ziegelneu' if k >= 37 - (z0 > 0) else 'trav', k * 6.8)

    K0.Kolos.aussen = ring
    try:
        form(lib, aus)
    finally:
        K0.Kolos.aussen = aussen


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['maerkte', 'venusroma', 'maxentius', 'nerva', 'traian', 'via', 'augustus', 'caesar', 'pace', 'altare', 'aracoeli', 'kolos']):
        globals()[w](a[0], a[1])
