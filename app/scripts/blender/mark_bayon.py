# Bayon in Angkor Thom: Außengalerie mit offenen Pfeilerreihen, innere Galerie auf hohem Sockel, darüber die Gesichtertürme und der runde Mittelturm.
# Eigene Achsen: Nord nach +y, z oben, Meter, Nullpunkt mitten im Bau. Mauern, Türme und Büchereien aus der Karte (OpenStreetMap, ODbL), Höhe des Mittelturms 43 m, übrige Höhen an Fotos gemessen
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import MalA, arbeite, boden, kanten, quaderz, rahmen, welt  # noqa: E402

MITTE = (13.44125, 103.85885)
UNTEN = -1.6
ST = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a))))
G = lambda d, b: math.exp(-d * d / (b * b))


def zufall(*k):
    t = 2166136261
    for x in k:
        t = ((t ^ (int(x) & 0xffffffff)) * 16777619) & 0xffffffff
        t ^= t >> 13
    return ((t * 2654435761) & 0xffffffff) / 4294967296.


def gesicht(u, v):
    """Grobe Form des Gesichts (Höhe in Turmbreiten), u -1..1 zwischen den Ohren, v 0 Kinn .. 1 Stirnband. Die feinen Züge stehen in der Kachel asien_bayon"""
    a = abs(u)
    h = .10 * ST(1.04, .70, a) * ST(-.08, .08, v)
    h += .055 * ST(.26, .08, a) * ST(.34, .40, v) * (1 - .6 * ST(.42, .72, v)) * (v < .76)
    h += .035 * G(v - .25, .06) * ST(.55, .35, a) + .025 * G(v - .08, .07) * G(u, .3) + .022 * G(v - .68, .035) * ST(.9, .7, a)
    h -= .022 * G(v - .56, .05) * G(a - .42, .2)
    h += .045 * ST(.79, .82, v) * ST(1.02, .97, v)
    return h


# Umriss des Turms über seiner Höhe: Anteil der Kachelhöhe -> halbe Breite
PROFIL = [(0., .90), (.05, 1.02), (.25, 1.0), (.45, .955), (.47, .93), (.535, .925), (.59, .90), (.6025, .82), (.67, .82), (.725, .785), (.735, .69), (.80, .69), (.855, .645), (.8675, .53), (.94, .52), (1., .42)]


def breit(t):
    for (a, p), (b, q) in zip(PROFIL, PROFIL[1:]):
        if t <= b:
            return p + (q - p) * (t - a) / (b - a)
    return PROFIL[-1][1]


GENAU = [([0., .11, .26, .50], [.0, .05, .14, .20, .25, .31, .38, .46, .5975, .61, .73, .74, .86, 1.]),
         ([0., .20, .50], [.0, .05, .20, .30, .45, .59, .6025, .73, .86, 1.]),
         ([0., .50], [.0, .20, .45, .60, .73, .86, 1.])]


def turm(N, x, y, z, w, h, fein, dreh=0., saat=0, stumpf=1.):
    """Gesichterturm: vier Seiten mit Gesicht, abgetreppte Ecken, darüber vier Ränge. z: Kinnhöhe, w: halbe Breite, h: Höhe der Kachel. stumpf < 1: abgebrochene Spitze"""
    mitte, hoch = GENAU[fein]
    q = [-t for t in mitte[:0:-1]] + mitte
    ecke = [(.53, .905), (.655, .895), (.67, .79), (.79, .79)] if fein == 0 else [(.54, .89), (.68, .79), (.79, .79)] if fein == 1 else [(.79, .79)]
    zug = [(-a, b, 0) for a, b in ecke[::-1]] + [(t, 1., 1) for t in q] + [(a, b, 0) for a, b in ecke]
    hoch = [t for t in hoch if t < stumpf] + [stumpf]
    c, s = math.cos(dreh), math.sin(dreh)
    for k in range(4):
        nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
        R = []
        for i, t in enumerate(hoch):
            b0 = breit(t) * w
            zeile = []
            for j, (a, n, mit) in enumerate(zug):
                b = b0
                d = gesicht(a / .497, (t - .05) / .40) * .9 if mit and t < .47 else (.04 if mit else 0.)
                rand = j in (0, len(zug) - 1)
                r = 0. if rand else (zufall(saat, k, i, j) - .5) * (.03 if t < .47 else .055)
                if rand:  # Kanten ausgefranst: beide Nachbarseiten rechnen mit derselben Zahl
                    b *= 1. + (zufall(saat, i, (k + (j > 0)) % 4, 8) - .5) * (.05 if t < .47 else .14)
                e = (n + d + r) * b
                zz = z + t * h + (0. if t < .5 else (zufall(saat, i, 0 if rand else j, 3 if rand else k) - .5) * (.12 if t < .99 else .30 * w / 2.5))
                X, Y = nx * e - ny * a * b, ny * e + nx * a * b
                zeile.append(((x + X * c - Y * s, y + X * s + Y * c, zz), (.5 + a / 1.74, t)))
            R.append(zeile)
        for u, o in zip(R, R[1:]):
            for j in range(len(zug) - 1):
                p = (u[j], u[j + 1], o[j + 1], o[j])
                N.flaeche([e[0] for e in p], 'gesicht', uv=[e[1] for e in p])
        o = R[-1]  # Deckel
        N.flaeche([e[0] for e in o] + [(x, y, z + stumpf * h + .25)], 'block')
    if stumpf == 1. and fein < 2:
        N.dreh([(w * .30, z + h - .2), (w * .33, z + h + .35), (w * .17, z + h + .6), (w * .12, z + h + 1.1), (0., z + h + 1.2)], 'block', n=8, mitte=(x, y), zu=False)


def leib(N, x, y, z0, z1, w, st, tore=True):
    """Unterbau des Turms: Kreuzbau mit vier Türen, darüber gestaffelte Giebel"""
    t = w * .92
    N.quader(x - t, y - t, z0, x + t, y + t, z1, 'block', 'uo')
    for k in range(4 if tore else 0):
        nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
        F = (x + nx * t, y + ny * t, nx, ny)
        b, H = w * .56, (z1 - z0)
        quaderz(N, F, -b, b, 0., w * .36, z0, z0 + H * .66, 'block', 'uh')
        v = w * .36
        P = lambda u, z, d=0.: (F[0] - ny * u + nx * (v + d), F[1] + nx * u + ny * (v + d), z)
        if st < 2:  # Spitzgiebel mit Falz, dunkle Tür dazwischen
            g0, g1 = z0 + H * .60, z1 + w * .10
            N.flaeche([P(-b * 1.08, g0, .12), P(b * 1.08, g0, .12), P(b * .86, g0 + (g1 - g0) * .55, .12), P(0., g1, .12), P(-b * .86, g0 + (g1 - g0) * .55, .12)], 'block')
            R = [P(b * 1.08, g0, .12), P(b * .86, g0 + (g1 - g0) * .55, .12), P(0., g1, .12), P(-b * .86, g0 + (g1 - g0) * .55, .12), P(-b * 1.08, g0, .12)]
            for p, q in zip(R, R[1:]):
                N.flaeche([p, (p[0] - nx * (v + .1), p[1] - ny * (v + .1), p[2]), (q[0] - nx * (v + .1), q[1] - ny * (v + .1), q[2]), q], 'block')
        N.flaeche([P(-b * .42, z0 + .1, .02), P(b * .42, z0 + .1, .02), P(b * .42, z0 + H * .52, .02), P(-b * .42, z0 + H * .52, .02)], 'dunkel')


def sockel(N, ring, z0, z1, st, stufen=2, aus=.5):
    """Umlaufender Sockel in Stufen mit vorstehenden Wülsten. ring gegen den Uhrzeigersinn, oberer Rand"""
    h = (z1 - z0) / stufen
    for i in range(stufen):
        fein = st == 0 and i == stufen - 1  # Wülste nur an der obersten Stufe
        e = aus * (stufen - 1 - i)
        for a, b in kanten(ring):
            F, L = rahmen(a, b)
            z = z0 + i * h
            quaderz(N, F, -L / 2 - e, L / 2 + e, -.6, e, z - (.0 if i else 0.), z + h, 'block', 'uh')
            if fein:
                quaderz(N, F, -L / 2 - e - .18, L / 2 + e + .18, -.1, e + .18, z + h * .10, z + h * .32, 'block', 'h')
                quaderz(N, F, -L / 2 - e - .16, L / 2 + e + .16, -.1, e + .16, z + h - .30, z + h + .03, 'block', 'h')


def pfeiler(N, F, L, v, z0, h, st, abstand=2.8, d=.24, fehlt=.0, saat=0, balken=True):
    """Pfeilerreihe; einzelne Pfeiler und Balken fehlen"""
    n = max(1, round(L / (abstand * (1, 1, 2)[st])))
    steht = []
    for i in range(n + 1):
        u = -L / 2 + L * i / n
        da = zufall(saat, i, 1) >= fehlt
        k = h * (1. if da else .25 + .5 * zufall(saat, i, 2))
        quaderz(N, F, u - d, u + d, v - d, v + d, z0, z0 + k, 'pfeiler', 'u' if k < h or not balken else 'uo')
        if st == 0 and da:
            quaderz(N, F, u - d - .09, u + d + .09, v - d - .09, v + d + .09, z0 + h - .28, z0 + h, 'pfeiler', 'oh')
        steht.append(da)
    for i in range(n if balken else 0):
        if steht[i] and steht[i + 1] and not (i and steht[i - 1]):  # ein Balken über alle Pfeiler, die nebeneinander stehen
            j = i + 1
            while j < n and steht[j + 1]:
                j += 1
            quaderz(N, F, -L / 2 + L * i / n - .1, -L / 2 + L * j / n + .1, v - .3, v + .3, z0 + h, z0 + h + .55, 'block', '')


def gewoelbe(N, F, L, v0, v1, z, h, st, saat=0):
    """Kragsteindach: gebogener Mantel mit Rippen, First gebrochen"""
    m = (5, 3, 2)[st]
    c, r = (v0 + v1) / 2, abs(v1 - v0) / 2
    P = lambda u, v, z_: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z_)
    q = [(c + r * math.cos(math.pi * k / (2 * m)), z + h * math.sin(math.pi * k / (2 * m)) ** .8) for k in range(m + 1)] + [(c - r * math.cos(math.pi * k / (2 * m)), z + h * math.sin(math.pi * k / (2 * m)) ** .8) for k in range(m - 1, -1, -1)]
    s = [0.]
    for (a, b), (e, f) in zip(q, q[1:]):
        s.append(s[-1] + math.dist((a, b), (e, f)))
    for i, ((a, b), (e, f)) in enumerate(zip(q, q[1:])):
        N.flaeche([P(-L / 2, a, b), P(L / 2, a, b), P(L / 2, e, f), P(-L / 2, e, f)], 'rippen', uv=[(0., s[i] / 3.2), (L / 3.2, s[i] / 3.2), (L / 3.2, s[i + 1] / 3.2), (0., s[i + 1] / 3.2)])
    for e in (-1, 1):  # Stirnseiten
        f = [P(e * L / 2, a, b) for a, b in q]
        N.flaeche(f if e < 0 else f[::-1], 'block')


# Außengalerie: Mauerzüge aus der Karte, die Lücken sind die vier Torbauten
AUSSEN = (-52., -58., 67., 52.3)
INNEN = (-31., -35., 40., 27.5)  # innere Galerie
HAUPT = (.4, -4.2)
# Gesichtertürme: x, y, halbe Breite, Kinnhöhe, Kachelhöhe, stumpf. Die ersten sieben stehen so in der Karte
OBEN = [(.5, 13.3, 2.7, 15.5, 8.2, 1.), (17.7, -3.9, 2.9, 16.5, 8.6, 1.), (.2, -22.7, 2.8, 15.5, 8.2, 1.), (-18.9, -3.5, 3.1, 15.8, 8.8, 1.), (28.5, -3.5, 2.7, 13.5, 8.2, 1.), (16.7, 6.6, 2.1, 13.2, 6.6, .9), (19.1, -14.4, 2.1, 13.2, 6.6, 1.),
        (-14.5, 8.6, 2.2, 13.2, 6.8, 1.), (-14.5, -16.6, 2.2, 13.2, 6.8, .88)]
RAND = [(-31., -35.), (-31., -19.5), (-31., -3.6), (-31., 12.), (-31., 27.5), (-13., 27.5), (4.5, 27.5), (22., 27.5), (40., 27.5), (40., 12.), (40., -3.6), (40., -19.5), (40., -35.), (22., -35.), (4.5, -35.), (-13., -35.)]


def mittelturm(N, st):
    """Runder Mittelturm: unten ein Kranz aus Kapellen, darüber der verwitterte Schaft aus senkrechten Rippen, oben ausgefranst. Spitze 43 m über dem Boden"""
    x, y = HAUPT
    n = (40, 24, 16)[st]
    grob = [(9., 9.6, 1.0), (17.4, 9.6, 1.1), (18., 8.7, 1.3), (22.6, 8.0, 1.3), (23.2, 6.6, 1.2), (27.4, 6.0, 1.1), (28., 4.9, .9), (32.6, 4.5, .9), (33., 3.9, .8), (37., 3.5, .8), (37.4, 2.8, .6), (41., 2.3, .7), (43., 1.5, .5)]
    ringe = []  # in Steinlagen auflösen, jede Lage springt ein wenig vor oder zurück
    for (z, r, d), (z_, r_, d_) in zip(grob, grob[1:]):
        k = max(1, round((z_ - z) / (1.15, 2.4, 9.)[st]))
        for i in range(k):
            a = i / k
            ringe.append((z + (z_ - z) * a, r + (r_ - r) * a + ((zufall(z * 10, i, 4) - .5) * .35 if i else 0.), d + (d_ - d) * a))
    ringe.append(grob[-1])
    R = []
    for i, (z, r, tief) in enumerate(ringe):
        zeile = []
        for k in range(n):
            w = 2 * math.pi * k / n
            p = abs(math.sin(4 * w))  # acht Kapellen, dazwischen Kehlen
            e = r - tief * (1. if p < .30 else .45 if p < .62 else 0.) + (zufall(i // 3, k, 9) - .5) * .5 + (zufall(i, k, 2) - .5) * .22
            zz = z + (zufall(i, k, 5) - .5) * (.35 if i < len(ringe) - 1 else 2.2)
            zeile.append((x + e * math.cos(w), y + e * math.sin(w), zz))
        R.append(zeile)
    for i, (u, o) in enumerate(zip(R, R[1:])):
        for k in range(n):
            j = (k + 1) % n
            N.flaeche([u[k], u[j], o[j], o[k]], 'schaft')
    N.flaeche(R[-1], 'block')
    for k in range(8):  # Gesichter am Kapellenkranz, kleine Türme zwischen Sockel und Schaft
        w = math.pi / 4 * k
        a, b = x + 7.7 * math.cos(w), y + 7.7 * math.sin(w)
        turm(N, a, b, (17.3, 16.4)[k % 2], (2.5, 2.1)[k % 2], (8.2, 6.8)[k % 2], 2 if st or k % 2 == 0 else 1, dreh=w - math.pi / 2 if k % 2 else 0., saat=60 + k)
        if st < 2:  # hohe dunkle Türöffnung
            c, s, e = math.cos(w), math.sin(w), 9.75
            N.flaeche([(x + e * c + s * .75, y + e * s - c * .75, 11.6), (x + e * c - s * .75, y + e * s + c * .75, 11.6), (x + e * c - s * .75, y + e * s + c * .75, 15.2), (x + e * c + s * .75, y + e * s - c * .75, 15.2)], 'dunkel')


def _bayon(M, st):
    N = M.netz('bayon%d' % st)
    x0, y0, x1, y1 = AUSSEN
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    # Außengalerie: Sockel, Rückwand mit Reliefs, zwei Pfeilerreihen davor
    sockel(N, [(x0 - 2.6, y0 - 2.6), (x1 + 2.6, y0 - 2.6), (x1 + 2.6, y1 + 2.6), (x0 - 2.6, y1 + 2.6)], UNTEN, 1.5, st, (3, 2, 1)[st], .55)
    N.flaeche([(x0 - 2.6, y0 - 2.6, 1.5), (x1 + 2.6, y0 - 2.6, 1.5), (x1 + 2.6, y1 + 2.6, 1.5), (x0 - 2.6, y1 + 2.6, 1.5)], 'platten')
    tore = [(4.3, y0), (x1, 0.), (6.6, y1), (x0, -3.4)]
    for i, (a, b) in enumerate(kanten(ring)):
        F, L = rahmen(a, b)
        m = tore[i]
        u = (m[0] - F[0]) * -F[3] + (m[1] - F[1]) * F[2]
        for p, q in ((-L / 2, u - 6.), (u + 6., L / 2)):
            Q = (F[0] - F[3] * (p + q) / 2, F[1] + F[2] * (p + q) / 2, F[2], F[3])
            l = q - p
            quaderz(N, Q, -l / 2, l / 2, -5.2, -4.5, 1.5, 5.0, 'relief', 'u')
            pfeiler(N, Q, l, 0., 1.5, 3.0, st, saat=i * 10 + (p > 0), fehlt=.13)
            if st < 2:
                pfeiler(N, Q, l, -2.3, 1.5, 3.3, max(st, 1), saat=i * 10 + 5 + (p > 0), fehlt=.18, balken=False)
        # Torbau: Kreuzbau mit eingestürztem Oberteil
        T = (F[0] - F[3] * u - F[2] * 2.4, F[1] + F[2] * u - F[3] * 2.4, F[2], F[3])
        quaderz(N, T, -4.6, 4.6, -4., 1.6, 1.5, 6.4, 'block', 'u')
        quaderz(N, T, -2.6, 2.6, -6., 4.4, 1.5, 7.4, 'block', 'u')
        quaderz(N, T, -2.1, 2.0, -3.4, 2.0, 7.4, 9.0, 'block', 'u')
        quaderz(N, T, -1.1, 1.1, 4.4, 4.44, 1.6, 4.6, 'dunkel', 'huo')
        for k in range(5 if st == 0 else 2):  # Treppe
            h = 3.1 * (k + 1) / (5 if st == 0 else 2)
            quaderz(N, T, -2.4, 2.4, 4., 9. - k * (.7 if st == 0 else 1.7), UNTEN, UNTEN + h, 'platten', 'uh')
    for x, y in ring:  # Eckbauten
        sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
        N.quader(x - 2.6 - 2.2 * sx, y - 2.6 - 2.2 * sy, 1.5, x + 2.6 - 2.2 * sx, y + 2.6 - 2.2 * sy, 6.6, 'block', 'u')
        N.quader(x - 1.7 - 2.2 * sx, y - 1.7 - 2.2 * sy, 6.6, x + 1.7 - 2.2 * sx, y + 1.7 - 2.2 * sy, 8.2, 'block', 'u')
    # innere Galerie auf hohem Sockel, Dach als gerippter Mantel, davor die niedrigere Halbgalerie
    a0, b0, a1, b1 = INNEN
    ri = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    weit = lambda e: [(a0 - e, b0 - e), (a1 + e, b0 - e), (a1 + e, b1 + e), (a0 - e, b1 + e)]
    sockel(N, weit(4.4), 1.5, 4.2, st, (2, 2, 1)[st], .45)
    N.flaeche([(*p, 4.2) for p in weit(4.4)], 'platten')
    for i, (a, b) in enumerate(kanten(ri)):
        F, L = rahmen(a, b)
        pfeiler(N, F, L + 5.4, 3.4, 4.2, 2.5, st, abstand=2.4, saat=70 + i, fehlt=.04)
        quaderz(N, F, -L / 2 - 1.2, L / 2 + 1.2, -1.2, 1.2, 4.2, 8.3, 'relief', 'u')
        gewoelbe(N, F, L + 6., 1.0, 4.1, 7.2, 1.5, max(st, 1))
        gewoelbe(N, F, L + 2.4, -1.6, 1.6, 8.3, 2.0, st)
    # oberer Umgang, auf dem Türme und Mittelturm stehen
    sockel(N, [(-24., -28.5), (33., -28.5), (33., 20.5), (-24., 20.5)], 4.2, 9.2, st, (3, 2, 1)[st], .5)
    N.flaeche([(-24., -28.5, 9.2), (33., -28.5, 9.2), (33., 20.5, 9.2), (-24., 20.5, 9.2)], 'platten')
    for k, (x, y, w, z, h, s) in enumerate(OBEN):
        leib(N, x, y, 9.2, z, w, st, k < 5)
        turm(N, x, y, z, w, h, 2 if st else 1 if k > 4 or k == 3 else 0, saat=k, stumpf=s)
    for k, (x, y) in enumerate(RAND):
        ecke, tor = k in (0, 4, 8, 12), k in (2, 6, 10, 14)
        w, z, h = (2.75, 11.8, 8.4) if tor else (2.5, 11.0, 7.6) if ecke else (2.25, 10.4, 7.0)
        leib(N, x, y, 4.2, z, w, st, ecke or tor)
        turm(N, x, y, z, w, h, 2 if st or k < 5 else 0 if tor else 1, saat=20 + k, stumpf=(1., 1., 1., .86, 1., .8, 1.)[k % 7])
    mittelturm(N, st)
    # die beiden Büchereien im Osten
    for bx0, by0, bx1, by1 in ((49.5, -44.1, 63.6, -35.), (45.2, 38., 60., 47.6)):
        q = lambda e: [(bx0 + e, by0 + e), (bx1 - e, by0 + e), (bx1 - e, by1 - e), (bx0 + e, by1 - e)]
        sockel(N, q(1.), 1.5, 6.2, st, (3, 2, 1)[st], .45)
        N.flaeche([(*p, 6.2) for p in q(1.)], 'platten')
        N.quader(bx0 + 2.6, by0 + 2.2, 6.2, bx1 - 2.6, by1 - 2.2, 9.6, 'block', 'u')
        if st < 2:
            for e, f in ((bx0 + 1.6, by0 + 2.6), (bx0 + 1.6, by1 - 2.6), (bx1 - 1.6, by0 + 2.6), (bx1 - 1.6, by1 - 2.6)):
                N.quader(e - .28, f - .28, 6.2, e + .28, f + .28, 9.4, 'pfeiler', 'u')
    return N


def bayon(lib, aus):
    M = MalA('bayon', lib, aus, name='Bayon', gross=3.5, atlas=(2048, 1024, 512), orm=True)
    M.winkel = 42.
    S = dict(schmutz=.45, var=.12, streifen=.35, patina=.18, kante=0., dreck=(.045, .040, .034), dichte=.45)
    M.foto('gesicht', 'asien_bayon', 1., hell=.20, farbe=(1.05, 1., .92), bild=True, rau=1., schmutz=.30, var=.10, streifen=.30, patina=.10, kante=0., dreck=(.045, .040, .034), dichte=.9)
    M.foto('block', 'large_sandstone_blocks_01', 2.6, einfarbig=True, hell=.20, farbe=(1.08, 1., .88), **S)
    M.foto('schaft', 'large_sandstone_blocks_01', 3.4, einfarbig=True, hell=.21, farbe=(1.06, 1., .90), **S)
    M.foto('relief', 'large_sandstone_blocks_01', 2.6, einfarbig=True, hell=.17, farbe=(1.12, 1., .84), **S)
    M.foto('pfeiler', 'old_sandstone_02', 2.4, einfarbig=True, hell=.22, farbe=(1.06, 1., .90), **S)
    M.foto('platten', 'large_sandstone_blocks_01', 3.2, einfarbig=True, hell=.25, farbe=(1.14, 1., .80), **S)
    M.foto('rippen', 'asien_kawara8', 3.2, einfarbig=True, hell=.15, farbe=(1.16, 1., .84), **S)
    M.farbton('dunkel', (.018, .016, .014), rau=.95, schmutz=0., var=0., streifen=0., kante=0., dichte=.2)
    for st in (0, 1, 2):
        M.stufe(st, _bayon(M, st), kaefig=(.25, .5, 1.2)[st])
    w = welt(*MITTE, 0.)
    M.fertig(*MITTE, wikidata='Q654024', name_lokal='ប្រាសាទបាយ័ន', deckt=['bayon'], sicht=2500, ao=.85, **boden(w, ((-55, -61), (70, -61), (70, 55), (-55, 55)), 42., 2., 14.), grund=[w(*p) for p in ((-56, -62), (71, -62), (71, 56), (-56, 56))])


ALLE = {'bayon': bayon}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
