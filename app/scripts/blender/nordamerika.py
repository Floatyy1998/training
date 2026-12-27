# Bausatz Nordamerika (USA, Kanada, dazu Australien und Neuseeland). Vier Teile-Bilder, fünf Spielarten:
#   nordamerika        Holzhaus der Vorstadt: Stülpschalung mit Eckbrettern, Schiebefenster mit festen Läden, Vordach auf Pfosten, Garagentor, Gauben, Asphaltschindeln
#   nordamerika_aus    Australien und Neuseeland: Holzhaus mit Veranda auf Pfosten, Zierfries, Wellblechdach (nutzt das Teile-Bild von nordamerika)
#   nordamerika_sf     gestrichene viktorianische Häuser San Franciscos: Erker über alle Geschosse, Konsolgesims, Ziergiebel, Treppe zum Hochparterre, Pastellfarben
#   nordamerika_stadt  Reihenhäuser und Mietshäuser New Yorks und Bostons: Ziegel und Brownstone, hohe Freitreppe, schweres Konsolgesims, Feuerleitern, Wassertank
#   nordamerika_main   Geschäftshäuser der Hauptstraße: Ladenfronten mit Markise und Schildband, Bogenfenster, Blechgesims
# Aufruf: blender -b --factory-startup -P nordamerika.py -- <Texturensammlung> <Ausgabeordner> <Vorschaubild.png> <holz|sf|stadt|main>   (je Teile-Bild ein Aufruf)
# RAMPE_ROH=1: nichts backen, nur die Formen grau rendern (Sekunden statt Minuten), Bilder nach <Vorschaubild>-<n>.png
import math, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from rampe import Bausatz, argumente, bogen, lade, halb, nach_srgb, von_srgb, schreibe, schreibe_glb

a = argumente()
LIB, AUS = a[0], a[1]
BILD = a[2] if len(a) > 2 and a[2] != '-' else None   # '-' = kein Vorschaubild rechnen
NUR = a[3] if len(a) > 3 else ''
ROH = bool(os.environ.get('RAMPE_ROH'))
VIERTEL = bool(os.environ.get('RAMPE_VIERTEL'))   # volle Bildgröße, aber nur ein Viertel der Proben (wenn die Grafikkarte geteilt ist)
EIGEN = os.path.join(os.path.dirname(os.path.abspath(AUS).rstrip('/\\')), 'tex')   # selbst erzeugte Kacheln (Schindeln, Wellblech) neben dem Ausgabeordner


# ---------- eigene Kacheln: Asphaltschindeln und Wellblech gibt es in der Sammlung nicht ----------
def _jpg(pfad, arr):
    h, w, c = arr.shape
    img = bpy.data.images.new('aus', w, h, alpha=False)
    q = np.ones((h, w, 4), np.float32)
    q[:, :, :c] = np.clip(arr, 0, 1)
    img.pixels.foreach_set(q.ravel())
    img.file_format = 'JPEG'
    img.filepath_raw = pfad
    img.save(quality=95)
    bpy.data.images.remove(img)


def _normale(h, staerke):
    """Normalenbild (OpenGL) aus einem kachelbaren Höhenfeld"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * staerke
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * staerke
    l = np.sqrt(dx * dx + dy * dy + 1)
    return np.stack([-dx / l * .5 + .5, -dy / l * .5 + .5, 1 / l * .5 + .5], 2)


def _weich(f, n=1):
    for _ in range(n):
        f = (f + np.roll(f, 1, 0) + np.roll(f, -1, 0) + np.roll(f, 1, 1) + np.roll(f, -1, 1)) / 5
    return f


def _rausch(n, rng, beta=2., kmin=1.):
    """Kachelbares Rauschen 0..1 aus dem Frequenzraum: beta groß = wolkig, 0 = körnig; kmin = größte Wolke als Anteil der Kachel"""
    fx, fy = np.fft.fftfreq(n)[None, :] * n, np.fft.fftfreq(n)[:, None] * n
    k = np.sqrt(fx * fx + fy * fy)
    amp = np.where(k >= kmin, np.maximum(k, 1e-6) ** (-beta / 2), 0.)
    f = np.fft.ifft2(amp * np.exp(2j * np.pi * rng.random((n, n)))).real
    f -= f.mean()
    return np.clip(.5 + f / (f.std() * 6), 0, 1).astype(np.float32)


def _satz(name, farbe, hoehe, rau, staerke, quelle):
    d = os.path.join(EIGEN, name)
    os.makedirs(d, exist_ok=True)
    _jpg(os.path.join(d, 'color.jpg'), nach_srgb(farbe))
    _jpg(os.path.join(d, 'normal.jpg'), _normale(hoehe, staerke))
    _jpg(os.path.join(d, 'rough.jpg'), np.repeat(rau[:, :, None], 3, 2))
    h = hoehe - hoehe.min()
    _jpg(os.path.join(d, 'disp.jpg'), np.repeat((h / (h.max() or 1))[:, :, None], 3, 2))
    _jpg(os.path.join(d, 'ao.jpg'), np.repeat(np.clip(.55 + .45 * _weich(h / (h.max() or 1), 2), 0, 1)[:, :, None], 3, 2))
    json.dump({'id': name, 'quelle': quelle, 'lizenz': 'CC0 1.0'}, open(os.path.join(d, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return d


def schindeln(n=1024, reihen=16):
    """Asphaltschindeln: Körnung aus einem Asphaltfoto, darüber Reihen von 14 cm mit unregelmäßig breiten Lappen, Schattenfuge und einzelnen dunkleren Lappen. Kachel 2,24 m"""
    rng = np.random.default_rng(11)
    korn = von_srgb(lade(os.path.join(LIB, 'tex', 'clean_asphalt', 'color.jpg'), n)[:, :, :3]).mean(2)
    korn = 1 + (korn / korn.mean() - 1) * .9 + (_rausch(n, rng, 0.) - .5) * .5
    ton, hoehe, fuge = np.ones((n, n), np.float32), np.zeros((n, n), np.float32), np.ones((n, n), np.float32)
    h = n // reihen
    for r in range(reihen):
        y0 = r * h
        x = int(rng.integers(0, 120))
        schnitte = []
        while x < n + 120:
            schnitte.append(x)
            x += int(rng.integers(70, 210))
        t = (np.arange(h) / h)[:, None]                       # 0 = Unterkante der Reihe (dickes Ende), 1 = oben unter der nächsten Reihe
        for xa, xb in zip(schnitte, schnitte[1:]):
            f = rng.uniform(.86, 1.10) * (rng.random() < .12 and .80 or 1)
            dick = rng.uniform(.0, .45)
            idx = np.arange(xa, xb) % n
            ton[y0:y0 + h, idx] = f
            hoehe[y0:y0 + h, idx] = (1 - t) * (1 + dick)
            fuge[y0:y0 + int(h * .72), np.arange(xa, xa + 3) % n] = .55   # Schlitz zwischen zwei Lappen
        fuge[y0 + h - 7:y0 + h, :] *= np.linspace(.92, .5, 7)[:, None]    # Schatten unter der Kante der Reihe darüber
        fuge[y0:y0 + 2, :] *= 1.12
    wolke = 1 + (_rausch(n, rng, 2.6) - .5) * .5 + (_rausch(n, rng, 1.4, 12) - .5) * .25
    lum = np.clip(.115 * ton * korn * fuge * wolke, 0, 1)
    farbe = lum[:, :, None] * np.array([1., .99, 1.02])[None, None, :]
    return _satz('nordamerika_schindel', farbe, hoehe * .5 + korn * .12 + (fuge < .7) * -.4, np.full((n, n), .93, np.float32), 2.2, 'eigene Kachel aus https://polyhaven.com/a/clean_asphalt')


def wellblech(n=1024, wellen=20):
    """Verzinktes Wellblech, Wellen laufen senkrecht (in Gefällerichtung): 76 mm Wellenabstand, Tafelstöße, Schrauben, Rostfahnen. Kachel 1,52 m"""
    rng = np.random.default_rng(5)
    zink = von_srgb(lade(os.path.join(LIB, 'tex', 'Metal061C', 'color.jpg'), n)[:, :, :3])
    zl = zink.mean(2)
    zl = 1 + (zl / zl.mean() - 1) * .8
    x = np.arange(n)[None, :] * np.ones((n, 1))
    y = np.arange(n)[:, None] * np.ones((1, n))
    welle = np.cos(x / n * wellen * 2 * np.pi)
    ton = .86 + .14 * welle
    tafel = np.where((x // (n / 2)) % 2 == 0, 1.0, .94)                 # zwei Tafeln nebeneinander, leicht verschieden gealtert
    stoss = np.exp(-((y - n * .31) % n) / 3.5)                          # Querstoß: dunkle Kante, darunter Schmutzfahne
    fahne = np.exp(-((n * .31 - y) % n) / 150.) * _weich(rng.random((1, n)).repeat(n, 0), 6) ** 2 * 1.8
    rost = np.clip((_rausch(n, rng, 2.4, 2) - .70) * 5 + fahne * .45 + (_rausch(n, rng, 1., 20) - .5) * .9, 0, 1) * (.35 + .65 * (welle < .2))
    zl = zl * (1 + (_rausch(n, rng, 2.2, 3) - .5) * .3)
    lum = .40 * ton * tafel * zl * (1 - .5 * stoss)
    farbe = lum[:, :, None] * np.array([.97, 1., 1.03])[None, None, :]
    farbe = farbe * (1 - rost[:, :, None]) + rost[:, :, None] * np.array([.16, .075, .035])[None, None, :] * (.6 + .8 * zl[:, :, None])
    hoehe = welle.astype(np.float32) * 1.0
    for sy in (.31, .81):                                                # Schraubenreihen auf jedem zweiten Wellenberg
        for i in range(0, wellen, 2):
            cx, cy = (i + 0.) * n / wellen, sy * n - 14
            m = ((x - cx + n / 2) % n - n / 2) ** 2 + (y - cy) ** 2 < 9
            farbe[m] *= .45
            hoehe[m] += .5
    return _satz('nordamerika_wellblech', farbe, hoehe, np.clip(.38 + .5 * rost + .1 * (1 - zl), 0, 1).astype(np.float32), 4.5, 'eigene Kachel aus https://ambientcg.com/a/Metal061C')


def eigene_kachel(K, schluessel, name, breite, n=1024):
    """Legt eine selbst erzeugte Kachel als <name>_c/_c_k/_n/_orm.webp in den Ausgabeordner"""
    d = os.path.join(EIGEN, name)
    c = lade(os.path.join(d, 'color.jpg'), n)[:, :, :3]
    schreibe(os.path.join(AUS, name + '_c.webp'), c, 88)
    schreibe(os.path.join(AUS, name + '_c_k.webp'), halb(c), 86)
    schreibe(os.path.join(AUS, name + '_n.webp'), lade(os.path.join(d, 'normal.jpg'), n, True)[:, :, :3], 92)
    o = np.zeros((n, n, 3), np.float32)
    o[:, :, 0] = lade(os.path.join(d, 'ao.jpg'), n, True)[:, :, 0]
    o[:, :, 1] = lade(os.path.join(d, 'rough.jpg'), n, True)[:, :, 0]
    schreibe(os.path.join(AUS, name + '_orm.webp'), o, 90)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'n': name + '_n.webp', 'orm': name + '_orm.webp', 'breite': breite}


def kachel(K, schluessel, tex, breite, **kw):
    """Foto als Kachel unter eigenem Namen (andere Bausätze stellen dieselben Fotos anders ein)"""
    e = K.kachel(schluessel, tex, breite, **kw)
    for k2, v in list(e.items()):
        if isinstance(v, str) and v.endswith('.webp'):
            neu = 'nordamerika_' + schluessel + v[len(tex):]
            os.replace(os.path.join(AUS, v), os.path.join(AUS, neu))
            e[k2] = neu
    return e


def quellen_richten(K):
    """Die eigenen Kacheln stehen unter ihrem Pfad in der Quellenliste: dort den Namen einsetzen"""
    for k in list(K.quellen):
        if os.path.isabs(k):
            e = K.quellen.pop(k)
            e['id'] = os.path.basename(k)
            K.quellen[e['id']] = e


# ---------- Formen, die mehrere Teile brauchen ----------
def rohr(b, p, q, d, mat, d2=None):
    """Vierkantstab zwischen zwei beliebigen Punkten, Kanten d x d2"""
    p, q = np.array(p, float), np.array(q, float)
    r = q - p
    l = float(np.linalg.norm(r))
    r /= l
    h = np.array((0., 1., 0.)) if abs(r[1]) < .9 else np.array((1., 0., 0.))
    u = np.cross(r, h)
    u /= np.linalg.norm(u)
    w = np.cross(r, u)
    d2 = d2 or d
    e = [(-d / 2, -d2 / 2), (d / 2, -d2 / 2), (d / 2, d2 / 2), (-d / 2, d2 / 2)]
    o, c = b._insel(), 0.
    for i in range(4):
        (u0, w0), (u1, w1) = e[i], e[(i + 1) % 4]
        br = d if i % 2 == 0 else d2
        b.viereck(tuple(p + u * u0 + w * w0), tuple(p + u * u1 + w * w1), tuple(q + u * u1 + w * w1), tuple(q + u * u0 + w * w0), mat, [(o + c, 0), (o + c + br, 0), (o + c + br, l), (o + c, l)])
        c += br


def blatt(b, pkt, mat):
    """Dünnes Blech: dieselbe Fläche von beiden Seiten sichtbar"""
    b.flaeche(pkt, mat)
    b.flaeche(pkt[::-1], mat)


def laden(b, x0, x1, y0, y1, z0=.03, d=.03, glatt=False):
    """Fester Fensterladen flach auf der Wand: Rahmen und Lamellenfelder (oder glatte Füllungen)"""
    b.quader(x0, y0, z0, x1, y1, z0 + d, 'lack', ohne='hv')
    r = .05
    for xa, xb in ((x0, x0 + r), (x1 - r, x1)):
        b.viereck((xa, y0, z0 + d), (xb, y0, z0 + d), (xb, y1, z0 + d), (xa, y1, z0 + d), 'lack')
    m = y0 + (y1 - y0) * .42
    for ya, yb in ((y0, y0 + r * 1.3), (m - r * .6, m + r * .6), (y1 - r, y1)):
        b.viereck((x0 + r, ya, z0 + d), (x1 - r, ya, z0 + d), (x1 - r, yb, z0 + d), (x0 + r, yb, z0 + d), 'lack')
    for ya, yb in ((y0 + r * 1.3, m - r * .6), (m + r * .6, y1 - r)):
        b.viereck((x0 + r, ya, z0 + d * .55), (x1 - r, ya, z0 + d * .55), (x1 - r, yb, z0 + d * .55), (x0 + r, yb, z0 + d * .55), 'lack' if glatt else 'lamellen')


def zarge(b, L, tief, breite=.10, vor=.024, mat='weiss', kopf=.045, bank=.05):
    """Holzzarge außen um eine Öffnung: Brett auf der Wand, Laibung bis zum Flügel, Tropfleiste oben, Fensterbank unten"""
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    b.zug([(breite, 0), (breite, vor), (0, vor), (0, -tief)], L, mat)
    if kopf:
        yk = y1 + breite
        b.profil([(0, yk - .004), (vor + .028, yk - .004), (vor + .04, yk + kopf * .55), (vor + .012, yk + kopf), (0, yk + kopf)], x0 - breite - .025, x1 + breite + .025, mat, enden=True)
    if bank:
        b.profil([(0, y0 - bank), (vor + .02, y0 - bank), (vor + .05, y0 - bank + .012), (vor + .05, y0 - .004), (0, y0 + .014)], x0 - breite - .03, x1 + breite + .03, mat, enden=True)


def fluegel(b, x0, x1, y0, y1, tief, nx=1, ny=1, mat='weiss', glas='glas', rb=.045):
    """Schiebefenster in einem Rechteck: zwei Flügel übereinander, Sprossen nx x ny je Flügel"""
    L = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    b.fenster(L, tief, mat, glas, nx=1, ny=2, rb=rb, sb=.042, rt=.05)
    z, m, s = -tief - .017, (y0 + y1) / 2, .018
    for ya, yb in ((y0 + rb, m - .021), (m + .021, y1 - rb)):
        for i in range(1, nx):
            x = x0 + (x1 - x0) * i / nx
            b.viereck((x - s / 2, ya, z), (x + s / 2, ya, z), (x + s / 2, yb, z), (x - s / 2, yb, z), mat)
        for j in range(1, ny):
            y = ya + (yb - ya) * j / ny
            b.viereck((x0 + rb, y - s / 2, z), (x1 - rb, y - s / 2, z), (x1 - rb, y + s / 2, z), (x0 + rb, y + s / 2, z), mat)


def klima(b, x, y, z0=-.06, w=.60, h=.38, t=.46):
    """Klimagerät im unteren Flügel: Kasten ragt aus dem Fenster, hinten das Lamellengitter"""
    b.quader(x - w / 2, y, z0, x + w / 2, y + h, z0 + t, 'klima', ohne='hv')
    b.viereck((x - w / 2, y, z0 + t), (x + w / 2, y, z0 + t), (x + w / 2, y + h, z0 + t), (x - w / 2, y + h, z0 + t), 'gitter')
    for s in (-1, 1):   # Faltblenden links und rechts vom Gerät
        xa, xb = (x - w / 2 - .13, x - w / 2) if s < 0 else (x + w / 2, x + w / 2 + .13)
        b.viereck((xa, y, z0 + .02), (xb, y, z0 + .02), (xb, y + h, z0 + .02), (xa, y + h, z0 + .02), 'klima')


def tuerblatt(b, x0, x1, y0, y1, z, mat, felder, glas=()):
    """Türblatt mit erhabenen Füllungen; felder und glas in Anteilen des Blatts (u0, v0, u1, v1)"""
    w, h = x1 - x0, y1 - y0
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)
    for u0, v0, u1, v1 in felder:
        b.quader(x0 + w * u0, y0 + h * v0, z, x0 + w * u1, y0 + h * v1, z + .014, mat, ohne='h')
    for u0, v0, u1, v1 in glas:
        b.viereck((x0 + w * u0, y0 + h * v0, z + .003), (x0 + w * u1, y0 + h * v0, z + .003), (x0 + w * u1, y0 + h * v1, z + .003), (x0 + w * u0, y0 + h * v1, z + .003), 'glas')


SECHS = [(.12, .06, .46, .36), (.54, .06, .88, .36), (.12, .42, .46, .74), (.54, .42, .88, .74), (.12, .80, .46, .94), (.54, .80, .88, .94)]
VIER = [(.12, .06, .46, .42), (.54, .06, .88, .42), (.12, .50, .46, .93), (.54, .50, .88, .93)]


def knauf(b, x, y, z):
    b.dreh([(.0, 0), (.026, .0), (.032, .02), (.02, .045), (.0, .05)], x, z, 6, 'eisen', y0=y)


def stufen(b, x0, x1, y_oben, y_boden, z0, n, tritt, mat):
    """n Stufen von y_oben hinab zum Boden, nach vorn"""
    h = (y_oben - y_boden) / n
    for i in range(n):
        b.quader(x0, y_boden, z0 + i * tritt, x1, y_oben - i * h, z0 + (i + 1) * tritt, mat, ohne='hu')


def lampe(b, x, y, z=.0):
    """Kleine Wandlaterne neben der Tür"""
    b.quader(x - .035, y - .04, z, x + .035, y + .04, z + .02, 'eisen', ohne='h')
    b.quader(x - .055, y - .10, z + .02, x + .055, y + .10, z + .13, 'glas', ohne='hou')
    b.dreh([(.085, 0), (.03, .07), (.0, .08)], x, z + .075, 4, 'eisen', y0=y + .10)
    b.quader(x - .06, y - .12, z + .015, x + .06, y - .10, z + .135, 'eisen', ohne='h')


def briefkasten(b, x, y, z=.0):
    b.quader(x - .17, y, z, x + .17, y + .24, z + .10, 'eisen', ohne='h')
    b.quader(x - .18, y + .20, z, x + .18, y + .255, z + .115, 'eisen', ohne='h')


class Ebene:
    """Senkrechte Ebene über der Strecke (x0, z0)-(x1, z1) im Grundriss: u läuft entlang, d zeigt nach außen. Für Erker und alles Schräge"""

    def __init__(s, b, x0, z0, x1, z1):
        s.b, s.l = b, math.hypot(x1 - x0, z1 - z0)
        s.e, s.o = ((x1 - x0) / s.l, (z1 - z0) / s.l), (x0, z0)
        s.n = (-s.e[1], s.e[0])

    def P(s, u, y, d=0.):
        return (s.o[0] + s.e[0] * u + s.n[0] * d, y, s.o[1] + s.e[1] * u + s.n[1] * d)

    def feld(s, u0, y0, u1, y1, mat, d=0.):
        s.b.viereck(s.P(u0, y0, d), s.P(u1, y0, d), s.P(u1, y1, d), s.P(u0, y1, d), mat)

    def kasten(s, u0, y0, u1, y1, d0, d1, mat):
        """Erhabenes Feld: Front bei d1, vier Ränder zurück bis d0"""
        P = s.P
        s.feld(u0, y0, u1, y1, mat, d1)
        s.b.viereck(P(u0, y0, d0), P(u1, y0, d0), P(u1, y0, d1), P(u0, y0, d1), mat)
        s.b.viereck(P(u0, y1, d1), P(u1, y1, d1), P(u1, y1, d0), P(u0, y1, d0), mat)
        s.b.viereck(P(u0, y0, d0), P(u0, y0, d1), P(u0, y1, d1), P(u0, y1, d0), mat)
        s.b.viereck(P(u1, y0, d1), P(u1, y0, d0), P(u1, y1, d0), P(u1, y1, d1), mat)

    def rahmen(s, U0, Y0, U1, Y1, u0, y0, u1, y1, mat, d=0.):
        """Fläche U0..U1 x Y0..Y1 mit rechteckigem Ausschnitt u0..u1 x y0..y1"""
        for q in ((U0, Y0, u0, Y1), (u1, Y0, U1, Y1), (u0, Y0, u1, y0), (u0, y1, u1, Y1)):
            if q[2] - q[0] > 1e-4 and q[3] - q[1] > 1e-4:
                s.feld(*q, mat, d)

    def fenster(s, u0, y0, u1, y1, t, mat, glas='glas', riegel=True, rb=.04):
        """Laibung nach innen bis -t, Rahmen, Glas, Riegel in der Mitte"""
        P = s.P
        s.b.viereck(P(u0, y0, 0), P(u1, y0, 0), P(u1, y0, -t), P(u0, y0, -t), mat)
        s.b.viereck(P(u0, y1, -t), P(u1, y1, -t), P(u1, y1, 0), P(u0, y1, 0), mat)
        s.b.viereck(P(u0, y0, 0), P(u0, y0, -t), P(u0, y1, -t), P(u0, y1, 0), mat)
        s.b.viereck(P(u1, y0, -t), P(u1, y0, 0), P(u1, y1, 0), P(u1, y1, -t), mat)
        s.feld(u0, y0, u1, y1, glas, -t)
        s.rahmen(u0, y0, u1, y1, u0 + rb, y0 + rb, u1 - rb, y1 - rb, mat, -t + .012)
        if riegel:
            m = (y0 + y1) / 2
            s.feld(u0 + rb, m - .02, u1 - rb, m + .02, mat, -t + .014)


def band_xz(b, pts, prof, mat, zu=False):
    """Zieht einen Querschnitt [(aus, y), ...] waagrecht an einem Linienzug [(x, z), ...] im Grundriss entlang (Gesimse um einen Erker). aus = Abstand nach außen.
    Der Linienzug läuft von links nach rechts, außen liegt vorn. Reihenfolge des Querschnitts: von unten an der Wand außen herum nach oben"""
    n = len(pts)
    aus = []
    for i in range(n):
        p0, p1, p2 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n]
        if not zu and i == 0:
            p0 = (2 * p1[0] - p2[0], 2 * p1[1] - p2[1])
        if not zu and i == n - 1:
            p2 = (2 * p1[0] - p0[0], 2 * p1[1] - p0[1])
        d1, d2 = (p1[0] - p0[0], p1[1] - p0[1]), (p2[0] - p1[0], p2[1] - p1[1])
        l1, l2 = math.hypot(*d1) or 1, math.hypot(*d2) or 1
        n1, n2 = (-d1[1] / l1, d1[0] / l1), (-d2[1] / l2, d2[0] / l2)
        mx, mz = n1[0] + n2[0], n1[1] + n2[1]
        k = max(mx * n1[0] + mz * n1[1], .35)
        aus.append((mx / k, mz / k))
    if not zu:   # an der Wand enden die Bänder stumpf: nur nach vorn versetzen, nicht zur Seite
        aus[0], aus[-1] = (0., aus[0][1] if abs(aus[0][1]) > .2 else 1.), (0., aus[-1][1] if abs(aus[-1][1]) > .2 else 1.)
    o, s = b._insel(), 0.
    ts = [0.]
    for (a0, y0), (a1, y1) in zip(prof, prof[1:]):
        ts.append(ts[-1] + math.hypot(a1 - a0, y1 - y0))
    for i in range(n if zu else n - 1):
        j = (i + 1) % n
        l = math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1])
        for q, ((a0, y0), (a1, y1)) in enumerate(zip(prof, prof[1:])):
            A = (pts[i][0] + aus[i][0] * a0, y0, pts[i][1] + aus[i][1] * a0)
            B = (pts[j][0] + aus[j][0] * a0, y0, pts[j][1] + aus[j][1] * a0)
            C = (pts[j][0] + aus[j][0] * a1, y1, pts[j][1] + aus[j][1] * a1)
            D = (pts[i][0] + aus[i][0] * a1, y1, pts[i][1] + aus[i][1] * a1)
            b.viereck(A, B, C, D, mat, [(o + s, ts[q]), (o + s + l, ts[q]), (o + s + l, ts[q + 1]), (o + s, ts[q + 1])])
        s += l


def konsole(b, x, y, hoch, tief, breit, mat, z0=0.):
    """Geschwungene Konsole unter einem Gesims: oben weit vor, unten schmal"""
    P = [(z0, y), (z0 + tief, y), (z0 + tief, y - hoch * .22), (z0 + tief * .55, y - hoch * .62), (z0 + tief * .28, y - hoch), (z0, y - hoch)]   # (z, y) im Uhrzeigersinn von links gesehen
    b.flaeche([(x - breit / 2, yy, zz) for zz, yy in reversed(P)], mat)
    b.flaeche([(x + breit / 2, yy, zz) for zz, yy in P], mat)
    for (za, ya), (zb, yb) in zip(P[1:], P[2:]):
        b.viereck((x - breit / 2, yb, zb), (x + breit / 2, yb, zb), (x + breit / 2, ya, za), (x - breit / 2, ya, za), mat)


def prisma_x(b, xa, xb, P, mat, zu=True, seiten='lr'):
    """Körper mit dem Querschnitt P = [(z, y), ...] zwischen xa und xb. P läuft oben hinten los, nach vorn, vorn hinab, unten zurück.
    zu=False lässt die letzte Kante (zurück zum Anfang) offen, etwa den Boden oder die Wandseite"""
    if 'l' in seiten:
        b.flaeche([(xa, yy, zz) for zz, yy in reversed(P)], mat)
    if 'r' in seiten:
        b.flaeche([(xb, yy, zz) for zz, yy in P], mat)
    for (za, ya), (zb, yb) in zip(P, P[1:] + (P[:1] if zu else [])):
        b.viereck((xa, yb, zb), (xb, yb, zb), (xb, ya, za), (xa, ya, za), mat)


def schrift(b, text, cx, y, z, hoehe, mat, breit=None):
    """Erfundene, neutrale Aufschrift als flache Buchstaben (eingebaute Schrift von Blender), mittig um cx, Grundlinie y"""
    cu = bpy.data.curves.new('schrift', 'FONT')
    cu.body, cu.resolution_u, cu.space_character = text, 2, 1.12
    ob = bpy.data.objects.new('schrift', cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    v = np.array([(q.co.x, q.co.y) for q in me.vertices])
    lo, hi = v.min(0), v.max(0)
    k = hoehe / (hi[1] - lo[1])
    kx = min(k, breit / (hi[0] - lo[0])) if breit else k
    mx = (lo[0] + hi[0]) / 2
    for pl in me.polygons:
        pk = [(cx + (v[i][0] - mx) * kx, y + (v[i][1] - lo[1]) * k, z) for i in pl.vertices]
        fl = sum(pk[i][0] * pk[(i + 1) % len(pk)][1] - pk[(i + 1) % len(pk)][0] * pk[i][1] for i in range(len(pk)))
        if abs(fl) > 1e-7:
            b.flaeche(pk if fl > 0 else pk[::-1], mat)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    bpy.data.curves.remove(cu)


def roh(K, pfad, je=6):
    """Schnelle Sichtprüfung ohne Backen: alle Teile grau nebeneinander, Rückseiten ausgeblendet (falsch herum gedrehte Flächen fallen als Löcher auf)"""
    sc = K.sc
    farben = {'glas': (.08, .12, .2), 'eisen': (.05, .05, .06), 'lack': (.12, .3, .2), 'lamellen': (.1, .26, .17), 'weiss': (.9, .9, .88), 'brett': (.75, .7, .55), 'farbe': (.8, .7, .5), 'ziegel': (.55, .25, .18), 'schindel': (.2, .2, .22),
              'blech': (.55, .58, .6), 'beton': (.5, .5, .48), 'stein': (.42, .3, .24), 'diele': (.4, .36, .3), 'stoff': (.6, .2, .15), 'schild': (.15, .2, .3), 'guss': (.2, .3, .25), 'holz': (.35, .22, .12)}
    for name, m in K.mats.items():
        m['mat'].diffuse_color = (*farben.get(name, (.6, .6, .6)), 1)
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_backface_culling, sh.show_cavity, sh.show_shadows = 'STUDIO', 'MATERIAL', True, True, False
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.render.image_settings.file_format = 'PNG'
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera'))
    cam.data.type = 'ORTHO'
    sc.collection.objects.link(cam)
    sc.camera = cam
    stamm = os.path.splitext(pfad)[0]
    for g in range(0, len(K.teile), je):
        obs, x = [], 0.
        for o in list(sc.collection.objects):
            if o.type == 'MESH':
                bpy.data.objects.remove(o)
        hoch, tief = 1., 1.
        gew = [m.get('dichte', 1.) for m in sorted(K.mats.values(), key=lambda m: m['i'])]
        for bt in K.teile[g:g + je]:
            lo, hi = bt.grenzen()
            ob = K._objekt(bt, x - lo[0])
            x += hi[0] - lo[0] + .6
            hoch, tief = max(hoch, hi[1] - min(lo[1], 0)), max(tief, hi[2])
            fl = sum(q.area for q in ob.data.polygons)
            flg = sum(q.area * gew[q.material_index] ** 2 for q in ob.data.polygons)
            K._roh = getattr(K, '_roh', 0.) + flg
            print('  %-18s %-9s %4d Fl. %5.1f m2, im Bild %5.1f  x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f' % (bt.name, bt.rolle, len(bt.f), fl, flg, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
        breit = x - .6
        cam.data.ortho_scale = max(breit * 1.12, hoch * 2.1)
        r = math.radians
        cam.rotation_euler = (r(72), 0, r(-24))
        d = np.array((math.sin(r(72)) * math.sin(r(24)), math.sin(r(72)) * math.cos(r(24)), -math.cos(r(72))))   # Blickrichtung
        cam.location = tuple(np.array((breit / 2, 0, hoch * .42)) - d * 40)
        cam.data.clip_end = 200
        sc.render.filepath = '%s-%d.png' % (stamm, g // je)
        bpy.ops.render.render(write_still=True)
        print('Roh:', sc.render.filepath, [bt.name for bt in K.teile[g:g + je]])
    print('Gewichtete Fläche %.1f m2: bei 60 %% Füllung etwa %.0f Punkte je Meter' % (K._roh, 2048 * math.sqrt(.6 / K._roh)))


def spielart(K, name, namen, regeln, kacheln, anders=None):
    """Schreibt eine Spielart: dieselben Bilder, eine Auswahl der Teile (Reihenfolge wie angegeben), eigene Regeln, eigenes kleines GLB"""
    js = json.load(open(os.path.join(AUS, K.name + '.json'), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    teile = []
    for n in namen:
        t = dict(nach[n])
        for k2, v in (anders or {}).get(n, {}).items():
            if k2 == 'oben':     # Oberkante des Kastens von Hand (Freitreppe: die oberste Stufe zählt, nicht das Geländer)
                t['kasten'] = t['kasten'][:4] + [v] + t['kasten'][5:]
            else:
                t[k2] = v
        teile.append(t)
    js.update(name=name, teile=teile, regeln=regeln, kacheln={k: K.kacheln[k] for k in kacheln})
    bs = {bt.name: bt for bt in K.teile}
    schreibe_glb(os.path.join(AUS, name + '.glb.neu'), [K._netz(bs[n]) for n in namen])
    json.dump(js, open(os.path.join(AUS, name + '.json.neu'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


def spielarten_fertig(namen):
    """Erst wenn alle Spielarten geschrieben sind, die Dateien umbenennen (die Grunddatei wird als letzte ersetzt)"""
    for n in namen:
        for e in ('.glb', '.json'):
            os.replace(os.path.join(AUS, n + e + '.neu'), os.path.join(AUS, n + e))


# ====================================================================================================================
# Teile-Bild 1: Holzhäuser (Vorstadt, San Francisco, Australien)
# ====================================================================================================================
def holz(was):
    """was = 'us': Vorstadt und Australien in einem Teile-Bild; 'sf': San Francisco in einem eigenen (so bleibt jedes scharf genug)"""
    K = Bausatz('nordamerika' if was == 'us' else 'nordamerika_sf', LIB, AUS)
    K.schnell = K.schnell or VIERTEL
    SCH, WEL = schindeln(), wellblech()
    K.lack('weiss', 'PaintedWood009C', 1.1, tint=None, hell=.80, schmutz=.45, abrieb=.25)
    K.lack('lack', 'PaintedWood009C', 1.1, abrieb=.35)
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.045, abrieb=.3)
    K.lack('farbe', 'PaintedWood009C', 1.1, tint='wand', hell=.80, schmutz=.4, abrieb=.2)
    K.foto('brett', 'brown_planks_05', 1.0, tint='wand', hell=.80, schmutz=.35, var=.06, streifen=.2, relief=.8, kante=.003, dichte=.5)
    K.foto('schuppen', 'WoodSiding011', 1.4, tint='wand', hell=.74, schmutz=.4, var=.08, streifen=.2, relief=1.2, kante=0, rau_fest=.85, dichte=.5)
    K.foto('ziegel', 'Bricks101', 2.0, schmutz=.6, var=.1, streifen=.3, relief=1.1, kante=.004, dichte=.7)
    K.foto('beton', 'Concrete036', 2.0, hell=.36, schmutz=.6, var=.1, streifen=.4, moos=.3, relief=.6, kante=.006, dichte=.6)
    K.foto('schindel', SCH, 2.24, schmutz=.3, var=.05, streifen=.1, relief=1.2, kante=0, dichte=.36)
    K.foto('blech', WEL, 1.524, schmutz=.3, var=.05, streifen=.15, relief=1.5, kante=0, dichte=.42)
    K.foto('diele', 'plank_flooring_03', 2.25, hell=.30, farbe=(1., .98, .94), schmutz=.5, var=.1, streifen=0, relief=1., kante=.004, dichte=.42)
    K.lack('gitter', 'PaintedWood009C', 1.1, tint=None, hell=.40, lamellen=.02, abrieb=0)
    K.glas('glas', vorhang=.6)
    K.eisen('eisen')
    K.farbton('klima', (.60, .59, .55), rau=.6)
    K.farbton('zink', (.56, .58, .60), rau=.4, schmutz=.3)
    quellen_richten(K)

    # ---------- Schiebefenster mit festen Läden (Vorstadt) ----------
    W, H, T = .84, 1.42, .055

    def fenster_us(name, rolle, sitz, h=H, **meta):
        L = bogen('gerade', -W / 2, W / 2, 0, h)
        b = K.teil(name, rolle, loch=L, sitz=sitz, **meta)
        zarge(b, L, T)
        fluegel(b, -W / 2, W / 2, 0, h, T, nx=3, ny=2)
        for s in (-1, 1):
            xa, xb = sorted((s * (W / 2 + .108), s * (W / 2 + .108 + .42)))
            laden(b, xa, xb, -.03, h + .05, z0=.008)
        return b

    def paar(name, rolle, sitz, h=H, w=.76, **meta):
        """Zwillingsfenster ohne Läden"""
        xr = w + .05
        L = bogen('gerade', -xr, xr, 0, h)
        b = K.teil(name, rolle, loch=L, sitz=sitz, **meta)
        zarge(b, L, T)
        fluegel(b, -xr, -.05, 0, h, T, nx=3, ny=2)
        fluegel(b, .05, xr, 0, h, T, nx=3, ny=2)
        b.quader(-.05, 0, -T - .03, .05, h, .024, 'weiss', ohne='hou')
        return b

    fenster_us('og_a', 'og', .70, gewicht=5, familie='laden')
    paar('og_paar', 'og', .70, gewicht=1, familie='laden')
    fenster_us('eg_fenster', 'eg', .88, h=1.46, art='fenster', gewicht=3)
    paar('eg_paar', 'eg', .88, h=1.46, art='fenster', gewicht=1.3)

    # ---------- schlichtes Schiebefenster ohne Läden (Erdgeschoss in San Francisco) ----------
    WB, HB = .90, 1.62
    L = bogen('gerade', -WB / 2, WB / 2, 0, HB)
    b = K.teil('eg_b', 'eg', loch=L, sitz=.98, art='fenster', gewicht=3)
    zarge(b, L, .06, breite=.11)
    fluegel(b, -WB / 2, WB / 2, 0, HB, .06, nx=2, ny=1)

    # ---------- Türen ----------
    WT, HT = .94, 2.05
    L = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=L, sitz=.17, gewicht=1.2, boden=1)   # Haustür mit Pilastern und Gebälk, eine Stufe
    b.laibung(L, .08, 'weiss', unten=False)
    for s in (-1, 1):
        xa, xb = sorted((s * WT / 2, s * (WT / 2 + .15)))
        b.quader(xa, 0, 0, xb, HT, .035, 'weiss', ohne='hu')
    b.quader(-WT / 2 - .19, HT, 0, WT / 2 + .19, HT + .17, .05, 'weiss', ohne='h')
    b.profil([(0, HT + .17), (.07, HT + .17), (.10, HT + .21), (.10, HT + .235), (0, HT + .25)], -WT / 2 - .23, WT / 2 + .23, 'weiss', enden=True)
    tuerblatt(b, -WT / 2, WT / 2, 0, HT, -.08, 'lack', SECHS)
    knauf(b, WT / 2 - .09, 1.0, -.08)
    b.quader(-.78, -.17, 0, .78, -.005, .55, 'beton', ohne='hu')
    lampe(b, WT / 2 + .34, 1.70)
    briefkasten(b, -WT / 2 - .40, 1.10)

    WP, HP = 1.50, 2.03
    L = bogen('gerade', -WP / 2, WP / 2, 0, HP)
    b = K.teil('eg_portikus', 'eg', art='tuer', loch=L, sitz=.20, gewicht=2, boden=1, breit=1)   # Tür mit Seitenlichtern unter einem Vordach auf zwei Pfosten
    zarge(b, L, .07, breite=.10, bank=0, kopf=0)
    tuerblatt(b, -.45, .45, 0, HP, -.07, 'lack', SECHS)
    knauf(b, .36, 1.0, -.07)
    for s in (-1, 1):
        xa, xb = sorted((s * .45, s * .52))
        b.quader(xa, 0, -.10, xb, HP, -.02, 'weiss', ohne='hou')
        xa, xb = sorted((s * .52, s * WP / 2))
        b.viereck((xa, 0, -.07), (xb, 0, -.07), (xb, .72, -.07), (xa, .72, -.07), 'weiss')
        b.viereck((xa, .72, -.085), (xb, .72, -.085), (xb, HP, -.085), (xa, HP, -.085), 'glas')
        for y in (.72, 1.16, 1.60):
            b.viereck((xa, y - .012, -.078), (xb, y - .012, -.078), (xb, y + .012, -.078), (xa, y + .012, -.078), 'weiss')
    DX, DZ, DY = 1.15, 1.35, -.20
    b.quader(-DX, DY, 0, DX, -.05, DZ, 'ziegel', ohne='hou')
    b.quader(-DX - .03, -.05, 0, DX + .03, -.01, DZ + .03, 'diele', ohne='h')
    for s in (-1, 1):
        x = s * (DX - .12)
        b.quader(x - .065, -.01, DZ - .20, x + .065, 2.06, DZ - .07, 'weiss', ohne='ou')
        b.quader(x - .085, -.01, DZ - .22, x + .085, .10, DZ - .05, 'weiss', ohne='u')
        b.quader(x - .085, 1.98, DZ - .22, x + .085, 2.06, DZ - .05, 'weiss', ohne='o')
    b.quader(-DX, 2.06, 0, DX, 2.19, DZ, 'weiss', ohne='ho')
    xr, zr = DX + .07, DZ + .07
    b.viereck((-xr, 2.19, zr), (xr, 2.19, zr), (xr, 2.28, 0), (-xr, 2.28, 0), 'schindel')
    b.flaeche([(-xr, 2.19, 0), (-xr, 2.19, zr), (-xr, 2.28, 0)], 'weiss')
    b.flaeche([(xr, 2.19, zr), (xr, 2.19, 0), (xr, 2.28, 0)], 'weiss')
    b.viereck((-xr, 2.19, DZ), (xr, 2.19, DZ), (xr, 2.19, zr), (-xr, 2.19, zr), 'weiss')
    lampe(b, WP / 2 + .25, 1.70)
    briefkasten(b, -WP / 2 - .33, 1.08)

    WG, HG = 2.40, 2.13
    L = bogen('gerade', -WG / 2, WG / 2, 0, HG)
    b = K.teil('eg_tor', 'eg', art='tor', loch=L, sitz=.02, gewicht=.8, boden=1, breit=1)   # Garagentor aus vier Feldreihen, oben Fenster
    zarge(b, L, .09, breite=.10, bank=0)
    tuerblatt(b, -WG / 2, WG / 2, 0, HG, -.09, 'weiss', [(.03 + j * .49, .03 + i * .245, .48 + j * .49, .225 + i * .245) for i in range(3) for j in range(2)], glas=[(.04 + j * .24, .78, .24 + j * .24, .95) for j in range(4)])
    for i in range(1, 4):
        y = HG * i * .245 + .012
        b.viereck((-WG / 2, y - .008, -.088), (WG / 2, y - .008, -.088), (WG / 2, y + .008, -.088), (-WG / 2, y + .008, -.088), 'eisen')
    b.quader(-WG / 2 - .1, -.02, 0, WG / 2 + .1, 0, .7, 'beton', ohne='hu')

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=1.5)   # Kastengesims unter dem Dachüberstand, darunter das Friesbrett
    b.profil([(0, -.42), (.022, -.42), (.022, -.325), (.045, -.30), (.27, -.30), (.27, -.285), (.30, -.27), (.30, -.19), (0, -.02)], 0, 1.5, 'weiss')
    b = K.teil('ecke', 'ecke')               # Eckbrett
    b.quader(-.06, 0, 0, .06, 2.8, .026, 'weiss', ohne='hou')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # Betonsockel, darüber das Wasserbrett
    b.profil([(0, 0), (.012, 0), (.012, .36)], 0, 2.0, 'beton')
    b.profil([(.012, .36), (.05, .36), (.05, .44), (.035, .465), (0, .465)], 0, 2.0, 'weiss')

    # ---------- Dach und Anbauten ----------
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=1)   # gemauerter Kamin mit Kragschicht
    b.quader(-.30, -1.0, -.24, .30, 1.45, .24, 'ziegel', ohne='uo')
    b.quader(-.34, 1.45, -.28, .34, 1.55, .28, 'ziegel')
    b.quader(-.30, 1.55, -.24, .30, 1.62, .24, 'beton', ohne='u')
    b.dreh([(.11, 1.62), (.10, 1.86), (.07, 1.86), (.07, 1.70)], 0, 0, 6, 'ziegel')

    b = K.teil('anbau_fahne', 'anbau', hoehe=2.25, anteil=.05, geschosse='eg')   # Fahnenhalter mit leerer Stange
    b.quader(-.04, -.07, 0, .04, .07, .015, 'eisen', ohne='h')
    rohr(b, (0, 0, .01), (0, .95, 1.05), .028, 'weiss')
    b.dreh([(.0, 0), (.03, .02), (.03, .05), (.0, .07)], 0, 1.05, 6, 'zink', y0=.93)

    b = K.teil('anbau_schuessel', 'anbau', hoehe=2.2, anteil=.035, geschosse='og')   # Satellitenschüssel am Wandarm
    b.quader(-.05, -.06, 0, .05, .06, .012, 'zink', ohne='h')
    rohr(b, (0, 0, .01), (0, .0, .22), .03, 'zink')
    rohr(b, (0, -.02, .22), (0, .30, .22), .03, 'zink')
    cx, cy, cz, R = 0., .34, .26, .30
    ex, ey, nn = np.array((1., 0, 0)), np.array((0, .78, -.62)), np.array((0, .62, .78))   # Schüssel schaut schräg nach oben vorn
    mitte = np.array((cx, cy, cz))
    ring = [mitte + R * (math.cos(t) * ex + math.sin(t) * ey * 1.08) + nn * .07 for t in np.linspace(0, 2 * math.pi, 11)[:-1]]
    for i in range(10):
        p, q = ring[i], ring[(i + 1) % 10]
        b.flaeche([tuple(mitte), tuple(p), tuple(q)], 'zink')
        b.flaeche([tuple(mitte - nn * .02), tuple(q), tuple(p)], 'zink')
    rohr(b, tuple(mitte - ey * .3 + nn * .06), tuple(mitte - ey * .12 + nn * .34), .018, 'zink')
    b.quader(-.03, cy - .12 * .78 + .34 * .62 - .03, cz + .12 * .62 + .34 * .78 - .03, .03, cy - .12 * .78 + .34 * .62 + .04, cz + .12 * .62 + .34 * .78 + .05, 'klima')

    b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=.035, anteil=.10, geschosse='og')   # Klimagerät im unteren Flügel eines Fensters
    klima(b, 0, 0)

    b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.75)   # Fallrohr an der Hausecke, wird auf die Wandhöhe gedehnt
    b.quader(-.035, .12, .03, .035, 3.0, .10, 'weiss', ohne='ou')
    rohr(b, (0, .12, .065), (0, .02, .20), .07, 'weiss')
    for y in (.9, 2.1):
        b.quader(-.05, y, 0, .05, y + .03, .105, 'weiss', ohne='h')

    b = K.teil('dach_gaube', 'dach', art='gaube', gewicht=1)   # Giebelgaube: Ursprung auf der Dachfläche, der Körper läuft nach hinten in die Schräge
    gw, gh, gt = .62, 1.22, -2.5
    b.viereck((-gw, -.2, 0), (gw, -.2, 0), (gw, gh, 0), (-gw, gh, 0), 'brett')
    b.flaeche([(-gw, gh, 0), (gw, gh, 0), (0, gh + .46, 0)], 'brett')
    b.viereck((-gw, -.2, gt), (-gw, -.2, 0), (-gw, gh, 0), (-gw, gh, gt), 'brett')
    b.viereck((gw, -.2, 0), (gw, -.2, gt), (gw, gh, gt), (gw, gh, 0), 'brett')
    Lg = bogen('gerade', -.36, .36, .14, 1.10)
    b.quader(-.46, .06, 0, .46, 1.20, .03, 'weiss', ohne='h')
    b.viereck((-.36, .14, .032), (.36, .14, .032), (.36, 1.10, .032), (-.36, 1.10, .032), 'glas')
    b.quader(-.36, .60, .03, .36, .64, .045, 'weiss', ohne='hlr')
    for y in (.37, .87):
        b.viereck((-.36, y - .009, .036), (.36, y - .009, .036), (.36, y + .009, .036), (-.36, y + .009, .036), 'weiss')
    b.viereck((-.011, .14, .036), (.011, .14, .036), (.011, 1.10, .036), (-.011, 1.10, .036), 'weiss')
    ex, ey, fy, zv = gw + .16, gh - .12, gh + .50, .14
    b.viereck((-ex, ey, zv), (0, fy, zv), (0, fy, gt), (-ex, ey, gt), 'schindel')
    b.viereck((0, fy, zv), (ex, ey, zv), (ex, ey, gt), (0, fy, gt), 'schindel')
    b.viereck((0, fy - .05, zv), (-ex, ey - .05, zv), (-ex, ey - .05, 0), (0, fy - .05, 0), 'weiss')
    b.viereck((ex, ey - .05, zv), (0, fy - .05, zv), (0, fy - .05, 0), (ex, ey - .05, 0), 'weiss')
    b.viereck((-ex, ey - .05, zv), (0, fy - .05, zv), (0, fy, zv), (-ex, ey, zv), 'weiss')
    b.viereck((0, fy - .05, zv), (ex, ey - .05, zv), (ex, ey, zv), (0, fy, zv), 'weiss')
    b.viereck((-ex, ey - .05, gt), (-ex, ey - .05, zv), (-ex, ey, zv), (-ex, ey, gt), 'weiss')
    b.viereck((ex, ey - .05, zv), (ex, ey - .05, gt), (ex, ey, gt), (ex, ey, zv), 'weiss')

    # ---------- San Francisco: hohe schmale Fenster mit Verdachung, Erker, Portal, Konsolgesims, Ziergiebel ----------
    WS, HS = .78, 1.70

    def verdachung(b, xa, xb, yk):
        b.profil([(0, yk), (.05, yk), (.05, yk + .10), (.13, yk + .15), (.15, yk + .21), (0, yk + .24)], xa - .2, xb + .2, 'weiss', enden=True)
        for x in (xa - .09, xb + .09):
            konsole(b, x, yk + .02, .26, .11, .07, 'weiss', z0=.03)

    def bruestung(b, xa, xb):
        b.quader(xa - .12, -.47, 0, xb + .12, -.065, .018, 'weiss', ohne='h')
        b.quader(xa - .03, -.42, .018, xb + .03, -.115, .03, 'farbe', ohne='h')

    L = bogen('gerade', -WS / 2, WS / 2, 0, HS)
    b = K.teil('og_sf', 'og', loch=L, sitz=.50, gewicht=4, familie='sf')
    zarge(b, L, .06, breite=.12, vor=.03, kopf=0, bank=.06)
    fluegel(b, -WS / 2, WS / 2, 0, HS, .06)
    verdachung(b, -WS / 2, WS / 2, HS + .12)
    bruestung(b, -WS / 2, WS / 2)
    xr = WS + .06
    L = bogen('gerade', -xr, xr, 0, HS)
    b = K.teil('og_sf_paar', 'og', loch=L, sitz=.50, gewicht=1.4, familie='sf')
    zarge(b, L, .06, breite=.12, vor=.03, kopf=0, bank=.06)
    fluegel(b, -xr, -.06, 0, HS, .06)
    fluegel(b, .06, xr, 0, HS, .06)
    b.quader(-.06, 0, -.09, .06, HS, .03, 'weiss', ohne='hou')
    verdachung(b, -xr, xr, HS + .12)
    bruestung(b, -xr, xr)

    BW, BT = 2.9, .62
    xs = [(-BW / 2, 0), (-1.12, 0), (-.62, BT), (.62, BT), (1.12, 0), (BW / 2, 0)]

    def erker(name, art, BH, y0, y1, felder):
        """Erker mit drei Fenstern: füllt das Feld von Geschosslinie zu Geschosslinie, stapelt sich über die Geschosse"""
        b = K.teil(name, 'erker', art=art, breite=BW, gewicht=1)
        for (xa, za), (xb, zb) in ((xs[0], xs[1]), (xs[4], xs[5])):
            Ebene(b, xa, za, xb, zb).feld(0, 0, xb - xa, BH, 'brett')
        for (xa, za), (xb, zb) in zip(xs[1:4], xs[2:5]):
            E = Ebene(b, xa, za, xb, zb)
            fb = min(.80, E.l - .28)
            u0, u1 = (E.l - fb) / 2, (E.l + fb) / 2
            E.rahmen(0, .12, E.l, BH - .30, u0, y0, u1, y1, 'weiss')
            E.fenster(u0, y0, u1, y1, .05, 'weiss')
            for ya, yb in felder:
                E.kasten(u0 - .02, ya, u1 + .02, yb, 0, .016, 'farbe')
            E.kasten(u0 - .06, y0 - .06, u1 + .06, y0, 0, .035, 'weiss')
        band_xz(b, xs[1:5], [(0, 0), (.05, 0), (.05, .09), (.02, .12), (0, .12)], 'weiss')
        band_xz(b, xs[1:5], [(0, BH - .30), (.03, BH - .30), (.03, BH - .15), (.12, BH - .09), (.12, BH - .02), (0, BH)], 'weiss')
        b.flaeche([(x, BH, z) for x, z in xs[1:5]], 'weiss')
        b.flaeche([(x, 0, z) for x, z in reversed(xs[1:5])], 'weiss')
    erker('erker_sf', 'og', 3.3, .86, 2.66, [(.24, .70)])
    erker('erker_sf_eg', 'eg', 4.5, 1.86, 3.86, [(.24, .86), (.98, 1.68)])   # im Hochparterre: unten ein hoher Sockel mit zwei Reihen Füllungen

    SIMS_SF = [(z, y + .3) for z, y in [(0, -.80), (.03, -.80), (.03, -.74), (.05, -.72), (.05, -.70), (.03, -.68), (.03, -.30), (.08, -.26), (.34, -.26), (.34, -.20), (.42, -.12), (.42, -.04), (.38, 0), (0, 0)]]   # sitzt vor der Attika, 30 cm über der Wandkrone
    b = K.teil('erkerdach_sf', 'erkerdach', breite=BW)   # das Konsolgesims läuft um den Erker herum, darauf ein flaches Blechdach
    band_xz(b, xs[1:5], SIMS_SF, 'weiss')
    b.flaeche([(xs[1][0] - .38, .3, 0), (xs[2][0] - .2, .3, BT + .38), (xs[3][0] + .2, .3, BT + .38), (xs[4][0] + .38, .3, 0), (0, .52, 0)], 'zink')
    for x in (-.40, .40):
        konsole(b, x, .04, .40, .30, .09, 'weiss', z0=BT + .03)

    b = K.teil('treppe_sf', 'treppe', boden=1)   # Stufen zwischen gemauerten Wangen hinauf zum Hochparterre; die oberste Stufe liegt auf 1 m
    n, tr, pod, hw = 6, .27, .55, .72
    for i in range(n):
        za, zb = (0, pod) if i == 0 else (pod + (i - 1) * tr, pod + i * tr)
        y = 1. - i / n
        b.viereck((-.62, y, za), (-.62, y, zb + .02), (.62, y, zb + .02), (.62, y, za), 'beton')
        b.viereck((-.62, y - 1. / n, zb + .02), (.62, y - 1. / n, zb + .02), (.62, y, zb + .02), (-.62, y, zb + .02), 'beton')
    ze = pod + (n - 1) * tr
    for s in (-1, 1):
        xa, xb = sorted((s * .62, s * .80))
        ye = 1. / n + hw - .15
        prisma_x(b, xa, xb, [(0, 1. + hw), (pod, 1. + hw), (ze + .2, ye), (ze + .2, 0), (0, 0)], 'farbe', zu=False)
        prisma_x(b, xa - .025, xb + .025, [(0, 1.05 + hw), (pod, 1.05 + hw), (pod, 1. + hw), (0, 1. + hw)], 'weiss')
        prisma_x(b, xa - .025, xb + .025, [(pod, 1.05 + hw), (ze + .225, ye + .05), (ze + .225, ye), (pod, 1. + hw)], 'weiss')

    b = K.teil('keller_sf', 'keller', loch=bogen('gerade', -.36, .36, 0, .34), sitz=.14, gewicht=1)   # Lüftungsgitter des Untergeschosses
    b.quader(-.42, -.05, 0, .42, .39, .025, 'weiss', ohne='h')
    b.viereck((-.36, 0, .027), (.36, 0, .027), (.36, .34, .027), (-.36, .34, .027), 'gitter')

    WD, HD = 1.06, 2.40
    L = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    b = K.teil('eg_sf_tuer', 'eg', art='tuer', loch=L, sitz=.02, gewicht=2)   # zweiflügeliges Portal mit Oberlicht, Verdachung auf Konsolen, Stufen zwischen Wangen
    b.laibung(L, .16, 'weiss', unten=False)
    for s in (-1, 1):
        xa, xb = sorted((s * WD / 2, s * (WD / 2 + .2)))
        b.quader(xa, 0, 0, xb, HD + .05, .06, 'weiss', ohne='hu')
        konsole(b, s * (WD / 2 + .10), HD + .16, .38, .24, .09, 'weiss', z0=.06)
        xa, xb = sorted((0, s * WD / 2))
        tuerblatt(b, xa, xb, 0, 2.0, -.16, 'lack', [(.14, .06, .86, .40)], glas=[(.16, .48, .84, .92)])
        knauf(b, s * .07, 1.0, -.16)
    b.profil([(0, HD + .05), (.07, HD + .05), (.07, HD + .16), (.30, HD + .22), (.34, HD + .30), (.30, HD + .34), (0, HD + .36)], -WD / 2 - .34, WD / 2 + .34, 'weiss', enden=True)
    b.quader(-WD / 2, 2.0, -.17, WD / 2, 2.06, -.12, 'weiss', ohne='hlr')
    b.viereck((-WD / 2, 2.06, -.165), (WD / 2, 2.06, -.165), (WD / 2, HD, -.165), (-WD / 2, HD, -.165), 'glas')

    b = K.teil('sims_sf', 'sims', breite=1.2)   # schweres Konsolgesims mit Fries
    b.profil(SIMS_SF, 0, 1.2, 'weiss')
    for x in (.3, .9):
        konsole(b, x, .04, .40, .30, .09, 'weiss', z0=.03)
    b.quader(.42, -.34, .03, .78, -.06, .042, 'farbe', ohne='h')
    b.quader(0, -.34, .03, .18, -.06, .042, 'farbe', ohne='hl')
    b.quader(1.02, -.34, .03, 1.2, -.06, .042, 'farbe', ohne='hr')

    GB, GH = 6.4, 2.75
    b = K.teil('krone_sf', 'krone', breite=GB, gleich=1)   # Ziergiebel über der Schauseite: Schuppenschindeln, Ortgangbretter, Dachbodenfenster, dahinter ein Stück Satteldach
    zf = .06
    b.flaeche([(.05, .16, zf), (GB - .05, .16, zf), (GB / 2, GH, zf)], 'schuppen')
    b.profil([(0, 0), (.10, 0), (.14, .06), (.14, .14), (.06, .18), (0, .18)], 0, GB, 'weiss', enden=True)
    for s in (-1, 1):
        xe = GB / 2 + s * (GB / 2 + .26)
        rohr(b, (xe, -.02, .17), (GB / 2, GH + .04, .17), .07, 'weiss', d2=.26)
    b.quader(GB / 2 - .44, .52, zf, GB / 2 + .44, 1.60, zf + .035, 'weiss', ohne='h')
    b.viereck((GB / 2 - .34, .62, zf + .037), (GB / 2 + .34, .62, zf + .037), (GB / 2 + .34, 1.50, zf + .037), (GB / 2 - .34, 1.50, zf + .037), 'glas')
    b.viereck((GB / 2 - .34, 1.04, zf + .04), (GB / 2 + .34, 1.04, zf + .04), (GB / 2 + .34, 1.08, zf + .04), (GB / 2 - .34, 1.08, zf + .04), 'weiss')
    b.quader(GB / 2 - .22, GH - .92, zf + .1, GB / 2 + .22, GH - .80, zf + .16, 'weiss')     # Kehlbalken mit Hängesäule im Giebelspitz
    b.quader(GB / 2 - .04, GH - .92, zf + .11, GB / 2 + .04, GH - .15, zf + .15, 'weiss', ohne='ou')
    for i in range(9):   # Zierwerk im Giebelspitz: Stäbe unter dem Kehlbalken
        x = GB / 2 - .40 + i * .10
        blatt(b, [(x - .012, GH - 1.22 + abs(i - 4) * .05, zf + .12), (x + .012, GH - 1.22 + abs(i - 4) * .05, zf + .12), (x + .012, GH - .92, zf + .12), (x - .012, GH - .92, zf + .12)], 'weiss')
    b.quader(GB / 2 - .62, GH - 1.36, zf + .1, GB / 2 + .62, GH - 1.28, zf + .16, 'weiss', ohne='h')
    ex, ey, px, py, zv, zh = -.34, -.06, GB / 2, GH + .14, .34, -1.5
    b.viereck((ex, ey, zv), (px, py, zv), (px, py, zh), (ex, ey, zh), 'schindel')
    b.viereck((px, py, zv), (GB - ex, ey, zv), (GB - ex, ey, zh), (px, py, zh), 'schindel')
    b.viereck((px, py - .03, zv), (ex, ey - .03, zv), (ex, ey - .03, zf), (px, py - .03, zf), 'weiss')
    b.viereck((GB - ex, ey - .03, zv), (px, py - .03, zv), (px, py - .03, zf), (GB - ex, ey - .03, zf), 'weiss')
    b.flaeche([(GB, 0, zh), (0, 0, zh), (GB / 2, GH, zh)], 'zink')

    # ---------- Australien und Neuseeland: Veranda mit Zierfries und Wellblech, als Feld von Boden bis Decke ----------
    VW, VH, VT = 3.0, 3.0, 1.9

    def veranda(name, tuer, gewicht):
        b = K.teil(name, 'eg', art='tuer', voll=1, breite=VW, gewicht=gewicht, boden=1)
        E = Ebene(b, -VW / 2, 0, VW / 2, 0)
        if tuer:
            x0, x1, y0, y1 = -.46, .46, .18, 2.58
        else:
            x0, x1, y0, y1 = -WB / 2, WB / 2, .98, .98 + HB
        E.rahmen(0, 0, VW, VH, x0 + VW / 2, y0, x1 + VW / 2, y1, 'brett')
        L = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        if tuer:
            zarge(b, L, .07, breite=.11, bank=0)
            tuerblatt(b, x0, x1, y0, y0 + 2.05, -.07, 'lack', VIER)
            knauf(b, x1 - .09, y0 + 1.0, -.07)
            b.quader(x0, y0 + 2.05, -.085, x1, y0 + 2.10, -.03, 'weiss', ohne='hlr')
            b.viereck((x0, y0 + 2.10, -.08), (x1, y0 + 2.10, -.08), (x1, y1, -.08), (x0, y1, -.08), 'glas')
        else:
            zarge(b, L, .06, breite=.11)
            fluegel(b, x0, x1, y0, y1, .06, nx=2, ny=1)
        b.quader(-VW / 2, 0, 0, VW / 2, .16, VT, 'diele', ohne='hu')
        zp = VT - .11
        for s in (-1, 1):
            b.quader(s * VW / 2 - .05, .16, zp - .05, s * VW / 2 + .05, 2.30, zp + .05, 'weiss', ohne='ou')
            xc, yc, R = s * (VW / 2 - .05 - .36), 1.69, .36   # geschwungene Kopfstrebe: Viertelkreis vom Pfosten zum Fries
            bog = [(xc + s * r * math.cos(t), yc + r * math.sin(t), zp) for t in np.linspace(0, math.pi / 2, 6) for r in (R, R - .04)]
            for i in range(5):
                blatt(b, [bog[2 * i], bog[2 * i + 2], bog[2 * i + 3], bog[2 * i + 1]][::s], 'weiss')
            for g in (15, 30, 45, 60, 75):   # Zierwerk im Zwickel zwischen Bogen und Ecke, wie gegossene Eisenspitze
                t = math.radians(g)
                re = R / max(math.cos(t), math.sin(t))
                dx, dy = s * math.cos(t), math.sin(t)
                blatt(b, [(xc + dx * (R - .02) + dy * .011 * s, yc + dy * (R - .02) - abs(dx) * .011, zp), (xc + dx * re + dy * .011 * s, yc + dy * re - abs(dx) * .011, zp), (xc + dx * re - dy * .011 * s, yc + dy * re + abs(dx) * .011, zp), (xc + dx * (R - .02) - dy * .011 * s, yc + dy * (R - .02) + abs(dx) * .011, zp)], 'weiss')
        b.quader(-VW / 2, 2.30, zp - .06, VW / 2, 2.44, zp + .06, 'weiss', ohne='lr')
        b.quader(-VW / 2 + .05, 2.045, zp - .015, VW / 2 - .05, 2.07, zp + .015, 'weiss', ohne='lr')
        for i in range(17):   # Fries aus Stäbchen zwischen den Pfosten
            x = -1.36 + i * .17
            blatt(b, [(x - .016, 2.07, zp), (x + .016, 2.07, zp), (x + .016, 2.30, zp), (x - .016, 2.30, zp)], 'weiss')
        for i in range(16):   # Zackenkante unter dem Fries
            x = -1.275 + i * .17
            blatt(b, [(x - .055, 2.045, zp), (x + .055, 2.045, zp), (x, 1.965, zp)], 'weiss')
        b.profil([(VT + .12, 2.20), (VT + .04, 2.36), (VT - .16, 2.50), (VT - .50, 2.60), (0, 2.86)], -VW / 2, VW / 2, 'blech')   # Wellblech mit rund abfallender Traufe
        b.profil([(0, 2.83), (VT - .50, 2.57), (VT - .16, 2.47), (VT + .04, 2.33), (VT + .12, 2.17)], -VW / 2, VW / 2, 'blech')
        return b
    veranda('eg_veranda', False, 2.6)
    veranda('eg_veranda_tuer', True, 1)

    # ---------- Kacheln und Regeln ----------
    kachel(K, 'wand', 'brown_planks_05', 1.0, hell=.82)
    eigene_kachel(K, 'dach', 'nordamerika_schindel', 2.24)
    eigene_kachel(K, 'blech', 'nordamerika_wellblech', 1.524)
    US = {
        'feld': [2.6, 3.5], 'geschoss': 3.0, 'erdgeschoss': 3.2, 'rand': .5,
        'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .12, 'algen': .1, 'flecken': .25},
        'farben': {'wand': ['#e9e7e0', '#e4ddc8', '#9aa1a3', '#7f93a3', '#cbbd9f', '#e6d9a4', '#a3ad94', '#566a7d', '#8c3b32', '#b9b2a4', '#dfe3e6', '#6f7f6c'], 'akzent': ['#1c1c1e', '#1f3a2c', '#27364a', '#5b1f1f', '#3a2a1c', '#2c2f36']},
        'dach': {'form': 'sattel', 'neigung': 32, 'ueberstand': .32, 'ortgang': .3, 'kachel': 'dach', 'farbe': '#ffffff', 'kamine': .7, 'gauben': {'anteil': .4, 'abstand': 4.2, 'hoch': .22}},
        'haus': {'breite': [8, 13], 'traufsprung': .5},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .6, 'tueren': {'abstand': 16, 'mitte': .6, 'wand': 3.2},
    }
    SF = {
        'feld': [2.5, 3.3], 'geschoss': 3.3, 'erdgeschoss': 3.6, 'rand': .35,
        'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .15, 'algen': .1, 'flecken': .3},
        'farben': {'wand': ['#e8c9a0', '#b7cfd8', '#d9b4b6', '#c9d6b0', '#f0e2a8', '#b9a9c9', '#9fc0b4', '#e6dfd0', '#8fa9c2', '#d99a7e', '#cfc0a4'], 'akzent': ['#7a2f2a', '#2c4a5a', '#3d3a34', '#4c3f6e', '#1f4a3a', '#8a5a1c']},
        'dach': {'form': 'flach', 'neigung': 30, 'ueberstand': .3, 'kachel': 'dach', 'farbe': '#ffffff', 'kamine': .3, 'attika': .3},
        'haus': {'breite': [6.2, 8], 'traufsprung': .7},
        'hochparterre': [.7, 1.2], 'erker': {'anteil': .92, 'von': 0, 'bis': 9, 'spalte': 'seite'},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': .6, 'symmetrie': 0, 'tueren': {'abstand': 9, 'mitte': 0, 'wand': 3},
    }
    AU = {
        'feld': [2.7, 3.4], 'geschoss': 3.0, 'erdgeschoss': 3.2, 'rand': .3,
        'wand': {'kachel': 'wand', 'abplatzen': 0, 'feucht': .15, 'algen': .12, 'flecken': .35},
        'farben': {'wand': ['#e8dfc4', '#ecebe6', '#b9c7a8', '#a9b8c2', '#d2b47c', '#c99a86', '#ddd3bd', '#8f9a8c'], 'akzent': ['#254a34', '#6e2420', '#27364a', '#2c2f36', '#5a3a22']},
        'dach': {'form': 'walm', 'neigung': 27, 'ueberstand': .42, 'kachel': 'blech', 'farbe': '#ffffff', 'kamine': .6},
        'haus': {'breite': [5.5, 12], 'traufsprung': .4},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .4, 'tueren': {'abstand': 2.2, 'mitte': 0, 'wand': 3},   # so eng, dass jedes Feld der Straßenseite ein Verandafeld wird
    }
    N_US = ['og_a', 'og_paar', 'eg_fenster', 'eg_paar', 'eg_tuer', 'eg_portikus', 'eg_tor', 'sims', 'ecke', 'sockel', 'dach_kamin', 'dach_gaube', 'anbau_klima', 'anbau_rohr', 'anbau_fahne', 'anbau_schuessel']
    N_AU = ['og_a', 'eg_fenster', 'eg_paar', 'eg_veranda', 'eg_veranda_tuer', 'sims', 'ecke', 'sockel', 'dach_kamin', 'anbau_klima', 'anbau_rohr', 'anbau_schuessel']
    N_SF = ['og_sf', 'og_sf_paar', 'erker_sf', 'erker_sf_eg', 'erkerdach_sf', 'eg_b', 'eg_sf_tuer', 'treppe_sf', 'keller_sf', 'sims_sf', 'ecke', 'sockel', 'krone_sf', 'dach_kamin', 'anbau_schuessel', 'anbau_rohr']
    da = set(N_SF) if was == 'sf' else set(N_US) | set(N_AU)
    K.teile = [t for t in K.teile if t.name in da]
    if was == 'sf':
        del K.kacheln['blech']
    K.regeln = SF if was == 'sf' else US
    if ROH:
        return roh(K, BILD)
    K.fertig(BILD)
    if was == 'sf':
        spielart(K, 'nordamerika_sf', N_SF, SF, ['wand', 'dach'], {'treppe_sf': {'oben': 1.0}})
        spielarten_fertig(['nordamerika_sf'])
    else:
        spielart(K, 'nordamerika', N_US, US, ['wand', 'dach'])
        spielart(K, 'nordamerika_aus', N_AU, AU, ['wand', 'blech'])
        spielarten_fertig(['nordamerika_aus', 'nordamerika'])


# ====================================================================================================================
# Teile-Bilder 3 und 4: Stadt (Reihenhäuser und Mietshäuser New Yorks und Bostons) und Hauptstraße (Geschäftshäuser mit Ladenfronten)
# ====================================================================================================================
def stadt(was):
    """was = 'ny': Reihenhäuser und Mietshäuser; 'main': Geschäftshäuser der Hauptstraße in einem eigenen Teile-Bild"""
    K = Bausatz('nordamerika_stadt' if was == 'ny' else 'nordamerika_main', LIB, AUS)
    K.schnell = K.schnell or VIERTEL
    K.foto('stein', 'old_sandstone_02', 1.53, tint='akzent', hell=.80, schmutz=.6, var=.08, streifen=.45, relief=.5, kante=.006)
    K.lack('blech', 'PaintedWood009C', 1.1, tint='akzent', hell=.78, schmutz=.5, abrieb=.15)
    K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.07, schmutz=.3, abrieb=.15)
    K.lack('tuer', 'PaintedWood009C', 1.1, tint=None, hell=.05, schmutz=.3, abrieb=.2)
    K.foto('tuerrot', 'PaintedWood009C', 1.1, hell=.09, farbe=(1., .28, .22), schmutz=.3, var=.05, streifen=.1, relief=.5, kante=.003)
    K.farbton('leib', (.72, .72, .72), rau=.85, tint='wand', schmutz=.5)
    K.foto('ziegel', 'Bricks101', 2.0, schmutz=.6, var=.1, streifen=.35, relief=1.1, kante=.004, dichte=.42)
    K.foto('beton', 'Concrete036', 2.0, hell=.34, schmutz=.6, var=.1, streifen=.4, relief=.6, kante=.006, dichte=.6)
    K.foto('holz', 'weathered_planks', 2.0, schmutz=.5, var=.1, streifen=.4, relief=1., kante=0, dichte=.4)
    K.glas('glas', vorhang=.6)
    K.glas('schau', vorhang=0., dichte=.3)
    K.eisen('eisen')
    K.farbton('dunkel', (.03, .03, .035), rau=.8, dichte=.3)
    K.farbton('schild_a', (.045, .07, .055), rau=.5)
    K.farbton('schild_b', (.16, .035, .03), rau=.5)
    K.farbton('schild_c', (.04, .055, .10), rau=.5)
    K.farbton('gold', (.72, .58, .28), rau=.35, schmutz=.2)
    K.farbton('stoff', (.78, .78, .78), rau=.9, tint='akzent', schmutz=.5, dichte=.5)
    K.farbton('klima', (.60, .59, .55), rau=.6)
    K.lack('gitter', 'PaintedWood009C', 1.1, tint=None, hell=.40, lamellen=.02, abrieb=0)
    K.lack('weiss', 'PaintedWood009C', 1.1, tint=None, hell=.78, schmutz=.45, abrieb=.2)
    K.farbton('zink', (.50, .52, .54), rau=.45, schmutz=.4, dichte=.4)
    T = .12

    # ---------- hohe Schiebefenster: Steinsturz, Steinbogen mit Schlussstein, Gewände mit Verdachung ----------
    def bank(b, w):
        b.profil([(0, -.13), (.06, -.13), (.085, -.02), (.085, .0), (0, .012)], -w / 2 - .09, w / 2 + .09, 'stein', enden=True)

    def haube(b, w, yk, tief=.20):
        b.profil([(0, yk), (.05, yk), (.05, yk + .07), (tief - .03, yk + .11), (tief, yk + .17), (tief - .03, yk + .20), (0, yk + .20)], -w / 2 - .26, w / 2 + .26, 'stein', enden=True)
        for s in (-1, 1):
            konsole(b, s * (w / 2 + .12), yk + .07, .30, tief - .06, .08, 'stein', z0=.05)

    def fenster_ny(name, rolle, sitz, w, h, kopf, **meta):
        L = bogen('segment', -w / 2, w / 2, 0, h - .15, stich=.15) if kopf == 'bogen' else bogen('gerade', -w / 2, w / 2, 0, h)
        b = K.teil(name, rolle, loch=L, sitz=sitz, **meta)
        if kopf == 'sturz':
            b.laibung(L, T, 'leib')
            b.quader(-w / 2 - .13, h, 0, w / 2 + .13, h + .24, .03, 'stein', ohne='h')
            b.profil([(0, h + .24), (.05, h + .24), (.08, h + .28), (.08, h + .30), (0, h + .31)], -w / 2 - .15, w / 2 + .15, 'stein', enden=True)
        elif kopf == 'bogen':
            b.zug([(.15, 0), (.15, .045), (0, .045), (0, -T)], L[1:] + L[:1], 'stein', zu=False)
            b.quader(-.085, h - .03, 0, .085, h + .22, .085, 'stein', ohne='hu')
        else:
            b.zug([(.15, 0), (.15, .05), (0, .05), (0, -T)], L[1:] + L[:1], 'stein', zu=False)
            haube(b, w, h + .15)
        b.fenster(L, T, 'rahmen', 'glas', nx=1, ny=2, rb=.05, sb=.045, rt=.05)
        bank(b, w + (0 if kopf == 'sturz' else .3))
        return b
    fenster_ny('og_sturz', 'og', .52, .96, 1.74, 'sturz', gewicht=5, familie='sturz')
    fenster_ny('og_bogen', 'og', .52, .96, 1.78, 'bogen', gewicht=3, familie='bogen')
    fenster_ny('og_edel', 'og', .48, .96, 1.74, 'haube', gewicht=1, edel=1)
    fenster_ny('eg_fenster', 'eg', .40, 1.0, 2.05, 'haube', art='fenster', gewicht=3)

    # ---------- Feuerleiter: Fenster mit Eisenpodest, Geländer und steiler Treppe zum nächsten Podest ----------
    b = fenster_ny('og_leiter', 'og', .52, .96, 1.74, 'sturz', balkon=1, gewicht=1)
    yb, x0, x1, z1 = -.34, -1.2, 1.2, .92
    for z in (.03, z1):
        rohr(b, (x0, yb, z), (x1, yb, z), .05, 'eisen')
    for x in (x0, x1):
        rohr(b, (x, yb, .03), (x, yb, z1), .05, 'eisen')
        for y in (yb + .5, yb + .95):
            rohr(b, (x, y, .03), (x, y, z1), .03, 'eisen')
        for z in (.33, .63):
            rohr(b, (x, yb, z), (x, yb + .95, z), .02, 'eisen')
    for i in range(8):
        z = .09 + i * .104
        blatt(b, [(x0, yb + .02, z), (x1, yb + .02, z), (x1, yb + .02, z + .055), (x0, yb + .02, z + .055)], 'eisen')
    for y in (yb + .5, yb + .95):
        rohr(b, (x0, y, z1), (x1, y, z1), .03, 'eisen')
    for i in range(9):
        x = x0 + i * (x1 - x0) / 8
        rohr(b, (x, yb, z1), (x, yb + .95, z1), .03 if i in (0, 8) else .02, 'eisen')
    for x in (-1.0, 1.0):
        rohr(b, (x, yb, z1 - .1), (x, yb - .78, .03), .035, 'eisen')
    xa, xe, steig = .85, -.85, 3.4
    for z in (.50, .88):
        rohr(b, (xa, yb, z), (xe, yb + steig, z), .03, 'eisen', d2=.12)
    rohr(b, (xa, yb + .85, .88), (xe, yb + steig + .85, .88), .03, 'eisen')
    for f in (.02, .5, .98):
        rohr(b, (xa + (xe - xa) * f, yb + steig * f, .88), (xa + (xe - xa) * f, yb + steig * f + .85, .88), .02, 'eisen')
    for j in range(12):
        f = (j + .5) / 12
        x, y = xa + (xe - xa) * f, yb + steig * f
        blatt(b, [(x - .09, y, .50), (x + .09, y, .50), (x + .09, y, .88), (x - .09, y, .88)], 'eisen')

    # ---------- Türen ----------
    WD, HD = 1.36, 2.46
    L = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=L, sitz=.02, gewicht=2, breit=1)   # zweiflügeliges Portal mit Oberlicht in tiefem Steingewände, Verdachung auf Konsolen
    b.laibung(L, .26, 'stein', unten=False)
    for s in (-1, 1):
        xa, xb = sorted((s * WD / 2, s * (WD / 2 + .24)))
        b.quader(xa, 0, 0, xb, HD, .07, 'stein', ohne='hu')
        konsole(b, s * (WD / 2 + .12), HD + .12, .44, .28, .12, 'stein', z0=.07)
        xa, xb = sorted((0, s * WD / 2))
        tuerblatt(b, xa, xb, 0, 2.02, -.26, 'tuer', [(.14, .06, .86, .36)], glas=[(.18, .44, .82, .93)])
        knauf(b, s * .07, 1.02, -.26)
    b.quader(-WD / 2 - .24, HD, 0, WD / 2 + .24, HD + .12, .07, 'stein', ohne='hu')
    y = HD + .12
    b.profil([(0, y), (.09, y), (.09, y + .05), (.33, y + .10), (.37, y + .15), (.33, y + .18), (0, y + .18)], -WD / 2 - .36, WD / 2 + .36, 'stein', enden=True)
    b.quader(-WD / 2, 2.02, -.27, WD / 2, 2.08, -.21, 'tuer', ohne='hlr')
    b.viereck((-WD / 2, 2.08, -.255), (WD / 2, 2.08, -.255), (WD / 2, HD, -.255), (-WD / 2, HD, -.255), 'glas')

    WE, HE = .96, 2.40
    L = bogen('gerade', -WE / 2, WE / 2, 0, HE)
    b = K.teil('eg_tuer_b', 'eg', art='tuer', loch=L, sitz=.02, gewicht=1)   # schlichte Haustür des Mietshauses mit Oberlicht und Steinsturz
    b.laibung(L, .14, 'leib', unten=False)
    tuerblatt(b, -WE / 2, WE / 2, 0, 2.02, -.14, 'tuerrot', [(.12, .06, .88, .36)], glas=[(.16, .46, .84, .93)])
    knauf(b, WE / 2 - .09, 1.02, -.14)
    b.quader(-WE / 2, 2.02, -.15, WE / 2, 2.08, -.10, 'tuerrot', ohne='hlr')
    b.viereck((-WE / 2, 2.08, -.135), (WE / 2, 2.08, -.135), (WE / 2, HE, -.135), (-WE / 2, HE, -.135), 'glas')
    b.quader(-WE / 2 - .13, HE, 0, WE / 2 + .13, HE + .24, .03, 'stein', ohne='h')
    b.profil([(0, HE + .24), (.05, HE + .24), (.08, HE + .28), (.08, HE + .30), (0, HE + .31)], -WE / 2 - .15, WE / 2 + .15, 'stein', enden=True)
    lampe(b, WE / 2 + .28, 1.85)

    # ---------- Freitreppe (Stoop): Steinstufen zwischen niedrigen Wangen, Antrittspfosten, Eisengeländer, Gittertür zum Untergeschoss ----------
    b = K.teil('treppe', 'treppe', boden=1, gewicht=1)
    n, tr, pod, SH, hw = 7, .26, .70, 1.30, .22
    for i in range(n):
        za, zb = (0, pod) if i == 0 else (pod + (i - 1) * tr, pod + i * tr)
        y = SH * (1 - i / n)
        b.viereck((-.78, y, za), (-.78, y, zb + .025), (.78, y, zb + .025), (.78, y, za), 'stein')
        b.viereck((-.78, y - SH / n, zb + .025), (.78, y - SH / n, zb + .025), (.78, y, zb + .025), (-.78, y, zb + .025), 'stein')
    ze = pod + (n - 1) * tr
    for s in (-1, 1):
        xa, xb = sorted((s * .78, s * 1.0))
        prisma_x(b, xa, xb, [(0, SH + hw), (pod, SH + hw), (ze, SH / n + hw), (ze, 0), (0, 0)], 'stein', zu=False)
        b.quader(xa - .04, 0, ze, xb + .04, .98, ze + .30, 'stein', ohne='u')
        b.quader(xa - .07, .98, ze - .03, xb + .07, 1.06, ze + .33, 'stein')
        xm, gh = s * .89, .80
        rohr(b, (xm, SH + hw + gh, .04), (xm, SH + hw + gh, pod), .045, 'eisen')
        rohr(b, (xm, SH + hw + gh, pod), (xm, 1.06 + .12, ze + .15), .045, 'eisen')
        for z in (.10, .40, .70):
            rohr(b, (xm, SH + hw, z), (xm, SH + hw + gh, z), .022, 'eisen')
        for j in range(8):
            f = (j + .5) / 8
            z, y = pod + f * (ze - pod), SH + hw + f * (SH / n - SH)
            rohr(b, (xm, y, z), (xm, SH + hw + gh + f * (1.18 - SH - hw - gh), pod + f * (ze + .15 - pod)), .022, 'eisen')
    b.flaeche([(-1.004, 1.12, .14), (-1.004, 1.12, .76), (-1.004, 0, .76), (-1.004, 0, .14)], 'dunkel')
    for z in (.14, .26, .38, .50, .62, .76):
        rohr(b, (-1.02, 0, z), (-1.02, 1.12, z), .025, 'eisen')
    rohr(b, (-1.02, 1.12, .14), (-1.02, 1.12, .76), .03, 'eisen')

    L = bogen('gerade', -.42, .42, 0, .50)
    b = K.teil('keller', 'keller', loch=L, sitz=.30, gewicht=1)   # vergittertes Fenster des Untergeschosses
    b.laibung(L, T, 'leib')
    b.fenster(L, T, 'rahmen', 'glas', nx=2, ny=1, rb=.04, sb=.03, rt=.04)
    b.quader(-.50, .50, 0, .50, .64, .03, 'stein', ohne='h')
    b.gitter(-.42, 0, .42, .50, .02, 6, 2, 'eisen')

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=1.2)   # schweres Konsolgesims aus Blech: sitzt vor der Attika, darum reicht es über die Wandkrone hinaus
    b.profil([(0, -.52), (.035, -.52), (.035, -.49), (.06, -.47), (.06, -.44), (.035, -.42), (.035, -.06), (.09, -.02), (.44, -.02), (.44, .06), (.54, .18), (.54, .26), (.49, .31), (0, .31)], 0, 1.2, 'blech')
    for x in (.3, .9):
        konsole(b, x, -.02, .40, .38, .11, 'blech', z0=.035)
    b.quader(.44, -.37, .035, .76, -.11, .05, 'blech', ohne='h')
    b.quader(0, -.37, .035, .16, -.11, .05, 'blech', ohne='hl')
    b.quader(1.04, -.37, .035, 1.2, -.11, .05, 'blech', ohne='hr')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
    b.profil([(0, 0), (.06, 0), (.06, .47), (.03, .55), (0, .55)], 0, 2.0, 'stein')
    b = K.teil('band', 'band', breite=2.0)
    b.profil([(0, -.10), (.05, -.10), (.07, -.02), (.07, .04), (.03, .08), (0, .08)], 0, 2.0, 'stein')

    # ---------- Dach: Wassertank auf Stahlbeinen, Treppenhaus, Kamin ----------
    b = K.teil('dach_tank', 'dach', art='tank', nur='flach', gewicht=.3)
    for sx in (-1, 1):
        for sz in (-1, 1):
            rohr(b, (sx * .95, -.3, sz * .95), (sx * .80, 2.3, sz * .80), .12, 'eisen')
    for s in (-1, 1):
        rohr(b, (-.88, 1.15, s * .87), (.88, 1.15, s * .87), .08, 'eisen')
        rohr(b, (s * .87, 1.15, -.88), (s * .87, 1.15, .88), .08, 'eisen')
        rohr(b, (-.93, .1, s * .93), (.82, 2.2, s * .82), .05, 'eisen')
    b.quader(-1.0, 2.3, -1.0, 1.0, 2.42, 1.0, 'holz', ohne='o')
    b.dreh([(1.22, 2.42), (1.22, 5.3)], 0, 0, 12, 'holz')
    b.dreh([(1.34, 5.3), (0, 6.05)], 0, 0, 12, 'zink')
    for y in (2.85, 3.85, 4.8):
        b.dreh([(1.236, y), (1.236, y + .05)], 0, 0, 12, 'eisen')

    b = K.teil('dach_haus', 'dach', art='aufgang', nur='flach', gewicht=1)
    b.quader(-1.2, -.3, -1.4, 1.2, 2.3, 1.4, 'ziegel', ohne='uo')
    b.quader(-1.28, 2.3, -1.48, 1.28, 2.42, 1.48, 'zink', ohne='u')
    b.quader(-.45, 0, 1.4, .45, 2.0, 1.43, 'tuer', ohne='hu')

    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=2)
    b.quader(-.30, -1.0, -.24, .30, 1.45, .24, 'ziegel', ohne='uo')
    b.quader(-.34, 1.45, -.28, .34, 1.55, .28, 'ziegel')
    b.quader(-.30, 1.55, -.24, .30, 1.62, .24, 'beton', ohne='u')
    b.dreh([(.11, 1.62), (.10, 1.86), (.07, 1.86), (.07, 1.70)], 0, 0, 6, 'ziegel')

    b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=.035, anteil=.14, geschosse='og')
    klima(b, 0, 0, z0=-.10)
    b = K.teil('anbau_fahne', 'anbau', hoehe=2.6, anteil=.04, geschosse='eg')
    b.quader(-.04, -.07, 0, .04, .07, .015, 'eisen', ohne='h')
    rohr(b, (0, 0, .01), (0, .95, 1.05), .028, 'weiss')
    b.dreh([(.0, 0), (.03, .02), (.03, .05), (.0, .07)], 0, 1.05, 6, 'zink', y0=.93)

    # ---------- Ladenfront der Hauptstraße: füllt das Feld vom Boden bis zur Geschosslinie ----------
    LW, LH = 3.6, 4.2

    def laden_us(name, text, schild, markise, gewicht):
        b = K.teil(name, 'eg', art='laden', voll=1, breite=LW, gewicht=gewicht, boden=1)
        xp, ys, yo, zg = LW / 2 - .24, 3.30, 3.95, -.03
        for s in (-1, 1):
            xa, xb = sorted((s * xp, s * LW / 2))
            b.quader(xa, 0, zg, xb, ys, .06, 'blech', ohne='hu')
            b.quader(xa, 0, .06, xb, .46, .09, 'blech', ohne='hu')
            b.quader(xa, ys - .22, .06, xb, ys, .10, 'blech', ohne='h')
            b.quader(xa + .06, .58, .06, xb - .06, ys - .34, .075, 'blech', ohne='h')
            xa, xb = sorted((s * .55, s * xp))                     # Schaufenster über einem Feld aus Füllungen
            b.viereck((xa, 0, .0), (xb, 0, .0), (xb, .50, .0), (xa, .50, .0), 'blech')
            b.quader(xa + .08, .08, .0, xb - .08, .42, .018, 'blech', ohne='h')
            b.quader(xa, .50, zg, xb, .56, .03, 'rahmen', ohne='hlr')
            b.viereck((xa, .50, .0), (xb, .50, .0), (xb, .50, zg), (xa, .50, zg), 'rahmen')
            b.viereck((xa, .56, zg), (xb, .56, zg), (xb, 2.72, zg), (xa, 2.72, zg), 'schau')
            E = Ebene(b, s * .55, zg, s * .44, -.85) if s < 0 else Ebene(b, .44, -.85, .55, zg)   # Glaswangen des zurückgesetzten Eingangs
            E.feld(0, 0, E.l, .50, 'blech')
            E.feld(0, .50, E.l, 2.72, 'schau')
        b.viereck((-.44, 0, -.85), (.44, 0, -.85), (.44, 2.72, -.85), (-.44, 2.72, -.85), 'rahmen')
        tuerblatt(b, -.40, .40, .02, 2.10, -.845, 'tuer', [(.1, .05, .9, .28)], glas=[(.14, .34, .86, .94)])
        b.viereck((-.40, 2.16, -.84), (.40, 2.16, -.84), (.40, 2.68, -.84), (-.40, 2.68, -.84), 'glas')
        knauf(b, .31, 1.05, -.83)
        b.viereck((-.55, .02, -.85), (-.55, .02, 0), (.55, .02, 0), (.55, .02, -.85), 'beton')
        b.viereck((-.55, 2.72, 0), (-.55, 2.72, -.85), (.55, 2.72, -.85), (.55, 2.72, 0), 'blech')
        b.quader(-xp, 2.72, zg - .02, xp, 2.78, .04, 'blech', ohne='hlr')
        b.viereck((-xp, 2.78, zg), (xp, 2.78, zg), (xp, ys, zg), (-xp, ys, zg), 'glas')    # Oberlichtband mit Sprossen
        for i in range(1, 7):
            x = -xp + i * 2 * xp / 7
            b.viereck((x - .02, 2.78, zg + .01), (x + .02, 2.78, zg + .01), (x + .02, ys, zg + .01), (x - .02, ys, zg + .01), 'rahmen')
        b.quader(-LW / 2, ys, zg, LW / 2, yo, .10, schild, ohne='hlr')
        b.quader(-LW / 2 + .12, ys + .08, .10, LW / 2 - .12, yo - .08, .112, schild, ohne='h')
        b.profil([(0, yo), (.12, yo), (.12, yo + .04), (.20, yo + .09), (.25, yo + .17), (.25, yo + .21), (.21, LH), (0, LH)], -LW / 2, LW / 2, 'blech')
        if text:
            schrift(b, text, 0, ys + .19, .114, .27, 'gold', breit=LW - 1.1)
        if markise:
            xm, ya, yu, zu_ = LW / 2 - .08, ys - .04, 2.56, 1.45
            blatt(b, [(-xm, yu, zu_), (xm, yu, zu_), (xm, ya, .11), (-xm, ya, .11)], 'stoff')
            blatt(b, [(-xm, yu - .22, zu_), (xm, yu - .22, zu_), (xm, yu, zu_), (-xm, yu, zu_)], 'stoff')
            for s in (-1, 1):
                blatt(b, [(s * xm, yu, zu_), (s * xm, ya, .11), (s * xm, yu, .11)], 'stoff')
                rohr(b, (s * (xm - .03), yu + .01, .08), (s * (xm - .03), yu + .01, zu_), .025, 'eisen')
        return b
    laden_us('eg_laden_a', 'CAFE', 'schild_a', True, 1.5)
    laden_us('eg_laden_b', 'BOOKS', 'schild_b', False, 1.5)
    laden_us('eg_laden_c', 'MARKET', 'schild_c', True, 1.5)

    # ---------- Kacheln und Regeln ----------
    kachel(K, 'ziegel', 'Bricks101', 2.0, hell=.82)
    kachel(K, 'braun', 'plastered_wall', 2.0, hell=.82)   # Brownstone ist glatt wie Putz, die Fugen sieht man kaum
    kachel(K, 'flach', 'bitumen', 10.0)
    AKZ = ['#6a4636', '#b5ad9c', '#d6cdb6', '#5c4034', '#2b2624', '#8a8780', '#5a2620', '#7a5a48']
    NY = {
        'feld': [2.6, 3.3], 'geschoss': 3.3, 'erdgeschoss': 3.6, 'rand': .4,
        'wand': {'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .3, 'algen': .08, 'flecken': .35},
        'waende': [{'name': 'braun', 'kachel': 'braun', 'abplatzen': 0, 'feucht': .2, 'algen': .05, 'flecken': .18, 'gewicht': .7, 'farben': ['#56463e', '#4d3f38', '#5e4c42', '#52433c', '#483c36', '#655246']}],
        'farben': {'wand': ['#733a30', '#663229', '#7a4036', '#5c302a', '#7e4638', '#6c3c32', '#855242', '#603830', '#8f8876', '#a9a59b'], 'akzent': AKZ},
        'dach': {'form': 'flach', 'neigung': 0, 'ueberstand': 0, 'kachel': 'flach', 'farbe': '#ffffff', 'kamine': 1.2, 'attika': .3},
        'haus': {'breite': [5.6, 7.6], 'traufsprung': .5},
        'hochparterre': [1.0, 1.6], 'balkon': .3, 'balkonGeschosse': [1, 2, 3, 4, 5, 6, 7], 'edel': .5, 'band': .45, 'dg': 0, 'krone': 0, 'symmetrie': 0,
        'tueren': {'abstand': 7, 'mitte': 0, 'wand': 3}, 'brandwand': {'farbe': '#6f4638'},
    }
    MAIN = dict(NY)
    MAIN.update({'feld': [3.3, 4.3], 'geschoss': 3.4, 'erdgeschoss': 4.2, 'haus': {'breite': [7, 12], 'traufsprung': .8}, 'balkon': .12, 'edel': 0, 'band': 0, 'tueren': {'abstand': 13, 'mitte': 0, 'wand': 3}, 'glas': {'spiegel': .12},   # Schaufenster dunkel wie ein Blick in den Laden, nicht milchig vom Himmel
                 'farben': {'wand': ['#733a30', '#663229', '#7a4036', '#7e4638', '#855242', '#8f8876', '#a9a59b', '#8c857c', '#603830', '#978c74'], 'akzent': ['#27382c', '#d6cdb6', '#2b2624', '#5a2620', '#b5ad9c', '#26324a', '#6a4636']}})
    del MAIN['hochparterre'], MAIN['waende']
    N_NY = ['og_sturz', 'og_bogen', 'og_edel', 'og_leiter', 'eg_fenster', 'eg_tuer', 'eg_tuer_b', 'treppe', 'keller', 'sims', 'sockel', 'band', 'dach_tank', 'dach_haus', 'dach_kamin', 'anbau_klima', 'anbau_fahne']
    N_MAIN = ['og_bogen', 'og_sturz', 'og_leiter', 'eg_laden_a', 'eg_laden_b', 'eg_laden_c', 'eg_tuer_b', 'sims', 'dach_tank', 'dach_haus', 'dach_kamin', 'anbau_klima', 'anbau_fahne']
    K.teile = [t for t in K.teile if t.name in (N_NY if was == 'ny' else N_MAIN)]
    if was == 'main':
        K.quellen['schrift'] = {'id': 'Bfont', 'quelle': 'https://www.blender.org (eingebaute Schrift für die Ladenschilder, abgeleitet von Bitstream Vera Sans)', 'lizenz': 'Bitstream Vera (frei, ähnlich MIT)'}
    if was == 'main':
        del K.kacheln['braun']
    K.regeln = NY if was == 'ny' else MAIN
    if ROH:
        return roh(K, BILD)
    K.fertig(BILD)
    hoch = {'treppe': {'oben': SH}, 'og_leiter': {'oben': 2.05}}   # Geländer und Leiter zählen nicht zur Höhe, nach der das Teil eingepasst wird
    if was == 'ny':
        spielart(K, 'nordamerika_stadt', N_NY, NY, ['ziegel', 'braun', 'flach'], hoch)
    else:
        spielart(K, 'nordamerika_main', N_MAIN, MAIN, ['ziegel', 'flach'], hoch)
    spielarten_fertig([K.name])


for was, bau in (('holz', lambda: holz('us')), ('sf', lambda: holz('sf')), ('stadt', lambda: stadt('ny')), ('main', lambda: stadt('main'))):
    if NUR == was:
        bau()
