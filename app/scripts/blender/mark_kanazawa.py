# Wahrzeichen Kanazawa: Burg mit Ishikawa-mon (1788) und dem langen Speicherbau Gojikken Nagaya zwischen Hishi- und Hashizume-Turm (2001 nach alten Plänen).
# Kennzeichen der Burg: Plattenwand mit weißen Kalkwülsten (Namako-kabe) unter weißem Putz und hellgraue Bleiziegel. Umrisse aus der Karte (OpenStreetMap, ODbL), Formen nach Fotos (Wikimedia Commons, S/ostasien/ref).
# Bauteile aus mark_teile_asien.py und mark_asien_burgen.py, Kachel oa_namako aus scratchpad ostasien/tex.mjs (CC0). Achsen: Schauseite nach -y, z oben, Meter
# Aufruf: blender -b --factory-startup -P mark_kanazawa.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_asien_burgen import burgdach, firstende, gaube, shachi, stabfenster  # noqa: E402
from mark_teile_asien import UNTEN, Dach, Gestellt, MalA, arbeite, boden, burgfarben, burgsockel, farben, feld, giebelwand, kanten, quaderz, rahmen, ring, saeule, welt  # noqa: E402


def mauer(N, st, r, z0, zn, z1, seiten=(0, 1, 2, 3)):
    """Wände um das Rechteck r: unten Plattenwand bis zn, darüber Putz bis z1, dazwischen eine Kalkleiste"""
    for i, (a, b) in enumerate(kanten(r)):
        if i not in seiten:
            continue
        feld(N, a, b, z0, zn, 'namako')
        feld(N, a, b, zn, z1, 'weiss')
        if st < 2:
            F, L = rahmen(a, b)
            quaderz(N, F, -L / 2, L / 2, 0., .07, zn - .06, zn + .10, 'weiss', 'hlr')


def fenster(N, st, r, z, seite, us, b=.85, h=1.0, n=3):
    """Fensterreihe mit verputzten Stäben, je Eintrag ein Paar"""
    F, _ = rahmen(*kanten(r)[seite])
    for u in us:
        if st == 2:
            stabfenster(N, F, u, z, 2 * b, h, 2)
        else:
            for k in (-.60, .60):
                stabfenster(N, F, u + k * b, z, b, h, st, n=n if st == 0 else 1)


def viereck(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def bau(N, st, x0, x1, y0, y1, z0, h, first, zn=1.9, art='irimoya', ue=1.25, quer=False, fen=(), auf=.35, sp=.44, **kw):
    """Eingeschossiger Bau auf dem Steinsockel (z0): Plattenwand, Putz, Dach. quer: First entlang y. fen: [(Seite, (Stellen...)), ...]"""
    mauer(N, st, viereck(x0, x1, y0, y1), z0, z0 + zn, z0 + h + .3)
    for s, us in fen:
        fenster(N, st, viereck(x0, x1, y0, y1), z0 + zn + .35, s, us)
    G = Gestellt(N, (x0 + x1) / 2, (y0 + y1) / 2, 90. if quer else 0.)
    A, B = ((y1 - y0) / 2, (x1 - x0) / 2) if quer else ((x1 - x0) / 2, (y1 - y0) / 2)
    D = burgdach(G, st, A + ue, B + ue, z0 + h, first, art, ue, auf=auf, hb=.36, brett=.45, rund=False, sp=sp, **({'dg': min(1.9, B * .45)} if art == 'irimoya' else {'ein': .35}), **kw)
    if art == 'kirizuma':
        giebelwand(D, -B, B, z0 + h - .2, 'weiss')
        D.giebel(holz='weiss', unter='weiss', brett=0.4, zier=None, ort=(.35, 3))
    return D, G


def fische(D, G, st, h=1.0, hb=.36):
    if st < 2:
        for v in (-1, 1):
            shachi(G, v * (D.breit(0, D.D) - .35), 0., firstende(D, hb, .25), h, max(st, 1), v, 'rand')


def zaunmauer(N, st, a, b, z, h=2.1):
    """Weiße Verbindungsmauer mit kleinem Ziegeldach (Dobei), Plattenwand unten, Schießscharten"""
    for p, q in ((a, b), (b, a)):
        F, L = rahmen(p, q)
        D = lambda u, v, zz: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, zz)
        t = N.mal.mats['namako']['breite']
        N.flaeche([D(-L / 2, .22, z), D(L / 2, .22, z), D(L / 2, .22, z + h * .5), D(-L / 2, .22, z + h * .5)], 'namako', uv=[(0, 0), (L / t, 0), (L / t, h * .5 / t), (0, h * .5 / t)])
        N.flaeche([D(-L / 2, .22, z + h * .5), D(L / 2, .22, z + h * .5), D(L / 2, .22, z + h), D(-L / 2, .22, z + h)], 'weiss')
        b_ = N.mal.mats['ziegel']['breite']
        N.flaeche([D(-L / 2, .75, z + h - .05), D(L / 2, .75, z + h - .05), D(L / 2, 0., z + h + .45), D(-L / 2, 0., z + h + .45)], 'ziegel', uv=[(0, 0), (L / b_, 0), (L / b_, .9 / b_), (0, .9 / b_)])
        N.flaeche([D(-L / 2, .20, z + h - .06), D(-L / 2, .75, z + h - .16), D(L / 2, .75, z + h - .16), D(L / 2, .20, z + h - .06)][::-1], 'weiss')
        N.flaeche([D(-L / 2, .75, z + h - .16), D(L / 2, .75, z + h - .16), D(L / 2, .75, z + h - .05), D(-L / 2, .75, z + h - .05)], 'rand')
        E = lambda zz, v: D(L / 2, v, zz)  # Stirn am Ende
        N.flaeche([E(z, .22), E(z, -.22), E(z + h - .06, -.22), E(z + h - .16, -.75), E(z + h - .05, -.75), E(z + h + .45, 0.), E(z + h - .05, .75), E(z + h - .16, .75), E(z + h - .06, .22)], 'weiss')
        for k in range(int(L / 3.2)) if st == 0 else ():
            quaderz(N, F, -L / 2 + 1.6 + k * 3.2 - .14, -L / 2 + 1.6 + k * 3.2 + .14, .22, .24, z + h * .6, z + h * .6 + .42, 'dunkel', 'houlr')
    F, L = rahmen(a, b)
    if st < 2:
        quaderz(N, F, -L / 2, L / 2, -.16, .16, z + h + .36, z + h + .68, 'rand', 'u')


def koraimon(N, st, x0, x1, y, z, breit=2.35, h=4.4):
    """Äußeres Tor (Kōraimon): zwei dicke Pfosten, Sturz, Satteldach quer zum Weg, dahinter zwei kleine Dächer über den Stützpfosten; seitlich weiße Mauer"""
    m = (x0 + x1) / 2
    for s in (-1, 1):
        x = m + s * breit
        N.quader(x - .32, y - .28, UNTEN, x + .32, y + .28, z + h, 'holz', ohne='u')
        N.quader(x - .2, y + 2.4, UNTEN, x + .2, y + 2.8, z + h - .9, 'holz', ohne='u')
        if st < 2:
            N.quader(x - .12, y + .2, z + 2.6, x + .12, y + 2.5, z + 2.95, 'holz')
            N.quader(x - .12, y + .2, z + h - 1.3, x + .12, y + 2.5, z + h - 1., 'holz')
            G = Gestellt(N, x, y + 1.7, 90.)
            D = burgdach(G, max(st, 1), 1.55, .95, z + h - .75, .62, 'kirizuma', .7, auf=.06, hb=.22, rund=False, ein=.2)
            giebelwand(D, -.86, .86, z + h - 1.0, 'weiss')
            D.giebel(holz='weiss', unter='weiss', brett=0.2, zier=None, ort=(.35, 3))
        # Mauer zwischen Torpfosten und den Türmen
        a, b = ((x0, y), (m - breit - .3, y)) if s < 0 else ((m + breit + .3, y), (x1, y))
        zaunmauer(N, st, a, b, z, 3.3)
        # Torflügel, nach innen geöffnet
        N.quader(x - s * .3 - .07, y + .3, z + .1, x - s * .3 + .07, y + 2.2, z + 3.6, 'eisen', ohne='u')
    N.quader(m - breit - .7, y - .30, z + 3.75, m + breit + .7, y + .30, z + h, 'holz')
    if st == 0:
        for k in range(-4, 5):
            N.quader(m + k * .55 - .07, y - .55, z + h, m + k * .55 + .07, y + .55, z + h + .16, 'holz')
    G = Gestellt(N, m, y)
    D = burgdach(G, st, breit + 1.35, 1.55, z + h + .30, 1.05, 'kirizuma', 1.1, auf=.14, hb=.32, rund=False, ein=.3)
    giebelwand(D, -1.42, 1.42, z + h - .02, 'weiss')
    D.giebel(holz='weiss', unter='weiss', brett=0.34, zier=None, ort=(.35, 3))


# ---------- Ishikawa-mon ----------
ISHIKAWA = (36.56541, 136.66130, 309.)


def _ishikawa(M, st):
    """Tor mit Innenhof (Masugata) auf der Seite zum Kenroku-en: links der zweigeschossige Turm, in der Mitte das äußere Tor, rechts das Turmtor quer dazu, hinten der lange Gang"""
    N = M.netz('ishikawa%d' % st)
    hs = 4.7
    s1 = max(st, 1)
    # Steinsockel: Turm und Südflügel, langer Gang, zwei Blöcke des Turmtors
    burgsockel(N, viereck(-25.2, -10.5, -17.5, -6.2), 0., hs, .9, st, krumm=1.5, block=.8)
    burgsockel(N, viereck(-18.9, -10.5, -6.6, 5.2), 0., hs - .02, .35, s1, krumm=1.4, block=.8)
    burgsockel(N, viereck(-18.9, 13.4, 4.65, 12.4), 0., hs - .01, .35, st, krumm=1.4, block=.8)
    burgsockel(N, viereck(2.5, 13.4, -16.6, -11.4), 0., hs, .45, st, krumm=1.4, block=.8)
    burgsockel(N, viereck(2.5, 13.4, -5.6, 4.7), 0., hs, .35, s1, krumm=1.4, block=.8)
    # Turm: Untergeschoss 14,2 x 10,8, umlaufendes Dach, Obergeschoss, Fußwalm; vorn ein Giebelerker
    r = viereck(-24.9, -10.8, -17.2, -6.5)
    mx, my, X, Y = -17.85, -11.85, 7.05, 5.35
    mauer(N, st, r, hs, hs + 1.9, hs + 4.6)
    fenster(N, st, r, hs + 2.35, 0, (-4.6, 4.6))
    fenster(N, st, r, hs + 2.35, 1, (-2.4, 2.4))
    fenster(N, st, r, hs + 2.35, 3, (-2.4, 2.4))
    G = Gestellt(N, mx, my)
    U = burgdach(G, st, X + 1.35, Y + 1.35, hs + 4.3, 1.45, 'rock', 1.35, tief=2.7, auf=.45, hb=.34, rund=False)
    q = (-3.3, 3.3, -5.35 - .95, 0.)
    for a, b in (((mx - 2.5, my - Y - .95), (mx + 2.5, my - Y - .95)), ((mx + 2.5, my - Y - .95), (mx + 2.5, my - Y)), ((mx - 2.5, my - Y), (mx - 2.5, my - Y - .95))):  # Erker mit Steinwurf
        feld(N, a, b, hs + .5, hs + 2.0, 'namako')
        feld(N, a, b, hs + 2.0, hs + 4.7, 'weiss')
    N.flaeche([(mx - 2.5, my - Y, hs + .5), (mx + 2.5, my - Y, hs + .5), (mx + 2.5, my - Y - .95, hs + .5), (mx - 2.5, my - Y - .95, hs + .5)], 'dunkel')
    fenster(N, st, [(mx - 2.5, my - Y - .95), (mx + 2.5, my - Y - .95), (mx + 2.5, my), (mx - 2.5, my)], hs + 2.35, 0, (0.,), 1.0)
    gaube(G, st, 0, 0., Y + 1.35, -.55, U, 3.5, 2.1, 3.4, None, 0, brett=.36, hb=.28)
    X2, Y2 = 5.3, 3.7
    r2 = [(mx + a, my + b) for a, b in ring(X2, Y2)]
    mauer(N, st, r2, hs + 4.9, hs + 6.4, hs + 8.9)
    for s, us in ((0, (-2.9, 0., 2.9)), (1, (0.,)), (2, (-2.9, 2.9)), (3, (0.,))):
        fenster(N, st, r2, hs + 6.75, s, us)
    T = burgdach(G, st, X2 + 1.5, Y2 + 1.5, hs + 8.6, 3.7, 'irimoya', 1.5, dg=1.5, auf=.6, hb=.40, brett=.5, rund=st == 0, putz=dict(fenster=None))
    fische(T, G, st, 1.1, .40)
    # Südflügel und langer Gang
    bau(N, s1, -18.6, -10.8, -6.5, 5.0, hs, 3.5, 2.3, quer=True, art='kirizuma', fen=((1, (-2.6, 2.6)),))
    L, G = bau(N, st, -18.6, 13.1, 4.95, 12.1, hs, 3.7, 2.7, fen=((0, (4.6, 8.4, 12.2)), (0, (-3.2, .6)), (2, (-12., -6., 0., 6., 12.))))
    fische(L, G, st, .9)
    # Turmtor: breiter Durchgang nach Westen, darüber das Wachgeschoss mit hohem Dach, First quer zum äußeren Tor
    for x in (2.75, 13.15):
        N.quader(x - .3, -11.45, UNTEN, x + .3, -10.75, hs, 'holz', ohne='u')
        N.quader(x - .3, -6.25, UNTEN, x + .3, -5.55, hs, 'holz', ohne='u')
        if st < 2:
            N.quader(x - .22, -9.5, UNTEN, x + .22, -9.0, hs, 'holz', ohne='u')
    N.quader(2.45, -11.6, hs - .62, 13.45, -5.4, hs, 'holz')
    N.quader(3.2, -10.7, .1, 3.36, -9.5, hs - .7, 'eisen', ohne='u')
    N.quader(3.2, -8.9, .1, 6., -8.76, hs - .7, 'eisen', ohne='u')
    y0, y1 = -16.9, 1.6
    r = viereck(2.2, 13.7, y0, y1)
    mauer(N, st, r, hs, hs + 1.8, hs + 4.3)
    N.flaeche([(2.2, y1, hs), (13.7, y1, hs), (13.7, y0, hs), (2.2, y0, hs)], 'holz')
    fenster(N, st, r, hs + 2.25, 0, (-3., 3.), 1.0, 1.2)
    fenster(N, st, r, hs + 2.25, 3, (-5.6, -1.9, 1.9, 5.6), 1.0, 1.2)
    fenster(N, st, r, hs + 2.25, 1, (-5.6, 0., 5.6), 1.0, 1.2)
    G = Gestellt(N, 7.95, (y0 + y1) / 2, 90.)
    D = burgdach(G, st, (y1 - y0) / 2 + 1.6, 5.75 + 1.6, hs + 4.0, 5.2, 'irimoya', 1.6, dg=2.2, auf=.6, hb=.44, brett=.6, rund=st == 0, putz=dict(fenster=(2, .55, .7)))
    fische(D, G, st, 1.25, .44)
    koraimon(N, st, -10.5, 2.2, -15.2, 0.)
    # Steinwälle mit weißer Mauer links und rechts: der linke fällt zur Straße tief ab
    burgsockel(N, [(-69., -23.4), (-25.6, -17.4), (-25.6, -14.4), (-69., -20.4)], -9., 3.0, 2.6, st, krumm=1.6, block=.8)
    zaunmauer(N, st, (-68.6, -22.8), (-25.4, -16.8), 3.0)
    burgsockel(N, [(13.6, -15.4), (40., -14.8), (40., -11.8), (13.6, -12.4)], -3., 3.0, 1.2, s1, krumm=1.5, block=.8)
    zaunmauer(N, st, (13.6, -14.8), (39.6, -14.2), 3.0)
    return N


def _burgfarben(M):
    weiss = (.78, .77, .73)
    farben(M, rot=weiss, weiss=weiss, ziegel=(.97, 1.0, 1.05), zhell=.37, reihe=.34, lackbild='PaintedWood009C')
    M.foto('namako', 'oa_namako', 2.4, hell=.36, farbe=(1.03, 1., .95), rau=1., schmutz=.18, var=.05, streifen=.12, patina=0, kante=0, dichte=.55, bild=True)
    M.farbton('fenstergrau', (.17, .17, .165), rau=.6, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.5)
    M.farbton('eisen', (.045, .042, .040), rau=.6, schmutz=.2, var=.1, streifen=.1, kante=0, dichte=.5)
    M.foto('holz', 'weathered_planks', 1.8, einfarbig=True, hell=.085, farbe=(1.25, 1., .78), schmutz=.3, var=.12, streifen=.2, patina=0, kante=0, dichte=.6)
    burgfarben(M, stein=(1.10, 1., .84), hell=.27)


def ishikawa(lib, aus):
    M = MalA('kanazawa-ishikawa-mon', lib, aus, name='Ishikawa-mon, Burg Kanazawa', gross=1.5, atlas=(2048, 1024, 512))
    _burgfarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _ishikawa(M, st), kaefig=(.10, .4, 1.2)[st])
    w = welt(*ISHIKAWA)
    M.fertig(*ISHIKAWA, wikidata='Q11587404', name_lokal='石川門', sicht=3000, **boden(w, ((-27, -26), (17, -26), (17, 14), (-27, 14)), 44.2, 3., 14.),
             grund=[w(x, y) for x, y in ((-26.5, -19.), (15., -18.), (15., 13.5), (-20., 13.5), (-20., -5.), (-26.5, -5.))])


# ---------- Gojikken Nagaya ----------
GOJIKKEN = (36.56565, 136.65957, 286.7)


def _lang(N, st, x0, x1, y0, y1, z0, us):
    """Zweigeschossiger Speicher: unten Plattenwand und Putz, umlaufendes Pultdach, darüber niedriges Obergeschoss"""
    m, n, A, B = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    r = viereck(x0, x1, y0, y1)
    mauer(N, st, r, z0, z0 + 1.7, z0 + 4.0)
    G = Gestellt(N, m, n)
    burgdach(G, st, A + 1.2, B + 1.2, z0 + 3.7, .85, 'rock', 1.2, tief=1.9, auf=.3, hb=.30, rund=False, sp=.5)
    r2 = viereck(x0 + .5, x1 - .5, y0 + .5, y1 - .5)
    mauer(N, st, r2, z0 + 4.3, z0 + 5.6, z0 + 7.3)
    for s in (0, 2):
        fenster(N, st, r, z0 + 2.1, s, us)
        fenster(N, st, r2, z0 + 5.85, s, us, .8, .8)
    D = burgdach(G, st, A + .8, B + .8, z0 + 7.0, 2.9, 'irimoya', 1.3, dg=1.7, auf=.4, hb=.36, brett=.45, rund=False, sp=.5)
    return D, G


def _turm(N, st, mx, my, X, Y, z0, grad=0., welle=None):
    """Eckturm mit drei Geschossen und drei Dächern (Hishi-yagura, Hashizume)"""
    G = Gestellt(N, mx, my, grad)
    mauer(G, st, ring(X, Y), z0, z0 + 1.8, z0 + 4.4)
    burgdach(G, st, X + 1.3, Y + 1.3, z0 + 4.1, 1.35, 'rock', 1.3, tief=2.5, auf=.45, hb=.32, rund=False)
    X2, Y2 = X - 1.2, Y - 1.2
    mauer(G, st, ring(X2, Y2), z0 + 5.0, z0 + 6.4, z0 + 8.7)
    U = burgdach(G, st, X2 + 1.3, Y2 + 1.3, z0 + 8.4, 1.45, 'rock', 1.3, tief=2.8, auf=.45, hb=.32, rund=False)
    X3, Y3 = X2 - 1.5, Y2 - 1.5
    mauer(G, st, ring(X3, Y3), z0 + 9.3, z0 + 10.6, z0 + 12.9)
    for s in range(4):
        w = X if s % 2 == 0 else Y
        fenster(G, st, ring(X, Y), z0 + 2.2, s, (-w * .55, w * .55))
        fenster(G, st, ring(X2, Y2), z0 + 6.75, s, (-w * .45, w * .45))
        fenster(G, st, ring(X3, Y3), z0 + 10.95, s, (-w * .25, w * .25))
    gaube(G, st, 0, 0., Y2 + 1.3, .2, U, 2.9, 1.9, 2.4, None, 0, brett=.34, hb=.26)
    D = burgdach(G, st, X3 + 1.45, Y3 + 1.45, z0 + 12.6, 3.5, 'irimoya', 1.45, dg=1.5, auf=.55, hb=.38, brett=.45, rund=False, putz=dict(fenster=None))
    fische(D, G, st, 1.1, .38)


def _gojikken(M, st):
    N = M.netz('gojikken%d' % st)
    z = 4.2
    burgsockel(N, viereck(-46.4, 40.6, -7.8, 3.2), 0., z, 1.6, st, krumm=1.6, block=.85)
    burgsockel(N, viereck(-46.6, -32.2, -17.5, -7.6), 0., z + .02, 1.6, max(st, 1), krumm=1.6, block=.85)
    burgsockel(N, viereck(40.2, 56.4, 1.6, 16.4), 0., z + .04, 1.6, max(st, 1), krumm=1.6, block=.85)
    s1 = max(st, 1)
    us = [-34.5 + 6.9 * k for k in range(11)]
    D, G = _lang(N, st, -45.8, 40.2, -7.3, 2.7, z, us)
    _turm(N, s1, -39.4, -12.4, 6.6, 5.0, z)
    _turm(N, s1, 48.3, 8.8, 7.2, 6.8, z)
    # Hashizume-mon: Turmtor links vom Turm, Durchgang quer
    burgsockel(N, viereck(-62.8, -58., -17.2, -7.4), 0., z, .6, s1, krumm=1.4, block=.85)
    N.quader(-58., -16.6, z - .6, -46., -8., z, 'holz')
    for x in (-57.6, -52., -46.6):
        N.quader(x - .3, -16.4, UNTEN, x + .3, -15.8, z, 'holz', ohne='u')
    bau(N, s1, -62.6, -46.6, -17., -7.6, z, 3.9, 3.6, fen=((0, (-5., 0., 5.)), (2, (-5., 0., 5.))))
    return N


def gojikken(lib, aus):
    M = MalA('kanazawa-gojikken-nagaya', lib, aus, name='Gojikken Nagaya, Burg Kanazawa', gross=2.4, atlas=(2048, 1024, 512))
    _burgfarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _gojikken(M, st), kaefig=(.12, .5, 1.4)[st])
    w = welt(*GOJIKKEN)
    M.fertig(*GOJIKKEN, wikidata='Q11369689', name_lokal='五十間長屋', sicht=3500, **boden(w, ((-65, -20), (59, -20), (59, 19), (-65, 19)), 46.3, 3., 16.),
             grund=[w(x, y) for x, y in ((-64., -19.), (-31., -19.), (-31., -9.5), (42., -9.5), (42., 0.), (58., 0.), (58., 18.), (39., 18.), (39., 5.), (-64., 5.))])


ALLE = {'ishikawa': ishikawa, 'gojikken': gojikken}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
