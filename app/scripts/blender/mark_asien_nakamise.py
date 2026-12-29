# Wahrzeichen Asakusa: Nakamise (Budenreihen zwischen Kaminarimon und Hozomon, die Strecke läuft hindurch) und die niedrigen Bauten im Hof vor der Haupthalle. Bauteile in mark_teile_asien.py
# Eigene Achsen: x nach Osten, y nach Norden (5 Grad gedreht), z oben, Meter. Aufruf: blender -b --factory-startup -P mark_asien_nakamise.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente  # noqa: E402
from mark_teile_asien import UNTEN, Dach, Gestellt, MalA, arbeite, bildfeld, farben, feld, giebelwand, kanten, quaderz, riegel, rindendach, ring, saeule, welt  # noqa: E402

Z = lambda px: 1 - px / 2048  # Bildzeile von oben -> v
SCHILD = lambda i: (i % 4 * .25 + .002, i % 4 * .25 + .248, Z(i // 4 % 4 * 128 + 126), Z(i // 4 % 4 * 128 + 2))
WAND = lambda i: (i * .25, i * .25 + .25, Z(1024), Z(512)) if i < 4 else (.5, .75, Z(1536), Z(1024))
LADEN, TISCH, BLENDE, DACHSCHILD = lambda i: (i * .25, i * .25 + .25, Z(1536), Z(1024)), (Z(1792), Z(1540)), (Z(1919), Z(1793)), (.75, 1., Z(1535), Z(1025))


def _stirn(N, st, L, T, s, w):
    """Stirnseite einer Reihe zur Querstraße: rote Pfosten und Balken, vorn die Ware des Eckladens, dahinter ein Rollladen, darüber ein kleines Blechvordach und ein Schild"""
    F, m = (s * L / 2, 0., s, 0.), (.15 if s > 0 else -.15)  # u läuft von außen gesehen nach rechts, vorn liegt bei s < 0 rechts
    P = lambda u, v, z: (F[0] + s * v, s * u, z)
    bild = lambda u0, u1, v, za, zb, mat, uv: bildfeld(N, [P(u0, v, za), P(u1, v, za), P(u1, v, zb), P(u0, v, zb)], mat, uv)
    h = T / 2
    vorn, hint = ((-h + .1, m), (m, h - .1)) if s > 0 else ((m, h - .1), (-h + .1, m))
    bild(*vorn, .02, .14, 2.62, 'bude', WAND(w * 3 % 5))
    bild(*hint, .02, .06, 2.62, 'bude', LADEN(w % 2))
    quaderz(N, F, -h - .02, h + .02, 0., .09, 2.60, 2.78, 'lack', 'h')
    if st == 2:
        return
    for u in (-h + .08, m, h - .08):
        quaderz(N, F, u - .07, u + .07, 0., .085, 0., 2.62, 'lack', 'hou')
    quaderz(N, F, -h, h, 0., .06, 3.42, 3.55, 'lack', 'h')
    u0 = w % 4 * .17  # Auslage unter der Ware
    a, b = vorn[0] + .12, vorn[1] - .12
    bild(a, b, .42, .14, .86, 'bude', (u0, u0 + .3, *TISCH))
    N.flaeche([P(a, .42, .86), P(b, .42, .86), P(b, .03, 1.02), P(a, .03, 1.02)], 'bude', uv=[(u0, Z(1000)), (u0 + .24, Z(1000)), (u0 + .24, Z(870)), (u0, Z(870))])
    for u, k in ((a, 0), (b, 1)):
        f = [P(u, .03, .14), P(u, .42, .14), P(u, .42, .86), P(u, .03, 1.02)]
        N.flaeche(f[::-1] if k else f, 'holz')
    # Vordach: oben grünes Blech, unten hell
    o = [P(-h - .1, .62, 2.80), P(h + .1, .62, 2.80), P(h + .1, .0, 3.00), P(-h - .1, .0, 3.00)]
    t = [(x, y, z - .07) for x, y, z in o]
    N.flaeche(o, 'dach')
    N.flaeche(t[::-1], 'putz')
    for i, j in ((0, 1), (1, 2), (3, 0)):
        N.flaeche([t[i], t[j], o[j], o[i]], 'dachrand')
    c = (vorn[0] + vorn[1]) / 2
    quaderz(N, F, c - .98, c + .98, 0., .16, 2.99, 3.43, 'putz', 'vh')
    bild(c - .98, c + .98, .16, 2.99, 3.43, 'schild', SCHILD(w * 5 % 16))


def _reihe(N, st, L, T, saat, w0=2.7):
    """Eine Budenreihe, L lang und T tief, Mitte im Ursprung, Schauseite nach -y"""
    n = max(1, round(L / w0))
    w, y0, y1 = L / n, -T / 2, T / 2
    F = (0., 0., 0., -1.)  # u = x, v = -y
    P = lambda x, y, z: (x, y, z)
    q = lambda x0, x1, y, za, zb: [(x0, y, za), (x1, y, za), (x1, y, zb), (x0, y, zb)]
    wuerfel = lambda i, m: (i * 7919 + saat * 104729 + i * i * 31) % m
    # Rückwand, Seiten, Boden
    N.flaeche([(L / 2, y1, UNTEN), (-L / 2, y1, UNTEN), (-L / 2, y1, 3.55), (L / 2, y1, 3.55)], 'putz')
    for s in (-1, 1):
        p = [(s * L / 2, -s * y1, UNTEN), (s * L / 2, s * y1, UNTEN), (s * L / 2, s * y1, 3.55), (s * L / 2, .3, 4.5), (s * L / 2, -s * y1, 3.55)]
        N.flaeche(p, 'putz')
        _stirn(N, st, L, T, s, saat + (s > 0) * 3)
    N.quader(-L / 2, y0 - .05, UNTEN, L / 2, y0 + 1.75, .14, 'boden', ohne='uh')
    ti = y0 + 1.7
    for i in range(n):
        x0, x1 = -L / 2 + w * i, -L / 2 + w * (i + 1)
        zu = wuerfel(i, 11) in (3, 8)
        if zu:  # Rollladen
            bildfeld(N, q(x0, x1, y0 + .28, .14, 2.72), 'bude', LADEN(wuerfel(i, 2)))
        else:
            bildfeld(N, q(x0, x1, ti if st < 2 else y0 + .3, .14 if st else .9, 2.72), 'bude', WAND(wuerfel(i, 5)))
            if st < 2:  # Ladentisch mit Ware
                u0 = wuerfel(i, 5) * .17
                bildfeld(N, q(x0 + .1, x1 - .1, y0 + .12, .14, .92), 'bude', (u0, u0 + .3, *TISCH))
                N.flaeche([(x0 + .1, y0 + .12, .92), (x1 - .1, y0 + .12, .92), (x1 - .1, y0 + .85, 1.12), (x0 + .1, y0 + .85, 1.12)], 'bude', uv=[(u0, Z(1000)), (u0 + .24, Z(1000)), (u0 + .24, Z(870)), (u0, Z(870))])
        if st < 2:
            if i:  # Trennwand
                N.flaeche([(x0, y0 + .2, .14), (x0, ti, .14), (x0, ti, 2.75), (x0, y0 + .2, 2.75)], 'holz')
                N.flaeche([(x0, ti, .14), (x0, y0 + .2, .14), (x0, y0 + .2, 2.75), (x0, ti, 2.75)], 'holz')
            N.quader(x0 - .08, y0 - .02, .0, x0 + .08, y0 + .16, 2.75, 'lack', ohne='uoh' if st else 'uo')
        # Leuchtschild: unten vor, oben zurück
        a, b = y0 - .62, y0 - .40
        bildfeld(N, [(x0, a, 2.62), (x1, a, 2.62), (x1, b, 3.26), (x0, b, 3.26)], 'schild', SCHILD(wuerfel(i, 16)))
        if st < 2 and not zu and wuerfel(i, 5) in (1, 4):  # kurzer Vorhang, vier Bahnen
            u0 = wuerfel(i, 4) * .25
            bildfeld(N, q(x0 + .15, x1 - .15, y0 + .30, 2.08, 2.66), 'bude', (u0, u0 + .25, Z(2047), Z(1921)))
        if st == 0:
            for t in (.27, .73):  # kleine Laternen unter dem Schild
                x = x0 + w * t
                N.quader(x - .10, y0 - .30, 2.16, x + .10, y0 - .10, 2.42, 'lampe', ohne='o')
                N.quader(x - .13, y0 - .33, 2.42, x + .13, y0 - .07, 2.47, 'dunkel', ohne='u')
    if st < 2:
        N.quader(L / 2 - .08, y0 - .02, .0, L / 2 + .08, y0 + .16, 2.75, 'lack', ohne='uo')
        N.flaeche([(-L / 2, ti, 2.74), (L / 2, ti, 2.74), (L / 2, y0 - .62, 2.62), (-L / 2, y0 - .62, 2.62)], 'putz')  # Decke
        for s in (-1, 1):  # Stirn des Schildkastens
            p = [(s * L / 2, y0 - .62, 2.62), (s * L / 2, y0, 2.62), (s * L / 2, y0, 3.55), (s * L / 2, y0 - .40, 3.26)]
            N.flaeche(p if s > 0 else p[::-1], 'putz')
    m = max(1, round(L / 5.4))
    for i in range(m):  # gestreifte Blende
        a, b = -L / 2 + L * i / m, -L / 2 + L * (i + 1) / m
        bildfeld(N, [(a, y0 - .40, 3.26), (b, y0 - .40, 3.26), (b, y0 - .46, 3.56), (a, y0 - .46, 3.56)], 'bude', (0, .5, *BLENDE))
    # grünes Blechdach
    e0, e1, X = y0 - .52, y1 + .28, L / 2 + .22
    br = N.mal.mats['dach']['breite']
    for (ya, za), (yb, zb), d in (((e0, 3.56), (.3, 4.62), 1), ((e1, 3.50), (.3, 4.62), -1)):
        h = math.hypot(yb - ya, zb - za) / br
        p = [(-X, ya, za), (X, ya, za), (X, yb, zb), (-X, yb, zb)]
        uv = [(-X / br, 0), (X / br, 0), (X / br, h), (-X / br, h)]
        N.flaeche(p if d > 0 else p[::-1], 'dach', uv=uv if d > 0 else uv[::-1])
        if st < 2:
            k = [(-X, ya, za - .12), (X, ya, za - .12), (X, ya, za), (-X, ya, za)]
            N.flaeche(k if d > 0 else k[::-1], 'dachrand')
            k = [(x, y, z - .12) for x, y, z in p]  # Unterseite des Überstands
            N.flaeche(k[::-1] if d > 0 else k, 'putz')
            for s in (-1, 1):
                k = [(s * X, ya, za - .12), (s * X, yb, zb - .12), (s * X, yb, zb), (s * X, ya, za)]
                N.flaeche(k if s * d > 0 else k[::-1], 'dachrand')
    if st < 2:
        riegel(N, (-X, .3), (X, .3), 4.56, 4.78, .30, 'dachrand', ohne='u')
        k = max(1, round(L / 11.))
        for i in range(k):  # Dachschilder 仲見世 mit Kugellampe
            x = -L / 2 + L * (i + .5) / k
            y = y0 - .05
            quaderz(N, (x, y, 0., -1.), -.78, .78, -.24, .24, 3.62, 4.74, 'putz', 'vuh')
            for s, yy in ((1, y - .245), (-1, y + .245)):
                p = [(x - s * .78, yy, 3.70), (x + s * .78, yy, 3.70), (x + s * .78, yy, 4.70), (x - s * .78, yy, 4.70)]
                bildfeld(N, p, 'schild', DACHSCHILD)
            for zz, l in ((3.60, .95), (4.70, 1.08)):
                N.quader(x - l, y - .32, zz, x + l, y + .32, zz + .13, 'lack')
            N.dreh([(0., 3.92), (.15, 3.98), (.20, 4.14), (.15, 4.30), (0., 4.36)] if st == 0 else [(0., 3.92), (.2, 4.14), (0., 4.36)], 'lampe', n=(10, 5)[st], mitte=(x - 1.02, y - .1))


# Budenreihen der Karte: (x vorn am Südende, y Süd, x vorn am Nordende, y Nord), Osten mit der Front nach Westen, danach Westen
OST = [(6.1, -139., 5.8, -112.6), (6.0, -110.9, 5.8, -77.), (5.7, -72.5, 5.5, -41.6), (5.4, -39.6, 5.1, -10.6), (5.9, -4.6, 5.6, 32.6), (4.9, 43.8, 4.6, 70.6), (4.4, 72.4, 4.4, 89.), (4.2, 90.8, 4.2, 117.4)]
WEST = [(-2.7, -139., -2.7, -111.4), (-3.4, -107.6, -3.4, -75.3), (-3.2, -71.5, -3.4, -41.8), (-3.4, -37.9, -3.4, -11.3), (-3.4, -4.2, -3.6, 32.)]


def _nakamise(M, st):
    N = M.netz('nakamise%d' % st)
    for o, (seite, l) in enumerate(((1, OST), (-1, WEST))):
        for i, (xa, ya, xb, yb) in enumerate(l):
            T, grad = 4.0, math.degrees(math.atan2(xb - xa, yb - ya))
            G = Gestellt(N, (xa + xb) / 2 + seite * T / 2, (ya + yb) / 2, -seite * 90. - grad)
            _reihe(G, st, math.hypot(xb - xa, yb - ya), T, i + 10 * o)
    return N


NAKAMISE = (35.7125, 139.7965, 5.2)


def nakamise(lib, aus):
    M = MalA('nakamise-dori', lib, aus, name='Nakamise', gross=1., atlas=(2048, 1024, 512))
    farben(M, rot=(.44, .040, .026), zhell=.2)
    kw = dict(schmutz=.10, var=.04, streifen=.05, patina=0, kante=0, bild=True)
    M.foto('bude', 'asien_nakamise', 1., rau=.7, dichte=.35, **kw)
    M.foto('schild', 'asien_nakamise', 1., rau=.4, dichte=.5, **kw)
    M.foto('dach', 'asien_titan', 1.8, einfarbig=True, hell=.20, farbe=(.50, 1.18, .82), schmutz=.35, var=.14, streifen=.3, patina=.10, kante=0, dichte=.4, dreck=(.06, .06, .05))
    M.farbton('dachrand', (.075, .19, .135), rau=.7, schmutz=.3, var=.12, streifen=.2, kante=.004, dichte=.4)
    M.foto('putz', 'asien_putz', 1.6, einfarbig=True, hell=.50, farbe=(1.02, 1., .94), rau=.95, schmutz=.35, var=.08, streifen=.35, kante=0, dichte=.3, nk=.5)
    M.farbton('boden', (.20, .072, .050), rau=.8, schmutz=.4, var=.15, streifen=0, kante=.004, dichte=.4)
    M.farbton('holz', (.115, .060, .030), rau=.75, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.25)
    M.farbton('lampe', (.86, .80, .62), rau=.5, schmutz=.05, var=.03, streifen=0, kante=0, dichte=1.)
    for st in (0, 1, 2):
        M.stufe(st, _nakamise(M, st), kaefig=(.06, .25, .8)[st])
    w = welt(*NAKAMISE)
    M.fertig(*NAKAMISE, wikidata='Q1202471', name_lokal='仲見世', deckt=[], sicht=900, grund=[w(x, y) for x, y in ((-8.2, -141.), (10.8, -141.), (10.8, 34.), (9.6, 119.), (-1.5, 119.), (-1.5, 60.), (-8.8, 34.))])


# ---------- Hof vor der Haupthalle ----------
def _pavillon(N, st, x0, y0, x1, y1, seite, h=3.1):
    """Eingeschossiger Verkaufsbau mit Fußwalmdach; seite: +1 Schauseite nach Osten, -1 nach Westen"""
    b, t = (y1 - y0), (x1 - x0)
    G = Gestellt(N, (x0 + x1) / 2, (y0 + y1) / 2, seite * 90.)
    X, Y = b / 2 - .9, t / 2 - .9
    n = max(3, round(2 * X / 2.6))
    G.quader(-X - .5, -Y - .5, UNTEN, X + .5, Y + .5, .22, 'stein', ohne='u')
    for s, (a, c) in enumerate(kanten(ring(X, Y))):
        feld(G, a, c, .22, h + .5, 'lack')
        if st == 2:
            continue
        L = math.dist(a, c)
        m = n if s % 2 == 0 else max(2, round(2 * Y / 2.6))
        for i in range(m + 1):
            f = i / m
            x, y = a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f
            if i < m:
                saeule(G, x, y, .22, h, .13, st, fuss=None, kissen=False, n=(8, 4)[st])
                g = (i + .5) / m
                F = (a[0] + (c[0] - a[0]) * g, a[1] + (c[1] - a[1]) * g, (c[1] - a[1]) / L, -(c[0] - a[0]) / L)
                w = L / m / 2 - .22
                quaderz(G, F, -w, w, .0, .04, 1.15 if s == 0 else 1.5, 2.45, 'dunkel' if s == 0 else 'weiss', 'h')
                quaderz(G, F, -w, w, .0, .05, 2.62, h - .1, 'weiss', 'h')
                if s == 0:  # Ausgabe: Tresen und weißer Vorhang mit Falten
                    quaderz(G, F, -w - .1, w + .1, 0., .42, 1.02, 1.14, 'lack', 'h')
                    quaderz(G, F, -w, w, .02, .07, 2.05, 2.45, 'weiss', 'h')
        riegel(G, a, c, h - .1, h + .16, .3, 'lack', ohne='o')
    # Satteldach aus Kupferblech mit schlichtem Firstkasten, der Giebel schaut zum Besucher. Davor ein kleines Schleppdach
    D = Dach(G, st, b / 2 + .35, t / 2 + .35, h + .55, 2.3 + .10 * t, 'kirizuma', ein=1.22, hohl=.34, auf=.24, lauf=4.5, ue=1.25, haut='kupferdach', rinde=True, dick=.17)
    rindendach(D, holz='lack', koepfe='weiss', sp=.40, echt=(), first=None, giebel=False)
    D.giebel(feld='weiss', holz='lack', brett=.40, zier='weiss', unter='rot')
    giebelwand(D, -Y, Y, h + .1, balken=((.95, Y * .72),))
    s = -seite
    z1, z0, x0_, x1_ = h + .42, h - .02, X + .02, X + 1.35
    o = [(s * x0_, -Y * .8, z1), (s * x1_, -Y * .8, z0), (s * x1_, Y * .8, z0), (s * x0_, Y * .8, z1)]
    k = 1 if s > 0 else -1
    G.flaeche(o[::k], 'kupferdach')
    if st < 2:
        G.flaeche([(p[0], p[1], p[2] - .12) for p in o][::-k], 'rot')
        for a, c in zip(o, o[1:]):
            G.flaeche([(*a[:2], a[2] - .12), (*c[:2], c[2] - .12), c, a][::k], 'kupferdach')
    return G


def _wasserhaus(N, st, x0, y0, x1, y1, h=3.3):
    """Offenes Brunnenhaus für die Handwaschung (Temizuya): rote Stützen, Zeltdach aus grünem Kupfer mit Kugelspitze, achteckiges Steinbecken"""
    mx, my, X, Y = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - .9, (y1 - y0) / 2 - .9
    G = Gestellt(N, mx, my, 90.)
    X, Y = Y, X  # der längere Zug liegt auf x
    G.quader(-X - .5, -Y - .5, UNTEN, X + .5, Y + .5, .18, 'stein', ohne='u')
    for a, c in kanten(ring(X, Y)):
        L, m = math.dist(a, c), 3 if math.dist(a, c) > 9 else 2
        for i in range(m):
            f = i / m
            saeule(G, a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f, .18, h, .17, st, fuss=None, kissen=False, n=(10, 6, 4)[st])
        riegel(G, a, c, h - .72, h - .50, .16, 'lack')
        riegel(G, a, c, h - .10, h + .20, .26, 'lack')
        riegel(G, a, c, h - .52, h - .08, .06, 'weiss')
        feld(G, a, c, h + .20, h + .62, 'weiss')
    G.flaeche([(-X, Y, h + .1), (X, Y, h + .1), (X, -Y, h + .1), (-X, -Y, h + .1)], 'lack')  # Decke
    D = Dach(G, st, X + 1.25, Y + 1.25, h + .55, 2.95, 'walm', hohl=.42, auf=.55, lauf=4.6, weit=.18, ue=1.25, haut='kupfergruen', rinde=True, dick=.18, firstl=.42)
    rindendach(D, holz='lack', koepfe='weiss', sp=.36, echt=(), first=None, giebel=False)
    z = h + .55 + 2.95
    for w, a, c in ((.78, -.32, -.02), (.90, -.02, .06), (.70, .06, .34), (.80, .34, .40)):
        if st < 2 or w == .78:
            G.quader(-w, -w, z + a, w, w, z + (c if st < 2 else .4), 'patina')
    G.dreh([(.58, z + .40), (.50, z + .62), (.26, z + .78), (.17, z + .86), (.32, z + .98), (.42, z + 1.16), (.36, z + 1.36), (.16, z + 1.52), (.0, z + 1.68)][::(1, 2, 4)[st]], 'patina', n=(14, 8, 5)[st], mitte=(0., 0.), zu=False)
    G.dreh([(1.55, .18), (1.55, .92), (1.62, .96), (1.62, 1.06), (1.38, 1.06), (1.34, .92), (0., .92)] if st < 2 else [(1.6, .18), (1.6, 1.06), (0., 1.06)], 'stein', n=8, mitte=(0., 0.), zu=False)
    G.dreh([(1.35, .97), (0., .97)], 'wasser', n=8, mitte=(0., 0.), zu=False)
    return G


def _tempelhof(M, st):
    N = M.netz('hof%d' % st)
    for k in ((-14.8, -26.6, -5.2, -12., 1), (-13.3, -6.1, -5.0, 7.3, 1), (5.4, -26.7, 15.1, -12.1, -1)):
        _pavillon(N, st, *k)
    _wasserhaus(N, st, 5.0, -6.4, 14.7, 3.3)  # quadratisch wie im Foto; nördlich davon bleibt frei, dort biegt die Strecke ab
    # Räuchergefäß Jokoro mit eigenem Dächlein (in Wirklichkeit in der Mittelachse; hier 3 m zur Seite, dort läuft die Strecke)
    x, y = -2.7, -.8
    N.dreh([(1.0, UNTEN), (1.0, .30)], 'stein', n=(16, 8, 6)[st], mitte=(x, y))
    N.dreh([(.52, .30), (.40, .48), (.62, .66), (.86, .92), (.92, 1.22), (.86, 1.42), (.98, 1.50), (.98, 1.60), (.80, 1.60), (.78, 1.36), (0., 1.34)] if st < 2 else [(.5, .3), (.9, 1.), (.95, 1.6), (0., 1.6)], 'bronze', n=(20, 10, 6)[st], mitte=(x, y), zu=False)
    if st < 2:
        for a in range(4):
            c, s = math.cos(R(45 + 90 * a)) * 1.55, math.sin(R(45 + 90 * a)) * 1.55
            saeule(N, x + c, y + s, 0., 2.75, .10, st, mat='bronze', fuss=None, kissen=False, n=(8, 4)[st])
        for a, b in kanten([(x + math.cos(R(45 + 90 * a)) * 1.55, y + math.sin(R(45 + 90 * a)) * 1.55) for a in (2, 3, 0, 1)]):
            riegel(N, a, b, 2.55, 2.75, .14, 'bronze')
    D = Dach(Gestellt(N, x, y), st, 1.75, 1.75, 2.95, 1.05, 'zelt', hohl=.4, auf=.22, weit=.06, ue=.55, haut='kupferdach', rinde=True, dick=.10)
    rindendach(D, holz='bronze', koepfe=None, sp=.30, echt=(), first=None, giebel=False)
    N.dreh([(.24, 3.92), (.20, 4.10), (.09, 4.18), (.17, 4.30), (.13, 4.44), (0., 4.56)] if st == 0 else [(.24, 3.9), (.15, 4.3), (0., 4.55)], 'patina', n=(10, 6, 4)[st], mitte=(x, y), zu=False)
    return N


HOF = (35.71435, 139.7967, 5.2)


def tempelhof(lib, aus):
    M = MalA('senso-ji-hof', lib, aus, name='Hof des Senso-ji', gross=1.2, atlas=(2048, 1024, 512))
    farben(M, rot=(.38, .036, .020), zhell=.17, reihe=.30)
    # Kupferblech: über den Ständen graugrün gealtert, am Brunnenhaus hell und grün (nach Foto)
    kw = dict(einfarbig=True, schmutz=.30, var=.14, streifen=.35, kante=0, dichte=.6, nk=.3, rau=.8)
    M.foto('kupferdach', 'asien_hiwada', 2.2, hell=.175, farbe=(.86, 1.05, .82), **kw)
    M.foto('kupfergruen', 'asien_hiwada', 2.2, hell=.33, farbe=(.80, 1.10, .62), **kw)
    M.farbton('patina', (.19, .34, .25), rau=.6, schmutz=.3, var=.12, streifen=.2, kante=.004, dichte=.9)
    M.farbton('wasser', (.045, .060, .055), rau=.12, schmutz=0, var=.05, streifen=0, kante=0, dichte=.4)
    for st in (0, 1, 2):
        M.stufe(st, _tempelhof(M, st), kaefig=(.07, .3, .8)[st])
    w = welt(*HOF)
    M.fertig(*HOF, name_lokal='浅草寺 境内', deckt=[], sicht=900, grund=[w(x, y) for x, y in ((-17., -30.), (17., -30.), (17., 11.), (-17., 11.))])


if __name__ == '__main__':
    arbeite(globals(), argumente())
