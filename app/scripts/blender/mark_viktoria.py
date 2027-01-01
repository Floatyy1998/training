# Victoriafälle: die erste Schlucht, in vier Stücken von Westen nach Osten. Das Höhenmodell kennt sie nicht (dort liegt eine Ebene auf 885 m), darum wird das Gelände
# ausgeschnitten (loch) und die Felswände kommen von hier. Das Wasser selbst (Vorhang, Gischt, Becken) zeichnet src/welt/worldfall.ts.
# Achsen: x Ost, y Nord, z = 0 auf 885 m über dem Meer (Fluss oberhalb der Kante). Linien: OpenStreetMap, mark_viktoria_daten.json.
# Aufruf: blender -b --factory-startup -P mark_viktoria.py -- <Texturensammlung> <Ausgabeordner> [viktoria_1,…]
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_bau import welt  # noqa: E402

NULL, TIEF = 885., 96.
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mark_viktoria_daten.json'), encoding='utf-8'))
LA0, LO0 = -17.925, 25.8555
KX = 111320 * math.cos(math.radians(LA0))
xy = lambda p: ((p[1] - LO0) * KX, (p[0] - LA0) * 110950)
# beide von Westen nach Osten. Nord: x, y, 0. Süd: x, y, wie tief der Rand liegt, dazu die Stelle neben dem Weg (x, y, Höhe), von der aus der Boden zum Rand hin fällt.
# Zwischen Weg und Südrand liegt ein eigener Hang (höchstens 24 m tief): Bei ebenem Boden sähe man vom Weg nur die obersten Meter der Fälle, und das Gelände der Welt darf
# sich so nah an der Strecke nicht verformen
NORD = [(*xy(p), 0.) for p in D['nord']]
SUED = [(*xy(p), p[2], *xy(o), o[2] - NULL) for p, o in zip(D['sued'], D['oben'])][::-1]
SCHNITT = [-1e9, -545., -165., 230., 1e9]                                          # x der Grenzen zwischen den Stücken


def laengs(l, schritt):
    """Linie in gleichen Schritten"""
    out, rest = [l[0]], schritt
    for a, b in zip(l, l[1:]):
        d = math.dist(a[:2], b[:2])
        while rest < d:
            out.append(tuple(u + (v - u) * rest / d for u, v in zip(a, b)))
            rest += schritt
        rest -= d
    return out + [l[-1]]


def teil(l, x0, x1):
    """Abschnitt einer von West nach Ost laufenden Linie, an den Grenzen genau geschnitten"""
    out = []
    for a, b in zip(l, l[1:]):
        for g in (x0, x1):
            if (a[0] < g) != (b[0] < g):
                t = (g - a[0]) / (b[0] - a[0])
                p = (g, *(u + (v - u) * t for u, v in zip(a[1:], b[1:])))
                if g == x0:
                    out = [p]
                else:
                    return out + [p]
        if x0 <= b[0] <= x1:
            out = out or ([a] if x0 <= a[0] else [])
            out.append(b)
    return out


R0 = zufall(1855)
TAB = R0.uniform(-1, 1, 4096)


def rau(s, w, k):
    """Glattes Rauschen entlang der Wand: s Meter, w Wellenlänge"""
    t = s / w + k * 37.7
    i = math.floor(t)
    f = t - i
    f = f * f * (3 - 2 * f)
    return float(TAB[i % 4096] * (1 - f) + TAB[(i + 1) % 4096] * f)


# Lagen des Basalts: Tiefe als Anteil und wie weit die Wand dort vorspringt (Bänke zwischen den Lavaströmen)
LAGEN = [(.0, 0.), (.05, .5), (.15, .7), (.25, .9), (.28, 2.4), (.38, 2.6), (.50, 2.9), (.53, 4.4), (.64, 4.6), (.75, 5.0), (.78, 6.6), (.90, 7.2), (1., 11.)]


def wand(N, l, seite, st, nass, s0):
    """Felswand unter der Linie l. seite: +1, wenn die Schlucht links der Laufrichtung liegt. nass: Rand unter Wasser (Nordseite), sonst mit Gras"""
    P = laengs(l, (4.2, 11., 34.)[st])
    lagen = LAGEN if st == 0 else [LAGEN[i] for i in ((0, 1, 3, 4, 6, 7, 9, 10, 12) if st == 1 else (0, 6, 12))]
    ringe, s = [], s0
    for i, p in enumerate(P):
        if i:
            s += math.dist(P[i - 1][:2], p[:2])
        a, b = P[max(0, i - 2)], P[min(len(P) - 1, i + 2)]
        d = math.dist(a[:2], b[:2]) or 1.
        nx, ny = -(b[1] - a[1]) / d * seite, (b[0] - a[0]) / d * seite                 # zeigt in die Schlucht
        rand = min(1., i / 1.5, (len(P) - 1 - i) / 1.5)                                # an den Nahtstellen treffen sich die Stücke
        kerbe = max(0., rau(s, 31., 1) - .45) * 7. * rand                              # Rinnen
        r = [N.punkt((p[0] - nx * (9. if nass else 8.), p[1] - ny * (9. if nass else 8.), -.9 - p[2])),
             N.punkt((p[0] - nx * (3. + kerbe), p[1] - ny * (3. + kerbe), (-.35 if nass else .35 + .25 * rau(s, 9., 2)) - p[2]))]
        for k, (t, v) in enumerate(lagen):
            q = rand * (rau(s, 23., 3) * 1.8 + rau(s, 6.5, 4 + int(t * 4)) * 1.25 * (st < 2) + rau(s, 4.3, 9 + k) * .55 * (st == 0)) - kerbe * (1 - t)
            z = -p[2] - t * (TIEF - p[2]) + (rau(s, 14., 20 + k) * 1.5 * rand if 0 < k < len(lagen) - 1 else 0.) - (.45 if nass else 0.) * (k == 0)
            r.append(N.punkt((p[0] + nx * (v + q), p[1] + ny * (v + q), z)))
        ringe.append(r)
    for i, (a, b) in enumerate(zip(ringe, ringe[1:])):
        for k in range(len(a) - 1):
            mat = ('nass' if nass else 'rand') if k < 2 else ('nass' if nass else 'fels')
            f = (a[k], a[k + 1], b[k + 1], b[k]) if seite < 0 else (a[k], b[k], b[k + 1], a[k + 1])
            if (i + k) % 2:
                N.flaeche([f[0], f[1], f[2]], mat), N.flaeche([f[0], f[2], f[3]], mat)
            else:
                N.flaeche([f[0], f[1], f[3]], mat), N.flaeche([f[1], f[2], f[3]], mat)


def tiefe(s):
    """Abschnitt des Südrands mit eigenem Hang: Nummern von, bis (ein Punkt Rand auf jeder Seite)"""
    t = [i for i, p in enumerate(s) if p[2] > .3]
    return (max(0, t[0] - 1), min(len(s), t[-1] + 2)) if t else None


def hang(N, s, st, s0):
    """Grasiger Hang vom Weg hinunter zum Südrand"""
    P, m, ringe = laengs(s, (4.2, 11., 34.)[st]), (6, 3, 1)[st], []
    for i, p in enumerate(P):
        ux, uy = p[0] - p[3], p[1] - p[4]
        d = math.hypot(ux, uy) or 1.
        l = [N.punkt((p[3] - ux / d * 2.5, p[4] - uy / d * 2.5, p[5] - .7)), N.punkt((p[3], p[4], p[5] - .06))]
        for k in range(1, m + 1):
            t = k / m
            w = (.7 * rau(s0 + i * 4., 9., 90 + k) + .5 * rau(s0 + i * 4., 27., 97 + k)) * (st == 0) * (k < m)
            l.append(N.punkt((p[3] + ux * t, p[4] + uy * t, p[5] * (1 - t) - p[2] * t + .3 * t + w)))
        ringe.append(l)
    for a, b in zip(ringe, ringe[1:]):
        for k in range(m + 1):
            N.flaeche([a[k], b[k], b[k + 1]], 'wiese'), N.flaeche([a[k], b[k + 1], a[k + 1]], 'wiese')


def stueck(nr, lib, aus):
    x0, x1 = SCHNITT[nr - 1], SCHNITT[nr]
    n, s = teil(NORD, x0, x1), teil(SUED, x0, x1)
    if nr == 1:
        n, s = [NORD[0]] + [p for p in n if p != NORD[0]], [SUED[0]] + [p for p in s if p != SUED[0]]
    alle = n + s
    mx, my = (min(p[0] for p in alle) + max(p[0] for p in alle)) / 2, (min(p[1] for p in alle) + max(p[1] for p in alle)) / 2
    hin = lambda l: [(p[0] - mx, p[1] - my, p[2], *((p[3] - mx, p[4] - my, p[5]) if len(p) > 3 else ())) for p in l]
    M = Mal('victoria-falls-%d' % nr, lib, aus, name='Victoriafälle', atlas=(2048, 1024, 512), gross=2.)
    kw = dict(einfarbig=True, schmutz=.45, var=.16, dreck=(.03, .03, .028))
    M.foto('nass', 'dark_rock_02', 11., hell=.085, farbe=(1.0, .98, .93), rau=.45, streifen=.7, moos=.12, **kw)   # vom Sprühwasser schwarz
    M.foto('fels', 'cliff_side', 14., hell=.17, farbe=(1.16, 1., .80), rau=.9, streifen=.6, moos=.35, **kw)        # Südwand: brauner Basalt mit Moos
    M.foto('rand', 'Grass001', 3.2, streu=True, hell=.10, farbe=(.86, 1.06, .42), rau=1., streifen=0., moos=.4, **{**kw, 'dreck': (.09, .065, .04)})
    M.foto('wiese', 'Grass001', 2.6, streu=True, hell=.085, farbe=(.66, 1.24, .08), rau=1., streifen=0., moos=0., **{**kw, 'schmutz': .25, 'dreck': (.05, .06, .02)})
    tt = tiefe(s)
    for st in (0, 1, 2):
        N = M.netz('schlucht%d' % st)
        wand(N, hin(n), -1, st, True, 0.)
        wand(N, hin(s), 1, st, False, 900.)
        if tt:
            hang(N, hin(s[tt[0]:tt[1]]), st, 1500.)
        if nr == 1:
            wand(N, hin([s[0], n[0]]), 1, st, False, 2100.)
        if nr == 4:
            wand(N, hin([n[-1], s[-1]]), -1, st, False, 2300.)
        # Grund, falls das Becken fehlt
        G = [N.punkt((p[0], p[1], -TIEF + 3.)) for p in hin(n + s[::-1])]
        for i in range(1, len(n)):
            k0, k1 = [min(len(s) - 1, round(j * (len(s) - 1) / (len(n) - 1))) for j in (i - 1, i)]
            a, b, c, d = i - 1, i, len(G) - 1 - k1, len(G) - 1 - k0
            N.flaeche([G[a], G[d], G[b]], 'nass')
            if c != d:
                N.flaeche([G[b], G[d], G[c]], 'nass')
        M.stufe(st, N, kaefig=(.3, 2., 6.)[st])
    # Lage: Modellmitte in Grad, alle Umrisse mit derselben Umrechnung
    la, lo = LA0 + my / 110950, LO0 + mx / KX
    w = welt(la, lo, 0.)
    ring = [w(p[0], p[1]) for p in hin(n + s[::-1])]
    mehr = {}
    if nr in (1, 2, 3):   # Sicht von der Strecke zu den Fällen: kein Baum zwischen Weg und Rand
        band = s if nr != 1 else [p for p in s if p[0] > -900]
        mehr['weg'] = [[w(p[0], p[1]) for p in hin(band)] + [w(p[0], p[1] - 46.) for p in hin(band)[::-1]]]
    # Boden: eben am Nordrand. Ausgeschnitten wird mit der Schlucht auch der Streifen, den der eigene Hang füllt
    mitte = [(a[0] * .62 + b[0] * .38, a[1] * .62 + b[1] * .38) for a, b in ((p, min(s, key=lambda q: math.dist(p[:2], q[:2]))) for p in n)]
    eben = dict(ring=[w(p[0] - mx, p[1] - my) for p in n + mitte[::-1]], hoehe=NULL + .1, rand=9., saum=24.)
    if tt:
        i0, i1 = tt
        rand = [p[:2] for p in s[:i0 + 1]] + [p[3:5] for p in s[i0:i1]] + [p[:2] for p in s[i1 - 1:]]
        mehr['eigen'] = [[w(p[0] - mx, p[1] - my) for p in [q[:2] for q in s[i0:i1]] + [q[3:5] for q in s[i0:i1]][::-1]]]
        loch = [w(p[0] - mx, p[1] - my) for p in [q[:2] for q in n] + rand[::-1]]
    else:
        loch = ring
    M.fertig(la, lo, 0., wikidata='Q43278', sicht=4000, hoehe=NULL, grund=ring, loch=loch, ao=.8, quelle_daten=D['quelle'],
             eben=eben, **mehr)


for _n in (1, 2, 3, 4):
    globals()['viktoria_%d' % _n] = (lambda k: lambda lib, aus: stueck(k, lib, aus))(_n)

if __name__ == '__main__':
    a = argumente()
    for f in (a[2].split(',') if len(a) > 2 else ['viktoria_1', 'viktoria_2', 'viktoria_3', 'viktoria_4']):
        globals()[f](a[0], a[1])
