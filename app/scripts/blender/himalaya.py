# Bausatz Himalaya: Tibet, Ladakh, Nepal, Bhutan. Fünf Spielarten (je eine JSON) aus vier Backläufen (je ein Bildsatz und ein GLB):
#   berg(): je Spielart ein eigener Lauf, aus denselben Bauteilen
#     himalaya         Tibet und Ladakh (Lhasa, Leh, Dörfer der Hochebene): gekalkte Mauern mit Anzug, schwarze trapezförmige Fensterfassungen,
#                      bunte Balkenkopf-Kränze mit gefälteltem Tuch darüber, Flachdach mit Schieferkrone, Reisig auf der Brüstung, Gebetsfahnen
#     himalaya_bhutan  Bhutan (Paro, Thimphu, Punakha): weiße Stampflehmwände, bemalte Fensterbänder aus Holz mit Kleebogen, weit überstehendes flaches Satteldach
#     himalaya_lodge   Trekkingdörfer (Khumbu, Annapurna, Langtang): Bruchsteinwände, gestrichene Fenster, Blechdächer in Blau und Grün, Brennholz am Haus
#   Lauf "tal" (himalaya_newar.glb)
#     himalaya_newar   Kathmandutal, alte Häuser: roter Ziegel, geschnitzte dunkle Gitterfenster, Ziegeldach auf Streben, Läden mit Holzsäulen und Klappläden
#     himalaya_stadt   Kathmandu, Pokhara heute: Betonrahmen mit Ziegelfüllung, gestrichener Putz, Balkone, Rollläden, Wassertanks
# Welche Spielart wo: siehe Ende der Datei (WO). Alte Häuser nur bei niedriger Wandhöhe.
# Aufruf: blender -b --factory-startup -P himalaya.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# HIMA_NUR=himalaya|himalaya_bhutan|himalaya_lodge|tal: nur ein Lauf. RAMPE_PROBE=1: nur die rohen Teile rendern (2: nur zählen), RAMPE_NUR=name,name/name: nur diese Teile, je / ein Bild.
# RAMPE_REGELN=1: nur die JSONs neu schreiben (Maße und Bilder aus dem letzten Backen in demselben Ordner). RAMPE_SCHNELL=1: halbe Auflösung
import bpy, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb

R = math.radians
a = argumente()
LIB, AUS = a[0], a[1]
PROBE, REGELN, NUR, LAUF = os.environ.get('RAMPE_PROBE'), bool(os.environ.get('RAMPE_REGELN')), os.environ.get('RAMPE_NUR'), os.environ.get('HIMA_NUR', 'himalaya,himalaya_bhutan,himalaya_lodge,tal').split(',')
WERK = os.path.join(os.path.dirname(os.path.abspath(AUS)), 'gemalt')     # selbst gemalte Bilder (Schnitzwerk, Tücher, Schrift): Zwischenstand, wird nicht ausgeliefert
os.makedirs(WERK, exist_ok=True)
STAUB = (.27, .22, .165)                                                  # heller Staub der trockenen Hochtäler
ATT = .8                                                                  # Brüstungshöhe des Flachdachs
ANZUG, HANG, GH = .13, .80, 2.85                                          # jede Wand tritt je Geschoss um ANZUG zurück, der schräge Teil ist HANG hoch; Geschosshöhe
TIB = os.path.join(os.path.dirname(os.path.abspath(AUS)), 'schrift-ab', 'NotoSerifTibetan.ttf')
DEV = os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'NotoSansDevanagari-Regular.woff2')
LAT = os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'Inter.woff2')
# Nur Gattungswörter, keine Marken: Teehaus, Garküche, Laden, Essen (tibetisch); Teeladen, Krämer, Stoffe, Arznei, Imbiss, Gemüse (Nepali; das kurze i steht hier von Hand vor seinem Buchstaben)
WORTE = [('ཇ་ཁང', TIB), ('ཟ་ཁང', TIB), ('LODGE & TEA HOUSE', LAT), ('BAKERY & CAFE', LAT), ('GENERAL SHOP', LAT), ('िचया पसल', DEV), ('िकराना पसल', DEV), ('कपडा पसल', DEV), ('औषिध पसल', DEV), ('खाजा घर', DEV),
         ('ཚོང་ཁང', TIB), ('ཁ་ལག', TIB), ('HANDICRAFTS', LAT), ('RESTAURANT', LAT), ('PHARMACY', LAT), ('TREKKING GEAR', LAT), ('TEA SHOP', LAT), ('तरकारी पसल', DEV)]
WV = 5.                                                                   # Seitenverhältnis eines Schriftfelds


# ---------- Gleiche kleine Stücke teilen sich ihren Platz im Bild ----------
# Fahnen, Balkenköpfe und Töpfe gibt es zu Hunderten. rampe legt jedes Stück einzeln in den Atlas und schiebt dafür eigene Abwicklungen je Stück um 500 Einheiten
# auseinander; bei so vielen Stücken reicht die Rechengenauigkeit dort draußen nicht mehr, dünne Stäbe fallen auf null Breite zusammen und werden dann riesig
# aufgeblasen. Deshalb hier: enge Plätze, je Teil neu gezählt, und deckungsgleiche Stücke eines Teils bleiben beim Packen aufeinander liegen
def _insel_eng(self):
    self._platz = getattr(self, '_platz', 0) + 1
    return self._platz * 20.


def packe_gestapelt(**kw):
    from bpy_extras.mesh_utils import mesh_linked_uv_islands
    bpy.ops.object.mode_set(mode='OBJECT')
    obs = [o for o in bpy.context.selected_objects if o.type == 'MESH']
    stapel, lage, groesse, einzeln, bekannt, geteilt = {}, [], 0., 0, {}, 0
    for nr, o in enumerate(obs):
        me = o.data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = np.round(co.reshape(-1, 3), 3) + 0.
        for insel in mesh_linked_uv_islands(me):
            # Ladenfronten und Türen gibt es in mehreren Sorten mit gleichem Rahmen: dieselben Flächen aus demselben Stoff an derselben Stelle nehmen das Bild des ersten Teils
            ecke = {(p, tuple(co[me.loops[l].vertex_index])): l for p in insel for l in me.polygons[p].loop_indices}
            form = {p: (me.polygons[p].material_index, tuple(sorted(tuple(co[v]) for v in me.polygons[p].vertices))) for p in insel}
            schl = frozenset(form.values()); alt_ = bekannt.get(schl) if len(schl) == len(insel) else None
            if alt_:
                ls = np.array(list(ecke.values())); uv[ls] = np.array([alt_[0][(form[p], c)] for p, c in ecke], np.float32)
                me.uv_layers.active.data.foreach_set('uv', uv.ravel()); einzeln += 1; geteilt += 1
                lage.append((nr, ls, *alt_[1])); continue
            ls = np.concatenate([np.arange(me.polygons[p].loop_start, me.polygons[p].loop_start + me.polygons[p].loop_total) for p in insel])
            lo, hi = uv[ls].min(0), uv[ls].max(0); einzeln += 1
            groesse = max(groesse, float((hi - lo).max()))
            s = ('frei', len(lage)) if lo[0] < 12 else (nr, len(insel), *(round(float(x) / t) for x, t in zip((*(lo + hi) / 2, *(hi - lo)), (.02, .02, .06, .06))))    # gleiche Mitte, gleiche Größe
            lage.append((nr, ls, lo, hi - lo, stapel.setdefault(s, (len(stapel), hi - lo))))
            if len(schl) == len(insel):
                bekannt[schl] = ({(form[p], c): uv[l].copy() for (p, c), l in ecke.items()}, lage[-1][2:])
    n, a_ = math.ceil(math.sqrt(len(stapel))), groesse * 1.05
    je = {}
    for nr, ls, lo, mass, (st, soll) in lage:
        if nr not in je:
            me = obs[nr].data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); je[nr] = uv.reshape(-1, 2)
        # alle eines Stapels genau gleich groß: sonst malt das kleinere Tuch sein Bild mitten in das größere
        je[nr][ls] = (je[nr][ls] - lo) * (soll / np.maximum(mass, 1e-6)) + np.array((st % n * a_, st // n * a_), np.float32)
    for nr, uv in je.items():
        obs[nr].data.uv_layers.active.data.foreach_set('uv', uv.ravel())
    print('Packen: %d Stücke auf %d Plätzen (%d vom Nachbarteil), größtes %.2f' % (einzeln, len(stapel), geteilt, groesse))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    erg = bpy.ops.uv.pack_islands(merge_overlap=True, **kw)
    if os.environ.get('HIMA_PACK'):      # Prüfung: liegen Stücke verschiedener Stapel aufeinander?
        bpy.ops.object.mode_set(mode='OBJECT'); ist, je = [], {}
        for nr, ls, lo, mass, (st, soll) in lage:
            if nr not in je:
                me = obs[nr].data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); je[nr] = uv.reshape(-1, 2)
            q = je[nr][ls]; ist.append((st, nr, q.min(0), q.max(0), lo, mass, len(ls)))
        for i, a in enumerate(ist):
            for b in ist[:i]:
                if a[0] != b[0] and (np.minimum(a[3], b[3]) - np.maximum(a[2], b[2])).min() > .002:
                    print('  LAGE', obs[a[1]].name, obs[b[1]].name, 'Stapel', a[0], b[0], 'vorher', a[4], a[5], b[4], b[5], 'Ecken', a[6], b[6], 'jetzt', a[2], a[3], b[2], b[3])
        sys.stdout.flush(); os._exit(0)
    return erg


class Ersatz:
    """Reicht alles an das Vorbild weiter, nur die genannten Namen nicht"""

    def __init__(self, vorbild, **eigen):
        self.__dict__.update(eigen); self._vorbild = vorbild

    def __getattr__(self, n):
        return getattr(self._vorbild, n)


rampe.Bau._insel = _insel_eng
rampe.bpy = Ersatz(bpy, ops=Ersatz(bpy.ops, uv=Ersatz(bpy.ops.uv, pack_islands=packe_gestapelt)))


def schriftbogen(pfad):
    """Ein Bild mit allen Wörtern untereinander, weiß auf schwarz; die Schilder holen sich ihr Feld daraus.
    Mit dem Schriftzeichner gemalt, nicht als Textkörper: dessen Füllung reißt Löcher, wo sich die Striche eines Zeichens überlappen"""
    import blf, imbuf
    Z = 240; W, n = int(WV * Z), len(WORTE)
    ganz = np.zeros((Z * n, W, 4), np.float32); ganz[:, :, 3] = 1
    for i, (w, f) in enumerate(WORTE):
        nr = blf.load(f); blf.size(nr, 200); b, h = blf.dimensions(nr, w)
        blf.size(nr, 200 * min((W - .3 * Z) / b, .74 * Z / h)); b, h = blf.dimensions(nr, w)
        ib, weg = imbuf.new((W, Z * 2)), os.path.join(WERK, 'zeile.png')
        with blf.bind_imbuf(nr, ib):
            blf.color(nr, 1, 1, 1, 1)
            for dx in ((0, 1, 2, 3, 4) if f == LAT else (0, 1, 2)):    # etwas fetter: Schildermaler nehmen einen breiten Pinsel
                blf.position(nr, (W - b) / 2 + dx, Z * .8, 0); blf.draw_buffer(nr, w)
        imbuf.write(ib, filepath=weg)
        im = bpy.data.images.load(weg, check_existing=False); x = np.empty(W * Z * 2 * 4, np.float32); im.pixels.foreach_get(x); bpy.data.images.remove(im)
        x = x.reshape(Z * 2, W, 4)[:, :, 0]; r = np.where(x.max(1) > .2)[0]
        m = (int(r[0]) + int(r[-1])) // 2; x = x[max(0, m - Z // 2):][:Z]
        ganz[i * Z:i * Z + x.shape[0], :, :3] = x[:, :, None]
    schreibe(pfad, ganz[:, :, :3])


SCHRIFT = os.path.join(WERK, 'schrift.png')
if not REGELN and (PROBE != '2' or not os.path.exists(SCHRIFT)):
    schriftbogen(SCHRIFT)


# ---------- Malen: kleine Bilder für Balkenmalerei, Fenstergitter, Tücher und Holzstöße ----------
class Tafel:
    """Farbbild in Metern, Ursprung links unten; alle Formen mit weicher Kante"""

    def __init__(self, w, h, grund, ppm=300):
        self.w, self.h, self.ppm = w, h, ppm
        W, H = max(8, int(w * ppm)), max(8, int(h * ppm))
        self.a = np.ones((H, W, 3), np.float32) * np.array(grund, np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.X, self.Y = (xx + .5) / ppm, (yy + .5) / ppm

    def auf(self, d, farbe, f=1.):
        """d = Abstand zur Kante in Metern, innen positiv"""
        m = (np.clip(d * self.ppm + .5, 0, 1) * f)[:, :, None]
        self.a += (np.array(farbe, np.float32) - self.a) * m

    def aus(self, x0, y0, x1, y1):
        """Ausschnitt, der in dasselbe Bild malt: kleine Formen rechnen so nur in ihrem Umkreis"""
        t = Tafel.__new__(Tafel); t.w, t.h, t.ppm = self.w, self.h, self.ppm
        ax, ay = self.X[0, 0] if self.X.size else 0, self.Y[0, 0] if self.X.size else 0
        k = lambda v, o, n: int(min(max(math.floor((v - o) * self.ppm), 0), n))
        H, W = self.X.shape
        q = (slice(k(y0, ay, H), k(y1 + 2 / self.ppm, ay, H)), slice(k(x0, ax, W), k(x1 + 2 / self.ppm, ax, W)))
        t.a, t.X, t.Y = self.a[q], self.X[q], self.Y[q]
        return t

    def feld(self, x0, y0, x1, y1, farbe, f=1.):
        t = self.aus(x0 - .01, y0 - .01, x1 + .01, y1 + .01)
        t.auf(np.minimum(np.minimum(t.X - x0, x1 - t.X), np.minimum(t.Y - y0, y1 - t.Y)), farbe, f)

    def rahmen(self, x0, y0, x1, y1, d, farbe):
        for q in ((x0, y0, x1, y0 + d), (x0, y1 - d, x1, y1), (x0, y0, x0 + d, y1), (x1 - d, y0, x1, y1)):
            self.feld(*q, farbe)

    def kreis(self, cx, cy, r, farbe, f=1.):
        t = self.aus(cx - r - .01, cy - r - .01, cx + r + .01, cy + r + .01)
        t.auf(r - np.hypot(t.X - cx, t.Y - cy), farbe, f)

    def strich(self, x0, y0, x1, y1, d, farbe):
        dx, dy = x1 - x0, y1 - y0
        a_ = self.aus(min(x0, x1) - d, min(y0, y1) - d, max(x0, x1) + d, max(y0, y1) + d)
        t = np.clip(((a_.X - x0) * dx + (a_.Y - y0) * dy) / (dx * dx + dy * dy or 1e-9), 0, 1)
        a_.auf(d / 2 - np.hypot(a_.X - x0 - t * dx, a_.Y - y0 - t * dy), farbe)

    def bluete(self, cx, cy, r, aussen, mitte, kern, n=8, saum=(.72, .70, .62)):
        self = self.aus(cx - r - .01, cy - r - .01, cx + r + .01, cy + r + .01)
        dx, dy = self.X - cx, self.Y - cy
        rr, w = np.hypot(dx, dy), np.arctan2(dy, dx)
        form = .78 + .22 * np.abs(np.cos(w * n / 2))
        self.auf(r * form - rr, saum); self.auf(r * .86 * form - rr, aussen); self.auf(r * .56 * form - rr, saum); self.auf(r * .47 * form - rr, mitte); self.auf(r * .2 - rr, kern)

    def lotos(self, x0, y0, x1, y1, n, farben, saum=(.74, .72, .64), kopf=1):
        """Reihe von Lotosblättern: Bögen nebeneinander, jeder hell gesäumt, reihum in den Farben"""
        w, h, ganz = (x1 - x0) / n, y1 - y0, self
        for i in range(n):
            self = ganz.aus(x0 + i * w - .01, y0 - .01, x0 + (i + 1) * w + .01, y1 + .01)
            u = (self.X - x0 - (i + .5) * w) / (w / 2)
            v = ((self.Y - y0) if kopf > 0 else (y1 - self.Y)) / h
            d = np.minimum((1 - np.abs(u) ** 2.6 - v) * h * .7, np.minimum(1 - np.abs(u), v) * w)
            d = np.where((np.abs(u) < 1) & (v >= 0) & (v <= 1), d, -1.)
            self.auf(d - w * .02, saum); self.auf(d - w * .09, farben[i % len(farben)]); self.auf(d - w * .24, tuple(min(1, c * 1.9 + .03) for c in farben[i % len(farben)]))

    def zacken(self, x0, y0, x1, y1, n, f1, f2):
        """Zickzackband"""
        self.feld(x0, y0, x1, y1, f1)
        w, h = (x1 - x0) / n, y1 - y0
        u = np.abs((((self.X - x0) / w) % 1.) - .5) * 2
        d = np.where((self.X > x0) & (self.X < x1) & (self.Y > y0) & (self.Y < y1), (u - (self.Y - y0) / h) * h * .5, -1.)
        self.auf(d, f2)

    def ranke(self, x0, y0, x1, y1, farbe, licht, perioden):
        """Wellenranke mit Blättern"""
        u, h, m = (self.X - x0) / (x1 - x0), y1 - y0, (y0 + y1) / 2
        inn = (self.X > x0) & (self.X < x1) & (self.Y > y0) & (self.Y < y1)
        yw = m + h * .22 * np.sin(u * perioden * 2 * math.pi)
        self.auf(np.where(inn, h * .05 - np.abs(self.Y - yw), -1.), farbe)
        for i in range(int(perioden * 2)):
            cx = x0 + (x1 - x0) * (i + .5) / (perioden * 2)
            s = 1 if i % 2 == 0 else -1
            self.kreis(cx, m - s * h * .12, h * .2, farbe); self.kreis(cx, m - s * h * .12, h * .12, licht); self.kreis(cx, m - s * h * .12, h * .05, farbe)

    def sichere(self, name, daten=False):
        p = os.path.join(WERK, name + '.png')
        schreibe(p, self.a if daten else nach_srgb(self.a))
        return p


ROT, BLAU, GRUEN, GELB, WEISS, SCHW, ORANGE = (.33, .035, .025), (.025, .085, .30), (.03, .20, .10), (.60, .36, .05), (.70, .67, .58), (.02, .018, .02), (.42, .13, .03)


class Satz:
    """Gemeinsames für beide Läufe: Bausatz samt eigenen Stoffen, Bauhilfen, Backen, Spielarten"""

    def __init__(self, name):
        self.K = Bausatz(name, LIB, AUS); self.K._objekt = self.ohne_zipfel(self.K._objekt)
        self.name = name
        self.inseln = {}
        self.nur, self.fotos = None, set()   # Kacheln, die dieser Lauf braucht, und die Fotos darin
        self.tief = set()                    # Teile, deren weit vorstehende Stücke (Balkonplatte, Markise, Bank) in der flachen Fernstufe wegbleiben: dort lägen sie als Brett auf der Wand

    # ---------- Stoffe ----------
    def bild(self, name, feld, pfad, tint=None, rau=.6, schmutz=.45, streifen=.3, dichte=1., achse='x', relief=0., glasbild=None, holz=None):
        """Stoff aus einem selbst gemalten Bild, im Feld (x0, y0, x1, y1) des Teils aufgespannt. achse 'z': das Teil steht quer zur Wand.
        glasbild: Rot = Holz, Grün = Vorhang dahinter, sonst Glas (dann zählt pfad nicht)"""
        K, (x0, y0, x1, y1) = self.K, feld
        if name in K.mats:                   # schon da: mehrere Sorten eines Teils teilen sich den Stoff
            return name
        k = K._neu(name, tint, dichte)

        def hol(p, daten):
            u = k.math('DIVIDE', k.math('SUBTRACT', k.z if achse == 'z' else k.x, x0), x1 - x0)
            v = k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), y1 - y0)
            t = k.n('ShaderNodeTexImage', extension='EXTEND'); t.image = bpy.data.images.load(p, check_existing=True)
            if daten:
                t.image.colorspace_settings.name = 'Non-Color'
            k.setze(t.inputs[0], k.vek(u, v, 0.))
            return t.outputs[0]
        if glasbild:
            m = k.n('ShaderNodeSeparateColor'); k.setze(m.inputs[0], hol(glasbild, True))
            hz = k.farbmal(k.bild(K._tex('Wood051', 'color'), .8), tuple(float(1. / max(x, .02)) for x in K._mittel('Wood051')))
            hz = k.farbmal(hz, holz)
            g = k.mix(k.spanne(k.rauschen(1.1, 2, versatz=2.2), .3, .8), (.018, .022, .026), (.06, .065, .07))
            tuch = k.farbmal((.52, .47, .38), k.vek(*[k.spanne(k.rauschen(11, 2, sx=1, sy=.06, versatz=6.6), .3, .7, .5, 1.)] * 3))
            g = k.mix(k.mal(m.outputs[1], .8), g, tuch)
            c = k.mix(m.outputs[0], g, hz)
            c, r, nrm = K._altern(k, c, k.spanne(m.outputs[0], 0, 1, .07, .65), schmutz, .08, streifen, 0, STAUB, 0, 0, None)
            k.fertig(c, r, k.relief(m.outputs[0], 1., .022, nrm), glas=k.math('SUBTRACT', 1., m.outputs[0]))
            return name
        c = hol(pfad, False)
        h = k.grau(c)
        c, r, nrm = K._altern(k, c, rau, schmutz, .12, streifen, 0, STAUB, .003, 0, None)
        if relief:
            nrm = k.relief(h, 1., relief, nrm)
        k.fertig(c, r, nrm)
        return name

    def schild(self, name, zeile, feld, grund, schrift, achse='x', rau=.55):
        """Schild mit einem Wort aus dem Schriftbogen; feld = Fläche des Schilds, die Schrift sitzt mittig darin"""
        K, (x0, y0, x1, y1) = self.K, feld
        w, h = x1 - x0, y1 - y0
        if w / h > WV:                       # Schriftfeld im echten Seitenverhältnis in die Mitte setzen
            d = (w - h * WV) / 2; x0, x1 = x0 + d, x1 - d
        else:
            d = (h - w / WV) / 2; y0, y1 = y0 + d, y1 - d
        k = K._neu(name, None, 1.)
        u = k.math('DIVIDE', k.math('SUBTRACT', k.x if achse == 'x' else k.z, x0), x1 - x0)
        if achse == 'z':
            s = k.n('ShaderNodeSeparateXYZ'); k.setze(s.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Normal'])
            re = k.math('GREATER_THAN', s.outputs[0], 0.)
            u = k.plus(k.mal(re, k.math('SUBTRACT', 1., u)), k.mal(k.math('SUBTRACT', 1., re), u))
        v = k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), y1 - y0)
        t = k.n('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(SCHRIFT, check_existing=True)
        k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.plus(v, zeile), len(WORTE)), 0.))
        m = k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .03), k.spanne(v, 1., .97)))
        c = k.farbmal(k.mix(m, grund, schrift), k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .74, 1.08)] * 3))
        c, r, nrm = K._altern(k, c, rau, .5, .08, .45, 0, STAUB, .003, 0, None)
        k.fertig(c, r, nrm)
        return name

    PACK = [(.42, .04, .03), (.04, .12, .34), (.52, .32, .03), (.05, .24, .08), (.50, .48, .42), (.44, .13, .02), (.30, .05, .20), (.06, .25, .30)]
    TUCH = [(.40, .03, .05), (.55, .30, .03), (.04, .09, .28), (.30, .05, .16), (.05, .20, .12), (.50, .46, .36), (.45, .14, .03), (.14, .06, .24)]

    def regal(self, name, art, feld, saat=1):
        """Rückwand eines Ladens mit seiner Ware: kram, stoff, messing, arznei, kueche, back, berg (Wanderzeug), gemuese"""
        if name in self.K.mats:
            return name
        w, h, rz = feld[2] - feld[0], feld[3] - feld[1], random.Random(saat)
        t, wahl = Tafel(w, h, (.045, .033, .022), 210), rz.choice
        ab = lambda c, f: tuple(q * f for q in c)
        if art == 'kueche':                  # gestrichene Wand, zwei Bilder, darunter die Borde mit Kannen und Schalen
            t.feld(0, 0, w, h, (.36, .33, .25)); t.feld(0, 0, w, 1.02, (.05, .17, .15)); t.feld(0, 1.02, w, 1.05, ROT)
            for cx in (w * .22, w * .74):
                t.feld(cx - .17, h - .62, cx + .17, h - .16, (.10, .05, .02)); t.feld(cx - .14, h - .59, cx + .14, h - .19, (.40, .12, .03)); t.bluete(cx, h - .39, .11, (.05, .14, .32), GELB, WEISS)
        if art == 'berg':                    # Jacken an zwei Stangen, darüber Rucksäcke
            for y in (h - .50, 1.12):
                x = .02
                while x < w - .20:
                    b_, c = .23 + .05 * rz.random(), wahl(self.PACK); l = .55 + .1 * rz.random()
                    t.feld(x, y - l, x + b_, y, c); t.feld(x - .015, y - l * .86, x + .05, y - .03, ab(c, .62)); t.feld(x + b_ - .05, y - l * .86, x + b_ + .015, y - .03, ab(c, .62)); t.feld(x + b_ / 2 - .006, y - l, x + b_ / 2 + .006, y, ab(c, .25))
                    t.feld(x + .05, y - .16, x + b_ - .05, y - .09, ab(c, 1.5)); t.kreis(x + b_ / 2, y + .01, .045, ab(c, .4)); x += b_ + .015
                t.feld(0, y + .05, w, y + .065, (.35, .35, .36))
            borde = [h - .40]
        else:
            borde = list(np.arange(.66, h - (.72 if art == 'kueche' else .22), .30 if art in ('arznei', 'back') else .37))
        for y in borde:
            t.feld(0, y - .035, w, y, (.19, .12, .06)); t.feld(0, y - .05, w, y - .035, (.01, .008, .006)); x = .03
            while x < w - .07:
                c = wahl(self.PACK)
                if art == 'stoff':           # Stapel gefalteter Tücher
                    b_ = .25 + .06 * rz.random(); yy = y
                    for _ in range(rz.randint(5, 8)):
                        d, c = .030 + .012 * rz.random(), wahl(self.TUCH); t.feld(x, yy, x + b_ + .01 * rz.random(), yy + d, c); t.feld(x, yy, x + b_, yy + .006, ab(c, .25)); t.feld(x + .02, yy + d * .45, x + b_ - .02, yy + d * .62, ab(c, 1.7)); yy += d
                elif art == 'messing':       # Kannen, Schalen, dazwischen Holzmasken
                    r_ = .055 + .04 * rz.random(); b_, cx = 2 * r_, x + r_
                    if rz.random() < .28:
                        c = wahl([(.40, .04, .03), (.04, .13, .30), (.45, .28, .04)]); t.kreis(cx, y + r_ * 1.1, r_ * 1.05, ab(c, .4)); t.kreis(cx, y + r_ * 1.1, r_ * .92, c); t.kreis(cx - r_ * .35, y + r_ * 1.35, r_ * .2, WEISS); t.kreis(cx + r_ * .35, y + r_ * 1.35, r_ * .2, WEISS); t.kreis(cx - r_ * .35, y + r_ * 1.35, r_ * .09, SCHW); t.kreis(cx + r_ * .35, y + r_ * 1.35, r_ * .09, SCHW); t.feld(cx - r_ * .4, y + r_ * .55, cx + r_ * .4, y + r_ * .75, WEISS)
                    else:
                        t.kreis(cx, y + r_ * .9, r_, (.13, .07, .02)); t.kreis(cx - .05 * r_, y + r_ * .95, r_ * .88, (.38, .23, .06)); t.kreis(cx - .3 * r_, y + r_ * 1.2, r_ * .3, (.70, .52, .22)); t.feld(cx - r_ * .45, y + r_ * 1.7, cx + r_ * .45, y + r_ * 2.0, (.44, .28, .08)); t.feld(cx - r_ * .7, y + r_ * 2.0, cx + r_ * .7, y + r_ * 2.15, (.60, .42, .15))
                elif art == 'arznei':        # viele kleine helle Schachteln
                    b_, yy = .06 + .05 * rz.random(), y
                    for _ in range(rz.randint(2, 3)):
                        hh = .05 + .02 * rz.random(); t.feld(x, yy, x + b_ - .004, yy + hh, (.52, .52, .50)); t.feld(x, yy + hh * .25, x + b_ - .004, yy + hh * .6, ab(c, .9)); t.feld(x, yy, x + b_, yy + .004, (.05, .05, .05)); yy += hh
                elif art == 'kueche':
                    b_ = .11
                    if rz.random() < .5:     # Thermoskanne
                        t.feld(x + .01, y, x + .09, y + .20, c); t.feld(x + .02, y + .02, x + .04, y + .18, ab(c, 1.8)); t.feld(x + .025, y + .20, x + .075, y + .25, (.45, .45, .44))
                    else:                    # Schalen, ineinander gestellt
                        for q in range(4):
                            t.feld(x + .005, y + q * .032, x + .10, y + q * .032 + .024, (.55, .54, .50)); t.feld(x + .005, y + q * .032 + .015, x + .10, y + q * .032 + .020, BLAU)
                elif art == 'back':          # Laibe, Kuchen, Gläser
                    b_ = .15 + .07 * rz.random(); q = rz.random()
                    if q < .6:
                        c = wahl([(.32, .15, .05), (.42, .22, .07), (.25, .11, .035)]); r_ = .05; t.kreis(x + r_, y + r_, r_, c); t.kreis(x + b_ - r_, y + r_, r_, c); t.feld(x + r_, y, x + b_ - r_, y + 2 * r_, c)
                        for j in range(3):
                            t.strich(x + .05 + j * .045, y + .05, x + .075 + j * .045, y + .095, .012, (.60, .42, .20))
                    elif q < .85:
                        t.feld(x, y + .01, x + b_, y + .10, (.17, .07, .03)); t.feld(x, y + .045, x + b_, y + .06, (.60, .55, .45)); t.feld(x, y + .09, x + b_, y + .115, (.62, .56, .48))
                    else:
                        t.feld(x, y, x + .10, y + .15, (.30, .24, .12)); t.feld(x, y + .15, x + .10, y + .18, c); b_ = .11
                elif art == 'gemuese':       # Körbe mit Früchten
                    b_, c = .27, wahl([(.42, .05, .02), (.48, .20, .02), (.10, .22, .03), (.24, .05, .12), (.30, .20, .09), (.50, .36, .04)])
                    for _ in range(26):
                        t.kreis(x + .03 + .21 * rz.random(), y + .07 + .10 * rz.random(), .027, ab(c, .4 + .8 * rz.random()))
                    t.feld(x, y, x + .265, y + .075, (.24, .16, .07)); t.feld(x, y + .03, x + .265, y + .04, (.08, .05, .02))
                elif art == 'berg':
                    b_ = .26; t.feld(x, y, x + .23, y + .30, c); t.feld(x + .03, y + .03, x + .20, y + .15, ab(c, .55)); t.feld(x, y + .27, x + .23, y + .36, ab(c, 1.4)); t.feld(x + .05, y, x + .065, y + .32, SCHW); t.feld(x + .165, y, x + .18, y + .32, SCHW)
                else:                        # Krämer: Packungen, Dosen, Flaschen
                    q, hh = rz.random(), .15 + .11 * rz.random()
                    if q < .55:
                        b_ = .08 + .06 * rz.random(); t.feld(x, y, x + b_ - .006, y + hh, c); t.feld(x + .008, y + hh * .5, x + b_ - .014, y + hh * .8, ab(wahl(self.PACK), 1.1)); t.feld(x + .015, y + hh * .15, x + b_ - .02, y + hh * .22, WEISS)
                    elif q < .8:
                        b_ = .075; t.feld(x, y, x + .062, y + .17, ab(c, .8)); t.feld(x + .02, y + .17, x + .042, y + .24, ab(c, .8)); t.feld(x, y + .05, x + .062, y + .12, (.50, .48, .40)); t.feld(x + .008, y + .01, x + .016, y + .16, ab(c, 1.8))
                    else:
                        b_ = .10; t.feld(x, y, x + .09, y + .12, c); t.feld(x, y + .11, x + .09, y + .125, (.45, .45, .44)); t.feld(x, y + .04, x + .09, y + .08, WEISS)
                x += b_ + .012 * rz.random()
        t.a *= .62 + .30 * np.clip(1.2 - np.abs(t.Y / h - .55), 0, 1)[:, :, None]     # unter der Decke und am Boden dunkler
        return self.bild(name, feld, t.sichere(name), rau=.7, schmutz=.12, streifen=0, dichte=.62)

    def auslage(self, name, art, feld, tief=.64, saat=1):
        """Ware auf dem leicht geneigten Ladentisch, von oben gesehen"""
        if name in self.K.mats:
            return name
        w, rz = feld[2] - feld[0], random.Random(saat); n = max(2, round(w / .32)); s = w / n
        t, ab = Tafel(w, tief, (.15, .10, .055), 230), lambda c, f: tuple(q * f for q in c)
        FR = [(.46, .05, .02), (.52, .22, .02), (.12, .26, .04), (.26, .05, .13), (.32, .21, .10), (.55, .40, .05)]
        for i in range(n):
            for j in range(2):
                x, y, d = i * s + .012, j * tief / 2 + .012, tief / 2 - .024; b_ = s - .024
                if art in ('kram', 'gemuese'):
                    c = FR[(i * 2 + j * 3) % 6]; t.feld(x, y, x + b_, y + d, ab(c, .25))
                    for _ in range(46):
                        r_ = .018 + .008 * rz.random(); a_, q = x + r_ + (b_ - 2 * r_) * rz.random(), y + r_ + (d - 2 * r_) * rz.random(); f_ = .55 + .6 * rz.random(); t.kreis(a_, q, r_, ab(c, f_ * .45)); t.kreis(a_, q + .003, r_ * .85, ab(c, f_)); t.kreis(a_ - r_ * .3, q + r_ * .35, r_ * .25, ab(c, 1.8))
                elif art in ('stoff', 'berg'):
                    c = self.TUCH[(i * 3 + j) % 8]; t.feld(x, y, x + b_, y + d, c); t.feld(x, y, x + b_, y + .02, ab(c, .3)); t.feld(x, y + d * .30, x + b_, y + d * .36, ab(c, 1.9)); t.zacken(x, y + d * .42, x + b_, y + d * .56, 7, ab(c, .5), GELB); t.feld(x, y + d * .62, x + b_, y + d * .66, ab(c, 1.9))
                elif art == 'messing':
                    t.feld(x, y, x + b_, y + d, (.20, .02, .03))
                    if (i + j) % 2:
                        for q in range(5):   # Ketten aus Türkis und Koralle
                            for u in range(11):
                                t.kreis(x + .03 + q * (b_ - .06) / 4, y + .02 + u * (d - .04) / 10, .0115, [(.03, .32, .30), (.50, .07, .03), (.62, .42, .14)][q % 3])
                    else:
                        for q in range(4):
                            cx, cy = x + b_ * (.27 + .46 * (q % 2)), y + d * (.27 + .46 * (q // 2)); t.kreis(cx, cy, .055, (.16, .09, .02)); t.kreis(cx, cy, .050, (.55, .36, .10)); t.kreis(cx, cy, .034, (.20, .11, .03)); t.kreis(cx - .015, cy + .014, .010, (.80, .62, .30))
                elif art == 'back':
                    t.feld(x, y, x + b_, y + d, (.40, .38, .33))
                    for q in range(6):
                        cx, cy = x + b_ * (.2 + .3 * (q % 3)), y + d * (.28 + .44 * (q // 3)); c = [(.36, .17, .05), (.46, .26, .09), (.20, .08, .03)][(i + j) % 3]; t.kreis(cx, cy, .044, ab(c, .5)); t.kreis(cx, cy, .040, c); t.kreis(cx - .01, cy + .012, .016, ab(c, 1.6))
                elif art == 'kueche':
                    t.feld(x, y, x + b_, y + d, (.33, .06, .05) if (i + j) % 2 else (.36, .33, .26))
                    for q in range(2):
                        cx, cy = x + b_ * (.3 + .4 * q), y + d * (.35 + .3 * q); t.kreis(cx, cy, .062, (.55, .54, .50)); t.kreis(cx, cy, .055, BLAU); t.kreis(cx, cy, .050, (.60, .59, .55)); t.kreis(cx, cy, .034, (.34, .20, .10))
                else:
                    c = self.PACK[(i * 3 + j * 2) % 8]
                    for q in range(6):
                        a_, u = x + (q % 3) * b_ / 3, y + (q // 3) * d / 2; t.feld(a_ + .004, u + .004, a_ + b_ / 3 - .004, u + d / 2 - .004, (.55, .55, .52)); t.feld(a_ + .004, u + d * .15, a_ + b_ / 3 - .004, u + d * .28, c)
        return self.bild(name, feld, t.sichere(name), rau=.7, schmutz=.12, streifen=0, dichte=.75)

    def sack(self, b, x, z, h, inhalt, y0=0.):
        """offener Jutesack mit Reis oder Linsen"""
        b.dreh([(.15, 0), (.20, h * .22), (.205, h * .55), (.165, h * .88), (.195, h), (.165, h * .97)], x, z, 7, 'jute', y0=y0); b.dreh([(.17, h * .93), (.0, h * 1.02)], x, z, 7, inhalt, y0=y0)

    def stoffe(self, d):
        for n, f in d.items():
            k = self.K._neu(n, None, .6)    # Stoff mit Falten und einer Webkante
            falte = k.spanne(k.rauschen(13, 2, sx=1, sy=.10, sz=.2, versatz=len(n)), .32, .68, .52, 1.08)
            k.fertig(k.farbmal(k.mix(k.spanne(k.rauschen(4, 3), .35, .7, 0, .22), f, (.40, .36, .30)), k.vek(falte, falte, falte)), .9, None)

    # ---------- Bauhilfen ----------
    def insel(self, b, schluessel):
        """Ein Platz im Bild, den sich gleiche kleine Flächen eines Teils teilen (Balkenköpfe, Fahnen): sonst fräßen sie den Atlas"""
        return self.inseln.setdefault((b.name, schluessel), b._insel())

    def kopf(self, b, x, y, h, z0, z1, mat, w=None):
        """Balkenkopf: vorn, unten und die beiden Seiten; alle Köpfe einer Farbe teilen sich ein Bildstück"""
        w, t = w or h, z1 - z0
        o, xa, xb = self.insel(b, ('kopf', mat, round(h, 3), round(t, 3))), x - (w or h) / 2, x + (w or h) / 2
        b.viereck((xa, y, z1), (xb, y, z1), (xb, y + h, z1), (xa, y + h, z1), mat, [(o, 0), (o + w, 0), (o + w, h), (o, h)])
        b.viereck((xa, y, z0), (xb, y, z0), (xb, y, z1), (xa, y, z1), mat, [(o, -t), (o + w, -t), (o + w, 0), (o, 0)])
        b.viereck((xb, y, z1), (xb, y, z0), (xb, y + h, z0), (xb, y + h, z1), mat, [(o + w, 0), (o + w + t, 0), (o + w + t, h), (o + w, h)])
        b.viereck((xa, y, z0), (xa, y, z1), (xa, y + h, z1), (xa, y + h, z0), mat, [(o - t, 0), (o, 0), (o, h), (o - t, h)])

    def kranz(self, b, x0, x1, y, z, lagen, ab=.23, ueber=.6, hinten='rot', lauf=False):
        """Gestufter Kranz über Fenstern und unter der Traufe. lagen: ('brett', Höhe, Vorsprung, Stoff) oder ('kopf', Höhe, Vorsprung, [Stoffe]).
        Jede Lage springt weiter vor als die darunter; ueber: so stark wächst der Kranz dabei nach links und rechts. Gibt (y, z) oben zurück"""
        for nr, (art, h, vor, mat) in enumerate(lagen):
            u = 0 if lauf else (z + vor) * ueber
            if art == 'brett':
                oben = nr == len(lagen) - 1    # nur die sichtbaren Streifen: Unterseite vor der Lage darunter, Oberseite nur ganz oben
                b.quader(x0 - u, y, max(0, z - .03), x1 + u, y + h, z + vor, mat, ohne='hlr' if oben else 'hlro')
                if oben:
                    b.viereck((x0 - u, y + h, max(0, z - .03)), (x1 + u, y + h, max(0, z - .03)), (x1 + u, y + h, 0), (x0 - u, y + h, 0), mat)
                xs, zs, ms = u, z + vor, mat
            else:
                u0 = 0 if lauf else z * ueber
                xs, zs, ms = u0, z, hinten
                b.viereck((x0 - u0, y, z), (x1 + u0, y, z), (x1 + u0, y + h, z), (x0 - u0, y + h, z), hinten)
                w = x1 - x0 + 2 * u0
                n = max(2, round(w / ab))
                for i in range(n):
                    self.kopf(b, x0 - u0 + w * (i + .5) / n, y, h, z, z + vor, mat[(i + nr) % len(mat)], w=min(h, w / n * .62))
            if not lauf:                       # Wangen jeder Lage bis an die Wand: von der Seite sieht man sonst hinein
                b.viereck((x1 + xs, y, zs), (x1 + xs, y, 0), (x1 + xs, y + h, 0), (x1 + xs, y + h, zs), ms); b.viereck((x0 - xs, y, 0), (x0 - xs, y, zs), (x0 - xs, y + h, zs), (x0 - xs, y + h, 0), ms)
            z += vor; y += h
        return y, z

    def stange(self, b, p, q, d, mat, n=3, gleich=False):
        """Dünner Stab zwischen zwei beliebigen Punkten"""
        p, q = np.array(p, float), np.array(q, float)
        l = float(np.linalg.norm(q - p)); ax = (q - p) / l
        h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
        ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
        o, w = self.insel(b, ('stab', mat, round(l, 2), d, n)) if gleich else b._insel(), d * math.sin(math.pi / n)
        for i in range(n):
            j = (i + 1) % n
            b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, l), (o + i * w, l)])

    def tuch(self, b, p, mat, insel=None):
        """Hängendes Tuch aus vier Punkten (links unten, rechts unten, rechts oben, links oben), von beiden Seiten zu sehen"""
        P = [np.array(q, float) for q in p]
        nr = np.cross(P[1] - P[0], P[3] - P[0]); nr /= np.linalg.norm(nr) or 1
        w, h = np.linalg.norm(P[2] - P[3]), np.linalg.norm(P[3] - P[0])
        if insel is not None:    # geteiltes Bildstück: gleiches Nennmaß für alle
            w, h = max(.05, round(w * 10) / 10), max(.05, round(h * 10) / 10)
        o = b._insel() if insel is None else insel
        uv = [(o, 0), (o + w, 0), (o + w, h), (o, h)]
        b.viereck(*[tuple(q) for q in P], mat, uv)
        b.viereck(*[tuple(P[i] - nr * .005) for i in (1, 0, 3, 2)], mat, [uv[i] for i in (1, 0, 3, 2)])

    FAHNEN = ('f_blau', 'f_weiss', 'f_rot', 'f_gruen', 'f_gelb')   # die fünf Farben in ihrer festen Reihenfolge: Himmel, Wind, Feuer, Wasser, Erde

    def kette(self, b, p, q, hang, n, w=.24, h=.27, start=0, wind=.10):
        """Leine mit Gebetsfahnen: Seil als Bogen von p nach q, daran n Tücher"""
        p, q = np.array(p, float), np.array(q, float)
        pt = lambda t: p + (q - p) * t - np.array((0, hang * 4 * t * (1 - t), 0))
        quer = np.cross((q - p) / np.linalg.norm(q - p), (0, 1, 0)); L = np.linalg.norm(q - p)
        for i in range(4):
            self.stange(b, pt(i / 4), pt((i + 1) / 4), .012, 'seil')
        for i in range(n):
            t0, t1 = (i + .5) / n - w / L / 2, (i + .5) / n + w / L / 2
            A, B = pt(t0), pt(t1)
            f = self.FAHNEN[(i + start) % 5]
            s = quer * wind * math.sin(i * 1.7 + start) + (q - p) / L * .05 * math.sin(i * 2.3)
            dn = np.array((0, -h * (1 + .12 * math.sin(i * 3.1)), 0))
            self.tuch(b, (A + dn + s, B + dn + s * .7, B, A), f, self.insel(b, f))

    def mast(self, b, x, y, z, hoch, breit, farbe, dreh=.5, d=.05):
        """Fahnenmast mit langem schmalem Tuch an der Stange (Darchor)"""
        self.stange(b, (x, y, z), (x, y + hoch, z), d, 'holz_d', n=4)
        c, s, hu, n = math.cos(dreh), math.sin(dreh), hoch * .72, 5
        o = b._insel()
        for i in range(n):
            ya, yb = y + hoch * .96 - hu * i / n, y + hoch * .96 - hu * (i + 1) / n
            wa, wb = .05 * math.sin(i * 1.4), .05 * math.sin((i + 1) * 1.4)
            P = [(x + c * .03, yb, z + s * .03), (x + c * breit - s * wb, yb - .03, z + s * breit + c * wb), (x + c * breit - s * wa, ya - .03, z + s * breit + c * wa), (x + c * .03, ya, z + s * .03)]
            uv = [(o, hu * (n - i - 1) / n), (o + breit, hu * (n - i - 1) / n), (o + breit, hu * (n - i) / n), (o, hu * (n - i) / n)]
            b.viereck(*P, farbe, uv)
            b.viereck(*[(P[k][0] + s * .006, P[k][1], P[k][2] - c * .006) for k in (1, 0, 3, 2)], farbe, [uv[k] for k in (1, 0, 3, 2)])

    def trapez(self, b, W, H, oben, unten, tief, mat, z=.012):
        """Schwarze Fassung um eine Öffnung: oben schmal, unten breit, läuft `tief` unter die Öffnung"""
        xo, xu = W / 2 + oben, W / 2 + unten
        k = lambda y: xu + (xo - xu) * (y + tief) / (H + tief)
        o = b._insel()
        def q(p):
            b.flaeche([(x, y, z) for x, y in p], mat, [(o + x, y) for x, y in p])
        q([(-k(0), 0), (-W / 2, 0), (-W / 2, H), (-xo, H)]); q([(W / 2, 0), (k(0), 0), (xo, H), (W / 2, H)])
        if tief > .02:
            q([(-xu, -tief), (xu, -tief), (k(0), 0), (-k(0), 0)])

    def blumen(self, b, xs, y, z, topf='ton'):
        """Blumentöpfe auf der Fensterbank: gebogene Blätter in zwei Lagen, davor kleine Blüten von Geranien und Tagetes"""
        def blatt(p, mat, uv):
            P = [np.array(q, float) for q in p]; nr = np.cross(P[1] - P[0], P[3] - P[0]); nr /= np.linalg.norm(nr) or 1
            if nr[1] < 0:
                P, uv, nr = P[::-1], uv[::-1], -nr
            b.viereck(*[tuple(q) for q in P], mat, uv); b.viereck(*[tuple(q - nr * .002) for q in P[::-1]], mat, uv[::-1])
        for i, x in enumerate(xs):
            s, rz = .85 + .3 * ((i * .37 + x * 3.1) % 1), random.Random(int(x * 100) + 7 * i)
            b.dreh([(.05 * s, 0), (.07 * s, .12 * s), (.0, .12 * s)], x, z, 5, topf, y0=y)
            for k in range(10):
                unten = k < 6; w = 2 * math.pi * (k + .5 * rz.random()) / (6 if unten else 4); dx, dz = math.cos(w), math.sin(w)
                l = s * (.17 if unten else .15) * (.85 + .3 * rz.random()) * (.62 if dz < -.3 else 1); ho = (.30 if unten else 1.12) + .35 * (rz.random() - .5); br, y0 = l * .36, y + s * (.125 if unten else .155)
                Q = lambda t, q, h: (x + dx * l * t * math.cos(ho) - dz * q, y0 + l * t * math.sin(ho) + h, z + dz * l * t * math.cos(ho) + dx * q)
                o = self.insel(b, ('blatt', k % 3)); blatt([Q(.02, 0, 0), Q(.62, br, .012), Q(1.05, 0, -.035 * s), Q(.62, -br, .012)], 'blatt', [(o + .06, 0), (o + .12, .10), (o + .06, .17), (o, .10)])
            for k in range(5 if i % 3 != 1 else 2):
                w, q, r = (k - 2) * .62 + .5 * (rz.random() - .5), s * (.05 + .07 * rz.random()), s * (.026 + .012 * rz.random()); c = np.array((x + math.sin(w) * q, y + s * (.25 + .10 * rz.random()), z + math.cos(w) * q))
                n = np.array((math.sin(w) * .6, .5, .8)); n /= np.linalg.norm(n); u = np.cross((0, 1, 0), n); u /= np.linalg.norm(u); v = np.cross(n, u); o = self.insel(b, ('bluete', k % 2))
                ecken = [(math.cos(2 * math.pi * j / 5), math.sin(2 * math.pi * j / 5)) for j in range(5)]; b.flaeche([tuple(c + r * (e[0] * u + e[1] * v)) for e in ecken], 'bluete', [(o + .04 + .036 * e[0], .04 + .036 * e[1]) for e in ecken])

    def pflanzen(self):
        """Stoffe der Topfpflanzen: Laub und Blüten"""
        k = self.K._neu('blatt', None, .8); f, g = k.rauschen(60, 2, .6, versatz=1.3), k.rauschen(14, 3, versatz=5.)
        k.fertig(k.mix(k.spanne(g, .3, .7), (.016, .050, .010), (.075, .155, .030)), .75, k.relief(f, .6, .01))
        k = self.K._neu('bluete', None, .9); f = k.rauschen(90, 2, .6, versatz=3.)
        k.fertig(k.farbmal(k.mix(k.spanne(k.rauschen(9, 1, versatz=9.), .45, .55), (.60, .035, .025), (.74, .27, .02)), k.mix(k.spanne(f, .35, .65), (.55, .55, .55), (1., 1., 1.))), .85, k.relief(f, 1., .02))

    # ---------- Kachelbare Flächen ----------
    def kachel(self, schluessel, tex, breite, hell=None, grau=0., farbe=None, orm=False, doppelt=False, eben=0., kontrast=1., relief=1., n=1024):
        """Kachelbare Fläche unter eigenem Namen. kontrast, relief: unter 1 ruhiger als das Foto. grau: Anteil, um den das Foto entfärbt wird; doppelt: Foto im Format 2:1 zweimal übereinander;
        eben: große helle und dunkle Flecken ausgleichen (0 bis 1), damit sich auf langen Wänden kein einzelner Stein wiederholt"""
        K = self.K
        if schluessel not in self.nur:
            return
        self.fotos.add(tex)

        def hole(karte, daten):
            p = K._tex(tex, karte)
            if not p:
                return None
            x = lade(p, n, daten)[:, :, :3]
            if doppelt:
                x = x.reshape(n // 2, 2, n, 3).mean(1); x = np.concatenate([x, np.roll(x, n // 2, 1)], 0)
            return x
        lin = von_srgb(hole('color', False)).astype(np.float32)
        g = lin @ np.array([.2126, .7152, .0722], np.float32)
        if eben:
            fx = np.fft.fftfreq(n)[None, :]; fy = np.fft.fftfreq(n)[:, None]
            glatt = np.real(np.fft.ifft2(np.fft.fft2(g) * np.exp(-2 * (math.pi * n * .035) ** 2 * (fx * fx + fy * fy)))).astype(np.float32)
            lin = lin * ((g.mean() / np.maximum(glatt, .01)) ** eben)[:, :, None]
            g = lin @ np.array([.2126, .7152, .0722], np.float32)
        if kontrast != 1:
            lin = lin * ((np.maximum(g, .01) / g.mean()) ** (kontrast - 1))[:, :, None]; g = lin @ np.array([.2126, .7152, .0722], np.float32)
        if grau:
            lin = lin * (1 - grau) + g[:, :, None] * grau
        if hell:
            lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell if not farbe and not grau else lin / max(float(g.mean()), .02) * hell
        if farbe:
            lin = lin * np.array(farbe, np.float32)
        nm = hole('normal', True)
        if relief != 1:
            nm = nm * 2 - 1; nm[:, :, :2] *= relief; nm = nm / np.linalg.norm(nm, axis=2, keepdims=True) * .5 + .5
        o = None
        if orm:
            o = np.ones((n, n, 3), np.float32); o[:, :, 2] = 0
            for i, karte in enumerate(('ao', 'rough')):
                x = hole(karte, True)
                if x is not None:
                    o[:, :, i] = x[:, :, 0]
        self.lege(schluessel, nach_srgb(np.clip(lin, 0, 1)), breite, nm, o)

    def lege(self, schluessel, c, breite, nm=None, o=None):
        d = self.name + '_k_' + schluessel
        schreibe(os.path.join(AUS, d + '_c.webp'), c, 88); schreibe(os.path.join(AUS, d + '_c_k.webp'), halb(c), 86)
        e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
        if nm is not None:
            schreibe(os.path.join(AUS, d + '_n.webp'), nm, 92); e['n'] = d + '_n.webp'
        if o is not None:
            schreibe(os.path.join(AUS, d + '_orm.webp'), o, 90); e['orm'] = d + '_orm.webp'
        self.K.kacheln[schluessel] = e

    def wellblech(self, schluessel, breite=2.4, n=1024):
        """Wellblech für Dächer, farblos (die Farbe gibt das Haus): Wellen alle 8 cm, Tafelstöße, Nagelreihen mit Rostfahnen, darunter das Foto einer verzinkten Tafel als Alter"""
        if schluessel not in self.nur:
            return
        self.fotos |= {'CorrugatedSteel005', 'worn_corrugated_iron'}
        foto = lade(self.K._tex('CorrugatedSteel005', 'color'), n)[:, :, :3]
        g = von_srgb(foto).mean(2); g = g / g.mean()
        w2 = lade(self.K._tex('worn_corrugated_iron', 'color'), n)[:, :, :3]; g2 = von_srgb(w2).mean(2); g2 = g2 / g2.mean()
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); X, Y = (xx + .5) / n * breite, (yy + .5) / n * breite
        ph = 2 * math.pi * X / .08
        rz = np.random.RandomState(4)
        spalt = np.repeat(rz.rand(128), 8)[None, :] * .5 + np.repeat(rz.rand(512), 2)[None, :] * .5      # senkrechte Schlieren, je Bahn anders
        c = .60 * (.80 + .20 * np.cos(ph)) * (1 + (g - 1) * 1.1) * (1 + (np.clip(g2, .5, 1.5) - 1) * .22) * (.90 + .2 * spalt)
        c = np.repeat(c[:, :, None], 3, 2)
        tafel = np.floor(X / .8) + 3 * np.floor(Y / 1.2); c *= (.93 + .14 * np.vectorize(lambda t: (math.sin(t * 12.9898) * 43758.5453) % 1)(np.arange(6))[tafel.astype(int)])[:, :, None]   # jede Tafel verblasst anders
        stoss = np.clip(1 - np.abs((X + .02) % .8 - .02) / .006, 0, 1) * .55 + np.clip(1 - np.abs((Y + .02) % 1.2 - .02) / .007, 0, 1) * .6
        c *= (1 - np.clip(stoss, 0, .7))[:, :, None]
        rost = np.zeros((n, n), np.float32)
        for j in (.3, .9, 1.5, 2.1):
            for i in range(10):
                x, l = .04 + .24 * i, .08 + .30 * rz.rand()
                dx = np.abs((X - x + breite / 2) % breite - breite / 2); dy = (j - Y) % breite
                rost = np.maximum(rost, np.clip(1 - dx / (.011 + .010 * rz.rand()), 0, 1) * np.where(dy < l, 1 - dy / l, 0) * (.35 + .5 * rz.rand()))
        kante = np.clip(1 - ((Y) % 1.2) / .10, 0, 1) * np.clip(g2 - .55, 0, 1) * .9                       # am unteren Tafelrand rostet es zuerst
        rost = np.clip(np.maximum(rost, kante * .6), 0, 1)[:, :, None]
        c = c * (1 - rost) + np.array((.23, .13, .08), np.float32) * rost
        nm = np.zeros((n, n, 3), np.float32); nm[:, :, 0] = np.sin(ph) * .42; nm[:, :, 2] = 1; nm /= np.linalg.norm(nm, axis=2, keepdims=True)
        o = np.zeros((n, n, 3), np.float32); o[:, :, 0] = .82 + .18 * np.cos(ph); o[:, :, 1] = .42 + .4 * rost[:, :, 0] + .1 * (g - 1)
        self.lege(schluessel, nach_srgb(np.clip(c, 0, 1)), breite, nm * .5 + .5, np.clip(o, 0, 1))

    # ---------- Prüfen, Backen, Spielarten ----------
    def flaechen(self):
        """Druckt, wie viel Oberfläche jedes Teil und jeder Stoff in den Atlas bringt (mit der Dichte gewichtet; geteilte Bildstücke zählen mehrfach)"""
        K = self.K
        mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}
        jem, ges, tri = {}, 0., 0
        for t in K.teile:
            v, gew, da = np.array(t.v, float), 0., set()
            dr = sum(len(f[0]) - 2 for f in t.f); tri += dr
            for idx, m, uv in t.f:
                if uv is not None:
                    s = (m, tuple(round(x, 3) for p in uv for x in p))
                    if s in da:
                        continue
                    da.add(s)
                q = v[idx]; f = sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2 * mi[m][1] ** 2
                gew += f; jem[mi[m][0]] = jem.get(mi[m][0], 0.) + f
            ges += gew
            lo, hi = t.grenzen()
            print('  %-16s %5d Dreiecke  %5.2f m2  Kasten %.2f x %.2f x %.2f (y %.2f bis %.2f)' % (t.name, dr, gew, *(hi - lo), lo[1], hi[1]))
        print('Stoffe:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
        print('%s: %d Teile, %d Dreiecke, gewichtete Fläche %.1f m2: bei 60 %% Füllung etwa %.0f Punkte je Meter' % (self.name, len(K.teile), tri, ges, 2048 * math.sqrt(.6 / ges)))

    def probe(self, pfad, nur=None):
        """Rendert die rohen Teile mit ihren Stoffen nebeneinander, ohne zu backen"""
        K, sc = self.K, self.K.sc
        for m in K.mats.values():   # das Leuchten trägt beim Backen nur den Glasanteil: im Probebild stört es
            for nd in m['mat'].node_tree.nodes:
                if nd.type == 'BSDF_PRINCIPLED':
                    nd.inputs['Emission Strength'].default_value = 0
        for o in list(sc.collection.objects):
            bpy.data.objects.remove(o)
        teile = [t for t in K.teile if not nur or t.name in nur]
        x, y, zeile, mx, B, lage = 0., 0., 0., 0., (14. if len(teile) > 6 else 9.), []
        for t in teile:
            lo, hi = t.grenzen(); w, h = hi[0] - lo[0] + .7, hi[1] - lo[1] + .6
            if x + w > B and x > 0:
                x, y, zeile = 0., y - zeile, 0.
            lage.append((t, x, y, lo, hi)); x += w; zeile = max(zeile, h); mx = max(mx, x)
        zeilen = {}
        for t, x, y, lo, hi in lage:
            zeilen[y] = max(zeilen.get(y, 0), hi[1] - lo[1] + .6)
        wa = bpy.data.materials.new('wa'); wa.use_nodes = True; wa.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .53, .49, 1)
        for t, x, y, lo, hi in lage:
            ob = K._objekt(t, 0); ob.location = (x - lo[0], 0, y - zeilen[y] - lo[1])
        cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
        ges = sum(zeilen.values())
        me = bpy.data.meshes.new('w'); me.from_pydata([(-3, .62, -ges - 3), (mx + 3, .62, -ges - 3), (mx + 3, .62, 3), (-3, .62, 3)], [], [(0, 1, 2, 3)]); me.materials.append(wa); sc.collection.objects.link(bpy.data.objects.new('w', me))
        from mathutils import Vector
        cam.data.ortho_scale = max(mx + .5, ges * 16 / 9 * 1.02) * 1.03
        richt = Vector((-.36, -1, -.12 if nur and any('sims' in n for n in nur) else .20)).normalized()
        cam.location = Vector((mx / 2, 0, -ges / 2)) + richt * 60; cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(cam); sc.camera = cam
        w = sc.world; w.use_nodes = True
        if not w.node_tree.nodes.get('himmel'):
            sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.name = 'himmel'; sky.sky_type = 'NISHITA'; sky.sun_elevation = R(44); sky.sun_rotation = R(212); sky.sun_intensity = .35
            w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
        sc.render.resolution_x, sc.render.resolution_y = 1600, 900
        sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.view_settings.exposure = -1.25
        sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True)
        print('Probe:', pfad, ' '.join(t.name for t in teile))

    def ohne_zipfel(self, alt):
        """Treffen sich zwei Flächen nur in einem Punkt statt an einer Kante, mittelt Blender dort ihre Richtungen: Schatten und Fotos verziehen sich. Solche Punkte trennen"""
        def objekt(b, versatz):
            import bmesh
            ob = alt(b, versatz); bm = bmesh.new(); bm.from_mesh(ob.data)
            for v in list(bm.verts):
                if len(v.link_faces) > 1:
                    bmesh.utils.vert_separate(v, [])
            bm.to_mesh(ob.data); bm.free(); return ob
        return objekt

    def tuch_hell(self, me, bild):
        """Doppelseitige Tücher teilen sich ein Bildstück für vorn und hinten; der Schatten der Rückseite malte dunkle Rechtecke hinein. Dünner Stoff bekommt überall denselben hellen Wert"""
        uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); W, H = bild.size
        paare, viele = {}, {}
        for p in me.polygons:
            q = uv[p.loop_start:p.loop_start + p.loop_total]; s = (p.material_index, tuple(sorted((round(float(x), 4), round(float(y), 4)) for x, y in q)))
            for m, n in viele.get(s, []):
                if (m - p.center).length < .02 and n.dot(p.normal) < -.9:
                    paare[s] = q
            viele.setdefault(s, []).append((p.center.copy(), p.normal.copy()))
        px = np.empty(W * H * 4, np.float32); bild.pixels.foreach_get(px); px = px.reshape(H, W, 4)
        for q in paare.values():
            P = q * (W, H); P = P if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) > 0 else P[::-1]
            (x0, y0), (x1, y1) = np.maximum(np.floor(P.min(0)).astype(int) - 3, 0), np.ceil(P.max(0)).astype(int) + 3; y, x = np.mgrid[y0:min(y1, H), x0:min(x1, W)]; drin = np.ones(x.shape, bool)
            for i in range(len(P)):
                a_, d = P[i], P[(i + 1) % len(P)] - P[i]; l = float(np.hypot(*d))
                if l > 1e-6:
                    drin &= (d[0] * (y + .5 - a_[1]) - d[1] * (x + .5 - a_[0])) / l > -2.5
            px[y0:min(y1, H), x0:min(x1, W), :3][drin] = .93
        bild.pixels.foreach_set(px.ravel()); print('  Tücher aufgehellt: %d' % len(paare))

    def backe_verbunden(self, alt):
        """Alle Teile als ein Netz in einem Zug backen (Blender richtet sonst für jedes Teil die ganze Szene neu ein). Die Stoffe rechnen im Raum des
        einzelnen Teils: das Abbild trägt diesen Ort je Ecke als Zahl mit, und die Stoffe lesen ihn für die Dauer des Backens von dort"""
        K = self.K

        def backe(art, bild, proben, obs, aktiv=None, rand=8, **kw):
            if len(obs) < 2:
                return alt(art, bild, proben, obs, aktiv=aktiv, rand=rand, **kw)
            for o in bpy.context.selected_objects:
                o.select_set(False)
            kopien = []
            for o in obs:
                c = o.copy(); c.data = o.data.copy(); K.sc.collection.objects.link(c); c.select_set(True); kopien.append(c)
                if aktiv is not None and o.name.split('.')[0] in self.tief:
                    import bmesh
                    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(v.co.y for v in f.verts) < -.50], context='FACES'); bm.to_mesh(c.data); bm.free()
                co = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get('co', co)
                c.data.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
                o.hide_render = True
            bpy.context.view_layer.objects.active = kopien[0]
            bpy.ops.object.join()
            ein, um = bpy.context.view_layer.objects.active, []
            for m in K.mats.values():
                t = m['mat'].node_tree
                for l in list(t.links):
                    if l.from_node.type == 'TEX_COORD' and l.from_socket.identifier == 'Object':
                        at = t.nodes.get('LOKAL')
                        if not at:
                            at = t.nodes.new('ShaderNodeAttribute'); at.name = 'LOKAL'; at.attribute_name = 'lokal'
                        von, zu = l.from_node.name, (l.to_node.name, list(l.to_node.inputs).index(l.to_socket))
                        t.links.remove(l); t.links.new(at.outputs['Vector'], t.nodes[zu[0]].inputs[zu[1]]); um.append((t, von, zu))
            try:
                alt(art, bild, proben, [ein], aktiv=aktiv, rand=rand, **kw)
                if art == 'AO' and aktiv is None:
                    self.tuch_hell(ein.data, bild)
            finally:
                for t, von, zu in um:
                    t.links.new(t.nodes[von].outputs['Object'], t.nodes[zu[0]].inputs[zu[1]])
                me = ein.data; bpy.data.objects.remove(ein); bpy.data.meshes.remove(me)
                for o in obs:
                    o.hide_render = False
        return backe

    def schluss(self, kacheln, spielarten):
        """Prüfbild, Backen oder nur Regeln schreiben. spielarten: {Name: (Teileliste, Regeln, Kachelnamen)}"""
        K, alle = self.K, os.path.join(AUS, '_alle_%s.json' % self.name)
        if PROBE:
            self.flaechen()
            if PROBE != '2':
                for i, nur in enumerate((NUR or '').split('/')):
                    if not nur or any(t.name in nur.split(',') for t in K.teile):
                        self.probe(a[2].replace('.png', '_%s%d.png' % (self.name, i)), nur.split(',') if nur else None)
            return
        namen = {tn for liste, _, _ in spielarten.values() for tn, _ in liste}
        K.teile[:] = [t for t in K.teile if t.name in namen]
        if not REGELN:
            self.nur = {k for _, _, kach in spielarten.values() for k in kach}
            kacheln()
            # Quellen: nur was in den Stoffen dieser Teile oder in den Kacheln wirklich steckt
            stoffe = {f[1] for t in K.teile for f in t.f}; bilder = ' '.join(nd.image.filepath for m in K.mats.values() if m['i'] in stoffe for nd in m['mat'].node_tree.nodes if nd.type == 'TEX_IMAGE' and nd.image)
            schrift = {'himalaya': ['NotoSerifTibetan'], 'himalaya_newar': ['NotoSansDevanagari']}.get(self.name, ['Inter'])
            for q in list(K.quellen):
                if q not in schrift and (q.startswith(('Noto', 'Inter')) or q not in bilder and q not in self.fotos):
                    del K.quellen[q]
            K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
            K._backe = self.backe_verbunden(K._backe)
            for m in K.mats.values():    # Abwickeln richtet sich nach dem Seitenverhältnis des aktiven Bilds: meine gemalten Bilder sind nicht quadratisch und würden ganze Teile stauchen
                m['mat'].node_tree.nodes.active = m['mat'].node_tree.nodes['BACKZIEL']
            K.fertig(None)
            os.replace(os.path.join(AUS, self.name + '.json'), alle)
        for name, (liste, regeln, kach) in spielarten.items():
            js = json.load(open(alle, encoding='utf-8'))
            nach = {t['name']: t for t in js['teile']}
            for t in K.teile:   # Rolle und Angaben aus diesem Skript, Maße und Bildausschnitte aus dem letzten Backen
                nach[t.name].update(rolle=t.rolle, **t.meta)
            teile = []
            for tn, anders in liste:
                t = dict(nach[tn]); kas = list(t['kasten'])
                # Kranz und Schild dürfen über die Geschossgrenze ragen: gemeldet wird die Höhe der Öffnung, sonst fielen Fenster und Türen in niedrigen Geschossen ganz weg
                if t['rolle'] in ('og', 'eg', 'dg') and not t.get('voll') and not t.get('rahmen'):
                    if t.get('loch'):
                        kas[4] = round(min(kas[4], max(q[1] for q in t['loch']) + .02), 3)
                    if t.get('oben'):
                        kas[4] = min(kas[4], t['oben'])
                    if t.get('seite'):       # Breite am Boden: so weit läuft der Mauerfuß an die Tür heran
                        kas[0], kas[3] = -t['seite'], t['seite']
                t.pop('oben', None); t.pop('seite', None); t['kasten'] = kas; t.update(anders)
                teile.append({k: v for k, v in t.items() if v is not None})
            js.update(name=name, regeln=regeln, teile=teile, kacheln={k: js['kacheln'][k] for k in kach})
            if name != self.name:
                js['glb'] = self.name
            json.dump(js, open(os.path.join(AUS, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
            print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


T = lambda name, **anders: (name, anders)


# ====================================================================== Berg: Tibet und Ladakh, Bhutan, Trekkingdörfer
def berg(lauf):
    S = Satz(lauf); K = S.K
    K.quellen['NotoSerifTibetan'] = {'id': 'NotoSerifTibetan', 'quelle': 'https://github.com/notofonts/tibetan', 'lizenz': 'SIL OFL 1.1 (nur das gerenderte Schriftbild der Ladenschilder ist im Atlas, die Schrift selbst wird nicht ausgeliefert)'}
    K.quellen['Inter'] = {'id': 'Inter', 'quelle': 'https://github.com/rsms/inter', 'lizenz': 'SIL OFL 1.1 (liegt Blender bei; nur das Schriftbild der Schilder ist im Atlas)'}
    # ---------- Stoffe ----------
    K.foto('kalk', 'Plaster003', 1.0, tint='wand', hell=.86, schmutz=.45, var=.07, streifen=.30, relief=.12, kante=0, dreck=(.34, .28, .21), dichte=.9)
    K.foto('schwarz', 'Plaster003', 1.0, hell=.040, farbe=(1., .93, .92), schmutz=.25, var=.25, streifen=.2, relief=.4, kante=0, dreck=(.16, .13, .10), rau_fest=.8, dichte=.55)
    K.foto('schiefer', 'castle_wall_slates', 2.5, hell=.17, farbe=(1., 1.0, 1.02), schmutz=.5, var=.15, streifen=.2, relief=1., kante=.008, dreck=STAUB, dichte=.52)
    K.foto('stein', 'castle_wall_slates', 2.5, hell=.24, farbe=(.98, 1., 1.0), schmutz=.6, var=.12, streifen=.3, relief=1.2, kante=.006, dreck=(.14, .12, .10), dichte=.6)
    K.foto('quader', 'Concrete034', 1.6, hell=.24, farbe=(1.03, 1., .94), schmutz=.7, var=.22, streifen=.35, relief=.9, kante=.010, dreck=(.13, .115, .09), rau_fest=.85, dichte=.55)
    K.foto('holz_d', 'Wood051', .8, schmutz=.45, var=.15, streifen=.2, relief=.7, kante=.003, dreck=STAUB, abrieb=.35, abriebfarbe=(.36, .29, .21), dichte=.6)
    K.foto('holz_h', 'wood_planks_grey', 1.6, hell=.19, farbe=(1.15, .97, .80), schmutz=.5, var=.12, streifen=.3, relief=.8, kante=.003, dreck=STAUB, dichte=.52)
    K.lack('lack', 'PaintedWood009C', 1.1, hell=.72, schmutz=.45, abrieb=.45, dichte=.66)
    for n, f in (('rot', ROT), ('blau', BLAU), ('gruen', GRUEN), ('gelb', GELB), ('weiss', WEISS), ('orange', ORANGE)):
        K.foto(n, 'PaintedWood009C', 1.1, hell=1., farbe=tuple(c * 1.05 for c in f), schmutz=.4, var=.14, streifen=.2, relief=.5, kante=.003, dreck=STAUB if n != 'weiss' else (.30, .25, .19), abrieb=.3, abriebfarbe=(.40, .32, .22), dichte=.75)
    K.glas('glas', vorhang=.7); K.eisen('eisen')
    K.farbton('dunkel', (.014, .012, .011), rau=.9, schmutz=0, var=0, dichte=.2)
    K.farbton('innen', (.09, .06, .04), rau=.9, schmutz=.3, var=.2, dichte=.25)
    K.farbton('gold', (.62, .38, .07), rau=.35, schmutz=.3, var=.1, dichte=.8)
    K.farbton('seil', (.30, .26, .20), rau=.9, schmutz=.2, dichte=.3)
    K.farbton('ton', (.34, .15, .08), rau=.9, schmutz=.4, dichte=.5)
    S.pflanzen()
    K.farbton('rohr', (.30, .29, .28), rau=.45, schmutz=.6, var=.25, dichte=.45); K.farbton('russ', (.022, .019, .017), rau=.95, schmutz=.2, var=.3, dichte=.45)
    K.farbton('blech_f', (.62, .62, .62), rau=.45, tint='akzent', schmutz=.5, var=.12, dichte=.6)
    S.stoffe({'jute': (.36, .28, .18)}); K.farbton('reis', (.62, .58, .48), rau=.95, schmutz=.2, var=.2, dichte=.5); K.farbton('linsen', (.42, .14, .04), rau=.95, schmutz=.2, var=.3, dichte=.5)
    k = K._neu('penbe', None, .6)                                          # Reisigfries unter der Dachkrone: dicht gestopfte Zweigenden, rotbraun gestrichen
    f = k.rauschen(75, 2, .7, versatz=2.); c = k.mix(k.spanne(f, .32, .68), (.045, .010, .010), (.20, .045, .035))
    c, r, nrm = K._altern(k, c, .95, .35, .15, .3, 0, STAUB, 0, 0, None); k.fertig(c, r, k.relief(f, 1., .02, nrm))
    for n, f in (('f_blau', (.04, .14, .46)), ('f_weiss', (.74, .73, .69)), ('f_rot', (.52, .04, .035)), ('f_gruen', (.04, .30, .13)), ('f_gelb', (.74, .50, .05))):
        k = K._neu(n, None, .75)                                           # Gebetsfahne: ausgeblichener Stoff mit Zeilen von Holzdruck
        z = k.mal(k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, .034)), .35, .5, 0, 1), k.spanne(k.rauschen(60, 2, sx=1, sy=.3), .46, .54, 0, 1))
        c = k.mix(k.mal(z, .45), k.mix(k.spanne(k.rauschen(3, 3, versatz=len(K.mats) * 1.3), .3, .75, 0, .45), f, tuple(x * .55 + .34 for x in f)), (.03, .025, .03))
        k.fertig(c, .9, None)
    k = K._neu('stroh', None, .5)
    c = k.farbmal(k.bild(K._tex('reed_roof_04', 'color'), 1.2), (.72, .66, .50)); c, r, nrm = K._altern(k, c, .95, .6, .2, 0, 0, (.10, .08, .05), 0, 0, None)
    k.fertig(c, r, k.relief(k.grau(k.bild(K._tex('reed_roof_04', 'disp'), 1.2, True)), 1., .03, nrm))
    k = K._neu('lunge', None, .5)                                          # getrocknete Dungfladen
    c = k.mix(k.spanne(k.rauschen(9, 4), .3, .7), (.05, .035, .02), (.13, .095, .055)); c, r, nrm = K._altern(k, c, .95, .5, .1, 0, 0, STAUB, 0, 0, None); k.fertig(c, r, k.relief(k.rauschen(26, 3), 1., .02, nrm))
    k = K._neu('solar', None, .6)
    gx = k.math('MINIMUM', k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .16)), .5)), .47, .5, 1, 0), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.z, .16)), .5)), .47, .5, 1, 0))
    k.fertig(k.mix(gx, (.35, .37, .40), (.010, .018, .06)), .16, None, glas=.6)

    # gemalte Stücke
    def holzstoss(name, w, h, rmin, rmax, saat, ton):
        """Stirnseiten gestapelter Scheite und Äste, dunkle Lücken dazwischen"""
        t, rz = Tafel(w, h, (.018, .013, .010), 340), random.Random(saat)
        for _ in range(int(w * h / (rmin + rmax) ** 2 * 7)):
            x, y, r_ = rz.random() * w, rz.random() * h, rmin + rz.random() * (rmax - rmin)
            hell, alt_ = .45 + rz.random() * .85, rz.random() * .6; c = tuple((q * (1 - alt_) + sum(ton) / 3 * alt_) * hell for q in ton); dr = rz.random() * math.pi
            spalt = rz.random() < .5 and rmax > .04
            for ox in (-w, 0, w):    # läuft an den Rändern nahtlos weiter
                f_ = t.aus(x + ox - r_ - .01, y - r_ - .01, x + ox + r_ + .01, y + r_ + .01)
                if not f_.X.size:
                    continue
                dx, dy = f_.X - x - ox, f_.Y - y
                d = r_ - np.hypot(dx, dy)
                if spalt:            # gespaltenes Scheit: ein Stück vom Kreis fehlt
                    d = np.minimum(d, dx * math.cos(dr) + dy * math.sin(dr) + r_ * .25)
                f_.auf(d, tuple(q * .30 for q in ton)); f_.auf(d - r_ * .09, c); f_.auf(np.minimum(d - r_ * .3, .006 - np.abs(np.hypot(dx, dy) - r_ * .45)), tuple(q * .72 for q in c), .7)
        return t.sichere(name)
    S.bild('holzstoss', (-.95, -.3, .95, 1.0), holzstoss('stoss', 1.9, 1.3, .030, .070, 3, (.25, .165, .10)), rau=.9, relief=.05, dichte=.85, schmutz=.3)
    S.bild('reisig', (0, ATT, 2.0, ATT + .62), holzstoss('reisig', 2.0, .62, .012, .034, 8, (.23, .175, .125)), rau=.95, relief=.04, dichte=.7, schmutz=.3)
    k = K._neu('aeste', None, .45)                                         # Äste von der Seite: lange Fasern quer zur Wand
    f = k.rauschen(26, 3, sx=1, sy=1, sz=.05); c = k.mix(k.spanne(f, .35, .65), (.05, .036, .025), (.27, .20, .14)); k.fertig(c, .95, k.relief(f, 1., .05))

    def bund(name, w, h):
        """Weißes Fältchentuch über Fenstern und Türen (Shambu): oben blau und rot gesäumt, unten blau"""
        t = Tafel(w, h, (.70, .69, .65))
        t.feld(0, h - .045, w, h, BLAU); t.feld(0, h - .075, w, h - .045, ROT); t.feld(0, 0, w, .035, (.05, .16, .40)); t.feld(0, .035, w, .045, ROT)
        t.a *= (.62 + .38 * (.5 + .5 * np.cos(2 * math.pi * t.X / .075)))[:, :, None]                      # Falten
        return t.sichere(name)
    bu = bund('bund', 1.5, .30)

    def shambu(b, x0, x1, yo, z, h=.30):
        """hängt das Fältchentuch unter die Vorderkante des Kranzes, unten leicht vom Wind bewegt"""
        n = 'shambu_%.0f_%.0f' % (100 * (x1 - x0), 100 * yo)
        S.bild(n, (x0, yo - h, x1, yo), bund('b_' + n, x1 - x0, h), rau=.9, schmutz=.3, streifen=.15, dichte=.8)
        m, o = 4, b._insel()
        for i in range(m):
            xa, xb = x0 + (x1 - x0) * i / m, x0 + (x1 - x0) * (i + 1) / m
            za, zb = z + .035 * math.sin(i * 1.9 + 1), z + .035 * math.sin((i + 1) * 1.9 + 1)
            b.viereck((xa, yo - h, za), (xb, yo - h, zb), (xb, yo, z), (xa, yo, z), n, [(o + xa - x0, 0), (o + xb - x0, 0), (o + xb - x0, h), (o + xa - x0, h)])

    def gitterbild(name, W, H, teile, vorhang=None):
        """Fenstergitter als Maske: Rot = Holz, Grün = Vorhang. teile = Striche (x0, y0, x1, y1, Dicke)"""
        t = Tafel(W, H, (0, 0, 0), 340)
        if vorhang:
            for q in vorhang:
                t.feld(*q, (0, 1, 0))
        for x0, y0, x1, y1, d in teile:
            t.strich(x0, y0, x1, y1, d, (1, 0, 0))
        return t.sichere(name, daten=True)

    def sprossen(W, H, n, kaempfer=.64, oben=3, unten=1):
        """n Flügel: unten große Scheiben, über dem Kämpfer kleine Felder"""
        s, yk = [(0, H * kaempfer, W, H * kaempfer, .055)], H * kaempfer
        for i in range(n + 1):
            s.append((W * i / n, 0, W * i / n, H, .075 if i in (0, n) else .06))
        for i in range(n):
            x0, w = W * i / n, W / n
            s += [(x0 + w * j / 2, yk, x0 + w * j / 2, H, .022) for j in (1,)] + [(x0, yk * j / (unten + 1), x0 + w, yk * j / (unten + 1), .024) for j in range(1, unten + 1)]
            s += [(x0 + w * j / 4, yk, x0 + w * j / 4, H, .018) for j in (1, 3)]
        s += [(0, yk + (H - yk) * j / oben, W, yk + (H - yk) * j / oben, .018) for j in range(1, oben)] + [(0, 0, W, 0, .08), (0, H, W, H, .08)]
        return s

    # ---------- Tibet und Ladakh ----------
    KR = [('brett', .055, .05, 'rot'), ('kopf', .075, .09, ['blau', 'gruen']), ('brett', .045, .03, 'gelb'), ('kopf', .085, .11, ['gruen', 'rot', 'blau']), ('brett', .045, .03, 'rot'), ('brett', .055, .05, 'schiefer')]

    def tib_fenster(name, W, H, n, vorhang, tuch=True, holz=(.16, .055, .03), blumen=(), **meta):
        L = bogen('gerade', -W / 2, W / 2, 0, H)
        b = K.teil(name, 'og', loch=L, sitz=.92, **meta)
        S.trapez(b, W, H + .02, .15, .33, .24, 'schwarz')
        b.zug([(0, .012), (0, -.20)], L, 'schwarz')
        S.bild('g_' + name, (-W / 2, 0, W / 2, H), None, glasbild=gitterbild('g_' + name, W, H, sprossen(W, H, n), vorhang), holz=holz, dichte=1.)
        b.scheibe(L, -.17, 'g_' + name)
        b.zug([(0, -.12), (-.05, -.12), (-.05, -.17)], L, 'lack')                   # Blendrahmen in der Farbe des Hauses
        for i in range(1, n):
            x = -W / 2 + W * i / n
            b.quader(x - .035, .05, -.17, x + .035, H - .05, -.13, 'lack', ohne='hou')
        b.quader(-W / 2 - .06, -.05, 0, W / 2 + .06, 0, .055, 'holz_d', ohne='h')
        y, z = S.kranz(b, -W / 2 - .13, W / 2 + .13, H + .02, 0, KR)
        if tuch:
            shambu(b, -W / 2 - .30, W / 2 + .30, H + .02 + .055 + .075 + .045 + .085 + .02, .325)
        if blumen:
            S.blumen(b, blumen, 0, -.06)
        return b

    tib_fenster('og_tib', 1.0, 1.30, 2, [(.05, .05, .42, .84)], familie='tib', gewicht=4)
    tib_fenster('og_tib_klein', .86, .82, 2, [(.05, .05, .81, .34)], tuch=False, holz=(.17, .07, .03), familie='tib', gewicht=1)
    tib_fenster('og_tib_b', 1.0, 1.30, 2, [(.05, .05, .95, .5)], tuch=False, holz=(.20, .11, .035), blumen=(-.28, .16), familie='tib', gewicht=3)
    tib_fenster('og_tib_breit', 2.0, 1.30, 4, [(.05, .05, .5, .83), (1.5, .05, 1.95, .83)], holz=(.13, .04, .03), familie='tib', gewicht=1.6, breit=1)

    # kleines Stallfenster im Erdgeschoss: schwarze Fassung, Holzsturz, dunkle Luke mit zwei Stäben
    LK = bogen('gerade', -.27, .27, 0, .58)
    b = K.teil('eg_tib_luke', 'eg', art='fenster', loch=LK, sitz=1.42, gewicht=4)
    S.trapez(b, .54, .60, .11, .20, .14, 'schwarz'); b.zug([(0, .012), (0, -.26)], LK, 'schwarz')
    S.bild('g_luke', (-.27, 0, .27, .58), None, glasbild=gitterbild('g_luke', .54, .58, [(0, 0, .54, 0, .07), (0, .58, .54, .58, .07), (0, 0, 0, .58, .07), (.54, 0, .54, .58, .07), (.27, 0, .27, .58, .04), (0, .30, .54, .30, .03)]), holz=(.14, .07, .04))
    b.scheibe(LK, -.22, 'g_luke')
    S.kranz(b, -.36, .36, .60, 0, [('brett', .05, .04, 'holz_d'), ('kopf', .06, .07, ['holz_d']), ('brett', .05, .06, 'schiefer')], hinten='holz_d')

    def tuerblatt(name, W, H):
        """Zwei Flügel aus roten Bohlen mit Messingbändern, Ringen und einem hellen Rand"""
        t = Tafel(W, H, ROT, 300)
        for i in range(1, 8):
            t.feld(W * i / 8 - .003, 0, W * i / 8 + .003, H, (.03, .006, .005))
        t.feld(W / 2 - .012, 0, W / 2 + .012, H, (.012, .006, .005))
        for y in (.30, H - .42):
            t.feld(0, y, W, y + .075, (.34, .21, .05)); t.feld(0, y + .033, W, y + .042, (.10, .06, .02))
            for i in range(12):
                t.kreis(W * (i + .5) / 12, y + .037, .014, (.70, .48, .13))
        for s in (-1, 1):
            cx = W / 2 + s * W * .16
            t.bluete(cx, H * .52, .115, (.50, .30, .06), ROT, (.75, .52, .15), n=8); t.auf(.010 - np.abs(np.hypot(t.X - cx, t.Y - H * .52 + .10) - .055), (.62, .42, .12))
            t.strich(cx, H * .52 - .15, cx, H * .52 - .44, .035, (.62, .60, .52))                            # weiße Glücksschleife am Ring
        return t.sichere(name)

    def bohlen(name, W, H, ton, vorhang=False, n=7, saat=1):
        """schlichte Tür aus verwitterten Bohlen mit Eisenbändern und Riegel; vorhang: davor das weiße Türtuch mit dem endlosen Knoten"""
        t, rz = Tafel(W, H, ton, 300), random.Random(saat)
        for i in range(n):
            f_ = .72 + .5 * rz.random(); t.feld(W * i / n, 0, W * (i + 1) / n, H, tuple(c * f_ for c in ton))
            for _ in range(9):                                            # Maserung
                x, y = W * (i + .1 + .8 * rz.random()) / n, H * rz.random(); t.strich(x, y, x + .01 * (rz.random() - .5), min(H, y + .3 + .5 * rz.random()), .004, tuple(c * f_ * .55 for c in ton))
            t.feld(W * i / n - .004, 0, W * i / n + .004, H, tuple(c * .12 for c in ton))
        t.a *= (1 - .45 * np.clip(1 - t.Y / .30, 0, 1))[:, :, None]
        for y in (.32, H - .38):
            t.feld(0, y, W, y + .055, (.045, .04, .04)); [t.kreis(W * (i + .5) / 8, y + .027, .011, (.16, .15, .14)) for i in range(8)]
        t.feld(W / 2 - .13, H * .50, W / 2 + .13, H * .50 + .03, (.06, .055, .05)); t.feld(W / 2 + .05, H * .50 - .08, W / 2 + .11, H * .50, (.40, .28, .08))
        if vorhang:
            u = t.aus(.06, .34, W - .06, H); f = Tafel(W, H, (.68, .66, .60), 300); f.rahmen(.06, .34, W - .06, H + .2, .07, BLAU); f.rahmen(.13, .41, W - .13, H + .2, .015, ROT)
            m = H * .62
            for i in range(4):
                o_ = .075 * (i - 1.5)
                for a_, b_ in (((W / 2 - .2 + o_, m - o_), (W / 2 + o_, m + .2 - o_)), ((W / 2 - .2 + o_, m + o_), (W / 2 + o_, m - .2 + o_)), ((W / 2 + .2 - o_, m - o_), (W / 2 - o_, m + .2 - o_)), ((W / 2 + .2 - o_, m + o_), (W / 2 - o_, m - .2 + o_))):
                    f.strich(*a_, *b_, .030, BLAU)
            f.a *= (.74 + .26 * np.cos(2 * math.pi * f.X / .17 + .06 * np.sin(5 * f.Y)))[:, :, None]
            innen = (t.X > .06) & (t.X < W - .06) & (t.Y > .34 + .015 * np.sin(2 * math.pi * t.X / .34)); t.a[innen] = f.a[innen]
        return t.sichere(name)
    WT, HT = 1.15, 1.90
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)

    def tib_tuer(name, blatt, pfad, gewicht):
        b = K.teil(name, 'eg', art='tuer', loch=LT, sitz=.12, gewicht=gewicht, boden=1, seite=.885)
        S.trapez(b, WT, HT + .02, .17, .30, .12, 'schwarz'); b.zug([(0, .012), (0, -.26)], LT, 'schwarz')
        S.bild(blatt, (-WT / 2, 0, WT / 2, HT), pfad, rau=.55, dichte=.95, relief=.004)
        b.scheibe(LT, -.22, blatt)
        b.zug([(0, -.14), (-.075, -.14), (-.075, -.22)], bogen('gerade', -WT / 2, WT / 2, -.02, HT), 'gelb')
        S.kranz(b, -WT / 2 - .13, WT / 2 + .13, HT + .02, 0, KR); shambu(b, -WT / 2 - .32, WT / 2 + .32, HT + .28, .325, .32)
        b.quader(-WT / 2 - .28, -.12, 0, WT / 2 + .28, 0, .34, 'schiefer', ohne='hu')
    tib_tuer('eg_tib_tuer', 'tuerblatt', tuerblatt('tuerblatt', WT, HT), 2)
    tib_tuer('eg_tib_tuer_tuch', 'tuer_tuch', bohlen('tuer_tuch', WT, HT, (.16, .075, .035), True), 2)
    tib_tuer('eg_tib_tuer_alt', 'tuer_alt', bohlen('tuer_alt', WT, HT, (.20, .15, .105), saat=5), 1.4)

    def laden(name, W, H, schildname, wort, grund, schrift, gewicht, markise, art):
        """Laden mit hölzerner, bunt gefasster Front: links Klappladen, rechts offen mit Regal und Auslage"""
        L = bogen('gerade', -W / 2, W / 2, 0, H)
        b = K.teil(name, 'eg', art='laden', loch=L, sitz=.06, gewicht=gewicht, boden=1, breit=1, seite=1.21); S.tief.add(name)
        b.zug([(.10, 0), (.10, .05), (0, .05), (0, -.14)], L, 'lack')
        b.zug([(0, -.14), (0, -.80)], L, 'innen'); b.scheibe(L, -.80, S.regal('w_' + art, art, (-W / 2, 0, W / 2, H), 3))
        for x in (-W / 2 + .62, W / 2 - .06):
            b.quader(x - .05, 0, -.14, x + .05, H, -.05, 'rot', ohne='hou')
            S.kopf(b, x, H - .16, .14, -.05, .09, 'gruen', w=.13)
        for i in range(3):    # eingestellte Bretter, jedes steht etwas anders
            x = -W / 2 + .03 + i * .19
            b.quader(x, .02, -.13 + (i % 2) * .02, x + .175, H - .30, -.09 + (i % 2) * .02, 'holz_h', ohne='hu')
        b.quader(-W / 2, H - .28, -.13, W / 2, H - .22, -.07, 'gelb', ohne='hlr')
        b.quader(-.35, 0, -.45, W / 2 - .12, .72, .22, 'holz_h', ohne='hu'); b.viereck((-.33, .725, .20), (W / 2 - .14, .725, .20), (W / 2 - .14, .80, -.43), (-.33, .80, -.43), S.auslage('a_' + art, art, (-.33, .725, W / 2 - .14, .80)))
        if art == 'stoff':                                                      # Schals hängen unter dem Sturz
            for i, (x, m_) in enumerate(((-.20, 'f_rot'), (.06, 'f_blau'), (.32, 'f_gelb'), (.72, 'f_gruen'))):
                S.tuch(b, ((x - .10, H - 1.05 + .12 * (i % 2), .03), (x + .10, H - 1.02 + .12 * (i % 2), .04), (x + .10, H - .28, .0), (x - .10, H - .28, .0)), m_)
        elif art == 'messing':                                                  # große Kannen auf dem Tisch
            for x, r_ in ((-.12, .10), (.62, .12)):
                b.dreh([(r_ * .6, 0), (r_, r_ * .7), (r_ * .85, r_ * 1.5), (r_ * .35, r_ * 2.), (r_ * .5, r_ * 2.5), (0, r_ * 2.9)], x, -.12, 8, 'gold', y0=.755)
        elif art == 'kram':
            S.sack(b, .10, .46, .50, 'reis', -.06); S.sack(b, .58, .48, .42, 'linsen', -.06)
        S.schild(schildname, wort, (-W / 2 - .05, H + .12, W / 2 + .05, H + .56), grund, schrift)
        b.quader(-W / 2 - .05, H + .12, .02, W / 2 + .05, H + .56, .07, schildname, ohne='h')
        if markise:    # weißes Vordach aus Baumwolle mit blauem Rand
            t = Tafel(W + .3, 1.0, (.66, .64, .58), 220); t.rahmen(.05, .05, W + .25, .95, .05, BLAU); t.feld(0, .0, W + .3, .16, (.60, .58, .53)); t.feld(0, 0, W + .3, .03, BLAU)
            for i in range(3):
                cx = (W + .3) * (i + .5) / 3; t.rahmen(cx - .14, .42, cx + .14, .70, .035, BLAU); t.strich(cx - .14, .42, cx + .14, .70, .03, BLAU); t.strich(cx - .14, .70, cx + .14, .42, .03, BLAU)
            p = t.sichere('markise'); x0, x1, ya, yb, za = -W / 2 - .15, W / 2 + .15, H - .42, H + .10, .98
            if 'markise' not in K.mats:
                k = K._neu('markise', None, .6)
                u = k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), x1 - x0); v = k.math('MAXIMUM', k.math('DIVIDE', k.math('SUBTRACT', k.y, ya), (yb - ya) * 1.19), 0.)
                tx = k.n('ShaderNodeTexImage', extension='EXTEND'); tx.image = bpy.data.images.load(p, check_existing=True); k.setze(tx.inputs[0], k.vek(u, k.plus(v, .16), 0.))
                c, r, nrm = K._altern(k, tx.outputs[0], .9, .3, .12, .1, 0, STAUB, 0, 0, None); k.fertig(c, r, None)
            m, o = 4, b._insel()
            for i in range(m):    # hängt zwischen den Stangen leicht durch
                q = [(x0 + (x1 - x0) * (i + j) / m, s * .10 * math.sin(math.pi * (i + j) / m)) for j in (0, 1) for s in (1,)]
                (xa, da), (xb, db) = q
                P = [(xa, ya - da, za), (xb, ya - db, za), (xb, yb, .05), (xa, yb, .05)]; l = math.hypot(yb - ya, za)
                uv = [(o + xa, 0), (o + xb, 0), (o + xb, l), (o + xa, l)]; b.viereck(*P, 'markise', uv); b.viereck(*[(P[j][0], P[j][1] - .006, P[j][2] - .004) for j in (1, 0, 3, 2)], 'markise', [uv[j] for j in (1, 0, 3, 2)])
            for x in (x0, x1):
                S.stange(b, (x, ya, za), (x, yb, .03), .025, 'holz_d'); S.stange(b, (x, -.06, za), (x, ya, za), .035, 'holz_d')
        return b
    laden('eg_laden_tib', 2.2, 2.15, 'schild_tib', 0, (.05, .02, .015), (.72, .50, .14), 2, True, 'kueche')
    laden('eg_laden_tib_kram', 2.2, 2.15, 'schild_tib_b', 10, (.30, .03, .02), (.76, .56, .18), 2, False, 'kram')
    laden('eg_laden_tib_stoff', 2.2, 2.15, 'schild_tib_c', 10, (.02, .09, .26), (.78, .76, .70), 2, True, 'stoff')
    laden('eg_laden_tib_ess', 2.2, 2.15, 'schild_tib_d', 11, (.62, .42, .07), (.26, .02, .015), 2, False, 'gemuese')
    laden('eg_laden_bhu', 2.2, 2.15, 'schild_bhu', 4, (.02, .10, .33), (.78, .77, .72), 2, False, 'kram')
    laden('eg_laden_bhu_kunst', 2.2, 2.15, 'schild_bhu_b', 12, (.02, .10, .33), (.78, .77, .72), 2, False, 'messing')
    laden('eg_laden_bhu_ess', 2.2, 2.15, 'schild_bhu_c', 13, (.02, .10, .33), (.78, .77, .72), 2, False, 'kueche')
    laden('eg_laden_bhu_arznei', 2.2, 2.15, 'schild_bhu_d', 14, (.02, .10, .33), (.78, .77, .72), 2, False, 'arznei')

    # Dachkrone: schlichte Schieferplatten auf der Brüstung, unten eine Reihe Balkenköpfe über dem obersten Geschoss
    b = K.teil('sims_tib', 'sims', breite=2.0)
    rz = random.Random(2)
    b.quader(0, -.07, 0, 2.0, -.02, .10, 'schiefer', ohne='hlr')
    x = 0.
    while x < 1.99:                                                                                          # unregelmäßige Platten
        w = min(2.0 - x, .28 + rz.random() * .22); w = 2.0 - x if 2.0 - x - w < .2 else w; h = .035 + rz.random() * .02
        b.quader(x + .006, ATT, -.33, x + w - .006, ATT + h, .09 + rz.random() * .05, 'schiefer', ohne='h'); x += w
    b.quader(0, ATT - .05, 0, 2.0, ATT, .055, 'holz_d', ohne='hlro')
    # Häuser von Rang und Klöster: rotbrauner Reisigfries mit weißen Punkten, darunter Balkenköpfe
    b = K.teil('sims_fries', 'sims', breite=2.0, waende=['kalk_f'])
    b.quader(0, .12, 0, 2.0, ATT - .10, .06, 'penbe', ohne='hlr')
    S.kranz(b, 0, 2.0, -.08, 0, [('brett', .05, .05, 'rot'), ('kopf', .09, .08, ['weiss', 'blau']), ('brett', .06, .02, 'gelb')], ab=.25, lauf=True, hinten='schwarz')
    S.kranz(b, 0, 2.0, ATT - .10, .06, [('kopf', .06, .06, ['weiss']), ('brett', .055, .06, 'schiefer')], ab=.285, lauf=True, hinten='schwarz')
    b.viereck((0, ATT + .015, .18), (2.0, ATT + .015, .18), (2.0, ATT + .05, -.30), (0, ATT + .05, -.30), 'schiefer')

    # Anzug der Mauer: am Fuß jedes Geschosses steht die Wand vor und läuft weich zurück; darüber sitzt das nächste Geschoss um ANZUG weiter hinten.
    # Die Kästen dieser Teile sind in der JSON absichtlich ohne Tiefe und die Ecke ohne Breite angegeben: so endet das Band genau an der Hausecke, und die Ecke füllt den Zwickel
    n = 5
    prof = [(ANZUG * (1 - i / n) ** 1.18, HANG * i / n) for i in range(n)] + [(.0015, HANG)]
    b = K.teil('sockel_anzug', 'sockel', breite=2.0)
    b.profil([(ANZUG, -1.1), (ANZUG, 0)], 0, 2.0, 'kalk'); b.profil(prof, 0, 2.0, 'kalk', enden=False)
    for x, s in ((0, -1), (2.0, 1)):                                                                          # Wangen neben den Türen
        p = [(x, y, z) for z, y in prof] + [(x, 0, 0)]
        b.flaeche(p if s > 0 else p[::-1], 'kalk')
    b = K.teil('band_anzug', 'band', breite=2.0); b.profil(prof, 0, 2.0, 'kalk')
    b = K.teil('ecke_anzug', 'ecke')
    o = b._insel()
    for (za, ya), (zb, yb) in zip(prof, prof[1:]):
        b.viereck((-za, ya, za), (za, ya, za), (zb, yb, zb), (-zb, yb, zb), 'kalk', [(o - za, ya), (o + za, ya), (o + zb, yb), (o - zb, yb)])
    OHNE = lambda t: [t[0], t[1], 0, t[2], t[3], 0]                                                            # Kasten ohne Tiefe

    # Reisig und Dungfladen auf der Brüstung: der Winterbrand, rings ums Dach gestapelt
    b = K.teil('krone_reisig', 'krone', breite=2.0, reihen=1, rundum=1)
    rz = random.Random(7); m = 8; hs = [.30 + .16 * rz.random() for _ in range(m)]; hs.append(hs[0]); y0, zv, zh = ATT + .035, .05, -.42
    o1, o2 = b._insel(), b._insel()
    for i in range(m):
        xa, xb, ha, hb = 2.0 * i / m, 2.0 * (i + 1) / m, hs[i], hs[i + 1]
        b.viereck((xa, y0, zv), (xb, y0, zv), (xb, y0 + hb, zv - .06), (xa, y0 + ha, zv - .06), 'reisig', [(o1 + xa, 0), (o1 + xb, 0), (o1 + xb, hb), (o1 + xa, ha)])
        b.viereck((xa, y0 + ha, zv - .06), (xb, y0 + hb, zv - .06), (xb, y0 + hb * .8, zh), (xa, y0 + ha * .8, zh), 'aeste', [(o2 + xa, 0), (o2 + xb, 0), (o2 + xb, .42), (o2 + xa, .42)])
        b.viereck((xb, y0, zh), (xa, y0, zh), (xa, y0 + ha * .8, zh), (xb, y0 + hb * .8, zh), 'aeste', [(o2 + xb, 0), (o2 + xa, 0), (o2 + xa, .3), (o2 + xb, .3)])
    for i in range(11):
        x, y, d_ = .1 + 1.8 * rz.random(), y0 + .10 + .26 * rz.random(), .02 + .015 * rz.random()
        S.stange(b, (x, y, -.2), (x + (rz.random() - .5) * .22, y + (rz.random() - .35) * .16, .10 + rz.random() * .16), d_, 'aeste')

    # Dachecken: weißer Stufenstein mit Reisigbündel und Fahnenstangen, dazwischen eine Leine mit Gebetsfahnen
    KB = 7.0
    b = K.teil('krone_fahnen', 'krone', breite=KB)
    for x, s in ((.30, 1), (KB - .30, -1)):
        b.quader(x - .27, ATT, -.50, x + .27, ATT + .26, .03, 'kalk', ohne='u'); b.quader(x - .19, ATT + .26, -.42, x + .19, ATT + .42, -.05, 'penbe', ohne='u')
        b.quader(x - .23, ATT + .42, -.46, x + .23, ATT + .46, -.01, 'schiefer')
        rz = random.Random(int(x * 10))
        for i in range(7):
            w = i * .9; S.stange(b, (x + .05 * math.cos(w), ATT + .4, -.23 + .05 * math.sin(w)), (x + .22 * math.cos(w), ATT + 1.0 + rz.random() * .35, -.23 + .20 * math.sin(w)), .022, 'aeste')
        for i, f in enumerate(S.FAHNEN):
            w = i * 1.25 + s; p = np.array((x + .13 * math.cos(w), ATT + 1.02 + .06 * (i % 3), -.23 + .13 * math.sin(w))); r_ = np.array((math.cos(w + .8), 0, math.sin(w + .8)))
            S.tuch(b, (p + r_ * .05 + (0, -.36, 0), p + r_ * .27 + (0, -.40, 0), p + r_ * .24 + (0, -.02, 0), p), f, S.insel(b, f))
        S.stange(b, (x, ATT + .4, -.23), (x, ATT + 1.65, -.23), .035, 'holz_d')
    S.kette(b, (.30, ATT + 1.6, -.23), (KB - .30, ATT + 1.6, -.23), .62, 23, start=0)

    b = K.teil('dach_mast', 'dach', gewicht=3, nur='flach')                 # hoher Fahnenmast, von ihm laufen Leinen aufs Dach
    S.mast(b, 0, -.1, 0, 4.6, .52, 'f_weiss', dreh=.6); b.quader(-.22, -.1, -.22, .22, .32, .22, 'stein', ohne='u')
    S.kette(b, (0, 4.2, 0), (2.7, .5, 1.5), .35, 13, w=.21, h=.24, start=1); S.kette(b, (0, 4.2, 0), (-2.5, .5, 1.1), .35, 12, w=.21, h=.24, start=3)
    b = K.teil('dach_heu', 'dach', gewicht=2, nur='flach')                  # Winterfutter und Dungfladen auf dem Dach
    rz = random.Random(4); N = 9
    ringe = [[(rr * (1 + .16 * rz.random()) * math.cos(2 * math.pi * i / N) * 1.15, y * (.92 + .16 * rz.random()), rr * (1 + .16 * rz.random()) * math.sin(-2 * math.pi * i / N) * .8) for i in range(N)] for rr, y in ((1.0, -.05), (1.02, .45), (.72, .88), (.25, 1.12))]
    o = b._insel()
    for q in range(3):
        for i in range(N):
            j = (i + 1) % N; u0, u1 = i / N * 6, (i + 1) / N * 6
            b.viereck(ringe[q][i], ringe[q][j], ringe[q + 1][j], ringe[q + 1][i], 'stroh', [(o + u0, q * .5), (o + u1, q * .5), (o + u1, q * .5 + .5), (o + u0, q * .5 + .5)])
    b.flaeche(ringe[3], 'stroh')
    for i, (x, y, w) in enumerate(((1.55, 0, .55), (1.60, .20, .48), (1.52, .40, .38), (1.95, 0, .3))):
        b.quader(x - w / 2, y - (.05 if y == 0 else 0), -.5, x + w / 2, y + .2, .55 - y * .5, 'lunge', ohne='u')

    # ---------- Bhutan ----------
    CR, HB = (.62, .58, .47), (.30, .115, .035)                                # Kreide und das warme Braun der Fensterhölzer

    def kleebogen(x0, x1, y0, y1, n=5):
        """Kleeblattbogen (Horzhing) als Punktfolge von rechts unten über die Spitze nach links unten; y0 = Kämpfer"""
        w, h, m = x1 - x0, y1 - y0, (x0 + x1) / 2
        re = [(x1, y0), (x1 - w * .02, y0 + h * .22), (x1 - w * .10, y0 + h * .36), (x1 - w * .17, y0 + h * .34), (x1 - w * .15, y0 + h * .52), (x1 - w * .24, y0 + h * .70), (x1 - w * .33, y0 + h * .69), (x1 - w * .36, y0 + h * .82), (x1 - w * .44, y0 + h * .93), (m, y1)]
        return re + [(2 * m - x, y) for x, y in reversed(re[:-1])]

    def bogenbrett(b, x0, x1, y0, yk, y1, rand, z, mat, glas, z_glas):
        """Ein Licht eines Bhutan-Fensters: Brett mit Kleebogen-Ausschnitt, dahinter Glas mit Flügelrahmen"""
        i0, i1 = x0 + rand, x1 - rand
        bg = kleebogen(i0, i1, yk, y1 - rand * .7); n = len(bg) // 2; m = (x0 + x1) / 2
        b.flaeche([(x, y, z) for x, y in [(i1, y0), (x1, y0), (x1, y1), (m, y1)] + bg[n::-1]], mat)
        b.flaeche([(x, y, z) for x, y in [(x0, y0), (i0, y0)] + bg[:n - 1:-1] + [(m, y1), (x0, y1)]], mat)
        b.viereck((i0, y0, z_glas), (i1, y0, z_glas), (i1, y1, z_glas), (i0, y1, z_glas), glas)
        b.viereck((i0, y0, z), (i0, y0, z_glas), (i0, y1, z_glas), (i0, y1, z), 'orange'); b.viereck((i1, y0, z_glas), (i1, y0, z), (i1, y1, z), (i1, y1, z_glas), 'orange'); b.viereck((i0, y1, z_glas), (i1, y1, z_glas), (i1, y1, z), (i0, y1, z), 'orange')

    def brettbild(name, W, H, lichter):
        """Malerei auf den Bogenbrettern: braunes Holz, helle Linie um jeden Bogen, Blüten in den Zwickeln. lichter: [(x0, x1, yk, y1, rand)]"""
        t = Tafel(W, H, HB, 320)
        for x0, x1, yk, y1, rand in lichter:
            t.rahmen(x0 + .008, .0, x1 - .008, y1 - .008, .012, GELB)
            bg = kleebogen(x0 + rand, x1 - rand, yk, y1 - rand * .7)
            for (xa, ya), (xb, yb) in zip([(x1 - rand, 0)] + bg, bg + [(x0 + rand, 0)]):
                t.strich(xa, ya, xb, yb, .036, CR); t.strich(xa, ya, xb, yb, .018, SCHW)
            for s in (0, 1):
                t.bluete((x0 + .085) if s else (x1 - .085), y1 - .075, .05, ROT if s else BLAU, GELB, WEISS, n=6)
        return t.sichere(name)

    def fluegel(n, W, H, vor):
        s = []
        for i in range(n):
            x0, w = W * i / n, W / n
            s += [(x0, 0, x0, H, .09), (x0 + w, 0, x0 + w, H, .09), (x0 + w / 2, 0, x0 + w / 2, H * .62, .03), (x0, H * .62, x0 + w, H * .62, .035), (x0, H * .31, x0 + w, H * .31, .022)]
        return s + [(0, 0, W, 0, .07)]

    BK = [('kopf', .085, .075, ['blau', 'gruen']), ('brett', .05, .02, 'gelb'), ('kopf', .10, .09, ['rot', 'gruen', 'blau']), ('brett', .045, .03, 'weiss')]
    LOT = [BLAU, ROT, GRUEN]

    # Rabsel: die ganze Feldbreite aus bemaltem Holz, tritt vor die Wand, drei Lichter mit Kleebogen
    BW, BH, Z0, YL = 3.0, 2.9, .17, 1.88                                       # YL = Oberkante der Lichter; ab 2.02 sitzt das Traufgesims davor (Rabsel gibt es nur im obersten Geschoss)
    b = K.teil('og_rabsel', 'og', voll=1, breite=BW, familie='rabsel', gewicht=3, bis=2)
    x0, x1 = -BW / 2, BW / 2
    t = Tafel(BW, BH, HB, 300)                                                 # ein Bild für alle ebenen Flächen dieses Teils
    t.lotos(0, .0, BW, .13, 20, LOT, kopf=-1)
    for i in range(3):    # Brüstungsfelder: Wolken und Blüten auf Kreidegrund
        xa = i * 1.0 + .05; t.feld(xa, .16, xa + .90, .70, SCHW); t.feld(xa + .02, .18, xa + .88, .68, (.33, .05, .03) if i != 1 else (.04, .13, .25)); t.rahmen(xa + .05, .21, xa + .85, .65, .018, GELB)
        t.bluete(xa + .45, .43, .155, ROT if i == 1 else BLAU, GELB, WEISS, n=8)
        for s in (-1, 1):
            t.ranke(min(xa + .45 + s * .17, xa + .45 + s * .37), .33, max(xa + .45 + s * .17, xa + .45 + s * .37), .53, CR, GRUEN, 1)
    t.feld(0, .70, BW, .80, SCHW); t.zacken(0, .715, BW, .785, 30, GRUEN, GELB)
    t.feld(0, YL, BW, YL + .14, SCHW); t.lotos(0, YL + .01, BW, YL + .13, 22, [ROT, GRUEN, BLAU])
    p = t.sichere('rabsel'); feld = (x0, 0, x1, BH)
    S.bild('rabsel', feld, p, dichte=1., rau=.6, schmutz=.35, streifen=.25)
    wq = lambda b, xa, ya, xb, yb, z, m: b.viereck((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)
    b.quader(x0, 0, 0, x1, .13, Z0 + .06, 'rabsel', ohne='hlr'); wq(b, x0, .13, x1, .70, Z0, 'rabsel'); b.quader(x0, .70, Z0 - .12, x1, .80, Z0 + .05, 'rabsel', ohne='hlr')
    licht = [(x0 + i * 1.0 + .05, x0 + i * 1.0 + .95) for i in range(3)]
    S.bild('rabsel_b', (x0, .80, x1, YL), brettbild('rabsel_b', BW, YL - .80, [(q[0] - x0, q[1] - x0, .64, YL - .80, .10) for q in licht]), dichte=1., rau=.6, schmutz=.35)
    S.bild('rabsel_g', (x0, .80, x1, YL), None, glasbild=gitterbild('rabsel_g', BW, YL - .80, fluegel(3, BW, YL - .80, None), [(.12, 0, .45, .66), (1.55, 0, 1.88, .66), (2.12, 0, 2.88, .34)]), holz=(.34, .13, .04))
    for q in licht:
        bogenbrett(b, q[0], q[1], .80, 1.44, YL, .10, Z0 - .02, 'rabsel_b', 'rabsel_g', Z0 - .13)
    for i in range(4):
        x = x0 + i * 1.0; b.quader(max(x0, x - .05), .80, Z0 - .02, min(x1, x + .05), YL, Z0 + .035, 'orange', ohne='hou')
    b.quader(x0, YL, Z0 - .02, x1, YL + .14, Z0 + .03, 'rabsel', ohne='hlr')
    b.viereck((x0, YL + .14, Z0 - .02), (x1, YL + .14, Z0 - .02), (x1, BH, Z0 - .02), (x0, BH, Z0 - .02), 'schwarz')   # verdeckt, hält nur das Maß des Geschosses
    for x, s in ((x0, -1), (x1, 1)):                                          # Wangen: am Ende der Reihe sieht man die Tiefe des Erkers
        p_ = [(x, 0, Z0), (x, 0, 0), (x, BH, 0), (x, BH, Z0)]; b.viereck(*(p_ if s > 0 else p_[::-1]), 'orange')

    def bhu_fenster(name, n, wl, H, yk, vorhang, **meta):
        """Einzelfenster: n Lichter mit Kleebogen in bemaltem Rahmen, darüber der Kranz aus Balkenköpfen"""
        W = n * wl; L = bogen('gerade', -W / 2, W / 2, 0, H)
        b = K.teil(name, 'og', loch=L, sitz=.98, **meta)
        b.zug([(.075, 0), (.075, .075), (0, .075), (0, -.10)], L, 'orange')
        S.bild('b_' + name, (-W / 2, 0, W / 2, H), brettbild('b_' + name, W, H, [(i * wl, (i + 1) * wl, yk, H, .085) for i in range(n)]), rau=.6, schmutz=.35)
        S.bild('g_' + name, (-W / 2, 0, W / 2, H), None, glasbild=gitterbild('g_' + name, W, H, fluegel(n, W, H, None), vorhang), holz=(.34, .13, .04))
        for i in range(n):
            bogenbrett(b, -W / 2 + i * wl, -W / 2 + (i + 1) * wl, 0, yk, H, .085, .015, 'b_' + name, 'g_' + name, -.09)
        t = Tafel(W + .30, .11, SCHW, 320); t.lotos(0, .008, W + .30, .102, round((W + .3) / .14), LOT, kopf=-1); S.bild('l_' + name, (-W / 2 - .15, -.11, W / 2 + .15, 0), t.sichere('l_' + name), rau=.6)
        b.quader(-W / 2 - .15, -.11, 0, W / 2 + .15, 0, .12, 'l_' + name, ohne='h')
        S.kranz(b, -W / 2 - .08, W / 2 + .08, H + .075, .06, BK, ab=.23, ueber=.55, hinten='schwarz')
        return b
    bhu_fenster('og_bhu', 1, .92, 1.22, .72, [(.1, 0, .45, .7)], familie='bhu', gewicht=3)
    bhu_fenster('og_bhu_zwei', 2, .82, 1.22, .74, [(.1, 0, .4, .72), (1.2, 0, 1.54, .72)], familie='bhu', gewicht=3, breit=1)

    bhu_fenster('og_bhu_klein', 1, .84, .80, .40, [(.1, 0, .74, .3)], familie='bhu', gewicht=1)

    WB, HB_ = 1.2, 1.86
    LB = bogen('gerade', -WB / 2, WB / 2, 0, HB_)

    def bhu_tuer(name, blatt, pfad, gewicht):
        """Haustür: hohe Schwelle, bemalter Rahmen, zwei Stufen"""
        b = K.teil(name, 'eg', art='tuer', loch=LB, sitz=.17, gewicht=gewicht, boden=1, seite=.755); S.tief.add(name)
        b.zug([(.14, 0), (.14, .08), (.02, .08), (0, .05), (0, -.16)], LB, 'orange')
        S.bild(blatt, (-WB / 2, 0, WB / 2, HB_), pfad, rau=.6); b.scheibe(LB, -.15, blatt)
        S.kranz(b, -WB / 2 - .16, WB / 2 + .16, HB_ + .14, .05, BK, ab=.23, ueber=.55, hinten='schwarz')
        for i in range(2):
            b.quader(-.74, -.17, 0, .74, -.17 + .085 * (i + 1), .62 - .30 * i, 'quader', ohne='hu')
    t = Tafel(WB, HB_, (.24, .085, .03), 300)
    for i in range(1, 8):
        t.feld(WB * i / 8 - .003, 0, WB * i / 8 + .003, HB_, (.03, .01, .006))
    t.feld(WB / 2 - .01, 0, WB / 2 + .01, HB_, SCHW); t.rahmen(0, 0, WB, HB_, .05, ROT); t.rahmen(.05, .05, WB - .05, HB_ - .05, .012, GELB)
    for s in (.27, .73):
        t.bluete(WB * s, HB_ * .70, .15, ROT, GELB, WEISS, n=8); t.kreis(WB * s, 1.0, .055, (.62, .42, .12)); t.kreis(WB * s, 1.0, .035, (.16, .06, .03))
    bhu_tuer('eg_bhu_tuer', 'tuer_bhu', t.sichere('tuer_bhu'), 1)
    bhu_tuer('eg_bhu_tuer_alt', 'tuer_bhu_alt', bohlen('tuer_bhu_alt', WB, HB_, (.17, .085, .04), saat=9, n=5), 1)
    t = Tafel(WB, HB_, (.03, .11, .09), 300)                                  # grün gestrichen, vier Füllungen mit gemalten Blüten
    for x0 in (0, WB / 2):
        t.rahmen(x0, 0, x0 + WB / 2, HB_, .05, (.32, .10, .03)); t.rahmen(x0 + .05, .05, x0 + WB / 2 - .05, HB_ - .05, .012, GELB)
        for y0, y1 in ((.12, .78), (.90, HB_ - .12)):
            t.feld(x0 + .10, y0, x0 + WB / 2 - .10, y1, (.36, .05, .03)); t.rahmen(x0 + .10, y0, x0 + WB / 2 - .10, y1, .014, GELB); t.bluete(x0 + WB / 4, (y0 + y1) / 2, .13, BLAU, GELB, WEISS, n=8)
    t.feld(WB / 2 - .008, 0, WB / 2 + .008, HB_, SCHW); t.kreis(WB / 2 - .06, .84, .03, (.62, .42, .12))
    bhu_tuer('eg_bhu_tuer_bunt', 'tuer_bhu_bunt', t.sichere('tuer_bhu_bunt'), 1)

    # Traufe Bhutans: gemalter Lotosbalken, Balkenköpfe, darüber der offene dunkle Dachboden auf Pfosten und die Pfette. Alles bleibt unter der Dachschräge
    b = K.teil('sims_bhu', 'sims', breite=2.4)
    t = Tafel(2.4, .14, SCHW, 320); t.lotos(0, .01, 2.4, .13, 18, LOT); S.bild('fries_bhu', (0, -.92, 2.4, -.78), t.sichere('fries_bhu'), rau=.6)
    b.quader(0, -.92, 0, 2.4, -.78, .25, 'fries_bhu', ohne='hlro')
    y, z = S.kranz(b, 0, 2.4, -.78, .25, [('kopf', .11, .10, ['blau', 'gruen', 'rot']), ('brett', .05, .02, 'gelb')], ab=.265, lauf=True, hinten='schwarz')
    b.viereck((0, y, .27), (2.4, y, .27), (2.4, -.30, .27), (0, -.30, .27), 'dunkel')
    for x in (.3, .9, 1.5, 2.1):
        b.quader(x - .055, y, .27, x + .055, -.30, .36, 'orange', ohne='hou')
    b.quader(0, -.30, .16, 2.4, -.16, .43, 'orange', ohne='hlr')
    for i in range(4):
        S.kopf(b, .3 + i * .6, -.29, .10, .43, .57, 'holz_d', w=.09)

    b = K.teil('dach_chili', 'dach', art='liegend', neigung=17, gewicht=1, nur='schraeg')   # rote Chilischoten trocknen auf dem Blech
    k = K._neu('chili', None, .55); f = k.rauschen(34, 3, .7, sx=1, sz=.35); k.fertig(k.mix(k.spanne(f, .30, .62), (.045, .004, .003), (.36, .024, .010)), .55, k.relief(f, 1., .05))
    tn = math.tan(R(17)); yy = lambda z, h=0.: -z * tn + h; rz = random.Random(3); N = 12
    rd = [(1.25 * (1 + .12 * rz.random()) * math.cos(2 * math.pi * i / N), .8 * (1 + .14 * rz.random()) * math.sin(2 * math.pi * i / N)) for i in range(N)]
    for i in range(N):
        (xa, za), (xb, zb) = rd[i], rd[(i + 1) % N]
        b.viereck((xb, yy(zb, .01), zb), (xa, yy(za, .01), za), (xa * .86, yy(za * .86, .075), za * .86), (xb * .86, yy(zb * .86, .075), zb * .86), 'chili')
    b.flaeche([(x * .86, yy(z * .86, .075), z * .86) for x, z in rd[::-1]], 'chili')

    # ---------- Trekkingdörfer ----------
    def lodge_fenster(name, W, H, n, vorhang, blumen=(), **meta):
        """Gestrichenes Holzfenster mit breiten Blendbrettern, Steinsturz und Steinbank"""
        L = bogen('gerade', -W / 2, W / 2, 0, H)
        b = K.teil(name, 'og', loch=L, sitz=.90, **meta)
        b.zug([(.085, 0), (.085, .035), (0, .035), (0, -.13)], L, 'lack')
        s = [(W * i / n, 0, W * i / n, H, .085) for i in range(n + 1)] + [(0, 0, W, 0, .09), (0, H, W, H, .09), (0, H * .68, W, H * .68, .05)]
        S.bild('g_' + name, (-W / 2, 0, W / 2, H), None, glasbild=gitterbild('g_' + name, W, H, [], vorhang), holz=(.2, .1, .05), dichte=.6)
        b.scheibe(L, -.12, 'g_' + name)
        b.zug([(0, -.07), (-.05, -.07), (-.05, -.12)], L, 'lack')
        for i in range(1, n):
            x = -W / 2 + W * i / n; b.quader(x - .042, .05, -.12, x + .042, H - .05, -.07, 'lack', ohne='hou')
        for y in (H * .68,) + ((H * .34,) if n > 3 else ()):
            b.quader(-W / 2 + .05, y - .02, -.12, W / 2 - .05, y + .02, -.085, 'lack', ohne='hlr')
        b.quader(-W / 2 - .22, H + .085, 0, W / 2 + .22, H + .235, .045, 'quader', ohne='h'); b.quader(-W / 2 - .16, -.145, 0, W / 2 + .16, -.085, .12, 'schiefer', ohne='h')
        if blumen:
            S.blumen(b, blumen, -.085, .06)
        return b
    lodge_fenster('og_lodge', 1.38, 1.12, 3, [(.05, .05, .42, 1.1), (.98, .05, 1.35, 1.1)], familie='lodge', gewicht=4)
    lodge_fenster('og_lodge_zwei', .98, 1.12, 2, [(.05, .05, .95, .60)], blumen=(-.30, .14), familie='lodge', gewicht=3)
    lodge_fenster('og_lodge_klein', .94, .72, 2, [(.05, .05, .89, .42)], familie='lodge', gewicht=1)
    lodge_fenster('og_lodge_reihe', 2.45, 1.12, 5, [(.05, .6, 2.4, 1.12)], familie='stube', gewicht=1, breit=1)

    WL, HL = 1.12, 1.86
    LL = bogen('gerade', -WL / 2, WL / 2, 0, HL)
    t = Tafel(.62, 1.42, (.68, .66, .60), 300); t.rahmen(0, 0, .62, 1.42, .06, BLAU); t.rahmen(.06, .06, .56, 1.36, .015, ROT)
    for i in range(4):                                                                       # Knoten: verflochtene Rauten
        o_ = .055 * (i - 1.5); t.strich(.31 - .15 + o_, .75 - o_, .31 + o_, .90 - o_, .022, BLAU); t.strich(.31 + .15 - o_, .75 - o_, .31 - o_, .90 - o_, .022, BLAU)
        t.strich(.31 - .15 + o_, .75 + o_, .31 + o_, .60 + o_, .022, BLAU); t.strich(.31 + .15 - o_, .75 + o_, .31 - o_, .60 + o_, .022, BLAU)
    t.a *= (.80 + .20 * np.cos(2 * math.pi * t.X / .155 + 1))[:, :, None]
    S.bild('vorhang', (-WL / 2 + .02, .12, -WL / 2 + .64, 1.54), t.sichere('vorhang'), rau=.9, dichte=.8)

    def lodge_tuer(name, blatt, vorhang, gewicht):
        """gestrichene Tür mit Oberlicht; vorhang: davor halb das Türtuch mit dem endlosen Knoten. Oder eine schlichte Brettertür"""
        b = K.teil(name, 'eg', art='tuer', loch=LL, sitz=.08, gewicht=gewicht, boden=1)
        b.zug([(.10, 0), (.10, .04), (0, .04), (0, -.16)], LL, 'lack')
        if blatt == 'lack':
            b.scheibe([(-WL / 2, 0), (WL / 2, 0), (WL / 2, 1.54), (-WL / 2, 1.54)], -.15, 'lack'); b.scheibe([(-WL / 2, 1.54), (WL / 2, 1.54), (WL / 2, HL), (-WL / 2, HL)], -.15, 'glas')
            b.quader(-WL / 2, 1.52, -.15, WL / 2, 1.58, -.10, 'lack', ohne='hlr'); b.quader(-.012, 0, -.15, .012, 1.52, -.135, 'dunkel', ohne='hou')
            for x in (-WL / 4, WL / 4):
                b.quader(x - .19, .12, -.15, x + .19, .64, -.132, 'lack', ohne='h'); b.quader(x - .19, .76, -.15, x + .19, 1.42, -.132, 'lack' if vorhang else 'glas', ohne='h')
        else:
            b.scheibe(LL, -.15, blatt)
        if vorhang:
            b.viereck((-WL / 2 + .02, .12, -.05), (-WL / 2 + .62, .14, -.02), (-WL / 2 + .64, 1.54, -.08), (-WL / 2 + .02, 1.54, -.08), 'vorhang')
        b.quader(-WL / 2 - .24, HL + .10, 0, WL / 2 + .24, HL + .27, .05, 'quader', ohne='h')
        b.quader(-WL / 2 - .10, -.08, 0, WL / 2 + .10, 0, .36, 'quader', ohne='hu')
    S.bild('tuer_brett', (-WL / 2, 0, WL / 2, HL), bohlen('tuer_brett', WL, HL, (.21, .15, .10), saat=3, n=6), rau=.7)
    lodge_tuer('eg_lodge_tuer', 'lack', True, 1); lodge_tuer('eg_lodge_tuer_glas', 'lack', False, 1); lodge_tuer('eg_lodge_tuer_alt', 'tuer_brett', False, .8)

    WA, HA = 2.1, 1.28
    LA = bogen('gerade', -WA / 2, WA / 2, 0, HA)

    def lodge_laden(name, schildname, wort, grund, schrift, art):
        """Verkaufsfenster: Klappladen nach oben gestellt, Theke mit Ware, Bank davor"""
        b = K.teil(name, 'eg', art='laden', loch=LA, sitz=.90, gewicht=1, breit=1); S.tief.add(name)
        b.zug([(.085, 0), (.085, .035), (0, .035), (0, -.14)], LA, 'lack'); b.zug([(0, -.14), (0, -.7)], LA, 'innen'); b.scheibe(LA, -.7, S.regal('l_w_' + art, art, (-WA / 2, -.45, WA / 2, HA), 5))
        b.quader(-WA / 2, -.06, -.5, WA / 2, 0, .26, 'holz_h', ohne='h')
        b.viereck((-WA / 2 + .1, .02, .22), (WA / 2 - .1, .02, .22), (WA / 2 - .1, .12, -.40), (-WA / 2 + .1, .12, -.40), S.auslage('l_a_' + art, art, (-WA / 2 + .1, .02, WA / 2 - .1, .12)))
        for x in (-.35, .35):
            b.quader(x - .04, 0, -.14, x + .04, HA, -.06, 'lack', ohne='hou')
        b.viereck((-WA / 2 + .03, HA - .08, .72), (WA / 2 - .03, HA - .08, .72), (WA / 2 - .03, HA + .06, .04), (-WA / 2 + .03, HA + .06, .04), 'blech_f'); b.viereck((WA / 2 - .03, HA - .085, .72), (-WA / 2 + .03, HA - .085, .72), (-WA / 2 + .03, HA + .053, .04), (WA / 2 - .03, HA + .053, .04), 'holz_h')
        for x in (-WA / 2 + .08, WA / 2 - .08):
            S.stange(b, (x, HA - .5, .03), (x, HA - .08, .68), .02, 'eisen')
        S.schild(schildname, wort, (-1.05, HA + .16, 1.05, HA + .56), grund, schrift); b.quader(-1.05, HA + .16, .02, 1.05, HA + .56, .06, schildname, ohne='h')
        if art == 'kram':
            S.sack(b, -.42, .40, .52, 'reis', -.92); S.sack(b, .06, .42, .44, 'linsen', -.92)
        elif art != 'berg':
            b.quader(-.78, -.47, .30, .78, -.42, .62, 'holz_h'); [b.quader(x - .04, -.95, .34, x + .04, -.47, .58, 'holz_h', ohne='uo') for x in (-.60, .60)]
    lodge_laden('eg_lodge_laden', 'schild_back', 3, (.60, .57, .48), (.33, .03, .02), 'back')
    lodge_laden('eg_lodge_laden_kram', 'schild_kram', 4, (.03, .20, .10), (.78, .76, .68), 'kram')
    lodge_laden('eg_lodge_laden_berg', 'schild_berg', 15, (.62, .42, .05), (.03, .03, .04), 'berg')
    lodge_laden('eg_lodge_laden_tee', 'schild_tee', 16, (.35, .04, .03), (.78, .74, .62), 'kueche')

    b = K.teil('sims_lodge', 'sims', breite=2.0)                                # Mauerlatte mit Balkenköpfen unter dem Blech
    b.quader(0, -.26, 0, 2.0, -.09, .05, 'holz_h', ohne='hlr')
    for i in range(3):
        S.kopf(b, .33 + i * .667, -.23, .11, .05, .22, 'holz_h', w=.10)

    b = K.teil('anbau_holz', 'anbau', platz='grenze', hoehe=0, anteil=.3, geschosse='eg')   # Brennholz an der Hauswand
    rz = random.Random(12); m = 7; hs = [.58 + .18 * rz.random() for _ in range(m + 1)]; o1, o2 = b._insel(), b._insel(); W2, D = .42, .40
    for i in range(m):
        xa, xb = -W2 + 2 * W2 * i / m, -W2 + 2 * W2 * (i + 1) / m
        b.viereck((xa, -.3, D), (xb, -.3, D), (xb, hs[i + 1], D - .03), (xa, hs[i], D - .03), 'holzstoss', [(o1 + xa, -.3), (o1 + xb, -.3), (o1 + xb, hs[i + 1]), (o1 + xa, hs[i])])
        b.viereck((xa, hs[i], D - .03), (xb, hs[i + 1], D - .03), (xb, hs[i + 1], 0), (xa, hs[i], 0), 'aeste', [(o2 + xa, 0), (o2 + xb, 0), (o2 + xb, D), (o2 + xa, D)])
    b.viereck((W2, -.3, D), (W2, -.3, 0), (W2, hs[-1], 0), (W2, hs[-1], D - .03), 'aeste'); b.viereck((-W2, -.3, 0), (-W2, -.3, D), (-W2, hs[0], D - .03), (-W2, hs[0], 0), 'aeste')
    b = K.teil('anbau_tafel', 'anbau', platz='mitte', hoehe=.12, anteil=.10, geschosse='og', fern=1)   # großes Schild der Herberge
    S.schild('schild_lodge', 2, (-1.2, 0, 1.2, .50), (.03, .13, .33), (.78, .77, .72)); b.quader(-1.2, 0, .02, 1.2, .50, .07, 'schild_lodge', ohne='h'); b.zug([(.04, .02), (.04, .09), (0, .09), (0, .07)], bogen('gerade', -1.2, 1.2, 0, .50), 'weiss')

    b = K.teil('dach_solar', 'dach', art='liegend', neigung=22, gewicht=1.5, nur='schraeg')   # Solartafeln flach auf dem Blech
    tn = math.tan(R(22)); f = lambda z, h: -z * tn + h
    for x in (-.55, .55):
        xa, xb, za, zb, h = x - .50, x + .50, -.75, .75, .09
        b.viereck((xa, f(zb, h), zb), (xb, f(zb, h), zb), (xb, f(za, h), za), (xa, f(za, h), za), 'solar')
        for p_ in (((xa, f(zb, 0), zb), (xb, f(zb, 0), zb), (xb, f(zb, h), zb), (xa, f(zb, h), zb)), ((xb, f(zb, 0), zb), (xb, f(za, 0), za), (xb, f(za, h), za), (xb, f(zb, h), zb)), ((xa, f(za, 0), za), (xa, f(zb, 0), zb), (xa, f(zb, h), zb), (xa, f(za, h), za))):
            b.viereck(*p_, 'eisen')
    b = K.teil('dach_leine', 'dach', gewicht=3, nur='schraeg')                    # Stange auf dem Dach, Fahnenleinen zu beiden Seiten
    S.stange(b, (0, -.4, 0), (0, 2.3, 0), .05, 'holz_d', n=4); S.kette(b, (0, 2.2, 0), (3.2, .35, 0), .35, 13, w=.21, h=.24); S.kette(b, (0, 2.2, 0), (-3.2, .35, 0), .35, 13, w=.21, h=.24, start=2)
    b = K.teil('dach_ofen', 'dach', art='kamin', gewicht=1.5, nur='schraeg')       # Ofenrohr mit Hut
    b.dreh([(.075, -.4), (.075, .78)], 0, 0, 8, 'rohr'); b.dreh([(.076, .78), (.076, 1.0)], 0, 0, 8, 'russ'); b.dreh([(.068, .985), (.0, .97)], 0, 0, 8, 'dunkel'); b.dreh([(.11, -.02), (.09, .05)], 0, 0, 8, 'rohr'); b.dreh([(.16, 1.06), (.0, 1.16)], 0, 0, 8, 'russ'); [S.stange(b, (x, .98, 0), (x, 1.08, 0), .015, 'eisen') for x in (-.06, .06)]

    # ---------- Kacheln ----------
    def kacheln():
        S.kachel('kalk', 'Plaster003', 1.0, hell=.86, relief=.5, eben=.4)                              # dick gekalkter rauer Putz
        S.kachel('lehm', 'clay_plaster', 1.3, hell=.62, eben=.6, relief=.6)                   # Lehmbewurf mit Stroh: unverputzte Häuser, Flachdächer
        S.kachel('stein', 'castle_wall_slates', 2.5, hell=.35, grau=.72, eben=.75, kontrast=.74, relief=.85)  # lagiger Bruchstein aus flachen Platten
        S.wellblech('blech')

    # ---------- Regeln ----------
    kalk = {'kachel': 'kalk', 'mauer': 'lehm', 'abplatzen': .12, 'feucht': .30, 'algen': 0, 'flecken': .34, 'laufspuren': .45}
    weiss = ['#f1ede3', '#ebe5d8', '#f4f1e9', '#e8dfcc', '#efe6d3']
    akz = ['#8a3524', '#6d2a1c', '#2f6166', '#9a6a26', '#3f5a86', '#7a2f24', '#4d3a26']
    anzug = {'anteil': 1, 'tiefe': -ANZUG, 'ab': 1, 'max': 6}
    tibet = {
        'feld': [2.45, 3.2], 'geschoss': GH, 'erdgeschoss': 3.3, 'rand': .62,
        'wand': {'name': 'kalk', **kalk, 'gewicht': 4, 'farben': weiss},
        'waende': [{'name': 'kalk_f', **kalk, 'abplatzen': .05, 'gewicht': 2.2, 'farben': weiss[:3] + ['#e6cf9c']},
                   {'name': 'lehm', 'kachel': 'kalk', 'abplatzen': 0, 'feucht': .3, 'algen': 0, 'flecken': .5, 'laufspuren': .4, 'gewicht': 1.3, 'farben': ['#b09877', '#a78d6b', '#b8a485', '#9f8767']}],
        'farben': {'wand': weiss, 'akzent': akz},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'lehm', 'farbe': '#d9c4a2', 'kamine': 1.2, 'attika': ATT},
        'haus': {'breite': [8, 15], 'traufsprung': .7}, 'vorkrag': anzug, 'hof': {'fenster': .5},
        'balkon': 0, 'edel': 0, 'band': 1, 'baender': 'alle', 'dg': 0, 'krone': .55, 'symmetrie': .45, 'tueren': {'abstand': 11, 'mitte': .6, 'wand': 2.8},
    }
    BAND = lambda b_: T(b_, kasten=[0, 0, 0, 2.0, HANG, 0], flach=None)       # flach=None: auf der flachen Fernstufe wäre die Schräge nur ein grauer Streifen
    ECKE = T('ecke_anzug', kasten=[0, 0, 0, 0, 3.0, 0], flach=None)
    ALS_EG = lambda name, sitz, gew: T(name, rolle='eg', art='fenster', sitz=sitz, gewicht=gew, familie=None, bis=None)
    bhutan = {
        'feld': [2.5, 3.5], 'geschoss': GH, 'erdgeschoss': 3.3, 'rand': .62,
        'wand': {'name': 'kalk', **kalk, 'abplatzen': .06, 'flecken': .28, 'farben': ['#f4f0e6', '#efe9db', '#f7f4ec', '#ece4d2', '#e9d9b8']},
        'farben': {'wand': weiss, 'akzent': ['#7a3a1c', '#8a4a20', '#6d2a1c', '#2f5f48']},
        'dach': {'form': 'sattel', 'neigung': 17, 'ueberstand': 1.35, 'ortgang': 1.25, 'kachel': 'blech', 'farben': ['#8f9a94', '#5f7f68', '#9a4b3a', '#a3a6a3', '#7d5a48', '#6f8d78', '#8a3f33'], 'kamine': .7},
        'haus': {'breite': [9, 16], 'traufsprung': .5}, 'vorkrag': anzug, 'hof': {'fenster': .5},
        'balkon': 0, 'edel': 0, 'band': 1, 'baender': 'alle', 'dg': .85, 'krone': 0, 'symmetrie': .7, 'tueren': {'abstand': 12, 'mitte': .8, 'wand': 3},
    }
    lodge = {
        'feld': [2.3, 3.2], 'geschoss': 2.65, 'erdgeschoss': 3.1, 'rand': .55,
        'wand': {'name': 'stein', 'kachel': 'stein', 'abplatzen': 0, 'feucht': .25, 'algen': .05, 'flecken': .22, 'laufspuren': .35, 'gewicht': 4, 'farben': ['#d2ccc2', '#c4c1ba', '#d6cdbf', '#b8b5af', '#c8c0b3']},
        'waende': [{'name': 'kalk', 'kachel': 'kalk', 'mauer': 'stein', 'abplatzen': .30, 'feucht': .35, 'algen': .05, 'flecken': .35, 'laufspuren': .5, 'gewicht': 1.4, 'farben': ['#efeae0', '#e8e0d0', '#f2eee6', '#e2c89a'], 'eg': 'stein', 'egAnteil': .55}],
        'farben': {'wand': weiss, 'akzent': ['#2f6ea8', '#2f7d5a', '#3a8fb5', '#8a3a2a', '#2a5a8a', '#4a8f6a', '#e8e4da', '#b5742a']},
        'dach': {'form': 'sattel', 'neigung': 22, 'ueberstand': .55, 'ortgang': .4, 'kachel': 'blech', 'farben': ['#3f78b8', '#3a8a5e', '#4a86bd', '#2f6a9e', '#5a9a76', '#9a4a3a', '#a9adaf', '#8c5f4a'], 'kamine': 1.3},
        'haus': {'breite': [8, 15], 'traufsprung': .5}, 'hof': {'fenster': .5}, 'brandwand': {'art': 'stein', 'farbe': '#cbc4b6'},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .4, 'tueren': {'abstand': 9, 'mitte': .5, 'wand': 2.6},
    }
    alle = {
        'himalaya': ([T('og_tib', gewicht=5), T('og_tib_b', gewicht=1.8), T('og_tib_breit'), T('og_tib_klein', gewicht=1.5), T('og_tib_klein', familie='tib_klein', gewicht=3.5, bis=2), T('eg_tib_tuer'), T('eg_tib_tuer_tuch'), T('eg_tib_tuer_alt'),
                      T('eg_tib_luke', gewicht=3), ALS_EG('og_tib', 1.02, 1.4), ALS_EG('og_tib_b', 1.02, .5), ALS_EG('og_tib_klein', 1.02, 2),
                      T('eg_laden_tib', gewicht=.55), T('eg_laden_tib_kram', gewicht=.55), T('eg_laden_tib_stoff', gewicht=.55), T('eg_laden_tib_ess', gewicht=.55), T('sims_tib', waende=['kalk', 'lehm']), T('sims_fries'),
                      BAND('sockel_anzug'), BAND('band_anzug'), ECKE, T('krone_reisig', waende=['kalk', 'lehm']), T('krone_fahnen'), T('dach_mast'), T('dach_heu', waende=['kalk', 'lehm'])], tibet, ['kalk', 'lehm']),
        'himalaya_bhutan': ([T('og_rabsel', gewicht=5), T('og_bhu'), T('og_bhu_zwei'), T('og_bhu_klein', gewicht=1.2), T('og_rabsel', rolle='dg', bis=None), T('eg_bhu_tuer'), T('eg_bhu_tuer_alt'), T('eg_bhu_tuer_bunt'),
                             ALS_EG('og_bhu', 1.0, 2), ALS_EG('og_bhu_klein', 1.0, 1.4), T('og_bhu_zwei', rolle='eg', art='fenster', sitz=1.0, gewicht=1.2, familie=None),
                             T('eg_laden_bhu', gewicht=.55), T('eg_laden_bhu_kunst', gewicht=.55), T('eg_laden_bhu_ess', gewicht=.55), T('eg_laden_bhu_arznei', gewicht=.4), T('sims_bhu'),
                             BAND('sockel_anzug'), BAND('band_anzug'), ECKE, T('dach_chili', gewicht=1), T('dach_leine', gewicht=1.2)], bhutan, ['kalk', 'lehm', 'blech']),
        'himalaya_lodge': ([T('og_lodge'), T('og_lodge_zwei'), T('og_lodge_reihe', familie='lodge', gewicht=1.6), T('og_lodge_klein', gewicht=1.4), T('eg_lodge_tuer'), T('eg_lodge_tuer_glas'), T('eg_lodge_tuer_alt'),
                            ALS_EG('og_lodge', .90, 2.4), ALS_EG('og_lodge_zwei', .90, 1.6), ALS_EG('og_lodge_klein', .90, 1.2), T('og_lodge_reihe', rolle='eg', art='fenster', gewicht=1.4, familie=None),
                            T('eg_lodge_laden', gewicht=.6), T('eg_lodge_laden_kram', gewicht=.6), T('eg_lodge_laden_berg', gewicht=.6), T('eg_lodge_laden_tee', gewicht=.6),
                            T('sims_lodge'), T('anbau_holz'), T('anbau_tafel'), T('dach_solar'), T('dach_leine'), T('dach_ofen')], lodge, ['stein', 'kalk', 'blech']),
    }
    S.schluss(kacheln, {lauf: alle[lauf]})


# ====================================================================== Tal: Kathmandutal, alt und neu
def tal():
    S = Satz('himalaya_newar'); K = S.K
    K.quellen['NotoSansDevanagari'] = {'id': 'NotoSansDevanagari', 'quelle': 'https://github.com/notofonts/devanagari', 'lizenz': 'SIL OFL 1.1 (liegt Blender bei; nur das gerenderte Schriftbild der Ladenschilder ist im Atlas)'}
    # ---------- Stoffe ----------
    K.foto('ziegel', 'Bricks094', 1.8, hoehe=.9, hell=.17, farbe=(1.12, .92, .84), schmutz=.5, var=.12, streifen=.3, relief=1.2, kante=.004, dreck=(.09, .06, .045), dichte=.6)
    K.foto('holz', 'Wood051', .8, hell=.075, farbe=(1.25, .95, .72), schmutz=.5, var=.2, streifen=.25, relief=.9, kante=.004, dreck=(.16, .13, .10), abrieb=.4, abriebfarbe=(.22, .16, .11), dichte=.75)
    K.foto('bretter', 'wood_planks_grey', 1.6, hell=.075, farbe=(1.25, .96, .74), schmutz=.5, var=.18, streifen=.3, relief=1., kante=.003, dreck=(.18, .14, .10), dichte=.55)
    K.foto('beton', 'Concrete034', 2.2, hell=.33, farbe=(1.03, 1., .95), schmutz=.6, var=.14, streifen=.6, relief=.6, kante=.006, dreck=(.12, .10, .08), dichte=.48)
    K.foto('putz', 'plastered_wall', 1.1, tint='wand', hell=.84, schmutz=.5, var=.08, streifen=.5, relief=.3, kante=.005, dreck=(.16, .13, .10), dichte=.32)
    K.foto('ziegeldach', 'clay_roof_tiles_03', 1.9, hell=.115, farbe=(1.22, .92, .74), schmutz=.6, var=.2, streifen=.2, relief=1.3, kante=0, dreck=(.05, .05, .03), dichte=.6)
    K.foto('rolltor', 'painted_metal_shutter', 2.0, tint='akzent', hell=.62, schmutz=.6, var=.14, streifen=.5, relief=1.4, kante=0, dreck=(.18, .12, .08), rau_fest=.5, dichte=.6)
    K.lack('lack', 'PaintedWood009C', 1.1, hell=.72, schmutz=.45, abrieb=.45, dichte=.66)
    K.farbton('rohr', (.52, .53, .54), rau=.35, schmutz=.4, var=.1, dichte=.4)
    K.glas('glas', vorhang=.6); K.eisen('eisen')
    K.farbton('dunkel', (.010, .008, .007), rau=.95, schmutz=0, var=0, dichte=.25)
    K.farbton('innen', (.08, .055, .04), rau=.9, schmutz=.3, var=.2, dichte=.25)
    K.farbton('rost', (.21, .10, .05), rau=.9, schmutz=.3, var=.3, dichte=.5)
    K.farbton('fass', (.028, .028, .032), rau=.42, schmutz=.45, var=.15, dichte=.45)
    K.farbton('seil', (.30, .26, .20), rau=.9, schmutz=.2, dichte=.3)
    K.farbton('ton', (.34, .15, .08), rau=.9, schmutz=.4, dichte=.5)
    S.pflanzen()
    K.farbton('gelbrot', (.45, .05, .03), rau=.8, schmutz=.3, var=.1, dichte=.6)
    K.farbton('blech_f', (.62, .62, .62), rau=.45, tint='akzent', schmutz=.5, var=.12, dichte=.6)
    S.stoffe({'t_rot': (.45, .05, .06), 't_gelb': (.68, .42, .06), 't_blau': (.06, .13, .34), 't_weiss': (.70, .69, .66), 't_gruen': (.06, .25, .14)})
    for n, f in (('f_blau', (.04, .14, .46)), ('f_weiss', (.74, .73, .69)), ('f_rot', (.52, .04, .035)), ('f_gruen', (.04, .30, .13)), ('f_gelb', (.74, .50, .05))):
        K.farbton(n, f, rau=.9, schmutz=.2, var=.25, dichte=.6)
    K.farbton('reis', (.62, .58, .48), rau=.95, schmutz=.2, var=.2, dichte=.5); K.farbton('linsen', (.42, .14, .04), rau=.95, schmutz=.2, var=.3, dichte=.5); S.stoffe({'jute': (.36, .28, .18)})
    K.farbton('messing', (.50, .32, .09), rau=.32, schmutz=.35, var=.15, dichte=.7)
    k = K._neu('roehren', None, .6)                                            # Warmwasser vom Dach: dunkle Glasröhren vor blankem Blech
    saege = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .085)), .5)); k.fertig(k.mix(k.spanne(saege, .16, .22), (.015, .02, .04), (.55, .57, .6)), k.spanne(saege, .16, .22, .12, .35), k.relief(saege, 1., .05))

    H1, H2, HT = (.105, .066, .042), (.034, .021, .014), (.006, .005, .004)     # Schnitzholz: Höhen, Flächen, Tiefen

    def schnitzband(t, x0, y0, x1, y1, art='x'):
        """Geschnitzte Leiste: Perlstab, Blattreihe, Wulst. art 'x' liegend, 'y' stehend"""
        if art == 'x':
            h = y1 - y0
            t.feld(x0, y0, x1, y1, H2); t.lotos(x0, y0 + h * .28, x1, y1 - h * .20, max(2, round((x1 - x0) / (h * .62))), [H1, H2], saum=H1); t.feld(x0, y1 - h * .16, x1, y1 - h * .05, H1); t.feld(x0, y1 - h * .20, x1, y1 - h * .16, HT)
            for i in range(int((x1 - x0) / (h * .24))):
                t.kreis(x0 + h * .24 * (i + .5), y0 + h * .13, h * .085, H1)
        else:
            w = x1 - x0
            t.feld(x0, y0, x1, y1, H2); t.feld(x0 + w * .08, y0, x0 + w * .20, y1, H1); t.feld(x1 - w * .20, y0, x1 - w * .08, y1, H1); t.feld(x0 + w * .22, y0, x0 + w * .27, y1, HT); t.feld(x1 - w * .27, y0, x1 - w * .22, y1, HT)
            n = max(1, round((y1 - y0) / (w * .8)))
            for i in range(n):
                cy = y0 + (y1 - y0) * (i + .5) / n; t.bluete(x0 + w / 2, cy, w * .24, H1, H1, HT, n=6, saum=HT)

    def rautengitter(t, x0, y0, x1, y1, s=.062):
        """Tikijhya: Gitter aus kleinen gekreuzten Leisten, dahinter Dunkel"""
        t.feld(x0, y0, x1, y1, HT)
        u, v = (t.X - x0 + t.Y - y0) / s, (t.X - x0 - t.Y + y0) / s
        inn = (t.X > x0) & (t.X < x1) & (t.Y > y0) & (t.Y < y1)
        d = np.maximum(.21 - np.abs(u % 1 - .5), .21 - np.abs(v % 1 - .5)) * s * .7
        t.auf(np.where(inn, d, -1.), H1); kn = .15 - np.hypot(u % 1 - .5, v % 1 - .5); t.auf(np.where(inn, kn * s, -1.), tuple(c * 1.5 for c in H1))

    def schwinge(b, s, x, y0, y1, aus, z, mat, oben=True):
        """Geschwungener Flügel, der vom Sturz (oben) oder von der Bank (unten) schräg an die Mauer läuft"""
        n = 4; h = y1 - y0
        kv = [(x + s * aus * (i / n) ** 1.7, y0 + h * (i / n)) if oben else (x + s * aus * (1 - i / n) ** 1.7, y0 + h * (i / n)) for i in range(n + 1)]
        P = [(x, y1)] + kv if oben else [(x, y0)] + kv
        P = [(px, py, z) for px, py in P]
        # Umlauf prüfen: von vorn gegen den Uhrzeigersinn
        A = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
        P = P if A > 0 else P[::-1]
        b.flaeche(P, mat)
        for (xa, ya), (xb, yb) in zip(kv, kv[1:]):
            q = [(xa, ya, 0), (xb, yb, 0), (xb, yb, z), (xa, ya, z)]
            b.viereck(*(q if (s > 0) else q[::-1]), 'holz')

    def newar_fenster(name, W, H, sitz, gitter=.062, blind=False, **meta):
        """Geschnitztes Fenster: Gitter in dreifach gestuftem Rahmen, Sturz und Bank ragen weit in die Mauer hinaus, an den Enden geschwungene Flügel"""
        b = K.teil(name, 'og', sitz=sitz, **meta)
        rb, A = .16, .30                                                         # Rahmenbreite, Überstand von Sturz und Bank
        X, yu, yo = W / 2 + rb, -.17, H + .17
        t = Tafel(2 * X + 2 * A, yo + .15 - yu + .15, H2, 380); ox, oy = X + A, -(yu - .15)
        gx, gy = lambda x: x + ox, lambda y: y + oy
        schnitzband(t, 0, gy(yu - .15), 2 * ox, gy(yu)); schnitzband(t, 0, gy(yo), 2 * ox, gy(yo + .15))
        schnitzband(t, gx(-X), gy(0), gx(-W / 2), gy(H), 'y'); schnitzband(t, gx(W / 2), gy(0), gx(X), gy(H), 'y'); schnitzband(t, gx(-X), gy(H), gx(X), gy(yo)); schnitzband(t, gx(-X), gy(yu), gx(X), gy(0))
        rautengitter(t, gx(-W / 2), gy(0), gx(W / 2), gy(H), gitter)
        t.rahmen(gx(-W / 2), gy(0), gx(W / 2), gy(H), .02, H1)
        n = 's_' + name; S.bild(n, (-ox, yu - .15, ox, yo + .15), t.sichere(n), rau=.72, schmutz=.35, relief=.035, dichte=1.)
        L = bogen('gerade', -W / 2, W / 2, 0, H)
        b.scheibe(L, .015, n); b.zug([(rb, 0), (rb, .07), (.02, .07), (0, .015)], L, n)
        b.quader(-X - A, yo, 0, X + A, yo + .15, .13, n, ohne='h'); b.quader(-X - A * .8, yu - .15, 0, X + A * .8, yu, .15, n, ohne='h')
        for s in (-1, 1):
            schwinge(b, s, s * X, yo - .42, yo, A * .92, .06, 'holz', True); schwinge(b, s, s * X, yu, yu + .34, A * .72, .06, 'holz', False)
        return b

    # ---------- Alte Häuser ----------
    newar_fenster('og_tiki', .82, 1.00, .90, familie='newar', gewicht=4, oben=1.02)
    newar_fenster('og_tiki_klein', .52, .60, .94, gitter=.055, familie='newar', gewicht=2.4, oben=.62)

    # San Jhya: dreiteiliges Prunkfenster, neigt sich vor die Fassade; auf Konsolen, darüber ein eigenes Dach aus kleinen Ziegeln
    b = K.teil('og_sanjhya', 'og', sitz=.60, gewicht=1, edel=1, breit=1, oben=1.28, breite=2.2)
    SW, SH, zu, zo = 1.85, 1.22, .16, .42
    t = Tafel(SW, SH + .30, H2, 360); schnitzband(t, 0, 0, SW, .15)
    for i in range(3):
        xa = .04 + i * (SW - .08) / 3; w = (SW - .08) / 3
        schnitzband(t, xa, .15, xa + .11, SH + .15, 'y'); schnitzband(t, xa + w - .11, .15, xa + w, SH + .15, 'y'); rautengitter(t, xa + .11, .15, xa + w - .11, SH + .15, .058)
        cx, r_ = xa + w / 2, w / 2 - .11                                                  # geschnitzter Zackenbogen über jedem Licht
        d = np.hypot(t.X - cx, (t.Y - SH + .13) * .9); m = (t.X > xa + .11) & (t.X < xa + w - .11) & (t.Y > SH - .13) & (t.Y < SH + .15)
        t.auf(np.where(m, d - r_ * (.86 + .08 * np.cos(9 * np.arctan2(t.Y - SH + .13, t.X - cx))), -1.), H2); t.auf(np.where(m, .012 - np.abs(d - r_ * .92), -1.), H1)
    schnitzband(t, 0, SH + .15, SW, SH + .30)
    k = K._neu('sanjhya', None, 1.)
    u = k.math('DIVIDE', k.plus(k.x, SW / 2), SW); v = k.math('DIVIDE', k.plus(k.y, .15), SH + .30); tx = k.n('ShaderNodeTexImage', extension='EXTEND'); tx.image = bpy.data.images.load(t.sichere('sanjhya')); k.setze(tx.inputs[0], k.vek(u, v, 0.))
    c, r, nrm = K._altern(k, tx.outputs[0], .72, .35, .12, .3, 0, STAUB, .003, 0, None); k.fertig(c, r, k.relief(k.grau(tx.outputs[0]), 1., .035, nrm))
    zz = lambda y: zu + (zo - zu) * (y + .15) / (SH + .30)
    b.viereck((-SW / 2, -.15, zz(-.15)), (SW / 2, -.15, zz(-.15)), (SW / 2, SH + .15, zz(SH + .15)), (-SW / 2, SH + .15, zz(SH + .15)), 'sanjhya')
    for s in (-1, 1):
        p_ = [(s * SW / 2, -.15, zu), (s * SW / 2, -.15, 0), (s * SW / 2, SH + .15, 0), (s * SW / 2, SH + .15, zo)]; b.viereck(*(p_ if s > 0 else p_[::-1]), 'holz')
    for i in range(4):
        x = -SW / 2 + .04 + i * (SW - .08) / 3; S.stange(b, (x, -.12, zz(-.12) + .02), (x, SH + .15, zz(SH + .15) + .02), .07, 'holz', n=4)
    b.quader(-SW / 2 - .22, -.30, 0, SW / 2 + .22, -.15, zu + .10, 'holz', ohne='h')
    for i in range(5):
        S.kopf(b, -SW / 2 + .1 + i * (SW - .2) / 4, -.42, .12, 0, zu + .02, 'holz', w=.10)
    ye, yh, ze = SH + .17, SH + .55, zo + .34
    b.viereck((-SW / 2 - .30, ye, ze), (SW / 2 + .30, ye, ze), (SW / 2 + .16, yh, 0), (-SW / 2 - .16, yh, 0), 'ziegeldach'); b.viereck((SW / 2 + .30, ye - .05, ze), (-SW / 2 - .30, ye - .05, ze), (-SW / 2 - .16, yh - .05, 0), (SW / 2 + .16, yh - .05, 0), 'bretter')
    b.viereck((-SW / 2 - .30, ye - .05, ze), (SW / 2 + .30, ye - .05, ze), (SW / 2 + .30, ye, ze), (-SW / 2 - .30, ye, ze), 'ziegeldach')
    for s in (-1, 1):
        p_ = [(s * (SW / 2 + .30), ye - .05, ze), (s * (SW / 2 + .16), yh - .05, 0), (s * (SW / 2 + .16), yh, 0), (s * (SW / 2 + .30), ye, ze)]; b.viereck(*(p_ if s > 0 else p_[::-1]), 'ziegeldach')

    # Laden: Zwillingssäulen mit geschnitzten Sattelhölzern unter schwerem Sturz; offen mit Ware oder mit Klappläden geschlossen
    WL, HL = 2.1, 2.05
    LL = bogen('gerade', -WL / 2, WL / 2, 0, HL)
    t = Tafel(WL + .4, .26, H2, 380); schnitzband(t, 0, 0, WL + .4, .13); schnitzband(t, 0, .13, WL + .4, .26); S.bild('sturz', (-WL / 2 - .20, HL, WL / 2 + .20, HL + .26), t.sichere('sturz'), rau=.72, relief=.03, schmutz=.35)

    ts = Tafel(.62, HL, H2, 380)                                                   # Säule mit Sattelholz, einmal gemalt, zweimal je Front gesetzt
    ts.feld(0, 0, .62, HL, HT); schnitzband(ts, .24, .20, .38, HL - .16, 'y'); ts.feld(.21, 0, .41, .20, H2); ts.rahmen(.21, 0, .41, .20, .02, H1); schnitzband(ts, 0, HL - .17, .62, HL); saeule = ts.sichere('saeule')

    def newar_laden(name, offen, gewicht, art='', wort=0, grund=None, schrift=None):
        b = K.teil(name, 'eg', art='laden', loch=LL, sitz=.10, gewicht=gewicht, boden=1, breit=1, breite=2.45); S.tief.add(name)
        b.zug([(0, 0), (0, -.32)], LL, 'ziegel'); b.quader(-WL / 2 - .20, HL, -.30, WL / 2 + .20, HL + .26, .09, 'sturz', ohne='h')
        b.quader(-WL / 2 - .1, -.10, 0, WL / 2 + .1, 0, .34, 'beton', ohne='hu')
        for i, x in enumerate((-WL / 6, WL / 6)):
            m_ = 'saeule_%d' % i; S.bild(m_, (x - .31, 0, x + .31, HL), saeule, rau=.72, relief=.03, schmutz=.35)
            b.quader(x - .10, 0, -.20, x + .10, .20, 0, m_, ohne='hu'); b.quader(x - .07, .20, -.17, x + .07, HL - .16, -.03, m_, ohne='hou'); b.quader(x - .31, HL - .17, -.18, x + .31, HL, -.01, m_, ohne='ho')
        zt = -.30
        for i in range(3):    # drei Öffnungen: Klappläden aus schmalen Brettern
            xa, xb = -WL / 2 + i * WL / 3, -WL / 2 + (i + 1) * WL / 3
            if not offen or i == 0:
                for j in range(4):
                    x0, x1 = xa + (xb - xa) * j / 4, xa + (xb - xa) * (j + 1) / 4; b.quader(x0 + .004, .05, zt, x1 - .004, HL - .02, zt + .03 + .015 * (j % 2), 'bretter', ohne='hou')
                b.quader(xa, .95, zt, xb, 1.03, zt + .065, 'holz', ohne='hlr'); b.quader(xa, 0, zt - .02, xb, .06, zt + .08, 'holz', ohne='hlr')
        if not offen:
            b.scheibe(LL, zt - .01, 'dunkel'); return b
        b.zug([(0, -.32), (0, -1.0)], LL, 'innen'); b.scheibe(LL, -1.0, S.regal('n_w_' + art, art, (-WL / 2, 0, WL / 2, HL), 7)); xo = -WL / 6
        b.quader(xo + .12, 0, -.75, WL / 2 - .08, .62, -.12, 'bretter', ohne='hu'); b.viereck((xo + .14, .625, -.14), (WL / 2 - .10, .625, -.14), (WL / 2 - .10, .74, -.73), (xo + .14, .74, -.73), S.auslage('n_a_' + art, art, (xo + .14, .625, WL / 2 - .10, .74)))
        if art == 'stoff':                                                      # Stoffe hängen unter dem Sturz
            for i, (x, m_) in enumerate(((-.16, 't_rot'), (.08, 't_gelb'), (.58, 't_blau'), (.84, 't_gruen'))):
                S.tuch(b, ((x - .10, HL - .95 + .1 * (i % 2), -.10), (x + .10, HL - .92 + .1 * (i % 2), -.09), (x + .10, HL - .22, -.10), (x - .10, HL - .22, -.10)), m_)
        elif art == 'messing':
            for x, r_ in ((-.10, .10), (.14, .075), (.78, .12)):
                b.dreh([(r_ * .6, 0), (r_, r_ * .7), (r_ * .85, r_ * 1.5), (r_ * .35, r_ * 2.), (r_ * .5, r_ * 2.5), (0, r_ * 2.9)], x, -.36, 8, 'messing', y0=.66)
        elif art == 'kram':
            S.sack(b, -.14, .10, .52, 'reis'); S.sack(b, .78, .12, .44, 'linsen')
        if wort:                                                                # Blechschild vor dem Sturz
            sn = 'schild_' + name; S.schild(sn, wort, (-.86, HL - .05, .86, HL + .30), grund, schrift); b.quader(-.86, HL - .05, .10, .86, HL + .30, .13, sn, ohne='h')
        return b
    newar_laden('eg_newar_offen', True, 1, 'stoff', 7, (.03, .12, .32), (.78, .76, .70)); newar_laden('eg_newar_messing', True, 1, 'messing'); newar_laden('eg_newar_kram', True, 1, 'kram', 6, (.55, .05, .035), (.80, .78, .70))
    newar_laden('eg_newar_gemuese', True, 1, 'gemuese', 17, (.62, .44, .08), (.05, .16, .05)); newar_laden('eg_newar_zu', False, 1)

    WT, HTT = .86, 1.72
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HTT)
    t = Tafel(WT + 1.0, HTT + .38, H2, 380); ox = WT / 2 + .5
    schnitzband(t, 0, HTT + .20, WT + 1.0, HTT + .38); schnitzband(t, ox - WT / 2 - .17, 0, ox - WT / 2, HTT, 'y'); schnitzband(t, ox + WT / 2, 0, ox + WT / 2 + .17, HTT, 'y'); schnitzband(t, ox - WT / 2 - .17, HTT, ox + WT / 2 + .17, HTT + .20)
    S.bild('tuer_rahmen', (-ox, 0, ox, HTT + .38), t.sichere('tuer_rahmen'), rau=.72, relief=.035, schmutz=.35)

    def newar_tuer(name, blatt, gewicht):
        """niedrige Haustür, Rahmen wie bei den Fenstern, Schwelle; Blatt aus Brettern, geschnitzt oder gestrichen"""
        b = K.teil(name, 'eg', art='tuer', loch=LT, sitz=.14, gewicht=gewicht, boden=1)
        b.zug([(.17, 0), (.17, .06), (.02, .06), (0, .02), (0, -.20)], LT, 'tuer_rahmen'); b.quader(-ox, HTT + .20, 0, ox, HTT + .38, .12, 'tuer_rahmen', ohne='h')
        for s in (-1, 1):
            schwinge(b, s, s * (WT / 2 + .17), HTT - .22, HTT + .20, .30, .05, 'holz', True)
        b.scheibe(LT, -.18, blatt)
        if blatt != 'tuer_geschnitzt':
            for y in (.30, 1.30):
                b.quader(-WT / 2, y, -.18, WT / 2, y + .09, -.15, 'holz' if blatt == 'bretter' else blatt, ohne='hlr')
        b.quader(-.012, 0, -.18, .012, HTT, -.165, 'dunkel', ohne='hou')
        b.quader(-WT / 2 - .26, -.14, 0, WT / 2 + .26, 0, .30, 'beton', ohne='hu')
    t = Tafel(WT, HTT, H2, 380)                                                  # zwei Flügel mit geschnitzten Füllungen, oben die gemalten Augen
    for x0 in (0, WT / 2):
        t.rahmen(x0 + .01, .01, x0 + WT / 2 - .01, HTT - .01, .05, H1)
        for y0, y1 in ((.10, .52), (.60, 1.02)):
            t.feld(x0 + .08, y0, x0 + WT / 2 - .08, y1, HT); t.rahmen(x0 + .08, y0, x0 + WT / 2 - .08, y1, .02, H1); t.bluete(x0 + WT / 4, (y0 + y1) / 2, .11, H1, H2, H1, n=8, saum=HT)
        cx, cy = x0 + WT / 4, 1.30
        t.feld(x0 + .07, cy - .13, x0 + WT / 2 - .07, cy + .16, (.33, .04, .03)); t.strich(cx - .10, cy, cx + .10, cy, .085, (.66, .63, .55)); t.strich(cx - .11, cy + .07, cx + .11, cy + .09, .018, SCHW); t.kreis(cx, cy, .036, (.03, .08, .28)); t.kreis(cx, cy, .018, SCHW)
    S.bild('tuer_geschnitzt', (-WT / 2, 0, WT / 2, HTT), t.sichere('tuer_geschnitzt'), rau=.72, relief=.02, schmutz=.35)
    newar_tuer('eg_newar_tuer', 'bretter', 2); newar_tuer('eg_newar_tuer_augen', 'tuer_geschnitzt', 1.4); newar_tuer('eg_newar_tuer_lack', 'lack', 1)

    # Gurt: vorstehende Ziegellagen mit Zahnschnitt, darüber die geschnitzte Mauerlatte mit Balkenköpfen
    b = K.teil('band_newar', 'band', breite=2.0)
    t = Tafel(2.0, .12, H2, 380); schnitzband(t, 0, 0, 2.0, .12); S.bild('latte', (0, -.02, 2.0, .10), t.sichere('latte'), rau=.72, relief=.03)
    b.profil([(0, -.17), (.035, -.17), (.035, -.10), (.07, -.10), (.07, -.02)], 0, 2.0, 'ziegel'); b.quader(0, -.02, 0, 2.0, .10, .10, 'latte', ohne='hlr')
    for i in range(6):
        S.kopf(b, .167 + i * .333, -.10, .07, .07, .13, 'holz', w=.10)
    for x, s in ((0, -1), (2.0, 1)):                                            # Stirnen: an der Brandwand sieht man das Ende der Leiste
        for ya, yb, z_, m_ in ((-.17, -.10, .035, 'ziegel'), (-.10, -.02, .07, 'ziegel'), (-.02, .10, .10, 'holz')):
            q = [(x, ya, z_), (x, ya, 0), (x, yb, 0), (x, yb, z_)]; b.viereck(*(q if s > 0 else q[::-1]), m_)

    # Traufe: weit überstehendes Ziegeldach auf schrägen geschnitzten Streben (Tunal)
    TAN, UE = math.tan(R(27)), .85

    def ziegelkante(b, x0, x1, ye, ze, mat='ziegeldach'):
        """Vorderkante aus kleinen überlappenden Ziegeln: jeder steht etwas anders vor"""
        rz, n = random.Random(6), round((x1 - x0) / .2); o = b._insel()
        for i in range(n):
            xa, xb, d, h = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, .012 + .03 * rz.random(), .035 + .02 * rz.random()
            b.viereck((xa + .004, ye - .02, ze + d), (xb - .004, ye - .02, ze + d), (xb - .004, ye - .02 + h, ze + d), (xa + .004, ye - .02 + h, ze + d), mat, [(o + xa, 0), (o + xb, 0), (o + xb, .05), (o + xa, .05)])
            b.viereck((xa + .004, ye - .02 + h, ze + d), (xb - .004, ye - .02 + h, ze + d), (xb - .004, ye + .05 + .14 * TAN, ze - .14), (xa + .004, ye + .05 + .14 * TAN, ze - .14), mat, [(o + xa, .05), (o + xb, .05), (o + xb, .25), (o + xa, .25)])

    def strebe(b, x, yu, yo, zo_, nr):
        """Schräge Stütze mit geschnitzter Vorderseite"""
        w, d = .13, .075; l = math.hypot(yo - yu, zo_); ny, nz = -zo_ / l * d, (yo - yu) / l * d
        A, B = (yu, .02), (yo, zo_); o = S.insel(b, 'strebe')
        P = lambda xx, q, v: (xx, q[0] + (ny if v else 0), q[1] + (nz if v else 0))
        b.viereck(P(x - w / 2, A, 1), P(x + w / 2, A, 1), P(x + w / 2, B, 1), P(x - w / 2, B, 1), 'strebe', [(o, 0), (o + w, 0), (o + w, l), (o, l)])
        b.viereck(P(x + w / 2, A, 1), P(x + w / 2, A, 0), P(x + w / 2, B, 0), P(x + w / 2, B, 1), 'holz', [(o + 1, 0), (o + 1 + d, 0), (o + 1 + d, l), (o + 1, l)])
        b.viereck(P(x - w / 2, A, 0), P(x - w / 2, A, 1), P(x - w / 2, B, 1), P(x - w / 2, B, 0), 'holz', [(o + 1, 0), (o + 1 + d, 0), (o + 1 + d, l), (o + 1, l)])
        b.viereck(P(x - w / 2, A, 0), P(x + w / 2, A, 0), P(x + w / 2, A, 1), P(x - w / 2, A, 1), 'holz')
    k = K._neu('strebe', None, .9)                                               # Schnitzwerk der Streben: übereinander stehende Wülste und Blätter, mit Resten roter und grüner Farbe
    w1 = k.math('ABSOLUTE', k.math('SINE', k.mal(k.y, 24.))); w2 = k.rauschen(22, 3, .6); hh = k.plus(k.mal(w1, .6), k.mal(w2, .5))
    c = k.mix(k.spanne(hh, .25, .75), HT, H1); c = k.mix(k.mal(k.spanne(k.rauschen(4.5, 2, versatz=3.), .52, .60), .45), c, (.20, .03, .02)); c, r, nrm = K._altern(k, c, .75, .4, .1, .2, 0, STAUB, 0, 0, None); k.fertig(c, r, k.relief(hh, 1., .03, nrm))
    b = K.teil('sims_newar', 'sims', breite=2.0)
    ye = .04 - UE * TAN
    b.quader(0, -.26, 0, 2.0, -.11, .09, 'holz', ohne='hlr')
    for i in range(2):
        strebe(b, .5 + i * 1.0, -1.05, ye - .14, UE - .16, i)
    b.quader(0, ye - .15, UE - .22, 2.0, ye - .06, UE - .12, 'holz', ohne='lr')                       # Pfette auf den Streben
    for i in range(5):                                                                                 # Sparren
        x = .2 + i * .4; za, zb = .0, UE - .03; ya, yb = .04 - za * TAN - .08, .04 - zb * TAN - .055; o = S.insel(b, 'sparren'); l = math.hypot(zb, ya - yb)
        b.viereck((x - .035, ya - .07, za), (x + .035, ya - .07, za), (x + .035, yb - .07, zb), (x - .035, yb - .07, zb), 'holz', [(o, 0), (o + .07, 0), (o + .07, l), (o, l)])
        for s in (-1, 1):
            q = [(x + s * .035, yb - .07, zb), (x + s * .035, ya - .07, za), (x + s * .035, ya, za), (x + s * .035, yb, zb)]; b.viereck(*(q if s > 0 else q[::-1]), 'holz', [(o + .2, 0), (o + .2, l), (o + .27, l), (o + .27, 0)])
        b.viereck((x - .035, yb - .07, zb), (x + .035, yb - .07, zb), (x + .035, yb, zb), (x - .035, yb, zb), 'holz', [(o + .4, 0), (o + .47, 0), (o + .47, .07), (o + .4, .07)])
    b.viereck((0, -.04, 0), (2.0, -.04, 0), (2.0, ye - .035, UE - .01), (0, ye - .035, UE - .01), 'bretter')      # Schalung von unten
    b.viereck((0, ye - .06, UE), (2.0, ye - .06, UE), (2.0, ye + .0, UE), (0, ye + .0, UE), 'holz')
    ziegelkante(b, 0, 2.0, ye, UE)
    # eigene Ziegelfläche knapp unter dem Hausdach: an der Giebelseite wird das Stück damit zum schmalen Schürzendach. Wangen schließen die Enden
    b.viereck((0, ye - .005, UE), (2.0, ye - .005, UE), (2.0, -.01, 0), (0, -.01, 0), 'ziegeldach')
    for x, s in ((0, -1), (2.0, 1)):
        q = [(x, ye - .06, UE), (x, -.06, 0), (x, -.01, 0), (x, ye, UE)]; b.viereck(*(q if s > 0 else q[::-1]), 'holz')

    # Pultdach zwischen den Geschossen: schmale Ziegelschräge auf Konsolen
    b = K.teil('lauf_dach', 'lauf', breite=2.0, ebene=[-1], anteil=.45, vorn=1)
    UB, TB, y1_ = .62, .55, .30; ye = y1_ - UB * TB
    b.viereck((0, ye, UB), (2.0, ye, UB), (2.0, y1_, 0), (0, y1_, 0), 'ziegeldach'); b.viereck((2.0, ye - .05, UB), (0, ye - .05, UB), (0, y1_ - .05, 0), (2.0, y1_ - .05, 0), 'bretter')
    TAN = TB; ziegelkante(b, 0, 2.0, ye, UB); TAN = math.tan(R(27))
    for x, s in ((0, -1), (2.0, 1)):
        q = [(x, ye - .05, UB), (x, y1_ - .05, 0), (x, y1_, 0), (x, ye, UB)]; b.viereck(*(q if s > 0 else q[::-1]), 'ziegeldach')
    for x in (.25, 1.0, 1.75):
        b.flaeche([(x - .04, ye - .06, UB - .1), (x - .04, y1_ - .06, 0), (x - .04, -.42, 0)], 'holz'); b.flaeche([(x + .04, ye - .06, UB - .1), (x + .04, -.42, 0), (x + .04, y1_ - .06, 0)], 'holz')
        b.viereck((x - .04, -.42, 0), (x + .04, -.42, 0), (x + .04, ye - .06, UB - .1), (x - .04, ye - .06, UB - .1), 'holz')

    # ---------- Neue Häuser: Betonrahmen, Ziegel oder Putz ----------
    MW, MH, HS, RH = 3.0, 3.0, .13, .30                                               # Feld, halbe Stütze, Deckenrand
    Z = .03

    def rahmenfeld(name, loch, gewicht, **meta):
        b = K.teil(name, 'og', rahmen=1, breite=MW, gewicht=gewicht, familie='rahmen', loch=loch, **meta)
        b.quader(-MW / 2, 0, 0, -MW / 2 + HS, MH - RH, Z, 'beton', ohne='houl'); b.quader(MW / 2 - HS, 0, 0, MW / 2, MH - RH, Z, 'beton', ohne='hour'); b.quader(-MW / 2, MH - RH, 0, MW / 2, MH, Z + .015, 'beton', ohne='holr')
        return b

    def neu_fenster(b, name, W, H, y, n, vorhang, gitter=False, sturz=True, rahm='putz'):
        """Fenster heutiger Häuser: braun gestrichener Holzrahmen oder Aluminium, Betonbank, oft ein Gitter aus Flacheisen davor"""
        L = [(x, yy + y) for x, yy in bogen('gerade', -W / 2, W / 2, 0, H)]
        s = [(W * i / n, 0, W * i / n, H, .08) for i in range(n + 1)] + [(0, 0, W, 0, .08), (0, H, W, H, .08), (0, H * .70, W, H * .70, .05)]
        S.bild('g_' + name, (-W / 2, y, W / 2, y + H), None, glasbild=(lambda t: ([t.feld(*q, (0, 1, 0)) for q in vorhang], [t.strich(*q, (1, 0, 0)) for q in s], t.sichere('g_' + name, daten=True))[2])(Tafel(W, H, (0, 0, 0), 320)), holz=(.12, .055, .03), dichte=.8)
        b.zug([(0, 0), (0, -.13)], L, rahm); b.scheibe(L, -.11, 'g_' + name)
        b.quader(-W / 2 - .10, y - .07, 0, W / 2 + .10, y, .09, 'beton', ohne='h')
        if sturz:
            b.quader(-W / 2 - .15, y + H + .05, 0, W / 2 + .15, y + H + .12, .42, 'beton', ohne='h')
        if gitter:
            b.gitter(-W / 2, y, W / 2, y + H, -.03, 7, 4, 'eisen', d=.014)
        return L
    LF = [(x, y + 1.0) for x, y in bogen('gerade', -.65, .65, 0, 1.2)]
    b = rahmenfeld('og_rahmen_a', LF, 4); neu_fenster(b, 'rahmen_a', 1.3, 1.2, 1.0, 3, [(.05, .05, .42, 1.15), (.9, .05, 1.25, 1.15)], gitter=True, rahm='beton')
    b = rahmenfeld('og_rahmen_b', LF, 2.4); neu_fenster(b, 'rahmen_b', 1.3, 1.2, 1.0, 2, [(.05, .05, 1.25, .70)], rahm='beton')     # mit Wäscheleine
    for x in (-.85, .85):
        S.stange(b, (x, .90, 0), (x, .90, .55), .02, 'eisen')
    S.stange(b, (-.85, .90, .52), (.85, .90, .52), .012, 'seil')
    for xa, xb, h, m_ in ((-.75, -.36, .62, 't_rot'), (-.28, .02, .45, 't_weiss'), (.10, .40, .70, 't_blau'), (.48, .78, .50, 't_gelb')):
        S.tuch(b, ((xa, .90 - h, .53), (xb, .90 - h + .03, .53), (xb, .90, .52), (xa, .90, .52)), m_)
    LK = [(x, y + 1.45) for x, y in bogen('gerade', -.30, .30, 0, .62)]                      # Bad oder Treppe: nur ein kleines Fenster
    b = rahmenfeld('og_rahmen_klein', LK, 1.4); neu_fenster(b, 'rahmen_k', .60, .62, 1.45, 1, [], rahm='beton')

    def putzfenster(name, W, H, n, vorhang, gitter, gewicht):
        b = K.teil(name, 'og', loch=bogen('gerade', -W / 2, W / 2, 0, H), sitz=.95, gewicht=gewicht, familie='putz')
        neu_fenster(b, name, W, H, 0, n, vorhang, gitter); b.zug([(.09, 0), (.09, .025), (0, .025), (0, 0)], bogen('gerade', -W / 2, W / 2, 0, H), 'lack')
        return b
    putzfenster('og_putz_a', 1.5, 1.25, 3, [(.05, .05, .5, 1.2), (1.05, .05, 1.45, 1.2)], True, 4); b = putzfenster('og_putz_b', 1.1, 1.25, 2, [(.05, .05, 1.05, .75)], False, 2.4); S.blumen(b, (-.32, .20), 0, .04)
    putzfenster('og_putz_klein', .70, .72, 1, [], True, 1)

    LB = bogen('gerade', -.80, .80, 0, 2.1); BX, BZ = 1.35, .95
    b = K.teil('og_balkon', 'og', loch=LB, sitz=.05, gewicht=1, balkon=1); S.tief.add('og_balkon')                  # Balkon mit gestrichenem Eisengeländer, Pflanzen, Tür und Fenster in einem
    neu_fenster(b, 'balkon', 1.6, 2.1, 0, 3, [(.6, .05, 1.0, 1.4)], sturz=False)
    b.quader(-BX, -.17, 0, BX, -.02, BZ, 'beton', ohne='h')
    for i in range(15):
        x = -BX + .04 + (2 * BX - .08) * i / 14; S.stange(b, (x, -.02, BZ - .05), (x, .92, BZ - .05), .020, 'blech_f', n=5, gleich=True)
    for s in (-1, 1):
        for i in range(1, 4):
            S.stange(b, (s * (BX - .04), -.02, BZ * i / 4 - .03), (s * (BX - .04), .92, BZ * i / 4 - .03), .020, 'blech_f', n=5, gleich=True)
        b.stab((s * (BX - .04), .93, 0), (s * (BX - .04), .93, BZ - .05), .035, 'blech_f')
    b.stab((-BX + .02, .93, BZ - .05), (BX - .02, .93, BZ - .05), .04, 'blech_f'); S.blumen(b, (-1.08, 1.05), -.02, BZ - .24)

    WR, HR = 2.35, 2.22
    LR = bogen('gerade', -WR / 2, WR / 2, 0, HR)

    def rolltor(name, art, schildname, wort, grund, schrift, gewicht):
        """Ladenlokal: Rolltor ganz unten oder hochgezogen vor dem Laden, Betonschwelle, gemaltes Blechschild"""
        b = K.teil(name, 'eg', art='laden', loch=LR, sitz=.10, gewicht=gewicht, boden=1, breit=1); S.tief.add(name)
        b.zug([(.0, 0), (0, -.13)], LR, 'beton'); b.quader(-WR / 2 - .1, -.10, 0, WR / 2 + .1, 0, .32, 'beton', ohne='hu')
        if not art:
            b.scheibe(LR, -.11, 'rolltor'); b.quader(-WR / 2, 0, -.11, WR / 2, .08, -.07, 'eisen', ohne='hlru')
        else:
            b.zug([(0, -.13), (0, -1.1)], LR, 'innen'); b.scheibe(LR, -1.1, S.regal('s_w_' + art, art, (-WR / 2, 0, WR / 2, HR), 11)); b.scheibe([(-WR / 2, HR - .30), (WR / 2, HR - .30), (WR / 2, HR), (-WR / 2, HR)], -.11, 'rolltor')
            b.quader(-WR / 2 + .1, 0, -.75, .35, .85, -.10, 'lack', ohne='hu'); b.viereck((-WR / 2 + .12, .855, -.12), (.33, .855, -.12), (.33, .98, -.73), (-WR / 2 + .12, .98, -.73), S.auslage('s_a_' + art, art, (-WR / 2 + .12, .855, .33, .98)))
            if art == 'kram':                                    # offene Säcke mit Reis und Linsen vor der Tür
                S.sack(b, .60, .02, .56, 'reis'); S.sack(b, .96, .02, .46, 'linsen')
            elif art == 'stoff':
                for i, (x, m_) in enumerate(((.46, 't_rot'), (.70, 't_gelb'), (.94, 't_blau'))):
                    S.tuch(b, ((x - .10, .95 + .1 * (i % 2), -.06), (x + .10, .98 + .1 * (i % 2), -.05), (x + .10, HR - .34, -.08), (x - .10, HR - .34, -.08)), m_)
        S.schild(schildname, wort, (-1.22, HR + .08, 1.22, HR + .52), grund, schrift); b.quader(-1.22, HR + .08, .02, 1.22, HR + .52, .08, schildname, ohne='h')
        return b
    rolltor('eg_rolltor', '', 'schild_a', 9, (.62, .05, .035), (.80, .78, .70), 1.4); rolltor('eg_rolltor_auf', 'kueche', 'schild_b', 5, (.035, .15, .36), (.80, .78, .70), 1)
    rolltor('eg_rolltor_kram', 'kram', 'schild_e', 6, (.68, .45, .06), (.36, .03, .02), 1.2); rolltor('eg_rolltor_stoff', 'stoff', 'schild_f', 7, (.32, .04, .16), (.80, .78, .70), 1); rolltor('eg_rolltor_arznei', 'arznei', 'schild_g', 8, (.66, .67, .64), (.02, .22, .12), 1)

    WM, HM = 1.1, 1.92
    LM = bogen('gerade', -WM / 2, WM / 2, 0, HM)

    def neu_tuer(name, art, gewicht):
        """Haustür heutiger Häuser unter einem kleinen Betonvordach: gestrichenes Blech, dunkles Holz mit Füllungen oder ein Scherengitter vor dem Treppenhaus"""
        b = K.teil(name, 'eg', art='tuer', loch=LM, sitz=.12, gewicht=gewicht, boden=1); S.tief.add(name)
        b.zug([(.08, 0), (.08, .02), (0, .02), (0, -.14)], LM, 'beton'); m_ = {'blech': 'blech_f', 'holz': 'holz_n', 'gitter': 'schacht'}[art]; b.scheibe(LM, -.12, m_)
        if art != 'gitter':
            for x in (-WM / 4, WM / 4):
                for ya, yb in ((.12, .84), (.96, 1.80)):
                    b.quader(x - .20, ya, -.12, x + .20, yb, -.105, m_, ohne='h')
            b.quader(-.012, 0, -.12, .012, HM, -.10, 'dunkel', ohne='hou')
        b.quader(-WM / 2 - .3, HM + .14, 0, WM / 2 + .3, HM + .23, .62, 'beton', ohne='h'); b.quader(-WM / 2 - .22, -.12, 0, WM / 2 + .22, 0, .34, 'beton', ohne='hu')
    K.foto('holz_n', 'Wood051', .8, hell=.10, farbe=(1.35, .92, .62), schmutz=.35, var=.12, streifen=.2, relief=.5, kante=.003, dreck=(.16, .13, .10), dichte=.75)
    t = Tafel(WM, HM, (.020, .018, .017), 300)                                    # Scherengitter: Flacheisen über Kreuz, zwischen senkrechten Schienen; dahinter Stufen
    for i in range(7):
        t.feld(.15, .10 + i * .17, WM - .15, .13 + i * .17, tuple(c * (1 - i * .12) for c in (.085, .08, .07)))
    n_ = 9
    for i in range(n_ + 1):
        t.feld(WM * i / n_ - .008, 0, WM * i / n_ + .008, HM, (.13, .13, .13))
    for j in range(5):
        for i in range(n_):
            x0, x1, y0 = WM * i / n_, WM * (i + 1) / n_, .10 + j * .37; t.strich(x0, y0, x1, y0 + .26, .013, (.17, .17, .165)); t.strich(x0, y0 + .26, x1, y0, .013, (.10, .10, .10))
    t.rahmen(0, 0, WM, HM, .035, (.12, .12, .12)); S.bild('schacht', (-WM / 2, 0, WM / 2, HM), t.sichere('schacht'), rau=.55, schmutz=.3)
    neu_tuer('eg_neu_tuer', 'blech', 1.4); neu_tuer('eg_neu_tuer_holz', 'holz', 1.2); neu_tuer('eg_neu_tuer_gitter', 'gitter', 1)

    b = K.teil('sims_neu', 'sims', breite=2.0)                                                # Kante der Dachdecke, oben die Brüstung mit Abdeckung
    b.profil([(0, -.14), (.32, -.14), (.35, -.10), (.35, .0), (0, .02)], 0, 2.0, 'beton'); b.quader(0, ATT, -.27, 2.0, ATT + .05, .03, 'beton', ohne='hlru')
    b = K.teil('krone_eisen', 'krone', breite=3.2, reihen=1, rundum=1, waende=['roh'])          # Stützenstümpfe mit Bewehrung: das nächste Geschoss kommt, wenn Geld da ist
    rz = random.Random(11); h = ATT + .55; b.quader(1.45, 0, -.28, 1.75, h, .016, 'beton', ohne='u')
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        o_ = (1.6 + sx * .09, h, -.13 + sz * .09); S.stange(b, o_, (o_[0] + (rz.random() - .5) * .14, h + .6 + rz.random() * .4, o_[2] + (rz.random() - .5) * .14), .024, 'rost')

    b = K.teil('dach_tank', 'dach', gewicht=4, nur='flach')                                    # schwarze Wassertanks auf Eisengestell, daneben die Röhren fürs Warmwasser
    for cx in (-1.1, .15):
        b.dreh([(.46, .92), (.50, .98), (.50, 1.28), (.47, 1.31), (.50, 1.34), (.50, 1.72), (.36, 1.90), (.16, 1.96), (.16, 2.04), (.0, 2.05)], cx, -.2, 10, 'fass')
        for sx in (-1, 1):
            for sz in (-1, 1):
                S.stange(b, (cx + sx * .40, -.1, -.2 + sz * .40), (cx + sx * .38, .90, -.2 + sz * .38), .045, 'rost')
    b.quader(-1.65, .86, -.75, .70, .92, .35, 'rost')
    b.viereck((1.05, .22, .75), (2.55, .22, .75), (2.55, 1.05, -.35), (1.05, 1.05, -.35), 'roehren'); b.viereck((2.55, .21, .75), (1.05, .21, .75), (1.05, 1.04, -.35), (2.55, 1.04, -.35), 'rohr')
    b.profil([(-.46 + .20 * math.sin(w), 1.20 - .20 * math.cos(w)) for w in np.linspace(0, 2 * math.pi, 9)], .95, 2.65, 'rohr', enden=True)
    for x in (1.1, 2.5):
        S.stange(b, (x, -.1, -.4), (x, 1.05, -.4), .04, 'rost'); S.stange(b, (x, -.1, .72), (x, .22, .72), .04, 'rost')
    b = K.teil('dach_huette', 'dach', gewicht=2, nur='flach')                                  # Treppenhaus mit Blechdach, Fahnenleine zum Geländer
    b.quader(-1.4, -.1, -1.2, 1.4, 2.25, 1.2, 'putz', ohne='uo'); b.viereck((-1.65, 2.18, 1.5), (1.65, 2.18, 1.5), (1.65, 2.62, -1.4), (-1.65, 2.62, -1.4), 'rohr'); b.viereck((1.65, 2.17, 1.5), (-1.65, 2.17, 1.5), (-1.65, 2.61, -1.4), (1.65, 2.61, -1.4), 'rohr')
    b.viereck((-.45, 0, 1.205), (.45, 0, 1.205), (.45, 1.95, 1.205), (-.45, 1.95, 1.205), 'blech_f'); b.viereck((1.4, 2.25, -1.2), (-1.4, 2.25, -1.2), (-1.4, 2.60, -1.2), (1.4, 2.60, -1.2), 'putz')
    b.flaeche([(1.4, 2.25, 1.2), (1.4, 2.25, -1.2), (1.4, 2.60, -1.2)], 'putz'); b.flaeche([(-1.4, 2.25, -1.2), (-1.4, 2.25, 1.2), (-1.4, 2.60, -1.2)], 'putz')
    S.stange(b, (1.5, -.1, 1.2), (1.5, 3.6, 1.2), .04, 'rost'); S.stange(b, (4.4, -.1, 1.6), (4.4, 1.9, 1.6), .04, 'rost'); S.kette(b, (1.5, 3.5, 1.2), (4.4, 1.85, 1.6), .3, 13, w=.18, h=.21)

    b = K.teil('anbau_schild', 'anbau', platz='grenze', hoehe=2.55, anteil=.14, geschosse='eg')   # Nasenschild aus Blech
    S.schild('schild_c', 8, (.18, .0, 1.18, .42), (.70, .68, .60), (.03, .20, .10), achse='z'); b.quader(-.03, 0, .18, .03, .42, 1.18, 'schild_c'); S.stange(b, (0, .36, 0), (0, .36, .2), .03, 'eisen'); S.stange(b, (0, .06, 0), (0, .06, .2), .03, 'eisen')
    b = K.teil('anbau_tafel', 'anbau', platz='mitte', hoehe=.10, anteil=.07, geschosse='og', fern=1)   # Schild eines Lokals im Obergeschoss
    S.schild('schild_d', 9, (-1.1, 0, 1.1, .50), (.70, .46, .05), (.36, .03, .02)); b.quader(-1.1, 0, .02, 1.1, .50, .09, 'schild_d', ohne='h')
    b = K.teil('anbau_leitung', 'anbau', platz='rand', dehnen=1, anteil=.25)                     # Fallrohr
    b.dreh([(.045, 0), (.045, 3.0)], 0, .08, 6, 'rohr')

    # ---------- Kacheln ----------
    def kacheln():
        S.kachel('ziegel', 'Bricks094', 1.8, hell=.158, grau=.32, farbe=(1.24, .84, .77), doppelt=True, eben=.5)    # alter rotbrauner Ziegel mit engen Fugen
        S.kachel('neu', 'Bricks101', 1.3, hell=.30, grau=.18, farbe=(1.02, .97, .93), eben=.5)                    # heller neuer Ziegel in den Betonrahmen
        S.kachel('putz', 'plastered_wall', 1.1, hell=.84, eben=.6, relief=.5)
        S.kachel('dachz', 'clay_roof_tiles_03', 1.9, hell=.135, grau=.45, farbe=(1.14, .92, .78), orm=True, eben=.4)
        S.kachel('estrich', 'Concrete034', 3.0, hell=.5, grau=.4, orm=True)

    # ---------- Regeln ----------
    AZ = {'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .4, 'algen': .12, 'flecken': .25, 'laufspuren': .45}
    akz = ['#2f6a8a', '#2f7a58', '#7a3226', '#5a5f66', '#8a6a2a', '#3a5a9a', '#4a3a2c']
    alt = {
        'feld': [2.15, 3.0], 'geschoss': 2.5, 'erdgeschoss': 3.0, 'rand': .35,
        'wand': {'name': 'ziegel', **AZ, 'gewicht': 4, 'farben': ['#ffffff', '#f0ddd2', '#fff0e6', '#dcc6b8', '#ead4c6', '#d8bcae']},
        'waende': [{'name': 'kalk', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .42, 'feucht': .6, 'algen': .15, 'flecken': .7, 'gewicht': .6, 'farben': ['#d6c7a8', '#c9ae80', '#d9ccb2', '#bb9472']}],
        'farben': {'wand': ['#ffffff'], 'akzent': akz},
        'dach': {'form': 'sattel', 'neigung': 27, 'ueberstand': UE, 'ortgang': .1, 'kachel': 'dachz', 'farben': ['#f4e6da', '#cfc4b8', '#e2d0c0', '#b8b0a2'], 'kamine': 0},
        'haus': {'breite': [5, 9.5], 'traufsprung': 1.1}, 'brandwand': {'art': 'ziegel', 'farbe': '#e3cfc2'}, 'hof': {'fenster': .5},
        'balkon': 0, 'edel': .6, 'band': .85, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': .6, 'tueren': {'abstand': 9, 'mitte': .3, 'wand': 2.5},
    }
    bunt = ['#e8d2b0', '#e3b7a0', '#d9c89a', '#cfd8cf', '#e9e2d4', '#d9a48c', '#b9cbb6', '#e6c25e', '#c9b7c4', '#c2d0d8', '#e8dcc8', '#d98f78']
    neu = {
        'feld': [2.6, 3.4], 'geschoss': 2.95, 'erdgeschoss': 3.25, 'rand': .25,
        'wand': {'name': 'roh', 'kachel': 'neu', 'abplatzen': 0, 'feucht': .4, 'algen': .1, 'flecken': .35, 'laufspuren': .6, 'gewicht': 2, 'farben': ['#ffffff', '#f3e6dc', '#e9d6c8', '#fff0e4'], 'familien': ['rahmen']},
        'waende': [{'name': 'putz', 'kachel': 'putz', 'mauer': 'neu', 'abplatzen': .10, 'feucht': .6, 'algen': .2, 'flecken': .55, 'gewicht': 4.5, 'farben': bunt, 'familien': ['putz']},
                   {'name': 'ziegel', **AZ, 'gewicht': .9, 'farben': ['#ffffff', '#f3e2d8', '#fff0e6'], 'familien': ['newar', 'putz']}],
        'farben': {'wand': bunt, 'akzent': akz},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'estrich', 'farbe': '#c9c4ba', 'kamine': 2.2, 'attika': ATT},
        'haus': {'breite': [5, 10], 'traufsprung': 2.6}, 'brandwand': {'art': 'roh', 'farbe': '#efe0d4'}, 'hof': {'fenster': .6},
        'balkon': .55, 'balkonGeschosse': list(range(2, 14)), 'edel': 0, 'band': 0, 'dg': 0, 'krone': .6, 'symmetrie': .3, 'tueren': {'abstand': 12, 'mitte': .3, 'wand': 2.6},
    }
    S.schluss(kacheln, {
        'himalaya_newar': ([T('og_tiki', gewicht=3.4), T('og_tiki_klein', gewicht=2.4), T('og_sanjhya', edel=None, familie='newar', gewicht=1.7), T('eg_newar_offen', gewicht=.9), T('eg_newar_messing', gewicht=.8), T('eg_newar_kram', gewicht=.9), T('eg_newar_gemuese', gewicht=.8), T('eg_newar_zu', gewicht=.9),
                            T('eg_newar_tuer'), T('eg_newar_tuer_augen'), T('eg_newar_tuer_lack'), T('og_tiki_klein', rolle='eg', art='fenster', gewicht=1.6, familie=None), T('og_tiki', rolle='eg', art='fenster', gewicht=1, familie=None),
                            T('sims_newar', kasten=[0, -1.12, 0, 2.0, .1, .1]), T('band_newar'), T('lauf_dach')], alt, ['ziegel', 'putz', 'dachz']),
        'himalaya_stadt': ([T('og_rahmen_a'), T('og_rahmen_b'), T('og_rahmen_klein'), T('og_putz_a'), T('og_putz_b'), T('og_putz_klein'), T('og_tiki', gewicht=1.1, ab=0, bis=5), T('og_tiki_klein', gewicht=.5), T('og_balkon', familien=None),
                            T('eg_rolltor'), T('eg_rolltor_auf'), T('eg_rolltor_kram'), T('eg_rolltor_stoff'), T('eg_rolltor_arznei'), T('eg_newar_offen', gewicht=1.0, waende=['ziegel']), T('eg_newar_kram', gewicht=.8, waende=['ziegel']), T('eg_neu_tuer'), T('eg_neu_tuer_holz'), T('eg_neu_tuer_gitter'),
                            T('og_putz_klein', rolle='eg', art='fenster', sitz=1.05, gewicht=.5, familie=None), T('og_putz_b', rolle='eg', art='fenster', gewicht=.6, familie=None), T('sims_neu'), T('band_newar', waende=['ziegel']),
                            T('krone_eisen'), T('dach_tank'), T('dach_huette'), T('lauf_dach', waende=['ziegel'], ebene=[1], anteil=.7), T('anbau_schild'), T('anbau_tafel', waende=['putz'], anteil=.05), T('anbau_leitung')], neu, ['neu', 'putz', 'ziegel', 'estrich']),
    })


for lauf in ('himalaya', 'himalaya_bhutan', 'himalaya_lodge'):
    if lauf in LAUF:
        berg(lauf)
if 'tal' in LAUF:
    tal()
