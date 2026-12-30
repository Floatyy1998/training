# Wahrzeichen Bangkok, vierter Teil: Maha-Chetsadabodin-Pavillon mit seinem offenen Platz vor dem Loha Prasat. Umrisse aus der Karte (OSM, ODbL), Höhen geschätzt
# Achsen: x nach Osten, y nach Norden, z oben, Meter. Der Platz ist frei: So sieht man von der Ratchadamnoen auf den Loha Prasat
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bangkok import _farben  # noqa: E402
from mark_streifen import grund_eben  # noqa: E402
from mark_teile_asien import UNTEN, Gestellt, MalA, arbeite, welt  # noqa: E402
from mark_teile_thai import saeulengang, thaidach, traufe  # noqa: E402

ORT, HOCH = (13.7555, 100.5044, 0.), 7.6
PLATZ = [(-7.4, 41.2), (-16., 5.8), (-13.9, 5.), (13.9, -4.9), (39.1, -14.1), (81.3, -30.2), (83.1, -28.7), (82.4, -5.), (79.6, 18.5), (62., 22.3), (38.4, 33.7), (8.3, 36.8), (-5.3, 43.1)]


def _sala(N, st, x, y, grad, X, Y, hs, h, staffeln, spitze=1.5, feld='orange', giebel=(1, 1)):
    """Offene Halle: Marmorsockel, vierkantige Pfeiler ringsum, gestaffeltes Dach"""
    G = Gestellt(N, x, y, grad)
    G.quader(-X - .7, -Y - .7, UNTEN, X + .7, Y + .7, .45, 'marmor', ohne='u')
    G.quader(-X - .2, -Y - .2, .45, X + .2, Y + .2, .9, 'marmor', ohne='u')
    lang = [Y - a for a in staffeln]
    saeulengang(G, st, X - .3, Y - .3, .9, traufe(hs, X + 1.1, h, lang, .6), .26, 3.2)
    thaidach(G, st, X + 1.1, hs, h, lang, .6, feld=feld, giebel=giebel, spitze=spitze)


def _pavillon(M, st):
    N = M.netz('chetsadabodin%d' % st)
    _sala(N, st, 15.6, 9.5, -16.5, 5.2, 11., 6.4, 6.6, (4.4, 1.2, -1.))
    _sala(N, st, 15.6, 9.5, 73.5, 4.9, 9.6, 5.9, 6.2, (4., 1., -1.))
    for x, y in ((-3.1, 19.5), (-.3, 30.1), (-5.6, 8.3)):
        _sala(N, st, x, y, -14.5, 2.9, 4.1, 3.7, 3.4, (1.6, -.7), spitze=.9)
    return N


def pavillon(lib, aus):
    M = MalA('mahajetsadabodin-pavilion', lib, aus, name='Maha-Chetsadabodin-Pavillon', gross=3., atlas=(2048, 1024, 512))
    _farben(M)
    for st in (0, 1, 2):
        M.stufe(st, _pavillon(M, st), kaefig=(.12, .4, 1.)[st])
    w = welt(*ORT)
    r = [w(*p) for p in PLATZ]
    M.fertig(*ORT, name_lokal='พลับพลามหาเจษฎาบดินทร์', sicht=1500, front=15., hoehe=HOCH, eben=grund_eben(r, HOCH), grund=r)


ALLE = {'pavillon': pavillon}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
