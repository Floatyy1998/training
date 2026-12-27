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
        {u: Mitte entlang der Wand, z: Unterkante, b: Breite, h: Höhe bis zum Bogenansatz, bogen: 'spitz' | 'rund' | 'recht', fuell: Material der
        Füllung (Glas, Tür) oder None = offen, tief: eigene Tiefe, sprosse: Material einer Mittelsprosse mit Querholz, steil: Höhe des Spitzbogens / Breite,
        masswerk: Material für Mittelpfosten, zwei Teilbögen und einen Kreis im Bogenfeld (nur 'spitz'), lamellen: Material schräger Schallbretter,
        gewaende: Material eines vorstehenden Steinrahmens um die Öffnung}.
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
        if not ls:
            self.flaeche([P(0, z0), P(L, z0)] + kopf(0, L), mat, plan=plan)
        unten = z0
        for i, j, l, sp in [(i, j, l, sp) for i, sp in enumerate(spalten) for j, l in enumerate(sp)]:
            ub = unten if j else z0  # Unterkante des Wandstücks um diese Öffnung
            u0, u1, c, w, zb, zs = grenzen[i], grenzen[i + 1], l['u'], l['b'] / 2, l['z'], l['z'] + l['h']
            art, n = l.get('bogen', 'spitz'), fein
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
            else:
                links.append((c, zs))
            um = links + rechts  # von unten links im Uhrzeigersinn bis unten rechts
            ap = links[-1]
            umrisse.append(um)
            if zb > ub + 1e-4:
                self.flaeche([P(u0, ub), P(u1, ub), P(u1, zb), P(u0, zb)], mat, plan=plan)
            if j < len(sp) - 1:  # darüber folgt noch eine Öffnung: waagrechter Schnitt in der Mitte dazwischen
                unten = (ap[1] + sp[j + 1]['z']) / 2
                kl, kr = [P(c, unten), P(u0, unten)], [P(u1, unten), P(c, unten)]
            else:
                kl, kr = kopf(u0, c), kopf(c, u1)
            self.flaeche([P(u0, max(zb, ub))] + [P(u, z) for u, z in links] + ([] if abs(kl[0][2] - ap[1]) < 1e-4 else [kl[0]]) + kl[1:], mat, plan=plan)
            self.flaeche([P(u, z) for u, z in rechts] + [P(u1, max(zb, ub))] + kr[:-1] + ([] if abs(kr[-1][2] - ap[1]) < 1e-4 else [kr[-1]]) + [P(*ap)], mat, plan=plan)
            t = l.get('tief', tiefe)
            lm = laibung or mat
            for (ua, za), (ub, zb2) in zip(um, um[1:] + um[:1]):  # Laibung ringsum, auch die Sohlbank
                if zb <= z0 + 1e-4 and za == zb2 == zb:
                    continue
                self.flaeche([P(ua, za), P(ua, za, t), P(ub, zb2, t), P(ub, zb2)], lm)
            if l.get('fuell'):
                self.flaeche([P(u, z, t) for u, z in reversed(um)], l['fuell'], plan=plan)
            if l.get('sprosse'):
                s, d = l['sprosse'], min(.09, w * .12)
                self.quader(c - d, t - .12, zb, c + d, t + .02, ap[1] - .02, s, ohne='uon')
                self.quader(c - w, t - .10, zs - d, c + w, t + .02, zs + d, s, ohne='ewn')
            halb = lambda z: w if z <= zs or art == 'recht' else max(0., w - r + math.sqrt(max(0., r * r - (z - zs) ** 2))) if art == 'spitz' else math.sqrt(max(0., w * w - (z - zs) ** 2))  # halbe lichte Breite auf Höhe z
            if l.get('masswerk') and art == 'spitz':
                s, d, tm = l['masswerk'], min(.075, w * .1), t - .09

                def band(pts, zu=False):  # schmales Steinband entlang eines Linienzugs (u, z), knapp vor dem Glas
                    for (ua, za), (ub, zb2) in zip(pts, pts[1:] + (pts[:1] if zu else [])):
                        ln = math.hypot(ub - ua, zb2 - za) or 1.
                        nu, nz = -(zb2 - za) / ln * d, (ub - ua) / ln * d
                        q = [P(ua - nu, za - nz, tm), P(ub - nu, zb2 - nz, tm), P(ub + nu, zb2 + nz, tm), P(ua + nu, za + nz, tm)]
                        self.flaeche(q, s)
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
            if l.get('lamellen'):
                z = zb + .12
                while z < ap[1] - .3:
                    hw = halb(z + .09) - .02
                    if hw > .12:
                        self.flaeche([P(c - hw, z, t - .25), P(c + hw, z, t - .25), P(c + hw, z + .17, t - .03), P(c - hw, z + .17, t - .03)], l['lamellen'])
                    z += .27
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
             dreck=(.10, .085, .07), patina=0., nk=1., dichte=1., mehr=None, einfarbig=False):
        """Material aus einem Foto der Sammlung. breite: echte Breite einer Wiederholung in Metern.
        kachel=True (große Flächen): die Seite kachelt das Foto scharf darüber, der Atlas trägt nur Farbton, Alter und Schatten.
        kachel=False (kleine, einmalige Teile): das Foto wird ganz in den Atlas gebacken.
        einfarbig: die Kachel gibt in der Seite nur Helligkeit, die Farbe kommt allein aus dem Atlas (für Fotos mit Moos oder Farbstich).
        hell: auf diese mittlere Helligkeit und farblos stellen, farbe: danach einfärben. mehr(k, farbe) -> farbe: eigener Zusatz (Schichten, Bemalung)."""
        k = self.knoten(name, tex if kachel else None, breite, rau, nk, dichte, einfarbig)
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

    def farbton(self, name, farbe, rau=.7, schmutz=.4, var=.1, streifen=.15, kante=.004, glanz=0., dichte=.6):
        """Schlichte Farbe ohne Foto (Lack, Blech, Stoff), mit etwas Alter. glanz=1 markiert Glas und Wasserflächen (nur mit orm=True wirksam)."""
        k = self.knoten(name, None, 1., rau, 0., dichte)
        c, r, nrm = self._altern(k, k.mix(0., farbe, farbe), rau, schmutz, var, streifen, 0, (.10, .085, .07), kante, 0)
        k.fertig(c, r, nrm, glas=glanz)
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

    def dezimiere(self, ob, dreiecke, name='klein'):
        """Kopie eines Objekts mit etwa so vielen Dreiecken"""
        neu = ob.copy()
        neu.data = ob.data.copy()
        neu.name = name
        bpy.context.scene.collection.objects.link(neu)
        jetzt = sum(len(p.vertices) - 2 for p in neu.data.polygons)
        m = neu.modifiers.new('dez', 'DECIMATE')
        m.ratio = min(1., dreiecke / max(jetzt, 1))
        for o in bpy.context.selected_objects:
            o.select_set(False)
        neu.select_set(True)
        bpy.context.view_layer.objects.active = neu
        bpy.ops.object.modifier_apply(modifier=m.name)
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
        lp, le, ln = bm.faces.layers.int.new('plan'), bm.faces.layers.int.new('eigen'), bm.faces.layers.float_vector.new('norm')
        for n in netze:
            vs = [bm.verts.new(p) for p in n.v]
            for idx, mat, uv, pl, kantig, norm in n.f:
                if len(set(idx)) < 3:
                    continue
                try:
                    f = bm.faces.new([vs[i] for i in idx])
                except ValueError:
                    continue
                f.material_index, f[lp], f.smooth = self.mats[mat]['i'], pl, not kantig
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
        for f in bm.faces:  # Kachel-Koordinaten als Kastenprojektion, wo keine eigenen stehen
            if f[le]:
                continue
            n, b = f.normal, br[f.material_index]
            a = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co
                u = (c.x, c.y) if a == 2 else (c.y, c.z) if a == 0 else (c.x, c.z)
                l[uvk].uv = (u[0] / b, u[1] / b)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for m in sorted(self.mats.values(), key=lambda m: m['i']):
            me.materials.append(m['mat'])
        ob = bpy.data.objects.new(name, me)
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
        k.data.vertices.foreach_set('co', (co.reshape(-1, 3) + r * weite).astype(np.float32).ravel())
        k.data.update()
        k.hide_render = True
        return k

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
        (name_lokal, wikidata, deck, mulde, deckt, sicht, masse ...). Bautypen: b, t, h (Nennmaße) und dehnbar/gleich in meta."""
        t0 = time.time()
        assert 0 in self.stufen and 2 in self.stufen, 'Stufe 0 (nah) und 2 (fern) müssen da sein'
        aus, obs, eintraege = self.aus, {}, []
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
            for o in self.sc.objects:  # nur das Urbild und diese Stufe dürfen beim Backen Schatten werfen
                o.hide_render = not (o is ob or (quelle and o in quelle))
            kob = self._kaefig(ob, st['kaefig'] * 1.3) if quelle and self._norm(ob.data) is not None else None
            if kob:
                print('  Käfig mit eigenen Strahlrichtungen')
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
                self._backe(art, img, proben, ob, quelle, st['kaefig'], kob, **kw)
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
            if kob:
                bpy.data.objects.remove(kob)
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
                 'mats': {n: {k: (m[k] if k != 'mittel' else [round(x, 4) for x in m[k]]) for k in ('kachel', 'breite', 'rau', 'nk', 'mittel', 'einfarbig') if m.get(k) is not None} for n, m in self.mats.items() if n in benutzt},
                 'kacheln': kacheln, 'quellen': list(self.quellen.values()), **meta}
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
        mitte, halb_ = (lo + hi) / 2, np.maximum((hi - lo) / 2, 1e-4)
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
            for k in ('deck', 'deckt', 'mulde'):
                if b.get(k):
                    e[k] = b[k]
        else:
            e.update({k: b[k] for k in ('b', 't', 'h', 'dehnbar', 'gleich') if k in b})
        liste.append(e)
    json.dump(liste, open(os.path.join(ordner, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Register: %d Einträge in %s' % (len(liste), os.path.join(ordner, 'index.json')))


if __name__ == '__main__':
    a = argumente()
    if len(a) == 2 and a[0] == 'register':
        register(a[1])
