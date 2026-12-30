# Cusco (Strecke cusco): Kathedrale mit El Triunfo und Sagrada Familia, Compañía de Jesús, Inkamauer Hatun Rumiyoc mit dem Stein der zwölf Ecken, San Blas, Zickzackmauern von Sacsayhuamán.
# Achsen: Kirchen mit Schauwand bei -y (nord = Schauseite - 180), Hatun Rumiyoc: Mauer entlang x, Straße bei -y; Sacsayhuamán genordet. z = 0 Boden vor dem Eingang.
# Aufruf: blender -b --factory-startup -P mark_cusco.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_latein import *  # noqa: E402,F403
from mark_latein import F, DATEN, Boden, _schnitt  # noqa: E402


def stoffe(M):
    """Rötlicher Andesit der Kolonialkirchen, Ziegeldächer, grüne und braune Holztore"""
    allgemein(M)
    M.foto('stein', 'sandstone_blocks_05', 2.6, einfarbig=True, hell=.29, farbe=(1.55, 1., .74), schmutz=.45, var=.14, streifen=.35, patina=.12, dreck=(.09, .06, .045))
    M.foto('glatt', 'Rock019', 2.4, einfarbig=True, hell=.29, farbe=(1.52, 1., .74), schmutz=.4, var=.12, streifen=.35, patina=.1, dreck=(.09, .06, .045), nk=.6)
    M.foto('sockel', 'sandstone_blocks_05', 2.6, einfarbig=True, hell=.16, farbe=(1.25, 1., .80), schmutz=.5, var=.12, streifen=.2)
    M.foto('dach', 'clay_roof_tiles_02', 2.5, einfarbig=True, hell=.13, farbe=(2.0, 1., .55), schmutz=.4, var=.18, patina=.05, streifen=.2)
    M.farbton('unter', (.05, .035, .025), rau=.9)
    M.foto('tuer', 'brown_planks_05', 1.6, kachel=False, einfarbig=True, hell=.035, farbe=(.75, 1.1, .75), dichte=4.)
    M.foto('putz', 'plastered_wall', 2.5, einfarbig=True, hell=.58, farbe=(1.05, 1., .90), schmutz=.4, var=.07, streifen=.4, dreck=(.24, .20, .15))


def kuppelchen(B, m, r, z, h, mat='stein', n=(16, 10, 6)):
    B.N.dreh([(r * 1.12, z - .25), (r * 1.12, z)] + halbkugel(r, z, h, .0, (6, 4, 2)[B.st]), mat, n=n[B.st], mitte=m, zu=False)


# ---------- Kathedrale ----------
def kathedrale(B):
    st, N = B.st, B.N
    X0, X1, Y = -26.4, 20.9, -43.6
    T = 12.2
    a, b = (X0, Y), (X1, Y)
    u_ = lambda x: x - X0
    xm = (X0 + X1) / 2
    # Schauwand: Türme und Mittelfeld in einer Flucht bis zum Hauptgesims
    m1, m2, mt = X0 + T / 2, X1 - T / 2, xm
    nf = lambda x, z, w, h: bogen(u_(x), z, w, h, 'dunkel', .5, .3, st)
    tor = lambda x, w, h: bogen(u_(x), F, w, h - F, 'tuer', .9, .35, st, gross=True)
    luecken = [tor(mt, 4.4, 5.4), tor(X0 + T + 2.1, 2.8, 3.2), tor(X1 - T - 2.1, 2.8, 3.2), nf(X0 + T + 2.1, 10.4, 1.7, 2.0), nf(X1 - T - 2.1, 10.4, 1.7, 2.0), eckig(u_(m1), 7.2, 1.2, 1.7, 'dunkel'), eckig(u_(m2), 7.2, 1.2, 1.7, 'dunkel')]
    wand(B, a, b, F, 16.4, 'stein', luecken)
    P = B.lage(a, b)
    if st < 2:
        for x, w in ((X0 + .9, 1.8), (X0 + T - .7, 1.4), (X1 - T + .7, 1.4), (X1 - .9, 1.8), (X0 + T + 4.4, .9), (X1 - T - 4.4, .9)):
            B.kasten(a, b, u_(x) - w / 2, u_(x) + w / 2, F, 15.4, 0, .45, 'stein', ohne='uo')
        B.kasten(a, b, 0, X1 - X0, .0, 1.1, 0, .16, 'sockel', ohne='u') if False else None
        B.uhr(a, b, u_(m1), 12.6, 1.05, 'putz', 'eisen_')
    schauwand(B, a, b, u_(mt), [dict(z0=0, z1=8.8, w=8.2, s=(3.7, 5.3, 7.1), r=.50, v=1.7), dict(z0=8.8, z1=15.0, w=6.6, s=(2.3, 3.9, 5.6), r=.40, v=1.4)], 'glatt')
    if st == 0:
        x = mt
        B.kasten(a, b, u_(x) - 1.6, u_(x) + 1.6, 9.8, 14.0, 0, .35, 'glatt', ohne='u')
        tafel(B, a, b, u_(x), 10.4, 1.7, 2.9, 'dunkel', .38)
    B.kasten(a, b, u_(mt) - 6.6, u_(mt) + 6.6, 15.0, 17.4, 0, .9, 'glatt', ohne='u')
    rundgiebel(B, a, b, u_(mt), 5.4, 17.4, 4.6, .9, .35, 'glatt', 'stein', .75)
    if st < 2:
        tafel(B, a, b, u_(mt), 17.9, 1.9, 2.5, 'dunkel', .42)
        B.kreuz(mt, Y - .2, 22.4, 1.8, 'eisen_', .2)
        for x in (-5.9, -3.9, 3.9, 5.9):
            zinnchen(B, mt + x, Y - .4, 17.4 if abs(x) > 5 else 19.6, 2., 'glatt')
    # Seiten der Türme und Langhaus
    for x0 in (X0, X1 - T):
        x1 = x0 + T
        N.wand((x1, Y + T), (x0, Y + T), 14., 16.4, 'stein')
        for s, xx in (('w', x0), ('e', x1)):
            if xx in (X0, X1):
                c, d = seite(x0, Y, x1, Y + T, s)
                wand(B, c, d, F, 16.4, 'stein', [eckig(T / 2, 7.2, 1.2, 1.7, 'dunkel')])
            else:
                N.wand(*seite(x0, Y, x1, Y + T, s), 14., 16.4, 'stein')
        r = rechteck(x0, Y, x1, Y + T)
        gebaelk(B, r, 15.4, 1.3, .8, 'glatt')
        flach(B, x0, Y, x1, Y + T, 16.7, 'sockel')
        i = .9
        turmstube(B, x0 + i, Y + i, x1 - i, Y + T - i, 16.6, 24.4, 'stein', 2, 2.2, .46, pf=1.3)
        flach(B, x0 + i, Y + i, x1 - i, Y + T - i, 25.2, 'sockel')
        c = (x0 + T / 2, Y + T / 2)
        kuppelchen(B, c, 3.7, 25.5, 2.6, 'glatt')
        laterne(B, c, .7, 28., 1.2, 'glatt', 'glatt', False)
        for e in (0, 1, 2, 3):
            for f in ((0, 0), (.5, 0)):
                p, q = r[e], r[(e + 1) % 4]
                k = f[0]
                x, y = p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k
                x, y = c[0] + (x - c[0]) * .82, c[1] + (y - c[1]) * .82
                zinnchen(B, x, y, 25.2, 3.2 if k == 0 else 2.6, 'glatt')
    # Mittelfeld: Gesims, Brüstung mit Zierspitzen
    c, d = (X0 + T, Y), (X1 - T, Y)
    gebaelk(B, [c, d], 15.6, 1.1, .6, 'glatt', zu=False)
    N.quader(c[0], Y, 16.4, d[0], Y + 1., 17.9, 'stein', ohne='u')
    flach(B, c[0], Y + .5, d[0], Y + T + 1., 16.4, 'sockel')
    for x in (1.2, 3.4, 5.4):
        for s in (c[0] + x, d[0] - x):
            zinnchen(B, s, Y + .5, 17.9, 2.4, 'glatt')
    # Langhaus: Seitenwände mit Strebepfeilern, Fenster, flache Ziegeldächer über drei Schiffen
    for s in (0, 1):
        p, q = ((X1, Y + T), (26.2, 44.3)) if s == 0 else ((-16.5, 46.7), (X0, Y + T))
        L = math.dist(p, q)
        n = 8
        wand(B, p, q, F, 15.2, 'stein', [bogen(L * (i + .5) / n, 9.2, 1.6, 2., 'dunkel', .5, .22, st) for i in range(n)])
        for i in range(1, n) if st < 2 else ():
            B.kasten(p, q, L * i / n - .9, L * i / n + .9, F, 13.8, 0, 1.2, 'stein', ohne='u', fase=1.)
        if st == 0:
            B.kasten(p, q, 0, L, 14.7, 15.2, 0, .4, 'glatt', ohne='o')
    wand(B, (26.2, 44.3), (-16.5, 46.7), F, 15.2, 'stein')
    y0, y1 = Y + 1., 45.5
    k0, k1 = (X0, X1), (-16.5, 26.2)
    X = lambda t, y: (k0[0] + (k1[0] - k0[0]) * (y - Y) / (y1 - Y)) * (1 - t) + (k0[1] + (k1[1] - k0[1]) * (y - Y) / (y1 - Y)) * t
    ya = Y + T
    for t0, t1, z0, z1 in ((0., .36, 15.3, 17.2), (.64, 1., 17.2, 15.3)):
        N.schraeg([(X(t0, ya), ya, z0), (X(t1, ya), ya, z1), (X(t1, y1), y1, z1), (X(t0, y1), y1, z0)], 'dach')
    for t, s in ((.36, -1), (.64, 1)):
        g = [(X(t, ya), ya, 15.), (X(t, y1), y1, 15.), (X(t, y1), y1, 18.4), (X(t, ya), ya, 18.4)]
        N.flaeche(g if s > 0 else g[::-1], 'stein')
    for t0, t1, z0, z1 in ((.35, .5, 18.4, 19.6), (.5, .65, 19.6, 18.4)):
        N.schraeg([(X(t0, ya), ya, z0), (X(t1, ya), ya, z1), (X(t1, y1), y1, z1), (X(t0, y1), y1, z0)], 'dach')
    N.flaeche([(X(.64, ya), ya, 14.), (X(.36, ya), ya, 14.), (X(.36, ya), ya, 18.4), (X(.5, ya), ya, 19.6), (X(.64, ya), ya, 18.4)][::-1], 'stein')
    N.flaeche([(X(1, y1), y1, 14.5), (X(0, y1), y1, 14.5), (X(0, y1), y1, 15.3), (X(.36, y1), y1, 18.4), (X(.5, y1), y1, 19.6), (X(.64, y1), y1, 18.4), (X(1, y1), y1, 15.3)], 'stein')
    kuppelchen(B, (X(.5, 22), 22.), 5., 19., 3.4, 'glatt')
    # Freitreppe vor der Schauwand
    x0, x1 = X0 - 6., X1 + 5.
    n = (8, 4, 1)[st]
    N.flaeche([(x0, Y - 5.2, .02), (x1, Y - 5.2, .02), (x1, Y, .02), (x0, Y, .02)], 'pflaster')
    for i in range(n):
        N.quader(x0 - .38 * (i + 1) * 8 / n, Y - 5.2 - .38 * (i + 1) * 8 / n, -.19 * (i + 2) * 8 / n - 2.4, x1 + .38 * (i + 1) * 8 / n, Y - 5.2 - .38 * i * 8 / n, -.19 * (i + 1) * 8 / n, 'sockel', ohne='un')
    N.quader(x0, Y - 5.2, F - 1, x1, Y, .02, 'sockel', ohne='uon')
    # El Triunfo rechts, Sagrada Familia links
    for x0, y0, x1, y1, h, u, w in ((24.5, -1.8, 50.2, 37.5, 11.5, 12.8, 1.), (-40.6, -19.2, -25.6, 25.4, 12.5, 7.5, .8)):
        a, b = (x0, y0), (x1, y0)
        L = x1 - x0
        koerper(B, x0, y0, x1, y1, F, h, 'stein', {'s': [bogen(u, F, 3. * w, 4. - F, 'tuer', .8, .4, st, gross=True), bogen(u, 7.4, 1.6, 1.8, 'dunkel', .5, .3, st)],
                                                  'e': [bogen(v, 7., 1.5, 1.8, 'dunkel', .5, .2, st) for v in (6, 14, 22, 30)], 'w': [bogen(v, 7., 1.5, 1.8, 'dunkel', .5, .2, st) for v in (8, 16, 24, 32)]})
        schauwand(B, a, b, u, [dict(z0=0, z1=6.6, w=4.4 * w, s=(2.4 * w, 3.7 * w), r=.32, v=1.), dict(z0=6.6, z1=11., w=3.4 * w, s=(1.6 * w, 2.7 * w), r=.26, v=.8)], 'glatt')
        rundgiebel(B, a, b, u, 4.2 * w, h - .1, 2.6, .5, .1, 'glatt', 'stein', .5)
        gebaelk(B, rechteck(x0, y0, x1, y1), h - .9, .9, .5, 'glatt')
        walm(B, x0, y0 + 1., x1, y1, h, h + 2.4, 6., 'dach', 'dach')
        if st < 2:
            for q in (.6, L * .22, L * .78, L - .6):
                zinnchen(B, x0 + q, y0 + .4, h, 2., 'glatt')
        if x0 > 0:
            c = ((x0 + x1) / 2, 18.)
            B.eck([(5.2, h + 1.), (5.2, h + 4.2)], 'stein', c)
            kuppelchen(B, c, 5.1, h + 4.2, 3.6, 'glatt')
            laterne(B, c, .8, h + 7.7, 1.4, 'glatt', 'glatt')
        else:
            B.kreuz((x0 + x1) / 2, y0, h + 2.6, 1.4, 'eisen_', .15)


def cusco_cathedral(lib, aus):
    LA, LO, NO = -13.516271, -71.97785, 51.
    M = Mal('cusco-cathedral', lib, aus, name='Catedral del Cusco', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    M.foto('pflaster', 'cobblestone_floor_08', 3., einfarbig=True, hell=.17, farbe=(1.08, 1., .88), schmutz=.3, var=.1)

    def netze(st):
        B = Bau(M, 'kath%d' % st, st)
        kathedrale(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Catedral del Cusco', wikidata='Q2942347', sicht=2500, front=231., hoehe=3405.6, deckt=['cusco-cathedral', 'jesus-mary-and-joseph-s-church'],
             grund=[w(*p) for p in ((-36, -53), (29, -53), (29, -8), (53, -3), (62, 35), (26, 47), (-19, 49), (-20, 28), (-43, 28), (-42, -21), (-33, -22))])


# ---------- Compañía de Jesús ----------
def compania(B):
    st, N = B.st, B.N
    X0, X1, Y = -9.8, 12.1, -36.6
    T = 6.4
    xm = (X0 + X1) / 2
    a, b = (X0, Y), (X1, Y)
    u_ = lambda x: x - X0
    H = 20.5
    wand(B, a, b, F, H, 'stein', [bogen(u_(xm), F, 3.6, 4.6 - F, 'tuer', 1., .4, st, gross=True), bogen(u_(xm), 15.2, 2.2, 1.9, 'dunkel', .6, .3, st)]
         + [eckig(u_(x), z, .8, 1.3, 'dunkel') for x in (X0 + T / 2, X1 - T / 2) for z in (6.4, 12.6)])
    schauwand(B, a, b, u_(xm), [dict(z0=0, z1=7.8, w=4.5, s=(2.5, 3.7), r=.38, v=1.6), dict(z0=7.8, z1=13.9, w=4.2, s=(1.9, 3.3), r=.33, v=1.4), dict(z0=13.9, z1=18.8, w=3.6, s=(1.7, 2.9), r=.27, v=1.1)], 'glatt')
    if st == 0:
        B.kasten(a, b, u_(xm) - 1.3, u_(xm) + 1.3, 8.8, 12.6, 0, .4, 'glatt', ohne='u')
        tafel(B, a, b, u_(xm), 9.2, 1.7, 2.9, 'dunkel', .43)
    if st < 2:
        for x, w in ((X0 + .45, .9), (X0 + T - .45, .9), (X1 - T + .45, .9), (X1 - .45, .9)):
            B.kasten(a, b, u_(x) - w / 2, u_(x) + w / 2, F, H - 1.2, 0, .35, 'stein', ohne='uo')
        for z in (8., 14.):
            for x0 in (X0, X1 - T):
                B.kasten(a, b, u_(x0), u_(x0) + T, z, z + .35, 0, .5, 'glatt')
    # Dreipassgesims über der Mitte
    rundgiebel(B, a, b, u_(xm), 4.5, 18.4, 4.6, 1.3, .3, 'glatt', 'stein', .8)
    N.quader(X0 + T, Y, H - .5, X1 - T, Y + 1.4, H + .6, 'stein', ohne='u')
    flach(B, X0 + T, Y + 1., X1 - T, Y + T, H - .2, 'sockel')
    if st < 2:
        B.kreuz(xm, Y - .4, 23., 1.5, 'eisen_', .16)
        for s in (-1, 1):
            zinnchen(B, xm + s * 4., Y - .4, 21., 1.9, 'glatt')
    for x0 in (X0, X1 - T):
        x1 = x0 + T
        for s in 'wen':
            wand(B, *seite(x0, Y, x1, Y + T, s), F if s != 'n' else 10., H, 'stein', [eckig(T / 2, 12.6, .8, 1.3, 'dunkel')] if s != 'n' else ())
        r = rechteck(x0, Y, x1, Y + T)
        gebaelk(B, r, H - 1.4, 1.7, 1.0, 'glatt')
        flach(B, x0, Y, x1, Y + T, H + .3, 'sockel')
        i = .55
        turmstube(B, x0 + i, Y + i, x1 - i, Y + T - i, H + .3, H + 7., 'stein', 1, 2., .52, pf=.9, ges=.6)
        c = (x0 + T / 2, Y + T / 2)
        flach(B, x0 + i, Y + i, x1 - i, Y + T - i, H + 7.8, 'sockel')
        B.eck([(2.1, H + 7.8), (2.1, H + 9.2)], 'stein', c)
        kuppelchen(B, c, 2.1, H + 9.2, 2.4, 'glatt')
        B.kreuz(c[0], c[1], H + 11.8, 1.3, 'eisen_', .2)
        for p, q in r:
            zinnchen(B, c[0] + (p - c[0]) * .84, c[1] + (q - c[1]) * .84, H + 7.8, 2.9, 'glatt')
    # Schiff, Querhaus, Tambourkuppel
    x0, x1, y0, y1 = -8.2, 10.6, Y + T - .5, 29.5
    n = 5
    ls = [bogen((y1 - y0) * (i + .5) / n, 9.5, 1.5, 1.8, 'dunkel', .5, .2, st) for i in range(n)]
    koerper(B, x0, y0, x1, y1, F, 15.6, 'stein', {'e': ls, 'w': ls}, 's')
    N.flaeche([(x0, y0, 12.), (x1, y0, 12.), (x1, y0, 15.6), (xm, y0, 19.), (x0, y0, 15.6)], 'stein')
    B.sattel((x1 - x0) / 2, y0, y1, 15.6, 19., .5, .1, x=(x0 + x1) / 2, first='dach')
    if st < 2:
        for x, k in ((x1, 0), (x0, 1)):
            p, q = ((x1, y0), (x1, y1)) if k == 0 else ((x0, y1), (x0, y0))
            for i in range(1, n):
                B.kasten(p, q, (y1 - y0) * i / n - .7, (y1 - y0) * i / n + .7, F, 13.6, 0, 1.3, 'stein', ohne='u', fase=1.)
    c = (xm, 9.)
    koerper(B, xm - 8., 1., xm + 8., 17., 14., 19.2, 'stein')
    gebaelk(B, rechteck(xm - 8., 1., xm + 8., 17.), 18.4, .9, .5, 'glatt')
    flach(B, xm - 8., 1., xm + 8., 17., 19.3, 'dach')
    B.eck([(6.6, 19.2), (6.6, 23.6)], 'stein', c)
    if st < 2:
        ring = B.ringn(6.6, c)
        for i in range(8):
            p, q = ring[i], ring[(i + 1) % 8]
            tafel(B, p, q, math.dist(p, q) / 2, 20.4, 1.3, 2.2, 'dunkel', .03)
        B.gesims(ring, 23.4, 'glatt', .4, .6)
    N.dreh(halbkugel(6.7, 23.8, 5.2, 1., (8, 5, 3)[st]), 'glatt', n=(24, 14, 8)[st], mitte=c, zu=False)
    laterne(B, c, 1., 28.9, 2.2, 'glatt', 'glatt')
    # Seitenkapelle Lourdes links (San Ignacio): niedriger Bau mit eigenem Tor
    a, b = (-16.6, -32.4), (-9.6, -32.4)
    koerper(B, -16.6, -32.4, -8.2, 18., F, 10.5, 'stein', {'s': [bogen(3.6, F, 2.2, 3.2 - F, 'tuer', .7, .35, st, gross=True), bogen(3.6, 6.8, 1.2, 1.2, 'dunkel', .4, .25, st)],
                                                          'w': [bogen(v, 6., 1.4, 1.6, 'dunkel', .5, .2, st) for v in (8, 18, 28, 38)]}, 'e')
    schauwand(B, a, b, 3.6, [dict(z0=0, z1=5.6, w=2.9, s=(2.1,), r=.28, v=.8)], 'glatt')
    rundgiebel(B, a, b, 3.6, 2.4, 10.4, 1.7, .4, .1, 'glatt', 'stein', .4)
    gebaelk(B, [(-16.6, 18.), (-16.6, -32.4), (-8.2, -32.4)], 9.7, .9, .45, 'glatt', zu=False)
    N.flaeche([(-16.6, -32.1, 10.3), (-8.2, -32.1, 10.3), (-8.2, -32.1, 12.6)], 'stein')
    N.schraeg([(-17., -32.4, 10.4), (-8.2, -32.4, 12.6), (-8.2, 18.3, 12.6), (-17., 18.3, 10.4)], 'dach')


def church_of_the_society(lib, aus):
    LA, LO, NO = -13.517601, -71.978005, 149.6
    M = Mal('church-of-the-society-of-jesus', lib, aus, name='Iglesia de la Compañía de Jesús', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M)

    def netze(st):
        B = Bau(M, 'comp%d' % st, st)
        compania(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Iglesia de la Compañía de Jesús', wikidata='Q2920128', sicht=2500, front=329.6, hoehe=3402.9,
             grund=[w(*p) for p in ((-18, -38.5), (13.5, -38.5), (13.5, 3), (24, 4), (22, 33), (-16, 31), (-19.5, 19))])


# ---------- Hatun Rumiyoc ----------

def zwoelf(Z, um):
    """Ersetzt die Umgebung des Punktes um durch einen Stein mit zwölf Ecken: vereinigt Nachbarzellen, bis der Umriss zwölf deutliche Ecken hat"""
    def ecken(p):
        n, k = len(p), []
        for i in range(n):
            a, b, c = p[i - 1], p[i], p[(i + 1) % n]
            w = math.degrees(math.atan2((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]), (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])))
            if abs(w) > 9:
                k.append(b)
        return k
    import itertools
    nah = sorted(range(len(Z)), key=lambda i: math.dist(Z[i][1], um))[:9]
    beste = None
    for n in (2, 3, 4):
        for c in itertools.combinations(nah, n):
            p = vereinige([Z[i][0] for i in c])
            if not p or len(ecken(p)) != 12:
                continue
            xs, ys = [q[0] for q in p], [q[1] for q in p]
            b, h = max(xs) - min(xs), max(ys) - min(ys)
            fl = abs(sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))) / 2
            g = abs(b / h - 1.25) + 3 * (1 - fl / (b * h)) + math.dist(um, ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2)) * .4
            if beste is None or g < beste[0]:
                beste = (g, c, p)
    if not beste:
        return Z
    _, c, p = beste
    m = (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))
    return [z for i, z in enumerate(Z) if i not in c] + [(p, m, 1.7)]


def hatun(M, st):
    """Mauer des Palastes von Inca Roca (37 m, 5 m hoch, grünlicher Diorit), darüber der weiß verputzte Erzbischofspalast mit Balkonen und Ziegeldach"""
    B = Bau(M, 'hatun%d' % st, st)
    N = B.N
    Y = 3.45
    r = zufall(12)
    X0, X1 = -38.4, -1.3
    L, H = X1 - X0, 5.2
    # Gelände fällt nicht entlang der Mauer, die Straße steigt leicht nach +x an
    hoch = lambda u: H + .02 * u
    gr = lambda z: max(.52, 1.02 - .085 * max(0, z)) * (1, 1, 3)[st]
    Z = zellen(L, -1.6, hoch, gr, r, wild=.26, gross=.06)
    Z = zwoelf(Z, (31.8, 1.55)) if st < 2 else Z                                   # x = -6,6: gut in Augenhöhe
    mats = ['inka', 'inka', 'inka2']
    steinwand(N, (X0, Y), (X1, Y), -1.6, hoch, lambda u: .0, gr, r, st, mats, bauch=.055, fase=.05, tiefe=1.0, neig=.075, extra=Z)
    if st < 2:
        N.flaeche([(X0, Y + .2, -1.6), (X1, Y + .2, -1.6), (X1, Y + .55, H + .9), (X0, Y + .55, H + .1)], 'fuge')
    # Oberbau
    y0 = Y + .72
    z0, z1 = H - .2, 9.6
    a, b = (X0, y0), (X1, y0)
    n = 7
    ls = [eckig(L * (i + .5) / n, 6.6, 1.15, 2.1, 'tuer', 'holz', .14) for i in range(n)]
    wand(B, a, b, z0, z1, 'putz', ls)
    if st < 2:
        for i in (1, 3, 5):
            u = L * (i + .5) / n
            B.kasten(a, b, u - 1.3, u + 1.3, 6.3, 6.55, 0, .75, 'holz')
            for q in (-1, 1):
                B.kasten(a, b, u + q * .9 - .07, u + q * .9 + .07, 5.9, 6.3, 0, .6, 'holz')
            P = B.lage(a, b)
            for c, d in (((u - 1.3, .72), (u + 1.3, .72)), ((u - 1.3, 0.), (u - 1.3, .72)), ((u + 1.3, .72), (u + 1.3, 0.))):
                l = math.dist(c, d)
                N.flaeche([P(c[0], 6.55, c[1]), P(d[0], 6.55, d[1]), P(d[0], 7.55, d[1]), P(c[0], 7.55, c[1])], 'gitter', uv=[(0, 0), (l, 0), (l, 1), (0, 1)])
                B.kasten(P(*[c[0], 0, c[1]])[:2], P(*[d[0], 0, d[1]])[:2], 0, l, 7.5, 7.6, -.05, .03, 'holz')
    # Hofhaus: Seiten und Rückwand, Pultdächer
    wand(B, (X1, y0), (X1, 9.4), F, z1, 'putz')
    wand(B, (X1, 9.4), (7.4, 9.4), F, 7.4, 'putz', [eckig(4.4, F, 2., 2.7 - F, 'tuer', gross=True)])
    wand(B, (7.4, 9.4), (7.4, 22.8), F, 7.4, 'putz')
    wand(B, (7.4, 22.8), (-15.9, 22.8), F, 7.4, 'putz')
    wand(B, (-15.9, 22.8), (-15.9, 12.9), F, 7.4, 'putz')
    wand(B, (-15.9, 12.9), (X0, 12.9), F, z1, 'putz')
    wand(B, (X0, 12.9), (X0, y0), F, z1, 'putz')
    sattel_x(B, y0, 12.9, X0, X1, z1, z1 + 2.3, .75, .3)
    for x, s in ((X0, -1), (X1, 1)):
        p = [(x, y0, z1), (x, 12.9, z1), (x, (y0 + 12.9) / 2, z1 + 2.2)]
        N.flaeche(p if s > 0 else p[::-1], 'putz')
    walm(B, -15.9, 9.4, 7.4, 22.8, 7.4, 9.6, 5., 'dach', 'dach')
    return N


def twelve_angle_stone(lib, aus):
    LA, LO, NO = -13.51601, -71.976249, 332.2
    M = Mal('twelve-angle-stone', lib, aus, name='Hatun Rumiyoc', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M)
    k = dict(einfarbig=True, schmutz=.3, streifen=.25, patina=.05, dreck=(.12, .10, .08), dichte=1.6, streu=True)
    M.foto('inka', 'Rock019', 1.7, hell=.27, farbe=(1.12, 1., .84), var=.16, nk=.8, **k)
    M.foto('inka2', 'Rock019', 1.7, hell=.23, farbe=(1.22, 1., .82), var=.16, nk=.8, **k)
    M.farbton('fuge', (.03, .026, .022), rau=.95)
    M.foto('holz', 'brown_planks_05', 1.6, einfarbig=True, hell=.06, farbe=(1.5, 1., .62), schmutz=.3)
    M.foto('gitter', 'brown_planks_05', 1., einfarbig=True, hell=.06, farbe=(1.5, 1., .62), gitter=(3, .2, .10, 0.))
    abschluss(M, lambda st: hatun(M, st), (.06, .3, 1.4), glatt=40.)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Piedra de los Doce Ángulos, Hatun Rumiyoc', wikidata='Q3395860', sicht=700, front=152.2, deckt=['twelve-angle-stone', 'museum-of-religious-art'],
             grund=[w(*p) for p in ((-39.5, 2.9), (-.8, 2.9), (0, 8.6), (8.4, 8.6), (8.4, 24), (-16.5, 24), (-16.5, 14), (-27, 14), (-27, 46), (-39.5, 46))])


# ---------- San Blas ----------
def blas(B):
    """Schlichte Lehmkirche, weiß gekalkt: Giebelfront mit Steintor, Ziegeldach, seitlich die Glockenmauer mit drei Bögen"""
    st, N = B.st, B.N
    x0, x1, y0, y1 = -1., 11.7, 1.1, 44.
    a, b = (x0, y0), (x1, y0)
    L, xm = x1 - x0, (x0 + x1) / 2
    H, G = 7.6, 4.4
    wand(B, a, b, F, H, 'putz', [bogen(L / 2, F, 2.4, 2.9 - F, 'tuer', .9, .45, st, gross=True), eckig(L / 2, 5.6, 1.3, 1.6, 'tuer', 'stein', .2)], giebel=G)
    wand(B, (x1, y0), (x1, y1), F, H, 'putz', [eckig(v, 4.6, 1., 1.4, 'dunkel', 'putz', .1) for v in (9, 19, 29, 38)] + [bogen(24., F, 2., 2.4 - F, 'tuer', .8, .35, st, gross=True)])
    wand(B, (x1, y1), (x0, y1), F, H, 'putz', giebel=G)
    wand(B, (x0, y1), (x0, y0), F, H, 'putz', [eckig(v, 4.6, 1., 1.4, 'dunkel', 'putz', .1) for v in (9, 19, 29, 38)])
    B.sattel(L / 2, y0, y1, H, H + G, .7, .55, x=xm, first='dach')
    if st < 2:
        for y in (10., 20., 30., 40.):
            for s, p, q in ((1, (x1, y0), (x1, y1)), (-1, (x0, y1), (x0, y0))):
                u = y - y0 if s > 0 else y1 - y
                B.kasten(p, q, u - .8, u + .8, F, 5.2, 0, 1.1, 'putz', ohne='u', fase=1.2)
        for q in (-1, 1):
            B.kasten(a, b, L / 2 + q * 2.1 - .35, L / 2 + q * 2.1 + .35, F, 4.7, 0, .3, 'glatt', ohne='u')
        B.kasten(a, b, L / 2 - 2.7, L / 2 + 2.7, 4.7, 5.2, 0, .45, 'glatt')
        B.kreuz(xm, y0, H + G, 1.4, 'eisen_', .14)
    # Glockenmauer links
    X0, X1, Y = -6.9, -.9, 2.
    a, b = (X0, Y), (X1, Y)
    W = X1 - X0
    f = [bogen(u, z, 1.15, 1.7, None, 1.5, .16, st, gross=True) for u, z in ((1.7, 7.4), (4.3, 7.4))]
    N.wand(a, b, F, 10.6, 'putz', B.grob(f), tiefe=1.5, plan=B.M.plan((0, -1, 0)))
    N.wand((X1, Y + 1.5), (X0, Y + 1.5), F, 10.6, 'putz', B.grob([dict(l, tief=.02, gewaende=None) for l in f]), tiefe=.02, plan=B.M.plan((0, 1, 0)))
    N.wand((X1, Y), (X1, Y + 1.5), F, 10.6, 'putz')
    N.wand((X0, Y + 1.5), (X0, Y), F, 10.6, 'putz')
    N.quader(X0 - .3, Y - .3, 10.6, X1 + .3, Y + 1.8, 10.95, 'glatt')
    m = (X0 + X1) / 2
    N.wand((m - 1.7, Y), (m + 1.7, Y), 10.95, 13.2, 'putz', B.grob([bogen(1.7, 11.3, 1., 1., None, 1.5, .14, st, gross=True)]), tiefe=1.5, plan=B.M.plan((0, -1, 0)), giebel=.9)
    N.wand((m + 1.7, Y + 1.5), (m - 1.7, Y + 1.5), 10.95, 13.2, 'putz', B.grob([bogen(1.7, 11.3, 1., 1., None, .02, None, st, gross=True)]), tiefe=.02, plan=B.M.plan((0, 1, 0)), giebel=.9)
    for s in (-1, 1):
        p = [(m + s * 1.7, Y, 10.95), (m + s * 1.7, Y + 1.5, 10.95), (m + s * 1.7, Y + 1.5, 13.2), (m + s * 1.7, Y, 13.2)]
        N.flaeche(p if s > 0 else p[::-1], 'putz')
        p = [(m + s * 2., Y - .3, 13.1), (m + s * 2., Y + 1.8, 13.1), (m, Y + 1.8, 14.25), (m, Y - .3, 14.25)]
        B.dach(p if s > 0 else p[::-1], (0, 1, 2, 3), 'dach', 'dach', .2)
    for x, z, r in ((X0 + 1.7, 9.8, .42), (X0 + 4.3, 9.8, .42), (m, 12.7, .34)):
        glocke(B, x, Y + .75, z, r)
    # Sakristei links hinten
    koerper(B, -6.1, 29.6, -1., 39.2, F, 5., 'putz', {'w': [eckig(4.8, 2., 1., 1.3, 'dunkel', 'putz', .1)]}, 'e')
    N.schraeg([(-6.6, 29.2, 4.9), (-1., 29.2, 6.6), (-1., 39.6, 6.6), (-6.6, 39.6, 4.9)], 'dach')
    N.flaeche([(-6.1, 29.6, 4.9), (-1., 29.6, 4.9), (-1., 29.6, 6.6)], 'putz')


def san_blas(lib, aus):
    LA, LO, NO = -13.5150, -71.9745, 48.5
    M = Mal('san-blas-cusco', lib, aus, name='Templo de San Blas', gross=1.8, orm=True, atlas=(1024, 1024, 512))
    stoffe(M)

    def netze(st):
        B = Bau(M, 'blas%d' % st, st)
        blas(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Templo de San Blas', sicht=900, front=228.5, grund=[w(*p) for p in ((-8, 0), (13, 0), (13, 45.5), (-8, 45.5))])


# ---------- Sacsayhuamán ----------
NULL = 3575.


def _krone(l, H, art, hoehe):
    """Mauerkrone: Höhe je Ecke der Linie, über 14 m gemittelt, damit benachbarte Zacken nicht wie einzelne Türme springen. Liefert [(x, y, z)]"""
    roh, s = [], [0.]
    for i, (x, y) in enumerate(l):
        p, q = l[max(0, i - 1)], l[min(len(l) - 1, i + 1)]
        d = math.dist(p, q) or 1.
        nx, ny = -(q[1] - p[1]) / d, (q[0] - p[0]) / d             # nach Norden, vor die Mauer
        f, h = min(H(x, y), H(x + nx * 1.5, y + ny * 1.5)), max(H(x - nx * 4., y - ny * 4.), H(x - nx * 1.5, y - ny * 1.5))
        roh.append((max(f + hoehe, h + .9) if art == 'oben' else max(h + .95, f + 2.6), f + 2.2))
        if i:
            s.append(s[-1] + math.dist(l[i - 1], (x, y)))
    aus = []
    for i, (x, y) in enumerate(l):
        g = [max(0., 1 - abs(t - s[i]) / 14.) for t in s]
        aus.append((x, y, max(roh[i][1], sum(a * b[0] for a, b in zip(g, roh)) / sum(g))))
    return aus


def _gehrung(krone, i, nach):
    """Wie weit rückt das Ende der Mauer an der Ecke i je Meter Rücksprung in die Mauer hinein; nach: Nachbarecke, zu der diese Mauer läuft"""
    if not 0 < i < len(krone) - 1:
        return 0.
    (wx, wy, _), (x, y, _), (ox, oy, _) = krone[i - 1:i + 2]
    lw, lo = math.dist((wx, wy), (x, y)) or 1., math.dist((ox, oy), (x, y)) or 1.
    w, o = ((wx - x) / lw, (wy - y) / lw), ((ox - x) / lo, (oy - y) / lo)
    nw, no = (w[1], -w[0]), (-o[1], o[0])
    k = 1 + nw[0] * no[0] + nw[1] * no[1]
    e = o if nach > 0 else w
    return max(-1.6, min(1.6, -((nw[0] + no[0]) * e[0] + (nw[1] + no[1]) * e[1]) / max(k, .2)))


def _ecksteine(N, krone, lot, H, r, st, aus=lambda x: False):
    """Große Ecksteine an den vorspringenden Zacken: schließen den Keil zwischen den nach innen geneigten Mauern"""
    for (wx, wy, _), (x, y, k), (ox, oy, _) in zip(krone, krone[1:], krone[2:]):
        lw, lo = math.dist((wx, wy), (x, y)), math.dist((ox, oy), (x, y))
        if min(lw, lo) < 1.2 or aus(x):
            continue
        w, o = ((wx - x) / lw, (wy - y) / lw), ((ox - x) / lo, (oy - y) / lo)
        nw, no = (w[1], -w[0]), (-o[1], o[0])
        d = nw[0] * no[0] + nw[1] * no[1]
        if w[0] * no[0] + w[1] * no[1] > -.12 or d < -.75:        # einspringend, fast gerade oder zu spitz
            continue
        m = ((nw[0] + no[0]) / (1 + d), (nw[1] + no[1]) / (1 + d))
        un = H(x, y) - 1.7
        E = lambda z, v: (x + m[0] * (v - .10 * (z - lot)), y + m[1] * (v - .10 * (z - lot)))

        def stein(z0, z1, v, bw, bo, mat, zu=True):
            p = [[(e_[0] + w[0] * bw, e_[1] + w[1] * bw, z), (*e_, z), (e_[0] + o[0] * bo, e_[1] + o[1] * bo, z)] for z, e_ in ((z0, E(z0, v)), (z1, E(z1, v)))]
            (a0, b0, c0), (a1, b1, c1) = p
            for q in ([b0, a0, a1, b1], [c0, b0, b1, c1]):
                if st or not zu:
                    N.flaeche(q, mat)
                    continue
                mi = [sum(e_[i] for e_ in q) / 4 for i in range(3)]      # Kissen wie bei den Mauersteinen
                e1, e2 = [q[1][i] - q[0][i] for i in range(3)], [q[3][i] - q[0][i] for i in range(3)]
                nn = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
                le = math.hypot(*nn) or 1.
                g = [tuple(e_[i] + (mi[i] - e_[i]) * .3 + nn[i] / le * .10 for i in range(3)) for e_ in q]
                for i in range(4):
                    N.flaeche([q[i], q[(i + 1) % 4], g[(i + 1) % 4], g[i]], mat)
                N.flaeche(g, mat)
            if zu:
                h = lambda q, n: (q[0] - n[0] * .5, q[1] - n[1] * .5, q[2])
                N.flaeche([a0, h(a0, nw), h(a1, nw), a1], mat)
                N.flaeche([h(c0, no), c0, c1, h(c1, no)], mat)
                N.flaeche([b1, a1, h(a1, nw), h(c1, no), c1], mat)
        stein(un, k - .15, .17, min(lw * .8, 1.75), min(lo * .8, 1.75), 'fuge', False)
        z, i = un, int(r.integers(2))
        while z < k:
            h = float(r.uniform(1.15, 1.7)) * (1 - .06 * (z - un))
            z1 = z + h if z + h < k - .6 else k + float(r.uniform(-.1, .5))
            stein(z + .07, z1 - .07, .32, min(lw * .8, (2.0, 1.2)[i % 2]), min(lo * .8, (1.2, 2.0)[i % 2]), ('fels', 'fels2', 'fels3', 'fels4')[int(r.integers(4))])
            z, i = z1, i + 1


def _damm(N, krone, H, st, tor=None, enden=()):
    """Erdfüllung der Terrasse hinter der oberen Mauer (bergseitig, Süden): fast bis zur Krone, läuft nach 13 m ins Gelände aus. tor: x der Durchgangsmitte"""
    pkt = []
    for i, (p, q) in enumerate(zip(krone, krone[1:])):
        L = math.dist(p[:2], q[:2])
        if L < 1e-6:
            continue
        n = max(1, round(L / (3.5, 5., 9.)[st]))
        nx, ny = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
        for j in range(n + (i == len(krone) - 2)):
            s = min(max(j / n, .06), .94)
            pkt.append((p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s, p[2] + (q[2] - p[2]) * s, nx, ny))
    reihe = []
    for x, y, k, nx, ny in pkt:
        tief = min(b for a, b, *_ in pkt if abs(a - x) < 11.)
        f = 1. if tor is None else min(1., max(0., (abs(x - tor) - 6.) / 9.))
        for e_ in enden:
            f = min(f, abs(x - e_) / 10.)
        z = []
        for px, py, hoch in ((x - nx * .8, y - ny * .8, k - .85), (x - nx * .3, min(tief - 4.5, y - 3.), k - 1.), (x, tief - 13., None)):
            g = H(px, py)
            z.append((px, py, g - .5 if hoch is None else g - .15 + f * max(0., hoch - g)))
        reihe.append(z)
    for a, b in zip(reihe, reihe[1:]):
        if b[2][0] - a[2][0] < .05:
            continue
        for i in range(2):
            N.flaeche([a[i + 1], b[i + 1], b[i], a[i]], 'erde')


def sacsay(M, st, teile, mal=1.):
    """teile: [(Linie, von, bis, Art)] – Art 'oben' Stützmauer mit ganzer Höhe, 'unten' vordere Mauer"""
    H = Boden('sacsay', NULL)
    N = M.netz('sacsay%d' % st)
    r = zufall(31)
    for nr, von, bis, art, hoehe in teile:
        l = DATEN['sacsay']['linien'][nr]
        l = l[::-1] if l[0][0] > l[-1][0] else l                   # von West nach Ost: rechts der Laufrichtung liegt Süden, also umgekehrt bauen
        l = [p for p in l if von <= p[0] <= bis]
        if nr == '689230841' and bis > 100:
            l = [p for p in l if p[0] < 95.]
        krone = _krone(l, H, art, hoehe)
        lot = sum(q[2] for q in krone) / len(krone) - 5.
        if art == 'oben':
            _damm(N, krone, H, st, .5 if bis > 0 else None, (143.,) if bis > 0 else (-200.,))
        if st < 2:
            _ecksteine(N, krone, lot, H, zufall(int(nr) % 97), st, (lambda x: -8. < x < 9.) if nr == '431479258' else (lambda x: False))
        for nummer, ((bx, by, kb), (ax, ay, ka)) in enumerate(zip(krone, krone[1:])):                 # a -> b nach Westen, außen (rechts) im Norden
            L = math.dist((ax, ay), (bx, by))
            if L < 1.2:
                continue
            if nr == '431479258' and -5.5 < (ax + bx) / 2 < 6.5 and abs(ax - bx) > 3.:   # Durchgang der Strecke: Tor zwischen zwei Türsteinen
                stuecke = [(0., .28), (.86, 1.)] if (ax + bx) / 2 > 0 else [(0., 0.)]
            else:
                stuecke = [(0., 1.)]
            for s0, s1 in stuecke:
                if s1 - s0 < .02:
                    continue
                a, b = (ax + (bx - ax) * s0, ay + (by - ay) * s0), (ax + (bx - ax) * s1, ay + (by - ay) * s1)
                l_ = math.dist(a, b)
                nx, ny = (b[1] - a[1]) / l_, -(b[0] - a[0]) / l_
                g = lambda u, v: H(a[0] + (b[0] - a[0]) * u / l_ + nx * v, a[1] + (b[1] - a[1]) * u / l_ + ny * v)
                fuss = lambda u: min(g(u, 1.5), g(u, 0.))
                hin = lambda u: max(g(u, -4.), g(u, -1.5))
                oben = lambda u: ka + (kb - ka) * (s0 + (s1 - s0) * u / l_)
                un = min(fuss(u) for u in (0, l_ / 2, l_)) - 1.7
                gross = lambda z: max(.72, 1.65 - .22 * max(0, z - 1.7)) * mal * (1., 1.85, 2.1)[st]
                steinwand(N, a, b, un, oben, fuss, gross, r, st, ['fels', 'fels', 'fels2', 'fels3', 'fels4'], bauch=.24, fase=.085, kissen=.17, flachr=.82, tiefe=1.5, neig=.10, zack=.3, rueck='ruecken', fuge='fuge', stirn=(s0 > 0 or nummer == len(krone) - 2, s1 < 1 or nummer == 0), lot=lot, ecke=(0. if s0 > 0 else _gehrung(krone, nummer + 1, -1), 0. if s1 < 1 else _gehrung(krone, nummer, 1)))
                if art == 'unten' and st < 2 and mal == 1. and l_ > 2.5:         # Innenseite zur Terrasse: niedrige Brüstung aus kleineren Steinen
                    v = -1.75
                    c, d = (b[0] + nx * v, b[1] + ny * v), (a[0] + nx * v, a[1] + ny * v)
                    innen = lambda u: H(c[0] + (d[0] - c[0]) * u / l_ - nx, c[1] + (d[1] - c[1]) * u / l_ - ny)
                    steinwand(N, c, d, min(innen(u) for u in (0, l_ / 2, l_)) - .9, lambda u: hin(l_ - u) + .7, innen, lambda z: .72, r, st, ['fels', 'fels2', 'fels3'], bauch=.14, fase=.09, tiefe=.5, neig=.03, zack=0.)
    return N


def _sacsay(lib, aus, kennung, name, teile, ort, sicht=1800, glatt=60., deckt=(), mal=1.):
    M = Mal(kennung, lib, aus, name=name, gross=2., atlas=(2048, 1024, 512))
    M.winkel = 75.
    k = dict(einfarbig=True, schmutz=.3, streifen=.2, patina=.14, dreck=(.10, .09, .07), moos=.05, streu=True, dichte=.8, nk=.55)
    M.foto('fels', 'Rock019', 1.9, hell=.33, farbe=(1.24, 1., .74), var=.12, **k)
    M.foto('fels2', 'Rock019', 1.9, hell=.26, farbe=(1.22, 1., .76), var=.12, **k)
    M.foto('fels3', 'Rock019', 1.9, hell=.40, farbe=(1.20, 1., .76), var=.12, **k)
    M.foto('fels4', 'Rock019', 1.9, hell=.29, farbe=(1.48, 1., .64), var=.12, **k)
    M.foto('ruecken', 'japanese_stone_wall', 3.4, einfarbig=True, hell=.24, farbe=(1.10, 1., .86), schmutz=.35, var=.14, streifen=.2)
    M.foto('erde', 'withered_grass', 3., hell=.115, farbe=(1.62, 1., .46), schmutz=.2, var=.14, streifen=0., streu=True, einfarbig=True)
    M.foto('fuge', 'Rock019', 1.9, hell=.085, farbe=(1.3, 1., .72), var=.1, **k)
    abschluss(M, lambda st: sacsay(M, st, teile, mal), (.12, .5, 1.5), glatt=glatt)
    w = welt(-13.5085, -71.9815, 0.)
    g = []
    for nr, von, bis, *_ in teile:                                # schmale Sperrstreifen entlang der Mauern
        l = [p for p in DATEN['sacsay']['linien'][nr] if von <= p[0] <= bis]
        l = l[::-1] if l[0][0] > l[-1][0] else l
        g.append([w(x, y - 2.) for x, y in l] + [w(x, y + 1.) for x, y in l[::-1]])
    M.fertig(-13.5085, -71.9815, 0., name_lokal='Saqsaywaman', sicht=sicht, hoehe=NULL, front=0., grund=g[0], weg=g[1:], deckt=list(deckt), **ort)


def sacsay_oben(lib, aus):
    _sacsay(lib, aus, 'saqsaywaman', 'Sacsayhuamán', [('431479258', -60., 146., 'oben', 4.6)], dict(wikidata='Q653587'), deckt=['saqsaywaman'])


def sacsay_unten(lib, aus):
    _sacsay(lib, aus, 'saqsaywaman-unten', 'Sacsayhuamán, vordere Mauer', [('689230841', -56., 104., 'unten', 3.)], {})


def sacsay_west(lib, aus):
    _sacsay(lib, aus, 'saqsaywaman-west', 'Sacsayhuamán, Westteil', [('431479258', -200., -58., 'oben', 5.), ('689230841', -215., -53., 'unten', 3.)], {}, mal=1.55)


ALLE = dict(kathedrale=cusco_cathedral, compania=church_of_the_society, hatun=twelve_angle_stone, blas=san_blas, sacsay_oben=sacsay_oben, sacsay_unten=sacsay_unten, sacsay_west=sacsay_west)
if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[w](a[0], a[1])
