# Bausätze Osteuropa (Polen im Osten, Baltikum, Ukraine, Belarus, Russland, Rumänien, Bulgarien, Balkan im Binnenland, Kaukasus, Städte Mittelasiens).
# Drei Backläufe, daraus sechs Spielarten (je eine JSON; Spielarten desselben Backlaufs teilen sich über "glb" Modell und Bilder):
#   osteuropa            Mietshäuser des 19. Jahrhunderts: Putz in Pastell, der stellenweise abblättert, weißer Stuck um hohe Holzfenster, Eckquader
#                        (dazwischen neue Kunststofffenster), Eisenbalkone, Hoftor, Läden mit Schild, gelbes Gasrohr, Blechdach. Schilder lateinisch
#   osteuropa_kyr        dasselbe mit kyrillischen Schildern (Russland, Ukraine, Belarus, Bulgarien, Serbien, Nordmazedonien, Mittelasien)
#   osteuropa_dorf       Holzhäuser: gestrichene Schalung, Blockwand mit verkämmten Ecken oder Putz, geschnitzte Fensterrahmen in Blau, Grün, Weiß, Blechdach, Lattenzaun
#   osteuropa_balkan     Balkan-Altstadt (Plowdiw, Bansko, Weliko Tarnowo, Ohrid, Berat): Bruchstein unten, vorkragendes weißes Obergeschoss, dunkles Holz, Hohlziegel
#   osteuropa_platte     Plattenbau (4 bis 17 Geschosse): Platten mit sichtbaren Fugen in Waschbeton, Kleinmosaik oder Anstrich, Loggien, die jeder
#                        anders verglast hat, Hauseingang mit Betonvordach und Bank, Laden in der Erdgeschosswohnung, Flachdach mit Aufzugshaus
#   osteuropa_platte_kyr dasselbe mit kyrillischem Schild
# Wahl je Gebäude (von oben nach unten; Höhe = Wandhöhe):
#   balkan   nur in Altstadt-Kästen (siehe unten), bis 9,5 m, Höhe auf 5,2 bis 8,8 m begrenzen
#   dorf     bis 7,5 m und bis 250 m² Grundfläche, außerhalb der Altstädte; Höhe auf 2,8 bis 5,8 m begrenzen (darüber wirken Holzhäuser zu hoch)
#   platte   ab 23 m immer, auch über 40 m bis etwa 50 m (17 Geschosse) statt hochhaus, solange das Haus nicht in einer Gewerbegegend steht; ab 11 m, wenn es frei steht
#            und ein Riegel ist (lange Seite ab 28 m, kurze 9 bis 17 m, kein Hof). Unter 11 m nie
#   sonst    osteuropa, _kyr nach Land; ab 7 m gut, bis 23 m
# Altstadt-Kästen Balkan (Breite von, bis, Länge von, bis): Plowdiw 42.145-42.155 24.745-24.760, Weliko Tarnowo 43.075-43.09 25.63-25.66, Bansko 41.83-41.845 23.48-23.495,
# Koprischtiza 42.63-42.645 24.35-24.365, Melnik 41.52-41.53 23.385-23.40, Nessebar 42.655-42.662 27.725-27.738, Ohrid 41.108-41.118 20.79-20.80, Berat 40.70-40.71 19.94-19.955,
# Gjirokastra 40.07-40.08 20.13-20.145, Mostar 43.335-43.342 17.81-17.818, Sarajevo Baščaršija 43.857-43.862 18.425-18.436. Dörfer in Bulgarien, Nordmazedonien, Albanien, Kosovo
# (bis 9,5 m, Dichte bis etwa .3): ebenfalls balkan statt dorf, denn geschnitzte Holzrahmen gibt es dort nicht
# Die Wörter auf den Schildern nennen nur Warengattungen (MARKET, CAFE, SALON, 24 H, 24/7, МАРКЕТ, КАФЕ, САЛОН, АПТЕКА); die Buchstaben sind aus Strichen selbst gezeichnet, es steckt keine Schriftdatei darin.
# Aufruf: blender -b --factory-startup -P osteuropa.py -- <Texturensammlung> <Ausgabeordner> [Bild.png]
# Umgebung: OSTEUROPA_NUR=alt,land,platte (nur diese Backläufe), OSTEUROPA_ROH=1 (nichts backen, rohe Teile rendern), OSTEUROPA_ROH=2 (nur bauen und zählen), RAMPE_SCHNELL=1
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
    K._backe = verbunden(K, K._backe)
    return K


def verbunden(kit, backe):
    """Alle Teile als EIN verbundenes Netz backen statt nacheinander: Blender richtet sonst für jedes Teil die ganze Szene neu ein. Die Stoffe rechnen im Raum
    des einzelnen Teils (Schilder, Fugen): das Abbild trägt diesen Ort je Ecke als Zahl mit, und die Stoffe lesen ihn für die Dauer des Backens von dort"""
    def los(art, bild, proben, obs, aktiv=None, rand=8, **kw):
        if len(obs) < 2:
            return backe(art, bild, proben, obs, aktiv=aktiv, rand=rand, **kw)
        for o in bpy.context.selected_objects:
            o.select_set(False)
        kopien = []
        for o in obs:
            c = o.copy()
            c.data = o.data.copy()
            grenze = next((getattr(t_, 'flachbis', None) for t_ in kit.teile if t_.ob is o), None) if aktiv else None
            if grenze is not None:         # flaches Fernbild: was weiter als `flachbis` vor der Wand steht (Balkon, Vordach, Stufen, Zaun), bleibt weg, sonst klebte es plattgedrückt an der Fassade
                bm = bmesh.new()
                bm.from_mesh(c.data)
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if -f.calc_center_median().y > grenze], context='FACES')
                bm.to_mesh(c.data)
                bm.free()
            kit.sc.collection.objects.link(c)
            c.select_set(True)
            kopien.append(c)
            co = np.empty(len(c.data.vertices) * 3, np.float32)
            c.data.vertices.foreach_get('co', co)
            c.data.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
            o.hide_render = True
        bpy.context.view_layer.objects.active = kopien[0]
        bpy.ops.object.join()
        ein, um = bpy.context.view_layer.objects.active, []
        for m in kit.mats.values():
            t = m['mat'].node_tree
            for l in list(t.links):
                if l.from_node.type == 'TEX_COORD' and l.from_socket.identifier == 'Object':
                    at = t.nodes.get('LOKAL')
                    if not at:
                        at = t.nodes.new('ShaderNodeAttribute')
                        at.name, at.attribute_name = 'LOKAL', 'lokal'
                    von, zu = l.from_node.name, (l.to_node.name, list(l.to_node.inputs).index(l.to_socket))
                    t.links.remove(l)
                    t.links.new(at.outputs['Vector'], t.nodes[zu[0]].inputs[zu[1]])
                    um.append((t, von, zu))
        try:
            backe(art, bild, proben, [ein], aktiv=aktiv, rand=rand, **kw)
        finally:
            for t, von, zu in um:
                t.links.new(t.nodes[von].outputs['Object'], t.nodes[zu[0]].inputs[zu[1]])
            me = ein.data
            bpy.data.objects.remove(ein)
            bpy.data.meshes.remove(me)
            for o in obs:
                o.hide_render = False
    return los


def kachel(schluessel, datei, tex, breite, hell=None, grau=0., farbe=None, orm=False, n=1024, nn=768, doppelt=False, relief=1.):
    """Kachelbare Fläche unter eigenem Namen (osteuropa_k_<datei>_*.webp), damit kein anderer Bausatz sie überschreibt. grau: Anteil, um den das Foto entfärbt wird;
    nn: Kantenlänge des Reliefbilds (klein für alles, was nur stellenweise zu sehen ist); doppelt: ein Foto im Format 2:1 zweimal übereinander zu einem Quadrat setzen;
    relief: Stärke des Reliefs gegenüber dem Foto"""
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
        nm = nm[:, :, :3].copy()
        if relief != 1:
            nm[:, :, :2] = .5 + (nm[:, :, :2] - .5) * relief
        schreibe(os.path.join(K.aus, name + '_n.webp'), nm, 88)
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


def putzkachel(schluessel):
    """Feiner Putz, farblos: die Hausfarbe kommt von der Seite. Alle drei Backläufe teilen sich dieselbe Datei, darum nur hier festgelegt"""
    kachel(schluessel, 'putz', 'plastered_wall', 1.0, hell=.82, relief=.5)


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
    rost = np.clip((w1 * .55 + w2 * .3 + w3 * .15 + .34 * np.maximum(schatten, stoss) - .67) / .12, 0, 1)   # Rost sitzt an Falzen und Stößen, dazu einzelne Flecken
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
    'C': _z([(.58, .84), (.44, 1), (.14, 1), (0, .84), (0, .16), (.14, 0), (.44, 0), (.58, .16)]),
    'N': _z([(0, 0), (0, 1), (.6, 0), (.6, 1)]),
    'O': _z([(.14, 0), (0, .16), (0, .84), (.14, 1), (.46, 1), (.6, .84), (.6, .16), (.46, 0), (.14, 0)]),
    'R': _z([(0, 0), (0, 1), (.42, 1), (.58, .86), (.58, .6), (.42, .46), (0, .46)], [(.3, .46), (.6, 0)]),
    'П': _z([(0, 0), (0, 1), (.6, 1), (.6, 0)]),
    'Г': _z([(0, 0), (0, 1), (.55, 1)]),
    'З': _z([(0, .86), (.14, 1), (.44, 1), (.58, .86), (.58, .64), (.44, .52), (.2, .52)], [(.44, .52), (.6, .4), (.6, .14), (.46, 0), (.14, 0), (0, .14)]),
    'И': _z([(0, 1), (0, 0), (.6, 1), (.6, 0)]),
    'Л': _z([(0, 0), (.1, .1), (.22, 1), (.6, 1), (.6, 0)]),
    'Ц': _z([(0, 1), (0, 0), (.52, 0), (.52, 1)], [(.52, 0), (.63, 0), (.63, -.14)]),
    'Ы': _z([(0, 1), (0, 0), (.26, 0), (.38, .12), (.38, .38), (.26, .5), (0, .5)], [(.6, 0), (.6, 1)]),
    '1': _z([(.1, .74), (.36, 1), (.36, 0)]),
    '2': _z([(0, .82), (.14, 1), (.46, 1), (.6, .84), (.6, .62), (0, 0), (.6, 0)]),
    'F': _z([(.55, 1), (0, 1), (0, 0)], [(0, .52), (.42, .52)]),
    'Ф': _z([(.3, 0), (.3, 1)], [(.16, .2), (0, .34), (0, .66), (.16, .8), (.44, .8), (.6, .66), (.6, .34), (.44, .2), (.16, .2)]),
    '7': _z([(0, 1), (.6, 1), (.2, 0)]),
    '/': _z([(.08, -.05), (.5, 1.05)]),
    '4': _z([(.45, 0), (.45, 1), (0, .32), (.6, .32)]),
    '8': _z([(.16, .52), (.03, .64), (.03, .88), (.16, 1), (.44, 1), (.57, .88), (.57, .64), (.44, .52), (.16, .52), (0, .38), (0, .14), (.14, 0), (.46, 0), (.6, .14), (.6, .38), (.44, .52)]),
    '0': _z([(.14, 0), (0, .16), (0, .84), (.14, 1), (.46, 1), (.6, .84), (.6, .16), (.46, 0), (.14, 0)]),
    '-': _z([(.08, .5), (.52, .5)]),
    '=': _z([(-.12, .5), (.72, .5)]),
    '+': _z([(.3, .12), (.3, .88)], [(-.08, .5), (.68, .5)]),
}
for _k, _l in (('А', 'A'), ('В', 'B'), ('Е', 'E'), ('К', 'K'), ('М', 'M'), ('Н', 'H'), ('Т', 'T'), ('О', 'O'), ('Р', 'P'), ('С', 'C')):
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
        cx, cy = cx - x0, cy - y0          # das Maskenbild beginnt an der Schildecke
        ox = cx - (len(text) * schritt - .24 * gh) / 2
        for i, z in enumerate(text):
            for ax, ay, bx, by in ZEICHEN.get(z, ()):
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


def malbild(name, feld, malen, dichte=1., rau=.16, glas=.0, ppm=230):
    """Stoff aus einem eigens gemalten Farbbild (sRGB). malen(B) bekommt ein Malfeld mit Metern ab der linken unteren Ecke von feld = (x0, y0, x1, y1)"""
    x0, y0, x1, y1 = feld
    B = Malfeld(x1 - x0, y1 - y0, ppm, name)
    malen(B)
    pfad = os.path.join(os.path.dirname(os.path.abspath(K.aus)), 'schrift', K.name + '_' + name + '.png')
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    schreibe(pfad, B.fertig())
    k = K._neu(name, None, dichte)
    t = k.n('ShaderNodeTexImage', extension='EXTEND')
    t.image = bpy.data.images.load(pfad, check_existing=False)
    k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), x1 - x0), k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), y1 - y0), 0.))
    k.fertig(t.outputs[0], rau, None, glas=glas)
    return name


class Malfeld:
    """Kleines Malfeld in Metern: Kästen, Flaschen, Früchte, Lampen für Auslagen und Webteppiche. Alles mit etwas Licht von oben links, damit es nicht flach wirkt"""

    def __init__(self, w, h, ppm, saat):
        self.w, self.h, self.p = w, h, ppm
        self.H, self.W = max(8, int(h * ppm)), max(8, int(w * ppm))
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        self.X, self.Y = (xx + .5) / ppm, (yy + .5) / ppm
        self.a = np.zeros((self.H, self.W, 3), np.float32)
        self.r = np.random.default_rng(sum(ord(c) * (i + 1) for i, c in enumerate(saat)))

    def _auf(self, m, farbe, licht=1.):
        m = np.clip(m, 0, 1)[:, :, None]
        f = np.array(farbe, np.float32) * (licht[:, :, None] if isinstance(licht, np.ndarray) else licht)
        self.a = self.a * (1 - m) + f * m

    def raum(self, unten, oben, lampen=()):
        """Innenraum: Verlauf von unten nach oben, dazu warme Lichtflecken (x, y, Radius, Farbe)"""
        t = (self.Y / self.h)[:, :, None]
        self.a = np.array(unten, np.float32) * (1 - t) + np.array(oben, np.float32) * t
        for x, y, r, f in lampen:
            g = np.exp(-((self.X - x) ** 2 + (self.Y - y) ** 2) / (r * r))[:, :, None]
            self.a = self.a + g * np.array(f, np.float32)

    def kasten(self, x0, y0, x1, y1, farbe, rund=0.):
        s = self.p
        m = np.minimum(np.minimum(self.X - x0, x1 - self.X), np.minimum(self.Y - y0, y1 - self.Y)) * s + .5
        u = (self.X - x0) / max(x1 - x0, 1e-6)
        licht = (1.08 - .22 * u) if not rund else 1.15 - rund * np.abs(u - .38) * 1.5
        self._auf(m, farbe, licht.astype(np.float32))

    def oval(self, cx, cy, rx, ry, farbe):
        d = np.sqrt(((self.X - cx) / rx) ** 2 + ((self.Y - cy) / ry) ** 2)
        licht = 1.18 - .5 * np.clip(np.sqrt(((self.X - cx + rx * .3) / rx) ** 2 + ((self.Y - cy - ry * .35) / ry) ** 2), 0, 1.4) ** 2
        self._auf((1 - d) * min(rx, ry) * self.p + .5, farbe, licht.astype(np.float32))

    def flasche(self, x, y, h, d, farbe, deckel=(.75, .72, .62)):
        self.kasten(x - d / 2, y, x + d / 2, y + h * .66, farbe, rund=.6)
        self.oval(x, y + h * .66, d / 2, h * .09, farbe)
        self.kasten(x - d * .17, y + h * .66, x + d * .17, y + h * .95, farbe, rund=.6)
        self.kasten(x - d * .2, y + h * .92, x + d * .2, y + h, deckel)
        self.kasten(x - d / 2, y + h * .18, x + d / 2, y + h * .48, tuple(self.r.uniform(.45, .85, 3)), rund=.5)

    def brett(self, y, farbe, dick=.03):
        """Regalbrett mit Schatten darunter"""
        m = np.clip((self.Y - (y - dick - .16)) / .16, 0, 1) * (self.Y < y - dick)
        self.a *= (1 - .55 * m)[:, :, None].astype(np.float32)
        self.kasten(-1, y - dick, self.w + 1, y, farbe)

    def fertig(self):
        """Glas davor: leichter Schmutzrand, ein schräger heller Schein"""
        s = np.clip(1 - np.abs((self.X + self.Y * .45) - self.w * .62) / .22, 0, 1)[:, :, None]
        rand = np.minimum(np.minimum(self.X, self.w - self.X), np.minimum(self.Y, self.h - self.Y))
        a = self.a * (.72 + .28 * np.clip(rand / .06, 0, 1))[:, :, None] + s * .05
        return np.clip(a, 0, 1).astype(np.float32)


DOSEN = [(.72, .16, .12), (.85, .62, .12), (.16, .38, .24), (.18, .32, .58), (.86, .83, .74), (.55, .30, .14), (.62, .12, .30), (.30, .52, .62), (.90, .42, .10)]


def tuerblick(name, feld, hoch):
    """Blick durch die Glastür in den Laden: Boden, beleuchtete Rückwand mit Regal, Tresen, Deckenlampe. hoch = Augenhöhe über der Unterkante"""
    def malen(B):
        w, h = B.w, B.h
        B.raum((.17, .14, .115), (.25, .22, .185), [(w * .55, h * .93, w * .7, (.26, .22, .14))])
        B.kasten(w * .16, hoch - .38, w * .90, hoch + .52, (.42, .36, .27))           # Rückwand
        for i, y in enumerate((hoch - .06, hoch + .14, hoch + .34)):                  # Regal
            x = w * .22
            while x < w * .84:
                b_ = B.r.uniform(.028, .055)
                B.kasten(x, y, min(x + b_, w * .86), y + B.r.uniform(.07, .13), tuple(c * .72 for c in DOSEN[B.r.integers(0, len(DOSEN))]))
                x += b_ + .010
            B.kasten(w * .19, y - .016, w * .87, y, (.24, .17, .11))
        B.kasten(w * .30, hoch - .62, w, hoch - .20, (.25, .16, .10))                 # Tresen
        B.kasten(w * .27, hoch - .20, w, hoch - .165, (.50, .40, .28))
        B.oval(w * .55, h * .955, .10, .03, (.98, .90, .68))                          # Lampe
    if name not in K.mats:
        malbild(name, feld, malen, dichte=.8, ppm=200)
    return name


def auslage(name, art, feld):
    """Auslage hinter der Schaufensterscheibe: markt, cafe, salon, apo"""
    def markt(B):
        B.raum((.16, .13, .10), (.44, .38, .28), [(B.w * .3, B.h * .97, .5, (.35, .30, .18)), (B.w * .8, B.h * .97, .5, (.30, .26, .16))])
        n, y = 0, .40
        while y < B.h - .22:
            B.brett(y, (.50, .38, .24))
            x = .05
            while x < B.w - .06:
                art_, f = B.r.integers(0, 4), DOSEN[B.r.integers(0, len(DOSEN))]
                if art_ == 0:
                    for _ in range(3):
                        B.flasche(x + .04, y, .29, .075, f)
                        x += .085
                elif art_ == 1:
                    for _ in range(2):
                        B.kasten(x, y, x + .15, y + .22, f)
                        B.kasten(x + .02, y + .10, x + .13, y + .17, (.88, .86, .78))
                        x += .158
                else:
                    for i in range(3):
                        for e in range(2):
                            B.kasten(x, y + e * .115, x + .085, y + .108 + e * .115, f, rund=.6)
                            B.kasten(x, y + .035 + e * .115, x + .085, y + .075 + e * .115, (.86, .84, .76), rund=.5)
                        x += .092
                x += .03
            y += .40
        x = .02
        while x < B.w:                     # unten Obstkisten
            f = [(.78, .14, .08), (.93, .50, .06), (.42, .60, .14), (.90, .76, .16)][n % 4]
            for i in range(6):
                for e in range(2):
                    B.oval(x + .035 + i * .066 + e * .02, .19 + e * .05, .042, .042, tuple(c * B.r.uniform(.85, 1.1) for c in f))
            B.kasten(x, .02, x + .42, .17, (.58, .44, .27))
            B.kasten(x, .085, x + .42, .10, (.30, .22, .13))
            x += .45
            n += 1

    def cafe(B):
        B.raum((.13, .085, .055), (.40, .27, .15), [(B.w * .25, B.h * .74, .30, (.75, .55, .25)), (B.w * .72, B.h * .74, .30, (.75, .55, .25))])
        B.kasten(.06, B.h * .52, B.w * .46, B.h * .90, (.09, .11, .10))              # Tafel mit Kreidestrichen
        for i in range(5):
            B.kasten(.12, B.h * .84 - i * .085, .12 + B.w * B.r.uniform(.16, .28), B.h * .84 - i * .085 + .016, (.74, .74, .68))
        for x in (B.w * .25, B.w * .72):                                             # Hängelampen
            B.kasten(x - .006, B.h * .82, x + .006, B.h, (.05, .05, .05))
            B.oval(x, B.h * .80, .13, .07, (.95, .78, .42))
        B.brett(.52, (.42, .27, .15), .05)                                           # Theke mit Gebäck unter Glashauben
        B.kasten(-1, 0, B.w + 1, .47, (.30, .19, .11))
        for x in np.arange(.04, B.w - .1, .34):                                      # Füllungen der Theke
            B.kasten(x, .05, x + .30, .42, (.22, .135, .08))
            B.kasten(x + .035, .085, x + .265, .385, (.36, .23, .135))
        x, i = .16, 0
        while x < B.w - .08:
            f = [(.80, .56, .28), (.46, .24, .12), (.88, .74, .56), (.72, .30, .26)][i % 4]
            B.kasten(x - .10, .52, x + .10, .535, (.85, .84, .80))
            for q in range(3):
                B.oval(x - .06 + q * .06, .565, .042, .032, f)
            B.oval(x - .03, .61, .042, .032, f)
            B.oval(x + .03, .61, .042, .032, f)
            x += .27
            i += 1
        for x in (B.w * .60, B.w * .78, B.w * .92):                                  # Tassen auf dem Bord
            B.kasten(x - .045, B.h * .55, x + .045, B.h * .55 + .07, (.88, .87, .83), rund=.5)
        B.kasten(B.w * .52, B.h * .55 - .03, B.w - .04, B.h * .55, (.42, .27, .15))

    def salon(B):
        B.raum((.40, .36, .36), (.66, .60, .58), [(B.w * .5, B.h * .95, .6, (.18, .16, .14))])
        for i, x in enumerate((B.w * .22, B.w * .72)):                               # zwei Bilder mit Frisuren
            haar = ((.16, .09, .05), (.62, .40, .16))[i]
            B.kasten(x - .22, B.h - .74, x + .22, B.h - .10, (.90, .88, .85))
            B.kasten(x - .19, B.h - .71, x + .19, B.h - .13, ((.62, .70, .74), (.80, .66, .66))[i])
            B.oval(x, B.h - .42, .125, .19, haar)
            B.kasten(x - .125, B.h - .60, x + .125, B.h - .42, haar)
            B.kasten(x - .035, B.h - .62, x + .035, B.h - .48, (.80, .60, .48))
            B.oval(x, B.h - .42, .075, .105, (.86, .67, .55))
            B.oval(x, B.h - .69, .15, .07, (.24, .22, .30))
        B.brett(.46, (.84, .82, .79))
        x = .07
        while x < B.w - .05:                                                         # Fläschchen und Tiegel
            f = [(.80, .30, .42), (.90, .88, .84), (.30, .24, .36), (.42, .62, .62)][B.r.integers(0, 4)]
            B.flasche(x, .46, B.r.uniform(.13, .24), .055, f, (.15, .14, .15))
            x += .082
        B.kasten(.05, .06, B.w - .05, .40, (.72, .66, .65))
        for i, x in enumerate(np.arange(.12, B.w - .26, .27)):                       # gefaltete Handtücher in Stapeln
            f = [(.72, .24, .34), (.88, .84, .80), (.34, .52, .56)][i % 3]
            for e in range(3 + i % 2):
                B.kasten(x, .075 + e * .062, x + .20, .130 + e * .062, tuple(np.array(f) * B.r.uniform(.85, 1.05)))

    def apo(B):
        B.raum((.52, .56, .54), (.80, .84, .80), [(B.w * .5, B.h, .7, (.12, .12, .10))])
        y = .12
        while y < B.h - .20:
            B.brett(y, (.90, .92, .90), .022)
            x = .05
            while x < B.w - .08:
                f = [(.88, .90, .90), (.16, .50, .34), (.24, .44, .68), (.90, .88, .78), (.80, .32, .22)][B.r.integers(0, 5)]
                bb, hh, m = B.r.uniform(.07, .13), B.r.uniform(.12, .22), B.r.integers(1, 4)
                for _ in range(m):
                    if x + bb > B.w - .04:
                        break
                    B.kasten(x, y, x + bb, y + hh, f)
                    B.kasten(x, y + hh * .55, x + bb, y + hh * .78, (.93, .94, .92) if sum(f) < 2.2 else (.20, .52, .38))
                    x += bb + .006
                x += .035
            y += .315
    return malbild(name, feld, {'markt': markt, 'cafe': cafe, 'salon': salon, 'apo': apo}[art], dichte=.9, glas=.28)


def feldmarken(b, h):
    """Zwei winzige Punkte am Fußboden und an der Decke: ein auf das Feld gedehntes Teil (rahmen=1) misst daran die Geschosshöhe. So passt das Fenster in jedes Geschoss"""
    for y in (0, h - .004):
        wq(b, -.002, y, .002, y + .004, .001, 'putzw')


def heben(b, dy):
    """Hebt ein um seine Fensterbank gezeichnetes Teil auf seine Höhe über dem Fußboden"""
    b.v = [(x, y + dy, z) for x, y, z in b.v]
    b.meta['loch'] = [(x, y + dy) for x, y in b.meta['loch']]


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
    K.farbton('gelb', (.74, .50, .03), rau=.55, schmutz=.35, var=.12, dichte=1.1)           # Gasleitung
    K.farbton('dunkel', (.03, .03, .035), rau=.8, schmutz=0, var=.05, dichte=.25)
    K.farbton('geraet', (.74, .74, .71), rau=.5, schmutz=.75, var=.08, dichte=.7)           # Klimagerät, Satellitenschüssel
    K.glas('glas')
    K.glas('klar', vorhang=0, farbe=(.045, .055, .065))                                    # Haustür: dunkler Flur dahinter statt Vorhang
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
    b.flaeche([(cx + r * math.cos(i * math.pi / 7), cy + r * math.sin(i * math.pi / 7), zf) for i in range(14)], 'dunkel')
    b.flaeche([(cx + .05 * math.cos(i * math.pi / 3), cy + .05 * math.sin(i * math.pi / 3), zf + .004) for i in range(6)], 'geraet')
    for s in (-1, 1):
        b.quader(x + s * w * .36 - .015, y - .03, z0, x + s * w * .36 + .015, y, zb + t, 'eisen', ohne='h')


def schuessel(b, c=(0., .05, .34), r=.33, az=28, el=24):
    """Satellitenschüssel am Wandhalter"""
    az, el = R(az), R(el)
    d = (math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el))
    e1 = (math.cos(az), 0, -math.sin(az))
    e2 = (d[1] * e1[2] - d[2] * e1[1], d[2] * e1[0] - d[0] * e1[2], d[0] * e1[1] - d[1] * e1[0])
    rand = [tuple(c[j] + r * (math.cos(t) * e1[j] + math.sin(t) * e2[j] * 1.08) for j in range(3)) for t in [i * math.pi / 6 for i in range(12)]]
    mitte = tuple(c[j] - .07 * d[j] for j in range(3))
    for i in range(12):
        p, q = rand[i], rand[(i + 1) % 12]
        b.flaeche([mitte, p, q], 'geraet')
        b.flaeche([mitte, q, p], 'alu')
    b.quader(c[0] - .02, c[1] - .14, 0, c[0] + .02, c[1] - .10, c[2] - .04, 'alu', ohne='h')
    b.quader(c[0] - .02, c[1] - .14, c[2] - .08, c[0] + .02, c[1], c[2] - .04, 'alu', ohne='uo')
    f = tuple(c[j] + .30 * d[j] - (.26 if j == 1 else 0) for j in range(3))
    b.quader(f[0] - .03, f[1] - .03, f[2] - .03, f[0] + .03, f[1] + .05, f[2] + .03, 'eisen')
    u = rand[9]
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
        b.viereck((0, y + r * math.sin(a0), z + r * math.cos(a0)), (2, y + r * math.sin(a0), z + r * math.cos(a0)), (2, y + r * math.sin(a1), z + r * math.cos(a1)), (0, y + r * math.sin(a1), z + r * math.cos(a1)), 'gelb',
                  [(o, i * .04), (o + 2, i * .04), (o + 2, i * .04 + .04), (o, i * .04 + .04)])
    b.quader(.96, y - .035, 0, 1.0, y + .035, z + .03, 'eisen', ohne='h')   # Halter


def kamin_kalk(b):
    """Gekalkter Kamin mit Ziegelkranz und zwei offenen, verrußten Tonrohren; eines trägt eine Blechkappe"""
    b.quader(-.30, -.8, -.25, .30, 1.25, .25, 'kalk', ohne='uo')
    b.quader(-.34, 1.25, -.29, .34, 1.38, .29, 'ziegel')
    for x in (-.14, .14):
        b.dreh([(.085, 1.38), (.078, 1.60)], x, 0, 7, 'topf')
        b.dreh([(.078, 1.60), (.098, 1.62), (.098, 1.69), (.070, 1.69), (.070, 1.56)], x, 0, 7, 'russ')
        b.flaeche([(x + .071 * math.sin(i * 2 * math.pi / 7), 1.565, .071 * math.cos(i * 2 * math.pi / 7)) for i in range(7)], 'russ')
    for i in range(3):                     # Blechkappe auf drei Beinchen
        w = i * 2 * math.pi / 3
        b.quader(.14 + .085 * math.sin(w) - .006, 1.68, .085 * math.cos(w) - .006, .14 + .085 * math.sin(w) + .006, 1.80, .085 * math.cos(w) + .006, 'blech', ohne='uo')
    b.dreh([(.15, 1.79), (.0, 1.88)], .14, 0, 7, 'blech')
    b.flaeche([(.14 + .15 * math.sin(-i * 2 * math.pi / 7), 1.79, .15 * math.cos(-i * 2 * math.pi / 7)) for i in range(7)], 'blech')


def antenne(b, hoch=2.7, schuessel_=0):
    """Fernsehantenne am Mast: Träger mit Querstäben, darunter ein zweiter kurzer; auf Wunsch eine Satellitenschüssel unten am Mast"""
    b.stab((0, -.5, 0), (0, hoch, 0), .035, 'alu')
    if schuessel_:
        schuessel(b, c=(0., .95, .24), r=.30, az=20, el=26)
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
            ton = {'akzent': (.12, .065, .035), 'wand': (.78, .70, .50)}.get(m['tint'])
            if ton and bs.inputs['Base Color'].links:   # Haus- und Akzentfarbe kommen sonst erst auf der Seite dazu
                t, von = m['mat'].node_tree, bs.inputs['Base Color'].links[0].from_socket
                mx = t.nodes.new('ShaderNodeMix')
                mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
                mx.inputs[0].default_value, mx.inputs[7].default_value = 1, (*ton, 1)
                t.links.new(von, mx.inputs[6])
                t.links.new(mx.outputs[2], bs.inputs['Base Color'])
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
    sc.view_settings.exposure = -1.9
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
        namen, jem, jet = {b.name for b in K.teile}, {}, {}
        ms = sorted(K.mats, key=lambda n: K.mats[n]['i'])
        for b in K.teile:                      # Fläche je Stoff und je Teil, gewichtet mit der Dichte: was frisst den Atlas?
            for idx, mi, _ in b.f:
                p = np.array([b.v[i] for i in idx])
                n = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), np.zeros(3))
                f = np.linalg.norm(n) / 2 * K.mats[ms[mi]].get('dichte', 1.) ** 2
                jem[ms[mi]] = jem.get(ms[mi], 0) + f
                jet[b.name] = jet.get(b.name, 0) + f
        zeig = lambda d: ' '.join('%s %.1f' % (n, f) for n, f in sorted(d.items(), key=lambda x: -x[1]))
        print('  Gewichtete Fläche %.1f m2 = etwa %.0f Punkte je Meter' % (sum(jem.values()), 2048 * math.sqrt(.55 / sum(jem.values()))))
        print('  Stoffe:', zeig(jem))
        print('  Teile:', zeig(jet))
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


# ====================================================================== Backlauf 1: Mietshaus
def altbau():
    neu('osteuropa')
    stoffe()
    K.foto('putzw', 'plastered_wall', 1.0, tint='wand', hell=.86, schmutz=.65, var=.08, streifen=.45, relief=.3, kante=.004, dichte=.6)     # Putz in der Hausfarbe: Laibungen
    K.foto('stuck', 'Plaster001', 2.0, hell=.72, farbe=(1., .97, .90), schmutz=.95, var=.12, streifen=.75, relief=.3, kante=.007, patina=.5, dichte=.85)   # weiß gestrichener Stuck, grau geworden
    K.foto('sockel', 'Concrete036', 2.0, hell=.20, farbe=(1., .97, .92), schmutz=.9, var=.2, streifen=.5, moos=.45, relief=.8, kante=.006, dichte=.7)
    K.foto('ziegel', 'Bricks085', 1.5, hoehe=.75, schmutz=.7, var=.12, streifen=.35, relief=1.2, kante=.004, dichte=.5)
    K.foto('kalk', 'Plaster003', 2.0, hell=.66, farbe=(1., .98, .94), schmutz=.8, var=.12, streifen=.6, relief=.8, kante=.006, dichte=.5)        # gekalkter Kamin
    K.farbton('topf', (.42, .17, .09), rau=.75, schmutz=.6, var=.15, dichte=.5)
    K.farbton('russ', (.035, .032, .03), rau=.95, schmutz=.2, var=.3, dichte=.4)
    K.farbton('stahl', (.17, .11, .085), rau=.5, schmutz=.6, var=.1, dichte=.6)                                                                  # nachträglich eingebaute Stahltür
    BR, HG_, HE_ = 2.8, 3.3, 3.8           # Feld und Geschosse, für die die gedehnten Fenster gezeichnet sind
    FELD = dict(rahmen=1, breite=BR)
    W, H, T, SI = 1.0, 1.52, .15, .78
    hoch = lambda L, y: [(px, py + y) for px, py in L]
    L = hoch(bogen('gerade', -W / 2, W / 2, 0, H), SI)
    GEW = [(.14, 0), (.14, .035), (.045, .035), (0, .010), (0, -T)]     # Stuckrahmen: 14 cm breit, läuft in die Laibung

    def sohle(b, w, y0, ueber=.19):
        """Stuckbank mit Blech"""
        b.profil([(0, y0 - .10), (.09, y0 - .10), (.11, y0 - .075), (.11, y0 - .012), (0, y0 + .012)], -w / 2 - ueber, w / 2 + ueber, 'stuck', enden=True)
        b.viereck((-w / 2, y0 + .012, 0), (w / 2, y0 + .012, 0), (w / 2, y0 + .03, -T), (-w / 2, y0 + .03, -T), 'blech')

    # ---------- Obergeschoss, Familie Stuck: Rahmen mit Ohren, Schlussstein, Verdachung, Bank auf Konsolen ----------
    def stuckfenster(name, neues, **meta):
        b = K.teil(name, 'og', loch=L, familie='stuck', **FELD, **meta)
        feldmarken(b, HG_)
        b.zug(GEW, L[1:] + L[:1], 'stuck', zu=False)
        yo = SI + H
        for s in (-1, 1):                  # Ohren an den oberen Ecken
            x = s * (W / 2 + .14)
            b.quader(min(x, x + s * .05), yo - .12, 0, max(x, x + s * .05), yo + .14, .035, 'stuck', ohne='h')
        sohle(b, W, SI)
        for s in (-1, 1):
            x = s * (W / 2 + .07)
            b.quader(x - .05, SI - .26, 0, x + .05, SI - .10, .07, 'stuck', ohne='ho')
        y = yo + .16
        b.profil([(0, y), (.03, y), (.03, y + .03), (.09, y + .055), (.13, y + .065), (.13, y + .085), (0, y + .10)], -W / 2 - .22, W / 2 + .22, 'stuck', enden=True)
        b.quader(-.06, yo, .035, .06, yo + .16, .07, 'stuck', ohne='h')     # Schlussstein
        if neues:
            b.fenster(L, T, 'pvc', 'glas', nx=2, ny=1, rb=.075)
        else:
            tfenster(b, L, T, 'lack')
        return b
    stuckfenster('og_stuck_a', False, gewicht=4)
    stuckfenster('og_stuck_neu', True, gewicht=1.8)

    # ---------- Familie Schlicht: nur Laibung und Steinbank; altes Sprossenfenster, neues, neues mit Klimagerät ----------
    W2, H2, S2 = .98, 1.48, .84
    L2 = hoch(bogen('gerade', -W2 / 2, W2 / 2, 0, H2), S2)
    for name, neues, gewicht in (('og_schlicht_a', False, 4), ('og_schlicht_neu', True, 1.6), ('og_schlicht_klima', True, .55)):
        b = K.teil(name, 'og', loch=L2, gewicht=gewicht, familie='schlicht', **FELD)
        feldmarken(b, HG_)
        b.laibung(L2, T, 'putzw')
        bank(b, -W2 / 2, W2 / 2, T, y=S2, aus=.07, dick=.07, ueber=.08, mat='stein')
        if neues:
            b.fenster(L2, T, 'pvc', 'glas', nx=2, ny=1, rb=.075)
        else:
            b.fenster(L2, T, 'rahmen', 'glas', nx=2, ny=3, rb=.06, sb=.028)
        if name == 'og_schlicht_klima':
            klima(b, .08, .17)
            b.stab((-.36, .02, .02), (-.36, .24, .02), .02, 'pvc')          # Wasserschlauch

    # ---------- Familie Bogen: Stichbogen mit Stuckband und Schlussstein (Ziegelhäuser, Gründerzeit) ----------
    HB, ST = 1.36, .20
    LB = hoch(bogen('segment', -W / 2, W / 2, 0, HB, ST, n=6), SI)
    b = K.teil('og_bogen', 'og', loch=LB, gewicht=3, familie='bogen', **FELD)
    feldmarken(b, HG_)
    b.zug([(.13, 0), (.13, .03), (0, .03), (0, -T)], LB[1:] + LB[:1], 'stuck', zu=False)
    sohle(b, W, SI, .15)
    b.quader(-.07, SI + HB + ST - .02, .03, .07, SI + HB + ST + .19, .065, 'stuck', ohne='h')
    b.fenster(LB, T, 'lack', 'glas', nx=1, ny=1, rb=.062)
    b.quader(-W / 2 + .062, SI + 1.0, -T - .03, W / 2 - .062, SI + 1.08, -T + .02, 'lack', ohne='hlr')
    b.quader(-.04, SI + .062, -T - .03, .04, SI + 1.0, -T + .008, 'lack', ohne='hou')

    # ---------- Edles Fenster fürs erste Obergeschoss: Rahmen, Konsolen, Segmentgiebel ----------
    HE = 1.50
    LE = hoch(bogen('gerade', -W / 2, W / 2, 0, HE), SI)
    b = K.teil('og_edel', 'og', loch=LE, gewicht=1, edel=1, **FELD)
    feldmarken(b, HG_)
    b.zug(GEW, LE[1:] + LE[:1], 'stuck', zu=False)
    sohle(b, W, SI)
    b.zug([(0, 0), (0, .022), (-.045, .022), (-.045, 0)], rechteck(-W / 2 + .04, SI - .48, W / 2 - .04, SI - .13), 'stuck')   # Brüstungsfeld
    hw, y0 = W / 2 + .20, SI + HE + .15
    for s in (-1, 1):                      # Konsolen
        x = s * (hw - .07)
        b.quader(x - .045, y0 - .16, .035, x + .045, y0, .10, 'stuck', ohne='ho')
    rad = (hw * hw + .16 * .16) / (2 * .16)
    w0 = math.asin(hw / rad)
    bog = [(rad * math.sin(t), y0 + .16 - rad + rad * math.cos(t)) for t in np.linspace(w0, -w0, 9)]
    b.zug([(.055, 0), (.055, .13), (0, .115), (0, 0)], bog, 'stuck', zu=False)
    b.flaeche([(hw, y0, .07)] + [(x, y, .07) for x, y in bog[1:-1]] + [(-hw, y0, .07)], 'stuck')   # Giebelfeld
    for x, y in (bog[0], bog[-1]):         # Stirnseiten des Bogens
        q = [(x, y, 0), (x, y, .115), (x + (.012 if x > 0 else -.012), y + .054, .13), (x + (.012 if x > 0 else -.012), y + .054, 0)]
        b.flaeche(q if x < 0 else q[::-1], 'stuck')
    b.profil([(0, y0 - .03), (.12, y0 - .03), (.14, y0 - .01), (.14, y0 + .02), (0, y0 + .03)], -hw - .03, hw + .03, 'stuck', enden=True)
    tfenster(b, LE, T, 'lack')

    # ---------- Balkonachse: Fenstertür, dünne Platte auf Eisenkonsolen, Schmiedegitter ----------
    WT, HT = .95, 2.20
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    b = K.teil('og_balkon', 'og', loch=LT, sitz=.08, gewicht=1, balkon=1)
    b.flachbis = .05                       # im flachen Bild nur die Fenstertür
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
    for y in (BO + .04, BO + .30):         # unterer Holm dicht über der Platte: kein Lichtschlitz
        b.quader(-BX + .02, y, GZ - .01, BX - .02, y + .022, GZ + .01, 'eisen', ohne='lr')
    for s in (-1, 1):
        x = s * (BX - .04)
        b.quader(x - .02, GH - .035, .0, x + .02, GH, GZ - .02, 'eisen', ohne='hv')
        b.quader(x - .018, BO, GZ - .018, x + .018, GH - .035, GZ + .018, 'eisen', ohne='ou')
        for i in range(1, 6):
            z = i * (GZ - .02) / 6
            q = [(x, BO, z - .012), (x, BO, z + .012), (x, GH - .035, z + .012), (x, GH - .035, z - .012)]
            b.flaeche(q[::-1], 'eisen')
            b.flaeche(q, 'eisen')
    n = 15
    for i in range(1, n):                  # Stäbe vorn; jeder dritte trägt unten einen Ring
        x = -BX + .04 + i * (2 * BX - .08) / n
        q = [(x - .012, BO, GZ), (x + .012, BO, GZ), (x + .012, GH - .035, GZ), (x - .012, GH - .035, GZ)]
        b.flaeche(q, 'eisen')
        b.flaeche(q[::-1], 'eisen')
        if i % 3 == 1:
            r = [(x + .07 + .055 * math.cos(t), BO + .185 + .085 * math.sin(t), GZ) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
            ri = [(x + .07 + .035 * math.cos(t), BO + .185 + .065 * math.sin(t), GZ) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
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

    # ---------- Erdgeschoss: drei Fenster im Hochparterre (gerades Gitter, Sonnengitter, ohne Gitter) ----------
    WF, HF, SF = 1.0, 1.5, 1.22
    LF = hoch(bogen('gerade', -WF / 2, WF / 2, 0, HF), SF)
    for name, gewicht in (('eg_fenster', 2.4), ('eg_fenster_sonne', 2.2), ('eg_fenster_frei', 1.8)):
        b = K.teil(name, 'eg', art='fenster', loch=LF, sitz=SF, gewicht=gewicht, boden=1, **FELD)      # sitz: nur damit der Sockel unter dem Fenster durchläuft
        feldmarken(b, HE_)
        if name == 'eg_fenster_sonne':
            b.laibung(LF, T, 'putzw')
            bank(b, -WF / 2, WF / 2, T, y=SF, aus=.06)
            b.fenster(LF, T, 'pvc', 'glas', nx=2, ny=1, rb=.075)
            zs, d, my = -.03, .016, SF + .05                  # Gitter "Sonne": Strahlen aus der Mitte unten
            for a0 in np.linspace(math.radians(14), math.radians(166), 9):
                c, s_ = math.cos(a0), math.sin(a0)
                lg = min((WF / 2 - .02) / max(abs(c), 1e-6), (HF - .08) / s_)
                p0, p1 = (.17 * c, my + .17 * s_), (lg * c, my + lg * s_)
                nx_, ny_ = -s_ * d / 2, c * d / 2
                b.flaeche([(p0[0] - nx_, p0[1] - ny_, zs), (p1[0] - nx_, p1[1] - ny_, zs), (p1[0] + nx_, p1[1] + ny_, zs), (p0[0] + nx_, p0[1] + ny_, zs)], 'eisen')
            for r in (.17, .44):
                tt = np.linspace(0, math.pi, 13)
                for t0_, t1_ in zip(tt, tt[1:]):
                    b.flaeche([((r + e) * math.cos(t), my + (r + e) * math.sin(t), zs + .004) for t, e in ((t0_, 0), (t0_, .018), (t1_, .018), (t1_, 0))], 'eisen')
            for xa, ya, xb, yb in ((-WF / 2 + .01, SF + .03, WF / 2 - .01, SF + .05), (-WF / 2 + .01, SF + HF - .03, WF / 2 - .01, SF + HF - .01), (-WF / 2 + .01, SF + .03, -WF / 2 + .03, SF + HF - .01), (WF / 2 - .03, SF + .03, WF / 2 - .01, SF + HF - .01)):
                b.quader(xa, ya, zs - .01, xb, yb, zs + .01, 'eisen', ohne='h')
        else:
            b.zug([(.12, 0), (.12, .03), (0, .03), (0, -T)], LF[1:] + LF[:1], 'stuck', zu=False)
            sohle(b, WF, SF, .15)
            if name == 'eg_fenster':
                tfenster(b, LF, T, 'lack')
                b.gitter(-WF / 2, SF + .02, WF / 2, SF + HF, -.04, 5, 3, 'eisen', d=.02)
            else:
                b.fenster(LF, T, 'rahmen', 'glas', nx=2, ny=2, rb=.06, sb=.05)

    # ---------- Vier Haustüren. Stufen und Schilder bleiben innerhalb des Rahmens: dort endet der Sockel ----------
    def nummer(b, x, y, z, zahl):
        f = (x - .10, y - .068, x + .10, y + .068)
        b.quader(f[0], f[1], z, f[2], f[3], z + .012, schild('nummer_' + zahl, f, (.03, .10, .36), (.80, .80, .78), [(zahl, x, y, .085, 0, .16)], schmutz=.3, ppm=900), ohne='h')

    def fuellungen(b, x0, x1, felder, z, mat='tuer'):
        for ya, yb in felder:
            b.quader(x0, ya, z, x1, yb, z + .018, mat, ohne='h')

    WU, HU, YK = 1.25, 2.55, 2.05          # hohe Tür: zwei Flügel mit Füllungen, Oberlicht, Stuckrahmen
    LU = bogen('gerade', -WU / 2, WU / 2, 0, HU)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LU, sitz=.14, gewicht=2, boden=1, ab=3)
    b.flachbis = .10
    b.zug([(.15, 0), (.15, .04), (.05, .04), (0, .010), (0, -.22)], LU[1:] + LU[:1], 'stuck', zu=False)
    b.scheibe(rechteck(-WU / 2, 0, WU / 2, YK), -.20, 'tuer')
    b.scheibe(rechteck(-WU / 2, YK, WU / 2, HU), -.21, 'glas')
    b.quader(-WU / 2, YK - .05, -.20, WU / 2, YK + .05, -.15, 'tuer', ohne='hlr')
    b.quader(-.03, 0, -.20, .03, YK - .05, -.175, 'tuer', ohne='hou')
    for x0, x1 in ((-WU / 2 + .09, -.10), (.10, WU / 2 - .09)):
        fuellungen(b, x0, x1, ((.16, .80), (.94, YK - .16)), -.20)
    for x in (-.21, .21):
        b.quader(x - .014, YK + .05, -.21, x + .014, HU, -.195, 'tuer', ohne='hou')
    b.quader(.05, .98, -.20, .075, 1.10, -.13, 'eisen', ohne='h')
    b.viereck((-WU / 2, .003, 0), (WU / 2, .003, 0), (WU / 2, .003, -.20), (-WU / 2, .003, -.20), 'stein')
    b.quader(-WU / 2 - .14, -.14, 0, WU / 2 + .14, 0, .34, 'stein', ohne='hu')
    b.quader(-.07, HU + .02, .04, .07, HU + .18, .085, 'stuck', ohne='h')
    nummer(b, 0, YK + .25, -.205, '14')

    WR, HR, SR = 1.30, 1.98, .46           # Bogentür: Fächer-Oberlicht, Bretterflügel mit Rauten
    LR = bogen('segment', -WR / 2, WR / 2, 0, HR, SR, n=10)
    b = K.teil('eg_tuer_bogen', 'eg', art='tuer', loch=LR, sitz=.14, gewicht=1.6, boden=1, ab=3)
    b.flachbis = .10
    b.zug([(.16, 0), (.16, .035), (.05, .055), (0, .02), (0, -.22)], LR[1:] + LR[:1], 'stuck', zu=False)
    b.scheibe(rechteck(-WR / 2, 0, WR / 2, HR), -.20, 'tuer')
    b.scheibe([(x, y) for x, y in LR if y >= HR - .001], -.21, 'glas')
    b.quader(-WR / 2, HR - .05, -.20, WR / 2, HR + .05, -.14, 'tuer', ohne='hlr')
    b.quader(-.035, 0, -.20, .035, HR - .05, -.17, 'tuer', ohne='hou')
    for a0 in (52, 90, 128):               # Strahlen im Oberlicht
        c, s_ = math.cos(math.radians(a0)), math.sin(math.radians(a0))
        q = [(-.012 * s_, HR + .05 + .012 * c), (.012 * s_, HR + .05 - .012 * c), (.50 * c + .012 * s_, HR + .02 + .44 * s_ - .012 * c), (.50 * c - .012 * s_, HR + .02 + .44 * s_ + .012 * c)]
        b.flaeche([(x, y, -.195) for x, y in q], 'tuer')
    for s in (-1, 1):
        cx = s * .335
        for cy, hh in ((.42, .28), (1.36, .44)):
            prisma(b, [(cx, cy - hh), (cx + .20, cy), (cx, cy + hh), (cx - .20, cy)], -.20, -.18, 'tuer')
    b.quader(.06, .90, -.20, .085, 1.04, -.13, 'eisen', ohne='h')
    b.viereck((-WR / 2, .003, 0), (WR / 2, .003, 0), (WR / 2, .003, -.20), (-WR / 2, .003, -.20), 'stein')
    b.quader(-WR / 2 - .15, -.14, 0, WR / 2 + .15, 0, .34, 'stein', ohne='hu')
    b.quader(-.08, HR + SR - .01, .035, .08, HR + SR + .19, .10, 'stuck', ohne='h')

    WQ, HQ = 1.18, 2.02                    # niedrige zweiflüglige Tür mit verglasten oberen Füllungen: passt auch in flache Erdgeschosse
    LQ = bogen('gerade', -WQ / 2, WQ / 2, 0, HQ)
    b = K.teil('eg_tuer_alt', 'eg', art='tuer', loch=LQ, sitz=.08, gewicht=1.5, boden=1)
    b.flachbis = .10
    b.zug([(.13, 0), (.13, .03), (0, .03), (0, -.18)], LQ[1:] + LQ[:1], 'stuck', zu=False)
    b.scheibe(LQ, -.17, 'tuer')
    b.quader(-.03, 0, -.17, .03, HQ, -.145, 'tuer', ohne='hou')
    for s in (-1, 1):
        x0, x1 = sorted((s * .09, s * (WQ / 2 - .08)))
        fuellungen(b, x0, x1, ((.14, .78),), -.17)
        b.scheibe(rechteck(x0 + .02, 1.02, x1 - .02, HQ - .16), -.163, 'glas')
        for y in (1.36, 1.68):
            b.quader(x0 + .02, y - .012, -.165, x1 - .02, y + .012, -.152, 'tuer', ohne='hlr')
    b.quader(.05, .90, -.17, .075, 1.03, -.10, 'eisen', ohne='h')
    b.viereck((-WQ / 2, .003, 0), (WQ / 2, .003, 0), (WQ / 2, .003, -.17), (-WQ / 2, .003, -.17), 'stein')
    b.quader(-WQ / 2 - .12, -.08, 0, WQ / 2 + .12, 0, .30, 'stein', ohne='hu')
    nummer(b, 0, HQ + .07, .03, '27')

    WZ, HZ = 1.02, 2.06                    # Stahltür mit Klingelanlage unter kleinem Blechdach
    LZ = bogen('gerade', -WZ / 2, WZ / 2, 0, HZ)
    b = K.teil('eg_tuer_stahl', 'eg', art='tuer', loch=LZ, sitz=.06, gewicht=1.1, boden=1)
    b.flachbis = .10
    b.laibung(LZ, .12, 'stuck', unten=False)
    b.scheibe(LZ, -.11, 'stahl')
    b.zug([(0, -.11), (0, -.085), (-.06, -.085), (-.06, -.105)], LZ[1:] + LZ[:1], 'stahl', zu=False)
    fuellungen(b, -.34, .34, ((.22, .92), (1.10, 1.86)), -.11, 'stahl')
    b.quader(.36, .95, -.11, .385, 1.15, -.04, 'alu', ohne='h')
    b.quader(-WZ / 2 - .115, 1.22, 0, -WZ / 2 - .015, 1.42, .02, 'alu', ohne='h')     # Klingelanlage
    b.viereck((-WZ / 2, .003, 0), (WZ / 2, .003, 0), (WZ / 2, .003, -.11), (-WZ / 2, .003, -.11), 'stein')
    b.quader(-WZ / 2 - .1, -.06, 0, WZ / 2 + .1, 0, .30, 'stein', ohne='hu')
    for sg in (1, -1):
        q = [(-WZ / 2 - .12, HZ + .05, .55), (WZ / 2 + .12, HZ + .05, .55), (WZ / 2 + .12, HZ + .20, 0), (-WZ / 2 - .12, HZ + .20, 0)]
        b.flaeche(q if sg > 0 else [(x, y - .012, z) for x, y, z in q[::-1]], 'blech')
    b.viereck((-WZ / 2 - .12, HZ + .01, .55), (WZ / 2 + .12, HZ + .01, .55), (WZ / 2 + .12, HZ + .05, .55), (-WZ / 2 - .12, HZ + .05, .55), 'blech')
    for s in (-1, 1):
        x = s * (WZ / 2 + .06)
        q = [(x, HZ - .16, 0), (x, HZ + .04, .48), (x, HZ + .075, .48), (x, HZ - .12, 0)]
        b.flaeche(q, 'eisen')
        b.flaeche(q[::-1], 'eisen')

    WP, HP, SP = 2.1, 2.10, .50            # Hoftor (brama): Stichbogen, zwei Holzflügel mit Schlupftür, Radabweiser aus Stein
    LP = bogen('segment', -WP / 2, WP / 2, 0, HP, SP, n=8)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LP, sitz=.03, gewicht=.6, boden=1, breit=1)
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

    # ---------- Vier Läden mit Auslage: Lebensmittel und Café mit Holzfront, Friseur und Apotheke mit neuer Front ----------
    WS, HS = 1.95, 2.72                    # das Schild sitzt oben in der Öffnung, darunter Schaufenster und Tür
    LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)

    def zeiten(b, name, m, y, z, text='8-20'):
        f = (m - .13, y - .07, m + .13, y + .07)
        wq(b, *f, z, schild('zeit_' + name, f, (.80, .80, .76), (.07, .08, .10), [(text, m, y, .075, 0, .17)], schmutz=.2, dichte=1.1, ppm=500))

    def holzladen(name, art, text, grund, farbe, **meta):
        """Alte Holzfront in der Akzentfarbe, gemaltes Schild"""
        b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.12, boden=1, breit=1, **meta)
        b.flachbis = .12
        b.laibung(LS, .18, 'stuck', unten=False)
        YS, YB, XT, Z = .55, 2.16, .22, -.14
        F = (-WS / 2, YS, XT, YB)
        ware = art + '_' + K.name
        if ware not in K.mats:
            auslage(ware, art, F)
        b.quader(-WS / 2, 0, -.18, XT, YS, Z + .03, 'tuer', ohne='hlru')
        wq(b, *F, Z, ware)
        b.scheibe(rechteck(XT, 0, WS / 2, YB), Z - .02, 'tuer')
        T = (XT + .14, 1.0, WS / 2 - .14, YB - .14)
        b.scheibe(rechteck(*T), Z - .012, tuerblick('blick_holz_' + K.name, T, .5))
        for x0, x1, yu in ((-WS / 2, -WS / 2 + .07, YS), (XT - .04, XT + .04, 0), (WS / 2 - .07, WS / 2, 0), ((XT - WS / 2) / 2 - .025, (XT - WS / 2) / 2 + .025, YS)):
            b.quader(x0, yu, Z, x1, YB, Z + .05, 'lack', ohne='hou')
        b.quader(-WS / 2 + .07, YS, Z, XT - .04, YS + .06, Z + .07, 'lack', ohne='hlr')
        b.quader(-WS / 2, YB, -.18, WS / 2, YB + .07, Z + .06, 'lack', ohne='hlr')
        sm = schild('schild_' + name, (-WS / 2, YB + .07, WS / 2, HS), grund, farbe, [(text, 0, (YB + .07 + HS) / 2, .27, 0, .13)])
        b.quader(-WS / 2, YB + .07, -.18, WS / 2, HS, .012, sm, ohne='hlro')
        b.quader(XT + .09, 1.0, Z - .02, XT + .115, 1.22, Z + .05, 'eisen', ohne='h')
        b.viereck((XT, .003, 0), (WS / 2, .003, 0), (WS / 2, .003, Z - .02), (XT, .003, Z - .02), 'stein')
        b.quader(XT - .1, -.12, 0, WS / 2, 0, .32, 'stein', ohne='hu')
        b.quader(-WS / 2, -.12, 0, XT - .1, 0, .04, 'sockel', ohne='hur')
        zeiten(b, name, XT + .375, 1.12, Z - .006)

    def neuladen(name, art, text, grund, farbe, **meta):
        """Neue Front aus weißem Kunststoff mit Leuchtkasten"""
        b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.12, boden=1, breit=1, **meta)
        b.flachbis = .12
        b.laibung(LS, .16, 'stuck', unten=False)
        YS, YB, XT, Z = .40, 2.14, -.16, -.12
        F = (XT, YS, WS / 2, YB)
        ware = art + '_' + K.name
        if ware not in K.mats:
            auslage(ware, art, F)
        b.quader(XT, 0, -.16, WS / 2, YS, Z + .02, 'pvc', ohne='hlru')
        wq(b, *F, Z, ware)
        T = (-WS / 2, 0, XT, YB)
        b.scheibe(rechteck(*T), Z, tuerblick('blick_neu_' + K.name, T, 1.35))
        for x0, x1, yu in ((-WS / 2, -WS / 2 + .06, 0), (XT - .035, XT + .035, 0), (WS / 2 - .06, WS / 2, YS), (.39, .44, YS)):
            b.quader(x0, yu, Z, x1, YB, Z + .045, 'pvc', ohne='hou')
        b.quader(-WS / 2 + .06, .0, Z, XT - .035, .10, Z + .04, 'pvc', ohne='hlr')
        b.quader(XT + .035, YS, Z, WS / 2 - .06, YS + .05, Z + .05, 'pvc', ohne='hlr')
        b.quader(-WS / 2, YB, -.16, WS / 2, YB + .06, Z + .045, 'pvc', ohne='hlr')
        ym = (YB + .06 + HS) / 2
        zeilen = [(text, .16, ym, .25, 0, .14), ('+', -WS / 2 + .20, ym, .34, 0, .3)] if art == 'apo' else [(text, 0, ym, .27, 0, .13)]
        sm = schild('schild_' + name, (-WS / 2, YB + .06, WS / 2, HS), grund, farbe, zeilen)
        b.quader(-WS / 2, YB + .06, -.16, WS / 2, HS, .09, sm, ohne='h')
        b.quader(XT - .12, .95, Z, XT - .095, 1.25, Z + .06, 'alu', ohne='h')
        b.viereck((-WS / 2, .003, 0), (XT, .003, 0), (XT, .003, Z), (-WS / 2, .003, Z), 'stein')
        b.quader(-WS / 2, -.12, 0, XT + .1, 0, .32, 'stein', ohne='hu')
        b.quader(XT + .1, -.12, 0, WS / 2, 0, .04, 'sockel', ohne='hul')
        zeiten(b, name, (XT - WS / 2) / 2, 1.42, Z + .006, '0-24' if art == 'apo' else '8-20')
    for nach, texte in (('', ('MARKET', 'CAFE', 'SALON', '24 H')), ('_k', ('МАРКЕТ', 'КАФЕ', 'САЛОН', 'АПТЕКА'))):
        holzladen('eg_laden_markt' + nach, 'markt', texte[0], (.62, .58, .46), (.32, .05, .04), gewicht=.8)
        holzladen('eg_laden_cafe' + nach, 'cafe', texte[1], (.045, .10, .075), (.78, .70, .50), gewicht=.8)
        neuladen('eg_laden_salon' + nach, 'salon', texte[2], (.36, .07, .17), (.86, .82, .76), gewicht=.7)
        neuladen('eg_laden_apo' + nach, 'apo', texte[3], (.80, .82, .78), (.03, .30, .12), gewicht=.6)

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=1.2)   # Stuckgesims mit Zahnschnitt; die Oberseite folgt der Dachuntersicht (27 Grad, 35 cm Überstand). Rinne und Bogen zum Fallrohr zeichnet das Haussystem
    b.profil([(0, -.50), (.03, -.50), (.03, -.44), (.09, -.38), (.09, -.33), (.18, -.25), (.30, -.21), (.32, -.19), (.32, -.155)], 0, 1.2, 'stuck')
    for i in range(5):
        x = .07 + i * .24
        b.quader(x, -.33, .09, x + .10, -.265, .17, 'stuck', ohne='ho')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # dunkel gestrichener Putzsockel, unten grün
    b.profil([(0, 0), (.04, 0), (.04, .52), (.02, .56), (0, .56)], 0, 2.0, 'sockel')
    b = K.teil('band', 'band', breite=2.0)                # Gurtgesims über dem Erdgeschoss
    b.profil([(0, -.09), (.03, -.09), (.05, -.06), (.05, .0), (.09, .03), (.09, .055), (0, .09)], 0, 2.0, 'stuck')
    b = K.teil('ecke_quader', 'ecke', familien=['stuck'])   # Eckquader aus Stuck an den reichen Häusern: abwechselnd lange und kurze Steine
    for i in range(8):
        w, y = (.46, .34)[i % 2], i * .4125
        b.quader(-.23, y + .012, 0, -.23 + w, y + .4005, .035, 'stuck', ohne='h')
    gasrohr(.35)

    # ---------- Dach ----------
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg')     # gekalkter Kamin mit Ziegelkranz und zwei Tonrohren
    kamin_kalk(b)
    b = K.teil('dach_kamin_b', 'dach', art='kamin', gewicht=2, nur='schraeg')   # langer Ziegelkamin mit mehreren Zügen und Blechhaube
    b.quader(-.62, -.8, -.22, .62, .93, .22, 'ziegel', ohne='uo')
    b.quader(-.625, .93, -.225, .625, 1.05, .225, 'russ', ohne='uo')
    b.quader(-.66, 1.05, -.26, .66, 1.12, .26, 'stein')
    for x in (-.4, 0, .4):
        b.viereck((x - .12, 1.123, .13), (x + .12, 1.123, .13), (x + .12, 1.123, -.13), (x - .12, 1.123, -.13), 'russ')
    b.viereck((-.7, 1.26, .30), (.7, 1.26, .30), (.7, 1.42, 0), (-.7, 1.42, 0), 'blech')
    b.viereck((.7, 1.26, -.30), (-.7, 1.26, -.30), (-.7, 1.42, 0), (.7, 1.42, 0), 'blech')
    b.viereck((.7, 1.26, .30), (-.7, 1.26, .30), (-.7, 1.42, 0), (.7, 1.42, 0), 'blech')
    b.viereck((-.7, 1.26, -.30), (.7, 1.26, -.30), (.7, 1.42, 0), (-.7, 1.42, 0), 'blech')
    for x in (-.64, .64):
        b.quader(x - .015, 1.12, -.015, x + .015, 1.42, .015, 'blech', ohne='uo')
    b = K.teil('dach_antenne', 'dach', art='antenne', gewicht=1.5)
    antenne(b, schuessel_=1)               # die Satellitenschüssel sitzt am Antennenmast statt auf der Schaufassade

    b = K.teil('anbau_fallrohr', 'anbau', platz='rand', dehnen=1, anteil=.45)   # Fallrohr aus Blech, wird auf die Wandhöhe gedehnt; den Bogen zur Rinne setzt das Haussystem an
    b.dreh([(.05, 0), (.05, 3.0)], 0, .075, 6, 'blech')
    for y in (.5, 1.6, 2.6):
        b.quader(-.062, y, 0, .062, y + .012, .135, 'blech', ohne='h')

    # ---------- Kachelbare Flächen ----------
    putzkachel('putz')
    kachel('schaden', 'schaden', 'damaged_plaster', 1.85, nn=512)                    # unter abgeplatzter Farbe: alter grauer Putz, stellenweise der Ziegel
    kachel('ziegel', 'ziegel', 'Bricks085', 2.4, doppelt=True, nn=1024)              # Ziegelhäuser ohne Putz
    blechdach('dach', 'blech')

    # ---------- Regeln ----------
    pastell = ['#d9b3a4', '#b7c4ac', '#dccb98', '#b3c0cb', '#e0d6bf', '#cfa28c', '#c6cfbf', '#cbb58c', '#dcc4ba', '#c4c6c2', '#d2b77e', '#a9b9ae', '#e4dccb', '#c69a86', '#bcc7cd']
    alt = {
        'feld': [2.55, 3.05], 'geschoss': HG_, 'erdgeschoss': HE_, 'rand': .8,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'schaden', 'abplatzen': .24, 'feucht': .6, 'algen': .25, 'flecken': .5, 'laufspuren': .6, 'gewicht': 5, 'eg': 'unten', 'egAnteil': .45},
        'waende': [{'name': 'ziegel', 'kachel': 'ziegel', 'abplatzen': -.6, 'feucht': .6, 'algen': .3, 'flecken': .5, 'gewicht': 1.1, 'familien': ['schlicht', 'bogen'], 'farben': ['#ffffff', '#f0e2da', '#e2dcd4', '#d8c8bc']},
                   {'name': 'unten', 'kachel': 'putz', 'mauer': 'schaden', 'nur': 'eg', 'abplatzen': .32, 'feucht': .7, 'algen': .35, 'flecken': .55, 'laufspuren': .6, 'farben': ['#8d8a82', '#a39f94', '#b5ac98', '#7f8588', '#9c8f7c', '#c4bba8', '#a8998a']}],
        'farben': {'wand': pastell, 'akzent': ['#5a3a26', '#6e4a30', '#3f5a40', '#7a3028', '#d9d2bf', '#44505a', '#8a6a42', '#e4dfd0']},
        'dach': {'form': 'walm', 'formen': [['walm', 2], ['sattel', 3]], 'neigung': 27, 'ueberstand': .35, 'kachel': 'dach', 'blech': 1, 'rand': '#8b8d8c', 'unten': '#b3aea2', 'farbe': '#a8a8a6', 'farben': ['#b4543c', '#a34c38', '#8c9086', '#b9bbbb', '#96664c', '#7f9478', '#c4c6c6', '#a85a40'], 'kamine': 1.7},
        'haus': {'breite': [9, 18], 'traufsprung': 1.6}, 'balkon': .5, 'balkonGeschosse': [1, 2, 3], 'edel': .3, 'band': .55, 'baender': 'eg', 'dg': .3, 'krone': 0, 'symmetrie': .5,
        'tueren': {'abstand': 14, 'mitte': .4, 'wand': 2.6}, 'hof': {'fenster': .75}, 'brandwand': {'farbe': '#a8a39a'},
    }
    gemeinsam = ['og_stuck_a', 'og_stuck_neu', 'og_schlicht_a', 'og_schlicht_neu', 'og_schlicht_klima', 'og_bogen', 'og_edel', 'og_balkon', 'dg_a', 'eg_fenster', 'eg_fenster_sonne', 'eg_fenster_frei',
                 'eg_tuer', 'eg_tuer_bogen', 'eg_tuer_alt', 'eg_tuer_stahl', 'eg_tor']
    rest = ['sims', 'sockel', 'band', 'ecke_quader', 'lauf_gas', 'dach_kamin', 'dach_kamin_b', 'dach_antenne', 'anbau_fallrohr']
    laeden = ['eg_laden_markt', 'eg_laden_cafe', 'eg_laden_salon', 'eg_laden_apo']
    schluss([
        ('osteuropa', gemeinsam + laeden + rest, alt, ['putz', 'schaden', 'ziegel', 'dach']),
        ('osteuropa_kyr', gemeinsam + [n_ + '_k' for n_ in laeden] + rest, alt, ['putz', 'schaden', 'ziegel', 'dach']),
    ])


# ====================================================================== Backlauf 2: Holzdorf und Balkan-Altstadt
def land():
    neu('osteuropa_dorf')
    stoffe()
    K.foto('putzw', 'plastered_wall', 1.0, tint='wand', hell=.86, schmutz=.6, var=.08, streifen=.4, relief=.3, kante=.004, dichte=.6)
    K.foto('sockel', 'Concrete036', 2.0, hell=.30, farbe=(1., .97, .92), schmutz=.9, var=.2, streifen=.5, moos=.45, relief=.8, kante=.006, dichte=.6)
    K.foto('stamm', 'rough_wood', .8, tint='wand', hell=.50, schmutz=.7, var=.2, relief=1., kante=.01, rau_fest=.85, dichte=.7)     # Stirnholz der Blockbalken in der Hausfarbe
    K.foto('stuck', 'Plaster001', 2.0, hell=.74, farbe=(1., .98, .93), schmutz=.8, var=.1, streifen=.55, relief=.3, kante=.007, patina=.3, dichte=.85)
    K.foto('ziegel', 'Bricks085', 1.5, hoehe=.75, schmutz=.7, var=.12, streifen=.35, relief=1.2, kante=.004, dichte=.5)
    K.foto('kalk', 'Plaster003', 2.0, hell=.70, farbe=(1., .985, .95), schmutz=.8, var=.12, streifen=.6, relief=.8, kante=.006, dichte=.5)
    K.foto('zaun', 'wood_planks_grey', 1.5, schmutz=.5, var=.14, streifen=.3, moos=.3, relief=.8, kante=.004, dichte=.6)
    K.foto('stufe', 'wood_planks_grey', 1.5, hell=.34, schmutz=.5, var=.16, streifen=0, relief=.8, kante=.006, dichte=.6)       # ausgetretene Holzstufen, ohne Moos
    K.foto('balk', 'Wood051', .9, tint='akzent', hell=.62, schmutz=.6, var=.22, streifen=.35, relief=.9, kante=.008, rau_fest=.75, dichte=.8)     # dunkles Balkenholz
    K.foto('bohlen', 'weathered_planks', 1.6, tint='akzent', hell=.66, schmutz=.6, var=.2, streifen=.35, relief=1., kante=.005, rau_fest=.75, dichte=.8)   # Bohlentor, Läden, Traufschalung
    K.foto('gewaende', 'Concrete036', 1.8, hell=.36, farbe=(1., .94, .82), schmutz=.85, var=.18, streifen=.5, relief=.9, kante=.012, dichte=.6)   # behauener Stein um Tür und Tor
    K.foto('ton', 'clay_roof_tiles', 4.0, schmutz=.5, var=.15, relief=.8, kante=.004, dichte=.6)
    K.farbton('topf', (.42, .16, .08), rau=.6, schmutz=.4, var=.15, dichte=.5)
    K.farbton('russ', (.035, .032, .03), rau=.95, schmutz=.2, var=.3, dichte=.4)
    K.farbton('korb', (.44, .30, .15), rau=.85, schmutz=.4, var=.25, dichte=.5)
    K.farbton('kupfer', (.62, .27, .13), rau=.32, schmutz=.45, var=.25, dichte=.6)
    K.farbton('messing', (.66, .43, .10), rau=.3, schmutz=.5, var=.25, dichte=.6)
    K.farbton('paprika', (.52, .035, .02), rau=.35, schmutz=.1, var=.3, dichte=.5)
    K.farbton('melone', (.10, .20, .05), rau=.4, schmutz=.2, var=.4, dichte=.5)
    K.farbton('pfirsich', (.78, .34, .08), rau=.6, schmutz=.1, var=.3, dichte=.5)

    # ---------- Dorf: Fenster im geschnitzten Rahmen (Nalitschnik) je für Erd- und Obergeschoss, drei Türen, Fries, Lattenzaun ----------
    WN, HN, TN = .80, 1.08, .09
    LN = bogen('gerade', -WN / 2, WN / 2, 0, HN)
    HGD, HED, BRD = 2.6, 3.4, 2.3          # Geschosse und Feldbreite, für die die gedehnten Fenster gezeichnet sind

    def nalitschnik(name, kopf, laeden=False, **meta):
        b = K.teil(name, 'eg' if name.startswith('eg') else 'og', loch=LN, rahmen=1, breite=BRD, **meta)
        b.laibung(LN, TN, 'lack')
        tfenster(b, LN, TN, 'rahmen', rb=.05, kaempfer=.66)
        s, d = .13, .03                    # Brettbreite, Dicke
        for sg in (-1, 1):                 # Seitenbretter mit heller Leiste
            xa, xb = sorted((sg * WN / 2, sg * (WN / 2 + s)))
            b.quader(xa, -.10, 0, xb, HN + .03, d, 'lack', ohne='h')
            mx = (xa + xb) / 2             # Schnitzwerk auf den Seitenbrettern: oben und unten Tropfen, dazwischen schmale Rauten
            for my, hh in ((.10, .085), (.32, .11), (.56, .11), (.80, .11), (1.01, .085)):
                b.flaeche([(mx, my - hh, d + .004), (mx + .038, my, d + .004), (mx, my + hh, d + .004), (mx - .038, my, d + .004)], 'rahmen')
        hw, y = WN / 2 + s + .07, HN + .03
        if kopf == 'bogen':                # Kopfbrett: geschweift mit Spitze
            pts = [(-hw, y), (hw, y), (hw, y + .09), (hw - .07, y + .15), (hw - .15, y + .12), (.26, y + .21), (.14, y + .32), (0, y + .37), (-.14, y + .32), (-.26, y + .21), (-hw + .15, y + .12), (-hw + .07, y + .15), (-hw, y + .09)]
        else:                              # oder flacher Giebel mit Ohren
            pts = [(-hw, y), (hw, y), (hw, y + .13), (hw - .09, y + .10), (0, y + .33), (-hw + .09, y + .10), (-hw, y + .13)]
        prisma(b, pts, 0, d + .012, 'lack')
        b.profil([(0, y - .005), (d + .05, y - .005), (d + .05, y + .03), (0, y + .04)], -hw - .03, hw + .03, 'rahmen', enden=True)
        zv = d + .017                      # halbe Sonne in der Mitte, daneben Blätter
        for i in range(5):
            t = math.pi * (.10 + .20 * i)
            c, n = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            r0, r1, r2, q = .05, .13, .22 if i in (1, 2, 3) else .19, .026
            b.flaeche([(r * c[0] + k * n[0], y + .045 + r * c[1] + k * n[1], zv) for r, k in ((r0, 0), (r1, -q), (r2, 0), (r1, q))], 'rahmen')
        b.flaeche([(.036 * math.cos(t), y + .045 + .036 * math.sin(t), zv) for t in np.linspace(0, math.pi, 6)], 'rahmen')
        for sg in (-1, 1):
            q = [(sg * .27, y + .06), (sg * .36, y + .045), (sg * .47, y + .07), (sg * .36, y + .10)]
            b.flaeche([(x, yy, zv) for x, yy in (q if sg > 0 else q[::-1])], 'rahmen')
        for i in range(9):                 # Spitzenkante unter der Kappe
            xs = -hw + .02 + i * (2 * hw - .04) / 9
            w = (2 * hw - .04) / 9
            b.flaeche([(xs + .012, y - .004, d + .046), (xs + w / 2, y - .055, d + .046), (xs + w - .012, y - .004, d + .046)], 'rahmen')
        ya, bw, nz = -.10, WN + 2 * s, 6   # Schürze unter der Bank mit gesägten Zacken, darauf eine helle Spitze
        zack = []
        for i in range(nz):
            x0 = -bw / 2 + i * bw / nz
            zack += [(x0, ya - .10), (x0 + bw / (4 * nz), ya - .17), (x0 + bw / (2 * nz), ya - .20), (x0 + 3 * bw / (4 * nz), ya - .17)]
        prisma(b, zack + [(bw / 2, ya - .10), (bw / 2, ya), (-bw / 2, ya)], 0, d, 'lack')
        wq(b, -bw / 2 + .02, ya - .055, bw / 2 - .02, ya - .025, d + .004, 'rahmen')
        for i in range(nz):
            x0, w = -bw / 2 + i * bw / nz, bw / nz
            b.flaeche([(x0 + w * .5, ya - .175, d + .004), (x0 + w * .74, ya - .12, d + .004), (x0 + w * .5, ya - .075, d + .004), (x0 + w * .26, ya - .12, d + .004)], 'rahmen')
        b.profil([(0, ya - .005), (d + .04, ya - .005), (d + .04, ya + .025), (0, ya + .035)], -bw / 2 - .02, bw / 2 + .02, 'rahmen', enden=True)
        if laeden:                         # offene Brettläden flach an der Wand, mit heller Raute
            for sg in (-1, 1):
                xa, xb = sorted((sg * (WN / 2 + s + .012), sg * (WN / 2 + s + .012 + WN / 2)))
                b.quader(xa, .0, 0, xb, HN, .025, 'lack', ohne='h')
                mx = (xa + xb) / 2
                for my in (HN * .28, HN * .72):
                    b.flaeche([(mx, my - .15, .029), (mx + .11, my, .029), (mx, my + .15, .029), (mx - .11, my, .029)], 'rahmen')
        heben(b, 1.15 if b.rolle == 'eg' else .66)
        feldmarken(b, HED if b.rolle == 'eg' else HGD)
    for r_, zus in (('og', lambda f: {'familie': f}), ('eg', lambda f: {'familien': [f], 'art': 'fenster', 'sitz': 1.0, 'boden': 1})):      # eg: sitz nur für Sockel und Zaun, die unter dem Fenster durchlaufen
        nalitschnik(r_ + '_nal_a', 'bogen', gewicht=3, **zus('nal'))
        nalitschnik(r_ + '_nal_b', 'giebel', gewicht=3, **zus('nalb'))
        nalitschnik(r_ + '_nal_laden', 'giebel', laeden=True, gewicht=2, **zus('nall'))

    WJ, HJ_ = .56, .74                     # Giebelfenster: klein, mit einfachem geschnitztem Rahmen
    LJ = bogen('gerade', -WJ / 2, WJ / 2, 0, HJ_)
    b = K.teil('dg_nal', 'dg', loch=LJ, sitz=.6)
    b.laibung(LJ, TN, 'lack')
    b.fenster(LJ, TN, 'rahmen', 'glas', nx=2, ny=2, rb=.045, sb=.03)
    for sg in (-1, 1):
        xa, xb = sorted((sg * WJ / 2, sg * (WJ / 2 + .10)))
        b.quader(xa, -.08, 0, xb, HJ_ + .02, .028, 'lack', ohne='h')
        mx = (xa + xb) / 2
        for my in (.16, .38, .60):
            b.flaeche([(mx, my - .09, .032), (mx + .03, my, .032), (mx, my + .09, .032), (mx - .03, my, .032)], 'rahmen')
    y = HJ_ + .02
    prisma(b, [(-.46, y), (.46, y), (.46, y + .07), (.30, y + .06), (0, y + .20), (-.30, y + .06), (-.46, y + .07)], 0, .036, 'lack')
    b.profil([(0, y - .005), (.07, y - .005), (.07, y + .022), (0, y + .03)], -.48, .48, 'rahmen', enden=True)
    for i in range(3):
        w = math.pi * (.25 + .25 * i)
        c, n = (math.cos(w), math.sin(w)), (-math.sin(w), math.cos(w))
        b.flaeche([(r * c[0] + k * n[0], y + .03 + r * c[1] + k * n[1], .040) for r, k in ((.03, 0), (.075, -.018), (.125, 0), (.075, .018))], 'rahmen')
    prisma(b, [(-.38, -.16), (-.19, -.20), (0, -.16), (.19, -.20), (.38, -.16), (.38, -.08), (-.38, -.08)], 0, .028, 'lack')
    b.profil([(0, -.085), (.06, -.085), (.06, -.055), (0, -.045)], -.40, .40, 'rahmen', enden=True)

    WV, HV, SV = .90, 1.80, .12            # Türen: alle unter 2,2 m hoch, damit auch ein niedriges Haus eine bekommt

    def dorftuer(name, gewicht, kopf=.11, **meta):
        """Türloch mit Bretterrahmen. Alles daran bleibt möglichst innerhalb von 60 cm beiderseits der Mitte: dort endet der Steinsockel, der Rahmen reicht bis 58 cm"""
        L = bogen('gerade', -WV / 2, WV / 2, 0, HV)
        b = K.teil(name, 'eg', art='tuer', loch=L, sitz=SV, gewicht=gewicht, boden=1, **meta)
        b.flachbis = .10
        b.laibung(L, .10, 'lack', unten=False)
        for sg in (-1, 1):
            xa, xb = sorted((sg * WV / 2, sg * (WV / 2 + .13)))
            b.quader(xa, 0, 0, xb, HV + kopf, .028, 'lack', ohne='h')
        b.quader(-WV / 2, HV, 0, WV / 2, HV + kopf, .028, 'lack', ohne='hlr')
        b.viereck((-WV / 2, .003, 0), (WV / 2, .003, 0), (WV / 2, .003, -.10), (-WV / 2, .003, -.10), 'stufe')
        return b, L

    b, LV = dorftuer('eg_dorf_tuer', 2)              # Brettertür unter Pultdach auf Holzstreben
    b.scheibe(LV, -.09, 'tuer')
    for y in (.30, 1.40):
        b.quader(-WV / 2 + .03, y, -.09, WV / 2 - .03, y + .11, -.07, 'tuer', ohne='h')
    b.quader(.28, .92, -.09, .305, 1.06, -.03, 'eisen', ohne='h')
    b.quader(-.60, -SV, 0, .60, 0, .46, 'stufe', ohne='hu')
    VX, VZ, VA, VB = .60, .74, 2.05, 1.90
    b.viereck((-VX, VB, VZ), (VX, VB, VZ), (VX, VA, 0), (-VX, VA, 0), 'blech')
    b.viereck((VX, VB - .03, VZ), (-VX, VB - .03, VZ), (-VX, VA - .03, 0), (VX, VA - .03, 0), 'zaun')
    b.viereck((-VX, VB - .03, VZ), (VX, VB - .03, VZ), (VX, VB, VZ), (-VX, VB, VZ), 'zaun')
    for sg in (-1, 1):
        x = sg * (VX - .04)
        for dx in (-.025, .025):
            q = [(x + dx, 1.44, 0), (x + dx, VB - .09, VZ - .12), (x + dx, VB - .03, VZ - .12), (x + dx, 1.54, 0)]
            b.flaeche(q if dx < 0 else q[::-1], 'lack')
        b.viereck((x - .025, 1.44, 0), (x + .025, 1.44, 0), (x + .025, VB - .09, VZ - .12), (x - .025, VB - .09, VZ - .12), 'lack')

    b, LV = dorftuer('eg_dorf_tuer_giebel', 1.6, .03, familien=['nalb', 'nall'])     # Vorbau (Kryltso): Podest, zwei Pfosten, kleiner Giebel mit Sonne
    b.scheibe(LV, -.09, 'tuer')
    for ya, yb in ((.14, .80), (.94, 1.64)):
        for x0, x1 in ((-.36, -.04), (.04, .36)):
            b.quader(x0, ya, -.09, x1, yb, -.072, 'tuer', ohne='h')
    b.quader(.34, .90, -.09, .365, 1.04, -.03, 'eisen', ohne='h')
    PZ, GX, GY, FY = .92, .80, 1.79, 2.085                 # Tiefe, halbe Breite, Traufe, First
    b.quader(-.74, -SV, 0, .74, 0, PZ, 'stufe', ohne='hu')
    for sg in (-1, 1):
        b.quader(sg * .66 - .045, 0, PZ - .12, sg * .66 + .045, GY + .02, PZ - .03, 'lack', ohne='ou')
        for yy in (.40, .74):              # Brüstung mit Latten an den Seiten
            b.quader(sg * .66 - .02, yy, .0, sg * .66 + .02, yy + .05, PZ - .12, 'lack', ohne='hv')
        for i in range(4):
            z = .14 + i * .18
            for s2 in (-1, 1):
                q = [(sg * .66 + s2 * .012, .02, z - .04), (sg * .66 + s2 * .012, .02, z + .04), (sg * .66 + s2 * .012, .74, z + .04), (sg * .66 + s2 * .012, .74, z - .04)]
                b.flaeche(q[::-1] if s2 > 0 else q, 'rahmen')
        q = [(0, FY, 0), (0, FY, PZ + .06), (sg * GX, GY, PZ + .06), (sg * GX, GY, 0)]          # Dachhälfte: oben Blech, unten Bretter
        b.flaeche(q if sg > 0 else q[::-1], 'blech')
        b.flaeche([(x, y - .035, z) for x, y, z in (q[::-1] if sg > 0 else q)], 'zaun')
        e = [(sg * GX, GY - .035, PZ + .061), (sg * GX, GY, PZ + .061), (0, FY, PZ + .061), (0, FY - .035, PZ + .061)]
        b.flaeche(e if sg > 0 else e[::-1], 'rahmen')
        e = [(sg * GX, GY - .035, 0), (sg * GX, GY - .035, PZ + .06), (sg * GX, GY, PZ + .06), (sg * GX, GY, 0)]
        b.flaeche(e[::-1] if sg > 0 else e, 'blech')
    prisma(b, [(-GX + .10, GY + .005), (GX - .10, GY + .005), (0, FY - .036)], PZ - .02, PZ + .02, 'lack', seiten=False)
    b.flaeche([(x, y, PZ - .02) for x, y in ((-GX + .10, GY + .005), (0, FY - .036), (GX - .10, GY + .005))], 'lack')
    b.quader(-.70, GY - .06, PZ - .12, .70, GY + .01, PZ - .02, 'lack', ohne='')
    for i in range(5):                     # Sonne im Giebel
        t = math.pi * (.10 + .20 * i)
        c, n = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
        r2 = (.30, .24, .24, .24, .30)[i]
        b.flaeche([(r * c[0] + k * n[0], GY + .02 + r * c[1] + k * n[1], PZ + .025) for r, k in ((.05, 0), (.14, -.02), (r2, 0), (.14, .02))], 'rahmen')
    b.flaeche([(.04 * math.cos(t), GY + .02 + .04 * math.sin(t), PZ + .025) for t in np.linspace(0, math.pi, 6)], 'rahmen')

    b, LV = dorftuer('eg_dorf_tuer_glas', 1.6)       # Tür mit verglastem Oberteil und geschnitztem Kopfbrett, ohne Vordach
    b.scheibe(LV, -.09, 'tuer')
    b.scheibe(rechteck(-.30, .98, .30, 1.62), -.082, 'glas')
    b.zug([(.05, -.09), (.05, -.07), (0, -.07), (0, -.085)], rechteck(-.30, .98, .30, 1.62), 'rahmen')
    b.quader(-.30, 1.285, -.085, .30, 1.315, -.072, 'rahmen', ohne='hlr')
    b.quader(-.015, .98, -.085, .015, 1.62, -.072, 'rahmen', ohne='hou')
    b.flaeche([(0, .18, -.082), (.26, .50, -.082), (0, .82, -.082), (-.26, .50, -.082)], 'rahmen')
    b.quader(.36, .90, -.09, .385, 1.04, -.03, 'eisen', ohne='h')
    y = HV + .11
    prisma(b, [(-.60, y), (.60, y), (.60, y + .06), (.30, y + .09), (0, y + .16), (-.30, y + .09), (-.60, y + .06)], 0, .04, 'lack')
    b.profil([(0, y - .01), (.07, y - .01), (.07, y + .02), (0, y + .03)], -.60, .60, 'rahmen', enden=True)
    b.quader(-.60, -SV, 0, .60, 0, .40, 'stufe', ohne='hu')

    b = K.teil('sims_dorf', 'sims', breite=1.2)   # Friesbrett unter dem Dach mit Sägezahn und heller Leiste
    zack = []
    for i in range(6):
        zack += [(i * .2, -.23), (i * .2 + .05, -.31), (i * .2 + .1, -.34), (i * .2 + .15, -.31)]
    prisma(b, zack + [(1.2, -.23), (1.2, -.035), (0, -.035)], 0, .03, 'lack', seiten=False)
    for i in range(6):
        x = i * .2 + .1
        b.flaeche([(x, -.30, .034), (x + .045, -.225, .034), (x, -.15, .034), (x - .045, -.225, .034)], 'rahmen')
    b.profil([(.03, -.135), (.06, -.135), (.085, -.115), (.085, -.075), (.03, -.045)], 0, 1.2, 'rahmen')   # helle Deckleiste; bleibt unter der Dachuntersicht (33 Grad)

    # Häuser ohne Zaun: 40 cm hoher Steinsockel mit Lücke an der Tür. Häuser mit Zaun: der Zaun belegt die Rolle "sockel" (Lücke an der Tür), darum läuft dort ein ganz niedriger Steinstreifen als "lauf"
    b = K.teil('sockel_dorf', 'sockel', breite=2.0, boden=1, familien=['nal'])
    b.profil([(0, 0), (.05, 0), (.05, .365), (0, .40)], 0, 2.0, 'sockel')
    b = K.teil('sockel_flach', 'lauf', breite=2.0, boden=1, ebene=[0], familien=['nalb', 'nall'])
    b.profil([(0, 0), (.045, 0), (.045, .09), (0, .112)], 0, 2.0, 'sockel')
    b = K.teil('ecke_brett', 'ecke', waende=['bretter'])       # Eckbretter der verschalten Häuser
    b.quader(-.075, 0, 0, .075, 2.7, .028, 'lack', ohne='hou')
    b = K.teil('ecke_balken', 'ecke', waende=['balken'])       # über Eck verkämmte Blockbalken: die Köpfe der Querwand stehen vor
    for i in range(12):
        y, r, z = .114 + i * .2286, .104, .19 + .03 * ((i * 7) % 3 - 1)
        k = [(r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
        for (xa, ya), (xb, yb) in zip(k, k[1:] + k[:1]):
            b.viereck((xa, ya, 0), (xb, yb, 0), (xb, yb, z), (xa, ya, z), 'stamm')
        b.flaeche([(x, yy, z) for x, yy in k], 'stamm')

    b = K.teil('zaun_dorf', 'sockel', breite=2.0, boden=1, familien=['nalb', 'nall'])   # Lattenzaun des Vorgartens, 1 m vor der Wand; niedriger als die Fenster, sonst hätte er auch dort Lücken
    b.flachbis = .05                       # im flachen Bild gibt es keinen Zaun
    ZZ = 1.02
    for i in range(10):
        x = .04 + i * .2
        q = [(x, .07, ZZ), (x + .11, .07, ZZ), (x + .11, .82, ZZ), (x + .055, .91, ZZ), (x, .82, ZZ)]
        b.flaeche(q, 'zaun')
        b.flaeche(q[::-1], 'zaun')
    for y in (.24, .64):
        b.quader(0, y, ZZ - .045, 2.0, y + .07, ZZ - .006, 'zaun', ohne='lr')
    b.quader(-.05, 0, ZZ - .11, .05, .92, ZZ - .01, 'zaun', ohne='u')

    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg')     # gekalkter Kamin mit Ziegelkranz und zwei Tonrohren
    kamin_kalk(b)
    b = K.teil('dach_antenne', 'dach', art='antenne', gewicht=1)
    antenne(b, schuessel_=1)

    # ---------- Balkan-Altstadt: Holzfenster dicht an dicht im vorkragenden Obergeschoss, unten Bruchstein mit drei Türen, drei kleinen Fenstern und Werkstattläden ----------
    WB, HB, TB = .80, 1.36, .11
    LB = bogen('gerade', -WB / 2, WB / 2, 0, HB)
    HGB, HEB, BRB, SB = 2.7, 3.4, 1.87, .66
    FB = dict(rahmen=1, breite=BRB)

    def brettrahmen(b, w, h, r=.10, d=.035, unten=True, t=TB):
        """Bretterrahmen auf dem Putz: Pfosten, Sturz mit Kappe, Bank"""
        for sg in (-1, 1):
            xa, xb = sorted((sg * w / 2, sg * (w / 2 + r)))
            b.quader(xa, -.05 if unten else 0, 0, xb, h, d, 'balk', ohne='ho')
        b.quader(-w / 2 - r, h, 0, w / 2 + r, h + r, d, 'balk', ohne='h')
        b.profil([(0, h + r), (.075, h + r), (.085, h + r + .02), (.085, h + r + .035), (0, h + r + .055)], -w / 2 - r - .04, w / 2 + r + .04, 'balk', enden=True)
        if unten:
            b.profil([(0, -.075), (.075, -.075), (.085, -.06), (.085, -.01), (0, .008)], -w / 2 - r - .03, w / 2 + r + .03, 'balk', enden=True)
            b.viereck((-w / 2, .008, 0), (w / 2, .008, 0), (w / 2, .02, -t), (-w / 2, .02, -t), 'balk')

    b = K.teil('og_bal_a', 'og', loch=LB, gewicht=7, familie='holz', **FB)
    b.laibung(LB, TB, 'balk', unten=False)
    brettrahmen(b, WB, HB)
    b.fenster(LB, TB, 'lack', 'glas', nx=2, ny=3, rb=.052, sb=.026)
    heben(b, SB)
    feldmarken(b, HGB)

    b = K.teil('og_bal_zu', 'og', loch=LB, gewicht=.8, familie='holz', **FB)          # geschlossene Klappläden mit Füllungen
    b.laibung(LB, .05, 'balk', unten=False)
    brettrahmen(b, WB, HB)
    b.scheibe(LB, -.045, 'bohlen')
    b.quader(-.032, .02, -.045, .032, HB, -.012, 'balk', ohne='hou')
    for x0, x1 in ((-WB / 2 + .05, -.05), (.05, WB / 2 - .05)):
        for ya, yb in ((.08, .60), (.70, HB - .06)):
            b.quader(x0, ya, -.045, x1, yb, -.022, 'balk', ohne='h')
    heben(b, SB)
    feldmarken(b, HGB)

    b = K.teil('og_bal_putz', 'og', loch=LB, gewicht=3, familie='putzrahmen', **FB)   # Plowdiw: Putzrahmen mit geschwungener Verdachung (Kobiliza)
    b.zug([(.11, 0), (.11, .022), (0, .022), (0, -TB)], LB[1:] + LB[:1], 'stuck', zu=False)
    b.profil([(0, -.08), (.07, -.08), (.09, -.06), (.09, -.012), (0, .012)], -WB / 2 - .15, WB / 2 + .15, 'stuck', enden=True)
    b.viereck((-WB / 2, .012, 0), (WB / 2, .012, 0), (WB / 2, .025, -TB), (-WB / 2, .025, -TB), 'lack')
    bog = [(.58 * t, HB + .15 + .07 * math.cos(math.pi * t) if abs(t) < 1 else HB + .08) for t in np.linspace(1, -1, 13)]
    b.zug([(.045, 0), (.045, .085), (0, .07), (0, 0)], bog, 'stuck', zu=False)
    for e in (bog[0], bog[-1]):            # Stirnseiten der Verdachung
        sx = 1 if e[0] > 0 else -1
        q = [(e[0], e[1], 0), (e[0], e[1], .075), (e[0], e[1] + .045, .075), (e[0], e[1] + .045, 0)]
        b.flaeche(q if sx < 0 else q[::-1], 'stuck')
    b.fenster(LB, TB, 'lack', 'glas', nx=2, ny=3, rb=.052, sb=.026)
    heben(b, SB)
    feldmarken(b, HGB)

    WI, HI = .58, .78                      # kleines Fenster fürs Giebeldreieck
    LI = bogen('gerade', -WI / 2, WI / 2, 0, HI)
    b = K.teil('dg_bal', 'dg', loch=LI, sitz=.6)
    b.laibung(LI, TB, 'balk', unten=False)
    brettrahmen(b, WI, HI, r=.08)
    b.fenster(LI, TB, 'lack', 'glas', nx=2, ny=2, rb=.045, sb=.026)

    def steinfenster(name, w, h, sill, gewicht):
        """Kleines Fenster im Steingeschoss: tiefe Laibung, Holzsturz, Steinbank"""
        L = bogen('gerade', -w / 2, w / 2, 0, h)
        b = K.teil(name, 'eg', art='fenster', loch=L, gewicht=gewicht, sitz=.9, boden=1, **FB)
        b.laibung(L, .20, 'gewaende', unten=False)
        b.quader(-w / 2 - .14, h, 0, w / 2 + .14, h + .14, .025, 'balk', ohne='h')
        b.profil([(0, -.09), (.05, -.09), (.05, .0), (0, .01)], -w / 2 - .08, w / 2 + .08, 'gewaende', enden=True)
        b.viereck((-w / 2, .01, 0), (w / 2, .01, 0), (w / 2, .03, -.20), (-w / 2, .03, -.20), 'gewaende')
        return b, L

    b, LG = steinfenster('eg_bal_fenster', .66, .86, 1.30, 4)                         # mit Eisengitter
    b.fenster(LG, .20, 'lack', 'glas', nx=2, ny=2, rb=.05, sb=.026)
    b.gitter(-.33, .02, .33, .86, -.07, 4, 4, 'eisen', d=.018)
    heben(b, 1.30)
    feldmarken(b, HEB)
    b, LG = steinfenster('eg_bal_fenster_laden', .68, .96, 1.22, 4)                   # mit offenen Bohlenläden
    b.fenster(LG, .16, 'lack', 'glas', nx=2, ny=2, rb=.05, sb=.026)
    for sg in (-1, 1):
        xa, xb = sorted((sg * .36, sg * .70))
        b.quader(xa, .0, .02, xb, .95, .055, 'bohlen', ohne='h')
        for y in (.14, .72):
            b.quader(xa + .02, y, .055, xb - .02, y + .07, .072, 'balk', ohne='h')
    heben(b, 1.22)
    feldmarken(b, HEB)
    b, LG = steinfenster('eg_bal_luke', .40, .56, 1.50, 1.4)                          # Luke mit Gitterkreuz
    b.fenster(LG, .20, 'lack', 'glas', nx=1, ny=1, rb=.045)
    b.gitter(-.20, .02, .20, .56, -.06, 2, 3, 'eisen', d=.018)
    heben(b, 1.50)
    feldmarken(b, HEB)

    def bohlentor(name, art, w, h, stich, gewicht, **meta):
        """Bohlentür mit Eisenbändern in Steingewände; stich > 0: Stichbogen"""
        L = bogen('segment', -w / 2, w / 2, 0, h, stich, n=8) if stich else bogen('gerade', -w / 2, w / 2, 0, h)
        b = K.teil(name, 'eg', art=art, loch=L, sitz=.12, gewicht=gewicht, boden=1, **meta)
        b.flachbis = .10
        if stich:
            b.zug([(.18, 0), (.18, .035), (0, .035), (0, -.24)], L[1:] + L[:1], 'gewaende', zu=False)
        else:
            b.laibung(L, .22, 'gewaende', unten=False)
            for sg in (-1, 1):
                xa, xb = sorted((sg * w / 2, sg * (w / 2 + .13)))
                b.quader(xa, 0, 0, xb, h, .03, 'balk', ohne='ho')
            b.quader(-w / 2 - .19, h, 0, w / 2 + .19, h + .16, .04, 'balk', ohne='h')
        b.scheibe(L, -.20, 'bohlen')
        b.quader(-.03, 0, -.20, .03, h, -.17, 'balk', ohne='hou')
        for sg in (-1, 1):
            xa, xb = sorted((sg * .05, sg * (w / 2 - .01)))
            for y in (.30, 1.00, h - .28):
                b.quader(xa, y, -.20, xb, y + .055, -.188, 'eisen', ohne='h')
        b.dreh([(.045, 0), (.045, .012), (.0, .014)], .13, -.165, 6, 'eisen', y0=1.16)
        b.viereck((-w / 2, .003, 0), (w / 2, .003, 0), (w / 2, .003, -.20), (-w / 2, .003, -.20), 'gewaende')
        b.quader(-w / 2 - .14, -.12, 0, w / 2 + .14, 0, .30, 'gewaende', ohne='hu')
        return b
    bohlentor('eg_bal_tuer', 'tuer', 1.05, 1.90, 0, 2)
    bohlentor('eg_bal_tor', 'tuer', 1.10, 1.62, .26, 1.4)

    WH, HH = .92, 1.86                     # Haustür: gestrichen, zwei Füllungen, oben verglast mit Rautensprossen, Holzrahmen
    LH = bogen('gerade', -WH / 2, WH / 2, 0, HH)
    b = K.teil('eg_bal_haustuer', 'eg', art='tuer', loch=LH, sitz=.12, gewicht=1.8, boden=1)
    b.flachbis = .10
    b.laibung(LH, .16, 'balk', unten=False)
    brettrahmen(b, WH, HH, unten=False)
    b.scheibe(LH, -.15, 'tuer')
    for x0, x1 in ((-.36, -.04), (.04, .36)):
        b.quader(x0, .14, -.15, x1, .78, -.13, 'tuer', ohne='h')
    b.scheibe(rechteck(-.34, .94, .34, 1.70), -.142, 'glas')
    b.zug([(.05, -.15), (.05, -.125), (0, -.125), (0, -.145)], rechteck(-.34, .94, .34, 1.70), 'tuer')
    for sg in (-1, 1):                     # gekreuzte Sprossen
        q = [(-.34 * sg - .012, .94), (-.34 * sg + .012, .94), (.34 * sg + .012, 1.70), (.34 * sg - .012, 1.70)]
        b.flaeche([(x, y, -.136) for x, y in q], 'tuer')
    b.dreh([(.03, 0), (.03, .02), (.0, .03)], .40, -.12, 6, 'kupfer', y0=.98)
    b.viereck((-WH / 2, .003, 0), (WH / 2, .003, 0), (WH / 2, .003, -.15), (-WH / 2, .003, -.15), 'gewaende')
    b.quader(-WH / 2 - .14, -.12, 0, WH / 2 + .14, 0, .34, 'gewaende', ohne='hu')

    WK, HK = 1.26, 1.28                    # Werkstattladen: oberer Klappladen steht als Vordach ab, unterer liegt als Ladentisch; je Handwerk andere Ware
    LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
    topf = [(.05, 0), (.10, .07), (.10, .13), (.055, .19), (.07, .22), (.0, .20)]
    YB_, ZT = HK * .52, .50

    def teppich(name, feld, grund, saat):
        """Gewebter Kelim: Streifen, Rauten, Zacken in Rot, Schwarz, Creme und Blau"""
        def malen(B):
            r = np.random.default_rng(saat)
            bunt = [(.86, .80, .66), (.10, .09, .10), (.16, .24, .42), (.84, .56, .16), (.62, .08, .07), (.20, .38, .26)]
            B.a[:] = np.array(grund, np.float32)
            y = .02
            while y < B.h - .03:
                hoch, art_ = r.uniform(.07, .16), r.integers(0, 3)
                f1, f2 = bunt[r.integers(0, 6)], bunt[r.integers(0, 6)]
                n = max(3, round(B.w / hoch))
                u = (B.X / B.w * n) % 1
                v = np.clip((B.Y - y) / hoch, 0, 1)
                drin = ((B.Y >= y) & (B.Y < y + hoch)).astype(np.float32)
                if art_ < 2:               # Rauten mit Kern, gestuft wie gewebt
                    d = np.round((np.abs(u - .5) + np.abs(v - .5)) * 10) / 10
                    B._auf(drin * (d < .5), f1)
                    B._auf(drin * (d < .25), f2)
                else:                      # Zackenband
                    B._auf(drin * (v < np.round(np.abs(u - .5) * 14) / 7), f1)
                y += hoch
                B.kasten(-1, y, B.w + 1, y + .022, f2)
                B.kasten(-1, y + .022, B.w + 1, y + .034, bunt[0])
                y += .045
            B.a *= (.90 + .10 * np.sin(B.Y * 420))[:, :, None].astype(np.float32)
            for x in (0., B.w):
                B._auf((np.abs(B.X - x) < .018).astype(np.float32), bunt[1])
        return malbild(name, feld, malen, dichte=1., rau=.95)

    def werkstatt(name, gewicht):
        b = K.teil(name, 'eg', art='laden', loch=LK, sitz=.70, gewicht=gewicht, breit=1, vorn=1)
        b.flachbis = .10
        b.laibung(LK, .42, 'balk')
        b.scheibe(LK, -.42, 'bohlen')
        for sg in (-1, 1):
            xa, xb = sorted((sg * WK / 2, sg * (WK / 2 + .10)))
            b.quader(xa, -.05, 0, xb, HK, .035, 'balk', ohne='ho')
        b.quader(-WK / 2 - .10, HK, 0, WK / 2 + .10, HK + .12, .04, 'balk', ohne='h')
        b.quader(-WK / 2, YB_, -.42, WK / 2, YB_ + .03, -.18, 'balk', ohne='hlr')               # Bord im Laden
        b.quader(-WK / 2 - .02, -.05, 0, WK / 2 + .02, 0, ZT, 'bohlen', ohne='h')             # Ladentisch
        for sg in (-1, 1):
            x = sg * (WK / 2 - .12)
            b.viereck((x - .02, -.50, .02), (x + .02, -.50, .02), (x + .02, -.05, ZT - .08), (x - .02, -.05, ZT - .08), 'balk')
            for dx in (-.02, .02):
                q = [(x + dx, -.56, 0), (x + dx, -.05, ZT - .14), (x + dx, -.05, ZT - .08), (x + dx, -.50, .02), (x + dx, -.50, 0)]
                b.flaeche(q if dx < 0 else q[::-1], 'balk')
        ya, yb, zb = HK - .02, HK - .14, .66   # Vordachklappe, von unten zu sehen
        b.viereck((-WK / 2, yb, zb), (WK / 2, yb, zb), (WK / 2, ya + .03, .02), (-WK / 2, ya + .03, .02), 'bohlen')
        b.viereck((WK / 2, yb - .035, zb), (-WK / 2, yb - .035, zb), (-WK / 2, ya, .0), (WK / 2, ya, .0), 'bohlen')
        b.viereck((-WK / 2, yb - .035, zb), (WK / 2, yb - .035, zb), (WK / 2, yb, zb), (-WK / 2, yb, zb), 'balk')
        for sg in (-1, 1):
            x = sg * WK / 2
            q = [(x, ya, .0), (x, yb - .035, zb), (x, yb, zb), (x, ya + .03, .02)]
            b.flaeche(q if sg < 0 else q[::-1], 'balk')
            b.stab((x * .93, .0, ZT - .06), (x * .93, yb + .02, zb - .06), .025, 'eisen')
        return b

    b = werkstatt('eg_bal_laden_topf', 1.)                # Töpfer
    for x, z, g in ((-.46, .30, 1.), (-.22, .20, .8), (-.32, .39, .62), (.06, .32, .9)):
        b.dreh([(r * g, y * g) for r, y in topf], x, z, 7, 'topf')
    for x, z in ((.32, .22), (.50, .36)):
        b.dreh([(.09, 0), (.14, .12), (.12, .12), (.0, .08)], x, z, 7, 'korb')
    for x, g in ((-.42, .9), (-.14, .7), (.16, 1.), (.44, .75)):
        b.dreh([(r * g, y * g) for r, y in topf], x, -.30, 6, 'topf', y0=YB_ + .03)
    b.dreh([(.16, 0), (.17, .02), (.0, .05)], -.30, -.28, 8, 'topf', y0=.02)
    b.dreh([(.11, .0), (.15, .16), (.08, .30), (.10, .34), (.0, .32)], .22, -.26, 7, 'topf', y0=.0)

    b = werkstatt('eg_bal_laden_kelim', .9)               # Weberin: Kelims an der Rückwand und über dem Ladentisch, Rollen
    fr = (-WK / 2 + .06, .05, WK / 2 - .06, HK - .06)
    wq(b, *fr, -.17, teppich('kelim_a', fr, (.55, .07, .06), 5))
    fr = (-.50, -.46, .04, .006)
    wq(b, *fr, ZT + .012, teppich('kelim_b', fr, (.14, .13, .14), 9))
    b.viereck((-.50, .006, ZT + .012), (.04, .006, ZT + .012), (.04, .006, .12), (-.50, .006, .12), 'paprika')
    for x, m in ((.26, 'paprika'), (.42, 'korb'), (.55, 'melone')):
        b.dreh([(.0, .0), (.062, .002), (.062, .30), (.0, .302)], x, .24, 7, m)

    b = werkstatt('eg_bal_laden_kupfer', .8)              # Kupferschmied: Kannen, Kessel, Teller an der Rückwand
    for x, y, r, m1, m2 in ((-.40, .98, .15, 'messing', 'kupfer'), (.0, 1.0, .18, 'kupfer', 'messing'), (.40, .98, .15, 'messing', 'messing')):
        for a_, z, m in ((1., -.405, m1), (.80, -.398, 'eisen'), (.74, -.392, m1), (.34, -.386, m2)):
            b.flaeche([(x + r * a_ * math.cos(t), y + r * a_ * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 13)[:-1]], m)
    kanne = [(.07, 0), (.10, .06), (.085, .16), (.035, .24), (.045, .30), (.0, .31)]
    for x, z, g, m in ((-.46, .30, 1., 'messing'), (-.24, .20, .75, 'kupfer'), (.44, .28, 1.1, 'kupfer'), (.20, .36, .7, 'messing')):
        b.dreh([(r * g, y * g) for r, y in kanne], x, z, 7, m)
    b.dreh([(.10, 0), (.16, .05), (.17, .14), (.15, .14), (.0, .05)], -.02, .22, 8, 'kupfer')
    for x, g, m in ((-.44, .8, 'kupfer'), (-.18, .65, 'messing'), (.10, .8, 'messing'), (.40, .7, 'kupfer')):
        b.dreh([(r * g, y * g) for r, y in kanne], x, -.30, 6, m, y0=YB_ + .03)

    b = werkstatt('eg_bal_laden_obst', 1.)                # Gemüse: Kisten auf dem Tisch, Paprikaschnüre, Melonen
    for x0, m, r in ((-.60, 'pfirsich', .045), (-.19, 'paprika', .045), (.22, 'melone', .085)):
        b.quader(x0, .0, .08, x0 + .38, .10, .46, 'korb', ohne='uo')
        b.viereck((x0, .085, .46), (x0 + .38, .085, .46), (x0 + .38, .085, .08), (x0, .085, .08), m)
        n = int(.36 / (2 * r))
        for i in range(n):
            for j in range(max(1, n)):
                b.dreh([(r * .75, -.02), (r, .02), (r * .6, .062 if r < .06 else .09), (.0, .075 if r < .06 else .11)], x0 + .19 + (i - (n - 1) / 2) * 2.05 * r, .27 + (j - (n - 1) / 2) * 2.05 * r, 5, m, y0=.08)
    for x in (-.52, -.40, .46):
        b.dreh([(.0, .0)] + [(r_, .02 + .032 * i) for i, r_ in enumerate((.035, .062, .030, .066, .032, .064, .030, .058, .026, .046, .012))], x, .10, 5, 'paprika', y0=HK - .40)
    for x, m in ((-.42, 'korb'), (-.10, 'korb'), (.22, 'korb'), (.46, 'korb')):
        b.dreh([(.09, 0), (.13, .12), (.11, .12), (.0, .09)], x, -.30, 6, m, y0=YB_ + .03)
        b.dreh([(.10, .09), (.06, .16), (.0, .18)], x, -.30, 6, ('pfirsich', 'paprika', 'melone', 'pfirsich')[int((x + .5) * 3.4) % 4], y0=YB_ + .03)

    TV = .48                               # Vorkragung: Balkenköpfe und geschwungene Bügen unter dem Obergeschoss
    b = K.teil('kragband', 'kragband', breite=1.3)
    for i in range(2):
        x = .18 + i * .65
        b.quader(x - .06, -.17, 0, x + .06, 0, TV + .012, 'balk', ohne='ho')
    b.quader(0, -.03, TV + .001, 1.3, .13, TV + .022, 'balk', ohne='hlr')                 # Schwellholz vor der Decke
    x, d = .18, .05
    um = [(0, -.48), (.06, -.45), (.12, -.38), (.20, -.30), (.31, -.24), (TV - .02, -.20), (TV - .02, -.17), (0, -.17)]
    b.flaeche([(x + d, y, z) for z, y in um][::-1], 'balk')
    b.flaeche([(x - d, y, z) for z, y in um], 'balk')
    for (za, ya_), (zc, yc) in zip(um[:6], um[1:7]):
        b.viereck((x - d, ya_, za), (x + d, ya_, za), (x + d, yc, zc), (x - d, yc, zc), 'balk')

    b = K.teil('sims_bal', 'sims', breite=1.6)   # breite Traufe: Brettschalung unter dem Dachüberstand, Stirnbrett, Wandbrett (Dach 22 Grad, 70 cm Überstand)
    b.profil([(0, -.42), (.04, -.42), (.05, -.40), (.05, -.335)], 0, 1.6, 'balk')
    b.viereck((0, -.335, .05), (1.6, -.335, .05), (1.6, -.335, .66), (0, -.335, .66), 'bohlen')
    b.viereck((0, -.335, .661), (1.6, -.335, .661), (1.6, -.262, .661), (0, -.262, .661), 'balk')
    for i in range(2):                     # Sparrenköpfe unter der Schalung
        x = .4 + i * .8
        b.quader(x - .045, -.40, .05, x + .045, -.335, .60, 'balk', ohne='ho')

    b = K.teil('dach_kamin_bal', 'dach', art='kamin', gewicht=3, nur='schraeg')          # weiß gekalkter Kamin mit kleinem Ziegeldach und Rauchöffnungen
    b.quader(-.34, -.9, -.27, .34, 1.05, .27, 'kalk', ohne='uo')
    b.quader(-.39, 1.05, -.32, .39, 1.13, .32, 'kalk')
    for sx in (-1, 0, 1):
        b.quader(sx * .27 - .06, 1.13, -.24, sx * .27 + .06, 1.36, .24, 'kalk', ohne='uo')
    b.quader(-.20, 1.13, -.18, .20, 1.36, .18, 'russ', ohne='uolr')
    for sg in (-1, 1):
        q = [(-.46, 1.34, .38), (.46, 1.34, .38), (.40, 1.60, 0), (-.40, 1.60, 0)]
        b.viereck(*(q if sg > 0 else [(-x, y, -z) for x, y, z in q]), 'ton')
        b.flaeche([(sg * .46, 1.34, sg * .38), (sg * .46, 1.34, -sg * .38), (sg * .40, 1.60, 0)], 'ton')
    b.viereck((-.46, 1.338, -.38), (.46, 1.338, -.38), (.46, 1.338, .38), (-.46, 1.338, .38), 'kalk')

    # ---------- Kachelbare Flächen ----------
    putzkachel('putz')
    kachel('schaden', 'schaden', 'damaged_plaster', 1.85, nn=512)
    kachel('bretter', 'bretter', 'brown_planks_05', 1.0, hell=.80)                   # waagrechte Stülpschalung, gestrichen
    kachel('balken', 'balken', 'beam_wall_01', 1.6, hell=.62, grau=.45)              # Blockwand aus Rundholz
    blechdach('blech', 'blech')
    kachel('bruch', 'bruch', 'castle_wall_slates', 2.5)                              # Bruchstein: Erdgeschoss der Balkanhäuser
    kachel('ziegeldach', 'ziegeldach', 'clay_roof_tiles', 4.0, orm=True, nn=512)     # alte Hohlziegel

    # ---------- Regeln ----------
    dorf = {
        'feld': [2.0, 2.6], 'geschoss': HGD, 'erdgeschoss': HED, 'rand': .7,
        'wand': {'name': 'bretter', 'kachel': 'bretter', 'abplatzen': -.6, 'feucht': .4, 'algen': .25, 'flecken': .45, 'laufspuren': .35, 'gewicht': 3},
        'waende': [{'name': 'balken', 'kachel': 'balken', 'abplatzen': -.6, 'feucht': .45, 'algen': .3, 'flecken': .45, 'laufspuren': .2, 'gewicht': 1.6, 'farben': ['#b09c80', '#9c8468', '#c0ac90', '#8c7860', '#a89c8c']},
                   {'name': 'putz', 'kachel': 'putz', 'mauer': 'schaden', 'abplatzen': .18, 'feucht': .6, 'algen': .3, 'flecken': .6, 'gewicht': 1.8, 'farben': ['#f0ede4', '#e9e6da', '#dfe8ee', '#efe6c8', '#e4eadc', '#cfe0ea']}],
        'farben': {'wand': ['#5a7a62', '#6a8c98', '#4f7488', '#bfa05c', '#85503c', '#74896f', '#86a0ac', '#ae8a62', '#5c705f', '#a7b5a3'], 'akzent': ['#f0ede4', '#f0ede4', '#e6e2d4', '#4a7fa8', '#6f9dbc', '#4d8563', '#3f6f98']},
        'dach': {'form': 'giebel', 'formen': [['giebel', 3], ['sattel', 2], ['walm', 1.2]], 'neigung': 33, 'ueberstand': .45, 'ortgang': .4, 'kachel': 'blech', 'blech': 1, 'rand': '#d8d4c6', 'unten': '#8f8672', 'farbe': '#a8a8a6', 'farben': ['#b9bbbb', '#a0503c', '#7f9478', '#8a93a0', '#c4c6c6', '#8f5a44', '#6f8fa8', '#a8a49a'], 'kamine': .9},
        'haus': {'breite': [7, 13], 'traufsprung': .6}, 'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .8,
        'tueren': {'abstand': 14, 'mitte': .15, 'wand': 3.2}, 'hof': {'fenster': .5},
    }
    balkan = {
        'feld': [1.55, 2.2], 'geschoss': HGB, 'erdgeschoss': HEB, 'rand': .5,
        'wand': {'name': 'putz', 'kachel': 'putz', 'abplatzen': -.6, 'feucht': .35, 'algen': .1, 'flecken': .55, 'laufspuren': .35, 'gewicht': 6, 'eg': 'bruch', 'egAnteil': .8},
        'waende': [{'name': 'bruch', 'kachel': 'bruch', 'nur': 'eg', 'abplatzen': -.6, 'feucht': .4, 'algen': .3, 'flecken': .3, 'laufspuren': .15, 'farben': ['#ffffff', '#f4ece0', '#e6e0d6', '#efe2cc']},
                   {'name': 'bunt', 'kachel': 'putz', 'abplatzen': -.6, 'feucht': .4, 'algen': .1, 'flecken': .6, 'laufspuren': .35, 'gewicht': 1.7, 'familien': ['putzrahmen'], 'eg': 'bruch', 'egAnteil': .55,
                    'farben': ['#c98f4e', '#7f9cb4', '#a8523c', '#d9b45e', '#8fa084']}],
        'farben': {'wand': ['#f1ede2', '#ece6d8', '#f4f1ea', '#e8dfcd', '#efe9dc'], 'akzent': ['#5a3b26', '#4a3020', '#6b4a30', '#3c2a1e', '#574433', '#54422e']},
        'dach': {'form': 'walm', 'formen': [['walm', 4], ['sattel', 1]], 'neigung': 22, 'ueberstand': .7, 'ortgang': .5, 'kachel': 'ziegeldach', 'rand': '#46301f', 'unten': '#4a3423', 'farbe': '#ffffff', 'farben': ['#ffffff', '#f2e4d8', '#e0d4c8', '#ffeede'], 'kamine': 1.3},
        'haus': {'breite': [6.5, 12], 'traufsprung': .9}, 'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .75,
        'vorkrag': {'anteil': .85, 'tiefe': TV, 'ab': 1, 'max': 1},
        'tueren': {'abstand': 10, 'mitte': .5, 'wand': 2.6}, 'hof': {'fenster': .7}, 'brandwand': {'farbe': '#d8d2c4'},
    }
    schluss([
        ('osteuropa_dorf', ['og_nal_a', 'og_nal_b', 'og_nal_laden', 'dg_nal', 'eg_nal_a', 'eg_nal_b', 'eg_nal_laden', 'eg_dorf_tuer', 'eg_dorf_tuer_giebel', 'eg_dorf_tuer_glas', 'sims_dorf', 'sockel_dorf', 'sockel_flach', 'ecke_brett', 'ecke_balken', 'zaun_dorf',
                            'dach_kamin', 'dach_antenne'], dorf, ['bretter', 'balken', 'putz', 'schaden', 'blech']),
        ('osteuropa_balkan', ['og_bal_a', 'og_bal_zu', 'og_bal_putz', 'dg_bal', 'eg_bal_fenster', 'eg_bal_fenster_laden', 'eg_bal_luke', 'eg_bal_tuer', 'eg_bal_tor', 'eg_bal_haustuer',
                              'eg_bal_laden_topf', 'eg_bal_laden_kelim', 'eg_bal_laden_kupfer', 'eg_bal_laden_obst', 'kragband', 'sims_bal', 'dach_kamin_bal',
                              ('dach_antenne', {'gewicht': .5})], balkan, ['putz', 'bruch', 'ziegeldach']),
    ])


# ====================================================================== Backlauf 3: Plattenbau
def platte():
    neu('osteuropa_platte')
    stoffe()
    K.foto('wandp', 'plastered_wall', 1.0, tint='wand', hell=.84, schmutz=.75, var=.1, streifen=.6, relief=.3, kante=.005, dichte=.42)    # Plattenbeton in der Hausfarbe: Laibungen, Loggien
    K.foto('beton', 'Concrete036', 2.0, hell=.34, farbe=(1., .98, .94), schmutz=.8, var=.16, streifen=.7, relief=.7, kante=.006, dichte=.5)  # roher Beton: Deckenränder, Vordach, Stufen
    K.foto('sockel', 'Concrete036', 2.0, hell=.17, farbe=(1., .96, .9), schmutz=.9, var=.2, streifen=.5, moos=.45, relief=.8, kante=.006, dichte=.5)
    K.foto('dachw', 'plastered_wall', 2.0, tint='wand', hell=.84, schmutz=.9, var=.12, streifen=.8, relief=.5, kante=.005, dichte=.22)   # Aufbauten auf dem Dach: nur von fern zu sehen
    K.foto('dachb', 'Concrete036', 2.0, hell=.34, farbe=(1., .98, .94), schmutz=.9, var=.16, streifen=.7, relief=.7, kante=.006, dichte=.25)
    K.foto('bruest', 'plastered_wall', 1.0, tint='akzent', hell=.80, schmutz=.85, var=.12, streifen=.8, relief=.3, kante=.005, dichte=.5)  # gestrichene Brüstungsplatte
    K.lack('well', 'PaintedWood009C', 1.1, hell=.70, bretter=.076, abrieb=.5, dichte=.7)                                                    # Trapezblech in der Akzentfarbe
    K.lack('siding', 'PaintedWood009C', 1.1, tint=None, hell=.74, lamellen=.11, schmutz=.6, abrieb=0., dichte=.7)                            # weiße Kunststoffpaneele
    K.farbton('tuch_a', (.27, .31, .38), rau=.9, schmutz=.2, var=.2, dichte=.5)
    K.farbton('tuch_b', (.30, .20, .16), rau=.9, schmutz=.2, var=.2, dichte=.5)
    K.farbton('stahl', (.16, .17, .18), rau=.5, schmutz=.6, var=.1, dichte=.6)
    K.farbton('zettel', (.80, .78, .70), rau=.8, schmutz=.6, var=.3, dichte=.6)
    K.foto('holz', 'wood_planks_grey', 1.5, schmutz=.5, var=.14, streifen=.3, relief=.8, kante=.004, dichte=.6)
    k = K._neu('stab', None, 2.4)          # Eisen der Fenstergitter: dünne Stäbe, darum fein aufgelöst
    r = k.spanne(k.rauschen(14, 4, versatz=7.7), .5, .68, 0, .35, weich=True)
    k.fertig(k.mix(r, (.035, .035, .04), (.20, .09, .04)), k.spanne(r, 0, 1, .45, .85), None)
    fugenstoff('fuge')
    k = K._neu('glasbau', None, .7)        # Glasbausteine im Treppenhaus: grünlich, im Raster von 19 cm
    gx = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .19)), .5)), .43, .5, 0, 1)
    gy = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .19)), .5)), .43, .5, 0, 1)
    k.fertig(k.mix(k.math('MAXIMUM', gx, gy), (.20, .27, .25), (.42, .42, .40)), .25, None, glas=.6)
    BW, GH, EH, SO, D = 6.4, 2.8, 3.5, .70, 1.0     # Feld aus zwei Platten, Geschoss, Erdgeschoss samt Sockel, Sockelhöhe, Tiefe der Loggia
    TF = .12

    def fugen(b, h, mitte=True):
        """Senkrechte Plattenfugen: an beiden Feldrändern je die halbe Fuge, in der Mitte die ganze"""
        for x0, x1 in ((-BW / 2, -BW / 2 + .028), (BW / 2 - .028, BW / 2)) + (((-.028, .028),) if mitte else ()):
            wq(b, x0, 0, x1, h, .008, 'fuge')

    def loch2(r1, r2, sy):
        """Zwei Öffnungen als ein Umriss: ein 3 mm hoher Schlitz verbindet sie (die Wand kann je Feld nur ein Loch schneiden). r = (x0, y0, x1, y1), r1 links von r2"""
        return [(r1[0], r1[1]), (r1[2], r1[1]), (r1[2], sy), (r2[0], sy), (r2[0], r2[1]), (r2[2], r2[1]), (r2[2], r2[3]), (r2[0], r2[3]), (r2[0], sy + .003), (r1[2], sy + .003), (r1[2], r1[3]), (r1[0], r1[3])]

    def flick(b, r1, r2, sy):
        """Deckt den haarfeinen Schlitz mit einem Streifen in der Wandfarbe: er soll nicht zu sehen sein"""
        wq(b, r1[2] - .005, sy - .006, r2[0] + .005, sy + .009, .003, 'wandp')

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
            b.gitter(x0 + .02, y0 + .03, x1 - .02, y1 - .02, -.035, 6, 3, 'stab', d=.019)

    def waesche(b, x0, x1, y, z):
        b.stab((x0, y, z), (x1, y, z), .012, 'alu')
        for u, w, h, m in ((1.05, .36, .70, 'tuch_b'), (1.48, .60, .46, 'tuch_a'), (2.14, .30, .62, 'tuch_a')):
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
    for name, art, fen, gewicht in (('og_l_offen', 'offen', 'weiss', .04), ('og_l_weiss', 'weiss', 'pvc', .055), ('og_l_holz', 'holz', 'lack', .055)):
        b = K.teil(name, 'og', rahmen=1, breite=BW, loch=loch2(RW, RL, 1.0), gewicht=gewicht, familie='loggia')
        fugen(b, GH)
        flick(b, RW, RL, 1.0)
        pfenster(b, RW, fen)
        loggia(b, RL, art)

    # ---------- Familie Fenster: ein dreiflügliges und ein zweiflügliges Fenster ----------
    RA, RB = (-2.62, .90, -.58, 2.35), (.92, .90, 2.28, 2.35)
    for name, fa, fb, gewicht in (('og_f_a', 'weiss', 'weiss', .5), ('og_f_b', 'pvc', 'lack', .45), ('og_f_c', 'lack', 'pvc', .35)):
        b = K.teil(name, 'og', rahmen=1, breite=BW, loch=loch2(RA, RB, 1.0), gewicht=gewicht, familie='fenster')
        fugen(b, GH)
        flick(b, RA, RB, 1.0)
        pfenster(b, RA, fa)
        pfenster(b, RB, fb)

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

    # Drei Hauseingänge: Betonvordach auf Wangen; Stahltür mit Blechdach und Rampe; verglaste Tür mit dünnem Dach auf zwei Rohren. Darüber das Treppenhausfenster
    ET = (.95, .16, 2.25, 2.26)

    def eingang(name, links, gewicht):
        b = K.teil(name, 'eg', art='tuer', rahmen=1, breite=BW, loch=loch2(EA, ET, SO + 1.0), gewicht=gewicht, boden=1)
        b.flachbis = .12
        fugen(b, EH)
        flick(b, EA, ET, SO + 1.0)
        pfenster(b, EA, links, gitter=links != 'pvc')
        sockel(b, (ET[0] - .02, ET[2] + .02))
        b.laibung(rechteck(*ET), .14, 'wandp')
        return b

    def treppenfenster(b, y0, art):
        r = rechteck(ET[0] + .05, y0, ET[2] - .05, EH - .12)
        wq(b, ET[0] + .05, y0, ET[2] - .05, EH - .12, .012, 'glasbau' if art == 'bau' else 'glas')
        b.zug([(.05, 0), (.05, .02), (0, .02), (0, 0)], r, 'beton' if art == 'bau' else 'pvc')
        if art != 'bau':
            for x in (ET[0] + .42, ET[2] - .42):
                b.quader(x - .025, y0, .012, x + .025, EH - .12, .03, 'pvc', ohne='hou')

    def aushang(b, x, y):
        """Zettelbrett neben der Tür"""
        wq(b, x, y, x + .35, y + .50, .012, 'zettel')
        b.zug([(.025, 0), (.025, .018), (0, .018)], rechteck(x, y, x + .35, y + .50), 'holz')

    VY = 2.50
    b = eingang('eg_tuer', 'weiss', 1.2)   # Stahltür in der Akzentfarbe, Betonvordach auf zwei Wangen, Glasbausteine, Aushang, Bank
    b.scheibe(rechteck(*ET), -.13, 'tuer')
    b.quader(ET[0] + .02, ET[1] + .0, -.13, ET[0] + .46, ET[3], -.115, 'tuer', ohne='h')            # fester schmaler Flügel
    b.quader(ET[0] + .50, ET[1] + 1.0, -.13, ET[0] + .53, ET[1] + 1.2, -.07, 'eisen', ohne='h')     # Griff
    b.quader(ET[0] + .56, ET[1] + 1.25, -.13, ET[0] + .68, ET[1] + 1.43, -.115, 'alu', ohne='h')    # Klingeltafel
    b.quader(ET[0] - .35, -.0, 0, ET[2] + .35, ET[1], 1.25, 'beton', ohne='hu')                     # Podest
    b.quader(ET[0] - .1, 0, 1.25, ET[2] + .1, ET[1] / 2, 1.55, 'beton', ohne='hu')                  # Stufe davor
    b.quader(ET[0] - .55, VY, 0, ET[2] + .55, VY + .13, 1.45, 'beton', ohne='h')                    # Vordach
    for x in (ET[0] - .42, ET[2] + .30):
        b.quader(x, ET[1], 0, x + .12, VY, 1.15, 'bruest', ohne='hou')                              # Wangen, gestrichen
    treppenfenster(b, VY + .28, 'bau')
    aushang(b, ET[2] + .58, 1.45)
    BXa, BXb = -.95, .42                   # Bank an der Wand links vom Eingang
    for x in (BXa + .08, BXb - .2):
        b.quader(x, 0, .12, x + .12, .40, .50, 'beton', ohne='hu')
    for z in (.10, .25, .40):
        b.quader(BXa, .40, z, BXb, .44, z + .11, 'holz')
    keller(b, -1.6)

    b = eingang('eg_tuer_blech', 'lack', 1.)   # graue Stahltür, eine Seite fest; Blechdach auf Streben, Geländer am Podest
    b.scheibe(rechteck(*ET), -.13, 'stahl')
    b.zug([(0, -.13), (0, -.10), (-.05, -.10), (-.05, -.125)], rechteck(*ET), 'stahl')
    b.quader(ET[0] + .42, ET[1], -.13, ET[0] + .47, ET[3], -.105, 'stahl', ohne='hou')
    for y0, y1 in ((.30, .95), (1.15, 1.92)):
        b.quader(ET[0] + .56, ET[1] + y0, -.13, ET[2] - .12, ET[1] + y1, -.115, 'stahl', ohne='h')
    b.quader(ET[0] + .50, ET[1] + .95, -.13, ET[0] + .525, ET[1] + 1.2, -.05, 'alu', ohne='h')
    b.quader(ET[0] + .13, ET[1] + 1.2, -.13, ET[0] + .31, ET[1] + 1.5, -.105, 'alu', ohne='h')      # Klingeltafel
    b.quader(ET[0] - .30, 0, 0, ET[2] + .30, ET[1], 1.30, 'beton', ohne='hu')
    b.quader(ET[0] - .30, 0, 1.30, ET[2] + .30, ET[1] / 2, 1.62, 'beton', ohne='hu')
    for sg in (1, -1):
        q = [(ET[0] - .32, VY - .06, 1.25), (ET[2] + .32, VY - .06, 1.25), (ET[2] + .32, VY + .22, 0), (ET[0] - .32, VY + .22, 0)]
        b.flaeche(q if sg > 0 else [(x, y - .01, z) for x, y, z in q[::-1]], 'well')
    b.quader(ET[0] - .33, VY - .11, 1.22, ET[2] + .33, VY - .05, 1.27, 'eisen')
    for x in (ET[0] - .26, ET[2] + .26):
        for dx in (-.02, .02):
            q = [(x + dx, VY - .55, 0), (x + dx, VY - .10, 1.12), (x + dx, VY - .05, 1.12), (x + dx, VY - .47, 0)]
            b.flaeche(q if dx < 0 else q[::-1], 'eisen')
        b.viereck((x - .02, VY - .55, 0), (x + .02, VY - .55, 0), (x + .02, VY - .10, 1.12), (x - .02, VY - .10, 1.12), 'eisen')
        b.stab((x, ET[1], 1.24), (x, ET[1] + .92, 1.24), .035, 'gelb')                               # Geländer
        b.stab((x, ET[1] + .92, .02), (x, ET[1] + .92, 1.24), .035, 'gelb')
        b.stab((x, ET[1] + .48, .02), (x, ET[1] + .48, 1.24), .025, 'gelb')
    treppenfenster(b, VY + .32, 'bau')
    aushang(b, ET[0] - .85, 1.45)
    keller(b, -1.6)

    b = eingang('eg_tuer_glas', 'pvc', .8)     # erneuerter Eingang: weiße Rahmentür mit Glas, Dach auf zwei Rohren, Papierkorb
    b.scheibe(rechteck(*ET), -.13, 'glas')
    b.zug([(0, -.13), (0, -.09), (-.06, -.09), (-.06, -.125)], rechteck(*ET), 'pvc')
    b.quader(ET[0] + .40, ET[1], -.13, ET[0] + .48, ET[3], -.095, 'pvc', ohne='hou')
    b.quader(ET[0] + .06, ET[1] + .06, -.13, ET[2] - .06, ET[1] + .58, -.105, 'pvc', ohne='h')
    b.quader(ET[0] + .06, ET[1] + 1.62, -.13, ET[2] - .06, ET[1] + 1.69, -.10, 'pvc', ohne='hlr')
    b.quader(ET[0] + .52, ET[1] + .85, -.13, ET[0] + .55, ET[1] + 1.35, -.05, 'alu', ohne='h')
    b.quader(ET[0] - .22, ET[1] + 1.15, 0, ET[0] - .06, ET[1] + 1.45, .03, 'alu', ohne='h')         # Klingeltafel an der Wand
    b.quader(ET[0] - .42, 0, 0, ET[2] + .42, ET[1], 1.35, 'beton', ohne='hu')
    b.quader(ET[0] - .20, 0, 1.35, ET[2] + .20, ET[1] / 2, 1.66, 'beton', ohne='hu')
    b.quader(ET[0] - .50, VY + .02, 0, ET[2] + .50, VY + .14, 1.40, 'beton', ohne='h')
    b.quader(ET[0] - .52, VY - .01, 1.38, ET[2] + .52, VY + .17, 1.42, 'bruest', ohne='h')
    for x in (ET[0] - .36, ET[2] + .36):
        b.dreh([(.04, 0), (.04, VY + .02 - ET[1])], x, 1.24, 7, 'alu', y0=ET[1])
    treppenfenster(b, VY + .32, 'glas')
    b.dreh([(.13, 0), (.16, .42), (.17, .44), (.13, .44), (.0, .38)], ET[2] + .72, .30, 8, 'eisen')
    keller(b, -1.6)

    # Laden in der Erdgeschosswohnung: großes Fenster mit Auslage, Tür im Hochparterre mit Stahltreppe und kleinem Vordach, Schild. Vier Sorten
    EL, ED = (-2.75, SO + .55, -.45, SO + 2.30), (1.05, SO + .02, 1.95, SO + 2.12)
    FS = (EL[0] - .08, EL[3] + .10, EL[2] + .08, EL[3] + .48)

    def laden(name, art, sm, gewicht):
        b = K.teil(name, 'eg', art='laden', rahmen=1, breite=BW, loch=loch2(EL, ED, SO + 1.0), boden=1, gewicht=gewicht)
        b.flachbis = .12
        if art not in K.mats:
            auslage(art, art, EL)
        fugen(b, EH)
        flick(b, EL, ED, SO + 1.0)
        sockel(b)
        b.laibung(rechteck(*EL), TF, 'wandp')
        bank(b, EL[0], EL[2], TF, y=EL[1])
        b.fenster(rechteck(*EL), TF, 'pvc', art, nx=3, ny=1, rb=.075)
        b.quader(FS[0], FS[1], 0, FS[2], FS[3], .10, sm, ohne='h')                                   # Leuchtkasten über dem Fenster
        Ld = rechteck(*ED)
        b.laibung(Ld, TF, 'wandp')
        b.scheibe(Ld, -TF + .01, 'pvc')
        b.scheibe(rechteck(ED[0] + .12, ED[1] + .95, ED[2] - .12, ED[3] - .12), -TF + .018, 'klar')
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
        b.stab((ED[0] - .13, SO + .95, .02), (ED[0] - .13, SO + .95, PZ - .03), .03, 'eisen')
        q = [(ED[0] - .25, ED[3] + .22, 0), (ED[0] - .25, ED[3] + .10, .85), (ED[2] + .25, ED[3] + .10, .85), (ED[2] + .25, ED[3] + .22, 0)]
        b.flaeche(q[::-1], 'well')
        b.flaeche(q, 'well')
        b.quader(ED[0] - .25, ED[3] + .06, .82, ED[2] + .25, ED[3] + .10, .86, 'eisen', ohne='h')

    ym, xm = (FS[1] + FS[3]) / 2, (FS[0] + FS[2]) / 2
    laden('eg_laden_apo', 'apo', schild('schild_apo', FS, (.80, .82, .78), (.03, .30, .12), [('24', xm + .30, ym, .27, 1, .15), ('+', xm - .55, ym, .32, 0, .3)], farbe2=(.55, .06, .05)), .4)
    laden('eg_laden_markt', 'markt', schild('schild_markt', FS, (.62, .09, .05), (.88, .85, .74), [('24/7', xm, ym, .27, 0, .14)]), .4)
    for nach, t1, t2 in (('', 'SALON', 'CAFE'), ('_k', 'САЛОН', 'КАФЕ')):
        laden('eg_laden_salon' + nach, 'salon', schild('schild_salon' + nach, FS, (.52, .10, .22), (.86, .84, .76), [(t1, xm, ym, .26, 0, .13)]), .35)
        laden('eg_laden_cafe' + nach, 'cafe', schild('schild_cafe' + nach, FS, (.07, .13, .10), (.80, .72, .52), [(t2, xm, ym, .26, 0, .13)]), .35)

    # ---------- Bänder ----------
    b = K.teil('band', 'band', breite=3.2)        # waagrechte Plattenfuge an jeder Geschossdecke
    wq(b, 0, -.03, 3.2, .03, .008, 'fuge')
    b = K.teil('lauf_decke', 'lauf', breite=3.2, ebene=list(range(1, 30)), anteil=.6, vorn=1, reihe='loggia')   # Deckenrand an der Loggienseite; mit ihm bekommt die Straßenseite die Loggien
    b.profil([(0, -.08), (.035, -.08), (.035, .08), (0, .08)], 0, 3.2, 'beton')
    b = K.teil('sims', 'sims', breite=3.2)        # vorstehende Dachplatte mit Blechkante
    b.profil([(0, -.16), (.30, -.16), (.30, -.03), (.32, -.03), (.32, .0), (0, .0)], 0, 3.2, 'beton')
    gasrohr(.35)

    # ---------- Dach ----------
    b = K.teil('dach_haus', 'dach', art='aufzug', nur='flach', gewicht=2)       # Aufzugsmaschinenhaus und Dachausstieg
    b.quader(-1.4, -.2, -1.2, 1.4, 2.25, 1.2, 'dachw', ohne='uo')
    b.quader(-1.55, 2.25, -1.35, 1.55, 2.37, 1.35, 'dachb')
    wq(b, -.9, .0, -.1, 1.85, 1.205, 'tuer')
    wq(b, .4, 1.2, 1.1, 1.7, 1.205, 'dunkel')
    b = K.teil('dach_luft', 'dach', art='luft', nur='flach', gewicht=3)         # Lüftungsschacht mit Betondeckel
    b.quader(-.6, -.2, -.3, .6, .85, .3, 'dachb', ohne='uo')
    b.quader(-.5, .85, -.2, .5, 1.0, .2, 'dunkel', ohne='uo')
    b.quader(-.7, 1.0, -.4, .7, 1.09, .4, 'dachb')
    b = K.teil('dach_antenne', 'dach', art='antenne', nur='flach', gewicht=1.5)
    antenne(b, 3.4)

    # ---------- Anbauten ----------
    b = K.teil('anbau_schuessel', 'anbau', platz='mitte', hoehe=1.55, anteil=.045, geschosse='og')   # am Pfeiler zwischen Fenster und Loggia, wo in jedem Feld Wand ist
    schuessel(b, c=(-.17, .05, .32), r=.27)
    b = K.teil('anbau_klima', 'anbau', platz='mitte', hoehe=.24, anteil=.15, geschosse='og', fern=1)   # Klimagerät am Pfeiler zwischen Fenster und Loggia
    klima(b, -.42, 0)

    # ---------- Kachelbare Flächen und Regeln ----------
    kachel('kies', 'kies', 'Gravel022', 1.1, hell=.74, grau=.55, nn=512)                     # Waschbeton: feiner Kies in der Plattenoberfläche
    kachel('fliese', 'fliese', 'rounded_square_tiled_wall', 2.0, hell=.80, grau=.3)  # Kleinmosaik der siebziger Jahre
    putzkachel('glatt')                                                              # gestrichene Platten: dieselbe Datei wie der Putz der Mietshäuser
    kachel('dach', 'pappe', 'bitumen', 6.0, hell=.5, orm=True, nn=512)               # Dachpappe
    wetter = {'abplatzen': -.6, 'feucht': .6, 'algen': .25, 'flecken': .8, 'laufspuren': .3}
    regeln = {
        'feld': [5.7, 7.0], 'geschoss': GH, 'erdgeschoss': EH, 'rand': .12,
        'wand': {'name': 'kies', 'kachel': 'kies', **wetter, 'gewicht': 3},
        'waende': [{'name': 'fliese', 'kachel': 'fliese', **wetter, 'gewicht': 2, 'farben': ['#d8c9a8', '#c9b79a', '#b8c4c8', '#c2a58c', '#d9d4c4', '#a9b8bc']},
                   {'name': 'farbe', 'kachel': 'glatt', 'abplatzen': -.6, 'feucht': .4, 'algen': .15, 'flecken': .4, 'laufspuren': .25, 'gewicht': 1.8, 'farben': ['#dfd2a6', '#d6bb9f', '#bfcdb8', '#d8dee2', '#e9e2d0', '#d2ab9b', '#c0cbd4', '#ebe8e0']}],
        'farben': {'wand': ['#b9b6ae', '#c4bfb2', '#a9a8a2', '#cfc8b6', '#bdb5a4', '#d3cfc4', '#b0b4b4'], 'akzent': ['#54748f', '#5c7a66', '#9c8658', '#83574b', '#6c7074', '#4c7c82', '#cdcac0', '#6c879b']},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farbe': '#8c8a86', 'farben': ['#8c8a86', '#77756f', '#9c988e', '#6c6c6a'], 'kamine': 2.3, 'attika': .45},
        'haus': {'breite': [70, 110], 'traufsprung': 0}, 'balkon': 0, 'edel': 0, 'band': 1, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': 0,
        'tueren': {'abstand': 19, 'mitte': 0, 'wand': 6.5}, 'hof': {'fenster': .9}, 'brandwand': {'farbe': '#9a968c'},
    }
    gemeinsam = ['og_l_offen', 'og_l_weiss', 'og_l_holz', 'og_f_a', 'og_f_b', 'og_f_c', 'eg_wohn_a', 'eg_wohn_b', 'eg_tuer', 'eg_tuer_blech', 'eg_tuer_glas', 'eg_laden_apo', 'eg_laden_markt']
    rest = ['band', 'lauf_decke', 'sims', 'lauf_gas', 'dach_haus', 'dach_luft', 'dach_antenne', 'anbau_schuessel', 'anbau_klima']
    kach = ['kies', 'fliese', 'glatt', 'dach']
    schluss([('osteuropa_platte', gemeinsam + ['eg_laden_salon', 'eg_laden_cafe'] + rest, regeln, kach), ('osteuropa_platte_kyr', gemeinsam + ['eg_laden_salon_k', 'eg_laden_cafe_k'] + rest, regeln, kach)])


for _name, _bau in (('alt', altbau), ('land', land), ('platte', platte)):
    if not NUR or _name in NUR:
        _bau()
