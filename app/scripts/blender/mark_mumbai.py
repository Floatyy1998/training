# Wahrzeichen Mumbai: Art-Deco-Häuser am Marine Drive (vier Bautypen, auf die echten Grundstücke gestellt) und die Ufermauer mit Tetrapoden. Grundstücke aus der Karte (OSM, ODbL), Formen und Farben nach Fotos.
# Achsen: x nach rechts, y nach hinten, z oben, Meter; die Schauseite zeigt nach -y (zur Bucht). Aufruf: blender -b --factory-startup -P mark_mumbai.py -- <Texturensammlung> <Ausgabeordner> <funktion,…>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_streifen import STREIFEN  # noqa: E402
from mark_teile_asien import UNTEN, MalA, arbeite, quaderz, welt  # noqa: E402

# Name, Breite, Länge, Himmelsrichtung der Vorderseite, Breite und Tiefe des Grundrisses (Karte), Bautyp
HAEUSER = [
    ('riviera', 18.929708, 72.822318, 299, 32.9, 28.2, 'b'), ('shalimar', 18.930060, 72.822506, 299, 32.6, 28.8, 'c'), ('oceana', 18.930788, 72.822972, 299, 25.5, 27.5, 'd'), ('hotel-marine-plaza', 18.931166, 72.823097, 294, 33.5, 30.3, 'a'),
    ('st-james-court', 18.931777, 72.823337, 291, 39.4, 26.2, 'c'), ('framroz-court', 18.932151, 72.823479, 290, 37.4, 25.9, 'd'), ('soona-mahal', 18.933171, 72.823850, 287, 39.2, 25.1, 'b'), ('sunder-mahal', 18.933897, 72.824072, 278, 28.9, 29.0, 'a'),
    ('podar-house', 18.934211, 72.824120, 278, 28.3, 24.9, 'c'), ('jyoti-sadan', 18.934694, 72.824276, 278, 29.8, 30.6, 'd'), ('chateau-marine', 18.935517, 72.824419, 278, 28.5, 30.9, 'b'), ('shiv-sadan', 18.935834, 72.824447, 277, 28.6, 29.9, 'c'),
    ('norman-firdaus', 18.936703, 72.824542, 279, 29.8, 28.5, 'a'), ('krishna-mahal', 18.937258, 72.824617, 274, 28.8, 33.5, 'd'), ('keval-mahal', 18.937592, 72.824565, 272, 33.3, 35.8, 'b'), ('kapur-mahal', 18.937961, 72.824578, 272, 30.6, 32.7, 'c'),
    ('zaver-mahal', 18.938348, 72.824584, 269, 32.9, 36.3, 'd'), ('sonawala-building', 18.938762, 72.824550, 265, 29.9, 33.3, 'a'), ('hem-prabha', 18.939137, 72.824536, 264, 30.0, 35.8, 'c'), ('al-jabreya-court', 18.939511, 72.824500, 264, 31.5, 36.8, 'b'),
    ('matruchhaya', 18.939883, 72.824449, 261, 29.1, 34.8, 'd'), ('giri-kunj', 18.940249, 72.824386, 260, 31.1, 36.2, 'a'), ('bharatiya-bhavan', 18.940621, 72.824329, 260, 23.7, 33.0, 'c'), ('al-sabah-court', 18.940990, 72.824257, 258, 32.4, 36.1, 'b'),
    ('seksaria', 18.941359, 72.824175, 256, 30.6, 35.8, 'a'), ('bharat-mahal', 18.941858, 72.824045, 254, 29.1, 36.8, 'd'), ('shri-niketan', 18.942196, 72.823951, 251, 24.9, 36.9, 'c'), ('gobind-mahal', 18.942500, 72.823848, 249, 28.0, 37.0, 'b'),
    ('parijat', 18.942953, 72.823697, 247, 26.0, 36.3, 'a'), ('shanti-niketan', 18.943256, 72.823595, 248, 24.6, 36.9, 'd'), ('meghdoot', 18.943581, 72.823438, 241, 34.2, 36.3, 'c')]

BREIT, TIEF, EG, HOCH, GESCHOSSE = 28.4, 31., 4.1, 3.4, 5
DACH = EG + GESCHOSSE * HOCH


class Umriss:
    """Grundriss mit runden Vorderecken. s = Lauflänge von der Mitte der Vorderseite, nach rechts positiv; bei(s) gibt x, y und Normale"""

    def __init__(self, r, n):
        w, d = BREIT / 2, TIEF / 2
        P = [(0., -d, 0., -1.), (w - r, -d, 0., -1.)]
        P += [(w - r + math.sin(a) * r, -d + r - math.cos(a) * r, math.sin(a), -math.cos(a)) for a in [math.pi / 2 * k / n for k in range(1, n)]]
        P += [(w, -d + r, 1., 0.), (w, d, 1., 0.)]
        self.P, self.s = P, [0.]
        for a, b in zip(P, P[1:]):
            self.s.append(self.s[-1] + math.dist(a[:2], b[:2]))
        self.ecke = (w - r, self.s[-2])  # Anfang und Ende der Rundung
        self.ende = self.s[-1]

    def bei(self, s):
        q = 1 if s >= 0 else -1
        s = min(abs(s), self.ende)
        i = max(1, next(i for i, e in enumerate(self.s) if e >= s - 1e-6))
        a, b = self.P[i - 1], self.P[i]
        t = (s - self.s[i - 1]) / (self.s[i] - self.s[i - 1])
        x, y, nx, ny = (a[k] + (b[k] - a[k]) * t for k in range(4))
        l = math.hypot(nx, ny)
        return q * x, y, q * nx / l, ny / l

    def stueck(self, s0, s1):
        S = sorted({round(e, 4) for e in [s0, s1] + [q * e for e in self.s[1:-1] for q in (1, -1)] if s0 - 1e-6 <= e <= s1 + 1e-6})
        return [self.bei(s) for s in S]


def _band(N, P, v0, v1, z0, z1, mat, ohne='', deck=None):
    """Streifen vor der Wand entlang P, von v0 bis v1 Meter vor der Flucht; ohne: h hinten, u unten, o oben, e Enden"""
    A = [(x + nx * v0, y + ny * v0) for x, y, nx, ny in P]
    B = [(x + nx * v1, y + ny * v1) for x, y, nx, ny in P]
    for i in range(len(P) - 1):
        N.flaeche([(*B[i], z0), (*B[i + 1], z0), (*B[i + 1], z1), (*B[i], z1)], mat)
        if 'o' not in ohne:
            N.flaeche([(*B[i], z1), (*B[i + 1], z1), (*A[i + 1], z1), (*A[i], z1)], deck or mat)
        if 'u' not in ohne:
            N.flaeche([(*A[i], z0), (*A[i + 1], z0), (*B[i + 1], z0), (*B[i], z0)], mat)
        if 'h' not in ohne:
            N.flaeche([(*A[i + 1], z0), (*A[i], z0), (*A[i], z1), (*A[i + 1], z1)], mat)
    if 'e' not in ohne:
        N.flaeche([(*A[0], z0), (*B[0], z0), (*B[0], z1), (*A[0], z1)], mat)
        N.flaeche([(*B[-1], z0), (*A[-1], z0), (*A[-1], z1), (*B[-1], z1)], mat)


def _balkon(N, U, st, s0, s1, z, tief=1.3, bruest='putz', zu=False, band=None):
    """Balkon mit geschlossener Brüstung; zu: später verglast; band: farbiger Streifen an der Brüstung"""
    P = U.stueck(s0, s1)
    _band(N, P, 0., tief, z - .16, z, 'putz', 'h')
    _band(N, P, tief - .14, tief, z, z + .92, bruest)
    if band and st < 2:
        _band(N, P, tief, tief + .04, z + .62, z + .80, band, 'heu')
    if zu and st < 2:
        _band(N, P, tief - .30, tief - .12, z + .92, z + HOCH - .16, 'glas', 'hou')
        if st == 0:
            for k in range(max(2, round((s1 - s0) / 1.5)) + 1):
                _pfosten(N, U, s0 + .05 + (s1 - s0 - .1) * k / max(2, round((s1 - s0) / 1.5)), tief - .12, .05, z + .92, z + HOCH - .16)


def _pfosten(N, U, s, v, b, z0, z1, mat='rahmen'):
    x, y, nx, ny = U.bei(s)
    quaderz(N, (x, y, nx, ny), -b, b, v - .02, v + .06, z0, z1, mat, 'huo')


def _fenster(N, U, st, s0, s1, z0, z1, je=1.15, dach=True):
    """Fensterband mit weißen Pfosten und Sonnenbrett darüber"""
    P = U.stueck(s0, s1)
    _band(N, P, 0., .03, z0, z1, 'glas', 'heou')
    if st == 0:
        _band(N, P, 0., .09, z0 - .10, z0, 'rahmen', 'hu')
        _band(N, P, .02, .08, z0 + (z1 - z0) * .70, z0 + (z1 - z0) * .70 + .06, 'rahmen', 'he')
        k = max(1, round((s1 - s0) / je))
        for i in range(k + 1):
            _pfosten(N, U, s0 + (s1 - s0) * i / k, .04, .04, z0, z1)
    if dach and st < 2:
        _band(N, P, 0., .55, z1 + .06, z1 + .16, 'putz', 'h')


def _bullauge(N, U, st, s, z, r=.42):
    x, y, nx, ny = U.bei(s)
    n = (12, 6)[st]
    P = lambda q, v: [(x - ny * math.cos(2 * math.pi * k / n) * q + nx * v, y + nx * math.cos(2 * math.pi * k / n) * q + ny * v, z + math.sin(2 * math.pi * k / n) * q) for k in range(n)]
    A, B = P(r + .10, .07), P(r, .07)
    N.flaeche(P(r, .03), 'glas')
    for k in range(n):
        j = (k + 1) % n
        N.flaeche([A[k], A[j], B[j], B[k]], 'rahmen')
        if st == 0:
            C = P(r + .10, 0.)
            N.flaeche([C[k], C[j], A[j], A[k]], 'rahmen')


def _haus(M, st, art):
    N = M.netz('deco%s%d' % (art, st))
    r = dict(a=4.4, b=1.6, c=5.6, d=2.6)[art]
    U = Umriss(r, (6, 4, 2)[st])
    ganz = U.stueck(-U.ende, U.ende)
    akz = 'akzent'
    # Mauern ringsum, Sockelband, Dach
    _band(N, ganz, -.3, 0., UNTEN, DACH + .95, 'putz', 'he')
    hinten = [(BREIT / 2, TIEF / 2), (-BREIT / 2, TIEF / 2)]
    N.flaeche([(*hinten[0], UNTEN), (*hinten[1], UNTEN), (*hinten[1], DACH + .95), (*hinten[0], DACH + .95)], 'putz')
    N.flaeche([(x, y, DACH + .1) for x, y, _, _ in ganz], 'dach')
    if st < 2:
        N.flaeche([(*hinten[1], DACH + .1), (*hinten[0], DACH + .1), (*hinten[0], DACH + .95), (*hinten[1], DACH + .95)], 'putz')
        _band(N, ganz, 0., .10, -.2, .75, 'sockel', 'hue')
        _band(N, ganz, 0., .30, DACH - .15, DACH + .05, 'putz', 'he')
    W, e0, e1 = BREIT / 2, *U.ecke
    zs = [EG + HOCH * k for k in range(GESCHOSSE)]
    seite = lambda k: e1 + .8 + (U.ende - e1 - 1.) * k / 5  # Teilung der Seitenwände in fünf Achsen
    # Erdgeschoss
    for q in (1, -1):
        for a, b in ((3.2, 6.8), (8., e0 + (e1 - e0) * .3)):
            _fenster(N, U, st, *sorted((q * a, q * b)), 1.15, 2.95)
        if st < 2:
            for k in range(5):
                _fenster(N, U, st, *sorted((q * (seite(k) + .8), q * (seite(k + 1) - 1.6))), 1.2, 2.8, dach=st == 0)
    _band(N, U.stueck(-1.25, 1.25), 0., .05, 0., 2.7, 'holz', 'hu')
    _band(N, U.stueck(-2.3, 2.3), 0., 2.6, 3.0, 3.28, akz if art in 'bc' else 'putz', 'h')
    if st == 0:
        for q in (-1, 1):
            quaderz(N, (q * 1.75, -TIEF / 2, 0., -1.), -.18, .18, 1.9, 2.3, 0., 3.0, 'putz', 'uo')
            quaderz(N, (q * 1.75, -TIEF / 2, 0., -1.), -.28, .28, 0., .12, 0., 2.95, akz, 'h')
    for i, z in enumerate(zs):
        fz0, fz1 = z + .95, z + 2.55
        for q in (1, -1):
            f = lambda a, b, *r_, **k_: _fenster(N, U, st, *sorted((q * a, q * b)), *r_, **k_)
            b_ = lambda a, b, **k_: _balkon(N, U, st, *sorted((q * a, q * b)), z, **k_)
            if art == 'a':  # nach Sonawala: runde Ecktürme mit umlaufenden Balkonen, Bullaugen daneben, breite Fensterbänder in der Mitte
                f(e0 + .2, e1 + 1.6, fz0 - (.9 if i % 2 else 0.), fz1, dach=False)
                b_(e0 + .2, e1 + 1.6, tief=1.35, zu=(i + (q > 0)) % 3 == 0)
                if st < 2:
                    _bullauge(N, U, st, q * (e0 - .75), z + 1.8)
                f(2.4, e0 - 1.8, fz0, fz1, dach=False)
                b_(2.2, e0 - 1.7, tief=1.0, zu=i % 2 == 1)
            elif art == 'b':  # Treppenturm in der Mitte, eckige Balkone mit farbigem Streifen
                f(3.4, 7.2, fz0, fz1), f(8.6, e0 - .4, fz0 - .9, fz1, dach=False)
                b_(8.1, e0 + .1, tief=1.5, band=akz, zu=i == 2)
            elif art == 'c':  # Stromlinie: Bänder laufen um die runden Ecken herum
                f(1.6, e1 + 2., fz0, fz1, dach=False)
                b_(1.4, e1 + 2.2, tief=1.15, band=akz)
            else:  # Mitte zurückhaltend, breite Balkone an den Seiten, senkrechte Lisenen
                f(6.2, e0 + (e1 - e0) * .6, fz0 - .9, fz1, dach=False)
                b_(5.8, e1, tief=1.4, zu=i in (1, 3))
                f(1.0, 4.4, fz0, fz1)
            for k in range(5):  # Seitenwände: Fenster mit Sonnenbrett, ein Balkon je Geschoss
                if k == 0 and art in 'ac':
                    continue
                if k in (1, 3):
                    f(seite(k) + .6, seite(k + 1) - .5, fz0, fz1, dach=False)
                    if st < 2:
                        b_(seite(k) + .4, seite(k + 1) - .3, tief=1.0, band=akz if art in 'bc' else None, zu=(i + k) % 4 == 0)
                else:
                    f(seite(k) + 1.0, seite(k + 1) - 1.6, fz0, fz1)
        if art in 'ac' and st < 2:
            _fenster(N, U, st, -.9, .9, fz0, fz1, dach=art == 'a')
        if st == 0:  # Rückseite und Klimageräte
            F = (0., TIEF / 2, 0., 1.)
            for k in range(5):
                u = -W + 2 * W * (k + .5) / 5
                quaderz(N, F, u - .9, u + .9, 0., .03, fz0, fz1, 'glas', 'hulro')
            for k, s in enumerate((e1 + 5.1, -(e1 + 11.2), e1 + 16.8)):
                if (i + k) % 2:
                    x, y, nx, ny = U.bei(s)
                    quaderz(N, (x, y, nx, ny), -.42, .42, .05, .42, z + .25, z + .82, 'rahmen', 'h')
    # Aufbau über dem Dach
    y = -TIEF / 2
    F = (0., y, 0., -1.)
    if art == 'b':
        for b, v, o in ((2.9, .7, 3.4), (2.0, .95, 4.6), (1.05, 1.15, 5.9)):  # abgetreppter Turm
            quaderz(N, F, -b, b, -1.6, v, 3.3, DACH + o, 'putz', 'u')
        for k in (-1, 0, 1):
            quaderz(N, F, k * .62 - .19, k * .62 + .19, 1.15, 1.19, 4.6, DACH + 2.6, 'glas', 'huo')
        quaderz(N, F, -.10, .10, 1.15, 1.6, DACH + 1.5, DACH + 7.2, akz, 'h')
        N.dreh([(.07, DACH + 5.8), (.04, DACH + 11.5), (0., DACH + 11.6)], 'rahmen', n=(6, 4, 3)[st], mitte=(0., y + .4), zu=False)
    elif art == 'a':
        for q in (1, -1):
            P = U.stueck(*sorted((q * (e0 - .4), q * (e1 + 1.4))))
            _band(N, P, -.6, .22, DACH + .9, DACH + 1.75, 'putz', '')
        quaderz(N, F, -3.4, 3.4, -.4, .15, DACH + .9, DACH + 1.7, 'putz')
        quaderz(N, F, -1.9, 1.9, -.4, .2, DACH + 1.7, DACH + 2.4, 'putz')
        N.dreh([(.06, DACH + 2.3), (.035, DACH + 7.2), (0., DACH + 7.3)], 'rahmen', n=(6, 4, 3)[st], mitte=(0., y + .1), zu=False)
    elif art == 'c':
        _band(N, U.stueck(-e0, e0), -.4, .12, DACH + .9, DACH + 1.4, akz)
        for k in (-1, 0, 1):
            quaderz(N, F, k * .9 - .16, k * .9 + .16, 0., .45, 3.3, DACH + 2.6 + .8 * (k == 0), akz, 'hu')
    else:
        for q in (1, -1):
            for s in (.45, 5.1):
                quaderz(N, F, q * s - .22, q * s + .22, 0., .5, 3.3, DACH + 1.9, 'putz', 'hu')
        for b, o in ((5.4, 1.7), (3.6, 2.5), (1.7, 3.3)):
            quaderz(N, F, -b, b, -.5, .25, DACH + .9, DACH + o, 'putz')
        if st < 2:
            for k in range(3):
                quaderz(N, F, -1.2, 1.2, .25, .31, DACH + 1.45 + k * .5, DACH + 1.6 + k * .5, akz, 'h')
    # Wassertank und Treppenhaus
    N.quader(-3., 4., DACH + .1, 3.4, 9., DACH + 3., 'putz', ohne='u')
    N.quader(-2.4, 4.6, DACH + 3., 1.6, 8.4, DACH + 4.4, 'dach', ohne='u')
    # Gartenmauer mit Torpfeilern, vorn
    v = 5.4
    for a, b in ((-W, -2.6), (2.6, W)):
        quaderz(N, F, a, b, v - .22, v, UNTEN, 1.05, 'putz', 'u')
        if st < 2:
            quaderz(N, F, a, b, v - .26, v + .04, .55, .72, akz, 'h')
            quaderz(N, F, a, b, v - .28, v + .06, 1.05, 1.17, 'rahmen', '')
    for q in (-1, 1):
        quaderz(N, F, q * 2.6 - .3, q * 2.6 + .3, v - .42, v + .2, UNTEN, 1.9, 'putz', 'u')
    return N


FARBEN = dict(a=((1.04, 1., .86), (.34, .24, .16), .60), b=((1.10, 1., .70), (.42, .20, .12), .54), c=((1.02, 1., .95), (.12, .30, .24), .64), d=((1.13, .98, .84), (.40, .30, .22), .53))


def _deco(art):
    def baue(lib, aus):
        L = [h for h in HAEUSER if h[6] == art]
        name, lat, lon, front, _, _, _ = L[0]
        ton, akz, hell = FARBEN[art]
        M = MalA('marine-drive-' + name, lib, aus, name='Art-Deco-Haus am Marine Drive', gross=3., atlas=(2048, 1024, 512))
        M.foto('putz', 'plastered_wall', 3.2, einfarbig=True, hell=hell, farbe=ton, rau=.92, schmutz=.30, var=.06, streifen=.50, patina=0., kante=.01, dichte=.8, dreck=(.26, .23, .18))
        M.foto('dach', 'plastered_wall', 3.2, einfarbig=True, hell=.26, farbe=(1.05, 1., .9), rau=1., schmutz=.5, var=.12, streifen=.1, patina=0., kante=0., dichte=.3)
        M.foto('sockel', 'plastered_wall', 3.2, einfarbig=True, hell=.30, farbe=(1.1, .98, .84), rau=.95, schmutz=.4, var=.10, streifen=.3, patina=0., kante=0., dichte=.5)
        M.farbton('akzent', akz, rau=.8, schmutz=.2, var=.08, streifen=.2, kante=0., dichte=.7)
        M.farbton('rahmen', (.62, .61, .57), rau=.7, schmutz=.2, var=.05, streifen=.1, kante=0., dichte=.7)
        M.farbton('glas', (.045, .055, .060), rau=.12, glanz=1., schmutz=.1, var=.35, streifen=0., kante=0., dichte=.6)
        M.farbton('holz', (.10, .055, .03), rau=.6, schmutz=.2, var=.1, streifen=.1, kante=0., dichte=.7)
        for st in (0, 1, 2):
            M.stufe(st, _haus(M, st, art), kaefig=(.10, .25, .6)[st])

        def ring(h):
            w, a, b = welt(h[1], h[2], h[3] - 180.), max(h[4], BREIT) / 2 + .5, max(h[5], TIEF) / 2 + .5
            return [w(-a, -b), w(a, -b), w(a, b), w(-a, b)]
        extra = lambda h: dict(grund=ring(h), front=h[3] % 360, hoehe=4.15)
        M.fertig(lat, lon, front - 180., sicht=2500, deckt=[], auch=[dict(id='marine-drive-' + h[0], lat=h[1], lon=h[2], nord=h[3] - 180., eben=[], **extra(h)) for h in L[1:]], eben=[STREIFEN[k] for k in dict(a=['mb_sued'], b=['mb_mitte'], c=['mb_strand']).get(art, [])], **extra(L[0]))
    return baue


# ---------- Ufermauer mit Tetrapoden (Bautyp, Plätze in public/models/typ/stellen/N18E072.json) ----------
SEGMENT = 24.  # Meter je Stück


def _tetrapod(N, x, y, z, g, dreh, kipp, st):
    """Vier kegelige Arme, g Armlänge. dreh und kipp in Grad"""
    a, b = math.radians(dreh), math.radians(kipp)
    n = (5, 3)[st]

    def lage(v):
        u = (v[0], v[1] * math.cos(b) - v[2] * math.sin(b), v[1] * math.sin(b) + v[2] * math.cos(b))
        return (u[0] * math.cos(a) - u[1] * math.sin(a), u[0] * math.sin(a) + u[1] * math.cos(a), u[2])
    for arm in ((0., 0., 1.), (.943, 0., -.333), (-.471, .816, -.333), (-.471, -.816, -.333)):
        d = lage(arm)
        h = (0., 0., 1.) if abs(d[2]) < .8 else (1., 0., 0.)
        p = (d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0])
        l = math.sqrt(sum(e * e for e in p))
        p = [e / l for e in p]
        q = (d[1] * p[2] - d[2] * p[1], d[2] * p[0] - d[0] * p[2], d[0] * p[1] - d[1] * p[0])
        R = lambda t, r: [tuple(o + d[k] * t * g + (p[k] * math.cos(2 * math.pi * e / n) + q[k] * math.sin(2 * math.pi * e / n)) * r * g for k, o in enumerate((x, y, z))) for e in range(n)]
        A, B = R(.05, .40), R(1., .25)
        for e in range(n):
            j = (e + 1) % n
            N.flaeche([A[e], A[j], B[j], B[e]], 'beton')
        N.flaeche(B, 'beton')


def _ufer(M, st):
    N = M.netz('ufer%d' % st)
    z = lambda k: math.sin(k * 91.7 + 1.3) * 43758.5453 % 1
    L = SEGMENT / 2
    F = (0., -4., 0., 1.)  # vorn ist das Meer (+y), die Mauer steht 4 m dahinter
    # breite niedrige Mauer, auf der man sitzt, mit abgerundeter Krone
    pr = [(-.42, -1.2), (-.42, .74), (-.34, .86), (.42, .86), (.50, .76), (.50, -4.6)] if st < 2 else [(-.42, -1.2), (-.42, .86), (.50, .86), (.50, -4.6)]
    for (v0, z0), (v1, z1) in zip(pr, pr[1:]):
        m = 'beton' if z1 < -1. else 'mauer'
        k = (6, 2, 1)[st]
        for i in range(k):
            a, b = -L + 2 * L * i / k, -L + 2 * L * (i + 1) / k
            N.flaeche([(b, -4. + v0, z0), (a, -4. + v0, z0), (a, -4. + v1, z1), (b, -4. + v1, z1)][::-1], m)
    if st == 2:
        m = 8
        for i in range(m):  # fern: buckliger Hang
            a, b = -L + 2 * L * i / m, -L + 2 * L * (i + 1) / m
            H = lambda i_, y0, z0: z0 + .5 * z(i_ % m + y0 * 7)
            N.flaeche([(a, -3.4, H(i, 0, -.9)), (b, -3.4, H(i + 1, 0, -.9)), (b, .6, H(i + 1, 1, -2.4)), (a, .6, H(i, 1, -2.4))], 'beton')
            N.flaeche([(a, .6, H(i, 1, -2.4)), (b, .6, H(i + 1, 1, -2.4)), (b, 4.4, -5.), (a, 4.4, -5.)], 'beton')
        return N
    n = 0
    for r in range(5):  # Reihen den Hang hinunter
        y = -2.5 + r * 1.55
        for i in range(14):
            n += 1
            x = -L + (i + .5 + (.5 if r % 2 else 0.) * .9) * SEGMENT / 14 + (z(n) - .5) * .55
            if x > L - .2:
                x -= SEGMENT
            _tetrapod(N, x, y + (z(n + 50) - .5) * .7, -1.25 - r * .80 + (z(n + 99) - .5) * .5, 1.02 + .14 * z(n + 7), 360 * z(n + 31), 150 * z(n + 63) - 40, st)
    N.flaeche([(-L, -3.5, -2.1), (L, -3.5, -2.1), (L, 4.4, -6.2), (-L, 4.4, -6.2)], 'tief')  # dunkler Grund unter den Lücken
    return N


def ufer(lib, aus):
    """Stück Ufermauer, 24 m, z = 0 ist die Promenade"""
    M = MalA('ufer_tetrapod', lib, aus, name='Ufermauer mit Tetrapoden', art='typ', atlas=(2048, 1024, 256), gross=2.)
    M.foto('beton', 'plastered_wall', 2.6, einfarbig=True, hell=.15, farbe=(1.14, 1., .82), rau=1., schmutz=.55, var=.22, streifen=.35, patina=0., kante=.03, dichte=.7, dreck=(.09, .085, .07))
    M.foto('mauer', 'plastered_wall', 2.6, einfarbig=True, hell=.36, farbe=(1.05, 1., .90), rau=.95, schmutz=.40, var=.10, streifen=.40, patina=0., kante=.02, dichte=.9, dreck=(.16, .14, .11))
    M.farbton('tief', (.035, .033, .028), rau=1., schmutz=.1, var=.1, streifen=0., kante=0., dichte=.15)
    for st in (0, 1, 2):
        M.stufe(st, _ufer(M, st), kaefig=(.04, .10, .4)[st])
    M.fertig(b=24., t=9.1, h=.86, vorn='+y', hinweis='z = 0 ist die Promenade, die Mauer steht 4 m hinter der Mitte')


ALLE = {'ufer': ufer, **{'deco_' + a: _deco(a) for a in 'abcd'}}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
