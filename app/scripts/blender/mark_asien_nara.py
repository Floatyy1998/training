# Wahrzeichen Nara: Todai-ji (Halle des Großen Buddha, Großes Südtor), Pagode des Kofuku-ji. Bauteile in mark_teile_asien.py
# Eigene Achsen je Bau: Schauseite nach -y, z oben, Meter. Aufruf: blender -b --factory-startup -P mark_asien_nara.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente  # noqa: E402
from mark_teile_asien import (BILD, UNTEN, Dach, MalA, Ohne, konsolkranz, steinlaterne, arbeite, boden, arm, farben, feld, gelaender, kanten, karahafu, namenstafel, pagode, quaderz, rahmen, riegel, ring, saeule, schriftfarben, staebe, treppe, welt)  # noqa: E402
from mark_figuren_asien import ACHSEN, haut_netz, waechter  # noqa: E402

nix = lambda *a, **k: None


def holzfarben(M, dunkel=.040, rot=(.125, .060, .042), feldhell=.40, feldton=(1.05, 1., .90), holzton=(1.24, 1., .80), **kw):
    """Unbemaltes, dunkel gewordenes Holz, rötliche Balken mit Resten der Bemalung, verwitterter Putz, helle Bretter"""
    farben(M, rot=rot, lackbild='weathered_planks', weiss=tuple(feldhell * c for c in feldton), **kw)
    alt = dict(einfarbig=True, schmutz=.35, var=.20, streifen=.30, moos=0, kante=.008, dichte=.8, nk=.7)
    s = sum(a * b for a, b in zip(rot, (.2126, .7152, .0722)))
    M.foto('holz', 'weathered_planks', 1.8, hell=dunkel, farbe=holzton, **alt)
    M.foto('balken', 'weathered_planks', 1.6, hell=s, farbe=tuple(c / s for c in rot), **alt)
    M.foto('bretter', 'weathered_planks', 2.2, hell=.36, farbe=(1.01, 1., .95), **{**alt, 'schmutz': .25})
    M.foto('kassette', 'weathered_planks', 1., hell=s * .8, farbe=tuple(c / s for c in rot), gitter=(2, .42, .10, .08), **{**alt, 'dichte': .3})
    M.farbton('gelb', (.52, .35, .070), rau=.6, schmutz=.3, var=.08, streifen=.05, kante=0, dichte=.7)


def steckarme(N, X, Y, z, n, sp, hs, st, w=.32, q=1.05, holz='balken', putz='weiss', quer=(2, 4, 6), binder=(4,), balken=1.5, hoch=.55, zwischen=False, ueber=.9, kopf=None):
    """Kragwerk im großen Stil (Daibutsuyo): aus jeder Säule stecken n Arme übereinander, jeder um sp weiter nach außen und um hs höher, mit Blöcken und Querarmen; außen die Fußpfette.
    Dazwischen Putzfelder mit Balken alle balken Meter. binder: Stufen mit durchlaufenden Längsbalken vor der Wand, zwischen: zusätzliche Konsolen in Feldmitte. Liefert (Ausladung, Oberkante)"""
    ax, ay, h, oben = X[-1], Y[-1], hs * .60, z + n * hs
    e = lambda F, u: (F[0] - F[3] * u, F[1] + F[2] * u, F[2], F[3])
    for seite, (a, b) in enumerate(kanten(ring(ax, ay))):
        F0, L = rahmen(a, b)
        lagen = X if seite % 2 == 0 else Y
        feld(N, a, b, z - .02, oben + ueber, putz)
        for k in range(max(1, round((oben - z) / balken)) if st < 2 else 0):
            riegel(N, a, b, z + k * balken + balken - hoch, z + k * balken + balken, .24 if st else .30, holz, ohne='h')
        if st == 2:
            continue
        for k in sorted({*binder, n}):
            riegel(N, a, b, z + (k - 1) * hs + h + .04, z + k * hs + .16, w * .9, holz, vor=k * sp, lang=k * sp + .5)
        for u in lagen:
            F = e(F0, u)
            if st == 1:  # mittlere Stufe: ein Keil für den ganzen Stapel
                P = lambda uu, v, zz: (F[0] - F[3] * uu + F[2] * v, F[1] + F[2] * uu + F[3] * v, zz)
                v, m = n * sp + .3, w * .62
                N.flaeche([P(-m, 0, z), P(m, 0, z), P(m, v, oben - hs * .8), P(-m, v, oben - hs * .8)], holz)
                for s in (-1, 1):
                    t = [P(s * m, 0, z), P(s * m, v, oben - hs * .8), P(s * m, v, oben), P(s * m, 0, oben)]
                    N.flaeche(t if s > 0 else t[::-1], holz)
                N.flaeche([P(-m, v, oben - hs * .8), P(m, v, oben - hs * .8), P(m, v, oben), P(-m, v, oben)], holz)
                continue
            for k in range(1, n + 1):
                zk = z + (k - 1) * hs
                arm(N, F, k * sp + w * .9, w, zk, h, holz, vorn=True)
                if k in quer:
                    arm(N, F, q, w * .9, zk + h - hs * .10, h * .9, holz, v=k * sp, ohne='h')
                    for uu in (-q + w * .7, q - w * .7):
                        quaderz(N, F, uu - w * .7, uu + w * .7, k * sp - w * .6, k * sp + w * .6, zk + h * 1.74, zk + hs + h * .55, holz, 'oh')
                else:
                    quaderz(N, F, -w * .75, w * .75, k * sp - w * .7, k * sp + w * .7, zk + h, zk + hs + .01, holz, 'o')
                if kopf:
                    quaderz(N, F, -w * .30, w * .30, k * sp + w * .9, k * sp + w * .95, zk + h * .5, zk + h, kopf, 'hulr')
        if st:
            continue
        for u0, u1 in zip(lagen, lagen[1:]) if zwischen else ():  # Konsolen in der Mitte des Felds, flach vor der Wand
            F = e(F0, (u0 + u1) / 2)
            for k in range(max(1, round((oben - z) / balken))):
                zk, b_ = z + k * balken, min(1.15, (u1 - u0) * .17) * (1 if k % 2 else .8)
                quaderz(N, F, -w * .8, w * .8, 0, .30, zk - .02, zk + .28, holz, 'uh')
                arm(N, F, b_, .34, zk + .26, .36, holz, v=.14, ohne='h')
                for uu in (-b_ + .2, 0, b_ - .2):
                    quaderz(N, F, uu - .2, uu + .2, 0, .34, zk + .60, zk + balken - hoch + .02, holz, 'ohu')
        dx, dy = F0[2] - F0[3], F0[3] + F0[2]  # Eckarme in der Diagonale
        Fd = (b[0], b[1], dx * .7071, dy * .7071)
        for k in range(1, n + 1):
            arm(N, Fd, k * sp * 1.414 + w, w * 1.1, z + (k - 1) * hs, h, holz, vorn=True)
            quaderz(N, Fd, -w * .8, w * .8, k * sp * 1.414 - w * .8, k * sp * 1.414 + w * .8, z + (k - 1) * hs + h, z + k * hs + .01, holz, 'o')
    return n * sp, oben + .16


def shibi(N, x, y, z, h, st, s, mat='gold', dick=.95):
    """Vergoldeter Fischschwanz am Ende des Firsts: steigt außen gewölbt auf und rollt sich mit der Spitze nach innen; s: Seite (+1 / -1)"""
    um = [(-1.05, 0), (.78, 0), (1.02, .20), (1.10, .42), (1.0, .64), (.72, .84), (.28, .97), (-.25, 1.0), (-.72, .93), (-.98, .80), (-.70, .78), (-.36, .74), (-.12, .62), (-.05, .46), (-.20, .32), (-.60, .25), (-.98, .22)]
    um = [(u * h * .36, w * h) for u, w in (um if st == 0 else um[:1] + um[1::2] if st == 1 else [um[0], um[1], um[3], um[6], um[9], um[13]])]
    P = lambda u, v, w: (x + s * u, y + v * (1 - .45 * w / h), z + w)
    a, b = [P(u, -dick / 2, w) for u, w in um], [P(u, dick / 2, w) for u, w in um]
    N.flaeche(a if s > 0 else a[::-1], mat)
    N.flaeche(b[::-1] if s > 0 else b, mat)
    for i in range(len(um)):
        j = (i + 1) % len(um)
        t = [a[j], a[i], b[i], b[j]]
        N.flaeche(t if s > 0 else t[::-1], mat)
    if st == 0:  # Schuppenrippen auf den Flanken
        for v in (-1, 1):
            for k in range(5):
                w0, u0 = h * (.12 + .13 * k), h * .36
                q = [P(uu, v * (dick / 2 + .02), ww) for uu, ww in ((u0 * -.02, w0 + .02), (u0 * .95, w0 + h * .06), (u0 * .95, w0 + h * .10), (u0 * -.02, w0 + h * .05))]
                N.flaeche(q if v * s < 0 else q[::-1], 'bronze')


# ---------- Todai-ji: Halle des Großen Buddha ----------
def _bronzelaterne(N, x, y, st):
    """Achteckige Bronzelaterne vor der Halle (8. Jahrhundert), 4,6 m hoch, auf steinernem Podest"""
    N.quader(x - 2.6, y - 2.6, UNTEN, x + 2.6, y + 2.6, .35, 'stein', ohne='u')
    pr = [(1.25, .35), (1.25, .75), (.95, .85), (.34, 1.05), (.28, 1.45), (.34, 1.85), (.95, 2.05), (1.02, 2.22), (.80, 2.24), (.80, 3.35), (.86, 3.40), (1.55, 3.36), (1.50, 3.46), (.55, 3.95), (.16, 4.05), (.16, 4.18), (.34, 4.32), (.30, 4.55), (.03, 4.85)]
    N.dreh(pr if st == 0 else pr[1:3] + pr[4:5] + pr[6:7] + pr[8:10] + pr[11:12] + pr[13:15] + pr[-1:], 'patina', n=8, mitte=(x, y), zu=False)


def _daibutsuden(M, st):
    """Zwei gewaltige Dächer über sieben mal sieben Feldern, First mit goldenen Fischschwänzen, vorn über der Mitte der geschwungene Giebel"""
    N = M.netz('daibutsuden%d' % st)
    rg = riegel if st < 2 else nix
    zf, H = 2.3, 10.0
    X, Y = (-28.75, -21.15, -13.0, -4.6, 4.6, 13.0, 21.15, 28.75), (-25.25, -17.65, -10.6, -3.53, 3.53, 10.6, 17.65, 25.25)
    # Sockel, Treppe, Geländer
    gx, gy = 33., 29.6
    N.quader(-gx, -gy, UNTEN, gx, gy, zf, 'stein', ohne='u')
    if st == 0:
        for a, b in kanten(ring(gx, gy)):
            riegel(N, a, b, zf - .30, zf + .02, .30, 'stein', vor=.02, ohne='u')
            F, L = rahmen(a, b)
            for k in range(1, round(L / 3.6)):
                u = -L / 2 + L * k / round(L / 3.6)
                if a[1] > -gy or b[1] > -gy or abs(u) > 13.6:
                    quaderz(N, F, u - .16, u + .16, 0, .10, 0, zf - .28, 'stein', 'hou')
    treppe(N, (0., -gy, 0, -1), 13.2, 5.6, 0., zf, st)
    treppe(N, (0., gy, 0, 1), 6.5, 5.0, 0., zf, max(st, 1))
    if st < 2:
        g = ring(gx - .35, gy - .35)
        gelaender(N, g, zf, 1.05, st, mat='holz', spitze=None, offen=(0,), pf=2.2)
        for s in (-1, 1):
            a, b = sorted((s * 13.4, s * (gx - .35)))
            F, L = rahmen((a, -gy + .35), (b, -gy + .35))
            for zz, d, hh in ((.96, .11, .11), (.55, .08, .08), (.05, .12, .10)):
                quaderz(N, F, -L / 2, L / 2, -d / 2, d / 2, zf + zz, zf + zz + hh, 'holz')
            for k in range(round(L / 2.2) + 1) if st == 0 else ():
                u = -L / 2 + L * k / round(L / 2.2)
                quaderz(N, F, u - .06, u + .06, -.06, .06, zf, zf + 1.0, 'holz', 'uo')
            for x in (s * 13.2, s * 4.4):  # Handläufe der Treppe
                for dz in (.9, .45):
                    p = [(x, -gy, zf + dz), (x, -gy - 5.6, dz)]
                    N.flaeche([(x - .06, p[1][1], p[1][2]), (x + .06, p[1][1], p[1][2]), (x + .06, p[0][1], p[0][2]), (x - .06, p[0][1], p[0][2])], 'holz')
                    for k in (-1, 1):
                        q = [(x + k * .06, y, z + e) for (_, y, z) in p for e in (-.10, 0)]
                        N.flaeche([q[0], q[2], q[3], q[1]] if k < 0 else [q[2], q[0], q[1], q[3]], 'holz')
                for k in range(5) if st == 0 else ():
                    N.quader(x - .06, -gy - 5.6 * k / 4 - .06, zf * (1 - k / 4), x + .06, -gy - 5.6 * k / 4 + .06, zf * (1 - k / 4) + .9, 'holz', ohne='uo')
    # Erdgeschoss: Säulen, Türen in der Mitte, helle Bretterfelder daneben
    for x in X:
        for y in Y:
            if abs(x) > 28 or abs(y) > 25:
                saeule(N, x, y, zf, H + (.2 if st else 5.2), .60, st, mat='holz', fuss='bronze' if st == 0 and y < -25 else None, fh=.5, kissen=False, n=(12, 5, 4)[st])
    for seite, (a, b) in enumerate(kanten(ring(X[-1], Y[-1]))):
        F0, L = rahmen(a, b)
        rg(N, a, b, 9.15, H, .55, 'balken')
        feld(N, a, b, zf, 9.3, 'holz')
        lag = X if seite % 2 == 0 else Y
        for i, (u0, u1) in enumerate(zip(lag, lag[1:]) if st < 2 else ()):
            um, w = (u0 + u1) / 2, (u1 - u0) / 2 - .60
            F = (F0[0] - F0[3] * um, F0[1] + F0[2] * um, F0[2], F0[3])
            if (seite == 0 and i in (2, 3, 4)) or (seite == 2 and i == 3):  # offene Tore, dunkles Inneres mit Gitter
                quaderz(N, F, -w, w, 0, .06, zf + .25, 9.0, 'dunkel', 'h')
                if st == 0:
                    for z in (6.3, 7.1, 8.0):
                        quaderz(N, F, -w, w, .06, .16, z, z + .16, 'holz', 'h')
                    for k in range(1, 6):
                        quaderz(N, F, -w + 2 * w * k / 6 - .06, -w + 2 * w * k / 6 + .06, .06, .13, zf + .2 if k % 5 < 2 else 6.3, 9., 'holz', 'hou')
                for s in (-1, 1):  # aufgeschlagene Torflügel
                    quaderz(N, F, s * w - .10, s * w + .10, .1, 1.95, zf + .2, 8.9, 'holz', 'h')
                    if st == 0:
                        for z in (3.0, 4.2, 5.4, 6.6, 7.8):
                            quaderz(N, F, s * w - .13, s * w + .13, .3, 1.8, z, z + .13, 'balken', 'h')
                        quaderz(N, F, s * w - .125, s * w + .125, 1.55, 1.97, 8.45, 8.92, 'gold', 'h')
            else:
                halb = i in (0, len(lag) - 2)
                hell = seite in (0, 2) or i in (1, 5)
                quaderz(N, F, -w, w, 0, .08, zf + .35, 5.45 if halb else 8.8, 'bretter' if hell else 'holz', 'h')
                quaderz(N, F, -.14, .14, .08, .18, zf + .3, 9., 'holz', 'hou')
                if not halb:
                    quaderz(N, F, -w, w, .08, .18, 5.55, 5.85, 'holz', 'h')
        rg(N, a, b, zf, zf + .35, .5, 'holz')
    v, zp = steckarme(N, X, Y, H, 6, 1.05, .95, st, w=.42, q=1.35, balken=1.47, hoch=.55, zwischen=True, quer=(3, 6), binder=(3,), ueber=1.6)
    if st < 2:  # Gitterdecke unter der Traufe, hinter der Wand der Mitte das Fenster
        for a, b in kanten(ring(X[-1], Y[-1])):
            F, L = rahmen(a, b)
            P = lambda u, vv, z: (F[0] - F[3] * u + F[2] * vv, F[1] + F[2] * u + F[3] * vv, z)
            for u0, u1 in ((-L / 2, -4.7), (4.7, L / 2)) if F[3] < -.5 else ((-L / 2, L / 2),):
                N.flaeche([P(u0 - (v if u0 < -9 else 0), v, zp), P(u1 + (v if u1 > 9 else 0), v, zp), P(u1, .2, zp + .3), P(u0, .2, zp + .3)], 'kassette',
                          uv=[((u0 - (v if u0 < -9 else 0)) / 1.2, 0), ((u1 + (v if u1 > 9 else 0)) / 1.2, 0), (u1 / 1.2, v / 1.2), (u0 / 1.2, v / 1.2)])
        F = (0., Y[0], 0, -1)
        quaderz(N, F, -2.7, 2.7, 0, .42, 12.0, 16.0, 'holz', 'h')
        for u in (-1.75, -.6, .6, 1.75) if st == 0 else ():
            quaderz(N, F, u - .48, u + .48, .42, .50, 12.3, 15.7, 'balken', 'h')
        quaderz(N, F, -4.6, 4.6, 0, .45, 16.6, 17.2, 'balken', 'h')
        quaderz(N, F, -4.8, 4.8, 0, .10, 16.4, 21.0, 'bretter', 'h')
    # unteres Dach mit Lücke im mittleren Feld
    dk = dict(leiste='gelb', koepfe='holz', holz='balken', unter='balken', spitze=None, echt=False, sp=.46, w=.17, h=.20)
    U = Dach(Ohne(N, -4.75, 4.75, Y[0] + .1) if st < 2 else N, st, 36.85, 32.8, 16.1, 7.2, 'rock', tief=15.35, hohl=.18, auf=1.15, lauf=16., weit=.55, ue=8.1, dick=.16, stark=2.6)
    U.decke().traufe(fl=.34, n1=.12, n2=.24, **dk)
    U.firste(gb=.55, gh=.50)
    if st < 2:
        for s in (-1, 1):  # Schnittflächen der Lücke
            ds = [0., 1.5, 3.5, 5.5, 7.65]
            o = [(s * 4.75, -32.8 + d, 16.1 + U.prof(d) - .01) for d in ds]
            u = [(s * 4.75, -32.8 + d, 15.25 + .26 * d) for d in ds[::-1]]
            N.flaeche((o + u) if s > 0 else (o + u)[::-1], 'holz')
    # Obergeschoss
    X2, Y2, z2 = X[1:-1], (-17.55, -10.6, -3.53, 3.53, 10.6, 17.55), 23.7
    for a, b in kanten(ring(X2[-1], Y2[-1])):
        feld(N, a, b, 21.2, z2 + .1, 'weiss')
        rg(N, a, b, z2 - .35, z2 + .1, .45, 'balken')
    v2, zp2 = steckarme(N, X2, Y2, z2, 6, 1.28, .98, st, w=.42, q=1.35, balken=1.38, hoch=.55, zwischen=True, quer=(3, 6), binder=(3,), ueber=2.8)
    D = Dach(N, st, 31., 27.3, 30.1, 16.8, 'walm', hohl=.14, auf=1.35, lauf=16., weit=.6, ue=9.8, dick=.16, stark=2.6, firstl=9.6)
    D.decke().traufe(fl=.32, n1=.12, n2=.22, **dk)
    D.firste(hb=1.0, hh=1.05, gb=.60, gh=.55, ende=.25)
    for s in (-1, 1):
        shibi(N, s * 9.0, 0., 47.6, 3.0, st, s)
    # geschwungener Giebel über der Lücke
    karahafu(N, (0., -33.5, 0, -1), 8.5, 15.6, 19.35, 3.7, st, haut='kupferdach', holz='holz', dick=.62, feldmat='bretter', brett=.6, ein=8.1, frosch='holz', stirn='kupferstirn', leiste='gelb', gold='patina')
    if st < 2:
        _bronzelaterne(N, 0., -51., st)
    return N


DAIBUTSU = (34.6889931, 135.8398732, 0.)


def daibutsuden(lib, aus):
    M = MalA('great-buddha-hall', lib, aus, name='Halle des Großen Buddha, Tōdai-ji', gross=3.0, atlas=(2048, 1024, 512))
    holzfarben(M, dunkel=.036, rot=(.092, .050, .038), feldhell=.50, feldton=(1.03, 1., .93), zhell=.27, reihe=.42, ziegel=(1.02, 1., .98))
    M.farbton('patina', (.115, .165, .140), rau=.55, schmutz=.35, var=.20, streifen=.2, kante=.006, dichte=1.)
    M.foto('kupferdach', 'asien_putz', 1.6, einfarbig=True, hell=.24, farbe=(.78, 1.08, .98), schmutz=.35, var=.14, streifen=.45, patina=0, kante=0, dichte=.8, rau=.6)
    M.farbton('kupferstirn', (.30, .29, .27), rau=.55, schmutz=.3, var=.10, streifen=.2, kante=0, dichte=.8)
    M.farbton('kupfer', (.13, .19, .165), rau=.55, schmutz=.35, var=.20, streifen=.2, kante=.006, dichte=.8)
    M.farbton('zier', (.060, .038, .028), rau=.8, schmutz=.3, var=.2, streifen=0, kante=.004, dichte=.7)
    for st in (0, 1, 2):
        M.stufe(st, _daibutsuden(M, st), kaefig=(.14, .6, 1.8)[st])
    w = welt(*DAIBUTSU)
    M.fertig(*DAIBUTSU, wikidata='Q3012032', name_lokal='東大寺 大仏殿', deckt=['great-buddha-hall', 'todai-ji-temple'], sicht=7000, **boden(w, ring(37., 37.5), 109.2, 3., 25.), grund=[w(x, y) for x, y in ring(35., 35.5)])


# ---------- Todai-ji: Großes Südtor (Nandaimon) ----------
def steinloewe(N, x, y, z, h, st, vorn=1, mat='stein'):
    """Sitzender Löwe aus Stein (1196), h hoch, schaut nach +y (vorn = 1) oder -y"""
    if st:
        return
    K = [.03, ('e', (0, -.22, .26), (.24, .28, .25)), ('e', (0, .02, .44), (.21, .24, .26)), ('e', (0, .10, .62), (.20, .18, .17)), .02, ('e', (0, .16, .80), (.19, .19, .18)), ('e', (0, .33, .75), (.115, .11, .09)), ('e', (0, .05, .84), (.23, .15, .19)),
         ('k', (.13, .16, .50), (.14, .20, .05), .075, .065), ('k', (-.13, .16, .50), (-.14, .20, .05), .075, .065), ('e', (.14, .27, .04), (.08, .11, .05)), ('e', (-.14, .27, .04), (.08, .11, .05)),
         ('k', (.18, -.22, .20), (.20, .02, .06), .12, .075), ('k', (-.18, -.22, .20), (-.20, .02, .06), .12, .075), ('k', (0, -.46, .20), (0, -.42, .62), .06, .09), ('e', (.12, .10, .98), (.045, .03, .06)), ('e', (-.12, .10, .98), (.045, .03, .06))]
    ab, pl = N.marke(), [N.mal.plan(n) for n in ACHSEN]
    haut_netz(N, K, .062, .02, mat, pl)
    N.strecke(h, h, h, ab=ab)
    N.drehe(0. if vorn > 0 else 180., ab=ab)
    N.schiebe(x, y, z, ab=ab)


def _nandaimon(M, st):
    """Tor von 1199: 18 durchgehende Säulen, zwei fast gleich große Dächer auf sechsfachen Steckarmen, in den Seitenräumen die beiden 8,4 m hohen Nio, einander zugewandt"""
    N = M.netz('nandaimon%d' % st)
    rg = riegel if st < 2 else nix
    X, Y = (-14.4, -9.06, -3.03, 3.03, 9.06, 14.4), (-5.4, 0., 5.4)
    # Boden eben mit dem Platz (die Strecke führt hindurch), Steinplatten unter den Säulen
    N.quader(-16.6, -7.6, UNTEN, 16.6, 7.6, .03, 'stein', ohne='u')
    for x in X:
        for y in Y:
            if st < 2 or abs(y) > 5:
                saeule(N, x, y, .02, 13.2 if abs(y) > 5 or abs(x) > 14 else 10.8, .50, st, mat='holz', fuss=None, kissen=st == 0, n=(14, 7, 4)[st])
    # Seitenräume mit den Wächtern
    for s in (-1, 1):
        xa, xi = s * X[-1], s * X[-2]
        x0, x1 = sorted((xa, xi))
        for a, b, vorn in (((x0, Y[0]), (x1, Y[0]), 1), ((x1, Y[-1]), (x0, Y[-1]), 1), ((xa, -s * Y[-1]), (xa, s * Y[-1]), 0)):
            for p, q in ((a, b), (b, a)):
                feld(N, p, q, 0., 4.9, 'bohlen', vor=.06)
            for z in (.05, 2.4, 4.75, 6.75):
                rg(N, a, b, z, z + .30, .34, 'holz')
            for (p, q) in (((a, b),) if vorn else ((a, (xa, 0.)), ((xa, 0.), b))):
                staebe(N, p, q, 5.05, 6.8, 'holz', st, t=.34, d=.09, dahinter='dunkel' if st else None)
                feld(N, q, p, 4.9, 7.0, 'holz', vor=.13)
                feld(N, p, q, 4.9, 7.0, 'dunkel', vor=-.12)
                feld(N, p, q, 6.95, 7.5, 'weiss', vor=.02)
                feld(N, q, p, 6.95, 10.7, 'weiss', vor=.17)
        feld(N, (x1, 0.), (x0, 0.), 0., 7.0, 'bohlen', vor=.05)
        feld(N, (x0, 0.), (x1, 0.), 0., 7.0, 'bohlen', vor=.05)
        for y0, y1 in ((Y[0], 0.), (0., Y[-1])):  # zur Durchfahrt: niedrige Brüstung und feines Drahtnetz, dahinter die Figuren
            a, b = ((xi, y1), (xi, y0)) if s > 0 else ((xi, y0), (xi, y1))
            for p, q in ((a, b), (b, a)):
                feld(N, p, q, 0., 1.1, 'bohlen', vor=.05)
            rg(N, a, b, 1.05, 1.3, .26, 'holz')
            rg(N, a, b, 6.75, 7.05, .34, 'holz')
            if st == 0:
                N.flaeche([(xi, a[1], 1.3), (xi, b[1], 1.3), (xi, b[1], 6.8), (xi, a[1], 6.8)], 'draht', uv=[(0, 0), (5.4, 0), (5.4, 5.5), (0, 5.5)])
        if st < 2:
            N.quader(s * 11.75 - 1.7, -4.7, 0., s * 11.75 + 1.7, -.6, .75, 'stein', ohne='u')
            waechter(N, s * 11.75, -2.7, .75, 8.36, st, 'nio', -s, -s * 90., 'nioholz', 'nioholz2', 'nioholz2', fein=.62)
            N.quader(s * 11.75 - .9, 1.6, 0., s * 11.75 + .9, 3.9, 1.5, 'stein', ohne='u')  # Sockel und Löwe aus Stein, nach Norden
            steinloewe(N, s * 11.75, 2.7, 1.5, 1.85, st)
    # offenes Inneres: Durchsteckbalken in beiden Richtungen, darüber dunkel
    for x in X[1:-1]:
        for z in (6.75, 8.3) if st == 0 else (6.75,):
            rg(N, (x, Y[0]), (x, Y[-1]), z, z + .45, .32, 'holz')
    for y in Y:
        rg(N, (X[1], y), (X[-2], y), 6.45, 7.0, .36, 'holz')
        rg(N, (X[1], y), (X[-2], y), 7.75, 8.15, .28, 'holz') if y == 0 else None
    for p in (((X[1], Y[0]), (X[-2], Y[0])), ((X[-2], Y[-1]), (X[1], Y[-1]))):
        feld(N, *p, 6.95, 7.5, 'weiss', vor=.02)
        feld(N, *p[::-1], 6.95, 10.7, 'weiss', vor=.17)
    N.flaeche([(X[0], Y[-1], 10.6), (X[-1], Y[-1], 10.6), (X[-1], Y[0], 10.6), (X[0], Y[0], 10.6)], 'dunkel')
    dk = dict(leiste='balken', koepfe='holz', holz='balken', unter='balken', spitze=None, sp=.36, w=.14, h=.16)
    v, zp = steckarme(N, X, Y, 7.45, 6, .74, .46, st, w=.30, q=.85, balken=.95, hoch=.34, quer=(2, 4, 6), binder=(3,), ueber=1.6)
    U = Dach(N, st, 20.2, 11.25, 10.4, 2.8, 'rock', tief=5.75, hohl=.14, auf=1.05, lauf=8.5, weit=.45, ue=5.85, dick=.12, stark=2.5)
    U.decke().traufe(fl=.30, n1=.14, n2=.26, echt=False, **dk)
    U.firste(gb=.40, gh=.34)
    for a, b in kanten(ring(X[-1], Y[-1])):
        rg(N, a, b, 12.75, 13.05, .40, 'balken')
    v2, _ = steckarme(N, X, Y, 13.0, 6, .74, .42, st, w=.30, q=.85, balken=.86, hoch=.32, quer=(2, 4, 6), binder=(3,), ueber=1.6)
    D = Dach(N, st, 20.2, 11.25, 15.7, 8.5, 'irimoya', dg=5.3, ein=1.0, hohl=.34, auf=1.15, lauf=8.5, weit=.45, ue=5.85, dick=.12, stark=2.5)
    D.decke().traufe(fl=.30, n1=.14, n2=.26, echt=False, **dk)
    D.firste(hb=.62, hh=.80, gb=.38, gh=.34, ende=.35)
    D.giebel(feld='weiss', holz='holz', brett=.7, zier='holz', unter='balken')
    # Tafel 大華嚴寺, zwei Laternen auf Pfosten
    namenstafel(N, (0., Y[0] - 1.9, 0, -1), 4.4, 13.25, 1.5, st, 'tafeln2', BILD['daikegon'], neig=.20, dick=.12, rand='holz')
    for s in (-1, 1) if st < 2 else ():
        x, y = s * 11.7, -8.3
        N.quader(x - .07, y - .07, UNTEN, x + .07, y + .07, 4.0, 'holz', ohne='u')
        for k in (-1, 1):
            p = [(x, y - .7, 4.55), (x, y + .7, 4.55), (x + k * 1.35, y + .7, 3.95), (x + k * 1.35, y - .7, 3.95)]
            N.flaeche(p if k < 0 else p[::-1], 'holz')
            N.flaeche([(a, b, c - .05) for a, b, c in (p[::-1] if k < 0 else p)], 'holz')
        N.dreh([(.20, 2.55), (.34, 2.68), (.36, 3.45), (.20, 3.75)], 'papierweiss', n=(12, 6)[st], mitte=(x, y - .35))
        N.quader(x - .04, y - .40, 3.7, x + .04, y, 3.8, 'holz')
    return N


NANDAIMON = (34.6857978, 135.8398737, 0.)


def nandaimon(lib, aus):
    M = MalA('todai-ji-nandaimon', lib, aus, name='Nandaimon, Tōdai-ji', gross=1.8, atlas=(2048, 1024, 512))
    # Verwittertes, braungraues Zypressenholz, nur noch ein Hauch der alten Bemalung (im Schatten nach Foto etwa 62/54/44)
    holzfarben(M, dunkel=.145, holzton=(1.36, .945, .57), rot=(.215, .140, .095), feldhell=.42, feldton=(1.12, 1., .72), zhell=.23, reihe=.36, ziegel=(1., 1., 1.02))
    schriftfarben(M, 'tafeln2')
    M.foto('bohlen', 'weathered_planks', 1.9, einfarbig=True, hell=.100, farbe=(1.36, .945, .57), schmutz=.35, var=.20, streifen=.30, moos=0, kante=.004, dichte=.8, nk=.9)
    M.foto('draht', 'asien_putz', 1., einfarbig=True, hell=.06, farbe=(1., 1., .95), schmutz=0, var=0, streifen=0, patina=0, kante=0, dichte=.3, rau=.7, gitter=(2, .11, .008, 0.))
    M.farbton('nioholz', (.185, .120, .080), rau=.75, schmutz=.45, var=.28, streifen=.1, kante=.006, dichte=1.1)
    M.farbton('nioholz2', (.135, .082, .055), rau=.8, schmutz=.45, var=.28, streifen=.1, kante=.006, dichte=1.)
    M.farbton('haar', (.05, .036, .028), rau=.8, schmutz=.3, var=.2, streifen=0, kante=.004, dichte=.7)
    M.farbton('papierweiss', (.66, .62, .52), rau=.9, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.6)
    for st in (0, 1, 2):
        M.stufe(st, _nandaimon(M, st), kaefig=(.10, .45, 1.2)[st])
    w = welt(*NANDAIMON)
    M.fertig(*NANDAIMON, wikidata='Q107020496', name_lokal='東大寺 南大門', deckt=['todai-ji-nandaimon'], sicht=3500, **boden(w, ring(16., 9.), 104.5, 1., 8.), enge=[{'a': [0, -6.], 'b': [0, 6.], 'frei': 2.5, 'hoch': 6.3}],
             grund=[w(x, y) for x, y in ring(17., 9.)])


# ---------- Kofuku-ji: fünfstöckige Pagode, Östliche Goldene Halle ----------
def palisade(N, a, b, st, h=1.15):
    """Niedriger Holzzaun mit senkrechten Latten zwischen Pfosten auf Steinfüßen, mit Deckbrett"""
    F, L = rahmen(a, b)
    P = lambda u, v, z: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)
    if st == 2:
        return
    N.flaeche([P(-L / 2, 0, .12), P(L / 2, 0, .12), P(L / 2, 0, h - .08), P(-L / 2, 0, h - .08)], 'latten', uv=[(0, 0), (L, 0), (L, 1), (0, 1)])
    quaderz(N, F, -L / 2, L / 2, -.13, .13, h - .10, h, 'holz')
    n = max(1, round(L / 2.1))
    for k in range(n + 1):
        u = -L / 2 + L * k / n
        quaderz(N, F, u - .07, u + .07, -.07, .07, 0, h - .08, 'holz', 'uo')
        if st == 0:
            quaderz(N, F, u - .13, u + .13, -.13, .13, UNTEN, .22, 'stein', 'u')


def _kofupagode(M, st):
    """Fünf Geschosse aus dunklem Holz mit weißem Putz, 50 m hoch, davon 15 m Spitze (1426)"""
    N = M.netz('kofupagode%d' % st)
    N.quader(-6.6, -6.6, UNTEN, 6.6, 6.6, 1.0, 'stein', ohne='u')
    N.quader(-5.3, -5.3, .9, 5.3, 5.3, 1.22, 'stein', ohne='u')
    for a, b in kanten(ring(6.6, 6.6)) if st < 2 else ():
        treppe(N, rahmen(a, b)[0], 1.3, 1.5, 0., 1.0, st, wange=.3)
    if st < 2:
        for a, b in kanten(ring(11.6, 11.6)):
            palisade(N, a, b, st)
    ze, A, W = (7.9, 13.3, 18.6, 23.8, 29.0), (9.85, 9.3, 8.65, 8.1, 7.6), (4.42, 4.0, 3.62, 3.28, 2.95)
    zf = (1.22, 10.55, 15.85, 21.05, 26.2)
    stock = [(zf[i], W[i], ze[i] - 1.62 - zf[i], A[i], ze[i], 6.2 if i == 4 else 2.35) for i in range(5)]
    pagode(N, st, stock, 14.9, konsolen=3, sp=.62, hs=.36, block=.30, balkon=.80, auf=.85, fenster='holz', oben_feld='holz', tuer='holz', hell='weiss', gold='balken', gel='balken', whoch=.80, spb=1.75, spmat='patina', leiste='balken', koepfe='holz', unter='balken', spitze=None, hohl=.20)
    return N


KOFUPAGODE = (34.682485, 135.832225, 0.)


def _kofufarben(M, **kw):
    holzfarben(M, dunkel=.060, rot=(.135, .074, .046), feldhell=.62, feldton=(1.03, 1., .93), zhell=.22, reihe=.34, ziegel=(1.02, 1., .95), **kw)
    M.farbton('patina', (.115, .150, .125), rau=.55, schmutz=.35, var=.20, streifen=.2, kante=.006, dichte=1.)
    M.foto('latten', 'weathered_planks', 1., einfarbig=True, hell=.10, farbe=(1.25, 1., .78), schmutz=.3, var=.15, streifen=.2, moos=0, kante=0, dichte=.5, gitter=(3, .17, .105, .06))


def kofupagode(lib, aus):
    M = MalA('five-storied-pagoda-kofuku-ji', lib, aus, name='Fünfstöckige Pagode des Kōfuku-ji', gross=2.0, atlas=(2048, 1024, 512))
    _kofufarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _kofupagode(M, st), kaefig=(.09, .4, 1.)[st])
    w = welt(*KOFUPAGODE)
    M.fertig(*KOFUPAGODE, wikidata='Q107020475', name_lokal='興福寺 五重塔', deckt=['five-storied-pagoda-kofuku-ji'], sicht=5000, **boden(w, ring(12.5, 12.5), 96.4, 1., 12.), grund=[w(x, y) for x, y in ring(10.4, 10.4)])


def _tokondo(M, st):
    """Östliche Goldene Halle (1415): ein Geschoss, sieben mal vier Felder, vorn ein offener Säulengang, großes Walmdach"""
    N = M.netz('tokondo%d' % st)
    rg = riegel if st < 2 else nix
    zf, H = 1.0, 6.05
    X, Y = (-11.9, -8.8, -5.55, -1.95, 1.95, 5.55, 8.8, 11.9), (-6.7, -3.4, 0., 3.4, 6.7)
    N.quader(-14.2, -9., UNTEN, 14.2, 9., zf, 'stein', ohne='u')
    treppe(N, (0., -9., 0, -1), 3.2, 1.6, 0., zf, st, wange=.35)
    if st < 2:
        for a, b in (((-18.2, -13.), (-3., -13.)), ((3., -13.), (18.2, -13.)), ((18.2, -13.), (18.2, 13.)), ((-18.2, 13.), (-18.2, -13.))):
            palisade(N, a, b, st)
        steinlaterne(N, 0., -17.2, 0., 3.9, st)
    for x in X:
        for y in (Y if abs(x) > 11 else (Y[0], Y[1], Y[-1])):
            if st < 2 or abs(x) > 11 or y == Y[0]:
                saeule(N, x, y, zf, H, .30, st, mat='lack', fuss=None, n=(12, 6, 4)[st])
    # Wände: Seiten und Rücken weiß zwischen den Säulen, vorn der Säulengang
    for seite, (a, b) in enumerate(kanten(ring(X[-1], Y[-1]))):
        rg(N, a, b, H - .34, H, .30, 'lack')
        rg(N, a, b, H - 1.15, H - .85, .26, 'lack')
        feld(N, a, b, H - .86, H - .33, 'weiss')
        if seite == 0:
            feld(N, b, a, H - .86, H - .33, 'weiss', vor=.03)
            continue
        for p, q in ((a, b), (b, a)):
            feld(N, p, q, zf, H - 1.1, 'weiss', vor=.02)
        rg(N, a, b, zf, zf + .28, .30, 'lack')
        rg(N, a, b, 3.0, 3.18, .20, 'lack') if seite == 2 else None
    a, b, y = (X[0], Y[1]), (X[-1], Y[1]), Y[1]
    feld(N, a, b, zf, H, 'holz')
    rg(N, a, b, zf, zf + .30, .32, 'lack')
    rg(N, a, b, 4.55, 4.85, .30, 'lack')
    feld(N, a, b, 4.8, H - .1, 'weiss', vor=.02)
    for i, (x0, x1) in enumerate(zip(X, X[1:]) if st < 2 else ()):
        F, w = ((x0 + x1) / 2, y, 0, -1), (x1 - x0) / 2 - .36
        if i in (2, 3, 4):  # Türen aus Bohlen mit Beschlägen, weiße Vorhänge mit Wappen
            quaderz(N, F, -w, w, .02, .06, zf + .3, 4.55, 'dunkel', 'h')
            for s in (-1, 1):
                quaderz(N, F, s * w - .05, s * w + .05, .06, 1.35, zf + .3, 4.5, 'balken', 'h')
                for z in (1.7, 2.5, 3.3, 4.1) if st == 0 else ():
                    quaderz(N, F, s * w - .07, s * w + .07, .15, 1.3, z, z + .10, 'holz', 'h')
            quaderz(N, F, -w, w, .10, .14, 3.15, 4.55, 'weiss', 'h')
            if st == 0:
                for s in (-.5, 0, .5):
                    quaderz(N, F, s * w - .015, s * w + .015, .14, .15, 3.15, 4.55, 'balken', 'h')
        else:
            quaderz(N, F, -w, w, .02, .07, zf + .32, 2.05, 'weiss', 'h')
            quaderz(N, F, -w, w, .02, .16, 2.05, 2.25, 'lack', 'h')
            for s in (-1, 1):
                quaderz(N, F, s * w * .88 - .16, s * w * .88 + .16, .02, .06, 2.25, 4.55, 'weiss', 'h')
            staebe(N, (F[0] - w * .74, y - .10), (F[0] + w * .74, y - .10), 2.25, 4.55, 'holz', st, t=.15, d=.05, dahinter='dunkel', tief=.07)
    for s in (-1, 1):  # Stirnwände des Säulengangs innen, Decke
        p = [(s * 11.85, Y[0], zf), (s * 11.85, Y[1], zf), (s * 11.85, Y[1], H), (s * 11.85, Y[0], H)]
        N.flaeche(p if s < 0 else p[::-1], 'weiss')
    N.flaeche([(X[0], Y[1], H - .02), (X[-1], Y[1], H - .02), (X[-1], Y[0], H - .02), (X[0], Y[0], H - .02)], 'balken')
    v, zp = konsolkranz(N, X, Y, H, 3, st, sp=.56, m=.32, hs=.36, whoch=.95, gold='balken', quer=.68, mat='balken', weiss='weiss', leicht=False)
    D = Dach(N, st, 16., 10.8, 7.75, 6.9, 'walm', hohl=.20, auf=.85, lauf=8., weit=.32, ue=4.1, dick=.10)
    D.decke().traufe(leiste='balken', koepfe='holz', holz='balken', unter='balken', spitze=None, echt=(0,), sp=.34, fl=.40)
    D.firste(hb=.48, hh=.60, gb=.32, gh=.30, ende=.30)
    for s in (-1, 1) if st == 0 else ():  # Windglocken an den Ecken
        N.dreh([(.17, 7.05), (.15, 7.30), (.11, 7.45), (.02, 7.55)], 'patina', n=8, mitte=(s * 15.7, -10.5))
    return N


TOKONDO = (34.682906, 135.832214, 90.)


def tokondo(lib, aus):
    M = MalA('eastern-golden-hall-kofuku-ji', lib, aus, name='Östliche Goldene Halle, Kōfuku-ji', gross=1.8, atlas=(2048, 1024, 512))
    _kofufarben(M)
    for st in (0, 1, 2):
        M.stufe(st, _tokondo(M, st), kaefig=(.09, .4, 1.)[st])
    w = welt(*TOKONDO)
    M.fertig(*TOKONDO, wikidata='Q107020478', name_lokal='興福寺 東金堂', deckt=['eastern-golden-hall-kofuku-ji'], sicht=2500, **boden(w, ring(18.5, 13.5), 96.4, 1., 12.), grund=[w(x, y) for x, y in ring(16.5, 11.3)])


if __name__ == '__main__':
    arbeite(globals(), argumente())
