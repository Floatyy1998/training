# Wahrzeichen Singapur: The Fullerton Hotel, ehemalige Hauptpost (1928). Grundriss aus der Karte (OSM, ODbL), Höhe 37 m aus der Karte, Gliederung nach Kenntnis des Baus: Quadersockel, dorische Riesensäulen über vier Geschosse, Gebälk, zurückgesetzte Dachgeschosse.
# Achsen: x nach Osten, y nach Norden, z oben, Meter. Aufruf: blender -b --factory-startup -P mark_fullerton.py -- <Texturensammlung> <Ausgabeordner> fullerton
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_streifen import grund_eben  # noqa: E402
from mark_teile_asien import UNTEN, MalA, arbeite, quaderz, rahmen, welt  # noqa: E402

ORT = (1.28624, 103.85302, 0.)
RING = [(-34.3, -10.5), (-33.7, -11.7), (-7.1, -63.4), (-2.2, -67.4), (17.7, -63.4), (23.5, -53.2), (25.6, -22.7), (31.7, -22.7), (31.8, -17.4), (40.5, -17.4), (44.4, -6.5), (44.9, 5.), (40.5, 21.8), (32.3, 21.9), (32.3, 27.5), (26.8, 27.5), (24., 54.5), (14.9, 60.5), (-3.5, 61.), (-9.1, 54.8), (-34.3, 12.6)][1:]
SOCKEL, SAEULE, GEBAELK, ATTIKA, DACH = 8.6, 24.8, 28.4, 33.0, 37.2


def _innen(P, d):
    r = []
    for i, p in enumerate(P):
        a, b = P[i - 1], P[(i + 1) % len(P)]
        n = []
        for u, v in ((a, p), (p, b)):
            l = math.dist(u, v)
            n.append((-(v[1] - u[1]) / l, (v[0] - u[0]) / l))
        m = (n[0][0] + n[1][0], n[0][1] + n[1][1])
        q = max(.6, m[0] ** 2 + m[1] ** 2)
        r.append((p[0] + m[0] * 2 * d / q, p[1] + m[1] * 2 * d / q))
    return r


def _fullerton(M, st):
    N = M.netz('fullerton%d' % st)
    kanten = list(zip(RING, RING[1:] + RING[:1]))
    hinten = _innen(RING, 1.7)
    for (a, b), (c, d) in zip(kanten, zip(hinten, hinten[1:] + hinten[:1])):
        F, L = rahmen(a, b)
        n = max(1, round(L / 4.7))
        quaderz(N, F, -L / 2, L / 2, -1.7, 0., UNTEN, SOCKEL, 'quader', 'uhlr')
        tief = L > 9.  # Säulenhalle: Wand 1,7 m zurück
        if tief:
            G, _ = rahmen(c, d)
            LL = math.dist(c, d)
            N.flaeche([(*c, SOCKEL), (*d, SOCKEL), (*d, SAEULE), (*c, SAEULE)], 'putz')
        else:
            G, LL = F, L
            N.flaeche([(*a, SOCKEL), (*b, SOCKEL), (*b, SAEULE), (*a, SAEULE)], 'putz')
        # Gebälk und Gesims
        quaderz(N, F, -L / 2, L / 2, -1.8, .25, SAEULE, GEBAELK - .9, 'putz', 'ho')
        quaderz(N, F, -L / 2 - .3, L / 2 + .3, -1.8, 1.25, GEBAELK - .9, GEBAELK, 'putz', 'h')
        if st < 2:
            quaderz(N, F, -L / 2, L / 2, 0., .28, SOCKEL - .7, SOCKEL, 'putz', 'h')
            quaderz(N, F, -L / 2, L / 2, 0., .22, 0., .9, 'quader', 'hu')
        for k in range(n):
            u, b_ = -L / 2 + L * (k + .5) / n, min(1.25, L / n * .30)
            for z0, z1 in ((1.5, 4.5), (5.4, 7.4)):
                quaderz(N, F, u - b_, u + b_, 0., .03, z0, z1, 'glas', 'huolr')
                if st == 0:
                    quaderz(N, F, u - b_ - .15, u + b_ + .15, 0., .16, z0 - .25, z0, 'putz', 'hu')
                    quaderz(N, F, u - .05, u + .05, .02, .07, z0, z1, 'rahmen', 'huo')
            u = -LL / 2 + LL * (k + .5) / n
            if st == 2:
                quaderz(N, G, u - b_, u + b_, 0., .03, SOCKEL + .8, SAEULE - .8, 'glas', 'huolr')
                continue
            for q in range(4):
                z0 = SOCKEL + .7 + q * 4.
                quaderz(N, G, u - b_, u + b_, 0., .03, z0, z0 + 2.5, 'glas', 'huolr')
                if st == 0:
                    quaderz(N, G, u - .05, u + .05, .02, .08, z0, z0 + 2.5, 'rahmen', 'huo')
                    quaderz(N, G, u - b_, u + b_, .02, .07, z0 + 1.6, z0 + 1.68, 'rahmen', 'hlr')
                    if q:
                        quaderz(N, G, u - b_ - .1, u + b_ + .1, 0., .20, z0 - 1.05, z0 - .15, 'putz', 'h')
        # dorische Säulen, an den Enden kräftige Eckpfeiler
        if tief:
            for k in range(n + 1):
                u = -L / 2 + L * k / n
                if k in (0, n):
                    q = 1 if k == 0 else -1
                    quaderz(N, F, *sorted((u, u + q * 1.5)), -1.75, 0., SOCKEL, SAEULE, 'putz', 'huo')
                    continue
                x, y = F[0] - F[3] * u - F[2] * .85, F[1] + F[2] * u - F[3] * .85
                pr = [(.80, SOCKEL), (.80, SOCKEL + 6.), (.66, SAEULE - 1.1), (.66, SAEULE - .8), (.90, SAEULE - .45), (.90, SAEULE)] if st == 0 else [(.80, SOCKEL), (.68, SAEULE - .7), (.92, SAEULE)]
                N.dreh(pr, 'putz', n=(12, 6, 4)[st], mitte=(x, y), zu=False)
        elif st < 2:
            for q in (-1, 1):
                quaderz(N, F, q * (L / 2 - .45) - .45, q * (L / 2 - .45) + .45, 0., .22, SOCKEL, SAEULE, 'putz', 'huo')
    N.flaeche([(*p, SOCKEL + .02) for p in RING], 'putz')
    N.flaeche([(*p, GEBAELK) for p in RING], 'dach')
    # Dachgeschosse, zurückgesetzt
    for d, z0, z1 in ((3.4, GEBAELK, ATTIKA), (9.5, ATTIKA, DACH)):
        P = _innen(RING, d)
        for a, b in zip(P, P[1:] + P[:1]):
            if math.dist(a, b) < .3:
                continue
            F, L = rahmen(a, b)
            N.flaeche([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], 'putz')
            quaderz(N, F, -L / 2, L / 2, 0., .55, z1 - .5, z1, 'putz', 'h')
            n = max(1, round(L / 4.7))
            for k in range(n if L > 3 else 0):
                u = -L / 2 + L * (k + .5) / n
                quaderz(N, F, u - 1.05, u + 1.05, 0., .03, z0 + 1.1, z1 - 1.1, 'glas', 'huolr')
                if st == 0:
                    quaderz(N, F, u - .05, u + .05, .02, .07, z0 + 1.1, z1 - 1.1, 'rahmen', 'huo')
        N.flaeche([(*p, z1) for p in P], 'dach')
        if d < 5:  # rotes Ziegeldach über dem ersten Rücksprung, zum Fluss hin
            for a, b in zip(P, P[1:] + P[:1]):
                F, L = rahmen(a, b)
                if L < 20 or F[3] < .3 or F[2] > -.5:
                    continue
                Q = lambda u, v, z: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)
                u, z = L / 2 - .5, z1 + .02
                N.flaeche([Q(-u, .3, z), Q(u, .3, z), Q(u - 1.5, -5.2, z + 2.5), Q(-u + 1.5, -5.2, z + 2.5)], 'ziegel')
                N.flaeche([Q(u, .3, z), Q(u, -5.2, z), Q(u - 1.5, -5.2, z + 2.5)], 'ziegel')
                N.flaeche([Q(-u, -5.2, z), Q(-u, .3, z), Q(-u + 1.5, -5.2, z + 2.5)], 'ziegel')
    # Eingang zur Fullerton Road (Osten): Vordach
    F = (44.8, 0., 1., 0.)
    quaderz(N, F, -5., 5., 0., 5., 4.6, 5.2, 'putz', 'h')
    for u in (-4.4, 4.4):
        quaderz(N, F, u - .35, u + .35, 4., 4.7, UNTEN, 4.6, 'putz', 'uo')
    return N


def fullerton(lib, aus):
    M = MalA('fullerton-hotel', lib, aus, name='The Fullerton Hotel', gross=4., atlas=(2048, 1024, 512))
    M.foto('putz', 'plastered_wall', 3.4, einfarbig=True, hell=.40, farbe=(1.05, 1., .90), rau=.95, schmutz=.22, var=.05, streifen=.25, patina=0., kante=.01, dichte=.6, dreck=(.30, .28, .24))
    M.foto('quader', 'asien_haustein', 5., einfarbig=True, hell=.36, farbe=(1.05, 1., .89), rau=.95, schmutz=.28, var=.07, streifen=.25, moos=0, kante=0, dichte=.6)
    M.foto('dach', 'plastered_wall', 3.4, einfarbig=True, hell=.28, farbe=(1.03, 1., .93), rau=1., schmutz=.4, var=.10, streifen=0., patina=0., kante=0., dichte=.3)
    M.farbton('ziegel', (.27, .085, .05), rau=.9, schmutz=.35, var=.15, streifen=.2, kante=0., dichte=.6)
    M.farbton('rahmen', (.44, .42, .37), rau=.7, schmutz=.2, var=.05, streifen=.1, kante=0., dichte=.7)
    M.farbton('glas', (.040, .050, .055), rau=.12, glanz=1., schmutz=.1, var=.3, streifen=0., kante=0., dichte=.4)
    for st in (0, 1, 2):
        M.stufe(st, _fullerton(M, st), kaefig=(.12, .4, 1.)[st])
    w = welt(*ORT)
    g = [w(*p) for p in RING]
    M.fertig(*ORT, name_lokal='The Fullerton Hotel', deckt=['fullerton-hotel'], sicht=3000, front=95., hoehe=3.8, eben=grund_eben(g, 3.8), grund=g)


ALLE = {'fullerton': fullerton}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
