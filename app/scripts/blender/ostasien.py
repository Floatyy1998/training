# Bausätze Ostasien (China, Taiwan, Hongkong, Korea). Eine Region, mehrere Bausätze, weil Wand und Dach je Bausatz fest sind:
#   ostasien          Wohnblöcke und Straßenzeilen mit kleinen Fliesen, verglaste und vergitterte Balkone, Klimageräte, Wäsche, Läden mit Rolltor und großen Schildern
#   ostasien_korea    dasselbe für Seoul und Busan: Backstein-"Villen", Schilder in Hangul, grüne Flachdächer mit gelben Wassertanks
#   ostasien_hutong   Altstadt Nordchina: graue Ziegelwand, graues Rundziegeldach, zinnoberrote Tore mit Nägeln und Löwenköpfen, Gitterfenster, rote Säulen
#   ostasien_jiangnan weiße Wand und schwarzes Dach (Westsee, Altstadt Shanghai): Pferdekopfgiebel, dunkles Holzgitter
#   ostasien_hanok    Korea alt: Steinsockel, weißer Putz im dunklen Holzrahmen, Papiergittertüren, Giwa-Dach mit Sparren
# Alle Schriftzeichen sind aus Strichen selbst gezeichnet und nennen nur Warengattungen (Tee, Obst, Eisenwaren …), keine Marken.
# Aufruf: blender -b --factory-startup -P ostasien.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# Umgebung: OSTASIEN_NUR=hutong,hanok (nur diese backen), OSTASIEN_ROH=1 (nichts backen, nur die rohen Teile rendern), OSTASIEN_ROH=2 (nur bauen und zählen), RAMPE_SCHNELL=1
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb

a = argumente()
NUR = [s for s in os.environ.get('OSTASIEN_NUR', '').split(',') if s]
ROH = bool(os.environ.get('OSTASIEN_ROH'))
R = math.radians


# ====================================================================== Hilfen für alle Bausätze
def kachel(K, schluessel, datei, tex, breite, hell=None, grau=0., farbe=None, orm=False, n=1024, doppelt=False):
    """Kachelbare Fläche unter eigenem Namen (ostasien_<datei>_*.webp): so überschreibt kein anderer Bausatz sie, auch wenn er dasselbe Foto anders aufhellt.
    grau: Anteil, um den das Foto entfärbt wird; doppelt: ein Foto im Format 2:1 zweimal übereinander zu einem Quadrat setzen"""
    def hole(karte, daten):
        p = K._tex(tex, karte)
        if not p:
            return None
        if doppelt:
            x = lade(p, None, daten)
            x = np.concatenate([x, np.roll(x, x.shape[1] // 2, 1)], 0)
            while x.shape[0] > n:
                x = halb(x)
            return x
        return lade(p, n, daten)
    lin = von_srgb(hole('color', False)[:, :, :3])
    if grau:
        g = lin @ np.array([.2126, .7152, .0722], np.float32)
        lin = lin * (1 - grau) + g[:, :, None] * grau
    if hell:
        lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
    if farbe:
        lin = lin * np.array(farbe, np.float32)
    c = nach_srgb(lin)
    name = 'ostasien_' + datei
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    e = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'breite': breite}
    nm = hole('normal', True)
    if nm is not None:
        schreibe(os.path.join(K.aus, name + '_n.webp'), nm[:, :, :3], 92)
        e['n'] = name + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        ao, ro = hole('ao', True), hole('rough', True)
        if ao is not None:
            o[:, :, 0] = ao[:, :, 0]
        if ro is not None:
            o[:, :, 1] = ro[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, name + '_orm.webp'), o, 90)
        e['orm'] = name + '_orm.webp'
    K.kacheln[schluessel] = e


def wq(b, x0, y0, x1, y1, z, mat, beide=False):
    """Viereck parallel zur Wand, Blick von vorn"""
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)
    if beide:
        b.viereck((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z), mat)


def sq(b, x, y0, y1, z0, z1, mat, nach=1, beide=False):
    """Viereck quer zur Wand (x fest), nach = Richtung der Außenseite (+1 nach rechts)"""
    p = [(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)]
    if nach > 0 or beide:
        b.viereck(*p, mat)
    if nach < 0 or beide:
        b.viereck(*p[::-1], mat)


def dq(b, x0, x1, y, z0, z1, mat, nach=1, beide=False):
    """Liegendes Viereck (y fest), nach = +1 Oberseite, -1 Unterseite"""
    p = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]
    if nach > 0 or beide:
        b.viereck(*p, mat)
    if nach < 0 or beide:
        b.viereck(*p[::-1], mat)


def kasten(x0, y0, x1, y1):
    return [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]


# Schriftzeichen als Striche im Feld 0..1 (y nach oben): eigene Zeichnung, keine Schriftdatei. Nur Zeichen, die in Kurz- und Langform gleich sind.
ZEICHEN = {
    '口': kasten(.14, .12, .86, .84),
    '日': kasten(.24, .06, .76, .94) + [(.24, .5, .76, .5)],
    '田': kasten(.1, .1, .9, .9) + [(.1, .5, .9, .5), (.5, .1, .5, .9)],
    '中': kasten(.12, .34, .88, .74) + [(.5, 0, .5, 1)],
    '山': [(.5, .1, .5, .96), (.12, .1, .12, .62), (.88, .1, .88, .62), (.12, .1, .88, .1)],
    '水': [(.5, .04, .5, .96), (.08, .64, .4, .64), (.4, .64, .1, .14), (.9, .76, .58, .52), (.58, .52, .92, .1)],
    '果': kasten(.2, .56, .8, .96) + [(.2, .76, .8, .76), (.5, .96, .5, .0), (.06, .42, .94, .42), (.5, .42, .1, .04), (.5, .42, .9, .04)],
    '五': [(.14, .9, .86, .9), (.46, .9, .32, .08), (.2, .52, .76, .52), (.76, .52, .76, .08), (.06, .08, .94, .08)],
    '金': [(.5, .98, .06, .62), (.5, .98, .94, .62), (.3, .6, .7, .6), (.2, .42, .8, .42), (.5, .6, .5, .06), (.08, .06, .92, .06), (.3, .32, .36, .16), (.7, .32, .64, .16)],
    '用': [(.2, .92, .2, .3), (.2, .3, .1, .04), (.2, .92, .82, .92), (.82, .92, .82, .04), (.2, .64, .82, .64), (.2, .38, .82, .38), (.5, .92, .5, .04)],
    '品': kasten(.3, .56, .7, .96) + kasten(.06, .04, .46, .44) + kasten(.54, .04, .94, .44),
    '文': [(.5, .98, .5, .84), (.08, .8, .92, .8), (.72, .8, .1, .04), (.28, .8, .9, .04)],
    '具': kasten(.24, .42, .76, .96) + [(.24, .78, .76, .78), (.24, .6, .76, .6), (.04, .3, .96, .3), (.36, .22, .18, .02), (.64, .22, .82, .02)],
    '牛': [(.3, .94, .2, .7), (.2, .7, .82, .7), (.04, .42, .96, .42), (.5, .98, .5, .02)],
    '肉': [(.14, .78, .14, .03), (.14, .78, .86, .78), (.86, .78, .86, .03), (.5, .98, .5, .78), (.5, .74, .3, .5), (.5, .74, .7, .5), (.5, .44, .3, .18), (.5, .44, .7, .18)],
    '米': [(.5, .98, .5, .02), (.06, .5, .94, .5), (.2, .9, .34, .68), (.8, .9, .66, .68), (.5, .5, .1, .06), (.5, .5, .9, .06)],
    '木': [(.06, .66, .94, .66), (.5, .98, .5, .02), (.5, .66, .08, .12), (.5, .66, .92, .12)],
    '工': [(.14, .88, .86, .88), (.5, .88, .5, .08), (.04, .08, .96, .08)],
    '大': [(.06, .62, .94, .62), (.5, .98, .5, .62), (.5, .62, .1, .03), (.5, .62, .9, .03)],
    '小': [(.5, .96, .5, .04), (.26, .62, .1, .24), (.74, .62, .9, .24)],
    '古': [(.06, .76, .94, .76), (.5, .98, .5, .48)] + kasten(.2, .04, .8, .48),
    '生': [(.28, .96, .14, .68), (.18, .72, .86, .72), (.2, .42, .8, .42), (.04, .05, .96, .05), (.5, .98, .5, .05)],
    '茶': [(.04, .86, .96, .86), (.3, .98, .3, .74), (.7, .98, .7, .74), (.5, .74, .05, .44), (.5, .74, .95, .44), (.26, .42, .74, .42), (.5, .42, .5, .02), (.3, .26, .14, .06), (.7, .26, .86, .06)],
    '百': [(.04, .94, .96, .94), (.5, .94, .4, .72)] + kasten(.2, .04, .8, .72) + [(.2, .38, .8, .38)],
    '花': [(.04, .86, .96, .86), (.3, .98, .3, .74), (.7, .98, .7, .74), (.34, .68, .12, .36), (.24, .52, .24, .02), (.86, .62, .5, .38), (.56, .7, .56, .08), (.56, .08, .92, .08), (.92, .08, .92, .24)],
    '福': [(.2, .98, .2, .86), (.06, .8, .36, .8), (.36, .8, .1, .46), (.22, .6, .22, .02), (.3, .5, .4, .4), (.5, .94, .94, .94)] + kasten(.56, .66, .88, .84) + kasten(.48, .04, .96, .52) + [(.48, .28, .96, .28), (.72, .52, .72, .04)],
}

# Hangul: Buchstaben als Striche, zu Silben gesetzt (Anlaut, Selbstlaut, Auslaut)
def _ring(cx=.5, cy=.5, rx=.4, ry=.4, n=6):
    p = [(cx + rx * math.cos(2 * math.pi * (i + .5) / n), cy + ry * math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]
    return [(*p[i], *p[(i + 1) % n]) for i in range(n)]


JAMO = {
    'g': [(.1, .9, .9, .9), (.9, .9, .9, .1)], 'n': [(.1, .9, .1, .1), (.1, .1, .9, .1)], 'd': [(.9, .9, .1, .9), (.1, .9, .1, .1), (.1, .1, .9, .1)],
    'r': [(.1, .9, .9, .9), (.9, .9, .9, .5), (.9, .5, .1, .5), (.1, .5, .1, .1), (.1, .1, .9, .1)], 'm': kasten(.1, .1, .9, .9),
    'b': [(.1, .95, .1, .1), (.9, .95, .9, .1), (.1, .55, .9, .55), (.1, .1, .9, .1)], 's': [(.5, .95, .08, .08), (.5, .7, .92, .08)],
    'ng': _ring(), 'j': [(.1, .9, .9, .9), (.5, .9, .08, .08), (.5, .6, .92, .08)], 'ch': [(.35, 1.0, .65, 1.0), (.1, .8, .9, .8), (.5, .8, .08, .05), (.5, .5, .92, .05)],
    'k': [(.1, .9, .9, .9), (.9, .9, .9, .1), (.1, .5, .9, .5)], 't': [(.9, .9, .1, .9), (.1, .9, .1, .1), (.1, .1, .9, .1), (.1, .5, .85, .5)],
    'p': [(.05, .9, .95, .9), (.05, .1, .95, .1), (.3, .9, .3, .1), (.7, .9, .7, .1)], 'h': [(.35, 1.0, .65, 1.0), (.08, .78, .92, .78)] + _ring(.5, .32, .34, .3),
}
SENK = {'i': [(.5, 1, .5, 0)], 'a': [(.35, 1, .35, 0), (.35, .5, .95, .5)], 'eo': [(.7, 1, .7, 0), (.05, .5, .7, .5)], 'ae': [(.3, 1, .3, 0), (.3, .5, .75, .5), (.8, 1, .8, 0)],
        'e': [(.5, .95, .5, .05), (.0, .5, .5, .5), (.9, 1, .9, 0)], 'ya': [(.35, 1, .35, 0), (.35, .66, .95, .66), (.35, .36, .95, .36)], 'yeo': [(.7, 1, .7, 0), (.05, .66, .7, .66), (.05, .36, .7, .36)]}
WAAG = {'o': [(0, .2, 1, .2), (.5, .2, .5, .95)], 'u': [(0, .8, 1, .8), (.5, .8, .5, .05)], 'eu': [(0, .5, 1, .5)], 'yo': [(0, .2, 1, .2), (.33, .2, .33, .95), (.67, .2, .67, .95)]}


def silbe(an, selbst, aus=None):
    """Striche einer Hangul-Silbe im Feld 0..1"""
    def in_feld(st, x0, y0, x1, y1):
        return [(x0 + p * (x1 - x0), y0 + q * (y1 - y0), x0 + r * (x1 - x0), y0 + s * (y1 - y0)) for p, q, r, s in st]
    u = .44 if aus else .0
    if selbst in SENK:
        st = in_feld(JAMO[an], .04, u + .08 * (1 - u), .56, .96) + in_feld(SENK[selbst], .62, u + .02, .98, 1.)
    else:
        st = in_feld(JAMO[an], .16, u + (1 - u) * .46, .84, .98) + in_feld(WAAG[selbst], .04, u + .02, .96, u + (1 - u) * .42)
    if aus:
        st += in_feld(JAMO[aus], .16, .0, .84, .36)
    return st


for _n, _s in {'식': ('s', 'i', 'g'), '당': ('d', 'a', 'ng'), '약': ('ng', 'ya', 'g'), '국': ('g', 'u', 'g'), '마': ('m', 'a'), '트': ('t', 'eu'), '커': ('k', 'eo'), '피': ('p', 'i'), '분': ('b', 'u', 'n'),
               '미': ('m', 'i'), '용': ('ng', 'yo', 'ng'), '실': ('s', 'i', 'r'), '노': ('n', 'o'), '래': ('r', 'ae'), '방': ('b', 'a', 'ng'), '세': ('s', 'e'), '탁': ('t', 'a', 'g'), '부': ('b', 'u'), '동': ('d', 'o', 'ng'),
               '산': ('s', 'a', 'n'), '고': ('g', 'o'), '기': ('g', 'i'), '서': ('s', 'eo'), '점': ('j', 'eo', 'm'), '안': ('ng', 'a', 'n'), '경': ('g', 'yeo', 'ng'), '차': ('ch', 'a'), '집': ('j', 'i', 'b')}.items():
    ZEICHEN[_n] = silbe(*_s)


def schriftbild(pfad, w, h, zeilen, rahmen=0., ppm=220):
    """Malt Zeichen als Maske in ein Bild von w x h Metern. zeilen: [(Zeichen, Mitte x, Mitte y, Zeichenhöhe, senkrecht, Kanal)], Kanal 0 = Hauptschrift (Rot), 1 = zweite Farbe (Grün).
    rahmen: Breite einer Randlinie in Metern (Kanal 1)"""
    W, H = max(8, int(w * ppm)), max(8, int(h * ppm))
    bild = np.zeros((H, W, 3), np.float32)

    def strich(kanal, x0, y0, x1, y1, d):
        a0, a1 = max(0, int((min(x0, x1) - d) * ppm)), min(W, int((max(x0, x1) + d) * ppm) + 2)
        b0, b1 = max(0, int((min(y0, y1) - d) * ppm)), min(H, int((max(y0, y1) + d) * ppm) + 2)
        if a1 <= a0 or b1 <= b0:
            return
        yy, xx = np.mgrid[b0:b1, a0:a1]
        X, Y = (xx + .5) / ppm, (yy + .5) / ppm
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy or 1e-9), 0, 1)
        m = np.clip((d / 2 - np.hypot(X - x0 - t * dx, Y - y0 - t * dy)) * ppm + .5, 0, 1)
        bild[b0:b1, a0:a1, kanal] = np.maximum(bild[b0:b1, a0:a1, kanal], m)
    for text, cx, cy, gh, senk, kanal in zeilen:
        n, s = len(text), 1.12
        for i, z in enumerate(text):
            ox = cx - gh / 2 if senk else cx - (n * s - (s - 1)) * gh / 2 + i * s * gh
            oy = cy + (n / 2 - i - 1) * gh * s + gh * (s - 1) / 2 if senk else cy - gh / 2
            for x0, y0, x1, y1 in ZEICHEN[z]:
                strich(kanal, ox + x0 * gh, oy + y0 * gh, ox + x1 * gh, oy + y1 * gh, gh * .105)
    if rahmen:
        r = rahmen * 2.2
        for x0, y0, x1, y1 in kasten(r, r, w - r, h - r):
            strich(1, x0, y0, x1, y1, rahmen)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    schreibe(pfad, bild)
    return pfad


def schildstoff(K, name, feld, grund, farbe, zeilen, farbe2=None, rahmen=0., seite=False, tint=None, rau=.5, schmutz=.5, streifen=.35, dichte=.75):
    """Stoff für ein Schild: Grundfarbe, darauf die Schrift aus einem eigens gemalten Maskenbild. feld = (x0, y0, x1, y1) des Schilds im Teil;
    seite: das Schild steht quer zur Wand (dann zählt z statt x), die Schrift ist von beiden Seiten richtig herum zu lesen"""
    x0, y0, x1, y1 = feld
    pfad = schriftbild(os.path.join(os.path.dirname(os.path.abspath(K.aus)), 'schrift', K.name + '_' + name + '.png'), x1 - x0, y1 - y0, zeilen, rahmen)
    k = K._neu(name, tint, dichte)
    if seite:
        g = k.n('ShaderNodeNewGeometry')
        sx = k.n('ShaderNodeSeparateXYZ')
        k.setze(sx.inputs[0], g.outputs['Normal'])
        ub = k.math('DIVIDE', k.math('SUBTRACT', k.z, x0), x1 - x0)
        u = k.plus(ub, k.mal(k.math('GREATER_THAN', sx.outputs[0], 0.), k.math('SUBTRACT', 1., k.mal(ub, 2.))))
    else:
        u = k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), x1 - x0)
    v = k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), y1 - y0)
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    t.image = bpy.data.images.load(pfad, check_existing=False)
    t.image.colorspace_settings.name = 'Non-Color'
    k.setze(t.inputs[0], k.vek(u, v, 0.))
    m = k.n('ShaderNodeSeparateColor')
    k.setze(m.inputs[0], t.outputs[0])
    c = k.mix(m.outputs[0], k.mix(m.outputs[1], grund, farbe2 or farbe), farbe)
    c, r, nrm = K._altern(k, c, rau, schmutz, .08, streifen, 0, (.10, .085, .07), .003, 0, None)
    k.fertig(c, r, nrm)
    return name


def tuch(b, o, e, stuecke, d=.0):
    """Wäsche an einer Stange: o = Punkt auf der Stange, e = Richtung der Stange (waagerecht). stuecke: [(Abstand, Art, Material)], Art: hemd, hose, laken"""
    def r(u0, v0, u1, v1, m):
        p = [tuple(o[k] + e[k] * u + (v if k == 1 else 0) for k in range(3)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        b.viereck(*p, m)
        b.viereck(*p[::-1], m)
    for u, art, m in stuecke:
        if art == 'hemd':
            r(u - .33, -.22, u + .33, -.02, m)
            r(u - .21, -.66, u + .21, -.22, m)
        elif art == 'hose':
            r(u - .2, -.2, u + .2, -.02, m)
            r(u - .2, -.82, u - .03, -.2, m)
            r(u + .03, -.82, u + .2, -.2, m)
        else:
            r(u - .34, -.9, u + .34, -.01, m)


def kaefig(b, x0, x1, y0, y1, t, mat, nx=7, d=.014, mitte=True, seiten=1):
    """Vorgebautes Fenstergitter: Stäbe vorn, oben und unten ein Rahmen, der an die Wand zurückläuft"""
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        b.stab((x, y0, t), (x, y1, t), d, mat)
    for y in [y0, y1] + ([(y0 + y1) / 2] if mitte else []):
        b.stab((x0, y, t + d), (x1, y, t + d), d * 1.3, mat)
        for x in (x0, x1):
            b.stab((x, y, 0), (x, y, t), d * 1.3, mat)
    for i in range(seiten):
        z = t * (i + 1) / (seiten + 1)
        for x in (x0, x1):
            b.stab((x, y0, z), (x, y1, z), d, mat)


def klima(b, x, y, z0=0., w=.78, h=.54, t=.27, gestell=True):
    """Außengerät einer Klimaanlage auf zwei Winkeln: heller Kasten, vorn das dunkle runde Lüftergitter"""
    zb = z0 + (.07 if gestell else 0)
    b.quader(x - w / 2, y, zb, x + w / 2, y + h, zb + t, 'klima', ohne='h')
    cx, cy, r, zf = x - w * .14, y + h / 2, h * .40, zb + t + .006
    b.flaeche([(cx + r * math.cos(i * math.pi / 6), cy + r * math.sin(i * math.pi / 6), zf) for i in range(12)], 'dunkel')
    b.flaeche([(cx + .05 * math.cos(i * math.pi / 3), cy + .05 * math.sin(i * math.pi / 3), zf + .004) for i in range(6)], 'klima')
    for i in range(3):
        wq(b, x + w * .31, y + h * (.24 + i * .2), x + w * .45, y + h * (.3 + i * .2), zf, 'dunkel')
    if gestell:
        for s in (-1, 1):
            b.quader(x + s * w * .36 - .015, y - .035, z0, x + s * w * .36 + .015, y, zb + t, 'eisen', ohne='h')


def pflanze(b, x, y, z, s=1.):
    """Topfpflanze: Tontopf, darüber ein Busch"""
    b.dreh([(.07 * s, .0), (.095 * s, .15 * s), (.0, .15 * s)], x, z, 5, 'ton', y0=y)
    b.dreh([(.0, .1 * s), (.15 * s, .2 * s), (.2 * s, .36 * s), (.1 * s, .56 * s), (.0, .6 * s)], x, z, 5, 'blatt', y0=y)


def stoff(K, name, farbe, streifen=None):
    """Wäschestück: Farbe mit weichen senkrechten Falten, auf Wunsch mit Querstreifen in einer zweiten Farbe"""
    k = K._neu(name, None, .5)
    f = k.rauschen(6, 2, sx=1, sy=.1, versatz=len(K.mats) * 1.7)
    c = k.mix(0., farbe, farbe)
    if streifen:
        c = k.mix(k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, .09)), .5, .56), c, streifen)
    hell = k.spanne(f, .25, .75, .62, 1.06)
    k.fertig(k.farbmal(c, k.vek(hell, hell, hell)), .88, k.relief(f, .8, .03))
    return name


def roh(K, pfad, je=7):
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
    sc.cycles.samples = 40
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = -1.1
    sc.render.image_settings.file_format = 'PNG'
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    teile = list(K.teile)
    seite = 0
    while teile:
        gruppe, x, hoch = [], 0., 0.
        while teile and (len(gruppe) < je and x < 24 or not gruppe):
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
            print('  %-18s %5.2f x %5.2f x %5.2f  %s' % (b.name, hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], b.rolle))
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


def mische(ziel, neu):
    for k, v in neu.items():
        if isinstance(v, dict) and isinstance(ziel.get(k), dict):
            mische(ziel[k], v)
        else:
            ziel[k] = v


def schluss(K, spielarten=None, selbst=None):
    """Backen und schreiben oder nur roh ansehen. spielarten: {Name: (Regeln zum Hineinmischen, {Teilname: Felder oder None = weglassen})}:
    weitere Bausätze aus denselben Teilen und Bildern, nur mit eigenen Regeln (eigene JSON-Datei, das GLB wird kopiert).
    selbst: dasselbe für den Bausatz selbst (Teile weglassen, die nur eine Spielart braucht)"""
    import json, shutil
    bild = a[2] if len(a) > 2 else None
    if os.environ.get('OSTASIEN_ROH') == '2':   # nur bauen und zählen: findet Fehler im Skript in Sekunden
        print('Probe %s: %d Teile, %d Flächen, %d Stoffe' % (K.name, len(K.teile), sum(len(b.f) for b in K.teile), len(K.mats)))
        return
    if ROH:
        roh(K, bild or os.path.join(a[1], 'roh.png'))
        return
    K.fertig(bild.replace('.png', '-%s.png' % K.name) if bild else None)
    pfad = os.path.join(K.aus, K.name + '.json')
    grund = json.load(open(pfad, encoding='utf-8'))
    for name, (regeln, teile) in list((spielarten or {}).items()) + ([(K.name, selbst)] if selbst else []):
        js = json.loads(json.dumps(grund))
        js['name'] = name
        mische(js['regeln'], regeln)
        js['teile'] = [dict(t, **(teile.get(t['name']) or {})) for t in js['teile'] if teile.get(t['name'], {}) is not None]
        json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        if name != K.name:
            shutil.copyfile(os.path.join(K.aus, K.name + '.glb'), os.path.join(K.aus, name + '.glb'))
        print('Spielart', name, len(js['teile']), 'Teile')


# ---------- Gitterwerk, bemalte Balken, Ziegelreihen: gemalte Bilder und kleine Körper für die alten Häuser ----------
def _strich(bild, ppm, kanal, x0, y0, x1, y1, d, wert=1.):
    H, W = bild.shape[:2]
    a0, a1 = max(0, int((min(x0, x1) - d) * ppm)), min(W, int((max(x0, x1) + d) * ppm) + 2)
    b0, b1 = max(0, int((min(y0, y1) - d) * ppm)), min(H, int((max(y0, y1) + d) * ppm) + 2)
    if a1 <= a0 or b1 <= b0:
        return
    yy, xx = np.mgrid[b0:b1, a0:a1]
    X, Y = (xx + .5) / ppm, (yy + .5) / ppm
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy or 1e-9), 0, 1)
    m = np.clip((d / 2 - np.hypot(X - x0 - t * dx, Y - y0 - t * dy)) * ppm + .5, 0, 1) * wert
    bild[b0:b1, a0:a1, kanal] = np.maximum(bild[b0:b1, a0:a1, kanal], m)


def g_feld(x0, y0, x1, y1, nx, ny):
    """Gitter aus geraden Sprossen samt Rahmen"""
    return kasten(x0, y0, x1, y1) + [(x0 + (x1 - x0) * i / nx, y0, x0 + (x1 - x0) * i / nx, y1) for i in range(1, nx)] + [(x0, y0 + (y1 - y0) * j / ny, x1, y0 + (y1 - y0) * j / ny) for j in range(1, ny)]


def g_bubu(x0, y0, x1, y1, ringe=3):
    """Chinesisches Stufenmuster (bubujin): ineinander liegende Rahmen, mit kurzen Stegen versetzt verbunden, innen ein Kreuzfeld"""
    s, e = kasten(x0, y0, x1, y1), min(x1 - x0, y1 - y0) / (ringe * 2 + 1.2)
    for k in range(1, ringe + 1):
        a, b, c, d = x0 + e * k, y0 + e * k, x1 - e * k, y1 - e * k
        s += kasten(a, b, c, d)
        for f in ((.28, .72) if k % 2 else (.5,)):
            xm, ym = a + (c - a) * f, b + (d - b) * f
            s += [(xm, b - e, xm, b), (xm, d, xm, d + e), (a - e, ym, a, ym), (c, ym, c + e, ym)]
    a, b, c, d = x0 + e * ringe, y0 + e * ringe, x1 - e * ringe, y1 - e * ringe
    if d - b > c - a:
        s += [(a, b + (d - b) * f, c, b + (d - b) * f) for f in (.33, .67)]
    else:
        s += [(a + (c - a) * f, b, a + (c - a) * f, d) for f in (.33, .67)]
    return s


def g_tti(x0, y0, x1, y1, nv, baender=((.1, 4), (.5, 6), (.9, 4)), ab=.045):
    """Koreanisches Bandgitter (ttisal): dichte senkrechte Stäbe, oben, in der Mitte und unten je ein Bündel waagerechter"""
    s = kasten(x0, y0, x1, y1) + [(x0 + (x1 - x0) * i / nv, y0, x0 + (x1 - x0) * i / nv, y1) for i in range(1, nv)]
    for f, n in baender:
        for j in range(n):
            y = y0 + (y1 - y0) * f + (j - (n - 1) / 2) * ab
            s.append((x0, y, x1, y))
    return s


def g_yong(x0, y0, x1, y1):
    """Koreanisches Fenstergitter (yongjasal): zwei waagerechte Stäbe außen, ein senkrechter in der Mitte dazwischen"""
    h = y1 - y0
    return kasten(x0, y0, x1, y1) + [(x0, y0 + h * .3, x1, y0 + h * .3), (x0, y0 + h * .7, x1, y0 + h * .7), ((x0 + x1) / 2, y0 + h * .3, (x0 + x1) / 2, y0 + h * .7)]


def g_muenze(x0, y0, x1, y1, n):
    """Ziegelgitter aus Kreisbögen (Münzmuster) für durchbrochene Mauerfenster"""
    s, r = [], (x1 - x0) / n / 2
    m = max(1, round((y1 - y0) / (2 * r)))
    for i in range(n + 1):
        for j in range(m + 1):
            cx, cy = x0 + 2 * r * i, y0 + (y1 - y0) * j / m
            for q in range(8):
                t0, t1 = math.pi * q / 4, math.pi * (q + 1) / 4
                s.append((cx + r * math.cos(t0), cy + r * math.sin(t0), cx + r * math.cos(t1), cy + r * math.sin(t1)))
    return s


def maskenbild(pfad, w, h, striche, d, flaechen=(), rillen=(), ppm=240):
    """Malt Holzwerk als Maske: Rot = Holz (Striche der Dicke d und gefüllte Flächen (x0, y0, x1, y1)), Grün = Rillen im Holz"""
    W, H = max(8, int(w * ppm)), max(8, int(h * ppm))
    bild = np.zeros((H, W, 3), np.float32)
    for x0, y0, x1, y1 in flaechen:
        bild[max(0, int(y0 * ppm)):int(y1 * ppm), max(0, int(x0 * ppm)):int(x1 * ppm), 0] = 1
    for s in striche:
        _strich(bild, ppm, 0, s[0], s[1], s[2], s[3], s[4] if len(s) > 4 else d)
    for x0, y0, x1, y1 in rillen:
        _strich(bild, ppm, 1, x0, y0, x1, y1, .014)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    schreibe(pfad, bild)
    return pfad


def _bildknoten(K, k, pfad, feld, daten, seite=False):
    x0, y0, x1, y1 = feld
    u = k.math('DIVIDE', k.math('SUBTRACT', k.z if seite else k.x, x0), x1 - x0)
    v = k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), y1 - y0)
    t = k.n('ShaderNodeTexImage', extension='EXTEND')
    t.image = bpy.data.images.load(pfad, check_existing=False)
    if daten:
        t.image.colorspace_settings.name = 'Non-Color'
    k.setze(t.inputs[0], k.vek(u, v, 0.))
    return t.outputs[0]


def gitterstoff(K, name, feld, striche, d=.03, flaechen=(), rillen=(), grund='glas', holz=None, tint='akzent', schmutz=.5, dichte=1., tex='Wood051'):
    """Stoff für ein ganzes Fenster oder eine Türwand aus Gitterwerk: das Holz kommt aus einem eigens gemalten Bild (Striche im Feld, Ursprung links unten),
    dahinter dunkles Glas oder helles Papier. Mit tint bekommt das Holz die Akzentfarbe des Hauses (das dunkle Glas bleibt dunkel)."""
    x0, y0, x1, y1 = feld
    pfad = maskenbild(os.path.join(os.path.dirname(os.path.abspath(K.aus)), 'schrift', K.name + '_' + name + '.png'), x1 - x0, y1 - y0, striche, d, flaechen, rillen)
    k = K._neu(name, tint, dichte)
    m = k.n('ShaderNodeSeparateColor')
    k.setze(m.inputs[0], _bildknoten(K, k, pfad, feld, True))
    ma = k.bild(K._tex(tex, 'color'), .8)
    mi = K._mittel(tex)
    hz = k.farbmal(ma, tuple(float((.62 if tint else 1.) / max(x, .02)) for x in mi))
    if holz:
        hz = k.farbmal(hz, holz)
    if grund == 'papier':
        g = k.mix(k.spanne(k.rauschen(2.2, 3, versatz=4.4), .3, .8), (.78, .74, .64), (.62, .56, .44))
        rg = .9
    else:
        g = k.mix(k.spanne(k.rauschen(1.2, 2, versatz=2.2), .3, .8), (.012, .018, .02), (.05, .06, .06))
        rg = .12
    c = k.mix(m.outputs[0], g, hz)
    c = k.mix(k.mal(m.outputs[1], .55), c, (.01, .01, .01))
    r = k.spanne(m.outputs[0], 0, 1, rg, .62)
    c, r, nrm = K._altern(k, c, r, schmutz, .1, .25, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', m.outputs[0], k.mal(m.outputs[1], .4)), 1., .02, nrm))
    return name


def balkenbild(pfad, w, h, ppm=220):
    """Malt einen bunt gefassten Balken (Xuanzi-Malerei): an den Enden grüne und blaue Felder mit Wirbelblumen, in der Mitte ein langes Feld, alles golden gesäumt"""
    W, H = int(w * ppm), int(h * ppm)
    yy, xx = np.mgrid[0:H, 0:W]
    X, Y = (xx + .5) / ppm, (yy + .5) / ppm
    blau, gruen, gold, weiss, rot, schwarz = [np.array(c, np.float32) for c in ((.02, .09, .36), (.02, .25, .13), (.72, .48, .08), (.80, .80, .74), (.42, .03, .025), (.02, .02, .025))]
    xm, yc = np.minimum(X, w - X), np.abs(Y - h / 2)
    b = np.zeros((H, W, 3), np.float32) + gruen
    e1, e2, e3 = .16, .16 + h * .16, w * .31   # Endfeld, Trennband, Beginn des Mittelfelds
    b[xm < e1] = blau
    spitze = e3 + (yc / (h / 2)) * h * .5   # das Mittelfeld läuft an beiden Enden spitz zu
    mitte = (xm > spitze) & (yc < h * .34)
    b[mitte] = blau
    # Wirbelblumen zwischen Endfeld und Mittelfeld
    r0 = h * .40
    for cx in np.arange(e2 + r0 + .02, e3 - r0 * .2, r0 * 2.05):
        rr = np.hypot(xm - cx, Y - h / 2)
        b[rr < r0] = blau
        b[rr < r0 * .72] = gruen
        b[rr < r0 * .45] = blau
        b[rr < r0 * .2] = gold
        for rk in (r0, r0 * .72, r0 * .45):
            b[np.abs(rr - rk) < .007] = weiss
        w8 = np.abs(((np.arctan2(Y - h / 2, xm - cx) / (math.pi / 4)) % 1.) - .5)
        b[(rr > r0 * .72) & (rr < r0) & (w8 > .44)] = weiss
    # goldene Linien: Ränder, Bänder, Saum des Mittelfelds
    linie = (Y < .018) | (Y > h - .018) | (np.abs(xm - e1) < .012) | (np.abs(xm - e2) < .012) | (xm < .012)
    linie |= (np.abs(xm - spitze) < .014) & (yc < h * .34) | (np.abs(yc - h * .34) < .011) & (xm > spitze)
    b[(xm > e1) & (xm < e2)] = blau * .55
    b[linie] = gold
    b[(np.abs(yc - h * .22) < .006) & (xm > spitze + .08)] = weiss
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    schreibe(pfad, nach_srgb(b))
    return pfad


def bildstoff(K, name, feld, pfad, rau=.45, schmutz=.45, dichte=1.):
    """Stoff aus einem fertig gemalten Farbbild, im Feld (x0, y0, x1, y1) des Teils aufgespannt"""
    k = K._neu(name, None, dichte)
    c, r, nrm = K._altern(k, _bildknoten(K, k, pfad, feld, False), rau, schmutz, .1, .3, 0, (.10, .085, .07), .003, 0, None)
    k.fertig(c, r, nrm)
    return name


def graufoto(K, name, tex, breite, hell, schmutz=.6, moos=0., relief=1.2, dichte=.7, farbe=(1., 1., 1.02)):
    """Foto ganz entfärbt und auf eine mittlere Helligkeit gestellt (graue Dachziegel aus dem Foto roter Mönch-und-Nonne-Ziegel)"""
    k = K._neu(name, None, dichte)
    g = k.grau(k.bild(K._tex(tex, 'color'), breite))
    m = float(np.dot(K._mittel(tex)[:3], (.2126, .7152, .0722)))
    c = k.farbmal(k.vek(g, g, g), tuple(hell / max(m, .02) * f for f in farbe))
    c, r, nrm = K._altern(k, c, .8, schmutz, .12, .2, moos, (.10, .085, .07), 0, 0, None)
    pd = K._tex(tex, 'disp')
    if pd and relief:
        nrm = k.relief(k.grau(k.bild(pd, breite, True)), relief, .012, nrm)
    k.fertig(c, r, nrm)
    return name


def viertel(b, kante, seite, r, y0, y1, mat, n=3, z=0.):
    """Viertel einer runden Säule am Feldrand (zwei Felder nebeneinander ergeben die halbe Säule); zur Feldkante hin geschlossen. seite: +1 = Säule am linken Rand.
    Im Bild liegt alles als ein Stück und dreimal so breit wie in echt: schmale Streifen nehmen sonst aus der Ferne die Farbe ihrer Nachbarn an"""
    p = [(kante + seite * r * math.sin(math.pi / 2 * i / n), z + r * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    o, t, h = b._insel(), 0., y1 - y0
    for (xa, za), (xb, zb) in list(zip(p, p[1:])) + [((kante, z), (kante, z + r))]:
        l = math.hypot(xb - xa, zb - za) * 3
        q, uv = [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], [(o + t, 0), (o + t + l, 0), (o + t + l, h), (o + t, h)]
        b.viereck(*(q if seite > 0 else q[::-1]), mat, uv if seite > 0 else uv[::-1])
        t += l


def rinne(b, x, p0, p1, r, mat, n=3, stirn=None, insel=None):
    """Halber Rundziegel über der Linie p0 -> p1 (je (y, z), p0 vorn an der Traufe), stirn: Stoff der runden Scheibe vorn"""
    (y0, z0), (y1, z1) = p0, p1
    l = math.hypot(y1 - y0, z1 - z0)
    ny, nz = -(z1 - z0) / l, (y1 - y0) / l
    P = [[(x - r * math.cos(math.pi * i / n), y + r * math.sin(math.pi * i / n) * ny, z + r * math.sin(math.pi * i / n) * nz) for i in range(n + 1)] for y, z in (p0, p1)]
    for i in range(n):   # mit insel: alle Rundziegel eines Teils teilen sich einen Platz im Bild, dreimal so breit (schmale Streifen nehmen sonst fremde Farben an)
        ua, ub = (0, 0) if insel is None else (insel + 4 + 3 * math.pi * r * i / n, insel + 4 + 3 * math.pi * r * (i + 1) / n)
        b.viereck(P[0][i], P[0][i + 1], P[1][i + 1], P[1][i], mat, None if insel is None else [(ua, 0), (ub, 0), (ub, l), (ua, l)])
    if stirn:   # alle Stirnscheiben einer Traufe liegen im Bild auf demselben, dreimal so großen Fleck: winzige Inseln nehmen aus der Ferne fremde Farben an
        b.flaeche(P[0][::-1], stirn, None if insel is None else [(insel - 3 * r * math.cos(math.pi * i / n), 3 * r * math.sin(math.pi * i / n)) for i in range(n + 1)][::-1])


def rundholz(b, x, p0, p1, r, mat, n=5, stirn=None):
    """Rundes Holz (Sparren) von p0 nach p1 (je (y, z), p0 vorn), vorn mit einer Stirnscheibe"""
    (y0, z0), (y1, z1) = p0, p1
    l = math.hypot(y1 - y0, z1 - z0)
    ny, nz = -(z1 - z0) / l, (y1 - y0) / l
    P = [[(x - r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n) * ny, z + r * math.sin(2 * math.pi * i / n) * nz) for i in range(n)] for y, z in (p0, p1)]
    for i in range(n):
        b.viereck(P[0][i], P[0][(i + 1) % n], P[1][(i + 1) % n], P[1][i], mat)
    b.flaeche(P[0][::-1], stirn or mat)


def sparren(b, x, w, hh, z0, z1, tan, ab, mat, stirn=None):
    """Sparren unter dem Dachüberstand: schräger Balken von der Wand (z0) bis vor die Traufe (z1), Oberkante ab unter der Dachfläche"""
    yt = lambda z: -z * tan - ab
    xa, xb = x - w / 2, x + w / 2
    b.viereck((xb, yt(z1) - hh, z1), (xb, yt(z0) - hh, z0), (xb, yt(z0), z0), (xb, yt(z1), z1), mat)
    b.viereck((xa, yt(z1), z1), (xa, yt(z0), z0), (xa, yt(z0) - hh, z0), (xa, yt(z1) - hh, z1), mat)
    b.viereck((xa, yt(z0) - hh, z0), (xb, yt(z0) - hh, z0), (xb, yt(z1) - hh, z1), (xa, yt(z1) - hh, z1), mat)
    wq(b, xa, yt(z1) - hh, xb, yt(z1), z1, stirn or mat)


def traufe(b, x0, x1, ue, tan, ziegel, stirn, holz=None, sparr=.24, ab=.2, r=.06, lang=.34, yo=.04, rund=False, brett='holz', hoch=.085):
    """Traufe eines Ziegeldachs: vorn die Reihe der Rundziegel mit runden Stirnscheiben, dazwischen Tropfziegel, darunter Traufbrett und Sparren.
    Die Dachfläche selbst zeichnet die Seite: sie endet ue vor der Wand, yo - ue * tan über der Mauerkrone."""
    ye = yo - ue * tan
    n = max(1, round((x1 - x0) / ab))
    o = b._insel()
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        rinne(b, x, (ye + .012, ue + .03), (ye + .012 + lang * tan, ue + .03 - lang), r, ziegel, stirn=stirn, insel=o)
        xl = x0 + (x1 - x0) * i / n
        b.flaeche([(xl - .05, ye + .01, ue + .025), (xl, ye - .075, ue + .03), (xl + .05, ye + .01, ue + .025)], stirn, [(o + 1.85, .255), (o + 2., 0), (o + 2.15, .255)])
    wq(b, x0, ye - .05, x1, ye + .012, ue + .02, ziegel)
    dq(b, x0, x1, ye - .05, ue - .08, ue + .02, brett, -1)
    if holz:
        m = max(1, round((x1 - x0) / sparr))
        for i in range(m):
            x = x0 + (x1 - x0) * (i + .5) / m
            if rund:
                rundholz(b, x, (ye - .055 - hoch / 2, ue - .06), (yo - .05 - hoch / 2, 0.), hoch / 2, holz, stirn=rund)
            else:
                sparren(b, x, hoch * .85, hoch, .0, ue - .06, tan, .05 - yo, holz)
        b.viereck((x0, yo - .045, 0), (x1, yo - .045, 0), (x1, ye - .048, ue - .08), (x0, ye - .048, ue - .08), brett)   # Schalung über den Sparren, von unten gesehen
        b.viereck((x1, yo - .045, 0), (x0, yo - .045, 0), (x0, ye - .048, ue - .08), (x1, ye - .048, ue - .08), brett)


def laterne(b, x, y, z, s=1., mat='laterne', gold='gold'):
    """Rote Papierlaterne, hängt an (x, y, z) herab"""
    b.dreh([(.0, -.5 * s), (.06 * s, -.5 * s), (.07 * s, -.46 * s), (.17 * s, -.4 * s), (.22 * s, -.28 * s), (.17 * s, -.16 * s), (.07 * s, -.1 * s), (.06 * s, -.06 * s), (.0, -.06 * s)], x, z, 8, mat, y0=y)
    b.stab((x, y - .06 * s, z), (x, y, z), .012, 'eisen')
    for q in (((x - .035 * s, y - .72 * s, z), (x + .035 * s, y - .72 * s, z), (x + .035 * s, y - .5 * s, z), (x - .035 * s, y - .5 * s, z)), ((x, y - .72 * s, z + .035 * s), (x, y - .72 * s, z - .035 * s), (x, y - .5 * s, z - .035 * s), (x, y - .5 * s, z + .035 * s))):
        b.viereck(*q, gold)
        b.viereck(*q[::-1], gold)


# ====================================================================== Wohnblöcke und Straßenzeilen (China, Taiwan, Hongkong; Korea)
SCHILDFARBEN = [((.03, .15, .08), (.88, .88, .84), (.85, .66, .15)), ((.84, .84, .80), (.58, .035, .03), (.05, .12, .40)), ((.48, .028, .022), (.88, .68, .08), (.88, .68, .08)),
                ((.03, .085, .28), (.88, .88, .84), (.88, .88, .84)), ((.82, .58, .04), (.50, .03, .03), (.06, .06, .06)), ((.80, .80, .76), (.04, .10, .34), (.55, .04, .03))]


def modern(name, land):
    K = Bausatz(name, a[0], a[1])
    kor = land == 'kr'
    WORT = (['식', '당'], ['약', '국'], ['분', '식'], ['미', '용', '실'], ['세', '탁'], ['부', '동', '산'], ['커', '피'], ['마', '트'], ['노', '래', '방'], ['서', '점'], ['안', '경'], ['고', '기']) if kor else \
        (['日', '用', '品'], ['文', '具'], ['水', '果'], ['五', '金'], ['牛', '肉'], ['茶'], ['米'], ['花'], ['木', '工'], ['百', '品'], ['古', '品'], ['生', '果'])
    # ---------- Stoffe ----------
    if kor:
        K.foto('fliese', 'Bricks101', 2.0, tint='wand', hell=.92, schmutz=.5, var=.08, streifen=.5, relief=.7, kante=.003, dichte=.7)
    else:
        K.foto('fliese', 'Tiles133A', 1.0, tint='wand', hell=.95, schmutz=.45, var=.07, streifen=.75, relief=.7, kante=.003, dichte=.75, rau_fest=.6)
    K.foto('beton', 'Concrete036', 2.0, schmutz=.8, var=.12, streifen=.7, relief=.6, kante=.006, dichte=.55, farbe=(1.25, 1.22, 1.18))
    K.foto('huette', 'Concrete036', 2.0, tint='wand', hell=.9, schmutz=.7, var=.12, streifen=.8, relief=.5, kante=.006, dichte=.22)
    K.foto('granit', 'Granite002B', 1.0, schmutz=.85, var=.1, streifen=.5, moos=.35, relief=.4, kante=.004, dichte=.6, farbe=(.62, .62, .64))
    K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.26, schmutz=.5, var=.1, streifen=.5, relief=1.4, kante=0, dichte=.6, rau_fest=.5)
    K.foto('rolltor_f', 'painted_metal_shutter', 2.0, tint='akzent', hell=.6, schmutz=.5, var=.1, streifen=.5, relief=1.4, kante=0, dichte=.6, rau_fest=.5)
    K.foto('welle', 'worn_corrugated_iron', 1.8, hell=.5, farbe=(.55, .85, 1.1), schmutz=.5, var=.1, streifen=.3, relief=1.2, kante=0, dichte=.6)
    K.farbton('tuer', (.62, .62, .62), rau=.5, tint='akzent', schmutz=.7, var=.16, dichte=.8)
    K.farbton('alu', (.80, .81, .80) if kor else (.56, .58, .59), rau=.4, schmutz=.55, var=.06, dichte=.7)
    K.glas('glas', vorhang=.5, farbe=(.035, .05, .06) if kor else (.025, .10, .10))
    K.glas('glas_b', vorhang=.35, farbe=(.03, .045, .05) if kor else (.025, .06, .13))
    K.eisen('eisen', rost=.55)
    K.farbton('stahl', (.66, .68, .70), rau=.25, schmutz=.3, var=.05, dichte=.5)
    K.farbton('klima', (.78, .78, .74), rau=.5, schmutz=.8, var=.1, dichte=.7)
    K.farbton('pvc', (.70, .52, .05) if kor else (.70, .70, .66), rau=.55, schmutz=.8, var=.12, dichte=.4)   # in Korea laufen gelbe Gasrohre die Wand hinauf
    K.farbton('dunkel', (.025, .025, .03), rau=.6, schmutz=0, var=0, dichte=.4)
    K.farbton('innen', (.20, .19, .17), rau=.9, schmutz=.6, var=.15, dichte=.35)
    K.farbton('weiss', (.85, .85, .82), rau=.8, schmutz=.3, var=.05, dichte=.5)
    K.farbton('rot', (.55, .045, .04), rau=.6, schmutz=.35, var=.08, dichte=.5)
    K.farbton('blau', (.06, .16, .42), rau=.7, schmutz=.3, var=.08, dichte=.5)
    K.farbton('gelb', (.80, .56, .05), rau=.6, schmutz=.3, var=.08, dichte=.5)
    K.farbton('bambus', (.42, .34, .16), rau=.6, schmutz=.4, var=.2, dichte=.4)
    K.farbton('markise', (.72, .72, .72), rau=.6, tint='akzent', schmutz=.5, var=.1, dichte=.5)
    stoff(K, 't_weiss', (.80, .80, .77))
    stoff(K, 't_rot', (.46, .09, .08))
    stoff(K, 't_blau', (.10, .16, .32))
    stoff(K, 't_rosa', (.62, .40, .40), (.72, .66, .60))
    stoff(K, 't_grau', (.30, .31, .33), (.12, .13, .15))
    K.farbton('ton', (.40, .18, .09), rau=.9, schmutz=.4, dichte=.4)
    K.farbton('blatt', (.045, .12, .03), rau=.8, schmutz=.3, var=.45, dichte=.4)
    k = K._neu('ware', None, .5)   # Regal voller Waren: bunte Schachteln in Reihen, im Halbdunkel des Ladens
    zx, zy = k.math('FLOOR', k.math('DIVIDE', k.plus(k.x, k.mal(k.z, .7)), .13)), k.math('FLOOR', k.math('DIVIDE', k.y, .36))
    wn = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(wn.inputs['Vector'], k.vek(zx, zy, 0.))
    fuge = k.math('MINIMUM', k.spanne(k.math('FRACT', k.math('DIVIDE', k.plus(k.x, k.mal(k.z, .7)), .13)), .0, .14), k.spanne(k.math('FRACT', k.math('DIVIDE', k.y, .36)), .0, .3))
    k.fertig(k.farbmal(k.mix(.78, wn.outputs['Color'], (.40, .34, .26)), k.vek(*[k.mal(fuge, .30)] * 3)), .7)
    k = K._neu('roehren', None, .6)   # Sonnenkollektor: dunkle Glasröhren vor blankem Blech
    saege = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .085)), .5))
    k.fertig(k.mix(k.spanne(saege, .16, .22), (.015, .02, .04), (.55, .57, .6)), k.spanne(saege, .16, .22, .12, .35), k.relief(saege, 1., .05))

    # ---------- Fenster ----------
    FW, FH = 1.5, 1.45

    def fenster(b, W=FW, H=FH, glas='glas', rahmen='alu', kaempfer=True, bank=True):
        L = bogen('gerade', -W / 2, W / 2, 0, H)
        b.zug([(.04, 0), (.04, .008), (0, .008), (0, -.12)], L, 'fliese')
        b.fenster(L, .12, rahmen, glas, nx=2, ny=1, rb=.045, sb=.03, rt=.05)
        if kaempfer:
            b.quader(-W / 2, H * .72 - .02, -.15, W / 2, H * .72 + .02, -.115, rahmen, ohne='hlr')
        if bank:
            b.profil([(0, -.06), (.05, -.06), (.065, -.045), (.065, -.004), (0, .014)], -W / 2 - .05, W / 2 + .05, 'granit' if kor else 'beton', enden=True)
        return L

    L = bogen('gerade', -FW / 2, FW / 2, 0, FH)
    b = K.teil('og_a', 'og', loch=L, sitz=.92, gewicht=5, familie='fenster')
    fenster(b)
    b = K.teil('og_gitter', 'og', loch=L, sitz=.92, gewicht=2.5, familie='fenster')   # vorgebautes Gitter aus Edelstahl, darin Töpfe
    fenster(b)
    kaefig(b, -FW / 2 - .06, FW / 2 + .06, -.1, FH + .05, .34, 'stahl', nx=6)
    pflanze(b, -.4, -.09, .18)
    pflanze(b, .35, -.09, .2, .8)
    b = K.teil('og_waesche', 'og', loch=L, sitz=.92, gewicht=1.5, familie='fenster')   # zwei Stangen aus dem Fenster, Wäsche quer zur Wand
    fenster(b)
    for x, st in ((-.45, [(.45, 'hemd', 't_weiss'), (1.1, 'hose', 't_blau')]), (.4, [(.5, 'laken', 't_rot'), (1.2, 'hemd', 't_rosa')])):
        b.stab((x, -.02, 0), (x, -.02, 1.55), .03, 'stahl')
        tuch(b, (x, -.035, 0), (0, 0, 1), st)

    # Altbau in Taiwan und Hongkong: eiserne Käfige vor dem Fenster, Vordach aus Wellblech, Fenstergeräte
    KW, KH = 1.35, 1.3
    LK = bogen('gerade', -KW / 2, KW / 2, 0, KH)
    b = K.teil('og_kaefig', 'og', loch=LK, sitz=1.0, gewicht=3, familie='kaefig')
    fenster(b, KW, KH, kaempfer=False)
    kaefig(b, -KW / 2 - .1, KW / 2 + .1, -.12, KH + .08, .52, 'eisen', nx=6, d=.016, seiten=1)
    dq(b, -KW / 2 - .1, KW / 2 + .1, -.115, 0, .52, 'eisen', beide=True)
    b.viereck((-KW / 2 - .16, KH + .12, .62), (KW / 2 + .16, KH + .12, .62), (KW / 2 + .16, KH + .3, 0), (-KW / 2 - .16, KH + .3, 0), 'welle')
    b.viereck((KW / 2 + .16, KH + .12, .62), (-KW / 2 - .16, KH + .12, .62), (-KW / 2 - .16, KH + .3, 0), (KW / 2 + .16, KH + .3, 0), 'welle')
    pflanze(b, -.45, -.1, .3)
    pflanze(b, .1, -.1, .33, 1.2)
    b = K.teil('og_kaefig_b', 'og', loch=LK, sitz=1.0, gewicht=2.5, familie='kaefig')   # Käfig mit Wäsche
    fenster(b, KW, KH, glas='glas_b', kaempfer=False)
    kaefig(b, -KW / 2 - .1, KW / 2 + .1, -.12, KH + .08, .52, 'eisen', nx=6, d=.016, seiten=1)
    b.stab((-KW / 2 - .1, KH - .12, .4), (KW / 2 + .1, KH - .12, .4), .025, 'stahl')
    tuch(b, (0, KH - .135, .4), (1, 0, 0), [(-.38, 'hemd', 't_weiss'), (.3, 'hose', 't_blau')])
    b = K.teil('og_markise', 'og', loch=LK, sitz=1.0, gewicht=2.5, familie='kaefig')   # Blechvordach über dem Fenster, Klimagerät im Fenster, Wäschegestell darunter
    fenster(b, KW, KH, kaempfer=False)
    b.viereck((-KW / 2 - .2, KH + .05, .7), (KW / 2 + .2, KH + .05, .7), (KW / 2 + .2, KH + .32, 0), (-KW / 2 - .2, KH + .32, 0), 'markise')
    b.viereck((KW / 2 + .2, KH + .05, .7), (-KW / 2 - .2, KH + .05, .7), (-KW / 2 - .2, KH + .32, 0), (KW / 2 + .2, KH + .32, 0), 'markise')
    for x in (-KW / 2 - .18, KW / 2 + .18):
        b.stab((x, KH + .04, 0), (x, KH + .04, .7), .02, 'eisen')
    b.quader(.08, .02, -.1, .62, .42, .3, 'klima', ohne='h')
    wq(b, .12, .06, .58, .38, .305, 'dunkel')
    b.stab((-KW / 2 - .1, -.3, .0), (-KW / 2 - .1, -.3, .9), .03, 'stahl')
    b.stab((KW / 2 + .1, -.3, .0), (KW / 2 + .1, -.3, .9), .03, 'stahl')
    b.stab((-KW / 2 - .1, -.3, .88), (KW / 2 + .1, -.3, .88), .03, 'stahl')
    tuch(b, (0, -.315, .88), (1, 0, 0), [(-.4, 'laken', 't_weiss'), (.36, 'hemd', 't_rot')])

    # Durchlaufende Loggien: jedes Feld ganz Balkon (neuere Blöcke in China, Korea, Hongkong)
    LW, LH, LT = 3.2, 2.95, 1.15
    LL = bogen('gerade', -LW / 2 + .15, LW / 2 - .15, 1.05, LH - .16)

    def loggia(b, offen):
        x0, x1 = -LW / 2, LW / 2
        for xa, xb in ((x0, x0 + .15), (x1 - .15, x1)):
            wq(b, xa, 0, xb, LH, 0, 'fliese')
        wq(b, x0 + .15, 0, x1 - .15, 1.05, 0, 'fliese')
        wq(b, x0 + .15, LH - .16, x1 - .15, LH, 0, 'beton')
        b.quader(x0 + .15, 1.05, -.12, x1 - .15, 1.1, .03, 'beton', ohne='lru')
        t = LT if offen else .09
        sq(b, x0 + .15, 1.1, LH - .16, -t, 0, 'innen', 1)
        sq(b, x1 - .15, 1.1, LH - .16, -t, 0, 'innen', -1)
        dq(b, x0 + .15, x1 - .15, LH - .16, -t, 0, 'innen', -1)
        if offen:
            wq(b, x0 + .15, 1.1, x1 - .15, LH - .16, -t, 'innen')
            wq(b, -.2, 1.1, 1.25, LH - .5, -t + .01, 'glas')
            for x in (-.2, .52, 1.25):
                b.quader(x - .03, 1.1, -t + .01, x + .03, LH - .5, -t + .04, 'alu', ohne='hou')
            b.quader(-.2, LH - .53, -t + .01, 1.25, LH - .47, -t + .04, 'alu', ohne='hlr')
        else:
            wq(b, x0 + .15, 1.1, x1 - .15, LH - .16, -.09, 'glas')
            n = 4
            for i in range(n + 1):
                x = x0 + .15 + (LW - .3) * i / n
                b.quader(max(x0 + .15, x - .028), 1.1, -.09, min(x1 - .15, x + .028), LH - .16, -.04, 'alu', ohne='hou')
            b.quader(x0 + .15, LH - .62, -.09, x1 - .15, LH - .57, -.05, 'alu', ohne='hlr')

    b = K.teil('og_loggia', 'og', loch=LL, voll=1, breite=LW, gewicht=3, familie='loggia')   # offen: Wäsche an der Deckenstange
    loggia(b, True)
    b.stab((-LW / 2 + .15, LH - .42, -.4), (LW / 2 - .15, LH - .42, -.4), .025, 'stahl')
    tuch(b, (0, LH - .435, -.4), (1, 0, 0), [(-1.0, 'hemd', 't_weiss'), (-.25, 'hose', 't_blau'), (.45, 'hemd', 't_rot'), (1.05, 'laken', 't_rosa')])
    b = K.teil('og_loggia_b', 'og', loch=LL, voll=1, breite=LW, gewicht=4, familie='loggia')   # verglast
    loggia(b, False)
    b = K.teil('og_loggia_c', 'og', loch=LL, voll=1, breite=LW, gewicht=2, familie='loggia')   # verglast, draußen ein Wäschegestell und ein Klimagerät
    loggia(b, False)
    for x in (-.9, .9):
        b.stab((x, 1.0, 0), (x, 1.0, .85), .025, 'stahl')
    for z in (.3, .58, .84):
        b.stab((-.9, 1.0, z), (.9, 1.0, z), .02, 'stahl')
    tuch(b, (0, .99, .58), (1, 0, 0), [(-.5, 'hemd', 't_blau'), (.35, 'laken', 't_weiss')])
    klima(b, -1.05, .12)

    # Balkonachse: vorgesetzter Balkon, verglast oder vergittert
    BW, BT = 2.5, 1.15
    bx0, bx1 = -BW / 2, BW / 2
    b = K.teil('og_balkon', 'og', sitz=.02, gewicht=2.5, balkon=1)   # verglaster Balkon: Brüstung in der Wandfarbe, darüber Schiebefenster aus Aluminium
    b.quader(bx0, -.14, 0, bx1, 0, BT, 'beton', ohne='h')
    b.quader(bx0, 0, 0, bx1, 1.02, BT, 'fliese', ohne='hou')
    b.quader(bx0 - .012, 1.02, 0, bx1 + .012, 1.07, BT + .012, 'alu', ohne='hu')
    wq(b, bx0, 1.07, bx1, 2.42, BT - .03, 'glas')
    sq(b, bx0 + .03, 1.07, 2.42, 0, BT, 'glas', -1)
    sq(b, bx1 - .03, 1.07, 2.42, 0, BT, 'glas_b', 1)
    for i in range(4):
        x = bx0 + .025 + (BW - .05) * i / 3
        b.quader(x - .025, 1.07, BT - .05, x + .025, 2.42, BT, 'alu', ohne='hou')
    b.quader(bx0, 1.95, BT - .04, bx1, 2.0, BT - .005, 'alu', ohne='hlr')
    for x, o in ((bx0, 'rou'), (bx1 - .05, 'lou')):
        b.quader(x, 1.07, BT * .5 - .025, x + .05, 2.42, BT * .5 + .025, 'alu', ohne=o)
    b.quader(bx0 - .03, 2.42, 0, bx1 + .03, 2.5, BT + .03, 'beton', ohne='h')

    LB = bogen('gerade', -.9, .9, 0, 2.1)
    b = K.teil('og_balkon_b', 'og', loch=LB, sitz=.02, gewicht=2, balkon=1)   # offener Balkon im Edelstahlkäfig, Bambusstangen mit Wäsche weit hinaus
    b.zug([(.04, 0), (.04, .008), (0, .008), (0, -.12)], LB, 'fliese')
    b.fenster(LB, .12, 'alu', 'glas', nx=2, ny=1, rb=.05, rt=.05)
    b.quader(bx0, -.14, 0, bx1, 0, BT, 'beton', ohne='h')
    b.quader(bx0, 0, BT - .1, bx1, 1.0, BT, 'fliese', ohne='u')
    b.quader(bx0, 0, 0, bx0 + .1, 1.0, BT - .1, 'fliese', ohne='uhv')
    b.quader(bx1 - .1, 0, 0, bx1, 1.0, BT - .1, 'fliese', ohne='uhv')
    for i in range(11):
        x = bx0 + .05 + (BW - .1) * i / 10
        b.stab((x, 1.0, BT - .05), (x, 2.4, BT - .05), .014, 'stahl')
    for x in (bx0 + .05, bx1 - .05):
        for z in (BT * .33, BT * .66):
            b.stab((x, 1.0, z), (x, 2.4, z), .014, 'stahl')
        for y in (1.7, 2.4):
            b.stab((x, y, 0), (x, y, BT - .05), .018, 'stahl')
    for y in (1.7, 2.4):
        b.stab((bx0 + .05, y, BT - .035), (bx1 - .05, y, BT - .035), .018, 'stahl')
    b.viereck((bx0 - .05, 2.42, BT + .12), (bx1 + .05, 2.42, BT + .12), (bx1 + .05, 2.6, 0), (bx0 - .05, 2.6, 0), 'welle')
    b.viereck((bx1 + .05, 2.42, BT + .12), (bx0 - .05, 2.42, BT + .12), (bx0 - .05, 2.6, 0), (bx1 + .05, 2.6, 0), 'welle')
    for x, st in ((-.75, [(.42, 'hemd', 't_weiss')]), (.0, [(.45, 'hose', 't_blau')]), (.75, [(.5, 'hemd', 't_rot')])):
        b.stab((x, 1.12, BT - .1), (x, 1.12, BT + 1.05), .028, 'bambus')
        tuch(b, (x, 1.105, BT), (0, 0, 1), st)

    # ---------- Erdgeschoss: Läden über die ganze Feldbreite, darüber das Schild ----------
    SW, SH, SO = 3.3, 3.6, 2.68
    LS = bogen('gerade', -SW / 2 + .18, SW / 2 - .18, 0, SO)
    xa, xb = -SW / 2 + .18, SW / 2 - .18
    nr = [0]

    def schild(text, w, h, gross, senk=False, seite=False, neben=True):
        """Legt den Stoff für ein Schild an: Farben reihum, Schrift mittig, am Rand eine Linie und klein eine zweite Zeile"""
        g, f, f2 = SCHILDFARBEN[nr[0] % len(SCHILDFARBEN)]
        nr[0] += 1
        zeilen = [(text, w / 2, h / 2, gross, senk, 0)]
        if neben and not senk and w > 2.5:
            zeilen += [([text[-1], text[0]], .3, h / 2, .2, True, 1), ([text[0]] * 1, w - .3, h / 2, .24, True, 1)]
        return 'schild%d' % nr[0], g, f, f2, zeilen

    def laden(b, tief, text):
        x0, x1 = -SW / 2, SW / 2
        for xl, xr in ((x0, x0 + .18), (x1 - .18, x1)):
            wq(b, xl, 0, xr, SH, 0, 'fliese')
        wq(b, x0 + .18, SH - .1, x1 - .18, SH, 0, 'fliese')
        sq(b, xa, 0, SO, -tief, 0, 'fliese' if tief < .3 else 'innen', 1)
        sq(b, xb, 0, SO, -tief, 0, 'fliese' if tief < .3 else 'innen', -1)
        n, g, f, f2, z = schild(text, SW - .1, SH - .1 - SO, .56)
        schildstoff(K, n, (x0 + .05, SO, x1 - .05, SH - .1), g, f, z, f2, rahmen=.022)
        schildkasten(b, x0 + .05, SO, 0, x1 - .05, SH - .1, .15, n)

    def rolltor(b, mat):
        wq(b, xa, 0, xb, SO - .22, -.1, mat)
        b.quader(xa, SO - .22, -.1, xb, SO, .0, 'alu', ohne='hlro')
        b.quader(xa, 0, -.1, xb, .07, -.06, 'alu', ohne='hlru')
        for x in (xa, xb - .05):
            b.quader(x, .07, -.1, x + .05, SO - .22, -.05, 'alu', ohne='hou')

    def glasfront(b, tuer, plakat):
        wq(b, xa, 0, xb, SO, -.14, 'glas_b')
        wq(b, (xa + .05) if tuer > 0 else .1, .45, tuer - .5 if tuer > 0 else xb - .05, 1.5, -.135, 'ware')
        for x in (xa + .025, tuer - .47, tuer + .47, xb - .025):
            b.quader(x - .03, 0, -.14, x + .03, SO, -.09, 'alu', ohne='hou')
        for y, h in ((0, .12), (2.12, .06), (SO - .06, .06)):
            b.quader(xa, y, -.14, xb, y + h, -.095, 'alu', ohne='hlr')
        b.quader(tuer - .02, .12, -.14, tuer + .02, 2.12, -.09, 'alu', ohne='hou')
        for x in (tuer - .07, tuer + .07):
            b.stab((x, .9, -.07), (x, 1.3, -.07), .025, 'stahl')
        if plakat:
            wq(b, plakat - .28, 1.1, plakat + .28, 1.9, -.132, 'gelb')
            wq(b, plakat - .2, 1.55, plakat + .2, 1.8, -.129, 'rot')

    b = K.teil('eg_laden_zu', 'eg', art='laden', loch=LS, voll=1, breite=SW, gewicht=3, boden=1)   # Rolltor unten
    laden(b, .1, WORT[0])
    rolltor(b, 'rolltor')
    b = K.teil('eg_laden_glas', 'eg', art='laden', loch=LS, voll=1, breite=SW, gewicht=3, boden=1)   # Glasfront mit Tür, Auslage dahinter, Leuchtkasten
    laden(b, .14, WORT[1])
    glasfront(b, .0, .95)
    b = K.teil('eg_laden_offen', 'eg', art='laden', loch=LS, voll=1, breite=SW, gewicht=3, boden=1)   # offen: Regale, Kisten vor der Tür, bunte Hocker
    T = 1.5
    laden(b, T, WORT[2])
    wq(b, xa, 0, xb, SO, -T, 'ware')
    sq(b, xa + .01, .3, 2.2, -T, -.25, 'ware', 1)
    dq(b, xa, xb, SO, -T, 0, 'innen', -1)
    dq(b, xa, xb, 0.01, -T, 0, 'beton', 1)
    b.quader(xa, SO - .26, -.14, xb, SO, .0, 'alu', ohne='hlro')
    b.quader(xa + .15, 0, -.75, xa + 1.5, .78, .25, 'innen', ohne='hu')
    dq(b, xa + .17, xa + 1.48, .785, -.73, .23, 'ware', 1)
    b.quader(.5, 0, -.9, 1.3, .5, -.2, 'weiss', ohne='hu')
    dq(b, .52, 1.28, .505, -.88, -.22, 'ware', 1)
    for x, z, m in ((.35, .3, 'rot'), (.9, .45, 'blau')):
        b.quader(x - .13, .38, z - .13, x + .13, .43, z + .13, m)
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            b.stab((x + sx * .11, 0, z + sz * .11), (x + sx * .11, .38, z + sz * .11), .03, m)
    b = K.teil('eg_laden_glas_b', 'eg', art='laden', loch=LS, voll=1, breite=SW, gewicht=2.5, boden=1)   # Glasfront, Tür links, Markise
    laden(b, .14, WORT[4])
    glasfront(b, -.75, 0)
    b.viereck((xa, SO - .5, .95), (xb, SO - .5, .95), (xb, SO, .16), (xa, SO, .16), 'markise')
    b.viereck((xb, SO - .5, .95), (xa, SO - .5, .95), (xa, SO, .16), (xb, SO, .16), 'markise')
    b.viereck((xa, SO - .68, .95), (xb, SO - .68, .95), (xb, SO - .5, .95), (xa, SO - .5, .95), 'markise')
    b.viereck((xb, SO - .68, .95), (xa, SO - .68, .95), (xa, SO - .5, .95), (xb, SO - .5, .95), 'markise')

    # Hauseingang: Stahltür, Oberlicht mit Gitter, Vordach aus Beton
    WT, HT = 1.25, 2.25
    LD = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.14, gewicht=1, boden=1)
    b.zug([(.12, 0), (.12, .02), (0, .02), (0, -.16)], LD, 'granit')
    b.scheibe([(-WT / 2, 0), (WT / 2, 0), (WT / 2, HT - .42), (-WT / 2, HT - .42)], -.14, 'tuer')
    b.scheibe([(-WT / 2, HT - .42), (WT / 2, HT - .42), (WT / 2, HT), (-WT / 2, HT)], -.15, 'glas')
    b.quader(-WT / 2, HT - .45, -.15, WT / 2, HT - .39, -.11, 'tuer', ohne='hlr')
    for i in range(7):
        x = -WT / 2 + WT * (i + .5) / 7
        b.stab((x, HT - .39, -.12), (x, HT, -.12), .014, 'eisen')
    for x0, x1 in ((-WT / 2 + .07, .12), (.27, WT / 2 - .07)):
        for y0, y1 in ((.12, .85), (.98, HT - .55)):
            b.quader(x0, y0, -.14, x1, y1, -.125, 'tuer', ohne='h')
    b.stab((.1, .95, -.11), (.1, 1.2, -.11), .025, 'stahl')
    b.quader(-WT / 2 - .2, -.14, 0, WT / 2 + .2, 0, .34, 'beton', ohne='hu')
    b.quader(-.86, HT + .22, 0, .86, HT + .32, .8, 'beton', ohne='h')
    wq(b, WT / 2 + .16, 1.75, WT / 2 + .16 + .1, 1.93, .012, 'blau')

    WG, HG = 1.1, 1.0
    LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
    b = K.teil('eg_fenster', 'eg', art='fenster', loch=LG, sitz=1.55, gewicht=1.2)
    fenster(b, WG, HG, kaempfer=False)
    b.gitter(-WG / 2, 0, WG / 2, HG, .0, 8, 3, 'eisen', d=.014)

    # Laubengang (Taiwan, Südchina): Pfeiler und Sturz in der alten Wandflucht, am Sturz das Ladenschild
    AW, AH, AO, AT, PW = 3.3, 3.6, 2.92, .5, .28
    LA = bogen('gerade', -AW / 2 + PW, AW / 2 - PW, 0, AO)
    for i, text in enumerate((WORT[5], WORT[8], WORT[3])):
        b = K.teil('arkade_' + 'abc'[i], 'arkade', loch=LA, breite=AW, gewicht=3, boden=1)
        x0, x1 = -AW / 2, AW / 2
        for xl, xr, nach in ((x0, x0 + PW, 1), (x1 - PW, x1, -1)):
            wq(b, xl, 0, xr, AO, 0, 'fliese')
            sq(b, xr if nach > 0 else xl, 0, AO, -AT, 0, 'fliese', nach)
            b.viereck((xr, 0, -AT), (xl, 0, -AT), (xl, AO, -AT), (xr, AO, -AT), 'fliese')
        wq(b, x0, AO, x1, AH, 0, 'fliese')
        dq(b, x0 + PW, x1 - PW, AO, -AT, 0, 'beton', -1)
        b.viereck((x1, AO, -AT), (x0, AO, -AT), (x0, AH, -AT), (x1, AH, -AT), 'fliese')
        if text:
            n, g, f, f2, z = schild(text, AW - .3, AH - AO - .1, .44)
            schildstoff(K, n, (x0 + .15, AO + .04, x1 - .15, AH - .06), g, f, z, f2, rahmen=.02)
            schildkasten(b, x0 + .15, AO + .04, 0, x1 - .15, AH - .06, .12, n)
        else:
            wq(b, -.5, AO + .14, .5, AH - .16, .008, 'blau')

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=2.0)   # Kante der Dachplatte, fleckig vom ablaufenden Wasser
    b.profil([(0, -.18), (.2, -.18), (.24, -.14), (.24, -.02), (.2, 0), (0, 0)], 0, 2.0, 'beton')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # dunkler Steinsockel
    b.profil([(0, 0), (.025, 0), (.025, .72), (.012, .75), (0, .75)], 0, 2.0, 'granit')
    b = K.teil('band', 'band', breite=2.0)   # Betonvordach über den Läden
    b.profil([(0, -.05), (.5, -.03), (.55, .0), (.55, .08), (0, .1)], 0, 2.0, 'beton')

    # ---------- Dach ----------
    b = K.teil('dach_tank', 'dach', art='tank', nur='flach', gewicht=2.5)   # Wassertank auf Stahlgestell
    for sx in (-.42, .42):
        for sz in (-.42, .42):
            b.stab((sx, -.2, sz), (sx, .9, sz), .06, 'eisen')
    b.quader(-.56, .86, -.56, .56, .92, .56, 'eisen')
    b.dreh([(.0, .92), (.5, .92), (.55, .97), (.55, 2.15), (.5, 2.24), (.2, 2.38), (.0, 2.4)], 0, 0, 9, 'gelb' if kor else 'stahl')
    if not kor:
        for y in (1.3, 1.75):
            b.dreh([(.56, y), (.57, y + .03), (.56, y + .06)], 0, 0, 9, 'stahl')
    b = K.teil('dach_solar', 'dach', art='solar', nur='flach', gewicht=1.2 if kor else 2.5)   # Warmwasser vom Dach: schräge Glasröhren, oben der Speicher
    b.viereck((-.85, .25, .7), (.85, .25, .7), (.85, 1.35, -.55), (-.85, 1.35, -.55), 'roehren')
    b.viereck((.85, .24, .7), (-.85, .24, .7), (-.85, 1.34, -.55), (.85, 1.34, -.55), 'stahl')
    b.profil([(-.62 + .24 * math.sin(t), 1.5 - .24 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 9)], -1.0, 1.0, 'stahl', enden=True)
    for x in (-.8, .8):
        b.stab((x, -.2, -.6), (x, 1.3, -.6), .04, 'eisen')
        b.stab((x, -.2, .68), (x, .25, .68), .04, 'eisen')
    b = K.teil('dach_huette', 'dach', art='aufgang', nur='flach', gewicht=1.5)   # Treppenaufgang aufs Dach mit Blechdach
    b.quader(-1.5, -.2, -1.3, 1.5, 2.3, 1.3, 'huette', ohne='uo')
    b.viereck((-1.7, 2.22, 1.6), (1.7, 2.22, 1.6), (1.7, 2.72, -1.5), (-1.7, 2.72, -1.5), 'welle')
    b.viereck((1.7, 2.21, 1.6), (-1.7, 2.21, 1.6), (-1.7, 2.71, -1.5), (1.7, 2.71, -1.5), 'welle')
    wq(b, -.45, 0, .45, 1.95, 1.305, 'tuer')
    b.flaeche([(1.5, 2.3, 1.3), (1.5, 2.3, -1.3), (1.5, 2.68, -1.3)], 'huette')
    b.flaeche([(-1.5, 2.3, -1.3), (-1.5, 2.3, 1.3), (-1.5, 2.68, -1.3)], 'huette')
    b.viereck((1.5, 2.3, -1.3), (-1.5, 2.3, -1.3), (-1.5, 2.68, -1.3), (1.5, 2.68, -1.3), 'huette')

    # ---------- Anbauten ----------
    b = K.teil('anbau_klima', 'anbau', platz='grenze', hoehe=.3, anteil=.24, geschosse='og')   # Klimageräte in Reihen zwischen den Fenstern
    klima(b, 0, 0)
    b.stab((.46, .3, .03), (.46, 1.5, .03), .04, 'klima')
    b = K.teil('anbau_klima_f', 'anbau', platz='fenster', hoehe=-.74, anteil=.24, geschosse='og')   # Klimagerät unter der Fensterbank
    klima(b, .3, 0)
    b.stab((.72, .24, .03), (.72, .74, .03), .035, 'klima')
    b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.6)   # Fallrohr aus Kunststoff, wird auf die Wandhöhe gedehnt
    b.dreh([(.055, 0), (.055, 3.0)], 0, .09, 6, 'pvc')
    for y in (.5, 1.5, 2.5):
        b.quader(-.07, y, 0, .07, y + .03, .16, 'eisen', ohne='hou')
    n, g, f, f2, z = schild(WORT[6][:3] if len(WORT[6]) > 1 else WORT[10], .8, 2.3, .6, senk=True)
    schildstoff(K, n, (.25, 0, 1.05, 2.3), g, f, z, f2, rahmen=.02, seite=True)
    b = K.teil('anbau_schild', 'anbau', platz='grenze', hoehe=3.0, anteil=.3, geschosse='eg')   # Hochschild quer zur Straße
    schildkasten(b, -.07, .0, .25, .07, 2.3, 1.05, n, quer=True)
    for y in (.25, 2.05):
        b.stab((0, y, 0), (0, y, .25), .04, 'eisen')
    n, g, f, f2, z = schild(WORT[7][:1] if not kor else ['차'], .8, .8, .56, senk=True)
    schildstoff(K, n, (.2, 0, 1.0, .8), g, f, z, f2, rahmen=.02, seite=True)
    b = K.teil('anbau_leuchte', 'anbau', platz='grenze', hoehe=3.0, anteil=.14, geschosse='eg')   # kleiner Leuchtkasten mit einem Zeichen
    schildkasten(b, -.06, .0, .2, .06, .8, 1.0, n, quer=True)
    b.stab((0, .4, 0), (0, .4, .2), .04, 'eisen')
    n, g, f, f2, z = schild(WORT[11], 2.3, .66, .46, neben=False)
    schildstoff(K, n, (-1.15, 0, 1.15, .66), g, f, z, f2, rahmen=.02)
    b = K.teil('anbau_tafel', 'anbau', platz='mitte', hoehe=.12, anteil=.12 if kor else .04, geschosse='og', fern=1)   # Schild eines Geschäfts im Obergeschoss
    schildkasten(b, -1.15, 0, 0, 1.15, .66, .09, n)

    # ---------- Kachelbare Flächen und Regeln ----------
    kachel(K, 'beton', 'beton', 'Concrete036', 2.0)
    kachel(K, 'fliese', 'fliese', 'Tiles133A', 1.0, hell=.82)
    kachel(K, 'putz', 'putz', 'concrete_wall_001', 1.5, hell=.80)
    kachel(K, 'dach', 'flachgrau' if kor else 'flachdach', 'Concrete036', 3.0, hell=.6, grau=.7 if kor else 0, orm=True)
    weiss = ['#ebe9e2', '#ded7c6', '#e6d2c8', '#dbcba9', '#d3dad7', '#e4e1d4', '#d9c5b8', '#cdd6c6', '#f0ede6']
    bunt = ['#d9c4a0', '#cdb9a6', '#d6b7a8', '#b9c4b0', '#c8c2b4', '#e0d2b8', '#c4a48c', '#aebbc0']
    grau = ['#c9c5ba', '#d8d0bc', '#b9bdb8', '#d4c6b0', '#c2b8a8']
    if kor:
        kachel(K, 'backstein', 'backstein', 'Bricks101', 2.0, hell=.82)
        kachel(K, 'stein', 'stein', 'stone_tile_wall', 2.0, hell=.80)
        wand = {'kachel': 'backstein', 'abplatzen': 0, 'feucht': .55, 'algen': .15, 'flecken': .4, 'gewicht': 3, 'farben': ['#a8482f', '#9c4a36', '#b4553a', '#8f4a3a', '#c9b79a', '#b9a58c', '#9a8f84'], 'eg': 'stein', 'egAnteil': .6}
        waende = [{'name': 'fliese', 'kachel': 'fliese', 'mauer': 'beton', 'abplatzen': .15, 'feucht': .7, 'algen': .15, 'flecken': .4, 'gewicht': 1.5, 'farben': weiss, 'eg': 'stein', 'egAnteil': .4},
                  {'name': 'putz', 'kachel': 'putz', 'mauer': 'beton', 'abplatzen': .2, 'feucht': .8, 'algen': .25, 'flecken': .7, 'gewicht': 1, 'farben': grau},
                  {'name': 'stein', 'kachel': 'stein', 'nur': 'eg', 'feucht': .6, 'algen': .2, 'flecken': .4, 'farben': ['#c9c6bf', '#b5b2ac', '#d6d0c4', '#a9a49c']}]
    else:
        kachel(K, 'mosaik', 'mosaik', 'rounded_square_tiled_wall', 1.5, hell=.80)
        wand = {'kachel': 'fliese', 'mauer': 'beton', 'abplatzen': .22, 'feucht': .75, 'algen': .2, 'flecken': .45, 'gewicht': 3}
        waende = [{'name': 'mosaik', 'kachel': 'mosaik', 'mauer': 'beton', 'abplatzen': .25, 'feucht': .8, 'algen': .25, 'flecken': .5, 'gewicht': 1.4, 'farben': bunt},
                  {'name': 'putz', 'kachel': 'putz', 'mauer': 'beton', 'abplatzen': .3, 'feucht': .9, 'algen': .4, 'flecken': .9, 'gewicht': .8, 'farben': grau}]
    K.regeln = {
        'feld': [2.9, 3.6], 'geschoss': 2.95, 'erdgeschoss': 3.6, 'rand': .5, 'wand': wand, 'waende': waende,
        'farben': {'wand': weiss, 'akzent': ['#1d5a3a', '#8a1a14', '#1b3f7a', '#0f6a6a', '#a35a14', '#5c5f66', '#2f6f8f']},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farbe': '#4f8a62' if kor else '#aaa59c', 'kamine': 2.0, 'attika': 1.0},
        'haus': {'breite': [9, 16], 'traufsprung': 1.2}, 'brandwand': {'farbe': '#a39f96', 'art': 'putz'}, 'hof': {'fenster': .7},
        'balkon': .7, 'balkonGeschosse': list(range(1, 16)), 'edel': 0, 'band': .6, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .4, 'tueren': {'abstand': 14, 'mitte': .3, 'wand': 3.5},
    }
    ohne_arkade = {'arkade_' + c: None for c in 'abc'}
    if kor:
        schluss(K, selbst=({}, ohne_arkade))
    else:
        # Taiwan und Hongkong: Laubengänge, Mosaik und fleckiger Putz, mehr Käfige und Schilder, Blechhütten auf dem Dach statt Sonnenkollektoren
        tw = {'wand': dict(waende[0], gewicht=3), 'waende': [dict(wand, name='fliese', farben=weiss, gewicht=1.5), dict(waende[1], gewicht=2)], 'arkade': {'anteil': .75, 'tiefe': 2.8}, 'farben': {'wand': bunt},
              'haus': {'breite': [5, 10], 'traufsprung': 2.4}, 'balkon': .3, 'band': .2, 'symmetrie': .2}
        schluss(K, {'ostasien_taiwan': (tw, {'og_kaefig': {'gewicht': 6}, 'og_kaefig_b': {'gewicht': 5}, 'og_markise': {'gewicht': 5}, 'og_loggia_b': {'gewicht': 2}, 'og_loggia_c': {'gewicht': 1.5}, 'dach_solar': None,
                                                 'dach_huette': {'gewicht': 3}, 'anbau_schild': {'anteil': .5}, 'anbau_leuchte': {'anteil': .25}, 'anbau_tafel': {'anteil': .1}})}, selbst=({}, ohne_arkade))


# ====================================================================== Altstadt China: Hutong (Nordchina) und Jiangnan (weiße Wand, schwarzes Dach)
def dick(striche, d):
    return [tuple(s[:4]) + (d,) for s in striche]


def schieb(striche, dx, dy):
    return [(s[0] + dx, s[1] + dy, s[2] + dx, s[3] + dy) + tuple(s[4:]) for s in striche]


def schildkasten(b, x0, y0, z0, x1, y1, z1, mat, quer=False):
    """Kasten eines Schilds, als ein Stück abgewickelt (Kreuz), damit keine winzigen Inseln im Bild entstehen, die aus der Ferne fremde Farben annehmen.
    quer: das Schild steht quer zur Wand, die großen Flächen zeigen nach links und rechts"""
    o = b._insel()
    if quer:
        w, h, t = z1 - z0, y1 - y0, x1 - x0
        b.viereck((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), mat, [(o, 0), (o + w, 0), (o + w, h), (o, h)])
        b.viereck((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), mat, [(o - t, 0), (o, 0), (o, h), (o - t, h)])
        b.viereck((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), mat, [(o - t - w, 0), (o - t, 0), (o - t, h), (o - t - w, h)])
        b.viereck((x1, y1, z1), (x1, y1, z0), (x0, y1, z0), (x0, y1, z1), mat, [(o, h), (o + w, h), (o + w, h + t), (o, h + t)])
        b.viereck((x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), mat, [(o, -t), (o + w, -t), (o + w, 0), (o, 0)])
        return
    w, h, t = x1 - x0, y1 - y0, z1 - z0
    b.viereck((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), mat, [(o, 0), (o + w, 0), (o + w, h), (o, h)])
    b.viereck((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), mat, [(o, h), (o + w, h), (o + w, h + t), (o, h + t)])
    b.viereck((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), mat, [(o, -t), (o + w, -t), (o + w, 0), (o, 0)])
    b.viereck((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), mat, [(o + w, 0), (o + w + t, 0), (o + w + t, h), (o + w, h)])
    b.viereck((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), mat, [(o - t, 0), (o, 0), (o, h), (o - t, h)])


def alt(name):
    K = Bausatz(name, a[0], a[1])
    # ---------- Stoffe ----------
    K.foto('ziegel', 'brick_wall_08', 1.9, hell=.26, farbe=(.96, 1., 1.04), schmutz=.6, var=.1, streifen=.4, moos=.15, relief=1., kante=.004, dichte=.8)
    k = K._neu('gesims', None, .9)   # geschnitztes Ziegelgesims: zwischen zwei glatten Lagen eine Lage aus vorstehenden Köpfen
    c = k.farbmal(k.bild(K._tex('brick_wall_08', 'color'), 1.9), tuple(float(.26 / max(x, .02)) for x in K._mittel('brick_wall_08')))
    zahn = k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .125)), .5)), .2, .26), k.mal(k.math('GREATER_THAN', k.y, -.43), k.math('LESS_THAN', k.y, -.31)))
    c = k.farbmal(c, k.vek(*[k.spanne(zahn, 0, 1, 1., .22)] * 3))
    c, r, nrm = K._altern(k, c, .85, .6, .1, .5, 0, (.10, .085, .07), .003, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., zahn), 1., .03, nrm))
    K.foto('kalk', 'Plaster003', 2.0, tint='wand', hell=.9, schmutz=.6, var=.06, streifen=.9, moos=.3, relief=.6, kante=.004, dichte=.4)
    K.foto('stein', 'Granite002B', 1.0, schmutz=.85, var=.1, streifen=.4, moos=.3, relief=.4, kante=.006, dichte=.6, farbe=(.60, .60, .61))
    K.lack('holz', 'Wood051', .8, tint='akzent', hell=.62, schmutz=.55, abrieb=.35, dichte=.8)
    K.lack('bretter', 'Wood051', .8, tint='akzent', hell=.62, bretter=.21, schmutz=.6, abrieb=.45, dichte=.8)
    K.foto('holz_d', 'Wood051', .8, hell=.07, schmutz=.5, var=.12, streifen=.3, relief=.6, kante=.003, dichte=.6)
    K.foto('rot', 'PaintedWood006A', 1.0, hell=.17, farbe=(1.9, .34, .26), schmutz=.5, var=.1, streifen=.35, relief=.6, kante=.003, abrieb=.25, abriebfarbe=(.30, .14, .10), dichte=.8)
    graufoto(K, 'dachz', 'clay_roof_tiles_02', 2.5, .15, moos=.3)
    K.farbton('stirn', (.15, .155, .16), rau=.8, schmutz=.5, var=.15, dichte=.6)
    K.farbton('gold', (.72, .46, .08), rau=.35, schmutz=.45, var=.1, dichte=.6)
    K.farbton('bronze', (.30, .20, .07), rau=.4, schmutz=.5, var=.1, dichte=.6)
    K.farbton('zier', (.03, .20, .12), rau=.5, schmutz=.5, var=.1, dichte=.6)
    K.farbton('laterne', (.62, .035, .025), rau=.6, schmutz=.3, var=.1, dichte=.6)
    K.farbton('innen', (.05, .045, .04), rau=.9, schmutz=.3, var=.2, dichte=.3)
    K.farbton('korb', (.45, .33, .16), rau=.9, schmutz=.6, var=.2, dichte=.5)
    K.farbton('frucht', (.62, .22, .04), rau=.6, schmutz=.3, var=.45, dichte=.5)
    K.eisen('eisen', rost=.5)
    lack_schwarz, schild_gold, papier_rot = (.018, .02, .028), (.78, .52, .10), (.55, .035, .025)
    sb = os.path.join(os.path.dirname(os.path.abspath(K.aus)), 'schrift')

    BW, EH, OH, R0 = 3.2, 3.3, 3.0, .15
    xl, xr = -BW / 2, BW / 2
    voll = lambda H: [(xl + .03, 0), (xr - .03, 0), (xr - .03, H - .03), (xl + .03, H - .03)]

    def fluegel(x0, y0, x1, y1, muster):
        """Türflügel: unten Füllung, schmales Gurtfeld, oben Gitter. Gibt (Striche, Flächen, Rillen) zurück"""
        h = y1 - y0
        return (dick(kasten(x0, y0, x1, y1), .05) + dick(muster(x0, y0 + h * .46, x1, y1), .024) + dick(kasten(x0, y0 + h * .46, x1, y1), .045),
                [(x0, y0, x1, y0 + h * .36), (x0, y0 + h * .39, x1, y0 + h * .46)], kasten(x0 + .08, y0 + .08, x1 - .08, y0 + h * .36 - .07) + kasten(x0 + .08, y0 + h * .39 + .018, x1 - .08, y0 + h * .46 - .018))

    def halle(b, H, yb, balken, fuss=True):
        """Feld einer Halle: Viertelsäulen an den Feldrändern, darüber der bemalte Balken (Unterkante yb) mit Konsolen"""
        for kante, s in ((xl, 1), (xr, -1)):
            if fuss:
                viertel(b, kante, s, R0 + .06, 0, .18, 'stein', n=2)
                x0, x1 = (kante, kante + R0 + .06) if s > 0 else (kante - R0 - .06, kante)
                dq(b, x0, x1, .18, 0, R0 + .06, 'stein')
            viertel(b, kante, s, R0, .18 if fuss else 0, H, 'rot')
            x0 = kante + s * R0 * .55
            p = [(x0, yb - .36, .0), (x0 + s * .12, yb - .3, 0), (x0 + s * .52, yb - .05, 0), (x0 + s * .52, yb, 0), (x0, yb, 0)]
            b.flaeche(p if s > 0 else p[::-1], 'zier')
        b.quader(xl, yb, -.1, xr, yb + .42, .05, balken, ohne='hlro')
        dq(b, xl, xr, yb + .42, -.03, .05, 'rot')
        wq(b, xl, yb + .42, xr, H, -.03, 'rot')

    balkenbild(os.path.join(sb, name + '_balken.png'), BW, .42)

    # ---------- Erdgeschoss ----------
    # Ladenfront einer Halle: rote Säulen, bemalter Balken, vier Gittertüren, darüber Oberlichter; auf Wunsch die Tafel mit dem Namen
    def halle_eg(b, text, offen):
        yb = 2.74
        bildstoff(K, 'balken_' + b.name, (xl, yb, xr, yb + .42), os.path.join(sb, name + '_balken.png'))
        halle(b, EH, yb, 'balken_' + b.name)
        b.quader(xl, 0, -.14, xr, .13, .04, 'stein', ohne='hlr')
        w, y0, y1 = BW, .13, yb
        st, fl, ri = dick(kasten(.0, 2.22 - y0, w, y1 - y0), .06), [], []
        for i in range(4):
            x0 = .2 + (w - .4) * i / 4
            if offen and i in (1, 2):
                continue
            s, f, r = fluegel(x0, .0, x0 + (w - .4) / 4, 2.2 - y0, lambda *q: g_bubu(*q, ringe=2))
            st, fl, ri = st + s, fl + f, ri + r
        for i in range(3):
            x0 = .2 + (w - .4) * i / 3
            st += dick(g_feld(x0, 2.26 - y0, x0 + (w - .4) / 3, y1 - y0 - .03, 5, 2), .024)
        gitterstoff(K, 'gt_' + b.name, (xl, y0, xr, y1), st, flaechen=fl, rillen=ri)
        wq(b, xl, y0, xr, y1, -.1, 'gt_' + b.name)
        if text:
            schildstoff(K, 'tafel_' + b.name, (-.7, yb - .1, .7, yb + .46), lack_schwarz, schild_gold, [(text, .7, .28, .36, False, 0)], schild_gold, rahmen=.03, schmutz=.35)
            schildkasten(b, -.7, yb - .1, .05, .7, yb + .46, .12, 'tafel_' + b.name)
        if offen:
            b.quader(-.55, .13, -.75, .55, .95, -.2, 'holz_d', ohne='hu')
            for x in (-.3, .25):
                b.dreh([(.0, .95), (.17, .95), (.2, 1.1), (.0, 1.1)], x, -.48, 6, 'korb')
                b.dreh([(.0, 1.08), (.17, 1.1), (.1, 1.2), (.0, 1.22)], x, -.48, 6, 'frucht')
            for x in (-.95, .95):
                laterne(b, x, yb - .02, .22, .9)

    b = K.teil('eg_halle', 'eg', art='laden', loch=voll(EH), voll=1, breite=BW, gewicht=2, boden=1)
    halle_eg(b, None, False)
    b = K.teil('eg_halle_b', 'eg', art='laden', loch=voll(EH), voll=1, breite=BW, gewicht=2, boden=1)
    halle_eg(b, ['茶'], True)
    b = K.teil('eg_halle_c', 'eg', art='laden', loch=voll(EH), voll=1, breite=BW, gewicht=1.5, boden=1)
    halle_eg(b, ['古', '品'], False)

    # Holzladen (Jiangnan, alte Marktstraßen): Pfosten, links eingestellte Bretter, rechts offen mit Theke, oben Gitterband und Namenstafel
    def laden_holz(b, text, zu):
        for x0, x1, o in ((xl, xl + .11, 'hlou'), (xr - .11, xr, 'hrou')):
            b.quader(x0, 0, -.1, x1, EH, .05, 'holz', ohne=o)
        b.quader(xl, 0, -.14, xr, .12, .06, 'stein', ohne='hlr')
        b.quader(xl, 2.8, -.1, xr, 3.08, .06, 'holz', ohne='hlro')
        wq(b, xl, 3.08, xr, EH, -.04, 'bretter')
        w, y0, y1 = BW, .12, 2.8
        xo = w if zu else w * .52
        st, fl, ri = dick(kasten(.0, 2.26 - y0, w, y1 - y0), .06), [(.0, .0, xo, 2.24 - y0)], [(x, .0, x, 2.24 - y0) for x in np.arange(.11, xo, .235)]
        for i in range(4):
            x0 = .11 + (w - .22) * i / 4
            st += dick(g_feld(x0, 2.3 - y0, x0 + (w - .22) / 4, y1 - y0 - .03, 4, 2), .022)
        gitterstoff(K, 'gt_' + b.name, (xl, y0, xr, y1), st, flaechen=fl, rillen=ri)
        wq(b, xl, y0, xr, y1, -.1, 'gt_' + b.name)
        if not zu:
            b.quader(xl + xo + .1, .12, -.6, xr - .2, .92, -.02, 'holz_d', ohne='hu')
            for x in (xl + xo + .4, xl + xo + .95):
                b.dreh([(.0, .92), (.17, .92), (.2, 1.06), (.0, 1.06)], x, -.3, 6, 'korb')
                b.dreh([(.0, 1.04), (.17, 1.06), (.1, 1.16), (.0, 1.18)], x, -.3, 6, 'frucht')
        schildstoff(K, 'tafel_' + b.name, (-.6, 2.74, .6, 3.2), lack_schwarz, schild_gold, [(text, .6, .23, .3, False, 0)], schild_gold, rahmen=.025, schmutz=.35)
        schildkasten(b, -.6, 2.74, .06, .6, 3.2, .12, 'tafel_' + b.name)

    b = K.teil('eg_laden_holz', 'eg', art='laden', loch=voll(EH), voll=1, breite=BW, gewicht=2, boden=1)
    laden_holz(b, ['米'], False)
    b = K.teil('eg_laden_holz_b', 'eg', art='laden', loch=voll(EH), voll=1, breite=BW, gewicht=2, boden=1)
    laden_holz(b, ['木', '工'], True)

    # Großes Hoftor: zinnoberrote Flügel mit goldenen Nägeln und Löwenkopf-Klopfern, Ziegelgewände, Trommelsteine, Glücksspruch links und rechts
    TW, TH = 1.8, 2.5
    LT = bogen('gerade', -TW / 2, TW / 2, 0, TH)
    b = K.teil('eg_tor', 'eg', art='tuer', loch=LT, sitz=0, gewicht=2, boden=1)
    nagel = b._insel()
    b.zug([(.22, 0), (.22, .05), (0, .05), (0, -.42)], LT, 'ziegel')
    b.quader(-TW / 2, 0, -.46, TW / 2, .15, -.34, 'rot', ohne='hlr')
    b.quader(-TW / 2, 2.2, -.44, TW / 2, 2.34, -.3, 'rot', ohne='hlr')
    wq(b, -TW / 2, 2.34, TW / 2, TH, -.4, 'rot')
    for s in (-1, 1):
        x0, x1 = (-TW / 2, 0) if s < 0 else (0, TW / 2)
        wq(b, x0, .15, x1, 2.2, -.42, 'rot')
        for i in range(3):
            for j in range(4):
                cx, cy, r = s * (.2 + i * .27), .55 + j * .42 + (.0 if j < 2 else .12), .038
                P = [(cx - r, cy - r, -.42), (cx + r, cy - r, -.42), (cx + r, cy + r, -.42), (cx - r, cy + r, -.42)]
                for q in range(4):   # alle Nägel teilen sich ein Stück im Bild, groß genug, dass es auch aus der Ferne golden bleibt
                    b.flaeche([P[q], P[(q + 1) % 4], (cx, cy, -.385)], 'gold', [(nagel + q * .3, 0), (nagel + q * .3 + .28, 0), (nagel + q * .3 + .14, .28)])
        cx = s * .12
        b.flaeche([(cx + .08 * math.cos(t), 1.42 + .08 * math.sin(t), -.405) for t in np.linspace(0, 2 * math.pi, 7)[:-1]], 'bronze')
        wq(b, cx - .035, 1.26, cx + .035, 1.36, -.4, 'bronze')
        b.quader(s * .32 - .075, 2.2, -.3, s * .32 + .075, 2.34, -.2, 'zier', ohne='h')
        wq(b, s * .32 - .05, 2.225, s * .32 + .05, 2.315, -.196, 'gold')
        # Trommelstein: Sockelblock, darauf die liegende Trommel
        xa, xb = (s * (TW / 2 - .02), s * (TW / 2 + .22))
        xa, xb = min(xa, xb), max(xa, xb)
        b.quader(xa, 0, .05, xb, .32, .52, 'stein', ohne='hu')
        b.profil([(.29 + .19 * math.sin(t), .5 - .19 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 10)], xa + .02, xb - .02, 'stein', enden=True)
        b.flaeche([(xb - .02, .5 - .19 * math.cos(t), .29 + .19 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10)[:-1]], 'stein')
    for s, text in ((-1, ['山', '水', '生', '金']), (1, ['百', '花', '大', '福'])):
        x0 = s * (TW / 2 + .11) - .08
        n = 'spruch_' + ('l' if s < 0 else 'r')
        schildstoff(K, n, (x0, .75, x0 + .16, 2.1), papier_rot, (.02, .02, .02), [(text, .08, .675, .13, True, 0)], schmutz=.35, rau=.85)
        wq(b, x0, .75, x0 + .16, 2.1, .056, n)

    # Schlichte Haustür: zwei Bretterflügel im Steingewände, darauf das Glückszeichen auf rotem Papier
    DW, DH = 1.15, 2.2
    LD = bogen('gerade', -DW / 2, DW / 2, 0, DH)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.1, gewicht=3, boden=1)
    b.zug([(.14, 0), (.14, .03), (0, .03), (0, -.22)], LD, 'stein')
    b.scheibe(LD, -.22, 'bretter')
    b.quader(-DW / 2 - .2, -.1, 0, DW / 2 + .2, 0, .3, 'stein', ohne='hu')
    for s in (-1, 1):
        cx, cy, r = s * DW / 4, 1.5, .2
        n = 'fu_' + ('l' if s < 0 else 'r')
        schildstoff(K, n, (cx - r, cy - r, cx + r, cy + r), papier_rot, schild_gold if s < 0 else (.02, .02, .02), [(['福'], r, r, .2, False, 0)], schmutz=.3, rau=.85)
        b.flaeche([(cx, cy - r, -.212), (cx + r, cy, -.212), (cx, cy + r, -.212), (cx - r, cy, -.212)], n)
        wq(b, s * .07 - .02, 1.02, s * .07 + .02, 1.12, -.21, 'bronze')

    # Gitterfenster im Ziegelgewände; die Farbe des Holzes gibt das Haus vor (Dunkelrot, Grün, Braun)
    def gitterfenster(nam, rolle, W, H, sitz, muster, gewicht, **meta):
        L = bogen('gerade', -W / 2, W / 2, 0, H)
        b = K.teil(nam, rolle, loch=L, sitz=sitz, gewicht=gewicht, **meta)
        b.zug([(.1, 0), (.1, .025), (0, .025), (0, -.12)], L, 'ziegel')
        b.profil([(0, -.07), (.06, -.07), (.075, -.05), (.075, -.004), (0, .012)], -W / 2 - .12, W / 2 + .12, 'stein', enden=True)
        gitterstoff(K, 'gt_' + nam, (-W / 2, 0, W / 2, H), dick(kasten(0, 0, W, H), .09) + muster(W, H))
        b.scheibe(L, -.12, 'gt_' + nam)
        return b

    zwei = lambda m: (lambda W, H: dick(m(.03, .03, W / 2 - .012, H - .03) + m(W / 2 + .012, .03, W - .03, H - .03), .024) + dick([(W / 2, 0, W / 2, H)], .05))
    gitterfenster('og_gitter', 'og', 1.25, 1.45, .9, zwei(lambda *q: g_bubu(*q, ringe=2)), 3, familie='gitter')
    gitterfenster('og_gitter_b', 'og', 1.25, 1.45, .9, zwei(lambda *q: g_feld(*q, 3, 6)), 3, familie='gitter')
    gitterfenster('eg_fenster', 'eg', 1.0, 1.1, 1.45, zwei(lambda *q: g_feld(*q, 2, 4)), 3, art='fenster')

    # Kleine hohe Luke mit Eisenstäben: die Straßenwände der Höfe sind fast geschlossen
    b = K.teil('eg_luke', 'eg', art='fenster', loch=bogen('gerade', -.32, .32, 0, .45), sitz=2.2, gewicht=4)
    b.zug([(.08, 0), (.08, .02), (0, .02), (0, -.14)], bogen('gerade', -.32, .32, 0, .45), 'ziegel')
    gitterstoff(K, 'gt_luke', (-.32, 0, .32, .45), dick(g_feld(0, 0, .64, .45, 5, 1), .022), tint=None, holz=(.16, .15, .14), tex='Granite002B')
    wq(b, -.32, 0, .32, .45, -.14, 'gt_luke')

    # Zierfenster der weißen Mauern: achteckig, mit einem Gitter aus grauen Ziegeln
    RZ = .5
    LZ = [(RZ * math.sin(math.pi / 8 + math.pi / 4 * i), RZ - RZ * math.cos(math.pi / 8 + math.pi / 4 * i)) for i in range(8)]
    b = K.teil('eg_zier', 'eg', art='fenster', loch=LZ, sitz=1.3, gewicht=2)
    b.zug([(.09, 0), (.09, .03), (0, .03), (0, -.1)], LZ, 'ziegel')
    gitterstoff(K, 'gt_zier', (-RZ, 0, RZ, 2 * RZ), dick(g_muenze(0, 0, 2 * RZ, 2 * RZ, 4), .03), tint=None, holz=(.30, .31, .32), tex='Granite002B')
    b.scheibe(LZ, -.1, 'gt_zier')

    # ---------- Obergeschoss ----------
    # Halle oben: Brüstungsmauer, vier Gitterfenster zwischen den Säulen, bemalter Balken
    b = K.teil('og_halle', 'og', loch=voll(OH), voll=1, breite=BW, gewicht=3, familie='halle')
    bildstoff(K, 'balken_og', (xl, 2.42, xr, 2.84), os.path.join(sb, name + '_balken.png'))
    halle(b, OH, 2.42, 'balken_og', fuss=False)
    wq(b, xl, 0, xr, .86, -.05, 'ziegel')
    b.quader(xl, .86, -.1, xr, .93, .0, 'rot', ohne='hlr')
    st = []
    for i in range(4):
        x0 = .18 + (BW - .36) * i / 4
        st += dick(kasten(x0, 0, x0 + (BW - .36) / 4, 1.49), .05) + dick(g_bubu(x0 + .02, .02, x0 + (BW - .36) / 4 - .02, 1.47, ringe=2), .024)
    gitterstoff(K, 'gt_og_halle', (xl, .93, xr, 2.42), st)
    wq(b, xl, .93, xr, 2.42, -.1, 'gt_og_halle')

    # Holzgeschoss (Jiangnan, Jiufen): Bretterbrüstung, eine Reihe schmaler Gitterflügel, oben Bretter
    b = K.teil('og_holz', 'og', loch=voll(OH), voll=1, breite=BW, gewicht=3, familie='holz')
    for x0, x1, o in ((xl, xl + .1, 'hlou'), (xr - .1, xr, 'hrou')):
        b.quader(x0, 0, -.08, x1, OH, .04, 'holz', ohne=o)
    st, w = dick([(.0, .9, BW, .9), (.0, 2.42, BW, 2.42)], .09), (BW - .2) / 6
    for i in range(6):
        st += dick(kasten(.1 + w * i, .95, .1 + w * (i + 1), 2.38), .045) + dick(g_feld(.1 + w * i, .95, .1 + w * (i + 1), 2.38, 3, 6), .022)
    gitterstoff(K, 'gt_og_holz', (xl, 0, xr, OH), st, flaechen=[(0, 0, BW, .9), (0, 2.42, BW, OH)], rillen=[(x, y0, x, y1) for x in np.arange(.1, BW, .2) for y0, y1 in ((0, .86), (2.46, OH))])
    wq(b, xl, 0, xr, OH, -.08, 'gt_og_holz')
    b.quader(xl, .86, -.08, xr, .94, .03, 'holz', ohne='hlr')

    # ---------- Bänder ----------
    TAN, UE = math.tan(R(27)), .55
    b = K.teil('sims', 'sims', breite=2.0)   # Traufe: Ziegelgesims mit Zahnlage, Sparren, Rundziegel mit Stirnscheiben
    b.profil([(0, -.55), (.035, -.55), (.035, -.43), (.085, -.43), (.085, -.31), (.13, -.31), (.13, -.15), (0, -.15)], 0, 2.0, 'gesims')
    traufe(b, 0, 2.0, UE, TAN, 'dachz', 'stirn', holz='holz_d', brett='holz_d')
    b = K.teil('band', 'band', breite=2.0)   # Schleppdach zwischen den Geschossen
    tb, ub, yo = .52, .62, .44
    b.viereck((0, yo - ub * tb, ub), (2.0, yo - ub * tb, ub), (2.0, yo, 0), (0, yo, 0), 'dachz')
    o = b._insel()
    for i in range(10):
        rinne(b, .1 + i * .2, (yo - ub * tb + .012, ub + .03), (yo + .01, .0), .055, 'dachz', stirn='stirn', insel=o)
        b.flaeche([(i * .2 - .05, yo - ub * tb + .01, ub + .025), (i * .2, yo - ub * tb - .07, ub + .03), (i * .2 + .05, yo - ub * tb + .01, ub + .025)], 'stirn', [(o + 1.85, .24), (o + 2., 0), (o + 2.15, .24)])
    wq(b, 0, yo - ub * tb - .05, 2.0, yo - ub * tb + .012, ub + .02, 'dachz')
    b.viereck((2.0, yo - .1, 0), (0, yo - .1, 0), (0, yo - ub * tb - .05, ub + .02), (2.0, yo - ub * tb - .05, ub + .02), 'holz_d')
    b.profil([(0, yo - .04), (.1, yo + .02), (.1, yo + .1), (0, yo + .12)], 0, 2.0, 'gesims')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
    b.profil([(0, 0), (.04, 0), (.04, .42), (.015, .46), (0, .46)], 0, 2.0, 'stein')

    # Pferdekopfgiebel: an beiden Enden der Schauseite steigt die Brandmauer in Stufen über das Dach, jede Stufe mit Ziegelkappe und aufgebogener Spitze
    KB, T = 8.0, .32
    b = K.teil('krone_giebel', 'krone', breite=KB)
    stufen = [(.78, -1.3, .98), (-1.3, -2.9, 1.85), (-2.9, -4.6, 2.7)]   # vorn z, hinten z, Oberkante
    for x0 in (0., KB - T):
        x1 = x0 + T
        for i, (zv, zh, yo) in enumerate(stufen):
            yu = -.5 if i == 0 else .04 - zv * TAN - .3
            sq(b, x1, yu, yo, zh, zv, 'kalk', 1)
            sq(b, x0, yu, yo, zh, zv, 'kalk', -1)
            yv = yu if i == 0 else stufen[i - 1][2] - .05
            wq(b, x0, yv, x1, yo, zv, 'kalk')
            if i == 0:
                dq(b, x0, x1, yu, 0, zv, 'kalk', -1)
            # Kappe: kleines Satteldach längs, vorn hochgebogen
            m, u, f = (x0 + x1) / 2, .09, .13
            for sx, xa in ((-1, x0 - u), (1, x1 + u)):
                p = [(xa, yo - .02, zv + .1), (xa, yo - .02, zh), (m, yo + f, zh), (m, yo + f, zv + .1)]
                b.viereck(*(p if sx > 0 else p[::-1]), 'dachz')
                p = [(xa, yo + .08, zv + .42), (xa, yo - .02, zv + .1), (m, yo + f, zv + .1), (m, yo + f + .2, zv + .46)]
                b.viereck(*(p if sx > 0 else p[::-1]), 'dachz')
            b.flaeche([(x0 - u, yo + .08, zv + .42), (x1 + u, yo + .08, zv + .42), (m, yo + f + .2, zv + .46)], 'stirn')
            b.viereck((x0 - u, yo - .02, zv + .1), (x1 + u, yo - .02, zv + .1), (x1 + u, yo + .08, zv + .42), (x0 - u, yo + .08, zv + .42), 'stirn')
            b.flaeche([(x1 + u, yo - .02, zh), (x0 - u, yo - .02, zh), (m, yo + f, zh)], 'stirn')
        wq(b, x1, -.2, x0, stufen[-1][2], stufen[-1][1], 'kalk')

    # ---------- Anbauten ----------
    b = K.teil('anbau_laterne', 'anbau', platz='grenze', hoehe=2.72, anteil=.3, geschosse='eg')   # rote Laterne am eisernen Arm
    b.stab((0, 0, 0), (0, 0, .5), .025, 'eisen')
    laterne(b, 0, -.01, .44)
    schildstoff(K, 'haenge', (.18, -1.25, .62, -.1), lack_schwarz, schild_gold, [(['茶'], .22, .575, .32, True, 0)], schild_gold, rahmen=.022, seite=True, schmutz=.35)
    b = K.teil('anbau_schild', 'anbau', platz='grenze', hoehe=2.9, anteil=.12, geschosse='eg')   # Holztafel quer zur Gasse
    schildkasten(b, -.025, -1.25, .18, .025, -.1, .62, 'haenge', quer=True)
    b.stab((0, 0, 0), (0, 0, .66), .03, 'eisen')
    for z in (.26, .54):
        b.stab((0, -.1, z), (0, 0, z), .014, 'eisen')
    schildstoff(K, 'fahne', (.12, -1.5, .62, -.06), (.035, .06, .2), (.80, .80, .74), [(['米'], .25, .82, .34, True, 0)], seite=True, schmutz=.4, streifen=.2)
    b = K.teil('anbau_fahne', 'anbau', platz='grenze', hoehe=3.0, anteil=.1, geschosse='eg')   # Stofffahne eines Ladens
    b.stab((0, 0, 0), (0, 0, .7), .025, 'holz_d')
    sq(b, 0, -1.5, -.06, .12, .62, 'fahne', beide=True)

    # ---------- Kachelbare Flächen und Regeln ----------
    kachel(K, 'ziegel', 'grauziegel', 'brick_wall_08', 1.9, hell=.80)
    kachel(K, 'putz', 'kalkputz', 'white_rough_plaster', 2.0, hell=.80)
    kachel(K, 'kalk', 'weissputz', 'Plaster003', 2.0, hell=.80)
    kachel(K, 'dach', 'grauziegeldach', 'clay_roof_tiles_02', 2.5, hell=.5, grau=1., orm=True)
    grau = ['#8f9294', '#84898b', '#9a9993', '#8b8d87', '#9d9fa0', '#7d8183']
    weiss = ['#efede6', '#e7e4da', '#f2efe8', '#e0ddd4', '#ebe6da']
    rot = ['#8c3b2e', '#96443a', '#7f3528']
    K.regeln = {
        'feld': [2.7, 3.5], 'geschoss': OH, 'erdgeschoss': EH, 'rand': .3,
        'wand': {'name': 'ziegel', 'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .5, 'algen': .2, 'flecken': .4, 'gewicht': 4, 'farben': grau},
        'waende': [{'name': 'putz', 'kachel': 'kalk', 'mauer': 'ziegel', 'abplatzen': .4, 'feucht': .7, 'algen': .25, 'flecken': .55, 'gewicht': 1, 'farben': ['#b9b6ae', '#c9c5ba', '#a8a8a4']},
                   {'name': 'rot', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .3, 'feucht': .6, 'algen': .15, 'flecken': .5, 'gewicht': .7, 'farben': rot}],
        'farben': {'wand': grau, 'akzent': ['#8c1d12', '#7a1c14', '#96281a', '#6a2016', '#27523c', '#8a2216', '#4a2a20']},
        'dach': {'form': 'fusswalm', 'walm': .5, 'schwung': .35, 'neigung': 27, 'ueberstand': UE, 'kachel': 'dach', 'farbe': '#9a9c9e', 'kamine': 0},   # freistehend: Fußwalmdach mit aufgebogenen Ecken; in der Zeile wird daraus von selbst ein Satteldach
        'haus': {'breite': [6, 12], 'traufsprung': .7}, 'brandwand': {'art': 'ziegel', 'farbe': '#8b8d8f'},
        'balkon': 0, 'edel': 0, 'band': .85, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .35, 'tueren': {'abstand': 9, 'mitte': .4, 'wand': 3},
    }
    jn = {'wand': {'name': 'kalk', 'kachel': 'kalk', 'mauer': 'ziegel', 'abplatzen': .2, 'feucht': .95, 'algen': .5, 'flecken': .75, 'gewicht': 4, 'farben': weiss},
          'waende': [{'name': 'alt', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .35, 'feucht': .9, 'algen': .4, 'flecken': .7, 'gewicht': 1, 'farben': weiss},
                     {'name': 'ziegel', 'kachel': 'ziegel', 'feucht': .5, 'algen': .2, 'flecken': .4, 'gewicht': .5, 'farben': grau}],
          'farben': {'wand': weiss, 'akzent': ['#3a2218', '#2c1c16', '#4a2a1c', '#55241a', '#241a16', '#5e3220']},
          'dach': {'farbe': '#6f7275', 'form': 'sattel', 'schwung': 0}, 'brandwand': {'art': 'kalk', 'farbe': '#e6e3da'}, 'haus': {'breite': [5, 10], 'traufsprung': 1.4}, 'krone': .85, 'band': .4}
    weg_hutong = {'krone_giebel': None, 'eg_laden_holz': {'gewicht': .6}, 'eg_laden_holz_b': {'gewicht': .6}, 'eg_zier': {'gewicht': .4}, 'og_holz': {'gewicht': .6}}
    weg_jn = {'eg_tor': None, 'eg_halle': None, 'eg_halle_b': None, 'eg_halle_c': None, 'og_halle': None, 'eg_luke': {'gewicht': 1.5}, 'eg_zier': {'gewicht': 3}, 'og_holz': {'gewicht': 4},
              'anbau_laterne': {'anteil': .2}, 'anbau_fahne': {'anteil': .2}}
    # Jiufen: Bergstadt in Taiwan, dunkle Holzfronten der Teehäuser unter Reihen roter Laternen, fleckiger Putz, schwarze Dächer
    jf = {'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .2, 'feucht': .9, 'algen': .45, 'flecken': .6, 'gewicht': 3, 'farben': ['#b5b0a4', '#a39e94', '#c4bdae', '#8f8b84', '#b09a86']},
          'waende': [{'name': 'ziegel', 'kachel': 'ziegel', 'feucht': .6, 'algen': .4, 'flecken': .5, 'gewicht': 1, 'farben': ['#a2685a', '#96604f', '#8b8d87']}],
          'farben': {'akzent': ['#4a2418', '#3a2218', '#5e2a1c', '#6a1e16', '#2c1c16']}, 'dach': {'farbe': '#4c4d50', 'form': 'sattel', 'schwung': 0}, 'brandwand': {'art': 'putz', 'farbe': '#9c978c'},
          'haus': {'breite': [4.5, 8], 'traufsprung': 1.6}, 'band': .6, 'krone': 0}
    weg_jf = {'eg_tor': None, 'eg_halle': None, 'eg_halle_c': None, 'og_halle': None, 'krone_giebel': None, 'eg_zier': None, 'eg_luke': {'gewicht': 1}, 'eg_fenster': {'gewicht': 1.5}, 'eg_halle_b': None,
              'eg_laden_holz': {'gewicht': 4}, 'eg_laden_holz_b': {'gewicht': 3}, 'og_holz': {'gewicht': 6}, 'anbau_laterne': {'anteil': .75}, 'anbau_schild': {'anteil': .3}, 'anbau_fahne': {'anteil': .2}}
    schluss(K, {'ostasien_jiangnan': (jn, weg_jn), 'ostasien_jiufen': (jf, weg_jf)}, selbst=({}, weg_hutong))


# ====================================================================== Korea alt: Hanok
def hanok(name):
    K = Bausatz(name, a[0], a[1])
    graufoto(K, 'granit', 'Bricks076A', 2.0, .36, schmutz=.6, moos=.25, relief=1., dichte=.8, farbe=(1.05, 1., .93))
    K.foto('putz', 'Plaster003', 2.0, tint='wand', hell=.9, schmutz=.45, var=.05, streifen=.5, moos=.1, relief=.6, kante=.003, dichte=.6)
    K.lack('holz', 'Wood051', .8, tint='akzent', hell=.62, schmutz=.5, abrieb=.3, dichte=.8)
    K.lack('bretter', 'Wood051', .8, tint='akzent', hell=.62, bretter=.19, schmutz=.6, abrieb=.4, dichte=.8)
    K.foto('holz_r', 'Wood051', .8, hell=.11, farbe=(1.25, 1., .8), schmutz=.4, var=.12, streifen=.2, relief=.5, kante=0, dichte=.6)
    graufoto(K, 'dachz', 'clay_roof_tiles_02', 2.5, .13, moos=.25)
    K.farbton('stirn', (.13, .135, .14), rau=.8, schmutz=.5, var=.15, dichte=.6)
    K.farbton('weiss', (.82, .81, .76), rau=.9, schmutz=.5, var=.06, dichte=.5)
    K.farbton('onggi', (.13, .065, .035), rau=.28, schmutz=.4, var=.15, dichte=.6)
    K.farbton('seide_rot', (.58, .04, .05), rau=.6, schmutz=.2, var=.08, dichte=.6)
    K.farbton('seide_blau', (.04, .10, .38), rau=.6, schmutz=.2, var=.08, dichte=.6)
    K.eisen('eisen', rost=.4)
    dunkel = (.20, .12, .07)

    BW, EH, OH, PF = 2.7, 3.0, 2.9, .11
    xl, xr = -BW / 2, BW / 2
    voll = lambda H: [(xl + .03, 0), (xr - .03, 0), (xr - .03, H - .03), (xl + .03, H - .03)]

    def rahmen(b, H, riegel, basis=.48):
        """Holzgerüst eines Felds: halbe Pfosten an den Feldrändern, waagerechte Riegel [(y0, y1)], dahinter weißer Putz, unten der Steinsockel"""
        wq(b, xl, basis, xr, H, -.05, 'putz')
        for x0, x1, o in ((xl, xl + PF, 'hlou'), (xr - PF, xr, 'hrou')):
            b.quader(x0, basis, -.05, x1, H, .035, 'holz', ohne=o)
        for y0, y1 in riegel:
            b.quader(xl + PF, y0, -.05, xr - PF, y1, .02, 'holz', ohne='hlr')
        if basis:
            b.profil([(0, 0), (.07, 0), (.07, basis - .03), (.04, basis), (0, basis)], xl, xr, 'granit')

    def papier(b, nam, x0, y0, x1, y1, striche, flaechen=(), z=-.03, pfosten=True):
        """Tür oder Fenster aus Papier hinter Holzgitter, links und rechts ein Pfosten, oben ein Sturz"""
        gitterstoff(K, nam, (x0, y0, x1, y1), striche, flaechen=flaechen, grund='papier', holz=dunkel, tint=None)
        wq(b, x0, y0, x1, y1, z, nam)
        if pfosten:
            for xa, xb in ((x0 - .075, x0), (x1, x1 + .075)):
                b.quader(xa, y0, -.05, xb, y1 + .1, .03, 'holz', ohne='hu')
            b.quader(x0, y1, -.05, x1, y1 + .1, .025, 'holz', ohne='hlr')

    def fluegel(n, w, h, muster, fuss=.0):
        """n Flügel nebeneinander im Feld w x h; fuss: Anteil der Höhe mit geschlossener Holzfüllung unten"""
        st, fl = [], []
        for i in range(n):
            x0, x1 = w * i / n, w * (i + 1) / n
            st += dick(kasten(x0, 0, x1, h), .05) + dick(muster(x0 + .01, h * fuss, x1 - .01, h - .01), .02)
            if fuss:
                fl.append((x0, 0, x1, h * fuss))
        return st, fl

    # Feld mit Papiertür: Bandgitter (ttisal), seitlich Putzfelder mit Mittelriegel
    b = K.teil('eg_kan_tuer', 'eg', art='tuer', loch=voll(EH), voll=1, breite=BW, gewicht=2, boden=1)
    rahmen(b, EH, [(.48, .6), (2.72, EH)])
    st, fl = fluegel(2, 1.44, 1.68, lambda *q: g_tti(*q, 6), .16)
    papier(b, 'gt_tuer', -.72, .6, .72, 2.28, st, fl)
    for x0, x1 in ((xl + PF, -.795), (.795, xr - PF)):
        b.quader(x0, 1.36, -.05, x1, 1.46, .015, 'holz', ohne='hlr')
    b.quader(-.5, 0, .07, .5, .26, .55, 'granit', ohne='hu')   # Trittstein vor der Tür

    # Feld mit Fenster: unten getäfelte Brüstung, darüber zwei Papierflügel mit Quadratgitter
    b = K.teil('eg_kan_fenster', 'eg', art='fenster', loch=voll(EH), voll=1, breite=BW, gewicht=3, boden=1)
    rahmen(b, EH, [(.48, .6), (1.0, 1.1), (2.72, EH)])
    wq(b, xl + PF, .6, xr - PF, 1.0, -.03, 'bretter')
    st, fl = fluegel(2, 1.5, 1.15, lambda *q: g_feld(*q, 4, 6))
    papier(b, 'gt_fenster', -.75, 1.1, .75, 2.25, st, fl)

    # Straßenwand: unten Granitquader, darüber Putz mit einem kleinen hohen Gitterfenster
    b = K.teil('eg_kan_wand', 'eg', art='fenster', loch=voll(EH), voll=1, breite=BW, gewicht=5, boden=1)
    rahmen(b, EH, [(1.3, 1.42), (2.72, EH)], basis=0)
    b.quader(xl, 0, 0, xr, 1.3, .1, 'granit', ohne='hlru')
    st, fl = fluegel(1, .8, .5, lambda *q: g_feld(*q, 5, 3))
    papier(b, 'gt_luke', -.4, 1.95, .4, 2.45, st, fl)

    # Halle: vier Faltflügel über die ganze Breite
    b = K.teil('eg_kan_offen', 'eg', art='laden', loch=voll(EH), voll=1, breite=BW, gewicht=1.5, boden=1)
    rahmen(b, EH, [(.48, .62), (2.4, 2.52), (2.72, EH)])
    st, fl = fluegel(4, BW - 2 * PF, 1.78, lambda *q: g_bubu(*q, ringe=1), .2)
    papier(b, 'gt_halle', xl + PF, .62, xr - PF, 2.4, st, fl, pfosten=False)

    # Hoftor: Bohlenflügel mit Eisenbändern und Ringen, darüber ein Feld aus senkrechten Stäben, seitlich Granit
    b = K.teil('eg_kan_tor', 'eg', art='tuer', loch=voll(EH), voll=1, breite=BW, gewicht=1.5, boden=1)
    rahmen(b, EH, [(2.72, EH)], basis=0)
    for x0, x1 in ((xl, -.97), (.97, xr)):
        b.quader(x0, 0, 0, x1, 1.1, .1, 'granit', ohne='hlru' if x0 < 0 else 'hrlu')
    for x0, x1 in ((-.97, -.85), (.85, .97)):
        b.quader(x0, 0, -.05, x1, 2.72, .06, 'holz', ohne='hou')
    b.quader(-.85, 2.3, -.05, .85, 2.44, .05, 'holz', ohne='hlr')
    b.quader(-.85, 0, -.14, .85, .14, .08, 'granit', ohne='hlr')
    wq(b, -.85, .14, .85, 2.3, -.12, 'bretter')
    wq(b, -.01, .14, .01, 2.3, -.115, 'eisen')
    for y in (.5, 1.25, 1.95):
        wq(b, -.85, y, .85, y + .06, -.112, 'eisen')
    for s in (-1, 1):
        b.flaeche([(s * .16 + .06 * math.cos(t), 1.12 + .06 * math.sin(t), -.108) for t in np.linspace(0, 2 * math.pi, 7)[:-1]], 'eisen')
    gitterstoff(K, 'gt_staebe', (-.85, 2.44, .85, 2.72), dick(g_feld(0, 0, 1.7, .28, 14, 1), .035))
    wq(b, -.85, 2.44, .85, 2.72, -.04, 'gt_staebe')

    # Obergeschoss, wo ein Haus zwei hat: Riegel, Papierfenster
    b = K.teil('og_kan', 'og', loch=voll(OH), voll=1, breite=BW, gewicht=3, familie='kan')
    rahmen(b, OH, [(0, .14), (.92, 1.02), (2.62, OH)], basis=0)
    st, fl = fluegel(2, 1.5, 1.15, lambda *q: g_feld(*q, 4, 6))
    papier(b, 'gt_og', -.75, 1.02, .75, 2.17, st, fl)
    b = K.teil('og_kan_b', 'og', loch=voll(OH), voll=1, breite=BW, gewicht=2, familie='kan')
    rahmen(b, OH, [(0, .14), (.5, .6), (2.62, OH)], basis=0)
    st, fl = fluegel(4, BW - 2 * PF, 1.7, lambda *q: g_tti(*q, 5), .0)
    papier(b, 'gt_og_b', xl + PF, .6, xr - PF, 2.3, st, fl, pfosten=False)
    b.quader(xl + PF, 2.3, -.05, xr - PF, 2.4, .02, 'holz', ohne='hlr')

    # Eckpfosten auf einem Steinfuß
    b = K.teil('ecke', 'ecke')
    o = b._insel()   # Pfosten über die ganze Geschosshöhe (die Seite stapelt ihn je Geschoss), vorn und beide Wangen als ein Stück im Bild
    for (xa, za), (xb, zb), u0, u1 in (((-.12, -.02), (-.12, .06), -.36, -.12), ((-.12, .06), (.12, .06), -.12, .12), ((.12, .06), (.12, -.02), .12, .36)):
        b.viereck((xa, 0, za), (xb, 0, zb), (xb, 3.0, zb), (xa, 3.0, za), 'holz', [(o + u0, 0), (o + u1, 0), (o + u1, 3.0), (o + u0, 3.0)])

    # Traufe: runde Sparren vor weißem Putz, Rundziegel mit Stirnscheiben, an der Wand die runde Pfette
    TAN, UE = math.tan(R(27)), .9
    b = K.teil('sims', 'sims', breite=2.0)
    traufe(b, 0, 2.0, UE, TAN, 'dachz', 'stirn', holz='holz_r', sparr=.3, rund='holz_r', brett='weiss', hoch=.11)
    b.profil([(0, -.3)] + [(.11 * math.sin(t), -.19 - .11 * math.cos(t)) for t in np.linspace(.3, math.pi - .3, 5)] + [(0, -.08)], 0, 2.0, 'holz_r')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
    b.profil([(0, 0), (.06, 0), (.06, .45), (.03, .48), (0, .48)], 0, 2.0, 'granit')

    # ---------- Anbauten ----------
    b = K.teil('anbau_laterne', 'anbau', platz='grenze', hoehe=2.62, anteil=.14, geschosse='eg')   # Seidenlaterne, oben rot, unten blau
    b.stab((0, 0, 0), (0, 0, .5), .025, 'eisen')
    b.dreh([(.0, -.62), (.09, -.62), (.115, -.36)], 0, .44, 6, 'seide_blau')
    b.dreh([(.115, -.36), (.09, -.1), (.0, -.1)], 0, .44, 6, 'seide_rot')
    b.stab((0, -.1, .44), (0, 0, .44), .012, 'eisen')
    b = K.teil('anbau_kruege', 'anbau', platz='rand', anteil=.4, boden=1)   # Vorratskrüge (Onggi) an der Hauswand
    for x, z, s in ((-.22, .3, 1.), (.26, .28, .72), (.04, .7, 1.25)):
        b.dreh([(.11 * s, 0), (.2 * s, .2 * s), (.19 * s, .38 * s), (.12 * s, .48 * s), (.15 * s, .52 * s), (.0, .53 * s)], x, z, 6, 'onggi')

    # ---------- Kachelbare Flächen und Regeln ----------
    kachel(K, 'putz', 'weissputz', 'Plaster003', 2.0, hell=.80)
    kachel(K, 'dach', 'grauziegeldach', 'clay_roof_tiles_02', 2.5, hell=.5, grau=1., orm=True)
    K.regeln = {
        'feld': [2.4, 3.1], 'geschoss': OH, 'erdgeschoss': EH, 'rand': .25,
        'wand': {'kachel': 'putz', 'abplatzen': 0, 'feucht': .5, 'algen': .2, 'flecken': .4},
        'farben': {'wand': ['#efece4', '#e9e5da', '#f2efe8', '#e6dcc6', '#dfd0ae'], 'akzent': ['#5a3a24', '#3e2a1e', '#6b4a30', '#4a3020', '#33241c', '#74523a']},
        'dach': {'form': 'fusswalm', 'walm': .5, 'neigung': 27, 'ueberstand': UE, 'schwung': .3, 'kachel': 'dach', 'farbe': '#7d7f82', 'kamine': 0},
        'haus': {'breite': [7, 13], 'traufsprung': .5}, 'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .4, 'tueren': {'abstand': 12, 'mitte': .4, 'wand': 4},
    }
    schluss(K)


BAUSAETZE = {'modern': lambda: modern('ostasien', 'cn'), 'korea': lambda: modern('ostasien_korea', 'kr'), 'hutong': lambda: alt('ostasien_hutong'), 'hanok': lambda: hanok('ostasien_hanok')}
for _name, _bau in BAUSAETZE.items():
    if not NUR or _name in NUR:
        _bau()
