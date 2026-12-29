# Wahrzeichen Peking, Verbotene Stadt nördlich des Mittagstors: die dreistufige Marmorterrasse mit der Halle der Höchsten Harmonie, dahinter die Hallen der Mittleren und der Bewahrten Harmonie, das Tor der Göttlichen Stärke
# Umrisse aus der Karte (OSM), Höhen aus der Literatur (Terrasse 8,13 m, Taihedian 26,9 m). Achsen: Ursprung Mitte der Taihedian, y nach Norden, Meter. Bauteile in mark_teile_china.py
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import UNTEN, Gestellt, MalA, arbeite, feld, kanten, quaderz, rahmen, ring, saeule, treppe, welt  # noqa: E402
from mark_teile_china import achsen, chinadach, chinafarben, dougong, malbalken, marmorgelaender, sims, sumeru, torsockel, tuerfeld  # noqa: E402
from mark_china_tore import _saal, _zinnen  # noqa: E402

PALAST = (39.9158956, 116.3908139, 358.34)
STUFEN = (0., 3.2, 5.7, 8.13)
# Je Stufe von unten: halbe Breite und Süd- bis Nordkante von Vorplatz, Front, Mittelsteg und Nordteil. Unten etwas knapper als in der Karte (bis 3 m), dort läuft die Strecke am Fuß entlang
TERRASSE = (((41.6, -73.4), (63.4, -37.0), (35.2, 43.3), (63.4, 72.3), 153.4),
            ((38.0, -65.8), (58.6, -34.3), (28.0, 37.0), (58.4, 77.6), 146.3),
            ((32.7, -59.2), (53.5, -28.0), (22.0, 32.0), (53.5, 82.5), 141.0))
AX = -.8  # Achse der großen Freitreppen


def _ring(t):
    (a, y0), (b, y1), (c, y2), (d, y3), y4 = t
    r = [(a, y0), (a, y1), (b, y1), (b, y2), (c, y2), (c, y3), (d, y3), (d, y4)]
    return r + [(-x, y) for x, y in r[::-1]]


def _bruestung(N, a, b, z, st, luecken=(), speier=True, h=1.0):
    """Weißes Geländer von a nach b (außen rechts), mit Lücken an den Treppen [(x0, x1, y0, y1), ...]; darunter Wasserspeier als Drachenköpfe"""
    L = math.dist(a, b)
    ex, ey = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    st_ = [(0., L)]
    for x0, x1, y0, y1 in luecken:
        if abs(ex) > .5 and y0 <= a[1] <= y1:
            q = sorted(((x0 - a[0]) * ex, (x1 - a[0]) * ex))
        elif abs(ey) > .5 and x0 <= a[0] <= x1:
            q = sorted(((y0 - a[1]) * ey, (y1 - a[1]) * ey))
        else:
            continue
        st_ = [s for u, v in st_ for s in ((u, min(v, q[0])), (max(u, q[1]), v)) if s[1] - s[0] > .3]
    for u, v in st_:
        p, q = (a[0] + ex * u, a[1] + ey * u), (a[0] + ex * v, a[1] + ey * v)
        F, l = rahmen(p, q)
        if st == 2:
            quaderz(N, F, -l / 2, l / 2, -.06, .06, z, z + h * .8, 'marmor', 'u')
            continue
        quaderz(N, F, -l / 2, l / 2, -.07, .07, z, z + h * .52, 'marmor', 'ulr')
        quaderz(N, F, -l / 2, l / 2, -.07, .07, z + h * .70, z + h * .84, 'marmor', 'lr')
        n = max(1, round(l / (3.0, 6.0)[st]))
        for i in range(n + 1):
            m = -l / 2 + l * i / n
            quaderz(N, F, m - .13, m + .13, -.13, .13, z, z + h, 'marmor', 'uo')
            c = (F[0] - F[3] * m, F[1] + F[2] * m)
            N.dreh([(.13, z + h), (.15, z + h * 1.22), (0., z + h * 1.36)] if st == 0 else [(.14, z + h), (0., z + h * 1.36)], 'marmor', n=4, mitte=c, zu=False)
            if st == 0 and speier:
                quaderz(N, F, m - .10, m + .10, .1, .72, z - .42, z - .20, 'marmor', 'h')


def _lauf(N, F, w, tief, z0, z1, st, mitte=0.):
    """Freitreppe mit schrägem Geländer an beiden Seiten; mitte: halbe Breite der Reliefplatte in der Mitte (Drachenrampe)"""
    treppe(N, F, w, tief, z0, z1, st, mat='marmor', wange=.36, steig=.19)
    x, y, nx, ny = F
    P = lambda u, v, z: (x - ny * u + nx * v, y + nx * u + ny * v, z)
    if mitte:
        o = [P(-mitte, .02, z1 + .06), P(mitte, .02, z1 + .06), P(mitte, tief, z0 + .12), P(-mitte, tief, z0 + .12)]
        N.flaeche(o[::-1], 'relief')
        for s in (-1, 1):
            q = [P(s * mitte, 0., z1 + .06), P(s * mitte, tief, z0 + .12), P(s * mitte, tief, z0 - .1), P(s * mitte, 0., z1 - .1)]
            N.flaeche(q if s > 0 else q[::-1], 'marmor')
    if st == 2:
        return
    for s in (-1, 1):
        u0, u1 = s * (w + .10), s * (w + .24)
        lo, hi = min(u0, u1), max(u0, u1)
        q = lambda u, h0, h1: [P(u, 0., z1 + h0), P(u, tief, z0 + h0), P(u, tief, z0 + h1), P(u, 0., z1 + h1)]
        for h0, h1 in ((0., .52), (.70, .84)):
            N.flaeche(q(lo, h0, h1), 'marmor')
            N.flaeche(q(hi, h0, h1)[::-1], 'marmor')
            N.flaeche([P(lo, 0., z1 + h1), P(lo, tief, z0 + h1), P(hi, tief, z0 + h1), P(hi, 0., z1 + h1)], 'marmor')
        n = max(1, round(tief / (2.2, 4.4)[st]))
        for i in range(n + 1):
            v = tief * i / n
            z = z1 + (z0 - z1) * i / n
            c = P((u0 + u1) / 2, v, 0)
            quaderz(N, (c[0], c[1], nx, ny), -.13, .13, -.13, .13, z - .15, z + 1.0, 'marmor', 'uo')
            N.dreh([(.14, z + 1.0), (0., z + 1.36)], 'marmor', n=4, mitte=c[:2], zu=False)


def _terrasse(M, st):
    """Drei Stufen aus weißem Marmor in der Form eines liegenden H, mit Geländern, Speiern und den Treppen der Karte"""
    N = M.netz('palastterrasse%d' % st)
    z = STUFEN
    y0, y4 = [t[0][1] for t in TERRASSE], [t[4] for t in TERRASSE]
    lauf = [[], [], []]  # je Stufe: (Rahmen, halbe Breite, Tiefe, Platte)
    for k in range(3):
        for s, y, aus in ((-1, y0, 14.6), (1, y4, 14.6)):  # große Treppen in der Achse, Süd und Nord
            t = (abs(y[k] - (y[k - 1])) if k else aus)
            lauf[k].append(((AX, y[k], 0, s), 4.0, t + (1.6 if not k else 0.), 1.45))
            for q in (-1, 1):
                lauf[k].append(((AX + q * 6.9, y[k], 0, s), 2.1, t, 0.))
        for q in (-1, 1):
            c = [t[2][0] for t in TERRASSE]
            lauf[k].append(((q * c[k], 58.6, q, 0), 3.0, (c[k - 1] - c[k]) if k else 7.4, 0.))
            f = [t[1][0] for t in TERRASSE]
            for y in (-11.7, 122.):
                lauf[k].append(((q * (f[k] if y < 0 else TERRASSE[k][3][0]), y, q, 0), 1.2, (f[k - 1] - f[k] if y < 0 else TERRASSE[k - 1][3][0] - TERRASSE[k][3][0]) if k else 5.6, 0.))
    lauf[0].append(((-41.6, -39.4, -1, 0), 2.0, 9.6, 0.))  # Seitentreppe an der Südwestecke. Ihr Gegenstück im Osten fehlt: Dort läuft die Strecke
    for q in (-1, 1):
        lauf[2].append(((q * 32.7, -31.4, q, 0), 1.6, 4.6, 0.))
    for k, t in enumerate(TERRASSE):
        r = _ring(t)
        sumeru(N, r, z[k], z[k + 1] - z[k], st)
        if not k:
            sims(N, r, 0., [(.34, UNTEN), (.34, .02), (.30, .30)] if st < 2 else [(.2, UNTEN), (.2, .1)])
        (a, ya), (b, yb), (c, yc), (d, yd), ye = t
        e = .08 * (z[k + 1] - z[k])
        for x, u, v in ((a + e, ya - e, yb - e), (b + e, yb - e, yc + e), (c + e, yc + e, yd - e), (d + e, yd - e, ye + e)):
            N.flaeche([(-x, u, z[k + 1]), (x, u, z[k + 1]), (x, v, z[k + 1]), (-x, v, z[k + 1])], 'pflaster')
        lk = []
        for (x, y, nx, ny), w, tief, _ in lauf[k]:
            w += .1
            lk.append((x - w, x + w, y - .6, y + .6) if ny else (x - .6, x + .6, y - w, y + w))
        r1 = _ring(tuple((p[0] - .1, p[1] + (.1 if i < 2 else -.1 if i == 2 else .1)) if isinstance(p, tuple) else p - .1 for i, p in enumerate(t)))
        for a_, b_ in kanten(r1):
            _bruestung(N, a_, b_, z[k + 1], st, lk)
        for F, w, tief, m in lauf[k]:
            G = (F[0] + F[2] * e, F[1] + F[3] * e, F[2], F[3])
            _lauf(N, G, w, tief - e, z[k], z[k + 1], st, m if st < 2 else 0.)
    if st == 0:  # Räuchergefäße und Wasserkessel aus Bronze auf dem Vorplatz
        for x in (-26., -17., 14., 23.):
            for y in (-54.,):
                N.dreh([(.42, z[3]), (.40, z[3] + .18), (.24, z[3] + .30), (.26, z[3] + .5), (.62, z[3] + .8), (.66, z[3] + 1.2), (.74, z[3] + 1.25), (.74, z[3] + 1.35), (.4, z[3] + 1.7), (.12, z[3] + 1.95), (0., z[3] + 2.1)], 'bronze', n=10, mitte=(x, y), zu=False)
    return N


def _sockel(N, X, Y, z, h, st, tw=(0.,), w=2.2):
    """Niedriger Marmorsockel einer Halle mit kurzen Treppen vorn und hinten"""
    sumeru(N, ring(X, Y), z, h, st)
    N.flaeche([(-X - .08 * h, -Y - .08 * h, z + h), (X + .08 * h, -Y - .08 * h, z + h), (X + .08 * h, Y + .08 * h, z + h), (-X - .08 * h, Y + .08 * h, z + h)], 'pflaster')
    for s in (-1, 1):
        for x in tw:
            treppe(N, (x, s * (Y + .1), 0, s), w, h * 1.9, z, z + h, st, mat='marmor', wange=.3, steig=.17)


def _tafel(N, y, z, st):
    """Blaue Namenstafel im goldenen Rahmen unter der oberen Traufe, ohne Schrift"""
    if st < 2:
        quaderz(N, (0., y, 0., -1.), -.80, .80, -.1, .06, z, z + 2.0, 'gold', '')
        quaderz(N, (0., y, 0., -1.), -.58, .58, .0, .09, z + .22, z + 1.78, 'blau', 'h')


def _taihedian(M, st):
    """Halle der Höchsten Harmonie: elf Joche, vorn offener Säulengang, doppelte Traufe, Walmdach"""
    N = M.netz('taihedian%d' % st)
    z = STUFEN[3]
    _sockel(N, 33.3, 19.8, z, .95, st, (-13.9, 0., 13.9))
    _saal(N, st, [3.61] + [5.56] * 4 + [8.44] + [5.56] * 4 + [3.61], 16.67, 3.61, z + .95, 6.0, .53, balken=1.6, dh=1.15, aus=1.35, ueber=2.95, unten=(3.61, 2.75), art='walm', kopf=3.3,
          oben=dict(x=26.4, y=13.0, h=1.7, hoch=9.9, ueber=3.1, balken=1.05, dach=dict(firstl=15.2)), vorn=['mauer', 'fenster', 'tuer', 'tuer', 'tuer', 'tuer'], hinten=['mauer', 'mauer', 'mauer', 'tuer', 'tuer', 'tuer'], first=dict(hb=.62, hh=1.15, gb=.42, gh=.48, tier=.52))
    _tafel(N, -14.0, z + 11.95, st)
    return N


def _zelthalle(N, st, fx, z, hs, r, hoch):
    """Quadratische Halle mit Umgang und Zeltdach, einfache Traufe, goldener Knauf"""
    xs = achsen(fx)
    X, zb, zd = xs[-1], z + hs, z + hs + 1.15
    xi = xs[-2]
    G = [Gestellt(N, 0., 0., 90. * k) for k in range(4)]
    for k, Q in enumerate(G):
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            malbalken(Q, (a, -X), (b, -X), zb, 1.15, st, i % 2, vor=r * .75, d=r * 1.5)
            if st < 2:
                saeule(Q, a, -X, z, zd, r, st, fuss=None, stein='marmor', n=(12, 5)[st])
            if 0 < i < len(xs) - 2:
                tuerfeld(Q, (a, -xi), (b, -xi), z, zd, st, 'tuer' if i == (len(xs) - 2) / 2 else 'fenster')
                if st < 2:
                    saeule(Q, a, -xi, z, zd, r * .9, st, fuss=None, kissen=False, n=(10, 4)[st])
    N.flaeche([(-X, X, zd - .06), (X, X, zd - .06), (X, -X, zd - .06), (-X, -X, zd - .06)], 'gruen')
    dougong(N, X + .1, X + .1, zd, .95, 1.05, st, .75, False)
    zt = zd + .52
    chinadach(N, st, X + 2.6, X + 2.6, zt, hoch, 'zelt', ue=2.6, hohl=.40, auf=.85, lauf=5.5, weit=.4, dick=.16, kopf=0, maru=st == 0, first=dict(gb=.38, gh=.42, hb=.4, hh=.7, tier=.42))
    k = zt + hoch
    N.dreh([(.95, k - .3), (.80, k + .35), (.42, k + .7), (.55, k + 1.0), (1.0, k + 1.6), (.88, k + 2.3), (.32, k + 2.75), (0., k + 3.0)] if st == 0 else [(.8, k - .3), (.5, k + .7), (1., k + 1.7), (0., k + 3.0)], 'gold', n=(16, 8, 5)[st])


def _hallen(M, st):
    """Halle der Mittleren Harmonie (Zeltdach) und Halle der Bewahrten Harmonie (neun Joche, doppelte Traufe, Fußwalm) auf derselben Terrasse"""
    N = M.netz('palasthallen%d' % st)
    z = STUFEN[3]
    G = Gestellt(N, 0., 64.4)
    _sockel(G, 13.1, 13.0, z, .8, st)
    _zelthalle(G, st, [3.3, 4.9, 6.4, 4.9, 3.3], z + .8, 4.7, .36, 7.6)
    G = Gestellt(N, 0., 123.2)
    _sockel(G, 26.2, 13.6, z, .8, st, (-10.5, 0., 10.5))
    _saal(G, st, [4.0, 5.05, 5.05, 5.05, 7.3, 5.05, 5.05, 5.05, 4.0], 11.2, 3.4, z + .8, 4.75, .42, balken=1.35, dh=1.0, aus=1.2, ueber=2.6, unten=(3.0, 2.3), art='irimoya', kopf=2.6, dg=4.3,
          oben=dict(x=19.4, y=8.2, h=1.4, hoch=6.9, ueber=2.7, balken=.9), vorn=['mauer', 'fenster', 'tuer', 'tuer', 'tuer'], hinten=['mauer', 'mauer', 'mauer', 'tuer', 'tuer'], maru=st == 0)
    _tafel(G, -9.15, z + 9.8, st)
    return N


def _farben(M, **kw):
    chinafarben(M, **{**dict(reihe=.38, marmor=(.74, .70, .63)), **kw})
    M.foto('pflaster', 'asien_mauer', 3.4, einfarbig=True, hell=.25, farbe=(1.03, 1., .95), schmutz=.4, var=.12, streifen=0, moos=0, kante=0, nk=.6, dichte=.3)
    M.foto('relief', 'asien_putz', 1.1, einfarbig=True, hell=.42, farbe=(1.02, 1., .93), schmutz=.5, var=.14, streifen=.1, moos=0, kante=.01, nk=1., dichte=.5)
    M.farbton('bronze', (.050, .052, .045), rau=.45, schmutz=.3, var=.15, streifen=.1, kante=.004, dichte=.8)


def _palastbau(id_, name, lokal, bau, lib, aus, grund, kaefig=(.12, .5, 1.2), atlas=(2048, 1024, 512), sicht=2500, qid=None, mitte=PALAST, deckt=(), **kw):
    M = MalA(id_, lib, aus, name=name, gross=3., atlas=atlas)
    _farben(M)
    for st in (0, 1, 2):
        M.stufe(st, bau(M, st), kaefig=kaefig[st])
    w = welt(*mitte)
    M.fertig(*mitte, wikidata=qid, name_lokal=lokal, deckt=list(deckt), sicht=sicht, grund=[w(x, y) for x, y in grund], **kw)


def terrasse(lib, aus):
    g = _ring(((44., -88.), (66., -39.4), (43., 45.), (66., 70.), 169.))
    _palastbau('palastterrasse', 'Marmorterrasse der drei großen Hallen', '三大殿 台基', _terrasse, lib, aus, g)


def taihedian(lib, aus):
    _palastbau('hall-of-supreme-harmony', 'Halle der Höchsten Harmonie', '太和殿', _taihedian, lib, aus, ring(34., 21.), qid='Q1049951', sicht=4000)


def hallen(lib, aus):
    _palastbau('palasthallen', 'Hallen der Mittleren und der Bewahrten Harmonie', '中和殿 保和殿', _hallen, lib, aus, [(-27., 50.), (27., 50.), (27., 138.), (-27., 138.)], sicht=3000)


# ---------- Tor der Göttlichen Stärke (Nordtor) ----------
SHENWUMEN = (39.9209210, 116.3905740, 358.34)


def _shenwumen(M, st):
    """Nordtor: rote Mauer mit drei Durchgängen, darauf Halle mit doppelter Traufe und Walmdach, 31 m hoch; seitlich schließt die Palastmauer an"""
    N = M.netz('shenwumen%d' % st)
    H = 10.
    torsockel(N, st, 25.6, 12.4, H, .9, [(-10.4, 1.9, 4.9), (0., 2.3, 5.6), (10.4, 1.9, 4.9)], fuss=1.3)
    for s in (-1, 1):  # Stück der Palastmauer aus grauem Ziegel
        x0, x1 = sorted((s * 25.4, s * 57.))
        for v, q in ((-1, -5.2), (1, 3.4)):
            p = [(x0, q - .5 * -v * -1, UNTEN), (x1, q - .5 * -v * -1, UNTEN), (x1, q, H - .4), (x0, q, H - .4)]
            N.flaeche(p if v < 0 else p[::-1], 'grau')
        N.flaeche([(x0, -5.2, H - .4), (x1, -5.2, H - .4), (x1, 3.4, H - .4), (x0, 3.4, H - .4)], 'pflaster')
        e = s * 57.02
        p = [(e, -s * 5.2 if s > 0 else 3.4, UNTEN), (e, 3.4 if s > 0 else -5.2, UNTEN), (e, 3.4 if s > 0 else -5.2, H - .4), (e, -5.2 if s > 0 else 3.4, H - .4)]
        N.flaeche(p, 'grau')
        q0, q1 = max(x0, -56.95), min(x1, 56.95)
        _zinnen(N, (q1, 3.3), (q0, 3.3), H - .4, st)
        _zinnen(N, (q0, -5.1), (q1, -5.1), H - .4, st)
    for a, b in kanten(ring(25.4, 12.2)):
        _zinnen(N, a, b, H, st)
    N.quader(-22.4, -9.6, H, 22.4, 9.6, H + .7, 'marmor', ohne='u') if st < 2 else None
    _saal(N, st, [3.2, 5.1, 5.1, 5.1, 6.9, 5.1, 5.1, 5.1, 3.2], 8.4, 2.9, H + .7, 3.9, .37, balken=1.2, dh=.95, aus=1.1, ueber=2.4, unten=(2.9, 2.2), art='walm', kopf=2.4,
          oben=dict(x=18.75, y=5.5, h=1.2, hoch=6.1, ueber=2.5, balken=.85, dach=dict(firstl=13.6)), vorn=['mauer', 'fenster', 'fenster', 'tuer', 'tuer'], hinten=['mauer', 'fenster', 'fenster', 'tuer', 'tuer'], maru=st == 0)
    _tafel(Gestellt(N, 0., 0., 180.), -6.45, H + 8.55, st)
    return N


def shenwumen(lib, aus):
    M = MalA('gate-of-divine-prowess', lib, aus, name='Tor der Göttlichen Stärke', gross=3., atlas=(2048, 1024, 512))
    _farben(M, mauer=(.40, .072, .050))
    M.foto('grau', 'asien_mauer', 3., einfarbig=True, hell=.22, farbe=(1.03, 1., .96), rau=.95, schmutz=.4, var=.12, streifen=.3, patina=0, kante=.01, dichte=.4)
    for st in (0, 1, 2):
        M.stufe(st, _shenwumen(M, st), kaefig=(.1, .4, 1.)[st])
    w = welt(*SHENWUMEN)
    M.fertig(*SHENWUMEN, name_lokal='神武门', deckt=[], sicht=3000, enge=[{'a': [0, -14.], 'b': [0, 14.], 'frei': 2., 'hoch': 4.4}], grund=[w(x, y) for x, y in ((-57.5, -6.4), (-26.8, -6.4), (-26.8, -13.6), (26.8, -13.6), (26.8, -6.4), (57.5, -6.4), (57.5, 4.6), (26.8, 4.6), (26.8, 13.6), (-26.8, 13.6), (-26.8, 4.6), (-57.5, 4.6))])


if __name__ == '__main__':
    arbeite(globals(), argumente())
