# Bausatz Norden (Norwegen, Schweden, Finnland, Island, Färöer; auch ländliches Kanada und Alaska). Zwei Teile-Bilder, sieben Spielarten:
#   norden          Holzhaus in Dorf, Vorort und Kleinstadt: stehende Schalung mit Deckleisten (Falunrot, Ocker, Weiß, Graublau, Teerbraun) oder liegende Bretter,
#                   weiße Eckbretter und breite weiße Fensterfutter mit Sprossenfenstern, Windfang mit Giebeldach vor der Tür, hoher Betonsockel mit Kellerfenstern,
#                   steiles Dach mit dunklen oder roten Pfannen, Schneefang, Dachleiter, Kamin mit Blechhut, Wärmepumpe, Birkenholzstoß, Rettungsleiter
#   norden_blech    dasselbe Haus mit Stehfalzblech in Schwarz, Oxidrot, Grün (Finnland, Nordschweden, Lappland, ländliches Kanada und Alaska)
#   norden_island   Island: Wellblech an der Wand in kräftigen Farben, weiße Futter, Wellblechdach in Rot, Grün, Blau, Schwarz
#   norden_brygge   Kaihäuser wie in Bergen: schmale Holzgiebel zur Straße in der Zeile, liegende Bretter, Ladeluken übereinander, Kranbalken, Windbretter
#   norden_torv     Grasdach: geteerte Blockhäuser und Hütten (Färöer, norwegisches Fjell, alte Höfe, isländische Torfhöfe)
#   norden_stadt    verputzte Mietshäuser des 19. und frühen 20. Jahrhunderts (Stockholm, Helsinki, Oslo, Göteborg): Pastellputz über Granitsockel,
#                   Stuckrahmen, farbige Fensterrahmen, Ladenfronten, Torwege, Blechdach in Schwarz oder Kupfergrün mit Mansarde, Gauben, Kaminreihen
#   (norden_stadt hat ein eigenes Teile-Bild; alle anderen teilen sich norden.glb und die Bilder von norden)
# Wo welche Spielart passt: siehe Tabelle am Ende der Datei bei den Regeln.
# Aufruf: blender -b --factory-startup -P norden.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png oder -] [holz|stadt]   (ohne viertes Wort beide nacheinander)
# RAMPE_ROH=1: nichts backen, nur die Formen grau rendern (Sekunden statt Minuten), Bilder nach <Vorschaubild>-<holz|stadt>-<n>.png
import math, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from rampe import Bausatz, argumente, bogen, lade, halb, nach_srgb, von_srgb, schreibe, schreibe_glb

a = argumente()
LIB, AUS = a[0], a[1]
BILD = a[2] if len(a) > 2 and a[2] != '-' else None
NUR = a[3] if len(a) > 3 else ''
ROH = bool(os.environ.get('RAMPE_ROH'))
EIGEN = os.path.join(os.path.dirname(os.path.abspath(AUS).rstrip('/\\')), 'tex')   # selbst erzeugte Kacheln neben dem Ausgabeordner
TAN = lambda grad: math.tan(math.radians(grad))


# ====================================================================================================================
# Eigene Kacheln: Deckleistenschalung, gestrichenes Wellblech und Stehfalzblech gibt es in der Sammlung nicht
# ====================================================================================================================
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


def _rausch(n, rng, beta=2., kmin=1., sx=1., sy=1.):
    """Kachelbares Rauschen 0..1 aus dem Frequenzraum: beta groß = wolkig, 0 = körnig; kmin = größte Wolke als Anteil der Kachel; sy groß = lange senkrechte Schlieren"""
    fx, fy = np.fft.fftfreq(n)[None, :] * n * sx, np.fft.fftfreq(n)[:, None] * n * sy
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
    _jpg(os.path.join(d, 'ao.jpg'), np.repeat(np.clip(.6 + .4 * _weich(h / (h.max() or 1), 2), 0, 1)[:, :, None], 3, 2))
    json.dump({'id': name, 'quelle': quelle, 'lizenz': 'CC0 1.0'}, open(os.path.join(d, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return d


def _gitter(n):
    return np.arange(n)[None, :] * np.ones((n, 1)), np.arange(n)[:, None] * np.ones((1, n))


def panel(n=1024, bretter=12, breite=2.04):
    """Stehende Schalung mit Deckleisten (Lektepanel, Locklistpanel): 12 Bretter je Kachel, über jeder Fuge eine 48 mm breite Leiste, deckend gestrichen und farblos.
    Jedes Brett hat seine eigene Maserung und Helligkeit, neben der Leiste liegt ihr Schatten, auf den Leisten sitzen Nagelköpfe, hier und da schlägt ein Ast durch"""
    rng = np.random.default_rng(7)
    m = breite / n
    x, y = _gitter(n)
    u = x / n * bretter
    bi, li = np.floor(u).astype(int) % bretter, np.round(u).astype(int) % bretter
    d = np.minimum(u - np.floor(u), 1 - (u - np.floor(u))) * breite / bretter   # Abstand zur Brettfuge in Metern
    leiste = d < .024
    faser, fein = _rausch(n, rng, 1.5, 3, 1, 16), _rausch(n, rng, .4, 40, 1, 5)
    g = np.empty_like(faser)
    for k in range(bretter):
        for maske in (~leiste[0] & (bi[0] == k), leiste[0] & (li[0] == k)):
            g[:, maske] = np.roll(faser[:, maske], int(rng.integers(n)), 0)
    tb, tl = rng.uniform(.93, 1.05, bretter), rng.uniform(.96, 1.05, bretter)
    ton = np.where(leiste, tl[li], tb[bi]) * (1 + (g - .5) * .22) * (1 + (fein - .5) * .09)
    schatten = np.where(leiste, 1 + .05 * np.exp(-(.024 - d) / .004), 1 - .40 * np.exp(-(d - .024) / .007))
    farbe = (.80 * ton * schatten)[:, :, None] * np.ones(3)
    for _ in range(26):
        cx, cy, r = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(3, 7)
        w = np.exp(-((((x - cx + n / 2) % n - n / 2) / r) ** 2 + (((y - cy + n / 2) % n - n / 2) / (r * 1.6)) ** 2))
        farbe = farbe * (1 - w[:, :, None] * np.array([.10, .14, .24]))
    for k in range(bretter):
        for yy in np.arange(.15, breite, .6):
            cx, cy = k * n / bretter, yy / m + rng.uniform(-4, 4)
            farbe[((x - cx + n / 2) % n - n / 2) ** 2 + (y - cy) ** 2 < 4] *= .62
    hoehe = np.where(leiste, 1 - .5 * np.exp(-(.024 - d) / .003), 0.) + g * .06
    return _satz('norden_panel', farbe, hoehe.astype(np.float32), np.full((n, n), .8, np.float32), 3., 'eigene Kachel, gerechnet (kein Foto)')


def wellblech(n=1024, wellen=20, breite=1.52):
    """Deckend gestrichenes Wellblech, farblos, Wellen senkrecht: 76 mm Wellenabstand, zwei Tafeln je Kachel, ein Querstoß mit Schrauben, kreidende Farbe, etwas Rost an Stoß und Schrauben"""
    rng = np.random.default_rng(5)
    x, y = _gitter(n)
    welle = np.cos(x / n * wellen * 2 * np.pi)
    tafel = np.where((x // (n / 2)) % 2 == 0, 1.0, .965)
    naht = np.exp(-(x % (n / 2)) / 2.5)
    stoss = np.exp(-((y - n * .31) % n) / 3.)
    wolke = 1 + (_rausch(n, rng, 2.4, 2) - .5) * .16
    schliere = 1 + (_rausch(n, rng, 1.2, 3, 1, 12) - .5) * .12
    schraube = np.zeros((n, n), bool)
    for sy in (.31, .81):
        for i in range(0, wellen, 2):
            cx, cy = i * n / wellen, sy * n - 12
            schraube |= ((x - cx + n / 2) % n - n / 2) ** 2 + (y - cy) ** 2 < 9
    nahe = np.clip(_weich(schraube.astype(np.float32), 8) * 14 + np.exp(-((n * .31 - y) % n) / 40.) * .8, 0, 1)   # unter Schrauben und unter dem Stoß sammelt sich der Rost
    rost = np.clip((_rausch(n, rng, 1.3, 10) - .58) * 5, 0, 1) * nahe
    lum = .80 * (.90 + .10 * welle) * tafel * wolke * schliere * (1 - .45 * stoss) * (1 - .3 * naht)
    farbe = lum[:, :, None] * np.ones(3)
    farbe = farbe * (1 - rost[:, :, None]) + rost[:, :, None] * np.array([.26, .12, .055])
    farbe[schraube] *= .5
    hoehe = welle.astype(np.float32) + schraube * .5
    return _satz('norden_well', farbe, hoehe, np.clip(.48 + .4 * rost, 0, 1).astype(np.float32), 3., 'eigene Kachel, gerechnet (kein Foto)')


def stehfalz(n=1024, bahnen=4, breite=2.4):
    """Stehfalzblech, deckend gestrichen und farblos: Bahnen von 60 cm, dazwischen der stehende Falz, je Bahn ein Querfalz an anderer Stelle, leichte Beulen, Regenschlieren"""
    rng = np.random.default_rng(3)
    x, y = _gitter(n)
    u = x / n * bahnen
    bi = np.floor(u).astype(int) % bahnen
    d = np.minimum(u - np.floor(u), 1 - (u - np.floor(u))) * breite / bahnen
    falz = d < .011
    ton, quer = np.ones((n, n), np.float32), np.zeros((n, n), np.float32)
    for k in range(bahnen):
        sp, yk = bi[0] == k, rng.uniform(0, n)
        ton[:, sp] = np.where(((y[:, sp] - yk) % n) < n * .5, rng.uniform(.95, 1.04), rng.uniform(.95, 1.04))
        quer[:, sp] = np.exp(-((y[:, sp] - yk) % n) / 2.5) + np.exp(-((y[:, sp] - yk - n * .5) % n) / 2.5)
    wolke = 1 + (_rausch(n, rng, 2.6, 2) - .5) * .18
    schliere = 1 + (_rausch(n, rng, 1.2, 3, 1, 10) - .5) * .09
    lum = .78 * ton * wolke * schliere * (1 - .4 * quer) * np.where(falz, 1.10, 1 - .30 * np.exp(-(d - .011) / .012))
    hoehe = np.where(falz, 1., 0.).astype(np.float32) + quer * .15
    return _satz('norden_falz', lum[:, :, None] * np.ones(3), hoehe, np.full((n, n), .44, np.float32), 2.5, 'eigene Kachel, gerechnet (kein Foto)')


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
    K.quellen[name] = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8'))


def kachel(K, schluessel, tex, breite, **kw):
    """Foto als Kachel unter eigenem Namen norden_<schluessel> (andere Bausätze stellen dieselben Fotos anders ein)"""
    e = K.kachel(schluessel, tex, breite, **kw)
    for k2, v in list(e.items()):
        if isinstance(v, str) and v.endswith('.webp'):
            neu = 'norden_' + schluessel + v[len(tex):]
            os.replace(os.path.join(AUS, v), os.path.join(AUS, neu))
            e[k2] = neu
    return e


def quellen_richten(K):
    """Die eigenen Kacheln stehen unter ihrem Pfad in der Quellenliste: dort den Namen einsetzen"""
    for k in list(K.quellen):
        if os.path.isabs(k):
            e = K.quellen.pop(k)
            m = json.load(open(os.path.join(k, 'meta.json'), encoding='utf-8'))
            K.quellen[m['id']] = m


# ====================================================================================================================
# Formen, die mehrere Teile brauchen
# ====================================================================================================================
def flate(b, pkt, mat, ut=None):
    """Fläche mit Richtungsangabe: zeigt ihre Normale nicht nach `ut`, wird der Umlauf gedreht"""
    if ut is not None:
        p, nrm = np.array(pkt, float), np.zeros(3)
        for i in range(len(p)):
            nrm += np.cross(p[i], p[(i + 1) % len(p)])
        if np.dot(nrm, ut) < 0:
            pkt = pkt[::-1]
    b.flaeche([tuple(q) for q in pkt], mat)


def blatt(b, pkt, mat):
    """Dünnes Blech oder Brett: dieselbe Fläche von beiden Seiten sichtbar"""
    b.flaeche(pkt, mat)
    b.flaeche(pkt[::-1], mat)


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


def grenz(L):
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    return min(xs), max(xs), min(ys), max(ys)


def rahmenflaeche(b, X0, Y0, X1, Y1, x0, y0, x1, y1, z, mat):
    """Ebene Fläche X0..X1 x Y0..Y1 bei z mit rechteckigem Ausschnitt x0..x1 x y0..y1"""
    for xa, ya, xb, yb in ((X0, Y0, x0, Y1), (x1, Y0, X1, Y1), (x0, Y0, x1, y0), (x0, y1, x1, Y1)):
        if xb - xa > 1e-4 and yb - ya > 1e-4:
            b.viereck((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), mat)


def futter(b, L, topp='rett', w=.10, vor=.024, tief=.035, mat='hvit', bank=True):
    """Fensterfutter des Holzhauses: breite Bretter um die Öffnung, oben ein Wasserbrett (topp 'rett') oder ein flacher Giebel (topp 'gavl'), unten ein schräges Sohlbrett"""
    x0, x1, y0, y1 = grenz(L)
    b.zug([(w, 0), (w, vor), (0, vor), (0, -tief)], L, mat)
    yk = y1 + w
    if topp == 'rett':
        b.profil([(0, yk - .004), (vor + .03, yk - .004), (vor + .055, yk + .022), (vor + .055, yk + .036), (0, yk + .055)], x0 - w - .035, x1 + w + .035, mat, enden=True)
    elif topp == 'gavl':
        xa, xb, xm, zf, zc, yp = x0 - w - .04, x1 + w + .04, (x0 + x1) / 2, vor + .012, vor + .045, yk + .16
        b.flaeche([(xa, yk - .004, zf), (xb, yk - .004, zf), (xm, yp, zf)], mat)
        flate(b, [(xa - .02, yk, 0), (xa - .02, yk, zc), (xm, yp + .022, zc), (xm, yp + .022, 0)], mat, (-.3, 1, 0))
        flate(b, [(xb + .02, yk, 0), (xb + .02, yk, zc), (xm, yp + .022, zc), (xm, yp + .022, 0)], mat, (.3, 1, 0))
        flate(b, [(xa - .02, yk, zc), (xm, yp + .022, zc), (xm, yp - .01, zf), (xa, yk - .03, zf)], mat, (0, 0, 1))
        flate(b, [(xb + .02, yk, zc), (xm, yp + .022, zc), (xm, yp - .01, zf), (xb, yk - .03, zf)], mat, (0, 0, 1))
    if bank:
        b.profil([(vor - .002, y0 - .034), (vor + .04, y0 - .034), (vor + .056, y0 - .024), (vor + .056, y0 - .006), (-tief, y0 + .012)], x0 - w - .025, x1 + w + .025, mat, enden=True)


def sprosse(b, xa, ya, xb, yb, z, mat):
    b.viereck((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), mat)


def kryssvindu(b, L, tief=.035, mat='hvit', los=.66, rb=.05, ruter=True):
    """Kreuzstockfenster: Mittelpfosten und Kämpfer als Kreuz, darüber zwei kleine Oberlichter, unten zwei Flügel mit je einer Sprosse"""
    x0, x1, y0, y1 = grenz(L)
    b.fenster(L, tief, mat, 'glas', nx=2 if x1 - x0 > .75 else 1, ny=1, rb=rb, rt=.04)
    yt, zg = y0 + (y1 - y0) * los, -tief - .024
    b.quader(x0, yt - .034, zg, x1, yt + .034, -tief + .012, mat, ohne='hlr')
    if ruter:
        ym = (y0 + rb + yt - .034) / 2
        for xa, xb in ((x0 + rb, -rb * .6), (rb * .6, x1 - rb)) if x1 - x0 > .75 else ((x0 + rb, x1 - rb),):
            sprosse(b, xa, ym - .012, xb, ym + .012, zg + .007, mat)


def tuerblatt(b, x0, x1, y0, y1, z, mat, art='rute', griff=1):
    """Türblatt: unten zwei erhabene Füllungen, oben Glas mit Sprossen (art 'rute') oder ein schmaler Glasstreifen (art 'smal') oder ganz aus Füllungen (art 'tett')"""
    w, h = x1 - x0, y1 - y0
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)
    if art == 'rute':
        b.quader(x0 + w * .14, y0 + h * .08, z, x1 - w * .14, y0 + h * .46, z + .014, mat, ohne='h')
        gx0, gx1, gy0, gy1 = x0 + w * .16, x1 - w * .16, y0 + h * .56, y0 + h * .90
        sprosse(b, gx0, gy0, gx1, gy1, z + .004, 'glas')
        sprosse(b, (gx0 + gx1) / 2 - .012, gy0, (gx0 + gx1) / 2 + .012, gy1, z + .008, mat)
        sprosse(b, gx0, (gy0 + gy1) / 2 - .012, gx1, (gy0 + gy1) / 2 + .012, z + .008, mat)
    elif art == 'smal':
        sprosse(b, x0 + w * .62, y0 + h * .30, x0 + w * .80, y0 + h * .88, z + .004, 'glas')
        for i in range(1, 4):
            sprosse(b, x0 + w * .08, y0 + h * (.16 + i * .18), x0 + w * .52, y0 + h * (.16 + i * .18) + .014, z + .004, 'jern')
    else:
        for u0, v0, u1, v1 in ((.14, .08, .86, .44), (.14, .52, .86, .92)):
            b.quader(x0 + w * u0, y0 + h * v0, z, x0 + w * u1, y0 + h * v1, z + .014, mat, ohne='h')
    xg = x1 - w * .09 if griff > 0 else x0 + w * .09
    b.quader(xg - .018, y0 + 1.0, z, xg + .018, y0 + 1.13, z + .055, 'jern', ohne='h')


def lykt(b, x, y, z=0.):
    """Schwarze Wandlaterne mit vier Scheiben"""
    b.quader(x - .04, y - .07, z, x + .04, y + .07, z + .015, 'jern', ohne='h')
    b.quader(x - .012, y + .02, z + .015, x + .012, y + .045, z + .14, 'jern', ohne='h')
    b.quader(x - .06, y - .14, z + .08, x + .06, y + .06, z + .20, 'glas', ohne='ou')
    b.dreh([(.095, 0), (.03, .07), (.0, .09)], x, z + .14, 4, 'jern', y0=y + .06)
    b.quader(x - .065, y - .155, z + .075, x + .065, y - .14, z + .205, 'jern', ohne='h')


def skraa(grad):
    """Punkte auf einem Dach dieser Neigung: l = Weg die Schräge hinab (zur Traufe), h = Abstand über der Dachfläche"""
    c, s = math.cos(math.radians(grad)), math.sin(math.radians(grad))
    return lambda x, l, h=0.: (x, -l * s + h * c, l * c + h * s)


def dachleiter(b, grad, mat='jern', l=3.4):
    """Dachleiter für den Schornsteinfeger: zwei Holme, flache Sprossen, liegt 7 cm über den Pfannen"""
    P = skraa(grad)
    for x in (-.19, .19):
        rohr(b, P(x, -l / 2, .07), P(x, l / 2, .07), .035, mat)
        for s in (-l / 2 + .25, l / 2 - .25):
            blatt(b, [P(x - .03, s, 0), P(x + .03, s, 0), P(x + .03, s, .07), P(x - .03, s, .07)], mat)
    for i in range(int((l - .3) / .34) + 1):
        s = -l / 2 + .15 + i * .34
        blatt(b, [P(-.19, s - .022, .078), P(.19, s - .022, .078), P(.19, s + .022, .078), P(-.19, s + .022, .078)], mat)


def schneefang(b, grad, breite=2.2, mat='jern'):
    """Schneefang: zwei Rohre längs der Traufe in drei Stützen. Steht aufrecht (wird nicht gekippt), die Stützen sind für diese Dachneigung gebaut"""
    P = skraa(grad)
    for l, h in ((0., .10), (-.035, .21)):
        q = P(0, l, h)
        b.stab((-breite / 2, q[1], q[2]), (breite / 2, q[1], q[2]), .032, mat)
    for x in (-breite / 2 + .3, 0., breite / 2 - .3):
        blatt(b, [P(x, .12, 0), P(x, -.16, 0), P(x, -.06, .27)], mat)


def kamin_putz(b, mat='pipe'):
    """Verputzter Kamin mit Betonkranz und Blechhut auf Füßen"""
    b.quader(-.25, -.9, -.25, .25, 1.25, .25, mat, ohne='uo')
    b.quader(-.29, 1.25, -.29, .29, 1.33, .29, 'betong')
    b.quader(-.19, 1.33, -.19, .19, 1.44, .19, 'jern', ohne='uo')
    b.quader(-.34, 1.44, -.34, .34, 1.475, .34, 'blikk')


def kamin_ziegel(b):
    """Gemauerter Kamin mit Kragschicht, Blechabdeckung und Rohraufsatz"""
    b.quader(-.31, -.9, -.22, .31, 1.0, .22, 'tegl', ohne='uo')
    b.quader(-.345, 1.0, -.255, .345, 1.09, .255, 'tegl')
    b.quader(-.31, 1.09, -.22, .31, 1.125, .22, 'blikk', ohne='u')
    b.dreh([(.085, 1.125), (.085, 1.40), (.13, 1.42), (.13, 1.45), (.0, 1.50)], -.08, 0, 6, 'blikk')


def bjork(K, name):
    """Stirnseite eines Stoßes aus Birkenscheiten: helles Hirnholz, weiße Rinde mit dunklen Flecken am Rand, dunkle Fugen"""
    k = K._neu(name, None, .8)
    m = k.n('ShaderNodeMapping')
    k.setze(m.inputs[0], k.ort)
    m.inputs['Scale'].default_value = (9.5, .7, 9.5)
    zelle, rand = k.n('ShaderNodeTexVoronoi', feature='F1'), k.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE')
    for v in (zelle, rand):
        k.setze(v.inputs['Vector'], m.outputs[0])
        v.inputs['Scale'].default_value = 1.
    ton = k.grau(zelle.outputs['Color'])
    c = k.mix(ton, (.42, .30, .17), (.66, .52, .32))
    c = k.farbmal(c, k.vek(*[k.spanne(k.math('FRACT', k.mal(zelle.outputs['Distance'], 6.)), 0, 1, .82, 1.05)] * 3))                        # Jahresringe
    rinde = k.mix(k.spanne(k.rauschen(34, 2, sx=1, sy=.25, versatz=3.7), .58, .66), (.74, .73, .68), (.05, .045, .04))                        # weiße Rinde, schwarze Querstriche
    c = k.mix(k.spanne(rand.outputs['Distance'], .13, .17, 1, 0), c, rinde)
    spalt = k.spanne(rand.outputs['Distance'], .03, .07, 1, 0)
    c = k.mix(spalt, c, (.012, .010, .008))
    c, r, nrm = K._altern(k, c, .85, .4, .06, .12, 0, (.10, .085, .07), .004, 0, None)
    k.fertig(c, r, k.relief(k.plus(k.math('SUBTRACT', 1., spalt), k.mal(ton, .3)), 1., .03, nrm))
    return name


def roh(K, pfad, je=7):
    """Schnelle Sichtprüfung ohne Backen: alle Teile grau nebeneinander, Rückseiten ausgeblendet (falsch herum gedrehte Flächen fallen als Löcher auf)"""
    sc = K.sc
    farben = {'glas': (.08, .12, .2), 'jern': (.05, .05, .06), 'lakk': (.12, .3, .2), 'lakkbrett': (.1, .26, .17), 'karm': (.3, .2, .1), 'port': (.12, .25, .18), 'hvit': (.9, .9, .88), 'spile': (.85, .85, .8), 'vegg': (.6, .2, .15),
              'blikk': (.12, .12, .13), 'betong': (.5, .5, .48), 'granitt': (.45, .45, .5), 'tegl': (.5, .25, .18), 'pipe': (.7, .7, .68), 'sink': (.55, .58, .6), 'bjork': (.8, .75, .6), 'plast': (.8, .8, .78),
              'stukk': (.85, .83, .78), 'puss': (.8, .6, .4), 'bjelke': (.25, .16, .1), 'markise': (.6, .2, .15), 'gitter': (.2, .2, .2)}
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
    gew = [m.get('dichte', 1.) for m in sorted(K.mats.values(), key=lambda m: m['i'])]
    ges, dreiecke = 0., 0
    for g in range(0, len(K.teile), je):
        x = 0.
        for o in list(sc.collection.objects):
            if o.type == 'MESH':
                bpy.data.objects.remove(o)
        hoch = 1.
        for bt in K.teile[g:g + je]:
            lo, hi = bt.grenzen()
            ob = K._objekt(bt, x - lo[0])
            ob.location.z = -min(lo[1], 0) if bt.rolle in ('sims', 'band') else 0
            x += hi[0] - lo[0] + .6
            hoch = max(hoch, hi[1] - min(lo[1], 0))
            ob.data.calc_loop_triangles()
            fl = sum(q.area for q in ob.data.polygons)
            flg = sum(q.area * gew[q.material_index] ** 2 for q in ob.data.polygons)
            ges += flg
            dreiecke += len(ob.data.loop_triangles)
            print('  %-18s %-7s %4d Dreiecke %5.1f m2, im Bild %5.1f  x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f' % (bt.name, bt.rolle, len(ob.data.loop_triangles), fl, flg, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
        breit = x - .6
        cam.data.ortho_scale = max(breit * 1.12, hoch * 2.1)
        r = math.radians
        cam.rotation_euler = (r(72), 0, r(-24))
        d = np.array((math.sin(r(72)) * math.sin(r(24)), math.sin(r(72)) * math.cos(r(24)), -math.cos(r(72))))
        cam.location = tuple(np.array((breit / 2, 0, hoch * .42)) - d * 40)
        cam.data.clip_end = 200
        sc.render.filepath = '%s-%d.png' % (stamm, g // je)
        bpy.ops.render.render(write_still=True)
        print('Roh:', sc.render.filepath, [bt.name for bt in K.teile[g:g + je]])
    print('%d Teile, %d Dreiecke, gewichtete Fläche %.1f m2: bei 60 %% Füllung etwa %.0f Punkte je Meter' % (len(K.teile), dreiecke, ges, 2048 * math.sqrt(.6 / ges)))


def spielart(K, name, liste, regeln, kacheln, glb=None):
    """Schreibt eine Spielart als <name>.json: dieselben Bilder und Teile, eigene Auswahl, Gewichte und Regeln. liste: [(Teilname, {abweichende Angaben; None löscht})].
    Ein Teil darf mehrfach vorkommen (als og und als eg). 'oben' kappt den Kasten in der Höhe (Vordach und Schild zählen nicht zur Höhe, nach der das Teil eingepasst wird),
    das flache Bild wird mitgekappt. glb: Name des Bausatzes, dessen Modelldatei geladen wird"""
    js = dict(K._js)
    nach = {t['name']: t for t in js['teile']}
    teile = []
    for tn, anders in liste:
        t = dict(nach[tn])
        for k2, v in anders.items():
            if k2 == 'oben':
                ka = t['kasten']
                if 'flach' in t:
                    f = t['flach']
                    t['flach'] = [f[0], f[1], f[2], round(f[1] + (f[3] - f[1]) * (v - ka[1]) / (ka[4] - ka[1]), 5)]
                t['kasten'] = ka[:4] + [v] + ka[5:]
            elif v is None:
                t.pop(k2, None)
            else:
                t[k2] = v
        teile.append(t)
    js.update(name=name, teile=teile, regeln=regeln, kacheln={k: K.kacheln[k] for k in kacheln})
    if glb:
        js['glb'] = glb
    json.dump(js, open(os.path.join(AUS, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in {t['name']: t for t in teile}.values())))


T = lambda name, **anders: (name, anders)


# ====================================================================================================================
# Teile-Bild 1: Holzhäuser (norden, norden_blech, norden_island, norden_brygge, norden_torv)
# ====================================================================================================================
def holz():
    K = Bausatz('norden', LIB, AUS)
    NEIG = 38                                  # Dachneigung der Holzhäuser: der Schneefang ist dafür gebaut
    PAN, WEL, FAL = panel(), wellblech(), stehfalz()
    K.lack('hvit', 'PaintedWood009C', 1.1, tint=None, hell=.82, schmutz=.45, abrieb=.25)                       # weiß gestrichene Futter, Eckbretter, Rahmen
    K.lack('spile', 'PaintedWood009C', 1.1, tint=None, hell=.80, bretter=.095, schmutz=.45, abrieb=.25, dichte=.8)   # weiße Bretterwand am Windfang
    K.lack('lakk', 'PaintedWood009C', 1.1, abrieb=.35)                                                          # Türen und Schilder in der Akzentfarbe
    K.lack('lakkbrett', 'PaintedWood009C', 1.1, bretter=.14, abrieb=.5, dichte=.8)                              # Brettertore und Luken
    K.lack('vegg', 'PaintedWood009C', 1.1, tint='wand', hell=.80, bretter=.14, schmutz=.4, abrieb=.2, dichte=.8)  # Bretter in der Hausfarbe
    K.foto('betong', 'Concrete036', 2.0, hell=.40, farbe=(1., .99, .96), schmutz=.6, var=.1, streifen=.4, moos=.35, relief=.6, kante=.006, dichte=.6)
    K.foto('pipe', 'white_stucco_02', 1.8, hell=.62, farbe=(1., .99, .96), schmutz=.6, var=.08, streifen=.5, relief=.8, kante=.004, dichte=.6)
    K.foto('tegl', 'Bricks085', 2.4, hoehe=1.2, schmutz=.6, var=.1, streifen=.3, relief=1.1, kante=.004, dichte=.7)
    K.foto('bjelke', 'rough_wood', .5, hell=.16, farbe=(.80, .56, .38), schmutz=.6, var=.12, streifen=.2, relief=1., kante=.006)   # geteerter Kranbalken
    K.glas('glas', vorhang=.6)
    K.eisen('jern')
    K.farbton('blikk', (.045, .047, .05), rau=.5, schmutz=.35, var=.1)        # schwarzes Blech: Vordach, Kaminhut
    K.farbton('sink', (.50, .52, .54), rau=.42, schmutz=.35, var=.08)         # verzinkt: Rettungsleiter, Konsolen
    K.farbton('plast', (.74, .74, .72), rau=.55, schmutz=.45, var=.06)        # Wärmepumpe
    K.farbton('gitter', (.03, .03, .035), rau=.6, schmutz=.2, var=.2)
    bjork(K, 'bjork')
    quellen_richten(K)

    # ---------- Fenster: Familie kryss (Kreuzstock mit Wasserbrett), spross (Sprossenfenster unter flachem Giebel), enkel (Haus der 1960er bis 1990er) ----------
    W, H, SITZ = 1.02, 1.15, .62
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    b = K.teil('og_kryss', 'og', loch=L, sitz=SITZ, gewicht=5, familie='kryss')
    futter(b, L, 'rett')
    kryssvindu(b, L)
    WS_ = .60
    LS_ = bogen('gerade', -WS_ / 2, WS_ / 2, 0, H)
    b = K.teil('og_kryss_s', 'og', loch=LS_, sitz=SITZ, gewicht=1, familie='kryss')   # schmales Fenster derselben Art (Flur, Kammer)
    futter(b, LS_, 'rett')
    kryssvindu(b, LS_)

    b = K.teil('og_spross', 'og', loch=L, sitz=SITZ, gewicht=5, familie='spross')
    futter(b, L, 'gavl')
    b.fenster(L, .035, 'hvit', 'glas', nx=2, ny=3, rb=.05, sb=.026, rt=.04)
    b = K.teil('og_spross_s', 'og', loch=LS_, sitz=SITZ, gewicht=1, familie='spross')
    futter(b, LS_, 'gavl')
    b.fenster(LS_, .035, 'hvit', 'glas', nx=1, ny=3, rb=.05, sb=.026, rt=.04)

    WE, HE = 1.22, 1.12
    LE = bogen('gerade', -WE / 2, WE / 2, 0, HE)
    b = K.teil('og_enkel', 'og', loch=LE, sitz=SITZ + .03, gewicht=4, familie='enkel')   # ein fester Flügel, daneben ein schmaler Lüftungsflügel
    futter(b, LE, None, w=.07, vor=.02, bank=False)
    b.profil([(.018, -.03), (.05, -.034), (.05, -.022), (-.035, .01)], -WE / 2 - .075, WE / 2 + .075, 'blikk', enden=True)
    b.profil([(0, HE + .07), (.04, HE + .062), (.04, HE + .074), (0, HE + .09)], -WE / 2 - .08, WE / 2 + .08, 'blikk', enden=True)
    b.fenster(LE, .035, 'hvit', 'glas', nx=1, ny=1, rb=.045, rt=.04)
    b.quader(WE / 2 - .40, 0, -.059, WE / 2 - .33, HE, -.029, 'hvit', ohne='hou')
    WB_ = 1.62
    LB_ = bogen('gerade', -WB_ / 2, WB_ / 2, 0, HE)
    b = K.teil('og_enkel_b', 'og', loch=LB_, sitz=SITZ + .03, gewicht=1.6, familie='enkel')   # breites Stubenfenster in drei Teilen
    futter(b, LB_, None, w=.07, vor=.02, bank=False)
    b.profil([(.018, -.03), (.05, -.034), (.05, -.022), (-.035, .01)], -WB_ / 2 - .075, WB_ / 2 + .075, 'blikk', enden=True)
    b.profil([(0, HE + .07), (.04, HE + .062), (.04, HE + .074), (0, HE + .09)], -WB_ / 2 - .08, WB_ / 2 + .08, 'blikk', enden=True)
    b.fenster(LB_, .035, 'hvit', 'glas', nx=1, ny=1, rb=.045, rt=.04)
    for x in (-WB_ / 2 + .40, WB_ / 2 - .40):
        b.quader(x - .035, 0, -.059, x + .035, HE, -.029, 'hvit', ohne='hou')

    # ---------- Haustür im Windfang: zwei Pfosten, Giebeldach, weiße Windbretter, seitlich halbhohe Bretterwände ----------
    WD, HD = .94, 2.0
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.02, gewicht=2.2, boden=1)
    b.zug([(.10, 0), (.10, .024), (0, .024), (0, -.07)], LD, 'hvit')
    tuerblatt(b, -WD / 2, WD / 2, 0, HD, -.07, 'lakk', 'rute')
    PX, PZ, YE, RW, RISE, RZ = .68, .92, 2.17, 1.0, .52, 1.12
    for s in (-1, 1):
        b.quader(s * PX - .05, -.03, PZ - .05, s * PX + .05, YE - .12, PZ + .05, 'hvit', ohne='uo')
        b.quader(s * PX - .05, YE - .12, 0, s * PX + .05, YE, PZ + .05, 'hvit', ohne='h')
        b.quader(s * PX - .028, .0, .03, s * PX + .028, .86, PZ - .05, 'spile', ohne='hvu')
        ye, yr = YE - .03, YE - .03 + RISE
        flate(b, [(s * RW, ye, RZ), (0, yr, RZ), (0, yr, 0), (s * RW, ye, 0)], 'blikk', (s * .4, 1, 0))
        flate(b, [(s * RW, ye - .05, RZ), (0, yr - .05, RZ), (0, yr - .05, 0), (s * RW, ye - .05, 0)], 'hvit', (-s * .4, -1, 0))
        flate(b, [(s * RW, ye - .13, RZ + .012), (0, yr - .13, RZ + .012), (0, yr + .02, RZ + .012), (s * RW, ye + .02, RZ + .012)], 'hvit', (0, 0, 1))   # Windbrett
        flate(b, [(s * RW, ye - .13, 0), (s * RW, ye - .13, RZ + .012), (s * RW, ye + .02, RZ + .012), (s * RW, ye + .02, 0)], 'hvit', (s, 0, 0))            # Traufbrett
    b.quader(-PX + .05, YE - .12, PZ - .04, PX - .05, YE, PZ + .04, 'hvit', ohne='lr')
    b.flaeche([(-PX, YE, PZ + .03), (PX, YE, PZ + .03), (0, YE + PX * RISE / RW, PZ + .03)], 'vegg')
    lykt(b, .70, 1.62)

    # Schlichte Tür der neueren Häuser: Seitenlicht, flaches Blechvordach auf zwei Streben, Laterne
    WT, HT = 1.26, 2.0
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    b = K.teil('eg_tuer_b', 'eg', art='tuer', loch=LT, sitz=.02, gewicht=1.4, boden=1)
    b.zug([(.08, 0), (.08, .022), (0, .022), (0, -.07)], LT, 'hvit')
    tuerblatt(b, -WT / 2 + .34, WT / 2, 0, HT, -.07, 'lakk', 'smal', griff=-1)
    b.quader(-WT / 2 + .28, 0, -.07, -WT / 2 + .34, HT, -.04, 'hvit', ohne='hou')
    sprosse(b, -WT / 2, .10, -WT / 2 + .28, HT - .06, -.066, 'glas')
    rahmenflaeche(b, -WT / 2, 0, -WT / 2 + .28, HT, -WT / 2 + .045, .10, -WT / 2 + .28, HT - .06, -.06, 'hvit')
    b.quader(-.86, HT + .13, 0, .86, HT + .18, .82, 'blikk', ohne='h')
    for s in (-1, 1):
        rohr(b, (s * .78, HT - .34, .03), (s * .78, HT + .11, .66), .05, 'hvit')
    lykt(b, .84, 1.62)

    # Freitreppe vor der Tür im Hochparterre: Podest und zwei Stufen aus Beton, wird in der Höhe gedehnt
    b = K.teil('treppe', 'treppe', gewicht=1, boden=1)
    b.quader(-.82, 0, 0, .82, .5, 1.02, 'betong', ohne='hu')
    b.quader(-.82, 0, 1.02, .82, .333, 1.30, 'betong', ohne='hu')
    b.quader(-.82, 0, 1.30, .82, .167, 1.58, 'betong', ohne='hu')

    # Kellerfenster im Sockel: ein Stück Betonsockel vom Boden bis zum Wasserbrett, darin ein liegendes Fenster
    WK, HK, SK = .72, .28, .14
    LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
    b = K.teil('keller', 'keller', loch=LK, sitz=SK, gewicht=1)
    rahmenflaeche(b, -WK / 2 - .2, -SK, WK / 2 + .2, .44 - SK, -WK / 2, 0, WK / 2, HK, .03, 'betong')
    b.profil([(.03, .44 - SK), (.085, .435 - SK), (.085, .45 - SK), (0, .50 - SK)], -WK / 2 - .2, WK / 2 + .2, 'hvit')
    b.zug([(0, .03), (0, -.10)], LK, 'betong')
    b.fenster(LK, .10, 'hvit', 'glas', nx=2, ny=1, rb=.035, rt=.03)

    # Laden im Holzhaus der Kleinstadt: Schaufenster mit Oberlicht, Tür mit eigener Treppe (sie reicht unter den Boden und passt so zu jeder Sockelhöhe), Schildbrett
    WL, HL = 2.3, 2.14
    LL = bogen('gerade', -WL / 2, WL / 2, 0, HL)
    b = K.teil('eg_laden', 'eg', art='laden', loch=LL, sitz=.02, gewicht=1, boden=1, breit=1, vorn=1)
    b.zug([(.10, 0), (.10, .024), (0, .024), (0, -.09)], LL, 'hvit')
    XD = WL / 2 - .88                                                                # links davon das Schaufenster, rechts die Tür
    b.quader(-WL / 2, 0, -.09, XD, .52, -.05, 'vegg', ohne='hlru')
    b.quader(-WL / 2, .52, -.09, XD, .58, -.02, 'hvit', ohne='hlr')
    sprosse(b, -WL / 2, .58, XD, HL, -.08, 'glas')
    for x in (-WL / 2 + .025, (-WL / 2 + XD) / 2, XD - .025):
        b.quader(x - .028, .58, -.08, x + .028, HL, -.045, 'hvit', ohne='hou')
    b.quader(-WL / 2, 1.66, -.08, XD, 1.72, -.045, 'hvit', ohne='hlr')
    b.quader(-WL / 2, HL - .05, -.08, XD, HL, -.045, 'hvit', ohne='hlro')
    b.quader(XD, 0, -.09, XD + .08, HL, -.03, 'hvit', ohne='hou')
    tuerblatt(b, XD + .08, WL / 2, 0, 1.98, -.085, 'lakk', 'rute')
    sprosse(b, XD + .08, 2.02, WL / 2, HL, -.08, 'glas')
    b.quader(XD + .08, 1.98, -.085, WL / 2, 2.02, -.05, 'hvit', ohne='hlr')
    b.quader(XD - .02, -.9, 0, WL / 2 + .06, -.012, .40, 'betong', ohne='hu')
    b.quader(XD - .02, -.9, .40, WL / 2 + .06, -.19, .70, 'betong', ohne='hu')
    b.quader(-WL / 2 + .05, HL + .17, .0, WL / 2 - .05, HL + .47, .035, 'lakk', ohne='h')   # Schildbrett in der Akzentfarbe, weiß gerahmt
    b.quader(-WL / 2, HL + .13, .0, WL / 2, HL + .17, .05, 'hvit', ohne='h')
    b.quader(-WL / 2, HL + .47, .0, WL / 2, HL + .51, .05, 'hvit', ohne='h')

    # Brettertor: Speicher am Kai, Bootshaus, Scheune. Zwei Flügel mit Bändern und Querriegeln
    WP, HP = 2.0, 2.05
    LP = bogen('gerade', -WP / 2, WP / 2, 0, HP)
    b = K.teil('eg_port', 'eg', art='tor', loch=LP, sitz=.02, gewicht=1, boden=1, breit=1)
    b.zug([(.11, 0), (.11, .024), (0, .024), (0, -.06)], LP, 'hvit')
    b.scheibe(LP, -.06, 'lakkbrett')
    b.quader(-.014, 0, -.06, .014, HP, -.045, 'lakkbrett', ohne='hou')
    for s in (-1, 1):
        for y in (.32, 1.60):
            xa, xb = sorted((s * .05, s * (WP / 2 - .02)))
            b.quader(xa, y, -.06, xb, y + .12, -.035, 'lakkbrett', ohne='hlr')
            xa, xb = sorted((s * (WP / 2 - .62), s * (WP / 2)))
            sprosse(b, xa, y + .04, xb, y + .085, -.033, 'jern')
        b.quader(s * .12 - .02, 1.0, -.06, s * .12 + .02, 1.14, -.01, 'jern', ohne='h')

    # Ladeluke der Kaihäuser: zwei Bretterflügel über dem Tor, eine über der anderen bis unter den Kranbalken
    WU, HU = 1.12, 1.62
    LU = bogen('gerade', -WU / 2, WU / 2, 0, HU)
    b = K.teil('og_luke', 'og', loch=LU, sitz=.14, gewicht=1, balkon=1)
    b.zug([(.10, 0), (.10, .024), (0, .024), (0, -.05)], LU, 'hvit')
    b.scheibe(LU, -.05, 'lakkbrett')
    b.quader(-.012, 0, -.05, .012, HU, -.036, 'lakkbrett', ohne='hou')
    for s in (-1, 1):
        for y in (.22, HU - .34):
            xa, xb = sorted((s * (WU / 2 - .42), s * (WU / 2)))
            sprosse(b, xa, y, xb, y + .045, -.046, 'jern')
    b.profil([(.022, -.035), (.06, -.035), (.075, -.02), (.075, -.005), (0, .01)], -WU / 2 - .12, WU / 2 + .12, 'hvit', enden=True)

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=1.8)             # Friesbrett unter dem Dachüberstand mit Kehlleiste
    b.profil([(0, -.19), (.022, -.19), (.022, -.055), (.05, -.03), (.05, 0), (0, 0)], 0, 1.8, 'hvit')
    b = K.teil('band', 'band', breite=1.8)             # Gurtbrett mit Wasserschräge zwischen den Geschossen
    b.profil([(0, -.07), (.022, -.07), (.022, .045), (.045, .06), (.045, .072), (0, .09)], 0, 1.8, 'hvit')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # Betonsockel, darüber das weiße Wasserbrett
    b.profil([(.03, 0), (.03, .44)], 0, 2.0, 'betong')
    b.profil([(.03, .44), (.085, .435), (.085, .45), (0, .50)], 0, 2.0, 'hvit')
    b = K.teil('ecke', 'ecke')                         # Eckbrett
    b.quader(-.065, 0, 0, .065, 2.6, .024, 'hvit', ohne='hou')

    # Giebel der Kaihäuser: Windbretter vor dem Dachrand, Untersicht, Firstspitze, darunter der Kranbalken mit Haken. Für 45 Grad gebaut, wächst in Breite und Höhe gleich
    B0, OG, HB = 7.0, .32, .24
    b = K.teil('krone_gavl', 'krone', breite=B0, gleich=1)
    yo = lambda x: .07 + min(x, B0 - x)
    for xa, xm in ((-.03, B0 / 2), (B0 + .03, B0 / 2)):
        s = 1 if xa < xm else -1
        ya, ym = .07 + (xa if s > 0 else B0 - xa), yo(xm)
        flate(b, [(xa, ya - HB, OG + .03), (xm, ym - HB, OG + .03), (xm, ym + .03, OG + .03), (xa, ya + .03, OG + .03)], 'hvit', (0, 0, 1))
        flate(b, [(xa, ya - HB, 0), (xm, ym - HB, 0), (xm, ym - HB, OG + .03), (xa, ya - HB, OG + .03)], 'hvit', (s * .7, -.7, 0))
        flate(b, [(xa, ya + .03, 0), (xm, ym + .03, 0), (xm, ym + .03, OG + .03), (xa, ya + .03, OG + .03)], 'hvit', (-s * .7, .7, 0))
    b.quader(B0 / 2 - .045, B0 / 2 - .2, OG + .03, B0 / 2 + .045, B0 / 2 + .75, OG + .10, 'hvit', ohne='hu')
    b.quader(B0 / 2 - .075, B0 / 2 - 1.05, 0, B0 / 2 + .075, B0 / 2 - .88, 1.15, 'bjelke', ohne='h')
    rohr(b, (B0 / 2, B0 / 2 - 1.05, 1.0), (B0 / 2, B0 / 2 - 1.40, 1.0), .03, 'jern')

    # ---------- Dach ----------
    b = K.teil('dach_pipe', 'dach', art='kamin', gewicht=2.2, nur='schraeg')
    kamin_putz(b)
    b = K.teil('dach_pipe_b', 'dach', art='kamin', gewicht=1.2, nur='schraeg')
    kamin_ziegel(b)
    b = K.teil('dach_stige', 'dach', art='liegend', gewicht=1.4, neigung=NEIG, nur='schraeg')
    dachleiter(b, NEIG)
    b = K.teil('dach_fang', 'dach', art='gaube', gewicht=1)   # läuft als »Gaube« über die Regel dach.gauben: alle 2,4 m ein Stück knapp über der Traufe
    schneefang(b, NEIG)

    # ---------- Anbauten ----------
    b = K.teil('anbau_lykt', 'anbau', hoehe=2.45, anteil=.05, geschosse='eg')
    lykt(b, 0, 0)
    b = K.teil('anbau_ved', 'anbau', hoehe=0, anteil=.09, geschosse='eg')   # Stoß aus Birkenscheiten an der Hauswand unter einem Blech
    b.quader(-.45, .05, .02, .45, 1.04, .40, 'bjork', ohne='hu')
    b.quader(-.47, 0, .02, .47, .05, .42, 'betong', ohne='hu')
    blatt(b, [(-.52, 1.06, .47), (.52, 1.06, .47), (.52, 1.13, 0), (-.52, 1.13, 0)], 'blikk')
    b = K.teil('anbau_pumpe', 'anbau', hoehe=1.0, anteil=.08, geschosse='eg')   # Außengerät der Wärmepumpe auf Konsolen, darüber der Kabelkanal
    b.quader(-.40, 0, .07, .40, .55, .37, 'plast', ohne='h')
    b.flaeche([(-.12 + .2 * math.cos(t), .275 + .2 * math.sin(t), .372) for t in np.linspace(0, 2 * math.pi, 11)[:-1]], 'gitter')
    for x in (-.30, .30):
        b.quader(x - .02, -.035, 0, x + .02, 0, .37, 'sink', ohne='h')
        rohr(b, (x, -.30, .01), (x, -.03, .33), .03, 'sink')
    b.quader(.28, .55, 0, .34, 1.35, .05, 'plast', ohne='hu')
    b = K.teil('anbau_stige', 'anbau', platz='fenster', hoehe=0, anteil=.07, geschosse='og')   # Rettungsleiter neben einem Fenster im Obergeschoss
    for x in (.74, 1.06):
        b.stab((x, -2.55, .13), (x, .95, .13), .03, 'sink')
    for i in range(12):
        y = -2.45 + i * .30
        blatt(b, [(.74, y - .015, .13), (1.06, y - .015, .13), (1.06, y + .015, .13), (.74, y + .015, .13)], 'sink')
    for y in (-2.3, -.6, .8):
        for x in (.74, 1.06):
            b.quader(x - .012, y, 0, x + .012, y + .03, .13, 'sink', ohne='hv')
    b = K.teil('anbau_skilt', 'anbau', platz='grenze', hoehe=2.75, anteil=.10, geschosse='eg')   # Ladenschild am Eisenarm, quer zur Wand
    rohr(b, (0, 0, 0), (0, 0, .86), .028, 'jern')
    rohr(b, (0, -.38, .0), (0, -.02, .40), .02, 'jern')
    b.quader(-.018, -.50, .22, .018, -.07, .82, 'lakk')
    for z in (.30, .74):
        rohr(b, (0, -.07, z), (0, 0, z), .012, 'jern')

    # ---------- Kacheln ----------
    eigene_kachel(K, 'panel', 'norden_panel', 2.04)
    eigene_kachel(K, 'well', 'norden_well', 1.52)
    eigene_kachel(K, 'falz', 'norden_falz', 2.4)
    kachel(K, 'ligg', 'brown_planks_05', 1.25, hell=.82)        # liegende Bretter, farblos
    kachel(K, 'laft', 'beam_wall_01', 1.9, hell=.82)            # Blockwand aus runden Stämmen
    kachel(K, 'tegl', 'roof_09', 2.7, hell=.80, orm=True)       # Dachpfannen, farblos: schwarz, anthrazit oder ziegelrot über dach.farben
    kachel(K, 'torv', 'Grass004', 2.6, orm=True)                # Grasdach
    for nm in ('norden_tegl_n.webp', 'norden_torv_n.webp'):
        pass

    # ---------- Regeln ----------
    ROT = ['#8a2f22', '#7d2a20', '#933628', '#84301f']                              # Falunrot
    OCKER, WEISS = ['#d6a443', '#c99a3c', '#dcb45a'], ['#ebe8df', '#e6e3da', '#f0ede4']
    BLAU, GRUEN, TEER = ['#7e97a8', '#5f7c90', '#9db0bb', '#4a6274'], ['#6f8a6a', '#8fa48a'], ['#3b2a22', '#2a2422', '#4a3528']
    GRAU = ['#9a9c9a', '#b4b1a8', '#7c8284']
    HOLZFARBEN = ROT * 3 + OCKER * 2 + WEISS * 3 + BLAU + GRUEN + TEER + GRAU       # Rot und Weiß tragen das Bild, die anderen mischen sich ein
    AKZ = ['#1f3b2c', '#27364a', '#6e2420', '#2c2f36', '#e8e6e0', '#3d5a6e', '#5a3a22', '#c9a23a']
    PFANNEN = ['#34363a', '#2b2c2f', '#3a3836', '#b0553c', '#a84e38', '#5a4038']    # schwarz und anthrazit (Norwegen), ziegelrot (Schweden), braun
    BLECH = ['#2a2c2e', '#232527', '#7a2f26', '#6e2a22', '#3f5a48', '#5d6266', '#2f3a44']
    wand = lambda name, kach, farben=None, **kw: dict({'name': name, 'kachel': kach, 'abplatzen': 0, 'feucht': .14, 'algen': .22, 'flecken': .22, 'laufspuren': .25}, **({'farben': farben} if farben else {}), **kw)
    dach = lambda kach, farben, neig=NEIG, **kw: dict({'form': 'sattel', 'neigung': neig, 'ueberstand': .45, 'ortgang': .38, 'kachel': kach, 'farbe': '#ffffff', 'farben': farben, 'kamine': 1.1}, **kw)
    HAUS = {
        'feld': [2.4, 3.2], 'geschoss': 2.6, 'erdgeschoss': 3.0, 'rand': .5,
        'wand': wand('panel', 'panel'), 'waende': [wand('ligg', 'ligg', gewicht=.35)],
        'farben': {'wand': HOLZFARBEN, 'akzent': AKZ},
        'dach': dach('tegl', PFANNEN, formen=[['sattel', 6], ['walm', 1]], gauben={'anteil': .7, 'abstand': 2.4, 'hoch': .09}),
        'haus': {'breite': [8, 13], 'traufsprung': .6}, 'hochparterre': [.6, .8],
        'balkon': 0, 'edel': 0, 'band': .3, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .55, 'tueren': {'abstand': 16, 'mitte': .5, 'wand': 3.0}, 'hof': {'fenster': .6},
    }
    BLECHHAUS = dict(HAUS, dach=dach('falz', BLECH, formen=[['sattel', 5], ['walm', 1]], gauben={'anteil': .8, 'abstand': 2.4, 'hoch': .09}))
    ISLAND = dict(HAUS, wand=wand('well', 'well', flecken=.3, feucht=.2), waende=[],
                  farben={'wand': ['#b5342b', '#2f5f8f', '#e8e4d8', '#d8b23a', '#3f7a5a', '#8fb7c9', '#c9cdd0', '#28303a', '#d77a3a', '#efece2', '#7a2f2a', '#5d8a8f', '#e3d9b8'], 'akzent': AKZ},
                  dach=dach('well', ['#a8322a', '#9a2c26', '#2f5a44', '#2b4f7a', '#2a2c2e', '#8a8f92', '#b03a2e'], neig=36, ueberstand=.3, ortgang=.25, kamine=.8), symmetrie=.4)
    BRYGGE = {
        'feld': [2.0, 2.7], 'geschoss': 2.6, 'erdgeschoss': 3.0, 'rand': .45,
        'wand': wand('ligg', 'ligg', flecken=.35, feucht=.25), 'waende': [wand('panel', 'panel', gewicht=.4, flecken=.35)],
        'farben': {'wand': ['#c8953a', '#d0a044', '#8e3626', '#96402c', '#e9e5da', '#e4dfd2', '#6a4630', '#b9864a', '#a85a3a', '#7d8a8c'], 'akzent': ['#3a2a20', '#2c2f36', '#1f3b2c', '#5a2a22', '#2b3a4a', '#4a3a2a']},
        'dach': dach('tegl', ['#b0553c', '#a04a36', '#b8603f', '#5a4038', '#3a3836'], neig=45, zurStrasse=1, ueberstand=.2, ortgang=OG, kamine=.5),
        'haus': {'breite': [5.8, 8.6], 'traufsprung': 1.4},
        'balkon': .75, 'balkonGeschosse': [1, 2, 3, 4], 'edel': 0, 'band': .25, 'dg': 0, 'krone': 1, 'symmetrie': .7, 'tueren': {'abstand': 7, 'mitte': .2, 'wand': 2.6}, 'hof': {'fenster': .5},
        'brandwand': {'farbe': '#5a4a40', 'art': 'ligg'},
    }
    TORV = dict(HAUS, feld=[2.6, 3.4], wand=wand('laft', 'laft', TEER + ['#5a3a2a', '#6a4a36'], algen=.3, flecken=.35), waende=[wand('panel', 'panel', TEER + ROT + ['#5a3a2a'], gewicht=.6, flecken=.3)],
                dach=dach('torv', ['#ffffff', '#e8f0c8', '#f6e9b8', '#d8e8c0'], neig=27, ueberstand=.4, ortgang=.3, kamine=.7), hochparterre=[.25, .4], band=0, symmetrie=.3)
    K.regeln = HAUS

    # ---------- Auswahl der Teile je Spielart ----------
    fenster_eg = lambda *fam, gew=1: [T(n, rolle='eg', art='fenster', familie=None, familien=[f], gewicht=g * gew) for f in fam for n, g in {'kryss': (('og_kryss', 5), ('og_kryss_s', .8)), 'spross': (('og_spross', 5), ('og_spross_s', .8)), 'enkel': (('og_enkel', 3), ('og_enkel_b', 3))}[f]]
    FEN = [T('og_kryss'), T('og_kryss_s'), T('og_spross'), T('og_spross_s'), T('og_enkel'), T('og_enkel_b')]
    TUER = [T('eg_tuer', oben=2.14, familien=['kryss', 'spross']), T('eg_tuer_b', oben=2.12, familien=['enkel']), T('treppe'), T('keller')]
    BAND = [T('sims'), T('band'), T('sockel'), T('ecke')]
    DACHT = [T('dach_pipe'), T('dach_pipe_b'), T('dach_stige'), T('dach_fang')]
    ANB = [T('anbau_lykt'), T('anbau_ved'), T('anbau_pumpe'), T('anbau_stige')]
    N_HAUS = FEN + fenster_eg('kryss', 'spross', 'enkel') + TUER + [T('eg_laden', oben=2.2, gewicht=.12, familien=['kryss', 'spross'])] + BAND + DACHT + ANB
    N_ISLAND = [T('og_kryss'), T('og_kryss_s'), T('og_spross', gewicht=3), T('og_spross_s', gewicht=.6)] + fenster_eg('kryss', 'spross') + [T('eg_tuer', oben=2.14), T('treppe'), T('keller'), T('eg_laden', oben=2.2, gewicht=.15)] + BAND + [T('dach_pipe'), T('dach_pipe_b', gewicht=.5), T('dach_stige', gewicht=.5)] + [T('anbau_lykt'), T('anbau_pumpe', anteil=.03), T('anbau_stige', anteil=.04)]
    N_BRYGGE = [T('og_spross'), T('og_spross_s', gewicht=.6), T('og_kryss', gewicht=3), T('og_kryss_s', gewicht=.5), T('og_luke')] + fenster_eg('kryss', 'spross', gew=.5) + [T('eg_tuer_b', oben=2.12, gewicht=1), T('eg_laden', oben=2.2, gewicht=5), T('eg_port', gewicht=4)] + [T('sims'), T('band'), T('ecke'), T('krone_gavl')] + [T('dach_pipe_b'), T('dach_pipe', gewicht=.6), T('dach_stige', gewicht=.5)] + [T('anbau_lykt', anteil=.12), T('anbau_skilt', anteil=.2)]
    N_TORV = [T('og_spross', gewicht=4), T('og_spross_s', gewicht=3), T('og_kryss_s', gewicht=2, familie='spross')] + fenster_eg('spross') + [T('eg_tuer_b', oben=2.12, familien=None), T('treppe'), T('eg_port', gewicht=.25, sitz=-.25)] + [T('sims'), T('sockel'), T('ecke', waende=['panel'])] + [T('dach_pipe'), T('dach_pipe_b')] + [T('anbau_ved', anteil=.2), T('anbau_lykt', anteil=.03)]
    if ROH:
        return roh(K, BILD.replace('.png', '-holz.png'))
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    K.fertig(None)
    K._js = json.load(open(os.path.join(AUS, 'norden.json'), encoding='utf-8'))
    spielart(K, 'norden_blech', N_HAUS, BLECHHAUS, ['panel', 'ligg', 'falz'], 'norden')
    spielart(K, 'norden_island', N_ISLAND, ISLAND, ['well'], 'norden')
    spielart(K, 'norden_brygge', N_BRYGGE, BRYGGE, ['ligg', 'panel', 'tegl'], 'norden')
    spielart(K, 'norden_torv', N_TORV, TORV, ['laft', 'panel', 'torv'], 'norden')
    spielart(K, 'norden', N_HAUS, HAUS, ['panel', 'ligg', 'tegl'])
    if BILD:
        R = lambda *n: list(n)
        K.regeln = dict(HAUS, feld=[2.6, 2.6], geschoss=2.7, erdgeschoss=2.9)
        K.vorschau(BILD.replace('.png', '-holz.png'), reihen=[R('eg_tuer', 'og_kryss', 'eg_tuer_b', 'eg_laden', 'eg_port', 'anbau_ved', 'anbau_pumpe'), R('og_kryss', 'og_kryss_s', 'og_spross', 'og_spross_s', 'og_enkel', 'og_enkel_b', 'og_luke')],
                   wand=(.25, .03, .02), akzent=(.02, .05, .03), feld=2.6)


# ====================================================================================================================
# Teile-Bild 2: verputzte Mietshäuser der Städte (norden_stadt)
# ====================================================================================================================
def stadt():
    K = Bausatz('norden_stadt', LIB, AUS)
    NEIG = 34
    FAL = stehfalz()
    K.foto('stukk', 'plastered_wall', 2.0, hell=.74, farbe=(1., .985, .95), schmutz=.7, var=.08, streifen=.55, relief=.5, kante=.005, dichte=.9)   # heller Stuck: Rahmen, Gesimse
    K.foto('puss', 'plastered_wall', 2.0, tint='wand', hell=.78, schmutz=.55, var=.07, streifen=.4, relief=.6, kante=.004, dichte=.6)              # Putz in der Hausfarbe
    K.foto('granitt', 'Bricks076A', 2.0, farbe=(1.05, 1.03, 1.0), schmutz=.6, var=.1, streifen=.3, moos=.2, relief=1.1, kante=.006, dichte=.7)
    K.foto('trinn', 'Granite002B', 1.0, hell=.38, schmutz=.7, var=.1, streifen=.3, relief=.5, kante=.008, dichte=.6)
    K.foto('pipe', 'plastered_wall', 2.0, hell=.50, farbe=(1., .97, .92), schmutz=.7, var=.1, streifen=.6, relief=.7, kante=.004, dichte=.5)
    K.foto('tegl', 'Bricks085', 2.4, hoehe=1.2, schmutz=.6, var=.1, streifen=.3, relief=1.1, kante=.004, dichte=.6)
    K.lack('karm', 'PaintedWood009C', 1.1, abrieb=.3)                                             # Fensterrahmen und Ladenfronten in der Akzentfarbe (Leinölfarben)
    K.lack('port', 'PaintedWood009C', 1.1, hell=.6, bretter=.16, abrieb=.5, dichte=.7)            # Tore und Haustüren, dunkler
    K.glas('glas', vorhang=.55)
    K.eisen('jern')
    K.farbton('blikk', (.045, .047, .05), rau=.48, schmutz=.35, var=.1)
    K.farbton('markise', (.62, .60, .56), rau=.85, tint='akzent', schmutz=.5, var=.12)
    quellen_richten(K)

    def tvindu(b, L, tief=.15, los=.70, mat='karm', oben=0):
        """Fenster mit Mittelpfosten und Kämpfer; oben > 0: so viele senkrechte Sprossen je Oberlicht"""
        x0, x1, y0, y1 = grenz(L)
        b.fenster(L, tief, mat, 'glas', nx=2, ny=1, rb=.055, rt=.05)
        yt, zg = y0 + (y1 - y0) * los, -tief - .03
        b.quader(x0, yt - .04, zg, x1, yt + .04, -tief + .015, mat, ohne='hlr')
        for s in (-1, 1):
            for i in range(oben):
                x = s * (.033 + (x1 - .055 - .033) * (i + 1) / (oben + 1))
                sprosse(b, x - .011, yt + .04, x + .011, y1 - .055, zg + .008, mat)

    def steinbank(b, w, y=0., aus=.11, ueber=.2):
        b.profil([(.03, y - .055), (aus - .02, y - .055), (aus, y - .035), (aus, y - .006), (-.02, y + .014)], -w / 2 - ueber, w / 2 + ueber, 'stukk', enden=True)

    STUCK = [(.13, 0), (.13, .03), (.10, .045), (.02, .045), (0, .03), (0, -.15)]
    BANDR = [(.11, 0), (.11, .022), (0, .022), (0, -.14)]

    # ---------- Familie klassisk (um 1880): Stuckrahmen, gerade Verdachung auf zwei Konsolen, Brüstungsfeld ----------
    W, H = 1.05, 1.72
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    b = K.teil('og_klassisk', 'og', loch=L, sitz=.70, gewicht=1, familie='klassisk')
    b.zug(STUCK, L, 'stukk')
    steinbank(b, W)
    tvindu(b, L)
    yh = H + .15
    b.profil([(0, yh), (.05, yh), (.10, yh + .05), (.14, yh + .07), (.14, yh + .10), (0, yh + .13)], -W / 2 - .25, W / 2 + .25, 'stukk', enden=True)
    for s in (-1, 1):
        b.quader(s * (W / 2 + .075) - .05, H - .12, 0, s * (W / 2 + .075) + .05, yh, .085, 'stukk', ohne='hou')
    b.quader(-W / 2 + .04, -.52, 0, W / 2 - .04, -.16, .022, 'stukk', ohne='h')

    # edles Fenster im ersten Obergeschoss: dasselbe unter einem flachen Dreiecksgiebel
    HE_ = 1.66
    LE_ = bogen('gerade', -W / 2, W / 2, 0, HE_)
    b = K.teil('og_edel', 'og', loch=LE_, sitz=.60, gewicht=1, edel=1)
    b.zug(STUCK, LE_, 'stukk')
    steinbank(b, W)
    tvindu(b, LE_)
    yh, xa = HE_ + .15, W / 2 + .27
    b.profil([(0, yh), (.05, yh), (.11, yh + .05), (.11, yh + .08), (0, yh + .08)], -xa, xa, 'stukk', enden=True)
    yb, yp = yh + .08, yh + .30
    b.flaeche([(-xa + .06, yb, .05), (xa - .06, yb, .05), (0, yp - .06, .05)], 'stukk')
    for s in (-1, 1):
        flate(b, [(s * xa, yb, 0), (s * xa, yb, .13), (0, yp, .13), (0, yp, 0)], 'stukk', (s * .3, 1, 0))
        flate(b, [(s * xa, yb, .13), (0, yp, .13), (0, yp - .07, .13), (s * (xa - .1), yb, .13)], 'stukk', (0, 0, 1))
        flate(b, [(s * (xa - .1), yb, .13), (0, yp - .07, .13), (0, yp - .07, .05), (s * (xa - .1), yb, .05)], 'stukk', (-s * .3, -1, 0))
        b.quader(s * (W / 2 + .075) - .05, HE_ - .12, 0, s * (W / 2 + .075) + .05, yh, .085, 'stukk', ohne='hou')
    b.quader(-W / 2 + .04, -.46, 0, W / 2 - .04, -.16, .022, 'stukk', ohne='h')

    # ---------- Familie jugend (um 1905): schlichtes Putzband mit Schlussstein, Oberlichter mit kleinen Scheiben ----------
    WJ, HJ = 1.12, 1.70
    LJ = bogen('gerade', -WJ / 2, WJ / 2, 0, HJ)
    b = K.teil('og_jugend', 'og', loch=LJ, sitz=.72, gewicht=1, familie='jugend')
    b.zug(BANDR, LJ, 'stukk')
    steinbank(b, WJ, aus=.09, ueber=.14)
    tvindu(b, LJ, tief=.14, oben=2)
    b.quader(-.075, HJ + .02, 0, .075, HJ + .22, .05, 'stukk', ohne='h')

    # ---------- Familie tjugo (1920er, nordischer Klassizismus): glatte Wand, Fenster fast bündig mit vielen kleinen Scheiben, Blechbank ----------
    WZ, HZ = 1.0, 1.48
    LZ = bogen('gerade', -WZ / 2, WZ / 2, 0, HZ)
    b = K.teil('og_tjugo', 'og', loch=LZ, sitz=.82, gewicht=1, familie='tjugo')
    b.zug([(.045, .0), (.045, .012), (0, .012), (0, -.06)], LZ, 'puss')
    b.fenster(LZ, .06, 'karm', 'glas', nx=2, ny=3, rb=.05, sb=.026, rt=.045)
    b.profil([(.0, -.035), (.055, -.04), (.055, -.026), (-.06, .012)], -WZ / 2 - .03, WZ / 2 + .03, 'blikk', enden=True)

    # ---------- Fenstertür mit kleinem Balkon: Steinplatte auf zwei Konsolen, Eisengitter ----------
    WB, HB_ = 1.05, 2.28
    LB = bogen('gerade', -WB / 2, WB / 2, 0, HB_)
    b = K.teil('og_balkon', 'og', loch=LB, sitz=.08, gewicht=1, balkon=1)
    b.zug(BANDR, LB, 'stukk')
    tvindu(b, LB, tief=.14, los=.76)
    BX, BZ = .92, .56
    b.profil([(0, -.14), (BZ - .03, -.14), (BZ, -.11), (BZ, -.02), (BZ - .02, 0), (0, 0)], -BX, BX, 'stukk', enden=True)
    for x in (-BX + .2, BX - .2):
        b.flaeche([(x - .06, -.14, 0), (x - .06, -.14, BZ - .14), (x - .06, -.30, BZ - .34), (x - .06, -.48, .05), (x - .06, -.48, 0)][::-1], 'stukk')
        b.flaeche([(x + .06, -.14, 0), (x + .06, -.14, BZ - .14), (x + .06, -.30, BZ - .34), (x + .06, -.48, .05), (x + .06, -.48, 0)], 'stukk')
        b.viereck((x - .06, -.48, .05), (x + .06, -.48, .05), (x + .06, -.30, BZ - .34), (x - .06, -.30, BZ - .34), 'stukk')
        b.viereck((x - .06, -.30, BZ - .34), (x + .06, -.30, BZ - .34), (x + .06, -.14, BZ - .14), (x - .06, -.14, BZ - .14), 'stukk')
    zr = BZ - .05
    b.stab((-BX + .03, .95, zr), (BX - .03, .95, zr), .035, 'jern')
    b.stab((-BX + .03, .10, zr), (BX - .03, .10, zr), .022, 'jern')
    for i in range(9):
        x = -BX + .04 + i * (2 * BX - .08) / 8
        blatt(b, [(x - .009, .10, zr), (x + .009, .10, zr), (x + .009, .95, zr), (x - .009, .95, zr)], 'jern')
    for s in (-1, 1):
        b.stab((s * (BX - .03), .95, .02), (s * (BX - .03), .95, zr), .035, 'jern')
        b.stab((s * (BX - .03), .10, .02), (s * (BX - .03), .10, zr), .022, 'jern')
        for j in range(1, 3):
            z = .02 + (zr - .02) * j / 3
            blatt(b, [(s * (BX - .03), .10, z - .009), (s * (BX - .03), .10, z + .009), (s * (BX - .03), .95, z + .009), (s * (BX - .03), .95, z - .009)], 'jern')

    # ---------- Gaube im Mansarddach: mit schwarzem Blech verkleidet, Pultdach ----------
    WM, HM, SM, ZF = .88, 1.26, .72, .06
    XM, YU, YO = WM / 2 + .13, -.12, HM + .13
    LM = [(-XM, YU), (XM, YU), (XM, YO), (-XM, YO)]
    b = K.teil('dg_kupe', 'dg', loch=LM, sitz=SM, gewicht=1)
    zb = lambda y: -.33 * (y + SM) - .06                       # dort liegt die steile Dachfläche
    rahmenflaeche(b, -XM, YU, XM, YO, -WM / 2, 0, WM / 2, HM, ZF, 'blikk')
    LW = bogen('gerade', -WM / 2, WM / 2, 0, HM)
    b.zug([(0, ZF), (0, ZF - .06)], LW, 'blikk')
    b.fenster(LW, -(ZF - .06), 'karm', 'glas', nx=2, ny=2, rb=.05, sb=.026, rt=.04)
    for s in (-1, 1):
        flate(b, [(s * XM, YU, ZF), (s * XM, YO, ZF), (s * XM, YO, zb(YO)), (s * XM, YU, zb(YU))], 'blikk', (s, 0, 0))
    ya, yb_, zh = YO + .02, YO + .20, zb(YO + .2) - .1
    flate(b, [(-XM - .07, ya, ZF + .09), (XM + .07, ya, ZF + .09), (XM + .07, yb_, zh), (-XM - .07, yb_, zh)], 'blikk', (0, 1, .2))
    flate(b, [(-XM - .07, ya - .06, ZF + .09), (XM + .07, ya - .06, ZF + .09), (XM + .07, ya, ZF + .09), (-XM - .07, ya, ZF + .09)], 'blikk', (0, 0, 1))
    flate(b, [(-XM - .07, ya - .06, ZF + .09), (XM + .07, ya - .06, ZF + .09), (XM + .07, ya - .06, ZF), (-XM - .07, ya - .06, ZF)], 'blikk', (0, -1, 0))
    for s in (-1, 1):
        flate(b, [(s * (XM + .07), ya - .06, ZF + .09), (s * (XM + .07), ya, ZF + .09), (s * (XM + .07), yb_, zh), (s * (XM + .07), yb_ - .06, zh)], 'blikk', (s, 0, 0))

    # ---------- Erdgeschoss ----------
    # Laden: dunkle Holzfront in der Akzentfarbe, Granitsockel, großes Schaufenster mit Oberlichtern, zurückgesetzte Tür, Schildfeld
    WS, HS = 2.5, 2.85
    LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)

    def ladenfront(name, mitte, markise, gewicht):
        b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.03, gewicht=gewicht, boden=1, breit=1, vorn=1)
        b.zug([(.09, 0), (.09, .04), (0, .04), (0, -.12)], LS, 'karm')
        YS, YT_ = HS - .42, 2.02                                    # Unterkante Schildfeld, Kämpfer
        b.quader(-WS / 2, YS, -.12, WS / 2, HS, .03, 'port', ohne='hlro')
        b.quader(-WS / 2, YS - .05, -.12, WS / 2, YS, .05, 'karm', ohne='hlr')
        xt0, xt1 = (-.46, .46) if mitte else (WS / 2 - .98, WS / 2 - .06)
        for xa, xb in ((-WS / 2, xt0), (xt1, WS / 2)):
            if xb - xa < .1:
                continue
            b.quader(xa, 0, -.12, xb, .46, -.02, 'granitt', ohne='hlru')
            sprosse(b, xa, .46, xb, YS - .05, -.10, 'glas')
            b.quader(xa, YT_ - .03, -.10, xb, YT_ + .03, -.06, 'karm', ohne='hlr')
            b.quader(xa, .46, -.10, xb, .52, -.05, 'karm', ohne='hlr')
            n = max(1, round((xb - xa) / .75))
            for i in range(1, n):
                x = xa + (xb - xa) * i / n
                b.quader(x - .028, .52, -.10, x + .028, YS - .05, -.06, 'karm', ohne='hou')
        # Türnische
        zt = -.42
        flate(b, [(xt0, 0, -.12), (xt0, 0, zt), (xt0, YS - .05, zt), (xt0, YS - .05, -.12)], 'karm', (1, 0, 0))
        flate(b, [(xt1, 0, -.12), (xt1, 0, zt), (xt1, YS - .05, zt), (xt1, YS - .05, -.12)], 'karm', (-1, 0, 0))
        flate(b, [(xt0, YS - .05, -.12), (xt1, YS - .05, -.12), (xt1, YS - .05, zt), (xt0, YS - .05, zt)], 'karm', (0, -1, 0))
        flate(b, [(xt0, .0, -.12), (xt1, .0, -.12), (xt1, .0, zt), (xt0, .0, zt)], 'trinn', (0, 1, 0))
        tuerblatt(b, xt0 + .05, xt1 - .05, .0, 2.02, zt + .01, 'karm', 'rute')
        sprosse(b, xt0, 2.02, xt1, YS - .05, zt + .012, 'glas')
        rahmenflaeche(b, xt0, 0, xt1, YS - .05, xt0 + .05, 0, xt1 - .05, YS - .1, zt + .02, 'karm')
        b.quader(-WS / 2 - .2, -.2, 0, WS / 2 + .2, 0, .10, 'trinn', ohne='hu')
        if markise:   # ausgefahrene Markise: schräges Tuch mit Volant an zwei Armen
            MY, MZ, MX = YS - .06, 1.15, WS / 2 + .05
            blatt(b, [(-MX, MY - .5, MZ), (MX, MY - .5, MZ), (MX, MY, .06), (-MX, MY, .06)], 'markise')
            blatt(b, [(-MX, MY - .68, MZ), (MX, MY - .68, MZ), (MX, MY - .5, MZ), (-MX, MY - .5, MZ)], 'markise')
            for x in (-MX + .03, MX - .03):
                rohr(b, (x, MY - .51, MZ), (x, MY - .75, .05), .022, 'jern')
    ladenfront('eg_butikk', False, False, 2)
    ladenfront('eg_butikk_b', True, True, 1.4)

    # Torweg zum Hof: Stichbogen im Stuckrahmen mit Schlussstein, zweiflügliges Holztor, Radabweiser aus Granit
    WP, KP, SP = 2.2, 2.35, .48
    LP = bogen('segment', -WP / 2, WP / 2, 0, KP, SP, n=8)
    b = K.teil('eg_port', 'eg', art='tor', loch=LP, sitz=.03, gewicht=.7, boden=1, breit=1)
    b.zug([(.24, 0), (.24, .05), (.20, .07), (0, .07), (0, -.38)], LP, 'stukk')
    b.scheibe(LP, -.38, 'port')
    b.quader(-.02, 0, -.38, .02, KP + SP, -.35, 'port', ohne='hou')
    b.quader(-WP / 2, KP - .06, -.38, WP / 2, KP + .06, -.33, 'port', ohne='hlr')
    for s in (-1, 1):
        for ya, yb in ((.2, 1.0), (1.14, KP - .2)):
            xa, xb = sorted((s * .14, s * (WP / 2 - .14)))
            b.quader(xa, ya, -.38, xb, yb, -.36, 'port', ohne='h')
        b.dreh([(.13, 0), (.11, .26), (.05, .44), (.0, .47)], s * (WP / 2 - .01), .06, 6, 'granitt')
        b.quader(s * .1 - .02, 1.05, -.38, s * .1 + .02, 1.2, -.32, 'jern', ohne='h')
    b.quader(-.10, KP + SP - .03, .06, .10, KP + SP + .27, .12, 'stukk', ohne='h')

    # Haustür: zweiflüglig mit Glas, darüber ein Oberlicht, Stuckrahmen mit Gesims, Granitstufe
    WT, HT, HO = 1.3, 2.2, 2.72
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HO)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LT, sitz=.14, gewicht=1, boden=1)
    b.zug([(.16, 0), (.16, .035), (.12, .055), (.02, .055), (0, .035), (0, -.24)], LT, 'stukk')
    b.profil([(0, HO + .19), (.07, HO + .19), (.13, HO + .24), (.17, HO + .26), (.17, HO + .30), (0, HO + .33)], -WT / 2 - .3, WT / 2 + .3, 'stukk', enden=True)
    for s in (-1, 1):
        xa, xb = sorted((s * .012, s * WT / 2))
        tuerblatt(b, xa, xb, 0, HT, -.22, 'port', 'rute', griff=-s)
    b.quader(-WT / 2, HT, -.22, WT / 2, HT + .07, -.17, 'port', ohne='hlr')
    sprosse(b, -WT / 2, HT + .07, WT / 2, HO, -.21, 'glas')
    for x in (-WT / 6, WT / 6):
        sprosse(b, x - .012, HT + .07, x + .012, HO, -.20, 'port')
    b.quader(-WT / 2 - .3, -.14, 0, WT / 2 + .3, 0, .36, 'trinn', ohne='hu')

    # Fenster im Erdgeschoss: Putzband mit Schlussstein
    WG, HG = 1.1, 1.75
    LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
    b = K.teil('eg_fenster', 'eg', art='fenster', loch=LG, sitz=1.05, gewicht=3)
    b.zug(BANDR, LG, 'stukk')
    steinbank(b, WG, aus=.09, ueber=.14)
    tvindu(b, LG, tief=.14)
    b.quader(-.075, HG + .02, 0, .075, HG + .22, .05, 'stukk', ohne='h')

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=1.2)             # Hauptgesims aus Stuck mit Zahnschnitt, oben mit Blech abgedeckt (dort liegt die Rinne)
    b.profil([(0, -.52), (.03, -.52), (.03, -.36), (.06, -.34), (.06, -.30), (.24, -.22), (.30, -.20), (.30, -.10), (.36, -.06), (.36, -.012)], 0, 1.2, 'stukk')
    b.profil([(.36, -.012), (.375, .0), (.375, .022), (.0, .06)], 0, 1.2, 'blikk')
    for i in range(4):
        b.quader(.065 + i * .3, -.30, .06, .225 + i * .3, -.225, .17, 'stukk', ohne='ho')
    b = K.teil('band', 'band', breite=2.0)             # Gurtgesims über dem Erdgeschoss
    b.profil([(0, -.10), (.03, -.10), (.05, -.06), (.05, .03), (.08, .06), (.08, .09), (0, .12)], 0, 2.0, 'stukk')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # Granitsockel
    b.profil([(.06, 0), (.06, .62), (.03, .68), (0, .68)], 0, 2.0, 'granitt')
    b = K.teil('ecke', 'ecke', familien=['klassisk'])  # Eckquader aus Stuck, abwechselnd lang und kurz
    for i in range(5):
        b.quader(-.27, i * .66 + .03, 0, -.27 + (.54 if i % 2 == 0 else .36), i * .66 + .63, .035, 'stukk', ohne='hl')

    # ---------- Dach ----------
    b = K.teil('dach_skorstein', 'dach', art='kamin', gewicht=3, nur='schraeg')   # langer Kaminkopf mit drei Zügen, verputzt, Blechhauben
    b.quader(-.70, -1.2, -.27, .70, 1.45, .27, 'pipe', ohne='uo')
    b.quader(-.74, 1.45, -.31, .74, 1.55, .31, 'tegl')
    b.quader(-.70, 1.55, -.27, .70, 1.585, .27, 'blikk', ohne='u')
    for cx in (-.45, 0, .45):
        b.quader(cx - .13, 1.585, -.13, cx + .13, 1.70, .13, 'jern', ohne='uo')
        b.quader(cx - .18, 1.70, -.18, cx + .18, 1.735, .18, 'blikk')
    b = K.teil('dach_pipe', 'dach', art='kamin', gewicht=1.5, nur='schraeg')
    kamin_ziegel(b)
    b = K.teil('dach_huv', 'dach', art='kamin', gewicht=1, nur='schraeg')         # Lüftungshaube aus schwarzem Blech
    b.quader(-.26, -.8, -.26, .26, .62, .26, 'blikk', ohne='uo')
    for s in (-1, 1):
        flate(b, [(-.33, .60, s * .33), (.33, .60, s * .33), (.33, .82, 0), (-.33, .82, 0)], 'blikk', (0, 1, s * .5))
        flate(b, [(s * .33, .60, -.33), (s * .33, .60, .33), (s * .33, .82, 0)], 'blikk', (s, 0, 0))
    b = K.teil('dach_stige', 'dach', art='liegend', gewicht=1.5, neigung=NEIG, nur='schraeg')
    dachleiter(b, NEIG, l=3.8)
    b = K.teil('dach_fang', 'dach', art='gaube', gewicht=1)
    schneefang(b, NEIG)

    # ---------- Anbauten ----------
    b = K.teil('anbau_lykt', 'anbau', hoehe=3.0, anteil=.05, geschosse='eg')
    lykt(b, 0, 0)
    b = K.teil('anbau_skilt', 'anbau', platz='grenze', hoehe=3.25, anteil=.10, geschosse='eg')
    rohr(b, (0, 0, 0), (0, 0, .86), .028, 'jern')
    rohr(b, (0, -.38, .0), (0, -.02, .40), .02, 'jern')
    b.quader(-.018, -.50, .22, .018, -.07, .82, 'karm')
    for z in (.30, .74):
        rohr(b, (0, -.07, z), (0, 0, z), .012, 'jern')
    b = K.teil('anbau_roer', 'anbau', platz='rand', dehnen=1, hoehe=0, anteil=.6)   # Fallrohr aus schwarzem Blech mit Wasserfangkasten, wird auf die Wandhöhe gedehnt
    b.quader(-.045, .35, .05, .045, 2.86, .14, 'blikk', ohne='ou')
    b.quader(-.09, 2.86, .03, .09, 3.0, .19, 'blikk', ohne='u')
    rohr(b, (0, .35, .095), (0, .18, .26), .09, 'blikk')
    for y in (1.0, 2.2):
        b.quader(-.06, y, 0, .06, y + .03, .145, 'jern', ohne='h')

    # ---------- Kacheln und Regeln ----------
    kachel(K, 'puss', 'plastered_wall', 2.0, hell=.82)
    kachel(K, 'granitt', 'Bricks076A', 2.0)
    kachel(K, 'mur', 'Bricks085', 2.4)
    eigene_kachel(K, 'falz', 'norden_falz', 2.4)
    PASTELL = ['#e3b76a', '#dcae5e', '#ecd9a0', '#e9e2d0', '#cf8f6e', '#dba88a', '#b9c2a8', '#b7c4cc', '#d9c9a8', '#c9b79a', '#e6c98a', '#d6d2c6', '#c4a08a', '#a9b4a0', '#e8dcc0', '#bfae98']
    STADT = {
        'feld': [2.6, 3.3], 'geschoss': 3.3, 'erdgeschoss': 4.0, 'rand': .5,
        'wand': {'name': 'puss', 'kachel': 'puss', 'mauer': 'mur', 'abplatzen': .06, 'feucht': .3, 'algen': .12, 'flecken': .35, 'eg': 'granitt', 'egAnteil': .4},
        'waende': [{'name': 'granitt', 'kachel': 'granitt', 'abplatzen': 0, 'feucht': .25, 'algen': .15, 'flecken': .15, 'farben': ['#f4f2ee', '#e4e0dc', '#fff4e8', '#d8dadc'], 'nur': 'eg'}],
        'farben': {'wand': PASTELL, 'akzent': ['#e9e5d8', '#e4dfd0', '#5a3a28', '#4a2f22', '#2f4a3a', '#6e2f24', '#b88a3a', '#3a4a5a', '#ddd8c8', '#7a4a2a']},
        'dach': {'form': 'sattel', 'formen': [['mansarde', 2], ['sattel', 3]], 'neigung': NEIG, 'ueberstand': .12, 'kachel': 'falz', 'farbe': '#2a2c2e',
                 'farben': ['#2a2c2e', '#232527', '#2e3033', '#6fa08c', '#7fae9a', '#6e2a22', '#4a4f52'], 'kamine': 2.3, 'gauben': {'anteil': .85, 'abstand': 2.4, 'hoch': .07}},
        'haus': {'breite': [14, 24], 'traufsprung': 1.8},
        'balkon': .3, 'balkonGeschosse': [1, 2, 3], 'edel': .3, 'band': .85, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .65, 'tueren': {'abstand': 17, 'mitte': .5, 'wand': 3.0},
        'hof': {'fenster': .7}, 'brandwand': {'farbe': '#b9b4a8'},
    }
    K.regeln = STADT
    if ROH:
        return roh(K, BILD.replace('.png', '-stadt.png'))
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))
    K.fertig(None)
    if BILD:
        R = lambda *n: list(n)
        K.vorschau(BILD.replace('.png', '-stadt.png'), reihen=[R('eg_butikk', 'eg_tuer', 'eg_port', 'eg_butikk_b', 'eg_fenster'), R('og_edel', 'og_klassisk', 'og_balkon', 'og_jugend', 'og_tjugo'), R('og_klassisk', 'og_jugend', 'og_tjugo', 'dg_kupe', 'og_klassisk')],
                   wand=(.72, .46, .16), akzent=(.10, .05, .03), feld=3.0)


# Wo welche Spielart passt (Vorschlag für die Auswahl je Gebäude):
#   norden_stadt    Innenstädte ab etwa 50 000 Einwohnern: Wandhöhe ab 11 m oder geschlossene Blockrandbebauung (Häuser mit gemeinsamen Wänden und mehr als 14 m Straßenfront)
#   norden_brygge   Holzhäuser in geschlossener Zeile am Wasser oder in der Altstadt: Front bis 9 m, gemeinsame Wände, Wandhöhe 6 bis 12 m (Bergen, Trondheim, Stavanger, Porvoo, Rauma)
#   norden_island   Island und Färöer-Orte (Tórshavn), auch Spitzbergen und Grönland: alle Wohnhäuser unter 11 m
#   norden_torv     abseits der Orte: Hütten und Höfe im Fjell und Wald (Grundfläche bis etwa 90 m2, kein Ort im Umkreis), Freilichtmuseen, auf den Färöern außerhalb der Orte
#   norden_blech    Finnland, Schweden nördlich von Gävle, Nordnorwegen (Nordland, Troms, Finnmark), ländliches Kanada und Alaska: alle Holzhäuser unter 11 m
#   norden          alles übrige: Norwegen, Süd- und Mittelschweden, Åland; Häuser unter 11 m
for was, bau in (('holz', holz), ('stadt', stadt)):
    if NUR in ('', was):
        bau()
