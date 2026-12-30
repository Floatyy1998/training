# Wahrzeichen Singapur: der Merlion, 8,6 m hoch: Löwenkopf mit zwei Rängen Mähnenlocken, Fischleib mit Schuppen, Wellensockel, Wasserstrahl aus dem Maul. Kein freier Scan zu finden, deshalb frei als Dichtefeld geformt; Maße aus einem Seitenfoto.
# Achsen im Skript: Blick nach -y (F = -y zeigt nach vorn), x quer, z oben, Meter, z 0 = Unterkante der Figur; beim Ablegen um SOCKEL gehoben
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mark import argumente  # noqa: E402
from mark_streifen import STREIFEN  # noqa: E402
from mark_teile_asien import MalA, arbeite, welt  # noqa: E402

ORT = (1.286783, 103.854504, 275.)  # +y zeigt nach Westen, das Gesicht nach Osten auf die Bucht
SOCKEL = 1.5


def _weich(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def _ell(X, F, Z, m, r, neig=0.):
    x, f, z = X - m[0], F - m[1], Z - m[2]
    if neig:
        c, s = math.cos(math.radians(neig)), math.sin(math.radians(neig))
        f, z = f * c - z * s, f * s + z * c
    k0 = np.sqrt((x / r[0]) ** 2 + (f / r[1]) ** 2 + (z / r[2]) ** 2)
    k1 = np.sqrt((x / r[0] ** 2) ** 2 + (f / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-5)


def _kaps(X, F, Z, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    u = np.clip(((X - a[0]) * d[0] + (F - a[1]) * d[1] + (Z - a[2]) * d[2]) / (d @ d), 0, 1)
    return np.sqrt((X - a[0] - u * d[0]) ** 2 + (F - a[1] - u * d[1]) ** 2 + (Z - a[2] - u * d[2]) ** 2) - (ra + (rb - ra) * u)


def _feld(X, Y, Z):
    """Abstandsfeld der Figur (innen negativ)"""
    F, Q = -Y, np.abs(X)  # Q: beide Seiten gleich
    ph = np.arctan2(X, F)  # 0 = vorn
    kurve = lambda z, p: np.interp(z, [e[0] for e in p], [e[1] for e in p])
    oval = lambda a, vorn, hinten: (np.sqrt((X / a) ** 2 + (F / np.where(F > 0, vorn, hinten)) ** 2) - 1) * np.minimum(a, np.minimum(vorn, hinten))
    # Leib mit Schuppenreihen, Spitzen nach unten
    a = kurve(Z, [(0, 1.62), (.8, 1.50), (2.2, 1.44), (3.6, 1.48), (5., 1.40)])
    v = kurve(Z, [(0, 1.62), (.8, 1.50), (2.2, 1.42), (3.4, 1.52), (5., 1.42)])
    h = kurve(Z, [(0, 1.70), (.8, 1.56), (2.2, 1.58), (3.6, 1.66), (5., 1.5)])
    n, hoch = 15, .46
    reihe = np.floor(Z / hoch)
    sch = np.zeros_like(Z)
    for dz in (0, 1):  # zwei Reihen überlappen
        r = reihe + dz
        u = (ph / (2 * math.pi) * n + .5 * (r % 2)) % 1. - .5
        t = Z / hoch - r + 2.6 * u * u  # 0 = Unterkante der Schuppe in der Mitte
        sch = np.maximum(sch, np.where((t > 0) & (t < 1.35), (1 - t / 1.35) * (1 - (2 * u) ** 4 * .5), 0))
    leib = oval(a, v, h) - .13 * sch
    leib = np.maximum(leib, np.maximum(-Z, Z - 5.2))
    # Mähne: zwei Glocken, die obere steht über die untere; Locken als senkrechte Wülste, unten zackig
    lock = lambda k, ver=0., zug=.0: np.abs(np.sin((np.abs(ph) + zug * np.clip(Z - 4., 0, 5)) * k / 2 + ver))  # Locken schwingen nach unten hin zum Rücken
    vorn_auf = np.clip(np.cos(ph), 0, 1)
    l2 = lock(17, .4, .07)
    u2 = 3.62 + .85 * vorn_auf ** 2 + .50 * (1 - l2)
    f2 = np.clip((6.4 - Z) / 2.6, 0, 1)
    m2 = oval(1.42 + .34 * f2, 1.30 + .22 * f2, 1.62 + .30 * f2) - .15 * l2 + .07
    m2 = np.maximum(m2, np.maximum(u2 - Z, Z - 6.8) * .8)
    l1 = lock(19, 0., .085)
    u1 = 5.02 + .75 * vorn_auf ** 2 + .46 * (1 - l1)
    kap = kurve(Z, [(5., 1.86), (6., 1.76), (7., 1.56), (7.7, 1.26), (8.15, .90), (8.42, .50), (8.6, .06), (9., .01)])
    kah = kurve(Z, [(5., 2.02), (6., 1.94), (7., 1.72), (7.7, 1.36), (8.15, .98), (8.42, .55), (8.6, .06), (9., .01)])
    kav = kurve(Z, [(5., 1.45), (6., 1.12), (7., 1.02), (7.7, 1.00), (8.15, .80), (8.42, .5), (8.6, .06), (9., .01)])
    falte = .19 * np.clip((8.5 - Z) / .9, 0, 1)
    m1 = oval(kap, kav, kah) - falte * l1 + .08
    m1 = np.maximum(m1, np.maximum(u1 - Z, Z - 8.62) * .8)
    d = _weich(leib, m2, .04)
    d = _weich(d, m1, .04)
    # Kopf
    kopf = _ell(Q, F, Z, (0, .42, 7.62), (1.02, .92, .92))
    for t, k in ((_ell(Q, F, Z, (0, 1.12, 7.30), (.80, .84, .54)), .22),  # Schnauze
                 (_kaps(Q, F, Z, (0, .92, 8.12), (0, 1.76, 7.72), .38, .32), .16),  # Nasenrücken
                 (_ell(Q, F, Z, (0, 1.92, 7.62), (.40, .20, .22)), .10),
                 (_ell(Q, F, Z, (.33, 1.60, 7.22), (.42, .48, .34)), .12),  # Lefzen
                 (_ell(Q, F, Z, (.70, .74, 7.10), (.38, .50, .50)), .16),  # Wangen
                 (_kaps(Q, F, Z, (.20, 1.16, 8.13), (.86, .66, 8.05), .17, .13), .10),  # Brauen
                 (_ell(Q, F, Z, (0, 1.00, 6.20), (.62, .74, .28), -12.), .14),  # Unterkiefer
                 (_kaps(Q, F, Z, (0, 1.22, 6.18), (0, .98, 5.45), .33, .16), .14)):  # Bart
        kopf = _weich(kopf, t, k)
    augh = _ell(Q, F, Z, (.50, 1.20, 7.80), (.24, .20, .15))
    kopf = np.maximum(kopf, -augh)
    kopf = np.minimum(kopf, _ell(Q, F, Z, (.50, 1.03, 7.80), (.18, .16, .15)))
    maul = _weich(_ell(Q, F, Z, (0, 1.35, 6.70), (.54, 1.0, .31), 6.), _ell(Q, F, Z, (0, .7, 6.72), (.45, .5, .30)), .1)
    d = _weich(d, kopf, .07)
    d = np.maximum(d, -maul)
    for x, f, z, l in ((.36, 1.76, 6.98, .28), (.16, 1.88, 7.02, .14), (.34, 1.48, 6.40, -.22)):  # Zähne
        d = np.minimum(d, _kaps(Q, F, Z, (x, f, z), (x, f, z - l), .075, .02))
    d = _weich(d, _ell(Q, F, Z, (1.02, .22, 8.12), (.24, .15, .30)), .08)  # Ohren
    # Flossen vor der Brust: gefächerte Blätter, nach vorn oben gebogen
    fa = _ell(Q, F, Z, (.36, 1.62, 4.35), (.22, .40, .95), 24.) - .05 * np.abs(np.sin(Z * 9. + F * 5.))
    d = _weich(d, fa, .06)
    # Schwanz: eingerollte Flosse an beiden Flanken, nach vorn gerippt
    w = np.arctan2(Z - 1.55, F - .62)
    rr = np.sqrt((F - .62) ** 2 + (Z - 1.55) ** 2)
    ringe = np.sqrt((rr - .62) ** 2 + (Q - 1.36) ** 2) - (.22 + .035 * np.abs(np.sin(w * 7)))
    d = _weich(d, ringe, .06)
    d = np.maximum(d, -_ell(Q, F, Z, (1.62, .62, 1.55), (.42, .34, .34)))
    vf = _ell(Q, F, Z, (0, 1.42, 1.35), (1.05, .46, 1.45)) - .07 * np.abs(np.sin(X * 7.5))
    return _weich(d, vf, .10)


def _welle(X, Y, Z):
    """Sockel aus Wellen: rundum rollende Kämme"""
    ph, r = np.arctan2(Y, X), np.sqrt(X * X + Y * Y)
    kamm = .5 + .5 * np.sin(ph * 7 + 1.6 * r)
    oben = -.55 + .62 * kamm + .35 * np.exp(-((r - 1.9) / .5) ** 2)
    rand = 2.55 + .30 * np.sin(ph * 7 + .6)
    return np.maximum((r - rand) * .8, np.maximum((Z - oben) * .7, -1.5 - Z)) - .02 * np.sin(r * 22 + ph * 7)


def _netz(feld, h, lo, hi):
    from mark_ruine import haut
    A = [np.arange(a, b + h, h, dtype=np.float32) for a, b in zip(lo, hi)]
    X, Y, Z = np.meshgrid(*A, indexing='ij')
    return haut(-feld(X, Y, Z), lo, h)


KASTEN = ((-2.4, -2.5, -.12), (2.4, 2.4, 8.9))
WKASTEN = ((-3.2, -3.2, -1.7), (3.2, 3.2, .8))


def _hell(m, _n=None):
    """Farbe der Welle: Kämme weiß, Täler blau"""
    return 'schaum' if m[2] - SOCKEL > .16 else 'welle'


def _sockel(N, st):
    n = (40, 24, 12)[st]
    N.dreh([(4.4, -10.), (4.4, .55), (4.65, .60), (4.65, .92), (4.2, .95), (3.4, 1.0), (0., 1.0)], 'stein', n=n, zu=False)
    # Strahl aus dem Maul, im Bogen ins Wasser
    m, k = (16, 9, 4)[st], (6, 5, 3)[st]
    for dx, breit, v in ((0., 1., 0.), (.10, .7, .10), (-.12, .6, -.14)) if st < 2 else ((0., 1.2, 0.),):
        P = []
        for i in range(m + 1):
            s = 11.8 * i / m
            P.append((dx * (1 + s * .35), -1.35 - s, SOCKEL + 6.72 + (.22 + v * .5) * s - .118 * s * s, (.075 + .024 * s) * breit))
        W = [math.atan2(b[2] - a[2], b[1] - a[1]) for a, b in zip(P, P[1:])]
        W = W[:1] + [(a + b) / 2 for a, b in zip([w % (2 * math.pi) for w in W], [w % (2 * math.pi) for w in W[1:]])] + W[-1:]
        R = [[(x + math.cos(2 * math.pi * e / k) * r, y - math.sin(w) * math.sin(2 * math.pi * e / k) * r, z + math.cos(w) * math.sin(2 * math.pi * e / k) * r) for e in range(k)] for (x, y, z, r), w in zip(P, W)]
        for A, B in zip(R, R[1:]):
            for e in range(k):
                j = (e + 1) % k
                N.flaeche([A[e], B[e], B[j], A[j]], 'strahl')


def merlion(lib, aus):
    M = MalA('merlion', lib, aus, name='Merlion', gross=1.2, atlas=(2048, 1024, 512))
    M.rund = True
    M.foto('figur', 'plastered_wall', 2.4, einfarbig=True, hell=.62, farbe=(1.02, 1., .95), rau=.9, schmutz=.30, var=.05, streifen=.25, patina=.05, kante=0., dichte=1.6, dreck=(.30, .28, .24))
    M.farbton('welle', (.055, .16, .36), rau=.45, schmutz=.2, var=.15, streifen=0., kante=0., dichte=.8)
    M.farbton('schaum', (.62, .66, .70), rau=.6, schmutz=.2, var=.08, streifen=0., kante=0., dichte=.8)
    M.foto('stein', 'asien_haustein', 3., einfarbig=True, hell=.26, farbe=(1.04, 1., .93), rau=.95, schmutz=.4, var=.12, streifen=.35, moos=.1, kante=0., dichte=.5)
    M.farbton('strahl', (.80, .86, .90), rau=.25, schmutz=0., var=.05, streifen=0., kante=0., dichte=.3, durch=.55)
    probe = getattr(M, 'probe', False)
    hebe = lambda P: P + np.array([0., 0., SOCKEL])
    if probe:
        for st in (0, 1, 2):
            N = M.netz('merlion%d' % st)
            for fe, ka, h, mat in ((_feld, KASTEN, (.06, .12, .3)[st], 'figur'), (_welle, WKASTEN, (.14, .25, .5)[st], None)):
                P, V = _netz(fe, h, *ka)
                P = hebe(P)
                for q in V:
                    f = [tuple(P[i]) for i in q]
                    N.flaeche(f, mat or _hell([sum(p[k] for p in f) / 4 for k in range(3)]))
            _sockel(N, st)
            M.stufe(st, N)
    else:
        from mark_ruine import objekt
        P, V = _netz(_feld, .034, *KASTEN)
        fein = objekt(hebe(P), V, 'figur')
        P, V = _netz(_feld, .13, *KASTEN)
        grob = objekt(hebe(P), V, 'figurgrob')
        P, V = _netz(_welle, .06, *WKASTEN)
        wfein = objekt(hebe(P), V, 'wellen')
        for st in (0, 1, 2):
            N = M.netz('merlion%d' % st)
            gesicht = (lambda p: (p[:, 2] > SOCKEL + 5.6) & (p[:, 1] < -.35), .34)
            N.aus(M.dezimiere(fein if st < 2 else grob, (17000, 5200, 1000)[st], 'figur%d' % st, wichtig=gesicht if st < 2 else None), 'figur')
            N.aus(M.dezimiere(wfein, (2600, 900, 160)[st], 'welle%d' % st), _hell)
            _sockel(N, st)
            rest = M.netz('rest%d' % st)
            _sockel(rest, st)
            M.stufe(st, N, quelle=[M.material(_kopie(fein), 'figur'), M.material(_kopie(wfein), _hell), M.objekt(rest, 'rest%d' % st)], kaefig=(.05, .10, .25)[st])
    w = welt(*ORT)
    M.fertig(*ORT, wikidata='Q1128037', name_lokal='Merlion', deckt=['merlion', 'merlion-park'], hoehe=3.3, eben=[STREIFEN['sg_kai']], sicht=2500, front=95., grund=[w(math.cos(math.pi * k / 6) * 5.2, math.sin(math.pi * k / 6) * 5.2) for k in range(12)])


def _kopie(ob):
    import bpy
    neu = ob.copy()
    neu.data = ob.data.copy()
    bpy.context.scene.collection.objects.link(neu)
    return neu


ALLE = {'merlion': merlion}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
