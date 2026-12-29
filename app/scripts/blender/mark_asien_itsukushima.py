# Wahrzeichen Miyajima: Großes Torii im Meer und Itsukushima-Schrein. Bauteile in mark_teile_asien.py
# Eigene Achsen je Bau: Schauseite nach -y, z oben, Meter. Aufruf: blender -b --factory-startup -P mark_asien_itsukushima.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente  # noqa: E402
from mark_asien_kyoto import schreinfarben  # noqa: E402
from mark_teile_asien import (BILD, UNTEN, Dach, Gestellt, MalA, arbeite, boden, farben, feld, gelaender, giebelwand, kanten, laterne, namenstafel, quaderz, rahmen, riegel, ring, saeule, schriftfarben, welt, zaun)  # noqa: E402

nix = lambda *a, **k: None


def _stamm(N, x, y, pr, n, mat, fuss, za, unrund=.06, dreh=0., knick=0.):
    """Naturstamm: Ringe (Halbmesser, Höhe), leicht unrund, oben um knick zur Mitte geneigt; unter za das Material fuss (Muscheln)"""
    ring_ = []
    for k, (r, z) in enumerate(pr):
        f = lambda a: r * (1 + unrund * (math.sin(2 * a + dreh + .25 * z) + .6 * math.sin(3 * a + 1.3 * dreh - .4 * z)) * min(1., 2.2 * r / pr[0][0]))
        dx = -math.copysign(1, x) * knick * max(0., z / pr[-1][1])
        ring_.append([(x + dx + math.cos(2 * math.pi * i / n) * f(2 * math.pi * i / n), y + math.sin(2 * math.pi * i / n) * f(2 * math.pi * i / n), z) for i in range(n)])
    for (a, (_, z0)), (b, (_, z1)) in zip(zip(ring_, pr), zip(ring_[1:], pr[1:])):
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([a[i], a[j], b[j], b[i]], fuss if z1 <= za + .01 else mat)


def _otorii(M, st):
    """Ryobu-Torii von 1875: zwei Kampferstämme mit je zwei vierkantigen Stützen, Querbalken 24 m lang mit hochgezogenen Enden und kleinem Dach, 16,6 m hoch"""
    N = M.netz('otorii%d' % st)
    n = (20, 10, 6)[st]
    hub = lambda t: 1.15 * abs(t) ** 2.7  # Aufschwung der Balkenenden
    for s in (-1, 1):
        x = s * 5.45
        pr = [(1.62, UNTEN - 1.2), (1.50, 0.), (1.36, .7), (1.24, 1.5), (1.12, 2.4), (.98, 3.8), (.90, 5.6), (.84, 7.6), (.76, 9.8), (.70, 11.6), (.68, 13.0)]
        _stamm(N, x, 0., pr if st == 0 else pr[::2] if st == 1 else [pr[0], pr[3], pr[-1]], n, 'lack', 'muschel', 1.5, dreh=1.7 * s, knick=.25)
        xt = x - s * .25
        N.dreh([(.70, 12.85), (.92, 12.95), (.95, 13.32), (.70, 13.42)] if st < 2 else [(.92, 12.9), (.92, 13.4)], 'lack', n=n, mitte=(xt, 0.))
        for y in (-4.55, 4.55):  # vier Stützen, achteckig, mit Dachplatte
            r8 = [(.98, UNTEN - 1.2), (.86, .2), (.74, 1.5), (.66, 2.6), (.60, 7.9)]
            N.dreh(r8[:3] if st < 2 else r8[:3:2], 'muschel', n=8, mitte=(x, y), zu=False)
            N.dreh(r8[2:] if st < 2 else r8[2::2], 'lack', n=8, mitte=(x, y), zu=False)
            w = lambda b, z0, z1, m, ohne='': N.quader(x - b, y - b, z0, x + b, y + b, z1, m, ohne=ohne)
            for (b0, z0), (b1, z1), m in (((.58, 7.75), (.62, 8.1), 'lack'), ((.62, 8.1), (1.08, 8.62), 'lack'), ((1.08, 8.62), (1.10, 8.74), 'lack'), ((1.24, 8.74), (1.24, 8.82), 'dachblech'), ((1.24, 8.82), (.10, 9.10), 'dachblech')) if st < 2 else (((.58, 7.75), (1.1, 8.74), 'lack'), ((1.24, 8.74), (.1, 9.1), 'dachblech')):
                for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                    e = lambda b, k, z: (x + dx * b - dy * b * k, y + dy * b + dx * b * k, z)
                    N.flaeche([e(b0, -1, z0), e(b0, 1, z0), e(b1, 1, z1), e(b1, -1, z1)], m)
            N.flaeche([(x - .58, y + .58, 7.75), (x + .58, y + .58, 7.75), (x + .58, y - .58, 7.75), (x - .58, y - .58, 7.75)], 'lack')
            N.flaeche([(x - 1.24, y + 1.24, 8.74), (x + 1.24, y + 1.24, 8.74), (x + 1.24, y - 1.24, 8.74), (x - 1.24, y - 1.24, 8.74)], 'dachblech')
        for z, h in ((6.35, .62), (2.75, .62)):  # Durchsteckbalken zwischen Stamm und Stützen, Keile mit gelben Kappen
            N.quader(x - .20, -5.75, z, x + .20, 5.75, z + h, 'lack')
            for k in (-1, 1) if st < 2 else ():
                y0, y1 = sorted((k * 5.76, k * 5.86))
                N.quader(x - .23, y0, z - .04, x + .23, y1, z + h + .04, 'gelb')
                y0, y1 = sorted((k * 5.16, k * 5.70))
                N.quader(x - .16, y0, z + h, x + .16, y1, z + h + .30, 'gelb')
                for q in (-1, 1) if st == 0 else ():
                    y0, y1 = sorted((k * (4.55 + q * .82), k * (4.55 + q * .62)))
                    N.quader(x - .26, y0, z + h, x + .26, y1, z + h + .16, 'lack')
    # langer Durchsteckbalken (Nuki)
    N.quader(-10.15, -.24, 11.0, 10.15, .24, 12.15, 'lack')
    if st < 2:
        N.quader(-10.22, -.29, 12.10, 10.22, .29, 12.24, 'lack')
        for s in (-1, 1):
            for q in (-1, 1):  # Keile neben den Stämmen
                x0 = s * 5.2 + q * .78
                for y in (-1, 1):
                    p = [(x0, y * .17, 12.24), (x0 + q * .95, y * .17, 12.24), (x0 + q * .95, y * .17, 12.34), (x0, y * .17, 12.72)]
                    N.flaeche(p if y * q < 0 else p[::-1], 'lack')
                p = [(x0, -.17, 12.72), (x0 + q * .95, -.17, 12.34), (x0 + q * .95, .17, 12.34), (x0, .17, 12.72)]
                N.flaeche(p if q > 0 else p[::-1], 'lack')
    # Doppelbalken (Shimagi, Kasagi) mit Dach: Querschnitt entlang der Kurve
    m = (22, 10, 4)[st]
    lagen = [('lack', .60, 13.40, 14.55, 10.15, 10.45), ('lack', .80, 14.55, 15.55, 10.95, 11.55), ('schwarz', 1.02, 15.48, 15.62, 11.75, 11.95)]
    for mat, b, z0, z1, l0, l1 in lagen:
        for i in range(m):
            t = [2 * (i + k) / m - 1 for k in (0, 1)]
            q = [[(tt * (l0 if o == 0 else l1), z + hub(tt), v * b) for tt in t] for o, z in enumerate((z0, z1)) for v in (-1, 1)]
            P = lambda a: (a[0], a[2], a[1])
            for un, ob, v in ((q[0], q[2], -1), (q[1], q[3], 1)):
                f = [P(un[0]), P(un[1]), P(ob[1]), P(ob[0])]
                N.flaeche(f if v < 0 else f[::-1], mat, plan=M.plan((0, v, 0)))
            N.flaeche([P(q[1][0]), P(q[1][1]), P(q[0][1]), P(q[0][0])], mat, plan=M.plan((0, 0, -1)))
        for s in (-1, 1):
            f = [(s * l0, -b, z0 + hub(1)), (s * l0, b, z0 + hub(1)), (s * l1, b, z1 + hub(1)), (s * l1, -b, z1 + hub(1))]
            N.flaeche(f if s > 0 else f[::-1], mat)
    for s in (-1, 1) if st < 2 else ():  # dunkle Endbretter mit goldener Sonne und Mond
        P = lambda u, w, d: (s * (11.02 + .58 * w + d), s * u, 14.55 + 1.15 + w * .98)
        N.flaeche([P(-.92, 0, .04), P(.92, 0, .04), P(1.0, .95, .04), P(-1.0, .95, .04)], 'schwarz')
        N.flaeche([P(-1.0, .95, 0), P(1.0, .95, 0), P(.92, 0, 0), P(-.92, 0, 0)], 'schwarz')
        N.flaeche([P(-.60, .12, .06), P(.60, .12, .06), P(.66, .86, .06), P(-.66, .86, .06)], 'lack')
        r = [(math.cos(R(a)) * .30, math.sin(R(a)) * .30 + .52) for a in range(0, 360, 30)]
        N.flaeche([P(u, w, .08) for u, w in r] if s < 0 else [P(u, w, .08) for u, w in [(math.cos(R(a)) * .32, math.sin(R(a)) * .32 + .52) for a in range(-70, 251, 32)] + [(-.05, .62)]], 'gelb')
    for i in range(m):  # flaches Dach aus Rinde und Blech, First oben
        t = [2 * (i + k) / m - 1 for k in (0, 1)]
        K = [(1.36, 15.60), (1.42, 15.98), (.20, 16.32), (.20, 16.52)]
        for v in (-1, 1):
            for (y0, za), (y1, zb) in zip(K, K[1:]):
                f = [(tt * 12.1, v * y, z + hub(tt)) for tt, y, z in ((t[0], y0, za), (t[1], y0, za), (t[1], y1, zb), (t[0], y1, zb))]
                N.flaeche(f if v < 0 else f[::-1], 'dach')
        N.flaeche([(tt * 12.1, y, 16.52 + hub(tt)) for tt, y in ((t[0], -.20), (t[1], -.20), (t[1], .20), (t[0], .20))], 'dach')
        N.flaeche([(tt * 12.1, y, 15.60 + hub(tt)) for tt, y in ((t[0], 1.36), (t[1], 1.36), (t[1], -1.36), (t[0], -1.36))], 'schwarz')
    for s in (-1, 1):
        f = [(s * 12.1, y, z + hub(1)) for y, z in ((-1.36, 15.60), (1.36, 15.60), (1.42, 15.98), (.20, 16.32), (.20, 16.52), (-.20, 16.52), (-.20, 16.32), (-1.42, 15.98))]
        N.flaeche(f if s > 0 else f[::-1], 'dach')
    # Tafeln: Meerseite 嚴嶋神社, Schreinseite 伊都岐島神社
    for ny, k in ((-1, 'itsuku'), (1, 'itsuki')):
        F = (0., ny * .34, 0, ny)
        namenstafel(N, F, 1.82, 11.6, 2.56, st, 'tafeln2', BILD[k], neig=.20, dick=.16, rand='schwarz')
        namenstafel(N, (0., ny * .33, 0, ny), 1.7, 11.62, 2.5, 2, 'schwarz', (0, 1, 0, 1), neig=.20, dick=.02) if st == 0 else None
        N.flaeche([(-ny * k * .9, ny * (.34 + (z - 11.6) * .20), z) for k, z in ((1, 11.6), (-1, 11.6), (-1, 14.1), (1, 14.1))][::-1], 'schwarz') if st < 2 else None
        for s in (-1, 1) if st == 0 else ():  # goldene Haken
            for z in (11.45, 14.2):
                quaderz(N, F, s * .86 - .07, s * .86 + .07, .1, .30 + (z - 11.5) * .2, z, z + .22, 'gelb')
    return N


OTORII = (34.297299, 132.318135, 130.7)


def otorii(lib, aus):
    M = MalA('itsukushima-shrine-otorii', lib, aus, name='Großes Torii von Itsukushima', gross=1.6, atlas=(2048, 1024, 512))
    farben(M, rot=(.66, .105, .032), zhell=.2)
    schriftfarben(M, 'tafeln2')
    M.farbton('muschel', (.075, .068, .050), rau=.95, schmutz=.6, var=.55, streifen=.5, kante=0, dichte=1.2)
    M.farbton('schwarz', (.020, .019, .019), rau=.5, schmutz=.3, var=.1, streifen=.1, kante=.004, dichte=.7)
    M.farbton('dachblech', (.045, .040, .036), rau=.6, schmutz=.3, var=.2, streifen=.2, kante=.004, dichte=.8)
    M.farbton('dach', (.155, .235, .185), rau=.7, schmutz=.45, var=.25, streifen=.3, kante=.006, dichte=1.)
    M.farbton('gelb', (.62, .40, .065), rau=.5, schmutz=.3, var=.08, streifen=.1, kante=.004, dichte=.8)
    for st in (0, 1, 2):
        M.stufe(st, _otorii(M, st), kaefig=(.07, .3, .9)[st])
    w = welt(*OTORII)
    M.fertig(*OTORII, wikidata='Q97940130', name_lokal='厳島神社 大鳥居', deckt=['itsukushima-shrine-otorii'], sicht=5000, grund=[w(x, y) for x, y in ring(7.4, 6.4)])


# ---------- Itsukushima-Schrein ----------
ZF = 1.9  # Bodenhöhe der Stege über dem Watt


def _rinde(N, st, A, B, z0, hoch, art='kirizuma', rot=True, sp=.32, echt=False, first=(.42, .40), klein=False, **kw):
    """Rindendach der Schreinbauten: dunkle Haut, dicke schwarze Traufe, rote Sparren, dunkler Firstkasten"""
    kw = dict(dict(hohl=.30, auf=.22, lauf=4., ue=1.7, haut='rinde', rinde=True, dick=.20, ein=.75), **kw)
    D = Dach(N, min(st + 1, 2) if klein else st, A, B, z0, hoch, art, **kw)
    st, h = D.st, 'rot' if rot else 'altholz'
    D.decke().traufe(leiste=None, koepfe=('koepfe' if rot else None) if st == 0 else None, holz=h, sp=sp, echt=False, w=.08, h=.09, unter=h)
    if st < 2:
        D.firste(hb=first[0], hh=first[1], ende=.08, mat='kasten', kappe='kasten', nur=True)
    return D


def _pfaehle(N, x0, x1, y0, y1, st, t=2.4, z=ZF - .3):
    """Holzpfähle auf Steinen unter dem Boden, am Rand entlang"""
    if st:  # von Weitem genügt der Schatten unter dem Boden
        for a, b in kanten([(x0 + .3, y0 + .3), (x1 - .3, y0 + .3), (x1 - .3, y1 - .3), (x0 + .3, y1 - .3)]) if st == 1 else ():
            feld(N, a, b, UNTEN, z, 'unterboden')
        return
    nx, ny = max(1, round((x1 - x0) / t)), max(1, round((y1 - y0) / t))
    for i in range(nx + 1):
        for j in range(ny + 1):
            if i in (0, nx) or j in (0, ny):
                x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
                N.quader(x - .13, y - .13, UNTEN, x + .13, y + .13, z, 'pfahl', ohne='uo')


def _boden(N, x0, x1, y0, y1, st, pf=2.4, mat='steg', z=ZF, dick=.22):
    N.quader(x0, y0, z - dick, x1, y1, z, mat)
    _pfaehle(N, x0 + .25, x1 - .25, y0 + .25, y1 - .25, st, pf, z - dick)


def _gang(N, st, a, b, breit, zu=(False, False), hoch=1.95, w=1.95):
    """Überdachter Wandelgang von a nach b: rote Pfosten, Brüstung mit weißen Feldern auf der einen, offenes Geländer auf der anderen Seite, flaches Rindendach. zu: Stirnseite offen lassen (stößt an ein Dach)"""
    F, L = rahmen(a, b)
    G = Gestellt(N, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    X, H = L / 2, ZF + 2.55
    _boden(G, -X, X, -w - .25, w + .25, st, 2.75)
    n = max(1, round(L / (2.75 if st == 0 else 5.5)))
    for y in (-w, w):
        for i in range(n + 1) if st < 2 else ():
            x = -X + .2 + (L - .4) * i / n
            G.quader(x - .10, y - .10, ZF, x + .10, y + .10, H, 'lack', ohne='uo')
        if st == 2:
            feld(G, (-X, y) if y < 0 else (X, y), (X, y) if y < 0 else (-X, y), ZF, H, 'gangwand')
            continue
        for z0, h in ((H - .16, .18), (H - .62, .10), (ZF + .62, .08), (ZF + .30, .07)):
            if st == 0:
                G.quader(-X, y - .06, z0, X, y + .06, z0 + h, 'lack')
        if st:
            G.quader(-X, y - .05, ZF + .28, X, y + .05, ZF + .70, 'lack')
    G_ = _rinde(G, st, X + .1, breit / 2, H + .34, hoch, ue=breit / 2 - w, echt=(0, 2) if st == 0 else False, sp=.42, auf=0., ein=.4, klein=True)
    if st < 2:
        giebelwand(G_, -w, w, H, dz=.22)
        _windbrett(G_, .24, fisch=False)
        feld(G, (-X, w), (X, w), H, H + .4, 'rot')
        feld(G, (X, -w), (-X, -w), H, H + .4, 'rot')


def _pavillon(N, st, x0, x1, y0, y1, art='x', weiss=2, dach=(1.05, 1.15), hoch=1.7, H=2.6, z=ZF):
    """Kleiner Bau auf der Bühne (Musikantenhaus, Torwächterschrein): unten weiße Felder zwischen roten Riegeln, darüber offen, Satteldach. art: Firstrichtung, weiss: Zahl der weißen Reihen"""
    h = z + H
    N.quader(x0 - .1, y0 - .1, z - .02, x1 + .1, y1 + .1, z + .14, 'lack', ohne='u')
    n, m = max(2, round((x1 - x0) / 1.9)), max(2, round((y1 - y0) / 1.9))
    for i in range(n + 1):
        for j in range(m + 1):
            if (i in (0, n) or j in (0, m)) and st < 2:
                x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m
                N.quader(x - .09, y - .09, z, x + .09, y + .09, h, 'lack', ohne='uo')
    r = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for a, b in kanten(r):
        zw = z + .14 + weiss * .56
        feld(N, a, b, z + .1, zw, 'weiss')
        if st == 2:
            feld(N, a, b, zw, h, 'gangwand')
            continue
        feld(N, b, a, z + .1, zw, 'weiss', vor=.04)
        for k in range(weiss + 1):
            riegel(N, a, b, z + .10 + k * .56, z + .19 + k * .56, .16, 'lack')
        for q in ((h - .2, .2), (h - .62, .1)):
            riegel(N, a, b, q[0], q[0] + q[1], .16, 'lack')
        feld(N, a, b, h, h + .32, 'rot')
    cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    if art == 'y':
        a, b = b, a
    G = Gestellt(N, cx, cy, 0. if art == 'x' else 90.)
    D = _rinde(G, st, a + dach[0], b + dach[1], h + .30, hoch, ue=dach[1], echt=(0, 2), sp=.30, ein=dach[0] - .05, auf=.12, klein=True)
    giebelwand(D, -b, b, h, balken=((.35, b * .62),) if st == 0 else (), dz=.22)
    if st < 2:
        _windbrett(D, .32)


def _windbrett(D, brett=.45, mat='lack', vor=.05, unter='rot', fisch=True):
    """Giebelkanten eines Satteldachs: dunkle Stirn der Rindenlage, darunter geschwungenes Windbrett mit hellem Hängefisch, Untersicht des Überstands"""
    N, k = D.N, (7, 3, 1)[D.st]
    for s in (-1, 1):
        for v in (-1, 1):
            se, vorn = 0 if v < 0 else 2, (v < 0) == (s > 0)
            q = [D.P(se, s * D.A * (1 if v < 0 else -1), D.D * i / k, .01) for i in range(k + 1)]
            o, d = s * vor, D.dick
            for (xa, ya, za), (xb, yb, zb) in zip(q, q[1:]):
                f = lambda *p: N.flaeche(list(p) if vorn else list(p)[::-1], m)
                m = 'rinde'
                f((xa + o, ya, za - d), (xb + o, yb, zb - d), (xb + o, yb, zb), (xa + o, ya, za))
                f((xa + o, ya, za), (xb + o, yb, zb), (xb, yb, zb), (xa, ya, za))
                m = mat
                f((xa + o * .6, ya, za - d - brett), (xb + o * .6, yb, zb - d - brett), (xb + o * .6, yb, zb - d), (xa + o * .6, ya, za - d))
                if D.st < 2:
                    f((xa + o * .6, ya, za - d - brett), (xa - o, ya, za - d - brett), (xb - o, yb, zb - d - brett), (xb + o * .6, yb, zb - d - brett))
                    f((xa - o, ya, za - d), (xb - o, yb, zb - d), (xb - o, yb, zb - d - brett), (xa - o, ya, za - d - brett))
        for v in (-1, 1):  # Untersicht des Überstands bis zur Giebelwand
            se = 0 if v < 0 else 2
            for i in range(k):
                q = [D.P(se, s * u * (1 if v < 0 else -1), D.D * j / k, -D.dick - .02) for u, j in ((D.A, i), (D.A - D.ein - .1, i), (D.A - D.ein - .1, i + 1), (D.A, i + 1))]
                N.flaeche(q if (v < 0) == (s > 0) else q[::-1], unter)
        if D.st < 2 and fisch:
            z = D.P(0, 0., D.D)[2] - D.dick
            x = s * (D.A + vor + .02)
            b = min(1., brett / .45)
            p = [(x, y * b, z - brett * .5 - h * b) for y, h in ((-.30, 0), (-.36, .55), (0., .95), (.36, .55), (.30, 0))]
            N.flaeche(p if s > 0 else p[::-1], 'altsilber')


def _halle(N, st, cx, cy, grad, X, Y, dach, H, art='irimoya', offen=(0, 1, 2, 3), z=ZF, bay=2.9, wand=False, rot=True, klein=False, **kw):
    """Halle über dem Wasser: runde Säulen, Kopfbalken, helle Felder darüber, Geländer mit weißen Feldern; dach: (Überstand x, Überstand y, Anstieg)"""
    G = Gestellt(N, cx, cy, grad)
    h, holz = z + H, 'lack' if rot else 'altholz'
    _boden(G, -X - 1.1, X + 1.1, -Y - 1.1, Y + 1.1, st, 3.4)
    bay *= 1.8 if st == 1 else 1.
    nx, ny = max(1, round(2 * X / bay)), max(1, round(2 * Y / bay))
    r = ring(X, Y)
    for i in range(nx + 1):
        for j in range(ny + 1):
            if (i in (0, nx) or j in (0, ny)) and (st < 2 or (i in (0, nx) and j in (0, ny))):
                saeule(G, -X + 2 * X * i / nx, -Y + 2 * Y * j / ny, z, h, .17, max(st, 1), mat=holz, fuss=None, kissen=False, n=(7, 4, 4)[st])
    for i, (a, b) in enumerate(kanten(r)):
        if st < 2:
            for z0, z1 in ((h - .22, h), (h - .95, h - .80)):
                riegel(G, a, b, z0, z1, .2, holz)
        feld(G, a, b, h - .82, h - .2, 'weiss' if rot else holz)
        feld(G, b, a, h - .82, h - .2, 'weiss' if rot else holz, vor=.03) if st < 2 else None
        feld(G, a, b, h, h + .55, 'rot' if rot else holz)
        if wand or i not in offen:
            feld(G, a, b, z, h - .8, 'weiss' if rot else holz)
            for q in ((0, .9, 1.8), (.9,), ())[st] if rot else ():
                riegel(G, a, b, z + q, z + q + .14, .2, holz)
        elif st == 2:
            feld(G, a, b, z, h - .8, 'gangwand')
        else:
            tief = 2.2
            F, L = rahmen(a, b)
            u = [(F[0] - F[3] * q - F[2] * tief, F[1] + F[2] * q - F[3] * tief) for q in (-L / 2 + tief, L / 2 - tief)]
            feld(G, u[0], u[1], z, h, 'dunkel')
    if st < 2:  # Geländer: rote Pfosten mit weißen Feldern
        for i, (a, b) in enumerate(kanten(ring(X + 1.0, Y + 1.0))):
            for z0, z1 in ((z - .02, z + .10), (z + .58, z + .68)):
                riegel(G, a, b, z0, z1, .12, holz)
            if st == 0:
                feld(G, a, b, z + .1, z + .58, 'weiss' if rot else holz)
                feld(G, b, a, z + .1, z + .58, 'weiss' if rot else holz, vor=.02)
                F, L = rahmen(a, b)
                n = max(1, round(L / 2.8))
                for k in range(n + 1):
                    quaderz(G, F, -L / 2 + L * k / n - .07, -L / 2 + L * k / n + .07, -.08, .08, z - .5, z + .80, holz, 'u')
    D = _rinde(G, st, X + dach[0], Y + dach[1], h + .62, dach[2], art, rot=rot, klein=klein, ue=dach[1], echt=(0, 1, 2, 3) if art == 'irimoya' else (0, 2), **dict(dict(sp=.34, auf=.55, lauf=4.5, dick=.30, first=(.5, .55), ein=dach[0] * .8 if art == 'kirizuma' else .7), **kw))
    if art == 'irimoya':
        D.giebel(feld='weiss' if rot else holz, holz=holz, brett=.45, zier='altsilber', unter='rot' if rot else holz)
    else:
        giebelwand(D, -Y, Y, h - .1, mat='weiss' if rot else holz, holz=holz, balken=((1.1, Y * .72), (2.3, Y * .46)) if dach[2] > 4 else ((.7, Y * .6),), dz=.34)
        _windbrett(D, .5 if dach[2] > 4 else .32, holz, unter='rot' if rot else holz)
    return D


def _bronzelampe(N, x, y, z, st, h=2.5, mat='kupferalt'):
    """Hohe Bronzelaterne auf der Bühne: Sockel, Säule, sechseckiges Lichthaus, geschwungener Hut mit Knauf"""
    p = [(.62, 0), (.62, .12), (.44, .22), (.34, .38), (.16, .50), (.14, .95), (.20, 1.0), (.14, 1.06), (.17, 1.36), (.42, 1.50), (.42, 1.58), (.27, 1.60), (.27, 1.94), (.60, 1.98), (.55, 2.05), (.26, 2.20), (.10, 2.27), (.14, 2.36), (.09, 2.46), (0., 2.52)]
    N.dreh([(r * h / 2.5, z + q * h / 2.5) for r, q in (p if st == 0 else p[::3] + [p[-1]])], mat, n=(12, 6, 4)[st], mitte=(x, y))
    if st == 0:
        for k in range(6):
            w = R(60 * k + 30)
            F = (x + math.cos(w) * .25 * h / 2.5, y + math.sin(w) * .25 * h / 2.5, math.cos(w), math.sin(w))
            quaderz(N, F, -.07, .07, 0, .03, z + 1.64 * h / 2.5, z + 1.90 * h / 2.5, 'dunkel', 'h')


def _schrein(M, st):
    """Itsukushima-Schrein: Haupthalle, Bethalle und Reinigungshalle hintereinander, davor Bühne mit Tanzpodest, Musikantenhäusern und Landzunge, beiderseits Wandelgänge auf Pfählen, links der Gastschrein, rechts Noh-Bühne und Bogenbrücke"""
    N = M.netz('schrein%d' % st)
    # Mittelachse x = -6,2
    H1 = _halle(N, st, -6.4, 11.5, 0., 13.6, 6.4, (2.4, 3.1, 7.0), 4.0, 'kirizuma', offen=(), hohl=.42, auf=.35, dick=.42, first=(.65, .8), bay=3.4)  # Haupthalle
    if st < 2:  # grüne Gitterfenster und rote Türen in der Haupthalle
        for a, b in (((-20., 17.9), (-20., 5.1)), ((7.2, 5.1), (7.2, 17.9))):
            for u, m_ in ((-4., 'gruen'), (0., 'lack'), (4., 'gruen')):
                F, L = rahmen(a, b)
                quaderz(N, F, u - 1.0, u + 1.0, 0, .05, ZF + (1.1 if m_ == 'gruen' else .2), ZF + 2.6, m_, 'h')
    _halle(N, st, -6.4, -8.9, 0., 15.2, 6.7, (2.7, 2.8, 5.9), 3.7, hohl=.36, dg=3.6, first=(.6, .7), lauf=6., auf=.7)  # Bethalle
    _halle(N, st, -4.9, -28.2, 90., 7.0, 5.4, (2.3, 2.6, 4.6), 3.3, hohl=.36, dg=3.0, first=(.55, .6), auf=.7)  # Reinigungshalle, Giebel zum Meer
    g = Gestellt(N, -6.1, 1.3, 90.)
    _rinde(g, st, 3.6, 5.6, ZF + 4.3, 3.0, ue=1.2, auf=0.)  # Verbindungsdach zwischen Bet- und Haupthalle
    # ---- Bühne
    Zb = ZF - .15
    _boden(N, -28.9, 17.6, -56.4, -36.4, st, 3.1, 'steg', Zb)
    _boden(N, -10.4, 1.0, -61.0, -56.4, st, 2.6, 'steg', Zb)
    _boden(N, -7.7, -3.0, -71.5, -61.0, st, 2.3, 'steg', Zb)
    if st < 2:
        for x0, x1, y0, y1 in ((-16.6, -10.2, -60.6, -54.6), (.8, 7.0, -60.6, -54.6), (-8.0, -2.7, -73.4, -71.3)):  # Steinblöcke der Bühnenecken
            N.quader(x0, y0, UNTEN, x1, y1, Zb - .04, 'fussstein', ohne='u')
    _bronzelampe(N, -5.35, -72.3, Zb, st, 2.9)
    for x in (-9.6, .2):
        _bronzelampe(N, x, -60.2, Zb, st, 2.3)
    # Tanzpodest: schwarzer Sockel, rotes Geländer, goldene Knäufe, Treppen vorn und hinten
    tx0, tx1, ty0, ty1, zt = -7.95, -2.75, -45.3, -39.4, Zb + .55
    N.quader(tx0, ty0, Zb, tx1, ty1, zt, 'schwarz', ohne='u')
    N.quader(tx0 + .1, ty0 + .1, zt, tx1 - .1, ty1 - .1, zt + .02, 'steg', ohne='u')
    for y, s in ((ty0, -1), (ty1, 1)):
        for k in range(3) if st < 2 else ():
            quaderz(N, (-5.35, y, 0, s), -.8, .8, 0, .28 * (3 - k), Zb + .18 * k, Zb + .18 * (k + 1), 'schwarz', 'h')
        for a, b in (((tx0, y), (-6.25, y)), ((-4.45, y), (tx1, y))) if st == 0 else ():
            for z0 in (.1, .42, .72):
                riegel(N, a, b, zt + z0, zt + z0 + .07, .08, 'lack')
    for x in (tx0, tx1) if st < 2 else ():
        for z0 in (.1, .42, .72):
            riegel(N, (x, ty0), (x, ty1), zt + z0, zt + z0 + .07, .08, 'lack', lang=.15)
    for x, y in [(x, y) for x in (tx0, -6.25, -4.45, tx1) for y in (ty0, ty1)] + [(x, (ty0 + ty1) / 2) for x in (tx0, tx1)] if st == 0 else ():
        N.dreh([(.08, zt), (.08, zt + .88), (.12, zt + .92), (.12, zt + .98), (.06, zt + 1.02), (.11, zt + 1.12), (.08, zt + 1.20), (0, zt + 1.30)], 'gold', n=8, mitte=(x, y))
    _pavillon(N, st, -28.0, -17.4, -55.5, -51.6, 'x', 2, z=Zb)  # rechtes Musikantenhaus
    _pavillon(N, st, 6.8, 16.6, -55.5, -51.2, 'x', 2, z=Zb)
    _pavillon(N, st, -15.4, -11.2, -59.2, -55.6, 'y', 3, z=Zb, hoch=1.55)  # Torwächterschreine, Giebel zum Meer
    _pavillon(N, st, 1.7, 5.9, -59.4, -55.6, 'y', 3, z=Zb, hoch=1.55)
    # ---- Wandelgänge
    for a, b, br in (((-54.7, -20.4), (-54.7, 6.), 7.2), ((-58., 2.3), (-24.8, 2.3), 8.0), ((-30.4, -27.), (-30.4, 6.2), 8.4), ((-34.4, -23.2), (-12.6, -23.2), 7.9),
                     ((2.6, -22.6), (23.4, -22.6), 8.0), ((19.4, -26.6), (19.4, 8.2), 8.0), ((15.6, 3.6), (65.8, 3.6), 7.5), ((62., -25.2), (62., 7.8), 8.0), ((58.4, -19.4), (109., -18.4), 6.8)):
        _gang(N, st, a, b, br)
    # ---- Gastschrein im Osten, leicht verdreht
    _halle(N, st, -79.2, -31.5, 84.8, 8.2, 5.2, (1.8, 2.6, 5.4), 3.5, 'kirizuma', klein=st > 0, offen=(), hohl=.42, auf=.3, dick=.38, first=(.55, .65))
    _halle(N, st, -61.4, -33.6, 84.8, 11.6, 6.3, (2.2, 2.5, 4.9), 3.2, klein=st > 0, hohl=.36, dg=3., first=(.5, .55))
    _halle(N, st, -49.4, -35.2, -5.2 + 180., 3.6, 4.2, (1.5, 2., 3.6), 3.0, klein=True, hohl=.36, dg=2.2, first=(.45, .5))
    _gang(N, st, (-57.2, -57.8), (-58.2, -47.4), 7.2)
    _halle(N, st, -58.8, 11.9, 0., 9.8, 4.6, (1.7, 1.8, 3.6), 2.8, klein=True, wand=True, hohl=.32, dg=2.2, first=(.45, .5))  # Asazaya
    # ---- Westen: Daikoku- und Tenjin-Schrein, Noh-Bühne mit Spiegelraum
    _halle(N, st, 19.7, 15.1, 90., 5.0, 4.2, (1.6, 1.6, 3.7), 2.9, klein=True, wand=True, hohl=.34, dg=2., first=(.45, .5))
    _halle(N, st, 39., 22., 0., 3.9, 3.9, (1.2, 1.2, 3.0), 2.8, klein=True, wand=True, rot=False, hohl=.30, dg=1.8, first=(.4, .4))
    _halle(N, st, 42.6, -17.2, 90., 3.4, 3.4, (1.9, 2.0, 3.4), 3.6, 'kirizuma', klein=True, rot=False, hohl=.34, first=(.42, .45), auf=.25)
    _halle(N, st, 61.4, -32.2, 0., 7.3, 5.2, (1.5, 1.5, 3.9), 2.7, klein=True, wand=True, rot=False, hohl=.30, dg=2.2, first=(.42, .45))
    _gang(N, st, (48., -20.6), (56.6, -25.2), 4.4, hoch=1.2, w=1.3)
    # ---- Bogenbrücke (Soribashi) und lange Brücke zum Ufer
    k = (16, 6, 4)[st]
    zb = lambda y: ZF - .3 + 2.6 * math.sin(math.pi * min(1, max(0, (y - 7.8) / 23.8))) ** .9
    P = [(7.8 + 23.8 * i / k) for i in range(k + 1)]
    for y0, y1 in zip(P, P[1:]):
        z0, z1 = zb(y0), zb(y1)
        N.flaeche([(59.8, y0, z0), (63.8, y0, z0), (63.8, y1, z1), (59.8, y1, z1)], 'steg')
        N.flaeche([(59.8, y1, z1 - .35), (63.8, y1, z1 - .35), (63.8, y0, z0 - .35), (59.8, y0, z0 - .35)], 'lack')
        for x, s in ((59.8, -1), (63.8, 1)):
            for d0, d1 in ((-.35, .06), (.42, .54), (.88, 1.0)) if st < 2 else ((-.35, 1.0),):
                f = [(x + s * .06, y0, z0 + d0), (x + s * .06, y1, z1 + d0), (x + s * .06, y1, z1 + d1), (x + s * .06, y0, z0 + d1)]
                N.flaeche(f if s > 0 else f[::-1], 'lack')
                N.flaeche([(px - s * .12, py, pz) for px, py, pz in f][::-1 if s > 0 else 1], 'lack')
                N.flaeche([(x - s * .06, y0, z0 + d1), (x + s * .06, y0, z0 + d1), (x + s * .06, y1, z1 + d1), (x - s * .06, y1, z1 + d1)][::s], 'lack') if st < 2 else None
            if st < 2:
                N.quader(x - .10, y0 - .10, z0 - .3, x + .10, y0 + .10, z0 + 1.15, 'lack', ohne='u')
                N.quader(x - .16, y0 - .16, UNTEN, x + .16, y0 + .16, z0 - .3, 'pfahl', ohne='uo') if P.index(y0) % 2 == 0 else None
    for y, s in ((7.8, -1), (31.6, 1)):
        f = [(59.8, y, UNTEN), (63.8, y, UNTEN), (63.8, y, zb(y)), (59.8, y, zb(y))]
        N.flaeche(f if s < 0 else f[::-1], 'fussstein')
    _boden(N, 15.6, 18.6, 21., 55.5, st, 3., 'steg', ZF - .1)
    for x in (15.7, 18.5) if st < 2 else ():
        riegel(N, (x, 21.), (x, 55.5), ZF + .28, ZF + .40, .16, 'pfahl')
        for i in range(12) if st == 0 else ():
            N.quader(x - .08, 21.2 + i * 3.1, ZF - .1, x + .08, 21.4 + i * 3.1, ZF + .28, 'pfahl', ohne='uo')
    # ---- weiße Einfriedung der Haupthalle zum Wasser, roter Zaun an Land
    for a, b in (((-24.4, 1.8), (-24.4, 22.)), ((11.6, 22.), (11.6, 1.8)), ((-24.4, 22.), (11.6, 22.))) if st < 2 else ():
        for p in ((a, b), (b, a)):
            feld(N, *p, ZF, ZF + 1.5, 'weiss', vor=.05)
        for z0, z1 in ((ZF - .1, ZF + .08), (ZF + .72, ZF + .82), (ZF + 1.45, ZF + 1.6), (ZF + 2.0, ZF + 2.12)):
            riegel(N, a, b, z0, z1, .2, 'lack')
        F, L = rahmen(a, b)
        quaderz(N, F, -L / 2 - .2, L / 2 + .2, -.45, .45, ZF + 2.12, ZF + 2.32, 'rinde')
        for i in range(int(L / 2.4) + 1) if st == 0 else ():
            quaderz(N, F, -L / 2 + i * 2.4 - .09, -L / 2 + i * 2.4 + .09, -.12, .12, UNTEN, ZF + 2.12, 'lack', 'uo')
    N.quader(-24.6, 22.2, UNTEN, 11.8, 23.4, 1.6, 'fussstein', ohne='u')
    return N


SCHREIN = (34.29588, 132.31987, 134.)


def schrein(lib, aus):
    M = MalA('itsukushima-shrine', lib, aus, name='Itsukushima-Schrein', gross=1.9, atlas=(2048, 1024, 512))
    schreinfarben(M, rot=(.60, .085, .028), rinde=.075)
    alt = dict(schmutz=.4, var=.2, streifen=.35, kante=.004)
    M.foto('steg', 'weathered_planks', 2.4, einfarbig=True, hell=.21, farbe=(1.03, 1., .95), dichte=.7, **alt)
    M.farbton('pfahl', (.105, .088, .070), rau=.95, dichte=.7, **alt)
    M.farbton('altholz', (.150, .118, .088), rau=.9, dichte=.8, **alt)
    M.farbton('fussstein', (.20, .185, .155), rau=.95, dichte=.6, **alt)
    M.farbton('altsilber', (.52, .56, .50), rau=.6, schmutz=.2, var=.1, streifen=.1, kante=.004, dichte=.7)
    M.farbton('gangwand', (.23, .050, .025), rau=.9, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.4)
    M.farbton('unterboden', (.050, .042, .034), rau=.95, schmutz=.2, var=.3, streifen=0, kante=0, dichte=.3)
    M.farbton('kupferalt', (.115, .205, .165), rau=.7, schmutz=.4, var=.25, streifen=.4, kante=.004, dichte=.9)
    for st in (0, 1, 2):
        M.stufe(st, _schrein(M, st), kaefig=(.08, .35, 1.)[st])
    w = welt(*SCHREIN)
    M.fertig(*SCHREIN, wikidata='Q191763', name_lokal='厳島神社', deckt=['itsukushima-shrine'], sicht=4000, grund=[w(x, y) for x, y in ((-29.5, -57.), (-16.8, -61.), (-7.8, -61.2), (-7.8, -73.5), (-2.6, -73.5), (-2.6, -61.2), (7.2, -61.), (18., -57.), (24., -27.), (52., -40.), (71., -40.), (71., -23.), (109.6, -22.), (109.6, -14.8), (67., -15.), (66.6, 8.4), (64.5, 32.), (59., 32.), (58., 8.4), (45., 27.5), (33., 27.5), (26., 22.), (19., 56.), (15., 56.), (12., 24.), (-24.8, 24.), (-25.5, 7.), (-46.8, 7.), (-46.8, 18.6), (-70.8, 18.6), (-70.8, 5.), (-59.2, 5.), (-59.2, -19.), (-86.5, -20.5), (-88., -41.), (-63., -47.), (-62.6, -58.), (-53.5, -58.5), (-52., -42.), (-45., -42.), (-44.6, -29.), (-35.8, -29.), (-35.5, -27.6), (-29.5, -27.6))])


if __name__ == '__main__':
    arbeite(globals(), argumente())
