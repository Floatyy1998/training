# Wahrzeichen Nikko: Tosho-gu mit Yomeimon, Omotemon (Tor der Nio) und fünfstöckiger Pagode. Bauteile in mark_teile_asien.py
# Eigene Achsen je Bau: Schauseite nach -y, z oben, Meter. Aufruf: blender -b --factory-startup -P mark_asien_nikko.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_asien import _figurfarben  # noqa: E402
from mark_asien_nara import steinloewe  # noqa: E402
from mark_figuren_asien import waechter  # noqa: E402
from mark_teile_asien import (UNTEN, Dach, MalA, arbeite, farben, feld, froschbein, gelaender, kanten, konsolkranz, pagode, quaderz, rahmen, riegel, ring, saeule, staebe, treppe, welt)  # noqa: E402

nix = lambda *a, **k: None


def nikkofarben(M, rot=(.330, .034, .018), **kw):
    """Roter Lack, schwarzes Kupferziegeldach, Goldbeschläge, bunte Bemalung mit Farbrändern, schwarzer Lack mit Goldranken, weißes Spiralrelief"""
    farben(M, rot=rot, zhell=.105, ziegel=(1., 1.06, 1.02), zrau=.8, reihe=kw.pop('reihe', .28), weiss=(.66, .63, .54), **kw)
    alt = dict(schmutz=.22, var=.10, streifen=.12, patina=0., kante=.004, dichte=.7, dreck=(.06, .05, .04))
    M.foto('bunt', 'asien_saishiki', 1.28, rau=.85, **alt)
    M.foto('goldlack', 'asien_goldlack', 1.28, rau=.6, **alt)
    M.foto('guri', 'asien_guri', .96, einfarbig=True, hell=.60, farbe=(1.03, 1., .90), rau=.9, **alt)
    M.foto('koepfe', 'asien_koepfe', 1.28, einfarbig=True, hell=.40, farbe=(1.45, 1., .28), dichte=.7, schmutz=.1, var=.03, streifen=0, kante=0)
    M.farbton('schwarz', (.018, .017, .017), rau=.35, schmutz=.25, var=.1, streifen=.1, kante=.004, dichte=.8)
    M.farbton('goldfirst', (.50, .34, .085), rau=.42, schmutz=.45, var=.18, streifen=.15, kante=.004, dichte=1.)
    M.farbton('patina', (.120, .185, .150), rau=.6, schmutz=.35, var=.2, streifen=.2, kante=.004, dichte=.9)


def _pagodenbau(M, st):
    """Fünfstöckige Pagode (1818), 34,3 m hoch, roter Lack, bunte Konsolen, goldene Sparrenköpfe, schwarzes Dach; Steinpodest mit Brüstung"""
    N = M.netz('nikkopagode%d' % st)
    N.quader(-4.6, -4.6, UNTEN, 4.6, 4.6, .55, 'stein', ohne='u')
    N.quader(-3.7, -3.7, .5, 3.7, 3.7, .95, 'stein', ohne='u')
    treppe(N, (0., -4.6, 0, -1), 1.4, 1.1, 0., .55, st, wange=.25) if st < 2 else None
    for i, (a, b) in enumerate(kanten(ring(8.1, 8.1))) if st < 2 else ():  # Steinbrüstung ums Podest, vorn offen
        F, L = rahmen(a, b)
        for u0, u1 in ((-L / 2, -1.6), (1.6, L / 2)) if i == 0 else ((-L / 2, L / 2),):
            quaderz(N, F, u0, u1, -.30, .30, UNTEN, .45, 'stein', 'u')
            quaderz(N, F, u0, u1, -.14, .14, 1.08, 1.28, 'stein')
            n = max(1, round((u1 - u0) / 1.5))
            for k in range(n + 1) if st == 0 else ():
                u = u0 + .16 + (u1 - u0 - .32) * k / n
                quaderz(N, F, u - .15, u + .15, -.15, .15, .45, 1.42, 'stein', 'u')
            if st == 0:
                quaderz(N, F, u0, u1, -.06, .06, .45, 1.08, 'stein', 'uo')
    ze, A, W = (6.75, 11.45, 16.1, 20.7, 25.2), (4.95, 4.80, 4.65, 4.50, 4.35), (2.42, 2.30, 2.18, 2.08, 1.98)
    zf = (.95, 8.75, 13.45, 18.05, 22.6)
    stock = [(zf[i], W[i], ze[i] - 1.30 - zf[i], A[i], ze[i], 2.6 if i == 4 else 1.55) for i in range(5)]
    pagode(N, st, stock, 6.6, konsolen=3, sp=.40, hs=.27, block=.24, balkon=.58, auf=.50, fenster='gruen', oben_feld='bunt', tuer='schwarz', kante='goldfirst', gold='gold', gel='lack', whoch=.55, spb=1.15, spmat='patina',
           leiste='goldfirst', koepfe='koepfe', wand='bunt', kon='bunt', unter='rot', hohl=.18)
    if st < 2:  # erstes Geschoss: Gold über den Türen, bunte Friese zwischen den Säulen
        w, z = W[0], zf[0]
        for a, b in kanten(ring(w, w)):
            F, L = rahmen(a, b)
            quaderz(N, F, -w, w, .10, .15, z + 3.15, z + 3.62, 'bunt', 'h')
            quaderz(N, F, -w * .30, w * .30, .05, .09, z + 2.65, z + 3.10, 'gold', 'h')
            for q in (-1, 1) if st == 0 else ():
                for zz in (z + .6, z + 1.5, z + 2.4):
                    quaderz(N, F, q * w * .15 - w * .13, q * w * .15 + w * .13, .05, .075, zz, zz + .10, 'gold', 'h')
    return N


PAGODE = (36.756506, 139.599169, 262.)


def pagodenbau(lib, aus):
    M = MalA('five-storied-pagoda-nikko-tosho-gu', lib, aus, name='Fünfstöckige Pagode des Toshogu', gross=1.6, atlas=(2048, 1024, 512))
    nikkofarben(M, rot=(.300, .030, .017))
    for st in (0, 1, 2):
        M.stufe(st, _pagodenbau(M, st), kaefig=(.08, .35, .9)[st])
    w = welt(*PAGODE)
    M.fertig(*PAGODE, name_lokal='日光東照宮 五重塔', deckt=['five-storied-pagoda-nikko-tosho-gu'], sicht=3000, grund=[w(x, y) for x, y in ring(8.5, 8.5)])


def _firstzier(D, N, st, mat='goldfirst'):
    """Vergoldeter Firstkasten mit senkrechten Stirnen"""
    if st == 2:
        return
    W, z = D.breit(0, D.D), D.P(0, 0., D.D)[2]
    for v in (-1, 1):
        for z0, z1 in ((.10, .20), (.42, .54)):
            quaderz(N, (0, 0, 0, v), -W + .2, W - .2, .21, .26, z + z0, z + z1, mat, 'h')


def _omotemon(M, st):
    """Vorderes Tor des Tosho-gu: drei Felder, rot, schwarzes Ziegeldach mit vergoldetem First, vorn zwei rote Wächter hinter Gittern, hinten goldene Löwen; beiderseits rote Mauern"""
    N = M.netz('omotemon%d' % st)
    rg = riegel if st < 2 else nix
    X, Y, H = (-4.0, -1.65, 1.65, 4.0), (-2.2, 0., 2.2), 4.1
    N.quader(-4.9, -3.1, UNTEN, 4.9, 3.1, .22, 'stein', ohne='u')
    for x in X:
        for y in Y:
            saeule(N, x, y, .22, H, .24, st, fuss='stein' if st == 0 else None, fh=.35)
    for s in (-1, 1):  # Wächterräume
        x0, x1 = sorted((s * X[2], s * X[3]))
        for a, b, art in (((x0, Y[0]), (x1, Y[0]), 'vorn'), ((x1, Y[-1]), (x0, Y[-1]), 'vorn'), ((s * X[3], -s * Y[-1]), (s * X[3], s * Y[-1]), 'wand'), ((s * X[2], s * Y[-1]), (s * X[2], -s * Y[-1]), 'wand')):
            rg(N, a, b, .22, .50, .24, 'lack')
            if art == 'vorn':
                feld(N, a, b, .5, 1.28, 'lack', vor=-.05)
                staebe(N, a, b, .55, 1.25, 'schwarz', st, t=.12, d=.04, vor=.03)
                rg(N, a, b, 1.25, 1.42, .24, 'lack')
                if st == 0:
                    F, L = rahmen(a, b)
                    for i in range(11):
                        u = -L / 2 + L * (i + .5) / 11
                        quaderz(N, F, u - .03, u + .03, -.03, .03, 1.42, 1.72, 'schwarz', 'uoh')
                feld(N, a, b, 2.92, 3.38, 'goldfirst', vor=-.06)
                rg(N, a, b, 2.80, 2.94, .14, 'bunt')
            else:
                for p in ((a, b), (b, a)):
                    feld(N, *p, .4, H, 'lack', vor=.02)
        feld(N, (x0, -.12), (x1, -.12), .22, H, 'schwarz')
        feld(N, (x1, .12), (x0, .12), .22, H, 'schwarz')
        waechter(N, s * 2.85, -1.05, .50, 2.55, st, 'nio', -s, s * 5., 'hautrot', 'tuch', 'schal', fein=.62)
        steinloewe(N, s * 2.85, 1.05, .75, 1.75, st, 1, 'gold')
        if st == 0:
            N.quader(s * 2.85 - .6, .5, .22, s * 2.85 + .6, 1.8, .78, 'lack', ohne='u')
            N.quader(s * 2.85 - .7, -1.7, .22, s * 2.85 + .7, -.4, .52, 'fels', ohne='u')
    for a, b in kanten(ring(X[-1], Y[-1])):  # bunter Kopfbalken, Froschbeine
        for p in ((a, b), (b, a)):
            feld(N, *p, 3.38, H + .02, 'bunt', vor=.13)
        rg(N, a, b, 3.36, H + .04, .22, 'lack')
        rg(N, a, b, H + .04, H + .18, .50, 'lack', lang=.3)
        feld(N, a, b, H + .18, H + 1.6, 'lack')
        if st == 0:
            F, L = rahmen(a, b)
            for u0, u1 in zip(X, X[1:]) if L > 5 else zip(Y, Y[1:]):
                u = (u0 + u1) / 2
                froschbein(N, (F[0] - F[3] * u, F[1] + F[2] * u, F[2], F[3]), 1.15, .42, H + .18, 'gruen', 'bunt')
    N.flaeche([(X[1], Y[-1], H), (X[2], Y[-1], H), (X[2], Y[0], H), (X[1], Y[0], H)], 'rot')
    if st < 2:  # offene Torflügel
        for s in (-1, 1):
            N.quader(s * 1.42 - .05, -.05, .25, s * 1.42 + .05, 1.5, 3.3, 'lack')
        N.quader(-1.65, -.16, 3.25, 1.65, .16, 3.6, 'lack')
    konsolkranz(N, X, Y, H + .18, 1, st, sp=.42, m=.30, hs=.30, gold=None, rippen=False, quer=.55, weiss='bunt', whoch=.02)
    D = Dach(N, st, 6.5, 4.75, 5.55, 2.75, 'kirizuma', ein=1.5, hohl=.30, auf=.32, lauf=4.5, ue=2.5)
    D.decke().rippen().traufe(leiste='goldfirst', koepfe='koepfe', holz='rot', sp=.30, unter='rot', echt=(0, 2) if st == 0 else False, w=.09, h=.10)
    D.firste(hb=.40, hh=.60, gb=.26, gh=.24, ende=.12)
    _firstzier(D, N, st)
    D.giebel(feld='bunt', holz='lack', brett=.5, zier='gold', unter='rot')
    zt = lambda y: D.P(0, 5.0, D.B - abs(y), -.2)[2]
    for s in (-1, 1):
        ys = [-2.2, -1.1, 0., 1.1, 2.2]
        p = [(s * 5.0, -2.2, H + .9), (s * 5.0, 2.2, H + .9)] + [(s * 5.0, y, zt(y)) for y in ys[::-1]]
        N.flaeche(p if s > 0 else p[::-1], 'bunt')
        x0, x1 = sorted((s * 4.0, s * 5.0))
        N.quader(x0, -2.2, H + .85, x1, 2.2, H + 1.05, 'lack')
        for y in (-2.2, 2.2):  # Schürze zwischen Wand und Giebel
            f = [(x0, y, H + 1.), (x1, y, H + 1.), (x1, y, zt(y) + .1), (x0, y, zt(y) + .1)]
            N.flaeche(f if y < 0 else f[::-1], 'lack')
        # rote Mauer mit kleinem Ziegeldach
        x0, x1 = sorted((s * 4.2, s * 13.5))
        N.quader(x0, -.28, UNTEN, x1, .28, .55, 'stein', ohne='u')
        N.quader(x0, -.16, .55, x1, .16, 2.55, 'lack', ohne='uo')
        for y in (-1, 1):
            f = [(x0, y * .85, 2.45), (x1, y * .85, 2.45), (x1, 0., 3.05), (x0, 0., 3.05)]
            N.flaeche(f if y < 0 else f[::-1], 'ziegel')
            f = [(x0, y * .85, 2.38), (x1, y * .85, 2.38), (x1, y * .85, 2.46), (x0, y * .85, 2.46)]
            N.flaeche(f if y < 0 else f[::-1], 'goldfirst')
            f = [(x0, y * .85, 2.38), (x0, y * .1, 2.6), (x1, y * .1, 2.6), (x1, y * .85, 2.38)]
            N.flaeche(f if y < 0 else f[::-1], 'rot')
        N.quader(x0, -.13, 3.0, x1, .13, 3.24, 'first', ohne='u')
        f = [(s * 13.5, -.85, 2.38), (s * 13.5, .85, 2.38), (s * 13.5, .85, 2.46), (s * 13.5, 0., 3.05), (s * 13.5, -.85, 2.46)]
        N.flaeche(f if s > 0 else f[::-1], 'lack')
        for i in range(6) if st == 0 else ():
            x = s * (4.6 + i * 1.75)
            N.quader(x - .10, -.21, .55, x + .10, .21, 2.5, 'lack', ohne='uo')
    return N


OMOTE = (36.756935, 139.599392, 350.)


def omotemon(lib, aus):
    M = MalA('nikko-omotemon', lib, aus, name='Omotemon, Toshogu in Nikko', gross=1.4, atlas=(2048, 1024, 512))
    nikkofarben(M)
    _figurfarben(M)
    M.farbton('fels', (.10, .10, .085), rau=.9, schmutz=.3, var=.3, streifen=0, kante=0, dichte=.6)
    for st in (0, 1, 2):
        M.stufe(st, _omotemon(M, st), kaefig=(.06, .3, .8)[st])
    w = welt(*OMOTE)
    M.fertig(*OMOTE, name_lokal='日光東照宮 表門', deckt=['nikko-omotemon'], sicht=1500, enge=[{'a': [0, -3.4], 'b': [0, 3.4], 'frei': 1.35, 'hoch': 3.2}], grund=[w(x, y) for x, y in ((-13.7, -1.), (-6.4, -1.), (-6.4, -4.8), (6.4, -4.8), (6.4, -1.), (13.7, -1.), (13.7, 1.), (6.4, 1.), (6.4, 4.8), (-6.4, 4.8), (-6.4, 1.), (-13.7, 1.))])


def _yomeimon(M, st):
    """Yomeimon: zwei Geschosse, zwölf weiße Säulen mit Spiralrelief, weiße Drachen- und Löwenköpfe, schwarz-goldene Konsolen in drei und vier Stufen, bunter Umgang, Dach mit gewölbten Traufen an allen vier Seiten"""
    N = M.netz('yomeimon%d' % st)
    rg = riegel if st < 2 else nix
    X, Y, H, zs = (-3.55, -1.45, 1.45, 3.55), (-2.15, 0., 2.15), 3.35, 1.6
    N.quader(-6.6, -3.4, UNTEN, 6.6, 3.4, zs, 'stein', ohne='u')
    treppe(N, (0., -3.4, 0, -1), 5.4, 2.6, 0., zs, st, wange=.4)
    H += zs
    for x in X:
        for y in Y:
            saeule(N, x, y, zs, H, .21, st, mat='guri', fuss='gold' if st == 0 else None, fh=.4)
    for s in (-1, 1):
        x0, x1 = sorted((s * X[2], s * X[3]))
        for a, b, art in (((x0, Y[0]), (x1, Y[0]), 'vorn'), ((x1, Y[-1]), (x0, Y[-1]), 'vorn'), ((s * X[3], -s * Y[-1]), (s * X[3], s * Y[-1]), 'wand'), ((s * X[2], s * Y[-1]), (s * X[2], -s * Y[-1]), 'wand')):
            rg(N, a, b, zs + .1, zs + .32, .22, 'gold')
            if art == 'vorn':
                staebe(N, a, b, zs + .32, zs + .78, 'goldfirst', st, t=.12, d=.04, dahinter='guri')
                feld(N, a, b, zs + .78, zs + 1.12, 'guri')
                rg(N, a, b, zs + 1.10, zs + 1.20, .2, 'gold')
            else:
                for p in ((a, b), (b, a)):
                    feld(N, *p, zs + .1, H, 'guri', vor=.02)
        feld(N, (x0, -.1), (x1, -.1), zs, H, 'goldlack')
        feld(N, (x1, .1), (x0, .1), zs, H, 'goldlack')
        steinloewe(N, s * 2.5, -1.0, zs + .55, 1.5, st, -1, 'gold')
        steinloewe(N, s * 2.5, 1.0, zs + .55, 1.5, st, 1, 'gold')
    r1 = ring(X[-1], Y[-1])
    for a, b in kanten(r1):  # weißer Balken mit Schnitzwerk, Köpfe über den Säulen
        for p in ((a, b), (b, a)):
            feld(N, *p, H - .52, H, 'guri', vor=.15)
        rg(N, a, b, H - .60, H - .52, .36, 'gold')
        F, L = rahmen(a, b)
        for u in (X if L > 5 else Y) if st == 0 else ():
            G = (F[0] - F[3] * u + F[2] * .2, F[1] + F[2] * u + F[3] * .2, F[2], F[3])
            quaderz(N, G, -.21, .21, 0, .34, H - .50, H - .02, 'weiss', 'h')
            quaderz(N, G, -.14, .14, .34, .56, H - .46, H - .20, 'weiss', 'h')
            for k in (-1, 1):
                quaderz(N, G, k * .19 - .06, k * .19 + .06, .02, .22, H - .10, H + .14, 'weiss', 'uh')
        feld(N, a, b, H, H + 1.5, 'goldlack')
    N.flaeche([(X[1], Y[-1], H - .02), (X[2], Y[-1], H - .02), (X[2], Y[0], H - .02), (X[1], Y[0], H - .02)], 'schwarz')
    v, zp = konsolkranz(N, (X[0], (X[0] + X[1]) / 2, X[1], 0., X[2], (X[2] + X[3]) / 2, X[3]), (Y[0], Y[0] / 2, 0., Y[2] / 2, Y[2]), H, 2, st, sp=.34, m=.24, hs=.27, holz='goldfirst', mat='goldlack', weiss='gold', gold='gold' if st == 0 else None, whoch=.05, quer=.40, rippen=False, leicht=True)
    zb = H + 1.35  # Umgang mit bunten Feldern
    bx, by = X[-1] + .98, Y[-1] + .98
    N.quader(-bx, -by, zb - .18, bx, by, zb, 'schwarz', ohne='')
    for a, b in kanten(ring(bx, by)):
        feld(N, a, b, zb - .14, zb - .03, 'gold', vor=.012, plan=False)
        a_, b_ = [(q[0] * (1 - .1 / bx), q[1] * (1 - .1 / by)) for q in (a, b)]
        for p in ((a_, b_), (b_, a_)):
            feld(N, *p, zb + .10, zb + .50, 'bunt', vor=.03)
    gelaender(N, ring(bx - .08, by - .08), zb, .66, st, mat='schwarz', pf=1.1, spitze='gold')
    X2, Y2, H2 = (-3.2, -1.35, 1.35, 3.2), (-1.85, 0., 1.85), zb + 1.12
    for x in X2:
        for y in Y2:
            if max(abs(x) - X2[-1], abs(y) - Y2[-1]) > -.01:
                saeule(N, x, y, zb, H2, .19, st, mat='guri', fuss=None, kissen=False, n=(9, 5, 4)[st])
    for a, b in kanten(ring(X2[-1], Y2[-1])):
        feld(N, a, b, zb, H2, 'goldlack')
        for p in ((a, b),):
            feld(N, *p, H2 - .46, H2 + .02, 'guri', vor=.20)  # Band der weißen Drachen
        rg(N, a, b, H2 - .54, H2 - .46, .46, 'gold')
        F, L = rahmen(a, b)
        for u in (X2 if L > 5 else Y2) if st == 0 else ():
            G = (F[0] - F[3] * u + F[2] * .2, F[1] + F[2] * u + F[3] * .2, F[2], F[3])
            quaderz(N, G, -.19, .19, 0, .36, H2 - .48, H2 - .02, 'weiss', 'h')
            quaderz(N, G, -.12, .12, .36, .60, H2 - .42, H2 - .18, 'weiss', 'h')
    konsolkranz(N, (X2[0], (X2[0] + X2[1]) / 2, X2[1], -.45, .45, X2[2], (X2[2] + X2[3]) / 2, X2[3]), (Y2[0], Y2[0] / 2, 0., Y2[2] / 2, Y2[2]), H2, 3, st, sp=.36, m=.24, hs=.26, holz='goldfirst', mat='goldlack', weiss='gold', gold='gold' if st == 0 else None, whoch=.05, quer=.36, rippen=False, leicht=True)
    D = Dach(N, st, 6.3, 5.0, H2 + 1.55, 2.95, 'irimoya', dg=2.0, ein=.6, hohl=.34, auf=.62, lauf=4.2, weit=.24, ue=3.1, stark=2.2)
    D.welle, D.mager = {0: (2.5, 1.05), 2: (2.5, 1.05), 1: (1.7, .75), 3: (1.7, .75)}, st == 1
    D.decke().rippen().traufe(leiste='goldfirst', koepfe='koepfe', holz='schwarz', sp=.26, unter='goldlack', echt=False, wulst=True)
    for s in (0, 1, 2, 3):
        D.wellenfeld(s, 'bunt')
    D.firste(hb=.40, hh=.60, gb=.26, gh=.24, ende=.14)
    _firstzier(D, N, st)
    D.giebel(feld='bunt', holz='schwarz', brett=.5, zier='gold', unter='goldlack')
    if st == 0:  # Dämonenkopf auf dem First über der Welle, blaue Namenstafel
        for v in (-1, 1):
            D.oni((0., v * .22, D.P(0, 0., D.D)[2] + .05), 0, v, .9, 1.1, mat='goldfirst')
        quaderz(N, (0., -Y2[-1] - 1.75, 0, -1), -.42, .42, 0, .10, H2 + .35, H2 + 1.55, 'gold', 'h')
        quaderz(N, (0., -Y2[-1] - 1.75, 0, -1), -.32, .32, .10, .12, H2 + .45, H2 + 1.45, 'tafelblau', 'h')
    return N


YOMEI = (36.757706, 139.598751, 359.)


def yomeimon(lib, aus):
    M = MalA('nikko-tosho-gu', lib, aus, name='Yomeimon, Toshogu in Nikko', gross=1.4, atlas=(2048, 1024, 512))
    nikkofarben(M, reihe=.26)
    M.farbton('tafelblau', (.020, .045, .200), rau=.6, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.8)
    for st in (0, 1, 2):
        M.stufe(st, _yomeimon(M, st), kaefig=(.06, .3, .8)[st])
    w = welt(*YOMEI)
    M.fertig(*YOMEI, wikidata='Q696641', name_lokal='日光東照宮 陽明門', deckt=['nikko-tosho-gu', 'yomeimon-nikko-tosho-gu'], sicht=1500, grund=[w(x, y) for x, y in ((-6.8, -3.5), (-5.9, -6.2), (5.9, -6.2), (6.8, -3.5), (6.8, 3.6), (-6.8, 3.6))])


if __name__ == '__main__':
    arbeite(globals(), argumente())
