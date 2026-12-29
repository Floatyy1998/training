# Wahrzeichen Ostasien, Tokio und Kyoto. Bauteile in mark_teile_asien.py. Eigene Achsen je Bau: Schauseite nach -y, z oben, Meter
# Aufruf: blender -b --factory-startup -P mark_asien.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente, umriss  # noqa: E402
from mark_teile_asien import (BILD, UNTEN, Dach, MalA, arbeite, boden, arm, farben, feld, froschbein, gelaender, kanten, konsole, laterne, quaderz, rahmen, regenbogen, riegel, ring, rostrum, saeule, spitze, staebe,  # noqa: E402,F401
                              konsolkranz, pagode, steinlaterne, treppe, vordach, welt,
                              bildfeld, namenstafel, schriftfarben, schriftlaterne)


from mark_figuren_asien import drachengott, waechter  # noqa: E402


# ---------- Senso-ji: Kaminarimon ----------
def _figurfarben(M):
    M.farbton('hautrot', (.150, .085, .052), rau=.6, schmutz=.35, var=.12, streifen=0, kante=.004, dichte=.8)
    M.farbton('hautgrau', (.27, .30, .235), rau=.6, schmutz=.35, var=.12, streifen=0, kante=.004, dichte=.8)
    M.farbton('haar', (.035, .03, .028), rau=.8, schmutz=.3, var=.2, streifen=0, kante=.004, dichte=.7)
    M.farbton('tuch', (.105, .145, .115), rau=.7, schmutz=.35, var=.2, streifen=0, kante=.004, dichte=.8)
    M.farbton('schal', (.26, .235, .165), rau=.8, schmutz=.3, var=.12, streifen=0, kante=.004, dichte=.7)


def maschendraht(N, a, b, z0, z1, st, vor=0.):
    """Feiner Maschendraht vor den Figuren (nur ganz nah; die Löcher rechnet die Seite)"""
    if st:
        return
    F, L = rahmen(a, b)
    P = lambda u, z: (F[0] - F[3] * u + F[2] * vor, F[1] + F[2] * u + F[3] * vor, z)
    N.flaeche([P(-L / 2, z0), P(L / 2, z0), P(L / 2, z1), P(-L / 2, z1)], 'draht', uv=[(0, z0 * .8), (L, z0 * .8), (L, z1 * .8), (0, z1 * .8)])


def drahtfarbe(M):
    M.foto('draht', 'asien_putz', 1., einfarbig=True, hell=.20, farbe=(.98, 1., 1.03), schmutz=0, var=0, streifen=0, patina=0, kante=0, dichte=.3, rau=.6, gitter=(2, .075, .0042, 0.))


def fern(st):
    """Riegel und gewölbte Balken: ganz fern entfallen sie, ein schlichtes Feld genügt"""
    if st < 2:
        return riegel, regenbogen
    return (lambda *a, **k: None), (lambda N, a, b, z0, z1, d, mat, zier=None, vor=0.: [feld(N, *p, z0 + .15, z1, mat, plan=False) for p in ((a, b), (b, a))])


def _kaminarimon(M, st):
    """Achtpfostentor mit Satteldach: drei Felder breit, in der Mitte die große rote Laterne, in den Seitenfeldern Wächter hinter grünen Latten"""
    riegel, regenbogen = fern(st)
    N = M.netz('kaminarimon%d' % st)
    X, Y, H = (-5.7, -2.65, 2.65, 5.7), (-3.3, 0., 3.3), 5.85
    for x in X:
        for y in Y:
            saeule(N, x, y, 0., H, .33, st, fuss='bronze' if abs(x) < 3 else None)
    N.quader(X[0] - .1, Y[0] - .1, UNTEN, X[1] + .1, Y[2] + .1, .28, 'stein', ohne='u')
    N.quader(X[2] - .1, Y[0] - .1, UNTEN, X[3] + .1, Y[2] + .1, .28, 'stein', ohne='u')
    # Riegel und Felder: vorn und hinten offen mit Latten, außen und zur Durchfahrt geschlossene rote Wände
    innen = 'rot'
    for (a, b), art in [(k, 'offen') for k in (((X[0], Y[0]), (X[1], Y[0])), ((X[2], Y[0]), (X[3], Y[0])))] + [(k, 'hinten') for k in (((X[3], Y[2]), (X[2], Y[2])), ((X[1], Y[2]), (X[0], Y[2])), ((X[1], Y[1]), (X[1], Y[2])), ((X[2], Y[2]), (X[2], Y[1])))] + \
                       [(k, 'wand') for k in (((X[3], Y[0]), (X[3], Y[1])), ((X[3], Y[1]), (X[3], Y[2])), ((X[0], Y[2]), (X[0], Y[1])), ((X[0], Y[1]), (X[0], Y[0])))] + \
                       [(k, 'gang') for k in (((X[1], Y[0]), (X[1], Y[1])), ((X[2], Y[1]), (X[2], Y[0])))]:
        riegel(N, a, b, 5.5, H, .34, 'lack')
        riegel(N, a, b, 4.75, 5.1, .30, 'lack')
        riegel(N, a, b, .28, .75, .30, 'lack', ohne='u')
        if art == 'wand':
            for s in (1, -1):
                feld(N, *((a, b) if s > 0 else (b, a)), .75 if st < 2 else .28, 4.75 if st < 2 else H, 'lack' if s > 0 else innen, vor=.05)
                if s > 0 and st < 2:
                    feld(N, a, b, 5.1, 5.5, 'lack', vor=.05)
            if st == 0:
                for z in (2.0, 3.4):
                    riegel(N, a, b, z, z + .2, .22, 'lack')
            continue
        riegel(N, a, b, 1.75, 2.1, .30, 'lack')
        maschendraht(N, a, b, 2.1, 4.75, st)
        if art == 'hinten':  # zur Tempelseite: rote Bretterwand bis Brusthöhe, darüber die offene Nische
            feld(N, a, b, .75, 1.75, 'lack', vor=.05)
            feld(N, a, b, 5.1, 5.5, 'lack', vor=.05)
            continue
        staebe(N, a, b, 5.1, 5.5, 'gruen', st, t=.14, d=.045, dahinter='dunkel')
        staebe(N, a, b, .75, 1.75, 'gruen', st, t=.16, d=.05, dahinter='dunkel')
        if st == 0:
            F, L = rahmen(a, b)
            n = round(L / .17)
            for i in range(n):  # Spitzen der oberen Latten
                u = -L / 2 + L * (i + .5) / n
                quaderz(N, F, u - .035, u + .035, -.03, .03, 2.1, 2.52, 'gruen', 'uoh')
        elif art == 'offen':
            feld(N, a, b, 2.1, 2.45, 'gruen', plan=False)
    for x0, x1 in ((X[0], X[1]), (X[2], X[3])):  # Rückwand zwischen vorderem und hinterem Wächterraum, Decke, Boden
        for s in (1, -1):
            a, b = ((x0, s * -.04), (x1, s * -.04)) if s > 0 else ((x1, .04), (x0, .04))
            feld(N, a, b, .28, H, innen)
        N.flaeche([(x0, Y[2], 5.12), (x1, Y[2], 5.12), (x1, Y[0], 5.12), (x0, Y[0], 5.12)], 'dunkel')
    # Durchfahrt: gewölbte Balken vorn, in der Mitte und hinten, Decke mit Balken
    for y in Y:
        regenbogen(N, (X[1] + .3, y), (X[2] - .3, y), 5.05, 5.75, .36, 'lack', zier=None if y == 0 else 'weiss' if st == 0 else None)
    zd = H + .02
    N.flaeche([(X[1], Y[2], zd), (X[2], Y[2], zd), (X[2], Y[0], zd), (X[1], Y[0], zd)], 'rot', plan=M.plan((0, 0, -1)))
    if st == 0:
        for k in range(1, 8):
            x = X[1] + (X[2] - X[1]) * k / 8
            N.quader(x - .06, Y[0], zd - .12, x + .06, Y[2], zd, 'rot', ohne='osn')
        for k in range(1, 10):
            y = Y[0] + (Y[2] - Y[0]) * k / 10
            N.quader(X[1], y - .05, zd - .09, X[2], y + .05, zd, 'rot', ohne='oew')
    # Konsolen, weiße Felder mit Stützen und Froschbein über der Mitte
    zk = H + .02
    ze = 0.
    for s, y in ((-1, Y[0]), (1, Y[2])):
        for x in X:
            _, ze = konsole(N, (x, y, 0, s), zk, 1, st, sp=.45, m=.34, hs=.31)
        for i in range(3):
            a, b = ((X[i], y), (X[i + 1], y)) if s < 0 else ((X[i + 1], y), (X[i], y))
            feld(N, a, b, zk, ze + .5, 'weiss')
            F, L = rahmen(a, b)
            if st < 2:
                for u in (0,) if i != 1 else (-.85, .85):
                    quaderz(N, F, u - .10, u + .10, 0, .10, zk, ze, 'rot', 'hou')
            if i == 1 and st == 0 and s > 0:
                froschbein(N, F, 1.35, .72, zk, 'rot', 'gruen', v=.14)
        riegel(N, (-8.2, y + s * .45), (8.2, y + s * .45), ze, ze + .26, .24, 'lack')
        riegel(N, (-6.3, y), (6.3, y), ze, ze + .26, .24, 'lack')
    # Schmalseiten: weiße Felder bis unter das Giebeldach
    for s, x in ((1, X[3]), (-1, X[0])):
        for i in range(2):
            a, b = ((x, Y[i]), (x, Y[i + 1])) if s > 0 else ((x, Y[i + 1]), (x, Y[i]))
            feld(N, a, b, zk, ze + .5, 'weiss')
            if st < 2:
                quaderz(N, rahmen(a, b)[0], -.10, .10, 0, .10, zk, ze + .3, 'rot', 'hou')
        if st < 2:
            konsole(N, (x, 0, s, 0), zk, 0, st, m=.34)
    # Dach
    D = Dach(N, st, 8.7, 6.3, 6.58, 4.55, 'kirizuma', ein=3.15, hohl=.36, auf=.44, lauf=7., ue=3.05, stark=2.3)
    D.decke().rippen()
    D.traufe(leiste='weiss', sp=.36, echt=True, w=.12, h=.13, n2=.38, wulst=True)
    D.firste(hb=.42, hh=.36, gb=.30, gh=.30, ende=.24, fallend=.5)
    D.giebel(feld='weiss', brett=.55)
    # Giebelfeld über den Endsäulen: Dreieck mit Stützen
    for s in (-1, 1):
        x = s * 5.62
        zt = lambda y: D.P(0, x, D.B - abs(y), -.24)[2]
        ys = [-3.3 + 6.6 * k / 8 for k in range(9)]
        p = [(x, -3.3, ze + .2), (x, 3.3, ze + .2), (x, 4.0, ze + .55), (x, 4.0, zt(4.0))] + [(x, y, zt(y)) for y in ys[::-1]] + [(x, -4.0, zt(4.0)), (x, -4.0, ze + .55)]
        N.flaeche(p if s > 0 else p[::-1], 'weiss', plan=M.plan((s, 0, 0)))
        if st < 2:
            for z0, z1, w in ((ze + .28, ze + .58, 3.4), (ze + 1.55, ze + 1.8, 2.0)):
                quaderz(N, (x, 0, s, 0), -w, w, 0, .22, z0, z1, 'lack', 'h')
            for y, z0, z1 in ((-1.5, ze + .58, ze + 1.55), (1.5, ze + .58, ze + 1.55), (0, ze + .58, ze + 1.55), (0, ze + 1.8, zt(0))):
                quaderz(N, (x, y, s, 0), -.13, .13, 0, .16, z0, z1, 'lack', 'hou')
        for y, z in ((-3.75, ze), (0, zt(0) - .28), (3.75, ze), (-1.9, zt(1.9) - .25), (1.9, zt(1.9) - .25)):  # Pfetten, die das weite Giebeldach tragen
            quaderz(N, (x, y, s, 0), -.12, .12, 0, 2.75, z, z + .26, 'lack', 'h')
            if st == 0:
                quaderz(N, (x, y, s, 0), -.13, .13, 2.75, 2.78, z - .01, z + .27, 'gold', 'h')
    # Laterne 雷門 (hinten 風雷神門) und Namenstafel 金龍山 (von rechts nach links)
    schriftlaterne(N, 0., -1.75, 2.1, 1.62, 3.8, st, BILD['raimon'], BILD['furai'], seile=((X[1] + .30, Y[0] + .1, 2.55), (X[2] - .30, Y[0] + .1, 2.55), (X[1] + .30, Y[1], 2.55), (X[2] - .30, Y[1], 2.55)))
    namenstafel(N, (0., Y[0] - .36, 0, -1), 2.5, H - .10, 1.04, st, 'tafel', BILD['kinryuzan'], neig=.20)
    # Die vier Götter in den Nischen stehen als eigenes Modell darin (mark_asien_goetter.py)
    if st == 0:
        for x in X:  # kleine weiße Lampen an den Säulen
            quaderz(N, (x, Y[0], 0, -1), -.09, .09, .30, .46, 4.45, 4.85, 'weiss', 'h')
    return N


KAMINARI = (35.711133, 139.796368, 5.2)


def kaminarimon(lib, aus):
    M = MalA('kaminarimon', lib, aus, name='Kaminarimon', gross=1.4, atlas=(2048, 1024, 512))
    farben(M, rot=(.42, .060, .026), zhell=.17, reihe=.38)
    schriftfarben(M, 'raimon', 'tafel', 'zierde', 'drache')
    drahtfarbe(M)
    for st in (0, 1, 2):
        M.stufe(st, _kaminarimon(M, st), kaefig=(.08, .35, .8)[st])
    w = welt(*KAMINARI)
    M.fertig(*KAMINARI, wikidata='Q2378708', name_lokal='雷門', deckt=['kaminarimon'], sicht=1500, enge=[{'a': [0, -5.2], 'b': [0, 5.2], 'frei': 2.3, 'hoch': 2.05}], grund=[w(x, y) for x, y in ring(9.2, 6.8)],
             weg=[[w(x, y) for x, y in ((3., -17.), (11., -17.), (11., -6.5), (3., -6.5))]])  # vor dem rechten Joch steht laut Karte ein Häuschen: ohne diese Fläche verdeckt ein Wohnblock das Tor


# ---------- Senso-ji: Hozomon ----------
def _kleinlaterne(N, x, y, z, r, h, st):
    """Kleine schwarze Hängelaterne mit goldenen Rippen und Kappen"""
    n = (16, 10, 6)[st]
    pr = [(r * .62, z + h * .14), (r * .92, z + h * .28), (r, z + h * .48), (r * .93, z + h * .68), (r * .66, z + h * .82)]
    N.dreh(pr if st < 2 else pr[::2], 'schwarz', n=n, mitte=(x, y), zu=False)
    N.dreh([(r * .50, z), (r * .70, z + h * .02), (r * .60, z + h * .06), (r * .74, z + h * .12), (r * .64, z + h * .15)], 'gold', n=n, mitte=(x, y))
    N.dreh([(r * .68, z + h * .81), (r * .78, z + h * .84), (r * .52, z + h * .90), (r * .56, z + h * .93), (r * .20, z + h)], 'gold', n=n, mitte=(x, y), zu=False)
    if st == 0:
        for k in range(8):
            w = 2 * math.pi * (k + .5) / 8
            c, s = math.cos(w), math.sin(w)
            for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
                p = lambda q, zz, t: (x + c * (q + .02) - s * t, y + s * (q + .02) + c * t, zz)
                N.flaeche([p(r0, z0, -.035), p(r0, z0, .035), p(r1, z1, .035), p(r1, z1, -.035)], 'gold')


def _metalllaterne(N, x, y, z, r, h, st):
    """Sechseckige Kupferlaterne: gewölbte schwarze Felder zwischen goldenen Rippen, vorn und hinten das goldene Schriftbild, seitlich Zeilen; oben und unten geschweifte Wolkenkränze, von unten eine goldene Lotosblüte"""
    m = (6, 4, 2)[st]
    zu, zo = z + h * .19, z + h * .81
    ts = [k / m for k in range(m + 1)]
    pr = [(r * (.52 + .08 * t + .46 * math.sin(math.pi * t) ** .62), zu + (zo - zu) * t) for t in ts]
    e = [(math.cos(math.radians(60 * k)), math.sin(math.radians(60 * k))) for k in range(7)]  # Kanten; Felder mit Mitte bei 30 + 60 k Grad, also auch genau vorn und hinten
    P = lambda k, q, zz: (x + e[k][0] * q, y + e[k][1] * q, zz)
    kranz = lambda k, p, mat: [N.flaeche([P(k, a, za), P(k + 1, a, za), P(k + 1, b, zb), P(k, b, zb)], mat) for (a, za), (b, zb) in zip(p, p[1:])]
    for k in range(6):
        u0, u1, v0, v1 = BILD['uogashi'] if k in (1, 4) else BILD['zeilen']
        for i in range(m):
            (a, za), (b, zb) = pr[i], pr[i + 1]
            ua, ub = u1 + (u0 - u1) * ts[i], u1 + (u0 - u1) * ts[i + 1]
            N.flaeche([P(k, a, za), P(k + 1, a, za), P(k + 1, b, zb), P(k, b, zb)], 'kobuna', uv=[(ua, v0), (ua, v1), (ub, v1), (ub, v0)])
        kranz(k, [(r * .44, z + h * .135), (r * .44, zu)] if st else [(r * .44, z + h * .12), (r * .47, z + h * .13), (r * .47, z + h * .18), (r * .54, zu)], 'gold')
        kranz(k, [(r * .58, zo), (r * .42, zo + h * .02), (r * .42, zo + h * .08)], 'gold')
        if st < 2:  # ausgestellte Kränze, unten hängend, oben wie eine Krone
            kranz(k, [(r * .62, z + h * .005), (r * .56, z + h * .05), (r * .42, z + h * .135)], 'schwarz')
            kranz(k, [(r * .42, zo + h * .08), (r * .55, zo + h * .13), (r * .60, h + z)], 'schwarz')
            N.flaeche([P(k + 1, r * .55, zo + h * .13), P(k, r * .55, zo + h * .13), P(k, r * .60, z + h), P(k + 1, r * .60, z + h)], 'schwarz')
        if st == 0:
            for (a, za), (b, zb) in zip(pr, pr[1:]):  # Rippe auf der Kante
                c, s = e[k]
                g = lambda q, zz, t, d: (x + c * (q + d) - s * t, y + s * (q + d) + c * t, zz)
                for t0, d0, t1, d1 in ((-.035, -.015, 0, .028), (0, .028, .035, -.015)):
                    N.flaeche([g(a, za, t0, d0), g(a, za, t1, d1), g(b, zb, t1, d1), g(b, zb, t0, d0)], 'gold')
            # Wolkenränder: je Seite drei goldene Bögen, unten hängend, oben stehend
            (c0, s0), (c1, s1) = e[k], e[k + 1]
            for q, zk, r0, auf in ((r * .635, z + h * .010, 1., -1), (r * .605, z + h * .985, 1., 1)):
                L = q
                for j in range(3):
                    m0, w = (j + .5) / 3, L / 3 * .5
                    um = [(m0 * L + math.cos(math.pi * i / 4) * w, math.sin(math.pi * i / 4) * w * (.9 if j == 1 else .6)) for i in range(5)]
                    inn = [(m0 * L + math.cos(math.pi * i / 4) * w * .55, math.sin(math.pi * i / 4) * w * (.9 if j == 1 else .6) * .55) for i in range(5)]
                    Q = lambda p: (x + c0 * q + (c1 - c0) * p[0], y + s0 * q + (s1 - s0) * p[0], zk + auf * p[1])
                    for i in range(4):
                        v = [Q(um[i]), Q(um[i + 1]), Q(inn[i + 1]), Q(inn[i])]
                        N.flaeche(v if auf > 0 else v[::-1], 'gold', plan=False)
                        N.flaeche(v[::-1] if auf > 0 else v, 'gold', plan=False)
    k = [(e[i][0], e[i][1]) for i in range(6)]
    N.flaeche([(x + c * r * .44, y - s * r * .44, z + h * .125) for c, s in k], 'zierde' if st < 2 else 'gold', uv=[((BILD['lotos'][0] + BILD['lotos'][1]) / 2 + c * .5 * (BILD['lotos'][1] - BILD['lotos'][0]), (BILD['lotos'][2] + BILD['lotos'][3]) / 2 + s * .5 * (BILD['lotos'][3] - BILD['lotos'][2])) for c, s in k] if st < 2 else None)


def _hozomon(M, st):
    """Zweigeschossiges Tor (Romon-Art): fünf Felder, drei Durchfahrten, umlaufendes unteres Dach, Umgang mit rotem Geländer, oben Fußwalmdach"""
    N = M.netz('hozomon%d' % st)
    riegel, regenbogen = fern(st)
    X, Y, H = (-10.5, -6.35, -2.27, 2.27, 6.35, 10.5), (-4.1, 0., 4.1), 6.2
    for x in X:
        for y in Y:
            saeule(N, x, y, 0., H, .44, st, fuss='bronze' if abs(x) < 7 else None, fh=.75, n=(13, 6, 4)[st])
    for x in X if st == 0 else ():  # zwei kleine weiße Lampen je Säule, vorn und hinten
        for y, k in ((Y[0], -1), (Y[-1], 1)):
            for z in (3.35, 5.25):
                N.quader(x - .11, min(y + k * .43, y + k * .60), z, x + .11, max(y + k * .43, y + k * .60), z + .45, 'weiss')
    for s in (-1, 1):  # Wächterräume an beiden Enden
        x0, x1 = sorted((s * X[4], s * X[5]))
        N.quader(x0 - .3, Y[0] - .3, UNTEN, x1 + .3, Y[2] + .3, .30, 'stein', ohne='u')
        for a, b, art in (((x0, Y[0]), (x1, Y[0]), 'offen'), ((x1, Y[2]), (x0, Y[2]), 'wand'), ((s * X[5], -s * Y[2]), (s * X[5], s * Y[2]), 'wand'), ((s * X[4], s * Y[2]), (s * X[4], -s * Y[2]), 'gang')):
            for z0, z1 in ((5.65, H), (4.5, 4.92), (.30, .72)):
                riegel(N, a, b, z0, z1, .40, 'lack')
            if art == 'offen':
                staebe(N, a, b, 4.92, 5.65, 'gruen', st, t=.17, d=.055, dahinter='dunkel')
                riegel(N, a, b, 1.35, 1.65, .30, 'lack')
                maschendraht(N, a, b, 1.65, 4.5, st)
                staebe(N, a, b, .72, 1.35, 'gruen', st, t=.2, d=.06, dahinter='dunkel')
                if st == 0:
                    F, L = rahmen(a, b)
                    for i in range(20):
                        u = -L / 2 + L * (i + .5) / 20
                        quaderz(N, F, u - .045, u + .045, -.03, .03, 1.65, 2.25, 'gruen', 'uoh')
            else:
                feld(N, a, b, .72, 4.5, 'lack', vor=.10)
                feld(N, a, b, 4.92, 5.65, 'lack', vor=.10)
                feld(N, b, a, .30, H, 'lack', vor=.05)
                if st == 0 and art == 'wand':
                    riegel(N, a, b, 2.45, 2.62, .30, 'lack')
        feld(N, (x0, .2), (x1, .2), .3, H, 'dunkel')
        waechter(N, s * (X[4] + X[5]) / 2, -1.9, .32, 4.35, st, 'nio', -s, s * 6., 'hautrot', 'tuch', 'schal', fein=.72)
    for y in Y:  # gewölbte Balken über den drei Durchfahrten
        for i in (1, 2, 3):
            regenbogen(N, (X[i] + .35, y), (X[i + 1] - .35, y), 5.15, H + .02, .42, 'lack', zier='weiss' if st == 0 and y < 0 else None)
    for x in X[1:5]:
        riegel(N, (x, Y[0]), (x, Y[2]), 5.55, 6.05, .34, 'lack')
    zd = H - .02
    N.flaeche([(X[1], Y[2], zd), (X[4], Y[2], zd), (X[4], Y[0], zd), (X[1], Y[0], zd)], 'rot', plan=M.plan((0, 0, -1)))
    if st == 0:
        for k in range(1, 26):
            x = X[1] + (X[4] - X[1]) * k / 26
            N.quader(x - .05, Y[0], zd - .10, x + .05, Y[2], zd, 'rot', ohne='osn')
    # unteres Dach
    v, zp = konsolkranz(N, X, Y, H, 3, st, sp=.46, m=.34, hs=.40, whoch=.80, gold='weiss', plakette='gold')
    if st == 0:
        for i in (1, 2, 3):
            froschbein(N, ((X[i] + X[i + 1]) / 2, Y[0], 0, -1), 1.75, .60, H, 'rot', 'zier', v=.12)
    U = Dach(N, st, 15.6, 9.1, 8.5, 1.8, 'rock', tief=4.25, hohl=.22, auf=.62, lauf=6.2, weit=.25, ue=5.0)
    U.decke().traufe(sp=.40, echt=(0,), fl=.36, n2=.31, w=.13, h=.14)
    U.firste(gb=.30, gh=.26)
    # Umgang
    bx, by = 11.75, 5.35
    zb = 10.5
    N.quader(-bx + .35, -by + .35, zb - .75, bx - .35, by - .35, zb - .2, 'weiss', ohne='uo')
    for a, b in kanten(ring(bx - .35, by - .35)):
        riegel(N, a, b, zb - .36, zb - .2, .22, 'lack')
        if st == 0:
            F, L = rahmen(a, b)
            for k in range(round(L / 2.05) + 1):
                quaderz(N, F, -L / 2 + L * k / round(L / 2.05) - .10, -L / 2 + L * k / round(L / 2.05) + .10, 0, .32, zb - .62, zb - .2, 'rot', 'h')
    N.quader(-bx, -by, zb - .2, bx, by, zb, 'lack')
    if st < 2:
        for a, b in kanten(ring(bx, by)):
            feld(N, a, b, zb - .15, zb - .06, 'weiss', vor=.012, plan=False)
    gelaender(N, ring(bx - .12, by - .12), zb, 1.0, st, pf=1.35)
    # Obergeschoss
    X2, Y2, H2 = (-9.65, -5.9, -2.15, 2.15, 5.9, 9.65), (-3.4, 0., 3.4), 12.85
    for x in X2:
        for y in Y2:
            if abs(x) > 9 or abs(y) > 1:
                saeule(N, x, y, zb, H2, .34, st, fuss=None, kissen=False, n=(9, 5, 4)[st])
    for i, (a, b) in enumerate(kanten(ring(X2[-1], Y2[-1]))):
        feld(N, a, b, zb, H2, 'lack')
        riegel(N, a, b, H2 - .42, H2, .32, 'lack')
        riegel(N, a, b, zb + .02, zb + .3, .30, 'lack')
        lag = X2 if i % 2 == 0 else Y2
        for u0, u1 in zip(lag, lag[1:]) if st == 0 else ():
            F0, _ = rahmen(a, b)
            um = (u0 + u1) / 2
            F = (F0[0] - F0[3] * um, F0[1] + F0[2] * um, F0[2], F0[3])
            quaderz(N, F, -1.0, 1.0, 0, .06, zb + .35, H2 - .5, 'gruen', 'h')
            quaderz(N, F, -.06, .06, .06, .10, zb + .35, H2 - .5, 'rot', 'h')
    v, zp = konsolkranz(N, X2, Y2, H2, 3, st, sp=.46, m=.32, hs=.38, whoch=.74, gold='weiss', plakette='gold')
    D = Dach(N, st, 15.3, 8.7, 14.95, 5.75, 'irimoya', dg=4.0, ein=1.0, hohl=.36, auf=.75, lauf=6.4, weit=.28, ue=4.95)
    D.decke().traufe(sp=.40, echt=(0,), fl=.36, n2=.31, w=.13, h=.14)
    D.firste(hb=.55, hh=.62, gb=.34, gh=.34, ende=.12)
    D.giebel(feld='weiss', brett=.62)
    # Laternen und Tafel
    schriftlaterne(N, 0., Y[0] + .15, 2.45, 1.36, 3.55, st, BILD['kobuna'], BILD['kobuna'], boden='kernholz', seile=((X[2] + .42, Y[0], 2.75), (X[3] - .42, Y[0], 2.75)))
    for x in (-4.31, 4.31):
        _metalllaterne(N, x, Y[0] + .1, 2.75, 1.08, 2.65, st)
    if st < 2:
        namenstafel(N, (0., Y2[0] - 1.0, 0, -1), 1.30, H2 - .30, 2.28, st, 'kobuna', BILD['sensoji'], neig=.10, quer=True)
        for s in (-1, 1):  # Riesensandalen aus Stroh an der Nordseite
            x = s * (X[4] + X[5]) / 2
            um = [(math.cos(R(a)) * .72 * (1 + .12 * math.sin(R(a))), 2.75 + math.sin(R(a)) * 1.85) for a in range(0, 360, 24 if st == 0 else 45)]
            va, vh = Y[2] + .42, Y[2] + .22
            N.flaeche([(x - u, va, z) for u, z in um], 'stroh')
            for i in range(len(um)):
                (u0, z0), (u1, z1) = um[i], um[(i + 1) % len(um)]
                N.flaeche([(x - u0, vh, z0), (x - u1, vh, z1), (x - u1, va, z1), (x - u0, va, z0)], 'stroh')
    return N


HOZO = (35.713934, 139.796656, 5.2)


def hozomon(lib, aus):
    M = MalA('hozomon', lib, aus, name='Hōzōmon', gross=1.8, atlas=(2048, 1024, 512))
    farben(M, rot=(.40, .040, .022), zhell=.30, ziegel=(1.03, 1., .95), reihe=.33, dachbild='asien_titan')
    schriftfarben(M, 'kobuna', 'zierde')
    drahtfarbe(M)
    M.farbton('kernholz', (.085, .046, .032), rau=.7, schmutz=.3, var=.25, streifen=0, kante=.004, dichte=.6)
    _figurfarben(M)
    M.foto('stroh', 'reed_roof_04', 1.2, einfarbig=True, hell=.32, farbe=(1.25, 1., .62), schmutz=.3, var=.1, streifen=.1)
    M.farbton('schwarz', (.018, .017, .016), rau=.35, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.8)
    M.farbton('zier', (.10, .22, .13), rau=.6, schmutz=.4, var=.4, streifen=0, kante=0, dichte=1.5)
    for st in (0, 1, 2):
        M.stufe(st, _hozomon(M, st), kaefig=(.08, .35, .9)[st])
    w = welt(*HOZO)
    M.fertig(*HOZO, wikidata='Q2378896', name_lokal='宝蔵門', deckt=['hozomon'], sicht=2500, enge=[{'a': [0, -6.2], 'b': [0, 6.2], 'frei': 1.8, 'hoch': 2.8}], grund=[w(x, y) for x, y in ring(16., 9.8)])


# ---------- Senso-ji: Haupthalle (Kannon-do) ----------
def _halle(M, st):
    """Riesiges steiles Fußwalmdach über sieben Feldern, vorn über der Freitreppe die verlängerte Dachfläche (Kohai) mit vier Säulen und roter Laterne"""
    N = M.netz('halle%d' % st)
    riegel, regenbogen = fern(st)
    zf, H = 2.7, 9.75
    X, Y = (-17.8, -13.4, -8.6, -2.95, 2.95, 8.6, 13.4, 17.8), (-13.2, -7.9, -2.65, 2.65, 7.9, 13.2)
    # Sockel mit Umgang, Freitreppe
    gx, gy, vy = 20.6, 16., 20.6
    N.quader(-gx, -gy, UNTEN, gx, gy, zf, 'stein', ohne='u')
    N.quader(-10.6, -vy, UNTEN, 10.6, -gy + .1, zf, 'stein', ohne='uh')
    treppe(N, (0., -vy, 0, -1), 9.6, 5.2, 0., zf, st)
    for seite, (a, b) in enumerate(kanten(ring(gx - .15, gy - .15))):
        if seite == 0:
            for p, q in (((-gx + .15, -gy + .15), (-10.6, -gy + .15)), ((10.6, -gy + .15), (gx - .15, -gy + .15))):
                gelaenderstueck(N, p, q, zf, st)
        else:
            gelaenderstueck(N, a, b, zf, st)
    if st < 2:
        for s in (-1, 1):  # Geländer entlang der Treppenwangen
            x = s * 9.75
            for dz, h in ((.95, .10), (.55, .07)):
                p = [(x, -vy, zf + dz), (x, -vy - 5.2, dz)]
                for k in (-1, 1):
                    q = [(x + k * .05, y, z + e) for y, z in ((p[0][1], p[0][2]), (p[1][1], p[1][2])) for e in (0, h)]
                    N.flaeche([q[0], q[2], q[3], q[1]] if k < 0 else [q[2], q[0], q[1], q[3]], 'lack')
                N.flaeche([(x - .05, p[1][1], p[1][2] + h), (x + .05, p[1][1], p[1][2] + h), (x + .05, p[0][1], p[0][2] + h), (x - .05, p[0][1], p[0][2] + h)], 'lack')
            for k in range(6) if st == 0 else ():
                y, z = -vy - 5.2 * k / 5, zf * (1 - k / 5)
                N.quader(x - .06, y - .06, z, x + .06, y + .06, z + 1.1, 'lack', ohne='u')
    # Wände
    for x in X:
        for y in Y:
            if abs(x) > 17 or abs(y) > 13:
                saeule(N, x, y, zf, H, .42, st, fuss='bronze' if st == 0 and y < -13 else None, n=(14, 6, 4)[st])
    for seite, (a, b) in enumerate(kanten(ring(X[-1], Y[-1]))):
        riegel(N, a, b, H - .42, H, .36, 'lack')
        riegel(N, a, b, H - 1.45, H - 1.02, .40, 'lack')
        feld(N, a, b, H - 1.05, H - .40, 'weiss')
        if seite:
            feld(N, a, b, zf, H - 1.3, 'lack')
            riegel(N, a, b, zf, zf + .4, .34, 'lack')
            lag = X if seite == 2 else Y
            F0, L = rahmen(a, b)
            for u0, u1 in zip(lag, lag[1:]) if st < 2 else ():
                um, w = (u0 + u1) / 2, (u1 - u0) / 2 - .55
                F = (F0[0] - F0[3] * um, F0[1] + F0[2] * um, F0[2], F0[3])
                if round(abs(um), 1) % 2 < 1.2 or seite == 2:
                    quaderz(N, F, -w, w, 0, .08, zf + .45, H - 1.5, 'gruen' if abs(um) > 6 else 'dunkel', 'h')
                    if st == 0:
                        for k in (-.5, 0, .5):
                            quaderz(N, F, k * w - .07, k * w + .07, .08, .13, zf + .45, H - 1.5, 'lack', 'hou')
            continue
        for x0, x1 in ((X[0], X[1]), (X[-2], X[-1])):  # vorn außen geschlossen, dazwischen offen ins dunkle Innere
            feld(N, (x0, Y[0]), (x1, Y[0]), zf, H - 1.3, 'lack')
        N.flaeche([(X[1], Y[0] + 3.4, zf), (X[-2], Y[0] + 3.4, zf), (X[-2], Y[0] + 3.4, H), (X[1], Y[0] + 3.4, H)], 'dunkel')
        for x, k in ((X[1], 1), (X[-2], -1)):
            p = [(x, Y[0] + 3.4, zf), (x, Y[0], zf), (x, Y[0], H), (x, Y[0] + 3.4, H)]
            N.flaeche(p[::-1] if k > 0 else p, 'dunkel')
        N.flaeche([(X[1], Y[0] + 3.4, H - 1.4), (X[-2], Y[0] + 3.4, H - 1.4), (X[-2], Y[0], H - 1.4), (X[1], Y[0], H - 1.4)], 'dunkel')
        if st == 0:  # Schwelle, offene Türflügel, kleine Hängelaternen
            riegel(N, (X[1], Y[0]), (X[-2], Y[0]), zf, zf + .22, .4, 'lack')
            for i in range(1, 6):
                for s in (-1, 1):
                    x = (X[i] if s < 0 else X[i + 1]) - s * .52
                    N.quader(x - .06, Y[0] - 1.25, zf + .1, x + .06, Y[0] - .1, H - 1.5, 'gruen', ohne='u')
                if i != 3:
                    _kleinlaterne(N, (X[i] + X[i + 1]) / 2, Y[0] - .9, H - 2.75, .34, 1.0, 1)
    konsolkranz(N, X, Y, H, 2, st, sp=.55, m=.42, hs=.42, whoch=1.15, rippen=False, quer=.85, leicht=False)
    # Dach
    D = Dach(N, st, 24.2, 19.6, 10.75, 16.9, 'irimoya', dg=9.5, ein=1.7, hohl=.42, auf=1.05, lauf=11., weit=.45, ue=6.4, stark=2.2)
    D.decke().rippen(n=4).traufe(sp=.46, echt=(0,), fl=.36, n2=.30, w=.16, h=.18)
    D.firste(hb=.85, hh=1.25, gb=.46, gh=.46, ende=.42, fallend=.5)
    D.giebel(feld='weiss', brett=.95)
    P = vordach(D, 12.1, 3.1, sp=.46, dick=.5)
    # Vorbau: vier Säulen, gerader Balken, Froschbeine
    XV, yv, hv = (-8.6, -2.95, 2.95, 8.6), -19.9, 8.05
    for x in XV:
        saeule(N, x, yv, zf, hv, .43, st, fuss='bronze' if st == 0 else None, fh=.6)
        if st < 2:
            konsole(N, (x, yv, 0, -1), hv, 0, st, m=.44, hs=.42, quer=.95)
            N.quader(x - .17, yv, hv - .1, x + .17, Y[0], hv + .42, 'lack', ohne='sn')
    riegel(N, (XV[0], yv), (XV[-1], yv), hv - .62, hv - .02, .42, 'lack', lang=.9)
    zv = P(0, D.B + yv, 0)[2]
    riegel(N, (-11.6, yv), (11.6, yv), hv + .74, hv + 1.1, .34, 'lack')
    for u, v in ((yv, 1), (yv, -1)):
        a, b = ((XV[0], yv), (XV[-1], yv)) if v > 0 else ((XV[-1], yv), (XV[0], yv))
        feld(N, a, b, hv - .02, hv + .80, 'weiss' if st else 'rot', vor=.02)
    if st == 0:
        for x0, x1 in zip(XV, XV[1:]):
            for s in (-1, 1):
                F = ((x0 + x1) / 2, yv, 0, s)
                froschbein(N, F, 1.9, .70, hv - .02, 'lack', 'zier', v=.16)
                for k in (-1, 1):
                    quaderz(N, F, min(k * 1.05, k * 1.75), max(k * 1.05, k * 1.75), 0, .06, hv + .05, hv + .66, 'weiss', 'h')
        for x in (-12.0, 12.0):
            quaderz(N, (x, yv, math.copysign(1, x), 0), -.17, .17, 0, .03, hv + .74, hv + 1.1, 'gold', 'h')
    schriftlaterne(N, 0., yv + 1.35, zf + 1.95, 1.6, 3.75, st, BILD['shinbashi'], BILD['shinbashi'])
    for x, k in ((-2.95, 'spruchl'), (2.95, 'spruchr')) if st < 2 else ():  # Spruchtafeln an den mittleren Vorbausäulen
        namenstafel(N, (x, yv - .41, 0, -1), .62, zf + .75, 4.45, st, 'shinbashi', BILD[k], neig=0., dick=.06, rand='bronze')
    return N


def gelaenderstueck(N, a, b, z, st, h=1.05, mat='lack'):
    """Ein gerades Stück Geländer von a nach b"""
    F, L = rahmen(a, b)
    if st == 2:
        quaderz(N, F, -L / 2, L / 2, -.04, .04, z, z + h, mat, 'ulr')
        return
    for zz, d, hh in ((h - .1, .11, .11), (h * .55, .08, .08), (.05, .12, .10)):
        quaderz(N, F, -L / 2 - .15, L / 2 + .15, -d / 2, d / 2, z + zz, z + zz + hh, mat)
    n = max(1, round(L / 1.7))
    for k in range(n + 1) if st == 0 else ():
        u = -L / 2 + L * k / n
        quaderz(N, F, u - .06, u + .06, -.06, .06, z, z + h + .06, mat, 'u')


HALLE = (35.7147538, 139.7967522, 5.2)


def halle(lib, aus):
    M = MalA('senso-ji-temple', lib, aus, name='Sensō-ji', gross=2.6, atlas=(2048, 1024, 512))
    farben(M, rot=(.33, .030, .020), zhell=.30, ziegel=(1.05, 1., .94), reihe=.42, dachbild='asien_titan')
    schriftfarben(M, 'shinbashi', 'zierde', 'drache')
    M.farbton('schwarz', (.018, .017, .016), rau=.35, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.8)
    M.farbton('zier', (.16, .15, .07), rau=.6, schmutz=.4, var=.4, streifen=0, kante=0, dichte=1.5)
    for st in (0, 1, 2):
        M.stufe(st, _halle(M, st), kaefig=(.1, .45, 1.2)[st])
    w = welt(*HALLE)
    M.fertig(*HALLE, wikidata='Q615183', name_lokal='浅草寺', deckt=['senso-ji-temple'], sicht=4000, **boden(w, ring(26., 24.), 10.2), grund=[w(x, y) for x, y in ring(24.4, 22.)])


# ---------- Senso-ji: fünfstöckige Pagode ----------
def _sensopagode(M, st):
    """Fünf Geschosse auf einem flachen Sockelbau, goldene Spitze, zusammen 53 m"""
    N = M.netz('sensopagode%d' % st)
    N.quader(-9.1, -9., UNTEN, 9.1, 9., 4.4, 'sockelputz', ohne='u')
    N.quader(-9.5, -9.4, 4.55, 9.5, 9.4, 5., 'stein', ohne='')
    if st < 2:  # Sockelbau: Quaderfuß, rote Pfosten auf Steinschuhen, in der Mitte eine Tür mit Beschlägen, daneben Gitterfenster und Lüftungsschlitze
        N.quader(-9.3, -9.2, 4.38, 9.3, 9.2, 4.56, 'stein', ohne='o')
        for a, b in kanten(ring(9.1, 9.)):
            F, L = rahmen(a, b)
            P = lambda u, z, v=.03: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)
            for k in range(6):
                u = -L / 2 + L * k / 5
                quaderz(N, F, u - .2, u + .2, 0, .14, .55, 4.4, 'lack', 'hou')
                if st == 0:
                    quaderz(N, F, u - .27, u + .27, 0, .24, 0, .62, 'stein', 'h')
                    quaderz(N, F, u - .23, u + .23, 0, .18, 3.62, 3.98, 'bronze', 'hou')
            quaderz(N, F, -L / 2, L / 2, 0, .10, 3.6, 4.0, 'lack', 'h')
            quaderz(N, F, -L / 2, L / 2, 0, .12, .92, 1.10, 'lack', 'h')
            quaderz(N, F, -L / 2, L / 2, 0, .16, 0, .55, 'stein', 'h')
            for k in range(5):
                u, w = -L / 2 + L * (k + .5) / 5, L / 10 - .55
                if k == 2:  # Tür
                    quaderz(N, F, -w - .16, w + .16, 0, .16, .55, 3.5, 'lack', 'h')
                    N.flaeche([P(-w, .6, .165), P(w, .6, .165), P(w, 3.3, .165), P(-w, 3.3, .165)], 'dunkel')
                    for s in (-1, 1) if st == 0 else ():
                        quaderz(N, F, s * w / 2 - w / 2 + .05, s * w / 2 + w / 2 - .05, .16, .20, .7, 3.2, 'tuerholz', 'h')
                        for z in (.95, 1.7, 2.45, 2.95):
                            quaderz(N, F, s * w / 2 - w / 2 + .05, s * w / 2 + w / 2 - .05, .20, .22, z, z + .09, 'bronze', 'h')
                elif k in (1, 3):  # Gitterfenster mit Rahmen
                    quaderz(N, F, u - w, u + w, 0, .09, 1.45, 3.15, 'lack', 'h')
                    A, B = [(F[0] - F[3] * q + F[2] * .10, F[1] + F[2] * q + F[3] * .10) for q in (u - w + .14, u + w - .14)]
                    staebe(N, A, B, 1.6, 3.0, 'gruen', st, t=.17, d=.055, vor=.05, dahinter='dunkel', tief=0.)
                else:  # Lüftung: drei Schlitze unter der Decke, ein Gitter am Boden
                    for z in (2.75, 2.98, 3.21) if st == 0 else ():
                        quaderz(N, F, u - w * .7, u + w * .7, .0, .02, z, z + .12, 'dunkel', 'h')
                        quaderz(N, F, u - w * .7, u + w * .7, .0, .10, z + .12, z + .155, 'stein', 'h')
                    quaderz(N, F, u - .38, u + .38, .0, .02, 1.22, 1.62, 'dunkel', 'h')
    gelaender(N, ring(9.2, 9.1), 5., 1.0, st, pf=1.9, spitze=None)
    stock = []
    for i in range(5):
        A, w = 8.25 - .42 * i, 4.1 - .29 * i
        z = (5.05, 13.6, 18.95, 24.2, 29.4)[i]
        ze = (11.55, 16.95, 22.2, 27.35, 32.45)[i]
        h = (ze + .36) - z - 1.42
        stock.append((z, w, h, A, ze, 4.1 if i == 4 else 1.75))
    pagode(N, st, stock, 16.8, konsolen=3, sp=.40, hs=.30, spb=2.35, spmat='gold', gold='weiss', whoch=.78, hell='weiss', oben_feld='weiss', kante='weiss', spitze='weiss')
    return N


SENSOPAGODE = (35.714102, 139.796035, 5.2)


def sensopagode(lib, aus):
    M = MalA('senso-ji-pagode', lib, aus, name='Fünfstöckige Pagode des Sensō-ji', gross=2.2, atlas=(2048, 1024, 512))
    farben(M, rot=(.34, .030, .020), zhell=.26, ziegel=(1.03, 1., .95), reihe=.32, dachbild='asien_titan')
    M.foto('sockelputz', 'asien_putz', 1.6, einfarbig=True, hell=.62, farbe=(1.02, 1., .93), rau=.95, schmutz=.45, var=.08, streifen=.55, patina=0, kante=0, dichte=.8, nk=.6, dreck=(.12, .115, .10))
    M.farbton('tuerholz', (.060, .022, .016), rau=.6, schmutz=.2, var=.1, streifen=.1, kante=.004, dichte=.6)
    for st in (0, 1, 2):
        M.stufe(st, _sensopagode(M, st), kaefig=(.1, .4, 1.)[st])
    w = welt(*SENSOPAGODE)
    M.fertig(*SENSOPAGODE, name_lokal='五重塔', deckt=['senso-ji-pagode'], sicht=4000, **boden(w, ring(12., 12.), 10.2), grund=[w(x, y) for x, y in ring(9.6, 9.5)])


if __name__ == '__main__':
    arbeite(globals(), argumente())
