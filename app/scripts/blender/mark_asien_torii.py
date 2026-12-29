# Wahrzeichen: einzelne große Torii an den Strecken: Meiji-Schrein (helles Zypressenholz), Kasuga-Taisha (Zinnober), Nikko Tosho-gu (Granit). Bauteile in mark_teile_asien.py
# Eigene Achsen je Tor: Schauseite nach -y, z oben, Meter. Aufruf: blender -b --factory-startup -P mark_asien_torii.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente  # noqa: E402
from mark_teile_asien import UNTEN, MalA, arbeite, farben, kanten, quaderz, ring, riegel, steinlaterne, welt  # noqa: E402


def myojin(N, st, H, W, sp, r, mat, dach=None, hub=.5, neig=.028, stamm=None, sockel='stein', wappen=None, keil=True, ds=.085, dk=.075, nz=.735, nh=.075, nl=None, tafel=None, fuss=None):
    """Myojin-Torii: zwei nach innen geneigte Rundpfosten, Durchsteckbalken mit Keilen, Mittelstütze, Doppelbalken, dessen Enden sich aufschwingen.
    H: Höhe am Scheitel, W: Breite oben, sp: Achsabstand am Boden, r: Pfostenhalbmesser unten; ds, dk: Höhe von Unter- und Oberbalken (Anteil an H); nz, nh, nl: Lage, Höhe, halbe Länge des Durchsteckbalkens"""
    n, m = (24, 12, 6)[st], (24, 10, 4)[st]
    stamm = stamm or mat
    zk = H * (1 - ds - dk)  # Unterkante des Doppelbalkens
    kn = lambda z: neig * z
    b = N.mal.mats[stamm]['breite']
    um = max(1, round(2 * math.pi * r / b))
    for s in (-1, 1):
        zs = [UNTEN, 0., H * .3, H * .6, zk + .02] if st == 0 else [UNTEN, zk + .02]
        rs = [r * (1 - .13 * max(0., z) / zk) for z in zs]
        rg = [[(s * (sp / 2 - kn(max(0., z))) + math.cos(2 * math.pi * i / n) * q, math.sin(2 * math.pi * i / n) * q, z) for i in range(n)] for q, z in zip(rs, zs)]
        for (a, za), (c, zc) in zip(zip(rg, zs), zip(rg[1:], zs[1:])):
            for i in range(n):
                j = (i + 1) % n
                N.flaeche([a[i], a[j], c[j], c[i]], fuss[0] if fuss and zc <= fuss[1] else stamm, uv=[(za / b, um * i / n), (za / b, um * (i + 1) / n), (zc / b, um * (i + 1) / n), (zc / b, um * i / n)])
        x = s * sp / 2
        if sockel and st < 2:
            N.dreh([(r * 1.55, UNTEN), (r * 1.55, .10), (r * 1.42, .20), (r * 1.02, .24)] if st == 0 else [(r * 1.5, UNTEN), (r * 1.5, .16), (r, .22)], sockel, n=n, mitte=(x, 0.), zu=False)
        if st == 0:  # Ring unter dem Balken
            xo = s * (sp / 2 - kn(zk))
            N.dreh([(r * .87, zk - .30), (r * 1.03, zk - .28), (r * 1.03, zk - .10), (r * 1.10, zk - .08), (r * 1.10, zk + .02)], mat, n=n, mitte=(xo, 0.), zu=False) if dach else None
    # Durchsteckbalken, Keile, Mittelstütze
    z0, z1, L = H * nz, H * (nz + nh), nl or W * .43
    N.quader(-L, -r * .42, z0, L, r * .42, z1, mat)
    xs = sp / 2 - kn(z1)
    if keil and st < 2:
        for s in (-1, 1):
            for q in (-1, 1):
                for v in (-1, 1):
                    x0 = s * xs + q * r * .80
                    p = [(x0, v * r * .36, z1), (x0 + q * r * 1.1, v * r * .36, z1), (x0 + q * r * 1.1, v * r * .36, z1 + .01), (x0, v * r * .36, z1 + r * .42)]
                    N.flaeche(p if v * q < 0 else p[::-1], mat)
                p = [(x0, -r * .36, z1 + r * .42), (x0 + q * r * 1.1, -r * .36, z1 + .01), (x0 + q * r * 1.1, r * .36, z1 + .01), (x0, r * .36, z1 + r * .42)]
                N.flaeche(p if q > 0 else p[::-1], mat)
    N.quader(-r * .55, -r * .30, z1, r * .55, r * .30, zk + .02, mat, ohne='uo')
    # Doppelbalken: Unterbalken (Shimaki) und Oberbalken (Kasagi), Enden schräg geschnitten
    h = lambda t: hub * abs(t) ** 2.6
    la = [(mat, r * .62, zk, zk + H * ds, W / 2 * .925, W / 2 * .945), (mat, r * .86, zk + H * ds, H, W / 2 * .965, W / 2)]
    if dach:
        la.append((dach, r * 1.12, H, H + .10, W / 2 * 1.012, W / 2 * 1.018))
    for mt, d, u, o, l0, l1 in la:
        for i in range(m):
            ta, tb = 2 * i / m - 1, 2 * (i + 1) / m - 1
            A = lambda t, z, l, y: (t * l, y, z + h(t))
            for v in (-1, 1):
                p = [A(ta, u, l0, v * d), A(tb, u, l0, v * d), A(tb, o, l1, v * d), A(ta, o, l1, v * d)]
                N.flaeche(p if v < 0 else p[::-1], mt, plan=N.mal.plan((0, v, 0)))
            N.flaeche([A(ta, u, l0, d), A(tb, u, l0, d), A(tb, u, l0, -d), A(ta, u, l0, -d)], mt, plan=N.mal.plan((0, 0, -1)))
            if mt == la[-1][0] and o == la[-1][3]:
                f = d * .25 if dach else d
                N.flaeche([A(ta, o, l1, -d), A(tb, o, l1, -d), A(tb, o + (.16 if dach else .04), l1, 0.), A(ta, o + (.16 if dach else .04), l1, 0.)], mt)
                N.flaeche([A(tb, o, l1, d), A(ta, o, l1, d), A(ta, o + (.16 if dach else .04), l1, 0.), A(tb, o + (.16 if dach else .04), l1, 0.)], mt)
        for s in (-1, 1):
            p = [(s * l0, -d, u + h(1)), (s * l0, d, u + h(1)), (s * l1, d, o + h(1)), (s * l1, -d, o + h(1))]
            N.flaeche(p if s > 0 else p[::-1], mt)
    if wappen and st < 2:  # runde Beschläge am Unterbalken
        k = 16 if st == 0 else 8
        for x in (-sp / 2 + kn(zk), 0., sp / 2 - kn(zk)):
            zm, y = zk + H * ds * .52 + h(x / (W / 2)), r * .62
            for v in (-1, 1):
                P = lambda q, w, t: (x - v * math.cos(w) * q, v * (y + t), zm + math.sin(w) * q)
                ra = H * ds * .36
                ringe = [(ra, 0.), (ra, .05), (ra * .80, .09), (ra * .28, .07), (ra * .22, .11)] if st == 0 else [(ra, 0.), (ra * .9, .07)]
                for (q0, t0), (q1, t1) in zip(ringe, ringe[1:]):
                    for i in range(k):
                        w0, w1 = 2 * math.pi * i / k, 2 * math.pi * (i + 1) / k
                        N.flaeche([P(q0, w0, t0), P(q0, w1, t0), P(q1, w1, t1), P(q1, w0, t1)], wappen)
                N.flaeche([P(ringe[-1][0], 2 * math.pi * i / k, ringe[-1][1]) for i in range(k)], wappen)
    if tafel and st < 2:
        F = (0., -r * .62, 0, -1)
        zu, zo, b_ = zk - (zk - z1) - H * nh * .55, zk + H * ds * .4, r * .62
        quaderz(N, F, -b_, b_, .02, .12, zu, zo, tafel[0], 'h')
        for u0, u1, w0, w1 in ((-b_ - .07, b_ + .07, zo - .02, zo + .09), (-b_ - .07, b_ + .07, zu - .09, zu + .02), (-b_ - .07, -b_ + .03, zu, zo), (b_ - .03, b_ + .07, zu, zo)):
            quaderz(N, F, u0, u1, .02, .17, w0, w1, tafel[1], 'h')


def _einfassung(N, x, r, st, mat, h=.85):
    """Niedriger Lattenzaun um einen Pfostenfuß"""
    e = [(x + a, b) for a, b in ring(r, r)]
    for a, b in kanten(e) if st < 2 else ():
        for z in (.18, h * .72):
            riegel(N, a, b, z, z + .09, .07, mat)
        n = max(3, round(math.dist(a, b) / .24))
        for i in range(n) if st == 0 else ():
            t = i / n
            px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            q = .05 if i else .07
            N.quader(px - q, py - q, UNTEN if not i else .05, px + q, py + q, h * (1.12 if not i else .98), mat, ohne='u')


def _pfahllampe(N, x, y, st, mat='altholz', stein='stein'):
    """Laterne auf Steinpfeiler mit Kupferdach, wie sie den Weg zum Meiji-Schrein säumen"""
    n = (8, 6, 4)[st]
    N.dreh([(.40, UNTEN), (.40, .25), (.22, .30), (.17, 1.9), (.30, 2.0), (.30, 2.1)], stein, n=n, mitte=(x, y), zu=False)
    N.quader(x - .30, y - .30, 2.1, x + .30, y + .30, 2.85, mat, ohne='uo')
    if st == 0:
        for k in range(4):
            c, s = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
            quaderz(N, (x + c * .30, y + s * .30, c, s), -.20, .20, 0, .012, 2.22, 2.74, 'papier', 'h')
    N.dreh([(.28, 2.84), (.66, 2.84), (.70, 2.90), (.36, 3.08), (.10, 3.22), (.10, 3.34), (0, 3.36)], 'kupfer', n=4 if st else 8, mitte=(x, y), zu=False)


def _meiji(M, st):
    """Erstes Torii des Meiji-Schreins am Zugang von Harajuku: helles, unbemaltes Holz, drei Chrysanthemen-Beschläge"""
    N = M.netz('meiji%d' % st)
    myojin(N, st, 10.4, 14.8, 8.1, .54, 'balken', stamm='stamm', wappen='gold', hub=.62)
    for s in (-1, 1):
        _einfassung(N, s * 4.05, 1.05, st, 'balken') if st < 2 else None
        _pfahllampe(N, s * 8.2, .4, st)
    return N


MEIJI = (35.670206, 139.701847, 351.)


def meiji(lib, aus):
    M = MalA('meiji-jingu', lib, aus, name='Torii des Meiji-Schreins', gross=.9, atlas=(1024, 512, 256))
    alt = dict(einfarbig=True, schmutz=.20, var=.12, streifen=.30, moos=0, kante=.008, dichte=.7, nk=.45, dreck=(.10, .075, .05))
    M.foto('stamm', 'Wood051', 2.2, hell=.33, farbe=(1.30, 1., .66), **alt)
    M.foto('balken', 'Wood051', 2.0, hell=.35, farbe=(1.28, 1., .66), **alt)
    M.farbton('gold', (.58, .47, .22), rau=.4, schmutz=.3, var=.08, streifen=0, kante=.004, dichte=1.8)
    M.farbton('altholz', (.045, .035, .028), rau=.8, schmutz=.3, var=.15, streifen=.2, kante=.004, dichte=.6)
    M.farbton('papier', (.72, .66, .52), rau=.9, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.6)
    M.farbton('kupfer', (.13, .22, .18), rau=.65, schmutz=.35, var=.18, streifen=.3, kante=.004, dichte=.8)
    M.foto('stein', 'Granite002B', 1.6, einfarbig=True, hell=.34, farbe=(1.05, 1., .92), schmutz=.4, var=.12, streifen=.3, moos=.08, kante=.012, nk=.6)
    for st in (0, 1, 2):
        M.stufe(st, _meiji(M, st), kaefig=(.05, .25, .7)[st])
    w = welt(*MEIJI)
    M.fertig(*MEIJI, wikidata='Q287165', name_lokal='明治神宮 第一鳥居', deckt=['meiji-jingu'], sicht=1500, enge=[{'a': [0, -4.], 'b': [0, 4.], 'frei': 2.8, 'hoch': 7.}], grund=[w(x, y) for x, y in ring(9., 1.8)])


def _kasuga(M, st):
    """Ichi-no-Torii des Kasuga-Schreins: zinnoberrot mit schwarzem Dach auf dem Oberbalken, davor zwei hohe Steinlaternen auf Stufensockeln"""
    N = M.netz('kasuga%d' % st)
    myojin(N, st, 7.75, 11.4, 6.3, .52, 'lack', dach='schwarz', hub=.42, fuss=('fussrot', H_FUSS))
    for s in (-1, 1):
        x, y, z = s * 6.6, -2.2, 0.
        for i, (b, h) in enumerate(((1.45, .55), (1.20, .50), (.98, .50), (.78, .55))):
            N.quader(x - b, y - b, UNTEN if not i else z, x + b, y + b, z + h, 'stein', ohne='u')
            z += h
        steinlaterne(N, x, y, z, 2.9, st, 'stein')
    return N


H_FUSS = 0.
KASUGA = (34.682074, 135.834866, 90.)


def kasuga(lib, aus):
    M = MalA('kasuga-ichi-no-torii', lib, aus, name='Erstes Torii des Kasuga-Schreins', gross=.9, atlas=(1024, 512, 256))
    farben(M, rot=(.50, .075, .035))
    M.farbton('fussrot', (.42, .12, .075), rau=.9, schmutz=.3, var=.2, streifen=.2, kante=.004, dichte=.6)
    M.farbton('schwarz', (.040, .034, .032), rau=.8, schmutz=.3, var=.2, streifen=.2, kante=.004, dichte=.7)
    for st in (0, 1, 2):
        M.stufe(st, _kasuga(M, st), kaefig=(.05, .25, .7)[st])
    w = welt(*KASUGA)
    M.fertig(*KASUGA, name_lokal='春日大社 一之鳥居', deckt=['kasuga-ichi-no-torii'], sicht=1500, enge=[{'a': [0, -3.5], 'b': [0, 3.5], 'frei': 2.2, 'hoch': 5.2}], grund=[w(x, y) for x, y in ((-8.2, -3.8), (8.2, -3.8), (8.2, -.6), (6.2, .8), (-6.2, .8), (-8.2, -.6))])


def _nikko(M, st):
    """Steinernes Torii vor dem Tosho-gu in Nikko (1618), Granit, 9,2 m hoch, mit bronzener Namenstafel"""
    N = M.netz('nikkotorii%d' % st)
    myojin(N, st, 9.2, 13.4, 6.9, .58, 'granit', hub=.60, neig=.030, sockel='granit', tafel=('bronze', 'gold'), nz=.70, nh=.082, nl=5.6)
    return N


NIKKO = (36.756446, 139.599513, 351.)


def nikko(lib, aus):
    M = MalA('nikko-ishidorii', lib, aus, name='Steintorii des Toshogu in Nikko', gross=.9, atlas=(1024, 512, 256))
    M.foto('granit', 'Granite002B', 1.8, einfarbig=True, hell=.27, farbe=(1.06, 1., .90), schmutz=.55, var=.20, streifen=.50, moos=.12, kante=.015, nk=.9, dreck=(.07, .068, .055))
    M.farbton('bronze', (.035, .050, .042), rau=.5, schmutz=.3, var=.15, streifen=.1, kante=.004, dichte=1.2)
    M.farbton('gold', (.60, .42, .13), rau=.4, schmutz=.35, var=.1, streifen=0, kante=.004, dichte=1.4)
    for st in (0, 1, 2):
        M.stufe(st, _nikko(M, st), kaefig=(.05, .25, .7)[st])
    w = welt(*NIKKO)
    M.fertig(*NIKKO, name_lokal='日光東照宮 石鳥居', deckt=['nikko-ishidorii'], sicht=1500, enge=[{'a': [0, -4.], 'b': [0, 4.], 'frei': 2.2, 'hoch': 6.}], grund=[w(x, y) for x, y in ring(5., 1.2)])


if __name__ == '__main__':
    arbeite(globals(), argumente())
