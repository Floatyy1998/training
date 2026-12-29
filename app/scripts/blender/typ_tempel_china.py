# Bautypen China und Korea: gewöhnliche Tempelhallen (grau gedeckt, wie in Peking), große Haupthalle mit doppelter gelber Traufe, Ehrentor (Paifang), koreanische Halle mit Dancheong-Malerei.
# Bauteile in mark_teile_china.py und mark_teile_asien.py; je Größe ein Modell mit eigener Zahl der Joche (worldhalle.ts wählt aus). Schauseite nach -y, First entlang x, Meter; b und t messen die Traufe
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import UNTEN, Dach, Gestellt, arbeite, feld, kanten, quaderz, rahmen, riegel, ring, saeule, treppe  # noqa: E402
from mark_teile_china import achsen, chinadach, chinafarben, dougong, malbalken, marmorgelaender, tuerfeld  # noqa: E402
from mark_china_tore import _saal  # noqa: E402
from typ_tempel_japan import _baue, wandfeld  # noqa: E402

nix = lambda *a, **k: None
HALLE = 'Schauseite -y gehört an die lange Seite des Umrisses (China: nach Süden); b und t sind die Traufe, Treppe und Terrasse ragen vorn weiter heraus'


def _terrasse(N, st, px, py, vorn, z, tw, gel=False):
    """Steinterrasse px mal py (halbe Maße), vorn um vorn tiefer, mit Randplatten, Mitteltreppe (halbe Breite tw) und auf Wunsch Steingeländer"""
    y0 = -py - vorn
    N.quader(-px, y0, UNTEN, px, py, z - .14, 'terrasse', ohne='uo')
    N.quader(-px - .06, y0 - .06, z - .16, px + .06, py + .06, z, 'marmor', ohne='')
    treppe(N, (0., y0 - .085, 0, -1), tw, z * 1.9, 0., z, st, mat='marmor', wange=.32, steig=.16)
    if gel and st < 2:
        g = .22
        for a, b in (((-px + g, y0 + g), (-tw - .32, y0 + g)), ((tw + .32, y0 + g), (px - g, y0 + g)), ((px - g, y0 + g), (px - g, py - g)), ((-px + g, py - g), (-px + g, y0 + g))):
            marmorgelaender(N, a, b, z, .95, st, sp=1.5, voll=False)


def _tempel(M, st):
    """Fünf Joche, einfaches Fußwalmdach mit grauen Ziegeln, vorn offener Säulengang, rote Gittertüren, Seiten und Rücken aus grauem Backstein"""
    N = M.netz('tempel_china%d' % st)
    fx, Y, gang, z, hs, balken = (3.4, 3.7, 4.2, 3.7, 3.4), 5.1, 1.9, 1.15, 3.75, .95
    xs = achsen(fx)
    X, zb, zd, r = xs[-1], z + hs, z + hs + balken, .21
    yi = -Y + gang
    _terrasse(N, st, X + 1.5, Y + 1.4, .9, z, 2.0)
    for x in xs:
        if st < 2 or abs(x) > X - .1 or abs(x) < 2.2:
            saeule(N, x, -Y, z, zd, r, st, fuss=None, stein='marmor', n=(12, 6, 4)[st])
        if st < 2:
            saeule(N, x, yi, z, zd, r * .9, st, fuss=None, kissen=False, n=(10, 5)[st])
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        tuerfeld(N, (a, yi), (b, yi), z, zb, st, 'tuer' if 0 < i < 4 else 'fenster')
        feld(N, (a, yi), (b, yi), zb - .02, zd, 'gruen')
    l = Y - .15  # Backsteinwände mit Steinsockel
    for s in (-1, 1):
        F = (s * X, .15, s, 0.)
        quaderz(N, F, -l, l, -.45, .28, z, zb + .03, 'backstein', 'u')
        quaderz(N, F, -l - .03, l + .03, .2, .34, z, z + .75, 'marmor', 'uh') if st < 2 else None
    F = (0., Y, 0, 1)
    quaderz(N, F, -X - .28, X + .28, -.45, .28, z, zb + .03, 'backstein', 'uh')
    if st < 2:
        quaderz(N, F, -X - .31, X + .31, .2, .34, z, z + .75, 'marmor', 'uh')
        quaderz(N, F, -1.15, 1.15, .27, .36, z, z + 2.7, 'rot', 'uh')
    N.flaeche([(-X, yi, zd - .06), (X, yi, zd - .06), (X, -Y, zd - .06), (-X, -Y, zd - .06)], 'gruen')
    for s in (0, 2):
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            malbalken(N, *(((a, -Y), (b, -Y)) if s == 0 else ((b, Y), (a, Y))), zb, balken, st, i % 2, vor=r * .75, d=r * 1.5)
    for s in (-1, 1):
        for i, (a, b) in enumerate(((-Y, 0.), (0., Y))):
            malbalken(N, *(((s * X, a), (s * X, b)) if s > 0 else ((s * X, b), (s * X, a))), zb, balken, st, i % 2, vor=r * .75, d=r * 1.5)
    dougong(N, X + .1, Y + .1, zd, .62, .55, st, sp=.62, nasen=False)
    chinadach(N, st, X + 1.95, Y + 1.95, zd + .52, 4.9, 'irimoya', tiere=3, kopf=1.35, relief=False, dg=2.7, ein=.75, ue=1.95, hohl=.34, auf=.72, lauf=4.6, weit=.35, dick=.12, first=dict(hb=.36, hh=.62, gb=.26, gh=.28, tier=.28))
    return N


def _klein(M, st, name='tempel_china_klein', fx=(3.1, 3.5, 3.1), Y=3.6, gang=1.35, z=.7, hs=3.1, balken=.7, r=.16, hoch=3.3, mauer='backstein', tw=1.5):
    """Satteldach zwischen gemauerten Giebeln. Grau: Nebenhalle, Torhalle oder Dorftempel mit drei Jochen; gelb mit roten Mauern: die Höfe der Verbotenen Stadt"""
    N = M.netz('%s%d' % (name, st))
    xs = achsen(fx)
    X, zb, zd, yi = xs[-1], z + hs, z + hs + balken, -Y + gang
    _terrasse(N, st, X + .75, Y + .7, .5, z, tw)
    for x in xs[1:-1]:
        saeule(N, x, -Y, z, zd, r, st, fuss=None, stein='marmor', n=(12, 6, 4)[st])
        saeule(N, x, yi, z, zd, r * .9, st, fuss=None, kissen=False, n=(10, 5)[st]) if st < 2 else None
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        tuerfeld(N, (a, yi), (b, yi), z, zb, st, 'tuer' if i == len(fx) // 2 or (len(fx) > 9 and i % 4 == 2) else 'fenster')
        feld(N, (a, yi), (b, yi), zb - .02, zd, 'gruen')
        malbalken(N, (a, -Y), (b, -Y), zb, balken, st, i % 2, vor=r * .75, d=r * 1.5)
    N.flaeche([(-X, yi, zd - .04), (X, yi, zd - .04), (X, -Y, zd - .04), (-X, -Y, zd - .04)], 'gruen')
    D = Dach(N, st, X + .55, Y + .95, zd - .02, hoch, 'kirizuma', ein=.14, ue=.95, hohl=.32, auf=0., dick=.10)
    D.hornig = False
    D.decke().traufe(leiste='rot', koepfe='gold', holz='gruen', unter='rot', spitze='gruen', echt=(), rund=st == 0)
    D.firste(hb=.30, hh=.50, gb=.26, gh=.20, ende=.22, fallend=0.)
    D.giebel(feld=mauer, holz=mauer if mauer == 'backstein' else 'rot', brett=.30, zier=None, unter=mauer, ort=(.36, 6))
    for s in (-1, 1):  # Giebelmauern bis unter das Dach
        F, y1 = (s * (X + .12), 0., s, 0.), Y + .55
        quaderz(N, F, -y1, y1, -.36, .29, z, zd - .1, mauer, 'uo')
        quaderz(N, F, -y1 - .03, y1 + .03, .2, .33, z, z + .7, 'marmor', 'uh') if st < 2 else None
        zt = lambda y: D.P(0, X, D.B - abs(y), -.16)[2]
        n = (8, 4, 2)[st]
        ys = [-y1 + 2 * y1 * k / n for k in range(n + 1)]
        p = [(s * (X + .41), ys[0], zd - .11), (s * (X + .41), ys[-1], zd - .11)] + [(s * (X + .41), y, zt(y)) for y in ys[::-1]]
        N.flaeche(p if s > 0 else p[::-1], mauer, plan=M.plan((s, 0, 0)))
        for k in (-1, 1):  # schmale Stirn der Mauer zwischen Wand und Traufe
            quaderz(N, (s * (X + .12), k * y1, 0, k), -.29 if s * k < 0 else -.36, .36 if s * k < 0 else .29, -.02, .0, zd - .11, zt(y1), mauer, 'hlrou')
    quaderz(N, (0., Y, 0, 1), -X, X, -.3, .25, z, zd, mauer, 'uhlr')
    return N


def _gross(M, st):
    """Sieben Joche mit Umgang, doppelte Traufe, gelb glasiert, Terrasse mit Steingeländer: Haupthalle eines kaiserlichen Tempels"""
    N = M.netz('tempel_china_gross%d' % st)
    fx = [3.2, 4.6, 4.9, 5.8, 4.9, 4.6, 3.2]
    z, X = 1.8, sum(fx) / 2
    _terrasse(N, st, X + 2.4, 8.6 + 2.2, 3.0, z, 3.2, gel=True)
    _saal(N, st, fx, 8.6, 3.2, z, 4.2, .33, balken=1.2, dh=.95, aus=1.05, ueber=2.35, unten=(3.0, 2.35), dg=3.6, kopf=2.2, sp=.72, gangseite=3.2, wandseite='mauer', hinten='mauer', nasen=False, maru=st == 0,
          oben=dict(x=X - 3.3, y=5.5, h=1.15, hoch=6.2, ueber=2.35, balken=.85), first=dict(hb=.46, hh=.85, gb=.32, gh=.36, tier=.34), rund=(12, 5))
    if st == 0:
        for s in (-1, 1):  # Räuchergefäße
            N.dreh([(.42, z), (.40, z + .15), (.24, z + .25), (.24, z + .45), (.5, z + .7), (.52, z + 1.0), (.6, z + 1.05), (.6, z + 1.12), (.44, z + 1.12), (0., z + 1.0)], 'bronze', n=10, mitte=(s * 5.6, -11.9), zu=False)
    return N


def _paifang(M, st):
    """Ehrentor mit drei Durchgängen: vier rote Pfosten auf Steinen mit Schrägstützen, bemalte Balken, drei kleine Dächer auf Konsolen"""
    N = M.netz('paifang%d' % st)
    xs, r = (-5.6, -2.35, 2.35, 5.6), .24
    for x, h in zip(xs, (5.1, 6.7, 6.7, 5.1)):
        N.quader(x - .62, -.62, UNTEN, x + .62, .62, .35, 'marmor', ohne='u')
        N.quader(x - .42, -.42, .3, x + .42, .42, 1.35, 'marmor', ohne='u')
        saeule(N, x, 0., 1.3, h, r, st, fuss=None, kissen=False, n=(12, 6, 4)[st])
        for s in (-1, 1) if st < 2 else ():  # Schrägstützen vorn und hinten
            w, za, zb, ya, yb = .09, .1, h * .72, s * 2.3, s * .1
            q = [[(x + e * w, y + v, zz) for e in (-1, 1)] for y, zz, v in ((ya, za, 0.), (yb, zb, 0.), (yb, zb + .26, 0.), (ya, za + .26, 0.))]
            for i in range(4):
                a, b = q[i], q[(i + 1) % 4]
                f = [a[0], a[1], b[1], b[0]]
                N.flaeche(f if s > 0 else f[::-1], 'lack')
            for e in (0, 1):
                f = [k[e] for k in q]
                N.flaeche(f if (e == 1) == (s < 0) else f[::-1], 'lack')
            N.quader(x - .3, ya - .3, UNTEN, x + .3, ya + .3, .22, 'marmor', ohne='u')
    for x0, x1, z0, haupt in ((xs[0], xs[1], 3.75, False), (xs[1], xs[2], 5.0, True), (xs[2], xs[3], 3.75, False)):
        a, b = (x0, 0.), (x1, 0.)
        for p, q in ((a, b), (b, a)):
            malbalken(N, p, q, z0, .52, st, 0, vor=.15, d=.3, schmal=False, unten=False)
            malbalken(N, p, q, z0 + 1.0, .5, st, 1, vor=.15, d=.3, schmal=False, unten=False)
            feld(N, p, q, z0 + .5, z0 + 1.02, 'blau' if haupt else 'gruen', vor=.05)
            if st < 2 and haupt:  # Namenstafel ohne Schrift
                F, L = rahmen(p, q)
                quaderz(N, F, -1.15, 1.15, .05, .12, z0 + .53, z0 + .99, 'gold', 'h')
                quaderz(N, F, -1.07, 1.07, .12, .14, z0 + .58, z0 + .94, 'blau', 'h')
        for z in (z0, z0 + 1.0):
            N.flaeche([(x0, .15, z), (x1, .15, z), (x1, -.15, z), (x0, -.15, z)], 'gruen')
        N.flaeche([(x0, -.15, z0 + .52), (x1, -.15, z0 + .52), (x1, .15, z0 + .52), (x0, .15, z0 + .52)], 'gruen')
        zt, w, G = z0 + 1.5, (x1 - x0) / 2, Gestellt(N, (x0 + x1) / 2, 0.)
        dougong(G, w + .12, .30, zt, .72, .62, st, sp=.46, nasen=False)
        chinadach(G, st, w + (1.0 if haupt else .82), 1.25, zt + .58, 1.05 if haupt else .95, 'walm', tiere=3, kopf=.62 if haupt else .5, first=dict(hb=.20, hh=.30, gb=.15, gh=.14, tier=.15), ue=.95, hohl=.3, auf=.30, lauf=1.3, weit=.14, dick=.08)
    return N


# ---------- Höfe der Verbotenen Stadt ----------
PALAST = {  # Name: Jochbreiten, halbe Tiefe, Gang, Sockel, Säulenhöhe, Balken, Anstieg des Dachs; b, t, h
    'palast_china': ((3.4, 3.6, 4.0, 3.6, 3.4), 3.9, 1.4, .8, 3.4, .75, 3.7, 19.6, 9.7, 9.6),
    'palast_china_klein': ((3.2, 3.6, 3.2), 3.0, 1.1, .5, 2.9, .6, 2.8, 11.6, 7.9, 7.6),
    'palast_china_breit': ((3.6, 3.8, 3.8, 4.4, 3.8, 3.8, 3.6), 5.0, 1.6, .9, 3.8, .85, 4.7, 28.4, 11.9, 11.2),
    'palast_china_lang': ((3.5,) * 5 + (3.9,) + (3.5,) * 5, 4.1, 1.4, .8, 3.5, .75, 3.9, 40.4, 10.1, 9.9),
    'palast_china_reihe': ((3.6,) * 7 + (4.0,) + (3.6,) * 7, 4.5, 1.4, .8, 3.5, .75, 4.2, 56., 10.9, 10.2),
}


def _palast(name):
    fx, Y, gang, z, hs, balken, hoch, *_ = PALAST[name]
    return lambda M, st: _klein(M, st, name, fx, Y, gang, z, hs, balken, .19, hoch, 'mauer', 1.7)


def palast(lib, aus, name='palast_china'):
    b, t, h = PALAST[name][7:]
    _baue(name, 'Hofgebäude der Verbotenen Stadt', lib, aus, _palast(name), _gelb, b, t, h, HALLE + '; gelb glasiertes Satteldach, rote Mauern', atlas=(1024, 1024, 512))


def palast_klein(lib, aus):
    palast(lib, aus, 'palast_china_klein')


def palast_breit(lib, aus):
    palast(lib, aus, 'palast_china_breit')


def palast_lang(lib, aus):
    palast(lib, aus, 'palast_china_lang')


def palast_reihe(lib, aus):
    palast(lib, aus, 'palast_china_reihe')


# ---------- Korea ----------
def _korea(M, st, name='tempel_korea', fx=(3.0, 3.3, 3.8, 3.3, 3.0), Y=4.6, hs=3.75, hoch=4.6, ue=2.35, kon=1., z=1.0):
    """Koreanische Haupthalle: rotbraune Säulen, grüne Balken und Konsolen mit Dancheong-Malerei, grün gerahmte Gittertüren, hellgelber Putz, stark aufgeschwungenes graues Dach mit weißen Firstkanten"""
    N = M.netz('%s%d' % (name, st))
    rg = riegel if st < 2 else nix
    xs, ys = achsen(fx), [-Y, 0., Y]
    X, H, r = xs[-1], z + hs, .20
    N.quader(-X - 1.5, -Y - 1.5, UNTEN, X + 1.5, Y + 1.5, z, 'terrasse', ohne='u')
    for a, b in kanten(ring(X + 1.5, Y + 1.5)) if st == 0 else ():
        riegel(N, a, b, z - .2, z + .03, .5, 'marmor', vor=-.2, ohne='u')
    d = fx[1] + fx[2] / 2 + .6
    for x0 in (0.,) if len(fx) < 5 else (-d, 0., d):
        treppe(N, (x0, -Y - 1.5, 0, -1), 1.05, z * 1.4, 0., z, st, mat='marmor', wange=.22, steig=.2)
    for x in xs:
        for y in ys:
            if (abs(x) > X - .1 or y) and (st < 2 or y <= 0):
                saeule(N, x, y, z, H, r, st, fuss=None, stein='marmor', n=(12, 6, 4)[st])
    zt = z + hs * .72
    for s, (a, b) in enumerate(kanten(ring(X, Y))):
        F0, L = rahmen(a, b)
        Q = (xs, ys)[s % 2]
        p = lambda u: (F0[0] - F0[3] * u, F0[1] + F0[2] * u)
        for i, (u0, u1) in enumerate(zip(Q, Q[1:])):
            wandfeld(N, p(u0), p(u1), z, H, 'gitter' if s == 0 else 'putz', st, zt, holz='tuergruen')
            malbalken(N, p(u0), p(u1), H - .62, .62, st, i % 2, vor=r * .7, d=r * 1.4, schmal=False)
            if s == 0:
                feld(N, p(u0), p(u1), zt, H - .5, 'tuergruen', vor=.03)
            elif st < 2:
                quaderz(N, (*p((u0 + u1) / 2), F0[2], F0[3]), -.08, .08, 0, .10, z + .2, zt, 'lack', 'hou')
        rg(N, a, b, z, z + .22, .26, 'lack')
        rg(N, a, b, zt - .02, zt + .16, .28, 'lack')
        if s:
            rg(N, a, b, z + (zt - z) * .42, z + (zt - z) * .42 + .14, .24, 'lack')
    dougong(N, X + .08, Y + .08, H, .78 * kon, .72 * kon, st, sp=.60)
    A, B = X + ue, Y + ue
    D = Dach(N, st, A, B, H + .78 * kon + .08 - .10 * ue, hoch, 'irimoya', dg=.38 * B, ein=.85, hohl=.40, auf=.95 * kon, lauf=A * .8, weit=.40, ue=ue, dick=.12, stark=2.)
    D.hornig = False
    D.decke().traufe(leiste='rot', koepfe='gold', holz='gruen', unter='gruen', spitze='gruen', echt=(), rund=st == 0)
    D.firste(hb=.40, hh=.62, gb=.32, gh=.34, ende=.55)
    D.giebel(feld='rotbraun', holz='rot', brett=.55, zier=None, unter='rot')
    if st < 2:  # weiße Kalkkanten oben an den Seiten des Hauptfirsts
        W, n = D.breit(0, D.D), 8 if st == 0 else 4
        zf = lambda q: D.P(0, q * W, D.D, .02)[2] + .62 + .55 * abs(q) ** 5
        for i in range(n):
            q0, q1 = 2 * i / n - 1, 2 * (i + 1) / n - 1
            for v in (-1, 1):
                p = [(q0 * W, v * .215, zf(q0) - .30), (q1 * W, v * .215, zf(q1) - .30), (q1 * W, v * .215, zf(q1) - .06), (q0 * W, v * .215, zf(q0) - .06)]
                N.flaeche(p if v < 0 else p[::-1], 'kalk')
    return N


def _korea_klein(M, st):
    return _korea(M, st, 'tempel_korea_klein', fx=(2.6, 3.0, 2.6), Y=2.9, hs=3.1, hoch=3.2, ue=1.75, kon=.8, z=.8)


# ---------- Farben und Ausgabe ----------
def _bronze(M):
    M.farbton('bronze', (.045, .050, .046), rau=.42, schmutz=.3, var=.15, streifen=.1, kante=.004, dichte=.8)


def _grau(M):
    chinafarben(M, glasur=(.125, .128, .126), reihe=.32, rot=(.30, .040, .026), marmor=(.42, .405, .37))
    alt = dict(einfarbig=True, schmutz=.35, var=.10, streifen=.25, moos=0, kante=.01, nk=.8, dichte=.5)
    M.foto('backstein', 'asien_mauer', 3.0, hell=.20, farbe=(1.0, 1., .98), **alt)
    M.foto('terrasse', 'asien_mauer', 3.0, hell=.24, farbe=(1.02, 1., .95), **alt)


def _gelb(M):
    chinafarben(M, reihe=.36)
    M.foto('terrasse', 'Granite002B', 1.8, einfarbig=True, hell=.44, farbe=(1.03, 1., .92), schmutz=.4, var=.1, streifen=.3, moos=0, kante=.01, nk=.5, dichte=.5)
    _bronze(M)


def _torfarben(M):
    chinafarben(M, reihe=.24, glasur=(.052, .165, .082), rot=(.40, .036, .022))


def _koreafarben(M):
    chinafarben(M, glasur=(.105, .110, .115), reihe=.32, rot=(.26, .050, .030), marmor=(.46, .44, .40))
    M.dachreihen = 8  # runde Reihen wie auf dem Foto von Tongdosa, einzelne heller verwittert
    M.foto('ziegel', 'asien_kawara8', .33 * 8, einfarbig=True, hell=.095, farbe=(.97, 1., 1.06), schmutz=.25, var=.12, streifen=.30, patina=.08, kante=0, dichte=.45, dreck=(.05, .05, .05))
    mal = dict(schmutz=.12, var=.05, streifen=.04, kante=0, dichte=.6)  # Dancheong: Grün und Zinnober, nicht das Blau und Gold der chinesischen Paläste
    M.foto('china', 'asien_dancheong', 1., farbe=(.52, .52, .52), rau=.8, bild=True, patina=0, **mal)  # im Schatten der tiefen Traufe, auf Fotos fast schwarzgrün
    M.foto('sparren', 'asien_dansparren', 1.28, farbe=(.34, .34, .32), **mal)
    M.foto('koepfe', 'asien_dankopf', 1.28, farbe=(.55, .55, .55), **mal)
    M.farbton('gruen', (.032, .105, .068), rau=.75, schmutz=.3, var=.10, streifen=.05, kante=0, dichte=.6)
    M.farbton('blau', (.032, .092, .062), rau=.75, schmutz=.3, var=.10, streifen=.05, kante=0, dichte=.6)
    alt = dict(schmutz=.12, var=.05, streifen=.05, kante=0, dichte=.7)
    M.foto('terrasse', 'Granite002B', 1.8, einfarbig=True, hell=.36, farbe=(1.03, 1., .92), schmutz=.4, var=.12, streifen=.3, moos=0, kante=.012, nk=.6, dichte=.5)
    M.foto('weiss', 'asien_putz', 1.6, einfarbig=True, hell=.50, farbe=(1.16, 1., .66), rau=.95, schmutz=.12, var=.04, streifen=.1, patina=0, kante=0, dichte=.7, nk=.5)
    M.farbton('papierwand', (.62, .57, .47), rau=.9, **alt)
    M.farbton('gitterfern', (.13, .19, .15), rau=.9, **alt)
    M.farbton('tuergruen', (.040, .150, .105), rau=.75, **alt)
    M.farbton('rotbraun', (.23, .055, .035), rau=.8, **alt)
    M.farbton('kalk', (.68, .67, .63), rau=.95, schmutz=.35, var=.08, streifen=.2, kante=0, dichte=.8)


def tempel(lib, aus):
    _baue('tempel_china', 'Tempelhalle, China', lib, aus, _tempel, _grau, 21.8, 14.1, 12.8, HALLE + '; 5 Joche')


def tempel_klein(lib, aus):
    _baue('tempel_china_klein', 'Kleine Tempelhalle, China', lib, aus, _klein, _grau, 10.8, 9.1, 9.2, HALLE + '; 3 Joche', atlas=(1024, 1024, 512))


def tempel_gross(lib, aus):
    _baue('tempel_china_gross', 'Große Tempelhalle, China', lib, aus, _gross, _gelb, 35.9, 21.9, 20., HALLE + '; 7 Joche, doppelte Traufe')


def paifang(lib, aus):
    _baue('ehrentor_china', 'Ehrentor, China', lib, aus, _paifang, _torfarben, 13., 5.2, 8.9, 'b quer zum Weg, Durchgang in der Mitte 4,2 m breit und 5 m hoch', atlas=(1024, 1024, 512), dehn={'b': [.75, 1.6], 't': [.8, 1.3], 'h': [.8, 1.4]})


def korea(lib, aus):
    _baue('tempel_korea', 'Tempelhalle, Korea', lib, aus, _korea, _koreafarben, 21.1, 13.9, 12.1, HALLE + '; 5 Felder')


def korea_klein(lib, aus):
    _baue('tempel_korea_klein', 'Kleine Tempelhalle, Korea', lib, aus, _korea_klein, _koreafarben, 11.7, 9.3, 8.6, HALLE + '; 3 Felder', atlas=(1024, 1024, 512))


if __name__ == '__main__':
    arbeite(globals(), argumente())
