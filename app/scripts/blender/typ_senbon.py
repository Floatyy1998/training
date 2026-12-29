# Bautyp senbon: vier dicht hintereinander stehende zinnoberrote Torii, wie sie am Fushimi Inari den Weg überdecken. Stück an Stück entlang des Wegs gestellt, ergibt das den Tunnel.
# Achsen: x quer zum Weg, y Wegrichtung, z oben; Mitte des Stücks im Ursprung. Lichte Weite 3,2 m und lichte Höhe 3,1 m, damit die Kamera hinter dem Läufer hineinpasst (die echten sind etwa 1,8 m weit).
# Die Pfosten tragen in Wirklichkeit auf der Rückseite Namen und Jahr der Stifter; die fehlen. Aufruf: blender -b --factory-startup -P typ_senbon.py -- <Texturensammlung> <Ausgabeordner>
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import MalA  # noqa: E402

WEITE, STUFE, ZAHL = 3.2, .60, 4


def _ein_tor(N, y, st, z):
    """Ein Tor bei y. z: Zufallszahlen, damit sich die Tore in Höhe, Dicke, Neigung und Farbe leicht unterscheiden"""
    mat = 'rot%d' % (int(z() * 3) % 3)
    r, h = .125 + .03 * z(), 3.42 + .16 * z()
    nx, ny = .012 * (z() - .5), .022 * (z() - .5)
    n = (12, 6, 4)[st]
    for s in (-1, 1):
        x0 = s * (WEITE / 2 + r)
        P = lambda q, a, zz: (x0 - s * .012 * zz + nx * zz + q * math.cos(a), y + ny * zz + q * math.sin(a), zz)
        ringe = [(r * 1.08, -1.2, 'schwarz'), (r * 1.08, .62, mat), (r, .63, mat), (r * .93, h, None)] if st < 2 else [(r * 1.05, -1.0, 'schwarz'), (r * 1.03, .62, mat), (r * .95, h, None)]
        for (q0, z0, m), (q1, z1, _) in zip(ringe, ringe[1:]):
            for k in range(n):
                a, b = 2 * math.pi * (k + (.5 if st == 2 else 0)) / n, 2 * math.pi * (k + 1 + (.5 if st == 2 else 0)) / n
                N.flaeche([P(q0, a, z0), P(q0, b, z0), P(q1, b, z1), P(q1, a, z1)], m)
    kipp = lambda zz: y + ny * zz
    def balken(lang, z0, hoch, tief, m, auf=0., mehr=0., teile=1):
        """Querbalken; auf: Aufschwung der Enden, mehr: oben länger als unten"""
        xs = [-1 + 2 * k / teile for k in range(teile + 1)]
        bz = lambda f: auf * abs(f) ** 2.4
        Q = [[(f * lang / 2 + math.copysign(mehr * o, f) * (abs(f) == 1) + nx * z0, kipp(z0) + t * tief / 2, z0 + bz(f) + o * hoch) for t, o in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for f in xs]
        for a, b in zip(Q, Q[1:]):
            for k in range(4):
                j = (k + 1) % 4
                N.flaeche([a[k], a[j], b[j], b[k]], m)
        N.flaeche(Q[0][::-1], m)
        N.flaeche(Q[-1], m)
    w = WEITE + 2 * r
    balken(w + .75, h - .62, .17, .085, mat)  # Nuki
    if st == 0:
        N.quader(-.055 + nx * h, kipp(h) - .05, h - .46, .055 + nx * h, kipp(h) + .05, h + .02, mat, ohne='uo')
        for s in (-1, 1):  # Keile
            for k in (-1, 1):
                xk = s * (WEITE / 2 + r) + k * (r + .03)
                N.quader(xk - .03, kipp(h) - .06, h - .45, xk + .03, kipp(h) + .06, h - .39, mat, ohne='u')
    t = (6, 2, 2)[st]
    if st < 2:
        balken(w + .95, h, .13, .15, mat, .13, .05, t)
    balken(w + 1.05, h + (.13 if st < 2 else 0), .13 if st < 2 else .26, .19, mat, .13, .07, t)
    balken(w + 1.24, h + .258, .045, .26, 'schwarz', .135, .02, t)


def _stueck(M, st):
    N = M.netz('senbon%d' % st)
    zufall = random.Random(7)
    for k in range(ZAHL):
        _ein_tor(N, (k - (ZAHL - 1) / 2) * STUFE + .03 * (zufall.random() - .5), st, zufall.random)
    return N


def senbon(lib, aus):
    M = MalA('senbon', lib, aus, name='Senbon Torii', art='typ', atlas=(1024, 512, 256), gross=.7, glatt=40.)
    lack = dict(einfarbig=True, schmutz=.35, var=.09, streifen=.35, patina=0., kante=.005, dreck=(.10, .03, .016), relief=.5)
    for i, (r, g, b) in enumerate(((.62, .085, .026), (.55, .072, .026), (.47, .075, .036))):
        M.foto('rot%d' % i, 'PaintedWood009C', 1.2, hell=.2126 * r + .7152 * g + .0722 * b, farbe=tuple(c / (.2126 * r + .7152 * g + .0722 * b) for c in (r, g, b)), nk=.4, rau=.85, **lack)
    M.farbton('schwarz', (.016, .015, .015), rau=.6, schmutz=.4, var=.15, streifen=.2, kante=.006, dichte=.8)
    for st in (0, 1, 2):
        M.stufe(st, _stueck(M, st), kaefig=(.02, .06, .12)[st])
    M.fertig(b=WEITE, t=ZAHL * STUFE, h=3.9, gleich=True, dehnbar={'b': [.6, 1.6]}, vorn='y', enge=[{'a': [0, -1.2], 'b': [0, 1.2], 'frei': 1.55, 'hoch': 2.7}], hinweis='vier Tore auf 2,4 m Weglänge, lückenlos aneinanderreihen; b = lichte Weite')


if __name__ == '__main__':
    a = argumente()
    senbon(a[0], a[1])
