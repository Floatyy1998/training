# Bauteile für Wahrzeichen des Südens (Venedig, Rom, Florenz, Istanbul, Kairo): Säulen mit Kapitell, Bogenbänder, Mosaikmuscheln, Kielbögen mit Krabben, Türmchen, Balustraden, Kuppeln, Standbilder.
# Alles in der Lage P(u, z, v) einer Wand a -> b (u entlang, z hoch, v nach außen), wie Bau.lage in typ_kirchen.py. st: 0 nah, 1 mittel (Handy), 2 fern
import math, os, random, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, R  # noqa: E402
from typ_kirchen import UNTEN, Bau  # noqa: E402

R90 = math.pi / 2


class MalS(Mal):
    """Wie Mal, legt aber alle Farbtöne ohne Foto zu höchstens zwei Zeichenaufrufen zusammen (matt, glatt): ihre Farbe steckt ohnehin im Atlas"""

    def knoten(self, name, *a, **k):
        """Ein Name darf ein zweites Mal angelegt werden (andere Farbe für ein einzelnes Bauwerk): er behält seine Nummer, sonst rutschen alle folgenden Farben um eins"""
        alt = self.mats.get(name)
        kn = super().knoten(name, *a, **k)
        if alt:
            self.mats[name]['i'] = alt['i']
        return kn

    WEICH = ('figur', 'pferde', 'gold', 'zier2w')  # Standbilder, Pferde, Vergoldetes: runde Formen, deren Kanten erst ab 80 Grad scharf bleiben

    def farbton(self, name, *a, **k):
        if name == 'zier2':  # gleicher Stein, eigener Name für Standbilder: so werden sie weich beleuchtet, Kästen aus zier2 nicht
            super().farbton('zier2w', *a, **k)
        return super().farbton(name, *a, **k)

    def _objekt(self, name, netze, glatt):
        ob = super()._objekt(name, netze, glatt)
        me, w = ob.data, {self.mats[n]['i'] for n in self.WEICH if n in self.mats}
        sch = me.attributes.get('sharp_edge')
        if not sch or not w:
            return ob
        nf, ne = len(me.polygons), len(me.edges)
        mi, no, le, zahl = np.empty(nf, np.int32), np.empty(nf * 3, np.float32), np.empty(len(me.loops), np.int32), np.empty(nf, np.int32)
        me.polygons.foreach_get('material_index', mi); me.polygons.foreach_get('normal', no); me.loops.foreach_get('edge_index', le); me.polygons.foreach_get('loop_total', zahl)
        nach, no = [[] for _ in range(ne)], no.reshape(-1, 3)
        for f, e in zip(np.repeat(np.arange(nf), zahl), le):
            if mi[f] in w:
                nach[e].append(f)
        s = np.empty(ne, bool)
        sch.data.foreach_get('value', s)
        for e, f in enumerate(nach):
            if s[e] and len(f) == 2 and float(no[f[0]] @ no[f[1]]) > .17:
                s[e] = False
        weich, lf = np.isin(mi, list(w)), np.repeat(np.arange(nf), zahl)
        for _ in range(6):  # Ecken, deren gemittelte Normale sich von der Fläche abwendet, würden schwarz: dort bleiben die Kanten hart
            sch.data.foreach_set('value', s)
            me.update()
            en = np.empty(len(le) * 3, np.float32)
            me.corner_normals.foreach_get('vector', en)
            schlecht = weich[lf] & ((en.reshape(-1, 3) * no[lf]).sum(1) < .45)
            if not schlecht.any():
                break
            s[le[np.isin(lf, lf[schlecht])]] = True
        return ob

    PROBE = -40.  # so tief unter dem Bau liegen die Farbproben, nur zum Backen

    def stufe(self, i, netze, *a, **k):
        N = netze[0] if isinstance(netze, (list, tuple)) else netze
        for j, n in enumerate(self.mats):  # je Stoff ein Feld von 1,6 m, aus dem winzige Dreiecke ihre Farbe holen (siehe _winzig)
            x = 2.4 * j
            N.flaeche([(x, 1.6, self.PROBE), (x + 1.6, 1.6, self.PROBE), (x + 1.6, 0, self.PROBE), (x, 0, self.PROBE)], n, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
        return super().stufe(i, netze, *a, **k)

    def _winzig(self, t, N, bild):
        """Dreiecke, die im Atlas schmaler als zweieinhalb Punkte sind, bekämen oft die Farbe fremder Nachbarn (weiße Pferdeohren). Passt ihre Farbe nicht zum Stoff (Farbprobe), holen sie sie vom nächsten großen,
        mittelhellen Dreieck desselben Stoffs, sonst von der Farbprobe. Die Proben fallen danach weg. bild: Atlas, Zeile 0 unten"""
        d = t['idx'].reshape(-1, 3)
        P, U = t['pos'][d], t['uv'][d] * N
        k = [U[:, (i + 1) % 3] - U[:, i] for i in range(3)]
        h = np.abs(k[0][:, 0] * k[1][:, 1] - k[0][:, 1] * k[1][:, 0]) / np.maximum(np.max([np.hypot(q[:, 0], q[:, 1]) for q in k], 0), 1e-6)
        m, u, probe = P.mean(1), U.mean(1), P[:, :, 1].max(1) < self.PROBE + 5
        lies = lambda q: np.maximum(bild[np.clip(q[..., 1], 0, N - 1).astype(int), np.clip(q[..., 0], 0, N - 1).astype(int)] ** 2.2, 1e-4)
        soll = lies(u[probe]).mean(0) if probe.any() else None
        ein, klein = {n: t[n][d].copy() for n in ('pos', 'nor', 'uv', 'uv1')}, np.zeros(0, int)
        if soll is not None:
            ton = lambda f: f / f.sum(-1, keepdims=True)
            ecken = lies(np.concatenate([U * .7 + u[:, None] * .3, u[:, None]], 1))  # drei Stellen nahe den Ecken und die Mitte
            hell = ecken.sum(2) / soll.sum()
            fremd = (np.abs(ton(ecken) - ton(soll)).sum(2) > .085) | (hell > 1.5) | (hell < .10)
            klein = np.nonzero((h < 2.5) & ~probe & fremd.any(1))[0]
            gut = np.nonzero((h > 4.) & ~probe & ~fremd.any(1) & (hell[:, 3] > .55))[0]
            quelle = np.nonzero(probe)[0][0]
            for ab in range(0, len(klein), 500):
                q = klein[ab:ab + 500]
                b = np.full(len(q), quelle)
                if len(gut):
                    w = ((m[q][:, None] - m[gut][None]) ** 2).sum(2)
                    a = w.argmin(1)
                    b = np.where(w[np.arange(len(q)), a] < 36., gut[a], quelle)  # weiter als 6 m: lieber die Probe
                ein['uv'][q] = (u[b] / N)[:, None]
        ein = {n: v[~probe].reshape(-1, v.shape[2]) for n, v in ein.items()}
        alle, idx = np.unique(np.round(np.concatenate([ein[n] for n in ('pos', 'nor', 'uv', 'uv1')], 1), 5), axis=0, return_inverse=True)
        return dict(t, pos=alle[:, :3].astype(np.float32), nor=alle[:, 3:6].astype(np.float32), uv=alle[:, 6:8].astype(np.float32), uv1=alle[:, 8:10].astype(np.float32), idx=idx.ravel()), len(klein)

    def _normalen(self, i):
        """Winzige oder entartete Dreiecke backen eine schwarze oder nach innen zeigende Normale: im Bild werden sie zu schwarzen Splittern. Solche Punkte bekommen die glatte Normale"""
        import bpy
        from rampe import halb, schreibe
        p = os.path.join(self.aus, '%s_%d_n.webp' % (self.id, i))
        if self.roh or not os.path.exists(p):
            return
        im = bpy.data.images.load(p, check_existing=False)
        im.colorspace_settings.name = 'Non-Color'
        a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(im.size[1], im.size[0], 4)[:, :, :3].copy()
        bpy.data.images.remove(im)
        falsch = (a[:, :, 2] < .5) | (a.sum(2) < .4)
        if falsch.any():
            a[falsch] = (.5, .5, 1.)
            schreibe(p, a, 92), schreibe(p.replace('_n.webp', '_n_k.webp'), halb(a), 90)
            print('  Normalen geglättet: %.1f %%' % (100 * falsch.mean()))

    def _teile(self, ob):
        import bpy
        teile, _ = super()._teile(ob)
        i = int(ob.name.split('.')[0].lstrip('L'))
        im = bpy.data.images.load(os.path.join(self.aus, '%s_%d_c.webp' % (self.id, i)))
        px = np.empty(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(px)
        self._normalen(i)
        neu = [self._winzig(t, im.size[0], px.reshape(im.size[1], im.size[0], 4)[:, :, :3]) for t in teile]
        bpy.data.images.remove(im)
        print('  winzige Dreiecke umgefärbt:', sum(n for _, n in neu))
        teile = [t for t, _ in neu if len(t['idx'])]
        a = np.concatenate([t['pos'] for t in teile])
        lo, hi = a.min(0), a.max(0)
        grenzen = (np.array((lo[0], -hi[2], lo[1])), np.array((hi[0], -lo[2], hi[1])))
        aus, gruppen = [], {}
        for t in teile:
            m = self.mats[t['name']]
            if m['kachel'] or m.get('gitter') or m.get('lose') or m.get('saum'):
                aus.append(t)
            else:
                gruppen.setdefault(m['rau'] < .45, []).append(t)
        for _, ts in sorted(gruppen.items()):
            while ts:
                g, n = [], 0
                while ts and (not g or n + len(ts[0]['pos']) < 60000):
                    g.append(ts.pop(0))
                    n += len(g[-1]['pos'])
                gross = max(g, key=lambda t: len(t['pos']))
                ab = np.cumsum([0] + [len(t['pos']) for t in g])
                aus.append({'name': gross['name'], 'idx': np.concatenate([t['idx'] + a for t, a in zip(g, ab)]), **{k: np.concatenate([t[k] for t in g]) for k in ('pos', 'nor', 'uv', 'uv1')}})
        return aus, grenzen


def feld(x, y, b, h, N=1024):
    """Ausschnitt eines Bildblatts (Bildpunkte, y von oben) -> Funktion (s, t) -> uv, s nach rechts, t nach oben, beide 0..1"""
    return lambda s, t: ((x + s * b) / N, 1 - (y + (1 - t) * h) / N)


def friesfeld(N, P, umriss, v, reihe, hoch, z0, u0=0., s0=0., dreh=0., um=None, mat='fries'):
    """Relief aus der Figurenkachel ro_fries (vier Streifen) auf eine ebene Fläche: umriss [(u, z)], hoch: so hoch steht ein Streifen, z0 sein Fuß, s0 Versatz längs. dreh: Grad, um den Punkt um geneigt (liegende Figuren)"""
    c, s = math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
    uv = []
    for u, z in umriss:
        if um:
            a, b = u - um[0], z - um[1]
            u, z = um[0] + a * c + b * s, um[1] - a * s + b * c
        t = (z - z0) / hoch
        uv.append((s0 + (u - u0) / hoch * .25, 1 - (reihe + 1) / 4 + .018 + t * .228))
    N.flaeche([P(u, z, v) for u, z in umriss], mat, uv=uv)


def friesband(N, P, u0, u1, z0, z1, v, reihe, s0=0., mat='fries'):
    friesfeld(N, P, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], v, reihe, z1 - z0, z0, u0, s0, mat=mat)


class Teile(Bau):
    """Eine Detailstufe eines Wahrzeichens. zier: Name des Bildblatts mit Kapitellen; kap: Liste seiner Kapitell-Felder"""

    def __init__(self, M, name, st, kap=(), saat=1, zier='zier', **kw):
        super().__init__(M, name, st, **kw)
        self.kap, self.zier, self.r, self.deckel = list(kap), zier, random.Random(saat), False  # deckel: Kapitelle auch oben schließen, wo kein Gesims sie deckt

    def kasten(self, a, b, u0, u1, z0, z1, v0, v1, mat, ohne='', fase=0.):
        """Wie bei den Kirchen; steht die Leiste seitlich über die Wand hinaus, bekommt sie dort eine Rückseite"""
        super().kasten(a, b, u0, u1, z0, z1, v0, v1, mat, ohne, fase)
        P, L = self.lage(a, b), math.dist(a, b)
        for x0, x1 in ((u0, min(0., u1)), (max(L, u0), u1)):
            if x1 - x0 > .02:
                self.N.flaeche([P(x1, z0, v0), P(x0, z0, v0), P(x0, z1 + fase, v0), P(x1, z1 + fase, v0)], mat)

    # ---------- Säulen ----------
    def saeule(self, x, y, z0, z1, r, mat='marmor', dreh=0., kap='zier', fuss='stein', n=None, hk=None, basis=True, schaft=.9, platte=True, frei=False, weit=1.62):
        """Glatte Säule mit Platte und Wulst unten, Blattkapitell mit Deckplatte oben. mat 'marmor': der Schaft bekommt einen eigenen Ausschnitt einer Marmorplatte.
        dreh: 0 blickt nach -y, 90 nach +x. In der mittleren Stufe bleiben von einer Wandsäule nur zwei Flächen vorn (frei: steht ohne Wand, behält alle). weit: halbe Breite der Deckplatte, in Halbmessern"""
        N, st = self.N, self.st
        if st == 1 and not n and not frei:
            hk, w = hk or r * 2.7, R(dreh - 90)
            c, s, zk, b = math.cos(w), math.sin(w), z1 - (hk or r * 2.7), self.M.mats[mat]
            f = self.r.choice(self.kap) if self.kap and kap == self.zier else None
            Q = lambda t, v, z: (x + c * v - s * t, y + s * v + c * t, z)
            u0, v0, L = self.r.randrange(4) / 4 + .02, self.r.randrange(2) / 2 + .02, min(.46, (zk - z0) / b['breite'])
            for i, (a, d, e, g) in enumerate(((-1.05, -.35, 0, 1.05), (0, 1.05, 1.05, -.35))):
                N.flaeche([Q(a * r, d * r, z0), Q(e * r, g * r, z0), Q(e * r, g * r, zk), Q(a * r, d * r, zk)], mat, uv=[(u0 + .1 * i, v0), (u0 + .1 + .1 * i, v0), (u0 + .1 + .1 * i, v0 + L), (u0 + .1 * i, v0 + L)] if mat == 'marmor' else None)
                o = weit
                N.flaeche([Q(a * r, d * r, zk), Q(e * r, g * r, zk), Q(e * r * o, g * r * o, z1), Q(a * r * o, d * r * o, z1)], kap, uv=[f(.5 * i + .03, .05), f(.5 * i + .47, .05), f(.5 * i + .47, .95), f(.5 * i + .03, .95)] if f else None)
            return
        n, hk = n or (6, 3, 3)[st], hk or r * 2.7
        zk, zf = z1 - hk, z0 + (r * .75 if basis and st == 0 else 0)
        b = self.M.mats[mat]
        ringe = [[N.punkt((x + math.cos(2 * math.pi * i / n + .2) * ra, y + math.sin(2 * math.pi * i / n + .2) * ra, z)) for i in range(n)] for ra, z in ((r, zf), (r * schaft, zk))]
        u0, v0 = self.r.randrange(4) / 4 + .02, self.r.randrange(2) / 2 + .02
        du, dv = min(.21, 2 * math.pi * r / b['breite']), min(.46, (zk - zf) / b['breite'])
        for i in range(n):
            j = (i + 1) % n
            uv = [(u0 + du * i / n, v0), (u0 + du * (i + 1) / n, v0), (u0 + du * (i + 1) / n, v0 + dv), (u0 + du * i / n, v0 + dv)] if mat == 'marmor' else None
            N.flaeche([ringe[0][i], ringe[0][j], ringe[1][j], ringe[1][i]], mat, uv=uv)
        if basis and st == 0:  # Fuß: Platte, darüber schräg zum Schaft
            m = N.marke()
            N.dreh([(r * 1.5 * math.sqrt(2), z0), (r * .84 * math.sqrt(2), zf + .01)], fuss, n=4, mitte=(x, y), zu=False)
            N.v[-8:] = [(x + (a - x + (b - y)) * .7071, y + (b - y - (a - x)) * .7071, c) for a, b, c in N.v[-8:]]
            if dreh:
                N.drehe(dreh, um=(x, y), ab=m)
        if st == 2:
            return
        # Kapitell: Kelch, unten rund gedacht, oben quadratisch
        m, a, o = N.marke(), r * (.98 if r > .15 else .7), r * weit  # dünne Säulen: Kelch beginnt innerhalb des Schafts, dann braucht er keine Unterseite
        zd = z1 - (r * .42 if st == 0 and platte else 0)
        f = self.r.choice(self.kap) if self.kap and kap == self.zier else None
        U, O = [(-a, -a), (a, -a), (a, a), (-a, a)], [(-o, -o), (o, -o), (o, o), (-o, o)]
        for i in range(4):
            j = (i + 1) % 4
            p = [(x + U[i][0], y + U[i][1], zk), (x + U[j][0], y + U[j][1], zk), (x + O[j][0], y + O[j][1], zd), (x + O[i][0], y + O[i][1], zd)]
            N.flaeche(p, kap, uv=[f(.2, .05), f(.8, .05), f(.97, .95), f(.03, .95)] if f else None)
        if st == 0 and r > .15:  # Unterseite des Kelchs, er ist breiter als der Schaft
            N.flaeche([(x + p, y + q, zk) for p, q in U[::-1]], kap, uv=[f(.2, .05), f(.8, .05), f(.8, .1), f(.2, .1)] if f else None)
        q = r * (weit + (.1 if weit > 1.6 else .01))
        if platte and st == 0:
            N.quader(x - q, y - q, zd, x + q, y + q, z1, fuss, ohne='u' if self.deckel else 'uo')
        if dreh:
            N.drehe(dreh, um=(x, y), ab=m)

    def mittel(self):
        """Kontext: Teile, die man von der Strecke kaum sieht, in der Nahstufe so einfach bauen wie in der mittleren"""
        B = self

        class K:
            def __enter__(s):
                s.a = B.st, B.fein
                if B.st < 2:
                    B.st, B.fein = B.st + 1, 3 - B.st

            def __exit__(s, *_):
                B.st, B.fein = s.a
        return K()

    def entlang(self, ring, abst, vor, zu=False):
        """Punkte im Abstand abst entlang eines Linienzugs, um vor nach außen (rechts) gerückt: [(x, y, Winkel in Grad), ...]"""
        aus = []
        for a, b in zip(ring, ring[1:] + (ring[:1] if zu else [])):
            L = math.dist(a, b)
            n = max(1, round(L / abst))
            P = self.lage(a, b)
            aus += [(*P(L * (i + .5) / n, 0, vor)[:2], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) for i in range(n)]
        return aus

    # ---------- Bögen ----------
    def bogenring(self, P, c, z, r0, r1, v0, v1, mat, uv=None, n=None, stelz=0., innen=None, aussen=True, w0=0., w1=180., sz=1., spiegel=False, uvart='bogen'):
        """Bogenring vor der Wand: Stirn bei v1, Leibung bis v0. uv: Feld, s läuft den Bogen entlang (spiegel: von rechts zum Scheitel und zurück), t nach außen. stelz: senkrechte Schenkel; sz: Höhe zu Breite"""
        N = self.N
        n = n or (12, 6, 5)[self.st]
        if self.st == 1 and innen is None and v1 - v0 < .25:
            innen = False  # flache Leiste auf der Wand: ohne Innenkante
        pk = []
        for i in range(n + 1):
            w = R(w0 + (w1 - w0) * i / n)
            s = i / n
            pk.append((math.cos(w), math.sin(w) * sz, 1 - abs(2 * s - 1) if spiegel else 1 - s))
        if stelz and w0 == 0 and w1 == 180:
            pk = [(1, -stelz, None)] + pk + [(-1, -stelz, None)]
        def ort(k, r):
            x, y, s = pk[k]
            return (c + x * r, z + (y if s is None else y * r))
        for k in range(len(pk) - 1):
            a, b, d, e = ort(k, r0), ort(k, r1), ort(k + 1, r1), ort(k + 1, r0)
            sa, sb = pk[k][2], pk[k + 1][2]
            q = None
            if uv and sa is not None and sb is not None:
                q = [uv(sa, 0), uv(sa, 1), uv(sb, 1), uv(sb, 0)]
            elif uv:
                g = sb if sa is None else sa
                q = [uv(g, 0), uv(g, 1), uv(g + .01, 1), uv(g + .01, 0)]
            N.flaeche([P(a[0], a[1], v1), P(b[0], b[1], v1), P(d[0], d[1], v1), P(e[0], e[1], v1)], mat, uv=q)
            if innen is not False:
                N.flaeche([P(a[0], a[1], v0), P(a[0], a[1], v1), P(e[0], e[1], v1), P(e[0], e[1], v0)], innen or (mat if not uv else 'stein'))
            if aussen and (aussen == 'immer' or self.st == 0 or v1 - v0 > .25 or v1 > .3):
                N.flaeche([P(b[0], b[1], v1), P(b[0], b[1], v0), P(d[0], d[1], v0), P(d[0], d[1], v1)], innen or (mat if not uv else 'stein'))

    def scheibe(self, P, c, z, r, v, mat, uv=None, n=None, sz=1., rand=0.):
        """Halbrunde Fläche (Lünette); uv: Feld, das die Halbscheibe umschließt; rand: Anteil, der ringsum wegfällt"""
        n = n or (12, 8, 5)[self.st]
        q = [(math.cos(math.pi * i / n), math.sin(math.pi * i / n)) for i in range(n + 1)]
        k = 1 - rand
        self.N.flaeche([P(c + x * r, z + y * r * sz, v) for x, y in q], mat, uv=[uv(.5 + x * .5 * k, y * k) for x, y in q] if uv else None, plan=self.M.plan(np.subtract(P(0, 0, 1), P(0, 0, 0))))

    def muschel(self, P, c, z, r, v0, tief, mat, uv, n=None, m=None, rand=.0):
        """Viertelkuppel (Konche) hinter einem Rundbogen: Halbmesser r, vorn bei v0, Grundriss tief nach innen. uv: Bild von vorn gesehen"""
        n, m, k = n or (12, 7, 5)[self.st], m or (4, 2, 1)[self.st], 1 - rand
        def pk(i, j):
            a, b = math.pi * i / n, R90 * j / m
            x, y = -math.cos(a), math.sin(a) * math.sin(b)
            return P(c + r * x, z + r * y, v0 - tief * math.sin(a) * math.cos(b)), uv(.5 + .5 * x * k, y * k)
        G = [[pk(i, j) for j in range(m + 1)] for i in range(n + 1)]
        for i in range(n):
            for j in range(m):
                e = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]
                e = [q for l, q in enumerate(e) if l == 0 or math.dist(q[0], e[l - 1][0]) > 1e-4]
                if math.dist(e[0][0], e[-1][0]) < 1e-4:
                    e.pop()
                if len(e) > 2:
                    self.N.flaeche([q[0] for q in e], mat, uv=[q[1] for q in e])

    # ---------- Kielbogen mit Krabben ----------
    def kiel(self, r1, spitze, w=48., n=9, bauch=.42):
        """Halber Umriss eines Kielbogens (rechts unten bis Spitze): Kreis mit r1 bis zum Winkel w, dann geschweift bis zur Höhe spitze. [(u, z), ...]"""
        m = max(2, round(n * .5))
        k = [(r1 * math.cos(R(w * i / m)), r1 * math.sin(R(w * i / m))) for i in range(m + 1)]
        (x, y), (tx, ty) = k[-1], (-math.sin(R(w)), math.cos(R(w)))
        l = x * bauch / max(.2, -tx)
        c = (x + tx * l, y + ty * l)
        c2 = (0.02 * r1, y + (spitze - y) * .55)
        for i in range(1, n - m + 1):  # kubische Kurve: läuft den Kreis weiter und steigt zuletzt steil zur Spitze
            t = i / (n - m)
            a, b, d, e = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
            k.append((a * x + b * c[0] + d * c2[0], a * y + b * c[1] + d * c2[1] + e * spitze))
        return k

    def giebel(self, P, c, z, ri, um, v0, v1, mat, stein='stein', sz=1., stelz=0., rand=.16, hinten=0.):
        """Kielbogengiebel: Fläche zwischen dem Kreis ri und dem Umriss um (aus kiel), Dicke v0..v1, obenauf ein vorstehender Rand"""
        N, n = self.N, len(um) - 1
        ga = um + [(-x, y) for x, y in um[-2::-1]]
        m = len(ga) - 1
        inn = [(ri * math.cos(math.pi * i / m), ri * math.sin(math.pi * i / m) * sz) for i in range(m + 1)]
        plan = self.M.plan(np.subtract(P(0, 0, 1), P(0, 0, 0)))
        for i in range(m):
            N.flaeche([P(c + inn[i][0], z + inn[i][1], v1), P(c + ga[i][0], z + ga[i][1], v1), P(c + ga[i + 1][0], z + ga[i + 1][1], v1), P(c + inn[i + 1][0], z + inn[i + 1][1], v1)], mat, plan=plan)
        if stelz:
            for s in (1, -1):
                q = [P(c + s * ri, z - stelz, v1), P(c + s * ga[0][0], z - stelz, v1), P(c + s * ga[0][0], z, v1), P(c + s * ri, z, v1)]
                N.flaeche(q if s > 0 else q[::-1], mat, plan=plan)
        nr = []
        for i in range(m + 1):
            a, b = ga[max(0, i - 1)], ga[min(m, i + 1)]
            l = math.dist(a, b) or 1
            nr.append(((b[1] - a[1]) / l, -(b[0] - a[0]) / l) if i != n else (0., 1.))
        d, vr = rand if self.st == 0 else 0., v1 + (.12 if self.st == 0 else 0.)
        au = [(x + nx * d, y + ny * d * (1.8 if i == n else 1)) for i, ((x, y), (nx, ny)) in enumerate(zip(ga, nr))]
        for i in range(m):
            if d:  # Randleiste: Stirn, Unterseite
                N.flaeche([P(c + ga[i][0], z + ga[i][1], vr), P(c + au[i][0], z + au[i][1], vr), P(c + au[i + 1][0], z + au[i + 1][1], vr), P(c + ga[i + 1][0], z + ga[i + 1][1], vr)], stein)
                if self.st == 0:
                    N.flaeche([P(c + ga[i][0], z + ga[i][1], v1), P(c + ga[i][0], z + ga[i][1], vr), P(c + ga[i + 1][0], z + ga[i + 1][1], vr), P(c + ga[i + 1][0], z + ga[i + 1][1], v1)], stein)
            N.flaeche([P(c + au[i][0], z + au[i][1], vr), P(c + au[i][0], z + au[i][1], v0), P(c + au[i + 1][0], z + au[i + 1][1], v0), P(c + au[i + 1][0], z + au[i + 1][1], vr)], stein)
        if hinten is not None and self.st < 2:
            N.flaeche([P(c + x, z + y, v0 - hinten) for x, y in reversed(au)], stein)
        return [(c + x, z + y, nx, ny) for (x, y), (nx, ny) in zip(au, nr)]

    def krabbe(self, P, u, z, nu, nz, g=1., v=0., mat='zier2', art=0):
        """Blattbüschel auf einer Giebelkante: drei nach außen gebogene Lappen, Richtung (nu, nz)"""
        N = self.N
        if self.st == 2:
            return
        tu, tz = -nz, nu
        Q = lambda s, h, w: P(u + (tu * s + nu * h) * g, z + (tz * s + nz * h) * g, v + w * g)
        if self.st == 1:
            N.flaeche([Q(-.45, 0, .06), Q(.45, 0, .06), Q(0, 1., .1)][::-1], mat)
            return
        um = [(-.16, 0), (-.60, .44), (-.24, .46), (-.34, .84), (0, 1.16), (.34, .84), (.24, .46), (.60, .44), (.16, 0)]  # spitze Lappen mit tiefen Buchten, oben nach vorn gerollt
        vo, hi = [N.punkt(Q(s, h, .05 + .20 * h * h - .05 * abs(s))) for s, h in um], [N.punkt(Q(s, h, -.07 + .12 * h * h)) for s, h in um]
        m = N.punkt(Q(0, .42, .20))
        for a, b in zip(vo, vo[1:]):
            N.flaeche([m, a, b], mat)
        N.flaeche(hi[::-1], mat)
        for i in (0, 3, 4, 7):
            N.flaeche([vo[i], hi[i], hi[i + 1], vo[i + 1]], mat)
        N.flaeche([m, vo[-1], hi[-1], hi[0], vo[0]], mat)

    # ---------- Türmchen ----------
    def tuermchen(self, x, y, z, b, hs, hk, dreh=0., mat='stein', dach='kegel', fahne='gold', saeulen='saeule2', figur=None):
        """Offenes Türmchen auf vier Säulen: Platte, Säulen hs hoch, Kasten mit Spitzbögen, Kranz, achtseitiger Helm hk hoch, Knauf, Fahne. figur(x, y, z) stellt etwas hinein"""
        N, st, m = self.N, self.st, self.N.marke()
        h, k = b / 2, b * .5
        zk = z + hs + k
        N.quader(x - h - .16, y - h - .16, z - .18, x + h + .16, y + h + .16, z, mat)
        zs = z + hs
        if st:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    N.dreh([(.12, z), (.12, zs)], saeulen, n=3, mitte=(x + sx * (h - .15), y + sy * (h - .15)), zu=False)
            N.quader(x - h, y - h, zs + k * .3, x + h, y + h, zk, mat, ohne='o')
        else:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    self.saeule(x + sx * (h - .15), y + sy * (h - .15), z, zs, .095 * b / 1.5, saeulen, kap=mat, fuss=mat, n=4 if st == 0 else 3, basis=False, platte=False)
            e = [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
            for i in range(4):
                a, c = e[i], e[(i + 1) % 4]
                N.wand(a, c, zs, zs + k, mat, [dict(u=h, z=zs, b=b - .5, h=.02, bogen='spitz', steil=.62, fuell=None, tief=.22, fein=2)], plan=self.M.plan((c[1] - a[1], a[0] - c[0], 0)))
                if st == 0:  # Innenseite
                    N.wand((c[0] + (x - c[0]) * .3, c[1] + (y - c[1]) * .3), (a[0] + (x - a[0]) * .3, a[1] + (y - a[1]) * .3), zs, zs + k, mat, [dict(u=h * .7, z=zs, b=(b - .5) * .99, h=.02, bogen='spitz', steil=.62, fuell=None, tief=.005, fein=2)])
            N.flaeche([(x - h + .1, y - h + .1, zs + k * .98), (x - h + .1, y + h - .1, zs + k * .98), (x + h - .1, y + h - .1, zs + k * .98), (x + h - .1, y - h + .1, zs + k * .98)], mat)
        if st == 0:
            N.quader(x - h - .14, y - h - .14, zk, x + h + .14, y + h + .14, zk + .16, mat)
        r = b * .47
        if st == 0:  # Kranz aus kleinen Giebeln
            for i in range(8):
                w = 2 * math.pi * i / 8
                c, s = math.cos(w), math.sin(w)
                q = lambda t, hh, d: (x + c * (r + d) - s * t, y + s * (r + d) + c * t, zk + .16 + hh)
                t = r * .40
                N.flaeche([q(-t, 0, .04), q(t, 0, .04), q(t, .34, .06), q(0, .62, .08), q(-t, .34, .06)], mat)
        N.dreh([(r, zk + .16), (r * .16, zk + .16 + hk), (r * .16, zk + .16 + hk + .02), (0, zk + .3 + hk)] if st == 0 else [(r * 1.1, zk), (0, zk + .5 + hk)], dach, n=8 if st == 0 else 4, mitte=(x, y), zu=False)
        if st == 0:
            zt = zk + .2 + hk
            N.dreh([(0, zt), (.11, zt + .16), (.05, zt + .3), (0, zt + .95)], mat, n=4, mitte=(x, y), zu=False)
            if fahne:
                N.quader(x, y - .012, zt + .74, x + .34, y + .012, zt + .92, fahne)
        if figur:
            figur(x, y, z)
        if dreh:
            N.drehe(dreh, um=(x, y), ab=m)

    # ---------- Balustrade ----------
    def balustrade(self, ring, z, h=1., mat='stein', zu=False, abst=.40, pf=2.8, d=.16, ohne_ende=False):
        """Brüstung aus kleinen Säulchen zwischen Pfosten, Handlauf und Sockel; ring: Mittellinie"""
        N, st = self.N, self.st
        for a, b in zip(ring, ring[1:] + (ring[:1] if zu else [])):
            L = math.dist(a, b)
            if L < .05:
                continue
            P, t = self.lage(a, b), d / 2
            def leiste(z0, z1, w):
                N.flaeche([P(0, z0, w), P(L, z0, w), P(L, z1, w), P(0, z1, w)], mat)
                N.flaeche([P(L, z0, -w), P(0, z0, -w), P(0, z1, -w), P(L, z1, -w)], mat)
                N.flaeche([P(0, z1, w), P(L, z1, w), P(L, z1, -w), P(0, z1, -w)], mat)
                if z0 > z + .1:
                    N.flaeche([P(0, z0, -w), P(L, z0, -w), P(L, z0, w), P(0, z0, w)], mat)
            if st:  # durchbrochene Fläche: die Löcher rechnet die Seite
                g = 'gelaender'
                for s in (1, -1):
                    N.flaeche([P(0, z, 0), P(L, z, 0), P(L, z + h, 0), P(0, z + h, 0)][::s], g, uv=[(0, 0), (L / h, 0), (L / h, 1), (0, 1)][::s])
                    if st == 2 or True:
                        break
                continue
            leiste(z, z + .12, t * 1.1)
            leiste(z + h - .14, z + h, t * 1.25)
            n = max(1, round(L / pf))
            for i in range(n + 1):
                if ohne_ende and i in (0, n):
                    continue
                x, y, _ = P(L * i / n, 0)
                N.quader(x - .12, y - .12, z, x + .12, y + .12, z + h + .05, mat, ohne='u')
                if st == 0:
                    N.dreh([(.12, z + h + .05), (0, z + h + .30)], mat, n=4, mitte=(x, y), zu=False)
            m = max(1, round(L / n / abst)) if st == 0 else max(1, round(L / n / (abst * 1.6)))
            r = .05 if st == 0 else .07
            for i in range(n):
                for j in range(1, m):
                    x, y, _ = P(L * (i + j / m) / n, 0)
                    N.dreh([(r, z + .12), (r * .8, z + h - .14)], mat, n=3, mitte=(x, y), zu=False)

    # ---------- Kuppel ----------
    def kuppel(self, x, y, prof, mat='blei', bahnen=10, n=None, ringe=None, breite=None):
        """Drehkörper mit mitlaufendem Foto: bahnen Wiederholungen rundum, v nach Bogenlänge. prof [(Halbmesser, Höhe), ...] von unten"""
        n = n or (36, 18, 12)[self.st]
        b, N = breite or self.M.mats[mat]['breite'], self.N
        rg, v = [], 0.
        for i, (r, z) in enumerate(prof):
            if i:
                v += math.dist(prof[i - 1], prof[i]) / b
            rg.append(([N.punkt((x + math.cos(2 * math.pi * k / n) * r, y + math.sin(2 * math.pi * k / n) * r, z)) for k in range(n)] if r > 1e-6 else None, v, z))
        for (a, va, _), (c, vc, zc) in zip(rg, rg[1:]):
            for k in range(n):
                j = (k + 1) % n
                u0, u1 = bahnen * k / n, bahnen * (k + 1) / n
                if c is None:
                    N.flaeche([a[k], a[j], (x, y, zc)], mat, uv=[(u0, va), (u1, va), ((u0 + u1) / 2, vc)])
                else:
                    N.flaeche([a[k], a[j], c[j], c[k]], mat, uv=[(u0, va), (u1, va), (u1, vc), (u0, vc)])

    def kugelkreuz(self, x, y, z, h, mat='gold', arm=1.1, stange='bronze'):
        """Kreuz mit vergoldeten Kugeln an allen Enden, wie auf den Kuppeln von San Marco"""
        N, st = self.N, self.st
        if st == 2 or st and h < 7:
            return
        d = .045 if st == 0 else .07
        N.quader(x - d, y - d, z, x + d, y + d, z + h, stange, ohne='u')
        kugeln = [(0, 0, h, .15)]
        for zz, l in ((h * .42, arm * .62), (h * .62, arm), (h * .82, arm * .62)):
            if st == 1 and l < arm:
                continue
            for q in ((l, 0), (0, l)) if st == 0 and l == arm else ((l, 0),):
                N.quader(x - q[0] - d * .6, y - q[1] - d * .6, z + zz - d * .6, x + q[0] + d * .6, y + q[1] + d * .6, z + zz + d * .6, stange)
                kugeln += [(s * q[0], s * q[1], zz, .13) for s in (-1, 1)]
        for a, b, c, r in kugeln:
            N.dreh([(0, z + c - r), (r, z + c), (0, z + c + r)], mat, n=4, mitte=(x + a, y + b), zu=False)

    # ---------- Standbilder ----------
    def standbild(self, ob, x, y, z, h, dreh=0., mat='figur'):
        """Setzt eine fertig aufgerichtete Figur (Objekt aus figur_scan: Höhe 1, Blick nach -y, Füße bei 0) verkleinert ins Netz"""
        if ob is None:
            if self.st < 2:  # Formprobe ohne Blender: Platzhalter
                self.N.dreh([(.16 * h, z), (.13 * h, z + .8 * h), (.07 * h, z + .86 * h), (.07 * h, z + h)], mat if isinstance(mat, str) else 'figur', n=5, mitte=(x, y))
            return
        N, m = self.N, self.N.marke()
        N.aus(ob, 'zier2w' if mat == 'zier2' and 'zier2w' in self.M.mats else mat)
        N.strecke(h, h, h, ab=m)
        N.drehe(dreh, ab=m)
        N.schiebe(x, y, z, ab=m)

    def fluegel(self, x, y, z, h, dreh=0., mat='figur', breit=False, neig=0.):
        """Flügelpaar hinter einem Standbild (gleiche Lage und Höhe wie dort): Bug als Wulst, eine Reihe langer Schwungfedern, darüber zwei Reihen Deckfedern. breit: ausgebreitet, sonst hängend; neig: Grad, um die das Paar zur Seite kippt"""
        N, st, w, ne = self.N, self.st, math.radians(dreh), math.radians(neig)
        if st == 2:
            return
        def ort(p):
            a, b, c = p
            a, c = a * math.cos(ne) - (c - .75) * math.sin(ne), .75 + a * math.sin(ne) + (c - .75) * math.cos(ne)
            return x + h * (a * math.cos(w) - b * math.sin(w)), y + h * (a * math.sin(w) + b * math.cos(w)), z + h * c
        bez = lambda q, s: tuple(q[0][i] * (1 - s) ** 2 + 2 * q[1][i] * s * (1 - s) + q[2][i] * s * s for i in range(3))
        # Bug: vom Schulterblatt zum Handgelenk und weiter zur Spitze; Enden der Schwungfedern
        bug, ende = (((.05, .07, .72), (.13, .15, 1.09), (.31, .15, .90)), ((.10, .14, .52), (.20, .21, .40), (.44, .17, .30))) if not breit else (((.05, .07, .74), (.22, .16, .96), (.46, .15, .93)), ((.13, .14, .48), (.52, .22, .42), (.86, .16, 1.0)))
        n = (11, 5)[st]
        for e in (-1, 1):
            f = lambda p, v=0.: ort((e * p[0], p[1] + v, p[2]))
            def feder(s0, s1, l0, l1, v):
                """Eine Feder zwischen den Stellen s0 und s1 des Bugs, von Anteil l0 bis l1 ihrer Länge, runde Spitze, vorn mit Mittelgrat"""
                a0, a1, b0, b1 = bez(bug, s0), bez(bug, s1), bez(ende, s0), bez(ende, s1)
                m = lambda p, q, l: tuple(p[i] + (q[i] - p[i]) * l for i in range(3))
                li, lk, ri, rk = m(a0, b0, l0), m(a0, b0, l1 - .07), m(a1, b1, l0), m(a1, b1, l1 - .07)
                mi = lambda p, q: tuple((p[i] + q[i]) / 2 for i in range(3))
                o, u = mi(li, ri), m(mi(a0, a1), mi(b0, b1), l1)
                spl, spr = m(m(a0, b0, l1 - .02), m(a1, b1, l1 - .02), .2), m(m(a0, b0, l1 - .02), m(a1, b1, l1 - .02), .8)  # Zwischenpunkte: runden die Spitze
                l, r = ([li, lk, spl, u], [ri, rk, spr, u]) if st == 0 else ([li, lk, u], [ri, rk, u])
                for rand in (l, r):
                    for p, q in zip(rand, rand[1:]):  # Vorder- und Rückseite gleich zerlegt: Die Federn sind verdreht, sonst klaffen Schlitze
                        g = [f(o), f(p), f(q)]
                        nx, ny = (sum((c[i] - d[i]) * (c[k] + d[k]) for c, d in zip(g, g[1:] + g[:1])) for i, k in ((1, 2), (2, 0)))
                        d = 1 if nx * math.sin(w) - ny * math.cos(w) > 0 else -1  # Vorderseite nach dem Blick der Figur richten
                        N.flaeche([f(o, -v - .012), f(p, -v), f(q, -v)][::d], mat), N.flaeche([f(o, -v + .005), f(p, -v), f(q, -v)][::-d], mat)
            for i in range(n):
                s0, s1 = i / n, (i + 1.12) / n
                feder(s0, min(1., s1), 0., 1. - .06 * (i % 2), .008 + .004 * (i % 2))
                if st == 0:
                    feder(s0, min(1., s1), 0., .58 - .05 * (i % 2), .026 + .004 * (i % 2))
                    feder(s0, min(1., s1), 0., .32 - .04 * (i % 2), .040 + .004 * (i % 2))
            k, r = (7, 3)[st], (.034, .03)[st]  # Wulst des Bugs
            for i in range(k):
                p, q = bez(bug, i / k), bez(bug, (i + 1) / k)
                rp, rq = r * (1.25 - .7 * i / k), r * (1.25 - .7 * (i + 1) / k)
                K = (5, 3)[st]
                for j in range(K):
                    c0, c1 = 2 * math.pi * j / K, 2 * math.pi * (j + 1) / K
                    g = lambda o, rr, c: f((o[0], o[1] + rr * math.sin(c), o[2] + rr * math.cos(c)))
                    v = [g(p, rp, c0), g(p, rp, c1), g(q, rq, c1), g(q, rq, c0)]
                    N.schraeg(v if e < 0 else v[::-1], mat)
            v = [g(bug[2], r * .55, 2 * math.pi * j / K) for j in range(K)]  # Ende des Wulsts schließen
            N.schraeg(v if e < 0 else v[::-1], mat)


def figur_scan(M, kennung, dreiecke, drehen=0., schnitt=None, achse='z', spiegel=False, ohne=None, huelle=0.):
    """Freier Scan als Figur: Höhe 1, Füße bei z 0, Mitte über 0, Blick nach -y. achse: Höhenachse des Scans; drehen: Grad, bis der Blick nach -y geht; schnitt: unterer Anteil, der wegfällt (Sockel);
    spiegel: links und rechts vertauscht; ohne: (Punkt, Normale) einer Ebene, hinter der alles wegfällt (Flügel); huelle: Maschenweite einer neuen, dichten Haut (für Scans mit Löchern, die sich sonst nicht ausdünnen lassen)"""
    if getattr(M, 'probe', False):
        return None
    ob = M.scan(kennung)

    def f(co, _):
        w = R(drehen)
        x, y, z = co.T if achse == 'z' else (co[:, 0], -co[:, 2], co[:, 1])
        x, y = x * math.cos(w) - y * math.sin(w), x * math.sin(w) + y * math.cos(w)
        lo, hi = z.min(), z.max()
        g = hi - lo
        k = (z - lo) / g > .3
        return np.stack([(x - np.median(x[k])) / g, (y - np.median(y[k])) / g, (z - lo) / g], 1)
    M.forme(ob, f)
    if ohne:
        M.schneide(ob, *ohne)
    if spiegel:
        M.forme(ob, lambda co, _: co * (-1, 1, 1))
        ob.data.flip_normals()
    if schnitt:
        M.schneide(ob, (0, 0, schnitt), (0, 0, 1))
        M.forme(ob, lambda co, _: np.stack([co[:, 0] / (1 - schnitt), co[:, 1] / (1 - schnitt), (co[:, 2] - schnitt) / (1 - schnitt)], 1))
    if huelle:
        ob = M.verschmelze([ob], huelle, 1)
    return M.dezimiere(ob, dreiecke, kennung + '_%d' % dreiecke)


def welt(lat, lon, nord):
    """Funktion (x, y) in Modellachsen -> [lon, lat]; nord: Kompassrichtung der y-Achse"""
    c, s, kl, kb = math.cos(R(nord)), math.sin(R(nord)), 1 / 110950., 1 / (111320. * math.cos(R(lat)))
    return lambda x, y: [round(lon + (x * c + y * s) * kb, 7), round(lat + (-x * s + y * c) * kl, 7)]


def meergott(M, dreiecke, spiegel=False, arme=(30., 58.)):
    """Bärtiger Meergott mit nacktem Oberkörper und Hüfttuch (Oceanus, Tritonen), Höhe 1, Blick nach -y: Zeus vom Artemision (CC0) mit gesenkten Armen. arme: Grad, um die (rechter, linker) Arm nach unten geht"""
    if getattr(M, 'probe', False):
        return None
    import bpy
    ob = figur_scan(M, 'kas2100', 60000)

    def senke(co, _):
        co = co.copy()
        for s, a in ((-1, arme[0]), (1, arme[1])):
            t = np.clip((co[:, 0] * s - .095) / .07, 0, 1) * (co[:, 2] > .6)
            w = R(a) * t * t * (3 - 2 * t)
            x, z = co[:, 0] * s - .11, co[:, 2] - .80
            co[:, 0], co[:, 2] = s * (.11 + x * np.cos(w) + z * np.sin(w)), .80 - x * np.sin(w) + z * np.cos(w)
        return co
    M.forme(ob, senke)
    n, p, f = 72, [], []  # Tuch: Wulst um die Hüfte, darunter Falten, an der einen Seite bis zur Wade
    stufen = [(.585, .100), (.590, .118), (.565, .128), (.545, .118), (.47, .135), (.38, .150), (.30, .158)]
    for j, (z, r) in enumerate(stufen):
        for i in range(n):
            w = 2 * math.pi * i / n
            tief = max(0, j - 3) / 3
            fa = .010 * tief * (math.sin(9 * w + 2.5 * tief) + .6 * math.sin(17 * w)) + (.004 * math.sin(5 * w + 40 * z) if 0 < j < 4 else 0)
            p.append(((r + fa) * 1.12 * math.cos(w), (r + fa) * .92 * math.sin(w) + .01, z - .10 * tief * max(0, math.cos(w - .5)) + .035 * math.cos(w + .6) * (1 - tief)))
    m = len(stufen)
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)[::-1] for j in range(m - 1) for i in range(n)] + [tuple(range(n)), tuple((m - 1) * n + i for i in range(n))[::-1]]
    me = bpy.data.meshes.new('tuch')
    me.from_pydata(p, [], f)
    tuch = bpy.data.objects.new('tuch', me)
    bpy.context.scene.collection.objects.link(tuch)
    ob = M.verschmelze([ob, tuch], .0055, 1)
    if spiegel:
        M.forme(ob, lambda co, _: co * (-1, 1, 1))
        ob.data.flip_normals()
    return M.dezimiere(ob, dreiecke, 'meergott_%d%d' % (dreiecke, spiegel), wichtig=(lambda co: (co[:, 2] > .87) & (abs(co[:, 0]) < .09), .22))


def apostel(M, dreiecke, ohne, spiegel=False):
    """Bärtiger Mann im langen Gewand (Petrus, Paulus), Höhe 1, Blick nach -y: Gewand des Erzengels Gabriel ohne Flügel, Kopf des Zeus vom Artemision (beide CC0)"""
    if getattr(M, 'probe', False):
        return None
    leib = figur_scan(M, 'kas1221k', 60000, ohne=ohne)
    co = np.empty(len(leib.data.vertices) * 3, np.float32)
    leib.data.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    hals = co[(co[:, 2] > .845) & (co[:, 2] < .865) & (abs(co[:, 0]) < .08)].mean(0)
    M.schneide(leib, (0, 0, .862), (0, 0, -1))
    kopf = figur_scan(M, 'kas2100', 80000)  # der volle Körper: Der einzelne Kopfscan ist hohl und reißt beim Verschmelzen auf
    for p, q in (((0, 0, .842), (0, 0, 1)), ((-.047, 0, 0), (1, 0, 0)), ((.047, 0, 0), (-1, 0, 0))):
        M.schneide(kopf, p, q)

    def dreh(c, _):  # Blick von der Seite nach vorn
        o = np.median(c[c[:, 2] > .9], 0)
        x, y, w = c[:, 0] - o[0], c[:, 1] - o[1], R(-48)
        return np.stack([hals[0] + 1.08 * (x * np.cos(w) - y * np.sin(w)), hals[1] - .012 + 1.08 * (x * np.sin(w) + y * np.cos(w)), .832 + 1.08 * (c[:, 2] - .842)], 1)
    M.forme(kopf, dreh)
    ob = M.verschmelze([leib, kopf], .0055, 1)
    if spiegel:
        M.forme(ob, lambda co, _: co * (-1, 1, 1))
        ob.data.flip_normals()
    return M.dezimiere(ob, dreiecke, 'apostel_%d%d' % (dreiecke, spiegel), wichtig=(lambda co: co[:, 2] > .84, .3))
