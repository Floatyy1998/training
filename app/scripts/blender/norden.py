# Bausatz Norden (Norwegen, Schweden, Finnland, Island, Färöer; auch ländliches Kanada und Alaska). Zwei Teile-Bilder, zehn Spielarten:
#   norden          Holzhaus in Dorf, Vorort und Kleinstadt: stehende Schalung mit Deckleisten (Falunrot, Ocker, Weiß, Graublau, Teerbraun) oder liegende Bretter,
#                   weiße Eckbretter und breite weiße Fensterfutter mit Sprossenfenstern, Windfang mit Giebeldach vor der Tür, hoher Betonsockel mit Kellerfenstern,
#                   steiles Dach mit schwarzen Pfannen, Zwerchhaus, Schneefang, Dachleiter, Kamin mit Blechhut, Wärmepumpe, Birkenholzstoß, Rettungsleiter
#   norden_schweden dasselbe Haus mit roten Pfannen und viel Falunrot, ohne Zwerchhaus
#   norden_blech    dasselbe Haus mit schwarzem Stehfalzblech (Nordschweden, Nordnorwegen, ländliches Kanada und Alaska)
#   norden_finnland Stehfalzblech in Schwarz, Oxidrot, Grün, Grau, finnische Ladenschilder
#   norden_island   Island: Wellblech an der Wand in kräftigen Farben, weiße Futter, Wellblechdach in Rot, Grün, Blau, Schwarz
#   norden_brygge   Kaihäuser wie in Bergen: schmale Holzgiebel zur Straße in der Zeile, liegende Bretter, Ladeluken übereinander, Kranbalken, Windbretter
#   norden_kueste   Fischerhütten und Bootshäuser an der Küste (Lofoten-Rorbuer): roter Giebel zum Wasser auf Holzpfählen, Bohlensteg, Bojen und Taue an der Wand, Bootstore bis zum Boden
#   norden_torv     Grasdach: geteerte Blockhäuser und Hütten (Färöer, norwegisches Fjell, alte Höfe, isländische Torfhöfe)
#   norden_stadt    verputzte Mietshäuser des 19. und frühen 20. Jahrhunderts (Stockholm, Helsinki, Oslo, Göteborg): Pastellputz über Granitsockel,
#                   Stuckrahmen, farbige Fensterrahmen, Läden mit Auslage, Torwege, schwarzes Blechdach mit Mansarde, Gauben, Kaminreihen
#   norden_stadt_finnland   dasselbe mit finnischen Ladenschildern
#   (norden_stadt hat ein eigenes Teile-Bild; alle anderen teilen sich norden.glb und die Bilder von norden)
# Wo welche Spielart passt: siehe Tabelle am Ende der Datei bei den Regeln.
# Aufruf: blender -b --factory-startup -P norden.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png oder -] [holz|stadt]   (ohne viertes Wort beide nacheinander)
# RAMPE_ROH=1: nichts backen, nur die Formen grau rendern (Sekunden statt Minuten), Bilder nach <Vorschaubild>-<holz|stadt>-<n>.png
import math, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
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


# Die Dachfläche bekommt im Programm helle Flechten in fester Farbe, malgenommen mit der Kachel. Auf Blech und schwarzen Pfannen gibt es die kaum: Die Dachkacheln sind deshalb um DUNKEL
# dunkler und die Dachfarben um dasselbe heller. Das Dach sieht gleich aus, die Flechten sind fast dreimal schwächer
DUNKEL = .37


def heller(farben):
    aus = []
    for f in farben:
        lin = von_srgb(np.array([int(f[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32))
        aus.append('#%02x%02x%02x' % tuple(int(round(float(v) * 255)) for v in np.clip(nach_srgb(np.clip(lin / DUNKEL, 0, 1).astype(np.float32)), 0, 1)))
    return aus


def eigene_kachel(K, schluessel, name, breite, n=1024, dach=False):
    """Legt eine selbst erzeugte Kachel als <name>_c/_c_k/_n/_orm.webp in den Ausgabeordner. dach: das Farbbild um DUNKEL dunkler unter <name>_dach_c, Relief und Rauheit gemeinsam"""
    d = os.path.join(EIGEN, name)
    c = lade(os.path.join(d, 'color.jpg'), n)[:, :, :3]
    nc = name
    if dach:
        nc, c = name + '_dach', nach_srgb((von_srgb(c) * DUNKEL).astype(np.float32))
    schreibe(os.path.join(AUS, nc + '_c.webp'), c, 88)
    schreibe(os.path.join(AUS, nc + '_c_k.webp'), halb(c), 86)
    schreibe(os.path.join(AUS, name + '_n.webp'), lade(os.path.join(d, 'normal.jpg'), n, True)[:, :, :3], 92)
    o = np.zeros((n, n, 3), np.float32)
    o[:, :, 0] = lade(os.path.join(d, 'ao.jpg'), n, True)[:, :, 0]
    o[:, :, 1] = lade(os.path.join(d, 'rough.jpg'), n, True)[:, :, 0]
    schreibe(os.path.join(AUS, name + '_orm.webp'), o, 90)
    K.kacheln[schluessel] = {'c': nc + '_c.webp', 'c_k': nc + '_c_k.webp', 'n': name + '_n.webp', 'orm': name + '_orm.webp', 'breite': breite}
    K.quellen[name] = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8'))


def anstrich(K, name, tex, breite, tint=None, hell=.8, farbe=(1., 1., 1.), kontrast=.35, bretter=0., schmutz=.3, streifen=.12, abrieb=.15, moos=0., relief=.4, tiefe=.004, kante=.003, dichte=1.):
    """Deckender Anstrich oder Stein: vom Foto bleibt nur die Helligkeit, um `kontrast` gedämpft (gestrichenes Holz ist ruhiger als rohes). bretter: Brettbreite; die Fugen laufen
    auch auf Flächen, die quer zur Wand stehen, deshalb rechnet das Muster mit x + z"""
    k = K._neu(name, tint, dichte)
    mw = sum(float(w) * f for w, f in zip(K._mittel(tex), (.2126, .7152, .0722)))
    g = k.math('DIVIDE', k.grau(k.bild(K._tex(tex, 'color'), breite)), max(mw, .02))
    v = k.math('MULTIPLY_ADD', k.math('SUBTRACT', g, 1.), kontrast, 1.)
    c = k.farbmal(k.vek(v, v, v), tuple(hell * f for f in farbe))
    pr = K._tex(tex, 'rough')
    r = k.spanne(k.grau(k.bild(pr, breite, True)), 0, 1, .42, .82) if pr else .6
    h = None
    if bretter:
        fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, k.z), bretter)), .5)), .46, .5, 1, 0)
        c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, .42, 1)] * 3))
        h = k.mal(fuge, .006)
    c, r, nrm = K._altern(k, c, r, schmutz, .05, streifen, moos, (.13, .115, .095), kante, abrieb, (.34, .29, .23))
    if h is not None:
        nrm = k.relief(h, 1., 1., nrm)
    pd = K._tex(tex, 'disp')
    if pd and relief:
        nrm = k.relief(k.grau(k.bild(pd, breite, True)), relief, tiefe, nrm)
    k.fertig(c, r, nrm)
    return name


def kachel(K, schluessel, tex, breite, grau=0., relief=1., **kw):
    """Foto als Kachel unter eigenem Namen norden_<schluessel> (andere Bausätze stellen dieselben Fotos anders ein). grau: so viel Farbe wird herausgenommen, 1 = ganz. relief: Stärke des Reliefs"""
    e = K.kachel(schluessel, tex, breite, **kw)
    if relief != 1.:
        q = lade(K._tex(tex, 'normal'), 1024, True)[:, :, :3] * 2 - 1
        q[:, :, :2] *= relief
        q /= np.maximum(np.sqrt((q * q).sum(2, keepdims=True)), 1e-4)
        schreibe(os.path.join(AUS, tex + '_n.webp'), q * .5 + .5, 90)
    if grau:
        c = von_srgb(lade(K._tex(tex, 'color'), 1024)[:, :, :3])
        l = c @ np.array([.2126, .7152, .0722], np.float32)
        c = c * (1 - grau) + l[:, :, None] * grau
        c = nach_srgb(np.clip(c / np.maximum(c.reshape(-1, 3).mean(0), .02) * kw.get('hell', float(l.mean())), 0, 1).astype(np.float32))
        schreibe(os.path.join(AUS, tex + '_c.webp'), c, 88)
        schreibe(os.path.join(AUS, tex + '_c_k.webp'), halb(c), 86)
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
def eben(b, pkt):
    """Abwicklung einer ebenen Fläche in echten Metern, längste Kante waagerecht: schräge Bretter und Dachflächen verschenken so im Teile-Bild keinen Platz"""
    p = np.array(pkt, float)
    k = [p[(i + 1) % len(p)] - p[i] for i in range(len(p))]
    u = max(k, key=lambda q: np.dot(q, q))
    u = u / np.linalg.norm(u)
    n = sum((np.cross(p[i], p[(i + 1) % len(p)]) for i in range(len(p))), np.zeros(3))
    v = np.cross(n / (np.linalg.norm(n) or 1), u)
    o = b._insel()
    return [(o + float(np.dot(q - p[0], u)), float(np.dot(q - p[0], v))) for q in p]


def flate(b, pkt, mat, ut=None):
    """Fläche mit Richtungsangabe: zeigt ihre Normale nicht nach `ut`, wird der Umlauf gedreht"""
    if ut is not None:
        p, nrm = np.array(pkt, float), np.zeros(3)
        for i in range(len(p)):
            nrm += np.cross(p[i], p[(i + 1) % len(p)])
        if np.dot(nrm, ut) < 0:
            pkt = pkt[::-1]
    b.flaeche([tuple(q) for q in pkt], mat, eben(b, pkt))


def blatt(b, pkt, mat):
    """Dünnes Blech oder Brett: dieselbe Fläche von beiden Seiten sichtbar"""
    b.flaeche(pkt, mat, eben(b, pkt))
    b.flaeche(pkt[::-1], mat, eben(b, pkt[::-1]))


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
        b.profil([(0, y0 - .034), (vor + .04, y0 - .034), (vor + .056, y0 - .024), (vor + .056, y0 - .006), (-tief, y0 + .012)], x0 - w - .025, x1 + w + .025, mat, enden=True)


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
    b.quader(-.26, 1.33, -.26, .26, 1.337, .26, 'sot', ohne='u')                 # Ruß um die Öffnung
    b.quader(-.19, 1.337, -.19, .19, 1.44, .19, 'jern', ohne='uo')
    b.quader(-.34, 1.44, -.34, .34, 1.475, .34, 'blikk')


def kamin_ziegel(b):
    """Gemauerter Kamin mit Kragschicht, Blechabdeckung und Rohraufsatz"""
    b.quader(-.31, -.9, -.22, .31, 1.0, .22, 'tegl', ohne='uo')
    b.quader(-.345, 1.0, -.255, .345, 1.09, .255, 'tegl')
    b.quader(-.31, 1.09, -.22, .31, 1.125, .22, 'blikk', ohne='u')
    b.quader(-.25, 1.125, -.17, .25, 1.131, .17, 'sot', ohne='u')
    b.dreh([(.09, 1.131), (.09, 1.36), (.07, 1.36), (.07, 1.30), (.0, 1.30)], -.08, 0, 6, 'sot')      # offenes Rohr, darüber mit Abstand der Regenhut
    b.dreh([(.0, 1.43), (.16, 1.43), (.16, 1.445), (.0, 1.52)], -.08, 0, 6, 'blikk')
    for x in (-.165, .005):
        b.quader(x - .008, 1.30, -.012, x + .008, 1.44, .012, 'jern', ohne='uo')


def bjork(K, name):
    """Stirnseite eines Stoßes aus Birkenscheiten: runde und halbe Hölzer in versetzten Reihen, helles Hirnholz mit Jahresringen, weiße Rinde als Ring, dazwischen Schwarz"""
    k = K._neu(name, None, 1.)
    B, H = .098, .086
    v = k.math('DIVIDE', k.y, H)
    zeile = k.math('FLOOR', v)
    u = k.plus(k.math('DIVIDE', k.plus(k.x, k.z), B), k.mal(k.math('FRACT', k.mal(zeile, .5)), 1.))      # jede zweite Reihe um ein halbes Holz versetzt
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', u), zeile, 0.))
    z, bunt = w.outputs['Value'], k.n('ShaderNodeSeparateColor')
    k.setze(bunt.inputs[0], w.outputs['Color'])
    fu, fv = k.math('SUBTRACT', k.math('FRACT', u), k.spanne(bunt.outputs[0], 0, 1, .46, .54)), k.mal(k.math('SUBTRACT', k.math('FRACT', v), k.spanne(bunt.outputs[1], 0, 1, .46, .54)), H / B)
    d = k.math('DIVIDE', k.math('SQRT', k.plus(k.mal(fu, fu), k.mal(fv, fv))), k.spanne(z, 0, 1, .40, .52))
    schnitt = k.spanne(k.plus(k.mal(fu, k.spanne(bunt.outputs[2], 0, 1, -1, 1)), k.mal(fv, .8)), .12, .14, 0, 1)              # halbe Scheite: gerade Spaltfläche
    gespalten = k.mal(schnitt, k.spanne(z, .55, .56))
    c = k.farbmal(k.mix(z, (.52, .37, .20), (.36, .23, .115)), k.vek(*[k.spanne(k.math('FRACT', k.mal(d, 5.)), 0, 1, .80, 1.06)] * 3))
    c = k.mix(k.spanne(d, .84, .88), c, k.mix(k.spanne(k.rauschen(60, 2, versatz=3.7), .55, .62), (.62, .60, .55), (.06, .05, .045)))
    c = k.mix(k.math('MAXIMUM', k.spanne(d, .98, 1.04), gespalten), c, (.012, .010, .008))
    c, ra, nrm = K._altern(k, c, .85, .3, .06, .12, 0, (.10, .085, .07), .004, 0, None)
    k.fertig(c, ra, k.relief(k.spanne(d, .85, 1.05, 1, 0), 1., .03, nrm))
    return name


# Ladenschilder: nur allgemeine Wörter, keine Namen. Die ersten fünf stimmen auf Norwegisch und Schwedisch, dann Finnisch, dann Isländisch
WORTE = ['KAFÉ', 'KONDITORI', 'BOKHANDEL', 'BLOMSTER', 'APOTEK', 'KAHVILA', 'LEIPOMO', 'KIRJAT', 'KUKAT', 'APTEEKKI', 'KAFFI', 'BAKARÍ', 'BÆKUR', 'BLÓM']
SCHRIFT = os.path.join(EIGEN, 'norden_schrift.png')
LADENART = {'kafe': ('gast', ('KAFÉ', 'KAHVILA', 'KAFFI'), (.045, .028, .020), (.72, .67, .55)), 'bageri': ('brot', ('KONDITORI', 'LEIPOMO', 'BAKARÍ'), (.70, .66, .55), (.13, .045, .025)),
            'bok': ('buecher', ('BOKHANDEL', 'KIRJAT', 'BÆKUR'), (.016, .035, .060), (.70, .58, .30)), 'blomster': ('blumen', ('BLOMSTER', 'KUKAT', 'BLÓM'), (.030, .085, .045), (.76, .74, .66)),
            'apotek': ('dosen', ('APOTEK', 'APTEEKKI', None), (.74, .73, .69), (.03, .16, .08))}      # Ladenart: Auslage, Wörter (sk, fi, is), Grund und Schrift des Schildes
SPRACHE = {'sk': 0, 'fi': 1, 'is': 2}


def schriftbogen():
    """Ein Bild mit allen Wörtern untereinander (weiß auf schwarz, jedes Feld 8:1); die Schilder holen sich ihr Feld daraus. Leert die Szene, also vor dem Bausatz aufrufen"""
    if ROH:
        return
    os.makedirs(EIGEN, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(WORTE)
    noto = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'NotoSansHebrew-Regular.woff2'))   # Noto Sans samt lateinischem Alphabet, liegt Blender bei
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (1, 1, 1, 1)
    nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(WORTE):
        c = bpy.data.curves.new('t', 'FONT')
        c.body, c.font, c.size, c.space_character = w, noto, 1, 1.14
        c.materials.append(m)
        o = bpy.data.objects.new('t', c)
        sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [q[0] for q in o.bound_box], [q[1] for q in o.bound_box]
        f = min(6.4 / (max(xs) - min(xs)), .62 / (max(ys) - min(ys)))
        o.scale = (f, f, f)
        o.location = (-(min(xs) + max(xs)) / 2 * f, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * f, 0)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)):   # fetter durch versetzte Abzüge
            q = o.copy()
            q.location = (o.location.x + dx * .02 * f, o.location.y + dy * .02 * f, 0)
            sc.collection.objects.link(q)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k'))
    cam.data.type, cam.data.ortho_scale, cam.location = 'ORTHO', max(8, n), (0, 0, 5)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.engine, sc.cycles.samples = 'CYCLES', 16
    sc.render.resolution_x, sc.render.resolution_y = 1024, 128 * n
    sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath, sc.render.image_settings.file_format = SCHRIFT, 'PNG'
    bpy.ops.render.render(write_still=True)


def schildstoff(K, wort, ym, b0, grund, schrift):
    """Gemaltes Schildband mit einem Wort: das Schriftfeld ist b0 breit, b0 / 8 hoch und liegt mittig auf der Höhe ym; daneben geht der Grund weiter"""
    k = K._neu('skilt_' + wort.lower(), None, .95)
    c = grund
    if not ROH:
        K.quellen['NotoSans'] = {'id': 'NotoSans', 'quelle': 'https://github.com/notofonts/hebrew', 'lizenz': 'SIL OFL 1.1 (liegt Blender bei; nur das gerenderte Schriftbild der Ladenschilder ist im Teile-Bild)'}
        x = k.math('SUBTRACT', k.mal(k.math('FRACT', k.math('DIVIDE', k.plus(k.x, 4.5), 9.)), 9.), 4.5)      # die Teile stehen beim Backen im Abstand von 9 m in einem Netz
        t = k.n('ShaderNodeTexImage', extension='CLIP')
        t.image = bpy.data.images.load(SCHRIFT, check_existing=True)
        v = k.plus(k.math('DIVIDE', k.math('SUBTRACT', k.y, ym), b0 / 8), .5)
        drin = k.mal(k.spanne(v, 0, .01), k.spanne(v, 1., .99))
        k.setze(t.inputs[0], k.vek(k.plus(k.math('DIVIDE', x, b0), .5), k.math('DIVIDE', k.plus(v, WORTE.index(wort)), len(WORTE)), 0.))
        c = k.mix(k.mal(k.grau(t.outputs[0]), drin), grund, schrift)
    c, ra, nrm = K._altern(k, k.mix(0., c, c), .45, .3, .06, .15, 0, (.10, .085, .07), .003, 0, None)
    k.fertig(c, ra, nrm)
    return 'skilt_' + wort.lower()


def auslage(K, art, y0, y1, dichte=.8):
    """Schaufenster von y0 bis y1: das Glas spiegelt nur halb, dahinter im warmen Licht Böden mit Ware (wie in amsterdam.py). art: buecher, dosen, brot, kaese, blumen, gast (Gastraum mit Lampen und Flaschenregal)"""
    name = 'ware_' + art
    if name in K.mats:
        return name
    k = K._neu(name, None, dichte)
    y = k.math('SUBTRACT', k.y, y0)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    if art == 'gast':
        c = k.mix(k.spanne(y, .0, 1.5), (.050, .032, .020), (.120, .072, .040))
        fx, fy = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .085)), .5), k.math('DIVIDE', k.math('SUBTRACT', y, .62), .34)
        k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, .085)), k.math('FLOOR', fy), 0.))
        f, z = k.math('FRACT', fy), w.outputs['Value']
        regal = k.mal(k.spanne(fy, 0, .01), k.spanne(fy, 1., .99))
        fl = k.mal(k.spanne(k.math('SUBTRACT', k.math('ABSOLUTE', fx), k.spanne(f, .45, .58, .32, .11)), 0, .04, 1, 0), k.spanne(f, k.plus(.70, k.mal(z, .16)), k.plus(.71, k.mal(z, .16)), 1, 0))
        flasche = k.mix(k.spanne(z, .3, .34), (.022, .045, .018), k.mix(k.spanne(z, .7, .74), (.16, .070, .018), (.035, .016, .010)))
        c = k.mix(regal, c, k.mix(k.mal(fl, k.spanne(z, .06, .08)), k.mix(f, (.40, .25, .12), (.22, .13, .06)), flasche))
        c = k.mix(k.mal(k.spanne(y, .34, .35), k.spanne(y, .46, .45)), c, (.24, .15, .09))       # Theke
        lx, ly = k.mal(k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, .11), .72)), .5), .72), k.math('SUBTRACT', k.y, y1 - .28)
        d = k.math('SQRT', k.plus(k.mal(lx, lx), k.mal(ly, ly)))
        c = k.mix(k.spanne(d, .05, .30, .42, 0, weich=True), c, (.62, .36, .14))
        c = k.mix(k.spanne(d, .065, .080, 1, 0), c, (1., .84, .58))
        k.fertig(c, .08, None, glas=.45)
        return name
    hoch, breit = {'buecher': (.36, .052), 'dosen': (.36, .13), 'brot': (.40, .20), 'kaese': (.36, .31), 'blumen': (.60, .30)}[art]
    fy, fx = k.math('DIVIDE', y, hoch), k.math('DIVIDE', k.plus(k.x, 5.), breit)
    f, u = k.math('FRACT', fy), k.math('SUBTRACT', k.math('FRACT', fx), .5)
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', fx), k.math('FLOOR', fy), 0.))
    z, bunt, au = w.outputs['Value'], w.outputs['Color'], k.math('ABSOLUTE', u)
    if art == 'buecher':     # Buchrücken: satte dunkle Farben, ungleich hoch
        c = k.mix(.38, k.farbmal(k.farbmal(bunt, bunt), (.52, .42, .34)), (.16, .10, .06))
        c = k.mix(k.mal(k.spanne(f, .52, .54), k.spanne(f, .60, .58)), c, (.62, .52, .30))
        da, grund = k.mal(k.spanne(f, k.plus(.66, k.mal(z, .24)), k.plus(.67, k.mal(z, .24)), 1, 0), k.spanne(au, .44, .48, 1, .35)), (.050, .032, .020)
    elif art == 'dosen':     # Schachteln, Krüge und Tiegel: hell, wenig Farbe
        v, c = k.math('FRACT', k.mal(z, 7.3)), (.62, .55, .40)       # gedeckte Farben: Creme, Ocker, Ziegelrot, Flaschengrün, Dunkelblau, Papier
        for t, farbe in ((.24, (.50, .31, .09)), (.40, (.38, .085, .05)), (.54, (.06, .15, .085)), (.68, (.055, .085, .17)), (.80, (.64, .62, .55))):
            c = k.mix(k.spanne(v, t, t + .01), c, farbe)
        c = k.mix(k.mal(k.mal(k.spanne(f, .16, .17), k.spanne(f, .32, .31)), k.spanne(au, .30, .31, 1, 0)), c, (.60, .54, .40))       # Etikett
        da, grund = k.mal(k.spanne(f, k.plus(.40, k.mal(z, .34)), k.plus(.41, k.mal(z, .34)), 1, 0), k.spanne(au, .36, .40, 1, 0)), (.16, .12, .085)
    elif art == 'brot':      # Laibe, Törtchen: goldbraune Hügel auf hellem Holz
        d = k.plus(k.math('POWER', k.math('DIVIDE', au, k.plus(.36, k.mal(z, .12))), 2.), k.math('POWER', k.math('DIVIDE', k.math('ABSOLUTE', k.math('SUBTRACT', f, .27)), k.plus(.14, k.mal(z, .12))), 2.))
        c = k.mix(k.spanne(d, .1, 1.), k.mix(z, (.66, .38, .14), (.48, .23, .08)), (.20, .085, .025))
        da, grund = k.spanne(d, .96, 1.02, 1, 0), (.32, .21, .115)
    elif art == 'kaese':     # runde Laibe: teils aufrecht mit der Schnittseite nach vorn, teils flach gestapelt, einige in rotem Wachs
        px, py = k.mal(u, breit), k.math('SUBTRACT', k.mal(f, hoch), .022)
        d = k.math('SQRT', k.plus(k.mal(px, px), k.math('POWER', k.math('SUBTRACT', py, .135), 2.)))
        g = k.math('FRACT', k.math('DIVIDE', py, .092))
        ecke = k.mal(k.math('POWER', k.mal(k.math('ABSOLUTE', k.math('SUBTRACT', g, .5)), 2.), 4.), .030)
        stapel = k.mal(k.spanne(k.plus(k.math('ABSOLUTE', px), ecke), .128, .131, 1, 0), k.mal(k.spanne(py, .0, .003), k.spanne(py, .184, .187, 1, 0)))
        steht = k.spanne(z, .55, .56)
        wachs = k.spanne(k.math('FRACT', k.mal(z, 5.7)), .70, .71)
        laib = k.mix(wachs, k.mix(k.math('FRACT', k.mal(z, 9.1)), (.62, .37, .07), (.52, .25, .04)), (.36, .035, .022))
        flach = k.mix(k.plus(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', g, .5)), .22, .47, 0, .5), k.spanne(k.math('ABSOLUTE', px), .06, .13, 0, .4)), laib, (.09, .045, .015))
        rund = k.mix(k.spanne(d, .108, .114), k.mix(k.spanne(d, .0, .11, 0, .3), (.70, .48, .13), (.40, .20, .04)), laib)
        c = k.mix(steht, flach, rund)
        da, grund = k.plus(k.mal(steht, k.spanne(d, .130, .133, 1, 0)), k.mal(k.math('SUBTRACT', 1., steht), stapel)), (.13, .080, .045)
    else:                    # Blumen: bunte Köpfe über dunklem Grün, unten Zinkeimer
        v = k.n('ShaderNodeTexVoronoi', feature='F1')
        v.inputs['Scale'].default_value = 13.
        k.setze(v.inputs['Vector'], k.vek(k.x, k.y, 0.))
        kopf = k.mal(k.spanne(v.outputs['Distance'], .30, .42, 1, 0), k.spanne(f, .42, .52))
        c = k.mix(k.spanne(k.rauschen(16, 2, versatz=1.1), .4, .6), (.012, .035, .010), (.06, .13, .035))
        farbe = k.mix(k.spanne(k.grau(v.outputs['Color']), .42, .48), k.mix(z, (.58, .05, .08), (.70, .30, .37)), k.mix(z, (.72, .68, .60), (.72, .45, .05)))
        c = k.mix(kopf, c, farbe)
        c = k.mix(k.mal(k.spanne(f, .34, .30), k.spanne(au, .40, .36)), c, (.26, .28, .29))
        da, grund = k.spanne(f, .97, .99, 1, 0), (.05, .045, .035)
    c = k.mix(da, grund, c)
    c = k.mix(k.spanne(f, .055, .065, 1, 0), c, (.26, .19, .115))                                # Boden
    h = k.mal(k.spanne(k.y, y1 + .6, y0, .42, .92), k.spanne(f, .66, 1., 1., .42))                # Licht von vorn, Schatten unter dem nächsten Boden
    k.fertig(k.farbmal(c, k.vek(h, h, h)), .08, None, glas=.4)
    return name


def verbund(b, *stuecke):
    """Setzt Teil b aus eigenen Flächen und Hilfsteilen zusammen (Name mit _ am Anfang, Rolle anbau): (Hilfsteil, (dx, dy, dz)). Alle Läden teilen sich so eine Front im Teile-Bild,
    nur Auslage und Schild sind verschieden. Das Zusammenfügen selbst macht backen()"""
    b.aus = [(q, np.array(v, float)) for q, v in stuecke]
    eigen = type(b).grenzen

    def grenzen():
        lo, hi = (np.array(v, float) for v in eigen(b))
        for q, v in b.aus:
            l, h = (np.array(x, float) for x in eigen(q))
            lo, hi = np.minimum(lo, l + v), np.maximum(hi, h + v)
        return lo, hi
    b.grenzen = grenzen


def arm(b, x):
    rohr(b, (x, 0, 0), (x, 0, .86), .028, 'jern')
    rohr(b, (x, -.38, .0), (x, -.02, .40), .02, 'jern')


def kaffeskilt(b, x, mat, hell):
    """Ladenschild am Eisenarm quer zur Wand: auf beiden Seiten eine helle Tasse"""
    arm(b, x)
    b.quader(x - .018, -.50, .22, x + .018, -.07, .82, mat)
    for z in (.30, .74):
        rohr(b, (x, -.07, z), (x, 0, z), .012, 'jern')
    for s_ in (-1, 1):
        Q = lambda *yz: [(x + s_ * .0205, y, z) for y, z in yz]
        flate(b, Q((-.21, .37), (-.21, .61), (-.34, .575), (-.375, .53), (-.375, .45), (-.34, .405)), hell, (s_, 0, 0))
        flate(b, Q((-.395, .35), (-.395, .63), (-.42, .60), (-.42, .38)), hell, (s_, 0, 0))
        for p, q in (((-.225, .61), (-.225, .69)), ((-.225, .69), (-.30, .69)), ((-.30, .69), (-.325, .60))):   # Henkel
            (y0, z0), (y1, z1) = p, q
            l = math.hypot(y1 - y0, z1 - z0)
            ny, nz = (z1 - z0) / l * .011, -(y1 - y0) / l * .011
            flate(b, Q((y0 - ny, z0 - nz), (y1 - ny, z1 - nz), (y1 + ny, z1 + nz), (y0 + ny, z0 + nz)), hell, (s_, 0, 0))
        for z in (.44, .52):                                                                                                                      # Dampf
            flate(b, Q((-.185, z), (-.185, z + .016), (-.12, z + .034), (-.12, z + .018)), hell, (s_, 0, 0))


def kringla(b, x, mat):
    """Goldene Brezel (kringle), das Zeichen der nordischen Bäcker, am Eisenarm"""
    arm(b, x)
    halb_ = [(-.42, -.62), (-.10, -.10), (.55, .62), (.92, .52), (1., .02), (.70, -.52), (0., -.82)]
    q = halb_ + [(-u, v) for u, v in halb_[-2::-1]]
    pkt = [(x + (.012 if i < len(q) / 2 else -.012) * (1 if abs(v) < .7 else 0), -.32 + v * .21, .52 + u * .24) for i, (u, v) in enumerate(q)]
    for p0, p1 in zip(pkt, pkt[1:]):                                       # die Stücke überlappen an den Knicken, sonst klaffen dort Keile
        d = (np.array(p1) - np.array(p0)) / np.linalg.norm(np.array(p1) - np.array(p0)) * .013
        rohr(b, np.array(p0) - d, np.array(p1) + d, .05, mat)
    for z in (.36, .68):
        rohr(b, (x, -.19, z), (x, 0, z), .012, 'jern')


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


def backen(K, tief={}):
    """tief: Teil -> Meter; was weiter vor die Wand steht (Vordach, Windfang, Balkon), fehlt in der flachen Fernstufe, sonst klebt es dort plattgedrückt an der Wand.
    Backt alle Teile als EIN Netz statt Teil für Teil: Blender richtet sonst für jedes Teil in jedem Durchgang die ganze Szene neu ein (Minuten statt Stunden, dasselbe Bild).
    Muster, die mit der Lage im Teil rechnen (Bretterfugen), brauchen dafür eine Teilung, die in die 9 m Abstand der Teile passt"""
    alt, eins, netz, netze = K._backe, {}, K._netz, {}

    def loese():
        for o in eins.get('teile', ()):
            o.hide_render = False
        if eins:
            bpy.data.objects.remove(eins['netz'])
        eins.clear()

    def backe(art, bild, proben, obs, aktiv=None, **kw):
        if len(obs) < 2:
            return alt(art, bild, proben, obs, aktiv=aktiv, **kw)
        if eins.get('fuer') != bool(aktiv):                      # erst der Atlas (alle Teile), dann die flache Fernstufe (nur Wandteile)
            loese()
            for o in bpy.context.selected_objects:
                o.select_set(False)
            kopien, teil = [], {t.ob.name: t for t in K.teile}

            def kopie(o, ort=None, grenze=None):
                c = o.copy()
                c.data = o.data.copy()
                if ort is not None:
                    c.location = ort
                if grenze:
                    bm = bmesh.new()
                    bm.from_mesh(c.data)
                    bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(-v.co.y > grenze for v in f.verts)], context='FACES_ONLY')
                    bm.to_mesh(c.data)
                    bm.free()
                K.sc.collection.objects.link(c)
                c.select_set(True)
                kopien.append(c)
            for o in obs:
                t = teil[o.name]
                kopie(o, None, tief.get(t.name) if aktiv else None)
                for q, v in getattr(t, 'aus', ()) if aktiv else ():      # im flachen Bild gehört die gemeinsame Ladenfront zu jedem Laden dazu
                    if not getattr(q, 'nurnah', False):
                        kopie(q.ob, (o.location.x + v[0], -v[2], v[1]))
            bpy.context.view_layer.objects.active = kopien[0]
            bpy.ops.object.join()
            eins.update(fuer=bool(aktiv), netz=kopien[0], teile=list(obs))
            for o in obs:
                o.hide_render = True
        return alt(art, bild, proben, [eins['netz']], aktiv=aktiv, **kw)
    def zusammen(b):
        d = netz(b)
        for q, v in getattr(b, 'aus', ()):
            e, n0 = netz(q), len(d['pos'])
            d = {'name': b.name, 'pos': np.concatenate([d['pos'], (e['pos'] + v).astype(np.float32)]), 'idx': np.concatenate([d['idx'], e['idx'] + n0]).astype(np.uint32), **{k: np.concatenate([d[k], e[k]]) for k in ('nor', 'uv', 'col')}}
        netze[b.name] = d
        return d
    K._backe, K._netz = backe, zusammen
    K.fertig(None)
    K._backe, K._netz = alt, netz
    loese()
    schreibe_glb(os.path.join(AUS, K.name + '.glb'), [d for n, d in netze.items() if not n.startswith('_')])      # die Hilfsteile selbst werden nicht ausgeliefert


def spielart(K, name, liste, regeln, kacheln, glb=None):
    """Schreibt eine Spielart als <name>.json: dieselben Bilder und Teile, eigene Auswahl, Gewichte und Regeln. liste: [(Teilname, {abweichende Angaben; None löscht})].
    Ein Teil darf mehrfach vorkommen (als og und als eg). 'oben' kappt den Kasten in der Höhe (Vordach und Schild zählen nicht zur Höhe, nach der das Teil eingepasst wird),
    das flache Bild wird mitgekappt. glb: Name des Bausatzes, dessen Modelldatei geladen wird"""
    js = dict(K._js)
    nach = {t['name']: t for t in js['teile']}
    teile = []
    for tn, anders in liste:
        t = dict(nach[tn])
        if 'wie' in anders:                                           # Laden in anderer Sprache: flaches Bild des gleichen Ladens (die Schrift ist dort nicht zu lesen)
            t['flach'] = nach[anders['wie']]['flach']
        for k2, v in anders.items():
            if k2 == 'wie':
                continue
            if k2 == 'oben':
                ka = t['kasten']
                if 'flach' in t:
                    f = t['flach']
                    t['flach'] = [f[0], f[1], f[2], round(f[1] + (f[3] - f[1]) * (v - ka[1]) / (ka[4] - ka[1]), 5)]
                t['kasten'] = ka[:4] + [v] + ka[5:]
            elif k2 == 'halb':                                        # Kasten nur so weit wie Futter oder Rahmen (halbe Breite): der Sockel läuft bis 2 cm an den Kasten, neben Tür und Kellerfenster schaut sonst Wand hervor
                ka = t['kasten']
                a0, a1 = max(ka[0], -v), min(ka[3], v)
                if 'flach' in t:
                    f, m = t['flach'], (t['flach'][2] - t['flach'][0]) / (ka[3] - ka[0])
                    t['flach'] = [round(f[0] + (a0 - ka[0]) * m, 5), f[1], round(f[2] - (ka[3] - a1) * m, 5), f[3]]
                t['kasten'] = [round(a0, 4), ka[1], ka[2], round(a1, 4)] + ka[4:]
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
# Teile-Bild 1: Holzhäuser (norden, norden_blech, norden_island, norden_brygge, norden_kueste, norden_torv)
# ====================================================================================================================
def holz():
    schriftbogen()
    K = Bausatz('norden', LIB, AUS)
    NEIG = 38                                  # Dachneigung der Holzhäuser: der Schneefang ist dafür gebaut
    PAN, WEL, FAL = panel(), wellblech(), stehfalz()
    anstrich(K, 'hvit', 'PaintedWood009C', 1.1, hell=.80, farbe=(1., .985, .95), kontrast=.22, schmutz=.28)                                  # weiß gestrichene Futter, Eckbretter, Rahmen
    anstrich(K, 'spile', 'PaintedWood009C', 1.1, hell=.78, farbe=(1., .985, .95), kontrast=.22, bretter=9 / 95, schmutz=.3, dichte=.65)        # weiße Bretterwand am Windfang
    K.lack('lakk', 'PaintedWood009C', 1.1, abrieb=.35)                                                          # Türen und Schilder in der Akzentfarbe
    K.lack('lakkbrett', 'PaintedWood009C', 1.1, bretter=9 / 64, abrieb=.5, dichte=.7)                              # Brettertore und Luken
    anstrich(K, 'vegg', 'PaintedWood009C', 1.1, tint='wand', hell=.80, kontrast=.35, bretter=9 / 52, schmutz=.3, dichte=.6)                      # Bretter in der Hausfarbe
    anstrich(K, 'stokk', 'rough_wood', .5, tint='wand', hell=.80, kontrast=.8, schmutz=.6, streifen=.2, relief=1., tiefe=.01, kante=.012, dichte=.6)      # Balkenköpfe des Blockhauses
    K.foto('gress', 'Grass004', 1.2, schmutz=.3, var=.15, streifen=0, relief=1., kante=0, dichte=.5, rau_fest=.88, farbe=(.42, .42, .22))                   # Grassoden an der Traufe
    anstrich(K, 'betong', 'Concrete036', 2.0, hell=.33, farbe=(1., .985, .95), kontrast=.28, schmutz=.35, streifen=.25, abrieb=0, moos=.06, relief=.6, kante=.006, dichte=.5)
    K.foto('pipe', 'white_stucco_02', 1.8, hell=.62, farbe=(1., .99, .96), schmutz=.6, var=.08, streifen=.5, relief=.8, kante=.004, dichte=.6)
    K.foto('tegl', 'Bricks085', 2.4, hoehe=1.2, schmutz=.6, var=.1, streifen=.3, relief=1.1, kante=.004, dichte=.7)
    K.foto('bjelke', 'rough_wood', .5, hell=.16, farbe=(.80, .56, .38), schmutz=.6, var=.12, streifen=.2, relief=1., kante=.006)   # geteerter Kranbalken
    K.foto('bord', 'wood_planks_grey', 1.6, schmutz=.6, var=.12, streifen=.2, relief=.8, kante=.005, dichte=.6)                      # verwitterte Bohlen: Steg, Pfähle
    K.farbton('hull', (.012, .013, .014), rau=.9, schmutz=0, var=.2, dichte=.12)                                 # Dunkel unter dem Haus zwischen den Pfählen
    K.farbton('orange', (.80, .17, .03), rau=.45, schmutz=.4, var=.12, dichte=1.)                               # Bojen und Fender
    K.farbton('tau', (.30, .24, .15), rau=.95, schmutz=.5, var=.15, dichte=1.)
    K.glas('glas', vorhang=.6)
    K.eisen('jern')
    K.farbton('blikk', (.045, .047, .05), rau=.5, schmutz=.35, var=.1, dichte=.35)        # schwarzes Blech: Vordach, Kaminhut
    K.farbton('sink', (.50, .52, .54), rau=.42, schmutz=.35, var=.08)         # verzinkt: Rettungsleiter, Konsolen
    K.farbton('plast', (.74, .74, .72), rau=.55, schmutz=.45, var=.06)        # Wärmepumpe
    K.farbton('gitter', (.03, .03, .035), rau=.6, schmutz=.2, var=.2)
    K.farbton('sot', (.022, .020, .019), rau=.95, schmutz=.2, var=.25, dichte=.35)       # Ruß
    K.farbton('gull', (.50, .31, .07), rau=.38, schmutz=.5, var=.15, dichte=.8)           # vergoldete Brezel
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

    # Bohlentür der Hütten, Speicher und Fischerhäuser: senkrechte Bretter in der Akzentfarbe, lange Bänder, ein kleines Fenster
    WH_, HH_ = .98, 1.98
    LH_ = bogen('gerade', -WH_ / 2, WH_ / 2, 0, HH_)
    b = K.teil('eg_tuer_bord', 'eg', art='tuer', loch=LH_, sitz=.02, gewicht=1.5, boden=1)
    b.zug([(.11, 0), (.11, .024), (0, .024), (0, -.06)], LH_, 'hvit')
    b.profil([(0, HH_ + .106), (.06, HH_ + .106), (.085, HH_ + .13), (.085, HH_ + .145), (0, HH_ + .165)], -WH_ / 2 - .15, WH_ / 2 + .15, 'hvit', enden=True)
    b.scheibe(LH_, -.06, 'lakkbrett')
    for y in (.28, 1.62):
        sprosse(b, -WH_ / 2 + .02, y, WH_ / 2 - .30, y + .05, -.055, 'jern')
    b.quader(-.19, 1.16, -.06, .19, 1.56, -.045, 'hvit', ohne='h')
    sprosse(b, -.14, 1.21, .14, 1.51, -.043, 'glas')
    sprosse(b, -.012, 1.21, .012, 1.51, -.041, 'hvit')
    b.quader(WH_ / 2 - .13, .95, -.06, WH_ / 2 - .09, 1.12, -.01, 'jern', ohne='h')
    lykt(b, .80, 1.66)

    # Zweiflüglige Haustür unter einem flachen Giebel, wie an Stadthäusern und Kapitänshäusern
    WC, HC = 1.18, 2.0
    LC = bogen('gerade', -WC / 2, WC / 2, 0, HC)
    b = K.teil('eg_tuer_c', 'eg', art='tuer', loch=LC, sitz=.02, gewicht=1.2, boden=1)
    futter(b, LC, 'gavl', tief=.06, bank=False)
    for s in (-1, 1):
        xa, xb = sorted((s * .012, s * WC / 2))
        tuerblatt(b, xa, xb, 0, HC, -.06, 'lakk', 'rute', griff=-s)
    b.quader(-.03, 0, -.06, .03, HC, -.03, 'lakk', ohne='hou')                    # Schlagleiste
    lykt(b, .84, 1.64)

    # Geteilte Bohlentür (halvdør) der Blockhäuser und Bootshäuser: Rahmen aus geteertem Holz, oberer und unterer Flügel, lange Bänder
    WV, HV = .96, 1.86
    LV = bogen('gerade', -WV / 2, WV / 2, 0, HV)
    b = K.teil('eg_tuer_halv', 'eg', art='tuer', loch=LV, sitz=.02, gewicht=1, boden=1)
    b.zug([(.12, 0), (.12, .045), (0, .045), (0, -.07)], LV, 'bjelke')
    b.scheibe(LV, -.07, 'lakkbrett')
    b.quader(-WV / 2, .95, -.07, WV / 2, 1.03, -.035, 'lakkbrett', ohne='hlr')
    for y in (.20, .72, 1.18, 1.62):
        sprosse(b, -WV / 2 + .01, y, WV / 2 - .34, y + .045, -.064, 'jern')
    b.quader(WV / 2 - .14, 1.12, -.07, WV / 2 - .10, 1.27, -.02, 'jern', ohne='h')

    # Freitreppe vor der Tür im Hochparterre: Podest und zwei Stufen aus Beton, wird in der Höhe gedehnt
    b = K.teil('treppe', 'treppe', gewicht=1, boden=1)
    b.quader(-.86, 0, 0, .86, .72, 1.04, 'betong', ohne='hu')
    for i in range(3):
        b.quader(-.78, 0, 1.04 + i * .28, .78, .54 - i * .18, 1.32 + i * .28, 'betong', ohne='hu')

    # Holzsteg vor der Tür der Fischerhütten: Bohlen auf Pfosten, Stufen zur Seite, einfaches Geländer. Wird wie die Freitreppe auf die Höhe des Bodens gedehnt
    b = K.teil('treppe_bru', 'treppe', gewicht=1, boden=1)
    b.quader(-.72, .92, .02, .72, 1.0, 1.15, 'bord', ohne='h')
    for x, z in ((-.66, 1.08), (.66, 1.08), (-.66, .10), (.66, .10)):
        b.quader(x - .05, 0, z - .05, x + .05, .92, z + .05, 'bord', ohne='uo')
    for i in range(3):
        b.quader(.72 + i * .235, .71 - i * .25, .16, .97 + i * .235, .75 - i * .25, 1.06, 'bord')
    for z in (.18, 1.04):
        rohr(b, (.70, .90, z), (1.50, .02, z), .05, 'bord', .16)
    for x in (-.66, .66):
        b.quader(x - .04, 1.0, 1.04, x + .04, 1.90, 1.12, 'bord', ohne='u')
    b.quader(-.72, 1.88, 1.03, .72, 1.94, 1.13, 'bord')
    b.quader(-.66, 1.42, 1.05, .66, 1.50, 1.09, 'bord', ohne='lr')
    for x in (-.98, .62):                                         # die Schwelle des Pfahlrosts läuft neben der Tür durch bis an den Rahmen
        b.quader(x, .86, .01, x + .36, 1.06, .15, 'bord', ohne='h')
    b.viereck((-.70, 0, .012), (.96, 0, .012), (.96, 1.0, .012), (-.70, 1.0, .012), 'hull')   # an der Tür ist der Pfahlrost unterbrochen: auch dort Dunkel unter dem Haus

    # Kellerfenster im Sockel: ein Stück Betonsockel vom Boden bis zum Wasserbrett, darin ein liegendes Fenster
    WK, HK, SK = .72, .28, .14
    LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
    b = K.teil('keller', 'keller', loch=LK, sitz=SK, gewicht=1)
    rahmenflaeche(b, -WK / 2 - .2, -SK, WK / 2 + .2, .44 - SK, -WK / 2, 0, WK / 2, HK, .03, 'betong')
    b.profil([(.03, .44 - SK), (.085, .435 - SK), (.085, .45 - SK), (0, .50 - SK)], -WK / 2 - .2, WK / 2 + .2, 'hvit')
    b.zug([(0, .03), (0, -.10)], LK, 'betong')
    b.fenster(LK, .10, 'hvit', 'glas', nx=2, ny=1, rb=.035, rt=.03)

    # Laden im Holzhaus der Kleinstadt: Schaufenster mit Oberlicht, Tür mit eigener Treppe (sie reicht unter den Boden und passt so zu jeder Sockelhöhe), Schildbrett.
    # Eine Front für alle, dazu je Ladenart die Auslage und je Sprache das Schild
    WL, HL = 2.2, 2.14
    LL = bogen('gerade', -WL / 2, WL / 2, 0, HL)
    b = front = K.teil('_laden', 'anbau', loch=LL)      # ohne boden: die Stufen reichen unter die Schwelle und lägen beim Backen sonst unter der Erde (schwarz)
    b.zug([(.10, 0), (.10, .024), (0, .024), (0, -.09)], LL, 'hvit')
    XD = WL / 2 - .88                                                                # links davon das Schaufenster, rechts die Tür
    b.quader(-WL / 2, 0, -.09, XD, .52, -.05, 'vegg', ohne='hlru')
    b.quader(-WL / 2, .52, -.09, XD, .58, -.02, 'hvit', ohne='hlr')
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
    b.quader(-WL / 2, HL + .13, .0, WL / 2, HL + .17, .05, 'hvit', ohne='h')         # Rahmen des Schildbretts
    b.quader(-WL / 2, HL + .47, .0, WL / 2, HL + .51, .05, 'hvit', ohne='h')
    for x in (-WL / 2, WL / 2 - .04):
        b.quader(x, HL + .17, .0, x + .04, HL + .47, .05, 'hvit', ohne='hou')
    for art, (ware, worte, grund, schrift) in LADENART.items():
        if art == 'apotek':
            continue
        w = K.teil('_ware_' + art, 'anbau')
        w.viereck((-WL / 2, .58, .02), (XD, .58, .02), (XD, HL, .02), (-WL / 2, HL, .02), auslage(K, ware, .58, HL))
        for spr, nr in SPRACHE.items():
            b = K.teil('eg_laden_%s_%s' % (spr, art), 'eg' if spr == 'sk' else 'anbau', art='laden', loch=LL, sitz=.02, gewicht=1, boden=1, breit=1, vorn=1)
            m = schildstoff(K, worte[nr], HL + .32, 2.0, grund, schrift)
            b.viereck((-WL / 2 + .04, HL + .17, .03), (WL / 2 - .04, HL + .17, .03), (WL / 2 - .04, HL + .47, .03), (-WL / 2 + .04, HL + .47, .03), m)
            verbund(b, (front, (0, 0, 0)), (w, (0, 0, -.10)))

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
    b = K.teil('sims_tre', 'sims', breite=1.8, waende=['laft'])   # am geteerten Blockhaus ein dunkler Balken statt des weißen Bretts
    b.profil([(0, -.17), (.05, -.17), (.05, 0), (0, 0)], 0, 1.8, 'bjelke')
    b = K.teil('ecke_laft', 'ecke', waende=['laft'])              # Balkenköpfe der Querwand, die an der Ecke vor die Wand stehen
    for i in range(11):
        yb, r = (i + .5) * 2.6 / 11, .112
        q = [(r * .92 * math.cos(t), yb + r * math.sin(t)) for t in np.linspace(math.pi / 8, 2 * math.pi + math.pi / 8, 9)[:-1]]
        z1 = .17 + (.03 if i % 3 == 1 else 0.)
        b.flaeche([(x, y, z1) for x, y in q], 'stokk')
        b.zug([(0, 0), (0, z1)], q, 'stokk')
    b = K.teil('band', 'band', breite=1.8)             # Gurtbrett mit Wasserschräge zwischen den Geschossen
    b.profil([(0, -.07), (.022, -.07), (.022, .045), (.045, .06), (.045, .072), (0, .09)], 0, 1.8, 'hvit')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # Betonsockel, darüber das weiße Wasserbrett
    b.profil([(.03, 0), (.03, .44)], 0, 2.0, 'betong')
    b.profil([(.03, .44), (.085, .435), (.085, .45), (0, .50)], 0, 2.0, 'hvit')
    b = K.teil('sockel_laft', 'sockel', breite=2.0, boden=1, waende=['laft'])   # am Blockhaus liegt auf dem Beton der geteerte Schwellbalken statt des weißen Bretts
    b.profil([(.215, 0), (.215, .34), (.19, .37), (.03, .40)], 0, 2.0, 'betong', enden=True)   # Mauerabsatz: die untersten Balkenköpfe der Ecke liegen darauf, statt vor dem Sockel zu hängen
    b.profil([(.03, .40), (.075, .40), (.075, .50), (0, .53)], 0, 2.0, 'bjelke')
    b = K.teil('ecke', 'ecke')                         # Eckbrett
    b.quader(-.065, 0, 0, .065, 2.6, .024, 'hvit', ohne='hou')

    # Pfahlrost der Fischerhütten (Rorbuer): Rundholzpfähle mit Streben vor dem Dunkel unter dem Haus, oben die Schwelle
    b = K.teil('sockel_pael', 'sockel', breite=2.4, boden=1)
    b.viereck((0, 0, .03), (2.4, 0, .03), (2.4, 1.0, .03), (0, 1.0, .03), 'hull')
    b.quader(0, .86, .03, 2.4, 1.06, .185, 'bord', ohne='hlr')
    for xa, xb in ((0, .10), (1.11, 1.29), (2.30, 2.4)):          # Kantholzpfähle, an den Stoßfugen je ein halber: so steht auch am Ende einer Wand und an der Hausecke einer, bündig mit der Schwelle
        b.quader(xa, 0, .03, xb, .86, .18, 'bord', ohne='hou')
    rohr(b, (.12, .14, .10), (1.09, .82, .08), .045, 'bord', .12)
    rohr(b, (2.28, .14, .10), (1.31, .82, .08), .045, 'bord', .12)

    # Bojen, Fender und Taurollen an der Wand
    b = K.teil('anbau_boeye', 'anbau', platz='grenze', hoehe=1.85, anteil=.2, geschosse='eg')
    b.quader(-.24, 0, 0, .24, .07, .03, 'bord', ohne='h')
    for x, y, r, m in ((-.14, -.30, .10, 'orange'), (.01, -.50, .095, 'orange'), (.03, -.22, .065, 'hvit')):
        b.dreh([(.0, -r), (r * .72, -r * .7), (r, 0), (r * .72, r * .7), (.0, r)], x, r + .02, 7, m, y0=y)
        rohr(b, (x, y + r, r + .02), (x, .03, .03), .014, 'tau')
    for r, zz in ((.09, .05), (.06, .085)):                        # Taurolle: zwei Achteckringe übereinander
        q = [(.155 + r * math.cos(t), -.16 + r * 1.5 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
        b.zug([(.025, zz - .03), (.025, zz), (-.025, zz), (-.025, zz - .03)], q, 'tau')

    # Giebel zur Straße: Windbretter vor dem Dachrand, Untersicht, Firstspitze, darin eine Bodenluke unter dem Kranbalken (Kaihaus) oder ein kleines Fenster (Fischerhütte).
    # Für genau diese Dachneigung gebaut (dach.neigung der Spielart), wächst in Breite und Höhe gleich
    OG, HB = .32, .22

    def gavl(name, B0, neig, ue, kran):
        b, tn = K.teil(name, 'krone', breite=B0, gleich=1), TAN(neig)
        yo = lambda x: .06 + min(x, B0 - x) * tn
        for xa in (-ue, B0 + ue):
            s, xm = (1 if xa < 0 else -1), B0 / 2
            ya, ym = yo(xa), yo(xm)
            flate(b, [(xa, ya - HB, OG + .03), (xm, ym - HB, OG + .03), (xm, ym + .03, OG + .03), (xa, ya + .03, OG + .03)], 'hvit', (0, 0, 1))
            flate(b, [(xa, ya - HB, 0), (xm, ym - HB, 0), (xm, ym - HB, OG + .03), (xa, ya - HB, OG + .03)], 'hvit', (s * .7, -.7, 0))
            flate(b, [(xa, ya + .03, 0), (xm, ym + .03, 0), (xm, ym + .03, OG + .03), (xa, ya + .03, OG + .03)], 'hvit', (-s * .7, .7, 0))
            flate(b, [(xa, ya - HB, 0), (xa, ya - HB, OG + .03), (xa, ya + .03, OG + .03), (xa, ya + .03, 0)], 'hvit', (-s, 0, 0))
        ym = yo(B0 / 2)
        if kran:
            b.quader(B0 / 2 - .045, ym - .3, OG + .03, B0 / 2 + .045, ym + .55, OG + .10, 'hvit', ohne='hu')
            b.quader(B0 / 2 - .075, ym - 1.05, 0, B0 / 2 + .075, ym - .88, 1.05, 'bjelke', ohne='h')
            rohr(b, (B0 / 2, ym - 1.05, .92), (B0 / 2, ym - 1.40, .92), .03, 'jern')
            w, y0, y1 = .92, .30, 1.72
        else:
            w, y0, y1 = .74, .62, 1.42
        LG = [(B0 / 2 + x, y0 + y) for x, y in bogen('gerade', -w / 2, w / 2, 0, y1 - y0)]
        b.zug([(.09, 0), (.09, .03), (0, .03), (0, .004)], LG, 'hvit')
        if kran:
            b.scheibe(LG, .004, 'lakkbrett')
            b.quader(B0 / 2 - .012, y0, .004, B0 / 2 + .012, y1, .016, 'lakkbrett', ohne='hou')
            for s in (-1, 1):
                for y in (y0 + .2, y1 - .3):
                    xa, xb = sorted((B0 / 2 + s * w * .16, B0 / 2 + s * w / 2))
                    sprosse(b, xa, y, xb, y + .04, .008, 'jern')
        else:
            b.scheibe(LG, .004, 'glas')
            b.quader(B0 / 2 - .024, y0, .004, B0 / 2 + .024, y1, .022, 'hvit', ohne='hou')
            b.quader(B0 / 2 - w / 2, (y0 + y1) / 2 - .014, .004, B0 / 2 + w / 2, (y0 + y1) / 2 + .014, .016, 'hvit', ohne='hlr')
            b.profil([(.0, y0 - .125), (.05, y0 - .125), (.07, y0 - .10), (.07, y0 - .085), (0, y0 - .07)], B0 / 2 - w / 2 - .12, B0 / 2 + w / 2 + .12, 'hvit', enden=True)
    gavl('krone_gavl', 7.0, 45, .2, True)
    gavl('krone_naust', 7.6, 40, .3, False)

    # Zwerchhaus (ark, frontespis) über der Mitte der Straßenseite: Bretterwand in der Hausfarbe, Fenster mit weißem Futter, eigenes Giebeldach aus schwarzem Blech mit Falzen, das nach hinten im Hausdach verschwindet
    BA, HA, YA, TA, OA, UA = 10.0, 1.35, .95, .90, .34, .26
    b = K.teil('krone_ark', 'krone', breite=BA, gleich=1, familien=['kryss', 'spross'])
    cx, wa, ya0, ya1, zv = BA / 2, .92, .30, 1.30, .05
    yf = YA + HA * TA
    x0, x1 = cx - HA, cx + HA
    xk = HA - (ya1 - YA) / TA
    b.viereck((x0, 0, zv), (x1, 0, zv), (x1, ya0, zv), (x0, ya0, zv), 'vegg')
    b.flaeche([(x0, ya0, zv), (cx - wa / 2, ya0, zv), (cx - wa / 2, ya1, zv), (cx - xk, ya1, zv), (x0, YA, zv)], 'vegg')
    b.flaeche([(cx + wa / 2, ya0, zv), (x1, ya0, zv), (x1, YA, zv), (cx + xk, ya1, zv), (cx + wa / 2, ya1, zv)], 'vegg')
    b.flaeche([(cx - xk, ya1, zv), (cx + xk, ya1, zv), (cx, yf, zv)], 'vegg')
    LA = [(cx + x, ya0 + y) for x, y in bogen('gerade', -wa / 2, wa / 2, 0, ya1 - ya0)]
    b.zug([(.09, zv), (.09, zv + .024), (0, zv + .024), (0, zv - .012)], LA, 'hvit')
    b.profil([(zv, ya0 - .12), (zv + .05, ya0 - .12), (zv + .07, ya0 - .095), (zv + .07, ya0 - .08), (zv, ya0 - .065)], cx - wa / 2 - .12, cx + wa / 2 + .12, 'hvit', enden=True)
    b.fenster(LA, .012 - zv, 'hvit', 'glas', nx=2, ny=2, rb=.05, sb=.026, rt=.04)
    for s in (-1, 1):
        flate(b, [(cx + s * HA, 0, zv), (cx + s * HA, YA, zv), (cx + s * HA, YA, -1.7), (cx + s * HA, 0, -.3)], 'vegg', (s, 0, 0))
        b.quader(cx + s * HA - (.0 if s < 0 else .11), 0, zv, cx + s * HA + (.11 if s < 0 else .0), YA + .1, zv + .022, 'hvit', ohne='hou')
        xe, ye = cx + s * (HA + UA), YA - UA * TA + .06
        yr = yf + .06
        flate(b, [(xe, ye, OA), (cx, yr, OA), (cx, yr, -3.7), (xe, ye, -1.5)], 'blikk', (s * .67, .74, 0))
        flate(b, [(xe, ye - .06, OA), (cx, yr - .06, OA), (cx, yr - .06, 0), (xe, ye - .06, 0)], 'hvit', (-s * .67, -.74, 0))
        flate(b, [(xe, ye - .19, OA + .02), (cx, yr - .19, OA + .02), (cx, yr + .03, OA + .02), (xe, ye + .03, OA + .02)], 'hvit', (0, 0, 1))
        flate(b, [(xe, ye - .19, OA + .02), (cx, yr - .19, OA + .02), (cx, yr - .19, OA - .02), (xe, ye - .19, OA - .02)], 'hvit', (-s * .67, -.74, 0))
        flate(b, [(xe, ye - .10, OA + .02), (xe, ye + .01, OA + .02), (xe, ye + .01, -1.5), (xe, ye - .10, -1.0)], 'hvit', (s, 0, 0))
        for z in (-.2, -.75, -1.3):                                   # stehende Falze vom First zur Traufe
            blatt(b, [(xe, ye, z), (cx, yr, z), (cx, yr + .035, z), (xe, ye + .035, z)], 'blikk')

    # ---------- Dach ----------
    b = K.teil('dach_pipe', 'dach', art='kamin', gewicht=2.2, nur='schraeg')
    kamin_putz(b)
    b = K.teil('dach_pipe_b', 'dach', art='kamin', gewicht=1.2, nur='schraeg')
    kamin_ziegel(b)
    b = K.teil('dach_stige', 'dach', art='liegend', gewicht=1.4, neigung=NEIG, nur='schraeg')
    dachleiter(b, NEIG)
    b = K.teil('dach_fang', 'dach', art='gaube', gewicht=1)   # läuft als »Gaube« über die Regel dach.gauben: alle 2,4 m ein Stück knapp über der Traufe
    schneefang(b, NEIG)

    b = K.teil('dach_torv', 'dach', art='gaube', gewicht=1)   # Traufe des Grasdachs: der Rasen ist eine Handbreit dick, davor liegt der Haltebalken
    PT, bt = skraa(27), .8                                     # 1,6 m breit bei 1,1 bis 1,45 m Abstand: keine Lücke, und am Ortgang steht nichts über
    q = [PT(0, l, h) for l, h in ((-.60, .005), (-.25, .11), (.02, .15), (.10, .08), (.10, .0))]
    for (_, ya, za), (_, yb, zb) in zip(q, q[1:]):
        flate(b, [(-bt, yb, zb), (bt, yb, zb), (bt, ya, za), (-bt, ya, za)], 'gress', (0, .7, .7))
    for x in (-bt, bt):
        flate(b, [(x, y, z) for _, y, z in q], 'gress', (x, 0, 0))
    p = PT(0, .17, .04)
    b.quader(-bt, p[1] - .055, p[2] - .055, bt, p[1] + .055, p[2] + .055, 'bjelke')
    for x in (-.4, .4):
        b.quader(x - .03, p[1] - .10, p[2] - .10, x + .03, p[1] - .02, p[2] + .10, 'bjelke', ohne='h')

    # ---------- Anbauten ----------
    b = K.teil('anbau_lykt', 'anbau', hoehe=2.45, anteil=.05, geschosse='eg')
    lykt(b, 0, 0)
    b = K.teil('anbau_ved', 'anbau', hoehe=0, anteil=.07, geschosse='eg')   # Stoß aus Birkenscheiten an der Hauswand unter einem Blech
    b.quader(-.36, .05, .02, .36, 1.04, .40, 'bjork', ohne='hu')
    b.quader(-.38, 0, .02, .38, .05, .42, 'betong', ohne='hu')
    blatt(b, [(-.41, 1.06, .47), (.41, 1.06, .47), (.41, 1.13, 0), (-.41, 1.13, 0)], 'blikk')
    b = K.teil('anbau_pumpe', 'anbau', hoehe=1.0, anteil=.08, geschosse='eg')   # Außengerät der Wärmepumpe auf Konsolen, darüber der Kabelkanal
    b.quader(-.40, 0, .07, .40, .55, .37, 'plast', ohne='h')
    b.flaeche([(-.12 + .2 * math.cos(t), .275 + .2 * math.sin(t), .372) for t in np.linspace(0, 2 * math.pi, 11)[:-1]], 'gitter')
    for x in (-.30, .30):
        b.quader(x - .02, -.035, 0, x + .02, 0, .37, 'sink', ohne='h')
        rohr(b, (x, -.30, .01), (x, -.03, .33), .03, 'sink')
    b.quader(.28, .55, 0, .34, 1.35, .05, 'plast', ohne='hu')
    b = K.teil('anbau_stige', 'anbau', platz='fenster', hoehe=0, anteil=.012, geschosse='og')   # Rettungsleiter neben einem Fenster im Obergeschoss
    for x in (.74, 1.06):
        b.stab((x, -2.55, .13), (x, .95, .13), .03, 'sink')
    for i in range(12):
        y = -2.45 + i * .30
        blatt(b, [(.74, y - .015, .13), (1.06, y - .015, .13), (1.06, y + .015, .13), (.74, y + .015, .13)], 'sink')
    for y in (-2.3, -.6, .8):
        for x in (.74, 1.06):
            b.quader(x - .012, y, 0, x + .012, y + .03, .13, 'sink', ohne='hv')
    b = K.teil('anbau_skilt', 'anbau', platz='mitte', hoehe=2.9, anteil=1, geschosse='eg')      # über der linken Ecke des Cafés
    kaffeskilt(b, -1.12, 'lakk', 'hvit')
    b = K.teil('anbau_kringla', 'anbau', platz='mitte', hoehe=2.9, anteil=1, geschosse='eg')    # beim Bäcker
    kringla(b, -1.12, 'gull')

    # ---------- Kacheln ----------
    eigene_kachel(K, 'panel', 'norden_panel', 2.04)
    eigene_kachel(K, 'well', 'norden_well', 1.52)
    eigene_kachel(K, 'welldach', 'norden_well', 1.52, dach=True)
    eigene_kachel(K, 'falz', 'norden_falz', 2.4, dach=True)
    kachel(K, 'ligg', 'brown_planks_05', 1.25, hell=.82)        # liegende Bretter, farblos
    kachel(K, 'laft', 'beam_wall_01', 1.9, hell=.82)            # Blockwand aus runden Stämmen
    kachel(K, 'tegl', 'roof_09', 2.7, grau=.75, hell=.80 * DUNKEL, orm=True)       # Dachpfannen, farblos: schwarz, anthrazit oder ziegelrot über dach.farben
    kachel(K, 'torv', 'Grass004', 2.6, orm=True)                # Grasdach

    # ---------- Regeln ----------
    # (in der Sonne der Welt wirken Farben kräftiger als im Farbfeld, deshalb sind alle gedämpft)
    ROT = ['#7a372d', '#70332a', '#823f33', '#6b2f27']                              # Falunrot
    OCKER, WEISS = ['#c8a35f', '#bd9650', '#d0b274'], ['#e6e4dd', '#dfddd4', '#eceae3']
    BLAU, GRUEN, TEER = ['#8496a2', '#687f8d', '#a2afb6', '#53656f'], ['#7c8a76', '#98a492'], ['#3a2d26', '#2c2725', '#483729']
    GRAU = ['#9a9c9a', '#b4b1a8', '#7c8284']
    HOLZFARBEN = ROT * 3 + OCKER * 2 + WEISS * 3 + BLAU + GRUEN + TEER + GRAU       # Rot und Weiß tragen das Bild, die anderen mischen sich ein
    AKZ = ['#1f3b2c', '#27364a', '#6e2420', '#2c2f36', '#e8e6e0', '#3d5a6e', '#5a3a22', '#c9a23a']
    # Das Zwerchhaus (krone_ark) hat ein schwarzes Blechdach und kann die Dachfarbe des Hauses nicht annehmen: Es steht nur in Spielarten mit schwarzen und anthrazitfarbenen Dächern
    PFANNEN = ['#3a3b3d', '#303133', '#3d3b39', '#343638', '#2b2c2e']                # schwarz und anthrazit (Norwegen)
    PFANNEN_ROT = ['#9a5a46', '#8d4e3d', '#a3654e', '#94523f', '#7a4a3a', '#3a3b3d']    # ziegelrot (Schweden)
    BLECH = ['#414245', '#38393c', '#4b4f53', '#3f4347']
    BLECH_BUNT = ['#414245', '#38393c', '#7d3e34', '#6f372f', '#587060', '#77797b', '#4b4f53', '#86443a']   # Finnland: schwarz, oxidrot, grün, grau
    wand = lambda name, kach, farben=None, **kw: dict({'name': name, 'kachel': kach, 'abplatzen': 0, 'feucht': .06, 'algen': .18, 'flecken': .07, 'laufspuren': .25}, **({'farben': farben} if farben else {}), **kw)
    dach = lambda kach, farben, neig=NEIG, **kw: dict({'form': 'sattel', 'neigung': neig, 'ueberstand': .45, 'ortgang': .38, 'dicke': .14, 'rand': '#dedbd2', 'unten': '#b9b6ac', 'flechten': .15, 'kachel': kach, 'farbe': '#ffffff', 'farben': farben if kach == 'torv' else heller(farben), 'kamine': 1.1}, **kw)
    HAUS = {
        'feld': [2.4, 3.2], 'geschoss': 2.6, 'erdgeschoss': 2.8, 'rand': .5,
        'wand': wand('panel', 'panel'), 'waende': [wand('ligg', 'ligg', gewicht=.35)],
        'farben': {'wand': HOLZFARBEN, 'akzent': AKZ},
        'dach': dach('tegl', PFANNEN, formen=[['sattel', 6], ['walm', 1]], gauben={'anteil': .7, 'abstand': 2.4, 'hoch': .09}),
        'haus': {'breite': [8, 13], 'traufsprung': .6}, 'hochparterre': [.6, .8],
        'balkon': 0, 'edel': 0, 'band': .3, 'baender': 'eg', 'dg': 0, 'krone': .4, 'symmetrie': .55, 'tueren': {'abstand': 16, 'mitte': .5, 'wand': 3.0}, 'hof': {'fenster': .6},
    }
    SCHWEDEN = dict(HAUS, farben={'wand': ROT * 5 + OCKER * 2 + WEISS * 2 + ['#d9c9a4', '#cfc3a3', '#9a9c9a', '#8496a2'], 'akzent': AKZ}, krone=0, hochparterre=[.52, .6],
                    dach=dach('tegl', PFANNEN_ROT, formen=[['sattel', 7], ['walm', 1]], gauben={'anteil': .5, 'abstand': 2.4, 'hoch': .09}))
    BLECHHAUS = dict(HAUS, dach=dach('falz', BLECH, blech=1, formen=[['sattel', 5], ['walm', 1]], gauben={'anteil': .8, 'abstand': 2.4, 'hoch': .09}))
    FINNLAND = dict(BLECHHAUS, krone=0, farben={'wand': ROT * 3 + OCKER * 3 + WEISS * 3 + BLAU + GRUEN + GRAU + ['#d6c48e', '#cbb277'], 'akzent': AKZ}, dach=dach('falz', BLECH_BUNT, blech=1, formen=[['sattel', 5], ['walm', 1]], gauben={'anteil': .8, 'abstand': 2.4, 'hoch': .09}))
    ISLAND = dict(HAUS, wand=wand('well', 'well', flecken=.12, feucht=.1), waende=[],
                  farben={'wand': ['#a03f38', '#42648a', '#e2dfd5', '#cdae55', '#4f7a64', '#93b0bf', '#c5c9cb', '#333a42', '#bd7d50', '#ebe8df', '#77403b', '#658a8e', '#ded6bf', '#e6e3da', '#8c9aa0', '#a8493f'], 'akzent': AKZ},
                  dach=dach('welldach', ['#94382f', '#86332b', '#3f6150', '#3a5678', '#303132', '#8a8f92', '#9b4236'], neig=36, ueberstand=.3, ortgang=.25, kamine=.8, blech=1), symmetrie=.4, krone=0)
    BRYGGE = {
        'feld': [2.3, 2.9], 'geschoss': 2.6, 'erdgeschoss': 3.0, 'rand': .45,
        'wand': wand('ligg', 'ligg', flecken=.12, feucht=.1), 'waende': [wand('panel', 'panel', gewicht=.4, flecken=.12)],
        'farben': {'wand': ['#b98d4c', '#c29a55', '#7c3a2f', '#85432f', '#e3e0d6', '#dedacd', '#64463a', '#ad8250', '#95583f', '#7d8a8c'], 'akzent': ['#3a2a20', '#2c2f36', '#1f3b2c', '#5a2a22', '#2b3a4a', '#4a3a2a']},
        'dach': dach('tegl', ['#9a5a46', '#8d4e3d', '#a3654e', '#574239', '#3d3b39'], neig=45, zurStrasse=1, ueberstand=.2, ortgang=OG, kamine=.5),
        'haus': {'breite': [4.8, 9.2], 'traufsprung': 1.4},
        'balkon': .75, 'balkonGeschosse': [1, 2, 3, 4], 'edel': 0, 'band': .25, 'dg': 0, 'krone': 1, 'symmetrie': .7, 'tueren': {'abstand': 7, 'mitte': .2, 'wand': 2.6}, 'hof': {'fenster': .5},
        'brandwand': {'farbe': '#5a4a40', 'art': 'ligg'},
    }
    KUESTE = {
        'feld': [2.4, 3.1], 'geschoss': 2.5, 'erdgeschoss': 2.5, 'rand': .4,
        'wand': wand('panel', 'panel', flecken=.09, feucht=.08, algen=.25, laufspuren=.35), 'waende': [wand('ligg', 'ligg', gewicht=.25, flecken=.09, laufspuren=.35)],
        'farben': {'wand': ROT * 3 + ['#85432f', '#8a4a38', '#c29a55', '#bd9650', '#e3e0d6', '#dedacd', '#8a8c88', '#5c4634'], 'akzent': ['#e8e6e0', '#6e2420', '#2c2f36', '#1f3b2c', '#5a3a22', '#e4dfd2', '#3d5a6e']},
        'dach': dach('falz', ['#303132', '#393a3c', '#5a5c5e', '#777a7c', '#5a322c', '#46544b'], neig=40, zurStrasse=1, ueberstand=.3, ortgang=OG, kamine=.6, blech=1),
        'haus': {'breite': [6, 11], 'traufsprung': 1.0}, 'hochparterre': [.98, 1.08],
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 1, 'symmetrie': .4, 'tueren': {'abstand': 9, 'mitte': .4, 'wand': 2.4}, 'hof': {'fenster': .4},
    }
    TORV = dict(HAUS, krone=0, erdgeschoss=2.6, feld=[2.6, 3.4], wand=wand('laft', 'laft', TEER + ['#5a3a2a', '#6a4a36'], algen=.3, flecken=.12), waende=[wand('panel', 'panel', TEER + ROT + ['#5a3a2a'], gewicht=.6, flecken=.12)],
                dach=dach('torv', ['#cdc9a0', '#b9bb90', '#d6caa2', '#abb288'], neig=27, ueberstand=.4, ortgang=.3, kamine=.7, dicke=.2, rand='#3a2e25', unten='#2c241e', first=0, raster=0, flechten=.3, gauben={'anteil': 1, 'abstand': 1.0, 'hoch': -.07}), hochparterre=[.25, .4], band=0, symmetrie=.3)
    K.regeln = HAUS

    # ---------- Auswahl der Teile je Spielart ----------
    fenster_eg = lambda *fam, gew=1: [T(n, rolle='eg', art='fenster', familie=None, familien=[f], gewicht=g * gew) for f in fam for n, g in {'kryss': (('og_kryss', 5), ('og_kryss_s', .8)), 'spross': (('og_spross', 5), ('og_spross_s', .8)), 'enkel': (('og_enkel', 3), ('og_enkel_b', 3))}[f]]
    FEN = [T('og_kryss'), T('og_kryss_s'), T('og_spross'), T('og_spross_s'), T('og_enkel'), T('og_enkel_b')]
    # 'oben' kappt den Kasten auf die Öffnung (Vordach und Giebel zählen nicht zur Höhe), 'halb' auf die Breite des Futters (der Sockel läuft bis dorthin)
    def tuer(name, **kw):
        return T(name, **dict({'eg_tuer': {'oben': 2.12, 'halb': .575}, 'eg_tuer_b': {'oben': 2.1, 'halb': .715}, 'eg_tuer_c': {'oben': 2.12, 'halb': .695}, 'eg_tuer_bord': {'oben': 2.1, 'halb': .595}, 'eg_tuer_halv': {'halb': .605}}[name], **kw))

    def laeden(spr, gewicht, hoehe):
        """Vier Ladenarten in einer Sprache; über dem Café hängt eine Tasse, beim Bäcker die Brezel (hoehe: Höhe des Arms über der Straße)"""
        n = lambda art: 'eg_laden_%s_%s' % (spr, art)
        return [T(n(art), rolle='eg', oben=2.2, gewicht=gewicht, **({} if spr == 'sk' else {'wie': 'eg_laden_sk_' + art})) for art in LADENART if art != 'apotek'] + [T('anbau_skilt', an=[n('kafe')], hoehe=hoehe), T('anbau_kringla', an=[n('bageri')], hoehe=hoehe)]
    ALT = ['kryss', 'spross']                                                      # Häuser vor 1950; 'enkel' sind die neueren
    TUER = [tuer('eg_tuer', familien=ALT, gewicht=2.4), tuer('eg_tuer_c', familien=ALT, gewicht=1.2), tuer('eg_tuer_bord', familien=ALT, gewicht=.5), tuer('eg_tuer_b', familien=['enkel']), tuer('eg_tuer_c', familien=['enkel'], gewicht=.4), T('treppe'), T('keller', halb=.535)]
    BAND = [T('sims'), T('band'), T('sockel'), T('ecke')]
    DACHT = [T('dach_pipe'), T('dach_pipe_b'), T('dach_stige'), T('dach_fang')]
    ANB = [T('anbau_lykt'), T('anbau_ved', familien=ALT), T('anbau_pumpe', familien=['enkel'], anteil=.12), T('anbau_stige')]
    N_BASIS = FEN + fenster_eg('kryss', 'spross', 'enkel') + TUER + BAND + DACHT + ANB
    N_HAUS = N_BASIS + laeden('sk', .06, 3.45) + [T('krone_ark')]
    N_SCHWEDEN = N_BASIS + laeden('sk', .06, 3.35)
    N_FINNLAND = N_BASIS + laeden('fi', .06, 3.45)
    N_ISLAND = [T('og_kryss'), T('og_kryss_s'), T('og_spross', gewicht=3), T('og_spross_s', gewicht=.6), T('og_enkel', gewicht=2), T('og_enkel_b', gewicht=1)] + fenster_eg('kryss', 'spross', 'enkel') + [tuer('eg_tuer', familien=ALT, gewicht=1.6), tuer('eg_tuer_c', familien=ALT, gewicht=1.2), tuer('eg_tuer_bord', familien=ALT, gewicht=.3), tuer('eg_tuer_b', familien=['enkel']), T('treppe'), T('keller', halb=.535)] + laeden('is', .10, 3.45) + BAND + [T('dach_pipe'), T('dach_pipe_b', gewicht=.5), T('dach_stige', gewicht=.5)] + [T('anbau_lykt'), T('anbau_stige', anteil=.015)]
    N_BRYGGE = [T('og_spross', gewicht=2), T('og_spross_s', gewicht=.3), T('og_kryss', gewicht=6), T('og_kryss_s', gewicht=1), T('og_luke')] + fenster_eg('kryss', 'spross', gew=.5) + [tuer('eg_tuer_bord', gewicht=2), tuer('eg_tuer_b', gewicht=1), tuer('eg_tuer_c', gewicht=1.5), T('eg_port', gewicht=3)] + laeden('sk', 1.5, 2.85) + [T('sims'), T('band'), T('ecke'), T('krone_gavl')] + [T('dach_pipe_b'), T('dach_pipe', gewicht=.6), T('dach_stige', gewicht=.5)] + [T('anbau_lykt', anteil=.12)]
    N_KUESTE = [T('og_spross'), T('og_spross_s', gewicht=2), T('og_kryss', gewicht=4), T('og_kryss_s', gewicht=1.5)] + fenster_eg('kryss', 'spross') + [tuer('eg_tuer_bord', gewicht=2), tuer('eg_tuer_c', gewicht=1), tuer('eg_tuer_halv', gewicht=1), T('eg_port', gewicht=.8, sitz=-.94, halb=1.085), T('treppe_bru', oben=1.0), T('sockel_pael'), T('sims'), T('ecke'), T('krone_naust')] + [T('dach_pipe', gewicht=1), T('dach_pipe_b', gewicht=1), T('dach_stige', gewicht=.6)] + [T('anbau_boeye', anteil=.3), T('anbau_lykt', anteil=.03)]
    N_TORV = [T('og_spross', gewicht=4), T('og_spross_s', gewicht=3), T('og_kryss_s', gewicht=2, familie='spross')] + fenster_eg('spross') + [tuer('eg_tuer_bord', gewicht=1.4), tuer('eg_tuer_halv', gewicht=1.4), tuer('eg_tuer_c', gewicht=.6), T('treppe'), T('eg_port', gewicht=.15, sitz=-.25, halb=1.085)] + [T('sims_tre'), T('sims'), T('sockel_laft'), T('sockel', waende=['panel']), T('ecke_laft'), T('ecke', waende=['panel']), T('dach_torv')] + [T('dach_pipe'), T('dach_pipe_b')] + [T('anbau_ved', anteil=.14), T('anbau_lykt', anteil=.03)]
    if ROH:
        return roh(K, BILD.replace('.png', '-holz.png'))
    ENDE = ['krone_gavl', 'krone_ark', 'krone_naust']                              # die Rückwand dieser breiten Teile reicht beim Backen bis in das nächste Teil (9 m Abstand) und machte es schwarz: ganz ans Ende
    K.teile.sort(key=lambda t: (ENDE.index(t.name) + 1 if t.name in ENDE else 0, -(t.grenzen()[1][1] - t.grenzen()[0][1])))   # sonst hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    backen(K, {'eg_tuer': .3, 'eg_tuer_b': .3})
    K._js = json.load(open(os.path.join(AUS, 'norden.json'), encoding='utf-8'))
    spielart(K, 'norden_schweden', N_SCHWEDEN, SCHWEDEN, ['panel', 'ligg', 'tegl'], 'norden')
    spielart(K, 'norden_finnland', N_FINNLAND, FINNLAND, ['panel', 'ligg', 'falz'], 'norden')
    spielart(K, 'norden_blech', N_HAUS, BLECHHAUS, ['panel', 'ligg', 'falz'], 'norden')
    spielart(K, 'norden_island', N_ISLAND, ISLAND, ['well', 'welldach'], 'norden')
    spielart(K, 'norden_brygge', N_BRYGGE, BRYGGE, ['ligg', 'panel', 'tegl'], 'norden')
    spielart(K, 'norden_kueste', N_KUESTE, KUESTE, ['panel', 'ligg', 'falz'], 'norden')
    spielart(K, 'norden_torv', N_TORV, TORV, ['laft', 'panel', 'torv'], 'norden')
    spielart(K, 'norden', N_HAUS, HAUS, ['panel', 'ligg', 'tegl'])
    if BILD:
        R = lambda *n: list(n)
        K.regeln = dict(HAUS, feld=[2.6, 2.6], geschoss=2.7, erdgeschoss=2.9)
        K.vorschau(BILD.replace('.png', '-holz.png'), reihen=[R('eg_tuer', 'eg_tuer_bord', 'eg_tuer_b', 'eg_tuer_c', 'eg_tuer_halv', '_laden', 'eg_port'), R('og_kryss', 'og_kryss_s', 'og_spross', 'og_spross_s', 'og_enkel', 'og_enkel_b', 'og_luke')],
                   wand=(.25, .03, .02), akzent=(.02, .05, .03), feld=2.6)


# ====================================================================================================================
# Teile-Bild 2: verputzte Mietshäuser der Städte (norden_stadt)
# ====================================================================================================================
def stadt():
    schriftbogen()
    K = Bausatz('norden_stadt', LIB, AUS)
    NEIG = 34
    FAL = stehfalz()
    anstrich(K, 'stukk', 'plastered_wall', 2.0, hell=.74, farbe=(1., .985, .95), kontrast=.3, schmutz=.5, streifen=.4, abrieb=0, relief=.4, tiefe=.003, kante=.005, dichte=.9)   # heller Stuck: Rahmen, Gesimse
    anstrich(K, 'puss', 'plastered_wall', 2.0, tint='wand', hell=.78, kontrast=.25, schmutz=.3, streifen=.25, abrieb=0, relief=.4, tiefe=.003, kante=.004, dichte=.6)              # Putz in der Hausfarbe
    anstrich(K, 'granitt', 'sandstone_blocks_05', 3.0, hell=.29, farbe=(1.02, .985, .96), kontrast=.8, schmutz=.4, streifen=.2, abrieb=0, relief=1., tiefe=.02, kante=.006, dichte=.7)   # bossierter Granit
    K.foto('trinn', 'Granite002B', 1.0, hell=.38, schmutz=.7, var=.1, streifen=.3, relief=.5, kante=.008, dichte=.6)
    K.foto('pipe', 'plastered_wall', 2.0, hell=.50, farbe=(1., .97, .92), schmutz=.7, var=.1, streifen=.6, relief=.7, kante=.004, dichte=.5)
    K.foto('tegl', 'Bricks085', 2.4, hoehe=1.2, schmutz=.6, var=.1, streifen=.3, relief=1.1, kante=.004, dichte=.6)
    K.lack('karm', 'PaintedWood009C', 1.1, abrieb=.3)                                             # Fensterrahmen und Ladenfronten in der Akzentfarbe (Leinölfarben)
    K.lack('port', 'PaintedWood009C', 1.1, hell=.6, bretter=9 / 56, abrieb=.5, dichte=.7)            # Tore und Haustüren, dunkler
    K.glas('glas', vorhang=.55)
    K.eisen('jern')
    K.farbton('blikk', (.045, .047, .05), rau=.48, schmutz=.35, var=.1)
    K.farbton('markise', (.62, .60, .56), rau=.85, tint='akzent', schmutz=.5, var=.12)
    K.farbton('sot', (.022, .020, .019), rau=.95, schmutz=.2, var=.25, dichte=.35)       # Ruß
    K.farbton('gull', (.50, .31, .07), rau=.38, schmutz=.5, var=.15, dichte=.8)           # vergoldete Brezel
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
        b.profil([(0, y - .055), (aus - .02, y - .055), (aus, y - .035), (aus, y - .006), (-.02, y + .014)], -w / 2 - ueber, w / 2 + ueber, 'stukk', enden=True)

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
    b.quader(-W / 2 + .04, -.42, 0, W / 2 - .04, -.14, .022, 'stukk', ohne='h')      # endet über dem Gurtgesims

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
    b.quader(-W / 2 + .04, -.35, 0, W / 2 - .04, -.14, .022, 'stukk', ohne='h')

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
    b.stab((-BX + .03, .045, zr), (BX - .03, .045, zr), .022, 'jern')
    for i in range(9):
        x = -BX + .04 + i * (2 * BX - .08) / 8
        blatt(b, [(x - .009, .0, zr), (x + .009, .0, zr), (x + .009, .95, zr), (x - .009, .95, zr)], 'jern')
    for s in (-1, 1):
        b.stab((s * (BX - .03), .95, .02), (s * (BX - .03), .95, zr), .035, 'jern')
        b.stab((s * (BX - .03), .045, .02), (s * (BX - .03), .045, zr), .022, 'jern')
        for j in range(1, 3):
            z = .02 + (zr - .02) * j / 3
            blatt(b, [(s * (BX - .03), .0, z - .009), (s * (BX - .03), .0, z + .009), (s * (BX - .03), .95, z + .009), (s * (BX - .03), .95, z - .009)], 'jern')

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
    # Laden: Holzfront in der Akzentfarbe, Granitsockel, Schaufenster mit Oberlichtern, zurückgesetzte Tür, bemaltes Schildfeld. Zwei Fronten (Tür rechts oder in der Mitte),
    # fünf Ladenarten; die Auslage besteht aus zwei Scheiben von 79 cm, die in beide Fronten passen
    WS, HS, PW = 2.5, 2.85, .79
    LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
    YS, YT_ = HS - .42, 2.02                                        # Unterkante Schildfeld, Kämpfer

    def ladenfront(name, mitte):
        b = K.teil(name, 'anbau', loch=LS)
        b.zug([(.09, 0), (.09, .04), (0, .04), (0, -.12)], LS, 'karm')
        b.quader(-WS / 2, YS - .05, -.12, WS / 2, YS, .05, 'karm', ohne='hlr')
        xt0, xt1 = (-WS / 2 + PW, WS / 2 - PW) if mitte else (-WS / 2 + 2 * PW, WS / 2 - .06)
        for xa, xb in ((-WS / 2, xt0), (xt1, WS / 2)):
            if xb - xa < .1:
                b.quader(xa, 0, -.12, xb, YS - .05, -.05, 'karm', ohne='hrou')
                continue
            b.quader(xa, 0, -.12, xb, .46, -.02, 'granitt', ohne='hlru')
            b.quader(xa, YT_ - .03, -.10, xb, YT_ + .03, -.06, 'karm', ohne='hlr')
            b.quader(xa, .46, -.10, xb, .52, -.05, 'karm', ohne='hlr')
            for i in range(1, round((xb - xa) / PW)):
                b.quader(xa + PW * i - .028, .52, -.10, xa + PW * i + .028, YS - .05, -.06, 'karm', ohne='hou')
            xp = xb - .055 if xb == xt0 else xa                       # Pfosten an der Türnische: deckt den Spalt zwischen Scheibe und Nische
            b.quader(xp, 0, -.13, xp + .055, YS - .05, -.015, 'karm', ohne='hou')
        # Türnische
        zt = -.42
        flate(b, [(xt0, 0, -.12), (xt0, 0, zt), (xt0, YS - .05, zt), (xt0, YS - .05, -.12)], 'karm', (1, 0, 0))
        flate(b, [(xt1, 0, -.12), (xt1, 0, zt), (xt1, YS - .05, zt), (xt1, YS - .05, -.12)], 'karm', (-1, 0, 0))
        flate(b, [(xt0, YS - .05, -.12), (xt1, YS - .05, -.12), (xt1, YS - .05, zt), (xt0, YS - .05, zt)], 'karm', (0, -1, 0))
        flate(b, [(xt0, .0, -.12), (xt1, .0, -.12), (xt1, .0, zt), (xt0, .0, zt)], 'trinn', (0, 1, 0))
        tuerblatt(b, xt0 + .01, xt1 - .01, .0, 2.02, zt + .01, 'karm', 'rute')      # reicht hinter den Rahmen, sonst sieht man schräg an der Kante vorbei
        sprosse(b, xt0, 2.02, xt1, YS - .05, zt + .012, 'glas')
        rahmenflaeche(b, xt0, 0, xt1, YS - .05, xt0 + .05, 0, xt1 - .05, YS - .1, zt + .02, 'karm')
        b.quader(-WS / 2 - .2, -.2, 0, WS / 2 + .2, 0, .10, 'trinn', ohne='hu')
        return b
    seite, mittig = ladenfront('_laden_seite', False), ladenfront('_laden_mitte', True)
    b = markise = K.teil('_markise', 'anbau')      # ausgefahrene Markise: schräges Tuch mit Volant an zwei Armen; fehlt in der flachen Fernstufe
    markise.nurnah = True
    MY, MZ, MX = YS - .06, 1.15, WS / 2 + .05
    blatt(b, [(-MX, MY - .5, MZ), (MX, MY - .5, MZ), (MX, MY, .06), (-MX, MY, .06)], 'markise')
    blatt(b, [(-MX, MY - .68, MZ), (MX, MY - .68, MZ), (MX, MY - .5, MZ), (-MX, MY - .5, MZ)], 'markise')
    for x in (-MX + .03, MX - .03):
        rohr(b, (x, MY - .51, MZ), (x, MY - .75, .05), .022, 'jern')
    for art, mitte, mark in (('kafe', True, True), ('bageri', False, True), ('bok', False, False), ('blomster', True, False), ('apotek', False, False)):
        ware, worte, grund, schrift = LADENART[art]
        m, scheiben = auslage(K, ware, .46, YS - .05, .72), []
        for x in 'ab':
            w = K.teil('_ware_%s_%s' % (art, x), 'anbau')
            w.viereck((-WS / 2, .46, .02), (-WS / 2 + PW, .46, .02), (-WS / 2 + PW, YS - .05, .02), (-WS / 2, YS - .05, .02), m)
            scheiben.append(w)
        for spr in ('sk', 'fi'):
            b = K.teil('eg_butikk_%s_%s' % (spr, art), 'eg' if spr == 'sk' else 'anbau', art='laden', loch=LS, sitz=.03, gewicht=1, boden=1, breit=1, vorn=1)
            b.viereck((-WS / 2, YS, .03), (WS / 2, YS, .03), (WS / 2, HS, .03), (-WS / 2, HS, .03), schildstoff(K, worte[SPRACHE[spr]], (YS + HS) / 2, 2.3, grund, schrift))
            verbund(b, (mittig if mitte else seite, (0, 0, 0)), (scheiben[0], (0, 0, -.12)), (scheiben[1], (WS - PW if mitte else PW, 0, -.12)), *([(markise, (0, 0, 0))] if mark else []))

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
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LT, sitz=.14, gewicht=1)
    b.zug([(.16, 0), (.16, .035), (.12, .055), (.02, .055), (0, .035), (0, -.24)], LT, 'stukk')
    b.profil([(0, HO + .19), (.07, HO + .19), (.13, HO + .24), (.17, HO + .26), (.17, HO + .30), (0, HO + .33)], -WT / 2 - .3, WT / 2 + .3, 'stukk', enden=True)
    for s in (-1, 1):
        xa, xb = sorted((s * .012, s * WT / 2))
        tuerblatt(b, xa, xb, 0, HT, -.22, 'port', 'rute', griff=-s)
    b.quader(-.035, 0, -.22, .035, HT, -.18, 'port', ohne='hou')                  # Schlagleiste: deckt den Spalt zwischen den Flügeln
    b.quader(-WT / 2, HT, -.22, WT / 2, HT + .07, -.17, 'port', ohne='hlr')
    sprosse(b, -WT / 2, HT + .07, WT / 2, HO, -.21, 'glas')
    for x in (-WT / 6, WT / 6):
        sprosse(b, x - .012, HT + .07, x + .012, HO, -.20, 'port')
    b.quader(-WT / 2 - .3, -.14, 0, WT / 2 + .3, 0, .36, 'trinn', ohne='hu')

    # Haustür der Jugendzeit: Korbbogen in einem Rahmen aus bossiertem Granit, zwei Flügel, darüber ein Fächer aus Glas
    WR, KR, SR = 1.4, 2.12, .44
    LR = bogen('segment', -WR / 2, WR / 2, 0, KR, SR, n=8)
    b = K.teil('eg_tuer_rund', 'eg', art='tuer', loch=LR, sitz=.14, gewicht=1)
    b.zug([(.24, 0), (.24, .05), (.21, .08), (.02, .08), (0, .06), (0, -.26)], LR, 'granitt')
    b.scheibe(LR, -.26, 'port')
    for s in (-1, 1):
        xa, xb = sorted((s * .012, s * (WR / 2 - .02)))
        tuerblatt(b, xa, xb, 0, KR - .06, -.245, 'port', 'rute', griff=-s)
    b.quader(-.035, 0, -.245, .035, KR - .06, -.20, 'port', ohne='hou')
    b.quader(-WR / 2, KR - .06, -.26, WR / 2, KR + .02, -.19, 'port', ohne='hlr')
    fach = [(x * .88, KR + .06 + (y - KR) * .80) for x, y in LR if y > KR - 1e-6]
    flate(b, [(x, y, -.25) for x, y in fach], 'glas', (0, 0, 1))
    for x in (-.32, 0., .32):
        rohr(b, (x * .5, KR + .02, -.245), (x * 1.15, KR + SR * (.86 - abs(x) * .55), -.245), .022, 'port')
    b.quader(-WR / 2 - .3, -.14, 0, WR / 2 + .3, 0, .36, 'trinn', ohne='hu')

    # Schlichte Haustür der 1920er: ein Flügel mit Füllungen, glattes Putzband, kleines Blechvordach, Laterne; niedrig genug für jedes Erdgeschoss
    WX, HX = 1.02, 2.12
    LX = bogen('gerade', -WX / 2, WX / 2, 0, HX)
    b = K.teil('eg_tuer_enkel', 'eg', art='tuer', loch=LX, sitz=.12, gewicht=1)
    b.zug([(.12, 0), (.12, .03), (0, .03), (0, -.20)], LX, 'stukk')
    tuerblatt(b, -WX / 2, WX / 2, 0, HX, -.20, 'port', 'rute')
    b.profil([(0, HX + .17), (.50, HX + .13), (.50, HX + .17), (0, HX + .23)], -WX / 2 - .24, WX / 2 + .24, 'blikk', enden=True)
    lykt(b, .82, 1.72)
    b.quader(-WX / 2 - .2, -.12, 0, WX / 2 + .2, 0, .32, 'trinn', ohne='hu')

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
    b.quader(-.70, 1.55, -.27, .70, 1.585, .27, 'sot', ohne='u')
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
    b = K.teil('anbau_skilt', 'anbau', platz='mitte', hoehe=3.42, anteil=1, geschosse='eg')      # über der linken Ecke des Cafés
    kaffeskilt(b, -1.28, 'karm', 'stukk')
    b = K.teil('anbau_kringla', 'anbau', platz='mitte', hoehe=3.42, anteil=1, geschosse='eg')    # beim Bäcker
    kringla(b, -1.28, 'gull')
    b = K.teil('anbau_roer', 'anbau', platz='rand', dehnen=1, hoehe=0, anteil=.35)   # Fallrohr aus schwarzem Blech mit Wasserfangkasten, wird auf die Wandhöhe gedehnt
    b.quader(-.045, 0, .05, .045, 2.86, .14, 'blikk', ohne='ou')   # läuft in den Boden: der Kasten muss bei 0 anfangen, sonst ragt das gedehnte Rohr über die Traufe
    b.quader(-.09, 2.86, .03, .09, 3.0, .19, 'blikk', ohne='u')
    b.quader(-.06, 0, .035, .06, .32, .155, 'jern', ohne='uh')   # gusseisernes Standrohr
    for y in (1.0, 2.2):
        b.quader(-.06, y, 0, .06, y + .03, .145, 'jern', ohne='h')

    # ---------- Kacheln und Regeln ----------
    kachel(K, 'puss', 'plastered_wall', .95, relief=.5, hell=.82)      # klein und flach: groß gekachelt sieht Putz aus wie Popcorn
    kachel(K, 'granitt', 'sandstone_blocks_05', 3.0, grau=.85, hell=.38)
    eigene_kachel(K, 'falz', 'norden_falz', 2.4, dach=True)
    PASTELL = ['#dcc397', '#d3b48a', '#e0d3ac', '#dfdacb', '#c3957d', '#cfa993', '#b4bba9', '#b3bcc1', '#cfc3aa', '#bfb199', '#d8c398', '#cfccc2', '#b89f8e', '#a8b0a2', '#dcd3bf', '#b5a797', '#d9c7a0', '#e3dccb']
    STADT = {
        'feld': [2.7, 3.4], 'geschoss': 3.4, 'erdgeschoss': 4.0, 'rand': .5,
        'wand': {'name': 'puss', 'kachel': 'puss', 'abplatzen': 0, 'feucht': .3, 'algen': .12, 'flecken': .35, 'eg': 'granitt', 'egAnteil': .4},
        'waende': [{'name': 'granitt', 'kachel': 'granitt', 'abplatzen': 0, 'feucht': .25, 'algen': .15, 'flecken': .15, 'farben': ['#ece8e4', '#e6dad2', '#dcd8d4', '#e0e0e2'], 'nur': 'eg'}],
        'farben': {'wand': PASTELL, 'akzent': ['#e9e5d8', '#e4dfd0', '#5a3a28', '#4a2f22', '#2f4a3a', '#6e2f24', '#a8865a', '#3a4a5a', '#ddd8c8', '#7a4a2a']},
        'dach': {'form': 'sattel', 'formen': [['mansarde', 2], ['sattel', 3]], 'neigung': NEIG, 'ueberstand': .12, 'rand': '#26272a', 'rinne': '#26272a', 'kachel': 'falz', 'blech': 1, 'farbe': '#ffffff',
                 'farben': heller(['#414245', '#38393c', '#46484a', '#4b4f53', '#3f4347']),      # nur Schwarz und Anthrazit: die Gauben sind aus schwarzem Blech und können die Dachfarbe nicht annehmen
                  'kamine': 2.3, 'gauben': {'anteil': .85, 'abstand': 2.4, 'hoch': .07}},
        'haus': {'breite': [14, 24], 'traufsprung': 1.8},
        'balkon': .3, 'balkonGeschosse': [1, 2, 3], 'edel': .3, 'band': .85, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .65, 'tueren': {'abstand': 17, 'mitte': .5, 'wand': 3.0},
        'hof': {'fenster': .7}, 'brandwand': {'farbe': '#b9b4a8'},
    }
    K.regeln = STADT
    # 'halb': der Granitsockel läuft bis an Türrahmen, Tor und Ladenfront
    def teile(spr):
        n = lambda art: 'eg_butikk_%s_%s' % (spr, art)
        return [T('og_klassisk', sitz=.58), T('og_edel', sitz=.50), T('og_jugend', sitz=.62), T('og_tjugo', sitz=.76), T('og_balkon'), T('dg_kupe'),
                T('eg_fenster', familien=['klassisk']), T('og_jugend', rolle='eg', art='fenster', familie=None, familien=['jugend'], sitz=1.08, gewicht=3), T('og_tjugo', rolle='eg', art='fenster', familie=None, familien=['tjugo'], sitz=1.2, gewicht=3),
                T('eg_tuer', halb=.785, familien=['klassisk']), T('eg_tuer_rund', halb=.945, familien=['klassisk'], gewicht=.35), T('eg_tuer_rund', halb=.945, familien=['jugend']), T('eg_tuer', halb=.785, familien=['jugend'], gewicht=.4),
                T('eg_tuer_enkel', halb=.635, oben=2.2, familien=['tjugo']), T('eg_tuer', halb=.785, familien=['tjugo'], gewicht=.3), T('eg_port', halb=1.315)] + \
               [T(n(art), rolle='eg', gewicht=.75, halb=1.315, **({} if spr == 'sk' else {'wie': 'eg_butikk_sk_' + art})) for art in LADENART] + \
               [T('sims'), T('band'), T('sockel'), T('ecke'), T('dach_skorstein'), T('dach_pipe'), T('dach_huv'), T('dach_stige'), T('dach_fang'), T('anbau_lykt'), T('anbau_skilt', an=[n('kafe')]), T('anbau_kringla', an=[n('bageri')]), T('anbau_roer')]
    if ROH:
        return roh(K, BILD.replace('.png', '-stadt.png'))
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))
    backen(K, {'og_balkon': .2, 'eg_tuer_enkel': .3})
    K._js = json.load(open(os.path.join(AUS, 'norden_stadt.json'), encoding='utf-8'))
    spielart(K, 'norden_stadt_finnland', teile('fi'), STADT, list(K.kacheln), 'norden_stadt')
    spielart(K, 'norden_stadt', teile('sk'), STADT, list(K.kacheln))
    if BILD:
        R = lambda *n: list(n)
        K.vorschau(BILD.replace('.png', '-stadt.png'), reihen=[R('_laden_seite', 'eg_tuer', 'eg_port', '_laden_mitte', 'eg_tuer_rund', 'eg_tuer_enkel'), R('og_edel', 'og_klassisk', 'og_balkon', 'og_jugend', 'og_tjugo', 'og_edel'), R('og_klassisk', 'og_jugend', 'og_tjugo', 'dg_kupe', 'eg_fenster')],
                   wand=(.72, .46, .16), akzent=(.10, .05, .03), feld=3.0)


# Wo welche Spielart passt (Vorschlag für die Auswahl je Gebäude):
#   norden_stadt    Innenstädte ab etwa 50 000 Einwohnern: Wandhöhe ab 11 m oder geschlossene Blockrandbebauung (Häuser mit gemeinsamen Wänden und mehr als 14 m Straßenfront)
#   norden_brygge   Holzhäuser in geschlossener Zeile am Wasser oder in der Altstadt: Front bis 9 m, gemeinsame Wände, Wandhöhe 6 bis 12 m (Bergen, Trondheim, Stavanger, Porvoo, Rauma)
#   norden_kueste   Fischerhütten auf Pfählen: Lofoten, Helgeland, Finnmark, Westküste Norwegens und Bohuslän, nur rechteckige Häuser bis 150 m2 höchstens 150 m vom Meer, Wandhöhe 3,3 bis 4,8 m oder 5,5 bis 7,5 m
#   norden_island   Island und Färöer-Orte (Tórshavn), auch Spitzbergen und Grönland: alle Wohnhäuser unter 11 m
#   norden_torv     abseits der Orte: Hütten und Höfe im Fjell und Wald (Grundfläche bis etwa 90 m2, kein Ort im Umkreis), Freilichtmuseen, auf den Färöern außerhalb der Orte
#   norden_finnland Finnland: alle Holzhäuser unter 9,5 m; in der Stadt darüber norden_stadt_finnland
#   norden_blech    Schweden nördlich von 65°, Nordnorwegen (Nordland, Troms, Finnmark), ländliches Kanada und Alaska: alle Holzhäuser unter 9,5 m
#   norden_schweden Schweden südlich von 65° und Åland: Häuser unter 9,5 m
#   norden          alles übrige, vor allem Norwegen: Häuser unter 9,5 m
for was, bau in (('holz', holz), ('stadt', stadt)):
    if NUR in ('', was):
        bau()
