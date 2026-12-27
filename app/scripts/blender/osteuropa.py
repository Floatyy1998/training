# Bausätze Osteuropa (Polen, Baltikum, Ukraine, Rumänien, Bulgarien, Balkan im Binnenland, Russland, Kaukasus, Städte Mittelasiens).
# Zwei Backläufe, daraus fünf Spielarten (je eine JSON; die Spielarten teilen sich über "glb" Modell und Bilder ihres Backlaufs):
#   osteuropa            Mietshäuser des 19. Jahrhunderts: Putz in Pastell, der abblättert und geflickt ist, weißer Stuck um hohe Holzfenster
#                        (dazwischen neue Kunststofffenster), Eisenbalkone, Hoftor, Läden mit Schild, gelbes Gasrohr, Blechdach. Schilder lateinisch
#   osteuropa_kyr        dasselbe mit kyrillischen Schildern (Russland, Ukraine, Belarus, Bulgarien, Serbien, Mittelasien)
#   osteuropa_dorf       Dorf und Vorstadt: kleine Holz- und Putzhäuser, geschnitzte Fensterrahmen in Blau, Grün, Weiß, Wellplatten- und Blechdach, Lattenzaun
#   osteuropa_platte     Plattenbau (5 bis 14 Geschosse): Platten mit sichtbaren Fugen in Waschbeton, Kleinmosaik oder Anstrich, Loggien, die jeder
#                        anders verglast hat, Hauseingang mit Betonvordach und Bank, Laden in der Erdgeschosswohnung, Flachdach mit Aufzugshaus
#   osteuropa_platte_kyr dasselbe mit kyrillischem Schild
# Wahl je Gebäude (Vorschlag für den Einbau): Wandhöhe ab 23 m immer platte; sonst platte, wenn das Haus frei steht (keine gemeinsame Kante mit
# Nachbarn), sein Umriss ein Riegel ist (lange Seite ab 28 m, kurze 9 bis 16 m, Fläche mindestens 80 % des umschließenden Rechtecks) und es
# mindestens 11 m hoch ist; dorf, wenn Wandhöhe bis 7,5 m und Grundfläche bis 250 m²; alles andere osteuropa. _kyr nach Land.
# Die Wörter auf den Schildern nennen nur Warengattungen (Laden, Apotheke, Blumen), die Buchstaben sind aus Strichen selbst gezeichnet.
# Aufruf: blender -b --factory-startup -P osteuropa.py -- <Texturensammlung> <Ausgabeordner> [Bild.png]
# Umgebung: OSTEUROPA_NUR=alt,platte (nur diesen Backlauf), OSTEUROPA_ROH=1 (nichts backen, rohe Teile rendern), OSTEUROPA_ROH=2 (nur bauen und zählen), RAMPE_SCHNELL=1
import math, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb

a = argumente()
NUR = [s for s in os.environ.get('OSTEUROPA_NUR', '').split(',') if s]
ROH = os.environ.get('OSTEUROPA_ROH', '')
R = math.radians
K = None   # der Bausatz, der gerade gebaut wird


# ====================================================================== Hilfen
def wand(b, versatz, lo, hi):
    """Rückwand fürs Backen wie in rampe.py, aber die Füllung über dem Loch wird nach ihrer Lage entfernt: das verträgt auch Löcher mit einspringenden Ecken (Fenster und Loggia in einem Feld)"""
    if b.rolle.startswith('dach'):
        return None
    bm = bmesh.new()
    r = 1.2
    x0, x1, y0, y1 = lo[0] - r, hi[0] + r, min(lo[1], 0) - (0 if b.meta.get('boden') else r), hi[1] + r
    loch = b.meta.get('loch')
    if not loch and b.meta.get('voll'):
        e = .003
        loch = [(lo[0] + e, lo[1] + e), (hi[0] - e, lo[1] + e), (hi[0] - e, hi[1] - e), (lo[0] + e, hi[1] - e)]
    vs = [bm.verts.new((x, 0, y)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    if loch:
        ls = [bm.verts.new((x, 0, y)) for x, y in loch]
        n = len(ls)
        for i in range(4):
            bm.edges.new((vs[i], vs[(i + 1) % 4]))
        for i in range(n):
            bm.edges.new((ls[i], ls[(i + 1) % n]))
        bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=bm.edges[:])

        def drin(px, py):
            c = False
            for i in range(n):
                (ax, ay), (bx, by) = loch[i], loch[(i + 1) % n]
                if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
                    c = not c
            return c
        weg = [f for f in bm.faces if drin(sum(v.co.x for v in f.verts) / len(f.verts), sum(v.co.z for v in f.verts) / len(f.verts))]
        bmesh.ops.delete(bm, geom=weg, context='FACES_ONLY')
    else:
        bm.faces.new(vs)
    if b.meta.get('boden'):
        bm.faces.new([bm.verts.new(p) for p in ((x0, 0, 0), (x1, 0, 0), (x1, -3, 0), (x0, -3, 0))])
    me = bpy.data.meshes.new('wand_' + b.name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('wand_' + b.name, me)
    ob.location = (versatz, 0, 0)
    me.materials.append(K._grau())
    K.sc.collection.objects.link(ob)
    return ob


def neu(name):
    global K
    K = Bausatz(name, a[0], a[1])
    K._wand = wand
    return K


def kachel(schluessel, datei, tex, breite, hell=None, grau=0., farbe=None, orm=False, n=1024, nn=None, doppelt=False):
    """Kachelbare Fläche unter eigenem Namen (osteuropa_k_<datei>_*.webp), damit kein anderer Bausatz sie überschreibt. grau: Anteil, um den das Foto entfärbt wird;
    nn: Kantenlänge des Reliefbilds (klein für alles, was nur stellenweise zu sehen ist); doppelt: ein Foto im Format 2:1 zweimal übereinander zu einem Quadrat setzen"""
    def hole(karte, daten, m):
        p = K._tex(tex, karte)
        if not p:
            return None
        if doppelt:
            x = lade(p, None, daten)
            x = np.concatenate([x, np.roll(x, x.shape[1] // 2, 1)], 0)
            while x.shape[0] > m:
                x = halb(x)
            return x
        return lade(p, m, daten)
    lin = von_srgb(hole('color', False, n)[:, :, :3])
    if grau:
        g = lin @ np.array([.2126, .7152, .0722], np.float32)
        lin = lin * (1 - grau) + g[:, :, None] * grau
    if hell:
        lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
    if farbe:
        lin = lin * np.array(farbe, np.float32)
    c = nach_srgb(lin)
    name = 'osteuropa_k_' + datei
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    e = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'breite': breite}
    nm = hole('normal', True, nn or n)
    if nm is not None:
        schreibe(os.path.join(K.aus, name + '_n.webp'), nm[:, :, :3], 92)
        e['n'] = name + '_n.webp'
    if orm:
        m = nn or n
        o = np.ones((m, m, 3), np.float32)
        ao, ro = hole('ao', True, m), hole('rough', True, m)
        if ao is not None:
            o[:, :, 0] = ao[:, :, 0]
        if ro is not None:
            o[:, :, 1] = ro[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, name + '_orm.webp'), o, 90)
        e['orm'] = name + '_orm.webp'
    K.kacheln[schluessel] = e


def wolken(n, k0, rnd):
    """Kachelbares weiches Rauschen 0..1 (gefiltertes Zufallsbild)"""
    f = np.fft.fft2(rnd.standard_normal((n, n)))
    fx, fy = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)
    w = np.real(np.fft.ifft2(f / (1 + (np.hypot(fx, fy) / k0) ** 2) ** 1.2))
    lo, hi = np.percentile(w, 1), np.percentile(w, 99)
    return np.clip((w - lo) / (hi - lo), 0, 1).astype(np.float32)


def blechdach(schluessel, datei, breite=2.4, bahnen=4, n=1024):
    """Blechdach mit Stehfalz: gestrichene Tafeln, an den Falzen und Querstößen Rost. Farblos gehalten, die Dachfarbe kommt je Haus von der Seite.
    Entsteht aus dem Zinkblechfoto; Falze und Stöße sind hineingerechnet, weil die Dachfläche keine eigenen Körper trägt"""
    rnd = np.random.default_rng(11)
    g = von_srgb(lade(K._tex('Metal061C', 'color'), n)[:, :, :3]) @ np.array([.2126, .7152, .0722], np.float32)
    g = g / g.mean()
    x = (np.arange(n) + .5) / n * bahnen
    t = x % 1
    e = np.minimum(t, 1 - t) * breite / bahnen                     # Abstand vom Falz in Metern
    bahn = np.floor(x).astype(int) % bahnen
    falz = np.exp(-(e / .011) ** 2)[None, :] * np.ones((n, 1), np.float32)
    schatten = np.exp(-((e - .022) / .016) ** 2)[None, :] * np.ones((n, 1), np.float32)
    y = (np.arange(n) + .5) / n * breite
    stoss, tafel = np.zeros((n, n), np.float32), np.ones((n, n), np.float32)
    for i in range(bahnen):                                        # je Bahn zwei Querstöße, von Bahn zu Bahn versetzt; jede Tafel etwas anders im Ton
        m = bahn == i
        ys = np.sort((rnd.random(2) * .5 + np.array([.0, .5])) * breite)
        d = np.min(np.abs((y[:, None] - ys[None, :] + breite / 2) % breite - breite / 2), 1)
        stoss[:, m] = np.exp(-(d / .009) ** 2)[:, None]
        feld = (y[:, None] > ys[0]) & (y[:, None] <= ys[1])
        tafel[:, m] = np.where(feld, 1 + (rnd.random() - .5) * .22, 1 + (rnd.random() - .5) * .22)
    w1, w2, w3 = wolken(n, 5, rnd), wolken(n, 22, rnd), wolken(n, 60, rnd)
    rost = np.clip((w1 * .55 + w2 * .3 + w3 * .15 + .34 * np.maximum(schatten, stoss) - .62) / .12, 0, 1)   # Rost sitzt an Falzen und Stößen, dazu einzelne Flecken
    hellig = .70 * tafel * (.93 + .07 * g) * (1 - .30 * schatten) * (1 - .35 * stoss) * (.90 + .2 * w1) + .10 * falz
    lin = hellig[:, :, None] * (1 - rost[:, :, None]) + rost[:, :, None] * np.array([.30, .14, .07], np.float32) * (.7 + .6 * w3[:, :, None])
    c = nach_srgb(lin)
    name = 'osteuropa_k_' + datei
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    h = .022 * falz + .004 * stoss                                 # Höhe in Metern
    dx, dy = np.gradient(h, breite / n, axis=1), np.gradient(h, breite / n, axis=0)
    nm = np.stack([-dx * 1.2, -dy * 1.2, np.ones_like(h)], 2)
    nm /= np.linalg.norm(nm, axis=2, keepdims=True)
    schreibe(os.path.join(K.aus, name + '_n.webp'), halb(nm * .5 + .5), 92)
    o = np.stack([1 - .35 * schatten - .2 * stoss, np.clip(.42 + .1 * w2 + .4 * rost, 0, 1), np.zeros_like(h)], 2)
    schreibe(os.path.join(K.aus, name + '_orm.webp'), halb(o), 90)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'breite': breite, 'n': name + '_n.webp', 'orm': name + '_orm.webp'}


# ---------- Schrift: Großbuchstaben aus Strichen, lateinisch und kyrillisch, im Feld 0,6 x 1 ----------
def _z(*zuege):
    return [(p[0], p[1], q[0], q[1]) for z in zuege for p, q in zip(z, z[1:])]


ZEICHEN = {
    'A': _z([(0, 0), (.3, 1), (.6, 0)], [(.11, .36), (.49, .36)]),
    'B': _z([(0, 0), (0, 1), (.4, 1), (.55, .88), (.55, .64), (.4, .52), (0, .52)], [(.4, .52), (.6, .4), (.6, .14), (.44, 0), (0, 0)]),
    'E': _z([(.55, 1), (0, 1), (0, 0), (.55, 0)], [(0, .52), (.42, .52)]),
    'H': _z([(0, 0), (0, 1)], [(.6, 0), (.6, 1)], [(0, .5), (.6, .5)]),
    'I': _z([(.3, 0), (.3, 1)]),
    'K': _z([(0, 0), (0, 1)], [(.58, 1), (0, .45)], [(.2, .62), (.6, 0)]),
    'L': _z([(0, 1), (0, 0), (.55, 0)]),
    'M': _z([(0, 0), (0, 1), (.3, .4), (.6, 1), (.6, 0)]),
    'P': _z([(0, 0), (0, 1), (.42, 1), (.58, .86), (.58, .6), (.42, .46), (0, .46)]),
    'S': _z([(.58, .84), (.44, 1), (.14, 1), (0, .86), (0, .64), (.14, .52), (.46, .48), (.6, .36), (.6, .14), (.46, 0), (.14, 0), (0, .16)]),
    'T': _z([(0, 1), (.6, 1)], [(.3, 1), (.3, 0)]),
    'W': _z([(0, 1), (.14, 0), (.3, .62), (.46, 0), (.6, 1)]),
    'Y': _z([(0, 1), (.3, .5), (.6, 1)], [(.3, .5), (.3, 0)]),
    'П': _z([(0, 0), (0, 1), (.6, 1), (.6, 0)]),
    'Г': _z([(0, 0), (0, 1), (.55, 1)]),
    'З': _z([(0, .86), (.14, 1), (.44, 1), (.58, .86), (.58, .64), (.44, .52), (.2, .52)], [(.44, .52), (.6, .4), (.6, .14), (.46, 0), (.14, 0), (0, .14)]),
    'И': _z([(0, 1), (0, 0), (.6, 1), (.6, 0)]),
    'Л': _z([(0, 0), (.1, .1), (.22, 1), (.6, 1), (.6, 0)]),
    'Ц': _z([(0, 1), (0, 0), (.52, 0), (.52, 1)], [(.52, 0), (.63, 0), (.63, -.14)]),
    'Ы': _z([(0, 1), (0, 0), (.26, 0), (.38, .12), (.38, .38), (.26, .5), (0, .5)], [(.6, 0), (.6, 1)]),
    '2': _z([(0, .82), (.14, 1), (.46, 1), (.6, .84), (.6, .62), (0, 0), (.6, 0)]),
    '4': _z([(.45, 0), (.45, 1), (0, .32), (.6, .32)]),
    '+': _z([(.3, .12), (.3, .88)], [(-.08, .5), (.68, .5)]),
}
for _k, _l in (('А', 'A'), ('В', 'B'), ('Е', 'E'), ('К', 'K'), ('М', 'M'), ('Н', 'H'), ('Т', 'T')):
    ZEICHEN[_k] = ZEICHEN[_l]


def schild(name, feld, grund, farbe, zeilen, farbe2=None, rau=.5, schmutz=.6, dichte=.8, ppm=260):
    """Stoff für ein Schild: Grundfarbe, darauf Schrift aus einem eigens gemalten Maskenbild. feld = (x0, y0, x1, y1) des Schilds im Teil.
    zeilen: [(Text, Mitte x, Mitte y, Buchstabenhöhe, Kanal, Strichstärke als Anteil der Höhe)], Kanal 0 = Hauptfarbe, 1 = zweite Farbe"""
    x0, y0, x1, y1 = feld
    w, h = x1 - x0, y1 - y0
    BW, BH = max(8, int(w * ppm)), max(8, int(h * ppm))
    bild = np.zeros((BH, BW, 3), np.float32)

    def strich(kanal, ax, ay, bx, by, d):
        u0, u1 = max(0, int((min(ax, bx) - d) * ppm)), min(BW, int((max(ax, bx) + d) * ppm) + 2)
        v0, v1 = max(0, int((min(ay, by) - d) * ppm)), min(BH, int((max(ay, by) + d) * ppm) + 2)
        if u1 <= u0 or v1 <= v0:
            return
        yy, xx = np.mgrid[v0:v1, u0:u1]
        X, Y = (xx + .5) / ppm, (yy + .5) / ppm
        dx, dy = bx - ax, by - ay
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy or 1e-9), 0, 1)
        m = np.clip((d / 2 - np.hypot(X - ax - t * dx, Y - ay - t * dy)) * ppm + .5, 0, 1)
        bild[v0:v1, u0:u1, kanal] = np.maximum(bild[v0:v1, u0:u1, kanal], m)
    for text, cx, cy, gh, kanal, dick in zeilen:
        schritt = .84 * gh
        ox = cx - (len(text) * schritt - .24 * gh) / 2
        for i, z in enumerate(text):
            for ax, ay, bx, by in ZEICHEN[z]:
                strich(kanal, ox + i * schritt + ax * gh, cy - gh / 2 + ay * gh, ox + i * schritt + bx * gh, cy - gh / 2 + by * gh, gh * dick)
    pfad = os.path.join(os.path.dirname(os.path.abspath(K.aus)), 'schrift', K.name + '_' + name + '.png')
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    schreibe(pfad, bild)
    k = K._neu(name, None, dichte)
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    t.image = bpy.data.images.load(pfad, check_existing=False)
    t.image.colorspace_settings.name = 'Non-Color'
    k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), w), k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h), 0.))
    m = k.n('ShaderNodeSeparateColor')
    k.setze(m.inputs[0], t.outputs[0])
    c = k.mix(m.outputs[0], k.mix(m.outputs[1], grund, farbe2 or farbe), farbe)
    c, r, nrm = K._altern(k, c, rau, schmutz, .1, .5, 0, (.10, .085, .07), .003, 0, None)
    k.fertig(c, r, nrm)
    return name


def fugenstoff(name):
    """Fugenmasse zwischen den Platten: mal schwarzer Bitumenkitt, mal heller nachgestrichener Mörtel, fleckig im Wechsel"""
    k = K._neu(name, None, .9)
    m = k.spanne(k.plus(k.rauschen(.5, 2, versatz=2.2), k.mal(k.rauschen(6, 3, versatz=4.1), .2)), .5, .62, 0, 1, weich=True)
    c = k.mix(m, (.045, .043, .04), (.36, .35, .32))
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(18, 3, versatz=7.3), .2, .8, .7, 1.15)] * 3))
    k.fertig(c, .9, k.relief(k.rauschen(30, 3, versatz=1.1), .6, .004))
    return name


def stoffe():
    """Was beide Backläufe brauchen"""
    K.foto('stein', 'Granite002B', 1.0, hell=.38, farbe=(1., .98, .94), schmutz=.85, var=.14, streifen=.5, relief=.5, kante=.006, rau_fest=.8, dichte=.7)
    K.lack('lack', 'PaintedWood009C', 1.1, abrieb=.8)                                       # gestrichenes altes Holz in der Akzentfarbe: Fensterrahmen, Türen
    K.lack('tuer', 'PaintedWood009C', 1.1, hell=.62, bretter=.15, abrieb=.85, dichte=.7)
    K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.70, schmutz=.65, abrieb=.6)   # weißer Lack, der abblättert
    K.farbton('pvc', (.84, .84, .82), rau=.35, schmutz=.45, var=.04, dichte=.7)             # neue Kunststofffenster
    K.farbton('blech', (.34, .36, .37), rau=.45, schmutz=.6, var=.2, dichte=.6)             # Zinkblech: Fensterbänke, Rohre, Abdeckungen
    K.farbton('alu', (.52, .53, .53), rau=.4, schmutz=.5, var=.1, dichte=.6)
    K.farbton('gelb', (.74, .50, .03), rau=.55, schmutz=.65, var=.12, dichte=.6)            # Gasleitung
    K.farbton('dunkel', (.03, .03, .035), rau=.8, schmutz=0, var=.05, dichte=.25)
    K.farbton('geraet', (.74, .74, .71), rau=.5, schmutz=.75, var=.08, dichte=.7)           # Klimagerät, Satellitenschüssel
    K.glas('glas')
    K.eisen('eisen', rost=.5)


def wq(b, x0, y0, x1, y1, z, mat, beide=False):
    """Viereck parallel zur Wand, Blick von vorn"""
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)
    if beide:
        b.viereck((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z), mat)


def prisma(b, pts, z0, z1, mat, seiten=True):
    """Brett mit beliebigem Umriss [(x, y), ...] gegen den Uhrzeigersinn: Vorderseite bei z1, auf Wunsch die Kanten zurück bis z0"""
    b.flaeche([(x, y, z1) for x, y in pts], mat)
    if seiten:
        for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
            b.viereck((xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1), mat)


def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def bank(b, x0, x1, t, y=0., aus=.06, dick=.045, ueber=.05, mat='blech'):
    """Fensterbank mit Tropfkante, innen geneigt bis an den Rahmen"""
    b.profil([(0, y - dick), (aus - .012, y - dick), (aus, y - dick + .012), (aus, y - .004), (0, y + .008)], x0 - ueber, x1 + ueber, mat, enden=True)
    b.viereck((x0, y + .008, 0), (x1, y + .008, 0), (x1, y + .03, -t), (x0, y + .03, -t), mat)


def tfenster(b, L, t, mat, rb=.062, kaempfer=.70):
    """Altes Holzfenster mit Kämpfer: zwei Flügel unten, darüber zwei kleine (einer davon ist die Lüftungsklappe)"""
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    mx = (x0 + x1) / 2
    b.fenster(L, t, mat, 'glas', nx=1, ny=1, rb=rb)
    yk, z = y0 + (y1 - y0) * kaempfer, -t
    b.quader(x0 + rb, yk - .04, z - .03, x1 - rb, yk + .04, z + .02, mat, ohne='hlr')
    b.quader(mx - .04, y0 + rb, z - .03, mx + .04, yk - .04, z + .008, mat, ohne='hou')
    b.quader(mx - .02, yk + .04, z - .03, mx + .02, y1 - rb, z - .008, mat, ohne='hou')


def klappfenster(b, L, t, mat, nx=2, rb=.058):
    """Fenster der Plattenbauten: Flügel nebeneinander, in einem sitzt oben die kleine Lüftungsklappe (Fortotschka)"""
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    b.fenster(L, t, mat, 'glas', nx=nx, ny=1, rb=rb)
    w = (x1 - x0) / nx
    yk, z = y0 + (y1 - y0) * .68, -t
    b.quader(x0 + rb, yk - .022, z - .03, x0 + w - rb * .6, yk + .022, z - .006, mat, ohne='hlr')


def klima(b, x, y, z0=0., w=.76, h=.52, t=.26):
    """Außengerät einer Klimaanlage auf zwei Winkeln: heller Kasten, vorn das dunkle runde Lüftergitter"""
    zb = z0 + .06
    b.quader(x - w / 2, y, zb, x + w / 2, y + h, zb + t, 'geraet', ohne='h')
    cx, cy, r, zf = x - w * .13, y + h / 2, h * .40, zb + t + .006
    b.flaeche([(cx + r * math.cos(i * math.pi / 5), cy + r * math.sin(i * math.pi / 5), zf) for i in range(10)], 'dunkel')
    b.flaeche([(cx + .05 * math.cos(i * math.pi / 3), cy + .05 * math.sin(i * math.pi / 3), zf + .004) for i in range(6)], 'geraet')
    for s in (-1, 1):
        b.quader(x + s * w * .36 - .015, y - .03, z0, x + s * w * .36 + .015, y, zb + t, 'eisen', ohne='h')


def schuessel(b, c=(0., .05, .34), r=.33, az=28, el=24):
    """Satellitenschüssel am Wandhalter"""
    az, el = R(az), R(el)
    d = (math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el))
    e1 = (math.cos(az), 0, -math.sin(az))
    e2 = (d[1] * e1[2] - d[2] * e1[1], d[2] * e1[0] - d[0] * e1[2], d[0] * e1[1] - d[1] * e1[0])
    rand = [tuple(c[j] + r * (math.cos(t) * e1[j] + math.sin(t) * e2[j] * 1.08) for j in range(3)) for t in [i * math.pi / 4 for i in range(8)]]
    mitte = tuple(c[j] - .07 * d[j] for j in range(3))
    for i in range(8):
        p, q = rand[i], rand[(i + 1) % 8]
        b.flaeche([mitte, p, q], 'geraet')
        b.flaeche([mitte, q, p], 'alu')
    b.quader(c[0] - .02, c[1] - .14, 0, c[0] + .02, c[1] - .10, c[2] - .04, 'alu', ohne='h')
    b.quader(c[0] - .02, c[1] - .14, c[2] - .08, c[0] + .02, c[1], c[2] - .04, 'alu', ohne='uo')
    f = tuple(c[j] + .30 * d[j] - (.26 if j == 1 else 0) for j in range(3))
    b.quader(f[0] - .03, f[1] - .03, f[2] - .03, f[0] + .03, f[1] + .05, f[2] + .03, 'eisen')
    u = rand[6]
    arm = [(u[0] - .012, u[1], u[2]), (u[0] + .012, u[1], u[2]), (f[0] + .012, f[1], f[2]), (f[0] - .012, f[1], f[2])]
    b.flaeche(arm, 'alu')
    b.flaeche(arm[::-1], 'alu')


def gasrohr(anteil):
    """Gelbe Gasleitung außen an der Wand, knapp unter der Decke des Erdgeschosses: in der Ukraine, in Russland, Moldau, Rumänien, Georgien an jedem zweiten Haus"""
    b = K.teil('lauf_gas', 'lauf', breite=2.0, ebene=[1], anteil=anteil)
    y, z, r = -.16, .085, .027
    o = b._insel()
    for i in range(4):
        a0, a1 = math.pi / 4 + i * math.pi / 2, math.pi / 4 + (i + 1) * math.pi / 2
        b.viereck((0, y + r * math.sin(a1), z + r * math.cos(a1)), (2, y + r * math.sin(a1), z + r * math.cos(a1)), (2, y + r * math.sin(a0), z + r * math.cos(a0)), (0, y + r * math.sin(a0), z + r * math.cos(a0)), 'gelb',
                  [(o, i * .04), (o + 2, i * .04), (o + 2, i * .04 + .04), (o, i * .04 + .04)])
    b.quader(.96, y - .035, 0, 1.0, y + .035, z + .03, 'eisen', ohne='h')   # Halter


def antenne(b, hoch=2.7):
    """Fernsehantenne am Mast: Träger mit Querstäben, darunter ein zweiter kurzer"""
    b.stab((0, -.5, 0), (0, hoch, 0), .035, 'alu')
    for y, lang, n in ((hoch - .12, 1.0, 6), (hoch - .75, .6, 3)):
        b.stab((-.12, y, 0), (lang - .12, y, 0), .022, 'alu')
        for i in range(n):
            x, l = -.06 + i * (lang - .12) / max(1, n - 1), .46 - i * .035
            q = [(x, y + .012, -l / 2), (x, y + .012, l / 2), (x + .014, y + .012, l / 2), (x + .014, y + .012, -l / 2)]
            b.flaeche(q, 'alu')
            b.flaeche(q[::-1], 'alu')


def roh(pfad, je=7):
    """Rendert die rohen Teile mit ihren Stoffen, ohne zu backen: schneller Blick auf Form und Farbe"""
    sc = K.sc
    for m in K.mats.values():
        bs = m['mat'].node_tree.nodes.get('Principled BSDF')
        if bs:
            bs.inputs['Emission Strength'].default_value = 0
    w = sc.world
    w.use_nodes = True
    sky = w.node_tree.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'NISHITA'
    sky.sun_elevation, sky.sun_rotation, sky.sun_intensity = R(40), R(205), .35
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0])
    w.node_tree.nodes['Background'].inputs[1].default_value = .22
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = -1.1
    sc.render.image_settings.file_format = 'PNG'
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    wahl = [s for s in os.environ.get('OSTEUROPA_TEILE', '').split(',') if s]
    teile = [t for t in K.teile if not wahl or any(t.name.startswith(s) for s in wahl)]
    seite = 0
    while teile:
        gruppe, x, hoch = [], 0., 0.
        while teile and (len(gruppe) < je * 2 and x < 22 or not gruppe):
            b = teile.pop(0)
            lo, hi = b.grenzen()
            ob = K._objekt(b, 0)
            wd = K._wand(b, 0, lo, hi)
            dx = x - lo[0] + .2
            ob.location.x = dx
            if wd:
                wd.location.x = dx
            gruppe += [ob] + ([wd] if wd else [])
            x += hi[0] - lo[0] + (2.6 if wd else .8)
            hoch = max(hoch, hi[1] + 1.2)
            print('  %-18s %5.2f x %5.2f x %5.2f  %s  %d Flächen' % (b.name, hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], b.rolle, len(b.f)))
        cam.data.lens = 35
        dist = max(x * .62, hoch * 1.3, 5.)
        cam.location = (x * .5 - x * .18, -dist, max(1.6, hoch * .3))
        ziel = np.array((x * .5, 0, hoch * .4))
        d = ziel - np.array(cam.location)
        cam.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi / 2)
        seite += 1
        sc.render.filepath = pfad.replace('.png', '-%s-roh%d.png' % (K.name, seite))
        bpy.ops.render.render(write_still=True)
        print('Roh:', sc.render.filepath)
        for o in gruppe:
            bpy.data.objects.remove(o)


def schluss(spielarten):
    """Backen und schreiben oder nur roh ansehen. spielarten: [(Name, [Teilname oder (Teilname, {Angaben, die hier anders sind; None löscht})], Regeln, [Kachelschlüssel])].
    Die erste trägt den Namen des Backlaufs und behält Modell und Bilder, die anderen verweisen mit "glb" darauf. Ein Teil darf mehrfach vorkommen (als eg und og)"""
    if ROH == '2':
        print('Probe %s: %d Teile, %d Flächen, %d Stoffe' % (K.name, len(K.teile), sum(len(b.f) for b in K.teile), len(K.mats)))
        for b in K.teile:
            lo, hi = b.grenzen()
            print('  %-18s %-6s %3d Flächen  %5.2f..%5.2f x %5.2f..%5.2f x %5.2f..%5.2f' % (b.name, b.rolle, len(b.f), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
        namen = {b.name for b in K.teile}
        for name, liste, regeln, kacheln in spielarten:
            fehlt = [e if isinstance(e, str) else e[0] for e in liste if (e if isinstance(e, str) else e[0]) not in namen]
            print('  Spielart %s: %d Teile%s' % (name, len(liste), ', FEHLT: %s' % fehlt if fehlt else ''))
        return
    if ROH:
        roh(a[2] if len(a) > 2 else os.path.join(a[1], 'roh.png'))
        return
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    K.regeln = spielarten[0][2]
    K.fertig(None)
    grund = json.load(open(os.path.join(K.aus, K.name + '.json'), encoding='utf-8'))
    nach = {t['name']: t for t in grund['teile']}
    for name, liste, regeln, kacheln in spielarten:
        teile = []
        for e in liste:
            tn, anders = (e, {}) if isinstance(e, str) else e
            t = dict(nach[tn])
            t.update(anders)
            teile.append({k: v for k, v in t.items() if v is not None})
        js = dict(grund, name=name, regeln=regeln, teile=teile, kacheln={k: grund['kacheln'][k] for k in kacheln})
        if name != K.name:
            js['glb'] = K.name
        json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


# ====================================================================== Backlauf 1: Mietshaus und Dorf
def altbau():
    neu('osteuropa')
    stoffe()
    K.foto('putzw', 'plastered_wall', 2.0, tint='wand', hell=.86, schmutz=.65, var=.08, streifen=.45, relief=.6, kante=.004, dichte=.6)     # Putz in der Hausfarbe: Laibungen
    K.foto('stuck', 'Plaster001', 2.0, hell=.72, farbe=(1., .97, .90), schmutz=.95, var=.12, streifen=.75, relief=.4, kante=.007, patina=.5)   # weiß gestrichener Stuck, grau geworden
    K.foto('sockel', 'Concrete036', 2.0, hell=.20, farbe=(1., .97, .92), schmutz=.9, var=.2, streifen=.5, moos=.45, relief=.8, kante=.006, dichte=.7)
    K.foto('ziegel', 'Bricks085', 1.5, hoehe=.75, schmutz=.7, var=.12, streifen=.35, relief=1.2, kante=.004, dichte=.5)
    K.foto('kalk', 'Plaster003', 2.0, hell=.66, farbe=(1., .98, .94), schmutz=.8, var=.12, streifen=.6, relief=.8, kante=.006, dichte=.5)        # gekalkter Kamin
    K.foto('zaun', 'wood_planks_grey', 1.5, schmutz=.5, var=.14, streifen=.3, moos=.3, relief=.8, kante=.004, dichte=.6)                         # graues Holz ohne Anstrich
    K.farbton('emaille', (.04, .13, .42), rau=.3, schmutz=.5, var=.05, dichte=.5)                                                                # Hausnummer
    W, H, T = 1.0, 1.56, .15
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    GEW = [(.14, 0), (.14, .035), (.04, .035), (.02, .015), (0, .015), (0, -T)]     # Stuckrahmen: 14 cm breit, läuft in die Laibung

    # ---------- Obergeschoss, Familie Stuck: Rahmen mit Ohren, Schlussstein, Verdachung, Bank auf Konsolen ----------
    def stuckfenster(name, neues, **meta):
        b = K.teil(name, 'og', loch=L, sitz=.78, familie='stuck', **meta)
        b.zug(GEW, L[1:] + L[:1], 'stuck', zu=False)
        for s in (-1, 1):                  # Ohren an den oberen Ecken
            x = s * (W / 2 + .14)
            b.quader(min(x, x + s * .05), H - .12, 0, max(x, x + s * .05), H + .14, .035, 'stuck', ohne='h')
        b.profil([(0, -.10), (.09, -.10), (.11, -.075), (.11, -.012), (0, .012)], -W / 2 - .19, W / 2 + .19, 'stuck', enden=True)
        b.viereck((-W / 2, .012, 0), (W / 2, .012, 0), (W / 2, .03, -T), (-W / 2, .03, -T), 'blech')
        for s in (-1, 1):
            x = s * (W / 2 + .07)
            b.quader(x - .05, -.26, 0, x + .05, -.10, .07, 'stuck', ohne='ho')
        y = H + .16
        b.profil([(0, y), (.03, y), (.03, y + .03), (.09, y + .055), (.13, y + .065), (.13, y + .085), (0, y + .10)], -W / 2 - .22, W / 2 + .22, 'stuck', enden=True)
        b.quader(-.06, H + .0, .035, .06, H + .16, .07, 'stuck', ohne='h')     # Schlussstein
        if neues:
            b.fenster(L, T, 'pvc', 'glas', nx=2, ny=1, rb=.075)
        else:
            tfenster(b, L, T, 'lack')
        return b
    stuckfenster('og_stuck_a', False, gewicht=4)
    stuckfenster('og_stuck_neu', True, gewicht=1.8)

    # ---------- Familie Schlicht: nur Laibung und Steinbank; altes Sprossenfenster oder neues ----------
    W2, H2 = .98, 1.48
    L2 = bogen('gerade', -W2 / 2, W2 / 2, 0, H2)
    for name, neues, gewicht in (('og_schlicht_a', False, 4), ('og_schlicht_neu', True, 2)):
        b = K.teil(name, 'og', loch=L2, sitz=.84, gewicht=gewicht, familie='schlicht')
        b.laibung(L2, T, 'putzw')
        bank(b, -W2 / 2, W2 / 2, T, aus=.07, dick=.07, ueber=.08, mat='stein')
        if neues:
            b.fenster(L2, T, 'pvc', 'glas', nx=2, ny=1, rb=.075)
        else:
            b.fenster(L2, T, 'rahmen', 'glas', nx=2, ny=3, rb=.06, sb=.028)

    # ---------- Familie Bogen: Stichbogen mit Stuckband und Schlussstein (Ziegelhäuser, Gründerzeit) ----------
    HB, ST = 1.36, .20
    LB = bogen('segment', -W / 2, W / 2, 0, HB, ST, n=6)
    b = K.teil('og_bogen', 'og', loch=LB, sitz=.78, gewicht=3, familie='bogen')
    b.zug([(.13, 0), (.13, .03), (0, .03), (0, -T)], LB[1:] + LB[:1], 'stuck', zu=False)
    b.profil([(0, -.09), (.08, -.09), (.10, -.07), (.10, -.012), (0, .012)], -W / 2 - .15, W / 2 + .15, 'stuck', enden=True)
    b.viereck((-W / 2, .012, 0), (W / 2, .012, 0), (W / 2, .03, -T), (-W / 2, .03, -T), 'blech')
    b.quader(-.07, HB + ST - .02, .03, .07, HB + ST + .19, .065, 'stuck', ohne='h')
    b.fenster(LB, T, 'lack', 'glas', nx=1, ny=1, rb=.062)
    b.quader(-W / 2 + .062, 1.0, -T - .03, W / 2 - .062, 1.08, -T + .02, 'lack', ohne='hlr')
    b.quader(-.04, .062, -T - .03, .04, 1.0, -T + .008, 'lack', ohne='hou')

    # ---------- Edles Fenster fürs erste Obergeschoss: Rahmen, Konsolen, Segmentgiebel ----------
    HE = 1.50
    LE = bogen('gerade', -W / 2, W / 2, 0, HE)
    b = K.teil('og_edel', 'og', loch=LE, sitz=.78, gewicht=1, edel=1)
    b.zug(GEW, LE[1:] + LE[:1], 'stuck', zu=False)
    b.profil([(0, -.10), (.09, -.10), (.11, -.075), (.11, -.012), (0, .012)], -W / 2 - .19, W / 2 + .19, 'stuck', enden=True)
    b.viereck((-W / 2, .012, 0), (W / 2, .012, 0), (W / 2, .03, -T), (-W / 2, .03, -T), 'blech')
    wq(b, -W / 2 + .08, -.48, W / 2 - .08, -.14, .018, 'stuck')              # Brüstungsfeld
    hw, y0 = W / 2 + .20, HE + .15
    for s in (-1, 1):                      # Konsolen
        x = s * (hw - .07)
        b.quader(x - .045, y0 - .16, .035, x + .045, y0, .10, 'stuck', ohne='ho')
    rad = (hw * hw + .16 * .16) / (2 * .16)
    w0 = math.asin(hw / rad)
    bog = [(rad * math.sin(t), y0 + .16 - rad + rad * math.cos(t)) for t in np.linspace(w0, -w0, 9)]
    b.zug([(0, 0), (0, .12), (.055, .14), (.055, 0)], bog, 'stuck', zu=False)
    b.flaeche([(x, y, .03) for x, y in [(-hw, y0)] + bog[::-1][1:-1] + [(hw, y0)]][::-1] if False else [(hw, y0, .03)] + [(x, y, .03) for x, y in bog[1:-1]] + [(-hw, y0, .03)], 'stuck')   # Giebelfeld
    b.profil([(0, y0 - .03), (.12, y0 - .03), (.14, y0 - .01), (.14, y0 + .02), (0, y0 + .03)], -hw - .03, hw + .03, 'stuck', enden=True)
    tfenster(b, LE, T, 'lack')

    # ---------- Balkonachse: Fenstertür, dünne Platte auf Eisenkonsolen, Schmiedegitter ----------
    WT, HT = .95, 2.20
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    b = K.teil('og_balkon', 'og', loch=LT, sitz=.08, gewicht=1, balkon=1)
    b.zug([(.12, 0), (.12, .03), (0, .03), (0, -T)], LT[1:] + LT[:1], 'stuck', zu=False)
    b.fenster(LT, T, 'lack', 'glas', nx=2, ny=3, rb=.065, sb=.03)
    BX, BZ, BO = 1.05, .78, -.03
    b.profil([(0, BO - .11), (BZ - .02, BO - .11), (BZ, BO - .09), (BZ, BO - .01), (BZ - .01, BO), (0, BO)], -BX, BX, 'stein', enden=True)
    for s in (-1, 1):                      # geschwungene Eisenkonsolen
        x = s * (BX - .22)
        q = [(x, BO - .11, 0), (x, BO - .11, BZ - .12), (x, BO - .20, BZ - .34), (x, BO - .52, .05), (x, BO - .58, 0)]
        b.flaeche(q, 'eisen')
        b.flaeche(q[::-1], 'eisen')
    GH, GZ = BO + 1.0, BZ - .04
    b.quader(-BX + .02, GH - .035, GZ - .02, BX - .02, GH, GZ + .02, 'eisen')
    for y in (BO + .07, BO + .30):
        b.quader(-BX + .02, y, GZ - .01, BX - .02, y + .022, GZ + .01, 'eisen', ohne='lr')
    for s in (-1, 1):
        x = s * (BX - .04)
        b.quader(x - .02, GH - .035, .0, x + .02, GH, GZ - .02, 'eisen', ohne='hv')
        b.quader(x - .018, BO, GZ - .018, x + .018, GH - .035, GZ + .018, 'eisen', ohne='ou')
        for i in range(1, 6):
            z = i * (GZ - .02) / 6
            q = [(x, BO + .09, z - .012), (x, BO + .09, z + .012), (x, GH - .035, z + .012), (x, GH - .035, z - .012)]
            b.flaeche(q[::-1], 'eisen')
            b.flaeche(q, 'eisen')
    n = 15
    for i in range(1, n):                  # Stäbe vorn; jeder dritte trägt unten einen Ring
        x = -BX + .04 + i * (2 * BX - .08) / n
        q = [(x - .012, BO + .09, GZ), (x + .012, BO + .09, GZ), (x + .012, GH - .035, GZ), (x - .012, GH - .035, GZ)]
        b.flaeche(q, 'eisen')
        b.flaeche(q[::-1], 'eisen')
        if i % 3 == 1:
            r = [(x + .07 + .055 * math.cos(t), BO + .195 + .085 * math.sin(t), GZ) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
            ri = [(x + .07 + .035 * math.cos(t), BO + .195 + .065 * math.sin(t), GZ) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
            for j in range(6):
                q = [r[j], r[(j + 1) % 6], ri[(j + 1) % 6], ri[j]]
                b.flaeche(q, 'eisen')
                b.flaeche(q[::-1], 'eisen')

    # ---------- Dachgeschoss: niedriges Fenster unter dem Gesims ----------
    WD, HD = .82, .78
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    b = K.teil('dg_a', 'dg', loch=LD, sitz=.95, gewicht=3)
    b.zug([(.10, 0), (.10, .025), (0, .025), (0, -T)], LD[1:] + LD[:1], 'stuck', zu=False)
    bank(b, -WD / 2, WD / 2, T, aus=.06, dick=.06, ueber=.10, mat='stuck')
    b.fenster(LD, T, 'lack', 'glas', nx=2, ny=1, rb=.058)

    # ---------- Erdgeschoss ----------
    WF, HF = 1.0, 1.5                      # vergittertes Fenster im Hochparterre
    LF = bogen('gerade', -WF / 2, WF / 2, 0, HF)
    b = K.teil('eg_fenster', 'eg', art='fenster', loch=LF, sitz=1.22, gewicht=6)
    b.zug([(.12, 0), (.12, .03), (0, .03), (0, -T)], LF[1:] + LF[:1], 'stuck', zu=False)
    b.profil([(0, -.09), (.08, -.09), (.10, -.07), (.10, -.012), (0, .012)], -WF / 2 - .15, WF / 2 + .15, 'stuck', enden=True)
    b.viereck((-WF / 2, .012, 0), (WF / 2, .012, 0), (WF / 2, .03, -T), (-WF / 2, .03, -T), 'blech')
    tfenster(b, LF, T, 'lack')
    b.gitter(-WF / 2, .02, WF / 2, HF, -.04, 5, 3, 'eisen', d=.018)

    WU, HU, YK = 1.25, 2.55, 2.05          # Haustür: zwei Flügel mit Füllungen, Oberlicht, Stuckrahmen, Steinstufe, blaue Hausnummer
    LU = bogen('gerade', -WU / 2, WU / 2, 0, HU)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LU, sitz=.14, gewicht=2, boden=1)
    b.zug([(.15, 0), (.15, .04), (.04, .04), (.02, .016), (0, .016), (0, -.22)], LU[1:] + LU[:1], 'stuck', zu=False)
    b.scheibe(rechteck(-WU / 2, 0, WU / 2, YK), -.20, 'tuer')
    b.scheibe(rechteck(-WU / 2, YK, WU / 2, HU), -.21, 'glas')
    b.quader(-WU / 2, YK - .05, -.20, WU / 2, YK + .05, -.15, 'tuer', ohne='hlr')
    b.quader(-.03, 0, -.20, .03, YK - .05, -.175, 'tuer', ohne='hou')
    for x0, x1 in ((-WU / 2 + .09, -.10), (.10, WU / 2 - .09)):
        b.quader(x0, .16, -.20, x1, .80, -.182, 'tuer', ohne='h')
        b.quader(x0, .94, -.20, x1, YK - .16, -.182, 'tuer', ohne='h')
    for x in (-.21, .21):
        b.quader(x - .014, YK + .05, -.21, x + .014, HU, -.195, 'tuer', ohne='hou')
    b.quader(.05, .98, -.20, .075, 1.10, -.13, 'eisen', ohne='h')
    b.viereck((-WU / 2, .003, 0), (WU / 2, .003, 0), (WU / 2, .003, -.20), (-WU / 2, .003, -.20), 'stein')
    b.quader(-WU / 2 - .30, -.14, 0, WU / 2 + .30, 0, .36, 'stein', ohne='hu')
    b.quader(WU / 2 + .22, 1.95, 0, WU / 2 + .40, 2.08, .012, 'emaille', ohne='h')
    b.quader(-.07, HU + .02, .04, .07, HU + .18, .085, 'stuck', ohne='h')

    WP, HP, SP = 2.3, 2.12, .52            # Hoftor (brama): Stichbogen, zwei Holzflügel mit Schlupftür, Radabweiser aus Stein
    LP = bogen('segment', -WP / 2, WP / 2, 0, HP, SP, n=8)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LP, sitz=.03, gewicht=.7, boden=1, breit=1)
    b.zug([(.20, 0), (.20, .05), (.14, .07), (0, .07), (0, -.30)], LP[1:] + LP[:1], 'stuck', zu=False)
    b.scheibe(LP, -.28, 'tuer')
    b.quader(-WP / 2, HP - .06, -.28, WP / 2, HP + .06, -.22, 'tuer', ohne='hlr')
    b.quader(-.035, 0, -.28, .035, HP - .06, -.25, 'tuer', ohne='hou')
    for x0, x1 in ((-WP / 2 + .10, -.13), (.13, WP / 2 - .10)):
        for ya, yb in ((.14, .92), (1.06, HP - .2)):
            b.zug([(0, -.28), (0, -.255), (-.07, -.255), (-.07, -.265)], rechteck(x0, ya, x1, yb), 'tuer')
    b.quader(.26, .98, -.28, .285, 1.12, -.21, 'eisen', ohne='h')
    b.quader(-.07, HP + SP - .02, .06, .07, HP + SP + .2, .11, 'stuck', ohne='h')
    for s in (-1, 1):
        b.dreh([(.17, 0), (.15, .28), (.08, .46), (.0, .50)], s * (WP / 2 + .02), .08, 6, 'stein', y0=-.03)

    WS, HS = 2.1, 2.72                     # Läden: das Schild sitzt oben in der Öffnung, darunter Schaufenster und Tür
    LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)

    def holzladen(name, text, **meta):
        """Alte Holzfront in der Akzentfarbe, gemaltes Schild"""
        b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.12, boden=1, breit=1, **meta)
        b.laibung(LS, .18, 'putzw', unten=False)
        YS, YB, XT, Z = .55, 2.16, .26, -.14
        b.quader(-WS / 2, 0, -.18, XT, YS, Z + .03, 'tuer', ohne='hlru')
        b.scheibe(rechteck(-WS / 2, YS, XT, YB), Z, 'glas')
        b.scheibe(rechteck(XT, 0, WS / 2, YB), Z - .02, 'tuer')
        b.scheibe(rechteck(XT + .14, 1.0, WS / 2 - .14, YB - .14), Z - .012, 'glas')
        for x0, x1, yu in ((-WS / 2, -WS / 2 + .07, YS), (XT - .04, XT + .04, 0), (WS / 2 - .07, WS / 2, 0), ((XT - WS / 2) / 2 - .025, (XT - WS / 2) / 2 + .025, YS)):
            b.quader(x0, yu, Z, x1, YB, Z + .05, 'lack', ohne='hou')
        b.quader(-WS / 2 + .07, YS, Z, XT - .04, YS + .06, Z + .07, 'lack', ohne='hlr')
        b.quader(-WS / 2, YB, -.18, WS / 2, YB + .07, Z + .06, 'lack', ohne='hlr')
        sm = schild('schild_' + name, (-WS / 2, YB + .07, WS / 2, HS), (.62, .58, .46), (.32, .05, .04), [(text, 0, (YB + .07 + HS) / 2, .27, 0, .13)])
        b.quader(-WS / 2, YB + .07, -.18, WS / 2, HS, .012, sm, ohne='hlro')
        b.quader(XT + .09, 1.0, Z - .02, XT + .115, 1.22, Z + .05, 'eisen', ohne='h')
        b.viereck((XT, .003, 0), (WS / 2, .003, 0), (WS / 2, .003, Z - .02), (XT, .003, Z - .02), 'stein')
        b.quader(XT - .1, -.12, 0, WS / 2 + .1, 0, .32, 'stein', ohne='hu')

    def neuladen(name, text, **meta):
        """Neue Front aus weißem Kunststoff, Leuchtkasten mit grünem Kreuz: Apotheke"""
        b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.12, boden=1, breit=1, **meta)
        b.laibung(LS, .16, 'putzw', unten=False)
        YS, YB, XT, Z = .40, 2.14, -.22, -.12
        b.quader(XT, 0, -.16, WS / 2, YS, Z + .02, 'pvc', ohne='hlru')
        b.scheibe(rechteck(XT, YS, WS / 2, YB), Z, 'glas')
        b.scheibe(rechteck(-WS / 2, 0, XT, YB), Z, 'glas')
        for x0, x1, yu in ((-WS / 2, -WS / 2 + .06, 0), (XT - .035, XT + .035, 0), (WS / 2 - .06, WS / 2, YS), (.38, .43, YS)):
            b.quader(x0, yu, Z, x1, YB, Z + .045, 'pvc', ohne='hou')
        b.quader(-WS / 2 + .06, .0, Z, XT - .035, .10, Z + .04, 'pvc', ohne='hlr')
        b.quader(XT + .035, YS, Z, WS / 2 - .06, YS + .05, Z + .05, 'pvc', ohne='hlr')
        b.quader(-WS / 2, YB, -.16, WS / 2, YB + .06, Z + .045, 'pvc', ohne='hlr')
        sm = schild('schild_' + name, (-WS / 2 - .04, YB + .06, WS / 2 + .04, HS + .05), (.80, .82, .78), (.03, .30, .12), [(text, .16, (YB + .06 + HS + .05) / 2, .25, 0, .14), ('+', -WS / 2 + .16, (YB + .06 + HS + .05) / 2, .34, 0, .3)])
        b.quader(-WS / 2 - .04, YB + .06, -.16, WS / 2 + .04, HS + .05, .09, sm, ohne='h')
        b.quader(XT - .12, .95, Z, XT - .095, 1.25, Z + .06, 'alu', ohne='h')
        b.viereck((-WS / 2, .003, 0), (XT, .003, 0), (XT, .003, Z), (-WS / 2, .003, Z), 'stein')
        b.quader(-WS / 2 - .1, -.12, 0, XT + .1, 0, .32, 'stein', ohne='hu')
    holzladen('eg_laden_a', 'SKLEP', gewicht=1)
    holzladen('eg_laden_a_k', 'МАГАЗИН', gewicht=1)
    neuladen('eg_laden_b', 'APTEKA', gewicht=.7)
    neuladen('eg_laden_b_k', 'АПТЕКА', gewicht=.7)

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=1.2)   # Stuckgesims mit Zahnschnitt; die Oberseite folgt der Dachuntersicht (27 Grad, 35 cm Überstand)
    b.profil([(0, -.50), (.03, -.50), (.03, -.44), (.09, -.38), (.09, -.33), (.18, -.25), (.30, -.19), (.33, -.17), (.33, -.135)], 0, 1.2, 'stuck')
    for i in range(5):
        x = .07 + i * .24
        b.quader(x, -.33, .09, x + .10, -.265, .17, 'stuck', ohne='ho')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # dunkel gestrichener Putzsockel, unten grün
    b.profil([(0, 0), (.04, 0), (.04, .52), (.02, .56), (0, .56)], 0, 2.0, 'sockel')
    b = K.teil('band', 'band', breite=2.0)                # Gurtgesims über dem Erdgeschoss
    b.profil([(0, -.09), (.03, -.09), (.05, -.06), (.05, .0), (.09, .03), (.09, .055), (0, .09)], 0, 2.0, 'stuck')
    gasrohr(.35)

    # ---------- Dach ----------
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg')     # gekalkter Kamin mit Ziegelkranz und zwei Tonrohren
    b.quader(-.30, -.8, -.25, .30, 1.25, .25, 'kalk', ohne='uo')
    b.quader(-.34, 1.25, -.29, .34, 1.38, .29, 'ziegel')
    for x in (-.14, .14):
        b.dreh([(.085, 1.38), (.075, 1.62), (.095, 1.64), (.095, 1.68), (.0, 1.68)], x, 0, 6, 'ziegel')
    b = K.teil('dach_kamin_b', 'dach', art='kamin', gewicht=2, nur='schraeg')   # langer Ziegelkamin mit mehreren Zügen und Blechhaube
    b.quader(-.62, -.8, -.22, .62, 1.05, .22, 'ziegel', ohne='uo')
    b.quader(-.66, 1.05, -.26, .66, 1.12, .26, 'stein')
    for x in (-.4, 0, .4):
        b.viereck((x - .12, 1.123, .13), (x + .12, 1.123, .13), (x + .12, 1.123, -.13), (x - .12, 1.123, -.13), 'dunkel')
    b.viereck((-.7, 1.26, .30), (.7, 1.26, .30), (.7, 1.42, 0), (-.7, 1.42, 0), 'blech')
    b.viereck((.7, 1.26, -.30), (-.7, 1.26, -.30), (-.7, 1.42, 0), (.7, 1.42, 0), 'blech')
    b.viereck((.7, 1.26, .30), (-.7, 1.26, .30), (-.7, 1.42, 0), (.7, 1.42, 0), 'blech')
    b.viereck((-.7, 1.26, -.30), (.7, 1.26, -.30), (.7, 1.42, 0), (-.7, 1.42, 0), 'blech')
    for x in (-.64, .64):
        b.quader(x - .015, 1.12, -.015, x + .015, 1.42, .015, 'blech', ohne='uo')
    b = K.teil('dach_antenne', 'dach', art='antenne', gewicht=1.5)
    antenne(b)

    # ---------- Anbauten ----------
    b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.74, anteil=.09, geschosse='og', fern=1)
    klima(b, .12, 0)
    b = K.teil('anbau_schuessel', 'anbau', platz='grenze', hoehe=1.9, anteil=.07, geschosse='og')
    schuessel(b)
    b = K.teil('anbau_fallrohr', 'anbau', platz='rand', dehnen=1, anteil=.55)   # Fallrohr aus Blech, wird auf die Wandhöhe gedehnt
    b.dreh([(.055, 0), (.055, 3.0)], 0, .085, 5, 'blech')
    for y in (.5, 1.6, 2.7):
        b.quader(-.065, y, 0, .065, y + .012, .15, 'blech', ohne='h')

    # ---------- Dorf: Fenster im geschnitzten Rahmen (Nalitschnik), Brettertür unter kleinem Vordach, Fries, Lattenzaun ----------
    WN, HN, TN = .80, 1.08, .09
    LN = bogen('gerade', -WN / 2, WN / 2, 0, HN)

    def nalitschnik(name, kopf, laeden=False, **meta):
        b = K.teil(name, 'og', loch=LN, sitz=.80, **meta)
        b.laibung(LN, TN, 'lack')
        tfenster(b, LN, TN, 'rahmen', rb=.05, kaempfer=.66)
        s, d = .13, .03                    # Brettbreite, Dicke
        for sg in (-1, 1):                 # Seitenbretter mit heller Leiste
            xa, xb = sorted((sg * WN / 2, sg * (WN / 2 + s)))
            b.quader(xa, -.10, 0, xb, HN + .03, d, 'lack', ohne='h')
            wq(b, xa + .04, .06, xb - .04, HN - .08, d + .004, 'rahmen')
        hw, y = WN / 2 + s + .07, HN + .03
        if kopf == 'bogen':                # Kopfbrett: geschweift mit Spitze
            pts = [(-hw, y), (hw, y), (hw, y + .09), (hw - .12, y + .11), (.24, y + .25), (0, y + .30), (-.24, y + .25), (-hw + .12, y + .11), (-hw, y + .09)]
        else:                              # oder flacher Giebel
            pts = [(-hw, y), (hw, y), (hw, y + .08), (0, y + .30), (-hw, y + .08)]
        prisma(b, pts, 0, d + .012, 'lack')
        b.profil([(0, y - .005), (d + .05, y - .005), (d + .05, y + .03), (0, y + .04)], -hw - .03, hw + .03, 'rahmen', enden=True)
        b.flaeche([(0, y + .075, d + .017), (.085, y + .145, d + .017), (0, y + .215, d + .017), (-.085, y + .145, d + .017)], 'rahmen')   # Raute
        for sg in (-1, 1):
            b.flaeche([(sg * .22, y + .07, d + .017), (sg * .22 + .05, y + .11, d + .017), (sg * .22, y + .15, d + .017), (sg * .22 - .05, y + .11, d + .017)], 'rahmen')
        ya, bw, nz = -.10, WN + 2 * s, 6   # Schürze unter der Bank mit gesägten Zacken
        zack = []
        for i in range(nz):
            x0 = -bw / 2 + i * bw / nz
            zack += [(x0, ya - .09), (x0 + bw / (2 * nz), ya - .18)]
        prisma(b, zack + [(bw / 2, ya - .09), (bw / 2, ya), (-bw / 2, ya)], 0, d, 'lack')
        wq(b, -bw / 2 + .03, ya - .07, bw / 2 - .03, ya - .03, d + .004, 'rahmen')
        b.profil([(0, ya - .005), (d + .04, ya - .005), (d + .04, ya + .025), (0, ya + .035)], -bw / 2 - .02, bw / 2 + .02, 'rahmen', enden=True)
        if laeden:                         # offene Brettläden flach an der Wand, mit heller Raute
            for sg in (-1, 1):
                xa, xb = sorted((sg * (WN / 2 + s + .012), sg * (WN / 2 + s + .012 + WN / 2)))
                b.quader(xa, .0, 0, xb, HN, .025, 'lack', ohne='h')
                mx = (xa + xb) / 2
                for my in (HN * .28, HN * .72):
                    b.flaeche([(mx, my - .15, .029), (mx + .11, my, .029), (mx, my + .15, .029), (mx - .11, my, .029)], 'rahmen')
    nalitschnik('og_nal_a', 'bogen', gewicht=3, familie='nal')
    nalitschnik('og_nal_b', 'giebel', gewicht=3, familie='nalb')
    nalitschnik('og_nal_laden', 'giebel', laeden=True, gewicht=2, familie='nall')

    WV, HV = .90, 1.85                     # Brettertür mit zwei Stufen und Blechvordach auf Holzstreben
    LV = bogen('gerade', -WV / 2, WV / 2, 0, HV)
    b = K.teil('eg_dorf_tuer', 'eg', art='tuer', loch=LV, sitz=.22, gewicht=2, boden=1)
    b.laibung(LV, .10, 'lack', unten=False)
    b.scheibe(LV, -.09, 'tuer')
    for sg in (-1, 1):
        xa, xb = sorted((sg * WV / 2, sg * (WV / 2 + .11)))
        b.quader(xa, 0, 0, xb, HV + .11, .028, 'lack', ohne='h')
    b.quader(-WV / 2, HV, 0, WV / 2, HV + .11, .028, 'lack', ohne='hlr')
    for y in (.32, 1.45):
        b.quader(-WV / 2 + .03, y, -.09, WV / 2 - .03, y + .11, -.07, 'tuer', ohne='h')
    b.quader(.28, .92, -.09, .305, 1.06, -.03, 'eisen', ohne='h')
    b.quader(-WV / 2 - .25, -.22, 0, WV / 2 + .25, -.11, .62, 'zaun', ohne='h')
    b.quader(-WV / 2 - .25, -.11, 0, WV / 2 + .25, 0, .34, 'zaun', ohne='h')
    VX, VZ, VA, VB = .78, .78, 2.22, 1.98
    b.viereck((-VX, VB, VZ), (VX, VB, VZ), (VX, VA, 0), (-VX, VA, 0), 'blech')
    b.viereck((VX, VB - .03, VZ), (-VX, VB - .03, VZ), (-VX, VA - .03, 0), (VX, VA - .03, 0), 'zaun')
    b.viereck((-VX, VB - .03, VZ), (VX, VB - .03, VZ), (VX, VB, VZ), (-VX, VB, VZ), 'zaun')
    for sg in (-1, 1):
        x = sg * (VX - .08)
        for dx in (-.025, .025):
            q = [(x + dx, 1.52, 0), (x + dx, VB - .09, VZ - .12), (x + dx, VB - .03, VZ - .12), (x + dx, 1.62, 0)]
            b.flaeche(q if dx < 0 else q[::-1], 'lack')
        b.viereck((x - .025, 1.52, 0), (x + .025, 1.52, 0), (x + .025, VB - .09, VZ - .12), (x - .025, VB - .09, VZ - .12), 'lack')

    b = K.teil('sims_dorf', 'sims', breite=1.2)   # Friesbrett unter dem Dach mit Sägezahn und heller Leiste
    zack = []
    for i in range(6):
        zack += [(i * .2, -.24), (i * .2 + .1, -.33)]
    prisma(b, zack + [(1.2, -.24), (1.2, 0), (0, 0)], 0, .03, 'lack', seiten=False)
    wq(b, 0, -.19, 1.2, -.14, .034, 'rahmen')
    b.viereck((0, -.02, .03), (1.2, -.02, .03), (1.2, -.02, .11), (0, -.02, .11), 'lack')   # Untersicht einer kleinen Deckleiste
    wq(b, 0, -.02, 1.2, .0, .11, 'lack')

    b = K.teil('lauf_zaun', 'lauf', breite=2.0, ebene=[0], anteil=.55, vorn=1)   # Lattenzaun des Vorgartens, 1,3 m vor der Wand
    ZZ = 1.30
    for i in range(10):
        x = .04 + i * .2
        q = [(x, .08, ZZ), (x + .12, .08, ZZ), (x + .12, .98, ZZ), (x + .06, 1.07, ZZ), (x, .98, ZZ)]
        b.flaeche(q, 'zaun')
        b.flaeche(q[::-1], 'zaun')
    for y in (.30, .80):
        b.quader(0, y, ZZ - .04, 2.0, y + .07, ZZ - .002, 'zaun', ohne='lrv')
    b.quader(-.05, 0, ZZ - .11, .05, 1.12, ZZ - .01, 'zaun', ohne='u')

    # ---------- Kachelbare Flächen ----------
    kachel('putz', 'putz', 'plastered_wall', 2.0, hell=.82)                          # feiner Putz, farblos: die Hausfarbe kommt von der Seite
    kachel('schaden', 'schaden', 'damaged_plaster', 1.85, nn=512)                    # unter abgeplatzter Farbe: alter grauer Putz, stellenweise der Ziegel
    kachel('ziegel', 'ziegel', 'Bricks085', 2.4, doppelt=True)                       # Ziegelhäuser ohne Putz
    blechdach('dach', 'blech')
    kachel('bretter', 'bretter', 'brown_planks_05', 1.0, hell=.80)                   # waagrechte Stülpschalung, gestrichen
    kachel('bretterroh', 'bretterroh', 'brown_planks_05', 1.0, hell=.24, grau=.5, farbe=(1., .96, .9), nn=512)   # dieselben Bretter grau und roh: zeigt sich, wo die Farbe ab ist
    kachel('balken', 'balken', 'beam_wall_01', 1.6, hell=.62, grau=.3)               # Blockwand aus Rundholz
    kachel('welle', 'welle', 'asbestos_sheet_02', 1.8, hell=.62, orm=True, nn=512)   # Wellplatten aus Faserzement

    # ---------- Regeln ----------
    pastell = ['#e3c878', '#e9d49a', '#d9a48c', '#e2b7a6', '#b9c9a2', '#c9d2b4', '#c8ccc6', '#b4b8b4', '#d8d0bc', '#e6dcc0', '#a9bccb', '#d4b48a', '#cf9f80', '#dfc9a0']
    alt = {
        'feld': [2.3, 2.95], 'geschoss': 3.3, 'erdgeschoss': 3.8, 'rand': .6,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'schaden', 'abplatzen': .5, 'feucht': .8, 'algen': .3, 'flecken': .9, 'gewicht': 5, 'eg': 'unten', 'egAnteil': .45},
        'waende': [{'name': 'ziegel', 'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .6, 'algen': .3, 'flecken': .5, 'gewicht': 1.1, 'familien': ['schlicht', 'bogen'], 'farben': ['#ffffff', '#f0e2da', '#e2dcd4', '#d8c8bc']},
                   {'name': 'unten', 'kachel': 'putz', 'mauer': 'schaden', 'nur': 'eg', 'abplatzen': .6, 'feucht': .9, 'algen': .4, 'flecken': .9, 'farben': ['#8d8a82', '#a39f94', '#b5ac98', '#7f8588', '#9c8f7c', '#c4bba8', '#a8998a']}],
        'farben': {'wand': pastell, 'akzent': ['#5a3a26', '#6e4a30', '#3f5a40', '#7a3028', '#d9d2bf', '#44505a', '#8a6a42', '#e4dfd0']},
        'dach': {'form': 'walm', 'formen': [['walm', 2], ['sattel', 3]], 'neigung': 27, 'ueberstand': .35, 'kachel': 'dach', 'farbe': '#a8a8a6', 'farben': ['#b4543c', '#a34c38', '#8c9086', '#b9bbbb', '#96664c', '#7f9478', '#c4c6c6', '#a85a40'], 'kamine': 1.7},
        'haus': {'breite': [9, 18], 'traufsprung': 1.6}, 'balkon': .5, 'balkonGeschosse': [1, 2, 3], 'edel': .3, 'band': .55, 'baender': 'eg', 'dg': .3, 'krone': 0, 'symmetrie': .5,
        'tueren': {'abstand': 14, 'mitte': .4, 'wand': 2.6}, 'hof': {'fenster': .75}, 'brandwand': {'farbe': '#a8a39a'},
    }
    dorf = {
        'feld': [2.0, 2.6], 'geschoss': 2.7, 'erdgeschoss': 2.9, 'rand': .7,
        'wand': {'name': 'bretter', 'kachel': 'bretter', 'mauer': 'bretterroh', 'abplatzen': .42, 'feucht': .45, 'algen': .3, 'flecken': .7, 'laufspuren': .35, 'gewicht': 3},
        'waende': [{'name': 'balken', 'kachel': 'balken', 'abplatzen': 0, 'feucht': .45, 'algen': .3, 'flecken': .45, 'laufspuren': .2, 'gewicht': 1.6, 'farben': ['#b09c80', '#9c8468', '#c0ac90', '#8c7860', '#a89c8c']},
                   {'name': 'putz', 'kachel': 'putz', 'mauer': 'schaden', 'abplatzen': .28, 'feucht': .7, 'algen': .3, 'flecken': .7, 'gewicht': 1.8, 'farben': ['#f0ede4', '#e9e6da', '#dfe8ee', '#efe6c8', '#e4eadc', '#cfe0ea']}],
        'farben': {'wand': ['#4f7a5c', '#5c8a9c', '#3f6f8c', '#c9a24a', '#8a4a34', '#6c8c6a', '#7aa0b4', '#b98a5a', '#55705c', '#a4b8a0'], 'akzent': ['#f2efe6', '#f2efe6', '#e9e4d4', '#3f7fb4', '#6fa8d0', '#3f8a5c', '#f2efe6']},
        'dach': {'form': 'giebel', 'formen': [['giebel', 3], ['sattel', 2], ['walm', 1.2]], 'neigung': 33, 'ueberstand': .45, 'ortgang': .4, 'kachel': 'welle', 'farbe': '#ffffff', 'farben': ['#ffffff', '#e4e4e0', '#cfc4b4', '#c47a60', '#9cac9c', '#b0694e', '#dcdcdc'], 'kamine': .9},
        'haus': {'breite': [7, 13], 'traufsprung': .6}, 'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .8,
        'tueren': {'abstand': 14, 'mitte': .15, 'wand': 3.2}, 'hof': {'fenster': .5},
    }
    gemeinsam = ['og_stuck_a', 'og_stuck_neu', 'og_schlicht_a', 'og_schlicht_neu', 'og_bogen', 'og_edel', 'og_balkon', 'dg_a', 'eg_fenster', 'eg_tuer', 'eg_tor']
    rest = ['sims', 'sockel', 'band', 'lauf_gas', 'dach_kamin', 'dach_kamin_b', 'dach_antenne', 'anbau_klima', 'anbau_schuessel', 'anbau_fallrohr']
    egf = lambda n, g: (n, {'rolle': 'eg', 'art': 'fenster', 'sitz': .95, 'gewicht': g, 'familie': None})
    schluss([
        ('osteuropa', gemeinsam + ['eg_laden_a', 'eg_laden_b'] + rest, alt, ['putz', 'schaden', 'ziegel', 'dach']),
        ('osteuropa_kyr', gemeinsam + [('eg_laden_a_k', {}), ('eg_laden_b_k', {})] + rest, alt, ['putz', 'schaden', 'ziegel', 'dach']),
        ('osteuropa_dorf', ['og_nal_a', 'og_nal_b', 'og_nal_laden', egf('og_nal_a', 3), egf('og_nal_b', 3), egf('og_nal_laden', 2.5), 'eg_dorf_tuer', ('sims_dorf', {}), 'lauf_zaun',
                            ('dach_kamin', {'gewicht': 3}), ('dach_antenne', {'gewicht': 1}), ('anbau_schuessel', {'anteil': .05, 'hoehe': 1.6, 'geschosse': 'alle'})], dorf, ['bretter', 'bretterroh', 'balken', 'putz', 'schaden', 'welle']),
    ])


# ====================================================================== Backlauf 2: Plattenbau
def platte():
    neu('osteuropa_platte')
    stoffe()
    K.foto('wandp', 'concrete_wall_001', 1.5, tint='wand', hell=.84, schmutz=.75, var=.1, streifen=.6, relief=.5, kante=.005, dichte=.5)    # Plattenbeton in der Hausfarbe: Laibungen, Loggien
    K.foto('beton', 'Concrete036', 2.0, hell=.34, farbe=(1., .98, .94), schmutz=.8, var=.16, streifen=.7, relief=.7, kante=.006, dichte=.6)  # roher Beton: Deckenränder, Vordach, Stufen
    K.foto('sockel', 'Concrete036', 2.0, hell=.17, farbe=(1., .96, .9), schmutz=.9, var=.2, streifen=.5, moos=.45, relief=.8, kante=.006, dichte=.5)
    K.foto('bruest', 'concrete_wall_001', 1.5, tint='akzent', hell=.80, schmutz=.85, var=.12, streifen=.8, relief=.5, kante=.005, dichte=.7)  # gestrichene Brüstungsplatte
    K.lack('well', 'PaintedWood009C', 1.1, hell=.70, bretter=.076, abrieb=.5, dichte=.7)                                                    # Trapezblech in der Akzentfarbe
    K.lack('siding', 'PaintedWood009C', 1.1, tint=None, hell=.74, lamellen=.11, schmutz=.6, abrieb=0., dichte=.7)                            # weiße Kunststoffpaneele
    K.farbton('tuch_a', (.62, .66, .74), rau=.9, schmutz=.2, var=.2, dichte=.5)
    K.farbton('tuch_b', (.70, .26, .20), rau=.9, schmutz=.2, var=.2, dichte=.5)
    K.farbton('zettel', (.80, .78, .70), rau=.8, schmutz=.6, var=.3, dichte=.6)
    K.foto('holz', 'wood_planks_grey', 1.5, schmutz=.5, var=.14, streifen=.3, relief=.8, kante=.004, dichte=.6)
    fugenstoff('fuge')
    k = K._neu('glasbau', None, .7)        # Glasbausteine im Treppenhaus: grünlich, im Raster von 19 cm
    gx = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .19)), .5)), .43, .5, 0, 1)
    gy = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .19)), .5)), .43, .5, 0, 1)
    k.fertig(k.mix(k.math('MAXIMUM', gx, gy), (.20, .27, .25), (.42, .42, .40)), .25, None, glas=.6)
    BW, GH, EH, SO, D = 6.4, 2.8, 3.5, .70, 1.0     # Feld aus zwei Platten, Geschoss, Erdgeschoss samt Sockel, Sockelhöhe, Tiefe der Loggia
    TF = .12

    def fugen(b, h, mitte=True):
        """Senkrechte Plattenfugen: an beiden Feldrändern je die halbe Fuge, in der Mitte die ganze"""
        for x0, x1 in ((-BW / 2, -BW / 2 + .04), (BW / 2 - .04, BW / 2)) + (((-.04, .04),) if mitte else ()):
            wq(b, x0, 0, x1, h, .008, 'fuge')

    def loch2(r1, r2, sy):
        """Zwei Öffnungen als ein Umriss: ein 12 mm hoher Schlitz verbindet sie (die Wand kann je Feld nur ein Loch schneiden). r = (x0, y0, x1, y1), r1 links von r2"""
        return [(r1[0], r1[1]), (r1[2], r1[1]), (r1[2], sy), (r2[0], sy), (r2[0], r2[1]), (r2[2], r2[1]), (r2[2], r2[3]), (r2[0], r2[3]), (r2[0], sy + .012), (r1[2], sy + .012), (r1[2], r1[3]), (r1[0], r1[3])]

    def flick(b, r1, r2, sy):
        """Deckt den Schlitz: ein schmaler Streifen Fugenmasse, wie eine nachgezogene waagrechte Fuge"""
        wq(b, r1[2] - .01, sy - .024, r2[0] + .01, sy + .036, .006, 'fuge')

    def pfenster(b, r, art, gitter=False):
        """Fenster in der Platte: Laibung, Blechbank, alter Holzrahmen mit Lüftungsklappe oder neuer Kunststoff"""
        x0, y0, x1, y1 = r
        Lr = rechteck(*r)
        b.laibung(Lr, TF, 'wandp')
        bank(b, x0, x1, TF, y=y0)
        nx = 3 if x1 - x0 > 1.7 else 2
        if art == 'pvc':
            b.fenster(Lr, TF, 'pvc', 'glas', nx=2, ny=1, rb=.075)
        else:
            klappfenster(b, Lr, TF, 'rahmen' if art == 'weiss' else 'lack', nx=nx)
        if gitter:
            b.gitter(x0 + .02, y0 + .03, x1 - .02, y1 - .02, -.035, 6, 3, 'eisen', d=.016)

    def waesche(b, x0, x1, y, z):
        b.stab((x0, y, z), (x1, y, z), .012, 'alu')
        for u, w, h, m in ((.25, .55, .62, 'tuch_a'), (.95, .34, .78, 'tuch_b'), (1.5, .62, .5, 'tuch_a')):
            if x0 + u + w < x1:
                wq(b, x0 + u, y - h, x0 + u + w, y - .01, z, m, beide=True)

    def loggia(b, r, art):
        x0, y0, x1, y1 = r
        O = rechteck(*r)
        yb = y0 + 1.04                     # Oberkante der Brüstung
        if art == 'offen':                 # offen: man sieht hinein auf Balkontür und Fenster, Wäsche an der Leine
            b.laibung(O, D, 'wandp')
            b.scheibe(O, -D, 'wandp')
            b.fenster(rechteck(x0 + .30, y0 + .03, x0 + 1.02, y0 + 2.12), D - .045, 'rahmen', 'glas', nx=1, ny=1, rb=.07)
            b.fenster(rechteck(x0 + 1.10, y0 + .88, x0 + 2.34, y0 + 2.12), D - .045, 'rahmen', 'glas', nx=2, ny=1, rb=.06)
            b.quader(x0, y0, -.10, x1, yb, -.02, 'bruest', ohne='lru')
            b.quader(x0, yb, -.12, x1, yb + .035, .0, 'beton', ohne='lr')
            waesche(b, x0 + .05, x1 - .05, y0 + 2.2, -.42)
        elif art == 'weiss':               # neu verglast: weißer Kunststoff, Brüstung mit Paneelen verkleidet
            b.laibung(O, .09, 'wandp')
            wq(b, x0, y0, x1, yb, -.035, 'siding')
            b.quader(x0, yb, -.09, x1, yb + .04, -.01, 'pvc', ohne='lrh')
            b.fenster(rechteck(x0, yb + .04, x1, y1), .045, 'pvc', 'glas', nx=3, ny=1, rb=.07)
        else:                              # alt verglast: viele schmale Holzflügel in der Akzentfarbe, Brüstung aus Trapezblech
            b.laibung(O, .09, 'wandp')
            wq(b, x0, y0, x1, yb, -.03, 'well')
            b.quader(x0, yb, -.09, x1, yb + .05, .0, 'lack', ohne='lrh')
            b.fenster(rechteck(x0, yb + .05, x1, y1), .05, 'lack', 'glas', nx=5, ny=2, rb=.05, sb=.035)

    # ---------- Obergeschoss, Familie Loggia: links ein Fenster, rechts die Loggia ----------
    RW, RL = (-2.35, .90, -.85, 2.35), (.24, .10, 2.98, 2.62)
    for name, art, fen, gewicht in (('og_l_offen', 'offen', 'weiss', .06), ('og_l_weiss', 'weiss', 'pvc', .05), ('og_l_holz', 'holz', 'lack', .045)):
        b = K.teil(name, 'og', rahmen=1, breite=BW, loch=loch2(RW, RL, 1.0), gewicht=gewicht, familie='loggia')
        fugen(b, GH)
        flick(b, RW, RL, 1.0)
        pfenster(b, RW, fen)
        loggia(b, RL, art)
        if art == 'holz':
            klima(b, 1.0, RL[1] + .28, z0=-.02, w=.7, h=.48, t=.24)

    # ---------- Familie Fenster: ein dreiflügliges und ein zweiflügliges Fenster ----------
    RA, RB = (-2.62, .90, -.58, 2.35), (.92, .90, 2.28, 2.35)
    for name, fa, fb, gewicht in (('og_f_a', 'weiss', 'weiss', .5), ('og_f_b', 'pvc', 'lack', .45), ('og_f_c', 'lack', 'pvc', .35)):
        b = K.teil(name, 'og', rahmen=1, breite=BW, loch=loch2(RA, RB, 1.0), gewicht=gewicht, familie='fenster')
        fugen(b, GH)
        flick(b, RA, RB, 1.0)
        pfenster(b, RA, fa)
        pfenster(b, RB, fb)
        if name == 'og_f_c':
            klima(b, -1.5, .26)

    # ---------- Erdgeschoss: Wohnung im Hochparterre über dunklem Sockel ----------
    def sockel(b, luecke=None):
        for x0, x1 in ([(-BW / 2, luecke[0]), (luecke[1], BW / 2)] if luecke else [(-BW / 2, BW / 2)]):
            b.quader(x0, 0, 0, x1, SO, .03, 'sockel', ohne='hlru')

    def keller(b, x):
        """Kellerfenster im Sockel: dunkle Luke mit zwei Stäben"""
        wq(b, x - .32, .22, x + .32, .50, .034, 'dunkel')
        for dx in (-.11, .11):
            wq(b, x + dx - .012, .22, x + dx + .012, .50, .038, 'eisen')

    EA, EB = (-2.62, SO + .90, -.58, SO + 2.35), (.92, SO + .90, 2.28, SO + 2.35)
    for name, fa, fb, gewicht in (('eg_wohn_a', 'lack', 'weiss', 5), ('eg_wohn_b', 'pvc', 'lack', 4)):
        b = K.teil(name, 'eg', art='fenster', rahmen=1, breite=BW, loch=loch2(EA, EB, SO + 1.0), gewicht=gewicht, boden=1)
        fugen(b, EH)
        flick(b, EA, EB, SO + 1.0)
        pfenster(b, EA, fa, gitter=name == 'eg_wohn_a')
        pfenster(b, EB, fb, gitter=name == 'eg_wohn_b')
        sockel(b)
        keller(b, 1.6 if name == 'eg_wohn_a' else -1.6)
        if name == 'eg_wohn_b':
            klima(b, -1.6, SO + .30)

    # Hauseingang: Stahltür in der Akzentfarbe, Betonvordach auf zwei Wangen, darüber Glasbausteine des Treppenhauses, Aushang, Bank
    ET = (.95, .16, 2.25, 2.26)
    b = K.teil('eg_tuer', 'eg', art='tuer', rahmen=1, breite=BW, loch=loch2(EA, ET, SO + 1.0), gewicht=1, boden=1)
    fugen(b, EH)
    flick(b, EA, ET, SO + 1.0)
    pfenster(b, EA, 'weiss', gitter=True)
    sockel(b, (ET[0] - .02, ET[2] + .02))
    LT_ = rechteck(*ET)
    b.laibung(LT_, .14, 'wandp')
    b.scheibe(LT_, -.13, 'tuer')
    b.quader(ET[0] + .02, ET[1] + .0, -.13, ET[0] + .46, ET[3], -.115, 'tuer', ohne='h')            # fester schmaler Flügel
    b.quader(ET[0] + .50, ET[1] + 1.0, -.13, ET[0] + .53, ET[1] + 1.2, -.07, 'eisen', ohne='h')     # Griff
    b.quader(ET[0] + .56, ET[1] + 1.25, -.13, ET[0] + .68, ET[1] + 1.43, -.115, 'alu', ohne='h')    # Klingeltafel
    b.quader(ET[0] - .35, -.0, 0, ET[2] + .35, ET[1], 1.25, 'beton', ohne='hu')                     # Podest
    b.quader(ET[0] - .1, 0, 1.25, ET[2] + .1, ET[1] / 2, 1.55, 'beton', ohne='hu')                  # Stufe davor
    VY = 2.50
    b.quader(ET[0] - .55, VY, 0, ET[2] + .55, VY + .13, 1.45, 'beton', ohne='h')                    # Vordach
    for x in (ET[0] - .42, ET[2] + .30):
        b.quader(x, ET[1], 0, x + .12, VY, 1.15, 'bruest', ohne='hou')                              # Wangen, gestrichen
    wq(b, ET[0] + .05, VY + .28, ET[2] - .05, EH - .12, .012, 'glasbau')                            # Glasbausteine über dem Vordach
    b.zug([(.05, 0), (.05, .02), (0, .02), (0, 0)], rechteck(ET[0] + .05, VY + .28, ET[2] - .05, EH - .12), 'beton')
    wq(b, ET[2] + .60, 1.45, ET[2] + .95, 1.95, .012, 'zettel')                                     # Aushang
    b.zug([(.025, 0), (.025, .018), (0, .018)], rechteck(ET[2] + .60, 1.45, ET[2] + .95, 1.95), 'holz')
    BXa, BXb = -.55, .70                   # Bank an der Wand links vom Eingang
    for x in (BXa + .08, BXb - .2):
        b.quader(x, 0, .12, x + .12, .40, .50, 'beton', ohne='hu')
    for z in (.10, .25, .40):
        b.quader(BXa, .40, z, BXb, .44, z + .11, 'holz')
    keller(b, -1.6)

    # Laden in der Erdgeschosswohnung: großes Kunststofffenster, Tür im Hochparterre mit Stahltreppe und kleinem Vordach, Schild
    EL, ED = (-2.75, SO + .55, -.45, SO + 2.30), (1.05, SO + .02, 1.95, SO + 2.12)

    def laden(name, sm, **meta):
        b = K.teil(name, 'eg', art='laden', rahmen=1, breite=BW, loch=loch2(EL, ED, SO + 1.0), boden=1, **meta)
        fugen(b, EH)
        flick(b, EL, ED, SO + 1.0)
        sockel(b)
        b.laibung(rechteck(*EL), TF, 'wandp')
        bank(b, EL[0], EL[2], TF, y=EL[1])
        b.fenster(rechteck(*EL), TF, 'pvc', 'glas', nx=3, ny=1, rb=.075)
        b.quader(EL[0] - .08, EL[3] + .14, 0, EL[2] + .08, EL[3] + .14 + .50, .10, sm, ohne='h')     # Leuchtkasten über dem Fenster
        Ld = rechteck(*ED)
        b.laibung(Ld, TF, 'wandp')
        b.scheibe(Ld, -TF + .01, 'pvc')
        b.scheibe(rechteck(ED[0] + .12, ED[1] + .95, ED[2] - .12, ED[3] - .12), -TF + .018, 'glas')
        b.quader(ED[0] + .08, ED[1] + 1.0, -TF + .01, ED[0] + .105, ED[1] + 1.3, -.04, 'alu', ohne='h')
        PZ = 1.0                           # Podest und Treppe aus Riffelblech auf Winkeln, Geländer
        b.quader(ED[0] - .15, SO - .05, 0, ED[2] + .15, SO, PZ, 'blech', ohne='h')
        for i in range(3):
            y = SO - .05 - (i + 1) * .165
            b.quader(ED[2] + .15 + i * .27, y, .05, ED[2] + .15 + (i + 1) * .27, y + .04, PZ, 'blech', ohne='h')
        for x in (ED[0] - .12, ED[2] + .12):
            b.stab((x, 0, PZ - .04), (x, SO - .05, PZ - .04), .04, 'eisen')
        for x in (ED[0] - .13, ED[2] + .13):
            b.stab((x, SO, PZ - .03), (x, SO + .95, PZ - .03), .03, 'eisen')
        b.stab((ED[0] - .13, SO + .95, PZ - .03), (ED[2] + .13, SO + .95, PZ - .03), .035, 'eisen')
        b.stab((ED[0] - .13, SO + .5, PZ - .03), (ED[2] + .13, SO + .5, PZ - .03), .02, 'eisen')
        for x in (ED[0] - .13,):
            b.stab((x, SO + .95, .02), (x, SO + .95, PZ - .03), .03, 'eisen')
        q = [(ED[0] - .25, ED[3] + .22, 0), (ED[0] - .25, ED[3] + .10, .85), (ED[2] + .25, ED[3] + .10, .85), (ED[2] + .25, ED[3] + .22, 0)]
        b.flaeche(q[::-1], 'well')
        b.flaeche(q, 'well')
        b.quader(ED[0] - .25, ED[3] + .06, .82, ED[2] + .25, ED[3] + .10, .86, 'eisen', ohne='h')

    FS = (EL[0] - .08, EL[3] + .14, EL[2] + .08, EL[3] + .64)
    ym = (FS[1] + FS[3]) / 2
    laden('eg_laden_a', schild('schild_a', FS, (.80, .82, .78), (.03, .30, .12), [('24', .35, ym, .30, 1, .15), ('+', -1.0, ym, .36, 0, .3)], farbe2=(.55, .06, .05)), gewicht=.45)
    laden('eg_laden_b', schild('schild_b', FS, (.70, .10, .28), (.86, .84, .76), [('KWIATY', (FS[0] + FS[2]) / 2, ym, .28, 0, .13)]), gewicht=.45)
    laden('eg_laden_b_k', schild('schild_bk', FS, (.70, .10, .28), (.86, .84, .76), [('ЦВЕТЫ', (FS[0] + FS[2]) / 2, ym, .28, 0, .13)]), gewicht=.45)

    # ---------- Bänder ----------
    b = K.teil('band', 'band', breite=3.2)        # waagrechte Plattenfuge an jeder Geschossdecke
    wq(b, 0, -.04, 3.2, .04, .008, 'fuge')
    b = K.teil('lauf_decke', 'lauf', breite=3.2, ebene=list(range(1, 30)), anteil=.6, vorn=1, reihe='loggia')   # Deckenrand an der Loggienseite; mit ihm bekommt die Straßenseite die Loggien
    b.profil([(0, -.08), (.035, -.08), (.035, .08), (0, .08)], 0, 3.2, 'beton')
    b = K.teil('sims', 'sims', breite=3.2)        # vorstehende Dachplatte mit Blechkante
    b.profil([(0, -.16), (.30, -.16), (.30, -.03), (.32, -.03), (.32, .0), (0, .0)], 0, 3.2, 'beton')
    gasrohr(.35)

    # ---------- Dach ----------
    b = K.teil('dach_haus', 'dach', art='aufzug', nur='flach', gewicht=2)       # Aufzugsmaschinenhaus und Dachausstieg
    b.quader(-1.4, -.2, -1.2, 1.4, 2.25, 1.2, 'wandp', ohne='uo')
    b.quader(-1.55, 2.25, -1.35, 1.55, 2.37, 1.35, 'beton')
    wq(b, -.9, .0, -.1, 1.85, 1.205, 'tuer')
    wq(b, .4, 1.2, 1.1, 1.7, 1.205, 'dunkel')
    b = K.teil('dach_luft', 'dach', art='luft', nur='flach', gewicht=3)         # Lüftungsschacht mit Betondeckel
    b.quader(-.6, -.2, -.3, .6, .85, .3, 'beton', ohne='uo')
    b.quader(-.5, .85, -.2, .5, 1.0, .2, 'dunkel', ohne='uo')
    b.quader(-.7, 1.0, -.4, .7, 1.09, .4, 'beton')
    b = K.teil('dach_antenne', 'dach', art='antenne', nur='flach', gewicht=1.5)
    antenne(b, 3.4)

    # ---------- Anbauten ----------
    b = K.teil('anbau_schuessel', 'anbau', platz='grenze', hoehe=1.9, anteil=.12, geschosse='og')
    schuessel(b)
    b = K.teil('anbau_klima', 'anbau', platz='mitte', hoehe=.24, anteil=.1, geschosse='og', fern=1)   # Klimagerät am Pfeiler zwischen Fenster und Loggia
    klima(b, -.42, 0)

    # ---------- Kachelbare Flächen und Regeln ----------
    kachel('kies', 'kies', 'Gravel022', 1.1, hell=.74, grau=.55)                     # Waschbeton: feiner Kies in der Plattenoberfläche
    kachel('fliese', 'fliese', 'rounded_square_tiled_wall', 2.0, hell=.80, grau=.3)  # Kleinmosaik der siebziger Jahre
    kachel('glatt', 'glatt', 'concrete_wall_001', 1.5, hell=.82)                     # gestrichene Platten
    kachel('roh', 'roh', 'Concrete036', 2.0, hell=.36, nn=512)                       # grauer Beton, wo die Oberfläche abgeplatzt ist
    kachel('dach', 'pappe', 'bitumen', 6.0, hell=.5, orm=True, nn=512)               # Dachpappe
    wetter = {'abplatzen': .14, 'feucht': .6, 'algen': .25, 'flecken': .8, 'laufspuren': .9}
    regeln = {
        'feld': [5.7, 7.0], 'geschoss': GH, 'erdgeschoss': EH, 'rand': .12,
        'wand': {'name': 'kies', 'kachel': 'kies', 'mauer': 'roh', **wetter, 'gewicht': 3},
        'waende': [{'name': 'fliese', 'kachel': 'fliese', 'mauer': 'roh', **wetter, 'abplatzen': .22, 'gewicht': 2, 'farben': ['#d8c9a8', '#c9b79a', '#b8c4c8', '#c2a58c', '#d9d4c4', '#a9b8bc']},
                   {'name': 'farbe', 'kachel': 'glatt', 'mauer': 'roh', 'abplatzen': .08, 'feucht': .4, 'algen': .15, 'flecken': .4, 'laufspuren': .6, 'gewicht': 1.8, 'farben': ['#e9d58c', '#e6b98c', '#b9d4b0', '#d9e2e8', '#f0e6c8', '#e8a48c', '#bcd0e0', '#f2eee2']}],
        'farben': {'wand': ['#b9b6ae', '#c4bfb2', '#a9a8a2', '#cfc8b6', '#bdb5a4', '#d3cfc4', '#b0b4b4'], 'akzent': ['#3f6f9c', '#4d7d5a', '#b0863c', '#8c4a3a', '#6c7074', '#2f8088', '#d8d4c8', '#5a86a8']},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farbe': '#8c8a86', 'farben': ['#8c8a86', '#77756f', '#9c988e', '#6c6c6a'], 'kamine': 2.3, 'attika': .45},
        'haus': {'breite': [70, 110], 'traufsprung': 0}, 'balkon': 0, 'edel': 0, 'band': 1, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': 0,
        'tueren': {'abstand': 19, 'mitte': 0, 'wand': 6.5}, 'hof': {'fenster': .9}, 'brandwand': {'farbe': '#9a968c'},
    }
    gemeinsam = ['og_l_offen', 'og_l_weiss', 'og_l_holz', 'og_f_a', 'og_f_b', 'og_f_c', 'eg_wohn_a', 'eg_wohn_b', 'eg_tuer', 'eg_laden_a']
    rest = ['band', 'lauf_decke', 'sims', 'lauf_gas', 'dach_haus', 'dach_luft', 'dach_antenne', 'anbau_schuessel', 'anbau_klima']
    kach = ['kies', 'fliese', 'glatt', 'roh', 'dach']
    schluss([('osteuropa_platte', gemeinsam + ['eg_laden_b'] + rest, regeln, kach), ('osteuropa_platte_kyr', gemeinsam + ['eg_laden_b_k'] + rest, regeln, kach)])


for _name, _bau in (('alt', altbau), ('platte', platte)):
    if not NUR or _name in NUR:
        _bau()
