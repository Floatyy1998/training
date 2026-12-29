# Wahrzeichen Kioto: Fushimi Inari (Turmtor, Hallen, Torii-Tunnel), Kiyomizu-dera (Halle mit Bühne, Pagode, Tor). Bauteile in mark_teile_asien.py
# Eigene Achsen je Bau: Schauseite nach -y, z oben, Meter. Aufruf: blender -b --factory-startup -P mark_asien_kyoto.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente  # noqa: E402
from mark_teile_asien import (BILD, UNTEN, Dach, Gestellt, MalA, arbeite, farben, feld, froschbein, gelaender, giebelwand, kanten, karahafu, konsole, konsolkranz, laterne, pagode, quaderz, rahmen, riegel, rindendach, ring, saeule,  # noqa: E402,F401
                              spitze, staebe, steinlaterne, treppe, vordach, welt, zaun, bildfeld, namenstafel, schriftfarben)
from mark_figuren_asien import waechter, zuijin  # noqa: E402

nix = lambda *a, **k: None


def schreinfarben(M, rot=(.56, .070, .026), rinde=.085, **kw):
    """Zinnober, Weiß, Gold, Rinde: Grundausstattung der Schreine"""
    farben(M, rot=rot, zhell=kw.pop('zhell', .16), reihe=kw.pop('reihe', .30), **kw)
    M.foto('rinde', 'asien_hiwada', 1.4, einfarbig=True, hell=rinde, farbe=(1.18, 1., .80), schmutz=.35, var=.16, streifen=.25, moos=.05, kante=0, dichte=.7, rau=1.)
    M.foto('koepfe', 'asien_koepfe', 1.28, einfarbig=True, hell=.42, farbe=(1.45, 1., .30), dichte=.7, schmutz=.1, var=.03, streifen=0, kante=0)
    M.farbton('kasten', (.050, .034, .026), rau=.6, schmutz=.2, var=.1, streifen=.1, kante=.003, dichte=.8)
    M.farbton('schwarz', (.016, .015, .015), rau=.45, schmutz=.2, var=.1, streifen=0, kante=.004, dichte=.8)
    M.farbton('kupfer', (.13, .27, .21), rau=.62, schmutz=.35, var=.16, streifen=.3, kante=.004, dichte=.9)
    M.farbton('zier', (.10, .26, .17), rau=.6, schmutz=.4, var=.4, streifen=0, kante=0, dichte=1.5)
    M.farbton('gelb', (.62, .43, .12), rau=.8, schmutz=.15, var=.08, streifen=0, kante=0, dichte=.8)


def fuchs(N, x, y, z, st, dreh=0., gross=1., offen=False, mat='kupferalt', latz='latz'):
    """Sitzender Fuchs (Kitsune) aus Bronze mit aufgerecktem Schweif und rotem Latz, Blick nach -y, 2,2 m hoch bei gross=1"""
    from mark_figur import netzhaut
    ab = N.marke()
    T = [.10, ('e', (0, .42, .42), (.27, .36, .34)), ('k', (0, .34, .55), (0, -.02, 1.02), .27, .23), ('e', (0, -.08, .98), (.21, .20, .24)),
         ('k', (0, -.08, 1.12), (0, -.17, 1.55), .17, .12)]
    for s in (-1, 1):
        T += [.05, ('k', (s * .17, -.12, .92), (s * .17, -.20, .45), .105, .07), ('k', (s * .17, -.20, .45), (s * .17, -.24, .08), .065, .06), ('e', (s * .17, -.31, .05), (.075, .13, .055)),
              ('e', (s * .27, .33, .34), (.13, .27, .27), ('x', -25)), ('k', (s * .29, .20, .14), (s * .28, -.02, .07), .08, .06)]
    T += [.04, ('e', (0, -.23, 1.70), (.165, .20, .17)), ('k', (0, -.34, 1.67), (0, -.60, 1.60), .105, .045)]
    if offen:
        T += [('k', (0, -.32, 1.60), (0, -.50, 1.47), .07, .04)]
    for s in (-1, 1):
        T += [.02, ('k', (s * .11, -.16, 1.82), (s * .16, -.12, 2.02), .075, .055), ('k', (s * .16, -.12, 2.02), (s * .18, -.10, 2.18), .05, .012), ('e', (s * .085, -.37, 1.75), (.035, .05, .025))]
    T += [.06, ('k', (0, .70, .16), (.03, .90, .60), .09, .15), ('k', (.03, .90, .60), (.02, .92, 1.15), .16, .18), ('k', (.02, .92, 1.15), (0, .80, 1.72), .17, .03)]
    P, Q = netzhaut(T, (.075, .13, .24)[st], .06)
    pl = [N.mal.plan(n) for n in ((1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1))]
    import numpy as np
    P = np.asarray(P, float)
    for q in Q:
        a, b, c = (P[int(i)] for i in (q[0], q[1], q[2]))
        n = np.cross(b - a, c - a)
        l = np.linalg.norm(n)
        if l < 1e-9:
            continue
        n /= l
        k = 0 if n[0] > .6 else 1 if n[0] < -.6 else 4 if n[2] > .75 else 2 if n[1] < 0 else 3
        N.flaeche([tuple(P[int(i)]) for i in q], mat, plan=pl[k])
    if latz and st < 2:  # Latz: kurzer, vorn tiefer Umhang
        n = (14, 8)[st]
        for i in range(n):
            w0, w1 = (2 * math.pi * k / n for k in (i, i + 1))
            o = lambda w: (math.sin(w) * .165, -.13 - math.cos(w) * .165, 1.42)
            u = lambda w: (math.sin(w) * (.30 + .02 * math.cos(9 * w)), -.10 - math.cos(w) * (.31 + .02 * math.cos(9 * w)), 1.13 - .10 * max(0, math.cos(w)))
            N.flaeche([u(w0), u(w1), o(w1), o(w0)], latz)
            N.flaeche([o(w0), o(w1), u(w1), u(w0)], latz)
    N.strecke(gross, gross, gross, ab=ab)
    N.drehe(dreh, ab=ab)
    N.schiebe(x, y, z, ab=ab)


# ---------- Turmtor (Romon) mit Rindendach: Fushimi und Kiyomizu ----------
def _romon(N, st, X, Y, H, zb, X2, Y2, H2, dach, hs=.28, sp=.40, latten='gruen', zwischen='gelb', tafel='fushimi', front=(.55, .66), rinne=True, gold='gold', wappen=True, raum='weiss', oben='gruen'):
    """Zweigeschossiges Tor mit drei Feldern, Durchfahrt in der Mitte, Umgang, Fußwalmdach aus Rinde. dach: (A, B, z0, hoch, dg, ein); latten=None: Seitenfelder offen; oben='weiss': Obergeschoss mit drei weißen Feldern je Achse statt grüner Fenster"""
    rg = riegel if st < 2 else nix
    r = .29
    for x in X:
        for y in Y:
            saeule(N, x, y, 0., H, r, st, fuss='schwarz' if st < 2 and oben == 'gruen' else None, fh=.7, kissen=True)
    for s in (-1, 1):  # Wächterräume
        x0, x1 = sorted((s * X[2], s * X[3]))
        N.quader(x0 - .2, Y[0] - .2, UNTEN, x1 + .2, Y[-1] + .2, .16, 'stein', ohne='u')
        for a, b, art in (((x0, Y[0]), (x1, Y[0]), 'vorn'), ((x1, Y[-1]), (x0, Y[-1]), 'vorn'), ((s * X[3], -s * Y[-1]), (s * X[3], s * Y[-1]), 'wand'), ((s * X[2], s * Y[-1]), (s * X[2], -s * Y[-1]), 'gang')):
            rg(N, a, b, H - .32, H, .30, 'lack')
            rg(N, a, b, .16, .42, .26, 'lack')
            if art == 'vorn' and not latten:
                feld(N, a, b, H - .76, H - .32, 'weiss', vor=-.05)
                rg(N, a, b, H - 1.0, H - .76, .22, 'lack')
            elif art == 'vorn':
                rg(N, a, b, H - 1.0, H - .76, .22, 'lack')
                feld(N, a, b, H - .76, H - .32, 'dunkel', vor=-.05)
                rg(N, a, b, 1.62, 1.82, .22, 'lack')
                staebe(N, a, b, .42, 1.62, latten, st, t=.13, d=.045, dahinter='dunkel')
                if st == 0:
                    F, L = rahmen(a, b)
                    for i in range(round(L / .17)):
                        u = -L / 2 + L * (i + .5) / round(L / .17)
                        quaderz(N, F, u - .035, u + .035, -.02, .02, 1.82, 2.05, latten, 'uoh')
                    froschbein(N, F, .9, .40, H - .75, 'zier')
                if zwischen and st < 2:
                    feld(N, a, b, H - 1.62, H - 1.0, zwischen, vor=-.14, plan=False)
                    feld(N, a, b, H - 1.17, H - 1.0, 'blau', vor=-.12, plan=False)
            elif art == 'wand':
                feld(N, a, b, .42, H - .32, 'weiss', vor=.02)
                feld(N, b, a, .16, H - .32, 'weiss', vor=.02)
                for z in (1.55, 2.9):
                    rg(N, a, b, z, z + .2, .20, 'lack', ohne='')
            else:
                feld(N, a, b, .42, H - .32, 'lack', vor=.02)
                feld(N, b, a, .16, H - .32, 'dunkel', vor=.02)
        feld(N, (x0, -.15), (x1, -.15), .16, H, raum)
        feld(N, (x1, .15), (x0, .15), .16, H, raum)
        N.flaeche([(x0, Y[-1], H - .33), (x1, Y[-1], H - .33), (x1, Y[0], H - .33), (x0, Y[0], H - .33)], 'dunkel')
    for y in Y:  # Durchfahrt: Balken, darüber helles Feld mit grünem Froschbein
        if y in (Y[0], Y[-1]):
            s = -1 if y < 0 else 1
            a, b = ((X[1], y), (X[2], y)) if s < 0 else ((X[2], y), (X[1], y))
            rg(N, a, b, H - .95, H - .62, .32, 'zier' if gold and oben == 'gruen' else 'lack')
            for p in ((a, b), (b, a)):
                feld(N, *p, H - .62, H, 'weiss', vor=.02)
            if st == 0 and oben == 'gruen':
                froschbein(N, rahmen(a, b)[0], 1.5, .58, H - .62, 'gruen', None, v=.16)
            elif st == 0:
                quaderz(N, rahmen(a, b)[0], -.10, .10, .02, .14, H - .62, H, 'lack', 'hou')
        else:
            rg(N, (X[1], y), (X[2], y), H - .7, H - .3, .3, 'lack')
    zd = H - .05
    N.flaeche([(X[1], Y[-1], zd), (X[2], Y[-1], zd), (X[2], Y[0], zd), (X[1], Y[0], zd)], 'rot', plan=N.mal.plan((0, 0, -1)))
    if st == 0:
        for k in range(1, 12):
            x = X[1] + (X[2] - X[1]) * k / 12
            N.quader(x - .05, Y[0], zd - .10, x + .05, Y[-1], zd, 'rot', ohne='osn')
    # Kragarme unter dem Umgang, weiße Felder in zwei Reihen
    v, zp = konsolkranz(N, X, Y, H, 2, st, sp=sp, m=.28, hs=hs, whoch=.42, rippen=False, gold=None, quer=.5)
    if st < 2:
        for a, b in kanten(ring(X[-1], Y[-1])):
            feld(N, a, b, H + .50, H + .92, 'weiss', vor=.012, plan=False)
    bx, by = X[-1] + sp * 2 + .35, Y[-1] + sp * 2 + .35
    N.quader(-bx, -by, zb - .16, bx, by, zb, 'lack', ohne='')
    for a, b in kanten(ring(bx, by)) if st < 2 else ():
        feld(N, a, b, zb - .13, zb - .05, gold or 'weiss', vor=.012, plan=False)
    gelaender(N, ring(bx - .1, by - .1), zb, .78, st, pf=1.15, spitze=gold)
    # Obergeschoss
    for x in X2:
        for y in Y2:
            if max(abs(x) - X2[-1], abs(y) - Y2[-1]) > -.01:
                saeule(N, x, y, zb, H2, .24, st, fuss=None, kissen=False, n=(9, 5, 4)[st])
    for i, (a, b) in enumerate(kanten(ring(X2[-1], Y2[-1]))):
        feld(N, a, b, zb, H2, 'lack')
        rg(N, a, b, H2 - .22, H2, .26, 'lack')
        lag = X2 if i % 2 == 0 else Y2
        F0, _ = rahmen(a, b)
        for u0, u1 in zip(lag, lag[1:]) if st < 2 else ():
            um, w = (u0 + u1) / 2, (u1 - u0) / 2 - .55
            F = (F0[0] - F0[3] * um, F0[1] + F0[2] * um, F0[2], F0[3])
            if oben == 'gruen':
                quaderz(N, F, -w, w, 0, .05, zb + .25, H2 - .30, 'gruen', 'h')
            else:
                n = max(1, round((u1 - u0) / 1.1))
                for k in range(n):
                    m, q = (k + .5) / n * (u1 - u0) - (u1 - u0) / 2, (u1 - u0) / n / 2 - .09
                    quaderz(N, F, m - q, m + q, 0, .03, H2 - .62, H2 - .24, 'weiss', 'hou')
            if wappen and st == 0:
                for uu in (u0, u1):
                    G = (F0[0] - F0[3] * uu + F0[2] * .26, F0[1] + F0[2] * uu + F0[3] * .26, F0[2], F0[3])
                    N.flaeche([(G[0] - G[3] * math.cos(R(q)) * .09, G[1] + G[2] * math.cos(R(q)) * .09, H2 - .11 + math.sin(R(q)) * .09) for q in range(0, 360, 60)], 'gold')
    v, zp = konsolkranz(N, X2, Y2, H2, 3, st, sp=sp, m=.27, hs=hs, whoch=.36, gold=gold, quer=.5)
    A, B, z0, hoch, dg, ein = dach
    D = Dach(N, st, A, B, z0, hoch, 'irimoya', dg=dg, ein=ein, hohl=.40, auf=.95, lauf=min(A, B) * .95, weit=.30, ue=A - X2[-1], haut='rinde', rinde=True, dick=.40, stark=2.1)
    rindendach(D, koepfe='gold' if gold else 'weiss', sp=.30, first=front, firstmat='kasten' if oben == 'gruen' else 'first', w=.10, h=.11, fl=.38, n2=.30)
    if rinne:  # grün angelaufene Dachrinne vorn und hinten, länger als das Dach
        for s in (-1, 1):
            quaderz(N, (0, s * (B + .10), 0, s), -A - .25, A + .25, -.07, .07, z0 - .50, z0 - .37, 'kupfer')
            if st == 0:
                for k in (-1, 1):
                    quaderz(N, (0, s * (B + .10), 0, s), k * (A + .2) - .05, k * (A + .2) + .05, -.05, .05, z0 - .85, z0 - .45, 'kupfer', 'o')
    if tafel and st < 2:
        b, h = (1.26, 1.84) if tafel == 'fushimi' else (.98, 1.37)
        namenstafel(N, (0., Y2[0] - sp * 2.2, 0, -1), b, H2 - .25, h, st, 'tafeln', BILD[tafel], neig=.10, rand='gold' if tafel == 'fushimi' else 'gruen')
    return D


def _torlampe(N, x, y, z, st):
    """Weiße Papierlampe mit rotem Dach vor einer Säule, Mitte bei z"""
    if st == 2:
        return
    N.quader(x - .17, y - .17, z - .33, x + .17, y + .17, z + .33, 'papierweiss', ohne='uo')
    for a in (-1, 1) if st == 0 else ():
        for b in (-1, 1):
            N.quader(x + a * .17 - .025, y + b * .17 - .025, z - .40, x + a * .17 + .025, y + b * .17 + .025, z + .36, 'lack', ohne='o')
    N.quader(x - .21, y - .21, z - .38, x + .21, y + .21, z - .32, 'lack')
    e, o, m = z + .34, z + .54, ring(.40, .34)
    for a, b in kanten(m):
        q = [(x + a[0], y + a[1], e), (x + b[0], y + b[1], e), (x + b[0] * .12, y + b[1] * .12, o), (x + a[0] * .12, y + a[1] * .12, o)]
        N.flaeche(q, 'lack')
        N.flaeche([(p[0], p[1], p[2]) for p in q[::-1]], 'lack')


def _fushimitor(M, st):
    """Fushimi Inari: Turmtor von 1589 mit niedrigen Seitenflügeln, davor die beiden Bronzefüchse auf Steinsockeln. Die Treppe davor fehlt, weil die Strecke hindurchführt"""
    N = M.netz('fushimitor%d' % st)
    _romon(N, st, (-5.3, -2.8, 2.8, 5.3), (-2.9, 0., 2.9), 4.6, 6.05, (-5., -2.5, 2.5, 5.), (-2.6, 0., 2.6), 7.1, (8.4, 6.1, 9.05, 4.5, 2.1, .75))
    if st < 2:  # weißer Vorhang mit drei Blüten im Tor, Lampen an den mittleren Säulen, sitzende Leibwächter in den Seitenfeldern
        for s in (-1, 1):
            P = lambda u, z: (-s * u, s * .012, z)
            bildfeld(N, [P(-2.5, 2.72), P(2.5, 2.72), P(2.5, 3.95), P(-2.5, 3.95)], 'tafeln', BILD['vorhang'])
            _torlampe(N, s * 2.8, -3.42, 3.05, st)
            N.quader(s * 4.05 - .62, -2.0, .16, s * 4.05 + .62, -.35, 1.60, 'dunkel', ohne='u')
            zuijin(N, s * 4.05, -.95, 1.62, 1.22, st, 0., 'schwarz' if s > 0 else 'purpur', 'haut')
    rg = riegel if st < 2 else nix
    for s in (-1, 1):  # Flügel: weiße Wände, rote Stützen, grüne Gitterfenster, Rindendach
        G = Gestellt(N, s * 10.2, 0.)
        X, y0 = (-4.4, -2.2, 0., 2.2, 4.4), 2.3
        N.quader(s * 10.2 - 4.7, -2.7, UNTEN, s * 10.2 + 4.7, 2.7, .22, 'stein', ohne='u')
        for a, b in kanten(ring(4.4, y0)):
            feld(G, a, b, .2, 3.2, 'weiss')
            for z in (.22, 1.15, 2.75):
                rg(G, a, b, z, z + .2, .16, 'lack')
        for x in X:
            for q in (-1, 1):
                if st < 2:
                    quaderz(G, (x, q * y0, 0, q), -.11, .11, 0, .13, .2, 3.25, 'lack', 'hou')
        for x0, x1 in zip(X, X[1:]):
            for q in (-1, 1):
                a, b = ((x0 + .35, q * (y0 + .06)), (x1 - .35, q * (y0 + .06)))
                staebe(G, *((a, b) if q < 0 else (b, a)), 1.35, 2.75, 'gruen', st, t=.16, d=.045, dahinter='gruen' if st else 'dunkel', tief=.05)
        D = Dach(G, st, 5.0, 3.7, 3.35, 1.75, 'kirizuma', ein=.5, hohl=.25, auf=.08, ue=1.35, haut='rinde', rinde=True, dick=.22)
        rindendach(D, sp=.30, echt=(0, 2) if st == 0 else False, first=(.36, .34), ende=.03, w=.08, h=.09)
        giebelwand(D, -2.75, 2.75, 3.0, balken=((.55, 1.4),))
        # Fuchs auf Sockel
        x, y = s * 6.9, -6.6
        for k, (h0, h1, w0, w1) in enumerate(((0, .55, 1.45, 1.36), (.55, 1.1, 1.28, 1.20), (1.1, 1.65, 1.13, 1.06), (1.65, 2.1, 1.0, .95))):
            q0, q1 = ring(w0, w0), ring(w1, w1)
            for (a, b), (c, d) in zip(kanten(q0), kanten(q1)):
                N.flaeche([(x + a[0], y + a[1], h0 if k else UNTEN), (x + b[0], y + b[1], h0 if k else UNTEN), (x + d[0], y + d[1], h1), (x + c[0], y + c[1], h1)], 'granit')
            N.flaeche([(x + a, y + b, h1) for a, b in q1], 'granit')
        if st < 2:
            for w, h0, h1 in ((.80, 2.1, 2.22), (.62, 2.22, 2.40), (.74, 2.40, 2.52)):
                N.quader(x - w, y - w, h0, x + w, y + w, h1, 'kupferalt', ohne='u')
        fuchs(N, x, y, 2.5 if st < 2 else 2.1, st, dreh=-s * 14, offen=s < 0)
        if st < 2:  # rote Laternenpfosten mit grünem Dach
            _schreinlaterne(N, s * 4.6, -9.6, st)
    return N


def _schreinlaterne(N, x, y, st, h=2.35):
    """Rote Holzlaterne auf Pfosten: Lichtkasten mit Gitter, geschwungenes Kupferdach"""
    N.quader(x - .32, y - .32, UNTEN, x + .32, y + .32, .28, 'granit', ohne='u')
    N.quader(x - .13, y - .13, .28, x + .13, y + .13, h, 'rot', ohne='uo')
    N.quader(x - .38, y - .38, h, x + .38, y + .38, h + .10, 'rot')
    N.quader(x - .27, y - .27, h + .10, x + .27, y + .27, h + .72, 'papierhell', ohne='uo')
    if st == 0:
        for sx in (-1, 1):
            for sy in (-1, 1):
                N.quader(x + sx * .27 - .035, y + sy * .27 - .035, h + .1, x + sx * .27 + .035, y + sy * .27 + .035, h + .74, 'rot', ohne='uo')
        for k in range(4):
            nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
            for u in (-.09, .09):
                quaderz(N, (x, y, nx, ny), u - .015, u + .015, .27, .285, h + .1, h + .72, 'gruen', 'hou')
            quaderz(N, (x, y, nx, ny), -.27, .27, .27, .285, h + .38, h + .42, 'gruen', 'hlr')
    G = Gestellt(N, x, y)
    D = Dach(G, st, .72, .66, h + .80, .52, 'kirizuma', ein=.3, hohl=.3, auf=.12, ue=.38, haut='kupfer', rinde=True, dick=.07)
    D.decke()
    for seite in (0, 2):
        q = D.halb(seite)
        s = 1 if seite == 2 else -1
        N.flaeche([(x - q * s, y + s * .2, h + .74), (x + q * s, y + s * .2, h + .74), (x + q * s, y + s * D.B, h + .72), (x - q * s, y + s * D.B, h + .72)][::-1], 'rot')
        quaderz(N, (x, y + s * D.B, 0, s), -q, q, -.02, 0, h + .71, h + .84, 'rot', 'h')
    giebelwand(D, -.65, .65, h + .74, 'rot', x=.70, dz=.01)
    N.quader(x - .76, y - .07, h + 1.28, x + .76, y + .07, h + 1.46, 'kupfer')


FTOR = (34.967132, 135.77265, 87.)


def fushimitor(lib, aus):
    M = MalA('fushimi-romon', lib, aus, name='Rōmon, Fushimi Inari-Taisha', gross=1.7, atlas=(2048, 1024, 512))
    schreinfarben(M)
    schriftfarben(M, 'tafeln')
    M.farbton('haut', (.62, .46, .34), rau=.7, schmutz=.15, var=.05, streifen=0, kante=0, dichte=.8)
    M.farbton('purpur', (.075, .016, .022), rau=.7, schmutz=.2, var=.15, streifen=0, kante=0, dichte=.6)
    M.farbton('papierweiss', (.78, .75, .66), rau=.8, schmutz=.05, var=.03, streifen=0, kante=0, dichte=.8)
    _fuchsfarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _fushimitor(M, st), kaefig=(.07, .3, .9)[st])
    w = welt(*FTOR)
    M.fertig(*FTOR, name_lokal='伏見稲荷大社 楼門', deckt=['fushimi-romon'], sicht=2000, enge=[{'a': [0, -4.9], 'b': [0, 4.9], 'frei': 2.45, 'hoch': 2.6}], grund=[w(x, y) for x, y in [(-15.2, -3.8), (-8.6, -3.8), (-8.6, -8.2), (8.6, -8.2), (8.6, -3.8), (15.2, -3.8), (15.2, 3.8), (8.6, 6.3), (-8.6, 6.3), (-15.2, 3.8)]])


def _fuchsfarben(M):
    M.farbton('blau', (.022, .035, .11), rau=.6, schmutz=.1, var=.08, streifen=0, kante=0, dichte=.8)
    M.farbton('kupferalt', (.095, .150, .135), rau=.5, schmutz=.35, var=.22, streifen=.35, kante=.004, dichte=1.1)
    M.farbton('latz', (.52, .030, .028), rau=.85, schmutz=.15, var=.06, streifen=0, kante=0, dichte=1.)
    M.farbton('papierhell', (.72, .68, .58), rau=.8, schmutz=.1, var=.04, streifen=0, kante=0, dichte=.8)
    M.foto('granit', 'Granite002B', 1.6, einfarbig=True, hell=.42, farbe=(1.04, 1., .94), schmutz=.4, var=.12, streifen=.25, moos=.06, kante=.012, nk=.6)


# ---------- Fushimi Inari: Gebetshallen ----------
def _aussenhalle(M, st):
    """Äußere Gebetshalle: offener Bau auf niedrigem Boden, weiße Felder unter der Traufe, aufgerollte Bambusvorhänge, Rindendach, davor roter Lattenzaun"""
    N = M.netz('aussenhalle%d' % st)
    rg = riegel if st < 2 else nix
    X, Y, zf, H = (-5.4, -3.24, -1.08, 1.08, 3.24, 5.4), (-3.8, -1.27, 1.27, 3.8), .95, 4.45
    N.quader(-6.9, -5.3, UNTEN, 6.9, 5.3, .14, 'granit', ohne='u')
    N.quader(-6.1, -4.5, zf - .16, 6.1, 4.5, zf, 'holz', ohne='')
    N.quader(-5.6, -4.0, .14, 5.6, 4.0, zf - .16, 'dunkel', ohne='uo')
    for x in X:
        for y in Y:
            if abs(x) > 5 or abs(y) > 3.5:
                saeule(N, x, y, .1, H, .17, st, mat='lack', fuss=None, kissen=st == 0, n=(10, 5, 4)[st])
    for a, b in kanten(ring(X[-1], Y[-1])):
        for z0, z1 in ((H - .22, H), (H - .86, H - .70), (H - 1.5, H - 1.32)):
            rg(N, a, b, z0, z1, .17, 'lack')
        for p in ((a, b), (b, a)):
            feld(N, *p, H - 1.34, H - .2, 'weiss')
            feld(N, *p, H - 2.05, H - 1.5, 'bambus', vor=.03)
    gelaender(N, ring(6.0, 4.4), zf, .62, st, pf=1.1, spitze='gold')
    v, zp = konsolkranz(N, X, Y, H, 0, st, m=.24, hs=.24, whoch=.3, gold=None, rippen=False, quer=.42)
    D = Dach(N, st, 7.9, 6.3, 5.0, 4.7, 'irimoya', dg=2.7, ein=.75, hohl=.38, auf=.72, lauf=5.6, weit=.25, ue=2.5, haut='rinde', rinde=True, dick=.34, stark=2.1)
    rindendach(D, sp=.27, first=(.48, .5), w=.09, h=.10)
    N.flaeche([(-5.3, 3.7, H - .9), (5.3, 3.7, H - .9), (5.3, -3.7, H - .9), (-5.3, -3.7, H - .9)], 'dunkel')
    for a, b in kanten(ring(6.75, 5.15)):  # roter Zaun ringsum
        zaun(N, a, b, .1, .85, st)
    return N


def _innenhalle(M, st):
    """Innere Gebetshalle mit geschwungenem Karahafu-Vorbau und Kupferdach, dahinter die Haupthalle mit langgezogenem Rindendach (Nagare-Art)"""
    N = M.netz('innenhalle%d' % st)
    rg = riegel if st < 2 else nix
    zf, H = .75, 5.0
    N.quader(-9.4, -5.4, UNTEN, 9.4, 21.5, zf, 'granit', ohne='u')
    N.quader(-4.6, -7.2, UNTEN, 4.6, -5.3, zf, 'granit', ohne='uh')
    treppe(N, (0., -7.2, 0, -1), 4.4, 1.3, 0., zf, st, mat='granit', wange=.3)
    X, Y = (-8.0, -5.4, -2.7, 0., 2.7, 5.4, 8.0), (-3.4, 0., 3.4)
    for x in X:
        for y in Y:
            if abs(x) > 7.9 or y < -3:
                saeule(N, x, y, zf, H, .19, st, fuss='schwarz' if st == 0 else None, fh=.5, n=(12, 6, 4)[st])
    for i, (a, b) in enumerate(kanten(ring(X[-1], Y[-1]))):
        for z0, z1 in ((H - .26, H), (H - 1.02, H - .82)):
            rg(N, a, b, z0, z1, .2, 'lack')
        feld(N, a, b, H - .84, H - .24, 'weiss')
        if i:
            feld(N, a, b, zf, H - 1.0, 'weiss')
            feld(N, b, a, zf, H - .9, 'dunkel', vor=.02)
            for z in (zf, zf + 1.3):
                rg(N, a, b, z, z + .18, .18, 'lack')
        else:
            feld(N, a, b, H - 1.5, H - 1.0, 'gruen', vor=-.02)  # Gitterfries
            rg(N, a, b, H - 1.62, H - 1.5, .16, 'lack')
            feld(N, (a[0], a[1] + 2.2), (b[0], b[1] + 2.2), zf, H, 'dunkel')
            feld(N, a, b, zf, zf + .85, 'karo', vor=.03)  # schwarz-weißes Gitter vor der Halle
            rg(N, a, b, zf + .85, zf + .97, .16, 'schwarz')
    konsolkranz(N, X, Y, H, 1, st, sp=.35, m=.24, hs=.24, whoch=.3, gold=None, rippen=False, quer=.42, leicht=st > 0)
    D = Dach(N, st, 10.4, 6.0, 5.55, 3.7, 'irimoya', dg=2.5, ein=.7, hohl=.32, auf=.6, lauf=5., weit=.2, ue=2.4, haut='kupferdach', rinde=True, dick=.20)
    rindendach(D, sp=.28, first=(.42, .45), w=.09, h=.10)
    # Vorbau: vier rote Pfosten, Karahafu, Strohseil mit weißen Papierstreifen
    for x in (-3.4, 3.4):
        N.quader(x - .17, -6.6 - .17, zf, x + .17, -6.6 + .17, H - .1, 'lack', ohne='uo')
        if st < 2:
            N.quader(x - .20, -6.6 - .20, zf, x + .20, -6.6 + .20, zf + .55, 'schwarz', ohne='uo')
            N.quader(x - .12, -6.6, H - .75, x + .12, -3.4, H - .45, 'lack', ohne='sn')
            konsole(N, (x, -6.6, 0, -1), H - .1, 0, st, m=.3, hs=.26, quer=.7)
    rg(N, (-3.4, -6.6), (3.4, -6.6), H - .72, H - .34, .30, 'lack', lang=.8)
    karahafu(N, (0., -8.6, 0, -1), 5.3, 6.5, 5.55, 1.95, st, haut='kupferdach', ein=2.0)
    if st < 2:
        n = 16 if st == 0 else 6
        zs = lambda t: H - .80 - .28 * (1 - t * t)
        for i in range(n):
            t0, t1 = 2 * i / n - 1, 2 * (i + 1) / n - 1
            quaderz(N, (0, -6.85, 0, -1), t0 * 3.2, t1 * 3.2, -.06, .06, min(zs(t0), zs(t1)), min(zs(t0), zs(t1)) + .13, 'stroh', 'lr')
            tm = (t0 + t1) / 2
            for s in (1, -1):
                a, b = (tm * 3.2 - s * .09, -6.87 - s * .01), (tm * 3.2 + s * .09, -6.87 - s * .01)
                feld(N, a, b, zs(tm) - .75, zs(tm), 'weiss' if i % 2 == 0 else 'stroh', plan=False)
    # Haupthalle
    G = Gestellt(N, 0., 14.2)
    z1, H1 = 1.75, 6.1
    XH, YH = (-5.4, -3.24, -1.08, 1.08, 3.24, 5.4), (-1.6, 1.4, 4.4)
    N.quader(-6.6, 11.4, zf, 6.6, 19.7, z1, 'rot', ohne='u')
    for x in XH:
        for y in YH:
            if abs(x) > 5 or y > 4 or y < -1.5:
                saeule(G, x, y, z1, H1, .2, st, fuss=None, kissen=False, n=(10, 5, 4)[st])
        saeule(G, x, -5.0, zf, 4.95, .16, st, fuss=None, kissen=False, n=(8, 5, 4)[st]) if st < 2 else None
    for i, (a, b) in enumerate(kanten([(-5.4, -1.6), (5.4, -1.6), (5.4, 4.4), (-5.4, 4.4)])):
        feld(G, a, b, z1, H1 + .5, 'weiss')
        for z0, h in ((z1, .2), (z1 + 1.15, .18), (z1 + 2.3, .18), (H1 - .24, .24)):
            rg(G, a, b, z0, z0 + h, .22, 'lack')
        if st < 2 and i in (1, 3):
            F, L = rahmen(a, b, 1.55)
            quaderz(G, F, -.62, .62, 0, .06, z1 + 1.35, z1 + 2.28, 'gruen', 'h')
    gelaender(G, [(-6.5, -2.7), (6.5, -2.7), (6.5, 5.4), (-6.5, 5.4)], z1, .7, st, pf=1.3, spitze='gold')
    D = Dach(G, st, 7.3, 5.6, 6.5, 5.3, 'kirizuma', ein=1.6, hohl=.42, auf=.35, lauf=6., ue=3.95, haut='rinde', rinde=True, dick=.42)
    G2 = D.N
    D.decke().traufe(leiste='rot', koepfe='gold', holz='rot', sp=.30, echt=(2,) if st == 0 else False, w=.09, h=.10, folgt=True)
    D.firste(hb=.55, hh=.65, ende=.1, mat='kasten', kappe='kasten', nur=True)
    D.giebel(feld='weiss', brett=.55)
    vordach(D, 7.25, 3.3, leiste=None, holz='rot', sp=.30, dick=.42, brett='lack', first=False, bis=2.0)
    giebelwand(D, -1.7, 4.5, H1 - .4, balken=((1.5, 1.6),), dz=.38)
    for a, b in (((9.2, 2.5), (9.2, 21.2)), ((9.2, 21.2), (-9.2, 21.2)), ((-9.2, 21.2), (-9.2, 2.5))):
        zaun(N, a, b, zf, 1.15, st)
    return N


GEHAIDEN = (34.967143, 135.772830, 87.)
NAIHAIDEN = (34.967183, 135.773200, 87.)


def _hallenfarben(M):
    M.farbton('holz', (.17, .115, .075), rau=.8, schmutz=.3, var=.15, streifen=.2, kante=.004, dichte=.7)
    M.farbton('bambus', (.23, .135, .065), rau=.85, schmutz=.2, var=.12, streifen=.3, kante=0, dichte=1.)
    M.farbton('karo', (.10, .10, .095), rau=.7, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.7)
    M.farbton('stroh', (.50, .38, .20), rau=.9, schmutz=.2, var=.12, streifen=0, kante=0, dichte=.9)
    M.foto('kupferdach', 'asien_hiwada', 2.2, einfarbig=True, hell=.24, farbe=(.62, 1.10, .88), schmutz=.25, var=.14, streifen=.3, kante=0, dichte=.7, nk=.35, rau=.75)


def aussenhalle(lib, aus):
    M = MalA('fushimi-gehaiden', lib, aus, name='Äußere Gebetshalle, Fushimi Inari-Taisha', gross=1.5, atlas=(2048, 1024, 512))
    schreinfarben(M, rot=(.50, .060, .026))
    _fuchsfarben(M)
    _hallenfarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _aussenhalle(M, st), kaefig=(.06, .3, .8)[st])
    w = welt(*GEHAIDEN)
    M.fertig(*GEHAIDEN, name_lokal='外拝殿', deckt=['fushimi-gehaiden'], sicht=1500, grund=[w(x, y) for x, y in ring(8.2, 6.6)])


def innenhalle(lib, aus):
    M = MalA('fushimi-inari-taisha', lib, aus, name='Fushimi Inari-Taisha', gross=1.7, atlas=(2048, 1024, 512))
    schreinfarben(M)
    _fuchsfarben(M)
    _hallenfarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _innenhalle(M, st), kaefig=(.07, .3, .9)[st])
    w = welt(*NAIHAIDEN)
    M.fertig(*NAIHAIDEN, wikidata='Q714828', name_lokal='伏見稲荷大社 本殿', deckt=['fushimi-inari-taisha'], sicht=2000, grund=[w(x, y) for x, y in [(-10.5, -8.8), (10.5, -8.8), (10.5, 21.6), (-10.5, 21.6)]])


# ---------- Kiyomizu-dera ----------
def _buehnenwerk(N, st, xs, ys, zo, zu, tief, r=.36, stufen=5):
    """Ständerwerk einer Hangbühne: dicke Pfosten, durchgesteckte Balken in beiden Richtungen, deren Köpfe vorstehen. zo: Unterkante des Bodens, zu: Unterkante der Pfosten"""
    n = (8, 6, 4)[st]
    for x in xs:
        for y in ys:
            if st < 2 or y == ys[0] or (x in (xs[0], xs[-1]) and y == ys[-1]):
                saeule(N, x, y, zu, zo, r, st, mat='altholz', fuss=None, kissen=False, n=n)
    for k in range(stufen if st < 2 else 3):
        z = zo - .55 - tief * k * (1 if st < 2 else stufen / 3)
        for x in xs if st < 2 else (xs[0], xs[-1]):
            N.quader(x - .09, ys[0] - .75, z - .42, x + .09, ys[-1] + .3, z, 'altholz')
        for y in ys if st < 1 else ys[:1]:
            N.quader(xs[0] - .75, y - .09, z - .86, xs[-1] + .75, y + .09, z - .46, 'altholz')


def _kiyomizu(M, st):
    """Haupthalle von 1633: gewaltiges Walmdach aus Rinde, zwei Seitenflügel mit Giebeln nach Süden, dazwischen die Bühne auf 13 m hohen Pfosten"""
    N = M.netz('kiyomizu%d' % st)
    rg = riegel if st < 2 else nix
    zf = 1.1
    # Boden der Halle auf dem Hang, Bühne, Flügel
    N.quader(-19.6, -8.6, UNTEN, 19.6, 20.2, .5, 'stein', ohne='u')
    N.quader(-20.6, -9., zf - .35, 20.6, 21., zf, 'diele')
    N.quader(-9.7, -22.4, zf - .30, 9.7, -8.9, zf, 'diele')
    N.quader(-9.4, -22.1, zf - .75, 9.4, -9., zf - .28, 'altholz', ohne='o')
    _buehnenwerk(N, st, [-9.0 + 3.6 * k for k in range(6)], (-21.6, -18.4, -15.2, -12.0), zf - .7, -14.5, 2.35, .38, 6)
    for s in (-1, 1):
        x0, x1 = sorted((s * 9.7, s * 21.9))
        N.quader(x0, -17.4, zf - .30, x1, -8.9, zf + .02, 'diele')
        N.quader(x0 + .3, -17.1, zf - .75, x1 - .3, -9., zf - .28, 'altholz', ohne='o')
        _buehnenwerk(N, st, [s * 10.9, s * 14.4, s * 17.9, s * 21.3][::s], (-16.6, -13.2, -9.8), zf - .7, -12.0, 2.35, .32, 4 if st < 2 else 3)
    # Geländer: Bühne vorn und seitlich, Flügel außen; Pfosten mit Bronzeknauf
    wege = [((-9.6, -22.3), (9.6, -22.3)), ((9.6, -22.3), (9.6, -17.3)), ((-9.6, -17.3), (-9.6, -22.3))]
    for s in (-1, 1):
        q = [((9.8, -17.3), (21.8, -17.3)), ((21.8, -17.3), (21.8, -8.8))]
        wege += q if s > 0 else [((-b[0], b[1]), (-a[0], a[1])) for a, b in q]
    for a, b in wege:
        F, L = rahmen(a, b)
        for zz, d, hh in ((.92, .12, .12), (.55, .09, .09), (.10, .13, .13)):
            quaderz(N, F, -L / 2, L / 2, -d / 2, d / 2, zf + zz, zf + zz + hh, 'diele', '' if st < 2 else 'uh')
        m = max(1, round(L / 1.9))
        for k in range(m + 1) if st == 0 else ():
            u = -L / 2 + L * k / m
            quaderz(N, F, u - .06, u + .06, -.06, .06, zf, zf + .95, 'diele', 'uo')
        for u in (-L / 2, L / 2) if st < 2 else ():
            x, y = F[0] - F[3] * u, F[1] + F[2] * u
            N.dreh([(.12, zf), (.12, zf + 1.15), (.17, zf + 1.18), (.10, zf + 1.28), (.17, zf + 1.42), (.02, zf + 1.62)], 'kupfer', n=(8, 5)[st], mitte=(x, y), zu=False)
    # Stützen und dunkles Innere
    H = 6.1
    XH = [-17.6 + 4.4 * k for k in range(9)]
    for x in XH:
        for y in (-7.4, 18.2) if st < 2 else (-7.4,):
            saeule(N, x, y, zf, H, .33, st, mat='altholz', fuss=None, kissen=False, n=(10, 5, 4)[st])
        if abs(x) < 9:
            saeule(N, x, -10.6, zf, H - .4, .28, st, mat='altholz', fuss=None, kissen=False, n=(10, 5, 4)[st])
    for y in (-3.1, 1.2, 5.4, 9.7, 14.) if st < 2 else ():
        for s in (-1, 1):
            saeule(N, s * 17.6, y, zf, H, .33, st, mat='altholz', fuss=None, kissen=False, n=(10, 5, 4)[st])
    for a, b in kanten([(-17.6, -7.4), (17.6, -7.4), (17.6, 18.2), (-17.6, 18.2)]):
        rg(N, a, b, H - .45, H, .4, 'altholz')
        rg(N, a, b, H - 1.5, H - 1.15, .3, 'altholz')
        for p in ((a, b), (b, a)):
            feld(N, *p, H - 1.2, H - .4, 'weiss' if st < 2 else 'altholz')
    for a, b in kanten([(-16.9, -3.4), (16.9, -3.4), (16.9, 17.6), (-16.9, 17.6)]):  # Wand der inneren Halle, von vorn gesehen im Dunkeln
        feld(N, a, b, zf, H + 1.5, 'altholz' if a[1] != -3.4 or b[1] != -3.4 else 'dunkel')
        if st == 0:
            F, L = rahmen(a, b)
            for k in range(round(L / 2.2)):
                u = -L / 2 + L * (k + .5) / round(L / 2.2)
                quaderz(N, F, u - .95, u + .95, 0, .05, zf + .3, zf + 3.2, 'gitterholz', 'h')
    # Dächer: umlaufendes unteres Dach, Hauptdach mit nach vorn gezogener Fläche, zwei Flügel
    rd = dict(haut='rinde', rinde=True)
    U = Dach(Gestellt(N, 0., 5.4), st, 21.6, 15.6, 5.75, 2.1, 'rock', tief=4.6, hohl=.25, auf=.55, lauf=7., ue=4.0, dick=.36, **rd)
    U.decke().traufe(leiste='altholz', koepfe='holz', holz='altholz', unter='altholz', spitze=None, sp=.40, echt=False)
    W = Gestellt(N, 0., 5.0)
    D = Dach(W, st, 19.8, 12.9, 8.3, 9.9, 'walm', hohl=.20, auf=.75, lauf=10., weit=.3, ue=4.2, dick=.50, stark=2.2, **rd)
    D.decke().traufe(leiste='altholz', koepfe='holz', holz='altholz', unter='altholz', spitze=None, sp=.42, echt=False)
    for a, b in kanten(ring(15.7, 8.8)):
        feld(W, a, b, 6.0, 9.4, 'altholz')
        for z in (7.2, 8.0, 8.8) if st < 2 else ():
            riegel(W, a, b, z, z + .25, .35, 'altholz')
    D.firste(hb=.62, hh=.85, ende=.22, nur=True)
    vordach(D, 10.6, 4.4, leiste=None, holz='altholz', sp=.42, dick=.50, brett='altholz', first=False, bis=2.5)
    for s in (-1, 1):
        G = Gestellt(N, s * 15.8, -9.6, 90.)
        F = Dach(G, st, 8.6, 6.4, 6.0, 5.0, 'irimoya', dg=3.0, ein=.8, hohl=.36, auf=.65, lauf=5.5, weit=.2, ue=2.0, dick=.38, **rd)
        F.decke().traufe(leiste='altholz', koepfe='holz', holz='altholz', unter='altholz', spitze=None, sp=.36, echt=False)
        F.firste(hb=.46, hh=.60, ende=.16, nur=True)
        F.giebel(feld='altholz', holz='altholz', brett=.55, zier='altholz', unter='altholz')
        for x in (-6.4, -3.2, 0.):
            for y in (-4.6, -1.5, 1.5, 4.6):
                if x < -6 or abs(y) > 4:
                    saeule(G, x, y, zf, 5.6, .25, st, mat='altholz', fuss=None, kissen=False, n=(9, 5, 4)[st])
        for a, b in kanten([(-6.4, -4.6), (1., -4.6), (1., 4.6), (-6.4, 4.6)]):
            for p in ((a, b), (b, a)):
                feld(G, *p, 5.0, 6.1, 'altholz', plan=False)
        G.flaeche([(-6.3, 4.5, 5.5), (2., 4.5, 5.5), (2., -4.5, 5.5), (-6.3, -4.5, 5.5)], 'altholz')
    return N


KIYOMIZU = (34.994833, 135.784989, 351.)


def _kiyofarben(M):
    M.foto('altholz', 'weathered_planks', 1.6, einfarbig=True, hell=.050, farbe=(1.18, 1., .84), schmutz=.3, var=.18, streifen=.3, moos=0, kante=.008, dichte=.7, nk=.6)
    M.foto('diele', 'weathered_planks', 2.0, einfarbig=True, hell=.24, farbe=(1.08, 1., .88), schmutz=.3, var=.12, streifen=.1, moos=0, kante=.006, dichte=.7, nk=.6)
    M.farbton('gitterholz', (.030, .022, .017), rau=.8, schmutz=.2, var=.15, streifen=0, kante=0, dichte=.6)


def kiyomizu(lib, aus):
    M = MalA('kiyomizu-dera', lib, aus, name='Kiyomizu-dera', gross=2.4, atlas=(2048, 1024, 512))
    schreinfarben(M, rinde=.125)
    _hallenfarben(M)
    _kiyofarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _kiyomizu(M, st), kaefig=(.1, .45, 1.2)[st])
    w = welt(*KIYOMIZU)
    M.fertig(*KIYOMIZU, wikidata='Q221716', name_lokal='清水寺 本堂', deckt=['kiyomizu-dera', 'main-hall-kiyomizu-dera'], sicht=5000, grund=[w(x, y) for x, y in [(-22.2, -17.6), (-9.9, -17.6), (-9.9, -22.6), (9.9, -22.6), (9.9, -17.6), (22.2, -17.6), (22.2, 21.2), (-22.2, 21.2)]])


def _kiyopagode(M, st):
    """Dreistöckige Pagode, 31 m hoch, leuchtend zinnoberrot mit bunten Konsolen"""
    N = M.netz('kiyopagode%d' % st)
    N.quader(-4.9, -4.9, UNTEN, 4.9, 4.9, .75, 'stein', ohne='u')
    for k in range(4) if st == 0 else ():
        N.quader(-1.3, -4.9 - .32 * (4 - k), UNTEN, 1.3, -4.8, .19 * k, 'stein', ohne='un')
    gelaender(N, ring(4.7, 4.7), .75, .95, st, pf=1.35, spitze=None, offen=(0,) if st < 2 else ())
    stock = [(.8, 2.75, 4.0, 6.6, 6.3, 1.9), (8.55, 2.5, 2.05, 6.15, 12.05, 1.8), (14.2, 2.25, 1.9, 5.75, 17.4, 3.1)]
    pagode(N, st, stock, 10.6, konsolen=3, sp=.42, hs=.30, balkon=.7, auf=.75, spb=1.45, tuer='rot', gold='gold')
    return N


KIYOPAGODE = (34.995063, 135.783837, 289.)


def kiyopagode(lib, aus):
    M = MalA('kiyomizu-pagode', lib, aus, name='Dreistöckige Pagode des Kiyomizu-dera', gross=1.6, atlas=(2048, 1024, 512))
    schreinfarben(M, rot=(.56, .080, .030), zhell=.12)
    M.foto('koepfe', 'asien_koepfe', 1.28, dichte=.7, schmutz=.1, var=.03, streifen=0, kante=0)
    for st in (0, 1, 2):
        M.stufe(st, _kiyopagode(M, st), kaefig=(.08, .35, .9)[st])
    w = welt(*KIYOPAGODE)
    M.fertig(*KIYOPAGODE, name_lokal='清水寺 三重塔', deckt=['kiyomizu-pagode'], sicht=4000, grund=[w(x, y) for x, y in ring(6.6, 6.6)])


def _niomon(M, st):
    """Niomon, das rote Tor: zweigeschossig, drei Felder, Rindendach, 14 m hoch"""
    N = M.netz('niomon%d' % st)
    _romon(N, st, (-5., -2.3, 2.3, 5.), (-2.45, 0., 2.45), 4.7, 6.15, (-4.7, -2.1, 2.1, 4.7), (-2.2, 0., 2.2), 7.15, (8.1, 5.6, 9.1, 4.3, 2.0, .75), latten='gruen', zwischen=None, rinne=False, gold=None, wappen=False, tafel='kiyomizu', raum='dunkel')
    for s in (-1, 1) if st < 2 else ():  # die beiden Nio hinter dem dunklen Rautengitter
        waechter(N, s * 3.65, -1.35, .30, 3.35, st, 'nio', -s, s * 5., 'hautrot', 'tuch', 'schal', fein=.72)
        N.quader(s * 3.65 - .85, -2.0, .16, s * 3.65 + .85, -.5, .32, 'granit', ohne='u')
        if st == 0:
            N.flaeche([(s * 3.65 - 1.2, -2.42, 1.8), (s * 3.65 + 1.2, -2.42, 1.8), (s * 3.65 + 1.2, -2.42, 3.75), (s * 3.65 - 1.2, -2.42, 3.75)], 'draht', uv=[(0, 0), (2.4, 0), (2.4, 1.95), (0, 1.95)])
    N.quader(-6., -3.4, UNTEN, 6., 3.4, .05, 'stein', ohne='u')
    return N


NIOMON = (34.995428, 135.783339, 294.)


def niomon(lib, aus):
    M = MalA('kiyomizu-niomon', lib, aus, name='Niōmon, Kiyomizu-dera', gross=1.5, atlas=(2048, 1024, 512))
    schreinfarben(M, rot=(.54, .075, .030), rinde=.10)
    schriftfarben(M, 'tafeln')
    _fuchsfarben(M)
    from mark_asien import _figurfarben
    _figurfarben(M)
    M.foto('draht', 'asien_putz', 1., einfarbig=True, hell=.045, farbe=(.8, 1.05, .95), schmutz=0, var=0, streifen=0, patina=0, kante=0, dichte=.3, rau=.7, gitter=(2, .17, .016, 0.))
    M.foto('koepfe', 'asien_koepfe', 1.28, dichte=.7, schmutz=.1, var=.03, streifen=0, kante=0)
    for st in (0, 1, 2):
        M.stufe(st, _niomon(M, st), kaefig=(.07, .3, .9)[st])
    w = welt(*NIOMON)
    M.fertig(*NIOMON, name_lokal='清水寺 仁王門', deckt=['kiyomizu-niomon'], sicht=2500, grund=[w(x, y) for x, y in ring(8.2, 5.8)])


if __name__ == '__main__':
    arbeite(globals(), argumente())
