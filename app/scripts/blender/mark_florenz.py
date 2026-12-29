# Wahrzeichen Florenz: vecchio (Ponte Vecchio mit Bögen, Goldschmiedeläden, Hinterhäusern auf Holzstreben, Terrasse mit Cellini und dem Vasarikorridor).
# Ursprung 43.767996, 11.253153 auf der Brücke, +y entlang der Brücke nach Norden (Kompass 28), +x flussaufwärts nach Osten, z 0 = 46 m über dem Meer. Umrisse aus OpenStreetMap (ODbL), Höhen an Fotos gemessen.
# Fahrbahn, Belag und die flache Platte darunter zeichnet der Brückenbau der Welt (worldbridgebau.ts). Dieses Modell umhüllt die Platte: Mauern 0,25 m vor ihren Kanten, Bögen unter ihrer Unterseite, Pfeiler um ihre Pfeiler.
# Aufruf: blender -b --factory-startup -P mark_florenz.py -- <Texturensammlung> <Ausgabeordner> [vecchio]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS, Teile, feld, figur_scan, welt  # noqa: E402
from mark_venedig3 import zeig  # noqa: E402

LAT, LON, NORD, NULL = 43.767996, 11.253153, 28., 46.
UNTEN = -2.6
FI = {**{'schau%d' % i: feld(i % 3 * 342 + 2, i // 3 * 204 + 2, 336, 196) for i in range(6)}, **{'tor%d' % i: feld(i * 256 + 1, 411, 253, 298) for i in range(4)},
      **{'tuch%d' % i: feld(i * 342 + 2, 716, 336, 144) for i in range(3)}, **{'schild%d' % i: feld(i % 3 * 342 + 2, 867 + i // 3 * 62, 336, 56) for i in range(6)}}


def verlauf(p):
    def f(y):
        if y <= p[0][0]:
            return p[0][1]
        for (a, u), (b, v) in zip(p, p[1:]):
            if y <= b:
                return u + (v - u) * (y - a) / (b - a)
        return p[-1][1]
    return f


# Höhe der Lauffläche. Das Register gibt sie der Strecke im Feld bahn vor (unten in vecchio), der Brückenbau der Welt legt Belag und Platte danach aus (gemessen 11 cm darüber).
# Die Ufer der Welt liegen hier nur 0,6 m über dem Arno statt etwa 6 m: Darum sind die Bögen flacher als in echt (Pfeil 3,6 statt 4,4 m) und die Fahrbahn steigt zur Mitte. Steigen die Kais, D, BOGEN, KZ und die Vorköpfe anheben
HOEHEN = ((-54, 3.4), (-44, 4.2), (-33, 5.0), (-16, 5.75), (0, 6.0), (16, 5.75), (33, 5.0), (44, 4.2), (54, 3.4))
D = verlauf(HOEHEN)
# Kanten der Platte, gemessen aus der Kachel florenz 680, Stufe 2
_W = verlauf([(-54, -14.4), (-40, -14.55), (-24, -14.72), (-16, -14.55), (-13.5, -14.4), (-10, -13.65), (-6, -13.15), (-3, -12.6), (0, -12.25), (6, -12.27), (12, -12.65), (17, -12.95), (22, -13.12), (54, -13.15)])
_E = verlauf([(-54, 9.98), (-40, 10.15), (-24, 10.44), (-14, 10.27), (-4, 9.94), (6, 9.83), (14, 9.8), (30, 10.02), (54, 10.16)])
KANTE = lambda s, y: _E(y) if s > 0 else _W(y)
# Bögen: Anfang, Ende, Kämpfer, Scheitel; dazwischen die beiden Pfeiler
BOGEN = ((-46.0, -19.3, .75, 3.45), (-13.0, 14.0, .85, 4.45), (21.0, 47.6, .75, 3.4))
PFEILER = ((-19.3, -13.0), (14.0, 21.0))
T0, T1 = -6.8, 12.3  # offene Terrasse
XF = {-1: -6.3, 1: 2.6}  # Ladenfronten zur Gasse
XI = {-1: -8.1, 1: 9.2}  # innere Wand der Hinterhäuser: im Westen über den Ladendächern, im Osten an der Flusswand des Korridors
KW, KO, KZ = 5.0, 9.2, 15.9  # Korridor: Wand zur Gasse, Wand zum Fluss, Traufe


def intrados(b, y):
    a, e, zs, zk = b
    w, p = (e - a) / 2, zk - zs
    r = (w * w + p * p) / (2 * p)
    return zk - r + math.sqrt(max(0., r * r - (y - (a + e) / 2) ** 2))


def laengs(x0, y0, y1, s, x1=None):
    """Wandlinie entlang der Brücke, Außenseite in Richtung s"""
    x1 = x0 if x1 is None else x1
    return ((x0, y0), (x1, y1)) if s > 0 else ((x1, y1), (x0, y0))


# ---------------------------------------------------------------- Unterbau aus Stein
def unterbau(B):
    N, st = B.N, B.st
    nb = (18, 10, 6)[st]
    for s in (-1, 1):
        X = lambda y: KANTE(s, y)
        oben = lambda y: D(y) + (1.02 if T0 < y < T1 else -.35)

        def streif(y0, y1, u0, u1, plan=None):
            zeig(N, [(X(y0), y0, u0), (X(y1), y1, u1), (X(y1), y1, oben((y0 + y1) / 2 + (y1 - y0) * .499)), (X(y0), y0, oben((y0 + y1) / 2 - (y1 - y0) * .499))], (s, 0, 0), 'stein', plan=pl)
        pl = B.M.plan((s, 0, 0))
        for b in BOGEN:
            k = sorted({b[0] + (b[1] - b[0]) * (.5 - .5 * math.cos(math.pi * i / nb)) for i in range(nb + 1)} | {y for y in (T0, T1) if b[0] < y < b[1]})
            for y0, y1 in zip(k, k[1:]):
                streif(y0, y1, intrados(b, y0), intrados(b, y1))
                zeig(N, [(_W(y0), y0, intrados(b, y0)), (_W(y1), y1, intrados(b, y1)), (0, y1, intrados(b, y1)), (0, y0, intrados(b, y0))] if s < 0 else [(0, y0, intrados(b, y0)), (0, y1, intrados(b, y1)), (_E(y1), y1, intrados(b, y1)), (_E(y0), y0, intrados(b, y0))], (0, 0, -1), 'stein')
                if st < 2:  # Bogenring, 12 cm vor der Wand
                    v, h = s * .12, .72
                    a, c = (y0, intrados(b, y0)), (y1, intrados(b, y1))
                    ym = (b[0] + b[1]) / 2
                    r = (((b[1] - b[0]) / 2) ** 2 + (b[3] - b[2]) ** 2) / (2 * (b[3] - b[2]))
                    n = lambda q: ((q[0] - ym) / r, (q[1] - b[3] + r) / r)
                    a2, c2 = [(q[0] + n(q)[0] * h, min(q[1] + n(q)[1] * h, D(q[0]) - .1)) for q in (a, c)]
                    P = lambda q, o: (X(q[0]) + o, q[0], q[1])
                    zeig(N, [P(a, v), P(c, v), P(c2, v), P(a2, v)], (s, 0, 0), 'ring')
                    if st == 0:
                        zeig(N, [P(a2, v), P(c2, v), P(c2, 0), P(a2, 0)], (0, 0, 1), 'ring')
                        zeig(N, [P(a, v), P(c, v), P(c, 0), P(a, 0)], (0, 0, -1), 'ring')
            for y, f in ((b[0], 1), (b[1], -1)):  # Flanken der Pfeiler und Widerlager
                zeig(N, [(0, y, UNTEN), (X(y), y, UNTEN), (X(y), y, b[2]), (0, y, b[2])], (0, f, 0), 'stein')
        for y0, y1 in PFEILER + ((-54, BOGEN[0][0]), (BOGEN[2][1], 54)):
            streif(y0, y1, UNTEN, UNTEN)
        for (y0, y1), hoch in zip(PFEILER, (3.0, 3.1)):  # Vorköpfe: spitz, mit schräger Haube
            ym, w, zk = (y0 + y1) / 2, 3.3, 4.5
            sp, a, b = (X(ym) + s * w, ym), (X(y0), y0), (X(y1), y1)
            for p, f in ((a, -1), (b, 1)):
                zeig(N, [(*p, UNTEN), (*sp, UNTEN), (*sp, hoch), (*p, hoch)], (s * .7, f, 0), 'stein')
                zeig(N, [(*p, hoch), (*sp, hoch), (X(ym), ym, zk)], (s * .3, f * .3, 1), 'stein')
    # Brüstung der Terrasse: innere Seite und Deckplatte; so dick, dass das Geländer der Welt darin verschwindet
    for s in (-1, 1):
        n = (6, 3, 1)[st]
        for i in range(n):
            y0, y1 = T0 + (T1 - T0) * i / n, T0 + (T1 - T0) * (i + 1) / n
            a, b = [(KANTE(s, y), y) for y in (y0, y1)]
            i0, i1 = [(p[0] - s * .85, p[1]) for p in (a, b)]
            zeig(N, [(*i0, D(y0) - .3), (*i1, D(y1) - .3), (*i1, D(y1) + 1.02), (*i0, D(y0) + 1.02)], (-s, 0, 0), 'stein')
            if st == 2:
                zeig(N, [(*a, D(y0) + 1.02), (*b, D(y1) + 1.02), (*i1, D(y1) + 1.02), (*i0, D(y0) + 1.02)], (0, 0, 1), 'ring')
                continue
            q = [((p[0] + s * o, p[1]), (r[0] + s * o, r[1])) for (p, r), o in (((a, b), .10), ((i0, i1), -.08))]
            z0, z1 = D(y0) + 1.02, D(y1) + 1.02
            (oa, ob), (ia, ib) = q
            zeig(N, [(*oa, z0 + .14), (*ob, z1 + .14), (*ib, z1 + .14), (*ia, z0 + .14)], (0, 0, 1), 'ring')
            zeig(N, [(*oa, z0), (*ob, z1), (*ob, z1 + .14), (*oa, z0 + .14)], (s, 0, 0), 'ring')
            zeig(N, [(*ia, z0), (*ib, z1), (*ib, z1 + .14), (*ia, z0 + .14)], (-s, 0, 0), 'ring')
            zeig(N, [(*oa, z0), (*ob, z1), (*b, z1), (*a, z0)], (0, 0, -1), 'ring')


# ---------------------------------------------------------------- Dach, Fenster, Streben
def dach(B, p, traufe, dicke=.14, ziegel=True):
    """Ziegelfläche p (4 Punkte, die ersten zwei an der Traufe) mit Stirnbrett und einer Reihe vorstehender Hohlziegel. traufe: Richtung, in die sie hängt (x, y)"""
    N, st = B.N, B.st
    q = p if zoben(p) else [p[1], p[0], p[3], p[2]]
    N.schraeg(q, 'ziegel')
    if st == 2:
        return
    a, b = p[0], p[1]
    zeig(N, [(a[0], a[1], a[2] - dicke), (b[0], b[1], b[2] - dicke), b, a], (*traufe, 0), 'braun')
    if st == 0 and ziegel:
        L = math.dist(a, b)
        n = max(2, round(L / .30))
        e = [(b[i] - a[i]) / L for i in range(3)]
        for i in range(n):  # Hohlziegel an der Traufe
            m = [a[k] + e[k] * L * (i + .5) / n for k in range(3)]
            O = lambda u, z, v: (m[0] + e[0] * u + traufe[0] * v, m[1] + e[1] * u + traufe[1] * v, m[2] + e[2] * u + z)
            h = .105
            vorn, hint = [O(-h, -.03, .07), O(0, .085, .07), O(h, -.03, .07)], [O(-h, .03, -.34), O(0, .185, -.34), O(h, .03, -.34)]
            zeig(N, vorn, (*traufe, 0), 'dunkel')
            for k in (0, 1):
                zeig(N, [vorn[k], vorn[k + 1], hint[k + 1], hint[k]], (e[0] * (k * 2 - 1), e[1] * (k * 2 - 1), 1), 'ziegel')


def zoben(p):
    u, v = [p[1][i] - p[0][i] for i in range(3)], [p[2][i] - p[0][i] for i in range(3)]
    return u[0] * v[1] - u[1] * v[0] > 0


def fenster(B, a, b, u, z, w, h, laden='gruen', auf=True, stein=None, gitter=False):
    """Fenster vor glatter Wand a -> b: Scheibe, Sturz und Bank, zwei Klappläden (auf: seitlich, sonst geschlossen oder halb hochgestellt)"""
    N, st = B.N, B.st
    P = B.lage(a, b)
    if st == 2:
        N.flaeche([P(u - w / 2, z, .03), P(u + w / 2, z, .03), P(u + w / 2, z + h, .03), P(u - w / 2, z + h, .03)], 'glas')
        return
    zu = laden and not auf
    N.flaeche([P(u - w / 2, z, .02), P(u + w / 2, z, .02), P(u + w / 2, z + h, .02), P(u - w / 2, z + h, .02)], laden if zu else 'glas')
    if st == 1:
        if laden and auf:
            for e in (-1, 1):
                x = u + e * (w * .75 + .03)
                N.flaeche([P(x - w / 4, z, .05), P(x + w / 4, z, .05), P(x + w / 4, z + h, .05), P(x - w / 4, z + h, .05)], laden)
        return
    r = stein or 'putzgrau'
    B.kasten(a, b, u - w / 2 - .12, u + w / 2 + .12, z - .10, z, 0, .13, r)
    B.kasten(a, b, u - w / 2 - .10, u + w / 2 + .10, z + h, z + h + .10, 0, .07, r, ohne='u')
    for e in (-1, 1):
        x = u + e * (w / 2 + .05)
        B.kasten(a, b, x - .05, x + .05, z, z + h, 0, .07, r, ohne='uo')
    if gitter:  # Eisenstäbe
        for i in range(1, 5):
            x = u - w / 2 + w * i / 5
            B.kasten(a, b, x - .014, x + .014, z, z + h, .10, .125, 'dunkel', ohne='uolr')
        for i in range(1, 5):
            B.kasten(a, b, u - w / 2, u + w / 2, z + h * i / 5 - .014, z + h * i / 5 + .014, .10, .13, 'dunkel', ohne='lr')
    elif not zu:
        B.kasten(a, b, u - .03, u + .03, z, z + h, .02, .05, 'weiss', ohne='uo')
        B.kasten(a, b, u - w / 2, u + w / 2, z + h * .55, z + h * .55 + .05, .02, .05, 'weiss', ohne='lr')
    if laden and auf:
        for e in (-1, 1):
            x = u + e * (w * .75 + .12)
            B.kasten(a, b, x - w / 4, x + w / 4, z + .02, z + h - .02, .03, .08, laden, ohne='u')
            for j in range(1, 4):  # Lamellen
                zz = z + h * j / 4
                B.kasten(a, b, x - w / 4 + .05, x + w / 4 - .05, zz - .03, zz + .03, .08, .10, laden, ohne='ulr')


def strebe(B, x0, z0, x1, z1, y, d=.11, mat='holz'):
    """Schräge Holzstrebe in der Ebene quer zur Brücke"""
    N = B.N
    l = math.hypot(x1 - x0, z1 - z0)
    nx, nz = -(z1 - z0) / l * d, (x1 - x0) / l * d
    A, C = (x0 - nx, z0 - nz), (x0 + nx, z0 + nz)
    E, F = (x1 + nx, z1 + nz), (x1 - nx, z1 - nz)
    for e in (-1, 1):
        zeig(N, [(q[0], y + e * d, q[1]) for q in (A, C, E, F)], (0, e, 0), mat)
    for (p, q), f in (((A, F), -1), ((C, E), 1)):
        zeig(N, [(p[0], y - d, p[1]), (p[0], y + d, p[1]), (q[0], y + d, q[1]), (q[0], y - d, q[1])], (f * nx, 0, f * nz), mat)


# ---------------------------------------------------------------- Hinterhäuser über dem Fluss
def haus(B, s, y0, y1, aus, z1, mat, art='pult', stock=2, laden='gruen', n=None, zu=-.75, saat=0, frei=()):
    """Ein Haus der Flussseite. aus: Überstand über die Brückenmauer, z1: Traufe über der Gasse, art: pult (Traufe zum Fluss), giebel (Giebel zum Fluss), flach (Dachterrasse)"""
    N, st = B.N, B.st
    ym = (y0 + y1) / 2
    d, xi = D(ym), XI[s]
    xr = (max if s > 0 else min)(KANTE(s, y0), KANTE(s, y1), KANTE(s, ym)) + s * aus
    u, o, L = d + zu, d + z1, y1 - y0
    a, b = laengs(xr, y0, y1, s)
    P = B.lage(a, b)
    tief = abs(xr - xi)
    gh = L * .22 if art == 'giebel' else 0
    pl = B.M.plan((s, 0, 0))
    N.flaeche([P(0, u), P(L, u), P(L, o)] + ([P(L / 2, o + gh)] if gh else []) + [P(0, o)], mat, plan=pl)
    ho = tief * .30 if art == 'pult' else 0
    for y, f in ((y0, -1), (y1, 1)):
        q = [(xi, y, u), (xr, y, u), (xr, y, o), (xi, y, o + ho)]
        m = 'stein' if frei and (f < 0) == (frei[0] < 0) else mat
        zeig(N, q, (0, f, 0), m, plan=B.M.plan((0, f, 0)))
    zeig(N, [(xi, y0, u), (xi, y1, u), (xr, y1, u), (xr, y0, u)], (0, 0, -1), 'holz')
    if s < 0:  # Wand über den Ladendächern zur Gasse
        zeig(N, [(xi, y0, d + 3.6), (xi, y1, d + 3.6), (xi, y1, o + ho), (xi, y0, o + ho)], (1, 0, 0), ('ocker', 'stein', 'ocker', 'gelb')[saat % 4], plan=B.M.plan((1, 0, 0)))
        if z1 > 5.2 and st < 2:
            wa, wb = laengs(xi, y0, y1, 1)
            for k in range(1 if L < 4.5 else 2):
                uu = L / 2 if L < 4.5 else L * (.28 + .44 * k)
                if uu + .9 < L:
                    fenster(B, wa, wb, uu, d + 5.0, .75, min(1.1, z1 - 4.9 + ho - .3), 'dunkelgruen' if saat % 2 else 'braun', saat % 3 > 0)
    ue = .34 if st < 2 else .15
    if art == 'pult':
        k = .30
        dach(B, [(xr + s * ue, y0 - .08, o - ue * k + .06), (xr + s * ue, y1 + .08, o - ue * k + .06), (xi - (s < 0) * -.35 * 1, y1 + .08, o + ho + .06), (xi - (s < 0) * -.35 * 1, y0 - .08, o + ho + .06)], (s, 0))
        if s < 0 and st < 2:  # Dachkante zur Gasse, 35 cm Überstand
            zeig(N, [(xi + .35, y0 - .08, o + ho - .10), (xi + .35, y1 + .08, o + ho - .10), (xi + .35, y1 + .08, o + ho + .06), (xi + .35, y0 - .08, o + ho + .06)], (1, 0, 0), 'braun')
            zeig(N, [(xi + .35, y0 - .08, o + ho - .10), (xi + .35, y1 + .08, o + ho - .10), (xi, y1 + .08, o + ho - .10), (xi, y0 - .08, o + ho - .10)], (0, 0, -1), 'holz')
        if st == 0:
            zeig(N, [(xr + s * ue, y0 - .08, o - ue * k - .08), (xr + s * ue, y1 + .08, o - ue * k - .08), (xr, y1 + .08, o - .06), (xr, y0 - .08, o - .06)], (0, 0, -1), 'holz')
            for y, f in ((y0 - .08, -1), (y1 + .08, 1)):
                zeig(N, [(xr + s * ue, y, o - ue * k - .08), (xi, y, o + ho - .08), (xi, y, o + ho + .06), (xr + s * ue, y, o - ue * k + .06)], (0, f, 0), 'braun')
    elif art == 'giebel':
        for f, yy in ((-1, y0), (1, y1)):
            e = yy + f * .25
            ze = o - .25 * .44 + .06
            g = [(xr + s * ue, e, ze), (xi, e, ze), (xi, ym, o + gh + .06), (xr + s * ue, ym, o + gh + .06)]
            dach(B, g, (0, f))
            if st < 2:
                zeig(N, [(xr + s * ue, e, ze - .16), (xr + s * ue, ym, o + gh - .10), (xr + s * ue, ym, o + gh + .06), (xr + s * ue, e, ze)], (s, 0, 0), 'braun')
                zeig(N, [(xr + s * ue, e, ze - .16), (xr + s * ue, ym, o + gh - .10), (xr, ym, o + gh - .10), (xr, e, ze - .16)], (0, 0, -1), 'holz')
        if s < 0:
            zeig(N, [(xi, y0, o), (xi, y1, o), (xi, ym, o + gh)], (1, 0, 0), 'ocker')
    else:  # Dachterrasse mit Brüstung und Kübeln
        zeig(N, [(xi, y0, o - .02), (xi, y1, o - .02), (xr, y1, o - .02), (xr, y0, o - .02)], (0, 0, 1), 'ziegel')
        if st == 0:
            for i in range(max(2, round(L / .5)) + 1):
                B.kasten(a, b, L * i / max(2, round(L / .5)) - .015, L * i / max(2, round(L / .5)) + .015, o, o + .95, -.10, -.07, 'dunkel', ohne='uo')
            B.kasten(a, b, 0, L, o + .92, o + .98, -.11, -.06, 'dunkel')
            for i in range(3):
                x = L * (.2 + .3 * i)
                px, py, _ = P(x, 0, -.45)
                N.quader(px - .18, py - .3, o, px + .18, py + .3, o + .32, 'ziegelton', ohne='u')
                N.dreh([(.05, o + .3), (.34, o + .5), (.26, o + .82), (0, o + .95)], 'laub', n=6, mitte=(px, py), zu=False)
    n = n or max(1, round(L / 2.1))
    hs = (z1 - .1) / stock if stock > 1 else z1
    for e in range(stock):
        for i in range(n):
            uu = L * (i + .5) / n
            w = min(.95, L / n * .42)
            z = d + .15 + e * hs + (.35 if e else .45)
            h = min(1.3, hs - .95)
            t = (saat * 7 + i * 3 + e * 5) % 9
            if art == 'flach' and z + h > o - .15:
                continue
            fenster(B, a, b, uu, z, w, h, laden, t != 4)
            if st == 0 and t in (1, 6):  # helles Rollo, schräg ausgestellt
                q = [P(uu - w / 2, z + h, .04), P(uu + w / 2, z + h, .04), P(uu + w / 2, z + h * .35, .55), P(uu - w / 2, z + h * .35, .55)]
                N.flaeche([q[3], q[2], q[1], q[0]], 'weiss')
                N.flaeche(q, 'weiss')
    if st == 0:  # Bodenbalken über den Streben
        B.kasten(a, b, 0, L, u - .02, u + .22, 0, .06, 'putzgrau')
    m = max(1, round(L / (1.35 if st == 0 else 3.2)))
    for i in range(m if st < 2 else 0):
        y = y0 + L * (i + .5) / m
        x = KANTE(s, y)
        strebe(B, x - s * .05, min(u - .45, max([u - 1.75] + [intrados(g, y) + .3 for g in BOGEN if g[0] < y < g[1]])), xr - s * .25, u - .16, y, .10 if st == 0 else .13)
        if st == 0:
            N.quader(min(x, xr) - .02, y - .11, u - .24, max(x, xr) + .02, y + .11, u, 'holz', ohne='o')


# ---------------------------------------------------------------- Läden an der Gasse
def bild(B, q, name, vorn):
    f = FI[name]
    a, b, c = q[0], q[1], q[2]
    zeig(B.N, q, vorn, 'laden', uv=[f(0, 0), f(1, 0), f(1, 1), f(0, 1)])


def laden(B, s, y0, y1, nr):
    """Ein Laden (Madiella): Truhe aus Holz, Auslage oder geschlossene Bretterläden, Schild, Sonnensegel unter der Traufe"""
    N, st = B.N, B.st
    f = -s  # Richtung zur Gasse
    xf = XF[s]
    a, b = laengs(xf, y0, y1, f)
    P, L, d = B.lage(a, b), y1 - y0, D((y0 + y1) / 2)
    art = ('schau', 'schau', 'tor', 'schau', 'tuer', 'schau', 'tor')[nr % 7]
    flach = lambda u0, u1, z0, z1, v, mat, v2=None: N.flaeche([P(u0, d + z0, v), P(u1, d + z0, v), P(u1, d + z1, v if v2 is None else v2), P(u0, d + z1, v if v2 is None else v2)], mat)

    def tafel(u0, u1, z0, z1, v, name, v2=None):
        g = FI[name]
        v2 = v if v2 is None else v2
        N.flaeche([P(u0, d + z0, v), P(u1, d + z0, v), P(u1, d + z1, v2), P(u0, d + z1, v2)], 'laden', uv=[g(0, 0), g(1, 0), g(1, 1), g(0, 1)])
    k = lambda u0, u1, z0, z1, v0, v1, mat, **o: B.kasten(a, b, u0, u1, d + z0, d + z1, v0, v1, mat, **o)
    p = .16
    flach(0, L, -.6, 3.5, 0, 'holz')
    if art == 'tor':
        tafel(p, L - p, .06, 2.32, .16 if st == 0 else .03, 'tor%d' % (nr * 3 % 4))
    elif art == 'tuer':
        tafel(p, L * .52, .92, 2.3, .06, 'schau%d' % (nr % 6))
        tafel(L * .60, L - p, .05, 2.3, .06, 'tor%d' % (nr % 4))
    else:
        tafel(p, L - p, .92, 2.3, .06, 'schau%d' % ((nr * 5 + (s > 0) * 2) % 6))
    tafel(p, L - p, 2.36, 2.74, .24 if st == 0 else .05, 'schild%d' % ((nr * 5 + (s > 0)) % 6))
    if st == 1:
        if art == 'schau':
            k(0, L, -.3, .86, 0, .42, 'holz', ohne='u')
        if nr % 3 != 2:
            tafel(.12, L - .12, 2.42, 3.05, 1.0, 'tuch%d' % (nr % 3), .86)
        return
    for u in (0, L - p):  # Pfosten zwischen den Läden
        k(u, u + p, -.4, 2.9, 0, .22, 'braun', ohne='u')
    k(0, L, 2.3, 2.36, 0, .32, 'braun')
    k(p, L - p, 2.36, 2.74, .02, .235, 'braun', ohne='ou')
    k(0, L, 2.74, 2.82, 0, .30, 'braun')
    if art == 'tor':  # geschlossene Läden stehen als Kasten vor
        k(p, L - p, .06, 2.32, 0, .155, 'braun', ohne='ou')
        k(p, L - p, -.4, .06, 0, .20, 'stein', ohne='u')
        tr = False
    else:
        u1 = L * .54 if art == 'tuer' else L - p
        k(p, u1, -.4, .82, 0, .48, 'holz', ohne='u')  # Truhe
        k(p - .05, u1 + .05, .82, .90, 0, .56, 'braun')
        k(p - .02, u1 + .02, -.4, .12, .48, .52, 'braun', ohne='u')
        for i in range(4):  # Felder der Truhe
            u = p + .06 + (u1 - p - .12) * i / 3
            k(u - .05, u + .05, .12, .82, .48, .51, 'braun', ohne='uo')
        fn = 2 if art == 'tuer' else 3
        for i in range(fn + 1):  # Rahmen der Auslage
            u = p + (u1 - p) * i / fn
            k(u - .035, u + .035, .90, 2.3, .06, .13, 'braun', ohne='uo')
        k(p, u1, .90, .97, .06, .14, 'messing', ohne='lru')
        k(p, u1, 2.22, 2.3, .06, .14, 'braun', ohne='lro')
        if art == 'tuer':
            k(L * .54, L * .60, -.4, 2.3, 0, .16, 'braun', ohne='uo')
            k(L * .60, L - p, -.4, .05, 0, .30, 'stein', ohne='u')
        tr = nr % 3 == 0
        if tr:  # Klappladen, hochgestellt unter der Traufe
            for w in (0, 1):
                q = [P(p, d + 2.86 + .04 * w, .1), P(u1, d + 2.86 + .04 * w, .1), P(u1, d + 3.02 + .04 * w, .80), P(p, d + 3.02 + .04 * w, .80)]
                zeig(N, q, (0, 0, 1 if w else -1), 'holz')
            for u in (p + .1, u1 - .1):
                k(u - .012, u + .012, 2.3, 2.95, .60, .625, 'dunkel', ohne='uo')
    if nr % 3 != 2 and not tr:  # Sonnensegel, hängt an der Traufe
        n = 'tuch%d' % (nr // 2 % 3)
        g = FI[n]
        q = [P(.12, d + 2.30, 1.06), P(L - .12, d + 2.30, 1.06), P(L - .12, d + 2.98, .84), P(.12, d + 2.98, .84)]
        uv = [g(0, 0), g(1, 0), g(1, 1), g(0, 1)]
        N.flaeche(q, 'laden', uv=uv)
        N.flaeche(q[::-1], 'laden', uv=[g(.02, .02)] * 4)
        for u in (.14, L - .14):
            k(u - .012, u + .012, 2.30, 2.324, .1, 1.05, 'dunkel', ohne='lr')
    for i in range(4):  # Sparren unter dem Vordach
        u = L * (i + .5) / 4
        q = [P(u - .06, d + 3.42, 0), P(u + .06, d + 3.42, 0), P(u + .06, d + 2.98, .98), P(u - .06, d + 2.98, .98)]
        zeig(N, q, (0, 0, -1), 'holz')
        for e in (-.06, .06):
            zeig(N, [P(u + e, d + 3.42, 0), P(u + e, d + 2.98, .98), P(u + e, d + 3.12, .98), P(u + e, d + 3.56, 0)], tuple(P(u + e, 0, 0)[i] - P(u, 0, 0)[i] for i in range(3)), 'holz')


def ladenreihe(B, s, y0, y1, saat):
    """Ladenreihe mit durchlaufendem Vordach auf der Seite s"""
    N, st = B.N, B.st
    f = -s
    xf, xt = XF[s], XF[s] + f * 1.0  # Front und Traufe
    xo, zo = (KW, 4.75) if s > 0 else (XI[-1], 4.05)
    n = max(1, round((y1 - y0) / 2.75))
    k = (y1 - y0) / n
    if st < 2:
        for i in range(n):
            laden(B, s, y0 + k * i, y0 + k * (i + 1), i + saat)
    else:
        zeig(N, [(xf, y0, D(y0) - .4), (xf, y1, D(y1) - .4), (xf, y1, D(y1) + 3.4), (xf, y0, D(y0) + 3.4)], (f, 0, 0), 'holz')
    m = max(1, round((y1 - y0) / (8 if st == 0 else 16))) if st < 2 else 1
    for i in range(m):
        a, b = y0 + (y1 - y0) * i / m, y0 + (y1 - y0) * (i + 1) / m
        za, zb = D(a), D(b)
        dach(B, [(xt, a, za + 3.10), (xt, b, zb + 3.10), (xo, b, zb + zo), (xo, a, za + zo)], (f, 0))
        if st < 2:
            zeig(N, [(xt, a, za + 2.98), (xt, b, zb + 2.98), (xf, b, zb + 3.42), (xf, a, za + 3.42)], (0, 0, -1), 'holz')
        if st == 0:  # Dachrinne
            r = [(xt + f * o, h) for o, h in ((-.02, 3.02), (.06, 2.95), (.16, 2.95), (.21, 3.05), (.19, 3.05), (.06, 3.0))]
            for (p, q), nr in zip(zip(r, r[1:]), ((-f, 0, -1), (0, 0, -1), (f, 0, -.5), (0, 0, 1), (0, 0, 1))):
                zeig(N, [(p[0], a, za + p[1]), (p[0], b, zb + p[1]), (q[0], b, zb + q[1]), (q[0], a, za + q[1])], nr, 'rinne')
    for y, e in ((y0, -1), (y1, 1)):  # Stirnseite der Ladenzeile
        d = D(y)
        zeig(N, [(xf, y, d - .6), (xo, y, d - .6), (xo, y, d + zo - .05), (xf, y, d + 3.45)], (0, e, 0), 'stein')
        if st < 2:
            zeig(N, [(xf, y, d + 3.42), (xt, y, d + 2.98), (xt, y, d + 3.10), (xf, y, d + 3.55)], (0, e, 0), 'braun')


# ---------------------------------------------------------------- Korridor
def korridor(B):
    N, st, M = B.N, B.st, B.M
    ya, yb = -48., 53.6
    fz = [(-44 + 5.75 * i, 13.3) for i in range(17)]
    fz = [(y, z) for y, z in fz if ya + 1 < y < yb - 1 and not T0 - 2.2 < y < T1 + 2.2]
    mitte = [T0 + (T1 - T0) * (i + .5) / 3 for i in range(3)]
    bw = 5.0
    for s, x, mat in ((1, KO, 'creme'), (-1, KW, 'ocker')):
        pl = M.plan((s, 0, 0))
        for a, b in ((ya, T0), (T1, yb)):
            z0 = lambda y: D(y) + (-.5 if s > 0 else 4.3)
            m = (4, 2, 1)[st]
            for i in range(m):  # hohe Wandstücke, damit der Atlas sie nicht staucht
                u, v = a + (b - a) * i / m, a + (b - a) * (i + 1) / m
                zeig(N, [(x, u, z0(u)), (x, v, z0(v)), (x, v, KZ), (x, u, KZ)], (s, 0, 0), mat, plan=pl)
        a, b = laengs(x, T0, T1, s)
        P = B.lage(a, b)
        L = T1 - T0
        us = [(y - T0) if s > 0 else (T1 - y) for y in mitte]
        z0 = 5.75
        N.wand(a, b, z0, KZ, mat, [dict(u=u, z=z0, b=bw, h=3.35, bogen='rund', fuell=None, tief=.8 if st < 2 else .02, fein=(9, 5, 3)[st]) for u in us], plan=pl)
        if st < 2:
            N.wand(P(L, 0, -.8)[:2], P(0, 0, -.8)[:2], z0, 12.7, mat, [dict(u=u, z=z0, b=bw, h=3.35, bogen='rund', fuell=None, tief=.01, fein=(9, 5)[st]) for u in us])
            g = [0.] + [q for u in sorted(us) for q in (u - bw / 2, u + bw / 2)] + [L]
            for p, q in zip(g[::2], g[1::2]):  # Pfeiler unten aus Stein, mit Kämpferplatte
                p, q = max(p, 0.), min(q, L)
                w = .07
                B.kasten(a, b, p - w * (p > .01), q + w * (q < L - .01), z0, z0 + 3.05, -.87, w, 'stein', ohne='uo')
                B.kasten(a, b, p - .16 * (p > .01), q + .16 * (q < L - .01), z0 + 3.05, z0 + 3.35, -.96, .16, 'ring')
                P2 = B.lage((P(q, 0, -.87)[0], P(q, 0, -.87)[1]), (P(p, 0, -.87)[0], P(p, 0, -.87)[1]))
                N.flaeche([P2(0, z0), P2(q - p, z0), P2(q - p, z0 + 3.05), P2(0, z0 + 3.05)], 'stein')
        if s > 0:
            for u in us:
                fenster(B, a, b, u, 13.3, 1.05, 1.25, None, stein='grau', gitter=True)
        else:  # die drei breiten Fenster von 1939
            for u in us:
                if st == 2:
                    fenster(B, a, b, u, 13.1, 4.2, 2.2)
                    continue
                N.flaeche([P(u - 2.1, 13.1, .02), P(u + 2.1, 13.1, .02), P(u + 2.1, 15.35, .02), P(u - 2.1, 15.35, .02)], 'glas')
                for i in range(5):
                    x = u - 2.1 + 1.05 * i
                    B.kasten(a, b, x - .08, x + .08, 13.1, 15.35, 0, .12, 'braun', ohne='uo')
                for z in (13.02, 14.55, 15.35):
                    B.kasten(a, b, u - 2.2, u + 2.2, z, z + .1, 0, .13, 'braun')
    # Decke und Enden der Bogenhalle
    zeig(N, [(KW + .8, T0, 12.3), (KO - .8, T0, 12.3), (KO - .8, T1, 12.3), (KW + .8, T1, 12.3)], (0, 0, -1), 'ocker')
    for y, e in ((T0, 1), (T1, -1)):
        zeig(N, [(KW, y, 6), (KO, y, 6), (KO, y, 12.7), (KW, y, 12.7)], (0, e, 0), 'stein')
    for y, z in fz:  # Fenster zum Fluss mit Steinrahmen und Gitter, Bullaugen zur Gasse
        a, b = laengs(KO, y - 2, y + 2, 1)
        fenster(B, a, b, 2., z, 1.05, 1.25, None, stein='grau', gitter=True)
        if st < 2:
            a, b = laengs(KW, y - 2, y + 2, -1)
            P = B.lage(a, b)
            n = (14, 8)[st]
            for r, v, mat in ((.62, .03, 'grau'), (.31, .05, 'glas')):
                N.flaeche([P(2 + r * math.cos(2 * math.pi * i / n), z + .9 + r * math.sin(2 * math.pi * i / n) * 1.15, v) for i in range(n)], mat)
            if st == 0:  # kleiner Eisenkorb
                for e in (-.18, 0, .18):
                    B.kasten(a, b, 2 + e - .012, 2 + e + .012, z + .55, z + 1.25, .28, .30, 'dunkel', ohne='uo')
                for e in (.6, .9, 1.2):
                    B.kasten(a, b, 1.76, 2.24, z + e - .012, z + e + .012, .05, .31, 'dunkel')
    if st < 2:  # Steinband über den Ladendächern, darin kleine Luken
        for y0, y1 in ((ya, T0), (T1, yb)):
            m = 4 if st == 0 else 2
            for i in range(m):
                a0, a1 = y0 + (y1 - y0) * i / m, y0 + (y1 - y0) * (i + 1) / m
                zeig(N, [(KW - .10, a0, D(a0) + 4.6), (KW - .10, a1, D(a1) + 4.6), (KW - .10, a1, D(a1) + 6.0), (KW - .10, a0, D(a0) + 6.0)], (-1, 0, 0), 'stein')
                zeig(N, [(KW - .10, a0, D(a0) + 6.0), (KW - .10, a1, D(a1) + 6.0), (KW, a1, D(a1) + 6.06), (KW, a0, D(a0) + 6.06)], (0, 0, 1), 'stein')
        if st == 0:
            for y, _ in fz:
                a, b = laengs(KW - .10, y + .8, y + 4.8, -1)
                if y + 4.8 < yb and not T0 - 5 < y < T1:
                    fenster(B, a, b, 2., D(y) + 5.0, .42, .62, None, stein='ring')
    # Dach
    ue, h = .75, 1.15
    xm = (KW + KO) / 2
    m = (6, 2, 1)[st]
    for s, x in ((1, KO), (-1, KW)):
        for i in range(m):
            u, v = ya + (yb - ya) * i / m, ya + (yb - ya) * (i + 1) / m
            dach(B, [(x + s * ue, u, KZ + .05), (x + s * ue, v, KZ + .05), (xm, v, KZ + h + .25), (xm, u, KZ + h + .25)], (s, 0), ziegel=False)
            if st < 2:
                zeig(N, [(x + s * ue, u, KZ - .10), (x + s * ue, v, KZ - .10), (x, v, KZ + .02), (x, u, KZ + .02)], (0, 0, -1), 'holz')
        if st == 0:  # profiliertes Traufgesims
            a, b = laengs(x, ya, yb, s)
            B.kasten(a, b, 0, yb - ya, KZ - .42, KZ - .22, 0, .14, 'braun')
            B.kasten(a, b, 0, yb - ya, KZ - .22, KZ + .02, 0, .30, 'braun')
            for y in (ya + .4, T0 - .15, T1 + .15, yb - .4):  # Fallrohre
                u = y - ya if s > 0 else yb - y
                B.kasten(a, b, u - .06, u + .06, KZ - 6.6, KZ - .1, .02, .14, 'rinne', ohne='uo')
    for y, e in ((ya, -1), (yb, 1)):
        zeig(N, [(KW, y, UNTEN if e > 0 else KZ - 7.6), (KO, y, UNTEN if e > 0 else KZ - 7.6), (KO, y, KZ), (xm, y, KZ + h), (KW, y, KZ)], (0, e, 0), 'creme')
    if st < 2:
        N.quader(xm - .16, ya, KZ + h + .16, xm + .16, yb, KZ + h + .34, 'ziegel', ohne='u')


# ---------------------------------------------------------------- Cellini
def cellini(B, kopf):
    N, st = B.N, B.st
    x, y, d = -9.6, 3.3, D(3.3)
    if st == 2:
        N.quader(x - .6, y - .6, d - .3, x + .6, y + .6, d + 3.4, 'grau', ohne='u')
        return
    for r, z0, z1 in ((1.55, -.4, .18), (1.2, .18, .36)):
        N.dreh([(r, d + z0), (r, d + z1), (0, d + z1)], 'ring', n=8, mitte=(x, y), zu=False)
    n = 12 if st == 0 else 6
    N.dreh([(.95, d + .36), (.98, d + .5), (.80, d + .62), (.84, d + .95), (1.02, d + 1.05), (1.0, d + 1.14), (.55, d + 1.18)], 'weiss', n=n, mitte=(x, y), zu=False)
    N.dreh([(.50, d + 1.1), (.46, d + 1.3), (.40, d + 1.5), (.40, d + 2.15), (.54, d + 2.3), (.56, d + 2.42), (0, d + 2.44)], 'weiss', n=n, mitte=(x, y), zu=False)
    N.dreh([(.20, d + 2.42), (.17, d + 2.62), (.34, d + 2.80), (.40, d + 3.05), (.33, d + 3.24), (.14, d + 3.33), (.12, d + 3.45)], 'bronze', n=n, mitte=(x, y), sx=.72, sy=1.15, zu=False)
    if kopf is not None:
        B.standbild(kopf, x, y, d + 3.30, .62, dreh=90, mat='bronze')
    else:
        N.dreh([(.08, d + 3.35), (.17, d + 3.55), (.18, d + 3.75), (0, d + 3.95)], 'bronze', n=8, mitte=(x, y), zu=False)
    if st == 0:  # Eisengitter ringsum
        r = 2.05
        for i in range(8):
            p, q = [(x + r * math.cos(math.pi * (k + .5) / 4), y + r * math.sin(math.pi * (k + .5) / 4)) for k in (i, i + 1)]
            L = math.dist(p, q)
            for z in (.18, 1.0):
                for a, b in ((p, q), (q, p)):
                    B.kasten(a, b, 0, L, d + z, d + z + .04, -.02, .02, 'dunkel', ohne='lr')
            for j in range(9):
                u = L * j / 9
                P = B.lage(p, q)
                px, py, _ = P(u, 0)
                w = .03 if j == 0 else .011
                N.quader(px - w, py - w, d - .2, px + w, py + w, d + (1.15 if j == 0 else 1.0), 'dunkel', ohne='uo')


# Häuser am Fluss: y0, y1, Überstand, Traufe über der Gasse, Putz, Dach, Stockwerke, Läden
OST = [(13.3, 16.6, .9, 5.3, 'gelb', 'flach', 2, 'braun'), (16.6, 19.9, 1.5, 5.6, 'terra', 'pult', 2, 'grau'), (19.9, 23.2, 1.0, 5.7, 'terra', 'pult', 2, 'grau'), (23.2, 27.2, 1.4, 5.9, 'gelb', 'pult', 2, 'dunkelgruen'), (27.2, 30.8, 1.1, 5.2, 'ocker', 'pult', 2, 'dunkelgruen'),
       (30.8, 35.4, 1.5, 5.4, 'gelb', 'pult', 2, 'braun'), (35.4, 39.0, 1.0, 5.0, 'putzgrau', 'pult', 2, 'dunkelgruen'), (39.0, 43.2, 1.4, 5.3, 'creme', 'pult', 2, 'braun'), (43.2, 47.8, 1.1, 5.0, 'gelb', 'pult', 2, 'dunkelgruen'), (47.8, 53.6, .5, 6.0, 'ocker', 'pult', 2, 'braun'),
       (-9.9, -6.8, 1.2, 5.7, 'putzgrau', 'pult', 2, 'braun'), (-12.4, -9.9, .8, 4.8, 'putzgrau', 'pult', 2, 'braun'), (-17.3, -12.4, 1.9, 5.0, 'gelb', 'giebel', 2, 'dunkelgruen'), (-20.0, -17.3, 1.0, 6.0, 'terra', 'pult', 2, 'braun'), (-23.6, -20.0, 1.4, 4.9, 'putzgrau', 'flach', 2, 'grau'),
       (-27.2, -23.6, 1.0, 5.6, 'putzgrau', 'pult', 2, 'dunkelgruen'), (-30.6, -27.2, 1.4, 4.0, 'putzgrau', 'pult', 1, 'dunkelgruen'), (-33.6, -30.6, 1.0, 3.9, 'terra', 'pult', 1, 'braun'), (-39.0, -33.6, 1.4, 4.1, 'putzgrau', 'pult', 1, 'grau'), (-43.6, -39.0, 1.2, 4.1, 'gelb', 'pult', 1, 'dunkelgruen')]
WEST = [(T1, 17.0, .9, 6.3, 'creme', 'pult', 2, 'braun'), (17.0, 22.0, 2.2, 7.4, 'gelb', 'flach', 3, 'braun'), (22.0, 26.4, 1.2, 5.7, 'putzgrau', 'pult', 2, 'dunkelgruen'), (26.4, 30.6, 1.4, 5.4, 'putzgrau', 'flach', 2, 'dunkelgruen'), (30.6, 34.2, 1.0, 6.4, 'creme', 'pult', 2, 'braun'),
        (34.2, 38.6, 1.4, 5.6, 'gelb', 'pult', 2, 'dunkelgruen'), (38.6, 43.2, 1.1, 6.0, 'putzgrau', 'pult', 2, 'dunkelgruen'), (43.2, 48.0, 1.4, 5.6, 'creme', 'pult', 2, 'braun'), (48.0, 53.6, 5.4, 8.4, 'ocker', 'pult', 3, 'braun'),
        (-11.8, T0, .9, 6.8, 'putzgrau', 'flach', 2, 'braun'), (-17.0, -11.8, 1.9, 6.4, 'creme', 'giebel', 2, 'braun'), (-20.4, -17.0, 1.0, 5.3, 'putzgrau', 'pult', 2, 'dunkelgruen'), (-24.6, -20.4, 1.4, 5.7, 'creme', 'pult', 2, 'dunkelgruen'), (-28.4, -24.6, 1.0, 5.1, 'putzgrau', 'flach', 2, 'grau'),
        (-32.8, -28.4, 1.4, 5.5, 'gelb', 'pult', 2, 'dunkelgruen'), (-36.8, -32.8, 1.0, 5.2, 'putzgrau', 'pult', 2, 'braun'), (-41.0, -36.8, 1.4, 5.6, 'creme', 'pult', 2, 'dunkelgruen'), (-47.9, -41.0, 1.1, 5.0, 'gelb', 'pult', 2, 'braun')]


def vecchio_form(B, kopf):
    N, st = B.N, B.st
    unterbau(B)
    korridor(B)
    for s, l in ((1, OST), (-1, WEST)):
        for i, (y0, y1, aus, z1, mat, art, stock, lad) in enumerate(l):
            haus(B, s, y0, y1, aus, z1, mat, art, stock, lad, saat=i + (s > 0) * 3, frei=(1,) if y1 == T0 else (-1,) if y0 in (T1, 13.3) else ())
    for i, (s, y0, y1) in enumerate(((-1, T1, 52.8), (-1, -47.9, T0), (1, 13.3, 52.8), (1, -47.9, T0))):
        ladenreihe(B, s, y0, y1, i * 3)
    cellini(B, kopf)
    if st < 2:  # Tor in der Steinwand des Südhauses an der Terrasse
        a, b = (XI[-1], T0), (-13.4, T0)
        P = B.lage(b, a)
        d, n = D(T0), 6
        q = [(1.6, 0), (3.2, 0), (3.2, 2.0)] + [(2.4 + .8 * math.cos(math.pi * i / n), 2.0 + .8 * math.sin(math.pi * i / n)) for i in range(1, n)] + [(1.6, 2.0)]
        zeig(N, [P(u, d + z, -.03) for u, z in q], (0, 1, 0), 'braun')
        zeig(N, [P(u, d + z, .03) for u, z in q], (0, 1, 0), 'braun')


def vecchio(lib, aus):
    M = MalS('ponte-vecchio', lib, aus, name='Ponte Vecchio', atlas=(2048, 1024, 512), gross=2.2, orm=True)
    M.foto('stein', 'large_sandstone_blocks_01', 2.4, einfarbig=True, hell=.24, farbe=(1.14, 1., .76), schmutz=.62, var=.18, streifen=.5, patina=.25, kante=0, dreck=(.07, .058, .042))
    M.foto('ring', 'sandstone_blocks_08', 2.6, einfarbig=True, hell=.30, farbe=(1.10, 1., .80), schmutz=.55, var=.15, streifen=.3, kante=0, dreck=(.09, .075, .055))
    M.foto('creme', 'plastered_wall', 2.6, einfarbig=True, hell=.56, farbe=(1.10, 1., .76), schmutz=.42, var=.08, streifen=.5, kante=0, dreck=(.24, .19, .13))
    M.foto('ocker', 'plastered_wall', 2.6, einfarbig=True, hell=.42, farbe=(1.32, 1., .42), schmutz=.45, var=.10, streifen=.5, kante=0, dreck=(.18, .12, .05))
    M.foto('gelb', 'plastered_wall', 2.6, einfarbig=True, hell=.46, farbe=(1.30, 1., .36), schmutz=.45, var=.10, streifen=.55, kante=0, dreck=(.20, .14, .06))
    M.foto('terra', 'plastered_wall', 2.6, einfarbig=True, hell=.25, farbe=(1.95, .84, .46), schmutz=.45, var=.12, streifen=.5, kante=0, dreck=(.12, .06, .04))
    M.foto('putzgrau', 'plastered_wall', 2.6, einfarbig=True, hell=.42, farbe=(1.12, 1., .74), schmutz=.5, var=.10, streifen=.55, kante=0, dreck=(.16, .13, .09))
    M.foto('ziegel', 'clay_roof_tiles_02', 2.5, einfarbig=True, hell=.17, farbe=(1.60, .92, .62), schmutz=.5, var=.24, streifen=.2, patina=.3, kante=0, dreck=(.07, .06, .045))
    M.foto('holz', 'weathered_planks', 2., einfarbig=True, hell=.075, farbe=(1.35, .97, .70), schmutz=.4, var=.2, streifen=.3, kante=0)
    M.foto('laden', 'fi_laden', 8.6, schmutz=.12, var=.05, streifen=.05, kante=0, bild=True)
    for n, f, r in (('braun', (.060, .034, .020), .6), ('dunkel', (.020, .018, .016), .6), ('dunkelgruen', (.045, .085, .058), .6), ('gruen', (.045, .085, .058), .6), ('grau', (.24, .245, .235), .8), ('weiss', (.62, .60, .54), .7), ('rinne', (.075, .055, .042), .5),
                    ('ziegelton', (.32, .13, .07), .8), ('laub', (.055, .105, .030), .8), ('messing', (.42, .27, .10), .4)):
        M.farbton(n, f, rau=r, schmutz=.35, var=.18, streifen=.25, kante=0)
    M.farbton('bronze', (.050, .070, .058), rau=.5, schmutz=.4, var=.2, streifen=.3, kante=0)
    M.farbton('glas', (.030, .034, .040), rau=.15, schmutz=.2, var=.2, streifen=.1, kante=0, glanz=1.)
    for st in (0, 1, 2):
        B = Teile(M, 'vecchio%d' % st, st, saat=4)
        kopf = figur_scan(M, 'kopf_zeus', (900, 160)[st]) if st < 2 else None
        vecchio_form(B, kopf)
        M.stufe(st, B.N, kaefig=(.3, .5, 1.2)[st])
    W = welt(LAT, LON, NORD)
    rand = [(-19.6, 54.2), (-19.6, 47.6), (-16.6, 47.0), (-16.6, 14.), (-15, 2), (-17.6, -10.), (-17.4, -46.4), (12.4, -44.2), (12.8, 47.6), (10.4, 54.2)]
    M.fertig(LAT, LON, NORD, wikidata='Q179130', name_lokal='Ponte Vecchio', sicht=2500., hoehe=NULL, grund=[W(*p) for p in rand], enge=[{'a': [-2.4, -50], 'b': [-2.4, 53], 'frei': 2.9}],
             bahn=dict(linie=[[*W(-3.2, y), round(NULL + z - .11, 2)] for y, z in HOEHEN], breite=5., anlauf=30.))


ALLE = {'vecchio': vecchio}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
