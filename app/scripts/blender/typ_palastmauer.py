# Bautyp palastmauer_korea: 8 m Palastmauer wie am Gyeongbokgung in Seoul: heller Granit, unten zwei Lagen großer Quader, darüber die kleinen quadratischen Steine mit hellen Fugen, obenauf ein kleines Ziegeldach.
# Stück an Stück gestellt (public/models/typ/stellen/N37E126.json); jedes Stück sitzt auf seinem Gelände, die Mauer stuft sich dadurch wie in echt. Achsen: x entlang der Mauer, y nach außen, z oben.
# Aufruf: blender -b --factory-startup -P typ_palastmauer.py -- <Texturensammlung> <Ausgabeordner>
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import UNTEN, MalA  # noqa: E402
from mark_gyeongbok import _farben, _mauer  # noqa: E402

L, H, TIEF = 4., 3.9, -4.2  # halbe Länge, Höhe unter dem Dach, Fuß im Boden (Gefälle entlang der Mauer)


def _stueck(M, st):
    N = M.netz('palastmauer%d' % st)
    _mauer(N, st, -L, L, 0., H)
    N.quader(-L, -.75, TIEF, L, .75, UNTEN, 'stein', ohne='uo')
    # Sockel: große Quader stehen etwas vor
    N.quader(-L, -.86, TIEF, L, .86, .95, 'sockelstein', ohne='u' + ('lr' if st else ''))
    return N


def mauer(lib, aus):
    M = MalA('palastmauer_korea', lib, aus, name='Palastmauer, Korea', art='typ', atlas=(1024, 512, 256), gross=1.)
    _farben(M)
    M.foto('sockelstein', 'asien_haustein', 5.6, einfarbig=True, hell=.36, farbe=(1.04, 1., .93), schmutz=.45, var=.10, streifen=.3, moos=.05, kante=.02, nk=.8, dichte=.5)
    # quadratische Steine mit weißen Fugen: eine Lage 30 cm
    M.foto('stein', 'asien_mauer', 2.4, einfarbig=True, hell=.45, farbe=(1.05, 1., .92), schmutz=.35, var=.10, streifen=.25, moos=0, kante=.008, nk=.8, dichte=.5)
    for st in (0, 1, 2):
        M.stufe(st, _stueck(M, st), kaefig=(.05, .12, .3)[st])
    M.fertig(b=2 * L, t=2.7, h=4.8, gleich=False, dehnbar={'b': [.5, 1.1]}, vorn='y', hinweis='8 m Mauer, Stück an Stück')


if __name__ == '__main__':
    a = argumente()
    mauer(a[0], a[1])
