# Wahrzeichen Nara: Kasuga-Taisha, das Südtor (Nanmon) mit den anschließenden Wandelgängen und ihren Bronzelampen. Bauteile in mark_teile_asien.py
# Eigene Achsen: Schauseite nach -y, z oben, Meter. Aufruf: blender -b --factory-startup -P mark_asien_kasuga.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_asien_kyoto import _fuchsfarben, _romon, schreinfarben  # noqa: E402
from mark_teile_asien import (UNTEN, Dach, Gestellt, MalA, arbeite, feld, giebelwand, kanten, quaderz, riegel, rindendach, ring, saeule, staebe, steinlaterne, welt)  # noqa: E402

nix = lambda *a, **k: None


def _bronzelampe(N, x, y, z, st, mat='kupfer', r=.17):
    """Hängelampe aus Bronze, sechseckig, mit ausladendem Dach; hängt mit der Öse bei z"""
    if st:
        if st == 1:
            N.quader(x - r, y - r, z - .62, x + r, y + r, z - .22, mat, ohne='o')
        return
    N.dreh([(0, z - .66), (r * .8, z - .64), (r * 1.1, z - .58), (r * .92, z - .56), (r * .92, z - .28), (r * 1.75, z - .27), (r * 1.5, z - .21), (r * .5, z - .12), (r * .3, z - .06), (0, z - .02)], mat, n=6, mitte=(x, y), zu=False)
    for k in range(6):  # helle Papierfelder zwischen den Stegen
        a = 2 * math.pi * (k + .5) / 6
        c, s = math.cos(a), math.sin(a)
        q = r * .92 * math.cos(math.pi / 6)
        quaderz(N, (x + c * q, y + s * q, c, s), -r * .30, r * .30, 0, .006, z - .53, z - .32, 'papierhell', 'hlrou')
    N.quader(x - .008, y - .008, z - .05, x + .008, y + .008, z + .28, mat, ohne='uo')


def _gang(N, st, x0, x1, H, tiefe, z0, hoch, laden=False, stufe=0.):
    """Wandelgang neben dem Tor: rote Stützen, weiße Wand mit grünen Gitterfenstern (oder dunkle Holzläden der Ausgabestelle), Rindendach mit Ziegelfirst, vorn eine Reihe Bronzelampen"""
    rg = riegel if st < 2 else nix
    G = Gestellt(N, (x0 + x1) / 2, 0., 0., stufe)
    X, y0 = (x1 - x0) / 2, tiefe / 2
    n = max(2, round((x1 - x0) / 2.35))
    xs = [-X + 2 * X * i / n for i in range(n + 1)]
    N.quader(x0 - .1, -y0 - .75, UNTEN, x1 + .1, y0 + .75, .22 + stufe, 'stein', ohne='u')
    yv = -y0 if laden else -y0 + .02
    for a, b in (((-X, yv), (X, yv)), ((X, y0), (-X, y0)), ((X, -y0), (X, y0)), ((-X, y0), (-X, -y0))):
        feld(G, a, b, .2, H, 'weiss')
        rg(G, a, b, H - .24, H, .22, 'lack')
        if abs(a[1] - b[1]) > .1:
            continue
        rg(G, a, b, .20, .42, .22, 'lack')
        if laden and a[1] < 0:  # dunkler Holzsockel, darüber Schiebeläden
            feld(G, a, b, .22, 1.05, 'altholz', vor=.05)
            rg(G, a, b, 1.05, 1.15, .42, 'altholz')
            rg(G, a, b, 2.45, 2.58, .20, 'altholz')
            for u0, u1 in zip(xs, xs[1:]):
                p = ((u0 + .16, a[1] - .02), (u1 - .16, a[1] - .02))
                staebe(G, *p, 1.15, 2.45, 'altholz', st, t=.30, d=.05, dahinter='dunkel', tief=.06)
        else:
            rg(G, a, b, 1.30, 1.46, .20, 'lack')
            for u0, u1 in zip(xs, xs[1:]):
                p = ((u0 + .42, a[1] - .03), (u1 - .42, a[1] - .03)) if a[1] < 0 else ((u1 - .42, a[1] + .03), (u0 + .42, a[1] + .03))
                staebe(G, *p, 1.46, H - .24, 'gruen', st, t=.15, d=.045, dahinter='gruen' if st else 'dunkel', tief=.05)
    for x in xs if st < 2 else ():
        for s in (-1, 1):
            quaderz(G, (x, s * y0, 0, s), -.12, .12, -.05, .12, .2, H + .02, 'lack', 'hou')
            if st == 0:
                quaderz(G, (x, s * y0, 0, s), -.34, .34, -.02, .16, H, H + .16, 'lack', 'h')
                quaderz(G, (x, s * y0, 0, s), -.07, .07, .16, .48, H + .02, H + .16, 'lack', 'h')
    D = Dach(G, st, X + .5, y0 + 1.45, z0, hoch, 'kirizuma', ein=.4, hohl=.24, auf=.08, ue=1.45, haut='rinde', rinde=True, dick=.24)
    D.decke().traufe(leiste='rot', koepfe='gold', holz='rot', sp=.32, echt=(0,) if st == 0 else False, unter='rot', w=.08, h=.09)
    if st < 2:
        D.firste(hb=.34, hh=.36, ende=.04, mat='first', kappe='rand', nur=True)
    D.giebel(feld='weiss', holz='lack', brett=.34, zier='gold', unter='rot') if st < 2 else None
    giebelwand(D, -y0, y0, H, balken=((.5, y0 * .7),) if st == 0 else ())
    if not laden and st < 2:
        m = round((x1 - x0 - 1.) / .82)
        for i in range(m):
            _bronzelampe(G, -X + .5 + (2 * X - 1.) * (i + .5) / m, -y0 - .72, H - .12, st, 'kupfer' if i % 5 else 'bronze')


def _kasuga(M, st):
    """Nanmon: zweigeschossiges Tor, 12 m hoch, drei Felder, Zinnober und Weiß, Rindendach; links Gang mit Bronzelampen, rechts Ausgabestelle mit Läden; davor zwei Steinlaternen"""
    N = M.netz('kasuga%d' % st)
    rg = riegel if st < 2 else nix
    X, Y, H = (-4.35, -1.9, 1.9, 4.35), (-2.45, 0., 2.45), 4.35
    _romon(N, st, X, Y, H, 5.75, (-4.05, -1.75, 1.75, 4.05), (-2.15, 0., 2.15), 7.15, (7.0, 5.35, 8.55, 3.55, 1.75, .8), hs=.25, sp=.36, latten=None, zwischen=None, tafel=None, front=(.44, .50), rinne=True, wappen=False, raum='weiss', oben='weiss')
    N.quader(-5.3, -3.6, UNTEN, 5.3, 3.6, .10, 'stein', ohne='u')
    for s in (-1, 1):  # Torflügel, nach hinten geöffnet, mit Nagelreihen; Fallrohre an den Ecken
        a, b = (s * 1.86, .05), (s * 1.55, 1.75)
        for p in ((a, b), (b, a)):
            feld(N, *p, .25, 3.55, 'lack', vor=.05)
        if st == 0:
            for p in ((a, b), (b, a)):
                (ax, ay), (bx, by) = p
                L = math.hypot(bx - ax, by - ay)
                n = ((by - ay) / L, -(bx - ax) / L)
                for z in (.6, 1.3, 2.0, 2.7, 3.3):
                    for i in range(5):
                        t = (i + .5) / 5
                        quaderz(N, (ax + (bx - ax) * t, ay + (by - ay) * t, n[0], n[1]), -.035, .035, .05, .085, z - .035, z + .035, 'schwarz', 'h')
        if st < 2:
            for q in (-1, 1):
                N.quader(s * 6.95 - .07, q * 5.42 - .07, 8.15, s * 6.95 + .07, q * 5.42 + .07, 8.2, 'kupfer')
                N.quader(s * 6.6 - .06, q * 5.40 - .06, UNTEN if q < 0 else 3.4, s * 6.6 + .06, q * 5.40 + .06, 8.12, 'kupfer', ohne='u')
    _gang(N, st, -17.4, -5.1, 2.85, 4.3, 3.2, 1.75)
    _gang(N, st, 5.1, 19.5, 2.95, 4.6, 3.35, 1.95, laden=True)
    for s in (-1, 1):
        steinlaterne(N, s * 6.3, -8.4, 0., 2.75, st) if st < 2 else None
        steinlaterne(N, s * 8.0, -8.0, 0., 2.45, st) if st < 2 else None
    return N


KASUGA = (34.681050, 135.848380, 357.)


def kasuga(lib, aus):
    M = MalA('kasuga-taisha', lib, aus, name='Kasuga-Taisha, Südtor', gross=1.6, atlas=(2048, 1024, 512))
    schreinfarben(M, rot=(.53, .072, .028), rinde=.115)
    _fuchsfarben(M)
    M.foto('altholz', 'Wood051', 1.4, einfarbig=True, hell=.13, farbe=(1.25, 1., .72), schmutz=.3, var=.12, streifen=.2, kante=.004, dichte=.7)
    M.farbton('papierhell', (.74, .68, .52), rau=.8, schmutz=.05, var=.03, streifen=0, kante=0, dichte=.8)
    M.farbton('kupfer', (.095, .125, .110), rau=.6, schmutz=.35, var=.2, streifen=.2, kante=.004, dichte=.9)
    for st in (0, 1, 2):
        M.stufe(st, _kasuga(M, st), kaefig=(.07, .3, .9)[st])
    w = welt(*KASUGA)
    M.fertig(*KASUGA, wikidata='Q714559', name_lokal='春日大社 南門', deckt=['kasuga-taisha'], sicht=1500, enge=[{'a': [0, -4.], 'b': [0, 4.], 'frei': 1.5, 'hoch': 3.4}],
             grund=[w(x, y) for x, y in ((-17.9, -3.8), (-9., -3.8), (-9., -9.3), (9., -9.3), (9., -3.8), (20., -3.8), (20., 3.8), (7., 3.8), (7., 5.5), (-7., 5.5), (-7., 3.8), (-17.9, 3.8))])


if __name__ == '__main__':
    arbeite(globals(), argumente())
