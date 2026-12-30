# Cartagena de Indias (Strecke cartagena): Torre del Reloj mit Stadttor, Kathedrale, östliche Stadtmauer mit Bastionen, Wachhäuschen und Kanonen, Castillo San Felipe de Barajas.
# Achsen: Tor und Kathedrale mit Schauseite bei -y; Stadtmauer und Festung genordet, z = 0 bei NULL m über dem Meer.
# Aufruf: blender -b --factory-startup -P mark_cartagena.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_bau import giebelfeld  # noqa: E402
from mark_latein import *  # noqa: E402,F403
from mark_latein import F, Boden  # noqa: E402
from mark_lissabon import scheibe  # noqa: E402


def stoffe(M, putz=(.42, (1.75, 1., .28)), mauer=(.215, (1.14, 1., .80)), sockel=(.25, (1.12, 1., .82), (.07, .06, .05))):
    """Korallenstein der Festungen, gelber Putz, weiße Gesimse, Ziegeldächer"""
    allgemein(M)
    M.foto('mauer', 'sandstone_blocks_05', 3.4, einfarbig=True, hell=mauer[0], farbe=mauer[1], schmutz=.7, var=.2, streifen=.8, patina=.1, dreck=(.055, .05, .042))
    M.foto('sockel', 'sandstone_blocks_05', 2.8, einfarbig=True, hell=sockel[0], farbe=sockel[1], schmutz=.55, var=.14, streifen=.5, dreck=sockel[2])
    M.foto('putz', 'plastered_wall', 2.5, einfarbig=True, hell=putz[0], farbe=putz[1], schmutz=.4, var=.08, streifen=.45, dreck=(.22, .13, .05))
    M.foto('stein', 'plastered_wall', 2.5, einfarbig=True, hell=.64, farbe=(1.03, 1., .92), schmutz=.4, var=.05, streifen=.4, dreck=(.28, .25, .2))
    M.foto('dach', 'clay_roof_tiles_02', 2.5, einfarbig=True, hell=.17, farbe=(1.75, 1., .60), schmutz=.4, var=.16, streifen=.2)
    M.foto('pflaster', 'cobblestone_floor_08', 3., einfarbig=True, hell=.25, farbe=(1.10, 1., .84), schmutz=.4, var=.12)
    M.farbton('unter', (.06, .04, .03), rau=.9)
    M.foto('tuer', 'brown_planks_05', 1.6, kachel=False, einfarbig=True, hell=.055, farbe=(1.7, .9, .55), dichte=3.)


def spitz(l, z0, b, h):
    """Spitzbogenfläche um l: Punkte (u, z)"""
    w = b / 2
    return [(l - w, z0), (l + w, z0), (l + w, z0 + h - w * 1.5), (l + w * .72, z0 + h - w * .75), (l, z0 + h), (l - w * .72, z0 + h - w * .75), (l - w, z0 + h - w * 1.5)]


def achteck(B, c, r0, r1, z0, z1, mat, mats=None):
    """Achteckiges Geschoss, Seiten zeigen nach vorn. Liefert die Wände [(a, b, Länge)]"""
    B.eck([(r0, z0), (r1, z1)], mat, c)
    R = B.ringn(r0, c)
    return [(R[i], R[(i + 1) % 8], math.dist(R[i], R[(i + 1) % 8])) for i in range(8)]


# ---------- Torre del Reloj ----------
def uhrturm(B):
    st, N = B.st, B.N
    X0, X1, Y0, Y1, H = -27., 27., -7.8, 7.7, 6.6
    c = (1.25, -1.6)
    tore = ((-12.6, 3.6, 2.6), (1.25, 3.4, 3.9), (8.9, 3.9, 2.8))
    for s in 'sn':
        a, b = seite(X0, Y0, X1, Y1, s)
        f = (lambda x: x - X0) if s == 's' else (lambda x: X1 - x)
        wand(B, a, b, F, H, 'mauer' if s == 's' else 'putz', [bogen(f(x), F, w, h - F, None, (Y1 - Y0) / 2, .35, st, gross=True) for x, w, h in tore])
        P = B.lage(a, b)
        z1 = H + 1.1
        N.flaeche([P(0, H, 0), P(X1 - X0, H, 0), P(X1 - X0, z1, 0), P(0, z1, 0)], 'mauer' if s == 's' else 'putz')
        N.flaeche([P(X1 - X0, H, -1.3), P(0, H, -1.3), P(0, z1, -1.3), P(X1 - X0, z1, -1.3)], 'mauer')
        N.flaeche([P(0, z1, 0), P(X1 - X0, z1, 0), P(X1 - X0, z1, -1.3), P(0, z1, -1.3)], 'mauer')
        if st < 2:
            B.kasten(a, b, 0, X1 - X0, H - .15, H + .15, 0, .22, 'mauer' if s == 's' else 'stein')
    for s in 'ew':
        a, b = seite(X0, Y0, X1, Y1, s)
        wand(B, a, b, F, H + 1.1, 'mauer')
    flach(B, X0, Y0, X1, Y1, H + .02, 'pflaster')
    # Stadtmauer zu beiden Seiten
    for x0, x1, y0, y1 in ((X1, 50., -5.6, 5.), (-46., X0, -5.6, 5.)):
        koerper(B, x0, y0, x1, y1, F, H + .7, 'mauer', ohne='w' if x0 > 0 else 'e')
        flach(B, x0, y0, x1, y1, H + .72, 'pflaster')
    # Steinernes Hauptportal zur Außenseite: Säulenpaare, Gebälk, Aufsatz mit Bogengiebel
    a, b = (X0, Y0), (X1, Y0)
    u = 1.25 - X0
    schauwand(B, a, b, u, [dict(z0=0, z1=7.7, w=4.2, s=(2.4, 3.6), r=.33, v=1.2)], 'sockel')
    N.quader(1.25 - 3.7, Y0 - .6, 7.6, 1.25 + 3.7, Y0 + 1.4, 11.2, 'sockel', ohne='u')
    p, q = (1.25 - 3.7, Y0 - .6), (1.25 + 3.7, Y0 - .6)
    if st < 2:
        for x in (.45, 6.95):
            B.kasten(p, q, x - .4, x + .4, 7.7, 10.8, 0, .25, 'sockel', ohne='u')
        tafel(B, p, q, 3.7, 8.2, 2.6, 2., 'sockel', .08)
        for x in (.1, 7.3):
            zinnchen(B, p[0] + x, Y0 - .2, 11.4, 1.6, 'sockel')
        B.kasten(p, q, -.2, 7.6, 10.8, 11.3, -1.9, .35, 'sockel')
    rundgiebel(B, p, q, 3.7, 3.7, 11.3, 2.7, .4, -.1, 'sockel', 'sockel', .6)
    # Turm: gelber Unterbau mit Giebeln, Uhrgeschoss, Glockengeschoss, Helm
    t = 4.15
    koerper(B, c[0] - t, c[1] - t, c[0] + t, c[1] + t, H, 11.4, 'putz')
    r = rechteck(c[0] - t, c[1] - t, c[0] + t, c[1] + t)
    B.profil(r, [(0, 10.9), (.3, 11.15), (.3, 11.45), (0, 11.6)], 'stein')
    z0 = 11.5
    for i in range(4):
        a, b = r[i], r[(i + 1) % 4]
        giebelfeld(B, a, b, z0, 1.7, .25, 'stein')
        if st < 2:
            for x in (.35, 2 * t - .35):
                B.kasten(a, b, x - .35, x + .35, H, 10.9, 0, .15, 'stein', ohne='uo')
    B.eck([(4.05, z0), (3.45, 13.6)], 'putz', c)
    B.eck([(3.6, 13.6), (3.6, 13.95)], 'stein', c, zu=True)
    for i, (a, b, l) in enumerate(achteck(B, c, 3.2, 3.2, 13.9, 18.9, 'putz')):
        P = B.lage(a, b)
        if i % 2 == 1 - UHRSEITE:
            B.uhr(a, b, l / 2, 16.5, 1.02, 'stein', 'eisen_') if st < 2 else scheibe(B, a, b, l / 2, 16.5, 1., 'stein', .03, 8)
        else:
            N.flaeche([P(x, z, .04) for x, z in spitz(l / 2, 14.4, 1.35, 4.)], 'stein')
            N.flaeche([P(x, z, .08) for x, z in spitz(l / 2, 14.65, .95, 3.45)], 'lamellen')
    B.eck([(3.3, 18.8), (3.75, 19.15), (3.75, 19.5)], 'stein', c, zu=True)
    R = B.ringn(3.4, c)
    for x, y in R if st < 2 else ():
        N.quader(x - .22, y - .22, 19.5, x + .22, y + .22, 20.4, 'stein', ohne='u')
    for i, (a, b, l) in enumerate(achteck(B, c, 2.25, 2.25, 19.5, 23.2, 'putz')):
        P = B.lage(a, b)
        N.flaeche([P(x, z, .04) for x, z in spitz(l / 2, 19.9, .95, 2.9)], 'stein')
        N.flaeche([P(x, z, .08) for x, z in spitz(l / 2, 20.1, .62, 2.4)], 'lamellen')
        if st < 2:                                               # kleine Giebel über jeder Seite
            for q in (1, -1):
                N.flaeche([P(-.05, 23.1, .15 if q > 0 else -.3), P(l + .05, 23.1, .15 if q > 0 else -.3), P(l / 2, 24.7, .15 if q > 0 else -.3)][::q], 'stein')
            for s, x in ((1, -.05), (-1, l + .05)):
                N.flaeche([P(x, 23.1, .15), P(l / 2, 24.7, .15), P(l / 2, 24.7, -.3), P(x, 23.1, -.3)][::s], 'stein')
    B.eck([(2.3, 23.0), (2.5, 23.2)], 'stein', c, zu=True)
    B.eck([(1.95, 23.2), (.95, 27.4)], 'putz', c)
    if st == 0:
        for rr, z in ((1.95, 23.2),):
            R0, R1 = B.ringn(2.02, c), B.ringn(1.02, c)
            for (x0, y0), (x1, y1) in zip(R0, R1):
                d = math.hypot(x0 - c[0], y0 - c[1])
                qx, qy = -(y0 - c[1]) / d * .12, (x0 - c[0]) / d * .12
                N.flaeche([(x0 + qx, y0 + qy, 23.2), (x0 - qx, y0 - qy, 23.2), (x1 - qx, y1 - qy, 27.4), (x1 + qx, y1 + qy, 27.4)][::-1], 'stein')
    B.eck([(1.25, 27.4), (1.25, 27.7)], 'stein', c, zu=True)
    B.eck([(.85, 27.7), (.08, 31.2)], 'stein', c)
    B.kreuz(c[0], c[1], 31.2, 1.8, 'eisen_', .18)


UHRSEITE = 1


def torre_del_reloj(lib, aus):
    LA, LO, NO = 10.42304, -75.549219, 305.1
    M = Mal('torre-del-reloj-cartagena', lib, aus, name='Torre del Reloj', gross=1.3, orm=True, atlas=(2048, 1024, 512))
    # Mauer aus braungrauem Korallenstein, das Portal davor aus hellem, warmem Sandstein
    stoffe(M, mauer=(.20, (1.34, 1., .62)), sockel=(.40, (1.24, 1., .66), (.13, .10, .06)))
    M.foto('lamellen', 'brown_planks_05', 1.2, einfarbig=True, hell=.50, schmutz=.4)

    def netze(st):
        B = Bau(M, 'uhr%d' % st, st)
        uhrturm(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Torre del Reloj', wikidata='Q5827014', sicht=2000, licht=[1.6, 1.42, 1.15], front=125.1, hoehe=10.2,
             eben=dict(ring=[w(*p) for p in ((-50, -30), (52, -30), (52, 14), (-50, 14))], hoehe=10.2, rand=2, saum=26),
             grund=[w(*p) for p in ((-46.5, -9.2), (50.5, -9.2), (50.5, 8.2), (-46.5, 8.2))])


# ---------- Kathedrale ----------
def kathedrale(B):
    st, N = B.st, B.N
    X0, X1, Y0, Y1 = -13.5, 13.5, -32.5, 31.5
    T = 8.2
    xm = 2.6
    a, b = (X0, Y0), (X1, Y0)
    u = xm - X0
    H = 10.6
    wand(B, a, b, F, H, 'putz', [bogen(u, F, 3.2, 4.8 - F, 'tuer', .7, .3, st, gross=True), bogen(X1 - 3.4 - X0, F, 1.9, 3.4 - F, 'tuer', .6, .25, st, gross=True)])
    schauwand(B, a, b, u, [dict(z0=0, z1=7.4, w=4.1, s=(2.4, 3.6), r=.34, v=1.0)], 'sockel')
    schauwand(B, a, b, X1 - 3.4 - X0, [dict(z0=0, z1=5.0, w=1.9, s=(1.5,), r=.2, v=.6)], 'sockel')
    giebelfeld(B, (X1 - 5.3, Y0 - .3), (X1 - 1.5, Y0 - .3), 5., 1.0, .3, 'sockel')
    N.quader(xm - 2.4, Y0 - .55, 7.4, xm + 2.4, Y0 + .2, 12.2, 'sockel', ohne='u')
    p, q = (xm - 2.4, Y0 - .55), (xm + 2.4, Y0 - .55)
    tafel(B, p, q, 2.4, 8.4, 1.5, 2.6, 'dunkel', .04)
    giebelfeld(B, p, q, 12.2, 1.5, .4, 'sockel')
    # Mittelschiff ragt über die Seitenschiffe
    m0, m1, Hm = xm - 5.2, xm + 5.2, 15.4
    N.flaeche([(m0, Y0, H), (m1, Y0, H), (m1, Y0, Hm), (xm, Y0, Hm + 2.7), (m0, Y0, Hm)], 'putz')
    N.flaeche([(m0, Y0 + .6, H), (m0, Y0 + .6, Hm), (xm, Y0 + .6, Hm + 2.7), (m1, Y0 + .6, Hm), (m1, Y0 + .6, H)], 'putz')
    n = 7
    L = Y1 - Y0
    for s, x in (('e', m1), ('w', m0)):
        c, d = seite(m0, Y0, m1, Y1, s)
        wand(B, c, d, H - .5, Hm, 'putz', [bogen(L * (i + .5) / n, 12.6, 1.3, .9, 'dunkel', .4, .15, st) for i in range(n)])
    B.sattel(5.2, Y0 + .3, Y1, Hm, Hm + 2.7, .6, .1, x=xm, first='dach')
    N.schraeg([(X1 + .5, Y0, H - .1), (X1 + .5, Y1, H - .1), (m1, Y1, H + 2.2), (m1, Y0, H + 2.2)], 'dach')
    N.schraeg([(X0 - .5, Y1, H - .1), (X0 - .5, Y0, H - .1), (m0, Y0, H + 2.2), (m0, Y1, H + 2.2)], 'dach')
    for x0, x1, s in ((m1, X1, 1), (X0, m0, -1)):                 # Zwickel der Pultdächer über der Schauwand
        N.flaeche([(x0, Y0, H), (x1, Y0, H), (x0 if s > 0 else x1, Y0, H + 2.3)], 'putz')
    for s in 'enw':
        c, d = seite(X0, Y0, X1, Y1, s)
        l = math.dist(c, d)
        k = n if s != 'n' else 2
        wand(B, c, d, F, H, 'sockel', [eckig(l * (i + .5) / k, 6., 1.3, 2., 'dunkel', 'stein', .15) for i in range(k)])
    N.flaeche([(m1, Y1, H - .5), (m0, Y1, H - .5), (m0, Y1, Hm), (xm, Y1, Hm + 2.7), (m1, Y1, Hm)], 'putz')
    if st < 2:
        B.kasten(a, b, 0, X1 - X0, H - .35, H, 0, .35, 'stein')
        for x in (X0 + T + .4, X1 - .4):
            B.kasten(a, b, x - X0 - .4, x - X0 + .4, F, H - .3, 0, .22, 'stein', ohne='uo')
    # Turm links: pfirsichfarbener Schaft, zwei gelbe Geschosse, rosa Kuppel mit weißen Rippen, Laterne, Spitzhelm
    x0, y0 = X0 - .3, Y0 + .4
    x1, y1 = x0 + T, y0 + T
    c = ((x0 + x1) / 2, (y0 + y1) / 2)
    koerper(B, x0, y0, x1, y1, F, 13., 'pfirsich', {s: [bogen(T / 2, 7.4, 1.3, 2.4, 'dunkel', .4, .25, st)] for s in 'sw'})
    r = rechteck(x0, y0, x1, y1)
    for z in (6.2, 12.9, 18.6, 24.6):
        B.profil(r, [(0, z - .45), (.35, z - .1), (.35, z + .15), (0, z + .4)], 'stein')
    for z0, z1, k, w in ((13., 18.6, 2, 1.35), (18.6, 24.6, 1, 2.1)):
        for i in range(4):
            p, q = r[i], r[(i + 1) % 4]
            wand(B, p, q, z0, z1, 'putz', [bogen(T * (j + .5) / k * .72 + T * .14, z0 + 1.2, w, 2.3, 'dunkel', .7, .28, st, gross=True) for j in range(k)])
            if st < 2:
                for v in (.45, T - .45):
                    B.kasten(p, q, v - .4, v + .4, z0 + .3, z1 - .4, 0, .2, 'stein', ohne='uo')
    if st < 2:
        for i in range(4):
            for z0, z1 in ((0, 5.8), (6.6, 12.5)):
                for v in (.45, T - .45):
                    B.kasten(r[i], r[(i + 1) % 4], v - .4, v + .4, z0, z1, 0, .18, 'stein', ohne='uo')
        for x, y in r:
            zinnchen(B, c[0] + (x - c[0]) * .9, c[1] + (y - c[1]) * .9, 25., 2.6, 'stein')
    B.eck([(3.9, 24.8), (3.8, 26.6)], 'rosa', c, zu=True)
    pr = [(3.75, 26.6), (3.72, 28.2), (3.45, 30.), (2.85, 31.8), (1.9, 33.3), (1.15, 34.)]
    kuppel(B, c, pr, 'rosa', (24, 16, 8), 8, .42, .14, 'stein')
    for i in range(4):                                             # Gauben mit Rundfenster
        w = math.pi / 2 * i
        e = (math.cos(w), math.sin(w))
        g = lambda t, v: (c[0] + e[0] * v - e[1] * t, c[1] + e[1] * v + e[0] * t)
        p, q = g(-1., 4.), g(1., 4.)
        P = B.lage(p, q)
        N.flaeche([P(0, 25., 0), P(2., 25., 0), P(2., 28.6, 0), P(1., 30.6, 0), P(0, 28.6, 0)], 'stein')
        for s, v in ((1, 0), (-1, 2.)):
            N.flaeche([P(v, 25., 0), P(v, 28.6, 0), P(v, 28.6, -1.2), P(v, 25., -1.)][::s], 'stein')
            N.flaeche([P(v, 28.6, 0), P(1., 30.6, 0), P(1., 30.6, -1.9), P(v, 28.6, -1.2)][::s], 'rosa')
        tafel(B, p, q, 1., 25.6, .9, 2.4, 'dunkel', .04)
        if st < 2:
            scheibe(B, p, q, 1., 28.9, .42, 'dunkel', .05, 10, 'stein')
    B.eck([(1.5, 34.), (1.5, 34.9)], 'stein', c, zu=True)
    B.eck([(.95, 34.9), (.95, 38.)], 'rosa', c)
    R = B.ringn(.95, c)
    for i in range(8) if st == 0 else ():
        p, q = R[i], R[(i + 1) % 8]
        tafel(B, p, q, math.dist(p, q) / 2, 35.3, .4, 2., 'dunkel', .03)
    B.eck([(1.25, 38.), (1.25, 38.35)], 'stein', c, zu=True)
    B.eck([(.95, 38.35), (.10, 43.6)], 'rosa', c)
    B.kreuz(c[0], c[1], 43.4, 1.7, 'eisen_', .2)


def cartagena_cathedral(lib, aus):
    LA, LO, NO = 10.423663, -75.550714, 266.1
    M = Mal('cartagena-cathedral', lib, aus, name='Catedral de Cartagena de Indias', gross=1.4, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (.47, (1.60, 1., .24)))
    M.foto('pfirsich', 'plastered_wall', 2.5, einfarbig=True, hell=.50, farbe=(1.30, 1., .78), schmutz=.4, var=.06, streifen=.4, dreck=(.25, .16, .10))
    M.foto('rosa', 'plastered_wall', 2.5, einfarbig=True, hell=.42, farbe=(1.62, 1., .82), schmutz=.4, var=.08, streifen=.5, dreck=(.22, .12, .09))

    def netze(st):
        B = Bau(M, 'ckath%d' % st, st)
        kathedrale(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Catedral de Santa Catalina de Alejandría', wikidata='Q2942338', sicht=2500, front=86.1, hoehe=13.9,
             grund=[w(*p) for p in ((-15, -33.5), (14.5, -33.5), (14.5, 32), (-15, 32))])


# ---------- Festungsbau ----------
def kanone(B, x, y, z, w, l=2.6):
    """Rohr auf niedriger Bettung, Mündung in Richtung w (Grad, 0 = +x)"""
    if B.st:
        return
    c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
    N, n = B.N, 7
    pr = [(-l * .5, .24), (-l * .42, .25), (l * .1, .19), (l * .44, .15), (l * .46, .20), (l * .5, .19)]
    R = [[(x + c * u - s * r * math.cos(2 * math.pi * i / n), y + s * u + c * r * math.cos(2 * math.pi * i / n), z + .75 + u * .04 + r * math.sin(2 * math.pi * i / n)) for i in range(n)] for u, r in pr]
    for A, D in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([A[i], A[j], D[j], D[i]], 'eisen_')
    N.flaeche(R[0][::-1], 'eisen_')
    N.flaeche(R[-1], 'eisen_')
    for u in (-.7, .5):
        P = B.lage((x + c * u - s * -.35, y + s * u + c * -.35), (x + c * u - s * .35, y + s * u + c * .35))
        a, b = P(0, 0, 0)[:2], P(.7, 0, 0)[:2]
        B.kasten(a, b, 0, .7, z, z + .55, -.15, .15, 'mauer', ohne='u')


NORDMAUER = [(-11.5, 24.), (-22.8, 53.2), (-1., 102.), (1.5, 106.), (37., 161.), (46.1, 154.2), (78.7, 201.2), (37.7, 234.7), (27.7, 226.3), (33.5, 213.), (13.4, 190.6), (27., 170.), (14., 142.), (-5., 110.), (-31.5, 54.), (-20., 20.5)]
SUEDMAUER = [(19., -126.3), (25., -134.1), (33.3, -125.2), (39.8, -131.2), (52.5, -116.6), (52.2, -107.2), (45.9, -94.4), (32., -65.1), (24.1, -68.6), (-7., 12.), (-15.4, 9.), (15.6, -72.), (24.3, -100.1), (30.4, -113.6)]


def _mauer(lib, aus, kennung, name, ring, ohne, haeuschen, kanonen):
    LA, LO, NULL = 10.4279, -75.5452, 2.
    h = Boden('mauer', NULL)
    M = Mal(kennung, lib, aus, name=name, gross=1.4, orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    top = 7.6

    def netze(st):
        B = Bau(M, kennung[-4:] + '%d' % st, st)
        festung(B, ring, h, top, 'mauer', .13, 1.15, 1.9, 7., 'pflaster', ohne=ohne)
        for x, y in haeuschen:
            garita(B, x, y, top + 1.1, 3.4, 1.05, 'mauer')
        for x, y, w in kanonen:
            kanone(B, x, y, top + .05, w)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, 0)
    M.fertig(LA, LO, 0, name_lokal='Murallas de Cartagena', wikidata='Q5790014', sicht=1800, hoehe=NULL, grund=[w(*p) for p in ring])


def _reihe(a, b, n, w, ein=1.6):
    """n Kanonen hinter der Brüstung a -> b (außen rechts)"""
    l = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
    return [(a[0] + ux * l * (i + .5) / n - uy * ein, a[1] + uy * l * (i + .5) / n + ux * ein, w if w is not None else math.degrees(math.atan2(-ux, uy))) for i in range(n)]


def mauer_nord(lib, aus):
    r = NORDMAUER
    _mauer(lib, aus, 'murallas-cartagena-nord', 'Baluarte de San Lucas', r, (11, 12, 13, 14), [(46.1, 154.2), (78.7, 201.2), (37.7, 234.7)], _reihe(r[1], r[2], 4, None) + _reihe(r[5], r[6], 4, None) + _reihe(r[3], r[4], 3, None))


def mauer_sued(lib, aus):
    r = SUEDMAUER
    _mauer(lib, aus, 'murallas-cartagena-sued', 'Baluarte de San Pedro Mártir', r, (10, 11), [(52.5, -116.6), (25., -134.1), (32., -65.1)], _reihe(r[8], r[9], 5, None) + _reihe(r[6], r[7], 3, None))


# ---------- Castillo San Felipe de Barajas ----------
FELIPE = dict(
    fuss=[(-41., -90.6), (-25.3, -108.7), (-29.4, -112.4), (-39.3, -108.1), (-41.9, -116.6), (-34.3, -120.1), (-29.6, -129.1), (-29.3, -146.), (-25.5, -150.4), (-7.2, -155.8), (15.3, -144.1), (24.1, -126.), (42.1, -101.4), (59.7, -69.5), (77.7, -49.5), (87.1, -51.5), (99.7, -40.4),
          (92.1, -30.7), (85.9, -33.), (98.6, -17.8), (105.9, -5.5), (103.5, 5.6), (93.3, 2.1), (80.9, -19.), (73.6, -38.6), (22.9, -21.9), (10., -17.), (10.6, -3.8), (8., 13.5), (-36., 9.), (-34., -15.4), (-27.9, -17.7), (-27.6, -31.2), (-33.7, -65.8)],
    nord=[(8., 13.5), (15.5, 36.3), (22.1, 49.), (39.7, 111.5), (40.6, 123.8), (35.7, 139.), (17.6, 134.3), (-10.5, 65.), (-33.5, 42.4), (-39.5, 25.8), (-36., 9.)],
    nordoben=[(6., 13.), (15., 36.), (5.3, 36.7), (-3., 36.), (-12., 54.), (-20.7, 35.4), (-31.2, 27.2), (-27.6, .4), (-18.6, -.7), (-13.6, -22.4), (2.2, -23.8)],
    mitte=[(-21., -75.9), (-16.4, -99.8), (22.8, -116.), (55.4, -62.), (62., -57.), (4.5, -38.), (6.7, -20.), (-15., -21.), (-20., -34.2)],
    oben=[(-7.6, -57.7), (-5.6, -76.1), (.4, -83.7), (6.4, -84.), (24.3, -99.2), (46.7, -57.2), (22.9, -50.), (11.7, -50.)])


def castillo(lib, aus):
    LA, LO, NULL = 10.422714, -75.539075, 6.
    h = Boden('felipe', NULL)
    M = Mal('castillo-san-felipe-de-barajas', lib, aus, name='Castillo San Felipe de Barajas', gross=2.2, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (.36, (1.5, 1., .50)), mauer=(.23, (1.26, 1., .68)), sockel=(.28, (1.24, 1., .70), (.08, .064, .045)))
    M.farbton('gelb', (.80, .52, .02), rau=.8)
    M.farbton('blau', (.01, .06, .32), rau=.8)
    M.farbton('rot', (.55, .015, .02), rau=.8)
    Z = dict(fuss=17., nord=14.5, nordoben=20.5, mitte=24.5, oben=30.5)

    def netze(st):
        B = Bau(M, 'fel%d' % st, st)
        N = B.N
        festung(B, FELIPE['nord'], h, Z['nord'], 'mauer', .24, 1.1, 1.5, 8., 'pflaster', ohne=(9, 10))
        festung(B, FELIPE['fuss'], h, Z['fuss'], 'mauer', .26, 1.1, 1.5, 8., 'pflaster')
        festung(B, FELIPE['nordoben'], lambda x, y: Z['nord'], Z['nordoben'], 'mauer', .22, 1., 1.3, 7., 'pflaster')
        festung(B, FELIPE['mitte'], lambda x, y: Z['fuss'], Z['mitte'], 'mauer', .22, 1.1, 1.4, 7., 'pflaster')
        festung(B, FELIPE['oben'], lambda x, y: Z['mitte'], Z['oben'], 'mauer', .16, 1.2, 1.3, 6., 'pflaster')
        for k, p in (('fuss', (-29.4, -112.4)), ('fuss', (-41.9, -116.6)), ('fuss', (-25.5, -150.4)), ('fuss', (-41., -90.6)), ('nord', (-39.5, 25.8)), ('nord', (35.7, 139.)), ('nordoben', (-31.2, 27.2)), ('nordoben', (-12., 54.)), ('mitte', (-21., -75.9)), ('mitte', (-16.4, -99.8)),
                     ('mitte', (-15., -21.)), ('oben', (-5.6, -76.1)), ('oben', (24.3, -99.2)), ('oben', (46.7, -57.2)), ('oben', (-7.6, -57.7))):
            garita(B, p[0], p[1], Z[k] + 1., 3.4, 1.1, 'mauer')
        # Gebäude der oberen Batterie: niedrige Häuser mit Ziegeldach, Wachturm
        for x0, y0, x1, y1, hh in ((2., -73., 11., -61., 4.6), (16., -82., 31., -73., 4.), (20., -64., 36., -57., 3.6)):
            z = Z['oben']
            koerper(B, x0, y0, x1, y1, z, z + hh, 'mauer', {'w': [bogen((y1 - y0) / 2, z, 1.6, 1.8, 'dunkel', .5, 0, st)], 's': [eckig((x1 - x0) * q, z + 1.4, .9, 1.3, 'dunkel', None, 0) for q in (.25, .75)]})
            walm(B, x0 - .5, y0 - .5, x1 + .5, y1 + .5, z + hh, z + hh + 2.4, 5., 'dach', 'dach')
        N.quader(-3.5, -70.5, Z['oben'], .5, -66.5, Z['oben'] + 6.2, 'mauer', ohne='u')
        garita(B, -1.5, -68.5, Z['oben'] + 6.4, 2.8, 1.2, 'mauer')
        # Rampe an der Westseite und Kasematten in den Stirnmauern
        for q in (0,):
            a, b = (-72., -58.), (-36., -77.)
            l = math.dist(a, b)
            P = B.lage(a, b)
            za, zb = h(*a) + .1, Z['fuss'] + .05
            n = (8, 4, 2)[st]
            for i in range(n):
                u0, u1 = l * i / n, l * (i + 1) / n
                z0, z1 = za + (zb - za) * i / n, za + (zb - za) * (i + 1) / n
                for v, s in ((3.6, 1), (-3.6, -1)):
                    for vv, ss, hh in ((v, s, 1.), (v - .6 * s, -s, 1.)):
                        f = [P(u0, z0 - (14 if ss == s else 0), vv), P(u1, z1 - (14 if ss == s else 0), vv), P(u1, z1 + hh, vv), P(u0, z0 + hh, vv)]
                        N.flaeche(f[::ss], 'mauer')
                    f = [P(u0, z0 + 1., v), P(u1, z1 + 1., v), P(u1, z1 + 1., v - .6 * s), P(u0, z0 + 1., v - .6 * s)]
                    N.flaeche(f[::s], 'mauer')
                N.flaeche([P(u0, z0, 3.), P(u1, z1, 3.), P(u1, z1, -3.), P(u0, z0, -3.)], 'pflaster')
        # Große Fahne auf der westlichen Batterie
        x, y, z = -26., -86., Z['fuss']
        N.quader(x - .15, y - .15, z, x + .15, y + .15, z + 22., 'stein', ohne='u')
        n = (8, 4, 1)[st]
        for mat, z0, z1 in (('gelb', 2.6, 5.2), ('blau', 1.3, 2.6), ('rot', 0., 1.3)):
            for i in range(n):
                yy = lambda t: y - 8. * t
                xx = lambda t: x + .7 * math.sin(t * 6.) * t
                f = [(xx(t), yy(t), z + 16.4 + e - 1.2 * t) for t, e in ((i / n, z0), ((i + 1) / n, z0), ((i + 1) / n, z1), (i / n, z1))]
                N.flaeche(f, mat)
                N.flaeche(f[::-1], mat)
        for i, (px, py) in enumerate(((-24., -122.), (-26., -135.), (-31., -70.), (-29., -80.))):
            kanone(B, px, py, Z['fuss'], 180)
        return [N]
    abschluss(M, netze)
    w = welt(LA, LO, 0)
    M.fertig(LA, LO, 0, name_lokal='Castillo San Felipe de Barajas', wikidata='Q2942004', sicht=3500, licht=[1.4, 1.27, 1.06], hoehe=NULL, grund=[w(*p) for p in FELIPE['fuss'][:28] + FELIPE['nord'][:9] + FELIPE['fuss'][29:]])


ALLE = dict(uhrturm=torre_del_reloj, kathedrale=cartagena_cathedral, mauer_nord=mauer_nord, mauer_sued=mauer_sued, castillo=castillo)
if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[w](a[0], a[1])
