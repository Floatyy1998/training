# Bautypen Kirchen, dritter Teil: kirche_kuppel (Giebelfront, Kuppel auf hohem Tambour über der Vierung), kirche_klassisch (zweigeschossige Säulenfront zwischen zwei Türmen,
# wie die klassischen Stadtkirchen des 17. und 18. Jahrhunderts). Baukasten, Achsen und Werkstoffe aus typ_kirchen.py: Front nach -y, Chor nach +y
# Aufruf: blender -b --factory-startup -P typ_kirchen3.py -- <Texturensammlung> <Ausgabeordner> [Namen ...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from typ_kirchen import SCHIEFER, UNTEN, Bau, backe, kreis, rund, schluss, stoffe, tuer  # noqa: E402
from typ_kirchen2 import quadrat, recht, saeule  # noqa: E402


def giebel3(B, a, b, u0, u1, z, h, v, mat='stein'):
    """Dreiecksgiebel vor der Wand a -> b: von u0 bis u1, Fuß auf z, Spitze h höher, v vor der Wand"""
    P, um, f = B.lage(a, b), (u0 + u1) / 2, B.N.flaeche
    f([P(u0, z, v), P(u1, z, v), P(um, z + h, v)], mat)
    f([P(u0, z, v), P(um, z + h, v), P(um, z + h, 0), P(u0, z, 0)], mat)
    f([P(um, z + h, v), P(u1, z, v), P(u1, z, 0), P(um, z + h, 0)], mat)
    f([P(u0, z, 0), P(u1, z, 0), P(u1, z, v), P(u0, z, v)], mat)


def schiff(B, y0, y1, ys, BA, BM, TS, TO, TR, FI, fenster, ober, og=.55):
    """Langhaus von y0 bis y1: niedrige Seitenschiffe mit Pultdach, Obergaden, Satteldach. fenster(u), ober(u): Öffnungen der beiden Wandzonen"""
    st = B.st
    for s in (1, -1):
        W = lambda x: ((s * x, y0), (s * x, y1)) if s > 0 else ((s * x, y1), (s * x, y0))
        U = lambda y: y - y0 if s > 0 else y1 - y
        w = W(BA)
        B.wand(*w, TS, 'kalk', [fenster(U(y)) for y in ys], lai='stein')
        for y in [y0 + .4] + [(a + b) / 2 for a, b in zip(ys, ys[1:])] + [y1 - .4] if st < 2 else ():  # Wandpfeiler zwischen den Fenstern
            B.kasten(*w, U(y) - .4, U(y) + .4, B.hoch, TS - .55, 0., .22, 'stein', ohne='uo')
        B.gesims(w, TS - .32, 'stein', .22, .32, zu=False)
        w = W(BM)
        B.wand(*w, TR, 'kalk', [ober(U(y)) for y in ys], z0=TO - .3, lai='stein')
        B.gesims(w, TR - .34, 'stein', .22, .34, zu=False)
        k = (TO - TS) / (BA - BM)
        p = [(s * (BA + .35), y0, TS - .35 * k), (s * (BA + .35), y1, TS - .35 * k), (s * BM, y1, TO), (s * BM, y0, TO)]
        B.dach(p[::s], (0,) if s > 0 else (2,), d=.14)
    B.sattel(BM, y0 + .3, y1 + .2, TR, FI, .35, og)


def querhaus(B, ym, bq, BM, QX, TR, FI, fenster):
    """Zwei Querarme mit Giebel, First quer zur Längsachse auf Höhe FI"""
    for s in (1, -1):
        a, b = ((s * QX, ym - bq), (s * QX, ym + bq)) if s > 0 else ((s * QX, ym + bq), (s * QX, ym - bq))
        B.wand(a, b, TR, 'kalk', fenster(bq), lai='stein', giebel=FI - TR)
        for u in (.45, 2 * bq - .45) if B.st < 2 else ():
            B.kasten(a, b, u - .45, u + .45, B.hoch, TR - .1, 0., .2, 'stein', ohne='uo')
        for y, o in ((ym - bq, -1), (ym + bq, 1)):
            e, f = ((s * BM, y), (s * QX, y)) if s * o < 0 else ((s * QX, y), (s * BM, y))
            B.wand(e, f, TR, 'kalk')
            dz = .35 * (FI - TR) / bq
            d = [(s * (QX + .3), y + o * .35, TR - dz), (0, y + o * .35, TR - dz), (0, ym, FI), (s * (QX + .3), ym, FI)]
            B.dach(d if s * o > 0 else d[::-1], (0, 3) if s * o > 0 else (2, 3), d=.14)


def chor(B, y1, lang, BM, TR, FI, n=5):
    """Chorjoch und vieleckige Apsis im Osten; gibt das Ende in y zurück"""
    y2 = y1 + lang
    ec = [(BM, y1), (BM, y2)] + [(BM * math.cos(math.pi * i / n), y2 + BM * math.sin(math.pi * i / n)) for i in range(1, n)] + [(-BM, y2), (-BM, y1)]
    for i, (a, b) in enumerate(zip(ec, ec[1:])):
        B.wand(a, b, TR, 'kalk', [rund(math.dist(a, b) / 2, 4., 1.2, 3.6, rahmen=.2)], lai='stein', ecke=.03)
        if B.st < 2 and i:
            B.kasten(a, b, -.2, .25, B.hoch, TR - .6, 0., .2, 'stein', ohne='uo')
    B.gesims(ec, TR - .34, 'stein', .22, .34, zu=False)
    schluss(B, ec, y1 - .5, y2, FI, TR, .4, .45)
    return y2 + BM


# ---------- Kuppelkirche: Giebelfront mit Rose, Querhaus, Kuppel auf zwölfeckigem Tambour ----------
def kuppel(M, name, st):
    B = Bau(M, name, st, hoch=.6)
    N = B.N
    Y0, BA, BM, TS, TO, TR, FI = -20., 8.6, 5.4, 7.2, 8.8, 13., 16.4
    ym, bq, QX = 6., 5.4, 10.2
    ye = ym - bq
    # Front: Portal zwischen Wandpfeilern, Rose, Giebel; daneben die Stirnen der Seitenschiffe mit Nebentüren
    a, b = (-BM, Y0), (BM, Y0)
    B.wand(a, b, TR, 'kalk', [tuer(BM, 2.6, 4.2, rahmen=.42, tief=.8), kreis(BM, 8.1, 2.8, rahmen=.3, speichen=8, masswerk='stein')], lai='stein', giebel=FI - TR)
    if st < 2:
        for u in (.45, 2 * BM - .45):
            B.kasten(a, b, u - .45, u + .45, B.hoch, TR - 1.1, 0., .2, 'stein', ohne='uo')
        for x in (-3.1, -1.95, 1.95, 3.1):  # Säulenvorbau vor dem Portal: vier Säulen, Gebälk, Dreiecksgiebel
            saeule(B, x, Y0 - .8, .1, 5.85, .36, n=12)
        B.kasten(a, b, BM - 3.6, BM + 3.6, 5.85, 6.6, 0., 1.2, 'stein')
        giebel3(B, a, b, BM - 3.75, BM + 3.75, 6.6, 1.25, 1.25)
        B.kasten(a, b, -.1, 2 * BM + .1, TR - 1.1, TR - .25, 0., .28, 'stein')
    for s in (-1, 1):
        e, f = ((-BA, Y0), (-BM, Y0)) if s < 0 else ((BM, Y0), (BA, Y0))
        B.wand(e, f, TS, 'kalk', [tuer((BA - BM) / 2, 1.25, 2.3, rahmen=.22, tief=.5), kreis((BA - BM) / 2, 4.7, 1.1, rahmen=.16)], lai='stein')
        N.flaeche([(*e, TS), (*f, TS), (s * BM, Y0, TO)], 'kalk')
    schiff(B, Y0, ye, [-16.6, -12., -7.4, -2.8], BA, BM, TS, TO, TR, FI, lambda u: rund(u, 2.6, 1.2, 2., rahmen=.2), lambda u: kreis(u, 9.9, 1.5, rahmen=.18))
    querhaus(B, ym, bq, BM, QX, TR, FI, lambda u: [rund(u, 4.2, 2.2, 4.4, rahmen=.3)])
    # Vierung: quadratischer Sockel über den Dächern, Tambour mit Fenstern, Kuppel, Laterne
    c, ZB, RD, ZD = (0., ym), 17.6, 5.2, 24.6
    q = quadrat(0., ym, bq)
    for i in range(4):
        B.wand(q[i], q[(i + 1) % 4], ZB, 'kalk', z0=TR - .4)
    B.gesims(q, ZB - .5, 'stein', .3, .5)
    N.flaeche([(x, y, ZB) for x, y in q], 'blei')
    o = B.ringn(RD, c, 12)
    for i in range(12):
        a, b = o[i], o[(i + 1) % 12]
        l = math.dist(a, b)
        B.wand(a, b, ZD, 'kalk', [rund(l / 2, 19.3, 1., 2.6, rahmen=.17)], z0=ZB, lai='stein')
        if st < 2:
            B.kasten(a, b, -.14, .24, ZB + .5, ZD - .5, 0., .16, 'stein', ohne='uo')
            B.kasten(a, b, l - .24, l + .14, ZB + .5, ZD - .5, 0., .16, 'stein', ohne='uo')
    B.gesims(o, ZB + .15, 'stein', .25, .35)
    B.gesims(o, ZD - .3, 'stein', .4, .6)
    k = [(RD + .35, ZD + .25), (RD + .35, ZD + .5), (RD + .05, ZD + .55), (RD + .05, ZD + .9), (RD - .15, ZD + 2.), (RD - .7, ZD + 3.4), (RD - 1.6, ZD + 4.7), (RD - 2.7, ZD + 5.7), (1., ZD + 6.5), (.85, ZD + 6.6)]
    N.dreh(k if st < 2 else [(RD + .35, ZD + .25), (RD - .15, ZD + 2.), (RD - 1.6, ZD + 4.7), (0, ZD + 9.6)], 'kuppel', n=(28, 16, 8)[st], mitte=c, zu=False)
    zl = ZD + 6.5
    if st < 2:
        B.eck([(.85, zl - .1), (.85, zl + 2.2), (1.15, zl + 2.3), (1., zl + 2.6), (.5, zl + 3.3), (0, zl + 3.6)], 'stein', c)
        for i in range(8) if st == 0 else ():
            a, b = B.ringn(.85, c)[i], B.ringn(.85, c)[(i + 1) % 8]
            B.kasten(a, b, .16, math.dist(a, b) - .16, zl + .4, zl + 1.9, 0., .03, 'dunkel', ohne='oulr')
    B.kreuz(0, ym, zl + 3.6, 1.9, 'gold', .2)
    ende = chor(B, ym + bq, 3.2, BM, TR, FI)
    N.quader(-BA, Y0 - 1.5, UNTEN, BA, Y0 + .3, .1, 'stein', ohne='un')  # Stufen vor den drei Türen
    N.quader(-BA - .4, Y0 - 1.9, UNTEN, BA + .4, Y0 + .3, -.06, 'stein', ohne='un')
    N.schiebe(0., -(Y0 - 1.9 + ende) / 2)
    return N


# ---------- Klassische Stadtkirche: zwei Säulenordnungen übereinander zwischen zwei Türmen mit rundem Aufsatz ----------
def klassisch(M, name, st):
    B = Bau(M, name, st, hoch=.6)
    N = B.N
    Y0, BA, BM, TS, TO, TR, FI = -24., 9.2, 5.2, 8., 9.6, 16.6, 20.2
    T, TX = 2.9, 8.1
    ty, YL, YW, xi = Y0 + T, Y0 + 2.6, Y0 + 2 * T, TX - T
    Z0, ZE1, ZG1, ZE2, ZG2 = .45, 7.3, 8.6, 14.7, 16.
    # Vorhalle: Rückwand mit drei Türen und drei Fenstern, davor zwei Säulenreihen übereinander, jede trägt ein Gebälk
    a, b = (-xi, YL), (xi, YL)
    B.wand(a, b, ZE2, 'kalk', [tuer(xi - 3.3, 1.5, 2.9, z=Z0, rahmen=.26, tief=.6), tuer(xi, 2.2, 3.6, z=Z0, rahmen=.34, tief=.7), tuer(xi + 3.3, 1.5, 2.9, z=Z0, rahmen=.26, tief=.6),
                               rund(xi - 3.3, 9.7, 1.3, 2.4, rahmen=.22), rund(xi, 9.7, 1.5, 2.6, rahmen=.24), rund(xi + 3.3, 9.7, 1.3, 2.4, rahmen=.22)], lai='stein')
    N.quader(-xi, Y0 - .1, UNTEN, xi, YL, Z0, 'stein', ohne='un')  # Boden der Vorhalle, davor zwei Stufen
    N.quader(-xi, Y0 - .5, UNTEN, xi, Y0 - .1, .3, 'stein', ohne='un')
    N.quader(-xi, Y0 - .9, UNTEN, xi, Y0 - .5, .15, 'stein', ohne='un')
    N.quader(-xi, Y0 + .15, ZE1, xi, YL, ZG1, 'stein', ohne='n')
    N.quader(-xi, Y0 + .15, ZE2, xi, YW, ZG2, 'stein', ohne='n')
    N.quader(-xi, Y0 + .2, ZG2, xi, Y0 + .45, ZG2 + 1., 'stein', ohne='u')  # Brüstung über der Front
    if st < 2:
        N.quader(-xi, Y0 + .3, ZG1, xi, Y0 + .5, ZG1 + .95, 'stein', ohne='u')  # Brüstung der oberen Halle
    for x in (-3.9, -1.3, 1.3, 3.9):
        if st < 2:
            saeule(B, x, Y0 + .72, Z0, ZE1, .5, n=12)
            saeule(B, x, Y0 + .72, ZG1, ZE2, .42, n=12)
        else:  # fern: Pfeiler statt Säulen, damit die Front nicht leer wird
            N.quader(x - .4, Y0 + .32, Z0, x + .4, Y0 + 1.12, ZE1, 'stein', ohne='uo')
            N.quader(x - .34, Y0 + .38, ZG1, x + .34, Y0 + 1.06, ZE2, 'stein', ohne='uo')
    # Türme: Schaft in der Höhe der Front, quadratisches Glockengeschoss, achteckiger Aufsatz mit Säulen, Haube
    T2, Z2, R3, Z3 = 2.5, 23., 2., 28.4
    for s in (-1, 1):
        cx = s * TX
        c = (cx, ty)
        q = quadrat(cx, ty, T)
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            frei = i == 0 or i == (1 if s > 0 else 3)
            B.wand(a, b, ZG2, 'kalk', [recht(T, 2.6, 1.1, 2.4, rahmen=.2), rund(T, 9.8, 1.2, 2.4, rahmen=.22)] if frei else [], lai='stein', ecke=.05)
            for u in (.4, 2 * T - .4) if st < 2 and frei else ():
                B.kasten(a, b, u - .4, u + .4, B.hoch, ZE1, 0., .16, 'stein', ohne='uo')
                B.kasten(a, b, u - .36, u + .36, ZG1, ZE2, 0., .14, 'stein', ohne='uo')
        B.gesims(q, ZE1 + .4, 'stein', .3, .9)
        B.gesims(q, ZE2 + .4, 'stein', .35, .9)
        N.flaeche([(x, y, ZG2) for x, y in q], 'blei')
        q2 = quadrat(cx, ty, T2)
        for i in range(4):
            a, b = q2[i], q2[(i + 1) % 4]
            B.wand(a, b, Z2, 'kalk', [rund(T2, ZG2 + 1.3, 1.7, 3.3, fuell='dunkel', rahmen=.24, tief=.7)], z0=ZG2, lai='stein')
            for u in (.32, 2 * T2 - .32) if st < 2 else ():
                B.kasten(a, b, u - .32, u + .32, ZG2 + .2, Z2 - .6, 0., .14, 'stein', ohne='uo')
        B.gesims(q2, Z2 - .45, 'stein', .4, .7)
        for i in range(4) if st < 2 else ():  # kleiner Giebel über jeder Seite des Glockengeschosses
            giebel3(B, q2[i], q2[(i + 1) % 4], .1, 2 * T2 - .1, Z2 + .25, 1.3, .35)
        N.flaeche([(x, y, Z2 + .25) for x, y in q2], 'blei')
        o8 = B.ringn(R3, c)
        for i in range(8):
            a, b = o8[i], o8[(i + 1) % 8]
            B.wand(a, b, Z3, 'kalk', [rund(math.dist(a, b) / 2, Z2 + 1.5, .75, 2.4, fuell='dunkel', rahmen=.14, tief=.5)], z0=Z2 + .25, lai='stein')
            if st == 0:
                saeule(B, cx + (a[0] - cx) * 1.03, ty + (a[1] - ty) * 1.03, Z2 + .5, Z3 - .5, .2, n=8)
        B.gesims(o8, Z3 - .3, 'stein', .3, .5)
        if st < 2:  # flacher Abschluss mit Brüstung, wie bei den klassischen Türmen ohne Haube
            B.eck([(R3 + .1, Z3 + .2), (R3 + .1, Z3 + 1.1), (R3 - .14, Z3 + 1.1)], 'stein', c)
        N.flaeche([(x, y, Z3 + (.95 if st < 2 else .2)) for x, y in o8], 'blei')
    # Langhaus hinter der Front, Querhaus, Chor
    B.wand((-BM, YW), (BM, YW), TR, 'kalk', z0=ZG2 - .2, giebel=FI - TR)
    ym, bq, QX = 13.2, 5.2, BA + .8
    ye = ym - bq
    schiff(B, YW, ye, [-15.6, -10.4, -5.1, .1, 5.4], BA, BM, TS, TO, TR, FI, lambda u: rund(u, 2.4, 1.3, 2.6, rahmen=.2), lambda u: rund(u, 11.4, 1.4, 2.4, rahmen=.2), og=.3)
    querhaus(B, ym, bq, BM, QX, TR, FI, lambda u: [rund(u, 3.2, 2.2, 4.6, rahmen=.3), kreis(u, 11.2, 2.2, rahmen=.24)])
    ende = chor(B, ym + bq, 3.2, BM, TR, FI)
    N.schiebe(0., -(Y0 - .9 + ende) / 2)
    return N


# ---------- Backen ----------
KALK = lambda M, hell=.56, breite=2.4: lambda n: M.foto(n, 'sandstone_blocks_08', breite, einfarbig=True, hell=hell, farbe=(1.16, 1., .82), schmutz=.32, var=.07, streifen=.4, moos=.04, patina=.08, kante=.012, dreck=(.24, .205, .155))


def werk(M):
    stoffe(M, 'kalk', 'stein', 'dach', 'first', 'unter', 'kuppel', 'blei', 'glas', 'holz', 'laden', 'dunkel', 'gold', dach=SCHIEFER(M), kalk=KALK(M), stein=KALK(M, .61, 3.2),
           first=lambda n: M.farbton(n, (.13, .14, .15), rau=.6, schmutz=.4, var=.15, streifen=.3, kante=0),
           kuppel=lambda n: M.farbton(n, (.20, .225, .24), rau=.5, schmutz=.45, var=.12, streifen=.6, kante=.01, dichte=1.2))


def kirche_kuppel(lib, aus):
    backe('kirche_kuppel', 'Kuppelkirche', lib, aus, kuppel, werk, b=21., t=42.1, h=36.6, hinweis='Giebelfront im Westen (-y), Kuppel über der Vierung')


def kirche_klassisch(lib, aus):
    backe('kirche_klassisch', 'Klassische Kirche mit Säulenfront', lib, aus, klassisch, werk, gross=1.7, b=22.7, t=51.7, h=29.5, hinweis='Säulenfront zwischen zwei Türmen im Westen (-y)')


ALLE = {'kirche_kuppel': kirche_kuppel, 'kirche_klassisch': kirche_klassisch}

if __name__ == '__main__':
    a = argumente()
    for n in a[2:] or ALLE:
        ALLE[n](a[0], a[1])
