# Bausätze Südasien (Indien, Nepal, Sri Lanka, Bangladesch, Pakistan). Zwei Backläufe, jeder mit eigenem Bild der Teile, dazu Spielarten (eigene JSON, dieselben Bilder und Teile):
#   suedasien             Stadt von heute (Mumbai, Delhi, Kathmandu): schmale Betonskelettbauten, bunt gestrichen oder rohe Ziegel, Sonnenblenden aus Beton über jedem
#                         Fenster, Balkone mit Eisen- oder Lochsteinbrüstung, Rollladen-Geschäfte mit gemalten Schildern (Hindi und Englisch), Kabelbündel, schwarze Wassertanks
#   suedasien_la          dasselbe nur mit lateinischen Schildern (Südindien, Sri Lanka, Bangladesch, Pakistan)
#   suedasien_dorf        Dörfer: niedrige Häuser aus Ziegel, Lehmputz oder Kalkanstrich, gestampfter Sockel, Vordach auf Bambuspfosten, dunkles Hohlziegeldach
#   suedasien_dorf_blech  dasselbe mit Wellblech (Bangladesch, Assam, Terai, Sri Lanka)
#   suedasien_haveli      Altstädte (Varanasi, Alt-Delhi, Lahore): gestrichener Putz über dünnen Lakhori-Ziegeln, Zackenbögen, geschnitzte Erker (Jharokha), Steinbalkone
#   suedasien_rosa        Jaipur: alles in einem Rosa, weiße Linien · suedasien_sandstein: Jaisalmer, Rajasthan: goldgelber Sandstein
#   suedasien_kueste      Goa, Kerala, Sri Lanka: Walmdach aus roten Falzziegeln, Veranda mit Säulen, Lamellenläden, bunter Kalkanstrich mit weißen Rahmen
# Alle Schilder nennen nur Warengattungen (Tee, Stoffe, Apotheke ...), keine Marken.
# Aufruf: blender -b --factory-startup -P suedasien.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# Umgebung: SA_NUR=stadt,alt (nur diese Backläufe) · RAMPE_PROBE=1 rohe Teile rendern (RAMPE_NUR=name,name), 2 nur Flächen drucken · SA_REGELN=1 nur die JSON der Spielarten neu schreiben · RAMPE_SCHNELL=1
import bmesh, bpy, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb
import rampe


def _insel(self):
    """Eigener Platz im UV-Raum, je Teil neu gezählt und eng gestaffelt: große Zahlen lösen in 32 Bit zu grob auf und verzerren den Atlas"""
    self._n = getattr(self, '_n', 0) + 1
    return self._n * 16.


rampe.Bau._insel = _insel
_alt_init = rampe.Knoten.__init__


def _init(self, mat):
    """Alle Teile werden als EIN Netz gebacken und stehen dabei 9 m auseinander: die Lage zählt darum von der Mitte des eigenen Teils (gilt von -2,5 bis 6,5 m)"""
    _alt_init(self, mat)
    self.x = self.math('SUBTRACT', self.math('FLOORED_MODULO', self.plus(self.x, 2.5), 9.), 2.5)


rampe.Knoten.__init__ = _init

R = math.radians
a = argumente()
NUR = [s for s in os.environ.get('SA_NUR', '').split(',') if s]
PROBE, REGELN = os.environ.get('RAMPE_PROBE'), os.environ.get('SA_REGELN')
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'sa_schrift.png')
DRECK = (.085, .072, .055)   # Ruß, Staub und der schwarze Belag nach dem Monsun
ATT = .95                    # Brüstungshöhe der Flachdächer

# ====================================================================== Schrift für die Schilder
# Noto Sans Devanagari und Inter liegen Blender bei (SIL Open Font License); gebacken wird nur das fertige Schriftbild. Blender setzt keine Silben:
# es stehen nur Wörter ohne Verbundbuchstaben im Bogen, und das kurze i (ि) steht hier schon vor seinem Buchstaben
WORTE = [('hi', 'चाय'), ('hi', '\u093fकराना'), ('hi', '\u092e\u0940ठा'), ('hi', 'कपड़ा'), ('hi', 'दवा'), ('hi', 'साड़ी'), ('hi', 'पान'), ('hi', 'मसाला'),   # Tee, Krämer, süß, Stoff, Arznei, Sari, Betel, Gewürz
         ('la', 'MEDICAL STORE'), ('la', 'GENERAL STORE'), ('la', 'TAILOR'), ('la', 'MOBILE REPAIR'), ('la', 'TEA STALL'), ('la', 'HARDWARE'), ('la', 'BAKERY'), ('la', 'SWEETS'),
         ('la', 'TEXTILES'), ('la', 'SPICES'), ('la', 'GUEST HOUSE'), ('la', 'COLD DRINKS'), ('la', 'HANDICRAFTS'), ('la', 'FRESH FRUIT'), ('la', 'SAREES'), ('la', 'RICE & FLOUR'),
         ('la', 'SUITS & FABRICS'), ('la', 'MOBILE SHOP'), ('la', 'RECHARGE'), ('la', 'BRASSWARE'), ('la', 'BAKERY & CAFE'), ('la', 'SOUVENIRS')]
SPALTEN, ZEILEN = 4, 16      # der Bogen ist quadratisch: Blender verzerrt sonst beim Packen die Inseln der Teile mit Schildern
ZEILE = {w: i for i, (_, w) in enumerate(WORTE)}
DATEI = {'hi': 'NotoSansDevanagari-Regular.woff2', 'la': 'Inter.woff2'}


def schriftbogen(pfad):
    """Ein Bild mit allen Wörtern (weiß auf schwarz, jedes Feld 4:1, Zeile 0 unten). Blender liefert die Umrisse, gefüllt werden sie hier nach der Umlaufzahl"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, W, H, ss = bpy.context.scene, 1024, 256, 3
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
        k = min(3.6 / max(hi[0] - lo[0], .01), .78 / max(hi[1] - lo[1], .01)) * H * ss
        ab = np.array((W * ss / 2, H * ss / 2)) - (lo + hi) / 2 * k
        acc = np.zeros((H * ss, W * ss + 1), np.int32)
        for z in zuege:
            p0 = z * k + ab; p1 = np.roll(p0, -1, 0)
            for (x0, y0), (x1, y1) in zip(p0, p1):
                if abs(y1 - y0) < 1e-9:
                    continue
                ya, yb = min(y0, y1), max(y0, y1)
                r = np.arange(max(0, math.ceil(ya - .5)), min(H * ss - 1, math.ceil(yb - .5) - 1) + 1)
                if len(r):
                    np.add.at(acc, (r, np.clip(np.ceil(x0 + (r + .5 - y0) * (x1 - x0) / (y1 - y0) - .5).astype(int), 0, W * ss)), 1 if y1 > y0 else -1)
        m = (np.cumsum(acc, 1)[:, :-1] != 0).astype(np.float32)
        bild[(i // SPALTEN) * H:(i // SPALTEN + 1) * H, (i % SPALTEN) * W:(i % SPALTEN + 1) * W] = m.reshape(H, ss, W, ss).mean((1, 3))
    d = bild.copy()   # fetter: gemalte Schilder sind mit dem breiten Pinsel geschrieben
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if 0 < dx * dx + dy * dy <= 17:
                d = np.maximum(d, np.roll(np.roll(bild, dy, 0), dx, 1))
    schreibe(pfad, np.repeat(d[:, :, None], 3, 2))


# ====================================================================== Bauhilfen
def RE(w, h, y0=0.):
    return bogen('gerade', -w / 2, w / 2, y0, y0 + h)


def fl(b, pkt, mat, nach, beide=False):
    """Fläche, deren Außenseite in Richtung `nach` zeigt; beide: von beiden Seiten zu sehen. Auch für hohle Umrisse (Zackenbögen)"""
    p = np.array(pkt, float); q = np.roll(p, -1, 0)
    if np.dot(np.cross(p, q).sum(0), nach) < 0:
        p = p[::-1]
    b.flaeche([tuple(x) for x in p], mat)
    if beide:
        v = np.array(nach, float) * -.005 / (np.linalg.norm(nach) or 1)
        b.flaeche([tuple(x + v) for x in p[::-1]], mat)


def wq(b, x0, y0, x1, y1, z, mat, beide=False):
    """Viereck parallel zur Wand, Blick von vorn"""
    fl(b, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, (0, 0, 1), beide)


def sq(b, x, y0, y1, z0, z1, mat, nach=1, beide=False):
    """Viereck quer zur Wand (x fest)"""
    fl(b, [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], mat, (nach, 0, 0), beide)


def dq(b, x0, x1, y, z0, z1, mat, nach=1):
    """Liegendes Viereck (y fest)"""
    fl(b, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat, (0, nach, 0))


def stange(b, p, q, d, mat, n=3):
    """Dünner Stab zwischen zwei Punkten, Mantel in einem Stück abgewickelt"""
    p, q = np.array(p, float), np.array(q, float)
    l = float(np.linalg.norm(q - p)); ax = (q - p) / l
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    o, w = b._insel(), d * math.sin(math.pi / n)
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, l), (o + i * w, l)])


def seil(b, pkt, d, mat, n=3):
    for p, q in zip(pkt, pkt[1:]):   # die Stücke greifen an den Knicken ineinander
        p, q = np.array(p, float), np.array(q, float); u = (q - p) / (np.linalg.norm(q - p) or 1) * d * .3
        stange(b, tuple(p - u), tuple(q + u), d, mat, n)


def haenge(p, q, durch, n=4):
    """Punkte eines durchhängenden Kabels von p nach q"""
    return [tuple(np.array(p) + (np.array(q) - np.array(p)) * t - np.array((0, durch * 4 * t * (1 - t), 0))) for t in np.linspace(0, 1, n + 1)]


def tuch(b, x0, x1, y0, y1, z, mat, falten=3, tief=.035):
    """Hängender Stoff mit Falten, von beiden Seiten zu sehen; die Unterkante hängt schief"""
    s = ((x0 * 7.3 + y0 * 3.1) % 1 - .5) * .16 * min(1, y1 - y0)
    xs = np.linspace(x0, x1, falten + 1)
    for i in range(falten):
        za, zb = z + (tief if i % 2 else 0), z + (0 if i % 2 else tief)
        fl(b, [(xs[i], y0 + s * (1 - 2 * i / falten), za), (xs[i + 1], y0 + s * (1 - 2 * (i + 1) / falten), zb), (xs[i + 1], y1, zb), (xs[i], y1, za)], mat, (0, 0, 1), True)   # jede Falte liegt in einer Ebene, sonst durchdringen sich Vorder- und Rückseite


def chajja(b, x0, x1, y, tief=.48, mat='blende', d=.07, fall=.05):
    """Sonnenblende: dünne Betonplatte über dem Fenster, leicht nach vorn geneigt"""
    b.profil([(0, y), (tief, y - fall), (tief, y + d - fall), (0, y + d)], x0, x1, mat, enden=True)


def bank(b, w, mat='rand', y=0., aus=.06, ueber=.08):
    b.quader(-w / 2 - ueber, y - .06, 0, w / 2 + ueber, y, aus, mat, ohne='h')


def fasche(b, L, mat='rand', breit=.085, tief=.17):
    b.zug([(breit, 0), (breit, .022), (0, .022), (0, -tief)], L, mat)


def staebe(b, x0, x1, y0, y1, z, n, mat='eisen', senk=1):
    """Waagrechte Eisenstäbe im Fenster, wie sie in ganz Indien vor jedem Fenster sitzen"""
    for i in range(n):
        y = y0 + (y1 - y0) * (i + .5) / n
        stange(b, (x0, y, z), (x1, y, z), .016, mat)
    for i in range(senk):
        x = x0 + (x1 - x0) * (i + 1) / (senk + 1)
        stange(b, (x, y0, z + .008), (x, y1, z + .008), .02, mat)


def gelaender(b, x0, x1, y0, y1, z, mat, schritt=.135, seiten=0.):
    """Eisengeländer: Handlauf, zwei Riegel, Stäbe; seiten: Tiefe der Seitenteile bis zur Wand"""
    n = max(2, round((x1 - x0) / schritt))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        stange(b, (x, y0, z), (x, y1, z), .015 if i % 6 else .032, mat)
    b.quader(x0 - .02, y1, z - .025, x1 + .02, y1 + .035, z + .025, mat)
    for y in (y0 + .06, y1 - .16):
        stange(b, (x0, y, z), (x1, y, z), .02, mat)
    if seiten:
        for x in (x0, x1):
            for i in range(1, 6):
                zz = z - seiten * i / 6
                stange(b, (x, y0, zz), (x, y1, zz), .015, mat)
            b.quader(x - .02, y1, z - seiten, x + .02, y1 + .035, z, mat, ohne='h')
            for y in (y0 + .06, y1 - .16):
                stange(b, (x, y, z - seiten), (x, y, z), .02, mat)


def fuge(b, x, y0, y1, z):
    """Schmaler dunkler Streifen hinter dem Spalt zweier Flügel: sonst scheint dort der Himmel durch das Haus"""
    wq(b, x - .014, y0, x + .014, y1, z - .002, 'dunkel')


def klappe(b, x0, x1, y0, y1, z, mat='latten', d=.03):
    """Bretterladen flach vor der Wand oder in der Laibung, mit zwei Querriegeln"""
    if z < -.05:
        fuge(b, x0, y0, y1, z); fuge(b, x1, y0, y1, z)
    b.quader(x0, y0, z, x1, y1, z + d, mat, ohne='h')
    for y in (y0 + .16 * (y1 - y0), y0 + .80 * (y1 - y0)):
        b.quader(x0 + .02, y, z + d, x1 - .02, y + .07, z + d + .016, mat, ohne='h')


def fluegel(b, x, y0, y1, breit, mat='latten'):
    """Offener Ladenflügel, steht quer zur Wand an der Laibung bei x"""
    b.quader(x - .016, y0, .02, x + .016, y1, breit, mat, ohne='h')


def stufen(b, xo, to, xu, tu, h, mat):
    """Zwei Stufen vor der Tür: oben ±xo breit und to tief, unten ±xu und tu, jede h hoch. Von der unteren gibt es nur den freien Tritt, was unter der oberen steckt, backt sonst schwarz"""
    b.quader(-xo, -h, 0, xo, 0, to, mat, ohne='hu'); b.quader(-xu, -2 * h, 0, xu, -h, tu, mat, ohne='huo')
    fl(b, [(-xu, -h, to), (-xu, -h, tu), (xu, -h, tu), (xu, -h, to)], mat, (0, 1, 0))
    for s in (-1, 1):
        fl(b, [(s * xo, -h, 0), (s * xu, -h, 0), (s * xu, -h, to), (s * xo, -h, to)], mat, (0, 1, 0))


def pflanze(b, x, y, z, r=.13, h=.42, n=9):
    """Topfpflanze: außen hängende, innen aufrechte Blätter aus je einem Knick"""
    b.dreh([(r * .6, 0), (r * .9, r * 1.2), (r * .76, r * 1.2), (0, r * 1.05)], x, z, 6, 'topf', y0=y)
    for i in range(n):
        w, innen = i * 2.4 + x * 5., i >= n * .6; e, q = np.array((math.cos(w), 0, math.sin(w))), np.array((-math.sin(w), 0, math.cos(w))) * (.034 if innen else .045)
        l = h * (.85 + .4 * ((i * .37 + x) % 1)); a_ = np.array((x, y + r * 1.05, z)) + e * r * .25
        k_ = a_ + e * l * (.12 if innen else .42) + np.array((0, l * (.62 if innen else .50), 0)); t_ = a_ + e * l * (.30 if innen else .95) + np.array((0, l * (1.05 if innen else .34), 0))
        for pkt in ([a_ - q * .3, a_ + q * .3, k_ + q, k_ - q], [k_ - q, k_ + q, t_]):
            fl(b, pkt, 'blatt', np.cross(np.subtract(pkt[1], pkt[0]), np.subtract(pkt[2], pkt[0])), True)


def sack(b, x, z, r, h, mat='sack', korn='korn', y=0.):
    """Offener Jutesack, bis zum Rand mit Reis, Linsen oder Gewürz gefüllt"""
    b.dreh([(r * .82, 0), (r * 1.02, h * .4), (r * .94, h * .85), (r * 1.08, h)], x, z, 11, mat, y0=y)
    b.dreh([(r * 1.0, h * .93), (r * .55, h * 1.07), (0, h * 1.12)], x, z, 11, korn, y0=y)


def tank(b, x, z, y, r=.55, h=1.15, mat='tank', n=10):
    """Schwarzer Wassertank mit Rippen und Deckel: steht auf fast jedem Dach des Subkontinents"""
    b.dreh([(r * .97, 0), (r, .05), (r, h * .30), (r * .955, h * .335), (r, h * .37), (r, h * .62), (r * .955, h * .655), (r, h * .69), (r, h * .84), (r * .62, h * .99), (r * .30, h * 1.0), (r * .30, h * 1.08), (0, h * 1.10)], x, z, n, mat, y0=y)


def klima(b, x, y, z):
    """Außengerät einer Klimaanlage auf zwei Winkeln"""
    b.quader(x - .4, y, z, x + .4, y + .54, z + .29, 'plastik', ohne='h')
    fl(b, [(x - .1 + .2 * math.cos(t), y + .27 + .2 * math.sin(t), z + .294) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 'dunkel', (0, 0, 1))
    for s in (-.32, .32):
        stange(b, (x + s, y - .015, 0), (x + s, y - .015, z + .3), .03, 'eisen')


def konsole(b, x, y, tief, hoch, mat, d=.04):
    """Dreieckige Stütze: oben waagrecht von der Wand bis `tief`, unten an der Wand bei y - hoch"""
    for s in (-1, 1):
        fl(b, [(x + s * d, y, 0), (x + s * d, y - hoch, 0), (x + s * d, y, tief)], mat, (s, 0, 0))
    fl(b, [(x - d, y - hoch, 0), (x + d, y - hoch, 0), (x + d, y, tief), (x - d, y, tief)], mat, (0, -1, 1))


def kragstein(b, x, y, tief, hoch, mat, d=.055):
    """Geschnitzter Kragstein aus Stein: Profil in Stufen und Wülsten"""
    P = [(0, 0), (1, 0), (1, .16), (.80, .24), (.74, .40), (.50, .48), (.44, .66), (.22, .74), (.16, .92), (0, 1)]
    q = [(tief * z, y - hoch * v) for z, v in P]
    for s in (-1, 1):
        fl(b, [(x + s * d, v, z) for z, v in q], mat, (s, 0, 0))
    o, t = b._insel(), 0.
    for (za, ya), (zb, yb) in zip(q[1:], q[2:]):
        l = math.hypot(zb - za, yb - ya)
        b.viereck((x - d, yb, zb), (x + d, yb, zb), (x + d, ya, za), (x - d, ya, za), mat, [(o, t), (o + 2 * d, t), (o + 2 * d, t + l), (o, t + l)]); t += l


def zacken(w, yk, stich, lappen=5, m=4, tief=.26, y0=0.):
    """Umriss eines Zackenbogens (Mogul- und Rajputenbau): Bogen aus einzelnen Lappen, der mittlere liegt im Scheitel. Punkte gegen den Uhrzeigersinn ab links unten"""
    g = lambda t: np.array((w / 2 * math.cos(math.pi * t), yk + stich * (.80 * math.sin(math.pi * t) + .20 * (1 - abs(math.cos(math.pi * t))))))
    ps = [(-w / 2, y0), (w / 2, y0)]
    for i in range(lappen):
        A, B = g(i / lappen), g((i + 1) / lappen); d = B - A; n = np.array((d[1], -d[0])) * tief
        ps += [tuple(A + d * s + n * 4 * s * (1 - s)) for s in np.arange(m) / m]
    ps.append((-w / 2, yk))
    return [(float(x), float(y)) for x, y in ps]


def bogenplatte(b, L, x0, x1, y1, z, mat, tief=.20, y0=0., rand=True):
    """Ebene Steinplatte mit Bogenloch vor der Wand: zwei Hälften, Laibung und Außenkanten"""
    bg = L[2:]; s = min(range(len(bg)), key=lambda i: abs(bg[i][0]) - bg[i][1] * .001)
    b.flaeche([(x, y, z) for x, y in [(L[1][0], y0), (x1, y0), (x1, y1), (bg[s][0], y1)] + bg[s::-1]], mat)
    b.flaeche([(x, y, z) for x, y in [(x0, y0), (L[0][0], y0)] + bg[:s - 1:-1] + [(bg[s][0], y1), (x0, y1)]], mat)
    b.zug([(0, z), (0, -tief)], L, mat)
    if rand:
        sq(b, x0, y0, y1, 0, z, mat, -1); sq(b, x1, y0, y1, 0, z, mat, 1); dq(b, x0, x1, y1, 0, z, mat)


def zackenfeld(b, ort, w, yk, y1, stich, mat, nach, lappen=5, m=2, dick=.06):
    """Bogenfeld zwischen zwei Säulen eines Erkers oder Pavillons. ort(u, y, d) gibt den Punkt im Raum: u quer von -w/2 bis w/2, d nach innen"""
    bg = zacken(w, yk, stich, lappen, m)[1 + 1:]
    um = bg + [(-w / 2, y1), (w / 2, y1)]
    fl(b, [ort(u, y, 0) for u, y in um], mat, nach)
    fl(b, [ort(u, y, dick) for u, y in um], mat, tuple(-v for v in nach))
    for (ua, ya), (ub, yb) in zip(bg, bg[1:]):
        fl(b, [ort(ua, ya, 0), ort(ub, yb, 0), ort(ub, yb, dick), ort(ua, ya, dick)], mat, (0, -1, 0))


def saeule(b, x, z, y0, y1, r, mat, n=6):
    """Schlanke gedrechselte Steinsäule mit Fuß und Kapitell"""
    h = y1 - y0
    b.dreh([(r * 1.5, 0), (r * 1.5, h * .06), (r, h * .11), (r * 1.15, h * .45), (r * .85, h * .82), (r * 1.45, h * .90), (r * 1.6, h)], x, z, n, mat, y0=y0)


# ====================================================================== gerechnete Materialien
def bunt(k, zelle, satt=.75, hell=(.25, .62)):
    """Zufällige kräftige Farbe je Zelle"""
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='3D'); k.setze(w.inputs['Vector'], zelle)
    s = k.n('ShaderNodeSeparateColor'); k.setze(s.inputs[0], w.outputs['Color'])
    c = k.n('ShaderNodeCombineColor', mode='HSV'); k.setze(c.inputs[0], k.mal(k.math('POWER', s.outputs[0], 1.6), .68))   # viel Rot, Orange, Gelb, etwas Grün und Blau, kein Violett
    k.setze(c.inputs[1], k.spanne(s.outputs[1], 0, 1, satt * .6, satt * 1.2)); k.setze(c.inputs[2], k.spanne(s.outputs[2], 0, 1, *hell))
    return c.outputs[0]


def teile_von(k, v, s):
    """(Nummer der Zelle, Lage 0..1 darin)"""
    q = k.math('DIVIDE', v, s)
    return k.math('FLOOR', q), k.math('FRACT', q)


def grau3(k, v):
    return k.vek(v, v, v)


def schild(K, name, felder, grund, kasten=None, rand=None, achse='x', streif=None, punkt=None, dichte=1., verlauf=None):
    """Gemaltes Schild. felder: [(Wort, x0, y0, Breite, Höhe, Farbe, Schattenfarbe oder None)]; kasten: (x0, y0, x1, y1) für den Farbrand; streif: (y0, y1, Farbe); punkt: (x, y, r, Farbe).
    achse 'z': Nasenschild quer zur Wand, von beiden Seiten lesbar. verlauf: zweite Grundfarbe oben"""
    k = K._neu(name, None, dichte)
    seite, quer = 1., k.x
    if achse == 'z':
        s = k.n('ShaderNodeSeparateXYZ'); k.setze(s.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Normal'])
        re = k.math('GREATER_THAN', s.outputs[0], 0.); mitte = (kasten[0] + kasten[2]) / 2
        quer = k.plus(k.mal(k.math('SUBTRACT', k.z, mitte), k.spanne(re, 0, 1, 1, -1)), mitte)   # rechte Seite gespiegelt, damit die Schrift auch dort richtig herum steht
        seite = k.math('GREATER_THAN', k.math('ABSOLUTE', s.outputs[0]), .5)
    c = k.mix(k.spanne(k.y, kasten[1], kasten[3]) if verlauf and kasten else 0., grund, verlauf or grund)
    if streif:
        c = k.mix(k.mal(k.math('GREATER_THAN', k.y, streif[0]), k.math('LESS_THAN', k.y, streif[1])), c, streif[2])
    if punkt:
        px, py, pr, pf = punkt; dx, dy = k.math('SUBTRACT', quer, px), k.math('SUBTRACT', k.y, py)
        d = k.math('SQRT', k.plus(k.mal(dx, dx), k.mal(dy, dy)))
        c = k.mix(k.spanne(d, pr, pr * .96), c, pf); c = k.mix(k.mal(k.spanne(d, pr * .80, pr * .76), k.spanne(d, pr * .62, pr * .66)), c, grund)
    if rand and kasten:
        fx = k.math('MINIMUM', k.math('SUBTRACT', quer, kasten[0]), k.math('SUBTRACT', kasten[2], quer)); fy = k.math('MINIMUM', k.math('SUBTRACT', k.y, kasten[1]), k.math('SUBTRACT', kasten[3], k.y))
        d = k.math('MINIMUM', fx, fy); c = k.mix(k.mal(k.spanne(d, .045, .041), k.spanne(d, .018, .022)), c, rand)
    for wort, x0, y0, w, h, farbe, schatten in felder:
        for ab, f in (((.018, -.018), schatten), ((0, 0), farbe)):
            if f is None:
                continue
            u, v = k.math('DIVIDE', k.math('SUBTRACT', quer, x0 + ab[0]), w), k.math('DIVIDE', k.math('SUBTRACT', k.y, y0 + ab[1]), h)
            t = k.n('ShaderNodeTexImage', extension='CLIP'); t.image = K.schrift
            i = ZEILE[wort]
            k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.plus(u, i % SPALTEN), SPALTEN), k.math('DIVIDE', k.plus(v, i // SPALTEN), ZEILEN), 0.))
            m = k.mal(k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .03), k.spanne(v, 1., .97))), k.mal(k.mal(k.spanne(u, .0, .01), k.spanne(u, 1., .99)), seite))
            c = k.mix(m, c, f)
    c = k.farbmal(c, grau3(k, k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .78, 1.05)))   # von der Sonne ausgeblichen
    c, r, nrm = K._altern(k, c, .55, .5, .08, .45, 0, DRECK, .003, 0, None)
    k.fertig(c, r, nrm)


def ware(K, name, dichte=.5):
    """Regale voller Packungen, Dosen und Gläser im Halbdunkel des Ladens"""
    k = K._neu(name, None, dichte)
    ny, fy = teile_von(k, k.y, .33); nx, fx = teile_von(k, k.plus(k.x, k.mal(ny, .037)), .12)
    c = bunt(k, k.vek(nx, ny, 1.), .62, (.16, .55))
    voll = k.mal(k.spanne(fy, .80, .76), k.mal(k.spanne(fx, .02, .08), k.spanne(fx, .98, .92)))   # Lücken zwischen den Waren, Schatten unter dem nächsten Brett
    c = k.mix(voll, (.012, .010, .008), c)
    c = k.mix(k.spanne(fy, .93, .95), c, (.20, .13, .075))
    k.fertig(k.farbmal(c, (.62, .57, .50)), .6, k.relief(voll, .8, .02))


def stoffe(K, name, dichte=.7):
    """Gefaltete Stoffbahnen, gestapelt in Fächern: jede Lage eine andere kräftige Farbe"""
    k = K._neu(name, None, dichte)
    nf, ff = teile_von(k, k.x, .40); nl, fy = teile_von(k, k.plus(k.y, k.mal(k.rauschen(2.5, 2), .03)), .052)
    c = bunt(k, k.vek(nf, nl, 2.), .78, (.20, .66))
    c = k.farbmal(c, grau3(k, k.mal(k.spanne(fy, 0, .28, .28, 1., weich=True), k.spanne(k.rauschen(14, 2, sx=1, sy=.2), .3, .7, .75, 1.1))))
    steg = k.math('MAXIMUM', k.spanne(ff, .05, .03), k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, .62)), .05, .035))
    c = k.mix(steg, c, (.26, .17, .10))
    k.fertig(k.farbmal(c, (.85, .82, .78)), .8, k.relief(k.math('SINE', k.mal(fy, math.pi)), .8, .02))


def tueten(K, name):
    """Ketten kleiner Tütchen, die vor jedem Krämerladen hängen"""
    k = K._neu(name, None, .9)
    nx, fx = teile_von(k, k.x, .085); ny, fy = teile_von(k, k.y, .105)
    c = bunt(k, k.vek(nx, 0., 7.), .72, (.30, .70))
    c = k.mix(k.mal(k.spanne(fy, .30, .34), k.spanne(fy, .62, .58)), c, k.mix(.5, c, (.8, .78, .7)))
    c = k.farbmal(c, grau3(k, k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', fx, .5)), .5, .40, .25, 1), k.spanne(fy, .0, .08, .5, 1))))
    k.fertig(c, .3, k.relief(k.math('SINE', k.mal(fx, math.pi)), .7, .02))


def lochstein(K, name, s=.22, tint='wand', hell=.80):
    """Brüstung aus gegossenen Lochsteinen: Kreis und vier Blätter je Stein, dahinter dunkel"""
    k = K._neu(name, tint, .85)
    c = k.farbmal(k.bild(K._tex('plastered_wall', 'color'), 2.0), tuple(float(hell / max(x, .02)) for x in K._mittel('plastered_wall')))
    _, u = teile_von(k, k.plus(k.x, k.z), s); _, v = teile_von(k, k.y, s)
    u, v = k.math('SUBTRACT', u, .5), k.math('SUBTRACT', v, .5)
    def kreis(cx, cy, r):
        dx, dy = k.math('SUBTRACT', k.math('ABSOLUTE', u), cx), k.math('SUBTRACT', k.math('ABSOLUTE', v), cy)
        return k.spanne(k.math('SQRT', k.plus(k.mal(dx, dx), k.mal(dy, dy))), r + .015, r - .015)
    loch = k.math('MAXIMUM', k.math('MAXIMUM', kreis(.27, .0, .13), kreis(.0, .27, .13)), k.math('MAXIMUM', kreis(.40, .40, .085), kreis(0., 0., .06)))
    c = k.mix(loch, c, (.02, .018, .015))
    c, r, nrm = K._altern(k, c, .85, .6, .08, .5, 0, DRECK, .003, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., loch), 1., .03, nrm))


def jali(K, name, s=.105):
    """Durchbrochene Steinplatte: Sechsecke und Sterne, dahinter Dunkel"""
    k = K._neu(name, 'wand', 1.)
    c = k.farbmal(k.bild(K._tex('old_sandstone_02', 'color'), 1.5), tuple(float(.78 / max(x, .02)) for x in K._mittel('old_sandstone_02')))
    c = k.mix(.55, c, (.78, .78, .78))
    f = None
    for w in (0, 60, 120):
        q = k.plus(k.mal(k.plus(k.x, k.z), math.cos(R(w)) / s), k.mal(k.y, math.sin(R(w)) / s))
        g = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', q), .5))   # 0 in der Mitte zwischen zwei Stegen, .5 auf dem Steg
        f = g if f is None else k.math('MAXIMUM', f, g)
    loch = k.spanne(f, .36, .33)
    c = k.mix(loch, c, (.018, .014, .010))
    c, r, nrm = K._altern(k, c, .85, .55, .08, .2, 0, DRECK, .003, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., loch), 1., .02, nrm))


def schnitzwerk(K, name, s=.24, dichte=1.):
    """Behauener Sandstein: Rosetten in Feldern, Perlstäbe dazwischen; Vertiefungen dunkler"""
    k = K._neu(name, 'wand', dichte)
    c = k.farbmal(k.bild(K._tex('old_sandstone_02', 'color'), 1.5), tuple(float(.80 / max(x, .02)) for x in K._mittel('old_sandstone_02')))
    c = k.mix(.5, c, (.80, .80, .80))
    _, u = teile_von(k, k.plus(k.x, k.z), s); _, v = teile_von(k, k.y, s)
    u, v = k.math('SUBTRACT', u, .5), k.math('SUBTRACT', v, .5)
    d = k.math('SQRT', k.plus(k.mal(u, u), k.mal(v, v))); w = k.math('ARCTAN2', v, u)
    blatt = k.plus(.27, k.mal(k.math('COSINE', k.mal(w, 8)), .075))
    h = k.math('MAXIMUM', k.mal(k.spanne(k.math('SUBTRACT', blatt, d), 0, .10, 0, 1, weich=True), k.spanne(d, .06, .13, .35, 1)), k.spanne(d, .07, .04))
    kante = k.math('MAXIMUM', k.math('ABSOLUTE', u), k.math('ABSOLUTE', v))
    h = k.math('MAXIMUM', h, k.mal(k.spanne(kante, .41, .44), k.spanne(k.math('SINE', k.mal(k.plus(u, v), 40)), -1, 1, .6, 1)))
    c = k.farbmal(c, grau3(k, k.spanne(h, 0, .8, .42, 1.04)))
    c, r, nrm = K._altern(k, c, .85, .6, .08, .25, 0, DRECK, .003, 0, None)
    k.fertig(c, r, k.relief(h, 1., .03, nrm))


def nagelholz(K, name, raster=.19, r=.026, bretter=.17):
    """Altes Holztor mit Reihen eiserner Nägel"""
    k = K._neu(name, 'akzent', .9)
    c = k.farbmal(k.bild(K._tex('Wood051', 'color'), .8), tuple(float(.62 / max(x, .02)) for x in K._mittel('Wood051')))
    fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, bretter)), .5)), .46, .5, 1, 0)
    fx = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, raster)), .5); fy = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, raster)), .5)
    d = k.mal(k.math('SQRT', k.plus(k.mal(fx, fx), k.mal(fy, fy))), raster)
    c = k.farbmal(c, grau3(k, k.mal(k.spanne(fuge, 0, 1, .35, 1), k.spanne(d, r * .9, r * 1.6, .45, 1))))
    c = k.mix(k.spanne(d, r, r * .72, 0, 1), c, (.10, .085, .07))
    c, ra, nrm = K._altern(k, c, .7, .6, .1, .3, 0, DRECK, .003, .4, (.30, .22, .15))
    k.fertig(c, ra, k.relief(k.plus(k.mal(fuge, .005), k.mal(k.spanne(d, r, 0, 0, 1), .016)), 1., 1., nrm))


def zierfries(K, name, grund=(.60, .24, .165), linie=(.80, .74, .66)):
    """Jaipur: weiße Blütenranken und Linien auf rosa Grund, mit dem Pinsel gemalt"""
    k = K._neu(name, None, 1.)
    _, u = teile_von(k, k.x, .30); v = k.math('SUBTRACT', k.y, 0.)
    u = k.math('SUBTRACT', u, .5); y = k.math('DIVIDE', v, .30)
    d = k.math('SQRT', k.plus(k.mal(u, u), k.mal(y, y))); w = k.math('ARCTAN2', y, u)
    bl = k.math('ABSOLUTE', k.math('SUBTRACT', d, k.plus(.26, k.mal(k.math('COSINE', k.mal(w, 6)), .08))))
    m = k.math('MAXIMUM', k.spanne(bl, .035, .02), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('ABSOLUTE', y), .45)), .03, .02))
    m = k.math('MAXIMUM', m, k.spanne(d, .07, .05))
    c = k.mix(k.mal(m, k.spanne(k.rauschen(9, 3), .3, .5, .65, 1)), grund, linie)
    c, r, nrm = K._altern(k, c, .85, .5, .1, .35, 0, DRECK, .004, 0, None)
    k.fertig(c, r, nrm)


def laub(K, name, farbe=(.035, .10, .02), hell=(.10, .21, .05)):
    k = K._neu(name, None, .5)
    k.fertig(k.mix(k.spanne(k.rauschen(16, 3, versatz=2.2), .35, .65), farbe, hell), .55, k.relief(k.rauschen(22, 2, versatz=5.1), 1., .03))


def stoff(K, name, farbe, borte=None, dichte=.6, takt=.9):
    """Sari oder Wäschestück: Falten, auf Wunsch eine goldene Borte"""
    k = K._neu(name, None, dichte)
    c = k.mix(0., farbe, farbe)
    if borte:
        c = k.mix(k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, takt)), .12, .11), c, borte)
    c = k.farbmal(c, grau3(k, k.spanne(k.rauschen(11, 2, sx=1, sy=.07, versatz=6.6), .3, .7, .55, 1.12)))
    k.fertig(c, .8, None)


def grund_(K):
    """Materialien, die beide Backläufe brauchen"""
    K.schrift = bpy.data.images.load(SCHRIFT)
    K.foto('putz', 'plastered_wall', 1.0, tint='wand', hell=.80, schmutz=.7, var=.09, streifen=.5, relief=.35, kante=.006, dreck=DRECK, dichte=.55)
    K.foto('rand', 'plastered_wall', 1.0, hell=.66, farbe=(1., .97, .89), schmutz=.75, var=.10, streifen=.5, relief=.3, kante=.006, dreck=DRECK, dichte=.62)   # weiß gestrichene Rahmen und Kanten
    K.foto('beton', 'Concrete036', 2.2, farbe=(1.08, 1.03, .95), schmutz=.7, var=.14, streifen=.6, relief=.6, kante=.006, dreck=DRECK, dichte=.5)
    K.foto('holz', 'Wood051', .8, schmutz=.55, var=.12, streifen=.2, relief=.7, kante=.004, dreck=DRECK, abrieb=.35, abriebfarbe=(.42, .33, .24), dichte=.62)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.6, abrieb=.6, dichte=.75)
    K.lack('latten', 'PaintedWood009C', 1.1, bretter=.13, schmutz=.6, abrieb=.6, dichte=.75)
    K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.34, farbe=(.93, 1., 1.04), schmutz=.8, var=.16, streifen=.55, relief=1.4, kante=.003, dreck=(.22, .13, .07), dichte=.55)
    K.glas('glas', vorhang=.4); K.eisen('eisen', rost=.6)
    K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.15)
    K.farbton('innen', (.105, .078, .055), rau=.9, schmutz=.5, var=.25, dichte=.25)
    K.farbton('tank', (.022, .022, .026), rau=.5, schmutz=.35, var=.2, dichte=.36)
    K.farbton('plastik', (.62, .61, .57), rau=.5, schmutz=.7, var=.12, dichte=.5)
    K.farbton('topf', (.36, .14, .07), rau=.85, schmutz=.5, var=.2, dichte=.45)
    K.farbton('sack', (.42, .32, .19), rau=.95, schmutz=.6, var=.2, dichte=.5)
    K.farbton('korn', (.62, .42, .12), rau=.9, schmutz=.2, var=.3, dichte=.5)
    laub(K, 'blatt')
    stoff(K, 'tuch_r', (.52, .035, .10), (.62, .42, .08)); stoff(K, 'tuch_g', (.70, .30, .02), (.45, .04, .05)); stoff(K, 'tuch_t', (.02, .33, .33), (.62, .45, .10)); stoff(K, 'tuch_w', (.70, .68, .63)); stoff(K, 'tuch_b', (.08, .13, .38))
    ware(K, 'ware'); stoffe(K, 'stoffe'); tueten(K, 'tueten')


# ====================================================================== Prüfen ohne Backen, Spielarten
def kachel(K, schluessel, tex, breite, hell=None, orm=False, stapel=False, n=1024, farbe=(1, 1, 1), grau=0., relief=1.):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (suedasien_k_<Schlüssel>), den beide Backläufe teilen. stapel: Foto im Format 2:1 zweimal übereinander; grau: Anteil, um den entfärbt wird"""
    d = 'suedasien_k_' + schluessel
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'n': d + '_n.webp', 'breite': breite}
    if orm:
        e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e
    if REGELN:
        return

    def hol(karte, daten):
        p = K._tex(tex, karte)
        if not p:
            return None
        x = lade(p, n, daten)[:, :, :3]
        if stapel:
            x = x.reshape(n // 2, 2, n, 3).mean(1); x = np.concatenate([x, np.roll(x, n // 2, 1)], 0)
        return x
    lin = von_srgb(hol('color', False))
    if grau:
        lin = lin * (1 - grau) + (lin @ np.array([.2126, .7152, .0722], np.float32))[:, :, None] * grau
    if hell:
        lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
    c = nach_srgb(np.clip(lin * np.array(farbe, np.float32), 0, 1))
    schreibe(os.path.join(K.aus, e['c']), c, 86); schreibe(os.path.join(K.aus, e['c_k']), halb(c), 84)
    flach = np.array((.5, .5, 1.), np.float32); schreibe(os.path.join(K.aus, e['n']), flach + (hol('normal', True) - flach) * relief, 88)
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0; schreibe(os.path.join(K.aus, e['orm']), o, 84)


def probe(K, pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander, ohne zu backen"""
    from mathutils import Vector
    sc = K.sc
    teile = [t for t in K.teile if not nur or t.name in nur]
    sp = max(1, math.ceil(math.sqrt(len(teile) * (1.9 if len(teile) > 3 else 3.5)))); S_ = 4.6
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0); lo, hi = t.grenzen()
        ob.location = ((i % sp) * S_ - (lo[0] + hi[0]) / 2, 0, -(i // sp) * S_ - lo[1])
        ro = K._wand(t, 0, lo, hi)
        if ro:
            bpy.data.objects.remove(ro)
    zl = -(-len(teile) // sp)
    w = sc.world; w.use_nodes = True
    sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R(48); sky.sun_rotation = R(205); sky.sun_intensity = .35
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
    mitte = np.array(((sp - 1) * S_ / 2, 0, -(zl - 1) * S_ / 2 + 1.7))
    cam.data.ortho_scale = max(sp * S_, zl * S_ * 16 / 9) * 1.02
    richt = Vector((.42, -1, float(os.environ.get('RAMPE_HOCH', .22)))).normalized()   # negativ: Blick von der Straße herauf
    cam.location = Vector(mitte) + richt * 60; cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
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
            q = v[idx]; f_ = float(np.linalg.norm(np.cross(q, np.roll(q, -1, 0)).sum(0)) / 2)
            roh_ += f_; gew += f_ * mi[m][1] ** 2; jem[mi[m][0]] = jem.get(mi[m][0], 0.) + f_ * mi[m][1] ** 2
        ges += gew
        print('  %-20s %4d Dreiecke %6.1f m2  gewichtet %5.1f' % (t.name, sum(len(f[0]) - 2 for f in t.f), roh_, gew))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('%s: %d Teile, %d Dreiecke, gewichtete Fläche %.1f m2: bei 65 %% Füllung %.0f Punkte je Meter im 2048er Atlas' % (K.name, len(K.teile), sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile), ges, 2048 * math.sqrt(.65 / ges)))


# Im flachen Fernbild fehlt alles, was weiter als so viele Meter vor der Wand steht: plattgedrückt wären Balkone, Wäsche und Vordächer nur Bretter an der Wand
FLACH_BIS = {'og_balkon': .10, 'og_balkon_b': .10, 'og_k_balkon': .12, 'lauf_eisen': .06, 'lauf_eisen_b': .06, 'lauf_galerie': .06, 'lauf_galerie_b': .06, 'lauf_pult': .02, 'lauf_vordach': .02, 'lauf_vordach_z': .02, 'lauf_traufe': .02}


def boden_tief(alt):
    """Beim Backen liegt der Boden sonst auf Höhe der Türschwelle: Stufen und Ladenbänke darunter lägen im Dunkeln und wären im Schatten der Gasse pechschwarz. Hier liegt er um `sitz` tiefer, also auf der Straße"""
    def wand(self, b, versatz, lo, hi):
        sitz = b.meta.get('sitz') or 0
        if not (b.meta.get('boden') and sitz):
            return alt(self, b, versatz, lo, hi)
        boden = b.meta.pop('boden'); ob = alt(self, b, versatz, lo, hi); b.meta['boden'] = boden
        bm = bmesh.new(); bm.from_mesh(ob.data); x0, x1 = lo[0] - 1.2, hi[0] + 1.2
        bm.faces.new([bm.verts.new(p) for p in ((x0, 0, -sitz), (x1, 0, -sitz), (x1, -3, -sitz), (x0, -3, -sitz))])
        bm.to_mesh(ob.data); bm.free(); return ob
    return wand


Bausatz._wand = boden_tief(Bausatz._wand)


def backe_eins(K):
    """Backt alle Teile als EIN Netz statt Teil für Teil: das Bild ist dasselbe, aber die Szene wird je Durchgang nur einmal eingerichtet (Minuten statt Stunden)"""
    alt, eins = K._backe, {}

    def loese():
        for o in eins.get('teile', ()):
            o.hide_render = False
        if eins:
            bpy.data.objects.remove(eins['netz'])
        eins.clear()

    def backe(art, bild, proben, obs, aktiv=None, rand=8, **kw):
        if len(obs) >= 2:
            if eins.get('fuer') != bool(aktiv):   # erst der Atlas (alle Teile), dann die flache Fernstufe (nur Wandteile, von vorn auf ein Viereck)
                loese()
                for o in bpy.context.selected_objects:
                    o.select_set(False)
                kopien = []
                for o in obs:
                    c = o.copy(); c.data = o.data.copy(); grenze = next((FLACH_BIS.get(t.name) for t in K.teile if t.ob == o), None) if aktiv else None
                    if grenze is not None:
                        bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(-v.co.y for v in f.verts) > grenze], context='FACES'); bm.to_mesh(c.data); bm.free()
                    K.sc.collection.objects.link(c); c.select_set(True); kopien.append(c)
                bpy.context.view_layer.objects.active = kopien[0]
                bpy.ops.object.join()
                eins.update(fuer=bool(aktiv), netz=kopien[0], teile=list(obs))
                for o in obs:
                    o.hide_render = True
            obs = [eins['netz']]
        return alt(art, bild, proben, obs, aktiv=aktiv, rand=rand if aktiv else min(rand, 5), **kw)   # breiterer Rand überschriebe Nachbarinseln
    maske = K._maske

    def breiter(*w):
        """Akzentmaske im flachen Bild um zwei Bildpunkte verbreitern: sonst bleibt am Rand bunter Läden und Türen ein weißer Saum stehen"""
        m = maske(*w); s = m > .8
        for _ in range(2):
            s = s | np.roll(s, 1, 0) | np.roll(s, -1, 0) | np.roll(s, 1, 1) | np.roll(s, -1, 1)
        m[s] = 1.
        return m
    K._backe, K._maske = backe, breiter
    K.fertig(None)
    K._backe, K._maske = alt, maske
    loese()


T = lambda name, **anders: (name, anders)
OHNE_AUSLADUNG = ('lauf_chajja', 'lauf_eisen', 'lauf_eisen_b', 'lauf_jaali', 'lauf_vordach', 'lauf_vordach_z', 'lauf_galerie', 'lauf_galerie_b', 'lauf_pult')   # an freien Ecken nicht um ihre Tiefe verlängern


def sockelfluegel(K, prof, mat, rahmen):
    """Der Sockel der Wand endet am Kasten eines Erdgeschossteils (Stufe, Vordach). Damit daneben keine nackte Wand klafft, bringt jedes Teil sein Stück Sockel bis an den Rahmen selbst mit. rahmen: {Teil: halbe Breite des Rahmens}"""
    for t in K.teile:
        if t.name in rahmen:
            lo, hi = t.grenzen(); xk, xr, si = max(-lo[0], hi[0]), rahmen[t.name], t.meta['sitz']; q = [(z, y - si) for z, y in prof]
            if xk - xr > .02:
                t.profil(q, -xk, -xr, mat); t.profil(q, xr, xk, mat)


def lecks(K):
    """Schaut schräg durch jede Öffnung: trifft ein Strahl keine Vorderseite, sähe man dort durch das ganze Haus"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import normal, tessellate_polygon as tess
    for b in K.teile:
        L = b.meta.get('loch')
        if not L:
            continue
        v, tri, nrm = [Vector(p) for p in b.v], [], []
        for idx, _mi, _uv in b.f:
            for d in tess([[v[i] for i in idx]]):
                q = [idx[i] for i in d]; n = (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]])
                if n.length > 1e-12:
                    g = normal([v[i] for i in idx]); tri.append(q if n.dot(g) > 0 else q[::-1]); nrm.append(g)
        baum = BVHTree.FromPolygons(v, tri); xs, ys = [q[0] for q in L], [q[1] for q in L]; leck, ges, wo = 0, 0, {}
        for i in range(25):
            for j in range(25):
                x, y = min(xs) + (max(xs) - min(xs)) * (i + .5) / 25, min(ys) + (max(ys) - min(ys)) * (j + .5) / 25
                if not sum((ya > y) != (yb > y) and x < (xb - xa) * (y - ya) / (yb - ya) + xa for (xa, ya), (xb, yb) in zip(L, L[1:] + L[:1])) % 2:
                    continue
                for ax, ay in ((0, 0), (1.0, 0), (-1.0, 0), (0, .8), (0, -.5), (.8, .6), (-.8, .6), (2., .2), (-2., .2)):
                    r = Vector((ax, ay, -1)).normalized(); o = Vector((x, y, 0)) - r * 3; ges += 1; frei = True
                    for _k in range(40):
                        h, _n, f, _d = baum.ray_cast(o, r)
                        if h is None:
                            break
                        if nrm[f].dot(r) < 0:
                            frei = False; break
                        o = h + r * 1e-4
                    if frei:
                        leck += 1; wo[(ax, ay)] = wo.get((ax, ay), 0) + 1
        print('Leck %-18s %5.1f %%  %s' % (b.name, 100 * leck / max(ges, 1), wo or ''))


def schluss(K, selbst, arten, vorschau=None):
    """Backt den Bausatz und schreibt die Spielarten: {Name: (Teileliste, Regeln, Kachelschlüssel)}. Die GLB des Hauptbausatzes enthält alle Teile, die Spielarten verweisen mit "glb" darauf"""
    flaechen(K)
    if PROBE == '3':
        return lecks(K)
    if PROBE:
        if PROBE != '2':
            nur = os.environ.get('RAMPE_NUR')
            probe(K, a[2].replace('.png', '-%s.png' % K.name), nur.split(',') if nur else None)
        return
    alle = os.path.join(K.aus, K.name + '_alle.json')
    if not REGELN:
        K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
        K.regeln = arten[selbst][1]
        backe_eins(K)
        os.replace(os.path.join(K.aus, K.name + '.json'), alle)
    for name, (liste, regeln, kacheln) in arten.items():
        js = json.load(open(alle, encoding='utf-8'))
        nach = {t['name']: t for t in js['teile']}
        neu = {t.name: t.meta for t in K.teile}
        teile = []
        for tn, anders in liste:
            t = dict(nach[tn])
            if REGELN:
                t.update({k: v for k, v in neu[tn].items()})
            if tn in OHNE_AUSLADUNG:
                t['kasten'] = t['kasten'][:5] + [0.]
            if t.get('boden') and t['rolle'] == 'eg':   # zwei Zentimeter Luft, die das System neben dem Kasten lässt, wieder schließen
                t['kasten'] = [t['kasten'][0] + .022, *t['kasten'][1:3], t['kasten'][3] - .022, *t['kasten'][4:]]
            t.update(anders)
            teile.append({k: v for k, v in t.items() if v is not None})
        js.update(name=name, regeln=regeln, teile=teile, kacheln={k: K.kacheln[k] for k in kacheln})
        js['quellen'] = js['quellen'] + [{'id': 'Schrift der Schilder: Noto Sans Devanagari, Inter (liegen Blender bei; gebacken ist nur das Schriftbild)', 'quelle': 'https://github.com/notofonts/devanagari , https://github.com/rsms/inter', 'lizenz': 'SIL Open Font License 1.1'}]
        if name != selbst:
            js['glb'] = selbst
        json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        namen = {t['name'] for t in teile}
        print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(namen), sum(nach[n]['dreiecke'] for n in namen)))
    if vorschau and not REGELN:
        K.vorschau(*vorschau[0], **vorschau[1])


FLACH = lambda farben, kamine: {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farben': farben, 'kamine': kamine, 'attika': ATT}


# ====================================================================== Backlauf 1: Stadt von heute und Dorf
def stadt():
    K = Bausatz('suedasien', a[0], a[1])
    grund_(K)
    K.foto('blende', 'Concrete036', 2.2, hell=.50, farbe=(1.0, .96, .86), schmutz=.85, var=.16, streifen=.8, relief=.5, kante=.006, dreck=(.045, .042, .035), dichte=.42)   # Sonnenblenden: einst weiß gestrichen, vom Regen geschwärzt
    K.foto('ziegel', 'Bricks101', 2.0, farbe=(.86, .90, .86), schmutz=.5, var=.14, streifen=.3, relief=1.3, kante=.004, dreck=DRECK, dichte=.62)
    K.foto('putz_d', 'plastered_wall', 1.0, tint='wand', hell=.80, schmutz=.7, var=.09, streifen=.5, relief=.35, kante=.008, dreck=DRECK, dichte=.26)
    K.foto('ziegel_d', 'Bricks101', 2.0, farbe=(.86, .90, .86), schmutz=.5, var=.14, streifen=.3, relief=1.3, kante=.004, dreck=DRECK, dichte=.34)
    K.foto('beton_d', 'Concrete036', 2.2, farbe=(1.08, 1.03, .95), schmutz=.7, var=.14, streifen=.6, relief=.6, kante=.006, dreck=DRECK, dichte=.28)
    K.foto('wellblech', 'worn_corrugated_iron', 1.8, farbe=(1.0, .92, .84), schmutz=.5, var=.18, streifen=.2, relief=1.6, kante=0, dreck=(.22, .10, .05), dichte=.5)
    K.foto('hohlziegel', 'clay_roof_tiles', 3.0, farbe=(1.25, 1.15, 1.1), schmutz=.4, var=.15, streifen=.1, relief=1.8, kante=0, dichte=.55)
    K.foto('lehm', 'clay_plaster', 2.0, hell=.25, farbe=(1.36, 1.0, .68), schmutz=.5, var=.15, streifen=.2, relief=1., kante=.012, dreck=(.14, .10, .07), dichte=.5)
    K.foto('blechtor', 'PaintedMetal012', 1.3, tint='akzent', hell=.70, schmutz=.65, var=.12, streifen=.45, relief=.6, kante=.003, dreck=(.16, .09, .05), dichte=.6)
    K.farbton('eisen_a', (.62, .62, .62), rau=.5, tint='akzent', schmutz=.5, var=.12, dichte=.6)
    K.farbton('alu', (.42, .42, .41), rau=.45, schmutz=.5, var=.1, dichte=.5)
    K.farbton('khaki', (.34, .33, .28), rau=.6, schmutz=.6, var=.14, dichte=.55)
    K.farbton('rost', (.21, .10, .05), rau=.9, schmutz=.3, var=.3, dichte=.45)
    K.farbton('bambus', (.42, .32, .17), rau=.7, schmutz=.6, var=.25, dichte=.5)
    K.farbton('plane', (.03, .14, .40), rau=.45, schmutz=.45, var=.2, dichte=.5)
    K.farbton('dung', (.150, .085, .042), rau=1., schmutz=.4, var=.3, dichte=.5)
    K.farbton('kabel', (.018, .018, .020), rau=.6, schmutz=.2, var=.2, dichte=.35)
    K.farbton('orange', (.62, .17, .02), rau=.6, schmutz=.3, var=.3, dichte=.6)
    K.lack('kuehlrost', 'PaintedWood009C', 1.1, tint=None, hell=.20, lamellen=.06, schmutz=.7, dichte=.6)
    lochstein(K, 'jaali')
    GELB, WEISS, ROT, BLAU, GRUEN, SCHWARZ = (.80, .52, .03), (.80, .78, .72), (.55, .025, .02), (.02, .07, .34), (.01, .20, .07), (.02, .02, .02)
    KS = (-1.30, 2.18, 1.30, 2.72)
    schild(K, 'schild_kram', [('GENERAL STORE', -1.18, 2.29, 1.75, .40, WEISS, SCHWARZ), ('COLD DRINKS', .62, 2.42, .62, .16, GELB, None)], ROT, KS, GELB, streif=(2.18, 2.26, GELB))
    schild(K, 'schild_kirana', [('\u093fकराना', -.75, 2.22, 1.55, .42, ROT, None), ('RICE & FLOUR', .55, 2.36, .66, .17, BLAU, None)], GELB, KS, ROT, punkt=(-1.03, 2.45, .17, ROT))
    schild(K, 'schild_tee', [('चाय', -1.22, 2.24, 1.0, .42, GELB, SCHWARZ), ('TEA STALL', -.20, 2.27, 1.40, .36, WEISS, SCHWARZ)], BLAU, KS, WEISS, verlauf=(.02, .20, .50))
    schild(K, 'schild_stoff', [('SAREES', -1.20, 2.25, 1.30, .40, WEISS, SCHWARZ), ('SUITS & FABRICS', .12, 2.33, 1.08, .24, GELB, None)], (.36, .02, .15), KS, GELB)
    schild(K, 'schild_handy', [('MOBILE SHOP', -1.20, 2.25, 1.55, .40, WEISS, SCHWARZ), ('RECHARGE', .42, 2.33, .80, .23, GELB, None)], (.0, .13, .15), KS, GELB, verlauf=(.0, .30, .30))
    schild(K, 'schild_apo', [('MEDICAL STORE', -.92, 2.25, 2.10, .40, GRUEN, None)], WEISS, KS, GRUEN, punkt=(-1.05, 2.45, .16, ROT))
    schild(K, 'schild_nase', [('MOBILE REPAIR', .21, .47, .78, .20, WEISS, None), ('TAILOR', .26, .135, .68, .255, SCHWARZ, None)], BLAU, (.16, .0, 1.04, .78), WEISS, achse='z', streif=(.0, .41, GELB))

    # ---------- Obergeschoss, gestrichene Häuser: Holzfenster mit Eisenstäben unter der Sonnenblende
    W, H = 1.15, 1.25
    L = RE(W, H)

    def kopf(b, w=W, h=H, tief=.48):
        chajja(b, -w / 2 - .24, w / 2 + .24, h + .13, tief)

    b = K.teil('og_fenster', 'og', loch=L, sitz=.92, gewicht=4, familie='holz')
    fasche(b, L); bank(b, W); kopf(b)
    b.fenster(L, .12, 'lack', 'glas', nx=3, ny=2, rb=.05)
    staebe(b, -W / 2, W / 2, 0, H, -.05, 7)

    b = K.teil('og_fenster_auf', 'og', loch=L, sitz=.92, gewicht=2.5, familie='holz')   # Flügel nach außen offen, dahinter dunkler Raum, Tuch zum Lüften
    fasche(b, L); bank(b, W); kopf(b)
    b.scheibe(L, -.17, 'dunkel'); b.zug([(0, -.09), (-.05, -.09), (-.05, -.14)], L, 'lack')
    staebe(b, -W / 2, W / 2, 0, H, -.05, 7)
    fluegel(b, -W / 2 - .02, .02, H - .02, .40); klappe(b, W / 2 + .02, W / 2 + .42, .02, H - .02, .025)
    tuch(b, -.30, .12, .20, .62, -.035, 'tuch_t', 2, .02)

    b = K.teil('og_kuehler', 'og', loch=L, sitz=.92, gewicht=1, familie='holz')   # Verdunstungskühler: Blechkasten mit nassen Matten auf Winkeln vor dem Fenster
    fasche(b, L); kopf(b)
    b.fenster(L, .12, 'lack', 'glas', nx=3, ny=2, rb=.05)
    staebe(b, -W / 2, W / 2, .74, H, -.05, 3)
    b.quader(-.36, -.04, .02, .36, .70, .56, 'khaki', ohne='hv')
    wq(b, -.36, -.04, .36, .70, .56, 'khaki')
    wq(b, -.29, .06, .29, .62, .567, 'kuehlrost')
    for s in (-1, 1):
        sq(b, s * .367, .06, .62, .10, .49, 'kuehlrost', s)
    for s in (-.30, .30):
        stange(b, (s, -.06, 0), (s, -.06, .58), .035, 'rost'); stange(b, (s, -.06, .54), (s, -.52, .0), .03, 'rost')

    WM, HM = 1.5, 1.2
    LM = RE(WM, HM)
    b = K.teil('og_kasten', 'og', loch=LM, sitz=.95, gewicht=3, familie='modern')   # Schiebefenster hinter gestrichenem Eisenkorb mit Raute
    fasche(b, LM, 'rand', .07); bank(b, WM); kopf(b, WM, HM, .45)
    b.fenster(LM, .12, 'alu', 'glas', nx=2, ny=1, rb=.045)
    zg, x0, x1, y0, y1 = .15, -WM / 2 - .04, WM / 2 + .04, -.02, HM + .02
    for i in range(9):
        x = x0 + (x1 - x0) * i / 8
        stange(b, (x, y0, zg), (x, y1, zg), .015, 'eisen_a')
    for y in (y0, y0 + .30, y1 - .30, y1):
        stange(b, (x0, y, zg), (x1, y, zg), .022, 'eisen_a')
    for x in (x0, x1):
        for y in (y0, y1):
            stange(b, (x, y, 0), (x, y, zg), .022, 'eisen_a')
    m = (y0 + y1) / 2
    for p, q in (((-.36, m), (0, y1 - .30)), ((0, y1 - .30), (.36, m)), ((.36, m), (0, y0 + .30)), ((0, y0 + .30), (-.36, m))):
        stange(b, (*p, zg + .012), (*q, zg + .012), .02, 'eisen_a')

    b = K.teil('og_band', 'og', loch=LM, sitz=.95, gewicht=1.2, familie='modern')   # dreiteiliges Fenster, ein Feld mit Zeitungspapier verklebt; Wäscheleine an der Blende
    fasche(b, LM, 'rand', .07); bank(b, WM); kopf(b, WM, HM, .45)
    b.fenster(LM, .10, 'alu', 'glas', nx=3, ny=1, rb=.045)
    staebe(b, -WM / 2, WM / 2, 0, HM, -.04, 8, 'eisen_a', 2)
    stange(b, (-.95, HM - .02, .40), (.95, HM - .02, .40), .012, 'eisen')
    for x in (-.95, .95):
        stange(b, (x, HM + .12, .40), (x, HM - .02, .40), .012, 'eisen')
    tuch(b, -.88, -.50, .30, HM - .02, .39, 'tuch_w', 2); tuch(b, .42, .86, -.10, HM - .02, .39, 'tuch_r', 3)

    # niedrige Fassung für zweigeschossige Häuser: dort sind die Räume manchmal nur 2 m hoch
    WN, HN = 1.1, .92
    LN = RE(WN, HN)
    for name, gewicht in (('og_klein', 3), ('og_klein_auf', 2)):
        b = K.teil(name, 'og', loch=LN, sitz=.86, gewicht=gewicht, familie='klein')
        fasche(b, LN, 'rand', .07); bank(b, WN); chajja(b, -WN / 2 - .16, WN / 2 + .16, HN + .07, .42, d=.06)
        if gewicht == 3:
            b.fenster(LN, .12, 'lack', 'glas', nx=3, ny=1, rb=.05)
        else:
            b.scheibe(LN, -.17, 'dunkel'); b.zug([(0, -.09), (-.05, -.09), (-.05, -.14)], LN, 'lack')
            klappe(b, -WN / 2 - .50, -WN / 2 - .02, .02, HN - .02, .025); fluegel(b, WN / 2 + .02, .02, HN - .02, .46)
        staebe(b, -WN / 2, WN / 2, 0, HN, -.05, 5)

    # Balkon über eine Achse
    WT, HT = .95, 2.05
    LT = RE(WT, HT)
    for name, gewicht in (('og_balkon', 1), ('og_balkon_b', 1.3)):
        b = K.teil(name, 'og', loch=LT, sitz=.08, gewicht=gewicht, balkon=1)
        fasche(b, LT)
        klappe(b, -WT / 2, -.005, 0, HT, -.13); klappe(b, .005, WT / 2, 0, HT, -.13)
        chajja(b, -1.16, 1.16, HT + .12, .80)
        b.quader(-1.13, -.20, 0, 1.13, -.05, .95, 'blende', ohne='h')
        gelaender(b, -1.08, 1.08, -.05, .88, .90, 'eisen_a', .16, .90)
        if gewicht == 1:
            tuch(b, -.95, -.30, .24, .93, .945, 'tuch_w', 3); tuch(b, .22, .52, .46, .93, .945, 'tuch_b', 2)
            pflanze(b, .74, -.05, .70)
        else:   # fast leer: Pflanzen und ein kleines Handtuch
            tuch(b, .30, .72, .50, .93, .945, 'tuch_b', 2)
            pflanze(b, -.72, -.05, .70); pflanze(b, -.40, -.05, .74, .10, .26)

    # Balkontür mit Fenster daneben: die Reihe hinter den durchlaufenden Balkonen
    LL = [(-1.0, 0), (-.08, 0), (-.08, .82), (1.0, .82), (1.0, 1.84), (-1.0, 1.84)]
    b = K.teil('og_tuer', 'og', loch=LL, sitz=.05, gewicht=.001, familie='tuer', balkon=1)
    b.zug([(.07, 0), (.07, .022), (0, .022), (0, -.15)], LL, 'rand')
    klappe(b, -1.0, -.545, 0, 1.84, -.12); klappe(b, -.535, -.08, 0, 1.84, -.12)
    wq(b, -.08, .82, 1.0, 1.84, -.13, 'glas')
    for x0_, x1_ in ((-.08, -.03), (.44, .50), (.95, 1.0)):
        b.quader(x0_, .82, -.13, x1_, 1.84, -.09, 'lack', ohne='hou')
    for y in (.82, 1.77):
        b.quader(-.03, y, -.13, .95, y + .06, -.095, 'lack', ohne='hlr')
    staebe(b, -.08, 1.0, .82, 1.84, -.05, 6)

    # durchlaufende Balkone als Lauf über den Geschossen
    BL = 4.2
    for name, ebenen in (('lauf_eisen', [2, 4]), ('lauf_eisen_b', [1, 3, 5])):   # abwechselnd behängt, damit nicht an jedem Geschoss dasselbe Tuch hängt
        b = K.teil(name, 'lauf', breite=BL, ebene=ebenen, anteil=.48, vorn=1, reihe='tuer', familien=['holz'])
        b.quader(0, -.16, 0, BL, 0, 1.0, 'blende', ohne='h')
        gelaender(b, .06, BL - .06, 0, .95, .95, 'eisen_a', .17, .95)
        if name == 'lauf_eisen':
            tuch(b, .55, 1.45, .15, .99, .985, 'tuch_g', 4); tuch(b, 2.95, 3.35, .40, .99, .985, 'tuch_b', 2)
            pflanze(b, 2.1, 0, .78); pflanze(b, 2.45, 0, .80, .11, .3)
        else:
            tuch(b, 2.50, 3.05, .42, .99, .985, 'tuch_w', 2); pflanze(b, .55, 0, .78)

    b = K.teil('lauf_jaali', 'lauf', breite=BL, ebene=[1, 2, 3, 4, 5], anteil=.5, vorn=1, reihe='tuer', familien=['modern'])
    b.quader(0, -.16, 0, BL, 0, 1.0, 'blende', ohne='h')
    for i in range(4):
        x = .0 + (BL - .24) * i / 3
        b.quader(x, 0, .86, x + .24, .92, 1.0, 'putz', ohne='uo')
        if i < 3:
            wq(b, x + .24, .0, x + (BL - .24) / 3, .92, .965, 'jaali'); wq(b, x + .24, .0, x + (BL - .24) / 3, .92, .90, 'jaali')
            b.f[-1] = (b.f[-1][0][::-1], b.f[-1][1], None)
    for x, s in ((0, -1), (BL, 1)):
        sq(b, x, 0, .92, 0, .86, 'putz', s); sq(b, x - s * .10, 0, .92, 0, .86, 'putz', -s)
    b.quader(-.03, .92, .82, BL + .03, .99, 1.04, 'rand'); b.quader(-.03, .92, 0, .14, .99, .82, 'rand', ohne='hv'); b.quader(BL - .14, .92, 0, BL + .03, .99, .82, 'rand', ohne='hv')

    # ---------- rohe Häuser: jedes Teil füllt ein ganzes Feld (halbe Betonstützen, Deckenrand, Ziegel dazwischen)
    BW, BH, SH, RH, ZB, ZC = 3.0, 3.05, .14, .30, .012, .05
    LF = RE(W, H, .92)

    def roh(name, gewicht, loch=None):
        b = K.teil(name, 'og', voll=1, breite=BW, gewicht=gewicht, familie='roh', **({'loch': loch} if loch else {}))
        b.quader(-BW / 2, 0, 0, -BW / 2 + SH, BH - RH, ZC, 'beton', ohne='houl'); b.quader(BW / 2 - SH, 0, 0, BW / 2, BH - RH, ZC, 'beton', ohne='hour')
        b.quader(-BW / 2, BH - RH, 0, BW / 2, BH, ZC + .012, 'beton', ohne='holr')
        xa, xb, yo = -BW / 2 + SH, BW / 2 - SH, BH - RH
        if loch:
            xs, ys = [p[0] for p in loch], [p[1] for p in loch]
            lx0, lx1, ly0, ly1 = min(xs), max(xs), min(ys), max(ys)
            for q in ((xa, 0, xb, ly0), (xa, ly1, xb, yo), (xa, ly0, lx0, ly1), (lx1, ly0, xb, ly1)):
                wq(b, *q, ZB, 'ziegel')
            b.zug([(0, ZB), (0, -.22)], loch, 'ziegel')
            b.quader(lx0 - .2, ly1, ZB, lx1 + .2, ly1 + .15, ZB + .014, 'beton', ohne='h')
        else:
            wq(b, xa, 0, xb, yo, ZB, 'ziegel')
        return b

    b = roh('og_roh_a', 3, LF)
    b.fenster(LF, .14, 'holz', 'glas', nx=3, ny=2, rb=.05)
    staebe(b, -W / 2, W / 2, .92, .92 + H, -.06, 7)
    chajja(b, -W / 2 - .2, W / 2 + .2, .92 + H + .08, .42, 'beton')
    LN = RE(.62, .52, 1.78)
    b = roh('og_roh_leer', 1.1, LN)                  # Feld mit kleinem Lüftungsfenster vom Bad
    b.scheibe(LN, -.20, 'dunkel'); staebe(b, -.31, .31, 1.78, 2.30, -.06, 4)
    LO = RE(1.05, 1.45, .85)
    b = roh('og_roh_loch', 1.2, LO)                  # unfertig: Öffnung mit blauer Plane verhängt
    b.scheibe(LO, -.22, 'dunkel')
    fl(b, [(-.62, .98, .05), (-.05, .90, .09), (0, 2.36, .03), (-.62, 2.34, .03)], 'plane', (0, 0, 1)); fl(b, [(-.05, .90, .09), (.60, 1.12, .04), (.62, 2.34, .03), (0, 2.36, .03)], 'plane', (0, 0, 1))

    # ---------- Erdgeschoss: Läden
    WS, HS = 2.3, 2.12
    LS = RE(WS, HS)

    def laden(name, gewicht, schildmat, auf=True, rueck='ware', tiefe=1.0):
        b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.12, gewicht=gewicht, boden=1, breit=1)
        b.zug([(.09, 0), (.09, .03), (0, .03), (0, -.10)], LS, 'beton')
        b.quader(-1.28, -.12, 0, 1.28, 0, .42, 'beton', ohne='hu')
        b.quader(KS[0], KS[1], .03, KS[2], KS[3], .11, schildmat, ohne='h')
        if auf:
            b.zug([(0, -.10), (0, -tiefe)], LS, 'innen'); b.scheibe(LS, -tiefe, rueck)
            b.quader(-WS / 2, HS - .24, -.12, WS / 2, HS, -.04, 'rolltor', ohne='hlro')   # aufgerollter Laden
        else:
            b.scheibe(LS, -.08, 'rolltor'); b.quader(-WS / 2, 0, -.08, WS / 2, .07, -.05, 'eisen', ohne='hlru')
            b.quader(-.07, .30, -.08, .07, .36, -.03, 'eisen', ohne='h')
        return b

    b = laden('eg_zu', 1.3, 'schild_apo', False)
    b = laden('eg_kirana', 2, 'schild_kirana')                                    # Krämer: Säcke mit Reis, Linsen, Gewürz vor der Theke, Ketten mit Tütchen
    b.quader(-1.05, 0, -.45, .35, .82, -.12, 'holz', ohne='hul'); wq(b, -1.05, .82, .35, 1.10, -.14, 'ware')
    for x, z, r, h in ((-.92, .19, .19, .42), (-.47, .21, .18, .38), (-.03, .19, .19, .44), (.42, .20, .17, .36)):
        sack(b, x, z, r, h)
    for x0_, x1_, y in ((-1.10, -.76, 1.05), (-.60, -.26, 1.22), (.62, 1.05, 1.0)):
        wq(b, x0_, y, x1_, HS - .22, -.02, 'tueten', True)
    b = laden('eg_kram', 2, 'schild_kram')                                        # Gemischtwaren unter einer blauen Plane, Kästen und Bälle davor
    b.quader(-1.05, 0, -.40, 1.05, .78, -.10, 'blechtor', ohne='hu'); wq(b, -.9, .78, .2, 1.05, -.14, 'ware'); wq(b, .3, .78, 1.0, 1.0, -.13, 'orange')
    for x0_, x1_, y in ((-1.12, -.70, 1.12), (.40, .74, 1.30), (.80, 1.12, 1.05)):
        wq(b, x0_, y, x1_, HS - .22, -.02, 'tueten', True)
    P = [(-1.30, 2.16, .10), (1.30, 2.16, .10), (1.34, 1.86, 1.15), (-1.26, 1.80, 1.15)]
    fl(b, [P[0], P[1], (0, 1.76, .66)], 'plane', (0, 1, .4), True); fl(b, [P[1], P[2], (0, 1.76, .66)], 'plane', (0, 1, .4), True); fl(b, [P[2], P[3], (0, 1.76, .66)], 'plane', (0, 1, .4), True); fl(b, [P[3], P[0], (0, 1.76, .66)], 'plane', (0, 1, .4), True)
    for x, y in ((1.34, 1.88), (-1.26, 1.82)):
        stange(b, (x * .98, -.12, 1.13), (x, y, 1.15), .035, 'bambus', 4)
    b = laden('eg_tee', 1.6, 'schild_tee')                                        # Teestand: Tresen mit Kocher, Kessel, Keksgläsern, Bank davor
    b.quader(-1.05, 0, -.35, .55, .80, .10, 'blechtor', ohne='hu'); b.quader(-1.08, .80, -.38, .58, .84, .14, 'alu', ohne='hu')
    b.dreh([(.16, 0), (.17, .10), (.10, .20), (.05, .22), (.0, .27)], -.80, -.08, 8, 'alu', y0=.90); b.quader(-.98, .84, -.26, -.60, .90, .08, 'eisen', ohne='u')
    for x in (-.32, -.10, .12):
        b.dreh([(.085, 0), (.09, .17), (.06, .20)], x, -.05, 6, 'orange', y0=.84); b.dreh([(.065, .20), (.065, .24), (0, .245)], x, -.05, 6, 'alu', y0=.84)
    wq(b, .62, 1.15, 1.08, HS - .22, -.02, 'tueten', True)
    b.quader(-.9, .27, .50, .5, .32, .78, 'holz')
    for x in (-.8, .4):
        b.quader(x - .03, -.12, .54, x + .03, .27, .74, 'holz', ohne='uo')
    b = laden('eg_stoff', 1.6, 'schild_stoff', rueck='stoffe')                    # Sariladen: Stoffstapel bis unter die Decke, Saris hängen vor der Tür
    b.quader(-1.05, 0, -.60, 1.05, .38, -.12, 'rand', ohne='hu')
    wq(b, -1.05, .38, -.25, .80, -.35, 'stoffe'); wq(b, .3, .38, 1.05, .70, -.40, 'stoffe')
    stange(b, (-1.28, 2.12, .22), (1.28, 2.12, .22), .02, 'eisen')
    tuch(b, -1.25, -.82, .30, 2.12, .20, 'tuch_g', 4, .06); tuch(b, -.79, -.52, .42, 2.12, .20, 'tuch_t', 3, .05); tuch(b, .84, 1.26, .28, 2.12, .20, 'tuch_r', 4, .06)

    b = laden('eg_handy', 1.5, 'schild_handy')                                    # Handyladen: Glastheke, Plakate, Hüllen an Haken
    b.quader(-1.05, 0, -.52, 1.05, .10, -.14, 'alu', ohne='hu'); b.quader(-1.05, .88, -.52, 1.05, .93, -.12, 'alu', ohne='h'); wq(b, -1.02, .10, 1.02, .88, -.17, 'ware')
    for x in (-1.03, -.35, .35, 1.03):
        b.quader(x - .02, .10, -.17, x + .02, .88, -.14, 'alu', ohne='hou')
    for x0_, x1_, y0_, y1_, m_ in ((-1.10, -.72, 1.12, 1.80, 'tuch_b'), (-.66, -.36, 1.20, 1.80, 'orange'), (.80, 1.10, 1.06, 1.80, 'plane')):
        wq(b, x0_, y0_, x1_, y1_, -.03 if m_ != 'orange' else -.05, m_, True); wq(b, x0_ + .05, y0_ + .22, x1_ - .05, y1_ - .07, -.022 if m_ != 'orange' else -.042, 'plastik')
    wq(b, .34, 1.30, .70, 1.80, -.045, 'tuch_t', True); wq(b, .39, 1.50, .65, 1.74, -.037, 'plastik')

    # Hauseingang: Eisentür mit Gitter, darüber Blende und Hausnummer
    WE, HE = 1.1, 2.1
    LE = RE(WE, HE)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LE, sitz=.28, gewicht=2, boden=1)
    b.zug([(.10, 0), (.10, .03), (0, .03), (0, -.18)], LE, 'rand')
    b.scheibe(LE, -.16, 'dunkel')
    for s in (-1, 1):
        x0_, x1_ = (-WE / 2, -.01) if s < 0 else (.01, WE / 2)
        b.quader(x0_, 0, -.11, x1_, .85, -.08, 'blechtor', ohne='h'); b.quader(x0_ + .07, .12, -.08, x1_ - .07, .72, -.068, 'blechtor', ohne='h')
        for i in range(5):
            stange(b, (x0_ + .04 + (x1_ - x0_ - .08) * i / 4, .85, -.095), (x0_ + .04 + (x1_ - x0_ - .08) * i / 4, HE - .04, -.095), .016 if 0 < i < 4 else .04, 'eisen_a')
        for y in (1.45, HE - .06):
            stange(b, (x0_, y, -.095), (x1_, y, -.095), .035, 'eisen_a')
    stufen(b, .80, .34, .95, .66, .14, 'beton')
    chajja(b, -.95, .95, HE + .16, .75)

    WF, HF = 1.35, 2.0
    LG = RE(WF, HF)
    b = K.teil('eg_tuer_gitter', 'eg', art='tuer', loch=LG, sitz=.14, gewicht=1.8, boden=1)   # Scherengitter vor dem offenen Treppenhaus, ein Stück aufgeschoben
    b.zug([(.12, 0), (.12, .025), (0, .025), (0, -.20)], LG, 'rand'); b.zug([(0, -.20), (0, -1.35)], LG, 'innen'); b.scheibe(LG, -1.35, 'innen')
    for i in range(5):
        wq(b, -WF / 2, .17 * i, WF / 2, .17 * (i + 1), -.42 - .22 * i, 'beton_d'); dq(b, -WF / 2, WF / 2, .17 * (i + 1), -.64 - .22 * i, -.42 - .22 * i, 'beton_d')
    b.quader(-WF / 2, HF - .06, -.10, WF / 2, HF, -.04, 'eisen_a', ohne='hlr'); b.quader(-WF / 2, 0, -.09, WF / 2, .025, -.05, 'eisen_a', ohne='hlru')
    xs = [-WF / 2 + .03 + .115 * i for i in range(9)]
    for x in xs:
        b.quader(x - .010, .02, -.08, x + .010, HF - .05, -.062, 'eisen_a', ohne='hou')
    for y0_ in (.12, .74, 1.36):
        for i in range(0, 8, 2):
            for ya, yb in ((y0_, y0_ + .46), (y0_ + .46, y0_)):
                stange(b, (xs[i], ya, -.055), (xs[i + 2], yb, -.055), .018, 'eisen_a')
    b.quader(xs[-1] - .02, .95, -.06, xs[-1] + .03, 1.12, -.03, 'eisen', ohne='h'); b.quader(-.85, -.14, 0, .85, 0, .42, 'beton', ohne='hu')

    WX, HX = 1.0, 1.98
    LX = RE(WX, HX)
    b = K.teil('eg_tuer_holz', 'eg', art='tuer', loch=LX, sitz=.16, gewicht=2, boden=1)   # zweiflügelige Holztür mit Füllungen, darüber vergittertes Oberlicht
    b.zug([(.13, 0), (.13, .035), (0, .035), (0, -.15)], LX, 'rand'); b.quader(-WX / 2 - .20, HX + .13, 0, WX / 2 + .20, HX + .21, .11, 'rand', ohne='h')
    for s_ in (-1, 1):
        x0_, x1_ = (-WX / 2, -.004) if s_ < 0 else (.004, WX / 2)
        b.quader(x0_, 0, -.13, x1_, 1.60, -.09, 'lack', ohne='h')
        fuge(b, 0, 0, 1.60, -.13) if s_ > 0 else None
        for y0_, y1_ in ((.10, .52), (.62, 1.04), (1.14, 1.50)):
            b.quader(x0_ + .09, y0_, -.09, x1_ - .09, y1_, -.072, 'lack', ohne='h')
    b.quader(-WX / 2, 1.60, -.14, WX / 2, 1.67, -.07, 'lack', ohne='hlr'); wq(b, -WX / 2, 1.67, WX / 2, HX, -.13, 'dunkel')
    for i in range(6):
        stange(b, (-WX / 2 + WX * (i + .5) / 6, 1.67, -.09), (-WX / 2 + WX * (i + .5) / 6, HX, -.09), .018, 'eisen')
    b.quader(-.05, .92, -.09, .05, .97, -.06, 'eisen', ohne='h'); b.quader(-.78, -.16, 0, .78, 0, .36, 'beton', ohne='hu')

    WG, HG = 2.3, 2.05
    LG = RE(WG, HG)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LG, sitz=.04, gewicht=.5, boden=1, breit=1)   # Blechtor vor Hof oder Stellplatz, oben Strahlen aus Flacheisen
    b.zug([(.10, 0), (.10, .03), (0, .03), (0, -.41)], LG, 'beton')
    b.scheibe(LG, -.40, 'dunkel')
    for s in (-1, 1):
        x0_, x1_ = (-WG / 2 + .02, -.015) if s < 0 else (.015, WG / 2 - .02)
        b.quader(x0_, .05, -.10, x1_, 1.40, -.07, 'blechtor', ohne='h')
        for y0_, y1_ in ((.14, .68), (.76, 1.32)):
            b.quader(x0_ + .10, y0_, -.07, x1_ - .10, y1_, -.055, 'blechtor', ohne='h')
        c = (x0_ + x1_) / 2
        for t in np.linspace(R(18), R(162), 7):
            stange(b, (c, 1.40, -.085), (c + .56 * math.cos(t), 1.40 + .56 * math.sin(t), -.085), .02, 'eisen_a')
        for x in (x0_ + .02, x1_ - .02):
            stange(b, (x, 1.40, -.085), (x, HG - .03, -.085), .04, 'eisen_a')
        stange(b, (x0_, HG - .04, -.085), (x1_, HG - .04, -.085), .04, 'eisen_a')

    # ---------- Bänder
    b = K.teil('sims', 'sims', breite=2.4)           # Dachdecke steht als Traufplatte vor, oben auf der Brüstung eine weiße Abdeckung
    b.profil([(0, -.15), (.36, -.13), (.36, -.03), (0, .0)], 0, 2.4, 'blende')
    b.quader(0, ATT, -.27, 2.4, ATT + .07, .05, 'blende', ohne='lru')
    b = K.teil('band', 'band', breite=2.4)           # Deckenrand, weiß abgesetzt
    b.profil([(0, -.13), (.05, -.13), (.05, .05), (0, .05)], 0, 2.4, 'rand')
    b = K.teil('sockel', 'sockel', breite=2.4, boden=1)
    b.profil([(.035, 0), (.035, .46), (0, .50)], 0, 2.4, 'beton')
    rz = random.Random(7)
    b = K.teil('krone_eisen', 'krone', breite=3.2, reihen=1, rundum=1, waende=['roh', 'putz'])   # Stützenstümpfe mit Bewehrungseisen: das nächste Geschoss kommt, wenn Geld da ist
    b.quader(1.46, 0, -.26, 1.74, ATT + .32, .02, 'beton_d', ohne='u')
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        o = (1.6 + sx * .09, ATT + .32, -.12 + sz * .09)
        stange(b, o, (o[0] + (rz.random() - .5) * .16, ATT + .95 + rz.random() * .5, o[2] + (rz.random() - .5) * .16), .026, 'rost')

    # Kabelbündel vor der Fassade, Zähler und Verteilerkasten
    b = K.teil('lauf_kabel', 'lauf', breite=5.0, ebene=[1], anteil=.75, vorn=1)
    for y, z, d, s in ((-.10, .16, .035, .16), (-.15, .20, .05, .30), (-.06, .24, .022, .22), (-.20, .14, .028, .10)):
        seil(b, haenge((0, y, z), (2.6, y, z), s, 4) + haenge((2.6, y, z), (5.0, y, z), s * .7, 3)[1:], d, 'kabel')
    stange(b, (2.6, -.02, 0), (2.6, -.02, .28), .035, 'rost'); stange(b, (2.6, -.24, 0), (2.6, -.24, .24), .03, 'rost')
    b.quader(3.0, -.62, 0, 3.34, -.20, .16, 'plastik', ohne='h'); seil(b, [(3.2, -.62, .08), (3.25, -.95, .05), (3.05, -1.3, .03)], .022, 'kabel')
    for i in range(3):   # aufgewickelter Rest
        r = .13 + .02 * i; seil(b, [(2.25 + r * math.cos(t), -.42 + r * 1.2 * math.sin(t), .16 + .02 * i) for t in np.linspace(0, 2 * math.pi, 7)], .02, 'kabel')

    # ---------- Dach
    b = K.teil('dach_tank', 'dach', gewicht=4, nur='flach')
    for x, z, h in ((-.75, 0, .75), (.65, .1, .55)):
        for sx in (-1, 1):
            b.quader(x + sx * .40 - .13, -.1, z - .5, x + sx * .40 + .13, h, z + .5, 'ziegel_d', ohne='uo')
        b.quader(x - .62, h, z - .58, x + .62, h + .09, z + .58, 'beton_d'); tank(b, x, z, h + .09, .54, 1.15 if x < 0 else .95)
    stange(b, (-.75, .95, .55), (.65, .75, .62), .04, 'plastik')

    b = K.teil('dach_treppe', 'dach', gewicht=2.6, nur='flach')     # Treppenhaus aufs Dach, obendrauf der Tank
    b.quader(-1.3, -.1, -1.1, 1.3, 2.25, 1.1, 'putz_d', ohne='uo'); b.quader(-1.62, 2.25, -1.42, 1.62, 2.38, 1.42, 'beton_d')
    b.quader(-.95, 0, 1.10, -.10, 1.95, 1.12, 'lack', ohne='h'); chajja_z = [(-1.1, 2.02, 1.1), (.05, 2.02, 1.1), (.05, 1.97, 1.5), (-1.1, 1.97, 1.5)]
    fl(b, chajja_z, 'beton_d', (0, 1, 0), True)
    b.quader(.35, .95, 1.10, .95, 1.55, 1.115, 'jaali', ohne='h')
    tank(b, .1, -.1, 2.38, .60, 1.2)
    b.quader(-1.25, 2.38, -1.05, -1.0, 3.0, -.8, 'beton_d', ohne='u')

    rz = random.Random(5)
    b = K.teil('dach_stuetzen', 'dach', gewicht=1.8, nur='flach')     # angefangenes Geschoss: Stützen mit Eisen, Mauerreste, Ziegelstapel
    for x, z in ((-1.7, -1.4), (1.7, -1.4), (-1.7, 1.4), (1.7, 1.4)):
        h = 1.1 + rz.random() * 1.1
        b.quader(x - .14, -.1, z - .14, x + .14, h, z + .14, 'beton_d', ohne='u')
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            o = (x + sx * .09, h, z + sz * .09)
            stange(b, o, (o[0] + (rz.random() - .5) * .18, h + .5 + rz.random() * .6, o[2] + (rz.random() - .5) * .18), .026, 'rost')
    b.quader(-1.56, -.1, -1.47, .2, 1.0, -1.33, 'ziegel_d', ohne='u'); b.quader(.2, -.1, -1.47, 1.56, .55, -1.33, 'ziegel_d', ohne='u'); b.quader(.3, -.1, .1, 1.2, .45, .6, 'ziegel_d', ohne='u')

    b = K.teil('dach_leine', 'dach', gewicht=2, nur='flach')       # Wäscheleinen, Satellitenschüssel
    for x in (-2.1, 2.1):
        stange(b, (x, -.1, 0), (x, 2.0, 0), .05, 'bambus', 4)
    seil(b, haenge((-2.1, 1.95, 0), (2.1, 1.95, 0), .10, 4), .014, 'kabel')
    for x0_, x1_, y, m_ in ((-1.9, -1.1, .55, 'tuch_r'), (-1.0, -.55, 1.15, 'tuch_w'), (-.45, .45, .50, 'tuch_g'), (.55, .95, 1.2, 'tuch_b'), (1.05, 1.85, .65, 'tuch_t')):
        tuch(b, x0_, x1_, y, 1.86, 0, m_, 4, .05)
    c, d = np.array((1.2, 1.35, .9)), np.array((.25, .62, .74)); d = d / np.linalg.norm(d); e1 = np.cross(d, (0, 1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    ring = [tuple(c + .32 * (math.cos(t) * e1 + math.sin(t) * e2)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
    for i in range(8):
        fl(b, [tuple(c - d * .06), ring[i], ring[(i + 1) % 8]], 'plastik', tuple(d), True)
    stange(b, (1.2, -.1, .84), (1.2, 1.32, .84), .045, 'eisen'); stange(b, ring[6], tuple(c + d * .30), .02, 'eisen')

    # ---------- Anbauten
    b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.70, anteil=.14, geschosse='og', fern=1, familien=['modern'])
    klima(b, .15, 0, .05); seil(b, [(-.24, .12, .12), (-.33, .10, .025), (-.33, -.85, .025)], .03, 'plastik')
    b = K.teil('anbau_nase', 'anbau', platz='grenze', hoehe=2.25, anteil=.13, geschosse='eg')   # Nasenschild auf Eisenarmen
    b.quader(-.03, 0, .16, .03, .78, 1.04, 'schild_nase')
    for y in (.10, .68):
        stange(b, (0, y, 0), (0, y, .20), .035, 'eisen')
    b = K.teil('anbau_rohr', 'anbau', platz='rand', anteil=.7, dehnen=1, waende=['roh'])   # Fallrohr, nur an Häusern ohne durchlaufende Balkone
    stange(b, (0, 0, .09), (0, 3.0, .09), .10, 'plastik', 6)

    # ---------- Dorf
    WD, HD = .95, 1.80
    LD = RE(WD, HD)
    b = K.teil('eg_tuer_dorf', 'eg', art='tuer', loch=LD, sitz=.34, gewicht=2, boden=1)   # Brettertür in dickem Holzrahmen, Türsturz, Nische für die Öllampe, Lehmstufe
    b.zug([(.12, 0), (.12, .05), (0, .05), (0, -.12)], LD, 'holz')
    klappe(b, -WD / 2, -.005, 0, HD, -.12); klappe(b, .005, WD / 2, 0, HD, -.12)
    b.quader(-WD / 2 - .28, HD + .10, 0, WD / 2 + .28, HD + .24, .07, 'holz', ohne='h')
    b.quader(-.10, 1.02, -.09, .10, 1.06, -.075, 'eisen', ohne='h')
    b.quader(-.72, -.34, 0, .72, 0, .36, 'lehm', ohne='hu'); b.quader(-.50, -.34, .36, .50, -.17, .68, 'lehm', ohne='hu')

    b = K.teil('eg_tuer_blech', 'eg', art='tuer', loch=LD, sitz=.34, gewicht=1.3, boden=1)   # Blechtafel auf Holzrahmen, von einer Schräge gehalten
    b.zug([(.09, 0), (.09, .04), (0, .04), (0, -.10)], LD, 'holz'); b.scheibe(LD, -.075, 'wellblech')
    for y in (.10, .86, 1.62):
        b.quader(-WD / 2 + .02, y, -.075, WD / 2 - .02, y + .09, -.05, 'holz', ohne='h')
    stange(b, (-WD / 2 + .08, .20, -.055), (WD / 2 - .08, .86, -.055), .06, 'holz', 4); stange(b, (-WD / 2 + .08, .96, -.055), (WD / 2 - .08, 1.62, -.055), .06, 'holz', 4)
    b.quader(-WD / 2 - .22, HD + .09, 0, WD / 2 + .22, HD + .20, .06, 'beton', ohne='h')
    b.quader(-.72, -.34, 0, .72, 0, .36, 'lehm', ohne='hu'); b.quader(-.50, -.34, .36, .50, -.17, .68, 'lehm', ohne='hu')

    WK, HK = .72, .85
    LK = RE(WK, HK)
    b = K.teil('eg_fenster_dorf', 'eg', art='fenster', loch=LK, sitz=1.30, gewicht=3)   # kleines Fenster mit senkrechten Stäben, Bretterläden offen
    b.zug([(.07, 0), (.07, .04), (0, .04), (0, -.20)], LK, 'holz')
    b.scheibe(LK, -.20, 'dunkel')
    for i in range(5):
        stange(b, (-WK / 2 + WK * (i + .5) / 5, 0, -.03), (-WK / 2 + WK * (i + .5) / 5, HK, -.03), .022, 'eisen')
    klappe(b, -WK / 2 - .45, -WK / 2 - .08, 0, HK, .02); fluegel(b, WK / 2 + .05, 0, HK, .38)
    b = K.teil('eg_fenster_dorf_zu', 'eg', art='fenster', loch=LK, sitz=1.30, gewicht=2)
    b.zug([(.07, 0), (.07, .04), (0, .04), (0, -.10)], LK, 'holz')
    klappe(b, -WK / 2, -.004, 0, HK, -.08); klappe(b, .004, WK / 2, 0, HK, -.08)

    VB, VT = 3.8, 2.0
    for name, mat, dick in (('lauf_vordach', 'wellblech', .02), ('lauf_vordach_z', 'hohlziegel', .09)):   # Vordach über der Veranda, auf Bambus- oder Holzpfosten; die Pfosten reichen in den Boden
        b = K.teil(name, 'lauf', breite=VB, ebene=[1], anteil=.8, vorn=1)
        ya, yb = -.18, -.80
        fl(b, [(-.10, ya, 0), (VB + .10, ya, 0), (VB + .10, yb, VT), (-.10, yb, VT)], mat, (0, 1, .3)); fl(b, [(-.10, ya - dick, 0), (VB + .10, ya - dick, 0), (VB + .10, yb - dick, VT), (-.10, yb - dick, VT)], 'bambus' if dick > .05 else mat, (0, -1, -.3))
        fl(b, [(-.10, yb - dick, VT), (VB + .10, yb - dick, VT), (VB + .10, yb, VT), (-.10, yb, VT)], mat, (0, 0, 1))
        for x, s in ((-.10, -1), (VB + .10, 1)):
            fl(b, [(x, ya, 0), (x, yb, VT), (x, yb - dick, VT), (x, ya - dick, 0)], mat, (s, 0, 0))
        yp = yb + (ya - yb) * .14 / VT * 1.0 - dick
        stange(b, (-.05, yp - .05, VT - .16), (VB + .05, yp - .05, VT - .16), .09, 'bambus', 5)
        for x in (VB / 6, VB / 2, VB * 5 / 6):
            stange(b, (x, -3.7, VT - .16), (x, yp - .05, VT - .16), .10, 'bambus', 5)
        for i in range(5):
            x = .1 + (VB - .2) * i / 4
            stange(b, (x, ya - dick - .04, 0), (x, yb - dick - .04, VT - .02), .06, 'bambus', 4)

    b = K.teil('sockel_dorf', 'sockel', breite=2.4, boden=1)   # gestampfte Lehmbank vor dem Haus
    b.profil([(.34, 0), (.32, .30), (.02, .34), (0, .34)], 0, 2.4, 'lehm')
    rz = random.Random(3)
    b = K.teil('anbau_fladen', 'anbau', platz='grenze', hoehe=.75, anteil=.12, geschosse='eg')   # Dungfladen trocknen an der Wand
    for i in range(5):
        for j in range(3):
            x, y, r = (i - 2) * .27 + (rz.random() - .5) * .05, .15 + j * .27 + (rz.random() - .5) * .05, .10 + rz.random() * .025
            P = [(x + r * (.92 + .16 * rz.random()) * math.cos(t), y + r * (.92 + .16 * rz.random()) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]; P.append(P[0])
            fl(b, [(px, py, .028) for px, py in P[:-1]], 'dung', (0, 0, 1))
            for (ax, ay), (bx, by) in zip(P, P[1:]):
                fl(b, [(ax, ay, 0), (bx, by, 0), (bx, by, .028), (ax, ay, .028)], 'dung', ((ax + bx) / 2 - x, (ay + by) / 2 - y, 0))

    sockelfluegel(K, [(.035, 0), (.035, .46), (0, .50)], 'beton', {'eg_tuer': .64, 'eg_tuer_gitter': .78, 'eg_tuer_holz': .62, **{n: 1.23 for n in ('eg_zu', 'eg_kirana', 'eg_kram', 'eg_tee', 'eg_stoff', 'eg_handy')}})
    if not PROBE:
        kachel(K, 'putz', 'plastered_wall', 1.0, hell=.84, relief=.5)
        kachel(K, 'ziegel', 'Bricks101', 2.0, farbe=(.86, .90, .86))
        kachel(K, 'dach', 'Concrete036', 4.0, hell=.62, orm=True)
        kachel(K, 'lehm', 'clay_plaster', 2.0, hell=.80)
        kachel(K, 'hohlziegel', 'clay_roof_tiles', 4.0, orm=True, farbe=(1.25, 1.15, 1.1))
        kachel(K, 'blech', 'worn_corrugated_iron', 2.2, orm=True, farbe=(1.0, .93, .86))

    BUNT = ['#e59aa6', '#e8b0b4', '#6fc0bd', '#8fd0c8', '#f0cf62', '#f2dc8c', '#f3efe4', '#ece6d6', '#9cc6e0', '#7fb0d8', '#b9d8a0', '#a6c98c', '#f0b487', '#e89a70', '#c9b2dc', '#e6d3b0', '#d9cfc0', '#f3ead0']
    regeln = {
        'feld': [2.7, 3.4], 'geschoss': 2.95, 'erdgeschoss': 3.75, 'rand': .28,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .22, 'feucht': .6, 'algen': .15, 'flecken': .75, 'laufspuren': 1, 'gewicht': 3.2, 'familien': ['holz', 'modern', 'klein']},
        'waende': [{'name': 'roh', 'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .45, 'algen': .1, 'flecken': .5, 'laufspuren': .8, 'gewicht': 1, 'farben': ['#ffffff', '#f2ece6', '#e8e0d8', '#fff8f2'], 'familien': ['roh']}],
        'brandwand': {'art': 'roh', 'farbe': '#f1e6da'},
        'farben': {'wand': BUNT, 'akzent': ['#6b4426', '#2f5d46', '#2e6f8e', '#7a2f28', '#3f6fa8', '#8a5a34', '#e8e2d2', '#4a3a30', '#3a8a86']},
        'dach': FLACH(['#c9c0b0', '#b8b0a2', '#d6cbb8', '#c2a898'], 2.6),
        'haus': {'breite': [4.6, 10], 'traufsprung': 3.4},
        'balkon': .30, 'balkonGeschosse': [1, 2, 3, 4, 5], 'edel': 0, 'band': .55, 'baender': 'alle', 'dg': 0, 'krone': .34, 'symmetrie': .15,
        'tueren': {'abstand': 13, 'mitte': .25, 'wand': 2.6}, 'hof': {'fenster': .6},
    }
    OG = [T(n, ab=3) for n in ('og_fenster', 'og_fenster_auf', 'og_kuehler', 'og_kasten', 'og_band')] + [T(n, bis=2) for n in ('og_klein', 'og_klein_auf')] \
        + [T(n) for n in ('og_balkon', 'og_balkon_b', 'og_tuer', 'og_roh_a', 'og_roh_leer', 'og_roh_loch', 'lauf_eisen')] + [T('lauf_eisen_b', familien=['holz', 'klein']), T('lauf_jaali', familien=['modern', 'klein']), T('lauf_kabel')]
    REST = [T(n) for n in ('sims', 'band', 'sockel', 'krone_eisen', 'dach_tank', 'dach_treppe', 'dach_stuetzen', 'dach_leine', 'anbau_klima', 'anbau_nase', 'anbau_rohr')]
    FE = lambda n, sitz, gewicht: T(n, rolle='eg', art='fenster', sitz=sitz, gewicht=gewicht, familie=None)
    EGF = [T('eg_tuer'), T('eg_tuer_gitter'), T('eg_tuer_holz'), T('eg_tor'), FE('og_fenster', 1.15, 1.2), FE('og_kasten', 1.15, .9), FE('og_klein', 1.15, 1.2), FE('og_klein_auf', 1.15, .7)]
    alle_laeden = [T('eg_zu'), T('eg_kirana', vorn=1), T('eg_kram', vorn=1), T('eg_tee', vorn=1), T('eg_stoff', vorn=1), T('eg_handy', vorn=1)]
    dorf = {
        'feld': [2.5, 3.6], 'geschoss': 2.6, 'erdgeschoss': 3.6, 'rand': .5,
        'wand': {'name': 'lehm', 'kachel': 'lehm', 'mauer': 'ziegel', 'abplatzen': .28, 'feucht': .6, 'algen': .2, 'flecken': .75, 'laufspuren': .5, 'gewicht': 2},
        'waende': [{'name': 'roh', 'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .6, 'algen': .25, 'flecken': .6, 'gewicht': 1.6, 'farben': ['#ffffff', '#f0e9e2', '#e4dad0']},
                   {'name': 'kalk', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .4, 'feucht': .8, 'algen': .3, 'flecken': .8, 'gewicht': 1.6, 'farben': ['#f0ebdc', '#e9e2cf', '#8fc0d8', '#a9d0cf', '#e8d28a', '#e2a896', '#b8d0a4']}],
        'farben': {'wand': ['#b89c7c', '#ab9072', '#c2a888', '#c9b394', '#a68b6e'], 'akzent': ['#5a4028', '#6b4a2e', '#3a7a8a', '#3a6a4a', '#7a5a3a', '#4a78a8']},
        'dach': {'formen': [['sattel', 3], ['walm', 1]], 'form': 'sattel', 'neigung': 27, 'ueberstand': .55, 'ortgang': .35, 'kachel': 'hohlziegel', 'farben': ['#ffffff', '#e8dcd0', '#ffeade', '#d6ccc2'], 'kamine': 0},
        'haus': {'breite': [5, 10], 'traufsprung': .6}, 'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .3,
        'tueren': {'abstand': 8, 'mitte': .6, 'wand': 2.4}, 'hof': {'fenster': .4},
    }
    DT = [T('eg_tuer_dorf'), T('eg_tuer_blech'), T('eg_tuer_holz', gewicht=1.2), FE('og_klein', 1.2, 1.2), T('eg_kram', vorn=1, gewicht=.45), T('eg_fenster_dorf'), T('eg_fenster_dorf_zu'), T('eg_fenster_dorf', rolle='og', art=None, familie='dorf', sitz=.80), T('eg_fenster_dorf_zu', rolle='og', art=None, familie='dorf', sitz=.80), T('sockel_dorf'), T('anbau_fladen')]
    blech = json.loads(json.dumps(dorf)); blech['dach'].update(kachel='blech', neigung=22, farben=['#ffffff', '#c8b8ac', '#b98a74', '#e6e8ea', '#9fb0b8'])
    schluss(K, 'suedasien', {
        'suedasien': (OG + alle_laeden + EGF + REST, regeln, ['putz', 'ziegel', 'dach']),
        'suedasien_la': (OG + [T('eg_zu', gewicht=1.6), T('eg_kram', vorn=1), T('eg_stoff', vorn=1), T('eg_handy', vorn=1)] + EGF + REST, regeln, ['putz', 'ziegel', 'dach']),
        'suedasien_dorf': (DT + [T('lauf_vordach_z', anteil=.55)], dorf, ['lehm', 'ziegel', 'putz', 'hohlziegel']),
        'suedasien_dorf_blech': (DT + [T('lauf_vordach', anteil=.6)], blech, ['lehm', 'ziegel', 'putz', 'blech']),
    })


# ====================================================================== Backlauf 2: Altstadt (Haveli)
def alt():
    K = Bausatz('suedasien_haveli', a[0], a[1])
    grund_(K)
    SAND = 'sandstone_blocks_08'   # glatte Quader mit feinen Fugen; das bruchraue old_sandstone_02 sieht an der Wand nach Burg aus
    K.foto('stein', SAND, 2.6, tint='wand', hell=.80, schmutz=.65, var=.10, streifen=.35, relief=.4, kante=.006, dreck=DRECK, dichte=.72)
    K.foto('stein_d', SAND, 2.6, tint='wand', hell=.80, schmutz=.65, var=.10, streifen=.35, relief=.4, kante=.008, dreck=DRECK, dichte=.40)
    K.foto('platte', SAND, 2.6, tint='wand', hell=.74, schmutz=.7, var=.12, streifen=.5, relief=.5, kante=.008, dreck=DRECK, dichte=.5)
    schnitzwerk(K, 'schnitz'); jali(K, 'jali'); nagelholz(K, 'nagel'); zierfries(K, 'zier')
    K.farbton('linie', (.80, .75, .67), rau=.85, schmutz=.45, var=.12, dichte=.7)
    K.farbton('eisen_a', (.62, .62, .62), rau=.5, tint='akzent', schmutz=.5, var=.12, dichte=.6)
    K.farbton('plane', (.58, .50, .36), rau=.8, schmutz=.6, var=.2, dichte=.5)
    K.farbton('plane_r', (.42, .07, .05), rau=.8, schmutz=.5, var=.2, dichte=.5)
    GELB, WEISS, ROT, BLAU, GRUEN, SCHWARZ = (.80, .52, .03), (.80, .78, .72), (.50, .025, .02), (.02, .07, .34), (.01, .18, .08), (.02, .02, .02)
    KS = (-1.20, 2.10, 1.20, 2.58)
    schild(K, 'schild_masala', [('मसाला', -1.10, 2.15, 1.25, .37, GELB, SCHWARZ), ('SPICES', .20, 2.21, .92, .26, WEISS, None)], (.34, .03, .02), KS, GELB)
    schild(K, 'schild_kunst', [('HANDICRAFTS', -.92, 2.15, 1.95, .37, BLAU, None)], (.78, .66, .40), KS, ROT)
    schild(K, 'schild_messing', [('BRASSWARE', -1.0, 2.15, 1.95, .37, GELB, SCHWARZ)], (.05, .10, .06), KS, GELB)
    K.farbton('messing', (.60, .37, .09), rau=.32, schmutz=.45, var=.2, dichte=.55)

    # ---------- Haveli: Fenster in einer Steinplatte mit Zackenbogen, alle gleich groß (die weiße Linie von Jaipur passt darum auf jedes)
    PX, PY, PZ = .62, 1.86, .055

    def rahmenplatte(b, L, x=PX, y=PY, z=PZ, tief=.20):
        bogenplatte(b, L, -x, x, y, z, 'stein', tief)
        for s in (-1, 1):   # Lisenen mit Fuß und Kopf
            b.quader(s * x - .055, 0, z, s * x + .055, y, z + .035, 'stein', ohne='hou')
        b.quader(-x - .10, y, 0, x + .10, y + .09, z + .07, 'stein', ohne='h')

    def sohle(b, x=PX, z=.17):
        b.profil([(0, -.13), (.06, -.13), (z - .03, -.05), (z, -.05), (z, 0), (0, 0)], -x - .10, x + .10, 'stein', enden=True)
        for s in (-.42, .42):
            kragstein(b, s, -.10, .14, .22, 'stein', .04)

    WH = .82
    LH = zacken(WH, 1.02, .46)
    b = K.teil('og_bogen', 'og', loch=LH, sitz=.62, gewicht=4, familie='bogen')      # Holzläden halb offen
    rahmenplatte(b, LH); sohle(b)
    b.scheibe(LH, -.20, 'dunkel')
    klappe(b, -WH / 2, -.005, 0, 1.12, -.16); b.quader(WH / 2 - .035, 0, -.16, WH / 2, 1.10, .22, 'latten', ohne='u')
    wq(b, -WH / 2, 1.12, WH / 2, 1.50, -.15, 'lack')
    b = K.teil('og_jali', 'og', loch=LH, sitz=.62, gewicht=2, familie='bogen')       # durchbrochene Steinplatte im Bogen
    rahmenplatte(b, LH); sohle(b)
    b.scheibe(LH, -.09, 'jali')
    b.quader(-WH / 2, 0, -.09, WH / 2, .34, -.05, 'schnitz', ohne='hlru')
    b = K.teil('og_nische', 'og', sitz=.62, gewicht=1.0, familie='bogen')            # blindes Bogenfeld mit Steinrosetten
    LN = zacken(WH, 1.02, .46, m=2)
    bogenplatte(b, LN, -PX, PX, PY, PZ, 'stein', -.005); b.scheibe(LN, .006, 'schnitz')
    b.quader(-PX - .10, PY, 0, PX + .10, PY + .09, PZ + .07, 'stein', ohne='h'); b.quader(-PX - .10, -.09, 0, PX + .10, 0, .12, 'stein', ohne='h')

    WY = .74   # niedrige Fassung für zweigeschossige Häuser und fürs Erdgeschoss
    LY = zacken(WY, .62, .40)
    for name, gewicht in (('og_klein', 3), ('og_klein_jali', 2)):
        b = K.teil(name, 'og', loch=LY, sitz=.72, gewicht=gewicht, familie='klein')
        rahmenplatte(b, LY, .56, 1.20); sohle(b, .56, .15)
        if gewicht == 3:
            b.scheibe(LY, -.20, 'dunkel'); klappe(b, -WY / 2, -.005, 0, .72, -.16); b.quader(WY / 2 - .035, 0, -.16, WY / 2, .70, .20, 'latten', ohne='u'); wq(b, -WY / 2, .72, WY / 2, 1.04, -.15, 'lack')
        else:
            b.scheibe(LY, -.09, 'jali')

    WZ, HZ = .95, 1.55
    LZ = RE(WZ, HZ)
    b = K.teil('og_holz', 'og', loch=LZ, sitz=.72, gewicht=4, familie='holz')        # Varanasi, Delhi: hohes Fenster mit vier Holzflügeln und Eisenstäben
    fasche(b, LZ, 'stein', .11, .16); b.quader(-.68, -.10, 0, .68, 0, .12, 'stein', ohne='h')
    b.quader(-.70, HZ + .12, 0, .70, HZ + .24, .10, 'stein', ohne='h'); chajja(b, -.80, .80, HZ + .26, .40, 'platte', .05, .10)
    b.scheibe(LZ, -.148, 'dunkel')
    staebe(b, -WZ / 2, WZ / 2, 0, HZ, -.05, 9)
    klappe(b, -WZ / 2, -.005, 0, HZ * .5, -.13); klappe(b, .005, WZ / 2, 0, HZ * .5, -.13)
    klappe(b, -WZ / 2, -.005, HZ * .5 + .01, HZ, -.13); fluegel(b, WZ / 2 + .02, HZ * .5, HZ, .42)
    b = K.teil('og_holz_auf', 'og', loch=LZ, sitz=.72, gewicht=2, familie='holz')
    fasche(b, LZ, 'stein', .11, .16); b.quader(-.68, -.10, 0, .68, 0, .12, 'stein', ohne='h')
    b.quader(-.70, HZ + .12, 0, .70, HZ + .24, .10, 'stein', ohne='h'); chajja(b, -.80, .80, HZ + .26, .40, 'platte', .05, .10)
    b.fenster(LZ, .15, 'lack', 'glas', nx=2, ny=3)
    klappe(b, -WZ / 2 - .50, -WZ / 2 - .02, 0, HZ, .03); klappe(b, WZ / 2 + .02, WZ / 2 + .50, 0, HZ, .03)
    tuch(b, -.25, .25, -.42, .0, .125, 'tuch_g', 3, .02)

    LTB = zacken(1.0, 1.62, .46)
    b = K.teil('og_tuer', 'og', loch=LTB, sitz=.05, gewicht=.001, familie='tuer')    # Bogentür hinter den Steinbalkonen
    bogenplatte(b, LTB, -.68, .68, 2.36, .04, 'stein', .20)
    b.quader(-.76, 2.36, 0, .76, 2.46, .11, 'stein', ohne='h')
    klappe(b, -.5, -.005, 0, 1.72, -.17); klappe(b, .005, .5, 0, 1.72, -.17); b.scheibe([(x, max(y, 1.72)) for x, y in LTB], -.16, 'glas')

    # Jharokha: Steinerker auf Kragsteinen, Säulen, Zackenbögen, gewölbtes Dach mit heruntergezogener Traufe
    JX, JZ, J0, J1, J2 = .92, .78, .0, .62, 1.95
    LJ = RE(.95, 1.80, .10)
    b = K.teil('og_jharokha', 'og', loch=LJ, sitz=.12, gewicht=1, balkon=1)
    b.scheibe(LJ, -.18, 'dunkel'); b.zug([(0, 0), (0, -.18)], LJ, 'stein')
    klappe(b, -.475, -.02, .10, 1.90, -.17)
    for x in (-.74, 0, .74):
        kragstein(b, x, -.10, JZ - .06, .74, 'stein', .06)
    b.quader(-JX - .06, -.10, 0, JX + .06, .0, JZ + .06, 'stein', ohne='h')
    b.quader(-JX, J0, 0, JX, J1, JZ, 'schnitz', ohne='huo'); b.quader(-JX - .04, J1, 0, JX + .04, J1 + .08, JZ + .04, 'stein', ohne='h')
    dq(b, -JX + .06, JX - .06, J0 + .2, 0, JZ - .06, 'stein')
    xs = (-JX + .07, -JX / 3, JX / 3, JX - .07); zs = JZ - .07
    for x in xs:
        saeule(b, x, zs, J1 + .08, J2 - .36, .042, 'stein')
    for x in (xs[0], xs[3]):
        b.quader(x - .05, J1 + .08, 0, x + .05, J2, .05, 'stein', ohne='hou')
    for xa, xb in zip(xs, xs[1:]):
        c = (xa + xb) / 2; zackenfeld(b, lambda u, y, d, c=c: (c + u, y, zs + .03 - d), xb - xa, J2 - .38, J2 + .06, .24, 'stein', (0, 0, 1))
    for x, s in ((xs[0], -1), (xs[3], 1)):
        zackenfeld(b, lambda u, y, d, x=x, s=s: (x + s * .03 - s * d, y, zs / 2 + u), zs, J2 - .38, J2 + .06, .26, 'stein', (s, 0, 0))
    # Dach: Traufe hängt an den Enden (Bangladach)
    N, M = 8, 3; dw, dt = JX + .20, JZ + .22
    ob = lambda u, t: (dw * u, J2 + .08 + .36 * (1 - .55 * u * u) * math.cos(t * math.pi / 2) ** .7 - .15 * u * u * (1 - .4 * math.cos(t * math.pi / 2)) + .05, dt * math.sin(t * math.pi / 2))
    U = np.linspace(-1, 1, N + 1); V = np.linspace(0, 1, M + 1)
    for i in range(N):
        for j in range(M):
            fl(b, [ob(U[i], V[j]), ob(U[i + 1], V[j]), ob(U[i + 1], V[j + 1]), ob(U[i], V[j + 1])], 'stein', (0, 1, .6))
        p, q = ob(U[i], 1), ob(U[i + 1], 1)
        fl(b, [p, q, (q[0], q[1] - .05, q[2]), (p[0], p[1] - .05, p[2])], 'stein', (0, 0, 1)); fl(b, [(p[0], p[1] - .05, p[2]), (q[0], q[1] - .05, q[2]), (q[0], J2 + .03, 0), (p[0], J2 + .03, 0)], 'stein_d', (0, -1, 0))
    for s in (-1, 1):
        fl(b, [ob(s, v) for v in V] + [(s * dw, ob(s, 1)[1] - .05, dt), (s * dw, ob(s, 1)[1] - .05, 0)], 'stein', (s, 0, 0))
    for x in (-.42, 0, .42):
        y = ob(x / dw, .12)[1]; b.dreh([(.05, 0), (.065, .06), (.025, .11), (.04, .14), (0, .21)], x, .12, 5, 'stein', y0=y - .02)

    # Steinbalkon über die ganze Hausbreite: Platte auf Kragsteinen, Eisengeländer zwischen Steinpfosten
    GB = 3.6
    for name, ebenen in (('lauf_galerie', [2]), ('lauf_galerie_b', [1, 3])):
        b = K.teil(name, 'lauf', breite=GB, ebene=ebenen, anteil=.45, vorn=1, reihe='tuer', familien=['holz'])
        b.quader(0, -.11, 0, GB, 0, .90, 'platte', ohne='h')
        for i in range(5):
            kragstein(b, .18 + (GB - .36) * i / 4, -.11, .74, .52, 'stein', .055)
        for i in range(3):
            x = .07 + (GB - .14) * i / 2; b.quader(x - .06, 0, .76, x + .06, 1.02, .88, 'stein', ohne='u')
        for xa, xb in ((.13, GB / 2 - .06), (GB / 2 + .06, GB - .13)):
            n = 9
            for i in range(n):
                x = xa + (xb - xa) * (i + .5) / n; stange(b, (x, .05, .82), (x, .88, .82), .02, 'eisen_a')
                if i < n - 1:
                    x2 = x + (xb - xa) / n; stange(b, (x, .62, .82), ((x + x2) / 2, .78, .82), .016, 'eisen_a'); stange(b, ((x + x2) / 2, .78, .82), (x2, .62, .82), .016, 'eisen_a')
            for y in (.05, .60, .88):
                stange(b, (xa, y, .82), (xb, y, .82), .03, 'eisen_a')
        for x in (.07, GB - .07):
            for z in np.linspace(.12, .66, 5):
                stange(b, (x, .0, z), (x, .88, z), .02, 'eisen_a')
            stange(b, (x, .88, 0), (x, .88, .8), .03, 'eisen_a')
        if name == 'lauf_galerie':
            tuch(b, 2.35, 3.05, .12, .91, .855, 'tuch_r', 4)

    # Chajja: schräge Steinplatten auf Kragsteinen über dem Erdgeschoss
    CB = 2.4
    b = K.teil('lauf_chajja', 'lauf', breite=CB, ebene=[1], anteil=.75, familien=['bogen'])
    b.profil([(0, -.20), (.58, -.36), (.58, -.31), (0, -.12)], 0, CB, 'platte', enden=True)
    for i in range(3):
        kragstein(b, CB * (i + .5) / 3, -.24, .36, .36, 'stein', .045)
    b.profil([(0, -.12), (.07, -.12), (.07, .0), (0, .04)], 0, CB, 'stein')

    b = K.teil('sims', 'sims', breite=2.0)           # Traufgesims auf Kragsteinen, darüber die Brüstung mit Zinnen in Blattform
    b.profil([(0, -.30), (.06, -.30), (.06, -.22), (.34, -.20), (.34, -.13), (0, .0)], 0, 2.0, 'platte')
    for i in range(3):
        b.quader(.24 + i * .667, -.38, 0, .34 + i * .667, -.21, .22, 'stein', ohne='ho')
    b.quader(0, ATT - .04, -.27, 2.0, ATT + .03, .05, 'stein', ohne='lru')
    for i in range(5):
        c = .2 + i * .4; P = [(-.15, 0), (.15, 0), (.17, .15), (.12, .27), (.05, .33), (0, .42), (-.05, .33), (-.12, .27), (-.17, .15)]
        fl(b, [(c + x, ATT + .03 + y, .0) for x, y in P], 'stein', (0, 0, 1)); fl(b, [(c + x, ATT + .03 + y, -.10) for x, y in P], 'stein_d', (0, 0, -1))
        for (ax, ay), (bx, by) in zip(P[1:], P[2:] + P[:1]):
            fl(b, [(c + ax, ATT + .03 + ay, 0), (c + bx, ATT + .03 + by, 0), (c + bx, ATT + .03 + by, -.10), (c + ax, ATT + .03 + ay, -.10)], 'stein_d', (ax + bx, ay + by - .3, 0))
    b = K.teil('sims_schlicht', 'sims', breite=2.4)
    b.profil([(0, -.26), (.05, -.26), (.09, -.18), (.09, -.13), (.32, -.11), (.32, -.05), (0, .02)], 0, 2.4, 'platte')
    b.quader(0, ATT, -.27, 2.4, ATT + .08, .05, 'stein', ohne='lru')
    b = K.teil('band', 'band', breite=1.92)          # behauener Fries zwischen zwei Leisten
    b.quader(0, -.12, 0, 1.92, .12, .035, 'schnitz', ohne='hlr')
    for y in (-.17, .12):
        b.quader(0, y, 0, 1.92, y + .05, .065, 'stein', ohne='hlr')
    b = K.teil('band_rosa', 'band', breite=2.4)      # Jaipur: gemalter Fries
    b.quader(0, -.16, 0, 2.4, .16, .02, 'zier', ohne='hlr')
    b = K.teil('sockel', 'sockel', breite=2.4, boden=1)
    b.profil([(.07, 0), (.07, .42), (.03, .48), (0, .48)], 0, 2.4, 'platte')
    b = K.teil('anbau_linie', 'anbau', platz='fenster', hoehe=0., anteil=1, geschosse='alle', fern=1)   # Jaipur: weiße Pinsellinie rings um die Fensterplatte
    for d, w_ in ((.17, .028), (.24, .012)):
        x, y0_, y1_ = PX + d, -.30 - d * .3, PY + d
        for q in ((-x, y0_, -x + w_, y1_), (x - w_, y0_, x, y1_), (-x, y1_, x, y1_ + w_), (-x, y0_ - w_, x, y0_)):
            wq(b, *q, .008, 'linie')

    # ---------- Haveli, Erdgeschoss
    WP = 1.65
    LP = zacken(WP, 1.55, .66, lappen=7)
    b = K.teil('eg_portal', 'eg', art='tuer', loch=LP, sitz=.36, gewicht=1.4, boden=1, breit=1)   # Portal: großer Zackenbogen, Nageltor mit Schlupftür, Stufen
    bogenplatte(b, LP, -1.12, 1.12, 2.46, .06, 'stein', .32)
    for s in (-1, 1):
        b.quader(s * 1.12 - .09, 0, .06, s * 1.12 + .09, 2.46, .13, 'schnitz', ohne='hou'); b.quader(s * 1.0 - .24, 0, .06, s * 1.0 + .24, .30, .17, 'stein', ohne='hu')
    b.quader(-1.28, 2.46, 0, 1.28, 2.62, .16, 'schnitz', ohne='h')
    b.scheibe(LP, -.30, 'nagel')
    for x in (-.035, WP / 2 - .09, -WP / 2 + .02):
        b.quader(x, 0, -.30, x + .07, 1.62, -.26, 'nagel', ohne='hou')
    b.quader(-WP / 2, 1.56, -.30, WP / 2, 1.66, -.255, 'nagel', ohne='hlr')
    b.quader(.12, .08, -.29, .68, 1.35, -.262, 'latten', ohne='h')
    for x in (-.22, .08):
        b.dreh([(0, 0), (.05, 0), (.06, .035), (.03, .07), (0, .08)], x, -.27, 6, 'eisen', y0=1.12)
    stufen(b, 1.26, .34, 1.30, .66, .18, 'platte')

    LU = zacken(1.0, 1.42, .46)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LU, sitz=.36, gewicht=2, boden=1)
    bogenplatte(b, LU, -.70, .70, 2.10, .05, 'stein', .22)
    for s in (-1, 1):
        b.quader(s * .70 - .06, 0, .05, s * .70 + .06, 2.10, .09, 'stein', ohne='hou')
    b.quader(-.82, 2.10, 0, .82, 2.22, .13, 'stein', ohne='h')
    klappe(b, -.5, -.005, 0, 1.50, -.20); klappe(b, .005, .5, 0, 1.50, -.20); b.scheibe([(x, max(y, 1.50)) for x, y in LU], -.19, 'latten')
    stufen(b, .78, .32, .92, .62, .18, 'platte')

    WV, HV = .95, 1.84
    LV = RE(WV, HV)
    b = K.teil('eg_tuer_sturz', 'eg', art='tuer', loch=LV, sitz=.18, gewicht=1.6, boden=1)   # gerade Tür in geschnitztem Rahmen
    b.zug([(.05, 0), (.05, .03), (0, .03), (0, -.18)], LV, 'stein')
    for s_ in (-1, 1):
        x_ = s_ * (WV / 2 + .13); b.quader(x_ - .08, 0, 0, x_ + .08, HV + .05, .07, 'schnitz', ohne='hou')
    b.quader(-WV / 2 - .21, HV + .05, 0, WV / 2 + .21, HV + .21, .08, 'schnitz', ohne='h'); b.quader(-WV / 2 - .27, HV + .21, 0, WV / 2 + .27, HV + .27, .16, 'stein', ohne='h')
    fuge(b, 0, 0, HV, -.18); b.quader(-WV / 2, 0, -.18, -.004, HV, -.14, 'nagel', ohne='h'); b.quader(.004, 0, -.18, WV / 2, HV, -.14, 'nagel', ohne='h')
    b.quader(-.09, 1.0, -.14, .09, 1.04, -.11, 'eisen', ohne='h'); b.quader(-.74, -.18, 0, .74, 0, .38, 'platte', ohne='hu')

    WS, HS = 2.1, 1.98
    LS = RE(WS, HS)

    def basar(name, gewicht, schildmat, rueck, plane):
        """Basarladen: Boden kniehoch über der Gasse, der Händler sitzt darauf; Stoffdach auf Stangen"""
        b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.50, gewicht=gewicht, boden=1, breit=1, vorn=1)
        b.zug([(.10, 0), (.10, .04), (0, .04), (0, -.10)], LS, 'stein')
        b.zug([(0, -.10), (0, -.95)], LS, 'innen'); b.scheibe(LS, -.95, rueck)
        b.quader(-1.22, -.50, 0, 1.22, -.07, .46, 'platte', ohne='huo'); b.quader(-1.24, -.07, 0, 1.24, 0, .50, 'stein', ohne='h'); b.quader(-.35, -.50, .46, .35, -.26, .76, 'platte', ohne='hu')
        b.quader(KS[0], KS[1], .03, KS[2], KS[3], .10, schildmat, ohne='h')
        if plane:
            for i in range(4):
                xa, xb = -1.20 + .6 * i, -.60 + .6 * i; ta, tb = .07 * (i % 2), .07 * ((i + 1) % 2)
                fl(b, [(xa, 2.06 - ta, .10), (xb, 2.06 - tb, .10), (xb, 1.66 - tb, 1.12), (xa, 1.66 - ta, 1.12)], plane, (0, 1, .4), True)
                fl(b, [(xa, 1.48 - ta, 1.13), (xb, 1.48 - tb, 1.13), (xb, 1.66 - tb, 1.12), (xa, 1.66 - ta, 1.12)], plane, (0, 0, 1), True)
            for x in (-1.18, 1.18):
                stange(b, (x, 1.62, 1.11), (x, 1.98, .10), .025, 'eisen')
        return b

    b = basar('eg_masala', 1.4, 'schild_masala', 'ware', 'plane')
    for i, (x, m_) in enumerate(((-.85, 'korn'), (-.48, 'gewuerz_r'), (-.11, 'korn'), (.26, 'gewuerz_g'), (.63, 'gewuerz_r'))):
        if m_ not in K.mats:
            K.farbton(m_, (.42, .05, .02) if m_[-1] == 'r' else (.55, .34, .03), rau=.95, schmutz=.1, var=.25, dichte=.5)
        sack(b, x, .22, .165, .24, korn=m_)
        b.dreh([(.155, .235), (.10, .32), (.04, .385), (0, .40)], x, .22, 12, m_)
    wq(b, .62, .75, 1.0, HS - .05, -.06, 'tueten', True)
    b = basar('eg_kunst', 1.4, 'schild_kunst', 'stoffe', None)
    stange(b, (-1.16, 1.94, .20), (1.16, 1.94, .20), .02, 'eisen')
    tuch(b, -1.14, -.70, .22, 1.94, .18, 'tuch_r', 4, .06); tuch(b, -.66, -.40, .60, 1.94, .18, 'tuch_g', 3, .05); tuch(b, .74, 1.14, .15, 1.94, .18, 'tuch_t', 4, .06)
    wq(b, -.98, 0, -.2, .42, -.30, 'stoffe'); wq(b, .25, 0, 1.0, .55, -.40, 'stoffe'); wq(b, -.15, .0, .2, .30, -.25, 'stoffe')
    b = basar('eg_messing', 1.3, 'schild_messing', 'innen', None)                  # Messingwaren: Krüge auf Podest und Brettern, Teller an der Rückwand
    for y, z in ((.62, -.72), (1.20, -.72)):
        b.quader(-1.0, y, z - .20, 1.0, y + .035, z + .16, 'holz', ohne='h')
    krug = lambda x, y, z, g, n=7: b.dreh([(.05 * g, 0), (.10 * g, .035 * g), (.12 * g, .09 * g), (.10 * g, .16 * g), (.045 * g, .21 * g), (.075 * g, .27 * g)] if n > 7 else [(.05 * g, 0), (.115 * g, .07 * g), (.10 * g, .16 * g), (.045 * g, .21 * g), (.075 * g, .27 * g)], x, z, n, 'messing', y0=y)
    for i, x in enumerate((-.92, -.62, -.30, .34, .66, .95)):
        krug(x, 0, .16 + .05 * (i % 2), (1.35, 1.0, 1.6, 1.15, 1.5, 1.0)[i], 12)
    for y in (.655, 1.235):
        for i in range(5):
            krug(-.80 + .40 * i, y, -.70, 1.0 + .25 * ((i * 3 + int(y)) % 3) / 2)
    for i in range(4):
        x = -.72 + .48 * i; fl(b, [(x + .17 * math.cos(t), 1.72 + .17 * math.sin(t), -.90) for t in np.linspace(0, 2 * math.pi, 11)[:-1]], 'messing', (0, 0, 1))
    b = K.teil('eg_basar_zu', 'eg', art='laden', loch=LS, sitz=.50, gewicht=1.0, boden=1, breit=1)   # geschlossen: Bretterläden
    b.zug([(.10, 0), (.10, .04), (0, .04), (0, -.12)], LS, 'stein'); b.quader(-1.22, -.50, 0, 1.22, -.07, .30, 'platte', ohne='huo'); b.quader(-1.24, -.07, 0, 1.24, 0, .34, 'stein', ohne='h')
    for i in range(4):
        klappe(b, -WS / 2 + WS * i / 4 + .005, -WS / 2 + WS * (i + 1) / 4 - .005, 0, HS, -.09)
    b.quader(-1.15, HS + .13, 0, 1.15, HS + .24, .13, 'stein', ohne='h')

    # ---------- Haveli, Dach: Chhatri (Kuppelpavillon), Tank
    b = K.teil('dach_chhatri', 'dach', gewicht=1.4, nur='flach')
    b.quader(-1.05, -.1, -1.05, 1.05, .30, 1.05, 'stein_d', ohne='u')
    for sx in (-1, 1):
        for sz in (-1, 1):
            saeule(b, sx * .82, sz * .82, .30, 1.50, .075, 'stein_d')
    for nx, nz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        zackenfeld(b, lambda u, y, d, nx=nx, nz=nz: (nx * (.86 - d) + (u if nx == 0 else 0), y, nz * (.86 - d) + (u if nz == 0 else 0)), 1.74, 1.46, 2.10, .46, 'stein_d', (nx, 0, nz))
        e = [(-1.0, 1), (1.0, 1)]
        ecke = lambda u, r, y, nx=nx, nz=nz: (nx * r + (u * r if nx == 0 else 0), y, nz * r + (u * r if nz == 0 else 0))
        fl(b, [ecke(-1, .86, 2.16), ecke(1, .86, 2.16), ecke(1, 1.28, 1.98), ecke(-1, 1.28, 1.98)], 'stein_d', (nx, 1, nz)); fl(b, [ecke(-1, .86, 2.09), ecke(1, .86, 2.09), ecke(1, 1.28, 1.94), ecke(-1, 1.28, 1.94)], 'stein_d', (0, -1, 0))
        fl(b, [ecke(-1, 1.28, 1.98), ecke(1, 1.28, 1.98), ecke(1, 1.28, 1.94), ecke(-1, 1.28, 1.94)], 'stein_d', (nx, 0, nz))
    b.quader(-.88, 2.14, -.88, .88, 2.26, .88, 'stein_d', ohne='u')
    b.dreh([(.84, 2.26), (.88, 2.40), (.86, 2.62), (.74, 2.86), (.52, 3.05), (.26, 3.17), (.10, 3.22), (.12, 3.27), (.05, 3.33), (.07, 3.40), (0, 3.62)], 0, 0, 12, 'stein_d')
    b = K.teil('dach_tank', 'dach', gewicht=2.2, nur='flach')
    b.quader(-.62, -.1, -.58, .62, .60, .58, 'platte', ohne='u'); tank(b, 0, 0, .60, .52, 1.1)
    b = K.teil('dach_treppe', 'dach', gewicht=1.6, nur='flach')
    b.quader(-1.3, -.1, -1.1, 1.3, 2.2, 1.1, 'stein_d', ohne='uo'); b.quader(-1.55, 2.2, -1.35, 1.55, 2.32, 1.35, 'stein_d')
    b.quader(-.45, 0, 1.10, .45, 1.9, 1.12, 'latten', ohne='h')
    b.quader(-1.3, 2.32, 1.0, 1.3, 2.62, 1.1, 'stein_d', ohne='u'); tank(b, .5, -.3, 2.32, .48, .95)

    sockelfluegel(K, [(.07, 0), (.07, .42), (.03, .48), (0, .48)], 'platte', {'eg_portal': 1.24, 'eg_tuer': .75, 'eg_tuer_sturz': .68})
    if not PROBE:
        kachel(K, 'putz', 'plastered_wall', 1.0, hell=.84, relief=.5)
        kachel(K, 'lakhori', 'Bricks094', 1.5, stapel=True, farbe=(1.15, .92, .80))
        kachel(K, 'sandstein', SAND, 2.8, hell=.78)
        kachel(K, 'dach', 'Concrete036', 4.0, hell=.62, orm=True)

    haveli = {
        'feld': [2.4, 3.1], 'geschoss': 3.2, 'erdgeschoss': 4.05, 'rand': .40,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'lakhori', 'abplatzen': .55, 'feucht': .7, 'algen': .15, 'flecken': .9, 'laufspuren': 1, 'gewicht': 3},
        'waende': [{'name': 'stein', 'kachel': 'sandstein', 'abplatzen': 0, 'feucht': .45, 'algen': 0, 'flecken': .6, 'laufspuren': .8, 'gewicht': .8, 'farben': ['#d9a878', '#cf9468', '#d8b48a', '#c98a64']},
                   {'name': 'ziegel', 'kachel': 'lakhori', 'abplatzen': 0, 'feucht': .5, 'algen': .1, 'flecken': .6, 'gewicht': .5, 'farben': ['#ffffff', '#f4e4d4'], 'familien': ['holz', 'klein']}],
        'farben': {'wand': ['#e6c48c', '#dcae78', '#e9d9b4', '#d8a07c', '#c98d78', '#9fbfc4', '#b8c8a8', '#e3b9a2', '#efe6cf', '#d9c19a', '#8fb0c0'], 'akzent': ['#2f5d46', '#5a3a22', '#3a6f78', '#6b4a2e', '#2e5f86', '#4a2f1c', '#3a7a6a']},
        'brandwand': {'art': 'ziegel', 'farbe': '#f1e0d0'},
        'dach': FLACH(['#cfc0a8', '#bfb09a', '#d9c8ae'], 1.5), 'haus': {'breite': [5.5, 12], 'traufsprung': 2.4},
        'balkon': .5, 'balkonGeschosse': [1, 2, 3], 'edel': 0, 'band': .5, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': .6,
        'tueren': {'abstand': 10, 'mitte': .7, 'wand': 2.4}, 'hof': {'fenster': .7},
    }
    FE = lambda n, sitz, gewicht: T(n, rolle='eg', art='fenster', sitz=sitz, gewicht=gewicht, familie=None)
    HOG = [T('og_bogen', ab=3), T('og_jali', ab=3), T('og_nische', ab=3), T('og_klein', bis=2), T('og_klein_jali', bis=2), T('og_tuer'), T('og_jharokha')]
    HEG = [T('eg_portal'), T('eg_tuer'), T('eg_tuer_sturz'), T('eg_masala'), T('eg_kunst'), T('eg_messing'), T('eg_basar_zu'), FE('og_klein', 1.05, 1.1), FE('og_klein_jali', 1.05, .8), FE('og_bogen', 1.30, 1.8), FE('og_jali', 1.30, .9), T('sockel')]
    HOLZ = [T('og_holz', ab=3), T('og_holz_auf', ab=3), T('lauf_galerie'), T('lauf_galerie_b'), T('lauf_chajja', familien=['bogen', 'klein'], ab=2), T('band', waende=['putz', 'stein']), T('sims', familien=['bogen', 'klein']), T('sims_schlicht', familien=['holz']), T('dach_chhatri', gewicht=.8), T('dach_tank'), T('dach_treppe')]
    rosa = json.loads(json.dumps(haveli)); del rosa['waende'], rosa['brandwand']
    rosa.update(farben={'wand': ['#d98a70', '#d6836a', '#dc9078', '#d27f68', '#db8c70'], 'akzent': ['#2f5d46', '#5a3a22', '#3f6f5a', '#6b4a2e', '#2e5f86']}, balkon=.6, band=1, symmetrie=.85)
    rosa['wand'].update(abplatzen=0, feucht=.5, flecken=.7, algen=0)
    rosa['dach']['farben'] = ['#d9b8a0', '#cfae98']; rosa['haus'] = {'breite': [7, 14], 'traufsprung': .9}
    sand = json.loads(json.dumps(haveli)); del sand['waende'], sand['brandwand']
    sand.update(farben={'wand': ['#e2b878', '#dcb070', '#e6c088', '#d8a868', '#e4bc80'], 'akzent': ['#5a3a22', '#4a2f1c', '#6b4a2e', '#3a6f78', '#40301f']}, balkon=.75, band=.8, symmetrie=.75)
    sand['wand'] = {'name': 'stein', 'kachel': 'sandstein', 'abplatzen': 0, 'feucht': .3, 'algen': 0, 'flecken': .4, 'laufspuren': .5}
    sand['dach']['farben'] = ['#e0c090', '#d4b484']
    schluss(K, 'suedasien_haveli', {
        'suedasien_haveli': (HOG + HEG + HOLZ, haveli, ['putz', 'lakhori', 'sandstein', 'dach']),
        'suedasien_haveli_la': (HOG + [t for t in HEG if t[0] != 'eg_masala'] + HOLZ, haveli, ['putz', 'lakhori', 'sandstein', 'dach']),
        'suedasien_rosa': (HOG + HEG + [T('lauf_chajja', anteil=1, familien=None, ab=2)] + [T('band_rosa', rolle='lauf', ebene=[j], ab=j + 1) for j in range(2, 6)] + [ T('anbau_linie', geschosse='og', ab=3), T('sims'), T('dach_chhatri', gewicht=2), T('dach_tank'), T('dach_treppe')], rosa, ['putz', 'lakhori', 'dach']),
        'suedasien_sandstein': (HOG + HEG + [T('lauf_chajja', anteil=.8, familien=None, ab=2), T('band'), T('sims'), T('dach_chhatri'), T('dach_tank'), T('dach_treppe')], sand, ['sandstein', 'dach']),
    })


# ====================================================================== Backlauf 3: Küste (Goa, Kerala, Sri Lanka)
def kueste():
    K = Bausatz('suedasien_kueste', a[0], a[1])
    grund_(K)
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05, schmutz=.6, dichte=.8)
    K.foto('kalk', 'plastered_wall', 1.0, hell=.74, farbe=(1., .98, .93), schmutz=.7, var=.09, streifen=.5, relief=.25, kante=.008, dreck=(.07, .07, .055), dichte=.62)   # weißer Stuck der Küstenhäuser
    K.foto('ziegeldach', 'clay_roof_tiles_03', 2.6, farbe=(1.0, .92, .88), schmutz=.4, var=.15, streifen=.15, relief=1.6, kante=0, dichte=.55)
    K.foto('oxid', 'Concrete036', 2.2, hell=.13, farbe=(1.9, .62, .42), schmutz=.5, var=.15, streifen=.3, relief=.4, kante=.008, dreck=DRECK, rau_fest=.45, dichte=.5)   # roter Oxidestrich
    K.foto('wellblech', 'worn_corrugated_iron', 1.8, farbe=(1.0, .92, .84), schmutz=.5, var=.18, streifen=.2, relief=1.6, kante=0, dreck=(.22, .10, .05), dichte=.45)
    K.farbton('banane', (.62, .46, .04), rau=.6, schmutz=.3, var=.25, dichte=.6)
    K.farbton('plane', (.58, .50, .36), rau=.8, schmutz=.6, var=.2, dichte=.5); K.farbton('orange', (.62, .17, .02), rau=.6, schmutz=.3, var=.3, dichte=.6); K.farbton('gruen', (.12, .24, .04), rau=.6, schmutz=.2, var=.3, dichte=.6)
    K.farbton('brot', (.50, .27, .09), rau=.8, schmutz=.3, var=.3, dichte=.6); K.farbton('stroh', (.62, .48, .24), rau=.9, schmutz=.3, var=.2, dichte=.6)
    GELB, WEISS, ROT, BLAU, GRUEN, SCHWARZ = (.80, .52, .03), (.80, .78, .72), (.50, .025, .02), (.02, .07, .34), (.01, .18, .08), (.02, .02, .02)
    KS = (-1.20, 2.10, 1.20, 2.58)
    schild(K, 'schild_kueste', [('SPICES', -1.10, 2.16, 1.15, .36, WEISS, SCHWARZ), ('FRESH FRUIT', .12, 2.21, 1.0, .25, GELB, None)], GRUEN, KS, WEISS)
    schild(K, 'schild_baecker', [('BAKERY & CAFE', -1.05, 2.15, 2.10, .38, (.30, .10, .03), None)], (.78, .68, .46), KS, (.30, .10, .03))
    schild(K, 'schild_andenken', [('SOUVENIRS', -.95, 2.15, 1.90, .38, WEISS, SCHWARZ)], (.02, .16, .26), KS, GELB)
    schild(K, 'schild_schneider', [('TAILOR', -.80, 2.15, 1.60, .38, ROT, None)], WEISS, KS, BLAU)

    # ---------- hohe Fenster mit weißem Stuckrahmen und Lamellenläden
    WQ, HQ = .95, 1.55
    LQ = RE(WQ, HQ)

    def lamellen(b, x0, x1, y0, y1, z, d=.034):
        r = .055; b.quader(x0, y0, z, x1, y1, z + d, 'lack', ohne='hv'); m = (y0 + y1) / 2; ys = (y0, y0 + r * 1.3, m - r * .6, m + r * .6, y1 - r, y1); o = b._insel()
        def q(xa, xb, ya, yb, mat):
            b.viereck((xa, ya, z + d), (xb, ya, z + d), (xb, yb, z + d), (xa, yb, z + d), mat, [(o + xa - x0, ya - y0), (o + xb - x0, ya - y0), (o + xb - x0, yb - y0), (o + xa - x0, yb - y0)])
        for i in range(5):
            q(x0, x0 + r, ys[i], ys[i + 1], 'lack'); q(x1 - r, x1, ys[i], ys[i + 1], 'lack'); q(x0 + r, x1 - r, ys[i], ys[i + 1], 'lamellen' if i % 2 else 'lack')

    def stuck(b, L, w, h, giebel=True):
        b.zug([(.15, 0), (.15, .045), (.03, .045), (0, .02), (0, -.18)], L, 'kalk')
        if giebel:   # gemauerter Bogen über dem Sturz, wie an den Häusern Goas
            P = [(-w / 2 - .22, h + .15), (w / 2 + .22, h + .15), (w / 2 + .22, h + .21), (w / 4, h + .28), (0, h + .37), (-w / 4, h + .28), (-w / 2 - .22, h + .21)]
            fl(b, [(x, y, .07) for x, y in P], 'kalk', (0, 0, 1))
            for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
                fl(b, [(ax, ay, 0), (bx, by, 0), (bx, by, .07), (ax, ay, .07)], 'kalk', (by - ay, ax - bx, 0))

    b = K.teil('og_k_auf', 'og', loch=LQ, sitz=.66, gewicht=3, familie='kueste')
    stuck(b, LQ, WQ, HQ); b.quader(-WQ / 2 - .22, -.09, 0, WQ / 2 + .22, 0, .12, 'kalk', ohne='h')
    b.fenster(LQ, .15, 'rand', 'glas', nx=2, ny=4)
    lamellen(b, -WQ / 2 - .60, -WQ / 2 - .13, .01, HQ - .01, .05); lamellen(b, WQ / 2 + .13, WQ / 2 + .60, .01, HQ - .01, .05)
    b = K.teil('og_k_zu', 'og', loch=LQ, sitz=.66, gewicht=3, familie='kueste')
    stuck(b, LQ, WQ, HQ); b.quader(-WQ / 2 - .22, -.09, 0, WQ / 2 + .22, 0, .12, 'kalk', ohne='h')
    fuge(b, 0, 0, HQ, -.10); lamellen(b, -WQ / 2, -.004, .0, HQ, -.10); lamellen(b, .004, WQ / 2, .0, HQ, -.10)
    HK = 1.10   # niedrige Fassung für zweigeschossige Häuser und fürs Erdgeschoss
    LK = RE(WQ, HK)
    for name, gewicht in (('og_k_klein', 3), ('og_k_klein_auf', 2.5)):
        b = K.teil(name, 'og', loch=LK, sitz=.76, gewicht=gewicht, familie='klein')
        stuck(b, LK, WQ, HK, False); b.quader(-WQ / 2 - .22, -.09, 0, WQ / 2 + .22, 0, .12, 'kalk', ohne='h')
        if gewicht == 3:
            fuge(b, 0, 0, HK, -.10); lamellen(b, -WQ / 2, -.004, .0, HK, -.10); lamellen(b, .004, WQ / 2, .0, HK, -.10)
        else:
            b.fenster(LK, .15, 'rand', 'glas', nx=2, ny=3)
            lamellen(b, -WQ / 2 - .60, -WQ / 2 - .13, .01, HK - .01, .05); lamellen(b, WQ / 2 + .13, WQ / 2 + .60, .01, HK - .01, .05)
    WB, HB = 1.0, 2.2
    LB = RE(WB, HB)
    b = K.teil('og_k_balkon', 'og', loch=LB, sitz=.08, gewicht=1, balkon=1)      # Fenstertür mit kleinem Balkon, gedrechselte Stäbe
    stuck(b, LB, WB, HB)
    b.fenster(LB, .15, 'rand', 'glas', nx=2, ny=4); lamellen(b, -WB / 2 - .63, -WB / 2 - .13, .02, HB - .02, .05); lamellen(b, WB / 2 + .13, WB / 2 + .63, .02, HB - .02, .05)
    b.profil([(0, -.26), (.55, -.22), (.80, -.12), (.80, -.03), (0, -.03)], -1.10, 1.10, 'kalk', enden=True)
    for i in range(9):
        x = -1.0 + .25 * i; b.dreh([(.035, 0), (.022, .10), (.045, .32), (.022, .60), (.035, .78)], x, .73, 4, 'kalk', y0=-.03)
    for x in (-1.0, 1.0):
        for z in (.20, .46):
            b.dreh([(.035, 0), (.022, .10), (.045, .32), (.022, .60), (.035, .78)], x, z, 4, 'kalk', y0=-.03)
        b.quader(x - .05, .75, 0, x + .05, .83, .68, 'kalk', ohne='hv')
    b.quader(-1.06, .75, .67, 1.06, .83, .79, 'kalk')

    WKT, HKT = 1.15, 2.2
    LKT = RE(WKT, HKT)
    b = K.teil('eg_k_tuer', 'eg', art='tuer', loch=LKT, sitz=.40, gewicht=2, boden=1)   # Haustür mit Kassetten und Oberlicht, rote Stufen
    b.zug([(.15, 0), (.15, .045), (.03, .045), (0, .02), (0, -.18)], LKT, 'kalk')
    for s in (-1, 1):
        x0_, x1_ = (-WKT / 2, -.005) if s < 0 else (.005, WKT / 2)
        fuge(b, 0, 0, 1.80, -.16) if s > 0 else None
        b.quader(x0_, 0, -.16, x1_, 1.80, -.12, 'lack', ohne='h')
        for y0_, y1_ in ((.14, .72), (.86, 1.66)):
            b.quader(x0_ + .10, y0_, -.12, x1_ - .10, y1_, -.10, 'lack', ohne='h')
    wq(b, -WKT / 2, 1.86, WKT / 2, HKT, -.15, 'glas'); b.quader(-WKT / 2, 1.80, -.16, WKT / 2, 1.87, -.09, 'lack', ohne='hlr')
    for t in (-.29, 0, .29):
        b.quader(t - .015, 1.87, -.15, t + .015, HKT, -.12, 'lack', ohne='hou')
    stufen(b, .85, .36, 1.0, .70, .20, 'oxid')

    WL, HL = 1.0, 1.90
    LL = RE(WL, HL)
    b = K.teil('eg_k_tuer_b', 'eg', art='tuer', loch=LL, sitz=.20, gewicht=2, boden=1)   # schlichte Lamellentür
    stuck(b, LL, WL, HL, False); fuge(b, 0, 0, HL, -.12); lamellen(b, -WL / 2, -.004, 0, HL, -.12); lamellen(b, .004, WL / 2, 0, HL, -.12)
    b.quader(-.82, -.20, 0, .82, 0, .42, 'oxid', ohne='hu')
    LR = [(-.55, 0), (.55, 0), (.55, 1.72)] + [(.55 * math.cos(w), 1.72 + .55 * math.sin(w)) for w in np.linspace(0, math.pi, 11)[1:-1]] + [(-.55, 1.72)]
    b = K.teil('eg_k_tuer_c', 'eg', art='tuer', loch=LR, sitz=.20, gewicht=1.6, boden=1)   # Rundbogentür mit Fächer aus Glas
    b.zug([(.15, 0), (.15, .045), (.03, .045), (0, .02), (0, -.18)], LR, 'kalk'); b.scheibe([(x, max(y, 1.72)) for x, y in LR], -.13, 'glas')
    for s_ in (-1, 1):
        x0_, x1_ = (-.55, -.004) if s_ < 0 else (.004, .55)
        fuge(b, 0, 0, 1.70, -.16) if s_ > 0 else None
        b.quader(x0_, 0, -.16, x1_, 1.70, -.12, 'lack', ohne='h')
        for y0_, y1_ in ((.12, .62), (.74, 1.56)):
            b.quader(x0_ + .10, y0_, -.12, x1_ - .10, y1_, -.10, 'lack', ohne='h')
    b.quader(-.55, 1.68, -.16, .55, 1.76, -.08, 'lack', ohne='hlr')
    for w in np.linspace(0, math.pi, 7)[1:-1]:
        stange(b, (0, 1.74, -.11), (.54 * math.cos(w), 1.72 + .54 * math.sin(w), -.11), .03, 'lack')
    b.quader(-.85, -.20, 0, .85, 0, .42, 'oxid', ohne='hu')

    WS, HS = 2.1, 1.98
    LS = RE(WS, HS)

    def laden(name, gewicht, schildmat, rueck, dach):
        """Küstenladen: weißer Rahmen, rote Schwelle, Vordach aus Blech oder Stoff"""
        b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.12, gewicht=gewicht, boden=1, breit=1, vorn=1)
        b.zug([(.12, 0), (.12, .04), (0, .04), (0, -.12)], LS, 'kalk'); b.quader(-1.2, -.12, 0, 1.2, 0, .45, 'oxid', ohne='hu')
        b.quader(KS[0], KS[1], .03, KS[2], KS[3], .10, schildmat, ohne='h')
        if rueck:
            b.zug([(0, -.12), (0, -.95)], LS, 'innen'); b.scheibe(LS, -.95, rueck)
        if dach:
            fl(b, [(-1.26, 2.05, .10), (1.26, 2.05, .10), (1.26, 1.74, 1.05), (-1.26, 1.74, 1.05)], dach, (0, 1, .3), True)
            for x in (-1.2, 1.2):
                stange(b, (x, 1.75, 1.00), (x, 1.35, .05), .04, 'holz', 4)
        return b

    b = laden('eg_k_laden', 1.2, 'schild_kueste', 'ware', 'wellblech')                 # Obst und Gewürz: Bananenstauden hängen vor der Theke
    b.quader(-1.0, 0, -.40, 1.0, .75, -.10, 'holz', ohne='hu'); wq(b, -.95, .75, .1, 1.0, -.16, 'ware')
    for x, y in ((-.72, 1.02), (.30, 1.10), (.74, .95)):
        stange(b, (x, y + .45, .16), (x, 1.88, .16), .015, 'eisen'); b.dreh([(0, 0), (.10, .08), (.14, .22), (.12, .36), (.03, .46)], x, .16, 6, 'banane', y0=y)
    for i, (x, m_) in enumerate(((-.80, 'orange'), (-.40, 'banane'), (.40, 'gruen'), (.80, 'orange'))):
        b.quader(x - .17, 0, .06, x + .17, .30, .40, 'holz', ohne='u'); b.dreh([(.17, .28), (.10, .37), (0, .40)], x, .23, 6, m_)
    b = laden('eg_k_baecker', 1.0, 'schild_baecker', 'innen', 'plane')                  # Bäckerei: Glaskasten mit Broten
    b.quader(-1.0, 0, -.55, 1.0, .72, -.14, 'lack', ohne='hu'); b.quader(-1.0, 1.10, -.55, 1.0, 1.14, -.12, 'holz', ohne='h')
    for y in (.72, .91):
        b.quader(-.98, y, -.50, .98, y + .015, -.16, 'holz', ohne='hu')
        for i in range(8):
            x = -.86 + .245 * i; b.dreh([(.09, 0), (.10, .05), (.05, .10), (0, .11)], x, -.28 - .05 * (i % 2), 6, 'brot', y0=y + .015)
    for x in (-.98, 0, .98):
        b.quader(x - .015, .72, -.17, x + .015, 1.10, -.14, 'holz', ohne='hou')
    for y in (.55, .95, 1.35):
        b.quader(-.9, y, -.93, .9, y + .03, -.78, 'holz', ohne='h'); wq(b, -.88, y + .03, .88, y + .27, -.84, 'ware')
    b = laden('eg_k_andenken', 1.0, 'schild_andenken', 'stoffe', None)                  # Andenken: Tücher und Strohhüte vor der Tür
    stange(b, (-1.16, 1.94, .20), (1.16, 1.94, .20), .02, 'eisen'); b.quader(-1.0, 0, -.55, .2, .62, -.12, 'holz', ohne='hu'); wq(b, -.98, .62, .18, .92, -.30, 'stoffe')
    tuch(b, -1.14, -.76, .40, 1.94, .18, 'tuch_t', 4, .06); tuch(b, -.70, -.40, .74, 1.94, .18, 'tuch_w', 3, .05); tuch(b, .80, 1.14, .30, 1.94, .18, 'tuch_r', 4, .06)
    for x, y in ((.30, 1.45), (.62, 1.62), (.42, 1.02)):
        c = np.array((x, y, .02)); P_ = [tuple(c + np.array((.17 * math.cos(t), .17 * math.sin(t), 0))) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]; fl(b, P_, 'stroh', (0, 0, 1), True); fl(b, [tuple(c + np.array((.08 * math.cos(t), .08 * math.sin(t), .05))) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 'stroh', (0, 0, 1))
    b = laden('eg_k_zu', .9, 'schild_schneider', None, None)                            # geschlossen: vier Bretterläden mit Riegel
    for i in range(4):
        klappe(b, -WS / 2 + WS * i / 4 + .005, -WS / 2 + WS * (i + 1) / 4 - .005, 0, HS, -.09)
    b.quader(-WS / 2, .98, -.045, WS / 2, 1.03, -.02, 'eisen', ohne='h')

    # Veranda: Laubengang mit runden Säulen (ein Feld je Teil, Säulenhälften links und rechts)
    AB, AH = 3.0, 3.3
    for name, gew, gel in (('arkade_offen', 2, False), ('arkade_gelaender', 2, True)):
        b = K.teil(name, 'arkade', breite=AB, gewicht=gew, voll=1)
        b.quader(-AB / 2, AH - .42, -.26, AB / 2, AH, .0, 'putz', ohne='lro'); b.quader(-AB / 2, AH - .48, -.29, AB / 2, AH - .40, .04, 'kalk', ohne='lr')
        for s in (-1, 1):   # auf jeder Feldgrenze steht eine Säule: jedes Feld bringt links und rechts eine Hälfte mit
            x, i_ = s * AB / 2, s * AB / 2 - s * .22; lo, hi = min(x, i_), max(x, i_); weg = 'l' if s < 0 else 'r'
            b.quader(lo, 0, -.35, hi, .55, .09, 'putz', ohne='u' + weg); b.quader(lo - (.03 if s > 0 else 0), .55, -.38, hi + (.03 if s < 0 else 0), .62, .12, 'kalk', ohne='u' + weg)
            P = [(.17, .62), (.17, .68), (.145, .74), (.15, 1.5), (.125, AH - .66), (.17, AH - .62), (.19, AH - .52), (.21, AH - .48)]; W5 = np.linspace(0, math.pi, 5); o, t = b._insel(), 0.
            for (ra, ya), (rb, yb) in zip(P, P[1:]):
                l = math.hypot(rb - ra, yb - ya)
                for i in range(4):
                    q = lambda r, y, w: (x - s * r * math.sin(w), y, -.13 + s * r * math.cos(w)); u0, u1 = o + i * .12, o + (i + 1) * .12
                    b.viereck(q(ra, ya, W5[i + 1]), q(ra, ya, W5[i]), q(rb, yb, W5[i]), q(rb, yb, W5[i + 1]), 'kalk', [(u1, t), (u0, t), (u0, t + l), (u1, t + l)])
                t += l
        b.quader(-AB / 2, 0, -.30, AB / 2, .14, .06, 'oxid', ohne='lrhu')
        if gel:
            for i in range(8):
                x = -AB / 2 + .22 + (AB - .44) * (i + .5) / 8; b.dreh([(.05, .14), (.028, .24), (.06, .42), (.028, .66), (.05, .76)], x, -.13, 4, 'kalk')
            b.quader(-AB / 2 + .22, .76, -.22, AB / 2 - .22, .85, -.04, 'kalk', ohne='lr')

    PB, PT = 3.0, 1.25
    b = K.teil('lauf_pult', 'lauf', breite=PB, ebene=[1], anteil=.65, vorn=1, ab=2)     # Ziegelvordach über dem Erdgeschoss, auf Holzstreben
    PO, PU = -.27, -.80                                                             # Oberkante an der Wand und am Rand: der Balkon im ersten Stock steht darüber
    fl(b, [(0, PO, 0), (PB, PO, 0), (PB, PU, PT), (0, PU, PT)], 'ziegeldach', (0, 1, .4)); fl(b, [(0, PO - .08, 0), (PB, PO - .08, 0), (PB, PU - .06, PT), (0, PU - .06, PT)], 'holz', (0, -1, -.4))
    b.quader(0, PU - .12, PT - .02, PB, PU + .01, PT + .02, 'rand', ohne='lr')
    for x, s in ((0, -1), (PB, 1)):
        fl(b, [(x, PO, 0), (x, PU, PT), (x, PU - .08, PT), (x, PO - .10, 0)], 'holz', (s, 0, 0))
    for i in range(3):
        x = PB * (i + .5) / 3; stange(b, (x, PU - .02, PT - .12), (x, PU - .50, .02), .07, 'holz', 4); stange(b, (x, PO - .10, .02), (x, PU - .04, PT - .05), .07, 'holz', 4)

    UE, NEI = .85, 30; YT = .04 - UE * math.tan(R(NEI))
    b = K.teil('lauf_traufe', 'lauf', breite=2.4, ebene=[1], bis=1, traufe=1)                    # gesägtes Traufbrett unter dem Ziegelrand
    b.quader(0, YT - .06, UE - .05, 2.4, YT + .03, UE - .02, 'rand', ohne='lr')
    for i in range(12):
        x = .2 * i; fl(b, [(x + .01, YT - .06, UE - .035), (x + .19, YT - .06, UE - .035), (x + .19, YT - .11, UE - .035), (x + .10, YT - .19, UE - .035), (x + .01, YT - .11, UE - .035)], 'rand', (0, 0, 1), True)
    b = K.teil('sims_kueste', 'sims', breite=2.4)
    b.profil([(0, -.60), (.05, -.60), (.05, -.50), (0, -.46)], 0, 2.4, 'kalk')
    b = K.teil('sockel_kueste', 'sockel', breite=2.4, boden=1)
    b.profil([(.05, 0), (.05, .36), (0, .40)], 0, 2.4, 'oxid')
    b = K.teil('dach_giebelchen', 'dach', art='gaube', gewicht=1, nur='schraeg')       # kleiner Holzgiebel mit Lüftungslamellen, wie an den Häusern Keralas
    G, GH, GT = .92, .66, 2.4
    fl(b, [(-G, .02, .0), (G, .02, .0), (0, GH, .0)], 'lamellen', (0, 0, 1))
    for s in (-1, 1):
        n_ = (s * GH, G, 0); u, o_ = (s * (G + .18), -.13, .22), (0, GH + .06, .22)
        fl(b, [u, o_, (0, GH + .06, -GT), (s * (G + .18), -.13, -GT)], 'ziegeldach', n_); fl(b, [(u[0], u[1] - .05, .20), (0, GH + .01, .20), (0, GH + .01, -.3), (u[0], u[1] - .05, -.3)], 'holz', tuple(-v for v in n_))
        fl(b, [(u[0], u[1] - .09, .225), u[:2] + (.225,), (0, GH + .08, .225), (0, GH - .04, .225)], 'rand', (0, 0, 1), True)
    b.dreh([(.04, 0), (.06, .08), (.02, .14), (0, .30)], 0, .20, 5, 'rand', y0=GH + .04)

    sockelfluegel(K, [(.05, 0), (.05, .36), (0, .40)], 'oxid', {'eg_k_tuer': .72, 'eg_k_tuer_b': .64, 'eg_k_tuer_c': .69, **{n: 1.16 for n in ('eg_k_laden', 'eg_k_baecker', 'eg_k_andenken', 'eg_k_zu')}})
    if not PROBE:
        kachel(K, 'putz', 'plastered_wall', 1.0, hell=.84, relief=.5)
        kachel(K, 'lakhori', 'Bricks094', 1.5, stapel=True, farbe=(1.15, .92, .80))
        kachel(K, 'falzziegel', 'clay_roof_tiles_03', 2.6, orm=True, farbe=(1.0, .92, .88))

    regeln = {
        'feld': [2.6, 3.4], 'geschoss': 3.2, 'erdgeschoss': 3.9, 'rand': .5,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'lakhori', 'abplatzen': .16, 'feucht': .7, 'algen': .5, 'flecken': .75, 'laufspuren': 1},
        'farben': {'wand': ['#e8b83c', '#e9c874', '#cb6a52', '#5a8cc0', '#7fb8c8', '#f1ece0', '#f4efe2', '#e59a84', '#8fbf98', '#d98a5a', '#efe3c0', '#c796a4'], 'akzent': ['#4a2f1c', '#5a3a22', '#2f6b50', '#2e5f86', '#efe9da', '#6b4a2e']},
        'dach': {'form': 'walm', 'neigung': NEI, 'ueberstand': UE, 'kachel': 'falzziegel', 'farben': ['#ffffff', '#f4eae4', '#e8dcd4', '#fff6f0'], 'kamine': 0, 'gauben': {'anteil': .35, 'abstand': 7, 'hoch': .42}},
        'haus': {'breite': [7, 14], 'traufsprung': .8}, 'arkade': {'anteil': .5, 'tiefe': 1.9},
        'balkon': .4, 'balkonGeschosse': [1, 2], 'edel': 0, 'band': .5, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': .7,
        'tueren': {'abstand': 11, 'mitte': .75, 'wand': 2.6}, 'hof': {'fenster': .6},
    }
    FE = lambda n, sitz, gewicht: T(n, rolle='eg', art='fenster', sitz=sitz, gewicht=gewicht, familie=None)
    KU = [T('og_k_auf', ab=3), T('og_k_zu', ab=3), T('og_k_klein', bis=2), T('og_k_klein_auf', bis=2), T('og_k_balkon'), T('eg_k_tuer'), T('eg_k_tuer_b'), T('eg_k_tuer_c'), FE('og_k_auf', .85, 2.2), FE('og_k_zu', .85, 1.6), FE('og_k_klein', 1.05, 1.5), FE('og_k_klein_auf', 1.05, 1.5),
          T('eg_k_laden', gewicht=.7), T('eg_k_baecker', gewicht=.6), T('eg_k_andenken', gewicht=.6), T('eg_k_zu', gewicht=.5), T('arkade_offen'), T('arkade_gelaender'), T('lauf_pult'), T('lauf_traufe'), T('lauf_traufe', ebene=[2], ab=2, bis=2), T('lauf_traufe', ebene=[3], ab=3, bis=3), T('sims_kueste'), T('sockel_kueste'), T('dach_giebelchen')]
    schluss(K, 'suedasien_kueste', {'suedasien_kueste': (KU, regeln, ['putz', 'lakhori', 'falzziegel'])})


if not os.path.exists(SCHRIFT) or not (PROBE or REGELN):
    schriftbogen(SCHRIFT)
for name, lauf in (('stadt', stadt), ('alt', alt), ('kueste', kueste)):
    if not NUR or name in NUR:
        lauf()
