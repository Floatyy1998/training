# Standbilder aus weich verschmolzenen Grundkörpern: Glieder, Muskeln, Flügel, Räder, Adler. Rechnet ohne Blender (Form in Sekunden prüfen: S/mark/figurbild.py), erst figur() legt ein Objekt an.
# Köpfe und Gewänder kommen aus freien Scans (Mal.scan), hier entsteht alles, wofür es keinen gibt. Ein Teil = ('k', a, b, ra, rb) verjüngtes Glied | ('e', Mitte, Halbachsen[, (Achse, Grad)…]) Ellipsoid |
# ('z', a, b, ra, rb) Zapfen mit flachen Enden | ('r', Mitte, Achse, Radius, Dicke) Ring | ('q', Mitte, Halbmaße, Rundung[, (Achse, Grad)…]) Quader. Ein Zahlenwert in der Liste ändert die Weichheit (m) für alles danach.
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark_ruine import haut  # noqa: E402

F32 = np.float32


def drehung(*folge):
    """Drehmatrix aus (Achse, Grad)-Paaren, der Reihe nach angewandt"""
    M = np.eye(3)
    for a, g in folge:
        c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
        M = {'x': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), 'y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), 'z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[a] @ M
    return M


def _abstand(t, X, Y, Z):
    if t[0] == 'k':
        a, b, ra, rb = np.array(t[1], float), np.array(t[2], float), t[3], t[4]
        d = b - a
        u = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / max(d @ d, 1e-9), 0, 1)
        return np.sqrt((X - a[0] - u * d[0]) ** 2 + (Y - a[1] - u * d[1]) ** 2 + (Z - a[2] - u * d[2]) ** 2) - (ra + (rb - ra) * u)
    if t[0] == 'z':
        a, b, ra, rb = np.array(t[1], float), np.array(t[2], float), t[3], t[4]
        d = b - a
        l = math.sqrt(d @ d)
        w = ((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / l
        q = np.sqrt(np.maximum((X - a[0]) ** 2 + (Y - a[1]) ** 2 + (Z - a[2]) ** 2 - w * w, 0))
        return np.maximum(q - (ra + (rb - ra) * np.clip(w / l, 0, 1)), np.abs(w - l / 2) - l / 2)
    m = t[1]
    x, y, z = X - m[0], Y - m[1], Z - m[2]
    if t[0] == 'r':
        n = np.array(t[2], float)
        n = n / np.linalg.norm(n)
        h = x * n[0] + y * n[1] + z * n[2]
        return np.sqrt((np.sqrt(np.maximum(x * x + y * y + z * z - h * h, 0)) - t[3]) ** 2 + h * h) - t[4]
    w = t[3:] if t[0] == 'e' else t[4:]
    if w:
        R = drehung(*w).T
        x, y, z = (R[i, 0] * x + R[i, 1] * y + R[i, 2] * z for i in range(3))
    if t[0] == 'e':
        r = t[2]
        k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
        k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
    h, c = t[2], t[3]
    q = [np.abs(v) - (g - c) for v, g in zip((x, y, z), h)]
    return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - c


def feld(teile, h, weich=.05, gurte=()):
    """Dichtefeld der weichen Vereinigung samt Ursprung. gurte: (Normale, Lage, halbe Breite, Dicke[, Bedingung(X, Y, Z)]) legt ein Band um den Körper"""
    def kasten(t):
        if t[0] in 'kz':
            p, r = np.array([t[1], t[2]], float), max(t[3], t[4])
        else:
            p, r = np.array([t[1]], float), t[3] + t[4] if t[0] == 'r' else float(np.linalg.norm(t[2])) if len(t) > (3 if t[0] == 'e' else 4) else np.array(t[2], float)
        return (p - r).min(0), (p + r).max(0)
    K = [kasten(t) if isinstance(t, tuple) else None for t in teile]
    lo, hi = np.min([k[0] for k in K if k], 0) - 3.5 * h, np.max([k[1] for k in K if k], 0) + 3.5 * h
    A = [np.arange(a, b, h, dtype=F32) for a, b in zip(lo, hi)]
    D, k = np.full([len(a) for a in A], 1., F32), weich
    for t, q in zip(teile, K):
        if q is None:
            k = t
            continue
        i = [slice(max(0, int((u - lo[n] - k) / h) - 3), int((o - lo[n] + k) / h) + 5) for n, (u, o) in enumerate(zip(*q))]  # nur rund um das Teil rechnen
        X, Y, Z = np.meshgrid(*[a[j] for a, j in zip(A, i)], indexing='ij', sparse=True)
        d, E = _abstand(t, X, Y, Z).astype(F32), D[tuple(i)]
        g = np.maximum(k - np.abs(E - d), 0) / k if k > 0 else 0
        D[tuple(i)] = np.minimum(E, d) - (g * g * k * .25 if k > 0 else 0)
    X, Y, Z = np.meshgrid(*A, indexing='ij', sparse=True) if gurte else (0, 0, 0)
    for n, wo, breit, dick, *wenn in gurte:
        n = np.array(n, float)
        n = n / np.linalg.norm(n)
        m = np.clip((breit - np.abs(X * n[0] + Y * n[1] + Z * n[2] - wo)) / h + .5, 0, 1)
        D = D - m * dick * (wenn[0](X, Y, Z) if wenn else 1)
    return -D, lo


def netzhaut(teile, h, weich=.05, gurte=()):
    D, u = feld(teile, h, weich, gurte)
    return haut(D, u, h)


def pferd(hebt=1, schritt=.3):
    """Schreitendes Pferd ohne Kopf und Hals, Blick nach +y, Widerrist 2,4 m, Hufe auf z = 0. hebt: welche Seite (1 rechts, -1 links) den Vorderhuf hebt. Zusammen mit Scan KAS1133-2 (kopf_an) ein ganzes Pferd"""
    s, o = hebt, -hebt
    T = [.16, ('e', (0, 1.02, 1.80), (.43, .55, .60)), ('e', (0, .08, 1.74), (.47, 1.0, .53)), ('e', (0, -.92, 1.88), (.47, .64, .56)), ('k', (0, .75, 2.12), (0, -.95, 2.16), .27, .27),
         ('e', (.27, .88, 1.78), (.23, .38, .56)), ('e', (-.27, .88, 1.78), (.23, .38, .56)), ('e', (.27, -.98, 1.72), (.25, .48, .56)), ('e', (-.27, -.98, 1.72), (.25, .48, .56)),
         ('k', (0, .98, 1.95), (0, 1.02, 2.3), .40, .34), .07, ('e', (.17, 1.44, 1.78), (.19, .15, .26)), ('e', (-.17, 1.44, 1.78), (.19, .15, .26)), ('e', (0, .0, 1.32), (.22, .75, .16))]
    # Standbein vorn
    x = o * .25
    T += [.09, ('k', (x, 1.02, 1.48), (x, 1.05, .92), .18, .105), .05, ('e', (x, 1.07, .84), (.10, .115, .13)), ('k', (x, 1.05, .80), (x, 1.02, .34), .066, .060), ('k', (x, 1.0, .72), (x, .97, .36), .035, .035), ('e', (x, 1.01, .31), (.082, .10, .085)),
          ('k', (x, 1.02, .29), (x, 1.12, .15), .068, .075), .02, ('z', (x, 1.12, .17), (x, 1.17, 0), .085, .135)]
    # erhobenes Vorderbein
    x = s * .26
    T += [.09, ('k', (x, 1.08, 1.52), (x, 1.62, 1.40), .185, .11), .05, ('e', (x, 1.70, 1.37), (.10, .125, .125)), ('k', (x, 1.70, 1.31), (x, 1.60, .88), .068, .060), ('k', (x, 1.64, 1.24), (x, 1.55, .90), .035, .035), ('e', (x, 1.585, .84), (.082, .10, .085)),
          ('k', (x, 1.58, .82), (x, 1.47, .70), .066, .072), .02, ('z', (x, 1.48, .72), (x, 1.34, .59), .083, .13)]
    # Hinterbeine in Schrittstellung
    for x, dy in ((s * .25, -schritt / 2), (o * .25, schritt)):
        T += [.12, ('k', (x * 1.05, -.98, 1.62), (x * 1.08, -.72 + dy * .35, 1.36), .30, .215), ('k', (x * 1.08, -.74 + dy * .35, 1.36), (x, -1.32 + dy * .8, .96), .20, .095), .05, ('e', (x, -1.40 + dy * .85, .93), (.085, .13, .15)), ('k', (x, -1.37 + dy * .85, .86), (x, -1.27 + dy, .36), .074, .063),
              ('k', (x, -1.45 + dy * .85, .82), (x, -1.34 + dy, .38), .036, .036), ('e', (x, -1.27 + dy, .32), (.085, .105, .09)), ('k', (x, -1.25 + dy, .30), (x, -1.15 + dy, .15), .068, .075), .02, ('z', (x, -1.15 + dy, .17), (x, -1.10 + dy, 0), .085, .135)]
    # Schweif
    k = [(0, -1.40, 2.20, .10), (0, -1.62, 2.12, .12), (0, -1.76, 1.92, .135), (.01, -1.84, 1.66, .16), (.02, -1.87, 1.38, .18), (.03, -1.87, 1.1, .17), (.04, -1.83, .84, .12), (.04, -1.76, .58, .04)]
    T += [.12] + [('k', a[:3], b[:3], a[3], b[3]) for a, b in zip(k, k[1:])]
    gurte = (((0, 1, .0), .30, .065, .035, lambda X, Y, Z: Z > 1.05), ((0, .22, 1), 2.08, .055, .035, lambda X, Y, Z: Y > .28), ((0, 1, 0), -.15, .42, .022, lambda X, Y, Z: Z > 1.9))  # Bauchgurt, Brustblatt, Decke
    return T, gurte


def kopf_an(M, ob, dreh=0., mass=.0118):
    """Setzt Kopf und Hals des Scans KAS1133-2 auf pferd(): dreh in Grad (links positiv), am Halsansatz unverändert, zum Kopf hin zunehmend"""
    def f(co, _):
        x, y, z = -(co[:, 0] - 30.7) * mass, -(co[:, 1] - 83.) * mass, co[:, 2] * mass
        w = np.radians(dreh) * np.clip(z / .9, 0, 1) ** 1.3
        c, s = np.cos(w), np.sin(w)
        return np.stack([x * c - y * s, x * s + y * c + .88, z + 1.95], 1)
    return M.forme(ob, f)


def fluegel(wurzel, seite, laenge=1.9, oeffnung=20., neigung=8.):
    """Angelegter Flügel aus einzelnen Schwungfedern, von der Schulter wurzel nach unten und außen; seite 1 rechts, -1 links"""
    T, (x, y, z) = [.03, ('k', wurzel, (wurzel[0] + seite * .30, wurzel[1] - .06, wurzel[2] + .52), .12, .15), ('k', (wurzel[0] + seite * .30, wurzel[1] - .06, wurzel[2] + .52), (wurzel[0] + seite * .62, wurzel[1] - .02, wurzel[2] + .30), .15, .09)], wurzel
    for reihe, (n, l, b, dy) in enumerate(((8, 1., .085, 0.), (8, .62, .085, .045), (7, .34, .08, .085))):
        T.append(.012)
        for i in range(n):
            u = i / (n - 1)
            ax, az = x + seite * (.14 + .46 * u), z + .56 - .28 * u ** 2
            g = math.radians(neigung + oeffnung * u)
            L = laenge * l * (.78 + .22 * math.sin(math.pi * min(1, u * .9 + .1)))
            mx, mz = ax + seite * math.sin(g) * L / 2, az - math.cos(g) * L / 2
            T.append(('e', (mx, y - .05 + dy + .012 * i, mz), (b, .035, L / 2 + .06), ('y', -seite * math.degrees(g))))
    return T


def adler(m, spann=1.25):
    """Adler mit gehobenen Schwingen, Blick nach +y, m = Fußpunkt"""
    x, y, z = m
    T = [.05, ('e', (x, y, z + .32), (.13, .12, .24)), ('k', (x, y, z + .5), (x, y + .03, z + .68), .08, .06), ('e', (x, y + .06, z + .74), (.06, .085, .06)), ('k', (x, y + .12, z + .73), (x, y + .19, z + .69), .03, .01), ('e', (x, y - .06, z + .07), (.10, .05, .16)),
         ('k', (x - .06, y, z + .12), (x - .07, y + .04, z), .035, .03), ('k', (x + .06, y, z + .12), (x + .07, y + .04, z), .035, .03)]
    for s in (-1, 1):
        arm = [(.07, .46), (.22, .56), (.36, .74), (.46, .98)]
        T += [.03] + [('k', (x + s * p[0] * spann, y - .03, z + p[1]), (x + s * q[0] * spann, y - .03, z + q[1]), .065 - .01 * i, .055 - .01 * i) for i, (p, q) in enumerate(zip(arm, arm[1:]))] + [.008]
        for i in range(13):  # Armschwingen hängen, Handschwingen fächern nach oben und außen
            u = i / 12
            k = min(2, int(u * 3))
            t = u * 3 - k
            ax, az = (arm[k][0] + (arm[k + 1][0] - arm[k][0]) * t) * spann, arm[k][1] + (arm[k + 1][1] - arm[k][1]) * t
            g, L = 172 - 160 * u ** 1.6, .30 + .22 * u
            T.append(('e', (x + s * (ax + math.sin(math.radians(g)) * L * .5), y - .05 - .006 * i, z + az + math.cos(math.radians(g)) * L * .5), (.05, .018, L * .58), ('y', s * g)))
    return T


def rad(m, r, dick=.07, speichen=8):
    """Wagenrad mit waagrechter Achse in x"""
    T = [.02, ('r', m, (1, 0, 0), r - dick, dick), ('k', (m[0] - .14, m[1], m[2]), (m[0] + .14, m[1], m[2]), .12, .12)]
    for i in range(speichen):
        a = 2 * math.pi * i / speichen + .2
        T.append(('k', m, (m[0], m[1] + math.cos(a) * (r - dick), m[2] + math.sin(a) * (r - dick)), .05, .038))
    return T


def wagen(stab=5.95):
    """Streitwagen mit Deichsel, darauf Arme, Flügel und Stab der Siegesgöttin (der Leib kommt aus dem Scan KAS252, siehe leib). Boden z = 0, Blick nach +y, Körperachse x = 0, y = 0"""
    T = [.0, ('z', (0, 0, .62), (0, 0, .72), .92, .92), ('z', (0, .02, .72), (0, .02, 2.0), .80, .92), ('r', (0, .02, 2.02), (0, 0, 1), .90, .065), ('r', (0, .02, .80), (0, 0, 1), .82, .05), ('r', (0, .02, 1.66), (0, 0, 1), .885, .03), .03]
    for i in range(10):  # Girlande am Wagenkorb
        a, b = math.pi * (i / 9 * 1.5 - .25), math.pi * ((i + 1) / 9 * 1.5 - .25)
        for q in range(3):
            u, v = a + (b - a) * q / 3, a + (b - a) * (q + 1) / 3
            T.append(('k', (math.cos(u) * .87, .02 + math.sin(u) * .87, 1.50 - .19 * math.sin(math.pi * q / 3)), (math.cos(v) * .87, .02 + math.sin(v) * .87, 1.50 - .19 * math.sin(math.pi * (q + 1) / 3)), .045, .045))
    T += [.04, ('k', (0, .7, .62), (0, 3.3, 1.25), .075, .055), ('e', (0, 3.36, 1.30), (.10, .13, .11)), ('k', (-1.05, 0, .72), (1.05, 0, .72), .06, .06)]  # Deichsel, Achse
    for s in (-1, 1):
        T += rad((s * 1.08, 0, .72), .72)
    # Göttin: rechter Arm hebt den Stab, linker hält die Zügel
    T += [.05, ('k', (.27, .02, 3.06), (.56, .16, 3.12), .115, .10), ('k', (.56, .16, 3.12), (.50, .42, 3.42), .09, .062), ('e', (.48, .46, 3.48), (.07, .075, .08)), ('k', (-.28, .04, 3.0), (-.42, .26, 2.62), .115, .095), ('k', (-.42, .26, 2.62), (-.26, .64, 2.46), .085, .06), ('e', (-.24, .70, 2.44), (.065, .08, .06))]
    T += fluegel((-.15, -.24, 3.02), -1, 2.0, 15., 3.) + fluegel((.15, -.24, 3.02), 1, 2.0, 15., 3.)
    x, y = .46, .48
    T += [.0, ('k', (x, y, 1.0), (x, y, stab - 1.72), .032, .032), .03, ('e', (x, y, stab - 1.74), (.07, .07, .09)), .0, ('r', (x, y, stab - 1.28), (0, 1, 0), .36, .062)]
    for i in range(18):  # Eichenkranz
        a = 2 * math.pi * i / 18
        T.append(('e', (x + math.cos(a) * .36, y, stab - 1.28 + math.sin(a) * .36), (.085, .075, .05), ('y', -math.degrees(a) + 55)))
    for g in range(4):  # Eisernes Kreuz: vier sich weitende Arme
        c, s = math.cos(g * math.pi / 2), math.sin(g * math.pi / 2)
        T += [.0] + [('q', (x + c * r, y, stab - 1.28 + s * r), (.05 if c else b, .02, b if c else .05), .01) for r, b in ((.06, .045), (.13, .06), (.20, .085), (.265, .115))]
    return T + adler((x, y, stab - .88), 1.3)


def leib(M, ob, mass=.0222):
    """Scan KAS252 als Leib der Siegesgöttin: aufgerichtet, ab der Hüfte (der Rest steckt im Wagen), Kopf auf 3,6 m"""
    M.schneide(ob, (0, 0, 47), (0, 0, 1))
    def f(co, _):
        x, y, z = co.T
        k = np.clip(z - 45, 0, None)
        x = x - 31. - k * .20
        return np.stack([-x * mass, -(y - 18.) * mass, (z - 130) * mass + 3.66], 1)
    return M.forme(ob, f)


def figur(punkte, vierecke, name='figur'):
    from mark_ruine import objekt
    return objekt(punkte, vierecke, name)
