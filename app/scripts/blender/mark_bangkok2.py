# Wahrzeichen Bangkok, zweiter Teil an der Ratchadamnoen: Denkmal der Demokratie, Festung Mahakan, Loha Prasat mit seinen 37 goldenen Spitzen, Goldener Berg. Umrisse aus der Karte (OSM, ODbL), Höhen und Formen nach Fotos.
# Achsen: x nach Osten, y nach Norden, z oben, Meter. Aufruf: blender -b --factory-startup -P mark_bangkok2.py -- <Texturensammlung> <Ausgabeordner> <funktion,…>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bangkok import _halle  # noqa: E402
from mark_pudong import _rohr  # noqa: E402
from mark_streifen import STREIFEN, grund_eben  # noqa: E402
from mark_teile_asien import UNTEN, Gestellt, MalA, arbeite, kanten, quaderz, rahmen, welt  # noqa: E402
from mark_teile_thai import chedi, loft, redent, ringspitze, thaifarben  # noqa: E402

VORN = [(0, -1), (1, 0), (0, 1), (-1, 0)]


def _kreis(w, x, y, r, n=16):
    return [w(x + math.cos(2 * math.pi * k / n) * r, y + math.sin(2 * math.pi * k / n) * r) for k in range(n)]


# ---------- Denkmal der Demokratie ----------
DEMO = (13.756686, 100.501841, 0.)
ACHSE = -20.  # Straße läuft gut 20 Grad südlich von Ost; die vier Schwingen stehen dazwischen


def _schwinge(N, st):
    """Eine der vier Schwingen, 24 m hoch, Außenkante bei -y: Sockel mit Relief, schmale Klinge mit geschwungenem Rücken, innen eine niedrigere Zierleiste"""
    for b, l0, l1, z0, z1 in ((1.75, -3.9, 3.5, UNTEN, 1.3), (1.5, -3.65, 3.25, 1.3, 4.4), (1.85, -4.0, 3.6, 4.4, 4.95), (1.35, -3.4, 3.0, 4.95, 5.3)):
        N.quader(-b, l0, z0, b, l1, z1, 'putz', ohne='u' if z0 < 0 else '')
    if st < 2:  # Relieffeld: Figuren aus Putz auf beiden Längsseiten
        for s in (-1, 1):
            x = s * 1.53
            N.flaeche([(x, s * -3.2 - .2, 1.7), (x, s * 3.2 - .2, 1.7), (x, s * 3.2 - .2, 4.0), (x, s * -3.2 - .2, 4.0)], 'grund')
            for k in range((9, 5)[st]):
                m = (9, 5)[st]
                y, h, q = -3.0 + 5.7 * (k + .5) / m, 1.35 + .55 * (math.sin(k * 7.3) * 43758.5 % 1), .21
                kf = 1.75 + h
                N.quader(min(x, x + s * .16), y - q, 1.72, max(x, x + s * .16), y + q, kf, 'relief', ohne='u')
                if st == 0:
                    N.quader(min(x, x + s * .20), y - .11, kf, max(x, x + s * .20), y + .11, kf + .27, 'relief', ohne='u')
                    N.quader(min(x, x + s * .22), y - .40 + .3 * (k % 2), 1.75 + h * .62, max(x, x + s * .22), y + .12 + .3 * (k % 2), 1.75 + h * .76, 'relief', ohne='')
    # Klinge: Innenkante senkrecht (y = 1.9), Außenkante schwingt nach oben ein
    n = (12, 6, 3)[st]
    aus = lambda t: -3.0 + 3.55 * t ** 2.1
    dick = lambda t: 1.0 - .72 * t
    P = [(5.3 + 18.7 * i / n, i / n) for i in range(n + 1)]
    for (z0, t0), (z1, t1) in zip(P, P[1:]):
        for s in (-1, 1):  # Flanke, zur Außenkante hin dünner
            A = [(s * dick(t0), 1.9, z0), (s * dick(t0) * .45, aus(t0), z0), (s * dick(t1) * .45, aus(t1), z1), (s * dick(t1), 1.9, z1)]
            N.flaeche(A if s < 0 else A[::-1], 'putz')
        N.flaeche([(-dick(t0) * .45, aus(t0), z0), (dick(t0) * .45, aus(t0), z0), (dick(t1) * .45, aus(t1), z1), (-dick(t1) * .45, aus(t1), z1)], 'putz')
        N.flaeche([(dick(t0), 1.9, z0), (-dick(t0), 1.9, z0), (-dick(t1), 1.9, z1), (dick(t1), 1.9, z1)], 'putz')
    d, a = dick(1.), aus(1.)
    N.flaeche([(-d * .45, a, 24.), (d * .45, a, 24.), (d, 1.9, 24.), (-d, 1.9, 24.)], 'putz')
    if st < 2:  # Fächerrippen auf der Flanke
        for k in range((9, 5)[st]):
            t = (k + .6) / ((9, 5)[st] + .8)
            z1 = 5.6 + 15.5 * t
            t1 = (z1 - 5.3) / 18.7
            z0 = z1 - 3.6 * (1 - .4 * t)
            t0 = max(0., (z0 - 5.3) / 18.7)
            for s in (-1, 1):
                _rohr(N, (s * (dick(t0) * .97 + .01), 1.2, max(z0, 5.35)), (s * dick(t1) * .47, aus(t1) + .1, z1), .075, 3, 'grund')
    # Zierleiste an der Innenkante, drei Viertel so hoch, mit kleinen Schuppen
    for b, y0, y1, z0, z1 in ((.62, 1.9, 2.75, 5.3, 17.6), (.42, 1.9, 2.5, 17.6, 18.5)):
        N.quader(-b, y0, z0, b, y1, z1, 'putz', ohne='u')
    if st == 0:
        for k in range(26):
            z = 5.6 + 12. * k / 26
            N.quader(-.36, 2.75, z, .36, 2.92, z + .3, 'grund', ohne='')


def _demokratie(M, st):
    N = M.netz('demokratie%d' % st)
    G0 = Gestellt(N, 0., 0., ACHSE)
    n = (48, 28, 16)[st]
    prof = [(21.5, UNTEN), (21.5, .32), (17.2, .34)]
    for i in range((6, 3, 2)[st]):
        m = (6, 3, 2)[st]
        prof += [(16.8 - 5.4 * i / m, .34 + 2.1 * i / m), (16.8 - 5.4 * i / m, .34 + 2.1 * (i + 1) / m)]
    N.dreh(prof + [(0., 2.44)], 'stufen', n=n, zu=False)
    for k in range(4):
        w = 45. + 90. * k
        a = math.radians(w)
        _schwinge(Gestellt(G0, math.sin(a) * 15.8, -math.cos(a) * 15.8, w), st)
    # Türmchen: runder Bau mit sechs roten Türen, geschwungenen Rippen und Kuppel, darauf goldene Schalen mit der Verfassung
    k = (24, 16, 8)[st]
    G0.dreh([(3.7, 2.4), (3.7, 3.1), (3.2, 3.15), (3.2, 6.6), (3.45, 6.7), (3.45, 7.0), (3.1, 7.1), (2.95, 7.9), (2.4, 9.0), (1.4, 9.8), (1.15, 9.9), (1.15, 10.4)], 'putz', n=k, zu=False)
    for i in range(6 if st < 2 else 0):
        a = math.pi / 3 * i
        c, s = math.cos(a), math.sin(a)
        P = lambda u, r, z: (c * r - s * u, s * r + c * u, z)
        G0.flaeche([P(-.62, 3.22, 3.1), P(.62, 3.22, 3.1), P(.62, 3.22, 5.3), P(0., 3.24, 5.75), P(-.62, 3.22, 5.3)], 'tuer')
        c, s = math.cos(a + math.pi / 6), math.sin(a + math.pi / 6)
        prof = [(4.15, 2.5), (4.15, 5.4), (3.95, 7.2), (3.2, 8.9), (2.2, 9.9), (1.2, 10.3)]
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            for q in (-.28, .28):
                A = [P(q, r0 - .9, z0), P(q, r0, z0), P(q, r1, z1), P(q, r1 - .9, z1)]
                G0.flaeche(A if q < 0 else A[::-1], 'putz')
            G0.flaeche([P(-.28, r0, z0), P(.28, r0, z0), P(.28, r1, z1), P(-.28, r1, z1)], 'putz')
    G0.dreh([(1.15, 10.4), (1.35, 10.6), (.55, 10.95), (.42, 11.4), (1.0, 11.9), (1.75, 12.35), (1.8, 12.5), (.5, 12.52), (.42, 12.8), (.95, 13.1), (1.0, 13.25), (0., 13.3)], 'gold', n=k, zu=False)
    G0.quader(-.55, -.28, 13.25, .55, .28, 13.55, 'gold', ohne='u')
    if st < 2:  # Kanonenrohre als Poller mit Kette rund um den Platz
        z = 75 if st == 0 else 36
        for i in range(z):
            a = 2 * math.pi * i / z
            x, y = math.cos(a) * 21., math.sin(a) * 21.
            N.dreh([(.17, .3), (.13, .95), (.19, 1.0), (.17, 1.1), (0., 1.12)], 'eisen', n=(6, 4)[st], mitte=(x, y), zu=False)
            if st == 0:
                b = 2 * math.pi * (i + 1) / z
                m = (a + b) / 2
                q = (math.cos(m) * 21., math.sin(m) * 21., .55)
                _rohr(N, (x, y, .85), q, .03, 3, 'eisen')
                _rohr(N, q, (math.cos(b) * 21., math.sin(b) * 21., .85), .03, 3, 'eisen')
    return N


def demokratie(lib, aus):
    M = MalA('democracy-monument', lib, aus, name='Denkmal der Demokratie', gross=2.5, atlas=(2048, 1024, 512))
    Z = dict(einfarbig=True, schmutz=.25, var=.06, streifen=.35, patina=0., kante=.01, rau=.95, dreck=(.26, .21, .14))
    M.foto('putz', 'plastered_wall', 3., hell=.56, farbe=(1.07, 1., .78), dichte=.9, **Z)
    M.foto('relief', 'plastered_wall', 3., hell=.55, farbe=(1.05, 1., .88), dichte=1.2, **Z)
    M.foto('grund', 'plastered_wall', 3., hell=.44, farbe=(1.06, 1., .80), dichte=.8, **Z)
    M.foto('stufen', 'asien_haustein', 4., einfarbig=True, hell=.40, farbe=(1.08, 1., .84), rau=.95, schmutz=.35, var=.08, streifen=.05, moos=0, kante=0, dichte=.7)
    M.farbton('tuer', (.30, .060, .045), rau=.6, schmutz=.2, var=.08, streifen=.05, kante=0., dichte=1.)
    M.farbton('gold', (.62, .36, .085), rau=.35, schmutz=.2, var=.08, streifen=.05, kante=.004, dichte=1., dreck=(.16, .08, .02))
    M.farbton('eisen', (.030, .030, .032), rau=.6, schmutz=.2, var=.1, streifen=0., kante=0., dichte=.3)
    for st in (0, 1, 2):
        M.stufe(st, _demokratie(M, st), kaefig=(.12, .4, 1.)[st])
    w = welt(*DEMO)
    M.fertig(*DEMO, wikidata='Q1185640', name_lokal='อนุสาวรีย์ประชาธิปไตย', deckt=['democracy-monument'], sicht=4000, grund=_kreis(w, 0., 0., 23.), hoehe=7.6, eben=[grund_eben(_kreis(w, 0., 0., 30.), 7.6), STREIFEN['bk_allee']])


# ---------- Festung Mahakan ----------
MAHAKAN = (13.755590, 100.505520, 0.)
FORT = [(-18.9, 8.6), (-16.0, -9.3), (-4.5, -16.3), (8.5, -15.6), (19.1, -4.7), (17.8, 14.3), (4.3, 23.3), (-9.2, 20.6)]


def _innen(P, d):
    m = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
    r = []
    for p in P:
        l = math.dist(p, m)
        r.append((m[0] + (p[0] - m[0]) * (l - d) / l, m[1] + (p[1] - m[1]) * (l - d) / l))
    return r


def _ring(N, P, z0, z1, boesch, st, mat='weiss'):
    """Mauerring mit geböschter Wand, Fuß- und Kronengesims"""
    Q = _innen(P, boesch)
    n = len(P)
    for i in range(n):
        j = (i + 1) % n
        N.flaeche([(*P[i], z0), (*P[j], z0), (*Q[j], z1), (*Q[i], z1)], mat)
    if st < 2:
        A = _innen(Q, -.22)
        for u, o, B in ((z1 - .35, z1, A),):
            for i in range(n):
                j = (i + 1) % n
                N.flaeche([(*B[i], u), (*B[j], u), (*B[j], o), (*B[i], o)], mat)
                N.flaeche([(*Q[i], u), (*Q[j], u), (*B[j], u), (*B[i], u)], mat)
                N.flaeche([(*B[i], o), (*B[j], o), (*Q[j], o), (*Q[i], o)], mat)
    return Q


def _zinnen(N, P, z, h, breit, luft, d, st):
    """Wuchtige Zinnenblöcke mit schräger Oberseite"""
    for a, b in kanten(P):
        F, L = rahmen(a, b)
        n = max(1, round((L + luft) / (breit + luft)))
        t = (L - .1) / n
        for k in range(n):
            u, q = -L / 2 + .05 + t * (k + .5), (t - luft) / 2
            X = lambda x, v, zz: (F[0] - F[3] * (u + x) + F[2] * v, F[1] + F[2] * (u + x) + F[3] * v, zz)
            A = [X(-q, 0., z), X(q, 0., z), X(q, -.12, z + h * .78), X(-q, -.12, z + h * .78)]
            B = [X(-q, -d, z), X(q, -d, z), X(q, -d + .1, z + h), X(-q, -d + .1, z + h)]
            for f in (A, B[::-1], [A[1], B[1], B[2], A[2]], [B[0], A[0], A[3], B[3]], [A[3], A[2], B[2], B[3]]):
                N.flaeche(f, 'weiss')


def _mahakan(M, st):
    N = M.netz('mahakan%d' % st)
    Q = _ring(N, FORT, UNTEN, 3.4, .55, st)
    N.flaeche([(*p, 3.35) for p in Q], 'pflaster')
    _zinnen(N, Q, 3.4, 2.5, 4.4, 1.1, 1.5, st)
    P2 = _innen(FORT, 7.2)
    Q2 = _ring(N, P2, 3.3, 7.4, .25, st)
    N.flaeche([(*p, 7.35) for p in Q2], 'pflaster')
    _zinnen(N, Q2, 7.4, 1.35, 2.0, .7, .7, st)
    x, y = sum(p[0] for p in FORT) / 8, sum(p[1] for p in FORT) / 8
    um = [(math.cos(math.pi / 4 * (k + .5)) / math.cos(math.pi / 8), math.sin(math.pi / 4 * (k + .5)) / math.cos(math.pi / 8)) for k in range(8)]
    loft(N, x, y, [(3.6, 7.3, 'weiss'), (3.45, 10.3, 'weiss'), (3.75, 10.45, 'weiss'), (3.75, 10.75, 'weiss'), (3.3, 10.8, 'weiss')], um)
    loft(N, x, y, [(2.9, 10.8, 'dunkel'), (2.9, 12.2, 'dunkel')], um, False)
    if st < 2:
        for a, b in um:
            _rohr(N, (x + a * 3.05, y + b * 3.05, 10.8), (x + a * 3.05, y + b * 3.05, 12.2), .2, 4, 'weiss')
    loft(N, x, y, [(2.85, 12.15, 'holz'), (4.35, 12.0, 'holz'), (4.35, 12.2, 'holz'), (3.2, 13.0, 'weiss'), (1.9, 13.6, 'weiss'), (.9, 14.0, 'weiss'), (.55, 14.2, 'weiss'), (.45, 14.6, 'weiss'), (.0, 15.1, 'weiss')], um, False)
    if st == 0:
        for (px, py), w in (((8.4, -10.8), -60.), ((14.4, -5.1), -40.), ((8.2, 18.4), 55.), ((-2.8, 20.5), 95.), ((-9.3, 18.1), 120.)):  # Kanonen zwischen den Zinnen
            a = math.radians(w)
            l = math.hypot(px, py - 2.)
            m = min(1., 14.2 / l)
            px, py = px * m, 2. + (py - 2.) * m
            _rohr(N, (px - math.cos(a) * 1.2, py - math.sin(a) * 1.2, 4.1), (px + math.cos(a) * 1.2, py + math.sin(a) * 1.2, 4.35), .24, 7, 'eisen')
    return N


def mahakan(lib, aus):
    M = MalA('mahakan-fort', lib, aus, name='Festung Mahakan', gross=3., atlas=(2048, 1024, 512))
    M.foto('weiss', 'plastered_wall', 3., einfarbig=True, hell=.68, farbe=(1., 1., .985), rau=.95, schmutz=.22, var=.05, streifen=.40, patina=0., kante=.01, dichte=.8, dreck=(.30, .29, .26))
    M.foto('pflaster', 'plastered_wall', 3., einfarbig=True, hell=.22, farbe=(1.35, .95, .75), rau=1., schmutz=.4, var=.12, streifen=0., patina=0., kante=0., dichte=.4)
    M.farbton('holz', (.16, .045, .032), rau=.75, schmutz=.2, var=.1, streifen=.1, kante=0., dichte=.8)
    M.farbton('dunkel', (.05, .035, .03), rau=.9, schmutz=0., var=.1, streifen=0., kante=0., dichte=.3)
    M.farbton('eisen', (.030, .030, .032), rau=.6, schmutz=.2, var=.1, streifen=0., kante=0., dichte=.3)
    for st in (0, 1, 2):
        M.stufe(st, _mahakan(M, st), kaefig=(.12, .4, 1.)[st])
    w = welt(*MAHAKAN)
    M.fertig(*MAHAKAN, wikidata='Q13015900', name_lokal='ป้อมมหากาฬ', deckt=['mahakan-fort'], sicht=2500, hoehe=7.6, eben=grund_eben([w(*p) for p in _innen(FORT, -1.)], 7.6, 3., 20.), grund=[w(*p) for p in _innen(FORT, -1.)])


# ---------- Loha Prasat ----------
LOHA = (13.754837, 100.504207, 0.)
LDREH = 15.  # Grundriss steht 15 Grad gegen den Uhrzeigersinn gedreht


def _spitze(N, st, x, y, z, h, w):
    """Goldenes Türmchen (Mondop): Kammer mit vier Giebeln, gestaffeltes Dach mit Zacken, lange Nadel"""
    if st > 2:  # ferne Fassung: nur der Umriss
        loft(N, x, y, [(w * .72, z, 'weiss'), (w * .72, z + h * .21, 'gold'), (w * 1.04, z + h * .215, 'gold'), (w * .2, z + h * .54, 'gold'), (0., z + h, 'gold')], [(1, -1), (1, 1), (-1, 1), (-1, -1)], False)
        return
    um = redent(1., 1) if st < 2 else [(1, -1), (1, 1), (-1, 1), (-1, -1)]
    N.quader(x - w * .72, y - w * .72, z, x + w * .72, y + w * .72, z + h * .22, 'weiss', ohne='uo')
    if st == 0:
        for nx, ny in VORN:  # Bogennischen und Giebelzacken
            P = lambda u, d, zz: (x + nx * (w * .72 + d) - ny * u, y + ny * (w * .72 + d) + nx * u, zz)
            N.flaeche([P(-w * .30, .02, z), P(w * .30, .02, z), P(w * .30, .02, z + h * .13), P(0., .02, z + h * .18), P(-w * .30, .02, z + h * .13)], 'dunkel')
            N.flaeche([P(-w * .75, .16, z + h * .17), P(w * .75, .16, z + h * .17), P(0., .10, z + h * .40)], 'gold')
    prof = [(w * .70, z + h * .205, 'gold')] if st == 0 else []
    ran = (4, 3, 2)[st]
    for i in range(ran):
        a, b = i / ran, (i + 1) / ran
        f = lambda t: w * (1.04 - .84 * t ** .85)
        za, zb = z + h * (.21 + .33 * a), z + h * (.21 + .33 * b)
        prof += [(f(a), za, 'gold'), (f(a) * .92, za + (zb - za) * .42, 'gold'), (f(b) * .92, za + (zb - za) * .62, 'gold')]
    prof.append((w * .19, z + h * .54, 'gold'))
    loft(N, x, y, prof, um, True)
    if st == 0:
        for i in range(3):  # aufgebogene Ecken je Rang
            f, zz = w * (1.06 - .84 * (i / 4) ** .85), z + h * (.21 + .33 * i / 4)
            for a in (-1, 1):
                for b in (-1, 1):
                    p, q, s = (x + a * f * .97, y + b * f * .72, zz + .02), (x + a * f * .72, y + b * f * .97, zz + .02), (x + a * f * 1.10, y + b * f * 1.10, zz + h * .075)
                    N.flaeche([p, q, s], 'gold')
                    N.flaeche([q, p, s], 'gold')
    N.dreh([(w * .20, z + h * .54)] + [(r, zz) for r, zz in ringspitze(z + h * .54, z + h, w * .17, (5, 3, 1)[st])], 'gold', n=(8, 6, 4)[st], mitte=(x, y), zu=False)


def _geschoss(N, st, w, z0, z1, achsen):
    """Weißes Geschoss mit Pfeilern, Bogennischen und Gesims; w halbe Breite"""
    N.quader(-w, -w, z0, w, w, z1, 'weiss', ohne='uo')
    N.flaeche([(w, -w, z1), (w, w, z1), (-w, w, z1), (-w, -w, z1)], 'boden')
    h = z1 - z0 if z0 >= 0 else z1
    zu = max(z0, 0.)
    if st == 2:
        return
    for nx, ny in VORN:
        F = (nx * w, ny * w, nx, ny)
        for z, t, v in ((zu, h * .07, .22), (z1 - h * .13, h * .05, .18), (z1 - h * .05, h * .05, .38)):
            quaderz(N, F, -w - v, w + v, 0., v, z, z + t, 'weiss', 'h')
        for k in range(achsen):
            u = -w + 2 * w * (k + .5) / achsen
            b = w / achsen * .52
            P = lambda q, v, zz: (F[0] - ny * (u + q) + nx * v, F[1] + nx * (u + q) + ny * v, zz)
            zt = zu + h * .10
            N.flaeche([P(-b, .02, zt), P(b, .02, zt), P(b, .02, zt + h * .46), P(b * .6, .02, zt + h * .58), P(0., .02, zt + h * .64), P(-b * .6, .02, zt + h * .58), P(-b, .02, zt + h * .46)], 'dunkel')
            if st == 0:
                e = u + w / achsen
                if k < achsen - 1:
                    quaderz(N, F, e - .22, e + .22, 0., .20, zu, z1 - h * .13, 'weiss', 'uho')


def _loha(M, st):
    N = M.netz('loha%d' % st)
    G = Gestellt(N, 0., 0., LDREH)
    _geschoss(G, st, 19.4, UNTEN, 6.2, 9)
    _geschoss(G, st, 13.4, 6.2, 12.2, 7)
    _geschoss(G, st, 8.6, 12.2, 15.6, 5)
    _geschoss(G, st, 3.9, 15.6, 22.6, 3)
    for r, z, n, h, w in ((17.1, 6.2, 7, 8.6, 1.75), (11.5, 12.2, 4, 8.0, 1.6)):  # 24 und 12 Spitzen auf dem Rand der Geschosse
        t = [-r + 2 * r * k / (n - 1) for k in range(n)]
        for x, y in [(a, -r) for a in t] + [(a, r) for a in t] + [(-r, a) for a in t[1:-1]] + [(r, a) for a in t[1:-1]]:
            _spitze(G, st + (st > 0), x, y, z, h, w)
    for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):  # vier kleine Ecktürmchen am Turmfuß
        if st < 2:
            _spitze(G, 0 if st == 0 else 3, a * 6.6, b * 6.6, 15.6, 4.6, .9)
    _spitze(G, st, 0., 0., 22.6, 13.4, 3.6)
    # Halle mit gestaffeltem Dach östlich daneben (Wat Ratchanatdaram)
    _halle(N, st, 46.5, -7., -15., 8.0, 15.6, 7.0, 9.4, (6.2, 2.0, -.8), feld='orange')
    # weiße Hofmauer
    W = [(-17.6, 33.), (5.6, 26.8), (29.5, 20.4), (15.2, -32.4), (-31.9, -19.8)]
    if st < 2:
        for a, b in zip(W[::-1], W[::-1][1:] + W[-1:]):
            F, L = rahmen(b, a)
            quaderz(N, F, -L / 2, L / 2, -.5, 0., UNTEN, 1.7, 'weiss', 'u')
    return N


def loha(lib, aus):
    M = MalA('loha-prasat', lib, aus, name='Loha Prasat, Wat Ratchanatdaram', gross=3., atlas=(2048, 1024, 1024))
    thaifarben(M)
    M.foto('weiss', 'plastered_wall', 3., einfarbig=True, hell=.66, farbe=(1.01, 1., .97), rau=.95, schmutz=.20, var=.05, streifen=.30, patina=0., kante=.01, dichte=.6, dreck=(.30, .28, .25))
    M.farbton('boden', (.40, .37, .33), rau=.9, schmutz=.3, var=.1, streifen=0., kante=0., dichte=.3)
    for st in (0, 1, 2):
        M.stufe(st, _loha(M, st), kaefig=(.12, .4, 1.)[st])
    w = welt(*LOHA)
    r = [(-30., -20.), (17., -34.), (60., -28.), (64., 8.), (31., 22.), (-19., 35.)]
    M.fertig(*LOHA, wikidata='Q2749459', name_lokal='โลหะปราสาท', deckt=['loha-prasat', 'wat-ratchanatdaram'], sicht=3500, front=15., hoehe=7.6, eben=grund_eben([w(*p) for p in r], 7.6), grund=[w(*p) for p in r])


# ---------- Goldener Berg ----------
SAKET = (13.753850, 100.506695, 0.)  # Mitte des Chedi
SDREH, SBODEN = 6.3, 7.6
SOCKEL = [(-25.9, 10.), (-18.3, 17.3), (-11.4, 22.5), (8.8, 25.2), (14.6, 22.9), (19.5, 20.6), (23.8, 16.9), (27.3, 14.2), (28.8, 2.1), (27.9, -6.9), (25., -13.1), (18.1, -20.), (-11.3, -23.), (-17.1, -18.6), (-27.2, -18.2), (-28.7, -7.3), (-29.6, -.9), (-28.3, 4.8)]
# Weg der Strecke den Berg hinauf (Karte): x, y, Höhe über dem Fuß
STIEG = [(4.4, 63., 0.), (14.4, 58., .4), (18.4, 48., 5.2), (23.4, 37., 10.8), (25.4, 26., 15.8), (21.4, 16., 20.6), (19.4, 4., 25.8), (17.4, -7., 30.6), (15.6, -16.4, 34.6), (9., -17.4, 37.), (.4, -16.8, 39.6), (-5.6, -14.6, 41.2), (-8.4, -7., 42.4), (-8.4, 4., 42.4)]
STUFENBREIT = 3.4


def _saket(M, st):
    N = M.netz('saket%d' % st)
    n = (36, 20, 12)[st]
    huelle = lambda a: 27. + 2. * math.cos(2 * a)
    # Kegel aus Mauerwerk: unten weit, oben fast senkrecht (Foto von Südwesten)
    pr = [(1.02, UNTEN), (1.0, 3.), (.93, 9.), (.84, 14.), (.735, 19.), (.655, 24.), (.60, 29.), (.575, 34.6)]
    if st == 2:
        pr = pr[::2] + pr[-1:]
    br = N.mal.mats['wand']['breite']
    P = lambda i, f: (math.cos(2 * math.pi * i / n) * huelle(2 * math.pi * i / n) * f, math.sin(2 * math.pi * i / n) * huelle(2 * math.pi * i / n) * f * .94)
    for (f0, z0), (f1, z1) in zip(pr, pr[1:]):
        for i in range(n):
            u = [2 * math.pi * 27. * (i + e) / n * .75 / br for e in (0, 1)]
            N.flaeche([(*P(i, f0), z0), (*P(i + 1, f0), z0), (*P(i + 1, f1), z1), (*P(i, f1), z1)], 'wand', uv=[(u[0], z0 / br), (u[1], z0 / br), (u[1], z1 / br), (u[0], z1 / br)])
    N.flaeche([(*P(i, pr[-1][0]), 34.6) for i in range(n)], 'boden')
    # bewachsener Fuß: Böschung mit Büschen, nach außen flach
    z = lambda k: math.sin(k * 127.1 + 3.7) * 43758.5453 % 1
    m = (40, 22, 12)[st]
    hang = lambda r: max(-.5, (47. - r) * .52)
    R_ = (48.5, 42., 36., 30., 24.) if st < 2 else (48.5, 36., 24.)
    for a, b in zip(R_, R_[1:]):
        for i in range(m):
            W = [2 * math.pi * (i + e) / m for e in (0, 1)]
            H = lambda r, k, j: hang(r) + (1.6 * z(j * 31 + (k % m)) - .5 if 25 < r < 48 else 0.)
            f = [(math.cos(W[0]) * a, math.sin(W[0]) * a, H(a, i, int(a))), (math.cos(W[1]) * a, math.sin(W[1]) * a, H(a, i + 1, int(a))), (math.cos(W[1]) * b, math.sin(W[1]) * b, H(b, i + 1, int(b))), (math.cos(W[0]) * b, math.sin(W[0]) * b, H(b, i, int(b)))]
            if a == R_[0]:
                f[0], f[1] = (*f[0][:2], -1.6), (*f[1][:2], -1.6)
            N.flaeche(f, 'hang')
    weg = [p[:2] for p in STIEG]
    frei = lambda x, y, r: min(math.dist((x, y), (p[0] + (q[0] - p[0]) * t / 6, p[1] + (q[1] - p[1]) * t / 6)) for p, q in zip(weg, weg[1:]) for t in range(7)) > r + 3.2
    for k in range((110, 25, 34)[st]):  # Baumkronen und Büsche am Hang
        a, r = 2 * math.pi * z(k), 27. + 19. * z(k + 300) ** .8
        g = (2.4 + 2.2 * z(k + 600)) * (1., 1.15, 1.6)[st]
        x, y = math.cos(a) * r, math.sin(a) * r
        if not frei(x, y, g):
            continue
        zz = max(0., hang(r)) + g * .75
        for e in range((4, 2, 1)[st]):  # Krone aus mehreren Ballen, sonst sieht sie wie ein Ball aus
            v = 2 * math.pi * (z(k + 40 * e) + e / 4)
            q = g * (1. if st == 2 else .82 if e == 0 else .40 + .25 * z(k * 3 + e))
            X, Y, Z = x + math.cos(v) * g * .62 * (e > 0), y + math.sin(v) * g * .62 * (e > 0), zz + g * (.15 if e == 0 else -.30 + .65 * z(k * 5 + e))
            N.dreh([(0., Z - q * .8), (q * .84, Z - q * .42), (q, Z + q * .06), (q * .72, Z + q * .60), (0., Z + q * .92)], 'laub', n=(7, 5, 4)[st], mitte=(X, Y), zu=False)
    # Treppe: Rampe mit Stufen auf eigenem Unterbau, beidseits weiße Brüstung mit Docken (Foto von der Treppe)
    b = STUFENBREIT / 2
    L, Rr = [], []
    for i, p in enumerate(STIEG):
        q0, q1 = STIEG[max(0, i - 1)], STIEG[min(len(STIEG) - 1, i + 1)]
        dx, dy = q1[0] - q0[0], q1[1] - q0[1]
        l = math.hypot(dx, dy)
        L.append((p[0] - dy / l * b, p[1] + dx / l * b)), Rr.append((p[0] + dy / l * b, p[1] - dx / l * b))
    for i in range(1, len(STIEG) - 1):
        z0, z1 = STIEG[i][2], STIEG[i + 1][2]
        k = max(1, round((z1 - z0) / .34)) if st < 2 else 1
        X = lambda S_, f: (S_[i][0] + (S_[i + 1][0] - S_[i][0]) * f, S_[i][1] + (S_[i + 1][1] - S_[i][1]) * f)
        for s in range(k):
            f0, f1 = s / k, (s + 1) / k
            u, o = z0 + (z1 - z0) * f0, z0 + (z1 - z0) * f1
            if st < 2:
                N.flaeche([(*X(L, f0), u), (*X(Rr, f0), u), (*X(Rr, f0), o), (*X(L, f0), o)], 'kante')
                N.flaeche([(*X(L, f0), o), (*X(Rr, f0), o), (*X(Rr, f1), o), (*X(L, f1), o)], 'stufe')
            else:
                N.flaeche([(*X(L, f0), u), (*X(Rr, f0), u), (*X(Rr, f1), o), (*X(L, f1), o)], 'stufe')
        for S_, seite in ((Rr, 1), (L, -1)):  # Wangen bis in den Hang, Brüstung darüber
            if i >= len(STIEG) - 4 and seite < 0:
                pass
            d = [(S_[i][0] - STIEG[i][0]) / b, (S_[i][1] - STIEG[i][1]) / b]
            e = [(S_[i + 1][0] - STIEG[i + 1][0]) / b, (S_[i + 1][1] - STIEG[i + 1][1]) / b]
            A0, B0 = S_[i], S_[i + 1]
            A1, B1 = (A0[0] + d[0] * .35, A0[1] + d[1] * .35), (B0[0] + e[0] * .35, B0[1] + e[1] * .35)
            tief = lambda zz, p: max(UNTEN, min(zz - 14., (47. - math.hypot(*p)) * .52 - 3.))  # bis in den Hang, sonst hängt die Wange über dem Kegel in der Luft
            F = lambda f, mat, **kw: N.flaeche(f if seite > 0 else f[::-1], mat, **{q: v if seite > 0 else v[::-1] for q, v in kw.items()})
            z2, z3 = (.38, .98) if st < 2 else (1.12, 1.12)
            F([(*A1, tief(z0, A1)), (*B1, tief(z1, B1)), (*B1, z1 + z2), (*A1, z0 + z2)], 'wange')
            F([(*B0, z1 - .4), (*A0, z0 - .4), (*A0, z0 + z2), (*B0, z1 + z2)], 'wange')
            F([(*A1, z0 + z2), (*B1, z1 + z2), (*B0, z1 + z2), (*A0, z0 + z2)], 'wange')
            if st == 2:
                continue
            l = math.dist(A0, B0) / .6
            c = lambda S0, S1, f: (S0[0] + (S1[0] - S0[0]) * f, S0[1] + (S1[1] - S0[1]) * f)
            for f in (.25, .75) if st == 0 else (.5,):  # Docken: durchbrochene Fläche zwischen Sockel und Handlauf
                F([(*c(A0, A1, f), z0 + z2), (*c(B0, B1, f), z1 + z2), (*c(B0, B1, f), z1 + z3), (*c(A0, A1, f), z0 + z3)], 'docke', uv=[(0, 0), (l, 0), (l, 1), (0, 1)])
            A2, B2, A3, B3 = c(A0, A1, 1.15), c(B0, B1, 1.15), c(A0, A1, -.15), c(B0, B1, -.15)
            F([(*A2, z0 + z3), (*B2, z1 + z3), (*B2, z1 + 1.14), (*A2, z0 + 1.14)], 'wange')
            F([(*A2, z0 + 1.14), (*B2, z1 + 1.14), (*B3, z1 + 1.14), (*A3, z0 + 1.14)], 'wange')
            F([(*B3, z1 + z3), (*A3, z0 + z3), (*A3, z0 + 1.14), (*B3, z1 + 1.14)], 'wange')
            P_ = lambda f, a_: ((A0[0] + (B0[0] - A0[0]) * f) + (d[0] + (e[0] - d[0]) * f) * a_, (A0[1] + (B0[1] - A0[1]) * f) + (d[1] + (e[1] - d[1]) * f) * a_, z0 + (z1 - z0) * f)
            for f in ((0., .5) if math.dist(A0, B0) > 7 else (0.,)) if st == 0 else (0.,):  # Pfosten
                x, y, h = P_(f, .175)
                N.quader(x - .24, y - .24, h - .3, x + .24, y + .24, h + 1.34, 'wange', ohne='u')
            if seite < 0 and i <= 5 or seite > 0 and i <= 3:  # Bäume und Büsche dicht an der Brüstung, vom Hang herauf, ungleich hoch
                m_ = max(1, round(math.dist(A0, B0) / (3.2, 4.6)[st]))
                for q_ in range(m_):
                    g = 1.7 + 1.1 * z(i * 23 + q_)
                    x, y, h = P_((q_ + .25 + .5 * z(i * 7 + q_)) / m_, .65 + g + 1.2 * z(i * 17 + q_))
                    u_, o_ = max(0., hang(math.hypot(x, y))) - .5, h + (.5 + 1.6 * z(i * 29 + q_)) * (.45 if i in (4, 5) else 1.)
                    if o_ - u_ < 2.:
                        o_ = u_ + 2.
                    H_ = o_ - u_
                    N.dreh([(.22 if H_ > 4.5 else g * .6, u_), (.2 if H_ > 4.5 else g * .7, u_ + max(.2, H_ - 4.2)), (g * .95, max(u_ + .4, o_ - 3.1)), (g * 1.05, o_ - 1.7), (g * .85, o_ - .6), (0., o_)] if st == 0 else [(.4 if H_ > 4.5 else g * .8, u_), (g * 1.1, o_ - 1.7), (g * .7, o_ - .4), (0., o_)], 'laub', n=(7, 5)[st], mitte=(x, y), zu=False)
                    if st == 0:
                        N.dreh([(0., o_ - 1.6), (g * .6, o_ - 1.0), (g * .5, o_ - .2), (0., o_ + .35)], 'laub', n=6, mitte=(x + g * .9 * (z(q_ + 5) - .5), y + g * .9 * (z(q_ + 9) - .5)), zu=False)
            if seite < 0 and i in (4, 5):  # Glockenreihe unter rotem Balken
                m_ = round(math.dist(A0, B0) / 2.6)
                for q_ in range(m_ + 1):
                    x, y, h = P_(q_ / m_, .42)
                    N.quader(x - .07, y - .07, h - .5, x + .07, y + .07, h + 2.45, 'rot', ohne='u')
                a_, b_ = P_(0., .42), P_(1., .42)
                for z4, z5, w_ in ((2.35, 2.55, .09),):
                    for sg in (1, -1):
                        o_ = (d[0] * w_ * sg, d[1] * w_ * sg)
                        f = [(a_[0] + o_[0], a_[1] + o_[1], a_[2] + z4), (b_[0] + o_[0], b_[1] + o_[1], b_[2] + z4), (b_[0] + o_[0], b_[1] + o_[1], b_[2] + z5), (a_[0] + o_[0], a_[1] + o_[1], a_[2] + z5)]
                        F(f if sg > 0 else f[::-1], 'rot')
                    F([(a_[0] + d[0] * w_, a_[1] + d[1] * w_, a_[2] + z5), (b_[0] + d[0] * w_, b_[1] + d[1] * w_, b_[2] + z5), (b_[0] - d[0] * w_, b_[1] - d[1] * w_, b_[2] + z5), (a_[0] - d[0] * w_, a_[1] - d[1] * w_, a_[2] + z5)], 'rot')
                g_ = m_ * (4, 2)[st]
                for q_ in range(g_):
                    x, y, h = P_((q_ + .5) / g_, .42)
                    N.dreh([(0., h + 1.66), (.21, h + 1.62), (.17, h + 1.80), (.15, h + 2.02), (.07, h + 2.14), (.03, h + 2.36)] if st == 0 else [(.22, h + 1.62), (.16, h + 2.0), (.03, h + 2.36)], 'gold' if q_ % 4 == 1 else 'bronze', n=(8, 5)[st], mitte=(x, y), zu=False)
    # Tempelbau auf der Kuppe: zwei Fensterbänder in Blau, Gesimse, Dachterrasse mit Brüstung
    G = Gestellt(N, 0., 0., SDREH)
    w = 12.9
    G.quader(-w, -w, 19., w, w, 42.4, 'wand', ohne='uo')
    G.flaeche([(w, -w, 42.4), (w, w, 42.4), (-w, w, 42.4), (-w, -w, 42.4)], 'boden')
    offen = {0: (-9.6, -3.2)}  # Süden: hier kommt die Treppe an
    for s, (nx, ny) in enumerate(VORN):
        F = (nx * w, ny * w, nx, ny)
        if st < 2:
            for zz, t, v in ((34.6, .5, .5), (39.9, .3, .3), (41.7, .7, .55)):
                quaderz(G, F, -w - v, w + v, 0., v, zz, zz + t, 'blau' if zz > 39.5 and zz < 41 else 'wand', 'h')
            for k in range(7):
                u = -w + 2 * w * (k + .5) / 7
                quaderz(G, F, u - .95, u + .95, 0., .10, 36.2, 39.0, 'blau', 'h')
                quaderz(G, F, u - .72, u + .72, .02, .13, 36.45, 38.8, 'fenster', 'h')
                if st == 0:
                    quaderz(G, F, u - w / 7 - .18, u - w / 7 + .18, 0., .16, 35.1, 41.7, 'wand', 'uho')
        A = [(-w, w)] if s not in offen else [(-w, offen[s][0]), (offen[s][1], w)]
        for u0, u1 in A:  # Brüstung mit Docken
            quaderz(G, F, u0, u1, -.35, 0., 42.4, 42.75, 'wand', 'u')
            quaderz(G, F, u0, u1, -.4, .06, 43.35, 43.55, 'blau', '')
            j = max(1, round((u1 - u0) / (.55, 3.2, 6.)[st]))
            for k in range(j + 1):
                u = u0 + .1 + (u1 - u0 - .2) * k / j
                quaderz(G, F, u - .10, u + .10, -.27, -.07, 42.75, 43.35, 'wand', 'uo')
    for a in (-1, 1):
        for b_ in (-1, 1):
            G.quader(a * 11.4 - 1., b_ * 11.4 - 1., 42.4, a * 11.4 + 1., b_ * 11.4 + 1., 44.6, 'wand', ohne='u')
            G.dreh([(1.05, 44.5), (1.05, 44.9), (.92, 45.), (.92, 45.35), (.72, 45.5), (.62, 46.3), (.52, 46.9), (.30, 47.05), (.36, 47.2), (.34, 47.45)] + ringspitze(47.45, 50.4, .30, (6, 3, 1)[st]) if st < 2 else [(1.05, 44.5), (.62, 46.3), (.3, 47.2), (0., 50.4)], 'gold', n=(12, 6, 4)[st], mitte=(a * 11.4, b_ * 11.4), zu=False)
    G.dreh([(6.4, 42.4), (6.4, 43.1), (6.0, 43.15)], 'wand', n=(32, 20, 10)[st], zu=False)
    chedi(G, 0., 0., 43.1, 20.5, 5.9, st, 'gold', tore=False)
    return N


def saket(lib, aus):
    M = MalA('wat-saket', lib, aus, name='Goldener Berg, Wat Saket', gross=4., atlas=(2048, 1024, 1024))
    thaifarben(M)
    M.foto('wand', 'plastered_wall', 3.4, einfarbig=True, hell=.70, farbe=(1.03, 1., .87), rau=.95, schmutz=.18, var=.05, streifen=.30, patina=0., kante=.01, dichte=.6, dreck=(.30, .26, .19))
    M.farbton('blau', (.26, .40, .52), rau=.7, schmutz=.2, var=.08, streifen=.1, kante=0., dichte=.5)
    M.farbton('fenster', (.035, .040, .045), rau=.3, schmutz=.1, var=.1, streifen=0., kante=0., dichte=.4)
    M.foto('stufe', 'plastered_wall', 3., einfarbig=True, hell=.155, farbe=(2.25, .78, .58), rau=1., schmutz=.2, var=.08, streifen=0., patina=0., kante=0., dichte=1.3)
    M.foto('kante', 'plastered_wall', 3., einfarbig=True, hell=.095, farbe=(2.25, .78, .58), rau=1., schmutz=.2, var=.08, streifen=0., patina=0., kante=0., dichte=3.5)
    W = dict(einfarbig=True, hell=.80, farbe=(1.01, 1., .96), rau=.95, schmutz=.12, var=.03, streifen=.12, patina=0., kante=0., dreck=(.42, .40, .35))
    M.foto('wange', 'plastered_wall', 3., dichte=1.2, **W)
    M.foto('docke', 'plastered_wall', 3., dichte=.6, gitter=(3, .40, .22, .05), **W)
    M.farbton('bronze', (.12, .085, .045), rau=.5, schmutz=.2, var=.1, streifen=0., kante=0., dichte=1.)
    M.foto('hang', 'Moss002', 3.0, einfarbig=True, hell=.075, farbe=(1.0, 1.12, .52), schmutz=.4, var=.35, streifen=0, moos=0, kante=0, dichte=.4, rau=1.)
    M.foto('laub', 'Moss002', 2.0, einfarbig=True, hell=.115, farbe=(.86, 1.15, .45), schmutz=.4, var=.40, streifen=0, moos=0, kante=0, dichte=.4, rau=1.)
    M.farbton('boden', (.36, .30, .25), rau=.9, schmutz=.3, var=.1, streifen=0., kante=0., dichte=.3)
    for st in (0, 1, 2):
        q = _saket(M, st)
        M.stufe(st, q, quelle=[M.objekt(q, 'selbst')] if st == 1 else None, kaefig=(.15, .1, 1.2)[st])  # mittlere Stufe aus sich selbst: ihre Büsche stehen anders als die der nahen und bekämen sonst deren Glocken und Stufen als Flecken ab
    w = welt(*SAKET)
    M.fertig(*SAKET, wikidata='Q839219', name_lokal='พระบรมบรรพต', deckt=['wat-saket', 'phra-borom-baphot'], sicht=6000, licht=[2.7, 2.5, 2.2], ao=.5, grund=_kreis(w, 0., 0., 47.), hoehe=SBODEN, eben=[grund_eben(_kreis(w, 0., 0., 47.), SBODEN, 2., 12.), STREIFEN['bk_berg']],
             bahn=dict(linie=[[*w(x, y), round(SBODEN + z + .05, 2)] for x, y, z in STIEG[1:]], breite=STUFENBREIT - .2, anlauf=10.))


ALLE = {'demokratie': demokratie, 'mahakan': mahakan, 'loha': loha, 'saket': saket}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
