# Buenos Aires (Strecke buenosaires): Casa Rosada, Cabildo und Pirámide de Mayo an der Plaza de Mayo, Mercado de San Telmo, Schwebefähre Puente Transbordador, Stadion in La Boca (nur Umriss, ohne Wappen und Schrift).
# Achsen: Schauseite bei -y (Markt: Straße der Strecke bei +y). z = 0 Boden vor dem Eingang.
# Aufruf: blender -b --factory-startup -P mark_buenosaires.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_bau import docken, front, giebelfeld  # noqa: E402
from mark_latein import *  # noqa: E402,F403
from mark_latein import F  # noqa: E402
from mark_lissabon import scheibe  # noqa: E402


def stoffe(M, putz, stein, dach=None, tuer=(.05, (.8, 1., .8))):
    allgemein(M)
    M.foto('putz', 'plastered_wall', 2.5, einfarbig=True, hell=putz[0], farbe=putz[1], schmutz=.35, var=.05, streifen=.35, dreck=(.26, .22, .18))
    M.foto('stein', 'plastered_wall', 2.5, einfarbig=True, hell=stein[0], farbe=stein[1], schmutz=.4, var=.05, streifen=.35, dreck=(.26, .22, .18))
    M.foto('sockel', 'Rock019', 2.4, einfarbig=True, hell=.24, farbe=(1.06, 1., .92), schmutz=.4, var=.08, streifen=.3)
    M.foto('dach', *(dach[0] if dach else ('clay_roof_tiles_02', 2.5)), einfarbig=True, **(dach[1] if dach else dict(hell=.17, farbe=(1.9, 1., .55), schmutz=.35, var=.14)))
    M.farbton('unter', (.10, .08, .06), rau=.9)
    M.foto('tuer', 'brown_planks_05', 1.6, kachel=False, einfarbig=True, hell=tuer[0], farbe=tuer[1], dichte=3.)
    docken(M, 'docke', stein[0] * .9, stein[1])


# ---------- Casa Rosada ----------
def rosada(B):
    st, N = B.st, B.N
    Z1, Z2, Z3 = 6.2, 12.2, 17.2
    ZG = 19.
    Y0 = -40.3

    def fen(z, h, b=1.5, rund=True):
        return lambda i, u: bogen(u, z, b, h, 'glas', .45, .28, st) if rund else eckig(u, z, b, h, 'glas', 'stein', .25)

    def fluegel(a, b, n, loggia=False, schlicht=False):
        """Ein Wandstück mit drei Geschossen; loggia: offene Bogenreihe mit dunkler Rückwand im ersten Stock"""
        if schlicht:                                               # Rückseite und Seiten: Fenster ohne Zierwerk
            L = math.dist(a, b)
            w = L / n
            for z0, z1, h in ((F, Z1, 2.5), (Z1, Z2, 2.6), (Z2, Z3, 2.4)):
                wand(B, a, b, z0, z1, 'putz', [eckig((i + .5) * w, max(z0, 0) + 1.1, 1.4, h, 'glas', 'stein', 0) for i in range(n)])
            for z in (Z1, Z2):
                B.kasten(a, b, 0, L, z - .3, z + .1, 0, .4, 'stein')
            return
        front(B, a, b, F, Z1, 'putz', n, fen(1.2, 2.5, 1.6), .7, .22, 0, pmat='stein', sockel=False)
        front(B, a, b, Z1, Z2, 'putz', n, (lambda i, u: bogen(u, Z1 + 1., 2.2, 2.9, 'dunkel', 1.3, .3, st, gross=True)) if loggia else fen(Z1 + 1., 2.6, 1.6), .55, .3, 0, pmat='stein', offen=loggia, sockel=False)
        front(B, a, b, Z2, Z3, 'putz', n, fen(Z2 + .9, 2.4, 1.4, False), .5, .25, 0, pmat='stein', sockel=False)
        L = math.dist(a, b)
        B.kasten(a, b, 0, L, Z1 - .35, Z1 + .1, 0, .5, 'stein')
        B.kasten(a, b, 0, L, Z2 - .3, Z2 + .1, 0, .45, 'stein')
        if st == 0:
            w = L / n
            for i in range(n):                                     # Balkone und Fensterverdachungen
                u = (i + .5) * w
                B.kasten(a, b, u - 1.25, u + 1.25, Z1 + .1, Z1 + 1.0, .3, .75, 'stein')
                B.kasten(a, b, u - 1.15, u + 1.15, Z2 + 3.65, Z2 + 3.9, 0, .4, 'stein')
                if not loggia:
                    giebelfeld(B, B.lage(a, b)(u - 1.3, 0, .1)[:2], B.lage(a, b)(u + 1.3, 0, .1)[:2], Z1 + 4.75, .6, .3, 'stein')

    def koerper_(x0, y0, x1, y1, ns, nw, ohne='', loggia=False):
        for s in 'senw':
            if s not in ohne:
                fluegel(*seite(x0, y0, x1, y1, s), ns if s in 'sn' else nw, loggia and s == 's', s != 's')
        r = rechteck(x0, y0, x1, y1)
        gebaelk(B, r, Z3, 1.8, .9, 'stein')
        flach(B, x0, y0, x1, y1, ZG, 'sockel')
        return r

    def mansarde(x0, y0, x1, y1, h=5.):
        q0, q1 = rechteck(x0 + .8, y0 + .8, x1 - .8, y1 - .8), rechteck(x0 + 3., y0 + 3., x1 - 3., y1 - 3.)
        for i in range(4):
            j = (i + 1) % 4
            N.schraeg([(*q0[i], ZG), (*q0[j], ZG), (*q1[j], ZG + h), (*q1[i], ZG + h)], 'schiefer')
        N.flaeche([(x, y, ZG + h) for x, y in q1], 'schiefer')
        B.profil(q1, [(0, ZG + h - .2), (.3, ZG + h), (.3, ZG + h + .35), (0, ZG + h + .4)], 'stein')
        if st == 0:
            a, b = seite(x0, y0, x1, y1, 's')
            L = x1 - x0
            for i in range(max(2, int(L / 6))):
                u = L * (i + .5) / max(2, int(L / 6))
                B.kasten(a, b, u - .9, u + .9, ZG, ZG + 2.6, -2.2, -.9, 'stein', ohne='u')
                tafel(B, a, b, u, ZG + .5, 1.1, 1.6, 'glas', -.86)
                giebelfeld(B, B.lage(a, b)(u - 1.1, 0, -.9)[:2], B.lage(a, b)(u + 1.1, 0, -.9)[:2], ZG + 2.6, .7, .2, 'stein')
    # Rückliegende Hauptmasse, davor zwei Flügel und der Mittelbau
    koerper_(-50., Y0 + 5., 51., 40., 26, 18)
    for x0, x1, n in ((-50.3, -22., 7), (24., 51.3, 7)):
        r = koerper_(x0, Y0, x1, Y0 + 16., n, 4, 'n', True)
        mansarde(x0, Y0, x1, Y0 + 16.)
        a, b = seite(x0, Y0, x1, Y0 + 16., 's')
        rundgiebel(B, a, b, (x1 - x0) / 2, 4.2, ZG, 2.4, .5, -.2, 'stein', 'putz', .5)
        if st < 2:
            for s in (0, 1):
                balustrade(B, [(x0, Y0) if s == 0 else ((x0 + x1) / 2 + 4.6, Y0), ((x0 + x1) / 2 - 4.6, Y0) if s == 0 else (x1, Y0)], ZG, 1.0, 'stein', zu=False)
    # Mittelbau: Triumphbogen über zwei Geschosse, Giebel mit Uhr
    xm, w = 1., 9.
    a, b = (xm - w, Y0 + 1.), (xm + w, Y0 + 1.)
    wand(B, a, b, F, Z3 + .1, 'putz', [bogen(w, F, 8.4, 8.4 - F, None, 6., .6, st, gross=True)] + [bogen(u, z, 1.3, 2.4, 'glas', .4, .25, st) for u in (2.2, 2 * w - 2.2) for z in (1.4, 7.6)])
    P = B.lage(a, b)
    N.flaeche([P(w - 4.4, 0, -5.9), P(w + 4.4, 0, -5.9), P(w + 4.4, 13.5, -5.9), P(w - 4.4, 13.5, -5.9)], 'putz')
    for z, h in ((0., 4.6), (6.4, 4.2)):
        q, p = P(0, 0, -5.9)[:2], P(2 * w, 0, -5.9)[:2]
        for u in (-2.6, 0., 2.6):
            if st < 2 or u == 0:
                N.flaeche([P(w + u + x, zz, -5.8) for x, zz in ((-.95, z), (.95, z), (.95, z + h - .9), (.6, z + h - .25), (0, z + h), (-.6, z + h - .25), (-.95, z + h - .9))], 'glas')
    N.quader(xm - 4.3, Y0 + 5.6, 5.6, xm + 4.3, Y0 + 7., 6., 'stein')
    for s in 'ew':
        c, d = seite(xm - w, Y0 + 1., xm + w, Y0 + 8., s)
        wand(B, c, d, F, Z3 + .1, 'putz')
    if st < 2:
        for u in (.5, 3.9, 2 * w - 3.9, 2 * w - .5):
            B.kasten(a, b, u - .45, u + .45, 0, Z3 - .1, 0, .45, 'stein', ohne='uo')
        for z in (Z1, 13.6):
            for u0, u1 in ((0, 4.2), (2 * w - 4.2, 2 * w)) if z < 10 else ((0, 2 * w),):
                B.kasten(a, b, u0, u1, z - .3, z + .15, 0, .55, 'stein')
        for u in (3.2, 6.1, 9., 11.9, 14.8):
            tafel(B, a, b, u, 14.5, 1.1, 1.7, 'dunkel', .03)
    r = rechteck(xm - w, Y0 + 1., xm + w, Y0 + 12.)
    gebaelk(B, r, Z3, 1.8, .9, 'stein')
    flach(B, xm - w, Y0 + 1., xm + w, Y0 + 12., ZG, 'sockel')
    q, p = (xm - 6.5, Y0 + 1.2), (xm + 6.5, Y0 + 1.2)
    N.quader(xm - 6.5, Y0 + 1.2, ZG, xm + 6.5, Y0 + 3.4, ZG + 1.6, 'putz', ohne='u')
    rundgiebel(B, q, p, 6.5, 6.1, ZG + 1.6, 3.6, .5, -.2, 'stein', 'putz', .7)
    B.uhr(q, p, 6.5, ZG + 3., 1.05, 'zifferblatt', 'eisen_') if st < 2 else None
    if st == 0:
        for s in (-1, 1):
            zinnchen(B, xm + s * 7.6, Y0 + 2., ZG, 3., 'stein')
    # Fahne über dem Mittelbau
    x, y, z = xm, Y0 + 5., ZG + 1.
    N.quader(x - .1, y - .1, z, x + .1, y + .1, z + 14., 'weiss_', ohne='u')
    n = (6, 3, 1)[st]
    for mat, z0, z1 in (('hellblau', 2., 3.), ('weiss_', 1., 2.), ('hellblau', 0., 1.)):
        for i in range(n):
            f = [(x + .1 + 4.6 * t, y + .4 * math.sin(t * 6) * t, z + 10.8 + e - .6 * t) for t, e in ((i / n, z0), ((i + 1) / n, z0), ((i + 1) / n, z1), (i / n, z1))]
            N.flaeche(f, mat)
            N.flaeche(f[::-1], mat)


def casa_rosada(lib, aus):
    LA, LO, NO = -34.608191, -58.37027, 88.
    M = Mal('casa-rosada', lib, aus, name='Casa Rosada', gross=1.8, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (.40, (1.88, 1., .96)), (.46, (1.74, 1., .96)))
    M.foto('schiefer', 'Rock019', 1.6, einfarbig=True, hell=.13, farbe=(.95, 1., 1.06), schmutz=.4, var=.12, streifen=.3)
    M.farbton('zifferblatt', (.10, .13, .22), rau=.5)
    M.farbton('hellblau', (.16, .42, .72), rau=.8)
    M.farbton('weiss_', (.75, .75, .73), rau=.8)

    def netze(st):
        B = Bau(M, 'ros%d' % st, st)
        rosada(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Casa Rosada', wikidata='Q653637', sicht=2000, front=268., hoehe=31., deckt=['casa-rosada'],
             eben=dict(ring=[w(*p) for p in ((-58, -44), (54, -44), (54, 42), (-58, 42))], hoehe=31., rand=2, saum=30),
             grund=[w(*p) for p in ((-51.5, -41.5), (52.5, -41.5), (52.5, 41), (-51.5, 41))])


# ---------- Cabildo ----------
def cabildo_bau(B):
    st, N = B.st, B.N
    X, Y0, Y1 = 17.9, -9.6, 9.5
    Z1, H = 5.2, 10.6
    a, b = (-X, Y0), (X, Y0)
    m = 3.9                                                        # halbe Breite des Turmfelds
    us = [X - 14.9, X - 10.9 + 3.3 - .1, X + 7.5, X + 14.9 - .0]
    us = [X - 15., X - 7.9, X + 7.9, X + 15.]
    for z0, z1, h in ((F, Z1, 2.6), (Z1, H, 2.3)):
        wand(B, a, b, z0, z1, 'putz', [bogen(u, max(z0, 0) if z0 > 0 else F, 4.3, h - (F if z0 < 0 else 0), None, .9, 0, st, gross=True) for u in us] + [bogen(X, max(z0, 0) if z0 > 0 else F, 3.2, h - (F if z0 < 0 else 0) + .3, None, .9, 0, st, gross=True)])
    for s in 'enw':
        c, d = seite(-X, Y0, X, Y1, s)
        l = math.dist(c, d)
        wand(B, c, d, F, H, 'putz', [bogen(l - 2.6 if s == 'e' and False else 2.6 if s == 'e' else l - 2.6, z if z else F, 2.8, 2.5 - (0 if z else F), None, .9, 0, st, gross=True) for z in (0, Z1)] if s in 'ew' else [])
    # Laubengang: Rückwand mit Türen, Decken
    yb = Y0 + 4.6
    c, d = (-X + .9, yb), (X - .9, yb)
    for z in (0., Z1):
        wand(B, c, d, z - (0 if z else -F), z + 5.1, 'putz', [eckig(u - .9, z if z else F, 1.6, 3.0 - (0 if z else F), 'tuer', 'stein', .2) for u in us + [X]])
        N.flaeche([(-X + .5, yb, z + 5.05), (X - .5, yb, z + 5.05), (X - .5, Y0 + .5, z + 5.05), (-X + .5, Y0 + .5, z + 5.05)], 'putz')
        N.flaeche([(-X + .5, Y0 + .5, z + .06), (X - .5, Y0 + .5, z + .06), (X - .5, yb, z + .06), (-X + .5, yb, z + .06)], 'sockel')
    for p, q in (((-X + .91, Y0), (-X + .91, yb)), ((X - .91, yb), (X - .91, Y0))):   # Innenseiten der Stirnwände
        wand(B, p, q, 0., H - .2, 'putz', [bogen(2.6 if p[0] < 0 else 2.0, z + .05, 2.8, 2.45, None, .01, 0, st, gross=True) for z in (0, Z1)])
    # Umlaufender Balkon mit dunklem Geländer auf Konsolen
    r = [(-X, Y0), (X, Y0)]
    B.kasten(a, b, -.9, 2 * X + .9, Z1 - .15, Z1 + .05, 0, .95, 'dunkel_')
    P = B.lage(a, b)
    if st < 2:
        k = 32
        N.flaeche([P(-.9, Z1 + .05, .9), P(2 * X + .9, Z1 + .05, .9), P(2 * X + .9, Z1 + 1.05, .9), P(-.9, Z1 + 1.05, .9)], 'gelaender', [(0, 0), (k, 0), (k, 1), (0, 1)])
        for i in range(17) if st == 0 else ():
            u = .4 + i * (2 * X - .8) / 16
            B.kasten(a, b, u - .1, u + .1, Z1 - .5, Z1 - .15, 0, .8, 'dunkel_', ohne='o', fase=.0)
    if st < 2:
        for u in (.35, X - m, X + m, 2 * X - .35):
            B.kasten(a, b, u - .35, u + .35, F, H - .2, 0, .25, 'putz', ohne='uo')
    B.profil(rechteck(-X, Y0, X, Y1), [(0, H - .5), (.35, H - .15), (.35, H), (0, H + .1)], 'stein')
    walm(B, -X - .6, Y0 - .6, X + .6, Y1 + .6, H, H + 3., 5., 'dach', 'dach')
    # Turm mit geschwungenem Giebel, Uhr, Glockenstube, Kuppel und Zierspitzen
    c, d = (-m, Y0 - .3), (m, Y0 - .3)
    N.quader(-m, Y0 - .3, H - .2, m, Y0 + 5.6, H + 3., 'putz', ohne='u')
    rundgiebel(B, c, d, m, 3., H + 3., 2., .25, 0., 'stein', 'putz', .4)
    if st < 2:
        N.flaeche([B.lage(c, d)(m + x, z, .05) for x, z in ((-.9, H + .6), (.9, H + .6), (.9, H + 2.), (.6, H + 2.6), (0, H + 2.9), (-.6, H + 2.6), (-.9, H + 2.))], 'stein')
        for s in (-1, 1):
            zinnchen(B, s * (m - .5), Y0 + .2, H + 3., 2.6, 'stein')
    t = 2.9
    yc = Y0 + 3.3
    koerper(B, -t, yc - t, t, yc + t, H + 2.9, 18.2, 'putz')
    r = rechteck(-t, yc - t, t, yc + t)
    B.profil(r, [(0, 17.9), (.3, 18.1), (.3, 18.35), (0, 18.5)], 'stein')
    for i in range(4):
        p, q = r[i], r[(i + 1) % 4]
        B.uhr(p, q, t, 16.6, .85, 'stein', 'eisen_') if st < 2 and i in (0, 1, 3) else None
        wand(B, p, q, 18.3, 23.4, 'putz', [bogen(t, 19., 1.9, 2.3, None, .7, .2, st, gross=True)])
        if st < 2:
            for u in (.4, 2 * t - .4):
                B.kasten(p, q, u - .35, u + .35, H + 3., 23.2, 0, .18, 'stein', ohne='uo')
    flach(B, -t, yc - t, t, yc + t, 18.4, 'sockel')
    ri = rechteck(-t + .71, yc - t + .71, t - .71, yc + t - .71)
    for i in range(4):                                               # Innenseiten der Glockenstube
        p, q = ri[(i + 1) % 4], ri[i]
        wand(B, p, q, 18.3, 23.4, 'putz', [bogen(t - .71, 19., 1.9, 2.3, None, .01, 0, st, gross=True)])
    N.flaeche([(x, y, 23.2) for x, y in ri[::-1]], 'putz')
    glocke(B, 0, yc, 22.4, .75)
    gebaelk(B, r, 23., .8, .5, 'stein')
    flach(B, -t, yc - t, t, yc + t, 23.7, 'putz')
    for x, y in r:
        zinnchen(B, x * .82, yc + (y - yc) * .82, 23.8, 2.3, 'stein')
    B.eck([(2.2, 23.8), (2.2, 24.6)], 'putz', (0, yc))
    kuppel(B, (0, yc), halbkugel(2.25, 24.6, 2.5, .35, 7), 'putz', (18, 12, 8), 8, .3, .12, 'stein')
    laterne(B, (0, yc), .45, 27., .9, 'putz', 'putz', False)


def cabildo(lib, aus):
    LA, LO, NO = -34.608805, -58.373678, 264.7
    M = Mal('cabildo-buenos-aires', lib, aus, name='Cabildo', gross=1.2, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (.68, (1.02, 1., .95)), (.70, (1.01, 1., .97)), tuer=(.035, (.7, 1.1, .8)))
    M.farbton('dunkel_', (.035, .028, .022), rau=.8)
    M.foto('gelaender', 'Rock019', 1., einfarbig=True, hell=.03, gitter=(3, 5., .13, .07), dichte=.5)

    def netze(st):
        B = Bau(M, 'cab%d' % st, st)
        cabildo_bau(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Cabildo de Buenos Aires', wikidata='Q1024985', sicht=1500, front=84.7, hoehe=40.5,
             eben=dict(ring=[w(*p) for p in ((-21, -13), (21, -13), (21, 11), (-21, 11))], hoehe=40.5, rand=2, saum=42),
             grund=[w(*p) for p in ((-18.6, -10.6), (18.6, -10.6), (18.6, 10.2), (-18.6, 10.2))])


# ---------- Pirámide de Mayo ----------
def piramide(lib, aus):
    LA, LO, NO = -34.608406, -58.372165, 0.
    M = Mal('piramide-de-mayo', lib, aus, name='Pirámide de Mayo', gross=.9, orm=True, atlas=(1024, 512, 256))
    stoffe(M, (.70, (1.01, 1., .96)), (.72, (1.01, 1., .97)))
    M.foto('gelaender', 'Rock019', 1., einfarbig=True, hell=.03, gitter=(3, 6., .12, .07), dichte=.5)

    def netze(st):
        B = Bau(M, 'pir%d' % st, st)
        N = B.N
        eb = [(3.0, F, .5), (2.7, .5, .9), (2.05, .9, 3.6), (2.35, 3.6, 3.9), (2.1, 3.9, 4.1), (1.75, 4.1, 4.5)]
        for r, z0, z1 in eb:
            N.quader(-r, -r, z0, r, r, z1, 'stein', ohne='u' if z0 < 1 else '')
        if st < 2:
            for s in 'senw':
                a, b = seite(-2.05, -2.05, 2.05, 2.05, s)
                B.kasten(a, b, .5, 3.6, 1.5, 3.1, 0, .1, 'putz')
        q = [(1.35, 4.5), (1.30, 5.2), (.72, 14.6), (0., 15.2)]
        for (r0, z0), (r1, z1) in zip(q, q[1:]):
            for i in range(4):
                a, b = rechteck(-r0, -r0, r0, r0), rechteck(-r1, -r1, r1, r1)
                j = (i + 1) % 4
                N.flaeche([(*a[i], z0), (*a[j], z0), (*b[j], z1), (*b[i], z1)] if r1 else [(*a[i], z0), (*a[j], z0), (0, 0, z1)], 'putz')
        if st == 0:
            for s in 'senw':                                         # Sonne und Kranz am Schaft
                a, b = seite(-1.2, -1.2, 1.2, 1.2, s)
                scheibe(B, a, b, 1.2, 6.9, .42, 'stein', .02, 12, 'stein')
        N.dreh([(.6, 14.7), (.55, 15.4), (.42, 15.5), (.42, 15.8)], 'stein', n=(10, 6, 4)[st], mitte=(0, 0), zu=True)
        jungfrau(N, st, 15.8, 3.3, 'stein', 90., 'erhoben')
        n, R = (24, 16, 8)[st], 7.4                                   # Rundgitter auf niedrigem Sockel
        P = [(R * math.cos(2 * math.pi * i / n), R * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for a, b in zip(P, P[1:] + P[:1]):
            B.kasten(a, b, 0, math.dist(a, b), F, .35, -.35, 0, 'stein', ohne='u')
            B.kasten(b, a, 0, math.dist(a, b), F, .35, 0, .35, 'stein', ohne='uo')
            if st < 2:
                k = max(1, round(math.dist(a, b) / 1.6))
                N.flaeche([(*a, .35), (*b, .35), (*b, 2.2), (*a, 2.2)], 'gelaender', [(0, 0), (k, 0), (k, 1), (0, 1)])
        return [N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Pirámide de Mayo', wikidata='Q2095988', sicht=900, front=90., grund=[w(*p) for p in ((-7.4, -7.4), (7.4, -7.4), (7.4, 7.4), (-7.4, 7.4))])


# ---------- Mercado de San Telmo ----------
def markt_bau(B):
    st, N = B.st, B.N
    H = 6.4

    def fassade(a, b, n, tor=None):
        """Rustizierte Wand mit Wandpfeilern, Bogenöffnungen mit Läden, Gesims und Attika"""
        L = math.dist(a, b)
        w = L / n
        ls = [bogen((i + .5) * w, F, min(3.1, w * .66), 3.0 - F, 'laden' if i % 3 else 'tuer', .5, .3, st, gross=True) for i in range(n) if i != tor]
        wand(B, a, b, F, H, 'putz', ls)
        P = B.lage(a, b)
        for i in range(n + 1) if st < 2 else ():
            u = min(max(i * w, .4), L - .4)
            B.kasten(a, b, u - .4, u + .4, F, H - .5, 0, .22, 'stein', ohne='uo')
        for z in (1.4, 2.2, 3., 3.8) if st == 0 else ():               # Fugenbänder
            for i in range(n + 1):
                u = min(max(i * w, .4), L - .4)
                B.kasten(a, b, u - .5, u + .5, z, z + .55, 0, .28, 'stein')
        for i in range(n) if st < 2 else ():                           # Markisen über den Läden
            if i != tor and i % 2:
                u = (i + .5) * w
                f = [P(u - 1.7, 3.5, .1), P(u + 1.7, 3.5, .1), P(u + 1.7, 2.6, 1.9), P(u - 1.7, 2.6, 1.9)]
                N.flaeche(f[::-1], 'markise')
                N.flaeche(f, 'markise')
        gebaelk(B, [a, b], H - .6, 1.1, .6, 'stein', zu=False)
        N.flaeche([P(0, H + .4, 0), P(L, H + .4, 0), P(L, H + 1.4, 0), P(0, H + 1.4, 0)], 'putz')
        N.flaeche([P(L, H + .4, -.4), P(0, H + .4, -.4), P(0, H + 1.4, -.4), P(L, H + 1.4, -.4)], 'putz')
        N.flaeche([P(0, H + 1.4, 0), P(L, H + 1.4, 0), P(L, H + 1.4, -.4), P(0, H + 1.4, -.4)], 'stein')
        return P

    def portal(a, b, u, w=7.):
        """Hoher Eingang: Säulen, dunkles Tor mit Oberlicht, Attika mit Bogenaufsatz"""
        P = B.lage(a, b)
        B.kasten(a, b, u - w / 2, u + w / 2, F, 7.4, -1.5, .5, 'putz', ohne='u')
        if st < 2:
            for q in (-1, 1):
                B.kasten(a, b, u + q * (w / 2 - .55) - .5, u + q * (w / 2 - .55) + .5, 0, 7., .5, .8, 'stein', ohne='uo')
        N.flaeche([P(u + x, z, .54) for x, z in ((-1.9, 0), (1.9, 0), (1.9, 4.2), (1.35, 5.4), (0, 5.95), (-1.35, 5.4), (-1.9, 4.2))], 'dunkel')
        if st < 2:
            k = 6
            N.flaeche([P(u - 1.9, 3.1, .6), P(u + 1.9, 3.1, .6), P(u + 1.9, 4.6, .6), P(u - 1.9, 4.6, .6)], 'gelaender', [(0, 0), (k, 0), (k, 1), (0, 1)])
            for q in (-1, 1):
                x, y, _ = P(u + q * 1.35, 0, .75)
                saeule(B, x, y, 0, 3.1, .2, 'stein', schlicht=True)
            B.kasten(a, b, u - 2., u + 2., 2.95, 3.2, .5, .95, 'stein')
        B.kasten(a, b, u - w / 2 - .3, u + w / 2 + .3, 7.2, 7.7, -1.7, 1.0, 'stein')
        B.kasten(a, b, u - w / 2 + .2, u + w / 2 - .2, 7.7, 8.9, -1.3, .45, 'putz', ohne='u')
        p, q = P(0, 0, .45)[:2], P(1, 0, .45)[:2]
        e = P(100, 0, .45)[:2]
        rundgiebel(B, p, e, u, 2.6, 8.9, 1.6, .25, -.1, 'stein', 'putz', .4)
    # Eingangsbau an der Straße der Strecke (+y)
    ring = [(10.4, 28.), (10.4, 76.8), (-4.8, 76.8), (-4.8, 28.)]
    fassade(ring[1], ring[2], 3, 1)
    portal(ring[1], ring[2], 7.6)
    for a, b in ((ring[0], ring[1]), (ring[2], ring[3])):
        wand(B, a, b, F, H, 'putz')
        B.kasten(a, b, 0, math.dist(a, b), H - .2, H + .9, -.4, .1, 'stein', ohne='u')
    # Hauptbau mit den drei anderen Straßenseiten
    fassade((-7.8, -40.2), (37.6, -39.), 9, 4)
    portal((-7.8, -40.2), (37.6, -39.), 22.7)
    fassade((37.6, -39.), (42.5, -33.8), 1, 0)
    portal((37.6, -39.), (42.5, -33.8), 3.6, 6.4)
    fassade((42.5, -33.8), (40.3, 7.3), 8)
    fassade((-67.6, 2.4), (-67.5, -16.2), 4, 1)
    wand(B, (-67.5, -16.2), (-7.9, -15.8), F, H, 'putz')
    wand(B, (-7.9, -15.8), (-7.8, -40.2), F, H, 'putz')
    wand(B, (40.3, 7.3), (10.4, 10.3), F, H, 'putz')
    wand(B, (10.4, 10.3), (10.4, 28.), F, H, 'putz')
    wand(B, (-4.8, 28.), (-10.4, 2.9), F, H, 'putz')
    wand(B, (-10.4, 2.9), (-67.6, 2.4), F, H, 'putz')
    for q in ([(-7.8, -40.2), (37.6, -39.), (42.5, -33.8), (40.3, 7.3), (10.4, 10.3), (10.4, 76.6), (-4.8, 76.6), (-4.8, 28.), (-10.4, 2.9), (-67.6, 2.4), (-67.5, -16.2), (-7.9, -15.8)],):
        for t in ([q[0], q[1], q[2], q[3], q[4], q[8], q[11]], [q[4], q[5], q[6], q[7], q[8]], [q[11], q[8], q[9], q[10]]):
            N.flaeche([(x, y, H + .3) for x, y in t], 'sockel')

    # Eiserne Hallendächer mit Oberlicht
    def halle(x0, y0, x1, y1, h0, h1, laengs):
        m = (x0 + x1) / 2 if laengs else (y0 + y1) / 2
        w = (x1 - x0 if laengs else y1 - y0) / 2
        L0, L1 = (y0, y1) if laengs else (x0, x1)
        Q = lambda q, l, z: (m + q, l, z) if laengs else (l, m - q, z)
        o = w * .32
        for s in (1, -1):
            f = [Q(s * w, L0, h0), Q(s * w, L1, h0), Q(s * o, L1, h1), Q(s * o, L0, h1)]
            N.schraeg(f[::s], 'blech')
            f = [Q(s * o, L0, h1), Q(s * o, L1, h1), Q(s * o, L1, h1 + 1.5), Q(s * o, L0, h1 + 1.5)]
            N.flaeche(f[::s], 'glas')
            f = [Q(s * (o + .5), L0, h1 + 1.4), Q(s * (o + .5), L1, h1 + 1.4), Q(0, L1, h1 + 2.8), Q(0, L0, h1 + 2.8)]
            N.schraeg(f[::s], 'blech')
            f = [Q(s * w, L0, H), Q(s * w, L1, H), Q(s * w, L1, h0), Q(s * w, L0, h0)]
            N.flaeche(f[::s], 'putz')
        for l, s in ((L0, 1), (L1, -1)):
            f = [Q(-w, l, H), Q(w, l, H), Q(w, l, h0), Q(o, l, h1), Q(o, l, h1 + 1.5), Q(0, l, h1 + 2.8), Q(-o, l, h1 + 1.5), Q(-o, l, h1), Q(-w, l, h0)]
            N.flaeche(f[::s], 'putz')
    halle(-4., -36., 36., 4., 7.8, 11.4, True)
    halle(-64., -14., -10., .5, 7.6, 9.6, False)
    halle(-2.8, 12., 8.4, 70., 7.4, 9., True)


def mercado(lib, aus):
    LA, LO, NO = -34.619167, -58.372435, 87.3
    M = Mal('mercado-de-san-telmo', lib, aus, name='Mercado de San Telmo', gross=1.4, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (.36, (1.24, 1., .64)), (.42, (1.20, 1., .70)), tuer=(.035, (.6, 1.2, .85)))
    M.foto('laden', 'brown_planks_05', 1.2, kachel=False, einfarbig=True, hell=.045, farbe=(.7, 1.1, .95), dichte=3.)
    M.foto('blech', 'PaintedMetal012', 2., einfarbig=True, hell=.17, farbe=(1., 1., 1.), schmutz=.6, var=.18, streifen=.6)
    M.foto('markise', 'plastered_wall', 2., einfarbig=True, hell=.09, farbe=(.5, .9, 2.0), schmutz=.3)
    M.foto('gelaender', 'Rock019', 1., einfarbig=True, hell=.03, gitter=(3, 6., .12, .07), dichte=.5)

    def netze(st):
        B = Bau(M, 'mkt%d' % st, st)
        markt_bau(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    U = [(-8.5, -41), (38, -40), (43.5, -34), (41, 8), (11.2, 11), (11.2, 77.6), (-5.6, 77.6), (-5.4, 28.), (-11., 3.5), (-68.4, 3.2), (-68.3, -17), (-8.7, -16.6)]
    M.fertig(LA, LO, NO, name_lokal='Mercado de San Telmo', wikidata='Q6124226', sicht=900, front=87.3, hoehe=17.7,
             eben=dict(ring=[w(*p) for p in ((-68, -41), (43, -41), (43, 74), (-68, 74))], hoehe=17.7, rand=1, saum=12), grund=[w(*p) for p in U])


# ---------- Puente Transbordador ----------
def faehre_bau(B):
    st, N = B.st, B.N
    X0, X1, Y = 24.4, 128., -41.                                       # Enden der Türme, Mittelachse
    ZD, ZT = 43.5, 52.

    def stab(p, q, r):
        """Vierkantrohr von p nach q"""
        d = [q[i] - p[i] for i in range(3)]
        l = math.sqrt(sum(t * t for t in d)) or 1
        d = [t / l for t in d]
        u = (-d[1], d[0], 0.) if abs(d[2]) < .95 else (1., 0., 0.)
        k = math.sqrt(sum(t * t for t in u)) or 1
        u = [t / k for t in u]
        v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
        e = [(-1, -1), (1, -1), (1, 1), (-1, 1)] if st < 2 else [(-1, -1), (1, -1), (0, 1.4)]
        A = [tuple(p[i] + r * (a * u[i] + b * v[i]) for i in range(3)) for a, b in e]
        C = [tuple(q[i] + r * (a * u[i] + b * v[i]) for i in range(3)) for a, b in e]
        for i in range(len(e)):
            j = (i + 1) % len(e)
            N.flaeche([A[i], A[j], C[j], C[i]], 'stahl')

    def kreuzfeld(a, b, c, d, n, mat='fachwerk'):
        """Fläche a b c d mit n gekreuzten Feldern (a -> b längs), von beiden Seiten sichtbar"""
        N.flaeche([a, b, c, d], mat, [(0, 0), (n, 0), (n, 1), (0, 1)])
    for xm, s in ((X0 + 7.5, 1), (X1 - 7.5, -1)):
        E = lambda z: (7.2 - 4.0 * z / ZD, 9. - 4.6 * z / ZD)           # halbe Breite längs und quer
        ec = lambda z: [(xm - E(z)[0], Y - E(z)[1], z), (xm + E(z)[0], Y - E(z)[1], z), (xm + E(z)[0], Y + E(z)[1], z), (xm - E(z)[0], Y + E(z)[1], z)]
        zz = [0., 9., 17.5, 25., 31.8, 38., ZD] if st < 2 else [0., 17.5, 31.8, ZD]
        for x, y, _ in ec(0):
            N.quader(x - 1.4, y - 1.4, -9., x + 1.4, y + 1.4, .9, 'beton', ohne='u')
        for z0, z1 in zip(zz, zz[1:]):
            A, C = ec(z0), ec(z1)
            for i in range(4):
                j = (i + 1) % 4
                stab(A[i], C[i], (.42, .42, .5)[st])
                stab(C[i], C[j], .24) if st < 2 else None
                if st == 0:                                           # Diagonalen als echte Stäbe, dahinter feines Gitter
                    stab(A[i], C[j], .20)
                    stab(A[j], C[i], .20)
                    m = lambda p, q, t: tuple(p[k] + (q[k] - p[k]) * t for k in range(3))
                    stab(m(A[i], C[i], .5), m(A[j], C[j], .5), .14)
                else:
                    N.flaeche([A[i], C[i], C[j], A[j]], 'fachwerk', [(0, 0), (1.3, 0), (1.3, 1), (0, 1)])
        if st < 2:                                                    # Treppenlauf im Turm
            for k in range(6):
                z0, z1 = 1. + k * 7., 1. + (k + 1) * 7.
                q = 1.6 if k % 2 else -1.6
                stab((xm + q, Y, z0), (xm - q, Y, z1), .35)
    # Brücke: zwei Fachwerkscheiben mit gebogenem Obergurt, unten und oben Querverband
    xa, xb = X0 - 1., X1 + 7.
    n = (18, 12, 6)[st]
    ob = lambda x: ZD + 3.6 + 5.6 * max(0., 1 - ((x - (X0 + X1) / 2) / ((X1 - X0) / 2 + 2.)) ** 2)
    xs = [xa + (xb - xa) * i / n for i in range(n + 1)]
    for y in (Y - 4.2, Y + 4.2):
        for i, (p, q) in enumerate(zip(xs, xs[1:])):
            stab((p, y, ZD), (q, y, ZD), .38)
            stab((p, y, ob(p)), (q, y, ob(q)), .38)
            if st < 2:
                stab((p, y, ZD), (p, y, ob(p)), .22)
                a, b = ((p, y, ZD), (q, y, ob(q))) if p < (xa + xb) / 2 else ((p, y, ob(p)), (q, y, ZD))
                stab(a, b, .20)
                if st == 0:
                    a, b = ((p, y, ob(p)), (q, y, ZD)) if p < (xa + xb) / 2 else ((p, y, ZD), (q, y, ob(q)))
                    stab(a, b, .13)
            else:
                kreuzfeld((p, y, ZD), (q, y, ZD), (q, y, ob(q)), (p, y, ob(p)), 2)
        if st < 2:
            stab((xb, y, ZD), (xb, y, ob(xb)), .25)
    for p, q in zip(xs, xs[1:]) if st < 2 else ():
        stab((p, Y - 4.2, ZD), (p, Y + 4.2, ZD), .24)
        stab((p, Y - 4.2, ob(p)), (p, Y + 4.2, ob(p)), .18)
        if st == 0:
            stab((p, Y - 4.2, ZD), (q, Y + 4.2, ZD), .13)
            stab((p, Y + 4.2, ob(p)), (q, Y - 4.2, ob(q)), .12)
    for s in (-1, 1):                                                 # Laufschiene und Steg
        N.quader(xa, Y + s * 2.6 - .25, ZD - .9, xb, Y + s * 2.6 + .25, ZD - .3, 'stahl')
    N.quader(xa, Y - 1., ZD + .2, xb, Y + 1., ZD + .4, 'beton')
    # Hängende Fähre an Seilen
    xf = X0 + 24.
    N.quader(xf - 5., Y - 4., ZD - 2.1, xf + 5., Y + 4., ZD - .9, 'stahl')
    N.quader(xf - 6., Y - 4., 1.6, xf + 6., Y + 4., 2.3, 'stahl')
    if st < 2:
        for x in (xf - 5., xf + 5.):
            for y in (Y - 3.6, Y + 3.6):
                stab((x, y, 2.3), (x, y, ZD - 2.), .10)
        stab((xf - 5., Y - 3.6, 2.3), (xf + 5., Y - 3.6, ZD - 2.), .06)
        stab((xf + 5., Y + 3.6, 2.3), (xf - 5., Y + 3.6, ZD - 2.), .06)
        for y0, y1 in ((Y - 4., Y - 2.8), (Y + 2.8, Y + 4.)):
            N.quader(xf - 5.6, y0, 2.3, xf + 5.6, y1, 4.9, 'kabine', ohne='u')
    # Maschinenhaus an einem Turm
    x = X1 - 7.5
    N.quader(x - 3., Y - 15., 12., x + 3., Y - 7.6, 15.4, 'kabine')
    N.quader(x - 3.4, Y - 15.4, 15.4, x + 3.4, Y - 7.2, 15.9, 'beton')
    if st < 2:
        for a, b in (((x - 2.6, Y - 14.6, 0), (x - 2.6, Y - 14.6, 12.)), ((x + 2.6, Y - 14.6, 0), (x + 2.6, Y - 14.6, 12.))):
            stab(a, b, .22)


def transbordador(lib, aus):
    LA, LO, NO = -34.63785, -58.35665, 36.1
    M = Mal('puente-transbordador-boca', lib, aus, name='Puente Transbordador Nicolás Avellaneda', gross=1.2, orm=True, atlas=(1024, 512, 256))
    allgemein(M)
    M.foto('stahl', 'PaintedMetal012', 2., einfarbig=True, hell=.13, farbe=(.92, 1., 1.10), schmutz=.4, var=.10, streifen=.3, dichte=.5)
    M.foto('fachwerk', 'PaintedMetal012', 2., einfarbig=True, hell=.13, farbe=(.92, 1., 1.10), schmutz=.4, var=.10, gitter=(1, 1., .10, .06), dichte=.3)
    M.foto('beton', 'plastered_wall', 3., einfarbig=True, hell=.30, schmutz=.6, streifen=.6)
    M.foto('kabine', 'PaintedMetal012', 2., einfarbig=True, hell=.16, farbe=(1.9, .8, .6), schmutz=.5, var=.14)

    def netze(st):
        B = Bau(M, 'tra%d' % st, st)
        faehre_bau(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Puente Transbordador Nicolás Avellaneda', wikidata='Q3407310', sicht=4000, front=306., hoehe=3.,
             eben=dict(ring=[w(*p) for p in ((18, -58), (134, -58), (134, -24), (18, -24))], hoehe=3., rand=2, saum=45),
             grund=[w(*p) for p in ((23, -51), (40, -51), (40, -31), (23, -31))])


# ---------- Stadion ----------
AUSSEN = [(4.5, 104.4), (-22., 94.1), (-51.7, 77.6), (-67.3, 66.4), (-78.5, 54.5), (-81.6, 44.1), (-79.4, 29.8), (-71.1, 3.7), (-63.4, -13.9), (-51.6, -38.4), (-39., -60.1), (-27.2, -76.1), (-18.2, -85.8), (-7.6, -93.1), (3.5, -94.9), (16., -93.), (28.5, -89.1), (44., -82.3), (67.5, -71.2), (87.1, -58.7)]
INNEN = [(20.8, 71.4), (3.9, 65.9), (-13.6, 58.2), (-24.8, 51.9), (-33.8, 45.2), (-41.7, 38.4), (-39.9, 27.), (-34.6, 12.8), (-27.5, -4.1), (-22., -14.), (-17.8, -22.8), (-12., -32.), (-7.5, -40.5), (-3., -46.), (1.3, -52.5), (8.2, -60.7), (18.9, -57.6), (29.7, -54.2), (51.4, -43.7), (71.6, -29.6)]


def stadion_bau(B):
    st, N = B.st, B.N
    ZA, ZI = 27., 4.5
    A, I = AUSSEN, INNEN
    n = len(A)
    band = [(F, 4.6, 'blau'), (4.6, 5.4, 'gelb'), (5.4, 7.6, 'fenster'), (7.6, 9.6, 'gelb'), (9.6, 11.8, 'fenster'), (11.8, 13.8, 'gelb'), (13.8, 16., 'fenster'), (16., ZA, 'gelb')]
    nr = [((q[1] - p[1]) / math.dist(p, q), (p[0] - q[0]) / math.dist(p, q)) for p, q in zip(A, A[1:])]
    ver = []                                                         # Gehrung an den Ecken, damit die überhängenden Wände dicht aneinanderstoßen
    for i in range(n):
        p, q = nr[max(0, i - 1)], nr[min(n - 2, i)]
        k = 1 / (1 + p[0] * q[0] + p[1] * q[1])
        ver.append(((p[0] + q[0]) * k, (p[1] + q[1]) * k))
    for i in range(n - 1):
        a, b = A[i], A[i + 1]
        L = math.dist(a, b)

        def P(u, z, v, i=i, L=L, a=a, b=b):
            t = u / L
            return tuple((a[k] + ver[i][k] * v) * (1 - t) + (b[k] + ver[i + 1][k] * v) * t for k in (0, 1)) + (z,)
        aus = lambda z: max(0., z - 12.) * .22                         # Ränge kragen nach oben aus
        for z0, z1, mat in band if st < 2 else [(F, 4.6, 'blau'), (4.6, ZA, 'gelb')]:
            t = -.35 if mat == 'fenster' else 0.
            N.flaeche([P(0, z0, aus(z0) + t), P(L, z0, aus(z0) + t), P(L, z1, aus(z1) + t), P(0, z1, aus(z1) + t)], mat if mat != 'fenster' else 'glas')
        k = max(1, round(L / 5.2)) if st == 0 else 1 if st == 1 else 0
        for j in range(k):                                             # Betonrippen
            u = (j + .5) * L / k
            for s, uu in ((-1, u - .35), (1, u + .35)):
                f = [P(uu, 0, 0), P(uu, 0, 1.1), P(uu, 12., 1.1), P(uu, ZA, aus(ZA) + .6), P(uu, ZA, aus(ZA)), P(uu, 12., 0)]
                N.flaeche(f[::-s], 'gelb')
            for z0, z1, v0, v1 in ((0, 12., 1.1, 1.1), (12., ZA, 1.1, aus(ZA) + .6)):
                N.flaeche([P(u - .35, z0, v0), P(u + .35, z0, v0), P(u + .35, z1, v1), P(u - .35, z1, v1)], 'gelb')
        # Krone, Ränge nach innen in drei Stufen
        q = lambda t: ((A[i][0] + (I[i][0] - A[i][0]) * t, A[i][1] + (I[i][1] - A[i][1]) * t), (A[i + 1][0] + (I[i + 1][0] - A[i + 1][0]) * t, A[i + 1][1] + (I[i + 1][1] - A[i + 1][1]) * t))
        o0, o1 = P(0, ZA, aus(ZA)), P(L, ZA, aus(ZA))
        c, d = q(.06)
        N.flaeche([o0, o1, (*d, ZA + .2), (*c, ZA + .2)], 'beton')
        st_ = [(.06, ZA + .2), (.42, 17.), (.42, 14.5), (.70, 9.6), (.70, 8.2), (1., ZI)]
        for (t0, z0), (t1, z1) in zip(st_, st_[1:]):
            (c, d), (e, f) = q(t0), q(t1)
            N.flaeche([(*c, z0), (*d, z0), (*f, z1), (*e, z1)], 'blau' if t0 == t1 else 'sitze')
        c, d = q(1.)
        N.flaeche([(*c, ZI), (*d, ZI), (*d, -1.), (*c, -1.)], 'beton')
        N.flaeche([(*o1[:2], ZA), (*o0[:2], ZA), (*o0[:2], ZA + 1.2), (*o1[:2], ZA + 1.2)][::-1], 'blau')
        N.flaeche([(*o1[:2], ZA), (*o0[:2], ZA), (*o0[:2], ZA + 1.2), (*o1[:2], ZA + 1.2)], 'blau')
    for i, s in ((0, 1), (n - 1, -1)):                                 # Stirnseiten der Ränge
        q = lambda t, z: (A[i][0] + (I[i][0] - A[i][0]) * t, A[i][1] + (I[i][1] - A[i][1]) * t, z)
        f = [q(0, F), q(0, ZA), q(.06, ZA + .2), q(.42, 17.), q(.42, 14.5), q(.7, 9.6), q(.7, 8.2), q(1., ZI), q(1., F)]
        N.flaeche(f[::s], 'gelb')
    N.flaeche([(x, y, .1) for x, y in I], 'rasen')
    # Schmaler Logenbau an der geraden Seite
    a, b = (71.6, -29.6), (20.8, 71.4)
    L = math.dist(a, b)
    P = B.lage(a, b)
    N.flaeche([P(0, .12, 0), P(L, .12, 0), P(L, .12, -10.), P(0, .12, -10.)], 'rasen')
    for v, s in ((9., 1), (0., -1)):
        for z0, z1, mat in ((F, 4., 'gelb'), (4., 6.6, 'glas'), (6.6, 8.4, 'blau'), (8.4, 11., 'glas'), (11., 12.8, 'gelb'), (12.8, 15.4, 'glas'), (15.4, 18.5, 'blau')) if st < 2 else ((F, 18.5, 'gelb'),):
            f = [P(0, z0, v), P(L, z0, v), P(L, z1, v), P(0, z1, v)]
            N.flaeche(f[::s], mat)
    N.flaeche([P(0, 18.5, 9.), P(L, 18.5, 9.), P(L, 18.5, 0), P(0, 18.5, 0)], 'beton')
    for u, s in ((0, 1), (L, -1)):
        N.flaeche([P(u, F, 0), P(u, F, 9.), P(u, 18.5, 9.), P(u, 18.5, 0)][::s], 'gelb')
    for i in (1, 5, 9, 13, 17) if st < 2 else ():                       # Lichtmasten
        x, y = A[i]
        N.quader(x - .3, y - .3, 20., x + .3, y + .3, 38., 'beton', ohne='u')
        N.quader(x - 2., y - .5, 36., x + 2., y + .5, 39., 'beton')


def bombonera(lib, aus):
    LA, LO, NO = -34.635668, -58.364832, 0.
    M = Mal('estadio-la-boca', lib, aus, name='Stadion in La Boca', gross=2., orm=True, atlas=(1024, 512, 256))
    allgemein(M)
    M.foto('gelb', 'plastered_wall', 3., einfarbig=True, hell=.50, farbe=(1.62, 1., .03), schmutz=.4, var=.07, streifen=.45, dreck=(.25, .17, .05))
    M.foto('blau', 'plastered_wall', 3., einfarbig=True, hell=.075, farbe=(.30, .85, 3.0), schmutz=.3, var=.08, streifen=.3)
    M.foto('sitze', 'plastered_wall', 3., einfarbig=True, hell=.20, farbe=(.55, 1.0, 1.75), schmutz=.4, var=.25, streifen=.1)
    M.foto('beton', 'plastered_wall', 3., einfarbig=True, hell=.34, schmutz=.6, streifen=.6)
    M.foto('rasen', 'plastered_wall', 3., einfarbig=True, hell=.11, farbe=(.6, 1.2, .3), schmutz=.2)

    def netze(st):
        B = Bau(M, 'bom%d' % st, st)
        stadion_bau(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(LA, LO, NO)
    M.fertig(LA, LO, NO, name_lokal='Estadio Alberto J. Armando', wikidata='Q46889', sicht=2500, hoehe=9.,
             eben=dict(ring=[w(*p) for p in AUSSEN], hoehe=9., rand=4, saum=25), grund=[w(*p) for p in AUSSEN + [(80.8, -25.), (30.1, 76.)]])


# ---------- Kirchen an der Defensa: San Francisco und Santo Domingo (beide mit der Schauseite nach Norden, die Westflanke läuft an der Strecke entlang) ----------
TIEF = -9.                                                       # die Defensa fällt nach Süden: Wände reichen tief in den Boden


def _schiff(B, x0, x1, y0, y1, h, n, zu='s', oben=True):
    """Langhaus mit Wandpfeilern, zwei Fensterreihen, Hauptgesims und Brüstung"""
    st = B.st
    ls = []
    for i in range(n):
        u = (y1 - y0) * (i + .5) / n
        ls += [bogen(u, h * .60, 1.7, h * .12, 'glas', .4, .22, st, gross=True)] + ([eckig(u, h * .22, 1.3, 2.3, 'glas', 'stein', .2)] if i % 2 == 0 else [])
    koerper(B, x0, y0, x1, y1, TIEF, h, 'putz', {'e': ls, 'w': ls}, zu)
    if st < 2:
        for x, k in ((x1, 0), (x0, 1)):
            p, q = ((x1, y0), (x1, y1)) if k == 0 else ((x0, y1), (x0, y0))
            for i in range(n + 1):
                u = min(max((y1 - y0) * i / n, .55), y1 - y0 - .55)
                B.kasten(p, q, u - .5, u + .5, TIEF, h - .8, 0, .28, 'stein', ohne='u')
    r = rechteck(x0, y0, x1, y1)
    gebaelk(B, r, h - 1.1, 1.2, .55, 'stein')
    B.kasten((x1, y0), (x1, y1), 0, y1 - y0, h, h + 1.1, -.4, 0, 'putz')
    B.kasten((x0, y1), (x0, y0), 0, y1 - y0, h, h + 1.1, -.4, 0, 'putz')
    flach(B, x0, y0, x1, y1, h + .1, 'terrasse')
    for p, q in (((x1 - .4, y1), (x1 - .4, y0)), ((x0 + .4, y0), (x0 + .4, y1))):
        B.N.flaeche([(*p, h + .1), (*q, h + .1), (*q, h + 1.1), (*p, h + 1.1)], 'putz')


def _tambour(B, c, r, z, hd, mat='putz', kup='kuppel'):
    """Vierungskuppel mit Fenstertambour und Laterne"""
    st, N = B.st, B.N
    B.eck([(r, z), (r, z + hd)], mat, c)
    ring = B.ringn(r, c)
    if st < 2:
        for i in range(8):
            p, q = ring[i], ring[(i + 1) % 8]
            tafel(B, p, q, math.dist(p, q) / 2, z + hd * .25, r * .28, hd * .5, 'glas', .03)
        B.gesims(ring, z + hd - .3, 'stein', .4, .6)
    N.dreh(halbkugel(r * 1.0, z + hd, r * .85, 1., (8, 5, 3)[st]), kup, n=(24, 14, 8)[st], mitte=c, zu=False)
    laterne(B, c, r * .17, z + hd + r * .80, r * .42, 'stein', kup)


def san_francisco_bau(B):
    st, N = B.st, B.N
    X0, X1, T, H = -11.8, 11.8, 7.4, 17.6
    a, b = (X0, 0.), (X1, 0.)
    m = X1
    ls = [bogen(m, +.3, 2.6, 4.6, 'tuer', .9, .35, st, gross=True), bogen(m, 9.6, 1.9, 2.7, 'glas', .5, .28, st, gross=True)]
    for x in (T / 2, 2 * m - T / 2):
        ls += [bogen(x, 3.4, 1.5, 2.6, 'glas', .45, .3, st, gross=True), bogen(x, 10.6, 1.4, .8, 'glas', .4, .35, st)]
    wand(B, a, b, TIEF, H, 'putz', ls)
    sockel(B, a, b, 1.2, .2, luecken=[(m, 4.6)])
    # Portal mit gekuppelten Säulen und Bogengiebel
    schauwand(B, a, b, m, [dict(z0=.1, z1=7.3, w=3.4, s=(2.0, 2.9), r=.33, v=1.5)], 'dunkelstein')
    rundgiebel(B, a, b, m, 3.2, 7.3, 1.5, 1.3, .1, 'stein', 'stein', .45)
    if st < 2:
        for x in (.6, T - .6, 2 * m - T + .6, 2 * m - .6):         # Wandpfeiler mit Kapitell
            B.kasten(a, b, x - .55, x + .55, 1.2, H - 2.2, 0, .32, 'stein', ohne='uo')
            B.kasten(a, b, x - .72, x + .72, H - 3.5, H - 2.1, 0, .5, 'stein')
    for x0, x1, s in ((X0, X0 + T, 'w'), (X1 - T, X1, 'e')):
        wand(B, *seite(x0, 0., x1, T, s), TIEF, H, 'putz', [bogen(T / 2, 3.4, 1.5, 2.6, 'glas', .45, .3, st, gross=True), bogen(T / 2, 10.6, 1.4, .8, 'glas', .4, .35, st)])
    r = rechteck(X0, 0., X1, T)
    gebaelk(B, r, H - 1.4, 1.5, .95, 'stein')
    flach(B, X0, 0., X1, T, H + .1, 'terrasse')
    rundgiebel(B, a, b, m, 3.3, H - .2, 2.4, 1., .15, 'stein', 'putz', .6)
    N.quader(-3.2, .1, H, 3.2, 1.9, H + 2.3, 'putz', ohne='u')
    if st < 2:                                                   # Figurengruppe auf dem Giebel
        N.quader(-1.9, .1, H + 2.2, 1.9, 1.7, H + 2.8, 'stein', ohne='u')
        for x, h, w in ((0., 3.6, 0.), (-1.25, 2.7, 25.), (1.25, 2.5, -25.)):
            if st == 0 or x == 0:
                jungfrau(N, max(st, 1), H + 2.8, h, 'figur', w, mitte=(x, .9))
    for x0 in (X0, X1 - T):                                      # Türme: Sockel, Glockengeschoss mit Ecksäulen, geschweifte Haube, Laterne
        c = (x0 + T / 2, T / 2)
        R = lambda r_: (c[0] - r_, c[1] - r_, c[0] + r_, c[1] + r_)
        q = R(3.05)
        koerper(B, *q, H + .1, H + 2.1, 'putz')
        gebaelk(B, rechteck(*q), H + 1.8, .5, .3, 'stein')
        flach(B, *q, H + 2.3, 'stein')
        i = R(2.25)
        turmstube(B, *i, H + 2.2, H + 9.2, 'putz', 1, 1.7, .5, pf=.8, ges=.75)
        if st < 2:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    saeule(B, c[0] + sx * 2.55, c[1] + sy * 2.55, H + 2.3, 5.9, .3, 'stein', schlicht=True)
                    N.quader(c[0] + sx * 2.55 - .5, c[1] + sy * 2.55 - .5, H + 8.1, c[0] + sx * 2.55 + .5, c[1] + sy * 2.55 + .5, H + 9.3, 'stein', ohne='u')
        for s in 'senw':
            p, q_ = seite(*R(2.95), s)
            rundgiebel(B, p, q_, 2.95, 1.7, H + 9.9, 1.2, .1, -.25, 'stein', 'putz', .35)
        flach(B, *R(2.95), H + 9.95, 'stein')
        B.eck([(2.9, H + 9.9), (2.2, H + 10.9), (1.7, H + 12.4)], 'kuppel', c)
        B.eck([(1.5, H + 12.2), (1.5, H + 15.6)], 'putz', c)
        if st < 2:
            g = B.ringn(1.5, c)
            for k in range(8):
                p, q_ = g[k], g[(k + 1) % 8]
                tafel(B, p, q_, math.dist(p, q_) / 2, H + 12.9, .62, 2.1, 'dunkel', .03)
            B.eck([(2.0, H + 15.5), (2.0, H + 15.9)], 'stein', c, zu=True)
        N.dreh([(1.6, H + 15.8), (1.95, H + 16.5), (1.75, H + 17.3), (1.0, H + 18.), (.45, H + 18.6), (.3, H + 19.8), (0, H + 21.)], 'kuppel', n=(14, 8, 6)[st], mitte=c, zu=False)
        B.kreuz(c[0], c[1], H + 20.8, 1.7, 'eisen_', .16)
    _schiff(B, X0 + .3, X1 - .3, T, 58., 16.2, 9)
    koerper(B, -6.6, 38., 6.6, 51.2, 16., 18.6, 'putz')
    flach(B, -6.6, 38., 6.6, 51.2, 18.6, 'terrasse')
    _tambour(B, (0., 44.6), 5.9, 18.6, 4.6, 'putz', 'schiefer')
    # Kapelle San Roque links, Front zum Vorplatz, dazwischen niedriger Gang
    koerper(B, -30., -11., -17.5, 3.5, TIEF, 9.6, 'putz', {'e': [bogen(7.2, .3, 2., 3.3, 'tuer', .6, .3, st, gross=True), bogen(7.2, 6.3, 1.1, 1.1, 'glas', .35, .22, st)]})
    p, q = seite(-30., -11., -17.5, 3.5, 'e')
    gebaelk(B, rechteck(-30., -11., -17.5, 3.5), 8.9, .8, .45, 'stein')
    flach(B, -30., -11., -17.5, 3.5, 9.6, 'terrasse')
    rundgiebel(B, p, q, 7.25, 2.7, 9.6, 2.3, .2, .0, 'stein', 'putz', .45)
    rundgiebel(B, (q[0] - .75, q[1]), (p[0] - .75, p[1]), 7.25, 2.7, 9.6, 2.3, .05, .0, 'putz', 'putz', .45)
    B.eck([(2.6, 9.6), (2.6, 11.4)], 'putz', (-24.5, -3.5))
    N.dreh(halbkugel(2.7, 11.4, 2.3, 1., (6, 4, 3)[st]), 'schiefer', n=(16, 10, 8)[st], mitte=(-24.5, -3.5), zu=False)
    laterne(B, (-24.5, -3.5), .6, 13.6, 1.1, 'stein', 'schiefer')
    koerper(B, -17.5, 1.5, X0, 9., TIEF, 6.4, 'putz', {'s': [bogen(2.8, .3, 1.5, 2.6, 'tuer', .4, .22, st, gross=True)]}, 'ew')
    flach(B, -17.5, 1.5, X0, 9., 6.4, 'terrasse')
    B.kasten((-17.5, 1.5), (X0, 1.5), 0, 5.7, 5.9, 6.5, 0, .35, 'stein')
    # Gitter um den Vorplatz mit gerundeter Ecke
    g = [(-16.5, -18.6), (8.2, -18.9), (11.0, -17.2), (12.2, -14.), (12.4, -.4)]
    for p, q in zip(g, g[1:]):
        L = math.dist(p, q)
        B.kasten(p, q, 0, L, -2., .55, -.35, 0, 'sockel', ohne='u')
        N.flaeche([(*q, -2.), (*p, -2.), (*p, .55), (*q, .55)], 'sockel') if st < 2 else None
        if st < 2:
            k = max(1, round(L / 1.2))
            N.flaeche([(*p, .55), (*q, .55), (*q, 2.9), (*p, 2.9)], 'gitter', [(0, 0), (k, 0), (k, 1), (0, 1)])
            B.kasten(p, q, 0, L, 2.75, 2.85, -.05, .03, 'eisen_')


def santo_domingo_bau(B):
    st, N = B.st, B.N
    X0, X1, T, H = -12.2, 12.2, 6.6, 13.6
    a, b, m = (X0, 0.), (X1, 0.), X1
    ls = [bogen(m, .15, 2.7, 3.7, 'dunkel', 1.4, .3, st, gross=True), bogen(m, 8.6, 2., 3.2, 'glas', .5, .26, st, gross=True)]
    for s in (-1, 1):
        ls.append(bogen(m + s * 3.75, .15, 2., 2.9, 'dunkel', 1.4, .26, st, gross=True))
        ls += [bogen(m + s * (m - T / 2), .15, 1.8, 2.7, 'dunkel', 1.2, .24, st, gross=True), eckig(m + s * (m - T / 2), 7.6, 1.2, 1.9, 'dunkel', 'stein', .15)]
    wand(B, a, b, TIEF, H, 'putz', ls)
    # Mittelfeld: kannelierte Wandpfeiler, Gebälk und Dreiecksgiebel
    if st < 2:
        for x in (m - 5.1, m - 2.1, m + 2.1, m + 5.1):
            B.kasten(a, b, x - .42, x + .42, 0, 10.9, 0, .4, 'stein', ohne='uo')
        B.kasten(a, b, m - 1.5, m + 1.5, 7.1, 7.35, 0, 1., 'stein')
    if st == 0:
        B.kasten(a, b, m - 1.5, m + 1.5, 8.2, 8.4, .75, 1., 'stein')
        for i in range(9):
            B.kasten(a, b, m - 1.4 + i * .35 - .07, m - 1.4 + i * .35 + .07, 7.35, 8.2, .8, .95, 'stein', ohne='uo')
        B.kasten(a, b, m - 1.7, m + 1.7, 5.6, 6.7, 0, .12, 'dunkelstein')
    for s in (-1, 1):                                            # Gebälk beidseits des hohen Fensters
        u0, u1 = sorted((m + s * 1.6, m + s * 5.6))
        B.kasten(a, b, u0, u1, 10.8, 11.7, 0, .75, 'stein')
    P = B.lage(a, b)
    for s in (-1, 1):                                            # Giebelschrägen
        u0, u1 = m + s * 5.9, m
        for z0, z1, v0, v1 in ((11.7, 15.0, 0., .8),):
            k = [P(u0, z0, v1), P(u1, z1, v1), P(u1, z1 + .75, v1), P(u0, z0 + .6, v1)]
            o = [P(u0, z0 + .6, v1), P(u1, z1 + .75, v1), P(u1, z1 + .75, -.4), P(u0, z0 + .6, -.4)]
            w_ = [P(u0, z0, v0), P(u1, z1, v0), P(u1, z1, v1), P(u0, z0, v1)]
            for f in (k, o, w_):
                N.flaeche(f if s < 0 else f[::-1], 'stein')
    N.flaeche([P(m - 5.9, H - .1, 0), P(m + 5.9, H - .1, 0), P(m, 15.1, 0)], 'putz')
    # Oberwand dahinter mit Schnecken und Kreuz
    y = 2.4
    wand(B, (-5.7, y), (5.7, y), H - .5, 17.8, 'putz')
    N.wand((5.7, y + .8), (-5.7, y + .8), H - .5, 17.8, 'putz')
    B.kasten((-5.7, y), (5.7, y), 0, 11.4, 17.5, 17.9, -.9, .3, 'stein')
    rundgiebel(B, (-5.7, y), (5.7, y), 5.7, 2.2, 17.8, 1.5, .15, 0., 'stein', 'putz', .4)
    if st < 2:
        B.kreuz(0., y, 19.4, 2., 'eisen_', .16)
    flach(B, -5.7, 0., 5.7, y + .8, H, 'terrasse')
    for x0 in (X0, X1 - T):
        x1 = x0 + T
        for s in 'wen':
            z = TIEF if s == ('w' if x0 == X0 else 'e') else 10.
            wand(B, *seite(x0, 0., x1, T, s), z, H, 'putz', [eckig(T / 2, 7.6, 1.2, 1.9, 'dunkel', 'stein', .15), bogen(T / 2, .8, 1.4, 2.3, 'dunkel', .3, .2, st)] if z < 0 else ())
        r = rechteck(x0, 0., x1, T)
        gebaelk(B, r, H - 1., 1.2, .6, 'stein')
        flach(B, x0, 0., x1, T, H + .2, 'terrasse')
        c = (x0 + T / 2, T / 2)
        R = lambda r_: (c[0] - r_, c[1] - r_, c[0] + r_, c[1] + r_)
        turmstube(B, *R(3.0), H + .2, H + 7.4, 'putz', 1, 1.6, .42, pf=.8, ges=.5, glocken=False)
        flach(B, *R(3.0), H + 7.9, 'terrasse')
        turmstube(B, *R(2.75), H + 7.6, H + 13.4, 'putz', 1, 1.5, .42, pf=.75, ges=.5)
        flach(B, *R(2.75), H + 14., 'terrasse')
        if st < 2:
            for p, q in rechteck(*R(2.6)):
                zinnchen(B, p, q, H + 13.9, 1.5, 'stein')
        B.eck([(2.2, H + 13.8), (2.2, H + 15.4)], 'putz', c)
        N.dreh(halbkugel(2.35, H + 15.4, 2.3, 1., (6, 4, 3)[st]), 'ziegelkuppel', n=(16, 10, 8)[st], mitte=c, zu=False)
        laterne(B, c, .55, H + 17.5, 1.3, 'stein', 'ziegelkuppel')
    _schiff(B, X0 + .4, X1 - .4, T, 51., 12.4, 8)
    koerper(B, -5.7, 3.2, 5.7, 46., 12., 16.2, 'putz', {'e': [bogen(4 + i * 5.7, 13.3, 1.4, 1.1, 'glas', .3, .2, st) for i in range(7)], 'w': [bogen(4 + i * 5.7, 13.3, 1.4, 1.1, 'glas', .3, .2, st) for i in range(7)]}, 's')
    flach(B, -5.7, 3.2, 5.7, 46., 16.2, 'terrasse')
    _tambour(B, (0., 34.), 5.4, 16.2, 3.4, 'putz', 'ziegelkuppel')
    # Klosterflügel mit Bogengang links am Vorplatz und langer Flügel an der Defensa hinter der Kirche
    koerper(B, -24., -9., X0, 5., TIEF, 6.2, 'putz', {'s': [bogen(1.9 + i * 2.8, .15, 1.9, 2.4, 'dunkel', .8, .2, st, gross=True) for i in range(4)]}, 'e')
    flach(B, -24., -9., X0, 5., 6.2, 'terrasse')
    B.kasten((-24., -9.), (X0, -9.), 0, 11.8, 5.8, 6.3, 0, .35, 'stein')
    wand(B, (X0, -9.), (X0, 0.), TIEF, 6.2, 'putz', [bogen(2.3 + i * 3.4, .15, 2., 2.4, 'dunkel', .8, .2, st, gross=True) for i in range(2)])
    B.kasten((X0, -9.), (X0, 0.), 0, 9., 5.8, 6.3, 0, .35, 'stein')
    n = 7
    koerper(B, -14., 51., 9.5, 90., TIEF - 3., 7.4, 'putz', {'e': [eckig((i + .5) * 39 / n, z, 1.3, 2.3, 'dunkel', 'stein', .15) for i in range(n) for z in (-3.2, 2.6)]})
    B.kasten((9.5, 51.), (9.5, 90.), 0, 39., 6.9, 7.5, 0, .4, 'stein')
    flach(B, -14., 51., 9.5, 90., 7.4, 'terrasse')
    # Denkmal auf dem Vorplatz: gestufter Granit, Figurenkranz, Sarkophag aus Bronze
    c = (0., -9.6)
    for r, z0, z1 in ((3.1, -1., .7), (2.4, .7, 3.6), (1.9, 3.6, 4.2), (1.35, 4.2, 7.0), (1.75, 7.0, 7.9)):
        B.eck([(r, z0), (r * .96, z1)], 'dunkelstein' if z1 < 6 else 'stein', c, zu=True)
    if st < 2:
        for i in range(6):
            w = i * math.pi / 3 + .3
            p = (c[0] + 1.6 * math.cos(w), c[1] + 1.6 * math.sin(w))
            if st == 0:
                jungfrau(N, 1, 4.2, 2.7, 'bronze', 0., mitte=p)
            else:
                N.dreh([(.4, 4.2), (.3, 6.2), (0, 6.9)], 'bronze', n=5, mitte=p, zu=False)
        N.quader(c[0] - 1.1, c[1] - .5, 7.9, c[0] + 1.1, c[1] + .5, 8.7, 'bronze', ohne='u')


def _defensa(lib, aus, kennung, name, lokal, wiki, la, lo, bau, putz, stein, U, atlas=(2048, 1024, 512), platz=None):
    M = Mal(kennung, lib, aus, name=name, gross=1.6, orm=True, atlas=atlas)
    stoffe(M, putz, stein, tuer=(.035, (.9, 1., .8)))
    M.foto('dunkelstein', 'Rock019', 2.4, einfarbig=True, hell=.13, farbe=(1.18, 1., .92), schmutz=.3, var=.12)
    M.foto('figur', 'plastered_wall', 2., einfarbig=True, hell=.62, farbe=(1.12, 1., .72), schmutz=.35, streifen=.3)
    M.foto('kuppel', 'plastered_wall', 2., einfarbig=True, hell=.17, farbe=(.62, 1., .84), schmutz=.4, var=.14, streifen=.4)
    M.foto('schiefer', 'PaintedMetal012', 2., einfarbig=True, hell=.26, farbe=(.92, 1., 1.02), schmutz=.4, var=.12, streifen=.4)
    M.foto('ziegelkuppel', 'clay_roof_tiles_02', 2.5, einfarbig=True, hell=.17, farbe=(1.8, 1., .6), schmutz=.35, var=.12)
    M.foto('terrasse', 'plastered_wall', 3., einfarbig=True, hell=.24, farbe=(1.25, 1., .82), schmutz=.4)
    M.foto('gitter', 'Rock019', 1., einfarbig=True, hell=.02, gitter=(3, .125, .040, .035), dichte=.5)  # senkrechte Eisenstäbe alle 15 cm zwischen zwei Gurten (1 Einheit = 1,2 m); Anteil über .3, sonst verschwinden sie ab 40 m

    def netze(st):
        B = Bau(M, kennung[:6] + str(st), st)
        bau(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(la, lo, 178.7)
    M.fertig(la, lo, 178.7, name_lokal=lokal, wikidata=wiki, sicht=1200, front=358.7, grund=[w(*p) for p in U], **({} if platz is None else dict(hoehe=platz[0], eben=dict(ring=[w(*p) for p in platz[1]], hoehe=platz[0], rand=1., saum=4.))))


def san_francisco(lib, aus):
    _defensa(lib, aus, 'san-francisco-buenos-aires', 'San Francisco', 'Basílica de San Francisco', 'Q4579815', -34.610372, -58.371818, san_francisco_bau,
             (.44, (1.18, 1., .78)), (.40, (1.16, 1., .80)), [(-30, -19), (12.4, -19), (12.4, 58), (-12, 58), (-12, 9), (-30, 9)],
             # Sonst setzt sich die Kirche auf den tiefsten Geländepunkt an der Rückseite, fast drei Meter zu tief: Vorplatz und Gitter lagen unter dem Boden
             platz=(35.9, [(-31., -12.5), (-16.8, -12.5), (-16.8, -19.), (8.2, -19.2), (11.2, -17.4), (12.6, -14.), (12.6, 1.), (-31., 1.)]))


def santo_domingo(lib, aus):
    _defensa(lib, aus, 'santo-domingo-buenos-aires', 'Santo Domingo', 'Basílica de Nuestra Señora del Rosario', None, -34.612731, -58.371706, santo_domingo_bau,
             (.46, (1.32, 1., .72)), (.42, (1.30, 1., .74)), [(-24, -9), (-12.2, -9), (-12.2, -13), (12.4, -13), (12.4, 51), (9.6, 90), (-14, 90), (-14, 5), (-24, 5)],
             platz=(28.9, [(-24.5, -9.5), (-12.7, -9.5), (-12.7, -13.5), (12.6, -13.5), (12.6, 1.), (-24.5, 1.)]))  # ebener Vorplatz auf Höhe der Defensa, sonst sinkt die Front fast drei Meter ein


ALLE = dict(rosada=casa_rosada, cabildo=cabildo, piramide=piramide, markt=mercado, faehre=transbordador, stadion=bombonera, francisco=san_francisco, domingo=santo_domingo)
if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[w](a[0], a[1])
