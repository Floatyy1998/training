# Angkor Thom an der Strecke: Bayon (Gesichtertürme über gestaffelten Galerien), Südtor mit Damm, Naga-Geländer und den ziehenden Riesen, Baphuon (Stufenpyramide mit langem erhöhtem Zugang).
# Achsen: Nord nach +y, z oben, Meter. Umrisse aus der Karte (OpenStreetMap, ODbL), Höhen an Fotos gemessen. Kacheln angkor_* aus tex_angkor.py (eigenes Werk, CC0)
# Aufruf: blender -b --factory-startup -P mark_angkor.py -- <Texturensammlung> <Ausgabeordner> [bayon,suedtor,baphuon]
import functools, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mark import argumente  # noqa: E402
from mark_bayon import AUSSEN, HAUPT, INNEN, OBEN, RAND, gewoelbe, leib, pfeiler, sockel, zufall  # noqa: E402
from mark_teile_asien import MalA, arbeite, boden, kanten, quaderz, rahmen, welt  # noqa: E402
from tex_angkor import H as TH, W as TW, form  # noqa: E402

UNTEN = -1.6
@functools.lru_cache(None)
def F_(x, y):
    return float(form(np.array([[x]], float), np.array([[y]], float))[0, 0])


# ---------- Gesichterturm ----------
# halbe Breite über der Höhe (Kachelmeter, 8,4 hoch): Gesicht fast senkrecht, darüber vier Lotuskränze, jeder unten eingezogen und oben ausgestellt
PROFIL = [(0., .93), (.35, 1.0), (2.0, 1.03), (3.62, 1.02), (3.75, .90), (4.72, .97), (4.85, .77), (5.82, .84), (5.95, .60), (6.85, .67), (6.95, .43), (7.65, .46), (7.72, .29), (8.4, .22)]
X_ = ([0., .27, .62, 1.12, 1.55], [0., .55, 1.4], [0., 1.5], [0.])
Y_ = ([0., .35, .95, 1.2, 1.46, 2.06, 2.48, 2.98, 3.3, 3.6, 3.75, 4.72, 4.85, 5.82, 5.95, 6.85, 6.95, 7.65, 8.4], [0., .35, 1.46, 2.1, 2.95, 3.58, 3.75, 4.76, 4.86, 5.86, 5.96, 6.88, 8.4], [0., 1.46, 2.4, 3.6, 3.76, 5.3, 5.36, 6.9, 8.4], [0., 3.6, 8.4])


def breit(y):
    for (a, p), (b, q) in zip(PROFIL, PROFIL[1:]):
        if y <= b:
            return p + (q - p) * (y - a) / (b - a)
    return PROFIL[-1][1]


TIEFE = [.95]  # so weit tritt das Gesicht hervor; am Bayon mehr, weil man es dort nur von weitem sieht


def turm(N, x, y, z, w, h, fein, dreh=0., saat=0, stumpf=1., mat='gesicht'):
    """Gesichterturm: z Kinnhöhe, w halbe Breite, h Höhe bis zur Spitze. stumpf < 1: Spitze abgebrochen"""
    spalten, hoch = X_[fein], [q for q in Y_[fein] if q < stumpf * 8.4 - .2] + [stumpf * 8.4]
    q = [-t for t in spalten[:0:-1]] + spalten
    ecke = [(1.78, .955), (2.02, .90), (2.13, .775)] if fein == 0 else [(1.95, .92), (2.1, .765)] if fein == 1 else [(2.1, .765)]
    zug = [(-a, n, 0) for a, n in ecke[::-1]] + [(t, 1., 1) for t in q] + [(a, n, 0) for a, n in ecke]
    c, s = math.cos(dreh), math.sin(dreh)
    for k in range(4):
        nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
        R = []
        for i, t in enumerate(hoch):
            zeile, b0, wild = [], breit(t) * w, t > 3.7
            for j, (a, n, mit) in enumerate(zug):
                rand = j in (0, len(zug) - 1)
                sch = (k + (j > 0)) % 4 if rand else k
                nr = 90 if rand else j
                d = F_(a, t) * TIEFE[0] / TW if mit or not wild and abs(a) < 2. else 0.
                b = b0 * (1. + (zufall(saat, i, sch, 8) - .5) * (.17 if wild else .05)) if rand else b0
                r = 0. if rand else (zufall(saat, k, i, j) - .5) * (.13 if wild else .035)
                zz = z + (t + ((zufall(saat, i, nr, 30 + sch) - .5) * (.30 if t < hoch[-1] else .95) if wild else 0.)) * h / 8.4
                e, l = n * b + (d + r) * b0, a / TW * (b if rand else b0)
                if rand:
                    e, l = .775 * b, math.copysign(.775 * b, a)
                X, Y = nx * e - ny * l, ny * e + nx * l
                zeile.append(((x + X * c - Y * s, y + X * s + Y * c, zz), (.5 + a / 2 / TW, t / 8.4)))
            R.append(zeile)
        for u, o in zip(R, R[1:]):
            for j in range(len(zug) - 1):
                p = (u[j], u[j + 1], o[j + 1], o[j])
                N.flaeche([e[0] for e in p], mat, uv=[e[1] for e in p])
        o = R[-1]
        N.flaeche([e[0] for e in o] + [(x, y, z + stumpf * h + .15)], 'block')
        o = R[0]  # Unterseite der Ausladung
        N.flaeche([e[0] for e in o[::-1]] + [(x, y, z)], 'block')
    if stumpf == 1. and fein < 2:
        N.dreh([(w * .24, z + h - .25), (w * .27, z + h + .25), (w * .13, z + h + .5), (0., z + h + .9)], 'block', n=7, mitte=(x, y), zu=False)


def schaft(N, x, y, prof, st, saat=0, lappen=4, zahl=(44, 20, 12), schritt=(.95, 2.2, 7.)):
    """Verwitterter Turmschaft: Kranz aus Vorsprüngen und Kehlen, in Geschossen abgetreppt, jeder Block anders weit vorn. prof: (z, Halbmesser, Tiefe der Kehlen)"""
    n, ringe = zahl[st], []
    for (z, r, d), (z_, r_, d_) in zip(prof, prof[1:]):
        k = max(1, round((z_ - z) / schritt[st]))
        ringe += [(z + (z_ - z) * i / k, r + (r_ - r) * i / k, d + (d_ - d) * i / k) for i in range(k)]
    ringe.append(prof[-1])
    R = []
    for i, (z, r, tief) in enumerate(ringe):
        zeile = []
        for k in range(n):
            w = 2 * math.pi * k / n
            p = abs(math.sin(lappen * w))
            stufe = 0. if p > .72 else .42 if p > .38 else 1.
            e = r - tief * stufe + ((zufall(saat, i // 2, k // 2, 9) - .5) * .8 + (zufall(saat, i, k, 2) - .5) * .5) * min(1., r / 5.) * (.6 if st else 1.)
            zeile.append((x + e * math.cos(w), y + e * math.sin(w), z + (zufall(saat, i, k, 5) - .5) * (.5 if i < len(ringe) - 1 else 2.6)))
        R.append(zeile)
    for u, o in zip(R, R[1:]):
        for k in range(n):
            j = (k + 1) % n
            N.flaeche([u[k], u[j], o[j]], 'block')
            N.flaeche([u[k], o[j], o[k]], 'block')
    m = [sum(p[i] for p in R[-1]) / n for i in range(3)]
    for k in range(n):
        N.flaeche([R[-1][k], R[-1][(k + 1) % n], (m[0], m[1], m[2] - .4)], 'block')


def mittelturm(N, st):
    x, y = HAUPT
    schaft(N, x, y, [(9., 9.4, 1.6), (15.5, 9.3, 1.8), (16.2, 8.3, 1.7), (20.6, 8.2, 1.7), (21.4, 7.0, 1.6), (24.8, 6.6, 1.5), (25.3, 5.3, 1.3), (28.6, 5.2, 1.3), (29.0, 4.4, 1.1), (32.4, 4.3, 1.1), (32.8, 3.6, .9), (35.8, 3.5, .9), (36.1, 2.9, .7), (38.8, 2.8, .7), (39.1, 2.2, .5), (41.6, 2.0, .5), (42.6, 1.3, .3)], st, 60)
    for k in range(8):  # Kapellen mit Gesichtern rund um den Fuß
        w = math.pi / 4 * k
        g = k % 2 == 0
        turm(N, x + 7.6 * math.cos(w), y + 7.6 * math.sin(w), 17.2 if g else 15.8, 2.5 if g else 2.05, 8.6 if g else 7.2, (1, 3, 3)[st], dreh=0. if g else w - math.pi / 2, saat=60 + k, stumpf=1. if g else .9)


def truemmer(N, ring, zahl, saat, z=0.):
    """Verstürzte Blöcke am Fuß der Mauern: jeder schräg, zu einem Viertel in der Erde"""
    for i in range(zahl):
        a, b = kanten(ring)[int(zufall(saat, i, 1) * 4) % 4]
        F, L = rahmen(a, b)
        u, v = (zufall(saat, i, 2) - .5) * L, .6 + 3.4 * zufall(saat, i, 3) ** 2
        l, t, h = .45 + .6 * zufall(saat, i, 4), .35 + .3 * zufall(saat, i, 5), .32 + .22 * zufall(saat, i, 6)
        px, py = F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v
        N.quader(px - l, py - t, z - h * .4, px + l, py + t, z + h, 'block', 'u', dreh=360 * zufall(saat, i, 7))


def _bayon(M, st, teil='innen'):
    N = M.netz(teil + str(st))
    x0, y0, x1, y1 = AUSSEN
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if teil == 'innen':
        tuerme(N, st)
        mittelturm(N, st)
        return N
    _innen(N, st)
    tuerme(N, st, True)
    # Außengalerie: gestufter Sockel, Rückwand mit Reliefs, davor zwei lückenhafte Pfeilerreihen, das Dach ist eingestürzt
    au = [(x0 - 2.8, y0 - 2.8), (x1 + 2.8, y0 - 2.8), (x1 + 2.8, y1 + 2.8), (x0 - 2.8, y1 + 2.8)]
    sockel(N, au, UNTEN, 1.7, st, (4, 2, 1)[st], .6)
    N.flaeche([(*p, 1.7) for p in au], 'platten')
    tore = [(4.3, y0), (x1, 0.), (6.6, y1), (x0, -3.4)]
    for i, (a, b) in enumerate(kanten(ring)):
        F, L = rahmen(a, b)
        m = tore[i]
        u = (m[0] - F[0]) * -F[3] + (m[1] - F[1]) * F[2]
        for p, q in ((-L / 2, u - 6.), (u + 6., L / 2)):
            Q = (F[0] - F[3] * (p + q) / 2, F[1] + F[2] * (p + q) / 2, F[2], F[3])
            l = q - p
            stk = max(1, round(l / (6., 14., 99.)[st]))  # Mauerkrone ausgebrochen
            for k in range(stk):
                quaderz(N, Q, -l / 2 + l * k / stk, -l / 2 + l * (k + 1) / stk, -5.2, -4.5, 1.7, 4.4 + 1.5 * zufall(i, p > 0, k, 77), 'relief', 'u')
            pfeiler(N, Q, l, 0., 1.7, 3.1, st, saat=i * 10 + (p > 0), fehlt=.12)
            if st == 0:
                pfeiler(N, Q, l, -2.4, 1.7, 3.5, 1, saat=i * 10 + 5 + (p > 0), fehlt=.2)
        T = (F[0] - F[3] * u - F[2] * 2.4, F[1] + F[2] * u - F[3] * 2.4, F[2], F[3])  # Torbau mit eingestürztem Oberteil
        quaderz(N, T, -5.4, 5.4, -4., 1.4, 1.7, 5.6, 'block', 'u')
        quaderz(N, T, -3.6, 3.6, -5., 2.6, 1.7, 7.0, 'block', 'u')
        quaderz(N, T, -2.3, 2.3, -6., 4.4, 1.7, 7.6, 'block', 'u')
        quaderz(N, T, -2.4, .9, -3.6, 1.7, 7.0, 9.7, 'block', 'u')
        quaderz(N, T, .9, 2.0, -3.0, 1.2, 7.0, 8.6, 'block', 'u')
        for e in (-1, 1):
            quaderz(N, T, e * 1.7 - .35, e * 1.7 + .35, 4.4, 5.1, 1.7, 5.4, 'pfeiler', 'u')
        quaderz(N, T, -2.3, 2.3, 4.3, 5.2, 5.4, 6.1, 'block', '')
        quaderz(N, T, -1.15, 1.15, 4.4, 4.44, 1.8, 4.7, 'dunkel', 'huo')
        n = (6, 3, 2)[st]
        for k in range(n):  # Treppe
            quaderz(N, T, -2.2, 2.2, 4., 4.4 + 5. * (n - k) / n, UNTEN if k == 0 else 1.7 * k / n, 1.7 * (k + 1) / n, 'platten', 'uh')
    for x, y in ring:  # Eckbauten
        sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
        cx, cy = x - 2.2 * sx, y - 2.2 * sy
        N.quader(cx - 2.6, cy - 2.6, 1.7, cx + 2.6, cy + 2.6, 6.2, 'block', 'u')
        N.quader(cx - 2.9, cy - 2.9, 5.4, cx + 2.9, cy + 2.9, 5.9, 'block', '')
        N.quader(cx - 1.8, cy - 1.8, 6.2, cx + 1.5, cy + 1.8, 7.9, 'block', 'u')
    for bx0, by0, bx1, by1 in ((49.5, -44.1, 63.6, -35.), (45.2, 38., 60., 47.6)):  # die beiden Büchereien im Osten
        q = lambda e: [(bx0 + e, by0 + e), (bx1 - e, by0 + e), (bx1 - e, by1 - e), (bx0 + e, by1 - e)]
        sockel(N, q(1.), 1.7, 6.2, st, (3, 2, 1)[st], .45)
        N.flaeche([(*p, 6.2) for p in q(1.)], 'platten')
        N.quader(bx0 + 2.6, by0 + 2.2, 6.2, bx1 - 2.6, by1 - 2.2, 9.6, 'block', 'u')
        if st < 2:
            for e, f in ((bx0 + 1.6, by0 + 2.6), (bx0 + 1.6, by1 - 2.6), (bx1 - 1.6, by0 + 2.6), (bx1 - 1.6, by1 - 2.6)):
                N.quader(e - .28, f - .28, 6.2, e + .28, f + .28, 9.4, 'pfeiler', 'u')
            N.quader(bx0 + 1.2, by0 + 2.2, 9.4, bx0 + 2.7, by1 - 2.2, 9.95, 'block', '')
            N.quader(bx1 - 2.7, by0 + 2.2, 9.4, bx1 - 1.2, by1 - 2.2, 9.95, 'block', '')
    if st == 0:
        truemmer(N, [(p[0] + (2.2 if p[0] > 0 else -2.2), p[1] + (2.2 if p[1] > 0 else -2.2)) for p in au], 70, 5)
    return N


def tuerme(N, st, unten=False):
    for k, (x, y, w, z, h, s) in enumerate(OBEN):
        if unten:
            leib(N, x, y, 9.2, z + .3, w, st, k < 5)
        else:
            turm(N, x, y, z, w * 1.02, h * 1.12, st + 1 if st or k > 2 else 0, saat=k, stumpf=s)
    for k, (x, y) in enumerate(RAND):
        ecke, tor = k in (0, 4, 8, 12), k in (2, 6, 10, 14)
        w, z, h = (3.1, 11.6, 10.4) if tor else (2.75, 10.9, 9.3) if ecke else (2.5, 10.3, 8.3)
        if unten:
            leib(N, x, y, 4.4, z + .55, w, st, ecke or tor)
        else:
            turm(N, x, y, z + .5 * zufall(k, 3), w, h, (3 if k % 4 == 3 else 2) if st == 1 else st + 1 if st or k not in (6, 10, 14) else 0, saat=20 + k, stumpf=(1., .93, 1., .84, 1., .8, 1.)[k % 7])


def _innen(N, st):
    # innere Galerie auf hohem Sockel mit gerippten Dächern
    a0, b0, a1, b1 = INNEN
    ri = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    weit = lambda e: [(a0 - e, b0 - e), (a1 + e, b0 - e), (a1 + e, b1 + e), (a0 - e, b1 + e)]
    sockel(N, weit(4.4), 1.7, 4.4, st, (3, 2, 1)[st], .45)
    N.flaeche([(*p, 4.4) for p in weit(4.4)], 'platten')
    for i, (a, b) in enumerate(kanten(ri)):
        F, L = rahmen(a, b)
        pfeiler(N, F, L + 5.4, 3.5, 4.4, 2.6, st, abstand=(2.5, 3.4, 3.4)[st], saat=70 + i, fehlt=.04)
        quaderz(N, F, -L / 2 - 1.2, L / 2 + 1.2, -1.2, 1.2, 4.4, 8.6, 'relief', 'u')
        gewoelbe(N, F, L + 6.2, 1.0, 4.1, 7.5, 1.5, max(st, 1))
        gewoelbe(N, F, L + 2.4, -1.7, 1.7, 8.6, 2.1, st)
    sockel(N, [(-24., -28.5), (33., -28.5), (33., 20.5), (-24., 20.5)], 4.4, 9.2, st, (4, 2, 1)[st], .5)
    N.flaeche([(-24., -28.5, 9.2), (33., -28.5, 9.2), (33., 20.5, 9.2), (-24., 20.5, 9.2)], 'platten')
    return N


# ---------- Stoffe ----------
def flechten(M, stark=.6):
    """Große helle Flechtenflecken und dunkle Krusten über mehrere Meter: nur im Atlas, damit sich die Kachel nicht verrät"""
    def mehr(k, c):
        hell = k.spanne(k.plus(k.rauschen(.55, 5, .68, versatz=21.), k.mal(k.rauschen(2.6, 4, .6, versatz=23.), .30)), .60, .84, 0, stark, weich=True)
        dunkel = k.spanne(k.rauschen(.40, 5, .65, versatz=27.), .50, .74, 0, .62, weich=True)
        return k.mix(hell, k.mix(dunkel, c, (.085, .066, .046)), (.47, .44, .37))
    return mehr


def stoffe(M, hell=.205):
    S = dict(schmutz=.40, var=.10, streifen=.35, patina=.10, kante=0., dreck=(.05, .040, .030), dichte=.45, mehr=flechten(M))
    M.foto('gesicht', 'angkor_gesicht', 1., hell=hell * 1.05, farbe=(1.10, 1., .86), bild=True, rau=1., **{**S, 'schmutz': .25, 'streifen': .2, 'dichte': .7, 'mehr': flechten(M, .35)})
    M.foto('block', 'angkor_mauer', 4.8, hell=hell, farbe=(1.10, 1., .86), **S)
    M.foto('relief', 'angkor_mauer', 4.8, hell=hell * .85, farbe=(1.14, 1., .82), **S)
    M.foto('pfeiler', 'old_sandstone_02', 2.4, einfarbig=True, hell=hell * 1.15, farbe=(1.22, 1., .70), **S)
    M.foto('platten', 'angkor_mauer', 4.8, hell=hell * 1.25, farbe=(1.16, 1., .80), **S)
    M.foto('rippen', 'asien_kawara8', 3.2, einfarbig=True, hell=hell * .72, farbe=(1.26, 1., .72), **S)
    M.farbton('dunkel', (.018, .015, .012), rau=.95, schmutz=0., var=0., streifen=0., kante=0., dichte=.2)


BAYON = (13.44125, 103.85885)


def bayon(lib, aus, teil='innen'):
    kennung = 'bayon' if teil == 'innen' else 'bayon-galerie'
    M = MalA(kennung, lib, aus, glatt=24., name='Bayon' if teil == 'innen' else 'Bayon, Galerien', gross=3.5, atlas=(2048, 1024, 512))
    M.winkel = 42.
    stoffe(M)
    # Von der Straße (130 bis 200 m) ist ein Gesicht nur 25 bis 40 Bildpunkte breit: eigene, kräftig gezeichnete Kachel, wenig Flechten darüber, tieferes Relief
    M.foto('gesicht', 'bayon_laecheln', 1., hell=.235, farbe=(1.10, 1., .86), bild=True, rau=1., schmutz=.18, var=.08, streifen=.12, patina=.06, kante=0., dreck=(.05, .040, .030), dichte=.45, mehr=flechten(M, .14))
    TIEFE[0] = 1.3
    for st in (0, 1, 2):
        M.stufe(st, _bayon(M, st, teil), kaefig=(.25, .5, 1.2)[st])
    w = welt(*BAYON, 0.)
    innen = dict(wikidata='Q654024', name_lokal='ប្រាសាទបាយ័ន', deckt=['bayon'], sicht=2500, grund=[w(*p) for p in ((-36, -40), (45, -40), (45, 33), (-36, 33))], hoehe=44.6, eben=boden(w, ((-57, -63), (72, -63), (72, 57), (-57, 57)), 44.6, 4., 48.)['eben'])
    aussen = dict(sicht=1600, **boden(w, ((-57, -63), (72, -63), (72, 57), (-57, 57)), 44.6, 4., 48.), grund=[w(*p) for p in ((-58, -64), (73, -64), (73, 58), (-58, 58))])
    M.fertig(*BAYON, ao=.85, licht=[1.2, 1., .72], **(innen if teil == 'innen' else aussen))


def bayon_galerie(lib, aus):
    bayon(lib, aus, 'aussen')


# ---------- Südtor ----------
def schlauch(N, pfad, mat, n=8, zu=(True, True), **kw):
    """Rohr mit wechselndem Querschnitt entlang einer Linie. pfad: (x, y, z, ra, rb): ra quer waagrecht, rb in der anderen Richtung"""
    P = np.array([p[:3] for p in pfad], float)
    R = []
    for i, p in enumerate(pfad):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        t /= np.linalg.norm(t) or 1
        if i:  # Rahmen mitführen, sonst verdreht sich das Rohr an Knicken
            a = a - t * float(a @ t)
        else:
            a = np.cross(t, (0, 0, 1.)) if abs(t[2]) < .95 else np.array((1., 0, 0)) - t * t[0]
        a /= np.linalg.norm(a) or 1
        b = np.cross(a, t)
        R.append([N.punkt(P[i] + a * p[3] * math.cos(2 * math.pi * k / n) + b * p[4] * math.sin(2 * math.pi * k / n)) for k in range(n)])
    for u, o in zip(R, R[1:]):
        for k in range(n):
            j = (k + 1) % n
            N.flaeche([u[j], u[k], o[k], o[j]], mat, **kw)
    if zu[0]:
        N.flaeche(R[0], mat, **kw)
    if zu[1]:
        N.flaeche(R[-1][::-1], mat, **kw)


def spitzbogen(N, y0, y1, w, hs, ha, X, H, mat, st):
    """Block mit Durchgang entlang y: Kraggewölbe, das sich in Steinlagen zur Spitze schließt. Außenmaß ±X, Höhe H"""
    n = (7, 4, 2)[st]
    prof = [(w, 0.), (w, hs)] + [(w * (1 - ((k + 1) / n) ** 1.25) + .12 * (k + 1 < n), hs + (ha - hs) * (k + 1) / n) for k in range(n)]
    prof[-1] = (0., ha)
    for y, s in ((y0, 1), (y1, -1)):  # Stirnseiten
        for e in (-1, 1):
            for (a, z), (b, z_) in zip(prof, prof[1:]):
                q = [(e * X, y, z), (e * a, y, z), (e * b, y, z_), (e * X, y, z_)]
                N.flaeche(q if e * s < 0 else q[::-1], mat)
            q = [(e * X, y, ha), (0, y, ha), (0, y, H), (e * X, y, H)]
            N.flaeche(q if e * s < 0 else q[::-1], mat)
            q = [(e * X, y, UNTEN), (e * w, y, UNTEN), (e * w, y, 0.), (e * X, y, 0.)]
            N.flaeche(q if e * s < 0 else q[::-1], mat)
    for e in (-1, 1):
        for (a, z), (b, z_) in zip([(w, UNTEN)] + prof, prof):
            if abs(z - z_) < 1e-6 and abs(a - b) < 1e-6:
                continue
            q = [(e * a, y0, z), (e * a, y1, z), (e * b, y1, z_), (e * b, y0, z_)]
            N.flaeche(q if e < 0 else q[::-1], 'relief')
        q = [(e * X, y0, UNTEN), (e * X, y1, UNTEN), (e * X, y1, H), (e * X, y0, H)]
        N.flaeche(q if e > 0 else q[::-1], mat)
    N.flaeche([(-X, y0, H), (X, y0, H), (X, y1, H), (-X, y1, H)], mat)


def wulste(N, x0, y0, x1, y1, z, d, h, mat='block', dreh=0.):
    N.quader(x0 - d, y0 - d, z, x1 + d, y1 + d, z + h, mat, '')


def elefant(N, x, y, s, t, st):
    """Dreiköpfiger Elefant in der Ecke des Tors: die Rüssel stehen als Säulen im Lotus. s, t: Richtung nach außen in x und y"""
    n = (9, 6, 4)[st]
    for k, (dx, dy) in enumerate(((-.15 * s, .75 * t), (.85 * s, .45 * t), (1.25 * s, -.5 * t))):
        a, b = x + dx, y + dy
        l = math.hypot(dx + .4 * s, dy + .4 * t)
        ux, uy = (dx + .4 * s) / l, (dy + .4 * t) / l
        schlauch(N, [(a + ux * .95, b + uy * .95, .9, .42, .42), (a + ux * .95, b + uy * .95, 1.5, .30, .30), (a + ux * .90, b + uy * .90, 2.9, .27, .27), (a + ux * .78, b + uy * .78, 4.1, .33, .33), (a + ux * .45, b + uy * .45, 4.9, .52, .50), (a, b, 5.45, .66, .62), (a - ux * .5, b - uy * .5, 5.75, .55, .5), (a - ux * .9, b - uy * .9, 5.8, .3, .3)], 'block', n)
        if st == 0:
            for e in (-1, 1):  # Ohren und Stoßzähne
                ox, oy = a - uy * e * .55, b + ux * e * .55
                schlauch(N, [(ox, oy, 5.7, .08, .30), (ox - uy * e * .25 - ux * .15, oy + ux * e * .25 - uy * .15, 5.2, .07, .42), (ox - uy * e * .2, oy + ux * e * .2, 4.6, .05, .2)], 'block', 6)
                schlauch(N, [(a + ux * .7 - uy * e * .3, b + uy * .7 + ux * e * .3, 4.5, .09, .09), (a + ux * 1.15 - uy * e * .36, b + uy * 1.15 + ux * e * .36, 4.15, .04, .04)], 'block', 5)
            N.dreh([(.0, 5.9), (.34, 5.9), (.36, 6.5), (.24, 6.8), (.26, 7.05), (.12, 7.35), (0., 7.5)], 'block', n=8, mitte=(a - ux * .4, b - uy * .4), zu=False)  # Reiter


def _suedtor(M, st):
    N = M.netz('tor%d' % st)
    # Sockel in Wülsten, Mittelbau mit Durchgang, vorgezogene Portale
    for x0, y0, x1, y1, h in ((-6.4, -5.0, -1.9, 5.0, 1.1), (1.9, -5.0, 6.4, 5.0, 1.1), (-15., -3.6, -6.4, 3.6, .9), (6.4, -3.6, 15., 3.6, .9)):
        N.quader(x0 - (.5 if x0 < 0 else 0), y0 - .5, UNTEN, x1 + (.5 if x1 > 0 else 0), y1 + .5, h * .45, 'block', 'u')
        if st < 2:
            N.quader(x0 - (.25 if x0 < 0 else 0), y0 - .25, h * .45, x1 + (.25 if x1 > 0 else 0), y1 + .25, h, 'block', 'u')
    spitzbogen(N, -4.6, 4.6, 1.85, 5.2, 10.2, 5.9, 11.0, 'block', st)
    for s in (-1, 1):  # Portalvorbau: Pfeiler, Sturz, geschwungener Giebel
        y = s * 4.6
        for e in (-1, 1):
            a, b = sorted((e * 1.85, e * 2.75))
            N.quader(a, min(y, y + s * 1.7), UNTEN, b, max(y, y + s * 1.7), 5.6, 'pfeiler', 'u')
            a, b = sorted((e * 2.75, e * 3.5))
            N.quader(a, min(y, y + s * .9), UNTEN, b, max(y, y + s * .9), 7.4, 'block', 'u')
        g = [(1.85, 5.6), (3.0, 5.6), (3.1, 7.2), (2.5, 8.6), (1.5, 10.2), (0., 11.9)]
        i = [(1.85, 5.6), (1.85, 5.6), (1.72, 6.3), (1.35, 7.5), (.75, 8.9), (0., 10.0)]
        for e in (-1, 1):
            for (a, z), (b, z_), (c, q), (d, q_) in zip(g, g[1:], i, i[1:]):
                f = [(e * c, y + s * 1.5, q), (e * a, y + s * 1.5, z), (e * b, y + s * 1.5, z_), (e * d, y + s * 1.5, q_)]
                N.flaeche(f if e * s < 0 else f[::-1], 'relief')
                f = [(e * a, y, z), (e * b, y, z_), (e * b, y + s * 1.5, z_), (e * a, y + s * 1.5, z)]
                N.flaeche(f if e * s < 0 else f[::-1], 'block')
                f = [(e * c, y, q), (e * d, y, q_), (e * d, y + s * 1.5, q_), (e * c, y + s * 1.5, q)]
                N.flaeche(f[::-1] if e * s < 0 else f, 'block')
    # Gestufter Oberbau unter den Türmen, mit Reihen betender Figuren (Relief)
    for x0, y0, x1, y1, z0, z1 in ((-6.2, -4.3, 6.2, 4.3, 11., 11.5), (-5.9, -3.6, 5.9, 3.6, 11.5, 12.4), (-2.9, -3.9, 2.9, 3.9, 11.5, 12.9)):
        N.quader(x0, y0, z0, x1, y1, z1, 'block', '')
    turm(N, 0., 0., 12.6, 2.75, 9.6, (0, 1, 2)[st], saat=201)
    for e in (-1, 1):
        turm(N, e * 4.25, 0., 11.2, 1.95, 8.2, (0, 2, 2)[st], saat=203 + e, stumpf=.93)
        # Flügel: Scheinfenster, Gesims, Kraggewölbe, nach außen niedriger
        a, b = sorted((e * 5.9, e * 10.6))
        N.quader(a, -3.0, UNTEN, b, 3.0, 7.0, 'block', 'u')
        c, d = sorted((e * 10.6, e * 14.8))
        N.quader(c, -2.6, UNTEN, d, 2.6, 5.9, 'block', 'u')
        for q0, q1, t, z in ((a, b, 3.0, 7.0), (c, d, 2.6, 5.9)):
            if st < 2:
                N.quader(q0 - .1, -t - .28, z - .6, q1 + .1, t + .28, z - .1, 'block', '')
            F = (0., 0., 0., -1.)
            gewoelbe(N, ((q0 + q1) / 2, 0., 0., -1.), q1 - q0, -t + .1, t - .1, z - .1, 1.7, max(st, 1))
            if st < 2:
                for s in (-1, 1):
                    m = (q0 + q1) / 2
                    y = s * (t + .02)
                    f = [(m - 1., y, 2.), (m + 1., y, 2.), (m + 1., y, 4.4), (m - 1., y, 4.4)]
                    N.flaeche(f if s < 0 else f[::-1], 'relief')
                    for k in range(5 if st == 0 else 0):
                        N.quader(m - .8 + k * .4 - .1, min(y, y + s * .12), 2.1, m - .8 + k * .4 + .1, max(y, y + s * .12), 4.3, 'pfeiler', '')
        for s in (-1, 1):
            elefant(N, e * 4.5, s * 4.7, e, s, st)
        # Stadtmauer aus Laterit, 8 m hoch, innen angeböscht
        a, b = sorted((e * 14.8, e * 46.))
        N.quader(a, -1.6, -7., b, 1.4, 6.6, 'laterit', 'u')
        N.quader(a, -1.95, 6.6, b, 1.6, 7.3, 'laterit', '')
        for k in range(16 if st == 0 else 0):  # Zinnenreste
            if zufall(e, k, 12) > .35:
                N.quader(a + .3 + k * 1.95, -1.7, 7.3, a + 1.6 + k * 1.95, -1.0, 7.3 + .5 + .4 * zufall(k, e, 3), 'laterit', 'u')
    # Damm über den Graben: Stützmauern aus Laterit, Straße, rote Erde, Naga auf beiden Seiten
    N.quader(-8.7, -118., -7., 8.7, -5.1, -.25, 'laterit', 'uo')
    for e in (-1, 1):
        a, b = sorted((e * 8.95, e * 8.0))
        N.quader(a, -118., -.25, b, -5.1, .16, 'block', 'u')
        x0, x1 = sorted((e * 2.7, e * 8.0))
        n = (24, 8, 2)[st]
        N.flaeche([(x0, -118., .10), (x1, -118., .10), (x1, 13., .10), (x0, 13., .10)], 'erde')
    N.flaeche([(-2.7, -118., .10), (2.7, -118., .10), (2.7, 13., .10), (-2.7, 13., .10)], 'strasse')
    for e in (-1, 1):
        x, n = e * 6.35, (9, 6, 4)[st]
        k = (30, 8, 2)[st]
        schlauch(N, [(x + .05 * math.sin(i * 1.7), -112.6 + 101. * i / k, 1.02, .30, .30) for i in range(k + 1)], 'riese', n)
        # Schweif am Tor: hoch geschwungen; Kopf am Südende: Fächer aus sieben Hauben
        schlauch(N, [(x, -11.7, 1.02, .30, .30), (x, -10.6, 1.25, .32, .32), (x, -9.7, 1.9, .30, .30), (x, -9.5, 2.7, .24, .24), (x, -9.9, 3.5, .18, .18), (x, -10.2, 4.0, .08, .08)], 'riese', n)
        schlauch(N, [(x, -112.5, 1.02, .30, .30), (x, -113.6, 1.0, .40, .36), (x, -114.4, 1.35, .55, .40), (x, -114.8, 2.1, .75, .34), (x, -114.9, 2.8, .95, .26)], 'riese', n)
        for j in range(-3, 4 if st < 2 else -3):
            w = j * .30
            schlauch(N, [(x + .55 * math.sin(w), -114.9, 2.3 + .2 * math.cos(w), .26, .17), (x + 1.25 * math.sin(w), -114.95, 2.3 + 1.05 * math.cos(w), .30, .17), (x + 1.65 * math.sin(w), -115.05, 2.3 + 1.6 * math.cos(w), .24, .16), (x + 1.85 * math.sin(w), -115.25, 2.3 + 1.9 * math.cos(w), .08, .06)], 'riese', max(5, n - 2))
        if st == 2:  # aus der Ferne: die Reihe der Riesen als gezackter Streifen
            for i in range(27):
                y = -110.5 + i * 3.7
                N.dreh([(.55, .1), (.55, 1.5), (.25, 1.9), (.3, 2.3), (0., 2.8)], 'riese', n=4, mitte=(e * 7.15, y), zu=False)
    return N


TOR = (13.427559, 103.8595102)
TORHOEHE = 36.


def torstoffe(M):
    stoffe(M)
    M.foto('laterit', 'angkor_mauer', 4.8, hell=.20, farbe=(1.48, 1., .60), schmutz=.35, var=.16, streifen=.5, patina=.15, kante=0., dreck=(.05, .035, .025), dichte=.35)
    M.foto('erde', 'brown_mud_03', 3.0, einfarbig=True, hell=.30, farbe=(1.42, 1., .66), schmutz=0., var=.12, streifen=0., kante=0., streu=True, dichte=.15)
    M.foto('strasse', 'Asphalt029A', 3.0, einfarbig=True, hell=.17, farbe=(1.08, 1., .90), schmutz=0., var=.10, streifen=0., kante=0., streu=True, dichte=.15)
    riesenstoff(M)


def riesenstoff(M):
    M.foto('riese', 'old_sandstone_02', 1.6, einfarbig=True, hell=.23, farbe=(1.20, 1., .76), schmutz=.5, var=.14, streifen=.25, patina=.12, kante=0., dreck=(.05, .038, .028), mehr=flechten(M, .55))


def suedtor(lib, aus):
    M = MalA('angkor-suedtor', lib, aus, glatt=30., name='Südtor von Angkor Thom', gross=3., atlas=(2048, 1024, 512))
    M.winkel = 42.
    torstoffe(M)
    for st in (0, 1, 2):
        M.stufe(st, _suedtor(M, st), kaefig=(.2, .5, 1.2)[st])
    w = welt(*TOR, 0.)
    r = lambda x0, y0, x1, y1: [w(x0, y0), w(x1, y0), w(x1, y1), w(x0, y1)]
    M.fertig(*TOR, name_lokal='ខ្លោងទ្វារទន្លេអុំ', sicht=2200, ao=.85, front=180., hoehe=TORHOEHE, eben=[dict(ring=r(-8.2, -119., 8.2, 16.), hoehe=TORHOEHE, rand=.6, saum=7.), dict(ring=r(-46., -2., 46., 10.), hoehe=TORHOEHE, rand=2., saum=16.)],
             grund=[w(*p) for p in ((-47., -3.), (-9.5, -3.), (-9.5, -119.), (9.5, -119.), (9.5, -3.), (47., -3.), (47., 5.), (17., 8.), (-17., 8.), (-47., 5.))],
             eigen=[r(-8., -118., 8., 13.)], enge=[{'a': [0, -6.4], 'b': [0, 6.4], 'frei': 1.8, 'hoch': 6.}])


# ---------- Riesen am Damm (Bautyp, je 54 auf jeder Seite) ----------
def _riese(M, st, art):
    """Halbhohe Gestalt in der Hocke, die Arme um den Leib der Naga. Vorderseite nach -y, der Schlangenleib liegt bei y = -.8 in 1 m Höhe"""
    N = M.netz(art + str(st))
    n = (12, 7, 4, 28)[st]
    f = lambda *p, m=n: schlauch(N, list(p), 'riese', m)
    f((0, .10, UNTEN, .62, .50), (0, .10, .22, .62, .50))
    # Schenkel in der Hocke, Knie nach außen
    for e in (-1, 1):
        f((e * .22, .15, .45, .24, .24), (e * .48, -.32, .72, .23, .22), (e * .62, -.55, .70, .20, .20), (e * .60, -.40, .35, .17, .17), (e * .58, -.36, .10, .16, .17), m=max(4, n - 2))
    f((0, .16, .28, .38, .32), (0, .16, .55, .40, .31), (0, .10, .95, .36, .27), (0, .06, 1.30, .47, .30), (0, .05, 1.58, .52, .28), (0, .05, 1.74, .34, .22), (0, .02, 1.86, .19, .19), (0, .0, 1.98, .19, .19))
    for e in (-1, 1):  # Arme greifen um die Schlange
        f((e * .44, .06, 1.60, .19, .19), (e * .66, -.02, 1.38, .17, .17), (e * .68, -.32, 1.12, .155, .155), (e * .46, -.78, 1.33, .13, .12), (e * .20, -1.05, 1.18, .13, .10), (e * .10, -1.10, .98, .09, .07), m=max(4, n - 2))
    # Kopf: Gesicht nach vorn, aus derselben Form wie die Türme
    m = (16, 9, 5, 56)[st]
    hoch = ((0., .25, .55, .95, 1.2, 1.46, 1.8, 2.1, 2.5, 2.95, 3.3, 3.6), (0., .5, 1.2, 1.46, 2.1, 2.6, 3.0, 3.6), (0., 1.4, 3.6), tuple(np.linspace(0, 3.6, 44)))[st]
    deva, R = art == 'deva', []
    for y in hoch:
        z, hb = 1.90 + y * .205, (.29 + .07 * math.sin(math.pi * min(1., y / 3.2)))
        ring = []
        for k in range(m):
            w = 2 * math.pi * k / m
            vorn = -math.cos(w)
            x = math.sin(w)
            d = F_(round(x * 1.75, 4), round(y, 4)) * .19 if vorn < -.15 else (.03 if y < 2.9 else .10)
            if not deva and vorn < 0:  # Dämon: vorgewölbte Augen, breiter Mund
                d += .05 * math.exp(-((abs(x) - .38) / .16) ** 2 - ((y - 2.1) / .22) ** 2) + .03 * math.exp(-(x / .5) ** 2 - ((y - 1.1) / .3) ** 2)
            ring.append(N.punkt((x * (hb + d * .5), vorn * (hb + d) - .02, z)))
        R.append(ring)
    for u, o in zip(R, R[1:]):
        for k in range(m):
            j = (k + 1) % m
            N.flaeche([u[k], u[j], o[j], o[k]], 'riese')
    N.flaeche(R[0][::-1], 'riese')
    N.flaeche(R[-1], 'riese')
    k = (10, 6, 4, 24)[st]
    if deva:  # hoher Kegel aus Ringen
        prof = [(.40, 2.60), (.40, 2.70), (.33, 2.72), (.32, 2.84), (.27, 2.86), (.26, 2.97), (.20, 2.99), (.18, 3.09), (.12, 3.11), (.08, 3.20), (0., 3.26)]
    else:  # flacher Helm mit Kamm
        prof = [(.40, 2.60), (.45, 2.68), (.45, 2.80), (.36, 2.84), (.34, 2.92), (.20, 2.98), (.16, 3.06), (0., 3.08)]
    N.dreh(prof if st in (0, 3) else [prof[0], prof[1], prof[len(prof) // 2], prof[-1]], 'riese', n=k, mitte=(0., -.02), zu=False)
    return N


def riese(lib, aus, art):
    M = MalA('khmer_' + art, lib, aus, name='Riese am Damm (%s)' % ('Gott' if art == 'deva' else 'Dämon'), art='typ', glatt=58., gross=1., atlas=(1024, 512, 256))
    M.winkel = 75.
    riesenstoff(M)
    if getattr(M, 'probe', False):
        for st in (0, 1, 2):
            M.stufe(st, _riese(M, st, art))
    else:
        urbild = [M.objekt([_riese(M, 3, art)], 'urbild')]
        for st in (0, 1, 2):
            M.stufe(st, _riese(M, st, art), quelle=urbild, kaefig=(.07, .14, .3)[st])
    M.fertig(b=1.6, t=1.9, h=3.26, gleich=True, vorn='-y', hinweis='hockende Gestalt, zieht am Leib der Naga; Plätze in stellen/N13E103.json')


def deva(lib, aus):
    riese(lib, aus, 'deva')


def asura(lib, aus):
    riese(lib, aus, 'asura')


# ---------- Baphuon ----------
BAPHUON, BAPBODEN = (13.4437, 103.8568), 38.2
DAMM_A, DAMM_B, DECK = (0., 9.2), (229., 13.4), 1.9  # Mittellinie des Zugangs (Fußweg der Karte), Belag über dem Boden


def rund(x0, y0, x1, y1, e=0.):
    return [(x0 - e, y0 - e), (x1 + e, y0 - e), (x1 + e, y1 + e), (x0 - e, y1 + e)]


def absatz(N, r, z0, z1, st, lagen, saat):
    """Ein Absatz der Pyramide: Mauer aus vielen Wülsten und Kehlen, nach oben zurückweichend, die Krone ausgebrochen"""
    n = (lagen, max(2, lagen // 2), 1)[st]
    h = (z1 - z0) / n
    for i in range(n):
        e = .36 * (lagen / n) * (n - 1 - i)
        for k, (a, b) in enumerate(kanten(rund(*r))):
            F, L = rahmen(a, b)
            z = z0 + i * h
            quaderz(N, F, -L / 2 - e, L / 2 + e, -.7, e - .16, z, z + h, 'block', 'uh')
            if st < 2:  # kräftiger Wulst unten, schmaler oben
                quaderz(N, F, -L / 2 - e - .12, L / 2 + e + .12, -.3, e + .12, z + h * .06, z + h * .36, 'block', 'h')
                if st == 0:
                    quaderz(N, F, -L / 2 - e, L / 2 + e, -.3, e + .04, z + h * .78, z + h, 'block', 'h')
    N.flaeche([(*p, z1) for p in rund(*r)], 'platten')


def rundgang(N, r, z, st, saat, h=2.5, zu=0.):
    """Galerie auf dem Rand eines Absatzes: Wände mit einem Fenster am anderen, das Dach nur noch stückweise"""
    for k, (a, b) in enumerate(kanten(rund(*r, -1.3))):
        F, L = rahmen(a, b)
        quaderz(N, F, -L / 2, L / 2, .5, .9, z, z + .75, 'block', 'u')
        quaderz(N, F, -L / 2, L / 2, .42, .98, z + h - .55, z + h, 'block', '')
        quaderz(N, F, -L / 2, L / 2, -.2, 0., z, z + h - .5, 'dunkel' if st else 'relief', 'uo')
        n = max(2, round(L / (1.7, 4.0, 9.)[st]))
        for i in range(n + 1):
            u = -L / 2 + L * i / n
            quaderz(N, F, u - .24, u + .24, .5, .9, z + .75, z + h - .55, 'pfeiler', 'uo')
        m = max(1, round(L / (5., 9., 30.)[st]))
        for i in range(m):
            if zufall(saat, k, i, 4) < .45:
                continue
            quaderz(N, F, -L / 2 + L * i / m, -L / 2 + L * (i + 1) / m, -.3, .8, z + h, z + h + .3 + .7 * zufall(saat, k, i), 'block', 'u')


def torturm(N, x, y, z, w, h, st, saat, dreh=0.):
    """Torbau mit Turm: Kreuzbau, darüber fünf Geschosse, jedes schmaler, Blöcke ausgebrochen, oben ein Lotusring"""
    leib(N, x, y, z, z + h * .42, w, st, st < 2)
    k = (5, 4, 2)[st]
    for i in range(k):
        t = i / k
        b, z0, z1 = w * (1.04 - .62 * t ** 1.15), z + h * (.42 + .50 * t), z + h * (.42 + .50 * (i + 1) / k)
        dx, dy = (zufall(saat, i, 1) - .5) * .16, (zufall(saat, i, 2) - .5) * .16
        N.quader(x - b + dx, y - b + dy, z0, x + b + dx, y + b + dy, z1 - (z1 - z0) * .24, 'block', 'u')
        if st < 2:
            N.quader(x - b * 1.1, y - b * 1.1, z1 - (z1 - z0) * .3, x + b * 1.1, y + b * 1.1, z1, 'block', '')
            for e in range(4 if st == 0 else 0):  # vorspringende Mitte und Eckziegel
                nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[e]
                c = b * 1.08
                N.quader(x + nx * c - (b * .42 if ny else .18), y + ny * c - (b * .42 if nx else .18), z0, x + nx * c + (b * .42 if ny else .18), y + ny * c + (b * .42 if nx else .18), z1 + .25, 'block', 'u')
    N.dreh([(w * .34, z + h * .92), (w * .46, z + h * .95), (w * .40, z + h * .975), (0., z + h)], 'block', n=(10, 6, 4)[st], mitte=(x, y), zu=False)


def treppe(N, x, y, nx, ny, b, z0, z1, tief, st, wangen=True):
    """Steile Treppe an einem Absatz, die nach außen (nx, ny) hinabführt, mit gestuften Wangen"""
    F = (x, y, nx, ny)
    n = max(2, round((z1 - z0) / (.42, 1.1, 3.)[st]))
    for i in range(n):
        quaderz(N, F, -b, b, -.5, tief * (n - i) / n, z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n, 'platten', 'uh')
    for e in (-1, 1) if wangen else ():
        for i in range(3 if st < 2 else 1):
            quaderz(N, F, *sorted((e * b, e * (b + .9))), -.5, tief * (1.08 - i / 3) + .3, z0 + (z1 - z0) * i / 3, z0 + (z1 - z0) * (i + 1) / 3 + .15 if st < 2 else z1, 'block', 'uh')


def _baphuon(M, st):
    N = M.netz('baph%d' % st)
    P0, P1, P2, P3 = (-130., -42., -9., 58.), (-101., -25., -26., 46.), (-89., -13., -38., 34.), (-78.5, -2.5, -48.5, 23.5)
    my = 10.5
    absatz(N, P0, UNTEN, 2.7, st, 4, 1)
    absatz(N, P1, 2.7, 10.2, st, 7, 2)
    absatz(N, P2, 10.2, 17.6, st, 7, 3)
    absatz(N, P3, 17.6, 23.6, st, 5, 4)
    rundgang(N, P1, 10.2, st, 11)
    rundgang(N, P2, 17.6, st, 12)
    rundgang(N, P3, 23.6, st, 13, 2.2)
    N.quader(-70.5, 4.5, 23.6, -56.5, 16.5, 25.4, 'block', 'u')  # Stumpf des Hauptturms
    N.quader(-68.5, 6.5, 25.4, -58.5, 14.5, 27.0, 'block', 'u')
    if st < 2:
        N.quader(-66., 8., 27., -61., 13.2, 28.1, 'block', 'u')
    for r, z, z_, w, h in ((P1, 2.7, 10.2, 2.5, 9.6), (P2, 10.2, 17.6, 1.9, 7.4), (P3, 17.6, 23.6, 1.3, 4.6)):
        mx = (r[0] + r[2]) / 2
        for i, (x, y, nx, ny) in enumerate(((r[2], my, 1, 0), (mx, r[1], 0, -1), (r[0], my, -1, 0), (mx, r[3], 0, 1))):
            treppe(N, x, y, nx, ny, 1.9, z, z_, 4.4, st)
            torturm(N, x - nx * (w + .2), y - ny * (w + .2), z_, w, h, st, 30 + i)
    # Osttor des Außenrings mit Seitenflügeln und Eckbauten, Umriss aus der Karte
    torturm(N, -7., 8.6, 1.2, 3.4, 13.2, st, 50)
    for e in (-1, 1):
        for q0, q1, t, hh in ((3.4, 9.4, 2.6, 4.6), (9.4, 15.4, 2.2, 3.7)):
            y0, y1 = sorted((8.6 + e * q0, 8.6 + e * q1))
            N.quader(-7. - t, y0, 0., -7. + t, y1, 1.6 + hh, 'block', 'u')
            N.quader(-7. - t - .3, y0, 0., -7. + t + .3, y1, 1.6, 'block', 'u')
            gewoelbe(N, (-7., (y0 + y1) / 2, 1., 0.), y1 - y0, -t - .15, t + .15, 1.6 + hh, 1.9, max(st, 1))
            for s in (-1, 1):
                x = -7. + s * (t + .02)
                for k in (-1, 1) if st < 2 else ():
                    f = [(x, (y0 + y1) / 2 + k * 1.4 - .6, 2.7), (x, (y0 + y1) / 2 + k * 1.4 + .6, 2.7), (x, (y0 + y1) / 2 + k * 1.4 + .6, 4.4), (x, (y0 + y1) / 2 + k * 1.4 - .6, 4.4)]
                    N.flaeche(f if s > 0 else f[::-1], 'dunkel')
    treppe(N, -4.2, 8.6, 1, 0, 1.7, 0., 1.6, 3.6, st)
    for x, y in ((-21., -12.), (-21., 29.), (-115., -14.), (-115., 28.)):  # Büchereien
        N.quader(x - 6.6, y - 4., 2.6, x + 6.6, y + 4., 3.9, 'block', 'u')
        N.quader(x - 5.2, y - 2.8, 3.9, x + 5.2, y + 2.8, 7.2, 'block', 'u')
        gewoelbe(N, (x, y, 0., -1.), 10.8, -3., 3., 7.2, 2.0, max(st, 1))
    for k, (x, y) in enumerate(((-12., -37.), (-12., 53.))):  # Ecktürme des Außenrings
        torturm(N, x, y, 2.7, 2.2, 6.4, max(st, 1), 60 + k)
    if st < 2:
        truemmer(N, rund(-131., -43., -6., 59.), 260 if st == 0 else 40, 9)
        truemmer(N, rund(-10., -34., 14., 56., -3.), 90 if st == 0 else 16, 19)
    return N


def _damm(M, st):
    """Erhöhter Zugang auf Reihen kurzer runder Säulen, mit dem kreuzförmigen Torbau auf halbem Weg und dem Tor am Anfang"""
    N = M.netz('damm%d' % st)
    ax, ay, bx, by = *DAMM_A, *DAMM_B
    F, L = rahmen(DAMM_A, DAMM_B)  # nach außen = Süden
    tore = [(.415, 7.), (.965, 5.)]  # Lage (Anteil der Länge), halbe Tiefe
    q = lambda *a, **k: quaderz(N, F, *a, **k)
    q(-L / 2, L / 2, -2.1, 2.1, UNTEN, .30, 'block', 'u')
    if st < 2:
        q(-L / 2, L / 2, -2.25, 2.25, UNTEN, .16, 'block', 'uo')
    q(-L / 2, L / 2, -.35, .35, .30, DECK - .3, 'dunkel', 'uo')
    # Deckplatten: jede etwas anders, die Kante ausgebrochen
    n = (74, 24, 1)[st]
    for i in range(n):
        a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n
        v0, v1 = 2.0 + .16 * zufall(i, 1), 2.0 + .16 * zufall(i, 2)
        q(a, b, -v0, v1, DECK - .32, DECK + .10, 'platten', '')
    if st < 2:
        m = round(L / (1.05, 2.1)[st])
        for i in range(m + 1):
            u = -L / 2 + .3 + (L - .6) * i / m
            for v in (-1.78, 1.78):
                x, y = F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v
                if st == 0:
                    N.dreh([(.24, .30), (.24, .46), (.165, .54), (.165, 1.30), (.23, 1.42), (.24, DECK - .32)], 'pfeiler', n=6, mitte=(x, y), zu=False)
                else:
                    q(u - .17, u + .17, v - .17, v + .17, .30, DECK - .32, 'pfeiler', 'uo')
    else:
        for v in (-1.8, 1.8):
            q(-L / 2, L / 2, v - .1, v + .1, .30, DECK - .32, 'relief', 'uo')
    for t, (anteil, d) in enumerate(tore):
        u, z = -L / 2 + L * anteil, DECK
        T = (F[0] - F[3] * u, F[1] + F[2] * u, F[2], F[3])
        Q = lambda *a, **k: quaderz(N, T, *a, **k)
        for v0, v1, dd in ((2.2, 6., d), (6., 12., d * .62)):  # Sockel der Kreuzarme
            for e in (-1, 1):
                Q(-dd, dd, *sorted((e * v0, e * v1)), UNTEN, z * .5, 'block', 'u')
                Q(-dd + .3, dd - .3, *sorted((e * v0, e * (v1 - .3))), z * .5, z, 'block', 'u')
        for e in (-1, 1):  # Pfeiler, Balken, Fenster der offenen Halle
            for i, uu in enumerate(np.linspace(-d + .6, d - .6, (7, 5, 3)[st])):
                hh = 3.0 if zufall(t, e, i, 8) > .25 else 1.3
                Q(uu - .26, uu + .26, *sorted((e * 1.95, e * 2.45)), z, z + hh, 'pfeiler', 'u')
                if st < 2:
                    Q(uu - .24, uu + .24, *sorted((e * 5.0, e * 5.45)), z, z + hh * .95, 'pfeiler', 'u')
            Q(-d + .3, d * .35, *sorted((e * 1.9, e * 2.5)), z + 3.0, z + 3.5, 'block', '')
            Q(-d * .2, d - .3, *sorted((e * 4.95, e * 5.5)), z + 2.85, z + 3.3, 'block', '')
            Q(-d * .62 + .4, -d * .62 + .9, *sorted((e * 6., e * 11.)), z, z + 2.6, 'block', 'u')
            Q(d * .62 - .9, d * .62 - .4, *sorted((e * 6., e * 10.)), z, z + 1.9, 'block', 'u')
            Q(-d * .4, d * .4, *sorted((e * 10.8, e * 11.4)), z, z + 3.2, 'block', 'u')
        for i, uu in enumerate((-d + .9, 0., d - .9)):  # Türstürze quer über den Weg, lichte Höhe 4 m
            for e in (-1, 1):
                Q(uu - .45, uu + .45, *sorted((e * 1.75, e * 2.6)), z, z + 4.0, 'relief', 'u')
            Q(uu - .5, uu + .5, -2.7, 2.7, z + 4.0, z + 4.7, 'block', '')
            if i == 1 and t == 1:  # Turmrest über dem Eingangstor
                for k in range(3):
                    b = 2.5 - .5 * k
                    Q(-b * .8, b * .8, -b, b, z + 4.7 + k * 1.1, z + 5.8 + k * 1.1, 'block', 'u' if k else '')
    if st == 0:
        truemmer(N, [(14., -8.), (220., -4.), (220., 30.), (14., 26.)], 110, 29)
    return N


def baphuonstoffe(M):
    stoffe(M, .155)


def baphuon(lib, aus):
    M = MalA('baphuon', lib, aus, glatt=30., name='Baphuon', gross=3.5, atlas=(2048, 1024, 512))
    M.winkel = 42.
    baphuonstoffe(M)
    for st in (0, 1, 2):
        M.stufe(st, _baphuon(M, st), kaefig=(.2, .6, 1.4)[st])
    w = welt(*BAPHUON, 0.)
    M.fertig(*BAPHUON, wikidata='Q807258', name_lokal='ប្រាសាទបាពួន', deckt=['baphuon'], sicht=2200, ao=.85, **boden(w, ((-134., -46.), (232., -46.), (232., 62.), (-134., 62.)), BAPBODEN, 4., 40.), grund=[w(*p) for p in rund(-132., -44., 14., 60.)])


def baphuon_damm(lib, aus):
    M = MalA('baphuon-damm', lib, aus, glatt=30., name='Baphuon, erhöhter Zugang', gross=2.5, atlas=(1024, 1024, 256))
    M.winkel = 42.
    baphuonstoffe(M)
    for st in (0, 1, 2):
        M.stufe(st, _damm(M, st), kaefig=(.12, .4, 1.)[st])
    w = welt(*BAPHUON, 0.)
    F, L = rahmen(DAMM_A, DAMM_B)
    p = lambda x, dy=0.: (x, DAMM_A[1] + (DAMM_B[1] - DAMM_A[1]) * x / DAMM_B[0] + dy)
    M.fertig(*BAPHUON, sicht=900, ao=.85, **boden(w, ((-134., -46.), (232., -46.), (232., 62.), (-134., 62.)), BAPBODEN, 4., 40.), grund=[w(*q) for q in (p(0., -4.), p(80., -4.), p(80., -14.), p(110., -14.), p(110., -4.), p(229., -4.), p(229., 4.), p(110., 4.), p(110., 14.), p(80., 14.), p(80., 4.), p(0., 4.))],
             eigen=[[w(*q) for q in (p(24., -2.), p(229., -2.), p(229., 2.), p(24., 2.))]],
             bahn={'linie': [[*w(*p(x)), BAPBODEN + DECK] for x in (24., 95., 160., 229.)], 'breite': 5., 'anlauf': 14.},
             enge=[{'a': list(p(95. - 7.5)), 'b': list(p(95. + 7.5)), 'frei': 1.65, 'hoch': DECK + 3.9}, {'a': list(p(221. - 5.5)), 'b': list(p(221. + 5.5)), 'frei': 1.65, 'hoch': DECK + 3.9}])


ALLE = {'bayon': bayon, 'bayon_galerie': bayon_galerie, 'suedtor': suedtor, 'deva': deva, 'asura': asura, 'baphuon': baphuon, 'baphuon_damm': baphuon_damm}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
