# Bausatz Machiya: altes Kyoto, Nara, Kanazawa. Niedrige dunkle Holzfronten mit Gittern (Koshi), Vordach aus Kawara über dem Erdgeschoss,
# darüber Lehmputz mit Mushiko-Fenstern, Noren, Bambusschürzen, tiefe Traufe mit sichtbaren Sparren. Dazu zwei Nebensätze aus demselben Atlas:
# machiya_kura (weißes Lagerhaus mit Namako-Sockel) und machiya_mauer (Tempelmauer mit Ziegelkrone für lange schmale Grundrisse).
# Aufruf: blender -b --factory-startup -P machiya.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
import math, os, sys, json, shutil
import bpy, bmesh
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe
from rampe import Bausatz, Bau, argumente, bogen, schreibe, pixel, nach_srgb, halb, schreibe_glb

R = math.radians


# Lauter gleiche Gitterstäbe teilen sich einen Platz im Atlas: dafür müssen deckungsgleiche Abwicklungen beim Packen beisammen bleiben.
# rampe.py packt ohne diese Angabe, also wird hier nur der eine Aufruf ergänzt (alles andere geht unverändert durch).
class _Durch:
    def __init__(s, echt): s._e = echt
    def __getattr__(s, n): return getattr(s._e, n)
class _UV(_Durch):
    def pack_islands(s, **kw):
        try: return s._e.pack_islands(merge_overlap=True, **kw)
        except TypeError: return s._e.pack_islands(**kw)
class _Obj(_Durch):
    def bake(s, **kw): return _backe_vereint(s._e.bake, kw)
class _Ops(_Durch):
    def __getattr__(s, n): return _UV(s._e.uv) if n == 'uv' else _Obj(s._e.object) if n == 'object' else getattr(s._e, n)
class _Bpy(_Durch):
    def __getattr__(s, n): return _Ops(s._e.ops) if n == 'ops' else getattr(s._e, n)
rampe.bpy = _Bpy(bpy)


# Blender backt jedes gewählte Teil einzeln und baut dafür jedes Mal die ganze Szene neu auf: bei 33 Teilen und 11 Durchgängen dauert das auf einem
# geteilten Rechner Stunden. Darum backt dieser Bausatz Abzüge aller Teile als EIN Netz. Das Ergebnis ist dasselbe (gleiche Flächen am gleichen Ort,
# gleiche Abwicklung); nur die Ortsangabe der Materialien (Objektkoordinaten) muss mitwandern: sie liegt dafür als Eigenschaft 'ort' an den Punkten.
def _backe_vereint(bake, kw):
    ctx = bpy.context
    aktiv, wahl, s2a = ctx.view_layer.objects.active, list(ctx.selected_objects), bool(kw.get('use_selected_to_active'))
    quellen = [o for o in wahl if not (s2a and o == aktiv)]
    if len(quellen) < 2:
        return bake(**kw)
    kopien = []
    for o in quellen:
        c = o.copy()
        c.data = o.data.copy()
        ctx.scene.collection.objects.link(c)
        at = c.data.attributes.new('ort', 'FLOAT_VECTOR', 'POINT')
        co = np.empty(len(c.data.vertices) * 3, np.float32)
        c.data.vertices.foreach_get('co', co)
        at.data.foreach_set('vector', co)
        kopien.append(c)
    reste = [c.data for c in kopien[1:]]
    for o in wahl:
        o.select_set(False)
    for c in kopien:
        c.select_set(True)
    ctx.view_layer.objects.active = kopien[0]
    bpy.ops.object.join()
    eins = kopien[0]
    for d in reste:
        if d.users == 0:
            bpy.data.meshes.remove(d)
    for o in quellen:
        o.hide_render = True
    um = []   # alle Materialien lesen den Ort für diesen einen Durchgang aus der Eigenschaft statt vom Objekt
    for m in bpy.data.materials:
        t = m.node_tree if m.use_nodes else None
        for n in list(t.nodes) if t else []:
            if n.bl_idname != 'ShaderNodeTexCoord' or not n.outputs['Object'].links:
                continue
            ziele, war = [l.to_socket for l in n.outputs['Object'].links], t.nodes.active
            an = t.nodes.new('ShaderNodeAttribute')
            an.attribute_type, an.attribute_name = 'GEOMETRY', 'ort'
            for z in ziele:
                t.links.new(an.outputs['Vector'], z)
            t.nodes.active = war
            um.append((t, n, an, ziele))
    if s2a:
        aktiv.select_set(True)
        ctx.view_layer.objects.active = aktiv
    else:
        ctx.view_layer.objects.active = eins
    try:
        return bake(**kw)
    finally:
        for t, n, an, ziele in um:
            war = t.nodes.active
            for z in ziele:
                t.links.new(n.outputs['Object'], z)
            t.nodes.remove(an)
            t.nodes.active = war
        d = eins.data
        bpy.data.objects.remove(eins)
        bpy.data.meshes.remove(d)
        for o in quellen:
            o.hide_render = False
        for o in wahl:
            o.select_set(True)
        ctx.view_layer.objects.active = aktiv

a = argumente()
K = Bausatz('machiya', a[0], a[1])

PX = .265            # Breite einer Ziegelbahn
NZ = 8               # Bahnen je Stück
ZB = NZ * PX         # Länge eines Vordach- und Traufstücks, zugleich Kantenlänge der Dachkachel
RL = ZB / 9          # sichtbare Länge einer Ziegelreihe
BW, HE = 1.92, 3.1   # Entwurfsmaß eines Erdgeschossfeldes
X, PF = BW / 2, .055 # halbe Feldbreite, halbe Pfostenbreite
NEIG = 24            # Neigung von Vordach und Dach
TN = math.tan(R(NEIG))
UE = .65             # Dachüberstand


# ---------- eigene Hilfen: Abwicklung ohne Verzerrung, gleiche Teile auf demselben Platz ----------
_stapel = {}


def platz(b, key=None):
    if key is None:
        return b._insel()
    k = (b.name, key)
    if k not in _stapel:
        _stapel[k] = b._insel()
    return _stapel[k]


def _eben(p, o):
    p = [np.array(q, float) for q in p]
    n = np.zeros(3)
    for i in range(len(p)):
        n += np.cross(p[i], p[(i + 1) % len(p)])
    n /= np.linalg.norm(n) or 1
    u = p[1] - p[0]
    u /= np.linalg.norm(u) or 1
    v = np.cross(n, u)
    return [(o + float((q - p[0]) @ u), float((q - p[0]) @ v)) for q in p]


def Q(b, p, mat, key=None):
    """Ebenes Vieleck mit eigener Abwicklung; gleicher key = gleicher Platz im Atlas (nur für deckungsgleiche Flächen)"""
    b.flaeche([tuple(q) for q in p], mat, _eben(p, platz(b, key)))


def vorn(b, x0, y0, x1, y1, z, mat, key=None):
    Q(b, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, key)


def leiste(b, x, w, y0, y1, z0, z1, mat, key, seiten=True, mat_s=None):
    """Senkrechter Stab: Vorderseite und beide Flanken, alle Stäbe mit gleichem key auf demselben Platz im Atlas"""
    o, h = platz(b, key), y1 - y0
    b.viereck((x - w / 2, y0, z1), (x + w / 2, y0, z1), (x + w / 2, y1, z1), (x - w / 2, y1, z1), mat, [(o, 0), (o + w, 0), (o + w, h), (o, h)])
    if seiten:
        d, o2, ms = z1 - z0, platz(b, key + '_s'), mat_s or mat
        b.viereck((x + w / 2, y0, z1), (x + w / 2, y0, z0), (x + w / 2, y1, z0), (x + w / 2, y1, z1), ms, [(o2, 0), (o2 + d, 0), (o2 + d, h), (o2, h)])
        b.viereck((x - w / 2, y0, z0), (x - w / 2, y0, z1), (x - w / 2, y1, z1), (x - w / 2, y1, z0), ms, [(o2, 0), (o2 + d, 0), (o2 + d, h), (o2, h)])


def staebe(b, x0, x1, w, schritt, y0, y1, z0, z1, mat, key, seiten=True, mat_s=None):
    n = int((x1 - x0 - w) / schritt) + 1
    s = (x0 + x1) / 2 - (n - 1) * schritt / 2
    for i in range(n):
        leiste(b, s + i * schritt, w, y0, y1, z0, z1, mat, key, seiten, mat_s)
    return n


def festige():
    """Gibt allen Flächen ohne eigene Abwicklung eine ebene: so bleibt nichts dem Zufall überlassen, was sich beim Packen überdecken könnte"""
    erste = True
    for b in K.teile:
        for i, (idx, mi, uv) in enumerate(b.f):
            if uv is None:
                if erste:
                    erste = False   # eine Fläche bleibt für die automatische Abwicklung von rampe.py
                    continue
                b.f[i] = (idx, mi, _eben([b.v[j] for j in idx], b._insel()))


def rundeck(w, h, r, seg=3):
    p = []
    for cx, cy, a0 in ((w / 2 - r, r, -90), (w / 2 - r, h - r, 0), (-w / 2 + r, h - r, 90), (-w / 2 + r, r, 180)):
        for i in range(seg + 1):
            t = R(a0 + 90 * i / seg)
            p.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return p


def striche(segs, n=128, dicke=.075, kreis=None, klein=1.):
    """Zeichen aus Pinselstrichen als Maske (Zeile 0 unten). segs: Strecken im Einheitsquadrat; kreis: (Radius, Strichstärke) eines Rings darum"""
    y, x = np.mgrid[0:n, 0:n]
    x, y = (x + .5) / n, (y + .5) / n
    d = np.full((n, n), 9.)
    for x0, y0, x1, y1 in segs:
        x0, y0, x1, y1 = [.5 + (v - .5) * klein for v in (x0, y0, x1, y1)]
        ex, ey = x1 - x0, y1 - y0
        t = np.clip(((x - x0) * ex + (y - y0) * ey) / (ex * ex + ey * ey + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(x - x0 - ex * t, y - y0 - ey * t))
    m = np.clip((dicke * klein / 2 - d) * n / 1.5 + .5, 0, 1)
    if kreis:
        m = np.maximum(m, np.clip((kreis[1] / 2 - np.abs(np.hypot(x - .5, y - .5) - kreis[0])) * n / 1.5 + .5, 0, 1))
    return m.astype(np.float32)


ZEICHEN = {
    'yama': [(.5, .12, .5, .9), (.15, .12, .15, .55), (.85, .12, .85, .55), (.15, .12, .85, .12)],
    'naka': [(.2, .36, .8, .36), (.2, .68, .8, .68), (.2, .36, .2, .68), (.8, .36, .8, .68), (.5, .06, .5, .94)],
    'ue': [(.5, .9, .5, .12), (.5, .55, .8, .55), (.12, .12, .88, .12)],
    'dai': [(.12, .62, .88, .62), (.5, .92, .5, .6), (.5, .6, .15, .08), (.5, .6, .85, .08)],
    'ki': [(.1, .65, .9, .65), (.5, .95, .5, .05), (.5, .63, .15, .2), (.5, .63, .85, .2)],
    'ta': [(.15, .15, .85, .15), (.15, .85, .85, .85), (.15, .15, .15, .85), (.85, .15, .85, .85), (.5, .15, .5, .85), (.15, .5, .85, .5)],
}


# ---------- eigene Materialien ----------
def bild(k, tex, karte, breite, daten=False, quer=False):
    p = K._tex(tex, karte)
    if not p:
        return None
    out = k.bild(p, breite, daten)
    if quer:   # Maserung waagrecht: das Foto um die Wandnormale drehen
        out.node.inputs[0].links[0].from_node.inputs['Rotation'].default_value = (0, math.pi / 2, 0)
    return out


def maske(k, arr, x0, y0, w, h):
    """Legt ein gezeichnetes Bild von vorn auf das Rechteck ab (x0, y0) mit Breite w und Höhe h; außerhalb 0"""
    H, W = arr.shape
    img = bpy.data.images.new('maske', W, H, alpha=False)
    img.colorspace_settings.name = 'Non-Color'
    px = np.ones((H, W, 4), np.float32)
    px[:, :, :3] = arr[:, :, None]
    img.pixels.foreach_set(px.ravel())
    m = k.n('ShaderNodeMapping')
    k.setze(m.inputs[0], k.vek(k.x, k.y, 0.))
    m.inputs['Location'].default_value = (-x0 / w, -y0 / h, 0)
    m.inputs['Scale'].default_value = (1 / w, 1 / h, 1)
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    t.image = img
    k.setze(t.inputs[0], m.outputs[0])
    return k.grau(t.outputs[0])


def holz(name, tex='rough_wood', breite=.6, grund=.40, spritz=0., silber=.65, quer=False, bretter=0., dichte=1., tint='akzent', farbe=None):
    """Altes dunkles Holz, farblos gebacken (die Holzfarbe des Hauses kommt von der Seite). Verwitterte Stellen sind heller und kühler: mit braunem Ton
    malgenommen ergibt das Silbergrau. spritz: bis zu dieser Höhe bleicht Spritzwasser das Holz aus"""
    k = K._neu(name, tint, dichte)
    c = bild(k, tex, 'color', breite, quer=quer)
    m = K._mittel(tex)
    c = k.farbmal(c, tuple(float(grund / max(x, .02)) for x in m))
    r0 = bild(k, tex, 'rough', breite, True, quer)
    r = k.spanne(k.grau(r0), 0, 1, .62, .92) if r0 is not None else .8
    hoehe = None
    if bretter:
        fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, bretter)), .5)), .46, .5, 1, 0)
        c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, .3, 1)] * 3))
        hoehe = k.mal(fuge, .008)
    w = k.plus(k.mal(k.rauschen(1.3, 3, versatz=21.), .5), k.mal(k.rauschen(5, 3, sx=1, sy=.1, versatz=23.), .5))
    if spritz:
        w = k.plus(w, k.spanne(k.y, .12, spritz, .5, 0, weich=True))
    w = k.mal(k.spanne(w, .45, .8, 0, silber, weich=True), k.spanne(k.ritzen(.2), .5, .95, .25, 1.))
    c = k.mix(w, c, k.farbmal(c, (1.25, 1.85, 2.4)))
    if farbe:
        c = k.farbmal(c, farbe)
    c, r, nrm = K._altern(k, c, r, .6, .12, .2, 0, (.05, .045, .04), .003, .45, (.55, .72, .9) if not farbe else (.5, .45, .38))
    if hoehe is not None:
        nrm = k.relief(hoehe, 1., 1., nrm)
    d = bild(k, tex, 'disp', breite, True, quer)
    if d is not None:
        nrm = k.relief(k.grau(d), .8, .006, nrm)
    k.fertig(c, r, nrm)
    return name


def ziegelton(k, sp, rh, stirn):
    """Farbe geräucherter Kawara (Ibushi): silbergrau, jeder Ziegel etwas anders. sp, rh: Nummer von Bahn und Reihe; stirn: 0 oben bis 1 an der eigenen Stirn"""
    wn = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(wn.inputs['Vector'], k.vek(sp, rh, 0.))
    ton = k.spanne(wn.outputs['Value'], 0, 1, .72, 1.2)
    c = k.farbmal((.165, .175, .185), k.vek(ton, ton, ton))
    fein = k.spanne(k.rauschen(55, 2, versatz=31.), .2, .8, .88, 1.1)
    c = k.farbmal(c, k.vek(fein, fein, fein))
    c = k.mix(k.spanne(stirn, .9, 1., 0, .3), c, (.36, .37, .38))
    return c, k.spanne(ton, .72, 1.2, .56, .38)


def kawara(name, winkel):
    """Ziegel für Vordach und Traufe: die Welle ist Form, die Reihen kommen aus dem Bild (Schatten unter der Stirn, Stufe im Relief)"""
    k = K._neu(name, None, 1.)
    s = k.plus(k.mal(k.z, math.cos(R(winkel))), k.mal(k.y, -math.sin(R(winkel))))   # Weg die Schräge hinab
    reihe = k.math('DIVIDE', s, RL)
    fr = k.math('FRACT', reihe)
    c, r = ziegelton(k, k.math('FLOOR', k.math('DIVIDE', k.x, PX)), k.math('FLOOR', reihe), fr)
    c = k.farbmal(c, k.vek(*[k.spanne(fr, 0, .13, .4, 1., weich=True)] * 3))
    pt = k.spanne(k.rauschen(2.2, 4, .6, versatz=33.), .45, .8, 0, .45, weich=True)
    c = k.mix(pt, c, (.06, .065, .065))
    c, r, nrm = K._altern(k, c, r, .5, .06, .15, 0, (.05, .05, .05), .004, 0, None)
    nrm = k.relief(k.mal(fr, .02), 1., 1., nrm)
    k.fertig(c, r, nrm)
    return name


def papier(name):
    """Shoji hinter dem Gitter: mattes Papier mit dunklem Leistenraster"""
    k = K._neu(name, None, .4)
    gx = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .15)), .5)), .44, .5, 0, 1)
    gy = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .27)), .5)), .47, .5, 0, 1)
    c = k.mix(k.math('MAXIMUM', gx, gy), (.46, .43, .36), (.04, .033, .027))
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(1.2, 2, versatz=41.), .3, .7, .75, 1.)] * 3))
    k.fertig(c, .9, None)
    return name


def tuch(name, farbe, zeichenfarbe, arr=None, ort=None):
    """Noren: gewebter Stoff, gefärbt, mit aufgemaltem Hauszeichen"""
    k = K._neu(name, None, 1.)
    m = K._mittel('Fabric062')
    c = k.farbmal(k.farbmal(bild(k, 'Fabric062', 'color', .4), tuple(float(.9 / max(x, .02)) for x in m)), farbe)
    if arr is not None:
        c = k.mix(maske(k, arr, *ort), c, zeichenfarbe)
    falten = k.spanne(k.rauschen(3.5, 2, sx=1, sy=.08, versatz=51.), .3, .7, .74, 1.06)
    c = k.farbmal(c, k.vek(falten, falten, falten))
    c, r, nrm = K._altern(k, c, .9, .3, .08, .1, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, nrm)
    return name


def sudare(name):
    """Bambusrollo: feine waagrechte Halme, senkrechte Bindefäden"""
    k = K._neu(name, None, 1.)
    halm = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .018)), .5)), .22, .5, 1., .5)
    faden = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .24)), .5)), .465, .5, 1., .3)
    c = k.farbmal((.40, .31, .15), k.vek(*[k.mal(halm, faden)] * 3))
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.5, 3, sx=.15, sy=1, versatz=61.), .3, .7, .78, 1.12)] * 3))
    c, r, nrm = K._altern(k, c, .8, .4, .1, .15, 0, (.10, .085, .07), 0, 0, None)
    nrm = k.relief(k.mal(halm, .003), 1., 1., nrm)
    k.fertig(c, r, nrm)
    return name


def bambus(name):
    """Inuyarai: gebogene gespaltene Bambusstreifen, grau verwittert, von drei dunklen Latten gehalten"""
    k = K._neu(name, None, 1.)
    mitte = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .034)), .5))
    rund = k.spanne(mitte, .28, .5, 1., .3)
    c = k.mix(k.spanne(k.rauschen(3, 3, sx=1, sy=.2, versatz=71.), .35, .7), (.105, .082, .05), (.085, .08, .068))
    c = k.farbmal(c, k.vek(rund, rund, rund))
    for yb in (.50, .28, .07):
        c = k.mix(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.y, yb)), .016, .022, 1, 0), c, (.045, .033, .025))
    c, r, nrm = K._altern(k, c, .55, .6, .1, .2, .5, (.06, .055, .045), 0, 0, None)
    nrm = k.relief(k.mal(k.spanne(mitte, 0, .5, 1, 0), .007), 1., 1., nrm)
    k.fertig(c, r, nrm)
    return name


NA = .29   # Raster der Namako-Platten samt Fuge


def namako(name):
    """Namako-Wand: schwarze Platten auf der Spitze, dazwischen weiße gewölbte Putzwülste"""
    k = K._neu(name, None, 1.)
    A = NA * math.sqrt(2)
    u, v = k.math('DIVIDE', k.plus(k.x, k.y), A), k.math('DIVIDE', k.math('SUBTRACT', k.x, k.y), A)
    e = k.math('MAXIMUM', k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', u), .5)), k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', v), .5)))
    fuge = k.spanne(e, .405, .425, 0, 1)
    wn = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(wn.inputs['Vector'], k.vek(k.math('FLOOR', u), k.math('FLOOR', v), 0.))
    ton = k.spanne(wn.outputs['Value'], 0, 1, .7, 1.3)
    c = k.mix(fuge, k.farbmal((.04, .042, .048), k.vek(ton, ton, ton)), (.70, .69, .64))
    c, r, nrm = K._altern(k, c, k.spanne(fuge, 0, 1, .42, .85), .5, .06, .3, .3, (.10, .085, .07), 0, 0, None)
    nrm = k.relief(k.mal(k.spanne(e, .405, .5, 0, 1, weich=True), .014), 1., 1., nrm)
    k.fertig(c, r, nrm)
    return name


def laterne(name):
    """Papierlaterne: helles Papier über Bambusreifen, roter Ring, schwarzes Zeichen"""
    k = K._neu(name, None, 1.)
    rip = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .026)), .5)), .3, .5, 1., .76)
    c = k.farbmal((.74, .70, .57), k.vek(rip, rip, rip))
    c = k.mix(maske(k, striche(ZEICHEN['dai'], 64, .12), -.06, -.345, .12, .14), c, (.03, .03, .03))
    c = k.mix(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.y, -.162)), .009, .014, 1, 0), c, (.5, .035, .025))
    c, r, nrm = K._altern(k, c, .8, .35, .06, .1, 0, (.10, .085, .07), 0, 0, None)
    nrm = k.relief(k.mal(rip, .003), 1., 1., nrm)
    k.fertig(c, r, nrm)
    return name


holz('holz', spritz=1.15)
holz('holz_s', spritz=1.15, dichte=.5)                         # Flanken der Gitterstäbe
holz('holz_q', quer=True)                                      # liegende Balken, Sparren
holz('holz_o', silber=.5)                                      # Holz im Obergeschoss
holz('bretter', 'weathered_planks', 2.0, spritz=1.0, grund=.46, dichte=.7)
holz('naturholz', 'weathered_planks', 1.2, tint=None, grund=.34, silber=.4, farbe=(1., .74, .46))
K.foto('putz', 'clay_plaster', 2.0, tint='wand', hell=.80, schmutz=.6, var=.08, streifen=.35, relief=.8, kante=.006, dichte=.5)
K.foto('kalk', 'Plaster001', 2.0, tint='wand', hell=.84, schmutz=.65, var=.07, streifen=.5, relief=.6, kante=.012, dichte=.55)
K.foto('granit', 'Granite002B', 1.0, schmutz=.85, var=.12, streifen=.3, moos=.45, relief=.6, kante=.01, farbe=(.8, .8, .78), dichte=.7)
K.foto('ishigaki', 'japanese_stone_wall', 1.9, schmutz=.7, var=.1, streifen=.3, moos=.5, relief=1.4, kante=.01)
kawara('kawara', NEIG)
papier('papier')
K.farbton('dunkel', (.05, .045, .04), rau=.9, tint='akzent', schmutz=0, var=.3, dichte=.25)   # Dunkel hinter den Gittern: trägt die Holzfarbe, damit das flache Fernbild das Gitter nicht für Wand hält
K.farbton('weiss', (.78, .77, .72), rau=.85, schmutz=.5, var=.06)
K.farbton('schwarz', (.02, .02, .022), rau=.45, schmutz=.3, var=.1)
K.farbton('filz', (.33, .03, .027), rau=.95, schmutz=.3, var=.1)
K.farbton('blatt', (.04, .095, .028), rau=.55, schmutz=.35, var=.4)
K.farbton('ton', (.13, .075, .045), rau=.6, schmutz=.6, var=.2)
K.farbton('stroh', (.46, .37, .18), rau=.9, schmutz=.5, var=.25)
K.glas('glas', vorhang=.35)
K.glas('glas_l', vorhang=.1)   # Ladenfenster: dunkler Raum dahinter
K.eisen('eisen')
sudare('sudare')
bambus('bambus')
namako('namako')
laterne('laterne')
MON = (-.31, 1.26, .62, .62)   # Platz des Hauszeichens auf dem Noren: x0, y0, Breite, Höhe
tuch('noren_ai', (.035, .06, .15), (.80, .79, .72), striche(ZEICHEN['ue'], 128, .12, kreis=(.41, .085), klein=.5), MON)        # Indigo, weißes Zeichen
tuch('noren_shiro', (.74, .71, .62), (.03, .04, .09), striche(ZEICHEN['naka'], 128, .12, kreis=(.41, .085), klein=.5), MON)   # ungebleicht, Zeichen in Indigo
tuch('noren_kaki', (.44, .15, .05), (.82, .79, .7), striche(ZEICHEN['yama'], 128, .12, kreis=(.41, .085), klein=.5), MON)      # Kakibraun


def schild_mat(name):
    k = K._neu(name, None, 1.)
    m = K._mittel('weathered_planks')
    c = k.farbmal(k.farbmal(bild(k, 'weathered_planks', 'color', .9), tuple(float(.5 / max(x, .02)) for x in m)), (1., .78, .5))
    z = np.concatenate([striche(ZEICHEN['ki'], 48, .11), striche(ZEICHEN['yama'], 48, .11), striche(ZEICHEN['ta'], 48, .11)][::-1], 0)
    c = k.mix(maske(k, z, -.035, -.125, .07, .25), c, (.02, .018, .016))
    c, r, nrm = K._altern(k, c, .75, .5, .1, .2, 0, (.10, .085, .07), .003, 0, None)
    k.fertig(c, r, nrm)


schild_mat('schild')


# ---------- Ziegelwelle, Sparren ----------
WELLE = [(0, .010), (.25, -.018), (.62, -.006), (.82, .026), (1, .010)]   # Querschnitt einer Bahn: Anteil der Breite, Höhe


def ziegelbahn(b, n, zo, yo, zu, yu, stirn=.07, knauf=True, mat='kawara'):
    """n Ziegelbahnen ab x = 0: gewellte Fläche von (zo, yo) oben bis (zu, yu) an der Traufe, dort die Stirn mit den runden Scheiben der Traufziegel"""
    L = math.hypot(zu - zo, yu - yo)
    ca, sa = (zu - zo) / L, (yo - yu) / L
    pts = [((i + u) * PX, h) for i in range(n) for u, h in (WELLE[:-1] if i < n - 1 else WELLE)]
    us = [0.]
    for (xa, ha), (xb, hb) in zip(pts, pts[1:]):
        us.append(us[-1] + math.hypot(xb - xa, hb - ha))
    P = lambda x, h, z, y: (x, y + h * ca, z + h * sa)
    o, o2 = b._insel(), b._insel()
    for q in range(len(pts) - 1):
        (xa, ha), (xb, hb) = pts[q], pts[q + 1]
        if L > .02:
            b.viereck(P(xa, ha, zu, yu), P(xb, hb, zu, yu), P(xb, hb, zo, yo), P(xa, ha, zo, yo), mat, [(o + us[q], 0), (o + us[q + 1], 0), (o + us[q + 1], L), (o + us[q], L)])
        if stirn:
            A, B = P(xa, ha, zu, yu), P(xb, hb, zu, yu)
            yb = yu - stirn + .012
            b.viereck((A[0], yb, zu), (B[0], yb, zu), B, A, mat, [(o2 + us[q], 0), (o2 + us[q + 1], 0), (o2 + us[q + 1], B[1] - yb), (o2 + us[q], A[1] - yb)])
    if knauf:
        for i in range(n):
            cx, cy, cz = (i + .82) * PX, yu + .026 * ca - .034, zu + .026 * sa + .008
            Q(b, [(cx + .048 * math.cos(R(t)), cy + .048 * math.sin(R(t)), cz) for t in range(0, 360, 45)], mat, 'knauf')


def sparren(b, xs, w, h, z0, y0, z1, y1, mat='holz_q'):
    """Sparren unter einer Schräge: Oberkante läuft von (z0, y0) an der Wand nach (z1, y1); je zwei Flanken, Unterseite, Stirn"""
    for x in xs:
        xl, xr = x - w / 2, x + w / 2
        Q(b, [(xr, y1 - h, z1), (xr, y0 - h, z0), (xr, y0, z0), (xr, y1, z1)], mat, 'sp_r')
        Q(b, [(xl, y0 - h, z0), (xl, y1 - h, z1), (xl, y1, z1), (xl, y0, z0)], mat, 'sp_l')
        Q(b, [(xl, y0 - h, z0), (xr, y0 - h, z0), (xr, y1 - h, z1), (xl, y1 - h, z1)], mat, 'sp_u')
        Q(b, [(xl, y1 - h, z1), (xr, y1 - h, z1), (xr, y1, z1), (xl, y1, z1)], mat, 'sp_e')


def enden(b, prof, x0, x1, mat):
    """Schließt ein Stück an beiden Enden mit dem Querschnitt [(z, y), ...] (gegen den Uhrzeigersinn von links gesehen)"""
    Q(b, [(x0, y, z) for z, y in prof], mat)
    Q(b, [(x1, y, z) for z, y in reversed(prof)], mat)


def ohne_vorsprung(b):
    """Das Stück endet an der Hausecke statt um seine Tiefe darüber hinauszulaufen (sonst ragt es an Ecken über das Walmdach)"""
    lo, hi = b.grenzen()
    b.meta['kasten'] = [round(float(v), 3) for v in (*lo, hi[0], hi[1], 0.)]


# ---------- Erdgeschoss: ganze Felder von Pfosten zu Pfosten ----------
STEIN, STURZ = .13, 2.36
VOLL = [(-X + .01, 0), (X - .01, 0), (X - .01, HE - .01), (-X + .01, HE - .01)]


def feld(name, art, gewicht, sturz=STURZ, **meta):
    """Gerüst eines Feldes: Steinschwelle, halbe Pfosten an beiden Rändern, Sturzbalken, Putzstreifen bis unter das Vordach, Kragarme für die Vordachpfette"""
    b = K.teil(name, 'eg', art=art, loch=VOLL, voll=1, breite=BW, boden=1, gewicht=gewicht, **meta)
    b.quader(-X, 0, -.05, X, STEIN, .09, 'granit', ohne='hulr')
    for s in (-1, 1):
        xa, xb = (-X, -X + PF) if s < 0 else (X - PF, X)
        vorn(b, xa, STEIN, xb, HE, .03, 'holz', 'pf')
        xi = xb if s < 0 else xa
        p = [(xi, STEIN, .03), (xi, STEIN, -.10), (xi, sturz, -.10), (xi, sturz, .03)]
        Q(b, p if s < 0 else p[::-1], 'holz_s', 'pfs')
        # Kragarm (Udegi), halbe Breite: der Nachbar bringt die andere Hälfte
        ya, yb, za, zb, xk = HE - .29, HE - .19, .03, .84, (-X + .04 if s < 0 else X - .04)
        p = [(xk, ya, zb), (xk, ya, za), (xk, yb, za), (xk, yb, zb)]
        Q(b, p if s < 0 else p[::-1], 'holz_q', 'arm')
        xl, xr = min(xk, s * X), max(xk, s * X)
        Q(b, [(xl, ya, za), (xr, ya, za), (xr, ya, zb), (xl, ya, zb)], 'holz_q', 'arm_u')
        vorn(b, xl, ya, xr, yb, zb, 'holz_q', 'arm_v')
    b.quader(-X + PF, sturz, -.10, X - PF, sturz + .16, .045, 'holz_q', ohne='hlro')
    vorn(b, -X + PF, sturz + .16, X - PF, HE, 0, 'putz')
    return b


XA, XB = -X + PF, X - PF   # lichte Breite zwischen den Pfosten

# feines Gitter (Senbon-Koshi) über einer Bretterbrüstung
b = feld('eg_koshi', 'fenster', 3)
vorn(b, XA, STEIN, XB, .62, -.01, 'bretter')
b.quader(XA, .62, -.03, XB, .68, .035, 'holz_q', ohne='hlru')
staebe(b, XA, XB, .03, .064, .68, STURZ, -.03, .012, 'holz', 'stab', mat_s='holz_s')
for y in (1.12, 1.72):
    vorn(b, XA, y, XB, y + .045, -.028, 'holz_q', 'riegel')
vorn(b, XA, .68, XB, STURZ, -.05, 'dunkel')

# vortretender Gitterkasten (Degoshi)
b = feld('eg_degoshi', 'fenster', 3)
x0, x1, zk = XA + .05, XB - .05, .20
for xa, xb in ((XA, x0), (x1, XB)):
    vorn(b, xa, STEIN, xb, STURZ, 0, 'holz', 'rand')
vorn(b, x0, STEIN, x1, .55, zk, 'bretter')
Q(b, [(x0, STEIN, 0), (x0, STEIN, zk), (x0, 2.02, zk), (x0, 2.02, 0)], 'holz_s', 'wange')
Q(b, [(x1, STEIN, zk), (x1, STEIN, 0), (x1, 2.02, 0), (x1, 2.02, zk)], 'holz_s', 'wange')
Q(b, [(x0, STEIN, .09), (x1, STEIN, .09), (x1, STEIN, zk), (x0, STEIN, zk)], 'dunkel')
b.quader(x0 - .015, .55, 0, x1 + .015, .61, zk + .03, 'holz_q', ohne='hu')
staebe(b, x0 + .02, x1 - .02, .03, .064, .61, 2.02, zk - .04, zk, 'holz', 'stab', mat_s='holz_s')
vorn(b, x0, .61, x1, 2.02, zk - .055, 'dunkel')
b.quader(x0 - .02, 2.02, 0, x1 + .02, 2.07, zk + .035, 'holz_q', ohne='ho')
Q(b, [(x0 - .03, 2.065, zk + .06), (x1 + .03, 2.065, zk + .06), (x1 + .03, 2.185, 0), (x0 - .03, 2.185, 0)], 'holz_q')

# grobes Gitter mit Bambusschürze (Inuyarai) davor
b = feld('eg_grob', 'fenster', 2.2)
vorn(b, XA, STEIN, XB, .50, -.01, 'bretter')
b.quader(XA, .50, -.03, XB, .56, .035, 'holz_q', ohne='hlru')
staebe(b, XA, XB, .052, .132, .56, STURZ, -.035, .018, 'holz', 'stab', mat_s='holz_s')
for y in (.98, 1.42, 1.86):
    vorn(b, XA, y, XB, y + .05, -.035, 'holz_q', 'riegel')
vorn(b, XA, .56, XB, STURZ, -.075, 'papier')
bg = [(.04 + .38 * math.sin(R(t)), .64 * math.cos(R(t))) for t in (90, 75, 60, 45, 30, 15, 0)]   # Viertelbogen vom Boden hinauf an die Wand, seitlich offen wie in Gion
b.profil(bg, XA + .02, XB - .02, 'bambus')

# Eltern-Kind-Gitter (Oyako-Koshi): dicke Stäbe durchlaufend, dünne oben gekürzt
b = feld('eg_oyako', 'fenster', 2.2)
vorn(b, XA, STEIN, XB, .45, -.01, 'bretter')
b.quader(XA, .45, -.03, XB, .51, .035, 'holz_q', ohne='hlru')
g, n = .178, int((XB - XA - .045) / .178)
s0 = (XA + XB) / 2 - n * g / 2
for i in range(n + 1):
    leiste(b, s0 + i * g, .045, .51, STURZ, -.03, .016, 'holz', 'dick', mat_s='holz_s')
    if i < n:
        for j in (1, 2):
            leiste(b, s0 + i * g + j * g / 3 + (j - 1.5) * .006, .024, .51, 1.80, -.03, .008, 'holz', 'duenn', mat_s='holz_s')
b.quader(XA, 1.80, -.03, XB, 1.845, .0, 'holz_q', ohne='hlru')
vorn(b, XA, .51, XB, STURZ, -.06, 'papier')

# Bretterwand mit Deckleisten
b = feld('eg_wand', 'fenster', 1.1)
vorn(b, XA, STEIN, XB, STURZ, -.005, 'bretter')
staebe(b, XA + .1, XB - .1, .034, .29, STEIN, STURZ, -.005, .012, 'holz', 'stab', mat_s='holz_s')
b.quader(XA, 1.0, -.005, XB, 1.07, .03, 'holz_q', ohne='hlr')


def tuerblatt(b, xa, xb, z, key):
    """Schiebetür (Koshido): Rahmen, unten Bretter, oben feine Stäbe vor Papier"""
    ya, yb, r = STEIN + .01, STURZ, .055
    for x in (xa, xb - r):
        vorn(b, x, ya, x + r, yb, z, 'holz', key + 'h')
    for y, h in ((ya, .07), (.78, .06), (yb - .07, .07)):
        vorn(b, xa + r, y, xb - r, y + h, z, 'holz_q', key + 'q%d' % round(h * 100))
    vorn(b, xa + r, ya + .07, xb - r, .78, z - .012, 'bretter')
    vorn(b, xa + r, .84, xb - r, yb - .07, z - .02, 'papier')
    staebe(b, xa + r, xb - r, .02, .056, .84, yb - .07, z - .02, z - .003, 'holz', key + 's', seiten=False)


def stufe(b):
    b.quader(-.98, 0, .09, .98, STEIN - .01, .42, 'granit', ohne='hu')


# Schiebetür, geschlossen; darüber ein Strohgebinde (Chimaki vom Gion-Fest)
b = feld('eg_tuer', 'tuer', 2.2)
stufe(b)
tuerblatt(b, XA, .03, -.03, 'a')
tuerblatt(b, -.03, XB, -.07, 'b')
b.quader(-.05, STURZ - .34, .045, .05, STURZ + .0, .075, 'stroh', ohne='h')
vorn(b, -.03, STURZ - .30, .03, STURZ - .12, .078, 'weiss')


def noren(name, mat, gewicht):
    """Offener Eingang: ein Türblatt zur Seite geschoben, dunkler Flur, davor der Noren in vier Bahnen"""
    b = feld(name, 'tuer', gewicht)
    stufe(b)
    tuerblatt(b, XA, -.02, -.07, 'a')
    T = -.85
    vorn(b, -.02, STEIN, XB, STURZ, T, 'dunkel')
    Q(b, [(-.02, STEIN, -.07), (-.02, STEIN, T), (-.02, STURZ, T), (-.02, STURZ, -.07)], 'dunkel')
    Q(b, [(XB, STEIN, T), (XB, STEIN, -.10), (XB, STURZ, -.10), (XB, STURZ, T)], 'dunkel')
    Q(b, [(-.02, STEIN, -.05), (XB, STEIN, -.05), (XB, STEIN, T), (-.02, STEIN, T)], 'granit')
    Q(b, [(-.02, STURZ, T), (XB, STURZ, T), (XB, STURZ, -.10), (-.02, STURZ, -.10)], 'dunkel')
    b.stab((XA + .02, STURZ - .05, .06), (XB - .02, STURZ - .05, .06), .028, 'bambus')
    ys, n, w = [STURZ - .03, STURZ - .2, 1.62, 1.08], 4, (XB - XA - .1) / 4
    welle = lambda x, y: .058 + .014 * math.sin(x * 9.1 + y * 2.3) * (STURZ - y) + .01 * math.sin(x * 23.)
    for i in range(n):
        xa = XA + .05 + i * w
        xs = [xa + .008, xa + w / 2, xa + w - .008]
        for j in range(3):
            for q in range(2):
                A, B = (xs[q] if j else xa + (0 if q == 0 else w / 2), ys[j]), (xs[q + 1] if j else xa + (w / 2 if q == 0 else w), ys[j])
                C, D = (xs[q + 1], ys[j + 1]), (xs[q], ys[j + 1])
                o = platz(b, 'tuch')
                pt = [D, C, B, A]
                b.flaeche([(x, y, welle(x, y)) for x, y in pt], mat, [(o + x, y) for x, y in pt])
    return b


noren('eg_noren_ai', 'noren_ai', 1.1)
noren('eg_noren_shiro', 'noren_shiro', .7)
noren('eg_noren_kaki', 'noren_kaki', .7)

# Laden: großes Schaufenster über einer Brüstung, kurzer Noren unter dem Sturz, davor die Klappbank mit rotem Filz
b = feld('eg_laden', 'laden', 1.)
vorn(b, XA, STEIN, XB, .72, -.01, 'bretter')
b.quader(XA, .72, -.04, XB, .78, .04, 'holz_q', ohne='hlru')
vorn(b, XA, .78, XB, STURZ, -.05, 'glas_l')
b.quader(XA, 1.24, -.05, XB, 1.27, -.025, 'holz_q', ohne='hlr')
for x in (-.58, 0, .58):
    leiste(b, x, .04, .78, STURZ, -.05, -.02, 'holz', 'sprosse', mat_s='holz_s')
b.quader(XA, 1.72, -.05, XB, 1.76, -.02, 'holz_q', ohne='hlr')
o = platz(b)
for i in range(4):
    xa, xb = XA + .03 + i * (XB - XA - .06) / 4, XA + .03 + (i + 1) * (XB - XA - .06) / 4 - .012
    pt = [(xa, 1.90), (xb, 1.90), (xb, STURZ - .02), (xa, STURZ - .02)]
    b.flaeche([(x, y, .06 + .012 * math.sin(x * 11.)) for x, y in pt], 'noren_ai', [(o + x, y) for x, y in pt])
b.quader(-.78, .40, .14, .78, .455, .60, 'holz_q', ohne='h')
for x in (-.66, .66):
    b.quader(x - .035, 0, .50, x + .035, .40, .57, 'holz', ohne='ou')
Q(b, [(-.62, .458, .60), (.62, .458, .60), (.62, .458, .16), (-.62, .458, .16)], 'filz')
vorn(b, -.62, .30, .62, .458, .603, 'filz')

# ---------- Obergeschoss: Öffnungen im Lehmputz ----------
PUTZRAND = [(.065, 0), (.065, .022), (0, .022), (0, -.13)]


def mushiko(name, W, H, sitz, gewicht, r=.10, schritt=.105):
    L = rundeck(W, H, r)
    b = K.teil(name, 'og', loch=L, sitz=sitz, gewicht=gewicht, familie='mushiko')
    b.zug(PUTZRAND, L, 'putz')
    staebe(b, -W / 2 + r * .7, W / 2 - r * .7, .05, schritt, .0, H, -.10, -.035, 'putz', 'stab')
    b.scheibe(L, -.13, 'dunkel')
    return b


mushiko('og_mushiko', 1.26, .52, .95, 5)
mushiko('og_mushiko_lang', 1.5, .40, 1.02, 2.5)
mushiko('og_mushiko_klein', .46, .30, 1.12, 1.5, r=.06, schritt=.1)


def fenster(name, gewicht, rollo, gitter=False):
    """Fenster mit Holzrahmen und niedrigem Geländer, davor ein Sudare (rollo = Anteil der Höhe, den es verdeckt)"""
    W, H = 1.44, 1.06
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    b = K.teil(name, 'og', loch=L, sitz=.62, gewicht=gewicht, familie='fenster')
    b.zug([(.07, 0), (.07, .03), (0, .03), (0, -.10)], L, 'holz_o')
    b.scheibe(L, -.10, 'papier' if not gitter else 'glas')
    leiste(b, 0, .045, 0, H, -.10, -.06, 'holz_o', 'pfosten')
    b.quader(-W / 2, .40, -.10, W / 2, .44, -.07, 'holz_q', ohne='hlr')
    if gitter:
        staebe(b, -W / 2 + .03, W / 2 - .03, .022, .075, 0, H, -.06, -.02, 'holz_o', 'stab')
    # Geländer
    b.quader(-W / 2 - .07, .33, .03, W / 2 + .07, .38, .11, 'holz_q', ohne='h')
    b.quader(-W / 2 - .07, .03, .04, W / 2 + .07, .07, .10, 'holz_q', ohne='h')
    staebe(b, -W / 2 - .04, W / 2 + .04, .028, .168, .07, .33, .05, .09, 'holz_o', 'gel')
    if rollo:
        yu = H + .04 - rollo * (H - .36)
        vorn(b, -W / 2 + .02, yu, W / 2 - .02, H + .04, .05, 'sudare')
        b.quader(-W / 2 + .01, H + .03, .035, W / 2 - .01, H + .065, .065, 'holz_q', ohne='h')
        b.quader(-W / 2 + .02, yu - .02, .04, W / 2 - .02, yu + .005, .062, 'holz_q', ohne='h')
    return b


fenster('og_sudare', 3, .55)
fenster('og_sudare_zu', 2, 1.)
fenster('og_fenster', 3, 0, gitter=True)

# ---------- Eckpfosten ----------
b = K.teil('ecke', 'ecke')
b.quader(-.06, 0, 0, .06, HE, .036, 'holz', ohne='hou')

# ---------- Vordach (Hisashi) als Band auf Höhe der Geschossdecke ----------
b = K.teil('band', 'band', breite=ZB)
YO, ZE = .36, .98
YE = YO - ZE * TN
ziegelbahn(b, NZ, 0, YO, ZE, YE)
Q(b, [(0, YO - .035, .11), (ZB, YO - .035, .11), (ZB, YO + .09, 0), (0, YO + .09, 0)], 'kawara')      # Anschluss an die Wand
Q(b, [(ZB, YE - .04, ZE - .03), (0, YE - .04, ZE - .03), (0, YO - .05, 0), (ZB, YO - .05, 0)], 'bretter')   # Schalung von unten
sparren(b, [(i + .5) * PX for i in range(NZ)], .045, .055, 0, YO - .05, ZE - .05, YO - .05 - (ZE - .05) * TN)
yp = YO - .105 - .76 * TN
b.quader(0, yp - .11, .71, ZB, yp, .81, 'holz_q', ohne='lro')    # Pfette auf den Kragarmen
vorn(b, 0, YE - .075, ZB, YE - .03, ZE - .025, 'holz_q')         # Traufbrett
enden(b, [(0, YO - .105), (ZE - .05, YO - .105 - (ZE - .05) * TN), (ZE, YE - .04), (ZE, YE + .01), (0, YO + .02)], 0, ZB, 'holz_q')
ohne_vorsprung(b)

# ---------- Traufe: Balken, Sparren, Schalung, davor die Reihe der Traufziegel ----------
b = K.teil('sims', 'sims', breite=ZB)
SN = (UE * TN - .04) / UE                              # Neigung der Dachuntersicht, wie sie die Seite zeichnet
yr = lambda z: .04 - z * TN                            # Dachfläche der Seite
Q(b, [(ZB, -.03 - SN * (UE - .02), UE - .02), (0, -.03 - SN * (UE - .02), UE - .02), (0, -.03, 0), (ZB, -.03, 0)], 'bretter')
sparren(b, [(i + .5) * PX for i in range(NZ)], .05, .06, 0, -.03, UE - .04, -.03 - SN * (UE - .04))
b.quader(0, -.24, 0, ZB, -.09, .08, 'holz_q', ohne='hlro')
vorn(b, 0, yr(UE) - .085, ZB, yr(UE) - .02, UE + .005, 'holz_q')
ziegelbahn(b, NZ, UE - .26, yr(UE - .26) + .03, UE + .03, yr(UE + .03) + .03)
enden(b, [(0, -.09), (UE - .04, -.09 - SN * (UE - .04)), (UE + .03, yr(UE + .03) - .03), (UE + .03, yr(UE + .03) + .03), (0, .0)], 0, ZB, 'holz_q')
ohne_vorsprung(b)

# ---------- First: Lagen flacher Ziegel mit rundem Deckziegel, am Ende der Onigawara (wird erst aufgestellt, wenn die Seite Firststücke kennt) ----------
b = K.teil('dach_first', 'dach_first', breite=1.0)
fp = [(.19, -.02), (.19, .05), (.15, .06), (.15, .12), (.11, .13), (.11, .19)] + [(.08 * math.cos(R(t)), .21 + .08 * math.sin(R(t))) for t in (0, 45, 90, 135, 180)]
fp += [(-z, y) for z, y in reversed(fp[:6])]
b.profil(fp, -.5, .5, 'kawara')
b = K.teil('dach_first_ende', 'dach_first')
on = [(-.24, -.06), (.24, -.06), (.27, .10), (.20, .16), (.17, .32), (.07, .42), (0, .46), (-.07, .42), (-.17, .32), (-.20, .16), (-.27, .10)]
Q(b, [(x, y, .07) for x, y in on], 'kawara')                  # Schauseite zeigt nach +z
b.zug([(0, 0), (0, .07)], on, 'kawara')
Q(b, [(.09 * math.cos(R(t)), .17 + .09 * math.sin(R(t)), .086) for t in range(0, 360, 60)], 'kawara')
b.quader(-.05, .36, -.12, .05, .46, .22, 'kawara', ohne='h')   # Toribusuma: Ziegel, der über dem Onigawara nach vorn ragt

# ---------- Anbauten ----------
b = K.teil('anbau_laterne', 'anbau', hoehe=2.26, anteil=.07)
b.quader(-.014, -.03, 0, .014, 0, .40, 'holz_q', ohne='h')
b.quader(-.004, -.11, .356, .004, -.03, .364, 'schwarz', ohne='ou')
b.dreh([(.0, -.425), (.062, -.425), (.062, -.395)], 0, .36, 8, 'schwarz')
b.dreh([(.062, -.395), (.108, -.355), (.125, -.265), (.108, -.175), (.062, -.135)], 0, .36, 8, 'laterne')
b.dreh([(.062, -.135), (.062, -.105), (.0, -.105)], 0, .36, 8, 'schwarz')

b = K.teil('anbau_schild', 'anbau', hoehe=1.52, anteil=.14)   # Namensschild am Pfosten
b.quader(-.04, -.13, .03, .04, .13, .048, 'schild', ohne='h')

b = K.teil('anbau_eimer', 'anbau', hoehe=0, anteil=.07)       # Löscheimer aus Holz mit Bügel
b.dreh([(.125, .0), (.15, .30), (.135, .30), (.125, .27), (.0, .27)], 0, .32, 10, 'naturholz')
for x in (-.14, .14):
    b.quader(x - .018, .26, .30, x + .018, .44, .34, 'naturholz', ohne='u')
b.quader(-.14, .40, .308, .14, .43, .332, 'naturholz', ohne='lr')
b.quader(-.2, 0, .14, .2, .02, .5, 'granit', ohne='hu')

b = K.teil('anbau_topf', 'anbau', hoehe=0, anteil=.16)        # Topfpflanzen am Hausfuß
for cx, cz, r, h in ((-.17, .30, .13, .22), (.19, .25, .10, .17)):
    b.dreh([(r * .72, 0), (r, h), (r * .88, h), (r * .8, h - .03), (0, h - .03)], cx, cz, 8, 'ton')
for i in range(9):   # Schusterpalme: lange Blätter aus dem Topf
    t, kipp = R(i * 40 + 10), (.20, .30)[i % 2]
    cx, cz, y0 = -.17, .30, .19
    dx, dz = math.sin(t), math.cos(t)
    p = [(cx + dx * .02, y0, cz + dz * .02), (cx + dx * (kipp * .5) + dz * .05, y0 + .30, cz + dz * (kipp * .5) - dx * .05), (cx + dx * kipp * 1.5, y0 + .50 - kipp * .5, cz + dz * kipp * 1.5), (cx + dx * (kipp * .5) - dz * .05, y0 + .30, cz + dz * (kipp * .5) + dx * .05)]
    Q(b, p, 'blatt', 'b%d' % (i % 2))
    Q(b, [(x + dx * .0015, y - .0015, z + dz * .0015) for x, y, z in p[::-1]], 'blatt', 'r%d' % (i % 2))
b.dreh([(.0, .14), (.10, .17), (.15, .27), (.11, .38), (.0, .42)], .19, .25, 6, 'blatt')   # kleiner runder Strauch

b = K.teil('anbau_shime', 'anbau', hoehe=2.1, anteil=.05)     # Shimenawa: Strohseil mit weißen Papierstreifen
b.quader(-.26, -.025, .03, .26, .025, .075, 'stroh', ohne='h')
for x in (-.15, 0, .15):
    Q(b, [(x - .028, -.07, .078), (x + .012, -.07, .078), (x + .012, .0, .078), (x - .028, .0, .078)], 'weiss', 'sh1')
    Q(b, [(x - .012, -.15, .08), (x + .028, -.15, .08), (x + .028, -.07, .08), (x - .012, -.07, .08)], 'weiss', 'sh2')
for x in (-.23, .23):
    b.quader(x - .02, -.20, .035, x + .02, -.02, .07, 'stroh', ohne='ho')

# ---------- Kura: weißes Lagerhaus ----------
SB = 5 * NA * math.sqrt(2)   # fünf Rauten: das Muster geht von Stück zu Stück auf
b = K.teil('kura_sockel', 'sockel', breite=SB, boden=1)
b.profil([(.05, 0), (.05, 1.24)], 0, SB, 'namako')
b.profil([(.05, 1.24), (.08, 1.26), (.08, 1.33), (0, 1.37)], 0, SB, 'kalk')

KR = [(.19, 0), (.19, .09), (.11, .09), (.11, .05), (.05, .05), (.05, .012), (0, .012), (0, -.22)]   # gestufter Putzrahmen


def laden_dick(b, xa, xb, y0, y1, z0=0.):
    """Feuerfester Fensterladen aus Putz, offen an die Wand geklappt: zwei Stufen, die in den Rahmen greifen"""
    b.quader(xa, y0, z0, xb, y1, z0 + .09, 'kalk', ohne='h')
    b.quader(xa + .05, y0 + .05, z0 + .09, xb - .05, y1 - .05, z0 + .14, 'kalk', ohne='h')
    for y in (y0 + (y1 - y0) * .25, y0 + (y1 - y0) * .75):
        xi = xa if abs(xa) < abs(xb) else xb
        vorn(b, xi - .05, y - .025, xi + .05, y + .025, z0 + .093, 'eisen', 'band')


def kura_fenster(name, zu):
    W, H = .62, .82
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    b = K.teil(name, 'og', loch=L, sitz=1.0, gewicht=1 if zu else 3, familie='kura')
    b.zug(KR, L, 'kalk')
    b.quader(-W / 2 - .27, H + .23, 0, W / 2 + .27, H + .29, .20, 'kalk', ohne='h')   # kleines Schutzdach aus Putz
    if zu:
        for xa, xb in ((-W / 2 + .003, -.003), (.003, W / 2 - .003)):
            b.quader(xa, .003, -.06, xb, H - .003, .05, 'kalk', ohne='h')
        b.quader(-.2, H / 2 - .02, .05, .2, H / 2 + .02, .065, 'eisen', ohne='h')
    else:
        b.scheibe(L, -.2, 'dunkel')
        for x in (-.16, 0, .16):
            b.stab((x, 0, -.12), (x, H, -.12), .022, 'eisen')
        laden_dick(b, -W / 2 - .19 - .37, -W / 2 - .19, -.02, H + .02)
        laden_dick(b, W / 2 + .19, W / 2 + .19 + .37, -.02, H + .02)
    return b


kura_fenster('kura_fenster', False)
kura_fenster('kura_fenster_zu', True)

WK, HK = 1.16, 2.0
LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
b = K.teil('kura_tuer', 'eg', art='tuer', loch=LK, sitz=.12, gewicht=1, boden=1, breit=1)
b.zug(KR, LK, 'kalk')
b.scheibe(LK, -.2, 'bretter')
b.quader(-.012, 0, -.2, .012, HK, -.18, 'holz', ohne='hou')
for y in (.5, 1.5):
    b.quader(-WK / 2, y - .035, -.2, WK / 2, y + .035, -.188, 'eisen', ohne='hlr')
laden_dick(b, -WK / 2 - .19 - .62, -WK / 2 - .19, -.02, HK + .02)
laden_dick(b, WK / 2 + .19, WK / 2 + .19 + .62, -.02, HK + .02)
b.quader(-WK / 2 - .3, -.12, 0, WK / 2 + .3, 0, .42, 'granit', ohne='hu')

KN, KU = 28, .32   # Dach des Kura
kt = math.tan(R(KN))
b = K.teil('kura_sims', 'sims', breite=ZB)   # dicker Putzwulst unter kurzem Dachrand
ye = .04 - KU * kt
b.profil([(0, -.62), (.05, -.62), (.05, -.46), (.12, -.40), (.12, -.28), (KU - .02, ye - .06), (KU + .012, ye - .06), (KU + .012, ye - .005)], 0, ZB, 'kalk')
ziegelbahn(b, NZ, KU - .2, .04 - (KU - .2) * kt + .03, KU + .035, .04 - (KU + .035) * kt + .03, mat='kawara')
ohne_vorsprung(b)

# ---------- Tempelmauer (Tsuijibei): Steinfuß, heller Putz mit fünf weißen Streifen, Ziegelkrone ----------
MB, MH = 2.0, 2.3
b = K.teil('mauer_feld', 'eg', art='fenster', voll=1, breite=MB, boden=1, gewicht=1, loch=[(-MB / 2 + .01, 0), (MB / 2 - .01, 0), (MB / 2 - .01, MH - .01), (-MB / 2 + .01, MH - .01)])
b.quader(-MB / 2, 0, -.05, MB / 2, .48, .10, 'ishigaki', ohne='hulr')
vorn(b, -MB / 2, .48, MB / 2, MH, 0, 'putz')
for i in range(5):
    vorn(b, -MB / 2, .80 + i * .27, MB / 2, .855 + i * .27, .006, 'weiss', 'streif')

MN, MU = 30, .30
mt = math.tan(R(MN))
b = K.teil('mauer_sims', 'sims', breite=ZB)
ye = .04 - MU * mt
b.quader(0, -.20, 0, ZB, -.07, .07, 'holz_q', ohne='hlro')
Q(b, [(ZB, ye - .05, MU - .01), (0, ye - .05, MU - .01), (0, -.03, 0), (ZB, -.03, 0)], 'bretter')
sparren(b, [(i + .5) * PX for i in range(NZ)], .04, .045, 0, -.03, MU - .03, -.03 - (MU - .03) * (-(ye - .05) - .03) / (MU - .01))
ziegelbahn(b, NZ, MU - .2, .04 - (MU - .2) * mt + .03, MU + .035, .04 - (MU + .035) * mt + .03)
ohne_vorsprung(b)

festige()


# ---------- Dachkachel: Kawara als echte Form gebaut und von oben abgebacken ----------
def backe_kawara(ordner, n):
    sc = K.sc
    nx, ny, STUFE = 20, 12, .024
    welle = lambda u: -.019 * math.sin(math.pi * u / .68) ** 2 if u < .68 else .027 * math.sin(math.pi * (u - .68) / .32)
    bm = bmesh.new()
    oben = None
    for r in range(-1, 10):   # hangaufwärts = +Y; jede Reihe liegt mit ihrem unteren Ende auf der Reihe darunter
        git = []
        for j in range(ny + 1):
            t = j / ny
            git.append([bm.verts.new(((c + (i / nx if i < nx else 1.)) * PX, (r + t) * RL, welle(i / nx if i < nx else 0.) + STUFE * (1 - t))) for c in range(-1, 9) for i in range(nx + (1 if c == 8 else 0))])
        for j in range(ny):
            for i in range(len(git[0]) - 1):
                bm.faces.new((git[j][i], git[j][i + 1], git[j + 1][i + 1], git[j + 1][i]))
        if oben:
            for i in range(len(git[0]) - 1):
                bm.faces.new((oben[i], oben[i + 1], git[0][i + 1], git[0][i]))
        oben = git[ny]
    for f in bm.faces:
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('ziegelfeld')
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=R(40))
    hoch = bpy.data.objects.new('ziegelfeld', me)
    sc.collection.objects.link(hoch)
    mat = bpy.data.materials.new('ziegelfeld')
    k = rampe.Knoten(mat)
    sp, rh = k.math('DIVIDE', k.x, PX), k.math('DIVIDE', k.z, RL)
    c, r = ziegelton(k, k.math('WRAP', k.math('FLOOR', sp), 8, 0), k.math('WRAP', k.math('FLOOR', rh), 9, 0), k.math('FRACT', rh))
    mulde = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', sp), .34)), 0, .3, .8, 1.)   # Staub und Wasserlauf in der Mulde
    fs = k.math('FRACT', sp)
    naht = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', fs, .70)), 0, .04, .5, 1.)                        # Kehle zwischen Mulde und Wulst
    stoss = k.spanne(k.math('MINIMUM', fs, k.math('SUBTRACT', 1., fs)), 0, .03, .55, 1.)                     # Stoß zum Nachbarziegel
    wulst = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', fs, .85)), 0, .13, 1.16, 1.)                      # der Wulst fängt das Licht
    f = k.mal(k.mal(mulde, naht), k.mal(stoss, wulst))
    c = k.farbmal(c, k.vek(f, f, f))
    k.fertig(c, r, None)
    me.materials.append(mat)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UVMap')
    f = bm.faces.new([bm.verts.new(p) for p in ((0, 0, 0), (ZB, 0, 0), (ZB, ZB, 0), (0, ZB, 0))])
    for l, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uvl].uv = q
    pm = bpy.data.meshes.new('ziel')
    bm.to_mesh(pm)
    bm.free()
    ziel = bpy.data.objects.new('ziel', pm)
    sc.collection.objects.link(ziel)
    zm = bpy.data.materials.new('ziel')
    zk = rampe.Knoten(zm)
    zk.fertig((.5, .5, .5), .5)
    pm.materials.append(zm)
    alt = sc.world.light_settings.distance
    sc.world.light_settings.distance = .2
    aus = {}
    for name, art, proben, kw in (('c', 'DIFFUSE', 16, {'pass_filter': {'COLOR'}}), ('r', 'ROUGHNESS', 4, {}), ('n', 'NORMAL', 16, {}), ('ao', 'AO', 128, {})):
        img = bpy.data.images.new('k' + name, n, n, alpha=True, float_buffer=True)
        img.colorspace_settings.name = 'Non-Color'
        zk.ziel.image = img
        zm.node_tree.nodes.active = zk.ziel
        sc.cycles.samples = max(2, proben // 4) if K.schnell else proben
        for o in bpy.context.selected_objects:
            o.select_set(False)
        hoch.select_set(True)
        ziel.select_set(True)
        bpy.context.view_layer.objects.active = ziel
        bpy.ops.object.bake(type=art, margin=0, use_clear=True, target='IMAGE_TEXTURES', use_selected_to_active=True, cage_extrusion=.15, max_ray_distance=.4, **kw)
        aus[name] = pixel(img).copy()
        bpy.data.images.remove(img)
    sc.world.light_settings.distance = alt
    bpy.data.objects.remove(hoch)
    bpy.data.objects.remove(ziel)
    ao = aus['ao'][:, :, 0]
    farbe = nach_srgb(aus['c'][:, :, :3] * (.5 + .5 * ao)[:, :, None])
    orm = np.stack([ao, aus['r'][:, :, 0], np.zeros_like(ao)], 2)
    os.makedirs(ordner, exist_ok=True)
    schreibe(os.path.join(ordner, 'machiya_kawara_c.webp'), farbe, 88)
    schreibe(os.path.join(ordner, 'machiya_kawara_c_k.webp'), halb(farbe), 86)
    schreibe(os.path.join(ordner, 'machiya_kawara_n.webp'), aus['n'][:, :, :3], 92)
    schreibe(os.path.join(ordner, 'machiya_kawara_orm.webp'), orm, 90)
    schreibe(os.path.join(ordner, 'machiya_kawara.png'), farbe)   # nur zum Ansehen


KD = ['machiya_kawara_c.webp', 'machiya_kawara_c_k.webp', 'machiya_kawara_n.webp', 'machiya_kawara_orm.webp']
lager = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'kawara' + ('_schnell' if K.schnell else ''))   # einmal gebacken, bei Probeläufen wiederverwendet
if os.environ.get('RAMPE_KAWARA') or not all(os.path.exists(os.path.join(lager, d)) for d in KD):
    backe_kawara(lager, 512 if K.schnell else 1024)
for d in KD:
    shutil.copyfile(os.path.join(lager, d), os.path.join(a[1], d))
K.kacheln['dach'] = {'c': KD[0], 'c_k': KD[1], 'n': KD[2], 'orm': KD[3], 'breite': round(ZB, 3)}
K.quellen['machiya_kawara'] = {'id': 'machiya_kawara', 'quelle': 'eigene Form, in Blender gebaut und gebacken (scripts/blender/machiya.py)', 'lizenz': 'CC0 1.0'}
K.kachel('wand', 'clay_plaster', 2.0, hell=.82)
K.kachel('holzwand', 'weathered_planks', 2.0)   # Bretterwand: manche Obergeschosse und alle offenen Brandwände (dieselbe Datei wie in alpen, darum ohne eigene Helligkeit)

# ---------- Regeln ----------
HOLZ = ['#655243', '#55473c', '#443a33', '#3a332e', '#332f2b', '#6f5846', '#7a4838', '#6c3f30', '#6e6860', '#4c433c']   # dunkelbraun bis fast schwarz, Bengara-Rot, silbergrau verwittert
K.regeln = {
    'feld': [1.76, 2.1], 'geschoss': 2.85, 'erdgeschoss': 3.25, 'rand': .08,   # 5 m (Höhe unbekannt) und 7,3 m (zwei Geschosse laut Karte) geben beide zwei Geschosse
    'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .25, 'algen': .1, 'flecken': .3},
    'farben': {'wand': ['#c4ab7c', '#b89f74', '#cdbd98', '#c9b388', '#e2dccb', '#e9e4d7', '#c6c1b4', '#bba57b', '#a2674c'], 'akzent': HOLZ},
    'dach': {'form': 'walm', 'neigung': NEIG, 'ueberstand': UE, 'kachel': 'dach', 'farbe': '#ffffff', 'kamine': 0},
    'haus': {'breite': [4.6, 7.6], 'traufsprung': .1},
    'waende': [{'name': 'holzwand', 'kachel': 'holzwand', 'gewicht': .3, 'farben': ['#8f7a68', '#7a695c', '#9a8672', '#6c5d52'], 'familien': ['fenster'], 'abplatzen': 0, 'feucht': .2, 'algen': .1, 'flecken': .35}],
    'brandwand': {'farbe': '#75665a', 'art': 'holzwand'},
    'balkon': 0, 'edel': 0, 'band': 1, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .1, 'tueren': {'abstand': 6.5, 'mitte': .25, 'wand': 3.2},
    'glas': {'spiegel': .08},   # Scheiben unter tiefen Vordächern spiegeln kaum Himmel
}
KURA = {
    'feld': [2.9, 4.0], 'geschoss': 2.9, 'erdgeschoss': 3.2, 'rand': .7,
    'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .35, 'algen': .1, 'flecken': .3},
    'farben': {'wand': ['#f1eee4', '#e9e5d9', '#f4f1e8', '#ded9cc'], 'akzent': ['#4a4038', '#5a4a3e']},
    'dach': {'form': 'sattel', 'neigung': KN, 'ueberstand': KU, 'ortgang': .28, 'kachel': 'dach', 'farbe': '#ffffff', 'kamine': 0},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .5, 'tueren': {'abstand': 40, 'mitte': .7, 'wand': 3},
}
MAUER = {
    'feld': [1.8, 2.25], 'geschoss': 9, 'erdgeschoss': MH, 'rand': 0,
    'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .4, 'algen': .2, 'flecken': .4},
    'farben': {'wand': ['#dbcda6', '#e2d6b4', '#d5c59b', '#e7dfc8'], 'akzent': ['#5a4a3e', '#443a33']},
    'dach': {'form': 'sattel', 'neigung': MN, 'ueberstand': MU, 'ortgang': .12, 'kachel': 'dach', 'farbe': '#ffffff', 'kamine': 0},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0,
}
K.fertig(None)

# ---------- Drei Bausätze aus einem Atlas: je eigene JSON und GLB, die Bilder sind dieselben ----------
pj = os.path.join(a[1], 'machiya.json')
js = json.load(open(pj, encoding='utf-8'))
nach = {t['name']: t for t in js['teile']}
netze = {b.name: K._netz(b) for b in K.teile}


def satz(name, regeln, teile):
    """teile: Liste von Namen oder (Name, Änderungen): so dient ein Teil in zwei Rollen"""
    ts = []
    for t in teile:
        t, mehr = (t, {}) if isinstance(t, str) else t
        ts.append({**nach[t], **mehr})
    d = {**js, 'name': name, 'regeln': regeln, 'teile': ts}
    json.dump(d, open(os.path.join(a[1], name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    namen = list(dict.fromkeys(t['name'] for t in ts))
    schreibe_glb(os.path.join(a[1], name + '.glb'), [netze[n] for n in namen])
    print('Satz %s: %d Teile, %d Dreiecke' % (name, len(ts), sum(nach[n]['dreiecke'] for n in namen)))


haupt = [b.name for b in K.teile if not b.name.startswith(('kura_', 'mauer_'))]
satz('machiya', K.regeln, haupt)
satz('machiya_kura', KURA, ['kura_sockel', 'kura_fenster', 'kura_fenster_zu', ('kura_fenster', {'rolle': 'eg', 'art': 'fenster', 'sitz': 1.75, 'gewicht': 1}), 'kura_tuer', 'kura_sims'])
satz('machiya_mauer', MAUER, ['mauer_feld', 'mauer_sims'])

# ---------- Vorschau: Hauptsatz, dann Kura und Mauer ----------
if len(a) > 2:
    alle = K.teile
    K.teile = [b for b in alle if b.name in haupt]
    eg = ['eg_koshi', 'eg_tuer', 'eg_degoshi', 'eg_noren_ai', 'eg_grob', 'eg_oyako', 'eg_laden', 'eg_noren_kaki', 'eg_wand', 'eg_noren_shiro']
    og = ['og_mushiko', 'og_mushiko_lang', 'og_mushiko', 'og_mushiko_klein', 'og_mushiko', 'og_sudare', 'og_fenster', 'og_sudare_zu', 'og_sudare', 'og_fenster']
    K.vorschau(a[2], [eg, og], wand=(.56, .40, .19), akzent=(.16, .10, .07), feld=BW)
    K.teile = [b for b in alle if b.name.startswith('kura_')]
    K.regeln = {**KURA, 'feld': [3.2, 3.2]}
    K.vorschau(a[2].replace('.png', '-kura.png'), [['kura_fenster_zu', 'kura_tuer', None], ['kura_fenster', 'kura_fenster_zu', 'kura_fenster']], wand=(.86, .84, .78), akzent=(.07, .055, .045))
    K.teile = alle
