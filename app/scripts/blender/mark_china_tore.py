# Wahrzeichen Peking, Teil 1: die Tore auf der Mittelachse (Tiananmen, Duanmen). Bauteile in mark_teile_china.py
# Eigene Achsen: Schauseite (Süden) nach -y, z oben, Meter, Nullpunkt Boden in der Mitte. Aufruf: blender -b --factory-startup -P mark_china_tore.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import UNTEN, Gestellt, MalA, arbeite, boden, feld, kanten, quaderz, rahmen, ring, saeule, welt  # noqa: E402
from mark_teile_china import achsen, chinadach, chinafarben, dougong, malbalken, marmorgelaender, sims, sumeru, torsockel, tuerfeld  # noqa: E402


def _saal(N, st, fx, tief, gang, z, hs, r, balken=1.5, dh=1.25, aus=1.5, ueber=2.7, unten=(3.3, 3.2), oben=None, art='irimoya', gangseite=0., wandseite='mauer', hinten='tuer', vorn='tuer', offen=(), first=None, kopf=2.6, dg=4.3, sp=.75, maru=True, nasen=True, rund=(14, 6)):
    """Palasthalle mit doppelter Traufe. fx: Jochbreiten vorn, tief: halbe Tiefe (Säulenachsen), gang: Tiefe des offenen Umgangs vorn und hinten, z: Fußboden, hs: Säulenhöhe bis Unterkante Balken,
    unten: (Tiefe, Anstieg) des unteren Dachs, oben: dict der oberen Halle: x, y (halbe Maße der Wand), h (Wandhöhe über dem unteren Dach), hoch (Anstieg des Dachs), ueber"""
    xs = achsen(fx)
    X, Y = xs[-1], tief
    zb, zd = z + hs, z + hs + balken
    # Säulen
    if st < 2:
        for x in xs:
            for s in (-1, 1):
                saeule(N, x, s * Y, z, zd, r, st, fuss=None, stein='marmor', n=rund[st])
        for s in (-1, 1):
            for y in ((-Y + gang, Y - gang) if not gangseite else (-Y + gang, 0., Y - gang)):
                saeule(N, s * X, y, z, zd, r, st, fuss=None, stein='marmor', n=rund[st])
    # Wände des Kerns
    xi, yi = X - gangseite, Y - gang
    fin = [x for x in xs if abs(x) <= xi + .01]
    for s, art_ in ((-1, vorn), (1, hinten)):
        for a, b in zip(fin, fin[1:]):
            i = fin.index(a)
            A, B = ((a, -yi), (b, -yi)) if s < 0 else ((b, yi), (a, yi))
            k = min(i, len(fin) - 2 - i)
            w = art_[k] if isinstance(art_, (list, tuple)) else art_
            tuerfeld(N, A, B, z, zd, st, 'offen' if (s, k) in offen else w)
        if st < 2:
            for x in fin[1:-1] if not gangseite else fin:
                saeule(N, x, s * yi, z, zd, r * .9, st, fuss=None, kissen=False, n=(rund[0] * 5 // 7, rund[1] - 1)[st])
    for s in (-1, 1):
        A, B = ((s * xi, -s * yi), (s * xi, s * yi))
        if wandseite == 'mauer':
            N.flaeche([(*A, z), (*B, z), (*B, zd), (*A, zd)], 'mauer', plan=N.mal.plan((s, 0, 0)))
            if st == 0:
                quaderz(N, (s * xi, 0., s, 0.), -yi, yi, 0., .08, z, z + .9, 'marmor', 'hu')
        else:
            tuerfeld(N, A, B, z, zd, st, wandseite)
    # Decke des Umgangs, Boden
    N.flaeche([(-X, Y, zd - .1), (X, Y, zd - .1), (X, -Y, zd - .1), (-X, -Y, zd - .1)], 'gruen')
    # Balkenkranz: Malerei je Joch
    for s in (0, 2):
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            A, B = ((a, -Y), (b, -Y)) if s == 0 else ((b, Y), (a, Y))
            malbalken(N, A, B, zb, balken, st, i % 2, vor=r * .75, d=r * 1.5)
    ys = [-Y, -yi, yi, Y] if not gangseite else [-Y, -yi, 0., yi, Y]
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(ys, ys[1:])):
            A, B = ((s * X, a), (s * X, b)) if s > 0 else ((s * X, b), (s * X, a))
            malbalken(N, A, B, zb, balken, st, i % 2, vor=r * .75, d=r * 1.5)
    dougong(N, X + .1, Y + .1, zd, dh, aus, st, sp, nasen)
    # unteres Dach
    zt = zd + dh * .55
    t, h = unten
    ue = ueber
    chinadach(N, st, X + ueber, Y + ueber, zt, h, 'rock', tief=t + ueber, ue=ue, hohl=.30, auf=.75, lauf=5., weit=.35, dick=.16, kopf=0, maru=maru, first=first)
    # obere Halle
    o = oben
    z1 = zt + h
    ox, oy, zo = o['x'], o['y'], z1 + o['h']
    n = len(fx)
    ex = [x * ox / X for x in xs] if o.get('gleich') else achsen([f for f in fx[1:-1]]) if abs(sum(fx[1:-1]) / 2 - ox) < 1.2 else [x * ox / X for x in xs]
    ex = [x * ox / ex[-1] for x in ex]
    N.quader(-ox + .05, -oy + .05, z1 - 1.2, ox - .05, oy - .05, zo, 'rot', ohne='uo')
    bh = o.get('balken', 1.1)
    for s in (0, 2):
        for i, (a, b) in enumerate(zip(ex, ex[1:])):
            A, B = ((a, -oy), (b, -oy)) if s == 0 else ((b, oy), (a, oy))
            malbalken(N, A, B, zo - bh, bh, st, i % 2, vor=.12, d=.1, unten=False)
    for s in (-1, 1):
        m = max(1, round(2 * oy / 7))
        for i in range(m):
            a, b = -oy + 2 * oy * i / m, -oy + 2 * oy * (i + 1) / m
            A, B = ((s * ox, a), (s * ox, b)) if s > 0 else ((s * ox, b), (s * ox, a))
            malbalken(N, A, B, zo - bh, bh, st, i % 2, vor=.12, d=.1, unten=False)
    od = o.get('dh', dh)
    dougong(N, ox + .15, oy + .15, zo, od, aus, st, sp, nasen)
    u = o.get('ueber', ueber)
    chinadach(N, st, ox + u, oy + u, zo + od * .55, o['hoch'], art, ue=u, dg=dg, ein=.9, hohl=.36, auf=.85, lauf=5.5, weit=.4, dick=.16, kopf=kopf, maru=maru, first=first, **o.get('dach', {}))
    if art == 'zelt':
        zk = zo + od * .55 + o['hoch']
        N.dreh([(.75, zk - .25), (.62, zk + .25), (.30, zk + .5), (.42, zk + .8), (.72, zk + 1.25), (.62, zk + 1.75), (.22, zk + 2.1), (0., zk + 2.3)] if st == 0 else [(.6, zk - .2), (.35, zk + .5), (.7, zk + 1.3), (0., zk + 2.3)], 'gold', n=(14, 8, 5)[st])
    return zo


def _rotlaterne(N, x, y, z, r, h, st):
    """Große rote Stofflaterne mit goldenen Kappen und Quaste, hängt mit der Unterkante bei z"""
    n = (14, 6)[st]
    w = [(math.cos(a) , math.sin(a)) for a in ((-1.05, -.6, -.2, .2, .6, 1.05) if st == 0 else (-1.05, 0., 1.05))]
    N.dreh([(r * c, z + h / 2 + h / 2 * s * 1.15) for c, s in w], 'laterne', n=n, mitte=(x, y), zu=False)
    for s in (-1, 1):
        q = [(r * .52, z + h / 2 + s * h * .50), (r * .52, z + h / 2 + s * h * .58)]
        N.dreh(q if s > 0 else q[::-1], 'gold', n=n, mitte=(x, y))
    N.dreh([(r * .10, z - .75), (r * .30, z - .70), (r * .24, z - .04)], 'gold', n=max(5, n // 2), mitte=(x, y), zu=False)


def _palasttor(M, st, laternen=False, brust=True):
    N = M.netz('palasttor%d' % st)
    H = 13.9
    torsockel(N, st, 57.6, 18.1, H, 1.3, [(-25.4, 1.9, 5.4), (-14.2, 2.25, 6.6), (0., 2.65, 8.8), (14.2, 2.25, 6.6), (25.4, 1.9, 5.4)], fuss=1.6)
    # Gesims und Brüstung der Plattform
    r = ring(57.6, 18.1)
    sims(N, r, H - .55, [(0., 0.), (.16, .10), (.16, .32), (.30, .42), (.30, .72), (0., .72)] if st < 2 else [(0., 0.), (.2, .3), (.2, .72), (0., .72)], 'marmor')
    for a, b in kanten(ring(57.3, 17.8)):
        marmorgelaender(N, a, b, H + .15, 1.05, st, sp=1.55, voll=False) if st < 2 else feld(N, a, b, H, H + 1., 'marmor')
    # Hallensockel und Halle
    fx = [6.07] * 4 + [8.52] + [6.07] * 4
    N.quader(-30.3, -15.4, H, 30.3, 15.4, H + .62, 'marmor', ohne='u')
    _saal(N, st, fx, 13.65, 4.1, H + .62, 4.7, .46, balken=1.45, dh=1.15, aus=1.35, ueber=2.65, unten=(3.1, 2.75), dg=4.4, kopf=2.7,
          oben=dict(x=25.5, y=10.55, h=1.35, hoch=7.7, ueber=2.7, balken=.95), offen=())
    if laternen and st < 2:
        xs = [sum(fx[:i]) - sum(fx) / 2 + fx[i] / 2 for i in range(9)]
        for i in (0, 1, 2, 3, 5, 6, 7, 8):
            _rotlaterne(N, xs[i], -13.65 + 1.9, H + 3.35, 1.05, 1.9, st)
    return N


def _tiananmen(M, st):
    return _palasttor(M, st, laternen=True)


TIANANMEN = (39.907338, 116.391264, 358.)


def tiananmen(lib, aus):
    M = MalA('tiananmen', lib, aus, name='Tor des Himmlischen Friedens', gross=3., atlas=(2048, 1024, 512))
    chinafarben(M, mauer=(.36, .062, .056), reihe=.38)
    M.farbton('laterne', (.52, .020, .012), rau=.6, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.8)
    for st in (0, 1, 2):
        M.stufe(st, _tiananmen(M, st), kaefig=(.1, .4, 1.)[st])
    w = welt(*TIANANMEN)
    M.fertig(*TIANANMEN, wikidata='Q83973', name_lokal='天安门', deckt=['tiananmen'], sicht=5000, enge=[{'a': [0, -20.5], 'b': [0, 20.5], 'frei': 2.4, 'hoch': 6.}],
             grund=[w(x, y) for x, y in ring(59.6, 20.1)])


DUANMEN = (39.909002, 116.391181, 358.)


def duanmen(lib, aus):
    """Tor der Aufrichtigkeit: Schwesterbau des Tiananmen eine Hoflänge weiter nördlich, gleiche Maße, ohne Laternen"""
    M = MalA('duanmen', lib, aus, name='Tor der Aufrichtigkeit', gross=3., atlas=(2048, 1024, 512))
    chinafarben(M, mauer=(.36, .070, .056), reihe=.38, glasur=(.42, .190, .064))
    for st in (0, 1, 2):
        M.stufe(st, _palasttor(M, st), kaefig=(.1, .4, 1.)[st])
    w = welt(*DUANMEN)
    M.fertig(*DUANMEN, name_lokal='端门', deckt=['duanmen'], sicht=4000, enge=[{'a': [0, -20.5], 'b': [0, 20.5], 'frei': 2.4, 'hoch': 6.}],
             grund=[w(x, y) for x, y in ring(59.6, 20.1)])


def _block(N, st, x0, x1, y0, y1, h, b, ohne=''):
    """Geböschter Mauerblock mit Marmorfuß; ohne: Seiten v r h l, die an einem anderen Block stehen"""
    e = lambda d: ((x0 - (0 if 'l' in ohne else d), y0 - d), (x1 + (0 if 'r' in ohne else d), y0 - d), (x1 + (0 if 'r' in ohne else d), y1 + (0 if 'h' in ohne else d)), (x0 - (0 if 'l' in ohne else d), y1 + (0 if 'h' in ohne else d)))
    u, o = e(b), e(0.)
    for i, k in enumerate('vrhl'):
        if k in ohne:
            continue
        j = (i + 1) % 4
        pl = N.mal.plan((((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[i]))
        N.flaeche([(*u[i], UNTEN), (*u[j], UNTEN), (*u[j], 0.), (*u[i], 0.)], 'mauer', plan=pl)
        N.flaeche([(*u[i], 0.), (*u[j], 0.), (*o[j], h), (*o[i], h)], 'mauer', plan=pl)
        F, L = rahmen(u[i], u[j])
        for v, z0, z1 in ((.30, UNTEN, .42), (.14, .42, 1.1), (.26, 1.1, 1.5)) if st < 2 else ((.25, UNTEN, 1.5),):
            quaderz(N, F, -L / 2 - .2, L / 2 + .2, 0., v, z0, z1, 'marmor', 'hu')
    N.flaeche([(*o[0], h), (*o[1], h), (*o[2], h), (*o[3], h)], 'grau')


def _zinnen(N, a, b, z, st):
    """Niedrige graue Zinnenmauer auf der Mauerkrone (außen rechts)"""
    F, L = rahmen(a, b)
    if st:
        return quaderz(N, F, -L / 2, L / 2, -.45, 0.12, z - .25, z + 1.05, 'grau', 'u')
    quaderz(N, F, -L / 2, L / 2, -.45, .14, z - .30, z + .62, 'grau', 'u')
    n = max(1, round(L / 2.1))
    for i in range(n):
        u = -L / 2 + L * (i + .5) / n
        quaderz(N, F, u - .68, u + .68, -.42, .10, z + .62, z + 1.12, 'grau', 'u')


WX, WA, WV, WY, WS, WH = 62.5, 40., 11., 24.3, -69.3, 12.  # halbe Breite, Innenkante der Arme, Vorderkante des Mittelbaus, seine Mitte, Südende der Arme, Mauerhöhe


def _wumen(M, st):
    """Mittagstor: hufeisenförmige Mauer, in der Mitte die große Halle mit neun Jochen und Walmdach"""
    N = M.netz('wumen%d' % st)
    G = Gestellt(N, 0., WY)
    tx, ty = WX, WY - WV
    torsockel(G, st, tx, ty, WH, 1.0, [(-14.3, 2.25, 5.0), (0., 2.65, 5.6), (14.3, 2.25, 5.0)], fuss=1.5, rahmen_=None, eckig=True, mat='mauer')
    for x, w, h in ((-14.3, 2.25, 5.0), (0., 2.65, 5.6), (14.3, 2.25, 5.0)):  # gelb glasierter Sturz über den eckigen Öffnungen
        quaderz(G, (x, -ty - 1.0 * (1 - h / WH), 0., -1.), -w - .75, w + .75, -.2, .28, h, h + .62, 'rand', 'h')
        quaderz(G, (x, -ty - 1.0 * (1 - h / WH), 0., -1.), -w - .95, w + .95, -.2, .42, h + .62, h + .82, 'rand', 'h')
    for s in (-1, 1):
        _block(N, st, *sorted((s * WA, s * WX)), WS, WV, WH, 1.0, ohne='h')
    ecke = [(-WX, WS), (-WA, WS), (-WA, WV), (WA, WV), (WA, WS), (WX, WS), (WX, WY + ty), (-WX, WY + ty)]
    for a, b in kanten(ecke):
        _zinnen(N, a, b, WH, st)
    # Sockel und Geländer der Halle
    G.quader(-32.6, -14.9 + 1.2, WH, 32.6, 13.3, WH + 1.2, 'marmor', ohne='u') if st < 2 else None
    if st < 2:
        for a, b in ((( -32.5, -13.6), (-3., -13.6)), ((3., -13.6), (32.5, -13.6)), ((32.5, -13.6), (32.5, 13.2)), ((32.5, 13.2), (-32.5, 13.2)), ((-32.5, 13.2), (-32.5, -13.6))):
            marmorgelaender(G, a, b, WH + 1.2, 1.0, st, sp=1.6, voll=False)
    _saal(G, st, [6.35] * 4 + [9.2] + [6.35] * 4, 11.2, 3.4, WH + 1.2, 4.75, .45, balken=1.5, dh=1.2, aus=1.4, ueber=2.9, unten=(2.9, 2.5), art='walm', kopf=2.9,
          oben=dict(x=27.1, y=8.3, h=1.5, hoch=8.0, ueber=3.0, balken=1.0, dach=dict(firstl=18.)), vorn=['fenster', 'fenster', 'fenster', 'fenster', 'tuer'])
    if st < 2:  # blaue Namenstafel ohne Schrift unter der oberen Traufe
        quaderz(G, (0., -8.3 - .5, 0., -1.), -1.0, 1.0, .45, .61, 22.9, 25.5, 'gold', '')
        quaderz(G, (0., -8.3 - .5, 0., -1.), -.72, .72, .55, .64, 23.2, 25.2, 'blau', 'h')
    return N


def _wumenfluegel(M, st):
    """Die vier Eckpavillons des Mittagstors mit Zeltdach und goldenem Knauf, dazwischen auf jedem Arm die Galerie mit dreizehn Jochen"""
    N = M.netz('fluegel%d' % st)
    xm = (WX + WA) / 2
    z = WH + .35
    for s in (-1, 1):
        for y in (WS + 11.6, WY + .2):
            G = Gestellt(N, s * xm, y)
            G.quader(-10.4, -10.4, WH, 10.4, 10.4, z, 'marmor', ohne='u') if st < 2 else None
            _saal(G, st, [2.6, 3.9, 5.9, 3.9, 2.6], 9.45, 2.6, z, 4.35, .36, balken=1.15, dh=.95, aus=1.0, ueber=2.35, unten=(2.35, 2.1), art='zelt', gangseite=2.6, wandseite='fenster', vorn='fenster', hinten='fenster', kopf=0,
                  oben=dict(x=7.1, y=7.1, h=1.0, hoch=4.7, ueber=2.05, balken=.7), sp=.80, nasen=False, maru=False, rund=(10, 4), first=dict(zahl=5, tier=.36, gb=.30, gh=.34, hb=.4, hh=.7))
        ya, yb = WS + 11.6 + 10.2, WY + .2 - 10.2
        G = Gestellt(N, s * xm, (ya + yb) / 2, 90.)  # First entlang des Arms
        L = (yb - ya) / 2
        xs = achsen([2 * L / 13] * 13)
        for a, b in zip(xs, xs[1:]):
            for q in (-1, 1):
                A, B = ((a, q * 3.0), (b, q * 3.0)) if q < 0 else ((b, q * 3.0), (a, q * 3.0))
                tuerfeld(G, A, B, z, z + 3.5, st, 'fenster')
                A, B = ((a, q * 4.6), (b, q * 4.6)) if q < 0 else ((b, q * 4.6), (a, q * 4.6))
                malbalken(G, A, B, z + 2.95, .6, st, 0, schmal=False, d=.3)
        if st < 2:
            for x in xs:
                for q in (-1, 1):
                    saeule(G, x, q * 4.6, z, z + 3.55, .22, st, fuss=None, stein='marmor', kissen=False, n=(7, 3)[st])
        G.flaeche([(-L, 4.6, z + 3.5), (L, 4.6, z + 3.5), (L, -4.6, z + 3.5), (-L, -4.6, z + 3.5)], 'gruen')
        D = chinadach(G, st, L, 6.2, z + 3.95, 3.1, 'kirizuma', maru=False, kopf=0, ue=1.6, ein=.3, hohl=.3, auf=0., weit=0., dick=.12)
        W = L
        zf = D.P(0, 0., D.D, .02)[2]
        D.grat([(-W, 0., zf), (W, 0., zf)], .42, .62)
    return N


WUMEN = (39.912261, 116.390985, 358.)  # Mitte der Bauachse, 2 m westlich der Kartenmitte


def wumen(lib, aus):
    M = MalA('meridian-gate', lib, aus, name='Mittagstor', gross=3., atlas=(2048, 1024, 512))
    chinafarben(M, mauer=(.40, .072, .050), reihe=.38)
    M.foto('grau', 'asien_putz', 2.2, einfarbig=True, hell=.27, farbe=(1.03, 1., .96), rau=.95, schmutz=.4, var=.12, streifen=.3, patina=0, kante=.01, dichte=.5)
    for st in (0, 1, 2):
        M.stufe(st, _wumen(M, st), kaefig=(.1, .4, 1.)[st])
    w = welt(*WUMEN)
    M.fertig(*WUMEN, wikidata='Q1140102', name_lokal='午门', deckt=['meridian-gate'], sicht=4000, enge=[{'a': [0, WV - 2], 'b': [0, 39.], 'frei': 2.4, 'hoch': 4.6}],
             grund=[w(x, y) for x, y in ((-63.8, -70.6), (-38.8, -70.6), (-38.8, 9.8), (38.8, 9.8), (38.8, -70.6), (63.8, -70.6), (63.8, 38.9), (-63.8, 38.9))])


def wumenfluegel(lib, aus):
    M = MalA('wumen-fluegel', lib, aus, name='Mittagstor, Pavillons und Galerien', gross=3., atlas=(2048, 1024, 512))
    chinafarben(M, mauer=(.40, .072, .050), reihe=.38)
    for st in (0, 1, 2):
        M.stufe(st, _wumenfluegel(M, st), kaefig=(.1, .4, 1.)[st])
    w = welt(*WUMEN)
    M.fertig(*WUMEN, name_lokal='午门 雁翅楼', deckt=['meridian-gate'], sicht=4000, grund=[w(x, y) for x, y in ((-63.8, -70.6), (-38.8, -70.6), (-38.8, 9.8), (38.8, 9.8), (38.8, -70.6), (63.8, -70.6), (63.8, 38.9), (-63.8, 38.9))])


if __name__ == '__main__':
    arbeite(globals(), argumente())
