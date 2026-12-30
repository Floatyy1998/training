# Aufstieg zur Basteibrücke (Strecke bastei, rund 1040 bis 1420 m): Waldboden statt Wiese, Stufen aus Sandstein, bemooste Blöcke und Felsklötze neben dem Weg. Alles nach Regel entlang der Strecke gesetzt
# (bastei_aufstieg.json), nichts vermessen. Alles liegt lose auf dem Gelände der Welt (lose 1 und 2). Die Bäume dazu schreibt stellen() nach models/typ/stellen.
# Kachel elbsandstein: eigenes Werk, CC0. Aufruf: blender -b --factory-startup -P mark_bastei_weg.py -- <Texturensammlung> <Ausgabeordner>
import base64, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bastei_aufstieg.json'), encoding='utf-8'))
W = np.array(D['weg'], float)  # Meter, Ost, Nord, Höhe
_q = np.pad(W[:, 1:3], ((3, 3), (0, 0)), 'edge')
W[:, 1:3] = sum(_q[k:k + len(W)] * g for k, g in enumerate((1, 2, 3, 4, 3, 2, 1))) / 16.  # die Welt rundet den Weg in den Kehren, sonst lägen die Stufen daneben
ORT = (50.96174, 14.0730)
VON, BIS = 1040., 1394.
MITTE = (188., 22.)
FELS = np.unpackbits(np.frombuffer(base64.b64decode(D['fels']['bits']), np.uint8))[:D['fels']['nx'] * D['fels']['ny']].reshape(D['fels']['ny'], D['fels']['nx'])  # hier steht schon Fels der Felsenburg Neurathen (mark_bastei.py)


def zufall(*k):
    t = 2166136261
    for x in k:
        t = ((t ^ (int(x) & 0xffffffff)) * 16777619) & 0xffffffff
        t ^= t >> 13
    return ((t * 2654435761) & 0xffffffff) / 4294967296.


def abstand(x, y):
    return float(np.min(np.hypot(W[:, 1] - x, W[:, 2] - y)))


def drin(x, y, rand=0.):
    f, n = D['fels'], int(max(0., rand) // 2)
    i, j = int((x - f['x0']) // f['schritt']), int((y - f['y0']) // f['schritt'])
    return bool(FELS[max(0, j - n):max(0, j + n + 1), max(0, i - n):max(0, i + n + 1)].any())


def stellen_fels():
    """Je 3 m Weg und Seite höchstens ein Stein: klein nah am Weg, groß weiter weg. Wo der Weg steil wird, stehen sie dichter"""
    aus = []
    for i in range(2, len(W) - 2):
        if not VON <= W[i, 0] <= BIS:
            continue
        ex, ey = W[i + 1, 1:3] - W[i - 1, 1:3]
        l = math.hypot(ex, ey) or 1.
        steil = (W[min(i + 8, len(W) - 1), 3] - W[max(i - 8, 0), 3]) / 40.
        for s in (-1, 1):
            z = zufall(i, s, 3)
            if z > .42 + 1.2 * max(0., steil):
                continue
            a = zufall(i, s, 5)
            if a < .45:
                ab, b, h = 2.5 + 3.5 * zufall(i, s, 6), .7 + 1. * zufall(i, s, 7), .45 + .8 * zufall(i, s, 8)
            elif a < .80:
                ab, b, h = 4.6 + 5. * zufall(i, s, 6), 1.8 + 1.8 * zufall(i, s, 7), 1.5 + 2.2 * zufall(i, s, 8)
            else:
                ab, b, h = 8.5 + 6.5 * zufall(i, s, 6), 3.4 + 2.6 * zufall(i, s, 7), 4.5 + 5.5 * zufall(i, s, 8)
            x, y = W[i, 1] - ey / l * ab * s, W[i, 2] + ex / l * ab * s
            if abstand(x, y) < b * .75 + 1.9 or drin(x, y, b / 2) or any(math.hypot(x - q[0], y - q[1]) < (b + q[2]) * .62 for q in aus):
                continue
            aus.append((x, y, b, h, i * 2 + (s > 0)))
    return aus


def stein(N, x, y, b, h, saat, st):
    """Sandsteinklotz: waagrechte Bänke, jede verschieden weit zurück, oben rund. Steckt zu einem Viertel im Boden"""
    k = (9, 6, 5)[st] if b > 1.7 else (7, 5, 4)[st]
    lang, dreh = .75 + .45 * zufall(saat, 1), 6.283 * zufall(saat, 2)
    ecke = [(.86 + .28 * zufall(saat, j, 4)) for j in range(k)]
    c, s = math.cos(dreh), math.sin(dreh)
    bank = max(.38, h / ((9, 4, 2)[st] if h > 3 else (4, 2, 1)[st]))
    hoch, z = [(-max(.4, h * .3), 1.06)], 0.
    lauf = 0
    while z < h - bank * .4:
        lauf += 1
        f = 1. - .10 * (z / h) - .13 * zufall(saat, lauf, 9)
        if z > h * .72:
            f *= 1 - .55 * ((z / h - .72) / .28) ** 1.6
        d = bank * (.6 + .8 * zufall(saat, lauf, 11))
        hoch.append((z + .06 * bank, f))
        if st == 0:
            hoch.append((min(h, z + d * .88), f * (1.0 + .03 * zufall(saat, lauf, 12))))
        z += d
    hoch.append((h, .42 + .2 * zufall(saat, 13)))
    R = []
    for i, (zz, f) in enumerate(hoch):
        kipp = (zz * .10 * (zufall(saat, 14) - .5), zz * .10 * (zufall(saat, 15) - .5))
        ring = []
        for j in range(k):
            w = 6.283 * (j + .5 * zufall(saat, j, 6)) / k
            r = b / 2 * f * ecke[j] * (1 + .10 * (zufall(saat, i, j, 7) - .5))
            u, v = r * math.cos(w) * 1.15, r * math.sin(w) * lang
            ring.append((x + u * c - v * s + kipp[0], y + u * s + v * c + kipp[1], zz + (0. if i in (0,) else .05 * bank * (zufall(saat, i, j, 8) - .5))))
        R.append(ring)
    um = 6.283 * b * .5 / 7.
    for i, (u, o) in enumerate(zip(R, R[1:])):
        for j in range(k):
            m = (j + 1) % k
            q = [u[j], u[m], o[m], o[j]]
            N.flaeche(q, 'fels', [(um * jj / k + saat * .37, p[2] / 7. + saat * .13) for jj, p in zip((j, j + 1, j + 1, j), q)])
    N.flaeche(R[-1], 'fels', [(p[0] / 7., p[1] / 7.) for p in R[-1]])


def boden(N, st):
    """Waldboden links und rechts des Wegs, legt sich Punkt für Punkt aufs Gelände; der äußere Rand taucht unregelmäßig ab"""
    ab = ((.72, 1.5, 4.5, 8., 11.5, 16., 23.), (.72, 1.5, 6., 11., 16., 23.), (.72, 2., 10., 23.))[st]
    hoch = (-.05, .07, .10, .10, .10, .08, -.45) if len(ab) == 7 else (-.05, .07, .10, .10, .10, -.45) if len(ab) == 6 else (-.05, .12, .12, -.45)
    I = [i for i in range(len(W)) if VON <= W[i, 0] <= BIS][::(1, 2, 4)[st]]
    for s in (-1, 1):
        R = []
        for i in I:
            a, b = W[max(0, i - 2), 1:3], W[min(len(W) - 1, i + 2), 1:3]
            e = (b - a) / (np.hypot(*(b - a)) or 1.)
            n = np.array((-e[1], e[0])) * s
            z = []
            for k, (d, h) in enumerate(zip(ab, hoch)):
                q = d + (k > 1) * (zufall(i, s, k) - .5) * (1.2 if k < len(ab) - 1 else 5.)
                p = W[i, 1:3] + n * q
                z.append((float(p[0]), float(p[1]), h, abstand(*p) > d * .72 - .1 and not drin(*p, -1.)))
            R.append(z)
        for u, o in zip(R, R[1:]):
            for k in range(len(ab) - 1):
                p = (u[k], o[k], o[k + 1], u[k + 1]) if s < 0 else (o[k], u[k], u[k + 1], o[k + 1])
                p = p[::-1]
                if all(q[3] for q in p):
                    q = [r[:3] for r in p]
                    fl = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))
                    if abs(fl) > .2:
                        N.flaeche(q if fl > 0 else q[::-1], 'laub')


def stufen(N, st):
    """Trittstufen aus Sandstein, wo der Weg steiler als 11 % ist"""
    if st > 1:
        return
    d = VON
    while d < BIS:
        i = int(np.searchsorted(W[:, 0], d)) - 1
        i = min(max(i, 3), len(W) - 5)
        steil = (W[i + 4, 3] - W[i - 3, 3]) / 17.5
        if steil < .11:
            d += 2.5
            continue
        f = (d - W[i, 0]) / 2.5
        x, y = W[i, 1:3] * (1 - f) + W[i + 1, 1:3] * f
        e = W[i + 2, 1:3] - W[i - 1, 1:3]
        e = e / np.hypot(*e)
        n, z, k = np.array((-e[1], e[0])), .055, int(d * 10)
        if not drin(x, y):
            b, t = .74 + .10 * zufall(k, 1), .17 + .05 * zufall(k, 2)
            m = np.array((x, y)) + n * .12 * (zufall(k, 3) - .5)
            P = [m - n * b - e * t, m + n * b - e * (t + .05 * (zufall(k, 4) - .5)), m + n * b + e * t, m - n * b + e * t]
            o, u = [(float(p[0]), float(p[1]), z) for p in P], [(float(p[0]), float(p[1]), -.3) for p in P]
            o = o[::-1] if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(o, o[1:] + o[:1])) < 0 else o
            u = [(p[0], p[1], -.3) for p in o]
            N.flaeche(o, 'tritt')
            for j in range(4):
                N.flaeche([u[j], u[(j + 1) % 4], o[(j + 1) % 4], o[j]], 'tritt')
        d += min(1.6, .165 / steil)


def aufstieg(lib, aus):
    from mark_teile_asien import MalA, welt
    M = MalA('bastei-aufstieg', lib, aus, glatt=30., name='Aufstieg zur Bastei', gross=2.4, atlas=(2048, 1024, 512))
    M.winkel = 60.

    def mehr(k, c):
        dunkel = k.spanne(k.rauschen(.09, 5, .65, versatz=27.), .44, .70, 0, .62, weich=True)
        ocker = k.spanne(k.rauschen(.13, 4, .6, versatz=33.), .50, .72, 0, .50, weich=True)
        return k.mix(ocker, k.mix(dunkel, c, (.15, .143, .125)), (.44, .33, .18))

    def erde(k, c):
        moos = k.spanne(k.rauschen(.16, 5, .62, versatz=41.), .56, .74, 0, .80, weich=True)
        nadel = k.spanne(k.rauschen(.30, 4, .6, versatz=47.), .45, .70, 0, .60, weich=True)
        return k.mix(moos, k.mix(nadel, c, (.105, .066, .036)), (.060, .085, .028))
    S = dict(schmutz=.30, var=.10, kante=0., dreck=(.10, .095, .08), patina=0.)
    M.foto('fels', 'elbsandstein', 7., hell=.255, farbe=(1.13, 1., .76), rau=.95, moos=.45, streifen=.65, dichte=.6, mehr=mehr, lose=1, **S)
    M.foto('laub', 'forest_leaves_02', 2.6, einfarbig=True, hell=.115, farbe=(1.24, 1., .60), rau=1., moos=0., streifen=0., dichte=.3, streu=True, mehr=erde, lose=2, **S)
    M.foto('tritt', 'old_sandstone_02', 2.4, einfarbig=True, hell=.27, farbe=(1.13, 1., .76), moos=.1, streifen=0., dichte=.4, lose=1, **S)
    F = stellen_fels()
    print('Steine', len(F), 'davon groß', sum(f[3] > 4 for f in F))
    for st in (0, 1, 2):
        N = M.netz('aufstieg%d' % st)
        boden(N, st)
        for x, y, b, h, saat in F:
            if st < 2 or h > 1.4:
                stein(N, x, y, b, h, saat, st)
        stufen(N, st)
        N.v[:] = [(p[0] - MITTE[0], p[1] - MITTE[1], p[2]) for p in N.v]
        M.stufe(st, N, kaefig=(.1, .3, .8)[st])
    w = welt(*ORT, 0.)
    lon, lat = w(*MITTE)
    # Sperrstreifen 13 m links und rechts: hier wächst kein Gras und kein gewürfelter Baum, dafür die gesetzten aus models/typ/stellen
    I = [i for i in range(len(W)) if VON <= W[i, 0] <= BIS][::8]
    ringe = []
    for i, j in zip(I, I[1:]):
        a, b = W[i, 1:3], W[j, 1:3]
        e = (b - a) / (np.hypot(*(b - a)) or 1.)
        n = np.array((-e[1], e[0])) * 13.
        ringe.append([w(*map(float, p)) for p in (a - n - e * 2, b - n + e * 2, b + n + e * 2, a + n - e * 2)])
    M.fertig(lat, lon, sicht=500, ao=.9, hoehe=214., grund=ringe[0], weg=ringe, quelle_daten='Lage nach Regel entlang der Strecke gesetzt, keine Vermessung; Lage der Felsen aus dem DGM1: © GeoSN, dl-de/by-2-0')


if __name__ == '__main__':
    from mark import argumente
    from mark_teile_asien import arbeite
    arbeite({'aufstieg': aufstieg}, argumente())
