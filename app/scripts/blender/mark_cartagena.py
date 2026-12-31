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


def stoffe(M, putz=(.42, (1.75, 1., .28)), mauer=(.215, (1.14, 1., .80)), sockel=(.25, (1.12, 1., .82), (.07, .06, .05)), **alt):
    """Korallenstein der Festungen, gelber Putz, weiße Gesimse, Ziegeldächer"""
    allgemein(M)
    M.foto('mauer', 'sandstone_blocks_05', 3.4, einfarbig=True, hell=mauer[0], farbe=mauer[1], **{**dict(schmutz=.7, var=.2, streifen=.8, patina=.1, dreck=(.055, .05, .042)), **alt})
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


# Hügel San Lázaro: Die Höhendaten kennen ihn nicht (flach, 1 bis 6 m). Innen steckt der Rand in den Mauern, außen läuft er in den Boden
HUEGEL = [(-37., -88.), (-37., -113.), (-26., -130.), (-23., -149.), (-8., -152.), (13., -142.), (40., -100.), (57., -69.), (77., -46.), (96., -39.), (100., -8.), (100., 3.), (70., -33.), (30., -15.), (19., 12.),
          (21., 48.), (38., 111.), (38., 124.), (33., 135.), (19., 131.), (-8., 65.), (-31., 42.), (-36., 26.), (-33., 8.), (-31., -16.), (-25., -31.), (-30., -66.)]


def werk(B, ring, z0, oben, neig, brust=1.5, dick=2.6, scharten=7., zu=True, ohne=()):
    """Festungsmauer entlang ring (gegen den Uhrzeigersinn, außen rechts): stark geböscht, dicke Brüstung mit Scharten, nach außen fallende Krone aus Ziegeln"""
    N, st, n = B.N, B.st, len(ring)
    nr = []
    for i in range(n):
        (ax, ay), (bx, by) = ring[i], ring[(i + 1) % n]
        l = math.hypot(bx - ax, by - ay) or 1
        nr.append(((by - ay) / l, (ax - bx) / l))
    ver = []
    for i in range(n):
        a, b = nr[i - 1], nr[i]
        q = 1 / max(.5, 1 + a[0] * b[0] + a[1] * b[1])
        ver.append(((a[0] + b[0]) * q, (a[1] + b[1]) * q))
    P = lambda i, v, z: (ring[i][0] + ver[i][0] * v, ring[i][1] + ver[i][1] * v, z)
    for i in range(n):
        j = (i + 1) % n
        v0 = neig * (oben - z0)
        N.flaeche([P(i, v0, z0), P(j, v0, z0), P(j, 0, oben), P(i, 0, oben)], 'mauer')
        if i in ohne:
            continue
        if st == 0:                                                 # Wulst unter der Brüstung
            for va, ha, vb, hb in ((.02, oben - .35, .32, oben - .1), (.32, oben - .1, 0., oben + .2)):
                N.flaeche([P(i, va, ha), P(j, va, ha), P(j, vb, hb), P(i, vb, hb)], 'krone')
        a, b = ring[i], ring[j]
        L = math.dist(a, b)
        m = int(L // scharten) if st < 2 and L > scharten else 0
        Q = B.lage(a, b)
        z1, z2 = oben + brust, oben + brust + .35
        g = [0.] + [x for q in range(m) for x in ((q + .5) * L / m - .7, (q + .5) * L / m + .7)] + [L]
        for q in range(0, len(g), 2):
            u0, u1 = g[q], g[q + 1]
            N.flaeche([Q(u0, oben, 0), Q(u1, oben, 0), Q(u1, z1, 0), Q(u0, z1, 0)], 'mauer')
            N.flaeche([Q(u1, oben, -dick), Q(u0, oben, -dick), Q(u0, z2, -dick), Q(u1, z2, -dick)], 'mauer')
            N.flaeche([Q(u0, z1, 0), Q(u1, z1, 0), Q(u1, z2, -dick), Q(u0, z2, -dick)], 'krone')
            N.flaeche([Q(u0, oben, -dick), Q(u0, oben, 0), Q(u0, z1, 0), Q(u0, z2, -dick)], 'mauer')
            N.flaeche([Q(u1, oben, 0), Q(u1, oben, -dick), Q(u1, z2, -dick), Q(u1, z1, 0)], 'mauer')
        for q in range(1, len(g) - 1, 2):
            N.flaeche([Q(g[q], oben + .4, 0), Q(g[q + 1], oben + .4, 0), Q(g[q + 1], oben + .4, -dick), Q(g[q], oben + .4, -dick)], 'krone')
            N.flaeche([Q(g[q], oben, 0), Q(g[q + 1], oben, 0), Q(g[q + 1], oben + .4, 0), Q(g[q], oben + .4, 0)], 'mauer')
    N.flaeche([(x, y, oben + .02) for x, y in ring], 'pflaster')


def tunneltor(B, a, b, t, z, oben, neig, br=3., ho=4.2):
    """Eingang in die Minengänge: heller Portalvorbau an der Böschung über a -> b (Stelle t), dunkles Tor, rote Gitterflügel"""
    N, st = B.N, B.st
    L = math.dist(a, b)
    P = B.lage(a, b)
    u = L * t
    v = neig * (oben - z) + .35                                    # Vorderkante, unten bündig vor der Böschung
    f = lambda x, h, w=v: P(u + x, z + h, w)
    w = br / 2
    for s in (-1, 1):                                              # Pfeiler
        k = [f(s * w, 0), f(s * (w + .8), 0), f(s * (w + .8), ho), f(s * w, ho)]
        N.flaeche(k if s > 0 else k[::-1], 'weiss')
        k = [f(s * (w + .8), 0), f(s * (w + .8), 0, 0), f(s * (w + .8), ho + .9, 0), f(s * (w + .8), ho + .9)]
        N.flaeche(k if s > 0 else k[::-1], 'weiss')
        k = [f(s * w, 0, v - 1.4), f(s * w, 0), f(s * w, ho), f(s * w, ho, v - 1.4)]
        N.flaeche(k if s > 0 else k[::-1], 'weiss')
        if st < 2:                                                 # Gitterflügel, offen nach außen geklappt
            k = [f(s * w, .1, v + .05), f(s * (w + .1), .1, v + 1.3), f(s * (w + .1), ho - .3, v + 1.3), f(s * w, ho - .3, v + .05)]
            N.flaeche(k, 'rot')
            N.flaeche(k[::-1], 'rot')
    N.flaeche([f(-w - .8, ho), f(w + .8, ho), f(w + .8, ho + .9), f(-w - .8, ho + .9)], 'weiss')
    n = (8, 4, 2)[st]                                              # flacher Bogengiebel
    bo = [(-(w + 1.1) + (br + 2.2) * i / n, ho + .9 + .95 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    N.flaeche([f(-w - 1.1, ho + .7, v + .25), f(w + 1.1, ho + .7, v + .25)] + [f(x, h, v + .25) for x, h in bo[::-1]], 'weiss')
    for (x0, h0), (x1, h1) in zip(bo, bo[1:]):
        N.flaeche([f(x0, h0, v + .25), f(x1, h1, v + .25), f(x1, h1, 0), f(x0, h0, 0)], 'krone')
    N.flaeche([f(-w - 1.1, ho + .7, v), f(w + 1.1, ho + .7, v), f(w + 1.1, ho + .7, v + .25), f(-w - 1.1, ho + .7, v + .25)][::-1], 'weiss')
    N.flaeche([f(-w, 0, v - 1.4), f(w, 0, v - 1.4), f(w, ho, v - 1.4), f(-w, ho, v - 1.4)], 'dunkel')
    N.flaeche([f(-w, ho, v - 1.4), f(w, ho, v - 1.4), f(w, ho), f(-w, ho)], 'dunkel')


def huegel(B, h, z, weit):
    """Grashang vom Fuß der Mauern hinab zum Boden"""
    n = len(HUEGEL)
    mitte = lambda i: HUEGEL[i % n]
    aus = []
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = mitte(i - 1), mitte(i), mitte(i + 1)
        dx, dy = cx - ax, cy - ay
        l = math.hypot(dx, dy)
        aus.append((dy / l, -dx / l))
    k = ((0., 0.), (.32, .30), (.68, .72), (1., 1.)) if B.st < 2 else ((0., 0.), (1., 1.))
    def p(i, t, f):
        i %= n
        x, y = HUEGEL[i][0] + aus[i][0] * weit * t, HUEGEL[i][1] + aus[i][1] * weit * t
        rau = .5 * math.sin(i * 2.7 + t * 5.) * (0 < t < 1)
        return (x, y, z + (h(x, y) - 1.2 - z) * f + rau)
    for i in range(n):
        for (t0, f0), (t1, f1) in zip(k, k[1:]):
            B.N.flaeche([p(i, t1, f1), p(i + 1, t1, f1), p(i + 1, t0, f0), p(i, t0, f0)], 'gras')


def castillo(lib, aus):
    LA, LO, NULL = 10.422714, -75.539075, 6.
    h = Boden('felipe', NULL)
    M = Mal('castillo-san-felipe-de-barajas', lib, aus, name='Castillo San Felipe de Barajas', gross=2.2, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (.36, (1.5, 1., .50)), mauer=(.29, (1.16, 1., .74)), sockel=(.28, (1.24, 1., .70), (.08, .064, .045)), schmutz=1., var=.34, streifen=1.15, patina=.12, dreck=(.035, .032, .028))
    M.foto('krone', 'brick_wall_10', 2.2, einfarbig=True, hell=.17, farbe=(1.75, 1., .74), schmutz=.7, var=.3, streifen=.3, dreck=(.05, .04, .035))
    M.foto('gras', 'withered_grass', 4., einfarbig=True, hell=.13, farbe=(1.10, 1.12, .50), schmutz=.5, var=.35, streifen=0, patina=0, kante=0, dichte=.5)
    M.farbton('weiss', (.58, .55, .48), rau=.8)
    M.farbton('gelb', (.80, .52, .02), rau=.8, dichte=6.)
    M.farbton('blau', (.02, .09, .46), rau=.8, dichte=6.)
    M.farbton('rot', (.50, .02, .02), rau=.8, dichte=6.)
    ZH = 8.
    Z = dict(fuss=17., nord=14.5, nordoben=22.5, mitte=27., oben=37.)
    NEIG = dict(fuss=.34, nord=.34, nordoben=.32, mitte=.34, oben=.30)
    UNTER = dict(fuss=ZH - 5., nord=ZH - 5., nordoben=Z['nord'], mitte=Z['fuss'], oben=Z['mitte'])

    def netze(st):
        B = Bau(M, 'fel%d' % st, st)
        N = B.N
        huegel(B, h, ZH, 24.)
        for k in ('nord', 'fuss', 'nordoben', 'mitte', 'oben'):
            werk(B, FELIPE[k], UNTER[k], Z[k], NEIG[k], ohne=(9, 10) if k == 'nord' else (), scharten=8. if k in ('nord', 'fuss') else 6.)
        for k, p in (('fuss', (-29.4, -112.4)), ('fuss', (-41.9, -116.6)), ('fuss', (-25.5, -150.4)), ('fuss', (-41., -90.6)), ('nord', (-39.5, 25.8)), ('nord', (35.7, 139.)), ('nordoben', (-31.2, 27.2)), ('nordoben', (-12., 54.)), ('mitte', (-21., -75.9)), ('mitte', (-16.4, -99.8)),
                     ('mitte', (-15., -21.)), ('oben', (-5.6, -76.1)), ('oben', (24.3, -99.2)), ('oben', (46.7, -57.2)), ('oben', (-7.6, -57.7))):
            garita(B, p[0], p[1], Z[k] + 1.4, 4.8, 1.5, 'mauer')
        # Eingänge der Minengänge: am Fuß der Mittelburg über der unteren Batterie, dazu am Fuß der Nordbatterie und neben der Rampe
        F_ = FELIPE
        for ring, i, t, zz, br, ho in (('mitte', 8, .28, Z['fuss'], 3.2, 4.4), ('mitte', 8, .72, Z['fuss'], 3.2, 4.4), ('mitte', 0, .5, Z['fuss'], 3., 4.2), ('mitte', 7, .5, Z['fuss'], 3., 4.2), ('nordoben', 6, .5, Z['nord'], 3., 4.2),
                                       ('fuss', 33, .30, ZH - .2, 3.4, 4.6), ('nord', 8, .5, ZH - .6, 3.4, 4.6)):
            r = F_[ring]
            tunneltor(B, r[i], r[(i + 1) % len(r)], t, zz, Z[ring], NEIG[ring], br, ho)
        # Gebäude der oberen Batterie: niedrige Häuser mit Ziegeldach, Glockengiebel, hoher Eckturm mit Wachhaus
        for x0, y0, x1, y1, hh in ((2., -73., 11., -61., 4.6), (16., -82., 31., -73., 4.), (20., -64., 36., -57., 3.6)):
            z = Z['oben']
            koerper(B, x0, y0, x1, y1, z, z + hh, 'mauer', {'w': [bogen((y1 - y0) / 2, z, 1.6, 1.8, 'dunkel', .5, 0, st)], 's': [eckig((x1 - x0) * q, z + 1.4, .9, 1.3, 'dunkel', None, 0) for q in (.25, .75)]})
            walm(B, x0 - .5, y0 - .5, x1 + .5, y1 + .5, z + hh, z + hh + 3., 5., 'dach', 'dach')
        N.quader(-5.5, -72., Z['oben'] - 6., .3, -66.2, Z['oben'] + 7.4, 'mauer', ohne='u')
        N.quader(-5.9, -72.4, Z['oben'] + 7.4, .7, -65.8, Z['oben'] + 8., 'krone', ohne='u')
        garita(B, -2.6, -69.1, Z['oben'] + 8.2, 4.4, 1.7, 'mauer')
        zt = Z['oben']
        N.quader(12.6, -61.5, zt, 13.6, -57.5, zt + 6.4, 'mauer', ohne='u')     # Glockengiebel
        N.flaeche([(12.6, -57.5, zt + 6.4), (12.6, -61.5, zt + 6.4), (12.6, -59.5, zt + 8.6)], 'mauer')
        N.flaeche([(13.6, -61.5, zt + 6.4), (13.6, -57.5, zt + 6.4), (13.6, -59.5, zt + 8.6)], 'mauer')
        for x, s in ((12.55, 1), (13.65, -1)):
            N.flaeche([(x, -58.7, zt + 3.6), (x, -60.3, zt + 3.6), (x, -60.3, zt + 6.), (x, -58.7, zt + 6.)][::s], 'dunkel')
        # Rampe von der Straße zur unteren Batterie
        a, b = (-80., -54.), (-37., -77.)
        l = math.dist(a, b)
        P = B.lage(a, b)
        za, zb = h(*a) + .1, Z['fuss'] + .05
        n = (8, 4, 2)[st]
        for i in range(n):
            u0, u1 = l * i / n, l * (i + 1) / n
            z0, z1 = za + (zb - za) * i / n, za + (zb - za) * (i + 1) / n
            for v, s in ((4.2, 1), (-4.2, -1)):
                for vv, ss, tief, aus_ in ((v, s, 16, 2.6), (v - .9 * s, -s, 0, 0.)):
                    k = [P(u0, z0 - tief, vv + aus_ * s), P(u1, z1 - tief, vv + aus_ * s), P(u1, z1 + 1.1, vv), P(u0, z0 + 1.1, vv)]
                    N.flaeche(k[::ss], 'mauer')
                k = [P(u0, z0 + 1.1, v), P(u1, z1 + 1.1, v), P(u1, z1 + 1.1, v - .9 * s), P(u0, z0 + 1.1, v - .9 * s)]
                N.flaeche(k[::s], 'krone')
            N.flaeche([P(u0, z0, 3.3), P(u1, z1, 3.3), P(u1, z1, -3.3), P(u0, z0, -3.3)], 'pflaster')
        # Große Fahne Kolumbiens auf der westlichen Batterie: gelb zur Hälfte, blau und rot je ein Viertel
        x, y, z = -27., -92., Z['fuss']
        N.quader(x - .22, y - .22, z, x + .22, y + .22, z + 29., 'weiss', ohne='u')
        n = 10                                                      # in allen Stufen gleich, sonst trifft das Backen den falschen Streifen
        for mat, z0, z1 in (('gelb', 4., 8.), ('blau', 2., 4.), ('rot', 0., 2.)):
            for i in range(n):
                yy = lambda t: y - .3 - 12. * t
                xx = lambda t: x + 1.1 * math.sin(t * 7.) * t
                k = [(xx(t), yy(t), z + 20.6 + e - 2.2 * t * t) for t, e in ((i / n, z0), ((i + 1) / n, z0), ((i + 1) / n, z1), (i / n, z1))]
                N.flaeche(k, mat)
                N.flaeche(k[::-1], mat)
        for px, py in ((-24., -122.), (-26., -135.), (-31., -70.), (-29., -80.)):
            kanone(B, px, py, Z['fuss'], 180)
        return [N]
    abschluss(M, netze)
    w = welt(LA, LO, 0)
    # Umriss mit Hügel. weg: die Häuserzeile zwischen Straße und Festung bliebe sonst vor der Mauer stehen
    M.fertig(LA, LO, 0, name_lokal='Castillo San Felipe de Barajas', wikidata='Q2942004', sicht=3500, licht=[1.4, 1.27, 1.06], hoehe=NULL,
             grund=[w(*p) for p in ((-64., -88.), (-63., -120.), (-50., -140.), (-46., -160.), (-10., -178.), (28., -160.), (64., -112.), (82., -82.), (102., -68.), (126., -48.), (128., 14.), (96., 22.), (60., 12.), (46., 40.), (64., 108.), (62., 136.), (40., 162.), (0., 146.), (-32., 74.), (-56., 52.), (-62., 26.), (-60., -40.))])


ALLE = dict(uhrturm=torre_del_reloj, kathedrale=cartagena_cathedral, mauer_nord=mauer_nord, mauer_sued=mauer_sued, castillo=castillo)
if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[w](a[0], a[1])
