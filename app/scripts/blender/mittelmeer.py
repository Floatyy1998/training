# Bausatz Mittelmeer: Italien außerhalb Venedigs, Spanien, Portugal, Südfrankreich, Kroatien, Griechenland, türkische Westküste.
# Zwei Sätze mit je einem Teile-Bild, daraus je Land eigene Spielarten (eigene Regeln, Farben und Ladenwörter, gleiche Bilder und dieselbe Modelldatei):
#   Satz Stadt: mittelmeer (Italien), _spanien, _frankreich, _kroatien (heller Kalkstein), _azulejo (Portugal: Fliesen, Eisenbalkone); mit Dachterrassen _flach (Südspanien), _flach_it (Sizilien, Apulien), _griechenland, _tuerkei
#   Satz Dorf: mittelmeer_dorf (Italien), _dorf_es, _dorf_gr, _dorf_tr, _toskana (Bruchstein und Ocker, weite Sparrentraufe), _provence (Génoise, blasse Läden), _dalmatien (heller Kalkstein, grüne Läden), _mallorca, _stein (ohne Sprache),
#     _ligurien (bunt, gemalte Rahmen), _amalfi (Pastell, Bogentüren, Kuppeldächer), _weiss und _weiss_it (gekalkte Würfel: Ibiza, Ostuni), _pueblo und _pueblo_pt (weiße Dörfer mit Gittern und Farbsockel: Andalusien, Alentejo, Algarve)
# Aufruf: blender -b --factory-startup -P mittelmeer.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]     RAMPE_NUR=stadt|dorf backt nur einen der beiden Sätze, RAMPE_NUR=kacheln schreibt nur die eigenen Wand- und Dachbilder
import json, math, os, sys, tempfile
import bmesh
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, Knoten, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb

a = argumente()
NUR = os.environ.get('RAMPE_NUR', '')
DACHTON = ['#ffffff', '#f4e6da', '#fff2e2', '#e8d8ca', '#fbeadc', '#eee0d4', '#ffffff', '#e2d0c0']   # je Haus ein Ton: alte und neuere, hellere und dunklere Ziegeldächer nebeneinander
V = lambda *p: np.array(p, float)
DRECK = (.135, .10, .072)
ECKB = .17     # halbe Breite der Eckquader
K = None
LOSE = ('ton', 'laub', 'laubkern', 'bluete', 'oleander', 'obst', 'kiste')     # Töpfe und Stiegen: im flachen Fernbild weg
SCHRIFTEN = {'id': 'Playfair Display SC, Poppins, Noto Sans Math', 'quelle': 'https://github.com/google/fonts, https://github.com/notofonts', 'lizenz': 'SIL OFL 1.1 (nur gerenderte Wörter der Ladenschilder sind im Bild, die Schriften selbst werden nicht ausgeliefert)'}
ZP = .21       # Teilung der modellierten Hohlziegel an Traufe, Vordach und Kamin
DICKE = .05    # Stärke der Dachfläche (regeln.dach.dicke): so liegen die Traufziegel genau darauf


def verbunden(kit, backe):
    """Alle Teile als EIN verbundenes Netz backen statt nacheinander: Blender richtet sonst für jedes Teil die ganze Szene neu ein. Die Stoffe rechnen im Raum
    des einzelnen Teils (Fugen, Streifen): das Abbild trägt diesen Ort je Ecke als Zahl mit, und die Stoffe lesen ihn für die Dauer des Backens von dort.
    Im flachen Fernbild (aktiv) fehlt alles, was weit vor der Wand steht: Balkone, Markisen, Vordächer und Töpfe lägen dort plattgedrückt auf der Wand"""
    def los(art, bild, proben, obs, aktiv=None, rand=8, **kw):
        if len(obs) < 2:
            return backe(art, bild, proben, obs, aktiv=aktiv, rand=rand, **kw)
        for o in bpy.context.selected_objects:
            o.select_set(False)
        kopien, rolle, stoff = [], {b.ob: b.rolle for b in kit.teile}, {m['i']: n for n, m in kit.mats.items()}
        for o in obs:
            c = o.copy()
            c.data = o.data.copy()
            kit.sc.collection.objects.link(c)
            c.select_set(True)
            kopien.append(c)
            if aktiv is not None and rolle.get(o) in ('eg', 'og'):
                bm = bmesh.new()
                bm.from_mesh(c.data)
                weg = []
                for f in bm.faces:
                    vor, hoch, m = max(-v.co.y for v in f.verts), max(v.co.z for v in f.verts), stoff[f.material_index]
                    if vor > .24 and (hoch > .3 or m in LOSE or rolle[o] == 'og') or m in LOSE and vor > .10:      # Stufen am Boden bleiben, sonst schwebt die Tür
                        weg.append(f)
                bmesh.ops.delete(bm, geom=weg, context='FACES')
                bm.to_mesh(c.data)
                bm.free()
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


def boden_tief(wand):
    """Der Boden, der beim Backen vor einem Teil liegt, auf den Fuß des Teils statt auf Schwellenhöhe: Stufen unter der Schwelle lägen sonst unter diesem Boden und würden schwarz"""
    def los(b, versatz, lo, hi):
        ob = wand(b, versatz, lo, hi)
        if ob and b.meta.get('boden') and lo[1] < -.02:
            boden = [p for p in ob.data.polygons if min(ob.data.vertices[i].co.y for i in p.vertices) < -2.9]      # nur der Boden reicht drei Meter vor die Wand
            assert len(boden) == 1, b.name
            for i in boden[0].vertices:
                ob.data.vertices[i].co.z = lo[1]
        return ob
    return los


# ---------- eigene Materialien ----------
def stein_mat(name, tex, breite, hell, farbe, fugen=None, dichte=1., patina=.45, moos=0., schmutz=.8, streifen=.55):
    """Werkstein aus einem Foto, farblos gestellt und neu getönt. fugen = (Lagenhöhe, Quaderlänge, Fugenbreite): eingeschnittene Lager- und versetzte Stoßfugen wie beim Fugenputz der Erdgeschosse"""
    k = K._neu(name, None, dichte)
    c = k.farbmal(k.farbmal(k.bild(K._tex(tex, 'color'), breite), tuple(float(hell / max(x, .02)) for x in K._mittel(tex))), farbe)
    r = k.spanne(k.grau(k.bild(K._tex(tex, 'rough'), breite, True)), 0, 1, .64, .88)
    if patina:
        pt = k.spanne(k.plus(k.rauschen(1.6, 4, .6, versatz=11.3), k.mal(k.rauschen(9, 3, versatz=12.9), .25)), .52, .80, 0, patina, weich=True)
        c = k.mix(pt, c, (.20, .19, .17))
    m = None
    if fugen:
        hoch, lang, fb = fugen
        reihe = k.math('FLOOR', k.math('DIVIDE', k.y, hoch))
        fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, hoch)), .5))
        fx = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.plus(k.math('DIVIDE', k.x, lang), k.mal(k.math('MODULO', k.math('ABSOLUTE', reihe), 2.), .5))), .5))
        m = k.math('MAXIMUM', k.spanne(fy, .5 - fb / 2 / hoch, .5, 0, 1), k.spanne(fx, .5 - fb * .6 / 2 / lang, .5, 0, 1))   # 1 in der Fuge
        # jeder Quader eine Spur anders: das Rauschen wird an der Quadermitte abgelesen
        c = k.farbmal(c, k.vek(*[k.spanne(m, 0, 1, 1., .40)] * 3))
    c, r, nrm = K._altern(k, c, r, schmutz, .13, streifen, moos, DRECK, .006, 0, None)
    if m is not None:
        nrm = k.relief(k.math('SUBTRACT', 1., m), 1., .024, nrm)
    nrm = k.relief(k.grau(k.bild(K._tex(tex, 'disp'), breite, True)), .45, .012, nrm)
    k.fertig(c, r, nrm)
    return name


def genoise_mat(name, unten=False, p=.1575, h=.075, yoff=.07, R=.066, wand=.015):
    """Génoise: Reihen vermörtelter Hohlziegel unter der Traufe, von vorn als Bögen über dunklen Höhlungen zu sehen. unten: Untersicht einer Reihe"""
    k = K._neu(name, None, 1.)
    yy = k.plus(k.y, yoff + (.012 if unten else 0.))
    reihe = k.math('FLOOR', k.math('DIVIDE', yy, h))
    u = k.mal(k.math('SUBTRACT', k.math('FRACT', k.plus(k.math('DIVIDE', k.x, p), k.mal(k.math('MODULO', k.math('ABSOLUTE', reihe), 2.), .5))), .5), p)
    if unten:
        d = k.math('ABSOLUTE', u)
    else:
        v = k.mal(k.math('FRACT', k.math('DIVIDE', yy, h)), h)
        d = k.math('SQRT', k.plus(k.math('POWER', u, 2.), k.math('POWER', v, 2.)))
    ring = k.mal(k.spanne(d, R - wand - .003, R - wand, 0, 1), k.spanne(d, R, R + .003, 1, 0))
    hohl = k.spanne(d, R - wand - .003, R - wand, 1, 0)
    ton = k.mix(k.spanne(k.rauschen(2.6, 2, versatz=3.3), .3, .7), (.42, .17, .08), (.64, .33, .17))
    moertel = k.mix(k.spanne(k.rauschen(6, 3, versatz=1.2), .3, .7), (.50, .45, .36), (.66, .61, .50))
    c = k.mix(k.mal(hohl, .8), k.mix(ring, moertel, ton), (.07, .055, .045))
    c, r, nrm = K._altern(k, c, .9, .7, .1, .45, 0, DRECK, .004, 0, None)
    nrm = k.relief(k.plus(ring, k.mal(k.math('SUBTRACT', 1., hohl), .6)), 1., .02, nrm)
    k.fertig(c, r, nrm)
    return name


def streifen_mat(name, breite=.13, tint='akzent'):
    """Markisenstoff: Ton in Ton gestreift, die Farbe kommt vom Haus"""
    k = K._neu(name, tint, .5)
    s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, breite * 2)), .5)), .24, .26, 0, 1)
    c = k.mix(s, (.92, .90, .84), (.50, .50, .50))
    c, r, nrm = K._altern(k, c, .88, .45, .1, .35, 0, DRECK, .003, 0, None)
    k.fertig(c, r, nrm)
    return name


def klima_mat(name, cx, cy, rad=.2):
    """Vorderseite eines Klimageräts: helles Blech mit rundem Lüftergitter"""
    k = K._neu(name, None, .8)
    d = k.math('SQRT', k.plus(k.math('POWER', k.math('SUBTRACT', k.x, cx), 2.), k.math('POWER', k.math('SUBTRACT', k.y, cy), 2.)))
    rund = k.spanne(d, rad - .008, rad, 1, 0)
    ringe = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', d, .022)), .5)), .18, .3, .25, 1.)
    nabe = k.spanne(d, .045, .05, 1, 0)
    c = k.mix(rund, (.70, .70, .66), k.farbmal((.11, .11, .12), k.vek(ringe, ringe, ringe)))
    c = k.mix(nabe, c, (.55, .55, .53))
    c, r, nrm = K._altern(k, c, .5, .6, .08, .6, 0, DRECK, .004, 0, None)
    nrm = k.relief(k.math('SUBTRACT', 1., rund), 1., .012, nrm)
    k.fertig(c, r, nrm)
    return name


def laub_mat(name):
    """Dunkles Laub von Geranien und Oleander; die Blüten sitzen als eigene Plättchen darauf"""
    k = K._neu(name, None, .8)
    c = k.mix(k.spanne(k.rauschen(38, 3, versatz=2.2), .3, .7), (.026, .050, .016), (.085, .135, .042))
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(9, 2, versatz=6.4), .3, .7, .7, 1.3)] * 3))
    k.fertig(c, .75, k.relief(k.rauschen(46, 3, versatz=9.9), 1., .02))
    return name


def schilf_mat(name):
    """Schilfmatte als Sonnenschutz über der Pergola: Halme laufen von der Wand weg, alle paar Handbreit ein Bindedraht"""
    k = K._neu(name, None, .8)
    halm = k.spanne(k.rauschen(90, 2, .5, sz=.02, versatz=4.1), .3, .7)
    c = k.mix(halm, (.36, .27, .13), (.66, .54, .31))
    c = k.mix(k.mal(k.spanne(k.rauschen(2.2, 3, versatz=8.3), .45, .75), .5), c, (.30, .25, .17))   # vergraute Stellen
    draht = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.z, .32)), .5)), .465, .5, 0, 1)
    c = k.mix(k.mal(draht, .6), c, (.10, .08, .06))
    nrm = k.relief(halm, 1., .008)
    k.fertig(c, .85, nrm)
    return name


def fugen_kachel(schluessel, tex, breite, reihen=6, steine=2, hell=.82, n=1024, f=.024, tiefe=.024):
    """Kachelbares Wandbild für das Erdgeschoss: Quaderputz mit eingeschnittenen Lagerfugen und versetzten Stoßfugen, farblos gestellt wie der Wandputz.
    Entsteht aus einem Foto der Sammlung; die Fugen kommen als Schatten ins Farbbild und als Kerbe ins Reliefbild"""
    lin = von_srgb(lade(K._tex(tex, 'color'), n)[:, :, :3])
    lin = (lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) - 1) * .4 * hell + hell
    putz = von_srgb(lade(K._tex('yellow_plaster', 'color'), n)[:, :, :3])
    lin = lin * (.55 + .45 * putz / np.maximum(putz.reshape(-1, 3).mean(0), .02))
    y, x = np.meshgrid((np.arange(n) + .5) / n * breite, (np.arange(n) + .5) / n * breite, indexing='ij')   # Meter, Zeile 0 ist unten
    p, q = breite / reihen, breite / steine
    ry = (y / p + .5) % 1. - .5                                        # Lage zur nächsten Lagerfuge, in Reihenhöhen
    reihe = np.floor(y / p)
    rx = ((x / q + (reihe % 2) * .5) + .5) % 1. - .5                   # Lage zur nächsten Stoßfuge, jede zweite Reihe versetzt
    gy, gx = np.clip(1 - np.abs(ry) * p / f, 0, 1), np.clip(1 - np.abs(rx) * q / (f * .55), 0, 1)
    stein = np.floor(x / q + (reihe % 2) * .5) * 7.13 + reihe * 3.71   # jeder Quader eine Spur anders
    ton = 1 + (np.sin(stein * 12.9898) * 43758.5453 % 1. - .5) * .05
    lin = lin * ton[:, :, None] * (1 - .66 * np.maximum(gy, gx * .7) ** .8)[:, :, None]
    lin = lin * (1 + .10 * np.clip(1 - np.abs(ry * p + f * 1.5) / f, 0, 1))[:, :, None]   # helle Kante unter der Fuge, wo das Licht aufliegt
    c = nach_srgb(lin).astype(np.float32)
    name = 'mittelmeer_%s' % schluessel
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    nm = lade(K._tex(tex, 'normal'), n, True)[:, :, :3] * 2 - 1
    st = tiefe / f
    nm[:, :, 1] -= np.where(gy > 0, np.sign(ry), 0) * st * .45
    nm[:, :, 0] -= np.where((gx > 0) & (gy <= 0), np.sign(rx), 0) * st * .4
    nm = nm / np.linalg.norm(nm, axis=2, keepdims=True)
    schreibe(os.path.join(K.aus, name + '_n.webp'), (nm * .5 + .5).astype(np.float32), 92)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'n': name + '_n.webp', 'breite': breite}


def tiefpass(a, sigma):
    """Weichgezeichnetes Bild (h, w), das an den Rändern nahtlos weiterläuft; sigma als Anteil der Kantenlänge"""
    n = a.shape[0]
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2
    return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (math.pi * sigma * n) ** 2 * f)))


def eigene_kachel(schluessel, tex, breite, name, hell=None, relief=1., n=1024, satt=1., kontrast=1., eben=0., ton=(1., 1., 1.), daempfen=()):
    """Wie K.kachel, aber unter eigenem Dateinamen und nachgearbeitet, für Fotos, die erst nach einer Korrektur passen.
    hell: mittlere Helligkeit, das Foto wird dabei farblos im Mittel. satt: wie viel von den eigenen Farbflecken bleibt. kontrast: Hell und Dunkel um das Mittel.
    eben: nimmt große helle und dunkle Wolken heraus, an denen das Auge die Wiederholung erkennt. relief 1: das gemeinsame Reliefbild des Fotos wird mitbenutzt. daempfen: [(x0, y0, x1, y1, Faktor)] in Anteilen von links oben, für einzelne Steine, die durch ihre Helligkeit die Wiederholung verraten"""
    c = lade(K._tex(tex, 'color'), n)[:, :, :3]
    for x0, y0, x1, y1, f in daempfen:
        X, Y = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n)
        if c[int(n * (1 - y1)):int(n * (1 - y0)), int(n * x0):int(n * x1)].mean() > c[int(n * y0):int(n * y1), int(n * x0):int(n * x1)].mean():      # Bildzeilen laufen je nach Laderoutine von unten: der helle Stein zeigt es
            y0, y1 = 1 - y1, 1 - y0
        w = np.clip(np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)) / .012 + .5, 0, 1)[:, :, None]
        c = nach_srgb(von_srgb(c) * (1 - w * (1 - f))).astype(np.float32)
    if hell:
        lin = von_srgb(c)
        rel = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02)
        lum = (rel * np.array([.3, .59, .11], np.float32)).sum(2, keepdims=True)
        rel = lum + (rel - lum) * satt
        if eben:
            rel = rel / np.maximum(tiefpass(lum[:, :, 0], .09), .2)[:, :, None] ** eben
        rel = np.maximum(1 + (rel / rel.mean() - 1) * kontrast, .04)
        c = nach_srgb(np.clip(rel * hell * np.array(ton, np.float32), 0, 1)).astype(np.float32)
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    nm = lade(K._tex(tex, 'normal'), n, True)[:, :, :3]
    nn = (tex if relief == 1. else name) + '_n.webp'
    if relief != 1.:
        nm = nm * 2 - 1
        nm[:, :, :2] *= relief
        nm = (nm / np.linalg.norm(nm, axis=2, keepdims=True) * .5 + .5).astype(np.float32)
    schreibe(os.path.join(K.aus, nn), nm, 92)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'n': nn, 'breite': breite}


def fliesen_relief(n, je, tiefe=.5):
    """Reliefbild für `je` x `je` Fliesen: glatt, nur die Fugen sind eingesenkt und jede Fliese liegt eine Spur schief"""
    q = n // je
    y, x = np.meshgrid((np.arange(n) % q + .5) / q, (np.arange(n) % q + .5) / q, indexing='ij')
    k = 1.6 / q
    kippe = np.random.RandomState(5).rand(je, je, 2).repeat(q, 0).repeat(q, 1) - .5
    nx = np.where(x < k * 2, tiefe, np.where(x > 1 - k * 2, -tiefe, 0)) + kippe[:, :, 0] * .05
    ny = np.where(y < k * 2, tiefe, np.where(y > 1 - k * 2, -tiefe, 0)) + kippe[:, :, 1] * .05
    v = np.stack([nx, ny, np.ones_like(nx)], 2)
    return (v / np.linalg.norm(v, axis=2, keepdims=True) * .5 + .5).astype(np.float32)


def fliesen_ton(lin, je, saat):
    """Jede Fliese eine Spur heller oder dunkler gebrannt, die Fugen grau"""
    n = lin.shape[0]
    q = n // je
    ton = np.random.RandomState(saat).rand(je, je).repeat(q, 0).repeat(q, 1)[:, :, None]
    d = np.minimum(np.arange(n) % q, q - 1 - np.arange(n) % q)
    fuge = (np.minimum(d[:, None], d[None, :]) < max(1, round(q * .012)))[:, :, None]
    return np.where(fuge, lin * .62, lin * (.90 + .16 * ton))


def azulejo_blau(schluessel, name, n=1024):
    """Blau-weiße Fliesen aus dem Foto der Sammlung; das grelle Druckerblau wird zu Kobaltblau auf gebrochenem Weiß"""
    lin = von_srgb(lade(K._tex('Tiles101', 'color'), n)[:, :, :3])
    t = np.clip(1 - lin[:, :, :1] / .82, 0, 1) ** .8
    lin = (np.array([.74, .73, .67], np.float32) * (1 - t) + np.array([.055, .12, .30], np.float32) * t)
    schreibe(os.path.join(K.aus, name + '_c.webp'), (c := nach_srgb(fliesen_ton(lin, 8, 3)).astype(np.float32)), 86)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 84)
    schreibe(os.path.join(K.aus, name + '_n.webp'), fliesen_relief(n, 8), 90)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'n': name + '_n.webp', 'breite': 1.0}


def azulejo_muster(schluessel, name, n=512, je=8):
    """Selbst gezeichnete Fliesen nach Art der Lissabonner Fassaden: vier Fliesen ergeben einen Stern im Ring, an den Ecken Rauten. Heller Grund, dunkle Zeichnung, die Farbe kommt vom Haus"""
    N, m = n * 4, je // 2
    y, x = np.meshgrid(((np.arange(N) + .5) / N * m) % 1. * 2 - 1, ((np.arange(N) + .5) / N * m) % 1. * 2 - 1, indexing='ij')   # ein Feld aus 2 x 2 Fliesen, Mitte bei 0
    r, w = np.hypot(x, y), np.arctan2(y, x)
    ex, ey = 1 - np.abs(x), 1 - np.abs(y)                 # Abstand zur nächsten Feldecke
    e, we = np.hypot(ex, ey), np.arctan2(ey, ex)
    bild = np.ones((N, N))
    def male(wo, ton):
        bild[wo] = ton
    male((r > .60) & (r < .74), .34)                                        # Ring
    male((r > .645) & (r < .695) & (np.cos(w * 24) > .1), .92)             # Perlen im Ring
    male(r < .50 * (.42 + .58 * np.abs(np.cos(w * 4)) ** .7), .34)         # Blüte mit acht Blättern
    male(r < .34 * (.30 + .70 * np.abs(np.cos(w * 4)) ** .9), .70)         # Blattmitten
    male(r < .10, .26)
    male((ex + ey > .34) & (ex + ey < .44), .34)                            # Raute an den Ecken
    male(e < .22 * (.45 + .55 * np.abs(np.cos(we * 2))), .30)
    male((np.minimum(np.abs(x), np.abs(y)) < .055 + .05 * np.sin(np.clip((np.maximum(np.abs(x), np.abs(y)) - .76) / .24, 0, 1) * math.pi)) & (np.maximum(np.abs(x), np.abs(y)) > .78), .42)   # Verbindung zwischen den Feldern
    lin = bild.reshape(n, 4, n, 4).mean((1, 3))[:, :, None] * np.array([.80, .80, .78], np.float32)
    c = nach_srgb(fliesen_ton(lin, je, 11)).astype(np.float32)
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    schreibe(os.path.join(K.aus, name + '_n.webp'), fliesen_relief(n, je), 90)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'n': name + '_n.webp', 'breite': .14 * je}


def brand(k, v):
    """Farbe eines Hohlziegels nach einer Zahl von 0 bis 1: dunkel verwittert, rotbraun, Ziegelrot, sandfarben, fast blass, wie auf alten Dächern bunt gemischt"""
    toene = [(0., (.150, .086, .060)), (.16, (.290, .150, .096)), (.45, (.425, .226, .142)), (.80, (.530, .315, .208)), (1., (.660, .465, .335))]
    c = toene[0][1]
    for (a0, _), (a1, f) in zip(toene, toene[1:]):
        c = k.mix(k.spanne(v, a0, a1), c, f)
    return c


def flechten(k, c, grau, gelb):
    """Krusten auf der Sonnenseite: viel Graues, wenig Gelbes"""
    return k.mix(k.mal(gelb, .60), k.mix(k.mal(grau, .60), c, (.42, .40, .335)), (.42, .30, .095))


def dach_kachel(schluessel, p=.2, q=.4, spalten=16, reihen=8, n=1024):
    """Deckung aus einzeln modellierten Hohlziegeln (Mönch und Nonne) von oben aufgenommen: jeder liegt eine Spur anders und hat seinen eigenen Brand, darauf Algen in den Rinnen und Flechtenkrusten.
    Die Teilung .2 x .4 m ist die, in der die 3D-Welt einzelne Ziegel nachtönt (DACH in worldkit3.ts); so fällt jeder Tonwechsel auf einen Ziegel. Kachelt nahtlos: alles Rauschen läuft auf einem Ring"""
    L, wurf = spalten * p, np.random.RandomState(11).rand(spalten, reihen, 2, 6)
    ecken, flaechen, marken = [], [], []
    nu, nv = 10, 5
    for i in range(-1, spalten + 1):
        for j in range(-2, reihen + 1):
            for hohl in (0, 1):
                z = wurf[i % spalten, j % reihen, hohl]
                xm, y0 = (i + (0 if hohl else .5)) * p + (z[0] - .5) * .016, j * q + (z[1] - .5) * .035 - (.05 if z[5] > .97 and not hohl else 0)
                dreh, heb, o = (z[2] - .5) * .055, z[3] * .008, len(ecken)
                for b in range(nv + 1):
                    t = b / nv
                    w, h = (.078 + .012 * t, .046) if hohl else (.079 - .014 * t, .064 - .012 * t)
                    for u in range(nu + 1):
                        a2 = math.pi * u / nu
                        x, y, zz = w * math.cos(a2), t * .53, (-h if hohl else h) * math.sin(a2) + heb + .021 * (1 - t) + (.004 if hohl else 0)
                        ecken.append((xm + x - dreh * (y - .2), y0 + y + dreh * x, zz))
                        marken.append((z[4], t, float(hohl), math.sin(a2)))
                for b in range(nv):
                    for u in range(nu):
                        a3 = o + b * (nu + 1) + u
                        flaechen.append((a3, a3 + nu + 1, a3 + nu + 2, a3 + 1) if not hohl else (a3, a3 + 1, a3 + nu + 2, a3 + nu + 1))
    me = bpy.data.meshes.new('dachbild')
    me.from_pydata(ecken, [], flaechen)
    me.attributes.new('marke', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.array(marken, np.float32).ravel())
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    sc = bpy.data.scenes.new('dachbild')
    ob, cam = bpy.data.objects.new('dachbild', me), bpy.data.objects.new('dachkamera', bpy.data.cameras.new('dachkamera'))
    cam.data.type, cam.data.ortho_scale, cam.location = 'ORTHO', L, (L / 2, L / 2, 4)
    sc.collection.objects.link(ob)
    sc.collection.objects.link(cam)
    sc.camera, sc.render.engine = cam, 'CYCLES'
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = K.sc.cycles.device, 64, False
    sc.render.resolution_x = sc.render.resolution_y = n * 2
    sc.render.image_settings.file_format = 'PNG'
    m = bpy.data.materials.new('dachbild')
    me.materials.append(m)
    k = Knoten(m)
    ort = k.n('ShaderNodeSeparateXYZ')
    k.setze(ort.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Position'])
    R = L / 2 / math.pi
    ring = lambda v, art: k.mal(k.math(art, k.math('DIVIDE', v, R)), R)

    def rausch(mass, fein=3., v=0.):
        w = k.n('ShaderNodeTexNoise', noise_dimensions='4D')
        k.setze(w.inputs['Vector'], k.vek(k.plus(ring(ort.outputs[0], 'COSINE'), v), ring(ort.outputs[0], 'SINE'), ring(ort.outputs[1], 'COSINE')))
        k.setze(w.inputs['W'], k.plus(ring(ort.outputs[1], 'SINE'), v * .6))
        w.inputs['Scale'].default_value, w.inputs['Detail'].default_value = mass, fein
        return w.outputs[0]
    at = k.n('ShaderNodeAttribute', attribute_name='marke')
    mk = k.n('ShaderNodeSeparateColor')
    k.setze(mk.inputs[0], at.outputs['Color'])
    grau3 = lambda v: k.vek(v, v, v)
    c = brand(k, mk.outputs[0])
    c = k.farbmal(c, grau3(k.spanne(rausch(8., 3.), .3, .7, .78, 1.20)))
    c = k.farbmal(c, grau3(k.spanne(rausch(75., 3., 3.1), .3, .7, .82, 1.16)))
    c = k.mix(k.spanne(k.plus(rausch(3.4, 4., 5.2), k.mal(mk.outputs[2], .10)), .53, .70, 0, .62), c, (.080, .066, .050))      # Algen und Ruß, zuerst in den Rinnen
    c = k.farbmal(c, grau3(k.spanne(mk.outputs[1], .0, .07, .70, 1.)))
    c = flechten(k, c, k.mal(k.spanne(rausch(46., 7., 7.7), .50, .66), k.spanne(rausch(2.3, 4., 1.3), .44, .66)), k.mal(k.spanne(rausch(58., 6., 9.4), .55, .66), k.spanne(rausch(2.9, 4., 4.6), .53, .68)))
    c = k.farbmal(c, grau3(k.mal(k.mix(mk.outputs[2], k.spanne(at.outputs['Alpha'], .10, .85, .30, 1.10), (.27, .27, .27)), k.spanne(mk.outputs[1], .58, .75, 1., .42))))      # Schatten an den Flanken, in den Rinnen und unter dem Rand des nächsten Ziegels: so bleibt die Welle auch aus der Ferne lesbar
    nrm = k.relief(k.plus(k.mal(rausch(55., 4., 2.2), .7), k.mal(rausch(14., 3., 6.1), .6)), .55, .006)
    um = k.n('ShaderNodeVectorMath', operation='MULTIPLY_ADD')
    k.setze(um.inputs[0], nrm)
    um.inputs[1].default_value = um.inputs[2].default_value = (.5, .5, .5)
    licht = k.n('ShaderNodeEmission')
    k.t.links.new(licht.outputs[0], k.out.inputs[0])
    ordner = tempfile.mkdtemp(prefix='mittelmeer_dach_')
    bilder = {}
    for art, quelle, sicht in (('c', c, 'Standard'), ('n', um.outputs[0], 'Raw')):
        k.setze(licht.inputs[0], quelle)
        sc.view_settings.view_transform = sicht
        bilder[art] = sc.render.filepath = os.path.join(ordner, art + '.png')
        bpy.ops.render.render(write_still=True, scene=sc.name)
    for x in (ob, cam):
        bpy.data.objects.remove(x)
    bpy.data.scenes.remove(sc)
    name = 'mittelmeer_%s' % schluessel
    c = halb(lade(bilder['c'])[:, :, :3])
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 86)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 84)
    nm = halb(lade(bilder['n'], daten=True)[:, :, :3]) * 2 - 1
    nm = nm / np.maximum(np.linalg.norm(nm, axis=2, keepdims=True), 1e-4)
    schreibe(os.path.join(K.aus, name + '_n.webp'), (nm * .5 + .5).astype(np.float32), 88)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'n': name + '_n.webp', 'breite': L}
    K.quellen['dachziegel'] = {'id': 'dachziegel', 'quelle': 'eigenes Modell (scripts/blender/mittelmeer.py, dach_kachel)', 'lizenz': 'eigen'}


def ziegel_mat(name, p=ZP):
    """Einzelne Hohlziegel an Traufe, First, Vordach und Kamin: jeder anders gebrannt, mit Flechten, in denselben Tönen wie das Dachbild. p: Teilung entlang x"""
    k = K._neu(name, None, .8)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, p)), 4., 0.))
    c = brand(k, k.spanne(w.outputs['Value'], 0, 1, .10, 1.))
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(10, 3, versatz=4.4), .25, .75, .80, 1.18)] * 3))
    c = flechten(k, c, k.mal(k.spanne(k.rauschen(26, 5, versatz=7.7), .53, .60), k.spanne(k.rauschen(2.4, 3, versatz=1.3), .42, .58)), k.mal(k.spanne(k.rauschen(31, 5, versatz=9.4), .57, .62), k.spanne(k.rauschen(2.9, 3, versatz=4.6), .52, .62)))
    c, r, nrm = K._altern(k, c, .93, .40, .08, .12, 0, DRECK, 0, 0, None)
    k.fertig(c, r, k.relief(k.rauschen(55, 4, versatz=2.2), .55, .005, nrm))
    return name


def ziegelreihe(b, x0, n, U, O, h=.068, hs=.026, r=.083, seg=4, saat=1, p=ZP):
    """n Hohlziegel nebeneinander ab x0, von der Kante U = (z, y) hinauf nach O = (z, y); jeder liegt eine Spur anders. Vorn offen: der gebogene Rand über der dunklen Höhlung macht die Wellenkante der Traufe"""
    rs, w = np.random.RandomState(saat), [math.pi * q / seg for q in range(seg + 1)]
    for i in range(n):
        j = rs.rand(4) - .5
        xm, zu, yu, ru = x0 + (i + .5) * p + j[0] * .014, U[0] + j[1] * .034, U[1] + j[2] * .010, r + j[3] * .008
        unten = lambda t, f=1.: (xm + ru * f * math.cos(t), yu + h * f * math.sin(t), zu)
        oben = lambda t: (xm + j[2] * .02 + ru * .86 * math.cos(t), O[1] + hs * math.sin(t), O[0])
        for t0, t1 in zip(w, w[1:]):
            b.viereck(unten(t1), unten(t0), oben(t0), oben(t1), 'ziegel')
            b.viereck(unten(t1, .78), unten(t0, .78), unten(t0), unten(t1), 'ziegel')
        b.flaeche([unten(t, .78) for t in w], 'hohl')
        b.viereck((xm - ru, yu, zu - .09), (xm + ru, yu, zu - .09), (xm + ru, yu, zu), (xm - ru, yu, zu), 'hohl')


def traufziegel(b, n, ueberstand, neigung, saat=3):
    """Die unterste Ziegelreihe auf der Dachkante, für Traufgesimse (traufe=1): sitzt genau auf der Fläche, die worldkitbau.ts mit diesem Überstand und dieser Neigung legt"""
    tan = math.tan(math.radians(neigung))
    y = lambda z: DICKE * math.hypot(1, tan) - z * tan
    ziegelreihe(b, 0, n, (ueberstand + .045, y(ueberstand + .045) - .008), (ueberstand - .22, y(ueberstand - .22)), saat=saat)


def firstziegel():
    """Zwei Hohlziegel auf dem First, einer über den anderen geschoben, in Mörtel gelegt. x läuft den First entlang, y = 0 ist die Firstlinie"""
    b = K.teil('dach_first', 'dach_first', breite=.8)
    rs, w = np.random.RandomState(5), [math.pi * q / 5 for q in range(6)]
    for i in (0, 1):
        j = rs.rand(3) - .5
        xa, xb, dy, dz = i * .4 - .02 + j[0] * .02, i * .4 + .41, j[1] * .012, j[2] * .014
        P = lambda x, t, r, h: (x, -.040 + dy + h * math.sin(t), dz + r * math.cos(t))
        A, B, I = (lambda t: P(xa, t, .118, .094)), (lambda t: P(xb, t, .100, .076)), (lambda t: P(xa, t, .098, .074))
        for t0, t1 in zip(w, w[1:]):
            b.viereck(A(t0), B(t0), B(t1), A(t1), 'firstziegel')
            b.viereck(I(t0), A(t0), A(t1), I(t1), 'firstziegel')
        b.flaeche([I(t) for t in w], 'hohl')
        b.flaeche([B(t) for t in w][::-1], 'hohl')


# ---------- Läden: Schrift, Schilder, Auslagen ----------
def schriftbogen(worte):
    """Ein Bild mit bis zu 64 Wörtern in 4 Spalten und 16 Zeilen, weiß auf schwarz, jedes Feld 8:1; die Schilder holen sich ihr Feld daraus (nach dem Bausatz Paris).
    Läuft vor dem Bausatz, weil es die Szene leert. Gibt (Pfad, Wörter, Breite je Wort in Feldhöhen) zurück"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, breit = bpy.context.scene, {}
    if len(worte) > 64:
        raise ValueError('zu viele Ladenwörter: %d' % len(worte))
    lib = os.path.join(os.path.abspath(a[0]), 'schrift')       # Schnitte ohne überlappende Umrisse, sonst reißt Blender die Füllung auf (Inter, alle veränderlichen Schriften)
    F = {k: (bpy.data.fonts.load(p), fett) for k, p, fett in (('alt', os.path.join(lib, 'PlayfairDisplaySC-Bold.ttf'), .012), ('neu', os.path.join(lib, 'Poppins-SemiBold.ttf'), .004), ('el', os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'NotoSansMath-Regular.woff2'), .024))}
    stil = {w: q for l in (WORTE_STADT, WORTE_DORF) for x in l.values() for _, w, q in x}
    art = lambda w: 'el' if any('\u0370' <= z <= '\u03ff' for z in w) else 'alt' if stil.get(w) in ALTE_SCHRIFT else 'neu'
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (1, 1, 1, 1)
    nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])

    def setze(w, f):
        c = bpy.data.curves.new('t', 'FONT')
        c.body, c.font, c.size, c.space_character = w, F[f][0], 1, 1.06
        c.materials.append(m)
        o = bpy.data.objects.new('t', c)
        sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [q[0] for q in o.bound_box], [q[1] for q in o.bound_box]
        return o, min(xs), max(xs), min(ys), max(ys)
    mass = {}
    for f in F:
        probe, _, _, u0, o0 = setze('\u0397' if f == 'el' else 'H', f)
        bpy.data.objects.remove(probe)
        mass[f] = (u0, o0)
    for i, w in enumerate(worte):
        f = art(w)
        (o, x0, x1, _, _), (unten, oben), fett = setze(w, f), mass[f], F[f][1]
        s = min(7.5 / max(x1 - x0, .01), .60 / (oben - unten))       # die Höhe der Großbuchstaben zählt, Häkchen und Akzente ragen darüber hinaus
        breit[w] = (x1 - x0) * s
        o.scale = (s, s, s)
        o.location = ((i // 16) * 8 - 12 - (x0 + x1) / 2 * s, i % 16 + .47 - 8 - (oben + unten) / 2 * s, 0)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)):   # fetter durch versetzte Abzüge
            q = o.copy()
            q.location = (o.location.x + dx * fett * s, o.location.y + dy * fett * s, 0)
            sc.collection.objects.link(q)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k'))
    cam.data.type, cam.data.ortho_scale, cam.location = 'ORTHO', 32, (0, 0, 5)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.engine, sc.cycles.samples = 'CYCLES', 16
    sc.render.resolution_x, sc.render.resolution_y = 2560, 1280
    sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    pfad = os.path.join(tempfile.mkdtemp(prefix='mittelmeer_'), 'schrift.png')
    sc.render.filepath, sc.render.image_settings.file_format = pfad, 'PNG'
    bpy.ops.render.render(write_still=True)
    if os.environ.get('RAMPE_SCHRIFT'):
        import shutil
        shutil.copyfile(pfad, os.environ['RAMPE_SCHRIFT'])
    return pfad, list(worte), breit


# Ladenwörter je Sprache: (Laden, Wort, Anstrich). Nur Gattungswörter, keine Marken. Mehrere Wörter je Laden wechseln von Haus zu Haus
STIL = {'gruen': ((.025, .060, .040), (.80, .70, .48)), 'rot': ((.36, .040, .030), (.86, .80, .66)), 'creme': ((.70, .56, .28), (.15, .045, .025)), 'blau': ((.030, .045, .110), (.78, .62, .28)),
        'braun': ((.080, .040, .022), (.84, .74, .54)), 'weissblau': ((.66, .60, .46), (.055, .110, .300)), 'laub': ((.045, .190, .070), (.84, .80, .62)), 'weissgruen': ((.74, .75, .72), (.02, .24, .09)),
        'weissrot': ((.72, .71, .65), (.40, .050, .045)), 'holz': ((.21, .115, .055), (.86, .78, .58)), 'schwarz': ((.020, .020, .022), (.80, .66, .36)), 'petrol': ((.035, .16, .18), (.86, .84, .72))}
ALTE_SCHRIFT = ('gruen', 'creme', 'braun', 'holz', 'schwarz')      # diese Anstriche tragen Antiqua, die übrigen Grotesk
WORTE_STADT = {
    'it': [('gast', 'BAR', 'gruen'), ('gast', 'TRATTORIA', 'holz'), ('gast', 'PIZZERIA', 'rot'), ('cafe', 'CAFFÈ', 'braun'), ('apotheke', 'FARMACIA', 'weissgruen'), ('buch', 'LIBRERIA', 'blau'), ('kost', 'ALIMENTARI', 'creme'), ('brot', 'PANIFICIO', 'weissblau'), ('obst', 'ORTOFRUTTA', 'laub')],
    'es': [('gast', 'BAR', 'gruen'), ('gast', 'MESÓN', 'holz'), ('cafe', 'CAFÉ', 'braun'), ('apotheke', 'FARMACIA', 'weissgruen'), ('buch', 'LIBRERÍA', 'blau'), ('kost', 'ULTRAMARINOS', 'creme'), ('kost', 'BODEGA', 'schwarz'), ('brot', 'PANADERÍA', 'weissblau'), ('obst', 'FRUTERÍA', 'laub')],
    'pt': [('gast', 'TASCA', 'gruen'), ('gast', 'RESTAURANTE', 'rot'), ('cafe', 'CAFÉ', 'braun'), ('apotheke', 'FARMÁCIA', 'weissgruen'), ('buch', 'LIVRARIA', 'blau'), ('kost', 'MERCEARIA', 'creme'), ('kost', 'GINJINHA', 'schwarz'), ('brot', 'PASTELARIA', 'weissblau'), ('obst', 'FRUTARIA', 'laub')],
    'fr': [('gast', 'BISTROT', 'rot'), ('cafe', 'CAFÉ', 'braun'), ('cafe', 'BRASSERIE', 'gruen'), ('apotheke', 'PHARMACIE', 'weissgruen'), ('buch', 'LIBRAIRIE', 'blau'), ('kost', 'ÉPICERIE', 'creme'), ('brot', 'BOULANGERIE', 'weissblau'), ('obst', 'PRIMEURS', 'laub')],
    'hr': [('gast', 'KONOBA', 'holz'), ('gast', 'RESTORAN', 'rot'), ('cafe', 'KAVANA', 'braun'), ('apotheke', 'LJEKARNA', 'weissgruen'), ('buch', 'KNJIŽARA', 'blau'), ('kost', 'TRGOVINA', 'creme'), ('brot', 'PEKARA', 'weissblau'), ('obst', 'VOĆARNA', 'laub')],
    'el': [('gast', 'ΤΑΒΕΡΝΑ', 'petrol'), ('gast', 'ΕΣΤΙΑΤΟΡΙΟ', 'rot'), ('cafe', 'ΚΑΦΕΝΕΙΟ', 'braun'), ('apotheke', 'ΦΑΡΜΑΚΕΙΟ', 'weissgruen'), ('buch', 'ΒΙΒΛΙΟΠΩΛΕΙΟ', 'blau'), ('kost', 'ΠΑΝΤΟΠΩΛΕΙΟ', 'creme'), ('brot', 'ΑΡΤΟΠΟΙΕΙΟ', 'weissblau'), ('obst', 'ΟΠΩΡΟΠΩΛΕΙΟ', 'laub')],
    'tr': [('gast', 'LOKANTA', 'rot'), ('gast', 'RESTORAN', 'rot'), ('cafe', 'KAHVE', 'braun'), ('apotheke', 'ECZANE', 'weissrot'), ('buch', 'KİTABEVİ', 'blau'), ('kost', 'BAKKAL', 'creme'), ('brot', 'FIRIN', 'weissblau'), ('obst', 'MANAV', 'laub')]}
WORTE_DORF = {
    'it': [('gast', 'BAR', 'gruen'), ('gast', 'TRATTORIA', 'holz'), ('gast', 'OSTERIA', 'rot'), ('kost', 'ALIMENTARI', 'creme'), ('kost', 'ENOTECA', 'schwarz'), ('brot', 'PANIFICIO', 'weissblau'), ('brot', 'PASTICCERIA', 'braun'), ('eis', 'GELATERIA', 'weissrot')],
    'es': [('gast', 'BAR', 'gruen'), ('gast', 'MESÓN', 'holz'), ('gast', 'TABERNA', 'rot'), ('kost', 'COMESTIBLES', 'creme'), ('kost', 'BODEGA', 'schwarz'), ('brot', 'PANADERÍA', 'weissblau'), ('brot', 'PASTELERÍA', 'braun'), ('eis', 'HELADERÍA', 'weissrot')],
    'pt': [('gast', 'CAFÉ', 'gruen'), ('gast', 'TASCA', 'holz'), ('gast', 'RESTAURANTE', 'rot'), ('kost', 'MERCEARIA', 'creme'), ('kost', 'ADEGA', 'schwarz'), ('brot', 'PADARIA', 'weissblau'), ('brot', 'PASTELARIA', 'braun'), ('eis', 'GELADARIA', 'weissrot')],
    'fr': [('gast', 'CAFÉ', 'gruen'), ('gast', 'AUBERGE', 'holz'), ('gast', 'BISTROT', 'rot'), ('kost', 'ÉPICERIE', 'creme'), ('kost', 'CAVE À VINS', 'schwarz'), ('brot', 'BOULANGERIE', 'weissblau'), ('brot', 'PÂTISSERIE', 'braun'), ('eis', 'GLACIER', 'weissrot')],
    'hr': [('gast', 'KONOBA', 'holz'), ('gast', 'KAVANA', 'gruen'), ('gast', 'RESTORAN', 'rot'), ('kost', 'TRGOVINA', 'creme'), ('kost', 'VINARIJA', 'schwarz'), ('brot', 'PEKARA', 'weissblau'), ('brot', 'PEKARNICA', 'braun'), ('eis', 'SLASTIČARNA', 'weissrot')],
    'el': [('gast', 'ΤΑΒΕΡΝΑ', 'petrol'), ('gast', 'ΚΑΦΕΝΕΙΟ', 'braun'), ('gast', 'ΟΥΖΕΡΙ', 'holz'), ('kost', 'ΠΑΝΤΟΠΩΛΕΙΟ', 'creme'), ('kost', 'ΜΑΝΑΒΗΣ', 'laub'), ('brot', 'ΦΟΥΡΝΟΣ', 'weissblau'), ('brot', 'ΑΡΤΟΠΟΙΕΙΟ', 'braun'), ('eis', 'ΓΛΥΚΑ', 'weissrot')],
    'tr': [('gast', 'LOKANTA', 'rot'), ('gast', 'KAHVE', 'braun'), ('gast', 'MEYHANE', 'petrol'), ('kost', 'BAKKAL', 'creme'), ('kost', 'MANAV', 'laub'), ('brot', 'FIRIN', 'weissblau'), ('brot', 'PASTANE', 'braun'), ('eis', 'DONDURMA', 'weissrot')]}


def schilderliste(worte):
    """Jedes Paar aus Laden, Wort und Anstrich einmal: {(Laden, Wort): (Teilname, Anstrich)}"""
    aus = {}
    for l in worte.values():
        for laden, wort, stil in l:
            aus.setdefault((laden, wort), ('schild_%s_%02d' % (laden, len(aus)), stil))
    return aus


def sprache(worte, lg):
    """Schilder einer Sprache für spielart(): (Teilnamen in der Reihenfolge, in der sie gewürfelt werden, {Teilname: Anteil}). Das letzte Schild eines Ladens kommt sicher, wenn die davor nicht gefallen sind"""
    alle, namen, mehr = schilderliste(worte), [], {}
    for laden in dict.fromkeys(l for l, _, _ in worte[lg]):
        w = [x for x in worte[lg] if x[0] == laden]
        for i, (_, wort, _) in enumerate(w):
            n = alle[(laden, wort)][0]
            namen.append(n)
            mehr[n] = {'anteil': round(1 / (len(w) - i), 3)}
    return namen, mehr


def schilder(worte, B, H, rahm, sh):
    """Die Ladenschilder: Bretter über dem Rahmen, als Anbauten, die genau wie der Laden gelegt und gedehnt werden. So teilen sich alle Sprachen dieselben Ladenfronten"""
    ys = H + rahm + .03
    for (laden, wort), (name, stil) in schilderliste(worte).items():
        eng = 1. if len(wort) > 9 else .92 if len(wort) > 6 else .80
        bs = (B + rahm - .01) * eng
        b = K.teil(name, 'anbau', platz='mitte', dehnen=1, an=['eg_' + laden], anteil=1, hoehe=0, fern=1, vorn=0, beiLaden=0)
        b.quader(-bs, ys, 0, bs, ys + sh, .05, schild_mat('s_' + name, wort, -bs, ys, bs, ys + sh, *STIL[stil], platz=.64 if laden == 'apotheke' and stil == 'weissgruen' else .84), ohne='h')
        if laden == 'apotheke' and stil == 'weissgruen':
            for s in (-1, 1):
                x, y = s * (bs - .20), ys + sh / 2
                b.quader(x - .12, y - .038, .05, x + .12, y + .038, .07, 'kreuz', ohne='h')
                b.quader(x - .038, y + .038, .05, x + .038, y + .12, .07, 'kreuz', ohne='hu')
                b.quader(x - .038, y - .12, .05, x + .038, y - .038, .07, 'kreuz', ohne='ho')


def schild_mat(name, wort, x0, y0, x1, y1, grund, schrift, linie=True, platz=.84):
    """Ladenschild: das Wort mittig im Feld, dazu eine feine Randlinie"""
    pfad, worte, breit = K.bogen
    k = K._neu(name, None, 1.25)
    sw, sh = x1 - x0, y1 - y0
    h, nr = min(sh * 1.05, sw * platz / breit[wort]), worte.index(wort)
    u = k.plus(k.math('DIVIDE', k.math('SUBTRACT', k.x, (x0 + x1) / 2), 8 * h), .5)
    v = k.plus(k.math('DIVIDE', k.math('SUBTRACT', k.y, (y0 + y1) / 2), h), .5)
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    t.image = bpy.data.images.load(pfad, check_existing=True)
    k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.plus(u, nr // 16), 4), k.math('DIVIDE', k.plus(v, nr % 16), 16), 0.))
    m = k.mal(k.grau(t.outputs[0]), k.mal(k.mal(k.spanne(v, .0, .03), k.spanne(v, 1., .97)), k.mal(k.spanne(u, .0, .004), k.spanne(u, 1., .996))))
    if linie:
        rand = k.math('MINIMUM', k.math('SUBTRACT', sw / 2, k.math('ABSOLUTE', k.math('SUBTRACT', k.x, (x0 + x1) / 2))), k.math('SUBTRACT', sh / 2, k.math('ABSOLUTE', k.math('SUBTRACT', k.y, (y0 + y1) / 2))))
        m = k.math('MAXIMUM', m, k.mal(k.spanne(rand, .020, .023), k.spanne(rand, .034, .031)))
    c = k.mix(m, grund, schrift)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .82, 1.06)] * 3))
    c, r, nrm = K._altern(k, c, .5, .5, .06, .35, 0, DRECK, .003, 0, None)
    k.fertig(c, r, nrm)
    return name


def auslage(name, art, heb=0., dichte=.62):
    """Schaufenster (nach dem Bausatz Paris): das Glas spiegelt nur halb, dahinter im warmen Licht die Ware. art: buecher, dosen, flaschen, brot, eis, gast (Gastraum mit Lampen, Theke und Flaschenregal).
    heb: so viele Meter liegt der Raum tiefer, für niedrige Läden"""
    k = K._neu(name, None, dichte)
    hy = k.plus(k.y, heb)
    licht = k.spanne(hy, 3.1, .9, .48, 1.05)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    if art == 'gast':
        c = k.mix(k.spanne(hy, .4, 2.0), (.060, .038, .024), (.150, .090, .050))
        fx, fy = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .085)), .5), k.math('DIVIDE', k.math('SUBTRACT', hy, 1.34), .36)
        k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, .085)), k.math('FLOOR', fy), 0.))
        f, z = k.math('FRACT', fy), w.outputs['Value']
        regal = k.mal(k.spanne(fy, 0, .01), k.spanne(fy, 2., 1.99))
        fl = k.mal(k.spanne(k.math('SUBTRACT', k.math('ABSOLUTE', fx), k.spanne(f, .45, .58, .32, .11)), 0, .04, 1, 0), k.spanne(f, k.plus(.70, k.mal(z, .16)), k.plus(.71, k.mal(z, .16)), 1, 0))
        flasche = k.mix(k.spanne(z, .3, .34), (.022, .055, .020), k.mix(k.spanne(z, .7, .74), (.20, .085, .020), (.040, .018, .012)))
        c = k.mix(regal, c, k.mix(k.mal(fl, k.spanne(z, .06, .08)), k.mix(f, (.46, .29, .14), (.25, .15, .07)), flasche))
        c = k.mix(k.mal(regal, k.spanne(f, .05, .06, 1, 0)), c, (.13, .075, .04))
        c = k.mix(k.mal(k.spanne(hy, .98, .99), k.spanne(hy, 1.10, 1.09)), c, (.30, .19, .11))
        lx, ly = k.mal(k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, .11), .72)), .5), .72), k.math('SUBTRACT', hy, 2.30)
        d = k.math('SQRT', k.plus(k.mal(lx, lx), k.mal(ly, ly)))
        c = k.mix(k.spanne(d, .05, .34, .42, 0, weich=True), c, (.62, .36, .14))
        c = k.mix(k.spanne(d, .070, .085, 1, 0), c, (1., .84, .58))
        k.fertig(c, .08, None, glas=.45)
        return name
    hoch, breit = {'buecher': (.36, .052), 'dosen': (.36, .13), 'flaschen': (.44, .10), 'brot': (.42, .20), 'eis': (.46, .24)}[art]
    f = k.math('FRACT', k.math('DIVIDE', hy, hoch))
    u = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, breit)), .5)
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, breit)), k.math('FLOOR', k.math('DIVIDE', hy, hoch)), 0.))
    z, bunt, au = w.outputs['Value'], w.outputs['Color'], k.math('ABSOLUTE', u)
    if art == 'buecher':     # Buchrücken: satte dunkle Farben, ungleich hoch
        c = k.mix(.64, k.farbmal(k.farbmal(bunt, bunt), (.60, .48, .34)), k.mix(z, (.22, .12, .06), (.085, .068, .056)))
        c = k.mix(k.mal(k.spanne(f, .52, .54), k.spanne(f, .60, .58)), c, (.62, .52, .30))
        da = k.mal(k.spanne(f, k.plus(.66, k.mal(z, .24)), k.plus(.67, k.mal(z, .24)), 1, 0), k.spanne(au, .44, .48, 1, .35))
        grund = (.060, .038, .024)
    elif art == 'dosen':     # Schachteln und Tiegel: hell, wenig Farbe
        c = k.mix(.16, (.76, .76, .72), bunt)
        c = k.mix(k.mal(k.spanne(f, .28, .30), k.spanne(f, .44, .42)), c, k.farbmal(bunt, (.8, .8, .8)))
        da = k.mal(k.spanne(f, k.plus(.46, k.mal(z, .30)), k.plus(.47, k.mal(z, .30)), 1, 0), k.spanne(au, .38, .42, 1, 0))
        grund = (.30, .27, .22)
    elif art == 'flaschen':  # Wein- und Ölflaschen: Bauch, Schulter, Hals, helles Etikett
        rand = k.spanne(f, .52, .66, .34, .12, weich=True)
        c = k.mix(k.spanne(z, .45, .55), (.018, .045, .018), k.mix(k.spanne(z, .8, .82), (.065, .010, .014), (.42, .30, .05)))
        c = k.mix(k.spanne(k.math('ABSOLUTE', k.plus(u, .12)), .03, .07, .35, 0), c, (.45, .50, .40))
        c = k.mix(k.mal(k.mal(k.spanne(f, .19, .20), k.spanne(f, .42, .41)), k.spanne(au, .31, .32, 1, 0)), c, (.62, .57, .42))
        c = k.mix(k.spanne(f, .80, .81), c, (.30, .05, .04))
        da = k.mal(k.spanne(k.math('SUBTRACT', au, rand), 0, .02, 1, 0), k.spanne(f, .92, .93, 1, 0))
        grund = (.15, .088, .045)
    else:                    # Laibe und Törtchen oder Eis: Hügel nebeneinander
        d = k.plus(k.math('POWER', k.math('DIVIDE', au, k.plus(.36, k.mal(z, .12))), 2.), k.math('POWER', k.math('DIVIDE', k.math('ABSOLUTE', k.math('SUBTRACT', f, .27)), k.plus(.14, k.mal(z, .12))), 2.))
        hell = k.mix(z, (.72, .42, .15), (.52, .25, .08)) if art == 'brot' else k.mix(k.spanne(z, .2, .22), (.80, .66, .42), k.mix(k.spanne(z, .4, .42), (.80, .36, .40), k.mix(k.spanne(z, .6, .62), (.48, .62, .30), k.mix(k.spanne(z, .8, .82), (.24, .11, .05), (.86, .80, .70)))))
        c = k.mix(k.spanne(d, .1, 1.), hell, k.farbmal(hell, (.34, .26, .22)))
        da = k.spanne(d, .96, 1.02, 1, 0)
        grund = (.44, .30, .17) if art == 'brot' else (.52, .50, .46)
    c = k.mix(da, grund, c)
    c = k.mix(k.spanne(f, .055, .065, 1, 0), c, (.40, .39, .36) if art in ('dosen', 'eis') else (.34, .24, .14))   # Regalboden
    g = k.mal(licht, k.spanne(f, .66, 1., 1., .42))
    c = k.farbmal(c, k.vek(g, g, g))
    k.fertig(c, .08, None, glas=.42)
    return name


def obst_mat(name):
    """Obst und Gemüse in Stiegen, je Stiege eine Sorte"""
    k = K._neu(name, None, 1.)
    v = k.n('ShaderNodeTexVoronoi', feature='F1')
    v.inputs['Scale'].default_value = 14.
    k.setze(v.inputs['Vector'], k.vek(k.x, k.y, k.z))
    d = v.outputs['Distance']
    kiste = k.math('DIVIDE', k.x, .34)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', kiste), 3., 0.))
    z = w.outputs['Value']
    c = k.mix(k.spanne(z, .2, .21), (.62, .25, .045), k.mix(k.spanne(z, .4, .41), (.62, .47, .10), k.mix(k.spanne(z, .6, .61), (.42, .075, .045), k.mix(k.spanne(z, .8, .81), (.19, .28, .07), (.36, .22, .12)))))
    ton = k.spanne(k.grau(v.outputs['Color']), .2, .8, .78, 1.15)
    kugel = k.mal(ton, k.spanne(d, .12, .62, 1.1, .16, weich=True))
    c = k.farbmal(c, k.vek(kugel, kugel, kugel))
    leiste = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', kiste), .5)), .455, .465, 0, 1)
    c = k.mix(leiste, c, (.42, .30, .17))
    k.fertig(c, .6, k.relief(k.spanne(d, 0, .6, 1, 0), 1., .03))
    return name


def markise(b, xm, y, vor=1.0, fall=.40, volant=.20, z0=.05):
    """Ausgestellte Markise: Tuch von beiden Seiten, Volant, zwei Arme. y ist die Oberkante an der Wand"""
    yb = y - fall
    b.viereck((-xm, yb, vor), (xm, yb, vor), (xm, y, z0), (-xm, y, z0), 'markise')
    b.viereck((xm, yb - .004, vor), (-xm, yb - .004, vor), (-xm, y - .004, z0), (xm, y - .004, z0), 'markise')
    b.viereck((-xm, yb - volant, vor), (xm, yb - volant, vor), (xm, yb, vor), (-xm, yb, vor), 'markise')
    b.viereck((xm, yb - volant, vor - .004), (-xm, yb - volant, vor - .004), (-xm, yb, vor - .004), (xm, yb, vor - .004), 'markise')
    for s in (-1, 1):
        x = s * (xm - .03)
        strebe(b, (x, yb - .28, .02), (x, yb + .02, vor - .03), .022, 'eisen')
        b.dreh([(.0, 0), (.035, 0), (.035, .02), (0, .02)], x, vor - .05, 4, 'eisen', y0=yb - .035)


def geschaeft(name, ware, B, H, sh, gewicht=1., tuer='mitte', bruestung='stein', schirm=False, stiege=False, rahm=.14, sitz=0., tb=.90, **meta):
    """Laden: verglaste Front in einem Steinrahmen, Tür in der Mitte oder an einer Seite. B halbe Breite und H Höhe der Öffnung, sh Höhe des Schilds, für das darüber Platz bleibt (schilder)"""
    b = K.teil(name, 'eg', art='laden', loch=bogen('gerade', -B, B, 0, H), sitz=sitz, gewicht=gewicht, boden=1, passhoehe=round(H + rahm + .05 + sh, 3), **meta)
    pf, zg, zv = [(B, 0), (B, H), (-B, H), (-B, 0)], -.17, -.11
    b.zug([(rahm, 0), (rahm, .04), (0, .04)], pf, 'stein', zu=False)
    b.zug([(0, .04), (0, zg)], pf, 'laibung', zu=False)
    b.scheibe([(-B, 0), (B, 0), (B, H), (-B, H)], zg, ware)
    ta = {'mitte': -tb / 2, 'links': -B, 'rechts': B - tb}[tuer]
    te, felder = ta + tb, []
    if ta > -B + .1:
        felder.append((-B, ta))
    if te < B - .1:
        felder.append((te, B))
    for xa, xb in felder:       # Brüstung unter der Schaufensterscheibe
        b.quader(xa, 0, zg, xb, .46, zv, bruestung, ohne='hlru')
        if bruestung == 'tuer':
            b.quader(xa + .10, .10, zv, xb - .10, .36, zv + .012, 'tuer', ohne='h')
        b.quader(xa, .46, zg, xb, .50, zv + .03, bruestung, ohne='hlr')
    for x in [-B + .03, B - .03] + [q for q in (ta, te) if abs(q) < B - .1]:
        b.quader(x - .03, 0. if ta - .01 <= x <= te + .01 else .50, zg, x + .03, H, zv + .004, 'tuer', ohne='hou')    # 4 mm vor Brüstung und Kämpfer, in einer Ebene flimmert es
    b.quader(-B, H - .06, zg, B, H, zv, 'tuer', ohne='hlro')
    if H > 2.4:
        b.quader(-B, 2.06, zg, B, 2.12, zv, 'tuer', ohne='hlr')
    b.quader(ta + .03, 0, zg, te - .03, .24, zv - .015, 'tuer', ohne='hlru')
    b.quader(te - .13, .95, zv - .03, te - .10, 1.35, zv + .035, 'eisen', ohne='')
    if sitz:
        tuerstufe(b, B, sitz, .06, rahm, -zg)
    if schirm:
        markise(b, B + .02, H + rahm - .01, *((1.0, .38, .20) if H > 2.4 else (.80, .16, .14)))
    if stiege:                  # Obststiegen auf schrägem Gestell vor dem größten Schaufenster
        xa, xb = max(felder, key=lambda q: q[1] - q[0])
        n = max(1, int((xb - xa) / .34))
        x0 = round((xa + xb) / 2 / .34 - n / 2) * .34
        x1 = x0 + n * .34
        for (ya, za), (yb, zb) in (((.40, .62), (.60, .36)), ((.64, .36), (.86, .08))):
            b.viereck((x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb), 'obst')
            b.viereck((x0, ya - .13, za + .02), (x1, ya - .13, za + .02), (x1, ya + .02, za + .02), (x0, ya + .02, za + .02), 'kiste')
            b.viereck((x0, ya + .02, za + .02), (x1, ya + .02, za + .02), (x1, ya + .02, za - .01), (x0, ya + .02, za - .01), 'kiste')
        for x, s in ((x0, -1), (x1, 1)):
            b.flaeche([(x, .0, .06), (x, .0, .60), (x, .42, .64), (x, .88, .08), (x, .88, .06)][::s], 'kiste')
    return b


# ---------- Bauhilfen ----------
class Lage:
    """Bezugsrahmen in beliebiger Lage: a nach rechts, b nach oben, c = a x b nach vorn. Für Ladenflügel, die von der Wand abstehen oder ausgestellt sind"""

    def __init__(self, b, O, A, B):
        self.b, self.O = b, V(*O)
        self.A, self.B = V(*A) / np.linalg.norm(A), V(*B) / np.linalg.norm(B)
        self.C = np.cross(self.A, self.B)

    def p(self, x, y, z=0.):
        return tuple(self.O + self.A * x + self.B * y + self.C * z)

    def vorn(self, x0, y0, x1, y1, z, mat):
        self.b.viereck(self.p(x0, y0, z), self.p(x1, y0, z), self.p(x1, y1, z), self.p(x0, y1, z), mat)

    def hinten(self, x0, y0, x1, y1, z, mat):
        self.b.viereck(self.p(x1, y0, z), self.p(x0, y0, z), self.p(x0, y1, z), self.p(x1, y1, z), mat)

    def rand(self, x0, y0, x1, y1, z0, z1, mat, ohne=''):
        p = self.p
        if 'l' not in ohne:
            self.b.viereck(p(x0, y0, z0), p(x0, y0, z1), p(x0, y1, z1), p(x0, y1, z0), mat)
        if 'r' not in ohne:
            self.b.viereck(p(x1, y0, z1), p(x1, y0, z0), p(x1, y1, z0), p(x1, y1, z1), mat)
        if 'o' not in ohne:
            self.b.viereck(p(x0, y1, z1), p(x1, y1, z1), p(x1, y1, z0), p(x0, y1, z0), mat)
        if 'u' not in ohne:
            self.b.viereck(p(x0, y0, z0), p(x1, y0, z0), p(x1, y0, z1), p(x0, y0, z1), mat)


def fluegel(b, O, A, B, w, h, seiten='v', art='lam', quer=1, d=.032, r=.055, rand=True, ohne=''):
    """Ladenflügel als Platte. O = untere Ecke am Band, A = Richtung der Breite, B = Richtung der Höhe; 'v' ist die Seite, auf die A x B zeigt.
    art 'lam': Rahmen mit Lamellenfeldern, 'brett': Bretter, auf der Rückseite mit Querleisten"""
    L = Lage(b, O, A, B)
    if rand:
        L.rand(0, 0, w, h, -d / 2, d / 2, 'lack', ohne + 'o')
    for s in seiten:
        f, e, ei = (L.vorn, d / 2, d * .12) if s == 'v' else (L.hinten, -d / 2, -d * .12)
        if art == 'brett':
            f(0, 0, w, h, e, 'bretter')
            continue
        f(0, 0, r, h, e, 'lack')
        f(w - r, 0, w, h, e, 'lack')
        ys = [0, r * 1.3] + sum(([h * (i + 1) / (quer + 1) - r * .6, h * (i + 1) / (quer + 1) + r * .6] for i in range(quer)), []) + [h - r, h]
        for i in range(0, len(ys), 2):
            f(r, ys[i], w - r, ys[i + 1], e, 'lack')
        for i in range(1, len(ys) - 1, 2):
            f(r, ys[i], w - r, ys[i + 1], ei, 'lamellen')
    return L


def laden_auf(b, w, h, seite, winkel=10., y0=.03, quer=1, z0=.045, beid=False, art='lam', breit=None):
    """Offener Laden neben dem Fenster, um `winkel` Grad von der Wand abstehend; seite -1 links, 1 rechts"""
    c, s, d = math.cos(math.radians(winkel)), math.sin(math.radians(winkel)), .032
    return fluegel(b, (seite * (w / 2 + .012), y0, z0 + d / 2), (seite * c, 0, s), (0, 1, 0), breit or w / 2 - .005, h - y0 - .02, seiten='vh' if beid else ('v' if seite > 0 else 'h'), quer=quer, d=d, art=art)


def laden_zu(b, w, h, seite, y0=.012, quer=1, z=-.07, art='lam'):
    """Geschlossener Flügel in der Laibung"""
    return fluegel(b, (-w / 2 + .006 if seite < 0 else .003, y0, z), (1, 0, 0), (0, 1, 0), w / 2 - .009, h - y0 - .012, seiten='v', quer=quer, rand=False, art=art)


def vstab(b, x, y0, y1, z, d=.02, mat='eisen', quer=0):
    """Gitterstab, über Eck gestellt: zwei Flächen mit der Kante zur Straße. quer -1 / 1: Stab eines Seitengeländers, Kante nach links / rechts; dann ist x die Tiefe und z die Lage an der Wand entlang"""
    o, l, s, d = b._insel(), (y1 - y0) / 2.5, d * .7, d * 2.5
    P = (lambda u, y, w: (u, y, w)) if not quer else (lambda u, y, w: (z + quer * (w - z), y, x - quer * (u - x)))
    b.viereck(P(x - s, y0, z), P(x, y0, z + s), P(x, y1, z + s), P(x - s, y1, z), mat, [(o, 0), (o + d, 0), (o + d, l), (o, l)])
    b.viereck(P(x, y0, z + s), P(x + s, y0, z), P(x + s, y1, z), P(x, y1, z + s), mat, [(o + d, 0), (o + 2 * d, 0), (o + 2 * d, l), (o + d, l)])


def strebe(b, P, Q, d, mat, n=3, deckel=False):
    """Stab mit n Seiten zwischen zwei beliebigen Punkten"""
    P, Q = V(*P), V(*Q)
    ax = Q - P
    l = float(np.linalg.norm(ax))
    ax = ax / l
    h = np.cross(ax, V(0, 1, 0)) if abs(ax[1]) < .9 else np.cross(ax, V(1, 0, 0))
    h = h / np.linalg.norm(h)
    g = np.cross(ax, h)
    rr = d / 2 / math.cos(math.pi / n)
    e = [(h * math.cos(2 * math.pi * i / n) + g * math.sin(2 * math.pi * i / n)) * rr for i in range(n)]
    o, bw, l = b._insel(), 2 * rr * math.sin(math.pi / n) * 2.5, l / 2.5
    for i in range(n):
        e0, e1 = e[i], e[(i + 1) % n]
        b.viereck(tuple(P + e0), tuple(P + e1), tuple(Q + e1), tuple(Q + e0), mat, [(o + i * bw, 0), (o + (i + 1) * bw, 0), (o + (i + 1) * bw, l), (o + i * bw, l)])
    if deckel:
        b.flaeche([tuple(Q + x) for x in e], mat)
        b.flaeche([tuple(P + x) for x in reversed(e)], mat)


def konsole(b, x, y, tiefe, hoehe, breite=.12, mat='stein'):
    """Kragstein unter Balkon oder Gesims: oben bei y an der Wand, lädt um `tiefe` aus"""
    pr = [(0, 0), (tiefe, 0), (tiefe, -.05), (tiefe * .58, -hoehe * .5), (0, -hoehe)]   # (z, y)
    xa, xb = x - breite / 2, x + breite / 2
    b.flaeche([(xa, y + py, pz) for pz, py in reversed(pr)], mat)
    b.flaeche([(xb, y + py, pz) for pz, py in pr], mat)
    for (za, ya), (zb, yb) in zip(pr[1:], pr[2:]):
        b.viereck((xa, y + yb, zb), (xb, y + yb, zb), (xb, y + ya, za), (xa, y + ya, za), mat)


def gelaender(b, x0, x1, zv, y0, h, n, ns=2, wand=0., d=.02, pfosten=True):
    """Eisengeländer eines Balkons: vorn von x0 bis x1 in der Tiefe zv, an beiden Seiten zurück zur Wand"""
    yo = y0 + h
    for y, dd in ((yo - .022, .026), (yo - .14, .014), (y0 + .08, .018)):
        b.quader(x0, y, zv - .013, x1, y + dd, zv + .013, 'eisen', ohne='lrh')
    for y, dd in ((yo - .022, .026), (y0 + .08, .018)):
        for s, x in ((-1, x0), (1, x1)):
            b.quader(x - .013, y, wand, x + .013, y + dd, zv - .013, 'eisen', ohne='hv' + ('r' if s < 0 else 'l'))
    for i in range(n):
        vstab(b, x0 + (x1 - x0) * (i + .5) / n, y0 + .09, yo - .02, zv - .006, d)
    for s, x in ((-1, x0), (1, x1)):
        if pfosten:
            b.stab((x, y0, zv), (x, yo + .035, zv), .032, 'eisen')
        for j in range(ns):
            z = wand + (zv - wand) * (j + .5) / (ns + .5)
            vstab(b, z, y0 + .09, yo - .02, x, d, quer=s)


def gitterchen(b, w, h=.95, z=.03, n=6, y0=.0):
    """Brüstungsgitter einer Fenstertür ohne Balkon, knapp vor der Wand"""
    x0, x1 = -w / 2 - .004, w / 2 + .004
    for y, dd, ohne in ((y0 + h - .022, .026, 'lrh'), (y0 + .07, .018, 'lrhu')):
        b.quader(x0, y, z - .012, x1, y + dd, z + .012, 'eisen', ohne=ohne)
    for i in range(n):
        vstab(b, x0 + (x1 - x0) * (i + .5) / n, y0 + .08, y0 + h - .02, z - .006)


def schuessel(b, O, richtung, r=.36, tiefe=.08, n=10, mat='blech'):
    """Satellitenschüssel: flache Schale mit der Öffnung in `richtung`, dazu der Arm mit dem Empfangskopf"""
    O, C = V(*O), V(*richtung) / np.linalg.norm(richtung)
    A = np.cross(V(0, 1, 0), C)
    A = A / np.linalg.norm(A)
    B = np.cross(C, A)
    rand = [O + (A * math.cos(2 * math.pi * i / n) + B * math.sin(2 * math.pi * i / n)) * r for i in range(n)]
    mitte = [O - C * tiefe * .75 + (A * math.cos(2 * math.pi * i / n) + B * math.sin(2 * math.pi * i / n)) * r * .5 for i in range(n)]
    grund = O - C * tiefe
    for i in range(n):
        j = (i + 1) % n
        for dreh in (False, True):      # beide Seiten in derselben Ebene verschatten sich beim Backen gegenseitig: Rückseite 12 mm dahinter
            h = C * (.012 if dreh else 0)
            f1, f2 = [tuple(q - h) for q in (grund, mitte[i], mitte[j])], [tuple(q - h) for q in (mitte[i], rand[i], rand[j], mitte[j])]
            b.flaeche(f1[::-1] if dreh else f1, mat)
            b.flaeche(f2[::-1] if dreh else f2, mat)
    kopf = O + C * r * 1.05 - B * r * .25
    strebe(b, tuple(O - B * r * .98), tuple(kopf), .02, 'eisen')
    strebe(b, tuple(kopf - C * .05), tuple(kopf + C * .07), .06, mat, n=4, deckel=True)


def bank(b, w, y=0., aus=.09, ueber=.19, mat='stein'):
    """Fensterbank aus Stein mit Tropfkante"""
    b.profil([(0, y - .124), (aus - .03, y - .124), (aus, y - .09), (aus, y - .012), (0, y + .012)], -w / 2 - ueber, w / 2 + ueber, mat, enden=True)


def tuerstufe(b, halb, sitz, vor, seite, tief=.22, mat='steinfuss'):
    """Stufe vor einer Tür, die in der Nische bis ans Türblatt weiterläuft: sonst sieht man hinter der Stufe das Straßenpflaster"""
    b.quader(-halb - seite, -sitz, 0, halb + seite, 0, vor, mat, ohne='hu')
    b.viereck((-halb, 0, 0), (halb, 0, 0), (halb, 0, -tief), (-halb, 0, -tief), mat)


def strauch(b, x, y, z, r, h, saat, n=7, blatt=26, bluete=12, farbe='bluete'):
    """Buschige Topfpflanze: unregelmäßiger dunkler Kern, darauf abstehende Blattbüschel und einzelne Blüten. (x, y, z) ist die Mitte des Topfrandes"""
    rs = np.random.RandomState(saat)
    ring = [(.50, 0.), (1., .30), (.98, .60), (.62, .88)]
    beule = 1 + (rs.rand(len(ring), n) - .5) * np.array([.2, .5, .55, .6])[:, None]
    lage = (rs.rand(len(ring), n) - .5) * np.array([0, .16, .2, .16])[:, None]
    P = [[(x + r * q * .74 * beule[j, i] * math.sin(2 * math.pi * i / n), y + h * (v + lage[j, i]), z + r * q * .74 * beule[j, i] * math.cos(2 * math.pi * i / n)) for i in range(n)] for j, (q, v) in enumerate(ring)]
    oben = (x + (rs.rand() - .5) * r * .5, y + h * .97, z + (rs.rand() - .5) * r * .5)
    for j in range(len(ring) - 1):
        for i in range(n):
            b.viereck(P[j][i], P[j][(i + 1) % n], P[j + 1][(i + 1) % n], P[j + 1][i], 'laubkern')
    for i in range(n):
        b.flaeche([P[-1][i], P[-1][(i + 1) % n], oben], 'laubkern')

    def auf(gross, ecken, mat, kipp, dreh):
        """Ein Plättchen auf der Hülle, Vorderseite nach außen"""
        a, v = rs.rand() * 2 * math.pi, rs.rand() ** .8
        q = float(np.interp(v, [w for _, w in ring] + [1.02], [u for u, _ in ring] + [.12]))
        nr = np.array([math.sin(a), (v - .42) * 1.5, math.cos(a)])
        nr /= np.linalg.norm(nr)
        tief = .74 + rs.rand() * .22 if mat == 'laub' else 1.
        m = np.array([x + r * q * tief * math.sin(a), y + h * v, z + r * q * tief * math.cos(a)])
        e = np.cross([0., 1., 0.], nr)
        e /= np.linalg.norm(e)
        f = np.cross(nr, e)
        w = rs.randn() * dreh
        e, f = e * math.cos(w) + f * math.sin(w), f * math.cos(w) - e * math.sin(w)
        f = f * math.cos(kipp) + nr * math.sin(kipp)
        b.flaeche([tuple(m + gross * (e * ex + f * fy)) for ex, fy in ecken], mat)
    for _ in range(blatt):
        auf(.055 + r * (.18 + rs.rand() * .14), [(0, -.12), (.23, .36), (0, 1.), (-.23, .36)], 'laub', .62, .75)
    for _ in range(bluete):
        auf(.017 + rs.rand() * .012 + r * .025, [(math.cos(k * math.pi * 2 / 5), math.sin(k * math.pi * 2 / 5)) for k in range(5)], farbe, .2, 2.)


def topf(b, x, z, y=0., r=.17, h=.30, pflanze=.34, n=6, mat='ton'):
    """Tontopf mit Pflanze"""
    b.dreh([(r * .62, 0), (r, h * .9), (r, h), (r * .82, h)], x, z, n, mat, y0=y)
    if pflanze:
        gross = r >= .15
        strauch(b, x, y + h - .015, z, r * 1.75, pflanze, int(abs(x) * 971 + z * 577 + r * 3001) + 1, 7 if gross else 5, 95 if gross else 26, 24 if gross else 8, 'oleander' if gross else 'bluete')
    else:
        b.dreh([(r * .82, h - .03), (0, h - .02)], x, z, n, 'dunkel', y0=y)


def spielart(name, regeln, teile=None, mehr=None, dazu=(), worte=None):
    """Schreibt eine Spielart des gerade gebackenen Satzes: gleiche Bilder und dieselbe Modelldatei (Angabe glb), eigene Regeln, nur die genannten Teile. mehr: {Teilname: geänderte Angaben}.
    dazu: [(Teilname, Angaben)]: dasselbe Teil noch einmal in anderer Rolle, etwa ein Fenster der Obergeschosse auch im Erdgeschoss. worte: Schilder einer Sprache aus sprache()"""
    schild, anteile = worte or ([], {})
    mehr = dict(mehr or {}, **anteile)
    if teile is not None:
        teile = [n for n in teile if not n.startswith('schild_')] + schild
    js = json.loads(K.basis)
    js['name'], js['regeln'], js['spielart_von'] = name, regeln, K.name
    if name != K.name:
        js['glb'] = K.name
    js['teile'] = [dict(t, **(mehr or {}).get(t['name'], {})) for t in js['teile'] if teile is None or t['name'] in teile]
    js['teile'].sort(key=lambda t: schild.index(t['name']) if t['name'] in schild else 999)      # Schilder zuerst, damit ihnen keine Lampe den Platz nimmt
    nach = {t['name']: t for t in js['teile']}
    js['teile'] += [{k: v for k, v in dict(nach[n], **an).items() if k != 'familie'} for n, an in dazu if n in nach]
    for t in js['teile']:      # der Kasten eines Eckquaders zählt nur bis zur Hausecke; was darüber hinausragt, schließt die Kante zur Nachbarwand
        if t['rolle'] == 'ecke':
            t['kasten'][0], t['kasten'][3] = -ECKB, ECKB
    arten = [regeln['wand']] + regeln.get('waende', [])
    gebraucht = {regeln['dach']['kachel']} | {a.get(k) for a in arten for k in ('kachel', 'mauer')}
    js['kacheln'] = {k: v for k, v in js['kacheln'].items() if k in gebraucht}
    fehlt = set(teile or []) - {t['name'] for t in js['teile']}
    if fehlt:
        raise ValueError('Spielart %s nennt unbekannte Teile: %s' % (name, fehlt))
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile' % (name, len(js['teile'])))


def terrassen_kachel():
    eigene_kachel('terrasse', 'Concrete036', 2.4, 'mittelmeer_terrasse', hell=.62, relief=.7, satt=.5, kontrast=.5, eben=.6)   # Estrich der Dachterrassen


def putz_kachel(schluessel):
    eigene_kachel(schluessel, 'yellow_plaster', 1.1, 'mittelmeer_putz', hell=.82, relief=.5, satt=.6, kontrast=.6, eben=.7)   # glatter Fassadenputz, farblos; kleine Wiederholung und halbes Relief, sonst sieht er aus wie Popcorn


def altputz_kachel():
    eigene_kachel('wand', 'Plaster003', 1.3, 'mittelmeer_altputz', hell=.82, relief=.7, satt=.5, kontrast=.7, eben=.8)   # von Hand aufgezogener Kalkputz mit Kellenspuren, farblos


def stein_kachel():
    eigene_kachel('stein', 'yellow_stone_wall', 2.0, 'mittelmeer_bruchstein', hell=.50, satt=.38, kontrast=1.05, eben=.75, ton=(1.09, 1., .82))   # Kalkbruchstein, fast farblos: honiggelb, grau oder braun macht ihn das Haus


def kalkstein_kachel():
    eigene_kachel('kalkstein', 'sandstone_blocks_05', 1.95, 'mittelmeer_kalkstein', hell=.63, satt=.30, relief=.55, kontrast=.55, eben=.8, ton=(1.06, 1., .90))   # behauene Kalksteinquader Dalmatiens in Lagen von rund 22 cm, fast weiß


def feldstein_kachel():
    eigene_kachel('feldstein', 'castle_wall_slates', 2.5, 'mittelmeer_feldstein', hell=.50, satt=.45, kontrast=1., eben=.7, ton=(1.10, 1., .84), daempfen=[(.128, .432, .238, .542, .36), (0., .205, .075, .262, .62)])   # flacher brauner Sandstein in Lagen, wie in der Toskana und in Umbrien


def grundstoffe():
    """Materialien, die beide Sätze brauchen"""
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05)
    K.lack('lack', 'PaintedWood009C', 1.1, dichte=.8)
    K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.60, schmutz=.6, abrieb=.3, dichte=.6)
    K.glas('glas')
    K.eisen('eisen')
    streifen_mat('markise')
    obst_mat('obst')
    K.foto('kiste', 'Wood051', .8, hell=.34, farbe=(1.08, .95, .78), schmutz=.5, var=.14, relief=.6, kante=.003, dichte=.6)
    K.farbton('kreuz', (.02, .30, .10), rau=.4, schmutz=.3, var=.05, dichte=.6)
    K.farbton('dunkel', (.02, .018, .016), rau=.95, schmutz=0, var=0, dichte=.3)
    K.farbton('beschlag', (.045, .038, .032), rau=.92, schmutz=.3, var=.2, dichte=.4)   # Türbänder: rostig und matt, blankes Eisen blitzt in der Sonne weiß auf
    K.farbton('blech', (.52, .54, .55), rau=.45, schmutz=.6, var=.12)
    K.farbton('tuch_w', (.80, .79, .74), rau=.9, schmutz=.15, var=.05)
    K.farbton('tuch_b', (.20, .33, .50), rau=.9, schmutz=.15, var=.08)
    K.farbton('tuch_r', (.62, .20, .16), rau=.9, schmutz=.15, var=.08)
    K.foto('ton', 'Clay002', 1.4, hell=.34, farbe=(1.25, .78, .52), schmutz=.7, var=.16, streifen=.5, relief=.4, kante=.004, dichte=.8)
    ziegel_mat('ziegel')
    ziegel_mat('firstziegel', .4)
    K.farbton('hohl', (.036, .026, .021), rau=.97, schmutz=0, var=.2, dichte=.3)
    kamin_mat('kaminputz')
    laub_mat('laub')
    K.farbton('laubkern', (.020, .036, .012), rau=.95, schmutz=0, var=.3, dichte=.4)
    K.farbton('oleander', (.66, .24, .30), rau=.8, schmutz=0, var=.3, dichte=.5)
    K.farbton('bluete', (.60, .075, .075), rau=.8, schmutz=0, var=.35, dichte=.5)


def waesche(b, breite=1.7, aus=.42):
    """Wäscheleine auf zwei Eisenarmen, quer vor der Wand zwischen zwei Fenstern"""
    for s in (-1, 1):
        x = s * breite / 2
        strebe(b, (x, 0, 0), (x, .04, aus + .06), .018, 'eisen')
        strebe(b, (x, -.22, 0), (x, .02, aus * .6), .014, 'eisen')
    for z in (aus, aus - .16):
        strebe(b, (-breite / 2, .04, z), (breite / 2, .04, z), .008, 'blech')
    for x0, x1, l, mat, z in ((-.78, -.30, .62, 'tuch_w', aus), (-.24, .02, .44, 'tuch_b', aus), (.10, .44, .52, 'tuch_r', aus), (.50, .76, .36, 'tuch_w', aus), (-.55, .25, .78, 'tuch_w', aus - .16)):
        b.viereck((x0, .045 - l, z + .02), (x1, .045 - l, z + .03), (x1, .045, z), (x0, .045, z), mat)
        b.viereck((x1, .045 - l, z + .022), (x0, .045 - l, z + .012), (x0, .045, z - .008), (x1, .045, z - .008), mat)      # in derselben Ebene verschatten sich beide Seiten beim Backen und werden schwarz


def antenne(b):
    """Fernsehantenne: Mast mit zwei Yagi-Antennen in verschiedene Richtungen"""
    b.stab((0, -.6, 0), (0, 3.0, 0), .04, 'blech')
    strebe(b, (-.62, 2.85, 0), (.62, 2.85, 0), .022, 'blech')
    for i in range(7):
        x, l = -.56 + i * .18, .34 - i * .028
        strebe(b, (x, 2.85, -l), (x, 2.85, l), .012, 'blech')
    strebe(b, (0, 2.25, -.5), (0, 2.25, .45), .02, 'blech')
    for i in range(4):
        z, l = -.44 + i * .26, .30 - i * .035
        strebe(b, (-l, 2.25, z), (l, 2.25, z), .012, 'blech')


def kamin_mat(name):
    """Kaminputz: eigener, verwitterter Kalkputz, nicht in der Hausfarbe; an den Zuglöchern und unter der Haube rußschwarz"""
    k = K._neu(name, None, .7)
    c = k.farbmal(k.bild(K._tex('plastered_wall', 'color'), 1.2), tuple(float(.50 / max(x, .02)) for x in K._mittel('plastered_wall')))
    c = k.farbmal(c, (1., .92, .80))
    c, r, nrm = K._altern(k, c, .92, .8, .18, .6, 0, DRECK, .006, 0, None)
    russ = k.spanne(k.plus(k.y, k.mal(k.math('SUBTRACT', k.rauschen(6, 3, sy=.5, versatz=2.7), .5), .55)), .98, 1.30, 0, .86, weich=True)
    k.fertig(k.mix(russ, c, (.040, .035, .031)), r, nrm)
    return name


def kamin(b):
    """Verputzter Kamin mit offenen Seiten unter einem kleinen Dach aus Hohlziegeln, wie rund ums Mittelmeer üblich"""
    b.quader(-.30, -.7, -.22, .30, 1.10, .22, 'kaminputz', ohne='uo')
    b.quader(-.34, 1.10, -.26, .34, 1.17, .26, 'kaminputz')
    b.quader(-.24, 1.17, -.16, .24, 1.42, .16, 'dunkel', ohne='uo')
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.quader(sx * .30 - .05, 1.17, sz * .22 - .05, sx * .30 + .05, 1.42, sz * .22 + .05, 'kaminputz', ohne='uo')
    b.quader(-.36, 1.42, -.28, .36, 1.47, .28, 'kaminputz', ohne='o')
    b.viereck((-.42, 1.46, .32), (.42, 1.46, .32), (.42, 1.64, 0), (-.42, 1.64, 0), 'ziegel')
    b.viereck((.42, 1.46, -.32), (-.42, 1.46, -.32), (-.42, 1.64, 0), (.42, 1.64, 0), 'ziegel')
    ziegelreihe(b, -.42, 4, (.35, 1.445), (.0, 1.645), h=.058, hs=.045, seg=3, saat=8)
    ziegelreihe(b, -.42, 4, (-.35, 1.445), (.0, 1.645), h=.058, hs=.045, seg=3, saat=9)
    b.flaeche([(.36, 1.47, .28), (.36, 1.47, -.28), (.36, 1.64, 0)], 'kaminputz')
    b.flaeche([(-.36, 1.47, -.28), (-.36, 1.47, .28), (-.36, 1.64, 0)], 'kaminputz')


def gew(b, prof, pfad, zu=True):
    """Gewände um eine Öffnung: die Ansicht in voller Schärfe, die Laibung (letztes Stück des Profils) mit halber"""
    b.zug(prof[:-1], pfad, 'stein', zu=zu)
    b.zug(prof[-2:], pfad, 'laibung', zu=zu)


# =====================================================================================================================
# Satz 1: Stadt
# =====================================================================================================================
def stadt(aus, vorschau):
    global K
    bogenbild = schriftbogen(list(dict.fromkeys(w for l in WORTE_STADT.values() for _, w, _ in l)))
    K = Bausatz('mittelmeer', a[0], aus)
    K.bogen = bogenbild
    K.quellen['Schriften'] = SCHRIFTEN
    K._backe = verbunden(K, K._backe)
    grundstoffe()
    stein_mat('stein', 'Travertine009', 1.2, .58, (1., .95, .85), schmutz=.5, streifen=.42)
    stein_mat('laibung', 'Travertine009', 1.2, .58, (1., .95, .85), schmutz=.5, streifen=.42, dichte=.5)
    stein_mat('steinfuss', 'Travertine009', 1.2, .52, (1., .95, .86), moos=.12, patina=.5, schmutz=.6, dichte=.7)
    K.foto('putz', 'plastered_wall', 2., tint='wand', hell=.80, schmutz=.6, var=.08, streifen=.4, relief=.6, kante=.004, dichte=.4)
    K.lack('tuer', 'PaintedWood009C', 1.1, hell=.50, abrieb=.6, dichte=.7)
    K.lack('tor', 'PaintedWood009C', 1.1, hell=.46, bretter=.15, abrieb=.7, dichte=.6)
    K.lack('rollo', 'PaintedWood009C', 1.1, lamellen=.042, hell=.70, abrieb=.3, dichte=.6)
    K.foto('rolltor', 'painted_metal_shutter', 2., hell=.40, farbe=(.92, .96, 1.), schmutz=.7, var=.12, streifen=.6, relief=1., kante=0, dichte=.6)
    klima_mat('klimagitter', -.13, .28)
    K.farbton('klima', (.70, .70, .66), rau=.5, schmutz=.6, var=.08, dichte=.5)
    K.glas('solar', vorhang=0, farbe=(.012, .02, .05))

    G, E = 3.3, 4.1
    # ---------- Obergeschoss, Familie 1: Fenster mit Brüstung und Lamellenläden (Rom, Florenz, Nizza) ----------
    W, H, SITZ = 1.0, 1.70, .80        # Oberkante unter 2,7 m, damit das Kranzgesims im obersten Geschoss Platz hat
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    GEW = [(.15, 0), (.15, .035), (.03, .035), (0, .015), (0, -.20)]

    b = K.teil('og_a', 'og', loch=L, sitz=SITZ, gewicht=5, familie='persiane')
    gew(b, GEW, L)
    bank(b, W)
    b.fenster(L, .14, 'rahmen', 'glas', nx=2, ny=3)
    laden_auf(b, W, H, -1, 7)
    laden_auf(b, W, H, 1, 13)

    b = K.teil('og_zu', 'og', ohneAnbau=1, loch=L, sitz=SITZ, gewicht=3, familie='persiane')
    gew(b, GEW, L)
    bank(b, W)
    b.scheibe(L, -.11, 'dunkel')
    laden_zu(b, W, H, -1)
    laden_zu(b, W, H, 1)

    b = K.teil('og_halb', 'og', loch=L, sitz=SITZ, gewicht=2.5, familie='persiane')
    gew(b, GEW, L)
    bank(b, W)
    b.fenster(L, .14, 'rahmen', 'glas', nx=2, ny=3)
    laden_zu(b, W, H, -1)
    laden_auf(b, W, H, 1, 62, beid=True)

    # ---------- Familie 2: Fenstertüren mit Eisenbalkon oder Brüstungsgitter (Barcelona, Lissabon, Madrid, Neapel) ----------
    WT, HT, ST = 1.05, 2.18, .08
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    GEWT = [(.16, 0), (.16, .04), (.03, .04), (0, .02), (0, -.22)]

    def tuerfenster(b, laeden, sturz=True, glas=True, schwelle=True):
        gew(b, GEWT, [(WT / 2, 0), (WT / 2, HT), (-WT / 2, HT), (-WT / 2, 0)], zu=False)
        if sturz:
            b.profil([(0, HT + .17), (.05, HT + .18), (.10, HT + .23), (.10, HT + .26), (0, HT + .28)], -WT / 2 - .21, WT / 2 + .21, 'stein', enden=True)
        if schwelle:
            b.profil([(0, -.07), (.07, -.07), (.08, -.05), (.08, 0), (-.22, 0)], -WT / 2 - .16, WT / 2 + .16, 'stein', enden=True)
        if glas:
            b.fenster(LT, .14, 'rahmen', 'glas', nx=2, ny=4)
        else:
            b.scheibe(LT, -.11, 'dunkel')
        if laeden == 'auf':
            laden_auf(b, WT, HT, -1, 9, quer=2)
            laden_auf(b, WT, HT, 1, 5, quer=2)
        elif laeden == 'zu':
            laden_zu(b, WT, HT, -1, quer=2)
            laden_zu(b, WT, HT, 1, quer=2)

    def balkon(b, bx, bz, n, konsolen, ns=2):
        b.profil([(0, -.10), (bz - .03, -.10), (bz, -.075), (bz, -.02), (bz - .02, 0), (0, 0)], -bx, bx, 'stein', enden=True)
        for x in konsolen:
            konsole(b, x, -.10, bz - .12, .36)
        gelaender(b, -bx + .035, bx - .035, bz - .045, 0, 1.0, n, ns)

    b = K.teil('og_tuer', 'og', ohneAnbau=1, loch=LT, sitz=ST, gewicht=3, familie='balkone')        # Brüstungsgitter, Läden offen
    tuerfenster(b, 'auf')
    gitterchen(b, WT)

    b = K.teil('og_tuer_zu', 'og', ohneAnbau=1, loch=LT, sitz=ST, gewicht=2.4, familie='balkone')   # Läden geschlossen
    tuerfenster(b, 'zu', glas=False)
    gitterchen(b, WT)

    b = K.teil('og_tuer_balkon', 'og', ohneAnbau=1, loch=LT, sitz=ST, gewicht=1.5, familie='balkone')   # eigener kleiner Balkon
    tuerfenster(b, 'auf', schwelle=False)
    balkon(b, .80, .50, 8, (-.56, .56))

    b = K.teil('og_tuer_rollo', 'og', ohneAnbau=1, loch=LT, sitz=ST, gewicht=1.1, familie='balkone')    # Balkon mit Rollo, das über das Geländer hängt (persiana)
    tuerfenster(b, None, schwelle=False)
    balkon(b, .80, .50, 8, (-.56, .56))
    xa, xb, pts = -WT / 2 + .03, WT / 2 - .03, [(HT - .02, -.06), (1.035, .47), (.40, .485)]
    for (ya, za), (yb, zb) in zip(pts, pts[1:]):
        b.viereck((xa, yb, zb), (xb, yb, zb), (xb, ya, za), (xa, ya, za), 'rollo')
        b.viereck((xb, yb, zb - .006), (xa, yb, zb - .006), (xa, ya, za - .006), (xb, ya, za - .006), 'rollo')
    b.quader(xa - .01, .36, .47, xb + .01, .40, .50, 'lack', ohne='h')

    # Fenster und Fenstertür ohne Läden, mit weißen Sprossen (Lissabon, Porto, Madrid, Sevilla)
    b = K.teil('og_tuer_s', 'og', ohneAnbau=1, loch=LT, sitz=ST, gewicht=2, familie='sprossen')
    tuerfenster(b, None)
    gitterchen(b, WT)
    b = K.teil('og_s', 'og', loch=L, sitz=SITZ, gewicht=2, familie='sprossen')
    gew(b, GEW, L)
    bank(b, W, aus=.07, ueber=.16)
    b.fenster(L, .12, 'rahmen', 'glas', nx=2, ny=4)

    b = K.teil('og_balkon', 'og', loch=LT, sitz=ST, gewicht=1, balkon=1)                   # breiter Balkon auf der Mittelachse
    tuerfenster(b, 'auf', schwelle=False)
    balkon(b, 1.16, .74, 12, (-.86, 0, .86), ns=3)
    topf(b, -.92, .48, r=.14, h=.24, pflanze=.30)
    topf(b, .90, .50, r=.12, h=.22, pflanze=.26)

    # Hauptgeschoss: Fenstertür mit Gesims auf Konsolen und Fries
    b = K.teil('og_edel', 'og', ohneAnbau=1, loch=LT, sitz=ST, gewicht=1, edel=1)
    tuerfenster(b, 'auf', sturz=False)
    b.quader(-WT / 2 - .16, HT + .16, 0, WT / 2 + .16, HT + .27, .03, 'stein', ohne='hu')
    b.profil([(.03, HT + .27), (.09, HT + .28), (.16, HT + .33), (.16, HT + .36), (0, HT + .38)], -WT / 2 - .32, WT / 2 + .32, 'stein', enden=True)
    for s in (-1, 1):
        konsole(b, s * (WT / 2 + .235), HT + .27, .14, .30, breite=.11)
    gitterchen(b, WT)

    # ---------- Familie 3: jüngere Häuser, breite Fenster mit Rollladen ----------
    WR, HR, SR = 1.25, 1.48, .95
    LR = bogen('gerade', -WR / 2, WR / 2, 0, HR)
    for name, gewicht, anteil in (('og_r_halb', 4.5, .42), ('og_r_zu', 2, 1.)):
        b = K.teil(name, 'og', loch=LR, sitz=SR, gewicht=gewicht, familie='rollladen', **({} if anteil < 1 else {'ohneAnbau': 1}))
        b.laibung(LR, .17, 'laibung')
        b.profil([(0, -.06), (.05, -.06), (.065, -.045), (.065, -.005), (0, .012)], -WR / 2 - .07, WR / 2 + .07, 'stein', enden=True)
        if anteil < 1:
            b.fenster(LR, .17, 'rahmen', 'glas', nx=2, ny=1)
        else:
            b.scheibe(LR, -.2, 'dunkel')
        yu = HR * (1 - anteil)
        b.viereck((-WR / 2, yu, -.10), (WR / 2, yu, -.10), (WR / 2, HR, -.10), (-WR / 2, HR, -.10), 'rollo')
        ys = max(yu, .039)        # ganz geschlossen: Endleiste 4 mm über der Fensterbank
        b.quader(-WR / 2, ys - .035, -.118, WR / 2, ys, -.088, 'lack', ohne='hlr')

    # ---------- Dachgeschoss: niedrige Fenster unter dem Kranzgesims ----------
    WD, HD, SD = .90, .95, 1.0
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    GEWD = [(.12, 0), (.12, .03), (0, .03), (0, -.20)]
    b = K.teil('dg_a', 'dg', loch=LD, sitz=SD, gewicht=3)
    gew(b, GEWD, LD)
    bank(b, WD, aus=.07, ueber=.15)
    b.fenster(LD, .14, 'rahmen', 'glas', nx=2, ny=2)
    laden_auf(b, WD, HD, -1, 6, quer=0)
    laden_auf(b, WD, HD, 1, 10, quer=0)
    b = K.teil('dg_zu', 'dg', loch=LD, sitz=SD, gewicht=1.6)
    gew(b, GEWD, LD)
    bank(b, WD, aus=.07, ueber=.15)
    b.scheibe(LD, -.11, 'dunkel')
    laden_zu(b, WD, HD, -1, quer=0)
    laden_zu(b, WD, HD, 1, quer=0)

    # ---------- Erdgeschoss: Portal, Haustür, Läden, Bar, Gitterfenster, Tor. Die Wand dahinter ist die Wandart 'fugen' (gebänderter Quaderputz) ----------
    # Haustür der Nachkriegshäuser: Eisen und Glas, schlichter Steinrahmen
    XM, HM = .68, 2.44
    LM = bogen('gerade', -XM, XM, 0, HM)
    b = K.teil('eg_tuer_glas', 'eg', art='tuer', loch=LM, sitz=0, gewicht=1.2, boden=1)
    gew(b, [(.12, 0), (.12, .03), (0, .03), (0, -.26)], LM[1:] + LM[:1], zu=False)
    b.scheibe(LM, -.23, 'glas')
    for x0, x1 in ((-XM, -XM + .06), (-.24, -.18), (XM - .06, XM)):
        b.quader(x0, 0, -.23, x1, HM, -.18, 'eisen', ohne='hou' + ('l' if x0 == -XM else 'r' if x1 == XM else ''))
    for y0, y1 in ((.02, .16), (.92, .98), (2.02, 2.08), (HM - .06, HM)):
        b.quader(-XM, y0, -.23, XM, y1, -.185, 'eisen', ohne='hlr')
    for i in range(6):                                  # senkrechte Zierstäbe vor dem breiten Flügel
        vstab(b, -.10 + i * .136, .16, 2.02, -.19, .016)
    b.quader(-.13, 1.02, -.18, -.09, 1.34, -.12, 'blech', ohne='h')
    b.quader(-XM, 0, -.26, XM, .05, .10, 'steinfuss', ohne='hu')

    def rahmen(b, x0, x1, yo, breite=.14, tiefe=.18):
        """Steinrahmen um eine Ladenöffnung, unten offen"""
        pf = [(x1, 0), (x1, yo), (x0, yo), (x0, 0)]
        b.zug([(breite, 0), (breite, .04), (0, .04)], pf, 'stein', zu=False)
        b.zug([(0, .04), (0, -tiefe)], pf, 'laibung', zu=False)

    # Portal: Rundbogen mit Keilsteinen und Quadern am Gewände, schwere Flügeltür mit Füllungen, Oberlicht mit Eisenfächer
    RP, HP = .76, 2.05
    LP = bogen('rund', -RP, RP, 0, HP, n=13)
    b = K.teil('eg_portal', 'eg', art='tuer', loch=LP, sitz=0, gewicht=1, boden=1)
    b.zug([(0, .03), (0, -.30)], LP[1:] + LP[:1], 'laibung', zu=False)
    n = 9
    for i in range(n):
        t0, t1, mitte = math.pi * i / n, math.pi * (i + 1) / n, i == n // 2
        ra, v = RP + (.40 if mitte else .34), (.085 if mitte else .06 if i % 2 == 0 else .035)
        P = lambda rr, t, z: (rr * math.cos(t), HP + rr * math.sin(t), z)
        b.viereck(P(RP, t0, v), P(ra, t0, v), P(ra, t1, v), P(RP, t1, v), 'stein')
        b.viereck(P(RP, t0, 0), P(ra, t0, 0), P(ra, t0, v), P(RP, t0, v), 'stein')
        b.viereck(P(ra, t1, 0), P(RP, t1, 0), P(RP, t1, v), P(ra, t1, v), 'stein')
        b.viereck(P(ra, t0, v), P(ra, t0, 0), P(ra, t1, 0), P(ra, t1, v), 'stein')
        b.viereck(P(RP, t0, 0), P(RP, t0, v), P(RP, t1, v), P(RP, t1, 0), 'stein')
    for s in (-1, 1):       # Quader am Gewände, abwechselnd vortretend
        for j in range(5):
            ya, yb, v = .05 + j * (HP - .05) / 5, .05 + (j + 1) * (HP - .05) / 5, (.06 if j % 2 else .035)
            xa, xb = sorted((s * (RP - .004), s * (RP + (.34 if j % 2 else .28))))
            b.quader(xa, ya, 0, xb, yb, v, 'stein', ohne='h' + ('' if j % 2 else 'ou'))
    b.scheibe(bogen('gerade', -RP, RP, 0, HP), -.28, 'tuer')
    b.quader(-.014, 0, -.28, .014, HP, -.262, 'tuer', ohne='hou')
    for s in (-1, 1):
        for ya, yb in ((.16, .68), (.80, 1.52), (1.64, 1.92)):
            b.quader(s * .41 - .26, ya, -.28, s * .41 + .26, yb, -.258, 'tuer', ohne='h')
        b.quader(s * .09 - .022, .98, -.28, s * .09 + .022, 1.10, -.235, 'eisen', ohne='h')
    b.quader(-RP, HP, -.28, RP, HP + .09, -.22, 'tuer', ohne='hlr')
    b.scheibe([(RP * math.cos(t * math.pi / 9), HP + .09 + (RP - .09) * math.sin(t * math.pi / 9)) for t in range(10)], -.27, 'glas')
    for i in range(1, 8):
        t = math.pi * i / 8
        strebe(b, (.0, HP + .09, -.255), ((RP - .04) * math.cos(t), HP + .09 + (RP - .13) * math.sin(t), -.255), .02, 'eisen')
    b.quader(-RP, 0, -.30, RP, .05, .12, 'steinfuss', ohne='hu')

    # Haustür eines einfacheren Hauses: Steinrahmen mit Gesims, Oberlicht mit Gitter
    XH, HH = .60, 2.62
    LH = bogen('gerade', -XH, XH, 0, HH)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LH, sitz=0, gewicht=1.3, boden=1)
    gew(b, [(.17, 0), (.17, .045), (.03, .045), (0, .025), (0, -.26)], LH[1:] + LH[:1], zu=False)
    b.profil([(.045, HH + .17), (.09, HH + .18), (.15, HH + .23), (.15, HH + .26), (0, HH + .28)], -XH - .24, XH + .24, 'stein', enden=True)
    b.scheibe(bogen('gerade', -XH, XH, 0, 2.08), -.24, 'tuer')
    b.quader(-.012, 0, -.24, .012, 2.08, -.224, 'tuer', ohne='hou')
    for s in (-1, 1):
        for ya, yb in ((.14, .82), (.94, 1.94)):
            b.quader(s * .31 - .21, ya, -.24, s * .31 + .21, yb, -.22, 'tuer', ohne='h')
        b.quader(s * .07 - .02, 1.0, -.24, s * .07 + .02, 1.11, -.20, 'eisen', ohne='h')
    b.quader(-XH, 2.08, -.24, XH, 2.16, -.19, 'tuer', ohne='hlr')
    b.scheibe([(-XH, 2.16), (XH, 2.16), (XH, HH), (-XH, HH)], -.23, 'glas')
    b.gitter(-XH, 2.16, XH, HH, -.20, 6, 1, 'eisen')
    b.quader(-XH, 0, -.26, XH, .05, .10, 'steinfuss', ohne='hu')

    # Laden oder Garage mit heruntergelassenem Rolltor
    XS, HS = 1.05, 2.70
    b = K.teil('eg_laden_zu', 'eg', art='laden', loch=bogen('gerade', -XS, XS, 0, HS), sitz=0, gewicht=1.1, boden=1)
    rahmen(b, -XS, XS, HS)
    b.viereck((-XS, 0, -.15), (XS, 0, -.15), (XS, 2.44, -.15), (-XS, 2.44, -.15), 'rolltor')
    b.quader(-XS, 2.44, -.18, XS, HS, -.05, 'blech', ohne='hlro')
    for s in (-1, 1):
        b.quader(s * XS - (.055 if s > 0 else 0), 0, -.17, s * XS + (0 if s > 0 else .055), 2.44, -.115, 'blech', ohne='hou' + ('r' if s > 0 else 'l'))
    b.quader(-XS + .055, 0, -.16, XS - .055, .10, -.125, 'blech', ohne='hlru')

    # Läden mit Auslage; jede Spielart nimmt die Wörter ihrer Sprache
    for art, heb in (('gast', 0.), ('dosen', .1), ('buecher', 0.), ('flaschen', 0.), ('brot', .1)):
        auslage(art, art, heb)
    for name, ware, extra in (('eg_gast', 'gast', dict(schirm=True)), ('eg_cafe', 'gast', dict(tuer='links', bruestung='tuer', schirm=True)), ('eg_apotheke', 'dosen', dict(tuer='links', gewicht=.3)), ('eg_buch', 'buecher', dict(bruestung='tuer', gewicht=.5)),
                              ('eg_kost', 'flaschen', dict(tuer='links')), ('eg_brot', 'brot', dict(tuer='rechts', bruestung='tuer')), ('eg_obst', 'flaschen', dict(tuer='rechts', stiege=True, schirm=True))):
        geschaeft(name, ware, 1.05, 2.56, .40, **extra)
    schilder(WORTE_STADT, 1.05, 2.56, .14, .40)

    # Hochparterre-Fenster mit vorgebautem Eisengitter (reja)
    XG, SG0, HG0 = .55, 1.45, 1.55
    LG = bogen('gerade', -XG, XG, 0, HG0)
    b = K.teil('eg_gitter', 'eg', art='fenster', loch=LG, sitz=SG0, gewicht=2.)
    gew(b, [(.14, 0), (.14, .04), (.03, .04), (0, .02), (0, -.20)], LG)
    b.profil([(0, -.14), (.09, -.14), (.12, -.11), (.12, -.012), (0, .012)], -XG - .22, XG + .22, 'stein', enden=True)
    for s in (-1, 1):
        konsole(b, s * (XG + .06), -.14, .11, .26, breite=.10)
    b.fenster(LG, .16, 'rahmen', 'glas', nx=2, ny=3)
    zg = .17
    for y in (.03, HG0 / 2, HG0 - .06):
        b.quader(-XG - .06, y, zg - .008, XG + .06, y + .03, zg + .008, 'eisen', ohne='lrh')
    for y in (.03, HG0 - .06):
        for s in (-1, 1):
            b.quader(s * (XG + .06) - .008, y, .04, s * (XG + .06) + .008, y + .03, zg + .008, 'eisen', ohne='hv')
    for i in range(7):
        vstab(b, -XG - .06 + (2 * XG + .12) * (i + .5) / 7, -.02, HG0 + .04, zg, .02)

    # Tor: Segmentbogen mit Brettertor, Prellsteine an den Gewänden (Einfahrt, Werkstatt, Garage)
    XT, HT2 = 1.05, 2.45
    LTo = bogen('segment', -XT, XT, 0, HT2, .36, n=11)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LTo, sitz=0, gewicht=1, boden=1)
    gew(b, [(.16, 0), (.16, .05), (0, .05), (0, -.26)], LTo[1:] + LTo[:1], zu=False)
    b.scheibe(LTo, -.22, 'tor')
    b.quader(-.014, 0, -.22, .014, HT2 + .34, -.203, 'tor', ohne='hou')
    for s in (-1, 1):
        for y in (.45, 1.95):
            xa, xb = sorted((s * XT, s * (XT - .62)))
            b.viereck((xa, y, -.214), (xb, y, -.214), (xb, y + .07, -.214), (xa, y + .07, -.214), 'beschlag')
        b.dreh([(.15, 0), (.13, .30), (.07, .50), (0, .54)], s * (XT - .03), .10, 5, 'steinfuss')

    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)      # Steinsockel am Wandfuß
    b.profil([(.05, 0), (.05, .50), (.03, .56), (0, .56)], 0, 2.0, 'steinfuss')

    # ---------- Bänder ----------
    for name, traufe in (('sims', 0), ('sims_traufe', 1)):      # Kranzgesims mit Kragsteinen; die Dachkante liegt knapp darüber. An der Traufe liegt die unterste Ziegelreihe gleich mit auf
        b = K.teil(name, 'sims', breite=1.26, **({'traufe': 1} if traufe else {}))
        b.profil([(0, -.50), (.04, -.50), (.05, -.47), (.10, -.44), (.10, -.37), (.31, -.35), (.31, -.25), (.35, -.21), (.37, -.15), (.37, -.125), (0, -.10)], 0, 1.26, 'stein')
        for i in range(3):
            x = .21 + i * .42
            b.quader(x - .065, -.455, .10, x + .065, -.36, .29, 'stein', ohne='ho')
        if traufe:
            traufziegel(b, 6, .42, 19)

    b = K.teil('band', 'band', breite=2.0)      # Gurtgesims über dem Erdgeschoss
    b.profil([(0, -.15), (.04, -.15), (.065, -.11), (.065, -.03), (.12, .03), (.12, .075), (.085, .105), (0, .12)], 0, 2.0, 'stein')

    b = K.teil('krone', 'krone', breite=6.0)    # Eisengeländer einer Dachterrasse auf der Brüstung
    for x in (.05, 1.5, 3.0, 4.5, 5.95):
        b.stab((x, .50, -.10), (x, 1.12, -.10), .035, 'eisen')
    for y in (.72, .90, 1.08):
        b.quader(0, y, -.112, 6.0, y + .024, -.088, 'eisen', ohne='lr')

    # ---------- Dach ----------
    K.foto('dachputz', 'plastered_wall', 2., tint='wand', hell=.80, schmutz=.7, var=.1, streifen=.5, relief=.6, kante=.006, dichte=.35)
    firstziegel()
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=2, kernton='#a59a88')
    kamin(b)
    b = K.teil('dach_antenne', 'dach', art='antenne', gewicht=2.4)
    antenne(b)
    b = K.teil('dach_schuessel', 'dach', art='antenne', gewicht=1)
    b.stab((0, -.6, 0), (0, 1.0, 0), .045, 'blech')
    schuessel(b, (0, 1.05, .16), (.3, .5, .8), r=.40)
    b = K.teil('dach_tank', 'dach', art='tank', gewicht=1, nur='flach')       # Wassertank auf gemauertem Sockel
    b.quader(-.58, -.6, -.58, .58, .30, .58, 'dachputz', ohne='u')
    b.dreh([(.52, .30), (.52, 1.42), (.44, 1.52), (.12, 1.56), (.12, 1.62), (0, 1.62)], 0, 0, 10, 'blech')
    strebe(b, (.50, .30, 0), (.50, 1.3, 0), .03, 'eisen')
    b = K.teil('dach_solar', 'dach', art='tank', gewicht=1, nur='flach')      # Sonnenkollektor mit liegendem Speicher, wie an der türkischen Küste und auf den Inseln
    Lg = Lage(b, (-.52, .12, .75), (1, 0, 0), (0, .68, -.73))
    Lg.vorn(0, 0, 1.04, 1.9, 0, 'solar')
    Lg.rand(0, 0, 1.04, 1.9, -.06, 0, 'blech')
    Lg.hinten(0, 0, 1.04, 1.9, -.06, 'blech')
    strebe(b, (-.62, 1.52, -.70), (.62, 1.52, -.70), .46, 'blech', n=8, deckel=True)
    for x in (-.45, .45):
        strebe(b, (x, -.5, -.66), (x, 1.36, -.66), .035, 'eisen')
        strebe(b, (x, -.5, .70), (x, .12, .70), .035, 'eisen')
        strebe(b, (x, .0, .70), (x, 1.2, -.66), .03, 'eisen')

    # ---------- Anbauten ----------
    b = K.teil('anbau_klima', 'anbau', hoehe=.18, anteil=.08, geschosse='og', familien=['sprossen', 'rollladen'])    # nur wo keine Läden aufschlagen: Außengerät einer Klimaanlage auf zwei Konsolen
    b.quader(-.40, .0, .05, .40, .54, .33, 'klima', ohne='v')
    b.viereck((-.40, .0, .33), (.40, .0, .33), (.40, .54, .33), (-.40, .54, .33), 'klimagitter')
    for x in (-.30, .30):
        strebe(b, (x, -.02, 0), (x, -.02, .34), .03, 'eisen')
        strebe(b, (x, -.30, 0), (x, -.03, .28), .022, 'eisen')
    b = K.teil('anbau_waesche', 'anbau', hoehe=-.16, anteil=.05, geschosse='og', platz='fenster')
    waesche(b)
    b = K.teil('anbau_lampe', 'anbau', hoehe=3.58, anteil=.07)                   # Laterne am geschwungenen Eisenarm
    strebe(b, (0, 0, 0), (0, .10, .30), .022, 'eisen')
    strebe(b, (0, .10, .30), (0, .06, .55), .022, 'eisen')
    strebe(b, (0, -.34, 0), (0, .08, .28), .016, 'eisen')
    strebe(b, (0, .06, .55), (0, -.02, .55), .012, 'eisen')
    b.dreh([(.0, -.50), (.065, -.48), (.12, -.14), (.135, -.12), (.05, -.03), (.0, -.02)], 0, .55, 4, 'glas')
    b.dreh([(.135, -.12), (.15, -.11), (.05, -.02), (.0, .0)], 0, .55, 4, 'eisen')

    # ---------- Kachelbare Flächen ----------
    putz_kachel('wand')
    K.kachel('mauer', 'Bricks094', 1.8)                     # Ziegel unter abgeplatztem Putz
    dach_kachel('dach')                                      # Mönch und Nonne, einzeln modelliert
    kalkstein_kachel()
    terrassen_kachel()
    azulejo_blau('azulejo', 'mittelmeer_azulejo')            # blau-weiße Fliesen als Wandbelag
    azulejo_muster('muster', 'mittelmeer_muster')            # gemusterte Fliesen in der Farbe des Hauses
    fugen_kachel('fugen', 'Travertine009', 2.76)             # Quaderputz der Erdgeschosse

    FARBEN = {'wand': ['#d9a65a', '#cf8d4a', '#e3c58c', '#d9a28a', '#c9743f', '#e6d3a8', '#b85c3c', '#dcb06e', '#e0b9a0', '#d2c3a4', '#c98a52', '#e2c27c', '#d8cdb8', '#cf9a7c'],
              'akzent': ['#2e4a36', '#3b5a45', '#4a3524', '#5b6b76', '#33443c', '#6b4a30', '#4e5f55', '#274034']}
    FUGEN = {'name': 'fugen', 'kachel': 'fugen', 'mauer': 'mauer', 'abplatzen': 0, 'feucht': .5, 'algen': .15, 'flecken': .35, 'laufspuren': .4, 'nur': 'eg', 'farben': ['#cfc3aa', '#d9cfbb', '#c2b7a0', '#e0d6c2', '#d9bd94', '#cbbfa8', '#d6ccb6', '#c8c2b4', '#d8b090', '#e0c9a4']}
    FUGEN_HAUS = dict({x: y for x, y in FUGEN.items() if x != 'farben'}, name='fugen_haus', hausfarbe=.90)      # Quaderputz im Ton des Hauses, eine Spur dunkler
    PUTZ = {'kachel': 'wand', 'mauer': 'mauer', 'abplatzen': .09, 'feucht': .42, 'algen': .10, 'flecken': .42, 'laufspuren': .5}
    K.regeln = {
        'feld': [2.5, 3.2], 'geschoss': G, 'erdgeschoss': E, 'rand': .3,
        'wand': dict(PUTZ, name='putz', gewicht=1, eg='fugen', egAnteil=.6),
        'waende': [dict(PUTZ, name='putz2', gewicht=.7, eg='fugen_haus', egAnteil=.75), FUGEN, FUGEN_HAUS],
        'farben': FARBEN,
        'dach': {'form': 'walm', 'formen': [['walm', 3], ['sattel', 1.4]], 'neigung': 19, 'ueberstand': .42, 'dicke': DICKE, 'rand': '#8a6248', 'kachel': 'dach', 'farbe': '#ffffff', 'farben': DACHTON, 'flechten': .22, 'flecken': .40, 'kamine': 1.3},
        'haus': {'breite': [9, 17], 'traufsprung': 1.6},
        'balkon': .45, 'balkonGeschosse': [1, 2, 3], 'edel': .35, 'band': 1, 'baender': 'eg', 'dg': .45, 'krone': 0, 'symmetrie': .5,
        'tueren': {'abstand': 15, 'mitte': .5, 'wand': 5},
    }
    K.fertig(None)
    K.basis = open(os.path.join(K.aus, K.name + '.json'), encoding='utf-8').read()
    alle = [t.name for t in K.teile]
    ziegeldach = [n for n in alle if n not in ('krone', 'dach_tank', 'dach_solar')]
    terrasse = [n for n in alle if n not in ('sims_traufe', 'dach_first')]
    unten = lambda n, g, *fam: (n, {'rolle': 'eg', 'art': 'fenster', 'sitz': 1.12, 'gewicht': g, 'familien': list(fam)})
    UNTEN = [unten('og_a', 1., 'persiane', 'balkone'), unten('og_zu', 1.1, 'persiane', 'balkone'), unten('og_r_halb', 1.4, 'rollladen'), unten('og_r_zu', .7, 'rollladen'), unten('og_s', 2., 'sprossen')]
    GLAS = {'eg_tuer_glas': {'familien': ['rollladen', 'sprossen']}}
    lg = lambda s: sprache(WORTE_STADT, s)
    REIN = lambda **x: dict(K.regeln['dach'], **x)
    spielart('mittelmeer', K.regeln, ziegeldach, mehr=dict(GLAS, og_s={'gewicht': .8}, og_tuer_s={'gewicht': .7}), dazu=UNTEN, worte=lg('it'))
    SPANISCH = dict(GLAS, og_s={'gewicht': 1.2}, og_tuer_s={'gewicht': 2.2}, og_tuer={'gewicht': 4.}, og_tuer_balkon={'gewicht': 2.4}, og_tuer_rollo={'gewicht': 2.}, og_a={'gewicht': 3.}, og_zu={'gewicht': 2.}, og_halb={'gewicht': 1.5})
    # Spanien nördlich von Andalusien: Balkontüren mit Eisengittern in fast jeder Achse, Rollläden, hellere Wände
    spielart('mittelmeer_spanien', dict(K.regeln, balkon=.7, farben={'wand': ['#e0c492', '#d9b27a', '#ead9b8', '#e6cfa8', '#cf9a6c', '#e8dcc6', '#d8a888', '#dcc7a2', '#c98a5e', '#efe4cc', '#d6bf98'], 'akzent': FARBEN['akzent'] + ['#5a3a26', '#7a5a40', '#6f6a5c']}), ziegeldach, mehr=SPANISCH, dazu=UNTEN, worte=lg('es'))
    # Nizza, Marseille, Avignon, Korsika: gelbe und rosa Fassaden, blasse Lamellenläden
    spielart('mittelmeer_frankreich', dict(K.regeln, balkon=.4, farben={'wand': ['#e8c98c', '#e2b878', '#dfa98c', '#ecd9b0', '#e6c4a4', '#d99a78', '#f0e2c4', '#d8b48c', '#e4d2b0'], 'akzent': ['#7d9a94', '#8fa8b4', '#6f8a7c', '#9aa88e', '#5f7f8c', '#a8aa98', '#6a8a98', '#7a8f6e']}), ziegeldach, mehr=dict(GLAS, og_a={'gewicht': 7}, og_zu={'gewicht': 4}, og_halb={'gewicht': 3}, og_s={'gewicht': .3}, og_tuer_s={'gewicht': .4}, og_tuer_rollo={'gewicht': .2}, og_r_halb={'gewicht': .6}, og_r_zu={'gewicht': .3}), dazu=UNTEN, worte=lg('fr'))
    # Split, Trogir, Dubrovnik, Zadar: heller Kalkstein, grüne Läden, kräftigere Ziegel
    KALKQUADER = {'kachel': 'kalkstein', 'abplatzen': 0, 'feucht': .30, 'algen': .14, 'flecken': .18, 'laufspuren': .35}
    spielart('mittelmeer_kroatien', dict(K.regeln, wand=dict(KALKQUADER, name='quader', gewicht=1., farben=['#efe9dc', '#ddd3bd', '#f5f0e6', '#d3cab6', '#ead9b8', '#e4e0d6']), balkon=.2, edel=.25,
                                         waende=[dict(PUTZ, name='putz', gewicht=1., eg='quader', egAnteil=.5, farben=['#ead9b4', '#e6c48c', '#efe6d2', '#deb494', '#f0ead8', '#e8cfa4', '#d9d6c4', '#e6bfa6'])],
                                         farben={'wand': ['#efe9dc'], 'akzent': ['#2f5a3c', '#36684a', '#2a4d35', '#3d6b4e', '#4a7058', '#5b6e60']}, dach=REIN(farben=['#ffffff', '#fff0e2', '#ffe9d8', '#f6e2d2', '#ffffff'], flechten=.12, flecken=.30)),
             ziegeldach, mehr=dict(GLAS, og_a={'gewicht': 7}, og_zu={'gewicht': 4}, og_halb={'gewicht': 3}, og_s={'gewicht': 1.}, og_tuer_s={'gewicht': .4}, og_tuer_rollo={'gewicht': .1}, og_r_halb={'gewicht': .2}, og_r_zu={'gewicht': .1}), dazu=UNTEN, worte=lg('hr'))
    # Dachterrassen statt Ziegeln
    FLACH = {'form': 'flach', 'neigung': 3, 'ueberstand': 0, 'kachel': 'terrasse', 'farbe': '#efe3cf', 'farben': ['#efe3cf', '#e4d6c0', '#f3ebda', '#d9cab4', '#dcc0a4'], 'kamine': 2.3, 'attika': .55}
    HELL = lambda **x: dict(PUTZ, name='putz', gewicht=1, eg='fugen', egAnteil=.45, **x)
    WARM = ['#e6d3a8', '#dcb06e', '#e9e1cf', '#e3c58c', '#cfa77a', '#ece6d8', '#e0b9a0', '#c98f5c', '#ead9b8', '#f0ead9', '#c9785a', '#d8cbb4']
    spielart('mittelmeer_flach', dict(K.regeln, dach=FLACH, krone=.6, dg=.2, wand=HELL(), waende=[FUGEN], farben={'wand': ['#f2ede0', '#efe6d2', '#e9d8b0', '#f4f0e6', '#e3c58c', '#ece6d8', '#dcb06e', '#f0ead9', '#c9785a', '#e6d9c0'], 'akzent': FARBEN['akzent'] + ['#6f7f6a', '#7a6248', '#3f5f78']}), terrasse, mehr=dict(SPANISCH, eg_gitter={'gewicht': 3.}), dazu=UNTEN, worte=lg('es'))
    spielart('mittelmeer_flach_it', dict(K.regeln, dach=FLACH, krone=.45, dg=.2, wand=HELL(), waende=[FUGEN, FUGEN_HAUS, dict(PUTZ, name='putz2', gewicht=.5, eg='fugen_haus', egAnteil=.8)], farben={'wand': WARM, 'akzent': FARBEN['akzent'] + ['#6f7f6a', '#7a6248']}), terrasse, mehr=dict(GLAS, og_s={'gewicht': 1.}, og_tuer_s={'gewicht': 1.6}), dazu=UNTEN, worte=lg('it'))
    spielart('mittelmeer_griechenland', dict(K.regeln, dach=dict(FLACH, kamine=2.8), krone=.55, dg=.1, balkon=.75, wand=HELL(), waende=[FUGEN], farben={'wand': ['#efe9da', '#e9dcc0', '#e6c998', '#f3efe6', '#dfb88c', '#e4cfb0', '#d9a07c', '#ece2cc'], 'akzent': ['#4a5f6e', '#6b5a48', '#7a7a70', '#3f5f78', '#5a6a5c', '#8a8478']}), terrasse, mehr=dict(GLAS, og_r_halb={'gewicht': 5}, og_r_zu={'gewicht': 2.4}, og_tuer_rollo={'gewicht': 4}, og_a={'gewicht': 2.}, og_zu={'gewicht': 1.2}, og_halb={'gewicht': .8}, og_s={'gewicht': 1.}, og_tuer_s={'gewicht': 1.6}), dazu=UNTEN, worte=lg('el'))
    spielart('mittelmeer_tuerkei', dict(K.regeln, dach=dict(FLACH, kamine=2.8), krone=.35, dg=.1, balkon=.65, wand=HELL(), waende=[FUGEN], farben={'wand': ['#efe6d2', '#e6d2a8', '#e9c9a0', '#f1ede2', '#dfb9a0', '#d8d2c0', '#c9d2cc', '#e4d8c0'], 'akzent': ['#6b5a48', '#7a7a70', '#4a5f6e', '#8a8478', '#5a3a26']}), terrasse, mehr=dict(GLAS, og_r_halb={'gewicht': 4}, og_r_zu={'gewicht': 1.6}, og_tuer_rollo={'gewicht': 2.4}, og_a={'gewicht': .8}, og_zu={'gewicht': .5}, og_halb={'gewicht': .3}, og_s={'gewicht': 4.}, og_tuer_s={'gewicht': 4.}), dazu=UNTEN, worte=lg('tr'))
    # Portugal: je Haus eine Wand aus blau-weißen Fliesen, aus gemusterten Fliesen in einer Farbe oder aus Putz; Eisenbalkone, meist weiße Sprossenfenster ohne Läden
    FLIESEN = {'mauer': 'wand', 'abplatzen': .08, 'feucht': .3, 'algen': .08, 'flecken': .16, 'laufspuren': .30, 'eg': 'fugen', 'egAnteil': .85, 'rau': .32}
    spielart('mittelmeer_azulejo', dict(K.regeln, wand=dict(FLIESEN, name='blau', kachel='azulejo', gewicht=.42, farben=['#f4f4f0', '#eef1f4', '#f4efe2']), edel=.1, balkon=.75, dg=.3,
                                        waende=[dict(FLIESEN, name='muster', kachel='muster', gewicht=.45, farben=['#a9cbb0', '#e2c67e', '#a8c4dc', '#cf9a8a', '#e9e6da', '#c9a878', '#9cc4bf', '#b7c79a']),
                                                dict(PUTZ, name='putz', gewicht=.75, eg='fugen', egAnteil=.45, farben=['#ecc9be', '#eed88f', '#f3efe4', '#c6d4de', '#e3ad96', '#f2e6c0', '#f0ebe0', '#d98a6c']), dict(FUGEN, farben=['#dcd6c6', '#e4dfd2', '#cfc8b8', '#d8cfba'])],
                                        farben={'wand': ['#ecebe4'], 'akzent': ['#23452f', '#6a2420', '#2b3f5c', '#3b5a45', '#d8d6cc', '#5a2e20']}, dach=REIN(farben=['#ffffff', '#ffeee0', '#f8e4d6', '#fff4ea'], flechten=.15)),
             ziegeldach, dazu=UNTEN, worte=lg('pt'), mehr={'eg_tuer_glas': {'familien': ['rollladen', 'sprossen'], 'gewicht': .7}, 'og_s': {'gewicht': 3.5}, 'og_tuer_s': {'gewicht': 9}, 'og_tuer_rollo': {'familie': 'sprossen', 'gewicht': .4}, 'og_a': {'gewicht': 1.}, 'og_zu': {'gewicht': .6}, 'og_halb': {'gewicht': .4}, 'og_tuer_balkon': {'gewicht': 2.}, 'og_tuer': {'gewicht': 1.8}, 'og_tuer_zu': {'gewicht': 1.}, 'og_r_halb': {'gewicht': .4}, 'og_r_zu': {'gewicht': .2}, 'anbau_waesche': {'anteil': .10}})
    if vorschau:
        R = lambda *n: list(n)
        K.vorschau(vorschau, reihen=[R('eg_gast', 'eg_cafe', 'eg_apotheke', 'eg_buch', 'eg_kost', 'eg_brot'), R('eg_obst', 'eg_laden_zu', 'eg_tuer_glas', 'eg_portal', 'eg_tuer', 'eg_gitter'), R('eg_gitter', 'eg_tor', 'og_balkon', 'og_edel', 'og_tuer_rollo', 'og_s'), R('og_tuer', 'og_tuer_balkon', 'og_edel', 'og_tuer_rollo', 'og_tuer_zu', 'og_tuer'), R('og_a', 'og_halb', 'og_balkon', 'og_zu', 'og_r_halb', 'og_tuer_s'), R('dg_a', 'dg_zu', 'og_s', 'og_r_zu', 'dg_a', 'og_s')],
                   feld=2.85, wand=(.69, .39, .12), akzent=(.03, .07, .04))


# =====================================================================================================================
# Satz 2: Dorf, Bruchstein, Ligurien
# =====================================================================================================================
def dorf(aus, vorschau):
    global K
    bogenbild = schriftbogen(list(dict.fromkeys(w for l in WORTE_DORF.values() for _, w, _ in l)))
    K = Bausatz('mittelmeer_dorf', a[0], aus)
    K.bogen = bogenbild
    K.quellen['Schriften'] = SCHRIFTEN
    K._backe = verbunden(K, K._backe)
    K._wand = boden_tief(K._wand)
    grundstoffe()
    stein_mat('stein', 'sandstone_blocks_08', 3., .56, (1., .91, .75), patina=.3, schmutz=.42, streifen=.4)
    stein_mat('laibung', 'sandstone_blocks_08', 3., .52, (1., .90, .73), patina=.3, schmutz=.42, streifen=.4, dichte=.5)
    stein_mat('steinfuss', 'sandstone_blocks_08', 3., .46, (1., .92, .79), moos=.10, patina=.45, schmutz=.6, dichte=.7)
    stein_mat('tritt', 'sandstone_blocks_08', 3., .54, (1., .92, .78), patina=.15, schmutz=.12, streifen=0.)   # Stufen im Winkel: Dreck aus der Eckennähe färbt sie sonst dunkel
    K.foto('eckstein', 'sandstone_blocks_08', 3., tint='wand', hell=.64, farbe=(1.06, 1., .87), schmutz=.35, var=.14, streifen=.3, relief=1., kante=.006, dichte=.6)   # behauene Ecken aus demselben Stein wie die Mauer
    K.foto('kalkputz', 'plastered_wall', 2., tint='wand', hell=.84, schmutz=.2, var=.05, streifen=.2, relief=.5, kante=.004, dichte=.4)   # frisch gekalkt: die Untersicht bleibt hell
    K.foto('bruch', 'yellow_stone_wall', 2., schmutz=.7, var=.1, streifen=.4, moos=.2, relief=1.2, kante=.01, dichte=.6)
    K.foto('putz', 'plastered_wall', 2., tint='wand', hell=.80, schmutz=.6, var=.08, streifen=.4, relief=.6, kante=.004, dichte=.4)
    K.foto('dachputz', 'plastered_wall', 2., tint='wand', hell=.80, schmutz=.7, var=.1, streifen=.5, relief=.6, kante=.006, dichte=.35)
    K.foto('holz', 'Wood051', .8, hell=.30, farbe=(1.08, .95, .80), schmutz=.6, var=.14, streifen=.3, relief=.8, kante=.004, dichte=.6)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.125, abrieb=.85)
    K.lack('tuer', 'PaintedWood009C', 1.1, hell=.50, bretter=.15, abrieb=.75, dichte=.7)
    K.foto('rolltor', 'painted_metal_shutter', 2., hell=.40, farbe=(.92, .96, 1.), schmutz=.7, var=.12, streifen=.6, relief=1., kante=0, dichte=.6)
    K.farbton('gemalt', (.70, .65, .54), rau=.95, schmutz=.6, var=.24, dichte=.6)      # gemalte Rahmen und Quader, verblasst
    K.farbton('schatten', (.34, .29, .23), rau=.95, schmutz=.3, var=.24, dichte=.6)    # die aufgemalten Schattenlinien darunter
    K.farbton('weiss', (.78, .76, .70), rau=.93, schmutz=.35, var=.08, dichte=.5)      # gekalkte Bänder um Fenster und Türen (Amalfi)
    K.farbton('ocker', (.56, .315, .085), rau=.95, schmutz=.45, var=.22, dichte=.5)    # Farbsockel der weißen Dörfer
    K.farbton('almagra', (.30, .075, .045), rau=.95, schmutz=.45, var=.22, dichte=.5)
    K.farbton('sockelblau', (.075, .165, .36), rau=.95, schmutz=.45, var=.22, dichte=.5)
    K.farbton('blautopf', (.035, .110, .38), rau=.35, schmutz=.35, var=.1, dichte=.7)
    schilf_mat('schilf')
    genoise_mat('genoise')
    genoise_mat('genoise_u', unten=True)
    K.foto('tonplatte', 'Clay002', 1.4, hell=.40, farbe=(1.20, .86, .62), schmutz=.5, var=.16, relief=.4, kante=0, dichte=.6)

    G, E = 2.9, 3.2

    def brettladen(b, w, h, seite, winkel=6., z0=.03, y0=.02):
        """Offener Bretterladen; die Innenseite mit ihren zwei Querleisten zeigt zur Straße"""
        Lg = laden_auf(b, w, h, seite, winkel, y0=y0, z0=z0, art='brett')
        bw, hh, e = w / 2 - .005, h - y0 - .02, (.016 if seite > 0 else -.016)
        for ya in (hh * .14, hh * .76):
            (Lg.vorn if seite > 0 else Lg.hinten)(.02, ya, bw - .02, ya + .085, e + (.014 if seite > 0 else -.014), 'lack')
            Lg.rand(.02, ya, bw - .02, ya + .085, min(e, e * 1.875), max(e, e * 1.875), 'lack', ohne='lr')

    # ---------- Obergeschoss, Familie 1: kleine Fenster mit Bretterläden (Bauernhäuser der Toskana, der Provence, Dalmatiens) ----------
    WK, HK, SK = .82, 1.16, 1.0
    LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
    GEWK = [(.12, 0), (.12, .022), (0, .022), (0, -.22)]

    def klein(name, gewicht, links, rechts, blume=False):
        b = K.teil(name, 'og', loch=LK, sitz=SK, gewicht=gewicht, familie='bretter', **({'ohneAnbau': 1} if blume or links == 'zu' == rechts else {}))
        gew(b, GEWK, LK)
        bank(b, WK, aus=.07, ueber=.13)
        if links == 'zu' and rechts == 'zu':
            b.scheibe(LK, -.13, 'dunkel')
        else:
            b.fenster(LK, .17, 'holz', 'glas', nx=2, ny=2)
        for seite, wie in ((-1, links), (1, rechts)):
            if wie == 'auf':
                brettladen(b, WK, HK, seite, 5 if seite < 0 else 9)
            elif wie == 'zu':
                laden_zu(b, WK, HK, seite, art='brett', z=-.06)
        if blume:
            topf(b, .16, -.07, y=.012, r=.085, h=.15, pflanze=.2)
        return b
    klein('og_k_a', 4, 'auf', 'auf')
    klein('og_k_zu', 2, 'zu', 'zu')
    klein('og_k_halb', 2, 'zu', 'auf')
    klein('og_k_blume', 1.5, 'auf', 'auf', blume=True)

    # ---------- Familie 2: höhere Fenster mit Lamellenläden, ohne Steinrahmen (Dorfhäuser der Provence, Kleinstädte in Italien und Spanien) ----------
    WL, HL, SL = .95, 1.42, .88
    LL = bogen('gerade', -WL / 2, WL / 2, 0, HL)

    def pers(name, gewicht, links, rechts, familie='persiennes'):
        b = K.teil(name, 'og', loch=LL, sitz=SL, gewicht=gewicht, familie=familie, **({'ohneAnbau': 1} if links == 'zu' == rechts else {}))
        gew(b, [(.10, 0), (.10, .012), (0, .012), (0, -.20)], LL)
        b.profil([(0, -.09), (.05, -.09), (.065, -.075), (.065, -.005), (0, .012)], -WL / 2 - .13, WL / 2 + .13, 'stein', enden=True)
        if links == 'zu' and rechts == 'zu':
            b.scheibe(LL, -.13, 'dunkel')
        else:
            b.fenster(LL, .17, 'rahmen', 'glas', nx=2, ny=3)
        for seite, wie in ((-1, links), (1, rechts)):
            if wie == 'auf':
                laden_auf(b, WL, HL, seite, 6 if seite < 0 else 11, z0=.022)
            elif wie == 'halb':
                laden_auf(b, WL, HL, seite, 58, z0=.022, beid=True)
            elif wie == 'zu':
                laden_zu(b, WL, HL, seite, z=-.06)
        return b
    pers('og_l_a', 4, 'auf', 'auf')
    pers('og_l_zu', 2.5, 'zu', 'zu')
    pers('og_l_halb', 2, 'halb', 'zu')

    # Fenster mit vorstehendem Eisengitter bis über die Bank (reja) in glatt verputzter Laibung: die weißen Dörfer Andalusiens und des Alentejo
    b = K.teil('og_reja', 'og', ohneAnbau=1, loch=LL, sitz=SL, gewicht=3, familie='reja')
    b.laibung(LL, .17, 'putz')
    b.fenster(LL, .17, 'holz', 'glas', nx=2, ny=3)
    b.quader(-WL / 2 - .12, -.10, 0, WL / 2 + .12, -.02, .17, 'putz', ohne='h')
    b.quader(-WL / 2 - .12, HL + .03, 0, WL / 2 + .12, HL + .09, .17, 'putz', ohne='h')
    for y in (.10, HL * .5, HL - .10):
        b.quader(-WL / 2 - .06, y, .135, WL / 2 + .06, y + .022, .15, 'eisen', ohne='lrh')
        for q2 in (-1, 1):
            b.quader(q2 * (WL / 2 + .06) - .008, y, 0, q2 * (WL / 2 + .06) + .008, y + .022, .15, 'eisen', ohne='hv')
    for i in range(7):
        vstab(b, -WL / 2 - .06 + (WL + .12) * i / 6, -.02, HL + .03, .136, .018)

    # ---------- Familie 3: Ligurien. Gemalte Rahmen, grüne Läden mit ausgestellter Klappe, aufgemalte Scheinfenster ----------
    def gemalt(b, w, h, z=.008, unten=True):
        """Aufgemalter Fensterrahmen: Band rundum, Sturzfeld darüber, Brüstungsfeld darunter (unten; nicht an Balkontüren, dort hinge es unter der Platte in der Luft). Liegt flach auf der Wand"""
        for xa, ya, xb, yb in ((-w / 2 - .13, 0, -w / 2, h), (w / 2, 0, w / 2 + .13, h), (-w / 2 - .13, h, w / 2 + .13, h + .13), (-w / 2 - .20, h + .13, w / 2 + .20, h + .20), (-w / 2 - .13, -.20, w / 2 + .13, -.02))[:5 if unten else 4]:
            b.viereck((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), 'gemalt')
        for xa, ya, xb, yb in ((-w / 2 - .20, h + .105, w / 2 + .20, h + .13), (-w / 2 - .13, -.225, w / 2 + .13, -.20))[:2 if unten else 1]:      # Schatten unter Sturz und Brüstungsfeld
            b.viereck((xa, ya, z + .002), (xb, ya, z + .002), (xb, yb, z + .002), (xa, yb, z + .002), 'schatten')

    def klappladen(b, w, h, seite, z=-.06, hm=.46, kipp=24.):
        """Geschlossener Flügel nach Genueser Art: der untere Teil ist an der Oberkante angeschlagen und nach außen gestellt"""
        x0, bw = (-w / 2 + .006 if seite < 0 else .003), w / 2 - .009
        ym = h * hm
        fluegel(b, (x0, ym, z), (1, 0, 0), (0, 1, 0), bw, h - ym - .012, seiten='v', quer=0, rand=False)
        t = math.radians(kipp)
        fluegel(b, (x0 + bw, ym, z), (-1, 0, 0), (0, -math.cos(t), math.sin(t)), bw, ym - .02, seiten='vh', quer=0, d=.028)

    WG, HG, SG = .95, 1.45, .85
    LGm = bogen('gerade', -WG / 2, WG / 2, 0, HG)

    def lig(name, gewicht, wie):
        b = K.teil(name, 'og', loch=LGm, sitz=SG, gewicht=gewicht, familie='gemalt', **({} if wie == 'auf' else {'ohneAnbau': 1}))
        gemalt(b, WG, HG)
        b.laibung(LGm, .17, 'putz')
        b.profil([(0, -.06), (.045, -.06), (.06, -.045), (.06, -.005), (0, .012)], -WG / 2 - .06, WG / 2 + .06, 'stein', enden=True)
        if wie == 'auf':
            b.fenster(LGm, .17, 'rahmen', 'glas', nx=2, ny=3)
            laden_auf(b, WG, HG, -1, 4, z0=.016)
            laden_auf(b, WG, HG, 1, 8, z0=.016)
        else:
            b.scheibe(LGm, -.13, 'dunkel')
            for seite in (-1, 1):
                if wie == 'kipp':
                    klappladen(b, WG, HG, seite)
                else:
                    laden_zu(b, WG, HG, seite, z=-.06)
        return b
    lig('og_g_a', 3, 'auf')
    lig('og_g_kipp', 3, 'kipp')
    lig('og_g_zu', 2, 'zu')
    b = K.teil('og_g_finta', 'og', sitz=SG, gewicht=.8, familie='gemalt')    # Scheinfenster: Rahmen und geschlossene Läden nur aufgemalt
    gemalt(b, WG, HG)
    for s in (-1, 1):
        xa, xb = sorted((s * .004, s * WG / 2))
        b.viereck((xa, 0, .008), (xb, 0, .008), (xb, HG, .008), (xa, HG, .008), 'lamellen')
        for ya, yb in ((0, .07), (HG * .46 - .03, HG * .46 + .03), (HG - .06, HG)):
            b.viereck((xa, ya, .010), (xb, ya, .010), (xb, yb, .010), (xa, yb, .010), 'lack')

    # Fenstertür mit schmalem Eisenbalkon und Blumentöpfen
    WB, HB, SB = .95, 2.08, .08
    LB = bogen('gerade', -WB / 2, WB / 2, 0, HB)
    for name, band in (('og_balkon_d', False), ('og_balkon_g', True)):
        b = K.teil(name, 'og', loch=LB, sitz=SB, gewicht=1, balkon=1)
        if band:
            gemalt(b, WB, HB, unten=False)
        b.laibung(LB, .17, 'putz', unten=False)
        b.fenster(LB, .17, 'rahmen', 'glas', nx=2, ny=4)
        laden_auf(b, WB, HB, -1, 7, quer=2, z0=.016)
        laden_auf(b, WB, HB, 1, 4, quer=2, z0=.016)
        b.profil([(0, -.08), (.42, -.08), (.44, -.06), (.44, -.015), (.425, 0), (-.17, 0)], -.78, .78, 'stein', enden=True)
        for x in (-.60, .60):
            strebe(b, (x, -.45, 0), (x, -.09, .36), .028, 'eisen', n=4)
            strebe(b, (x, -.09, 0), (x, -.09, .40), .028, 'eisen', n=4)
        gelaender(b, -.75, .75, .40, 0, .98, 9, 2)
        topf(b, -.56, .26, r=.11, h=.20, pflanze=.26)
        topf(b, .50, .28, r=.13, h=.22, pflanze=.30)

    # ---------- Erdgeschoss ----------
    XU, HU, SU = .50, 1.83, .14
    LU = bogen('segment', -XU, XU, 0, HU, .12, n=7)
    GEWU = [(.16, 0), (.16, .03), (0, .03), (0, -.22)]

    def tuerblatt(b, loch, z=-.20, ring=True):
        xs, ys = [p[0] for p in loch], [p[1] for p in loch]
        b.scheibe(loch, z, 'tuer')
        for y in (.32, max(ys) - .50):
            b.viereck((min(xs) + .02, y, z + .006), (max(xs) - .25, y, z + .006), (max(xs) - .25, y + .06, z + .006), (min(xs) + .02, y + .06, z + .006), 'beschlag')
        if ring:
            b.quader(max(xs) - .16, 1.0, z, max(xs) - .11, 1.12, z + .03, 'eisen', ohne='h')

    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LU, sitz=SU, gewicht=2, boden=1)       # Brettertür im Steingewände mit flachem Bogen
    gew(b, GEWU, LU[1:] + LU[:1], zu=False)
    tuerblatt(b, LU)
    tuerstufe(b, XU, SU, .30, .20)

    XV, HV, SV = .48, 1.90, .12
    LV = bogen('gerade', -XV, XV, 0, HV)
    b = K.teil('eg_tuer_dach', 'eg', art='tuer', loch=LV, sitz=SV, gewicht=1.2, boden=1)  # Tür unter einem Ziegelvordach auf Holzkonsolen
    gew(b, [(.14, 0), (.14, .025), (0, .025), (0, -.22)], LV[1:] + LV[:1], zu=False)
    tuerblatt(b, LV)
    tuerstufe(b, XV, SV, .28, .18)
    ya, yb, zv, xd = HV + .42, HV + .17, .70, .66
    b.viereck((-xd, yb, zv), (xd, yb, zv), (xd, ya, 0), (-xd, ya, 0), 'ziegel')
    ziegelreihe(b, -.63, 6, (zv + .035, yb - .012), (0., ya), h=.066, hs=.052, saat=21)
    b.viereck((xd, yb - .035, zv), (-xd, yb - .035, zv), (-xd, ya - .035, 0), (xd, ya - .035, 0), 'holz')
    b.viereck((-xd, yb - .035, zv), (xd, yb - .035, zv), (xd, yb, zv), (-xd, yb, zv), 'ziegel')
    for s in (-1, 1):
        b.flaeche([(s * xd, yb - .035, zv), (s * xd, yb, zv), (s * xd, ya, 0), (s * xd, ya - .035, 0)][::-s], 'holz')
        x = s * (XV + .09)
        strebe(b, (x, HV + .11, 0), (x, HV + .15, zv - .06), .07, 'holz', n=4)
        strebe(b, (x, HV - .32, 0), (x, HV + .11, zv - .22), .06, 'holz', n=4)

    ST_ = .45      # Tür über einer Außentreppe: Podest und zwei Stufen an der Wand entlang, Eisengeländer
    b = K.teil('eg_treppe', 'eg', art='tuer', loch=LV, sitz=ST_, gewicht=1, boden=1, breit=1)
    gew(b, [(.14, 0), (.14, .025), (0, .025), (0, -.22)], LV[1:] + LV[:1], zu=False)
    tuerblatt(b, LV)
    b.quader(-.64, -ST_, 0, .64, -.05, .86, 'bruch', ohne='hour')
    b.quader(-.67, -.05, 0, .67, 0, .90, 'stein', ohne='h')
    b.viereck((-XV, 0, 0), (XV, 0, 0), (XV, 0, -.22), (-XV, 0, -.22), 'stein')
    for i in (1, 2):
        xa, yo = .64 + (i - 1) * .24, -ST_ / 3 * i
        b.viereck((xa, -ST_, .86), (xa + .24, -ST_, .86), (xa + .24, yo - .04, .86), (xa, yo - .04, .86), 'bruch')
        b.viereck((xa, yo, .86), (xa, yo, 0), (xa, yo + ST_ / 3 - (.05 if i == 1 else .04), 0), (xa, yo + ST_ / 3 - (.05 if i == 1 else .04), .86), 'tritt')
        if i == 2:
            b.viereck((xa + .24, -ST_, .86), (xa + .24, -ST_, 0), (xa + .24, yo - .04, 0), (xa + .24, yo - .04, .86), 'tritt')
        b.quader(xa, yo - .04, 0, xa + .26, yo, .90, 'tritt', ohne='hl')
    for x, y in ((-.62, 0), (.62, 0), (1.09, -ST_ * 2 / 3)):
        b.stab((x, y, .84), (x, y + .92, .84), .025, 'eisen')
    strebe(b, (-.62, .92, .84), (.62, .92, .84), .03, 'eisen', n=4)
    strebe(b, (.62, .92, .84), (1.09, .92 - ST_ * 2 / 3, .84), .03, 'eisen', n=4)
    strebe(b, (-.62, .92, .84), (-.62, .92, 0), .03, 'eisen', n=4)

    XF_, HF, SF = .36, .86, 1.30
    LF = bogen('gerade', -XF_, XF_, 0, HF)
    b = K.teil('eg_fenster', 'eg', art='fenster', loch=LF, sitz=SF, gewicht=4)           # kleines vergittertes Fenster
    gew(b, GEWK, LF)
    bank(b, 2 * XF_, aus=.06, ueber=.125)
    b.fenster(LF, .18, 'holz', 'glas', nx=2, ny=2)
    b.gitter(-XF_, 0, XF_, HF, -.05, 4, 3, 'eisen')

    RK, HK2, SK2 = .72, 1.28, .06
    LKe = bogen('rund', -RK, RK, 0, HK2, n=13)
    b = K.teil('eg_keller', 'eg', art='tor', loch=LKe, sitz=SK2, gewicht=1.3, boden=1)   # Rundbogentor zu Keller, Stall oder Bootslager
    gew(b, [(.20, 0), (.20, .035), (0, .035), (0, -.26)], LKe[1:] + LKe[:1], zu=False)
    b.scheibe(LKe, -.22, 'tuer')
    b.quader(-.012, 0, -.22, .012, HK2 + RK, -.205, 'tuer', ohne='hou')
    for s in (-1, 1):
        for y in (.35, 1.15):
            xa, xb = sorted((s * RK, s * (RK - .5)))
            b.viereck((xa, y, -.214), (xb, y, -.214), (xb, y + .06, -.214), (xa, y + .06, -.214), 'beschlag')
    tuerstufe(b, RK, SK2, .12, .20, .24)

    XL, HL2, SL2 = .95, 2.18, .04
    LLa = bogen('gerade', -XL, XL, 0, HL2)
    b = K.teil('eg_laden', 'eg', art='laden', loch=LLa, sitz=SL2, gewicht=.5, boden=1, breit=1)   # kleiner Laden oder Garage mit Rolltor
    gew(b, [(.14, 0), (.14, .03), (0, .03), (0, -.20)], LLa[1:] + LLa[:1], zu=False)
    b.viereck((-XL, 0, -.15), (XL, 0, -.15), (XL, HL2 - .28, -.15), (-XL, HL2 - .28, -.15), 'rolltor')
    tuerstufe(b, XL, SL2, .05, .14, .16)
    b.quader(-XL, HL2 - .28, -.18, XL, HL2, -.04, 'blech', ohne='hlro')
    b.quader(-XL + .0, 0, -.16, XL, .09, -.125, 'blech', ohne='hlru')

    # Dorfläden mit Auslage; die Schilder kommen je Sprache dazu
    for art, heb in (('gast', .42), ('flaschen', .2), ('brot', .2), ('eis', .1)):
        auslage(art, art, heb)
    for name, ware, extra in (('eg_gast', 'gast', dict(tuer='rechts', schirm=True)), ('eg_kost', 'flaschen', dict(tuer='links', stiege=True)), ('eg_brot', 'brot', dict(tuer='mitte', bruestung='tuer')), ('eg_eis', 'eis', dict(tuer='rechts', schirm=True))):
        geschaeft(name, ware, .92, 2.02, .27, gewicht=.35, rahm=.12, sitz=.04, tb=.82, breit=1, **extra)
    schilder(WORTE_DORF, .92, 2.02, .12, .27)

    # Amalfi: Bogentüren mit gekalktem Band, vor der Wand ein Brüstungsgitter oder ein Balkon
    XB, HB2 = .50, 1.60
    LBo = bogen('rund', -XB, XB, 0, HB2, n=11)
    for name, meta in (('og_bogen', dict(gewicht=2.4, familie='bogen')), ('og_balkon_b', dict(gewicht=1.4, balkon=1))):
        b = K.teil(name, 'og', loch=LBo, sitz=.08, ohneAnbau=1, **meta)
        b.zug([(.13, 0), (.13, .02), (0, .02)], LBo[1:] + LBo[:1], 'weiss', zu=False)
        b.laibung(LBo, .17, 'weiss', unten=False)
        b.fenster(LBo, .17, 'rahmen', 'glas', nx=2, ny=4)
        if 'balkon' in meta:
            b.profil([(0, -.10), (.58, -.10), (.60, -.08), (.60, -.015), (.585, 0), (-.17, 0)], -.92, .92, 'weiss', enden=True)
            for x in (-.62, .62):
                konsole(b, x, -.10, .44, .30, mat='weiss')
            gelaender(b, -.88, .88, .555, 0, .98, 11, 3)
            topf(b, -.68, .40, r=.12, h=.22, pflanze=.30)
        else:
            b.profil([(0, -.06), (.06, -.06), (.07, -.045), (.07, 0), (-.17, 0)], -XB - .10, XB + .10, 'weiss', enden=True)
            gitterchen(b, 2 * XB, h=.92)

    # ---------- Bänder ----------
    UE, NEI = .30, 17      # Überstand und Neigung aller Dorfdächer: darauf sind die Traufziegel gesetzt
    b = K.teil('sims', 'sims', breite=1.26, traufe=1)     # Génoise: drei Reihen vermörtelter Hohlziegel, jede weiter vorn als die darunter
    h, yo, zs = .075, .07, (0, .07, .14, .21)
    for r in range(3):
        yb = -yo - (3 - r) * h
        b.profil([(zs[r], yb), (zs[r + 1], yb)], 0, 1.26, 'genoise_u')
        b.profil([(zs[r + 1], yb), (zs[r + 1], yb + h)], 0, 1.26, 'genoise')
    b.profil([(.21, -yo), (.275, -yo), (.275, -yo + .03), (0, .0)], 0, 1.26, 'ziegel')
    traufziegel(b, 6, UE, NEI, 3)

    b = K.teil('sims_kehle', 'sims', breite=1.26, traufe=1)   # schlichtes gemaltes Putzgesims mit Hohlkehle (Ligurien)
    b.profil([(0, -.40), (.03, -.40), (.05, -.36), (.05, -.30), (.13, -.18), (.20, -.15), (.20, -.10), (0, -.07)], 0, 1.26, 'gemalt')
    traufziegel(b, 6, UE, NEI, 4)

    b = K.teil('sims_sparren', 'sims', breite=1.26, traufe=1)   # Sparrenköpfe unter einem Brett, darüber die Ziegel (Toskana, Umbrien, Dalmatien, Mallorca)
    b.viereck((0, -.012, 0), (1.26, -.012, 0), (1.26, -.012, .285), (0, -.012, .285), 'holz')
    b.viereck((0, -.012, .285), (1.26, -.012, .285), (1.26, .012, .285), (0, .012, .285), 'holz')
    for i in range(3):
        x = .21 + i * .42
        b.flaeche([(x + .045, -.13, 0), (x + .045, -.115, .24), (x + .045, -.07, .265), (x + .045, -.012, .265), (x + .045, -.012, 0)], 'holz')
        b.flaeche([(x - .045, -.13, 0), (x - .045, -.115, .24), (x - .045, -.07, .265), (x - .045, -.012, .265), (x - .045, -.012, 0)][::-1], 'holz')
        for (za, ya), (zb, yb) in (((0, -.13), (.24, -.115)), ((.24, -.115), (.265, -.07)), ((.265, -.07), (.265, -.012))):
            b.viereck((x - .045, ya, za), (x + .045, ya, za), (x + .045, yb, zb), (x - .045, yb, zb), 'holz')
    traufziegel(b, 6, UE, NEI, 5)
    UEG = .58
    b = K.teil('sims_gronda', 'sims', breite=1.26, traufe=1)   # Toskana: weit vorstehende Traufe auf geschnitzten Sparren, dazwischen helle Tonplatten
    tn = math.tan(math.radians(NEI))
    yd = lambda z, d=0.: -.004 - z * tn - d
    b.viereck((0, yd(0), 0), (1.26, yd(0), 0), (1.26, yd(UEG - .02), UEG - .02), (0, yd(UEG - .02), UEG - .02), 'tonplatte')
    for i in range(2):
        x = .315 + i * .63
        pr = [(0, .145), (UEG - .16, .145), (UEG - .13, .10), (UEG - .07, .085), (UEG - .045, .05), (UEG - .04, .0)]     # (z, Tiefe unter den Platten)
        for s2 in (-1, 1):
            p2 = [(x + s2 * .05, yd(z, d), z) for z, d in pr] + [(x + s2 * .05, yd(0), 0)]
            b.flaeche(p2 if s2 > 0 else p2[::-1], 'holz')
        for (z0, d0), (z1, d1) in zip(pr, pr[1:]):
            b.viereck((x - .05, yd(z0, d0), z0), (x + .05, yd(z0, d0), z0), (x + .05, yd(z1, d1), z1), (x - .05, yd(z1, d1), z1), 'holz')
    traufziegel(b, 6, UEG, NEI, 6)
    b = K.teil('sims_putz', 'sims', breite=1.26, traufe=1)       # gekalktes Traufgesims in der Farbe der Wand (weiße Dörfer)
    b.profil([(0, -.20), (.035, -.20), (.045, -.165), (.045, -.14), (.12, -.08), (.16, -.07), (.16, -.02), (0, -.005)], 0, 1.26, 'kalkputz')
    traufziegel(b, 6, UE, NEI, 7)
    b = K.teil('sims_weiss', 'sims', breite=2.0)                 # Amalfi: weiß gekalktes Gesims unter der Brüstung der Dachterrasse
    b.profil([(0, -.20), (.05, -.20), (.06, -.14), (.13, -.10), (.13, -.02), (.11, .0), (0, .0)], 0, 2.0, 'weiss')
    b = K.teil('band_weiss', 'band', breite=2.0)
    b.profil([(0, -.09), (.05, -.09), (.05, .05), (0, .06)], 0, 2.0, 'weiss')
    b = K.teil('sims_platte', 'sims', breite=1.26, traufe=1)     # Dalmatien: vorstehende Steinplatten auf einer Kehle
    b.profil([(0, -.20), (.03, -.20), (.11, -.125), (.11, -.12), (.23, -.12), (.23, -.055), (0, -.03)], 0, 1.26, 'stein')
    traufziegel(b, 6, UE, NEI, 8)

    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
    b.profil([(.04, 0), (.04, .40), (.025, .45), (0, .45)], 0, 2.0, 'steinfuss')

    for name, mat, wand2 in (('sockel_ocker', 'ocker', 'kalk_ocker'), ('sockel_rot', 'almagra', 'kalk_rot'), ('sockel_blau', 'sockelblau', 'kalk_blau')):      # gestrichener Sockel (zócalo) der weißen Dörfer
        b = K.teil(name, 'sockel', breite=2.0, boden=1, waende=[wand2])
        b.profil([(.012, 0), (.012, .78), (0, .782)], 0, 2.0, mat)

    b = K.teil('band_gemalt', 'band', breite=2.0)  # aufgemaltes Gurtband
    b.viereck((0, -.10, .008), (2.0, -.10, .008), (2.0, .08, .008), (0, .08, .008), 'gemalt')

    HEc = 2.9
    b = K.teil('ecke', 'ecke')                     # Eckquader aus behauenem Stein, abwechselnd stärker vortretend; sie greifen um ihre Stärke über die Hausecke, sonst klafft dort ein Schlitz
    hoehen = [.40, .33, .42, .30, .38, .36, .33, .38]
    for i in range(8):
        ya, vor = sum(hoehen[:i]) / sum(hoehen) * HEc, (.026 if i % 2 else .018)
        yb = ya + hoehen[i] / sum(hoehen) * HEc
        b.quader(-ECKB - vor + .002, ya, 0, ECKB + vor - .002, yb, vor, 'eckstein', ohne='h' + ('' if i % 2 else 'ou'))
    b = K.teil('ecke_gemalt', 'ecke')              # aufgemalte Eckquader
    for i in range(8):
        ya, yb = i * HEc / 8 + .012, (i + 1) * HEc / 8 - .012
        b.viereck((-ECKB, ya, .011), (ECKB, ya, .011), (ECKB, yb, .011), (-ECKB, yb, .011), 'gemalt')
        b.viereck((-ECKB, ya - .022, .010), (ECKB, ya - .022, .010), (ECKB, ya, .010), (-ECKB, ya, .010), 'schatten')

    # ---------- Dach ----------
    firstziegel()
    b = K.teil('dach_kuppel', 'dach', art='kuppel', gewicht=2.6, nur='flach', kernton='#ddd6c6', kern=[[-1.4, 0], [1.4, 0], [1.25, .34], [.82, .60], [0, .72], [-.82, .60], [-1.25, .34]])      # flache Putzkuppel auf dem Dach (Amalfi, Capri, Procida)
    b.dreh([(1.55, -.30), (1.55, .05), (1.44, .07), (1.34, .28), (1.08, .48), (.72, .62), (.30, .705), (.30, .735), (.26, .75)], 0, 0, 18, 'dachputz')
    b.flaeche([(.26 * math.sin(2 * math.pi * i / 18), .75, .26 * math.cos(2 * math.pi * i / 18)) for i in range(18)], 'dachputz')
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, kernton='#a59a88')
    kamin(b)
    b = K.teil('dach_antenne', 'dach', art='antenne', gewicht=1.5)
    antenne(b)

    # ---------- Anbauten ----------
    b = K.teil('anbau_toepfe', 'anbau', hoehe=0, anteil=.16, platz='rand')   # Oleander und Geranie im Tontopf, am Ende der Hauswand: zwischen zwei Feldern stünden sie vor breiten Toren
    topf(b, -.02, .26, r=.19, h=.36, pflanze=.58, n=9)
    topf(b, .15, .56, r=.13, h=.24, pflanze=.30, n=8)
    b = K.teil('anbau_wandtopf', 'anbau', hoehe=1.62, anteil=.22, platz='grenze', hof=1)      # drei blaue Blumentöpfe in Eisenringen an der weißen Wand (Córdoba, Frigiliana, Mijas)
    for i, (x, y) in enumerate(((-.30, .10), (.02, .46), (.31, -.06))):
        strebe(b, (x, y + .075, 0), (x, y + .075, .05), .016, 'eisen')
        topf(b, x, .115, y=y, r=.078, h=.13, pflanze=.20, mat='blautopf')
    b = K.teil('anbau_bank', 'anbau', hoehe=0, anteil=.06)         # Steinbank an der Hauswand
    b.quader(-.46, .40, .02, .46, .47, .40, 'stein', ohne='h')
    for x in (-.31, .31):
        b.quader(x - .09, 0, .05, x + .09, .40, .38, 'bruch', ohne='ou')
    b = K.teil('anbau_pergola', 'anbau', hoehe=2.55, anteil=.05, platz='mitte', an=['eg_tuer', 'eg_fenster'])   # Pergola: Holzgerüst vor der Wand, darüber Schilfmatten gegen die Sonne
    PA, PB = 1.5, 2.2
    for s2 in (-1, 1):
        x = s2 * PB / 2
        b.stab((x, -2.55, PA), (x, 0, PA), .10, 'holz')
        b.quader(x - .045, 0, 0, x + .045, .11, PA + .16, 'holz', ohne='h')
    for i in range(5):
        z = .22 + i * (PA - .22) / 4
        b.quader(-PB / 2 - .2, .11, z - .03, PB / 2 + .2, .17, z + .03, 'holz')
    b.quader(-PB / 2 - .12, .17, .16, PB / 2 + .12, .192, PA + .12, 'schilf')          # zwei Schilfmatten, die zweite liegt versetzt darüber
    b.quader(-PB / 2 - .04, .192, .34, PB * .16, .212, PA + .21, 'schilf')
    b = K.teil('anbau_lampe', 'anbau', hoehe=2.75, anteil=.06)     # Wandarm mit Blechschirm
    strebe(b, (0, 0, 0), (0, .14, .42), .02, 'eisen')
    strebe(b, (0, -.2, 0), (0, .08, .26), .014, 'eisen')
    b.dreh([(0, -.02), (.16, -.02), (.175, -.01), (.05, .10), (0, .13)], 0, .44, 8, 'blech', y0=.0)
    b = K.teil('anbau_waesche', 'anbau', hoehe=-.16, anteil=.06, geschosse='og', platz='fenster')
    waesche(b, breite=1.5)

    # ---------- Kachelbare Flächen ----------
    altputz_kachel()
    putz_kachel('glatt')                                    # glatterer Putz für die bemalten Häuser der Küste
    stein_kachel()                                          # ganze Wand, und was sich zeigt, wo der Putz fehlt
    terrassen_kachel()
    dach_kachel('dach')
    kalkstein_kachel()
    feldstein_kachel()

    HONIG, GRAU = ['#eedcb8', '#e4cda6', '#f2e4c8', '#dfcaa8', '#ead9bc'], ['#dadcd6', '#ced0ca', '#e3e3dc', '#cdc2ac', '#d6cdba', '#c9cac6']
    WETTER_STEIN = {'kachel': 'stein', 'abplatzen': 0, 'feucht': .3, 'algen': .25, 'flecken': .22, 'laufspuren': .3, 'bis': 4}
    PUTZ = {'kachel': 'wand', 'mauer': 'stein', 'abplatzen': .16, 'feucht': .42, 'algen': .18, 'flecken': .38, 'laufspuren': .45}
    LAEDEN = ['#9fb0c2', '#8aa088', '#8fa5b8', '#6a4c38', '#4a6a50', '#7d3a2e', '#a8b0a8', '#5b4636', '#3f5e4c', '#7f9aa0']
    SATTEL = {'form': 'sattel', 'formen': [['sattel', 4], ['walm', 1]], 'neigung': NEI, 'ueberstand': UE, 'dicke': DICKE, 'rand': '#8a6248', 'rinne': 0, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': DACHTON, 'flechten': .28, 'flecken': .42, 'kamine': .9}
    K.regeln = {
        'feld': [2.3, 3.1], 'geschoss': G, 'erdgeschoss': E, 'rand': .5,
        'wand': dict(PUTZ, name='putz'),
        'waende': [dict(WETTER_STEIN, name='stein', gewicht=.35, farben=HONIG + GRAU)],
        'farben': {'wand': ['#e6d3ac', '#dcb880', '#ebe0c8', '#d2a878', '#dcae94', '#f0e7d2', '#dfc592', '#e3ccae', '#cda77c', '#e8dcc4'], 'akzent': ['#6a4c38', '#4a6a50', '#7d3a2e', '#5b4636', '#3f5e4c', '#54705c', '#7a5a40', '#6f8a7c']},
        'dach': SATTEL,
        'haus': {'breite': [5, 9.5], 'traufsprung': 1.4},
        'balkon': .15, 'balkonGeschosse': [1], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .25,
        'tueren': {'abstand': 8, 'mitte': .35, 'wand': 2.6},
    }
    K.fertig(None)
    K.basis = open(os.path.join(K.aus, K.name + '.json'), encoding='utf-8').read()
    BRETT, LAM, LADEN = ['og_k_a', 'og_k_zu', 'og_k_halb', 'og_k_blume'], ['og_l_a', 'og_l_zu', 'og_l_halb'], ['eg_laden', 'eg_gast', 'eg_kost', 'eg_brot', 'eg_eis']
    gemeinsam = ['eg_tuer', 'eg_fenster', 'eg_keller', 'dach_kamin', 'dach_first', 'anbau_toepfe', 'anbau_lampe']
    unten = lambda n, g, *fam: (n, {'rolle': 'eg', 'art': 'fenster', 'sitz': 1.06, 'gewicht': g, 'familien': list(fam)})
    UNTEN = [unten('og_k_a', .9, 'bretter'), unten('og_k_zu', 1.1, 'bretter'), unten('og_l_a', .7, 'persiennes', 'bogen'), unten('og_l_zu', 1.3, 'persiennes', 'bogen'), unten('og_reja', 3.5, 'reja'), unten('og_g_zu', 1., 'gemalt'), unten('og_g_kipp', .8, 'gemalt')]
    haus = gemeinsam + BRETT + LAM + LADEN + ['eg_tuer_dach', 'eg_treppe', 'ecke', 'og_balkon_d', 'dach_antenne', 'anbau_bank', 'anbau_pergola', 'anbau_waesche']
    lg = lambda s: sprache(WORTE_DORF, s)
    G_ = lambda **x: {n: {'gewicht': g} for n, g in x.items()}
    WENIG = G_(eg_gast=.22, eg_kost=.2, eg_brot=.18, eg_eis=.10, eg_laden=.35)      # kleine Orte: wenige Läden
    WIE_DORF = {'ecke': {'waende': ['stein']}, 'sims': {'familien': ['persiennes']}, 'sims_sparren': {'familien': ['bretter']}, 'sockel': {'waende': ['putz']}}
    spielart('mittelmeer_dorf', K.regeln, haus + ['sockel', 'sims', 'sims_sparren'], dazu=UNTEN, mehr=WIE_DORF, worte=lg('it'))
    spielart('mittelmeer_dorf_es', dict(K.regeln, balkon=.25, farben={'wand': ['#ecdcb8', '#e3c794', '#f1e8d4', '#dcb487', '#ead2ac', '#d9a878', '#efe2c8', '#e0cba6'], 'akzent': ['#5a3a24', '#6a4630', '#3f5e4c', '#4a3020', '#7a5a3c', '#54705c']}), haus + ['sockel', 'sims', 'sims_sparren', 'og_reja'], dazu=UNTEN, mehr=dict(WIE_DORF, og_reja={'gewicht': 3.5}, sims={}), worte=lg('es'))
    spielart('mittelmeer_dorf_gr', dict(K.regeln, balkon=.35, wand=dict(PUTZ, name='putz', abplatzen=.08, flecken=.25), farben={'wand': ['#f3efe4', '#efe6d0', '#e9d3a8', '#f5f2ea', '#e4c49c', '#ece2cc', '#e0b492'], 'akzent': ['#2f5f8a', '#3a6f9a', '#3f6b58', '#6a4a30', '#4f7a8a', '#54705c']}, dach=dict(SATTEL, formen=[['walm', 2], ['sattel', 1.5]])), haus + ['sockel', 'sims_sparren', 'sims_platte'], dazu=UNTEN, mehr=dict(WIE_DORF, sims_platte={'waende': ['stein']}, sims_sparren={}), worte=lg('el'))
    spielart('mittelmeer_dorf_tr', dict(K.regeln, balkon=.30, wand=dict(PUTZ, name='putz', abplatzen=.10, flecken=.30), farben={'wand': ['#f1ede2', '#efe6d2', '#e9d6ae', '#e4c8a8', '#d8d2c0', '#f4f1e8', '#dfc0a4'], 'akzent': ['#6a4c38', '#5b4636', '#3a6f9a', '#54705c', '#7a5a40', '#8a8478']}, dach=dict(SATTEL, formen=[['walm', 2.5], ['sattel', 1]])), haus + ['sockel', 'sims_sparren'], dazu=UNTEN, mehr=dict(WIE_DORF, sims_sparren={}), worte=lg('tr'))
    # Toskana, Umbrien: brauner Bruchstein neben Ocker und Siena, weite Sparrentraufe, braune und dunkelgrüne Läden
    TOSKST = ['#dcc8a6', '#cfbb9a', '#e4d2b0', '#c8b596', '#dcc6a2']
    FELD, TPUTZ = dict(WETTER_STEIN, kachel='feldstein'), dict(PUTZ, mauer='feldstein')
    spielart('mittelmeer_toskana', dict(K.regeln, wand=dict(FELD, name='stein', gewicht=1.05, farben=TOSKST), balkon=.05, symmetrie=.2,
                                        waende=[dict(TPUTZ, name='putz', gewicht=1., farben=['#dcae6c', '#d09a5a', '#e2c088', '#cf8f62', '#e6d0a4', '#d9a070', '#c98a52']), dict(TPUTZ, name='putz_stein', gewicht=.35, eg='stein', farben=['#dcae6c', '#e2c088', '#d9a070'])],
                                        farben={'wand': TOSKST, 'akzent': ['#5a3c26', '#6b4a30', '#3d5240', '#2f4a38', '#4a3524', '#46604c', '#74543a']}, dach=dict(SATTEL, ueberstand=UEG, farben=['#fff4e8', '#f6e8da', '#ffffff', '#ecdccc', '#e4d4c4'], flechten=.38)),
             haus + ['sockel', 'sims_gronda'], dazu=UNTEN, mehr=dict(WENIG, ecke={'waende': ['stein']}, sockel={'waende': ['putz']}, og_l_a={'gewicht': 3.2}, og_l_zu={'gewicht': 2.}, og_l_halb={'gewicht': 1.2}, eg_keller={'gewicht': 1.7}), worte=lg('it'))
    # Provence, Luberon: honigfarbener Kalkstein und Ockerputz, Génoise, blasse Läden
    PRST = ['#eedcb8', '#e4cda6', '#f2e4c8', '#e2cda4', '#ead9bc']
    spielart('mittelmeer_provence', dict(K.regeln, wand=dict(WETTER_STEIN, name='stein', gewicht=1., farben=PRST), balkon=.06, symmetrie=.2,
                                         waende=[dict(PUTZ, name='putz', gewicht=1., farben=['#e8cc9c', '#dfb584', '#e9c0a0', '#f0dfbc', '#d8a482', '#ecd3aa', '#e2c29c'])],
                                         farben={'wand': PRST, 'akzent': ['#9fb0c2', '#8fa5b8', '#8aa088', '#a8b0a8', '#7f9aa0', '#a5a3c0', '#93a894', '#b4b8a8']}),
             haus + ['sims'], dazu=UNTEN, mehr=dict(WENIG, ecke={'waende': ['stein']}, eg_brot={'gewicht': .24}), worte=lg('fr'))
    # Dalmatien, Istrien, Inseln: fast weißer behauener Kalkstein, dunkelgrüne Läden, Steinplattentraufe, kräftigere Ziegel
    QUADER = {'kachel': 'kalkstein', 'abplatzen': 0, 'feucht': .28, 'algen': .14, 'flecken': .15, 'laufspuren': .3}
    DAST = ['#f0ebe0', '#e0d7c4', '#f6f2e9', '#d8d0be', '#ecdfc6']
    spielart('mittelmeer_dalmatien', dict(K.regeln, wand=dict(QUADER, name='quader', gewicht=1.5, farben=DAST), balkon=.06, symmetrie=.2,
                                          waende=[dict(WETTER_STEIN, name='stein', gewicht=.7, farben=['#e9e6dc', '#dedbd0', '#efece4']), dict(PUTZ, name='putz', gewicht=.35, abplatzen=.10, farben=['#f0e6cc', '#ead6b0', '#f3eee0'])],
                                          farben={'wand': DAST, 'akzent': ['#2f5a3c', '#36684a', '#2a4d35', '#3d6b4e', '#2f5a3c', '#5a4030', '#4a7058']}, dach=dict(SATTEL, farben=['#ffffff', '#fff0e2', '#ffe9d8', '#f6e2d2', '#ffffff'], flechten=.14, flecken=.32)),
             haus + ['sims_platte'], dazu=UNTEN, mehr=dict(WENIG, ecke={'waende': ['stein']}, eg_tuer_dach={'gewicht': .4}, eg_treppe={'gewicht': 1.6}, eg_gast={'gewicht': .3}), worte=lg('hr'))
    # Mallorca, Menorca: honiggelber Marès und Bruchstein, grüne Lamellenläden
    spielart('mittelmeer_mallorca', dict(K.regeln, wand=dict(WETTER_STEIN, name='stein', gewicht=1.3, farben=['#ecdab8', '#dcc298', '#f4e9d2', '#d9c7a8', '#e8cf9c']), balkon=.12, symmetrie=.25,
                                         waende=[dict(PUTZ, name='putz', gewicht=.7, farben=['#ecd9b4', '#e6c998', '#f1e7d2', '#e0b888'])],
                                         farben={'wand': HONIG, 'akzent': ['#2f5f42', '#3a6a4a', '#35604a', '#46705a', '#2a5038', '#5a3c26']}),
             haus + ['sims_sparren', 'sims_platte'], dazu=UNTEN, mehr=dict(WENIG, ecke={'waende': ['stein']}, sims_sparren={'waende': ['stein']}, sims_platte={'waende': ['putz']}, og_l_a={'gewicht': 7}, og_l_zu={'gewicht': 5}, og_l_halb={'gewicht': 3}, og_k_a={'gewicht': 1.}, og_k_zu={'gewicht': .6}, og_k_halb={'gewicht': .6}, og_k_blume={'gewicht': .4}, anbau_waesche={'anteil': .03}), worte=lg('es'))
    # Steindörfer ohne Angabe des Landes: nur Rolltore, keine Schilder
    spielart('mittelmeer_stein', dict(K.regeln, wand=dict(WETTER_STEIN, name='honig', gewicht=1, farben=HONIG), balkon=.08, symmetrie=.15,
                                      waende=[dict(WETTER_STEIN, name='grau', gewicht=1.1, farben=GRAU), dict(PUTZ, name='putz', gewicht=.35, farben=['#e6d3ac', '#ebe0c8', '#dcb880', '#e3ccae'])],
                                      farben={'wand': HONIG, 'akzent': LAEDEN}),
             [n for n in haus if n not in LADEN[1:]] + ['sims', 'sims_sparren'], dazu=UNTEN, mehr={'ecke': {'waende': ['honig']}, 'sims': {'waende': ['honig', 'putz']}, 'sims_sparren': {'waende': ['grau']}, 'eg_laden': {'gewicht': .35}, 'og_l_a': {'gewicht': 1.6}, 'og_l_zu': {'gewicht': 1.2}, 'og_l_halb': {'gewicht': .7}, 'anbau_waesche': {'anteil': .03}})
    # Ligurien: die Hälfte der Häuser trägt gemalte Rahmen, Gurte und Eckquader, die andere ist schlicht
    spielart('mittelmeer_ligurien', dict(K.regeln, feld=[2.2, 2.9], geschoss=3.05, erdgeschoss=3.3, rand=.45, waende=[],
                                         wand={'kachel': 'glatt', 'mauer': 'stein', 'abplatzen': .10, 'feucht': .42, 'algen': .10, 'flecken': .32, 'laufspuren': .42},
                                         farben={'wand': ['#d08468', '#e3b566', '#dfa077', '#e0a59c', '#d8cfa8', '#ecd698', '#c27c68', '#e4c6a2', '#d79c80', '#efe0b8', '#d99478', '#e6bf98', '#e8d6be'], 'akzent': ['#2e5a3c', '#35604a', '#2a4d3a', '#3d6a50', '#4a6a58']},
                                         dach=dict(SATTEL, kamine=1.1),
                                         haus={'breite': [4.5, 7.5], 'traufsprung': 2.}, balkon=.3, balkonGeschosse=[1, 2, 3], band=.8, baender='alle', symmetrie=.4, tueren={'abstand': 7, 'mitte': .4, 'wand': 2.6}),
              gemeinsam + LAM + LADEN + ['og_g_a', 'og_g_kipp', 'og_g_zu', 'og_g_finta', 'og_balkon_g', 'og_balkon_d', 'sims_kehle', 'sockel', 'band_gemalt', 'ecke_gemalt', 'dach_antenne', 'anbau_waesche'], dazu=UNTEN, worte=lg('it'),
              mehr={'anbau_waesche': {'anteil': .10}, **{n: {'gewicht': .5} for n in ('eg_gast', 'eg_kost', 'eg_brot', 'eg_eis')}, 'eg_laden': {'gewicht': .4}, 'eg_keller': {'gewicht': 2.2}, 'anbau_toepfe': {'anteil': .10}, 'ecke_gemalt': {'familien': ['gemalt']}, 'band_gemalt': {'familien': ['gemalt']}})
    # Amalfiküste, Capri, Procida: Würfel in Weiß und Pastell am Hang, Bogentüren mit weißem Band, Dachterrassen und flache Kuppeln
    TERRASSE = {'form': 'flach', 'neigung': 3, 'ueberstand': 0, 'kachel': 'terrasse', 'farbe': '#f4f0e4', 'farben': ['#f6f2e8', '#efe9dc', '#f8f5ee', '#e6ddcc'], 'kamine': .7, 'attika': .38}
    spielart('mittelmeer_amalfi', dict(K.regeln, feld=[2.3, 3.1], geschoss=3.0, erdgeschoss=3.1, waende=[], wand={'name': 'putz', 'kachel': 'glatt', 'mauer': 'stein', 'abplatzen': .06, 'feucht': .32, 'algen': .10, 'flecken': .22, 'laufspuren': .32},
                                       farben={'wand': ['#f7f3ea', '#f4e2b4', '#f2d58a', '#f8f5ee', '#f6e9cc', '#f0c98c', '#f7f1e2', '#e08a62', '#f4d9c2', '#f3dfa6', '#efcfc6', '#f5e8c8'], 'akzent': ['#3f6b58', '#5a3a26', '#3a6f9a', '#7a5a40', '#f0ece0', '#4f7a8a', '#54705c']},
                                       dach=dict(TERRASSE, kamine=1.5), haus={'breite': [5, 9], 'traufsprung': 2.2}, balkon=.6, balkonGeschosse=[1, 2, 3], band=.45, baender='alle', symmetrie=.3),
             gemeinsam[:3] + ['dach_kamin', 'anbau_toepfe', 'anbau_lampe'] + LAM + LADEN + ['og_bogen', 'og_balkon_b', 'og_balkon_d', 'sims_weiss', 'band_weiss', 'dach_kuppel', 'dach_antenne', 'eg_treppe', 'anbau_pergola', 'anbau_waesche', 'anbau_wandtopf'], dazu=UNTEN, worte=lg('it'),
             mehr=dict(G_(eg_gast=.4, eg_kost=.35, eg_brot=.25, eg_eis=.35, eg_laden=.2, eg_keller=1.6, og_l_a=2.6, og_l_zu=1.4, og_l_halb=1.1, og_bogen=6., dach_kamin=1.2, dach_antenne=.8), anbau_pergola={'anteil': .10}, anbau_toepfe={'anteil': .22}, anbau_wandtopf={'anteil': .08}))
    KALK = {'name': 'kalk', 'kachel': 'wand', 'mauer': 'stein', 'abplatzen': .03, 'feucht': .20, 'algen': .08, 'flecken': .12, 'laufspuren': .16}
    WEISS = ['#f6f4ee', '#f2efe7', '#f8f6f1', '#efeade', '#f4f1e8']
    for name, wort in (('mittelmeer_weiss', 'es'), ('mittelmeer_weiss_it', 'it')):
        spielart(name, dict(K.regeln, wand=KALK, waende=[], geschoss=2.9, erdgeschoss=3.0, balkon=.12, symmetrie=.15,
                            farben={'wand': WEISS, 'akzent': ['#2f5f9a', '#3a6fae', '#2a4f86', '#5a8fb8', '#3f6b58', '#4f7a8a', '#54705c', '#6a4a30', '#8a8f8c']}, dach=TERRASSE, haus={'breite': [5, 9], 'traufsprung': 1.8}),
                 gemeinsam[:3] + ['dach_kamin', 'anbau_toepfe', 'anbau_lampe'] + BRETT + LAM + LADEN + ['eg_treppe', 'og_balkon_d', 'dach_antenne', 'anbau_bank', 'anbau_pergola', 'anbau_waesche', 'anbau_wandtopf'], dazu=UNTEN, worte=lg(wort),
                 mehr=dict(WENIG, anbau_toepfe={'anteil': .2}, anbau_pergola={'anteil': .09}, anbau_wandtopf={'anteil': .08}, eg_tuer={'gewicht': 2.6}, eg_keller={'gewicht': .5}))
    # Weiße Dörfer: Andalusien und, mit portugiesischen Wörtern und mehr Blau und Ocker, Alentejo und Algarve
    for name, wort, sock, akz in (('mittelmeer_pueblo', 'es', (.9, .45, .35, .15), ['#5a3a24', '#6a4630', '#3f5e4c', '#4a3020', '#3a5a78', '#7a5a3c', '#2f4f40']), ('mittelmeer_pueblo_pt', 'pt', (.7, .7, .1, .7), ['#2f5f9a', '#3f5e4c', '#6a2a22', '#3a6fae', '#5a3a24', '#7a5a3c'])):
        spielart(name, dict(K.regeln, wand=dict(KALK, gewicht=sock[0]), waende=[dict(KALK, name=n, gewicht=g) for n, g in (('kalk_ocker', sock[1]), ('kalk_rot', sock[2]), ('kalk_blau', sock[3]))], balkon=.3, balkonGeschosse=[1, 2], farben={'wand': WEISS, 'akzent': akz}, dach=dict(SATTEL, farben=['#fff6ea', '#f6e8d6', '#ffffff', '#eedfce', '#fbeee0'], flechten=.34)),
                 gemeinsam + LAM + LADEN + ['og_reja', 'sims_putz', 'sockel_ocker', 'sockel_rot', 'sockel_blau', 'og_balkon_d', 'dach_antenne', 'anbau_bank', 'anbau_waesche', 'anbau_wandtopf', 'eg_tuer_dach'], dazu=UNTEN, worte=lg(wort),
                 mehr=dict(G_(eg_gast=.3, eg_kost=.25, eg_brot=.25, eg_eis=.12, eg_laden=.3, og_reja=9, eg_keller=.4, eg_fenster=3., eg_tuer_dach=.7), anbau_toepfe={'anteil': .18}, anbau_waesche={'anteil': .03}))
    if vorschau:
        R = lambda *n: list(n)
        K.vorschau(vorschau, reihen=[R('eg_gast', 'eg_kost', 'eg_eis', 'eg_brot', 'eg_fenster', 'eg_keller'), R('eg_fenster', 'eg_tuer', 'eg_keller', 'eg_tuer_dach', 'eg_laden', 'eg_treppe'), R('og_bogen', 'og_balkon_b', 'og_l_a', 'og_reja', 'og_bogen', 'og_balkon_d'), R('og_k_a', 'og_k_halb', 'og_balkon_d', 'og_reja', 'og_l_a', 'og_l_halb'), R('og_g_a', 'og_g_kipp', 'og_g_finta', 'og_g_zu', 'og_l_zu', 'og_k_zu')],
                   feld=2.6, wand=(.70, .52, .30), akzent=(.22, .27, .38))


if NUR == 'kacheln':      # nur die selbst gemachten Wand- und Dachbilder neu schreiben: Sekunden statt Minuten
    K = Bausatz('mittelmeer', a[0], a[1])
    dach_kachel('dach')
    kalkstein_kachel()
    feldstein_kachel()
    fugen_kachel('fugen', 'Travertine009', 2.76)
    terrassen_kachel()
    altputz_kachel()
    stein_kachel()
    azulejo_blau('azulejo', 'mittelmeer_azulejo')
    azulejo_muster('muster', 'mittelmeer_muster')
if NUR in ('', 'stadt'):
    stadt(a[1], a[2] if len(a) > 2 else None)
if NUR in ('', 'dorf'):
    dorf(a[1], a[2].replace('.png', '-dorf.png') if len(a) > 2 else None)
