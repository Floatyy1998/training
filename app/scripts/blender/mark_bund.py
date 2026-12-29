# Wahrzeichen am Bund in Shanghai: Zollhaus mit dem Uhrturm und das Bankhaus mit der Kuppel daneben. Beide schauen nach Osten auf die Uferstraße.
# Eigene Achsen: Front nach -y, x nach rechts (von vorn gesehen), z oben, Meter, Nullpunkt Mitte der Front. Umrisse aus der Karte (OpenStreetMap, ODbL), Achsen, Geschosse und Gesimse an Fotos gemessen.
# Keine Schriften, keine Fahnen, kein Stern
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import MalA, arbeite, kanten, quaderz, rahmen, welt  # noqa: E402

UNTEN = -1.5
VORN = (0., 0., 0., -1.)  # Rahmen der Front: u = x, v = nach vorn


def wand(N, a, b, z0, z1, fen, st, mat='quader', tief=.7, echt=False, gewaende=None):
    """Wand mit Fenstern (u ab Wandmitte, Unterkante, Breite, Höhe[, 'rund']). Nah echte Nischen (echt: auch in Stufe 1), weiter weg dunkle Scheiben davor"""
    F, L = rahmen(a, b)
    if fen and (st == 0 or echt and st == 1):
        N.wand(a, b, z0, z1, mat, [dict(u=L / 2 + f[0], z=f[1], b=f[2], h=f[3], bogen=f[4] if len(f) > 4 else 'recht', fuell='fenster', tief=tief, fein=5, laibung='laibung', **(dict(sprosse='rahmen', sprossenbreit=.06) if st == 0 and f[3] > 1.2 and f[2] < 2.6 else {}),
                                            **(dict(gewaende=gewaende, rahmen=.2) if gewaende and st == 0 else {})) for f in fen], laibung='laibung')
    else:
        P = lambda u, z, v=0.: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)
        N.flaeche([P(-L / 2, z0), P(L / 2, z0), P(L / 2, z1), P(-L / 2, z1)], mat)
        for f in fen:
            u, z, w, h = f[0], f[1], f[2] / 2, f[3]
            q = [(u - w, z), (u + w, z), (u + w, z + h)] + ([(u + w * .7, z + h + w * .7), (u, z + h + w), (u - w * .7, z + h + w * .7)] if len(f) > 4 else []) + [(u - w, z + h)]
            N.flaeche([P(x, y, .06) for x, y in q], 'fenster')
    return F, L


def band(N, r, z0, z1, aus, mat='stein', zu=True, seiten=None):
    """Gesims rund um den Umriss (gegen den Uhrzeigersinn), vorn um aus vorstehend, mit Gehrung"""
    n = len(r)
    A = []
    for i in range(n):
        p, q, s = r[i - 1], r[i], r[(i + 1) % n]
        n1 = _n(p, q)
        n2 = _n(q, s)
        k = 1 + n1[0] * n2[0] + n1[1] * n2[1]
        A.append((q[0] + (n1[0] + n2[0]) / k * aus, q[1] + (n1[1] + n2[1]) / k * aus))
    for i in range(n):
        if seiten and i not in seiten:
            continue
        j = (i + 1) % n
        N.flaeche([(*A[i], z0), (*A[j], z0), (*A[j], z1), (*A[i], z1)], mat)
        N.flaeche([(*A[i], z1), (*A[j], z1), (*r[j], z1), (*r[i], z1)], mat)
        N.flaeche([(*r[i], z0), (*r[j], z0), (*A[j], z0), (*A[i], z0)], mat)


def _n(a, b):
    L = math.dist(a, b)
    return (b[1] - a[1]) / L, -(b[0] - a[0]) / L


def kiste(N, x0, y0, x1, y1, z0, z1, mat='quader', dach='dach', fen=None, st=0):
    """Baukörper mit vier Wänden und Dach. fen: Seite (0 vorn, 1 rechts, 2 hinten, 3 links) -> Fensterliste"""
    r = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i, (a, b) in enumerate(kanten(r)):
        wand(N, a, b, z0, z1, (fen or {}).get(i, []), st, mat)
    if dach:
        N.flaeche([(*p, z1) for p in r], dach)
    return r


def baluster(N, F, u0, u1, z0, st, h=1.1, v=0.):
    """Brüstung: Sockel, Handlauf, dazwischen Pfeiler und schmale Schlitze"""
    if st == 2:
        quaderz(N, F, u0, u1, v - .3, v, z0, z0 + h, 'stein', 'u')
        return
    quaderz(N, F, u0, u1, v - .3, v, z0, z0 + .25, 'stein', 'u')
    quaderz(N, F, u0, u1, v - .35, v + .05, z0 + h - .2, z0 + h, 'stein')
    m = max(2, round((u1 - u0) / (.45 if st == 0 else 1.1)))
    for k in range(m):
        u = u0 + (u1 - u0) * (k + .5) / m
        w = .12 if st == 0 else .3
        quaderz(N, F, u - w, u + w, v - .24, v - .06, z0 + .25, z0 + h - .2, 'stein', 'uo')


# ---------------------------------------------------------------- Bankhaus mit der Kuppel
BANK = (31.238 - 2. / 110900, 121.4856 + 7.45 / 95180, -97.1)


def _bank(M, st):
    N = M.netz('bank%d' % st)
    B, T, w = 83., 52., 3.3
    halb = B / 2
    # Achsen: Mitte 21,2 m, daneben je Risalit 7,2, fünf Achsen, Eckrisalit 7,2
    fl = [10.6 + 7.2 + w * (k + .5) for k in range(5)]
    ris = [10.6 + 3.6, halb - 3.6]
    reihen = [(1.2, 1.15, 2.1), (6.5, 1.25, 1.9), (12.0, 1.45, 3.3), (17.4, 1.3, 2.4), (21.7, 1.3, 2.4)]
    # Front: Flügel in der Flucht, Risalite treten .7 m vor
    for s in (-1, 1):
        a, b = sorted((s * (10.6 + 7.2), s * (halb - 7.2)))
        wand(N, (a, 0.), (b, 0.), UNTEN, 26., [(s * x - (a + b) / 2, z, br, h) for x in fl for z, br, h in reihen], st, echt=True, gewaende='stein')
        for c in ris:
            u0, u1 = s * c - 3.6, s * c + 3.6
            wand(N, (u0, -.7), (u1, -.7), UNTEN, 26., [(0., z, br * 1.25, h) for z, br, h in reihen], st, echt=True, gewaende='stein')
            for u, v in ((u0, 1), (u1, 0)):
                q = [(u, 0., UNTEN), (u, -.7, UNTEN), (u, -.7, 26.), (u, 0., 26.)]
                N.flaeche(q if v else q[::-1], 'quader')
            if st < 2:  # Quaderung der Ecken als Bänder, Fensterrahmen, Giebelchen über dem Hauptgeschoss
                for k in range(17 if st == 0 else 0):
                    z = 10.9 + k * .88
                    for e in (-1, 1):
                        a_, b_ = sorted((s * c + e * 3.6, s * c + e * 1.75))
                        quaderz(N, VORN, a_, b_, .7, .79, z, z + .74, 'quader', 'h')
                quaderz(N, VORN, s * c - 1.5, s * c + 1.5, .7, 1.15, 15.9, 16.3, 'stein', 'h')
                N.flaeche([(s * c - 1.6, -1.1, 16.3), (s * c + 1.6, -1.1, 16.3), (s * c, -1.1, 17.05)], 'stein')
                for e in (-1, 1):
                    q = [(s * c + e * 1.6, -1.1, 16.3), (s * c, -1.1, 17.05), (s * c, -.7, 17.05), (s * c + e * 1.6, -.7, 16.3)]
                    N.flaeche(q if e < 0 else q[::-1], 'stein')
                baluster(N, VORN, s * c - 1.5, s * c + 1.5, 10.9, st, .95, 1.1)
        if st < 2:
            for x in fl:  # Verdachung und Sohlbänke
                quaderz(N, VORN, s * x - 1.05, s * x + 1.05, 0., .35, 15.7, 16.05, 'stein', 'h')
                if st == 0:
                    for z in (17.2, 21.5):
                        quaderz(N, VORN, s * x - .95, s * x + .95, 0., .22, z - .22, z, 'stein', 'h')
    # Mitte: drei Bögen im Sockel, darüber die Halle mit sechs Säulen
    wand(N, (-10.6, -.9), (10.6, -.9), UNTEN, 10.4, [(u, UNTEN + .01, 3.5, 6.4, 'rund') for u in (-6.6, 0., 6.6)], st, tief=3.2, echt=True)
    if st < 2:  # vorstehende Bogensteine mit Schlussstein und Kämpfern
        m = (14, 8)[st]
        for u in (-6.6, 0., 6.6):
            z, W = UNTEN + 6.41, [math.pi * k / m for k in range(m + 1)]
            P = lambda w, r, v: (u + math.cos(w) * r, -.9 - v, z + math.sin(w) * r)
            for a, b in zip(W, W[1:]):
                N.flaeche([P(a, 1.75, .22), P(a, 2.45, .22), P(b, 2.45, .22), P(b, 1.75, .22)], 'stein')
                N.flaeche([P(a, 2.45, .22), P(a, 2.45, 0.), P(b, 2.45, 0.), P(b, 2.45, .22)], 'stein')
                N.flaeche([P(a, 1.75, 0.), P(a, 1.75, .22), P(b, 1.75, .22), P(b, 1.75, 0.)], 'laibung')
            quaderz(N, VORN, u - .42, u + .42, .9, 1.35, z + 1.62, z + 2.75, 'stein', 'h')
            for e in (-1, 1):
                a, b = sorted((u + e * 1.7, u + e * 2.5))
                quaderz(N, VORN, a, b, .9, 1.18, z - .5, z, 'stein', 'h')
                quaderz(N, VORN, a, b, .9, 1.04, UNTEN, z - .5, 'quader', 'hou')
    for s in (-1, 1):
        q = [(s * 10.6, -.7, UNTEN), (s * 10.6, -.9, UNTEN), (s * 10.6, -.9, 10.4), (s * 10.6, -.7, 10.4)]
        N.flaeche(q if s < 0 else q[::-1], 'quader')
    quaderz(N, VORN, -10.6, 10.6, -4.4, 1.3, 10.4, 11.1, 'stein', '')
    wand(N, (-10.6, 4.4), (10.6, 4.4), 11.1, 26., [(u, z, br * 1.15, h) for u in (-6.6, 0., 6.6) for z, br, h in reihen[2:]], st, 'schatten', echt=True)
    for s in (-1, 1):  # Wangen und Decke der Halle
        q = [(s * 10.6, 4.4, 11.1), (s * 10.6, -.7, 11.1), (s * 10.6, -.7, 26.), (s * 10.6, 4.4, 26.)]
        N.flaeche(q if s > 0 else q[::-1], 'quader')
    N.flaeche([(-10.6, 4.4, 25.2), (10.6, 4.4, 25.2), (10.6, -.7, 25.2), (-10.6, -.7, 25.2)], 'schatten')
    n = (16, 10, 6)[st]
    for u in (-9.6, -4.75, -2.95, 2.95, 4.75, 9.6):
        N.dreh([(.95, 11.1), (.95, 11.5), (.80, 11.7), (.78, 16.), (.67, 23.9), (.72, 24.)] if st < 2 else [(.8, 11.1), (.68, 24.)], 'stein', n=n, mitte=(u, -.15), zu=False)
        if st < 2:
            for z0, z1, r in ((24., 24.5, .85), (24.5, 24.85, 1.02), (24.85, 25.2, .92)):
                N.quader(u - r, -.15 - r, z0, u + r, -.15 + r, z1, 'stein')
    quaderz(N, VORN, -10.6, 10.6, -4.4, .95, 25.2, 26., 'stein', 'o')
    if st < 2:
        for a, b in ((-8.7, -5.7), (-2., 2.), (5.7, 8.7)):
            baluster(N, VORN, a, b, 11.1, st, 1., .95)
    # Seiten und Rückseite
    m = 13
    seite = [((k - (m - 1) / 2) * 3.75, z, br, h) for k in range(m) for z, br, h in reihen]
    wand(N, (halb, 0.), (halb, T), UNTEN, 26., seite, st)
    wand(N, (-halb, T), (-halb, 0.), UNTEN, 26., seite, st)
    wand(N, (halb, T), (-halb, T), UNTEN, 26., [((k - 9.5) * 4., z, br, h) for k in range(20) for z, br, h in reihen] if st < 2 else [], max(st, 1))
    # Gesimse: Sockelgurt, Hauptgesims mit Zahnschnitt
    r = [(-halb, -.7), (halb, -.7), (halb, T), (-halb, T)]
    vor = [(-halb, -.7), (-halb + 7.2, -.7), (-halb + 7.2, 0.), (-17.8, 0.), (-17.8, -.7), (17.8, -.7), (17.8, 0.), (halb - 7.2, 0.), (halb - 7.2, -.7), (halb, -.7), (halb, T), (-halb, T)]
    band(N, vor, 10.1, 10.75, .3)
    band(N, vor, 26., 26.5, .35)
    band(N, vor, 26.5, 27.4, 1.15)
    if st == 0:
        for i, (a, b) in enumerate(kanten(vor)):
            F, L = rahmen(a, b)
            if L < 2 or i == 10:
                continue
            for k in range(int(L / .95)):
                u = -L / 2 + .5 + k * .95
                quaderz(N, F, u - .2, u + .2, .3, .95, 26.05, 26.5, 'stein', 'hou')
        for z in (2., 3.4, 4.8, 6.2, 7.6, 9.):  # Fugenbänder des Sockels
            for a, b in ((-halb, -halb + 7.2), (-17.8, -10.6), (10.6, 17.8), (halb - 7.2, halb)):
                quaderz(N, VORN, a, b, .7, .78, z, z + .12, 'dunkel', 'h')
    # Attika, etwas zurück, mit kleinen Fenstern; Brüstung
    y0 = .9
    af = [(s * x, 28.6, 1.3, 1.7) for s in (-1, 1) for x in fl] + [(s * c + e, 28.4, 1.5, 2.1) for s in (-1, 1) for c in ris for e in (-1.7, 0., 1.7)] + [(u, 28.4, 1.3, .9) for u in (-6.6, 0., 6.6)]
    N.flaeche([(*p, 27.4) for p in r], 'dach')
    kiste(N, -halb + .6, y0, halb - .6, T - .6, 27.4, 32.2, dach='dach', fen={0: af, 1: [(x, 28.6, 1.3, 1.7) for x, *_ in seite[::5]], 3: [(x, 28.6, 1.3, 1.7) for x, *_ in seite[::5]]}, st=st)
    ra = [(-halb + .6, y0), (halb - .6, y0), (halb - .6, T - .6), (-halb + .6, T - .6)]
    band(N, ra, 31.6, 32.2, .35)
    for i, (a, b) in enumerate(kanten(ra)):
        F, L = rahmen(a, b)
        quaderz(N, F, -L / 2, L / 2, -.4, 0., 32.2, 33.1, 'stein', 'u')
    if st < 2:
        for s in (-1, 1):
            for c in ris:
                for e in (-2.9, 2.9):  # Pfeiler vor der Attika
                    N.quader(s * c + e - .55, -.6, 27.4, s * c + e + .55, .95, 31.4, 'stein')
    # Unterbau der Kuppel: Giebelvorbau mit zwei Säulen, Achteck in zwei Stufen, Kuppel, Laterne
    cy = 11.
    N.quader(-13., -1., 32.2, 13., 23., 34.6, 'quader', 'u')
    N.flaeche([(-13., .9, 32.2), (13., .9, 32.2), (13., -1., 32.2), (-13., -1., 32.2)], 'stein')
    o = lambda q: [(q * math.cos(math.radians(22.5 + 45 * k)), cy + q * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    a8 = o(11.4)
    for i, (a, b) in enumerate(kanten(a8)):
        F, L = rahmen(a, b)
        wand(N, a, b, 34.6, 43.4, [(0., 40.4, 1.3, 1.9), (-2.1, 40.4, 1., 1.9), (2.1, 40.4, 1., 1.9)] if i % 2 else [(0., 40.4, 1.3, 1.9)], st)
        if i % 2 and st < 2:  # vier Vorbauten: Pfeiler, zwei Säulen, Giebel
            quaderz(N, F, -3.9, 3.9, 0., 1.5, 38.9, 39.5, 'stein', 'h')
            for e in (-1, 1):
                a_, b_ = sorted((e * 3.9, e * 2.6))
                quaderz(N, F, a_, b_, 0., 1.3, 34.6, 38.9, 'quader', 'ho')
                x, y = F[0] - F[3] * e * 1.15 + F[2] * .9, F[1] + F[2] * e * 1.15 + F[3] * .9
                N.dreh([(.42, 34.6), (.36, 38.9)], 'stein', n=(12, 8)[st], mitte=(x, y), zu=False)
            quaderz(N, F, -2.6, 2.6, 0., .1, 34.6, 38.9, 'fenster', 'h')
            P = lambda u, v, z: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)
            N.flaeche([P(-4.1, 1.5, 39.5), P(4.1, 1.5, 39.5), P(0., 1.5, 41.)], 'stein')
            N.flaeche([P(4.1, 1.5, 39.5), P(4.1, 0., 39.5), P(0., 0., 41.), P(0., 1.5, 41.)], 'stein')
            N.flaeche([P(-4.1, 0., 39.5), P(-4.1, 1.5, 39.5), P(0., 1.5, 41.), P(0., 0., 41.)], 'stein')
    band(N, a8, 43.4, 44.3, .9)
    for a, b in kanten(o(11.9)):
        F, L = rahmen(a, b)
        baluster(N, F, -L / 2, L / 2, 44.3, st, 1.1)
        if st < 2:
            N.quader(a[0] - .55, a[1] - .55, 44.3, a[0] + .55, a[1] + .55, 46.6, 'stein')
    N.flaeche([(*p, 44.3) for p in o(12.2)], 'dach')
    b8 = o(9.6)
    for a, b in kanten(b8):
        wand(N, a, b, 44.3, 47.2, [(0., 45.2, 1.6, 1.2)] if st < 2 else [], max(st, 1))
    band(N, b8, 47.2, 47.7, .4)
    n = (40, 24, 12)[st]
    N.dreh([(8.6, 47.45), (9.7, 47.5), (9.5, 48.3)] + [(9.2 * math.cos(a), 48.3 + 6.3 * math.sin(a)) for a in [math.radians(84 * k / (7, 5, 3)[st]) for k in range((8, 6, 4)[st])]], 'kuppel', n=n, mitte=(0., cy), zu=False)
    k = (20, 12, 8)[st]
    N.dreh([(3.1, 54.), (3.1, 54.6), (2.3, 54.9), (2.3, 55.9), (3.9, 56.2), (4., 56.8), (3.2, 57.2), (1.5, 57.5), (1.3, 59.2), (.7, 59.5), (.55, 60.6), (.16, 61.), (.1, 65.), (0., 65.2)], 'dunkel', n=k, mitte=(0., cy), zu=False)
    return N


def bank(lib, aus):
    M = MalA('hsbc-building-shanghai', lib, aus, name='HSBC Building, The Bund', gross=3., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 40.
    stein = dict(schmutz=.45, var=.07, streifen=.3, kante=.01, dichte=.6)
    M.foto('quader', 'asien_haustein', 4.8, einfarbig=True, hell=.27, farbe=(1.035, .995, 1.00), **stein)
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, hell=.30, farbe=(1.035, .995, 1.00), **stein)
    M.foto('schatten', 'asien_haustein', 4.8, einfarbig=True, hell=.22, farbe=(1.035, .995, 1.00), **stein)
    M.foto('kuppel', 'eu_glatt', 4.8, einfarbig=True, hell=.34, farbe=(1.04, 1., .98), **stein)
    _toene(M)
    for st in (0, 1, 2):
        M.stufe(st, _bank(M, st), kaefig=(.12, .4, 1.)[st])
    w = welt(*BANK)
    M.fertig(*BANK, wikidata='Q875989', name_lokal='汇丰银行大楼', sicht=4000, ao=.75, grund=[w(*p) for p in ((-43, -2.5), (43, -2.5), (43, 60), (-43, 60))])


def _toene(M):
    M.farbton('laibung', (.105, .100, .098), rau=.85, schmutz=.3, var=.06, streifen=.1, kante=0., dichte=.4)
    M.farbton('fenster', (.026, .032, .040), rau=.2, schmutz=.1, var=.5, streifen=0., kante=0., dichte=.6)
    M.farbton('rahmen', (.17, .17, .165), rau=.6, schmutz=.2, var=.05, streifen=0., kante=0., dichte=.4)
    M.farbton('dunkel', (.085, .083, .078), rau=.7, schmutz=.3, var=.08, streifen=.1, kante=0., dichte=.4)
    M.farbton('dach', (.17, .165, .16), rau=.9, schmutz=.35, var=.1, streifen=0., kante=0., dichte=.2)


# ---------------------------------------------------------------- Zollhaus mit dem Uhrturm
ZOLL = (31.23863 - .35 / 110900, 121.48545 + 10.25 / 95180, -96.5)


def _zoll(M, st):
    N = M.netz('zoll%d' % st)
    halb, T = 18.15, 26.
    mitte = [-8., -4., 0., 4., 8.]
    # Erdgeschoss: Vorhalle mit vier dorischen Säulen, rauer Sockel
    S = [(-14.6, 1.6, 1.4, 3.), (14.6, 1.6, 1.4, 3.)]
    for s in (-1, 1):
        a, b = sorted((s * halb, s * 9.6))
        wand(N, (a, -.6), (b, -.6), UNTEN, 8.4, [(s * 14.6 - (a + b) / 2, 1.6, 1.4, 3.6)], st)
        for u, v in ((s * 9.6, s > 0),):
            q = [(u, 3.6, UNTEN), (u, -.6, UNTEN), (u, -.6, 7.2), (u, 3.6, 7.2)]
            N.flaeche(q if v else q[::-1], 'quader')
        q = [(s * halb, 0., UNTEN), (s * halb, -.6, UNTEN), (s * halb, -.6, 8.4), (s * halb, 0., 8.4)]
        N.flaeche(q if s < 0 else q[::-1], 'quader')
    wand(N, (-9.6, 3.6), (9.6, 3.6), UNTEN, 7.2, [(u, UNTEN + .01, 2.4, 6.) for u in (-6., 0., 6.)], st, 'schatten')
    N.flaeche([(-9.6, 3.6, 7.2), (9.6, 3.6, 7.2), (9.6, -.6, 7.2), (-9.6, -.6, 7.2)], 'schatten')
    quaderz(N, VORN, -9.6, 9.6, 0., 1., 7.2, 8.4, 'stein', 'h')
    N.quader(-9.6, -1.4, UNTEN, 9.6, 3.6, .15, 'stein', 'u')
    n = (18, 12, 8)[st]
    for u in (-6., -2., 2., 6.):
        N.dreh([(.86, .15), (.84, 2.6), (.68, 6.3), (.78, 6.45), (.98, 6.75)] if st < 2 else [(.86, .15), (.72, 6.75)], 'stein', n=n, mitte=(u, .1), zu=False)
        N.quader(u - 1.02, -.92, 6.75, u + 1.02, 1.12, 7.2, 'stein')
    # Schaft: Mezzanin mit sieben Fenstern, darüber vier Geschosse in tiefen Bahnen
    alle = [-14.7] + mitte + [14.7]
    wand(N, (-halb, 0.), (halb, 0.), 8.4, 15.2, [(u, 10.2, 1.9, 3.5) for u in alle], st, echt=True, gewaende='stein')
    zf = [(16.4, 2.7), (20.6, 2.5), (24.8, 2.5), (29., 2.3)]
    if st == 0:
        bahn = [dict(u=halb + u, z=16., b=2.1, h=15.5, bogen='recht', fuell='bruestung', tief=.85, laibung='laibung') for u in alle]
        N.wand((-halb, 0.), (halb, 0.), 15.2, 33.4, 'quader', bahn)
    else:
        N.flaeche([(-halb, 0., 15.2), (halb, 0., 15.2), (halb, 0., 33.4), (-halb, 0., 33.4)], 'quader')
        for u in alle:
            quaderz(N, VORN, u - 1.05, u + 1.05, 0., .04, 16., 31.5, 'bruestung', 'hlrou')
    for u in alle:
        for z, h in zf:
            v = -.72 if st == 0 else .09
            quaderz(N, VORN, u - .92, u + .92, v - .1, v, z, z + h, 'fenster', 'hlr' if st else 'h')
            if st == 0:
                for e in (-.31, .31):
                    quaderz(N, VORN, u + e - .035, u + e + .035, v, v + .06, z, z + h, 'rahmen', 'hou')
                quaderz(N, VORN, u - .92, u + .92, v, v + .07, z + h * .66, z + h * .66 + .08, 'rahmen', 'h')
    # Seiten und Rückseite
    y = lambda k: -T / 2 + T * (k + .5) / 6
    f = [(y(k), z, 1.6, h) for k in range(6) for z, h in [(2., 3.), (10.2, 3.2)] + zf]
    wand(N, (halb, 0.), (halb, T), UNTEN, 33.4, f, st)
    wand(N, (-halb, T), (-halb, 0.), UNTEN, 33.4, f, st)
    wand(N, (halb, T), (-halb, T), UNTEN, 33.4, [((k - 3.5) * 4.2, z, 1.6, h) for k in range(8) for z, h in [(10.2, 3.2)] + zf], max(st, 1))
    r = [(-halb, 0.), (halb, 0.), (halb, T), (-halb, T)]
    band(N, [(-halb, -.6), (halb, -.6), (halb, T), (-halb, T)], 8.4, 9.1, .35)
    band(N, r, 14.5, 15.2, .3)
    # Balkon mit gemeißelter Brüstung vor der Mitte
    quaderz(N, VORN, -11., 11., 0., 1.05, 15.2, 15.6, 'stein', 'h')
    quaderz(N, VORN, -11., 11., .75, 1.05, 15.6, 16.6, 'zier', 'u')
    # Fries mit Dreischlitzen, dann das weit vorspringende Gesims
    r2 = [(-halb - .1, -.1), (halb + .1, -.1), (halb + .1, T + .1), (-halb - .1, T + .1)]
    for i, (a, b) in enumerate(kanten(r2)):
        F, L = rahmen(a, b)
        quaderz(N, F, -L / 2, L / 2, -.2, 0., 33.4, 36.2, 'fries', 'hou')
        if st < 2 and i != 2:
            m = round(L / (1.5 if st == 0 else 3.))
            for k in range(m + 1):
                u = -L / 2 + L * k / m
                for e in (-.24, 0., .24) if st == 0 else (0.,):
                    b_ = .085 if st == 0 else .32
                    quaderz(N, F, u + e - b_, u + e + b_, 0., .16, 33.7, 35.8, 'stein', 'hu')
    band(N, r2, 36.2, 36.8, .7)
    band(N, r2, 36.8, 37.7, 1.5, 'dunkelstein')
    N.flaeche([(*p, 37.7) for p in r2], 'dach')
    # Aufbau: zurückgesetzter Block, an den Ecken der Front zwei achteckige Pavillons
    kiste(N, -14.5, 4.4, 14.5, T - 4., 37.7, 41.4, st=st, fen={})
    band(N, [(-14.5, 4.4), (14.5, 4.4), (14.5, T - 4.), (-14.5, T - 4.)], 40.7, 41.4, .3)
    kiste(N, -10.4, 5.2, 10.4, 21., 41.4, 43.6, st=st)
    band(N, [(-10.4, 5.2), (10.4, 5.2), (10.4, 21.), (-10.4, 21.)], 43.1, 43.6, .25)
    for s in (-1, 1):
        for cy in (5.2, T - 5.):
            o = lambda q: [(s * 13.6 + q * math.cos(math.radians(22.5 + 45 * k)), cy + q * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
            p8 = o(4.6)
            for i, (a, b) in enumerate(kanten(p8)):
                wand(N, a, b, 37.7, 44.6, [(0., 39.2, 1.4, 1.9, 'rund')] if i % 2 == 0 or i == 5 else [], st, tief=.6)
            band(N, p8, 43.4, 44.6, .35)
            N.flaeche([(*p, 44.6) for p in p8], 'dach')
            q8 = o(4.2)
            for a, b in kanten(q8):
                N.flaeche([(*a, 44.6), (*b, 44.6), (*b, 45.9), (*a, 45.9)], 'dunkelstein')
            N.flaeche([(*p, 45.9) for p in q8], 'dach')
    # Uhrturm: Unterbau mit Eckpfeilern, Schallgeschoss mit drei Schlitzen, Uhrgeschoss, zwei Stufen, Laterne, Mast
    cy = 12.6
    q = lambda a: (-a, cy - a, a, cy + a)
    Q = lambda a: [(-a, cy - a), (a, cy - a), (a, cy + a), (-a, cy + a)]
    kiste(N, *q(6.4), 43.6, 47.6, st=st)
    band(N, Q(6.4), 47.1, 47.6, .25)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y0 = sx * 5.9, cy + sy * 5.9
            N.quader(x - 1.35, y0 - 1.35, 43.6, x + 1.35, y0 + 1.35, 49.6, 'quader', 'u')
            N.quader(x - 1.6, y0 - 1.6, 49.6, x + 1.6, y0 + 1.6, 50.3, 'dunkelstein')
            N.quader(x - 1.15, y0 - 1.15, 50.3, x + 1.15, y0 + 1.15, 50.9, 'stein', 'u')
    schlitz = [(u, 50., .95, 4.8) for u in (-1.9, 0., 1.9)]
    kiste(N, *q(4.75), 47.6, 57., st=st, fen={i: schlitz for i in range(4)})
    band(N, Q(4.75), 56.3, 57., .4)
    kiste(N, *q(4.35), 57., 66., st=st)
    k = (36, 20, 12)[st]
    for a, b in kanten(Q(4.35)):  # vier Zifferblätter
        F, _ = rahmen(a, b)
        P = lambda w, rr, v: (F[0] - F[3] * math.sin(w) * rr + F[2] * v, F[1] + F[2] * math.sin(w) * rr + F[3] * v, 61.6 + math.cos(w) * rr)
        W = [-2 * math.pi * i / k for i in range(k)]
        N.flaeche([P(w, 2.72, .12) for w in W], 'uhr', uv=[(.5 + .385 * math.sin(w), .5 + .385 * math.cos(w)) for w in W])
        for w0, w1 in zip(W, W[1:] + W[:1]):
            for (r0, v0), (r1, v1) in (((2.72, .3), (2.98, .3)), ((2.98, .3), (2.98, 0.)), ((2.72, .12), (2.72, .3))):
                N.flaeche([P(w0, r0, v0), P(w0, r1, v1), P(w1, r1, v1), P(w1, r0, v0)], 'dunkelstein')
    band(N, Q(4.35), 66., 66.7, .4)
    N.flaeche([(*p, 66.7) for p in Q(4.35)], 'dach')
    if st < 2:
        for sx in (-1, 1):
            for sy in (-1, 1):
                N.quader(sx * 3.8 - .5, cy + sy * 3.8 - .5, 66.7, sx * 3.8 + .5, cy + sy * 3.8 + .5, 67.7, 'stein', 'u')
    kiste(N, *q(3.3), 66.7, 70.4, st=st, fen={i: [(0., 67.9, 2.6, 1.1)] for i in range(4)})
    band(N, Q(3.3), 69.9, 70.4, .25)
    kiste(N, *q(2.5), 70.4, 72., st=st)
    kiste(N, *q(1.9), 72., 75.2, 'zier', 'dach', st=st, fen={i: [(0., 72.6, 2., 1.7)] for i in range(4)})
    band(N, Q(1.9), 75.2, 75.7, .3, 'dunkelstein')
    N.dreh([(1.5, 75.7), (.5, 76.6), (.12, 76.8), (.07, 88.), (0., 88.2)], 'mast', n=(10, 6, 4)[st], mitte=(0., cy), zu=False)
    # langer Backsteinflügel dahinter
    y0, y1 = T, 100.
    fl = [((i - 11.5) * 3., z, 1.4, 2.2) for i in range(24) for z in (2., 6., 10.2, 14.4, 18.6, 22.8)]
    wand(N, (halb - 2., y0), (halb - 2., y1), UNTEN, 27., fl if st < 2 else [], max(st, 1), 'ziegel')
    wand(N, (-halb + 2., y1), (-halb + 2., y0), UNTEN, 27., fl if st < 2 else [], max(st, 1), 'ziegel')
    wand(N, (halb - 2., y1), (-halb + 2., y1), UNTEN, 27., [], 1, 'ziegel')
    N.flaeche([(-halb + 2., y0, 27.), (halb - 2., y0, 27.), (halb - 2., y1, 27.), (-halb + 2., y1, 27.)], 'dach')
    band(N, [(-halb + 2., y0), (halb - 2., y0), (halb - 2., y1), (-halb + 2., y1)], 26.2, 27., .3, seiten=(1, 2, 3))
    return N


def zoll(lib, aus):
    M = MalA('customs-house-shanghai', lib, aus, name='Customs House, Shanghai', gross=3., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 40.
    stein = dict(schmutz=.4, var=.07, streifen=.28, kante=.01, dichte=.6)
    M.foto('quader', 'asien_haustein', 4.8, einfarbig=True, hell=.30, farbe=(1.085, .995, .965), **stein)
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, hell=.33, farbe=(1.08, 1., .97), **stein)
    M.foto('schatten', 'asien_haustein', 4.8, einfarbig=True, hell=.24, farbe=(1.085, .995, .965), **stein)
    M.foto('fries', 'eu_glatt', 4.8, einfarbig=True, hell=.36, farbe=(1.12, .98, .98), **stein)
    M.foto('dunkelstein', 'eu_glatt', 4.8, einfarbig=True, hell=.16, farbe=(1.06, .99, 1.0), **stein)
    M.foto('zier', 'eu_glatt', 2.4, einfarbig=True, hell=.20, farbe=(1.10, .99, .94), **stein)
    M.foto('ziegel', 'eu_glatt', 4.8, einfarbig=True, hell=.20, farbe=(1.35, .92, .76), **stein)
    M.foto('uhr', 'eu_uhr', 1., hell=.36, schmutz=.05, var=.03, streifen=0, kante=0, bild=True, dichte=1.6)
    M.farbton('bruestung', (.085, .072, .055), rau=.7, schmutz=.3, var=.1, streifen=.1, kante=0., dichte=.5)
    M.farbton('mast', (.55, .55, .54), rau=.5, schmutz=.2, var=.05, streifen=0., kante=0., dichte=.3)
    _toene(M)
    for st in (0, 1, 2):
        M.stufe(st, _zoll(M, st), kaefig=(.12, .4, 1.)[st])
    w = welt(*ZOLL)
    M.fertig(*ZOLL, wikidata='Q5196487', name_lokal='江海关大楼', sicht=5000, ao=.75, grund=[w(*p) for p in ((-19, -2), (19, -2), (19, 101), (-19, 101))])


ALLE = {'bank': bank, 'zoll': zoll}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
