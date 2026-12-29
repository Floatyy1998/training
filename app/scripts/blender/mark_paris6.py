# Paris links der Seine: Musée d'Orsay (Uferfront mit sieben Bögen zwischen zwei Uhrenpavillons) und der Invalidendom. Umrisse aus OpenStreetMap, Höhen aus Fotos gemessen
# Aufruf: blender -b --factory-startup -P mark_paris6.py -- <Texturensammlung> <Ausgabeordner> [orsay|invalides]
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, Mal, argumente  # noqa: E402
from mark_bau import balustrade, docken, eckig, front, gebaelk, halbkugel, kuppel, saeule, welt  # noqa: E402
from mark_paris4 import kalk, versetzt  # noqa: E402
from mark_paris5 import haube  # noqa: E402
from typ_kirchen import Bau, rund  # noqa: E402

# ---------- Musée d'Orsay ----------
# Uferfront auf y = 0, Blick zur Seine nach -y. Sieben Bögen mit 14,5 m Abstand um x = 0, Uhrenpavillons bei +-58,95
OA, OP, OH, OG, OT = 14.5, 58.95, 10.55, 16., 78.  # Achsmaß, Pavillonmitte, halbe Pavillonbreite, Hauptgesims, Tiefe
OE, OU = 23.4, 22.6  # Eckgesims der Pavillons, Mitte der Uhr


def bogenring(B, a, b, u, z, r0, r1, v, st, n=13):
    """Keilsteine rings um einen Rundbogen (Mitte z), abwechselnd weit vorstehend"""
    P, f = B.lage(a, b), B.N.flaeche
    for i in range(n if st == 0 else 6):
        k, sp = n if st == 0 else 6, .018 if st == 0 else 0.
        w0, w1, v1 = math.pi * i / k + sp, math.pi * (i + 1) / k - sp, v if i % 2 == 0 or st else v * .7
        g = lambda r, w, t: P(u - r * math.cos(w), z + r * math.sin(w), t)
        f([g(r1, w0, v1), g(r0, w0, v1), g(r0, w1, v1), g(r1, w1, v1)], 'quader')
        f([g(r0, w0, 0.), g(r0, w1, 0.), g(r0, w1, v1), g(r0, w0, v1)], 'quader')
        f([g(r1, w0, v1), g(r1, w1, v1), g(r1, w1, 0.), g(r1, w0, 0.)], 'quader')
        if st == 0 or i in (0, k - 1):
            f([g(r0, w0, 0.), g(r0, w0, v1), g(r1, w0, v1), g(r1, w0, 0.)], 'quader')
            f([g(r0, w1, 0.), g(r1, w1, 0.), g(r1, w1, v1), g(r0, w1, v1)], 'quader')


def pavillon(B, x, st):
    """Uhrenpavillon: Tür, Bogenfenster, großes Zifferblatt unter dem Rundgiebel, geschweiftes Schieferdach mit Laterne"""
    N, a, b, v = B.N, (x - OH, -1.1), (x + OH, -1.1), -1.1
    fe = [rund(OH, .1, 4.6, 4.2, fuell='holz', rahmen=.5, tief=.9), rund(OH, 8.1, 4.4, 1.6, rahmen=.5, tief=.8, sprosse='blei')] if st < 2 else []
    B.wand(a, b, OG - 1.2, 'quader', fe, ecke=0.)
    if st == 2:
        P = B.lage(a, b)
        N.flaeche([P(OH - 2.3, 0, .06), P(OH + 2.3, 0, .06), P(OH + 2.3, 5.9, .06), P(OH - 2.3, 5.9, .06)], 'holz')
        N.flaeche([P(OH - 2.1, 8.3, .06), P(OH + 2.1, 8.3, .06), P(OH + 2.1, 11.9, .06), P(OH - 2.1, 11.9, .06)], 'glas')
    for y0, y1, s in ((v, 20., 1), (v, 20., -1)):  # Flanken
        p, q = ((x + OH, y0), (x + OH, y1)) if s > 0 else ((x - OH, y1), (x - OH, y0))
        B.wand(p, q, OE, 'quader', [], z0=0. if st else -1.2, ecke=0., sockel=False)
    if st < 2:
        bogenring(B, a, b, OH, 9.7, 2.95, 4.6, .4, st)
        for s in (-1, 1):  # Quaderwände neben Tür und Fenster
            for i in range(9 if st == 0 else 1):
                h = 1.08 if st == 0 else 9.7
                B.kasten(a, b, *sorted((OH + s * 2.95, OH + s * 4.6)), i * h + (.04 if st == 0 else 0.), (i + 1) * h, 0., .4 if i % 2 == 0 else .3, 'quader', ohne='')
    for u in (1.7, 2 * OH - 1.7):  # breite Ecklisenen mit Fugen
        B.kasten(a, b, u - 1.7, u + 1.7, 0., OG - 1.2, 0., .45, 'quader', ohne='uo')
        if st == 0:
            B.kasten(a, b, u - 1.75, u + 1.75, 0., 1.4, 0., .6, 'stein', ohne='u', fase=.08)
            for i in range(6):
                B.kasten(a, b, u - 1.55, u + 1.55, 2. + i * 2.05, 3.8 + i * 2.05, .45, .55, 'quader', ohne='')
    gebaelk(B, [(x - OH, 8.), (x - OH, v), (x + OH, v), (x + OH, 8.)], OG - 1.2, 1.7, 1., zu=False)
    # Aufbau mit der Uhr
    B.wand(a, b, OE, 'quader', [], z0=OG + .5, ecke=0., sockel=False)
    for u in (1.9, 2 * OH - 1.9):
        B.kasten(a, b, u - 1.8, u + 1.8, OG + .5, OE - 1.2, 0., .5, 'quader', ohne='uo')
        if st == 0:
            B.kasten(a, b, u - 1.1, u + 1.1, OG + 2., OE - 2.6, .5, .62, 'stein', ohne='', fase=.05)
    R1, R0 = 7.7, 6.1
    P, f, n = B.lage(a, b), N.flaeche, (28, 14, 8)[st]
    w0 = math.asin((OE - OU) / R1)
    q = lambda r, i, t: P(OH - r * math.cos(w0 + (math.pi - 2 * w0) * i / n), OU + r * math.sin(w0 + (math.pi - 2 * w0) * i / n), t)
    for i in range(n):  # Rundgiebel: Feld, Wulst vorn, Untersicht, Rücken
        f([P(OH, OE - .2, .02), q(R1, i + 1, .02), q(R1, i, .02)], 'stein')
        f([q(R0 + .5, i, 1.35), q(R0 + .5, i + 1, 1.35), q(R1 + .3, i + 1, 1.35), q(R1 + .3, i, 1.35)], 'stein')
        f([q(R0 + .5, i, .02), q(R0 + .5, i + 1, .02), q(R0 + .5, i + 1, 1.35), q(R0 + .5, i, 1.35)], 'stein')
        f([q(R1 + .3, i, 1.35), q(R1 + .3, i + 1, 1.35), q(R1 + .3, i + 1, -9.), q(R1 + .3, i, -9.)], 'zink')
    for s in (0, 1):  # waagerechte Gesimsstücke neben dem Rundgiebel
        u0, u1 = (-.9, OH - R1 + .2) if s == 0 else (OH + R1 - .2, 2 * OH + .9)
        B.kasten(a, b, u0, u1, OE - .9, OE, 0., 1.35, 'stein')
        if st < 2:
            B.kasten(a, b, u0 + .4, u1 - .4, OE - 1.5, OE - .9, 0., .7, 'stein', ohne='o')
    m = (28, 14)[min(st, 1)]
    if st < 2:  # Ring um das Zifferblatt
        for r0, r1, t0, t1 in ((3.55, 3.9, .35, .55), (3.9, 4.9, .3, .3)) if st == 0 else ((3.55, 4.7, .35, .35),):
            for i in range(m):
                g = lambda r, k, t: P(OH + r * math.cos(2 * math.pi * k / m), OU + r * math.sin(2 * math.pi * k / m), t)
                f([g(r0, i, t0), g(r1, i, t1), g(r1, i + 1, t1), g(r0, i + 1, t0)], 'stein')
                if r1 > 4.5:
                    f([g(r1, i, .02), g(r1, i + 1, .02), g(r1, i + 1, t1), g(r1, i, t1)], 'stein')
        B.uhr(a, b, OH, OU, 3.5, 'ziffer', 'zeiger')
    else:
        f([P(OH + 3.6 * math.cos(2 * math.pi * k / 10), OU + 3.6 * math.sin(2 * math.pi * k / 10), .1) for k in range(10)], 'ziffer')
    # Dach: vierseitig geschweift, oben flach mit Laterne
    d = lambda e: [(x - OH - .6 + e, v + .5 + e), (x + OH + .6 - e, v + .5 + e), (x + OH + .6 - e, 20.6 - e), (x - OH - .6 + e, 20.6 - e)]
    haube(N, [(d(0.), OE), (d(.9), OE + 1.), (d(2.), OE + 4.), (d(3.6), OE + 7.4), (d(5.6), OE + 10.4), (d(6.2), OE + 11.)] if st < 2 else [(d(0.), OE), (d(2.), OE + 4.), (d(6.), OE + 11.)], 'schiefer', 'zink')
    if st < 2:
        gebaelk(B, d(6.), OE + 10.9, .8, .5, 'zink', zahn=False)
    N.dreh([(2.4, OE + 11.6), (2.2, OE + 12.5), (1.35, OE + 13.), (1.75, OE + 13.8), (1.7, OE + 14.8), (1.2, OE + 17.6), (.75, OE + 18.9), (.85, OE + 19.5), (.5, OE + 20.2), (0, OE + 20.6)] if st < 2 else [(2.1, OE + 11.), (1.4, OE + 16.), (0, OE + 20.6)], 'zink', n=(12, 8, 5)[st], mitte=(x, 9.7), zu=False)


def orsayform(M, name, st):
    B = Bau(M, name, st, hoch=1.2)
    N, xi, xa = B.N, OP - OH, OP + OH
    # Uferfront mit den sieben Bögen
    a, b = (-xi, 0.), (xi, 0.)
    P = B.lage(a, b)
    ls = [rund(xi + (i - 3) * OA, .2, 8.2, 5.9, rahmen=1.1, tief=1.3, sprosse='blei') for i in range(7)]
    B.wand(a, b, OG - 1.6, 'quader', ls if st < 2 else [], ecke=0., sockel=False)
    for i in range(7):
        u = xi + (i - 3) * OA
        if st == 2:
            N.flaeche([P(u + 4.1 * math.cos(math.pi * k / 6), 6.1 + 4.1 * math.sin(math.pi * k / 6), .06) for k in range(7)] + [P(u - 4.1, .2, .06), P(u + 4.1, .2, .06)], 'glas')
            continue
        bogenring(B, a, b, u, 6.2, 5.2, 6.75, .3, st, 15)
        # Vordach aus Eisen und Glas, darunter die Türen
        B.kasten(a, b, u - 5.2, u + 5.2, 4.1, 4.42, -.4, 3.1, 'eisen')
        N.flaeche([P(u - 4.05, .15, -1.1), P(u + 4.05, .15, -1.1), P(u + 4.05, 4.1, -1.1), P(u - 4.05, 4.1, -1.1)], 'dunkel')
        if st == 0:
            for k in range(6):
                B.kasten(a, b, u - 4.05 + k * 1.62 - .09, u - 4.05 + k * 1.62 + .09, .15, 4.1, -1.1, -.95, 'eisen', ohne='uo')
            for k in range(1, 6):  # Pfosten der Bogenfenster
                B.kasten(a, b, u - 4.1 + k * 1.367 - .07, u - 4.1 + k * 1.367 + .07, 4.4, 6.1 + math.sqrt(4.1 ** 2 - (k * 1.367 - 4.1) ** 2) * .98, -1.25, -1.05, 'eisen', ohne='uo')
            B.kasten(a, b, u - .75, u + .75, 9.8, 12., 0., .65, 'stein', ohne='', fase=.12)  # Schlussstein
    for i in range(8):  # Pfeiler mit Fugen zwischen den Bögen
        u = min(max(xi + (i - 3.5) * OA, 2.), 2 * xi - 2.)
        if st < 2:
            B.kasten(a, b, u - 1.15, u + 1.15, 0., OG - 1.6, 0., .35, 'quader', ohne='uo')
        if st == 0:
            B.kasten(a, b, u - 1.4, u + 1.4, 0., 1.3, 0., .55, 'stein', ohne='u', fase=.08)
            B.kasten(a, b, u - .8, u + .8, 10.6, 12.6, .35, .5, 'stein', ohne='', fase=.05)
    gebaelk(B, [a, b], OG - 1.6, 1.7, 1.1, zu=False)
    B.kasten((-xi, 0.), (xi, 0.), 0., 2 * xi, OG + .1, OG + 1.75, -.5, .1, 'stein', ohne='ulr')
    B.kasten((-xi, 0.), (xi, 0.), 0., 2 * xi, OG + 1.75, OG + 2., -.6, .25, 'stein', ohne='lr')
    if st < 2:  # Kartuschen über den Bögen 1, 3, 5, 7 und Sockel der drei Stadtgöttinnen über 2, 4, 6
        for i in range(7):
            x = (i - 3) * OA
            if st == 0:  # Ranken als geschwungene Keile zu beiden Seiten, Felder in der Brüstung
                for s in (-1, 1):
                    v = [(1.3, 2.), (6.3, 2.), (5.6, 2.35), (4.7, 2.3), (3.9, 2.75), (3.1, 2.8), (2.1, 3.6), (1.3, 3.7)]
                    g = [(x + s * q, -.45, OG + z) for q, z in v]
                    N.flaeche(g[::s], 'stein')
                    N.flaeche([(p, .35, z) for p, _, z in g][::-s], 'stein')
                    for p, q in zip(g[1:], g[2:]):
                        N.flaeche([p, q, (q[0], .35, q[2]), (p[0], .35, p[2])][::-s], 'stein')
                    N.quader(x + s * 4.6 - 1.9, -.2, OG + .45, x + s * 4.6 + 1.9, 0., OG + 1.5, 'stein', ohne='n')
            if i % 2:
                N.quader(x - 2.2, -1., OG + .1, x + 2.2, .7, OG + 1.9, 'stein', ohne='u')
                N.quader(x - 1.6, -.8, OG + 1.9, x + 1.6, .7, OG + 2.5, 'stein', ohne='u')
            else:
                N.quader(x - 1.7, -.95, OG + .1, x + 1.7, .5, OG + 1.7, 'stein', ohne='u')
                N.dreh([(1.5, OG + 1.7), (1.7, OG + 2.4), (1.3, OG + 3.2), (.55, OG + 3.6), (.6, OG + 3.9), (0, OG + 4.2)], 'stein', n=(10, 6)[st], mitte=(x, -.2), sy=.5, zu=False)
                for s in (-1, 1):
                    N.dreh([(0, OG + 1.6), (.8, OG + 1.9), (.7, OG + 2.5), (0, OG + 2.9)], 'stein', n=(8, 5)[st], mitte=(x + s * 2.3, -.2), zu=False)
    for s in (-1, 1):
        pavillon(B, s * OP, st)
    # Dach hinter der Brüstung: Schieferhang, darüber die gläserne Tonne der Bahnhofshalle
    hang = [(.4, OG + .1), (.6, OG + 2.4), (14., OG + 9.4), (19., OG + 11.)]
    k = (12, 8, 5)[st]
    tonne = [(40. - 21. * math.cos(math.pi * i / k), OG + 11. + 5.6 * math.sin(math.pi * i / k)) for i in range(k + 1)]
    hinten = [(61., OG + 11.), (74., OG + 4.), (OT, OG)]  # Traufe genau auf der Mauerkrone: ein Schlitz oder ein Überstand ohne Untersicht ließe von der Straße den Himmel durchscheinen
    zug = hang + tonne[1:-1] + hinten
    for i, ((y0, z0), (y1, z1)) in enumerate(zip(zug, zug[1:])):
        m = 'glasdach' if 0 < i - 2 < k - 1 and st < 3 else 'schiefer'
        N.flaeche([(-xa, y0, z0), (xa, y0, z0), (xa, y1, z1), (-xa, y1, z1)], m)
    if st == 0:  # Rippen der Tonne
        for j in range(1, 14):
            x = -xa + 2 * xa * j / 14
            for (y0, z0), (y1, z1) in zip(tonne, tonne[1:]):
                N.flaeche([(x - .3, y0, z0 + .2), (x + .3, y0, z0 + .2), (x + .3, y1, z1 + .2), (x - .3, y1, z1 + .2)], 'zink')
    for s in (-1, 1):  # Stirnseiten: Mauer bis zum Gesims, darüber das Glasfeld der Halle
        g = [(s * xa, y, z) for y, z in zug] + [(s * xa, OT - .3, OG - 1.), (s * xa, .4, OG - 1.)]
        N.flaeche(g[::-1] if s > 0 else g, 'stein')
        h = [(s * (xa + .15), 40. - 17. * math.cos(math.pi * i / k), OG + 6. + 9. * math.sin(math.pi * i / k)) for i in range(k + 1)]
        N.flaeche(h[::-1] if s > 0 else h, 'glasdach')
        p, q = ((xa, 0.), (xa, OT)) if s > 0 else ((-xa, OT), (-xa, 0.))
        front(B, p, q, 0., OG, 'quader', 12, lambda i, u: [eckig(u, z, 1.7, 3., rahmen=.2) for z in (1.2, 6.2, 10.6)])
        # Anbau: im Westen das Hotel mit fünf Geschossen und Mansarde, im Osten ein schmaler Rest
        w = 23. if s > 0 else 10.5
        x0, x1 = sorted((s * xa, s * (xa + w)))
        ring = [(x0, -.4), (x1, -.4), (x1, 46.), (x0, 46.)]
        for i, (c, d) in enumerate(zip(ring, ring[1:] + ring[:1])):
            if (i == 3) == (s > 0) and i in (1, 3):
                continue
            n = max(2, round(math.dist(c, d) / 3.9))
            front(B, c, d, 0., 19., 'quader', n, lambda i, u: [eckig(u, z, 1.5, h, rahmen=.18) for z, h in ((.9, 3.2), (5.9, 2.8), (10.4, 2.6), (14.7, 2.1))], boden=True)
        gebaelk(B, ring, 18.4, 1.2, .8, zahn=False)
        e = lambda t: [(x0 + t, -.4 + t), (x1 - t, -.4 + t), (x1 - t, 46. - t), (x0 + t, 46. - t)]
        haube(N, [(e(.2), 19.6), (e(1.7), 23.4), (e(3.6), 24.6)], 'schiefer', 'zink')
        if st < 2:
            for i in range(round(w / 3.9)):  # Gauben zur Seine
                u = x0 + w * (i + .5) / round(w / 3.9)
                N.quader(u - .85, -.1, 20., u + .85, 1.8, 22.6, 'stein', ohne='un')
                N.flaeche([(u - .55, -.12, 20.4), (u + .55, -.12, 20.4), (u + .55, -.12, 22.2), (u - .55, -.12, 22.2)], 'glas')
            for x in (x0 + w * .3, x0 + w * .75):
                N.quader(x - .5, 12., 23., x + .5, 15., 27.4, 'stein', ohne='u')
    front(B, (xa, OT), (-xa, OT), 0., OG, 'quader', 24, lambda i, u: [eckig(u, z, 1.7, 3., rahmen=.2) for z in (1.2, 6.2, 10.6)])
    # Eingangshalle im Westen mit gläsernem Vordach
    x0, x1 = xa + 23., xa + 40.
    for c, d in (((x0, 20.5), (x1, 20.5)), ((x1, 20.5), (x1, 57.)), ((x1, 57.), (x0, 57.))):
        n = max(2, round(math.dist(c, d) / 7.2))
        front(B, c, d, 0., 13., 'quader', n, lambda i, u: rund(u, .3, 4.4, 8.6, rahmen=.5, tief=.7), boden=True)
    gebaelk(B, [(x0, 20.5), (x1, 20.5), (x1, 57.), (x0, 57.)], 13., 1.4, .9)
    balustrade(B, [(x0, 20.8), (x1 - .3, 20.8), (x1 - .3, 56.7), (x0, 56.7)], 14.4, 1.3, zu=False)
    N.flaeche([(x0, 20.5, 14.4), (x1, 20.5, 14.4), (x1, 57., 14.4), (x0, 57., 14.4)], 'zink')
    N.flaeche([(xa, 46., 14.4), (x0, 46., 14.4), (x0, 57., 14.4), (xa, 57., 14.4)], 'zink')
    N.flaeche([(x0, 57., -1.2), (xa, 57., -1.2), (xa, 57., 14.4), (x0, 57., 14.4)], 'quader')
    return N


def orsay(lib, aus):
    NORD = 204.9
    LAT, LON = versetzt(48.86, 2.3266, 24.9, 9.35, 29.)
    M = Mal('musee-d-orsay', lib, aus, name="Musée d'Orsay", gross=2.8, atlas=(2048, 1024, 512), orm=True, glatt=32.)
    kalk(M)
    docken(M, hell=.52, farbe=(1.13, 1., .79))
    M.foto('schiefer', 'roof_slates_02', 2.4, einfarbig=True, streu=True, hell=.15, farbe=(.93, 1., 1.1), schmutz=.35, var=.12, streifen=.3, kante=0)
    M.farbton('zink', (.21, .24, .255), rau=.5, schmutz=.4, var=.14, streifen=.4, kante=0, dichte=.6)
    M.farbton('glasdach', (.13, .155, .175), rau=.2, schmutz=.3, var=.14, streifen=.2, kante=0, dichte=.4)
    M.farbton('eisen', (.035, .04, .04), rau=.55, schmutz=.3, var=.12, streifen=.2, kante=0, dichte=.6)
    M.farbton('ziffer', (.60, .58, .50), rau=.35, schmutz=.2, var=.06, streifen=0, kante=0, dichte=1.)
    M.farbton('zeiger', (.04, .035, .03), rau=.5, schmutz=.2, var=.06, streifen=0, kante=0, dichte=1.)
    from typ_concorde import sitzende
    fig = []
    for i in (-1, 0, 1):  # Stadtgöttinnen Toulouse, Bordeaux, Nantes: Sitzfiguren mit Blick zur Seine
        g = sitzende(M, 'kas202', 4.3, OG + 2.5, 24000)
        x = 2 * OA * i
        M.forme(g, lambda co, _, x=x: np.stack([x - co[:, 0], -.2 - co[:, 1], co[:, 2]], 1))
        fig.append(M.material(g, 'stein'))
    fein = M.objekt([orsayform(M, 'fein', 0)], 'urbild')
    for st in (0, 1, 2):
        N = M.netz('g%d' % st)
        for j, g in enumerate(fig):
            N.aus(M.dezimiere(g, (2400, 500, 90)[st], 'g%d_%d' % (st, j)), 'stein')
        N.eng = (.03, .08, .2)[st]
        M.stufe(st, [orsayform(M, 'orsay%d' % st, st), N], quelle=[fein, *fig], kaefig=(.03, .1, .35)[st])
    w = welt(LAT, LON, NORD)
    xa = OP + OH
    um = [(-xa - 10.5, -1.5), (xa + 23., -1.5), (xa + 23., 20.5), (xa + 40., 20.5), (xa + 40., 57.), (xa, 57.), (xa, OT), (-xa, OT), (-xa, 46.), (-xa - 10.5, 46.)]
    M.fertig(LAT, LON, NORD, wikidata='Q23402', name_lokal="Musée d'Orsay", deckt=['musee-d-orsay'], sicht=2600, hoehe=35.0, eben={'ring': [w(*p) for p in um], 'hoehe': 35.0, 'rand': 8.0, 'saum': 22.0}, grund=[w(*p) for p in um])


# ---------- Invalidendom ----------
# Mitte der Kuppel im Ursprung, Säulenvorbau im Süden (-y), Soldatenkirche nach Norden
IB, IS = 28.2, 29.  # halbe Seite des Unterbaus, Oberkante Gesims


def domform(M, name, st):
    B = Bau(M, name, st, hoch=1.2)
    N, n = B.N, (48, 24, 12)[st]
    ring = [(-IB, -IB), (IB, -IB), (IB, IB), (-IB, IB)]
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        for z0, z1, h in ((0., 14.2, 6.), (14.2, 27.2, 5.4)):
            front(B, a, b, z0, z1, 'quader', 5, lambda j, u: rund(u, z0 + 3.4, 3.1 if j % 2 == 0 else 2.6, h, rahmen=.4, tief=.7) if j != 2 or i else None, pfeiler=1.5, vor=.5, pmat='stein', boden=z0 == 0)
            gebaelk(B, [a, b], z1 - (.9 if z0 == 0 else .2), 1.1 if z0 == 0 else 2., .8 if z0 == 0 else 1.2, zu=False, zahn=z0 > 0)
        balustrade(B, [(a[0] * .985, a[1] * .985), (b[0] * .985, b[1] * .985)], IS, 1.6, zu=False)
    N.flaeche([(x, y, IS) for x, y in ring], 'zink')
    # Säulenvorbau: zwei Geschosse, Giebel
    for z0, z1 in ((0., 13.3), (14.4, 27.)):
        for x in (-9.6, -7.4, -3.4, 3.4, 7.4, 9.6):
            saeule(B, x, -IB - 3.4, z0, z1 - z0, .75, schlicht=True)
        gebaelk(B, [(10.8, -IB), (10.8, -IB - 4.4), (-10.8, -IB - 4.4), (-10.8, -IB)][::-1], z1, 1.1 if z0 == 0 else 2., .8, zu=False, zahn=z0 > 0)
        N.flaeche([(-10.8, -IB - 4.4, z1), (10.8, -IB - 4.4, z1), (10.8, -IB, z1), (-10.8, -IB, z1)][::-1], 'stein')
        N.flaeche([(-10.8, -IB - 4.4, z1 + 1.1), (10.8, -IB - 4.4, z1 + 1.1), (10.8, -IB, z1 + 1.1), (-10.8, -IB, z1 + 1.1)], 'stein')
    from mark_bau import giebelfeld
    giebelfeld(B, (-11.4, -IB - 4.6), (11.4, -IB - 4.6), IS, 4.8, .7)
    N.flaeche([(-12., -IB - 5.2, IS), (0., -IB - 5.2, IS + 5.1), (0., -8., IS + 5.1), (-12., -8., IS)], 'zink')
    N.flaeche([(0., -IB - 5.2, IS + 5.1), (12., -IB - 5.2, IS), (12., -8., IS), (0., -8., IS + 5.1)], 'zink')
    for u in ([(-12., -IB - 5.2, IS), (0., -IB - 5.2, IS + 5.1), (0., -8., IS + 5.1), (-12., -8., IS)], [(0., -IB - 5.2, IS + 5.1), (12., -IB - 5.2, IS), (12., -8., IS), (0., -8., IS + 5.1)]):
        N.flaeche(u[::-1], 'stein')  # Untersicht des Giebeldachs: von unten sah man sonst durch den Überstand in den Himmel
    # Tambour: Sockel, Säulenpaare vor 12 Fenstern, Umgang, oberes Geschoss mit Voluten
    N.dreh([(19.6, IS), (19.6, 37.6), (20.2, 37.8), (20.2, 38.8), (16.6, 38.9)], 'stein', n=n, zu=False)
    k = 12
    pol = lambda r, w: (r * math.cos(w), r * math.sin(w))
    for r, z0, z1, bb, z, h in ((16.9, 38.8, 53.4, 3.5, 41.2, 8.8), (14.6, 57.4, 66.2, 2.7, 58.8, 5.4)):
        for i in range(k):
            w0, w1 = 2 * math.pi * (i - .5) / k, 2 * math.pi * (i + .5) / k
            a, b = pol(r / math.cos(math.pi / k), w0), pol(r / math.cos(math.pi / k), w1)
            L = math.dist(a, b)
            B.wand(a, b, z1, 'stein', [rund(L / 2, z, bb, h, rahmen=.4, tief=.6, sprosse='blei')] if st < 2 else [], z0=z0, ecke=0., sockel=False)
            if st == 2:
                P = B.lage(a, b)
                N.flaeche([P(L / 2 - bb / 2, z, .08), P(L / 2 + bb / 2, z, .08), P(L / 2 + bb / 2, z + h, .08), P(L / 2 - bb / 2, z + h, .08)], 'glas')
    for i in range(k):
        w = 2 * math.pi * (i + .5) / k
        j = N.marke()
        for s in (-1, 1):
            saeule(B, 18.2, s * 1.35, 38.8, 14.6, .72, schlicht=True)
        N.quader(15.6, -2.3, 53.4, 19.2, 2.3, 57., 'stein')
        if st < 2:
            N.quader(18.4, -2.5, 56.3, 19.9, 2.5, 57.1, 'stein')
            N.quader(17., -2.1, 57.1, 19.2, 2.1, 58.5, 'stein', ohne='u')
            v = [(14.4, 57.1), (18.6, 57.1), (18.3, 58.9), (16.9, 60.2), (16.2, 62.6), (15.9, 65.4), (14.4, 66.)]  # Volute als Strebe
            for s in (-1, 1):
                N.flaeche([(x, s * .75, z) for x, z in v][::-s], 'stein')
            for (x0, z0), (x1, z1) in zip(v[1:], v[2:]):
                N.flaeche([(x0, -.75, z0), (x0, .75, z0), (x1, .75, z1), (x1, -.75, z1)], 'stein')
            N.dreh([(.75, 66.8), (.5, 67.6), (.95, 68.4), (.5, 69.4), (.25, 69.7), (.4, 70.1), (0, 71.2)], 'stein', n=(8, 5)[st], mitte=(15.6, 0.), zu=False)  # Feuervasen
        N.drehe(math.degrees(w), ab=j)
    N.dreh([(17.1, 53.4), (17.3, 54.8), (17.4, 55.9), (18.6, 56.4), (18.7, 57.1), (14.4, 57.2)], 'stein', n=n, zu=False)
    if st < 2:
        balustrade(B, [pol(18.2, 2 * math.pi * i / 24) for i in range(24)], 57.1, 1.3)
    N.dreh([(14.8, 65.8), (14.9, 66.2), (15.9, 66.6), (15.9, 67.2), (14.1, 67.5)], 'stein', n=n, zu=False)
    # Kuppel: Blei und Gold, zwölf goldene Rippen, dazwischen goldene Trophäen
    prof = [(14.2, 67.2), (14.1, 68.8)] + halbkugel(14., 68.8, 12.8, 4.6, 9)[1:]
    kuppel(B, (0., 0.), prof, 'blei_dach', (48, 24, 12), rippen=12, breit=2.6, dick=.3, rmat='gold')
    N.dreh([(14.35, 67.4), (14.35, 68.7), (14.1, 68.8)], 'gold', n=n, zu=False)
    if st < 2:
        for i in range(12):
            w = 2 * math.pi * (i + .5) / 12
            for (r0, z0), (r1, z1), b0, b1 in (((13.75, 70.6), (12.9, 73.4), .7, 1.5), ((12.9, 73.4), (11.8, 75.6), 1.5, .7), ((11.6, 75.9), (9.9, 78.), .8, 1.2), ((9.9, 78.), (8.2, 79.5), 1.2, .5)):
                l = math.hypot(r1 - r0, z1 - z0)
                dr, dz = (z1 - z0) / l * .34, (r0 - r1) / l * .34
                Q = lambda r, q, z: (math.cos(w) * r - math.sin(w) * q, math.sin(w) * r + math.cos(w) * q, z)
                N.flaeche([Q(r0 + dr, -b0, z0 + dz), Q(r0 + dr, b0, z0 + dz), Q(r1 + dr, b1, z1 + dz), Q(r1 + dr, -b1, z1 + dz)], 'gold')
    # Laterne und Spitze, ganz vergoldet
    N.dreh([(4.7, 81.), (4.3, 82.4), (4.9, 83.4), (4.9, 84.4), (3., 84.5)], 'gold', n=(24, 14, 8)[st], zu=False)
    if st < 2:
        for i in range(4):
            j = N.marke()
            for s in (-1, 1):
                N.dreh([(.42, 84.4), (.34, 84.9), (.32, 90.), (.5, 90.6)], 'gold', n=(8, 5)[st], mitte=(2.9, s * .75), zu=False)
            N.quader(1.6, -1.2, 84.4, 2.8, 1.2, 90.6, 'gold', ohne='uo')
            N.quader(2.2, -1.3, 90.6, 3.5, 1.3, 91.4, 'gold')
            N.dreh([(.35, 91.4), (.42, 92.4), (.2, 93.3), (.22, 93.7), (0, 94.)], 'gold', n=5, mitte=(2.9, 0.), zu=False)
            N.drehe(45 + 90 * i, ab=j)
        N.dreh([(1.5, 84.4), (1.5, 90.6)], 'dunkel', n=8, zu=False)
    else:
        N.dreh([(2.3, 84.4), (2.3, 91.)], 'gold', n=6, zu=False)
    N.dreh([(3., 90.6), (3.1, 91.3), (2., 92.2), (1.3, 92.8), (.35, 102.), (.7, 102.4), (.7, 103.1), (.1, 103.6), (.1, 104.)], 'gold', n=(12, 8, 5)[st], zu=False)
    if st < 2:
        N.quader(-.1, -.1, 103.6, .1, .1, 106.8, 'gold', ohne='u')
        N.quader(-.75, -.1, 105.4, .75, .1, 105.65, 'gold')
    # Soldatenkirche nach Norden: lange Halle mit Schieferdach
    a, b, y0, y1, zt = 13., 13., IB, IB + 62., 17.
    for p, q in (((a, y0), (a, y1)), ((a, y1), (-a, y1)), ((-a, y1), (-a, y0))):
        front(B, p, q, 0., zt, 'quader', max(3, round(math.dist(p, q) / 6.6)), lambda i, u: [rund(u, 2., 2.6, 5., rahmen=.3), rund(u, 10.4, 2.4, 4.4, rahmen=.3)], boden=True)
    gebaelk(B, [(a, y0), (a, y1), (-a, y1), (-a, y0)], zt, 1.1, .8, zu=False, zahn=False)
    for s in (-1, 1):
        N.flaeche([(s * (a + .8), y0, zt + 1.1), (s * (a + .8), y1 + .8, zt + 1.1), (0., y1 - 6., 28.), (0., y0, 28.)][::s], 'schiefer')
    N.flaeche([(a + .8, y1 + .8, zt + 1.1), (-a - .8, y1 + .8, zt + 1.1), (0., y1 - 6., 28.)], 'schiefer')
    return N


def invalides(lib, aus):
    NORD = 4.
    LAT, LON = 48.85503, 2.31256
    M = Mal('dome-des-invalides', lib, aus, name='Invalidendom', gross=3., atlas=(2048, 1024, 512), orm=True, glatt=34.)
    # glatter, fein gefugter Haustein wie am Louvre: die große Quaderkachel sah aus der Nähe fleckig aus
    kalk(M, quader=lambda n: M.foto(n, 'sandstone_blocks_08', 2.4, einfarbig=True, hell=.58, farbe=(1.16, 1., .82), schmutz=.22, var=.06, streifen=.30, patina=.05, kante=.01, dreck=(.24, .205, .155)))
    docken(M, hell=.50, farbe=(1.13, 1., .80))
    M.foto('schiefer', 'roof_slates_02', 2.4, einfarbig=True, streu=True, hell=.16, farbe=(.93, 1., 1.12), schmutz=.35, var=.12, streifen=.3, kante=0)
    M.farbton('zink', (.255, .285, .30), rau=.5, schmutz=.4, var=.14, streifen=.4, kante=0, dichte=.6)
    M.farbton('blei_dach', (.085, .085, .095), rau=.5, schmutz=.4, var=.25, streifen=.3, kante=0, dichte=.8)
    M.farbton('gold', (.72, .47, .12), rau=.3, schmutz=.25, var=.1, streifen=.15, kante=0, glanz=1., dichte=1.)
    for st in (0, 1, 2):
        M.stufe(st, [domform(M, 'inv%d' % st, st)])
    w = welt(LAT, LON, NORD)
    um = [(-IB - 1., -IB - 5.), (IB + 1., -IB - 5.), (IB + 1., IB + 1.), (14., IB + 1.), (14., IB + 63.), (-14., IB + 63.), (-14., IB + 1.), (-IB - 1., IB + 1.)]
    M.fertig(LAT, LON, NORD, wikidata='Q1246956', name_lokal='Dôme des Invalides', deckt=['dome-des-invalides', 'cathedrale-saint-louis-des-invalides'], sicht=4000, grund=[w(*p) for p in um])


ALLE = {'orsay': orsay, 'invalides': invalides}

if __name__ == '__main__':
    a = argumente()
    for w_ in a[2:] or ALLE:
        ALLE[w_](*a[:2])
