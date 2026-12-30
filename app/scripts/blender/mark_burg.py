# Prag: Prager Burg um den Veitsdom. Neuer Palast mit drei Höfen, Matthiastor, Mitteltrakt, langem Südflügel; Alter Königspalast mit Ludwigsflügel, Allerheiligen, Damenstift, Georgsbasilika mit den zwei weißen Türmen, Lobkowitz.
# Mittellinien und Breiten der Trakte aus der Karte (Umriss r3367557), Ansichten nach S/mark/europa/ref/prag/lesser.jpg und petrin.jpg. Achsen: +x Osten, +y Norden, Nullpunkt 50.0906, 14.4005; z = 0 dritter Hof (259 m).
# Die Strecke läuft durch das Gittertor, das Matthiastor und den Durchgang des Mitteltrakts.
# Aufruf: blender -b --factory-startup -P mark_burg.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, stoffe_gotik, weltpunkt  # noqa: E402
from mark_dresden import stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402
from mark_budapest import licht  # noqa: E402

F = -16.


def seite(pfad, d, zu=False):
    """Parallele zum Streckenzug im Abstand d (positiv: rechts der Laufrichtung), an den Ecken auf Gehrung"""
    n = len(pfad)
    r = []
    for i, p in enumerate(pfad):
        k = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if zu or (a >= 0 and b < n):
                a, b = pfad[a % n], pfad[b % n]
                l = math.dist(a, b)
                k.append(((b[1] - a[1]) / l, -(b[0] - a[0]) / l))
        q = (sum(x[0] for x in k) / len(k), sum(x[1] for x in k) / len(k))
        s = d / (q[0] ** 2 + q[1] ** 2)
        r.append((p[0] + q[0] * s, p[1] + q[1] * s))
    return r


def reihen(zt, art):
    """Fensterreihen von oben: (Unterkante, Breite, Höhe)"""
    if art == 'palast':
        return ((zt - 3.1, 1.25, 1.45), (zt - 6.9, 1.35, 2.3), (zt - 11.0, 1.35, 2.5), (zt - 15.0, 1.35, 2.2), (zt - 18.6, 1.2, 1.4))
    if art == 'stift':
        return ((zt - 3.4, 1.2, 1.9), (zt - 7.2, 1.2, 2.2), (zt - 11.2, 1.2, 2.2))
    if art == 'saal':
        return ((zt - 8.4, 2.6, 5.4),)
    return ((zt - 3.4, 1.7, 2.3), (zt - 8.6, 1.7, 2.8), (zt - 13.4, 1.4, 1.8))


def schauseite(B, a, b, zt, mat, art, tor=None, joch=4.2, boden=-3.):
    """Eine Wand mit Fensterachsen, Lisenen und Traufgesims. tor: (u, Breite, Kämpfer) offener Durchgang"""
    st, P, l = B.st, B.lage(a, b), math.dist(a, b)
    B.N.wand(a, b, F, zt, mat, [dict(u=tor[0], z=F + .5, b=tor[1], h=tor[2] - F - .5, bogen='rund', fuell=None, tief=.05, fein=5)] if tor else ())
    if st == 2 or l < 5:
        return
    n = max(1, int((l - 1.) / joch))
    f = l / n
    for z, w, h in reihen(zt, art):
        if z < boden:
            continue
        for i in range(n):
            u = f * (i + .5)
            if tor and abs(u - tor[0]) < tor[1] / 2 + 1. and z < tor[2] + tor[1] / 2 + .4:
                continue
            q = lambda d, z0, z1, v, m: B.q([P(u - d, z0, v), P(u + d, z0, v), P(u + d, z1, v), P(u - d, z1, v)], m)
            if st == 0:
                q(w / 2 + .20, z - .22, z + h + .22, .04, 'stein')
            q(w / 2, z, z + h, .08, 'fensterg')
            if st == 0:                                           # helles Fensterkreuz
                q(.06, z, z + h, .11, 'stab')
                B.q([P(u - w / 2, z + h * .62, .11), P(u + w / 2, z + h * .62, .11), P(u + w / 2, z + h * .62 + .11, .11), P(u - w / 2, z + h * .62 + .11, .11)], 'stab')
    if art == 'palast' and st == 0:
        for i in range(n + 1):
            u = min(max(f * i, .5), l - .5)
            if tor and abs(u - tor[0]) < tor[1] / 2 + .8:
                continue
            klotz(B, P, u - .45, u + .45, max(zt - 15.6, boden), zt - 3.9, 0, .16, 'stein', 'ho')
        klotz(B, P, 0, l, zt - 3.95, zt - 3.55, 0, .28, 'stein', 'hs')
        klotz(B, P, 0, l, zt - 16., zt - 15.6, 0, .28, 'stein', 'hs')
    klotz(B, P, -.3, l + .3, zt - .55, zt, 0, .5, 'stein', 'h')


def trakt(B, pfad, b, zt, hf, mat='putz', dach='schiefer', art='palast', gauben=0, zu=False, tore=(), enden=(True, True), kamine=0, joch=4.2, boden=-3., walm=.55):
    """Gebäudetrakt entlang einer Mittellinie: Wände, Walmdach, Gauben, Kamine. tore: [(Abschnitt, Anteil, Breite, Kämpfer)] Durchgänge quer hindurch"""
    st, n = B.st, len(pfad)
    r, l = seite(pfad, b / 2, zu), seite(pfad, -b / 2, zu)
    ro, lo = seite(pfad, b / 2 + .5, zu), seite(pfad, -b / 2 - .5, zu)
    first = [(*p, zt + hf) for p in pfad]
    if not zu:
        for i, j in ((0, 1), (n - 1, n - 2)):
            a, c = pfad[i], pfad[j]
            d = b * walm / math.dist(a, c)
            first[i] = (a[0] + (c[0] - a[0]) * d, a[1] + (c[1] - a[1]) * d, zt + hf)
    for i in range(n if zu else n - 1):
        j = (i + 1) % n
        t = [x for x in tore if x[0] == i]
        tr = tl = None
        if t:
            _, s, w, k = t[0]
            m = (pfad[i][0] + (pfad[j][0] - pfad[i][0]) * s, pfad[i][1] + (pfad[j][1] - pfad[i][1]) * s)
            e = ((pfad[j][0] - pfad[i][0]) / math.dist(pfad[i], pfad[j]), (pfad[j][1] - pfad[i][1]) / math.dist(pfad[i], pfad[j]))
            u = lambda q: (m[0] - q[0]) * e[0] + (m[1] - q[1]) * e[1]
            tr, tl = (u(r[i]), w, k), (math.dist(l[j], l[i]) - u(l[i]), w, k)
            h, x = b / 2, w / 2                                   # Durchgang: Tonne
            bo = [(-x, F)] + [(-x * math.cos(math.pi * q / 8), k + x * math.sin(math.pi * q / 8)) for q in range(9)] + [(x, F)]
            G = lambda y, z, v: (m[0] + e[0] * y + e[1] * v, m[1] + e[1] * y - e[0] * v, z)
            for (ya, za), (yb, zb) in zip(bo, bo[1:]):
                B.q([G(ya, za, h), G(ya, za, -h), G(yb, zb, -h), G(yb, zb, h)], 'stein')
        schauseite(B, r[i], r[j], zt, mat, art, tr, joch, boden)
        schauseite(B, l[j], l[i], zt, mat, art, tl, joch, boden)
        B.N.schraeg([(*ro[i], zt), (*ro[j], zt), first[j], first[i]], dach)
        B.N.schraeg([(*lo[j], zt), (*lo[i], zt), first[i], first[j]], dach)
        L = math.dist(pfad[i], pfad[j])
        for s, o in ((1, ro), (-1, lo)) if st == 0 else ():
            for k in range(int(L / gauben) if gauben else 0):
                t_ = (k + .5) / int(L / gauben)
                e = ((pfad[j][0] - pfad[i][0]) / L, (pfad[j][1] - pfad[i][1]) / L)
                m = (o[i][0] + (o[j][0] - o[i][0]) * t_, o[i][1] + (o[j][1] - o[i][1]) * t_)
                nn = (-e[1] * s, e[0] * s)                        # nach innen
                y = .30
                c = (m[0] + nn[0] * b * .5 * y, m[1] + nn[1] * b * .5 * y)
                z = zt + hf * y
                g = lambda uu, zz, v: (c[0] + e[0] * uu * s - nn[0] * v, c[1] + e[1] * uu * s - nn[1] * v, zz)
                B.q([g(-.6, z - .1, .1), g(.6, z - .1, .1), g(.6, z + .7, .1), g(-.6, z + .7, .1)], 'dunkel')
                t1 = 1.3 / (hf / (b * .5))
                B.q([g(-.8, z + .7, .35), g(.8, z + .7, .35), g(.8, z + 1.3, -t1), g(-.8, z + 1.3, -t1)], dach)
        for k in range(kamine if st < 2 else 0):
            t_ = (k + .5) / kamine
            x, y = pfad[i][0] + (pfad[j][0] - pfad[i][0]) * t_, pfad[i][1] + (pfad[j][1] - pfad[i][1]) * t_
            d = 1.9 if k % 2 else -1.9
            e = ((pfad[j][0] - pfad[i][0]) / L, (pfad[j][1] - pfad[i][1]) / L)
            B.N.quader(x - e[1] * d - .7, y + e[0] * d - .45, zt + hf - 2.2, x - e[1] * d + .7, y + e[0] * d + .45, zt + hf + 1.0, 'putz', ohne='u', dreh=math.degrees(math.atan2(e[1], e[0])))
    if not zu:
        for i, a, c, ao, co in ((0, l[0], r[0], lo[0], ro[0]), (n - 1, r[-1], l[-1], ro[-1], lo[-1])):
            if enden[0 if i == 0 else 1]:
                schauseite(B, a, c, zt, mat, art, None, joch, boden)
                B.N.schraeg([(*ao, zt), (*co, zt), first[i]], dach)


def plus(*p):
    """Kartenpunkte im Achsenkreuz des Plans (Nullpunkt 14.4010) auf den Nullpunkt des Modells"""
    return [(x + 35.7, y) for x, y in p]


def riese(B, m, z, hoch, e, seite):
    """Kämpfender Riese nach Ignác Platzer (1770): der Stehende holt mit der Keule aus, der Unterlegene liegt vor seinen Füßen. Grundformen: Abgüsse KAS2100 (Zeus vom Kap Artemision) und KAS472 (Michelangelo, Adonis), CC0,
    Arme neu gestellt. e: Richtung des Gitters, seite: -1 links, 1 rechts vom Tor (von außen gesehen)"""
    import numpy as np
    from mark_bau import punkte_von
    N, M, st = B.N, B.M, B.st
    if st == 2:
        N.quader(m[0] - .7, m[1] - .7, z, m[0] + .7, m[1] + .7, z + hoch * .8, 'figur', ohne='u')
        return
    nx, ny = e[1], -e[0]                                          # nach außen, zum Platz
    def stelle(co, ecken, s, mitte, dreh, spiegel, dz):
        c, w = math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
        x, y, h = (co[:, 0] - mitte[0]) * s * spiegel, (co[:, 1] - mitte[1]) * s, co[:, 2] * s
        u, v = x * c - y * w, x * w + y * c                       # u entlang des Gitters (von außen gesehen nach rechts), v nach innen
        ab = len(N.v)
        N.v.extend(map(tuple, np.stack([m[0] + e[0] * u - nx * v, m[1] + e[1] * u - ny * v, z + dz + h], 1).tolist()))
        N.f.extend((q, 'figur', None, -1, False, None) for q in (ab + (ecken if spiegel > 0 else ecken[:, ::-1])).tolist())
    if getattr(M, 'probe', False):
        N.quader(m[0] - .7, m[1] - .7, z, m[0] + .7, m[1] + .7, z + hoch, 'figur', ohne='u')
        return
    co, ecken = punkte_von(M, 'kas2100', (2400, 420)[st])
    co = np.array(co, float)
    for x0, z0, grad, wo in ((46., 97., 52., co[:, 0] < 46.), (78., 97., -62., co[:, 0] > 78.)):  # rechter Arm hoch über den Kopf, linker hinab
        t = np.clip(np.abs(co[:, 0] - x0) / 9., 0, 1) * wo * (co[:, 2] > 75.)
        w = np.radians(grad) * t * (-1 if x0 < 60 else 1)
        dx, dz = co[:, 0] - x0, co[:, 2] - z0
        co[:, 0], co[:, 2] = x0 + dx * np.cos(w) - dz * np.sin(w), z0 + dx * np.sin(w) + dz * np.cos(w)
    s = hoch / 121.7
    hand = co[np.argmax(co[:, 2])].copy()
    co[:, 0] += (co[:, 2] - 40.) * .10                            # nach vorn über den Gegner gebeugt
    hand[0] += (hand[2] - 40.) * .10
    stelle(co, ecken, s, (62., 15.), 28. * seite, seite, .55)
    c, w = math.cos(math.radians(28. * seite)), math.sin(math.radians(28. * seite))
    x, y = (hand[0] - 62.) * s * seite, (hand[1] - 15.) * s
    u, v, h = x * c - y * w, x * w + y * c, z + .55 + hand[2] * s
    Q = lambda q, a, b: (m[0] + e[0] * (u + q) - nx * (v + a), m[1] + e[1] * (u + q) - ny * (v + a), h + b)
    n = 6 if st == 0 else 4                                       # Keule, grün angelaufenes Kupfer
    r0, r1 = .10, .23
    k = [[Q(-seite * .30 + r0 * math.cos(t) * .3, r0 * math.sin(t), -.18 + r0 * math.cos(t)) for t in (2 * math.pi * i / n for i in range(n))], [Q(seite * 1.35 + r1 * math.cos(t) * .3, r1 * math.sin(t), .62 + r1 * math.cos(t)) for t in (2 * math.pi * i / n for i in range(n))]]
    for i in range(n):
        f = [k[0][i], k[0][(i + 1) % n], k[1][(i + 1) % n], k[1][i]]
        N.flaeche(f if seite < 0 else f[::-1], 'patina')
    N.flaeche(k[1] if seite < 0 else k[1][::-1], 'patina')
    N.flaeche(k[0][::-1] if seite < 0 else k[0], 'patina')
    co, ecken = punkte_von(M, 'kas472', (1500, 300)[st])
    stelle(np.array(co, float), ecken, 2.7 / 130., (65., 25.), 0., -seite, 0.)


def schilderhaus(B, H, g):
    """Häuschen der Burgwache nach Foto: 1,1 m breit, blau-weiße Schrägstreifen (als Kachel, damit sie auch auf der kleinsten Stufe scharf bleiben), Bogenöffnung, graues Satteldach. H(quer, Höhe, nach außen)"""
    T = lambda pts, s=1: B.q([H(x, g + z, .55) for x, z in pts], 'streifen', [(s * x, z) for x, z in pts])
    for s in (-1, 1):
        f = lambda pts: T([(s * x, z) for x, z in (pts if s > 0 else pts[::-1])], s)
        f([(.33, -.3), (.55, -.3), (.55, 2.15), (.33, 2.15)])
        f([(.20, 1.98), (.33, 1.75), (.33, 2.15)])
        f([(0, 2.06), (.20, 1.98), (.33, 2.15), (0, 2.15)])
        f([(0, 2.15), (.55, 2.15), (0, 2.75)])
        q = [H(s * .55, g - .3, .55), H(s * .55, g - .3, -.55), H(s * .55, g + 2.15, -.55), H(s * .55, g + 2.15, .55)]
        uv = [(.55, -.3), (1.65, -.3), (1.65, 2.15), (.55, 2.15)]
        B.q(q if s > 0 else q[::-1], 'streifen', uv if s > 0 else uv[::-1])
        q = [H(s * .33, g - .1, .1), H(s * .33, g - .1, .55), H(s * .33, g + 1.8, .55), H(s * .33, g + 1.8, .1)]
        B.q(q if s > 0 else q[::-1], 'dunkel')
        q = [H(s * .72, g + 2.02, .72), H(s * .72, g + 2.02, -.6), H(0, g + 2.84, -.6), H(0, g + 2.84, .72)]
        B.q(q if s > 0 else q[::-1], 'schiefer')
        q = [H(s * .72, g + 1.94, .73), H(s * .72, g + 2.03, .73), H(0, g + 2.85, .73), H(0, g + 2.74, .73)]
        B.q(q if s > 0 else q[::-1], 'schild')
    B.q([H(-.33, g - .1, .1), H(.33, g - .1, .1), H(.33, g + 2.1, .1), H(-.33, g + 2.1, .1)], 'dunkel')


def ehrenhof(B):
    """Schmiedegitter des Ehrenhofs zum Hradschin-Platz: Sandsteinpfeiler mit Vasen, schwarze Stäbe mit goldenen Spitzen, am Tor zwei Sockel mit den Kämpfenden Riesen und der vergoldete Rankenbogen darüber"""
    N, st = B.N, B.st
    a, b = (-160., -88.), (-137.5, -124.)
    L = math.dist(a, b)
    P, t = B.lage(a, b), L * .40
    e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    G = lambda u: 5.7 - 1.9 * max(0., u - t) / (L - t)             # Boden der Welt entlang des Gitters
    for s in (-1, 1):                                             # Torpfeiler, innen 6,4 m frei
        u = t + s * 4.45
        g = G(u)
        klotz(B, P, u - 1.4, u + 1.4, 0., g + .75, -1.4, 1.4, 'torstein', 'u')
        klotz(B, P, u - 1.22, u + 1.22, g + .75, g + 4.0, -1.22, 1.22, 'torstein', 'uo')
        if st < 2:
            for z0, z1, w in ((g + .75, g + .95, 1.32), (g + 4.0, g + 4.2, 1.36), (g + 4.2, g + 4.5, 1.58)):
                klotz(B, P, u - w, u + w, z0, z1, -w, w, 'torstein')
            for v in ((1.22, 1.28),):
                klotz(B, P, u - .85, u + .85, g + 1.3, g + 3.6, *v, 'torstein', 'h')
        klotz(B, P, u - 1.2, u + 1.2, g + 4.5, g + 4.85, -1.1, 1.1, 'figur', 'u')
        riese(B, P(u, 0, 0), g + 4.85, 3.5, e, s)
        if st < 2:                                                # Schilderhaus davor, blau und weiß gestreift, mit rotem Rand
            schilderhaus(B, lambda q, z, v: P(u + q, z, v + 2.1), g)
    pf = [.6, 5.9, t - 6.6, t + 6.6, t + 11.6, t + 16.6, L - 1.1]
    for u in pf:
        g, w = G(u), .62
        klotz(B, P, u - w, u + w, 0., g + 3.5, -w, w, 'torstein', 'uo')
        klotz(B, P, u - w - .16, u + w + .16, g + 3.5, g + 3.85, -w - .16, w + .16, 'torstein', 'u' if st == 2 else '')
        x, y, _ = P(u, 0, 0)
        N.dreh([(.42, g + 3.85), (.2, g + 4.1), (.55, g + 4.6), (.6, g + 5.), (.28, g + 5.25), (.4, g + 5.5), (0, g + 5.95)] if st == 0 else [(.42, g + 3.85), (.58, g + 4.9), (0, g + 5.9)], 'figur', n=(9, 5, 3)[st], mitte=(x, y), zu=False)
    for u0, u1 in ((1.2, 5.3), (6.5, t - 7.2), (t - 6.0, t - 5.65), (t + 5.65, t + 6.0), (t + 7.2, t + 11.), (t + 12.2, t + 16.), (t + 17.2, L - 1.7)):
        if u1 - u0 < .3:
            continue
        g0, g1 = G(u0), G(u1)
        klotz(B, P, u0, u1, 0., max(g0, g1) + .55, -.28, .28, 'torstein', 'us')
        s0, l = max(g0, g1) + .55, u1 - u0
        zo = s0 + 2.75
        B.q([P(u0, s0, 0), P(u1, s0, 0), P(u1, zo, 0), P(u0, zo, 0)], 'eisen', [(0, 0), (l, 0), (l, 1), (0, 1)])
        B.q([P(u0, zo - .02, 0), P(u1, zo - .02, 0), P(u1, zo + .32, 0), P(u0, zo + .32, 0)], 'spitzen', [(0, 0), (l, 0), (l, 1), (0, 1)])
        if st == 0:                                               # Mittelgurt mit Ringen
            B.q([P(u0, s0 + 1.75, .03), P(u1, s0 + 1.75, .03), P(u1, s0 + 2.2, .03), P(u0, s0 + 2.2, .03)], 'ranken', [(0, 0), (l / .45, 0), (l / .45, 1), (0, 1)])
    # Rankenbogen über dem Tor: zwei Bögen, dazwischen durchbrochenes Rankenwerk, in der Mitte die Krone
    g, n, h = G(t), (16, 10, 6)[st], 3.05
    unten = lambda x: g + 3.75 + 1.25 * math.cos(x / h * math.pi / 2)
    oben = lambda x: unten(x) + .45 + 1.05 * math.cos(x / h * math.pi / 2) ** 2
    lauf = 0.
    for i in range(n):
        x0, x1 = -h + 2 * h * i / n, -h + 2 * h * (i + 1) / n
        d = math.hypot(x1 - x0, unten(x1) - unten(x0)) / .8
        B.q([P(t + x0, unten(x0), 0), P(t + x1, unten(x1), 0), P(t + x1, oben(x1), 0), P(t + x0, oben(x0), 0)], 'ranken', [(lauf, 0), (lauf + d, 0), (lauf + d, 1), (lauf, 1)])
        lauf += d
        if st < 2:
            for f, mat in ((unten, 'schwarz'), (oben, 'gold')):
                klotz(B, lambda q, z, v: P(t + (x0 if q == 0 else x1), f(x0 if q == 0 else x1) + z, v), 0, 1, -.05, .05, -.05, .05, mat, 's')
    z = oben(0)
    B.q([P(t - .5, z, 0), P(t + .5, z, 0), P(t + .5, z + 1., 0), P(t - .5, z + 1., 0)], 'ranken', [(0, 0), (1, 0), (1, 1), (0, 1)])
    if st < 2:
        x, y, _ = P(t, 0, 0)
        N.dreh([(.12, z + .9), (.3, z + 1.1), (.24, z + 1.35), (0, z + 1.6)], 'gold', n=7 if st == 0 else 4, mitte=(x, y), zu=False)
        for s in (-1, 1):                                         # Fahnenmasten hinter dem Gitter
            x, y, _ = P(t + s * 7.6, 0, -4.)
            N.dreh([(.13, 3.), (.07, 25.)], 'fahnenmast', n=6 if st == 0 else 4, mitte=(x, y), zu=False)


def neuer_palast(B):
    trakt(B, [(-78., -91.), (-5., -90.), (46., -42.5)], 17.5, 19., 6.4, enden=(False, True), gauben=11., kamine=4, boden=-6.)
    trakt(B, [(-97., 38.), (-70.5, -30.), (-47., -84.)], 20.5, 18., 7., mat='gelb', dach='ziegel', gauben=8., kamine=4, tore=[(0, .665, 5.6, 5.8)], boden=0.)


def hof(B):
    """Erster Hof mit seinen drei Flügeln, dem Matthiastor und dem Gittertor: eigenes Modell, damit der Atlas hier fünfmal so fein ist wie bei der ganzen Burg"""
    global F
    st = B.st
    trakt(B, [(-136., -125.5), (-106., -111.5), (-76., -91.)], 17., 20., 6., enden=(True, False), kamine=2, boden=-2.)
    F = 0.  # der Hof liegt 4 bis 6 m über der Null: tiefer braucht keine Wand zu reichen
    trakt(B, [(-106., -101.), (-130., -57.), (-159., 4.)], 15.5, 21., 5.6, gauben=12., kamine=2, tore=[(0, .575, 5.6, 9.2)], boden=3.)
    trakt(B, [(-171., -70.), (-141., -50.)], 13., 20., 5.2, enden=(True, False), kamine=2, boden=3.)
    F = -16.
    trakt(B, [(-168., 19.), (-104., 36.)], 24., 20.5, 6.5, enden=(True, True), kamine=3, joch=5.2)
    if st < 2:                                                    # Matthiastor: Triumphbogen vor der Mitte des Westtrakts
        a, b = (-106., -101.), (-130., -57.)
        r = seite([a, b, (-159., 4.)], 15.5 / 2)
        l = seite([a, b, (-159., 4.)], -15.5 / 2)
        w = math.dist(a, b)
        e = ((b[0] - a[0]) / w, (b[1] - a[1]) / w)
        m = (a[0] + (b[0] - a[0]) * .575 - e[1] * 7.75, a[1] + (b[1] - a[1]) * .575 + e[0] * 7.75)
        P = lambda u, z, v: (m[0] - e[0] * u - e[1] * v, m[1] - e[1] * u + e[0] * v, z)
        for s in (-1, 1):
            for x in (3.4, 5.6):
                klotz(B, P, s * x - .55, s * x + .55, -2., 14.2, 0, .8, 'torstein', 'h')
                klotz(B, P, s * x - .75, s * x + .75, 14.2, 15., 0, 1., 'torstein', 'h')
        klotz(B, P, -6.6, 6.6, 15., 17.4, 0, .95, 'torstein', 'h')
        klotz(B, P, -7., 7., 17.4, 18., 0, 1.5, 'torstein', 'h')
        klotz(B, P, -4.6, 4.6, 18., 21.5, -.4, .7, 'torstein')
        B.q([P(-5., 21.5, .9), P(5., 21.5, .9), P(0, 24.2, .9)], 'torstein')
        B.q([P(5., 21.5, .9), P(5., 21.5, -1.), P(0, 24.2, -1.), P(0, 24.2, .9)], 'torstein')
        B.q([P(-5., 21.5, -1.), P(-5., 21.5, .9), P(0, 24.2, .9), P(0, 24.2, -1.)], 'torstein')
    ehrenhof(B)


def alter_palast(B):
    st, N = B.st, B.N
    trakt(B, [(43.7, 9.), (53.5, -33.)], 14., 17., 6.2, mat='gelb', dach='ziegel', boden=-4., gauben=9.)
    trakt(B, [(43., -44.5), (68., -21.)], 14.5, 16.6, 5.8, mat='gelb', dach='ziegel', boden=-6., gauben=8., kamine=1)  # rot gedeckter Zwischenbau neben dem Südflügel
    trakt(B, [(57.7, -14.), (119.7, 11.)], 19., 17.5, 13., mat='quader', dach='ziegel', art='saal', joch=8.2, gauben=8., walm=.35)
    trakt(B, [(75., -18.), (81.5, -41.5)], 14., 16.5, 7.5, mat='quader', dach='ziegel', art='ludwig', joch=4.4, boden=-8.)
    trakt(B, [(97.7, 36.), (107., 8.)], 17., 14., 9., mat='quader', dach='ziegel', art='saal', joch=7.)
    # Allerheiligenkirche: hohe Spitzbogenfenster, steiles Dach
    trakt(B, [(122., 11.), (149., 21.5)], 15., 13.5, 9., mat='quader', dach='ziegel', art='saal', joch=6., walm=.6)
    # Alte Propstei
    trakt(B, [(-41.5, -22.), (-23., -14.)], 19., 14.5, 5.5, dach='ziegel', art='stift', joch=3.8, boden=0.)
    # Obelisk im dritten Hof
    c = (-29.3, -39.)
    N.quader(c[0] - 1.3, c[1] - 1.3, -2., c[0] + 1.3, c[1] + 1.3, 2., 'torstein', ohne='u', dreh=25)
    N.dreh([(1.25, 2.), (.95, 16.2), (0, 17.4)] if st < 2 else [(1.2, 2.), (0, 17.4)], 'torstein', n=4, mitte=c, zu=False)


def osten(B):
    st, N = B.st, B.N
    # Damenstift (Rosenberger Palast) und Lobkowitz: lange Südfront über dem Hang
    trakt(B, plus((121., 15.), (152., 34.), (240., 84.)), 15., 9., 7., dach='ziegel', art='stift', gauben=7., kamine=5, boden=-16., joch=4.)
    trakt(B, plus((100., 37.), (141., 61.), (196., 98.), (236., 109.)), 12., 6.5, 6., dach='ziegel', art='stift', gauben=9., kamine=3, boden=-14., joch=4.)
    trakt(B, plus((238., 80.), (232., 113.)), 11., 7., 6., dach='ziegel', art='stift', boden=-14.)
    trakt(B, plus((249., 97.), (302., 119.)), 24., 3.5, 7.5, mat='gelb', dach='ziegel', art='stift', gauben=9., kamine=3, boden=-20., joch=4.4)
    # Georgskloster um seinen Hof
    trakt(B, [(112., 110.), (153., 122.), (163.5, 92.5), (128., 75.5)], 9.5, 2.5, 5., dach='ziegel', art='stift', zu=True, boden=-9., joch=5.)
    # Georgsbasilika: rotes Schiff, zwei weiße romanische Türme
    p = plus((93., 60.), (133., 75.5))
    trakt(B, p, 16., 0., 0.01, mat='quader', dach='ziegel', art='saal', joch=50.)
    trakt(B, p, 8., 7.5, 5., mat='quader', dach='ziegel', art='stift', joch=4., boden=0., walm=.2)
    e = (.932, .361)
    a = plus((93., 60.))[0]
    P = lambda u, z, v: (a[0] - e[1] * u - e[0] * v, a[1] + e[0] * u - e[1] * v, z)
    P_ = lambda u, z, v: P(-u, z, v)
    klotz(B, P_, -8.4, 8.4, -12., 1.5, -.5, .6, 'kirchrot')
    klotz(B, P_, -5., 5., 1.5, 7., -.5, .6, 'kirchrot')
    f = [P_(-5.6, 7., .7), P_(5.6, 7., .7), P_(0, 10.8, .7)]
    B.q(f, 'kirchrot')
    B.q([P_(5.6, 7., -.5), P_(-5.6, 7., -.5), P_(0, 10.8, -.5)], 'kirchrot')
    if st < 2:
        for u in (-7.6, -4.4, 4.4, 7.6):
            klotz(B, P_, u - .35, u + .35, -9., 1., .6, .85, 'putz', 'h')
        for u, z, w, h in ((0., -8.4, 1.8, 3.6), (-2.2, -2.6, 1., 2.6), (0., -2.6, 1., 2.6), (2.2, -2.6, 1., 2.6), (0., 3., 1.4, 2.6)):
            licht(B, P_, u, z, w, h, .66, 'dunkel')
    for s, dz in ((-1, 0.), (1, .8)):                             # Adam (Süd, dicker) und Eva
        w = 3.1 if s < 0 else 2.8
        c = (a[0] + e[0] * 27.5 + e[1] * 7.6 * -s, a[1] + e[1] * 27.5 - e[0] * 7.6 * -s)
        k = [(c[0] + e[0] * x * w - e[1] * y * w, c[1] + e[1] * x * w + e[0] * y * w) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            p, q = k[i], k[(i + 1) % 4]
            N.wand(p, q, F, 20.5 + dz, 'opuka')
            G = B.lage(p, q)
            for j, z in enumerate((4.5, 8.7, 12.7, 16.6)) if st < 2 else ():
                for x in (0.,) if j < 1 else (-.62, .62) if j < 2 else (-1.2, 0., 1.2):
                    licht(B, G, w + x, z + dz, .8, 1.9, .04, 'dunkel')
                if st == 0:
                    klotz(B, G, 0, 2 * w, z - .75 + dz, z - .5 + dz, 0, .14, 'opuka', 'hs')
        for i in range(4):
            N.schraeg([(*k[i], 20.5 + dz), (*k[(i + 1) % 4], 20.5 + dz), (*c, 29. + dz)], 'opuka')


def bau(B):
    neuer_palast(B)
    alter_palast(B)
    osten(B)


LAGE = (50.0906, 14.4005, 0.)


def stoffe(M):
    stein = dict(hell=.40, farbe=(1.12, 1., .80), schmutz=.36, var=.12, streifen=.30, patina=.05, kante=0, dreck=(.09, .075, .055))
    stoffe_gotik(M, stein, gitterhell=.12)
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .60})
    M.foto('putz', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .47, 'farbe': (1.12, 1., .82), 'schmutz': .22, 'streifen': .2})
    M.foto('streifen', 'eu_schildstreifen', 1., bild=True, schmutz=.08, var=.02, streifen=0, patina=0, kante=0, dichte=1.5)
    M.foto('gelb', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .46, 'farbe': (1.16, 1., .72)})
    M.foto('quader', 'eu_elbe', 4.8, einfarbig=True, **{**stein, 'hell': .32, 'farbe': (1.20, 1., .68)})
    M.foto('torstein', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .30, 'farbe': (1.14, 1., .78)})
    M.foto('opuka', 'eu_hell', 4.8, einfarbig=True, **{**stein, 'hell': .52, 'farbe': (1.10, 1., .80)})
    M.foto('kirchrot', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .20, 'farbe': (1.9, .74, .56)})
    M.foto('figur', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .24})
    M.farbton('fensterg', (.045, .050, .056), rau=.4, schmutz=.2, var=.25, streifen=.1, kante=0, dichte=1.)
    M.farbton('stab', (.44, .42, .37), rau=.7, schmutz=.2, var=.1, streifen=.1, kante=0, dichte=.5)
    M.foto('schiefer', 'roof_slates_02', 2., einfarbig=True, hell=.13, farbe=(.97, 1., 1.02), schmutz=.3, var=.12, streifen=.25, patina=0, kante=0)
    M.foto('ziegel', 'clay_roof_tiles_03', 2.4, einfarbig=True, hell=.19, farbe=(1.85, .74, .50), schmutz=.25, var=.14, streifen=.2, patina=0, kante=0, dreck=(.07, .04, .03))
    M.foto('eisen', 'eu_glatt', 4.8, einfarbig=True, gitter=(3, .15, .034, .02), dichte=.4, hell=.03, farbe=(1., 1., 1.02), schmutz=.2, var=.05, streifen=0, patina=0, kante=0)
    M.foto('spitzen', 'eu_glatt', 4.8, einfarbig=True, gitter=(3, .15, .05, 0.), dichte=.4, hell=.34, farbe=(1.45, 1., .32), schmutz=.2, var=.05, streifen=0, patina=0, kante=0)
    M.foto('ranken', 'eu_glatt', 4.8, einfarbig=True, gitter=(4, 1., .15, .07), dichte=.4, hell=.20, farbe=(1.40, 1., .40), schmutz=.35, var=.2, streifen=.1, patina=0, kante=0)
    F = lambda n, f, rau=.6: M.farbton(n, f, rau=rau, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=.7)
    F('schwarz', (.025, .025, .027), .5); F('gold', (.52, .34, .09), .4); F('patina', (.20, .40, .33), .7); F('schild', (.72, .72, .70)); F('schildblau', (.035, .09, .27)); F('fahnenmast', (.60, .60, .58), .5)
    M.farbton('dunkel', (.035, .031, .028), rau=.8, schmutz=.2, var=.15, streifen=.1, kante=0, dichte=.6)


def burg(lib, aus):
    M = Mal('prague-castle', lib, aus, name='Prager Burg', gross=2.6, atlas=(2048, 1024, 512))
    stoffe(M)
    for st in (0, 1, 2):
        B = Gotik(M, 'burg%d' % st, st)
        bau(B)
        stufe(M, st, B.N, (.08, .5, 1.8))
    lat, lon, nord = LAGE
    w = weltpunkt(lat, lon, nord)
    ring = [(-179., 14.), (-147., -44.), (-176., -63.), (-168., -78.), (-141., -119.), (-134., -134.), (-88., -112.), (-74., -101.), (-1., -100.5), (53., -52.), (88., -47.), (92., -40.), (125., -16.), (156., 5.), (285., 80.), (347., 106.), (344., 128.), (300., 130.), (268., 118.), (172., 98.),
            (156., 131.), (103., 116.), (121., 71.), (97., 45.), (62., 52.), (-40., 62.), (-66., 46.), (-112., 47.), (-176., 35.)]
    M.fertig(lat, lon, nord, wikidata='Q193369', name_lokal='Pražský hrad', sicht=8000, hoehe=259., licht=[1.55, 1.44, 1.24], grund=[w(*p) for p in ring])


def ehrentor(lib, aus):
    M = Mal('prague-castle-hof', lib, aus, name='Prager Burg, Erster Hof und Tor', gross=2., atlas=(2048, 2048, 512))
    stoffe(M)
    for st in (0, 1, 2):
        B = Gotik(M, 'burghof%d' % st, st)
        hof(B)
        stufe(M, st, B.N, (.08, .5, 1.8))
        if st:  # nur aus der nahen Stufe backen: zwei deckungsgleiche Wände übereinander beschatten sich beim Backen selbst, das gab die hellen und dunklen Flecken auf der Fassade
            M.stufen[st]['quelle'] = M.stufen[st]['quelle'][:1]
    M.fertig(*LAGE, name_lokal='Pražský hrad', sicht=8000, hoehe=259., licht=[1.55, 1.44, 1.24], grund=[], eben=[])


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['burg', 'ehrentor']):
        globals()[w](a[0], a[1])
