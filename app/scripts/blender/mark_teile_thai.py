# Bauteile thailändischer Königstempel: gestaffelte Dächer mit Chofa und Goldkanten, Prang, Chedi, Turmspitzen, Palastmauer mit Blattzinnen
# Dieselben Achsen wie mark.py: z oben, Meter
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark_teile_asien import Gestellt, kanten, quaderz, rahmen  # noqa: E402


def thaifarben(M):
    """Ziegel orange, grün und nachtblau mit weißen Kanten, Blattgold, Porzellan. Töne nach Fotos vom Tempelhof"""
    z = dict(einfarbig=True, schmutz=.22, var=.12, streifen=.15, patina=0., kante=0., dichte=.5, rau=.8)
    M.foto('orange', 'asien_thaiziegel', 1.9, hell=.205, farbe=(1.90, .80, .42), **z)
    M.foto('gruen', 'asien_thaiziegel', 1.9, hell=.085, farbe=(.50, 1.22, .88), **z)
    M.foto('nacht', 'asien_thaiziegel', 1.9, hell=.045, farbe=(.92, .98, 1.32), **z)
    M.farbton('weiss', (.70, .70, .68), rau=.8, schmutz=.25, var=.06, streifen=.25, kante=.01, dichte=.5)
    M.farbton('mauer', (.76, .76, .75), rau=.9, schmutz=.22, var=.05, streifen=.30, kante=.01, dichte=.4, dreck=(.30, .29, .27))
    M.farbton('gold', (.66, .40, .095), rau=.32, schmutz=.22, var=.10, streifen=.08, kante=.006, dichte=.9, dreck=(.16, .08, .02))
    M.foto('gitter', 'asien_thaigold', 1.2, hell=.24, farbe=(1.15, 1., .72), rau=.7, bild=True, schmutz=.2, var=.08, streifen=.05, patina=0., kante=0., dichte=.5)
    M.foto('kachel', 'asien_thaikachel', 1.6, hell=.27, farbe=(1., 1., 1.02), rau=.6, bild=True, schmutz=.15, var=.06, streifen=.08, patina=0., kante=0., dichte=.5)
    M.foto('giebel', 'asien_thaigiebel', 2.4, hell=.23, farbe=(1.12, 1., .75), rau=.6, bild=True, schmutz=.2, var=.06, streifen=.04, patina=0., kante=0., dichte=.6)
    M.farbton('rot', (.20, .030, .022), rau=.75, schmutz=.2, var=.08, streifen=.05, kante=.004, dichte=.6)
    M.farbton('marmor', (.56, .56, .55), rau=.7, schmutz=.3, var=.08, streifen=.2, kante=.01, dichte=.5)
    M.farbton('dunkel', (.018, .014, .012), rau=.9, schmutz=0., var=.1, streifen=0., kante=0., dichte=.25)


def redent(w, k=2, s=.15):
    """Quadrat mit abgetreppten Ecken, halbe Breite w, k Stufen je Ecke, gegen den Uhrzeigersinn"""
    ecke = [(1., 1. - k * s)]
    for i in range(1, k + 1):
        ecke += [(1. - i * s, 1. - (k - i + 1) * s), (1. - i * s, 1. - (k - i) * s)]
    r = []
    for q in range(4):
        c, n = ((1, 0), (0, 1), (-1, 0), (0, -1))[q]
        r += [((x * c - y * n) * w, (x * n + y * c) * w) for x, y in ecke]
    return r


def loft(N, x, y, prof, um, deckel=True, breite=None):
    """Zieht den Umriss um (für halbe Breite 1) durch prof = [(halbe Breite, z, Material der Fläche zum nächsten Ring), ...]. breite: Länge einer Kachel in m; dann laufen die Muster in Höhe und Umfang mit"""
    n, lauf = len(um), 0.
    for (w0, z0, mat), (w1, z1, _) in zip(prof, prof[1:]):
        l = math.hypot(w1 - w0, z1 - z0)
        u = 0.
        for i in range(n):
            a, b = um[i], um[(i + 1) % n]
            d = math.dist(a, b)
            p = [(x + a[0] * w0, y + a[1] * w0, z0), (x + b[0] * w0, y + b[1] * w0, z0), (x + b[0] * w1, y + b[1] * w1, z1), (x + a[0] * w1, y + a[1] * w1, z1)]
            if w1 < 1e-4:
                p = p[:3]
            if breite and mat in breite:
                k, h = breite[mat]  # ganze Kacheln je Ring: Höhe eines Rings = h Kachelhöhen
                q = [(u * w0 / k, 0.), ((u + d) * w0 / k, 0.), ((u + d) * w0 / k, h), (u * w0 / k, h)][:len(p)]
                N.flaeche(p, mat, uv=q)
            else:
                N.flaeche(p, mat)
            u += d
        lauf += l
    if deckel and prof[-1][0] > 1e-3:
        N.flaeche([(x + a[0] * prof[-1][0], y + a[1] * prof[-1][0], prof[-1][1]) for a in um], prof[-1][2])


def stab(N, p, q, b, h, mat, ohne=()):
    """Vierkantstab von p nach q in einer Ebene quer zu y: b Dicke in y, h Höhe senkrecht zur Achse nach oben"""
    dx, dz = q[0] - p[0], q[2] - p[2]
    l = math.hypot(dx, dz) or 1.
    nx, nz = -dz / l, dx / l
    if nz < 0:
        nx, nz = -nx, -nz
    E = lambda o, s, t: (o[0] + nx * t, o[1] + s * b / 2, o[2] + nz * t)
    P = [E(p, -1, 0.), E(q, -1, 0.), E(q, -1, h), E(p, -1, h)]
    Q = [E(p, 1, 0.), E(q, 1, 0.), E(q, 1, h), E(p, 1, h)]
    um = dx > 0
    F = lambda f: N.flaeche(f if um else f[::-1], mat)
    F(P)
    F(Q[::-1])
    F([P[3], P[2], Q[2], Q[3]])
    F([P[1], P[0], Q[0], Q[1]])
    F([P[2], P[1], Q[1], Q[2]])
    F([P[0], P[3], Q[3], Q[0]])


CHOFA = [(0., 0., .15), (.10, .45, .19), (.05, .95, .12), (.18, 1.45, .10), (.30, 1.75, .13), (.22, 2.05, .08), (.36, 2.45, .05), (.62, 2.80, .0)]  # nach außen, nach oben, halbe Dicke


def chofa(N, x, y, z, s, h, st, mat='gold'):
    """Goldene Giebelspitze in Form eines Vogelhalses, schwingt nach außen (Richtung s entlang y). h: Höhe"""
    k = h / 2.8
    P = CHOFA if st == 0 else [CHOFA[i] for i in (1, 3, 7)]
    R = [[(x - d * k * .7, y + s * a * k, z + b * k), (x, y + s * (a - d) * k, z + b * k), (x + d * k * .7, y + s * a * k, z + b * k), (x, y + s * (a + d) * k, z + b * k)] for a, b, d in P]
    for a, b in zip(R, R[1:]):
        for i in range(4):
            j = (i + 1) % 4
            f = [a[i], a[j], b[j], b[i]] if b is not R[-1] else [a[i], a[j], b[0]]
            N.flaeche(f if s > 0 else f[::-1], mat)


def hanghong(N, x, y, z, sx, h, st, mat='gold'):
    """Aufgebogene Spitze am unteren Ende einer Giebelkante, zeigt nach außen (sx)"""
    if st:
        return
    P = [(0., 0., .13), (.28, .10, .12), (.42, .42, .08), (.36, .85, .0)]
    R = [[(x + sx * a * h, y - d * h, z + b * h), (x + sx * a * h, y, z + b * h - d * h), (x + sx * a * h, y + d * h, z + b * h), (x + sx * a * h, y, z + b * h + d * h)] for a, b, d in P]
    for a, b in zip(R, R[1:]):
        for i in range(4):
            j = (i + 1) % 4
            f = [a[i], a[j], b[j], b[i]] if b is not R[-1] else [a[i], a[j], b[0]]
            N.flaeche(f if sx > 0 else f[::-1], mat)


# Querschnitt eines Dachs vom First zur Traufe: drei Platten, jede (x innen, z innen, x außen, z außen) als Anteil von halber Breite und Höhe
PLATTEN = [(0., 1., .50, .40), (.46, .34, .75, .15), (.71, .095, 1., 0.)]


def thaidach(N, st, b, z0, h, laengen, stufe, feld='orange', rand='gruen', platten=PLATTEN, giebel=(1, 1), spitze=1.9, unten='rot', ruck=.35):
    """Gestaffeltes Satteldach, First entlang y. b halbe Breite an der Traufe, z0 Traufe, h Höhe bis zum First; laengen = halbe Längen der Staffeln von der höchsten nach außen (Zahl oder Paar hinten/vorn),
    jede liegt um stufe tiefer als die vorige. giebel: welche Enden (hinten -y, vorn +y) einen Giebel zeigen"""
    L = [(-l, l) if not isinstance(l, tuple) else (-l[0], l[1]) for l in laengen]
    for k, (ya, yb) in enumerate(L):
        dz = -k * stufe
        P = [(x0 * b, z0 + z_ * h + dz, x1 * b, z0 + q * h + dz) for x0, z_, x1, q in platten]
        teile = [(ya, yb)] if k == 0 else [(ya, L[k - 1][0]), (L[k - 1][1], yb)]
        for t, (p, q) in enumerate(teile):
            if q - p < .02:
                continue
            for sx in (-1, 1):
                for i, (x0, za, x1, zb) in enumerate(P):
                    n = (3, 1, 1)[st] if i == 0 else 1  # die obere Fläche hängt leicht durch
                    durch = lambda s: za + (zb - za) * s - (.055 * h * math.sin(math.pi * s) if i == 0 else 0.)
                    G = lambda y, s: (sx * (x0 + (x1 - x0) * s), y, durch(s))
                    lg = math.hypot(x1 - x0, zb - za)
                    r = min(.24, .55 / lg) if st < 2 else 0.  # grüner Rand
                    rs = [0., r] + [r + (1 - 2 * r) * j / n for j in range(1, n)] + [1 - r, 1.] if r else [j / n for j in range(n + 1)]
                    ry = min(.60, (q - p) * .24) if st == 0 else 0.
                    ys = [p, p + ry, q - ry, q] if ry else [p, q]
                    for a, (s0, s1) in enumerate(zip(rs, rs[1:])):
                        for c, (y0, y1) in enumerate(zip(ys, ys[1:])):
                            m = rand if r and (a in (0, len(rs) - 2) or (ry and c in (0, 2))) else feld
                            f = [G(y0, s1), G(y1, s1), G(y1, s0), G(y0, s0)]
                            uv = [(y0 / 1.9, -s1 * lg / 1.9), (y1 / 1.9, -s1 * lg / 1.9), (y1 / 1.9, -s0 * lg / 1.9), (y0 / 1.9, -s0 * lg / 1.9)]
                            N.flaeche(f if sx > 0 else f[::-1], m, uv=uv if sx > 0 else uv[::-1])
                    d = .20  # weiße Kante unten, dunkelrote Untersicht
                    f = [(sx * x1, p, zb - d), (sx * x1, q, zb - d), (sx * x1, q, zb + .03), (sx * x1, p, zb + .03)]
                    N.flaeche(f if sx > 0 else f[::-1], 'weiss')
                    if i < len(P) - 1:  # dunkelroter Absatz bis auf die nächste Platte
                        u0, w0, u1, w1 = P[i + 1]
                        zn = w0 + (w1 - w0) * (x1 - u0) / (u1 - u0) - .03
                        f = [(sx * (x1 - .06), p, zn), (sx * (x1 - .06), q, zn), (sx * (x1 - .06), q, zb - d + .02), (sx * (x1 - .06), p, zb - d + .02)]
                        N.flaeche(f if sx > 0 else f[::-1], unten)
                    if st == 0 and i:
                        f = [(sx * x0, p, za - d), (sx * x0, q, za - d), (sx * x1, q, zb - d), (sx * x1, p, zb - d)]
                        N.flaeche(f if sx > 0 else f[::-1], unten)
            zf = P[0][1]
            if st < 2:  # weißer First, an den Enden hochgezogen
                N.quader(-.16, p, zf - .12, .16, q, zf + .17, 'weiss', ohne='u')
            for s, y, da in ((-1, p, giebel[0]), (1, q, giebel[1])):
                if not da or (k and t != (s > 0)):
                    continue
                if st < 2:
                    for sx in (-1, 1):
                        for i, (x0, za, x1, zb) in enumerate(P):  # Goldkanten; oben mit Knick wie beim echten Lamyong
                            pts = [(sx * x0, y, za)] + ([(sx * (x0 + x1) / 2, y, (za + zb) / 2 - .055 * h)] if i == 0 and st == 0 else []) + [(sx * x1, y, zb)]
                            for u, v in zip(pts, pts[1:]):
                                stab(N, (u[0], y, u[2] - .16), (v[0], y, v[2] - .16), .34, .44, 'gold')
                            hanghong(N, sx * x1, y, zb, sx, (.9 if i == 0 else .75) * spitze / 1.9, st)
                            if st == 0 and i == 0:  # Zackenkamm
                                m = max(3, int(math.hypot(x1 - x0, za - zb) / .62))
                                for j in range(1, m):
                                    w = j / m
                                    x, z = x0 + (x1 - x0) * w, za + (zb - za) * w - .055 * h * math.sin(math.pi * w) + .24
                                    a_, b_ = (sx * x - .16, y, z + .1), (sx * x + .16, y, z - .1 + .1 * 0)
                                    t_ = (sx * (x + .10), y, z + .42)
                                    N.flaeche([a_, b_, t_], 'gold')
                                    N.flaeche([b_, a_, t_], 'gold')
                    chofa(N, 0., y, zf + .10, s, spitze, st)
                x0, za, x1, zb = P[0]
                f = [(-x1, y - s * ruck, zb - .1), (x1, y - s * ruck, zb - .1), (0., y - s * ruck, za - .1)]
                N.flaeche(f if s < 0 else [f[1], f[0], f[2]], 'giebel')
                if k == len(L) - 1:  # Feld unter dem Giebel bis zur Traufe
                    for (u0, _, u1, z1), (_, _, _, z2) in zip(P, P[1:]):
                        g = [(-u1, y - s * ruck, z2 - .1), (u1, y - s * ruck, z2 - .1), (u1, y - s * ruck, z1 - .1), (-u1, y - s * ruck, z1 - .1)]
                        N.flaeche(g if s < 0 else g[::-1], 'giebel' if z1 == P[0][3] else 'rot')


def traufe(z0, b, h, laengen, stufe, platten=PLATTEN):
    """Unterkante des gestaffelten Dachs: Funktion (x, y) -> Höhe, bis zu der ein Pfeiler dort reichen darf"""
    def f(x, y):
        k = next((i for i, l in enumerate(laengen) if (-l[0] if isinstance(l, tuple) else -l) <= y <= (l[1] if isinstance(l, tuple) else l)), len(laengen) - 1)
        x0, z_, x1, q = platten[-1]
        return z0 + h * (z_ + (q - z_) * min(1., max(0., (abs(x) / b - x0) / (x1 - x0)))) - k * stufe - .12
    return f


def saeulengang(N, st, X, Y, z0, z1, r, abstand, mat='gitter', kopf='gold', seiten=(0, 1, 2, 3)):
    """Vierkantige goldbesetzte Pfeiler mit Lotoskopf um ein Rechteck mit halben Maßen X, Y"""
    K = [((-X, -Y), (X, -Y)), ((X, -Y), (X, Y)), ((X, Y), (-X, Y)), ((-X, Y), (-X, -Y))]
    for i in seiten:
        a, b = K[i]
        n = max(1, round(math.dist(a, b) / (abstand * (1, 1, 2)[st])))
        for k in range(n):
            x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            pfeiler(N, x, y, z0, z1(x, y) if callable(z1) else z1, r, st, mat, kopf)


def pfeiler(N, x, y, z0, z1, r, st, mat='gitter', kopf='gold'):
    N.quader(x - r, y - r, z0, x + r, y + r, z1, mat, ohne='uo')
    if st == 0:
        um = [(1, -1), (1, 1), (-1, 1), (-1, -1)]
        loft(N, x, y, [(r * 1.25, z0, 'marmor'), (r * 1.25, z0 + r * 1.2, 'marmor'), (r, z0 + r * 1.4, 'marmor')], um, False)
        loft(N, x, y, [(r * 1.02, z1 - r * 3.4, kopf), (r * 1.15, z1 - r * 2.6, kopf), (r * 1.0, z1 - r * 2.2, kopf), (r * 1.55, z1 - .02, kopf)], um, False)


def prang(N, x, y, z0, h, w, st, sockel='porz', kolben='porz', gold='gold'):
    """Prang: achteckiger weißer Unterbau mit Bogenöffnungen, abgetreppter Leib in sechs Rängen, Kammer mit vier vergoldeten Nischen, darüber der Maiskolben aus sieben Rängen und der Dreizack. h: Höhe bis zur Spitze, w: halbe Breite am Fuß"""
    um8 = [(math.cos(math.pi / 8 + math.pi / 4 * k) / math.cos(math.pi / 8), math.sin(math.pi / 8 + math.pi / 4 * k) / math.cos(math.pi / 8)) for k in range(8)]
    zs = z0 + h * .115
    loft(N, x, y, [(w, z0 - 1.6, 'weiss'), (w, z0 + h * .022, 'weiss'), (w * .93, z0 + h * .028, 'weiss'), (w * .93, zs - h * .012, 'weiss'), (w * .99, zs - h * .006, 'weiss'), (w * .99, zs, 'weiss')], um8)
    if st < 2:  # Bogenöffnungen
        for k in range(8):
            a = math.pi / 4 * k
            nx, ny = math.cos(a), math.sin(a)
            for u in (-.42, 0., .42) if st == 0 else (0.,):
                b, q, e = w * .085, zs - h * .012 - z0 - h * .028, w * .93 + .02
                P = lambda v, z: (x + nx * e - ny * (u * w * .8 + v), y + ny * e + nx * (u * w * .8 + v), z)
                za = z0 + h * .036
                N.flaeche([P(-b, za), P(b, za), P(b, za + q * .5), P(b * .7, za + q * .68), P(0., za + q * .76), P(-b * .7, za + q * .68), P(-b, za + q * .5)], 'rotnische')
    um = redent(1., (2, 1, 1)[st], (.15, .2, .2)[st])
    ran, prof = (6, 5, 3)[st], []
    z1 = z0 + h * .43
    kach = {sockel: (1.6, 1.), kolben: (1.6, 1.)}
    for i in range(ran):  # Leib: eingezogene Ränge
        a, b = i / ran, (i + 1) / ran
        wa, wb = w * (.90 - .56 * a ** .85), w * (.90 - .56 * b ** .85)
        za, zb = zs + (z1 - zs) * a, zs + (z1 - zs) * b
        prof += [(wa, za, sockel), (wa * .985, za + (zb - za) * .86, sockel)]
    prof.append((w * .33, z1, sockel))
    loft(N, x, y, prof, um, False, kach)
    zk = z0 + h * .565  # Kammer
    loft(N, x, y, [(w * .32, z1, sockel), (w * .30, zk, sockel), (w * .345, zk + h * .006, gold), (w * .345, zk + h * .016, gold)], um, False, kach)
    if st < 2:
        for k in range(4):  # vergoldete Giebelnischen
            nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
            F = (x + nx * w * .30, y + ny * w * .30, nx, ny)
            b, hk = w * .115, zk - z1
            quaderz(N, F, -b, b, 0., w * .075, z1, z1 + hk * .66, gold, 'uh')
            P = lambda u, z, d: (F[0] - ny * u + nx * d, F[1] + nx * u + ny * d, z)
            v = w * .075
            N.flaeche([P(-b * .5, z1 + hk * .06, v + .02), P(b * .5, z1 + hk * .06, v + .02), P(b * .5, z1 + hk * .55, v + .02), P(-b * .5, z1 + hk * .55, v + .02)], 'rotnische')
            A = [P(-b * 1.25, z1 + hk * .62, v + .05), P(b * 1.25, z1 + hk * .62, v + .05), P(0., z1 + hk * 1.02, v + .05)]
            B = [P(-b * 1.25, z1 + hk * .62, 0.), P(b * 1.25, z1 + hk * .62, 0.), P(0., z1 + hk * 1.02, 0.)]
            N.flaeche(A, gold)
            N.flaeche([A[1], B[1], B[2], A[2]], gold)
            N.flaeche([A[2], B[2], B[0], A[0]], gold)
    kolbenturm(N, x, y, zk + h * .016, z0 + h * .955, w * .33, st, kolben, um, kach)
    dreizack(N, x, y, z0 + h * .952, h * .048, st)


def kolbenturm(N, x, y, z0, z1, w, st, mat, um, kach=None, ran=7):
    """Der Maiskolben eines Prangs: sieben Ränge, unten bauchig, oben rund geschlossen"""
    ran = (ran, 5, 3)[st]
    prof = []
    for i in range(ran):
        a, b = i / ran, (i + 1) / ran
        f = lambda t: w * (1. - .10 * t - .48 * t ** 3.2)
        za, zb = z0 + (z1 - z0) * (1 - (1 - a) ** 1.08), z0 + (z1 - z0) * (1 - (1 - b) ** 1.08)
        prof += [(f(a), za, mat), (f((a + b) / 2) * .99, za + (zb - za) * .84, mat)]
    prof += [(w * .40, z1, mat), (w * .12, z1 + (z1 - z0) * .035, mat)]
    loft(N, x, y, prof, um, True, kach)


def dreizack(N, x, y, z, h, st, mat='gold'):
    N.dreh([(h * .10, z), (h * .05, z + h * .35), (0., z + h)], mat, n=(6, 4, 3)[st], mitte=(x, y), zu=False)
    if st == 0:
        for a in range(4):
            c, s = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
            for q, hh in ((.30, .80), (.17, .92)):
                p = (x + c * h * q, y + s * h * q)
                N.dreh([(h * .025, z + h * .42), (h * .022, z + h * .62), (0., z + h * hh)], mat, n=3, mitte=p, zu=False)
                k = [(x - s * h * .02, y + c * h * .02, z + h * .36), (x + s * h * .02, y - c * h * .02, z + h * .36), (p[0] + s * h * .02, p[1] - c * h * .02, z + h * .46), (p[0] - s * h * .02, p[1] + c * h * .02, z + h * .46)]
                N.flaeche(k, mat)
                N.flaeche(k[::-1], mat)


def ringspitze(z0, z1, r0, n, mat=None):
    """Umriss einer Ringspitze: n Wülste, nach oben enger werdend, dann glatter Kegel"""
    P, zr = [], z0 + (z1 - z0) * .62
    for i in range(n):
        a, b = i / n, (i + 1) / n
        f = lambda t: 1 - (1 - t) ** 1.25
        za, zb = z0 + (zr - z0) * f(a), z0 + (zr - z0) * f(b)
        ra, rb = r0 * (1 - .80 * a), r0 * (1 - .80 * b)
        P += [(ra * .90, za), (ra * 1.0, za + (zb - za) * .35), (ra * .985, za + (zb - za) * .7)]
    return P + [(r0 * .17, zr), (r0 * .20, zr + (z1 - zr) * .06), (r0 * .125, zr + (z1 - zr) * .12), (r0 * .09, zr + (z1 - zr) * .55), (r0 * .045, zr + (z1 - zr) * .93), (r0 * .075, zr + (z1 - zr) * .955), (0., z1)]


def chedi(N, x, y, z0, h, r, st, mat='gold', tore=True):
    """Goldener Chedi in Glockenform: Ringsockel, drei Wülste, Glocke, quadratische Harmika mit Säulenkranz, Ringspitze; r: Radius am untersten Ring. Vier Torvorbauten"""
    n = (40, 24, 12)[st]
    q = lambda a, t: (r * a, z0 + h * t)
    unten = [q(1., -.05), q(1., .035), q(.95, .04), q(.95, .075), q(.90, .08), q(.90, .110)]
    for a, t in ((.86, .115), (.81, .150), (.765, .185)):  # drei runde Wülste
        unten += [q(a * .97, t), q(a * 1.03, t + .008), q(a * 1.04, t + .017), q(a * 1.0, t + .027), q(a * .955, t + .030)]
    glocke = [q(.715, .222), q(.70, .235), q(.655, .27), q(.625, .32), q(.605, .38), q(.585, .43), q(.545, .462), q(.46, .478), q(.40, .482)]
    if st:
        unten, glocke = unten[::2 if st == 1 else 5], glocke[::1 if st == 1 else 2]
    N.dreh(unten + glocke, mat, n=n, mitte=(x, y), zu=False)
    a, za = r * .43, z0 + h * .478
    for w, u, o in ((a * .92, za - h * .01, za + h * .03), (a * 1.05, za + h * .03, za + h * .045)):
        N.quader(x - w, y - w, u, x + w, y + w, o, mat)
    zk = za + h * .045
    if st == 0:
        for k in range(16):
            w = 2 * math.pi * (k + .5) / 16
            N.dreh([(.13, zk), (.13, zk + h * .032)], mat, n=5, mitte=(x + math.cos(w) * a * .80, y + math.sin(w) * a * .80), zu=False)
    N.dreh([(a * .55, zk), (a * .55, zk + h * .033)], mat, n=n // 2, mitte=(x, y), zu=False)
    N.dreh([(a * .5, zk + h * .031)] + ringspitze(zk + h * .032, z0 + h, a * .98, (19, 10, 4)[st]), mat, n=(24, 14, 8)[st], mitte=(x, y), zu=False)
    for k in range(4 if tore else 0):  # Torvorbauten mit Giebel und kleinem Chedi darauf
        nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
        G = Gestellt(N, x + nx * r * .74, y + ny * r * .74, k * 90.)  # vorn = -y
        b, t, zt = r * .185, r * .34, z0 + h * .175
        G.quader(-b, -t, z0 - 1., b, .5, zt, mat, ohne='uh')
        if st < 2:
            G.flaeche([(-b * .42, -t - .02, z0 + h * .02), (b * .42, -t - .02, z0 + h * .02), (b * .42, -t - .02, z0 + h * .115), (0., -t - .02, z0 + h * .145), (-b * .42, -t - .02, z0 + h * .115)], 'dunkel')
        zf = zt + h * .065
        for s in (-1, 1):
            f = [(s * b * 1.25, -t - .25, zt - .1), (s * b * 1.25, .6, zt - .1), (0., .6, zf), (0., -t - .25, zf)]
            G.flaeche(f if s > 0 else f[::-1], mat)
        G.flaeche([(-b * 1.25, -t - .15, zt - .1), (b * 1.25, -t - .15, zt - .1), (0., -t - .15, zf)], 'giebel')
        if st < 2:
            G.dreh([(b * .52, zf - h * .03), (b * .56, zf + h * .012), (b * .34, zf + h * .04), (b * .30, zf + h * .05), (b * .10, zf + h * .10), (0., zf + h * .165)], mat, n=(12, 8)[st], mitte=(0., -t * .35), zu=False)


def stufenturm(N, x, y, z0, z1, w, st, ran, mats, um, zacken=True):
    """Gestaffeltes Turmdach (Mondop): Ränge mit Blattzacken, jeder kleiner als der vorige; oben halbe Breite .2 w"""
    ran_ = max(2, ran if st < 2 else ran // 2)
    prof = []
    for i in range(ran_):
        a, b = i / ran_, (i + 1) / ran_
        f = lambda t: w * (1. - .80 * t ** .80)
        za, zb = z0 + (z1 - z0) * a, z0 + (z1 - z0) * b
        prof += [(f(a) * 1.04, za, mats[0]), (f(a) * .97, za + (zb - za) * .45, mats[1]), (f(a) * .80 + f(b) * .16, za + (zb - za) * .60, mats[1])]
        if st == 0 and zacken:  # kleine Giebelzacken auf jedem Rang
            e, m = f(a) * 1.02, max(1, round(f(a) * 2 * .7 / 1.0))
            for k in range(4):
                nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
                for j in range(m):
                    u = (-.7 + 1.4 * (j + .5) / m) * f(a)
                    hz = (zb - za) * 1.0
                    P = lambda v, z, d=0.: (x + nx * (e + d) - ny * (u + v), y + ny * (e + d) + nx * (u + v), z)
                    N.flaeche([P(-.30, za + hz * .30), P(.30, za + hz * .30), P(0., za + hz * 1.05, .06)], 'gold')
                    N.flaeche([P(.30, za + hz * .30), P(-.30, za + hz * .30), P(0., za + hz * 1.05, .06)], 'gold')
    prof.append((w * .20, z1, mats[0]))
    loft(N, x, y, prof, um, True)


def palastmauer(N, a, b, z0, h, st, d=1.5, zinne=1.05, aussen=1):
    """Weiße Mauer mit Fußleiste, Gesims und Zinnen in Blattform. a -> b, Außenseite rechts der Laufrichtung (gegen den Uhrzeigersinn um den Hof). h: Höhe der Mauerkrone ohne Zinnen"""
    F, L = rahmen(a, b)
    quaderz(N, F, -L / 2, L / 2, -d, 0., z0 - 1.6, z0 + h, 'mauer', 'ulr')
    if st < 2:
        quaderz(N, F, -L / 2, L / 2, -.1, .14, z0 - .5, z0 + .55, 'mauer', 'uhlr')
        for z, t, v in ((h - .52, .14, .10), (h - .16, .20, .20)):
            quaderz(N, F, -L / 2, L / 2, -.1, v, z0 + z, z0 + z + t, 'mauer', 'hlr')
    ab = .78 * (1, 1, 1)[st]
    if st == 2:
        quaderz(N, F, -L / 2, L / 2, -.50, -.10, z0 + h, z0 + h + zinne * .72, 'mauer', 'ulr')
        return
    n = max(1, int(L / ab))
    form = [(-.15, 0.), (.15, 0.), (.31, .50), (.25, .76), (0., 1.)] if st == 0 else [(-.20, 0.), (.20, 0.), (.30, .55), (0., 1.)]
    form += [(-x, z) for x, z in form[-2:1:-1]]
    for i in range(n):
        u = -L / 2 + L * (i + .5) / n
        P = lambda x, z, v: (F[0] - F[3] * (u + x) + F[2] * v, F[1] + F[2] * (u + x) + F[3] * v, z0 + h + z * zinne)
        A, B = [P(x, z, -.10) for x, z in form], [P(x, z, -.42) for x, z in form]
        N.flaeche(A, 'mauer')
        N.flaeche(B[::-1], 'mauer')
        if st == 0:
            for j in (1, 3, 4, 6):  # Flanken und Spitze; was darunter liegt, sieht man nicht
                k = (j + 1) % len(form)
                N.flaeche([A[j], B[j], B[k], A[k]], 'mauer')
