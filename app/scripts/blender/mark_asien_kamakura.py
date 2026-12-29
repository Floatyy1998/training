# Wahrzeichen Kamakura: Großer Buddha (Amida, Bronze, 1252) auf seinem Steinsockel. Die Figur entsteht aus weich verschmolzenen Grundkörpern (mark_figur.feld), Falten und Lider als Verschiebung des Felds
# Eigene Achsen: Blick nach -y, z oben, Meter. Aufruf: blender -b --factory-startup -P mark_asien_kamakura.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mark import R, argumente  # noqa: E402
from mark_teile_asien import UNTEN, MalA, arbeite, boden, kanten, quaderz, rahmen, welt  # noqa: E402

beide = lambda *t: [(q[0],) + tuple((s * p[0], *p[1:]) if isinstance(p, tuple) and k < (2 if q[0] in 'kz' else 1) else p for k, p in enumerate(q[1:])) for q in t for s in (1, -1)]


def _locken(c=(0, .15, .40), r=.128):
    """Schneckenlocken in Ringen auf Schädel und Scheitelhöcker, oberhalb des Haaransatzes"""
    koerper = (((0, .15, .45), (1.29, 1.47, 1.32)), ((0, .30, 1.12), (1.0, 1.05, .74)))
    T = []
    for i in range(16):
        el = math.radians(-34 + 8.6 * i)
        if el > math.pi / 2 + .05:
            break
        n = max(1, round(2 * math.pi * math.cos(el) * 1.42 / (2 * r * .93)))
        for j in range(n):
            a = 2 * math.pi * (j + .5 * (i % 2)) / n
            d, q = np.array((math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), math.sin(el))), 0.
            for m, h in koerper:  # Strahl aus der Kopfmitte bis zur äußeren Hülle
                o, v = (np.array(c) - m) / h, d / h
                A, B, C = v @ v, 2 * o @ v, o @ o - 1
                w = B * B - 4 * A * C
                q = max(q, (-B + math.sqrt(w)) / (2 * A)) if w > 0 else q
            p = np.array(c) + d * q
            w = abs((math.degrees(a) + 180) % 360 - 180)  # 0 = Stirn
            if p[2] > (.92 if w < 42 else .92 - .62 * (w - 42) / 38 if w < 80 else .30 - 1.2 * min(1., (w - 80) / 35)):
                T.append(('e', tuple(p + d * r * .25), (r, r, r * 1.02)))
    return T


def _kopf():
    T = [.10, ('e', (0, .15, .45), (1.27, 1.45, 1.30)), ('e', (0, .30, 1.12), (.98, 1.03, .72)), ('e', (0, -.22, -.20), (1.12, 1.10, 1.22)), .22, ('e', (0, -.32, -.88), (.94, .86, .60)), ('e', (0, -.30, .40), (1.02, 1.02, .80)), .20] + beide(('e', (.54, -.78, -.52), (.50, .38, .50)))
    T += [.16] + beide(('k', (.13, -1.30, .24), (.36, -1.33, .44), .05, .055), ('k', (.36, -1.33, .44), (.66, -1.20, .47), .055, .05), ('k', (.66, -1.20, .47), (.95, -.93, .30), .05, .03))  # Brauen
    T += [.07] + beide(('e', (.52, -1.03, .02), (.43, .22, .20)))  # Lider
    T += [.14, ('k', (0, -1.27, .26), (0, -1.55, -.34), .085, .135), .08, ('e', (0, -1.56, -.40), (.165, .15, .125))] + beide(('e', (.17, -1.42, -.43), (.105, .12, .085)))  # Nase
    T += [.07, ('e', (.10, -1.235, -.80), (.23, .12, .070)), ('e', (-.10, -1.235, -.80), (.23, .12, .070)), ('e', (0, -1.215, -.945), (.23, .12, .075)), .25, ('e', (0, -1.02, -1.24), (.36, .26, .20))]  # Lippen, Kinn
    T += [.02, ('e', (0, -1.325, .66), (.105, .08, .105))]  # Stirnmal
    T += [.05] + beide(('e', (1.20, .10, .02), (.15, .40, .58)), ('k', (1.28, -.18, -.35), (1.24, -.16, -1.12), .095, .085), ('k', (1.28, .22, -.35), (1.24, .06, -1.12), .11, .085), ('e', (1.24, -.05, -1.15), (.10, .15, .10)), ('r', (1.31, .06, .08), (1, .12, 0), .32, .065))  # Ohren mit langen Läppchen
    return T + [.015] + _locken() + [.02, ('e', (0, -.66, 1.42), (.27, .14, .19))]


def _neige(T, um, grad):
    """Teile um die x-Achse durch um drehen (Kopf senken), dazu verschoben: gerechnet im Ursprung, dann nach um"""
    c, s = math.cos(R(grad)), math.sin(R(grad))
    d = lambda p: (p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c)
    f = lambda p: tuple(a + b for a, b in zip(d([a * b for a, b in zip(p, MASS)]), um))
    g = lambda r: tuple(a * b for a, b in zip(r, MASS))
    aus = []
    for t in T:
        if not isinstance(t, tuple):
            aus.append(t)
        elif t[0] == 'k':
            aus.append(('k', f(t[1]), f(t[2]), *t[3:]))
        elif t[0] == 'r':
            aus.append(('r', f(t[1]), d(t[2]), *t[3:]))
        else:
            aus.append((t[0], f(t[1]), t[2]) if t[2][0] == t[2][1] else (t[0], f(t[1]), g(t[2]), ('x', grad)))
    return aus


KOPF, SENKT, MASS = (0, -.52, 8.80), 13., (1.14, 1.12, 1.21)


def buddha(h=.06):
    """Sitzende Figur, 11,4 m hoch, 9,1 m breit, Unterkante z = 0. Liefert Punkte und Vierecke der Haut im Raster h"""
    from mark_figur import feld
    from mark_teile_asien import reine_haut
    T = [.50, ('e', (0, 1.0, 1.35), (3.0, 2.0, 1.5)), ('e', (0, .95, 3.4), (2.25, 1.70, 2.6)), ('e', (0, .62, 5.3), (2.35, 1.55, 1.75)), ('k', (0, .70, 6.25), (1.62, .72, 5.72), 1.05, 1.0), ('k', (0, .70, 6.25), (-1.62, .72, 5.72), 1.05, 1.0), ('e', (0, .62, 6.75), (1.35, 1.0, .60))]
    T += beide(('e', (2.95, -1.0, .95), (1.60, 1.75, .98)), ('e', (3.3, -.6, .85), (1.25, 1.5, .85))) + [('k', (-2.4, -2.15, .82), (2.4, -2.15, .82), .82, .82), ('e', (0, -1.6, 1.0), (2.2, 1.5, .95))]
    T += [.42] + beide(('k', (2.02, .70, 5.60), (2.30, .20, 3.1), .92, .84), ('k', (2.28, -.05, 2.85), (1.10, -1.95, 2.25), .76, .46), ('e', (2.15, -.55, 2.15), (.95, 1.25, .75)))
    T += [.12, ('k', (-1.05, -2.35, 2.02), (1.05, -2.35, 2.02), .32, .32), ('e', (0, -2.45, 1.86), (.95, .52, .26)), .05] + beide(('q', (.30, -2.60, 2.26), (.26, .14, .20), .10), ('k', (.72, -2.45, 2.30), (.10, -2.56, 2.56), .12, .085), ('k', (.62, -2.74, 1.98), (.08, -2.80, 1.98), .11, .10), ('k', (.62, -2.78, 1.76), (.08, -2.82, 1.76), .10, .09))
    T += [.18, ('k', (0, .30, 6.9), (0, -.12, 8.0), .88, .80), .05, ('r', (0, .14, 7.18), (0, .36, 1), .84, .10), ('r', (0, .02, 7.46), (0, .36, 1), .82, .10)]
    T += _neige(_kopf(), KOPF, SENKT)
    D, u = feld(T, h, .3)
    X, Y, Z = np.meshgrid(*[np.arange(n) * h + o for n, o in zip(D.shape, u)], indexing='ij', sparse=True)
    ax = np.abs(X)
    st = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    grat = lambda t, p=1.4: (.5 + .5 * np.cos(2 * math.pi * t)) ** p
    # Gewand: Ausschnitt in U-Form bis unter die Brust, Saum, dazu gleichlaufende Falten über Schultern, Arme und Bauch
    q = np.where(Z < 5.6, (np.maximum(ax / 1.06, 1e-6) ** 2.5 + np.maximum((5.6 - Z) / 1.62, 0) ** 2.5) ** .4, ax / (1.06 - .10 * np.clip((Z - 5.6) / 1.6, 0, 1)))
    s = (q - 1) * 1.06
    vorn, rumpf = 1 - st(.7, 1.5, Y), st(1.9, 2.3, Z) * (1 - st(7.05, 7.35, Z))
    kleid = st(-.04, .04, s)
    welle = .5 + .5 * np.sin(1.7 * X + .9 * Z)
    ph = s / .36 + .30 * np.sin(2.3 * s + .5) + .05 * np.sin(2.2 * Z + np.sign(X))  # ungleiche Abstände, wechselnde Tiefe
    tief = (.45 + .55 * np.sin(2.9 * s + .35 * Z + .8 * np.sign(X)) ** 2) * (1 - .55 * st(4.6, 5.8, Z) * st(.7, 1.1, s))
    D += vorn * rumpf * (.13 * kleid + .07 * np.exp(-((s - .12) / .09) ** 2) + kleid * st(.2, .4, s) * (.12 * tief * (1 - .70 * st(1.2, 2.2, s)) * grat(ph) + .05 * st(1.0, 1.6, s) * grat(s / .60 + .15 * welle, 1.) - .05))
    brust = (1 - kleid) * vorn * rumpf  # Brustmuskeln und Mittelrinne
    D += brust * (-.05 * np.exp(-((Z - 4.95 - .22 * np.cos(ax * 3.2)) / .07) ** 2) * st(.08, .25, ax) - .035 * np.exp(-(X / .10) ** 2) * st(4.6, 5.0, Z) * (1 - st(6.2, 6.6, Z)))
    # Beine: Bögen, die von den Knien zur Mitte schwingen, in der Mitte ein überhängendes Tuch
    bein, mitte = (1 - st(1.75, 2.05, Z)) * (1 - st(-.4, .5, Y)), 1 - st(1.45, 1.55, ax + .22 * np.cos(Z * 2.6))
    r1, r2 = np.hypot((ax - .55) / 3.3, (2.25 - Z) / 1.95), np.hypot(X / 1.5, (2.75 - Z) / 1.95)
    D += bein * ((1 - mitte) * .13 * (.35 + .65 * np.sin(3.1 * r1 + 1.1 * ax) ** 2) * (1 - .6 * st(3.2, 4.3, ax)) * grat(r1 / .175 + .15 * np.sin(1.7 * ax) + .2 * np.sin(6 * r1)) + mitte * (.10 + .11 * (1 - st(1.35, 1.6, Z)) * (.5 + .5 * np.sin(5 * r2 + 1) ** 2) * grat(r2 / .165 + .12 * np.sin(2 * X))) - .05)
    # Rücken: lange, leicht schräge Bahnen; auf den Unterarmen Querfalten
    hint = st(1.0, 1.9, Y) * st(.3, .8, Z) * (1 - st(6.6, 7.1, Z))
    D += hint * .06 * (grat((X + .10 * (Z - 3)) / .62) - .3)
    arm = (1 - st(-.3, .1, Y)) * st(1.2, 1.5, ax) * st(1.95, 2.2, Z) * (1 - st(3.1, 3.6, Z))
    D += arm * .055 * (grat((ax + .55 * Y - .8 * Z) / .36) - .3)
    # Gesicht: Lidspalten, Mund, Rille unter der Unterlippe (in Kopfachsen)
    c, si = math.cos(R(SENKT)), math.sin(R(SENKT))
    y, z = ((Y - KOPF[1]) * c + (Z - KOPF[2]) * si) / MASS[1], (-(Y - KOPF[1]) * si + (Z - KOPF[2]) * c) / MASS[2]
    v = 1 - st(-.75, -.55, y)
    D -= v * .065 * np.exp(-((z + .045 - .55 * (ax - .54) ** 2 + .04 * (ax - .5)) / .032) ** 2) * st(.12, .20, ax) * (1 - st(.90, 1.02, ax))
    D -= v * .030 * np.exp(-((z - .235 + .75 * (ax - .54) ** 2) / .035) ** 2) * st(.14, .26, ax) * (1 - st(.84, 1.0, ax))
    D -= v * .05 * np.exp(-((z + .880 + .03 * np.cos(ax * 9)) / .026) ** 2) * (1 - st(.24, .36, ax))
    D -= v * .03 * np.exp(-((z + 1.09) / .06) ** 2) * (1 - st(.18, .34, ax))
    P, Q = reine_haut(D, u, h)
    P = np.array(P, float)  # Schultern und Ärmel breit (auf den Fotos sieben Zehntel der Kniebreite), Knie etwas, Brust und Hals kaum
    ax, z = np.abs(P[:, 0]), P[:, 2]
    P[:, 0] *= 1 + st(.6, 2.3, ax) * (.08 + .20 * st(1.5, 2.8, z)) * (1 - st(6.9, 7.3, z))
    return P, Q


# ---------- Aufstellung ----------
def _vieleck(b, t, e, ex=None):
    """Achteckiger Grundriss: halbe Breite b, halbe Tiefe t, abgeschrägte Ecken um e (in x um ex)"""
    x = ex or e
    return [(-b + x, -t), (b - x, -t), (b, -t + e), (b, t - e), (b - x, t), (-b + x, t), (-b, t - e), (-b, -t + e)]


def _mauer(N, r, z0, z1, mat, deckel=None, innen=None):
    for a, b in kanten(r):
        F, L = rahmen(a, b)
        P = lambda u, z: (F[0] - F[3] * u, F[1] + F[2] * u, z)
        N.flaeche([P(-L / 2, z0), P(L / 2, z0), P(L / 2, z1), P(-L / 2, z1)], mat)
    if deckel:
        N.flaeche([(x, y, z1) for x, y in r], deckel)


def _sockel(M, st):
    N = M.netz('sockel%d' % st)
    r = _vieleck(6.1, 4.9, 1.7, 1.5)
    _mauer(N, r, UNTEN, 1.62, 'quader')
    aus = [(x * 1.025, y * 1.03) for x, y in r]
    _mauer(N, aus, 1.60, 2.02, 'deckstein', 'deckstein')
    N.flaeche([(x, y, 1.60) for x, y in aus][::-1], 'deckstein')
    k0, k1 = _vieleck(8.6, 7.4, 3.0, 2.6), _vieleck(8.1, 6.9, 2.8, 2.4)  # niedrige Einfassung ringsum
    _mauer(N, k0, UNTEN, .55, 'deckstein')
    for (a, b), (c, d) in zip(kanten(k0), kanten(k1)):
        N.flaeche([(*a, .55), (*b, .55), (*d, .55), (*c, .55)], 'deckstein')
        N.flaeche([(*d, 0), (*c, 0), (*c, .55), (*d, .55)], 'deckstein')
    if st < 2:  # Räuchergefäß auf Lotosfuß vor der Figur, zwei Bronzelotos daneben
        N.dreh([(1.15, UNTEN), (1.15, .42)], 'deckstein', n=8, mitte=(0., -9.8))
        N.dreh([(.92, .42), (.88, .60), (.55, .92), (.30, 1.02), (.27, 1.30), (.46, 1.42), (.62, 1.58), (.80, 1.86), (.86, 2.12), (.82, 2.36), (.66, 2.52), (.60, 2.56), (.30, 2.66), (.02, 2.70)], 'dunkelbronze', n=(20, 10)[st], mitte=(0., -9.8))
        for s in (-1, 1):
            N.dreh([(.30, .55), (.10, .9), (.07, 1.9), (.22, 2.15), (.42, 2.55), (.30, 2.75), (.10, 2.6)], 'dunkelbronze', n=(12, 6)[st], mitte=(s * 7.2, -7.0), zu=False)
        for s in (-1, 1):  # offene Luken im Rücken
            F = (s * .62, 2.78, 0, 1)
            quaderz(N, F, -.36, .36, -.6, .10, 6.65, 7.75, 'dunkel', 'h')
            quaderz(N, (F[0] + s * .62, 3.0, 0, 1), -.28, .28, 0, .06, 6.6, 7.8, 'bronze')
    return N


def _bronze(M):
    """Bronze mit Patina: helles Graugrün, dunkle Läufer unter Kanten und Falten"""
    M.farbton('bronze', (.150, .235, .185), rau=.62, schmutz=.55, var=.30, streifen=.75, kante=.006, dichte=1.3, dreck=(.030, .045, .038))
    M.farbton('dunkelbronze', (.055, .070, .060), rau=.5, schmutz=.4, var=.2, streifen=.3, kante=.006, dichte=1.)
    M.farbton('dunkel', (.012, .012, .012), rau=.9, schmutz=0, var=0, streifen=0, kante=0, dichte=.2)
    M.foto('quader', 'sandstone_blocks_05', 3.6, einfarbig=True, hell=.20, farbe=(1.08, 1., .86), schmutz=.45, var=.22, streifen=.35, moos=.08, kante=.01, nk=1., dichte=.7)
    M.foto('deckstein', 'Granite002B', 1.6, einfarbig=True, hell=.24, farbe=(1.06, 1., .90), schmutz=.45, var=.18, streifen=.25, moos=.08, kante=.015, nk=.7, dichte=.8)


KAMAKURA = (35.316848, 139.535721, 9.5)


def daibutsu(lib, aus):
    from mark_figur import figur
    M = MalA('great-buddha-of-kamakura', lib, aus, name='Großer Buddha von Kamakura', gross=1.6, atlas=(2048, 1024, 512))
    M.winkel = 40.  # enger zerlegen: an Händen und Nase klappten die Blöcke sonst übereinander und backten dunkle Flecken
    _bronze(M)
    P, Q = buddha(.042)
    P = np.asarray(P, float)
    P[:, 2] += 2.0
    v = M.material(figur(P, Q, name='buddha'), 'bronze')
    gesicht = lambda p: (p[:, 2] > 9.6) & (p[:, 1] < -.2)
    bau = [_sockel(M, st) for st in (0, 1, 2)]
    for st in (0, 1, 2):
        N = M.netz('buddha%d' % st)
        N.aus(M.dezimiere(v, (24000, 4600, 700)[st], 'b%d' % st, wichtig=(gesicht, .38) if st < 2 else None), 'bronze')
        M.stufe(st, [bau[st], N], quelle=[M.objekt([bau[0]], 'fein'), v], kaefig=(.16, .32, .7)[st])
    w = welt(*KAMAKURA)
    M.fertig(*KAMAKURA, wikidata='Q12366269', name_lokal='鎌倉大仏', deckt=['great-buddha-of-kamakura'], sicht=3000, **boden(w, _vieleck(10., 12., 3.), 26.4, 1., 8.), grund=[w(x, y) for x, y in _vieleck(9., 11., 3.)])


if __name__ == '__main__':
    arbeite(globals(), argumente())
