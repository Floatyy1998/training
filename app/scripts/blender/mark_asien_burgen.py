# Wahrzeichen Japan: Burg Osaka und Burg Himeji. Bauteile in mark_teile_asien.py
# Eigene Achsen je Bau: Schauseite nach -y, z oben, Meter. Aufruf: blender -b --factory-startup -P mark_asien_burgen.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente  # noqa: E402
from mark_teile_asien import (BILD, SEITEN, UNTEN, Dach, Gestellt, MalA, Vorn, arbeite, boden, bildfeld, burgfarben, burgsockel, farben, feld, gelaender, giebelwand, kanten, quaderz, rahmen, ring, schriftfarben, staebe, treppe, welt)  # noqa: E402


def shachi(N, x, y, z, h, st, s=1, mat='gold', laengs=True):
    """Shachihoko auf dem First: Fisch mit Tigerkopf, Kopf zur Mitte, Schwanz nach oben geworfen. s: Seite, auf der er sitzt; laengs: First läuft in x"""
    P = lambda a, q, zz: (x + s * a * h, y + q * h, z + zz * h) if laengs else (x + q * h, y + s * a * h, z + zz * h)
    dreh = (s > 0) == laengs
    F = lambda p, **kw: N.flaeche(p if dreh else p[::-1], mat, **kw)
    if st == 2:
        for v in (-1, 1):
            p = [P(-.25, 0, 0), P(.18, 0, 0), P(.20, 0, .6), P(0, 0, 1.)]
            N.flaeche(p if v > 0 else p[::-1], mat)
        return
    bahn = [(-.36, .13, .07), (-.27, .15, .15), (-.10, .18, .18), (.06, .25, .165), (.17, .39, .13), (.19, .56, .095), (.12, .71, .062), (.05, .80, .045)]
    n = 8
    if st == 1:
        bahn, n = bahn[1::2], 5
    m, ringe = len(bahn), []
    for i, (a, zz, r) in enumerate(bahn):
        a0, z0, _ = bahn[max(i - 1, 0)]
        a1, z1, _ = bahn[min(i + 1, m - 1)]
        l = math.hypot(a1 - a0, z1 - z0)
        na, nz = -(z1 - z0) / l, (a1 - a0) / l
        ringe.append([P(a + na * r * math.cos(2 * math.pi * k / n), .8 * r * math.sin(2 * math.pi * k / n), zz + nz * r * math.cos(2 * math.pi * k / n)) for k in range(n)])
    for a, b in zip(ringe, ringe[1:]):
        for k in range(n):
            F([a[(k + 1) % n], a[k], b[k], b[(k + 1) % n]])
    F(ringe[0][::-1])
    F(ringe[-1])
    fl = [[(.05, .77), (-.20, .93), (-.16, 1.06), (0., .97), (.06, 1.12), (.14, .96), (.28, 1.0), (.24, .86)]]  # Schwanzflosse
    if st == 0:
        fl += [[(.21, .24), (.34, .30), (.27, .34), (.40, .44), (.29, .46), (.39, .60), (.27, .60), (.20, .50), (.20, .34)], [(-.30, .28), (-.20, .42), (-.17, .32), (-.06, .44), (-.04, .34), (.05, .40), (.02, .30), (-.12, .28)]]  # Rückenstacheln, Mähne
    for f in fl:
        for v in (-1, 1):
            p = [P(a, v * .02, zz) for a, zz in f]
            F(p if v > 0 else p[::-1])


def fensterbild(N, F, u, z, b, h, st, v=.05):
    """Gitterfenster als Bild (die Burg Osaka steht weit weg)"""
    x, y, nx, ny = F
    P = lambda uu, zz: (x - ny * uu + nx * v, y + nx * uu + ny * v, zz)
    p = [P(u - b / 2, z), P(u + b / 2, z), P(u + b / 2, z + h), P(u - b / 2, z + h)]
    if st == 2:
        N.flaeche(p, 'fenstergrau')
    else:
        bildfeld(N, p, 'burg', BILD['gitterfenster'])


def stabfenster(N, F, u, z, b, h, st, n=3, rand=.0, v=.03):
    """Fenster der weißen Burgen: dunkle Öffnung mit dicken verputzten Stäben"""
    x, y, nx, ny = F
    P = lambda uu, zz, vv=v: (x - ny * uu + nx * vv, y + nx * uu + ny * vv, zz)
    N.flaeche([P(u - b / 2, z), P(u + b / 2, z), P(u + b / 2, z + h), P(u - b / 2, z + h)], 'dunkel' if st < 2 else 'fenstergrau')
    if st == 2:
        return
    w = b / (2 * n + 1) * 1.15
    for k in range(n):
        m = u - b / 2 + b * (k + 1) / (n + 1)
        quaderz(N, F, m - w / 2, m + w / 2, v, v + (.07 if st == 0 else .02), z, z + h, 'weiss', 'hou' if st == 0 else 'houlr')
    if rand and st == 0:
        quaderz(N, F, u - b / 2 - rand, u + b / 2 + rand, v, v + .10, z - .12, z, 'weiss', 'h')


def giebelputz(D, x, zb, st, seiten=(-1, 1), fenster=None, bild=False, schwarz=0., gold=False, brett=.55):
    """Ausstattung eines Giebelfelds in der Ebene x: Fensterreihe (Zahl, Breite, Höhe), schwarzer Fußbalken, Goldbeschläge auf den Windbrettern"""
    N = D.N
    zt = lambda y: D.P(0, x, D.B - abs(y), -.21)[2]
    hw = lambda z: next((y / 50 for y in range(int(D.B * 50), 0, -2) if zt(y / 50) >= z), .1)
    W, d0, kd = D.breit(0, D.D), D.dg if D.art == 'irimoya' else 0., .20
    bh = lambda d: brett * (1 + .25 * (1 - (d - d0) / (D.D - d0)))
    for v in seiten:
        F = (v * x, 0., v, 0.)
        z = zb
        if schwarz:
            br = hw(z + schwarz) - .05
            quaderz(N, F, -br, br, 0, .16, z, z + schwarz, 'schwarz', 'hu')
            for u in (0, -br * .55, br * .55) if st == 0 and gold else ():
                quaderz(N, F, u - schwarz * .8, u + schwarz * .8, .16, .19, z + .06, z + schwarz - .06, 'gold', 'h')
            z += schwarz
        if fenster:
            n, b, h = fenster
            t = b * (1.06 if bild else 1.30)
            for k in range(n):
                (fensterbild if bild else stabfenster)(N, F, (k - (n - 1) / 2) * t, z + h * .22, b, h, st, **({} if bild else {'n': 2}))
        if gold and st < 2:
            X = v * (W - .10 + .015)
            for y in (-1, 1):
                P = lambda d, a: (X, y * (D.B - d), D.P(0, v * min(W - .1, D.A), d, -kd - .02 - a * (bh(d) - .02))[2])
                L = D.D - d0
                stuecke = [(D.D, D.D - .16 * L, (0, 1), (.0, 1.0)), (D.D - .16 * L, D.D - .27 * L, (0, 1), (.42, .55))]
                stuecke += [(d0 + .20 * L, d0 + .10 * L, (.45, .55), (.04, .96)), (d0 + .10 * L, d0 + .01 * L, (.04, .96), (.04, .96))]
                for da, de, (o0, u0), (o1, u1) in stuecke:
                    p = [P(da, u0), P(de, u1), P(de, o1), P(da, o0)]
                    N.flaeche(p if y * v > 0 else p[::-1], 'gold')
                for f in (.42, .60) if st == 0 else ():
                    d, r = d0 + f * L, brett * .24
                    c = P(d, .5)
                    N.flaeche([(c[0] + v * .02, c[1] + v * math.cos(R(60 * k)) * r, c[2] + math.sin(R(60 * k)) * r) for k in range(6)], 'gold')


def gaube(N, st, seite, q, traufe, vor, D0, w, h, lang, fenster=None, fisch=0., ein=.55, brett=.42, gold=False, schwarz=0., bild=False, gegyo=True, hb=.34, **kw):
    """Zwerchgiebel (Chidori-Hafu) auf der Dachseite: q entlang der Traufe, traufe: Abstand der Traufe von der Mitte, vor: Rücksprung dahinter, D0: das Dach, auf dem er sitzt, w, h: halbe Breite und Höhe"""
    nx, ny = SEITEN[seite]
    t = traufe - vor - lang
    z = D0.z0 + D0.prof(vor)
    G = Vorn(Gestellt(N, nx * t - ny * q, ny * t + nx * q, (-90, 0, 90, 180)[seite]), .01)
    D = Dach(G, st, lang, w, z, h, 'kirizuma', ein=ein, auf=.22 * w / 4, hohl=kw.pop('hohl', .30), lauf=lang * .7, dick=.10)
    D.mager = st == 1
    D.decke()
    giebelwand(D, -w * .94, w * .94, z - .6, 'weiss')
    D.giebel(holz='weiss', unter='weiss', brett=brett, zier=('gold' if gold else 'weiss') if gegyo else None, ort=(.40, 4))
    if st < 2:
        D.st = 1  # die kleinen Firste brauchen keine feine Teilung
        D.firste(hb=hb, hh=hb * 1.1, gb=hb * .72, gh=hb * .6, ende=.14, fallend=.35, zipfel=False)
        D.st = st
    giebelputz(D, lang - ein + .03, z + .02, st, (1,), fenster, bild, schwarz, gold, brett)
    if fisch and st < 2:
        shachi(G, lang - .35, 0., z + h + hb * 1.2, fisch, st, 1, 'gold' if gold else 'rand')
    return D


def burgdach(N, st, A, B, z0, hoch, art, ue, welle=None, putz=None, schwarz=False, sp=.44, grate=True, rund=None, ende=.25, hb=.42, brett=.6, gold=False, **kw):
    """Dach einer Burg: Ziegel, dick verputzte weiße Traufe mit Sparren, Firste; bei art 'irimoya' mit verputztem Giebel"""
    D = Dach(N, st, A, B, z0, hoch, art, ue=ue, dick=.10, **kw)
    D.welle, D.mager = welle or {}, st == 1
    D.spm = 'sparrens' if schwarz else 'sparren'
    holz = 'schwarz' if schwarz else 'weiss'
    D.decke().traufe(leiste='weiss', koepfe='gold' if schwarz else 'rot', holz=holz, unter=holz, echt=(), sp=sp, fl=.45, n1=.12, n2=.26, spitze='gold' if gold else None, rund=rund)
    for s in D.welle:
        D.wellenfeld(s, holz)
    if art == 'irimoya':
        D.giebel(holz='weiss', unter='weiss', brett=brett, zier='gold' if gold else 'weiss', gitter=gold, ort=(.38, 4))
        if putz:
            giebelputz(D, D.A - D.dg - D.ein + (.06 if gold else .02), D.z0 + D.prof(D.dg + D.ein), st, gold=gold, brett=brett, **putz)
    if grate:
        D.firste(hb=hb, hh=hb * 1.25, gb=hb * .72, gh=hb * .62, ende=ende)
    return D


def firstende(D, hb, ende):
    """Höhe des Firstendes für die Shachi"""
    return D.z0 + D.hoch + hb * 1.25 + hb * .26 + ende * .75


def _osaka(M, st):
    """Hauptturm der Burg Osaka (1931 nach dem Bild der Burg Hideyoshis): Schauseite Westen, fünf Dächer, ganz oben schwarzer Lack mit goldenen Tigern"""
    N = M.netz('osaka%d' % st)
    zs = 13.
    burgsockel(N, ring(17.3, 15.3), 0., zs, 5.6, st, krumm=1.7, block=1.05)
    if st < 2:  # kleiner Turmsockel im Süden mit Treppe
        ec = [(17.5, -7.8), (32., -7.8), (32., 7.8), (17.5, 7.8)]
        burgsockel(N, ec, 0., 6.5, 1.6, max(st, 1), krumm=1.4, block=.9)
        treppe(N, (33.2, 0., 1, 0), 3.2, 12., 0., 6.5, max(st, 1), wange=.5)

    def geschoss(X, Y, z0, z1, mat='weiss'):
        for a, b in kanten(ring(X, Y)):
            feld(N, a, b, z0, z1, mat)

    def paare(X, Y, z, seite, us, b=.98, h=1.75):
        a, c = kanten(ring(X, Y))[seite]
        F, _ = rahmen(a, c)
        for u in us:
            if st == 2:
                fensterbild(N, F, u, z, 2 * b, h, 2)
            else:
                for k in (-.53, .53):
                    fensterbild(N, F, u + k * b * 1.04, z, b, h, st)

    # Geschoss 1: weiße Wand, Steinwurferker an den Ecken und dazwischen, Schießscharten
    X, Y = 17.2, 15.2
    geschoss(X, Y, zs, 19.4)
    for s in (0, 2):
        paare(X, Y, 15.6, s, (-11.6, -9.2, -3.4, 3.4, 9.2, 11.6))
    for s in (1, 3):
        paare(X, Y, 15.6, s, (-9.6, -6.9, 0., 6.9, 9.6))
    if st < 2:
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sorted((sx * (X - 3.6), sx * (X + .75))), sorted((sy * (Y - 3.2), sy * (Y + .75)))
                N.quader(x[0], y[0], 14.9, x[1], y[1], 17.6, 'weiss', ohne='o')
        for i, (a, b) in enumerate(kanten(ring(X, Y))):
            F, L = rahmen(a, b)
            for u in (-6.3, 0., 6.3) if i % 2 == 0 else (-3.5, 3.5):
                quaderz(N, F, u - 1.25, u + 1.25, 0, .75, 14.9, 17.0, 'weiss', 'h')
            m = int(L / 2 / 2.1)
            for k in range(-m, m + 1) if st == 0 else ():
                quaderz(N, F, k * 2.1 - .17, k * 2.1 + .17, .0, .02, 13.75, 14.15, 'dunkel', 'houlr')
    hb = .50
    A = burgdach(N, st, 19.4, 17.4, 19.0, 10.2, 'irimoya', 2.2, dg=2.5, auf=.75, hb=hb, brett=.85, gold=True, putz=dict(fenster=(8, .95, 1.6), bild=True, schwarz=.55))
    if st < 2:
        for v in (-1, 1):
            shachi(N, v * (A.breit(0, A.D) - .5), 0., firstende(A, hb, .25), 1.9, st, v)
    for s, u in ((0, -8.2), (0, 8.2), (2, -8.2), (2, 8.2)):
        gaube(N, st, s, u, 17.4, 1.0, A, 4.3, 3.9, 3.2, (2, .6, .95), 1.15, gold=True, schwarz=.28, bild=True)
    # Geschoss 2
    X, Y = 15.4, 13.6
    geschoss(X, Y, 19.6, 26.1)
    for s in (0, 2):
        paare(X, Y, 22.6, s, (-12.4, -4.1, 0., 4.1, 12.4))
    for s in (1, 3):
        paare(X, Y, 22.6, s, (-11.2, 11.2))
    B = burgdach(N, st, 17.2, 15.4, 25.8, 2.3, 'rock', 1.9, tief=3.8, auf=.7, gold=True, rund=False)
    for s in (0, 2):
        gaube(N, st, s, 0., 15.4, 1.0, B, 9.0, 8.0, 5.6, (5, .85, 1.45), 1.7, ein=.8, brett=.75, gold=True, schwarz=.5, bild=True, hb=.46)
    # Geschoss 3
    X, Y = 13.4, 11.6
    geschoss(X, Y, 27.3, 31.5)
    for s in (0, 2):
        paare(X, Y, 28.7, s, (-11.2, 11.2), h=1.6)
    for s in (1, 3):
        paare(X, Y, 28.7, s, (-9.6, -5.2, 0., 5.2, 9.6), h=1.6)
    C = burgdach(N, st, 15.2, 13.4, 31.2, 8.0, 'irimoya', 1.9, dg=2.4, auf=.7, hb=.46, brett=.75, gold=True, rund=False, putz=dict(fenster=(5, .85, 1.45), bild=True, schwarz=.5))
    if st < 2:
        for v in (-1, 1):
            shachi(N, v * (C.breit(0, C.D) - .5), 0., firstende(C, .46, .25), 1.7, st, v)
    # Geschoss 4
    X, Y = 11., 9.2
    geschoss(X, Y, 32., 36.3)
    for s in (0, 2):
        paare(X, Y, 33.9, s, (-8.2, -3.2, 3.2, 8.2), h=1.3)
    for s in (1, 3):
        paare(X, Y, 33.9, s, (-7.4, 7.4), h=1.3)
    E = burgdach(N, st, 12.6, 10.8, 36.0, 1.9, 'rock', 1.7, tief=3.2, auf=.6, gold=True, rund=False)
    for s in (0, 2):
        gaube(N, st, s, 0., 10.8, .7, E, 3.9, 3.2, 3.2, (2, .5, .8), 1.05, gold=True, schwarz=.25, bild=True)
    # Geschoss 5: schwarzer Lack, goldene Tiger, Umgang
    X, Y = 9.4, 7.6
    geschoss(X, Y, 36.8, 41.0, 'schwarz')
    for i, (a, b) in enumerate(kanten(ring(X, Y))):
        F, L = rahmen(a, b)
        P = lambda u, z, v=.05: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)
        m = 5.9 if i % 2 == 0 else 4.6
        for v in (-1, 1) if st < 2 else ():
            u0, u1, v0, v1 = BILD['tiger']
            w = 2.35
            bildfeld(N, [P(v * m - w, 38.15), P(v * m + w, 38.15), P(v * m + w, 40.65), P(v * m - w, 40.65)], 'burg', (u0, u1, v0, v1) if v > 0 else (u1, u0, v0, v1))
        if st == 0:
            for u in (-L / 2 + .22, -m + 2.75, m - 2.75, L / 2 - .22):  # Pfosten mit Goldbeschlag
                quaderz(N, F, u - .18, u + .18, 0, .10, 37.4, 41.0, 'schwarz', 'hou')
                for z in (38.0, 39.4, 40.6):
                    quaderz(N, F, u - .24, u + .24, 0, .13, z - .16, z + .16, 'gold', 'h')
            for k in range(-6, 7):
                u = k * L / 13
                quaderz(N, F, u - .22, u + .22, .0, .95, 40.72, 40.98, 'schwarz', 'h')
                quaderz(N, F, u - .24, u + .24, .95, .99, 40.70, 40.98, 'gold', 'h')
    N.quader(-X - .95, -Y - .95, 40.98, X + .95, Y + .95, 41.22, 'schwarz')
    gelaender(N, ring(X + .82, Y + .82), 41.22, 1.1, st, mat='schwarz', spitze='gold', ueber=.25, pf=1.5)
    for a, b in kanten(ring(8.9, 7.1)):
        feld(N, a, b, 41.2, 44.6, 'dunkel')
        F, L = rahmen(a, b)
        n = round(L / 1.95)
        for k in range(n + 1) if st == 0 else ():
            u = -L / 2 + L * k / n
            quaderz(N, F, u - .11, u + .11, 0, .13, 41.2, 44.5, 'schwarz', 'hou')
            quaderz(N, F, u - .15, u + .15, 0, .16, 43.0, 43.25, 'gold', 'h')
        if st < 2:
            quaderz(N, F, -L / 2, L / 2, 0, .16, 43.7, 44.5, 'schwarz', 'h')
    T = burgdach(N, st, 11.2, 9.3, 44.6, 6.0, 'irimoya', 2.3, welle={0: (4.0, 1.35), 2: (4.0, 1.35)}, dg=3.6, auf=.75, schwarz=True, hb=.46, brett=.6, gold=True, putz=dict(fenster=(2, .7, 1.0), bild=True, schwarz=.35))
    for v in (-1, 1):
        shachi(N, v * (T.breit(0, T.D) - .45), 0., firstende(T, .46, .25), 2.6, st, v)
    return N


OSAKA = (34.687373, 135.525856, 95.)


def _osakafarben(M):
    weiss = (.78, .775, .74)
    farben(M, rot=weiss, weiss=weiss, ziegel=(.70, 1.10, .93), zhell=.36, reihe=.36, lackbild='PaintedWood009C')
    M.foto('sparrens', 'asien_sparren', 1.28, einfarbig=True, hell=.02, farbe=(1., 1., 1.02), schmutz=.1, var=.05, streifen=0, patina=0, kante=0, dichte=.35)
    M.farbton('schwarz', (.013, .013, .015), rau=.35, schmutz=.15, var=.1, streifen=.05, kante=.004, dichte=.6)
    M.farbton('fenstergrau', (.17, .175, .175), rau=.6, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.5)
    schriftfarben(M, 'burg')
    burgfarben(M, stein=(1.03, 1., .90), hell=.23)


def osaka(lib, aus):
    M = MalA('osaka-castle', lib, aus, name='Burg Ōsaka', gross=1.8, atlas=(2048, 1024, 512))
    _osakafarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _osaka(M, st), kaefig=(.12, .5, 1.4)[st])
    w = welt(*OSAKA)
    M.fertig(*OSAKA, wikidata='Q321242', name_lokal='大阪城天守閣', deckt=['osaka-castle'], sicht=6000, **boden(w, ((-25, -23), (47, -23), (47, 23), (-25, 23)), 33., 3., 20.), grund=[w(x, y) for x, y in ((-22.9, -20.9), (22.9, -20.9), (22.9, -9.4), (45., -9.4), (45., 9.4), (22.9, 9.4), (22.9, 20.9), (-22.9, 20.9))])


# ---------- Himeji ----------
def strebe(N, F, u, z0, z1, l, b=.17):
    """Geschwungene weiße Strebe unter der Traufe: unten an der Wand, oben l davor"""
    x, y, nx, ny = F
    P = lambda uu, v, z: (x - ny * uu + nx * v, y + nx * uu + ny * v, z)
    bahn = [(0., z0), (l * .38, z0 + (z1 - z0) * .30), (l, z1)]
    d = .20
    for (v0, a), (v1, c) in zip(bahn, bahn[1:]):
        lo, hi = u - b / 2, u + b / 2
        N.flaeche([P(lo, v0, a), P(lo, v1, c), P(hi, v1, c), P(hi, v0, a)][::-1], 'weiss')
        for s, uu in ((1, hi), (-1, lo)):
            q = [P(uu, v0, a), P(uu, v1, c), P(uu, v1, c + d), P(uu, v0, a + d)]
            N.flaeche(q[::-1] if s > 0 else q, 'weiss')


def _wand(N, st, X, Y, z0, z1, um=(0., 0.)):
    for a, b in kanten(ring(X, Y)):
        feld(N, (a[0] + um[0], a[1] + um[1]), (b[0] + um[0], b[1] + um[1]), z0, z1, 'weiss')


def _reihe(N, st, X, Y, z, seiten, us, b=.80, h=1.35, paar=True, n=2):
    """Fensterpaare mit weißen Stäben auf den genannten Seiten"""
    for s in seiten:
        F, _ = rahmen(*kanten(ring(X, Y))[s])
        for u in us:
            if st == 2:
                stabfenster(N, F, u, z, 2 * b if paar else b, h, 2)
                continue
            for k in ((-.62, .62) if paar else (0.,)):
                stabfenster(N, F, u + k * b, z, b, h, st, n=n if st == 0 else 1)


def _kleinturm(N, st, x, y, grad, zb, X, Y, z1, z2, z3, first, welle=None, fern=False):
    """Kleiner Turm von Himeji: zwei Geschosse unter einem Fußwalm, darüber das Obergeschoss mit Glockenfenstern. grad: Drehung des oberen Firsts"""
    G = Gestellt(N, x, y, grad)
    _wand(G, st, X, Y, zb, z1 + .3)
    _reihe(G, st, X, Y, zb + 2.2, (0, 1, 2, 3), (-X * .5, X * .5), .7, 1.1)
    if fern:
        st = 2
    burgdach(G, st, X + 1.35, Y + 1.35, z1, .95, 'rock', 1.4, tief=1.9, auf=.45, hb=.3, rund=False)
    _wand(G, st, X - .5, Y - .5, z1 + .5, z2 + .3)
    _reihe(G, st, X - .5, Y - .5, z1 + 1.15, (0, 1, 2, 3), (-X * .45, X * .45), .62, .95)
    Q = fern or burgdach(G, st, X + .75, Y + .75, z2, first - z2 - 3.1, 'irimoya', 1.3, dg=1.2, auf=.45, hb=.32, brett=.42, rund=False, welle=welle or {}, putz=dict(fenster=(2, .5, .7)))
    U, V = X * .70, Y * .70
    _wand(G, st, U, V, z1 + .5 if fern else z2, z3 + .3)
    if st < 2:
        for a, b in kanten(ring(U, V)):  # Glockenfenster (Kato-mado): schwarz gerahmt, oben geschweift
            F, _ = rahmen(a, b)
            for u in (-1.05, 1.05):
                P = lambda uu, zz, v: (F[0] - F[3] * uu + F[2] * v, F[1] + F[2] * uu + F[3] * v, zz)
                form = lambda r, v, dz=0.: [P(u + q * r, z3 - 2.15 + w * r + dz, v) for q, w in ((-.56, 0), (.56, 0), (.50, .55), (.44, .95), (.20, 1.18), (0, 1.38), (-.20, 1.18), (-.44, .95), (-.50, .55))]
                G.flaeche(form(1., .03), 'schwarz')
                G.flaeche(form(.78, .05, .08), 'weiss')
    T = burgdach(G, st, U + 1.35, V + 1.35, z3, first - z3, 'irimoya', 1.4, dg=1.25, auf=.5, hb=.36, brett=.42, rund=False, putz=dict(fenster=None))
    if st < 2:
        for v in (-1, 1):
            shachi(G, v * (T.breit(0, T.D) - .35), 0., firstende(T, .36, .25), 1.15, max(st, 1), v, 'rand')


def _gang(N, st, x, y, grad, A, B, zb, z1, first, fen=()):
    """Verbindungsbau zwischen den Türmen: weiße Wand, Stabfenster, Satteldach"""
    G = Gestellt(N, x, y, grad)
    _wand(G, st, A, B, zb, z1 + .3)
    _reihe(G, st, A, B, z1 - 1.9, (0, 2), fen, .62, 1.0)
    D = burgdach(G, st, A + .4, B + 1.2, z1, first - z1, 'kirizuma', 1.2, auf=.12, hb=.32, rund=False, ein=.3)
    giebelwand(D, -B, B, z1 - .2, 'weiss')


def _himeji(M, st):
    """Hauptturm von Himeji (1609) mit den drei kleinen Türmen: Schauseite Süden. Maße aus Karte und Fotos, Höhen ab Fuß des Steinsockels"""
    N = M.netz('himeji%d' % st)
    zs = 14.85
    burgsockel(N, ring(12.9, 10.), 0., zs, 4.7, st, krumm=1.6, block=.85)
    burgsockel(N, [(-26.2, -2.2), (-10., -2.2), (-10., 6.), (13.4, 6.), (13.4, 28.6), (-26.2, 28.6)], 0., 10.4, 3.4, max(st, 1), krumm=1.5, block=.85)
    z = lambda h: zs + h
    # Geschoss 1 mit Steinwurferkern an den Ecken und Streben unter der ersten Traufe
    X, Y = 12.8, 9.9
    _wand(N, st, X, Y, zs, z(4.3))
    _reihe(N, st, X, Y, z(1.45), (0, 2), (-8.6, -5.1, -1.7, 1.7, 5.1, 8.6))
    _reihe(N, st, X, Y, z(1.45), (1, 3), (-6., -2., 2., 6.))
    if st < 2:
        for a, b in kanten(ring(X, Y)):
            F, L = rahmen(a, b)
            for s in (-1, 1):  # ausgestellte Klappe unten offen
                P = lambda u, v, zz: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, zz)
                u0, u1 = sorted((s * (L / 2 - 2.5), s * (L / 2 + .45)))
                N.flaeche([P(u0, .55, z(.45)), P(u1, .55, z(.45)), P(u1, .02, z(1.75)), P(u0, .02, z(1.75))], 'weiss')
                for u, v in ((u0, 1), (u1, -1)):
                    q = [P(u, 0, z(.45)), P(u, .55, z(.45)), P(u, .02, z(1.75))]
                    N.flaeche(q if v > 0 else q[::-1], 'weiss')
                N.flaeche([P(u0, 0, z(.45)), P(u1, 0, z(.45)), P(u1, .55, z(.45)), P(u0, .55, z(.45))], 'dunkel')
            m = int((L / 2 - 1) / 1.95)
            for k in range(-m, m + 1) if st == 0 else ():
                strebe(N, F, k * 1.95, z(2.55), z(3.86), 1.15)
    burgdach(N, st, 14.3, 11.5, z(3.9), 1.45, 'rock', 1.65, tief=2.6, auf=.6, hb=.36, welle={3: (3.2, 1.0)}, rund=st == 0)
    # Geschoss 2 mit dem breiten Gitterfenster unter dem Schweifbogen
    X, Y = 11.7, 9.1
    _wand(N, st, X, Y, z(4.7), z(8.7))
    _reihe(N, st, X, Y, z(5.95), (0,), (-9.3, -6.2, 6.2, 9.3))
    _reihe(N, st, X, Y, z(5.95), (2,), (-9.3, -6.2, -2., 2., 6.2, 9.3))
    _reihe(N, st, X, Y, z(5.95), (1, 3), (-6.4, -2.2, 2.2, 6.4))
    F = (0., -Y, 0., -1.)
    quaderz(N, F, -4.4, 4.4, 0., .60, z(5.35), z(8.9), 'weiss', 'h')
    if st < 2:
        staebe(N, (-4.15, -Y - .60), (4.15, -Y - .60), z(5.75), z(8.55), 'weiss', st, t=.40, d=.17, vor=.03, dahinter='dunkel', tief=0.)
    Q = burgdach(N, st, 14.1, 11.5, z(8.3), 7.9, 'irimoya', 2.45, dg=1.7, auf=.7, hohl=.40, hb=.46, brett=.70, welle={0: (4.6, 1.55)}, rund=st == 0, putz=dict(fenster=(4, .62, 1.0)))
    if st < 2:
        for v in (-1, 1):
            shachi(N, v * (Q.breit(0, Q.D) - .45), 0., firstende(Q, .46, .25), 1.6, max(st, 1), v, 'rand')
    # Geschoss 3
    X, Y = 9.6, 7.9
    _wand(N, st, X, Y, z(9.2), z(13.7))
    _reihe(N, st, X, Y, z(10.95), (0, 2), (-7.6, -4.4, 4.4, 7.6))
    _reihe(N, st, X, Y, z(11.6), (0, 2), (0.,), .7, .8)
    C = burgdach(N, st, 12.0, 10.1, z(13.3), 2.5, 'rock', 2.45, tief=4.2, auf=.65, hb=.40, rund=False)
    for s in (0, 2) if st < 2 else (0,):
        for u in (-6.1, 6.1):
            gaube(N, st, s, u, 10.1, .8, C, 3.7, 2.9, 3.0, (2, .5, .62), 0, brett=.40, hb=.30)
    # Geschoss 4
    X, Y = 7.7, 6.0
    _wand(N, st, X, Y, z(14.6), z(18.7))
    _reihe(N, st, X, Y, z(16.1), (0, 2), (-3.9, 0., 3.9), .72, 1.15)
    _reihe(N, st, X, Y, z(16.1), (1, 3), (-2.6, 2.6), .72, 1.15)
    E = burgdach(N, st, 10.0, 8.3, z(18.3), 2.3, 'rock', 2.35, tief=3.8, auf=.6, hb=.38, rund=False, welle={1: (3.0, 1.1), 3: (3.0, 1.1)})
    for s in (0, 2) if st < 2 else (0,):
        gaube(N, st, s, 0., 8.3, .7, E, 3.7, 2.6, 2.7, (2, .5, .6), 0, brett=.40, hb=.30)
    # Geschoss 5: dunkle Öffnungen mit weißen Läden
    X, Y = 6.1, 4.5
    _wand(N, st, X, Y, z(19.6), z(24.7))
    for s, us in ((0, (-3.6, -1.8, 0., 1.8, 3.6)), (2, (-3.6, -1.8, 0., 1.8, 3.6)), (1, (-1.8, 0., 1.8)), (3, (-1.8, 0., 1.8))):
        F, L = rahmen(*kanten(ring(X, Y))[s])
        for u in us:
            quaderz(N, F, u - .42, u + .42, 0., .03, z(21.55), z(23.05), 'dunkel' if st < 2 else 'fenstergrau', 'houlr')
            if st == 0:
                quaderz(N, F, u + .42, u + 1.15, 0., .10, z(21.5), z(23.1), 'weiss', 'h')
        if st < 2:
            for zz in (21.32, 23.1):
                quaderz(N, F, -L / 2, L / 2, 0., .07, z(zz), z(zz + .16), 'weiss', 'h')
    T = burgdach(N, st, 8.0, 6.5, z(24.2), 5.3, 'irimoya', 2.05, dg=2.2, auf=.75, hohl=.36, hb=.46, brett=.62, rund=st == 0, welle={0: (2.5, 1.0), 2: (2.5, 1.0)}, putz=dict(fenster=(2, .55, .7)))
    for v in (-1, 1):
        shachi(N, v * (T.breit(0, T.D) - .45), 0., firstende(T, .46, .25), 2.1, st, v, 'rand')
    # die drei kleinen Türme und ihre Verbindungen
    s1 = (1, 2, 2)[st]
    _kleinturm(N, s1, -21., 3., 0., 10.4, 4.3, 4.0, z(1.4), z(4.1), z(8.2), z(11.0), {0: (1.9, .75)}, st == 2)
    _kleinturm(N, s1, -21., 22.4, 90., 10.4, 4.7, 4.5, z(1.4), z(4.1), z(8.4), z(11.6), {0: (1.9, .75)}, st == 2)
    if st < 2:
        _kleinturm(N, s1, 8., 24., 0., 10.4, 3.9, 3.7, z(.9), z(3.4), z(6.6), z(9.2))
    if st < 2:
        _gang(N, s1, -14.8, 3., 0., 2.2, 2.7, 10.4, z(1.2), z(3.4), (0.,))
        _gang(N, s1, -21.4, 12.6, 90., 5.7, 2.7, 10.4, z(1.6), z(4.0), (-3.6, 0., 3.6))
        _gang(N, s1, -6.4, 23.2, 0., 10.6, 2.9, 10.4, z(1.6), z(4.0), (-8., -4., 0., 4., 8.))
        _gang(N, s1, 8.4, 15.2, 90., 5.4, 2.7, 10.4, z(1.2), z(3.6), (-3., 3.))
    return N


HIMEJI = (34.839331, 134.69402, 5.)


def himeji(lib, aus):
    M = MalA('himeji-castle', lib, aus, name='Burg Himeji', gross=1.8, atlas=(2048, 1024, 512))
    weiss = (.80, .785, .74)
    farben(M, rot=weiss, weiss=weiss, ziegel=(1., 1.01, 1.05), zhell=.25, reihe=.34, lackbild='PaintedWood009C')
    M.farbton('schwarz', (.016, .015, .015), rau=.5, schmutz=.15, var=.1, streifen=.05, kante=.004, dichte=.6)
    M.farbton('fenstergrau', (.20, .20, .195), rau=.6, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.5)
    burgfarben(M, stein=(1.15, 1., .78), hell=.30)
    for st in (0, 1, 2):
        M.stufe(st, _himeji(M, st), kaefig=(.12, .5, 1.4)[st])
    w = welt(*HIMEJI)
    M.fertig(*HIMEJI, wikidata='Q188754', name_lokal='姫路城大天守', deckt=['himeji-castle'], sicht=8000, **boden(w, ((-31, -17), (19, -17), (19, 33), (-31, 33)), 46., 6., 55.), grund=[w(x, y) for x, y in ((-30., -6.), (-18.5, -6.), (-18.5, -15.6), (18.5, -15.6), (18.5, 32.4), (-30., 32.4))])


if __name__ == '__main__':
    arbeite(globals(), argumente())
