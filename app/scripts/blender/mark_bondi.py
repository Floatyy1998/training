# Wahrzeichen Sydney: Meerwasserbad am Südende von Bondi Beach mit dem weißen Clubhaus darüber. Umrisse der Becken und des Hauses aus der Karte (OSM, ODbL), Gliederung nach Fotos.
# Merkmale: türkises 50-m-Becken mit dunklen Bahnlinien, kleines Becken daneben, weißer Beckenrand über dunkler, veralgter Mauer im Meer, weiße Sitzstufen, vier Balkongeschosse, offener weißer Rahmen am Nordende. Ohne Namen und Zeichen.
# Achsen: x nach Osten, y nach Norden, z = Meter über dem Meer. Aufruf: blender -b --factory-startup -P mark_bondi.py -- <Texturensammlung> <Ausgabeordner> bad
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import MalA, arbeite, quaderz, rahmen, welt  # noqa: E402

ORT = (-33.8951, 151.2747, 0.)
HOCH = 0.  # so hoch steht das Meer der Welt hier
GROSS = [(-21, 28), (-18, -17), (-16, -21), (-3, -20), (-6, 29)]
KLEIN = [(-39, 29), (-38, 19), (-34, 18), (-30, 18), (-22, 21), (-22, 29)]
DECK = [[(-42, 31), (-39, 29), (-22, 29), (-21, 28), (-6, 29), (-4.2, 31)], [(-6, 29), (-3, -20), (-.5, -22), (-4.2, 31)], [(-23, -9), (-3, -48), (-.5, -22), (-3, -20), (-16, -21), (-18, -17)],
        [(-42, 31), (-42, 16), (-31, 15), (-34, 18), (-38, 19), (-39, 29)], [(-31, 15), (-25, -4), (-23, -9), (-18, -17), (-21, 28), (-22, 29), (-22, 21), (-30, 18), (-34, 18)]]
STUETZ = [(-3, -48), (-23, -9), (-25, -4), (-31, 15), (-42, 16)]  # Mauer der Terrasse, Süd nach Nord
OST = [(-10, -43), (-16.5, -30), (-24.5, -13.5), (-28.5, -6), (-31, 3), (-32.5, 13)]  # Seeseite des Hauses, Süd nach Nord
WEST = [(-44, 10), (-41, 0), (-37, -13), (-33.5, -22), (-27.5, -35), (-22.5, -49)]  # Straßenseite, Nord nach Süd
Z0, WAND, TERR = 2.45, 2.1, 5.
EB = [5., 8.4, 11.7, 15., 18.2, 21.4]


def _kanten(P):
    return list(zip(P, P[1:]))


def _bad(M, st):
    N = M.netz('bad%d' % st)
    for P in DECK:
        N.flaeche([(*p, Z0) for p in P], 'beton')
    for P in (GROSS, KLEIN):
        N.flaeche([(*p, WAND) for p in P], 'wasser')
        for a, b in zip(P, P[1:] + P[:1]):
            N.flaeche([(*b, WAND - .3), (*a, WAND - .3), (*a, Z0), (*b, Z0)], 'weiss')
    if st < 2:  # Bahnlinien
        for i in range(1, 8):
            t = i / 8
            a, b = (-21 + 15 * t, 26.5), (-17.4 + 14.2 * t, -18)
            F, L = rahmen(a, b)
            quaderz(N, F, -L / 2, L / 2, -.16, .16, WAND, WAND + .02, 'linie', 'ulrvh')
        for x in (-35, -31, -27):
            quaderz(N, (x, 24, 1, 0), -4, 4.4, -.1, .1, WAND, WAND + .02, 'linie', 'ulrvh')
    # Mauer im Meer, darauf ein weißer Rand und das Geländer
    meer = _kanten([(-3, -48), (-.5, -22), (-4.2, 31), (-42, 31)])
    for k, (a, b) in enumerate(meer):
        F, L = rahmen(a, b)
        N.flaeche([(*a, -5.), (*b, -5.), (*b, Z0 - .45), (*a, Z0 - .45)], 'algen')
        quaderz(N, F, -L / 2, L / 2, -.9, .12, Z0 - .45, Z0 + .22, 'weiss', 'uh' if k else 'u')
        if st < 2:
            n = round(L / (2.6 if st == 0 else 5.2))
            for i in range(n + 1):
                u = -L / 2 + L * i / n
                quaderz(N, F, u - .035, u + .035, -.2, -.13, Z0 + .2, Z0 + 1.2, 'stahl', 'u')
            for z in ((.7, 1.17) if st == 0 else (1.15,)):
                quaderz(N, F, -L / 2, L / 2, -.19, -.14, Z0 + z, Z0 + z + .05, 'stahl', 'lr')
    # Sitzstufen und Terrasse
    N.flaeche([(*p, TERR) for p in STUETZ + WEST], 'beton')
    for a, b in _kanten(STUETZ):
        F, L = rahmen(a, b)
        N.flaeche([(*a, Z0 - .6), (*b, Z0 - .6), (*b, TERR), (*a, TERR)], 'weiss')
        if L > 6 and st < 2:
            for v, z in ((2.7, .65), (1.8, 1.3), (.9, 1.95)):
                quaderz(N, F, -L / 2 + .6, L / 2 - .6, 0., v, Z0, Z0 + z, 'weiss', 'uh')
        quaderz(N, F, -L / 2, L / 2, -.25, 0., TERR, TERR + .45, 'weiss', 'u')
    a, b = WEST[-1], STUETZ[0]
    N.flaeche([(*a, -3.), (*b, -3.), (*b, TERR), (*a, TERR)], 'weiss')
    # Clubhaus: Seeseite mit Balkongeschossen
    dach = OST + WEST
    N.flaeche([(*p, EB[-1]) for p in dach], 'dach')
    for i, (z0, z1) in enumerate(zip(EB, EB[1:])):
        for a, b in _kanten(OST):
            F, L = rahmen(a, b)
            quaderz(N, F, -L / 2 - .1, L / 2 + .1, -2.2, .5, z1 - .42, z1, 'weiss', 'h')
            quaderz(N, F, -L / 2 - .4, L / 2 + .4, -2.3, -2.1, z0, z1, 'glas', 'uohlr')
            n = max(2, round(L / (1.9 if st == 0 else 3.8)))
            if st < 2:
                for k in range(n + 1):
                    u = -L / 2 + L * k / n
                    dick = .28 if k % 3 == 0 else .07
                    quaderz(N, F, u - dick / 2, u + dick / 2, -2.1, -1.95, z0, z1 - .4, 'weiss' if k % 3 == 0 else 'rahmen', 'uoh')
                quaderz(N, F, -L / 2, L / 2, -2.1, -2.0, z0 + 2.25, z0 + 2.4, 'weiss', 'hlr')
            for k in (0, 1) if L > 8 else (0,):  # Stützen vorn
                u = -L / 2 + .2 + k * L / 2
                quaderz(N, F, u - .17, u + .17, -.1, .25, z0, z1 - .4, 'weiss', 'uo')
            if i:  # Brüstung: unten weiß, oben Glas mit Handlauf
                quaderz(N, F, -L / 2, L / 2, .34, .46, z0, z0 + (.5 if i % 2 else 1.), 'weiss', 'ulr')
                if st < 2:
                    quaderz(N, F, -L / 2, L / 2, .36, .43, z0 + 1.02, z0 + 1.1, 'stahl', 'lr')
    # Stirnwand Süd, Straßenseite und Nordwand
    for a, b in _kanten(WEST) + [(WEST[-1], OST[0]), (OST[-1], WEST[0])]:
        F, L = rahmen(a, b)
        N.flaeche([(*a, -1.), (*b, -1.), (*b, EB[-1] + .7), (*a, EB[-1] + .7)], 'weiss')
        N.flaeche([(*b, EB[-1]), (*a, EB[-1]), (*a, EB[-1] + .7), (*b, EB[-1] + .7)], 'weiss')
        n = max(1, round(L / 3.3))
        for i, z0 in enumerate(EB[:-1]):
            for k in range(n):
                if L < 13 and b == WEST[0]:  # Nordwand: verglast wie die Seeseite
                    quaderz(N, F, -L / 2 + .5, L / 2 - .3, 0., .03, z0 + .5, z0 + 2.75, 'glas', 'uolrh')
                    for q in range(5):
                        w = -L / 2 + .5 + (L - .8) * q / 4
                        quaderz(N, F, w - .06, w + .06, .02, .1, z0 + .5, z0 + 2.75, 'weiss', 'uoh')
                    break
                if (k * 7 + i * 3) % 5 == 0:
                    continue
                u = -L / 2 + L * (k + .5) / n
                quaderz(N, F, u - 1., u + 1., 0., .03, z0 + .95, z0 + 2.5, 'glas', 'uolrh')
                if st == 0:
                    quaderz(N, F, u - 1.1, u + 1.1, 0., .12, z0 + .83, z0 + .95, 'weiss', 'h')
                    quaderz(N, F, u - .04, u + .04, .02, .07, z0 + .95, z0 + 2.5, 'rahmen', 'uoh')
        if st < 2:
            quaderz(N, F, -L / 2, L / 2, 0., .14, EB[3] - .2, EB[3], 'weiss', 'hlr')
    # Offener weißer Rahmen am Nordende
    F = (-34.2, 11.4, .97, .24)
    for u in (-4.6, 0., 4.6):
        for v in (-.2, 3.4):
            quaderz(N, F, u - .3, u + .3, v - .3, v + .3, TERR, EB[-1] + 2.2, 'weiss', 'u')
    for z in EB[1:] + [EB[-1] + 2.2]:
        for v in (-.2, 3.4):
            quaderz(N, F, -4.9, 4.9, v - .25, v + .25, z - .5, z, 'weiss')
        for u in (-4.6, 0., 4.6):
            quaderz(N, F, u - .25, u + .25, .05, 3.15, z - .5, z, 'weiss', 'vh')
        if z < EB[-1]:
            quaderz(N, F, -4.4, 4.4, 0., 3.2, z - .3, z - .05, 'beton', 'vhlr')
    # Dachaufbau und Sonnenschirme
    quaderz(N, (-31, -14, .9, .43), -8, 8, -2.4, 1.2, EB[-1], EB[-1] + 2., 'beton', 'u')
    if st < 2:
        for x, y in ((-28.5, 8), (-27, 3.5), (-14, -24.5), (-10.5, -26.5), (-7, -29), (-9, -34), (-25, 9.5), (-21.5, -5)):
            z = Z0 if (x, y) not in ((-28.5, 8), (-27, 3.5)) else Z0 + .6
            N.dreh([(1.35, z + 2.1), (.05, z + 2.65)], 'schirm', n=8 if st == 0 else 6, mitte=(x, y), zu=False)
            N.dreh([(.05, z + 2.6), (1.33, z + 2.08)], 'schirm', n=8 if st == 0 else 6, mitte=(x, y), zu=False)
            N.quader(x - .035, y - .035, z, x + .035, y + .035, z + 2.6, 'stahl', ohne='uo')
    return N


def bad(lib, aus):
    M = MalA('bondi-meerwasserbad', lib, aus, name='Meerwasserbad Bondi', gross=4., atlas=(2048, 1024, 512))
    M.foto('weiss', 'plastered_wall', 3.4, einfarbig=True, hell=.62, farbe=(1.01, 1., .97), rau=.85, schmutz=.16, var=.04, streifen=.22, patina=0., kante=.01, dichte=.5, dreck=(.36, .34, .30))
    M.foto('beton', 'concrete_wall_003', 4., einfarbig=True, hell=.46, farbe=(1.03, 1., .93), rau=.95, schmutz=.25, var=.08, streifen=0., patina=0., kante=0., dichte=.4, dreck=(.30, .28, .24))
    M.foto('dach', 'concrete_wall_003', 4., einfarbig=True, hell=.34, farbe=(1.02, 1., .95), rau=1., schmutz=.35, var=.1, streifen=0., patina=0., kante=0., dichte=.3)
    M.foto('algen', 'dark_rock', 3.2, einfarbig=True, hell=.085, farbe=(1.10, 1., .68), rau=.8, schmutz=.4, var=.2, streifen=.5, patina=0., kante=0., dichte=.5, dreck=(.03, .04, .015))
    M.farbton('wasser', (.060, .43, .44), rau=.10, glanz=.9, schmutz=0., var=.10, streifen=0., kante=0., dichte=.3)
    M.farbton('linie', (.030, .20, .27), rau=.12, glanz=.9, schmutz=0., var=.1, streifen=0., kante=0., dichte=.3)
    M.farbton('glas', (.045, .065, .075), rau=.10, glanz=1., schmutz=.1, var=.35, streifen=0., kante=0., dichte=.4)
    M.farbton('rahmen', (.20, .21, .22), rau=.6, schmutz=.1, var=.05, streifen=0., kante=0., dichte=.5)
    M.farbton('stahl', (.55, .56, .56), rau=.5, schmutz=.1, var=.05, streifen=0., kante=0., dichte=.5)
    M.farbton('schirm', (.52, .56, .58), rau=.9, schmutz=.1, var=.08, streifen=0., kante=0., dichte=.5)
    for st in (0, 1, 2):
        M.stufe(st, _bad(M, st), kaefig=(.12, .4, 1.)[st])
    w = welt(*ORT)
    grund = [(-45, 12), (-42, 0), (-38, -13), (-34.5, -22), (-28.5, -35), (-23.5, -51), (-2, -49.5), (1, -22), (-3, 32.5), (-43, 32.5)]
    eben = [(-43, 11), (-40, 0), (-36, -13), (-32.5, -22), (-26.5, -35), (-22, -49), (-3, -48), (-.5, -22), (-4.2, 31), (-42, 31)]
    M.fertig(*ORT, sicht=2500, hoehe=HOCH, grund=[w(*p) for p in grund], eben=dict(ring=[w(*p) for p in eben], hoehe=HOCH + 1.6, rand=.5, saum=9.))


ALLE = {'bad': bad}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
