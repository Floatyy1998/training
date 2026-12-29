# Bautyp arkade: überdachte Ladenstraße, ein Joch von 5 m Weglänge. Joch an Joch entlang des Wegs gestellt ergibt die Halle, an beide Enden kommt ein Tor.
# Japan nach Fotos von Tenjinbashisuji, Shinsaibashisuji (Osaka) und Endōji (Nagoya), Tor der Miyuki-dōri nach Himeji, Korea nach dem Tongin-Markt in Seoul.
# Achsen: x quer zum Weg, y Wegrichtung, z oben; Mitte des Jochs im Ursprung. Das Dach ist durchscheinend: Material mit saum, dessen v überall gleich bleibt, dadurch wirft es auch keinen Schatten.
# Aufruf: blender -b --factory-startup -P typ_arkade.py -- <Texturensammlung> <Ausgabeordner> [Funktion]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import MalA, arbeite, bildfeld  # noqa: E402

L = 5.
V = lambda px: 1 - px / 2048  # Bildzeile von oben -> v
FELD = lambda x, y, b, h: (x / 2048 + .001, (x + b) / 2048 - .001, V(y + h) + .001, V(y) - .001)
LEUCHT, FAHNE, LAMPION = lambda i: FELD(i * 256, 0, 256, 320), lambda i: FELD(i * 256, 320, 256, 512), lambda i: (i * .25, i * .25 + .25, V(1216), V(832))
RUND, NAME = lambda i: FELD(1536 + i % 4 * 128, 832 + i // 4 * 128, 128, 128), lambda i: FELD(i * 512, 1728, 512, 320)
TAFEL = lambda i, korea: FELD(i % 4 * 512, (1472 if korea else 1216) + i // 4 * 128, 512, 128)


def lauf(N, pts, y0, y1, mat, **kw):
    """Zieht eine Linie aus (x, z) entlang des Wegs; außen ist links der Zeichenrichtung"""
    for (a, b), (c, d) in zip(pts, pts[1:]):
        N.flaeche([(a, y0, b), (c, y0, d), (c, y1, d), (a, y1, b)], mat, **kw)


def deckel(N, pts, mat):
    """Schließt ein gezogenes Profil an beiden Enden des Jochs. pts: geschlossene Linie wie bei lauf(), ohne den doppelten Schlusspunkt"""
    N.flaeche([(x, -L / 2, z) for x, z in pts[::-1]], mat)
    N.flaeche([(x, L / 2, z) for x, z in pts], mat)


def stab(N, x, y, z0, z1, r, n, mat):
    for k in range(n):
        a, b = 2 * math.pi * (k + .5) / n, 2 * math.pi * (k + 1.5) / n
        N.flaeche([(x + r * math.cos(t), y + r * math.sin(t), z) for t, z in ((a, z0), (b, z0), (b, z1), (a, z1))], mat)


def kurve(a, h, z0, n, spitz=0.):
    """Bogenlinie von links nach rechts; spitz: hebt den Scheitel zum Spitzbogen"""
    p = [math.pi * (1 - k / n) for k in range(n + 1)]
    return [(a * math.cos(t), z0 + h * math.sin(t) * (1 - spitz) + spitz * h * (1 - abs(math.cos(t)))) for t in p]


def tonne(N, st, a, h, z0, spitz=0., rippen=4, pfetten=5, dick=.16, breit=.09, mat='stahl'):
    n = (12, 6, 4)[st]
    K = kurve(a, h, z0, n, spitz)
    for k, ((x0, u0), (x1, u1)) in enumerate(zip(K, K[1:])):  # Haut: oben und unten eigene Flächen; die Unterseite bekommt das Licht des Himmels, weil es durchscheint
        uv = [(0, 1.8 + k * .05), (0, 1.85 + k * .05), (2.5, 1.85 + k * .05), (2.5, 1.8 + k * .05)]
        o = [(x0, -L / 2, u0), (x1, -L / 2, u1), (x1, L / 2, u1), (x0, L / 2, u0)]
        N.flaeche(o, 'haut', uv=uv)
        N.flaeche([(x * .99, y, z - .025) for x, y, z in o[::-1]], 'hautinnen', uv=uv[::-1], norm=(0, 0, 1))  # etwas tiefer: zwei Flächen auf denselben Punkten fasst Blender zu einer zusammen
    if st == 2:
        return
    I = kurve(a - dick, h - dick, z0, n, spitz)
    for r in range(rippen if st == 0 else 2):
        y = L * ((r + .5) / (rippen if st == 0 else 2) - .5)
        ya, yb = y - breit / 2, y + breit / 2
        for (p, q), (s, t) in zip(zip(K, K[1:]), zip(I, I[1:])):
            N.flaeche([(s[0], ya, s[1]), (t[0], ya, t[1]), (q[0], ya, q[1]), (p[0], ya, p[1])], mat)
            N.flaeche([(t[0], yb, t[1]), (s[0], yb, s[1]), (p[0], yb, p[1]), (q[0], yb, q[1])], mat)
            N.flaeche([(t[0], ya, t[1]), (s[0], ya, s[1]), (s[0], yb, s[1]), (t[0], yb, t[1])], mat)
    if st == 0:
        for k in range(1, pfetten + 1):  # Längsstäbe unter der Haut
            t = math.pi * k / (pfetten + 1)
            f = lambda q: (q * a * math.cos(t), z0 + q * h * (math.sin(t) * (1 - spitz) + spitz * (1 - abs(math.cos(t)))))
            (x, z), w = f(.985), .03
            lauf(N, [(x + w, z), (x + w, z - .06), (x - w, z - .06), (x - w, z)], -L / 2, L / 2, mat)


def rinne(N, st, xi, xa, z, h, bauch, mat='blech'):
    """Kasten zwischen Tonne und Hauswand mit rundem Bauch zur Straße, beide Seiten"""
    m = (5, 2, 1)[st]
    bogen = [(xi + bauch * (1 + math.cos(math.pi * k / m)) / 2, z - bauch * .5 * math.sin(math.pi * k / m)) for k in range(m + 1)] if bauch else [(xi, z)]
    P = [(xa, z)] + bogen + [(xi, z + h), (xa, z + h + .15), (xa, z)]
    if st == 2:
        P = [(xa, z), (xi, z), (xi, z + h), (xa, z + h + .15), (xa, z)]
    lauf(N, P, -L / 2, L / 2, mat)
    lauf(N, [(-x, w) for x, w in P[::-1]], -L / 2, L / 2, mat)


def schild(N, x, y, z0, b, h, uv, st, seil=0., d=.10, mat='rahmen'):
    """Hängeschild quer zum Weg, von beiden Seiten lesbar"""
    N.quader(x - b / 2, y - d / 2, z0, x + b / 2, y + d / 2, z0 + h, mat, ohne='sn')
    bildfeld(N, [(x - b / 2, y - d / 2, z0), (x + b / 2, y - d / 2, z0), (x + b / 2, y - d / 2, z0 + h), (x - b / 2, y - d / 2, z0 + h)], 'schrift', uv)
    bildfeld(N, [(x + b / 2, y + d / 2, z0), (x - b / 2, y + d / 2, z0), (x - b / 2, y + d / 2, z0 + h), (x + b / 2, y + d / 2, z0 + h)], 'schrift', uv)
    if seil and st == 0:
        for s in (-.32, .32):
            N.quader(x + s * b - .012, y - .012, z0 + h, x + s * b + .012, y + .012, z0 + h + seil, 'dunkel', ohne='uo')


def tafeln(N, st, x, z, b, h, nr, korea=False):
    """Ladentafeln längs der Häuser unter dem Dachrand, zwei je Seite; Schauseite zur Straße"""
    for s in (-1, 1):
        for k, y in enumerate((-L / 4, L / 4)):
            i = nr[(k if s < 0 else k + 2) % len(nr)]
            X = s * x
            q = [(X, y + s * b / 2, z), (X, y - s * b / 2, z), (X, y - s * b / 2, z + h), (X, y + s * b / 2, z + h)] if s > 0 else [(X, y - b / 2, z), (X, y + b / 2, z), (X, y + b / 2, z + h), (X, y - b / 2, z + h)]
            bildfeld(N, q, 'schrift', TAFEL(i, korea))
            if st < 2:
                N.quader(min(X, X + s * .14), y - b / 2, z, max(X, X + s * .14), y + b / 2, z + h, 'rahmen', ohne='w' if s > 0 else 'e')


def lampion(N, x, y, z, r, h, st, bild):
    n, uv = (12, 7)[st], LAMPION(bild)
    P = [(.55, 0), (.93, .16), (1., .5), (.93, .84), (.55, 1)] if st == 0 else [(.6, 0), (1., .5), (.6, 1)]
    for (r0, a), (r1, b) in zip(P, P[1:]):
        for k in range(n):
            t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            u0, u1 = uv[0] + (uv[1] - uv[0]) * k / n, uv[0] + (uv[1] - uv[0]) * (k + 1) / n
            va, vb = uv[2] + (uv[3] - uv[2]) * a, uv[2] + (uv[3] - uv[2]) * b
            N.flaeche([(x + r * r0 * math.cos(t0), y + r * r0 * math.sin(t0), z + h * a), (x + r * r0 * math.cos(t1), y + r * r0 * math.sin(t1), z + h * a),
                       (x + r * r1 * math.cos(t1), y + r * r1 * math.sin(t1), z + h * b), (x + r * r1 * math.cos(t0), y + r * r1 * math.sin(t0), z + h * b)], 'schrift', uv=[(u0, va), (u1, va), (u1, vb), (u0, vb)])
    if st == 0:
        N.quader(x - .01, y - .01, z + h, x + .01, y + .01, z + h + .16, 'dunkel', ohne='uo')
        N.flaeche([(x + r * .55 * math.cos(-2 * math.pi * k / 6), y + r * .55 * math.sin(-2 * math.pi * k / 6), z) for k in range(6)], 'dunkel')


def _japan(M, st, laterne=False):
    N = M.netz('arkade_japan%d%d' % (laterne, st))
    tonne(N, st, 2.55, 1.75, 6.5)
    rinne(N, st, 2.5, 3.95, 6.15, .40, .62)
    for s in (-1, 1):  # Stütze mit Sockel
        x = s * 3.62
        N.quader(x - .11, -.11, -1.2, x + .11, .11, 6.15, 'stahl', ohne='uo')
        if st == 0:
            N.quader(x - .15, -.15, -1.2, x + .15, .15, .45, 'sockel', ohne='u')
            N.quader(min(x, x - s * .9), -.04, 5.72, max(x, x - s * .9), .04, 5.84, 'stahl', ohne='')  # Ausleger
            N.quader(x - .06, -L / 2, 5.36, x + .06, L / 2, 5.46, 'stahl', ohne='ns')
            N.quader(x - .06, -L / 2, 4.48, x + .06, L / 2, 4.56, 'stahl', ohne='ns')
    tafeln(N, st, 3.48, 4.60, 2.2, .55, (4, 1, 2, 7) if laterne else (0, 5, 3, 6))
    if st == 2:
        return N
    for i, (x, y) in enumerate(((-2.95, -1.5), (2.95, -1.0), (-2.95, 1.0), (2.95, 1.5))):
        schild(N, x, y, 4.72, .74, .925, LEUCHT((i * 3 + (4 if laterne else 0)) % 8), st, .55)
    for s in (-1, 1):  # Fahnen an der Stütze
        x = s * 3.10
        for r in (1, -1):
            q = [(x - r * .29, -r * .012, 3.42), (x + r * .29, -r * .012, 3.42), (x + r * .29, -r * .012, 4.58), (x - r * .29, -r * .012, 4.58)]
            bildfeld(N, q, 'schrift', FAHNE((2 if s < 0 else 4) if laterne else 0))
        if st == 0:
            N.quader(min(x - s * .32, x + s * .42), -.015, 4.58, max(x - s * .32, x + s * .42), .015, 4.61, 'dunkel', ohne='')
    if laterne:
        N.quader(-2.75, .27, 5.98, 2.75, .33, 6.05, 'dunkel', ohne='')
        for k in range(7):
            lampion(N, (k - 3) * .72, .3, 5.28, .215, .56, st, k % 3)
    elif st == 0:  # Glockenlampen am First
        N.quader(-.015, -.015, 7.05, .015, .015, 8.2, 'dunkel', ohne='u')
        for s in (-1, 1):
            N.quader(min(0, s * .42), -.015, 7.05, max(0, s * .42), .015, 7.08, 'dunkel', ohne='')
            for k in range(8):
                a, b = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
                N.flaeche([(s * .42 + r * math.cos(t), r * math.sin(t), z) for t, r, z in ((a, .17, 6.72), (b, .17, 6.72), (b, .06, 7.05), (a, .06, 7.05))], 'lampe')
            N.flaeche([(s * .42 + .16 * math.cos(-math.pi * k / 4), .16 * math.sin(-math.pi * k / 4), 6.73) for k in range(8)], 'lampe')
    return N


def _korea(M, st):
    N = M.netz('arkade_korea%d' % st)
    tonne(N, st, 2.45, 2.15, 5.35, spitz=.35, rippen=3, pfetten=7, dick=.20, breit=.10)
    rinne(N, st, 2.4, 3.15, 5.05, .34, 0.)
    n = (10, 6, 4)[st]
    for s in (-1, 1):
        stab(N, s * 2.86, 0, -1.2, 5.05, .10, n, 'stahl')
        X = s * 2.72  # weißes Blechband über den Läden
        q = [(X, s * L / 2, 3.62), (X, -s * L / 2, 3.62), (X, -s * L / 2, 5.05), (X, s * L / 2, 5.05)]
        N.flaeche(q, 'blech')
        N.flaeche([(x + s * .02, y, z) for x, y, z in q[::-1]], 'blech')
    tafeln(N, st, 2.66, 3.74, 2.3, .575, (0, 1, 3, 2), True)
    if st == 2:
        return N
    for i, (x, y) in enumerate(((-2.2, -1.6), (2.2, -1.1), (-2.2, .9), (2.2, 1.4))):  # runde Hängeschilder
        uv, r, m = RUND(i * 3 % 8), .33, (14, 8)[st]
        for v in (1, -1):
            p = [(math.cos(2 * math.pi * k / m), math.sin(2 * math.pi * k / m)) for k in range(m)]
            N.flaeche([(x + v * r * a, y - v * .04, 4.62 + r * b) for a, b in p], 'schrift', uv=[(uv[0] + (uv[1] - uv[0]) * (.5 + .46 * a), uv[2] + (uv[3] - uv[2]) * (.5 + .46 * b)) for a, b in p])
            if v > 0:
                for (a, b), (c, d) in zip(p, p[1:] + p[:1]):
                    N.flaeche([(x + r * a, y - .04, 4.62 + r * b), (x + r * a, y + .04, 4.62 + r * b), (x + r * c, y + .04, 4.62 + r * d), (x + r * c, y - .04, 4.62 + r * d)], 'rahmen')
        if st == 0:
            N.quader(x - .012, y - .012, 4.95, x + .012, y + .012, 5.6, 'dunkel', ohne='uo')
    for s in (-1, 1):  # Fahne an der Stütze, Kegellampen
        x = s * 2.42
        for r in (1, -1):
            bildfeld(N, [(x - r * .25, -r * .012, 2.95), (x + r * .25, -r * .012, 2.95), (x + r * .25, -r * .012, 3.95), (x - r * .25, -r * .012, 3.95)], 'schrift', FAHNE(5 if s < 0 else 6))
        if st == 0:
            for y in (-1.9, -.6, .6, 1.9):
                for k in range(8):
                    a, b = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
                    for d in (1, -1):
                        q = [(x + r * math.cos(t), y + r * math.sin(t), z) for t, r, z in ((a, .20, 3.18), (b, .20, 3.18), (b, .03, 3.42), (a, .03, 3.42))]
                        N.flaeche(q[::d], 'dunkel' if d > 0 else 'lampe')
                N.quader(x - .01, y - .01, 3.42, x + .01, y + .01, 5.1, 'dunkel', ohne='uo')
    return N


def beidseitig(N, x0, x1, z0, z1, d, mat, uv=None):
    for r in (1, -1):
        a, b = (x0, x1) if r > 0 else (x1, x0)
        q = [(a, -r * d, z0), (b, -r * d, z0), (b, -r * d, z1), (a, -r * d, z1)]
        bildfeld(N, q, mat, uv) if uv else N.flaeche(q, mat)


def bogenfeld(N, a, h, z0, oben, d, n, mat, laib):
    """Platte mit Bogenöffnung: das Feld über dem Bogen, vorn und hinten, dazu die Laibung"""
    K = kurve(a, h, z0, n)
    for (x0, u0), (x1, u1) in zip(K, K[1:]):
        N.flaeche([(x0, -d, u0), (x1, -d, u1), (x1, -d, oben), (x0, -d, oben)], mat)
        N.flaeche([(x1, d, u1), (x0, d, u0), (x0, d, oben), (x1, d, oben)], mat)
        N.flaeche([(x1, -d, u1), (x0, -d, u0), (x0, d, u0), (x1, d, u1)], laib)


def _tor(M, st, korea=False):
    """Eingang: Stahlrahmen mit Bogen und Lochblechfeldern, darüber die Namenstafel"""
    N = M.netz('arkade_tor%d%d' % (korea, st))
    a, x1, z1, z2 = (2.55, 3.25, 6.9, 7.9) if korea else (3.35, 4.25, 7.35, 8.65)
    b, d, n = .14, .26, (16, 8, 6)[st]
    bogenfeld(N, a, 1.7, z1 - 2., z1, d - .06, n, 'feld', 'stahltor')
    for s in (-1, 1):  # Pfeiler mit Feldern
        p, q = sorted((s * a, s * x1))
        N.quader(p + .02, -d + .06, -1.2, q - .02, d - .06, z2, 'feld', ohne='uo')
        if st < 2:
            for x in (s * (a + b / 2), s * (x1 - b / 2)):
                N.quader(x - b / 2, -d, -1.2, x + b / 2, d, z2, 'stahltor', ohne='u')
            for z in ([.9, 2.6, 4.2, 5.8] if st == 0 else [2.6, 4.2]):
                N.quader(p, -d, z, q, d, z + b, 'stahltor', ohne='')
    N.quader(-a, -d + .06, z1, a, d - .06, z2, 'feld', ohne='we')
    for z in (z1 - .07, z2 - .07):
        N.quader(-x1, -d - .01, z, x1, d + .01, z + b, 'stahltor', ohne='')
    if st == 0:
        for k in range(-2, 3):
            N.quader(k * a / 2.6 - .05, -d, z1, k * a / 2.6 + .05, d, z2, 'stahltor', ohne='uo')
    w = 1.5 if korea else 1.85
    h = w * 2 / 1.6
    N.quader(-w - .1, -.2, z2, w + .1, .2, z2 + h + .15, 'stahltor', ohne='u')
    beidseitig(N, -w, w, z2 + .08, z2 + .08 + h, .215, 'schrift', NAME(3 if korea else 0))
    return N


def _miyuki(M, st):
    """Eingang der Miyuki-dōri in Himeji: ockerfarbene Pfeiler auf Granit, darüber drei nach außen gestufte Balkenlagen mit Sparrenköpfen"""
    N = M.netz('arkade_miyuki%d' % st)
    for s in (-1, 1):
        for y in (-1.05, 1.05):
            x = s * 4.05
            N.quader(x - .34, y - .34, 1.35, x + .34, y + .34, 6.6, 'pfeiler', ohne='uo')
            N.quader(x - .40, y - .40, -1.2, x + .40, y + .40, 1.35, 'granit', ohne='u')
            if st == 0:
                for z in (2.6, 3.9, 5.2):
                    N.quader(x - .36, y - .36, z, x + .36, y + .36, z + .05, 'dunkel', ohne='')
    for z0, z1, x0, x1, y0, y1 in ((6.05, 6.50, 3.0, 3.35, 1.05, 1.25), (6.60, 7.20, 3.9, 4.35, 1.35, 1.65), (7.32, 7.95, 4.75, 5.2, 1.7, 2.1)):
        q0, q1 = [[(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)] for x, y, z in ((x0, y0, z0), (x1, y1, z1))]
        for k in range(4):
            j = (k + 1) % 4
            N.flaeche([q0[k], q0[j], q1[j], q1[k]], 'schiefer')
        N.flaeche(q0[::-1], 'ocker')
        N.flaeche(q1, 'schiefer')
    N.quader(-5.5, -2.35, 8.22, 5.5, 2.35, 8.42, 'ocker', ohne='')
    if st == 0:
        for s in (-1, 1):  # Sparren unter der Dachplatte
            for k in range(27):
                x = (k - 13) * .40
                N.quader(x - .06, min(s * 1.5, s * 2.28), 7.98, x + .06, max(s * 1.5, s * 2.28), 8.22, 'ocker', ohne='o')
    N.quader(-5.0, -1.9, 7.95, 5.0, 1.9, 8.22, 'schiefer', ohne='u')
    N.quader(-1.12, -1.78, 6.52, 1.12, 1.78, 7.24, 'schiefer', ohne='')
    u = NAME(2)
    beidseitig(N, -1.06, 1.06, 6.57, 7.19, 1.79, 'schrift', (u[0] + .012, u[1] - .012, V(1728 + 252), V(1728 + 108)))
    return N


def _gehweg(M, st):
    """Dach nur über dem Gehweg, Osaka (Sakaisuji, Nipponbashi): dickes graues Rohr als Kante, darunter weißes Stabfeld, weiße Rundstützen auf grauem Sockel. Straße bei +x, Häuser bei -x"""
    N = M.netz('arkade_gehweg%d' % st)
    o = [(-1.62, -L / 2, 4.62), (1.45, -L / 2, 4.92), (1.45, L / 2, 4.92), (-1.62, L / 2, 4.62)]
    uv = [(0, 1.8), (1.5, 1.8), (1.5, 1.9), (0, 1.9)]
    N.flaeche(o, 'haut', uv=uv)
    N.flaeche([(x, y, z - .025) for x, y, z in o[::-1]], 'hautinnen', uv=uv[::-1], norm=(0, 0, 1))
    n, r = (12, 7, 4)[st], .23
    K = [(1.56 + r * math.cos(-2 * math.pi * k / n), 4.86 + r * math.sin(-2 * math.pi * k / n)) for k in range(n + 1)]
    lauf(N, K, -L / 2, L / 2, 'rohr')
    deckel(N, K[:-1], 'rohr')
    stab(N, 1.42, 0, 1.95, 4.75, .125, n, 'weiss')
    stab(N, 1.42, 0, -1.2, 1.95, .17, n, 'sockelgrau')
    if st == 2:
        return N
    N.quader(-1.62, -.06, 4.42, 1.4, .06, 4.62, 'weiss', ohne='')
    for z in (3.12, 4.36):
        N.quader(1.36, -L / 2, z, 1.48, L / 2, z + .09, 'weiss', ohne='ns')
    m = 12 if st == 0 else 6
    for k in range(m):  # Stabfeld
        y = L * ((k + .5) / m - .5)
        N.quader(1.40, y - .055, 3.21, 1.44, y + .055, 4.36, 'weiss', ohne='uo')
    if st == 0:
        for y in (-1.25, 1.25):  # Querträger, Leuchte
            N.quader(-1.62, y - .035, 4.46, 1.4, y + .035, 4.58, 'weiss', ohne='')
            N.quader(-.65, y - .06, 4.36, .55, y + .06, 4.44, 'lampe', ohne='')
        for k in range(10):  # Geländer auf dem Dach
            y = L * ((k + .5) / 10 - .5)
            N.quader(1.30, y - .015, 4.92, 1.33, y + .015, 5.72, 'rahmen', ohne='uo')
        for z in (5.30, 5.70):
            N.quader(1.295, -L / 2, z, 1.335, L / 2, z + .04, 'rahmen', ohne='ns')
        ring = [(1.56 + 1.13 * r * math.cos(-2 * math.pi * k / n), 4.86 + 1.13 * r * math.sin(-2 * math.pi * k / n)) for k in range(n + 1)]
        lauf(N, ring, -.09, .09, 'weiss')  # Muffe über der Stütze
    schild(N, -.35, 1.9, 3.35, .55, .69, LEUCHT(3), st, .42)
    for v in (1, -1):  # Fahne an der Stütze
        bildfeld(N, [(1.0 - v * .22, .3 - v * .012, 2.15), (1.0 + v * .22, .3 - v * .012, 2.15), (1.0 + v * .22, .3 - v * .012, 3.03), (1.0 - v * .22, .3 - v * .012, 3.03)], 'schrift', FAHNE(4))
    return N


def _shijo(M, st):
    """Dach über dem Gehweg der Shijō-dōri in Kyoto: helle Blechplatte, zur Straße ansteigend und weit auskragend, Rippen an der Unterseite. Straße bei +x"""
    N = M.netz('arkade_shijo%d' % st)
    P = [(-1.62, 3.78), (1.0, 4.02), (2.05, 4.40), (2.10, 4.52), (1.0, 4.36), (-1.62, 4.14)]
    lauf(N, P[3::-1], -L / 2, L / 2, 'blech')
    lauf(N, P[5:2:-1], -L / 2, L / 2, 'blech')
    for i, j, k, l in ((0, 1, 4, 5), (1, 2, 3, 4)):
        deckel(N, [P[l], P[k], P[j], P[i]], 'blech')
    for s in (-1, 1):
        N.quader(1.20 - .09, s * 1.25 - .09, -1.2, 1.20 + .09, s * 1.25 + .09, 4.05, 'blech', ohne='uo')
    if st < 2:
        N.quader(1.08, -L / 2, 3.84, 1.32, L / 2, 4.08, 'blech', ohne='ns')
    if st == 0:
        for k in range(8):
            y = L * ((k + .5) / 8 - .5)
            N.flaeche([(1.32, y - .05, 4.02), (2.0, y - .05, 4.30), (2.0, y - .05, 4.38), (1.32, y - .05, 4.14)], 'blech')
            N.flaeche([(2.0, y + .05, 4.30), (1.32, y + .05, 4.02), (1.32, y + .05, 4.14), (2.0, y + .05, 4.38)], 'blech')
            N.flaeche([(2.0, y - .05, 4.30), (1.32, y - .05, 4.02), (1.32, y + .05, 4.02), (2.0, y + .05, 4.30)], 'blech')
            if k % 2:
                N.quader(-.9, y - .07, 3.72, .5, y + .07, 3.80, 'lampe', ohne='')
    return N


def _mal(name, titel, lib, aus, korea=False, atlas=(1024, 512, 256), gross=1.):
    M = MalA(name, lib, aus, name=titel, art='typ', atlas=atlas, gross=gross, glatt=35.)
    alt = dict(schmutz=.4, var=.08, streifen=.3, kante=.006, dichte=.8)
    # Die Unterseite liegt beim Backen im Schatten der Oberseite, in Wirklichkeit leuchtet sie vom Himmel: darum heller
    for haut, hell in (('haut', .80), ('hautinnen', 1.7)):
        M.foto(haut, 'PaintedWood009C', 2., einfarbig=True, hell=hell, farbe=(.97, 1.01, 1.03) if korea else (.99, 1., .985), saum=(-30., 30.), schmutz=.22, var=.05, streifen=.25, kante=0., nk=.05, rau=.6)
    M.foto('schrift', 'asien_arkade', 1., bild=True, schmutz=.12, var=.03, streifen=.1, kante=0., nk=.5, rau=.8)
    M.farbton('stahl', (.20, .215, .225) if korea else (.55, .525, .46), rau=.5, **alt)
    M.farbton('blech', (.66, .67, .66) if korea else (.60, .585, .54), rau=.55, **alt)
    M.farbton('sockel', (.10, .10, .10), rau=.8, **alt)
    M.farbton('rahmen', (.42, .40, .36), rau=.5, **alt)
    M.farbton('dunkel', (.035, .035, .038), rau=.5, **alt)
    M.farbton('lampe', (.86, .83, .72), rau=.35, schmutz=.1, var=.03, streifen=0., kante=0.)
    M.farbton('weiss', (.74, .74, .72), rau=.5, **alt)
    M.farbton('rohr', (.11, .12, .13), rau=.5, **alt)
    M.farbton('sockelgrau', (.27, .26, .24), rau=.8, **alt)
    M.farbton('stahltor', (.075, .08, .088), rau=.5, **alt)
    M.farbton('feld', (.21, .225, .24) if korea else (.24, .165, .075), rau=.5, **alt)
    M.farbton('ocker', (.55, .33, .13), rau=.7, **alt)
    M.farbton('pfeiler', (.50, .35, .22), rau=.7, **alt)
    M.farbton('schiefer', (.10, .105, .11), rau=.6, **alt)
    M.farbton('granit', (.52, .47, .40), rau=.85, schmutz=.4, var=.18, streifen=.2, kante=.01, dichte=1.4)
    return M


def _back(M, bau, b, t, h, hinweis, frei, hoch):
    for st in (0, 1, 2):
        M.stufe(st, bau(M, st), kaefig=(.02, .05, .10)[st])
    M.fertig(b=b, t=t, h=h, dehnbar={'b': [.7, 1.6], 't': [.8, 1.2], 'h': [.9, 1.25]}, vorn='y', enge=[{'a': [0, -t / 2], 'b': [0, t / 2], 'frei': frei, 'hoch': hoch}], hinweis=hinweis)


def arkade_japan(lib, aus):
    _back(_mal('arkade_japan', 'Überdachte Ladenstraße, Japan', lib, aus), _japan, 7., L, 8.3, 'ein Joch von 5 m Weglänge, lückenlos aneinanderreihen; b = lichte Weite zwischen den Stützen', 2.7, 4.6)


def arkade_japan_laterne(lib, aus):
    _back(_mal('arkade_japan_laterne', 'Überdachte Ladenstraße, Japan, Joch mit Laternen', lib, aus), lambda M, st: _japan(M, st, True), 7., L, 8.3, 'jedes dritte bis vierte Joch statt arkade_japan', 2.7, 4.6)


def arkade_japan_tor(lib, aus):
    _back(_mal('arkade_japan_tor', 'Eingang einer überdachten Ladenstraße, Japan', lib, aus), _tor, 6.7, .6, 11.1, 'an beide Enden, b = lichte Weite', 2.9, 5.)


def arkade_miyuki_tor(lib, aus):
    _back(_mal('arkade_miyuki_tor', 'Eingang der Miyuki-dōri, Himeji', lib, aus), _miyuki, 7.4, 4.7, 8.45, 'nur für die Miyuki-dōri in Himeji, b = lichte Weite', 3., 5.6)


def arkade_gehweg(lib, aus):
    _back(_mal('arkade_gehweg', 'Dach über dem Gehweg, Osaka', lib, aus), _gehweg, 3.2, L, 5.7, 'Straße bei +x, Häuser bei -x; b = Breite des Gehwegs unter dem Dach', 1.2, 3.1)


def arkade_gehweg_kyoto(lib, aus):
    M = _mal('arkade_gehweg_kyoto', 'Dach über dem Gehweg, Shijō-dōri in Kyoto', lib, aus)
    M.farbton('blech', (.56, .53, .45), rau=.55, schmutz=.4, var=.08, streifen=.3, kante=.006, dichte=.8)
    _back(M, _shijo, 3.2, L, 4.5, 'Straße bei +x, Häuser bei -x; b = Breite des Gehwegs unter dem Dach', 1.1, 3.6)


def arkade_korea(lib, aus):
    _back(_mal('arkade_korea', 'Überdachter Markt, Korea', lib, aus, True), _korea, 5.5, L, 7.5, 'ein Joch von 5 m Weglänge, lückenlos aneinanderreihen; b = lichte Weite zwischen den Stützen', 2.0, 2.9)


def arkade_korea_tor(lib, aus):
    _back(_mal('arkade_korea_tor', 'Eingang eines überdachten Markts, Korea', lib, aus, True), lambda M, st: _tor(M, st, True), 5.1, .6, 9.9, 'an beide Enden, b = lichte Weite', 2.2, 4.8)


if __name__ == '__main__':
    arbeite(globals(), argumente())
