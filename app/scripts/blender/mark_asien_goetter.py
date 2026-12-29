# Wahrzeichen Asakusa: die vier Gottheiten im Kaminarimon als eigene Figuren: vorn Raijin (Donner, Trommelkranz) und Fujin (Wind, Windsack), hinten Tenryu und Kinryu. Nach Fotos frei modelliert, keine Abgüsse
# Jede Figur entsteht aus Dichtefeldern je Stoff (mark_figur.feld), daraus eine gemeinsame Haut; feines Urbild mit Stoff je Fläche, vereinfachte Netze fürs Spiel. Blick nach -y, Meter.
# Aufruf: blender -b --factory-startup -P mark_asien_goetter.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

beide = lambda *t: [(q[0],) + tuple((s * p[0], *p[1:]) if isinstance(p, tuple) and k < (2 if q[0] in 'kz' else 1) else p for k, p in enumerate(q[1:])) for q in t for s in (1, -1)]
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
grat = lambda t, p=1.4: (.5 + .5 * np.cos(2 * math.pi * t)) ** p

# Farben linear, nach den Fotos (verwitterte Bemalung), Haut etwas frischer, damit man sie hinter dem Draht erkennt
STOFFE = dict(rot=(.215, .066, .042), gruen=(.115, .180, .130), grau=(.300, .270, .235), braun=(.110, .066, .048), rosa=(.420, .255, .195), haar=(.030, .026, .024), haarblau=(.105, .125, .130), weiss=(.62, .58, .48), schwarz=(.010, .009, .009),
              mund=(.200, .022, .018), gold=(.52, .33, .085), ocker=(.270, .150, .050), tuch=(.120, .068, .038), schurz=(.255, .330, .250), hell=(.370, .345, .285), blau=(.040, .110, .240), wolke=(.105, .083, .062), sack=(.175, .175, .130), silber=(.55, .56, .58), schal=(.150, .165, .125), stab=(.46, .32, .15))


def linie(P, n=6):
    """Weiche Kurve (Catmull-Rom) durch die Punkte"""
    P = [np.array(p, float) for p in P]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    aus = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(n):
            t = k / n
            aus.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return aus + [P[-2]]


def schlauch(P, r, n=6):
    """Rundes Glied entlang einer Kurve; r = Radius je Stützpunkt oder eine Zahl"""
    L = linie(P, n)
    q = [r] * len(L) if not isinstance(r, (list, tuple)) else np.interp(np.linspace(0, len(P) - 1, len(L)), range(len(P)), r)
    return [('k', tuple(a), tuple(b), float(u), float(v)) for a, b, u, v in zip(L, L[1:], q, q[1:])]


def band(P, breit, dick, quer=(0, 1, 0), n=6, rillen=3):
    """Flatternder Schal: mehrere gleichlaufende Stränge nebeneinander ergeben ein flaches Tuch mit Längsfalten. quer = Breitenrichtung"""
    L, aus = linie(P, n), []
    Q = quer if isinstance(quer, list) else [quer] * len(P)
    w = np.stack([np.interp(np.linspace(0, len(P) - 1, len(L)), range(len(P)), [q[i] for q in Q]) for i in range(3)], 1)
    w /= np.linalg.norm(w, axis=1)[:, None]
    for k in range(rillen):
        o = (k - (rillen - 1) / 2) * breit / rillen
        p = [a + v * o for a, v in zip(L, w)]
        aus += [('k', tuple(a), tuple(b), dick * (1. - .25 * (k % 2)), dick * (1. - .25 * (k % 2))) for a, b in zip(p, p[1:])]
    return aus


class Gestalt:
    """Sammelt je Stoff ein Dichtefeld in einem gemeinsamen Raster und macht daraus Haut und Stoffnummern"""
    def __init__(s, lo, hi, h):
        s.lo, s.h, s.F, s.malt = np.array(lo, float), h, {}, []
        s.n = [int(math.ceil((b - a) / h)) for a, b in zip(lo, hi)]
        s.X, s.Y, s.Z = np.meshgrid(*[np.arange(n) * h + o for n, o in zip(s.n, s.lo)], indexing='ij', sparse=True)

    def teil(s, teile, weich=.05):
        """Dichtefeld einer Teileliste im gemeinsamen Raster"""
        from mark_figur import _abstand
        D, k = np.full(s.n, 1., np.float32), weich
        for t in teile:
            if not isinstance(t, tuple):
                k = t
                continue
            if t[0] in 'kz':
                p, r = np.array([t[1], t[2]], float), max(t[3], t[4])
            else:
                p, r = np.array([t[1]], float), t[3] + t[4] if t[0] == 'r' else float(np.linalg.norm(t[2]))
            i = [slice(max(0, int((u - r - o - k) / s.h) - 2), max(1, int((v + r - o + k) / s.h) + 4)) for u, v, o in zip(p.min(0), p.max(0), s.lo)]
            X, Y, Z = s.X[i[0]], s.Y[:, i[1]], s.Z[:, :, i[2]]
            d, E = _abstand(t, X, Y, Z).astype(np.float32), D[tuple(i)]
            g = np.maximum(k - np.abs(E - d), 0) / k if k > 0 else 0
            D[tuple(i)] = np.minimum(E, d) - (g * g * k * .25 if k > 0 else 0)
        return -D

    def dazu(s, stoff, D):
        s.F[stoff] = np.maximum(s.F[stoff], D) if stoff in s.F else D

    def huelle(s, D, dick, *masken):
        """Dünne Schicht über D, beschnitten auf die Masken (positiv = innen, in Metern)"""
        E = D + dick
        for m in masken:
            E = np.minimum(E, m)
        return E.astype(np.float32)

    def fertig(s):
        """Punkte, Vierecke, Stoffname je Viereck"""
        from mark_teile_asien import reine_haut
        namen = list(s.F)
        A = np.stack([s.F[n] for n in namen])
        P, Q = reine_haut(A.max(0), s.lo, s.h)
        P = np.asarray(P, float)
        m = P[Q].mean(1)
        i = [np.clip(np.round((m[:, a] - s.lo[a]) / s.h).astype(int), 1, s.n[a] - 2) for a in range(3)]
        w = np.array([sum(A[k][i[0] + a, i[1] + b, i[2] + c] for a, b, c in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))) for k in range(len(namen))]).argmax(0)
        w = np.array(namen, dtype='<U10')[w]
        for von, wohin, f in s.malt:  # Bemalung: Funktion des Orts, nur auf bestimmten Stoffen
            k = np.isin(w, von)
            k[k] = f(*m[k].T)
            w[k] = wohin
        return P, Q, w


# ---------- Köpfe: Einheit = Höhe vom Kinn bis zum Scheitel, Mitte im Ursprung ----------
def kopf(c, g, art, haut, haar, h):
    """Kopf an c, Höhe g, in eigenem Raster h (feiner als der Leib). art: 'zorn' (Raijin, Fujin), 'alt' (Tenryu), 'sanft' (Kinryu)"""
    G = Gestalt(*[[c[i] + g * w[i] for i in range(3)] for w in ((-.98, -.66, -1.12 if art == 'sanft' else -.66), (.98, .74, 1.10))], h)
    p = lambda x, y, z: (c[0] + x * g, c[1] + y * g, c[2] + z * g)
    e = lambda m, r, *w: ('e', p(*m), tuple(q * g for q in r), *w)
    k = lambda a, b, r, q: ('k', p(*a), p(*b), r * g, q * g)
    X, Y, Z = (G.X - c[0]) / g, (G.Y - c[1]) / g, (G.Z - c[2]) / g
    paar = lambda f: [t for s in (1, -1) for t in f(s)]
    sanft = art == 'sanft'
    T = [.10 * g, e((0, .06, .12), (.345, .41, .37)), e((0, -.05, -.20), (.255 if sanft else .315, .30, .29)), e((0, -.20, -.36), (.10 if sanft else .17, .12, .10 if sanft else .12)), k((0, .05, -.30), (0, .09, -.56), .19, .17)]
    T += [.05 * g] + paar(lambda s: [e((s * .355, .06, -.02), (.05, .10, .17)), e((s * .36, .05, -.20), (.045, .06, .07))])
    if sanft:
        T += [.05 * g] + paar(lambda s: [e((s * .15, -.255, -.12), (.12, .09, .13)), k((s * .05, -.345, .09), (s * .24, -.29, .12), .025, .02), e((s * .135, -.300, .02), (.085, .05, .042))])
        T += [.05 * g, k((0, -.34, .08), (0, -.41, -.11), .03, .042), .03 * g] + paar(lambda s: [e((s * .035, -.375, -.125), (.035, .035, .025))]) + [e((0, -.352, -.215), (.075, .035, .020)), e((0, -.345, -.252), (.062, .035, .022))]
    else:
        T += [.05 * g] + paar(lambda s: [e((s * .19, -.27, -.13), (.13, .11, .11)), k((s * .045, -.385, .075), (s * .17, -.36, .165), .050, .052), k((s * .17, -.36, .165), (s * .31, -.23, .19), .050, .028)])  # Wangen, zornige Brauen
        T += [.015 * g] + paar(lambda s: [e((s * .145, -.325, .035), (.076, .066, .062))])  # vortretende Augäpfel
        T += [.04 * g, k((0, -.37, .10), (0, -.475, -.075), .045, .068), .03 * g] + paar(lambda s: [e((s * .068, -.425, -.095), (.052, .055, .040)), k((s * .09, -.42, -.12), (s * .235, -.29, -.27), .026, .020)])  # breite Nase, Falten zum Mundwinkel
        T += [.02 * g] + schlauch([p(-.185, -.30, -.250), p(-.09, -.375, -.195), p(0, -.395, -.185), p(.09, -.375, -.195), p(.185, -.30, -.250)], .030 * g) + schlauch([p(-.185, -.30, -.255), p(-.10, -.355, -.315), p(0, -.375, -.330), p(.10, -.355, -.315), p(.185, -.30, -.255)], .032 * g)
    D = G.teil(T, .1 * g)
    vorn = Y < -.15
    if not sanft:  # Stirnfalten, Mundhöhle
        D -= (.014 * g * sm(-.10, -.20, Y) * sm(.20, .26, Z) * (1 - sm(.36, .42, Z)) * grat(Z / .065 - .8 * np.abs(X))).astype(np.float32)
        D -= (.05 * g * np.clip(1 - (X / .165) ** 2 - ((Z + .255) / .052) ** 2, 0, 1) * sm(-.15, -.25, Y)).astype(np.float32)
    G.dazu(haut, D)
    # Bemalung (Weltachsen -> Kopfachsen)
    def malt(von, wohin, f):
        G.malt.append((von, wohin, lambda x, y, z: (lambda a, b, d: (b < -.16) & (np.abs(a) < .5) & (np.abs(d) < .6) & f(a, b, d))((x - c[0]) / g, (y - c[1]) / g, (z - c[2]) / g)))
    if sanft:
        malt([haut], 'schwarz', lambda a, b, d: (np.abs(np.abs(a) - .135) < .085) & (np.abs(d - .012 - 1.8 * (np.abs(a) - .135) ** 2) < .014))
        malt([haut], 'schwarz', lambda a, b, d: (np.abs(np.abs(a) - .150) < .100) & (np.abs(d - .125 + 2.4 * (np.abs(a) - .150) ** 2) < .011))
        malt([haut], 'mund', lambda a, b, d: (np.abs(a) < .078) & (np.abs(d + .234) < .036 * (1 - (a / .085) ** 2)))
        malt([haut], 'gold', lambda a, b, d: (a ** 2 + (d - .20) ** 2 < .030 ** 2))
    else:
        malt([haut], 'mund', lambda a, b, d: (a / .165) ** 2 + ((d + .255) / .056) ** 2 < 1)
        malt([haut, 'mund'], 'weiss', lambda a, b, d: ((a / .150) ** 2 + ((d + .255) / .050) ** 2 < 1) & ((d > -.250) | (np.abs(np.abs(a) - .10) < .018)) & (np.abs((np.abs(a) / .036) % 1 - .5) < .42))
        malt([haut], 'weiss', lambda a, b, d: ((np.abs(a) - .145) / .074) ** 2 + ((d - .030) / .050) ** 2 < 1)
        malt([haut, 'weiss'], 'schwarz', lambda a, b, d: (np.abs(a) - .137) ** 2 + (d - .030) ** 2 < .030 ** 2)
        malt([haut], 'schwarz', lambda a, b, d: (((np.abs(a) - .145) / .092) ** 2 + ((d - .030) / .068) ** 2 < 1) & (d > .01))
        malt([haut], 'weiss' if art == 'alt' else 'haar', lambda a, b, d: (np.abs(a) > .04) & (np.abs(a) < .30) & (np.abs(d - .10 - .75 * np.abs(a) + 1.05 * a * a) < .034))
    # Haar
    H = [.03 * g]
    if art == 'zorn':  # Flammenhaar, wild nach oben
        H += [e((0, .10, .20), (.365, .42, .33))]
        for i in range(17):
            a = R(-8 + 196 * i / 16)
            for y, l, r in ((-.02, .30, .062), (.22, .36, .075)):
                u, w = math.cos(a), math.sin(a)
                l2 = l * (1 + .25 * math.sin(i * 2.4 + y * 9))
                H += schlauch([p(.27 * u, y, .20 + .25 * w), p((.30 + l2 * .5) * u + .03, y + .03, .22 + (.27 + l2 * .5) * w), p((.29 + l2 * .75) * u - .05 * math.sin(i), y + .05, .24 + (.30 + l2) * w + .05)], [r * g, r * .8 * g, .012 * g], 3)
    elif art == 'alt':  # dichte Locken
        H += [e((0, .11, .19), (.37, .41, .35))]
        for i in range(70):
            z = -.25 + 1.2 * ((i * .618) % 1)
            a = i * 2.39996
            w = min(max(z, -1), 1)
            q = (math.cos(a) * math.sqrt(1 - w * w), math.sin(a) * math.sqrt(1 - w * w), w)
            if q[1] > -.62 or w > .62:
                H.append(e((.37 * q[0], .11 + .41 * q[1], .19 + .36 * q[2]), (.085, .085, .080)))
        H += [e((0, .05, .58), (.12, .12, .10))] + paar(lambda s: [e((s * .34, .0, -.10), (.05, .07, .13))])
    else:  # hoher Knoten, Strähnen bis auf die Schultern
        H += [e((0, .10, .20), (.375, .42, .335)), e((0, .06, .56), (.20, .20, .17)), e((0, .04, .72), (.13, .13, .11)), k((0, .1, .44), (0, .08, .56), .17, .16)]
        H += paar(lambda s: schlauch([p(s * .33, -.04, .20), p(s * .375, .02, -.10), p(s * .36, .04, -.40), p(s * .44, .0, -.72), p(s * .46, -.10, -1.05)], [.07 * g, .06 * g, .055 * g, .050 * g, .025 * g]))
    A = G.teil(H, .03 * g)
    if art != 'sanft':
        A = A - (.5 * g * sm(-.14, -.26, Y) * (1 - sm(.27, .34, Z - .10 * np.abs(X)))).astype(np.float32)  # Gesicht bleibt frei
    else:
        A = A - (.5 * g * sm(-.10, -.20, Y) * (1 - sm(.22, .27, Z + .55 * X * X)) * (1 - sm(.27, .33, np.abs(X)))).astype(np.float32)
        A += (.010 * g * grat(np.arctan2(X, .10 - Y) * 5.5) * sm(.05, .2, Z)).astype(np.float32)
    G.dazu(haar, A)
    if sanft:  # goldener Reif
        G.dazu('gold', G.huelle(A, .022 * g, (.030 - np.abs(Z - .33 - .06 * Y)) * g))
    return G.fertig()


R = math.radians


def eins(*teile):
    """Mehrere Häute (Punkte, Vierecke, Stoffe) zu einer Liste"""
    P, Q, W, ab = [], [], [], 0
    for p, q, w in teile:
        P.append(p)
        Q.append(np.asarray(q) + ab)
        W.append(w)
        ab += len(p)
    return np.concatenate(P), np.concatenate(Q), np.concatenate(W)


def reif(G, K, r, z, d=.012, breit=1.25):
    """Schmaler goldener Halsreif: liegt auf Brust und Schulteransatz, vorn tiefer als hinten"""
    q = np.sqrt((G.X / breit) ** 2 + G.Y ** 2 + ((G.Z - z) * .8) ** 2)
    G.dazu('gold', G.huelle(K, .015, d - np.abs(q - r), G.Z - z + .16))


def hand(m, richtung, g, faust=True, finger=(0, 0, 1), gespreizt=.35):
    """Hand mit vier Fingern und Daumen. m = Handwurzel, richtung = Verlängerung des Unterarms, finger = Achse der Fingerreihe"""
    m, d, q = np.array(m, float), np.array(richtung, float), np.array(finger, float)
    d /= np.linalg.norm(d)
    q = q - d * (q @ d)
    q /= np.linalg.norm(q)
    n = np.cross(d, q)
    t = lambda v: tuple(m + (d * v[0] + q * v[1] + n * v[2]) * g)
    T = [.10 * g, ('k', t((0, 0, 0)), t((.40, 0, 0)), .20 * g, .24 * g), ('k', t((.38, -.20, 0)), t((.38, .20, 0)), .19 * g, .19 * g), .05 * g]
    for i in range(4):
        o = (i - 1.5) * .165
        if faust:
            T += schlauch([t((.52, o, .02)), t((.76, o, .06)), t((.74, o, .32)), t((.48, o, .36))], .092 * g, 3)
        else:
            w = (i - 1.5) * gespreizt
            T += schlauch([t((.50, o, 0)), t((.86, o + .30 * w, -.05 + .02 * i)), t((1.22 - .06 * abs(i - 1.3), o + .62 * w, .06 + .05 * i))], [.092 * g, .082 * g, .060 * g], 3)
    return T + schlauch([t((.12, -.22, .08)), t((.34, -.40, .20)), t((.56, -.34 if faust else -.55, .34 if faust else .22))], [.11 * g, .10 * g, .07 * g], 3)


def fuss(ferse, spitze, g):
    """Bloßer Fuß mit Zehen"""
    a, b = np.array(ferse, float), np.array(spitze, float)
    d = (b - a) / np.linalg.norm(b - a)
    q = np.cross(d, (0, 0, 1.))
    q /= np.linalg.norm(q)
    t = lambda u, v, w: tuple(a + (b - a) * u + q * v * g + np.array((0, 0, 1.)) * w * g)
    T = [.06 * g, ('k', t(0, 0, .30), t(.55, 0, .22), .32 * g, .27 * g), ('k', t(.5, -.14, .16), t(.72, -.16, .14), .20 * g, .17 * g), ('k', t(.5, .14, .16), t(.72, .16, .14), .20 * g, .17 * g), .02 * g]
    return T + [('k', t(.74, (i - 2) * .155, .14), t(.97 - .035 * abs(i - 1.5), (i - 2) * .165, .11), .090 * g, .080 * g) for i in range(5)]


def _wolken(G, felder, zoben):
    """Wolkenfels unter den sitzenden Göttern: runde Ballen mit eingerollten Kreisen"""
    T = [.09, ('e', (0, .08, zoben - .38), (.80, .52, .34)), ('e', (0, .15, zoben - .16), (.55, .42, .17))]
    for x, y, z, r, *_ in felder:
        T.append(('e', (x, y, z), (r * 1.18, r * .80, r * .86)))
    D = G.teil(T, .09)
    for x, y, z, r, s in felder:  # Spiralen auf den Ballen, von vorn gesehen
        u, w = (G.X - x) / 1.25, G.Z - z
        q = np.sqrt(u * u + w * w)
        a = np.arctan2(w, u * s)
        D += (.020 * (grat(q / .062 - a / (2 * math.pi), .8) - .55) * (1 - sm(r * .80, r * 1.02, q)) * sm(y + .02, y - .10, G.Y)).astype(np.float32)
    return np.minimum(D, (G.Z - (zoben - .68)).astype(np.float32))


def sitzer(art, h=.007):
    """Raijin oder Fujin auf dem Wolkenfels, Sitzfläche z = 0. Raijin: linkes Bild am Tor (Trommelkranz, rechter Arm mit Schlegel erhoben), Fujin: rechtes Bild (Windsack über den Schultern)"""
    rai = art == 'raijin'
    s = 1 if rai else -1  # Seite des herabhängenden Beins und des gesenkten Arms
    haut = 'rot' if rai else 'gruen'
    G = Gestalt((-1.10, -.80, -.74), (1.10, .56, 1.78), h)
    X, Y, Z = G.X, G.Y, G.Z
    P = lambda x, y, z: (s * x, y, z)
    # Rumpf: schwerer Bauch, Brust, Schultern
    T = [.10, ('e', (0, .03, .16), (.30, .25, .20)), ('e', (0, -.05, .36), (.285, .275, .23)), ('e', (0, .03, .66), (.325, .215, .25)), .05] + beide(('e', (.145, -.135, .715), (.150, .085, .105))) + [.09] + beide(('k', (.04, .05, .93), (.30, .05, .85), .10, .10), ('e', (.375, .03, .81), (.135, .130, .135)))
    T += [('k', (0, .02, .90), (0, -.04, 1.10), .105, .088)]
    leib = G.teil(T, .1)
    # gesenkter Arm und erhobener Arm
    T += [.05, ('k', P(.39, .03, .80), P(.565, -.02, .53), .100, .080), ('e', P(.50, -.05, .66), (.085, .095, .11)), ('k', P(.565, -.02, .53), P(.70, -.27, .36), .086, .055), ('e', P(.61, -.10, .48), (.075, .09, .075))]
    T += [('k', P(-.39, .03, .82), P(-.67, -.02, .93), .100, .082), ('e', P(-.52, -.04, .90), (.12, .09, .09)), ('k', P(-.67, -.02, .93), P(-.64, -.13, 1.25), .086, .055), ('e', P(-.665, -.04, 1.04), (.075, .08, .10))]
    T += hand(P(.715, -.30, .34), P(.13, -.25, -.16), .155, True, (0, .5, 1.)) + hand(P(-.637, -.14, 1.27), P(.03, -.10, .32), .155, True, (0, 1., .3))
    # Beine: eines angewinkelt, eines hängt über den Fels
    T += [.06, ('k', P(-.17, .0, .13), P(-.47, -.34, .13), .175, .125), ('e', P(-.48, -.36, .12), (.125, .125, .12)), ('k', P(-.48, -.36, .09), P(-.30, -.52, -.13), .110, .070), ('e', P(-.43, -.38, -.02), (.105, .11, .12))]
    T += [('k', P(.17, -.02, .13), P(.40, -.40, .10), .175, .125), ('e', P(.405, -.42, .09), (.120, .120, .12)), ('k', P(.40, -.43, .06), P(.13, -.52, -.40), .108, .062), ('e', P(.33, -.42, -.07), (.10, .10, .15))]
    T += fuss(P(.13, -.50, -.47), P(-.04, -.72, -.55), .155) + fuss(P(-.29, -.50, -.19), P(-.16, -.72, -.22), .15)
    K = G.teil(T, .1)
    # Muskeln: Rippen, Bauchfalten, Nabel, Rinne der Brust
    vorn = sm(.02, -.10, Y)
    K += (vorn * (.013 * (grat((Z + .22 * np.abs(X)) / .075, 1.) - .4) * sm(.50, .54, Z) * (1 - sm(.62, .66, Z)) * (1 - sm(.24, .32, np.abs(X))) - .018 * np.exp(-((Z - .515 + .25 * X * X) / .016) ** 2) * (1 - sm(.2, .3, np.abs(X)))
                  - .016 * np.exp(-(X / .016) ** 2) * sm(.60, .66, Z) * (1 - sm(.86, .92, Z)) - .030 * np.exp(-(X * X + (Z - .345) ** 2) / .022 ** 2) - .010 * np.exp(-((Z - .30 + .5 * X * X) / .014) ** 2) * (1 - sm(.16, .24, np.abs(X))))).astype(np.float32)
    G.dazu(haut, K)
    G.malt.append(([haut], 'mund', lambda x, y, z: ((np.abs(x) - .165) ** 2 + (z - .69) ** 2 < .022 ** 2) & (y < -.1)))
    haupt = kopf((0, -.080, 1.235), .40, 'zorn', haut, 'haar', h * .62)
    # Lendentuch mit Falten, Zipfel in der Mitte
    C = G.teil([.09, ('k', P(-.15, .0, .11), P(-.41, -.27, .135), .200, .166), ('k', P(.15, -.02, .11), P(.355, -.32, .110), .200, .164)], .09)
    C = np.maximum(C, np.minimum(G.teil([.05, ('e', (0, .02, .08), (.345, .29, .185)), ('e', (0, -.30, .06), (.115, .055, .19))], .05), (.235 - Z).astype(np.float32)))
    w = np.arctan2(Z - .12, np.abs(X) + .02)
    C += (.016 * (grat(np.sqrt((np.abs(X) - .02) ** 2 + (Y - .05) ** 2) / .078 + .9 * np.sin(2.2 * w) + .4 * X, 1.2) - .45) * sm(.10, -.05, Y)).astype(np.float32)
    saum = lambda x, y, z: np.minimum(np.sqrt((x - s * .355) ** 2 * .9 + (y + .32) ** 2), np.sqrt((x + s * .41) ** 2 * .9 + (y + .27) ** 2))  # Abstand zu den Knien
    C = np.minimum(C, (saum(X, Y, Z) - .085 + (Z < -.02) * .0 + np.maximum(Z - .26, 0) * 2).astype(np.float32))
    G.dazu('ocker', C)
    G.malt.append((['ocker'], 'tuch', lambda x, y, z: (saum(x, y, z) < .135) & (np.abs(x) > .16)))
    # Gürtel, Halsreif, Armreife, Fußreif in Gold
    G.dazu('gold', G.huelle(leib, .034, .026 - np.abs(Z - .262 - .10 * Y)))
    reif(G, leib, .205, .95, .015, 1.15)
    for (a, b, u) in ((P(.39, .03, .80), P(.565, -.02, .53), .62), (P(-.39, .03, .82), P(-.67, -.02, .93), .62), (P(.565, -.02, .53), P(.70, -.27, .36), .90), (P(-.67, -.02, .93), P(-.64, -.13, 1.25), .90), (P(.40, -.43, .06), P(.13, -.52, -.40), .90)):
        a, b = np.array(a), np.array(b)
        d = (b - a) / np.linalg.norm(b - a)
        m = a + (b - a) * u
        q = (X - m[0]) * d[0] + (Y - m[1]) * d[1] + (Z - m[2]) * d[2]
        G.dazu('gold', G.huelle(K, .015, .020 - np.abs(q), .16 - np.sqrt((X - m[0]) ** 2 + (Y - m[1]) ** 2 + (Z - m[2]) ** 2)))
    # Schal: hinter dem Kopf ein Bogen, vorn an den Seiten des Leibs herab, Enden flattern
    S = [.02] + band([(-.20, -.23, .16), (-.315, -.20, .42), (-.25, -.215, .66), (-.27, -.10, .92), (-.36, .14, 1.12), (-.30, .26, 1.40), (0, .28, 1.60), (.30, .26, 1.40), (.36, .14, 1.12), (.27, -.10, .92), (.25, -.215, .66), (.315, -.20, .42), (.20, -.23, .16)] if rai else
                       [(-.20, -.23, .16), (-.315, -.20, .42), (-.25, -.215, .66), (-.27, -.10, .90), (-.20, .22, .98), (0, .30, 1.0), (.20, .22, .98), (.27, -.10, .90), (.25, -.215, .66), (.315, -.20, .42), (.20, -.23, .16)], .085, .022, [(1, 0, 0)] * 4 + [(.3, .8, .4)] * (5 if rai else 3) + [(1, 0, 0)] * 4)
    for q in (1, -1):
        S += band([(q * .28, .10, .26), (q * .46, .13, .20), (q * .62, .10, .30), (q * .76, .13, .33), (q * .86, .10, .20), (q * .95, .09, .17), (q * .99, .08, .27)], .125, .020, (0, .45, 1), 6, 4)
    G.dazu('schal', G.teil(S, .02))
    if rai:  # sieben Trommeln an einem Reif, mit dem Zeichen der drei Wirbel; Schlegel in den Händen
        m, r = (.0, .30, .74), .80
        T, B = [.0], [.0]
        for w in (90, 41, -2, -38, 139, 182, 218):
            c = (r * math.cos(R(w)), m[2] + r * math.sin(R(w)))
            T += [('z', (c[0], .22, c[1]), (c[0], .36, c[1]), .125, .125), ('r', (c[0], .22, c[1]), (0, 1, 0), .122, .018)]
            B += [('z', (c[0], .25, c[1]), (c[0], .33, c[1]), .138, .138)]
            def wirbel(x, y, z, c=c):
                u, v = (x - c[0]) / .105, (z - c[1]) / .105
                q, a = np.hypot(u, v), np.arctan2(v, u)
                w = np.zeros(len(x), bool)
                for k in range(3):
                    b = (a - 2 * math.pi * k / 3) % (2 * math.pi)
                    o = 2 * math.pi * k / 3
                    w |= np.hypot(u - .42 * math.cos(o), v - .42 * math.sin(o)) < .25
                    w |= (b < 2.3) & (np.abs(q - (.52 + .13 * b)) < .20 * (1 - b / 2.4))
                return w & (y < .24)
            G.malt.append((['gold'], 'schwarz', wirbel))
        G.dazu('gold', G.teil(T, .0))
        G.dazu('mund', G.teil(B, .0))
        G.dazu('tuch', G.teil([.01] + [('k', (r * math.cos(R(a)), .30, m[2] + r * math.sin(R(a))), (r * math.cos(R(a + 8)), .30, m[2] + r * math.sin(R(a + 8))), .019, .019) for a in range(-38, 218, 8)], .01))
        G.dazu('stab', G.teil([.01, ('k', (.705, -.52, .30), (.86, -.22, .27), .020, .024), ('e', (.70, -.535, .30), (.045, .045, .045)), ('k', (-.60, -.33, 1.34), (-.665, .04, 1.40), .024, .020), ('e', (-.595, -.345, 1.335), (.045, .045, .045))], .01))
    else:  # Windsack: liegt prall auf beiden Schultern, Enden in den Händen
        B = np.maximum(G.teil([.05] + schlauch([P(-.612, .0, 1.20), P(-.47, .16, 1.09), P(-.22, .33, 1.13), P(.10, .36, 1.12), P(.38, .22, 1.06), P(.53, .04, .92), P(.615, -.10, .68), P(.665, -.20, .50)], [.045, .165, .190, .190, .180, .140, .080, .045], 5), .05),
                       G.teil([.012] + schlauch([P(-.612, .0, 1.20), P(-.632, -.11, 1.285), P(-.640, -.185, 1.36), P(-.655, -.225, 1.45), P(-.665, -.25, 1.53)], [.045, .032, .030, .050, .030], 4) + schlauch([P(.665, -.20, .50), P(.715, -.30, .37), P(.765, -.38, .28), P(.80, -.43, .19), P(.83, -.46, .11)], [.045, .032, .030, .050, .030], 4), .012))
        l = np.arctan2(Z - 1.0, X)
        B += (.012 * (grat(3.2 * np.arctan2(Y - .1, Z - 1.02) / math.pi + .5 * l, 1.) - .4)).astype(np.float32)
        G.dazu('sack', B)
        G.dazu('gold', G.teil([.0, ('r', P(-.617, -.03, 1.222), P(-.2, -1., .85), .052, .015), ('r', P(.672, -.215, .482), P(.05, -.1, -.13), .052, .015)], .0))
    G.dazu('wolke', _wolken(G, [(-.46, -.20, -.26, .22, 1), (.50, -.16, -.24, .23, -1), (-.16 * s, -.30, -.34, .19, 1), (-.72, .02, -.46, .20, -1), (.74, .04, -.44, .20, 1), (.34 * s, -.28, -.52, .20, -1), (-.42 * s, -.30, -.56, .20, 1)], -.04))
    return eins(G.fertig(), haupt)


def _steine(G, bx, by):
    """Gestufter Fels unter den Drachengöttern: zwei flache, gebrochene Platten"""
    w = np.arctan2(G.Y / by, G.X / bx)
    kerbe = .030 * grat(w * 1.75 + .12 * np.sin(5 * w), 5.) + .018 * grat(w * 3.1 + .3 + .1 * np.sin(20 * G.Z), 4.)  # senkrechte Brüche
    D = np.maximum(G.teil([.02, ('q', (0, 0, -.075), (bx, by, .085), .045)], .02) - kerbe * sm(.0, -.05, G.Z), G.teil([.02, ('q', (.02, -.01, -.25), (bx * .88, by * .90, .11), .05)], .02) - np.roll(kerbe, 17, 0))
    D -= .008 * grat(G.Z / .085 + .25 * np.sin(3 * w) + .4, 4.)
    G.dazu('wolke', D.astype(np.float32))


def tenryu(h=.007):
    """Drachengott: stehender Mann, nackter Oberkörper, brauner Schurz mit Goldrand, Stab in der Rechten, Kugel in der Linken. Füße z = 0, Höhe 2,05 m"""
    G = Gestalt((-.80, -.52, -.36), (.62, .42, 2.20), h)
    X, Y, Z = G.X, G.Y, G.Z
    T = [.08, ('e', (0, .0, 1.02), (.200, .150, .17)), ('e', (0, .0, 1.22), (.200, .140, .16)), ('e', (0, .01, 1.41), (.250, .155, .19)), .04] + beide(('e', (.105, -.100, 1.455), (.115, .065, .085))) + [.07] + beide(('k', (.03, .03, 1.62), (.22, .03, 1.555), .080, .080), ('e', (.268, .02, 1.525), (.100, .098, .105)))
    T += [('k', (0, .03, 1.58), (0, .0, 1.74), .082, .070)]
    leib = G.teil(T, .08)
    T += [.04, ('k', (-.285, .02, 1.52), (-.330, .02, 1.25), .080, .062), ('k', (-.330, .02, 1.25), (-.520, -.18, 1.30), .066, .042), ('k', (.285, .02, 1.52), (.330, .02, 1.24), .080, .062), ('k', (.330, .02, 1.24), (.375, -.24, 1.27), .066, .042)]
    T += hand((-.530, -.195, 1.302), (-.19, -.20, .05), .115, True, (.35, 0, 1.)) + hand((.380, -.26, 1.272), (.05, -.26, .03), .115, False, (1., 0, 0), .2)
    T += [.05] + beide(('k', (.100, .0, .95), (.105, -.01, .52), .115, .082), ('e', (.108, -.02, .50), (.080, .085, .085)), ('k', (.108, .0, .48), (.115, .02, .12), .078, .055), ('e', (.112, .035, .34), (.072, .080, .12)))
    T += fuss((.115, .05, .0), (.200, -.215, -.005), .125) + fuss((-.115, .05, .0), (-.225, -.200, -.005), .125)
    K = G.teil(T, .08)
    vorn = sm(.02, -.08, Y)
    K += (vorn * (.010 * (grat((Z + .25 * np.abs(X)) / .058, 1.) - .4) * sm(1.27, 1.31, Z) * (1 - sm(1.37, 1.41, Z)) * (1 - sm(.15, .21, np.abs(X))) - .012 * np.exp(-(X / .012) ** 2) * sm(1.16, 1.2, Z) * (1 - sm(1.52, 1.58, Z)) - .010 * np.exp(-((Z - 1.375 + .4 * X * X) / .012) ** 2) * (1 - sm(.18, .22, np.abs(X))))).astype(np.float32)
    G.dazu('grau', K)
    G.malt.append((['grau'], 'braun', lambda x, y, z: (z < .33) | (np.abs(x) > .40) & (z < 1.45) | (z > 1.635) & (np.abs(x) < .12)))
    haupt = kopf((0, -.045, 1.835), .335, 'alt', 'braun', 'haar', h * .62)
    f = np.arctan2(X, .02 - Y)
    # kurze Hose unter dem Schurz, Schurz in Glockenform mit Falten und Goldrand
    H = G.teil([.05] + beide(('k', (.100, .0, .90), (.108, -.01, .44), .130, .118)), .05)
    H += (.010 * (grat(f * 2.2, 1.) - .4)).astype(np.float32)
    G.dazu('hell', np.minimum(np.minimum(H, .64 - Z), (Z - .40 - .02 * np.cos(5 * f)).astype(np.float32)))
    q = 1 + .22 * np.clip((1.04 - Z) / .46, 0, 1)
    S = (.150 - np.sqrt((X / (1.42 * q)) ** 2 + (Y / (1.05 * q)) ** 2)) + .019 * (grat(f * 2.4 + .22 * np.sin(5 * Z) + .1 * np.sin(3 * f), 1.3) - .5) * np.clip((1.08 - Z) / .25, 0, 1)
    saum = .575 - .030 * np.abs(np.sin(f * 1.5))
    S = np.minimum(np.minimum(S, 1.115 - Z), Z - saum).astype(np.float32)
    G.dazu('tuch', S)
    G.malt.append((['tuch'], 'gold', lambda x, y, z: (lambda f: (z < .575 - .030 * np.abs(np.sin(f * 1.5)) + .022) | (np.abs(z - (.575 - .030 * np.abs(np.sin(f * 1.5)) + .062)) < .008) | (np.abs(z - 1.06) < .012))(np.arctan2(x, .02 - y))))
    schein = lambda x, z: (np.abs(np.abs(x) - (.070 - .62 * np.clip(.70 - z, 0, .12))) < .013) & (z > .585) & (z < 1.0)
    G.dazu('ocker', G.huelle(S, .016, .080 - .62 * np.clip(.70 - Z, 0, .12) - np.abs(X), Z - .585, -Y))
    G.malt.append((['ocker'], 'gold', lambda x, y, z: schein(x, z)))
    G.malt.append((['ocker'], 'blau', lambda x, y, z: (np.abs(x - .012 * np.sin(38 * z)) < .024) & (z > .72) & (z < .96)))
    # breiter Leibgurt mit Zickzack, weißes Tuch darunter mit Zipfeln, blaue Schnalle
    L = np.maximum(leib, S)
    G.dazu('tuch', G.huelle(L, .020, .060 - np.abs(Z - 1.150 - .03 * np.cos(2 * f))))
    G.malt.append((['tuch'], 'gold', lambda x, y, z: (np.abs(z - 1.150 - .03 * np.cos(2 * np.arctan2(x, .02 - y)) - .026 * (2 * np.abs((np.arctan2(x, .02 - y) * 2.2) % 1 - .5) * 2 - 1)) < .009) & (z > 1.05)))
    G.dazu('hell', np.maximum(G.huelle(L, .028, .030 - np.abs(Z - 1.055)), G.teil([.02] + band([(.21, -.09, 1.05), (.265, -.10, .90), (.25, -.08, .72), (.275, -.06, .56)], .07, .016, (.4, 1, 0)) + band([(-.21, -.09, 1.05), (-.265, -.10, .88), (-.25, -.08, .70), (-.27, -.06, .52)], .07, .016, (-.4, 1, 0)), .02)))
    G.dazu('blau', G.teil([.02, ('e', (0, -.185, 1.075), (.050, .035, .045)), ('e', (.045, -.175, 1.095), (.035, .025, .028)), ('e', (-.045, -.175, 1.095), (.035, .025, .028)), ('e', (0, -.18, 1.02), (.022, .025, .045))], .02))
    G.dazu('mund', G.teil([.02] + band([(0, -.20, .62), (0, -.185, .45), (.01, -.165, .28)], .085, .020, (1, 0, 0)), .02))  # Tuchzipfel zwischen den Beinen
    # Halskette, Reife an Arm und Handgelenk
    reif(G, leib, .150, 1.62, .011, 1.2)
    for m, d in (((-.300, .02, 1.40), (-.17, 0, -1)), ((.300, .02, 1.40), (.17, 0, -1)), ((-.485, -.145, 1.292), (-.69, -.72, .1)), ((.367, -.195, 1.266), (.17, -.98, .1))):
        d = np.array(d) / np.linalg.norm(d)
        a = (X - m[0]) * d[0] + (Y - m[1]) * d[1] + (Z - m[2]) * d[2]
        G.dazu('gold', G.huelle(K, .012, .014 - np.abs(a), .11 - np.sqrt((X - m[0]) ** 2 + (Y - m[1]) ** 2 + (Z - m[2]) ** 2)))
    G.dazu('stab', G.teil([.0, ('k', (-.715, -.275, 1.60), (-.460, -.275, 1.035), .021, .021)], .0))
    G.dazu('silber', G.teil([.0, ('e', (.395, -.375, 1.345), (.050, .050, .050))], .0))
    _steine(G, .44, .34)
    return eins(G.fertig(), haupt)


def kinryu(h=.007):
    """Drachengöttin: stehende Frau, schmale Gestalt, grüner Schurz, langer brauner Rock mit Goldblüten, Hand vor der Brust, Silberkugel in der gesenkten Linken"""
    G = Gestalt((-.50, -.52, -.36), (.72, .42, 2.24), h)
    X, Y, Z = G.X, G.Y, G.Z
    T = [.07, ('e', (0, .0, 1.08), (.180, .135, .15)), ('e', (0, .0, 1.25), (.145, .115, .15)), ('e', (0, .01, 1.42), (.190, .125, .16)), .04] + beide(('e', (.088, -.085, 1.425), (.078, .058, .070))) + [.06] + beide(('k', (.02, .03, 1.62), (.17, .03, 1.565), .062, .062), ('e', (.212, .02, 1.545), (.075, .075, .080)))
    T += [('k', (0, .03, 1.58), (0, .0, 1.74), .068, .058)]
    leib = G.teil(T, .07)
    T += [.035, ('k', (-.225, .02, 1.54), (-.275, .03, 1.22), .062, .050), ('k', (-.275, .03, 1.22), (-.140, -.215, 1.335), .053, .034), ('k', (.225, .02, 1.54), (.300, .03, 1.24), .062, .050), ('k', (.300, .03, 1.24), (.405, -.10, .985), .052, .034)]
    T += hand((-.130, -.225, 1.345), (.12, -.10, .13), .098, True, (.6, 0, -.6)) + hand((.412, -.11, .965), (.05, -.10, -.20), .098, False, (1., .2, 0), .15)
    T += fuss((.075, .02, .0), (.110, -.225, -.005), .112) + fuss((-.075, .02, .0), (-.120, -.220, -.005), .112)
    K = G.teil(T, .07)
    K -= (.010 * np.exp(-(X / .014) ** 2) * sm(-.03, -.08, Y) * sm(1.30, 1.34, Z) * (1 - sm(1.48, 1.54, Z))).astype(np.float32)
    G.dazu('rosa', K)
    haupt = kopf((0, -.045, 1.835), .305, 'sanft', 'rosa', 'haarblau', h * .55)
    f = np.arctan2(X, .02 - Y)
    # langer enger Rock: Falten zur Mitte gezogen, Saum schwingt nach außen
    u = np.clip((1.10 - Z) / 1.05, 0, 1)
    r = .148 + .020 * np.sin(math.pi * np.clip(u * 1.5, 0, 1)) - .006 * u + .032 * np.clip(u - .82, 0, 1) / .18
    S = r - np.sqrt((X / 1.30) ** 2 + (Y / 1.02) ** 2) + (.017 * (grat(np.abs(f) * 1.9 + .9 * u, 1.3) - .5) * sm(.05, .3, u) - .020 * np.exp(-(X / .018) ** 2) * sm(.02, -.05, Y) * sm(.25, .4, u))
    S = np.minimum(np.minimum(S, 1.12 - Z), Z - .060 - .030 * np.abs(np.sin(1.5 * f))).astype(np.float32)
    G.dazu('tuch', S)

    def blueten(x, y, z):
        f = np.arctan2(x, .02 - y)
        a, b = f * .19 / .118, (z - .08) / .135
        b = b + .5 * (np.floor(a) % 2)
        a, b = (a % 1 - .5) * .118, (b % 1 - .5) * .135
        q, w = np.hypot(a, b), np.arctan2(b, a)
        return (q < .026 + .013 * np.cos(5 * w)) & (q > .008) & (z < .80) & (np.abs(x) > .030)
    G.malt.append((['tuch'], 'gold', blueten))
    G.malt.append((['tuch'], 'gold', lambda x, y, z: z < .060 + .030 * np.abs(np.sin(1.5 * np.arctan2(x, .02 - y))) + .020))
    G.malt.append((['tuch'], 'schurz', lambda x, y, z: (np.abs(x) < .024) & (y < 0)))
    # grüner Schurz in zwei Bögen, Gürtel, schmales Tuch über der Brust
    L = np.maximum(leib, S)
    A = G.huelle(L + (.012 * (grat(np.abs(f) * 2.3 + 1.2 * u, 1.) - .5)).astype(np.float32), .022, 1.115 - Z, Z - .76 - .10 * np.abs(np.cos(1.5 * f + .0)) * 1.0)
    G.dazu('schurz', A)
    G.dazu('hell', G.huelle(np.maximum(L, A), .016, .020 - np.abs(Z - 1.105 - .02 * np.cos(f))))
    G.dazu('schal', np.maximum(G.huelle(leib, .013 + .004 * grat((Z - .34 * X) / .024), .058 - np.abs(Z - 1.470 - .34 * X), .22 - np.abs(X)), G.teil([.015] + band([(.17, -.05, 1.10), (.235, -.09, .92), (.225, -.05, .70), (.245, -.08, .48)], .06, .014, (.5, 1, 0)), .015)))
    reif(G, leib, .125, 1.635, .010, 1.2)
    for m, d in (((-.247, .024, 1.40), (-.15, 0, -1)), ((.262, .024, 1.40), (.22, 0, -1)), ((-.162, -.175, 1.316), (.48, -.86, .3)), ((.385, -.075, 1.030), (.36, -.44, -.8))):
        d = np.array(d) / np.linalg.norm(d)
        a = (X - m[0]) * d[0] + (Y - m[1]) * d[1] + (Z - m[2]) * d[2]
        G.dazu('gold', G.huelle(K, .011, .012 - np.abs(a), .09 - np.sqrt((X - m[0]) ** 2 + (Y - m[1]) ** 2 + (Z - m[2]) ** 2)))
    G.dazu('silber', G.teil([.0, ('e', (.445, -.215, .885), (.050, .050, .050))], .0))
    _steine(G, .40, .33)
    return eins(G.fertig(), haupt)


# ---------- Aufstellung ----------
def _objekt(M, teil, x, y, z, dreh, name):
    """Feines Urbild als Blender-Objekt, je Fläche mit seinem Stoff"""
    from mark_ruine import objekt
    P, Q, W = teil
    c, s = math.cos(R(dreh)), math.sin(R(dreh))
    P = np.stack([P[:, 0] * c - P[:, 1] * s + x, P[:, 0] * s + P[:, 1] * c + y, P[:, 2] + z], 1)
    ob = objekt(P, Q, name)
    me = ob.data
    if len(me.polygons) != len(W):  # Blender hat entartete Flächen gestrichen: über die Ecken zuordnen
        d = {frozenset(q): w for q, w in zip(np.asarray(Q).tolist(), W)}
        W = np.array([d[frozenset(p.vertices)] for p in me.polygons])
    for m in sorted(M.mats.values(), key=lambda m: m['i']):
        me.materials.append(m['mat'])
    nr = {n: M.mats[n]['i'] for n in set(W)}
    me.polygons.foreach_set('material_index', np.array([nr[w] for w in W], np.int32))
    me.update()
    return ob


def _beiwerk(M, st):
    """Sockelkästen unter den Figuren, goldene Scheine der beiden Drachengötter"""
    N = M.netz('beiwerk%d' % st)
    for x in (-4.18, 4.18):
        N.quader(x - .86, -2.12, .28, x + .86, -1.02, 2.42, 'sockel', ohne='u')
        N.quader(x - .40, 1.42, .28, x + .40, 2.08, 2.34, 'sockel', ohne='u')
    n = (28, 14, 8)[st]
    for x, z, r in ((4.16, 4.56, .335), (-4.18, 4.60, .320)):
        k = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        N.flaeche([(x - c * r, 1.555, z + e * r) for c, e in k], 'schein', uv=[(.5 + .488 * c, .5 + .488 * e) for c, e in k])
        if st < 2:
            for (a, b), (c, d) in zip(k, k[1:] + k[:1]):  # wulstiger Rand
                p = lambda u, v, q, y: (x - u * q * r, y, z + v * q * r)
                for q0, y0, q1, y1 in ((.93, 1.56, .97, 1.585), (.97, 1.585, 1.02, 1.55), (1.02, 1.55, 1.0, 1.52)):
                    N.flaeche([p(a, b, q0, y0), p(a, b, q1, y1), p(c, d, q1, y1), p(c, d, q0, y0)], 'goldrand')
    return N


KAMINARI = (35.711133, 139.796368, 5.2)


def formen(name, ordner):
    """Oberfläche einer Figur; das Rechnen dauert Minuten, darum wird sie neben den Ergebnissen abgelegt (vorab ohne Blender rechnen lassen: python -I <dieses Skript> <Name> <Ordner>)"""
    f = os.path.join(ordner, name + '.npz')
    if os.path.exists(f):
        d = np.load(f)
        return d['P'], d['Q'], d['W']
    P, Q, W = sitzer(name, .0065) if name in ('raijin', 'fujin') else (tenryu if name == 'tenryu' else kinryu)(.0055)
    os.makedirs(ordner, exist_ok=True)
    np.savez_compressed(f, P=P, Q=Q, W=W)
    return P, Q, W


def figuren(lib, aus):
    """Eigenes Modell mit kurzer Sicht: die Figuren stehen hinter Draht und zählen nur aus der Nähe"""
    from mark import Mal
    from mark_teile_asien import boden, welt
    M = Mal('kaminarimon-figuren', lib, aus, name='Götter im Kaminarimon', gross=.6, atlas=(2048, 1024, 256))
    for n, f in STOFFE.items():
        M.farbton(n, f, rau=.35 if n in ('gold', 'silber') else .7, schmutz=.0 if n in ('weiss', 'schwarz') else .28, var=.10, streifen=.06, kante=.003, dichte=1.)
    M.farbton('figur', (.2, .15, .1), rau=.62, schmutz=0, var=0, streifen=0, kante=0, dichte=1.)
    M.farbton('goldrand', STOFFE['gold'], rau=.4, schmutz=.3, var=.1, streifen=0, kante=.002, dichte=.6)
    M.farbton('sockel', (.085, .030, .020), rau=.8, schmutz=.3, var=.15, streifen=.1, kante=.004, dichte=.15)
    M.foto('schein', 'asien_drache', 1., rau=.45, farbe=(4.6, 5.2, 1.6), schmutz=.1, var=.05, streifen=0, patina=0, kante=0, dichte=.5)
    ab = os.path.join(aus, '..', 'figuren')
    platz = [('raijin', formen('raijin', ab), -4.18, -1.62, 3.04, 4., (6400, 1500, 130), 4.28, .30), ('fujin', formen('fujin', ab), 4.18, -1.62, 3.04, -4., (6400, 1500, 130), 4.28, .30),
             ('tenryu', formen('tenryu', ab), 4.18, 1.74, 2.64, 180., (5200, 1200, 100), 4.475, .22), ('kinryu', formen('kinryu', ab), -4.18, 1.74, 2.64, 180., (4800, 1100, 100), 4.475, .22)]
    fein = [(_objekt(M, t, x, y, z, d, n), x, y, zahl, zk, rk) for n, t, x, y, z, d, zahl, zk, rk in platz]
    bei = [_beiwerk(M, st) for st in (0, 1, 2)]
    for st in (0, 1, 2):
        N = M.netz('figuren%d' % st)
        for i, (ob, x, y, zahl, zk, rk) in enumerate(fein):
            haupt = lambda p, x=x, zk=zk, rk=rk: (np.abs(p[:, 0] - x) < rk) & (np.abs(p[:, 2] - zk) < rk)
            N.aus(M.dezimiere(ob, zahl[st], 'f%d%d' % (i, st), wichtig=(haupt, .28) if st < 2 else None), 'figur')
        M.stufe(st, [bei[st], N], quelle=[M.objekt([bei[0]], 'fein')] + [f[0] for f in fein], kaefig=(.03, .08, .3)[st])
    w = welt(*KAMINARI)
    M.fertig(*KAMINARI, deckt=[], sicht=260, grund=[w(x, y) for x, y in ((-5., -3.), (5., -3.), (5., 3.), (-5., 3.))])


if __name__ == '__main__':
    from mark import argumente
    from mark_teile_asien import arbeite
    arbeite(globals(), argumente())
