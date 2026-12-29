# Werkzeug für Wahrzeichen und Bautypen der 3D-Welt (Pyramide, Dom, Brücke, Dorfkirche, Torii ...).
# Ein Skript mark_<kennung>.py oder typ_<name>.py baut damit ein Modell in drei Detailstufen, backt Alter, Schatten in den Ritzen und
# Relief in einen Atlas je Stufe und schreibt GLB, WebP und ein Beiblatt (JSON). Das Rezept steht in agents/wahrzeichen.md.
# Aufruf:   blender -b --factory-startup -P mark_<kennung>.py -- <Texturensammlung> <Ausgabeordner>
# Register: blender -b --factory-startup -P mark.py -- register <Ordner mit den Beiblättern>
# Achsen beim Bauen wie in Blender: x nach Osten, y nach Norden, z nach oben, Meter, Ursprung in der Mitte des Grundrisses auf dem Boden.
# Flächen gegen den Uhrzeigersinn, von außen gesehen. In der Datei steht danach x Ost, y oben, z Süd (wie die Welt).
import bpy, bmesh, math, os, sys, json, struct, time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Knoten, argumente, nach_srgb, von_srgb, pixel, halb, saum, schreibe, lade  # noqa: E402,F401

R = math.radians


def umriss(footprint, lat, lon, rand=3.):
    """Aus dem Umriss der Liste ([[lon, lat], ...]) die Fläche für fertig(grund=...): konvexe Hülle, ringsum rand Meter weiter.
    lat, lon: Mitte des Modells. Dort setzt die Welt keine eigenen Häuser, Bäume und kein Gras."""
    mx, my = 111320 * math.cos(math.radians(lat)), 110950
    p = sorted({((a - lon) * mx, (b - lat) * my) for a, b in footprint})

    def halb(q):
        h = []
        for c in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (c[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (c[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(c)
        return h[:-1]
    h = halb(p) + halb(p[::-1])
    cx, cy = sum(q[0] for q in h) / len(h), sum(q[1] for q in h) / len(h)
    aus = []
    for x, y in h:
        l = math.hypot(x - cx, y - cy) or 1.
        aus.append([round(lon + (x + (x - cx) / l * rand * 1.3) / mx, 7), round(lat + (y + (y - cy) / l * rand * 1.3) / my, 7)])
    return aus


def zufall(saat):
    return np.random.default_rng(saat)


class Netz:
    """Ein Stück Geometrie. Punkte werden beim Zusammensetzen verschmolzen (0,5 mm), geteilte Punkte ergeben weiche Kanten bis zum Winkel der Stufe."""

    def __init__(self, mal, name):
        self.mal, self.name, self.v, self.f = mal, name, [], []

    def punkt(self, p):
        self.v.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.v) - 1

    def flaeche(self, pkt, mat, uv=None, plan=-1, kantig=False, norm=None):
        """pkt: Punkte (x, y, z) oder Nummern aus punkt(). uv: eigene Kachel-Koordinaten je Ecke (in Wiederholungen), sonst Kastenprojektion.
        plan: Nummer aus Mal.plan(); solche Flächen werden für den Atlas flach in dieser Richtung abgewickelt (eine Insel statt vieler).
        norm: eigene Richtung (x, y, z) für Licht und Backstrahlen statt der Flächennormale. Für glatte Ersatzflächen gestufter Bauten (Pyramide,
        Treppe, Tribüne): vom Boden sieht man nur die Stirnseiten der Stufen, die Fläche soll also so beleuchtet sein wie diese (waagrecht nach außen)
        und beim Backen nur sie treffen. drehe() dreht diese Richtung nicht mit."""
        idx = [p if isinstance(p, int) else self.punkt(p) for p in pkt]
        self.f.append((idx, mat, uv, plan, kantig, norm))

    def schraeg(self, pkt, mat, **kw):
        """Geneigte Fläche (Dach, Helm, Abdeckung): das Foto liegt in der Fläche, waagrecht entlang der Traufe und aufrecht den Hang hinauf"""
        p = np.array(pkt, float)
        n = np.cross(p[1] - p[0], p[2] - p[0])
        n /= np.linalg.norm(n) or 1
        u = np.cross((0, 0, 1.), n)
        u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-6 else np.array((1., 0, 0))
        v = np.cross(n, u)
        b = self.mal.mats[mat]['breite']
        self.flaeche([tuple(q) for q in p], mat, uv=[(float(q @ u) / b, float(q @ v) / b) for q in p], **kw)

    def viereck(self, a, b, c, d, mat, **kw):
        self.flaeche([a, b, c, d], mat, **kw)

    def quader(self, x0, y0, z0, x1, y1, z1, mat, ohne='', dreh=0., um=None, **kw):
        """Kasten. ohne: Seiten weglassen, Buchstaben u (unten) o (oben) w e s n. dreh: Drehung um z in Grad um den Punkt um (sonst Kastenmitte)."""
        cx, cy = um if um else ((x0 + x1) / 2, (y0 + y1) / 2)
        c, s = math.cos(R(dreh)), math.sin(R(dreh))
        P = lambda x, y, z: self.punkt((cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c, z))
        p = [P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0), P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)]
        for k, q in (('u', (0, 3, 2, 1)), ('o', (4, 5, 6, 7)), ('s', (0, 1, 5, 4)), ('e', (1, 2, 6, 5)), ('n', (2, 3, 7, 6)), ('w', (3, 0, 4, 7))):
            if k not in ohne:
                self.flaeche([p[i] for i in q], mat, **kw)

    def wand(self, a, b, z0, z1, mat, luecken=(), tiefe=.3, laibung=None, plan=-1, giebel=None, fein=7):
        """Senkrechte Wand von a nach b (x, y); außen ist rechts der Laufrichtung. luecken: Öffnungen als dict
        {u: Mitte entlang der Wand, z: Unterkante, b: Breite, h: Höhe bis zum Bogenansatz, bogen: 'spitz' | 'rund' | 'recht' | 'kreis' (Rundfenster: Durchmesser b, h zählt nicht), fuell: Material der
        Füllung (Glas, Tür) oder None = offen, tief: eigene Tiefe, sprosse: Material einer Mittelsprosse mit Querholz (sprossenbreit: ihre halbe Breite in m, sonst nach Fensterbreite, höchstens 9 cm), steil: Höhe des Spitzbogens / Breite,
        masswerk: Material für Mittelpfosten, zwei Teilbögen und einen Kreis im Bogenfeld (nur 'spitz'), speichen: Zahl der Speichen einer Fensterrose ('kreis', aus dem Material masswerk), lamellen: Material schräger Schallbretter,
        eisen: Material dünner Quer- und Längsstäbe vor dem Glas (Bleifelder), fein: eigene Zahl der Bogenpunkte, gewaende: Material eines vorstehenden Steinrahmens um die Öffnung}.
        giebel: Höhe einer Giebelspitze über z1 in Wandmitte. laibung: Material der Laibungen (sonst mat). Liefert die Umrisse der Öffnungen (u, z)."""
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ab = self.marke()
        P = lambda u, z, t=0.: (u, t, z)  # Wand entlang +x, außen -y, Tiefe nach innen +y
        ls = sorted(luecken, key=lambda l: l['u'])
        oben = (lambda u: z1 + giebel * (1 - abs(2 * u / L - 1))) if giebel else (lambda u: z1)
        spalten = []  # Öffnungen mit gleicher Mitte stehen übereinander (Portal, Fenster, Schallöffnung eines Turms)
        for l in ls:
            if spalten and abs(spalten[-1][0]['u'] - l['u']) < .05:
                spalten[-1].append(l)
            else:
                spalten.append([l])
        for sp in spalten:
            sp.sort(key=lambda l: l['z'])
        kante = lambda sp, s: sp[0]['u'] + s * max(l['b'] for l in sp) / 2
        grenzen = [0.] + [(kante(p, 1) + kante(q, -1)) / 2 for p, q in zip(spalten, spalten[1:])] + [L]
        umrisse = []

        def kopf(u0, u1):  # obere Punkte eines Wandstücks von rechts nach links, mit Giebelspitze falls sie darin liegt
            return [P(u1, oben(u1))] + ([P(L / 2, oben(L / 2))] if giebel and u0 < L / 2 < u1 else []) + [P(u0, oben(u0))]

        def flanke(e, s, za, zb):  # Rand eines Wandstücks von za hinauf bis zb, links (s = -1) oder rechts (1): senkrecht bei e, im Giebel die Dachschräge entlang
            schraege = lambda z: L / 2 + s * L / 2 * (1 - (z - z1) / giebel) if giebel and z > z1 else L / 2 + s * L / 2
            f = lambda z: (max if s < 0 else min)(e, schraege(z))
            return [P(f(za), za)] + ([P(e, oben(e))] if za < oben(e) - 1e-4 and oben(e) < zb - 1e-4 else []) + ([P(f(zb), zb)] if zb > za + 1e-4 else [])
        if not ls:
            self.flaeche([P(0, z0), P(L, z0)] + kopf(0, L), mat, plan=plan)
        unten = z0
        for i, j, l, sp in [(i, j, l, sp) for i, sp in enumerate(spalten) for j, l in enumerate(sp)]:
            ub = unten if j else z0  # Unterkante des Wandstücks um diese Öffnung
            u0, u1, c, w, zb, zs = grenzen[i], grenzen[i + 1], l['u'], l['b'] / 2, l['z'], l['z'] + l['h']
            art, n = l.get('bogen', 'spitz'), l.get('fein', fein)
            links, rechts = [(c - w, zb), (c - w, zs)], [(c + w, zs), (c + w, zb)]
            if art == 'spitz':  # zwei Kreisbögen; steil = Scheitelhöhe / Breite (0,87 = gleichseitig)
                st = l.get('steil', .87) * 2 * w
                r = (w * w + st * st) / (2 * w)  # Halbmesser, damit der Bogen senkrecht am Ansatz beginnt und im Scheitel endet
                a1 = math.asin(min(1., st / r))
                bog = [(c - w + r - r * math.cos(a1 * k / n), zs + r * math.sin(a1 * k / n)) for k in range(1, n + 1)]
                links += bog
                rechts = [(2 * c - u, z) for u, z in reversed(bog[:-1])] + rechts
            elif art == 'rund':
                bog = [(c - w * math.cos(math.pi / 2 * k / n), zs + w * math.sin(math.pi / 2 * k / n)) for k in range(1, n + 1)]
                links += bog
                rechts = [(2 * c - u, z) for u, z in reversed(bog[:-1])] + rechts
            elif art == 'kreis':  # volle Runde ab dem tiefsten Punkt, im Uhrzeigersinn
                zs = zb + w
                links = [(c - w * math.sin(math.pi * k / (2 * n)), zs - w * math.cos(math.pi * k / (2 * n))) for k in range(2 * n + 1)]
                rechts = [(2 * c - u, z) for u, z in reversed(links[:-1])]
            else:
                links.append((c, zs))
            um = links + rechts  # von unten links im Uhrzeigersinn bis unten rechts
            ap = links[-1]
            umrisse.append(um)
            if zb > ub + 1e-4:
                self.flaeche(flanke(u1, 1, ub, zb) + flanke(u0, -1, ub, zb)[::-1], mat, plan=plan)
            if j < len(sp) - 1:  # darüber folgt noch eine Öffnung: waagrechter Schnitt in der Mitte dazwischen
                unten = (ap[1] + sp[j + 1]['z']) / 2
                kl, kr = [P(c, unten)] + flanke(u0, -1, max(zb, ub), unten)[:0:-1], flanke(u1, 1, max(zb, ub), unten)[1:] + [P(c, unten)]
            else:
                kl, kr = kopf(u0, c), kopf(c, u1)
                kl, kr = kl[:-1] if max(zb, ub) > oben(u0) - 1e-4 else kl, kr[1:] if max(zb, ub) > oben(u1) - 1e-4 else kr
            self.flaeche(flanke(u0, -1, max(zb, ub), max(zb, ub)) + [P(u, z) for u, z in links] + ([] if abs(kl[0][2] - ap[1]) < 1e-4 else [kl[0]]) + kl[1:], mat, plan=plan)
            self.flaeche([P(u, z) for u, z in rechts] + flanke(u1, 1, max(zb, ub), max(zb, ub)) + kr[:-1] + ([] if abs(kr[-1][2] - ap[1]) < 1e-4 else [kr[-1]]) + [P(*ap)], mat, plan=plan)
            t = l.get('tief', tiefe)
            lm = laibung or mat
            for (ua, za), (ub, zb2) in zip(um, um[1:] + um[:1]):  # Laibung ringsum, auch die Sohlbank
                if (zb <= z0 + 1e-4 and za == zb2 == zb) or (ua == ub and za == zb2):
                    continue
                self.flaeche([P(ua, za), P(ua, za, t), P(ub, zb2, t), P(ub, zb2)], lm)
            if l.get('fuell'):
                self.flaeche([P(u, z, t) for u, z in reversed(um)], l['fuell'], plan=plan if self.mal.mats[l['fuell']]['dichte'] <= 1.5 else -1)  # feine Füllung (Holztür mit gebackenem Foto) bekommt eine eigene, dichtere Insel
            if l.get('sprosse'):
                s, d = l['sprosse'], l.get('sprossenbreit', min(.09, w * .12))
                self.quader(c - d, t - .12, zb, c + d, t + .02, ap[1] - .02, s, ohne='uon')
                self.quader(c - w, t - .10, zs - d, c + w, t + .02, zs + d, s, ohne='ewn')
            halb = lambda z: math.sqrt(max(0., w * w - (z - zs) ** 2)) if art == 'kreis' else w if z <= zs or art == 'recht' else max(0., w - r + math.sqrt(max(0., r * r - (z - zs) ** 2))) if art == 'spitz' else math.sqrt(max(0., w * w - (z - zs) ** 2))  # halbe lichte Breite auf Höhe z
            if l.get('masswerk') and art == 'spitz':
                s, d, tm = l['masswerk'], min(.075, w * .1), t - .07

                def band(pts, zu=False):  # schmales Steinband entlang eines Linienzugs (u, z), knapp vor dem Glas
                    m, nr = len(pts), []
                    for (ua, za), (ub, zb2) in zip(pts, pts[1:] + (pts[:1] if zu else [])):
                        ln = math.hypot(ub - ua, zb2 - za) or 1.
                        nr.append((-(zb2 - za) / ln, (ub - ua) / ln))
                    ver = []  # Versatz je Punkt auf Gehrung: stumpf gestoßene Stücke ergäben an jedem Knick eine Zacke
                    for k in range(m):
                        (xa, ya), (xb, yb) = nr[k - 1] if k or zu else nr[0], nr[k % len(nr)] if k < len(nr) else nr[-1]
                        q = d / max(.35, 1. + xa * xb + ya * yb)
                        ver.append(((xa + xb) * q, (ya + yb) * q))
                    for k in range(len(nr)):
                        (ua, za), (ub, zb2), (na, ma), (nb, mb) = pts[k], pts[(k + 1) % m], ver[k], ver[(k + 1) % m]
                        self.flaeche([P(ua - na, za - ma, tm), P(ub - nb, zb2 - mb, tm), P(ub + nb, zb2 + mb, tm), P(ua + na, za + ma, tm)], s)
                self.quader(c - d, tm, zb, c + d, t + .02, zs + .05, s, ohne='uon')
                w2 = w / 2
                st2 = .8 * 2 * w2
                r2 = (w2 * w2 + st2 * st2) / (2 * w2)
                a2 = math.asin(min(1., st2 / r2))
                for mitte in (c - w2, c + w2):  # zwei Teilbögen
                    li = [(mitte - w2 + r2 - r2 * math.cos(a2 * k / n), zs + r2 * math.sin(a2 * k / n)) for k in range(n + 1)]
                    band(li)
                    band([(2 * mitte - u, z) for u, z in reversed(li)])
                zk = zs + st2 + (st - st2) * .30  # Kreis im Bogenfeld
                rk = min(halb(zk) * .62, (zs + st - zk) * .7)
                band([(c + rk * math.cos(2 * math.pi * k / 10), zk + rk * math.sin(2 * math.pi * k / 10)) for k in range(10)], zu=True)
            if l.get('speichen'):  # Rosenfenster: Zahl der Speichen; innerer Ring und kleine Kreise am Rand, aus Stein vor dem Glas
                s, m, tm = l.get('masswerk') or mat, l['speichen'], t - .1
                ring = lambda ri, ra, k, mu=c, mz=zs, q=24: [P(mu + r * math.cos(2 * math.pi * i / q), mz + r * math.sin(2 * math.pi * i / q), tm) for r, i in ((ri, k), (ra, k), (ra, k + 1), (ri, k + 1))]
                for k in range(24):
                    self.flaeche(ring(w * .17, w * .25, k), s)
                for k in range(m):
                    w1, d = 2 * math.pi * (k + .5) / m, w * .032
                    ca, sa = math.cos(w1), math.sin(w1)
                    self.flaeche([P(c + r * ca - q * sa, zs + r * sa + q * ca, tm) for r, q in ((w * .24, -d), (w * .99, -d), (w * .99, d), (w * .24, d))], s)
                    w1 = 2 * math.pi * k / m
                    rk = w * .74 * math.sin(math.pi / m)
                    for i in range(8):
                        self.flaeche(ring(rk * .74, rk, i, c + w * .74 * math.cos(w1), zs + w * .74 * math.sin(w1), 8), s)
            if l.get('eisen'):  # Bleifelder: Querstäbe alle 45 cm, dazu Längsstäbe je Fensterbahn
                s, te = l['eisen'], t - .03
                bahnen = [(-w / 2,), (w / 2,)] if l.get('masswerk') else [(0.,)]
                z = zb + .45
                while z < ap[1] - .35:
                    hw = halb(z) - .01
                    self.flaeche([P(c - hw, z - .014, te), P(c + hw, z - .014, te), P(c + hw, z + .014, te), P(c - hw, z + .014, te)], s)
                    z += .45
                for (m,) in bahnen:
                    zo = zs if l.get('masswerk') else ap[1] - .1
                    self.flaeche([P(c + m - .012, zb, te - .002), P(c + m + .012, zb, te - .002), P(c + m + .012, zo, te - .002), P(c + m - .012, zo, te - .002)], s)
            if l.get('lamellen'):
                z, sl = zb + .12, l.get('schritt', .27)  # Abstand der Bretter
                while z < ap[1] - sl:
                    hw = halb(z + sl * .35) - .02
                    if hw > .12:
                        self.flaeche([P(c - hw, z, t - .25), P(c + hw, z, t - .25), P(c + hw, z + sl * .63, t - .03), P(c - hw, z + sl * .63, t - .03)], l['lamellen'])
                    z += sl
            if l.get('gewaende'):
                s, br, v = l['gewaende'], l.get('rahmen', .3), .12
                nrm = []
                for (ua, za), (ub, zb2) in zip(um, um[1:]):
                    ln = math.hypot(ub - ua, zb2 - za) or 1.
                    nrm.append((-(zb2 - za) / ln, (ub - ua) / ln))
                aus = []
                for k, (u, z) in enumerate(um):
                    na, nb = nrm[max(0, k - 1)], nrm[min(len(nrm) - 1, k)]
                    mu, mz = na[0] + nb[0], na[1] + nb[1]
                    ln = math.hypot(mu, mz) or 1.
                    aus.append((u + mu / ln * br, z + mz / ln * br))
                for k in range(len(um) - 1):
                    (ua, za), (ub, zb2), (oa, pa), (ob, pb) = um[k], um[k + 1], aus[k], aus[k + 1]
                    self.flaeche([P(ua, za, -v), P(ub, zb2, -v), P(ob, pb, -v), P(oa, pa, -v)], s)  # Stirn
                    self.flaeche([P(oa, pa, -v), P(ob, pb, -v), P(ob, pb), P(oa, pa)], s)  # außen
                    self.flaeche([P(ub, zb2, -v), P(ua, za, -v), P(ua, za), P(ub, zb2)], s)  # innen, zur Laibung
        self.drehe(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), ab=ab)
        self.schiebe(a[0], a[1], 0., ab=ab)
        return umrisse

    def dreh(self, prof, mat, n=16, mitte=(0., 0.), sx=1., sy=1., zu=True, **kw):
        """Drehkörper um die Senkrechte: prof = [(Radius, Höhe), ...] von unten nach oben. Radius 0 schließt zu einer Spitze. sx, sy strecken zur Ellipse."""
        ringe = []
        for r, z in prof:
            if r <= 1e-6:
                ringe.append([self.punkt((mitte[0], mitte[1], z))])
            else:
                ringe.append([self.punkt((mitte[0] + math.cos(2 * math.pi * i / n) * r * sx, mitte[1] + math.sin(2 * math.pi * i / n) * r * sy, z)) for i in range(n)])
        for a, b in zip(ringe, ringe[1:]):
            for i in range(n):
                j = (i + 1) % n
                if len(a) == 1 and len(b) == 1:
                    continue
                if len(a) == 1:
                    self.flaeche([a[0], b[j], b[i]], mat, **kw)
                elif len(b) == 1:
                    self.flaeche([a[i], a[j], b[0]], mat, **kw)
                else:
                    self.flaeche([a[i], a[j], b[j], b[i]], mat, **kw)
        if zu:
            if len(ringe[0]) > 1:
                self.flaeche(list(reversed(ringe[0])), mat, **kw)
            if len(ringe[-1]) > 1:
                self.flaeche(ringe[-1], mat, **kw)

    def zug(self, prof, pfad, mat, zu=False, **kw):
        """Zieht einen Querschnitt prof = [(quer, hoch), ...] (gegen den Uhrzeigersinn, in Laufrichtung gesehen) an einem waagrechten Weg pfad = [(x, y, z), ...] entlang."""
        n, ringe = len(pfad), []
        for i, p in enumerate(pfad):
            a, b = pfad[max(i - 1, 0)], pfad[min(i + 1, n - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            l = math.hypot(dx, dy) or 1
            qx, qy = dy / l, -dx / l  # rechts der Laufrichtung
            ringe.append([self.punkt((p[0] + qx * u, p[1] + qy * u, p[2] + h)) for u, h in prof])
        m = len(prof)
        for a, b in zip(ringe, ringe[1:]):
            for i in range(m if zu else m - 1):
                j = (i + 1) % m
                self.flaeche([a[i], b[i], b[j], a[j]], mat, **kw)

    def aus(self, ob, mat, **kw):
        """Übernimmt ein fertiges Blender-Objekt (mit Modifikatoren ausgewertet, in Weltlage)"""
        dg = bpy.context.evaluated_depsgraph_get()
        me = ob.evaluated_get(dg).to_mesh()
        mw = ob.matrix_world
        basis = len(self.v)
        for v in me.vertices:
            self.v.append(tuple(mw @ v.co))
        for p in me.polygons:  # mat darf auch eine Funktion (Mittelpunkt, Normale) -> Name sein
            self.f.append(([basis + i for i in p.vertices], mat(mw @ p.center, p.normal) if callable(mat) else mat, None, -1, False, None))
        ob.evaluated_get(dg).to_mesh_clear()

    def schiebe(self, dx=0., dy=0., dz=0., ab=0):
        self.v[ab:] = [(x + dx, y + dy, z + dz) for x, y, z in self.v[ab:]]

    def drehe(self, grad, um=(0., 0.), ab=0):
        c, s = math.cos(R(grad)), math.sin(R(grad))
        self.v[ab:] = [(um[0] + (x - um[0]) * c - (y - um[1]) * s, um[1] + (x - um[0]) * s + (y - um[1]) * c, z) for x, y, z in self.v[ab:]]

    def strecke(self, sx=1., sy=1., sz=1., ab=0):
        self.v[ab:] = [(x * sx, y * sy, z * sz) for x, y, z in self.v[ab:]]

    def marke(self):
        """Stand merken, um danach nur das neu Gebaute zu schieben oder zu drehen (ab=marke)"""
        return len(self.v)


class Mal:
    """Ein Wahrzeichen (art='mark') oder ein Bautyp (art='typ').
    atlas: Kantenlänge des Atlas je Stufe (nah, mittel, fern). gross: Maßstab für Alter und Ritzen (1 = Haus, 8 = Pyramide)."""

    def __init__(self, kennung, sammlung, aus, name=None, art='mark', atlas=(2048, 1024, 1024), gross=1., glatt=35., orm=False, ao_weite=None):
        self.schnell = bool(os.environ.get('RAMPE_SCHNELL'))  # zum Ausprobieren: halbe Auflösung, weniger Proben
        self.id, self.name, self.art, self.lib, self.aus = kennung, name or kennung, art, sammlung, aus
        self.roh = bool(os.environ.get('MARK_ROH'))  # nur die Form prüfen: winziger Atlas, eine Probe, kein Relief und keine Schatten (Sekunden statt Minuten)
        self.atlas = [256 if self.roh else n // 2 if self.schnell else n for n in atlas]
        self.gross, self.glatt, self.orm = gross, glatt, orm
        os.makedirs(os.path.join(aus, 'kachel'), exist_ok=True)
        self.mats, self.quellen, self.plaene, self.stufen, self.meta = {}, {}, [], {}, {}
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'
        p = bpy.context.preferences.addons['cycles'].preferences
        for typ in (() if self.roh or os.environ.get('MARK_CPU') else ('OPTIX', 'CUDA')):  # die Formprobe rechnet auf dem Prozessor: kein Warten auf die Grafikkarte
            try:
                p.compute_device_type = typ
                p.get_devices()
                if any(d.type == typ for d in p.devices):
                    for d in p.devices:
                        d.use = d.type == typ
                    sc.cycles.device = 'GPU'
                    break
            except Exception:
                pass
        sc.world = bpy.data.worlds.new('welt')
        sc.world.light_settings.distance = ao_weite or .9 * gross  # Reichweite der gebackenen Schatten in Metern
        sc.view_settings.view_transform = 'Standard'
        self.sc = sc

    # ---------- Materialien ----------
    def _tex(self, tex, karte):
        p = os.path.join(self.lib, 'tex', tex, karte + '.jpg')
        if tex not in self.quellen:
            try:
                m = json.load(open(os.path.join(self.lib, 'tex', tex, 'meta.json'), encoding='utf-8'))
                self.quellen[tex] = {'id': tex, 'quelle': m.get('quelle'), 'lizenz': m.get('lizenz')}
            except Exception:
                self.quellen[tex] = {'id': tex, 'quelle': None, 'lizenz': None}
        return p if os.path.exists(p) else None

    def _mittel(self, tex, karte='color'):
        p = self._tex(tex, karte)
        if not p:
            return None
        a = lade(p, 64, karte != 'color')[:, :, :3]
        return (von_srgb(a) if karte == 'color' else a).reshape(-1, 3).mean(0)

    # Fotos von Quadermauern: Unterkanten der Steinreihen (0 bis 1, von unten). Damit wechselt die Seite je Wiederholung zufällig die Reihe, und kein Stein kehrt sichtbar wieder
    # Einzelne Steine im Foto (u, v, Breite, Höhe; v von unten), nach Seitenverhältnis geordnet: für steine=True
    STEINE = {'sandstone_blocks_05': [(0.3514, 0.3727, 0.0802, 0.1506), (0.3437, 0.1408, 0.0714, 0.1123), (0.8525, 0.8359, 0.1724, 0.1506), (0.4979, 0.528, 0.1734, 0.1506), (0.7262, -0.0104, 0.1724, 0.1486), (0.2308, 0.8359, 0.1806, 0.1506), (0.1361, 0.528, 0.1806, 0.1506), (0.3168, 0.528, 0.1812, 0.1506), (0.4317, 0.3727, 0.1936, 0.1506), (0.7681, 0.6822, 0.207, 0.1517), (0.0248, 0.8359, 0.206, 0.1506), (0.6444, 0.8359, 0.2081, 0.1506), (0.5751, 0.2557, 0.161, 0.1139), (0.9213, 0.528, 0.2148, 0.1506), (0.4079, 0.2557, 0.1672, 0.1139), (0.1284, 0.3727, 0.2231, 0.1506), (0.9042, 0.3727, 0.2241, 0.1506), (0.5021, -0.0104, 0.2241, 0.1486), (0.4115, 0.8359, 0.2329, 0.1506), (0.0145, 0.2557, 0.1827, 0.1139), (0.6713, 0.528, 0.25, 0.1506), (0.8986, -0.0104, 0.2733, 0.1486), (0.1972, 0.2557, 0.2107, 0.1139), (0.6253, 0.3727, 0.279, 0.1506), (0.1211, 0.1408, 0.2226, 0.1123), (-0.0248, 0.6822, 0.3209, 0.1517), (0.1718, -0.0104, 0.3302, 0.1486), (0.736, 0.2557, 0.2785, 0.1139), (0.8126, 0.1408, 0.3085, 0.1123), (0.2961, 0.6822, 0.472, 0.1517), (0.4151, 0.1408, 0.3975, 0.1123)],
              'assuan_granit': [(0, 0, 0.3, 0.42), (0.377, 0.613, 0.35, 0.42), (0.754, 0.226, 0.4, 0.42), (0.131, 0.839, 0.45, 0.42), (0.508, 0.452, 0.5, 0.42), (0.885, 0.065, 0.55, 0.42), (0.262, 0.678, 0.6, 0.42), (0.639, 0.291, 0.65, 0.42), (0.016, 0.904, 0.7, 0.42), (0.393, 0.517, 0.75, 0.42), (0.77, 0.13, 0.8, 0.42), (0.147, 0.743, 0.85, 0.42)],
              'Granite002B': [(0, 0, 0.3, 0.42), (0.377, 0.613, 0.35, 0.42), (0.754, 0.226, 0.4, 0.42), (0.131, 0.839, 0.45, 0.42), (0.508, 0.452, 0.5, 0.42), (0.885, 0.065, 0.55, 0.42), (0.262, 0.678, 0.6, 0.42), (0.639, 0.291, 0.65, 0.42), (0.016, 0.904, 0.7, 0.42), (0.393, 0.517, 0.75, 0.42), (0.77, 0.13, 0.8, 0.42), (0.147, 0.743, 0.85, 0.42)]}
    REIHEN = {'large_sandstone_blocks_01': (.185, .431, .689, .930), 'sandstone_blocks_05': (.141, .255, .373, .526, .682, .835, .989), 'sandstone_blocks_08': (.002, .200, .399, .598, .799)}

    def knoten(self, name, kachel=None, breite=1., rau=.8, nk=1., dichte=1., einfarbig=False):
        """Neues Material zum Selberstecken. kachel: Foto, das die Seite später als Feinzeichnung darüberlegt (dann hier NICHT das Foto, sondern
        seine mittlere Farbe benutzen: mittel() liefert sie). Am Ende k.fertig(farbe, rau, normal) rufen. nk: Stärke des Reliefs der Kachel in der Seite."""
        m = bpy.data.materials.new(name)
        e = {'mat': m, 'i': len(self.mats), 'kachel': kachel, 'breite': breite, 'rau': rau, 'nk': nk, 'dichte': dichte, 'einfarbig': True if (einfarbig and kachel) else None}
        if kachel:
            e['mittel'] = [float(x) for x in self._mittel(kachel)]
            r = self._mittel(kachel, 'rough')
            e['rau'] = float(np.clip((r[0] if r is not None else .85) * rau, .05, 1))
        self.mats[name] = e
        return Knoten(m)

    def _altern(self, k, farbe, rau, schmutz, var, streifen, moos, dreck, kante, patina):
        """Alter über einer Oberfläche: fleckige Helligkeit, Dreck in Ritzen, Regenbahnen, Grün unten, graue Krusten. Alles im Maßstab gross."""
        g = self.gross
        if var:
            farbe = k.farbmal(farbe, k.vek(*[k.spanne(k.plus(k.mal(k.rauschen(.9 / g, 3, versatz=3.1), .7), k.mal(k.rauschen(.12 / g, 2, versatz=4.6), .3)), .3, .7, 1 - var, 1 + var)] * 3))
        normal = k.rund(kante)[0] if kante else None
        if patina:
            pt = k.spanne(k.plus(k.rauschen(1.6 / g, 4, .6, versatz=11.3), k.mal(k.rauschen(9 / g, 3, versatz=12.9), .25)), .52, .80, 0, patina, weich=True)
            farbe = k.mix(pt, farbe, (.20, .19, .17))
        if schmutz:
            ao = k.ritzen(.32 * g)
            d = k.spanne(k.plus(ao, k.mal(k.rauschen(7 / g, 4, versatz=1.7), .35)), .55, 1.2, schmutz, 0, weich=True)
            farbe = k.mix(d, farbe, dreck)
            rau = k.math('ADD', rau, k.mal(d, .2), clamp=True)
        if streifen:
            bahn = k.spanne(k.rauschen(5 / g, 3, sx=1, sy=.06, versatz=5.3), .5, .78, 0, 1, weich=True)
            unter = k.spanne(k.ritzen(.9 * g), .5, 1., 1, .25)
            farbe = k.mix(k.mal(k.mal(bahn, unter), streifen), farbe, dreck)
        if moos:
            gr = k.spanne(k.plus(k.y, k.mal(k.rauschen(3 / g, 3, versatz=8.2), .5 * g)), .05 * g, .7 * g, moos, 0, weich=True)
            farbe = k.mix(gr, farbe, (.07, .10, .05))
        return farbe, rau, normal

    def foto(self, name, tex, breite, kachel=True, hell=None, farbe=None, schmutz=.4, var=.08, streifen=.2, moos=0., relief=1., kante=.01, rau=1.,
             dreck=(.10, .085, .07), patina=0., nk=1., dichte=1., mehr=None, einfarbig=False, streu=False, steine=False, saum=None, lose=None, gitter=None, kaefig=None, bild=False):
        """Material aus einem Foto der Sammlung. breite: echte Breite einer Wiederholung in Metern.
        kachel=True (große Flächen): die Seite kachelt das Foto scharf darüber, der Atlas trägt nur Farbton, Alter und Schatten.
        kachel=False (kleine, einmalige Teile): das Foto wird ganz in den Atlas gebacken.
        einfarbig: die Kachel gibt in der Seite nur Helligkeit, die Farbe kommt allein aus dem Atlas (für Fotos mit Moos oder Farbstich).
        streu: die Seite mischt zwei versetzte Ausschnitte, damit sich nichts wiederholt (Sand, Schutt, Putz, Fels; nicht für Fotos mit Fugen, die stehen in REIHEN).
        steine: Quaderwerk aus einzelnen Blöcken: jeder Block zeigt einen ganzen Stein des Fotos (Ausschnitte in STEINE), die Seite würfelt Breite, Helligkeit, Neigung, Fugen und
        Bruchkanten. Solche Flächen brauchen eigene uv: v = Nummer der Steinlage + Anteil, u = Lauflänge in Lagenhöhen (Beispiel: pyramide() in mark_gizeh.py).
        bild: gezeichnetes Bild (Schild, Laterne, Fahne): die Seite behält die großen Farbflächen der Kachel, statt sie wie bei Mauern gegen den Atlas herauszurechnen.
        saum: (von, bis) in Kachelbreiten: das Teil wird zum Rand hin durchsichtig; eigene uv nötig, v = Abstand vom Außenrand. Für Sand und Schutt, der weich in jeden Boden übergeht.
        lose: das Teil legt sich in der Welt auf das wirkliche Gelände: 2 = Punkt für Punkt (Sand, Schuttfuß), 1 = jeder zusammenhängende Stein für sich, senkrecht verschoben.
        Im Modell liegt dafür der Boden bei z 0.
        kaefig: so weit (m) reichen die Backstrahlen dieser Flächen höchstens nach außen, statt des Käfigs der Stufe. Für Böden, auf denen dünn Sand liegt: sonst backt der Sand mit hinein.
        gitter: (Art, Teilung, Stabbreite, Rand), alles in Kachelbreiten: durchbrochene Fläche (Fachwerkträger, Geländer), die Löcher rechnet die Seite scharf in jedem Abstand; von beiden
        Seiten sichtbar, eigene uv nötig (u längs, v quer). Arten: 1 Träger mit gekreuzten Streben zwischen zwei Gurten (v 0 bis 1), 2 endloses Rautenfeld (Rand: Breite der waagrechten Stäbe),
        3 Geländer mit senkrechten Stäben (v 0 bis 1), 4 Zierkranz mit Ringen (v 0 bis 1), 5 Bogenreihe (v ab Oberkante nach unten, Stabbreite: Pfeiler). hell: auf diese mittlere Helligkeit und farblos stellen, farbe: danach einfärben. mehr(k, farbe) -> farbe: eigener Zusatz (Schichten, Bemalung)."""
        k = self.knoten(name, tex if kachel else None, breite, rau, nk, dichte, einfarbig)
        if kachel:
            self.mats[name]['reihen'], self.mats[name]['streu'] = None if steine else self.REIHEN.get(tex), True if streu else None
            self.mats[name]['bild'] = True if bild else None
            self.mats[name]['steine'], self.mats[name]['saum'], self.mats[name]['lose'] = self.STEINE[tex] if steine else None, saum, lose
        self.mats[name]['gitter'], self.mats[name]['kaefig'] = list(gitter) if gitter else None, kaefig
        m = self._mittel(tex)
        c = k.mix(0., tuple(m), tuple(m)) if kachel else k.bild(self._tex(tex, 'color'), breite)
        if hell:
            c = k.farbmal(c, tuple(float(hell / max(x, .02)) for x in m))
        if farbe:
            c = k.farbmal(c, farbe)
        pr = self._tex(tex, 'rough')
        r = self.mats[name]['rau'] if kachel else (k.mal(k.grau(k.bild(pr, breite, True)), rau) if pr else rau * .85)
        if mehr:
            c = mehr(k, c)
        c, r, nrm = self._altern(k, c, r, schmutz, var, streifen, moos, dreck, kante, patina)
        pd = self._tex(tex, 'disp')
        if pd and relief and not kachel:
            nrm = k.relief(k.grau(k.bild(pd, breite, True)), relief, .012, nrm)
        k.fertig(c, r, nrm)
        return name

    def farbton(self, name, farbe, rau=.7, schmutz=.4, var=.1, streifen=.15, kante=.004, glanz=0., dichte=.6, dreck=(.10, .085, .07), durch=None):
        """Schlichte Farbe ohne Foto (Lack, Blech, Stoff), mit etwas Alter. glanz=1 markiert Glas und Wasserflächen (nur mit orm=True wirksam). dreck: Farbe der Schmutzbahnen.
        durch: klares Glas, durch das man in der Welt hindurchsieht: Deckkraft der Scheibe (0.3 bis 0.6); die Scheibe spiegelt dort den Himmel, die Farbe ist der Ton der Spiegelung (hell wählen)."""
        k = self.knoten(name, None, 1., rau, 0., dichte)
        c, r, nrm = self._altern(k, k.mix(0., farbe, farbe), rau, schmutz, var, streifen, 0, dreck, kante, 0)
        k.fertig(c, r, nrm, glas=glanz)
        self.mats[name]['glas'] = durch
        return name

    # ---------- Geometrie ----------
    def plan(self, normale):
        """Abwickelrichtung anmelden: alle Flächen mit dieser Nummer werden entlang der Normale flach in den Atlas gelegt"""
        n = np.array(normale, float)
        self.plaene.append(n / np.linalg.norm(n))
        return len(self.plaene) - 1

    def netz(self, name='netz'):
        return Netz(self, name)

    def stufe(self, i, netze, quelle=None, kaefig=.5, glatt=None, packen='AABB'):
        """Legt die Detailstufe i fest (0 nah, 1 mittel, 2 fern). quelle: woraus gebacken wird: None = aus sich selbst (Stufe 0) bzw. aus Stufe 0;
        oder eine Liste von Blender-Objekten (feines Urbild, mit Mal.material() belegt). kaefig: wie weit das Urbild höchstens von dieser Stufe abweicht (m)."""
        self.stufen[i] = {'netze': netze if isinstance(netze, (list, tuple)) else [netze], 'quelle': quelle, 'kaefig': kaefig, 'glatt': glatt, 'packen': packen}

    def objekt(self, netze, name='urbild'):
        """Macht aus Netzen ein Blender-Objekt, z. B. als Teil des Urbilds zum Backen"""
        return self._objekt(name, netze if isinstance(netze, (list, tuple)) else [netze], self.glatt)

    def material(self, ob, name):
        """Belegt ein Blender-Objekt ganz mit einem Material (für Urbilder zum Backen)"""
        ob.data.materials.clear()
        if callable(name):  # je Fläche: name(Mittelpunkt, Normale) -> Materialname
            for m in sorted(self.mats.values(), key=lambda m: m['i']):
                ob.data.materials.append(m['mat'])
            mw = ob.matrix_world
            for p in ob.data.polygons:
                p.material_index = self.mats[name(mw @ p.center, p.normal)]['i']
        else:
            ob.data.materials.append(self.mats[name]['mat'])
        return ob

    def verschmelze(self, obs, voxel, glaetten=2):
        """Vereint sich überlappende Körper zu einer geschlossenen Haut (Voxel-Neuvernetzung mit Kantenlänge voxel in Metern)"""
        for o in bpy.context.selected_objects:
            o.select_set(False)
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1:
            bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        ob.data.remesh_voxel_size = voxel
        ob.data.use_remesh_fix_poles = False
        bpy.ops.object.voxel_remesh()
        if glaetten:
            m = ob.modifiers.new('glatt', 'SMOOTH')
            m.factor, m.iterations = .6, glaetten
            bpy.ops.object.modifier_apply(modifier=m.name)
        return ob

    def dezimiere(self, ob, dreiecke, name='klein', wichtig=None):
        """Kopie eines Objekts mit etwa so vielen Dreiecken. wichtig=(Funktion, Anteil): die Funktion sagt je Punkt (n x 3), ob er zu einem Teil gehört, den man genau ansieht
        (Gesicht); dieser Teil bekommt den Anteil der Dreiecke. Beide Teile werden nacheinander vereinfacht, der andere bleibt dabei stehen: so reißt keine Naht"""
        neu = ob.copy()
        neu.data = ob.data.copy()
        neu.name = name
        bpy.context.scene.collection.objects.link(neu)
        for o in bpy.context.selected_objects:
            o.select_set(False)
        neu.select_set(True)
        bpy.context.view_layer.objects.active = neu

        def runter(ziel, schutz=None):
            jetzt = sum(len(p.vertices) - 2 for p in neu.data.polygons)
            m = neu.modifiers.new('dez', 'DECIMATE')
            m.ratio = min(1., ziel / max(jetzt, 1))
            if schutz is not None:
                for g in list(neu.vertex_groups):
                    neu.vertex_groups.remove(g)
                g = neu.vertex_groups.new(name='frei')
                g.add([int(i) for i in np.nonzero(~schutz)[0]], 1., 'REPLACE')
                m.vertex_group, m.vertex_group_factor = 'frei', 1000.
            bpy.ops.object.modifier_apply(modifier=m.name)
        if wichtig is None:
            runter(dreiecke)
            return neu
        f, anteil = wichtig

        def lage():
            co = np.empty(len(neu.data.vertices) * 3, np.float32)
            neu.data.vertices.foreach_get('co', co)
            return np.asarray(f(co.reshape(-1, 3)), bool)
        w = lage()
        kopf = sum(len(p.vertices) - 2 for p in neu.data.polygons if all(w[v] for v in p.vertices))
        runter(kopf + dreiecke * (1. - anteil), w)
        runter(dreiecke, ~lage())
        return neu

    def koerper(self, form, mitte, groesse, dreh=(0., 0., 0.), teilung=3, name='k'):
        """Grundkörper als Blender-Objekt zum Verschmelzen: form 'kugel', 'kasten', 'walze' oder 'kegel'; groesse = volle Ausdehnung (x, y, z); dreh in Grad."""
        if form == 'kugel':
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=teilung, radius=.5)
        elif form == 'walze':
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.5, depth=1)
        elif form == 'kegel':
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=.5, radius2=0, depth=1)
        else:
            bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.view_layer.objects.active
        ob.name = name
        ob.scale = groesse
        ob.rotation_euler = [R(a) for a in dreh]
        ob.location = mitte
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        return ob

    def scan(self, kennung, dreiecke=0):
        """Freier 3D-Scan als Objekt: <Sammlung>/scan/<kennung>/modell.(stl|obj|ply|glb) mit meta.json (quelle, lizenz, urheber). Trägt die Quelle in die
        Beschreibung ein und bricht ab, wenn die Lizenz nicht CC0 oder gemeinfrei ist. dreiecke > 0 dünnt ihn gleich aus; das Ergebnis bleibt als duenn_<n>.npz neben dem Scan
        liegen, denn Laden und Ausdünnen kosten beim großen Scan jedes Mal eine halbe Minute."""
        ordner = os.path.join(self.lib, 'scan', kennung)
        m = json.load(open(os.path.join(ordner, 'meta.json'), encoding='utf-8'))
        liz = str(m.get('lizenz') or '')
        if not (liz.upper().startswith('CC0') or 'gemeinfrei' in liz.lower() or 'public domain' in liz.lower()):
            raise RuntimeError('Scan %s: Lizenz "%s" ist nicht erlaubt' % (kennung, liz))
        self.quellen['scan:' + kennung] = {'id': kennung, 'quelle': m.get('quelle'), 'lizenz': liz, 'urheber': m.get('urheber'), 'titel': m.get('titel')}
        pfad = next(os.path.join(ordner, d) for d in sorted(os.listdir(ordner)) if d.startswith('modell.'))
        merk = os.path.join(ordner, 'duenn_%d.npz' % dreiecke) if dreiecke else None
        if merk and os.path.exists(merk) and os.path.getmtime(merk) >= os.path.getmtime(pfad):
            d = np.load(merk)
            me = bpy.data.meshes.new('scan_' + kennung)
            me.from_pydata(d['v'].tolist(), [], d['f'].tolist())
            me.update()
            ob = bpy.data.objects.new('scan_' + kennung, me)
            bpy.context.scene.collection.objects.link(ob)
            return ob
        lader = {'.stl': bpy.ops.wm.stl_import, '.obj': bpy.ops.wm.obj_import, '.ply': bpy.ops.wm.ply_import, '.glb': bpy.ops.import_scene.gltf}[os.path.splitext(pfad)[1]]
        lader(filepath=pfad)
        ob = next(o for o in bpy.context.selected_objects if o.type == 'MESH')
        ob.name = 'scan_' + kennung
        if dreiecke:
            klein = self.dezimiere(ob, dreiecke, ob.name + '_k')
            if len(klein.data.polygons) > dreiecke * 1.2:  # Scan mit Kanten, an denen drei Flächen hängen: dort bleibt das Ausdünnen stecken. Erst eine geschlossene Haut, dann ausdünnen
                bpy.data.objects.remove(klein)
                ob = self.verschmelze([ob], max(ob.dimensions) / 280., 1)
                klein = self.dezimiere(ob, dreiecke, 'scan_' + kennung + '_k')
            print('Scan %s: %d Dreiecke verlangt, %d bekommen' % (kennung, dreiecke, len(klein.data.polygons)))
            bpy.data.objects.remove(ob)
            ob = klein
            me = ob.data
            me.calc_loop_triangles()
            v, t = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loop_triangles) * 3, np.int32)
            me.vertices.foreach_get('co', v)
            me.loop_triangles.foreach_get('vertices', t)
            neu = '%s.%d.npz' % (merk[:-4], os.getpid())
            np.savez(neu, v=v.reshape(-1, 3), f=t.reshape(-1, 3))
            os.replace(neu, merk)
        return ob

    def schneide(self, ob, punkt, normale):
        """Schneidet ob an einer Ebene ab (behält die Seite, in die normale zeigt) und schließt die Schnittfläche"""
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=punkt, plane_no=normale, clear_inner=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)], sides=0)
        bm.to_mesh(ob.data)
        bm.free()
        return ob

    def weiche(self, ob, maske, runden=10, staerke=.5):
        """Glättet nur dort, wo maske(co, normale) > 0 ist (Feld 0..1 je Ecke): nimmt Zierrat weg, rundet Verwittertes"""
        me = ob.data
        n = len(me.vertices)
        co = np.empty(n * 3, np.float64)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        no = np.empty(n * 3, np.float64)
        me.vertices.foreach_get('normal', no)
        w = np.clip(np.asarray(maske(co.copy(), no.reshape(-1, 3)), np.float64), 0, 1)[:, None] * staerke
        ka = np.empty(len(me.edges) * 2, np.int64)
        me.edges.foreach_get('vertices', ka)
        a, b = np.concatenate([ka[::2], ka[1::2]]), np.concatenate([ka[1::2], ka[::2]])
        grad = np.maximum(np.bincount(a, minlength=n), 1)
        for _ in range(runden):
            mittel = np.stack([np.bincount(a, weights=co[b, i], minlength=n) for i in range(3)], 1) / grad[:, None]
            co += (mittel - co) * w
        me.vertices.foreach_set('co', co.ravel())
        me.update()

    def forme(self, ob, fn):
        """Verschiebt die Punkte eines Objekts: fn(co: Feld n x 3, normale: Feld n x 3) -> neue co. Zum Verjüngen, Biegen, Eindellen, Schichten."""
        me = ob.data
        co = np.empty(len(me.vertices) * 3, np.float64)
        me.vertices.foreach_get('co', co)
        no = np.empty(len(me.vertices) * 3, np.float64)
        me.vertices.foreach_get('normal', no)
        neu = np.asarray(fn(co.reshape(-1, 3).copy(), no.reshape(-1, 3)), np.float64)
        me.vertices.foreach_set('co', neu.ravel())
        me.update()
        return ob

    # ---------- Zusammensetzen, Abwickeln, Backen ----------
    def _objekt(self, name, netze, glatt):
        bm = bmesh.new()
        uva, uvk = bm.loops.layers.uv.new('atlas'), bm.loops.layers.uv.new('kachel')
        lp, le, ln, lk = bm.faces.layers.int.new('plan'), bm.faces.layers.int.new('eigen'), bm.faces.layers.float_vector.new('norm'), bm.faces.layers.float.new('eng')
        for n in netze:
            eng = getattr(n, 'eng', 0.)
            vs = [bm.verts.new(p) for p in n.v]
            for idx, mat, uv, pl, kantig, norm in n.f:
                if len(set(idx)) < 3:
                    continue
                try:
                    f = bm.faces.new([vs[i] for i in idx])
                except ValueError:
                    continue
                f.material_index, f[lp], f.smooth, f[lk] = self.mats[mat]['i'], pl, not kantig, eng
                if norm is not None:
                    f[ln] = norm
                if uv is not None:
                    f[le] = 1
                    for l, u in zip(f.loops, uv):
                        l[uvk].uv = u
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        br = [1.] * len(self.mats)
        for m in self.mats.values():
            br[m['i']] = m['breite']
        mittel = {}
        nr = getattr(self, 'rund', False)
        nr = 0 if nr is True or not nr else int(nr)
        if getattr(self, 'rund', False):  # gewachsene Formen: Projektionsachse aus der über die Nachbarn gemittelten Richtung, sonst wechselt das Foto auf buckligem Fels alle paar Dreiecke die Seite
            mittel = {f: f.normal.copy() for f in bm.faces if f.smooth and not f[le]}
            nb = {f: [g for e in f.edges for g in e.link_faces if g is not f and g in mittel and g.normal.dot(f.normal) > .3] for f in mittel}
            for _ in range(10):
                mittel = {f: (v + sum((mittel[g] for g in nb[f]), v * 0.)).normalized() for f, v in mittel.items()}
        for f in bm.faces:  # Kachel-Koordinaten als Kastenprojektion, wo keine eigenen stehen
            if f[le]:
                continue
            n, b = f.normal, br[f.material_index]
            a = max(range(3), key=lambda i: abs(n[i]))
            t = None
            if f in mittel:
                g = max(range(3), key=lambda i: abs(mittel[f][i]))
                a = g if abs(n[g]) > .42 else a  # höchstens 2,4-fach gedehnt
                if nr > 4:  # rund = 8, 16 ...: so viele Blickrichtungen ringsum statt nur der vier Achsen, dazu die Neigung in Schritten von 30 Grad: schräg stehender Fels und geneigte
                    # Mauerkronen werden kaum noch gedehnt. Vorher lag das Foto auf einer 60 Grad geneigten Fläche 2,4-fach in die Länge gezogen (Taltempel, 28.12.)
                    m = mittel[f]
                    e = round(math.asin(max(-1., min(1., m.z))) / (math.pi / 6)) * (math.pi / 6)
                    w = round(math.atan2(m.y, m.x) / (2 * math.pi / nr)) * (2 * math.pi / nr)
                    if abs(e) < 1.4 and (n.x * math.cos(w) + n.y * math.sin(w)) * math.cos(e) + n.z * math.sin(e) > .6:
                        t = ((-math.sin(w), math.cos(w)), (-math.sin(e) * math.cos(w), -math.sin(e) * math.sin(w), math.cos(e)))
                    elif abs(e) >= 1.4 and abs(n.z) > .6:
                        a = 2
            for l in f.loops:
                c = l.vert.co
                u = (c.x * t[0][0] + c.y * t[0][1], c.x * t[1][0] + c.y * t[1][1] + c.z * t[1][2]) if t else (c.x, c.y) if a == 2 else (c.y, c.z) if a == 0 else (c.x, c.z)
                l[uvk].uv = (u[0] / b, u[1] / b)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for m in sorted(self.mats.values(), key=lambda m: m['i']):
            me.materials.append(m['mat'])
        ob = bpy.data.objects.new(name, me)
        ob['figuren'] = any(getattr(n, 'fein', None) for n in netze)
        self.sc.collection.objects.link(ob)
        me.set_sharp_from_angle(angle=R(glatt))
        fn = self._norm(me)
        if fn is not None:  # eigene Lichtrichtungen als feste Ecknormalen (alles Dreiecke: Ecke = 3 * Fläche + 0..2); Nullen lassen die übliche Normale stehen
            fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
            me.normals_split_custom_set(np.repeat(fn, 3, 0).tolist())
        me.uv_layers.active = me.uv_layers['atlas']
        me.uv_layers['atlas'].active_render = True
        return ob

    def _norm(self, me):
        """Eigene Lichtrichtungen je Fläche (n x 3, Nullen = keine) oder None, wenn das Netz keine hat"""
        a = me.attributes.get('norm')
        if a is None:
            return None
        fn = np.empty(len(me.polygons) * 3, np.float32)
        a.data.foreach_get('vector', fn)
        fn = fn.reshape(-1, 3).astype(np.float64)
        return fn if np.abs(fn).sum() > 0 else None

    def _backnetz(self, ob):
        """Kopie zum Backen, in der jeder Punkt genau eine Lichtrichtung hat. Cycles kennt je Punkt nur eine: wo sich Flächen verschiedener Richtung bloß an einem
        Punkt berühren (Wand und Fensterrahmen, Dach und Giebel), nahm es irgendeine davon, und auf ebenen Wänden lagen gebackene Farbverläufe."""
        me = ob.data
        if me.normals_domain != 'CORNER':
            return ob
        nl = len(me.loops)
        lv = np.empty(nl, np.int32)
        me.loops.foreach_get('vertex_index', lv)
        cn = np.empty(nl * 3, np.float32)
        me.corner_normals.foreach_get('vector', cn)
        cn = cn.reshape(-1, 3)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        _, erst, neu = np.unique(np.concatenate([lv[:, None], np.round(cn * 250).astype(np.int64)], 1), axis=0, return_index=True, return_inverse=True)
        m2 = bpy.data.meshes.new(me.name + '_back')
        m2.vertices.add(len(erst))
        m2.vertices.foreach_set('co', co.reshape(-1, 3)[lv[erst]].ravel())
        m2.loops.add(nl)
        m2.loops.foreach_set('vertex_index', neu.ravel().astype(np.int32))
        nf = len(me.polygons)
        m2.polygons.add(nf)
        ls = np.empty(nf, np.int32)
        me.polygons.foreach_get('loop_start', ls)
        m2.polygons.foreach_set('loop_start', ls)
        mi = np.empty(nf, np.int32)
        me.polygons.foreach_get('material_index', mi)
        for m in me.materials:
            m2.materials.append(m)
        m2.polygons.foreach_set('material_index', mi)
        m2.polygons.foreach_set('use_smooth', np.ones(nf, bool))
        m2.update(calc_edges=True)
        for l in me.uv_layers:
            uv = np.empty(nl * 2, np.float32)
            l.data.foreach_get('uv', uv)
            m2.uv_layers.new(name=l.name).data.foreach_set('uv', uv)
        if 'atlas' in m2.uv_layers:  # verschmolzene Scans haben keine Abwicklung
            m2.uv_layers.active = m2.uv_layers['atlas']
            m2.uv_layers['atlas'].active_render = True
        m2.normals_split_custom_set(cn.tolist())
        o2 = bpy.data.objects.new(ob.name + '_back', m2)
        o2.matrix_world = ob.matrix_world.copy()
        self.sc.collection.objects.link(o2)
        return o2

    def _eins(self, obs, urbilder):
        """Vereint die Quellen eines Backlaufs zu einem Objekt. Blender startet sonst je Objekt einen eigenen Lauf: hundert Figuren kosten dann eine Stunde statt einer Minute"""
        if len(obs) < 2:
            return obs
        teile = []
        for o in obs:
            if any(o is u for u in urbilder):  # nie das Urbild selbst verbrauchen, die nächste Stufe braucht es noch
                k = o.copy()
                k.data = o.data.copy()
                self.sc.collection.objects.link(k)
                o = k
            teile.append(o)
        self._waehle(teile, teile[0])
        bpy.ops.object.join()
        eins = bpy.context.view_layer.objects.active
        print('Quellen vereint: %d Objekte, %d Flächen' % (len(teile), len(eins.data.polygons)))
        return [eins]

    def _kaefig(self, ob, weite):
        """Käfig für das Backen: dasselbe Netz, jede Ecke um weite hinausgeschoben, und zwar entlang der eigenen Lichtrichtung ihrer Flächen (sonst der
        Flächennormale). Die Backstrahlen laufen vom Käfig zur Fläche: über einer Fläche mit waagrechter Richtung treffen sie nur die Stirnseiten der Stufen."""
        me = ob.data
        fn = self._norm(me)
        pn = np.empty(len(me.polygons) * 3, np.float32)
        me.polygons.foreach_get('normal', pn)
        pn = pn.reshape(-1, 3).astype(np.float64)
        eigen = np.abs(fn).sum(1) > 0
        pn[eigen] = fn[eigen] / np.linalg.norm(fn[eigen], axis=1, keepdims=True)
        fl = np.empty(len(me.polygons), np.float32)
        me.polygons.foreach_get('area', fl)
        lv = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get('vertex_index', lv)
        r = np.zeros((len(me.vertices), 3))
        np.add.at(r, lv, np.repeat(pn * np.maximum(fl, 1e-6)[:, None], 3, 0))
        r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9)
        knapp = np.ones(len(me.vertices))  # an Kanten weiter hinaus, damit der Käfig von jeder angrenzenden Fläche den vollen Abstand hat
        np.minimum.at(knapp, lv, (r[lv] * np.repeat(pn, 3, 0)).sum(1))
        r /= np.clip(knapp, .35, 1.)[:, None]
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        k = ob.copy()
        k.data = me.copy()
        k.name = ob.name + '_kaefig'
        self.sc.collection.objects.link(k)
        eng, knapp = {m['i']: m['kaefig'] for m in self.mats.values() if m.get('kaefig')}, self._eng(me)
        if eng or knapp is not None:
            mi, je = np.empty(len(me.polygons), np.int32), np.full(len(me.vertices), float(weite))
            me.polygons.foreach_get('material_index', mi)
            np.minimum.at(je, lv, np.repeat(np.array([eng.get(int(i), 1e9) for i in mi]), 3))
            if knapp is not None:
                np.minimum.at(je, lv, np.repeat(np.where(knapp > 0, knapp, 1e9), 3))
            weite = je[:, None]
        k.data.vertices.foreach_set('co', (co.reshape(-1, 3) + r * weite).astype(np.float32).ravel())
        k.data.update()
        k.hide_render = True
        return k

    def _kaefig_ecken(self, ziel, ob, weite):
        """Käfig wie cage_extrusion (jede Ecke entlang ihrer Lichtnormale hinaus), nur dürfen einzelne Flächen (Netz.eng) einen engeren haben. ziel kommt aus _backnetz (je Punkt eine Richtung), ob ist das Netz davor: dieselben Flächen, aber mit der Angabe eng"""
        me = ziel.data
        lv, cn, co = np.empty(len(me.loops), np.int32), np.empty(len(me.loops) * 3, np.float32), np.empty(len(me.vertices) * 3, np.float32)
        me.loops.foreach_get('vertex_index', lv)
        me.corner_normals.foreach_get('vector', cn)
        me.vertices.foreach_get('co', co)
        r, je, eng = np.zeros((len(me.vertices), 3), np.float32), np.full(len(me.vertices), float(weite)), self._eng(ob.data)
        r[lv] = cn.reshape(-1, 3)
        np.minimum.at(je, lv, np.repeat(np.where(eng > 0, eng, 1e9), 3))
        k = ziel.copy()
        k.data = me.copy()
        k.name = ziel.name + '_kaefig'
        self.sc.collection.objects.link(k)
        k.data.vertices.foreach_set('co', (co.reshape(-1, 3) + r * je[:, None]).astype(np.float32).ravel())
        k.data.update()
        k.hide_render = True
        return k

    def _eng(self, me):
        """Käfigweite je Fläche (Figuren: Netz.eng) oder None, wenn keine gesetzt ist"""
        a = me.attributes.get('eng')
        if a is None or len(a.data) != len(me.polygons):
            return None
        w = np.empty(len(me.polygons), np.float32)
        a.data.foreach_get('value', w)
        return w if w.any() else None

    def _waehle(self, obs, aktiv):
        for o in bpy.context.selected_objects:
            o.select_set(False)
        for o in obs:
            o.select_set(True)
        aktiv.select_set(True)
        bpy.context.view_layer.objects.active = aktiv

    def _abwickeln(self, ob, N, packen):
        """Atlas-Koordinaten: Flächen mit Abwickelrichtung bleiben je Richtung ein starrer Block (auch wenn sie nicht zusammenhängen),
        der Rest wird von Blender zerlegt. Alle Blöcke liegen in echten Metern vor und werden über ihre Hüllen gemeinsam gepackt."""
        me = ob.data
        self._waehle([ob], ob)
        nf = len(me.polygons)
        plan = np.empty(nf, np.int32)
        me.attributes['plan'].data.foreach_get('value', plan)
        frei = plan < 0
        if frei.any():
            bpy.ops.object.mode_set(mode='EDIT')
            bm = bmesh.from_edit_mesh(me)
            bm.faces.ensure_lookup_table()
            for f in bm.faces:  # erst alles abwählen, dann die freien wählen: sonst nimmt eine später abgewählte Nachbarfläche die geteilten Ecken wieder mit
                f.select = False
            for f in bm.faces:
                if frei[f.index]:
                    f.select = True
            bmesh.update_edit_mesh(me)
            bpy.ops.uv.smart_project(angle_limit=R(getattr(self, 'winkel', 66.)), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False)
            bpy.ops.object.mode_set(mode='OBJECT')
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers['atlas'].data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 2).astype(np.float64)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3).astype(np.float64)
        lv = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get('vertex_index', lv)
        fl3 = np.empty(nf, np.float32)
        me.polygons.foreach_get('area', fl3)
        mi = np.empty(nf, np.int32)
        me.polygons.foreach_get('material_index', mi)
        gew = np.array([m['dichte'] for m in sorted(self.mats.values(), key=lambda m: m['i'])])[mi]
        fluv = lambda f: np.abs(np.cross(uv[f * 3 + 1] - uv[f * 3], uv[f * 3 + 2] - uv[f * 3])) / 2  # alles Dreiecke
        bloecke = []  # Flächenlisten
        for i, n in enumerate(self.plaene):
            f = np.nonzero(plan == i)[0]
            if not len(f):
                continue
            h = np.array((0, 0, 1.)) if abs(n[2]) < .9 else np.array((0, 1., 0))
            e1 = np.cross(h, n)
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(n, e1)
            l = (f[:, None] * 3 + np.arange(3)).ravel()
            p = co[lv[l]]
            uv[l, 0], uv[l, 1] = p @ e1, p @ e2
            bloecke.append(f)
        if frei.any():  # Inseln der frei abgewickelten Flächen: zusammen, was sich eine Ecke mit gleicher Koordinate teilt
            ff = np.nonzero(frei)[0]
            l = (ff[:, None] * 3 + np.arange(3)).ravel()
            key = np.stack([lv[l].astype(np.float64), np.round(uv[l, 0], 5), np.round(uv[l, 1], 5)], 1)
            _, kid = np.unique(key, axis=0, return_inverse=True)
            kid = kid.reshape(-1, 3)
            eltern = np.arange(kid.max() + 1)

            def wurzel(a):
                while eltern[a] != a:
                    eltern[a] = eltern[eltern[a]]
                    a = eltern[a]
                return a
            for a, b, c in kid:
                ra, rb, rc = wurzel(a), wurzel(b), wurzel(c)
                eltern[rb] = ra
                eltern[wurzel(rc)] = ra
            wz = np.array([wurzel(a) for a in kid[:, 0]])
            for w in np.unique(wz):
                f = ff[wz == w]
                a3, au = float(fl3[f].sum()), float(fluv(f).sum())
                l = (f[:, None] * 3 + np.arange(3)).ravel()
                if au < 1e-12 or a3 < 1e-9:
                    uv[l] = uv[l].mean(0)
                else:
                    uv[l] *= math.sqrt(a3 / au)
                    # eine fast flach gedrückte Insel würde so riesig: nie länger als das Vierfache ihrer Ausdehnung im Raum
                    p3 = co[lv[l]]
                    lang, raum = float((uv[l].max(0) - uv[l].min(0)).max()), float(np.linalg.norm(p3.max(0) - p3.min(0)))
                    if lang > 4 * raum + .1:
                        mitte = uv[l].mean(0)
                        uv[l] = mitte + (uv[l] - mitte) * ((4 * raum + .1) / lang)
                bloecke.append(f)
        # Hüllen der Blöcke als Stellvertreter packen
        def huelle(p):
            p = np.unique(np.round(p, 3), axis=0)
            if len(p) < 3:
                return None
            p = p[np.lexsort((p[:, 1], p[:, 0]))]
            kreuz = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
            u, o = [], []
            for q in p:
                while len(u) >= 2 and kreuz(u[-2], u[-1], q) <= 0:
                    u.pop()
                u.append(q)
            for q in p[::-1]:
                while len(o) >= 2 and kreuz(o[-2], o[-1], q) <= 0:
                    o.pop()
                o.append(q)
            hl = np.array(u[:-1] + o[:-1])
            return hl if len(hl) >= 3 else None
        bm = bmesh.new()
        luv = bm.loops.layers.uv.new('a')
        huellen = []
        for f in bloecke:
            l = (f[:, None] * 3 + np.arange(3)).ravel()
            g = float((fl3[f] * gew[f]).sum() / max(float(fl3[f].sum()), 1e-9))
            p = uv[l] * g
            uv[l] = p
            hl = huelle(p)
            lo, hi = p.min(0), p.max(0)
            if hl is None or min(hi - lo) < .08:  # entartet (Linie oder Punkt): ein schmales Rechteck
                lo, hi = lo - .04, hi + .04
                hl = np.array([(lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])])
            fa = bm.faces.new([bm.verts.new((q[0], q[1], 0.)) for q in hl])
            for lp, q in zip(fa.loops, hl):
                lp[luv].uv = q
            huellen.append(hl)
        hme = bpy.data.meshes.new('huellen')
        bm.to_mesh(hme)
        bm.free()
        hob = bpy.data.objects.new('huellen', hme)
        self.sc.collection.objects.link(hob)
        self._waehle([hob], hob)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=4 / max(N, 1536 if self.roh else N), shape_method=packen)  # im Rohbau ohne breiten Rand, sonst bleibt bei vielen Inseln nichts übrig
        bpy.ops.object.mode_set(mode='OBJECT')
        huv = np.empty(len(hme.loops) * 2, np.float32)
        hme.uv_layers[0].data.foreach_get('uv', huv)
        huv = huv.reshape(-1, 2).astype(np.float64)
        k = 0
        for f, hl in zip(bloecke, huellen):
            q = huv[hme.polygons[k].loop_start:hme.polygons[k].loop_start + len(hl)]
            k += 1
            pc, qc = hl[:, 0] + 1j * hl[:, 1], q[:, 0] + 1j * q[:, 1]
            b = int(np.argmax(np.abs(pc - pc[0])))
            dreh = (qc[b] - qc[0]) / (pc[b] - pc[0])  # Drehung und Maßstab als komplexe Zahl
            l = (f[:, None] * 3 + np.arange(3)).ravel()
            z = qc[0] + (uv[l, 0] + 1j * uv[l, 1] - pc[0]) * dreh
            uv[l, 0], uv[l, 1] = z.real, z.imag
        bpy.data.objects.remove(hob)
        bpy.data.meshes.remove(hme)
        self._waehle([ob], ob)
        me.uv_layers['atlas'].data.foreach_set('uv', uv.astype(np.float32).ravel())
        uvf = float(fluv(np.arange(nf)).sum())
        fl = float(fl3.sum())
        print('  Atlas %d: %d Blöcke, %.0f m2, %.1f Punkte je Meter, Füllung %.0f %%' % (N, len(bloecke), fl, math.sqrt(uvf / max(fl, 1e-9)) * N, uvf * 100))
        self._doppelt(uv.reshape(-1, 3, 2), mi)

    def _doppelt(self, d, mi, G=1024):
        """Warnt, wenn Flächen im Atlas aufeinander liegen, etwa zwei Hüllen hintereinander mit derselben Nummer aus plan(): dann backt die verdeckte
        in die sichtbare hinein (bei der Chephren-Pyramide standen so Reihen dunkler Striche auf der Verkleidung)"""
        zahl, wer, paare = np.zeros((G, G), np.uint8), np.full((G, G), -1, np.int16), {}
        lo, hi = np.ceil(d.min(1) * G - .5).astype(int).clip(0, G), (np.floor(d.max(1) * G - .5).astype(int) + 1).clip(0, G)
        for i in np.nonzero((hi > lo).all(1))[0]:
            (x0, y0), (x1, y1), (a, b, c) = lo[i], hi[i], d[i] * G - .5
            n = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(n) < 1e-6:
                continue
            X, Y = np.arange(x0, x1)[None, :], np.arange(y0, y1)[:, None]
            v = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / n
            w = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / n
            drin = (v > 1e-3) & (w > 1e-3) & (v + w < .999)
            z, q = zahl[y0:y1, x0:x1], wer[y0:y1, x0:x1]
            for alt in np.unique(q[drin & (z > 0)]):
                k = tuple(sorted((int(alt), int(mi[i]))))
                paare[k] = paare.get(k, 0) + int((drin & (z > 0) & (q == alt)).sum())
            z[drin] = np.minimum(z[drin], 200) + 1
            q[drin] = mi[i]
        voll, mehr = int((zahl > 0).sum()), int((zahl > 1).sum())
        if mehr > .025 * max(voll, 1):  # bis etwa 2 % sind bei gestuften Bauten normal (Trittflächen, die hinter der nächsten Stufe verschwinden)
            namen = {m['i']: n for n, m in self.mats.items()}
            print('  ACHTUNG: %.1f %% des Atlas doppelt belegt, vor allem %s. Der hinteren Fläche eine eigene Nummer aus plan() geben oder sie weglassen' % (
                100 * mehr / voll, ', '.join('%s auf %s' % (namen[b], namen[a]) for (a, b), _ in sorted(paare.items(), key=lambda p: -p[1])[:3])))

    def _backe(self, art, bild, proben, ob, quelle, kaefig, kob=None, **kw):
        sc = self.sc
        sc.cycles.samples = 1 if self.roh else max(2, proben // 4) if self.schnell else proben
        for m in self.mats.values():
            z = m['mat'].node_tree.nodes['BACKZIEL']
            z.image = bild
            m['mat'].node_tree.nodes.active = z
        self._waehle(quelle or [ob], ob)
        t = time.time()
        if quelle and kob:
            bpy.ops.object.bake(type=art, margin=6, margin_type='EXTEND', use_clear=False, target='IMAGE_TEXTURES', use_selected_to_active=True, use_cage=True, cage_object=kob.name, max_ray_distance=kaefig * 1.3 * 2.5, **kw)
        elif quelle:
            bpy.ops.object.bake(type=art, margin=6, margin_type='EXTEND', use_clear=False, target='IMAGE_TEXTURES', use_selected_to_active=True, cage_extrusion=kaefig, max_ray_distance=kaefig * 2.5, **kw)
        else:
            bpy.ops.object.bake(type=art, margin=6, margin_type='EXTEND', use_clear=False, target='IMAGE_TEXTURES', **kw)
        print('  gebacken', art, round(time.time() - t, 1), 's')

    def fertig(self, lat=None, lon=None, nord=0., grund=None, ao=.75, **meta):
        """Backt und schreibt alles. lat, lon: Lage des Ursprungs; nord: Kompassrichtung, in die die y-Achse des Modells zeigt (0 = Norden, 90 = Osten);
        grund: Umriss [[lon, lat], ...], in dem keine erzeugten Häuser stehen sollen (sonst das Rechteck des Modells). meta: weitere Felder fürs Beiblatt
        (name_lokal, wikidata, deck, deckt, sicht, masse ... und fürs Gelände: hoehe = Höhe von z 0 über dem Meer; eben = {ring: [[lon, lat], ...], hoehe: Zahl oder
        eine je Ecke, rand, saum}, auch als Liste mehrerer: dort wird das Gelände auf diese Höhe gebracht; loch = [[lon, lat], ...]: dort wird es ausgeschnitten;
        eigen = [[[lon, lat], ...], ...]: hier bringt das Modell seinen Boden selbst mit, 10 cm über dem Gelände, dort zeichnet die Welt keine Straße). front = Kompassrichtung in Grad, in die die Schauseite blickt (für die Kamera). Bautypen: b, t, h (Nennmaße) und dehnbar/gleich in meta."""
        t0 = time.time()
        assert 0 in self.stufen and 2 in self.stufen, 'Stufe 0 (nah) und 2 (fern) müssen da sein'
        aus, obs, eintraege = self.aus, {}, []
        # Häufige Verwechslung: hoehe ist die Höhe des Bodens über dem Meer (nicht die des Bauwerks), eben eine Fläche mit Umriss (keine Zahl)
        eb = [e for e in (meta['eben'] if isinstance(meta.get('eben'), (list, tuple)) else [meta.get('eben')]) if e is not None]
        if any(not isinstance(e, dict) or len(e.get('ring', ())) < 3 or e.get('hoehe') is None for e in eb):
            print('ACHTUNG: eben braucht dict(ring=[[lon, lat], ...], hoehe=..., rand=..., saum=...) und wird weggelassen:', str(meta.pop('eben'))[:60], flush=True); eb = []
        for i in sorted(self.stufen):
            st = self.stufen[i]
            N = self.atlas[min(i, len(self.atlas) - 1)]
            ob = self._objekt('L%d' % i, st['netze'], st['glatt'] or self.glatt)
            obs[i] = ob
            print('Stufe %d: %d Dreiecke' % (i, len(ob.data.polygons)))
            self._abwickeln(ob, N, st['packen'])
            if os.environ.get('MARK_UV'):  # Bild der Abwicklung zum Nachsehen: jede Ecke ein Punkt, Farbe nach Material
                me = ob.data
                uv = np.empty(len(me.loops) * 2, np.float32)
                me.uv_layers['atlas'].data.foreach_get('uv', uv)
                uv = np.clip(uv.reshape(-1, 2), 0, .999)
                mi = np.empty(len(me.polygons), np.int32)
                me.polygons.foreach_get('material_index', mi)
                bild = np.zeros((512, 512, 3), np.float32)
                bild[(uv[:, 1] * 512).astype(int), (uv[:, 0] * 512).astype(int)] = np.array([(1, 1, 1), (1, .4, .3), (.3, 1, .4), (.4, .5, 1), (1, 1, .3), (1, .3, 1)])[np.repeat(mi, 3) % 6]
                schreibe(os.path.join(aus, '%s_%d_uv.png' % (self.id, i)), bild)
            quelle = st['quelle'] if st['quelle'] is not None else ((self.stufen[0]['quelle'] or [obs[0]]) if i > 0 else None)
            fein = [n for n in st['netze'] if getattr(n, 'fein', None)]
            if quelle and fein and not any(o.get('figuren') for o in quelle):  # Figuren stehen nur in der Stufe, nicht im Urbild: ihr feines Netz kommt von selbst dazu, sonst treffen ihre Strahlen die Wand dahinter
                quelle = list(quelle) + [self._objekt('figurenfein%d' % i, [n.fein() for n in fein], self.glatt)]
            ziel, feste = self._backnetz(ob), self._eins([self._backnetz(o) for o in quelle], quelle) if quelle else None
            for o in self.sc.objects:  # nur das Urbild und diese Stufe dürfen beim Backen Schatten werfen
                o.hide_render = not (o is ziel or (feste and o in feste))
            kob = self._kaefig(ob, st['kaefig'] * 1.3) if quelle and self._norm(ob.data) is not None else self._kaefig_ecken(ziel, ob, st['kaefig']) if quelle and self._eng(ob.data) is not None else None
            if kob:
                print('  Käfig mit eigenen Strahlrichtungen' if self._norm(ob.data) is not None else '  Käfig: Figuren eng')
            neu = lambda n, g: bpy.data.images.new(n, g, g, alpha=True, float_buffer=True)
            b = {}
            for kurz, art, proben, kw in (('c', 'DIFFUSE', 12, {'pass_filter': {'COLOR'}}), ('n', 'NORMAL', 6, {}), ('ao', 'AO', 48, {})) + ((('r', 'ROUGHNESS', 4, {}), ('g', 'EMIT', 2, {})) if self.orm else ()):
                if self.roh and kurz in ('n', 'ao'):
                    b[kurz] = np.ones((N, N, 4), np.float32) * ((.5, .5, 1., 1.) if kurz == 'n' else (1., 1., 1., 1.))
                    continue
                g = N // 2 if kurz == 'ao' and N >= 1024 else N  # Schatten sind weich: halbe Auflösung genügt und backt viermal so schnell
                img = neu(kurz, g)
                img.pixels.foreach_set(np.zeros(g * g * 4, np.float32))
                if kurz in ('n', 'ao', 'r', 'g'):
                    img.colorspace_settings.name = 'Non-Color'
                self._backe(art, img, proben, ziel, feste, st['kaefig'], kob, **kw)
                b[kurz] = pixel(img).copy()
                if g != N:
                    b[kurz] = np.repeat(np.repeat(b[kurz], 2, 0), 2, 1)
                bpy.data.images.remove(img)
            da = (b['c'][:, :, 3] > .01).astype(np.float32)
            schatten = 1 - ao + ao * np.clip(b['ao'][:, :, :1], 0, 1)
            c = saum(nach_srgb(b['c'][:, :, :3] * schatten), da)
            nda = (b['n'][:, :, 3] > .01).astype(np.float32)
            nrm = saum(b['n'][:, :, :3], nda)
            nrm[(nda == 0) & (nrm.sum(2) == 0)] = (.5, .5, 1.)
            nrm[(nrm[:, :, 2] < .5) | (nrm.sum(2) < .4)] = (.5, .5, 1.)  # winzige oder entartete Dreiecke backen eine schwarze oder nach innen zeigende Normale: im Bild schwarze Splitter (Befund Helfer Süd, 28.12.)
            stamm = '%s_%d' % (self.id, i)
            schreibe(os.path.join(aus, stamm + '_c.webp'), c, 88)
            schreibe(os.path.join(aus, stamm + '_c_k.webp'), halb(c), 86)
            schreibe(os.path.join(aus, stamm + '_n.webp'), nrm, 92)
            schreibe(os.path.join(aus, stamm + '_n_k.webp'), halb(nrm), 90)
            dateien = [stamm + '_c.webp', stamm + '_n.webp']
            if self.orm:
                o = np.ones((N, N, 3), np.float32)
                o[:, :, 1] = saum(b['r'][:, :, :1], da)[:, :, 0]
                o[:, :, 2] = np.clip(b['g'][:, :, 0], 0, 1)
                schreibe(os.path.join(aus, stamm + '_orm.webp'), o, 90)
                schreibe(os.path.join(aus, stamm + '_orm_k.webp'), halb(o), 88)
                dateien.append(stamm + '_orm.webp')
            for o in [kob, ziel, *(feste or [])]:  # nur die Kopien, nie das Urbild
                if o and o is not ob and o not in (quelle or []):
                    bpy.data.objects.remove(o)
            teile, grenzen = self._teile(ob)
            schreibe_glb(os.path.join(aus, stamm + '.glb'), teile)
            gr = lambda fs: sum(os.path.getsize(os.path.join(aus, f)) for f in fs)
            eintraege.append({'i': i, 'glb': stamm + '.glb', 'dreiecke': int(sum(len(t['idx']) for t in teile) // 3), 'px': N, 'ecken': int(sum(len(t['pos']) for t in teile)),
                              'bytes': gr([stamm + '.glb'] + dateien), 'bytes_k': gr([stamm + '.glb'] + [f.replace('.webp', '_k.webp') for f in dateien]), 'mats': sorted({t['name'] for t in teile})})
            if i == 0:
                self.grenzen = grenzen
        # Kacheln: einmal je Foto, von allen Modellen im selben Ordner geteilt
        kacheln = {}
        for mn, m in self.mats.items():
            tex = m['kachel']
            if not tex or tex in kacheln or mn not in {n for e in eintraege for n in e['mats']}:
                continue
            e = {'breite': m['breite']}
            for kurz, karte, daten in (('c', 'color', False), ('n', 'normal', True)):
                p = self._tex(tex, karte)
                if not p:
                    continue
                ziel = os.path.join(aus, 'kachel', '%s_%s.webp' % (tex, kurz))
                if not os.path.exists(ziel) or self.schnell:
                    a = lade(p, 1024, daten)[:, :, :3]
                    schreibe(ziel, a, 84)
                    schreibe(ziel.replace('.webp', '_k.webp'), halb(a), 82)
                e[kurz] = 1
            kacheln[tex] = e
        lo, hi = [float(x) for x in self.grenzen[0]], [float(x) for x in self.grenzen[1]]
        benutzt = {n for e in eintraege for n in e['mats']}
        blatt = {'id': self.id, 'name': self.name, 'art': self.art, 'lat': lat, 'lon': lon, 'nord': nord,
                 'masse': {'b': round(hi[0] - lo[0], 2), 't': round(hi[1] - lo[1], 2), 'h': round(hi[2], 2), 'unten': round(-lo[2], 2)},
                 'r': round(float(max(math.hypot(lo[0], lo[1]), math.hypot(hi[0], hi[1]), math.hypot(lo[0], hi[1]), math.hypot(hi[0], lo[1]))), 1),
                 'mitte': [round((lo[0] + hi[0]) / 2, 2), round((lo[1] + hi[1]) / 2, 2)],
                 'stufen': eintraege, 'orm': bool(self.orm),
                 'mats': {n: {k: (m[k] if k != 'mittel' else [round(x, 4) for x in m[k]]) for k in ('kachel', 'breite', 'rau', 'nk', 'mittel', 'einfarbig', 'bild', 'reihen', 'streu', 'steine', 'saum', 'lose', 'gitter', 'glas') if m.get(k) is not None} for n, m in self.mats.items() if n in benutzt},
                 'kacheln': kacheln, 'quellen': list(self.quellen.values()), **meta}
        if meta.get('hoehe') is not None and not eb and abs(meta['hoehe'] - hi[2]) < max(2., hi[2] * .03):
            print('ACHTUNG: hoehe = %.1f ist wohl die Bauhöhe (%.1f m). Gemeint ist die Höhe des Bodens über dem Meer. Weggelassen, das Modell setzt sich aufs Gelände' % (meta['hoehe'], hi[2]), flush=True); del blatt['hoehe']
        if self.art == 'mark':
            if grund is None and lat is not None:  # Rechteck des Modells als Umriss
                kl, kb = 1 / 110950., 1 / (111320. * math.cos(R(lat)))
                c, s = math.cos(R(nord)), math.sin(R(nord))
                grund = [[round(lon + (x * c + y * s) * kb, 7), round(lat + (-x * s + y * c) * kl, 7)] for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))]
            blatt['grund'] = grund
        json.dump(blatt, open(os.path.join(aus, self.id + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        register(aus)
        print('%s fertig in %.0f s: %s' % (self.id, time.time() - t0, ', '.join('Stufe %d %d Dreiecke %d KB (klein %d KB)' % (e['i'], e['dreiecke'], e['bytes'] // 1024, e['bytes_k'] // 1024) for e in eintraege)))

    def _teile(self, ob):
        """Zerlegt ein Objekt nach Material in Teile für die Datei; gleiche Ecken werden zusammengelegt"""
        me = ob.data
        nl = len(me.loops)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        lv = np.empty(nl, np.int32)
        me.loops.foreach_get('vertex_index', lv)
        no = np.empty(nl * 3, np.float32)
        me.corner_normals.foreach_get('vector', no)
        no = no.reshape(-1, 3)
        u0 = np.empty(nl * 2, np.float32)
        me.uv_layers['atlas'].data.foreach_get('uv', u0)
        u1 = np.empty(nl * 2, np.float32)
        me.uv_layers['kachel'].data.foreach_get('uv', u1)
        mi = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get('material_index', mi)
        lm = np.repeat(mi, 3)
        p = co[lv]
        pos = np.stack((p[:, 0], p[:, 2], -p[:, 1]), 1)  # in die Achsen der Welt: x Ost, y oben, z Süd
        nor = np.stack((no[:, 0], no[:, 2], -no[:, 1]), 1)
        alle = np.concatenate((pos, nor, u0.reshape(-1, 2), u1.reshape(-1, 2)), 1)
        teile = []
        for name, m in sorted(self.mats.items(), key=lambda e: e[1]['i']):
            w = lm == m['i']
            if not w.any():
                continue
            roh = np.round(alle[w], 5)
            for ab in range(0, len(roh), 60000):  # in Stücken, damit kurze Nummern für die Ecken reichen
                ein, idx = np.unique(roh[ab:ab + 60000], axis=0, return_inverse=True)
                teile.append({'name': name, 'pos': ein[:, 0:3].astype(np.float32), 'nor': ein[:, 3:6].astype(np.float32), 'uv': ein[:, 6:8].astype(np.float32), 'uv1': ein[:, 8:10].astype(np.float32), 'idx': idx.ravel()})
        return teile, (co.min(0), co.max(0))


def schreibe_glb(pfad, teile):
    """GLB nur mit Geometrie, sparsam gepackt (KHR_mesh_quantization): je Material ein oder mehrere Knoten mit POSITION (16 Bit, Lage und Größe am Knoten),
    NORMAL (8 Bit), TEXCOORD_0 (Atlas, 16 Bit), TEXCOORD_1 (Kachel, 16 Bit, geteilt durch extras.k). UV-Ursprung unten links. Die Texturen hängt die Seite an."""
    daten, sichten, zugriffe, netze, knoten = bytearray(), [], [], [], []

    def lege(a, typ, art, ziel=None, grenzen=False, norm=False, schritt=None):
        while len(daten) % 4:
            daten.append(0)
        roh = a.tobytes()
        v = {'buffer': 0, 'byteOffset': len(daten), 'byteLength': len(roh)}
        if ziel:
            v['target'] = ziel
        if schritt:
            v['byteStride'] = schritt
        sichten.append(v)
        daten.extend(roh)
        z = {'bufferView': len(sichten) - 1, 'componentType': typ, 'count': int(a.shape[0]), 'type': art}
        if norm:
            z['normalized'] = True
        if grenzen:
            z['min'], z['max'] = [int(x) for x in a[:, :3].min(0)], [int(x) for x in a[:, :3].max(0)]
        zugriffe.append(z)
        return len(zugriffe) - 1
    for t in teile:
        n = len(t['pos'])
        lo, hi = t['pos'].min(0), t['pos'].max(0)
        mitte, halb_ = (lo + hi) / 2, np.full(3, max(1e-4, float((hi - lo).max()) / 2))  # überall gleich gestreckt: sonst verdreht die Karte beim Zeichnen die Normalen und das Licht fällt falsch
        pos = np.zeros((n, 4), np.int16)
        pos[:, :3] = np.round((t['pos'] - mitte) / halb_ * 32767)
        nor = np.zeros((n, 4), np.int8)
        nor[:, :3] = np.round(np.clip(t['nor'], -1, 1) * 127)
        uv = np.round(np.clip(t['uv'], 0, 1) * 65535).astype(np.uint16)
        k = float(2 ** math.ceil(math.log2(max(1., float(np.abs(t['uv1']).max()) * 1.001))))
        uv1 = np.round(t['uv1'] / k * 32767).astype(np.int16)
        att = {'POSITION': lege(pos, 5122, 'VEC3', 34962, True, True, 8), 'NORMAL': lege(nor, 5120, 'VEC3', 34962, norm=True, schritt=4),
               'TEXCOORD_0': lege(uv, 5123, 'VEC2', 34962, norm=True), 'TEXCOORD_1': lege(uv1, 5122, 'VEC2', 34962, norm=True)}
        idx = lege(t['idx'].astype(np.uint16 if n < 65536 else np.uint32), 5123 if n < 65536 else 5125, 'SCALAR', 34963)
        netze.append({'name': t['name'], 'primitives': [{'attributes': att, 'indices': idx}]})
        knoten.append({'name': t['name'], 'mesh': len(netze) - 1, 'translation': [float(x) for x in mitte], 'scale': [float(x) for x in halb_], 'extras': {'k': k}})
    while len(daten) % 4:
        daten.append(0)
    js = json.dumps({'asset': {'version': '2.0', 'generator': 'mark.py'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': list(range(len(knoten)))}],
                     'nodes': knoten, 'meshes': netze, 'accessors': zugriffe, 'bufferViews': sichten, 'buffers': [{'byteLength': len(daten)}]}, separators=(',', ':')).encode('utf-8')
    js += b' ' * (-len(js) % 4)
    with open(pfad, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(daten)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A))
        f.write(js)
        f.write(struct.pack('<II', len(daten), 0x004E4942))
        f.write(daten)


def register(ordner):
    """Schreibt index.json neu aus allen Beiblättern im Ordner: was die Welt wissen muss, bevor sie ein Modell lädt"""
    liste = []
    for f in sorted(os.listdir(ordner)):
        if not f.endswith('.json') or f == 'index.json':
            continue
        try:
            b = json.load(open(os.path.join(ordner, f), encoding='utf-8'))
        except Exception:
            continue
        if 'stufen' not in b:
            continue
        e = {'id': b['id'], 'name': b.get('name'), 'r': b['r'], 'h': b['masse']['h'], 'bytes': [s['bytes'] for s in b['stufen']], 'bytes_k': [s['bytes_k'] for s in b['stufen']], 'stufen': [s['i'] for s in b['stufen']], 'dreiecke': [s['dreiecke'] for s in b['stufen']], 'mitte': b.get('mitte')}
        if b.get('art') == 'mark':
            e.update({'lat': b['lat'], 'lon': b['lon'], 'nord': b.get('nord', 0), 'sicht': b.get('sicht') or int(min(15000, max(1200, b['masse']['h'] * 70))), 'grund': b.get('grund')})
            for k in ('deck', 'deckt', 'mulde', 'hoehe', 'eben', 'loch', 'feld', 'weg', 'enge', 'eigen', 'front', 'bahn'):
                if b.get(k) is not None:
                    e[k] = b[k]
        else:
            e.update({k: b[k] for k in ('b', 't', 'h', 'dehnbar', 'gleich', 'enge') if k in b})
        liste.append(e)
        for a in b.get('auch') or []:  # dasselbe Modell noch einmal an anderer Stelle: eigener Eintrag mit id, lat, lon, nord, grund; geladen wird es unter der Kennung wie
            liste.append({**e, **a, 'wie': b['id']})
    json.dump(liste, open(os.path.join(ordner, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Register: %d Einträge in %s' % (len(liste), os.path.join(ordner, 'index.json')))


if __name__ == '__main__':
    a = argumente()
    if len(a) == 2 and a[0] == 'register':
        register(a[1])
