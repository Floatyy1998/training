# Bangkok: Wat Phra Kaew (Tempel des Smaragd-Buddha) und die weiße Mauer des Großen Palasts
# Umrisse aus der Karte (OpenStreetMap, ODbL). Höhen aus Fotos gerechnet (Lochkamera, Tor in der Galerie 3 m als Maßstab): Goldener Chedi 38 m, Mondop 38 m, Prasat 40 m, Ubosot 23 m, Wihan Yot 25 m, Prangs 22 m
# Eigene Achsen: Nord nach +y, Ost nach +x, z oben, Nullpunkt mitten auf der oberen Terrasse
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import Gestellt, MalA, arbeite, boden, kanten, quaderz, rahmen, treppe, welt  # noqa: E402
from mark_teile_thai import chedi, chofa, dreizack, kolbenturm, loft, pfeiler, prang, redent, ringspitze, saeulengang, stufenturm, thaidach, thaifarben, traufe  # noqa: E402

MITTE = (13.7515, 100.4925)
UNTEN = -1.6
# Die Galerie rings um den Hof: Außenecke und Innenecke, gegen den Uhrzeigersinn
GALERIE = [((-52.8, 69.6), (-47.3, 65.5)), ((-51.3, 35.2), (-45.4, 27.7)), ((-59.5, 34.6), (-52.8, 27.7)), ((-55.5, -13.5), (-50., -5.3)), ((-46.7, -13.6), (-41.8, -5.3)), ((-41.7, -61.3), (-38.1, -53.9)), ((-36.8, -60.9), (-33.6, -53.6)),
           ((-35.6, -76.5), (-32.5, -69.9)), ((74.7, -65.3), (66.8, -60.5)), ((65.3, -2.1), (57.3, 3.1)), ((83.8, 1.1), (75.9, 6.2)), ((76.5, 42.4), (71.1, 35.5)), ((57.3, 39.9), (51.7, 32.8)), ((52.5, 77.), (46.9, 70.9))]
# Die acht Prangs von Nord nach Süd und die Farbe ihres Porzellans
PRANGS = [((60.4, 67.), 'pweiss'), ((63.2, 47.5), 'pblau'), ((64., 29.4), 'prosa'), ((67.2, 10.2), 'pgruen'), ((71.1, -6.8), 'pviolett'), ((73.7, -24.8), 'pgrau'), ((77.3, -38.9), 'prot'), ((79.9, -57.4), 'pgelb')]


def _galerie(N, st):
    """Wandelgang: außen weiße Wand, darüber Satteldach mit Absatz, orange mit grünem Rand"""
    # Querschnitt: Anteil quer (0 außen, 1 innen), Höhe
    n = len(GALERIE)
    G = lambda i, t, z: (GALERIE[i % n][0][0] + (GALERIE[i % n][1][0] - GALERIE[i % n][0][0]) * t, GALERIE[i % n][0][1] + (GALERIE[i % n][1][1] - GALERIE[i % n][0][1]) * t, z)
    platten = [(.5, 7.6, .22, 5.35), (.25, 5.05, -.10, 3.75), (.5, 7.6, .78, 5.35), (.75, 5.05, 1.10, 3.75)]
    for i in range(n):
        a, b = G(i, 0, 0.), G(i + 1, 0, 0.)
        L = math.dist(a, b)
        N.flaeche([(*a[:2], UNTEN), (*b[:2], UNTEN), (*b[:2], 4.3), (*a[:2], 4.3)], 'mauer')
        p, q = G(i, .94, 0.), G(i + 1, .94, 0.)
        N.flaeche([(*q[:2], UNTEN), (*p[:2], UNTEN), (*p[:2], 4.3), (*q[:2], 4.3)], 'galerie')
        for k, (t0, z0, t1, z1) in enumerate(platten):
            r = (0., .16, .84, 1.) if st < 2 else (0., 1.)
            H = lambda i_, s: G(i_, t0 + (t1 - t0) * s, z0 + (z1 - z0) * s)
            w = math.hypot(z0 - z1, math.dist(H(i, 0.), H(i, 1.)))
            for j, (s0, s1) in enumerate(zip(r, r[1:])):
                f = [H(i, s1), H(i + 1, s1), H(i + 1, s0), H(i, s0)]
                uv = [(0., -s1 * w / 1.9), (L / 1.9, -s1 * w / 1.9), (L / 1.9, -s0 * w / 1.9), (0., -s0 * w / 1.9)]
                m = 'gruen' if st < 2 and j != 1 else 'orange'
                N.flaeche(f if k < 2 else f[::-1], m, uv=uv if k < 2 else uv[::-1])
            f = [H(i, 1.), H(i + 1, 1.)]
            f = [(*f[0][:2], z1 - .22), (*f[1][:2], z1 - .22), (*f[1][:2], z1 + .03), (*f[0][:2], z1 + .03)]
            N.flaeche(f if k < 2 else f[::-1], 'weiss')
            if st < 2 and k in (1, 3):
                g = [(*G(i, 0. if k == 1 else .94, 0.)[:2], 3.9), (*G(i + 1, 0. if k == 1 else .94, 0.)[:2], 3.9), f[1], f[0]]
                N.flaeche(g if k == 1 else g[::-1], 'rot')
        if st < 2:  # First
            a, b = G(i, .5, 7.6), G(i + 1, .5, 7.6)
            F, L = rahmen(a[:2], b[:2])
            quaderz(N, F, -L / 2, L / 2, -.17, .17, 7.45, 7.8, 'weiss', 'ulr')
            F, L = rahmen(G(i, 0, 0)[:2], G(i + 1, 0, 0)[:2])
            quaderz(N, F, -L / 2, L / 2, 0., .14, UNTEN, .5, 'mauer', 'uhlr')
    # Torbauten: quer gestellte Giebel über den Eingängen
    for x, y, g in ((-57., 12., -90.), (81., 22., 90.), (-2., 73.4, 180.), (-39., -36., -90.), (20., -70.8, 0.)):
        T = Gestellt(N, x, y, g)
        T.quader(-3.1, -1.6, UNTEN, 3.1, 4., 4.5, 'mauer', ohne='uh')
        T.flaeche([(-1.25, -1.62, 0.), (1.25, -1.62, 0.), (1.25, -1.62, 3.1), (-1.25, -1.62, 3.1)], 'dunkel')
        if st < 2:
            for s in (-1, 1):
                T.quader(s * 2.2 - .28, -2.0, UNTEN, s * 2.2 + .28, -1.55, 4.4, 'mauer', ohne='uo')
        thaidach(T, st, 4.6, 4.3, 5.4, [(1.3, 5.), (2.7, 5.4)], .75, giebel=(1, 0), spitze=1.5)


def _ubosot(N, st):
    """Halle des Smaragd-Buddha: Fensterwände voller Blattgold, vierkantige Pfeiler, nachtblaues Dach mit orangem Rand in vier Staffeln. First von West nach Ost"""
    G = Gestellt(N, 11.45, -35.8, 87.2)  # eigene y-Achse zeigt nach Westen; Umriss 60,3 x 27,5 m
    X, Y = 10.6, 27.2
    for e, z0, z1 in ((2.6, UNTEN, .9), (1.6, .9, 1.9), (.6, 1.9, 2.9)):
        G.quader(-X - e, -Y - e, z0, X + e, Y + e, z1, 'marmor', ohne='u')
    w = X - 2.6
    G.quader(-w, -Y + 3.6, 2.9, w, Y - 3.6, 11.4, 'gitter', ohne='uo')
    lang = [Y - 9.5, Y - 5.4, Y - 1.6, Y + 1.2]
    saeulengang(G, st, X - .3, Y - .3, 2.9, traufe(9.9, X + 1.5, 11., lang, .8), .46, 4.1)
    if st < 2:
        for s in (-1, 1):  # Fenster und Türen mit goldener Krone
            for k in range(7):
                y = -Y + 6.9 + k * (2 * Y - 13.8) / 6
                F = (s * w, y, s, 0.)
                quaderz(G, F, -.85, .85, 0., .16, 4.2, 7.4, 'gold', '')
                quaderz(G, F, -.55, .55, .1, .20, 4.5, 7.1, 'dunkel', 'hlrou')
                G.dreh([(.80, 7.4), (.50, 7.9), (.22, 8.5), (0., 9.6)], 'gold', n=6, mitte=(s * (w + .1), y), zu=False)
            for u in (-4.6, 0., 4.6):
                F = (u, s * (Y - 3.6), 0., s)
                b = 1.15 if u == 0 else .9
                quaderz(G, F, -b - .3, b + .3, 0., .2, 2.9, 7.6, 'gold', 'u')
                quaderz(G, F, -b, b, .1, .24, 2.9, 7.2, 'dunkel', 'hu')
                G.dreh([(1.2, 7.6), (.7, 8.2), (.3, 8.9), (0., 10.2)], 'gold', n=6, mitte=(u, s * (Y - 3.4)), zu=False)
    thaidach(G, st, X + 1.5, 9.9, 11.0, lang, .8, feld='nacht', rand='orange', spitze=2.3)


def _prasat(N, st):
    """Königliches Pantheon: Kreuzbau mit Porzellanwänden, Orangedächer in alle vier Richtungen, darüber ein grüner Prang"""
    cx, cy = 24.4, 15.8
    z = 2.6
    G = Gestellt(N, cx, cy, -2.5)
    arme = ((0., 12.6), (90., 13.), (180., 13.), (270., 12.6))
    for e, z0, z1 in ((1.6, UNTEN, 1.9), (.7, 1.9, z)):
        G.quader(-6.6 - e, -15.6 - e, z0, 6.6 + e, 15.6 + e, z1, 'marmor', ohne='u')
        G.quader(-15.6 - e, -5.6 - e, z0, 15.6 + e, 5.6 + e, z1, 'marmor', ohne='u')
    G.quader(-4.6, -12.2, z, 4.6, 12.2, 12.6, 'kachel', ohne='uo')
    G.quader(-12.2, -3.9, z, 12.2, 3.9, 12.6, 'kachel', ohne='uo')
    for g, l in arme:
        A = Gestellt(G, 0., 0., g)
        b = 6.3 if g % 180 == 0 else 5.4
        lang = [(l - 5.4, 0.), (l - 1.7, 0.), (l + 2.6, 0.)]
        hoch = traufe(11.3, b + 1.3, 9.4, lang, .75)
        saeulengang(A, st, b - .2, l + 1.9, z, hoch, .42, 3.3, mat='kachelgold', seiten=(0,))
        pfeiler(A, b - .2, -l - 1.9, z, hoch(b, -l - 1.9), .42, st, 'kachelgold')
        for s in (-1, 1):
            for y in ((-l + 2.4, -l + 5.6, -l + 8.4) if st < 2 else (-l + 3.6,)):
                pfeiler(A, s * (b - .2), y, z, hoch(b - .2, y), .42, st, 'kachelgold')
        if st < 2:  # Tür mit Turmkrone
            F = (0., -12.2, 0., -1.)
            quaderz(A, F, -1.5, 1.5, 0., .25, z, 7.0, 'gold', 'u')
            quaderz(A, F, -1.05, 1.05, .1, .3, z, 6.5, 'dunkel', 'hu')
            A.dreh([(1.5, 7.), (.9, 7.7), (.4, 8.6), (0., 10.4)], 'gold', n=6, mitte=(0., -12.3), zu=False)
            for s in (-1, 1):
                quaderz(A, F, s * 3.1 - .55, s * 3.1 + .55, 0., .18, z + 1.4, 6.2, 'gold', '')
                quaderz(A, F, s * 3.1 - .35, s * 3.1 + .35, .1, .22, z + 1.7, 5.9, 'dunkel', 'hlrou')
        thaidach(A, st, b + 1.3, 11.3, 9.4, lang, .75, giebel=(1, 0), spitze=2.2)
    um = redent(1., (3, 1, 1)[st], (.115, .2, .2)[st])
    kach = {'pgruen': (1.6, 1.)}
    prof = []
    for i in range((6, 4, 2)[st]):  # Rangfuß des Turms über der Vierung
        m = (6, 4, 2)[st]
        a, b = i / m, (i + 1) / m
        w = lambda t: 5.4 - 1.9 * t ** .8
        prof += [(w(a), 18. + 8. * a, 'pgruen'), (w(a) * .97, 18. + 8. * (a + (b - a) * .85), 'pgruen')]
    prof.append((3.45, 26., 'pgruen'))
    loft(N, cx, cy, prof, um, False, kach)
    kolbenturm(N, cx, cy, 26., 38.2, 3.3, st, 'pgruen', um, kach)
    dreizack(N, cx, cy, 38.4, 2.2, st)


def _mondop(N, st):
    """Bibliothek der heiligen Schriften: goldene Gitterwände, zwanzig schlanke Pfeiler, siebenstufiges Turmdach mit langer Nadel"""
    x, y, z = -1.8, 13., 2.6
    for e, z0, z1 in ((7.6, UNTEN, 1.7), (7., 1.7, z)):
        N.quader(x - e, y - e, z0, x + e, y + e, z1, 'marmor', ohne='u')
    um = redent(1., (3, 1, 1)[st], (.10, .2, .2)[st])
    N.quader(x - 4.4, y - 4.4, z, x + 4.4, y + 4.4, 13.2, 'gitter', ohne='uo')
    for (a, b) in ([p for i, p in enumerate(um) if st == 0 or i % 2 == 0] if st < 2 else um):
        pfeiler(N, x + a * 6., y + b * 6., z, 12.6, .34, st)
    for k in range(4) if st < 2 else ():
        for u in (-1.9, 1.9):
            c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]
            pfeiler(N, x + c * 6. - s * u, y + s * 6. + c * u, z, 12.6, .34, st)
        F = (x + 4.4 * ((0, 1, 0, -1)[k]), y + 4.4 * ((-1, 0, 1, 0)[k]), (0, 1, 0, -1)[k], (-1, 0, 1, 0)[k])
        quaderz(N, F, -1.1, 1.1, 0., .2, z, 7.2, 'gold', 'u')
        quaderz(N, F, -.75, .75, .1, .25, z, 6.8, 'dunkel', 'hu')
    loft(N, x, y, [(5.4, 12.5, 'rot'), (7.3, 12.5, 'gold'), (7.3, 12.9, 'gold')], um, False)
    stufenturm(N, x, y, 12.9, 23.4, 7.0, st, 7, ('mondop', 'mondop'), um)
    N.dreh([(1.5, 23.2), (1.55, 24.), (1.15, 24.6), (1.2, 25.2), (.9, 25.7)] + [(r, zz) for r, zz in ringspitze(25.7, 38., .85, (14, 7, 3)[st])], 'mondop', n=(16, 10, 6)[st], mitte=(x, y), zu=False)


def _wihan_yot(N, st):
    """Kapelle im Norden der Terrasse mit kronenförmigem Turm, ganz mit Porzellan besetzt"""
    G = Gestellt(N, -.7, 52.2, 3.6)
    G.quader(-6.4, -11.4, UNTEN, 6.4, 11.4, 1.5, 'marmor', ohne='u')
    G.quader(-3.6, -8.6, 1.5, 3.6, 8.6, 7.6, 'pweiss', ohne='uo')
    G.quader(-5.4, -4., 1.5, 5.4, 4., 7.6, 'pweiss', ohne='uo')
    if st < 2:
        for g, d in ((0., 8.6), (90., 5.4), (180., 8.6), (270., 5.4)):
            A = Gestellt(G, 0., 0., g)
            A.flaeche([(-.8, -d - .02, 1.5), (.8, -d - .02, 1.5), (.8, -d - .02, 5.), (-.8, -d - .02, 5.)], 'dunkel')
    thaidach(G, st, 4.8, 7.1, 5., [5.2, 9.4], .8, spitze=1.5)
    Q = Gestellt(G, 0., 0., 90.)
    thaidach(Q, st, 4.6, 7.1, 4.6, [6.4], .8, spitze=1.5)
    um = redent(1., (2, 2, 1)[st])
    loft(G, 0., 0., [(3., 9.5, 'pweiss'), (3., 12., 'pweiss')] + [(2.9 - .33 * i - .15 * j, 12. + 1.05 * i + .6 * j, 'pweiss') for i in range(6) for j in (0, 1)] + [(1., 18.4, 'pweiss')], um, True)
    G.dreh([(1.05, 18.3)] + ringspitze(18.4, 25.5, 1., (11, 6, 3)[st]), 'pweiss', n=(14, 9, 6)[st], mitte=(0., 0.), zu=False)


def _halle(N, st, x, y, g, X, Y, hs, h, staffeln, feld='orange', rand='gruen', wand='mauer', spitze=1.7):
    """Schlichtere Tempelhalle: weiße Wände mit Goldfenstern, gestaffeltes Dach"""
    G = Gestellt(N, x, y, g)
    G.quader(-X - .5, -Y - .5, UNTEN, X + .5, Y + .5, 1.2, 'marmor', ohne='u')
    G.quader(-X + .8, -Y + 1.8, 1.2, X - .8, Y - 1.8, hs + 1.4, wand, ohne='uo')
    saeulengang(G, st, X - .2, Y - .2, 1.2, traufe(hs, X + 1., h, [Y - a for a in staffeln], .6), .36, 3.6, mat='mauer', seiten=(0, 2))
    if st < 2:
        m = max(2, round(2 * Y / 4.4))
        for s in (-1, 1):
            for k in range(m):
                F = (s * (X - .8), -Y + 3.2 + k * (2 * Y - 6.4) / (m - 1), s, 0.)
                quaderz(G, F, -.65, .65, 0., .12, 2.4, 4.9, 'gold', '')
                quaderz(G, F, -.42, .42, .05, .16, 2.65, 4.65, 'dunkel', 'hlrou')
            F = (0., s * (Y - 1.8), 0., s)
            quaderz(G, F, -1.2, 1.2, 0., .15, 1.2, 5., 'gold', 'u')
            quaderz(G, F, -.85, .85, .05, .2, 1.2, 4.7, 'dunkel', 'hu')
    thaidach(G, st, X + 1., hs, h, [Y - a for a in staffeln], .6, feld=feld, rand=rand, spitze=spitze)


def _tempel(M, st):
    N = M.netz('phrakaew%d' % st)
    # obere Terrasse mit Marmorbrüstung
    N.quader(-33.6, -1.6, UNTEN, 41.6, 33., 1.5, 'marmor', ohne='u')
    chedi(N, -23., 13.2, 1.5, 36.5, 8.6, st)
    _mondop(N, st)
    _prasat(N, st)
    for x, y in ((46.9, 1.9), (43.8, 34.8)):  # zwei goldene Stufenchedis neben dem Pantheon
        um = redent(1., (2, 1, 1)[st])
        loft(N, x, y, [(4.4, UNTEN, 'marmor'), (4.4, 1.6, 'marmor'), (3.3, 1.7, 'gold'), (3.2, 2.7, 'gold'), (2.7, 2.8, 'gold'), (2.6, 3.8, 'gold'), (2.2, 3.9, 'gold'), (2.0, 5., 'gold'), (1.75, 5.1, 'gold'), (1.35, 7.2, 'gold'), (.9, 8.2, 'gold'), (1.0, 8.5, 'gold')], um)
        N.dreh([(.8, 8.4)] + ringspitze(8.5, 16.2, .78, (11, 6, 3)[st]), 'gold', n=(12, 8, 5)[st], mitte=(x, y), zu=False)
    return N


def _ubo(M, st):
    N = M.netz('ubosot%d' % st)
    _ubosot(N, st)
    _wihan_yot(N, st)
    return N


def _hof(M, st):
    """Was den Hof umschließt: Wandelgang, zwei Hallen im Norden, Glockenturm"""
    N = M.netz('phrakaewhof%d' % st)
    _galerie(N, st)
    _halle(N, st, -31.4, 57., 93.5, 5.2, 11.8, 6.6, 6.6, (4.6, 1.4, -.8), feld='orange')
    _halle(N, st, 29.8, 57.5, 94.5, 8., 15.8, 7.4, 8.4, (5.6, 1.8, -.8))
    um = redent(1., (2, 2, 1)[st])  # Glockenturm im Süden des Hofs
    loft(N, 13.1, -60.1, [(2.9, UNTEN, 'pweiss'), (2.6, 3.4, 'pweiss'), (2.1, 3.6, 'pweiss'), (2.0, 6., 'pweiss')], um)
    for a in (-1, 1) if st < 2 else ():
        for b in (-1, 1):
            N.quader(13.1 + a * 1.4 - .25, -60.1 + b * 1.4 - .25, 6., 13.1 + a * 1.4 + .25, -60.1 + b * 1.4 + .25, 9.2, 'pweiss', ohne='uo')
    loft(N, 13.1, -60.1, [(2.2, 9.1, 'pweiss'), (2.2, 9.6, 'pweiss'), (1.7, 9.7, 'pweiss'), (1.5, 10.9, 'pweiss'), (1.1, 11., 'pweiss'), (.9, 12.2, 'pweiss'), (.6, 12.3, 'pweiss')], um)
    N.dreh([(.6, 12.2)] + ringspitze(12.3, 17.6, .58, (9, 5, 3)[st]), 'pweiss', n=(10, 7, 5)[st], mitte=(13.1, -60.1), zu=False)
    return N


def _prangs(M, st):
    N = M.netz('phrakaewprangs%d' % st)
    for (x, y), mat in PRANGS:
        prang(N, x, y, 0., 22., 4.75, st, mat, mat)
    return N


def _farben(M):
    thaifarben(M)
    P = dict(rau=.6, bild=True, schmutz=.25, var=.10, streifen=.2, patina=0., kante=0., dichte=.45)
    for n, hell, f in (('pweiss', .34, (1., 1., .97)), ('pblau', .25, (.80, 1.01, 1.18)), ('prosa', .28, (1.14, .97, .92)), ('pgruen', .20, (.92, 1.05, .72)), ('pviolett', .23, (1.02, .97, 1.12)), ('pgrau', .26, (.90, 1.02, 1.08)), ('prot', .20, (1.25, .93, .85)), ('pgelb', .29, (1.10, 1.01, .72))):
        M.foto(n, 'asien_prang', 1.6, hell=hell, farbe=f, **P)
    M.foto('mondop', 'asien_prang', 1.6, hell=.115, farbe=(1.35, .97, .45), **P)
    M.foto('kachelgold', 'asien_thaigold', 1.2, hell=.30, farbe=(1.05, 1., .85), rau=.7, bild=True, schmutz=.2, var=.08, streifen=.05, patina=0., kante=0., dichte=.5)
    M.farbton('rotnische', (.115, .020, .016), rau=.8, schmutz=.2, var=.1, streifen=0., kante=0., dichte=.4)
    M.farbton('galerie', (.10, .070, .045), rau=.8, schmutz=.2, var=.25, streifen=0., kante=0., dichte=.25)


SCHATTEN = [1.9, 1.8, 1.55]  # weiße Mauern im Schatten: heller Platz und Straße davor werfen Licht zurück
HOCH = 7.6  # ebener Hof, so hoch wie die Straße vor der Nord- und Ostseite (7,0 bis 8,0 m)


def tempel(lib, aus):
    M = MalA('wat-phra-kaew', lib, aus, name='Wat Phra Kaew, Tempel des Smaragd-Buddha', gross=4., atlas=(2048, 2048, 1024))
    _farben(M)
    for st in (0, 1, 2):
        M.stufe(st, _tempel(M, st), kaefig=(.15, .6, 1.5)[st])
    w = welt(*MITTE, 0.)
    M.fertig(*MITTE, 0., wikidata='Q873844', name_lokal='วัดพระแก้ว', deckt=['wat-phra-kaew'], sicht=5000, hoehe=HOCH, grund=[w(x, y) for x, y in ((-34., -52.), (44., -52.), (44., 63.), (-34., 63.))])


def ubosot(lib, aus):
    """Eigenes Modell, damit die mittlere Stufe unter 8000 Dreiecken bleibt; Ort und Boden wie beim Tempel"""
    M = MalA('wat-phra-kaew-ubosot', lib, aus, name='Wat Phra Kaew, Halle des Smaragd-Buddha', gross=4., atlas=(2048, 1024, 512))
    _farben(M)
    for st in (0, 1, 2):
        M.stufe(st, _ubo(M, st), kaefig=(.15, .6, 1.5)[st])
    M.fertig(*MITTE, 0., name_lokal='วัดพระแก้ว', sicht=5000, hoehe=HOCH, eben=[], grund=[])


def prangs(lib, aus):
    M = MalA('wat-phra-kaew-prangs', lib, aus, name='Wat Phra Kaew, die acht Prangs', gross=4., atlas=(2048, 1024, 512))
    _farben(M)
    for st in (0, 1, 2):
        M.stufe(st, _prangs(M, st), kaefig=(.15, .6, 1.5)[st])
    M.fertig(*MITTE, 0., name_lokal='วัดพระแก้ว', sicht=4000, hoehe=HOCH, eben=[], grund=[])


def hof(lib, aus):
    M = MalA('wat-phra-kaew-hof', lib, aus, name='Wat Phra Kaew, Wandelgang', gross=4., atlas=(2048, 1024, 1024))
    _farben(M)
    for st in (0, 1, 2):
        M.stufe(st, _hof(M, st), kaefig=(.15, .6, 1.5)[st])
    w = welt(*MITTE, 0.)
    M.fertig(*MITTE, 0., name_lokal='วัดพระแก้ว', sicht=4000, licht=SCHATTEN, grund=[w(x, y) for x, y in ((-61., -78.), (86., -78.), (86., 79.), (-61., 79.))], **boden(w, [(-61., -78.), (86., -78.), (86., 79.), (-61., 79.)], HOCH, 2., 10.))


# Außenmauer des Palasts aus der Karte, gegen den Uhrzeigersinn gedreht (Hof links): Ost- und Nordseite an der Strecke, dazu Süden und Westen
MAUER = [(-324.8, 79.3), (-122.4, 85.9), (-106.7, 86.), (89.3, 90.9), (95.3, 85.9), (106.3, 13.2), (115.3, -44.9), (117.9, -59.6), (132.7, -154.6), (134.7, -169.6), (149.2, -263.1), (163.9, -369.9), (164.1, -382.4), (167.6, -406.1), (155.3, -425.3),
         (7.5, -470.3), (-177., -527.9), (-230.9, -432.8), (-240.6, -412.9), (-270.3, -289.9), (-289.5, -210.4), (-292.7, -193.), (-301.9, -129.8), (-316.7, -14.5), (-327.8, 22.4)]
BURGEN = [  # Nordostecke 4 m flacher als auf der Karte: dort läuft die Strecke am Bollwerk vorbei
    [(-122.4, 85.9), (-122., 90.5), (-118.4, 93.4), (-111.4, 93.5), (-107.2, 89.8), (-106.7, 86.)], [(89.3, 90.9), (90.2, 93.6), (95.2, 94.6), (100.4, 92.4), (101.0, 88.), (95.3, 85.9)], [(115.3, -44.9), (122., -47.5), (123.4, -54.8), (117.9, -59.6)],
          [(132.7, -154.6), (136.6, -153.9), (141.6, -157.4), (142.8, -164.5), (139.3, -168.6), (134.7, -169.6)], [(163.9, -369.9), (172.1, -370.9), (174.8, -377.5), (170., -383.3), (164.1, -382.4)], [(167.6, -406.1), (169.8, -420.8), (155.3, -425.3)]]
TORE = [(4, .30), (6, .0), (8, .52), (10, .35), (2, .54), (0, .56)]  # (Mauerstück, Lage darauf): Tore mit weißer Turmspitze


def _burg(N, st, ring, h=5.3):
    """Vorspringendes Bollwerk mit wuchtigen, abgeschrägten Zinnen"""
    ring = ring[::-1]  # gegen den Uhrzeigersinn
    m = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
    N.flaeche([(*p, h) for p in ring], 'mauer')
    for a, b in kanten(ring):
        F, L = rahmen(a, b)
        quaderz(N, F, -L / 2, L / 2, -.8, 0., UNTEN, h, 'mauer', 'ulr')
        if st < 2:
            for z, t, v in ((h - 1.0, .22, .16), (h - .25, .30, .30)):
                quaderz(N, F, -L / 2 - v * .5, L / 2 + v * .5, -.1, v, z, z + t, 'mauer', '')
        n = max(1, round(L / 2.1))
        for k in range(n):
            u = -L / 2 + L * (k + .5) / n
            q = L / n * .36
            P = lambda x, v, z: (F[0] - F[3] * (u + x) + F[2] * v, F[1] + F[2] * (u + x) + F[3] * v, z)
            v0, v1, z0, z1 = -.95, .02, h, h + 1.45
            A = [P(-q, v1, z0), P(q, v1, z0), P(q, v1, z1 - .35), P(-q, v1, z1 - .35)]
            B = [P(-q, v0, z0), P(q, v0, z0), P(q, v0, z1), P(-q, v0, z1)]
            N.flaeche(A, 'mauer'), N.flaeche(B[::-1], 'mauer')
            N.flaeche([A[1], B[1], B[2], A[2]], 'mauer'), N.flaeche([B[0], A[0], A[3], B[3]], 'mauer'), N.flaeche([A[3], A[2], B[2], B[3]], 'mauer')


def _tor(N, st, F, h=4.):
    """Palasttor: weißer Torblock mit rotem Holztor, darüber die abgetreppte weiße Turmkrone"""
    quaderz(N, F, -3.4, 3.4, -4.6, 1.2, UNTEN, 7.6, 'mauer', 'u')
    if st < 2:
        for z, t, v in ((UNTEN, 2.3, .25), (6.5, .22, .22), (7.35, .3, .4)):
            quaderz(N, F, -3.4 - v, 3.4 + v, -4.6 - v, 1.2 + v, z, z + t, 'mauer', 'u' if z < 0 else '')
    P = lambda u, z, v: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)
    N.flaeche([P(-1.75, 0., 1.22), P(1.75, 0., 1.22), P(1.75, 4.9, 1.22), P(-1.75, 4.9, 1.22)], 'tor')
    if st < 2:
        for s in (-1, 1):
            quaderz(N, F, s * 2.05 - .28, s * 2.05 + .28, 1.2, 1.5, UNTEN, 5.3, 'mauer', 'u')
        quaderz(N, F, -2.4, 2.4, 1.2, 1.55, 5.0, 5.4, 'mauer', '')
    x, y, _ = P(0., 0., -1.7)
    um = redent(1., (2, 1, 1)[st])
    w = math.atan2(F[2], -F[3])
    c, s = math.cos(w), math.sin(w)
    um = [(a * c - b * s, a * s + b * c) for a, b in um]
    prof = [(2.9, 7.6, 'mauer'), (2.8, 8.4, 'mauer')]
    for i in range((7, 4, 3)[st]):
        m = (7, 4, 3)[st]
        a = i / m
        prof += [((2.75 - 2.1 * a) * 1.06, 8.4 + 5.6 * a, 'mauer'), ((2.75 - 2.1 * a) * .86, 8.4 + 5.6 * (a + .62 / m), 'mauer')]
    loft(N, x, y, prof + [(.55, 14., 'mauer')], um)
    N.dreh([(.55, 13.9)] + ringspitze(14., 18.4, .52, (7, 4, 2)[st]), 'mauer', n=(10, 7, 5)[st], mitte=(x, y), zu=False)


# Boden vor der Mauer, je Mauerstück von Ecke zu Ecke, Meter über dem Meer. An der Strecke liegen die ebenen Streifen bk_pho und bk_nord (mark_streifen.py) auf 7,6 m, nur im Nordwesten steigt das Gelände
BODEN = [[8.4, 8.1, 7.9, 7.7, 7.6, 7.6, 7.6, 7.6, 7.6]] + [[7.6, 7.6]] * 13 + [[7.6, 7.7, 8.0, 8.6, 9.1, 9.5, 9.9], [9.9, 10.8, 11.3, 11.4, 11.3, 11.1, 10.7, 10.3, 9.7], [9.7, 9.6]]
KRONE = 4.1  # Höhe der Mauer ohne Zinnen
BLATT = ([(-.31, 0.), (.31, 0.), (.48, .38), (.40, .66), (.15, .96), (0., 1.22), (-.15, .96), (-.40, .66), (-.48, .38)], [(-.31, 0.), (.31, 0.), (.48, .40), (.27, .84), (0., 1.22), (-.27, .84), (-.48, .40)])


def _boden(i, s):
    """Boden über z 0 am Mauerstück i, s = 0..1 in Richtung der Karte"""
    if i >= len(BODEN):
        return 9.6 - HOCH if i < 19 else .6
    h = BODEN[i]
    x = max(0., min(.9999, s)) * (len(h) - 1)
    k = int(x)
    return h[k] + (h[k + 1] - h[k]) * (x - k) - HOCH


def _weisse_mauer(N, i, st, frei=()):
    """Mauerstück i nach Fotos: dunkler Fuß, weiße Wand, Gesims in zwei Stufen, dicht an dicht große spitze Blattzinnen. Die Mauer folgt dem Boden. In Feldern von 8 m, damit der Atlas fein bleibt. frei: Stellen ohne Hecke (Anteil in Kartenrichtung, Halbbreite)"""
    a, b = MAUER[(i + 1) % len(MAUER)], MAUER[i]
    F, L = rahmen(a, b)
    z0 = lambda u: _boden(i, .5 - u / L)
    P = lambda u, v, z: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z + z0(u))
    K = KRONE
    if st == 0:
        prof = [(.20, -1.6, 'fuss'), (.20, .42, 'fuss'), (.04, .58, 'mauer'), (0., 3.42, 'mauer'), (.13, 3.52, 'mauer'), (.13, 3.64, 'mauer'), (.05, 3.70, 'mauer'), (.05, 3.84, 'mauer'), (.28, 3.96, 'mauer'), (.28, K, 'mauer'), (-1., K, 'mauer'), (-1., -1.6, '')]
    elif st == 1:
        prof = [(.18, -1.6, 'fuss'), (.18, .44, 'fuss'), (.02, .56, 'mauer'), (0., 3.60, 'mauer'), (.26, 3.92, 'mauer'), (.26, K, 'mauer'), (-1., K, '')]
    else:
        prof = [(.18, -1.6, 'fuss'), (.18, .5, 'mauer'), (.18, K + .7, 'mauer'), (-1., K + .7, 'mauer'), (-1., -1.6, '')]
    n = max(1, round(L / (8., 12., 24.)[st]))
    for q in range(n):
        u0, u1 = -L / 2 + L * q / n, -L / 2 + L * (q + 1) / n
        e = .003 * (q % 2)  # Felder nicht aneinander kleben, sonst wird daraus ein 100 m langes Stück im Atlas
        for (v0, h0, m), (v1, h1, _) in zip(prof, prof[1:]):
            v0, v1 = v0 + e, v1 + e
            N.flaeche([P(u0, v0, h0), P(u1, v0, h0), P(u1, v1, h1), P(u0, v1, h1)], m)
    if st == 2:
        return
    form = BLATT[st]
    n = max(1, int(L / 1.02))
    for q in range(n):
        u = -L / 2 + L * (q + .5) / n
        h = z0(u)
        Q = lambda x, z, v: (F[0] - F[3] * (u + x) + F[2] * v, F[1] + F[2] * (u + x) + F[3] * v, h + K - .03 + z)
        A, B = [Q(x, z, .06) for x, z in form], [Q(x, z, -.42) for x, z in form]
        N.flaeche(A, 'zinne')
        if st == 0:
            N.flaeche(B[::-1], 'zinne')
        m = len(form)
        for k in (range(1, m) if st == 0 else range(m // 2 + 1, m - 1)):  # Flanken; die mittlere Stufe nur auf der Seite, von der der Läufer kommt
            l = (k + 1) % m
            N.flaeche([A[k], B[k], B[l], A[l]], 'zinne')
        if st == 0 and q % 2:  # kleine Schießlöcher unter dem Gesims
            N.flaeche([(*Q(x, 0., .125)[:2], h + z) for x, z in ((-.09, 3.17), (.09, 3.17), (.09, 3.35), (-.09, 3.35))], 'dunkel')
    n = max(1, round(L / 8.))
    for q in range(n):  # niedrige, geschnittene Hecke davor (Foto von der Sanam-Chai-Straße)
        u0, u1 = -L / 2 + L * q / n + .5, -L / 2 + L * (q + 1) / n - .5
        if L < 40. or st and i not in (2, 7, 9, 10) or any(abs((.5 - (u0 + u1) / 2 / L) - s) * L < w + 4. for s, w in frei):
            continue
        H = [(1.05, -1.6), (1.05, .52), (1.75, .52), (1.75, -1.6)]
        N.flaeche([P(u0, 1.75, -1.6), P(u1, 1.75, -1.6), P(u1, 1.75, .52), P(u0, 1.75, .52)], 'hecke')
        N.flaeche([P(u0, 1.75, .52), P(u1, 1.75, .52), P(u1, 1.05, .52), P(u0, 1.05, .52)], 'hecke')
        for u, k in ((u0, 1), (u1, -1)):
            N.flaeche([P(u, v, z) for v, z in H][::k], 'hecke')


OSTEN = range(5, 14)  # an der Sanam-Chai-Straße; der Rest: Norden mit Zinnen, Süden und Westen nur grob
AN = {0: (0, 1.), 1: (2, 1.), 2: (5, 1.), 3: (7, 1.), 4: (10, 1.), 5: (13, 1.)}  # Bollwerk -> Mauerstück, an dessen Ende es steht


def _palast(M, st, ost):
    N = M.netz('palastmauer%s%d' % ('ost' if ost else '', st))
    for i in range(len(MAUER)):
        if (i in OSTEN) == ost:
            _weisse_mauer(N, i, 2 if i >= 14 else st, [(t or .5, 5.) for k, t in TORE if k == i])
    for k, q in enumerate(BURGEN):
        i, s = AN[k]
        if (i in OSTEN) == ost:
            _burg(Gestellt(N, 0., 0., 0., _boden(i, s)), st, q)
    for i, t in TORE:
        if (i in OSTEN) != ost:
            continue
        a, b = MAUER[(i + 1) % len(MAUER)], MAUER[i]
        t = t or .5
        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        F, _ = rahmen(a, b)
        _tor(Gestellt(N, 0., 0., 0., _boden(i, 1. - t)), st, (*p, F[2], F[3]))
    return N


def _palastfarben(M):
    thaifarben(M)
    W = dict(einfarbig=True, schmutz=.10, var=.03, streifen=.16, patina=0., kante=0., dreck=(.42, .41, .38), rau=.95, nk=.5)
    M.foto('mauer', 'plastered_wall', 3., hell=.84, farbe=(1.0, 1., .985), dichte=.8, **W)
    M.farbton('zinne', (.85, .85, .835), rau=.95, schmutz=.08, var=.03, streifen=.08, kante=0., dichte=1.1, dreck=(.42, .41, .38))
    M.foto('fuss', 'plastered_wall', 3., hell=.23, farbe=(1.04, 1., .93), dichte=.6, **{**W, 'schmutz': .4, 'var': .1, 'dreck': (.10, .10, .09)})
    M.foto('hecke', 'Moss002', 1.6, einfarbig=True, hell=.105, farbe=(.80, 1.16, .42), schmutz=.3, var=.3, streifen=0, moos=0, kante=0, dichte=.4, rau=1.)
    M.farbton('tor', (.185, .034, .024), rau=.7, schmutz=.2, var=.1, streifen=.1, kante=0., dichte=1.)


PALASTLICHT = [2.7, 2.55, 2.25]  # die Ostmauer steht nachmittags im eigenen Schatten und soll trotzdem weiß wirken


def palast(lib, aus):
    M = MalA('grand-palace', lib, aus, name='Großer Palast, Mauer und Tore', gross=4., atlas=(2048, 1024, 512))
    _palastfarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _palast(M, st, False), kaefig=(.12, .3, 1.2)[st])
    w = welt(*MITTE, 0.)
    M.fertig(*MITTE, 0., wikidata='Q873823', name_lokal='พระบรมมหาราชวัง', deckt=['grand-palace'], sicht=3000, hoehe=HOCH, licht=PALASTLICHT, weg=[[w(cx + (x - cx) * 1.2, y0 + (y - y0) * 1.2) for x, y in r] for r in BURGEN for cx, y0 in [(sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))]], grund=[w(*p) for p in MAUER])


def palastost(lib, aus):
    """Ostmauer an der Strecke als eigenes Modell: so darf auch die kleinste Gerätestufe alle Zinnen zeigen"""
    M = MalA('grand-palace-ost', lib, aus, name='Großer Palast, Mauer an der Sanam-Chai-Straße', gross=2.5, atlas=(2048, 2048, 512))
    _palastfarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _palast(M, st, True), kaefig=(.12, .3, 1.2)[st])
    M.fertig(*MITTE, 0., name_lokal='พระบรมมหาราชวัง', sicht=3000, hoehe=HOCH, licht=PALASTLICHT, eben=[], grund=[])


if __name__ == '__main__':
    arbeite(globals(), argumente())
