# New York: High Line (Stahlviadukt mit Beeten, Gleisen und Bänken, die Strecke läuft oben), Vessel, Türme der Hudson Yards, Empire State Building, rote Stufen und One Times Square.
# Alle Modelle genordet: x Ost, y Nord, z oben, Meter. Umrisse und Höhen aus der Karte (OpenStreetMap, ODbL) in mark_newyork.json, erzeugt von S/nyrio/daten.mts.
# Kacheln ny_* aus S/nyrio/kacheln.mjs (eigene Zeichnung, CC0). Tafeln und Pflanzen setzt src/welt/worldnewyork.ts dazu. Keine echten Firmenzeichen.
# Aufruf: blender -b --factory-startup -P mark_newyork.py -- <Texturensammlung> <Ausgabeordner> <funktion,…>
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mark import argumente, zufall, umriss  # noqa: E402
from mark_teile_asien import MalA, arbeite, welt, nach_modell  # noqa: E402
from mark_shibuya import lauf, deckel, gesims, ccw, GLAS  # noqa: E402

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mark_newyork.json'), encoding='utf-8'))

# ================================================================ High Line
GRUND = 3.0          # Straße in Chelsea über dem Meer
DECK = 12.2          # Belag der High Line über dem Meer, ebenso in worldnewyork.ts
H = 5.6              # halbe Breite des Viadukts
WEG = 2.15           # halbe Breite des Dielenwegs
NULLP = (40.7464, -74.0058)
KZ = 110540 / 110950   # die Welt rechnet 110540 m je Breitengrad: ohne das überlappen sich die Stücke um fast einen Meter
STUECKE = [62., 300., 540., 780., 1020., 1260., 1500., 1658.]
_nm = nach_modell(*NULLP, 0.)


def _linien():
    """Strecke und Achse des Viadukts alle 2 m, in Metern ab NULLP. Achse: die Strecke, über rund 30 m geglättet"""
    P = np.array([_nm(la, lo) for lo, la, _ in D['weg']])
    S = np.array([d for *_, d in D['weg']])
    s = np.arange(0., S[-1], 2.)
    R = np.stack([np.interp(s, S, P[:, k]) for k in (0, 1)], 1)

    def glatt(a, sig):
        k = np.arange(-4 * sig, 4 * sig + 1)
        g = np.exp(-(k / sig) ** 2 / 2)
        v = np.concatenate([np.repeat(a[:1], len(k) // 2, 0), a, np.repeat(a[-1:], len(k) // 2, 0)])
        return np.stack([np.convolve(v[:, i], g / g.sum(), 'valid') for i in range(a.shape[1])], 1)
    ab = 30  # ab hier (60 m) liegt der Weg auf dem Viadukt; davor nur Aufgang
    A = R.copy()
    A[ab:] = glatt(R[ab:], 7)
    W = R.copy()
    W[:] = glatt(R, 1.5)
    return s, W, A


S_, W_, A_ = _linien()
_t = np.gradient(A_, axis=0)
_t /= np.linalg.norm(_t, axis=1)[:, None]
_n = np.stack([_t[:, 1], -_t[:, 0]], 1)               # rechts der Laufrichtung
Q_ = np.clip(((W_ - A_) * _n).sum(1), -(H - WEG - .55), H - WEG - .55)  # Versatz des Weges gegen die Achse


def _bei(s, F):
    return np.array([np.interp(s, S_, F[:, k]) for k in range(F.shape[1])]) if F.ndim > 1 else float(np.interp(s, S_, F))


class Gang:
    """Punkt auf dem Viadukt: s Meter entlang, q Meter rechts der Achse, z über dem Meer"""

    def __init__(self, m):
        self.o = _bei(m, A_)

    def P(self, s, q, z):
        a, n = _bei(s, A_), _bei(s, _n)
        n = n / np.linalg.norm(n)
        return float(a[0] + n[0] * q - self.o[0]), float(a[1] + n[1] * q - self.o[1]) * KZ, z - GRUND

    def grad(self, s):
        t = _bei(s, _t)
        return math.degrees(math.atan2(t[1], t[0]))


def _stoffe_hl(M):
    M.foto('dielen', 'ny_dielen', 4.8, hell=.33, farbe=(1.03, 1., .95), schmutz=.12, var=.07, streifen=0., kante=0., bild=True, dichte=.8)
    M.foto('stahl', 'ny_stahl', 3., hell=.075, farbe=(1., 1.03, .97), schmutz=.25, var=.1, streifen=.3, dreck=(.10, .06, .035), kante=0., rau=.9, bild=True, dichte=.5)
    M.foto('beton', 'Concrete034', 3., hell=.33, farbe=(1.03, 1., .95), einfarbig=True, schmutz=.35, var=.08, streifen=.3, kante=.01, dichte=.5)
    M.foto('erde', 'forest_leaves_02', 2.4, hell=.085, farbe=(1.08, 1., .72), einfarbig=False, streu=True, schmutz=.1, var=.25, streifen=0., kante=0., dichte=.5)
    M.foto('holz', 'Planks028', 1.6, hell=.17, farbe=(1.35, .95, .62), einfarbig=True, schmutz=.2, var=.1, streifen=0., kante=0., dichte=1.2)
    M.foto('corten', 'Rust007', 2., hell=.085, farbe=(1.25, .95, .72), schmutz=.2, var=.12, streifen=.3, kante=0., dichte=.8)
    M.farbton('schiene', (.115, .075, .055), rau=.55, schmutz=.2, var=.12, streifen=0., kante=0., dichte=.5)
    M.farbton('lack', (.028, .034, .032), rau=.45, schmutz=.1, var=.06, streifen=0., kante=0., dichte=.4)


def _streifen(N, G, s, q0, q1, z0, z1, mat, uv=True):
    """Fläche nach oben zwischen den Versätzen q0 < q1 (Listen je Stelle), Kachel quer nach u, längs nach v"""
    b = N.mal.mats[mat]['breite']
    f = lambda a, i: a[i] if isinstance(a, (list, tuple, np.ndarray)) else a
    for i in range(len(s) - 1):
        j = i + 1
        P = [(s[i], f(q0, i), f(z0, i)), (s[i], f(q1, i), f(z1, i)), (s[j], f(q1, j), f(z1, j)), (s[j], f(q0, j), f(z0, j))]
        N.flaeche([G.P(*p) for p in P], mat, uv=[(p[1] / b, p[0] / b) for p in P] if uv else None)


def _wand(N, G, s, q, z0, z1, mat, seite):
    """Senkrechte Fläche längs, sichtbar von rechts (seite 1) oder links (-1)"""
    b = N.mal.mats[mat]['breite']
    f = lambda a, i: a[i] if isinstance(a, (list, tuple, np.ndarray)) else a
    for i in range(len(s) - 1):
        a, e = (i, i + 1) if seite > 0 else (i + 1, i)
        P = [(s[a], f(q, a), f(z0, a)), (s[e], f(q, e), f(z0, e)), (s[e], f(q, e), f(z1, e)), (s[a], f(q, a), f(z1, a))]
        N.flaeche([G.P(*p) for p in P], mat, uv=[(p[0] * seite / b, (p[2] - DECK) / b) for p in P])


def _klotz(N, G, s, q, z0, z1, ls, lq, mat, ohne='u'):
    """Kasten, längs ausgerichtet: ls mal lq"""
    x, y, _ = G.P(s, q, 0)
    N.quader(x - ls / 2, y - lq / 2, z0 - GRUND, x + ls / 2, y + lq / 2, z1 - GRUND, mat, ohne=ohne, dreh=G.grad(s), um=(x, y))


def _balken(N, G, s, q, z, d, mat, breit=None, voll=True):
    """Dünner Balken längs: oben, beide Seiten, bei voll auch unten"""
    b = (breit or d) / 2
    _streifen(N, G, s, q - b, q + b, z + d / 2, z + d / 2, mat)
    _wand(N, G, s, q + b, z - d / 2, z + d / 2, mat, 1)
    _wand(N, G, s, q - b, z - d / 2, z + d / 2, mat, -1)
    if voll:
        k = N.mal.mats[mat]['breite']
        for i in range(len(s) - 1):
            P = [(s[i + 1], q - b), (s[i + 1], q + b), (s[i], q + b), (s[i], q - b)]
            N.flaeche([G.P(a, c, z - d / 2) for a, c in P], mat, uv=[(c / k, a / k) for a, c in P])


def _bank(N, G, s, seite, st):
    """Bank, die aus den Dielen aufsteigt: schräger Betonbalken, darauf ein langer Sitz aus Holzlatten"""
    q0 = _bei(s, Q_) + seite * (WEG + .02)
    q1 = q0 + seite * .52
    a, b = min(q0, q1), max(q0, q1)
    z = DECK
    s1, s2 = s + 1.1, s + 3.7
    P = G.P
    o = [P(s, a, z + .02), P(s, b, z + .02), P(s1, b, z + .40), P(s1, a, z + .40)]
    N.flaeche(o, 'beton')
    for q, si in ((b, 1), (a, -1)):
        f = [P(s, q, z), P(s1, q, z), P(s1, q, z + .40)]
        N.flaeche(f if si > 0 else f[::-1], 'beton')
    n = 6 if st == 0 else 1
    w = (b - a) / n
    for k in range(n):
        c0, c1 = a + k * w + (.012 if n > 1 else 0), a + (k + 1) * w - (.012 if n > 1 else 0)
        N.flaeche([P(s1, c0, z + .45), P(s1, c1, z + .45), P(s2, c1, z + .45), P(s2, c0, z + .45)], 'holz', uv=[(c0 / 1.6, s1 / 1.6), (c1 / 1.6, s1 / 1.6), (c1 / 1.6, s2 / 1.6), (c0 / 1.6, s2 / 1.6)])
        if n > 1:
            for c, si in ((c1, 1), (c0, -1)):
                f = [P(s1, c, z + .37), P(s2, c, z + .37), P(s2, c, z + .45), P(s1, c, z + .45)]
                N.flaeche(f if si > 0 else f[::-1], 'holz')
    for q, si in ((b, 1), (a, -1)):
        f = [P(s1, q, z + .33), P(s2, q, z + .33), P(s2, q, z + .45), P(s1, q, z + .45)]
        N.flaeche(f if si > 0 else f[::-1], 'holz')
    N.flaeche([P(s2, a, z + .33), P(s2, a, z + .45), P(s2, b, z + .45), P(s2, b, z + .33)], 'holz')
    N.flaeche([P(s1, a, z + .33), P(s1, b, z + .33), P(s1, b, z + .45), P(s1, a, z + .45)], 'holz')
    _klotz(N, G, s2 - .25, (a + b) / 2, z, z + .34, .10, .42, 'lack', ohne='uo')


def _aufgang(N, G, st):
    """Rampe von der Gansevoort-Straße hinauf: folgt der Strecke von 3 bis 80 m"""
    ds = (2., 4., 10.)[st]
    s = np.arange(4., 82.1, ds)
    W = np.array([_bei(x, W_) for x in s])
    t = np.gradient(W, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = np.stack([t[:, 1], -t[:, 0]], 1)
    z = [_rampenhoehe(x) for x in s]
    b = 1.75
    P = lambda i, q, h: (float(W[i][0] + n[i][0] * q - G.o[0]), float(W[i][1] + n[i][1] * q - G.o[1]) * KZ, z[i] + h - GRUND)
    auf = [i for i in range(len(s)) if s[i] <= 66]  # weiter hinten liegt schon das Deck
    for i in auf[:-1]:
        j = i + 1
        N.flaeche([P(i, -b, 0), P(i, b, 0), P(j, b, 0), P(j, -b, 0)], 'dielen', uv=[(-b / 4.8, s[i] / 4.8), (b / 4.8, s[i] / 4.8), (b / 4.8, s[j] / 4.8), (-b / 4.8, s[j] / 4.8)])
        N.flaeche([P(j, -b, -.45), P(j, b, -.45), P(i, b, -.45), P(i, -b, -.45)], 'stahl')
        for q, si in ((b, 1), (-b, -1)):
            for h0, h1, m in ((-.45, .06, 'stahl'),) + (((.98, 1.06, 'lack'), (.52, .56, 'lack')) if st < 2 else ()):
                for d in ((si,) if h1 < .1 else (1, -1)):
                    f = [P(i, q, h0), P(j, q, h0), P(j, q, h1), P(i, q, h1)]
                    N.flaeche(f if d > 0 else f[::-1], m, uv=[(s[i] / 3, h0 / 3), (s[j] / 3, h0 / 3), (s[j] / 3, h1 / 3), (s[i] / 3, h1 / 3)][::1 if d > 0 else -1])
            if st < 2:
                x, y, zz = P(i, q, 0)
                N.quader(x - .03, y - .03, zz, x + .03, y + .03, zz + 1.02, 'lack', ohne='uo', dreh=math.degrees(math.atan2(t[i][1], t[i][0])), um=(x, y))
        if st < 2 and i % (4 if st == 0 else 2) == 0 and z[i] > GRUND + 1.6:
            x, y, zz = P(i, 0, -.45)
            N.quader(x - .16, y - .9, -2.5, x + .16, y + .9, zz, 'stahl', ohne='uo', dreh=math.degrees(math.atan2(t[i][1], t[i][0])), um=(x, y))


def _rampenhoehe(s):
    k = min(1., max(0., (s - 4.) / 58.))
    return GRUND + .1 + (DECK - GRUND - .1) * k


def _highline(M, i, st):
    a, b = STUECKE[i], STUECKE[i + 1]
    G = Gang((a + b) / 2)
    N = M.netz('hl%d_%d' % (i, st))
    ds = (3., 6., 12.)[st]
    n = max(2, round((b - a) / ds))
    s = np.linspace(a, b, n + 1)
    q = np.array([_bei(x, Q_) for x in s])
    z = DECK
    L, Re = list(q - WEG), list(q + WEG)
    _streifen(N, G, s, L, Re, z, z, 'dielen')
    I = H - .5                                                      # Innenkante der Brüstung
    if st < 2:                                                      # Beete, zur Mitte leicht gewölbt
        for si, Q in ((-1, L), (1, Re)):
            m = [(e + si * I) / 2 for e in Q]
            h = [z + min(.16, abs(si * I - e) * .09) for e in Q]
            if si < 0:
                _streifen(N, G, s, -I, m, z - .02, h, 'erde')
                _streifen(N, G, s, m, Q, h, z - .015, 'erde')
            else:
                _streifen(N, G, s, Q, m, z - .015, h, 'erde')
                _streifen(N, G, s, m, I, h, z - .02, 'erde')
        r = zufall(40 + i)                                          # Dielen laufen wie die Zinken eines Kamms ins Beet aus
        t, dt = a + .4, (.6, 1.2)[st]
        while t < b - 2.6:
            for si in (-1, 1):
                qe = _bei(t, Q_) + si * WEG
                platz = I - abs(qe) if qe * si > 0 else I + abs(qe)
                l = min(platz - .25, float(r.uniform(.15, 1.5)) * (.5 + .5 * math.sin(t / 23. + si)))
                if l > .12:
                    q0, q1 = sorted((qe - si * .02, qe + si * l))
                    f = [(t, q0), (t, q1), (t + .28, q1), (t + .28, q0)]
                    N.flaeche([G.P(x, y, z + .10 if abs(y) > abs(qe) + .01 else z + .012) for x, y in f], 'dielen', uv=[(x / 4.8, y / 4.8) for x, y in f])
            t += dt
    else:
        _streifen(N, G, s, -I, L, z, z, 'erde')
        _streifen(N, G, s, Re, I, z, z, 'erde')
    if st < 2:                                                      # altes Gleis: läuft gerade durch, mal im Beet, mal bündig im Belag
        for o in (.9, 2.335):
            g = o if i % 2 else -o
            _balken(N, G, s, g, z + (.10 if st == 0 else .09), .16, 'schiene', .07, voll=False)
        if st == 0:                                                 # Schwellen, wo das Gleis im Beet liegt
            for t in np.arange(a + .5, b - .5, 1.5):
                g = 1.617 if i % 2 else -1.617
                w0, w1 = g - 1.2, g + 1.2
                e = _bei(t, Q_)
                if g > 0:
                    w0 = max(w0, e + WEG + .05)
                else:
                    w1 = min(w1, e - WEG - .05)
                if w1 - w0 > .35:
                    _klotz(N, G, float(t), (w0 + w1) / 2, z - .02, z + .135, .22, w1 - w0, 'holz')
    for si in (-1, 1):                                              # Brüstung: Betonkante, darauf das alte Eisengeländer
        i0, i1 = sorted((si * (H - .5), si * H))
        _streifen(N, G, s, i0, i1, z + .32, z + .32, 'beton')
        _wand(N, G, s, si * (H - .5), z - .05, z + .32, 'beton', -si)
        _wand(N, G, s, si * H, z - .30, z + .32, 'beton', si)
        _wand(N, G, s, si * (H - .10), z - 1.75, z - .30, 'stahl', si)
        if st < 2:
            u0, u1 = sorted((si * (H - .10), si * (H - .45)))
            _streifen(N, G, s, u1, u0, z - 1.75, z - 1.75, 'stahl')  # Untergurt von unten
            _wand(N, G, s, si * (H - .45), z - 1.75, z - .30, 'stahl', -si)
            for t in np.arange(a + ds / 4, b, 3. if st == 0 else 6.):    # Konsolen unter der Betonkante
                x, y, _ = G.P(float(t), si * (H + .08), 0)
                _klotz(N, G, float(t), si * (H + .06), z - 1.70, z - .30, .14, .34, 'stahl', ohne='o')
            zg = z + .32
            dp = 1.5 if st == 0 else 3.
            for t in np.arange(a + dp / 2, b, dp):
                _klotz(N, G, float(t), si * (H - .25), zg, zg + .80, .07, .05, 'lack', ohne='uo')
            for h, d in ((.80, .085), (.52, .05), (.26, .05)):
                if st == 0:
                    _balken(N, G, s, si * (H - .25), zg + h, d, 'lack')
                else:
                    for d2 in (1, -1):
                        _wand(N, G, s, si * (H - .25), zg + h - d / 2, zg + h + d / 2, 'lack', d2)
                    if h > .7:
                        _streifen(N, G, s, si * (H - .25) - .05, si * (H - .25) + .05, zg + h + d / 2, zg + h + d / 2, 'lack')
        else:
            for d2 in (1, -1):
                _wand(N, G, s, si * (H - .25), z + 1.02, z + 1.18, 'lack', d2)
    b_ = N.mal.mats['stahl']['breite']                               # Unterseite
    for k in range(len(s) - 1):
        P = [(s[k + 1], -H + .1), (s[k + 1], H - .1), (s[k], H - .1), (s[k], -H + .1)]
        N.flaeche([G.P(x, y, z - .5) for x, y in P], 'stahl', uv=[(x / b_, y / b_) for x, y in P])
    if st == 0:
        for t in np.arange(a + 1.5, b, 3.):
            _klotz(N, G, float(t), 0., z - 1.2, z - .5, .22, 2 * H - .9, 'stahl', ohne='o')
    k = 0                                                            # Stützenpaare mit Querträger und Voute
    for t in np.arange(a + 7.5, b, 15.):
        _klotz(N, G, float(t), 0., z - 2.35, z - 1.2, .55, 2 * H - .8, 'stahl', ohne='' if st < 2 else 'o')
        for si in (-1, 1):
            _klotz(N, G, float(t), si * (H - 1.3), GRUND - 3., z - 2.35, .5, .5, 'stahl', ohne='uo')
            if st == 0:
                _klotz(N, G, float(t), si * (H - 1.3), GRUND - 3., GRUND + .7, .9, .9, 'beton')
                _klotz(N, G, float(t), si * (H - 1.3), z - 3.0, z - 2.35, .62, 1.3, 'stahl', ohne='o')
    if st < 2:                                                       # Bänke abwechselnd links und rechts, dazwischen Hochbeete aus Cortenstahl
        for j, t in enumerate(np.arange(a + 14., b - 8., 27.)):
            _bank(N, G, float(t), 1 if (j + i) % 2 else -1, st)
        for t0, t1 in BEET:
            x0, x1 = max(a, t0), min(b, t1)
            if x1 - x0 < 6:
                continue
            ss = np.linspace(x0, x1, max(2, round((x1 - x0) / ds)) + 1)
            for si in (-1, 1):
                e = np.array([_bei(x, Q_) + si * (WEG + .12) for x in ss])
                _wand(N, G, ss, list(e), z, z + .42, 'corten', -si)
                e2 = e + si * .06
                _wand(N, G, ss, list(e2), z, z + .42, 'corten', si)
                _streifen(N, G, ss, list(np.minimum(e, e2)), list(np.maximum(e, e2)), z + .42, z + .42, 'corten')
                aussen = np.full(len(ss), si * I)
                lo, hi = (aussen, e2) if si < 0 else (e2, aussen)
                _streifen(N, G, ss, list(lo), list(hi), z + (.26 if si < 0 else .36), z + (.36 if si < 0 else .26), 'erde')
    for t, si in ((a, -1), (b, 1)):                                  # Stirnseiten der beiden Enden
        if t in (STUECKE[0], STUECKE[-1]):
            f = [G.P(t, -H, z - 1.75), G.P(t, H, z - 1.75), G.P(t, H, z), G.P(t, -H, z)]
            N.flaeche(f if si < 0 else f[::-1], 'stahl')
    if i == 0:
        _aufgang(N, G, st)
    return N


BEET = ((96., 205.), (930., 1010.), (1090., 1180.))                   # hier stehen Birken in Hochbeeten aus Cortenstahl, ebenso in worldnewyork.ts


def _bahn(i):
    a, b = STUECKE[i], STUECKE[i + 1]
    g = welt(*NULLP, 0.)
    l = []
    if i == 0:
        for s in np.arange(4., 62., 6.):
            x, y = _bei(s, W_)
            l.append([*g(x, y), round(_rampenhoehe(s), 2)])
        for s in (64., 72.):
            x, y = _bei(s, W_)
            l.append([*g(x, y), DECK])
        a = 84.
    for s in np.linspace(a, b, round((b - a) / 8) + 1):
        x, y = _bei(s, A_)
        l.append([*g(x, y), DECK])
    return l


def _hl(lib, aus, i):
    M = MalA('high-line-%d' % (i + 1), lib, aus, name='High Line, Stück %d' % (i + 1), gross=2., atlas=(2048, 1024, 512))
    M.winkel = 40.
    _stoffe_hl(M)
    for st in (0, 1, 2):
        M.stufe(st, _highline(M, i, st), kaefig=(.05, .12, .5)[st])
    a, b = STUECKE[i], STUECKE[i + 1]
    m = _bei((a + b) / 2, A_)
    g = welt(*NULLP, 0.)
    lon, lat = g(*m)
    um = []
    for si in (1, -1):
        for s in np.linspace(a, b, 21)[::si]:
            um.append(g(*(np.array(_bei(s, A_)) + np.array(_bei(s, _n)) * si * H)))
    M.fertig(lat, lon, 0., wikidata='Q1125424', hoehe=GRUND, sicht=1500, grund=um, bahn=dict(linie=_bahn(i), breite=H - 1., anlauf=3 if i == 0 else 12))


# ================================================================ Vessel
PLATZ = 12.2         # Platz der Hudson Yards über dem Meer
VES = (40.753805, -74.002158)


def _vessel(M, st):
    N = M.netz('vessel%d' % st)
    RING = lambda e: 8.2 + 14.8 * (e / 15.) ** .92                  # Halbmesser je Halbgeschoss
    ZH = lambda e: 1.0 + e * 2.93
    BR, POD = 3.0, .34                                               # Breite der Läufe, halber Winkelanteil eines Podests
    w = math.radians(36)
    cu = M.mats['kupfer']['breite']

    def P(a, r, z):
        return r * math.cos(a), r * math.sin(a), z

    def streck(a0, z0, a1, z1, r0, r1, treppe):
        """Ein Trog von Winkel a0 bis a1: unten poliertes Kupfer, außen und innen Brüstung"""
        lang = (a1 - a0) * r0
        oben, unten = .34, -.42
        F = lambda pts, m, uv=None: N.flaeche(pts, m, uv=uv)
        i0, i1 = r0 - BR, r1 - BR
        uvb = [(0, 0), (lang / cu, 0), (lang / cu, BR / cu), (0, BR / cu)]
        F([P(a0, i0, z0 + unten), P(a1, i1, z1 + unten), P(a1, r1, z1 + unten), P(a0, r0, z0 + unten)], 'kupfer', uvb)
        for r, q, si in ((r0, r1, 1), (i0, i1, -1)):
            band = [P(a0, r, z0 + unten), P(a1, q, z1 + unten), P(a1, q + si * .08, z1 + oben), P(a0, r + si * .08, z0 + oben)]
            F(band if si > 0 else band[::-1], 'kupfer', [(0, 0), (lang / cu, 0), (lang / cu, .25), (0, .25)][::1 if si > 0 else -1])
            br = [P(a0, r + si * .08, z0 + oben), P(a1, q + si * .08, z1 + oben), P(a1, q + si * .12, z1 + 1.15), P(a0, r + si * .12, z0 + 1.15)]
            F(br if si > 0 else br[::-1], 'glas')
            if st < 2:
                F(br[::-1] if si > 0 else br, 'glas')
                k = [P(a0, r + si * .02, z0 + 1.15), P(a1, q + si * .02, z1 + 1.15), P(a1, q + si * .2, z1 + 1.15), P(a0, r + si * .2, z0 + 1.15)]
                k2 = [(x, y, z - .07) for x, y, z in k]
                F(k[::-1] if si > 0 else k, 'lack')
                F(k2 if si > 0 else k2[::-1], 'lack')
                if st == 0:
                    e = [k2[3], k2[2], k[2], k[3]]
                    F(e if si > 0 else e[::-1], 'lack')
        if treppe and st == 0:
            n = 9
            for j in range(n):
                f0, f1 = j / n, (j + 1) / n
                b0, b1 = a0 + (a1 - a0) * f0, a0 + (a1 - a0) * f1
                q0, q1 = r0 + (r1 - r0) * f0, r0 + (r1 - r0) * f1
                za, zb = z0 + (z1 - z0) * f0, z0 + (z1 - z0) * f1
                zo = max(za, zb)
                F([P(b0, q0 - BR, zo), P(b0, q0, zo), P(b1, q1, zo), P(b1, q1 - BR, zo)], 'stein')
                bb, qq = (b0, q0) if z1 > z0 else (b1, q1)
                s = [P(bb, qq - BR, min(za, zb)), P(bb, qq, min(za, zb)), P(bb, qq, zo), P(bb, qq - BR, zo)]
                F(s if z1 > z0 else s[::-1], 'stein')
        else:
            F([P(a0, i0, z0), P(a0, r0, z0), P(a1, r1, z1), P(a1, i1, z1)], 'stein')
    for k in range(8):
        for j in range(10):
            hoch = (j + k) % 2 == 0
            e, e2 = 2 * k + (1 if hoch else 0), 2 * k + (0 if hoch else 1)
            a = j * w + math.radians(11)
            z, r = ZH(e), RING(e)
            streck(a - POD * w / 1.0, z, a + POD * w / 1.0, z, r, r, False)
            streck(a + POD * w, z, a + (1 - POD) * w, ZH(e2), r, RING(e2), True)
            if hoch and k < 7:                                       # senkrechte Pfosten zur Reihe darüber
                zo, ro = ZH(e + 1), RING(e + 1)
                for d in (-POD * w * .8, POD * w * .8):
                    for t, s in ((-.012, -1), (.012, 1)):
                        f = [P(a + d + t, r - BR, z), P(a + d + t, r, z), P(a + d + t, ro, zo - .4), P(a + d + t, ro - BR, zo - .4)]
                        N.flaeche(f if s < 0 else f[::-1], 'kupfer')
                    f = [P(a + d - .012, r, z), P(a + d + .012, r, z), P(a + d + .012, ro, zo - .4), P(a + d - .012, ro, zo - .4)]
                    N.flaeche(f, 'kupfer')
    for j in range(10):                                              # Fuß: zehn Stahlschwerter und Sockelring
        a = j * w + math.radians(11)
        if st < 2:
            f = [P(a, 2.2, .1), P(a, RING(0) + .6, .1), P(a, RING(0), 1.), P(a, 2.8, .5)]
            N.flaeche(f, 'lack')
            N.flaeche(f[::-1], 'lack')
        if j % 2 == 0:
            for t in (-.2, .2):
                N.quader(RING(0) * math.cos(a + t) - .35, RING(0) * math.sin(a + t) - .35, -1.6, RING(0) * math.cos(a + t) + .35, RING(0) * math.sin(a + t) + .35, ZH(0), 'kupfer', ohne='uo')
    N.dreh([(9.6, -1.6), (9.6, .12), (0., .12)], 'stein', n=(40, 24, 10)[st], zu=False)
    return N


def vessel(lib, aus):
    M = MalA('vessel', lib, aus, name='Vessel', gross=2.5, atlas=(2048, 1024, 512), orm=True)
    M.winkel = 40.
    M.foto('kupfer', 'ny_kupfer', 3., hell=.20, farbe=(1.75, .92, .58), rau=.8, schmutz=.1, var=.08, streifen=.05, kante=0., bild=True)
    M.farbton('glas', (.085, .10, .115), rau=.12, schmutz=.05, var=.04, streifen=0., kante=0., glanz=1., dichte=.4)
    M.farbton('lack', (.04, .038, .036), rau=.4, schmutz=.1, var=.05, streifen=0., kante=0., dichte=.4)
    M.foto('stein', 'Concrete034', 3., hell=.24, einfarbig=True, schmutz=.2, var=.06, streifen=0., kante=0., dichte=.4)
    for st in (0, 1, 2):
        M.stufe(st, _vessel(M, st), kaefig=(.06, .15, .5)[st])
    g = welt(*VES, 0.)
    M.fertig(*VES, 0., wikidata='Q28453833', sicht=2500, hoehe=PLATZ, grund=[g(24.5 * math.cos(k * math.pi / 8), 24.5 * math.sin(k * math.pi / 8)) for k in range(16)], eben=_platzeben())


def _platzeben():
    """Der Platz der Hudson Yards liegt auf einem Deck über den Gleisen, auf Höhe der High Line"""
    R = [(-74.00262, 40.75292), (-74.00240, 40.75318), (-74.00352, 40.75372), (-74.00300, 40.75447), (-74.00248, 40.75428), (-74.00200, 40.75458), (-74.00152, 40.75452), (-74.00110, 40.75430), (-74.00205, 40.75292)]
    return dict(ring=[[a, b] for a, b in R], hoehe=PLATZ, rand=4., saum=34.)


# ================================================================ Türme aus Bauteilen der Karte
def _spitze(T, P):
    """Oberkante je Ecke: flach oder Pultdach. dach = (Himmelsrichtung, in die es abfällt; Höhe)"""
    if not isinstance(T.get('dach'), list):
        return [T['h']] * len(P)
    d, h = T['dach']
    v = (math.sin(math.radians(d)), math.cos(math.radians(d)))
    e = [p[0] * v[0] + p[1] * v[1] for p in P]
    a, b = min(e), max(e)
    return [T['h'] - h * (x - a) / max(.01, b - a) for x in e]


def _teil(N, T, g, mat, dach, boden, dach_steil='glas', kronen=True, st=0):
    P = ccw([g(la, lo) for lo, la in T['ring']])
    q = []
    for p in P:                                                      # doppelte und fast gerade Punkte weg
        if not q or math.dist(p, q[-1]) > .4:
            q.append(p)
    P = q
    o = _spitze(T, P)
    z0 = T['min'] if T['min'] > 0 else boden
    steil = isinstance(T.get('dach'), list)
    lauf(N, P, z0, o if steil else o[0], mat, v0=z0 / N.mal.mats[mat]['breite'], zu=True)
    if steil:
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        b = N.mal.mats[dach_steil]['breite']
        d = math.radians(T['dach'][0])
        for t in tessellate_polygon([[Vector((*p, 0)) for p in P]]):
            f = [P[i] for i in t]
            f = ccw(f)
            zz = [o[P.index(p)] for p in f]
            N.flaeche([(*p, z) for p, z in zip(f, zz)], dach_steil, uv=[((p[0] * math.cos(d) - p[1] * math.sin(d)) / b, z / b) for p, z in zip(f, zz)])
    else:
        deckel(N, P, o[0], dach)
        if kronen and st < 2 and T['h'] - T['min'] > 20:
            gesims(N, P, o[0] - .1, .25, 1.1, 'metall', zu=True)


def _turmstoffe(M):
    M.foto('glas', 'ny_glas', 12.6, hell=.20, farbe=(.88, 1., 1.16), rau=.6, dichte=.5, **GLAS)
    M.foto('dunkelglas', 'ny_glas', 12.6, hell=.105, farbe=(.92, 1., 1.12), rau=.6, dichte=.5, **GLAS)
    M.foto('stein', 'ny_kalk', 12., hell=.36, farbe=(1.02, 1., .95), rau=.9, dichte=.5, **GLAS)
    M.farbton('metall', (.36, .39, .42), rau=.4, schmutz=.12, var=.05, streifen=.05, kante=0., dichte=.4)
    M.farbton('dach', (.22, .22, .22), rau=.95, schmutz=.3, var=.1, streifen=0., kante=0., dichte=.2)


HY = {'30 Hudson Yards': 'glas', '10 Hudson Yards': 'glas', '50 Hudson Yards': 'dunkelglas', '55 Hudson Yards': 'dunkelglas', '15 Hudson Yards': 'glas', '35 Hudson Yards': 'stein', 'The Spiral': 'dunkelglas'}
HYM = (40.7541, -74.0014)


def _yards(M, st):
    N = M.netz('yards%d' % st)
    g = nach_modell(*HYM, 0.)
    for name, mat in HY.items():
        for T in D['tuerme'][name]['teile']:
            if T.get('dach') == 'spitz' or st == 2 and T['h'] - T['min'] < 12 and T['min'] > 0:
                continue
            _teil(N, T, g, mat, 'dach', -14., dach_steil=mat if mat != 'stein' else 'glas', st=st, kronen=name != 'The Spiral')
    # The Shed: Hülle aus hellen Kissen über einem Glaskörper
    # Die fahrbare Hülle steht zurückgeschoben über dem festen Haus: der Platz davor ist frei, vom Ende der High Line sieht man den Vessel
    a = math.radians(-29.)
    u, w = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    Q = [(p[0] * u[0] + p[1] * u[1], p[0] * w[0] + p[1] * w[1]) for p in (g(la, lo) for lo, la in D['tuerme']['The Shed']['ring'])]
    u0, u1, w0, w1 = min(q[0] for q in Q), max(q[0] for q in Q), min(q[1] for q in Q), max(q[1] for q in Q)
    u1 = u0 + (u1 - u0) * .52
    K = [(x * u[0] + y * w[0], x * u[1] + y * w[1]) for x, y in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))]
    lauf(N, K, -14., 34., 'kissen', zu=True)
    deckel(N, K, 34., 'kissen')
    if st < 2:                                                       # Stahlrauten vor den Kissen
        for A, B in zip(K, K[1:] + K[:1]):
            L = math.dist(A, B)
            nx, ny = (B[1] - A[1]) / L, -(B[0] - A[0]) / L
            n = max(2, round(L / 12))
            for i in range(n):
                for f0, f1 in ((i / n, (i + 1) / n), ((i + 1) / n, i / n)):
                    p0, p1 = [(A[0] + (B[0] - A[0]) * f + nx * .35, A[1] + (B[1] - A[1]) * f + ny * .35) for f in (f0, f1)]
                    for z0, z1 in ((.5, 17.), (34., 17.)):
                        F = [(*p0, z0 - .8), (*p0, z0 + .8), (*p1, z1 + .8), (*p1, z1 - .8)]
                        k = (F[1][0] - F[0][0], F[1][1] - F[0][1], F[1][2] - F[0][2]), (F[2][0] - F[0][0], F[2][1] - F[0][1], F[2][2] - F[0][2])
                        q = ((k[0][1] * k[1][2] - k[0][2] * k[1][1]) * nx + (k[0][2] * k[1][0] - k[0][0] * k[1][2]) * ny)
                        N.flaeche(F if q > 0 else F[::-1], 'metall')
    if st < 2:                                                       # Grünband der Spirale: Terrassen mit Pflanzen am Rand je Absatz
        for T in D['tuerme']['The Spiral']['teile']:
            if 60 < T['h'] < 300:
                Q = ccw([g(la, lo) for lo, la in T['ring']])
                gesims(N, Q, T['h'] - .2, .15, 1.3, 'gruen', zu=True)
    return N


def yards(lib, aus):
    M = MalA('hudson-yards', lib, aus, name='Hudson Yards', gross=14., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 30.
    _turmstoffe(M)
    M.farbton('kissen', (.50, .53, .55), rau=.35, schmutz=.1, var=.06, streifen=.05, kante=0., dichte=.4)
    M.farbton('gruen', (.055, .085, .03), rau=.95, schmutz=.2, var=.3, streifen=0., kante=0., dichte=.4)
    for st in (0, 1, 2):
        M.stufe(st, _yards(M, st), kaefig=(.6, 1.5, 4.)[st])
    weg = [umriss([[lo, la] for lo, la in D['tuerme'][n]['ring']], *HYM, 1.5) for n in list(HY) + ['The Shed']]
    # kleine Betriebsbauten am Ende der High Line, die neben dem Viadukt als Wohnhäuser dastünden
    gl = welt(*NULLP, 0.)
    um = [np.array(_bei(s, A_)) + np.array(_bei(s, _n)) * q for q, S in ((38., (1600., 1630., 1660., 1690.)), (-38., (1690., 1660., 1630., 1600.))) for s in S]
    weg.append([gl(*q) for q in um])
    M.fertig(*HYM, 0., wikidata='Q1633340', sicht=9000, hoehe=PLATZ, grund=weg[0], weg=weg[1:])


# ================================================================ Empire State Building
ESB = (40.748442, -73.985659)


def _empire(M, st):
    N = M.netz('esb%d' % st)
    g = nach_modell(*ESB, 0.)
    P = ccw([g(la, lo) for lo, la in D['esb']['ring']])
    lauf(N, P, -4., 7., 'sockel', zu=True)
    lauf(N, P, 7., 25., 'stein', zu=True)
    deckel(N, P, 25., 'dach')
    if st < 2:
        gesims(N, P, 24.4, .4, 1.2, 'sockel', zu=True)
    for T in sorted(D['esb']['teile'], key=lambda t: t['h']):
        if T['h'] > 325:
            continue
        Q = ccw([g(la, lo) for lo, la in T['ring']])
        z0 = T['min'] or 25.
        lauf(N, Q, z0, T['h'], 'stein', v0=z0 / 12., zu=True)
        deckel(N, Q, T['h'], 'dach')
        if st < 2:
            gesims(N, Q, T['h'] - .3, .25, 1.4, 'sockel', zu=True)
    m = [sum(v) / 8 for v in zip(*[g(la, lo) for lo, la in next(t for t in D['esb']['teile'] if t['h'] == 330)['ring']][:8])]
    n = (16, 10, 8)[st]
    # Ankermast: abgestufter Metallturm mit vier Flügeln, Kegel, Antenne
    N.dreh([(7.2, 318.), (7.2, 333.), (5.6, 333.), (5.2, 345.), (4.7, 366.), (5.3, 367.), (5.3, 370.5), (4.3, 371.), (3.9, 375.), (2.4, 379.), (1.3, 381.5), (1.0, 384.), (.95, 398.), (.62, 400.), (.55, 420.), (.3, 421.), (.22, 443.), (0., 443.2)], 'metall', n=n, mitte=tuple(m), zu=False)
    if st < 2:
        for k in range(4):
            a = math.radians(29 + 90 * k)
            c, s = math.cos(a), math.sin(a)
            for si in (-1, 1):
                F = [(m[0] + c * r - s * si * .7, m[1] + s * r + c * si * .7, z) for r, z in ((4.5, 333.), (8.2, 333.), (7.0, 350.), (4.7, 364.))]
                N.flaeche(F if si < 0 else F[::-1], 'metall')
            for (r0, z0), (r1, z1) in (((8.2, 333.), (7.0, 350.)), ((7.0, 350.), (4.7, 364.))):
                N.flaeche([(m[0] + c * r0 + s * .7, m[1] + s * r0 - c * .7, z0), (m[0] + c * r0 - s * .7, m[1] + s * r0 + c * .7, z0), (m[0] + c * r1 - s * .7, m[1] + s * r1 + c * .7, z1), (m[0] + c * r1 + s * .7, m[1] + s * r1 - c * .7, z1)], 'metall')
    return N


def empire(lib, aus):
    M = MalA('empire-state-building', lib, aus, name='Empire State Building', gross=12., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 30.
    _turmstoffe(M)
    M.foto('stein', 'ny_kalk', 12., hell=.31, farbe=(1.05, 1., .90), rau=.95, schmutz=.12, var=.05, streifen=.15, patina=0., kante=0., bild=True, dichte=.5)
    M.foto('sockel', 'Concrete034', 4., hell=.40, farbe=(1.06, 1., .88), einfarbig=True, schmutz=.2, var=.05, streifen=.2, kante=0., dichte=.4)
    for st in (0, 1, 2):
        M.stufe(st, _empire(M, st), kaefig=(.5, 1.2, 3.)[st])
    M.fertig(*ESB, 0., wikidata='Q9188', sicht=9000, front=299, grund=umriss(D['esb']['ring'], *ESB, 2.))


# ================================================================ Times Square
TSM = (40.7580, -73.9857)  # Mitte wie in worldnewyork.ts
EINS = (40.756215, -73.986560)


def _eins(M, st):
    """One Times Square: schmaler Keil, fast ganz hinter Bildschirmen. Vorn (Norden) der Stapel, oben der Mast mit der Silvesterkugel"""
    N = M.netz('eins%d' % st)
    g = nach_modell(*EINS, 0.)
    P = ccw([g(la, lo) for lo, la in D['eins']])
    lauf(N, P, -3., 5., 'laden', 1 / 3, 2 / 3, zu=True, stueck=4.)
    lauf(N, P, 5., 108., 'dunkelglas', zu=True)
    deckel(N, P, 108., 'dach')
    gesims(N, P, 107.4, .5, 2.2, 'metall', zu=True)
    if st < 2:
        gesims(N, P, 4.9, 1.1, .5, 'metall', zu=True)
    a, b = g(40.756420, -73.986460), g(40.756390, -73.986391)       # Nordkante
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    k = math.radians(30.)
    vx, vy = math.sin(k), math.cos(k)
    N.quader(m[0] - 5.6, m[1] - 1.2, 6., m[0] + 5.6, m[1] + 1.0, 104., 'metall', ohne='', dreh=-30., um=m)  # Traggerüst des Stapels
    c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
    N.dreh([(1.6, 108.), (1.6, 111.), (.34, 111.4), (.26, 133.)], 'metall', n=(10, 6, 4)[st], mitte=c, zu=True)
    r = 1.9
    n = (12, 7, 5)[st]
    N.dreh([(max(.02, r * math.sin(math.pi * i / n)), 116. - r * math.cos(math.pi * i / n)) for i in range(n + 1)], 'kugel', n=(16, 10, 6)[st], mitte=c, zu=False)
    return N


def eins(lib, aus):
    M = MalA('one-times-square', lib, aus, name='One Times Square', gross=5., atlas=(1024, 1024, 512), orm=True)
    M.winkel = 30.
    _turmstoffe(M)
    M.foto('laden', 'ny_glas', 12.6, hell=.12, rau=.6, dichte=.6, **GLAS)
    M.farbton('kugel', (.62, .66, .72), rau=.12, schmutz=0., var=.15, streifen=0., kante=0., glanz=1.)
    M.farbton('metall', (.10, .105, .11), rau=.45, schmutz=.12, var=.05, streifen=.05, kante=0., dichte=.4)
    for st in (0, 1, 2):
        M.stufe(st, _eins(M, st), kaefig=(.4, .8, 2.)[st])
    M.fertig(*EINS, 0., wikidata='Q1139633', sicht=2500, front=30, grund=umriss(D['eins'], *EINS, 2.))


STU = (40.759150, -73.984925)


def _stufen(M, st):
    """Rote Glasstufen über dem Kartenhäuschen, davor das Denkmal mit dem keltischen Kreuz, dahinter der Schilderturm am Nordende des Platzes"""
    N = M.netz('stufen%d' % st)
    g = nach_modell(*STU, 0.)
    G = lambda la, lo: g(la, lo)
    sw, so, nw, no = G(40.759096, -73.985031), G(40.759050, -73.984923), G(40.759256, -73.984975), G(40.759191, -73.984823)
    mx = lambda p, q, f: (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
    n, hoch, bis = (27, 27, 9)[st], 4.95, .84
    for i in range(n):
        f0, f1 = bis * i / n, bis * (i + 1) / n
        z0, z1 = hoch * i / n, hoch * (i + 1) / n
        a0, b0, a1, b1 = mx(sw, nw, f0), mx(so, no, f0), mx(sw, nw, f1), mx(so, no, f1)
        l = math.dist(a0, b0)
        N.flaeche([(*a0, z0), (*b0, z0), (*b0, z1), (*a0, z1)], 'rot', uv=[(0, .72), (l / 1.2, .72), (l / 1.2, .9), (0, .9)])
        N.flaeche([(*a0, z1), (*b0, z1), (*b1, z1), (*a1, z1)], 'rot', uv=[(0, .02), (l / 1.2, .02), (l / 1.2, .45), (0, .45)])
    a, b = mx(sw, nw, bis), mx(so, no, bis)
    l = math.dist(a, b)
    N.flaeche([(*a, hoch), (*b, hoch), (*no, hoch), (*nw, hoch)], 'rot', uv=[(0, .02), (l / 1.2, .02), (l / 1.2, 2.), (0, 2.)])
    for p, q, si in ((sw, nw, -1), (so, no, 1)):                     # Wangen aus Glas, darauf der Handlauf
        w = lambda f: mx(p, q, f)
        f = [(*w(0), -1.6), (*w(1), -1.6), (*w(1), hoch + 1.1), (*w(bis), hoch + 1.1), (*w(0), 1.1)]
        for d in (1, -1):
            N.flaeche(f if d * si > 0 else f[::-1], 'glas')
        x, y = q[0] - p[0], q[1] - p[1]
        e = math.hypot(x, y)
        nx, ny = y / e * .05, -x / e * .05
        for u0, z0, u1, z1 in ((0, 1.1, bis, hoch + 1.1), (bis, hoch + 1.1, 1, hoch + 1.1)):
            r, s = w(u0), w(u1)
            N.flaeche([(r[0] - nx, r[1] - ny, z0 + .05), (r[0] + nx, r[1] + ny, z0 + .05), (s[0] + nx, s[1] + ny, z1 + .05), (s[0] - nx, s[1] - ny, z1 + .05)], 'metall')
            for d in (1, -1):
                h = [(r[0] + nx * d, r[1] + ny * d, z0 - .04), (s[0] + nx * d, s[1] + ny * d, z1 - .04), (s[0] + nx * d, s[1] + ny * d, z1 + .05), (r[0] + nx * d, r[1] + ny * d, z0 + .05)]
                N.flaeche(h if d > 0 else h[::-1], 'metall')
    if st < 2:                                                       # vier Handläufe auf den Stufen
        for q in (.2, .4, .6, .8):
            for i in range(0, 27, 3 if st == 0 else 6):
                p = mx(mx(sw, nw, bis * i / 27), mx(so, no, bis * i / 27), q)
                N.quader(p[0] - .025, p[1] - .025, hoch * i / 27, p[0] + .025, p[1] + .025, hoch * i / 27 + 1.05, 'metall', ohne='uo')
            r, s = mx(sw, so, q), mx(mx(sw, nw, bis), mx(so, no, bis), q)
            for d in (.04, -.04):
                h = [(r[0] + d, r[1], 1.0), (s[0] + d, s[1], hoch + 1.0), (s[0] + d, s[1], hoch + 1.07), (r[0] + d, r[1], 1.07)]
                N.flaeche(h if d > 0 else h[::-1], 'metall')
            N.flaeche([(r[0] - .04, r[1], 1.07), (r[0] + .04, r[1], 1.07), (s[0] + .04, s[1], hoch + 1.07), (s[0] - .04, s[1], hoch + 1.07)], 'metall')
    lauf(N, [no, nw], -1.6, 3.2, 'glas')                             # Schalter unter den Stufen
    lauf(N, [no, nw], 3.2, hoch + 1.1, 'rotband')
    lauf(N, [nw, no], hoch, hoch + 1.1, 'glas')
    # Denkmal: Granitkreuz mit Ring, davor die Figur im Mantel
    x, y = G(40.758925, -73.985085)
    N.quader(x - 2.2, y - 2.2, -1.6, x + 2.2, y + 2.2, .5, 'granit', ohne='u', dreh=28., um=(x, y))
    N.quader(x - 1.1, y - .8, .5, x + 1.1, y + .8, 1.9, 'granit', ohne='u', dreh=-28., um=(x, y))
    c, s = math.cos(math.radians(-28)), math.sin(math.radians(-28))
    N.quader(x - .32, y - .02, 1.9, x + .32, y + .38, 7.1, 'granit', ohne='u', dreh=-28., um=(x, y))
    N.quader(x - 1.05, y + .02, 5.35, x + 1.05, y + .34, 5.95, 'granit', ohne='', dreh=-28., um=(x, y))
    if st < 2:
        m = 16 if st == 0 else 10
        for i in range(m):                                           # Ring des Kreuzes
            t0, t1 = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m
            for ro, ri, v in ((.78, .60, .05),):
                R = lambda t, r_, v_: (x + math.cos(t) * r_ * c - v_ * s, y + math.cos(t) * r_ * s + v_ * c, 5.65 + math.sin(t) * r_)
                N.flaeche([R(t0, ri, v), R(t0, ro, v), R(t1, ro, v), R(t1, ri, v)], 'granit')
                N.flaeche([R(t0, ro, v), R(t0, ro, v + .24), R(t1, ro, v + .24), R(t1, ro, v)], 'granit')
        fx, fy = x + s * .35, y - c * .35
        N.dreh([(.42, 1.9), (.40, 2.2), (.30, 2.9), (.34, 3.35), (.30, 3.6), (.10, 3.72), (.09, 3.8), (.15, 3.92), (.14, 4.1), (.02, 4.2)], 'bronze', n=10 if st == 0 else 7, mitte=(fx, fy), zu=False)
    # Schilderturm am Nordende: Gerüst für den Stapel von Tafeln (worldnewyork.ts), 72 m hoch, Kompass 209
    x, y = G(40.7580 + 153.8 / 110950, -73.9857 + 74.7 / (111320 * math.cos(math.radians(40.758))))
    c, s = math.cos(math.radians(-29)), math.sin(math.radians(-29))
    x, y = x + s * 1.1, y - c * 1.1
    N.quader(x - 6.6, y - .9, 5.2, x + 6.6, y + .9, 73., 'schwarz', ohne='', dreh=-29., um=(x, y))
    if st < 2:
        for q in (-5.6, 0., 5.6):
            N.quader(x + q - .25, y - .5, -1.6, x + q + .25, y + .5, 5.2, 'schwarz', ohne='uo', dreh=-29., um=(x, y))
    return N


def stufen(lib, aus):
    M = MalA('times-square-rote-stufen', lib, aus, name='Rote Stufen am Times Square', gross=2.5, atlas=(2048, 1024, 512), orm=True)
    M.winkel = 40.
    M.foto('rot', 'ny_rot', 1.2, hell=.34, farbe=(2.0, .42, .42), rau=1.1, schmutz=.05, var=.05, streifen=0., kante=0., bild=True)
    M.farbton('rotband', (.50, .012, .012), rau=.35, schmutz=.05, var=.04, streifen=0., kante=0.)
    M.farbton('glas', (.62, .70, .72), rau=.06, schmutz=.0, var=.03, streifen=0., kante=0., glanz=1., durch=.16, dichte=.4)
    M.farbton('metall', (.42, .43, .44), rau=.35, schmutz=.08, var=.05, streifen=0., kante=0.)
    M.farbton('schwarz', (.035, .037, .04), rau=.55, schmutz=.1, var=.06, streifen=0., kante=0., dichte=.3)
    M.farbton('bronze', (.075, .085, .065), rau=.5, schmutz=.3, var=.15, streifen=.2, kante=0.)
    M.foto('granit', 'Granite002B', 3., hell=.24, einfarbig=True, schmutz=.25, var=.06, streifen=.1, kante=0.)
    for st in (0, 1, 2):
        M.stufe(st, _stufen(M, st), kaefig=(.05, .15, .5)[st])
    g = welt(*STU, 0.)
    M.fertig(*STU, 0., sicht=1500, front=209, grund=[g(*nach_modell(*STU, 0.)(la, lo)) for la, lo in ((40.759290, -73.985000), (40.759090, -73.985070), (40.759020, -73.984900), (40.759200, -73.984780))], weg=[[g(*nach_modell(*STU, 0.)(la, lo)) for la, lo in ((40.75897, -73.98512), (40.75888, -73.98512), (40.75888, -73.98504), (40.75897, -73.98504))], [g(*nach_modell(*STU, 0.)(la, lo)) for la, lo in ((40.759209, -73.984795), (40.759024, -73.984925), (40.759078, -73.985055), (40.759291, -73.984984))]])  # zweiter Ring: Umriss des Baus in der Karte, etwas größer


FUNKTIONEN = {'hl%d' % (i + 1): (lambda lib, aus, i=i: _hl(lib, aus, i)) for i in range(len(STUECKE) - 1)}
FUNKTIONEN.update(vessel=vessel, yards=yards, empire=empire, eins=eins, stufen=stufen)
globals().update(FUNKTIONEN)
if __name__ == '__main__':
    arbeite(FUNKTIONEN, argumente())
