# Bautypen Standbild auf Sockel, wie sie in Gärten und Parks stehen (Tuilerien, Boboli, Mirabell): vier Figuren aus der Abguss-Sammlung des SMK (Scans, CC0): KAS199, KAS252, KAS2100, KAS250.
# Vorderseite +y, Boden z 0. Gesetzt werden sie im Faden (world.worker.ts) an den Fundstellen `standbild` in Parks.
# Aufruf: blender -b --factory-startup -P typ_standbild.py -- <Sammlung> <Ausgabeordner> [Namen ...]
import os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402
from typ_concorde import stoffe  # noqa: E402

# Scan, Höhe der Figur, Mitte des Scans (x, y), Sockel: halbe Breite, halbe Tiefe, Höhe
ARTEN = {'standbild_frau': ('kas199', 2.15, (24., 19.), .52, .46, 1.75), 'standbild_muse': ('kas252', 2.1, (33., 18.5), .62, .46, 1.6),
         'standbild_held': ('kas2100', 2.2, (62., 15.), .86, .42, 1.6), 'standbild_sitzend': ('kas250', 1.95, (50., 3.), .66, .84, 1.35)}


def bau(name, lib, aus):
    scan, hoch, (mx, my), bx, by, HS = ARTEN[name]
    M = Mal(name, lib, aus, name='Standbild', art='typ', atlas=(1024, 512, 128), gross=.8, glatt=50.)
    stoffe(M)
    ob = M.scan(scan, 60000)
    s = hoch / 130.
    lage = lambda co, _: np.stack([-(co[:, 0] - mx) * s, -(co[:, 1] - my) * s, co[:, 2] * s + HS - .01], 1)
    M.forme(ob, lage)
    M.material(ob, 'marmor')

    def sockel(n, st):
        N = M.netz(n)
        ecken = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        # Fuß, Kehle, Schaft, Gesims: Zugabe zur halben Breite und Höhe
        prof = [(.16, -.4), (.16, .16), (.13, .18), (.10, .24), (.03, .30), (0, .34), (0, HS - .24), (.03, HS - .22), (.06, HS - .17), (.10, HS - .13), (.10, HS - .03), (.08, HS)] if st < 2 else [(.16, -.4), (.10, .24), (0, .34), (0, HS - .24), (.10, HS - .13), (.10, HS)]
        for (a, za), (b, zb) in zip(prof, prof[1:]):
            for (x0, y0), (x1, y1) in zip(ecken, ecken[1:] + ecken[:1]):
                N.flaeche([(x0 * (bx + a), y0 * (by + a), za), (x1 * (bx + a), y1 * (by + a), za), (x1 * (bx + b), y1 * (by + b), zb), (x0 * (bx + b), y0 * (by + b), zb)], 'stein')
        o = prof[-1][0]
        N.flaeche([(x * (bx + o), y * (by + o), HS) for x, y in ecken], 'stein')
        if st == 0:  # vertieftes Feld mit Rahmen vorn und hinten
            for v in (1, -1):
                w, t = bx - .12, by + .012
                l, r, u, d = -w, w, .50, HS - .38
                for (a0, b0, a1, b1) in ((l, u, r, u + .05), (l, d - .05, r, d), (l, u + .05, l + .05, d - .05), (r - .05, u + .05, r, d - .05)):
                    f = [(a0 * v, t * v, b0), (a0 * v, t * v, b1), (a1 * v, t * v, b1), (a1 * v, t * v, b0)]
                    N.flaeche(f, 'stein')
        return N
    fein = M.objekt([sockel('sockelfein', 0)], 'sockelurbild')
    for st in (0, 1, 2):
        N = M.netz('figur%d' % st)
        if name == 'standbild_muse' and st:  # dieses Netz lässt sich nach dem Umformen nicht weit genug ausdünnen, der Scan selbst schon
            N.aus(M.forme(M.scan(scan, (0, 1500, 200)[st]), lage), 'marmor')
        else:
            N.aus(M.dezimiere(ob, (4600, 1100, 170)[st], 'd%d' % st, (lambda c: c[:, 2] > HS + hoch * .8, (.7, .7, .6)[st])), 'marmor')
        N.eng = (.02, .05, .12)[st]
        M.stufe(st, [sockel('sockel%d' % st, st), N], quelle=[ob, fein], kaefig=(.025, .06, .16)[st])
    M.fertig(b=2 * bx + .32, t=2 * by + .32, h=HS + hoch, vorn='y', gleich=True)


if __name__ == '__main__':
    a = argumente()
    for n in a[2:] or ARTEN:
        bau(n, a[0], a[1])
