# Wahrzeichen Venedig: markusdom (Basilica di San Marco), campanile (mit Loggetta). Dogenpalast, Seufzerbrücke, Uhrturm und Rialto stehen in mark_venedig2.py.
# Achsen von San Marco: Ursprung Mitte der Basilika, +y in die Kirche hinein (Kompass 74), +x nach Süden zum Dogenpalast, z oben, Boden des Platzes z 0, Meter.
# Grundriss aus der Karte, Höhen und Bogenmitten aus einem fast genau von vorn aufgenommenen Foto gemessen. Bildblätter ve_* aus gemeinfreien Fotos (S/mark/sued/blatt_venedig.mjs).
# Aufruf: blender -b --factory-startup -P mark_venedig.py -- <Texturensammlung> <Ausgabeordner> [markusdom ...]
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente  # noqa: E402
from mark_figur import kopf_an, pferd  # noqa: E402
from mark_teile_sued import R90, UNTEN, MalS, Teile, feld, figur_scan, welt  # noqa: E402

LAT, LON, NORD = 45.434551, 12.339819, 74.
# Venedig ist flach und liegt rund einen Meter über dem Meer. Die Höhendaten der Welt kennen hier die Dächer als Gelände (Markusplatz 9 bis 13 m, Rialto 3 bis 6 m). Der Umriss der Altstadt
# bringt Gelände, Weg und Kanäle auf BODEN; er steht im Beiblatt von piazza-san-marco und gilt für die ganze Stadt. Der Wasserspiegel folgt von selbst (rund 1 m tiefer)
BODEN = 1.
STADT = dict(ring=[[12.311, 45.4338], [12.315, 45.4322], [12.319, 45.4302], [12.327, 45.4292], [12.3338, 45.4302], [12.3362, 45.4308], [12.3385, 45.43265], [12.3405, 45.4331], [12.3425, 45.4336], [12.3455, 45.4337], [12.35, 45.4325], [12.354, 45.43], [12.358, 45.427], [12.364, 45.425], [12.369, 45.4285], [12.3625, 45.435], [12.359, 45.4385], [12.352, 45.4395], [12.345, 45.4405], [12.339, 45.443], [12.335, 45.4455], [12.329, 45.4478], [12.3225, 45.447], [12.3185, 45.443], [12.315, 45.4395], [12.312, 45.4365]], hoehe=BODEN, rand=5., saum=40.)
F, U = -39.4, -35.9  # Vorderkante unten (Portale) und oben (hinter der Terrasse)
Z1, Z2, ZT, ZL = 3.72, 7.16, 10.95, 14.9  # Oberkante untere Säulen, Kämpfer der Portale, Terrasse, Kämpfer der oberen Bögen
PORTALE = ((-18.2, 'A'), (-10.6, 'B'), (10.75, 'D'), (18.55, 'E'))
OBEN = ((-17.4, 2.57, 'U1'), (-10.2, 3.0, 'U2'), (10.2, 3.13, 'U3'), (17.9, 2.86, 'U4'))
TUERME = (-21.3, -13.9, -6.35, 6.35, 14.1, 21.6)
MOS = {k: feld(x + 3, y + 3, 506, 252) for k, x, y in (('A', 0, 0), ('B', 512, 0), ('C', 0, 256), ('D', 512, 256), ('E', 0, 512), ('U1', 512, 512), ('U2', 0, 768), ('U3', 512, 768))}
Z = {'band': (0, 2, 1024, 60), 'ranken': (0, 66, 1024, 74), 'figuren': (0, 146, 1024, 74), 'ring': (0, 225, 1024, 45), 'wein': (0, 273, 1024, 30), 'sims': (0, 305, 990, 30), 'glas': (514, 338, 92, 92), 'bronze': (610, 338, 92, 92),
     'U4': (3, 435, 506, 250), 'A2': (514, 434, 316, 252), 'E2': (834, 434, 188, 252), 'fenster': (3, 690, 244, 326), 'sued': (686, 886, 240, 132), 'tuer': (464, 886, 218, 132),
     **{'relief%d' % i: (258 + 112 * i, 690, 106, 188) for i in range(6)}, **{'heilig%d' % i: (258 + 68 * i, 886, 62, 132) for i in range(3)}}
Z = {k: feld(*v) for k, v in Z.items()}
OHNE = ((0, .125, .65), (0, -1, -.17))  # Schnittebene hinter dem Rücken: aus dem Engel wird ein Mann im Mantel
SCAN = {'engel': ('kas1221k', {}), 'alter': ('kas1221k', {'ohne': OHNE}), 'prophet': ('kas1221k', {'ohne': OHNE, 'spiegel': True}), 'frau': ('kas199k', {'huelle': .012}), 'dame': ('kas396k', {'achse': 'y', 'huelle': .012})}  # Scan, Lage und Schnitt je Figur
FLUEGEL = lambda p, n: 'gold' if p.y > .13 - .17 * (p.z - .65) and p.z > .5 else 'figur'
KUPPELN = ((.6, -11.8, 7.1, 25.9, 34.5, 3.9, 1.55, 44.), (.3, 7., 6.85, 27.4, 37.0, 5.9, 2.45, 48.), (20.6, 7.5, 5.95, 25.6, 34., 3.8, 1.45, 43.8), (-19.5, 6.8, 6.1, 25.6, 34., 3.8, 1.45, 43.8), (.8, 24.9, 7.45, 25.7, 34.2, 3.8, 1.5, 44.))  # Mitte, Halbmesser, Fuß und Scheitel der Schale, Laterne hoch und breit, Kreuzspitze
KAP = [feld(i * 128 + 4, 338, 120, 92) for i in range(4)]


def stoffe_venedig(M, ohne=()):
    """Gemeinsame Werkstoffe: Marmorplatten, Istrischer Stein, Porphyr, Mosaik, Blei, Backstein. ohne: Namen, die der Aufrufer selbst anlegt (jeder Name nur einmal)"""
    M.foto('marmor', 've_marmor', 4., hell=.62, farbe=(1.09, 1., .87), schmutz=.36, var=.10, streifen=.30, patina=.16, kante=0, dreck=(.16, .135, .10))
    M.foto('beige', 've_marmor', 4., hell=.46, farbe=(1.17, 1., .78), schmutz=.4, var=.10, streifen=.25, patina=.12, kante=0, dreck=(.17, .13, .09))
    M.foto('mosaik', 've_mosaik', 5.3, schmutz=.2, var=.04, streifen=.05, kante=0, rau=.8, bild=True)
    if 'zier' not in ohne:
        M.foto('zier', 've_zier', 3., schmutz=.35, var=.06, streifen=.2, kante=0)
    M.foto('blei', 've_blei', 4., schmutz=.3, var=.12, streifen=.25, kante=0, dreck=(.10, .075, .05))
    M.foto('ziegel', 'Bricks101', 1.9, einfarbig=True, hell=.20, farbe=(1.62, .92, .62), schmutz=.5, var=.14, streifen=.35, patina=.2, kante=0)
    for n, f, r in (('stein', (.62, .565, .465), .8), ('zier2', (.70, .645, .53), .8), ('figur', (.72, .665, .55), .75), ('saeule2', (.56, .52, .455), .6), ('porphyr', (.135, .052, .055), .5), ('verde', (.13, .175, .14), .5), ('rosa', (.50, .33, .26), .7),
                    ('helm', (.33, .27, .19), .8), ('rost', (.17, .075, .04), .7), ('schatten', (.030, .027, .024), .9), ('pferde', (.075, .095, .075), .5), ('bronze', (.06, .05, .035), .5)):
        if n in ohne:
            continue
        M.farbton(n, f, rau=r, schmutz=.55 if n in ('stein', 'zier2', 'figur', 'helm') else .4, var=.12, streifen=.3, kante=.012 if n in ('stein', 'zier2') else 0, dichte=.75)
    M.foto('gelaender', 'white_stucco_02', 1., hell=.42, farbe=(1.06, 1., .87), schmutz=.4, var=.1, streifen=.2, kante=0, gitter=(3, .34, .13, .13))
    M.farbton('gold', (.80, .52, .13), rau=.3, schmutz=.25, var=.08, streifen=.05, kante=0, dichte=1.)
    M.farbton('blau', (.018, .030, .115), rau=.6, schmutz=.15, var=.10, streifen=.1, kante=0, dichte=.5)
    M.farbton('glas', (.018, .022, .03), rau=.12, schmutz=.2, var=.2, streifen=.1, kante=0, glanz=1.)


# ---------- Figuren ----------
def figuren(M, st):
    """Standbilder aus freien Scans (Statens Museum for Kunst, Kopenhagen), je Stufe ausgedünnt: fig(Name, Größe) mit Größe 0 klein, 1 üblich, 2 groß"""
    lager = {}

    def fig(name, g=1):
        if getattr(M, 'probe', False) or st == 2:
            return None
        k = name, ((80, 135, 300), (16, 24, 44))[st][g]
        if k not in lager:
            lager[k] = figur_scan(M, SCAN[name][0], k[1], **SCAN[name][1])
        return lager[k]
    return fig


def bronzepferd(M, hebt, blick, dreiecke):
    if getattr(M, 'probe', False):
        return None
    from mark_figur import figur, netzhaut
    teile, gurte = pferd(hebt, .3)
    leib = figur(*netzhaut(teile, .045), name='pferd')
    kopf = M.scan('kas1133', 30000)
    kopf_an(M, kopf, blick)
    return M.dezimiere(M.verschmelze([leib, kopf], .035, 1), dreiecke, 'pferd_%d' % dreiecke)


def pferd_klein(N, hebt, blick):
    """Bronzepferd der mittleren Stufe aus 64 Dreiecken, gleiche Maße und Haltung wie pferd() in mark_figur.py"""
    def rohr(a, b, ra, rb, n=3, w0=90., enden=''):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        s = np.cross(d, (0, 0, 1.) if abs(d[2]) < .8 else (0, 1., 0))
        s /= np.linalg.norm(s)
        o = np.cross(s, d)
        k = [(math.cos(R(w0 + 360 * i / n)), math.sin(R(w0 + 360 * i / n))) for i in range(n)]
        A, C = [tuple(a + ra * (x * s + z * o)) for x, z in k], [tuple(b + rb * (x * s + z * o)) for x, z in k]
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([A[j], A[i], C[i], C[j]], 'pferde')
        if 'a' in enden:
            N.flaeche(A, 'pferde')
        if 'b' in enden:
            N.flaeche(C[::-1], 'pferde')
    s, w = hebt * .26, R(blick)
    rohr((0, -1.32, 1.92), (0, 1.22, 1.82), .54, .50, 4, 45, 'b')
    rohr((0, .92, 1.86), (-math.sin(w) * .4, 1.42, 2.95), .50, .24, 4, 45)
    rohr((-math.sin(w) * .3, 1.28, 3.08), (-math.sin(w) * 1.0, 1.98, 2.52), .25, .12, 4, 45)
    rohr((-s, 1.0, 1.55), (-s, 1.05, 0), .20, .10)
    rohr((s, 1.05, 1.5), (s, 1.66, 1.36), .20, .11), rohr((s, 1.68, 1.42), (s, 1.42, .62), .11, .09)
    rohr((s, -.98, 1.7), (s, -1.32, 0), .30, .09), rohr((-s, -.98, 1.7), (-s, -.98, 0), .30, .09)
    rohr((0, -1.42, 2.14), (0, -1.82, .62), .17, .10)


def loewe(M, dreiecke):
    """Geflügelter Löwe mit Buch, 3,2 m lang, schreitet nach links (-x), flaches Hochrelief: Mitte 0, Füße z 0"""
    if getattr(M, 'probe', False):
        return None
    from mark_figur import figur, netzhaut
    T = [.10, ('k', (-.75, 0, 1.02), (.85, 0, .98), .33, .27), ('e', (-.80, 0, 1.10), (.40, .28, .44)), ('e', (-1.10, 0, 1.42), (.40, .30, .42)), ('e', (-1.42, 0, 1.50), (.20, .20, .22)), ('e', (-1.58, 0, 1.42), (.13, .13, .11)), .05]
    for x, z, l in ((-.95, .9, .18), (-.42, .85, -.22), (.62, .85, .30), (.98, .9, -.05)):
        T += [('k', (x, 0, z), (x + l * .5, 0, .48), .17, .10), ('k', (x + l * .5, 0, .48), (x + l * .2, 0, .10), .09, .07), ('e', (x + l * .2 - .08, 0, .08), (.16, .11, .08))]
    T += [('k', (1.10, 0, 1.0), (1.45, 0, .62), .06, .05), ('k', (1.45, 0, .62), (1.72, 0, .40), .05, .05), ('e', (1.80, 0, .36), (.12, .08, .08)), .02, ('q', (-1.62, 0, .55), (.30, .07, .36), .02)]
    for i in range(9):  # Schwungfedern nach hinten
        w, l = math.radians(172 - i * 7), 1.65 - .10 * i
        T.append(('k', (-.55 + .03 * i, .0, 1.25 + .05 * i), (-.55 + l * -math.cos(w), 0, 1.30 + l * math.sin(w) * .55 + .05 * i), .12, .05))
    ob = figur(*netzhaut(T, .05), name='loewe')
    return M.dezimiere(M.verschmelze([ob], .05, 0) if dreiecke < 500 else ob, dreiecke, 'loewe_%d' % dreiecke)


# ---------- Untergeschoss ----------
def nische(B, c, w, bild, art):
    """Portalnische: gekrümmte Wände mit zwei Säulenreihen, Tür, darüber Mosaik in der Muschel. art: 'kiel' (Tür mit arabischem Bogenfeld) oder 'fenster' (Tür mit Zwillingsfenster)"""
    N, st = B.N, B.st
    P = lambda x, z, v=0.: (x, F - v, z)
    B.muschel(P, c, Z2, w, -.45, 2.15, 'mosaik', MOS[bild])
    g = w * .55
    T = lambda u, z, v=0.: (c - g + u, F + 2.55 - v, z)  # Rückwand
    zf = [('A2' if bild == 'A' else 'E2', 4.35, 2.65)] if art == 'kiel' else [('fenster', 3.35, 3.72)]
    for n, z, h in zf:  # Bild des Bogenfelds vor der Rückwand
        N.flaeche([T(.02, z, .10), T(2 * g - .02, z, .10), T(2 * g - .02, z + h, .10), T(.02, z + h, .10)], 'zier', uv=[Z[n](0, 0), Z[n](1, 0), Z[n](1, 1), Z[n](0, 1)], plan=B.M.plan((0, -1, 0)))
    b, h = (1.75, 2.75) if bild == 'A' else (1.45, 2.6)
    if st == 0:
        for u0, u1, z0, z1 in ((g - b / 2 - .3, g - b / 2, 0, h + .3), (g + b / 2, g + b / 2 + .3, 0, h + .3), (g - b / 2, g + b / 2, h, h + .3)):
            B.kasten(T(0, 0)[:2], T(2 * g, 0)[:2], u0, u1, z0, z1, 0, .42, 'stein', ohne='u' if z0 == 0 else '')
    nx, nz = (2, 4) if st == 0 else (1, 1)  # Bronzegitter tief im Gewände
    for i in range(nx):
        for j in range(nz):
            u0, u1, z0, z1 = g - b / 2 + b * i / nx, g - b / 2 + b * (i + 1) / nx, h * j / nz, h * (j + 1) / nz
            N.flaeche([T(u0, z0, .03), T(u1, z0, .03), T(u1, z1, .03), T(u0, z1, .03)], 'zier', uv=[Z['bronze'](0, 0), Z['bronze'](1, 0), Z['bronze'](1, 1), Z['bronze'](0, 1)])


NI = ((-1, 0), (-1, -.45), (-.93, -1.25), (-.78, -2.), (-.55, -2.55), (.55, -2.55), (.78, -2.), (.93, -1.25), (1, -.45), (1, 0))
WP = 2.75


def zuege():
    """Grundrisslinien der Portalwand, links und rechts vom Hauptportal, von Norden nach Süden"""
    q = lambda c: [(c + x * WP, F - v) for x, v in NI]
    li = [(-24.1, F)] + q(-18.2) + q(-10.6) + [(-4.85, F), (-4.85, F + .3), (-4.2, F + 1.8), (-3.32, F + 1.8)]
    re = [(3.32, F + 1.8), (4.2, F + 1.8), (4.85, F + .3), (4.85, F)] + q(10.75) + q(18.55) + [(24.3, F)]
    return li, re


def untergeschoss(B):
    N, st, M = B.N, B.st, B.M
    P = lambda x, z, v=0.: (x, F - v, z)
    vorn = M.plan((0, -1, 0))
    for zug in zuege():
        L = 0.
        for a, b in zip(zug, zug[1:]):
            l = math.dist(a, b)
            q = [(*a, UNTEN), (*b, UNTEN), (*b, Z2), (*a, Z2)]
            N.flaeche(q, 'marmor', uv=[(L / 4, UNTEN / 4), ((L + l) / 4, UNTEN / 4), ((L + l) / 4, Z2 / 4), (L / 4, Z2 / 4)], plan=M.plan((b[1] - a[1], a[0] - b[0], 0)))
            L += l
        if st == 0:
            B.profil(zug, [(0, Z1 - .02), (.58, Z1), (.58, Z1 + .42), (.64, Z1 + .50), (0, Z1 + .54)], 'stein', zu=False)
            B.profil(zug, [(0, Z2 - .30), (.55, Z2 - .26), (.62, Z2 - .04), (0, Z2)], 'stein', zu=False)
        else:
            B.profil(zug, [(0, Z1 - .01), (.58, Z1 + .01), (.52, Z1 + .54)], 'stein', zu=False)
            B.profil(zug, [(0, Z2 - .28), (.56, Z2 - .22), (0, Z2 + .04)], 'stein', zu=False)
        # Säulen in zwei Reihen
        for a, b in zip(zug, zug[1:]):
            l, w = math.dist(a, b), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            if l < .55:
                continue
            tuer = abs(a[1] - b[1]) < .01 and a[1] > F + 1.5
            Q = B.lage(a, b)
            if tuer:
                us = (.18, l - .18) if l > 2 else (l / 2,)
            else:
                n = max(1, round(l / (.66 if a[1] == F else .8)))
                us = [l * (i + .5) / n for i in range(n)]
            if st == 1 and len(us) > 2:
                us = us[::2] if len(us) > 3 else (us[0], us[-1])
            for k, u in enumerate(us):
                x, y, _ = Q(u, 0, .25)
                innen = a[1] > F + .2
                for z0, z1, r in ((0, Z1, .185), (Z1 + .52, Z2 - .26, .165)):
                    haupt = abs(x) < 5
                    m = ('porphyr' if (k + (z0 > 0)) % 2 == 0 or z0 == 0 else 'saeule2') if haupt and innen else 'verde' if (abs(x + 10.6) < 3 or abs(x - 10.75) < 3) and innen and z0 > 0 else 'porphyr' if abs(x) > 22.9 and z0 > 0 else 'marmor'
                    if m == 'marmor' and B.r.random() < .3:
                        m = 'saeule2'
                    B.saeule(x, y, z0, z1, r, m, dreh=w)
    # Portalwand über dem Kämpfer
    for x0, x1, cs in ((-24.1, -5.85, (-18.2, -10.6)), (5.85, 24.3, (10.75, 18.55))):
        N.wand((x0, F), (x1, F), Z2, ZT, 'marmor', [dict(u=c - x0, z=Z2, b=2 * WP, h=.02, bogen='rund', fuell=None, tief=.45, fein=B.fein) for c in cs], laibung='marmor', plan=vorn)
        for c in cs:
            B.bogenring(P, c, Z2 + .02, WP, WP + .34, 0, .10, 'marmor', aussen=False)
            B.bogenring(P, c, Z2 + .02, WP + .34, WP + .66, 0, .20, 'marmor')
            if st == 0:
                B.bogenring(P, c, Z2 + .02, WP + .66, WP + .76, 0, .28, 'stein', innen='stein')
    for c, bild, in PORTALE:
        nische(B, c, WP, bild, 'kiel' if bild in 'AE' else 'fenster')
    if st < 2:
        for i, (x, z, b, h) in enumerate(((-23.2, 7.85, 1.0, 2.2), (-14.4, 8.35, .9, 1.8), (-6.55, 8.0, 1.15, 2.0), (6.55, 8.0, 1.2, 2.0), (14.65, 8.35, .75, 1.8), (23.2, 7.9, 1.2, 2.05))):
            q = Z['relief%d' % i]
            N.flaeche([P(x - b / 2, z, .06), P(x + b / 2, z, .06), P(x + b / 2, z + h, .06), P(x - b / 2, z + h, .06)], 'zier', uv=[q(0, 0), q(1, 0), q(1, 1), q(0, 1)])
    # Terrassenrand: Sims auf Konsolen (Wasserspeier), Balustrade
    for x0, x1 in ((-26.9, -4.75), (4.75, 27.6)):
        a, b = (x0, F), (x1, F)
        B.kasten(a, b, 0, x1 - x0, ZT - .30, ZT + .05, 0, .62, 'stein')
        if st == 0:
            for i in range(round((x1 - x0) / .85)):
                u = (i + .5) * (x1 - x0) / round((x1 - x0) / .85)
                B.kasten(a, b, u - .10, u + .10, ZT - .58, ZT - .30, 0, .5, 'stein', ohne='o')
        B.balustrade([(x0 + .1, F - .42), (x1 - .1, F - .42)], ZT + .05, 1.02)
    hauptportal(B, P, vorn)


def hauptportal(B, P, vorn):
    N, st, M = B.N, B.st, B.M
    r0, r1, h = 4.77, 5.80, 1.02
    for s in (-1, 1):  # Pfeiler und Zwickel neben dem großen Bogen
        z0 = min(ZT, Z2 + r1 * h)
        n = 5
        w1 = math.asin((z0 - Z2) / (r1 * h))
        k = [(r1 * math.cos(w1 * i / n), Z2 + r1 * h * math.sin(w1 * i / n)) for i in range(n + 1)]
        q = [P(s * 5.85, Z2), P(s * 5.85, ZT)] + [P(s * x, z) for x, z in reversed(k)]
        N.flaeche(q if s > 0 else q[::-1], 'marmor', plan=vorn)
        q = [P(s * 4.85, UNTEN), P(s * 5.85, UNTEN), P(s * 5.85, Z2), P(s * 4.85, Z2)]
        N.flaeche(q if s > 0 else q[::-1], 'marmor', plan=vorn)
    B.bogenring(P, 0, Z2, r0, r1, -.3, .34, 'zier', Z['ranken'], sz=h, spiegel=True, n=(18, 8, 8)[st], innen='stein', aussen='immer')
    if st == 0:
        B.bogenring(P, 0, Z2, r1, r1 + .14, 0, .5, 'stein', sz=h, n=18)
    # schräg zulaufendes Gewölbe und Mosaik
    n, r2 = (16, 10, 6)[st], 4.12
    pk = [(math.cos(math.pi * i / n), math.sin(math.pi * i / n) * h) for i in range(n + 1)]
    for (x0, y0), (x1, y1) in zip(pk, pk[1:]):
        N.flaeche([P(x0 * r2, Z2 + y0 * r2, -1.85), P(x0 * r0, Z2 + y0 * r0, -.3), P(x1 * r0, Z2 + y1 * r0, -.3), P(x1 * r2, Z2 + y1 * r2, -1.85)], 'rosa')
    B.scheibe(P, 0, Z2, r2, -1.85, 'mosaik', MOS['C'], sz=h)
    # Rückwand mit gestaffelten Bögen um die Bronzetür, Kämpfer auf dem unteren Gebälk
    zk = Z1 + .54 + .16
    N.wand((-3.32, F + 1.8), (3.32, F + 1.8), Z1 + .54, Z2, 'rosa', [dict(u=3.32, z=Z1 + .54, b=5.5, h=.16, bogen='rund', fuell=None, tief=.5, fein=B.fein)], plan=vorn)
    for ra, rb, va, vb, m, uv in ((2.75, 3.32, -2.3, -1.45, 'zier', Z['ring']), (2.18, 2.75, -2.7, -2.0, 'marmor', None), (1.68, 2.18, -3.1, -2.4, 'zier', Z['wein'])):
        B.bogenring(P, 0, zk, ra, rb, va, vb, m, uv, stelz=.16, spiegel=uv is Z['ring'], innen='stein' if uv else None, aussen=ra > 2.7)
    B.scheibe(P, 0, zk, 1.68, -2.85, 'zier', Z['tuer'])
    if st < 2:
        for s in (-1, 1):  # Gewände mit Porphyrsäulen, nach innen gestaffelt
            for x, v, m in ((3.02, -1.62, 'porphyr'), (2.46, -2.2, 'saeule2'), (1.92, -2.6, 'porphyr')):
                B.saeule(s * x, F - v, 0, Z1, .19, m)
                N.quader(s * x - .3, F - v - .3, Z1, s * x + .3, F - v + .3, Z1 + .56, 'stein', ohne='' if st == 0 else 'uo')
            q = [P(s * 3.32, UNTEN, -1.8), P(s * 1.62, UNTEN, -3.0), P(s * 1.62, Z1 + .56, -3.0), P(s * 3.32, Z1 + .56, -1.8)]
            N.flaeche(q if s < 0 else q[::-1], 'verde')
            B.kasten((-1.7, F + 2.9), (1.7, F + 2.9), 1.7 + s * 1.54 - .18, 1.7 + s * 1.54 + .18, UNTEN, 4.35, 0, .16, 'stein', ohne='u')
        B.kasten((-1.7, F + 2.9), (1.7, F + 2.9), 0, 3.4, 3.95, 4.50, 0, .2, 'stein')
    b = Z['bronze']
    for s in (-1, 1):
        x0, x1 = (-1.4, 0) if s < 0 else (0, 1.4)
        for k in range(3):
            N.flaeche([P(x0, 1.33 * k, -2.86), P(x1, 1.33 * k, -2.86), P(x1, 1.33 * k + 1.33, -2.86), P(x0, 1.33 * k + 1.33, -2.86)], 'zier', uv=[b(0, 0), b(1, 0), b(1, 1), b(0, 1)])


def eckhallen(B):
    """Kleine Bogenstellungen an beiden Enden der Front; rechts steht die Ecke offen auf Säulen"""
    N, st, M = B.N, B.st, B.M
    y = F + .35
    a, b = (-26.8, y), (-24.1, y)
    N.wand(a, b, UNTEN, ZT, 'marmor', [dict(u=1.35, z=0, b=1.7, h=5.0, bogen='rund', fuell='schatten', tief=1.4, fein=B.fein), dict(u=1.35, z=7.2, b=1.7, h=1.5, bogen='rund', fuell='marmor', tief=.3, fein=B.fein)][:2 if st == 0 else 1], plan=M.plan((0, -1, 0)))
    N.flaeche([(-24.1, F + .35, UNTEN), (-24.1, F, UNTEN), (-24.1, F, ZT), (-24.1, F + .35, ZT)], 'marmor')
    P = B.lage(a, b)
    for z in (5.0, 8.7):
        B.bogenring(P, 1.35, z, .85, 1.12, 0, .10, 'marmor', n=(10, 5, 4)[st])
    if st < 2:
        for u in (.2, .62, 2.1, 2.5) if st == 0 else (.4, 2.3):
            for z0, z1 in ((0, Z1), (Z1 + .52, Z2 - .1)):
                B.saeule(*P(u, 0, .2)[:2], z0, z1, .15, 'porphyr' if z0 else 'marmor')
        for u0, u1 in ((0, .85), (1.85, 2.7)):
            B.kasten(a, b, u0, u1, Z1, Z1 + .52, 0, .48, 'stein')
            B.kasten(a, b, u0, u1, Z2 - .1, Z2 + .1, 0, .48, 'stein')
    # rechte Ecke: offen
    x0, x1, y0, y1 = 24.3, 27.3, F, F + 4.2
    dicke, zb = .55, Z2 + .1
    N.wand((x0, y0), (x0, y1), UNTEN, ZT - .3, 'marmor', plan=M.plan((1, 0, 0)))
    for (p, q), l in ((((x0, y0), (x1, y0)), 3.), (((x1, y0), (x1, y1)), 4.2), (((x1, y1), (x0, y1)), 3.)):
        w = l / 2 - .62
        lu = [dict(u=l / 2, z=zb, b=2 * w, h=.02, bogen='rund', fuell=None, tief=dicke, fein=B.fein)]
        N.wand(p, q, zb, ZT, 'marmor', lu, plan=M.plan((q[1] - p[1], p[0] - q[0], 0)))
        PP = B.lage(p, q)
        B.bogenring(PP, l / 2, zb + .02, w, w + .42, 0, .1, 'marmor', n=(12, 5, 4)[st])
        if st == 0:  # eiserne Zuganker halten die Ecke an der Wand
            for z in (zb + .10, Z1 + .40):
                B.kasten(p, q, .3, l - .3, z, z + .05, -.32, -.27, 'rost')
        if st < 2:  # Innenseite
            N.wand(PP(l, 0, -dicke)[:2], PP(0, 0, -dicke)[:2], zb, ZT - .3, 'marmor', [{**lu[0], 'tief': .01}])
    N.flaeche([(x0, y0, ZT - .3), (x0, y1, ZT - .3), (x1, y1, ZT - .3), (x1, y0, ZT - .3)], 'marmor')
    if st < 2:
        for x, y in ((x1 - .3, y0 + .3), (x0 + .28, y0 + .3), (x1 - .3, y1 - .3), (x0 + .28, y1 - .3)):
            N.quader(x - .52, y - .52, Z1, x + .52, y + .52, Z1 + .56, 'stein', ohne='' if st == 0 else 'uo')
            N.quader(x - .48, y - .48, zb - .3, x + .48, y + .48, zb, 'stein', ohne='' if st == 0 else 'o')
            B.saeule(x, y, 0, Z1, .37, 'marmor', frei=True)
            for dx, dy in ((-.19, -.19), (.19, .19)) if st == 0 else ((0, 0),):
                B.saeule(x + dx, y + dy, Z1 + .56, zb - .3, .19 if st == 0 else .3, 'verde' if dx < 0 else 'saeule2', frei=True)
    else:
        N.quader(x1 - .7, y0, UNTEN, x1, y0 + .7, zb, 'marmor', ohne='uo')


def blendbogen(B, P, c, z, r, tiefe, mat, sockel=0., ring='marmor', grund=None):
    """Flache Bogennische auf einer Seitenwand: Rückfläche leicht zurück, Ring davor"""
    n = (12, 8, 5)[B.st]
    q = [P(c + r * math.cos(math.pi * i / n), z + r * math.sin(math.pi * i / n), tiefe) for i in range(n + 1)]
    B.N.flaeche([P(c - r, sockel, tiefe), P(c + r, sockel, tiefe)] + q, mat, plan=B.M.plan(np.subtract(P(0, 0, 1), P(0, 0, 0))))
    B.bogenring(P, c, z, r, r + .42, tiefe - .02, tiefe + .14, ring, n=n)


def seitenwaende(B):
    N, st, M = B.N, B.st, B.M
    # Süden: Zenkapelle mit großem dunklem Fenster, Taufkapelle, dann der Block der Schatzkammer
    a, b, x = (24.3, F + 4.2), (24.3, -17.3), 24.3
    P, L, pl = B.lage(a, b), 17.9, M.plan((1, 0, 0))
    N.wand(a, b, UNTEN, ZT, 'marmor', [dict(u=4.6, z=4.4, b=6.4, h=2.2, bogen='rund', fuell='glas', tief=.7, fein=B.fein), dict(u=12.7, z=3.3, b=1.9, h=1.4, bogen='rund', fuell='schatten', tief=.4, fein=B.fein)], plan=pl)
    B.bogenring(P, 4.6, 6.6, 3.2, 3.85, 0, .16, 'marmor')
    blend = lambda c, z, r: B.bogenring(P, c, z, r, r + .5, 0, .16, 'rosa')
    blend(12.7, 6.6, 2.6)
    ring = [a, b, (32.2, -17.3), (32.2, -11.3)]
    for z, v, h in ((Z1, .52, .5), (Z2 - .3, .52, .3)):
        if st < 2:
            B.kasten(a, b, 0 if z > 5 else 0, 1.2, z, z + h, 0, v, 'stein')
            B.kasten(a, b, 8., L, z, z + h, 0, v, 'stein')
    if st < 2:
        for u in (.45, 8.4, 9.1, 10.4, 11.1, 14.4, 15.1, 16.2, 17.0) if st == 0 else (.45, 8.5, 16.8):
            for z0, z1 in ((0, Z1), (Z1 + .5, Z2 - .3)):
                B.saeule(*P(u, 0, .22)[:2], z0, z1, .16, B.r.choice(('marmor', 'marmor', 'saeule2', 'verde')), dreh=90)
        for k in range(1, 6) if st == 0 else (2, 4):  # Gitter des großen Fensters
            B.kasten(a, b, 1.4 + k * 6.4 / 6 - .05, 1.4 + k * 6.4 / 6 + .05, 4.4, 6.6 + math.sqrt(max(0, 3.2 ** 2 - (k * 6.4 / 6 - 3.2) ** 2)), -.66, -.58, 'bronze', ohne='uo')
        for z in (5.5, 6.6, 7.8) if st == 0 else (6.6,):
            w = math.sqrt(max(0, 3.2 ** 2 - max(0, z - 6.6) ** 2))
            B.kasten(a, b, 4.6 - w, 4.6 + w, z - .05, z + .05, -.66, -.58, 'bronze', ohne='lr')
        B.kasten(a, b, 1.6, 7.6, 3.9, 4.4, 0, .3, 'stein')
        N.flaeche([P(1.9, 4.4, .2), P(7.3, 4.4, .2), P(4.6, 5.5, .2)], 'stein')
    # Schatzkammer: Marmorplatten in wechselnden Farben
    q = [(24.3, -17.3), (32.2, -17.3), (32.2, 16.), (24., 16.)]
    for p0, p1 in zip(q, q[1:]):
        N.wand(p0, p1, UNTEN, ZT - .25, 'marmor', plan=M.plan((p1[1] - p0[1], p0[0] - p1[0], 0)))
    if st < 2:
        for z in (2.9, 5.4, 7.9):
            B.profil(q[:3], [(0, z), (.08, z + .02), (.08, z + .14), (0, z + .16)] if st == 0 else [(.03, z), (.03, z + .16)], 'stein', zu=False)
        P2 = B.lage(q[0], q[1])
        P3 = B.lage(q[1], q[2])
        for PP, l, n in ((P2, 7.9, 4), (P3, 6., 3)):
            for j, (z0, z1) in enumerate(((.5, 2.7), (3.2, 5.2), (5.8, 7.7), (8.2, 10.4))):
                for i in range(n):
                    if (i * 5 + j * 3) % 4 == 3 and j < 3:
                        continue
                    u0, u1 = l * i / n + .25, l * (i + 1) / n - .25
                    m = ('verde', 'beige', 'saeule2', 'rosa', 'beige', 'saeule2')[(i * 2 + j * 3) % 6]
                    N.flaeche([PP(u0, z0, .02), PP(u1, z0, .02), PP(u1, z1, .02), PP(u0, z1, .02)], m)
    B.kasten(q[0], q[1], -.2, 8.1, ZT - .25, ZT + .05, 0, .3, 'stein')
    B.kasten(q[1], q[2], -.3, 33., ZT - .25, ZT + .05, 0, .3, 'stein')
    B.kasten(a, b, 0, L, ZT - .30, ZT + .05, 0, .55, 'stein')
    B.balustrade([(27.6, F - .42), (27.6, F + 4.3), (24.7, F + 4.3), (24.7, -17.5), (32.3, -17.5), (32.3, -11.)], ZT + .05, 1.02)
    B.kasten((27.3, F), (27.3, F + 4.2), 0, 4.2, ZT - .30, ZT + .05, 0, .5, 'stein')
    with B.mittel():
        nordwand(B)


def nordwand(B):
    """Norden: vier flache Bögen, dann der Querarm mit der Blumenpforte. Osten: schlicht"""
    N, st, M = B.N, B.st, B.M
    a, b, L = (-24.8, 0.), (-24.8, F + .4), 39.0
    P, pl = B.lage(a, b), M.plan((-1, 0, 0))
    cs = [5.2, 13.2, 21.2, 29.2]
    N.wand(a, b, UNTEN, ZT, 'marmor', [dict(u=c, z=.7, b=5.2, h=Z2 - 1.08, bogen='rund', fuell='marmor', tief=.35, fein=B.fein) for c in cs], plan=pl)
    for c in cs:
        if st == 0:
            B.bogenring(P, c, Z2 - .38, 2.6, 3.1, 0, .16, 'marmor', n=12)
        if st < 2:
            N.flaeche([P(c - .55, 7.6, -.3), P(c + .55, 7.6, -.3), P(c + .55, 9., -.3), P(c - .55, 9., -.3)], 'zier', uv=[Z['relief%d' % (cs.index(c) + 1)](s, t) for s, t in ((0, 0), (1, 0), (1, 1), (0, 1))])
            for u in (c - 3.7, c - 3.0, c + 3.0, c + 3.7) if st == 0 else ():
                for z0, z1 in ((0, Z1), (Z1 + .5, Z2 - .5)):
                    if st == 0 or z0 == 0:
                        B.saeule(*P(u, 0, .22)[:2], z0, z1, .16, B.r.choice(('marmor', 'marmor', 'saeule2')), dreh=-90)
    if st < 2:
        for z, v, h in ((Z1, .52, .5), (Z2 - .55, .52, .2)):
            B.kasten(a, b, 0, L - .3, z, z + h, 0, v, 'stein', ohne='lr')
    B.kasten(a, b, 0, L, ZT - .30, ZT + .05, 0, .55, 'stein')
    with B.mittel():
        B.balustrade([(-25.2, -.2), (-25.2, F - .1), (-26.9, F - .1), (-26.9, F - .42)], ZT + .05, 1.02)
    N.wand((-26.8, F + 2.2), (-26.8, F + .35), UNTEN, ZT, 'marmor', plan=pl)
    N.wand((-24.8, F + 2.2), (-26.8, F + 2.2), UNTEN, ZT, 'marmor')
    q = [(-24., 16.), (-31.7, 16.), (-31.7, 0.), (-24.8, 0.)]
    for p0, p1 in zip(q, q[1:]):
        N.wand(p0, p1, UNTEN, ZT + 1, 'marmor', plan=M.plan((p1[1] - p0[1], p0[0] - p1[0], 0)))
    N.flaeche([(-31.7, 0, ZT + 1), (-24., 0, ZT + 1), (-24., 16, ZT + 1), (-31.7, 16, ZT + 1)], 'blei')
    # Osten: schlichter Backstein mit Apsis
    q = [(24., 16.), (24., 33.), (6., 33.), (5., 36.5), (1.8, 38.2), (-1.4, 38.2), (-4.6, 36.5), (-5.6, 33.), (-24., 33.), (-24., 16.)]
    for p0, p1 in zip(q, q[1:]):
        N.wand(p0, p1, UNTEN, 14., 'ziegel', plan=M.plan((p1[1] - p0[1], p0[0] - p1[0], 0)))
    N.flaeche([(x, y, 14.) for x, y in q], 'blei')
    N.flaeche([(0, 0, 0), (27.3, F, ZT), (27.3, F + 4.2, ZT), (24.3, F + 4.2, ZT), (24.3, -17.3, ZT), (32.2, -17.3, ZT), (32.2, 16, ZT), (-24.8, 16, ZT), (-24.8, F + 2.2, ZT), (-26.8, F + 2.2, ZT), (-26.8, F, ZT), (-5.86, F, ZT), (-5.86, U - .02, ZT), (5.86, U - .02, ZT), (5.86, F, ZT)][1:], 'stein')


# ---------- Obergeschoss ----------
def bucht(B, P, c, r, bild, fig, art='mosaik', spitze=5.5, fenster=True, krabben=3):
    """Eine obere Bogenbucht: Mosaik oder Marmorfeld im Rundbogen, buntes Band, Kielbogen mit Krabben und Figur auf der Spitze"""
    N, st = B.N, B.st
    if art == 'mosaik':
        z4 = bild == 'U4'
        B.scheibe(P, c, ZL + .18, r, -.35, 'zier' if z4 else 'mosaik', Z['U4'] if z4 else MOS[bild], rand=.03)
        B.kasten(P(c - r, 0)[:2], P(c + r, 0)[:2], 0, 2 * r, ZL - .12, ZL + .19, -.36, .08, 'stein', ohne='' if st == 0 else 'lr')
    else:
        B.scheibe(P, c, ZL + .18, r, -.35, 'zier', Z['sued'])
    B.bogenring(P, c, ZL + .18, r, r + .52, -.36, .06, 'zier', Z['band'], innen='stein', aussen=False)
    um = B.kiel(r + .56, spitze, n=(9, 5, 4)[st])
    k = B.giebel(P, c, ZL + .18, r + .5, um, -.5, .0, 'zier2', rand=.17)
    if st < 2:
        ks = [i for i in range(len(k))]
        m = len(k) // 2
        wo = [m - 1, m - 2, m - 3, m - 4, m + 1, m + 2, m + 3, m + 4] if st == 0 else [m - 1, m + 1]
        for i in wo:
            u, z, nu, nz = k[i]
            B.krabbe(P, u, z, nu * .7, .3 + .7 * nz, .95 if i % 2 else .75, -.22)
        if st == 0:  # Zwischenräume
            for i in (m - 4, m - 3, m - 2, m + 2, m + 3, m + 1):
                (u0, z0, a0, b0), (u1, z1, a1, b1) = k[i], k[i + 1]
                B.krabbe(P, (u0 + u1) / 2, (z0 + z1) / 2, (a0 + a1) * .35, .3 + .35 * (b0 + b1), .62, -.22)
    x, y, zs = P(c, ZL + .18 + spitze + .25, -.22)
    if st < 2:
        N.dreh([(.20, zs - .4), (.26, zs + .1), (.16, zs + .35), (.34, zs + .95)] if st == 0 else [(.2, zs - .4), (.30, zs + .95)], 'zier2', n=6 if st == 0 else 3, mitte=(x, y))
        B.standbild(fig, x, y, zs + .95, 2.2, dreh=math.degrees(math.atan2(*np.subtract(P(1, 0, 0), P(0, 0, 0))[1::-1])))


def pfeiler(B, P, u0, u1, fig, st):
    """Wandstück zwischen zwei Bögen mit Nische und Wasserträger, obenauf die Platte für das Türmchen"""
    N, a, b = B.N, P(u0, 0)[:2], P(u1, 0)[:2]
    w = u1 - u0
    ls = [dict(u=w / 2, z=ZL + .30, b=.74, h=1.2, bogen='rund', fuell='marmor', tief=.4, fein=3)] if st == 0 and fig is not False else []
    N.wand(a, b, ZL, 17.2, 'marmor', ls)
    B.kasten(a, b, -.3, w + .3, 17.0, 17.3, -1.1, .55, 'stein', ohne='' if st == 0 else 'o' if st == 1 else 'lro')
    if ls and fig is not None or ls and getattr(B.M, 'probe', False):
        x, y, _ = P((u0 + u1) / 2, 0, -.12)
        B.standbild(fig, x, y, ZL + .30, 1.5, dreh=math.degrees(math.atan2(*np.subtract(P(1, 0, 0), P(0, 0, 0))[1::-1])))


def obergeschoss(B, fig):
    N, st, M = B.N, B.st, B.M
    P = lambda x, z, v=0.: (x, U - v, z)
    vorn = M.plan((0, -1, 0))
    # Westwand hinter der Terrasse
    for x0, x1, fs in ((-22.4, -5.35, ((-17.4, 'glas'), (-10.2, 'glas'))), (5.35, 22.4, ((10.2, 'glas'), (17.9, None)))):
        ls = [dict(u=c - x0, z=11.6, b=1.0, h=1.7, bogen='rund', fuell=f or 'schatten', tief=.3, gewaende='stein' if st == 0 else None, rahmen=.2, fein=4 if st == 0 else 2, eisen='rost' if st == 0 and f else None) for c, f in fs]
        N.wand((x0, U), (x1, U), ZT - .1, ZL, 'beige', [{k: v for k, v in l.items() if v is not None} for l in ls], plan=vorn)
        B.kasten((x0, U), (x1, U), 0, x1 - x0, ZL - .28, ZL + .02, 0, .30, 'stein')
    if st < 2:
        q = Z['heilig1']
        N.flaeche([P(17.42, 11.62, -.2), P(18.38, 11.62, -.2), P(18.38, 13.75, -.2), P(17.42, 13.75, -.2)], 'zier', uv=[q(0, 0), q(1, 0), q(1, 1), q(0, 1)])
        for x in (-22.1, -21.0, -20.2, -14.75, -13.5, -6.9, -5.75, 5.75, 6.9, 13.35, 14.85, 21.0, 22.1) if st == 0 else (-21.6, -20.2, -14.1, -6.3, 6.3, 14.1, 21.0, 22.1):
            B.saeule(x, U - .22, ZT + .05, ZL - .28, .17, 'marmor')
        for x, i in ((-21.6, 0), (21.6, 2)):  # Heilige auf Gold in den Eckfeldern
            q = Z['heilig%d' % i]
            N.flaeche([P(x - .42, 15.1, .03), P(x + .42, 15.1, .03), P(x + .42, 16.9, .03), P(x - .42, 16.9, .03)], 'zier', uv=[q(0, 0), q(1, 0), q(1, 1), q(0, 1)])
            for s in (-1, 1) if st == 0 else ():
                B.saeule(x + s * .72, U - .17, ZL + .02, 17.0, .13, 'saeule2')
            if st == 0:
                B.balustrade([(x - .7, U - .22), (x + .7, U - .22)], ZL + .02, .75, pf=1.4, abst=.26, d=.12)
    folge = ('dame', 'prophet', 'alter', 'prophet', 'frau', 'alter')
    for i, (x0, x1) in enumerate(((-22.4, -20.4), (-14.45, -13.55), (-6.95, -5.65), (5.65, 6.8), (13.65, 14.7), (20.9, 22.4))):
        pfeiler(B, P, x0, x1, False if i in (0, 5) else fig('prophet' if i % 2 else 'alter', 0), st)
    for (c, r, bild), f in zip(OBEN, ('prophet', 'alter', 'prophet', 'alter')):
        bucht(B, P, c, r, bild, fig(f))
    for x, f in zip(TUERME, folge):
        B.tuermchen(x, U - .05 if abs(x) < 21 else U + .75, 17.45, 1.5, 3.0, 2.9, figur=None if st else (lambda q, y, z, f=f: B.standbild(fig(f), q, y, z, 2.25)), dach='helm')
    mitte(B, P, fig)
    # Südseite: fünf und vier Bögen, Marmorfelder
    P2, L = B.lage((22.4, U), (22.4, -17.9)), 18.
    pl = M.plan((1, 0, 0))
    for c, r, n in ((5.6, 3.15, 5), (13.35, 2.5, 4)):
        bucht(B, P2, c, r, None, fig('dame' if n == 5 else 'frau'), 'marmor', spitze=5.6 if n == 5 else 4.8)
        t = 2 * r / n
        N.flaeche([P2(c - r, ZT, -.7), P2(c + r, ZT, -.7), P2(c + r, 14.2, -.7), P2(c - r, 14.2, -.7)], 'glas')
        N.wand(P2(c - r, 0)[:2], P2(c + r, 0)[:2], 13.55, ZL + .2, 'marmor', [dict(u=t * (i + .5), z=13.55, b=t - .28, h=.02, bogen='rund', fuell='schatten', tief=.5, fein=3 if st == 0 else 2) for i in range(n)], plan=pl)
        if st < 2:
            for s, u in ((0, c - r), (1, c + r)):
                N.flaeche([P2(u, ZT, -.7), P2(u, ZT, 0), P2(u, ZL, 0), P2(u, ZL, -.7)][::1 if s else -1], 'marmor')
            for i in range(n + 1):
                B.saeule(*P2(c - r + t * i, 0, -.12)[:2], ZT + .05, 13.55, .15, 'saeule2' if i % 2 else 'marmor', dreh=90)
    for u0, u1 in ((0, 2.45), (8.75, 10.85), (15.85, L)):
        N.wand(P2(u0, 0)[:2], P2(u1, 0)[:2], ZT, 17.2, 'marmor', plan=pl)
        B.kasten(P2(u0, 0)[:2], P2(u1, 0)[:2], -.1, u1 - u0 + .1, 17.0, 17.3, -1., .5, 'stein')
        if st < 2:
            for u in (u0 + .3, u1 - .3):
                B.saeule(*P2(u, 0, .22)[:2], ZT + .05, ZL - .28, .16, 'marmor', dreh=90)
    for u, f in ((9.8, 'alter'), (16.9, 'prophet')):
        B.tuermchen(22.4 - .55, U + u, 17.45, 1.5, 3.0, 2.9, dreh=0, dach='helm', figur=None if st else (lambda q, y, z, f=f: B.standbild(fig(f), q, y, z, 2.2, dreh=90)))
    N.wand((22.4, -17.9), (9., -17.9), ZT, 17.2, 'ziegel', plan=M.plan((0, 1, 0)))
    with B.mittel():
        nordseite(B, fig)
    # Bleidächer dahinter
    for q in ([(0, U + .82, 20.6), (0, -18., 20.6), (-22., -18., 17.3), (-22., U + .82, 17.3)], [(22., U + .82, 17.3), (22., -17.9, 17.3), (0, -17.9, 20.6), (0, U + .82, 20.6)], [(-8., -18., 19.4), (-8., U + 33., 19.4), (-22., U + 33., 17.3), (-22., -18., 17.3)]):
        N.schraeg(q, 'blei')
    abschluss(N)


def nordseite(B, fig):
    """Obere Nordseite: vier schlichte Buchten"""
    N, st, M, L = B.N, B.st, B.M, 33.
    P3 = B.lage((-22.4, U + L), (-22.4, U))
    pl = M.plan((-1, 0, 0))
    N.wand(P3(0, 0)[:2], P3(L, 0)[:2], ZT, ZL, 'beige', [dict(u=L - 4.6 - 7.6 * i, z=11.7, b=1.1, h=1.7, bogen='rund', fuell='glas', tief=.3, fein=4 if st == 1 else 2) for i in range(4)][::-1], plan=pl)
    for i in range(4):
        c = L - 4.75 - 7.6 * i
        bucht(B, P3, c, 2.75, None, fig(('frau', 'prophet', 'alter', 'prophet')[i], 0), 'marmor')
        u0, u1 = c - 4.3, c - 3.3
        pfeiler(B, P3, max(0, u0), u1, False, st)
        if st < 2 or i < 2:
            B.tuermchen(-22.4 + .55, U + L - (u0 + u1) / 2, 17.45, 1.5, 3.0, 2.9, dach='helm')
    N.wand((-9., U + L), (-22.4, U + L), ZT, 17.2, 'ziegel', plan=M.plan((0, 1, 0)))


def mitte(B, P, fig):
    """Das große Bogenfenster mit den vier Pferden, blauer Giebel mit Sternen und Löwe, Markus und die Engel"""
    N, st, M = B.N, B.st, B.M
    z, ri, ra, sz = 15.2, 4.5, 5.72, 1.03
    g = Z['glas']
    # Verglasung: Felder mit Butzenscheiben zwischen Eisenstäben
    n = (14, 9, 6)[st]
    B.scheibe(P, 0, z, ri + .05, -.62, 'glas', sz=sz)
    if st < 2:
        t = 9. / 7
        for i in range(7):
            for j in range(4):
                x0, x1, z0, z1 = -4.5 + t * i, -4.5 + t * (i + 1), z + t * j, z + t * (j + 1)
                r = lambda x, zz: math.hypot(x, (zz - z) / sz) < ri + .3
                if all(r(x, zz) for x in (x0, x1) for zz in (z0, z1)):
                    N.flaeche([P(x0, z0, -.60), P(x1, z0, -.60), P(x1, z1, -.60), P(x0, z1, -.60)], 'zier', uv=[g(0, 0), g(1, 0), g(1, 1), g(0, 1)])
        for i in range(1, 7) if st == 0 else ():
            x = -4.5 + t * i
            B.kasten((-5, U), (5, U), x + 5 - .035, x + 5 + .035, z, z + sz * math.sqrt(ri * ri - x * x), -.6, -.53, 'rost', ohne='uo')
        for j in range(1, 4) if st == 0 else ():
            w = math.sqrt(ri * ri - (t * j / sz) ** 2)
            B.kasten((-5, U), (5, U), 5 - w, 5 + w, z + t * j - .035, z + t * j + .035, -.6, -.53, 'rost', ohne='lr')
    N.flaeche([P(-5.35, ZT, -.62), P(5.35, ZT, -.62), P(5.35, z, -.62), P(-5.35, z, -.62)], 'glas', plan=M.plan((0, -1, 0)))
    if st < 2:
        for x in (-4.35, -2.75, -1., 1., 2.75, 4.35):
            B.saeule(x, U + .2, ZT + .05, 14.72, .20, 'marmor', hk=.75)
        for x0, x1 in zip((-4.35, -2.75, -1., 1., 2.75), (-2.75, -1., 1., 2.75, 4.35)) if st == 0 else ():  # Holzrahmen
            for zz in (13.3, 14.35):
                B.kasten((-5, U), (5, U), x0 + 5.2, x1 + 4.8, zz - .06, zz + .06, -.6, -.5, 'rost', ohne='lr')
            B.kasten((-5, U), (5, U), (x0 + x1) / 2 + 4.95, (x0 + x1) / 2 + 5.05, ZT, 13.3, -.6, -.5, 'rost', ohne='uo')
    B.kasten((-5.35, U), (5.35, U), 0, 10.7, 14.72, z, -.62, .10, 'stein')
    B.bogenring(P, 0, z, ri, ri + .25, -.62, .02, 'stein', sz=sz, n=(18, 10, 8)[st], aussen=False)
    B.bogenring(P, 0, z, ri + .25, ra, -.2, .16, 'zier', Z['figuren'], sz=sz, n=(18, 10, 8)[st], spiegel=True, innen='stein')
    um = B.kiel(ra + .42, 9.5, w=30., n=(12, 6, 5)[st], bauch=.5)
    k = B.giebel(P, 0, z, ra - .05, um, -.9, .05, 'blau', rand=.24, sz=sz)
    if st == 2:
        return
    # goldene Sterne
    if st == 0:
        innen = lambda x, zz: math.hypot(x, (zz - z) / sz) > ra + .22 and any(zz - z < q[1] - .25 and abs(x) < p[0] + (q[0] - p[0]) * (zz - z - p[1]) / max(1e-6, q[1] - p[1]) - .22 for p, q in zip(um, um[1:]) if p[1] <= zz - z <= q[1])
        for j in range(20):
            for i in range(-13, 14):
                x, zz = (i + .5 * (j % 2)) * .54, z + .5 + j * .50
                if innen(x, zz) and not (abs(x) < 1.75 and 21.4 < zz < 23.6):
                    r = .13
                    q = [(x + r * (1 if a % 2 == 0 else .34) * math.cos(R(a * 30 + 90)), zz + r * (1 if a % 2 == 0 else .34) * math.sin(R(a * 30 + 90))) for a in range(12)]
                    N.flaeche([P(a, b, .075) for a, b in q], 'gold')
    ob = loewe(M, 420 if st == 0 else 60)
    if ob:
        m = N.marke()
        N.aus(ob, 'gold')
        N.strecke(.92, .92, 1., ab=m)
        N.schiebe(.05, U - .32, 21.35, ab=m)
    else:
        N.quader(-1.5, U - .4, 21.4, 1.5, U - .1, 23.2, 'gold')
    B.kasten((-1.6, U), (1.6, U), 0, 3.2, 21.22, 21.38, .05, .55, 'stein')
    m = len(k) // 2
    # Engel mit goldenen Flügeln auf den Schrägen, dazwischen Blattwerk
    for s in (-1, 1):
        for x, zz, h in ((1.15, 24.15, 1.75), (2.75, 22.35, 1.75), (4.55, 20.75, 1.6)):
            q = P(s * x, zz + .2, -.2)
            if st == 0:
                N.dreh([(.12, zz - .7), (.30, zz - .1), (.22, zz + .2)], 'zier2', n=6, mitte=q[:2])
            B.standbild(fig('engel', 1 if st else 2), q[0], q[1], zz + .2, h, dreh=s * 24, mat=FLUEGEL)
    wo = [m + d for d in ((-1, -2, -3, -4, 1, 2, 3, 4) if st == 0 else (-2, -4, 2, 4))]
    for i in wo:
        (u0, z0, a0, b0), (u1, z1, a1, b1) = k[i], k[min(len(k) - 1, i + 1)] if i < m else k[max(0, i - 1)]
        B.krabbe(P, (u0 + u1) / 2, (z0 + z1) / 2, (a0 + a1) * .4, .3 + .3 * (b0 + b1), 1.15, -.22)
    x, y, zs = P(0, 24.8, -.2)
    N.dreh([(.42, zs - .2), (.50, zs + .5), (.34, zs + .7), (.42, zs + 1.4), (.58, zs + 1.7), (.52, zs + 1.95)], 'zier2', n=8 if st == 0 else 5, mitte=(x, y))
    B.standbild(fig('alter', 2), x, y, zs + 1.95, 3.05)
    # Rücken des großen Portalbogens, Sockel und Pferde
    n = (12, 8)[st]
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n
        r = 5.8
        if max(math.sin(a), math.sin(b)) * r * 1.02 + Z2 > ZT - .4:
            N.flaeche([(r * math.cos(a), F - .3, Z2 + r * 1.02 * math.sin(a)), (r * math.cos(a), F + 2.6, Z2 + r * 1.02 * math.sin(a)), (r * math.cos(b), F + 2.6, Z2 + r * 1.02 * math.sin(b)), (r * math.cos(b), F - .3, Z2 + r * 1.02 * math.sin(b))], 'blei')
    pf = {h: bronzepferd(M, h, h * 14, 560) if st == 0 else 'klein' for h in (1, -1)}
    for x, hebt in ((-4.6, 1), (-2.35, -1), (2.35, 1), (4.6, -1)):
        zo, y = 13.05, F + 1.0
        for dy in (-.55, .75):
            if abs(x) < 3:  # über dem Bogenscheitel: Block auf dem Bogenrücken, eine Säule ragte unten aus dem Bogen
                N.quader(x - .34, y + dy - .24, 12.45, x + .34, y + dy + .24, zo, 'stein', ohne='u')
                continue
            N.quader(x - .34, y + dy - .24, zo - .22, x + .34, y + dy + .24, zo, 'stein', ohne='' if st == 0 else 'o')
            B.saeule(x, y + dy, ZT, zo - .22, .14, 'marmor', n=6 if st == 0 else None)
        if pf[hebt]:
            m0 = N.marke()
            pferd_klein(N, hebt, hebt * 14) if st else N.aus(pf[hebt], 'pferde')
            N.strecke(.74, .74, .74, ab=m0)
            N.drehe(180, ab=m0)
            N.schiebe(x, y + .05, zo - .01, ab=m0)
        else:
            N.quader(x - .3, y - 1., zo + .8, x + .3, y + .8, zo + 1.6, 'pferde')


# ---------- Backsteinarme und Kuppeln ----------
def arm(B, c, d, breite, tiefe, zs, fenster):
    """Tonnenarm unter einer Kuppel: Stirnwand aus Backstein mit rundem Giebel in Richtung d vor der Mitte c, darüber die Bleitonne"""
    N, st, M = B.N, B.st, B.M
    dx, dy = d
    a = (c[0] + dx * tiefe - dy * -breite, c[1] + dy * tiefe + dx * -breite)
    b = (c[0] + dx * tiefe + dy * -breite, c[1] + dy * tiefe - dx * -breite)
    P, L, n = B.lage(a, b), 2 * breite, (10, 6, 5)[st]
    pl = M.plan((dx, dy, 0))
    N.wand(a, b, 13.5 if zs > 15 else ZT - .1, zs, 'ziegel', plan=pl)
    q = [(breite + breite * math.cos(math.pi * i / n), zs + breite * math.sin(math.pi * i / n)) for i in range(n + 1)]
    N.flaeche([P(u, z) for u, z in q], 'ziegel', plan=pl)
    if st == 0:
        for r0, r1, v in ((breite - .45, breite + .12, .24), (breite - 1.15, breite - .8, .1)):
            B.bogenring(P, breite, zs, r0, r1, 0, v, 'ziegel', n=n)
        for u, z, w, h in fenster:
            m = 4 if st == 0 else 3
            bog = [(u + w / 2 * math.cos(math.pi * i / m), z + h + w / 2 * math.sin(math.pi * i / m)) for i in range(m + 1)]
            N.flaeche([P(u - w / 2, z, .03), P(u + w / 2, z, .03)] + [P(x, y, .03) for x, y in bog], 'schatten')
            B.bogenring(P, u, z + h, w / 2, w / 2 + .3, 0, .12, 'ziegel', n=m, stelz=h)
    ue, vo = (.12, .24) if st == 0 else (0., 0.)  # Bleirand steht nur nah vor, sonst klafft er
    k = [(breite + (breite + ue) * math.cos(math.pi * i / n), zs + (breite + ue) * math.sin(math.pi * i / n)) for i in range(n + 1)]
    lauf = 0.
    for (u0, z0), (u1, z1) in zip(k, k[1:]):
        l = math.dist((u0, z0), (u1, z1))
        N.flaeche([P(u0, z0, vo), P(u0, z0, -tiefe), P(u1, z1, -tiefe), P(u1, z1, vo)], 'blei', uv=[(0, lauf / 4), (tiefe / 4, lauf / 4), (tiefe / 4, (lauf + l) / 4), (0, (lauf + l) / 4)])
        lauf += l


def kuppeln(B):
    N, st = B.N, B.st
    for x, y, r, zd, zt, ob, rk, hk in KUPPELN:
        zu = zd - 2.3
        # gemauerter Würfel, darüber Blei vom Viereck zum Rund
        h, n = min(r + 1.35, 6.5 if abs(x) > 10 else 9.), (24, 12, 12)[st]
        N.quader(x - h, y - h, ZT, x + h, y + h, zu - 2.0, 'ziegel', ohne='uo')
        eck = [(x + math.cos(2 * math.pi * i / n) * h / max(abs(math.cos(2 * math.pi * i / n)), abs(math.sin(2 * math.pi * i / n))), y + math.sin(2 * math.pi * i / n) * h / max(abs(math.cos(2 * math.pi * i / n)), abs(math.sin(2 * math.pi * i / n))), zu - 2.0) for i in range(n)]
        run = [(x + math.cos(2 * math.pi * i / n) * (r + .62), y + math.sin(2 * math.pi * i / n) * (r + .62), zu) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([eck[i], eck[j], run[j], run[i]], 'blei', uv=[(i / 5, 0), ((i + 1) / 5, 0), ((i + 1) / 5, .6), (i / 5, .6)])
        N.dreh([(r + .55, zu - .3), (r + .55, zd - .1)], 'ziegel', n=n, mitte=(x, y), zu=False)
        if st == 0:
            for i in range(16):
                w = 2 * math.pi * (i + .5) / 16
                c, s = math.cos(w), math.sin(w)
                f = lambda t, z, d=.05: (x + c * (r + .55 + d) - s * t, y + s * (r + .55 + d) + c * t, z)
                N.flaeche([f(-.36, zu + .35), f(.36, zu + .35), f(.36, zu + 1.15), f(.26, zu + 1.42), f(0, zu + 1.53), f(-.26, zu + 1.42), f(-.36, zu + 1.15)], 'schatten')
        N.dreh([(r + .55, zd - .1), (r + .80, zd + .05), (r - .15, zd + .45)] if st == 0 else [(r + .55, zd - .1), (r, zd + 1.02)], 'stein', n=n, mitte=(x, y), zu=False)
        zm, m = zd + 1.6, (8, 3, 4)[st]
        h = zt - zm
        prof = [(r - .15, zd + .4), (r, zd + 1.)] + [(r * 1.012 * math.cos(R90 * i / m), zm + h * math.sin(R90 * i / m)) for i in range(m)]
        prof = [p for p in prof if p[0] > rk * .8][0 if st == 0 else 1:] + [(rk * .72, zt - .04)]
        B.kuppel(x, y, prof, 'blei', 10, n=((30 if y < 12 and x > -9 else 24), 12, 12)[st])
        # Laterne: Säulchen, gerippte Zwiebel, Knauf, Kugelkreuz
        zl = zt + rk * .42
        N.dreh([(rk * .66, zt - .3), (rk * .66, zl + .1)], 'schatten', n=8 if st == 0 else 5, mitte=(x, y), zu=False)
        if st == 0:
            for i in range(8):
                w = 2 * math.pi * i / 8
                N.dreh([(.09, zt - .2), (.09, zl + .05)], 'stein', n=3, mitte=(x + math.cos(w) * rk * .80, y + math.sin(w) * rk * .80), zu=False)
        zi = [(.80, 0), (1.0, .10), (1.06, .30), (.98, .52), (.74, .76), (.46, .95), (.27, 1.15), (.15, 1.45), (.10, 1.75)] if rk < 2 else [(.80, 0), (1.0, .10), (1.05, .30), (.98, .55), (.76, .80), (.45, .98), (.24, 1.12), (.12, 1.35), (.08, 1.62)]
        hz = (ob - rk * .42) / zi[-1][1] * .86
        p = [(rk * a, zl + b * hz) for a, b in (zi if st == 0 else zi[::3] if len(zi) % 3 else zi[::3] + zi[-1:])]
        m = (20 if rk > 2 else 16) if st == 0 else 6
        if st == 0:
            N.dreh([(0, zl + .1), p[0]], 'stein', n=m, mitte=(x, y), zu=False)
        ma = N.marke()
        N.dreh(p, 'helm', n=m, mitte=(x, y), zu=True)
        if st == 0:  # Rippen: jeder zweite Punkt eines Rings liegt etwas weiter innen
            N.v[ma:] = [(x + (a - x) * k, y + (b - y) * k, c) for (a, b, c), k in zip(N.v[ma:], [1. if i % 2 else .90 for _ in p for i in range(m)])]
        zz = p[-1][1]
        if st == 0:
            N.dreh([(0, zz - .1), (rk * .2, zz + .15), (0, zz + .45)], 'gold', n=6, mitte=(x, y), zu=False)
        B.kugelkreuz(x, y, zz + .3, hk - zz - .3, arm=.95 if rk < 2 else 1.25)
    f1 = [(u, 12.6, 1.1, 1.5) for u in (3.4, 6.7, 10.1, 13.4)] + [(u, 16.4, 1.25, 1.7) for u in (4.6, 8.4, 12.2)]
    f2 = [(u, 15.4, 1.05, 2.1 + .8 * (u == 6.4)) for u in (3.9, 6.4, 8.9)]
    arm(B, (.6, -11.8), (1, 0), 8.4, 9.6, 14.2, f1)
    arm(B, (20.6, 7.5), (0, -1), 6.4, 7.0, 15.8, f2)
    arm(B, (20.6, 7.5), (1, 0), 6.4, 7.0, 15.8, f2)
    with B.mittel():
        arm(B, (.6, -11.8), (-1, 0), 8.4, 9.6, 14.2, f1[4:])
        arm(B, (-19.5, 6.8), (0, -1), 6.4, 7.0, 15.8, f2)
        arm(B, (-19.5, 6.8), (-1, 0), 6.4, 7.0, 15.8, [])
        for x, y in ((20.6, 7.5), (-19.5, 6.8)):
            arm(B, (x, y), (0, 1), 6.4, 7.0, 15.8, [])
        arm(B, (.8, 24.9), (0, 1), 7., 8.2, 15., [])
    for x0, y0, x1, y1, z in ((-8., -3., 9., 17., 22.4), (-14., 1., 15., 13., 21.8), (-7., 14., 8.6, 33., 22.)):
        N.quader(x0, y0, ZT, x1, y1, z - .8, 'ziegel', ohne='uo')
        N.schraeg([(x0 - .2, y0, z - .8), (x1 + .2, y0, z - .8), (x1 + .2, (y0 + y1) / 2, z), (x0 - .2, (y0 + y1) / 2, z)], 'blei')
        N.schraeg([(x1 + .2, y1, z - .8), (x0 - .2, y1, z - .8), (x0 - .2, (y0 + y1) / 2, z), (x1 + .2, (y0 + y1) / 2, z)], 'blei')


def abschluss(N):
    """Mauern unter den Dachkanten hinter den Giebeln: sonst sieht man von schräg oben (Drohne) zwischen den Giebeln ins Leere"""
    y, w = U + .8, 22.  # hinter der Verglasung des großen Bogens (U + 0,62)
    N.flaeche([(-w, y, ZL - .4), (w, y, ZL - .4), (w, y, 17.25), (0, y, 20.55), (-w, y, 17.25)], 'ziegel')
    N.flaeche([(-w, -2.95, ZL - .4), (-w, y, ZL - .4), (-w, y, 17.25), (-w, -2.95, 17.25)], 'ziegel')
    for e in (-1, 1):  # Schlitze neben dem großen Fenster und Boden neben dem Bogenrücken
        x0, x1 = sorted((e * 4.95, e * 6.3))
        N.flaeche([(x0, U + .04, ZT - .6), (x1, U + .04, ZT - .6), (x1, U + .04, ZL + .4), (x0, U + .04, ZL + .4)], 'marmor')
        x0, x1 = sorted((e * 4.95, e * 7.))
        N.flaeche([(x0, F + .05, ZT - .03), (x1, F + .05, ZT - .03), (x1, U + .1, ZT - .03), (x0, U + .1, ZT - .03)], 'stein')
    N.flaeche([(w, y, ZL - .4), (w, -17.9, ZL - .4), (w, -17.9, 17.25), (w, y, 17.25)], 'ziegel')
    N.flaeche([(-6., -2.95, ZT), (-22.4, -2.95, ZT), (-22.4, -2.95, 17.25), (-6., -2.95, 19.6)], 'ziegel')
    N.flaeche([(22.4, -17.95, 17.1), (0, -17.95, 17.1), (0, -17.95, 20.5), (22., -17.95, 17.25)], 'ziegel')
    N.flaeche([(-24., 16.02, ZT), (24., 16.02, ZT), (24., 16.02, 14.), (-24., 16.02, 14.)], 'ziegel')


def markus_fern(B):
    """Ferne Stufe: glatte Flächen, auf die das Bild der nahen Stufe gebacken wird; nur Mosaike und Blei tragen ihre eigenen Fotos"""
    N, M = B.N, B.M
    pl = lambda a, b: M.plan((b[1] - a[1], a[0] - b[0], 0))
    ring = [(-26.8, F - .2), (27.3, F - .2), (27.3, F + 4.2), (24.5, F + 4.2), (24.5, -17.3), (32.2, -17.3), (32.2, 16.), (24., 16.), (24., 33.), (-24., 33.), (-24., 16.), (-31.7, 16.), (-31.7, 0.), (-24.9, 0.), (-24.9, F + 2.2), (-26.8, F + 2.2)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        N.flaeche([(*a, UNTEN), (*b, UNTEN), (*b, ZT + .1), (*a, ZT + .1)], 'stein', plan=pl(a, b))
    N.flaeche([(x, y, ZT + .1) for x, y in ring], 'stein')
    P, O = (lambda x, z, v=0.: (x, F - .2 - v, z)), (lambda x, z, v=0.: (x, U - v, z))
    halb = lambda c, z, r, n=6, h=1.: [(c + r * math.cos(math.pi * i / n), z + r * h * math.sin(math.pi * i / n)) for i in range(n + 1)]
    bild = lambda Q, c, z, r, v, k: N.flaeche([Q(x, y, v) for x, y in halb(c, z, r)], 'mosaik', uv=[MOS[k](.5 + (x - c) / r / 2.06, (y - z) / r / 1.03) for x, y in halb(c, z, r)])
    for c, k in PORTALE:
        bild(P, c, Z2, 2.6, .1, k)
        N.flaeche([P(c - 1.6, 0, .1), P(c + 1.6, 0, .1), P(c + 1.6, 5.8, .1), P(c - 1.6, 5.8, .1)], 'schatten')
    N.flaeche([P(x, z, .3) for x, z in [(-5.8, Z2)] + [(5.8, Z2)] + halb(0, Z2, 5.8)[1:-1]], 'stein', plan=pl((0, 0), (1, 0)))
    bild(P, 0, Z2, 4.1, .4, 'C')
    N.flaeche([P(-3.2, 0, .3), P(3.2, 0, .3), P(3.2, 6.6, .3), P(-3.2, 6.6, .3)], 'schatten')
    vl, vr, hr, hl = (-22.4, U), (22.4, U), (22.4, -17.9), (-22.4, -2.9)
    for p, q in ((vl, vr), (vr, hr), (hl, vl)):
        N.flaeche([(*p, ZT), (*q, ZT), (*q, 17.2), (*p, 17.2)], 'stein', plan=pl(p, q))
    abschluss(N)
    N.schraeg([(0, U, 20.4), (0, -2.9, 20.4), (-22.4, -2.9, 17.2), (-22.4, U, 17.2)], 'blei')
    N.schraeg([(22.4, U, 17.2), (22.4, -17.9, 17.2), (0, -17.9, 20.4), (0, U, 20.4)], 'blei')
    def spitz(Q, c, r, k, h=5.5):
        N.flaeche([Q(x, ZL + z, .1) for x, z in ((c - r - .5, 0), (c + r + .5, 0), (c + r * .9, 2.3), (c + .25, h), (c + .12, h + 3.2), (c - .12, h + 3.2), (c - .25, h), (c - r * .9, 2.3))], 'stein', plan=pl(Q(0, 0)[:2], Q(1, 0)[:2]))
        if k:
            bild(Q, c, ZL + .18, r, .2, k)
    for c, r, k in OBEN:
        spitz(O, c, r, None if k == 'U4' else k)
    N.flaeche([O(x, 15.2 + z, .15) for x, z in ((-6.1, 0), (6.1, 0), (5.2, 3.6), (3., 6.), (.9, 8.), (.35, 11.4), (.3, 14.6), (-.3, 14.6), (-.35, 11.4), (-.9, 8.), (-3., 6.), (-5.2, 3.6))], 'blau', plan=pl((0, 0), (1, 0)))
    N.flaeche([O(x, z, .3) for x, z in [(-4.5, 11.5), (4.5, 11.5)] + halb(0, 15.2, 4.5)[1:-1]], 'glas')
    S2, N2 = B.lage(vr, hr), B.lage(hl, vl)
    for u, r in ((5.6, 3.15), (13.35, 2.5)):
        spitz(S2, u, r, None, 5.)
    for i in range(4):
        spitz(N2, 33. - 4.75 - 7.6 * i, 2.6, None, 4.8)
    for x, y in [(x, U + (0 if abs(x) < 21 else .8)) for x in TUERME] + [(21.8, U + 9.8), (21.8, U + 16.9)] + [(-21.8, U + 8.5 + 7.6 * i) for i in range(4)]:
        q = [(x - .8, y - .8), (x + .8, y - .8), (x + .8, y + .8), (x - .8, y + .8)]
        N.flaeche([(*e, 17.2) for e in q[::-1]], 'stein')  # Unterseite, wo es über die Wand hinausragt
        for i in range(4):
            e, f = q[i], q[(i + 1) % 4]
            N.flaeche([(*e, 17.2), (*f, 17.2), (*f, 21.3), (*e, 21.3)], 'stein', plan=pl(e, f))
            N.flaeche([(*e, 21.3), (*f, 21.3), (x, y, 24.8)], 'helm')
    for x, y, r, zd, zt, ob, rk, hk in KUPPELN:
        h = min(r + 1.35, 6.5 if abs(x) > 10 else 9.)
        N.quader(x - h, y - h, ZT, x + h, y + h, zd - 4., 'ziegel', ohne='u')
        N.dreh([(r + .55, zd - 4.), (r + .55, zd)], 'ziegel', n=10, mitte=(x, y), zu=False)
        B.kuppel(x, y, [(r + .7, zd), (r * .98, zd + 2.2), (r * .72, zd + .72 * (zt - zd)), (1., zt)], 'blei', 10, n=10)
        N.dreh([(rk * .7, zt - .2), (rk * 1.08, zt + rk * .75), (rk * .5, zt + ob * .62), (0, zt + ob)], 'helm', n=5, mitte=(x, y), zu=False)
    for (x, y), (dx, dy), br, ti, zs in (((.6, -11.8), (1, 0), 8.4, 9.6, 14.2), ((.6, -11.8), (-1, 0), 8.4, 9.6, 14.2), ((20.6, 7.5), (0, -1), 6.4, 7., 15.8), ((20.6, 7.5), (1, 0), 6.4, 7., 15.8), ((-19.5, 6.8), (0, -1), 6.4, 7., 15.8), ((-19.5, 6.8), (-1, 0), 6.4, 7., 15.8)):
        e, f = (x + dx * ti + dy * br, y + dy * ti - dx * br), (x + dx * ti - dy * br, y + dy * ti + dx * br)
        Q = B.lage(e, f)
        k = halb(br, zs, br, 5)
        N.flaeche([Q(0, ZT), Q(2 * br, ZT)] + [Q(u, z) for u, z in k], 'ziegel', plan=pl(e, f))
        for g, l in zip(k, k[1:]):
            N.schraeg([Q(*g), Q(*g, -ti), Q(*l, -ti), Q(*l)], 'blei')
    N.quader(-6., 28., ZT, 7.6, 37., 21., 'ziegel', ohne='u')


def markusdom(lib, aus):
    M = MalS('st-mark-s-basilica', lib, aus, name='Basilica di San Marco', atlas=(2048, 1024, 1024), gross=3., orm=True)
    stoffe_venedig(M)
    M.stufen_netze = []
    for st in (0, 1, 2):
        B = Teile(M, 'markus%d' % st, st, kap=KAP, saat=7)
        if st == 2:
            markus_fern(B)
        else:
            untergeschoss(B)
            eckhallen(B)
            seitenwaende(B)
            obergeschoss(B, figuren(M, st))
            kuppeln(B)
        M.stufe(st, B.N, kaefig=(.5, .35, 1.2)[st])
    W = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, wikidata='Q172988', name_lokal='Basilica di San Marco', deckt=['horses-of-saint-mark', 'portrait-of-the-four-tetrarchs'], sicht=900., hoehe=BODEN, grund=[W(*p) for p in ((-27.6, F - .8), (28.2, F - .8), (28.2, F + 4.6), (33., -18.), (33., 17.), (25., 17.), (25., 39.), (-25., 39.), (-25., 17.), (-32.4, 17.), (-32.4, -1.), (-27.6, -1.))])


# ---------- Campanile mit Loggetta ----------
def campanile(lib, aus):
    """Glockenturm von San Marco: Backsteinschaft mit Lisenen, Muschelbögen, Glockenstube, Würfel mit Justitia, grüner Helm mit weißen Graten, goldener Engel; am Fuß die Loggetta. +y zur Basilika"""
    M = MalS('st-mark-s-campanile', lib, aus, name='Campanile di San Marco', atlas=(2048, 1024, 512), gross=3., orm=True)
    M.foto('ziegel', 'Bricks101', 2.1, einfarbig=True, hell=.205, farbe=(2.10, .92, .40), schmutz=.36, var=.13, streifen=.45, patina=.16, kante=0, dreck=(.12, .07, .05))
    M.foto('kupfer', 've_blei', 4., einfarbig=True, hell=.27, farbe=(.66, 1.12, .88), schmutz=.35, var=.12, streifen=.5, kante=0, dreck=(.20, .11, .05))
    M.foto('gelaender', 'white_stucco_02', 1., hell=.42, farbe=(1.06, 1., .87), schmutz=.4, var=.1, streifen=.2, kante=0, gitter=(3, .34, .13, .13))
    M.foto('marmor', 've_marmor', 4., hell=.45, farbe=(1.05, 1., .90), schmutz=.5, var=.10, streifen=.35, patina=.25, kante=0)
    for n, f, r in (('stein', (.66, .615, .52), .8), ('rosa', (.56, .36, .29), .75), ('saeule2', (.44, .42, .38), .6), ('figur', (.58, .555, .49), .75), ('schatten', (.030, .027, .024), .9), ('verde', (.10, .145, .12), .5), ('bronze', (.05, .055, .04), .5)):
        M.farbton(n, f, rau=r, schmutz=.55, var=.12, streifen=.5 if n == 'stein' else .3, kante=.02 if n == 'stein' else 0, dichte=.8, )
    M.farbton('gold', (.82, .53, .12), rau=.3, schmutz=.2, var=.06, streifen=.05, kante=0)
    for st in (0, 1, 2):
        B = Teile(M, 'campanile%d' % st, st, saat=3)
        turm(B, figuren(M, st))
        loggetta(B, figuren(M, st))
        M.stufe(st, B.N, kaefig=(.5, .4, .9)[st])
    lon, lat = welt(LAT, LON, NORD)(38.2, -73.85)
    W = welt(lat, lon, 71.)
    M.fertig(lat, lon, 71., wikidata='Q754194', name_lokal='Campanile di San Marco', deckt=['loggetta-del-sansovino'], sicht=2600., hoehe=BODEN, grund=[W(*p) for p in ((-6.8, -6.8), (6.8, -6.8), (6.8, 6.), (8.4, 6.), (8.4, 13.2), (-8.4, 13.2), (-8.4, 6.), (-6.8, 6.))])


def quadrat(h):
    return [(-h, -h), (h, -h), (h, h), (-h, h)]


def turm(B, fig):
    N, st, M = B.N, B.st, B.M
    h, zs = 6.02, 49.6  # halbe Breite, Ende des Backsteins
    N.quader(-6.5, -6.5, UNTEN, 6.5, 6.5, .45, 'stein', ohne='u')
    N.quader(-6.3, -6.3, .45, 6.3, 6.3, .9, 'stein', ohne='u')
    # Schaft: je Seite fünf Lisenen und vier flache Rücksprünge, nach oben kaum schmaler
    br, d = (1.05, 1.7), .16
    ring = []
    for k in range(4):
        p = []
        if st < 2:
            u = -h
            for i in range(5):
                w = br[0] + (.42 if i in (0, 4) else 0)
                p += [(u, -h), (u + w, -h)]
                u += w
                if i < 4:
                    g = (2 * h - 5 * br[0] - .84) / 4
                    p += [(u, -h + d), (u + g, -h + d)]
                    u += g
            p = p[:-1]
        else:
            p = [(-h, -h)]
        c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]
        ring += [(x * c - y * s, x * s + y * c) for x, y in p]
    pl = [M.plan(n) for n in ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))]
    o = .985
    for a, b in zip(ring, ring[1:] + ring[:1]):
        n = (b[1] - a[1], a[0] - b[0])
        k = max(range(4), key=lambda i: ((0, -1), (1, 0), (0, 1), (-1, 0))[i][0] * n[0] + ((0, -1), (1, 0), (0, 1), (-1, 0))[i][1] * n[1])
        N.flaeche([(*a, .9), (*b, .9), (b[0] * o, b[1] * o, zs), (a[0] * o, a[1] * o, zs)], 'ziegel', plan=pl[k] if math.dist(a, b) > .5 else -1)
    q = quadrat(h * o)
    for k in range(4):
        a, b = q[k], q[(k + 1) % 4]
        P, L = B.lage(a, b), 2 * h * o
        # kleine Rampenfenster, weiß gerahmt
        for i in range(8 if st < 2 else 0):
            z, u = 8.6 + 5.45 * i + 1.35 * k, 2.1 + (6.02 - 6.02 * o) * 0
            if z > 47:
                continue
            f = 1 + (1 - z / zs) * (1 / o - 1)
            v = (f - 1) * h - d + .03
            um = [(u - .27, z), (u + .27, z), (u + .27, z + .85), (u + .19, z + 1.04), (u, z + 1.12), (u - .19, z + 1.04), (u - .27, z + .85)]
            N.flaeche([P(x, y, v + .05) for x, y in um], 'schatten')
            if st == 0:
                au = [(u + (x - u) * 1.75, z - .16 if y == z else z + (y - z) * 1.16) for x, y in um]
                for j in range(len(um)):
                    i2 = (j + 1) % len(um)
                    N.flaeche([P(*um[i2], v + .1), P(*um[j], v + .1), P(*au[j], v + .1), P(*au[i2], v + .1)], 'stein')
        # weiße Zone mit vier Muschelbögen
        t = L / 4
        N.wand(P(-.12, 0, .12)[:2], P(L + .12, 0, .12)[:2], zs, 54.3, 'stein', [dict(u=t * (i + .5) + .12, z=50.4, b=t - .75, h=.02, bogen='rund', fuell='marmor', tief=.35, fein=(5, 3, 2)[st]) for i in range(4)] if st < 2 else [], plan=pl[k])
        if st == 0:
            for i in range(4):
                for j in range(1, 6):  # Muschelrippen
                    w = math.pi * j / 6
                    c, r = t * (i + .5), (t - .75) / 2
                    N.flaeche([P(c + .12 * math.cos(w) + .05 * math.sin(w), 50.45 + .12 * math.sin(w) - .05 * math.cos(w), -.10), P(c + r * math.cos(w) + .05, 50.45 + r * math.sin(w), -.10), P(c + r * math.cos(w) - .05, 50.45 + r * math.sin(w) + .02, -.10)], 'stein')
        if st < 2:
            for i in range(5):
                u = min(max(t * i, .35), L - .35)
                B.kasten(P(0, 0, .12)[:2], P(L, 0, .12)[:2], u - .32, u + .32, 49.6, 50.1, 0, .16, 'stein')
        # Glockenstube: vier Bögen auf Säulen zwischen Eckpfeilern
        hg = 5.55
        a2, b2 = (q[k][0] * hg / (h * o), q[k][1] * hg / (h * o)), (q[(k + 1) % 4][0] * hg / (h * o), q[(k + 1) % 4][1] * hg / (h * o))
        P2, L2 = B.lage(a2, b2), 2 * hg
        ow = (L2 - 3.5) / 4
        if st < 2:
            N.wand(a2, b2, 55.6, 63., 'stein', [dict(u=1.75 + ow * (i + .5), z=56.6, b=ow - (.42 if st == 0 else .35), h=3.35, bogen='rund', fuell=None, tief=.8, fein=(5, 3, 2)[st]) for i in range(4)], plan=pl[k])
            N.wand(P2(L2 - .8, 0, -.8)[:2], P2(.8, 0, -.8)[:2], 55.6, 63., 'stein', [dict(u=L2 - .8 - (1.75 + ow * (i + .5)), z=56.6, b=ow - (.42 if st == 0 else .35), h=3.35, bogen='rund', fuell=None, tief=.01, fein=(5, 3, 2)[st]) for i in range(4)][::-1])
            for i in range(1, 4):
                x, y, _ = P2(1.75 + ow * i, 0, .12)
                B.saeule(x, y, 56.6, 60., .22, 'stein', kap='stein', frei=True)
            for u in (.55, 1.45, L2 - 1.45, L2 - .55):
                B.kasten(a2, b2, u - .28, u + .28, 55.8, 62.6, 0, .18, 'stein', ohne='uo')
            if st == 0:  # Löwenköpfe und Fries
                for i in range(1, 4):
                    x, y, _ = P2(1.75 + ow * i, 0, .1)
                    N.dreh([(0, 61.1), (.26, 61.35), (.2, 61.65), (0, 61.8)], 'stein', n=6, mitte=(x, y), zu=False)
        else:
            N.wand(a2, b2, 55.6, 63., 'stein', [], plan=pl[k])
            N.flaeche([P2(1.9, 56.6, .05), P2(L2 - 1.9, 56.6, .05), P2(L2 - 1.9, 60.6, .05), P2(1.9, 60.6, .05)], 'schatten')
        # Würfel: Backstein im weißen Rahmen mit Justitia oder Löwe
        hw = 4.95
        a3, b3 = [(p[0] * hw / (h * o), p[1] * hw / (h * o)) for p in (q[k], q[(k + 1) % 4])]
        N.wand(a3, b3, 64.8, 74., 'stein', plan=pl[k])
        P3, L3 = B.lage(a3, b3), 2 * hw
        N.flaeche([P3(.95, 67.6, .03), P3(L3 - .95, 67.6, .03), P3(L3 - .95, 72.4, .03), P3(.95, 72.4, .03)], 'ziegel', plan=M.plan(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[k]))
        if st == 0:
            for u0, u1, z0, z1 in ((.55, L3 - .55, 67.2, 67.35), (.55, L3 - .55, 72.65, 72.8), (.55, .7, 67.35, 72.65), (L3 - .7, L3 - .55, 67.35, 72.65)):
                B.kasten(a3, b3, u0, u1, z0, z1, 0, .10, 'stein')
        if st < 2:
            x, y, _ = P3(L3 / 2, 0, .32)
            w = k * 90.
            for s in (-1, 1):  # Löwen neben dem Thron
                m = N.marke()
                N.dreh([(0, -.2), (.42, .2), (.46, .8), (.34, 1.15), (0, 1.35)], 'figur', n=6 if st == 0 else 4, mitte=(s * .95, 0), zu=False)
                N.drehe(w, ab=m)
                N.schiebe(x, y, 68.6, ab=m)
            B.standbild(fig('dame'), x, y, 68.3, 3.3, dreh=w)
            N.dreh([(0, 67.75), (.75, 68.3), (.9, 68.5)], 'figur', n=6 if st == 0 else 4, mitte=(x, y))
    # Gesimse
    g = (lambda z, v, hh, hb: B.profil(quadrat(hb), [(0, z), (v * .35, z + hh * .25), (v * .4, z + hh * .5), (v, z + hh * .7), (v, z + hh), (0, z + hh + .05)] if st == 0 else [(0, z), (v, z + hh * .7), (v, z + hh), (0, z + hh + .05)], 'stein'))
    g(54.2, .75, 1.35, h * o + .12)
    g(62.7, .85, 1.7, 5.55)
    g(73.6, .75, 1.0, 4.95)
    g(zs - .25, .22, .3, h * o)
    for hb, z in ((6.7, 55.56), (6.3, 64.42), (5.6, 74.62)):
        N.flaeche([(x, y, z) for x, y in quadrat(hb)], 'stein')
    N.flaeche([(x, y, 63.) for x, y in quadrat(5.6)][::-1], 'stein')
    N.flaeche([(x, y, 56.) for x, y in quadrat(5.6)], 'stein')
    if st == 0:  # Glocken
        for x, y, r in ((0, 0, 1.05), (2., 1.6, .7), (-2., 1.6, .75), (1.8, -1.8, .65), (-1.9, -1.8, .6)):
            N.dreh([(r, 58.2), (r * .75, 58.6), (r * .55, 59.4), (0, 59.7)], 'bronze', n=10, mitte=(x, y), zu=False)
        N.quader(-4.5, -.15, 59.7, 4.5, .15, 60., 'bronze')
    B.balustrade([*quadrat(6.05), quadrat(6.05)[0]], 64.42, 1.35, pf=2.9, abst=.42, d=.2)
    # Helm: Kupferflächen zwischen weiß-rosa Steingraten
    ha, zb, zt = 5.0, 74.6, 94.6
    for k in range(4):
        a, b = quadrat(ha)[k], quadrat(ha)[(k + 1) % 4]
        t = .52
        P = lambda u, z: tuple(p + (q - p) * u for p, q in zip((*a, zb), (*b, zb))) if z == 0 else None
        sp = lambda p, r: (p[0] * r, p[1] * r, zb + (zt - zb) * (1 - r))
        e = lambda w, r: (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w)
        L = 2 * ha
        lo = [sp(e(.09, 0), 1), sp(e(.91, 0), 1), sp(e(.5 + .41 * .12, 0), .12), sp(e(.5 - .41 * .12, 0), .12)]
        lo[2], lo[3] = sp(e(.80, 0), .10), sp(e(.20, 0), .10)
        N.flaeche(lo, 'kupfer', uv=[(.09 * L / 4, 0), (.91 * L / 4, 0), (.52 * L / 4, 4.8), (.48 * L / 4, 4.8)], plan=-1)
        au = lambda w, r, v=.12: tuple(np.add(sp(e(w, 0), r), np.array((*((b[1] - a[1]) / L * v, (a[0] - b[0]) / L * v), .03))))
        n = 16 if st == 0 else 8 if st == 1 else 2
        for i in range(n):  # Grate aus abwechselnd weißen und rosa Quadern
            r0, r1 = 1 - .93 * i / n, 1 - .93 * (i + 1) / n
            for w0, w1, w2, w3 in ((0, .10 + .12 * (1 - r0), .10 + .12 * (1 - r1), 0), (.90 - .12 * (1 - r0), 1, 1, .90 - .12 * (1 - r1))):
                N.flaeche([au(w0, r0), au(w1, r0), au(w2, r1), au(w3, r1)], 'stein' if i % 2 or st == 2 else 'rosa')
    if st == 0:
        for k in range(4):  # Gauben im Kupfer
            for z, us in ((79.5, (-.9, .9)), (84., (-.6, .6)), (88.6, (-.35, .35))):
                y = ha * (1 - (z - zb) / (zt - zb))
                for u in us:
                    m = N.marke()
                    N.quader(u - .25, -y - .14, z - .3, u + .25, -y + .4, z + .3, 'schatten', ohne='u')
                    N.drehe(90 * k, ab=m)
    N.dreh([(.62, 93.4), (.85, 94.3), (.7, 94.5), (.45, 95.2), (.62, 95.45), (0, 95.5)], 'stein', n=8 if st == 0 else 5, zu=False)
    m = N.marke()
    if st < 2:
        B.standbild(fig('engel', 2), 0, 0, 0, 3.0, mat='gold')
        N.schraeg([(-.05, -.3, 2.35), (.05, -.3, 2.35), (.05, -.75, 3.1), (-.05, -.75, 3.1)], 'gold')
    else:
        N.dreh([(.35, 0), (.6, 1.6), (0, 3.)], 'gold', n=4)
    N.schiebe(0, 0, 95.5, ab=m)


def loggetta(B, fig):
    """Kleine Säulenhalle am Turmfuß: drei Bögen, Attika mit Reliefs, Balustrade"""
    N, st, M = B.N, B.st, B.M
    w, y0, y1, z1 = 7.4, 6., 11.4, 5.35
    ring = [(w, y0), (w, y1), (-w, y1), (-w, y0)]
    P, L = B.lage(ring[1], ring[2]), 2 * w
    pl = M.plan((0, 1, 0))
    us = (2.75, 7.4, 12.05)
    N.quader(-w - .5, y0, UNTEN, w + .5, y1 + 1.4, .45, 'stein', ohne='us')
    N.wand(ring[1], ring[2], .45, z1, 'marmor', [dict(u=u, z=.45, b=2.15, h=2.6, bogen='rund', fuell='bronze', tief=.9, fein=(6, 4, 2)[st]) for u in us], laibung='stein', plan=pl)
    for a, b in ((ring[0], ring[1]), (ring[2], ring[3])):
        N.wand(a, b, .45, z1, 'marmor', plan=M.plan((b[1] - a[1], a[0] - b[0], 0)))
        if st < 2:  # Seiten wie die Front gegliedert: drei Pfeiler, dazwischen rot gerahmte Felder, in der Attika helle Tafeln
            Q = B.lage(a, b)
            for u in (.36, 2.7, 5.04):
                B.kasten(a, b, u - .28, u + .28, .45, .95, 0, .30, 'stein')
                B.kasten(a, b, u - .20, u + .20, .95, 4.75, 0, .20, 'saeule2')
                B.kasten(a, b, u - .27, u + .27, 4.45, 4.75, 0, .28, 'stein')
                B.kasten(a, b, u - .22, u + .22, z1 + .25, 7.75, 0, .12, 'stein', ohne='uo')
            for u in (1.53, 3.87):
                for b2, z0, z2, v, mat in ((.72, 1.25, 4.15, .03, 'rosa'), (.56, 1.41, 3.99, .05, 'marmor'), (.80, 5.95, 7.35, .03, 'rosa'), (.68, 6.07, 7.23, .05, 'marmor')):
                    N.flaeche([Q(u - b2, z0, v), Q(u + b2, z0, v), Q(u + b2, z2, v), Q(u - b2, z2, v)], mat)
    for x0, x1 in ((-w, -5.7), (5.7, w)):  # Rückseite neben dem Turmschaft
        N.flaeche([(x0, y0, UNTEN), (x1, y0, UNTEN), (x1, y0, 8.03), (x0, y0, 8.03)], 'stein')
    if st < 2:
        for u in us:
            B.bogenring(P, u, 3.05, 1.075, 1.36, 0, .10, 'stein', n=(8, 5, 3)[st], stelz=2.6)
        for u in (.35, 1.2, 4.3, 5.85, 8.95, 10.5, 13.6, 14.45):  # Säulen vor der Wand mit verkröpftem Gebälk
            x, y, _ = P(u, 0, .42)
            N.quader(x - .3, y - .3, .45, x + .3, y + .3, .95, 'stein', ohne='u')
            B.saeule(x, y, .95, 4.75, .19, 'marmor' if round(u) % 2 else 'verde', kap='stein', dreh=180)
            B.kasten(ring[1], ring[2], u - .32, u + .32, 4.75, z1 + .28, 0, .74, 'stein')
        for u in (4.3 + .775, 8.95 + .775):  # Nischen mit Bronzefiguren
            N.flaeche([P(u - .42, 1.5, .03), P(u + .42, 1.5, .03), P(u + .42, 3.5, .03), P(u, 3.9, .03), P(u - .42, 3.5, .03)], 'schatten')
            x, y, _ = P(u, 0, .22)
            B.standbild(fig('prophet'), x, y, 1.5, 1.6, dreh=180, mat='bronze')
    pr = [(0, 4.75), (.12, 4.8), (.16, 5.1), (.42, z1), (.45, z1 + .2), (0, z1 + .28)]
    B.profil(ring, pr if st == 0 else [(0, 4.8), (.4, z1), (0, z1 + .28)], 'stein', zu=False)
    for a, b in zip(ring, ring[1:]):  # Attika
        N.wand(a, b, z1 + .25, 7.75, 'stein', plan=M.plan((b[1] - a[1], a[0] - b[0], 0)))
    if st < 2:
        for i, u in enumerate(us):
            N.flaeche([P(u - 1.25, 5.95, .04), P(u + 1.25, 5.95, .04), P(u + 1.25, 7.35, .04), P(u - 1.25, 7.35, .04)], 'marmor')
            if st == 0:
                for k, (d, f) in enumerate(((-.55, 'frau'), (.05, 'dame'), (.6, 'alter'))):
                    x, y, _ = P(u + d, 0, .02)
                    B.standbild(fig(f, 0), x, y, 6.0, 1.15, dreh=180)
        for u in (.35, 1.2, 4.3, 5.85, 8.95, 10.5, 13.6, 14.45):
            B.kasten(ring[1], ring[2], u - .22, u + .22, z1 + .25, 7.75, 0, .12, 'stein', ohne='uo')
    B.profil(ring, [(0, 7.6), (.3, 7.8), (.3, 8.0), (0, 8.05)], 'stein', zu=False)
    N.flaeche([(-w, y0, 8.03), (w, y0, 8.03), (w, y1, 8.03), (-w, y1, 8.03)], 'stein')
    B.balustrade([(w - .1, y0), (w - .1, y1 - .1), (-w + .1, y1 - .1), (-w + .1, y0)], 8.03, 1.05, pf=2.3)
    if st < 2:  # vordere Brüstung der Plattform
        B.balustrade([(w + .3, y1 + 1.2), (1.6, y1 + 1.2)], .45, .85, pf=2.)
        B.balustrade([(-1.6, y1 + 1.2), (-w - .3, y1 + 1.2)], .45, .85, pf=2.)


ALLE = {'markusdom': markusdom, 'campanile': campanile}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
