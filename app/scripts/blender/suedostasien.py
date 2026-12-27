# Bausätze Südostasien. Drei Backläufe, jeder mit eigenem Bild der Teile, dazu Spielarten (eigene JSON und GLB, dieselben Bilder):
#   suedostasien        Ladenhauszeilen von heute (Bangkok, Hanoi, Saigon, Jakarta, Manila): schmale Betonhäuser, unten Faltgitter, Rolltor oder offener
#                       Laden, oben Balkone mit Gittern und Pflanzen, Fensterbänder, Stahlkäfige, Kabelbündel vor der Fassade, Wellblechvordächer,
#                       Flachdach mit Wassertank. Schilder in lateinischer Schrift (Malaiisch, Indonesisch, Englisch)
#   suedostasien_th     dasselbe mit thailändischen Schildern, mehr Fensterbänder und Käfige, stehende Edelstahltanks
#   suedostasien_vn     dasselbe mit vietnamesischen Schildern: Röhrenhäuser mit Balkon in jedem Geschoss, liegende Edelstahltanks
#   suedostasien_alt    chinesisch-portugiesische Ladenhäuser der Meerengen (Singapur, Penang, Malakka, Phuket): Laubengang ("five-foot way"),
#                       drei Fenster mit Lamellenläden zwischen Pilastern, Pastellputz mit weißem Stuck, Ziegeldach, Giebelaufsatz
#   suedostasien_hoian  Altstädte in Vietnam und Laos (Hoi An, Luang Prabang): ockergelber Putz, dunkles Holz, Ziegelvordach, Seidenlaternen
#   suedostasien_bali   Bali und Java: roter Ziegel mit grauem, bemoostem Stein in Stufen, geschnitzte Türen, weit überstehendes Ziegeldach
#   suedostasien_dorf   Dörfer auf dem Festland und Kampung: Holzhäuser auf Stelzen, Bretterläden, Wellblechdach
# Alle Schilder nennen nur Warengattungen (Kaffee, Reis, Apotheke, Werkstatt ...), keine Marken.
# Aufruf: blender -b --factory-startup -P suedostasien.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# Umgebung: SOA_NUR=stadt,alt,land (nur diese Backläufe), RAMPE_PROBE=1 (nichts backen, nur die rohen Teile rendern; RAMPE_NUR=name,name), RAMPE_SCHNELL=1
import bpy, json, math, os, random, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb
import rampe


def _insel(self):
    """Eigener Platz im UV-Raum je Kasten, aber je Teil neu gezählt und eng gestaffelt. In rampe.py zählt ein einziger Zähler über alle Teile in
    Schritten von 500: bei vielen Kästen liegen die Inseln dann bei u > 1e6, wo eine Zahl mit 32 Bit nur noch Achtelmeter auflöst. Nach dem
    Angleichen der Schärfe sind die Inseln dadurch verzerrt (Schilder 14:1 statt 4:1) und der Atlas halb leer."""
    self._n = getattr(self, '_n', 0) + 1
    return self._n * 16.


rampe.Bau._insel = _insel

R = math.radians
a = argumente()
NUR = [s for s in os.environ.get('SOA_NUR', '').split(',') if s]
PROBE = os.environ.get('RAMPE_PROBE')
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'soa_schrift.png')
DRECK = (.075, .07, .055)   # schwärzlich-grüner Belag der feuchten Tropen statt braunem Stadtschmutz

# ====================================================================== Schrift für die Schilder
# (Schriftart, Wort): Noto Sans Thai, Noto Sans CJK und Inter liegen Blender bei (SIL Open Font License); gebacken wird nur das fertige Schriftbild
WORTE = [
    ('th', 'ร้านอาหาร'), ('th', 'กาแฟ'), ('th', 'ขายยา'), ('th', 'ร้านทอง'), ('th', 'ซ่อมรถ'), ('th', 'ตัดผม'), ('th', 'ผลไม้'), ('th', 'ข้าวมันไก่'),     # Gaststätte, Kaffee, Apotheke, Goldladen, Werkstatt, Friseur, Obst, Huhn mit Reis
    ('la', 'CƠM BÌNH DÂN'), ('la', 'CÀ PHÊ'), ('la', 'TẠP HÓA'), ('la', 'SỬA XE'), ('la', 'NHÀ THUỐC'), ('la', 'PHỞ BÒ'), ('la', 'CẮT TÓC'), ('la', 'BÁNH MÌ'),   # Reisküche, Kaffee, Krämer, Werkstatt, Apotheke, Rindersuppe, Friseur, Brot
    ('la', 'KEDAI KOPI'), ('la', 'MINI MART'), ('la', 'BENGKEL MOTOR'), ('la', 'LAUNDRY'), ('la', 'SALON'), ('la', 'FOTOCOPY'), ('la', 'WARUNG'), ('la', 'TOKO'),
    ('zh', '茶室'), ('zh', '金行'), ('zh', '藥行'), ('zh', '雜貨'), ('zh', '福'), ('la', '1926'), ('th', 'ซักรีด'), ('la', 'APOTEK'), ('la', 'RUMAH MAKAN'), ('la', 'CƠM TẤM'),   # Teestube, Goldschmied, Arzneihandlung, Gemischtwaren, Glück; Baujahr im Giebel
]
SPALTEN, ZEILEN = 4, 16   # der Bogen ist quadratisch: Blender verzerrt beim Packen die Inseln eines Teils, wenn ein Bild seines Materials nicht quadratisch ist
ZEILE = {w: i for i, (_, w) in enumerate(WORTE)}
DATEI = {'th': 'NotoSansThai-VariableFont_wdth,wght.woff2', 'la': 'Inter.woff2', 'zh': 'Noto Sans CJK Regular.woff2'}


def schriftbogen(pfad):
    """Ein Bild mit allen Wörtern (weiß auf schwarz, jedes Feld 4:1, vier Spalten, Zeile 0 unten). Die Umrisse der Buchstaben holt Blender aus der
    Schrift; gefüllt werden sie hier selbst nach der Umlaufzahl, denn Blender füllt sich überlappende Umrisse falsch (Löcher in M, K, ơ)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n, W, H, ss = bpy.context.scene, len(WORTE), 1024, 256, 3
    fd = os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts')
    F = {k: bpy.data.fonts.load(os.path.join(fd, v)) for k, v in DATEI.items()}
    bild = np.zeros((H * ZEILEN, W * SPALTEN), np.float32)
    t = np.linspace(0, 1, 7)[:-1, None]
    for i, (f, w) in enumerate(WORTE):
        c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.font = F[f]; c.size = 1
        o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.convert(target='CURVE'); o.select_set(False)
        zuege = []
        for s in o.data.splines:
            if s.type == 'BEZIER':
                q = [(np.array(p.co[:2]), np.array(p.handle_left[:2]), np.array(p.handle_right[:2])) for p in s.bezier_points]
                zuege.append(np.concatenate([(1 - t) ** 3 * q[j][0] + 3 * (1 - t) ** 2 * t * q[j][2] + 3 * (1 - t) * t * t * q[(j + 1) % len(q)][1] + t ** 3 * q[(j + 1) % len(q)][0] for j in range(len(q))]))
            else:
                zuege.append(np.array([p.co[:2] for p in s.points]))
        bpy.data.objects.remove(o)
        alle = np.concatenate(zuege)
        lo, hi = alle.min(0), alle.max(0)
        k = min(3.5 / max(hi[0] - lo[0], .01), .76 / max(hi[1] - lo[1], .01)) * H * ss   # Wort ins Feld 4 x 1 einpassen
        ab = np.array((W * ss / 2, H * ss / 2)) - (lo + hi) / 2 * k
        acc = np.zeros((H * ss, W * ss + 1), np.int32)
        for z in zuege:
            p0 = z * k + ab; p1 = np.roll(p0, -1, 0)
            for (x0, y0), (x1, y1) in zip(p0, p1):
                if abs(y1 - y0) < 1e-9:
                    continue
                ya, yb = min(y0, y1), max(y0, y1)
                r = np.arange(max(0, math.ceil(ya - .5)), min(H * ss - 1, math.ceil(yb - .5) - 1) + 1)
                if not len(r):
                    continue
                xs = x0 + (r + .5 - y0) * (x1 - x0) / (y1 - y0)
                np.add.at(acc, (r, np.clip(np.ceil(xs - .5).astype(int), 0, W * ss)), 1 if y1 > y0 else -1)
        m = (np.cumsum(acc, 1)[:, :-1] != 0).astype(np.float32)
        bild[(i // SPALTEN) * H:(i // SPALTEN + 1) * H, (i % SPALTEN) * W:(i % SPALTEN + 1) * W] = m.reshape(H, ss, W, ss).mean((1, 3))
    d = bild.copy()   # Schrift fetter machen: Schilder sind fett gesetzt, die beiliegenden Schriften sind mager
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        d = np.maximum(d, np.roll(np.roll(bild, dy, 0), dx, 1))
    schreibe(pfad, np.repeat(d[:, :, None], 3, 2))


# ====================================================================== Hilfen für alle Backläufe
def RE(w, h, y0=0.):
    return bogen('gerade', -w / 2, w / 2, y0, y0 + h)


def fl(b, pkt, mat, nach, beide=False):
    """Fläche, deren Außenseite in Richtung `nach` zeigt (die Reihenfolge der Punkte wird dafür gedreht); beide: von beiden Seiten zu sehen"""
    p = [np.array(q, float) for q in pkt]
    n = np.cross(p[1] - p[0], p[2] - p[0])
    if np.dot(n, nach) < 0:
        pkt = pkt[::-1]
    b.flaeche([tuple(q) for q in pkt], mat)
    if beide:
        v = np.array(nach, float) * -.004 / (np.linalg.norm(nach) or 1)
        b.flaeche([tuple(np.array(q, float) + v) for q in pkt[::-1]], mat)


def wq(b, x0, y0, x1, y1, z, mat, beide=False):
    """Viereck parallel zur Wand, Blick von vorn"""
    fl(b, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, (0, 0, 1), beide)


def sq(b, x, y0, y1, z0, z1, mat, nach=1, beide=False):
    """Viereck quer zur Wand (x fest), Außenseite nach +x oder -x"""
    fl(b, [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], mat, (nach, 0, 0), beide)


def dq(b, x0, x1, y, z0, z1, mat, nach=1, beide=False):
    """Liegendes Viereck (y fest), Außenseite nach oben (+1) oder unten (-1)"""
    fl(b, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat, (0, nach, 0), beide)


def stange(b, p, q, d, mat, n=3):
    """Dünner Stab zwischen zwei beliebigen Punkten"""
    p, q = np.array(p, float), np.array(q, float)
    ax = (q - p) / np.linalg.norm(q - p)
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat)


def seil(b, pkt, d, mat, n=3):
    """Kabel oder Leine durch mehrere Punkte; n = 2: flaches Band, von vorn und hinten zu sehen"""
    for p, q in zip(pkt, pkt[1:]):
        if n > 2:
            stange(b, p, q, d, mat, n)
        else:
            fl(b, [(p[0], p[1] - d / 2, p[2]), (q[0], q[1] - d / 2, q[2]), (q[0], q[1] + d / 2, q[2]), (p[0], p[1] + d / 2, p[2])], mat, (0, 0, 1), True)


def haenge(p, q, durch, n=4):
    """Punkte eines durchhängenden Kabels von p nach q"""
    return [tuple(np.array(p) + (np.array(q) - np.array(p)) * t - np.array((0, durch * 4 * t * (1 - t), 0))) for t in np.linspace(0, 1, n + 1)]


def walze(b, x0, x1, cy, cz, r, n, mat, deckel=True):
    """Liegender Zylinder längs der Wand"""
    w = [(cy + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        (ya, za), (yb, zb) = w[i], w[(i + 1) % n]
        fl(b, [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], mat, (0, (ya + yb) / 2 - cy, (za + zb) / 2 - cz))
    if deckel:
        fl(b, [(x0, y, z) for y, z in w], mat, (-1, 0, 0)); fl(b, [(x1, y, z) for y, z in w], mat, (1, 0, 0))


def tuch(b, x0, x1, y0, y1, z, mat):
    """Hängendes Wäschestück, von beiden Seiten zu sehen; die Unterkante hängt schief"""
    s = ((x0 * 7.3 + y0 * 3.1) % 1 - .5) * .2 * min(1, y1 - y0)
    fl(b, [(x0, y0 + s, z), (x1, y0 - s, z), (x1, y1, z), (x0, y1, z)], mat, (0, 0, 1), True)


def konsole(b, x, y, tief, hoch, mat, d=.03):
    """Dreieckige Stütze: oben waagrecht von der Wand bis `tief`, unten an der Wand bei y - hoch"""
    fl(b, [(x - d, y, 0), (x - d, y - hoch, 0), (x - d, y, tief)], mat, (-1, 0, 0)); fl(b, [(x + d, y, 0), (x + d, y, tief), (x + d, y - hoch, 0)], mat, (1, 0, 0))
    fl(b, [(x - d, y - hoch, 0), (x + d, y - hoch, 0), (x + d, y, tief), (x - d, y, tief)], mat, (0, -1, 1))


def pflanze(b, x, y, z, r=.15, h=.5, n=5):
    """Topfpflanze: Tontopf und ein Busch"""
    b.dreh([(r * .6, 0), (r * .85, r * 1.1)], x, z, n, 'topf', y0=y)
    b.dreh([(r * .5, r * .9), (r * 1.5, r * 1.1 + h * .4), (r * 1.2, r * 1.1 + h * .8), (0, r * 1.1 + h)], x, z, n, 'blatt', y0=y)


def klima(b, x, y, z):
    """Außengerät einer Klimaanlage: Kasten mit Lüfterrad, Mitte x, Unterkante y, Rückseite z"""
    b.quader(x - .4, y, z, x + .4, y + .54, z + .29, 'plastik', ohne='h')
    fl(b, [(x - .1 + .2 * math.cos(t), y + .27 + .2 * math.sin(t), z + .294) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 'dunkel', (0, 0, 1))


def laden(b, x0, x1, y0, y1, z0=.032, quer=2, kanten=True):
    """Ein Flügel eines Lamellenladens, flach vor der Wand; quer: Zahl der Lamellenfelder übereinander; kanten: aus, wenn er in der Laibung sitzt"""
    d, r = .034, .055
    if kanten:
        b.quader(x0, y0, z0, x1, y1, z0 + d, 'lack', ohne='hv')
    for xa, xb in ((x0, x0 + r), (x1 - r, x1)):
        wq(b, xa, y0, xb, y1, z0 + d, 'lack')
    ys = [y0 + (y1 - y0) * i / quer for i in range(quer + 1)]
    for i, y in enumerate(ys):   # Querhölzer
        ya, yb = (y, y + r * 1.2) if i == 0 else (y - r, y) if i == quer else (y - r * .6, y + r * .6)
        wq(b, x0 + r, ya, x1 - r, yb, z0 + d, 'lack')
    for i in range(quer):
        wq(b, x0 + r, ys[i] + (r * 1.2 if i == 0 else r * .6), x1 - r, ys[i + 1] - (r if i == quer - 1 else r * .6), z0 + d * .62, 'lamellen')


def fluegel(b, x, y0, y1, breit, nach):
    """Offener Ladenflügel: steht quer zur Wand an der Laibung bei x und ragt `breit` heraus; nach = Seite, zu der die Lamellen schauen"""
    b.quader(x - .017, y0, 0, x + .017, y1, breit, 'lack', ohne='h')
    for s in (-1, 1):
        sq(b, x + s * .019, y0 + .07, y1 - .07, .06, breit - .06, 'lamellen', s)


def kachel(K, schluessel, tex, breite, hell=None, orm=False, stapel=False, n=1024, farbe=(1, 1, 1), grau=0.):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (suedostasien_k_<Schlüssel>): kein anderer Bausatz überschreibt sie.
    stapel: ein Foto im Format 2:1 zweimal übereinander; grau: Anteil, um den das Foto entfärbt wird"""
    def hol(karte, daten):
        p = K._tex(tex, karte)
        if not p:
            return None
        x = lade(p, n, daten)[:, :, :3]
        if stapel:
            x = x.reshape(n // 2, 2, n, 3).mean(1)
            x = np.concatenate([x, np.roll(x, n // 2, 1)], 0)
        return x
    c = hol('color', False)
    if hell or grau or farbe != (1, 1, 1):
        lin = von_srgb(c)
        if grau:
            g = lin @ np.array([.2126, .7152, .0722], np.float32)
            lin = lin * (1 - grau) + g[:, :, None] * grau
        if hell:
            lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
        c = nach_srgb(np.clip(lin * np.array(farbe, np.float32), 0, 1))
    d = 'suedostasien_k_' + schluessel
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    nm = hol('normal', True)
    if nm is not None:
        schreibe(os.path.join(K.aus, d + '_n.webp'), nm, 92)
        e['n'] = d + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), o, 90)
        e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


# ---------- gerechnete Materialien ----------
def schild(K, name, felder, grund, achse='x', streif=None, dichte=1., latten=0., tint=None):
    """Schild mit Wörtern aus dem Schriftbogen. felder: [(Wort, x0, y0, Breite, Höhe, Schriftfarbe)] in den Maßen des Teils.
    achse 'z': Nasenschild quer zur Wand, von beiden Seiten lesbar. streif: (y0, y1, Farbe) für einen Farbbalken"""
    k = K._neu(name, tint, dichte)
    c = k.mix(0., grund, grund)
    if latten:   # Rollo aus dünnen Bambusstäben
        st = k.math('FRACT', k.math('DIVIDE', k.y, latten))
        c = k.farbmal(c, k.vek(*[k.spanne(st, 0, .5, .62, 1.05)] * 3))
    if streif:
        c = k.mix(k.mal(k.math('GREATER_THAN', k.y, streif[0]), k.math('LESS_THAN', k.y, streif[1])), c, streif[2])
    for wort, x0, y0, w, h, farbe in felder:
        seite = 1.
        if achse == 'x':
            u = k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), w)
        else:
            u = k.math('DIVIDE', k.math('SUBTRACT', k.z, x0), w)
            s = k.n('ShaderNodeSeparateXYZ'); k.setze(s.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Normal'])
            re = k.math('GREATER_THAN', s.outputs[0], 0.)
            u = k.plus(k.mal(re, k.math('SUBTRACT', 1., u)), k.mal(k.math('SUBTRACT', 1., re), u))
            seite = k.math('GREATER_THAN', k.math('ABSOLUTE', s.outputs[0]), .5)   # keine Schrift auf den schmalen Kanten
        v = k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h)
        t = k.n('ShaderNodeTexImage', extension='CLIP'); t.image = K.schrift
        i = ZEILE[wort]
        k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.plus(u, i % SPALTEN), SPALTEN), k.math('DIVIDE', k.plus(v, i // SPALTEN), ZEILEN), 0.))
        m = k.mal(k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .04), k.spanne(v, 1., .96))), k.mal(k.mal(k.spanne(u, .0, .01), k.spanne(u, 1., .99)), seite))
        c = k.mix(m, c, farbe)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .74, 1.06)] * 3))   # von der Sonne ausgeblichen und fleckig
    c, r, nrm = K._altern(k, c, .5, .55, .08, .5, 0, DRECK, .003, 0, None)
    k.fertig(c, r, nrm)


def ware(K, name, dichte=.5):
    """Regale voller bunter Packungen im Halbdunkel eines Ladens"""
    k = K._neu(name, None, dichte)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.plus(k.x, k.z), .11)), k.math('FLOOR', k.math('DIVIDE', k.y, .19)), 0.))
    brett = k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, .38)), .0, .09, 0, 1)
    c = k.farbmal(k.mix(.72, w.outputs['Color'], (.42, .35, .26)), k.vek(*[k.mal(brett, .5)] * 3))
    k.fertig(c, .7, None)


def lochstein(K, name, s=.2, tint='wand'):
    """Brüstung aus Lochsteinen: Raster aus Betonsteinen mit dunkler Raute und Kreuz"""
    k = K._neu(name, tint, .8)
    c = k.farbmal(k.bild(K._tex('plastered_wall', 'color'), 2.0), tuple(float(.78 / max(x, .02)) for x in K._mittel('plastered_wall')))
    fx = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, k.z), s)), .5)); fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, s)), .5))
    raute = k.spanne(k.plus(fx, fy), .40, .36, 0, 1)
    kreuz = k.math('MAXIMUM', k.spanne(fx, .07, .05, 0, 1), k.spanne(fy, .07, .05, 0, 1))
    loch = k.mal(raute, k.math('SUBTRACT', 1., kreuz))
    c = k.mix(loch, c, (.012, .012, .012))
    c, r, nrm = K._altern(k, c, .85, .6, .08, .4, 0, DRECK, .003, 0, None)
    nrm = k.relief(k.math('SUBTRACT', 1., loch), 1., .02, nrm)
    k.fertig(c, r, nrm)


def streifen(K, name, tex, breite, schritt, tief=.5, tint='akzent', hell=.72, punkte=0., dichte=.8):
    """Gestrichenes Blech mit senkrechten Fugen im Abstand `schritt` (Faltgitter, Blechtüren); punkte: Reihen kleiner Lüftungslöcher im Abstand"""
    k = K._neu(name, tint, dichte)
    c = k.farbmal(k.bild(K._tex(tex, 'color'), breite), tuple(float(hell / max(x, .02)) for x in K._mittel(tex)))
    f = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, schritt)), .5))
    fuge = k.spanne(f, .44, .5, 0, 1)
    c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, 1, tief)] * 3))
    h = k.math('SUBTRACT', 1., fuge)
    if punkte:
        px = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, punkte)), .5); py = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, punkte * 1.6)), .5)
        p = k.mal(k.spanne(k.math('SQRT', k.plus(k.mal(px, px), k.mal(k.mal(py, py), .3))), .22, .17, 0, 1), k.math('GREATER_THAN', k.y, 1.9))
        c = k.mix(p, c, (.01, .01, .01))
    c, r, nrm = K._altern(k, c, .55, .6, .1, .45, 0, (.16, .09, .05), .003, .5, (.25, .12, .06))
    nrm = k.relief(h, 1., .006, nrm)
    k.fertig(c, r, nrm)


def laub(K, name, farbe=(.035, .11, .02), hell=(.10, .22, .05)):
    """Blattwerk einer Topfpflanze"""
    k = K._neu(name, None, .6)
    c = k.mix(k.spanne(k.rauschen(16, 3, versatz=2.2), .35, .65), farbe, hell)
    k.fertig(c, .55, k.relief(k.rauschen(22, 2, versatz=5.1), 1., .03))


def lamellenglas(K, name):
    """Lamellenfenster: waagrechte Glasstreifen, schräg gestellt"""
    k = K._neu(name, None, .6)
    s = k.math('FRACT', k.math('DIVIDE', k.y, .11))
    c = k.mix(k.spanne(s, .0, .9), (.03, .04, .045), (.16, .19, .20))
    c = k.mix(k.spanne(s, .9, .97), c, (.008, .008, .008))
    k.fertig(c, .12, k.relief(s, 1., .02), glas=1.)


def grund(K):
    """Materialien, die jeder Backlauf braucht"""
    K.schrift = bpy.data.images.load(SCHRIFT)
    K.foto('putz', 'plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.7, var=.09, streifen=.55, relief=.7, kante=.006, dreck=DRECK, dichte=.6)
    K.foto('beton', 'Concrete036', 2.2, farbe=(1.05, 1.03, .98), schmutz=.75, var=.14, streifen=.7, moos=.25, relief=.6, kante=.006, dreck=DRECK, dichte=.6)
    K.glas('glas', vorhang=.5)
    K.eisen('eisen', rost=.5)
    K.farbton('dunkel', (.012, .012, .012), rau=.9, schmutz=0, var=0, dichte=.2)
    K.farbton('innen', (.05, .045, .04), rau=.9, schmutz=.3, var=.25, dichte=.25)
    K.farbton('topf', (.36, .15, .08), rau=.85, schmutz=.5, var=.2, dichte=.5)
    laub(K, 'blatt')
    for n_, f_ in (('tuch_w', (.72, .71, .68)), ('tuch_r', (.45, .07, .08)), ('tuch_b', (.10, .22, .42)), ('tuch_g', (.62, .50, .16))):
        K.farbton(n_, f_, rau=.9, schmutz=.25, var=.2, dichte=.45)


# ---------- Prüfen ohne Backen, Spielarten ----------
def probe(K, pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander: zum Prüfen von Form und Farbe, ohne zu backen"""
    sc = K.sc
    teile = [t for t in K.teile if not nur or t.name in nur]
    sp = max(1, math.ceil(math.sqrt(len(teile) * 2.0)))
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0)
        lo, hi = t.grenzen()
        ob.location = ((i % sp) * 5.4 - (lo[0] + hi[0]) / 2, 0, -(i // sp) * 5.4 - lo[1])
    zl = -(-len(teile) // sp)
    w = sc.world; w.use_nodes = True
    sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R(48); sky.sun_rotation = R(205); sky.sun_intensity = .35
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
    mitte = np.array(((sp - 1) * 2.7, 0, -(zl - 1) * 2.7 + 2.2))
    cam.data.ortho_scale = max(sp * 5.4, zl * 5.4 * 16 / 9) * 1.04
    from mathutils import Vector
    richt = Vector((.42, -1, .22)).normalized()
    cam.location = Vector(mitte) + richt * 60
    cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.exposure = -1.2
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print('Probe:', pfad, ' '.join('%d:%s' % (i, t.name) for i, t in enumerate(teile)))


def flaechen(K):
    """Druckt Dreiecke je Teil und wie viel Oberfläche jedes Teil in den Atlas bringt (mit der Dichte gewichtet)"""
    mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}
    jem, ges = {}, 0.
    for t in K.teile:
        v, roh_, gew = np.array(t.v, float), 0., 0.
        for idx, m, _ in t.f:
            q = v[idx]
            f_ = sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2
            roh_ += f_; gew += f_ * mi[m][1] ** 2
            jem[mi[m][0]] = jem.get(mi[m][0], 0.) + f_ * mi[m][1] ** 2
        ges += gew
        print('  %-20s %4d Dreiecke %6.1f m2  gewichtet %5.1f' % (t.name, sum(len(f[0]) - 2 for f in t.f), roh_, gew))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('%s: %d Teile, %d Dreiecke, gewichtete Fläche %.1f m2: bei 62 %% Füllung %.0f Punkte je Meter im 2048er Atlas' % (K.name, len(K.teile), sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile), ges, 2048 * math.sqrt(.62 / ges)))


def packtest(K, **pack):
    """Wickelt ab und packt wie rampe.fertig, ohne zu backen: druckt Füllung und Schärfe (zum Ausprobieren der Packweise)"""
    from bpy_extras.mesh_utils import mesh_linked_uv_islands
    N = K.atlas
    obs = [K._objekt(b, i * 9.) for i, b in enumerate(K.teile)]
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
    bpy.ops.uv.smart_project(angle_limit=R(66), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    gew = [m.get('dichte', 1.) for m in sorted(K.mats.values(), key=lambda m: m['i'])]

    def inseln(o):
        me = o.data
        uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        for insel in mesh_linked_uv_islands(me):
            ls = np.concatenate([np.arange(me.polygons[p].loop_start, me.polygons[p].loop_start + me.polygons[p].loop_total) for p in insel])
            yield me, uv, insel, ls
    for o in obs:
        me = o.data
        for me, uv, insel, ls in inseln(o):
            fl_i = sum(me.polygons[p].area for p in insel) or 1
            g = sum(me.polygons[p].area * gew[me.polygons[p].material_index] for p in insel) / fl_i
            mitte = uv[ls].mean(0); uv[ls] = mitte + (uv[ls] - mitte) * g
            me.uv_layers.active.data.foreach_set('uv', uv.ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    t0 = time.time()
    bpy.ops.uv.pack_islands(**{**dict(rotate=True, margin_method='FRACTION', margin=3 / N, shape_method='AABB'), **pack})
    bpy.ops.object.mode_set(mode='OBJECT')
    fl, uvf, n, lang = 0., 0., 0, []
    for o in obs:
        for me, uv, insel, ls in inseln(o):
            n += 1
            a3 = sum(me.polygons[p].area for p in insel); au = 0.
            for p in insel:
                q = uv[me.polygons[p].loop_start:me.polygons[p].loop_start + me.polygons[p].loop_total]
                au += abs(sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))) / 2
            fl += a3; uvf += au
            d = uv[ls].max(0) - uv[ls].min(0)
            lang.append((float(max(d)), o.name, a3, math.sqrt(au / max(a3, 1e-9)) * N, float(d[0] * N), float(d[1] * N), len(insel)))
    print('Packtest %s %s: %d Inseln, %.1f m2, Füllung %.0f %%, im Mittel %.0f Punkte je Meter (%.1f s)' % (K.name, pack, n, fl, uvf * 100, math.sqrt(uvf / fl) * N, time.time() - t0))
    for l in sorted(lang, reverse=True)[:14]:
        print('   lang %.3f  %-18s %5.1f m2  %4.0f P/m  %4.0f x %4.0f Punkte, %d Flächen' % l)
    for o in obs:
        bpy.data.objects.remove(o)


def schluss(K, selbst, arten, vorschau=None):
    """Backt den Bausatz und schreibt die Spielarten. selbst: Name der Hauptspielart (= Name des Bausatzes).
    arten: {Name: (Teileliste, Regeln, Kachelschlüssel)}; Teileliste: [(Teilname, {Angaben, die anders sind; None löscht})], ein Teil darf mehrfach vorkommen.
    Die GLB des Hauptbausatzes enthält alle Teile; die Spielarten verweisen mit "glb" darauf und haben keine eigene."""
    flaechen(K)
    if PROBE == '3':
        packtest(K)
        return
    if PROBE:
        if PROBE != '2':
            nur = os.environ.get('RAMPE_NUR')
            probe(K, os.path.join(os.path.dirname(SCHRIFT), 'probe_%s.png' % K.name), nur.split(',') if nur else None)
        return
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    # Der Backrand (8 Punkte) ist breiter als der halbe Abstand der Inseln (3 Punkte je Insel): der Rand eines später gebackenen Teils überschreibt
    # dann die Kante einer Nachbarinsel (gelbe Linie vom Schirm auf dem Ziegelpfeiler). Mit 5 Punkten bleibt jede Insel heil.
    backe = K._backe
    K._backe = lambda art, bild, proben, obs, aktiv=None, rand=8, **kw: backe(art, bild, proben, obs, aktiv=aktiv, rand=rand if aktiv else min(rand, 5), **kw)
    K.regeln = arten[selbst][1]
    K.fertig(None)
    alle = os.path.join(K.aus, K.name + '_alle.json')
    os.replace(os.path.join(K.aus, K.name + '.json'), alle)
    for name, (liste, regeln, kacheln) in arten.items():
        js = json.load(open(alle, encoding='utf-8'))
        nach = {t['name']: t for t in js['teile']}
        teile = []
        for tn, anders in liste:
            t = dict(nach[tn]); t.update(anders)
            teile.append({k: v for k, v in t.items() if v is not None})
        namen = {t['name'] for t in teile}
        js.update(name=name, regeln=regeln, teile=teile, kacheln={k: js['kacheln'][k] for k in kacheln})
        js['quellen'] = js['quellen'] + [{'id': 'Schrift der Schilder: Noto Sans Thai, Noto Sans CJK, Inter (liegen Blender bei; gebacken ist nur das Schriftbild)', 'quelle': 'https://projects.blender.org/blender/blender/src/branch/main/release/datafiles/fonts', 'lizenz': 'SIL Open Font License 1.1'}]
        if name != selbst:
            js['glb'] = selbst   # Spielarten teilen sich die Teile des Hauptbausatzes (dessen GLB enthält alle)
        json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(nach[n]['dreiecke'] for n in namen)))
    os.remove(alle)
    if vorschau:
        for t in K.teile:
            if getattr(t, 'vorschau_aus', False):
                t.rolle = 'aus'
        K.vorschau(*vorschau[0], **vorschau[1])


T = lambda name, **anders: (name, anders)


# ====================================================================== Backlauf 1: Ladenhauszeilen von heute
def stadt():
    K = Bausatz('suedostasien', a[0], a[1])
    grund(K)
    K.foto('putz_d', 'plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.7, var=.09, streifen=.55, relief=.7, kante=.006, dreck=DRECK, dichte=.3)
    K.foto('beton_d', 'Concrete036', 2.2, farbe=(1.05, 1.03, .98), schmutz=.75, var=.14, streifen=.7, relief=.6, kante=.006, dreck=DRECK, dichte=.3)
    K.foto('stahl', 'PaintedMetal012', 1.3, tint='akzent', hell=.72, schmutz=.6, var=.12, streifen=.45, relief=.6, kante=.003, dreck=(.16, .09, .05), dichte=.75)
    K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.42, farbe=(.95, 1., 1.04), schmutz=.75, var=.16, streifen=.5, relief=1.4, kante=.003, dreck=(.18, .12, .07), dichte=.6)
    K.foto('well', 'worn_corrugated_iron', 1.8, schmutz=.5, var=.12, streifen=.3, relief=1.5, kante=0, dreck=(.16, .10, .06), dichte=.42)
    K.foto('rostwell', 'rusty_corrugated_iron', 2.0, schmutz=.4, var=.12, streifen=.2, relief=1.5, kante=0, dreck=(.12, .08, .05), dichte=.32)
    streifen(K, 'falt', 'PaintedMetal012', 1.3, .155, punkte=.05)
    lochstein(K, 'lochstein')
    lamellenglas(K, 'lamglas')
    ware(K, 'ware')
    K.glas('glas_l', vorhang=0, farbe=(.05, .06, .06))
    K.farbton('alu', (.50, .51, .52), rau=.4, schmutz=.5, var=.08, dichte=.6)
    K.farbton('edelstahl', (.60, .61, .62), rau=.22, schmutz=.35, var=.1, dichte=.45)
    K.farbton('plastik', (.72, .71, .67), rau=.5, schmutz=.7, var=.1, dichte=.5)
    K.farbton('blau', (.03, .16, .50), rau=.45, schmutz=.45, var=.12, dichte=.4)
    K.farbton('pvc', (.36, .42, .50), rau=.5, schmutz=.6, var=.1, dichte=.4)
    K.farbton('kabel', (.014, .014, .016), rau=.6, schmutz=0, var=.1, dichte=.25)
    K.farbton('hocker_r', (.55, .05, .04), rau=.4, schmutz=.3, var=.1, dichte=.4)
    K.farbton('hocker_b', (.04, .18, .55), rau=.4, schmutz=.3, var=.1, dichte=.4)
    K.farbton('folie', (.66, .66, .66), rau=.5, tint='akzent', schmutz=.3, var=.08, dichte=.5)
    K.farbton('plane', (.06, .22, .52), rau=.75, schmutz=.5, var=.18, dichte=.4)
    GELB, ROT, BLAU, WEISS, GRUEN, BRAUN, CREME = (.80, .55, .03), (.50, .025, .02), (.025, .09, .36), (.82, .81, .76), (.02, .25, .10), (.16, .07, .03), (.78, .70, .50)
    # Schilderbänder über dem Laden: Tafel von x = .25 bis 3.75, y = -.95 bis -.13 unter der Geschossgrenze. Schriftfelder immer 4:1 wie im Schriftbogen
    F = lambda wort, xm, ym, h, farbe: (wort, xm - 2 * h, ym - h / 2, 4 * h, h, farbe)
    schild(K, 's_la_a', [F('KEDAI KOPI', 2.0, -.56, .74, CREME)], BRAUN, streif=(-.22, -.17, (.75, .20, .03)))
    schild(K, 's_la_b', [F('MINI MART', 2.0, -.56, .56, WEISS)], GRUEN, streif=(-.87, -.82, ROT))
    schild(K, 's_la_v', [F('LAUNDRY', .6, 5.76, .22, WEISS), F('SALON', .6, 5.34, .22, GELB), F('FOTOCOPY', .6, 4.92, .22, WEISS)], BLAU, achse='z')
    schild(K, 's_la_c', [F('BENGKEL MOTOR', 2.0, -.54, .60, GELB)], ROT)
    schild(K, 's_la_w', [F('APOTEK', .49, 3.86, .165, GRUEN), F('TOKO', .49, 3.24, .165, ROT)], WEISS, achse='z', streif=(3.52, 3.58, GRUEN))
    schild(K, 's_th_c', [F('ตัดผม', 2.0, -.54, .62, WEISS)], GRUEN)
    schild(K, 's_th_w', [F('ผลไม้', .49, 3.86, .165, ROT), F('ซักรีด', .49, 3.24, .165, BLAU)], GELB, achse='z', streif=(3.52, 3.58, ROT))
    schild(K, 's_vn_c', [F('BÁNH MÌ', 2.0, -.54, .62, BRAUN)], CREME, streif=(-.86, -.82, ROT))
    schild(K, 's_vn_w', [F('CẮT TÓC', .49, 3.86, .165, WEISS), F('CƠM TẤM', .49, 3.24, .165, GELB)], BLAU, achse='z', streif=(3.52, 3.58, WEISS))
    schild(K, 's_th_a', [F('ร้านอาหาร', 2.0, -.55, .78, ROT)], GELB, streif=(-.20, -.16, BLAU))
    schild(K, 's_th_b', [F('ซ่อมรถ', 2.0, -.58, .58, WEISS)], BLAU, streif=(-.87, -.83, GELB))
    schild(K, 's_th_v', [F('ร้านทอง', .6, 5.74, .22, GELB), F('กาแฟ', .6, 5.34, .22, GELB), F('ขายยา', .6, 4.94, .22, GELB)], ROT, achse='z')
    schild(K, 's_vn_a', [F('CƠM BÌNH DÂN', 2.0, -.54, .8, GELB)], ROT)
    schild(K, 's_vn_b', [F('TẠP HÓA', 2.0, -.50, .40, BLAU), F('CÀ PHÊ', 2.0, -.76, .22, ROT)], WEISS, streif=(-.36, -.33, BLAU))
    schild(K, 's_vn_v', [F('NHÀ THUỐC', .6, 5.74, .22, WEISS), F('SỬA XE', .6, 5.34, .22, GELB), F('PHỞ BÒ', .6, 4.94, .22, WEISS)], GRUEN, achse='z')

    G, EG = 3.4, 3.9
    FA = [(.07, 0), (.07, .02), (0, .02), (0, -.16)]   # schmale Putzfasche, läuft 16 cm in die Laibung

    def rahmen(b, L, nx, tief=.16, mat='alu', kaempfer=None, glas='glas'):
        """Aluminiumfenster: Rahmen, Pfosten, Glas"""
        xs, ys = [p[0] for p in L], [p[1] for p in L]
        x0, x1, y0, y1, z = min(xs), max(xs), min(ys), max(ys), -tief
        b.scheibe(L, z - .03, glas)
        b.zug([(0, z), (-.045, z), (-.045, z - .03)], L, mat)
        for i in range(1, nx):
            x = x0 + (x1 - x0) * i / nx
            b.quader(x - .028, y0, z - .03, x + .028, y1, z + .006, mat, ohne='hou')
        if kaempfer:
            b.quader(x0, kaempfer - .03, z - .03, x1, kaempfer + .03, z + .008, mat, ohne='hlr')

    # ---------- Obergeschoss, Familie balkon: Fenstertür über die Hausbreite, davor ein Balkon (Röhrenhaus) ----------
    WT, HT, BX, BZ = 2.4, 2.45, 1.62, .95
    LT = RE(WT, HT)

    def balkon(name, gewicht, gel, **meta):
        b = K.teil(name, 'og', loch=LT, sitz=.04, gewicht=gewicht, familie='balkon', **meta)
        b.zug(FA, LT, 'putz')
        rahmen(b, LT, 4, kaempfer=2.02)
        b.quader(-BX, -.14, 0, BX, 0, BZ, 'beton', ohne='h')
        if gel == 'stab':   # Stahlstäbe, gestrichen
            for i in range(1, 20):
                x = -BX + i * 2 * BX / 20
                stange(b, (x, .1, BZ - .03), (x, .98, BZ - .03), .016, 'stahl')
            for s in (-1, 1):
                for j in range(1, 5):
                    stange(b, (s * (BX - .03), .1, j * BZ / 5 - .03), (s * (BX - .03), .98, j * BZ / 5 - .03), .016, 'stahl')
                b.quader(s * BX - (.05 if s > 0 else 0), .98, 0, s * BX + (.05 if s < 0 else 0), 1.02, BZ - .05, 'stahl', ohne='hv')
                b.quader(s * BX - (.04 if s > 0 else 0), .07, 0, s * BX + (.04 if s < 0 else 0), .10, BZ - .05, 'stahl', ohne='hvu')
            b.quader(-BX, .98, BZ - .05, BX, 1.02, BZ, 'stahl'); b.quader(-BX, .07, BZ - .045, BX, .10, BZ - .01, 'stahl', ohne='u')
        elif gel == 'rohr':   # Edelstahlrohre waagrecht
            for y in (.28, .52, .76, 1.0):
                d = .05 if y == 1.0 else .03
                stange(b, (-BX + .03, y, BZ - .03), (BX - .03, y, BZ - .03), d, 'edelstahl')
                for s in (-1, 1):
                    stange(b, (s * (BX - .03), y, 0), (s * (BX - .03), y, BZ - .03), d, 'edelstahl')
            for x in (-BX + .03, -.54, .54, BX - .03):
                stange(b, (x, 0, BZ - .03), (x, 1.0, BZ - .03), .04, 'edelstahl')
        else:   # gemauerte Brüstung mit Lochsteinen
            b.quader(-BX, 0, BZ - .11, BX, .86, BZ, 'putz', ohne='uo'); b.quader(-BX - .015, .86, BZ - .13, BX + .015, .94, BZ + .02, 'putz')
            wq(b, -BX + .2, .2, BX - .2, .8, BZ + .002, 'lochstein')
            for s in (-1, 1):
                x0, x1 = (BX - .11, BX) if s > 0 else (-BX, -BX + .11)
                b.quader(x0, 0, 0, x1, .86, BZ - .11, 'putz', ohne='uohv'); b.quader(x0 - .015, .86, 0, x1 + .015, .94, BZ - .13, 'putz', ohne='hv')
                sq(b, s * (BX + .002), .2, .8, .1, BZ - .2, 'lochstein', s)
        return b

    b = balkon('og_balkon_a', 5, 'stab')
    pflanze(b, -1.3, 0, .62, .15, .55); pflanze(b, 1.2, 0, .68, .13, .38)
    klima(b, 1.02, .0, .06)
    b = balkon('og_balkon_b', 4, 'stein')
    pflanze(b, -.9, .94, BZ - .06, .12, .34); pflanze(b, .3, .94, BZ - .06, .14, .46); pflanze(b, 1.25, .94, BZ - .06, .11, .30)
    b = balkon('og_balkon_c', 3.5, 'rohr')   # mit Wellblechvordach und Wäsche
    fl(b, [(-BX - .05, 2.56, .02), (BX + .05, 2.56, .02), (BX + .05, 2.22, BZ + .25), (-BX - .05, 2.22, BZ + .25)], 'well', (0, 1, .3), True)
    for x in (-BX + .1, 0, BX - .1):
        stange(b, (x, 2.52, .02), (x, 2.20, BZ + .22), .03, 'eisen'); stange(b, (x, 2.0, .02), (x, 2.3, BZ * .8), .025, 'eisen')
    stange(b, (-BX + .05, 1.72, BZ - .1), (BX - .05, 1.72, BZ - .1), .02, 'edelstahl')
    for x0, x1, y0, mt in ((-1.4, -.95, 1.0, 'tuch_w'), (-.85, -.35, .82, 'tuch_b'), (-.2, .2, 1.12, 'tuch_r'), (.35, .95, .9, 'tuch_w'), (1.02, 1.4, 1.08, 'tuch_g')):
        tuch(b, x0, x1, y0, 1.71, BZ - .1, mt)
    klima(b, -1.1, .0, .06)

    # ---------- Familie band: Fensterband im Betonrahmen (Bangkok), Stahlkäfig ----------
    WB, HB, SB = 2.6, 1.42, .98
    LB = RE(WB, HB)

    def kasten(b, aus=.42):
        """Betonrahmen um das Fensterband: Sonnenblende oben, Wangen, Bank"""
        b.quader(-WB / 2 - .12, HB, 0, WB / 2 + .12, HB + .1, aus, 'beton', ohne='h')
        for s in (-1, 1):
            b.quader(s * (WB / 2 + .12) - (.1 if s > 0 else 0), -.1, 0, s * (WB / 2 + .12) + (.1 if s < 0 else 0), HB, aus * .8, 'beton', ohne='ho')
        b.quader(-WB / 2 - .02, -.1, 0, WB / 2 + .02, 0, aus * .5, 'beton', ohne='hlr')
        b.laibung(LB, .14, 'putz')

    b = K.teil('og_band_a', 'og', loch=LB, sitz=SB, gewicht=5, familie='band')
    kasten(b); rahmen(b, LB, 4, tief=.14)
    b = K.teil('og_band_b', 'og', loch=LB, sitz=SB, gewicht=3.5, familie='band')   # Lamellenglas, Klimagerät auf Konsolen darunter
    kasten(b); rahmen(b, LB, 4, tief=.14, glas='lamglas')
    klima(b, .55, -.78, .05)
    for x in (.3, .8):
        b.quader(x - .02, -.82, 0, x + .02, -.78, .36, 'eisen', ohne='h')
    seil(b, [(.2, -.5, .03), (.16, -.9, .03), (.18, -1.0, .03)], .025, 'pvc', 2)
    b = K.teil('og_kaefig', 'og', loch=LB, sitz=SB, gewicht=3.5, familie='band')   # Stahlkäfig vor dem Fenster, voll mit Pflanzen und Wäsche
    b.zug(FA, LB, 'putz'); rahmen(b, LB, 4, tief=.14)
    KX, KZ, K0, K1 = 1.5, .72, -.3, 1.52
    dq(b, -KX, KX, K0, 0, KZ, 'stahl', 1, True)
    fl(b, [(-KX - .04, K1 + .12, 0), (KX + .04, K1 + .12, 0), (KX + .04, K1 - .02, KZ + .12), (-KX - .04, K1 - .02, KZ + .12)], 'well', (0, 1, .2), True)
    for i in range(19):
        x = -KX + i * 2 * KX / 18
        stange(b, (x, K0, KZ), (x, K1, KZ), .014, 'stahl')
    for s in (-1, 1):
        for z in (KZ * .33, KZ * .66):
            stange(b, (s * KX, K0, z), (s * KX, K1, z), .014, 'stahl')
    for y in (K0, .35, 1.0, K1):
        stange(b, (-KX, y, KZ), (KX, y, KZ), .022, 'stahl')
        for s in (-1, 1):
            stange(b, (s * KX, y, 0), (s * KX, y, KZ), .022, 'stahl')
    pflanze(b, -1.15, K0, .42, .14, .5); pflanze(b, -.55, K0, .5, .11, .3); pflanze(b, 1.15, K0, .45, .13, .62)
    stange(b, (-KX, 1.34, KZ - .16), (KX, 1.34, KZ - .16), .018, 'edelstahl')
    for x0, x1, y0, mt in ((-.2, .25, .62, 'tuch_r'), (.32, .8, .5, 'tuch_w'), (.86, 1.2, .7, 'tuch_b')):
        tuch(b, x0, x1, y0, 1.33, KZ - .16, mt)

    # ---------- Familie loggia: eingezogener Balkon ----------
    WL, HL, TL = 3.0, 2.55, 1.05
    LL = RE(WL, HL)

    def loggia(name, gewicht):
        b = K.teil(name, 'og', loch=LL, sitz=.04, gewicht=gewicht, familie='loggia')
        sq(b, -WL / 2, 0, HL, -TL, 0, 'putz', 1); sq(b, WL / 2, 0, HL, -TL, 0, 'putz', -1)
        dq(b, -WL / 2, WL / 2, 0, -TL, 0, 'beton_d', 1); dq(b, -WL / 2, WL / 2, HL, -TL, 0, 'putz_d', -1)
        wq(b, -WL / 2, 0, WL / 2, HL, -TL, 'putz')
        wq(b, -1.25, .02, -.35, 2.1, -TL + .02, 'glas'); wq(b, .1, .95, 1.3, 2.1, -TL + .02, 'glas')   # Tür und Fenster an der Rückwand
        for x0, x1, y0 in ((-1.3, -.3, .02), (.05, 1.35, .9)):
            for xa, xb, ya, yb in ((x0, x0 + .05, y0, 2.15), (x1 - .05, x1, y0, 2.15), (x0, x1, 2.1, 2.15), ((x0 + x1) / 2 - .025, (x0 + x1) / 2 + .025, y0, 2.1)):
                wq(b, xa, ya, xb, yb, -TL + .035, 'alu')
        b.quader(-WL / 2, 0, -.12, WL / 2, .9, 0, 'putz', ohne='lru'); b.quader(-WL / 2, .9, -.15, WL / 2, .96, .03, 'beton', ohne='lr')
        return b

    b = loggia('og_loggia_a', 4)
    pflanze(b, -1.1, .96, -.06, .13, .42); pflanze(b, .8, .96, -.06, .12, .3)
    klima(b, .7, .02, -TL + .04)
    b = loggia('og_loggia_b', 3.5)   # ganz vergittert, mit Wäsche
    for i in range(1, 19):
        x = -WL / 2 + i * WL / 19
        stange(b, (x, .96, -.05), (x, HL, -.05), .014, 'stahl')
    for y in (1.5, 2.05):
        stange(b, (-WL / 2, y, -.05), (WL / 2, y, -.05), .022, 'stahl')
    stange(b, (-WL / 2, 2.2, -.45), (WL / 2, 2.2, -.45), .02, 'edelstahl')
    for x0, x1, y0, mt in ((-1.3, -.8, 1.3, 'tuch_w'), (-.7, -.2, 1.15, 'tuch_g'), (-.1, .3, 1.45, 'tuch_b'), (.4, .95, 1.2, 'tuch_w'), (1.0, 1.35, 1.4, 'tuch_r')):
        tuch(b, x0, x1, y0, 2.19, -.45, mt)

    # schmales Fenster: für Seitenwände und schmale Felder
    LS_ = RE(1.0, 1.3)
    b = K.teil('og_schmal', 'og', loch=LS_, sitz=1.0, gewicht=.6, familie='balkon')
    b.zug(FA, LS_, 'putz'); rahmen(b, LS_, 2, tief=.14)
    b.quader(-.6, 1.3, 0, .6, 1.38, .3, 'beton', ohne='h'); b.quader(-.56, -.07, 0, .56, 0, .06, 'beton', ohne='h')
    b.gitter(-.5, 0, .5, 1.3, -.05, 5, 3, 'eisen', d=.014)

    # ---------- Erdgeschoss zur Straße (art tuer: eins je Haus): Faltgitter, offener Laden, Rolltor, Glasfront ----------
    WS, HS = 3.1, 2.95
    LS = RE(WS, HS)
    FS = [(.05, 0), (.05, .02), (0, .02), (0, -.2)]

    def zickzack(b, x0, x1, n, z=-.12, t=.05, y0=.03, y1=HS - .16):
        for i in range(n):
            xa, xb = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            za, zb = (z, z - t) if i % 2 == 0 else (z - t, z)
            fl(b, [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], 'falt', (0, 0, 1))

    def rampe_(b):
        fl(b, [(-1.25, .0, 0), (1.25, .0, 0), (1.25, -.03, .5), (-1.25, -.03, .5)], 'beton_d', (0, 1, .2))   # kleine Betonrampe fürs Moped

    def schiene(b):
        b.quader(-WS / 2, HS - .16, -.2, WS / 2, HS, -.05, 'stahl', ohne='hlro')

    def laden_innen(b, tief=1.7):
        sq(b, -WS / 2, 0, HS, -tief, -.2, 'ware', 1); sq(b, WS / 2, 0, HS, -tief, -.2, 'ware', -1)
        wq(b, -WS / 2, 0, WS / 2, HS, -tief, 'ware'); dq(b, -WS / 2, WS / 2, 0, -tief, -.2, 'innen', 1); dq(b, -WS / 2, WS / 2, HS, -tief, -.2, 'dunkel', -1)

    b = K.teil('eg_falt', 'eg', art='tuer', loch=LS, sitz=.03, gewicht=4, boden=1, breit=1)   # Faltgitter geschlossen
    b.zug(FS, LS, 'beton'); zickzack(b, -WS / 2, WS / 2, 20); schiene(b); rampe_(b)
    b = K.teil('eg_halb', 'eg', art='tuer', loch=LS, sitz=.03, gewicht=3, boden=1, breit=1)   # halb aufgeschoben: dahinter der dunkle Laden
    b.zug(FS, LS, 'beton'); zickzack(b, -WS / 2, -.1, 10); zickzack(b, WS / 2 - .3, WS / 2, 6); schiene(b); rampe_(b); laden_innen(b)
    b.quader(.15, 0, -1.0, 1.15, .92, -.45, 'ware', ohne='hu'); dq(b, .12, 1.18, .93, -1.02, -.43, 'alu', 1)   # Theke
    b = K.teil('eg_offen', 'eg', art='tuer', loch=LS, sitz=.03, gewicht=4, boden=1, breit=1)   # offen: Regale, Ware an der Decke, Hocker davor
    b.zug(FS, LS, 'beton'); zickzack(b, -WS / 2, -WS / 2 + .22, 4); zickzack(b, WS / 2 - .22, WS / 2, 4); schiene(b); rampe_(b); laden_innen(b)
    wq(b, -1.2, 2.3, 1.2, 2.78, -.1, 'ware', True)   # hängende Tütenware
    b.quader(-1.25, 0, -.75, -.45, .8, -.3, 'ware', ohne='hu'); dq(b, -1.25, -.45, .8, -.75, -.3, 'ware', 1)
    b.quader(.55, 0, -.9, 1.2, 1.75, -.35, 'plastik', ohne='hu'); wq(b, .6, .12, 1.15, 1.6, -.345, 'glas_l')   # Kühlschrank
    for x, z, mt, hh in ((-.2, .25, 'hocker_r', .46), (.25, .32, 'hocker_b', .46), (.22, .32, 'hocker_r', .52)):
        b.dreh([(.20, 0), (.15, hh), (0, hh)], x, z, 4, mt, y0=-.03)
    b = K.teil('eg_roll', 'eg', art='tuer', loch=RE(2.6, 2.75), sitz=.03, gewicht=2.5, boden=1)   # Rolltor zu
    b.zug(FS, RE(2.6, 2.75), 'beton'); wq(b, -1.3, 0, 1.3, 2.5, -.12, 'rolltor'); b.quader(-1.3, 2.5, -.2, 1.3, 2.75, -.02, 'rolltor', ohne='hlro')
    for s in (-1, 1):
        b.quader(s * 1.3 - (.05 if s > 0 else 0), 0, -.14, s * 1.3 + (.05 if s < 0 else 0), 2.5, -.08, 'alu', ohne='hou')
    b = K.teil('eg_glas', 'eg', art='tuer', loch=LS, sitz=.03, gewicht=2, boden=1, breit=1)   # kleiner Markt mit Glasfront
    b.zug(FS, LS, 'beton'); rahmen(b, LS, 4, tief=.14, kaempfer=2.3, glas='glas_l')
    wq(b, -WS / 2 + .05, .85, WS / 2 - .05, 1.05, -.165, 'folie'); wq(b, -WS / 2 + .05, 2.36, WS / 2 - .05, 2.9, -.165, 'folie')
    wq(b, -WS / 2 + .05, .04, WS / 2 - .05, .3, -.165, 'alu')
    # Seiten und Rückseite
    LG = RE(1.1, 1.15)
    b = K.teil('eg_fenster', 'eg', art='fenster', loch=LG, sitz=1.3, gewicht=3)   # Lamellenfenster hinter Gitter
    b.zug(FA, LG, 'putz'); rahmen(b, LG, 2, tief=.14, glas='lamglas'); b.gitter(-.55, 0, .55, 1.15, -.05, 6, 3, 'eisen', d=.014)
    b.quader(-.62, 1.15, 0, .62, 1.22, .28, 'beton', ohne='h')
    LD = RE(.95, 2.1)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LD, sitz=.06, gewicht=1.5, boden=1)   # Blechtür zum Hof
    b.zug(FA, LD, 'putz'); b.scheibe(LD, -.14, 'falt'); b.quader(-.52, -.06, 0, .52, 0, .25, 'beton_d', ohne='hu')

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=2.0)   # auskragende Dachplatte, schwarz verwittert
    b.profil([(0, -.14), (.40, -.14), (.42, -.11), (.42, -.02), (.38, 0), (0, 0)], 0, 2.0, 'beton')
    b = K.teil('ecke', 'ecke')   # Betonrippe an der Hausgrenze
    b.quader(-.08, 0, 0, .08, G, .2, 'putz', ohne='hou')
    b = K.teil('lauf_vordach', 'lauf', breite=4.0, ebene=[1], anteil=.4, vorn=1)   # Wellblechvordach über dem Laden
    fl(b, [(0, -.06, .02), (4, -.06, .02), (4, -.6, 1.4), (0, -.6, 1.4)], 'well', (0, 1, .3), True)
    for x in (.12, 2.0, 3.88):
        stange(b, (x, -.1, .02), (x, -.62, 1.38), .04, 'eisen'); stange(b, (x, -.95, .02), (x, -.5, 1.05), .03, 'eisen')
    b = K.teil('lauf_plane', 'lauf', breite=4.0, ebene=[1], anteil=.14, vorn=1)   # blaue Plane als Sonnenschutz, hängt durch
    for xa, xb, ya, yb in ((.15, 2.0, -.62, -.78), (2.0, 3.85, -.78, -.64)):
        fl(b, [(xa, -.1, .03), (xb, -.1, .03), (xb, yb, 1.7), (xa, ya, 1.7)], 'plane', (0, 1, .3), True)
    for x in (.15, 3.85):
        stange(b, (x, -.63, 1.7), (x, -1.5, 1.72), .014, 'kabel')   # Schnüre mit Gewicht an den Ecken
    # Kabelbündel: hängen an Auslegern vor den Balkonen von Haus zu Haus
    b = K.teil('lauf_kabel', 'lauf', breite=4.3, ebene=[1], anteil=.85, vorn=1)
    stange(b, (.08, .22, 0), (.08, .22, 1.36), .045, 'eisen'); stange(b, (.08, -.4, 0), (.08, .2, 1.05), .035, 'eisen')
    b.quader(.0, -.02, 1.08, .18, .22, 1.3, 'plastik')
    rnd = random.Random(11)
    for i in range(7):
        y, z, d = .24 + (i % 4) * .055, 1.12 + (i % 3) * .075, (.05 if i < 2 else .022)
        seil(b, haenge((.08, y, z), (4.38, y, z), .14 + rnd.random() * .34, 4 if i < 2 else 3), d, 'kabel', 3 if i < 2 else 2)
    ring = [(.5 + .2 * math.cos(t), -.02 + .24 * math.sin(t), 1.2 + .03 * math.cos(3 * t)) for t in np.linspace(0, 2 * math.pi, 9)]
    seil(b, ring, .045, 'kabel', 3)   # aufgerollte Reserve
    seil(b, [(.08, .22, 1.2), (.3, .9, .6), (.42, 1.6, .04)], .02, 'kabel', 2)   # Hausanschluss
    # Schilderbänder (je Sprache zwei; liegen in verschiedenen Ebenen, falls ein Haus beide bekommt)
    for land, ant in (('la', 1), ('th', 1), ('vn', 1)):
        b = K.teil('lauf_schild_%s_a' % land, 'lauf', breite=4.0, ebene=[1], anteil=.32 * ant, vorn=1)
        b.quader(.25, -.95, .03, 3.75, -.13, .08, 's_%s_a' % land, ohne='h')
        b = K.teil('lauf_schild_%s_c' % land, 'lauf', breite=4.0, ebene=[1], anteil=.25 * ant, vorn=1)   # zweite Tafel, etwas kleiner: hängt notfalls vor der ersten
        b.quader(.5, -.88, .09, 3.5, -.2, .14, 's_%s_c' % land, ohne='h')
        b = K.teil('lauf_schild_%s_b' % land, 'lauf', breite=4.0, ebene=[1], anteil=.25 * ant, vorn=1)   # Leuchtkasten
        b.quader(.7, -.9, .15, 3.3, -.3, .34, 's_%s_b' % land, ohne='h')
        for x in (1.1, 2.9):
            stange(b, (x, -.3, .17), (x, -.12, .02), .025, 'eisen')
        # Nasenschild an der Hausgrenze: quer zur Wand, hängt zwischen erstem und zweitem Obergeschoss (Ursprung am Boden)
        b = K.teil('anbau_schild_%s' % land, 'anbau', platz='rand', anteil=.15, fern=1)
        b.quader(-.07, 4.62, .14, .07, 6.06, 1.06, 's_%s_v' % land)
        for y in (4.75, 5.9):
            stange(b, (0, y, 0), (0, y, .16), .035, 'eisen')
        b = K.teil('anbau_schild_%s_w' % land, 'anbau', platz='rand', anteil=.12, fern=1)   # zweites, kleineres Nasenschild tiefer
        b.quader(-.06, 2.92, .14, .06, 4.18, .84, 's_%s_w' % land)
        for y in (3.05, 4.05):
            stange(b, (0, y, 0), (0, y, .16), .035, 'eisen')
    b = K.teil('anbau_rohr', 'anbau', platz='rand', anteil=.5, dehnen=1)   # Fallrohr aus PVC und ein Kabelrohr daneben
    b.dreh([(.045, 0), (.045, G)], .12, .06, 5, 'pvc'); stange(b, (.24, 0, .02), (.24, G, .02), .03, 'plastik')

    # ---------- Laubengang der neueren Zeilen: schlichter Betonpfeiler und Unterzug ----------
    AW, AH, AT = 4.0, EG, .45
    b = K.teil('arkade_beton', 'arkade', breite=AW, loch=RE(AW - .44, 3.3), boden=1)
    b.quader(-AW / 2, 0, -AT, -AW / 2 + .22, 3.3, 0, 'putz', ohne='lou'); b.quader(AW / 2 - .22, 0, -AT, AW / 2, 3.3, 0, 'putz', ohne='rou')
    b.quader(-AW / 2, 3.3, -AT, AW / 2, AH, 0, 'putz', ohne='lro')

    # ---------- Dach ----------
    def gestell(b, x0, x1, z0, z1, h):
        for x in (x0, x1):
            for z in (z0, z1):
                stange(b, (x, -.1, z), (x, h, z), .05, 'eisen')
        for z in (z0, z1):
            stange(b, (x0, h, z), (x1, h, z), .05, 'eisen')

    b = K.teil('dach_tank_steh', 'dach', art='kamin', gewicht=3)   # stehender Edelstahltank auf Stahlgestell
    gestell(b, -.5, .5, -.5, .5, 1.1)
    b.dreh([(.0, 1.1), (.52, 1.1), (.52, 2.45), (.47, 2.58), (.16, 2.68), (.16, 2.74), (0, 2.74)], 0, 0, 10, 'edelstahl')
    stange(b, (.3, -.1, .6), (.3, 1.3, .6), .04, 'pvc')
    b = K.teil('dach_tank_lieg', 'dach', art='kamin', gewicht=3)   # liegender Edelstahltank auf Böcken
    gestell(b, -.85, .85, -.38, .38, .75)
    walze(b, -.95, .95, 1.25, 0, .5, 10, 'edelstahl')
    b.dreh([(.14, 0), (.14, .08), (0, .08)], 0, 0, 6, 'edelstahl', y0=1.74)
    stange(b, (-.6, -.1, .5), (-.6, .9, .5), .04, 'pvc')
    b = K.teil('dach_tank_blau', 'dach', art='kamin', gewicht=2.5)   # blauer Kunststofftank auf einem Betonsockel
    b.quader(-.6, -.1, -.6, .6, .35, .6, 'beton_d', ohne='u')
    b.dreh([(.55, .35), (.58, .5), (.55, .9), (.58, 1.05), (.55, 1.5), (.5, 1.62), (.2, 1.72), (.2, 1.8), (0, 1.8)], 0, 0, 8, 'blau')
    b = K.teil('dach_schuppen', 'dach', art='kamin', gewicht=3)   # Wellblechdach auf Stahlstützen über der Dachterrasse
    for x in (-1.6, 1.6):
        stange(b, (x, -.1, -1.3), (x, 2.5, -1.3), .06, 'eisen'); stange(b, (x, -.1, 1.3), (x, 2.05, 1.3), .06, 'eisen')
        stange(b, (x, 2.5, -1.3), (x, 2.05, 1.3), .05, 'eisen')
    fl(b, [(-1.85, 2.6, -1.5), (1.85, 2.6, -1.5), (1.85, 2.02, 1.55), (-1.85, 2.02, 1.55)], 'rostwell', (0, 1, 0), True)
    stange(b, (-1.6, 1.5, 1.25), (1.6, 1.5, 1.25), .02, 'kabel')
    for x0, x1, y0, mt in ((-1.3, -.7, .7, 'tuch_w'), (-.5, .0, .9, 'tuch_r'), (.2, .9, .6, 'tuch_b'), (1.0, 1.4, .95, 'tuch_w')):
        tuch(b, x0, x1, y0, 1.49, 1.25, mt)
    b = K.teil('dach_haus', 'dach', art='kamin', gewicht=2)   # Treppenhäuschen mit Blechtür, Antenne
    b.quader(-1.1, -.1, -1.3, 1.1, 2.3, 1.3, 'putz_d', ohne='uo')
    fl(b, [(-1.25, 2.5, -1.45), (1.25, 2.5, -1.45), (1.25, 2.25, 1.45), (-1.25, 2.25, 1.45)], 'rostwell', (0, 1, 0), True)
    wq(b, -.45, 0, .45, 1.95, 1.305, 'falt')
    stange(b, (.9, 2.3, -1.0), (.9, 4.6, -1.0), .04, 'eisen')
    for y, l in ((4.5, .5), (4.3, .6), (4.1, .7), (3.9, .8)):
        stange(b, (.9 - l / 2, y, -1.0), (.9 + l / 2, y, -1.0), .02, 'eisen')

    # ---------- Kachelbare Flächen ----------
    if not PROBE:
        kachel(K, 'wand', 'plastered_wall', 2.0, hell=.82)
        kachel(K, 'mauer', 'Concrete036', 2.2, hell=.42)                 # unter abgeplatztem Putz: grauer Beton
        kachel(K, 'dach', 'Concrete036', 4.0, hell=.6, orm=True)         # feuchter, fleckiger Estrich

    # ---------- Regeln ----------
    regeln = {
        'feld': [3.3, 4.6], 'geschoss': G, 'erdgeschoss': EG, 'rand': .26,
        'wand': {'name': 'putz', 'kachel': 'wand', 'mauer': 'mauer', 'abplatzen': .12, 'feucht': .8, 'algen': .7, 'flecken': .9},
        'brandwand': {'farbe': '#a09b8e'},
        'farben': {'wand': ['#e9e3d2', '#ded7c4', '#efe6c8', '#e6d9a8', '#cfe3d0', '#bfdcd6', '#c9d8e6', '#e8c9c2', '#f0d2b0', '#d9d4cc', '#e3ddd0', '#f2ecdc', '#e4c98f', '#b9d2c0'],
                   'akzent': ['#2f5f9a', '#2f7a55', '#7a7f84', '#6e2b24', '#2a7f86', '#5a4630', '#5f93c4', '#8a8f93', '#3f6d4a']},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farbe': '#b9b4a8', 'farben': ['#b9b4a8', '#a9a69c', '#c4bcaa', '#9fa39c', '#b3a694'], 'kamine': 1.6, 'attika': .9},
        'haus': {'breite': [3.9, 5.3], 'traufsprung': 3.2},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0,
        'tueren': {'abstand': 3.9, 'mitte': .5, 'wand': 2.9}, 'arkade': {'anteil': .16, 'tiefe': 2.4}, 'hof': {'fenster': .6},
    }
    OG = lambda bal, band, log: [T('og_balkon_a', gewicht=5 * bal), T('og_balkon_b', gewicht=4 * bal), T('og_balkon_c', gewicht=3.5 * bal), T('og_schmal'),
                                 T('og_band_a', gewicht=5 * band), T('og_band_b', gewicht=3.5 * band), T('og_kaefig', gewicht=3.5 * band), T('og_schmal', familie='band'),
                                 T('og_loggia_a', gewicht=4 * log), T('og_loggia_b', gewicht=3.5 * log), T('og_schmal', familie='loggia')]
    EGT = [T('eg_falt'), T('eg_halb'), T('eg_offen'), T('eg_roll'), T('eg_glas'), T('eg_fenster'), T('eg_tor')]
    REST = [T('sims'), T('ecke'), T('lauf_vordach'), T('lauf_plane'), T('lauf_kabel'), T('anbau_rohr'), T('arkade_beton')]
    SCH = lambda land: [T('lauf_schild_%s_a' % land), T('lauf_schild_%s_b' % land), T('lauf_schild_%s_c' % land), T('anbau_schild_%s' % land), T('anbau_schild_%s_w' % land)]
    DACH = lambda **g: [T('dach_' + n, gewicht=w) for n, w in g.items()]
    mit = lambda **k: {**regeln, **k}
    arten = {
        'suedostasien': (OG(1, 1, 1) + EGT + REST + SCH('la') + DACH(tank_blau=3, tank_steh=1.5, schuppen=3, haus=2), regeln, ['wand', 'mauer', 'dach']),
        'suedostasien_th': (OG(.6, 1.5, 1) + EGT + REST + SCH('th') + DACH(tank_steh=3, tank_blau=1.5, schuppen=3, haus=2), mit(arkade={'anteil': .1, 'tiefe': 2.4}), ['wand', 'mauer', 'dach']),
        'suedostasien_vn': (OG(2.2, .5, .8) + EGT + REST + SCH('vn') + DACH(tank_lieg=4, schuppen=3, haus=2.5), mit(arkade={'anteil': 0, 'tiefe': 2.4}, haus={'breite': [3.8, 4.9], 'traufsprung': 4.2},
                            farben={'wand': ['#efe2b0', '#e9d691', '#f0e6c8', '#cfe3cf', '#b9dccb', '#c7d9ea', '#edc9c0', '#f3ecdc', '#e3ddd0', '#e7c78d', '#d2e0b8', '#e9e3d2'], 'akzent': regeln['farben']['akzent']}), ['wand', 'mauer', 'dach']),
    }
    reihen = [['eg_falt', 'eg_halb', 'eg_offen', 'eg_roll', 'eg_glas', 'eg_fenster'], ['og_balkon_a', 'og_balkon_b', 'og_balkon_c', 'og_band_a', 'og_band_b', 'og_kaefig'],
              ['og_loggia_a', 'og_loggia_b', 'og_schmal', 'dach_tank_steh', 'dach_tank_lieg', 'dach_schuppen']]
    schluss(K, 'suedostasien', arten, ((a[2].replace('.png', '_stadt.png'),), {'reihen': reihen, 'wand': (.80, .74, .56), 'akzent': (.05, .14, .32), 'feld': 3.9}) if len(a) > 2 else None)


# ====================================================================== Backlauf 2: alte Ladenhäuser (Meerengen, Hoi An)
def alt():
    K = Bausatz('suedostasien_alt', a[0], a[1])
    grund(K)
    K.foto('stuck', 'plastered_wall', 2.0, hell=.84, farbe=(1., .985, .94), schmutz=.8, var=.1, streifen=.7, relief=.6, kante=.007, dreck=DRECK, patina=.3, dichte=.85)
    K.foto('holz', 'Wood051', .8, schmutz=.55, var=.14, streifen=.2, relief=.7, kante=.004, dreck=DRECK, abrieb=.3, abriebfarbe=(.36, .28, .20), dichte=.6)
    K.foto('dachz', 'clay_roof_tiles', 3.0, schmutz=.4, var=.12, streifen=.15, moos=0, relief=1.6, kante=0, dreck=DRECK, dichte=.45)
    K.foto('fliese', 'Tiles101', .62, farbe=(1.05, 1., .92), schmutz=.5, var=.06, streifen=.3, relief=.4, kante=.003, rau=.5, dreck=DRECK, dichte=.9)
    K.foto('boden', 'Tiles131', 1.3, schmutz=.6, var=.1, streifen=0, relief=.3, kante=0, dreck=(.10, .09, .08), dichte=.4)
    K.foto('granit', 'Concrete036', 2.2, farbe=(.92, .92, .94), schmutz=.7, var=.12, streifen=.3, relief=.5, kante=.008, dreck=DRECK, dichte=.5)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.6, abrieb=.6, dichte=.85)
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05, schmutz=.6)
    K.lack('tuerholz', 'PaintedWood009C', 1.1, hell=.6, bretter=.17, schmutz=.6, abrieb=.7, dichte=.75)
    streifen(K, 'falt', 'PaintedMetal012', 1.3, .155, punkte=.05, dichte=.6)
    ware(K, 'ware', .4)
    K.farbton('keramik', (.02, .20, .11), rau=.16, schmutz=.6, var=.2, dichte=.7)       # grün glasierte Lüftungssteine und Brüstungen
    K.farbton('lampion_r', (.55, .035, .03), rau=.6, schmutz=.2, var=.15, dichte=.5)
    K.farbton('lampion_g', (.80, .52, .06), rau=.6, schmutz=.2, var=.15, dichte=.5)
    K.farbton('gold', (.62, .44, .10), rau=.35, schmutz=.4, var=.1, dichte=.5)
    GOLD, SCHWARZ, ZINNOBER = (.72, .52, .12), (.016, .013, .011), (.42, .03, .02)
    F = lambda wort, xm, ym, h, farbe: (wort, xm - 2 * h, ym - h / 2, 4 * h, h, farbe)
    schild(K, 's_zh_a', [F('茶室', 0, 2.71, .40, GOLD)], SCHWARZ)        # Tafel über der Tür: Gold auf Schwarz
    schild(K, 's_zh_b', [F('金行', 0, 2.67, .40, GOLD)], ZINNOBER)
    schild(K, 's_zh_c', [F('雜貨', 0, 2.67, .40, SCHWARZ)], (.74, .68, .52))
    schild(K, 's_chik', [F('藥行', 0, 2.42, .62, ZINNOBER)], (.50, .38, .17), latten=.014, dichte=.6)   # Bambusrollo mit aufgemaltem Namen
    schild(K, 's_jahr', [F('1926', 2.5, 1.02, .30, (.20, .16, .12))], (.80, .79, .74), dichte=.8)
    schild(K, 's_fu', [F('福', 0, 2.82, .30, GOLD)], ZINNOBER, dichte=.8)

    G, EG = 3.9, 4.0
    XW, BW, HW, ST = (-1.3, 0., 1.3), .95, 2.05, .28   # Fensterachsen, Breite, Kämpferhöhe, Brüstung

    def feldwand(b, xc, umriss, oben, xa=None, xb=None):
        """Wandstück eines Fensters im großen Loch: Rechteck von xa bis xb und bis `oben`, die Öffnung als Kerbe von unten"""
        xa, xb = xc - .65 if xa is None else xa, xc + .65 if xb is None else xb
        fl(b, [(xa, 0, 0), umriss[0], *[q for q in umriss[:1:-1]], umriss[1], (xb, 0, 0), (xb, oben, 0), (xa, oben, 0)], 'putz', (0, 0, 1))

    def fenster(b, xc, art, zustand, hoch=HW):
        """Ein Fenster der Reihe: art 'bogen' (Rundbogen mit Oberlicht) oder 'recht' (gerade, Lüftungsfeld darüber). zustand: zu, halb, auf"""
        x0, x1 = xc - BW / 2, xc + BW / 2
        if art == 'bogen':
            L = bogen('rund', x0, x1, 0, hoch, n=6)
            b.laibung(L, .14, 'putz', unten=False)
            b.zug([(.10, 0), (.10, .04), (0, .04)], L[1:] + L[:1], 'stuck', zu=False)
            b.scheibe([(x, y) for x, y in L[2:]], -.11, 'glas')   # Oberlicht mit Strahlen
            stange(b, (xc, hoch, -.10), (xc, hoch + BW / 2, -.10), .03, 'lack', 2)
            b.quader(x0, hoch - .03, -.12, x1, hoch + .03, -.07, 'lack', ohne='hlr')
            b.quader(xc - .06, hoch + BW / 2 - .02, .03, xc + .06, hoch + BW / 2 + .17, .09, 'stuck', ohne='h')   # Schlussstein
        else:
            L = RE(BW, hoch + .42); L = [(x + xc, y) for x, y in L]
            b.laibung(L, .14, 'putz', unten=False)
            b.zug([(.08, 0), (.08, .03), (0, .03)], L[1:] + L[:1], 'stuck', zu=False)
            wq(b, x0, hoch + .05, x1, hoch + .42, -.09, 'keramik')   # Lüftungsfeld aus glasierten Steinen
            b.quader(x0, hoch - .02, -.12, x1, hoch + .05, -.05, 'lack', ohne='hlr')
            b.quader(x0 - .14, hoch + .50, 0, x1 + .14, hoch + .57, .09, 'stuck', ohne='h')
        b.profil([(0, -.09), (.05, -.09), (.08, -.06), (.08, -.01), (0, .01)], x0 - .12, x1 + .12, 'stuck', enden=True)
        ys = (.02, hoch - .03)
        if zustand == 'zu':
            laden(b, x0 + .01, xc - .003, *ys, z0=-.10, kanten=False); laden(b, xc + .003, x1 - .01, *ys, z0=-.10, kanten=False)
        else:
            wq(b, x0, 0, x1, hoch, -.13, 'dunkel' if zustand == 'auf' else 'glas')
            wq(b, x0, 0, x1, .78, -.09, 'keramik')   # Brüstung aus grün glasierten Balustern
            b.quader(x0, .78, -.12, x1, .83, -.06, 'lack', ohne='hlr')
            fluegel(b, x1 - .02, *ys, BW / 2 - .02, 1)
            if zustand == 'auf':
                fluegel(b, x0 + .02, *ys, BW / 2 - .02, -1)
            else:
                laden(b, x0 + .01, xc - .003, *ys, z0=-.10, kanten=False)
        return L

    def dreier(name, art, zust, gewicht):
        oben = 2.70
        b = K.teil(name, 'og', loch=RE(3.8, oben), sitz=ST, gewicht=gewicht, familie=art)
        for xc, z, xa, xb in zip(XW, zust, (-1.9, -.65, .65), (-.65, .65, 1.9)):
            L = fenster(b, xc, art, z)
            feldwand(b, xc, [(x, y, 0) for x, y in L], oben, xa, xb)
        for x in (-.65, .65):   # Pilaster zwischen den Fenstern
            b.quader(x - .09, -.04, 0, x + .09, 2.44, .045, 'stuck', ohne='hou')
            b.quader(x - .12, 2.44, 0, x + .12, 2.56, .08, 'stuck', ohne='h'); b.quader(x - .12, -.09, 0, x + .12, .06, .07, 'stuck', ohne='h')
        b.profil([(0, 2.60), (.05, 2.60), (.08, 2.64), (.08, 2.70), (0, 2.72)], -1.96, 1.96, 'stuck', enden=True)
        if art == 'recht':
            for xc in XW:   # glasierte Bildfliesen unter den Fenstern
                wq(b, xc - .42, -.26, xc + .42, -.10, .006, 'fliese')
        return b

    dreier('og_bogen_a', 'bogen', ('zu', 'zu', 'zu'), 5)
    dreier('og_bogen_b', 'bogen', ('zu', 'halb', 'zu'), 3)
    dreier('og_bogen_c', 'bogen', ('auf', 'zu', 'halb'), 2.5)
    dreier('og_recht_a', 'recht', ('zu', 'zu', 'zu'), 5)
    dreier('og_recht_b', 'recht', ('halb', 'zu', 'auf'), 4)
    b = K.teil('og_einzel', 'og', loch=RE(BW, 2.47), sitz=ST, gewicht=.5, familie='bogen')   # ein einzelnes Fenster: schmale Felder, Seitenwände
    fenster(b, 0, 'recht', 'zu')

    # ---------- Erdgeschoss ----------
    WD, HD = 1.36, 2.30
    LD = RE(WD, HD)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.14, gewicht=5, boden=1, breit=1)   # Flügeltür in der Mitte, zwei Fenster mit Läden, Tafel über der Tür, Lüftungssteine
    b.zug([(.12, 0), (.12, .04), (0, .04), (0, -.16)], LD, 'stuck')
    b.scheibe(LD, -.14, 'tuerholz'); b.quader(-.014, 0, -.14, .014, HD, -.12, 'tuerholz', ohne='hou')
    for s in (-1, 1):   # halbhohe Schwingtür davor (pintu pagar)
        wq(b, min(s * .04, s * .64), .25, max(s * .04, s * .64), 1.45, -.06, 'lack', True)
        b.dreh([(0, 0), (.03, 0), (.04, .03), (0, .05)], s * .12, -.12, 5, 'gold', y0=1.2)
    b.quader(-.95, -.14, 0, .95, -.02, .32, 'granit', ohne='hu')
    b.quader(-.86, 2.48, .01, .86, 2.94, .07, 's_zh_a', ohne='h'); b.quader(-.9, 2.44, .0, .9, 2.48, .09, 'gold', ohne='h')
    for s in (-1, 1):
        xc = s * 1.42
        b.zug([(.07, 0), (.07, .03), (0, .03)], [(x + xc, y + .85) for x, y in RE(.88, 1.32)], 'stuck')
        laden(b, xc - .44, xc - .003, .85, 2.17, z0=.0); laden(b, xc + .003, xc + .44, .85, 2.17, z0=.0)
        b.quader(xc - .26, 2.50, 0, xc + .26, 2.80, .035, 'keramik', ohne='h')
    LW = RE(3.3, 2.3)
    b = K.teil('eg_laden', 'eg', art='tuer', loch=LW, sitz=.14, gewicht=3, boden=1, breit=1)   # Laden mit Holzbohlen, halb offen, Gitteroberlicht
    b.zug([(.09, 0), (.09, .03), (0, .03), (0, -.18)], LW, 'stuck')
    wq(b, -1.65, 0, -.3, 1.95, -.14, 'tuerholz'); wq(b, 1.2, 0, 1.65, 1.95, -.10, 'tuerholz')
    wq(b, -.3, 0, 1.2, 1.95, -1.5, 'ware'); sq(b, 1.2, 0, 1.95, -1.5, -.1, 'innen', -1); dq(b, -.3, 1.2, 0, -1.5, -.14, 'innen', 1); dq(b, -.3, 1.2, 1.95, -1.5, -.14, 'dunkel', -1); sq(b, -.3, 0, 1.95, -1.5, -.14, 'ware', 1)
    b.quader(-.2, 0, -.8, .9, .85, -.35, 'holz', ohne='hu'); dq(b, -.22, .92, .86, -.82, -.33, 'holz', 1)
    b.quader(-1.65, 1.95, -.16, 1.65, 2.03, -.08, 'holz', ohne='hlr'); wq(b, -1.65, 2.03, 1.65, 2.3, -.14, 'dunkel')
    for i in range(1, 22):
        x = -1.65 + i * .15
        stange(b, (x, 2.03, -.12), (x, 2.3, -.12), .028, 'holz')
    b.quader(-1.05, -.14, 0, 1.05, -.02, .32, 'granit', ohne='hu')
    b.quader(-.86, 2.44, .01, .86, 2.90, .07, 's_zh_b', ohne='h'); b.quader(-.9, 2.40, .0, .9, 2.44, .09, 'gold', ohne='h')
    b = K.teil('eg_gitter', 'eg', art='tuer', loch=LW, sitz=.14, gewicht=1.6, boden=1, breit=1)   # später eingebautes Faltgitter
    b.zug([(.09, 0), (.09, .03), (0, .03), (0, -.18)], LW, 'stuck')
    for i in range(20):
        xa, xb = -1.65 + 3.3 * i / 20, -1.65 + 3.3 * (i + 1) / 20
        za, zb = (-.12, -.17) if i % 2 == 0 else (-.17, -.12)
        fl(b, [(xa, 0, za), (xb, 0, zb), (xb, 2.16, zb), (xa, 2.16, za)], 'falt', (0, 0, 1))
    b.quader(-1.65, 2.16, -.2, 1.65, 2.3, -.06, 'falt', ohne='hlro')
    b.quader(-1.05, -.14, 0, 1.05, -.02, .32, 'granit', ohne='hu')
    b.quader(-.86, 2.44, .01, .86, 2.90, .07, 's_zh_c', ohne='h')
    LH = RE(.95, 2.15)
    b = K.teil('eg_hof', 'eg', art='tor', loch=LH, sitz=.14, gewicht=1.5, boden=1)   # schlichte Holztür für Seiten und Hof
    b.zug([(.08, 0), (.08, .03), (0, .03), (0, -.16)], LH, 'stuck'); b.scheibe(LH, -.14, 'tuerholz'); b.quader(-.6, -.14, 0, .6, -.02, .28, 'granit', ohne='hu')

    # ---------- Laubengang: ein Bogen je Haus zwischen halben Pfeilern, gefliester Gehweg ----------
    AW, AH, AT, AX, AK, AS = 5.0, EG, .5, 2.14, 2.5, .72
    LA = bogen('segment', -AX, AX, 0, AK, AS, n=10)

    def gang(b, tief=2.2):
        dq(b, -AW / 2, AW / 2, .14, -tief, 0, 'boden', 1); wq(b, -AW / 2, 0, AW / 2, .14, 0, 'granit')

    def bogenfeld(name, gewicht):
        b = K.teil(name, 'arkade', breite=AW, loch=LA, gewicht=gewicht, boden=1)
        bo = LA[2:]   # Bogenpunkte von rechts nach links
        for z, n_ in ((0, 1), (-AT, -1)):
            for (xa, ya), (xb, yb) in zip(bo, bo[1:]):
                fl(b, [(xb, yb, z), (xa, ya, z), (xa, AH, z), (xb, AH, z)], 'putz', (0, 0, n_))
            for s in (-1, 1):
                fl(b, [(s * AX, 0, z), (s * AW / 2, 0, z), (s * AW / 2, AH, z), (s * AX, AH, z)], 'putz', (0, 0, n_))
        b.laibung(LA, AT, 'putz', unten=False)
        b.zug([(.15, 0), (.15, .05), (0, .05)], LA[2:], 'stuck', zu=False)
        for s in (-1, 1):   # Kämpfer und Pfeilerfuß
            x0, x1 = (AX - .06, AW / 2) if s > 0 else (-AW / 2, -AX + .06)
            b.quader(x0, AK - .12, -AT - .03, x1, AK, .06, 'stuck', ohne='r' if s > 0 else 'l'); b.quader(x0 + (.03 if s > 0 else 0), .14, -AT - .03, x1 - (.03 if s < 0 else 0), .5, .05, 'granit', ohne='ur' if s > 0 else 'ul')
        b.quader(-.09, AK + AS - .04, .03, .09, AK + AS + .26, .1, 'stuck', ohne='h')
        gang(b)
        return b

    def lampion(b, x, y, z, mat, r=.2):
        b.dreh([(0, -r * 1.25), (r * .6, -r * 1.1), (r, -r * .3), (r, r * .3), (r * .6, r * 1.1), (0, r * 1.25)], x, z, 6, mat, y0=y)
        stange(b, (x, y + r * 1.2, z), (x, y + r * 2.4, z), .012, 'dunkel'); b.dreh([(.05, 0), (.05, .06)], x, z, 5, 'gold', y0=y - r * 1.3)

    bogenfeld('arkade_bogen', 3)
    b = bogenfeld('arkade_lampion', 1.5)
    lampion(b, 0, 2.72, -.25, 'lampion_r', .22)
    b = bogenfeld('arkade_rollo', .7)   # Bambusrollo, halb herabgelassen, mit dem Namen des Geschäfts
    wq(b, -AX - .1, 2.05, AX + .1, 3.3, -.3, 's_chik', True); walze(b, -AX - .1, AX + .1, 2.03, -.3, .05, 5, 's_chik', False)
    b = K.teil('arkade_balken', 'arkade', breite=AW, loch=RE(2 * AX, 3.2), gewicht=1.5, boden=1)   # ältere Form: Holzbalken auf Pfeilern
    for z, n_ in ((0, 1), (-AT, -1)):
        fl(b, [(-AW / 2, 3.44, z), (AW / 2, 3.44, z), (AW / 2, AH, z), (-AW / 2, AH, z)], 'putz', (0, 0, n_))
        for s in (-1, 1):
            fl(b, [(s * AX, 0, z), (s * AW / 2, 0, z), (s * AW / 2, 3.44, z), (s * AX, 3.44, z)], 'putz', (0, 0, n_))
    for s in (-1, 1):
        sq(b, s * AX, 0, 3.2, -AT, 0, 'putz', -s)
        x0, x1 = (AX - .08, AW / 2) if s > 0 else (-AW / 2, -AX + .08)
        b.quader(x0, 3.06, -AT - .03, x1, 3.2, .06, 'stuck', ohne='r' if s > 0 else 'l'); b.quader(x0 + (.05 if s > 0 else 0), .14, -AT - .03, x1 - (.05 if s < 0 else 0), .5, .05, 'granit', ohne='ur' if s > 0 else 'ul')
    b.quader(-AW / 2, 3.2, -AT - .02, AW / 2, 3.44, .03, 'holz', ohne='lro')
    gang(b)
    lampion(b, -1.0, 2.7, -.25, 'lampion_r', .17); lampion(b, 1.0, 2.7, -.25, 'lampion_r', .17)

    # ---------- Bänder, Pilaster, Giebelaufsatz ----------
    b = K.teil('ecke', 'ecke')   # Pilaster an der Hausgrenze: Fuß, Schaft in der Hausfarbe, Kapitell
    b.quader(-.15, .3, 0, .15, G - .5, .07, 'putz', ohne='hou')
    b.quader(-.17, 0, 0, .17, .3, .1, 'stuck', ohne='hu'); b.quader(-.17, G - .5, 0, .17, G - .34, .11, 'stuck', ohne='h'); b.quader(-.15, G - .34, 0, .15, G, .07, 'stuck', ohne='hou')
    b = K.teil('band', 'band', breite=2.0)   # Gurtgesims aus Stuck
    b.profil([(0, -.12), (.05, -.12), (.07, -.08), (.11, -.04), (.11, .03), (.08, .07), (0, .09)], 0, 2.0, 'stuck')
    b = K.teil('sims', 'sims', breite=1.6)   # Traufgesims mit Zahnschnitt
    b.profil([(0, -.30), (.04, -.30), (.06, -.22), (.16, -.12), (.20, -.10), (.20, 0), (0, 0)], 0, 1.6, 'stuck')
    for i in range(4):
        b.quader(.1 + i * .4, -.22, 0, .3 + i * .4, -.13, .13, 'stuck', ohne='ho')
    KW = 5.0
    b = K.teil('krone', 'krone', breite=KW)   # Brüstung mit geschweiftem Giebel, Jahreszahl und Vasen
    b.quader(0, 0, -.14, KW, .72, .05, 'putz', ohne='lru'); b.quader(0, .72, -.17, KW, .84, .10, 'stuck', ohne='lr')
    b.profil([(.05, 0), (.10, .02), (.10, .10), (.05, .12)], 0, KW, 'stuck')
    kurve = [(1.2, .84), (1.32, 1.04), (1.7, 1.2), (1.95, 1.62), (2.2, 1.82), (2.5, 1.9), (2.8, 1.82), (3.05, 1.62), (3.3, 1.2), (3.68, 1.04), (3.8, .84)]
    fl(b, [(x, y, .05) for x, y in kurve], 'putz', (0, 0, 1)); fl(b, [(x, y, -.14) for x, y in kurve], 'putz', (0, 0, -1))
    b.zug([(0, -.14), (.06, -.17), (.06, .09), (0, .05)], kurve[::-1], 'stuck', zu=False)
    b.quader(1.95, .86, .05, 3.05, 1.2, .075, 's_jahr', ohne='h')
    kreis = [(2.5 + .19 * math.cos(t), 1.5 + .19 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]   # runde Lüftungsöffnung im Giebel
    b.scheibe(kreis, .052, 'dunkel'); b.zug([(.07, .05), (.07, .09), (0, .09), (0, .05)], kreis, 'stuck')
    for x in (.22, KW - .22):
        b.quader(x - .2, .84, -.16, x + .2, 1.0, .09, 'stuck', ohne='u')
        b.dreh([(.08, 0), (.17, .28), (.1, .44), (0, .58)], x, -.03, 5, 'stuck', y0=1.0)
    b = K.teil('lauf_pult', 'lauf', breite=2.0, ebene=[1], anteil=.85, vorn=1)   # Ziegelvordach auf Holzsparren über dem Erdgeschoss (Hoi An)
    fl(b, [(0, .14, 0), (2, .14, 0), (2, -.36, 1.3), (0, -.36, 1.3)], 'dachz', (0, 1, .3)); fl(b, [(0, .10, 0), (2, .10, 0), (2, -.4, 1.3), (0, -.4, 1.3)], 'holz', (0, -1, -.3))
    wq(b, 0, -.44, 2, -.36, 1.3, 'holz')
    for x in (.15, .65, 1.15, 1.65):
        b.quader(x - .04, -.12, 0, x + .04, -.02, .02, 'holz', ohne='h')
        fl(b, [(x - .04, .0, 0), (x - .04, .10, 0), (x - .04, -.4, 1.3), (x - .04, -.46, 1.2)], 'holz', (-1, 0, 0)); fl(b, [(x + .04, .0, 0), (x + .04, .10, 0), (x + .04, -.4, 1.3), (x + .04, -.46, 1.2)], 'holz', (1, 0, 0))
        fl(b, [(x - .04, .0, 0), (x + .04, .0, 0), (x + .04, -.46, 1.2), (x - .04, -.46, 1.2)], 'holz', (0, -1, -.3))
    for nm, mt, ant in (('anbau_lampion_r', 'lampion_r', .5), ('anbau_lampion_g', 'lampion_g', .35)):   # Seidenlaterne am Ausleger (Ursprung am Boden)
        b = K.teil(nm, 'anbau', platz='rand', anteil=ant)
        stange(b, (0, 3.15, 0), (0, 3.15, .62), .03, 'holz')
        lampion(b, 0, 2.62, .55, mt, .2)

    if not PROBE:
        kachel(K, 'wand', 'plastered_wall', 2.0, hell=.82)
        kachel(K, 'ziegelmauer', 'Bricks094', 1.8, stapel=True)           # unter abgeplatztem Putz: alter Ziegel
        kachel(K, 'tondach', 'clay_roof_tiles', 4.0, orm=True)            # dunkel verwitterte Mönch-und-Nonne-Ziegel

    regeln = {
        'feld': [4.1, 5.6], 'geschoss': G, 'erdgeschoss': EG, 'rand': .3,
        'wand': {'name': 'putz', 'kachel': 'wand', 'mauer': 'ziegelmauer', 'abplatzen': .2, 'feucht': .75, 'algen': .55, 'flecken': .85},
        'brandwand': {'farbe': '#b5afa0'},
        'farben': {'wand': ['#f2d5cb', '#f6e2ae', '#cfe6d6', '#c6dbec', '#f1ece0', '#eccba2', '#f0b8a6', '#bfe0dc', '#f4f0e6', '#e3d2e6', '#f3e9c4', '#d6e6c2'],
                   'akzent': ['#2f6f5e', '#3b5f8f', '#6a4a2f', '#1f4f44', '#7a2f2a', '#4f7fa8', '#8fb5a8', '#4a6a3a', '#c9c2ae']},
        'dach': {'form': 'sattel', 'neigung': 27, 'ueberstand': .3, 'kachel': 'tondach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#ead9cc', '#f3e2d2', '#d6c6ba', '#e6ccb8'], 'kamine': 0},
        'haus': {'breite': [4.8, 6.2], 'traufsprung': .7},
        'balkon': 0, 'edel': 0, 'band': .92, 'baender': 'alle', 'dg': 0, 'krone': .45, 'symmetrie': 0,
        'tueren': {'abstand': 5.4, 'mitte': .5, 'wand': 3.4}, 'arkade': {'anteil': .92, 'tiefe': 2.2}, 'hof': {'fenster': .5},
    }
    OG = [T('og_bogen_a'), T('og_bogen_b'), T('og_bogen_c'), T('og_einzel'), T('og_recht_a'), T('og_recht_b'), T('og_einzel', familie='recht')]
    NEB = [T('og_einzel', rolle='eg', art='fenster', sitz=.4, gewicht=3, familie=None), T('eg_hof')]
    arten = {
        'suedostasien_alt': (OG + [T('eg_tuer'), T('eg_laden'), T('eg_gitter')] + NEB + [T('arkade_bogen'), T('arkade_lampion'), T('arkade_rollo'), T('arkade_balken'), T('ecke'), T('band'), T('sims'), T('krone')],
                             regeln, ['wand', 'ziegelmauer', 'tondach']),
        'suedostasien_hoian': ([T('og_recht_a', gewicht=4), T('og_recht_b', gewicht=4), T('og_einzel', familie='recht'), T('eg_laden', gewicht=5), T('eg_tuer', gewicht=3)] + NEB +
                               [T('ecke'), T('band'), T('sims'), T('lauf_pult'), T('anbau_lampion_r'), T('anbau_lampion_g')], {
            **regeln, 'geschoss': 3.6, 'erdgeschoss': 3.7, 'haus': {'breite': [4.7, 6.0], 'traufsprung': .6},
            'wand': {'name': 'putz', 'kachel': 'wand', 'mauer': 'ziegelmauer', 'abplatzen': .3, 'feucht': .85, 'algen': .7, 'flecken': .95},
            'farben': {'wand': ['#e0a93a', '#dba032', '#e6b548', '#d4962c', '#e8bc5a', '#d9a640', '#e3b04a', '#efe6d0'], 'akzent': ['#3a2a1c', '#2e2118', '#4a3424', '#1f4a44', '#33261b', '#5a3a22']},
            'dach': {'form': 'sattel', 'neigung': 30, 'ueberstand': .6, 'kachel': 'tondach', 'farbe': '#e6ddd0', 'farben': ['#e6ddd0', '#d2c8bc', '#efe2d2', '#c9bcae'], 'kamine': 0},
            'band': .4, 'baender': 'eg', 'krone': 0, 'arkade': {'anteil': 0, 'tiefe': 2.2}}, ['wand', 'ziegelmauer', 'tondach']),
    }
    reihen = [['eg_tuer', 'eg_laden', 'eg_gitter', 'eg_hof'], ['og_bogen_a', 'og_bogen_c', 'og_recht_b', 'og_einzel'], ['og_recht_a', 'og_bogen_b', 'og_recht_b', 'og_einzel']]
    schluss(K, 'suedostasien_alt', arten, ((a[2].replace('.png', '_alt.png'),), {'reihen': reihen, 'wand': (.78, .60, .52), 'akzent': (.05, .22, .17), 'feld': 4.6}) if len(a) > 2 else None)


# ====================================================================== Backlauf 3: Bali und Stelzenhäuser der Dörfer
def schnitzstein(K, name, farbe, tex='Concrete036', gold=None, dichte=.9, moos=.5):
    """Geschnitzter Stein oder geschnitztes Holz: Ranken als Relief (gerechnet); gold: die erhabenen Stellen in Blattgold"""
    k = K._neu(name, None, dichte)
    c = k.farbmal(k.bild(K._tex(tex, 'color'), 1.6), tuple(float(f / max(x, .02)) for f, x in zip(farbe, K._mittel(tex))))
    v = k.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value = 6.5
    w = k.n('ShaderNodeTexWave', wave_type='RINGS'); w.inputs['Scale'].default_value = 7.; w.inputs['Distortion'].default_value = 11.; w.inputs['Detail'].default_value = 2.5; w.inputs['Detail Scale'].default_value = 1.6
    for t in (v, w):
        k.setze(t.inputs['Vector'], k.ort)
    ranke = k.spanne(k.plus(k.mal(w.outputs['Fac'], .55), k.spanne(v.outputs['Distance'], 0., .11, 0, .55)), .5, .68, 0, 1, weich=True)
    c = k.mix(k.math('SUBTRACT', 1., ranke), c, tuple(x * .35 for x in farbe))
    if gold:
        c = k.mix(k.spanne(ranke, .55, .8), c, gold)
    c, r, nrm = K._altern(k, c, .85 if not gold else .5, .8, .15, .5, moos, DRECK, .006, 0, None)
    nrm = k.relief(ranke, 1., .03, nrm)
    k.fertig(c, r, nrm)


def karo(K, name, s=.07):
    """Poleng: schwarz-weiß kariertes Tuch der Wächterfiguren"""
    k = K._neu(name, None, .6)
    u = k.n('ShaderNodeTexChecker'); u.inputs['Scale'].default_value = 1 / s
    k.setze(u.inputs['Vector'], k.vek(k.math('ARCTAN2', k.x, k.z), k.math('MULTIPLY', k.y, 3.2), 0.))
    c, r, nrm = K._altern(k, k.mix(u.outputs['Fac'], (.72, .71, .66), (.02, .02, .02)), .9, .4, .1, .2, 0, DRECK, 0, 0, None)
    k.fertig(c, r, nrm)


def land():
    K = Bausatz('suedostasien_bali', a[0], a[1])
    grund(K)
    K.foto('ziegel', 'Bricks094', 1.8, hoehe=.9, farbe=(1.42, .84, .58), schmutz=.7, var=.12, streifen=.5, moos=.3, relief=1.1, kante=.005, dreck=DRECK, dichte=.8)
    K.foto('paras', 'Concrete036', 1.6, farbe=(.60, .60, .58), schmutz=.9, var=.18, streifen=.7, moos=.55, relief=1., kante=.01, dreck=DRECK, patina=.5, dichte=.8)
    schnitzstein(K, 'schnitz', (.34, .34, .32))
    schnitzstein(K, 'schnitztuer', (.30, .05, .03), tex='PaintedWood009C', gold=(.62, .42, .08), moos=0)
    K.foto('holz', 'Wood051', .8, schmutz=.55, var=.14, streifen=.2, relief=.7, kante=.004, dreck=DRECK, abrieb=.3, abriebfarbe=(.36, .28, .20), dichte=.6)
    K.foto('dachz', 'clay_roof_tiles_03', 2.6, schmutz=.5, var=.12, streifen=.2, moos=0, relief=1.4, kante=0, dreck=DRECK, dichte=.45)
    K.foto('well', 'worn_corrugated_iron', 1.8, schmutz=.5, var=.12, streifen=.3, relief=1.5, kante=0, dreck=(.16, .10, .06), dichte=.42)
    K.foto('bretter', 'weathered_planks', 2.0, tint='wand', hell=.80, schmutz=.6, var=.12, streifen=.3, relief=1., kante=.004, dreck=DRECK, dichte=.6)
    K.foto('bambus', 'bamboo_wall_02', 1.7, schmutz=.5, var=.1, streifen=.2, relief=1., kante=.004, dreck=DRECK, dichte=.5)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.6, abrieb=.6, dichte=.85)
    K.lack('laden', 'PaintedWood009C', 1.1, hell=.68, bretter=.12, schmutz=.6, abrieb=.7, dichte=.8)
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05, schmutz=.6)
    ware(K, 'ware', .45); karo(K, 'poleng')
    K.farbton('schirm', (.82, .58, .05), rau=.8, schmutz=.3, var=.15, dichte=.5)
    K.farbton('schirm_w', (.78, .77, .72), rau=.8, schmutz=.3, var=.15, dichte=.5)
    K.farbton('krug', (.30, .16, .09), rau=.6, schmutz=.6, var=.25, dichte=.5)
    F = lambda wort, xm, ym, h, farbe: (wort, xm - 2 * h, ym - h / 2, 4 * h, h, farbe)
    schild(K, 's_warung', [F('WARUNG', 0, 2.28, .3, (.80, .78, .70))], (.45, .04, .03))
    schild(K, 's_toko', [F('TOKO', 0, 2.28, .3, (.05, .10, .30))], (.80, .72, .30))

    # ---------------------------------------------------------------- Bali
    G, EG = 3.2, 3.4

    def stufen(b, x0, x1, y, hoch, aus, n=3, mat='paras', nach=1):
        """Getreppte Bänder: n Stufen, jede tritt weiter vor (nach = 1: nach oben breiter, wie ein Kraggesims; -1: nach oben schmaler)"""
        for i in range(n):
            j = i if nach > 0 else n - 1 - i
            e = aus * (j + 1) / n
            b.quader(x0 - e * .8, y + hoch * i / n, 0, x1 + e * .8, y + hoch * (i + 1) / n, e, mat if i % 2 == 0 else 'ziegel', ohne='h')

    WF, HF = 1.0, 1.25
    LF = RE(WF, HF)

    def balifenster(name, offen, gewicht):
        b = K.teil(name, 'og', loch=LF, sitz=.8, gewicht=gewicht, familie='bali')
        b.zug([(.14, 0), (.14, .05), (0, .05), (0, -.2)], LF, 'ziegel')
        stufen(b, -WF / 2 - .14, WF / 2 + .14, -.3, .3, .12, 3, nach=-1)          # getreppte Bank
        stufen(b, -WF / 2 - .14, WF / 2 + .14, HF + .1, .2, .13, 3)             # Krone über dem Fenster
        b.quader(-.2, HF + .3, 0, .2, HF + .44, .12, 'schnitz', ohne='h')        # Schmuckstein (karang) in der Mitte
        if offen:
            wq(b, -WF / 2, 0, WF / 2, HF, -.2, 'glas')
            b.quader(-.03, 0, -.2, .03, HF, -.15, 'holz', ohne='hou'); b.quader(-WF / 2, HF * .6, -.2, WF / 2, HF * .6 + .05, -.16, 'holz', ohne='hlr')
            b.gitter(-WF / 2, 0, WF / 2, HF, -.08, 5, 0, 'holz', d=.03)
        else:
            wq(b, -WF / 2, 0, WF / 2, HF, -.16, 'laden'); b.quader(-.02, 0, -.16, .02, HF, -.14, 'lack', ohne='hou')
            for s in (-1, 1):
                wq(b, s * .25 - .16, .2, s * .25 + .16, HF - .2, -.155, 'schnitztuer')
        return b

    balifenster('og_bali_a', False, 4); balifenster('og_bali_b', True, 3)
    WD, HD = .96, 1.85
    LD = RE(WD, HD)
    b = K.teil('eg_bali_tuer', 'eg', art='tuer', loch=LD, sitz=.3, gewicht=3, boden=1)   # schmale geschnitzte Flügeltür im getreppten Rahmen aus Stein und Ziegel
    b.zug([(.12, 0), (.12, .06), (0, .06), (0, -.22)], LD, 'schnitz')
    b.scheibe(LD, -.2, 'schnitztuer'); b.quader(-.015, 0, -.2, .015, HD, -.17, 'holz', ohne='hou')
    for s in (-1, 1):   # Ziegelpfeiler beiderseits mit Steinfuß und Steinkopf
        x0, x1 = (s * .62 - .2, s * .62 + .2)
        b.quader(x0, 0, 0, x1, HD - .1, .12, 'ziegel', ohne='hou')
        stufen(b, x0, x1, -.3, .3, .06, 2, nach=-1); stufen(b, x0, x1, HD - .12, .22, .08, 2)
    stufen(b, -.84, .84, HD + .1, .16, .1, 2)
    stufen(b, -.6, .6, HD + .26, .16, .1, 2, mat='schnitz', nach=-1)
    b.quader(-.16, HD + .42, 0, .16, HD + .5, .1, 'schnitz', ohne='h')
    b.quader(-.8, -.3, 0, .8, -.15, .7, 'paras', ohne='hu'); b.quader(-.66, -.15, 0, .66, 0, .4, 'paras', ohne='hu')   # zwei Stufen
    LL = RE(2.6, 2.0)
    b = K.teil('eg_bali_laden', 'eg', art='tuer', loch=LL, sitz=.1, gewicht=2, boden=1, breit=1)   # Warung: offene Bude mit Theke und Tütenware
    b.zug([(.1, 0), (.1, .03), (0, .03), (0, -.2)], LL, 'paras')
    wq(b, -1.3, 0, 1.3, 2.0, -1.5, 'ware'); sq(b, -1.3, 0, 2.0, -1.5, -.2, 'ware', 1); sq(b, 1.3, 0, 2.0, -1.5, -.2, 'ware', -1); dq(b, -1.3, 1.3, 0, -1.5, -.2, 'innen', 1); dq(b, -1.3, 1.3, 2.0, -1.5, -.2, 'dunkel', -1)
    b.quader(-1.3, 0, -.5, .4, .9, -.12, 'holz', ohne='hu'); dq(b, -1.3, .42, .91, -.52, -.1, 'holz', 1)
    wq(b, -1.25, .95, .35, 1.4, -.14, 'glas'); wq(b, -1.2, 1.6, 1.2, 1.96, -.1, 'ware', True)
    b.quader(-1.0, 2.1, .01, 1.0, 2.46, .06, 's_warung', ohne='h')
    b.quader(-1.4, -.1, 0, 1.4, 0, .3, 'paras', ohne='hu')

    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # getreppter Sockel aus grauem Stein, bemoost
    b.profil([(0, 0), (.14, 0), (.14, .30), (.09, .30), (.09, .42), (.045, .42), (.045, .52), (0, .52)], 0, 2.0, 'paras')
    b = K.teil('ecke', 'ecke')   # Ziegelpilaster mit getrepptem Fuß und Kopf aus Stein
    b.quader(-.2, .45, 0, .2, G - .45, .1, 'ziegel', ohne='hou')
    stufen(b, -.2, .2, 0, .45, .1, 3, nach=-1); stufen(b, -.2, .2, G - .45, .45, .12, 3)
    b = K.teil('sims', 'sims', breite=1.2)   # Kraggesims in Stufen, abwechselnd Stein und Ziegel
    b.profil([(0, -.36), (.05, -.36), (.05, -.24)], 0, 1.2, 'paras'); b.profil([(.05, -.24), (.12, -.24), (.12, -.12)], 0, 1.2, 'ziegel'); b.profil([(.12, -.12), (.2, -.12), (.2, 0), (0, 0)], 0, 1.2, 'paras')
    b = K.teil('band', 'band', breite=2.0)   # Fries: geschnitzter Stein zwischen zwei glatten Leisten
    b.profil([(0, -.2), (.06, -.2), (.06, -.14)], 0, 2.0, 'paras'); b.profil([(.035, -.14), (.035, .04)], 0, 2.0, 'schnitz'); b.profil([(.035, .04), (.09, .04), (.09, .1), (0, .13)], 0, 2.0, 'paras')
    b = K.teil('anbau_relief', 'anbau', platz='grenze', hoehe=1.25, anteil=.3, geschosse='alle')   # eingelassene Steintafel mit Rankenwerk im Ziegelrahmen
    b.quader(-.36, 0, 0, .36, .72, .05, 'ziegel', ohne='h'); b.quader(-.28, .08, .05, .28, .64, .075, 'schnitz', ohne='h')
    # Wächterfigur im karierten Tuch unter einem gelben Schirm, steht vor der Hausecke (Ursprung am Boden)
    for nm, mt, ant in (('anbau_waechter', 'schirm', .2), ('anbau_waechter_w', 'schirm_w', .1)):
        b = K.teil(nm, 'anbau', platz='rand', anteil=ant)
        b.quader(-.3, 0, .28, .3, .5, .88, 'paras', ohne='hu'); b.quader(-.36, .5, .22, .36, .58, .94, 'paras', ohne='h')
        b.dreh([(.22, .58), (.27, .8), (.2, 1.08), (.13, 1.2), (.17, 1.34), (.13, 1.5), (0, 1.56)], 0, .58, 6, 'schnitz')
        b.dreh([(.31, .62), (.29, 1.1)], 0, .58, 6, 'poleng')
        stange(b, (.34, .5, .9), (.34, 2.55, .9), .03, 'holz')
        b.dreh([(.6, 2.36), (.6, 2.46), (.06, 2.72), (0, 2.8)], .34, .9, 8, mt); b.dreh([(.62, 2.26), (.6, 2.36)], .34, .9, 8, 'schirm_w' if mt == 'schirm' else 'schirm')

    # ---------------------------------------------------------------- Stelzenhaus
    WH, HH = 1.0, 1.1
    LH = RE(WH, HH)

    def rahmen(b, L, d=.07):
        b.zug([(d, 0), (d, .035), (0, .035), (0, -.1)], L, 'holz')

    b = K.teil('og_dorf_zu', 'og', loch=LH, sitz=.9, gewicht=3, familie='dorf')   # Bretterläden geschlossen
    rahmen(b, LH); wq(b, -WH / 2, 0, WH / 2, HH, -.06, 'laden'); b.quader(-.02, 0, -.06, .02, HH, -.04, 'holz', ohne='hou')
    b = K.teil('og_dorf_auf', 'og', loch=LH, sitz=.9, gewicht=3, familie='dorf')   # Läden aufgeschlagen, drinnen dunkel, ein Tuch als Vorhang
    rahmen(b, LH); wq(b, -WH / 2, 0, WH / 2, HH, -.1, 'dunkel'); tuch(b, -.1, .46, .2, HH - .03, -.05, 'tuch_w')
    for s in (-1, 1):
        wq(b, min(s * (WH / 2 + .08), s * (WH / 2 + .56)), 0, max(s * (WH / 2 + .08), s * (WH / 2 + .56)), HH, .03, 'laden')
    b.quader(-WH / 2 - .1, -.07, 0, WH / 2 + .1, -.03, .1, 'holz', ohne='h')
    b = K.teil('og_dorf_klappe', 'og', loch=LH, sitz=.9, gewicht=2.5, familie='dorf')   # Klappladen, oben angeschlagen, mit Stock aufgestellt
    rahmen(b, LH); wq(b, -WH / 2, 0, WH / 2, HH, -.1, 'dunkel')
    fl(b, [(-WH / 2, HH, .03), (WH / 2, HH, .03), (WH / 2, HH - .62, .78), (-WH / 2, HH - .62, .78)], 'laden', (0, 1, 1), True)
    stange(b, (.38, .0, .04), (.38, HH - .6, .74), .025, 'holz')
    LT_ = RE(.9, 1.92)
    b = K.teil('eg_dorf_tuer', 'eg', art='tuer', loch=LT_, sitz=.05, gewicht=1, boden=1)   # Brettertür unter einem kleinen Wellblechvordach, davor ein Podest
    rahmen(b, LT_, .08); b.scheibe(LT_, -.07, 'laden')
    for y in (.35, 1.5):
        b.quader(-.45, y, -.07, .45, y + .1, -.045, 'holz', ohne='hlr')
    fl(b, [(-.8, 2.1, 0), (.8, 2.1, 0), (.8, 1.9, .75), (-.8, 1.9, .75)], 'well', (0, 1, .3), True)
    for x in (-.7, .7):
        stange(b, (x, 1.62, .02), (x, 1.91, .7), .035, 'holz')
    b = K.teil('treppe_dorf', 'treppe', breite=1.1, boden=1)   # steile Holztreppe mit Podest; wird in der Höhe bis zur Schwelle gedehnt
    TH = 2.0
    b.quader(-.6, TH - .06, 0, .6, TH, .8, 'holz', ohne='h')
    for x in (-.52, .52):
        stange(b, (x, -.3, .72), (x, TH - .06, .72), .09, 'holz', 4)
        fl(b, [(x - .03, TH - .06, .78), (x - .03, TH - .3, .78), (x - .03, -.24, 2.3), (x - .03, 0, 2.3)], 'holz', (-1, 0, 0), True)
    for i in range(1, 8):
        y, z = TH * i / 8, 2.3 - 1.52 * i / 8
        b.quader(-.5, y - .035, z - .02, .5, y, z + .2, 'holz', ohne='lr')

    def unterhaus(name, hoch, gewicht, kram):
        UB = 1.3   # halbe Breite: fast das ganze Feld ist offen, zwischen zwei Feldern bleibt nur ein schmaler Streifen Bretter stehen wie ein Pfosten
        L = RE(2 * UB, hoch)
        b = K.teil(name, 'keller', loch=L, sitz=.02, gewicht=gewicht)   # der offene Raum unter dem Haus: Pfosten, Schatten, Hausrat
        T_ = 2.2
        wq(b, -UB, 0, UB, hoch, -T_, 'dunkel'); sq(b, -UB, 0, hoch, -T_, 0, 'dunkel', 1); sq(b, UB, 0, hoch, -T_, 0, 'dunkel', -1); dq(b, -UB, UB, 0, -T_, 0, 'innen', 1); dq(b, -UB, UB, hoch, -T_, 0, 'dunkel', -1)
        for x, z in ((-UB + .1, -.1), (UB - .1, -.1), (-UB + .1, -1.5), (UB - .1, -1.5)):
            stange(b, (x, 0, z), (x, hoch, z), .17, 'holz', 5)
        b.quader(-UB, hoch - .16, -.16, UB, hoch, 0, 'holz', ohne='hlro')
        for z in (-.75, -1.5):   # Deckenbalken
            b.quader(-UB, hoch - .14, z - .05, UB, hoch - .02, z + .05, 'holz', ohne='lro')
        kram(b)
        return b

    def kram_a(b):
        b.dreh([(.16, 0), (.3, .25), (.3, .5), (.18, .7), (.2, .76)], -.75, -.6, 7, 'krug')
        b.quader(.3, .38, -1.25, 1.1, .45, -.45, 'bambus', ohne='h')   # niedrige Liege aus Bambus, der Platz für den Mittag
        for x in (.36, 1.04):
            for z in (-1.19, -.51):
                stange(b, (x, 0, z), (x, .38, z), .06, 'holz', 4)
        pk = haenge((-1.15, 1.05, -1.5), (.2, 1.05, -.12), .5, 5)   # Hängematte zwischen zwei Pfosten
        for (x0, y0, z0), (x1, y1, z1) in zip(pk, pk[1:]):
            fl(b, [(x0 - .2, y0, z0 + .2), (x0 + .2, y0, z0 - .2), (x1 + .2, y1, z1 - .2), (x1 - .2, y1, z1 + .2)], 'tuch_b', (0, 1, 0), True)

    def kram_b(b):
        stange(b, (-1.1, 1.36, -.6), (1.1, 1.36, -.6), .02, 'dunkel')
        for x0, x1, y0, mt in ((-.3, .1, .75, 'tuch_w'), (.2, .62, .6, 'tuch_b'), (.7, 1.05, .8, 'tuch_g')):
            tuch(b, x0, x1, y0, 1.35, -.6, mt)
        b.dreh([(.14, 0), (.26, .22), (.26, .42), (.16, .6), (.18, .65)], .8, -1.2, 7, 'krug')
        wq(b, -1.2, 0, -.35, 1.1, -.14, 'bambus', True)   # ein Stück mit Bambusmatten zugestellt
        b.quader(-.2, 0, -1.6, .5, .55, -1.1, 'holz', ohne='hu')   # Brennholz

    unterhaus('keller_a', 1.5, 2, kram_a); unterhaus('keller_b', 1.5, 2, kram_b); unterhaus('keller_c', 1.82, 2, kram_a); unterhaus('keller_d', 1.82, 2, kram_b)
    b = K.teil('sims_dorf', 'sims', breite=1.0)   # Stirnbrett und Sparrenköpfe
    b.quader(0, -.16, 0, 1.0, 0, .04, 'holz', ohne='hlr')
    for x in (.25, .75):
        b.quader(x - .04, -.14, .04, x + .04, -.02, .3, 'holz', ohne='h')
    b = K.teil('ecke_dorf', 'ecke')   # Eckpfosten
    b.quader(-.07, 0, 0, .07, 2.8, .035, 'holz', ohne='hou')

    if not PROBE:
        kachel(K, 'baliziegel', 'Bricks094', 1.8, stapel=True, hell=.34, farbe=(1.5, .82, .52))   # feiner orangeroter Ziegel
        kachel(K, 'wand', 'plastered_wall', 2.0, hell=.82)
        kachel(K, 'balidach', 'clay_roof_tiles_03', 2.6, orm=True)
        kachel(K, 'holzwand', 'weathered_planks', 2.0, hell=.8, grau=.6)                           # senkrechte Bretter, die Farbe kommt vom Haus
        kachel(K, 'bambus', 'bamboo_wall_02', 1.7)
        kachel(K, 'wellblech', 'worn_corrugated_iron', 1.8, orm=True)

    bali = {
        'feld': [3.0, 4.2], 'geschoss': G, 'erdgeschoss': EG, 'rand': .55,
        'wand': {'name': 'ziegel', 'kachel': 'baliziegel', 'abplatzen': 0, 'feucht': .7, 'algen': .75, 'flecken': .6, 'gewicht': 1.6, 'farben': ['#ffffff', '#f6e6da', '#ffeede', '#f0dccd']},
        'waende': [{'name': 'putz', 'kachel': 'wand', 'mauer': 'baliziegel', 'abplatzen': .15, 'feucht': .8, 'algen': .7, 'flecken': .8, 'gewicht': 1.2, 'farben': ['#efe8d6', '#e6dcc4', '#f3eee2', '#e9d9b8', '#dfd6c6']}],
        'farben': {'wand': ['#ffffff'], 'akzent': ['#4a2f1c', '#5a3a22', '#2f4a3a', '#6b2a1e', '#3a2a1c', '#7a5a2a']},
        'dach': {'form': 'walm', 'formen': [['walm', 3], ['sattel', 1]], 'neigung': 33, 'ueberstand': .9, 'ortgang': .5, 'kachel': 'balidach', 'farbe': '#f0d8c4', 'farben': ['#f0d8c4', '#e2c4ae', '#f6e4d4', '#d4b8a4'], 'kamine': 0},
        'haus': {'breite': [7, 11], 'traufsprung': .4},
        'balkon': 0, 'edel': 0, 'band': .7, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .6,
        'tueren': {'abstand': 9, 'mitte': .6, 'wand': 3.0}, 'hof': {'fenster': .5},
    }
    dorf = {
        'feld': [2.72, 3.1], 'geschoss': 2.8, 'erdgeschoss': 2.8, 'rand': .14, 'hochparterre': [2.05, 2.45],
        'wand': {'name': 'bretter', 'kachel': 'holzwand', 'abplatzen': 0, 'feucht': .5, 'algen': .45, 'flecken': .3, 'gewicht': 3},
        'waende': [{'name': 'bambus', 'kachel': 'bambus', 'abplatzen': 0, 'feucht': .4, 'algen': .3, 'flecken': .4, 'gewicht': 1, 'farben': ['#ffffff', '#efe2c8', '#e6d8bc']}],
        'farben': {'wand': ['#8a6a4c', '#7a5c42', '#6b513c', '#9a7a58', '#5e4a3a', '#8f8272', '#7f9a98', '#93a07c', '#a58a62', '#6f6258'], 'akzent': ['#6a4a30', '#4f3a28', '#3f6a6c', '#5a6f44', '#7a5a3a', '#8a3a2a']},
        'dach': {'form': 'sattel', 'neigung': 36, 'ueberstand': .8, 'ortgang': .6, 'kachel': 'wellblech', 'farbe': '#e2dcd4', 'farben': ['#e2dcd4', '#c9ad94', '#b9c6c9', '#d8d0c0', '#b89a84', '#9fb0a4'], 'kamine': 0},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .2,
        'tueren': {'abstand': 14, 'mitte': .5, 'wand': 2.6}, 'hof': {'fenster': .4},
    }
    FEN = lambda *namen, **k: [T(n, **k) for n in namen]
    arten = {
        'suedostasien_bali': (FEN('og_bali_a', 'og_bali_b') + FEN('og_bali_a', 'og_bali_b', rolle='eg', art='fenster') + [T('eg_bali_tuer'), T('eg_bali_laden'), T('sockel'), T('ecke'), T('sims'), T('band'), T('anbau_relief'), T('anbau_waechter'), T('anbau_waechter_w')],
                              bali, ['baliziegel', 'wand', 'balidach']),
        'suedostasien_dorf': (FEN('og_dorf_zu', 'og_dorf_auf', 'og_dorf_klappe') + FEN('og_dorf_zu', 'og_dorf_auf', 'og_dorf_klappe', rolle='eg', art='fenster') +
                              [T('eg_dorf_tuer'), T('treppe_dorf'), T('keller_a'), T('keller_b'), T('keller_c'), T('keller_d'), T('sims_dorf'), T('ecke_dorf')], dorf, ['holzwand', 'bambus', 'wellblech']),
    }
    reihen = [['eg_bali_tuer', 'eg_bali_laden', 'og_bali_a', 'keller_a', 'keller_b', 'treppe_dorf'], ['og_bali_a', 'og_bali_b', 'og_bali_a', 'og_dorf_zu', 'og_dorf_auf', 'og_dorf_klappe']]
    for t in K.teile:
        if t.name in ('sims_dorf', 'ecke_dorf'):
            t.vorschau_aus = True
    schluss(K, 'suedostasien_bali', arten, ((a[2].replace('.png', '_land.png'),), {'reihen': reihen, 'wand': (.62, .30, .16), 'akzent': (.12, .07, .04), 'feld': 3.4}) if len(a) > 2 else None)


# ====================================================================== Ablauf
schriftbogen(SCHRIFT)
LAEUFE = {'stadt': stadt, 'alt': alt, 'land': land}
for name_, lauf_ in LAEUFE.items():
    if not NUR or name_ in NUR:
        lauf_()
